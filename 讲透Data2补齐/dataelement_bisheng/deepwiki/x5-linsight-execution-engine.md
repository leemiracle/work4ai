<!-- source: DeepWiki mcp.deepwiki.com · repo dataelement/bisheng · extra page Linsight Execution Engine · fetched 2026-11-22 -->

# Linsight Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/PRD/2.6 灵思 deepagents 迁移 PRD/灵思任务模式后端执行与前端渲染映射技术报告.md](docs/PRD/2.6 灵思 deepagents 迁移 PRD/灵思任务模式后端执行与前端渲染映射技术报告.md)
- [docs/PRD/2.6 灵思 deepagents 迁移 PRD/灵思任务模式执行流渲染优化方案.md](docs/PRD/2.6 灵思 deepagents 迁移 PRD/灵思任务模式执行流渲染优化方案.md)
- [features/v3.0.0-beta1/053-openapi-auth-and-identity/openapi-v2-key-auth-api.md](features/v3.0.0-beta1/053-openapi-auth-and-identity/openapi-v2-key-auth-api.md)
- [features/v3.0.0-beta1/073-openapi-task-mode/task-mode-api.md](features/v3.0.0-beta1/073-openapi-task-mode/task-mode-api.md)
- [src/backend/bisheng/linsight/api/endpoints/linsight.py](src/backend/bisheng/linsight/api/endpoints/linsight.py)
- [src/backend/bisheng/linsight/domain/services/agent_factory.py](src/backend/bisheng/linsight/domain/services/agent_factory.py)
- [src/backend/bisheng/linsight/domain/services/binary_content_guard.py](src/backend/bisheng/linsight/domain/services/binary_content_guard.py)
- [src/backend/bisheng/linsight/domain/services/state_message_manager.py](src/backend/bisheng/linsight/domain/services/state_message_manager.py)
- [src/backend/bisheng/linsight/domain/services/stream_event_mapper.py](src/backend/bisheng/linsight/domain/services/stream_event_mapper.py)
- [src/backend/bisheng/linsight/domain/services/unattended_run.py](src/backend/bisheng/linsight/domain/services/unattended_run.py)
- [src/backend/bisheng/linsight/domain/services/workbench_impl.py](src/backend/bisheng/linsight/domain/services/workbench_impl.py)
- [src/backend/bisheng/linsight/domain/task_exec.py](src/backend/bisheng/linsight/domain/task_exec.py)
- [src/backend/bisheng/linsight/domain/utils.py](src/backend/bisheng/linsight/domain/utils.py)
- [src/backend/bisheng/linsight/worker.py](src/backend/bisheng/linsight/worker.py)
- [src/backend/bisheng/workstation/api/endpoints/config.py](src/backend/bisheng/workstation/api/endpoints/config.py)
- [src/backend/bisheng/workstation/domain/services/chat_service.py](src/backend/bisheng/workstation/domain/services/chat_service.py)
- [src/backend/bisheng/workstation/domain/services/workstation_service.py](src/backend/bisheng/workstation/domain/services/workstation_service.py)
- [src/backend/bisheng_langchain/gpts/tools/web_search/tool.py](src/backend/bisheng_langchain/gpts/tools/web_search/tool.py)
- [src/backend/test/linsight/_e2e_abc_runner.py](src/backend/test/linsight/_e2e_abc_runner.py)
- [src/backend/test/linsight/fixtures/ws_events/step_types.json](src/backend/test/linsight/fixtures/ws_events/step_types.json)
- [src/backend/test/linsight/test_agent_factory_unattended.py](src/backend/test/linsight/test_agent_factory_unattended.py)
- [src/backend/test/linsight/test_announce_stranded_failure.py](src/backend/test/linsight/test_announce_stranded_failure.py)
- [src/backend/test/linsight/test_ask_user_coercion.py](src/backend/test/linsight/test_ask_user_coercion.py)
- [src/backend/test/linsight/test_binary_content_guard.py](src/backend/test/linsight/test_binary_content_guard.py)
- [src/backend/test/linsight/test_call_id_uniqueness.py](src/backend/test/linsight/test_call_id_uniqueness.py)
- [src/backend/test/linsight/test_code_interpreter_root_relocation.py](src/backend/test/linsight/test_code_interpreter_root_relocation.py)
- [src/backend/test/linsight/test_e2e_abc.py](src/backend/test/linsight/test_e2e_abc.py)
- [src/backend/test/linsight/test_final_result_selection.py](src/backend/test/linsight/test_final_result_selection.py)
- [src/backend/test/linsight/test_init_config_tools.py](src/backend/test/linsight/test_init_config_tools.py)
- [src/backend/test/linsight/test_linsight_citation_scope_hooks.py](src/backend/test/linsight/test_linsight_citation_scope_hooks.py)
- [src/backend/test/linsight/test_model_vision_flag.py](src/backend/test/linsight/test_model_vision_flag.py)
- [src/backend/test/linsight/test_phantom_deliverable_detection.py](src/backend/test/linsight/test_phantom_deliverable_detection.py)
- [src/backend/test/linsight/test_step_persistence.py](src/backend/test/linsight/test_step_persistence.py)
- [src/backend/test/linsight/test_stream_event_mapper.py](src/backend/test/linsight/test_stream_event_mapper.py)
- [src/backend/test/linsight/test_subagent_reintroduction.py](src/backend/test/linsight/test_subagent_reintroduction.py)
- [src/backend/test/linsight/test_task_exec_llm_resolution.py](src/backend/test/linsight/test_task_exec_llm_resolution.py)
- [src/backend/test/linsight/test_terminate_persists_task_turn.py](src/backend/test/linsight/test_terminate_persists_task_turn.py)
- [src/backend/test/linsight/test_unified_history_summary.py](src/backend/test/linsight/test_unified_history_summary.py)
- [src/backend/test/linsight/test_workbench_attachments.py](src/backend/test/linsight/test_workbench_attachments.py)
- [src/backend/test/linsight/test_worker_stranded_session.py](src/backend/test/linsight/test_worker_stranded_session.py)
- [src/backend/test/linsight/test_workspace_backend_binary.py](src/backend/test/linsight/test_workspace_backend_binary.py)
- [src/backend/test/linsight/test_workspace_dual_track.py](src/backend/test/linsight/test_workspace_dual_track.py)
- [src/backend/test/linsight/test_workspace_original_sync.py](src/backend/test/linsight/test_workspace_original_sync.py)
- [src/backend/test/tool/__init__.py](src/backend/test/tool/__init__.py)
- [src/backend/test/tool/test_web_search_timeout.py](src/backend/test/tool/test_web_search_timeout.py)
- [src/backend/test/tool/test_web_search_tool_config.py](src/backend/test/tool/test_web_search_tool_config.py)
- [src/backend/test/workstation/test_default_daily_config.py](src/backend/test/workstation/test_default_daily_config.py)
- [src/frontend/client/src/types/chat/config.ts](src/frontend/client/src/types/chat/config.ts)

