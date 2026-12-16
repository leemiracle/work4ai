<!-- source: DeepWiki mcp.deepwiki.com · repo geo-tp/ESP32-Bit-Pirate · page 8 Data, Models & Transformers · fetched 2026-11-16 -->

# Data, Models & Transformers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/EEPROM_SPI_WE/src/EEPROM_SPI_WE.cpp](lib/EEPROM_SPI_WE/src/EEPROM_SPI_WE.cpp)
- [lib/EEPROM_SPI_WE/src/EEPROM_SPI_WE.h](lib/EEPROM_SPI_WE/src/EEPROM_SPI_WE.h)
- [src/Controllers/ExpanderController.h](src/Controllers/ExpanderController.h)
- [src/Controllers/SpiController.cpp](src/Controllers/SpiController.cpp)
- [src/Controllers/SpiController.h](src/Controllers/SpiController.h)
- [src/Dispatchers/ActionDispatcher.cpp](src/Dispatchers/ActionDispatcher.cpp)
- [src/Dispatchers/ActionDispatcher.h](src/Dispatchers/ActionDispatcher.h)
- [src/Enums/ModeEnum.h](src/Enums/ModeEnum.h)
- [src/Providers/DependencyProvider.cpp](src/Providers/DependencyProvider.cpp)
- [src/Providers/DependencyProvider.h](src/Providers/DependencyProvider.h)
- [src/Services/SpiService.cpp](src/Services/SpiService.cpp)
- [src/Services/SpiService.h](src/Services/SpiService.h)
- [src/Shells/HelpShell.h](src/Shells/HelpShell.h)
- [src/Transformers/ArgTransformer.cpp](src/Transformers/ArgTransformer.cpp)
- [src/Transformers/ArgTransformer.h](src/Transformers/ArgTransformer.h)

</details>



This section provides a high-level overview of the data layer within the ESP32 Bit Pirate firmware. The architecture separates raw user input from executable logic using a pipeline of models and transformers. This ensures that whether a command originates from the physical keyboard, a serial terminal, or a web interface, it is processed through a unified set of entities.

## Architecture Overview

The firmware utilizes a transformation pipeline to convert "Natural Language Space" (user strings) into "Code Entity Space" (objects and bytecodes). This pipeline is primarily managed by the `ActionDispatcher` and the `DependencyProvider`.

### Natural Language to Code Entity Mapping

The following diagram illustrates how user input is transformed into actionable code entities.

**User Input Transformation Pipeline**
```mermaid
graph TD
    User["User Input String"] -- "TerminalCommandTransformer" --> TC["TerminalCommand (Model)"]
    User -- "InstructionTransformer" --> BC["ByteCode (Model)"]
    
    TC -- "dispatchCommand()" --> UC["UtilityController"]
    TC -- "handleCommand()" --> PC["Protocol Controllers (e.g., SpiController)"]
    
    BC -- "executeByteCode()" --> PS["Protocol Services (e.g., SpiService)"]

    subgraph "Natural Language Space"
        User
    end

    subgraph "Code Entity Space"
        TC
        BC
        UC
        PC
        PS
    end
```
Sources: [src/Dispatchers/ActionDispatcher.cpp:47-81](), [src/Providers/DependencyProvider.h:182-191]()

## Core Data Models

The codebase relies on several key models to represent state and intent:

| Model | Description |
| :--- | :--- |
| `TerminalCommand` | Represents a parsed CLI command with a root (e.g., `mode`), subcommands, and a list of arguments. |
| `ByteCode` | A low-level instruction for protocol interaction (e.g., `Write`, `Read`, `Start`, `Stop`) with data and repeat counts. |
| `Instruction` | A wrapper for raw instruction tokens and their associated `ByteCode` translation. |
| `ModeEnum` | An enumeration defining all supported protocol modes (e.g., `UART`, `I2C`, `SPI`, `SUBGHZ`). |

For a deep dive into these structures, see **[Core Data Models (#8.1)]**.

Sources: [src/Enums/ModeEnum.h:7-34](), [src/Dispatchers/ActionDispatcher.h:5-11]()

## Transformer Utilities

Transformers are stateless utility classes responsible for converting data between different formats. They are registered in the `DependencyProvider` and injected into controllers.

**Code Entity Relationship: Transformers**
```mermaid
graph LR
    DP["DependencyProvider"] --> AT["ArgTransformer"]
    DP --> IT["InstructionTransformer"]
    DP --> PT["ProfileTransformer"]
    DP --> JT["JsonTransformer"]

    AT -- "parses" --> HEX["Hex/Dec Strings"]
    IT -- "converts" --> BC["ByteCode"]
    PT -- "serializes" --> NVS["NVS/LittleFS"]
```

Key transformers include:
*   **`ArgTransformer`**: Handles parsing of hex, decimal, and binary lists, as well as formatting hex dumps for terminal display [src/Transformers/ArgTransformer.h:13-58]().
*   **`InstructionTransformer`**: Converts bracket-notation syntax (e.g., `[ 0x55 r:4 ]`) into a vector of `ByteCode` objects.
*   **`JsonTransformer`**: Manages serialization for Web UI communication.

For implementation details, see **[Transformer Utilities (#8.2)]**.

Sources: [src/Providers/DependencyProvider.cpp:43-53](), [src/Transformers/ArgTransformer.cpp:4-36]()

## Static Data Tables

To minimize runtime memory overhead and increase lookup speed, the firmware uses several static data tables for device identification and protocol definitions.

*   **`AutoCompleteWords.h`**: Stores the dictionary for CLI tab-completion [src/Dispatchers/ActionDispatcher.cpp:2]().
*   **`FlashDatabase.h`**: Contains JEDEC ID lookups for SPI Flash chips [src/Controllers/SpiController.h:15]().
*   **`I2cKnownAddresses.h`**: A mapping of 7-bit addresses to common I2C device names.
*   **`InfraredProtocolDefinitions.h`**: Timing and encoding parameters for 80+ IR protocols.

For a complete list of tables, see **[Static Data Tables (#8.3)]**.

Sources: [src/Services/SpiService.h:10](), [src/Dispatchers/ActionDispatcher.cpp:57-59]()

## Child Pages

*   **[Core Data Models](#8.1)**: Detailed documentation of `TerminalCommand`, `ByteCode`, `PinoutConfig`, and `InfraredCommand`.
*   **[Transformer Utilities](#8.2)**: Technical breakdown of `ArgTransformer` parsing logic and `InstructionTransformer` syntax.
*   **[Static Data Tables](#8.3)**: Reference for JEDEC IDs, I2C address maps, and Nmap port lists.

---

