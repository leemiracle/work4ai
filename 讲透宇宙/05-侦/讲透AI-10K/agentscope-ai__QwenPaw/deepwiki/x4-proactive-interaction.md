<!-- source: DeepWiki mcp.deepwiki.com · repo agentscope-ai/QwenPaw · extra page Proactive Interaction · fetched 2026-11-19 -->

# Proactive Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/src/constants/backendMappings.ts](console/src/constants/backendMappings.ts)
- [src/qwenpaw/agents/memory/__init__.py](src/qwenpaw/agents/memory/__init__.py)
- [src/qwenpaw/agents/memory/proactive/__init__.py](src/qwenpaw/agents/memory/proactive/__init__.py)
- [src/qwenpaw/agents/memory/proactive/proactive_prompts.py](src/qwenpaw/agents/memory/proactive/proactive_prompts.py)
- [src/qwenpaw/agents/memory/proactive/proactive_responder.py](src/qwenpaw/agents/memory/proactive/proactive_responder.py)
- [src/qwenpaw/agents/memory/proactive/proactive_trigger.py](src/qwenpaw/agents/memory/proactive/proactive_trigger.py)
- [src/qwenpaw/agents/memory/proactive/proactive_types.py](src/qwenpaw/agents/memory/proactive/proactive_types.py)
- [src/qwenpaw/agents/memory/proactive/proactive_utils.py](src/qwenpaw/agents/memory/proactive/proactive_utils.py)

</details>



## Purpose and Scope

The `/proactive` subsystem keeps proactive-mode state per session and provides a response-generation pipeline that builds context from session memory, extracts candidate tasks, and uses a dedicated `ProactiveAssistant` agent to investigate them [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:22-28]()[src/qwenpaw/agents/memory/proactive/proactive_responder.py:48-108](). This page describes the trigger setup and state, context assembly, candidate generation, assistant configuration, and guardrails visible in the codebase [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:31-66]()[src/qwenpaw/agents/memory/proactive/proactive_utils.py:20-82]()[src/qwenpaw/agents/memory/proactive/proactive_responder.py:48-174]().

Sources: [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:22-66]()[src/qwenpaw/agents/memory/proactive/proactive_utils.py:20-82]()[src/qwenpaw/agents/memory/proactive/proactive_responder.py:48-174]()

## 1. Trigger Polling and Session State

### Overview

`proactive_trigger.py` holds process-local dictionaries for proactive configuration, background tasks, and workspace references. `proactive_configs` and `proactive_tasks` are keyed by session ID; `proactive_workspaces` retains the supplied workspace reference for reuse [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:22-28](). `ProactiveConfig` records whether the feature is enabled, its idle threshold, the last user interaction, an optional running task ID, and when the mode was enabled [src/qwenpaw/agents/memory/proactive/proactive_types.py:9-18]().

`enable_proactive_for_session()` requires a workspace and raises `ValueError` if none is provided. It stores the workspace, creates an enabled `ProactiveConfig` with the requested `idle_minutes` and UTC timestamps, and schedules `_run_trigger_loop()` as an `asyncio` task if no task exists for the session or the prior task has completed [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:31-66]().

`disable_proactive_for_session()` cancels and awaits a running task, removes the task and config entries, and removes the stored workspace reference [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:69-95](). `_run_trigger_loop()` delegates to `proactive_trigger_loop(session_id)` and logs an exception if that call fails [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:98-106]().

| State or operation | Implementation |
|---|---|
| Per-session configuration | `proactive_configs: Dict[str, ProactiveConfig]` [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:22-24]() |
| Background loop task | `proactive_tasks: Dict[str, asyncio.Task]` [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:22-24]() |
| Workspace reuse | `proactive_workspaces` stores the supplied workspace reference [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:27-28]() |
| Enable | `enable_proactive_for_session()` stores state and schedules `_run_trigger_loop()` [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:31-66]() |
| Disable | `disable_proactive_for_session()` cancels the task and removes the session’s task, config, and workspace entries [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:69-95]() |

