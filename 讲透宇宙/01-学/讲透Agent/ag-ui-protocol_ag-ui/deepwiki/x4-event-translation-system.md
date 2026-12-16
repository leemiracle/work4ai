<!-- source: DeepWiki mcp.deepwiki.com · repo ag-ui-protocol/ag-ui · extra page Event Translation System · fetched 2026-11-13 -->

# Event Translation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integrations/adk-middleware/python/TOOLS.md](integrations/adk-middleware/python/TOOLS.md)
- [integrations/adk-middleware/python/examples/server/api/agentic_chat.py](integrations/adk-middleware/python/examples/server/api/agentic_chat.py)
- [integrations/adk-middleware/python/examples/server/api/agentic_chat_reasoning.py](integrations/adk-middleware/python/examples/server/api/agentic_chat_reasoning.py)
- [integrations/adk-middleware/python/examples/server/api/agentic_generative_ui.py](integrations/adk-middleware/python/examples/server/api/agentic_generative_ui.py)
- [integrations/adk-middleware/python/examples/server/api/backend_tool_rendering.py](integrations/adk-middleware/python/examples/server/api/backend_tool_rendering.py)
- [integrations/adk-middleware/python/examples/server/api/predictive_state_updates.py](integrations/adk-middleware/python/examples/server/api/predictive_state_updates.py)
- [integrations/adk-middleware/python/examples/server/api/shared_state.py](integrations/adk-middleware/python/examples/server/api/shared_state.py)
- [integrations/adk-middleware/python/examples/server/api/tool_based_generative_ui.py](integrations/adk-middleware/python/examples/server/api/tool_based_generative_ui.py)
- [integrations/adk-middleware/python/src/ag_ui_adk/config.py](integrations/adk-middleware/python/src/ag_ui_adk/config.py)
- [integrations/adk-middleware/python/src/ag_ui_adk/execution_state.py](integrations/adk-middleware/python/src/ag_ui_adk/execution_state.py)
- [integrations/adk-middleware/python/src/ag_ui_adk/utils/converters.py](integrations/adk-middleware/python/src/ag_ui_adk/utils/converters.py)
- [integrations/adk-middleware/python/tests/conftest.py](integrations/adk-middleware/python/tests/conftest.py)
- [integrations/adk-middleware/python/tests/hitl_helpers.py](integrations/adk-middleware/python/tests/hitl_helpers.py)
- [integrations/adk-middleware/python/tests/llmock/fixtures/generic.json](integrations/adk-middleware/python/tests/llmock/fixtures/generic.json)
- [integrations/adk-middleware/python/tests/llmock/package-lock.json](integrations/adk-middleware/python/tests/llmock/package-lock.json)
- [integrations/adk-middleware/python/tests/llmock/package.json](integrations/adk-middleware/python/tests/llmock/package.json)
- [integrations/adk-middleware/python/tests/llmock/server.mjs](integrations/adk-middleware/python/tests/llmock/server.mjs)
- [integrations/adk-middleware/python/tests/test_attachment_persistence.py](integrations/adk-middleware/python/tests/test_attachment_persistence.py)
- [integrations/adk-middleware/python/tests/test_client_proxy_toolset.py](integrations/adk-middleware/python/tests/test_client_proxy_toolset.py)
- [integrations/adk-middleware/python/tests/test_context_integration.py](integrations/adk-middleware/python/tests/test_context_integration.py)
- [integrations/adk-middleware/python/tests/test_event_translator_comprehensive.py](integrations/adk-middleware/python/tests/test_event_translator_comprehensive.py)
- [integrations/adk-middleware/python/tests/test_from_app_integration.py](integrations/adk-middleware/python/tests/test_from_app_integration.py)
- [integrations/adk-middleware/python/tests/test_interrupt_enforcement.py](integrations/adk-middleware/python/tests/test_interrupt_enforcement.py)
- [integrations/adk-middleware/python/tests/test_issue_437_skip_summarization_integration.py](integrations/adk-middleware/python/tests/test_issue_437_skip_summarization_integration.py)
- [integrations/adk-middleware/python/tests/test_lro_incomplete_args.py](integrations/adk-middleware/python/tests/test_lro_incomplete_args.py)
- [integrations/adk-middleware/python/tests/test_lro_sse_persistence.py](integrations/adk-middleware/python/tests/test_lro_sse_persistence.py)
- [integrations/adk-middleware/python/tests/test_multimodal_e2e.py](integrations/adk-middleware/python/tests/test_multimodal_e2e.py)
- [integrations/adk-middleware/python/tests/test_predictive_state.py](integrations/adk-middleware/python/tests/test_predictive_state.py)
- [integrations/adk-middleware/python/tests/test_resumability_config.py](integrations/adk-middleware/python/tests/test_resumability_config.py)
- [integrations/adk-middleware/python/tests/test_streaming_fc_args.py](integrations/adk-middleware/python/tests/test_streaming_fc_args.py)
- [integrations/adk-middleware/python/tests/test_thought_to_thinking_integration.py](integrations/adk-middleware/python/tests/test_thought_to_thinking_integration.py)
- [integrations/adk-middleware/python/tests/test_utils_converters.py](integrations/adk-middleware/python/tests/test_utils_converters.py)

