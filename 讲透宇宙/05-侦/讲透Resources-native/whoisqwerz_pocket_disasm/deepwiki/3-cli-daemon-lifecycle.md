<!-- source: DeepWiki mcp.deepwiki.com · repo whoisqwerz/pocket_disasm · page 3 CLI, Daemon & Lifecycle · fetched 2026-11-16 -->

# CLI, Daemon & Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocket_disasm/cli.py](pocket_disasm/cli.py)
- [pocket_disasm/daemon.py](pocket_disasm/daemon.py)
- [tests/test_daemon.py](tests/test_daemon.py)

</details>



## Purpose & Scope
This page provides a high-level overview of how users and external agents drive `pocket_disasm` through the command line interface, manage the background daemon lifecycle, handle persistent configuration, collect diagnostics, and perform self-updates. 

As a parent page, it summarizes the core subsystems and points to dedicated child pages for deep technical details.

Sources: `pocket_disasm/cli.py:1-492`, `pocket_disasm/daemon.py:1-178`

---

## Architectural Overview

The CLI and daemon infrastructure coordinate command routing, process state management, background output redirection, and diagnostics storage.

```mermaid
graph TD
    User["User / Agent"] --> CLI["cli.py:__main__ dispatch"]
    CLI --> Commands["Command Handlers"]
    Commands -->|serve| Supervisor["MultiSessionSupervisor"]
    Commands -->|start/stop| Daemon["daemon.py:start_daemon / stop_daemon"]
    Commands -->|doctor/config| Config["config.py:Settings"]
    Daemon --> RuntimeDir["%LOCALAPPDATA%\\PocketDisasm"]
    RuntimeDir --> Pid["pocket-disasm.pid"]
    RuntimeDir --> Logs["pocket-disasm.out.log / err.log"]
    RuntimeDir --> Events["events.log"]
```

Sources: `pocket_disasm/cli.py:1-492`, `pocket_disasm/daemon.py:1-178`

---

## Command Line Interface (#3.1)

The command line interface (`pocket_disasm/cli.py`) handles argument parsing and subcommand dispatch for managing the system [pocket_disasm/cli.py:1-491](). Subcommands include `control` for launching the Textual TUI [pocket_disasm/cli.py:113-118](), `serve` for starting the MCP server, `doctor` for environment checks [pocket_disasm/cli.py:71-91](), and `start`/`stop`/`restart` for background daemon control.

For details, see [Command Line Interface](#3.1).

Sources: `pocket_disasm/cli.py:1-492`

---

## Daemon Lifecycle (#3.2)

Background execution relies on PID files, cross-platform process probing (`kernel32.OpenProcess` on Windows [pocket_disasm/daemon.py:54-83]() and `os.kill` on POSIX [pocket_disasm/daemon.py:84-88]()), port availability checks, and log redirection. `start_daemon` spawns the server process with detached stdout/stderr streams [pocket_disasm/daemon.py:149-177](), while `stop_daemon` terminates processes gracefully or forcefully [pocket_disasm/daemon.py:129-147]().

```mermaid
graph TD
    Start["start_daemon()"] --> Spawn["subprocess.Popen()"]
    Spawn --> Redirect["Redirect to out/err logs"]
    Inspect["inspect_daemon()"] --> ReadPid["read_pidfile()"]
    ReadPid --> CheckProc["process_is_running()"]
    CheckProc --> Active["DaemonState(running=True)"]
    Stop["stop_daemon()"] --> Term["taskkill / SIGTERM"]
    Term --> Clean["remove_pidfile()"]
```

Sources: `pocket_disasm/daemon.py:1-178`

---

## Configuration & Settings (#3.3)

Persistent runtime configuration is managed by the `Settings` class [pocket_disasm/config.py](), which serializes properties like `ida_dir`, `host`, `port`, `base_port`, and `max_workers` to `config.json` inside the runtime directory located under `%LOCALAPPDATA%\PocketDisasm` on Windows [pocket_disasm/config.py]().

For details, see [Configuration & Settings](#3.3).

Sources: `pocket_disasm/config.py:1-200`

---

## Diagnostics & Event Logging (#3.4)

System activity, errors, and daemon lifecycle events are recorded using structured event logging (`append_event`, `append_exception`) stored in `events.log` alongside `pocket-disasm.out.log` and `pocket-disasm.err.log` [pocket_disasm/diagnostics.py]() [pocket_disasm/daemon.py:154-155](). These logs power diagnostic inspections and live log viewing in the CLI and TUI.

For details, see [Diagnostics & Event Logging](#3.4).

Sources: `pocket_disasm/diagnostics.py:1-150`, `pocket_disasm/daemon.py:149-178`

---

## Self-Update Mechanism (#3.5)

The self-update module (`pocket_disasm/updates.py`) checks GitHub releases for newer package versions (`UpdateInfo`), handles in-place package reinstallation, preserves existing user configuration, and coordinates seamless restarts of the TUI or background daemon.

For details, see [Self-Update Mechanism](#3.5).

Sources: `pocket_disasm/updates.py:1-120`

---

