<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/httpx2 · page 2 httpx2 Client Layer · fetched 2026-11-25 -->

# httpx2 Client Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advanced/clients.md](docs/advanced/clients.md)
- [docs/advanced/transports.md](docs/advanced/transports.md)
- [docs/third_party_packages.md](docs/third_party_packages.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [src/httpx2/httpx2/_client.py](src/httpx2/httpx2/_client.py)
- [src/httpx2/httpx2/_content.py](src/httpx2/httpx2/_content.py)
- [src/httpx2/httpx2/_models.py](src/httpx2/httpx2/_models.py)

</details>



The **httpx2 Client Layer** is the high-level entry point for developers. It provides a user-friendly API for making HTTP requests, managing connection pools, and handling complex protocols like redirects and authentication. It sits atop the [Transport Layer (httpx2)](#3), abstracting away the low-level details of connection management and byte-stream handling.

## System Architecture Overview

The following diagram illustrates how high-level code entities in the `httpx2` package coordinate to execute a request, bridging natural language concepts to concrete code classes.

**Request Lifecycle Entity Map**
```mermaid
graph TD
    User["User Code"] --> Client["httpx2._client.Client"]
    Client -->|1. build_request| Req["httpx2._models.Request"]
    Client -->|2. send| Transport["httpx2._transports.HTTPTransport"]
    Transport -->|3. handle_request| Core["httpcore2._pool.ConnectionPool"]
    Core -->|4. return stream| Response["httpx2._models.Response"]
    Response -->|5. decode| User
    
    subgraph Models ["httpx2._models"]
        Req
        Response
    end
    
    subgraph ClientLayer ["httpx2._client"]
        Client
    end
```
Sources: [src/httpx2/httpx2/_client.py:178-212](), [src/httpx2/httpx2/_models.py:50-51]()

---

## Client and AsyncClient
The `Client` (synchronous) and `AsyncClient` (asynchronous) classes are the primary interfaces for the library. They manage stateful configuration—such as `headers`, `cookies`, and `params`—which are automatically merged into every request made through that instance.

Key features include:
* **State Management**: Clients track whether they are `UNOPENED`, `OPENED`, or `CLOSED` [src/httpx2/httpx2/_client.py:120-132]().
* **Request Methods**: Support for standard verbs like `.get()`, `.post()`, and the generic `.request()` [src/httpx2/httpx2/_client.py:601-630]().
* **Resource Cleanup**: Both support context manager patterns (`with` and `async with`) to ensure connection pools are closed properly [src/httpx2/httpx2/_client.py:560-575]().

For details, see [Client and AsyncClient](#2.1).

Sources: [src/httpx2/httpx2/_client.py:178-212](), [src/httpx2/httpx2/_client.py:601-630](), [docs/advanced/clients.md:29-50]()

---

## Request and Response Models
Requests and responses are represented by the `Request` and `Response` data classes. Unlike simple dictionaries, these models provide structured access to all aspects of an HTTP exchange.

| Entity | Role | Key Attributes |
| :--- | :--- | :--- |
| `Request` | Encapsulates the outgoing message. | `method`, `url`, `headers`, `content`, `extensions` |
| `Response` | Encapsulates the incoming message. | `status_code`, `text`, `json()`, `history`, `elapsed` |

A notable difference from legacy libraries is that `httpx2` uses a explicit `.stream()` interface for streaming responses, ensuring resources are always released [src/httpx2/httpx2/_models.py:338-360](), [docs/advanced/clients.md:179-192]().

For details, see [Request and Response Models](#2.2).

Sources: [src/httpx2/httpx2/_models.py:338-360](), [src/httpx2/httpx2/_models.py:935-960]()

---

## URL Handling and Parsing
The `URL` class provides a normalized, IDNA-supporting representation of a web address. It handles RFC 3986 path joining and query parameter normalization.

* **Immutability**: `URL` objects are immutable; modifications are made via the `.copy_with()` method [src/httpx2/httpx2/_client.py:55-56]().
* **Normalization**: The library automatically handles IDNA/Punycode for internationalized domain names and ensures path components are correctly escaped.

For details, see [URL Handling and Parsing](#2.3).

Sources: [src/httpx2/httpx2/_client.py:55-56](), [src/httpx2/httpx2/_models.py:48-49]()

---

## Request Body Encoding and Content Decoders
The client layer handles the transformation of high-level Python objects into raw bytes for transmission and vice versa.

* **Encoders**: Automatically handles `json=`, `data=` (form data), and `files=` (multipart) parameters via helper modules [src/httpx2/httpx2/_content.py:108-181]().
* **Decoders**: When receiving a response, `httpx2` transparently handles decompression (gzip, deflate, brotli, zstd) and text decoding pipelines [src/httpx2/httpx2/_models.py:15-23]().

For details, see [Request Body Encoding and Content Decoders](#2.4).

Sources: [src/httpx2/httpx2/_content.py:1-50](), [src/httpx2/httpx2/_models.py:14-23]()

---

## Authentication
Authentication in `httpx2` is handled via a generator-based protocol that supports multi-step challenge/response handshakes (such as Digest Auth).

* **Built-in schemes**: `BasicAuth`, `DigestAuth`, and `NetRCAuth` [src/httpx2/httpx2/_client.py:14-14]().
* **Custom Auth**: Developers can implement `Auth` subclasses or use `FunctionAuth` for simple request-signing logic [src/httpx2/httpx2/_client.py:14-14]().

For details, see [Authentication](#2.5).

Sources: [src/httpx2/httpx2/_client.py:14-14](), [src/httpx2/httpx2/_client.py:199-200]()

---

## Advanced Client Configuration
Advanced users can tune the client's behavior through several configuration objects and merging rules:

**Configuration Merging Flow**
```mermaid
graph TD
    Init["httpx2._client.BaseClient.__init__"] -->|Client-level Config| ClientDefaults["Client Defaults (headers, params, cookies)"]
    ReqCall["Client.request() / get()"] -->|Request-level Config| ReqOverrides["Request Overrides"]
    ClientDefaults --> Merging["Configuration Merging Engine"]
    ReqOverrides --> Merging
    Merging -->|Combined Headers/Params| FinalReq["httpx2._models.Request"]
    Merging -->|Priority Override| FinalAuth["httpx2._auth.Auth / Timeout"]
```
Sources: [src/httpx2/httpx2/_client.py:179-206](), [docs/advanced/clients.md:92-125]()

* **Timeout**: Fine-grained control over `connect`, `read`, `write`, and `pool` timeouts [src/httpx2/httpx2/_client.py:23-26]().
* **Limits**: Configuration for connection pool size and keep-alive expiration [src/httpx2/httpx2/_client.py:18-24]().
* **Event Hooks**: Callbacks that trigger on every request or response, useful for logging or instrumentation [src/httpx2/httpx2/_client.py:190-208]().

For details, see [Advanced Client Configuration](#2.6).

Sources: [src/httpx2/httpx2/_client.py:15-27](), [src/httpx2/httpx2/_client.py:179-208]()

---

## Exception Hierarchy
The client layer defines a structured hierarchy of exceptions that inherit from `HTTPError`, wrapping underlying transport and timeout errors.

* **Request & Transport Errors**: Distinguishes between request construction/client errors (`RequestError`) and network/transport failures (`TransportError`).
* **Status & Stream Errors**: Includes `HTTPStatusError` for checking status codes via `raise_for_status()` and streaming/close violations [src/httpx2/httpx2/_models.py:24-32]().

For details, see [Exception Hierarchy](#2.7).

Sources: [src/httpx2/httpx2/_client.py:29-34](), [src/httpx2/httpx2/_models.py:24-32]()

---

