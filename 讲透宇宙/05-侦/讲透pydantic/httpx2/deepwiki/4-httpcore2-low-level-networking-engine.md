<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/httpx2 · page 4 httpcore2 — Low-Level Networking Engine · fetched 2026-11-25 -->

# httpcore2 — Low-Level Networking Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/httpcore2/README.md](src/httpcore2/README.md)
- [src/httpcore2/docs/index.md](src/httpcore2/docs/index.md)
- [src/httpcore2/docs/table-of-contents.md](src/httpcore2/docs/table-of-contents.md)
- [src/httpcore2/httpcore2/__init__.py](src/httpcore2/httpcore2/__init__.py)

</details>



The `httpcore2` package is the underlying transport engine for `httpx2`. It is designed as a minimal, low-level HTTP client that focuses strictly on the mechanics of sending requests and receiving responses over the network [src/httpcore2/docs/index.md:8-15]().

Unlike the high-level `httpx2` package, `httpcore2` does not handle redirects, cookies, authentication handshakes, or content decoding [src/httpcore2/docs/index.md:11-15](). Its primary responsibilities are connection pooling, protocol management (HTTP/1.1 and HTTP/2), proxy support, and abstracting over different network backends (Sync, Asyncio, and Trio) [src/httpcore2/docs/index.md:17-25]().

### Core Architecture and API

The public API of `httpcore2` is centered around the `request` and `stream` functions, and the `ConnectionPool` / `AsyncConnectionPool` classes [src/httpcore2/httpcore2/__init__.py:3-12]().

#### Data Models
- `URL`: Represents a parsed URL with components like `scheme`, `host`, `port`, and `target` [src/httpcore2/httpcore2/__init__.py:39]().
- `Request`: A low-level container for the method, URL, headers, and extensions [src/httpcore2/httpcore2/__init__.py:39]().
- `Response`: A low-level container for the status code, headers, and the byte stream [src/httpcore2/httpcore2/__init__.py:39]().

#### Sync vs. Async Split
The package maintains a strict parallel between synchronous and asynchronous implementations. Most core logic is written in an `_async` directory and then automatically transformed into synchronous code via the `unasync` tool [src/httpcore2/httpcore2/__init__.py:4-49]().

| Feature | Sync Entity | Async Entity |
| :--- | :--- | :--- |
| **Connection Pool** | `ConnectionPool` | `AsyncConnectionPool` |
| **HTTP/1.1** | `HTTP11Connection` | `AsyncHTTP11Connection` |
| **HTTP/2** | `HTTP2Connection` | `AsyncHTTP2Connection` |
| **Proxy** | `HTTPProxy` | `AsyncHTTPProxy` |
| **Network Backend** | `SyncBackend` | `AnyIOBackend` / `TrioBackend` |

Sources: [src/httpcore2/httpcore2/__init__.py:4-49](), [src/httpcore2/docs/index.md:8-25]()

### Component Overview

#### High-Level Entity Mapping
The following diagram maps the logical networking concepts to the specific code entities used in `httpcore2`.

**Diagram: httpcore2 Entity Mapping**
```mermaid
graph TD
    subgraph "Public API Surface"
        API_REQ["request() / stream()"]
        POOL["ConnectionPool / AsyncConnectionPool"]
    end

    subgraph "Connection Management"
        INTF["ConnectionInterface / AsyncConnectionInterface"]
        H11["HTTP11Connection / AsyncHTTP11Connection"]
        H2["HTTP2Connection / AsyncHTTP2Connection"]
    end

    subgraph "Network IO"
        BE["NetworkBackend / AsyncNetworkBackend"]
        STREAM["NetworkStream / AsyncNetworkStream"]
    end

    API_REQ --> POOL
    POOL --> INTF
    INTF --> H11
    INTF --> H2
    H11 --> BE
    H2 --> BE
    BE --> STREAM
```
Sources: [src/httpcore2/httpcore2/__init__.py:3-49]()

#### [Connection Pool](#4.1)
The `ConnectionPool` manages a collection of connections to various origins. It handles request queuing, limits the number of concurrent connections via `max_connections`, and manages the lifecycle of keep-alive connections.
For details, see [Connection Pool](#4.1).

#### [HTTP/1.1 Connection](#4.2)
Implements the HTTP/1.1 protocol using the `h11` state machine. It handles request/response framing and persistent connection (keep-alive) logic.
For details, see [HTTP/1.1 Connection](#4.2).

#### [HTTP/2 Connection](#4.3)
Implements the HTTP/2 protocol using the `h2` state machine. This allows for stream multiplexing, where multiple concurrent requests are sent over a single TCP connection.
For details, see [HTTP/2 Connection](#4.3).

#### [Proxy Support in httpcore2](#4.4)
`httpcore2` supports HTTP Forwarding (for `http://` URLs), HTTP Tunnelling (via the `CONNECT` method for `https://` URLs), and SOCKS5 proxies.
For details, see [Proxy Support in httpcore2](#4.4).

#### [Network Backends](#4.5)
The networking layer is abstracted to support multiple environments. This allows `httpcore2` to run on standard threads, `asyncio`, or `trio` by swapping the `NetworkBackend` implementation.
For details, see [Network Backends](#4.5).

Sources: [src/httpcore2/docs/index.md:8-25]()

### Protocol Stack Visualization
This diagram shows how a request flows through the internal layers of `httpcore2`.

**Diagram: Request Flow through httpcore2**
```mermaid
sequenceDiagram
    participant User as "httpx2 Transport"
    participant Pool as "AsyncConnectionPool"
    participant Conn as "AsyncHTTPConnection"
    participant Proto as "AsyncHTTP2Connection"
    participant Net as "AnyIOBackend / TrioBackend"

    User->>Pool: handle_async_request(Request)
    Pool->>Pool: _get_connection_from_pool()
    Pool->>Conn: handle_async_request()
    Conn->>Proto: handle_async_request()
    Proto->>Net: write(bytes)
    Net-->>Proto: read()
    Proto-->>Conn: Response
    Conn-->>Pool: Response
    Pool-->>User: Response
```
Sources: [src/httpcore2/httpcore2/__init__.py:4-12](), [src/httpcore2/docs/index.md:17-25]()

### Dependencies and Installation
`httpcore2` has minimal core dependencies: `h11` for HTTP/1.1 and `truststore` for system-native SSL verification [src/httpcore2/README.md:87-88](). Optional features like HTTP/2 and SOCKS require additional packages [src/httpcore2/README.md:94-95]().

- `httpcore2[http2]`: Adds `h2` [src/httpcore2/README.md:94]().
- `httpcore2[socks]`: Adds `socksio` [src/httpcore2/README.md:95]().
- `httpcore2[trio]`: Adds `trio` [src/httpcore2/README.md:93]().
- `httpcore2[asyncio]`: Adds `anyio` [src/httpcore2/README.md:92]().

Sources: [src/httpcore2/README.md:83-96]()

---

