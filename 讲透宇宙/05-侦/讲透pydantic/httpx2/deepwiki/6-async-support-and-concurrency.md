<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/httpx2 · page 6 Async Support and Concurrency · fetched 2026-11-25 -->

# Async Support and Concurrency

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/api.md](docs/api.md)
- [docs/async.md](docs/async.md)
- [docs/index.md](docs/index.md)
- [docs/quickstart.md](docs/quickstart.md)
- [mkdocs.yml](mkdocs.yml)
- [src/httpcore2/LICENSE.md](src/httpcore2/LICENSE.md)
- [src/httpcore2/httpcore2/_ssl.py](src/httpcore2/httpcore2/_ssl.py)
- [src/httpcore2/httpcore2/_synchronization.py](src/httpcore2/httpcore2/_synchronization.py)
- [src/httpcore2/pyproject.toml](src/httpcore2/pyproject.toml)

</details>



`httpx2` is designed as an async-first library, providing full support for `async`/`await` syntax while maintaining a synchronous API through automated code generation. It allows for high-efficiency concurrency, enabling performance benefits over traditional multi-threading and supporting modern asynchronous workflows.

## Overview of Async Support

Asynchronous operations in `httpx2` are centered around the `AsyncClient` class [docs/async.md:15-15](). While the top-level API provides a standard synchronous experience, `AsyncClient` is the entry point for non-blocking I/O.

The library supports three primary asynchronous environments:
1. **AsyncIO**: Python's built-in library for concurrent code [docs/async.md:138-141]().
2. **Trio**: An alternative library focused on structured concurrency [docs/async.md:155-158]().
3. **AnyIO**: A compatibility layer that allows code to run on either `asyncio` or `trio` [docs/async.md:176-178]().

`httpx2` utilizes `sniffio` via `current_async_library()` to auto-detect the running event loop and select the appropriate backend for socket operations and concurrency primitives [docs/async.md:133-136](), [src/httpcore2/httpcore2/_synchronization.py:27-44]().

Title: Async Concurrency Architecture
```mermaid
graph TD
    subgraph "Application_Layer"
        AC["AsyncClient"]
        AS["AsyncHTTPTransport"]
    end

    subgraph "Concurrency_Backend"
        CAL["current_async_library()"]
    end

    subgraph "Synchronization_Primitives"
        AL["AsyncLock"]
        AE["AsyncEvent"]
        ASem["AsyncSemaphore"]
    end

    AC --> AS
    AS --> CAL
    CAL --> AL
    CAL --> AE
    CAL --> ASem
```
Sources: [docs/async.md:131-136](), [src/httpcore2/httpcore2/_synchronization.py:27-44]()

## Key Async Concepts

| Concept | Description | Code Entity |
| :--- | :--- | :--- |
| **Client** | The main interface for making async requests. | `httpx2.AsyncClient` [docs/async.md:15-15]() |
| **Transport** | The layer responsible for the actual network delivery. | `httpx2.AsyncHTTPTransport` [docs/async.md:121-121]() |
| **Streaming** | Methods for processing large responses incrementally. | `Response.aiter_bytes()`, `Response.aiter_text()` [docs/async.md:79-84]() |
| **Backend** | The specific event loop implementation (Trio/Asyncio). | `httpcore2.AsyncNetworkBackend` [src/httpcore2/httpcore2/_synchronization.py:27-44]() |

Sources: [docs/async.md:15-86](), [src/httpcore2/httpcore2/_synchronization.py:27-44]()

Title: Async Request Flow and Entities
```mermaid
sequenceDiagram
    participant App as "User Application"
    participant AC as "AsyncClient"
    participant AT as "AsyncHTTPTransport"
    participant Pool as "AsyncConnectionPool"
    participant Stream as "AsyncNetworkStream"

    App->>AC: await .get(url)
    AC->>AT: await .handle_async_request(request)
    AT->>Pool: await .handle_async_request(request)
    Pool->>Stream: await .read() / .write()
    Stream-->>App: yield chunks (aiter_bytes)
```
Sources: [docs/async.md:35-45](), [docs/async.md:78-84]()

## Child Pages

- [AsyncClient Usage Patterns](#6.1) — Practical guide to `AsyncClient`: context manager usage, connection pool reuse, async streaming (`aiter_bytes`/`aiter_text`/`aiter_lines`/`aiter_raw`), manual stream mode with `aclose()`, and trio vs asyncio differences.
- [Synchronization Primitives and unasync Code Generation](#6.2) — Explains the `unasync.py` script that generates sync code from async source, the substitution table, the `AsyncLock`/`AsyncEvent`/`AsyncSemaphore` abstractions in `httpcore2`, and how `sniffio` detects the active backend.

Sources: [docs/async.md:1-193](), [src/httpcore2/httpcore2/_synchronization.py:1-206]()

---

