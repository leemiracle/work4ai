<!-- source: DeepWiki mcp.deepwiki.com · repo ag-ui-protocol/ag-ui · extra page LangGraphAgent Runtime and Streaming · fetched 2026-11-13 -->

# LangGraphAgent Runtime and Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/dojo/e2e/pages/langGraphPages/SubgraphsPage.ts](apps/dojo/e2e/pages/langGraphPages/SubgraphsPage.ts)
- [apps/dojo/e2e/tests/langgraphFastAPITests/subgraphsPage.spec.ts](apps/dojo/e2e/tests/langgraphFastAPITests/subgraphsPage.spec.ts)
- [apps/dojo/e2e/tests/langgraphPythonTests/subgraphsPage.spec.ts](apps/dojo/e2e/tests/langgraphPythonTests/subgraphsPage.spec.ts)
- [apps/dojo/e2e/tests/langgraphTypescriptTests/subgraphsPage.spec.ts](apps/dojo/e2e/tests/langgraphTypescriptTests/subgraphsPage.spec.ts)
- [integrations/langgraph/python/ag_ui_langgraph/agent.py](integrations/langgraph/python/ag_ui_langgraph/agent.py)
- [integrations/langgraph/python/ag_ui_langgraph/types.py](integrations/langgraph/python/ag_ui_langgraph/types.py)
- [integrations/langgraph/python/tests/_helpers.py](integrations/langgraph/python/tests/_helpers.py)
- [integrations/langgraph/python/tests/test_cr_defensive_fallbacks.py](integrations/langgraph/python/tests/test_cr_defensive_fallbacks.py)
- [integrations/langgraph/python/tests/test_get_checkpoint_before_message.py](integrations/langgraph/python/tests/test_get_checkpoint_before_message.py)
- [integrations/langgraph/python/tests/test_get_schema_keys.py](integrations/langgraph/python/tests/test_get_schema_keys.py)
- [integrations/langgraph/python/tests/test_nested_tool_end_dedup.py](integrations/langgraph/python/tests/test_nested_tool_end_dedup.py)
- [integrations/langgraph/python/tests/test_parallel_tool_calls.py](integrations/langgraph/python/tests/test_parallel_tool_calls.py)
- [integrations/langgraph/python/tests/test_predict_state_e2e.py](integrations/langgraph/python/tests/test_predict_state_e2e.py)
- [integrations/langgraph/python/tests/test_stable_message_id.py](integrations/langgraph/python/tests/test_stable_message_id.py)
- [integrations/langgraph/python/tests/test_subgraph_streaming.py](integrations/langgraph/python/tests/test_subgraph_streaming.py)
- [integrations/langgraph/python/tests/test_tool_call_parent_message_id.py](integrations/langgraph/python/tests/test_tool_call_parent_message_id.py)
- [integrations/langgraph/python/tests/test_tool_error_result.py](integrations/langgraph/python/tests/test_tool_error_result.py)
- [integrations/langgraph/python/tests/test_tool_result_snapshot_id.py](integrations/langgraph/python/tests/test_tool_result_snapshot_id.py)
- [integrations/langgraph/typescript/src/a2ui-tool.test.ts](integrations/langgraph/typescript/src/a2ui-tool.test.ts)
- [integrations/langgraph/typescript/src/abort-run-races.test.ts](integrations/langgraph/typescript/src/abort-run-races.test.ts)
- [integrations/langgraph/typescript/src/agent.ts](integrations/langgraph/typescript/src/agent.ts)
- [integrations/langgraph/typescript/src/messages-tuple.test.ts](integrations/langgraph/typescript/src/messages-tuple.test.ts)
- [integrations/langgraph/typescript/src/predict-state-e2e.test.ts](integrations/langgraph/typescript/src/predict-state-e2e.test.ts)
- [integrations/langgraph/typescript/src/subgraph-streaming.test.ts](integrations/langgraph/typescript/src/subgraph-streaming.test.ts)
- [integrations/langgraph/typescript/src/text-then-tool-call.test.ts](integrations/langgraph/typescript/src/text-then-tool-call.test.ts)
- [integrations/langgraph/typescript/src/types.ts](integrations/langgraph/typescript/src/types.ts)

</details>



