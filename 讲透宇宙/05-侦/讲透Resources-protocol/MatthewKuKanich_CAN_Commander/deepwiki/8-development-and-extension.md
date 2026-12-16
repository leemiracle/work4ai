<!-- source: DeepWiki mcp.deepwiki.com · repo MatthewKuKanich/CAN_Commander · page 8 Development and Extension · fetched 2026-11-16 -->

# Development and Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js](AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js)
- [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino](ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino)
- [CANCommander/BitTracker.ino](CANCommander/BitTracker.ino)
- [CANCommander/DataReverseTool.ino](CANCommander/DataReverseTool.ino)
- [CANCommander/FetchAllUniqueCANID.ino](CANCommander/FetchAllUniqueCANID.ino)

</details>



This guide provides developers with the information needed to extend, modify, or contribute to the CAN Commander toolkit. It covers the architecture, extension points, and development workflows for all environments within the repository. For user guides and operational instructions, see [CAN Commander Overview](#1).

## System Architecture

Before extending the CAN Commander system, it's important to understand its architecture and how different components interact.

```mermaid
graph TD
    subgraph "CAN_Commander Core"
        Main["main loop()"] --> ModeSwitcher["Mode Switching Logic"]
        ModeSwitcher --> Modes["Mode Handlers"]
        Modes --> CANInterface["MCP2515 Interface"]
        Modes --> SerialInterface["Serial Interface"]
    end
    
    subgraph "Modes"
        Modes --> MODE_READ_ALL["canRead()"]
        Modes --> MODE_WRITE["canWrite()"]
        Modes --> MODE_SPEEDTEST["canSpeedtest()"]
        Modes --> MODE_READ_FILTERED["canRead() with filters"]
        Modes --> MODE_VALTRACKER["canValTracker()"]
        Modes --> MODE_PID_MANAGER["managePID()"]
    end
    
    subgraph "Hardware Interface"
        CANInterface --> CANBus["CAN Bus"]
        SerialInterface --> User["User Input/Output"]
    end
    
    subgraph "Extension Points"
        AddMode["Add New Mode"]
        ExtendExistingMode["Extend Existing Mode"]
        AddProtocol["Add Protocol Support"]
        NewHardware["Support New Hardware"]
    end
    
    AddMode --> ModeSwitcher
    ExtendExistingMode --> Modes
    AddProtocol --> CANInterface
    NewHardware --> CANInterface
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:52-61](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:145-215]()

## Development Environment Setup

### Prerequisites

- Arduino IDE (1.8.x or later)
- ESP32 Board Support Package (for ESP32 tools)
- React Native environment (for Android app)
- Basic knowledge of C/C++ and embedded systems
- MCP2515 CAN Controller library

### Board-Specific Configurations

```mermaid
flowchart LR
    subgraph "Development Environments"
        Arduino["Arduino IDE"] --> ArduinoUno["Arduino Uno/Nano"]
        Arduino --> RP2040["Raspberry Pi Pico (RP2040)"]
        PlatformIO["PlatformIO"] --> ESP32["ESP32"]
        AndroidStudio["Android Studio"] --> BLEApp["Android BLE App"]
    end
    
    subgraph "Hardware Configurations"
        ArduinoUno --> MCP2515["MCP2515 CAN Controller"]
        RP2040 --> MCP2515
        ESP32 --> NativeCANController["Native CAN Controller"]
    end
    
    subgraph "Libraries"
        ArduinoUno --> SPI["SPI Library"]
        RP2040 --> SPI
        ESP32 --> ESP32CAN["esp32_can Library"]
        MCP2515 --> mcp2515Lib["mcp2515 Library"]
    end
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:6-14](), [CANCommander/BitTracker.ino:4](), [CANCommander/DataReverseTool.ino:4]()

## Extending CAN Commander with New Modes

The core of CAN Commander is built around a mode system. Adding a new mode is one of the most common ways to extend functionality.

### Mode Structure