</details>



The Linsight Execution Engine is responsible for orchestrating and managing the execution of tasks within the Linsight AI Workbench. It leverages the `deepagents` framework to create and run AI agents, handling aspects like task execution, agent middleware for resilience and tool interaction, recursion limits, state management, and worker processes.

## Task Execution (`task_exec`)

The core of the Linsight Execution Engine is the `task_exec` module, specifically the `LinsightWorkflowTask` class [src/backend/bisheng/linsight/domain/task_exec.py:26-26](). This class encapsulates the logic for running an AI agent, managing its state, and streaming events back to the client.

The execution flow involves:
1.  **Agent Creation**: An agent is created using `create_linsight_agent` [src/backend/bisheng/linsight/domain/task_exec.py:35]() from `agent_factory.py`. This factory configures the agent with the appropriate LLM, tools, and middleware.
2.  **Task Initialization**: A `LinsightExecuteTask` [src/backend/bisheng/linsight/domain/task_exec.py:27-29]() record is created or retrieved, representing the current task.
3.  **State Management**: The `LinsightStateMessageManager` [src/backend/bisheng/linsight/domain/task_exec.py:39-42]() is used to persist and retrieve the agent's execution history and state.
4.  **Event Streaming**: The agent's execution generates a stream of events (e.g., `ExecStep`, `GenerateSubTask`, `NeedUserInput`, `TaskEnd`) which are mapped by `StreamEventMapper` [src/backend/bisheng/linsight/domain/task_exec.py:43-44]() and sent to the client.
5.  **Recursion Limits**: The system enforces recursion limits to prevent infinite loops or excessive computation [src/backend/bisheng/linsight/domain/task_exec.py:137-144]().
6.  **Error Handling**: Specific error types like `GraphRecursionError` and `LinsightToolLoopError` are caught and handled, often resulting in partial results or friendly failure messages [src/backend/bisheng/linsight/domain/task_exec.py:97-133]().

