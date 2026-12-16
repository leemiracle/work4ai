<!-- source: DeepWiki mcp.deepwiki.com · repo geo-tp/ESP32-Bit-Pirate · page 10 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/bit_pirate_uart.gif](images/bit_pirate_uart.gif)
- [images/bus_pirate_wiki.png](images/bus_pirate_wiki.png)
- [images/flasher.jpg](images/flasher.jpg)
- [images/m5sticks3.jpg](images/m5sticks3.jpg)
- [images/m5sticks3_s.jpg](images/m5sticks3_s.jpg)
- [images/pirate_assistant.gif](images/pirate_assistant.gif)
- [images/standalonemode_s.png](images/standalonemode_s.png)
- [images/t_displays3.jpg](images/t_displays3.jpg)
- [images/t_displays3_s.jpg](images/t_displays3_s.jpg)
- [lib/EEPROM_SPI_WE/src/EEPROM_SPI_WE.cpp](lib/EEPROM_SPI_WE/src/EEPROM_SPI_WE.cpp)
- [lib/EEPROM_SPI_WE/src/EEPROM_SPI_WE.h](lib/EEPROM_SPI_WE/src/EEPROM_SPI_WE.h)
- [lib/SmartRC-CC1101-Driver-Lib/ELECHOUSE_CC1101_SRC_DRV.cpp](lib/SmartRC-CC1101-Driver-Lib/ELECHOUSE_CC1101_SRC_DRV.cpp)
- [partitions/app4M_spiffs_4M_8MB.csv](partitions/app4M_spiffs_4M_8MB.csv)
- [src/Controllers/BluetoothController.cpp](src/Controllers/BluetoothController.cpp)
- [src/Controllers/BluetoothController.h](src/Controllers/BluetoothController.h)
- [src/Controllers/ExpanderController.h](src/Controllers/ExpanderController.h)
- [src/Controllers/I2cController.cpp](src/Controllers/I2cController.cpp)
- [src/Controllers/I2cController.h](src/Controllers/I2cController.h)
- [src/Controllers/SpiController.cpp](src/Controllers/SpiController.cpp)
- [src/Controllers/SpiController.h](src/Controllers/SpiController.h)
- [src/Controllers/SubGhzController.cpp](src/Controllers/SubGhzController.cpp)
- [src/Controllers/SubGhzController.h](src/Controllers/SubGhzController.h)
- [src/Controllers/UartController.cpp](src/Controllers/UartController.cpp)
- [src/Controllers/UartController.h](src/Controllers/UartController.h)
- [src/Controllers/UsbS3Controller.cpp](src/Controllers/UsbS3Controller.cpp)
- [src/Controllers/UsbS3Controller.h](src/Controllers/UsbS3Controller.h)
- [src/Controllers/UtilityController.cpp](src/Controllers/UtilityController.cpp)
- [src/Controllers/UtilityController.h](src/Controllers/UtilityController.h)
- [src/Data/AutoCompleteWords.h](src/Data/AutoCompleteWords.h)
- [src/Dispatchers/ActionDispatcher.cpp](src/Dispatchers/ActionDispatcher.cpp)
- [src/Dispatchers/ActionDispatcher.h](src/Dispatchers/ActionDispatcher.h)
- [src/Enums/ModeEnum.h](src/Enums/ModeEnum.h)
- [src/Providers/DependencyProvider.cpp](src/Providers/DependencyProvider.cpp)
- [src/Providers/DependencyProvider.h](src/Providers/DependencyProvider.h)
- [src/Services/BluetoothService.cpp](src/Services/BluetoothService.cpp)
- [src/Services/BluetoothService.h](src/Services/BluetoothService.h)
- [src/Services/I2cService.cpp](src/Services/I2cService.cpp)
- [src/Services/I2cService.h](src/Services/I2cService.h)
- [src/Services/SpiService.cpp](src/Services/SpiService.cpp)
- [src/Services/SpiService.h](src/Services/SpiService.h)
- [src/Services/SubGhzService.cpp](src/Services/SubGhzService.cpp)
- [src/Services/SubGhzService.h](src/Services/SubGhzService.h)
- [src/Services/UartService.cpp](src/Services/UartService.cpp)
- [src/Services/UartService.h](src/Services/UartService.h)
- [src/Services/UsbS3Service.cpp](src/Services/UsbS3Service.cpp)
- [src/Services/UsbS3Service.h](src/Services/UsbS3Service.h)
- [src/Shells/HelpShell.cpp](src/Shells/HelpShell.cpp)
- [src/Shells/HelpShell.h](src/Shells/HelpShell.h)
- [src/Shells/MouseShell.cpp](src/Shells/MouseShell.cpp)
- [src/Shells/MouseShell.h](src/Shells/MouseShell.h)
- [src/States/GlobalState.h](src/States/GlobalState.h)
- [src/Transformers/ArgTransformer.cpp](src/Transformers/ArgTransformer.cpp)
- [src/Transformers/ArgTransformer.h](src/Transformers/ArgTransformer.h)
- [src/Transformers/TerminalCommandTransformer.cpp](src/Transformers/TerminalCommandTransformer.cpp)
- [src/Transformers/TerminalCommandTransformer.h](src/Transformers/TerminalCommandTransformer.h)
- [src/Vendors/i2c_sniffer.cpp](src/Vendors/i2c_sniffer.cpp)
- [src/Vendors/i2c_sniffer.h](src/Vendors/i2c_sniffer.h)
- [webui/index.h](webui/index.h)
- [webui/scripts.h](webui/scripts.h)
- [webui/style.h](webui/style.h)

