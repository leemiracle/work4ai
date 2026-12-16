<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/httpx2 · page 11 Glossary · fetched 2026-11-25 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/httpcore2/CHANGELOG.md](src/httpcore2/CHANGELOG.md)
- [src/httpcore2/LICENSE.md](src/httpcore2/LICENSE.md)
- [src/httpcore2/docs/connection-pools.md](src/httpcore2/docs/connection-pools.md)
- [src/httpcore2/docs/connections.md](src/httpcore2/docs/connections.md)
- [src/httpcore2/docs/exceptions.md](src/httpcore2/docs/exceptions.md)
- [src/httpcore2/docs/extensions.md](src/httpcore2/docs/extensions.md)
- [src/httpcore2/docs/logging.md](src/httpcore2/docs/logging.md)
- [src/httpcore2/docs/network-backends.md](src/httpcore2/docs/network-backends.md)
- [src/httpcore2/httpcore2/_ssl.py](src/httpcore2/httpcore2/_ssl.py)
- [src/httpcore2/httpcore2/_synchronization.py](src/httpcore2/httpcore2/_synchronization.py)
- [src/httpcore2/pyproject.toml](src/httpcore2/pyproject.toml)
- [src/httpx2/CHANGELOG.md](src/httpx2/CHANGELOG.md)
- [src/httpx2/httpx2/__init__.py](src/httpx2/httpx2/__init__.py)
- [src/httpx2/httpx2/_client.py](src/httpx2/httpx2/_client.py)
- [src/httpx2/httpx2/_content.py](src/httpx2/httpx2/_content.py)
- [src/httpx2/httpx2/_models.py](src/httpx2/httpx2/_models.py)
- [tests/httpx2/test_exported_members.py](tests/httpx2/test_exported_members.py)

</details>



This glossary defines technical terms, abbreviations, and domain-specific concepts used throughout the `httpx2` and `httpcore2` codebases.

## System Architecture Overview

The following diagram illustrates the relationship between the high-level user API and the low-level networking components.

### Code Entity Mapping
```mermaid
graph TD
    subgraph "httpx2 (High Level)"
        A["Client / AsyncClient"] --> B["HTTPTransport / AsyncHTTPTransport"]
        B --> C["Request / Response Models"]
    end

    subgraph "httpcore2 (Low Level Engine)"
        B --> D["ConnectionPool / AsyncConnectionPool"]
        D --> E["HTTP11Connection / AsyncHTTP11Connection"]
        D --> F["HTTP2Connection / AsyncHTTP2Connection"]
        E & F --> G["NetworkStream / AsyncNetworkStream"]
    end

    subgraph "Network Backends"
        G --> H["AnyIOBackend"]
        G --> I["TrioBackend"]
        G --> J["SyncBackend"]
    end
```
Sources: [src/httpx2/httpx2/_client.py:63-68](), [src/httpx2/httpx2/_transports.py:1-15](), [src/httpcore2/httpcore2/_async/connection_pool.py:1-50](), [src/httpcore2/httpcore2/_sync/http2.py:37-50]()

---

## Key Terms

### A
**AnyIO**
A structured concurrency library used by `httpcore2` to provide a unified interface for `asyncio` and `trio`. It allows the library to support multiple async backends without duplicating logic.
Sources: [src/httpcore2/pyproject.toml:31-33]()

**AsyncClient**
The primary entry point for making asynchronous HTTP requests. It manages a connection pool and provides methods like `get()`, `post()`, and `stream()`.
Sources: [src/httpx2/httpx2/__init__.py:42]()

### B
**Backend**
Refers to the network implementation used to perform I/O. `httpcore2` supports multiple backends including `AnyIOBackend`, `TrioBackend`, and a standard `SyncBackend` for synchronous operations.
Sources: [src/httpcore2/httpcore2/_synchronization.py:27-44]()

**Brotli**
An optional compression algorithm supported for response decompression. It requires the `brotli` or `brotlicffi` package.
Sources: [src/httpx2/CHANGELOG.md:11-12](), [src/httpx2/CHANGELOG.md:43]()

### C
**Client**
The synchronous counterpart to `AsyncClient`, providing a blocking interface for making HTTP requests.
Sources: [src/httpx2/httpx2/__init__.py:43]()