</details>



## Purpose and Scope

The Event Translation System is responsible for converting Google ADK events into AG-UI protocol events. It is implemented primarily in the `EventTranslator` class within the ADK middleware and manages the intricate mapping between ADK's event model and AG-UI's standardized event types. The translator handles streaming state management, duplicate content filtering, long-running operation (LRO) ID remapping for SSE streaming tool calls, reasoning and multimodal content conversion, and preservation of internal protocol metadata necessary for HITL (Human-in-the-Loop) workflows.

This page documents the internal working, data flow, and key functions/classes that drive the event translation between ADK and AG-UI, including handling LRO remaps and streaming modes.

Sources:  
- `integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:1-169` [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:1-169]()  
- `integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:50-70` [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:50-70]()  

---

## EventTranslator Architecture

### Overview

The core component is the `EventTranslator` class, which streams converted AG-UI events from incoming ADK events. It manages various internal states to support:

- Streaming function-call argument modes (partial deltas versus final messages)  
- Duplicate event suppression for consolidated final messages  
- Long-running tool-call ID remapping for consistent HITL workflows  
- Reasoning event translation from Gemini "thought" parts  
- Message conversion for multimodal and structured content  
- Integration with predictive state mappings for optimistic UI updates  

### EventTranslator Class Structure

Title: "EventTranslator Class Architecture"
```mermaid
classDiagram
    class EventTranslator {
        -Dict~str,str~ _active_tool_calls
        -Optional~str~ _streaming_message_id
        -bool _is_streaming
        -str _current_stream_text
        -Optional~str~ _last_streamed_text
        -Optional~str~ _last_streamed_run_id
        -List~str~ long_running_tool_ids
        -Dict~str,List[str]~ lro_emitted_ids_by_name
        -bool _is_reasoning
        -bool _is_streaming_reasoning
        -str _current_reasoning_text
        -List~PredictStateMapping~ _predict_state_mappings
        -Set~str~ _output_schema_agent_names
        
        +translate(adk_event, thread_id, run_id) AsyncGenerator~BaseEvent~
        +translate_lro_function_calls(adk_event) AsyncGenerator~BaseEvent~
        +force_close_streaming_message() AsyncGenerator~BaseEvent~
        +reset() void
        
        -_translate_text_content(adk_event, thread_id, run_id) AsyncGenerator~BaseEvent~
        -_translate_reasoning_content(thought_parts) AsyncGenerator~BaseEvent~
        -_translate_function_calls(function_calls) AsyncGenerator~BaseEvent~
        -_translate_function_response(function_response) AsyncGenerator~BaseEvent~
        -_create_state_delta_event(state_delta, thread_id, run_id) StateDeltaEvent
    }
```