</details>



This glossary defines technical terms, abbreviations, and architectural concepts specific to the **ESP32 Bit Pirate** codebase. It serves as a reference for onboarding engineers to understand how system components relate to specific code entities.

## Core Architectural Concepts

### Dependency Injection (DI)
The system uses a manual dependency injection pattern centered around the `DependencyProvider`. This class acts as a singleton registry that instantiates and holds all services, controllers, shells, and managers.

*   **Implementation**: `DependencyProvider` [src/Providers/DependencyProvider.h:106-107]().
*   **Wiring**: Components are instantiated in the constructor [src/Providers/DependencyProvider.cpp:3-114]() and accessed via getter methods [src/Providers/DependencyProvider.h:114-200]().

### Action Dispatcher
The `ActionDispatcher` is the central engine of the firmware's runtime loop. It bridges user input (from serial or web) to the appropriate protocol controllers.

*   **Main Loop**: The `run()` method continuously polls for user actions and dispatches them [src/Dispatchers/ActionDispatcher.cpp:32-42]().
*   **Expansion**: It handles alias expansion [src/Dispatchers/ActionDispatcher.cpp:51](), bytecode instruction detection [src/Dispatchers/ActionDispatcher.cpp:54](), and command pipelining [src/Dispatchers/ActionDispatcher.cpp:73]().

### Global State
A singleton class (`GlobalState`) that maintains the persistent and volatile configuration of the device, including pin assignments for every protocol, baud rates, and the currently active mode.

*   **Definition**: `GlobalState` [src/States/GlobalState.h:11]().
*   **Access**: Accessed via `GlobalState::getInstance()` [src/States/GlobalState.h:186-189]().

---

## Data & Command Processing Terms

| Term | Definition | Code Entity |
| :--- | :--- | :--- |
| **TerminalCommand** | A structured object representing a parsed CLI command, containing a root (e.g., `write`), a subcommand (e.g., `0x50`), and raw arguments. | `TerminalCommand` [src/Transformers/TerminalCommandTransformer.h]() |
| **ByteCode** | A low-level instruction format inspired by the Bus Pirate, used for scripting raw protocol interactions (e.g., `[0xAA r:8]`). | `ByteCode` [src/Transformers/InstructionTransformer.h]() |
| **Alias** | A user-defined shortcut that expands a short string into a complex command pipeline. | `AliasManager` [src/Managers/AliasManager.h]() |
| **Pipeline** | The execution of multiple commands in sequence using the `||` delimiter. | `ActionDispatcher::dispatchPipelineCommands` [src/Dispatchers/ActionDispatcher.cpp:211]() |

### Command Flow Diagram
The following diagram illustrates how a string entered by a user is transformed into executable code.

**User Input to Execution Pipeline**
```mermaid
graph TD
    User["User Input String"] --> AD_RA["ActionDispatcher::getUserAction()"]
    AD_RA --> AM_EX["AliasManager::expand()"]
    AM_EX --> IT_IS["InstructionTransformer::isInstructionCommand()"]
    
    IT_IS -- "Yes (e.g. '[0x55]') " --> IT_TR["InstructionTransformer::transform()"]
    IT_TR --> AD_DI["ActionDispatcher::dispatchInstructions()"]
    
    IT_IS -- "No" --> TCT_IS["TerminalCommandTransformer::isRepeatCommand()"]
    TCT_IS -- "Yes" --> AD_DR["ActionDispatcher::dispatchRepeatCommands()"]
    
    TCT_IS -- "No" --> TCT_TR["TerminalCommandTransformer::transform()"]
    TCT_TR --> AD_DC["ActionDispatcher::dispatchCommand()"]
    
    AD_DC --> UC_HC["UtilityController::handleCommand()"]
    AD_DC --> PC_HC["ProtocolController::handleCommand()"]
```
**Sources:** [src/Dispatchers/ActionDispatcher.cpp:47-81](), [src/Providers/DependencyProvider.cpp:44-53]()

