<!-- source: DeepWiki mcp.deepwiki.com · repo google/artemis · page 5 MCP Integration Layer · fetched 2026-11-19 -->

# MCP Integration Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [apps/admin_console/server.py](apps/admin_console/server.py)
- [artemis/interfaces/cli/commands/init.py](artemis/interfaces/cli/commands/init.py)
- [artemis/interfaces/cli/commands/mcp.py](artemis/interfaces/cli/commands/mcp.py)
- [artemis/interfaces/cli/commands/ui.py](artemis/interfaces/cli/commands/ui.py)
- [mcp_server/README.md](mcp_server/README.md)
- [mcp_server/__init__.py](mcp_server/__init__.py)
- [mcp_server/base.py](mcp_server/base.py)
- [mcp_server/server.py](mcp_server/server.py)
- [mcp_server/utils/device_utils.py](mcp_server/utils/device_utils.py)
- [mcp_server/utils/env_utils.py](mcp_server/utils/env_utils.py)
- [tests/unit/test_cli.py](tests/unit/test_cli.py)

</details>



The **Model Context Protocol (MCP)** Integration Layer serves as the primary bridge between Artemis's autonomous capabilities and external interfaces (AI IDEs) as well as internal execution components (Agent-to-Device communication). Artemis implements two distinct MCP server architectures to handle these different operational contexts.

### Dual-Server Architecture

Artemis utilizes two separate MCP implementations:
1.  **External MCP Server (`mcp_server/`)**: A standalone server designed for AI coding assistants (e.g., Cursor, Claude Code, Antigravity). It exposes high-level task management and device observation tools [mcp_server/README.md:1-27]().
2.  **Internal Action MCP Server (`artemis/mcp/`)**: An in-process server used by the `FlashRunner` and `FailureAnalyzer` to execute atomic device interactions (tap, swipe, input) via a standardized protocol [artemis/mcp/adb_server.py:29-29]().

---

### External MCP Server (mcp_server/)

The external server enables AI IDEs to treat Artemis as a remote mobile automation environment. It supports both `stdio` and `sse` transports [mcp_server/server.py:98-100](). This server is typically started via the `artemis mcp` CLI command [artemis/interfaces/cli/commands/mcp.py:15-16]().

#### Key Components
*   **Task Management**: Tools like `mobile_run_task` and `mobile_manage_task` allow agents to launch autonomous runs in the background and monitor their status [artemis/interfaces/cli/commands/mcp.py:40-43]().
*   **Notification System**: A `CompositeNotifier` dispatches task completion alerts across multiple channels, including Desktop toasts, Webhooks, and IDE-specific APIs like Antigravity's `AgentApiNotifier` [mcp_server/README.md:34-45]().
*   **IDE Integration**: The `artemis mcp --install` command synchronizes global behavioral rules (`rules.md`) to IDE configuration directories, teaching agents the "Mobile Testing Mindset" [mcp_server/README.md:46-67](). The `_get_config_snippet` function generates client-specific MCP configurations for various IDEs [artemis/interfaces/cli/commands/mcp.py:63-158]().