**Connection Pool**
A mechanism for managing and reusing a set of active connections to various origins to reduce latency. Implemented as `ConnectionPool` (sync) and `AsyncConnectionPool` (async) in `httpcore2`.
Sources: [src/httpcore2/httpcore2/docs/connection-pools.md:1-10]()

**Content Decoder**
A class responsible for decompressing response bodies (e.g., `GZipDecoder`, `DeflateDecoder`, `BrotliDecoder`, `ZStandardDecoder`). These are managed by a pipeline that handles the `Content-Encoding` header.
Sources: [src/httpx2/httpx2/_models.py:16-22]()

### H
**h11 / h2**
External libraries used by `httpcore2` to handle the state machines for HTTP/1.1 and HTTP/2 protocols, respectively. `h11` is a direct dependency of `httpcore2`, while `h2` is an optional dependency for HTTP/2 support.
Sources: [src/httpcore2/pyproject.toml:47](), [src/httpcore2/pyproject.toml:50]()

**Headers**
A case-insensitive multi-dict implementation for HTTP headers, supporting both string and byte representations.
Sources: [src/httpx2/httpx2/_models.py:141-143]()

**HTTPX2 vs HTTPCore2**
`httpx2` is the user-facing package providing a developer-friendly API (similar to `requests`). `httpcore2` is the underlying, "low-level" engine that handles connection pooling, proxying, and raw protocol framing. `httpcore2` was forked from `encode/httpcore`.
Sources: [src/httpcore2/pyproject.toml:19-21](), [src/httpcore2/CHANGELOG.md:118-122]()

### N
**NetworkStream**
The abstraction used by `httpcore2` for a raw bidirectional byte stream (usually a TCP socket or TLS-wrapped socket). Classes like `AsyncHTTP2Connection` wrap a `NetworkStream` to perform protocol-specific I/O.
Sources: [src/httpcore2/httpcore2/docs/network-backends.md:1-10]()

### O
**Origin**
A tuple of `(scheme, host, port)` that uniquely identifies a destination server. The `ConnectionPool` uses this to determine if an existing connection can be reused for a new request.
Sources: [src/httpx2/CHANGELOG.md:38-39]()

### P
**Proxy**
A configuration object for specifying HTTP, HTTPS, or SOCKS proxies.
Sources: [src/httpx2/httpx2/_client.py:25]()

### R
**Request**
A data class representing an outgoing HTTP request, including method, URL, headers, and body.
Sources: [src/httpx2/httpx2/_models.py:51]()

**Response**
A data class representing an incoming HTTP response, including status code, headers, and body.
Sources: [src/httpx2/httpx2/_models.py:51]()

### S
**Server-Sent Events (SSE)**
A protocol for one-way communication from a server to a client over HTTP. `httpx2` provides `EventSource` for consuming SSE streams.
Sources: [src/httpx2/CHANGELOG.md:113](), [src/httpx2/httpx2/_sse.py:1-10]()

**Sniffio**
A library used by `httpcore2` to detect the currently running asynchronous backend (e.g., `asyncio` or `trio`) at runtime.
Sources: [src/httpcore2/httpcore2/_synchronization.py:22-24](), [src/httpcore2/httpcore2/_synchronization.py:27-34]()

### T
**Timeout**
A configuration object for various timeout settings, including connect, read, write, and pool timeouts.
Sources: [src/httpx2/httpx2/_client.py:26]()

**Transport**
An abstraction in `httpx2` that defines how a `Request` is sent and a `Response` is received. The default `HTTPTransport` uses `httpcore2`, but other transports like `ASGITransport` or `WSGITransport` can bypass the network entirely.
Sources: [src/httpx2/httpx2/_transports/base.py:1-15]()

**Truststore**
A library used to verify SSL certificates using the operating system's native certificate store rather than just `certifi`. `httpcore2` uses `truststore` by default for SSL verification.
Sources: [src/httpcore2/pyproject.toml:47](), [src/httpcore2/httpcore2/_ssl.py:7-12](), [src/httpcore2/CHANGELOG.md:87-88]()

