<!-- source: DeepWiki mcp.deepwiki.com · repo google/artemis · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [artemis/agents/operator/operator.json](artemis/agents/operator/operator.json)
- [artemis/agents/operator/operator.py](artemis/agents/operator/operator.py)
- [artemis/agents/operator/prompts.py](artemis/agents/operator/prompts.py)
- [artemis/config/agent.py](artemis/config/agent.py)
- [artemis/context.py](artemis/context.py)
- [artemis/controllers/platform_specific_commands_controller.py](artemis/controllers/platform_specific_commands_controller.py)
- [artemis/sdk/builders/agent_config_builder.py](artemis/sdk/builders/agent_config_builder.py)
- [artemis/sdk/builders/task_request_builder.py](artemis/sdk/builders/task_request_builder.py)
- [artemis/sdk/types/agent.py](artemis/sdk/types/agent.py)
- [artemis/sdk/types/task.py](artemis/sdk/types/task.py)
- [docs/assets/artemis-banner-cn.png](docs/assets/artemis-banner-cn.png)
- [docs/assets/artemis-banner-en.png](docs/assets/artemis-banner-en.png)
- [docs/assets/artemis-banner-raw.jpg](docs/assets/artemis-banner-raw.jpg)
- [docs/assets/artemis-banner.png](docs/assets/artemis-banner.png)
- [docs/assets/generate_banner.py](docs/assets/generate_banner.py)
- [tests/unit/agents/test_operator.py](tests/unit/agents/test_operator.py)
- [tests/unit/agents/test_operator_transcript.py](tests/unit/agents/test_operator_transcript.py)
- [tests/unit/test_unified_controller_video.py](tests/unit/test_unified_controller_video.py)
- [tests/unit/utils/test_task_tree.py](tests/unit/utils/test_task_tree.py)

</details>



This page provides technical definitions for domain-specific terms, architectural components, and code entities used throughout the Artemis codebase. It serves as a reference for onboarding engineers to understand the implementation and data flow of the autonomous mobile automation framework.

## Core Concepts & Terms

### Execution Profiles
Artemis operates using two primary execution strategies to balance speed and reasoning depth.

*   **Flash Mode**: A reactive, high-speed loop designed for rapid regression and simple task completion. It uses the `ReactiveRunner` and prioritizes low latency (3–5s per step) by decoupling heavy reasoning [README.md:39-39]().
*   **Pro Mode**: A long-horizon, multi-agent strategy powered by `GraphRunner` and LangGraph. It involves complex planning, validation, and self-healing cycles for tasks requiring deep reasoning or exploratory testing [README.md:40-41]().

### ArtemisContext
The central dependency-injection and state management object. It flows through the entire pipeline, carrying device metadata, LLM configurations, and execution setups [artemis/context.py:179-183]().
*   **DeviceContext**: A sub-object within `ArtemisContext` containing hardware-specific details like resolution, platform, and serial numbers [artemis/context.py:75-76]().

### Data Engine
 The persistence and telemetry layer. It manages a SQLite database (`data_engine.db`) to store sessions, steps, and traces [artemis/data_engine/engine.py:52-55]().
*   **Trace**: A granular record of an internal event, such as an LLM call, a tool execution, or a retry attempt [artemis/data_engine/models.py:35-37]().
*   **Step**: A logical unit of work in a session, typically corresponding to one UI interaction or one reasoning cycle [artemis/data_engine/models.py:34-36]().

### MCP (Model Context Protocol)
Artemis uses MCP in two distinct ways:
1.  **External MCP Server**: Located in `mcp_server/`, this allows AI IDEs (like Claude Code or Antigravity) to call Artemis tools like `mobile_run_task` [README.md:108-114]().
2.  **Internal Action Server**: Located in `artemis/mcp/`, this provides a standardized tool interface for agents to interact with the `UnifiedMobileController` [artemis/mcp/adb_server.py:87-90]().

---

## Architectural Data Flow

The following diagram illustrates how natural language tasks are transformed into code executions across the major subsystems.

### System Entity Mapping: Natural Language to Code
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["'Open Spotify and play Jazz'"]
        Goal["User Goal (Natural Language)"]
    end

    subgraph "Code Entity Space (Artemis Core)"
        Runner["Pipeline.run()"]
        Ctx["ArtemisContext"]
        Graph["LangGraph (Pro Mode)"]
        Flash["ReactiveRunner (Flash Mode)"]
    end

    subgraph "Device Interaction Space"
        Controller["UnifiedMobileController"]
        Driver["AndroidAdbDriver"]
        ADB["adb_server.py (MCP Server)"]
    end

    Task -->|artemis run| Runner
    Runner -->|Initialize| Ctx
    Runner -->|Profile: Pro| Graph
    Runner -->|Profile: Flash| Flash
    Graph -->|Tool Call| ADB
    Flash -->|Tool Call| ADB
    ADB -->|Execute| Controller
    Controller -->|Raw ADB| Driver
