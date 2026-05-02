# Basic Design - System Architecture

## System Overview
Three-layer architecture with sensor input, processing logic, and output drivers.

## Main Components

### 1. EnvironmentMonitor (Core Logic)
- Main application controller
- Orchestrates sensor reading, threshold checking, and display updates
- Manages application state and intervals

### 2. Sensor Subsystem
- **SensorDriver**: Interface to SCD41 sensor (Sensirion official library)
- Communication: I2C protocol (Bus 1, Address 0x62)
- Library: `sensirion-i2c-scd4x` (PyPI official Sensirion driver)
- CRC-verified I2C communication for data integrity
- Provides: CO2 (ppm), Temperature (°C), Humidity (%)
- Features:
  - Automatic data-ready polling with configurable timeout
  - Periodic measurement mode with automatic initialization
  - Proper sensor wake-up and cleanup

### 3. Display Subsystem
- **DisplayDriver**: Interface to 2.9inch e-Paper
- Communication: SPI protocol
- Functions: Render sensor data, sleep/wake management

### 4. Alert Subsystem
- **AlarmManager**: Control active buzzer
- Communication: GPIO
- Triggers on CO2 > 1000ppm threshold

## Data Flow
```
SCD41 Sensor → EnvironmentMonitor → Decision Logic
                                    ├─→ DisplayDriver → e-Paper
                                    └─→ AlarmManager → Buzzer
```

## Power Management
- E-Paper sleep mode between updates
- Configurable reading intervals for battery optimization
