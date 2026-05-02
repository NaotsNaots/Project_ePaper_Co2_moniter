```mermaid
stateDiagram-v2
    [*] --> SystemInit
    
    SystemInit --> ConfigLoad : Init Success
    SystemInit --> Error : Init Failed
    
    ConfigLoad --> MainLoop : Config Loaded
    
    state MainLoop {
        [*] --> LoopStart
        LoopStart --> CheckSensorTimer : Every 1s
        
        state CheckSensorTimer <<choice>>
        CheckSensorTimer --> ReadSensor : 5s Elapsed
        CheckSensorTimer --> CheckThreshold : Timer Not Elapsed
        
        state ReadSensor {
            [*] --> I2CRead
            I2CRead --> ParseData : Data Received
        }
        
        ReadSensor --> CheckThreshold : Sensor Data Ready
        
        state CheckThreshold {
            [*] --> JudgeCO2
            JudgeCO2 --> DetermineLevelNormal : CO2 < 800
            JudgeCO2 --> DetermineLevelWarning : 800 ≤ CO2 < 1000
            JudgeCO2 --> DetermineLevelCritical : CO2 ≥ 1000
        }
        
        CheckThreshold --> CheckDisplayTimer : Threshold Checked
        
        state CheckDisplayTimer <<choice>>
        CheckDisplayTimer --> DisplayUpdate : 60s Elapsed
        CheckDisplayTimer --> LoopEnd : Timer Not Elapsed
        
        state DisplayUpdate {
            [*] --> SelectLayout
            SelectLayout --> RenderNormal : NORMAL/WARNING Level
            SelectLayout --> RenderAlert : CRITICAL Level
            
            state RenderNormal {
                [*] --> LoadIcons
                LoadIcons --> PasteIcons
                PasteIcons --> DrawActionText
            }
            
            state RenderAlert {
                [*] --> LoadAlertIcon
                LoadAlertIcon --> PasteAlert
                PasteAlert --> DrawAlertText
            }
        }
        
        DisplayUpdate --> TransferSPI : Image Rendered
        TransferSPI --> EPaperSleep : Transfer Complete
        EPaperSleep --> AlarmCheck
        
        state AlarmCheck <<choice>>
        AlarmCheck --> TriggerBuzzer : CO2 ≥ 1000
        AlarmCheck --> LoopEnd : Normal/Warning
        
        TriggerBuzzer --> LoopEnd : Buzzer Complete
        
        LoopEnd --> LoopStart : 1s Interval
    }
    
    MainLoop --> MainLoop : Continuous Loop
    MainLoop --> Shutdown : Stop Signal
    
    Error --> Shutdown
    Shutdown --> [*]
```