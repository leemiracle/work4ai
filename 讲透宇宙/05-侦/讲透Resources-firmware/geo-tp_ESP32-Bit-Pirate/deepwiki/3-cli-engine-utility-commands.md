<!-- source: DeepWiki mcp.deepwiki.com · repo geo-tp/ESP32-Bit-Pirate · page 3 CLI Engine & Utility Commands · fetched 2026-11-16 -->

# CLI Engine & Utility Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Controllers/UartController.cpp](src/Controllers/UartController.cpp)
- [src/Controllers/UartController.h](src/Controllers/UartController.h)
- [src/Controllers/UtilityController.cpp](src/Controllers/UtilityController.cpp)
- [src/Controllers/UtilityController.h](src/Controllers/UtilityController.h)
- [src/Data/AutoCompleteWords.h](src/Data/AutoCompleteWords.h)
- [src/Services/UartService.cpp](src/Services/UartService.cpp)
- [src/Services/UartService.h](src/Services/UartService.h)
- [src/Shells/HelpShell.cpp](src/Shells/HelpShell.cpp)
- [src/Transformers/TerminalCommandTransformer.cpp](src/Transformers/TerminalCommandTransformer.cpp)
- [src/Transformers/TerminalCommandTransformer.h](src/Transformers/TerminalCommandTransformer.h)

</details>



The CLI Engine is the primary interface for user interaction in the ESP32 Bit Pirate firmware. It is responsible for transforming raw text input into executable `TerminalCommand` objects, managing command pipelines, and providing a suite of global utility tools that transcend specific protocol modes.

### System Overview

The engine operates as a pipeline that bridges user input (from Serial, Web, or local keyboard) to the appropriate controller logic. It utilizes a sophisticated parsing layer that supports command chaining and fuzzy matching to improve user experience on resource-constrained hardware.

#### Command Execution Flow
The following diagram illustrates how a raw string is processed by the system:

```mermaid
graph TD
    User["User Input String"] --> TCT["TerminalCommandTransformer::transform()"]
    TCT --> Norm["normalizeRaw()"]
    Norm --> AC["autoCorrectRoot() / autoCorrectSubCommand()"]
    AC --> CMD["TerminalCommand Object"]
    CMD --> AD["ActionDispatcher::execute()"]
    AD --> UC{"Is Global Command?"}
    UC -- "Yes" --> Util["UtilityController::handleCommand()"]
    UC -- "No" --> Mode["Current Protocol Controller"]
```
**Sources:** [src/Transformers/TerminalCommandTransformer.cpp:7-28](), [src/Controllers/UtilityController.cpp:41-61]()

---

### TerminalCommandTransformer & Command Parsing

The `TerminalCommandTransformer` is the core parsing engine. It handles more than just simple string splitting; it manages the lifecycle of a command from raw text to structured data.

*   **Normalization:** Converts input to lowercase and handles common protocol aliases (e.g., `onewire` to `1wire`) [src/Transformers/TerminalCommandTransformer.h:25-48]().
*   **Autocorrection:** Uses a Levenshtein-style edit distance algorithm (`scoreTightEditDistance`) to suggest or correct mistyped commands against the `autoCompleteWords` database [src/Transformers/TerminalCommandTransformer.cpp:213-233]().
*   **Pipelines:** Supports command chaining using the `||` operator, allowing multiple commands to be queued in a single line via `transformMany()` [src/Transformers/TerminalCommandTransformer.cpp:30-84]().
*   **Repetition:** The `repeat` command allows batch execution of commands (e.g., `repeat 10 write 0xAA`) [src/Transformers/TerminalCommandTransformer.cpp:86-141]().

For details, see [TerminalCommandTransformer & Command Parsing](#3.1).

---

### UtilityController — Global Commands

The `UtilityController` manages "Global Commands"—actions that are available regardless of the current protocol mode (UART, I2C, SPI, etc.). These commands typically interact with system-wide resources like GPIOs, the built-in screen, or NVS storage.

| Command | Function | Code Entity |
| :--- | :--- | :--- |
| `logic` | Real-time logic analyzer on device screen | `UtilityController::handleLogicAnalyzer` |
| `analogic` | Analog signal plotter | `UtilityController::handleAnalogic` |
| `wizard` | GPIO activity and protocol detection | `UtilityController::handleWizard` |
| `P / p` | Global Pull-up Enable/Disable | `UtilityController::handleEnablePullups` |
| `system` | Display hardware/firmware metadata | `UtilityController::handleSystem` |
| `alias` | Create custom command shortcuts | `UtilityController::handleAlias` |
| `profile` | Save/Load pin configurations | `UtilityController::handleProfile` |

**Sources:** [src/Controllers/UtilityController.cpp:41-61](), [src/Controllers/UtilityController.h:52-93]()

For details, see [UtilityController — Global Commands](#3.2).

---

### HelpShell & AutoComplete

The help system is context-aware. The `HelpShell` class provides documentation based on the active `ModeEnum`, ensuring the user only sees relevant commands for the protocol they are currently using.

*   **Mode-Specific Help:** When `help` is called, the system identifies the current mode and triggers specific help routines (e.g., `cmdUart()`, `cmdI2c()`) [src/Shells/HelpShell.cpp:48-75]().
*   **Tab Completion:** The engine utilizes a static dictionary defined in `AutoCompleteWords.h` to power tab-completion in both the serial terminal and the Web UI [src/Data/AutoCompleteWords.h:1-82]().
*   **Instruction Syntax:** Help screens provide examples of the "Bracket Notation" used for raw bus interaction (e.g., `[0xAA r:8]`) [src/Shells/HelpShell.cpp:136-161]().

#### Help System Architecture

```mermaid
graph LR
    subgraph "Shell Space"
        HS["HelpShell::run()"]
        MEM["ModeEnumMapper"]
    end

    subgraph "Data Space"
        ACW["autoCompleteWords[]"]
        GCMDS["General Commands List"]
    end

    HS --> MEM
    HS --> GCMDS
    ACW -.-> "Terminal Input Logic"
```
**Sources:** [src/Shells/HelpShell.cpp:11-43](), [src/Data/AutoCompleteWords.h:1-10]()

For details, see [HelpShell & AutoComplete](#3.3).

---

### Related Entities

*   **`TerminalCommand`**: The data model representing a parsed command [src/Models/TerminalCommand.h]().
*   **`ArgTransformer`**: Utility for converting string arguments into hex, decimal, or binary data [src/Transformers/ArgTransformer.h]().
*   **`AliasManager`**: Persists and expands user-defined command aliases [src/Managers/AliasManager.h]().

**Sources:** [src/Controllers/UtilityController.cpp:1-36](), [src/Transformers/TerminalCommandTransformer.h:1-16]()

---

