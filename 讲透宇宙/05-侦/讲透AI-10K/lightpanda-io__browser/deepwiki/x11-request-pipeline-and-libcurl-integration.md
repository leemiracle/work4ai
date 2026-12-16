<!-- source: DeepWiki mcp.deepwiki.com · repo lightpanda-io/browser · extra page Request Pipeline and libcurl Integration · fetched 2026-11-19 -->

# Request Pipeline and libcurl Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/TestHTTPServer.zig](src/TestHTTPServer.zig)
- [src/TestWSServer.zig](src/TestWSServer.zig)
- [src/browser/forms.zig](src/browser/forms.zig)
- [src/browser/structured_data.zig](src/browser/structured_data.zig)
- [src/browser/tests/cdata/comment.html](src/browser/tests/cdata/comment.html)
- [src/browser/tests/cdata/text.html](src/browser/tests/cdata/text.html)
- [src/browser/tests/cdp/perform_search_xpath.html](src/browser/tests/cdp/perform_search_xpath.html)
- [src/browser/tests/net/websocket.html](src/browser/tests/net/websocket.html)
- [src/browser/tests/xpath/xpath_evaluator.html](src/browser/tests/xpath/xpath_evaluator.html)
- [src/browser/tests/xpath/xpath_result.html](src/browser/tests/xpath/xpath_result.html)
- [src/browser/webapi/FileReader.zig](src/browser/webapi/FileReader.zig)
- [src/browser/webapi/Notification.zig](src/browser/webapi/Notification.zig)
- [src/browser/webapi/cdata/Comment.zig](src/browser/webapi/cdata/Comment.zig)
- [src/browser/webapi/net/EventSource.zig](src/browser/webapi/net/EventSource.zig)
- [src/browser/webapi/net/WebSocket.zig](src/browser/webapi/net/WebSocket.zig)
- [src/network/ClockCache.zig](src/network/ClockCache.zig)
- [src/network/CorsGate.zig](src/network/CorsGate.zig)
- [src/network/CorsStore.zig](src/network/CorsStore.zig)
- [src/network/HttpClient.zig](src/network/HttpClient.zig)
- [src/network/Robots.zig](src/network/Robots.zig)
- [src/network/RobotsGate.zig](src/network/RobotsGate.zig)
- [src/network/header_parser.zig](src/network/header_parser.zig)
- [src/network/http.zig](src/network/http.zig)
- [src/storage/sqlite/Pool.zig](src/storage/sqlite/Pool.zig)
- [src/sys/libcurl.zig](src/sys/libcurl.zig)

</details>



## Purpose and Scope
This page details the HTTP client network stack in Lightpanda, focusing on the request pipeline, transfer lifecycle management, libcurl multi-handle integration, high-performance header parsing, proxy configuration, and specialized transports like WebSockets and Server-Sent Events (EventSource). 

Sources: `[src/network/HttpClient.zig:52-64]`, `[src/sys/libcurl.zig:26-47]`

---

## Client and Transfer Lifecycle
The network stack centers around `HttpClient.Client`, which is tightly bound to the browser's execution frame and orchestrates all network operations (`[src/network/HttpClient.zig:52-63]()`). Every individual HTTP fetch or network operation is modeled as a `Transfer` instance.

```mermaid
graph TD
    "Client.newRequest" --> [TransferCreated]
    [TransferCreated] --> [pending_queue]
    [pending_queue] -->|ConnectionAvailable| [in_use]
    [in_use] -->|CurlPerform| [dispatch_queue]
    [dispatch_queue] -->|CallbackExecuted| [TransferDeinit]
    
    title "Transfer Lifecycle State Machine"
```
Sources: `[src/network/HttpClient.zig:63-128]`

The `Client` maintains multiple specialized queues to manage resource allocation and execution order:
- `pending_queue`: Requests awaiting an available libcurl easy handle or connection slot (`[src/network/HttpClient.zig:99-100]()`).
- `delayed_queue`: Transfers waiting out per-host navigation throttles (`[src/network/HttpClient.zig:102-104]()`).
- `gated_queue`: Completed transfers held back by a frame's blocking request window (`[src/network/HttpClient.zig:115-120]()`).
- `dispatch_queue`: Completed transfers whose callbacks are pending execution (`[src/network/HttpClient.zig:106-108]()`).
- `ws_dispatch_queue`: WebSockets with buffered incoming events awaiting delivery (`[src/network/HttpClient.zig:109-113]()`).

---

## libcurl Multi-Handle and Event Loop Integration
Lightpanda uses libcurl's multi-interface (`CURLM`) to execute non-blocking, multiplexed network transfers. The `HttpClient.Client` wraps these handles inside `http.Handles` (`[src/network/HttpClient.zig:77-78]()`).

