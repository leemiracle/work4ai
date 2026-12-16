<!-- source: DeepWiki mcp.deepwiki.com · repo vercel/eve · extra page The Default HTTP API (eveChannel) & Client SDK · fetched 2026-11-13 -->

# The Default HTTP API (eveChannel) & Client SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agent-config.md](docs/agent-config.md)
- [docs/channels/custom.mdx](docs/channels/custom.mdx)
- [docs/channels/eve.mdx](docs/channels/eve.mdx)
- [docs/concepts/sessions-runs-and-streaming.md](docs/concepts/sessions-runs-and-streaming.md)
- [docs/guides/client/continuations.mdx](docs/guides/client/continuations.mdx)
- [docs/guides/client/output-schema.mdx](docs/guides/client/output-schema.mdx)
- [docs/guides/client/overview.mdx](docs/guides/client/overview.mdx)
- [docs/guides/client/streaming.mdx](docs/guides/client/streaming.mdx)
- [docs/guides/frontend/overview.mdx](docs/guides/frontend/overview.mdx)
- [packages/eve/src/cli/dev/tui/remote-connection-probe.ts](packages/eve/src/cli/dev/tui/remote-connection-probe.ts)
- [packages/eve/src/cli/dev/tui/remote-connection.test.ts](packages/eve/src/cli/dev/tui/remote-connection.test.ts)
- [packages/eve/src/cli/dev/tui/target.ts](packages/eve/src/cli/dev/tui/target.ts)
- [packages/eve/src/client/agent-info-schema.ts](packages/eve/src/client/agent-info-schema.ts)
- [packages/eve/src/client/client-error.test.ts](packages/eve/src/client/client-error.test.ts)
- [packages/eve/src/client/client-error.ts](packages/eve/src/client/client-error.ts)
- [packages/eve/src/client/client.test.ts](packages/eve/src/client/client.test.ts)
- [packages/eve/src/client/client.ts](packages/eve/src/client/client.ts)
- [packages/eve/src/client/index.ts](packages/eve/src/client/index.ts)
- [packages/eve/src/client/message-action-parts.ts](packages/eve/src/client/message-action-parts.ts)
- [packages/eve/src/client/message-reducer-types.ts](packages/eve/src/client/message-reducer-types.ts)
- [packages/eve/src/client/message-reducer.test.ts](packages/eve/src/client/message-reducer.test.ts)
- [packages/eve/src/client/message-reducer.ts](packages/eve/src/client/message-reducer.ts)
- [packages/eve/src/client/ndjson.ts](packages/eve/src/client/ndjson.ts)
- [packages/eve/src/client/open-stream.test.ts](packages/eve/src/client/open-stream.test.ts)
- [packages/eve/src/client/open-stream.ts](packages/eve/src/client/open-stream.ts)
- [packages/eve/src/client/session.test.ts](packages/eve/src/client/session.test.ts)
- [packages/eve/src/client/session.ts](packages/eve/src/client/session.ts)
- [packages/eve/src/client/types.ts](packages/eve/src/client/types.ts)
- [packages/eve/src/compiler/normalize-memory.ts](packages/eve/src/compiler/normalize-memory.ts)
- [packages/eve/src/context/memory-tools.ts](packages/eve/src/context/memory-tools.ts)
- [packages/eve/src/eve-channel/index.ts](packages/eve/src/eve-channel/index.ts)
- [packages/eve/src/eve-channel/request.stream.test.ts](packages/eve/src/eve-channel/request.stream.test.ts)
- [packages/eve/src/eve-channel/request.ts](packages/eve/src/eve-channel/request.ts)
- [packages/eve/src/harness/emission-state.ts](packages/eve/src/harness/emission-state.ts)
- [packages/eve/src/internal/authored-definition/memory.ts](packages/eve/src/internal/authored-definition/memory.ts)
- [packages/eve/src/internal/nitro/routes/agent-info/build-agent-info-response.test.ts](packages/eve/src/internal/nitro/routes/agent-info/build-agent-info-response.test.ts)
- [packages/eve/src/internal/nitro/routes/agent-info/build-agent-info-response.ts](packages/eve/src/internal/nitro/routes/agent-info/build-agent-info-response.ts)
- [packages/eve/src/internal/nitro/routes/channel-dispatch.test.ts](packages/eve/src/internal/nitro/routes/channel-dispatch.test.ts)
- [packages/eve/src/internal/nitro/routes/channel-dispatch.ts](packages/eve/src/internal/nitro/routes/channel-dispatch.ts)
- [packages/eve/src/internal/nitro/routes/channel-request-instrumentation.ts](packages/eve/src/internal/nitro/routes/channel-request-instrumentation.ts)
- [packages/eve/src/protocol/message.test.ts](packages/eve/src/protocol/message.test.ts)
- [packages/eve/src/protocol/message.ts](packages/eve/src/protocol/message.ts)
- [packages/eve/src/public/channels/eve.test.ts](packages/eve/src/public/channels/eve.test.ts)
- [packages/eve/src/public/channels/eve.ts](packages/eve/src/public/channels/eve.ts)
- [packages/eve/src/public/memory/index.test.ts](packages/eve/src/public/memory/index.test.ts)
- [packages/eve/src/public/memory/index.ts](packages/eve/src/public/memory/index.ts)
- [packages/eve/src/react/use-eve-agent.test.ts](packages/eve/src/react/use-eve-agent.test.ts)
- [packages/eve/src/runtime/resolve-memory.ts](packages/eve/src/runtime/resolve-memory.ts)
- [packages/eve/src/services/dev-client/client-options.test.ts](packages/eve/src/services/dev-client/client-options.test.ts)
- [packages/eve/src/services/dev-client/client-options.ts](packages/eve/src/services/dev-client/client-options.ts)
- [packages/eve/src/services/dev-client/vercel-auth-error.test.ts](packages/eve/src/services/dev-client/vercel-auth-error.test.ts)
- [packages/eve/src/services/dev-client/vercel-auth-error.ts](packages/eve/src/services/dev-client/vercel-auth-error.ts)
- [packages/eve/src/setup/verified-remote-client.test.ts](packages/eve/src/setup/verified-remote-client.test.ts)
- [packages/eve/src/setup/verified-remote-client.ts](packages/eve/src/setup/verified-remote-client.ts)
- [research/first-class-memory.md](research/first-class-memory.md)
- [research/leased-session-stream-responses.md](research/leased-session-stream-responses.md)

