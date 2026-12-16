<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai · extra page Realtime Session Lifecycle and Audio · fetched 2026-11-25 -->

# Realtime Session Lifecycle and Audio

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/realtime.md](docs/api/realtime.md)
- [docs/realtime/audio.md](docs/realtime/audio.md)
- [docs/realtime/events.md](docs/realtime/events.md)
- [docs/realtime/gemini.md](docs/realtime/gemini.md)
- [docs/realtime/history.md](docs/realtime/history.md)
- [docs/realtime/lifecycle.md](docs/realtime/lifecycle.md)
- [docs/realtime/openai.md](docs/realtime/openai.md)
- [docs/realtime/overview.md](docs/realtime/overview.md)
- [docs/realtime/tools.md](docs/realtime/tools.md)
- [docs/realtime/turns.md](docs/realtime/turns.md)
- [docs/realtime/xai.md](docs/realtime/xai.md)
- [pydantic_ai_slim/pydantic_ai/.agents/skills/building-pydantic-ai-agents/SKILL.md](pydantic_ai_slim/pydantic_ai/.agents/skills/building-pydantic-ai-agents/SKILL.md)
- [pydantic_ai_slim/pydantic_ai/.agents/skills/building-pydantic-ai-agents/references/TESTING-AND-DEBUGGING.md](pydantic_ai_slim/pydantic_ai/.agents/skills/building-pydantic-ai-agents/references/TESTING-AND-DEBUGGING.md)
- [pydantic_ai_slim/pydantic_ai/profiles/google.py](pydantic_ai_slim/pydantic_ai/profiles/google.py)
- [pydantic_ai_slim/pydantic_ai/realtime/_core.py](pydantic_ai_slim/pydantic_ai/realtime/_core.py)
- [pydantic_ai_slim/pydantic_ai/realtime/_openai_protocol.py](pydantic_ai_slim/pydantic_ai/realtime/_openai_protocol.py)
- [pydantic_ai_slim/pydantic_ai/realtime/_session.py](pydantic_ai_slim/pydantic_ai/realtime/_session.py)
- [pydantic_ai_slim/pydantic_ai/realtime/codec.py](pydantic_ai_slim/pydantic_ai/realtime/codec.py)
- [pydantic_ai_slim/pydantic_ai/realtime/google.py](pydantic_ai_slim/pydantic_ai/realtime/google.py)
- [pydantic_ai_slim/pydantic_ai/realtime/openai.py](pydantic_ai_slim/pydantic_ai/realtime/openai.py)
- [pydantic_ai_slim/pydantic_ai/realtime/openai_live.py](pydantic_ai_slim/pydantic_ai/realtime/openai_live.py)
- [pydantic_ai_slim/pydantic_ai/realtime/profiles.py](pydantic_ai_slim/pydantic_ai/realtime/profiles.py)
- [pydantic_ai_slim/pydantic_ai/realtime/settings.py](pydantic_ai_slim/pydantic_ai/realtime/settings.py)
- [pydantic_ai_slim/pydantic_ai/realtime/xai.py](pydantic_ai_slim/pydantic_ai/realtime/xai.py)
- [tests/realtime/simulation/_live.py](tests/realtime/simulation/_live.py)
- [tests/realtime/test_google.py](tests/realtime/test_google.py)
- [tests/realtime/test_google_ws.py](tests/realtime/test_google_ws.py)
- [tests/realtime/test_openai.py](tests/realtime/test_openai.py)
- [tests/realtime/test_openai_live.py](tests/realtime/test_openai_live.py)
- [tests/realtime/test_openai_live_ws.py](tests/realtime/test_openai_live_ws.py)
- [tests/realtime/test_openai_ws.py](tests/realtime/test_openai_ws.py)
- [tests/realtime/test_session.py](tests/realtime/test_session.py)
- [tests/realtime/test_session_core.py](tests/realtime/test_session_core.py)
- [tests/realtime/test_xai.py](tests/realtime/test_xai.py)
- [tests/realtime/test_xai_ws.py](tests/realtime/test_xai_ws.py)

</details>



This page provides an in-depth technical overview of the `RealtimeSession` lifecycle and audio handling within the Pydantic AI framework. It details the session state machine, lifecycle hooks, audio codec handling, turn detection, history management via `SessionCore`, and tool execution during live voice sessions [pydantic_ai_slim/pydantic_ai/realtime/_session.py:1-1](), [docs/api/realtime.md:26-37]().

---

## 1. Purpose and Scope