Sources: [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:22-106]()[src/qwenpaw/agents/memory/proactive/proactive_types.py:9-18]()

### Visible Trigger Conditions and Session Checks

`_should_trigger_proactive()` compares elapsed time since the last interaction with `config.idle_minutes`. If that threshold has passed, it also checks that the enabled-mode duration has reached the same threshold when `mode_enabled_time` is set [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:172-193](). `ensure_tz_aware()` treats a naive datetime as UTC and otherwise preserves its timezone information [src/qwenpaw/agents/memory/proactive/proactive_utils.py:34-38]().

`is_agent_busy()` checks `workspace.task_tracker.has_active_tasks()` when a task tracker is present. It returns `False` when there is no tracker or if checking raises an exception; exceptions are logged [src/qwenpaw/agents/memory/proactive/proactive_utils.py:20-32]().

`is_last_message_proactive()` reads chats from `workspace.chat_manager`, selects the most recently updated session, loads its state, and checks the serialized latest message for `[PROACTIVE]` [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:108-165](). It supports both an `AgentState` context and legacy memory state when extracting messages, and returns `False` if an exception occurs [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:108-169]().

Sources: [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:108-193]()[src/qwenpaw/agents/memory/proactive/proactive_utils.py:20-38]()

### Trigger State and Code Flow

**Diagram: Session mode setup and teardown**

```mermaid
flowchart TD
    Enable["enable_proactive_for_session(session_id, idle_minutes, workspace)"] --> StoreWorkspace["proactive_workspaces[session_id]"]
    Enable --> StoreConfig["proactive_configs[session_id] = ProactiveConfig"]
    StoreConfig --> Schedule{"Task missing or done?"}
    Schedule -->|"Yes"| CreateTask["asyncio.create_task(_run_trigger_loop(session_id))"]
    CreateTask --> TriggerWrapper["_run_trigger_loop(session_id)"]
    TriggerWrapper --> Loop["proactive_trigger_loop(session_id)"]
    Loop -.->|"Implementation not shown in excerpt"| Poll["Trigger polling behavior"]
    Disable["disable_proactive_for_session(session_id)"] --> Cancel["Cancel and await task"]
    Cancel --> Cleanup["Remove proactive_tasks, proactive_configs, proactive_workspaces"]
```

Sources: [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:22-106]()[src/qwenpaw/agents/memory/proactive/proactive_trigger.py:69-95]()[src/qwenpaw/agents/memory/proactive/proactive_types.py:9-18]()

## 2. Candidate Task Generation

### 2.1 Memory Context Assembly

`build_proactive_memory_context()` produces a combined context string. If the active model supports multimodal input, it attempts screen analysis through `_analyze_screen_activity()` and adds a `[SCREEN CONTEXT]` section when analysis returns content [src/qwenpaw/agents/memory/proactive/proactive_utils.py:41-63]().

The function then adds `[SESSION CONTEXT]`, reads chat-session metadata, filters recent sessions, collects their messages, and formats them. The formatting call is bounded by defaults of 100 messages and 50,000 characters [src/qwenpaw/agents/memory/proactive/proactive_utils.py:41-82]().

`_process_session_memory()` obtains a session state dictionary and first attempts to parse `agent.state` as an `AgentState`; if that does not yield messages, it falls back to `agent.memory` and `parse_legacy_memory_state()` [src/qwenpaw/agents/memory/proactive/proactive_utils.py:119-155](). It cleans messages, assigns timestamps, and sorts the processed messages newest-first [src/qwenpaw/agents/memory/proactive/proactive_utils.py:157-185](). `_clean_message_content()` excludes system-role messages and retains only text blocks from list-valued content [src/qwenpaw/agents/memory/proactive/proactive_utils.py:85-116]().