### Recursion Limits

To prevent runaway agent execution, Linsight imposes a recursion limit. This limit is not a direct call depth but rather a "super-step" count, where each model turn and subsequent middleware processing counts towards the limit. The `_STEPS_PER_MODEL_TURN` constant [src/backend/bisheng/linsight/domain/task_exec.py:137]() defines how many super-steps are consumed per model turn. A `_RECURSION_LIMIT_MARGIN` [src/backend/bisheng/linsight/domain/task_exec.py:143]() is added for initial setup and closing turns. When this limit is reached, the task is terminated, and a partial result is returned with an appropriate preamble [src/backend/bisheng/linsight/domain/task_exec.py:105]().

Sources:
* [src/backend/bisheng/linsight/domain/task_exec.py:1-2511]()

## Agent Middleware

The `agent_factory.py` module is responsible for assembling the `deepagents` `CompiledStateGraph` [src/backend/bisheng/linsight/domain/services/agent_factory.py:6]() and injecting various middleware components that enhance the agent's capabilities and resilience.

### Resilience Middleware

The `build_resilience_middleware` function [src/backend/bisheng/linsight/domain/services/agent_factory.py:47]() adds middleware to make the agent more robust. This includes handling cases where the LLM might produce invalid tool calls or get stuck in loops. The `_MAX_STATE_ONLY_REFUNDS` constant [src/backend/bisheng/linsight/domain/task_exec.py:36]() is related to this, indicating a limit on state-only refunds for resilience.

### Tool Loop Breaker Middleware

The `build_tool_loop_breaker_middleware` function [src/backend/bisheng/linsight/domain/services/agent_factory.py:48]() is crucial for preventing agents from getting stuck in repetitive tool calls. If an agent repeatedly calls the same tool with identical arguments without making progress, this middleware intervenes and terminates the execution. This scenario is explicitly handled in `task_exec.py` with the `_PARTIAL_RESULT_PREAMBLE_REPEAT_LOOP` message [src/backend/bisheng/linsight/domain/task_exec.py:108]().

### Binary Content Guard

The `build_binary_guards` function [src/backend/bisheng/linsight/domain/services/agent_factory.py:43]() implements a security measure to prevent the agent from executing arbitrary code or interacting with potentially harmful binary content. This is particularly relevant for tools like the `CODE_INTERPRETER_TOOL` [src/backend/bisheng/linsight/domain/services/agent_factory.py:41](). The guard ensures that only safe operations are performed.

### Invalid Tool Call Repair Middleware

The `build_invalid_tool_call_repair_middleware` function [src/backend/bisheng/linsight/domain/services/agent_factory.py:45]() attempts to repair malformed tool calls generated by the LLM. This improves the agent's ability to recover from minor errors in its output and continue execution.

### Subagent Tool Blacklist

