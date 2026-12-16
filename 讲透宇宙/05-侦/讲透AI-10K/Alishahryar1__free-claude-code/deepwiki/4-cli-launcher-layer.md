<!-- source: DeepWiki mcp.deepwiki.com · repo Alishahryar1/free-claude-code · page 4 CLI & Launcher Layer · fetched 2026-11-19 -->

# CLI & Launcher Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/free_claude_code/cli/commands.py](src/free_claude_code/cli/commands.py)
- [src/free_claude_code/cli/managed/claude.py](src/free_claude_code/cli/managed/claude.py)
- [src/free_claude_code/cli/managed/manager.py](src/free_claude_code/cli/managed/manager.py)
- [src/free_claude_code/cli/managed/session.py](src/free_claude_code/cli/managed/session.py)
- [src/free_claude_code/cli/process_registry.py](src/free_claude_code/cli/process_registry.py)
- [src/free_claude_code/cli/uvicorn_server.py](src/free_claude_code/cli/uvicorn_server.py)
- [src/free_claude_code/runtime/asgi.py](src/free_claude_code/runtime/asgi.py)
- [tests/cli/test_cli_ownership.py](tests/cli/test_cli_ownership.py)
- [tests/cli/test_entrypoints.py](tests/cli/test_entrypoints.py)
- [tests/cli/test_process_registry.py](tests/cli/test_process_registry.py)
- [tests/cli/test_progressive_launch.py](tests/cli/test_progressive_launch.py)
- [tests/cli/test_server_logging.py](tests/cli/test_server_logging.py)
- [tests/cli/test_server_shutdown.py](tests/cli/test_server_shutdown.py)

</details>



The CLI & Launcher Layer is responsible for spawning, controlling, and monitoring agent subprocesses. Instead of running a single monolithic agent, the proxy treats various agent CLIs (such as Claude Code, Aider, or Cline) as managed subprocesses. It injects environment variables to redirect their API calls back to the local proxy, captures their output streams, and manages their lifecycles.

This architecture allows the proxy to multiplex multiple independent conversations, each with its own workspace and session history, while providing a unified management interface via the Desktop app or Messaging bridge.

## High-Level Architecture

The system is divided into a managed session layer for high-level conversation logic, a launcher layer for agent-specific configuration, and a desktop layer for OS-level integration.

### System Flow Diagram
The following diagram illustrates how the entrypoint supervises server commands and agent process execution through `ServerSupervisor` and `ManagedClaudeSession`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Prompt"]
        UI["Messaging / Desktop UI"]
    end

    subgraph "Code Entity Space: src/free_claude_code/cli/commands.py"
        Serve["serve()"]
        Supervisor["ServerSupervisor"]
    end

    subgraph "Code Entity Space: src/free_claude_code/cli/managed/session.py"
        Session["ManagedClaudeSession"]
        Proc["asyncio.subprocess.Process"]
    end

    User --> UI
    UI --> Serve
    Serve --> Supervisor
    Supervisor -->|"manages lifecycle"| Session
    Session -->|"asyncio.create_subprocess_exec()"| Proc
    
    Proc -->|"stdout (JSON stream)"| Session
    Session -->|"yield event"| UI