The [`RealtimeSession`][pydantic_ai.realtime.RealtimeSession] serves as the core abstraction for managing live, ongoing voice interactions with real-time AI models [pydantic_ai_slim/pydantic_ai/realtime/_session.py:1-1](). It wraps a low-level [`RealtimeConnection`][pydantic_ai.realtime.codec.RealtimeConnection], translating provider-specific codec events into a unified shared message format, managing user and assistant turns, handling audio input/output streams, executing tools concurrently, and maintaining conversation history for context and replayability [docs/api/realtime.md:26-37]().

This page covers:
- The [`RealtimeSession`][pydantic_ai.realtime.RealtimeSession] state machine and its lifecycle states
- Lifecycle hooks and event coordination via [`SessionCore`][pydantic_ai.realtime._core.SessionCore]
- Audio codecs, wire-level types, and data flow (`BinaryAudio`, `AudioDelta`, `CommitAudio`, `TruncateOutput`)
- Turn detection mechanisms triggering transitions between user input and model response
- Message history assembly and session seeding approaches (`all_messages()`, `new_messages()`)
- Tool execution within the session and synchronization of concurrent calls

Sources: `pydantic_ai_slim/pydantic_ai/realtime/_session.py:1-207](), [docs/api/realtime.md:1-100]()

---

## 2. RealtimeSession State Machine and Lifecycle

The `RealtimeSession` class governs the agent's interaction with a live realtime model, managing connection lifecycles, voice input/output, and asynchronous tool execution [pydantic_ai_slim/pydantic_ai/realtime/_session.py:1-1]().

### 2.1 Lifecycle States

```mermaid
stateDiagram-v2
    direction LR
    Connecting["Connecting"] --> Listening["Listening"] : "handshake complete"
    Listening --> UserTurn["UserTurn"] : "speech detected / audio committed"
    UserTurn --> ModelResponse["ModelResponse"] : "turn detection / create_response()"
    ModelResponse --> ToolCalls["ToolCalls"] : "model calls tool(s)"
    ToolCalls --> ModelResponse : "tool result returned"
    ModelResponse --> Listening : "turn complete"
    Listening --> Reconnecting["Reconnecting"] : "connection drops"
    ModelResponse --> Reconnecting : "connection drops"
    Reconnecting --> Listening : "redial succeeds"
    Reconnecting --> Closed["Closed"] : "attempts exhausted"
    Listening --> Closed : "close()"
```
*Figure: `RealtimeSession` state machine transitioning across connection, turn, and tool execution phases.*

- **Connecting:** Session is opening and performing the handshake with the provider (`handshake_timeout`) [docs/realtime/lifecycle.md:40-47]().
- **Listening:** Idle state waiting for user input or audio commit.
- **UserTurn:** User audio or text input is being received; turn detection logic applies here [docs/realtime/lifecycle.md:18-19]().
- **ModelResponse:** Awaiting or processing the model's response to the input [docs/realtime/lifecycle.md:19-20]().
- **ToolCalls:** The model invokes tools; calls run concurrently and asynchronously [docs/realtime/tools.md:82-84]().
- **Reconnecting:** If the connection drops, reconnect attempts start per configured [`ReconnectPolicy`][pydantic_ai.realtime.ReconnectPolicy] [docs/realtime/lifecycle.md:50-56]().
- **Closed:** Session ends when explicitly closed or after reconnection failure [docs/realtime/lifecycle.md:26-27]().

Sources: `pydantic_ai_slim/pydantic_ai/realtime/_session.py:1-207](), [docs/realtime/lifecycle.md:14-39]()

### 2.2 Lifecycle Hooks and Events

The session lifecycle is orchestrated using events defined in `pydantic_ai.realtime._lifecycle` and codec vocabulary [pydantic_ai_slim/pydantic_ai/realtime/codec.py:1-46](). These events coordinate between the [`RealtimeConnection`][pydantic_ai.realtime.codec.RealtimeConnection] input stream and the [`RealtimeSession`][pydantic_ai.realtime.RealtimeSession] event iterator. Key events include:
- [`RealtimeTurnCompleteEvent`][pydantic_ai.realtime.RealtimeTurnCompleteEvent]: Marks the completion of a user turn and response cycle [docs/api/realtime.md:79-81]().
- [`RealtimeSessionReconnectEvent`][pydantic_ai.realtime.RealtimeSessionReconnectEvent]: Signals recovery after a connection drop [docs/realtime/lifecycle.md:52-54]().
- [`RealtimeSessionErrorEvent`][pydantic_ai.messages.RealtimeSessionErrorEvent]: Reports fatal session errors [docs/api/realtime.md:90-94]().
- [`RealtimeInputSpeechStartEvent`][pydantic_ai.messages.RealtimeInputSpeechStartEvent] / [`RealtimeInputSpeechEndEvent`][pydantic_ai.messages.RealtimeInputSpeechEndEvent]: Denote spoken turn boundaries [docs/api/realtime.md:22-24]().