The class maintains internal collections like:

- `_active_tool_calls`: Tracks ongoing streamed tool calls by ID [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:187-222]()  
- `_streaming_message_id`: Current streaming text message ID [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:187-222]()  
- `_last_streamed_text` and `_last_streamed_run_id`: To avoid duplicate text emissions [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:187-222]()  
- `long_running_tool_ids`: IDs of tools using long-running operation mode [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:187-222]()  
- `lro_emitted_ids_by_name`: Maps tool names to the list of transient streaming IDs generated during streaming (for remapping) [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:187-222]()  
- `_is_reasoning` and `_is_streaming_reasoning`: Reasoning event mode flags [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:187-222]()  
- `_predict_state_mappings`: Holds predictive state information to emit optimistically for UI feedback [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:187-222]()  
- `_output_schema_agent_names`: Track agents with output schemas for whose events to suppress text streaming, as they produce structured data only [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:187-222]()  

Sources: `integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:187-222` [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:187-222]()  

---

## Core Translation Logic

### Main Translation Entry Point

The primary interface is the asynchronous generator method `translate(adk_event, thread_id, run_id)`, which:

- Filters out user-generated ADK events (already present in conversation state) [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:234-338]()  
- Checks event content presence and handles text streaming, reasoning, and tool call translation [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:234-338]()  
- When agents have an `output_schema`, suppresses emission of `TEXT_MESSAGE_*` events [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:234-338]()  
- For function calls, streams a start-args-end sequence for each call detected in the event [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:234-338]()  
- For function responses, emits a corresponding `ToolCallResultEvent` [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:234-338]()  
- For changes to conversation state (`adk_event.actions`), emits `StateDeltaEvent` or `StateSnapshotEvent` as appropriate [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:234-338]()  

**Event Translation Flowchart**

Title: "Event Translation Pipeline Flowchart"
```mermaid
flowchart TD
    Start["translate(adk_event, thread_id, run_id)"]
    CheckAuthor{"Is adk_event.author == 'user'?"}
    SkipUser["Skip user event (already in conversation)"]

    CheckContent{"Does adk_event.content and parts exist?"}
    TranslateText["_translate_text_content(adk_event, thread_id, run_id)"]
    SuppressCheck{"adk_event.author in _output_schema_agent_names?"}

    CheckFuncCalls{"Are function calls present and event.partial == False?"}
    ForceClose["_force_close_streaming_message()"]
    TranslateFuncCalls["_translate_function_calls()"]

    CheckFuncResp{"Are function responses present?"}
    TranslateFuncResp["_translate_function_response()"]

    CheckState{"Does adk_event.actions exist?"}
    EmitState["Emit StateDeltaEvent or StateSnapshotEvent"]

    YieldEvents["Yield AG-UI Events"]

    Start --> CheckAuthor
    CheckAuthor -->|Yes| SkipUser
    CheckAuthor -->|No| CheckContent

    CheckContent -->|Yes| TranslateText
    TranslateText --> SuppressCheck
    SuppressCheck -->|Yes| CheckFuncCalls
    SuppressCheck -->|No| YieldEvents

    CheckContent -->|No| CheckFuncCalls

    CheckFuncCalls -->|Yes| ForceClose --> TranslateFuncCalls --> CheckFuncResp
    CheckFuncCalls -->|No| CheckFuncResp

    CheckFuncResp -->|Yes| TranslateFuncResp --> CheckState
    CheckFuncResp -->|No| CheckState

    CheckState --> EmitState --> YieldEvents
```

This process ensures proper queuing and translation of each ADK event’s constituent data into the AG-UI stream in a real-time compatible manner.

Sources: `integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:234-338` [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:234-338]()  

---

## Streaming Function-Call Args Modes and Long-Running Operation (LRO) Handling

### Streaming Modes for Function Call Arguments

The translator supports multi-part streaming of tool call arguments in partial events. To represent this streaming progressively, the translator emits:

