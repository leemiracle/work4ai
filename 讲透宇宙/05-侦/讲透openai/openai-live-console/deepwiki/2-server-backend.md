<!-- source: DeepWiki mcp.deepwiki.com · repo openai/openai-live-console · page 2 Server Backend · fetched 2026-11-24 -->

# Server Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [server/config.ts](server/config.ts)
- [server/index.ts](server/index.ts)

</details>



The server backend is a local-only Node.js service running on loopback (`127.0.0.1`), responsible for hosting the frontend application, managing secure WebRTC and WebSocket signaling with OpenAI's `gpt-live-1` and Responses backends, enforcing local ownership constraints, and orchestrating tool execution and session lifecycles.

For details on configuration loading, environment validation, and default settings, see [OpenAI Gateway and Sideband](#2.3).

```mermaid
graph TD
    Client["Browser Client"] -->|"HTTP/WS Requests"| HttpApp["createHttpApp() in server/http.ts"]
    HttpApp -->|"Config & Settings"| Config["settingsFromEnv() in server/config.ts"]
    HttpApp -->|"Session Lifecycle"| LiveSession["LiveSession in server/session.ts"]
    LiveSession -->|"Protocol Framing"| Protocol["TranscriptLedger in server/protocol.ts"]
    LiveSession -->|"Tool Catalog"| Catalog["search_catalog() in server/catalog.ts"]
    LiveSession -->|"OpenAI SDK / WebRTC"| Gateway["createGateway() in server/openai.ts"]
```
Sources: [server/index.ts:6-17](), [server/config.ts:9-31](), [server/http.ts](), [server/session.ts](), [server/openai.ts]()

---

## HTTP/WebSocket Layer and Local Security

The HTTP and WebSocket entrypoints handle local routing, loopback binding restrictions, strict Host and Origin validation, session cookies, CSRF protection, and body size limits. The server binds exclusively to `127.0.0.1` to prevent external network exposure.

For detailed documentation on route handlers, session ownership models, body size limits, rate limiting, and graceful shutdown behavior, see [HTTP/WebSocket Layer and Local Security](#2.1).

Sources: [server/index.ts:8-103](), [server/config.ts:21-22]()

---

## Session Orchestration

Active sessions are managed through the `LiveSession` state container, which handles event deduplication, tool-call bookkeeping, heartbeats, lifetime timeout guards, and usage accounting. It enforces strict limits such as `MAX_DELEGATIONS`, `MAX_TOOL_CALLS`, and `MAX_TOOL_ROUNDS`.

For comprehensive details on session state fields, stop/finish paths, and operational limits, see [Session Orchestration (server/session.ts)](#2.2).

### Protocol and Event Wire Format

Protocol message construction, session configuration payloads, `BACKEND_INSTRUCTIONS`, the `TranscriptLedger`, bounded function outputs, and commentary appends are handled by protocol framing utilities.

For implementation details on wire event formatting and record helpers, see [Protocol and Event Wire Format](#2.2.1).

Sources: [server/session.ts](), [server/protocol.ts]()

### Catalog and Tool Execution

The server implements a fictional product catalog containing read-only tools (`search_catalog`, `get_product`). It enforces strict argument validation, payload size limits, and a read-only permission model.

For full descriptions of tool definitions and argument validation logic, see [Catalog and Tool Execution](#2.2.2).

Sources: [server/catalog.ts]()

```mermaid
graph TD
    Session["LiveSession in server/session.ts"] -->|"Builds Payload"| Protocol["TranscriptLedger in server/protocol.ts"]
    Protocol -->|"Validates Arguments"| Catalog["search_catalog() in server/catalog.ts"]
    Catalog -->|"Returns Bounded Result"| Session
```
Sources: [server/session.ts](), [server/protocol.ts](), [server/catalog.ts]()

---

## OpenAI Gateway and Sideband

The OpenAI gateway encapsulates the official SDK wrappers, Live session creation and termination, sideband WebSocket adapters, and Responses backend calls configured with `store:false`.

For deep dives into SDK wrapping, sideband communication, and settings validation via `settingsFromEnv()`, see [OpenAI Gateway and Sideband](#2.3).

Sources: [server/openai.ts:1-35](), [server/config.ts:1-31]()

---

