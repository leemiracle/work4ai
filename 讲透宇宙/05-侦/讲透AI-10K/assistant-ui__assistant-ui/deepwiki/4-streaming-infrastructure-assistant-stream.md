<!-- source: DeepWiki mcp.deepwiki.com · repo assistant-ui/assistant-ui · page 4 Streaming Infrastructure (assistant-stream) · fetched 2026-11-19 -->

# Streaming Infrastructure (assistant-stream)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api-surface/assistant-stream.ts](api-surface/assistant-stream.ts)
- [packages/assistant-stream/CHANGELOG.md](packages/assistant-stream/CHANGELOG.md)
- [packages/assistant-stream/package.json](packages/assistant-stream/package.json)
- [packages/assistant-stream/src/core/AssistantStream.ts](packages/assistant-stream/src/core/AssistantStream.ts)
- [packages/assistant-stream/src/core/accumulators/AssistantMessageStream.test.ts](packages/assistant-stream/src/core/accumulators/AssistantMessageStream.test.ts)
- [packages/assistant-stream/src/core/accumulators/AssistantMessageStream.ts](packages/assistant-stream/src/core/accumulators/AssistantMessageStream.ts)
- [packages/assistant-stream/src/core/modules/text.ts](packages/assistant-stream/src/core/modules/text.ts)
- [packages/assistant-stream/src/core/utils/stream/AssistantTransformStream.ts](packages/assistant-stream/src/core/utils/stream/AssistantTransformStream.ts)

</details>



The `assistant-stream` package provides framework-agnostic streaming utilities for processing AI assistant responses. It sits between backend adapters (AI SDK, LangGraph, Python FastAPI) and the assistant-ui runtime, handling message accumulation, throttling, tool call lifecycle management, and wire format encoding/decoding. This package enables smooth streaming experiences by buffering chunks, managing complex multi-step tool executions, and providing resumable stream capabilities.

