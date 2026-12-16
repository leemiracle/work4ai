<!-- source: DeepWiki mcp.deepwiki.com · repo cs01/gdbgui · page 1 Overview · fetched 2026-11-16 -->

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

