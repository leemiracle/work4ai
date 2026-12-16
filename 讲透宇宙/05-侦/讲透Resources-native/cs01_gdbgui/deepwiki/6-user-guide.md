<!-- source: DeepWiki mcp.deepwiki.com · repo cs01/gdbgui · page 6 User Guide · fetched 2026-11-16 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/api.md](docs/api.md)
- [docs/faq.md](docs/faq.md)
- [docs/gettingstarted.md](docs/gettingstarted.md)
- [docs/guides.md](docs/guides.md)
- [docs/index.md](docs/index.md)
- [docs/screenshots.md](docs/screenshots.md)
- [mkdocs.yml](mkdocs.yml)
- [screenshots/gdbgui.png](screenshots/gdbgui.png)

</details>



This guide provides comprehensive instructions for effectively using gdbgui, a browser-based frontend to the GNU Debugger (gdb). This document focuses on how to use gdbgui's interface and features once you have it installed and running. For information about installation, see [Installation Methods](#2.1).

## Basic Debugging Workflow

The following diagram illustrates the standard workflow for a debugging session in gdbgui.

```mermaid
flowchart TD
    A["Start gdbgui"] --> B["Load binary program"]
    B --> C["Set breakpoints"]
    C --> D["Run program"]
    D --> E["Examine program state"]
    E --> F["Step through code"]
    F --> G["Continue execution"]
    G --> H["Program terminates or hits breakpoint"]
    H --> E
    
    subgraph "Examination Options"
        E1["View source code"]
        E2["Inspect variables"]
        E3["View stack trace"]
        E4["Examine memory"]
        E5["View registers"]
        E --> E1
        E --> E2
        E --> E3
        E --> E4
        E --> E5
    end
```
Sources: [docs/index.md:31-35](), [docs/gettingstarted.md:14-22]()

## 1. Interface Overview

When you start gdbgui, it opens in your web browser with several key interface components. The frontend is a React SPA that communicates with the Python backend via WebSockets.

### Component Mapping

The following diagram maps high-level UI concepts to their specific implementation names within the codebase.

```mermaid
graph TD
    subgraph "Frontend Architecture"
        UI["Browser UI"]
        Store["statorgfc InitialStoreData"]
        API["GdbApi WebSocket"]
        
        UI -- "dispatches" --> API
        API -- "updates" --> Store
        Store -- "renders" --> UI
    end

    subgraph "UI Entity Space"
        Source["SourceCode Viewer"]
        Vars["GdbVariable Tree"]
        Terms["Terminals (xterm.js)"]
        Dash["Dashboard"]
    end

    UI --- Source
    UI --- Vars
    UI --- Terms
    UI --- Dash

    subgraph "Code Entity Space"
        SourceFile["src/components/SourceCode.tsx"]
        VarFile["src/components/GdbVariable.tsx"]
        TermFile["src/components/Terminal.tsx"]
        DashFile["src/components/Dashboard.tsx"]
    end

    Source -.-> SourceFile
    Vars -.-> VarFile
    Terms -.-> TermFile
    Dash -.-> DashFile
```
Sources: [docs/gettingstarted.md:25-30](), [docs/index.md:31-35]()

### 1.1 Top Bar 
The top bar contains the main debugging controls and settings.
- **Binary Selection**: Input field for specifying the program to debug [docs/guides.md:17-18]().
- **Control Buttons**: Run, Continue, Step, Next, Return, Next Instruction, and Step Instruction [docs/gettingstarted.md:32-38]().
- **Settings**: Access to gdbgui configuration via the gear icon [docs/gettingstarted.md:25-27]().

### 1.2 Terminal Area
gdbgui manages three distinct communication channels using a three-PTY architecture:
1. **GDB Terminal**: Direct interaction with the `gdb` process.
2. **gdbgui Console**: Displays gdbgui-specific logs and MI (Machine Interface) responses.
3. **Program Terminal**: Connected to the `inferior` (the program being debugged) via `set inferior-tty`.

Sources: [docs/faq.md:16-27](), [docs/api.md:90-97]()

## 2. Starting a Debugging Session

### 2.1 Loading a Program
Programs should be compiled with debug symbols (`-ggdb` for GCC, `-g` for Rust) and low optimization (`-O0`) [docs/gettingstarted.md:1-3]().

- **Command Line**: `gdbgui --args ./mybinary arg1` [docs/api.md:24-29]().
- **UI Loading**: Type the path in the "Load Binary" input and click the button. This adds a breakpoint to `main` by default [docs/guides.md:17-18]().

### 2.2 Connection Types
gdbgui supports various connection methods:

| Method | Command/Action | Use Case |
| :--- | :--- | :--- |
| **Local Binary** | `gdbgui ./path/to/bin` | Standard local debugging |
| **Remote Access** | `gdbgui -r` | Hosting gdbgui on a server for remote browser access [docs/api.md:44-49]() |
| **gdbserver** | `Connect to gdbserver` dropdown | Debugging embedded/remote targets [docs/guides.md:105-108]() |
| **Reverse Debugging** | `gdbgui -g "rr replay"` | Time-travel debugging with `rr` [docs/api.md:34-37]() |

For details, see [Basic Debugging](#6.1).

## 3. Basic Debugging Operations

- **Breakpoints**: Click the margin in the `SourceCode` viewer to toggle breakpoints [docs/guides.md:19]().
- **Execution**: Use the control buttons or keyboard shortcuts (e.g., `c` for continue, `n` for next) [docs/gettingstarted.md:32-38]().
- **Variable Inspection**: Hover over variables in source code or view the `Locals` and `Expressions` panels [docs/screenshots.md:48-55]().

For details, see [Basic Debugging](#6.1).

## 4. Advanced Features

gdbgui provides sophisticated tools for complex debugging scenarios:

- **Memory Viewer**: View hex dumps of arbitrary addresses [docs/screenshots.md:73-80]().
- **Registers**: Monitor CPU register changes, highlighted in yellow when updated [docs/screenshots.md:81-86]().
- **Expression Plotting**: View the history of expression values in an x/y plot [docs/screenshots.md:63-66]().
- **Source Remapping**: Use `--remap-sources` to fix broken source paths when debugging binaries compiled on different machines [docs/api.md:67-71]().
- **Authentication**: Secure remote sessions using `--user` and `--password` or an `--auth-file` [docs/api.md:51-58]().

For details, see [Advanced Features](#6.2).

## 5. Language Examples

gdbgui supports multiple languages that utilize GDB as a backend.

```mermaid
graph LR
    subgraph "Supported Languages"
        C["C/C++"]
        Rust["Rust"]
        Go["Go"]
        Fortran["Fortran"]
    end

    subgraph "GDB Backend"
        GDB["gdb process"]
        MI["GDB MI Protocol"]
    end

    C --- GDB
    Rust --- GDB
    Go --- GDB
    Fortran --- GDB
    GDB --- MI
    MI --- Backend["gdbgui Backend"]
```

- **Rust**: Requires specific handling for `main.rs` discovery and pretty-printing [docs/guides.md:35-61]().
- **C/C++**: Standard GDB integration with support for complex data structures and pointers [docs/index.md:31-33]().

For details and code samples, see [Examples](#6.3).

## 6. Keyboard Shortcuts

Available when focus is not in an input field:
- **r**: Run
- **c**: Continue
- **n / Right Arrow**: Next
- **s / Down Arrow**: Step
- **u / Up Arrow**: Up (Return)
- **m**: Next Instruction
- **,**: Step Instruction

Sources: [docs/gettingstarted.md:32-38]()

---