For details, see [External MCP Server (mcp_server/)](#5.1).

**Sources:**
[artemis/interfaces/cli/commands/mcp.py:15-16](), [artemis/interfaces/cli/commands/mcp.py:40-43](), [artemis/interfaces/cli/commands/mcp.py:63-158](), [mcp_server/README.md:1-67](), [mcp_server/server.py:98-100]()

---

### Internal Action MCP Server (artemis/mcp/)

The internal server provides a strictly defined interface for agents to interact with hardware or emulated devices. It uses the `Actuator` base class to abstract specific implementations like `AdbActuator`. This server is primarily used by internal Artemis components like `FlashRunner` and `FailureAnalyzer`.

#### Execution Flow
*   **Build Logic**: `build_action_server()` dynamically registers only the tools supported by the provided actuator (e.g., `click`, `swipe`, `input_text`), ensuring the LLM only sees valid capabilities.
*   **Result Protocol**: Every action returns an `ActionResult` containing a machine-readable `ActionCode` (e.g., `SUCCESS`, `ERROR_UNRESPONSIVE`) and a human-readable message.

For details, see [Internal Action MCP Server (artemis/mcp/)](#5.2).

**Sources:**
[artemis/mcp/adb_server.py:29-29]()

---

### ADB MCP Server & Task Manager

Artemis includes a specialized `adb_server.py` (FastMCP bridge) that isolates device interactions to prevent standard input/output hijacking during MCP communication [artemis/mcp/adb_server.py:29-29](). This server is integrated into the `artemis mcp` command as `adb_mcp` [artemis/interfaces/cli/commands/mcp.py:29-29]().

#### Reliability & Isolation
*   **Stdin Protection**: To prevent sub-processes from stealing the MCP JSON-RPC stream, all ADB commands and detached processes are forced to use `subprocess.DEVNULL` for `stdin` [mcp_server/utils/env_utils.py:54-55]().
*   **Lifecycle Control**: The `mobile_manage_task` tool provides granular control over background execution, including `status` polling, `stop` signals, and `inject_instruction` for runtime agent guidance [artemis/interfaces/cli/commands/mcp.py:41-41]().

For details, see [ADB MCP Server & Task Manager](#5.3).

**Sources:**
[artemis/interfaces/cli/commands/mcp.py:29-29](), [artemis/interfaces/cli/commands/mcp.py:41-41](), [mcp_server/utils/env_utils.py:54-55]()

---

### System Entity Mapping

The following diagrams illustrate how high-level MCP concepts map to the internal code structure.

#### Diagram 1: External IDE to Artemis Core
This diagram bridges the "Natural Language Space" of an AI IDE to the Artemis "Code Entity Space".

```mermaid
graph TD
    subgraph "Natural Language Space (AI IDE)"
        IDE_Agent["AI Coding Assistant"]
        Task_Request["'Run login test on Pixel 8'"]
    end

    subgraph "Code Entity Space (mcp_server/)"
        FastMCP_Inst["mcp_server.base:mcp"]
        Tool_Run["mcp_server.tools.task_runner:mobile_run_task"]
        Task_Runner["mcp_server.background.task_runner:BackgroundTaskRunner"]
        Notifier["mcp_server.notifiers.composite:CompositeNotifier"]
    end

    IDE_Agent -- "JSON-RPC (stdio/sse)" --> FastMCP_Inst
    FastMCP_Inst -- "invokes" --> Tool_Run
    Tool_Run -- "spawns" --> Task_Runner
    Task_Runner -- "completion event" --> Notifier
```
**Sources:** [mcp_server/base.py:33-44](), [mcp_server/README.md:13-14](), [mcp_server/README.md:16-17](), [mcp_server/README.md:24-24]()

#### Diagram 2: Agent to Device Action Flow
This diagram maps the internal Agent reasoning to physical device actions via the Action Server.

```mermaid
graph LR
    subgraph "Natural Language Space (Agent Reasoning)"
        Agent_Logic["'I need to tap the Submit button'"]
    end

    subgraph "Code Entity Space (artemis/mcp/)"
        Executor["artemis.mcp.action_executor:McpActionExecutor"]
        Action_Server_Builder["artemis.mcp.action_server:build_action_server()"]
        Actuator_Base["artemis.mcp.actuators.base:Actuator"]
        Adb_Actuator["artemis.mcp.actuators.adb:AdbActuator"]
        Result_Obj["artemis.mcp.action_types:ActionResult"]
    end

    Agent_Logic -- "calls tool" --> Executor
    Executor -- "dispatches to" --> Action_Server_Builder
    Action_Server_Builder -- "uses" --> Actuator_Base
    Actuator_Base <|-- Adb_Actuator
    Adb_Actuator -- "returns" --> Result_Obj
    Result_Obj -- "observation" --> Agent_Logic
```
**Sources:** [artemis/mcp/adb_server.py:29-29]()

---