---

## Protocol & Service Terms

### Shells
In this codebase, a "Shell" is a sub-interactive mode within a controller. For example, `UartAtShell` provides a dedicated environment for interacting with AT commands, while `SpiFlashShell` provides specific commands for SPI flash chips.

*   **Examples**: `UartAtShell` [src/Shells/UartAtShell.h](), `I2cEepromShell` [src/Shells/I2cEepromShell.h]().

### Services
Services are the hardware abstraction layer (HAL) wrappers. They contain the logic for bit-banging or using ESP32 peripherals (RMT, MCPWM, SPI, I2C) to communicate with external hardware.

*   **Example (Sub-GHz)**: `SubGhzService` manages the CC1101 radio via SPI [src/Services/SubGhzService.cpp:6-60]().

### Controllers
Controllers handle the CLI logic for a specific mode. They receive `TerminalCommand` objects and decide which `Service` methods to call or which `Shell` to launch.

*   **Example (UART)**: `UartController::handleCommand` [src/Controllers/UartController.cpp:39-61]().

### System Component Relationship
This diagram shows how the `DependencyProvider` wires the high-level Controllers to the low-level Services.

**Architectural Layering**
```mermaid
graph RL
    subgraph "Interface Layer"
        TV["ITerminalView (Serial/Web)"]
        DV["IDeviceView (Screen/OLED)"]
    end

    subgraph "Controller Layer"
        UC["UtilityController"]
        PC["UartController"]
        IC["I2cController"]
        SC["SubGhzController"]
    end

    subgraph "Service Layer (HAL)"
        PS["PinService"]
        US["UartService"]
        IS["I2cService"]
        SS["SubGhzService"]
    end

    UC --> PS
    PC --> US
    IC --> IS
    SC --> SS
    
    PC -.-> TV
    PC -.-> DV
```
**Sources:** [src/Providers/DependencyProvider.cpp:92-114](), [src/Controllers/UartController.h:21-32](), [src/Controllers/UtilityController.h:22-35]()

---

## Hardware & Protocol Specifics

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **HiZ** | High Impedance mode. The default safe state where all pins are inputs. | `ModeEnum::HIZ` [src/Enums/ModeEnum.h]() |
| **Sniffer** | A passive monitoring mode. For I2C, this uses a specialized ISR-based sniffer. | `i2c_sniffer_begin` [src/Vendors/i2c_sniffer.cpp:98]() |
| **RMT** | Remote Control peripheral of the ESP32, used for Sub-GHz and Infrared timing. | `SubGhzService::startRawSniffer` [src/Services/SubGhzService.cpp:150]() |
| **NVS** | Non-Volatile Storage. Used to persist WiFi settings and pin configurations. | `NvsService` [src/Services/NvsService.h]() |
| **LittleFS** | The on-flash file system used to store `.sub`, `.ir`, and web UI files. | `LittleFsService` [src/Services/LittleFsService.h]() |
| **GDO0** | A General Digital Output pin on the CC1101 radio used for data interrupts. | `GlobalState::getSubGhzGdoPin` [src/States/GlobalState.h:139]() |

---

## UI & Terminal Terms

### TerminalView vs. DeviceView
*   **ITerminalView**: Abstraction for the command-line interface (Serial or WebSocket). Used for `print` and `println` [src/Interfaces/ITerminalView.h]().
*   **IDeviceView**: Abstraction for the physical hardware display (e.g., M5 Cardputer screen). Used for rendering pinouts and logic traces [src/Interfaces/IDeviceView.h]().

### Echo Filter
A mechanism in the Web UI to prevent the terminal from displaying the same characters twice (once when typed and once when echoed by the ESP32).
*   **Implementation**: `ECHO_FILTER_WINDOW_MS` in `scripts_js` [webui/scripts.h:15]().

### Pirate Assistant
The AI integration using the Gemini API to translate natural language into Bit Pirate commands.
*   **Context**: Defined in the `GEMINI_TRANSLATOR_CONTEXT` [webui/scripts.h:17-52]().

**Sources:**
- [src/Providers/DependencyProvider.cpp:3-114]()
- [src/Dispatchers/ActionDispatcher.cpp:32-81]()
- [src/States/GlobalState.h:11-189]()
- [src/Controllers/UartController.cpp:39-61]()
- [src/Services/SubGhzService.cpp:6-150]()
- [webui/scripts.h:1-52]()
- [src/Shells/HelpShell.cpp:98-121]()