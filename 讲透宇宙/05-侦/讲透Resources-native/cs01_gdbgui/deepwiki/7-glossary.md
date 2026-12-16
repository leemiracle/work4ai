<!-- source: DeepWiki mcp.deepwiki.com · repo cs01/gdbgui · page 7 Glossary · fetched 2026-11-16 -->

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