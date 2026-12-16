<!-- source: DeepWiki mcp.deepwiki.com · repo orhun/binsider · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [src/app.rs](src/app.rs)
- [src/elf/header.rs](src/elf/header.rs)
- [src/elf/mod.rs](src/elf/mod.rs)
- [src/error.rs](src/error.rs)
- [src/tui/command.rs](src/tui/command.rs)
- [src/tui/state.rs](src/tui/state.rs)
- [src/tui/ui.rs](src/tui/ui.rs)

</details>



This page provides definitions for codebase-specific terminology, ELF (Executable and Linkable Format) structures, and internal architectural concepts used within the `binsider` project. It serves as a reference for onboarding engineers to understand the jargon and implementation details of the binary analysis engine and TUI.

## Analysis Modes and Concepts

`binsider` organizes binary analysis into several logical "Tabs" or modes, each handled by specific components within the `Analyzer` and `State` structures.

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **General Info** | Displays high-level file metadata such as size, hashes, and basic ELF identification. | [src/tui/ui.rs:149-151]() |
| **Static Analysis** | Detailed inspection of ELF internal structures like Section Headers and Symbol Tables. | [src/tui/ui.rs:152-154]() |
| **Dynamic Analysis** | Real-time tracing of system calls using `ptrace` or external tools like `lurk`. | [src/tui/ui.rs:155-157]() |
| **Strings Extraction**| Scanning the binary for sequences of printable characters. | [src/tui/ui.rs:158-160]() |
| **Hexdump** | Low-level byte view of the file, integrated via the `heh` crate. | [src/tui/ui.rs:161-169]() |

**Sources:** [src/tui/ui.rs:38-51](), [src/tui/ui.rs:148-169]()

## Internal Architectural Terms

### Analyzer
The `Analyzer` is the central orchestrator for data extraction. It holds the raw bytes of the binary, the parsed ELF structure, and handles the invocation of external analysis logic (like `lddtree` for dependencies).
*   **Implementation:** [src/app.rs:30-49]()
*   **Key Function:** `Analyzer::new` initializes the `elf` crate's parser and the `heh` hexdump application. [src/app.rs:61-81]()

### State
The `State` struct manages the TUI lifecycle, including navigation, user input modes, and whether background analysis tasks (like string extraction) have completed.
*   **Implementation:** [src/tui/state.rs:19-56]()
*   **Command Handling:** `State::run_command` processes `Command` enums to update the UI or trigger actions. [src/tui/state.rs:86-91]()

### Data Flow: Analysis to UI
The following diagram illustrates how the system transitions from raw binary data to a rendered TUI view.

**Analysis Data Flow Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "User Action"
        "Binary File"
        "UI View"
    end

    subgraph "Code Entity Space"
        "User Action" -->|"KeyEvent"| "Command::from()"
        "Command::from()" -->|"Command"| "State::run_command()"
        "Binary File" -->|"FileInfo"| "Analyzer::new()"
        "Analyzer::new()" -->|"ElfBytes"| "Elf::try_from()"
        "State::run_command()" -->|"updates"| "State"
        "State" -->|"&mut State"| "render()"
        "render()" -->|"Tab::StaticAnalysis"| "render_static_analysis()"
        "render_static_analysis()" -->|"Info"| "Elf::info()"
    end
```
**Sources:** [src/tui/command.rs:52-107](), [src/tui/state.rs:86-91](), [src/app.rs:61-81](), [src/tui/ui.rs:74-171]()

## ELF Structures (Code-Specific)

The `elf` module wraps the underlying `elf` crate structures to provide a uniform `Property` trait for table rendering.

*   **`Property` Trait**: A common interface for ELF components to return data as a 2D vector of strings (`Vec<Vec<String>>`) for the TUI tables. [src/elf/mod.rs:20-23]()
*   **`FileHeaders`**: High-level ELF identity (Class, Endianness, OS/ABI). [src/elf/header.rs:12-16]()
*   **`ProgramHeaders`**: Also known as Segments; describes how to create a process image. [src/elf/header.rs:111-117]()
*   **`SectionHeaders`**: Information about the file's sections (e.g., `.text`, `.data`, `.rodata`). [src/elf/header.rs:166-174]()
*   **`Symbols` / `DynamicSymbols`**: Tables mapping identifiers to locations or values. [src/elf/mod.rs:17-17]()

**Sources:** [src/elf/mod.rs:82-100](), [src/elf/header.rs:24-108]()

## Third-Party Crates Jargon

| Crate | Role in Binsider | Code Pointer |
| :--- | :--- | :--- |
| **`ratatui`** | The core TUI framework used for rendering and layout. | [Cargo.toml:27]() |
| **`heh`** | A terminal hex editor used for the "Hexdump" tab. | [src/app.rs:8](), [src/app.rs:42]() |
| **`lurk-cli`** | Used for the `dynamic-analysis` feature to trace syscalls. | [Cargo.toml:37]() |
| **`lddtree`** | Analyzes and mimics `ldd` behavior to find library dependencies. | [src/app.rs:10](), [src/app.rs:84-110]() |
| **`rust-strings`** | Provides the logic for extracting printable strings from binary data. | [src/app.rs:113-122]() |

**Sources:** [Cargo.toml:26-53](), [src/app.rs:1-15]()

## Event and Command Mapping

`binsider` uses an internal command system to decouple input handling from state mutation.

**Command Mapping Diagram**
```mermaid
graph LR
    subgraph "Input Events"
        "KeyEvent_j"["KeyCode::Char('j')"]
        "KeyEvent_Tab"["KeyCode::Tab"]
        "KeyEvent_Slash"["KeyCode::Char('/')"]
    end

    subgraph "Internal Commands"
        "CmdNextList"["Command::Next(ScrollType::List, 1)"]
        "CmdNextTab"["Command::Next(ScrollType::Tab, 1)"]
        "CmdInputEnter"["Command::Input(InputCommand::Enter)"]
    end

    subgraph "State Mutations"
        "State_list"["State.list.next()"]
        "State_tab"["State.tab = next_tab"]
        "State_mode"["State.input_mode = true"]
    end

    "KeyEvent_j" --> "CmdNextList"
    "KeyEvent_Tab" --> "CmdNextTab"
    "KeyEvent_Slash" --> "CmdInputEnter"

    "CmdNextList" --> "State_list"
    "CmdNextTab" --> "State_tab"
    "CmdInputEnter" --> "State_mode"
```
**Sources:** [src/tui/command.rs:52-107](), [src/tui/state.rs:86-126]()