- `ToolCallStartEvent` when a new function call begins [integrations/adk-middleware/python/tests/test_streaming_fc_args.py:75-90]()  
- Multiple `ToolCallArgsEvent` chunks streaming arguments incrementally [integrations/adk-middleware/python/tests/test_streaming_fc_args.py:112-133]()  
- `ToolCallEndEvent` when the full argument set is streamed [integrations/adk-middleware/python/tests/test_streaming_fc_args.py:174-184]()  

This approach allows clients to display function call argument building in real time.

### LRO SSE ID Remapping

SSE streaming creates a critical technical challenge: the ADK SDK's method `populate_client_function_call_id()` generates new unique IDs for function calls in the streaming partial events that differ from the persisted function call IDs in the final stored events. This mismatch breaks HITL workflows requiring consistent tool call IDs for submitting results.

The system resolves this by:

1. Keeping track of emitted function call IDs (`lro_emitted_ids_by_name`) for each tool name during streaming (partial events) [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:409-410]()  
2. On receipt of the non-partial final event, the `ADKAgent._extract_lro_id_remap()` matches each transient emitted ID with its final persisted ID for the same tool, using positional ordering if multiple calls exist with the same tool name [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:60-70]()  
3. Storing this mapping as `lro_tool_call_id_remap` in the session state for lookups when submitting results [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:60-70]()  
4. Remapping submitted tool call IDs back from transient partial IDs to persisted final IDs to satisfy backend consistency requirements [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:60-70]()  

This remap design ensures human-in-the-loop submission flows work seamlessly with streaming updates.

Sources:  
- `integrations/adk-middleware/python/tests/test_lro_sse_persistence.py:1-165` [integrations/adk-middleware/python/tests/test_lro_sse_persistence.py:1-165]()  
- `integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:60-70` [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:60-70]()  
- `integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:409-410` [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:409-410]()  

---

## Streaming State Machine: Text Message Streaming and Duplicate Suppression

The translator distinguishes between:

- **Streaming Deltas** with `partial=True` triggering incremental events [integrations/adk-middleware/python/tests/test_lro_sse_persistence.py:108-112]()  
- **Consolidated Final Messages** with `partial=False` that summarize the full text [integrations/adk-middleware/python/tests/test_lro_sse_persistence.py:113-116]()  

To avoid delivering duplicated text to the UI, it tracks whether a given run has already streamed text content.

| State Transition         | Behavior                                                         |
|-------------------------|------------------------------------------------------------------|
| Start of streaming       | Emit `TEXT_MESSAGE_START`, set `_is_streaming = True` [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:467-482]() |
| Receiving delta chunks   | Emit `TEXT_MESSAGE_CONTENT` with partial text chunks [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:499-570]() |
| Receiving consolidated   | If full final message matches streamed text, skip emission [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:499-570]() |
| End of streaming         | Emit `TEXT_MESSAGE_END`, reset streaming state, cache last text [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:499-570]() |

This state machine ensures smooth, consistent streaming text updates to the client with no repetition or flicker.

Sources: `integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:467-482, 499-570` [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:467-482]()  

---

## Reasoning Event Translation

Gemini ADK events include "thought" parts representing internal reasoning traces.

- The translator detects if the installed `google-genai` SDK supports the `thought` attribute using `_check_thought_support()` [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:37-62]()  
- If reasoning is supported, thought parts are translated into a sequence of `REASONING_START`, multiple `REASONING_MESSAGE_CONTENT`, and a `REASONING_END` event to represent streaming reasoning content [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:572-642]()  
- This replaces the deprecated `THINKING_*` event sequences [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:572-642]()  
- The translator tracks reasoning streaming state (`_is_reasoning`, `_is_streaming_reasoning`) to gate event emission and avoid duplicate reasoning messages on final consolidated content [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:572-642]()  

The reasoning events system conveys internal agent deliberation progress in a client-consumable streaming format.

Sources: `integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:37-62, 572-642` [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:37-62]()  

---

## Message and Tool Result Conversion