This page documents the internal runtime and streaming behavior of the **LangGraphAgent** integration in the AG-UI Protocol for both TypeScript and Python implementations. It focuses on the key runtime concepts underpinning LangGraphAgent, including its multiple supported stream modes, lane/subagent semantics, subgraph streaming management, message pinning for UI consistency, and handling of stream-ordering races. This technical deep dive explains the implementation, data flow, key classes and functions, and stream event handling details, bridging the natural language conceptual space to code entities for effective understanding.

---

## 1. Purpose and Scope

LangGraphAgent is the first-party adapter for integrating LangGraph-based AI graphs into the AG-UI Protocol ecosystem. This adapter supports two primary runtimes:

- **TypeScript runtime** targeting browser and Node.js environments (`integrations/langgraph/typescript/src/agent.ts`)
- **Python runtime** targeting Python environments (FastAPI servers, scripts) (`integrations/langgraph/python/ag_ui_langgraph/agent.py`)

LangGraphAgent's runtime manages rich streaming modes delivering composite event data over HTTP SSE or WebSocket streams, including:

- **Stream modes:**
  - `events` (structured LangGraph SDK event stream)
  - `messages-tuple` (array tuples for chunked partial messages)
  - `values` (subgraph thread state diffs)

The adapter resolves subagent visibility and lane attribution to isolate concurrent subgraph streams, enables pinning message IDs to preserve UI bubbles across tool calls and node changes, detects and handles subgraph transitions by injecting state snapshots mid-stream to maintain correct event order, and gracefully manages message streaming races including interrupts and abort sequences.

Sources:
- `integrations/langgraph/typescript/src/agent.ts:1-205`
- `integrations/langgraph/python/ag_ui_langgraph/agent.py:1-205`

---

## 2. LangGraphAgent Overview

**LangGraphAgent** extends `AbstractAgent` (AG-UI core) to implement LangGraph-specific runtime behavior with these core features:

- Uses a LangGraph SDK Client (`LangGraphClient`) for interacting with the graph API [integrations/langgraph/typescript/src/agent.ts:3-13](), [integrations/langgraph/typescript/src/agent.ts:202-206]().
- Supports runtime configuration options like `emitRawEvents`, `emitInterruptOutcome`, and `enableLegacyOnInterruptEvent` [integrations/langgraph/typescript/src/agent.ts:138-196]().
- Tracks **lanes** — logical channels for streaming partitioning:
  - Root lane (`__root__`) for the supervisor/main agent stream.
  - Subagent lanes based on subagent run IDs or subgraph names for deepagents.
- Maintains `messagesInProgress`, `reasoning processes per lane`, and `pinned message IDs` to maintain consistent UI streaming behavior.
- Implements methods for handling and converting LangGraph stream events into AG-UI typed events.

The **Python** LangGraphAgent mirrors these core concepts with equivalent class structure, runtime state management, and stream handlers [integrations/langgraph/python/ag_ui_langgraph/agent.py:1-205]().

Sources:
- `integrations/langgraph/typescript/src/agent.ts:3-13`
- `integrations/langgraph/typescript/src/agent.ts:138-196`
- `integrations/langgraph/typescript/src/agent.ts:202-206`
- `integrations/langgraph/python/ag_ui_langgraph/agent.py:1-205`

---

## 3. Stream Modes and Event Handling

LangGraphAgent supports multiple concurrent stream modes to accommodate varying LangGraph API capabilities or client preferences:

### 3.1 Events Mode

- The default and preferred streaming mode from LangGraph (SDK emits event objects streaming LLM/tool calls).
- Structured events include `on_chain_start`, `on_chat_model_stream`, `on_tool_start`, `on_tool_end`, etc. [integrations/langgraph/typescript/src/types.ts:8-20](), [integrations/langgraph/python/ag_ui_langgraph/types.py:7-19]().
- Enables rich event metadata, fine-grained step start/end, tool call lifecycles, and text/reasoning streaming.
- Raw LangGraph events may be forwarded onto AG-UI clients when `emitRawEvents` is enabled.

### 3.2 Messages-Tuple Mode

- Alternative stream mode used when events mode does not produce streaming events (e.g., some LangGraph Platform graphs).
- Sends tuples `[AIMessageChunk, metadata]` representing partial streamed message chunks [integrations/langgraph/typescript/src/messages-tuple.test.ts:55-224]().
- Agent converts chunked tuples into AG-UI `TEXT_MESSAGE_START`, `TEXT_MESSAGE_CONTENT`, and `TEXT_MESSAGE_END` events with correct sequencing.