| Context input or transformation | Behavior |
|---|---|
| Optional screen context | Attempts analysis when the active model supports multimodal input; failures are logged and do not prevent session-context assembly [src/qwenpaw/agents/memory/proactive/proactive_utils.py:49-63]() |
| Session context | Reads metadata, filters sessions, collects messages, then formats the result [src/qwenpaw/agents/memory/proactive/proactive_utils.py:63-82]() |
| Session-state parsing | Tries `AgentState` context first and legacy memory parsing as fallback [src/qwenpaw/agents/memory/proactive/proactive_utils.py:126-155]() |
| Message cleaning | Drops system messages and non-text content blocks [src/qwenpaw/agents/memory/proactive/proactive_utils.py:85-116]() |
| Context size defaults | 100 messages and 50,000 characters [src/qwenpaw/agents/memory/proactive/proactive_utils.py:41-46]() |

Sources: [src/qwenpaw/agents/memory/proactive/proactive_utils.py:41-82]()[src/qwenpaw/agents/memory/proactive/proactive_utils.py:85-116]()[src/qwenpaw/agents/memory/proactive/proactive_utils.py:119-185]()

### 2.2 Candidate Extraction and Representation

`_extract_tasks_from_memory()` appends the assembled context to `PROACTIVE_TASK_EXTRACTION_PROMPT`, submits it to `agent.reply()`, and parses the response with `load_json_safely()` [src/qwenpaw/agents/memory/proactive/proactive_responder.py:177-206](). If the full response is not directly parseable, it searches for a JSON object and attempts to parse that substring [src/qwenpaw/agents/memory/proactive/proactive_responder.py:191-206](). Parsed `tasks` data is passed to `_create_tasks_from_data()` [src/qwenpaw/agents/memory/proactive/proactive_responder.py:197-210]().

The extraction prompt asks for one to three prioritized goals with concrete queries and reasons, based on the provided context [src/qwenpaw/agents/memory/proactive/proactive_prompts.py:4-42](). The `ProactiveTask` dataclass has `task`, `query`, `priority`, and `reason` fields [src/qwenpaw/agents/memory/proactive/proactive_types.py:20-28]().

`load_json_safely()` accepts strings, strips surrounding Markdown code fences when present, tries JSON parsing, and then attempts to extract a JSON object from the input [src/qwenpaw/agents/memory/proactive/proactive_utils.py:197-224]().

Sources: [src/qwenpaw/agents/memory/proactive/proactive_responder.py:177-210]()[src/qwenpaw/agents/memory/proactive/proactive_prompts.py:4-42]()[src/qwenpaw/agents/memory/proactive/proactive_types.py:20-28]()[src/qwenpaw/agents/memory/proactive/proactive_utils.py:197-224]()

### Context-to-Candidate Flow

**Diagram: Memory context and candidate extraction**

```mermaid
flowchart LR
    Workspace["Workspace"] --> BuildContext["build_proactive_memory_context"]
    BuildContext --> Screen["Optional _analyze_screen_activity"]
    BuildContext --> SessionMetadata["_read_chat_sessions_metadata"]
    SessionMetadata --> Filter["_filter_recent_sessions"]
    Filter --> Collect["_collect_messages"]
    Collect --> Clean["_clean_message_content"]
    Clean --> Format["_format_session_messages"]
    Screen --> Combined["combined_context"]
    Format --> Combined
    Combined --> Prompt["PROACTIVE_TASK_EXTRACTION_PROMPT"]
    Prompt --> Extract["_extract_tasks_from_memory"]
    Extract --> Parse["load_json_safely"]
    Parse --> Create["_create_tasks_from_data"]
    Create --> Tasks["ProactiveTask list"]
```

Sources: [src/qwenpaw/agents/memory/proactive/proactive_utils.py:41-82]()[src/qwenpaw/agents/memory/proactive/proactive_utils.py:85-116]()[src/qwenpaw/agents/memory/proactive/proactive_utils.py:197-224]()[src/qwenpaw/agents/memory/proactive/proactive_responder.py:177-210]()[src/qwenpaw/agents/memory/proactive/proactive_prompts.py:4-42]()

## 3. ProactiveAssistant Tool-Augmented Exploration

### 3.1 Agent Initialization

