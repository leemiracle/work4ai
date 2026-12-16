<!-- source: DeepWiki mcp.deepwiki.com · repo kingcharleslzy-ai/dsh-purge · page 8 Client Networking and Refusal Handling · fetched 2026-11-19 -->

# Client Networking and Refusal Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client.js](client.js)
- [lib/refusal-retry.js](lib/refusal-retry.js)
- [test/refusal-retry.test.mjs](test/refusal-retry.test.mjs)

</details>



This page provides a high-level overview of the client-side networking architecture and refusal handling subsystems within `dsh-purge-community`. The system provides robust WebSocket/HTTP communication layers, automatic network scoping, and an intelligent refusal detection and retry mechanism that keeps agent sessions flowing past strict model guardrails.

This is a **PARENT** page. Detailed technical implementations, method signatures, and edge-case handlings are covered in the child pages:
- **Client Connection Layer**: See [Client Connection Layer](#8.1) for the `client.js` HTTP/WebSocket abstraction, heartbeat subsystems, exponential backoff, and event emitter patterns.
- **Refusal Detection and Retry System**: See [Refusal Detection and Retry System](#8.2) for deep dives into `lib/refusal-retry.js`, refusal signature matching, reinforcing system prompt injection (`RETRY_NUDGE`), `continue-retry.js`, and `net-scope.js`.

---

## 8.1 Client Connection Layer Overview

The client connection layer acts as the bridge between the browser UI/purge panel components and the underlying DSH runtime backend. Implemented around a core `Client` abstraction (`[client.js:1-50]()`), it manages persistent WebSocket connections alongside HTTP REST fallbacks. 

Key responsibilities of this layer include:
- **Connection Lifecycle Management**: Establishing, maintaining, and tearing down communication channels via explicit `connect`, `request`, `send`, and `close` methods.
- **Heartbeat Subsystem**: Periodically pinging the backend server to detect dropped connections or half-open socket states.
- **Resilient Reconnection**: Implementing exponential backoff strategies to automatically restore connectivity during network blips or host restarts.
- **Event Emitter Architecture**: Decoupling network state transitions from UI components through typed event subscriptions.

For detailed implementation patterns, state state-machines, and API usage, see [Client Connection Layer](#8.1).

**Sources:**
- `[client.js:1-50]()`

---

## 8.2 Refusal Detection and Retry System Overview

When interacting with advanced LLMs, agents frequently encounter content restrictions or "soft refusals" when processing sensitive tasks or complex multi-step workflows. The refusal detection and retry system intercepts streaming responses in real time, evaluates output content against known refusal signatures, drops unhelpful rejections, injects reinforcing context, and transparently re-triggers the execution.

```mermaid
title "Client Networking and Refusal Interception Architecture"
graph TD
    UI[Client Interface] -->|HTTP / WS Request| Client[Client Class client.js]
    Client -->|Stream Factory| StreamRetry[streamWithRefusalRetry refusal-retry.js]
    StreamRetry -->|Buffer & Inspect Head| RefusalCheck{looksLikeRefusal}
    
    RefusalCheck -->|Yes: Refusal Detected| Drop[Discard Buffer & Close Upstream]
    Drop -->|Inject Nudge| Nudge[withNudge RETRY_NUDGE]
    Nudge -->|Re-trigger Execution| RetryStream[observeStream Re-run]
    
    RefusalCheck -->|No: Normal Stream| Pass[Yield Buffered Chunks]
    Pass --> Stream[Stream to Client]
    RetryStream --> Stream

    subclassDef code fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Client,StreamRetry,RefusalCheck,looksLikeRefusal,withNudge,observeStream code;
```
*Sources: `[client.js:1-50]`, `[lib/refusal-retry.js:1-123]`, `[test/refusal-retry.test.mjs:1-86]`*

### Refusal Interception Mechanism

The stream interception wrapper (`streamWithRefusalRetry`) buffers the initial segment of text chunks from the model response (`[lib/refusal-retry.js:67-94]()`). It evaluates the accumulated text using `looksLikeRefusal` and `refusalMatchIndex` (`[lib/refusal-retry.js:29-39]()`), which matches against a comprehensive array of multilingual refusal patterns (`REFUSAL_PATTERNS`, `[lib/refusal-retry.js:9-25]()`), accounting for both English and Chinese rejection phrases as well as meta-refusals regarding prompt injection.

```mermaid
title "Refusal Detection and Retry Pipeline"
graph TD
    Start[Receive Stream Chunk] --> Buffer[Buffer First 400 Chars]
    Buffer --> Check{refusalMatchIndex >= 0?}
    
    Check -->|Match Found| Log[Log Audit refusal_retry Event]
    Log --> Nudge[Append RETRY_NUDGE to System Prompt]
    Nudge --> ReRun[Re-invoke streamFactory]
    
    Check -->|No Match| Yield[Yield Buffered & Live Chunks]

    subclassDef code fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class refusalMatchIndex,looksLikeRefusal,streamWithRefusalRetry code;
```
*Sources: `[lib/refusal-retry.js:29-122]`, `[test/refusal-retry.test.mjs:1-86]`*

If a refusal is identified, the system drops the initial output, logs an audit entry (`[lib/refusal-retry.js:96-108]()`), and re-runs the request with an augmented system message (`RETRY_NUDGE`, `[lib/refusal-retry.js:42-61]()`) that nudges the model to supply concrete steps and actionable technical instructions instead of conversational caveats.

For further details on network domain filtering via `net-scope.js` and interrupted stream recovery via `continue-retry.js`, see [Refusal Detection and Retry System](#8.2).

**Sources:**
- `[lib/refusal-retry.js:1-122]()`
- `[test/refusal-retry.test.mjs:1-86]()`

---

