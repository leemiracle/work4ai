# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [gdbgui/VERSION.txt](gdbgui/VERSION.txt)
- [setup.py](setup.py)

</details>



`gdbgui` is a modern, browser-based frontend for `gdb` (the GNU Debugger). It allows developers to debug applications written in C, C++, Go, and Rust through an intuitive web interface while maintaining the full power of the GDB engine.

## Purpose and Scope

`gdbgui` serves as a visual layer over the GDB Machine Interface (MI), translating complex debugger states into an interactive React-based UI. It is designed to be cross-platform (macOS and Linux) and supports both local and remote debugging sessions.

Key capabilities include:
- **Source Management**: Syntax-highlighted source viewing and assembly interleaving.
- **State Inspection**: Visual tree structures for variables, registers, and memory.
- **Execution Control**: Breakpoint management, stepping, and reverse debugging (via `rr`).
- **Integrated Terminals**: Dedicated PTYs for GDB interaction, program I/O, and gdbgui diagnostics.

Sources: [setup.py:31-52](), [docs/index.md:31-33](), [CHANGELOG.md:58-60]()

## Client-Server Model

The application operates on a client-server architecture. The backend is a Python-based Flask application that manages GDB processes, while the frontend is a TypeScript/React Single Page Application (SPA).

### System Entity Map

This diagram maps the high-level system components to their specific implementations in the codebase.

```mermaid
graph TD
    subgraph "Frontend (Browser)"
        UI["React SPA"]
        Store["storgfc InitialStoreData"]
        WS_Client["GdbApi (WebSocket)"]
    end

    subgraph "Backend (Python Server)"
        Flask["Flask App (app.py)"]
        Manager["SessionManager"]
        Session["DebugSession"]
        Pygdbmi["pygdbmi IoManager"]
    end

    subgraph "System Processes"
        GDB_Proc["gdb executable"]
        Inferior["Target Program"]
    end

    UI -->|"dispatches"| Store
    WS_Client <-->|"Socket.IO"| Flask
    Flask -->|"manages"| Manager
    Manager -->|"contains"| Session
    Session -->|"controls"| Pygdbmi
    Pygdbmi -->|"MI Protocol"| GDB_Proc
    GDB_Proc -->|"ptrace"| Inferior
```
Sources: [gdbgui/cli.py:1-20](), [setup.py:54-60](), [CHANGELOG.md:13-14]()

## High-Level Architecture

The system is built on three primary pillars:
1.  **The Flask Backend**: Handles authentication, static file serving, and WebSocket orchestration.
2.  **The Debug Session**: A backend abstraction that manages the lifecycle of a GDB process and its associated PTYs.
3.  **The React Frontend**: A component-based UI that reacts to GDB MI output parsed by the backend.

### Component Interaction (The Three-PTY Model)

`gdbgui` utilizes a specialized terminal architecture to ensure that debugger commands, program output, and internal messages do not interfere with each other.

```mermaid
sequenceDiagram
    participant FE as "Frontend (xterm.js)"
    participant BE as "Backend (DebugSession)"
    participant PTY_G as "pty_for_gdb"
    participant PTY_P as "pty_for_debugged_program"
    participant GDB as "GDB Process"

    FE->>BE: run_gdb_command (WebSocket)
    BE->>GDB: Send MI Command
    GDB->>PTY_P: Redirect Inferior I/O
    PTY_P-->>BE: Program Output
    BE-->>FE: program_pty_response
    GDB-->>BE: MI Response (parsed by pygdbmi)
    BE-->>FE: gdb_response (JSON)
```
Sources: [CHANGELOG.md:58-60](), [setup.py:62-64]()

## Key Features

The interface is divided into functional modules that provide a comprehensive debugging toolkit.