### 3.3 Values Mode

- Provides snapshots or deltas of the thread state values.
- Used internally during subgraph streaming transitions to emit consistent state snapshots.

### 3.4 Stream Event Routing

- LangGraphAgent's `handleSingleEvent()` intelligently routes incoming stream data based on its shape:
  - If array, handle as messages-tuple.
  - If object with event types, route to event processing [integrations/langgraph/typescript/src/messages-tuple.test.ts:56-127]().
- Handles unknown or malformed events defensively (emits `RUN_ERROR` events on failure).

Sources:
- `integrations/langgraph/typescript/src/types.ts:8-20`
- `integrations/langgraph/python/ag_ui_langgraph/types.py:7-19`
- `integrations/langgraph/typescript/src/messages-tuple.test.ts:55-224`

---

## 4. Lanes and Subagent Visibility

### 4.1 Lane Concept

- Lanes identify logical parallel streaming contexts allowing concurrent subagent streams without event collision [integrations/langgraph/python/ag_ui_langgraph/agent.py:1-205]().
- Root lane: `__root__` is used for main flow or supervisor-level events.
- Subagent lanes: derived from subagent run IDs or tools prefixed with namespace identifiers.

### 4.2 Subagent Context and Boundaries

- Subagent boundaries are detected by analyzing namespaces in LangGraph event metadata (`langgraph_checkpoint_ns`, `langgraph_node`) and subgraphs declared in the graph.
- Subagent visibility controls whether internal subagent events are propagated to the AG-UI client (`visible`, `hidden`, `none` modes).
- Events attributed to hidden subagents are withheld from the outgoing event stream.

Sources:
- `integrations/langgraph/python/ag_ui_langgraph/agent.py:1-205`

---

## 5. Subgraph Streaming and Mid-Stream Snapshots

LangGraph multi-agent graphs dynamically spawn and switch subgraphs (e.g., supervisor routing to specialist agents). This streaming complexity introduces ordering challenges.

### 5.1 Problem: Out-of-Order Message Rendering

- When a subgraph commits a message mid-stream, the supervisor's cached checkpoint hasn't updated yet.
- Subsequent text from the supervisor appends after subgraph messages, causing client UI to show messages out of chronological order.

### 5.2 Solution: Snapshot Injection On Subgraph Change

- On detecting subgraph transition (`currentSubgraph` changes), LangGraphAgent invokes state and message snapshot functions [integrations/langgraph/typescript/src/subgraph-streaming.test.ts:9-12]().
- It fetches fresh checkpoint and messages snapshot from the LangGraph graph server.
- Emits `STATE_SNAPSHOT` and `MESSAGES_SNAPSHOT` events before any text streaming events arrive for the new subgraph.
- This ensures client merges the committed messages first, maintaining proper message order and visual consistency.

### 5.3 Snapshot Logic and Caching

- Snapshot fetch requests are debounced/throttled to avoid redundant fetches on rapid subgraph changes.
- Snapshots are merged and dispatched with the correct stream metadata and lane attribution [integrations/langgraph/python/tests/test_subgraph_streaming.py:100-130]().

Sources:
- `integrations/langgraph/typescript/src/subgraph-streaming.test.ts:1-12`
- `integrations/langgraph/python/tests/test_subgraph_streaming.py:100-130`

---

## 6. Message Pinning and UI Bubble Consistency

LangGraphAgent implements **message pinning** to ensure streamed text messages stay visually coherent in the UI across tool calls and node changes:

### 6.1 Pinning Mechanism

- On first auto-streamed text chunk from a lane's node, the chunk's message ID is pinned [integrations/langgraph/typescript/src/types.ts:88-99]().
- Subsequent `TEXT_MESSAGE_START` events from the same lane and node reuse the pinned message ID.
- This preserves a consistent UI bubble for partial or resumed messages after tool calls or fresh model calls within the same node.
- Pins are lazily reminted when the lane's node changes.

### 6.2 Impact on Streaming

- Pins ensure short-lived message IDs are stable for the duration of the node's execution.
- Clients can differentiate message boundaries and resume partial content rendering gracefully.

Sources:
- `integrations/langgraph/typescript/src/types.ts:67-100`

---

## 7. Handling Stream-Ordering Races and Interrupts

