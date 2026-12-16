<!-- source: DeepWiki mcp.deepwiki.com · repo openai/openai-live-console · page 5 Glossary · fetched 2026-11-24 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [server/catalog.ts](server/catalog.ts)
- [server/protocol.ts](server/protocol.ts)
- [server/session.ts](server/session.ts)
- [shared/types.ts](shared/types.ts)

</details>



## Purpose and Scope
This page defines codebase-specific terms, architectural abstractions, and operational safeguards used across the OpenAI Live Console repository. Each entry provides technical context, implementation mechanics, and exact code pointers to locate the relevant logic in the codebase.

Sources: [README.md:1-82]()

---

## Terminology Reference

### Managed by Live / Managed by app (`responses` vs `client`)
The two operating delegation modes supported by the server configuration [shared/types.ts:1](). In **Managed by Live** (`responses`), the Live model supplies context directly to the configured Responses backend [README.md:33-39] via session configuration properties [server/protocol.ts:34-52] (`mode === 'responses'`). In **Managed by app** (`client`), the client application handles delegation handoffs, constructs context, executes the tool loop, and returns results [README.md:33-39, server/protocol.ts:39-52].

Sources: [README.md:33-39](), [shared/types.ts:1-1](), [server/protocol.ts:34-52]()

### Sideband
An application-owned WebSocket connection established alongside the WebRTC transport to exchange control messages, tool events, and session telemetry with the OpenAI Live upstream service [README.md:68] and attached within the session lifecycle [server/session.ts:96-105] (`this.gateway.attach`).

Sources: [README.md:68](), [server/session.ts:96-105]()

### Gateway
The server module [server/openai.ts]() responsible for wrapping the official OpenAI SDK calls, creating Live sessions via SDP exchange, managing hangups, and providing the sideband transport adapter [server/session.ts:86-97].

Sources: [server/openai.ts:1-1](), [server/session.ts:86-97]()

### LiveSession
The primary core orchestration class (`LiveSession`) defined in [server/session.ts:27-73] that manages a single active session's state, upstream identifier, WebRTC/sideband links, event history, timers, usage accounting, and termination paths.

Sources: [server/session.ts:27-73]()

### TranscriptLedger
A bounded transcript ledger class (`TranscriptLedger`) defined in [server/protocol.ts:116-135] that maintains deduplicated fragments of user and assistant utterances, enforcing limits on history length and character count to construct LLM context windows.

Sources: [server/protocol.ts:116-135]()

### ConsoleEvent
A discriminated union type (`ConsoleEvent`) defined in [shared/types.ts:13-44] representing normalized, sanitized events emitted by the server and rendered by the frontend UI (including `ready`, `transcript`, `delegation`, `tool`, `backend_text`, `usage`, `closing`, `closed`, and `error`).

Sources: [shared/types.ts:13-44]()

### Phase
The high-level UI and connection state machine phase (`Phase`) defined in [shared/types.ts:2] (`'idle' | 'connecting' | 'live' | 'closing' | 'closed' | 'incomplete' | 'error'`).

Sources: [shared/types.ts:2-2]()

### Mode
The configuration mode type (`Mode`) defined in [shared/types.ts:1] specifying whether backend delegation is handled via Responses or client protocol (`'responses' | 'client'`).

Sources: [shared/types.ts:1-1]()

### Owner / CSRF Cookie
A local security cookie mechanism [README.md:74] paired with CSRF verification tokens [shared/types.ts:6] to bind session ownership to a specific browser context and protect local HTTP endpoints from cross-site request forgery.

Sources: [README.md:74](), [shared/types.ts:6-6]()

### Delegation
The execution state where the model hands off an informational request or tool query to either the Responses backend or client application [README.md:33-40], tracked as a distinct event type [shared/types.ts:23].

Sources: [README.md:33-40](), [shared/types.ts:23-23]()

### Tool Round
A bounded iteration step within a delegation lifecycle [server/session.ts:21] (`MAX_TOOL_ROUNDS = 3`) restricting how many sequential tool calls can be chained during a single user turn.

Sources: [server/session.ts:21-21]()