```mermaid
classDiagram
    class Mode {
        <<enum>>
        MODE_NONE
        MODE_READ_ALL
        MODE_READ_FILTERED
        MODE_WRITE
        MODE_SPEEDTEST
        MODE_VALTRACKER
        MODE_PID_MANAGER
        MODE_YOUR_NEW_MODE
    }
    
    class setup {
        initialize hardware
        prompt for mode selection
        set initial mode
    }
    
    class loop {
        check for mode change
        execute current mode
        reset watchdog
    }
    
    setup --> Mode : sets
    loop --> Mode : uses
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:52-61](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:67-143](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:145-215]()

### Steps to Add a New Mode

1. Add a new mode to the `Mode` enum
2. Create a handler function for your mode
3. Update the mode selection in `setup()`
4. Add your mode case to the switch statement in `loop()`
5. Implement your mode's functionality

Example code to add a new mode (placeholder references, not actual code):

1. Add to the Mode enum:
   ```cpp
   enum Mode
   {
     MODE_NONE,
     MODE_READ_ALL,
     MODE_READ_FILTERED,
     MODE_WRITE,
     MODE_SPEEDTEST,
     MODE_VALTRACKER,
     MODE_PID_MANAGER,
     MODE_YOUR_NEW_MODE  // Add your new mode here
   };
   ```

2. Create a handler function:
   ```cpp
   void yourNewModeHandler() {
     // Your implementation here
   }
   ```

3. Update setup() to include your mode in the menu:
   ```cpp
   Serial.println("7: Your New Mode Description");
   
   // In the switch statement
   case 7:
     currentMode = MODE_YOUR_NEW_MODE;
     Serial.println("Your New Mode selected.");
     mcp2515.setNormalMode();
     break;
   ```

4. Add to the switch in loop():
   ```cpp
   case MODE_YOUR_NEW_MODE:
     yourNewModeHandler();
     break;
   ```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:86-142](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:145-215]()

## Data Flow Architecture

Understanding the data flow is crucial for extending CAN Commander functionality.

```mermaid
sequenceDiagram
    participant User
    participant SerialInterface
    participant ModeHandler
    participant MCP2515
    participant CANBus
    
    User->>SerialInterface: Select Mode
    SerialInterface->>ModeHandler: Set currentMode
    loop Every loop() execution
        ModeHandler->>MCP2515: Read/Write CAN Messages
        MCP2515->>CANBus: Transmit/Receive
        MCP2515->>ModeHandler: Return Message Data
        ModeHandler->>SerialInterface: Format & Display Results
        SerialInterface->>User: Show Output
    end
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:145-215](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:245-285]()

## ESP32 Tools Extension

The ESP32 environment contains specialized analysis tools that can also be extended.

### BitTracker Tool

BitTracker monitors a specific CAN ID and displays binary representations of its data bytes. To customize:

1. Modify the `CAN_ID_FILTER` definition to track a different CAN ID
2. Adjust the display format in `printFrameBits()` and `printByteInBinary()`
3. Add additional analysis or filtering logic

Sources: [CANCommander/BitTracker.ino:1-65]()

### DataReverseTool Extension

The DataReverseTool helps with reverse engineering CAN data through calibration and monitoring phases.

```mermaid
stateDiagram-v2
    [*] --> Calibration
    Calibration --> Monitoring: after calibrationTime
    Monitoring --> ReadMode: user selects 'r'
    Monitoring --> [*]: after monitoringTime
    ReadMode --> [*]: user selects 'c'
    
    Calibration: Calibration Phase
    Calibration: - Collect baseline data
    Calibration: - Identify stable values
    
    Monitoring: Monitoring Phase
    Monitoring: - Detect value changes
    Monitoring: - Report variations
    
    ReadMode: Read Mode
    ReadMode: - Filter specific CAN ID
    ReadMode: - Monitor selected bytes
```