</details>



The purpose of this page is to document the framework's default HTTP API surface (`eveChannel`), the underlying `/eve/v1/*` routes, durable session management operations, the NDJSON streaming protocol, the TypeScript client SDK (`ClientSession`, `open-stream`), and frontend bindings via `useEveAgent`.

Sources: [docs/channels/eve.mdx:1-10](), [docs/concepts/sessions-runs-and-streaming.md:1-7]()

---

## 1. The `/eve/v1/*` Route Surface

Every running Eve application exposes a standard HTTP API route surface. When `agent/channels/eve.ts` is omitted, the framework automatically supplies the default `eveChannel()` implementation [docs/channels/eve.mdx:6-10]().

The route surface comprises health checks, agent inspection, session initialization, follow-ups, and session control actions:

| Route Path | Method | Purpose |
| :--- | :--- | :--- |
| `/eve/v1/health` | `GET` | Verifies whether the application service is reachable and ready [docs/channels/eve.mdx:25-37]() |
| `/eve/v1/info` | `GET` | Inspects agent manifest and configuration metadata [docs/channels/eve.mdx:26-37]() |
| `/eve/v1/session` | `POST` | Creates a durable session and submits the initial turn [docs/channels/eve.mdx:27-41]() |
| `/eve/v1/session/:sessionId` | `POST` | Submits a follow-up message or resolves pending HITL inputs [docs/channels/eve.mdx:28-79]() |
| `/eve/v1/session/:sessionId/cancel` | `POST` | Requests cooperative cancellation of the active turn and/or background tasks [docs/channels/eve.mdx:29-96]() |
| `/eve/v1/session/:sessionId/clear` | `POST` | Removes model-message history while keeping durable metadata [docs/channels/eve.mdx:30-102]() |
| `/eve/v1/session/:sessionId/compact` | `POST` | Triggers context-window compaction and summarization [docs/channels/eve.mdx:31-106]() |
| `/eve/v1/session/:sessionId/reset` | `POST` | Terminally retires the session ID [docs/channels/eve.mdx:32-108]() |
| `/eve/v1/session/:sessionId/stream` | `GET` | Streams event updates as newline-delimited JSON (NDJSON) [docs/channels/eve.mdx:33-92]() |

Sources: [docs/channels/eve.mdx:21-34](), [packages/eve/src/protocol/message.ts:24-30]()

---

## 2. Session Lifecycle & Durable Operations

Sessions are identified by a durable `sessionId` returned by Workflow upon creation. The API enforces strict ID-addressed operations [docs/concepts/sessions-runs-and-streaming.md:10-18]().

### Diagram: Session Lifecycle Request Routing
```mermaid
graph TD
    Client["ClientSDK"] -->| "POST /eve/v1/session" | CreateRoute["eveChannel Create Route"]
    CreateRoute -->| "Workflow.createRun" | WorkflowEngine["Durable Workflow Engine"]
    WorkflowEngine -->| "Returns wrun_ID" | Client
    Client -->| "POST /eve/v1/session/:sessionId" | FollowUpRoute["eveChannel Continue Route"]
    FollowUpRoute -->| "ClientSession.send()" | Harness["Agent Harness"]
    Client -->| "GET /eve/v1/session/:sessionId/stream" | StreamRoute["NDJSON Streamer"]
```
Sources: [docs/concepts/sessions-runs-and-streaming.md:34-52](), [packages/eve/src/client/session.ts:56-141]()

