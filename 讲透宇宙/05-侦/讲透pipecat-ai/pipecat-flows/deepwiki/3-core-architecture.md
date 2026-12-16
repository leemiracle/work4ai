<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/pipecat-flows · page 3 Core Architecture · fetched 2026-11-25 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pipecat_flows/actions.py](src/pipecat_flows/actions.py)
- [src/pipecat_flows/adapters.py](src/pipecat_flows/adapters.py)
- [src/pipecat_flows/manager.py](src/pipecat_flows/manager.py)

</details>



This document provides a technical deep-dive into the internal architecture of `pipecat-flows`. It covers the central orchestration system, provider abstraction layers, action management, and the coordination of conversation states.

For detailed information on specific sub-systems, see the following child pages:
- [FlowManager](#3.1) — Deep dive into `FlowManager`: initialization, state management, node transitions, and lifecycle management.
- [LLM Adapters](#3.2) — Explain the adapter pattern: provider normalization, function format conversion, and summary generation.
- [ActionManager](#3.3) — Detail `ActionManager` internals: action registration, execution sequencing, and frame-based communication.
- [Direct Functions System](#3.4) — Explain `FlowsDirectFunctionWrapper`: metadata extraction, validation, and the `@flows_direct_function` decorator.

## Central Orchestration

The `FlowManager` class is the central entity that orchestrates conversation flows. It manages the lifecycle of a conversation by coordinating between the LLM service, the pipeline task, and the internal state.

### FlowManager Architecture

```mermaid
graph TD
    subgraph "FlowManager [src/pipecat_flows/manager.py]"
        FM["FlowManager"]
        STATE["_state: dict[str, Any]"]
        CNODE["_current_node: str | None"]
        CFUNCS["_current_functions: set[str]"]
    end
    
    subgraph "Internal Systems"
        AM["ActionManager"]
        AD["LLMAdapter"]
    end
    
    subgraph "Pipecat Core Entities"
        PT["PipelineTask"]
        LLM["LLMService | LLMSwitcher"]
        CA["context_aggregator"]
    end
    
    FM --> STATE
    FM --> CNODE
    FM --> CFUNCS
    FM --> AM
    FM --> AD
    
    PT -.-> FM
    LLM -.-> FM
    CA -.-> FM
```

The `FlowManager` maintains a persistent `_state` dictionary [src/pipecat_flows/manager.py:125]() that is accessible to all function handlers via the `state` property [src/pipecat_flows/manager.py:135-163](), allowing for data persistence across node transitions.

**Sources:** [src/pipecat_flows/manager.py:77-133]()

## Function Registration and Execution

The framework supports a flexible function system where handlers can be "node functions" (returning results) or "edge functions" (triggering transitions to new nodes).

### Function Processing Pipeline

```mermaid
graph TD
    subgraph "Input Entities"
        DFS["FlowsDirectFunction"]
        FFS["FlowsFunctionSchema"]
    end
    
    subgraph "Processing [src/pipecat_flows/manager.py]"
        VNC["_validate_node_config()"]
        RF["_register_function()"]
        CTF["_create_transition_func()"]
    end
    
    subgraph "Execution [src/pipecat_flows/manager.py]"
        CH["_call_handler()"]
        CFR["ConsolidatedFunctionResult"]
    end
    
    DFS --> RF
    FFS --> RF
    
    RF --> VNC
    RF --> CTF
    CTF --> CH
    CH --> CFR
```

Functions are processed and registered via `_register_function` [src/pipecat_flows/manager.py:654](). The system supports "Consolidated Functions" where handlers return a `ConsolidatedFunctionResult` [src/pipecat_flows/types.py:60]() (a tuple of result and next node) which the `FlowManager` uses to determine if a transition is required [src/pipecat_flows/manager.py:603-614]().

**Sources:** [src/pipecat_flows/manager.py:591-685](), [src/pipecat_flows/types.py:60-74]()

## Provider Abstraction Layer

The `LLMAdapter` class normalizes interactions between the flow manager and Pipecat's universal `LLMContext`. It handles the translation of internal schemas into formats understood by various LLM providers.

### Adapter System Architecture

| Method | Role | Code Entity |
|---------------|----------------|------|
| `format_functions` | Converts internal schemas to `ToolsSchema` | [src/pipecat_flows/adapters.py:41-77]() |
| `format_summary_message` | Formats text as a developer/system message | [src/pipecat_flows/adapters.py:79-91]() |
| `generate_summary` | Performs out-of-band inference for summaries | [src/pipecat_flows/adapters.py:93-122]() |

The `LLMAdapter` ensures that `FlowsFunctionSchema` objects are correctly converted to `FunctionSchema` for inclusion in `LLMSetToolsFrame` [src/pipecat_flows/adapters.py:59-72]().

**Sources:** [src/pipecat_flows/adapters.py:9-31](), [src/pipecat_flows/manager.py:115]()

## Context Management Strategies

The framework manages the LLM's conversation history through `ContextStrategy` [src/pipecat_flows/types.py:61](). This determines how the `LLMContext` is updated during transitions.

- **APPEND**: Adds new messages to the existing history.
- **RESET**: Clears history and starts fresh with the new node's `role_message` or `task_messages`.
- **RESET_WITH_SUMMARY**: (Deprecated) Clears history but prepends an LLM-generated summary of the prior conversation.

**Sources:** [src/pipecat_flows/types.py:61-62](), [src/pipecat_flows/manager.py:906-969]()

## Action Management System

The `ActionManager` handles side effects like TTS output or external API calls. It manages both built-in actions and custom user-registered handlers.

### Action Execution Flow

```mermaid
graph LR
    subgraph "ActionManager [src/pipecat_flows/actions.py]"
        EA["execute_actions()"]
        MW["_maybe_wait_for_ongoing_actions_to_finish()"]
        RA["_register_action()"]
    end
    
    subgraph "Built-in Handlers"
        TTS["_handle_tts_action"]
        END["_handle_end_action"]
        FUNC["_handle_function_action"]
    end
    
    EA --> MW
    EA --> RA
    RA --> TTS
    RA --> END
    RA --> FUNC
```

The `ActionManager` observes the pipeline for `BotStoppedSpeakingFrame`, `ActionFinishedFrame`, and `FunctionActionFrame` [src/pipecat_flows/actions.py:109-128]() to coordinate execution timing and manage deferred post-actions.

**Sources:** [src/pipecat_flows/actions.py:69-128](), [src/pipecat_flows/manager.py:114]()

## Node Transition Coordination

Transitions are coordinated to ensure that all pending function calls are resolved before the LLM context is updated for the next node. The `FlowManager` uses a `_pending_transition` [src/pipecat_flows/manager.py:118]() state to manage this synchronization.

1. **Detection**: A function handler returns a `NodeConfig` as part of its result.
2. **Buffering**: The transition is stored in `_pending_transition` [src/pipecat_flows/manager.py:614]().
3. **Wait**: The system waits for all ongoing actions to finish [src/pipecat_flows/manager.py:417]().
4. **Execution**: `_execute_transition()` [src/pipecat_flows/manager.py:868]() is called to update context, register new functions, and trigger the next LLM run.

**Sources:** [src/pipecat_flows/manager.py:591-645](), [src/pipecat_flows/manager.py:868-904]()

---