```mermaid
sequenceDiagram
    participant Worker as "Watchdog.Heartbeat"
    participant Client as "HttpClient.Client"
    participant Multi as "libcurl.CurlM"
    participant Server as "RemoteServer"

    Worker->>Client: "heartbeat.tick()"
    Client->>Multi: "curl_multi_perform()"
    Multi->>Server: "Socket I/O / Poll"
    Server-->>Multi: "Response Data"
    Multi-->>Client: "Read/Write Callbacks"
    Client->>Client: "Push to dispatch_queue"

    title "libcurl Multi Handle Event Loop Integration"
```
Sources: `[src/network/HttpClient.zig:77-85]`, `[src/sys/libcurl.zig:26-47]`

The integration uses a heartbeat instrumentation wrapper (`Watchdog.Heartbeat`) registered with the global watchdog to differentiate between parked threads waiting for work and stuck network loops (`[src/network/HttpClient.zig:80-84]()`).

---

## Header Parsing Engine
Lightpanda implements a custom, high-performance header parsing engine in `src/network/header_parser.zig` that utilizes SIMD vectorization and SWAR (Simultaneous Word Within A Register) techniques to validate and extract HTTP headers without bottlenecks (`[src/network/header_parser.zig:1-54]()`).

```mermaid
graph TD
    subgraph "header_parser.zig"
        [Cursor] -->|matchHeaderKey| [SIMDVectorScan]
        [Cursor] -->|matchHeaderValue| [SWARByteDetection]
        [SIMDVectorScan] --> [Header.parse]
        [SWARByteDetection] --> [Header.parse]
    end

    title "Header Parsing Data Flow"
```
Sources: `[src/network/header_parser.zig:55-160]`

The parser checks keys and values against protocol rules (RFC 9110) using `@Vector` instructions when recommended vector lengths are available, falling back to bitwise SWAR masking for integer chunks (`[src/network/header_parser.zig:55-154]`).

---

## Proxy Configuration and Security Controls
Clients support HTTP and HTTPS proxies configured either globally via system options or dynamically injected via Chrome DevTools Protocol (CDP) emulation commands (`[src/network/HttpClient.zig:135-148]()`).

- `http_proxy`: Points either to a static configuration string or an owned allocated dupe (`[src/network/HttpClient.zig:136-139]()`).
- `http_proxy_owned`: Explicitly managed proxy string requiring explicit memory reclamation (`[src/network/HttpClient.zig:141-144]()`).
- `tls_verify`: Controls per-connection TLS certificate validation status (`[src/network/HttpClient.zig:150-152]()`).

Sources: `[src/network/HttpClient.zig:135-152]`

---

## Advanced Transports: WebSocket and EventSource
The lower-level `HttpClient` pipeline serves as the foundation for stateful real-time Web APIs like WebSockets (`WebSocket.zig`) and Server-Sent Events (`EventSource.zig`).

```mermaid
graph LR
    subgraph "Network Transports"
        [HttpClient.Client] -->|Upgrade| [WebSocket.zig]
        [HttpClient.Client] -->|Stream| [EventSource.zig]
        [WebSocket.zig] -->|ws_dispatch_queue| [Client]
        [EventSource.zig] -->|data_callback| [Client]
    end

    title "Network Transport Integration Architecture"
```
Sources: `[src/network/HttpClient.zig:63-120]`, `[src/browser/webapi/net/WebSocket.zig:135-210]`, `[src/browser/webapi/net/EventSource.zig:91-198]`

### WebSocket Integration
WebSockets (`WebSocket.zig`) manage their connection lifecycle through `ReadyState` transitions (`connecting`, `open`, `closing`, `closed`) (`[src/browser/webapi/net/WebSocket.zig:48-105]()`). Incoming frames are buffered (`_recv_buffer`) and dispatched via `ws_dispatch_queue` to ensure JavaScript execution never occurs directly inside libcurl callbacks (`[src/browser/webapi/net/WebSocket.zig:66-81]()`).

### EventSource (SSE) Integration
EventSource (`EventSource.zig`) sets up streaming GET requests accepting `text/event-stream` (`[src/browser/webapi/net/EventSource.zig:163-192]()`). It processes continuous data chunks, tracks `Last-Event-ID` buffers, handles automatic reconnection intervals (`_reconnect_ms`), and parses server-sent dispatch blocks according to the WHATWG specification (`[src/browser/webapi/net/EventSource.zig:50-85]`).

Sources: `[src/browser/webapi/net/WebSocket.zig:48-115]`, `[src/browser/webapi/net/EventSource.zig:50-125]`

---

