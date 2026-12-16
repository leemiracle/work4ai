<!-- source: DeepWiki mcp.deepwiki.com · repo rehosting/penguin · page 9 Pengutils: Analysis Utilities and CLI Tools · fetched 2026-11-16 -->

# Pengutils: Analysis Utilities and CLI Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pengutils/pengutils/__init__.py](pengutils/pengutils/__init__.py)
- [pengutils/pengutils/events/__init__.py](pengutils/pengutils/events/__init__.py)
- [pengutils/pengutils/events/base.py](pengutils/pengutils/events/base.py)
- [pengutils/pengutils/events/types.py](pengutils/pengutils/events/types.py)
- [pengutils/pengutils/utils/__init__.py](pengutils/pengutils/utils/__init__.py)
- [pengutils/pengutils/utils/cli_breakpoint.py](pengutils/pengutils/utils/cli_breakpoint.py)
- [pengutils/pengutils/utils/cli_db.py](pengutils/pengutils/utils/cli_db.py)
- [pengutils/pengutils/utils/cli_guest_cmd.py](pengutils/pengutils/utils/cli_guest_cmd.py)
- [pengutils/pengutils/utils/cli_pengutils.py](pengutils/pengutils/utils/cli_pengutils.py)
- [pengutils/pengutils/utils/cli_plugins.py](pengutils/pengutils/utils/cli_plugins.py)
- [pengutils/pengutils/utils/util_events.py](pengutils/pengutils/utils/util_events.py)
- [pengutils/setup.cfg](pengutils/setup.cfg)
- [pyplugins/analysis/hooklogger.py](pyplugins/analysis/hooklogger.py)
- [pyplugins/interventions/remotectrl.py](pyplugins/interventions/remotectrl.py)

</details>



The `pengutils` package is a standalone Python library and toolset designed for post-analysis and runtime interaction with the Penguin rehosting system [pengutils/pengutils/__init__.py:1-25](). It provides a suite of Command Line Interface (CLI) tools that communicate with a running Penguin instance or query the SQLite-backed event database generated during emulation.

`pengutils` is architected to be used both inside the Penguin Docker container and as a standalone package installed via `pip` on a host machine [pengutils/pengutils/events/__init__.py:9-22]().

### System Interaction Overview

The following diagram illustrates how `pengutils` CLI tools bridge the gap between the host user and the internal Penguin/PANDA execution state.

**Figure 1: Pengutils to Penguin Communication Flow**
```mermaid
graph TD
    subgraph "Host Space (Pengutils)"
        [peng_meta_cli] --> [cli_breakpoint.py]
        [peng_meta_cli] --> [cli_plugins.py]
        [peng_meta_cli] --> [cli_db.py]
        [cli_guest_cmd.py]
    end

    subgraph "Penguin Runtime (PANDA)"
        [RemoteCtrl_Plugin] -- "Unix Socket" --- [cli_breakpoint.py]
        [RemoteCtrl_Plugin] -- "Unix Socket" --- [cli_plugins.py]
        [HookLogger_Plugin] -- "Internal API" --- [RemoteCtrl_Plugin]
        [DBLogger_Plugin] -- "SQLAlchemy" --> [plugins_db]
    end

    subgraph "Guest Space"
        [vhost_device_vsock] -- "VSOCK" --- [cli_guest_cmd.py]
    end

    [cli_db.py] -- "Read-Only" --> [plugins_db]
```
**Sources:** [pengutils/pengutils/utils/cli_pengutils.py:13-48](), [pyplugins/interventions/remotectrl.py:5-11](), [pengutils/pengutils/utils/cli_guest_cmd.py:5-21](), [pengutils/pengutils/utils/cli_db.py:5-36]()

---

### CLI Tools and Remote Control
The primary interface for runtime interaction is the `remotectrl.sock` Unix domain socket, managed by the `RemoteCtrl` plugin [pyplugins/interventions/remotectrl.py:14-16](). `pengutils` provides several specialized CLI tools to send JSON-formatted commands to this socket:

*   **Breakpoint Management**: `cli_breakpoint.py` allows users to dynamically set `uprobes` and `syscall` traces using "Action Strings" [pengutils/pengutils/utils/cli_breakpoint.py:1-31](). These are handled by the `HookLogger` plugin [pyplugins/analysis/hooklogger.py:5-13]().
*   **Plugin Management**: `cli_plugins.py` provides commands to `load`, `enable`, and `disable` Penguin plugins while the emulator is running [pengutils/pengutils/utils/cli_plugins.py:1-20]().
*   **Guest Execution**: `cli_guest_cmd.py` uses `vhost-device-vsock` to execute shell commands directly inside the rehosted guest environment [pengutils/pengutils/utils/cli_guest_cmd.py:96-103]().

For details on the socket protocol and available instrumentation commands, see **[CLI Tools and Remote Control (#9.1)]**.

**Sources:** [pengutils/pengutils/utils/cli_breakpoint.py:38-41](), [pyplugins/interventions/remotectrl.py:84-115](), [pengutils/pengutils/utils/cli_plugins.py:99-139]()

---

### Event Database and Data Models
Penguin records high-fidelity execution data into a SQLite database named `plugins.db`, typically located in the `results/latest/` directory [pengutils/pengutils/utils/__init__.py:23-29](). `pengutils` provides SQLAlchemy ORM models to interact with this data programmatically or via the `db` CLI.

**Core Data Entities:**
| Entity | Code Class | Description |
| :--- | :--- | :--- |
| **Event** | `Event` | Base class for all recorded telemetry [pengutils/pengutils/events/base.py](). |
| **Syscall** | `Syscall` | Captured system call entries, arguments, and return values [pengutils/pengutils/events/types.py](). |
| **Exec** | `Exec` | Process execution events (execve) [pengutils/pengutils/events/types.py](). |
| **Read/Write** | `Read`, `Write` | File I/O operations including filename and file descriptor [pengutils/pengutils/events/types.py](). |

The `cli_db.py` tool provides subcommands like `tasks`, `execs`, `syscalls`, `reads`, and `writes` to filter and export this data [pengutils/pengutils/utils/cli_db.py:107-200]().

For details on the database schema and query utilities, see **[Event Database and Data Models (#9.2)]**.

**Sources:** [pengutils/pengutils/events/__init__.py:53-61](), [pengutils/pengutils/utils/cli_db.py:38-47]()

---

### Package Architecture
`pengutils` is structured as a standard Python package with entry points defined in `setup.cfg` to provide the `peng` meta-CLI [pengutils/setup.cfg:32-38]().

**Figure 2: Code Entity Mapping**
| System Concept | Implementation Entity | File Path |
| :--- | :--- | :--- |
| **Meta-CLI** | `PenguinCLI(click.MultiCommand)` | [pengutils/pengutils/utils/cli_pengutils.py:13]() |
| **Socket Client** | `send_command(data, sock)` | [pengutils/pengutils/utils/util_events.py:20]() |
| **Socket Server** | `RemoteCtrl(Plugin)` | [pyplugins/interventions/remotectrl.py:84]() |
| **Instrumentation** | `HookLogger(Plugin)` | [pyplugins/analysis/hooklogger.py:114]() |
| **ORM Session** | `Session(engine)` | [pengutils/pengutils/utils/cli_db.py:140]() |

**Sources:** [pengutils/pengutils/utils/cli_pengutils.py:13-48](), [pengutils/pengutils/utils/util_events.py:20-40](), [pyplugins/interventions/remotectrl.py:84-93](), [pengutils/pengutils/utils/cli_db.py:139-141]()

---

