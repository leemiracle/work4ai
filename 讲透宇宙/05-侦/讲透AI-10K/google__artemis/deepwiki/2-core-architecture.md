<!-- source: DeepWiki mcp.deepwiki.com · repo google/artemis · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artemis/agents/planner/planner.py](artemis/agents/planner/planner.py)
- [artemis/config/__init__.py](artemis/config/__init__.py)
- [artemis/context.py](artemis/context.py)
- [artemis/controllers/platform_specific_commands_controller.py](artemis/controllers/platform_specific_commands_controller.py)
- [artemis/graph/graph.py](artemis/graph/graph.py)
- [artemis/sdk/builders/agent_config_builder.py](artemis/sdk/builders/agent_config_builder.py)
- [artemis/sdk/builders/task_request_builder.py](artemis/sdk/builders/task_request_builder.py)
- [artemis/sdk/types/agent.py](artemis/sdk/types/agent.py)
- [artemis/sdk/types/task.py](artemis/sdk/types/task.py)
- [artemis/utils/task_tree.py](artemis/utils/task_tree.py)
- [config/artemis.jsonc](config/artemis.jsonc)
- [tests/unit/agents/test_outputter.py](tests/unit/agents/test_outputter.py)
- [tests/unit/test_config_package.py](tests/unit/test_config_package.py)

</details>



Artemis is built on a decoupled, multi-layered architecture designed to bridge the gap between high-level natural language objectives and low-level Android device interactions. The system centers around a unified execution context and a dual-profile strategy that allows for both rapid reactive execution and complex, long-horizon planning.

## System Overview

The following diagram illustrates the high-level flow from a task request to device execution, showing how the core components interact.

### High-Level Component Interaction
```mermaid
graph TD
    subgraph "Interface Layer"
        [SDK_Agent] --> [Pipeline_execute]
        [Admin_Console_API] --> [TaskQueueService]
        [TaskQueueService] --> [Pipeline_execute]
    end

    subgraph "Core Orchestration"
        [Pipeline_execute] --> [ArtemisContext_init]
        [ArtemisContext_init] --> [Runner_Selection]
        [Runner_Selection] -- "profile='flash'" --> [ReactiveRunner]
        [Runner_Selection] -- "profile='pro'" --> [GraphRunner]
    end

    subgraph "Execution & State"
        [ReactiveRunner] --> [UnifiedMobileController]
        [GraphRunner] --> [LangGraph_State]
        [LangGraph_State] --> [OperatorNode]
        [OperatorNode] --> [UnifiedMobileController]
        [UnifiedMobileController] --> [AndroidDeviceDriver]
    end

    subgraph "Persistence & Telemetry"
        [ArtemisContext_init] --> [DataEngine]
        [DataEngine] --> [StorageManager_SQLite]
        [DataEngine] --> [IPC_Socket_Stream]
    end

    [IPC_Socket_Stream] -.-> [Showcase_UI_SSE]
```
**Sources:** [artemis/engine/pipeline.py:31-95](), [artemis/context.py:147-220](), [apps/admin_console/routers/tasks.py:69-127]()

---

## ArtemisContext & Execution State

The `ArtemisContext` is the central dependency-injection object that persists throughout the lifecycle of a task. It manages the connection to the device, LLM configurations, and the `DataEngine`.

*   **Dependency Injection**: Holds references to the `AdbClient`, `UIAutomatorClient`, and the `UnifiedMobileController` [artemis/context.py:187-190]().
*   **Lifecycle Management**: Handles the setup and teardown of background tasks, such as video recording and async planners, using `__aenter__` and `__aexit__` patterns [artemis/context.py:300-365]().
*   **ExecutionSetup**: A sub-structure that defines specific behaviors for a run, such as whether the `Outputter` is enabled or if `SafetyNet` should be active [artemis/context.py:98-132]().