`_initialize_single_proactive_agent()` loads the agent configuration, creates a model and formatter, and builds a `Toolkit` from `FunctionTool` wrappers [src/qwenpaw/agents/memory/proactive/proactive_responder.py:111-143](). The configured tools are `web_search`, `web_fetch`, `read_file`, `execute_shell_command`, and `browser`; `desktop_screenshot` is added when the active model supports multimodal input [src/qwenpaw/agents/memory/proactive/proactive_responder.py:130-143]().

If a formatter exists, the function traverses wrapped model objects to find an inner model with a `formatter` attribute and assigns it [src/qwenpaw/agents/memory/proactive/proactive_responder.py:145-152](). The agent is named `ProactiveAssistant`, uses a `PermissionContext` with `PermissionMode.BYPASS`, sets `ReActConfig(max_iters=50)`, and disables runtime-state injection [src/qwenpaw/agents/memory/proactive/proactive_responder.py:115-120]()[src/qwenpaw/agents/memory/proactive/proactive_responder.py:154-174](). Its system prompt prioritizes `web_search` and `web_fetch`, and restricts `browser` to interactive or JavaScript-heavy tasks [src/qwenpaw/agents/memory/proactive/proactive_responder.py:157-170]().

### 3.2 Query and Result Flow

`generate_proactive_response()` sets the current agent ID and workspace directory, records a UTC baseline timestamp, initializes the proactive agent, and builds memory context [src/qwenpaw/agents/memory/proactive/proactive_responder.py:48-68](). It checks `_was_interrupted()` before extracting tasks, during task processing, and after task processing [src/qwenpaw/agents/memory/proactive/proactive_responder.py:69-97]().

The function processes at most the first three candidate tasks, passes each task’s `query` to `_execute_query()`, and stops early when a result is successful and has data [src/qwenpaw/agents/memory/proactive/proactive_responder.py:76-91](). If results exist, it passes the last result to `_generate_final_message()` and returns the message when one is produced [src/qwenpaw/agents/memory/proactive/proactive_responder.py:99-108]().

Sources: [src/qwenpaw/agents/memory/proactive/proactive_responder.py:48-108]()[src/qwenpaw/agents/memory/proactive/proactive_responder.py:111-174]()

### ProactiveAssistant: Code Entities and Responsibilities

**Diagram: Agent construction and query responsibilities**

```mermaid
flowchart LR
    Init["_initialize_single_proactive_agent"] --> Config["load_agent_config"]
    Init --> Model["create_model_and_formatter_async"]
    Init --> Toolkit["Toolkit"]
    Toolkit --> Search["FunctionTool(web_search)"]
    Toolkit --> Fetch["FunctionTool(web_fetch)"]
    Toolkit --> Read["FunctionTool(read_file)"]
    Toolkit --> Shell["FunctionTool(execute_shell_command)"]
    Toolkit --> Browser["FunctionTool(browser)"]
    Toolkit --> Screenshot["Optional FunctionTool(desktop_screenshot)"]
    Init --> Assistant["Agent(name=ProactiveAssistant)"]
    Model --> Assistant
    Toolkit --> Assistant
    Assistant --> Reply["agent.reply"]
    Reply --> Extract["_extract_tasks_from_memory"]
    Extract --> Execute["_execute_query(task.query)"]
    Execute --> Result["ProactiveQueryResult"]
```

Sources: [src/qwenpaw/agents/memory/proactive/proactive_responder.py:111-174]()[src/qwenpaw/agents/memory/proactive/proactive_responder.py:177-206]()[src/qwenpaw/agents/memory/proactive/proactive_types.py:30-37]()

## 4. Guardrails and Interruption Checks

The visible guardrails operate at several points:

