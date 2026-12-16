<!-- source: DeepWiki mcp.deepwiki.com · repo amosblomqvist/learnharness · page 2 Server & Turn Engine · fetched 2026-11-13 -->

# Server & Turn Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/contracts/jobs.ts](src/core/contracts/jobs.ts)
- [src/core/index.ts](src/core/index.ts)
- [src/server/chat-handler.ts](src/server/chat-handler.ts)
- [src/server/index.ts](src/server/index.ts)
- [src/server/jobs.ts](src/server/jobs.ts)
- [tests/chat-flow.test.ts](tests/chat-flow.test.ts)
- [tests/jobs.test.ts](tests/jobs.test.ts)
- [tests/malformed-question-recovery.test.ts](tests/malformed-question-recovery.test.ts)

</details>



The server layer serves as the orchestration backbone of LearnHarness, managing turn composition, background sub-agent execution, streaming event channels, and durable session state. Built as a framework-free foundation around plain `Request` and `Response` objects (`[src/server/chat-handler.ts:69-74]()`), the server tier ensures that chat turns, extraction jobs, and asynchronous wake pipelines share a single source of truth for write-ahead persistence and liveness gating.

As a parent architectural overview, this page introduces the major sub-systems of the server layer. For detailed breakdowns, refer to the corresponding child pages:
- Chat Turn Pipeline: [Chat Turn Pipeline](#2.1)
- Background Jobs & Wake Pipeline: [Background Jobs & Wake Pipeline](#2.2)
- Streaming & Events: [Streaming & Events](#2.3)
- HTTP API Routes: [HTTP API Routes](#2.4)
- Compaction & Session Persistence: [Compaction & Session Persistence](#2.5)

---

### Diagram: Server Layer Orchestration & Entry Points

```mermaid
graph TD
    ClientReq["Client HTTP Request"] -->|POST /api/chat| HandleChat["handleChatRequest src/server/chat-handler.ts:73"]
    JobDone["Subagent Job Completion"] -->|deliverJobResult| WakePipe["deliverJobResult src/server/jobs.ts:7"]
    
    HandleChat --> TurnComp["Turn Composition Root"]
    WakePipe -->|Live Agent Active| LiveSteer["agent.steer src/server/jobs.ts:121"]
    WakePipe -->|Idle State| IdleWake["TurnRunner src/server/jobs.ts:81"]
    
    IdleWake --> HandleChat
    TurnComp --> Persist["persistTurn src/server/turn-service.ts:49"]
    TurnComp --> Stream["runPiTurn src/server/pi/ui-stream.ts:30"]
    
    Persist --> ChatStore["chatStore src/store/chats.ts"]
    
    subgraph "Code Entity Space"
        HandleChat
        TurnComp
        Persist
        WakePipe
    end
```
Sources: `[src/server/chat-handler.ts:69-142](), [src/server/jobs.ts:7-81](), [src/server/turn-service.ts:49-49]()`

---

## 2.1. Chat Turn Pipeline

The chat turn pipeline acts as the single composition root for processing user inputs, tool responses, and wake pipeline steers. When an endpoint receives a request, `handleChatRequest` validates the body, verifies key presence and model configuration gates, initializes liveness tracking, and invokes the model turn runner (`[src/server/chat-handler.ts:73-85](), [src/server/chat-handler.ts:45-46]()`). 

State persistence is handled write-ahead style via `persistTurn`, which stamps identifiers, filters temporary loop artifacts, and records plan blocks before streaming SSE updates to clients (`[src/server/chat-handler.ts:49](), [src/server/turn-service.ts:49-49]()`). 

For full technical specifications on BYOK gates, compaction checks, parallel questions, and turn liveness, see [Chat Turn Pipeline](#2.1).

Sources: `[src/server/chat-handler.ts:45-85](), [src/server/turn-service.ts:49-49]()`

---

## 2.2. Background Jobs & Wake Pipeline

Asynchronous sub-agents (such as researcher, PDF reader, visual maker, and demo builder tools) execute out-of-band via background jobs managed by `createJobRunner` and tracked in `jobStore` (`[src/server/chat-handler.ts:97](), [tests/jobs.test.ts:71]()`). Upon completion, results enter the wake pipeline through `deliverJobResult` (`[src/server/jobs.ts:7-39](), [tests/jobs.test.ts:54]()`).

The wake pipeline intelligently dispatches results depending on agent state: if an agent turn is actively streaming, markers inject directly into the live steering queue (`agent.steer`). Otherwise, it waits for an idle state and triggers a server-side wake turn (`TurnRunner`), ensuring robust crash recovery via `recoverStaleJobs` (`[src/server/jobs.ts:58](), [tests/jobs.test.ts:58]()`).

For deeper coverage of job lifecycles, abort handling, and observability feeds, see [Background Jobs & Wake Pipeline](#2.2).

Sources: `[src/server/chat-handler.ts:97-118](), [src/server/jobs.ts:7-121](), [tests/jobs.test.ts:54-72]()`

---

## 2.3. Streaming & Events

Real-time client communication relies on Server-Sent Events (SSE) and an event bus architecture (`[src/core/events.ts:28-31]()`). The server streams turn progression, model tokens, and tool states using `runPiTurn` (`[src/server/index.ts:48]()`), while event channels broadcast system notifications, job status updates, and graph modifications across connected browser sessions.

For client reattachment mechanics and event stream schemas, see [Streaming & Events](#2.3).

Sources: `[src/core/events.ts:28-31](), [src/server/index.ts:48]()`

---

## 2.4. HTTP API Routes

The Next.js route handlers under `app/api/` expose a clean HTTP surface for the client shell and external tooling (such as the Python skill harness). Routers encapsulate operations across chats, knowledge graph graphs, settings, cryptographic model keys, models, speech-to-text (STT), search, background jobs, and global event streams.

For the complete route catalogue and request/response specifications, see [HTTP API Routes](#2.4).

Sources: `[src/server/index.ts:1-57]()`

---

## 2.5. Compaction & Session Persistence

To maintain optimal context windows during long-running pedagogical sessions, the server executes transcript compaction via `ensureCompacted` and `kickCompaction` (`[src/server/chat-handler.ts:52]()`). Session records are persistently serialized as structured JSON records within the designated data directory (`LH_DATA_DIR`), supporting native message views and markdown document exports (`[src/core/index.ts:88-91]()`).

For compaction thresholds, JSON record layouts, and export logic, see [Compaction & Session Persistence](#2.5).

Sources: `[src/server/chat-handler.ts:52-52](), [src/core/index.ts:88-91]()`

---

### Diagram: Background Job Delivery & Wake Routing

```mermaid
graph TD
    JobRunner["Job Execution Engine src/agent/subagents/runner.ts"] -->|Task Finished| Deliver["deliverJobResult src/server/jobs.ts:7"]
    
    Deliver --> CheckLive{"Is Agent Live?"}
    
    CheckLive -->|Yes| LiveQueue["agent.steer Queue src/server/jobs.ts:121"]
    CheckLive -->|No| IdleWait["Wait For Idle / Dangling Check src/server/jobs.ts:69"]
    
    LiveQueue --> PollBoundary["Injected at Turn Boundary"]
    IdleWait --> WakeTurn["Trigger Idle Wake Turn src/server/jobs.ts:81"]
    
    WakeTurn --> ChatHandler["handleChatRequest src/server/chat-handler.ts:73"]

    subgraph "Code Entity Space"
        Deliver
        LiveQueue
        WakeTurn
        ChatHandler
    end
```
Sources: `[src/server/jobs.ts:7-121](), [src/server/chat-handler.ts:73-73]()`

---

