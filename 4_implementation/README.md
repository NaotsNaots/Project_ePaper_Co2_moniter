# ePaper CO2 Monitor - Raspberry Pi Development

This is the development repository for the CO2 monitoring system using 2.9inch e-Paper display on Raspberry Pi 4B.

## Hardware Setup

- **Microcontroller**: Raspberry Pi 4B (ARM64, 4GB RAM)
- **Display**: 2.9inch e-Paper (SPI)
- **Sensor**: SCD40 CO2/Temperature/Humidity (I2C @ 0x62)
- **Alert**: Active Buzzer (GPIO)
- **Power**: USB Type-C 5V

## Software Stack

- **Language**: Python 3.9+
- **e-Paper Library**: waveshare_epd (~/e-Paper/RaspberryPi_JetsonNano/python/)
- **Display Rendering**: Pillow (PIL)
- **I2C Communication**: smbus2

## Project Structure

```
.
├── src/
│   ├── main.py                  # Entry point & main loop
│   ├── co2_monitor.py           # EnvironmentMonitor controller
│   ├── sensor_scd40.py          # SensorDriver (I2C)
│   ├── epaper_display.py        # DisplayDriver (SPI)
│   └── alarm_manager.py         # AlarmManager (GPIO)
├── config/
│   └── settings.py              # Configuration: thresholds, pins, intervals
├── tests/
│   ├── test_sensor.py
│   ├── test_display.py
│   └── test_alarm.py
├── requirements.txt
└── README.md
```

## Setup

### 1. Install Dependencies
```bash
pip3 install -r requirements.txt
```

### 2. Sensor Driver Setup
```bash
pip3 install sensirion-i2c-scd sensirion-i2c-driver
```

## Configuration

Edit `config/settings.py` with your hardware pin assignments.

## Running

```bash
python3 src/main.py
```

## Git Workflow

```bash
git add .
git commit -m "Feature: description"
```

Sync back to PC via git pull on PC side.

## Troubleshooting

### I2C not detected
```bash
sudo i2cdetect -y 1
```

### Display testing
```bash
cd ~/e-Paper/RaspberryPi_JetsonNano/python/examples/
python3 epd_2in9_V2_test.py
```