- **Busy-state check:** `is_agent_busy()` consults `workspace.task_tracker.has_active_tasks()` when available and falls back to `False` if no tracker exists or an exception occurs [src/qwenpaw/agents/memory/proactive/proactive_utils.py:20-32]().
- **Idle and enabled duration:** `_should_trigger_proactive()` requires the last-interaction idle threshold and, when set, the mode-enabled duration threshold [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:172-193]().
- **Prior proactive-message check:** `is_last_message_proactive()` detects the `[PROACTIVE]` marker in the latest message and handles both current and legacy session-state formats [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:108-169]().
- **Generation interruption checks:** `generate_proactive_response()` calls `_was_interrupted()` after context construction, within the candidate loop, and after processing candidates, returning `None` when interrupted [src/qwenpaw/agents/memory/proactive/proactive_responder.py:69-97]().
- **Candidate bounds:** The response generator considers at most three tasks and stops after a successful result with data [src/qwenpaw/agents/memory/proactive/proactive_responder.py:76-91]().
- **Structured extraction:** The task prompt requires JSON, and extraction returns an empty list when no valid task structure is parsed [src/qwenpaw/agents/memory/proactive/proactive_prompts.py:22-42]()[src/qwenpaw/agents/memory/proactive/proactive_responder.py:191-206]().

Sources: [src/qwenpaw/agents/memory/proactive/proactive_utils.py:20-38]()[src/qwenpaw/agents/memory/proactive/proactive_trigger.py:108-193]()[src/qwenpaw/agents/memory/proactive/proactive_responder.py:69-97]()[src/qwenpaw/agents/memory/proactive/proactive_prompts.py:22-42]()

## 5. User-Facing Message Contract

`PROACTIVE_USER_FACING_MESSAGE_PROMPT` asks for a helpful, concise, actionable message based on gathered information, directs the response to use the requested language, and requires the output to begin with `[PROACTIVE] ` [src/qwenpaw/agents/memory/proactive/proactive_prompts.py:45-73](). `generate_proactive_response()` calls `_generate_final_message()` with the last query result and active agent ID, then returns the resulting `Msg` when content is present [src/qwenpaw/agents/memory/proactive/proactive_responder.py:99-108]().

Sources: [src/qwenpaw/agents/memory/proactive/proactive_prompts.py:45-73]()[src/qwenpaw/agents/memory/proactive/proactive_responder.py:99-108]()

## 6. End-to-End Data Flow

**Diagram: Proactive lifecycle and response generation**

```mermaid
flowchart TD
    Enable["enable_proactive_for_session"] --> TriggerTask["_run_trigger_loop"]
    TriggerTask --> Loop["proactive_trigger_loop"]
    Loop -->|"Loop implementation not shown"| Trigger["Trigger attempt"]
    Trigger --> Generate["generate_proactive_response"]
    Generate --> Init["_initialize_single_proactive_agent"]
    Generate --> Context["build_proactive_memory_context"]
    Context --> Extract["_extract_tasks_from_memory"]
    Extract --> Tasks["ProactiveTask candidates"]
    Tasks --> Limit["Process up to 3 candidates"]
    Limit --> Query["_execute_query(task.query)"]
    Query --> Result["ProactiveQueryResult"]
    Result --> Final["_generate_final_message"]
    Final --> Return["Return Msg or None"]
    Generate --> Interrupt["_was_interrupted checks"]
    Interrupt -->|"Interrupted"| None["Return None"]
    Disable["disable_proactive_for_session"] --> Cleanup["Cancel task and remove session state"]
```

Sources: [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:31-106]()[src/qwenpaw/agents/memory/proactive/proactive_trigger.py:69-95]()[src/qwenpaw/agents/memory/proactive/proactive_responder.py:48-108]()[src/qwenpaw/agents/memory/proactive/proactive_utils.py:41-82]()

## 7. Natural Language to Code Entity Mapping

### Part 1: Session-Level Proactive Mode and Trigger Conditions

