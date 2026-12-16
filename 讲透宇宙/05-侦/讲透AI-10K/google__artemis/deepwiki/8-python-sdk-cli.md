<!-- source: DeepWiki mcp.deepwiki.com · repo google/artemis · page 8 Python SDK & CLI · fetched 2026-11-19 -->

# Python SDK & CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artemis/clients/ui_automator_client.py](artemis/clients/ui_automator_client.py)
- [artemis/interfaces/cli/main.py](artemis/interfaces/cli/main.py)
- [artemis/sdk/agent.py](artemis/sdk/agent.py)
- [artemis/utils/logger.py](artemis/utils/logger.py)

</details>



Artemis provides two primary developer-facing interfaces for automating mobile tasks: a high-level **Python SDK** for programmatic integration and a **Command Line Interface (CLI)** for manual execution, debugging, and system management.

Both interfaces interact with the core `Pipeline` and `ArtemisContext` [artemis/context.py:63-68]() to orchestrate agents across physical or emulated Android devices.

### Interface Interaction Map
The following diagram illustrates how the SDK and CLI interact with the underlying execution engine and device management layers.

**Diagram: Developer Interface to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserGoal["'Open Spotify and play Jazz'"]
        CLI_Cmd["artemis run --profile pro"]
    end

    subgraph "Code Entity Space (Python SDK & CLI)"
        SDK_Agent["Agent Class [artemis/sdk/agent.py]"]
        CLI_Entry["CLI Commands [artemis/interfaces/cli/main.py]"]

        Builder["Builders.AgentConfig [artemis/sdk/builders/agent_config_builder.py]"]
    end

    subgraph "Core Execution & Device Space"
        ArtemisContext["ArtemisContext [artemis/context.py]"]
        FlashRunner["FlashRunner [artemis/agents/flash/runner.py]"]
        GraphRunner["get_graph() [artemis/graph/graph.py]"]
        DeviceExecutionLock["DeviceExecutionLock [artemis/runtime/device_execution_lock.py]"]
    end

    UserGoal --> SDK_Agent
    CLI_Cmd --> CLI_Entry
    CLI_Entry --> SDK_Agent
    SDK_Agent --> Builder
    SDK_Agent --> ArtemisContext
    ArtemisContext --> FlashRunner
    ArtemisContext --> GraphRunner
    SDK_Agent --> DeviceExecutionLock
```
**Sources:** [artemis/sdk/agent.py:132-182](), [artemis/interfaces/cli/main.py:41-69](), [artemis/sdk/builders/agent_config_builder.py:79-79](), [artemis/context.py:63-68](), [artemis/agents/flash/runner.py:40-40](), [artemis/graph/graph.py:30-30](), [artemis/runtime/device_execution_lock.py:58-58]()

---

## Python SDK (Agent & ArtemisClient)

The Python SDK is the recommended way to embed Artemis into existing Python applications, test suites, or automation scripts. It centers around the `Agent` class.

The `Agent` class [artemis/sdk/agent.py:132-132]() provides the core interface for configuring and running tasks. It manages the lifecycle of a single session, including initialization of ADB clients and LLM wrappers [artemis/sdk/agent.py:189-199](). The SDK utilizes a **Builder Pattern** (`Builders.AgentConfig`) [artemis/sdk/builders/agent_config_builder.py:79-79]() to simplify complex configurations, such as enabling specific agent nodes or setting device platforms.

For detailed documentation on initialization, structured outputs, and SDK examples, see [Python SDK (Agent & ArtemisClient)](#8.1).

**Sources:** [artemis/sdk/agent.py:132-199](), [artemis/sdk/builders/agent_config_builder.py:79-79]()

---

## CLI Commands Reference

The Artemis CLI, built with `typer`, provides a suite of commands for developers to interact with the framework from the terminal.

### Primary CLI Workflow
The CLI maps user flags directly to `AgentConfig` properties before invoking the execution pipeline.

**Diagram: CLI Command to Execution Flow**
```mermaid
graph LR
    subgraph "Terminal"
        Input["artemis run 'goal' --profile flash"]
    end

    subgraph "artemis/interfaces/cli/commands/"
        RunCmd["run_command() [artemis/interfaces/cli/commands/run.py]"]
        InitLLM["initialize_llm_config() [artemis/interfaces/cli/commands/run.py]"]
    end

    subgraph "artemis/sdk/"
        Agent["Agent.run_task() [artemis/sdk/agent.py]"]
        TaskReq["TaskRequest [artemis/sdk/types/task.py]"]
    end

    Input --> RunCmd
    RunCmd --> InitLLM
    InitLLM --> Agent
    RunCmd --> TaskReq
    TaskReq --> Agent
```
**Sources:** [artemis/interfaces/cli/commands/run.py:40-61](), [artemis/sdk/agent.py:132-132](), [artemis/sdk/types/task.py:92-94]()

Key commands include:
*   `artemis run`: Executes an autonomous task on a mobile device [artemis/interfaces/cli/main.py:56]().
*   `artemis ui`: Launches the unified Showcase UI & Admin Console in your browser [artemis/interfaces/cli/main.py:51]().
*   `artemis mcp`: Starts the Artemis Model Context Protocol (MCP) server [artemis/interfaces/cli/main.py:64]().
*   `artemis doctor`: Checks system prerequisites, device status, and configuration [artemis/interfaces/cli/main.py:60]().
*   `artemis init`: Provides an interactive quickstart wizard to configure API keys & device [artemis/interfaces/cli/main.py:58]().
*   `artemis batch`: Executes a batch sequence of automation tasks [artemis/interfaces/cli/main.py:63]().
*   `artemis server`: Manages the Cloud Run proxy and web dashboard server [artemis/interfaces/cli/main.py:65]().
*   `artemis helper`: Manages the Accessibility Helper APK on attached devices [artemis/interfaces/cli/main.py:68]().

For a full list of commands and arguments, see [CLI Commands Reference](#8.2).

**Sources:** [artemis/interfaces/cli/main.py:41-69]()

---

## Comparison of Interfaces

| Feature | Python SDK (`Agent`) | CLI (`artemis`) |
| :--- | :--- | :--- |
| **Primary Use Case** | Integration into code/scripts | Manual testing & debugging |
| **Device Selection** | Programmatic (`device_id`, `device_serial` in `Agent` constructor or `init` method) [artemis/sdk/agent.py:149-150]() | Flag-based (`--device-serial`) [artemis/interfaces/cli/commands/run.py:47-47]() |
| **Configuration** | `AgentConfig` object, `AgentConfigBuilder` [artemis/sdk/agent.py:161-182]() | Environment variables & CLI flags [artemis/interfaces/cli/commands/run.py:40-61]() |
| **Output Handling** | Pydantic `BaseModel` support for `Agent.run_task` output [artemis/sdk/agent.py:107-107]() | Terminal logs & JSON files |
| **Lifecycle** | Manual `init()` and `clean()` methods [artemis/sdk/agent.py:189-199]() | Automatic setup/teardown per command |

**Sources:** [artemis/sdk/agent.py:107-107](), [artemis/sdk/agent.py:149-150](), [artemis/sdk/agent.py:161-182](), [artemis/sdk/agent.py:189-199](), [artemis/interfaces/cli/commands/run.py:40-61](), [artemis/interfaces/cli/commands/run.py:47-47]()

---

