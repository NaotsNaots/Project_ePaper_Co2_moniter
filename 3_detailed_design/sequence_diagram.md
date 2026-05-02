# シーケンス図 - ePaper CO2 Monitor

## 1. システム起動フロー

```mermaid
sequenceDiagram
    participant Main
    participant SystemInitializer
    participant ConfigManager
    participant EnvironmentMonitor
    participant Logger

    Main ->> SystemInitializer: initialize()

    SystemInitializer ->> SystemInitializer: _init_i2c()
    SystemInitializer ->> SystemInitializer: _init_spi()
    SystemInitializer ->> SystemInitializer: _init_gpio()
    SystemInitializer ->> SystemInitializer: _verify_sensors()

    alt Initialization Success
        SystemInitializer ->> Logger: info("System Ready")
        SystemInitializer -->> Main: return True

        Main ->> ConfigManager: load_config()
        ConfigManager -->> Main: config dict

        Main ->> EnvironmentMonitor: run()
        Note over EnvironmentMonitor: メインループ開始
    else Initialization Failed
        SystemInitializer ->> Logger: error("Init Failed")
        SystemInitializer -->> Main: return False
        Main ->> Main: Exit with Error
    end
```

---

## 2. メインループ - 周期的センサー読取・判定・表示

```mermaid
sequenceDiagram

    participant SD as SensorDriver　(5s周期)
    participant SCD41 as Scd4xDevice<br/>(sensirion-i2c-scd4x)
    participant TC as ThresholdChecker
    participant DD as DisplayDriver　(60s周期)
    participant AM as AlarmManager
    participant Logger

    loop Every 1 second
        EnvironmentMonitor ->> EnvironmentMonitor: Check timers

        opt Every 5 seconds (センサー読取)
            EnvironmentMonitor ->> SD: get_data(timeout=10)
            loop 100ms polling (max 10s)
                SD ->> SCD41: get_data_ready_status()
                SCD41 -->> SD: True / False
            end
            SD ->> SCD41: read_measurement()
            SCD41 -->> SD: (SignalCo2, SignalTemperature, SignalHumidity)
            SD ->> SD: Build dict {co2_ppm, temperature_c, humidity_percent, timestamp}
            SD -->> EnvironmentMonitor: dict
            EnvironmentMonitor ->> Logger: info("Sensor: CO2=...")
        end

        opt Every iteration (閾値判定)
            EnvironmentMonitor ->> TC: check(co2_ppm)
            alt CO2 < 800 ppm
                TC -->> EnvironmentMonitor: ("NORMAL", green_gray)
            else 800 <= CO2 < 1000 ppm
                TC -->> EnvironmentMonitor: ("WARNING", medium_gray)
            else CO2 >= 1000 ppm
                TC -->> EnvironmentMonitor: ("CRITICAL", dark_gray)
            end
            EnvironmentMonitor ->> Logger: info("Alert Level: ...")
        end

        opt Every 60 seconds (表示更新)
            EnvironmentMonitor ->> DD: render_normal(data, level)
            opt Alert Level = "CRITICAL"
                EnvironmentMonitor ->> DD: render_alert("CRITICAL", "CO2 High")
            end

            DD ->> DD: _draw_icon_grid(data)
            DD ->> DD: _transfer_to_spi(image)
            DD -->> EnvironmentMonitor: Display Updated

            EnvironmentMonitor ->> DD: sleep()
            DD ->> DD: GPIO 17 Control (e-Paper Sleep)
            DD -->> EnvironmentMonitor: e-Paper Sleeping

            EnvironmentMonitor ->> Logger: info("Display Updated")
        end

        opt Alert Condition Met (CO2 > 1000)
            EnvironmentMonitor ->> AM: trigger_alert("CRITICAL")
            AM ->> AM: _beep(3)
            AM -->> EnvironmentMonitor: Beep Complete
            EnvironmentMonitor ->> Logger: warning("ALARM: CO2 CRITICAL")
        end

        EnvironmentMonitor ->> Logger: debug("Loop Complete")
    end
```

---

## 3. 表示更新フロー（詳細）- 通常時 vs アラート時