**Diagram: Session request mapped to trigger code entities**

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserEnable["Enable proactive mode for a session"]
        IdlePolicy["Wait for configured idle and enabled-mode durations"]
        StopMode["Disable proactive mode and clean up"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        EnableFn["enable_proactive_for_session"]
        Config["ProactiveConfig"]
        LoopTask["_run_trigger_loop"]
        TriggerLoop["proactive_trigger_loop"]
        ConditionFn["_should_trigger_proactive"]
        DisableFn["disable_proactive_for_session"]
        State["proactive_configs / proactive_tasks / proactive_workspaces"]
    end
    UserEnable --> EnableFn
    EnableFn --> Config
    EnableFn --> LoopTask
    LoopTask --> TriggerLoop
    IdlePolicy --> ConditionFn
    ConditionFn --> Config
    EnableFn --> State
    StopMode --> DisableFn
    DisableFn --> State
```

Sources: [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:22-106]()[src/qwenpaw/agents/memory/proactive/proactive_trigger.py:69-95]()[src/qwenpaw/agents/memory/proactive/proactive_trigger.py:172-193]()[src/qwenpaw/agents/memory/proactive/proactive_types.py:9-18]()

### Part 2: Conversation Context to Proactive Response

**Diagram: User intent mapped to context, candidate, and response code entities**

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        ContextMeaning["Use recent conversation and optional screen context"]
        CandidateMeaning["Infer prioritized, concrete next queries"]
        ResearchMeaning["Investigate candidate queries with configured tools"]
        MessageMeaning["Form a concise message marked as proactive"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        ContextFn["build_proactive_memory_context"]
        SessionFn["_process_session_memory"]
        ExtractFn["_extract_tasks_from_memory"]
        Prompt["PROACTIVE_TASK_EXTRACTION_PROMPT"]
        Assistant["Agent(name=ProactiveAssistant)"]
        QueryFn["_execute_query"]
        ResultType["ProactiveQueryResult"]
        MessagePrompt["PROACTIVE_USER_FACING_MESSAGE_PROMPT"]
        FinalFn["_generate_final_message"]
    end
    ContextMeaning --> ContextFn
    ContextFn --> SessionFn
    ContextFn --> ExtractFn
    CandidateMeaning --> ExtractFn
    Prompt --> ExtractFn
    ExtractFn --> Assistant
    ResearchMeaning --> QueryFn
    Assistant --> QueryFn
    QueryFn --> ResultType
    ResultType --> FinalFn
    MessageMeaning --> MessagePrompt
    MessagePrompt --> FinalFn
```

Sources: [src/qwenpaw/agents/memory/proactive/proactive_utils.py:41-82]()[src/qwenpaw/agents/memory/proactive/proactive_utils.py:119-185]()[src/qwenpaw/agents/memory/proactive/proactive_responder.py:177-206]()[src/qwenpaw/agents/memory/proactive/proactive_responder.py:111-174]()[src/qwenpaw/agents/memory/proactive/proactive_responder.py:48-108]()[src/qwenpaw/agents/memory/proactive/proactive_prompts.py:4-42]()[src/qwenpaw/agents/memory/proactive/proactive_prompts.py:45-73]()[src/qwenpaw/agents/memory/proactive/proactive_types.py:30-37]()

## 8. Related Magic Commands

While not directly part of the `/proactive` subsystem, several magic commands (`/compact`, `/new`, `/clear`) directly control conversation state and memory, which are crucial for the context that proactive interactions rely on.

- `/compact`: Manually triggers context compaction, archiving older turns and updating the continuation summary.
- `/new`: Clears the current conversation context and starts a fresh one, saving history to long-term memory.
- `/clear`: Immediately clears the current context without saving.

Sources: [website/public/docs/commands.en.md:19-84]()

## 9. References

The proactive package exports `ProactiveConfig`, `ProactiveTask`, `ProactiveQueryResult`, enable/disable functions, trigger state, `generate_proactive_response`, and `extract_content` through `proactive/__init__.py` [src/qwenpaw/agents/memory/proactive/__init__.py:4-30](). The parent memory package lazily re-exports proactive symbols through `__getattr__` to avoid circular imports [src/qwenpaw/agents/memory/__init__.py:19-34]()[src/qwenpaw/agents/memory/__init__.py:59-78]().

Sources: [src/qwenpaw/agents/memory/proactive/__init__.py:4-30]()[src/qwenpaw/agents/memory/__init__.py:19-34]()[src/qwenpaw/agents/memory/__init__.py:59-78]()

---