For subagents (e.g., researchers), a blacklist (`_SUBAGENT_TOOL_DENY`) [src/backend/bisheng/linsight/domain/services/agent_factory.py:64]() is enforced to restrict their access to certain tools. This prevents subagents from performing actions like asking the user for input (`ask_user`) or making write-side-effect operations (`add_text_to_file`, `export_docx`) that should be reserved for the main agent. This ensures that subagents focus on their delegated tasks without unintended side effects or interruptions.

Sources:
* [src/backend/bisheng/linsight/domain/services/agent_factory.py:1-1343]()
* [src/backend/bisheng/linsight/domain/task_exec.py:1-2511]()

## State Message Manager

The `LinsightStateMessageManager` [src/backend/bisheng/linsight/domain/services/state_message_manager.py:39-42]() is responsible for managing the state and message history of a Linsight task. It acts as a bridge between the streaming events from the agent and the persistent storage (Redis and MySQL).

### Key Responsibilities:
*   **Event Buffering and Coalescing**: It buffers incoming `ExecStep` events, particularly for "thinking" steps, to coalesce multiple token deltas into a single history entry before persisting to the database. This prevents write amplification to the database [src/backend/test/linsight/test_step_persistence.py:145-164]().
*   **History Persistence**: It stores the execution history in Redis (for real-time updates) and MySQL (for long-term persistence).
*   **Call ID Management**: It uses `call_id` to uniquely identify and merge related events (e.g., tool call start and end frames) into a single, coherent history entry [src/backend/test/linsight/test_step_persistence.py:109-120]().
*   **`NeedUserInput` Handling**: It ensures that `NeedUserInput` events, which do not have a `call_id`, are appended to the history, allowing the system to correctly identify when user input is required [src/backend/test/linsight/test_step_persistence.py:133-143]().

### Diagram: State Message Flow

```mermaid
graph TD
    subgraph "Linsight Execution Engine"
        A[Agent.astream()] --> B{StreamEventMapper.normalize()}
        B -- "BaseEvent (ExecStep, NeedUserInput, etc.)" --> C[LinsightStateMessageManager.add_execution_task_step()]
    end

    subgraph "LinsightStateMessageManager"
        C -- "Buffer/Coalesce Events" --> D{Event Type?}
        D -- "Thinking Deltas (same call_id)" --> E[Update existing history entry in Redis]
        D -- "Tool Start/End (same call_id)" --> F[Merge into single history entry in Redis]
        D -- "NeedUserInput (no call_id)" --> G[Append new history entry in Redis]
        E -- "Throttled DB Write" --> H[LinsightExecuteTaskDao.update_by_id()]
        F -- "Immediate DB Write" --> H
        G -- "Immediate DB Write" --> H
    end

    subgraph "Persistence Layer"
        H[MySQL: LinsightExecuteTask.history]
        I[Redis: Real-time history updates]
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
```
*Diagram: State Message Flow*

Sources:
* [src/backend/bisheng/linsight/domain/services/state_message_manager.py]()
* [src/backend/test/linsight/test_step_persistence.py:1-671]()

## Workers and Stranded-Session Handling

Linsight tasks are executed by worker processes. The `linsight.worker` module [src/backend/bisheng/linsight/worker.py:1-579]() defines the worker's responsibilities, including picking up tasks from a Redis queue and managing their lifecycle.

### Worker Process
Linsight workers are multi-process, leveraging `multiprocessing.Process` [src/backend/bisheng/linsight/worker.py:8]() to handle concurrent task execution. Each worker maintains a heartbeat in Redis (`linsight:node:heartbeat:{node_id}`) [src/backend/bisheng/linsight/worker.py:114]() to signal its liveness.

### Task Queue
Tasks are placed in a Redis queue. A queue item can be a new task or a resume request for a parked task. The `encode_queue_item` [src/backend/bisheng/linsight/worker.py:45]() and `parse_queue_item` [src/backend/bisheng/linsight/worker.py:76]() functions handle the serialization and deserialization of these items. Resume requests are prioritized by being `lpush`'d to the head of the queue.