```mermaid
sequenceDiagram
    
    participant EM as EnvironmentMonitor
    participant DD as DisplayDriver
    participant Pillow as Pillow<br/>(Image Draw)
    participant SPI as SPI Bus

    opt 通常時レイアウト（CO2 < 1000ppm）
        EM ->> DD: render_normal(data, level)
        DD ->> DD: _draw_icon_grid(data, level)

        DD ->> Pillow: Image.new('L', (296, 128), 255)
        Pillow -->> DD: blank_image (white 296x128)

        DD ->> DD: icons = _get_status_icons(data)
        Note over DD: Returns list of 3 BMP filenames
        
        DD ->> DD: Loop for i=0,1,2 (CO2, Temp, Humidity)
        DD ->> DD: _load_icon(icons[i])
        DD ->> Pillow: Image.open(co2_ok.bmp/temp_ok.bmp/humidity_ok.bmp)
        Pillow -->> DD: icon_image (80x80 RGBA)
        
        DD ->> Pillow: icon.convert('L')
        Pillow -->> DD: grayscale_icon (80x80 L-mode)
        
        DD ->> Pillow: icon.resize((80, 80))
        Pillow -->> DD: resized_icon
        
        DD ->> Pillow: image.paste(resized_icon, (x_center, y_center))
        Note over Pillow: x_center: 28 (col 0), 115 (col 1), 202 (col 2)<br/>y_center: 24 (vertical center)

        DD ->> DD: _get_action_text(data, level)
        Note over DD: Returns action string (e.g., "OK", "VENTILATE")
        
        DD ->> Pillow: draw.text((5, 112), action_text, fill=0)
        Pillow -->> DD: rendered_image

        DD ->> DD: _transfer_to_spi(rendered_image)
        DD ->> SPI: epd.display(epd.getbuffer(image))
        SPI ->> SPI: e-Paper Update Display (296x128)

        DD ->> DD: sleep()
        DD ->> SPI: epd.sleep()
        SPI ->> SPI: e-Paper Sleep Mode
    end

    opt アラート時レイアウト（CO2 >= 1000ppm）
        EM ->> DD: render_alert(level, reason)
        DD ->> DD: _draw_alert(level, reason)

        DD ->> Pillow: Image.new('L', (296, 128), 255)
        Pillow -->> DD: blank_image (white 296x128)

        DD ->> DD: _load_icon('co2_alert.bmp')
        DD ->> Pillow: Image.open(co2_alert.bmp)
        Pillow -->> DD: alert_img (80x80 RGBA)
        
        DD ->> Pillow: alert_img.convert('L')
        Pillow -->> DD: grayscale_alert (80x80 L-mode)
        
        DD ->> Pillow: alert_img.resize((80, 80))
        Pillow -->> DD: resized_alert
        
        DD ->> Pillow: image.paste(resized_alert, (108, 24))
        Note over Pillow: Center position: (108, 24)

        DD ->> Pillow: draw.text((5, 112), reason, fill=0, font=ALERT_FONT)
        Note over Pillow: ALERT_FONT: 18pt DejaVuSans-Bold<br/>Example text: "CO2: 1200ppm - VENTILATE!"
        Pillow -->> DD: rendered_alert

        DD ->> DD: _transfer_to_spi(rendered_alert)
        DD ->> SPI: epd.display(epd.getbuffer(image))
        SPI ->> SPI: e-Paper Update Display (296x128)

        DD ->> DD: sleep()
        DD ->> SPI: epd.sleep()
        SPI ->> SPI: e-Paper Sleep Mode
    end
```

---

## 4. ブザーアラート実行フロー

```mermaid
sequenceDiagram
    
    participant AM as AlarmManager
    participant GPIO as GPIO 4<br/>(Buzzer)
    participant Timer as System Timer

    EnvironmentMonitor ->> AM: trigger_alert("CRITICAL")

    AM ->> AM: level = "CRITICAL"
    AM ->> AM: beep_count = 3
    AM ->> AM: beep_duration = 100ms
    AM ->> AM: beep_interval = 500ms

    loop 3回ビープ
        AM ->> GPIO: set_high()
        GPIO ->> GPIO: Buzzer ON

        AM ->> Timer: sleep(100ms)

        AM ->> GPIO: set_low()
        GPIO ->> GPIO: Buzzer OFF

        alt 最後の1回ではない
            AM ->> Timer: sleep(500ms) # 次のビープまで待機
        end
    end

    AM -->> EnvironmentMonitor: Alarm Complete
```

---

## 5. エラーハンドリング - センサー読取失敗時

