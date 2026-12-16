<!-- source: DeepWiki mcp.deepwiki.com · repo openai/openai-live-console · extra page Protocol and Event Wire Format · fetched 2026-11-24 -->

# Protocol and Event Wire Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/protocol.ts](server/protocol.ts)
- [shared/types.ts](shared/types.ts)

</details>



## Purpose and Scope
This page details the protocol framing and wire format utilities defined in `server/protocol.ts`. It covers session configuration payloads, system instructions (`FRONTEND_INSTRUCTIONS` and `BACKEND_INSTRUCTIONS`), the `TranscriptLedger` for tracking conversations, bounded function output constraints, commentary chunking appends, and foundational `WireEvent` record helpers.

Sources: `server/protocol.ts:1-135]()`, `shared/types.ts:1-53]()`

---

## Session Configuration and Constants
The module establishes core model constants and instruction templates that dictate how the voice model and backend interpret conversations [server/protocol.ts:11-24](). 

- `MODEL`: Fixed to `'gpt-live-1'` [server/protocol.ts:11]().
- `FRONTEND_INSTRUCTIONS`: Directs the voice model to act as a friendly catalog guide, keeping replies brief and delegating product queries to the backend [server/protocol.ts:14-18]().
- `BACKEND_INSTRUCTIONS`: Directs the backend model to use read-only tools strictly for product facts and prices without executing purchases [server/protocol.ts:19-24]().

The `sessionConfiguration(mode, backendModel)` function constructs the initial setup payload sent to the OpenAI Live API, toggling delegation strategies between `responses` and `client` modes [server/protocol.ts:34-60]().

```mermaid
graph TD
    subcode["Natural_Language_Space"]
    nc1["UserVoiceQuery"] --> nc2["FRONTEND_INSTRUCTIONS"]
    nc2 --> nc3["BACKEND_INSTRUCTIONS"]

    subcode2["Code_Entity_Space"]
    ce1["sessionConfiguration"] --> ce2["MODEL:gpt-live-1"]
    ce1 --> ce3["delegation:responses"]
    ce3 --> ce4["toolDefinitions"]

    nc2 -.-> ce2
    nc3 -.-> ce4

    classDef default stroke:#000,fill:#fff;
```
Sources: `server/protocol.ts:11-60]()`

---

## Wire Events and Record Helpers
To maintain type safety and consistency across WebSocket and DataChannel transmissions, `server/protocol.ts` provides structural helpers:

- `WireEvent`: Represents an arbitrary object intersecting with a mandatory `type` string property [server/protocol.ts:5]().
- `record(value)`: Safely casts unknown values into standard `Record<string, unknown>` dictionaries, falling back to empty objects for arrays or primitives [server/protocol.ts:26-30]().
- `event(type, fields)`: Instantiates a `WireEvent` injected with a unique `event_id` prefixed by `event_` via `randomUUID()` [server/protocol.ts:31-33]().

Sources: `server/protocol.ts:5-33]()`

---

## Bounded Function Outputs
Tool outputs returned by catalog queries are strictly bounded to prevent buffer overflows over the WebSocket connection. The system enforces limits via `MAX_TOOL_BATCH_BYTES` (30 KiB) and `MAX_TOOL_BATCH_ITEMS` (128 items) [server/protocol.ts:12-13]().

The `boundFunctionOutputs(outputs)` function evaluates a batch of `FunctionOutput` objects [server/protocol.ts:64-96](). If the total serialized byte length exceeds `MAX_TOOL_BATCH_BYTES`, it iteratively truncates individual output strings using a binary search approach, appending a truncation warning message (`[Result truncated to fit the tool-result buffer.]`) while ensuring metadata boundaries are respected [server/protocol.ts:64-96]().

```mermaid
graph TD
    A["boundFunctionOutputs"] --> B{"Length > MAX_TOOL_BATCH_ITEMS?"}
    B -- Yes --> C["Throw Error: Too many tool outputs"]
    B -- No --> D{"ByteLength <= MAX_TOOL_BATCH_BYTES?"}
    D -- Yes --> E["Return outputs unmodified"]
    D -- No --> F["Binary search character slicing"]
    F --> G["Append truncation suffix"]
    G --> H["Return bounded outputs"]

    classDef default stroke:#000,fill:#fff;
```
Sources: `server/protocol.ts:6-10](), server/protocol.ts:12-13](), server/protocol.ts:64-96]()`

---

## Commentary Appends
When the assistant generates commentary during delegations, text is sliced into manageable segments using `commentaryAppends(delegationId, text)` [server/protocol.ts:98-114](). 

Each resulting chunk is constrained to a conservative bound of 400 UTF-8 bytes to fit token limits and emitted as individual `session.commentary.append` wire events [server/protocol.ts:98-114]().

Sources: `server/protocol.ts:98-114]()`

---

## TranscriptLedger
The `TranscriptLedger` class records conversation fragments (user and assistant spoken text with timestamps) to maintain short-term context [server/protocol.ts:116-135]().

### Key Methods and Properties
- `fragments`: Internal array storing fragment records (`id`, `role`, `text`, `startMs`) [server/protocol.ts:117]()
- `seen`: A `Set<string>` used to deduplicate incoming fragments by ID [server/protocol.ts:118]()
- `add(id, role, text, startMs)`: Appends a fragment if valid and unseen, purging older entries if the fragment count exceeds 256 or accumulated text length exceeds 12,000 characters [server/protocol.ts:119-128]()
- `context()`: Sorts active fragments chronologically by timestamp and serializes them into a formatted transcript string [server/protocol.ts:129-134]()

```mermaid
graph TD
    subcode["Natural_Language_Space"]
    nl1["SpokenUtterance"] --> nl2["TranscriptFragment"]

    subcode2["Code_Entity_Space"]
    ce1["TranscriptLedger.add"] --> ce2["seen:Set<string>"]
    ce1 --> ce3["fragments:Array"]
    ce3 --> ce4["TranscriptLedger.context"]

    nl2 -.-> ce1

    classDef default stroke:#000,fill:#fff;
```
Sources: `server/protocol.ts:116-135]()`

---