### Stranded Session Handling
A "stranded session" occurs when a worker process fails or loses its connection while executing a task, leaving the `LinsightSessionVersion` in an `IN_PROGRESS` state without an active worker. The system includes mechanisms to detect and handle these stranded sessions:
*   **Ownership Registration**: When a worker picks up a task, it registers its ownership in Redis (`linsight:task:owner:{session_version_id}`) with a TTL [src/backend/bisheng/linsight/worker.py:159]().
*   **Heartbeat Check**: The `NodeManager` [src/backend/bisheng/linsight/worker.py:108]() periodically checks the liveness of nodes via their heartbeats [src/backend/bisheng/linsight/worker.py:163]().
*   **Termination of Incomplete Tasks**: A sweep mechanism (e.g., `check_and_terminate_incomplete_tasks` in `task_exec.py`, though not fully shown in the provided snippet, it's referenced in `worker.py`) identifies `IN_PROGRESS` tasks whose owning worker is no longer alive. These tasks are then marked as `FAILED` or `TERMINATED`, and an announcement of the failure is made via `announce_stranded_session_failure` [src/backend/bisheng/linsight/domain/utils.py:28]().
*   **Terminal Session Statuses**: The `_TERMINAL_SESSION_STATUSES` set [src/backend/bisheng/linsight/worker.py:35]() defines states where a task is considered finished and should not be resumed.

### Diagram: Worker and Stranded Session Management

```mermaid
graph TD
    subgraph "Linsight Backend"
        A[API Endpoint: /workbench/submit-question] --> B{LinsightQueue.rpush()}
        C[API Endpoint: /workbench/user-input] --> D{LinsightQueue.lpush(resume=True)}
    end

    subgraph "Redis"
        B -- "Queue Item (new task)" --> Q[LINSIGHT_QUEUE]
        D -- "Queue Item (resume task)" --> Q
        Q -- "BLPOP" --> W[Linsight Worker Process]
        W -- "Heartbeat (SETEX)" --> H[linsight:node:heartbeat:{node_id}]
        W -- "Register Ownership (SETEX)" --> O[linsight:task:owner:{session_version_id}]
    end

    subgraph "Linsight Worker Process"
        W --> E[LinsightWorkflowTask.run()]
        E -- "Agent Execution" --> F[LinsightStateMessageManager]
        F -- "Update LinsightExecuteTask" --> G[MySQL DB]
        E -- "Interrupt (ask_user)" --> P[Park Task (update LinsightSessionVersion status to WAITING_FOR_USER_INPUT)]
        P -- "Release Concurrency Lock" --> L[Redis Concurrency Lock]
    end

    subgraph "Stranded Session Handling"
        S[Scheduler/Background Job] -- "Periodically check LinsightSessionVersion" --> G
        S -- "Check liveness of owner_node_id" --> H
        S -- "If owner_node_id not alive & status IN_PROGRESS" --> T[Mark LinsightSessionVersion as FAILED/TERMINATED]
        T -- "Announce Failure" --> U[announce_stranded_session_failure()]
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style Q fill:#ace,stroke:#333,stroke-width:2px
    style W fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style O fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style P fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
    style S fill:#ace,stroke:#333,stroke-width:2px
    style T fill:#ace,stroke:#333,stroke-width:2px
    style U fill:#ace,stroke:#333,stroke-width:2px
```
*Diagram: Worker and Stranded Session Management*

Sources:
* [src/backend/bisheng/linsight/worker.py:1-579]()
* [src/backend/bisheng/linsight/domain/utils.py:28]()
* [src/backend/bisheng/linsight/domain/task_exec.py:71-74]()
* [src/backend/bisheng/linsight/domain/task_exec.py:27-29]()
* [src/backend/bisheng/linsight/domain/models/linsight_session_version.py]()
* [src/backend/bisheng/linsight/domain/models/linsight_execute_task.py]()

---

