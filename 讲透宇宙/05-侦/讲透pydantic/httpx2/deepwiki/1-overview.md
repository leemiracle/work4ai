<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/httpx2 · page 1 Overview · fetched 2026-11-25 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/api.md](docs/api.md)
- [docs/async.md](docs/async.md)
- [docs/index.md](docs/index.md)
- [docs/quickstart.md](docs/quickstart.md)
- [mkdocs.yml](mkdocs.yml)
- [src/httpcore2/CHANGELOG.md](src/httpcore2/CHANGELOG.md)
- [src/httpx2/CHANGELOG.md](src/httpx2/CHANGELOG.md)
- [src/httpx2/httpx2/__init__.py](src/httpx2/httpx2/__init__.py)
- [tests/httpx2/test_exported_members.py](tests/httpx2/test_exported_members.py)

</details>



HTTPX2 is a next-generation, fully-featured HTTP client for Python, designed to provide a reliably maintained path forward for the Python ecosystem [README.md:10-15](). It offers a broadly `requests`-compatible API while supporting modern networking requirements like **HTTP/2**, **structured concurrency (async)**, and strict timeouts [README.md:54-62]().

The project is structured as a monorepo containing two primary packages: `httpx2` (the high-level user-facing client) and `httpcore2` (the low-level networking engine) [README.md:140]().

### System Architecture and Package Relationship

The relationship between the two packages is a strict layering: `httpx2` handles high-level logic (redirects, cookies, auth, decoding), while `httpcore2` handles the mechanics of sending bytes over the wire, connection pooling, and protocol state machines [README.md:140]().

#### Natural Language to Code Entity Mapping: Request Flow
The following diagram illustrates how a high-level request in `httpx2` translates into low-level operations in `httpcore2`.

```mermaid
graph TD
    subgraph "httpx2 (High-Level Layer)"
        A["httpx2.Client"] -- "calls" --> B["httpx2.HTTPTransport"]
        C["httpx2.AsyncClient"] -- "calls" --> D["httpx2.AsyncHTTPTransport"]
    end

    subgraph "httpcore2 (Transport Layer)"
        B -- "wraps" --> E["httpcore2.ConnectionPool"]
        D -- "wraps" --> F["httpcore2.AsyncConnectionPool"]
        E -- "manages" --> G["httpcore2.HTTP11Connection"]
        F -- "manages" --> H["httpcore2.AsyncHTTP2Connection"]
    end

    subgraph "Network (IO Backends)"
        G -- "uses" --> I["SyncBackend"]
        H -- "uses" --> J["AnyIOBackend / TrioBackend"]
    end
```
**Sources:** [src/httpx2/CHANGELOG.md:68-69](), [README.md:117-119](), [src/httpx2/httpx2/__init__.py:93-97]()

---

### Key Design Decisions

*   **Async-First Development**: The codebase is written primarily using `async/await` syntax. The synchronous API is generated from the asynchronous source using an `unasync` transformation process [docs/async.md:3-4](), [src/httpx2/CHANGELOG.md:77]().
*   **Layered Transport**: HTTPX2 uses a "Transport" abstraction. This allows the client to communicate over standard network sockets via `httpcore2`, or bypass the network entirely to call **WSGI** or **ASGI** applications directly for testing [README.md:60]().
*   **Strict Timeouts**: Unlike some older libraries, HTTPX2 enforces strict timeouts across all network operations (connect, read, write, and pool acquisition) by default [README.md:61]().
*   **Modern Security**: It utilizes `truststore` by default for SSL verification, which leverages the operating system's native certificate store instead of relying on static bundles like `certifi` [src/httpx2/CHANGELOG.md:140-141]().

---

### Core Components

| Component | Responsibility | Code Entities |
| :--- | :--- | :--- |
| **Client Layer** | User API, Cookie persistence, Redirects, Auth | `httpx2.Client`, `httpx2.AsyncClient` [src/httpx2/httpx2/__init__.py:42-43]() |
| **Models** | URL parsing, Header normalization, Content decoding | `httpx2.URL`, `httpx2.Request`, `httpx2.Response` [src/httpx2/httpx2/__init__.py:83-85](), [src/httpx2/httpx2/__init__.py:106]() |
| **Transports** | Bridge between httpx2 models and httpcore2 | `httpx2.HTTPTransport`, `httpx2.ASGITransport` [src/httpx2/httpx2/__init__.py:93-99]() |
| **Connection Pool** | Reusing TCP/TLS connections, managing limits | `httpcore2.ConnectionPool`, `httpcore2.AsyncConnectionPool` [src/httpcore2/CHANGELOG.md:57-58]() |
| **Protocols** | H11 and H2 state machine integration | `httpcore2.HTTP11Connection`, `httpcore2.AsyncHTTP2Connection` [src/httpcore2/CHANGELOG.md:42]() |

#### Code Entity Mapping: Package Responsibilities
This diagram maps system responsibilities to the specific code locations where they are implemented.

```mermaid
graph LR
    subgraph "httpx2 Package"
        direction TB
        R1["Request/Response Models"] --> F1["httpx2/_models.py"]
        R2["Cookie Management"] --> F2["httpx2/_models.py"]
        R3["Auth Implementation"] --> F3["httpx2/_auth.py"]
    end

    subgraph "httpcore2 Package"
        direction TB
        P1["Connection Pooling"] --> C1["httpcore2/_async/connection_pool.py"]
        P2["HTTP/2 Logic"] --> C2["httpcore2/_async/http2.py"]
        P3["Network Backends"] --> C3["httpcore2/_backends/"]
    end
```
**Sources:** [src/httpx2/CHANGELOG.md:11-12](), [src/httpcore2/CHANGELOG.md:11-13](), [src/httpx2/httpx2/__init__.py:4-9]()

---

### Detailed Documentation Sections

#### Getting Started [1.1]
Quick-start guide covering installation (including optional extras like `http2`, `cli`, `brotli`, `socks`, `ws`, `zstd`), making your first requests using the top-level API functions, and the requests-library compatibility story. For details, see [Getting Started](#1.1).
*   **See also:** [README.md:19-50](), [docs/quickstart.md:1-30]()

#### Project Structure and Workspace [1.2]
Explains the workspace layout with the two internal packages (`src/httpx2` and `src/httpcore2`), the async-first / unasync code generation strategy, and the Python version support matrix. For details, see [Project Structure and Workspace](#1.2).
*   **See also:** [src/httpx2/CHANGELOG.md:163-167](), [src/httpcore2/CHANGELOG.md:101-105]()

#### Migration from httpx and the alias_httpx Shim [1.3]
Documents the fork relationship to `encode/httpx`, the `alias_httpx()` process-wide shim in `_alias.py` that makes `import httpx` resolve to `httpx2`, migration guides, and behavioural differences. For details, see [Migration from httpx and the alias_httpx Shim](#1.3).
*   **See also:** [src/httpx2/CHANGELOG.md:86-87](), [src/httpx2/httpx2/__init__.py:22]()

**Sources:** [README.md:10-15](), [src/httpcore2/README.md:8-25](), [src/httpx2/CHANGELOG.md:68-70](), [src/httpx2/httpx2/__init__.py:22]()

---