To extend:
1. Modify the phase durations (`calibrationTime` and `monitoringTime`)
2. Add new analysis algorithms to detect patterns
3. Implement additional visualization methods
4. Add export functionality for captured data

Sources: [CANCommander/DataReverseTool.ino:1-255]()

## Android App Extension

The Android BLE application can be extended to add new functionality for remote CAN bus interaction.

### Current Architecture

```mermaid
flowchart TD
    subgraph "Android App"
        App["App.js"] --> BLEManager["BleManager"]
        BLEManager --> DiscoveryHandler["handleDiscoverPeripheral()"]
        BLEManager --> ConnectionHandler["connectToArduino()"]
        ConnectionHandler --> CommandHandler["toggleLED() / Other Commands"]
    end
    
    subgraph "Arduino Device"
        BLEModule["HC-05 Module"] --> ArduinoController["CAN Commander"]
        ArduinoController --> MCP2515["MCP2515 CAN Controller"]
    end
    
    BLEManager --- BLEModule
```

Extension opportunities:
1. Add comprehensive UI for all CAN Commander modes
2. Implement real-time data visualization
3. Add support for configuration saving and loading
4. Implement batch command sending

Sources: [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js:1-116]()

## Cross-Environment Compatibility

When extending CAN Commander, maintain compatibility across environments:

| Feature | Arduino | ESP32 | Android | Flipper Zero |
|---------|---------|-------|---------|--------------|
| CAN Speed | 125/500 Kbps | 500 Kbps | Via BLE | TBD |
| Hardware | MCP2515 | Native CAN | N/A | Custom |
| Filtering | Software/Hardware | Software | N/A | TBD |
| Real-time Capability | Limited | Better | UI only | TBD |
| Extend By | Adding Modes | Adding Analysis | UI Features | Custom Apps |

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:83](), [CANCommander/BitTracker.ino:19](), [CANCommander/DataReverseTool.ino:110]()

## Watchdog Timer Usage

The system uses watchdog timers for stability. When extending, ensure proper watchdog handling:

```mermaid
flowchart LR
    setup["setup()"] --> InitWDT["Initialize Watchdog Timer"]
    loop["loop()"] --> ResetWDT["Reset Watchdog Timer"]
    ErrorHandler["Error Condition"] --> TriggerReset["Trigger Reset via resetDevice()"]
    
    subgraph "Platform Specific"
        InitWDT --> ESP32WDT["ESP32: esp_task_wdt_init()"]
        InitWDT --> AVRWDT["AVR: wdt_disable()"]
        ResetWDT --> ESP32Reset["ESP32: esp_task_wdt_reset()"]
        TriggerReset --> ESP32Trigger["ESP32: esp_task_wdt_init(1, true)"]
        TriggerReset --> AVRTrigger["AVR: wdt_enable(WDTO_15MS)"]
    end
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:10-16](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:70-76](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:217-219](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:222-230]()

## PID Manager Extension

The PID Manager module can be extended to support additional diagnostic parameters:

1. Add new PIDs to the definitions at the top of the file
2. Implement the corresponding parsing logic in `managePID()`
3. Update the PID selection menu in `setupPID()`

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:18-44](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:548-587](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:616-713]()

## Best Practices for Extension

1. **Modularity**: Keep new functionality in separate functions
2. **Memory Efficiency**: Be mindful of memory constraints on Arduino platforms
3. **Error Handling**: Implement proper error checks and recovery mechanisms
4. **Documentation**: Add clear comments using Doxygen-style format
5. **Consistent Style**: Follow the existing code style and naming conventions
6. **Testing**: Test on actual hardware before submitting changes

## Contributing to the Project

1. Fork the repository
2. Create a new branch for your feature
3. Develop and test your changes
4. Submit a pull request with a clear description of the changes
5. Update documentation to reflect your changes

## Conclusion

The CAN Commander provides multiple extension points across its environments. By understanding the architecture and following the extension guidelines, developers can add new features while maintaining compatibility and stability.