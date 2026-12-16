<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/httpx2 · page 7 Streaming Protocols: SSE and WebSockets · fetched 2026-11-25 -->

# Streaming Protocols: SSE and WebSockets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/websockets.md](docs/websockets.md)
- [src/httpx2/httpx2/_sse.py](src/httpx2/httpx2/_sse.py)
- [src/httpx2/httpx2/websockets/_api.py](src/httpx2/httpx2/websockets/_api.py)
- [src/httpx2/httpx2/websockets/_exceptions.py](src/httpx2/httpx2/websockets/_exceptions.py)
- [src/httpx2/httpx2/websockets/_ping.py](src/httpx2/httpx2/websockets/_ping.py)
- [tests/httpx2/test_sse.py](tests/httpx2/test_sse.py)
- [tests/httpx2/websockets/test_api.py](tests/httpx2/websockets/test_api.py)
- [tests/httpx2/websockets/test_high_level.py](tests/httpx2/websockets/test_high_level.py)

</details>



This page provides a high-level overview of the protocol extensions built on top of the `httpx2` client infrastructure: Server-Sent Events (SSE) and WebSockets. These two real-time communication protocols extend standard HTTP semantics into continuous, streaming data flows. 

As a PARENT page, this section outlines the architectural role of both streaming mechanisms and links to their respective child pages for comprehensive technical reference.

Sources: `src/httpx2/httpx2/_sse.py`, `src/httpx2/httpx2/websockets/_api.py`

---

## 7.1. Server-Sent Events (SSE)

Server-Sent Events provide a unidirectional channel for streaming text-based event updates from a server to a client over standard HTTP. In `httpx2`, SSE support is implemented in `src/httpx2/httpx2/_sse.py` [src/httpx2/httpx2/_sse.py:1-40]() and exposes the `EventSource`, `ServerSentEvent`, and `SSEError` abstractions.

The `EventSource` class wraps a standard HTTP `Response` object [src/httpx2/httpx2/_sse.py:196-204](), parsing incoming chunks into distinct `ServerSentEvent` data structures. Clients invoke SSE streams via the `client.sse()` helper method, which validates the required `text/event-stream` content type [tests/httpx2/test_sse.py:139-158]() and manages synchronous and asynchronous iteration over incoming events [tests/httpx2/test_sse.py:16-36]().

For details, see [Server-Sent Events (SSE)](#7.1).

```mermaid
graph TD
    Client["Client.sse()"] -->|Initiates Request| Resp["Response (_models.py)"]
    Resp -->|Parsed by| ES["EventSource (_sse.py)"]
    ES -->|Uses Parser| Parser["_SSEParser (_sse.py)"]
    Parser -->|Yields| SSE["ServerSentEvent (_sse.py)"]
    
    subclass Client,Resp,ES,Parser,SSE element;
```
*Figure 1: High-level data flow for Server-Sent Events parsing.*

Sources: `src/httpx2/httpx2/_sse.py`, `tests/httpx2/test_sse.py`

---

## 7.2. WebSockets

WebSockets establish a full-duplex, bidirectional communication channel over a single long-lived TCP or TLS connection, initialized via an HTTP/1.1 upgrade handshake. The `httpx2.websockets` subpackage implements native WebSocket sessions via `WebSocketSession` and `AsyncWebSocketSession` [src/httpx2/httpx2/websockets/_api.py:72-85]().

WebSocket sessions are opened via `client.websocket()` or the top-level `httpx2.websocket()` entrypoint [docs/websockets.md:13-40](), relying on the `wsproto` library for frame-level parsing and serialization. The session layer integrates automatic keepalive ping/pong management [src/httpx2/httpx2/websockets/_api.py:132-141](), text/binary/JSON message framing [docs/websockets.md:44-59](), and a dedicated exception hierarchy encompassing `WebSocketDisconnect`, `WebSocketUpgradeError`, and `WebSocketNetworkError` [src/httpx2/httpx2/websockets/_exceptions.py:11-55]().

For details, see [WebSockets](#7.2).

```mermaid
graph TD
    TopAPI["httpx2.websocket() (_api.py)"] -->|Creates| WSC["WebSocketClient (_api.py)"]
    WSC -->|Performs Handshake| Stream["NetworkStream (httpcore2)"]
    Stream -->|Managed by| WSS["WebSocketSession (_api.py)"]
    WSS -->|Uses| PM["PingManager (_ping.py)"]
    WSS -->|Raises| Ex["HTTPXWSException (_exceptions.py)"]

    subclass TopAPI,WSC,Stream,WSS,PM,Ex element;
```
*Figure 2: WebSocket subsystem component relationships.*

Sources: `src/httpx2/httpx2/websockets/_api.py`, `src/httpx2/httpx2/websockets/_ping.py`, `src/httpx2/httpx2/websockets/_exceptions.py`, `docs/websockets.md`

---