Concurrent agent streams and network variability introduce run-time ordering races and interrupts that must be addressed.

### 7.1 Stream Ordering Races

- Late-arriving messages can cause ordering issues if buffering or snapshot injection is not carefully managed [integrations/langgraph/typescript/src/abort-run-races.test.ts:1-201]().
- The agent guards against redundant snapshot dispatch triggered by stale or ignored message tuples.
- Uses internal tracking of `modelMadeToolCall` flags to suppress premature snapshot emission during tool calls [integrations/langgraph/typescript/src/types.ts:85-87]().

### 7.2 Interrupts and Run Aborts

- LangGraphAgent supports run interrupts signaled by legacy or structured interrupt events [integrations/langgraph/typescript/src/agent.ts:68-71]().
- Cancelling runs (`abortRun`) retries cancel using the server-assigned run ID when the client ID gets rejected [integrations/langgraph/typescript/src/abort-run-races.test.ts:1-201]().
- The agent emits `RUN_FINISHED` events with structured outcomes for interrupts when enabled.
- It also emits legacy `CUSTOM` interrupt events during migration windows for backward compatibility.

Sources:
- `integrations/langgraph/typescript/src/agent.ts:68-71`
- `integrations/langgraph/typescript/src/types.ts:85-87`
- `integrations/langgraph/typescript/src/abort-run-races.test.ts:1-201`

---

## 8. Data Flow and Key Classes

### 8.1 Key Classes and Types

| Class/Type               | Description                                   | Location & Lines                |
|-------------------------|-----------------------------------------------|--------------------------------|
| `LangGraphAgent`         | Main Agent implementation bridging LangGraph and AG-UI | TS: `agent.ts:202-205` <br> Python: `agent.py:1-205` |
| `LangGraphClient`        | LangGraph SDK client wrapping API requests    | TS: `@langchain/langgraph-sdk` |
| `StreamMode`             | Enum defining supported stream modes (`events`, `messages-tuple`, `values`) | TS: `@langchain/langgraph-sdk` |
| `ProcessedEvents`        | Union of AG-UI event types emitted by agent   | TS: `agent.ts:98-121` <br> Python: `agent.py:98-121` |
| `SubagentContext`        | Data class identifying subagent runs          | Python: `agent.py:151-156` |
| `StateSnapshotEvent`, `MessagesSnapshotEvent` | Core AG-UI protocol events reflecting graph state | AG-UI core types |
| `CustomEventNames`       | Names for advisory custom events like `exit` | Python & TS: `types.py` and `types.ts` |

### 8.2 Stream Event Handling Flow

Diagram: Stream Event Processing Data Flow

```mermaid
graph TD
  NL["Natural Language Space <br/> User input, Model generation"] --> LangGraphAgentTS["LangGraphAgent (TS) <br/> integrations/langgraph/typescript/src/agent.ts"]
  NL --> LangGraphAgentPy["LangGraphAgent (Python) <br/> integrations/langgraph/python/ag_ui_langgraph/agent.py"]

  LangGraphAgentTS -->|1. sends input & config| LangGraphClientTS["LangGraphClient<br/>@langchain/langgraph-sdk"]
  LangGraphAgentPy -->|1. sends input & config| LangGraphClientPy["CompiledStateGraph<br/>langgraph.graph.state"]

  LangGraphClientTS -->|2. receives event streams| StreamInTS["Stream Modes:<br/>- events<br/>- messages-tuple<br/>- values"]
  LangGraphClientPy -->|2. receives event streams| StreamInPy["Stream Modes:<br/>- events<br/>- messages-tuple<br/>- values"]

  StreamInTS -->|3. parse & dispatch| EventProcessorTS["Event Processing Pipeline:<br/>- Event routing<br/>- Lane attribution<br/>- Subgraph detection<br/>- Pinning messages<br/>- Mid-stream snapshot injection"]
  StreamInPy -->|3. parse & dispatch| EventProcessorPy["Event Processing Pipeline:<br/>- Event routing<br/>- Lane attribution<br/>- Subgraph detection<br/>- Pinning messages<br/>- Mid-stream snapshot injection"]

  EventProcessorTS --> AGUIEventsTS["AG-UI Events<br/>TEXT_MESSAGE_START, TOOL_CALL_START, STATE_SNAPSHOT"]
  EventProcessorPy --> AGUIEventsPy["AG-UI Events<br/>TEXT_MESSAGE_START, TOOL_CALL_START, STATE_SNAPSHOT"]

  AGUIEventsTS --> ClientUI["AG-UI Clients<br/>Runtime UI & Apps"]
  AGUIEventsPy --> ClientUI

  classDef codeEntity fill:#f9f,stroke:#333,stroke-width:1px;
  class LangGraphAgentTS,LangGraphAgentPy,LangGraphClientTS,LangGraphClientPy,EventProcessorTS,EventProcessorPy codeEntity;
```