```
**Sources**: [README.md:39-41](), [artemis/mcp/adb_server.py:87-90](), [artemis/controllers/unified_controller.py:167-170]().

---

## Component Glossary

| Term | Implementation Class / File | Description |
| :--- | :--- | :--- |
| **Actuator** | `Actuator` [artemis/mcp/action_server.py]() | Base class for executing physical actions on a device. |
| **AdbActuator** | `AdbActuator` [artemis/mcp/actuators/adb.py]() | Concrete implementation for Android devices using ADB. |
| **AgentConfig** | `AgentConfig` [artemis/sdk/types/agent.py:96-106]() | Configuration object for an Artemis agent, including profiles, device targeting, and server settings. |
| **AgentConfigBuilder** | `AgentConfigBuilder` [artemis/sdk/builders/agent_config_builder.py:43-43]() | Provides a fluent interface for constructing `AgentConfig` objects. |
| **AgentProfile** | `AgentProfile` [artemis/sdk/types/task.py:100-100]() | Defines a specific agent configuration, including its LLM and tool settings. |
| **DataEngine** | `DataEngine` [artemis/data_engine/engine.py:52-55]() | Manages SQLite storage and real-time IPC event streaming. |
| **DeviceExecutionLock** | `DeviceExecutionLock` [artemis/runtime/device_lock.py:25-26]() | A filesystem-based mutex to prevent concurrent tasks on the same physical device. |
| **DevicePool** | `DevicePool` [artemis/runtime/device_pool.py:62-65]() | Discovers connected devices via `adb devices -l` and tracks their busy/idle status. |
| **ExecutionSetup** | `ExecutionSetup` [artemis/context.py:98-98]() | Configuration for a specific task execution, including tracing, video recording, and checker settings. |
| **IPC Socket** | `_connect_ipc_locked` [artemis/data_engine/engine.py:116-118]() | A TCP bridge (`127.0.0.1:PORT`) used to stream live logs and UI frames to the Admin Console. |
| **ModelRouter** | `ModelRouter` [artemis/llm/router.py:49-51]() | Routes LLM requests to specific providers (Google, OpenAI, Anthropic) based on role. |
| **OperatorNode** | `OperatorNode` [artemis/agents/operator/operator.py:106-106]() | The core agent node responsible for screen perception, action selection, and prompt building in Pro mode. |
| **Safety Net** | `SafetyNetNode` [artemis/agents/operator/operator.py]() | A validation layer that checks for system dialogs or unexpected popups before actions. |
| **UIAutomatorClient** | `UIAutomatorClient` [artemis/clients/ui_automator_client.py:39-40]() | Wrapper for `uiautomator2` to dump XML hierarchies and capture screenshots. |
| **UnifiedController** | `UnifiedMobileController` [artemis/controllers/unified_controller.py:167-170]() | High-level API for screen interactions, abstracting away raw ADB commands. |
| **VideoAnalyzerConfig** | `VideoAnalyzerConfig` [artemis/config/agent.py:36-36]() | Configuration settings for video recording and analysis features. |

---

## Data Engine Persistence Model

The `DataEngine` ensures that every agent decision is traceable. It uses `StorageManager` to interact with the database.

### Data Engine Schema & Relationships
```mermaid
erDiagram
    SESSION ||--o{ STEP : contains
    STEP ||--o{ TRACE : records
    SESSION {
        uuid session_id
        string initial_goal
        timestamp start_time
    }
    STEP {
        uuid step_id
        uuid session_id
        string state_summary
        int step_number
    }
    TRACE {
        uuid trace_id
        uuid step_id
        string type
        json payload
        string status
    }
    IMAGE_RECORD ||--o{ TRACE : referenced_by
    IMAGE_RECORD {
        string image_name
        json ocr_result
        json ui_tree
    }
```
**Sources**: [artemis/data_engine/models.py:29-37](), [artemis/data_engine/engine.py:67-72](), [artemis/data_engine/storage.py:168-175]().

---

## Telemetry & IPC
*   **IPC Port**: Artemis reads the active IPC port from a temporary file (typically `.artemis_ipc_port`) to establish a connection between the background worker and the FastAPI server [artemis/data_engine/engine.py:94-100]().
*   **RobustChatModelWrapper**: A wrapper around LangChain's `BaseChatModel` that implements exponential backoff and `PAUSE_FILE` awareness [artemis/services/llm.py:37-46]().
*   **PAUSE_FILE**: A sentinel file used to signal the LLM service to halt execution, allowing for human-in-the-loop intervention or resource management [artemis/services/llm.py:38-40]().

**Sources**: [artemis/data_engine/engine.py:94-114](), [artemis/services/llm.py:109-132](), [artemis/config/paths.py:28-30]().