For details, see [ArtemisContext & Execution State](#2.2).

**Sources:** [artemis/context.py:179-365]()

---

## Dual-Profile Strategy

Artemis supports two distinct execution profiles via the `Pipeline` class [artemis/engine/pipeline.py:35-43](). These profiles are configured through `AgentConfig` and `AgentProfile` objects, which define the LLM configurations and specific behaviors for each mode [artemis/sdk/types/agent.py:96-145](), [artemis/sdk/types/task.py:51-64]().

| Profile | Runner Class | Logic Style | Use Case |
| :--- | :--- | :--- | :--- |
| **Flash** | `ReactiveRunner` | Single-loop reactive | Fast, simple tasks; low token cost. |
| **Pro** | `GraphRunner` | Multi-agent LangGraph | Complex, multi-step goals; self-healing. |

### Runner Selection Logic
The `Pipeline.create_runner` method determines which architecture to instantiate based on the `profile` string provided during the task request [artemis/engine/pipeline.py:35-43](). The `AgentConfigBuilder` is used to construct the `AgentConfig` which includes the `FlashProfileConfig` and `ProProfileConfig` [artemis/sdk/builders/agent_config_builder.py:104-106]().

For details, see [Execution Pipeline & Profiles](#2.1).

**Sources:** [artemis/engine/pipeline.py:31-95](), [artemis/agents/flash/flash_runner.md:1-41](), [artemis/sdk/types/agent.py:96-145](), [artemis/sdk/types/task.py:51-64](), [artemis/sdk/builders/agent_config_builder.py:104-106]()

---

## The Execution Pipeline

The execution pipeline follows a structured sequence:
1.  **Initialization**: `ArtemisContext` is established and the `DeviceExecutionLock` is acquired to ensure exclusive access to the hardware [artemis/runtime/device_lock.py:72-82]().
2.  **Runner Loop**: The selected runner (Flash or Pro) enters a loop of `Observe -> Reason -> Act`.
3.  **Perception**: The `UIAutomatorClient` captures XML hierarchies while the driver takes screenshots [artemis/mcp/adb_server.py:146-165]().
4.  **Synthesis**: Upon completion, the `Pipeline` may invoke the `Outputter` to generate a structured summary of the execution history [artemis/engine/pipeline.py:65-92]().

### Perception to Action Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        [Goal] --> [Reasoning_Thought]
        [Reasoning_Thought] --> [Tool_Call_Intent]
    end

    subgraph "Code Entity Space"
        [Tool_Call_Intent] --> [McpActionExecutor]
        [McpActionExecutor] --> [AdbActuator_tap]
        [AdbActuator_tap] --> [AndroidAdbDriver_shell]
        [AndroidAdbDriver_shell] --> [ADB_Binary]
    end

    [UIAutomatorClient_get_screen_data] -.-> [Reasoning_Thought]
```
**Sources:** [artemis/agents/operator/operator.py:117-139](), [artemis/mcp/adb_server.py:185-200](), [artemis/engine/pipeline.py:84-92]()

---

## DataEngine & Persistence

The `DataEngine` serves as the system's "black box recorder." It records every step, screenshot, and LLM interaction into a SQLite database managed by the `StorageManager` [artemis/data_engine/engine.py:52-67](). The `ArtemisContext` holds a reference to the `DataEngine` [artemis/context.py:196]().

*   **Trace Recording**: Every action is wrapped in a `TraceSpan` to allow for deep inspection and replay [artemis/data_engine/trace.py:29-37](). The `execution_check_node` in the Pro graph records steps into the `DataEngine` [artemis/graph/graph.py:125-174]().
*   **Real-time Streaming**: Uses an IPC socket to stream events (logs, screenshots, status updates) to the Admin Console for real-time visualization in the Web UI [artemis/data_engine/engine.py:85-92]().
*   **Fault Tolerance**: Implements a retry and backoff mechanism for the IPC connection to ensure telemetry isn't lost if the UI server restarts [artemis/data_engine/engine.py:116-145]().

For details, see [DataEngine & Telemetry](#2.3).

**Sources:** [artemis/data_engine/engine.py:52-145](), [tests/unit/data_engine/test_engine.py:23-52](), [artemis/context.py:196](), [artemis/data_engine/trace.py:29-37](), [artemis/graph/graph.py:125-174]()

---

## Memory, History & Plan Grammar

Artemis incorporates a sophisticated memory subsystem to manage the agent's understanding of past interactions and the current task plan. This includes a transcript ledger for detailed history, mechanisms for chunking and compressing this history, and tools for recall and replay. The `task_tree` utility formats actions for historical context [artemis/utils/task_tree.py:44-151](). The `plan_grammar` defines the structured format for `task_plan.md` files, which include `verify` and `assert` lines used by the `PlannerNode` and `Checker` [artemis/utils/plan_grammar.py:50-54](), [artemis/agents/planner/planner.py:60-82]().

For details, see [Memory, History & Plan Grammar](#2.4).

**Sources:** [artemis/utils/task_tree.py:44-151](), [artemis/utils/plan_grammar.py:50-54](), [artemis/agents/planner/planner.py:60-82]()

---