Session states and controls such as `cancel`, `clear`, `compact`, and `reset` map directly to internal session handle methods [packages/eve/src/client/session.ts:143-176](). Follow-up payloads support either text messages or `inputResponses` to resolve pending human-in-the-loop (HITL) requests [docs/channels/eve.mdx:72-79](), [packages/eve/src/protocol/message.ts:158-170]().

Sources: [docs/channels/eve.mdx:39-88](), [packages/eve/src/client/session.ts:95-176]()

---

## 3. NDJSON Streaming & Resumption

The event stream endpoint (`GET /eve/v1/session/:sessionId/stream`) emits newline-delimited JSON (NDJSON) [docs/concepts/sessions-runs-and-streaming.md:53-86](). 

### Stream Headers and Versioning
The stream specifies `application/x-ndjson; charset=utf-8` [packages/eve/src/protocol/message.ts:28]() and includes version and tail index markers:
- `x-eve-stream-version`: Validates stream protocol version compatibility (e.g., `"25"`) [packages/eve/src/protocol/message.ts:27-30](), [docs/guides/client/streaming.mdx:98-99]().
- `x-eve-stream-tail-index`: Reports the absolute durable tail index [packages/eve/src/protocol/message.ts:26](), [packages/client/session.test.ts:95]().

### Diagram: Stream Reconnection Flow
```mermaid
graph TD
    Start["followStreamIterable()"] --> Open["openStreamBody()"]
    Open --> Read["readNdjsonStream()"]
    Read -->| "Stream Disconnect / Idle Timeout" | CheckRetry{"retryableErrorStatuses?"}
    CheckRetry -->| "Yes" | Backoff["Exponential Backoff Delay"]
    Backoff --> Open
    CheckRetry -->| "No" | Throw["Throw ClientError"]
```
Sources: [packages/eve/src/client/open-stream.ts:119-190](), [docs/guides/client/streaming.mdx:2-4]()

Sources: [docs/concepts/sessions-runs-and-streaming.md:53-86](), [packages/eve/src/client/open-stream.ts:119-190]()

---

## 4. TypeScript Client SDK

The TypeScript client provides structured APIs for interacting with sessions without managing raw HTTP requests manually.

### Core Client Classes
- `Client`: Initializes connection options, host configuration, and header resolution policies.
- `ClientSession`: Fixed ID-addressable session handle wrapping `send()`, `respond()`, `cancel()`, `clear()`, `compact()`, `reset()`, and `stream()` [packages/eve/src/client/session.ts:45-186]().
- `MessageResponse`: Represents an in-flight or completed turn response, exposing `.result()` aggregation and async iteration over live events [docs/guides/client/streaming.mdx:6-20]().
- `ClientError`: Structured error carrying HTTP status codes, error codes (e.g., `session_not_active`), and response bodies [docs/channels/eve.mdx:85-88](), [packages/eve/src/client/client-error.ts:1-30]().

Sources: [packages/eve/src/client/session.ts:45-186](), [docs/guides/client/streaming.mdx:6-52]()

---

## 5. Message Reducer & State Projection

The client SDK includes a message reducer that translates low-level delta events (`message.appended`, `reasoning.appended`, `action.input.appended`) into coherent, render-ready `EveMessage[]` structures [docs/guides/frontend/overview.mdx:71-88](), [packages/eve/src/client/message-reducer.ts:1-50]().

Incremental text deltas are accumulated automatically, while completed events (`message.completed`, `actions.requested`, `action.result`) finalize structural blocks [docs/guides/client/streaming.mdx:82-84]().

Sources: [docs/guides/client/streaming.mdx:82-97](), [packages/eve/src/client/message-reducer.ts:1-50]()

---

## 6. Frontend Bindings (`useEveAgent`)

Framework bindings like `useEveAgent()` (available in `eve/react`, Vue, and Svelte packages) expose state management, streaming, and composer status to UI components [docs/guides/frontend/overview.mdx:6-16]().

### Returned UI State
| Field | Type / Description |
| :--- | :--- |
| `data` | Projected UI state containing `messages` [docs/guides/frontend/overview.mdx:73-75]() |
| `status` | `"ready"`, `"resuming"`, `"submitted"`, `"streaming"`, or `"error"` [docs/guides/frontend/overview.mdx:76]() |
| `error` | Last thrown `Error`, if any [docs/guides/frontend/overview.mdx:77]() |
| `events` | Raw stream event log for the active session [docs/guides/frontend/overview.mdx:78]() |
| `session` | Serializable fixed session cursor (`sessionId`, `streamIndex`) [docs/guides/frontend/overview.mdx:79]() |
| `send` | Function to send text or multi-part message payloads [docs/guides/frontend/overview.mdx:80]() |
| `respond` | Function to answer pending HITL requests [docs/guides/frontend/overview.mdx:81]() |

Sources: [docs/guides/frontend/overview.mdx:71-85]()

---