```
Sources: [src/free_claude_code/cli/commands.py:71-80](), [src/free_claude_code/cli/managed/session.py:30-146]()

## Key Subsystems

### Managed Claude Sessions
The `ManagedClaudeSession` class encapsulates a single agent subprocess (typically the Claude CLI) [src/free_claude_code/cli/managed/session.py:30-31](). It handles environment variable injection—such as setting proxy URLs—and asynchronous stream parsing. The manager maintains a pool of these sessions, mapping temporary IDs to real session IDs extracted from the CLI output.

**Key Responsibilities:**
*   **Subprocess Lifecycle:** Spawning, resuming, and gracefully stopping agent instances via `asyncio.create_subprocess_exec()` [src/free_claude_code/cli/managed/session.py:134-143]().
*   **Event Streaming:** Parsing `stdout` line-by-line and yielding JSON events via an async generator [src/free_claude_code/cli/managed/session.py:96-175]().
*   **Session Management:** Handling temp-to-real ID registration and session forking [src/free_claude_code/cli/managed/claude.py:18-24]().

For details, see [Managed Claude Sessions](#4.1).

Sources: [src/free_claude_code/cli/managed/session.py:30-175](), [src/free_claude_code/cli/managed/claude.py:18-24]()

### Agent Launchers
The codebase provides a suite of launcher wrappers (`fcc-*`) registered as console scripts in `pyproject.toml` [tests/cli/test_entrypoints.py:33-54](). These wrappers prepare the environment for specific agents by resolving binary paths, injecting proxy authentication tokens, and configuring agent-specific settings.

**Launcher Mapping:**
| Script | Target Agent | Primary Protocol |
| :--- | :--- | :--- |
| `fcc-claude` | Claude Code CLI [tests/cli/test_entrypoints.py:43]() | Anthropic Messages |
| `fcc-codex` | OpenAI Codex [tests/cli/test_entrypoints.py:44]() | OpenAI Responses |
| `fcc-pi` | Pi Assistant [tests/cli/test_entrypoints.py:45]() | OpenAI Chat / Anthropic |
| `fcc-aider` | Aider [tests/cli/test_entrypoints.py:53]() | Anthropic Messages |

For details, see [Agent Launchers](#4.2).

Sources: [tests/cli/test_entrypoints.py:33-54]()

### Desktop Application
The `fcc-desktop` GUI entrypoint provides a graphical surface for the proxy, primarily through system tray integration [tests/cli/test_entrypoints.py:55-57](). It manages the server process in the background and provides quick access to the Admin UI and logs.

**Key Responsibilities:**
*   **System Tray:** Platform-native tray icons and menus.
*   **Asset Management:** Exporting icons and creating desktop application bundles.
*   **Process Supervision:** Ensuring the proxy server starts and stops alongside the desktop shell.

For details, see [Desktop Application](#4.3).

Sources: [tests/cli/test_entrypoints.py:55-57]()

## Process Registry & Hygiene

To prevent orphaned or zombie subprocesses when the server is interrupted or terminated abruptly, the codebase implements a centralized process registry in `src/free_claude_code/cli/process_registry.py` [src/free_claude_code/cli/process_registry.py:1-6](). Every spawned process PID is registered and cleaned up via an `atexit` handler or explicit teardown [src/free_claude_code/cli/process_registry.py:21-36]().

### Process Registry Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        Cleanup["Proxy Shutdown / Ctrl+C"]
    end

    subgraph "Code Entity Space: src/free_claude_code/cli/process_registry.py"
        Reg["register_pid(pid: int)"]
        Store["_pids: set[int]"]
        Kill["kill_all_best_effort()"]
        Tree["kill_pid_tree_best_effort(pid)"]
    end

    subgraph "Code Entity Space: OS Subprocesses"
        TaskKill["taskkill /T /F (Windows)"]
        SigTerm["os.kill(pid, SIGTERM) (POSIX)"]
    end

    Cleanup --> Kill
    Reg -->|"adds PID"| Store
    Kill -->|"reads set"| Store
    Kill --> Tree
    Tree -->|"Windows"| TaskKill
    Tree -->|"POSIX"| SigTerm
```
Sources: [src/free_claude_code/cli/process_registry.py:16-77]()

**Key Responsibilities:**
*   **PID Tracking:** Maintaining an in-memory set of active subprocess PIDs with thread-safe locking [src/free_claude_code/cli/process_registry.py:16-36]().
*   **Graceful Shutdown:** Using platform-specific termination primitives (`taskkill` on Windows, `SIGTERM` on POSIX) to clean up entire process trees [src/free_claude_code/cli/process_registry.py:45-68]().
*   **Version Reporting:** Providing the `fcc-server --version` entrypoint that reports version info without loading the heavy FastAPI/uvicorn command runtime [tests/cli/test_entrypoints.py:64-99]().

Sources: [src/free_claude_code/cli/process_registry.py:1-77](), [tests/cli/test_entrypoints.py:64-99]()

## Launcher Environment Configuration

When spawning a subprocess or wrapping an agent CLI, launchers configure environment variables to redirect agent traffic back to the local proxy instance:

| Environment Variable | Purpose |
| :--- | :--- |
| `ANTHROPIC_BASE_URL` | Redirects Anthropic SDK calls to `http://127.0.0.1:{PORT}/v1`. |
| `OPENAI_BASE_URL` | Redirects OpenAI SDK calls to `http://127.0.0.1:{PORT}/v1`. |
| `NO_PROXY` | Bypasses external proxies for loopback destinations. |
| `FCC_OPEN_BROWSER` | Controls whether the launcher automatically triggers browser navigation to the Admin UI. |

Sources: [tests/cli/test_entrypoints.py:17-30](), [src/free_claude_code/cli/managed/session.py:33-54]()

---

