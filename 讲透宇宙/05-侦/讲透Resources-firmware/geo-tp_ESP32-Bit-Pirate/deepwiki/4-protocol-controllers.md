<!-- source: DeepWiki mcp.deepwiki.com · repo geo-tp/ESP32-Bit-Pirate · page 4 Protocol Controllers · fetched 2026-11-16 -->

# Protocol Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Controllers/ExpanderController.h](src/Controllers/ExpanderController.h)
- [src/Dispatchers/ActionDispatcher.cpp](src/Dispatchers/ActionDispatcher.cpp)
- [src/Dispatchers/ActionDispatcher.h](src/Dispatchers/ActionDispatcher.h)
- [src/Enums/ModeEnum.h](src/Enums/ModeEnum.h)
- [src/Providers/DependencyProvider.cpp](src/Providers/DependencyProvider.cpp)
- [src/Providers/DependencyProvider.h](src/Providers/DependencyProvider.h)
- [src/Shells/HelpShell.h](src/Shells/HelpShell.h)
- [src/Transformers/InstructionTransformer.cpp](src/Transformers/InstructionTransformer.cpp)
- [src/Transformers/InstructionTransformer.h](src/Transformers/InstructionTransformer.h)

</details>



Protocol Controllers are the specialized handlers responsible for managing specific communication modes (e.g., UART, SPI, I2C). When the `ActionDispatcher` identifies a command intended for the active mode, it delegates execution to the corresponding controller [src/Dispatchers/ActionDispatcher.cpp:107-182](). These controllers orchestrate interactions between the user terminal, hardware services, and specialized shells.

## System Overview

The firmware operates as a multi-mode system where only one protocol mode is active at a time. Modes are defined in the `ModeEnum` [src/Enums/ModeEnum.h:7-34]() and mapped to human-readable strings via `ModeEnumMapper` [src/Enums/ModeEnum.h:36-118]().

### Mode Selection and Lifecycle
Users switch modes using the `mode` or `m` command. This process is handled by the `UtilityController` and managed by the `ActionDispatcher` [src/Dispatchers/ActionDispatcher.cpp:88-94](). 

1. **De-configuration**: The system releases resources from the current mode (e.g., detaching interrupts or releasing pins).
2. **Re-configuration**: The new controller initializes its required pins and hardware peripherals through its associated Service.
3. **UI Update**: The terminal prompt and device view (pinout display) are updated to reflect the new mode [src/Dispatchers/ActionDispatcher.cpp:149-151]().

### Controller Hierarchy
The following diagram illustrates how the `DependencyProvider` wires controllers to their respective services and shells.

**Protocol Controller Architecture**
```mermaid
graph TD
    DP["DependencyProvider"] -- "instantiates" --> UC["UartController"]
    DP -- "instantiates" --> SC["SpiController"]
    DP -- "instantiates" --> IC["I2cController"]
    
    UC -- "uses" --> US["UartService"]
    UC -- "uses" --> UAS["UartAtShell"]
    
    SC -- "uses" --> SS["SpiService"]
    SC -- "uses" --> SFS["SpiFlashShell"]
    
    IC -- "uses" --> IS["I2cService"]
    IC -- "uses" --> IES["I2cEepromShell"]
    
    US -- "interacts" --> Hardware["ESP32-S3 Peripherals"]
    SS -- "interacts" --> Hardware
    IS -- "interacts" --> Hardware

    subgraph "Code Entities"
    UC
    SC
    IC
    US
    SS
    IS
    end
```
**Sources:** [src/Providers/DependencyProvider.cpp:91-115](), [src/Providers/DependencyProvider.h:156-181]()

---

## ByteCode Instruction Interface

A core feature of the Bit Pirate is the ability to execute low-level bus operations using "Instruction" syntax (e.g., `[ 0x55 r:4 ]`).

### Instruction Parsing
The `InstructionTransformer` identifies commands starting with `[` (Bus Start), `{` (Macro), or `>` (Bus Write) [src/Transformers/InstructionTransformer.cpp:159-168](). It tokenizes the input and converts it into a vector of `ByteCode` objects [src/Transformers/InstructionTransformer.cpp:97-146]().

### Supported Syntax
* **Data**: Hex (`0xAA`), Decimal (`170`), or String literals (`"Hello"`).
* **Repetition**: Symbols followed by a colon (e.g., `r:10` to read 10 bytes) [src/Transformers/InstructionTransformer.cpp:207-228]().
* **Bus Syntax**: `[` and `]` typically represent Start and Stop conditions for protocols like I2C or SPI CS assertions [src/Transformers/InstructionTransformer.cpp:100-143]().

**Sources:** [src/Transformers/InstructionTransformer.h:12-32](), [src/Transformers/InstructionTransformer.cpp:3-95]()

---

## Protocol Groups

The following protocol groups are implemented as distinct controllers. Each group provides a standard set of commands for bus interaction, sniffing, and device-specific shells.

### 4.1 [UART & Half-Duplex UART](#4.1)
Managed by `UartController` and `HdUartController`. Supports standard asynchronous serial communication, autobaud detection, and XMODEM transfers. It includes an `UartAtShell` for interacting with Hayes-compatible modems and an `UartEmulationShell`.
**Sources:** [src/Providers/DependencyProvider.cpp:92,97](), [src/Shells/HelpShell.h:23-24]()

### 4.2 [SPI & SPI Flash/EEPROM](#4.2)
Managed by `SpiController`. Provides master/slave transactions and passive sniffing. It features specialized shells for JEDEC ID detection and raw hex editing of SPI Flash and EEPROM chips.
**Sources:** [src/Providers/DependencyProvider.cpp:98](), [src/Shells/HelpShell.h:26]()

### 4.3 [I2C](#4.3)
Managed by `I2cController`. Features include bus scanning, address identification, and a dedicated `I2cEepromShell`. It also supports advanced features like bus jamming and health analysis.
**Sources:** [src/Providers/DependencyProvider.cpp:93](), [src/Shells/HelpShell.h:25]()

### 4.4 [1-Wire, 2-Wire & 3-Wire Protocols](#4.4)
Includes `OneWireController` (for iButton and DS2431), `TwoWireController` (SmartCards), and `ThreeWireController` (93C46 series EEPROMs). Each includes specialized shells for reading and cloning device data.
**Sources:** [src/Providers/DependencyProvider.cpp:94,100,101](), [src/Shells/HelpShell.h:22,27,28]()

### 4.5 [Digital I/O & LED Control](#4.5)
`DioController` provides direct GPIO manipulation, PWM, and servo control. `LedController` manages addressable LED strips (WS2812B, SK6812) using the `LedService`.
**Sources:** [src/Providers/DependencyProvider.cpp:102,103](), [src/Shells/HelpShell.h:29,30]()

### 4.6 [CAN Bus, JTAG & Miscellaneous Protocols](#4.6)
Covers industrial and debug protocols:
* **CAN**: `CanController` for automotive bus interaction.
* **JTAG**: `JtagController` for boundary scan and hardware debugging.
* **Expander**: `ExpanderController` for controlling external GPIO expanders via UART [src/Controllers/ExpanderController.h:13-28]().
**Sources:** [src/Providers/DependencyProvider.cpp:99,107](), [src/Shells/HelpShell.h:35,37,44]()

---

