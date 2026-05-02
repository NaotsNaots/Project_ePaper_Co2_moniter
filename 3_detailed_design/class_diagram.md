```mermaid
classDiagram
    %% Main Controller
    class EnvironmentMonitor {
        -sensor_driver : SensorDriver
        -threshold_checker : ThresholdChecker
        -display_driver : DisplayDriver
        -alarm_manager : AlarmManager
        -logger : Logger
        -last_sensor_time : float
        -last_display_time : float

        +run() : void
        +_main_loop() : void
        -_periodic_read_sensor() : dict
        -_periodic_check_threshold(data : dict) : tuple
        -_periodic_update_display(data : dict, result : tuple) : void
    }

    %% Sensor Subsystem
    class SensorDriver {
        -i2c_bus : int
        -i2c_address : int
        -sensor : Scd4xDevice (sensirion-i2c-scd4x)
        -i2c_transceiver : LinuxI2cTransceiver

        +__init__(i2c_bus=None, i2c_address=None) : void
        +get_data(timeout=10) : dict
        +start_measurement() : void
        +stop_measurement() : void
        -_initialize_sensor() : void
    }

    %% Threshold Check
    class ThresholdChecker {
        -threshold_normal : int
        -threshold_warning : int
        -threshold_critical : int

        +check(co2_ppm : int) : tuple
        -_determine_level(co2_ppm : int) : str
    }

    %% Display Subsystem
    class DisplayDriver {
        -spi_bus : int
        -epaper_height : int
        -epaper_width : int
        -last_render_time : float
        -epd : EPD
        -dc_gpio : int
        -rst_gpio : int
        -busy_gpio : int
        -icons_dir : str

        +render_normal(data : dict, level : str) : void
        +render_alert(level : str, reason : str) : void
        +sleep() : void
        -_draw_icon_grid(data : dict, level : str) : Image
        -_draw_alert(level : str, reason : str) : Image
        -_transfer_to_spi(image : Image) : void
        -_load_icon(filename : str) : Image
        -_get_status_icons(data : dict) : list
        -_get_action_text(data : dict, level : str) : str
    }

    %% Alert Subsystem
    class AlarmManager {
        -buzzer_gpio : int
        -beep_duration : int
        -beep_interval : int
        -beep_count : int

        +trigger_alert(level : str) : void
        +stop() : void
        -_beep(times : int) : void
    }

    %% Utilities
    class Logger {
        -log_level : str
        -log_file : str

        +log(level : str, message : str) : void
        +debug(msg) : void
        +info(msg) : void
        +warning(msg) : void
        +error(msg) : void
    }

    class ConfigManager {
        +load_config() : dict
        +get(key : str) : any
    }

    class SystemInitializer {
        +initialize() : bool
        -_init_i2c() : bool
        -_init_spi() : bool
        -_init_gpio() : bool
        -_verify_sensors() : bool
    }

    %% Relationships
    EnvironmentMonitor --> SensorDriver
    EnvironmentMonitor --> ThresholdChecker
    EnvironmentMonitor --> DisplayDriver
    EnvironmentMonitor --> AlarmManager
    EnvironmentMonitor --> Logger
    EnvironmentMonitor --> ConfigManager
    DisplayDriver --> Logger
    AlarmManager --> Logger
    SystemInitializer --> Logger
```