```mermaid
graph TD
    subgraph Power
        BAT[エネループ / Mobile Battery] --> PWR_IN[USB Type-C / 5V Rail]
    end

    subgraph Raspberry_Pi_4B
        CPU[Broadcom BCM2711]
        OS[Raspberry Pi OS]
    end

    subgraph Sensors_I2C
        SCD41["SCD41 CO2/Temp/Hum (I2C Addr: 0x62)<br/>(sensirion-i2c-scd4x lib)"]
    end

    subgraph UI_SPI
        EPD[2.9inch e-Paper]
    end

    subgraph Alert_GPIO
        BUZ[Passive Buzzer]
    end

    PWR_IN --> CPU
    CPU <-->|I2C| SCD41
    CPU -->|SPI| EPD
    CPU -->|GPIO| BUZ
```