For runtime integration patterns that consume these streams, see [Runtime System](#3). For backend-specific message conversion before streaming, see [Backend Integration Packages](#6).

**Sources:** [packages/assistant-stream/package.json:1-13]()

---

## Package Overview

The `assistant-stream` package exports several primary entry points for both TypeScript and Python environments:

| Export Path (TS) | Purpose |
|-------------|---------|
| `.` | Core streaming infrastructure: `AssistantMessageAccumulator`, `AssistantStream`, and wire format types. [packages/assistant-stream/package.json:18-21]() |
| `./utils` | Framework-agnostic utilities: `toToolsJSONSchema`, `toGenericMessages` for converting between AI framework formats. [packages/assistant-stream/package.json:22-25]() |
| `./resumable` | Utilities for persisting and replaying in-flight streams after disconnects. [packages/assistant-stream/package.json:26-29]() |
| `./resumable/redis` | Redis adapters for resumable stream persistence using the `redis` library. [packages/assistant-stream/package.json:30-33]() |
| `./resumable/ioredis` | Redis adapters for resumable stream persistence using the `ioredis` library. [packages/assistant-stream/package.json:34-37]() |

The package manages structured content via `AssistantStreamChunk`, supporting text, reasoning, tool calls, and results. Recent updates include support for `reasoning` parts with summaries [packages/assistant-stream/CHANGELOG.md:49-49]() and `strict: false` mode for reconciling malformed stream input [packages/assistant-stream/CHANGELOG.md:63-63]().

**Sources:** [packages/assistant-stream/package.json:17-40](), [packages/assistant-stream/CHANGELOG.md:49-63]()

---

## Architecture Position in Stream Pipeline

The `assistant-stream` package is a crucial intermediary in the data flow. It processes raw stream data, decodes it into structured chunks, and accumulates these chunks into complete, renderable messages.

**Data flow through the streaming pipeline (code entities):**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
    LLM["LLM Response\n(Tokens)"]
    end

    subgraph "Code Entity Space"
    PythonRunController["RunController\n(python/assistant-stream/src/assistant_stream/create_run.py)"]
    TSDataStreamEncoder["DataStreamEncoder\n(packages/assistant-stream/src/core/serialization/data-stream/DataStream.ts)"]
    TSDataStreamDecoder["DataStreamDecoder\n(packages/assistant-stream/src/core/serialization/data-stream/DataStream.ts)"]
    TSAccumulator["AssistantMessageAccumulator\n(packages/assistant-stream/src/core/accumulators/assistant-message-accumulator.ts)"]
    Runtime["ThreadRuntime\n(@assistant-ui/react)"]
    
    LLM --> PythonRunController
    PythonRunController -->|"HTTP Stream (Wire Format)"| TSDataStreamDecoder
    TSDataStreamDecoder --> TSAccumulator
    TSAccumulator -->|"AssistantMessage"| Runtime

    subgraph "Alternative Frontend Path"
    TSAssistantStreamController["AssistantStreamController\n(packages/assistant-stream/src/core/modules/assistant-stream.ts)"]
    TSAssistantStreamController --> TSDataStreamEncoder
    TSDataStreamEncoder -->|"HTTP Stream (Wire Format)"| TSDataStreamDecoder
    end
```

**Sources:** [packages/assistant-stream/package.json:2-12](), [packages/assistant-stream/src/core/AssistantStream.ts:27-39](), [packages/assistant-stream/src/core/accumulators/AssistantMessageStream.ts:6-17]()

**Key entities and their roles:**

| Entity | Role |
|-------|------|
| `AssistantStreamController` | Imperative writer for constructing an `AssistantStream`, handling part boundaries like `appendText` or `addToolCallPart`. [api-surface/assistant-stream.ts:196-210]() |
| `AssistantMessageAccumulator` | Aggregates `AssistantStreamChunk`s into a complete `AssistantMessage`, handling part updates and `parentId` preservation. [api-surface/assistant-stream.ts:55-62]() |
| `AssistantStream` | Normalized internal stream format (`ReadableStream<AssistantStreamChunk>`) used by encoders and decoders. [packages/assistant-stream/src/core/AssistantStream.ts:11-11]() |
| `AssistantMessageStream` | Wraps a message stream, providing utilities like `unstable_result()` to await the final message state. [packages/assistant-stream/src/core/accumulators/AssistantMessageStream.ts:6-19]() |
| `AssistantTransformStream` | Base class for creating custom stream transformers that output `AssistantStreamChunk`s. [packages/assistant-stream/src/core/utils/stream/AssistantTransformStream.ts:27-30]() |

---

## Wire Format and Stream Decoding

The `assistant-stream` package defines a normalized protocol where chunks are transmitted as a stream of bytes. It provides multiple encoders and decoders to handle different wire formats.

**Protocol Mapping (DataStream serialization):**
```mermaid
graph TD
    Chunk["AssistantStreamChunk\n(packages/assistant-stream/src/core/AssistantStreamChunk.ts)"]
    TSEncoder["AssistantStreamEncoder\n(packages/assistant-stream/src/core/AssistantStream.ts)"]
    
    Chunk -- "text-delta" --> TSEncoder
    TSEncoder -- "0:{...}\n" --> WireFormat["Wire Format\n(text/plain)"]

    Chunk -- "part-start (tool-call)" --> TSEncoder
    TSEncoder -- "b:{...}\n" --> WireFormat

    Chunk -- "result" --> TSEncoder
    TSEncoder -- "a:{...}\n" --> WireFormat

    Chunk -- "update-state" --> TSEncoder
    TSEncoder -- "aui-state:{...}\n" --> WireFormat

    WireFormat --> TSDataStreamDecoder["AssistantStream.fromResponse\n(packages/assistant-stream/src/core/AssistantStream.ts)"]
    TSDataStreamDecoder --> ParsedChunk["AssistantStreamChunk\n(Parsed)"]
```

The system supports standard `PlainText`, `AssistantTransport` (for resumable streams), and `DataStream` formats. Decoders use `secure-json-parse` to prevent prototype pollution [packages/assistant-stream/package.json:59-59](). The encoder now emits a reasoning part-start frame to carry `unstable_summary` fields over the data stream [packages/assistant-stream/CHANGELOG.md:49-49]().

**Sources:** [packages/assistant-stream/src/core/AssistantStream.ts:27-56](), [packages/assistant-stream/CHANGELOG.md:49-49]()

---

## Message Accumulation and State Management

The `AssistantMessageAccumulator` maintains the state of an `AssistantMessage` as chunks arrive. It handles `text-delta` by appending to existing parts and `tool-call` by initializing `ToolCallPart` with metadata. The accumulator is designed to be resilient, featuring an opt-in `strict: false` mode to reconcile malformed stream input instead of throwing [packages/assistant-stream/CHANGELOG.md:63-63]().

For an in-depth explanation of how `AssistantMessageAccumulator` works, refer to [Message Accumulation and Throttling](#4.2).

**Sources:** [packages/assistant-stream/CHANGELOG.md:63-63](), [api-surface/assistant-stream.ts:55-62]()

---

## Tool Call Streaming

Tool calls are managed through the streaming controller. Recent fixes ensure that streamed tool arguments are preserved even when other content (like text deltas) is interleaved [packages/assistant-stream/CHANGELOG.md:47-47](). The system also isolates overlapping tool executions that reuse a `toolCallId` to prevent state leakage [packages/assistant-stream/CHANGELOG.md:21-21]().

To understand the intricacies of tool call lifecycle management, see [Tool Call Streaming](#4.3).

**Sources:** [packages/assistant-stream/CHANGELOG.md:21-21](), [packages/assistant-stream/CHANGELOG.md:47-47]()

---

## Backend Integration Utilities

Utilities provided in the `utils` export path facilitate integration with various AI frameworks. The package also includes a `resumable` stream system, which allows a `store` (like Redis or ioredis) to capture an `AssistantStream` so it can be replayed if a client reloads or disconnects.

Key utility updates:
- `toGenericMessages`: Now carries `filename` fields for file and image parts to ensure model providers receive proper context [packages/assistant-stream/CHANGELOG.md:71-73]().
- `Resumable Reader`: Now awaits cleanup during cancellation and releases readers after failures to ensure resource stability [packages/assistant-stream/CHANGELOG.md:25-25](), [packages/assistant-stream/CHANGELOG.md:57-57]().
- `Redis Store`: Prevents stale data from leaking into reacquired Redis streams [packages/assistant-stream/CHANGELOG.md:27-27]().

For details on schema conversion and Python integration, see [Backend Integration Utilities](#4.4).

**Sources:** [packages/assistant-stream/CHANGELOG.md:25-27](), [packages/assistant-stream/CHANGELOG.md:57-57](), [packages/assistant-stream/CHANGELOG.md:71-73]()

---

## Child Pages
- [Stream Protocol and Message Chunks](#4.1) — Details on `AssistantStreamChunk` types, `DataStream` serialization, and `AssistantTransport`.
- [Message Accumulation and Throttling](#4.2) — Explanation of `AssistantMessageAccumulator`, `parentId` grouping, and error reconciliation.
- [Tool Call Streaming](#4.3) — Documentation on `argsText` management, parallel execution, and lifecycle handling.
- [Backend Integration Utilities](#4.4) — Details on `toToolsJSONSchema`, `toGenericMessages`, and the resumable stream system (Redis/InMemory).

---

