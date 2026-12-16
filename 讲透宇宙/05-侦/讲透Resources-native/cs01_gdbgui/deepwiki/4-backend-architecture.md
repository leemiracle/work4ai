<!-- source: DeepWiki mcp.deepwiki.com · repo cs01/gdbgui · page 4 Backend Architecture · fetched 2026-11-16 -->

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