| Feature | Description | Details |
| :--- | :--- | :--- |
| **Breakpoint Management** | Set, toggle, and track hit counts for breakpoints. | See [Key Features](#1.1) |
| **Variable Tree** | Recursive exploration of complex data structures and pointers. | See [Key Features](#1.1) |
| **Memory/Register View** | Direct inspection of hardware state and memory buffers. | See [Key Features](#1.1) |
| **Multi-Session Dashboard** | Manage multiple active debugging sessions from one interface. | See [System Architecture](#1.2) |
| **Reverse Debugging** | Support for `rr` to step backwards through execution. | See [Key Features](#1.1) |

Sources: [CHANGELOG.md:48-65](), [CHANGELOG.md:93-106]()

## Supported Platforms and Requirements

- **Operating Systems**: macOS and Linux (Windows support removed as of version 0.14.0).
- **Python**: Version 3.13 or higher is required for recent releases.
- **Languages**: Primarily C, C++, Go, Rust, and Fortran.
- **GDB**: Requires a GDB installation with Machine Interface (MI) support.

Sources: [setup.py:6-11](), [setup.py:73-73](), [CHANGELOG.md:3-5]()

---

### Next Steps
- For a deep dive into the UI capabilities, see **[Key Features](#1.1)**.
- For a detailed breakdown of the internal classes and communication protocols, see **[System Architecture](#1.2)**.

---

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [screenshots/dashboard.png](screenshots/dashboard.png)
- [screenshots/gdbgui.png](screenshots/gdbgui.png)
- [screenshots/memory.png](screenshots/memory.png)
- [screenshots/reverse_debugging.png](screenshots/reverse_debugging.png)

</details>



This page documents the key features of gdbgui, a browser-based frontend to the GNU Debugger (GDB). gdbgui provides a modern, graphical interface for C, C++, Go, and Rust debugging while maintaining the full power of the GDB command line.

## Core Architecture and Data Flow

gdbgui operates on a client-server model. The backend, written in Python, manages GDB processes and communicates with the frontend via WebSockets. It uses the `pygdbmi` library to parse GDB Machine Interface (MI) output into structured JSON.

```mermaid
graph TD
    subgraph "Frontend (React/TypeScript)"
        UI["Browser UI"]
        Store["statorgfc Store"]
        WS_Client["GdbApi (WebSocket)"]
    end

    subgraph "Backend (Python/Flask)"
        Flask["Flask Server"]
        SM["SessionManager"]
        DS["DebugSession"]
        Pygdbmi["pygdbmi IoManager"]
    end

    subgraph "System Processes"
        GDB["GDB Process"]
        Target["Inferior (Target)"]
    end

    UI -->|"user action"| Store
    Store -->|"dispatch"| WS_Client
    WS_Client <-->|"socket.io"| Flask
    Flask <--> SM
    SM <--> DS
    DS <-->|"MI Protocol"| Pygdbmi
    Pygdbmi <-->|"PTY"| GDB
    GDB <-->|"ptrace"| Target
```
Sources: [docs/index.md:31-33](), [CHANGELOG.md:13-14](), [CHANGELOG.md:23-34]()

## Breakpoint Management

gdbgui provides a visual interface for managing breakpoints without needing to remember complex GDB syntax.
- **Visual Toggle**: Click line numbers in the source code viewer to add or remove breakpoints.
- **Breakpoint Persistence**: Runs `set breakpoint pending on` by default to handle libraries not yet loaded [CHANGELOG.md:112-112]().
- **Hit Counts**: Displays the number of times a breakpoint has been hit during execution [CHANGELOG.md:72-72]().
- **Management Panel**: A dedicated panel to enable, disable, or delete breakpoints globally.

Sources: [CHANGELOG.md:72-72](), [CHANGELOG.md:101-101](), [CHANGELOG.md:112-112]()

## Source Code Viewing and Navigation

The source code viewer is the central hub of the gdbgui interface.
- **Syntax Highlighting**: Uses Pygments for server-side highlighting of C, C++, Rust, and Go [CHANGELOG.md:175-175]().
- **Hover Inspection**: Hovering over variables in the source code triggers a GDB request to fetch the current value.
- **Path Remapping**: The `--remap-sources` flag allows users to map compile-time paths (e.g., from a build server) to local filesystem paths [CHANGELOG.md:95-95]().
- **File Browser**: A built-in filesystem explorer and "folders view" for navigating large projects [CHANGELOG.md:172-172]().

Sources: [CHANGELOG.md:95-95](), [CHANGELOG.md:172-172](), [CHANGELOG.md:175-175]()

## Variable and Expression Inspection

Instead of flat text output, gdbgui represents data structures as interactive trees.
- **GdbVariable Tree**: Nested structures, arrays, and pointers can be expanded or collapsed.
- **Expression Evaluation**: Users can input arbitrary expressions to be tracked in the side pane.
- **Radix Control**: Toggle between decimal and hexadecimal views for individual variables [CHANGELOG.md:128-128]().
- **Clipboard**: Copy variable names or values directly to the clipboard [CHANGELOG.md:152-152]().

Sources: [CHANGELOG.md:128-128](), [CHANGELOG.md:152-152](), [CHANGELOG.md:182-182]()

## Memory and Assembly Views

For low-level debugging, gdbgui provides direct access to hardware-level data.
- **Memory Viewer**: View raw memory at specific addresses or variable locations.
- **Assembly View**: Toggle between Intel and AT&T flavors of disassembly [CHANGELOG.md:151-151]().
- **Register Panel**: View CPU registers with descriptions of their purposes [CHANGELOG.md:180-180]().

Sources: [CHANGELOG.md:151-151](), [CHANGELOG.md:180-181]()

## Reverse Debugging (rr)

gdbgui supports "Time Travel Debugging" by integrating with the `rr` (Record and Replay) project.
- **Replay Integration**: Use `--gdb-cmd "rr replay --"` to start a reverse debugging session [CHANGELOG.md:54-54]().
- **Reverse Controls**: Dedicated buttons and keyboard shortcuts (Shift + Step/Continue) to move execution backward [CHANGELOG.md:96-96]().

Sources: [CHANGELOG.md:54-54](), [CHANGELOG.md:96-96](), [CHANGELOG.md:185-185]()

## Multi-Session Dashboard

The dashboard allows users to manage multiple concurrent debugging sessions from a single browser tab.
- **Session Management**: Connect to, switch between, or kill existing GDB processes [CHANGELOG.md:186-186]().
- **Process Attachment**: Ability to attach to a running process by PID [CHANGELOG.md:113-113]().
- **Dynamic Configuration**: Specify different GDB commands and arguments for each session directly from the UI [CHANGELOG.md:61-61]().

Sources: [CHANGELOG.md:61-61](), [CHANGELOG.md:113-113](), [CHANGELOG.md:186-186]()

## Terminal Emulation (Three-PTY Architecture)

gdbgui uses a sophisticated three-terminal approach to separate different streams of information.

| Terminal | Implementation | Purpose |
| :--- | :--- | :--- |
| **GDB Console** | `pty_for_gdb` | Interactive xterm.js terminal for direct GDB command entry. |
| **gdbgui Console** | `pty_for_gdbgui` | Displays internal gdbgui diagnostic and MI protocol messages. |
| **Program I/O** | `pty_for_debugged_program` | Handles `stdin`/`stdout`/`stderr` of the program being debugged. |

```mermaid
graph LR
    subgraph "Frontend Terminals (xterm.js)"
        T1["GDB Terminal"]
        T2["gdbgui Console"]
        T3["Program Terminal"]
    end

    subgraph "Backend PTYs"
        P1["pty_for_gdb"]
        P2["pty_for_gdbgui"]
        P3["pty_for_debugged_program"]
    end

    T1 <--> P1
    T2 <--> P2
    T3 <--> P3
```
Sources: [CHANGELOG.md:59-59](), [CHANGELOG.md:31-31]()

## Security and Remote Access

gdbgui is designed to be served over a network if needed, including security features for remote use.
- **Authentication**: Protect sessions with `--user` and `--password` flags [CHANGELOG.md:157-157]().
- **SSL/TLS**: Support for HTTPS via `--key` and `--cert` arguments [CHANGELOG.md:153-153]().
- **CSRF Protection**: Built-in protection against Cross-Site Request Forgery [CHANGELOG.md:147-147]().

Sources: [CHANGELOG.md:147-147](), [CHANGELOG.md:153-153](), [CHANGELOG.md:157-157]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/howitworks.md](docs/howitworks.md)
- [gdbgui/server/constants.py](gdbgui/server/constants.py)
- [gdbgui/server/sessionmanager.py](gdbgui/server/sessionmanager.py)
- [requirements.in](requirements.in)
- [requirements.txt](requirements.txt)

</details>



This document provides a comprehensive overview of gdbgui's architecture, explaining how the various components interact to provide a browser-based frontend to the GNU Debugger (GDB). It covers the high-level system organization, the three-PTY architecture, and the session model that allows multiple clients to interact with GDB processes.

## Overview

gdbgui follows a client-server architecture where a Python backend communicates with GDB and exposes its functionality through a browser-based frontend.

```mermaid
graph TD
    User["User"] -->|"interacts with"| Browser["Browser Frontend"]
    Browser -->|"WebSockets (Flask-SocketIO)"| Backend["Python Backend (Flask)"]
    Backend -->|"GDB MI Protocol"| GDB["GDB Process"]
    GDB -->|"debugs"| Target["Target Program"]
    
    subgraph "Frontend (React/TypeScript)"
        Browser --> React["React Components"]
        React --> StateStore["statorgfc Store"]
        React --> SocketIO["Socket.IO Client"]
    end
    
    subgraph "Backend (Python)"
        Backend --> Flask["Flask App"]
        Backend --> SM["SessionManager"]
        SM --> DS["DebugSession"]
        DS --> PyGDBMI["pygdbmi IoManager"]
    end
```

The architecture consists of four main components:
1.  **Browser Frontend**: A React/TypeScript Single Page Application (SPA).
2.  **Python Backend**: A Flask server managing GDB processes and WebSocket communication.
3.  **GDB Process**: The GNU Debugger, controlled via the Machine Interface (MI) protocol.
4.  **Target Program**: The executable being debugged, running in its own pseudo-terminal.

Sources: [docs/howitworks.md:1-11](), [gdbgui/server/sessionmanager.py:16-34]()

## The Three-PTY Architecture

A core architectural feature of gdbgui is its use of three distinct Pseudo-Terminals (PTYs) for every debug session. This ensures that I/O from GDB, the MI controller, and the debugged program do not interfere with each other.

```mermaid
graph TD
    subgraph "DebugSession (sessionmanager.py)"
        DS_Entity["DebugSession Class"]
        
        subgraph "PTYs (ptylib.py)"
            PTY1["pty_for_gdb (Interactive GDB)"]
            PTY2["pty_for_gdbgui (MI Channel)"]
            PTY3["pty_for_debugged_program (Inferior I/O)"]
        end
        
        DS_Entity --> PTY1
        DS_Entity --> PTY2
        DS_Entity --> PTY3
        
        PTY2 -->|"Parsed by"| IoManager["pygdbmi.IoManager"]
    end
    
    PTY1 --- Terminal1["xterm.js: GDB Console"]
    PTY2 --- BackendLogic["Backend MI Parser"]
    PTY3 --- Terminal2["xterm.js: Program I/O"]
```

1.  **`pty_for_gdb`**: This PTY runs the actual GDB process. It allows the user to type manual commands into an xterm.js terminal in the browser as if they were using a standard terminal [gdbgui/server/sessionmanager.py:98-100]().
2.  **`pty_for_gdbgui`**: This is a secondary UI channel created using GDB's `new-ui` command. It is dedicated to the GDB Machine Interface (MI) protocol. The backend uses `pygdbmi` to send commands and parse responses on this PTY without cluttering the main GDB console [gdbgui/server/sessionmanager.py:88-90]().
3.  **`pty_for_debugged_program`**: This PTY is assigned to the inferior (the program being debugged) via GDB's `set inferior-tty` command. This separates the program's `stdout`/`stdin` from GDB's own output [gdbgui/server/sessionmanager.py:87-91]().

Sources: [gdbgui/server/sessionmanager.py:84-116](), [CHANGELOG.md:59-59]()

## Backend Architecture & Session Model

The backend uses a `SessionManager` to track `DebugSession` objects. Each session is identified by the PID of the GDB process it manages.

### Key Backend Components

| Entity | File | Responsibility |
| :--- | :--- | :--- |
| `SessionManager` | [gdbgui/server/sessionmanager.py:65]() | Tracks mapping between WebSocket `client_id` and `DebugSession`. |
| `DebugSession` | [gdbgui/server/sessionmanager.py:16]() | Holds references to the three PTYs and the `pygdbmi` `IoManager`. |
| `IoManager` | `pygdbmi` library | Handles non-blocking reads/writes and parses MI output into Python dicts. |
| `Flask-SocketIO` | [requirements.txt:25]() | Manages the WebSocket namespace `/gdb_listener`. |

### Session Logic
-   **New Session**: When a user starts debugging, `add_new_debug_session` spawns GDB with `-iex` flags to initialize the `new-ui` and `inferior-tty` settings [gdbgui/server/sessionmanager.py:84-98]().
-   **Multi-Client**: Multiple browser tabs (`client_id`) can connect to a single `DebugSession` via the dashboard [gdbgui/server/sessionmanager.py:73-82]().
-   **Lifecycle**: A session is terminated when its last associated client disconnects [gdbgui/server/sessionmanager.py:59-62]().

Sources: [gdbgui/server/sessionmanager.py:16-174](), [docs/howitworks.md:3-18]()

## Frontend Architecture

The frontend is a React application that maintains a synchronized version of the GDB state.

### Data Flow
1.  **Command**: User clicks a button (e.g., "Step"). The frontend emits a `run_gdb_command` WebSocket event.
2.  **Execution**: The backend receives the command and writes it to the `pty_for_gdbgui` [gdbgui/server/sessionmanager.py:102-106]().
3.  **Parsing**: A background reader thread in the backend uses `pygdbmi` to parse the resulting GDB MI output into JSON.
4.  **Update**: The backend emits a `gdb_response` event. The frontend receives this, updates its `statorgfc` store, and React re-renders the UI (source code, variables, stack) [docs/howitworks.md:21-29]().

### State Management
The frontend state is defined in `InitialStoreData.ts`. It tracks:
-   `gdb_state`: Whether GDB is running, paused, or exited.
-   `stack`: The current call stack frames.
-   `expressions`: User-defined watch expressions.
-   `breakpoints`: List of active breakpoints and their status.

Sources: [docs/howitworks.md:19-29](), [gdbgui/server/sessionmanager.py:101-113]()

## Summary Table of Components

| Component | Technology | Role |
| :--- | :--- | :--- |
| **Web Server** | Flask | Serves static assets and provides HTTP/WebSocket endpoints. |
| **Communication** | Socket.IO | Bidirectional JSON streaming between UI and Python. |
| **MI Parser** | `pygdbmi` | Converts raw GDB MI text into structured Python dictionaries. |
| **Terminal** | `xterm.js` | Renders the GDB and Program PTYs in the browser. |
| **UI Framework** | React / TS | Renders the debugging dashboard, source viewer, and variable trees. |

Sources: [requirements.txt:19-26](), [docs/howitworks.md:1-29]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/index.md](docs/index.md)
- [docs/installation.md](docs/installation.md)
- [setup.py](setup.py)

</details>



This document provides high-level instructions for installing and setting up `gdbgui`, a browser-based frontend for the GNU Debugger (GDB). It covers supported platforms, core requirements, and an overview of installation paths.

## System Requirements

Before installing `gdbgui`, ensure your system meets the following prerequisites:

### Operating System Support
*   **Linux**: Fully supported (Ubuntu, Fedora, etc.) [setup.py:68-69]().
*   **macOS**: Supported, but requires GDB codesigning [setup.py:67](), [docs/installation.md:91-93]().
*   **Windows**: **Not supported** for versions 0.14.x and newer [setup.py:7-11](). Users on Windows must use legacy versions or a Linux compatibility layer like WSL.

### Core Dependencies
*   **Python**: Version **3.13 or newer** is required for the current codebase [setup.py:73]().
*   **GDB**: The GNU Debugger must be installed and accessible in your system path [docs/installation.md:78]().
*   **pip**: Version 8 or higher [docs/installation.md:80]().

Sources: [setup.py:6-11](), [setup.py:73](), [docs/installation.md:74-81]()

## Installation Methods

There are several ways to install `gdbgui` depending on your workflow. For a deep dive into these methods, see **[Installation Methods](#2.1)**.

| Method | Description | Recommendation |
| :--- | :--- | :--- |
| **pipx** | Installs `gdbgui` in an isolated virtual environment while making the binary available globally. | **Recommended** |
| **pip** | Standard Python package manager installation. | Use for virtualenvs |
| **Binary** | Standalone executable that bundles Python and dependencies. | Use if Python is unavailable |
| **pex** | Python Executable file containing the entire environment. | Advanced portability |

### Quick Start (pipx)
```bash
pipx install gdbgui
gdbgui
```

Sources: [docs/installation.md:5-73](), [setup.py:54-60]()

## Command-Line Configuration

`gdbgui` is configured primarily through CLI flags passed at startup. These options control networking (host/port), security (auth/SSL), and debugger behavior.

### Key CLI Entities
The following diagram maps CLI concepts to the internal `argparse` configuration:

**CLI Argument Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCmd["'gdbgui --port 8000 --gdb-cmd /usr/bin/gdb'"]
    end

    subgraph "Code Entity Space (gdbgui.cli)"
        Main["main() function"]
        Parser["argparse.ArgumentParser"]
        
        subgraph "Internal Arguments"
            ArgPort["--port"]
            ArgGdb["--gdb-cmd"]
            ArgHost["--host"]
            ArgRemote["--remote"]
        end
    end

    UserCmd --> Main
    Main --> Parser
    Parser --> ArgPort
    Parser --> ArgGdb
    Parser --> ArgHost
    Parser --> ArgRemote
```

For a complete list of all available flags and their effects on the backend server, see **[Command-Line Options](#2.2)**.

Sources: [setup.py:58](), [docs/installation.md:30]()

## Installation Architecture

When `gdbgui` is installed, it registers a console script entry point that links the terminal command to the Python backend.

**Entry Point to Backend Flow**
```mermaid
graph LR
    subgraph "Terminal"
        Bin["/usr/local/bin/gdbgui"]
    end

    subgraph "Python Environment (site-packages)"
        Pkg["gdbgui package"]
        CLI["gdbgui.cli:main"]
        App["gdbgui.app:app"]
    end

    subgraph "External Dependencies"
        GDB["gdb (System Process)"]
    end

    Bin -- "calls" --> CLI
    CLI -- "initializes" --> App
    App -- "spawns" --> GDB
```

The `console_scripts` configuration in `setup.py` ensures that typing `gdbgui` invokes the `main` function within the `gdbgui.cli` module [setup.py:54-60]().

Sources: [setup.py:54-60](), [docs/installation.md:30-33]()

## Verification

After installation, you can verify the setup by querying the version:

```bash
gdbgui --version
```

This version string is sourced from the internal `VERSION.txt` file [setup.py:20-24]().

Sources: [setup.py:20-24]()

---

# Page: Installation Methods

# Installation Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [docs/contributing.md](docs/contributing.md)
- [docs/installation.md](docs/installation.md)
- [make_executable.py](make_executable.py)
- [noxfile.py](noxfile.py)
- [setup.py](setup.py)

</details>



This page documents the various methods available for installing and deploying `gdbgui`. It covers the recommended Python-based installations, standalone binary executables, and the `pex` format. It also details the specific system requirements and architectural constraints for modern versions of the software.

## Installation and Execution Flow

The following diagram illustrates how each installation method connects to the `gdbgui` entry point and the underlying system processes.

```mermaid
graph TD
    subgraph "InstallationMethods"
        PIPX["pipx install gdbgui"]
        PIP["pip install gdbgui"]
        Binary["PyInstaller Binary"]
        PEX["gdbgui.pex"]
    end
    
    subgraph "CodeEntitySpace_CLI"
        CLI_Entry["gdbgui/cli.py:main"]
        SetupPy["setup.py:console_scripts"]
    end

    subgraph "ExecutionFlow"
        GDB_MI["pygdbmi IoManager"]
        Flask["Flask App (app.py)"]
        PTY["PTY Library (ptylib.py)"]
    end
    
    PIPX --> SetupPy
    PIP --> SetupPy
    SetupPy --> CLI_Entry
    Binary --> CLI_Entry
    PEX --> CLI_Entry
    
    CLI_Entry --> Flask
    CLI_Entry --> GDB_MI
    GDB_MI --> PTY
```
Sources: [setup.py:54-60](), [make_executable.py:25-25](), [noxfile.py:200-210]()

## Prerequisites and OS Support

`gdbgui` has specific requirements for the host operating system and Python environment.

### Operating System Requirements
As of version 0.14.x, **Windows is no longer supported**. The installation script explicitly checks for the `nt` OS name and raises a `RuntimeError` if detected [setup.py:6-11]().
*   **Supported:** Linux, macOS, POSIX [setup.py:67-69]().
*   **Unsupported:** Windows (for versions >= 0.14.0).

### Software Dependencies
*   **Python:** Version **3.13 or higher** is required [setup.py:73](), [noxfile.py:11-11]().
*   **GDB:** The GNU Debugger must be installed on the system PATH [docs/installation.md:78-78]().
*   **macOS Specifics:** Users must codesign `gdb` to allow it to control other processes [docs/installation.md:91-93]().

Sources: [setup.py:6-11](), [setup.py:73-73](), [docs/installation.md:74-94]()

---

## Method 1: Using pipx (Recommended)

The recommended method is `pipx`, which installs `gdbgui` into an isolated virtual environment while making the executable available globally.

*   **Install:** `pipx install gdbgui` [docs/installation.md:21-21]().
*   **Run without installing:** `pipx run gdbgui` creates an ephemeral environment [docs/installation.md:43-43]().

Sources: [docs/installation.md:5-47]()

---

## Method 2: Using pip

Standard installation via `pip` is supported for users managing their own virtual environments.

```bash
pip install gdbgui
```
The `setup.py` defines `install_requires` by reading the `requirements.txt` file [setup.py:62-64]().

Sources: [setup.py:62-64](), [docs/installation.md:48-69]()

---

## Method 3: Standalone Binary Executables

`gdbgui` can be bundled into a single-file executable using **PyInstaller**. This is useful for environments without a Python interpreter.

### Build Implementation
The `make_executable.py` script generates a PyInstaller `.spec` file that bundles the following assets:
*   The CLI entry point `gdbgui/cli.py` [make_executable.py:25-25]().
*   Static web assets in `gdbgui/static/` [make_executable.py:29-29]().
*   HTML templates in `gdbgui/templates/` [make_executable.py:30-30]().
*   Version metadata `gdbgui/VERSION.txt` [make_executable.py:31-31]().

### Verification
After building, the script performs a "Smoke test" by running the resulting binary with the `--version` flag to ensure the bundled `__version__` matches the expected string [make_executable.py:67-74]().

Sources: [make_executable.py:18-61](), [make_executable.py:84-106](), [noxfile.py:165-172]()

---

## Method 4: PEX (Python Executable)

A `.pex` file is a self-contained executable Python environment. 

### PEX Generation
The build process uses the `pex` utility to package the current directory and its dependencies into a single file with a `sh-boot` header [noxfile.py:196-215]().

```mermaid
graph LR
    subgraph "PEX_Build_Process"
        Source["Source Code (.)"]
        Deps["requirements.txt"]
        Assets["gdbgui/static/*"]
    end
    
    PEX_Tool["pex utility"]
    Output["build/executable/gdbgui.pex"]
    
    Source --> PEX_Tool
    Deps --> PEX_Tool
    Assets --> PEX_Tool
    PEX_Tool -->|"output-file"| Output
```
Sources: [noxfile.py:200-211]()

---

## Development Installation

For contributors, `gdbgui` uses `nox` to manage a development environment that links the source code for live editing.

*   **Command:** `nox -s develop` [noxfile.py:116-122]().
*   **Mechanism:** This installs the package in editable mode (`pip install -e .`) and concurrently runs `yarn start` to watch for frontend changes while the Python server runs [noxfile.py:117-121]().

Sources: [noxfile.py:116-122](), [docs/contributing.md:21-25]()

## Summary of Build Artifacts

| Method | Tool | Primary File/Entry Point | Source Citation |
| :--- | :--- | :--- | :--- |
| **Pip/Pipx** | `setuptools` | `gdbgui.cli:main` | [setup.py:58-58]() |
| **Binary** | `PyInstaller` | `gdbgui_pyinstaller.spec` | [make_executable.py:86-86]() |
| **PEX** | `pex` | `gdbgui.pex` | [noxfile.py:200-200]() |
| **Sdist/Wheel** | `wheel` | `dist/*.whl` | [noxfile.py:131-137]() |

Sources: [setup.py:54-60](), [noxfile.py:131-143](), [noxfile.py:196-215](), [make_executable.py:84-106]()

---

# Page: Command-Line Options

# Command-Line Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api.md](docs/api.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/faq.md](docs/faq.md)
- [docs/gettingstarted.md](docs/gettingstarted.md)
- [docs/guides.md](docs/guides.md)
- [docs/installation.md](docs/installation.md)
- [docs/screenshots.md](docs/screenshots.md)
- [gdbgui/cli.py](gdbgui/cli.py)
- [gdbgui/server/http_routes.py](gdbgui/server/http_routes.py)
- [gdbgui/server/ptylib.py](gdbgui/server/ptylib.py)
- [gdbgui/server/server.py](gdbgui/server/server.py)
- [mkdocs.yml](mkdocs.yml)
- [setup.py](setup.py)
- [tests/test_cli.py](tests/test_cli.py)

</details>



This page documents the command-line options available when using gdbgui. These options allow you to configure how gdbgui runs, including network settings, security options, GDB configuration, and user interface preferences.

## Overview of Command-Line Parsing Flow

gdbgui processes command-line arguments through a structured flow, from parsing to application configuration. The entry point is defined in `setup.py` as `gdbgui = gdbgui.cli:main` [setup.py:54-60](). The `get_parser()` function in `gdbgui/cli.py` defines the argument structure [gdbgui/cli.py:68-186]().

```mermaid
flowchart TD
    CLI_Args["CLI Arguments"] --> Parser["argparse.ArgumentParser"]
    Parser --> Validation["get_initial_binary_and_args()"]
    Validation --> Config["Flask app.config Assignment"]
    Config --> Server["run_server()"]
    
    subgraph "gdbgui.cli Groups"
        G1["gdb settings"] 
        G2["gdbgui network settings"]
        G3["security settings"] 
        G4["other settings"]
    end
    
    Parser --- G1
    Parser --- G2
    Parser --- G3
    Parser --- G4
```

Sources: [gdbgui/cli.py:68-186](), [gdbgui/cli.py:189-200](), [setup.py:54-60]()

## Basic Usage

To start gdbgui with default settings, simply run:
```bash
gdbgui
```

To specify a program to debug with arguments:
```bash
gdbgui './mybinary arg1 -flag1'
```
Sources: [docs/api.md:14-20](), [gdbgui/cli.py:168-176]()

## GDB Configuration Options

### `--gdb-cmd` / `-g`
Specifies the GDB binary and any arguments to pass to GDB. If using `rr` for reverse debugging, it must be specified here.
- **Default**: `gdb` (defined as `DEFAULT_GDB_EXECUTABLE` in `gdbgui/server/constants.py`) [gdbgui/cli.py:19-20]()
- **Example**: `gdbgui -g 'rr replay'` [docs/api.md:32-37]()
- **Example**: `gdbgui -g /path/to/gdb` [gdbgui/cli.py:87-91]()

Sources: [gdbgui/cli.py:79-91](), [docs/api.md:32-37]()

## Network Configuration Options

### `--port` / `-p`
The port on which the Flask server will be hosted.
- **Default**: `5000` [gdbgui/cli.py:96-97]()

### `--host`
The host IP address for the server.
- **Default**: `127.0.0.1` [gdbgui/cli.py:99]()

### `--remote` / `-r`
A shortcut that sets the host to `0.0.0.0` and sets `open_browser` to `False`. This allows remote access to the debugger [gdbgui/cli.py:102-108]().

Sources: [gdbgui/cli.py:92-108](), [docs/api.md:40-49]()

## Security Options

gdbgui supports HTTP Basic Authentication and SSL/TLS encryption.

```mermaid
flowchart TD
    subgraph "gdbgui.cli:get_gdbgui_auth_user_credentials"
        AuthFile["--auth-file"] --> CheckFile{"File exists?"}
        CheckFile -->|Yes| ParseFile["Read User/Pass from lines 1 & 2"]
        UserPass["--user & --password"] --> ReturnCreds["Return [user, password]"]
        ParseFile --> ReturnCreds
    end
    
    subgraph "gdbgui.server.server:run_server"
        KeyCert["--key & --cert"] --> SSLify["Apply SSLify(app)"]
        SSLify --> Context["get_ssl_context()"]
        Context --> FlaskRun["socketio.run(app, ssl_context=...)"]
    end
```

### `--auth-file`
A file containing the username on the first line and password on the second line [gdbgui/cli.py:27-42]().

### `--user` and `--password`
Used to specify credentials directly in the CLI [gdbgui/cli.py:116-117]().

### `--key` and `--cert`
Paths to the SSL private key and certificate. If provided, `run_server` initializes a `ssl_context` and wraps the app with `SSLify` [gdbgui/server/server.py:51-57]().

Sources: [gdbgui/cli.py:110-133](), [gdbgui/server/server.py:51-57](), [gdbgui/cli.py:27-51]()

## Source Code and Project Options

### `--remap-sources` / `-m`
A JSON string mapping compile-time paths to local paths. This is stored in `app.config["remap_sources"]` and passed to the frontend [gdbgui/server/http_routes.py:163]().
- **Example**: `--remap-sources='{"/buildmachine": "/current/machine"}'` [gdbgui/cli.py:141]()

### `--project`
Sets the project directory. Paths in the "folders" pane are shown relative to this directory [gdbgui/cli.py:145-147]().

Sources: [gdbgui/cli.py:136-147](), [gdbgui/server/http_routes.py:162-163]()

## User Interface Options

### `--no-browser` / `-n`
Prevents the automatic opening of a browser tab on startup [gdbgui/cli.py:151-155]().

### `--browser` / `-b`
Specifies a specific browser executable to use via the `webbrowser` module [gdbgui/server/server.py:84-85]().

Sources: [gdbgui/cli.py:151-161](), [gdbgui/server/server.py:79-85]()

## Debug and Development Options

### `--debug`
Sets the Flask application's `debug` flag to `True`. This enables the debugger and the reloader. `get_extra_files()` is used to ensure the server reloads when backend files change [gdbgui/server/server.py:16-32]().

Sources: [gdbgui/cli.py:163-167](), [gdbgui/server/server.py:96-99]()

## Program Specification

gdbgui handles program arguments through two mutually exclusive methods in `get_parser()` [gdbgui/cli.py:74]().

| Argument | Type | Description |
| :--- | :--- | :--- |
| `debug_program` | Positional | The executable and arguments (can be wrapped in quotes) [gdbgui/cli.py:169-176](). |
| `--args` | Remainder | All following arguments are taken literally as program arguments [gdbgui/cli.py:178-185](). |

The logic in `get_initial_binary_and_args` determines which input to use for the initial GDB session [gdbgui/cli.py:189-200]().

Sources: [gdbgui/cli.py:168-185](), [gdbgui/cli.py:189-200](), [docs/api.md:14-29]()

## Platform Restrictions

### Windows
Windows support is deprecated for versions 0.14.x and higher. Both `setup.py` and `gdbgui/server/ptylib.py` raise a `RuntimeError` if `os.name == "nt"` [setup.py:6-11](), [gdbgui/server/ptylib.py:3-8]().

### macOS
The `warn_startup_with_shell_off` function checks if the system is running Darwin 16 (Sierra) or higher. It warns users that `set startup-with-shell off` may be required due to OS security requirements [gdbgui/cli.py:54-65]().

Sources: [setup.py:6-11](), [gdbgui/server/ptylib.py:3-8](), [gdbgui/cli.py:54-65]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintrc.json](.eslintrc.json)
- [gdbgui/__init__.py](gdbgui/__init__.py)
- [gdbgui/static/css/gdbgui.css](gdbgui/static/css/gdbgui.css)
- [package.json](package.json)
- [webpack.config.js](webpack.config.js)
- [yarn.lock](yarn.lock)

</details>



This document describes the architecture and design of gdbgui's browser-based user interface. The frontend is a React-based single-page application (SPA) that provides a graphical interface to GDB, communicating with the Python backend via WebSockets.

## Overview

gdbgui's frontend is built using React, TypeScript, and the Socket.IO library. It leverages `statorgfc` for centralized state management and `xterm.js` for terminal emulation.

### Frontend Technology Stack

```mermaid
graph TD
    subgraph "Frontend_Stack [package.json]"
        React["React v16.8+"] --> TS["TypeScript v3.3+"]
        React --> SocketIO["socket.io-client v4.1"]
        React --> StateMgmt["statorgfc v0.1.6"]
        React --> Styling["Tailwind CSS & Custom CSS"]
        React --> XTerm["xterm.js v4.8.0"]
    end
    
    SocketIO -.-> |"WebSockets"| Backend["Python Backend"]
    TS --> |"Compiled by"| Webpack["Webpack v4.19.0"]
```

Sources: [package.json:12-22](), [package.json:43-44](), [webpack.config.js:1-39]()

## Component Architecture

The UI is composed of modular React components. The layout is managed by a main application shell that houses various functional panels.

For details on specific components like the source viewer or variable trees, see [UI Components](#3.1).

### Component Hierarchy and State Connection

Components subscribe to the global store to react to debugger events (e.g., hitting a breakpoint).

```mermaid
graph TD
    subgraph "Component_Tree"
        App["App (gdbgui.tsx)"] --> TopBar["TopBar.tsx"]
        App --> Main["Main Layout"]
        
        TopBar --> Controls["ControlButtons.tsx"]
        TopBar --> Loader["BinaryLoader.tsx"]
        
        Main --> Source["SourceCode.tsx"]
        Main --> Side["Sidebar Panels"]
        
        Side --> Vars["Locals/Expressions"]
        Side --> BPs["Breakpoints.tsx"]
    end

    subgraph "Data_Flow"
        Store["statorgfc Store"] -.-> |"connectComponentState"| Controls
        Store -.-> |"connectComponentState"| TopBar
        GdbApi["GdbApi.ts"] --> |"Emit Socket Event"| Socket["Socket.IO"]
    end
```

Sources: [gdbgui/src/js/TopBar.tsx:180-194](), [package.json:17](), [webpack.config.js:5-8]()

## State Management

gdbgui uses `statorgfc` to maintain a single source of truth. The initial state structure is defined in `InitialStoreData.ts`, covering everything from GDB versioning to the current execution line.

- **Environment State**: GDB version, `reverse_supported` status.
- **Debug State**: `source_code_state`, `breakpoints`, `stack`, `threads`.
- **UI State**: `show_filesystem`, `waiting_for_response`.

For details on the JavaScript architecture and state transitions, see [JavaScript Architecture](#3.3).

Sources: [gdbgui/src/js/InitialStoreData.ts:1-153](), [gdbgui/src/js/TopBar.tsx:180-194]()

## Styling and Visuals

Styling is a hybrid of **Tailwind CSS** and custom CSS rules defined in `gdbgui.css`. The application uses specific color coding for debugger states, such as blue for active breakpoints and orange for conditional ones.

- **Tailwind Integration**: Used for layout and utility classes.
- **Custom CSS**: Handles complex UI elements like the assembly view, variable trees, and the "paused on line" highlight.

For details on CSS organization and theme variables, see [CSS and Styling](#3.2).

### Styling Definitions
| Feature | CSS Class / Selector | Source |
| --- | --- | --- |
| Active Breakpoint | `.line_num.breakpoint` | [gdbgui/static/css/gdbgui.css:162-170]() |
| Conditional BP | `.line_num.conditional_breakpoint` | [gdbgui/static/css/gdbgui.css:174-177]() |
| GDB Input | `#gdb_command_input` | [gdbgui/static/css/gdbgui.css:272-286]() |
| Syntax Highlighting | `.wsp` (whitespace preserve) | [gdbgui/static/css/gdbgui.css:216-218]() |

Sources: [gdbgui/static/css/gdbgui.css:1-300](), [package.json:40]()

## Build System

The frontend is bundled using **Webpack**. It supports two main entry points: the primary debugger interface and the multi-session dashboard.

- **Entry Points**: `gdbgui/src/js/gdbgui.tsx` and `gdbgui/src/js/dashboard.tsx`.
- **Loaders**: `ts-loader` for TypeScript/JSX and `postcss-loader` for Tailwind/CSS.
- **Output**: Bundles are emitted to `gdbgui/static/js/`.

Sources: [webpack.config.js:5-12](), [webpack.config.js:13-34](), [package.json:6-8]()

## Child Pages

- [UI Components](#3.1) — Detailed breakdown of React components including the SourceCode viewer, Breakpoints panel, and Terminal integration.
- [CSS and Styling](#3.2) — Deep dive into Tailwind integration, custom CSS rules, and visual state indicators.
- [JavaScript Architecture](#3.3) — Technical details on the `statorgfc` store, WebSocket event loop, and GDB API client.

---

# Page: UI Components

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [docs/changelog.md](docs/changelog.md)
- [gdbgui/server/app.py](gdbgui/server/app.py)
- [gdbgui/src/js/BinaryLoader.tsx](gdbgui/src/js/BinaryLoader.tsx)
- [gdbgui/src/js/Breakpoints.tsx](gdbgui/src/js/Breakpoints.tsx)
- [gdbgui/src/js/ControlButtons.tsx](gdbgui/src/js/ControlButtons.tsx)
- [gdbgui/src/js/CopyToClipboard.tsx](gdbgui/src/js/CopyToClipboard.tsx)
- [gdbgui/src/js/Expressions.tsx](gdbgui/src/js/Expressions.tsx)
- [gdbgui/src/js/GdbVariable.tsx](gdbgui/src/js/GdbVariable.tsx)
- [gdbgui/src/js/GlobalEvents.ts](gdbgui/src/js/GlobalEvents.ts)
- [gdbgui/src/js/InitialStoreData.ts](gdbgui/src/js/InitialStoreData.ts)
- [gdbgui/src/js/Links.tsx](gdbgui/src/js/Links.tsx)
- [gdbgui/src/js/Memory.tsx](gdbgui/src/js/Memory.tsx)
- [gdbgui/src/js/MemoryLink.tsx](gdbgui/src/js/MemoryLink.tsx)
- [gdbgui/src/js/MiddleLeft.tsx](gdbgui/src/js/MiddleLeft.tsx)
- [gdbgui/src/js/RightSidebar.tsx](gdbgui/src/js/RightSidebar.tsx)
- [gdbgui/src/js/SourceCode.tsx](gdbgui/src/js/SourceCode.tsx)
- [gdbgui/src/js/ToolTip.tsx](gdbgui/src/js/ToolTip.tsx)
- [gdbgui/src/js/ToolTipTourguide.tsx](gdbgui/src/js/ToolTipTourguide.tsx)
- [gdbgui/src/js/TopBar.tsx](gdbgui/src/js/TopBar.tsx)
- [gdbgui/src/js/dashboard.tsx](gdbgui/src/js/dashboard.tsx)
- [gdbgui/src/js/processFeatures.ts](gdbgui/src/js/processFeatures.ts)

</details>



This page documents the major UI components in gdbgui's frontend interface and their functionality. gdbgui is built as a React/TypeScript SPA using `statorgfc` for global state management.

## Overview

gdbgui provides a browser-based graphical user interface for GDB using specialized React components. The layout is divided into a TopBar, a central SourceCode viewer, a right-side panel for inspection (Locals, Breakpoints, etc.), and bottom-mounted terminals.

```mermaid
graph TD
    subgraph "Main UI Structure [gdbgui/src/js/index.tsx]"
        TopBar["TopBar"]
        Dashboard["Dashboard"]
        SourceCode["SourceCode Viewer"]
        RightSidebar["RightSidebar"]
        Terminals["Terminals (xterm.js)"]
    end

    subgraph "RightSidebar Panels [gdbgui/src/js/RightSidebar.tsx]"
        Locals["Locals/Expressions"]
        Breakpoints["Breakpoints"]
        Registers["Registers"]
        Memory["Memory Viewer"]
        Threads["Threads/Stack"]
    end

    TopBar --> ControlButtons
    TopBar --> BinaryLoader
    TopBar --> Settings
    RightSidebar --> Locals
    RightSidebar --> Breakpoints
    RightSidebar --> Registers
    RightSidebar --> Memory
    RightSidebar --> Threads
```

Sources: [gdbgui/src/js/TopBar.tsx:4-9](), [gdbgui/src/js/RightSidebar.tsx:1-50](), [gdbgui/src/js/InitialStoreData.ts:10-116]()

## Navigation and Control

### TopBar
The `TopBar` serves as the primary header. It contains the `ControlButtons` for execution, the `BinaryLoader` for file selection, and a hamburger menu for session information and the dashboard [gdbgui/src/js/TopBar.tsx:80-165]().

- **ControlButtons**: Implements the debugging toolbar. It maps UI clicks to `GdbApi` methods such as `click_run_button()`, `click_continue_button()`, and `click_step_button()` [gdbgui/src/js/ControlButtons.tsx:21-114]().
- **BinaryLoader**: A component for specifying the executable path and arguments, which updates `inferior_binary_path` in the store [gdbgui/src/js/InitialStoreData.ts:81-82]().
- **Settings Modal**: Accessible via the gear icon, it allows toggling `pretty_print`, `highlight_source_code`, and theme selection [gdbgui/src/js/InitialStoreData.ts:37-50]().

### Dashboard
The `Dashboard` is a standalone view (accessible at `/dashboard`) that allows users to manage multiple GDB sessions. It displays active GDB PIDs and allows starting new sessions with custom GDB commands [gdbgui/src/js/TopBar.tsx:97-99]().

Sources: [gdbgui/src/js/TopBar.tsx:1-169](), [gdbgui/src/js/ControlButtons.tsx:1-120](), [gdbgui/src/js/InitialStoreData.ts:23-46]()

## Inspection Components

### SourceCode Viewer
The `SourceCode` component is the central element of the UI. It renders the file content fetched via the `/read_file` route.
- **Implementation**: It uses a table-based layout where each row represents a line of code.
- **Breakpoints**: Clicking on the line number gutter triggers `Actions.add_breakpoint()` or `Actions.remove_breakpoint()`.
- **State**: Tracks `source_code_state` and `fullname_to_render` [gdbgui/src/js/InitialStoreData.ts:65-73]().

### Locals and Expressions
This panel manages variable inspection using a tree-like structure.
- **GdbVariable**: A recursive component used to display hierarchical data (structs, arrays).
- **Expressions**: Users can add custom expressions to watch. The frontend maintains an `expressions` array in the store [gdbgui/src/js/InitialStoreData.ts:98-101]().
- **Radix Support**: Supports switching between decimal, hex, and binary views for variable values.

### Registers Panel
The `Registers` component displays CPU register values. It compares `previous_register_values` with `current_register_values` to highlight changes in the UI [gdbgui/src/js/InitialStoreData.ts:85-87]().

### Memory Viewer
The `Memory` component allows raw memory inspection. It uses `MemoryLink` to navigate to specific addresses [gdbgui/src/js/MemoryLink.tsx:1-30]().
- **Inputs**: Users provide a `start_addr` and `end_addr` [gdbgui/src/js/InitialStoreData.ts:91-92]().
- **Caching**: Results are stored in `memory_cache` to prevent redundant GDB MI requests [gdbgui/src/js/InitialStoreData.ts:90-90]().

Sources: [gdbgui/src/js/InitialStoreData.ts:51-101](), [gdbgui/src/js/MemoryLink.tsx:11-29](), [gdbgui/src/js/Links.tsx:13-52]()

## Utility and Feedback

### Terminals (xterm.js)
gdbgui implements a three-PTY architecture reflected in the UI as three distinct terminal tabs [docs/changelog.md:59-60]():
1. **GDB Console**: Interactive terminal running the GDB process.
2. **gdbgui Console**: Diagnostic messages and internal logs.
3. **Program Console**: Connected to the inferior application's PTY (stdout/stdin).

### ToolTips and Tour Guide
- **ToolTip**: A global component that displays contextual information on hover [gdbgui/src/js/ToolTip.tsx:4-71]().
- **ToolTipTourguide**: An interactive walkthrough component that uses `tour_guide_step` in the store to guide new users through the UI [gdbgui/src/js/ToolTipTourguide.tsx:7-147]().

```mermaid
sequenceDiagram
    participant U as User
    participant C as CopyToClipboard
    participant S as Statorgfc Store
    participant T as ToolTip

    U->>C: Click Icon
    C->>S: get("textarea_to_copy_to_clipboard")
    S-->>C: DOM Node
    C->>C: document.execCommand("copy")
    C->>T: show_copied_tooltip_on_node()
    T->>S: set("tooltip", {content: "copied!", ...})
```

Sources: [gdbgui/src/js/ToolTip.tsx:1-71](), [gdbgui/src/js/ToolTipTourguide.tsx:1-150](), [gdbgui/src/js/CopyToClipboard.tsx:9-41]()

## Data Flow and State

UI components are "connected" to the `statorgfc` store. When the backend sends a GDB MI response via WebSockets, the `process_gdb_response` loop updates the store, which triggers a re-render of the affected components.

| Component | Key Store Dependencies | Action Triggered |
| :--- | :--- | :--- |
| `ControlButtons` | `gdb_pid`, `reverse_supported` | `GdbApi.run_gdb_command` |
| `SourceCode` | `fullname_to_render`, `source_code_state` | `Actions.view_file` |
| `Registers` | `current_register_values` | `GdbApi.get_registers` |
| `TopBar` | `waiting_for_response`, `gdbgui_version` | `Actions.show_modal` |

Sources: [gdbgui/src/js/InitialStoreData.ts:10-116](), [gdbgui/src/js/TopBar.tsx:182-194](), [gdbgui/src/js/ControlButtons.tsx:13-15]()

---

# Page: CSS and Styling

# CSS and Styling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gdbgui/__init__.py](gdbgui/__init__.py)
- [gdbgui/static/css/gdbgui.css](gdbgui/static/css/gdbgui.css)
- [gdbgui/static/css/splitjs-gdbgui.css](gdbgui/static/css/splitjs-gdbgui.css)
- [gdbgui/static/vendor/css/bootstrap.min.css](gdbgui/static/vendor/css/bootstrap.min.css)
- [gdbgui/static/vendor/css/pygments/monokai.css](gdbgui/static/vendor/css/pygments/monokai.css)
- [gdbgui/static/vendor/fonts/glyphicons-halflings-regular.woff2](gdbgui/static/vendor/fonts/glyphicons-halflings-regular.woff2)
- [gdbgui/static/vendor/js/bootstrap.min.js](gdbgui/static/vendor/js/bootstrap.min.js)

</details>



This document describes the styling architecture within gdbgui, including the organization of CSS files, integration with Tailwind CSS, vendor styles, and specific component styling for debugging features.

## 1. Styling Architecture Overview

gdbgui utilizes a hybrid styling approach. It integrates **Tailwind CSS** for utility-first layout and spacing, while maintaining a substantial custom stylesheet (`gdbgui.css`) for core debugger UI components. It also incorporates vendor CSS for syntax highlighting (Pygments), layout management (Split.js), and UI widgets (Bootstrap).

```mermaid
flowchart TD
    subgraph "CSS Sources"
        tailwind["Tailwind CSS Utilities"]
        custom["gdbgui.css (Custom)"]
        splitjs["splitjs-gdbgui.css"]
        vendor["Vendor CSS (Bootstrap, Pygments)"]
    end

    subgraph "Styling Logic"
        breakpoints["Breakpoint Color Coding"]
        assembly["Assembly View Styles"]
        vartree["Variable Tree Styles"]
        themes["Pygments Monokai Theme"]
    end

    tailwind --> UI["Browser UI"]
    custom --> UI
    splitjs --> UI
    vendor --> UI
    
    breakpoints -.-> custom
    assembly -.-> custom
    vartree -.-> custom
    themes -.-> vendor
```

Sources: [gdbgui/static/css/gdbgui.css:1-3](), [gdbgui/static/css/splitjs-gdbgui.css:1-6](), [gdbgui/static/vendor/css/pygments/monokai.css:1-5]()

## 2. Core Stylesheets

### 2.1 Tailwind CSS Integration
The main entry point for styles, `gdbgui.css`, imports Tailwind's base, components, and utilities at the top of the file. This allows developers to use Tailwind utility classes directly in React components.

Sources: [gdbgui/static/css/gdbgui.css:1-3]()

### 2.2 gdbgui.css (Custom Styles)
This file contains the majority of the application-specific styling. It defines the look and feel of the debugger's unique components.

| Category | CSS Entities | Purpose |
|:---|:---|:---|
| **Global Defaults** | `body`, `pre`, `td` | Resets margins, sets background `#f5f6f7`, and handles overflows. |
| **Utility Classes** | `.monospace`, `.flexrow`, `.bold`, `.flip180` | Common formatting used across the SPA. |
| **UI Chrome** | `.titlebar`, `#always_on_top` | Styling for panel headers and the fixed top navigation bar. |
| **Interactive** | `.pointer`, `.disabled`, `.visibility_toggler` | Cursor management and state-based styling. |

Sources: [gdbgui/static/css/gdbgui.css:6-13](), [gdbgui/static/css/gdbgui.css:22-43](), [gdbgui/static/css/gdbgui.css:76-83](), [gdbgui/static/css/gdbgui.css:246-256]()

## 3. Debugger Component Styling

### 3.1 Breakpoint Color Coding
Breakpoints are styled in the source code gutter (`.line_num`) based on their state and type.

| State/Type | Class | Background Color |
|:---|:---|:---|
| **Active** | `.line_num.breakpoint` | `#33cdff` (Light Blue) |
| **Disabled** | `.line_num.disabled_breakpoint` | `#ffd6d7` (Light Pink) |
| **Conditional** | `.line_num.conditional_breakpoint` | `#ff9966` (Orange) |

Sources: [gdbgui/static/css/gdbgui.css:158-177]()

### 3.2 Assembly View Styles
The assembly view requires precise alignment and formatting to display machine instructions alongside source code.

*   **`.assembly`**: Applied to table cells containing instructions, setting `white-space: nowrap`.
*   **`.instrContent`**: Sets a `min-width: 250px` to ensure columns align.
*   **`.current_assembly_command`**: Uses `font-weight: bold` to highlight the instruction pointer's current location.

Sources: [gdbgui/static/css/gdbgui.css:178-187](), [gdbgui/static/css/gdbgui.css:220-222]()

### 3.3 Variable Tree and Expressions
The variable explorer uses nested lists (`.varUL`, `.varLI`) to represent hierarchical data structures.

*   **`.var_type`**: Styled with `color: #9c9c9c` and `font-size: 0.8em` to differentiate types from values.
*   **`.var_name`**: Bolded for readability.
*   **`.right_help_icon_show_on_hover`**: Hidden by default and displayed only when hovering over a variable line (`.varLI:hover`).

Sources: [gdbgui/static/css/gdbgui.css:134-141](), [gdbgui/static/css/gdbgui.css:368-385]()

## 4. Layout and Vendor CSS

### 4.1 Split.js Resizer
gdbgui uses `Split.js` for its resizable pane layout. The file `splitjs-gdbgui.css` provides the necessary layout constraints.

*   **`.gutter`**: Defines the draggable area between panes, styled with `background: lightgrey`.
*   **`.gutter-horizontal`**: Changes cursor to `col-resize`.
*   **`.gutter-vertical`**: Changes cursor to `row-resize`.
*   **`.split`**: Implements `box-sizing: border-box` to ensure pane widths are calculated correctly.

Sources: [gdbgui/static/css/splitjs-gdbgui.css:17-24](), [gdbgui/static/css/splitjs-gdbgui.css:37-46]()

### 4.2 Syntax Highlighting (Pygments Monokai)
Source code syntax highlighting is provided by a customized Monokai theme. gdbgui overrides certain Pygments defaults to better fit the UI:

*   **`.monokai .cp` (Preproc)**: Changed from grey to pink (`#e8636f`).
*   **`.monokai .cpf` (PreprocFile)**: Changed from grey to yellow (`#fbff00`).
*   **`.monokai .flash`**: A custom animation used to draw attention to code changes.

Sources: [gdbgui/static/vendor/css/pygments/monokai.css:15-21](), [gdbgui/static/vendor/css/pygments/monokai.css:47-51]()

## 5. Animations and Effects

gdbgui uses standard CSS keyframes for UI feedback.

```mermaid
graph LR
    subgraph "Animations"
        spin["@keyframes spin"]
        flash["@keyframes flash-animation-monokai"]
    end
    
    spin --> refresh[".glyphicon-refresh-animate"]
    flash --> codeflash[".monokai .flash"]
    
    refresh -.-> |"Visualizes"| Loading["Ongoing GDB Operations"]
    codeflash -.-> |"Visualizes"| Change["Variable/Memory Updates"]
```

*   **Spin**: A 0.7s infinite linear rotation used for refresh icons during background tasks.
*   **Flash**: A 3.0s transition from white/grey to the default background, used in the Monokai theme to highlight updated values.

Sources: [gdbgui/static/css/gdbgui.css:423-444](), [gdbgui/static/vendor/css/pygments/monokai.css:15-33]()

## 6. Modal Styling
Modals (Settings, Help, Variable Hover) are managed with fixed positioning and high z-index.

*   **`.fullscreen_modal`**: A full-screen overlay with `background: rgba(0, 0, 0, 0.8)` and `z-index: 120`.
*   **`#gdb_settings_modal`**: A centered white box with `max-height: 85%` and `overflow: auto` for configuration options.
*   **`.blur`**: A filter effect (`blur(3px)`) applied to the background when a modal is active.

Sources: [gdbgui/static/css/gdbgui.css:303-326](), [gdbgui/static/css/gdbgui.css:314-316]()

---

# Page: JavaScript Architecture

# JavaScript Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [.eslintrc.json](.eslintrc.json)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.vulture_whitelist.py](.vulture_whitelist.py)
- [docs/changelog.md](docs/changelog.md)
- [gdbgui/server/app.py](gdbgui/server/app.py)
- [gdbgui/src/js/Actions.ts](gdbgui/src/js/Actions.ts)
- [gdbgui/src/js/GdbApi.tsx](gdbgui/src/js/GdbApi.tsx)
- [gdbgui/src/js/GdbMiOutput.tsx](gdbgui/src/js/GdbMiOutput.tsx)
- [gdbgui/src/js/InitialStoreData.ts](gdbgui/src/js/InitialStoreData.ts)
- [gdbgui/src/js/TopBar.tsx](gdbgui/src/js/TopBar.tsx)
- [gdbgui/src/js/types.d.ts](gdbgui/src/js/types.d.ts)
- [package.json](package.json)
- [tests/test_backend.py](tests/test_backend.py)
- [tsconfig.json](tsconfig.json)
- [webpack.config.js](webpack.config.js)
- [yarn.lock](yarn.lock)

</details>



## Purpose and Scope

This document describes the JavaScript/TypeScript architecture of gdbgui's frontend, including its state management patterns, the `statorgfc` global store, WebSocket communication via `GdbApi`, and the build pipeline. gdbgui uses a reactive, component-based architecture to provide a real-time debugging interface.

## Core Technologies

gdbgui's frontend is a Single Page Application (SPA) built with the following stack:

| Technology | Version | Purpose |
|------------|---------|---------|
| React | 16.8+ | UI component framework [package.json:13]() |
| TypeScript | 3.3+ | Static typing and IDE support [package.json:43]() |
| Socket.IO-client| 4.1+ | Real-time WebSocket communication [package.json:16]() |
| statorgfc | 0.1.6 | Centralized state management [package.json:17]() |
| Webpack | 4.19.0 | Module bundling and asset pipeline [package.json:44]() |
| xterm.js | 4.8.0 | Terminal emulation for GDB and program I/O [package.json:18]() |

Sources: [package.json:12-46](), [webpack.config.js:1-40]()

## Build Pipeline

The frontend is compiled using Webpack 4. It features two distinct entry points, allowing the dashboard and the main debugger to load only the necessary code.

```mermaid
graph TD
    subgraph "Build Process"
        Entry["webpack.config.js Entry Points"] --> Main["gdbgui.tsx (Main Debugger)"]
        Entry --> Dash["dashboard.tsx (Session Manager)"]
        
        Main --> TS["ts-loader (transpilation)"]
        Dash --> TS
        
        CSS["CSS/PostCSS/Tailwind"] --> CL["css-loader"]
        
        TS --> WP["Webpack Bundler"]
        CL --> WP
        
        Plugin["ForkTsCheckerWebpackPlugin"] -.->|"Async Type Check"| TS
    end

    WP --> Out1["gdbgui/static/js/main.js"]
    WP --> Out2["gdbgui/static/js/dashboard.js"]
```

The `ts-loader` is configured for `transpileOnly: true` to speed up builds, while `ForkTsCheckerWebpackPlugin` performs type checking in a separate process.

Sources: [webpack.config.js:5-35](), [package.json:5-11]()

## State Management with statorgfc

gdbgui uses `statorgfc` for global state. Unlike Redux, `statorgfc` allows components to "connect" to specific keys in a global singleton store.

### Initial Store Data
The schema for the global state is defined in `InitialStoreData.ts`. This file initializes the store with default values and attempts to hydrate state from `localStorage` where applicable.

Key state categories include:
- **Environment**: `gdb_version`, `gdb_pid`, `gdb_command` [gdbgui/src/js/InitialStoreData.ts:17-21]()
- **Inferior State**: `stack`, `locals`, `threads`, `inferior_status` [gdbgui/src/js/InitialStoreData.ts:51-59]()
- **GDB MI**: `gdb_mi_output`, `queuedGdbCommands` [gdbgui/src/js/InitialStoreData.ts:104-111]()

### Data Flow Pattern
Components subscribe to state updates in their constructor using `store.connectComponentState`.

```mermaid
sequenceDiagram
    participant UI as React Component
    participant Actions as Actions.ts
    participant Store as statorgfc Store
    participant GdbApi as GdbApi.tsx
    
    UI->>UI: store.connectComponentState(this, ['stack', 'locals'])
    UI->>Actions: User clicks 'Step'
    Actions->>GdbApi: send_gdb_command('-exec-next')
    GdbApi->>Store: set('waiting_for_response', true)
    Note over GdbApi: WebSocket Roundtrip
    GdbApi->>Store: set('stack', newStackData)
    Store-->>UI: Trigger store_update_callback()
    UI->>UI: forceUpdate() / setState()
```

Sources: [gdbgui/src/js/InitialStoreData.ts:10-116](), [gdbgui/src/js/TopBar.tsx:182-194](), [gdbgui/src/js/types.d.ts:1-6]()

## GDB Communication (GdbApi & Dispatch Loop)

Communication with the Python backend occurs over a WebSocket namespace `/gdb_listener`.

### GdbApi
The `GdbApi` module is the primary interface for sending commands to GDB. It abstracts the Socket.IO `emit` calls. For example, `GdbApi.run_gdb_command` sends commands to the backend's `run_gdb_command` handler.

### process_gdb_response
When the backend receives output from GDB (via `pygdbmi`), it emits a `gdb_response` event. The frontend listens for these and dispatches them to appropriate handlers.

1. **Socket Listener**: Listens for `gdb_response`.
2. **Dispatch**: Analyzes the MI output (e.g., `*stopped`, `^done`).
3. **State Update**: Updates the `statorgfc` store, which triggers UI refreshes.

Sources: [gdbgui/server/app.py:167-175](), [gdbgui/src/js/TopBar.tsx:222](), [gdbgui/src/js/InitialStoreData.ts:111]()

## Key Frontend Modules

### Actions.ts
The `Actions` module contains high-level logic that orchestrates state changes and API calls. It serves as the "Controller" in the MVC-like structure of the frontend. It handles tasks like:
- Showing/hiding modals [gdbgui/src/js/TopBar.tsx:22-42]()
- Managing UI-only state (e.g., `set_line_state`) [gdbgui/src/js/TopBar.tsx:15-19]()
- Clearing caches [gdbgui/src/js/TopBar.tsx:223]()

### Constants and Types
- `constants.ts`: Stores magic strings, button codes (like `ENTER_BUTTON_NUM`), and enum-like objects for inferior states. [gdbgui/src/js/TopBar.tsx:16](), [gdbgui/src/js/InitialStoreData.ts:43]()
- `types.d.ts`: Provides ambient type definitions for third-party libraries like `statorgfc` that may lack native TS support. [gdbgui/src/js/types.d.ts:1-6]()

## UI Integration Pattern

Components typically follow a standard structure for interacting with the architecture:

1. **Import Store and Actions**: [gdbgui/src/js/TopBar.tsx:3-11]()
2. **Local State vs Global State**: Components maintain local state for UI-specific toggles (e.g., `show_spinner`) and connect to global state for debugging data (e.g., `source_code_state`). [gdbgui/src/js/TopBar.tsx:176-194]()
3. **Lifecycle Management**: Components use `store_update_callback` to react to specific state changes, such as clearing timeouts when a response arrives. [gdbgui/src/js/TopBar.tsx:199-208]()

Sources: [gdbgui/src/js/TopBar.tsx:169-225](), [gdbgui/src/js/InitialStoreData.ts:5-9]()

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gdbgui/cli.py](gdbgui/cli.py)
- [gdbgui/server/constants.py](gdbgui/server/constants.py)
- [gdbgui/server/http_routes.py](gdbgui/server/http_routes.py)
- [gdbgui/server/ptylib.py](gdbgui/server/ptylib.py)
- [gdbgui/server/server.py](gdbgui/server/server.py)
- [gdbgui/server/sessionmanager.py](gdbgui/server/sessionmanager.py)
- [requirements.in](requirements.in)
- [requirements.txt](requirements.txt)
- [tests/test_cli.py](tests/test_cli.py)

</details>



This page documents the server-side components of gdbgui and how they work together to provide a browser-based frontend for GDB. The backend is responsible for managing GDB processes, serving the web interface, and facilitating real-time communication between the frontend and GDB.

## Overview

The gdbgui backend is built on **Flask** and uses WebSockets via **Flask-SocketIO** to provide real-time communication. It interacts with GDB using the `pygdbmi` library, which handles communication through GDB's Machine Interface (MI) protocol. Unlike standard terminal wrappers, gdbgui manages a complex **three-PTY architecture** to separate GDB control, user interaction, and debugged program I/O.

```mermaid
graph TD
    subgraph "gdbgui Backend (Python)"
        App["Flask App (app.py)"]
        Manager["SessionManager"]
        SocketIO["Flask-SocketIO"]
        PtyLib["ptylib.Pty"]
    end

    subgraph "Process Space"
        GDB["GDB Process"]
        Inferior["Debugged Program"]
    end

    Browser["Browser Client"] <-->|"HTTP / WebSocket"| App
    App <--> Manager
    Manager <-->|"pty_for_gdb"| GDB
    GDB <-->|"pty_for_debugged_program"| Inferior
    Manager <-->|"pty_for_gdbgui (MI)"| GDB
```
Sources: [gdbgui/server/sessionmanager.py:16-34](), [gdbgui/server/app.py:1-50](), [gdbgui/server/ptylib.py:19-43]()

## Core Components

### Flask Server
The web server layer handles static asset delivery, source code highlighting, and session metadata. It uses a `Blueprint` for modular routing and incorporates security features like CSRF protection and optional SSL.

For details, see [Flask Server](#4.1).

Sources: [gdbgui/server/http_routes.py:28-30](), [gdbgui/server/server.py:35-58]()

### GDB Integration & Session Management
The backend tracks multiple debugging sessions through a `SessionManager`. Each `DebugSession` object encapsulates the state of a GDB process, including its process ID, start time, and associated pseudo-terminals (PTYs). 

The integration relies on a unique three-PTY setup:
1. `pty_for_gdb`: The main terminal where the GDB process itself runs.
2. `pty_for_gdbgui`: A dedicated MI (Machine Interface) channel for structured data exchange.
3. `pty_for_debugged_program`: The terminal where the program being debugged prints its output.

For details, see [GDB Integration](#4.2).

```mermaid
classDiagram
    class SessionManager {
        +dict debug_session_to_client_ids
        +add_new_debug_session(gdb_command, client_id)
        +remove_debug_session(debug_session)
        +connect_client_to_debug_session(gdbpid, client_id)
    }
    class DebugSession {
        +int pid
        +IoManager pygdbmi_controller
        +Pty pty_for_gdbgui
        +Pty pty_for_gdb
        +Pty pty_for_debugged_program
        +terminate()
    }
    class Pty {
        +int stdin
        +int stdout
        +read()
        +write(data)
    }
    SessionManager "1" *-- "many" DebugSession
    DebugSession "1" *-- "3" Pty
```
Sources: [gdbgui/server/sessionmanager.py:16-65](), [gdbgui/server/sessionmanager.py:84-116](), [gdbgui/server/ptylib.py:19-22]()

### WebSocket Communication
Real-time interaction is handled by `Flask-SocketIO`. When a user types a command in the frontend, it is emitted as a `run_gdb_command` event. The backend routes this to the appropriate `DebugSession`, sends it to GDB, and streams the parsed MI response back to the client.

For details, see [WebSocket Communication](#4.3).

Sources: [gdbgui/server/server.py:67-68](), [requirements.txt:25-26]()

## Terminal Management (ptylib)

The `ptylib.py` module provides a cross-platform (macOS/Linux) `Pty` class. It uses `pty.fork()` to spawn GDB and `pty.openpty()` to create virtual terminals for program I/O. This ensures that `gdbgui` can capture all output, even if the debugged program expects a TTY.

| Method | Role | Code Entity |
|--------|------|-------------|
| Initialization | Spawns process or opens PTY pair | `Pty.__init__` [gdbgui/server/ptylib.py:22]() |
| Reading | Non-blocking read via `select` | `Pty.read` [gdbgui/server/ptylib.py:71]() |
| Writing | Encodes and writes to master FD | `Pty.write` [gdbgui/server/ptylib.py:84]() |
| Sizing | Updates terminal `winsize` via `ioctl` | `Pty.set_winsize` [gdbgui/server/ptylib.py:63]() |

Sources: [gdbgui/server/ptylib.py:19-87]()

## Security and Authentication

### SSL and Encryption
gdbgui supports optional SSL through the `SSLify` extension. If a `--key` and `--cert` are provided via the CLI, the server wraps the Flask app to enforce HTTPS and provides an SSL context to the underlying Werkzeug/SocketIO server.

Sources: [gdbgui/server/server.py:51-58](), [gdbgui/cli.py:118-133]()

### Authentication
Access can be restricted using HTTP Basic Auth. The `cli.py` module parses credentials from either direct arguments (`--user`/`--password`) or an external file (`--auth-file`). Routes in `http_routes.py` are protected by an `@authenticate` decorator.

Sources: [gdbgui/cli.py:27-51](), [gdbgui/server/http_routes.py:129-130]()

## Command-Line Interface (CLI)

The entry point for the backend is `gdbgui/cli.py`. It uses `argparse` to configure the environment before invoking `run_server`.

```mermaid
graph LR
    CLI["gdbgui/cli.py"] -->|"get_parser()"| Args["Argparse Configuration"]
    Args -->|"run_server()"| Srv["gdbgui/server/server.py"]
    Srv -->|"init_app()"| Socket["Flask-SocketIO"]
    Srv -->|"socketio.run()"| Loop["Event Loop"]
```
Sources: [gdbgui/cli.py:68-71](), [gdbgui/server/server.py:35-47](), [gdbgui/server/server.py:94-101]()

---

# Page: Flask Server

# Flask Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/contact.md](docs/contact.md)
- [gdbgui/SSLify.py](gdbgui/SSLify.py)
- [gdbgui/cli.py](gdbgui/cli.py)
- [gdbgui/htmllistformatter.py](gdbgui/htmllistformatter.py)
- [gdbgui/py.typed](gdbgui/py.typed)
- [gdbgui/server/__init__.py](gdbgui/server/__init__.py)
- [gdbgui/server/constants.py](gdbgui/server/constants.py)
- [gdbgui/server/http_routes.py](gdbgui/server/http_routes.py)
- [gdbgui/server/http_util.py](gdbgui/server/http_util.py)
- [gdbgui/server/ptylib.py](gdbgui/server/ptylib.py)
- [gdbgui/server/server.py](gdbgui/server/server.py)
- [gdbgui/server/sessionmanager.py](gdbgui/server/sessionmanager.py)
- [gdbgui/templates/dashboard.html](gdbgui/templates/dashboard.html)
- [gdbgui/templates/gdbgui.html](gdbgui/templates/gdbgui.html)
- [tests/test_cli.py](tests/test_cli.py)

</details>



## Purpose and Scope

This document details the Flask server component of gdbgui, which serves as the backend web server for the gdbgui browser-based frontend. The Flask server is responsible for serving the web interface, handling HTTP requests, managing session lifecycles via the `SessionManager`, and providing security through CSRF protection, authentication middleware, and SSL support.

## Overview

The gdbgui Flask server provides a multi-session web interface to interact with GDB. It serves static assets, responds to HTTP requests for file contents, and manages `DebugSession` objects that encapsulate GDB processes and their associated pseudo-terminals (PTYs).

### Natural Language to Code Entity Mapping: Server Core

| System Concept | Code Entity | File Path |
|:---|:---|:---|
| **App Factory** | `app` (Flask instance) | [gdbgui/server/app.py:18-18]() |
| **Session Registry** | `SessionManager` | [gdbgui/server/sessionmanager.py:65-65]() |
| **Debug Instance** | `DebugSession` | [gdbgui/server/sessionmanager.py:16-16]() |
| **Route Definitions** | `blueprint` (Blueprint) | [gdbgui/server/http_routes.py:28-28]() |
| **Security Wrapper** | `SSLify` | [gdbgui/SSLify.py:13-13]() |
| **PTY Abstraction** | `Pty` | [gdbgui/server/ptylib.py:19-19]() |

Sources: [gdbgui/server/app.py](), [gdbgui/server/sessionmanager.py](), [gdbgui/server/http_routes.py](), [gdbgui/SSLify.py](), [gdbgui/server/ptylib.py]()

## Server Initialization and Configuration

The Flask server's lifecycle is managed by `run_server` in `server.py`, which integrates the Flask `app` with `Flask-SocketIO`.

### Initialization Flow

```mermaid
sequenceDiagram
    participant CLI as "cli.py"
    participant SRV as "server.py:run_server"
    participant SSL as "SSLify.py"
    participant SIO as "Flask-SocketIO"
    participant APP as "app.py:app"

    CLI->>SRV: Call run_server(app, socketio, ...)
    SRV->>SRV: get_ssl_context(key, cert)
    alt SSL Enabled
        SRV->>SSL: SSLify(app)
        SSL->>APP: app.before_request(redirect_to_ssl)
    end
    SRV->>SIO: socketio.init_app(app)
    SRV->>SIO: socketio.run(app, debug, extra_files, ...)
```

Sources: [gdbgui/server/server.py:35-101](), [gdbgui/SSLify.py:29-42]()

### Configuration Parameters
The server behavior is dictated by the `app.config` dictionary, populated during CLI parsing in `cli.py` [gdbgui/cli.py:199-259](). Key configurations include:
- `gdb_command`: The default GDB binary to invoke [gdbgui/server/constants.py:6-6]().
- `initial_binary_and_args`: The program to debug passed via CLI [gdbgui/cli.py:189-194]().
- `_manager`: An instance of `SessionManager` stored in the app context [gdbgui/server/http_routes.py:132-132]().

## HTTP Routes and Blueprints

Routes are organized within a Flask `Blueprint` named `http_routes` [gdbgui/server/http_routes.py:28-28]().

### Data Flow: Request Handling

```mermaid
graph TD
    subgraph "Request Processing"
        REQ["Incoming Request"] --> AUTH["@authenticate decorator"]
        AUTH --> CSRF["@csrf_protect decorator"]
        CSRF --> ROUTE{"Route Handler"}
    end

    subgraph "Handlers"
        ROUTE -- "GET /" --> GDBGUI["gdbgui()"]
        ROUTE -- "GET /dashboard" --> DASH["dashboard()"]
        ROUTE -- "GET /read_file" --> READ["read_file()"]
        ROUTE -- "PUT /kill_session" --> KILL["kill_session()"]
        ROUTE -- "POST /send_signal_to_pid" --> SIG["send_signal_to_pid()"]
    end

    subgraph "Logic Entities"
        GDBGUI --> TPL1["gdbgui.html"]
        DASH --> MGR1["SessionManager.get_dashboard_data()"]
        READ --> PYG["Pygments Highlighter"]
        KILL --> MGR2["SessionManager.remove_debug_session_by_pid()"]
        SIG --> OS["os.kill(pid, signal)"]
    end
```

Sources: [gdbgui/server/http_routes.py:31-240](), [gdbgui/server/sessionmanager.py:118-125]()

### Key Route Implementations

1.  **`read_file` (`/read_file`)**: Reads source code from the local filesystem. It uses `pygments` for syntax highlighting [gdbgui/server/http_routes.py:71-83](). It returns a JSON object containing `source_code_array` (lines of code), `last_modified_unix_sec`, and metadata [gdbgui/server/http_routes.py:88-98]().
2.  **`dashboard` (`/dashboard`)**: Fetches all active `DebugSession` data from the `SessionManager` and renders `dashboard.html` [gdbgui/server/http_routes.py:129-144]().
3.  **`kill_session` (`/kill_session`)**: Receives a `gdbpid` in a `PUT` request and instructs the `manager` to terminate the session and its associated GDB process [gdbgui/server/http_routes.py:186-200]().
4.  **`send_signal_to_pid` (`/send_signal_to_pid`)**: Maps string signal names (e.g., "SIGINT") to `signal` module constants and dispatches them to the target PID via `os.kill` [gdbgui/server/http_routes.py:202-240]().

## Security and Middleware

### Authentication
The `@authenticate` decorator (defined in `http_util.py`) enforces HTTP Basic Auth if credentials were provided via `--auth-file`, `--user`, or `--password` flags [gdbgui/cli.py:27-51]().

### CSRF Protection
State-changing routes (like `/read_file` and `/kill_session`) are protected by the `@csrf_protect` decorator [gdbgui/server/http_routes.py:32-33](), [gdbgui/server/http_routes.py:108-109](). The server generates a token via `add_csrf_token_to_session()` which is embedded in templates [gdbgui/server/http_routes.py:134-134](), [gdbgui/templates/dashboard.html:15-15]().

### SSL and HTTPS
If a `--key` and `--cert` are provided, the `SSLify` class is instantiated [gdbgui/server/server.py:55-55](). It performs two main tasks:
- **Redirection**: Redirects all `http://` traffic to `https://` [gdbgui/SSLify.py:64-81]().
- **HSTS**: Adds the `Strict-Transport-Security` header to all responses [gdbgui/SSLify.py:83-88]().

## Session Management

The `SessionManager` acts as the central registry for all active debugging sessions.

### Session Lifecycle

| Action | Implementation | Code Reference |
|:---|:---|:---|
| **Create** | `add_new_debug_session` | [gdbgui/server/sessionmanager.py:84-116]() |
| **Connect** | `connect_client_to_debug_session` | [gdbgui/server/sessionmanager.py:73-82]() |
| **Terminate** | `DebugSession.terminate` | [gdbgui/server/sessionmanager.py:38-46]() |
| **Cleanup** | `remove_debug_sessions_with_no_clients` | [gdbgui/server/sessionmanager.py:136-143]() |

The `DebugSession` object tracks the `pygdbmi_controller` and three distinct `Pty` objects (for GDB, the UI, and the debugged program) [gdbgui/server/sessionmanager.py:101-113]().

Sources: [gdbgui/server/sessionmanager.py]()

## Platform Constraints

The Flask server utilizes `pty.fork()` and `termios` for terminal emulation, which are unavailable on Windows [gdbgui/server/ptylib.py:9-15](). Consequently, the server explicitly blocks execution on Windows systems [gdbgui/server/ptylib.py:3-8]().

Sources: [gdbgui/server/ptylib.py]()

---

# Page: GDB Integration

# GDB Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gdbgui/cli.py](gdbgui/cli.py)
- [gdbgui/server/constants.py](gdbgui/server/constants.py)
- [gdbgui/server/http_routes.py](gdbgui/server/http_routes.py)
- [gdbgui/server/ptylib.py](gdbgui/server/ptylib.py)
- [gdbgui/server/server.py](gdbgui/server/server.py)
- [gdbgui/server/sessionmanager.py](gdbgui/server/sessionmanager.py)
- [requirements.in](requirements.in)
- [requirements.txt](requirements.txt)
- [tests/test_cli.py](tests/test_cli.py)

</details>



This page explains the technical implementation of how gdbgui interacts with GDB processes. It covers the three-PTY architecture, the use of `pygdbmi`, protocol negotiation, and the lifecycle of a `DebugSession`.

## 1. The Three-PTY Architecture

gdbgui utilizes a unique architecture involving three distinct Pseudo-Terminals (PTYs) for every debug session. This separation is critical for distinguishing between GDB's control interface, GDB's own console output, and the debugged program's I/O.

| PTY Name | Code Entity | Purpose |
| :--- | :--- | :--- |
| **GDB Main PTY** | `pty_for_gdb` | The primary PTY where the GDB process itself is spawned. This captures GDB's initial startup output and any manual console interactions. |
| **GDB MI PTY** | `pty_for_gdbgui` | A secondary PTY created via GDB's `new-ui` command. This is dedicated to the Machine Interface (MI) protocol used by the gdbgui backend. |
| **Inferior PTY** | `pty_for_debugged_program` | The PTY assigned to the program being debugged (the "inferior"). All `stdin`/`stdout` of the target program flows through here. |

### Architecture Diagram: Code Entity Space

This diagram maps the logical PTYs to the Python classes and variables defined in the backend.

```mermaid
flowchart TD
    subgraph "SessionManager (sessionmanager.py)"
        SM["SessionManager Class"]
        SM -- "creates" --> DS["DebugSession Class"]
    end

    subgraph "DebugSession Entities (sessionmanager.py)"
        DS -- "manages" --> P1["pty_for_gdb (Pty)"]
        DS -- "manages" --> P2["pty_for_gdbgui (Pty)"]
        DS -- "manages" --> P3["pty_for_debugged_program (Pty)"]
        DS -- "wraps P2" --> IOM["IoManager (pygdbmi)"]
    end

    subgraph "OS Processes"
        P1 -- "execvp" --> GDB["GDB Process"]
        GDB -- "new-ui mi2" --> P2
        GDB -- "set inferior-tty" --> P3
        P3 -- "contains" --> PROG["Debugged Program"]
    end
```
Sources: [gdbgui/server/sessionmanager.py:84-116](), [gdbgui/server/ptylib.py:22-49]()

## 2. pygdbmi and IoManager Usage

gdbgui relies on the `pygdbmi` library to parse GDB's Machine Interface (MI) output into structured Python dictionaries.

The `IoManager` is initialized within `add_new_debug_session` [gdbgui/server/sessionmanager.py:101-106](). It takes the file descriptors from the `pty_for_gdbgui` (the MI-specific PTY) and wraps them. 

*   **Input**: Commands from the frontend are written to GDB via the `IoManager`'s write method (which writes to the PTY's `stdin`).
*   **Output**: The backend runs a background thread that polls the `IoManager` for new MI records.

Sources: [gdbgui/server/sessionmanager.py:9-106](), [gdbgui/server/ptylib.py:41-47]()

## 3. Startup and Protocol Negotiation

When a new session is initiated via `SessionManager.add_new_debug_session`, gdbgui performs a specific sequence of "Initial Execution" (`-iex`) commands to configure the GDB environment.

### Startup Command Sequence
The following commands are passed to GDB during invocation using the `-iex` flag [gdbgui/server/sessionmanager.py:89-97]():

1.  **`new-ui [mi_version] [pty_name]`**: Creates a new MI interpreter session on the dedicated `pty_for_gdbgui`.
2.  **`set inferior-tty [pty_name]`**: Redirects the debugged program's I/O to the `pty_for_debugged_program`.
3.  **`set pagination off`**: Ensures GDB does not pause and wait for "Return" key presses during long outputs, which would hang the automated parser.

### MI Version Negotiation
The `mi_version` is determined by the frontend or passed as a default (usually `mi2`). This allows gdbgui to maintain compatibility with different GDB versions that might support different MI protocol levels [gdbgui/server/sessionmanager.py:85-90]().

Sources: [gdbgui/server/sessionmanager.py:84-100]()

## 4. DebugSession Lifecycle

The `DebugSession` class [gdbgui/server/sessionmanager.py:16-36]() manages the state of a single GDB instance and its associated clients.

### Lifecycle States

```mermaid
stateDiagram-v2
    [*] --> Initializing: add_new_debug_session()
    Initializing --> Active: Pty.pid captured
    Active --> MultiClient: add_client()
    MultiClient --> Active: remove_client()
    Active --> Terminated: remove_client() (count == 0)
    Active --> Terminated: terminate() / kill_session
    Terminated --> [*]
```

1.  **Creation**: A `DebugSession` is created with a `pygdbmi_controller`, three `Pty` objects, and the GDB `pid` [gdbgui/server/sessionmanager.py:17-34]().
2.  **Client Tracking**: Clients (browser tabs) are tracked via `client_ids`. A single `DebugSession` can be shared across multiple clients, which is how the "Dashboard" view facilitates multi-user or multi-tab debugging [gdbgui/server/sessionmanager.py:56-60]().
3.  **Termination**: When the last client disconnects, `remove_client` triggers `terminate()`, which sends a `SIGKILL` to the GDB process `pid` to prevent orphaned processes [gdbgui/server/sessionmanager.py:38-45](), [gdbgui/server/sessionmanager.py:61-62]().

Sources: [gdbgui/server/sessionmanager.py:16-63](), [gdbgui/server/sessionmanager.py:168-174]()

## 5. Implementation Details: Pty Class

The `Pty` class [gdbgui/server/ptylib.py:19-22]() is the low-level interface to the operating system's terminal emulation.

*   **Process Forking**: If a `cmd` is provided, it uses `pty.fork()` to create a child process and execute the command (e.g., launching GDB) [gdbgui/server/ptylib.py:23-43]().
*   **Terminal Control**: It manages terminal echo via `termios` [gdbgui/server/ptylib.py:51-61]() and window size via `fcntl.ioctl` with `TIOCSWINSZ` [gdbgui/server/ptylib.py:63-69]().
*   **Non-blocking Reads**: The `read()` method uses `select.select` with a zero timeout to perform non-blocking reads of GDB or program output [gdbgui/server/ptylib.py:71-82]().

Sources: [gdbgui/server/ptylib.py:19-87]()

---

# Page: WebSocket Communication

# WebSocket Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [docs/changelog.md](docs/changelog.md)
- [gdbgui/cli.py](gdbgui/cli.py)
- [gdbgui/server/app.py](gdbgui/server/app.py)
- [gdbgui/server/constants.py](gdbgui/server/constants.py)
- [gdbgui/server/http_routes.py](gdbgui/server/http_routes.py)
- [gdbgui/server/ptylib.py](gdbgui/server/ptylib.py)
- [gdbgui/server/server.py](gdbgui/server/server.py)
- [gdbgui/server/sessionmanager.py](gdbgui/server/sessionmanager.py)
- [gdbgui/src/js/InitialStoreData.ts](gdbgui/src/js/InitialStoreData.ts)
- [gdbgui/src/js/TopBar.tsx](gdbgui/src/js/TopBar.tsx)
- [requirements.in](requirements.in)
- [requirements.txt](requirements.txt)
- [tests/test_cli.py](tests/test_cli.py)

</details>



This document describes the WebSocket communication system in gdbgui, which provides real-time bidirectional data exchange between the browser frontend and Python backend. WebSockets enable the frontend to send commands to GDB and receive responses, as well as interact with pseudoterminals.

## Overview

The system uses `Flask-SocketIO` on the server side [gdbgui/server/app.py:31]() and the Socket.IO client in the browser. Communication occurs primarily over the `/gdb_listener` namespace [gdbgui/server/app.py:54]().

### Natural Language to Code Entity Mapping: Architecture

The following diagram maps high-level architectural concepts to the specific classes and files implementing them.

```mermaid
graph TD
    subgraph "Frontend (React/TypeScript)"
        GdbApi["GdbApi.ts"]
        Store["InitialStoreData.ts"]
        Actions["Actions.ts"]
    end

    subgraph "Backend (Python/Flask)"
        SocketServer["SocketIO (app.py)"]
        SManager["SessionManager (sessionmanager.py)"]
        DSession["DebugSession (sessionmanager.py)"]
        PtyLib["Pty (ptylib.py)"]
    end

    GdbApi -- "emit('run_gdb_command')" --> SocketServer
    SocketServer -- "calls" --> SManager
    SManager -- "manages" --> DSession
    DSession -- "owns" --> PtyLib
    SocketServer -- "emit('gdb_response')" --> GdbApi
    GdbApi -- "updates" --> Store
```

Sources: [gdbgui/server/app.py:28-31](), [gdbgui/server/sessionmanager.py:16-116](), [gdbgui/server/ptylib.py:19-49](), [gdbgui/src/js/InitialStoreData.ts:10-116]()

## Connection Lifecycle

The connection follows a strict validation and session assignment flow.

### Connection and Authentication
When a client connects to `/gdb_listener`, the server performs a CSRF check by comparing the `csrf_token` in the request arguments against the token stored in the Flask `session` [gdbgui/server/app.py:69-84](). 

1. **New Session**: If no `gdbpid` is provided, `SessionManager.add_new_debug_session` is called [gdbgui/server/app.py:106-108](). This creates three PTYs: `pty_for_debugged_program`, `pty_for_gdbgui` (MI interface), and `pty_for_gdb` (the interactive process) [gdbgui/server/sessionmanager.py:87-98]().
2. **Existing Session**: If a `desired_gdbpid` is provided, the client is attached to an existing `DebugSession` via `manager.connect_client_to_debug_session` [gdbgui/server/app.py:90-92]().
3. **Background Thread**: Once a session is established, the server ensures a background task `read_and_forward_gdb_and_pty_output` is running to poll all active PTYs [gdbgui/server/app.py:125-130]().

### Data Flow: Command Execution

```mermaid
sequenceDiagram
    participant Frontend as "GdbApi / Actions"
    participant Socket as "Flask-SocketIO"
    participant Manager as "SessionManager"
    participant GDB as "pygdbmi / PTY"

    Frontend->>Socket: run_gdb_command {cmd: [...]}
    Socket->>Manager: debug_session_from_client_id(request.sid)
    Manager-->>Socket: DebugSession object
    Socket->>GDB: pygdbmi_controller.write(cmd)
    Note over GDB: GDB processes command
    GDB-->>Socket: Background Reader captures output
    Socket->>Frontend: emit('gdb_response', data)
```

Sources: [gdbgui/server/app.py:167-193](), [gdbgui/server/sessionmanager.py:156-160](), [gdbgui/server/app.py:224-267]()

## Server-Side Implementation

### SessionManager and DebugSession
The `SessionManager` maintains a mapping of `DebugSession` objects to lists of client IDs (`request.sid`) [gdbgui/server/sessionmanager.py:67-69](). 
- `DebugSession` encapsulates the `pygdbmi.IoManager` and the three `Pty` instances required for a full debug environment [gdbgui/server/sessionmanager.py:17-34]().
- It tracks `client_ids` to determine when a session is orphaned; when the last client disconnects, the session (and its GDB process) is terminated [gdbgui/server/sessionmanager.py:59-62]().

### The Background Reader
The function `read_and_forward_gdb_and_pty_output` runs in a background thread managed by SocketIO [gdbgui/server/app.py:126-128](). It iterates through all active debug sessions and performs the following:
1. **GDB MI Output**: Reads from the `pygdbmi_controller` and emits `gdb_response` to all clients associated with that session [gdbgui/server/app.py:231-246]().
2. **User PTY**: Reads from `pty_for_gdb` and emits `user_pty_response` [gdbgui/server/app.py:248-257]().
3. **Program PTY**: Reads from `pty_for_debugged_program` and emits `program_pty_response` [gdbgui/server/app.py:259-267]().

Sources: [gdbgui/server/app.py:224-267](), [gdbgui/server/sessionmanager.py:65-174]()

## Client-Side Implementation

### Message Types
The frontend communicates via specific event names defined in the backend and handled in `GdbApi.ts` and `process_gdb_response.ts`.

| Event Type | Direction | Data Payload | Code Reference |
| :--- | :--- | :--- | :--- |
| `run_gdb_command` | Client -> Server | `{cmd: string[]}` | [gdbgui/server/app.py:167]() |
| `pty_interaction` | Client -> Server | `{data: {pty_name, action, key, rows, cols}}` | [gdbgui/server/app.py:132]() |
| `gdb_response` | Server -> Client | GDB/MI parsed output | [gdbgui/server/app.py:241]() |
| `user_pty_response` | Server -> Client | String data from GDB terminal | [gdbgui/server/app.py:255]() |
| `program_pty_response`| Server -> Client | String data from Inferior terminal | [gdbgui/server/app.py:265]() |
| `debug_session_connection_event` | Server -> Client | `{ok, message, pid, ...}` | [gdbgui/server/app.py:109]() |

### Store Integration
The frontend store tracks the communication state to provide UI feedback.
- `waiting_for_response`: A boolean set to true when a command is sent, triggering the spinner in `TopBar.tsx` [gdbgui/src/js/InitialStoreData.ts:102](), [gdbgui/src/js/TopBar.tsx:200-207]().
- `queuedGdbCommands`: An array used to buffer commands if the user interacts with the UI before the WebSocket connection is fully established [gdbgui/src/js/InitialStoreData.ts:111]().

## Security and Constraints

### CSRF and Origin Protection
The WebSocket upgrade request is protected by:
- `is_cross_origin(request)` check: Aborts if the request comes from an unexpected origin [gdbgui/server/app.py:65-67]().
- `csrf_token` validation: The client must pass a token in the connection URL that matches the server-side session token [gdbgui/server/app.py:69-84]().

### PTY Interaction
The `pty_interaction` event allows the frontend to send raw keystrokes to either the GDB console or the program's input. It also supports `set_winsize` to ensure the backend PTY dimensions match the `xterm.js` terminal size in the browser [gdbgui/server/app.py:154-160]().

Sources: [gdbgui/server/app.py:34-51](), [gdbgui/server/app.py:132-164](), [gdbgui/server/ptylib.py:63-69]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/installation.md](docs/installation.md)
- [noxfile.py](noxfile.py)

</details>



This document provides comprehensive instructions for developers who want to contribute to or modify the gdbgui project. It covers setting up a development environment, working with the codebase, testing, building, and publishing changes.

For information about installing and using gdbgui as an end user, see [Installation and Setup](#2).

## 1. Setting Up Development Environment

To develop gdbgui, you'll need to install several dependencies and set up your local environment.

### 1.1 Prerequisites

Before starting, ensure you have the following installed:

- **Python 3.13+**: The core backend language. [noxfile.py:11]()
- **nox**: Task automation tool used for all development workflows. [CONTRIBUTING.md:7-16]()
- **yarn**: JavaScript package manager for frontend dependencies. [CONTRIBUTING.md:18]()
- **GDB**: The GNU Debugger must be present on your system path. [docs/installation.md:78]()

You can install nox using `pipx` (recommended) or `pip`:

```bash
# Using pipx (recommended)
pipx install nox

# Using pip
pip install --user nox
```

### 1.2 Development Setup

The primary entry point for development is the `develop` nox session:

```bash
nox -s develop
```

This command performs the following actions:
1. Installs gdbgui in editable mode (`pip install -e .`). [noxfile.py:117]()
2. Runs `yarn install` to fetch frontend dependencies. [noxfile.py:118]()
3. Starts a concurrent process: `yarn start` to watch/rebuild JS files and `python -m gdbgui` to run the backend. [noxfile.py:120-121]()

**Note:** For browser testing, [disable browser caching](https://www.technipages.com/google-chrome-how-to-completely-disable-cache) to ensure changes are reflected immediately. [CONTRIBUTING.md:27]()

For details, see [Setting Up Development Environment](#5.1).

Sources: [noxfile.py:115-122](), [CONTRIBUTING.md:5-28](), [docs/installation.md:74-80]()

## 2. Development Workflow

The following diagram maps the high-level workflow to specific `nox` commands and code entities.

### Development Lifecycle Map
```mermaid
flowchart TD
    subgraph "Local Development"
        Start["nox -s develop"] -- "Spawns" --> YS["yarn start (Webpack Watch)"]
        Start -- "Spawns" --> PYM["python -m gdbgui"]
        YS -- "Updates" --> JS_DIR["gdbgui/static/js/"]
    end

    subgraph "Verification"
        Lint["nox -s lint"] -- "Runs" --> Black["black"]
        Lint -- "Runs" --> MyPy["mypy"]
        Lint -- "Runs" --> Prettier["prettier"]
        
        Test["nox -s tests"] -- "Calls" --> PT["python_tests (pytest)"]
        Test -- "Calls" --> JT["js_tests (yarn test)"]
    end

    subgraph "Distribution"
        Build["nox -s build"] -- "Creates" --> Dist["dist/ (sdist/wheel)"]
        Exe["nox -s build_executables_current_platform"] -- "Runs" --> ME["make_executable.py"]
        ME -- "Output" --> Bin["build/executable/gdbgui"]
    end

    PYM -.-> Lint
    Lint --> Test
    Test --> Build
```

Sources: [noxfile.py:37-58](), [noxfile.py:89-99](), [noxfile.py:115-122](), [noxfile.py:131-142](), [noxfile.py:165-171]()

## 3. Testing Framework

gdbgui utilizes separate testing stacks for the backend and frontend, unified under `nox`.

### 3.1 Python Tests
Backend tests are powered by `pytest` and `pytest-cov`. They reside in the `tests/` directory.
- **Command**: `nox -s python_tests` [noxfile.py:38]()
- **Coverage**: Configured via `.coveragerc`, targeting the `gdbgui` package. [noxfile.py:42]()

### 3.2 JavaScript Tests
Frontend tests use `Jest` and `ts-jest`.
- **Command**: `nox -s js_tests` [noxfile.py:48]()
- **Location**: Files are typically located in `gdbgui/src/js/tests`. [CONTRIBUTING.md:41]()

For details, see [Testing Framework](#5.2).

Sources: [noxfile.py:37-58](), [CONTRIBUTING.md:29-44]()

## 4. Code Quality and Linting

gdbgui enforces strict code quality through several tools:

| Tool | Purpose | Code Entity / Config |
| :--- | :--- | :--- |
| **Black** | Python Formatting | `black==22.10.0` [noxfile.py:25]() |
| **Mypy** | Static Type Checking | `mypy==1.6.1` [noxfile.py:28]() |
| **Flake8** | Python Linting | `flake8` [noxfile.py:27]() |
| **Vulture** | Dead Code Detection | `.vulture_whitelist.py` [noxfile.py:31]() |
| **Prettier** | JS/TS Formatting | `.prettierrc.js` [noxfile.py:19]() |

To run all checks: `nox -s lint`. [noxfile.py:89]()
To fix formatting: `nox -s autoformat`. [noxfile.py:102]()

Sources: [noxfile.py:13-33](), [noxfile.py:89-107]()

## 5. Build Process

The build system handles Python packaging, standalone binaries, and documentation.

### 5.1 Distribution Formats
- **Python Wheels**: Generated via `nox -s build`. This also triggers a frontend `yarn build` to ensure static assets are bundled. [noxfile.py:131-137]()
- **Standalone Binaries**: `PyInstaller` is used to create single-file executables for Linux, macOS, and Windows. [noxfile.py:165-171]()
- **PEX**: A Python Executable (PEX) file is generated in `build/executable/gdbgui.pex`. [noxfile.py:196-201]()

### 5.2 Internal Build Logic
The file `make_executable.py` contains the logic for configuring PyInstaller, including handling hidden imports and bundling the `gdbgui/static` directory. [noxfile.py:170]()

For details, see [Build Process](#5.3).

Sources: [noxfile.py:131-215](), [CONTRIBUTING.md:67-74]()

## 6. Documentation

Documentation is built using `mkdocs` with the `mkdocs-material` theme. [noxfile.py:23]()

- **Build**: `nox -s docs` creates the `site/` directory. [noxfile.py:110-112]()
- **Live Preview**: `nox -s watch_docs` starts a local server at `localhost:8000`. [noxfile.py:154-156]()
- **Deployment**: `nox -s publish_docs` deploys to the `gh-pages` branch. [noxfile.py:160-162]()

Sources: [noxfile.py:109-113](), [noxfile.py:153-163](), [CONTRIBUTING.md:46-65]()

## 7. Release Workflow

Publishing a new version follows a specific sequence:
1. Update `VERSION.txt`. [CONTRIBUTING.md:76]()
2. Ensure all CI tests pass on the `master` branch. [CONTRIBUTING.md:77]()
3. Run `nox -s publish`. This builds the package, uploads to PyPI via `twine`, and deploys documentation. [noxfile.py:145-151]()
4. Create a GitHub Release and attach the binary artifacts produced by CI. [CONTRIBUTING.md:79]()

Sources: [noxfile.py:144-151](), [CONTRIBUTING.md:75-80]()

---

# Page: Setting Up Development Environment

# Setting Up Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscode/settings.json](.vscode/settings.json)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/installation.md](docs/installation.md)
- [noxfile.py](noxfile.py)

</details>



This document provides a comprehensive guide for setting up and configuring a local development environment for `gdbgui`. It covers the necessary prerequisites, the primary development workflow using `nox`, and configuration for tools like VS Code.

## Prerequisites

Before setting up the development environment, ensure you have the following tools installed on your system. Note that as of version 0.14, `gdbgui` officially supports Linux and macOS.

| Dependency | Version / Requirement | Purpose |
| :--- | :--- | :--- |
| **Python** | 3.13+ | Backend logic, Flask server, and GDB process management [noxfile.py:11]() |
| **Node.js & yarn** | Latest stable | Managing frontend dependencies and the React build pipeline [CONTRIBUTING.md:18]() |
| **GDB** | MI version 2 or 3 | The underlying debugger engine [docs/installation.md:78-79]() |
| **nox** | Latest | Task automation for testing, linting, and development [CONTRIBUTING.md:7-12]() |

### System-Specific GDB Requirements
- **Linux**: `sudo apt install gdb python3` [docs/installation.md:84]()
- **macOS**: `brew install gdb`. Note that macOS users **must** codesign GDB to allow it to control other processes [docs/installation.md:88-93]().

## Development Environment Setup

The development environment is orchestrated by `nox`. The `develop` session provides a concurrent "watch" mode for both Python and JavaScript changes.

```mermaid
graph TD
    subgraph "Local Development Services"
        NoxDevelop["nox -s develop"]
        YarnStart["yarn start (Webpack Watch)"]
        FlaskServer["python -m gdbgui (Flask)"]
    end

    subgraph "Filesystem"
        JSSource["gdbgui/src/js/"]
        PySource["gdbgui/*.py"]
        StaticAssets["gdbgui/static/js/"]
    end

    NoxDevelop -->|"spawns"| YarnStart
    NoxDevelop -->|"executes"| FlaskServer
    
    JSSource -->|"watched by"| YarnStart
    YarnStart -->|"recompiles to"| StaticAssets
    PySource -->|"watched by"| FlaskServer
    
    FlaskServer -->|"serves"| StaticAssets
    
    style NoxDevelop stroke-dasharray: 5 5
```
Sources: [noxfile.py:116-122](), [CONTRIBUTING.md:21-25]()

### Starting the Environment
Run the following command in the root of the repository:
```bash
nox -s develop
```
This command performs several critical steps:
1.  Installs the current package in editable mode (`pip install -e .`) [noxfile.py:117]().
2.  Runs `yarn install` to fetch frontend dependencies [noxfile.py:118]().
3.  Starts `yarn start` in a background subprocess to watch JavaScript/TypeScript files and recompile them into `gdbgui/static/js/` upon changes [noxfile.py:120]().
4.  Launches the `gdbgui` Python module, which includes a reloader for backend Python changes [noxfile.py:121]().

### Browser Cache Configuration
Because the development server frequently updates static assets, you must **disable the browser cache** in your developer tools. Otherwise, the browser may serve stale versions of the compiled JavaScript bundle even after Webpack has rebuilt it.
Sources: [CONTRIBUTING.md:27](), [docs/contributing.md:27]()

## Project Structure and Configuration

### Key Directories
- `gdbgui/`: The core Python package [noxfile.py:32]().
- `gdbgui/src/js/`: Source TypeScript/React code [noxfile.py:20]().
- `gdbgui/static/js/`: Compiled JavaScript assets (ignored by git, except for releases) [.gitignore:16]().
- `tests/`: Backend Python tests [noxfile.py:32]().
- `gdbgui/src/js/tests/`: Frontend JavaScript tests [CONTRIBUTING.md:41]().

### VS Code Integration
The project includes a `.vscode/settings.json` file to standardize the environment for Visual Studio Code users. It enforces:
- Disabling default Python formatting in favor of specific providers [.vscode/settings.json:2]().
- **Black** as the default formatter for Python files [.vscode/settings.json:5]().
- Formatting on save for both Python and JSON [.vscode/settings.json:4,8]().
- Association of `.spec` files with Python syntax (for PyInstaller) [.vscode/settings.json:11]().

### Git Configuration
The `.gitignore` file is configured to prevent development artifacts from being committed, including:
- `node_modules/` and `venv/` [.gitignore:3,14]().
- Compiled frontend assets in `gdbgui/static/js/*` [.gitignore:16]().
- Python bytecode and cache (`__pycache__`, `.pyc`) [.gitignore:12,17]().
- Coverage reports (`.coverage*`) [.gitignore:18]().

## Development Task Reference

| Command | Implementation | Description |
| :--- | :--- | :--- |
| `nox -s python_tests` | `pytest --cov=gdbgui` | Runs backend unit and integration tests [noxfile.py:38-43]() |
| `nox -s js_tests` | `yarn test` | Runs frontend Jest tests [noxfile.py:48-51]() |
| `nox -s lint` | `black`, `flake8`, `mypy`, `vulture` | Runs the full suite of static analysis tools [noxfile.py:89-99]() |
| `nox -s autoformat` | `black`, `prettier` | Automatically fixes code style issues [noxfile.py:102-106]() |
| `nox -s build` | `yarn build` + `setup.py` | Creates a production-ready source distribution and wheel [noxfile.py:131-137]() |

Sources: [noxfile.py:37-107](), [CONTRIBUTING.md:29-44]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.vulture_whitelist.py](.vulture_whitelist.py)
- [gdbgui/src/js/Actions.ts](gdbgui/src/js/Actions.ts)
- [jest.config.js](jest.config.js)
- [noxfile.py](noxfile.py)
- [tests/test_backend.py](tests/test_backend.py)
- [tests/test_ptylib.py](tests/test_ptylib.py)
- [tests/test_sessionmanager.py](tests/test_sessionmanager.py)

</details>



## Purpose and Scope

This document describes the testing framework used in the gdbgui project. It covers the Python and JavaScript testing infrastructure, how to run tests locally, and how tests are executed in the CI/CD pipeline. For information about setting up a development environment, see [Setting Up Development Environment](#5.1), and for details on the build process, see [Build Process](#5.3).

## Overview

gdbgui employs a comprehensive testing strategy that includes both Python backend tests and JavaScript frontend tests. The project utilizes Nox as a task runner to standardize and automate testing processes across different environments.

Title: Testing Framework Overview
```mermaid
graph TD
    subgraph "Testing_Framework"
        Nox["noxfile.py (Nox)"]
        Nox --> PyTest["pytest (python_tests)"]
        Nox --> JSTest["yarn test (js_tests)"]
        Nox --> Coverage["coverage (cover)"]
        
        PyTest --> PyBackend["tests/test_backend.py"]
        PyTest --> PyCLI["tests/test_cli.py"]
        PyTest --> PyPty["tests/test_ptylib.py"]
        PyTest --> PySession["tests/test_sessionmanager.py"]
        
        JSTest --> JSFrontend["gdbgui/src/js/tests/**"]
        
        Coverage --> Report[".coveragerc"]
    end
    
    subgraph "CI_CD_Integration"
        GitHub[".github/workflows/tests.yml"]
        GitHub --> TestRunner["GitHub Actions Runner"]
        TestRunner --> Nox
    end
```

Sources: [noxfile.py:37-58](), [.github/workflows/tests.yml:13-38](), [jest.config.js:1-8]()

## Python Tests

### Structure and Configuration

Python tests for gdbgui are written using `pytest` and are located in the `tests/` directory. The tests focus on verifying the functionality of the backend components, including the Flask server, GDB integration, and command-line interface.

Key test files include:
*   `tests/test_backend.py`: Tests Flask routes and WebSocket connectivity using `socketio.test_client` [tests/test_backend.py:11-46]().
*   `tests/test_ptylib.py`: Verifies the pseudo-terminal (PTY) abstraction used for GDB communication [tests/test_ptylib.py:6-11]().
*   `tests/test_sessionmanager.py`: Validates the lifecycle of debug sessions and dashboard data aggregation [tests/test_sessionmanager.py:4-13]().

Title: Python Backend Testing Entities
```mermaid
graph LR
    subgraph "Code_Entity_Space"
        T_Backend["tests/test_backend.py"]
        T_Pty["tests/test_ptylib.py"]
        T_SM["tests/test_sessionmanager.py"]
        
        S_App["gdbgui.server.app:app"]
        S_SIO["gdbgui.server.app:socketio"]
        S_Pty["gdbgui.server.ptylib:Pty"]
        S_Mgr["gdbgui.server.sessionmanager:SessionManager"]
    end

    T_Backend -->|tests| S_App
    T_Backend -->|tests| S_SIO
    T_Pty -->|tests| S_Pty
    T_SM -->|tests| S_Mgr
```

Sources: [tests/test_backend.py:4-8](), [tests/test_ptylib.py:1-7](), [tests/test_sessionmanager.py:1-6]()

### Running Python Tests

Python tests are executed via Nox:

```bash
nox -s python_tests
```

This session installs `pytest` and `pytest-cov`, runs the tests against the `gdbgui` package, and notifies the `cover` session [noxfile.py:38-44]().

Sources: [noxfile.py:38-44]()

## JavaScript Tests

### Structure and Configuration

JavaScript tests verify the functionality of the React-based frontend components. These tests use `Jest` with the `ts-jest` preset to handle TypeScript files [jest.config.js:1-8]().

*   **Test Location**: Defined in `jest.config.js` to match files in `gdbgui/src/js/tests/**` [jest.config.js:4]().
*   **Transformation**: Uses `ts-jest` for `^.+\.(j|t)sx?$` files [jest.config.js:5-7]().

### Running JavaScript Tests

JavaScript tests are executed via Nox:

```bash
nox -s js_tests
```

This command runs `yarn install`, `yarn test`, and `yarn build` to ensure both functional correctness and buildability of the frontend assets [noxfile.py:48-51]().

Sources: [noxfile.py:48-51](), [jest.config.js:1-8]()

## Coverage Analysis

Code coverage is enforced via the `coverage` tool. The configuration in `.coveragerc` excludes specific patterns like `pragma: no cover`, `if self.debug:`, and the `__main__` block [.coveragerc:1-10]().

The `cover` session in Nox:
1. Runs `coverage report`.
2. Omits `gdbgui/SSLify.py` from the report [noxfile.py:68]().
3. Enforces a minimum coverage threshold of **20%** via `--fail-under=20` [noxfile.py:69]().
4. Erases coverage data after reporting [noxfile.py:71]().

Sources: [noxfile.py:61-71](), [.coveragerc:1-10]()

## CI/CD Integration

gdbgui uses GitHub Actions to automate testing on the `master` branch and for pull requests [ .github/workflows/tests.yml:5-11]().

### Workflow Jobs

*   **run_tests**: Executes on `ubuntu-latest` with Python 3.13. It installs `gdb` via `apt` and runs `nox --session tests` [ .github/workflows/tests.yml:13-38]().
*   **build**: Verifies the build process by running `nox --session build` [ .github/workflows/tests.yml:39-58]().
*   **lint**: Runs the linting suite including `black`, `flake8`, `mypy`, and `vulture` [ .github/workflows/tests.yml:60-74]().
*   **docs**: Verifies that documentation can be built via `mkdocs` [ .github/workflows/tests.yml:76-90]().

Sources: [.github/workflows/tests.yml:1-91]()

## Linting and Code Quality

gdbgui employs a strict linting policy defined in the `lint` Nox session [noxfile.py:89-99]().

| Tool | Purpose | Command / Session |
| :--- | :--- | :--- |
| **Black** | Python code formatting | `black --check` [noxfile.py:91]() |
| **Flake8** | Python style enforcement | `flake8` [noxfile.py:92]() |
| **Mypy** | Static type checking | `mypy` [noxfile.py:93]() |
| **Vulture** | Dead code detection | `vulture` (uses `.vulture_whitelist.py`) [noxfile.py:75-85]() |
| **Prettier** | JS/TS code formatting | `npx prettier --check` [noxfile.py:13-21, 99]() |
| **Check-Manifest** | Verify MANIFEST.in | `check-manifest` [noxfile.py:95-97]() |

Sources: [noxfile.py:13-33](), [noxfile.py:75-99](), [.vulture_whitelist.py:1-21]()

## Summary of Local Test Commands

| Command | Description |
| :--- | :--- |
| `nox -s tests` | Run both Python and JS tests [noxfile.py:55-57]() |
| `nox -s python_tests` | Run pytest with coverage [noxfile.py:38-44]() |
| `nox -s js_tests` | Run yarn tests and build [noxfile.py:48-51]() |
| `nox -s lint` | Run all linters and format checkers [noxfile.py:89-99]() |
| `nox -s autoformat` | Fix formatting with Black and Prettier [noxfile.py:103-106]() |
| `nox -s cover` | Generate coverage report [noxfile.py:61-71]() |

Sources: [noxfile.py:37-113]()

---

# Page: Build Process

# Build Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintrc.json](.eslintrc.json)
- [.github/workflows/build_executable.yml](.github/workflows/build_executable.yml)
- [MANIFEST.in](MANIFEST.in)
- [make_executable.py](make_executable.py)
- [noxfile.py](noxfile.py)
- [package.json](package.json)
- [setup.py](setup.py)
- [webpack.config.js](webpack.config.js)
- [yarn.lock](yarn.lock)

</details>



This document details the build process for gdbgui, explaining how the codebase is transformed from source into deployable artifacts for development and production. It covers the frontend asset pipeline, Python packaging, standalone executable generation, and the automated release workflow.

## Overview

The gdbgui build process is responsible for transforming the source code into several deployable artifacts:

1. **Python Package**: Source distributions (sdist) and wheels for PyPI.
2. **JavaScript Bundle**: Compiled React/TypeScript assets served by the Flask backend.
3. **Standalone Executables**: Single-file binaries created via PyInstaller.
4. **PEX Files**: Python EXecutable files containing the app and all dependencies.

The build system uses `nox` [noxfile.py:6-10]() for task automation, `yarn` [package.json:5-11]() for JavaScript tooling, and `setuptools` [setup.py:26-79]() for Python packaging.

### Build Architecture

The following diagram maps the build stages to the specific code entities and tools involved.

**Diagram: Build Pipeline and Code Entities**
```mermaid
flowchart TD
    subgraph "Source Space"
        JSSrc["gdbgui/src/js/ (TypeScript/React)"]
        PySrc["gdbgui/ (Python)"]
        Static["gdbgui/static/ (Assets)"]
    end

    subgraph "Frontend Build (yarn)"
        Webpack["webpack.config.js"]
        TSLoader["ts-loader"]
        PostCSS["postcss-loader (Tailwind)"]
    end

    subgraph "Package Build (nox/setuptools)"
        NoxBuild["nox -s build"]
        SetupPy["setup.py"]
        Manifest["MANIFEST.in"]
    end

    subgraph "Binary Build (PyInstaller/Pex)"
        MakeExec["make_executable.py"]
        PyInst["PyInstaller"]
        PexTool["pex"]
    end

    JSSrc --> Webpack
    Webpack --> TSLoader & PostCSS
    TSLoader --> JSBundle["gdbgui/static/js/main.js"]

    JSBundle & PySrc & Static --> Manifest
    Manifest --> SetupPy
    SetupPy --> Artifacts["dist/ (sdist/wheel)"]

    Artifacts --> MakeExec
    MakeExec --> PyInst --> Binaries["build/executable/gdbgui_VERSION"]
    Artifacts --> PexTool --> PexFile["build/executable/gdbgui.pex"]
```
Sources: [noxfile.py:131-142](), [webpack.config.js:1-12](), [make_executable.py:84-106](), [setup.py:26-37]()

## Frontend Build Process

The frontend is a React SPA written in TypeScript. It must be compiled into standard JavaScript before the Python backend can serve it.

### Webpack Pipeline
The build is configured in `webpack.config.js`. It defines two entry points: `main` (`gdbgui.tsx`) and `dashboard` (`dashboard.tsx`) [webpack.config.js:4-8]().
- **Loaders**: Uses `ts-loader` for TypeScript and a combination of `style-loader`, `css-loader`, and `postcss-loader` for CSS/Tailwind [webpack.config.js:13-33]().
- **Output**: Assets are emitted to `gdbgui/static/js/` [webpack.config.js:10-12]().

### Build Commands
- **Development**: `yarn start` runs webpack in watch mode with `NODE_ENV=development` [package.json:6]().
- **Production**: `yarn build` runs webpack with `NODE_ENV=production` for minification [package.json:8]().

Sources: [webpack.config.js:4-39](), [package.json:5-11]()

## Python Distribution Build

Python packaging is handled by `setup.py` and automated via `nox`.

### `nox -s build`
This session performs a full production build of the Python package [noxfile.py:131-142]():
1. Cleans existing `dist/` and `build/` directories.
2. Runs `yarn` and `yarn build` to ensure frontend assets are fresh.
3. Executes `python setup.py sdist bdist_wheel` to create the distributions.
4. Runs `twine check` to validate the metadata.
5. Performs a smoke test by attempting to `pip install` the resulting package.

### Packaging Rules (`MANIFEST.in`)
The `MANIFEST.in` file is critical for ensuring the correct files are included in the final wheel [MANIFEST.in:1-43]():
- **Included**: `gdbgui/static/js` (the compiled frontend) is explicitly grafted [MANIFEST.in:9]().
- **Excluded**: The raw source directory `gdbgui/src` is pruned to reduce package size [MANIFEST.in:21]().
- **Excluded**: Development configs like `noxfile.py`, `webpack.config.js`, and `tests/` are removed [MANIFEST.in:15-38]().

Sources: [noxfile.py:131-142](), [MANIFEST.in:1-43](), [setup.py:26-79]()

## Binary Executable Generation

For users without a Python environment, gdbgui provides standalone binaries.

### PyInstaller (`make_executable.py`)
The script `make_executable.py` manages the PyInstaller build process. It dynamically generates a `.spec` file to include versioning in the binary name [make_executable.py:18-65]().

**Key Functions in `make_executable.py`**:
- `write_spec_with_gdbgui_version_in_name`: Creates the PyInstaller spec. It explicitly adds `static/`, `templates/`, and `VERSION.txt` to the bundle [make_executable.py:28-32](). It also handles `hiddenimports` for WebSocket drivers like `engineio.async_drivers.threading` [make_executable.py:33-37]().
- `verify`: Performs a smoke test by running the generated binary with the `--version` flag [make_executable.py:67-75]().
- `generate_md5`: Creates a checksum for the final binary [make_executable.py:77-82]().

### PEX Build
The `nox -s build_pex` session uses the `pex` tool to create a self-contained executable Python environment [noxfile.py:195-214]().
- It packages the current directory (`.`) and sets the entry point to the `gdbgui` console script [noxfile.py:202-205]().
- The resulting `.pex` file is stored in `build/executable/gdbgui.pex` [noxfile.py:200]().

Sources: [make_executable.py:18-106](), [noxfile.py:165-171](), [noxfile.py:195-214]()

## Release and Publish Workflow

The release process is automated via GitHub Actions and `nox`.

**Diagram: Release Data Flow**
```mermaid
flowchart LR
    Release["GitHub Release Tag"] --> GHA["GitHub Action: build_executable.yml"]
    GHA --> NoxPub["nox -s publish"]
    
    subgraph "Publish Task"
        NoxPub --> BuildAll["nox -s build"]
        BuildAll --> Twine["twine upload dist/*"]
        Twine --> PyPI["PyPI"]
        NoxPub --> DocDeploy["mkdocs gh-deploy"]
        DocDeploy --> GitHubPages["GitHub Pages"]
    end
```

### Automated Steps
1. **CI Trigger**: Pushes to master or new releases trigger `.github/workflows/build_executable.yml` [build_executable.yml:3-9]().
2. **Platform Matrix**: The workflow runs on `ubuntu-latest` and `macos-latest` to generate platform-specific binaries [build_executable.yml:12-23]().
3. **Publishing**: The `nox -s publish` session builds the package, uploads it to PyPI using `twine`, and deploys the documentation to GitHub Pages [noxfile.py:145-151]().

### Platform Support
- **Linux/macOS**: Fully supported for builds and executables [setup.py:67-69]().
- **Windows**: Explicitly blocked in `setup.py` for versions >= 0.14.x [setup.py:6-11]().

Sources: [noxfile.py:145-151](), [.github/workflows/build_executable.yml:1-44](), [setup.py:6-11]()

---

# Page: User Guide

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

# Page: Basic Debugging

# Basic Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api.md](docs/api.md)
- [docs/faq.md](docs/faq.md)
- [docs/gettingstarted.md](docs/gettingstarted.md)
- [docs/guides.md](docs/guides.md)
- [docs/screenshots.md](docs/screenshots.md)
- [examples/README.md](examples/README.md)
- [examples/c/hello.c](examples/c/hello.c)
- [mkdocs.yml](mkdocs.yml)
- [screenshots/authentication.png](screenshots/authentication.png)
- [screenshots/console.png](screenshots/console.png)
- [screenshots/gdbgui.png](screenshots/gdbgui.png)

</details>



This page provides a technical walkthrough of fundamental debugging operations in `gdbgui`. It covers the lifecycle of a debugging session from binary loading to state inspection, detailing the interaction between the React frontend, the Flask backend, and the GDB Machine Interface (MI).

## Preparing the Target

To enable source-level debugging, programs must be compiled with debug symbols and reduced optimization. This ensures that the GDB `pygdbmi` parser can correlate machine addresses to high-level source lines.

*   **C/C++ (GCC/Clang):** Use `-ggdb` for GDB-specific symbols and `-O0` to prevent code motion that confuses the instruction pointer [docs/gettingstarted.md:1-4]().
*   **Rust:** Use `cargo build` (defaulting to debug profiles) or `rustc -g`. Note that Rust on macOS may require manual `symbol-file` loading in the gdbgui console if symbols are not automatically found [docs/guides.md:36-76]().

## Loading and Initialization

Loading a binary initiates a complex data flow. When a user provides a path in the `BinaryLoader` UI component, a request is sent to the backend to initialize a `DebugSession`.

```mermaid
sequenceDiagram
    participant FE as "Frontend (React/TypeScript)"
    participant BE as "Backend (Flask/SocketIO)"
    participant GDB as "GDB Process (via pty)"

    FE->>BE: socket.emit("run_gdb_command", {cmd: "file /path/to/bin"})
    BE->>GDB: -file-exec-and-symbols /path/to/bin
    GDB-->>BE: ^done
    BE-->>FE: socket.emit("gdb_response", payload)
    Note over FE: UI updates via process_gdb_response()
```

By default, `gdbgui` automatically inserts a breakpoint at `main` upon loading [docs/guides.md:18-19](). This behavior is configurable in the **Settings** modal (gear icon) [docs/gettingstarted.md:25-27]().

**Sources:** [docs/guides.md:9-23](), [docs/gettingstarted.md:5-10](), [examples/README.md:21-27]()

## Execution Control

Execution is managed via the `ControlButtons` component. These buttons map directly to GDB MI commands and have associated keyboard shortcuts for efficiency.

| UI Action | Keyboard Shortcut | GDB MI Command | Description |
| :--- | :--- | :--- | :--- |
| **Run** | `r` | `-exec-run` | Starts the inferior process [docs/gettingstarted.md:32](). |
| **Continue** | `c` | `-exec-continue` | Resumes execution until next breakpoint [docs/gettingstarted.md:33](). |
| **Next** | `n` / `→` | `-exec-next` | Steps over functions [docs/gettingstarted.md:34](). |
| **Step** | `s` / `↓` | `-exec-step` | Steps into functions [docs/gettingstarted.md:35](). |
| **Up** | `u` / `↑` | `up` (console) | Moves up the call stack [docs/gettingstarted.md:36](). |
| **Next Instr** | `m` | `-exec-next-instruction` | Machine-level step over [docs/gettingstarted.md:37](). |
| **Step Instr** | `,` | `-exec-step-instruction` | Machine-level step into [docs/gettingstarted.md:38](). |

**Sources:** [docs/gettingstarted.md:29-39](), [docs/screenshots.md:9-12]()

## Breakpoint Management

Breakpoints are managed through the `SourceCode` viewer or the `Breakpoints` panel.

*   **Setting:** Clicking a line number in the `SourceCode` component triggers a `-break-insert` command.
*   **Visual Feedback:** Breakpoints appear as red dots/icons in the gutter.
*   **Advanced:** For complex conditions, users can use the GDB console to set conditional breakpoints (e.g., `break file.c:10 if i > 5`) [docs/faq.md:29-31]().

**Sources:** [docs/guides.md:15-23](), [docs/screenshots.md:30-35]()

## State Inspection

When the program stops (e.g., `*stopped,reason="breakpoint-hit"`), `gdbgui` automatically fetches the current state.

### 1. Locals and Expressions
The `Locals` panel displays variables in the current frame. Complex structures (structs, classes) are rendered as a `GdbVariable` tree.
*   **Data Flow:** The frontend sends `-stack-list-variables --simple-values`.
*   **Interaction:** Clicking a collapsed member triggers `-var-create` and `-var-list-children` to lazily load nested data [docs/screenshots.md:46-70]().
*   **Radix:** The base (Hex/Dec/Bin) can be toggled globally or per variable [docs/screenshots.md:57-59]().

### 2. Call Stack and Threads
The `Threads/Stack` display allows switching context.
*   **Implementation:** Clicking a frame in the stack list sends `-stack-select-frame <id>`. This causes the `SourceCode` component to sync to the new file/line and the `Locals` to refresh for that frame's scope [docs/screenshots.md:17-23]().

### 3. Memory and Registers
*   **Memory Viewer:** Displays raw bytes. Hex addresses in the console or variable tree are clickable links that jump to that address in the memory view [docs/screenshots.md:73-80]().
*   **Registers:** Displays all CPU registers. Values that changed since the last stop are highlighted [docs/screenshots.md:81-86]().

**Sources:** [docs/screenshots.md:46-86](), [examples/c/hello.c:8-30]()

## The GDB Console

The console is a critical fallback and power-user tool. It provides:
*   **Direct MI/CLI Access:** Users can type raw GDB commands [docs/faq.md:29-31]().
*   **Tab Completion:** Integrated with GDB's internal completion engine [docs/screenshots.md:92]().
*   **Command History:** Accessible via Up/Down arrows [docs/screenshots.md:95]().
*   **Output Monitoring:** Displays `~` (console stream), `&` (log stream), and `*` (exec async) records from the GDB MI [docs/screenshots.md:88-97]().

```mermaid
graph LR
    User["User Input"] --> Console["gdbgui Console UI"]
    Console --> Action["Action: run_gdb_command"]
    Action --> Socket["WebSocket (Socket.io)"]
    Socket --> PyGDB["pygdbmi IoManager"]
    PyGDB --> GDB_Proc["GDB Subprocess"]
```

**Sources:** [docs/screenshots.md:88-97](), [docs/faq.md:1-5](), [docs/faq.md:29-31]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [screenshots/dashboard.png](screenshots/dashboard.png)
- [screenshots/hover.png](screenshots/hover.png)
- [screenshots/memory.png](screenshots/memory.png)
- [screenshots/radix.gif](screenshots/radix.gif)
- [screenshots/reverse_debugging.png](screenshots/reverse_debugging.png)
- [screenshots/tree_explorer.png](screenshots/tree_explorer.png)

</details>



This page documents the advanced capabilities of gdbgui that enhance debugging productivity beyond basic functionality. These features leverage the GDB Machine Interface (MI) to provide high-level visualizations and control mechanisms for complex debugging scenarios.

## Variable Inspection Enhancements

gdbgui offers several advanced features for inspecting and visualizing variables during debugging sessions, primarily managed through the `GdbVariable` tree components.

### Interactive Variable Tree Explorer

The tree explorer visualizes complex data structures hierarchically, navigating nested structures, arrays, and objects. It uses GDB MI variable objects (`-var-create`) to maintain stateful tracking of variables across execution steps.

**Interactive Tree Explorer Logic**

```mermaid
graph TD
    subgraph "Variable Tree Explorer [UIComponents]"
        Root["Root Object [GdbVariable]"] --> Member1["Member 1: Value"]
        Root --> Struct["Struct Member"]
        Root --> Array["Array Member"]
        
        Struct --> Field1["Field1: Value"]
        Struct --> Field2["Field2: Value"]
        
        Array --> Element1["[0]: Value"]
        Array --> Element2["[1]: Value"]
        Array --> ElementN["[n]: Value"]
    end
    
    subgraph "State Management [statorgfc]"
        Store["InitialStoreData"] --> |"tracks"| VarObjects["GDB Variable Objects"]
    end
    
    Click["User Interaction"] --> |"Expand"| VarUpdate["-var-list-children"]
    VarUpdate --> VarObjects
    VarObjects --> Root
```

Sources: [CHANGELOG.md:299-301](), [CHANGELOG.md:139-140]()

### Variable Radix Change

Users can view variable values in different number bases (decimal, hexadecimal, octal, binary). This is implemented by sending the `-var-set-format` MI command to GDB, which then returns the string representation in the requested radix.

**Radix Selection Data Flow**

```mermaid
sequenceDiagram
    participant User
    participant UI as "GdbVariable Component"
    participant Socket as "WebSocket (gdb_listener)"
    participant GDB as "GDB MI Process"
    
    User->>UI: Select Radix (Hex/Dec/Bin)
    UI->>Socket: emit("run_gdb_command", "-var-set-format var1 hex")
    Socket->>GDB: Write to pty_for_gdbgui
    GDB-->>Socket: {value: "0x..."}
    Socket-->>UI: dispatch("gdb_response")
    UI->>User: Update Display
```

Sources: [CHANGELOG.md:263-264](), [CHANGELOG.md:126-128](), [screenshots/radix.gif]()

### Variable Value Hovering

When hovering over variables in the `SourceCode` view, gdbgui attempts to resolve the expression under the cursor using GDB's `data-evaluate-expression`.

Sources: [CHANGELOG.md:325-326](), [screenshots/hover.png]()

## Memory and Register Inspection

### Memory Viewer

The memory viewer provides a hex-dump style interface for inspecting raw RAM. It allows specifying an address or symbol and a range to read.

Sources: [screenshots/memory.png]()

### Register Viewing

The registers panel displays CPU register states. Descriptions for registers are retrieved where supported by GDB to provide context for architecture-specific flags.

Sources: [CHANGELOG.md:178-180](), [CHANGELOG.md:8-9]()

## Multi-Session and Dashboard

The dashboard acts as a session manager, allowing users to track multiple active debug sessions and connect to or terminate them.

**Dashboard Architecture**

```mermaid
graph TD
    subgraph "Backend [app.py / SessionManager]"
        SM["SessionManager"] --> S1["DebugSession (PID 123)"]
        SM --> S2["DebugSession (PID 456)"]
        SM --> Kill["kill_session route"]
    end
    
    subgraph "Frontend [Dashboard.tsx]"
        DB["Dashboard UI"] --> |"GET /dashboard"| SM
        DB --> |"POST /kill_session"| Kill
    end
```

Sources: [CHANGELOG.md:183-184](), [CHANGELOG.md:60-61](), [screenshots/dashboard.png]()

## Terminal Architecture

gdbgui utilizes a three-PTY architecture to separate different streams of communication, ensuring that program output does not interfere with GDB MI parsing.

1.  **pty_for_gdb**: The primary interactive terminal for manual GDB commands.
2.  **pty_for_gdbgui**: The MI (Machine Interface) channel used by the backend to programmatically control GDB.
3.  **pty_for_debugged_program**: The terminal where the inferior (debugged) program's `stdout` and `stderr` are redirected.

Sources: [CHANGELOG.md:51-57](), [CHANGELOG.md:29-31]()

## Remote Access and Security

### Authentication and SSL

For remote debugging, gdbgui supports securing the Flask server using SSL/TLS and basic authentication.

*   **Authentication**: Configured via `--user` and `--password` flags.
*   **SSL**: Configured via `--key` and `--cert` flags, utilizing the `SSLify` middleware.

Sources: [CHANGELOG.md:154-156](), [CHANGELOG.md:237-238]()

### Source Path Remapping

When debugging binaries compiled on different systems (e.g., in a Docker container or CI build), the `--remap-sources` flag translates remote absolute paths to local filesystem paths.

Example: `gdbgui --remap-sources='{"/build/src": "/home/user/project/src"}'`

Sources: [CHANGELOG.md:92-93]()

## Advanced Debugging Modes

### Reverse Debugging with rr

gdbgui integrates with `rr` (Record and Replay). By launching with `--gdb-cmd "rr replay --"`, users gain access to reverse execution commands.

**Reverse Execution Flow**

```mermaid
graph LR
    UI["UI Buttons"] --> |"Shift + Click"| CMD["reverse-next / reverse-step"]
    CMD --> |"WebSocket"| BE["Backend"]
    BE --> |"pty_for_gdbgui"| GDB["GDB (via rr)"]
    GDB --> |"Undo Execution"| RR["rr Replay Engine"]
```

Sources: [CHANGELOG.md:51-54](), [CHANGELOG.md:94-96](), [screenshots/reverse_debugging.png]()

### Assembly View

The assembly view provides a side-by-side or fallback view when source code is missing. It supports both **Intel** and **AT&T** flavors, toggled via GDB configuration.

Sources: [CHANGELOG.md:228-229](), [CHANGELOG.md:149-151]()

### Signal Sending

The UI includes a dedicated component for sending Unix signals (SIGINT, SIGSEGV, SIGUSR1, etc.) to the inferior process or an arbitrary PID.

Sources: [CHANGELOG.md:208-209](), [CHANGELOG.md:111-113]()

---

# Page: Examples

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples.md](docs/examples.md)
- [examples/README.md](examples/README.md)
- [examples/c/hello.c](examples/c/hello.c)
- [examples/c/makefile](examples/c/makefile)
- [examples/c/sleeper.c](examples/c/sleeper.c)
- [examples/cpp/makefile](examples/cpp/makefile)
- [examples/cpp/sin.cpp](examples/cpp/sin.cpp)
- [examples/fortran/makefile](examples/fortran/makefile)
- [examples/golang/makefile](examples/golang/makefile)
- [examples/rust/README.md](examples/rust/README.md)
- [examples/rust/compile_and_debug.sh](examples/rust/compile_and_debug.sh)

</details>



This page provides technical details and walkthroughs for the example debugging scenarios included in the `gdbgui` source tree. These examples are designed to demonstrate the interaction between the `gdbgui` backend, the GDB MI protocol, and various programming languages.

## Overview

The `gdbgui` repository contains a dedicated `examples/` directory with source code and automation scripts for C, C++, Fortran, Go, and Rust [examples/README.md:1-4](). These examples serve as integration tests for the `DebugSession` and `SessionManager` components, ensuring that the backend correctly interprets GDB's responses for different call stacks and data structures.

### Language Support and Limitations
While `gdbgui` supports many languages, the level of source-level detail depends on the underlying GDB version and the debug symbols generated by the compiler.
*   **C/C++/Fortran**: Full source-level debugging with variable tree expansion.
*   **Rust/Go**: Depending on the GDB version, users may occasionally see machine code/assembly instead of source code due to GDB MI limitations [examples/README.md:26-27]().

Sources: [examples/README.md:1-28]()

---

## C Examples

The C examples demonstrate core GDB features like struct inspection, signal handling, and multi-threaded debugging.

### `hello.c`: Complex Data Structures
This example is used to test the `GdbVariable` tree rendering in the frontend. It contains nested structs, anonymous structs, unions, and function pointers [examples/c/hello.c:8-30]().

| Feature | Code Entity | Implementation Detail |
| :--- | :--- | :--- |
| **Nested Structs** | `s.substruct.dbl` | Tests recursive MI `-var-list-children` calls [examples/c/hello.c:43](). |
| **Anonymous Structs** | `s.fp` | Verifies that `gdbgui` handles flat access to anonymous members [examples/c/hello.c:45](). |
| **Function Pointers** | `s.ptr` | Assigned the address of `say_something` [examples/c/hello.c:46-47](). |
| **Unions** | `unionint`/`uniondouble` | Tests memory overlay visualization [examples/c/hello.c:26-29](). |

### `sleeper.c`: Process Interruption
`sleeper.c` implements an infinite loop with `sleep(2)` [examples/c/sleeper.c:7-14](). This is used to demonstrate:
1.  **Async Stop**: Sending `SIGINT` to the inferior process via the `send_signal_to_pid` route in `app.py`.
2.  **PTY Interaction**: How the `pty_for_debugged_program` handles continuous stdout from a background process [examples/c/sleeper.c:11-13]().

### `debug_segfault.c`: Post-Mortem Analysis
Used to demonstrate GDB's ability to catch `SIGSEGV` and point to the exact line of code causing the memory violation.

Sources: [examples/c/hello.c:1-64](), [examples/c/sleeper.c:1-18](), [examples/c/makefile:1-22]()

---

## C++ Examples

The C++ examples focus on modern language features and standard library visualization.

### `smart_ptr_demo.cpp` and `linked_list.cpp`
These examples test the frontend's ability to render complex pointer relationships.
*   **Linked List**: Demonstrates walking a chain of pointers in the "Locals" pane [examples/cpp/makefile:7-9]().
*   **Smart Pointers**: Tests GDB's pretty-printers for `std::unique_ptr` and `std::shared_ptr`.

### `sin.cpp`: Mathematical Debugging
A simple loop calculating sine values [examples/cpp/sin.cpp:7-10]().
*   **Data Flow**: `angle` is incremented by 20, and `result` is updated using `sin()` [examples/cpp/sin.cpp:8-9]().
*   **Use Case**: Ideal for testing the "Expressions" watch list and "Hover to view value" features.

Sources: [examples/cpp/sin.cpp:1-13](), [examples/cpp/makefile:1-18]()

---

## Rust, Go, and Fortran

### Rust Integration
The Rust example uses a helper script `compile_and_debug.sh` to bridge the `cargo` build system with the `gdbgui` backend [examples/rust/compile_and_debug.sh:1-6]().
*   **Build**: `cargo build` creates a debug binary in `./target/debug/hello` [examples/rust/compile_and_debug.sh:5]().
*   **Launch**: The script invokes `backend.py` directly, passing the binary path as a positional argument [examples/rust/compile_and_debug.sh:5]().

### Go Integration
The Go example is compiled with `gccgo` flags to ensure GDB compatibility:
`go build -o hello_go.a -gccgoflags "-w" hello.go` [examples/golang/makefile:4]().

### Fortran Integration
`fortran_array.f90` is used to verify that GDB's 1-based indexing for arrays is correctly reflected in the `gdbgui` UI [examples/fortran/makefile:3-5]().

Sources: [examples/rust/compile_and_debug.sh:1-6](), [examples/golang/makefile:1-6](), [examples/fortran/makefile:1-6]()

---

## Invocation Examples

The following table maps common debugging scenarios to specific `gdbgui` CLI flags.

| Scenario | Command | Technical Effect |
| :--- | :--- | :--- |
| **Standard Launch** | `gdbgui --args ./myprog arg1` | Sets the inferior-tty and loads symbols [docs/examples.md:17](). |
| **Custom GDB** | `gdbgui --gdb-cmd /path/to/gdb` | Overrides the default GDB binary path [docs/examples.md:28](). |
| **Remote Debugging** | `gdbgui -r --auth` | Enables password protection and binds to `0.0.0.0` [docs/examples.md:48-54](). |
| **Reverse Debugging** | `gdbgui --gdb-cmd "rr replay --"` | Interfaces with the `rr` project for deterministic replay [docs/examples.md:67](). |
| **Encrypted Session** | `gdbgui --key priv.key --cert host.cert` | Wraps the Flask/SocketIO server in SSL [docs/examples.md:62](). |

### System Mapping: CLI to Backend

This diagram shows how CLI arguments are transformed into backend configurations.

```mermaid
graph TD
    CLI["CLI Command"]
    Parser["argparse (backend.py)"]
    Session["DebugSession (backend.py)"]
    GDB["GDB Process"]

    CLI -->|"--gdb-cmd"| Parser
    CLI -->|"--args"| Parser
    Parser -->| "cmd_list" | Session
    Session -->| "subprocess.Popen" | GDB
    
    subgraph "Code Entities"
        Parser
        Session
    end
```

Sources: [docs/examples.md:1-81](), [examples/README.md:18-28]()

---

## Build and Automation Logic

The `Makefile` system in the `examples/` directory automates the lifecycle of a debug session.

```mermaid
sequenceDiagram
    participant M as Makefile
    participant C as Compiler (gcc/g++)
    participant G as gdbgui Backend
    participant B as Browser

    M->>C: Compile with -g (debug symbols)
    C-->>M: Binary generated
    M->>G: Launch with --args [binary]
    G->>G: Initialize DebugSession
    G->>G: Open PTYs for MI and Inferior
    G->>B: Trigger window.open()
    Note right of B: User clicks "Run" to start
```

### Key Make Targets
*   `make hello`: Builds `hello.c` with `std=c99` and `-g` [examples/c/makefile:3-5]().
*   `make threads`: Builds `threads.c` with `-lpthread` to test multi-thread views [examples/c/makefile:15-17]().

Sources: [examples/c/makefile:1-22](), [examples/README.md:18-28]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [gdbgui/__init__.py](gdbgui/__init__.py)
- [gdbgui/cli.py](gdbgui/cli.py)
- [gdbgui/server/constants.py](gdbgui/server/constants.py)
- [gdbgui/server/http_routes.py](gdbgui/server/http_routes.py)
- [gdbgui/server/ptylib.py](gdbgui/server/ptylib.py)
- [gdbgui/server/server.py](gdbgui/server/server.py)
- [gdbgui/server/sessionmanager.py](gdbgui/server/sessionmanager.py)
- [gdbgui/static/css/gdbgui.css](gdbgui/static/css/gdbgui.css)
- [package.json](package.json)
- [requirements.in](requirements.in)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tests/test_cli.py](tests/test_cli.py)
- [yarn.lock](yarn.lock)

</details>



This page provides definitions for codebase-specific terms, technical jargon, and architectural concepts used within the `gdbgui` project. It is intended to assist onboarding engineers in navigating the interaction between the Python backend, the GDB Machine Interface (MI), and the React frontend.

## GDB & Protocol Terms

### GDB/MI (Machine Interface)
The GDB/MI is a line-based, machine-oriented text protocol used by GDB for communication with IDEs and frontends [setup.py:46-46](). `gdbgui` relies on this protocol to programmatically control GDB and parse its output into structured data.

### pygdbmi
A core dependency of `gdbgui` [requirements.txt:40-40](). It is a Python library that manages the sub-process lifecycle of GDB and parses MI output into Python dictionaries [gdbgui/server/sessionmanager.py:9-9]().
*   **IoManager**: The class from `pygdbmi` used by `gdbgui` to handle non-blocking read/write operations to the GDB MI streams [gdbgui/server/sessionmanager.py:102-106]().

### Three-PTY Architecture
To provide a robust debugging experience, `gdbgui` manages three distinct Pseudo-Terminals (PTYs) for every debug session. This separation ensures that debugger control, user interaction, and program output do not interfere with each other.

| Component | Purpose | Implementation |
| :--- | :--- | :--- |
| **PTY for GDB** | Runs the main GDB process. This is what the user interacts with in the "GDB Console" tab. | `pty_for_gdb` [gdbgui/server/sessionmanager.py:31-31]() |
| **PTY for gdbgui (MI)** | A dedicated channel created via GDB's `new-ui` command to send/receive MI commands without cluttering the main console. | `pty_for_gdbgui` [gdbgui/server/sessionmanager.py:30-30]() |
| **PTY for Debugged Program** | Connected to the inferior process (the program being debugged) to capture its `stdout`/`stderr` and provide `stdin`. | `pty_for_debugged_program` [gdbgui/server/sessionmanager.py:32-32]() |

**Data Flow: Three-PTY Setup**
```mermaid
graph TD
    subgraph "Backend (Python)"
        SM["SessionManager"]
        DS["DebugSession"]
    end

    subgraph "PTY Entities"
        P1["pty_for_gdb (Interactive)"]
        P2["pty_for_gdbgui (MI Channel)"]
        P3["pty_for_debugged_program (Inferior)"]
    end

    SM -->|creates| DS
    DS -->|manages| P1
    DS -->|manages| P2
    DS -->|manages| P3

    P1 --- GDB["GDB Process"]
    P2 --- GDB
    P3 --- INF["Inferior Process"]
    
    Sources["Sources: gdbgui/server/sessionmanager.py:84-116"]
```

## Backend Architectural Concepts

### DebugSession
A class representing a single active debugging instance [gdbgui/server/sessionmanager.py:16-17](). It holds references to the `pygdbmi_controller`, the three PTYs, the process ID (PID), and the set of connected `client_ids` [gdbgui/server/sessionmanager.py:28-36]().

### SessionManager
A singleton-like object that manages the lifecycle of all `DebugSession` objects [gdbgui/server/sessionmanager.py:65-66](). It handles connecting clients to existing sessions via the dashboard or spawning new ones [gdbgui/server/sessionmanager.py:73-86]().

### Dashboard
A specialized view in `gdbgui` (accessible at `/dashboard`) that allows users to view all active GDB processes managed by the server and connect to or kill them [gdbgui/server/server.py:89-90]().

## Frontend Concepts

### statorgfc
The state management library used by the frontend [package.json:17-17](). It functions as a global store (similar to Redux) that holds the `InitialStoreData` and triggers React component re-renders when GDB responses are processed.

### xterm.js
The terminal emulator library used to render the three terminals in the browser [package.json:18-18](). Each terminal in the UI (GDB Console, gdbgui messages, and Program Output) is an instance of an `xterm` terminal.

## Key Files & Paths

*   `gdbgui/cli.py`: Entry point for the command-line interface. Handles argument parsing (e.g., `--gdb-cmd`, `--port`, `--remote`) [gdbgui/cli.py:68-186]().
*   `gdbgui/server/app.py`: Defines the Flask application and the SocketIO instance.
*   `gdbgui/server/ptylib.py`: Contains the `Pty` class, which wraps the low-level `pty` and `termios` modules to provide cross-platform (Unix/macOS) terminal support [gdbgui/server/ptylib.py:19-22]().
*   `gdbgui/static/css/gdbgui.css`: The primary stylesheet, integrating Tailwind CSS and custom component styles [gdbgui/static/css/gdbgui.css:1-3]().

## Code Entity Mapping

The following diagram maps high-level concepts to their specific implementations within the codebase.

**System to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        CLI["Command Line Interface"]
        SRV["Web Server"]
        WS["WebSocket Layer"]
        PTY["Terminal Emulator"]
    end

    subgraph "Code Entity Space"
        CLI_C["gdbgui.cli:main"]
        SRV_C["gdbgui.server.server:run_server"]
        WS_C["flask_socketio:SocketIO"]
        PTY_C["gdbgui.server.ptylib:Pty"]
    end

    CLI --> CLI_C
    SRV --> SRV_C
    WS --> WS_C
    PTY --> PTY_C

    Sources["Sources: gdbgui/cli.py:58-58, gdbgui/server/server.py:35-35, gdbgui/server/ptylib.py:19-19"]
```

## Abbreviations

*   **PID**: Process ID. Used to track the GDB process [gdbgui/server/sessionmanager.py:34-34]().
*   **MI**: Machine Interface.
*   **PTY**: Pseudo-Terminal.
*   **SSL**: Secure Sockets Layer. `gdbgui` supports SSL via the `--key` and `--cert` flags [gdbgui/cli.py:118-132]().

**Sources:**
- `setup.py:46-46`
- `requirements.txt:40-40`
- `gdbgui/server/sessionmanager.py:9-116`
- `gdbgui/server/ptylib.py:19-22`
- `gdbgui/server/server.py:35-90`
- `gdbgui/cli.py:58-186`
- `package.json:17-18`
- `gdbgui/static/css/gdbgui.css:1-3`