Sources:
- `integrations/langgraph/typescript/src/agent.ts:1-205`
- `integrations/langgraph/python/ag_ui_langgraph/agent.py:1-121`

---

## 9. Subgraph and Lane Mapping — Bridging Natural Language to Code Entities

The concept of a **subgraph** or **subagent** in LangGraph workflows corresponds to distinct namespaces and lanes in the streaming adapter. Below is a diagram illustrating how natural language concepts map to runtime identifiers:

Diagram: Natural Language to Code Entity Mapping for Subgraphs

```mermaid
graph TD
  NL["Natural Language Concept"] --> SubGraph["CompiledStateGraph / Subgraph<br/>(e.g. flights_agent, hotels_agent)"]
  SubGraph --> Namespace["langgraph_checkpoint_ns string<br/>(e.g. flights_agent:abc|node:xyz)"]
  Namespace --> Lane["Lane / SubagentContext<br/>(e.g. __root__ or subagent_run_id)"]
  Lane --> AgentImpl["LangGraphAgent<br/>(agent.py / agent.ts)"]

  classDef codeEntity fill:#eee,stroke:#555,stroke-width:1px;
  class SubGraph,Namespace,Lane,AgentImpl codeEntity;
```

- **Subgraphs** are domains or specialized agents within the overall LangGraph AI orchestration.
- Each subgraph is identified by a namespace string which often includes pipes `|` to denote nested scopes.
- The lanes correspond to unique logical streams isolated by subgraph or tool calls, with the root lane handling the master thread.
- The `SubagentContext` dataclass encapsulates per-subagent runtime metadata.

Sources:
- `integrations/langgraph/typescript/src/agent.ts:1-205`
- `integrations/langgraph/python/ag_ui_langgraph/agent.py:1-156`

---

## 10. Message Pinning and Reasoning Isolation

To maintain UI consistency during streaming of partial messages and interleaved tool executions, LangGraphAgent implements:

- Pinned message IDs per `(lane, node)` pair [integrations/langgraph/python/ag_ui_langgraph/types.py:90-138]().
- Distinct reasoning processes tracked per lane to isolate concurrent subagent reasoning streams [integrations/langgraph/python/ag_ui_langgraph/types.py:125-131]().

This architecture allows:

- Safe concurrency of nested or parallel subagents.
- Consistent incremental rendering of reasoning text and tool call results.
- Clean recovery from mid-stream node transitions.

Sources:
- `integrations/langgraph/python/ag_ui_langgraph/types.py:90-138`

---

## 11. Stream Ordering Race Conditions and Tests

Robustness against event delivery races is ensured by:

- Ordering detection on subgraph boundary changes triggers snapshots to flush committed state [integrations/langgraph/typescript/src/subgraph-streaming.test.ts:1-12](), [integrations/langgraph/python/tests/test_subgraph_streaming.py:1-14]().
- Suppression of redundant snapshots when late messages arrive out of order [integrations/langgraph/typescript/src/abort-run-races.test.ts:1-201]().
- Validated retry logic on run aborts to support LangGraph server-assigned run IDs [integrations/langgraph/typescript/src/abort-run-races.test.ts:1-201]().

The tests simulate chunk sequences including artificial delays, message tuples, and namespace changes to verify:

- Correct pre-message snapshot emission.
- Missing or malformed event field graceful handling.
- Proper finalization with terminal `RUN_FINISHED` or `RUN_ERROR` events.
- Pinning behavior preserving message bubble identity.

Sources:
- `integrations/langgraph/typescript/src/subgraph-streaming.test.ts:1-12`
- `integrations/langgraph/python/tests/test_subgraph_streaming.py:1-14`
- `integrations/langgraph/typescript/src/abort-run-races.test.ts:1-201`

---