### Coercion of Tool Call Results

Tool call results may be complex Python dataclasses, Pydantic models, or other structured objects potentially with nested or recursive references, bytes, and unknown types.

The translator's `_coerce_tool_response()` method converts these to JSON-serializable structures by:

- Handling `bytes` and `bytearray` by base64 decoding or conversion to integer lists [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:64-147]()  
- Recursively converting dataclasses to dictionaries via field metadata, guarding against cycles via a `_visited` set to prevent infinite recursion [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:64-147]()  
- Converting Pydantic models by calling `model_dump()` or `to_dict()` [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:64-147]()  
- Accepting basic types directly (str, int, list, dict) [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:64-147]()  

This strategy enables safe encoding of arbitrarily complex tool results for subsequent AG-UI event emission.

### Media Content Conversion

The system converts ADK `file_data` and `inline_data` parts into appropriate AG-UI media content types (`ImageInputContent`, `AudioInputContent`, etc.) based on MIME type prefixes [integrations/adk-middleware/python/src/ag_ui_adk/utils/converters.py:111-170]().

Sources:  
- `_coerce_tool_response`: `integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:64-147` [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:64-147]()  
- Media conversions: `integrations/adk-middleware/python/src/ag_ui_adk/utils/converters.py:111-170` [integrations/adk-middleware/python/src/ag_ui_adk/utils/converters.py:111-170]()  
- Message conversion utilities tested in `integrations/adk-middleware/python/tests/test_utils_converters.py:1-176` [integrations/adk-middleware/python/tests/test_utils_converters.py:1-176]()  

---

## Internal State Protection for Session Synchronization

The middleware protects internal protocol metadata from being overwritten by stale client state by stripping specific reserved keys from `input.state` before syncing with the backend session:

| Protected Internal Key        | Purpose                                    |
|------------------------------|--------------------------------------------|
| `lro_tool_call_id_remap`      | Stores the LRO ID mapping for remapping [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:63-70]() |
| `_ag_ui_context`              | Agent context preservation [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:63-70]() |
| `_ag_ui_thread_id`            | Thread identifier [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:63-70]() |
| `_ag_ui_app_name`             | Application name [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:63-70]() |
| `_ag_ui_user_id`              | User identifier [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:63-70]() |
| `_ag_ui_invocation_id`        | Invocation identifier for tool calls [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:63-70]() |

This prevents "state poisoning" where replay of frontend state could wipe out fresh metadata essential for correct LRO and session handling.

Sources:  
- `integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:63-70` [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:63-70]()  
- `integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py:13-18` [integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py:13-18]()  

---

## Summary Diagram: Core Event Translation Flow and Components

Title: "Summary Translation Pipeline and Code Entity Mapping"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_ADK_Event["Google ADK Event"]
        NL_ADK_EventParts["Function Calls, Text, Thought, State"]
        NL_AGUI_Events["AG-UI Protocol Events"]
    end

    subgraph "CodeEntitySpace"
        ET["EventTranslator Class"]
        ADKAgent["ADKAgent Class"]
        SessionMgr["SessionManager"]
        ToolConv["Tool Serialization / _coerce_tool_response"]
        SSERemap["LRO SSE ID Remapping Logic"]
        ReasoningTrans["Reasoning Event Translation"]
        StreamingSM["Streaming State Machine"]
    end

    NL_ADK_Event --> NL_ADK_EventParts
    NL_ADK_EventParts --> |stream| ET
    ET --> StreamingSM
    ET --> ReasoningTrans
    ET --> ToolConv
    StreamingSM --> NL_AGUI_Events
    ReasoningTrans --> NL_AGUI_Events
    ToolConv --> NL_AGUI_Events
    SSERemap --> ADKAgent
    ADKAgent --> SessionMgr
    ET --> SSERemap
    ADKAgent --> NL_AGUI_Events
```

Sources:  
- `integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:1-169` [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:1-169]()  
- `integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:50-70` [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:50-70]()

---