### U
**Unasync**
A code generation strategy where the synchronous API is automatically generated from the asynchronous source code using the `scripts/unasync.py` tool. This ensures parity between sync and async implementations.
Sources: [src/httpcore2/httpcore2/_synchronization.py:1-5]()

**URL**
A specialized class in `httpx2` for handling RFC 3986 compliant URLs, including normalization and IDNA support.
Sources: [src/httpx2/httpx2/_urls.py:1-20]()

### W
**WebSocketSession**
A class for managing WebSocket connections, built on top of `wsproto`. `httpx2` provides native WebSocket support via the `httpx2[ws]` extra.
Sources: [src/httpx2/CHANGELOG.md:102]()

### Z
**ZStandard (zstd)**
A high-performance compression algorithm. Supported natively in Python 3.14+ via `compression.zstd` and via the `zstandard` library on older versions.
Sources: [src/httpx2/CHANGELOG.md:26-27](), [src/httpx2/CHANGELOG.md:167-168]()

---

## Data Flow: Request to Network

The following diagram maps the "Natural Language" request process to the specific "Code Entities" that handle each stage.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Client as "httpx2.AsyncClient"
    participant Transport as "httpx2.AsyncHTTPTransport"
    participant Pool as "httpcore2.AsyncConnectionPool"
    participant Conn as "httpcore2.AsyncHTTP2Connection"
    participant Stream as "httpcore2.AsyncNetworkStream"

    User->>Client: "get('https://...')"
    Client->>Transport: "handle_async_request(request)"
    Transport->>Pool: "handle_async_request(request)"
    Pool->>Conn: "handle_async_request(request)"
    Note over Conn: "h2.connection.H2Connection state machine"
    Conn->>Stream: "write(data)"
    Stream-->>Conn: "read(READ_NUM_BYTES)"
    Conn-->>Pool: "Response(status, headers, content)"
    Pool-->>Transport: "Response"
    Transport-->>Client: "Response"
    Client-->>User: "httpx2.Response object"
```
Sources: [src/httpx2/httpx2/_client.py:180-206](), [src/httpx2/httpx2/_transports/base.py:1-15](), [src/httpcore2/httpcore2/_async/connection_pool.py:1-50](), [src/httpcore2/httpcore2/_sync/http2.py:37-144]()

---

## Summary Table of Components

| Component | Package | Role | Key Class/File |
|:---|:---|:---|:---|
| **High-level API** | `httpx2` | Client interface, redirects, auth, cookies | `Client`, `AsyncClient` [src/httpx2/httpx2/__init__.py:42-43]() |
| **Transport** | `httpx2` | Bridge between HTTPX and HTTPCore | `HTTPTransport`, `ASGITransport` [src/httpx2/httpx2/__init__.py:95-99]() |
| **Connection Pool** | `httpcore2` | Manages keep-alive and connection limits | `AsyncConnectionPool` [src/httpcore2/httpcore2/docs/connection-pools.md:1-10]() |
| **HTTP/1.1** | `httpcore2` | HTTP/1.1 protocol framing via `h11` | `AsyncHTTP11Connection` [src/httpcore2/pyproject.toml:47]() |
| **HTTP/2** | `httpcore2` | HTTP/2 multiplexing via `h2` | `AsyncHTTP2Connection` [src/httpcore2/pyproject.toml:50]() |
| **Decoders** | `httpx2` | Decompression of `gzip`, `br`, `zstd` | `ContentDecoder` [src/httpx2/httpx2/_models.py:16-22]() |
| **Backend** | `httpcore2` | Generic I/O interface (AnyIO, Trio, Sync) | `AsyncNetworkBackend` [src/httpcore2/httpcore2/docs/network-backends.md:1-10]() |

Sources: [src/httpx2/httpx2/__init__.py:42-43](), [src/httpx2/httpx2/__init__.py:95-99](), [src/httpcore2/pyproject.toml:19-21](), [src/httpcore2/pyproject.toml:47](), [src/httpcore2/pyproject.toml:50](), [src/httpx2/httpx2/_models.py:16-22](), [src/httpcore2/httpcore2/docs/connection-pools.md:1-10](), [src/httpcore2/httpcore2/docs/network-backends.md:1-10]()