Sources: `pydantic_ai_slim/pydantic_ai/realtime/_session.py:1-195](), [docs/api/realtime.md:1-50]()

---

## 3. Audio Codecs, Formatting, and Data Flow

Audio processing relies on the codec submodule vocabulary (`pydantic_ai.realtime.codec`), mapping raw wire-level frames to high-level message parts [pydantic_ai_slim/pydantic_ai/realtime/codec.py:1-157]().

### 3.1 Audio Input and Output Types

| Codec / Content Type | Role / Description |
|---|---|
| [`BinaryAudio`][pydantic_ai.messages.BinaryAudio] | Carries raw PCM16 samples or WAV-wrapped audio for input/output [pydantic_ai_slim/pydantic_ai/realtime/codec.py:132-140](). |
| [`AudioDelta`][pydantic_ai.realtime.codec.AudioDelta] | Incremental chunks of audio output streamed back from the model [pydantic_ai_slim/pydantic_ai/realtime/codec.py:132-132](). |
| [`CommitAudio`][pydantic_ai.realtime.codec.CommitAudio] | Explicit command to commit buffered input audio (push-to-talk mode) [pydantic_ai_slim/pydantic_ai/realtime/codec.py:88-95](). |
| [`ClearAudio`][pydantic_ai.realtime.codec.ClearAudio] | Discards uncommitted input audio [pydantic_ai_slim/pydantic_ai/realtime/codec.py:97-100](). |
| [`CreateResponse`][pydantic_ai.realtime.codec.CreateResponse] | Forces immediate model generation after `CommitAudio` [pydantic_ai_slim/pydantic_ai/realtime/codec.py:102-105](). |
| [`TruncateOutput`][pydantic_ai.realtime.codec.TruncateOutput] | Truncates assistant audio output at `audio_end_ms` on barge-in [pydantic_ai_slim/pydantic_ai/realtime/codec.py:111-123](). |

Sources: `pydantic_ai_slim/pydantic_ai/realtime/codec.py:1-157]()

### 3.2 Retained Audio Budget

The session utilizes a [`RetainedAudioBudget`][pydantic_ai.realtime._retained_audio.RetainedAudioBudget] to store a budgeted retention cache of recent output audio for replay or session seeding [pydantic_ai_slim/pydantic_ai/realtime/_session.py:124-124](). This prevents memory bloat while retaining necessary audio context for reconnection recovery or session handoff.

Sources: `pydantic_ai_slim/pydantic_ai/realtime/_session.py:120-125]()

---

## 4. Turn Detection and History Assembly

### 4.1 Turn Detection Mechanisms

Turn detection determines when user speech concludes and model response generation begins [docs/realtime/turns.md:1-1](). Providers support Server-Side Voice Activity Detection (VAD) or manual push-to-talk protocols via [`CommitAudio`][pydantic_ai.realtime.codec.CommitAudio] and [`CreateResponse`][pydantic_ai.realtime.codec.CreateResponse].

Events tracked during turns include:
- `RealtimeInputSpeechStartEvent` / `RealtimeInputSpeechEndEvent` [pydantic_ai_slim/pydantic_ai/realtime/_session.py:70-71]()
- `RealtimeOutputSpeechStartEvent` / `RealtimeOutputSpeechEndEvent` [pydantic_ai_slim/pydantic_ai/realtime/_session.py:73-74]()
- `RealtimeResponseInterruptedEvent` [pydantic_ai_slim/pydantic_ai/realtime/_session.py:75-75]()

Sources: `pydantic_ai_slim/pydantic_ai/realtime/_session.py:70-78]()

### 4.2 History Management and `SessionCore`

Conversation history is managed via [`SessionCore`][pydantic_ai.realtime._core.SessionCore], which processes all incoming codec and lifecycle events synchronously through an atomic `apply()` method [pydantic_ai_slim/pydantic_ai/realtime/_core.py:1-7](). 

- **`all_messages()`**: Returns all conversation items, including seeded context and runtime messages [docs/api/realtime.md:79-84]().
- **`new_messages()`**: Returns only messages produced during the active session runtime [docs/api/realtime.md:79-84]().

Messages are assembled immutably and updated when items are finalized or modified by barge-ins and audio pruning [pydantic_ai_slim/pydantic_ai/realtime/_core.py:24-28]().