### Responses backend
The configured OpenAI model (e.g., `gpt-5.4-mini`) invoked via the OpenAI Responses API [README.md:49, server/protocol.ts:42-50] with `store: false` to execute read-only tool calls.

Sources: [README.md:49](), [server/protocol.ts:42-50]()

### Fictional sample catalog
The static dataset and tool definition collection defined in [server/catalog.ts:5-62] containing three fictional backpacks (`sample-backpack-a`, `sample-backpack-b`, `sample-backpack-c`) and read-only tools (`search_catalog`, `get_product`).

Sources: [server/catalog.ts:5-62]()

### Session duration guard
A time-based safety limit (`MAX_SESSION_SECONDS`, default 180s, configurable between 30 and 600s) enforced by a timeout timer inside `LiveSession` to prevent runaway sessions [README.md:50,55, server/session.ts:120-123].

Sources: [README.md:50-55](), [server/session.ts:120-123]()

### SampleError
A custom error class (`SampleError`) used throughout the server implementation (referenced in [server/session.ts:7]) to throw structured HTTP status codes and error codes for operational rejection.

Sources: [server/session.ts:7-7]()

### PublicError
A helper function generating a safe, sanitized `ConsoleEvent` error object [server/session.ts:101] suitable for broadcasting to the browser client without exposing raw internal stack traces.

Sources: [server/session.ts:101-101]()

### WireEvent
A generic raw event record type (`WireEvent`) defined in [server/protocol.ts:5] used for formatting payloads transmitted over the sideband WebSocket.

Sources: [server/protocol.ts:5-5]()

### Loopback guard
A security check ensuring that the server strictly binds to `127.0.0.1` and rejects requests with mismatched Host or Origin headers [README.md:25,51,74].

Sources: [README.md:25-74]()

### Doctor
A diagnostic script (`npm run doctor`, implemented in `scripts/doctor.ts`) that verifies environment variables, API key validity, and model metadata access without performing audio inference calls [README.md:21,31].

Sources: [README.md:21-31]()

---

## System to Code Architecture Maps

### Natural Language to Code Mapping: Infrastructure & Session
The following diagram bridges natural language architectural concepts to their precise code entities within the server and protocol packages.

```mermaid
graph TD
    subgraph Natural_Language_Space
        NL_Gateway["OpenAI Gateway"]
        NL_Sideband["Sideband Adapter"]
        NL_Session["Live Session Manager"]
        NL_Mode["Delegation Mode"]
    end

    subgraph Code_Entity_Space
        CE_Gateway["server/openai.ts: Gateway class"]
        CE_Sideband["server/openai.ts: Sideband WebSocket"]
        CE_LiveSession["server/session.ts: LiveSession"]
        CE_Mode["shared/types.ts: Mode"]
    end

    NL_Gateway --> CE_Gateway
    NL_Sideband --> CE_Sideband
    NL_Session --> CE_LiveSession
    NL_Mode --> CE_Mode
```

Sources: [server/openai.ts:1-1](), [server/session.ts:27-73](), [shared/types.ts:1-1]()

### Natural Language to Code Mapping: Protocol, Tools, and Safety
The following diagram maps execution semantics, data ledgers, safety guards, and catalog definitions to their underlying code implementations.

```mermaid
graph TD
    subgraph Natural_Language_Space
        NL_Catalog["Fictional Sample Catalog"]
        NL_Ledger["Transcript Ledger"]
        NL_Guard["Session Duration Guard"]
        NL_Error["Sample Error & Public Error"]
    end

    subgraph Code_Entity_Space
        CE_Catalog["server/catalog.ts: products & executeTool"]
        CE_Ledger["server/protocol.ts: TranscriptLedger"]
        CE_Guard["server/session.ts: setTimeout lifetime guard"]
        CE_Error["server/errors.ts & server/session.ts: SampleError"]
    end

    NL_Catalog --> CE_Catalog
    NL_Ledger --> CE_Ledger
    NL_Guard --> CE_Guard
    NL_Error --> CE_Error
```

Sources: [server/catalog.ts:5-108](), [server/protocol.ts:116-135](), [server/session.ts:120-123]()