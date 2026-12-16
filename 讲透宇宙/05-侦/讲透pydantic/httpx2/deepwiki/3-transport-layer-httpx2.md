<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/httpx2 · page 3 Transport Layer (httpx2) · fetched 2026-11-25 -->

# Transport Layer (httpx2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advanced/clients.md](docs/advanced/clients.md)
- [docs/advanced/transports.md](docs/advanced/transports.md)
- [docs/third_party_packages.md](docs/third_party_packages.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [src/httpx2/httpx2/_transports/base.py](src/httpx2/httpx2/_transports/base.py)

</details>



The transport layer in `httpx2` provides a standardized abstraction for sending HTTP requests and receiving responses. By decoupling the high-level `Client` logic (like redirects, cookies, and authentication) from the low-level mechanism of data transmission, `httpx2` allows for swappable backends that can handle network I/O, call into Python web frameworks directly, or provide mock data for testing.

### Transport Abstractions

All transports must adhere to a specific contract defined by base classes. These contracts ensure that the `Client` or `AsyncClient` can interact with any transport implementation using a consistent interface.

*   **`BaseTransport`**: The synchronous interface requiring the implementation of `handle_request` [src/httpx2/httpx2/_transports/base.py:15-58]().
*   **`AsyncBaseTransport`**: The asynchronous interface requiring the implementation of `handle_async_request` [src/httpx2/httpx2/_transports/base.py:64-80]().

Both interfaces use the same `Request` and `Response` models found in the core `httpx2` package, ensuring that even custom transports have access to the full rich metadata of the request lifecycle [docs/advanced/transports.md:157-161]().

#### Relationship between Client and Transport

The following diagram illustrates how the `Client` layer delegates the actual execution of an HTTP transaction to the Transport layer.

**Entity Mapping: Client to Transport Delegation**
```mermaid
graph TD
    subgraph "Client Layer"
        Client["Client (src/httpx2/httpx2/_client.py)"]
        AsyncClient["AsyncClient (src/httpx2/httpx2/_client.py)"]
    end

    subgraph "Transport Abstraction"
        BaseTransport["BaseTransport (src/httpx2/httpx2/_transports/base.py)"]
        AsyncBaseTransport["AsyncBaseTransport (src/httpx2/httpx2/_transports/base.py)"]
    end

    subgraph "Implementations"
        HTTPTransport["HTTPTransport (src/httpx2/httpx2/_transports/default.py)"]
        ASGITransport["ASGITransport (src/httpx2/httpx2/_transports/asgi.py)"]
        WSGITransport["WSGITransport (src/httpx2/httpx2/_transports/wsgi.py)"]
        MockTransport["MockTransport (src/httpx2/httpx2/_transports/mock.py)"]
    end

    Client -- "calls handle_request()" --> BaseTransport
    AsyncClient -- "calls handle_async_request()" --> AsyncBaseTransport
    
    BaseTransport -. "implemented by" .-> HTTPTransport
    BaseTransport -. "implemented by" .-> WSGITransport
    AsyncBaseTransport -. "implemented by" .-> ASGITransport
    BaseTransport -. "implemented by" .-> MockTransport
```
Sources: [src/httpx2/httpx2/_transports/base.py:15-83](), [docs/advanced/transports.md:1-4]()

---

### Default HTTP Transport

The `HTTPTransport` and `AsyncHTTPTransport` are the default implementations used by `httpx2`. They act as a bridge to the `httpcore2` library, which handles connection pooling, DNS resolution, and HTTP protocol state machines (HTTP/1.1 and HTTP/2).

These transports support advanced networking features such as local address binding [docs/advanced/transports.md:11-15](), Unix Domain Sockets [docs/advanced/transports.md:25-36](), connection retries [docs/advanced/transports.md:17-23](), and proxy routing.

For details, see [Default HTTP Transport](#3.1).

---

### Specialized Transports

`httpx2` includes specialized transports that allow for network-less communication, test mocking, and browser execution.

#### ASGI and WSGI Transports
These transports allow the client to call directly into Python web applications (like FastAPI, Starlette, or Flask) using the ASGI or WSGI protocols. This bypasses the network stack entirely, making tests significantly faster and more reliable [docs/advanced/transports.md:40-46]().

For details, see [ASGI and WSGI Transports](#3.2).

#### Mock Transport and Testing Utilities
The `MockTransport` allows developers to define hardcoded responses for specific requests without requiring a running server [docs/advanced/transports.md:169-176](). Test fixtures and conftest infrastructure streamline unit testing workflows.

For details, see [Mock Transport and Testing Utilities](#3.3).

#### Emscripten / Pyodide Support
When running `httpx2` in browser environments via Pyodide (`sys_platform == 'emscripten'`), specialized transport packaging and the `httpx2-jsfetch` dependency handle browser fetch API integration.

For details, see [Emscripten / Pyodide Support](#3.4).

---

### Transport Architecture and Exception Mapping

The transport layer is responsible for translating low-level engine exceptions (from `httpcore2`) into high-level `httpx2` exceptions. This ensures that users of the `Client` only need to catch `httpx2.HTTPError` types regardless of the underlying transport [src/httpx2/httpx2/_transports/default.py:71-116]().

**Exception Translation Flow**
```mermaid
graph LR
    subgraph "httpcore2 Engine"
        HC_Exc["httpcore2 Exceptions (src/httpcore2/_exceptions.py)"]
    end

    subgraph "Transport Translation"
        Mapper["map_httpcore_exceptions() (src/httpx2/httpx2/_transports/default.py)"]
    end

    subgraph "httpx2 Client Layer"
        HX_Exc["httpx2 Exceptions (src/httpx2/httpx2/_exceptions.py)"]
    end

    HC_Exc --> Mapper
    Mapper --> HX_Exc
```
Sources: [src/httpx2/httpx2/_transports/default.py:71-116](), [src/httpx2/httpx2/_exceptions.py:1-32]()

---

### Custom Transport Implementation

Developers can create custom transports by subclassing the base classes. A common pattern is "middleware" transports that wrap the default `HTTPTransport` to add logging, tracing, or custom request transformation [docs/advanced/transports.md:197-208]().

```python
class DebuggingTransport(httpx2.BaseTransport):
    def __init__(self, **kwargs):
        self._wrapper = httpx2.HTTPTransport(**kwargs)

    def handle_request(self, request):
        print(f">>> {request}")
        response = self._wrapper.handle_request(request)
        print(f"<<< {response}")
        return response
```
Sources: [docs/advanced/transports.md:200-208]()

---

