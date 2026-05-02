import os
import time
import sys
from PIL import Image, ImageDraw, ImageFont
from config.settings import (
    EPD_WIDTH, EPD_HEIGHT, DISPLAY_SLEEP_TIME
)
from src.logger import Logger

# Load large font for alert display
def _load_alert_font():
    """Load large font for alert text, with fallback."""
    try:
        return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18)
    except:
        try:
            return ImageFont.load_default(size=14)
        except:
            return ImageFont.load_default()

ALERT_FONT = _load_alert_font()

# Add Waveshare library path (bundled under lib/)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'lib'))

try:
    from waveshare_epd import epd2in9_V2
    WAVESHARE_AVAILABLE = True
except ImportError:
    WAVESHARE_AVAILABLE = False
    epd2in9_V2 = None

logger = Logger(__name__)

class DisplayDriver:
    """Control e-Paper display for data visualization."""

    def __init__(self):
        self.spi_bus = 0
        self.epaper_width = EPD_WIDTH
        self.epaper_height = EPD_HEIGHT
        self.last_render_time = 0
        self.icons_dir = os.path.join(os.path.dirname(__file__), '..', 'config', 'icons')

        self.epd = None
        if WAVESHARE_AVAILABLE:
            try:
                self.epd = epd2in9_V2.EPD()
                logger.info('Waveshare EPD object created (init deferred to first render)')
            except Exception as e:
                logger.error(f'EPD creation failed: {e}')
                self.epd = None

    def render_normal(self, data, level):
        """Render normal display: icon grid with action text."""
        try:
            image = self._draw_icon_grid(data, level)
            self._transfer_to_spi(image)
            self.last_render_time = time.time()
            logger.info('Normal display rendered')
        except Exception as e:
            logger.error(f'Render normal failed: {e}')

    def render_alert(self, level, reason):
        """Render alert display: large warning icon and text."""
        try:
            image = self._draw_alert(level, reason)
            self._transfer_to_spi(image)
            self.last_render_time = time.time()
            logger.info(f'Alert display rendered: {reason}')
        except Exception as e:
            logger.error(f'Render alert failed: {e}')

    def sleep(self):
        """Put e-Paper into sleep mode."""
        try:
            if self.epd:
                self.epd.sleep()
                logger.info('Display in sleep mode (Waveshare)')
            else:
                time.sleep(DISPLAY_SLEEP_TIME)
                logger.info('Display sleeping')
        except Exception as e:
            logger.error(f'Sleep failed: {e}')

    def _draw_icon_grid(self, data, level):
        """Draw 3-column icon grid with status icons (80x80 each)."""
        image = Image.new('L', (self.epaper_width, self.epaper_height), 255)
        draw = ImageDraw.Draw(image)

        # 3-column layout for CO2, Temperature, Humidity
        col_width = self.epaper_width // 3
        icon_files = self._get_status_icons(data)
        icon_size = 80
        icon_y = (self.epaper_height - icon_size) // 2  # Center vertically

        for i, icon_file in enumerate(icon_files):
            icon_img = self._load_icon(icon_file)
            if icon_img:
                icon_resized = icon_img.resize((icon_size, icon_size), Image.Resampling.LANCZOS)
                x = i * col_width + (col_width - icon_size) // 2
                image.paste(icon_resized, (x, icon_y))
            else:
                # Fallback: draw gray rectangle
                x = i * col_width + (col_width - icon_size) // 2
                draw.rectangle((x, icon_y, x + icon_size, icon_y + icon_size), fill=128)

        # Add action text at bottom
        action_text = self._get_action_text(data, level)
        draw.text((10, self.epaper_height - 16), action_text, fill=0)

        return image

    def _draw_alert(self, level, reason):
        """Draw large alert indicator and text."""
        image = Image.new('L', (self.epaper_width, self.epaper_height), 255)
        draw = ImageDraw.Draw(image)

        # Large alert icon (co2_alert.bmp) - center in display
        alert_img = self._load_icon('co2_alert.bmp')
        if alert_img:
            alert_size = 80
            alert_resized = alert_img.resize((alert_size, alert_size), Image.Resampling.LANCZOS)
            x = (self.epaper_width - alert_size) // 2
            y = (self.epaper_height - alert_size) // 2
            image.paste(alert_resized, (x, y))
        else:
            # Fallback: draw large rectangle
            x = (self.epaper_width - 80) // 2
            y = (self.epaper_height - 80) // 2
            draw.rectangle((x, y, x + 80, y + 80), fill=128)

        # Draw large alert text at bottom
        draw.text((5, self.epaper_height - 22), reason, fill=0, font=ALERT_FONT)

        return image

    def _transfer_to_spi(self, image, max_retries=2):
        """Transfer image to display via SPI using Waveshare library.

        Retries init if it fails, because a failed init leaves the display
        controller in an undefined state (wrong data-entry mode or source-output
        direction), which causes mirrored / garbled output.
        """
        if not self.epd:
            logger.warning('EPD not available, skipping display update')
            return

        for attempt in range(max_retries + 1):
            try:
                ret = self.epd.init()
                if ret != 0:
                    logger.warning(f'EPD init returned {ret} (attempt {attempt + 1})')
                    time.sleep(0.5)
                    continue

                self.epd.display(self.epd.getbuffer(image))
                logger.info('Image transferred to display via Waveshare')
                return
            except Exception as e:
                logger.error(f'SPI transfer failed (attempt {attempt + 1}): {e}')
                time.sleep(0.5)

        logger.error(f'EPD display update failed after {max_retries + 1} attempts')

    def _load_icon(self, filename):
        """Load BMP icon and convert to grayscale. Returns None on failure."""
        path = os.path.join(self.icons_dir, filename)
        try:
            img = Image.open(path)
            # Handle RGBA images: composite on white background before converting to grayscale
            if img.mode == 'RGBA':
                background = Image.new('RGB', img.size, (255, 255, 255))
                background.paste(img, mask=img.split()[3])
                return background.convert('L')
            else:
                return img.convert('L')
        except Exception as e:
            logger.warning(f'Icon load failed {filename}: {e}')
            return None

    def _get_status_icons(self, data):
        """Return list of status icon filenames based on sensor data."""
        icons = []
        co2 = data.get('co2_ppm', 0)
        temp = data.get('temperature_c', 0)
        humidity = data.get('humidity_percent', 0)

        # CO2 status
        if co2 < 800:
            icons.append('co2_ok.bmp')
        elif co2 < 1000:
            icons.append('co2_warning.bmp')
        else:
            icons.append('co2_alert.bmp')

        # Temperature status
        if temp < 15:
            icons.append('temp_cold.bmp')
        elif temp < 25:
            icons.append('temp_ok.bmp')
        else:
            icons.append('temp_hot.bmp')

        # Humidity status
        if humidity < 40:
            icons.append('humidity_dry.bmp')
        elif humidity < 60:
            icons.append('humidity_ok.bmp')
        else:
            icons.append('humidity_wet.bmp')

        return icons

    def _get_action_text(self, data, level):
        """Return action text based on sensor data and level."""
        co2 = data.get('co2_ppm', 0)
        humidity = data.get('humidity_percent', 0)
        temp = data.get('temperature_c', 0)

        if co2 > 1000:
            return 'VENTILATE'
        elif humidity > 60:
            return 'DEHUMIDIFY'
        elif temp > 25:
            return 'COOL'
        elif temp < 15:
            return 'HEAT'
        else:
            return 'OK'