Sources: `pydantic_ai_slim/pydantic_ai/realtime/_core.py:1-28]()

---

## 5. Tool Execution in Live Sessions

### 5.1 Asynchronous Tool Dispatch and Concurrency

When a realtime model invokes tools, the session intercepts each [`ToolCall`][pydantic_ai.realtime.codec.ToolCall], executes the corresponding function asynchronously in the background, and returns the result [docs/api/realtime.md:28-35]().
- Emits [`FunctionToolCallEvent`][pydantic_ai.messages.FunctionToolCallEvent] when execution starts [docs/api/realtime.md:34-34]().
- Emits [`FunctionToolResultEvent`][pydantic_ai.messages.FunctionToolResultEvent] upon completion [docs/api/realtime.md:34-34]().
- Every tool runs concurrently so that slow operations never block the realtime audio stream or event loop [docs/realtime/tools.md:82-84]().

Sources: `docs/realtime/tools.md:7-39]()

### 5.2 Tool Choices and Restrictions

Tool availability is governed by [`RealtimeModelSettings.tool_choice`][pydantic_ai.realtime.RealtimeModelSettings] [docs/realtime/tools.md:56-62](). Supported configuration modes include:
- `'auto'`: Model may choose tools freely [docs/realtime/tools.md:57-59]().
- `'none'`: No tools allowed [docs/realtime/tools.md:57-59]().
- [`ToolOrOutput(function_tools=[...])`][pydantic_ai.settings.ToolOrOutput]: Restricts the model to a specified subset of tools [docs/realtime/tools.md:59-67]().

Sources: `docs/realtime/tools.md:54-79]()

---

## 6. Architecture and Component Mapping

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NLSession["Realtime Voice Session"]
        NLConnection["Persistent Transport Connection"]
        NLAudioStream["Audio Input / Output Stream"]
        NLToolCalls["Concurrent Tool Execution"]
        NLTurnDetect["Turn Detection & VAD"]
        NLHistory["Conversation History"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        RS["pydantic_ai.realtime.RealtimeSession"]
        RC["pydantic_ai.realtime.codec.RealtimeConnection"]
        AD["pydantic_ai.realtime.codec.AudioDelta"]
        TC["pydantic_ai.messages.FunctionToolCallEvent"]
        TD["pydantic_ai.realtime.lifecycle.LifecycleEvent"]
        MH["pydantic_ai.realtime.RealtimeSession.all_messages"]
        SC["pydantic_ai.realtime._core.SessionCore"]
    end

    NLSession --> RS
    NLConnection --> RC
    NLAudioStream --> AD
    NLToolCalls --> TC
    NLTurnDetect --> TD
    NLHistory --> MH
    
    RS --> RC
    RS --> SC
    SC --> MH
```
*Figure: Bridging natural language realtime concepts to specific `pydantic_ai.realtime` code symbols.*

Sources: `pydantic_ai_slim/pydantic_ai/realtime/_session.py:1-207](), [pydantic_ai_slim/pydantic_ai/realtime/_core.py:1-100]()

---

## 7. Realtime Audio and Event Flow Sequence

```mermaid
sequenceDiagram
    participant User as "UserMicrophone"
    participant Session as "pydantic_ai.realtime.RealtimeSession"
    participant Core as "pydantic_ai.realtime._core.SessionCore"
    participant Connection as "pydantic_ai.realtime.codec.RealtimeConnection"
    participant Model as "pydantic_ai.realtime.model.RealtimeModel"
    participant Tools as "pydantic_ai.tool_manager.ToolManager"

    User->>Session: "BinaryAudio chunks"
    Session->>Connection: "send(BinaryAudio)"
    Connection->>Model: "Stream audio input"
    Model->>Connection: "Stream AudioDelta & transcripts"
    Connection->>Session: "RealtimeFrame events"
    Session->>Core: "apply(LifecycleEvent)"
    Core-->>Session: "Updated message state"
    Session->>Model: "ToolResult"
    Model->>Session: "ToolCall parts"
    Session->>Tools: "Execute tool asynchronously"
    Tools-->>Session: "Tool return value"
    Session->>Connection: "send(ToolResult)"
    Session->>User: "Stream model audio & transcripts"
```
*Figure: End-to-end data flow mapping natural audio streaming and tool dispatch to `pydantic_ai.realtime` and `ToolManager` entities.*

Sources: `pydantic_ai_slim/pydantic_ai/realtime/_session.py:1-207](), [pydantic_ai_slim/pydantic_ai/realtime/_core.py:1-100](), [docs/api/realtime.md:15-38]()

---

### References
- Session implementation: `pydantic_ai_slim/pydantic_ai/realtime/_session.py:1-207`()
- Core conversation state & lifecycle: `pydantic_ai_slim/pydantic_ai/realtime/_core.py:1-100`()
- Codec definitions: `pydantic_ai_slim/pydantic_ai/realtime/codec.py:1-157`()
- Realtime API reference: `docs/api/realtime.md:1-100`()
- Tool execution in realtime: `docs/realtime/tools.md:1-108`()

---