```mermaid
sequenceDiagram
    
    participant SD as SensorDriver
    participant SCD41 as Scd4xDevice<br/>(sensirion-i2c-scd4x)
    participant Logger

    EnvironmentMonitor ->> SD: get_data(timeout=10)

    alt センサー未初期化 (sensor is None)
        SD ->> Logger: error("Sensor not initialized")
        SD -->> EnvironmentMonitor: None

    else データ準備タイムアウト (10秒以内に ready=True 未達)
        SD ->> Logger: debug("Sensor data not ready after timeout")
        SD -->> EnvironmentMonitor: None
        EnvironmentMonitor ->> EnvironmentMonitor: Skip this cycle, retry next 5s

    else read_measurement() 例外
        SCD41 -->> SD: raise Exception
        SD ->> Logger: error("Sensor read failed: <詳細>")
        SD -->> EnvironmentMonitor: None
        EnvironmentMonitor ->> EnvironmentMonitor: Skip this cycle, retry next 5s

    else 正常
        SD -->> EnvironmentMonitor: {co2_ppm, temperature_c, humidity_percent, timestamp}
    end
```

---

## 6. SensorDriver 初期化・測定開始フロー

```mermaid
sequenceDiagram
    participant SD as SensorDriver
    participant LI2C as LinuxI2cTransceiver<br/>(sensirion-i2c-driver)
    participant SCD41 as Scd4xDevice<br/>(sensirion-i2c-scd4x)
    participant Logger

    Note over SD: __init__ → _initialize_sensor()
    SD ->> LI2C: LinuxI2cTransceiver('/dev/i2c-1')
    SD ->> SD: I2cChannel(connection, addr=0x62, crc=CRC8(0x31))
    SD ->> SCD41: Scd4xDevice(channel)
    SCD41 -->> SD: sensor instance
    SD ->> Logger: info("SCD41 sensor initialized successfully")

    Note over SD: start_measurement()
    SD ->> SCD41: wake_up()
    SD ->> SCD41: stop_periodic_measurement()
    SD ->> SD: sleep(0.5s)
    SD ->> SCD41: start_periodic_measurement()
    SD ->> Logger: info("SCD41 periodic measurement started")

    Note over SD: stop_measurement()
    SD ->> SCD41: stop_periodic_measurement()
    SD ->> Logger: info("SCD41 measurement stopped")
```

---

## 7. 設定パラメータ読取（初期化時）

```mermaid
sequenceDiagram
    participant Main
    participant ConfigManager as ConfigMgr
    participant settings.py as settings.py<br/>(Python module)
    

    Main ->> ConfigManager: load_config()

    ConfigManager ->> settings.py: Import settings

    settings.py ->> settings.py: Parse all constants

    ConfigManager ->> ConfigManager: Extract:<br/>GPIO pins<br/>I2C/SPI params<br/>Thresholds<br/>Intervals

    ConfigManager -->> Main: config dict

    Main ->> EnvironmentMonitor: __init__(config)
    EnvironmentMonitor ->> EnvironmentMonitor: Store:<br/>GPIO 2/3 (I2C)<br/>GPIO 10/11/8/25/17/24 (SPI)<br/>GPIO 4 (Buzzer)<br/>Thresholds<br/>Intervals
```

---

## 8. ログ出力フロー（全モジュールから呼び出し）

```mermaid
sequenceDiagram
    participant Module as Any Module<br/>(SD/TC/DD/AM)
    participant Logger
    participant stdout as stdout
    participant LogFile as Log File<br/>(logs/)

    Module ->> Logger: info("Message")

    Logger ->> Logger: Format:<br/>timestamp + level + msg

    Logger ->> stdout: print(formatted)
    stdout ->> stdout: Display on Terminal

    alt Log Level >= Threshold
        Logger ->> LogFile: write(formatted)
        LogFile ->> LogFile: Append to file
    end
```

---

## 9. スケジュール概観（実行周期）

```
Time      | 0s   | 1s   | 2s   | 3s   | 4s   | 5s   | 6s  | ... | 60s  |
──────────┼──────┼──────┼──────┼──────┼──────┼──────┼────┼─────┼──────┤
Loop(1s)  | ✓    | ✓    | ✓    | ✓    | ✓    | ✓    | ✓   | ... | ✓    |
Sensor(5s)|      |      |      |      |      | ✓    |     | ... | ✓    |
Display   |      |      |      |      |      |      |     | ... | ✓    |
(60s)     |      |      |      |      |      |      |     | ... |      |

Legend: ✓ = Function Executes
```

