# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/api.md](docs/api.md)
- [docs/async.md](docs/async.md)
- [docs/compatibility.md](docs/compatibility.md)
- [docs/environment_variables.md](docs/environment_variables.md)
- [docs/index.md](docs/index.md)
- [docs/quickstart.md](docs/quickstart.md)
- [mkdocs.yml](mkdocs.yml)
- [src/httpx2/pyproject.toml](src/httpx2/pyproject.toml)

</details>



## Purpose and Scope

This page provides a technical quick-start guide for `httpx2`. It covers installation procedures including optional extras (`http2`, `cli`, `brotli`, `socks`, `ws`, `zstd`), first-request workflows using top-level API functions (`httpx2.get`, `httpx2.post`), underlying data flow through `Client` and `HTTPTransport`, and the compatibility story relative to the legacy `requests` library.

---

## Installation and Optional Extras

The core `httpx2` package is installed via `pip`. It depends on core libraries including `httpcore2`, `anyio`, `truststore`, and `idna` [README.md:136-144](). Optional features are managed via hatch/uv metadata optional-dependencies groups defined in `src/httpx2/pyproject.toml` [src/httpx2/pyproject.toml:56-78]().

| Extra | Feature / Protocol | Dependencies / Implementation Details |
| :--- | :--- | :--- |
| `http2` | HTTP/2 multiplexed streams [README.md:148]() | `h2>=3,<5` [src/httpx2/pyproject.toml:66-68]() |
| `cli` | Command-line interface with rich rendering [README.md:150-151]() | `click>=8.4.2`, `pygments==2.*`, `rich>=10,<16` [src/httpx2/pyproject.toml:61-65]() |
| `brotli` | Brotli decompression [README.md:152]() | `brotli>=1.2.0` (CPython) or `brotlicffi>=1.2.0.2` (non-CPython) [src/httpx2/pyproject.toml:57-60]() |
| `zstd` | Zstandard decompression [README.md:153]() | `backports.zstd>=1.0.0` (Python `<= 3.13`) [src/httpx2/pyproject.toml:76-78](); stdlib on Python 3.14+ [README.md:153]() |
| `socks` | SOCKS proxy routing [README.md:149]() | `socksio==1.*` [src/httpx2/pyproject.toml:69-71]() |
| `ws` | WebSocket protocol support [docs/index.md:109]() | `wsproto>=1.2` [src/httpx2/pyproject.toml:72-74]() |

### Code Entity Mapping: Installation Features to Package Dependencies
```mermaid
graph TD
    ExtraHTTP2["httpx2[http2]"] --> H2Module["h2>=3,<5"]
    ExtraCLI["httpx2[cli]"] --> ClickModule["click>=8.4.2"]
    ExtraCLI --> RichModule["rich>=10,<16"]
    ExtraBrotli["httpx2[brotli]"] --> BrotliModule["brotli / brotlicffi"]
    ExtraSocks["httpx2[socks]"] --> SocksModule["socksio==1.*"]
    ExtraWS["httpx2[wsIndex]"] --> WsModule["wsproto>=1.2"]
    ExtraZstd["httpx2[zstd]"] --> ZstdModule["backports.zstd"]
```
Sources: [README.md:136-154](), [src/httpx2/pyproject.toml:56-78]()

---

## First Requests and Request Execution Flow

`httpx2` exposes top-level functions such as `httpx2.get()`, `httpx2.post()`, and `httpx2.request()` for quick, single-off requests [docs/api.md:11-28](). Under the hood, these instantiate an ephemeral `httpx2.Client`, build an `httpx2.Request`, and delegate transmission to an `HTTPTransport`.

```python
import httpx2

r = httpx2.get('https://www.example.org/')
print(r.status_code)  # 200
print(r.text)         # Unicode text decoded via ContentDecoder pipeline
```
Sources: [README.md:27-39](), [docs/quickstart.md:11-15]()

### Data Flow: Top-Level API to Transport Engine
```mermaid
graph TD
    User["UserCode"] -- "httpx2.get(url)" --> ApiFn["httpx2._api.get()"]
    ApiFn -- "instantiates" --> Client["httpx2.Client"]
    Client -- "build_request()" --> Req["httpx2.Request"]
    Client -- "send(request)" --> Transport["httpx2.HTTPTransport"]
    Transport -- "handle_request()" --> Pool["httpcore2.ConnectionPool"]
    Pool -- "TCP Socket I/O" --> Server["Remote Server"]
```
Sources: [docs/api.md:11-28](), [README.md:27-39]()

---

## Requests-Library Compatibility Story

`httpx2` mimics the API design of `requests` [README.md:55](), but alters several defaults to enforce stricter safety, better performance, and explicit semantics [docs/compatibility.md:1-11]().

### API Behavioral Differences

| Feature | `requests` Behavior | `httpx2` Behavior |
| :--- | :--- | :--- |
| **Redirects** | Followed automatically by default. | **Not followed** unless `follow_redirects=True` [docs/compatibility.md:10-20](). |
| **Client Sessions** | `requests.Session` | `httpx2.Client` [docs/compatibility.md:30-40](). |
| **Timeouts** | Infinite/no timeouts by default. | Strict timeout defaults applied across all network operations [docs/compatibility.md:148-150](). |
| **Streaming** | `stream=True` argument on request. | Explicit `httpx2.stream()` context manager [docs/compatibility.md:131-138](). |
| **Next Redirect** | `response.next` | `response.next_request` [docs/compatibility.md:48-68](). |

### Code Entity Mapping: Requests to HTTPX2 Classes
```mermaid
graph LR
    subgraph RequestsCompatibility ["Legacy Requests API"]
        ReqSession["requests.Session"]
        ReqRequest["requests.Request"]
        ReqResponse["requests.Response"]
        ReqStream["stream=True"]
    end

    subgraph HTTPX2Entities ["httpx2 Core Entities"]
        HpxClient["httpx2.Client"]
        HpxRequest["httpx2.Request"]
        HpxResponse["httpx2.Response"]
        HpxStream["httpx2.stream()"]
    end

    ReqSession -.-> HpxClient
    ReqRequest -.-> HpxRequest
    ReqResponse -.-> HpxResponse
    ReqStream -.-> HpxStream
```
Sources: [docs/compatibility.md:1-195](), [docs/api.md:29-130]()

---

# Page: Project Structure and Workspace

# Project Structure and Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [scripts/check](scripts/check)
- [scripts/lint](scripts/lint)
- [scripts/unasync.py](scripts/unasync.py)
- [src/httpcore2/LICENSE.md](src/httpcore2/LICENSE.md)
- [src/httpcore2/httpcore2/_ssl.py](src/httpcore2/httpcore2/_ssl.py)
- [src/httpcore2/httpcore2/_synchronization.py](src/httpcore2/httpcore2/_synchronization.py)
- [src/httpcore2/pyproject.toml](src/httpcore2/pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page details the repository layout, the `uv` workspace configuration, and the technical strategies used to maintain dual synchronous and asynchronous APIs while supporting a broad Python version matrix across the `httpx2` and `httpcore2` packages.

## Workspace Layout

The `httpx2` project is managed as a `uv` workspace containing two distinct but tightly coupled internal packages located in the `src/` directory. This separation ensures that high-level client logic remains decoupled from the low-level networking engine.

### Package Hierarchy

| Package | Path | Role |
|:---|:---|:---|
| `httpx2` | `src/httpx2` | High-level HTTP client providing `Client` and `AsyncClient`, redirect logic, authentication, and state management. |
| `httpcore2` | `src/httpcore2` | Low-level networking engine handling connection pooling, HTTP/1.1 and HTTP/2 protocols, synchronization primitives, and network backends. |

The workspace is configured in the root `pyproject.toml` file, which defines workspace members under `[tool.uv.workspace]` and wire sources via `[tool.uv.sources]` [pyproject.toml:8-13](). Both packages are defined as workspace members, allowing them to reference each other during development without manual installation [pyproject.toml:8-9]().

### Internal Dependency Graph and Code Entities

The following diagram bridges the high-level workspace architecture to the concrete code entities (`pyproject.toml` configurations and workspace members) found in the codebase.

**Workspace Architecture and Code Entities**
```mermaid
graph TD
    subgraph "WorkspaceRoot"
        Root["pyproject.toml"]
        Lock["uv.lock"]
    end

    subgraph "src/httpx2"
        httpx2_pkg["httpx2 (Package)"]
        httpx2_pypro["src/httpx2/pyproject.toml"]
    end

    subgraph "src/httpcore2"
        httpcore2_pkg["httpcore2 (Package)"]
        httpcore2_pypro["src/httpcore2/pyproject.toml"]
    end

    httpx2_pkg -->|"Depends on"| httpcore2_pkg
    httpx2_pypro -->|"Defines dependency"| httpcore2_pkg
    Root -->|"Manages"| httpx2_pkg
    Root -->|"Manages"| httpcore2_pkg
```
Sources: [pyproject.toml:8-13](), [src/httpcore2/pyproject.toml:1-53](), [uv.lock:19-22]()

---

## Python Version Support Matrix

The project targets modern Python environments while maintaining compatibility back to Python 3.10.

*   **Minimum Version:** Python 3.10 [src/httpcore2/pyproject.toml:23-23]().
*   **Maximum Supported/Tested Version:** Python 3.15 [src/httpcore2/pyproject.toml:44-44]().
*   **Resolution Markers:** The `uv.lock` file defines resolution markers across Python 3.10 through Python 3.15 to ensure correct dependency resolution on diverse runtimes [uv.lock:3-11]().

### Dependency Groups
The workspace defines several dependency groups for development, testing, and documentation in `pyproject.toml`:
*   `dev`: Includes optional extras for both packages (`http2`, `socks`, `brotli`, `zstd`, `cli`) and testing libraries like `pytest`, `trio`, `starlette`, and `trustme` [pyproject.toml:16-38]().
*   `docs`: Documentation generation tools including `zensical` and `mkdocstrings` [pyproject.toml:41-41]().
*   `bench`: Performance benchmarking tools such as `aiohttp`, `pyinstrument`, and conditional `zuvloop` integration [pyproject.toml:42-46]().

Sources: [src/httpcore2/pyproject.toml:23-46](), [pyproject.toml:15-46](), [uv.lock:3-11]()

---

## Code Generation: The `unasync` Strategy

To avoid the maintenance burden of duplicating core engine and test logic for synchronous and asynchronous APIs, `httpx2` employs an "Async-First" development pattern. Code is written using `async/await` in specific directories under `_async/`, and build-time/lint scripts generate the synchronous counterparts in `_sync/`.

### Implementation: `scripts/unasync.py`

The `scripts/unasync.py` script performs regex-based transformations on source and test files. It targets two primary codebases:
1.  **Engine Source:** `src/httpcore2/httpcore2/_async` -> `src/httpcore2/httpcore2/_sync` [scripts/unasync.py:84-88]()
2.  **Test Suite:** `tests/httpcore2/_async` -> `tests/httpcore2/_sync` [scripts/unasync.py:89-93]()

### Transformation Rules and Code Entity Flow
The substitution rules are defined in the `SUBS` table of `scripts/unasync.py`, translating asynchronous primitives like `AsyncLock`, `AsyncEvent`, and `async def` into their synchronous equivalents [scripts/unasync.py:7-31]().

**Code Entity Transformation Flow**
```mermaid
graph LR
    subgraph "AsyncCodeSpace"
        A_def["async def handle_async_request"]
        A_with["async with AsyncLock()"]
        A_await["await stream.aread()"]
    end

    subgraph "TransformationEngine"
        direction TB
        Regex["COMPILED_SUBS"]
        Check["unasync_file_check"]
    end

    subgraph "SyncCodeSpace"
        S_def["def handle_request"]
        S_with["with Lock()"]
        S_read["stream.read()"]
    end

    A_def --> Regex --> S_def
    A_with --> Regex --> S_with
    A_await --> Regex --> S_read
```
Sources: [scripts/unasync.py:7-31](), [scripts/unasync.py:37-43](), [scripts/unasync.py:84-93]()

---

## Package Metadata and Build System

Both workspace packages use `hatchling` as their build backend [src/httpcore2/pyproject.toml:3-7]() and `uv-dynamic-versioning` to synchronize versions dynamically from Git tags [src/httpcore2/pyproject.toml:9-16]().

### Optional Dependencies and Extras
The low-level `httpcore2` package defines optional feature extras for networking backends and protocols:
*   `http2`: Enables HTTP/2 support via `h2` [src/httpcore2/pyproject.toml:50-50]().
*   `socks`: Enables SOCKS proxy support via `socksio` [src/httpcore2/pyproject.toml:51-51]().
*   `trio`: Trio concurrency backend support via `trio` [src/httpcore2/pyproject.toml:52-52]().
*   `asyncio`: AnyIO backend support for asyncio via `anyio` [src/httpcore2/pyproject.toml:53-53]().

### Core Dependencies
`httpcore2` maintains a minimal dependency footprint:
*   `h11`: Mandatory for HTTP/1.1 protocol parsing and state machine handling [src/httpcore2/pyproject.toml:47-47]().
*   `truststore`: Default SSL context integration via `truststore.SSLContext` for system certificate store integration [src/httpcore2/httpcore2/_ssl.py:4-12]().

Sources: [src/httpcore2/pyproject.toml:1-53](), [src/httpcore2/httpcore2/_ssl.py:4-12]()

---

# Page: Migration from httpx and the alias_httpx Shim

# Migration from httpx and the alias_httpx Shim

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/compatibility.md](docs/compatibility.md)
- [docs/environment_variables.md](docs/environment_variables.md)
- [docs/migration.md](docs/migration.md)
- [src/httpcore2/CHANGELOG.md](src/httpcore2/CHANGELOG.md)
- [src/httpx2/CHANGELOG.md](src/httpx2/CHANGELOG.md)
- [src/httpx2/httpx2/__init__.py](src/httpx2/httpx2/__init__.py)
- [src/httpx2/httpx2/_alias.py](src/httpx2/httpx2/_alias.py)
- [tests/httpx2/test_alias.py](tests/httpx2/test_alias.py)
- [tests/httpx2/test_exported_members.py](tests/httpx2/test_exported_members.py)

</details>



This document details the architectural relationship between `httpx2` and the upstream `encode/httpx` project, the implementation of the `alias_httpx()` process-wide import shim (`src/httpx2/httpx2/_alias.py`), the step-by-step migration guide for applications and libraries, and key behavioural differences between the packages.

---

## 1. Fork Relationship and Ecosystem Architecture

`httpx2` is an independent fork of `httpx 0.28.1` maintained by Pydantic, mirroring its low-level transport engine fork `httpcore2` (which forked from `httpcore 1.0.9`) [src/httpcore2/CHANGELOG.md:116-118](). 

Because `httpx2` and `httpcore2` are distributed as distinct Python packages with separate namespace identifiers, they can coexist within the same virtual environment alongside legacy `httpx` and `httpcore` packages [docs/migration.md:36-47](). This enables zero-downtime, incremental migrations across large codebases without requiring a single "flag day" upgrade of all transitive dependencies [docs/migration.md:40-47]().

```mermaid
graph TD
    sub5["Natural Language Space"] --> sub6["Code Entity Space"]
    sub6 --> A["httpx2 Package"]
    sub6 --> B["httpcore2 Package"]
    sub6 --> C["Legacy httpx Package"]
    sub6 --> D["Legacy httpcore Package"]
    
    A -->|"wraps"| B
    C -->|"wraps"| D
    
    classDef default fill:none,stroke:#000,stroke-width:2px;
```

*Sources: [src/httpcore2/CHANGELOG.md:116-118](), [docs/migration.md:36-47]()*

---

## 2. The `alias_httpx()` Shim Implementation

When an application needs to consolidate imports immediately without waiting for every transitive dependency to upgrade, `httpx2` provides the `alias_httpx()` function inside `src/httpx2/httpx2/_alias.py` [src/httpx2/httpx2/_alias.py:58-71](). 

This shim hooks Python's import machinery via `sys.meta_path` using two primary helper classes:
* `_AliasLoader`: Intercepts module creation and execution, ensuring that loaded submodules retain their canonical specs under the hood [src/httpx2/httpx2/_alias.py:14-27]().
* `_AliasFinder`: Implements `importlib.abc.MetaPathFinder` to intercept requests for `httpx` and `httpcore` namespaces and redirect them to `httpx2` and `httpcore2` respectively [src/httpx2/httpx2/_alias.py:29-46]().

```mermaid
graph TD
    sub1["Natural Language Space"] --> sub2["Code Entity Space"]
    sub2 --> A["Application Entrypoint"]
    A -->|Calls| B["alias_httpx() in _alias.py"]
    B -->|Inserts| C["_AliasFinder in sys.meta_path"]
    C -->|Intercepts| D["import httpx / import httpcore"]
    D -->|Resolves To| E["httpx2 / httpcore2 in sys.modules"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```

### Usage Constraints for `alias_httpx()`
1. **Call Order**: Must be invoked at the absolute entrypoint before any module imports `httpx` or `httpcore`. If those modules are already loaded in `sys.modules`, `_alias()` raises a `RuntimeError` [src/httpx2/httpx2/_alias.py:48-52]().
2. **Applications Only**: Restricted to top-level applications; libraries should never invoke this process-wide shim [src/httpx2/httpx2/_alias.py:58-66]().

*Sources: [src/httpx2/httpx2/_alias.py:14-71](), [tests/httpx2/test_alias.py:31-109]()োতে*

---

## 3. Migration Guide and Side-by-Side Coexistence

For codebases migrating directly, the process involves replacing dependency pins and import statements [docs/migration.md:11-24]():

```python
# Before
import httpx
r = httpx.get("https://www.example.org/")

# After
import httpx2
r = httpx2.get("https://www.example.org/")
```

Alternatively, during an initial transitional phase, codebases can alias the import statement [docs/migration.md:26-34]():

```python
import httpx2 as httpx
r = httpx.get("https://www.example.org/")
```

### The Object Boundary Rule
When running `httpx` and `httpx2` side-by-side without the `alias_httpx()` shim, **objects cannot cross package boundaries** [docs/migration.md:66-84](). `httpx2.Client` and `httpx.Client` are distinct Python classes [docs/migration.md:68](). 

```mermaid
graph TD
    sub3["Natural Language Space"] --> sub4["Code Entity Space"]
    sub4 --> A["Your Code Module"]
    sub4 --> B["Legacy Dependency"]
    
    A -->|Instantiates| C["httpx2.AsyncClient"]
    B -->|Expects/Checks| D["isinstance(x, httpx.AsyncClient)"]
    
    C -.->|Type Mismatch Failure| D

    classDef default fill:none,stroke:#000,stroke-width:2px;
```

**Rule of thumb**: The package receiving the object dictates which module it must be instantiated from [docs/migration.md:70-84]().

*Sources: [docs/migration.md:1-127]()*, [tests/httpx2/test_alias.py:31-109]()*

---

## 4. Behavioural Differences and Renames

While the public API surface remains identical to `httpx 0.28.1`, several identifiers and defaults have changed [docs/migration.md:114-124]():

| Concept / Identifier | Legacy `httpx` | Modern `httpx2` |
| :--- | :--- | :--- |
| **Package Import** | `import httpx` | `import httpx2` [docs/migration.md:120]() |
| **Transport Package** | `import httpcore` | `import httpcore2` [docs/migration.md:124]() |
| **CLI Command** | `httpx` | `httpx2` [docs/migration.md:121]() |
| **User-Agent Header** | `python-httpx/<version>` | `python-httpx2/<version>` [docs/migration.md:122]() |
| **Logging Namespace** | `logging.getLogger("httpx")` | `logging.getLogger("httpx2")` [docs/migration.md:123]() |

*Sources: [docs/migration.md:114-127]()*

---

# Page: httpx2 Client Layer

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

# Page: Client and AsyncClient

# Client and AsyncClient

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
- [tests/httpx2/client/test_redirects.py](tests/httpx2/client/test_redirects.py)
- [tests/httpx2/test_api.py](tests/httpx2/test_api.py)
- [tests/httpx2/test_content.py](tests/httpx2/test_content.py)

</details>



## Purpose and Scope
The `Client` (synchronous) and `AsyncClient` (asynchronous) classes serve as the primary high-level interfaces in `httpx2` for executing HTTP requests. They provide persistent configuration, connection pooling, cookie management, and URL-based mount dispatching. This document covers their construction, configuration merging rules, request execution lifecycle (`send`, `stream`, `request`), redirect handling, cookie jar persistence, and the `URLPattern` mount system.

Sources: `[src/httpx2/httpx2/_client.py:1-2238]`, `[docs/advanced/clients.md:1-192]()`

---

## Core Architecture and Inheritance
Both `Client` and `AsyncClient` inherit from `BaseClient` `[src/httpx2/httpx2/_client.py:179-212]()`, which manages shared state such as headers (`Headers`), query parameters (`QueryParams`), cookies (`Cookies`), timeouts (`Timeout`), and authentication (`Auth`). The synchronous `Client` is designed for standard blocking workflows, while `AsyncClient` is optimized for asynchronous loops (`asyncio` or `trio`).

### Client State Lifecycle
Clients progress through three states defined in `ClientState` `[src/httpx2/httpx2/_client.py:116-128]()`:
1. `ClientState.UNOPENED`: Instantiated, but no requests have been sent nor context manager entered.
2. `ClientState.OPENED`: Actively inside a `with`/`async with` block or after sending a request.
3. `ClientState.CLOSED`: Context exited or `.close()` / `.aclose()` explicitly invoked.

### Diagram: Client Architecture and Class Hierarchy
```mermaid
graph TD
    subgraph "httpx2._client"
        BaseClient["BaseClient"]
        Client["Client"]
        AsyncClient["AsyncClient"]
        BaseClient --> Client
        BaseClient --> AsyncClient
    end

    subgraph "Data Models"
        Headers["Headers"]
        Cookies["Cookies"]
        URL["URL"]
        BaseClient --> Headers
        BaseClient --> Cookies
        BaseClient --> URL
    end

    subgraph "Transport Abstraction"
        BaseTransport["BaseTransport"]
        AsyncBaseTransport["AsyncBaseTransport"]
        Client --> BaseTransport
        AsyncClient --> AsyncBaseTransport
    end
```
Sources: `[src/httpx2/httpx2/_client.py:179-212]`, `[src/httpx2/httpx2/_client.py:612-620]`, `[src/httpx2/httpx2/_client.py:1342-1350]()`

---

## Construction and Configuration Merging
Clients accept numerous parameters at construction to define default behavior. When requests are executed, request-level arguments merge with client-level configurations:
- **Additive Merging**: `Headers`, `QueryParams`, and `Cookies` are combined together. Request-level definitions override client-level duplicates `[docs/advanced/clients.md:94-112]()`.
- **Priority Override**: Parameters like `auth`, `timeout`, and `follow_redirects` use request-level values if specified, or fall back to client defaults unless `USE_CLIENT_DEFAULT` is provided `[src/httpx2/httpx2/_client.py:87-107]`, `[docs/advanced/clients.md:114-124]()`.

Sources: `[src/httpx2/httpx2/_client.py:179-211]`, `[docs/advanced/clients.md:76-124]()`

---

## Request Lifecycle Methods: `request`, `send`, and `stream`
Requests can be invoked via high-level helper methods (`.get()`, `.post()`), or explicitly constructed and dispatched via `.request()`, `.send()`, and `.stream()`.

### Diagram: Request Execution Flow
```mermaid
sequenceDiagram
    participant User
    participant C as "Client / AsyncClient"
    participant R as "Request"
    participant T as "BaseTransport / AsyncBaseTransport"

    User->>C: "client.get(url, params=...)"
    C->>C: "build_request('GET', url, ...)"
    activate C
    C->>R: "Instantiate Request"
    R-->>C: "Request instance"
    deactivate C
    C->>C: "send(request)"
    activate C
    C->>C: "_prepare_request(request)"
    C->>T: "handle_request(request) / handle_async_request(request)"
    T-->>C: "Response instance"
    C->>C: "_receive_response(response)"
    deactivate C
    C-->>User: "Response"
```
Sources: `[src/httpx2/httpx2/_client.py:814-845]`, `[src/httpx2/httpx2/_client.py:910-945]`, `[src/httpx2/httpx2/_client.py:1550-1585]()`

### Core Method Details
- **`request()`**: The primary entry point that builds and sends a request for any HTTP method `[src/httpx2/httpx2/_client.py:781-812]()`.
- **`send()`**: Dispatches a pre-built `Request` instance, managing authentication challenges, redirect loops, and history tracking `[src/httpx2/httpx2/_client.py:910-945]()`.
- **`stream()`**: A context manager yielding a `Response` while keeping the underlying transport stream open until block exit `[src/httpx2/httpx2/_client.py:870-908]()`.

Sources: `[src/httpx2/httpx2/_client.py:781-945]()`

---

## Redirect Handling
When `follow_redirects=True`, the client processes `3xx` redirect responses automatically, subject to `max_redirects` (default 20) `[src/httpx2/httpx2/_client.py:21]`, `[src/httpx2/httpx2/_client.py:189]()`.
- **History**: Intermediate redirect responses are recorded in `response.history` `[src/httpx2/httpx2/_models.py:1000-1010]()`.
- **Method Adjustment**: `303 See Other` forces the subsequent request method to `GET`. `301` and `302` preserve the method unless it was a `POST` request.
- **Security**: Sensitive headers such as `Authorization` and `Cookie` are stripped when redirecting across different origins.

Sources: `[src/httpx2/httpx2/_client.py:71-84]`, `[src/httpx2/httpx2/_client.py:189]`, `[tests/httpx2/client/test_redirects.py:120-158]()`

---

## Cookie Management
Clients maintain a persistent `Cookies` container backed by `http.cookiejar.CookieJar` `[src/httpx2/httpx2/_models.py:11]`, `[src/httpx2/httpx2/_client.py:202]()`.
- Responses containing `Set-Cookie` headers automatically update the client's cookie jar.
- Subsequent requests matching domain and path criteria inject corresponding `Cookie` headers automatically.

Sources: `[src/httpx2/httpx2/_client.py:202]`, `[src/httpx2/httpx2/_models.py:11-13]()`

---

## URLPattern Mount System
The `mounts` argument enables routing requests to specialized transports based on URL patterns evaluated by `URLPattern` `[src/httpx2/httpx2/_utils.py:50]()`.
- Proxies configure mounts internally for `http://` and `https://` schemes `[src/httpx2/httpx2/_client.py:644-650]()`.
- Custom transports (such as `ASGITransport`, `WSGITransport`, or `MockTransport`) can be bound to specific URL prefixes `[docs/advanced/transports.md:181-195]()`.

Sources: `[src/httpx2/httpx2/_utils.py:56]`, `[src/httpx2/httpx2/_client.py:640-660]`, `[docs/advanced/transports.md:181-195]()`

---

# Page: Request and Response Models

# Request and Response Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/httpx2/httpx2/_client.py](src/httpx2/httpx2/_client.py)
- [src/httpx2/httpx2/_content.py](src/httpx2/httpx2/_content.py)
- [src/httpx2/httpx2/_models.py](src/httpx2/httpx2/_models.py)
- [src/httpx2/httpx2/_status_codes.py](src/httpx2/httpx2/_status_codes.py)
- [tests/httpx2/client/test_auth.py](tests/httpx2/client/test_auth.py)
- [tests/httpx2/client/test_client.py](tests/httpx2/client/test_client.py)
- [tests/httpx2/client/test_proxies.py](tests/httpx2/client/test_proxies.py)
- [tests/httpx2/models/test_cookies.py](tests/httpx2/models/test_cookies.py)
- [tests/httpx2/models/test_responses.py](tests/httpx2/models/test_responses.py)
- [tests/httpx2/test_main.py](tests/httpx2/test_main.py)
- [tests/httpx2/test_status_codes.py](tests/httpx2/test_status_codes.py)

</details>



This page covers the core data models used in `httpx2` to represent HTTP requests and responses. These models encapsulate everything from URLs and headers to the mechanisms for streaming and decoding content.

## Overview of Models

The `httpx2` library relies on a set of high-level classes defined in `src/httpx2/httpx2/_models.py` and `src/httpx2/httpx2/_urls.py` that provide a user-friendly interface over raw HTTP data.

### Code Entity Mapping

The following diagram maps natural language concepts to the specific classes implemented in the codebase.

**Model Entity Mapping**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["HTTP Request"]
        B["HTTP Response"]
        C["Target Address"]
        D["Metadata"]
        E["Stateful Data"]
    end

    subgraph "Code_Entity_Space"
        A1["Request"]
        B1["Response"]
        C1["URL"]
        D1["Headers"]
        E1["Cookies"]
        F1["QueryParams"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    E --- E1
    C --- F1
```
Sources: [src/httpx2/httpx2/_models.py:50-50](), [src/httpx2/httpx2/_urls.py:19-19]()

---

## The Request Model

The `Request` class represents an outgoing HTTP request. It is typically instantiated automatically by a `Client`, but can be created manually for use with `client.send()`.

### Key Components
- **Method**: An uppercase string (e.g., `"GET"`, `"POST"`) [src/httpx2/httpx2/_models.py:284-285]().
- **URL**: A `URL` instance representing the target [src/httpx2/httpx2/_models.py:286-286]().
- **Headers**: A case-insensitive `Headers` multi-dict [src/httpx2/httpx2/_models.py:287-287]().
- **Stream**: A `SyncByteStream` or `AsyncByteStream` providing the request body [src/httpx2/httpx2/_models.py:290-291]().

### Content Encoding
The request body is prepared via `encode_request`, which handles various input types like `json`, `data` (form-encoded), or `files` (multipart) [src/httpx2/httpx2/_content.py:183-187]().

Sources: [src/httpx2/httpx2/_models.py:273-315](), [src/httpx2/httpx2/_content.py:108-187]()

---

## The Response Model

The `Response` class encapsulates the server's return data, including the status code, headers, and body.

### Status Codes and Phrases
- `status_code`: The integer HTTP status, backed by `codes` [src/httpx2/httpx2/_status_codes.py:30-47]().
- `reason_phrase`: The textual description (e.g., "OK" for 200) [src/httpx2/httpx2/_status_codes.py:49-54]().
- **Helper Properties**: Includes `is_informational`, `is_success`, `is_redirect`, `is_client_error`, and `is_server_error` [src/httpx2/httpx2/_status_codes.py:67-107]().

### Body Access Patterns
`httpx2` provides several ways to interact with the response body, depending on whether the response is buffered or streamed.

| Property / Method | Description | Implementation |
| :--- | :--- | :--- |
| `.content` | Returns the raw `bytes` of the response. | [src/httpx2/httpx2/_models.py:650-664]() |
| `.text` | Returns the response decoded as a `str`. | [src/httpx2/httpx2/_models.py:666-679]() |
| `.json()` | Parses the body as JSON. | [src/httpx2/httpx2/_models.py:698-703]() |
| `.read()` | Buffers the entire response into memory. | [src/httpx2/httpx2/_models.py:628-638]() |
| `.stream()` | Returns a context manager or stream reference. | [src/httpx2/httpx2/_models.py:732-747]() |

### Error Handling
The `raise_for_status()` method checks if the response is an error (4xx or 5xx) and raises an `HTTPStatusError` if so. It requires the `request` to be associated with the response to provide context [src/httpx2/httpx2/_models.py:785-814]().

Sources: [src/httpx2/httpx2/_models.py:510-814](), [src/httpx2/httpx2/_status_codes.py:30-107](), [tests/httpx2/models/test_responses.py:94-150]()

---

## URL and Query Parameters

The `URL` class handles parsing and normalization according to RFC 3986.

- **Normalization**: Schemes and hosts are lowercased; IDNA/Punycode is applied to international domains [src/httpx2/httpx2/_urls.py:47-62]().
- **Immutability**: `QueryParams` are immutable. Modifications like `.set()`, `.add()`, or `.remove()` return a *new* instance [src/httpx2/httpx2/_urls.py:689]().

Sources: [src/httpx2/httpx2/_urls.py:22-129]()

---

## Headers and Cookies

### Headers
The `Headers` class provides a case-insensitive `MutableMapping` interface. It preserves the original casing of keys while allowing lookup by any case [src/httpx2/httpx2/_models.py:138-148]().
- **Sensitive Headers**: Headers like `Authorization` are obfuscated as `[secure]` in the `__repr__` [src/httpx2/httpx2/_models.py:132-139]().
- **Multi-values**: Multiple headers with the same key are joined by commas when accessed via `__getitem__`, or can be retrieved as a list via `.get_list()` [src/httpx2/httpx2/_models.py:204-213]().

### Cookies
The `Cookies` class wraps a `http.cookiejar.CookieJar`. It provides a dict-like interface to access cookies by name and includes logic to handle `CookieConflict` if the same name exists across different domains/paths [src/httpx2/httpx2/_models.py:1011-1050]().

Sources: [src/httpx2/httpx2/_models.py:138-271](), [src/httpx2/httpx2/_models.py:1011-1200]()

---

## Streaming and Iterators

The following diagram illustrates the data flow from the raw transport stream through the `Response` model to the user.

**Response Streaming Data Flow**
```mermaid
sequenceDiagram
    participant T as "HTTPTransport"
    participant S as "ByteStream"
    participant R as "Response"
    participant U as "User_Code"

    U->>R: "response.iter_bytes()"
    R->>S: "__iter__() / __aiter__()"
    S->>T: "Read from Socket"
    T-->>S: "Raw Bytes"
    S-->>R: "Chunked Bytes"
    R-->>U: "yield chunk"
```
Sources: [src/httpx2/httpx2/_models.py:732-783](), [src/httpx2/httpx2/_client.py:130-174]()

### Response Iterators
- `iter_bytes(chunk_size=...)`: Iterates over the raw response body [src/httpx2/httpx2/_models.py:749-760]().
- `iter_text()`: Iterates over decoded strings using the response's encoding [src/httpx2/httpx2/_models.py:762-773]().
- `iter_lines()`: Yields the body line-by-line [src/httpx2/httpx2/_models.py:775-783]().

Sources: [src/httpx2/httpx2/_models.py:732-783](), [src/httpx2/httpx2/_client.py:134-174]()

---

# Page: URL Handling and Parsing

# URL Handling and Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/httpx2/httpx2/_exceptions.py](src/httpx2/httpx2/_exceptions.py)
- [src/httpx2/httpx2/_urlparse.py](src/httpx2/httpx2/_urlparse.py)
- [src/httpx2/httpx2/_urls.py](src/httpx2/httpx2/_urls.py)
- [tests/httpx2/client/test_headers.py](tests/httpx2/client/test_headers.py)
- [tests/httpx2/models/test_queryparams.py](tests/httpx2/models/test_queryparams.py)
- [tests/httpx2/models/test_url.py](tests/httpx2/models/test_url.py)

</details>



This section provides a deep dive into the URL infrastructure of `httpx2`. Unlike many Python libraries that rely solely on the standard library's `urllib.parse`, `httpx2` utilizes a custom internal parsing engine to ensure strict adherence to RFC 3986, robust IDNA/Punycode support, and precise handling of edge cases like trailing question marks [src/httpx2/httpx2/_urlparse.py:1-17]().

## The URL Class

The `httpx2.URL` class is the central data structure for representing and manipulating web addresses [src/httpx2/httpx2/_urls.py:24-84](). It is designed to be immutable; any operation that modifies a URL returns a new instance via the `copy_with` pattern [src/httpx2/httpx2/_urls.py:125-131]().

### Normalization and Components
The `URL` class performs several automatic normalization steps during instantiation:
*   **Scheme and Host**: Always converted to lowercase [src/httpx2/httpx2/_urls.py:47-49]().
*   **Port**: Normalized to `None` if it matches the default port for the scheme (e.g., 80 for `http`, 443 for `https`) [src/httpx2/httpx2/_urls.py:66-72]().
*   **IDNA/Punycode**: The `host` property provides a Unicode representation, while `raw_host` provides the IDNA-encoded byte string [src/httpx2/httpx2/_urls.py:51-64]().

### URL Structure Mapping

| Component | Code Property | Example (`https://user:pass@müller.de:443/path?q=1`) |
| :--- | :--- | :--- |
| **Scheme** | `url.scheme` | `"https"` [src/httpx2/httpx2/_urls.py:133-138]() |
| **Username** | `url.username` | `"user"` (URL decoded) [src/httpx2/httpx2/_urls.py:157-163]() |
| **Password** | `url.password` | `"pass"` (URL decoded) [src/httpx2/httpx2/_urls.py:165-172]() |
| **Host** | `url.host` | `"müller.de"` (Unicode) [src/httpx2/httpx2/_urls.py:175-183]() |
| **Raw Host** | `url.raw_host` | `b"xn--mller-kva.de"` (Punycode) [src/httpx2/httpx2/_urls.py:59-64]() |
| **Port** | `url.port` | `None` (Normalized from 443) [src/httpx2/httpx2/_urls.py:66-72]() |
| **Path** | `url.path` | `"/path"` (URL decoded) [src/httpx2/httpx2/_urls.py:36-36]() |
| **Query** | `url.query` | `b"q=1"` (Raw bytes) [src/httpx2/httpx2/_urls.py:37-37]() |
| **Raw Path** | `url.raw_path` | `b"/path?q=1"` (Target for HTTP request) [src/httpx2/httpx2/_urls.py:38-38]() |

Sources: [src/httpx2/httpx2/_urls.py:24-84](), [src/httpx2/httpx2/_urls.py:133-183]()

## Internal Parsing Engine (`_urlparse`)

`httpx2` implements its own parser in `_urlparse.py` to overcome limitations in `urllib.parse`, specifically regarding RFC 3986 compliance and the distinction between an empty query (`?`) and no query [src/httpx2/httpx2/_urlparse.py:1-17]().

### Validation and Constraints
*   **Max Length**: URLs are restricted to 65,536 characters (`MAX_URL_LENGTH`) to prevent Denial of Service vectors [src/httpx2/httpx2/_urlparse.py:29-29]().
*   **Control Characters**: Any URL containing non-printable ASCII control characters (such as `\n` or `\r`) is rejected with an `InvalidURL` exception [src/httpx2/httpx2/_exceptions.py:51-51]().
*   **Regex-Based Splitting**: The parser uses `URL_REGEX` to split the string into scheme, authority, path, query, and fragment [src/httpx2/httpx2/_urlparse.py:96-110]().

### Component Safe Sets
The parser defines specific "safe" character sets for different URL parts based on WHATWG and RFC standards:
*   **`QUERY_SAFE`**: Excludes ` `, `"`, `#`, `<`, `>` [src/httpx2/httpx2/_urlparse.py:43-45]().
*   **`PATH_SAFE`**: Excludes query-unsafe characters plus `?`, `` ` ``, `{`, `}` [src/httpx2/httpx2/_urlparse.py:47-51]().

### Data Flow: String to URL Object

The following diagram bridges the natural language space (raw string inputs) to code entity spaces across `_urlparse.py` and `_urls.py`.

Title: "URL Parsing Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        InputStr[""https://example.com/path?a=b""]
    end

    subgraph "CodeEntitySpace:_urlparse.py"
        urlparse["urlparse()"]
        URL_REGEX["URL_REGEX"]
        ParseResult["ParseResult"]
    end

    subgraph "CodeEntitySpace:_urls.py"
        URLClass["URL"]
        URI_Ref["self._uri_reference"]
    end

    InputStr --> urlparse
    urlparse --> URL_REGEX
    URL_REGEX --> ParseResult
    ParseResult --> URLClass
    URLClass --> URI_Ref
```
Sources: [src/httpx2/httpx2/_urlparse.py:201-220](), [src/httpx2/httpx2/_urls.py:125-131]()

## QueryParams and Immutability

Query parameters are managed via the `QueryParams` class. While it provides a dict-like interface, it is designed to handle multiple values for the same key (multidict) and is strictly immutable [tests/httpx2/models/test_queryparams.py:86-96](). Direct mutation attempts such as `q["a"] = "456"` or `q.update(...)` raise `RuntimeError`. Instead, modification methods like `set()`, `add()`, `remove()`, and `merge()` return a new `QueryParams` instance [tests/httpx2/models/test_queryparams.py:98-122]().

### The `copy_with` Pattern
To modify a URL or its parameters, `httpx2` uses the `copy_with` pattern:
```python
base_url = httpx2.URL("https://api.example.com/v1")
auth_url = base_url.copy_with(path="/v1/login", params={"temp": "true"})
```
Sources: [src/httpx2/httpx2/_urls.py:125-131](), [src/httpx2/httpx2/_urlparse.py:174-186]()

## RFC 3986 Joining and Resolution

`httpx2` follows RFC 3986 for resolving relative URLs against a base URL. This logic is encapsulated within the `URL` constructor and the `_urlparse` module [src/httpx2/httpx2/_urlparse.py:1-17]().

### Parsing Logic Association

This diagram associates conceptual URL components with their exact regex patterns and validation routines in `_urlparse.py`.

Title: "URL Component Parsing Entities"
```mermaid
graph LR
    subgraph "ConceptualSpace"
        S["Scheme"]
        A["Authority"]
        P["Path"]
        Q["Query"]
    end

    subgraph "CodeEntitySpace:_urlparse.py"
        CR_S["COMPONENT_REGEX['scheme']"]
        AR["AUTHORITY_REGEX"]
        CR_P["COMPONENT_REGEX['path']"]
        QS["QUERY_SAFE"]
    end

    S --- CR_S
    A --- AR
    P --- CR_P
    Q --- QS

    AR --> IP["ipaddress.ip_address"]
    AR --> IDNA["idna.encode/decode"]
```
Sources: [src/httpx2/httpx2/_urlparse.py:115-137](), [src/httpx2/httpx2/_urlparse.py:141-145]()

## Error Handling

Invalid URLs do not return `None`; they raise specific exceptions defined in `_exceptions.py` and `_urls.py`:
*   **`InvalidURL`**: Raised when the URL string violates RFC 3986, exceeds `MAX_URL_LENGTH`, or contains illegal control characters [src/httpx2/httpx2/_exceptions.py:51-51]().
*   **`TypeError`**: Raised if the `URL` constructor receives invalid keyword argument types (e.g., passing an unexpected type to `path`) [src/httpx2/httpx2/_urls.py:102-113]().

Sources: [src/httpx2/httpx2/_exceptions.py:51-51](), [src/httpx2/httpx2/_urls.py:102-113]()

---

# Page: Request Body Encoding and Content Decoders

# Request Body Encoding and Content Decoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/httpx2/httpx2/_client.py](src/httpx2/httpx2/_client.py)
- [src/httpx2/httpx2/_content.py](src/httpx2/httpx2/_content.py)
- [src/httpx2/httpx2/_decoders.py](src/httpx2/httpx2/_decoders.py)
- [src/httpx2/httpx2/_models.py](src/httpx2/httpx2/_models.py)
- [src/httpx2/httpx2/_multipart.py](src/httpx2/httpx2/_multipart.py)
- [tests/httpx2/models/test_whatwg.py](tests/httpx2/models/test_whatwg.py)
- [tests/httpx2/test_decoders.py](tests/httpx2/test_decoders.py)
- [tests/httpx2/test_multipart.py](tests/httpx2/test_multipart.py)
- [tests/test_benchmark.py](tests/test_benchmark.py)

</details>



This page covers the internal mechanisms used by `httpx2` to prepare request bodies for transmission and to decompress response bodies during reception. Request encoding is handled primarily by `_content.py` and `_multipart.py`, while response decompression is managed through a pipeline of specialized decoders in `_decoders.py`.

## Request Body Encoding

When a user initiates a request, `httpx2` must transform various Python types (dictionaries, strings, iterables, files) into a stream of bytes suitable for the transport layer. This process is centralized in the `encode_request` function [src/httpx2/httpx2/_content.py:183-187]().

### Encoding Logic Flow

The library selects an encoding strategy based on the parameters passed to the `Request` object:

1.  **Raw Content**: Handled via `encode_content`. It supports `str`, `bytes`, and both sync/async iterables. If a file-like object is provided, it attempts to determine the `Content-Length` via `peek_filelike_length` [src/httpx2/httpx2/_content.py:108-135]().
2.  **URL-Encoded Form Data**: Used when `data` is a mapping. It uses `urllib.parse.urlencode` and sets the `Content-Type` to `application/x-www-form-urlencoded` [src/httpx2/httpx2/_content.py:137-149]().
3.  **Multipart Form Data**: Triggered when `files` is provided. It uses the `MultipartStream` class to interleave form fields and file data [src/httpx2/httpx2/_content.py:151-156]().
4.  **JSON**: Handled via `encode_json`, which uses `json.dumps` and sets the `Content-Type` to `application/json` [src/httpx2/httpx2/_content.py:175-181]().

### Data Flow: Request Encoding

The following diagram illustrates how high-level Python types are transformed into `SyncByteStream` or `AsyncByteStream` entities.

**Title: Request Encoding Pipeline**
```mermaid
graph TD
    subgraph "Input Space"
        JSON["json={'key': 'val'}"]
        DATA["data={'key': 'val'}"]
        FILES["files={'file': io.BytesIO}"]
        RAW["content=b'raw'"]
    end

    subgraph "Encoding Logic (_content.py)"
        E_JSON["encode_json()"]
        E_URL["encode_urlencoded_data()"]
        E_MULTI["encode_multipart_data()"]
        E_RAW["encode_content()"]
    end

    subgraph "Code Entities"
        BS["ByteStream"]
        IBS["IteratorByteStream"]
        AIBS["AsyncIteratorByteStream"]
        MS["MultipartStream"]
    end

    JSON --> E_JSON --> BS
    DATA --> E_URL --> BS
    FILES --> E_MULTI --> MS
    RAW --> E_RAW
    E_RAW --> BS
    E_RAW --> IBS
    E_RAW --> AIBS
```
Sources: [src/httpx2/httpx2/_content.py:108-187](), [src/httpx2/httpx2/_multipart.py:68-156]()

### Multipart Implementation

The `MultipartStream` class manages the complex task of streaming large file uploads without loading them entirely into memory. It breaks the body into `DataField` [src/httpx2/httpx2/_multipart.py:68]() and `FileField` [src/httpx2/httpx2/_multipart.py:104]() objects. 

- **Boundary Generation**: A random boundary is generated if not provided [src/httpx2/httpx2/_multipart.py:54-65]().
- **Streaming**: Both sync and async iteration yield chunks, allowing the transport to pull data from the disk and push it to the network efficiently [src/httpx2/httpx2/_multipart.py:68-185]().

Sources: [src/httpx2/httpx2/_multipart.py:68-185]()

---

## Content Decoders

When a response is received with a `Content-Encoding` header, `httpx2` automatically decompresses the body using the `ContentDecoder` pipeline.

### Supported Encodings

| Encoding | Decoder Class | Dependency |
| :--- | :--- | :--- |
| `gzip` | `GZipDecoder` | Standard Library (`zlib`) |
| `deflate` | `DeflateDecoder` | Standard Library (`zlib`) |
| `br` | `BrotliDecoder` | `brotli` or `brotlicffi` |
| `zstd` | `ZstdDecompressor` / `ZstdError` | Standard Library or `backports.zstd` |
| `identity`| `IdentityDecoder` | None |

Sources: [src/httpx2/httpx2/_decoders.py:31-155]()

### Decoding Pipeline Architecture

Decoders are designed to be streaming-friendly. They implement a `decode(data)` method that returns decompressed chunks and a `flush()` method to signal the end of the stream [src/httpx2/httpx2/_decoders.py:83-89]().

**Title: Response Decompression Pipeline**
```mermaid
graph LR
    subgraph "Network Layer"
        RAW_BYTES["Raw Compressed Bytes"]
    end

    subgraph "Decoding Logic (_decoders.py)"
        MULTI["MultiDecoder"]
        GZ["GZipDecoder"]
        BR["BrotliDecoder"]
        ZSTD["ZstdDecompressor"]
    end

    subgraph "Response Model"
        CONTENT["Response.content (bytes)"]
        ITER["Response.iter_bytes()"]
    end

    RAW_BYTES --> MULTI
    MULTI --> GZ
    MULTI --> BR
    MULTI --> ZSTD
    GZ --> CONTENT
    BR --> ITER
    ZSTD --> ITER
```
Sources: [src/httpx2/httpx2/_decoders.py:31-155](), [tests/httpx2/test_decoders.py:58-138]()

### Multi-Encoding Support

The `MultiDecoder` allows for multiple encodings to be applied in sequence (e.g., `Content-Encoding: gzip, br`). It maintains a list of decoders and passes data through them in reverse order of the header list to correctly unwind the compression layers.

- **Error Handling**: If decompression fails, a `DecodingError` is raised [src/httpx2/httpx2/_decoders.py:16]().

### Specialized Decoder Behaviors

- **Deflate**: The `DeflateDecoder` handles both standard zlib headers and raw deflate streams by attempting a fallback to `-zlib.MAX_WBITS` if the first attempt fails [src/httpx2/httpx2/_decoders.py:103-132]().
- **Brotli**: Dynamically switches between `brotli` and `brotlicffi` depending on which package is installed in the environment [src/httpx2/httpx2/_decoders.py:156-197]().

Sources: [src/httpx2/httpx2/_decoders.py:16-197](), [tests/httpx2/test_decoders.py:21-138]()

---

# Page: Authentication

# Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advanced/authentication.md](docs/advanced/authentication.md)
- [docs/advanced/event-hooks.md](docs/advanced/event-hooks.md)
- [docs/advanced/resource-limits.md](docs/advanced/resource-limits.md)
- [docs/advanced/ssl.md](docs/advanced/ssl.md)
- [docs/advanced/text-encodings.md](docs/advanced/text-encodings.md)
- [docs/advanced/timeouts.md](docs/advanced/timeouts.md)
- [src/httpx2/httpx2/_auth.py](src/httpx2/httpx2/_auth.py)
- [src/httpx2/httpx2/_transports/asgi.py](src/httpx2/httpx2/_transports/asgi.py)
- [src/httpx2/httpx2/_types.py](src/httpx2/httpx2/_types.py)
- [src/httpx2/httpx2/_utils.py](src/httpx2/httpx2/_utils.py)
- [tests/httpx2/client/test_auth.py](tests/httpx2/client/test_auth.py)
- [tests/httpx2/client/test_proxies.py](tests/httpx2/client/test_proxies.py)
- [tests/httpx2/models/test_cookies.py](tests/httpx2/models/test_cookies.py)
- [tests/httpx2/test_auth.py](tests/httpx2/test_auth.py)
- [tests/httpx2/test_utils.py](tests/httpx2/test_utils.py)

</details>



The purpose and scope of this page is to document all authentication schemes provided by the `httpx2` library (`BasicAuth`, `DigestAuth`, `NetRCAuth`, and `FunctionAuth`), along with the generator-based `Auth` flow protocol used for multi-step challenge/response handshakes, custom authentication handlers, and request/response body access requirements.

## Core Concepts and the Auth Flow Protocol

Authentication in `httpx2` is centered around the `Auth` base class [src/httpx2/httpx2/_auth.py:22-33](). Instead of simple header injection, `httpx2` uses a **generator-based flow protocol**. This allows an authentication class to:
1. Inspect a request.
2. Yield the request to be sent.
3. Receive the resulting response.
4. Decide whether to yield a subsequent request (e.g., after receiving a `401 Unauthorized` challenge).

### The Auth State Machine

The following diagram illustrates the data flow between the `Client` and the `Auth` flow generator.

**Authentication Flow Logic**
```mermaid
sequenceDiagram
    participant C as Client / AsyncClient
    participant A as Auth.auth_flow()
    participant S as Server

    C->>A: "next(flow) with initial Request"
    A-->>C: "yield Request (with Auth headers)"
    C->>S: "send(Request)"
    S-->>C: "Response (e.g. 401 Challenge)"
    C->>A: "flow.send(Response)"
    Note over A: "Inspects Response headers"
    A-->>C: "yield Request (with signed credentials)"
    C->>S: "send(Request)"
    S-->>C: "Response (200 OK)"
    C->>A: "flow.send(Response)"
    A-->>C: "StopIteration"
    Note over C: "Returns final Response to user"
```
Sources: [src/httpx2/httpx2/_auth.py:38-60](), [src/httpx2/httpx2/_auth.py:62-106]()

## Supported Authentication Schemes

### BasicAuth
Implements standard HTTP Basic Authentication (RFC 7617). It encodes the username and password into a Base64 string and injects the `Authorization: Basic ...` header into the initial request [src/httpx2/httpx2/_auth.py:122-140]().

### DigestAuth
Implements HTTP Digest Authentication (RFC 7616). This is a multi-step flow where the client first sends an unauthenticated request, receives a `401` with a nonce and realm, and then calculates a cryptographic hash to send in a second request [src/httpx2/httpx2/_auth.py:169-206](). It supports algorithms including MD5, SHA-256, and SHA-512 [src/httpx2/httpx2/_auth.py:170-179]().

### NetRCAuth
Automatically loads credentials from a `.netrc` file based on the request's hostname [src/httpx2/httpx2/_auth.py:141-161](). It uses the standard library `netrc` module to parse the file [src/httpx2/httpx2/_auth.py:149-151]().

### FunctionAuth
A wrapper that allows a simple callable to act as an authentication handler. The function takes a `Request` and returns a modified `Request` [src/httpx2/httpx2/_auth.py:109-119]().

| Class | Type | Multi-step? | I/O Required? |
| :--- | :--- | :--- | :--- |
| `BasicAuth` | Header Injection | No | No |
| `DigestAuth` | Challenge/Response | Yes | No |
| `NetRCAuth` | Config Lookup | No | Yes (File) |
| `FunctionAuth` | Callable Wrapper | No | Depends on callable |

Sources: [src/httpx2/httpx2/_auth.py:19]()

## Implementation Detail: Auth Flow Methods

The `Auth` base class provides three primary entry points to accommodate different execution environments:

1. **`auth_flow(request)`**: The core generator logic. It should not perform blocking I/O [src/httpx2/httpx2/_auth.py:38-60]().
2. **`sync_auth_flow(request)`**: Used by `Client`. By default, it iterates through `auth_flow`. It handles reading the request/response bodies if `requires_request_body` or `requires_response_body` are set [src/httpx2/httpx2/_auth.py:62-83]().
3. **`async_auth_flow(request)`**: Used by `AsyncClient`. It provides an `AsyncGenerator` interface and handles asynchronous body reading via `await request.aread()` [src/httpx2/httpx2/_auth.py:85-106]().

**Entity Mapping: Auth to Request Lifecycle**
```mermaid
graph TD
    subgraph "Code Entity Space"
        Client["httpx2.Client"]
        AsyncClient["httpx2.AsyncClient"]
        AuthBase["httpx2.Auth"]
        FlowGen["auth_flow()"]
        SyncFlow["sync_auth_flow()"]
        AsyncFlow["async_auth_flow()"]
    end

    subgraph "Request Lifecycle"
        ReqObj["httpx2.Request"]
        SendCall["Transport.handle_request()"]
        RespObj["httpx2.Response"]
    end

    Client -->|calls| SyncFlow
    AsyncClient -->|calls| AsyncFlow
    SyncFlow -->|iterates| FlowGen
    AsyncFlow -->|iterates| FlowGen
    FlowGen -->|modifies| ReqObj
    ReqObj --> SendCall
    SendCall --> RespObj
    RespObj -->|fed back to| FlowGen
```
Sources: [src/httpx2/httpx2/_auth.py:22-106](), [src/httpx2/httpx2/_models.py:12]()

## Custom Authentication Handlers

Developers can implement custom logic by subclassing `Auth`.

### Handling Bodies
If an authentication scheme requires a signature based on the request body (like HMAC), the class must set `requires_request_body = True`. This ensures the client buffers the stream into memory before the flow begins [src/httpx2/httpx2/_auth.py:35](), [src/httpx2/httpx2/_auth.py:69-70]().

### Handling Challenges
For schemes requiring response body inspection (e.g., parsing a JSON error for a specific token), set `requires_response_body = True` [src/httpx2/httpx2/_auth.py:36]().

### Example: Multi-request Auth
```python
class TokenExchangeAuth(httpx2.Auth):
    def auth_flow(self, request):
        # 1. Attempt original request
        response = yield request
        
        # 2. If unauthorized, get a token
        if response.status_code == 401:
            token_req = httpx2.Request("POST", "https://auth.example.com/token")
            token_resp = yield token_req
            token = token_resp.json()["access_token"]
            
            # 3. Retry original request with token
            request.headers["Authorization"] = f"Bearer {token}"
            yield request
```
Sources: [docs/advanced/authentication.md:153-183](), [src/httpx2/httpx2/_auth.py:38-60]()

## Internal Data Flow: DigestAuth Example

The `DigestAuth` implementation demonstrates the complexity the flow protocol manages. It tracks `_nonce_count` to prevent replay attacks and parses challenges using internal parsing mechanisms [src/httpx2/httpx2/_auth.py:181-206]().

**DigestAuth Internal Flow**
```mermaid
graph LR
    Start["Start"] --> InitReq["Request (No Auth)"]
    InitReq -->|yield| ClientSend["Client.send()"]
    ClientSend -->|401 Response| Parse["Parse Challenge"]
    Parse --> Calc["Build Auth Header"]
    Calc --> RetryReq["Request (with Digest Header)"]
    RetryReq -->|yield| FinalSend["Client.send()"]
    FinalSend -->|200 Response| End["Success"]
```
Sources: [src/httpx2/httpx2/_auth.py:187-206](), [tests/httpx2/test_auth.py:44-63]()

---

# Page: Advanced Client Configuration

# Advanced Client Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [docs/advanced/authentication.md](docs/advanced/authentication.md)
- [docs/advanced/event-hooks.md](docs/advanced/event-hooks.md)
- [docs/advanced/extensions.md](docs/advanced/extensions.md)
- [docs/advanced/resource-limits.md](docs/advanced/resource-limits.md)
- [docs/advanced/ssl.md](docs/advanced/ssl.md)
- [docs/advanced/text-encodings.md](docs/advanced/text-encodings.md)
- [docs/advanced/timeouts.md](docs/advanced/timeouts.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/logging.md](docs/logging.md)
- [src/httpx2/httpx2/_api.py](src/httpx2/httpx2/_api.py)
- [src/httpx2/httpx2/_config.py](src/httpx2/httpx2/_config.py)
- [tests/httpx2/client/test_event_hooks.py](tests/httpx2/client/test_event_hooks.py)
- [tests/httpx2/client/test_queryparams.py](tests/httpx2/client/test_queryparams.py)
- [tests/httpx2/test_config.py](tests/httpx2/test_config.py)

</details>



This page details the advanced configuration options available for `httpx2.Client` and `httpx2.AsyncClient`. It covers how the library manages fine-grained timeouts via `httpx2.Timeout` [src/httpx2/httpx2/_config.py:78-156](), connection pool resource limits via `httpx2.Limits` [src/httpx2/httpx2/_config.py:157-175](), lifecycle event hooks, text encoding and auto-detection, and the extension dictionary used to pass metadata to the underlying `httpcore2` transport layer [docs/advanced/extensions.md:3-5]().

---

## Timeout Configuration (`Timeout`)

`httpx2` enforces timeouts by default to prevent requests from hanging indefinitely [docs/advanced/timeouts.md:1-4](). The default timeout is 5 seconds [docs/advanced/timeouts.md:36-36]().

### The `Timeout` Class
Timeouts are managed via the `httpx2.Timeout` class [src/httpx2/httpx2/_config.py:78-156](). This class categorizes network inactivity into four distinct phases:

| Phase | Description | Exception |
| :--- | :--- | :--- |
| `connect` | Maximum time to establish a socket connection. | `ConnectTimeout` |
| `read` | Maximum time to wait for a chunk of data from the server. | `ReadTimeout` |
| `write` | Maximum time to wait for a chunk of data to be sent to the server. | `WriteTimeout` |
| `pool` | Maximum time to wait for a connection from the pool. | `PoolTimeout` |

### Configuration Patterns
The `Timeout` constructor supports several initialization patterns [src/httpx2/httpx2/_config.py:99-141]():

```python
# 5s timeout on all operations (Default)
timeout = httpx2.Timeout(5.0) 

# No timeouts
timeout = httpx2.Timeout(None)

# Specific connect timeout, 5s for others
timeout = httpx2.Timeout(5.0, connect=10.0)

# Granular control via tuple (connect, read, write, pool)
timeout = httpx2.Timeout((5.0, 5.0, 5.0, 5.0))
```

Sources: [src/httpx2/httpx2/_config.py:78-156](), [docs/advanced/timeouts.md:41-61](), [tests/httpx2/test_config.py:92-152]()

---

## Resource Limits Configuration (`Limits`)

Connection pooling is governed by the `httpx2.Limits` dataclass [src/httpx2/httpx2/_config.py:157-175](). These limits prevent resource exhaustion by capping concurrent connections and managing the lifecycle of idle connections.

### Limits Parameters
* `max_connections`: Total concurrent connections allowed (Default: `None`, or unlimited unless specified) [src/httpx2/httpx2/_config.py:172-172]().
* `max_keepalive_connections`: Maximum number of idle connections kept in the pool (Default: `None`) [src/httpx2/httpx2/_config.py:173-173]().
* `keepalive_expiry`: Duration (seconds) an idle connection remains open (Default: `5.0`) [src/httpx2/httpx2/_config.py:174-174]().

### Code Entity Mapping: Configuration to Transport
The following diagram illustrates how `Limits` and `Timeout` objects flow from the high-level `Client` into the `httpcore2` layer.

Title: "Client Configuration Data Flow"
```mermaid
graph TD
    subgraph "UserSpace"
        A["httpx2.Client"]
        L["httpx2.Limits"]
        T["httpx2.Timeout"]
    end

    subgraph "InternalConfigurationLayer"
        C["httpx2._config.Limits"]
        CT["httpx2._config.Timeout"]
    end

    subgraph "TransportEngineLayer"
        P["httpcore2.ConnectionPool"]
        REQ["Request.extensions['timeout']"]
    end

    A -->|"contains"| L
    A -->|"contains"| T
    L --> C
    T --> CT
    C -->|"limits param"| P
    CT -->|"converted to dict"| REQ
```

Sources: [src/httpx2/httpx2/_config.py:157-175](), [docs/advanced/resource-limits.md:1-13]()

---

## Event Hooks

Event hooks allow for global interception of the request/response lifecycle. Hooks must be provided as a list of callables.

* **`request`**: Executed after preparation but before network transmission.
* **`response`**: Executed after receiving the response but before returning it to the user.

### Implementation Requirements
When using `AsyncClient`, all hook callables **must** be `async def` functions. Hooks can modify the `request` or `response` objects in-place.

Sources: [tests/httpx2/client/test_event_hooks.py:1-50]()

---

## Text Encoding and Auto-detection

`httpx2` uses the `charset` parameter in the `Content-Type` header to decode `response.text` [docs/advanced/text-encodings.md:3-3](). If missing, it defaults to `utf-8` [docs/advanced/text-encodings.md:5-5]().

### Explicit and Auto-detection
1. **Explicit Default**: Set `default_encoding` to a string (e.g., `"shift-jis"`) on the `Client` [docs/advanced/text-encodings.md:32-32]().
2. **Auto-detection**: Set `default_encoding` to a callable that accepts bytes and returns a string [docs/advanced/text-encodings.md:43-46](). This is typically used with libraries like `chardet` or `charset-normalizer` [docs/advanced/text-encodings.md:47-51]().

Sources: [docs/advanced/text-encodings.md:1-75]()

---

## Extensions Dictionary

Extensions provide a mechanism to pass untyped metadata through the transport stack to `httpcore2` [docs/advanced/extensions.md:3-5](). They are stored in a dictionary on the `Request` and `Response` objects.

### Key Request Extensions
* **`timeout`**: A dictionary containing `connect`, `read`, `write`, and `pool` floats. This is how `httpx2` internalizes timeout logic for the transport [docs/advanced/extensions.md:121-140]().
* **`sni_hostname`**: Used to provide a specific hostname for SSL verification when connecting to an IP address [docs/advanced/extensions.md:100-105]().
* **`target`**: Overrides the HTTP request target (e.g., for `OPTIONS *` or non-standard path escaping) [docs/advanced/extensions.md:141-152]().
* **`trace`**: Installs a callback to monitor low-level `httpcore2` events [docs/advanced/extensions.md:34-38]().

### Trace Event Flow
The `trace` extension allows visibility into the state machine transitions of the underlying connections.

Title: "Transport Tracing Logic"
```mermaid
sequenceDiagram
    participant U as UserCallback
    participant C as httpx2.Client
    participant T as httpcore2.ConnectionPool
    participant H as httpcore2.HTTP11Connection

    U->>C: "Register trace extension"
    C->>T: "handle_request(extensions={'trace': log})"
    T->>U: "'connection.connect_tcp.started'"
    T->>H: "send_request_headers()"
    H->>U: "'http11.send_request_headers.started'"
    H->>U: "'http11.send_request_headers.complete'"
```

Sources: [docs/advanced/extensions.md:1-180]()

---

# Page: Exception Hierarchy

# Exception Hierarchy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/exceptions.md](docs/exceptions.md)
- [docs/sse.md](docs/sse.md)
- [scripts/build](scripts/build)
- [src/httpcore2/httpcore2/_api.py](src/httpcore2/httpcore2/_api.py)
- [src/httpcore2/httpcore2/_backends/anyio.py](src/httpcore2/httpcore2/_backends/anyio.py)
- [src/httpcore2/httpcore2/_backends/base.py](src/httpcore2/httpcore2/_backends/base.py)
- [src/httpcore2/httpcore2/_exceptions.py](src/httpcore2/httpcore2/_exceptions.py)
- [src/httpx2/httpx2/_exceptions.py](src/httpx2/httpx2/_exceptions.py)
- [src/httpx2/httpx2/_urls.py](src/httpx2/httpx2/_urls.py)
- [tests/httpx2/client/test_headers.py](tests/httpx2/client/test_headers.py)
- [tests/httpx2/models/test_url.py](tests/httpx2/models/test_url.py)
- [tests/httpx2/test_exceptions.py](tests/httpx2/test_exceptions.py)

</details>



## Purpose and Scope

This page documents the exception tree in `httpx2` (`src/httpx2/httpx2/_exceptions.py`) and its underlying relationship with the low-level engine `httpcore2` (`src/httpcore2/httpcore2/_exceptions.py`). It covers the inheritance structure of `HTTPError`, `RequestError`, `TransportError`, timeout families, network errors, protocol errors, client status errors, and stream errors, alongside the exception mapping mechanisms used during transport execution.

Sources: `src/httpx2/httpx2/_exceptions.py:1-281` [src/httpx2/httpx2/_exceptions.py](), `src/httpcore2/httpcore2/_exceptions.py:1-85` [src/httpcore2/httpcore2/_exceptions.py]()

---

## The `httpx2` Exception Tree

All exceptions raised by `httpx2` inherit from the base class `HTTPError` (`src/httpx2/httpx2/_exceptions.py:85`). The hierarchy splits into request-issuing errors (`RequestError`), status errors (`HTTPStatusError`), client configuration/url formatting issues (`InvalidURL`, `CookieConflict`), and streaming operational errors (`StreamError`).

```mermaid
classDiagram
    direction TB
    class HTTPError {
        +Request request
    }
    class RequestError {
        +Request request
    }
    class TransportError {
    }
    class TimeoutException {
    }
    class NetworkError {
    }
    class ProtocolError {
    }
    class HTTPStatusError {
        +Response response
    }
    class StreamError {
    }

    HTTPError <|-- RequestError
    HTTPError <|-- HTTPStatusError
    HTTPError <|-- InvalidURL
    HTTPError <|-- CookieConflict
    HTTPError <|-- StreamError

    RequestError <|-- TransportError
    RequestError <|-- DecodingError
    RequestError <|-- TooManyRedirects

    TransportError <|-- TimeoutException
    TransportError <|-- NetworkError
    TransportError <|-- ProtocolError
    TransportError <|-- ProxyError
    TransportError <|-- UnsupportedProtocol
    TransportError <|-- SSEError

    TimeoutException <|-- ConnectTimeout
    TimeoutException <|-- ReadTimeout
    TimeoutException <|-- WriteTimeout
    TimeoutException <|-- PoolTimeout

    NetworkError <|-- ConnectError
    NetworkError <|-- ReadError
    NetworkError <|-- WriteError
    NetworkError <|-- CloseError

    ProtocolError <|-- LocalProtocolError
    ProtocolError <|-- RemoteProtocolError

    StreamError <|-- StreamConsumed
    StreamError <|-- StreamClosed
    StreamError <|-- ResponseNotRead
    StreamError <|-- RequestNotRead
```
*Figure 1: Complete class inheritance diagram of `httpx2` exceptions.*

Sources: `src/httpx2/httpx2/_exceptions.py:1-281` [src/httpx2/httpx2/_exceptions.py](), `docs/exceptions.md:1-40` [docs/exceptions.md]()

---

## Low-Level Engine Exceptions (`httpcore2`)

The `httpcore2` package defines its own lightweight exception set in `src/httpcore2/httpcore2/_exceptions.py:21-85`. These map directly to the corresponding concepts in network IO (timeouts, connection drops, protocol violations).

```mermaid
graph TD
    subgraph "CodeEntitySpace_Httpcore2"
        HE["httpcore2._exceptions"]
        H_TE["TimeoutException"]
        H_NE["NetworkError"]
        H_PE["ProtocolError"]
        H_CE["ConnectionNotAvailable"]
        H_PX["ProxyError"]
        H_UP["UnsupportedProtocol"]
    end

    subgraph "CodeEntitySpace_Httpx2"
        X_TE["httpx2.TimeoutException"]
        X_NE["httpx2.NetworkError"]
        X_PE["httpx2.ProtocolError"]
        X_PX["httpx2.ProxyError"]
        X_UP["httpx2.UnsupportedProtocol"]
    end

    H_TE --> X_TE
    H_NE --> X_NE
    H_PE --> X_PE
    H_PX --> X_PX
    H_UP --> X_UP
```
*Figure 2: Mapping relationship between `httpcore2` and `httpx2` exception symbols.*

Sources: `src/httpcore2/httpcore2/_exceptions.py:1-85` [src/httpcore2/httpcore2/_exceptions.py](), `tests/httpx2/test_exceptions.py:14-34` [tests/httpx2/test_exceptions.py]()

---

## Exception Mapping and Translation Pipeline

When low-level network operations execute via backend drivers (such as `AnyIOBackend` in `src/httpcore2/httpcore2/_backends/anyio.py`), raw backend exceptions like `TimeoutError`, `anyio.BrokenResourceError`, or `ssl.SSLError` are caught and translated into `httpcore2` exceptions using the `map_exceptions` context manager (`src/httpcore2/httpcore2/_exceptions.py:10`).

```mermaid
sequenceDiagram
    participant User as Client/App
    participant Trans as HTTPTransport
    participant Backend as AnyIOBackend
    participant Stream as AnyIOStream

    User->>Trans: client.get()
    Trans->>Backend: connect_tcp() / stream.read()
    Backend->>Stream: await stream.receive()
    Stream--x Backend: raises anyio.BrokenResourceError
    Note over Backend: map_exceptions({anyio.BrokenResourceError: ReadError})
    Backend--x Trans: raises httpcore2.ReadError
    Note over Trans: Transport translates httpcore2 -> httpx2
    Trans--x User: raises httpx2.ReadError
```
*Figure 3: Exception translation data flow across network backends and transport layers.*

Sources: `src/httpcore2/httpcore2/_exceptions.py:10-19` [src/httpcore2/httpcore2/_exceptions.py](), `src/httpcore2/httpcore2/_backends/anyio.py:27-53` [src/httpcore2/httpcore2/_backends/anyio.py]()

---

## Key Exception Classes and Attributes

### `HTTPError`
The base class for all exceptions raised by API interactions (`src/httpx2/httpx2/_exceptions.py:85`). It exposes a `.request` property which raises a `RuntimeError` if unassigned, or returns the associated `Request` object.

### `HTTPStatusError`
Raised when calling `response.raise_for_status()` on responses with `4xx` or `5xx` status codes (`src/httpx2/httpx2/_exceptions.py:269`). It holds both `.request` and `.response` instances.

### `StreamError`
Base class for errors relating to invalid stream access state (`src/httpx2/httpx2/_exceptions.py:27`), such as `StreamConsumed`, `StreamClosed`, `ResponseNotRead`, and `RequestNotRead`.

Sources: `src/httpx2/httpx2/_exceptions.py:85-281` [src/httpx2/httpx2/_exceptions.py](), `tests/httpx2/test_exceptions.py:50-60` [tests/httpx2/test_exceptions.py]()

---

# Page: Transport Layer (httpx2)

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

# Page: Default HTTP Transport

# Default HTTP Transport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advanced/clients.md](docs/advanced/clients.md)
- [docs/advanced/proxies.md](docs/advanced/proxies.md)
- [docs/advanced/transports.md](docs/advanced/transports.md)
- [docs/http2.md](docs/http2.md)
- [docs/third_party_packages.md](docs/third_party_packages.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [src/httpx2/httpx2/_transports/default.py](src/httpx2/httpx2/_transports/default.py)

</details>



The default HTTP transport layer in `httpx2` provides the core bridge between high-level client models and the low-level networking engine, `httpcore2`. It manages connection pooling, handles protocol configurations like HTTP/1.1 and HTTP/2, configures proxy routing and local socket binding, and translates low-level network errors into the `httpx2` exception hierarchy.

## Overview

The `HTTPTransport` and `AsyncHTTPTransport` classes are the primary implementations of `BaseTransport` and `AsyncBaseTransport` [src/httpx2/httpx2/_transports/default.py:131-132](). They wrap `httpcore2` connection pools (`ConnectionPool` and `AsyncConnectionPool`), translating `httpx2.Request` objects into arguments accepted by the underlying engine and returning `httpx2.Response` streams.

### Component Architecture

The following diagram maps the high-level system components to their concrete code entities across `httpx2` and `httpcore2`.

**Transport Layer Context**
```mermaid
graph TD
    Client["Client / AsyncClient"] -->|".send(request)"| Transport["HTTPTransport / AsyncHTTPTransport"]
    Transport -->| "contextmanager" | ExcMap["map_httpcore_exceptions()"]
    Transport -->| "request()" | Pool["ConnectionPool / AsyncConnectionPool"]
    Transport -->| "request()" | Proxy["HTTPProxy / SOCKSProxy"]
```
Sources: [src/httpx2/httpx2/_transports/default.py:92-116](), [src/httpx2/httpx2/_transports/default.py:131-216]()

---

## Configuration and Initialization

Transports are typically instantiated automatically by the `Client`, but they can be initialized explicitly for advanced tuning such as local address binding, connection retries, or Unix Domain Sockets [docs/advanced/transports.md:7-10]().

### Key Parameters

| Parameter | Code Type / Default | Description |
| :--- | :--- | :--- |
| `verify` | `ssl.SSLContext \| str \| bool = True` | SSL verification settings [src/httpx2/httpx2/_transports/default.py:134](). |
| `cert` | `CertTypes \| None = None` | Client-side certificates for mTLS [src/httpx2/httpx2/_transports/default.py:135](). |
| `trust_env` | `bool = True` | Whether to read environment variables for configuration [src/httpx2/httpx2/_transports/default.py:136](). |
| `http1` | `bool = True` | Enable or disable HTTP/1.1 support [src/httpx2/httpx2/_transports/default.py:137](). |
| `http2` | `bool = False` | Enable or disable HTTP/2 support [src/httpx2/httpx2/_transports/default.py:138](). |
| `limits` | `Limits = DEFAULT_LIMITS` | Connection pool limits (`max_connections`, `max_keepalive_connections`, `keepalive_expiry`) [src/httpx2/httpx2/_transports/default.py:139](). |
| `proxy` | `ProxyTypes \| None = None` | Proxy configuration URL or object [src/httpx2/httpx2/_transports/default.py:140](). |
| `uds` | `str \| None = None` | Path to a Unix Domain Socket [src/httpx2/httpx2/_transports/default.py:141](). |
| `local_address` | `str \| None = None` | Binds outgoing connections to a local IP address [src/httpx2/httpx2/_transports/default.py:142](). |
| `retries` | `int = 0` | Number of retries on connection errors/timeouts [src/httpx2/httpx2/_transports/default.py:143](). |
| `socket_options` | `Iterable[SOCKET_OPTION] \| None = None` | Custom socket options [src/httpx2/httpx2/_transports/default.py:144](). |

Sources: [src/httpx2/httpx2/_transports/default.py:132-145](), [docs/advanced/transports.md:17-24]()

---

## Proxy Support

The transport initializes different `httpcore2` proxy wrappers depending on the proxy scheme configured:

1. **No Proxy**: Instantiates `httpcore2.ConnectionPool` (or async equivalent) [src/httpx2/httpx2/_transports/default.py:151-163]().
2. **HTTP/HTTPS Proxy**: Instantiates `httpcore2.HTTPProxy`, supporting both forwarding and tunneling via the `CONNECT` method [src/httpx2/httpx2/_transports/default.py:164-182](), [docs/advanced/proxies.md:52-63]().
3. **SOCKS Proxy**: Instantiates `httpcore2.SOCKSProxy`, which requires the optional `socksio` package to be installed [src/httpx2/httpx2/_transports/default.py:183-207]().

Sources: [src/httpx2/httpx2/_transports/default.py:151-216](), [docs/advanced/proxies.md:68-83]()

---

## Request Lifecycle and Data Flow

When `handle_request` or `handle_async_request` is invoked on `HTTPTransport` or `AsyncHTTPTransport`, execution flows through exception mapping, pool dispatch, and stream encapsulation.

### Data Flow Sequence

**Request Lifecycle Sequence**
```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Transport as "HTTPTransport"
    participant ContextMgr as "map_httpcore_exceptions"
    participant Pool as "ConnectionPool"
    
    Client->>Transport: "handle_request(request)"
    Transport->>ContextMgr: "enter context"
    ContextMgr->>Pool: "request(method, url, headers, stream)"
    Pool-->>ContextMgr: "(status, headers, stream, extensions)"
    ContextMgr-->>Transport: "raw response tuple"
    Transport->>Transport: "Wrap stream in ResponseStream"
    Transport-->>Client: "Response"
```
Sources: [src/httpx2/httpx2/_transports/default.py:92-116](), [src/httpx2/httpx2/_transports/default.py:218-243]()

---

## Error Handling

The transport layer maps low-level `httpcore2` exceptions into the `httpx2` exception tree using `map_httpcore_exceptions()` [src/httpx2/httpx2/_transports/default.py:92-116]().

| httpcore2 Exception | httpx2 Exception |
| :--- | :--- |
| `httpcore2.TimeoutException` | `httpx2.TimeoutException` [src/httpx2/httpx2/_transports/default.py:75]() |
| `httpcore2.ConnectTimeout` | `httpx2.ConnectTimeout` [src/httpx2/httpx2/_transports/default.py:76]() |
| `httpcore2.ReadTimeout` | `httpx2.ReadTimeout` [src/httpx2/httpx2/_transports/default.py:77]() |
| `httpcore2.WriteTimeout` | `httpx2.WriteTimeout` [src/httpx2/httpx2/_transports/default.py:78]() |
| `httpcore2.PoolTimeout` | `httpx2.PoolTimeout` [src/httpx2/httpx2/_transports/default.py:79]() |
| `httpcore2.NetworkError` | `httpx2.NetworkError` [src/httpx2/httpx2/_transports/default.py:80]() |
| `httpcore2.ConnectError` | `httpx2.ConnectError` [src/httpx2/httpx2/_transports/default.py:81]() |
| `httpcore2.ReadError` | `httpx2.ReadError` [src/httpx2/httpx2/_transports/default.py:82]() |
| `httpcore2.WriteError` | `httpx2.WriteError` [src/httpx2/httpx2/_transports/default.py:83]() |
| `httpcore2.ProxyError` | `httpx2.ProxyError` [src/httpx2/httpx2/_transports/default.py:84]() |
| `httpcore2.UnsupportedProtocol` | `httpx2.UnsupportedProtocol` [src/httpx2/httpx2/_transports/default.py:85]() |
| `httpcore2.ProtocolError` | `httpx2.ProtocolError` [src/httpx2/httpx2/_transports/default.py:86]() |
| `httpcore2.LocalProtocolError` | `httpx2.LocalProtocolError` [src/httpx2/httpx2/_transports/default.py:87]() |
| `httpcore2.RemoteProtocolError` | `httpx2.RemoteProtocolError` [src/httpx2/httpx2/_transports/default.py:88]() |

Sources: [src/httpx2/httpx2/_transports/default.py:71-89](), [src/httpx2/httpx2/_transports/default.py:92-116]()

---

# Page: ASGI and WSGI Transports

# ASGI and WSGI Transports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/httpx2/httpx2/_auth.py](src/httpx2/httpx2/_auth.py)
- [src/httpx2/httpx2/_transports/asgi.py](src/httpx2/httpx2/_transports/asgi.py)
- [src/httpx2/httpx2/_transports/wsgi.py](src/httpx2/httpx2/_transports/wsgi.py)
- [src/httpx2/httpx2/_types.py](src/httpx2/httpx2/_types.py)
- [src/httpx2/httpx2/_utils.py](src/httpx2/httpx2/_utils.py)
- [tests/httpx2/models/test_requests.py](tests/httpx2/models/test_requests.py)
- [tests/httpx2/test_asgi.py](tests/httpx2/test_asgi.py)
- [tests/httpx2/test_auth.py](tests/httpx2/test_auth.py)
- [tests/httpx2/test_utils.py](tests/httpx2/test_utils.py)
- [tests/httpx2/test_wsgi.py](tests/httpx2/test_wsgi.py)

</details>



The ASGI and WSGI transports in `httpx2` provide mechanisms to dispatch requests directly to Python web applications in-process, entirely bypassing network socket creation and TCP/IP loopback overhead. These classes implement the `BaseTransport` and `AsyncBaseTransport` contracts, translating `httpx2.Request` instances into the protocol-compliant environment structures expected by ASGI and WSGI servers.

*   **`ASGITransport`**: Implements `AsyncBaseTransport` to interface with asynchronous ASGI 3.0 applications [src/httpx2/httpx2/_transports/asgi.py:59-79]().
*   **`WSGITransport`**: Implements `BaseTransport` to interface with synchronous WSGI applications [src/httpx2/httpx2/_transports/wsgi.py:43-72]().

---

## Overview and Purpose

By invoking application callables directly, these transports optimize test execution speeds and eliminate the requirement for an external server process during functional and unit testing.

### Request Data Flow: Client to App

The following diagram illustrates the path a request takes from the high-level client through the transport abstraction down to the target web application.

Title: Transport Direct Dispatch Logic
```mermaid
graph TD
    subgraph "Client Layer"
        AsyncClient["AsyncClient / Client"]
    end

    subgraph "Transport Layer"
        ASGITransport["ASGITransport"]
        WSGITransport["WSGITransport"]
    end

    subgraph "Application Layer"
        ASGIApp["_ASGIApp"]
        WSGIApp["WSGIApplication"]
    end

    AsyncClient -- "handle_async_request()" --> ASGITransport
    AsyncClient -- "handle_request()" --> WSGITransport

    ASGITransport -- "scope, receive, send" --> ASGIApp
    WSGITransport -- "environ, start_response" --> WSGIApp

    ASGIApp -- "ASGIResponseStream" --> ASGITransport
    WSGIApp -- "WSGIByteStream" --> WSGITransport
```
Sources: [src/httpx2/httpx2/_transports/asgi.py:93-178](), [src/httpx2/httpx2/_transports/wsgi.py:88-145]()

---

## ASGITransport Implementation

`ASGITransport` is defined in `src/httpx2/httpx2/_transports/asgi.py` [src/httpx2/httpx2/_transports/asgi.py:59]() and handles the asynchronous ASGI 3.0 specification protocol.

### ASGI Scope Construction

When `handle_async_request(request)` is executed [src/httpx2/httpx2/_transports/asgi.py:93](), the transport initializes an ASGI `scope` dictionary [src/httpx2/httpx2/_transports/asgi.py:97-110]():
*   `type`: Set to `"http"` [src/httpx2/httpx2/_transports/asgi.py:98]().
*   `asgi`: Version dictionary `{"version": "3.0"}` [src/httpx2/httpx2/_transports/asgi.py:99]().
*   `headers`: Raw header byte pairs normalized to lowercase `(k.lower(), v)` [src/httpx2/httpx2/_transports/asgi.py:102]().
*   `raw_path`: Extracted from the URL path, excluding query parameters [src/httpx2/httpx2/_transports/asgi.py:105]().
*   `client`: Configured via the transport's `client` parameter tuple [src/httpx2/httpx2/_transports/asgi.py:86](), [src/httpx2/httpx2/_transports/asgi.py:108]().

### Receive and Send Protocols

The transport manages communication with the application via two closures:
1.  `receive()`: Pulls chunks asynchronously from `request.stream`. When exhausted, it yields `{"type": "http.request", "body": b"", "more_body": False}` [src/httpx2/httpx2/_transports/asgi.py:125-137]().
2.  `send()`: Captures incoming messages. `http.response.start` stores the status code and headers; `http.response.body` accumulates response fragments into `body_parts` and manages the completion event [src/httpx2/httpx2/_transports/asgi.py:139-159]().

### Code Entity Mapping: ASGI

Title: ASGITransport Protocol Bridge
```mermaid
sequenceDiagram
    participant AsyncClient as "AsyncClient"
    participant ASGITransport as "ASGITransport"
    participant ASGIResponseStream as "ASGIResponseStream"
    participant _ASGIApp as "_ASGIApp"

    AsyncClient->>ASGITransport: handle_async_request(request)
    activate ASGITransport
    ASGITransport->>ASGITransport: "Build scope dictionary"
    ASGITransport->_ASGIApp: app(scope, receive, send)
    activate _ASGIApp
    _ASGIApp->>ASGITransport: receive()
    ASGITransport-->>_ASGIApp: "http.request message"
    _ASGIApp->>ASGITransport: send(http.response.start)
    _ASGIApp->>ASGITransport: send(http.response.body)
    deactivate _ASGIApp
    ASGITransport->>ASGIResponseStream: "Wrap body_parts"
    ASGITransport-->>AsyncClient: Response(status_code, headers, stream)
    deactivate ASGITransport
```
Sources: [src/httpx2/httpx2/_transports/asgi.py:51-178]()

---

## WSGITransport Implementation

`WSGITransport` is defined in `src/httpx2/httpx2/_transports/wsgi.py` [src/httpx2/httpx2/_transports/wsgi.py:43]() and provides synchronous application dispatch following PEP 3333.

### WSGI Environ Construction

In `handle_request(request)` [src/httpx2/httpx2/_transports/wsgi.py:88](), the request content is fully read into an `io.BytesIO` stream assigned to `wsgi.input` [src/httpx2/httpx2/_transports/wsgi.py:89-90](). Headers are normalized by converting keys to uppercase, prefixing with `HTTP_` (excluding `CONTENT_TYPE` and `CONTENT_LENGTH`), and replacing hyphens with underscores [src/httpx2/httpx2/_transports/wsgi.py:112-116]().

### Response Handling

The transport defines `start_response` to capture status strings and response headers [src/httpx2/httpx2/_transports/wsgi.py:122-132](). The application's iterable output is wrapped in a `WSGIByteStream` [src/httpx2/httpx2/_transports/wsgi.py:30-41]().

### Code Entity Mapping: WSGI

Title: WSGITransport Entity Map
```mermaid
graph LR
    subgraph "Transport Layer"
        WSGITransport["WSGITransport"]
        WSGIByteStream["WSGIByteStream"]
    end

    subgraph "WSGI Specification"
        WSGIApplication["WSGIApplication"]
    end

    WSGITransport -- "environ + start_response" --> WSGIApplication
    WSGIApplication -- "Iterable[bytes]" --> WSGIByteStream
```
Sources: [src/httpx2/httpx2/_transports/wsgi.py:30-41](), [src/httpx2/httpx2/_transports/wsgi.py:74-145]()

---

## Error Handling

Both transports accept a `raise_app_exceptions` boolean configuration parameter (defaulting to `True`) [src/httpx2/httpx2/_transports/asgi.py:84](), [src/httpx2/httpx2/_transports/wsgi.py:77]().

| Feature | `ASGITransport` Behavior | `WSGITransport` Behavior |
| :--- | :--- | :--- |
| **Exception Raised** | Re-raises application exceptions directly if `raise_app_exceptions` is `True` [src/httpx2/httpx2/_transports/asgi.py:163-164](). | Re-raises captured `exc_info[1]` if `raise_app_exceptions` is `True` [src/httpx2/httpx2/_transports/wsgi.py:139-140](). |
| **Exception Suppressed** | Sets `status_code = 500` and completes the response [src/httpx2/httpx2/_transports/asgi.py:167-170](). | Returns the response generated up to the point of failure. |

Sources: [src/httpx2/httpx2/_transports/asgi.py:160-175](), [src/httpx2/httpx2/_transports/wsgi.py:133-145]()

---

## Use in Testing

Web applications can be tested by passing the app callable directly to the client constructor, which automatically instantiates the appropriate transport.

### Testing Examples

*   **ASGI Testing**: Pass an ASGI app to `AsyncClient(app=...)` [tests/httpx2/test_asgi.py:98-102]().
*   **WSGI Testing**: Pass a WSGI app to `Client(app=...)` [tests/httpx2/test_wsgi.py:90-92]().

Request streaming support differs between the two:
*   `ASGITransport` supports true asynchronous streaming of request bodies via the `receive` protocol [src/httpx2/httpx2/_transports/asgi.py:125-137]().
*   `WSGITransport` requires buffering the full request body into memory via `request.read()` because `wsgi.input` expects a synchronous file-like stream [src/httpx2/httpx2/_transports/wsgi.py:89-90]().

Sources: [tests/httpx2/test_asgi.py:1-226](), [tests/httpx2/test_wsgi.py:1-216]()

---

# Page: Mock Transport and Testing Utilities

# Mock Transport and Testing Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/httpcore2/httpcore2/_utils.py](src/httpcore2/httpcore2/_utils.py)
- [src/httpx2/httpx2/_transports/mock.py](src/httpx2/httpx2/_transports/mock.py)
- [tests/httpcore2/test_models.py](tests/httpcore2/test_models.py)
- [tests/httpx2/client/test_async_client.py](tests/httpx2/client/test_async_client.py)
- [tests/httpx2/conftest.py](tests/httpx2/conftest.py)

</details>



The `httpx2` library provides a robust suite of testing utilities designed to facilitate both unit testing of application code and integration testing of the library itself. These tools range from `MockTransport`, which allows developers to simulate network responses without actual I/O, to a comprehensive `TestServer` infrastructure used for end-to-end verification.

---

## Mock Transport (`MockTransport`)

`MockTransport` is a specialized transport class defined in `src/httpx2/httpx2/_transports/mock.py` that intercepts requests and returns responses based on a provided handler function. It inherits from both `AsyncBaseTransport` and `BaseTransport`, making it fully compatible with both synchronous `Client` and asynchronous `AsyncClient` [src/httpx2/httpx2/_transports/mock.py:15-15]().

### Implementation Details

`MockTransport` accepts a `handler` argument during initialization [src/httpx2/httpx2/_transports/mock.py:16-17](). The handler can be a synchronous or asynchronous callable:
- **`SyncHandler`**: `typing.Callable[[Request], Response]` [src/httpx2/httpx2/_transports/mock.py:8-8]()
- **`AsyncHandler`**: `typing.Callable[[Request], typing.Coroutine[None, None, Response]]` [src/httpx2/httpx2/_transports/mock.py:9-9]()

When a request is handled:
1. For synchronous requests via `handle_request()`, `request.read()` is invoked to ensure the request body is fully consumed, followed by synchronous execution of `self.handler(request)` [src/httpx2/httpx2/_transports/mock.py:19-27]().
2. For asynchronous requests via `handle_async_request()`, `await request.aread()` is called, and if the handler returns a coroutine object, it is awaited [src/httpx2/httpx2/_transports/mock.py:29-40]().

### Data Flow: Mocking a Request

**Mock Request Lifecycle**
```mermaid
sequenceDiagram
    participant C as "httpx2.Client"
    participant MT as "MockTransport"
    participant H as "SyncHandler"
    
    C->>MT: "handle_request(request)"
    activate MT
    MT->>MT: "request.read()"
    MT->>H: "handler(request)"
    activate H
    H-->>MT: "httpx2.Response"
    deactivate H
    MT-->>C: "response"
    deactivate MT
```
Sources: [src/httpx2/httpx2/_transports/mock.py:19-40]()

---

## Test Infrastructure and Conftest

The `httpx2` test suite utilizes a feature-rich `tests/httpx2/conftest.py` containing fixtures for SSL/TLS generation, environment scrubbing, and a local ASGI-based testing server.

### TestServer and ASGI Application

`TestServer` is a subclass of `uvicorn.Server` used to host a local server during integration tests [tests/httpx2/conftest.py:216-216](). It exposes a `.url` property and safely overrides signal handling [tests/httpx2/conftest.py:217-223]().

The test suite also defines an ASGI `app` router that simulates various endpoint behaviors [tests/httpx2/conftest.py:58-77]():
- `/slow_response`: Delays responses using `await sleep(1.0)` to test read timeouts [tests/httpx2/conftest.py:102-111]().
- `/status/{code}`: Returns configurable HTTP status codes [tests/httpx2/conftest.py:127-137]().
- `/echo_body`: Accumulates and echoes the raw request body bytes [tests/httpx2/conftest.py:139-156]().
- `/echo_headers`: Returns request headers formatted as JSON [tests/httpx2/conftest.py:177-187]().

### SSL Fixtures (`trustme`)

The test suite uses `trustme` to issue on-the-fly Certificate Authorities (CA) and leaf certificates for secure connection verification without external dependencies.

| Fixture | Description | Source |
|:---|:---|:---|
| `cert_authority` | Session-scoped `trustme.CA` instance. | [tests/httpx2/conftest.py:194-196]() |
| `localhost_cert` | Leaf certificate issued for `localhost`. | [tests/httpx2/conftest.py:199-202]() |
| `cert_pem_file` | Temporary file path for the certificate chain PEM. | [tests/httpx2/conftest.py:204-208]() |
| `cert_private_key_file` | Temporary file path for the private key PEM. | [tests/httpx2/conftest.py:210-214]() |

Sources: [tests/httpx2/conftest.py:1-214]()

---

## Testing Patterns

### Mounting Transports

Tests frequently use the `mounts` parameter in `Client` or `AsyncClient` to route specific URL patterns to specialized transports like `MockTransport`, `ASGITransport`, or `WSGITransport`.

**Entity Mapping: Transport Mounting**
```mermaid
graph TD
    subgraph "Client Layer"
        Client["httpx2.Client"]
        AsyncClient["httpx2.AsyncClient"]
    end

    subgraph "Routing Entities"
        URLPattern["httpx2._utils.URLPattern"]
        Mounts["mounts dict"]
    end

    subgraph "Transport Entities"
        Mock["MockTransport"]
        ASGI["ASGITransport"]
        WSGI["WSGITransport"]
        Default["HTTPTransport"]
    end

    Client --> Mounts
    AsyncClient --> Mounts
    Mounts --> URLPattern
    URLPattern -- "matches" --> Mock
    URLPattern -- "matches" --> ASGI
    URLPattern -- "default" --> Default
```
Sources: [src/httpx2/httpx2/_transports/__init__.py:1-15](), [tests/httpx2/test_utils.py:122-157]()

### Environment Isolation

The `clean_environ` fixture is an `autouse` fixture that ensures environment variables (such as `HTTP_PROXY`, `HTTPS_PROXY`, and `SSL_CERT_FILE`) do not leak between test cases [tests/httpx2/conftest.py:35-49](). It targets variables specified in the `ENVIRONMENT_VARIABLES` set [tests/httpx2/conftest.py:24-32]().

Sources: [tests/httpx2/conftest.py:24-49]()

---

# Page: Emscripten / Pyodide Support

# Emscripten / Pyodide Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advanced/emscripten.md](docs/advanced/emscripten.md)
- [docs/overrides/pyodide.html](docs/overrides/pyodide.html)
- [src/httpx2/httpx2/_transports/__init__.py](src/httpx2/httpx2/_transports/__init__.py)
- [src/httpx2/pyproject.toml](src/httpx2/pyproject.toml)

</details>



## Purpose and Scope

This document details the architecture and mechanisms supporting the execution of `httpx2` within WebAssembly (Wasm) / Emscripten environments, specifically via Pyodide or emscripten-forge [docs/advanced/emscripten.md:5-11](). It covers conditional package resolution through hatch metadata hooks, dynamic transport selection via platform checks in `src/httpx2/httpx2/_transports/__init__.py`, underlying request execution models (`fetch` vs `XMLHttpRequest` vs JSPI), and browser-imposed limitations that result in silenced transport configurations and `UserWarning` emissions [src/httpx2/pyproject.toml:46-54](), [src/httpx2/httpx2/_transports/__init__.py:8-18](), [docs/advanced/emscripten.md:24-39]().

Sources: [src/httpx2/pyproject.toml:46-54](), [src/httpx2/httpx2/_transports/__init__.py:1-18](), [docs/advanced/emscripten.md:5-39]()

---

## Dependency Selection and Platform Verification

When packaging or installing `httpx2` for WebAssembly targets, normal low-level networking dependencies such as `httpcore2`, `truststore`, and `anyio` are omitted in favor of the browser-native JavaScript fetch bindings [src/httpx2/pyproject.toml:46-54](). 

The metadata hooks configured in `src/httpx2/pyproject.toml` evaluate `sys_platform` during dependency resolution:

| Platform Condition | Selected Dependencies / Exclusions |
| :--- | :--- |
| `sys_platform != 'emscripten'` | `truststore>=0.10`, `httpcore2=={{ version }}`, `anyio>=4.10` [src/httpx2/pyproject.toml:48-50]() |
| `sys_platform == 'emscripten' and python_version >= '3.12'` | `httpx2-jsfetch` (omits `httpcore2` and `anyio`) [src/httpx2/pyproject.toml:51-51]() |

At runtime, `src/httpx2/httpx2/_transports/__init__.py` enforces Python version compatibility and maps transport classes dynamically:

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Environment & Platform Evaluation"]
        A["Emscripten Browser Runtime"] --> B{"sys.platform == 'emscripten'?"}
        B -- Yes --> C{"Python Version >= 3.12?"}
        C -- No --> D[Raise RuntimeError]
        C -- Yes --> E["Select httpx2-jsfetch Transports"]
        B -- No --> F["Select Default httpcore2 Transports"]
    end

    subgraph CodeEntitySpace ["Code Entity Implementation"]
        E --> G["JavascriptFetchTransport -> HTTPTransport"]
        E --> H["AsyncJavascriptFetchTransport -> AsyncHTTPTransport"]
        F --> I["src/httpx2/httpx2/_transports/default.py::HTTPTransport"]
        F --> J["src/httpx2/httpx2/_transports/default.py::AsyncHTTPTransport"]
    end

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:2px
```

Sources: [src/httpx2/pyproject.toml:46-54](), [src/httpx2/httpx2/_transports/__init__.py:1-18]()

---

## Transport Plumbing and Request Execution

Under normal Python environments, `httpx2` delegates socket operations and connection pooling to `httpcore2`. Under Emscripten, network requests are routed entirely through the enclosing JavaScript runtime using `httpx2-jsfetch` [docs/advanced/emscripten.md:7-12]().

### Request Execution Strategies

The underlying transport delegates requests differently depending on whether the call is asynchronous or synchronous:

1. **Asynchronous Requests**: Always utilize the browser's native JavaScript `fetch` API via `AsyncJavascriptFetchTransport` [docs/advanced/emscripten.md:12-14]().
2. **Synchronous Requests**:
   * **JSPI (JavaScript Promise Integration)**: If supported by the runtime, synchronous calls execute via `fetch` with stack switching [docs/advanced/emscripten.md:14-18]().
   * **Synchronous XMLHttpRequest (`XHR`)**: In standard browser environments lacking JSPI, fallback occurs to synchronous `XMLHttpRequest` [docs/advanced/emscripten.md:18-20]().
   * **Node.js Environment**: Synchronous requests fail unless JSPI is active; Node.js does not support synchronous `XHR` [docs/advanced/emscripten.md:20-22]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Request Lifecycle Flow"]
        K["httpx2.get() or client.send()"] --> L{"Is Async or Sync?"}
        L -- Async --> M["AsyncJavascriptFetchTransport"]
        L -- Sync --> N{"JSPI Supported?"}
        N -- Yes --> O["fetch() with Stack Switching"]
        N -- No --> P{"Runtime Environment?"}
        P -- Browser --> Q["Synchronous XMLHttpRequest"]
        P -- Node.js --> R["Raise Execution Error"]
    end

    subgraph CodeEntitySpace ["Code Entity Execution"]
        M --> S["httpx2_jsfetch::AsyncJavascriptFetchTransport"]
        O --> T["httpx2_jsfetch::JavascriptFetchTransport"]
        Q --> T
    end

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:2px
```

Sources: [src/httpx2/httpx2/_transports/__init__.py:12-15](), [docs/advanced/emscripten.md:12-23]()

---

## Browser Limitations and Silenced Configurations

Because all networking, security verification, and proxy routing are handled by the browser's security sandbox and JavaScript engine, `httpx2` loses direct control over several low-level transport parameters [docs/advanced/emscripten.md:24-31](). 

Attempting to configure transport options that depend on direct socket or connection pool access will trigger a `UserWarning`, and the parameter will be ignored [docs/advanced/emscripten.md:36-39]():

| Ignored Parameter | Reason in Emscripten Context |
| :--- | :--- |
| `verify` | Certificate handling and root stores are managed exclusively by the browser [docs/advanced/emscripten.md:29()] |
| `cert` | Client-side certificates are governed by browser profile stores |
| `http2` | HTTP/2 framing is managed by the enclosing browser network stack |
| `limits` | Connection pooling and keep-alive limits are controlled by the browser engine [docs/advanced/emscripten.md:27-28()] |
| `proxy` | Proxy routing is handled transparently by the host browser settings [docs/advanced/emscripten.md:26-27()] |
| `uds` | Unix domain sockets are unavailable in browser Wasm runtimes |
| `local_address` | Local socket binding is restricted by the JavaScript sandbox |
| `retries` | Low-level transport retry policies are superseded by browser network drivers |
| `socket_options` | TCP socket-level socket options cannot be set via Wasm |

> **Note on Timeouts**: Timeouts will not function correctly on the main browser thread unless the runtime supports JSPI, because synchronous browser `XMLHttpRequest` calls do not support timeout configurations [docs/advanced/emscripten.md:32-34]().

Sources: [docs/advanced/emscripten.md:24-39]()

---

# Page: httpcore2 — Low-Level Networking Engine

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

# Page: Connection Pool

# Connection Pool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/httpcore2/docs/connection-pools.md](src/httpcore2/docs/connection-pools.md)
- [src/httpcore2/docs/connections.md](src/httpcore2/docs/connections.md)
- [src/httpcore2/docs/exceptions.md](src/httpcore2/docs/exceptions.md)
- [src/httpcore2/docs/extensions.md](src/httpcore2/docs/extensions.md)
- [src/httpcore2/docs/logging.md](src/httpcore2/docs/logging.md)
- [src/httpcore2/docs/network-backends.md](src/httpcore2/docs/network-backends.md)
- [src/httpcore2/httpcore2/_async/connection_pool.py](src/httpcore2/httpcore2/_async/connection_pool.py)
- [src/httpcore2/httpcore2/_sync/connection_pool.py](src/httpcore2/httpcore2/_sync/connection_pool.py)
- [tests/httpcore2/_async/test_connection_pool.py](tests/httpcore2/_async/test_connection_pool.py)
- [tests/httpcore2/_sync/test_connection_pool.py](tests/httpcore2/_sync/test_connection_pool.py)

</details>



The Connection Pool is the core management layer of `httpcore2`. It is responsible for maintaining a set of active and idle connections, enforcing concurrency limits, and efficiently routing requests to available connections. By reusing existing connections, the pool avoids the overhead of repeated TCP handshakes and TLS negotiations.

## Overview

The `ConnectionPool` (sync) and `AsyncConnectionPool` (async) classes manage a collection of connections to various origins. They implement the `RequestInterface` and `AsyncRequestInterface`, providing `.request()` and `.stream()` methods.

### Key Responsibilities
- **Connection Reuse**: Maintaining idle connections for future requests to the same origin [src/httpcore2/httpcore2/_async/connection_pool.py:43-46]().
- **Concurrency Control**: Enforcing `max_connections` and `max_keepalive_connections` [src/httpcore2/httpcore2/_async/connection_pool.py:94-98]().
- **Request Queuing**: Holding requests in a queue when the pool is at capacity until a connection becomes available [src/httpcore2/httpcore2/_async/connection_pool.py:113]().
- **Lifecycle Management**: Handling the creation, expiration, and closure of connections [src/httpcore2/httpcore2/_async/connection_pool.py:120-161]().

Sources: [src/httpcore2/httpcore2/_async/connection_pool.py:43-161](), [src/httpcore2/httpcore2/_sync/connection_pool.py:43-161]()

## Code Entity Map: Connection Management

The following diagram maps the natural language concepts of pooling to the specific classes and state variables used in the implementation.

```mermaid
graph TD
    subgraph "Pool State Management"
        CP["AsyncConnectionPool / ConnectionPool"]
        CP -->|Manages| C["_connections: list[AsyncConnectionInterface]"]
        CP -->|Queues| R["_requests: list[AsyncPoolRequest]"]
    end

    subgraph "Request Handling"
        PR["AsyncPoolRequest / PoolRequest"]
        PR -->|Wraps| REQ["Request (Model)"]
        PR -->|Wait Signal| EV["AsyncEvent / Event"]
    end

    subgraph "Concurrency Logic"
        CP -->|Limit| MC["_max_connections"]
        CP -->|Limit| MKC["_max_keepalive_connections"]
        CP -->|Sync| TL["AsyncThreadLock / ThreadLock"]
    end

    CP -.->|assign_to_connection| PR
    PR -.->|wait_for_connection| EV
```

Sources: [src/httpcore2/httpcore2/_async/connection_pool.py:19-118](), [src/httpcore2/httpcore2/_sync/connection_pool.py:19-118]()

## Request Assignment Logic

When a request enters the pool via `handle_async_request` (or its sync equivalent), the pool follows a strict logic to assign it to a connection:

1.  **Check for Existing Connection**: The pool iterates through `self._connections` to find an available connection matching the request's `Origin` [src/httpcore2/httpcore2/_async/connection_pool.py:163-170]().
2.  **Evaluate Capacity**: If no connection is available, the pool checks if the total number of connections is less than `max_connections`.
3.  **Create New Connection**: If under the limit, a new `AsyncHTTPConnection` (or proxy connection) is instantiated and added to the pool [src/httpcore2/httpcore2/_async/connection_pool.py:120-161]().
4.  **Queue Request**: If at capacity, the request is wrapped in an `AsyncPoolRequest` and added to `self._requests`. The caller then waits on the `AsyncPoolRequest.wait_for_connection()` event [src/httpcore2/httpcore2/_async/connection_pool.py:33-37]().

### Flow Diagram: Connection Assignment

```mermaid
sequenceDiagram
    participant C as Caller
    participant P as AsyncConnectionPool
    participant PR as AsyncPoolRequest
    participant Conn as AsyncHTTPConnection

    C->>P: handle_async_request(request)
    P->P: lock _optional_thread_lock
    alt Connection Available
        P->>C: Return Existing Connection
    else Under max_connections
        P->>Conn: create_connection(origin)
        P->>C: Return New Connection
    else At max_connections
        P->>PR: init(request)
        P->>P: append to _requests
        P-->>C: wait_for_connection()
        Note over C, PR: Blocks on AsyncEvent
    end
```

Sources: [src/httpcore2/httpcore2/_async/connection_pool.py:19-41](), [src/httpcore2/httpcore2/_async/connection_pool.py:163-220]()

## Synchronization Primitives

`httpcore2` uses a custom set of synchronization primitives to support both `trio` and `asyncio` (via `anyio`) while maintaining a shared codebase for sync and async versions.

| Class | Async Implementation (`_synchronization.py`) | Sync Implementation (`_synchronization.py`) | Purpose |
| :--- | :--- | :--- | :--- |
| `AsyncLock` / `Lock` | `anyio.Lock` or `trio.Lock` | `threading.Lock` | General mutual exclusion. |
| `AsyncEvent` / `Event` | `anyio.Event` or `trio.Event` | `threading.Event` | Signaling connection availability to queued requests. |
| `AsyncThreadLock` / `ThreadLock` | **No-op** (returns self) | `threading.Lock` | Protects internal pool state in threaded environments without impacting async performance. |
| `AsyncShieldCancellation` | `anyio.CancelScope(shield=True)` | **No-op** | Ensures cleanup (like closing connections) happens even if a task is cancelled. |

Sources: [src/httpcore2/httpcore2/_async/connection_pool.py:13-118](), [src/httpcore2/httpcore2/_sync/connection_pool.py:13-118]()

## Pool Limits and Enforcement

### max_connections
The absolute ceiling for concurrent connections. If this limit is reached, new requests must wait for an existing connection to finish its current request-response cycle or for a connection to be closed [src/httpcore2/httpcore2/_async/connection_pool.py:94-98]().

### max_keepalive_connections
The maximum number of connections that can remain in the `IDLE` state. When a request finishes:
1.  The pool checks if there are queued requests in `self._requests` [src/httpcore2/httpcore2/_async/connection_pool.py:240-250]().
2.  If a queued request matches the origin, the connection is immediately reassigned.
3.  If no requests are waiting and the number of idle connections exceeds `max_keepalive_connections`, the connection is closed [src/httpcore2/httpcore2/_async/connection_pool.py:98]().

### keepalive_expiry
Connections in the pool are assigned an expiry time. The pool periodically prunes connections that have been idle longer than this duration to free up system resources [src/httpcore2/httpcore2/_async/connection_pool.py:100]().

Sources: [src/httpcore2/httpcore2/_async/connection_pool.py:92-118](), [src/httpcore2/httpcore2/_async/connection_pool.py:230-260]()

## PoolByteStream Lifecycle

When a request is successfully assigned a connection, the pool returns a `Response`. The body of this response is a `PoolByteStream` (or `AsyncPoolByteStream`), which wraps the underlying connection's stream.

1.  **Creation**: Wrapped around the connection's stream during the response phase.
2.  **Streaming**: As the user reads from the response, data is pulled from the underlying `HTTPConnection`.
3.  **Completion**: Once the stream is exhausted (or closed), the `PoolByteStream` triggers a callback to the pool to release the connection [src/httpcore2/httpcore2/_async/connection_pool.py:280-310]().
4.  **Re-entry**: The pool receives the connection back, checks for queued requests, and either reassigns it or places it in the idle list.

Sources: [src/httpcore2/httpcore2/_async/connection_pool.py:270-320](), [tests/httpcore2/_async/test_connection_pool.py:13-57]()

---

# Page: HTTP/1.1 Connection

# HTTP/1.1 Connection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/httpcore2/httpcore2/_async/connection.py](src/httpcore2/httpcore2/_async/connection.py)
- [src/httpcore2/httpcore2/_async/http11.py](src/httpcore2/httpcore2/_async/http11.py)
- [src/httpcore2/httpcore2/_async/http2.py](src/httpcore2/httpcore2/_async/http2.py)
- [src/httpcore2/httpcore2/_async/interfaces.py](src/httpcore2/httpcore2/_async/interfaces.py)
- [src/httpcore2/httpcore2/_sync/connection.py](src/httpcore2/httpcore2/_sync/connection.py)
- [src/httpcore2/httpcore2/_sync/http11.py](src/httpcore2/httpcore2/_sync/http11.py)
- [src/httpcore2/httpcore2/_sync/http2.py](src/httpcore2/httpcore2/_sync/http2.py)
- [src/httpcore2/httpcore2/_sync/interfaces.py](src/httpcore2/httpcore2/_sync/interfaces.py)
- [tests/httpcore2/_async/test_connection.py](tests/httpcore2/_async/test_connection.py)
- [tests/httpcore2/_async/test_http11.py](tests/httpcore2/_async/test_http11.py)
- [tests/httpcore2/_sync/test_connection.py](tests/httpcore2/_sync/test_connection.py)
- [tests/httpcore2/_sync/test_http11.py](tests/httpcore2/_sync/test_http11.py)
- [tests/httpcore2/test_cancellations.py](tests/httpcore2/test_cancellations.py)

</details>



The HTTP/1.1 implementation in `httpcore2` provides the low-level logic for managing individual HTTP/1.1 connections. It handles the serialization of requests and parsing of responses using the `h11` state machine library, manages connection lifecycles (keep-alive, expiry), and provides both synchronous and asynchronous implementations.

Sources: [src/httpcore2/httpcore2/_async/http11.py:41](), [src/httpcore2/httpcore2/_sync/http11.py:41]()

## Implementation Overview

The core logic is split between `HTTP11Connection` [src/httpcore2/httpcore2/_sync/http11.py:41]() and `AsyncHTTP11Connection` [src/httpcore2/httpcore2/_async/http11.py:41](). These classes wrap a `NetworkStream` (or `AsyncNetworkStream`) and maintain an internal `h11.Connection` state machine [src/httpcore2/httpcore2/_async/http11.py:58-61]().

### Connection States
Connections transition through a set of internal states defined by `HTTPConnectionState` [src/httpcore2/httpcore2/_async/http11.py:34-38]():
*   `NEW`: Initialized but no request sent.
*   `ACTIVE`: Currently processing a request/call.
*   `IDLE`: Request completed, waiting in the pool for reuse.
*   `CLOSED`: Connection terminated and cannot be reused.

### H11 Integration
The library uses `h11` to enforce HTTP/1.1 protocol correctness.
*   **Request Headers**: Serialized via `h11.Request` [src/httpcore2/httpcore2/_async/http11.py:134-138]().
*   **Request Body**: Sent as `h11.Data` chunks [src/httpcore2/httpcore2/_async/http11.py:148-149]() followed by `h11.EndOfMessage` [src/httpcore2/httpcore2/_async/http11.py:151]().
*   **Response Parsing**: The connection loops through `_receive_event` to parse `h11.Response` headers and `h11.Data` body events.

Sources: [src/httpcore2/httpcore2/_async/http11.py:34-61](), [src/httpcore2/httpcore2/_async/http11.py:134-151]()

## Request and Response Framing

The framing process ensures that data is correctly written to and read from the network stream.

### Request Flow
1.  **Header Transmission**: `_send_request_headers` converts the `Request` object into an `h11.Request` event and writes it to the stream [src/httpcore2/httpcore2/_async/http11.py:129-139]().
2.  **Body Transmission**: `_send_request_body` iterates over the request stream and sends data chunks [src/httpcore2/httpcore2/_async/http11.py:141-152]().
3.  **Error Handling**: If a `WriteError` occurs during transmission, the connection may suppress it to attempt reading a preemptive error response from the server [src/httpcore2/httpcore2/_async/http11.py:82-88]().

### Response Flow
1.  **Header Reception**: `_receive_response_headers` waits for an `h11.Response` event. It handles interim responses like `100 Continue` by ignoring them and waiting for the final response [src/httpcore2/httpcore2/_async/http11.py:160-171]().
2.  **Stream Creation**: A `Response` object is returned containing an `HTTP11ConnectionByteStream` [src/httpcore2/httpcore2/_async/http11.py:111-120]().

### Data Flow Diagram: HTTP/1.1 Request Lifecycle
This diagram maps the natural language "Request/Response" cycle to the specific class methods and `h11` events used.

```mermaid
sequenceDiagram
    participant AsyncHTTP11Connection as "AsyncHTTP11Connection"
    participant h11Connection as "h11.Connection"
    participant AsyncNetworkStream as "AsyncNetworkStream"

    Note over AsyncHTTP11Connection, AsyncNetworkStream: "handle_async_request()"
    AsyncHTTP11Connection->>h11Connection: "send(h11.Request)"
    h11Connection-->>AsyncHTTP11Connection: "bytes"
    AsyncHTTP11Connection->>AsyncNetworkStream: "write(header_bytes)"
    
    loop Request Body
        AsyncHTTP11Connection->>h11Connection: "send(h11.Data)"
        h11Connection-->>AsyncHTTP11Connection: "bytes"
        AsyncHTTP11Connection->>AsyncNetworkStream: "write(body_bytes)"
    end
    
    AsyncHTTP11Connection->>h11Connection: "send(h11.EndOfMessage)"
    AsyncHTTP11Connection->>AsyncNetworkStream: "write(eom_bytes)"

    loop Receive Response
        AsyncNetworkStream->>AsyncHTTP11Connection: "read()"
        AsyncHTTP11Connection->>h11Connection: "receive_data(data)"
        h11Connection->>AsyncHTTP11Connection: "next_event()"
        Note right of AsyncHTTP11Connection: "Returns h11.Response"
    end
```
Sources: [src/httpcore2/httpcore2/_async/http11.py:63-120](), [src/httpcore2/httpcore2/_async/http11.py:129-157](), [src/httpcore2/httpcore2/_async/http11.py:160-181]()

## Keep-Alive and Expiry Handling

HTTP/1.1 connections are reusable if both the client and server support keep-alive.

*   **Idle Management**: After a response is fully read, the connection enters the `IDLE` state [src/httpcore2/httpcore2/_async/http11.py:37]().
*   **Expiry**: Connections can be configured with a `keepalive_expiry` [src/httpcore2/httpcore2/_async/http11.py:53](). The `has_expired()` method checks if the current time exceeds the calculated `_expire_at` timestamp.
*   **Protocol Errors**: If a `RemoteProtocolError` or `LocalProtocolError` occurs, the connection is immediately moved to the `CLOSED` state and cannot be reused [tests/httpcore2/_async/test_http11.py:58-74]().
*   **Unread Responses**: If a response stream is closed before the body is fully consumed, the connection is marked as `CLOSED` because the underlying stream is out of sync with the protocol state [tests/httpcore2/_async/test_http11.py:31-55]().

Sources: [src/httpcore2/httpcore2/_async/http11.py:37](), [src/httpcore2/httpcore2/_async/http11.py:53](), [tests/httpcore2/_async/test_http11.py:31-74]()

## HTTP11ConnectionByteStream

The `HTTP11ConnectionByteStream` (and its sync counterpart) is a wrapper around the connection's response-reading logic.

### Responsibilities
*   **Streaming**: It provides an asynchronous iterator (`__aiter__`) that yields chunks of the response body by calling `_receive_response_body` on the parent connection.
*   **Lifecycle Control**: When the stream is closed (`aclose`), it triggers `_response_closed` on the connection.
*   **Connection Return**: If the stream was read to completion, `_response_closed` transitions the connection from `ACTIVE` back to `IDLE`, allowing it to be returned to the `ConnectionPool`.

### Entity Mapping: Connection and Stream Relationship
This diagram shows how the connection entities interact with the stream objects.

```mermaid
classDiagram
    class AsyncHTTP11Connection {
        -_network_stream: AsyncNetworkStream
        -_h11_state: h11.Connection
        -_state: HTTPConnectionState
        +handle_async_request(request)
        +_receive_response_body()
        +_response_closed()
    }

    class HTTP11ConnectionByteStream {
        -_connection: AsyncHTTP11Connection
        -_request: Request
        +__aiter__()
        +aclose()
    }

    class Response {
        +status: int
        +headers: list
        +content: HTTP11ConnectionByteStream
        +extensions: dict
    }

    AsyncHTTP11Connection ..> Response : "creates"
    Response *-- HTTP11ConnectionByteStream : "contains"
    HTTP11ConnectionByteStream --> AsyncHTTP11Connection : "manages state of"
```
Sources: [src/httpcore2/httpcore2/_async/http11.py:111-120](), [src/httpcore2/httpcore2/_async/http11.py:307-320]()

## Specialized Streams: Upgrade and CONNECT

For specific HTTP methods or status codes, the connection wraps the raw network stream in an "Upgrade" stream.

*   **101 Switching Protocols**: If the server returns a 101 status, the stream is upgraded [src/httpcore2/httpcore2/_async/http11.py:108-110]().
*   **HTTP CONNECT**: Used for tunneling (e.g., through HTTPS proxies). If a `CONNECT` request succeeds (2xx status), the stream is treated as an upgraded stream for subsequent raw data transmission [src/httpcore2/httpcore2/_async/http11.py:108-110]().
*   **AsyncHTTP11UpgradeStream**: This class handles any `trailing_data` already read from the network by `h11` before the upgrade, ensuring no data is lost during the transition.

Sources: [src/httpcore2/httpcore2/_async/http11.py:108-110]()

---

# Page: HTTP/2 Connection

# HTTP/2 Connection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advanced/proxies.md](docs/advanced/proxies.md)
- [docs/http2.md](docs/http2.md)
- [src/httpcore2/httpcore2/_async/http11.py](src/httpcore2/httpcore2/_async/http11.py)
- [src/httpcore2/httpcore2/_async/http2.py](src/httpcore2/httpcore2/_async/http2.py)
- [src/httpcore2/httpcore2/_sync/http11.py](src/httpcore2/httpcore2/_sync/http11.py)
- [src/httpcore2/httpcore2/_sync/http2.py](src/httpcore2/httpcore2/_sync/http2.py)
- [tests/httpcore2/_async/test_http2.py](tests/httpcore2/_async/test_http2.py)
- [tests/httpcore2/_sync/test_http2.py](tests/httpcore2/_sync/test_http2.py)

</details>



This page provides a technical deep dive into the HTTP/2 implementation within `httpcore2`. It covers the architecture of `AsyncHTTP2Connection` and `HTTP2Connection`, their reliance on the `h2` state machine, and how they manage multiplexed binary streams over a single network connection.

## Overview

HTTP/2 is a binary protocol that enables request and response multiplexing, HPACK header compression, and flow control [docs/http2.md:8-12](). In `httpcore2`, HTTP/2 support is provided by classes that wrap the `h2` library's state machine to handle the complexities of the protocol while providing a clean request/response interface [src/httpcore2/httpcore2/_async/http2.py:50]().

### Key Components

| Entity | Description |
| :--- | :--- |
| `AsyncHTTP2Connection` | The primary async class for managing an HTTP/2 connection over an `AsyncNetworkStream` [src/httpcore2/httpcore2/_async/http2.py:37](). |
| `HTTP2Connection` | The synchronous equivalent, generated via `unasync` [src/httpcore2/httpcore2/_sync/http2.py:37](). |
| `h2.connection.H2Connection` | The internal state machine that manages frames, settings, and HPACK [src/httpcore2/httpcore2/_async/http2.py:50](). |
| `HTTP2ConnectionByteStream` | An implementation of the response body stream specifically for HTTP/2 multiplexed streams [src/httpcore2/httpcore2/_async/http2.py:138](). |

Sources: [docs/http2.md:8-12](), [src/httpcore2/httpcore2/_async/http2.py:37-138](), [src/httpcore2/httpcore2/_sync/http2.py:37]()

## Connection Lifecycle and State

The connection transitions through several internal states defined by `HTTPConnectionState`: `IDLE`, `ACTIVE`, and `CLOSED` [src/httpcore2/httpcore2/_async/http2.py:31-34]().

### Initialization and Settings
When the first request is handled, the connection performs a `_send_connection_init` [src/httpcore2/httpcore2/_async/http2.py:95-96](). This involves:
1.  Sending the HTTP/2 connection preface.
2.  Exchanging `SETTINGS` frames.
3.  Initializing a `Semaphore` (or `AsyncSemaphore`) to manage `max_concurrent_streams` [src/httpcore2/httpcore2/_async/http2.py:109]().

Initially, the connection limits concurrency to 1 until the remote server provides its actual `max_concurrent_streams` value via a `SETTINGS` frame [src/httpcore2/httpcore2/_async/http2.py:104-112]().

### Request Handling Flow
The following diagram illustrates the data flow from a `Request` through the HTTP/2 connection layers.

**HTTP/2 Request Pipeline**
```mermaid
sequenceDiagram
    participant C as AsyncHTTP2Connection
    participant S as AsyncSemaphore
    participant H2 as h2.connection.H2Connection
    participant N as AsyncNetworkStream

    C->>S: acquire() (Wait for stream slot)
    C->>H2: get_next_available_stream_id()
    C->>C: _send_request_headers(request, stream_id)
    C->>H2: send_headers(stream_id, headers)
    C->>N: write(data)
    C->>C: _send_request_body(request, stream_id)
    Note over C,N: Stream data frames...
    C->>C: _receive_response(request, stream_id)
    N-->>C: read()
    C->>H2: receive_data(data)
    H2-->>C: ResponseReceived event
    C-->>C: Return Response object
```
Sources: [src/httpcore2/httpcore2/_async/http2.py:75-144](), [src/httpcore2/httpcore2/_async/http2.py:114-117]()

## Stream Multiplexing and Flow Control

Multiplexing is managed by mapping `stream_id` to specific request/response cycles. The connection maintains an `_events` dictionary that stores incoming frames (events) indexed by their stream ID [src/httpcore2/httpcore2/_async/http2.py:63-66]().

### Demand-Driven Read/Write Loop
Unlike a simple sequential read, HTTP/2 requires a continuous loop to process frames that might belong to any active stream.
*   **Read Lock**: A `_read_lock` ensures only one coroutine is reading from the network at a time [src/httpcore2/httpcore2/_async/http2.py:56]().
*   **Data Distribution**: When a coroutine reads data, it feeds it into the `_h2_state`. The resulting events are then appended to the appropriate list in `_events` for the specific `stream_id` [src/httpcore2/httpcore2/_async/http2.py:63]().
*   **Wait Mechanism**: If a stream needs more data but its event queue is empty, it triggers a read from the network and notifies other streams if data for them arrived.

### Concurrent Stream Limits
The connection respects the `SETTINGS_MAX_CONCURRENT_STREAMS` value provided by the server. This is enforced using an `AsyncSemaphore` [src/httpcore2/httpcore2/_async/http2.py:109](). If the limit is reached, subsequent calls to `handle_async_request` will block on the semaphore until a stream is closed [src/httpcore2/httpcore2/_async/http2.py:114]().

Sources: [src/httpcore2/httpcore2/_async/http2.py:56-114]()

## Implementation Details

### Class Structure and Mapping
This diagram maps the high-level concepts to the specific code entities in `httpcore2`.

**Code Entity Map**
```mermaid
classDiagram
    class AsyncHTTP2Connection {
        +_h2_state: H2Connection
        +_network_stream: AsyncNetworkStream
        +_max_streams_semaphore: AsyncSemaphore
        +_events: dict[int, list]
        +handle_async_request(request)
    }
    class HTTP2ConnectionByteStream {
        +_connection: AsyncHTTP2Connection
        +_stream_id: int
        +__aiter__()
    }
    class H2Connection {
        <<Library: h2>>
        +send_headers()
        +send_data()
        +process_input()
    }

    AsyncHTTP2Connection *-- H2Connection : uses state machine
    AsyncHTTP2Connection ..> HTTP2ConnectionByteStream : creates
    HTTP2ConnectionByteStream --> AsyncHTTP2Connection : reads events from
```
Sources: [src/httpcore2/httpcore2/_async/http2.py:37-74](), [src/httpcore2/httpcore2/_async/http2.py:138]()

### Error Handling
The connection handles several categories of HTTP/2 errors:
*   **Stream Reset (`RstStreamFrame`)**: Affects only the specific stream. The connection remains reusable [tests/httpcore2/_async/test_http2.py:146-150]().
*   **GoAway (`GoAwayFrame`)**: Signals that the connection is being shut down. No new streams can be created, and the connection transitions to `CLOSED` [tests/httpcore2/_async/test_http2.py:42-69]().
*   **Protocol Errors**: If the `h2` state machine raises a `ProtocolError`, it is translated into a `LocalProtocolError` or `RemoteProtocolError` [src/httpcore2/httpcore2/_async/http2.py:151-165]().

Sources: [src/httpcore2/httpcore2/_async/http2.py:151-165](), [tests/httpcore2/_async/test_http2.py:42-69](), [tests/httpcore2/_async/test_http2.py:146-150]()

### HPACK Header Compression
Header compression is handled transparently by the `h2` library. When `_send_request_headers` is called, `httpcore2` converts the request headers into a list of tuples and passes them to the state machine [src/httpcore2/httpcore2/_async/http2.py:128](). The state machine manages the dynamic table and produces the binary `HEADERS` frame.

Sources: [src/httpcore2/httpcore2/_async/http2.py:126-128]()

## Summary Table: HTTP/1.1 vs HTTP/2 Connection

| Feature | HTTP/1.1 Connection | HTTP/2 Connection |
| :--- | :--- | :--- |
| **Framing** | Text-based (`h11`) [src/httpcore2/httpcore2/_async/http11.py:11]() | Binary (`h2`/`hyperframe`) [tests/httpcore2/_async/test_http2.py:1-2]() |
| **Concurrency** | 1 request at a time | Multiple concurrent streams [docs/http2.md:10-12]() |
| **Stream Limit** | N/A (implicit 1) | `max_concurrent_streams` [src/httpcore2/httpcore2/_async/http2.py:108-109]() |
| **Header Handling** | Plain text | HPACK Compressed [src/httpcore2/httpcore2/_async/http2.py:128]() |
| **State Management** | `h11.Connection` [src/httpcore2/httpcore2/_async/http11.py:58]() | `h2.connection.H2Connection` [src/httpcore2/httpcore2/_async/http2.py:50]() |

Sources: [src/httpcore2/httpcore2/_async/http11.py:11-58](), [src/httpcore2/httpcore2/_async/http2.py:50-128](), [docs/http2.md:10-12](), [tests/httpcore2/_async/test_http2.py:1-2]()

---

# Page: Proxy Support in httpcore2

# Proxy Support in httpcore2

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/httpcore2/docs/async.md](src/httpcore2/docs/async.md)
- [src/httpcore2/docs/http2.md](src/httpcore2/docs/http2.md)
- [src/httpcore2/docs/proxies.md](src/httpcore2/docs/proxies.md)
- [src/httpcore2/httpcore2/_async/http_proxy.py](src/httpcore2/httpcore2/_async/http_proxy.py)
- [src/httpcore2/httpcore2/_async/socks_proxy.py](src/httpcore2/httpcore2/_async/socks_proxy.py)
- [src/httpcore2/httpcore2/_sync/http_proxy.py](src/httpcore2/httpcore2/_sync/http_proxy.py)
- [src/httpcore2/httpcore2/_sync/socks_proxy.py](src/httpcore2/httpcore2/_sync/socks_proxy.py)
- [tests/httpcore2/_async/test_http_proxy.py](tests/httpcore2/_async/test_http_proxy.py)
- [tests/httpcore2/_async/test_socks_proxy.py](tests/httpcore2/_async/test_socks_proxy.py)
- [tests/httpcore2/_sync/test_http_proxy.py](tests/httpcore2/_sync/test_http_proxy.py)
- [tests/httpcore2/_sync/test_socks_proxy.py](tests/httpcore2/_sync/test_socks_proxy.py)

</details>



This page documents the internal implementation of proxy support in `httpcore2`. It covers the mechanisms for HTTP forwarding, TLS tunneling via the `CONNECT` method, SOCKS proxy integration, ALPN negotiation after tunnel establishment, and the `ProxyError` exception.

## Overview of Proxy Architecture

`httpcore2` implements proxy support by extending the `ConnectionPool` / `AsyncConnectionPool` classes. Instead of connecting directly to a remote origin, these classes route traffic through a proxy origin. Depending on the request scheme and the proxy type, `httpcore2` selects between forwarding the request or establishing a transparent tunnel.

### Key Components

| Class (Async/Sync) | Role |
|:---|:---|
| `AsyncHTTPProxy` / `HTTPProxy` | A specialized pool that manages connections to a specific proxy server. [src/httpcore2/httpcore2/_async/http_proxy.py:50-54](), [src/httpcore2/httpcore2/_sync/http_proxy.py:50-54]() |
| `AsyncForwardHTTPConnection` / `ForwardHTTPConnection` | Used for plain `http://` requests. The request is sent to the proxy with an absolute URL. [src/httpcore2/httpcore2/_async/http_proxy.py:138-145](), [src/httpcore2/httpcore2/_sync/http_proxy.py:138-145]() |
| `AsyncTunnelHTTPConnection` / `TunnelHTTPConnection` | Used for `https://` requests. Uses the `CONNECT` method to establish a TCP/TLS tunnel through the proxy. [src/httpcore2/httpcore2/_async/http_proxy.py:146-156](), [src/httpcore2/httpcore2/_sync/http_proxy.py:146-156]() |
| `AsyncSOCKSProxy` / `SOCKSProxy` | Connection pool supporting the SOCKS5 proxy protocol. [src/httpcore2/httpcore2/_async/socks_proxy.py:103-107](), [src/httpcore2/httpcore2/_sync/socks_proxy.py:103-107]() |
| `ProxyError` | Exception raised for proxy-specific failures (e.g., authentication failure, tunnel rejection). [src/httpcore2/httpcore2/_exceptions.py:25-26]() |

Sources: [src/httpcore2/httpcore2/_async/http_proxy.py:50-156](), [src/httpcore2/httpcore2/_sync/http_proxy.py:50-156](), [src/httpcore2/httpcore2/_async/socks_proxy.py:103-107](), [src/httpcore2/httpcore2/_sync/socks_proxy.py:103-107](), [src/httpcore2/httpcore2/_exceptions.py:25-26]()

## Data Flow and Connection Selection

When a request is issued through an `AsyncHTTPProxy` or `HTTPProxy`, the `create_connection` method determines the appropriate connection type based on the destination `Origin`.

### Connection Logic Flow
1. **HTTP Requests**: If the origin scheme is `http`, an `AsyncForwardHTTPConnection` (or `ForwardHTTPConnection`) is created. [src/httpcore2/httpcore2/_async/http_proxy.py:137-145](), [src/httpcore2/httpcore2/_sync/http_proxy.py:137-145]()
2. **HTTPS Requests**: If the origin scheme is `https`, an `AsyncTunnelHTTPConnection` (or `TunnelHTTPConnection`) is created to perform the `CONNECT` handshake. [src/httpcore2/httpcore2/_async/http_proxy.py:146-156](), [src/httpcore2/httpcore2/_sync/http_proxy.py:146-156]()

### Proxy Implementation Mapping
The following diagram illustrates how proxy connection pools dispatch to specialized connection entities in code and network space.

Title: "Proxy Dispatch and Entity Mapping"
```mermaid
graph TD
    subgraph CodeEntitySpace["Code Entity Space"]
        Pool["AsyncHTTPProxy"]
        Forward["AsyncForwardHTTPConnection"]
        Tunnel["AsyncTunnelHTTPConnection"]
        Pool -- "create_connection(origin)" --> Logic{Origin Scheme?}
        Logic -- "http" --> Forward
        Logic -- "https" --> Tunnel
        
        Forward -- "handles" --> ReqH["HTTP Request"]
        Tunnel -- "handles" --> ReqS["HTTPS Request"]
    end

    subgraph NetworkSpace["Network Space"]
        ProxySrv["Proxy Server"]
        RemoteSrv["Remote Origin"]
        Forward -- "GET http://remote/path" --> ProxySrv
        Tunnel -- "CONNECT remote:443" --> ProxySrv
        ProxySrv -- "TCP Stream" --> RemoteSrv
    end
```
Sources: [src/httpcore2/httpcore2/_async/http_proxy.py:136-156](), [tests/httpcore2/_async/test_http_proxy.py:41-45](), [tests/httpcore2/_async/test_http_proxy.py:86-90]()

## Forwarding vs. Tunneling

### HTTP Forwarding
In `AsyncForwardHTTPConnection` / `ForwardHTTPConnection`, the client connects to the proxy and sends the request directly. The `Request` object is modified so that the target URL is absolute, allowing the proxy to identify the destination.
- **Authentication**: Proxy credentials provided in `proxy_auth` are encoded as `Basic` auth and prepended to the `Proxy-Authorization` header list. [src/httpcore2/httpcore2/_async/http_proxy.py:129-135](), [src/httpcore2/httpcore2/_sync/http_proxy.py:129-135]()
- **Header Merging**: Proxy-specific headers are merged with request headers using `merge_headers`. [src/httpcore2/httpcore2/_async/http_proxy.py:35-47](), [src/httpcore2/httpcore2/_sync/http_proxy.py:35-47]()

### HTTPS Tunneling (CONNECT)
`AsyncTunnelHTTPConnection` / `TunnelHTTPConnection` performs a multi-stage handshake:
1. **TCP Connect**: Establish a connection to the proxy server.
2. **CONNECT Handshake**: Send an `HTTP/1.1 CONNECT` request to the proxy requesting the remote host and port. [tests/httpcore2/_async/test_http_proxy.py:71-71]()
3. **Response Validation**: If the proxy returns `200 OK`, the tunnel is established. Any other status or failure results in a `ProxyError`. [tests/httpcore2/_async/test_http_proxy.py:187-200]()
4. **Upgrade to TLS**: The raw underlying stream is upgraded to TLS via `start_tls()`. [tests/httpcore2/_async/test_http_proxy.py:113-120]()
5. **ALPN Negotiation**: After the tunnel is established and TLS is negotiated, application-layer protocol negotiation (ALPN) determines whether `HTTP/1.1` or `HTTP/2` is used for communication through the tunnel. [tests/httpcore2/_async/test_http_proxy.py:136-170]()

Title: "HTTPS Tunneling Lifecycle and ALPN"
```mermaid
sequenceDiagram
    participant C as AsyncTunnelHTTPConnection
    participant P as Proxy Server
    participant R as Remote Origin (HTTPS)

    C->>P: TCP Connect
    C->>P: CONNECT remote:443 HTTP/1.1
    Note over C,P: Includes Proxy-Authorization if configured
    P-->>C: HTTP/1.1 200 OK
    Note over C: Tunnel Established
    C->>C: start_tls(remote_hostname)
    Note over C,R: TLS Handshake & ALPN Negotiation
    C->>R: GET /path HTTP/1.1 or HTTP/2
    R-->>C: 200 OK (Encrypted Payload)
```
Sources: [src/httpcore2/httpcore2/_async/http_proxy.py:146-156](), [src/httpcore2/httpcore2/_sync/http_proxy.py:146-156](), [tests/httpcore2/_async/test_http_proxy.py:64-170]()

## SOCKS Proxy Support

`httpcore2` includes support for SOCKS5 proxies via `AsyncSOCKSProxy` and `SOCKSProxy`.
- These pools utilize the `socksio` library to handshake and negotiate authentication and connection streams.
- Supported authentication methods include `NO AUTHENTICATION REQUIRED` (`\x00`) and `USERNAME/PASSWORD` (`\x02`). [src/httpcore2/httpcore2/_async/socks_proxy.py:22-27](), [src/httpcore2/httpcore2/_sync/socks_proxy.py:22-27]()
- The helper function `_init_socks5_connection` manages sending auth method requests, handling replies, verifying username/password credentials, and sending the `CONNECT` command request. [src/httpcore2/httpcore2/_async/socks_proxy.py:42-101](), [src/httpcore2/httpcore2/_sync/socks_proxy.py:42-101]()
- Any failure or rejection during the SOCKS handshake raises a `ProxyError`. [src/httpcore2/httpcore2/_async/socks_proxy.py:72-100](), [src/httpcore2/httpcore2/_sync/socks_proxy.py:72-100]()

Sources: [src/httpcore2/httpcore2/_async/socks_proxy.py:1-165](), [src/httpcore2/httpcore2/_sync/socks_proxy.py:1-166]()

## Implementation Details

### Header Management
The `merge_headers` utility ensures that proxy headers do not conflict with or duplicate standard request headers, prioritizing override headers over default headers. [src/httpcore2/httpcore2/_async/http_proxy.py:35-47](), [src/httpcore2/httpcore2/_sync/http_proxy.py:35-47]()

### Connection Reuse and Restrictions
Connections within a proxy pool are strictly bound by their capability to handle specific origins:
- `ForwardHTTPConnection` / `AsyncForwardHTTPConnection` can only handle HTTP requests to the matching proxy origin and destination. [tests/httpcore2/_async/test_http_proxy.py:56-60](), [tests/httpcore2/_sync/test_http_proxy.py:56-60]()
- `TunnelHTTPConnection` / `AsyncTunnelHTTPConnection` is bound to the specific remote origin it tunneled to via `CONNECT` and cannot be reused for different target origins. [tests/httpcore2/_async/test_http_proxy.py:101-105](), [tests/httpcore2/_sync/test_http_proxy.py:101-105]()

Sources: [src/httpcore2/httpcore2/_async/http_proxy.py:35-47](), [src/httpcore2/httpcore2/_sync/http_proxy.py:35-47](), [tests/httpcore2/_async/test_http_proxy.py:56-105]()

---

# Page: Network Backends

# Network Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/httpcore2/httpcore2/_api.py](src/httpcore2/httpcore2/_api.py)
- [src/httpcore2/httpcore2/_backends/anyio.py](src/httpcore2/httpcore2/_backends/anyio.py)
- [src/httpcore2/httpcore2/_backends/auto.py](src/httpcore2/httpcore2/_backends/auto.py)
- [src/httpcore2/httpcore2/_backends/base.py](src/httpcore2/httpcore2/_backends/base.py)
- [src/httpcore2/httpcore2/_backends/mock.py](src/httpcore2/httpcore2/_backends/mock.py)
- [src/httpcore2/httpcore2/_backends/sync.py](src/httpcore2/httpcore2/_backends/sync.py)
- [src/httpcore2/httpcore2/_backends/trio.py](src/httpcore2/httpcore2/_backends/trio.py)
- [src/httpcore2/httpcore2/_exceptions.py](src/httpcore2/httpcore2/_exceptions.py)

</details>



The Network Backend layer is the abstraction through which `httpcore2` interacts with the physical network. It isolates the core HTTP protocol logic (framing, pooling, and state machines) from the specifics of I/O implementations, such as standard library sockets, `anyio`, or `trio`.

## The Backend Abstraction

The system is divided into synchronous and asynchronous hierarchies. Each backend is responsible for establishing TCP connections or Unix Domain Sockets and returning a "Stream" object for data transmission.

### Synchronous Interfaces
- **`NetworkBackend`**: The base class defining methods for `connect_tcp`, `connect_unix_socket`, and `sleep` [src/httpcore2/httpcore2/_backends/base.py:32-52]().
- **`NetworkStream`**: The interface for synchronous I/O, providing `read`, `write`, `close`, `start_tls`, and `get_extra_info` [src/httpcore2/httpcore2/_backends/base.py:10-30]().

### Asynchronous Interfaces
- **`AsyncNetworkBackend`**: The async equivalent for establishing connections [src/httpcore2/httpcore2/_backends/base.py:77-97]().
- **`AsyncNetworkStream`**: The interface for asynchronous I/O, utilizing `async def` for `read`, `write`, `aclose`, and `start_tls` [src/httpcore2/httpcore2/_backends/base.py:55-74]().

### Mapping Code Entities to Network Concepts
This diagram shows how the abstract interfaces relate to concrete implementation classes used by the library.

**Entity Relationship Diagram**
```mermaid
classDiagram
    class NetworkBackend {
        <<interface>>
        +connect_tcp()
        +connect_unix_socket()
    }
    class AsyncNetworkBackend {
        <<interface>>
        +connect_tcp()
        +connect_unix_socket()
    }
    
    NetworkBackend <|-- SyncBackend
    NetworkBackend <|-- MockBackend
    
    AsyncNetworkBackend <|-- AnyIOBackend
    AsyncNetworkBackend <|-- TrioBackend
    AsyncNetworkBackend <|-- AutoBackend
    AsyncNetworkBackend <|-- AsyncMockBackend

    class NetworkStream {
        <<interface>>
        +read()
        +write()
        +start_tls()
    }
    
    NetworkStream <|-- SyncStream
    NetworkStream <|-- TLSinTLSStream
```
**Sources:** [src/httpcore2/httpcore2/_backends/base.py:10-97](), [src/httpcore2/httpcore2/_backends/sync.py:183-183](), [src/httpcore2/httpcore2/_backends/trio.py:109-109](), [src/httpcore2/httpcore2/_backends/auto.py:9-9]().

---

## Implementations

### SyncBackend
The `SyncBackend` uses the standard library `socket` and `ssl` modules [src/httpcore2/httpcore2/_backends/sync.py:4-5]().
- **TCP Connections**: Implemented via `SyncBackend.connect_tcp` [src/httpcore2/httpcore2/_backends/sync.py:183-191]().
- **TLS Upgrade**: `SyncStream.start_tls` wraps the existing socket using `ssl_context.wrap_socket` [src/httpcore2/httpcore2/_backends/sync.py:144-167]().
- **TLS-in-TLS**: A specialized `TLSinTLSStream` exists to handle cases where an `SSLSocket` needs further wrapping (e.g., for certain proxy configurations), using `ssl.MemoryBIO` to manually manage the handshake and I/O [src/httpcore2/httpcore2/_backends/sync.py:23-52]().

### TrioBackend
The `TrioBackend` provides native support for the Trio event loop [src/httpcore2/httpcore2/_backends/trio.py:6-6]().
- **Data Flow**: It wraps `trio.SocketStream` and `trio.SSLStream` [src/httpcore2/httpcore2/_backends/trio.py:21-23]().
- **Timeouts**: Implemented using `trio.fail_after` blocks around I/O operations [src/httpcore2/httpcore2/_backends/trio.py:33-35]().
- **Cancellation**: Leverages Trio's native cancellation support; exceptions like `trio.TooSlowError` are mapped to `httpcore2` internal exceptions like `ReadTimeout` [src/httpcore2/httpcore2/_backends/trio.py:27-31]().

### AnyIOBackend
The `AnyIOBackend` (implemented via `anyio`) allows `httpcore2` to run on either `asyncio` or `trio` by providing a compatibility layer [src/httpcore2/httpcore2/_backends/anyio.py:6-8]().

### AutoBackend
The `AutoBackend` is a dispatcher that detects the currently running async library using `current_async_library()` and instantiates either a `TrioBackend` or an `AnyIOBackend` on demand [src/httpcore2/httpcore2/_backends/auto.py:9-21]().

**Sources:** [src/httpcore2/httpcore2/_backends/sync.py:1-197](), [src/httpcore2/httpcore2/_backends/trio.py:1-157](), [src/httpcore2/httpcore2/_backends/auto.py:1-50]().

---

## Data Flow: Request to Socket

When a request is made through a `ConnectionPool`, the backend is used to obtain a stream.

**Request Stream Data Flow**
```mermaid
sequenceDiagram
    participant CP as ConnectionPool
    participant AB as AutoBackend
    participant TB as TrioBackend
    participant TS as TrioStream
    participant NS as trio.SocketStream

    CP->>AB: connect_tcp(host, port)
    AB->>AB: _init_backend() (detects Trio)
    AB->>TB: connect_tcp(host, port)
    TB->>NS: trio.open_tcp_stream()
    NS-->>TB: stream
    TB->>TS: TrioStream(stream)
    TS-->>CP: AsyncNetworkStream
    
    CP->>TS: write(request_bytes)
    TS->>NS: send_all(request_bytes)
```
**Sources:** [src/httpcore2/httpcore2/_backends/auto.py:30-37](), [src/httpcore2/httpcore2/_backends/trio.py:110-133](), [src/httpcore2/httpcore2/_backends/trio.py:37-49]().

---

## MockBackend and Testing

For testing without actual network I/O, `MockBackend` and `AsyncMockBackend` are provided. These take a list of bytes as input and replay them when `read()` is called on the resulting stream [src/httpcore2/httpcore2/_backends/mock.py:58-83]().

- **Mocking HTTP/2**: By setting `http2=True` in the constructor, the backend's `get_extra_info("ssl_object")` returns a mock object with `selected_alpn_protocol()` returning `"h2"` [src/httpcore2/httpcore2/_backends/mock.py:16-21]().
- **Stream Behavior**: The `MockStream` pops chunks from the provided buffer list on every read call [src/httpcore2/httpcore2/_backends/mock.py:24-36]().

**Sources:** [src/httpcore2/httpcore2/_backends/mock.py:1-143]().

---

# Page: SSL/TLS and Security

# SSL/TLS and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advanced/authentication.md](docs/advanced/authentication.md)
- [docs/advanced/event-hooks.md](docs/advanced/event-hooks.md)
- [docs/advanced/resource-limits.md](docs/advanced/resource-limits.md)
- [docs/advanced/ssl.md](docs/advanced/ssl.md)
- [docs/advanced/text-encodings.md](docs/advanced/text-encodings.md)
- [docs/advanced/timeouts.md](docs/advanced/timeouts.md)
- [src/httpcore2/LICENSE.md](src/httpcore2/LICENSE.md)
- [src/httpcore2/httpcore2/_ssl.py](src/httpcore2/httpcore2/_ssl.py)
- [src/httpcore2/httpcore2/_synchronization.py](src/httpcore2/httpcore2/_synchronization.py)
- [src/httpcore2/pyproject.toml](src/httpcore2/pyproject.toml)

</details>



This page provides a high-level overview of the security model employed across both packages (`httpx2` and `httpcore2`), detailing how SSL/TLS certificate verification, trust store integration, client-side certificates, and environment variables govern secure communication. 

This is a parent page. For deep technical implementation details, refer to the child pages:
- [SSL Context and Certificate Management](#5.1)
- [Environment Variables and Proxy Configuration](#5.2)

## Security Architecture Overview

Security in `httpx2` is structured as a tiered architecture. High-level client configuration options are processed by `httpx2`, while low-level socket and SSL/TLS handshakes are handled by `httpcore2`. By default, the client enforces strict SSL certificate validation for all HTTPS connections [docs/advanced/ssl.md:5-10]().

The following diagram illustrates how user-facing configuration, environment variables, and lower-level code entities interact during SSL context initialization.

### Security Configuration Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserConfig["User Configuration"]
        SystemTrust["System Trust Store"]
        EnvVars["Environment Variables"]
    end

    subgraph "Code Entity Space"
        Client["httpx2.Client(verify=...)"]
        CreateCtx["httpx2._config.create_ssl_context"]
        DefaultCtx["httpcore2.default_ssl_context()"]
        Truststore["truststore.SSLContext"]
        SSL_CERT_FILE["SSL_CERT_FILE / SSL_CERT_DIR"]
    end

    UserConfig --> Client
    Client --> CreateCtx
    CreateCtx --> DefaultCtx
    DefaultCtx --> Truststore
    EnvVars --> SSL_CERT_FILE
    SSL_CERT_FILE -.-> DefaultCtx
```
Sources: [src/httpcore2/httpcore2/_ssl.py:7-12](), [docs/advanced/ssl.md:23-35]()

## SSL Context and Certificate Management

The core of the security model revolves around Python's standard `ssl.SSLContext`. By default, `httpx2` integrates with the `truststore` package to leverage the host operating system's native certificate store [docs/advanced/ssl.md:23-25](), [src/httpcore2/pyproject.toml:46-46](). This ensures that corporate trust anchors and OS-installed certificates work out of the box without requiring manual `certifi` bundles.

Users can modify verification behavior using the `verify` parameter (accepting booleans, file paths, or custom `ssl.SSLContext` instances) or configure mutual TLS (mTLS) with client-side certificates [docs/advanced/ssl.md:12-70](). 

For full details on context creation hierarchy, custom CA bundles, and certificate loading, see [SSL Context and Certificate Management](#5.1).

Sources: [docs/advanced/ssl.md:12-70](), [src/httpcore2/httpcore2/_ssl.py:7-12]()

## Environment-Driven Configuration

The security and proxy infrastructure respects standard environment variables, enabling seamless configuration across containerized or restricted network environments. The `trust_env` parameter governs whether these environment variables are loaded [docs/environment_variables.md:4-7]().

Variables such as `SSL_CERT_FILE` and `SSL_CERT_DIR` directly influence how `httpcore2.default_ssl_context()` builds the SSL context [src/httpcore2/httpcore2/_ssl.py:7-12](), while proxy variables (`HTTP_PROXY`, `HTTPS_PROXY`, `ALL_PROXY`, `NO_PROXY`) control routing.

For complete documentation on environment precedence, proxy credential masking, and configuration rules, see [Environment Variables and Proxy Configuration](#5.2).

### Environment Variable Interaction
```mermaid
graph LR
    subgraph "Environment Variables"
        S_FILE["SSL_CERT_FILE"]
        S_DIR["SSL_CERT_DIR"]
        P_VAR["HTTPS_PROXY"]
    end

    subgraph "httpcore2 Logic"
        DefCtx["default_ssl_context()"]
        ProxyObj["httpcore2.Proxy"]
    end

    S_FILE --> DefCtx
    S_DIR --> DefCtx
    P_VAR --> ProxyObj
```
Sources: [src/httpcore2/httpcore2/_ssl.py:7-12](), [docs/environment_variables.md:20-25]()

## Key Security Components

| Component | Responsibility | Location |
| :--- | :--- | :--- |
| `default_ssl_context` | Fallback logic selecting between `SSL_CERT_FILE`, `SSL_CERT_DIR`, or `truststore`. | [src/httpcore2/httpcore2/_ssl.py:7-12]() |
| `truststore` | Integration with system-native certificate stores on Windows, macOS, and Linux. | [src/httpcore2/pyproject.toml:46-46]() |
| `verify` parameter | High-level client API for enabling, disabling, or customizing SSL verification. | [docs/advanced/ssl.md:3-21]() |
| `trust_env` | Client flag to toggle reading environment-based settings. | [docs/environment_variables.md:4-7]() |

Sources: [src/httpcore2/httpcore2/_ssl.py:7-12](), [docs/advanced/ssl.md:3-21](), [docs/environment_variables.md:4-7](), [src/httpcore2/pyproject.toml:46-46]()

---

# Page: SSL Context and Certificate Management

# SSL Context and Certificate Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advanced/authentication.md](docs/advanced/authentication.md)
- [docs/advanced/event-hooks.md](docs/advanced/event-hooks.md)
- [docs/advanced/resource-limits.md](docs/advanced/resource-limits.md)
- [docs/advanced/ssl.md](docs/advanced/ssl.md)
- [docs/advanced/text-encodings.md](docs/advanced/text-encodings.md)
- [docs/advanced/timeouts.md](docs/advanced/timeouts.md)
- [src/httpcore2/LICENSE.md](src/httpcore2/LICENSE.md)
- [src/httpcore2/httpcore2/_ssl.py](src/httpcore2/httpcore2/_ssl.py)
- [src/httpcore2/httpcore2/_synchronization.py](src/httpcore2/httpcore2/_synchronization.py)
- [src/httpcore2/pyproject.toml](src/httpcore2/pyproject.toml)
- [src/httpx2/httpx2/_api.py](src/httpx2/httpx2/_api.py)
- [src/httpx2/httpx2/_config.py](src/httpx2/httpx2/_config.py)
- [tests/httpx2/test_config.py](tests/httpx2/test_config.py)

</details>



## Purpose and Scope

This page details the implementation and configuration of SSL/TLS security within `httpx2` and its underlying network engine `httpcore2`. It covers how certificate verification is managed, how the library integrates with system trust stores via the `truststore` package, semantics of the `verify` parameter (`bool`, `str`, or `ssl.SSLContext`), client-side certificates (mTLS), and the low-level `httpcore2` `default_ssl_context()` utility [src/httpx2/httpx2/_config.py:23-76](), [src/httpcore2/httpcore2/_ssl.py:1-12]().

Sources: [src/httpx2/httpx2/_config.py:23-76](), [src/httpcore2/httpcore2/_ssl.py:1-12]()

---

## Overview of SSL Configuration and Data Flow

SSL management in `httpx2` is anchored by the `create_ssl_context` function in `httpx2._config`. This utility abstracts standard library `ssl.SSLContext` construction while establishing secure defaults such as mandatory hostname verification and certificate validation [src/httpx2/httpx2/_config.py:23-27]().

The resolution hierarchy checks user parameters, environment variables, and the host operating system trust store.

### Diagram: SSL Context Resolution Logic

```mermaid
graph TD
    START["ClientRequest"] --> VerifyParam{"verify parameter type?"}
    
    VerifyParam -- "False" --> InsecureContext["ssl.SSLContext(PROTOCOL_TLS_CLIENT)<br/>check_hostname = False<br/>verify_mode = CERT_NONE"]
    
    VerifyParam -- "True" --> TrustEnvCheck{"trust_env == True?"}
    
    TrustEnvCheck -- "Yes" --> EnvVars{"SSL_CERT_FILE or<br/>SSL_CERT_DIR set?"}
    EnvVars -- "SSL_CERT_FILE" --> FileContext["ssl.create_default_context(cafile=...)"]
    EnvVars -- "SSL_CERT_DIR" --> DirContext["ssl.create_default_context(capath=...)"]
    
    TrustEnvCheck -- "No" --> TruststoreContext["truststore.SSLContext(PROTOCOL_TLS_CLIENT)"]
    EnvVars -- "None" --> TruststoreContext
    
    VerifyParam -- "str (path)" --> PathContext["ssl.create_default_context(cafile/capath=path)"]
    VerifyParam -- "ssl.SSLContext" --> UserContext["Use provided ssl.SSLContext"]

    InsecureContext --> CertCheck{"cert parameter provided?"}
    FileContext --> CertCheck
    DirContext --> CertCheck
    TruststoreContext --> CertCheck
    PathContext --> CertCheck
    UserContext --> CertCheck

    CertCheck -- "Yes" --> LoadChain["ctx.load_cert_chain(cert)"]
    CertCheck -- "No" --> RETURN["Return ssl.SSLContext"]
    LoadChain --> RETURN
```

Sources: [src/httpx2/httpx2/_config.py:23-75](), [docs/advanced/ssl.md:23-47]()

---

## The Truststore and Certifi Hierarchy

By default, `httpx2` leverages `truststore` to tap directly into the native operating system certificate store (Windows Certificate Store, macOS Keychain, or Linux `/etc/ssl/certs`) [src/httpx2/httpx2/_config.py:39-40](). This design ensures that enterprise certificates, custom CAs deployed on hosts, and OS certificate updates are honored automatically without requiring manual `certifi` path wiring.

### Verification Parameter Semantics

| Value | Behavior | Implementation Details |
| :--- | :--- | :--- |
| `True` (Default) | Verifies host identity using system trust store or environment overrides. | Instantiates `truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT)` [src/httpx2/httpx2/_config.py:40-41](). |
| `False` | Disables certificate validation and hostname checking. **Insecure.** | Configures `ctx.check_hostname = False` and `ctx.verify_mode = ssl.CERT_NONE` [src/httpx2/httpx2/_config.py:42-45](). |
| `str` (Path) | Loads CA certificates from an explicit file path or directory. | **Deprecated.** Emits a `DeprecationWarning` and delegates to `ssl.create_default_context()` [src/httpx2/httpx2/_config.py:46-61](). |
| `ssl.SSLContext` | Uses a custom, pre-configured context instance directly. | Bypasses built-in context builders and returns the object unmodified [src/httpx2/httpx2/_config.py:62-63](). |

Sources: [src/httpx2/httpx2/_config.py:33-63](), [docs/advanced/ssl.md:23-35]()

---

## Client-Side Certificates (mTLS)

Mutual TLS (mTLS) allows remote servers to authenticate clients using cryptographic certificates. While `httpx2` historically permitted a `cert` parameter inside `create_ssl_context`, that approach is deprecated in favor of building an explicit `ssl.SSLContext` and invoking `.load_cert_chain()` [src/httpx2/httpx2/_config.py:65-70]().

To implement mTLS with `httpx2`:
1. Initialize a default or custom `ssl.SSLContext`.
2. Load the client certificate chain via `ctx.load_cert_chain()`.
3. Pass the resulting context instance to `Client(verify=ctx)` or `httpx2.request(..., verify=ctx)`.

```python
import ssl
import httpx2

ctx = ssl.create_default_context()
ctx.load_cert_chain(certfile="client.pem", keyfile="client.key")
client = httpx2.Client(verify=ctx)
```

Sources: [docs/advanced/ssl.md:60-71](), [src/httpx2/httpx2/_config.py:64-75]()

---

## Environment Variables (`SSL_CERT_FILE`, `SSL_CERT_DIR`)

When `trust_env=True` (the default), `create_ssl_context` honors standard OpenSSL environment variables [src/httpx2/httpx2/_config.py:27]():
* **`SSL_CERT_FILE`**: Directs the engine to load CA certificates from a specific `.pem` file [src/httpx2/httpx2/_config.py:35-36]().
* **`SSL_CERT_DIR`**: Directs the engine to load CA certificates from an OpenSSL hashed directory store [src/httpx2/httpx2/_config.py:37-38]().

When either environment variable is present, `httpx2` bypasses `truststore` and instantiates a standard library context using `ssl.create_default_context(cafile=...)` or `capath=...` [src/httpx2/httpx2/_config.py:35-38]().

Sources: [docs/environment_variables.md:55-79](), [src/httpx2/httpx2/_config.py:33-38]()

---

## Low-Level SSL in httpcore2 (`default_ssl_context`)

The underlying networking engine `httpcore2` provides a standalone helper function `default_ssl_context()` inside `httpcore2._ssl` [src/httpcore2/httpcore2/_ssl.py:7-12](). This utility provides identical environment variable detection and fallback behavior for connection pools operating independently of high-level `httpx2` wrappers.

### Diagram: httpcore2 SSL Utility Execution

```mermaid
graph LR
    subgraph httpcore2_ssl["httpcore2._ssl"]
        DefaultSSLContext["default_ssl_context()"] --> EnvCheck{"Check os.environ"}
        EnvCheck -- "SSL_CERT_FILE" --> CAFile["ssl.create_default_context(cafile=...)"]
        EnvCheck -- "SSL_CERT_DIR" --> CAPath["ssl.create_default_context(capath=...)"]
        EnvCheck -- "None" --> Truststore["truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT)"]
    end
```

Sources: [src/httpcore2/httpcore2/_ssl.py:1-12]()

---

## Implementation Details and Error Handling

`create_ssl_context` performs lazy imports of `ssl` and `truststore` to eliminate import-time overhead for non-secure or test environments [src/httpx2/httpx2/_config.py:28-32](). 

Key error conditions enforced during configuration validation:
* **Combining `verify=<str>` and `cert=...`**: Raises a `TypeError` because string-based certificate paths cannot be combined with separate client certificate chains without manually configuring an `ssl.SSLContext` [src/httpx2/httpx2/_config.py:46-52]().
* **Non-existent CA files**: Passing an invalid file path to `load_verify_locations()` raises an `IOError` [tests/httpx2/test_config.py:20-23]().
* **Invalid password / missing key**: Providing incorrect private key passwords or mismatched key/certificate pairs during `.load_cert_chain()` raises an `ssl.SSLError` [tests/httpx2/test_config.py:43-55]().

Sources: [src/httpx2/httpx2/_config.py:23-75](), [tests/httpx2/test_config.py:14-79]()

---

# Page: Environment Variables and Proxy Configuration

# Environment Variables and Proxy Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advanced/proxies.md](docs/advanced/proxies.md)
- [docs/compatibility.md](docs/compatibility.md)
- [docs/environment_variables.md](docs/environment_variables.md)
- [docs/http2.md](docs/http2.md)
- [src/httpx2/httpx2/_api.py](src/httpx2/httpx2/_api.py)
- [src/httpx2/httpx2/_config.py](src/httpx2/httpx2/_config.py)
- [tests/httpx2/test_config.py](tests/httpx2/test_config.py)

</details>



The `httpx2` library provides flexible configuration through environment variables, following industry conventions established by tools like `cURL` and `requests`. This configuration is managed primarily through the `trust_env` setting and the `Proxy` configuration object.

## The `trust_env` Parameter

By default, `httpx2` is configured to "trust" the environment, meaning it will automatically search for and apply settings from environment variables [docs/environment_variables.md:3-4]().

Users can disable this behavior globally on a client or for individual requests:
* **Client-level**: `httpx2.Client(trust_env=False)` [docs/environment_variables.md:6-6]().
* **Request-level**: `httpx2.get(..., trust_env=False)` [docs/environment_variables.md:7-7]().

### Configuration Data Flow
The following diagram illustrates how environment variables are resolved into the internal configuration state.

**Title: Environment Variable Resolution Flow**
```mermaid
graph TD
    subgraph "Environment Space"
        ENV_HTTP["HTTP_PROXY"]
        ENV_HTTPS["HTTPS_PROXY"]
        ENV_NO["NO_PROXY"]
        ENV_CERT_F["SSL_CERT_FILE"]
        ENV_CERT_D["SSL_CERT_DIR"]
    end

    subgraph "Code Entity Space (httpx2._config)"
        TRUST_ENV{"trust_env == True?"}
        CREATE_SSL["create_ssl_context()"]
        PROXY_OBJ["Proxy class"]
    end

    ENV_CERT_F --> TRUST_ENV
    ENV_CERT_D --> TRUST_ENV
    TRUST_ENV -- "Yes" --> CREATE_SSL
    
    ENV_HTTP --> PROXY_OBJ
    ENV_HTTPS --> PROXY_OBJ
    ENV_NO --> PROXY_OBJ

    style TRUST_ENV stroke-dasharray: 5 5
```
**Sources:** [src/httpx2/httpx2/_config.py:24-40](), [docs/environment_variables.md:4-7]()

---

## Proxy Configuration

`httpx2` recognizes standard proxy environment variables to route traffic through intermediary servers.

### Supported Environment Variables
| Variable | Purpose | Example Value |
| :--- | :--- | :--- |
| `HTTP_PROXY` | Proxy for `http://` requests [docs/environment_variables.md:24-24](). | `http://proxy.org:1234` |
| `HTTPS_PROXY` | Proxy for `https://` requests [docs/environment_variables.md:24-24](). | `http://proxy.org:5678` |
| `ALL_PROXY` | Fallback proxy for all requests [docs/environment_variables.md:24-24](). | `socks5://localhost:9050` |
| `NO_PROXY` | Comma-separated list of hosts to bypass proxies [docs/environment_variables.md:39-41](). | `127.0.0.1,example.com` |

### The `Proxy` Class and Credential Normalization
When a proxy URL is provided (via environment or code), it is encapsulated in the `Proxy` class [src/httpx2/httpx2/_config.py:177-194]().

1.  **Normalization**: The `Proxy` object parses the URL and extracts the `userinfo` section for authentication [tests/httpx2/test_config.py:162-168]().
2.  **Credential Masking**: For security, the `__repr__` of a `Proxy` object masks the password [tests/httpx2/test_config.py:168-168]().
3.  **Scheme Validation**: `httpx2` validates that the proxy scheme is supported (e.g., `http`, `https`, or `socks5`) [tests/httpx2/test_config.py:171-173]().

**Title: Proxy Object Initialization and Masking**
```mermaid
classDiagram
    class Proxy {
        +URL url
        +tuple auth
        +Headers headers
        +__init__(url, ssl_context, auth, headers)
    }
    note for Proxy "Normalizes 'http://user:pass@host' 
    into url='http://host' and 
    auth=('user', 'pass')"

    Proxy ..> URL : parses
```
**Sources:** [src/httpx2/httpx2/_config.py:177-194](), [tests/httpx2/test_config.py:162-168]()

---

## SSL/TLS Environment Variables

The library uses specific variables to locate Certificate Authority (CA) bundles, overriding default system trust stores.

### `SSL_CERT_FILE` and `SSL_CERT_DIR`
*   **`SSL_CERT_FILE`**: A path to a single CA bundle file [docs/environment_variables.md:59-61]().
*   **`SSL_CERT_DIR`**: A directory containing certificates processed by OpenSSL's `c_rehash` utility [docs/environment_variables.md:72-73]().

### Implementation in `create_ssl_context`
The function `create_ssl_context` in `httpx2._config` implements the following priority logic when `verify=True` and `trust_env=True`:
1.  Check `os.environ.get("SSL_CERT_FILE")`. If present, use `ssl.create_default_context(cafile=...)` [src/httpx2/httpx2/_config.py:34-36]().
2.  Check `os.environ.get("SSL_CERT_DIR")`. If present, use `ssl.create_default_context(capath=...)` [src/httpx2/httpx2/_config.py:37-38]().
3.  Fallback to the system trust store using `truststore.SSLContext` [src/httpx2/httpx2/_config.py:40-41]().

**Sources:** [docs/environment_variables.md:55-79](), [src/httpx2/httpx2/_config.py:24-41]()

---

## Proxy Mechanisms: Forward vs. Tunnel

`httpx2` handles two distinct proxying behaviors depending on the target URL scheme and proxy configuration:

1.  **Forwarding**: Used for HTTP requests. The proxy receives the full request and executes it on behalf of the client [docs/advanced/proxies.md:61-61]().
2.  **Tunnelling**: Used for HTTPS requests over an HTTP proxy. The client sends an `HTTP CONNECT` request to the proxy to establish a TCP tunnel, then performs a TLS handshake with the destination server through that tunnel [docs/advanced/proxies.md:62-62]().

### SOCKS Support
In addition to HTTP proxies, `httpx2` supports SOCKS5 via the `httpx2[socks]` extra [docs/advanced/proxies.md:73-75](). This allows routing traffic through SOCKS proxies by using the `socks5://` scheme in environment variables or configuration [docs/advanced/proxies.md:82-82]().

**Sources:** [docs/advanced/proxies.md:52-83]()

---

# Page: Async Support and Concurrency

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

# Page: AsyncClient Usage Patterns

# AsyncClient Usage Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/api.md](docs/api.md)
- [docs/async.md](docs/async.md)
- [docs/index.md](docs/index.md)
- [docs/quickstart.md](docs/quickstart.md)
- [mkdocs.yml](mkdocs.yml)
- [src/httpcore2/httpcore2/_utils.py](src/httpcore2/httpcore2/_utils.py)
- [src/httpx2/httpx2/_client.py](src/httpx2/httpx2/_client.py)
- [src/httpx2/httpx2/_content.py](src/httpx2/httpx2/_content.py)
- [src/httpx2/httpx2/_models.py](src/httpx2/httpx2/_models.py)
- [tests/httpcore2/test_models.py](tests/httpcore2/test_models.py)
- [tests/httpx2/client/test_async_client.py](tests/httpx2/client/test_async_client.py)
- [tests/httpx2/conftest.py](tests/httpx2/conftest.py)

</details>



The `AsyncClient` is the primary entry point for performing asynchronous HTTP requests in `httpx2`. It provides an `async`/`await` interface compatible with major asynchronous frameworks like `asyncio` and `trio` [docs/async.md:131-137](). This page details lifecycle management, connection pool reuse, asynchronous response/request streaming (`aiter_bytes`, `aiter_text`, `aiter_lines`, `aiter_raw`), manual stream modes with `.aclose()`, and differences between supported backends.

---

## Core Lifecycle and Connection Pooling

The `AsyncClient` is designed to be used as an asynchronous context manager [docs/async.md:18-23](). Entering the context block initializes or acquires the transport layer and underlying connection pool, while exiting the block ensures all open keep-alive connections are properly terminated [docs/async.md:48-66]().

### Connection Pool Reuse

For optimal performance, a single `AsyncClient` instance should be reused across multiple requests. Instantiating a new client inside a "hot loop" incurs significant overhead by repeatedly creating and destroying connection pools, which negates the benefits of HTTP connection keep-alive [docs/async.md:56-58]().

### Manual Management

When context manager usage is impractical, the client can be explicitly closed using `await client.aclose()` [docs/async.md:59-65]().

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant AC as "AsyncClient (src/httpx2/httpx2/_client.py)"
    participant AT as "AsyncHTTPTransport (src/httpx2/httpx2/_transports/default.py)"
    participant CP as "AsyncConnectionPool (src/httpcore2/httpcore2/_async/connection_pool.py)"

    App->>AC: "async with AsyncClient() as client"
    AC->>AT: "__aenter__()"
    
    App->>AC: "await client.get(url)"
    AC->>AT: "handle_async_request(request)"
    AT->>CP: "handle_async_request(request)"
    CP-->>AT: "AsyncResponse"
    AT-->>AC: "Response"
    AC-->>App: "Response"

    App->>AC: "End of context block"
    AC->>AT: "aclose()"
    AT->>CP: "aclose()"
    Note over CP: "Close all keep-alive connections"
```
**Diagram Title:** AsyncClient Connection Lifecycle
**Sources:** [docs/async.md:18-66](), [src/httpx2/httpx2/_client.py:1-2237]()

---

## Async Streaming

`httpx2` provides several asynchronous methods on the `Response` model for streaming response content, preventing large payloads from exhausting memory [docs/async.md:68-87]().

### Streaming Context Manager

The standard approach to response streaming uses `client.stream()`, which keeps the connection open during iteration and releases it immediately upon exiting the context block [docs/async.md:69-76]().

| Method | Description |
| :--- | :--- |
| `aiter_bytes([chunk_size])` | Streams response content chunk-by-chunk as `bytes` [docs/api.md:116]() |
| `aiter_text([chunk_size])` | Streams decoded text chunks [docs/api.md:118]() |
| `aiter_lines()` | Streams response content line-by-line as text [docs/api.md:119]() |
| `aiter_raw([chunk_size])` | Streams raw bytes without applying content decoders like gzip or brotli [docs/async.md:85]() |
| `aread()` | Conditionally reads the entire response body into memory while inside a stream block [docs/async.md:81]() |

### Manual Stream Mode and Resource Cleanup

When context blocks cannot enclose the entire stream lifecycle (such as passing a stream to a web framework like Starlette's `StreamingResponse`), you can enter "manual mode" by calling `await client.send(..., stream=True)` [docs/async.md:87-103](). 

> [!WARNING]
> In manual streaming mode, it is the developer's responsibility to ensure `await response.aclose()` is eventually called to avoid connection and resource leaks [docs/async.md:105-107]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        R["Response (src/httpx2/httpx2/_models.py)"]
        R_AC["aclose()"]
        R_AB["aiter_bytes()"]
        R_AT["aiter_text()"]
        R_AR["aiter_raw()"]
        R_AL["aiter_lines()"]
    end

    subgraph "Consumption Patterns"
        CM["Async Context Manager (client.stream)"]
        MM["Manual Mode (client.send(stream=True))"]
    end

    CM -->| "Automatically invokes" | R_AC
    MM -->| "Requires manual call to" | R_AC
    R_AB -->| "Yields" | Bytes["Bytes Chunks"]
    R_AT -->| "Yields" | Text["Decoded Text Chunks"]
    R_AR -->| "Yields" | Raw["Raw Encoded Bytes"]
    R_AL -->| "Yields" | Lines["Text Lines"]
```
**DiagramTitle:** Response Streaming Architecture and Consumption Patterns
**Sources:** [docs/async.md:68-107](), [src/httpx2/httpx2/_models.py:1-1273]()

---

## Request Streaming

To upload streaming request payloads with an `AsyncClient`, pass an asynchronous generator yielding `bytes` into the `content` parameter [docs/async.md:109-116]().

```python
async def upload_bytes():
    yield b"data chunk 1"
    yield b"data chunk 2"

async with httpx2.AsyncClient() as client:
    await client.post("https://example.com/upload", content=upload_bytes())
```
**Sources:** [docs/async.md:108-118]()

---

## Supported Async Environments and Trio vs Asyncio Differences

`httpx2` supports `asyncio`, `trio`, and `anyio` as underlying async execution models [docs/async.md:132-192](). It uses runtime inspection via `sniffio` to detect the active event loop and instantiates the matching networking backend and concurrency primitives.

### Concurrency Framework Comparison

| Feature | AsyncIO | Trio | AnyIO |
| :--- | :--- | :--- | :--- |
| **Backend Implementation** | Standard Library [docs/async.md:139]() | External `trio` package [docs/async.md:158]() | Abstraction over both [docs/async.md:177]() |
| **Concurrency Philosophy** | Callback/Future/Task based | Structured Concurrency [docs/async.md:159]() | Multi-backend compatibility |
| **Client Initialization** | `async with httpx2.AsyncClient()` | `async with httpx2.AsyncClient()` | `async with httpx2.AsyncClient()` |

### Trio vs. AsyncIO Behavioral Notes
* **Event Loop Detection:** `httpx2` relies on `sniffio.current_async_library()` to determine whether it runs under `asyncio` or `trio`, configuring stream readers and writers accordingly.
* **Sleep and Primitives:** Concurrency tests toggle between backend-specific primitives (e.g., `asyncio.sleep` vs `trio.sleep`) [tests/httpx2/concurrency.py:11-15]().
* **AnyIO Compatibility:** AnyIO can execute `AsyncClient` under either backend by passing `backend='trio'` or defaulting to `asyncio` [docs/async.md:177-191]().

**Sources:** [docs/async.md:132-192](), [tests/httpx2/concurrency.py:11-15]()

---

# Page: Synchronization Primitives and unasync Code Generation

# Synchronization Primitives and unasync Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/check](scripts/check)
- [scripts/lint](scripts/lint)
- [scripts/unasync.py](scripts/unasync.py)
- [src/httpcore2/LICENSE.md](src/httpcore2/LICENSE.md)
- [src/httpcore2/httpcore2/_ssl.py](src/httpcore2/httpcore2/_ssl.py)
- [src/httpcore2/httpcore2/_synchronization.py](src/httpcore2/httpcore2/_synchronization.py)
- [src/httpcore2/pyproject.toml](src/httpcore2/pyproject.toml)
- [tests/httpcore2/concurrency.py](tests/httpcore2/concurrency.py)

</details>



## Purpose and Scope
This section details the mechanisms used to maintain a single source of truth for both asynchronous and synchronous codebases within `httpx2` and `httpcore2`. It covers the `scripts/unasync.py` transformation pipeline, the synchronization abstraction layer in `src/httpcore2/httpcore2/_synchronization.py` supporting `asyncio` and `trio`, and testing utilities for concurrent behaviors.

---

## The unasync Code Generation Strategy

The `httpx2` project follows an "async-first" development pattern. To avoid the maintenance burden of manually duplicating logic for synchronous and asynchronous APIs, the project uses a custom script, `scripts/unasync.py`, to automatically generate synchronous code from asynchronous source files.

### Implementation and Data Flow

The `unasync` process works by applying regular expression substitutions from the `SUBS` table to source files located in `_async` directories, outputting the results into corresponding `_sync` directories [scripts/unasync.py:7-94]().

**Natural Language to Code Entity Space: unasync Pipeline**
```mermaid
graph TD
    AsyncSourceCode["src/httpcore2/_async/*.py"] --> UnasyncEngine["scripts/unasync.py:unasync_dir"]
    TestAsyncSource["tests/httpcore2/_async/*.py"] --> UnasyncEngine
    RegexSubTable["scripts/unasync.py:SUBS"] --> UnasyncEngine
    UnasyncEngine --> SyncGeneratedCode["src/httpcore2/_sync/*.py"]
    UnasyncEngine --> TestSyncGenerated["tests/httpcore2/_sync/*.py"]
```
Sources: [scripts/unasync.py:7-94]()

### The SUBS Substitution Table
The `SUBS` table in `scripts/unasync.py` defines the transformation rules. Key substitutions include:

| Async Pattern | Sync Replacement | Description |
|:---|:---|:---|
| `async def` | `def` | Function definition conversion [scripts/unasync.py:15]() |
| `await ` | (empty) | Removal of await keywords [scripts/unasync.py:18]() |
| `Async([A-Z]...)` | `\1` | Strips "Async" prefix from class names (e.g., `AsyncClient` -> `Client`) [scripts/unasync.py:14]() |
| `__aenter__` | `__enter__` | Context manager conversion [scripts/unasync.py:25-26]() |
| `aclose` | `close` | Method name normalization [scripts/unasync.py:20]() |
| `AutoBackend` | `SyncBackend` | Swaps the backend implementation [scripts/unasync.py:30]() |

The script also includes a `--check` mode used in CI (`scripts/check`) to ensure that the generated sync code is up-to-date with the async source [scripts/unasync.py:82-93](), [scripts/check:11]().

Sources: [scripts/unasync.py:7-31](), [scripts/unasync.py:67-104](), [scripts/check:11]()

---

## Synchronization Primitives in httpcore2

Because the codebase must support `asyncio`, `trio`, and standard multi-threading (sync), it uses an abstraction layer for synchronization primitives in `src/httpcore2/httpcore2/_synchronization.py`.

### Backend Detection
The library uses `sniffio` to detect the active asynchronous loop at runtime. The `current_async_library()` function identifies if the code is running under `asyncio` or `trio` [src/httpcore2/httpcore2/_synchronization.py:27-44]().

### Abstracted Primitives and Mapping
The following classes provide a unified API that delegates to the appropriate backend (Trio, AnyIO/Asyncio, or Threading):

1.  **`AsyncLock`**: Wraps `trio.Lock` or `anyio.Lock`. It performs lazy initialization via `setup()` upon first entry to determine the correct backend [src/httpcore2/httpcore2/_synchronization.py:47-90]().
2.  **`AsyncEvent`**: Provides an awaitable `wait()` and a thread-safe `set()`. It handles timeout mapping between `trio.TooSlowError` and `TimeoutError` to a unified `PoolTimeout` [src/httpcore2/httpcore2/_synchronization.py:112-151]().
3.  **`AsyncSemaphore`**: Manages connection limits (e.g., `max_connections`) across different async backends [src/httpcore2/httpcore2/_synchronization.py:153-183]().
4.  **`AsyncShieldCancellation`**: Protects critical cleanup operations (like closing a socket) from being interrupted by task cancellation [src/httpcore2/httpcore2/_synchronization.py:185-206]().

**Natural Language to Code Entity Space: Synchronization Dispatch**
```mermaid
graph TD
    SniffioDetector["httpcore2._synchronization.current_async_library"] --> CheckBackend{Backend Type}
    CheckBackend -->|trio| TrioLock["trio.Lock"]
    CheckBackend -->|asyncio| AnyioLock["anyio.Lock"]
    
    AsyncLockClass["httpcore2._synchronization.AsyncLock"] --> SniffioDetector
    AsyncEventClass["httpcore2._synchronization.AsyncEvent"] --> SniffioDetector
    AsyncSemaphoreClass["httpcore2._synchronization.AsyncSemaphore"] --> SniffioDetector
```
Sources: [src/httpcore2/httpcore2/_synchronization.py:27-206]()

---

## Connection Pool Integration

The synchronization primitives are primarily utilized within `ConnectionPool` and `AsyncConnectionPool` to manage request queuing and connection limits.

### The PoolRequest Lifecycle
When a request is made, a `PoolRequest` (or `AsyncPoolRequest`) is created. It uses an `Event` to signal when a connection has been assigned by the pool.

*   **Async**: `AsyncPoolRequest` uses `AsyncEvent` and `await self._connection_acquired.wait()` [src/httpcore2/httpcore2/_synchronization.py:112-151]().
*   **Sync**: `PoolRequest` uses `Event` (unasync-ed from `AsyncEvent`) and `self._connection_acquired.wait()`.

### Threading Safety in Async Contexts
The `AsyncThreadLock` is a specialized primitive (`httpcore2._synchronization.AsyncThreadLock`). In the synchronous generated code, it maps to a real `threading.Lock`. However, in the async source, it is a no-op [src/httpcore2/httpcore2/_synchronization.py:92-110](). This allows the connection pool to protect internal state mutation during synchronous execution without incurring the overhead of a lock when running on a single-threaded async event loop.

**Pool Synchronization Sequence**
```mermaid
sequenceDiagram
    participant CP as ConnectionPool
    participant PR as PoolRequest
    participant EV as AsyncEvent

    PR->>EV: wait(timeout)
    Note over PR, EV: "Blocks or Awaits connection assignment"
    
    CP->>CP: find_available_connection()
    CP->>PR: assign_to_connection(conn)
    PR->>EV: set()
    
    EV-->>PR: resume execution
    PR-->>CP: return allocated connection
```
Sources: [src/httpcore2/httpcore2/_synchronization.py:92-151]()

---

## Testing Concurrency
For testing purposes, the project implements a `Nursery` abstraction in `tests/httpcore2/concurrency.py`. This mimics Trio's nursery API (`open_nursery`) but uses `threading.Thread` to allow the same test logic to verify concurrent behavior in both sync and async environments [tests/httpcore2/concurrency.py:12-42]().

Sources: [tests/httpcore2/concurrency.py:12-42]()

---

# Page: Streaming Protocols: SSE and WebSockets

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

# Page: Server-Sent Events (SSE)

# Server-Sent Events (SSE)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/exceptions.md](docs/exceptions.md)
- [docs/sse.md](docs/sse.md)
- [scripts/build](scripts/build)
- [src/httpx2/httpx2/_sse.py](src/httpx2/httpx2/_sse.py)
- [tests/httpx2/test_sse.py](tests/httpx2/test_sse.py)

</details>



## Purpose and Scope

This page documents the Server-Sent Events (SSE) subsystem implemented in `src/httpx2/httpx2/_sse.py` [src/httpx2/httpx2/_sse.py:1-205] and tested in `tests/httpx2/test_sse.py` [tests/httpx2/test_sse.py:1-177]. It covers the core data models (`ServerSentEvent`), exceptions (`SSEError`), the parsing engine (`_SSEParser`, `_SSELineDecoder`, `_SSEEventDecoder`), the public `EventSource` and client helper integration (`client.sse()`), event stream validation rules, buffering bounds, and retry semantics.

---

## Core Components and Data Models

The SSE implementation centers on three primary types exposed by the `httpx2` namespace:

*   `SSEError`: A specialized exception subclassing `TransportError` raised when an SSE connection fails validation or exceeds event size limits [src/httpx2/httpx2/_sse.py:42-45] (see also `docs/exceptions.md` [docs/exceptions.md:27-27]).
*   `ServerSentEvent`: A frozen dataclass representing a discrete event frame with attributes `event`, `data`, `id`, and `retry` [src/httpx2/httpx2/_sse.py:48-54]. It provides a `.json()` helper method to deserialize payload data [src/httpx2/httpx2/_sse.py:55-56].
*   `EventSource`: Manages the lifecycle of an SSE response stream, performing content-type validation and providing synchronous and asynchronous iteration iterators [src/httpx2/httpx2/_sse.py:196-205] (see also `docs/sse.md` [docs/sse.md:5-24]).

```mermaid
title "SSE Component Architecture and Data Flow"
graph TD
    Client["Client / AsyncClient"] -->|Calls sse()| EventSource[EventSource]
    EventSource -->|Wraps| Response[Response]
    EventSource -->|Feeds text stream| SSEParser[_SSEParser]
    SSEParser -->|Raw chunks| SSELineDecoder[_SSELineDecoder]
    SSELineDecoder -->|Parsed lines| SSEEventDecoder[_SSEEventDecoder]
    SSEEventDecoder -->|Constructs| ServerSentEvent[ServerSentEvent]
    SSEEventDecoder -->|Raises on overflow| SSEError[SSEError]
```
Sources: `src/httpx2/httpx2/_sse.py:42-205`, `docs/sse.md:5-87`, `docs/exceptions.md:27-79`

---

## Event Stream Parsing Architecture

The stream parsing engine breaks down the incoming raw HTTP body text into line segments and maps those lines into SSE field assignments.

### Line Decoding (`_SSELineDecoder`)
`_SSELineDecoder` normalizes line endings across `\r\n`, `\r`, and `\n` [src/httpx2/httpx2/_SSELineDecoder:127-145]. It maintains a internal buffer of unmatched partial text fragments (`_parts`), tracks the pending byte size (`_pending_size`), and handles trailing carriage return states (`_trailing_cr`) across chunk boundaries [src/httpx2/httpx2/_sse.py:127-175].

### Event Decoding (`_SSEEventDecoder`)
`_SSEEventDecoder` parses individual text lines according to the WAP / HTML5 Server-Sent Events specification [src/httpx2/httpx2/_sse.py:59-114]:
*   Lines starting with `:` are treated as comments and ignored [src/httpx2/httpx2/_sse.py:87-88].
*   Lines are split into `fieldname` and `value` at the first colon `:` [src/httpx2/httpx2/_sse.py:93-94].
*   Recognized fields include `event`, `data`, `id`, and `retry` [src/httpx2/httpx2/_sse.py:96-111].
*   Multiple `data:` lines are accumulated and joined with newlines (`\n`) when dispatching [src/httpx2/httpx2/_sse.py:77-77, 99-101].
*   Invalid `retry` values (non-integers) and `id` fields containing null bytes (`\0`) are safely ignored [src/httpx2/httpx2/_sse.py:102-111].
*   A blank line (`\n`) dispatches the accumulated event and resets the state [src/httpx2/httpx2/_sse.py:69-85].

### Buffer Size Limiting
To prevent denial-of-service via unbounded buffering of unterminated streams, `_SSEEventDecoder` checks the cumulative byte length of the in-progress event against `max_event_size` [src/httpx2/httpx2/_sse.py:122-125]. If the accumulated size exceeds the limit (defaulting to 1 MiB via `DEFAULT_MAX_EVENT_SIZE_BYTES`), an `SSEError` is raised [src/httpx2/httpx2/_sse.py:35-35, 122-125] (see also `docs/sse.md` [docs/sse.md:77-87]).

Sources: `src/httpx2/httpx2/_sse.py:59-194`, `docs/sse.md:77-87`

---

## Client Integration and `client.sse()`

The `Client` and `AsyncClient` classes expose a `.sse()` helper method that initiates an HTTP request, injects default `Accept: text/event-stream` and `Cache-Control: no-store` headers, and yields an `EventSource` instance [src/httpx2/httpx2/_sse.py:196-205] (see also `docs/sse.md` [docs/sse.md:10-33]).

```mermaid
title "Client SSE Invocation and Validation Lifecycle"
graph TD
    UserCode["User Application Code"] -->|client.sse()| ClientHelper["Client / AsyncClient"]
    ClientHelper -->|Issues HTTP Request| TransportLayer["Transport Layer (HTTPTransport)"]
    TransportLayer -->|Returns| ResponseObj[Response]
    ResponseObj -->|EventSource validates Content-Type| ContentCheck{Is text/event-stream?}
    ContentCheck -->|Yes| StreamIter["Iterate ServerSentEvent objects"]
    ContentCheck -->|No| RaiseError["Raise SSEError"]
```
Sources: `src/httpx2/httpx2/_sse.py:196-205`, `docs/sse.md:10-75`

### Content-Type Validation
When iteration begins, `EventSource` verifies that the response Content-Type header matches `text/event-stream` (case-insensitive, ignoring parameters like `charset=utf-8`) [src/httpx2/httpx2/_sse.py:205-205] (see also `tests/httpx2/test_sse.py` [tests/httpx2/test_sse.py:135-168]). If the content type does not match, an `SSEError` is raised [src/httpx2/httpx2/_sse.py:42-45] (see also `docs/sse.md` [docs/sse.md:65-75]).

Sources: `src/httpx2/httpx2/_sse.py:196-205`, `tests/httpx2/test_sse.py:135-168`, `docs/sse.md:65-75`

---

Level-specific error semantics and behavior are verified through comprehensive unit tests covering sync/async execution modes, custom payloads, malformed headers, and boundary checks [tests/httpx2/test_sse.py:1-177].

Sources: `tests/httpx2/test_sse.py:1-177`

---

# Page: WebSockets

# WebSockets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/websockets.md](docs/websockets.md)
- [src/httpx2/httpx2/websockets/__init__.py](src/httpx2/httpx2/websockets/__init__.py)
- [src/httpx2/httpx2/websockets/_api.py](src/httpx2/httpx2/websockets/_api.py)
- [src/httpx2/httpx2/websockets/_exceptions.py](src/httpx2/httpx2/websockets/_exceptions.py)
- [src/httpx2/httpx2/websockets/_ping.py](src/httpx2/httpx2/websockets/_ping.py)
- [src/httpx2/httpx2/websockets/_transport.py](src/httpx2/httpx2/websockets/_transport.py)
- [tests/httpx2/websockets/conftest.py](tests/httpx2/websockets/conftest.py)
- [tests/httpx2/websockets/test_api.py](tests/httpx2/websockets/test_api.py)
- [tests/httpx2/websockets/test_high_level.py](tests/httpx2/websockets/test_high_level.py)
- [tests/httpx2/websockets/test_transport.py](tests/httpx2/websockets/test_transport.py)

</details>



This wiki page documents the vendored `websockets` subpackage within `httpx2`, providing full-duplex communication channels over HTTP/HTTPS/WS/WSS connections. WebSocket capabilities require the optional `wsproto` dependency (`pip install 'httpx2[ws]'`) and are derived from the `httpx-ws` package [src/httpx2/httpx2/websockets/__init__.py:1-57]().

---

## Opening Sessions and Client Entrypoints

WebSocket sessions are managed via high-level context managers available on standard `Client` and `AsyncClient` instances (`client.websocket()`), as well as the top-level `httpx2.websocket()` entrypoint [docs/websockets.md:11-41](). 

The underlying implementation uses `WebSocketClient`, `AsyncWebSocketClient`, `WebSocketSession`, and `AsyncWebSocketSession` defined in `src/httpx2/httpx2/websockets/_api.py` [src/httpx2/httpx2/websockets/__init__.py:29-35](). When entering a session context manager, a background thread (for sync `WebSocketSession`) or task handles incoming frames and keepalive pings [src/httpx2/httpx2/websockets/_api.py:126-144]().

```mermaid
graph TD
    A["Client"] -->| "client.websocket()" | B["WebSocketClient"]
    B -->| "connects & upgrades" | C["WebSocketSession"]
    C -->| "reads/writes frames" | D["NetworkStream"]
    
    E["AsyncClient"] -->| "client.websocket()" | F["AsyncWebSocketClient"]
    F -->| "connects & upgrades" | G["AsyncWebSocketSession"]
    G -->| "reads/writes frames" | H["AsyncNetworkStream"]
```
Sources: [src/httpx2/httpx2/websockets/_api.py:72-144](), [docs/websockets.md:11-41]()

---

## Message Transmission and Subprotocols

The `WebSocketSession` and `AsyncWebSocketSession` classes provide dedicated methods for sending and receiving text, binary, and JSON payloads [docs/websockets.md:42-82]().

- **Sending**: `send_text()`, `send_bytes()`, `send_json()`, or raw `send(event)` using `wsproto.events.Event` objects [src/httpx2/httpx2/websockets/_api.py:156-199]().
- **Receiving**: `receive_text()`, `receive_bytes()`, or `receive_json()`, which block until a message arrives or a timeout is reached [docs/websockets.md:52-69](). Fragmented messages are automatically reassembled [tests/httpx2/websockets/test_high_level.py:68-117]().
- **Subprotocols**: Negotiated via the `subprotocols` argument during connection, with the agreed subprotocol exposed on `ws.subprotocol` [docs/websockets.md:73-81]().

| Method / Attribute | Type / Return | Description |
| ------------------ | ------------- | ----------- |
| `ws.send_text(data)` | `None` | Sends a UTF-8 text frame. |
| `ws.send_bytes(data)` | `None` | Sends a binary frame. |
| `ws.send_json(data, mode)` | `None` | Serializes to JSON and sends as text or binary frame. |
| `ws.receive_text(timeout)` | `str` | Receives and decodes a text message. |
| `ws.subprotocol` | `str \| None` | The accepted subprotocol string, if any. |
| `ws.response` | `Response \| None` | The HTTP 101 upgrade response object. |

Sources: [src/httpx2/httpx2/websockets/_api.py:72-199](), [docs/websockets.md:42-82]()

---

## Keepalive Pings and PingManager

To prevent silent connection drops, `WebSocketSession` maintains an automatic keepalive ping interval [docs/websockets.md:83-93](). The state tracking for pings and their corresponding `pong` acknowledgements is handled by `PingManager` and `AsyncPingManager` [src/httpx2/httpx2/websockets/_ping.py:9-43]().

```mermaid
graph TD
    subgraph "Ping Management Architecture"
        PM["PingManager"] -->| "_pings dict" | TE["threading.Event / anyio.Event"]
        WS["WebSocketSession"] -->| "creates ping" | PM
        WS -->| "sends wsproto.events.Ping" | NS["NetworkStream"]
        NS -->| "receives Pong frame" | PM
        PM -->| "event.set()" | TE
    end
```
Sources: [src/httpx2/httpx2/websockets/_ping.py:9-43](), [src/httpx2/httpx2/websockets/_api.py:106-108]()

---

## wsproto Transport and ASGI Testing

WebSocket communication over local ASGI applications (such as Starlette or FastAPI) is supported via `ASGIWebSocketTransport`, which pairs with `ASGIWebSocketAsyncNetworkStream` to bridge ASGI scope/receive/send protocols with `wsproto` [src/httpx2/httpx2/websockets/_transport.py:39-162]().

```mermaid
graph TD
    AC["AsyncClient"] -->| "ASGIWebSocketTransport" | AS["ASGIWebSocketAsyncNetworkStream"]
    AS -->| "initiates upgrade & scope" | APP["ASGI Application"]
    APP -->| "websocket.accept / send" | AS
    AS -->| "wsproto frame translation" | WSS["AsyncWebSocketSession"]
```
Sources: [src/httpx2/httpx2/websockets/_transport.py:39-162](), [docs/websockets.md:138-153]()

---

## WebSocket Exception Hierarchy

All exceptions specific to WebSockets inherit from `HTTPXWSException` and reside in the `httpx2.websockets` namespace [docs/websockets.md:114-137]().

```mermaid
graph TD
    EX["Exception"] --> HE["HTTPXWSException"]
    HE --> WU["WebSocketUpgradeError"]
    HE --> WD["WebSocketDisconnect"]
    HE --> WIT["WebSocketInvalidTypeReceived"]
    HE --> WNE["WebSocketNetworkError"]
```
Sources: [src/httpx2/httpx2/websockets/_exceptions.py:11-55](), [docs/websockets.md:114-137]()

---

# Page: CLI and Logging

# CLI and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [docs/advanced/extensions.md](docs/advanced/extensions.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/logging.md](docs/logging.md)
- [src/httpcore2/httpcore2/_models.py](src/httpcore2/httpcore2/_models.py)
- [src/httpx2/httpx2/_main.py](src/httpx2/httpx2/_main.py)
- [tests/httpx2/models/test_headers.py](tests/httpx2/models/test_headers.py)

</details>



The `httpx2` project provides a comprehensive suite for both interacting with web services via a terminal and observing the internal mechanics of the networking stack. This functionality is split between a high-level Command-Line Interface (CLI) and a granular tracing/logging subsystem that spans both `httpx2` and `httpcore2`.

### Command-Line Interface

The `httpx2` CLI is a "next generation" HTTP client tool that allows users to perform requests directly from the terminal [src/httpx2/httpx2/_main.py:29-33](). It is built using `click` and utilizes `rich` and `pygments` to provide syntax-highlighted output for headers and response bodies [src/httpx2/httpx2/_main.py:8-15]().

The CLI supports a wide array of HTTP features, including:
*   **Request Configuration**: Custom methods, query parameters, headers, and cookies [src/httpx2/httpx2/_main.py:39-60]().
*   **Body Content**: Support for raw content, form data, multipart files, and JSON [src/httpx2/httpx2/_main.py:48-54]().
*   **Security and Networking**: SSL verification toggles, HTTP/2 support, and proxy configuration [src/httpx2/httpx2/_main.py:69-82]().
*   **Output Management**: Verbose mode for inspecting the request/response lifecycle and a download flag for saving binary data to files [src/httpx2/httpx2/_main.py:84-88]().

For details, see [Command-Line Interface](#8.1).

### Logging and Tracing

`httpx2` leverages Python's standard `logging` module to provide visibility into its operations. Logging is tiered between the high-level `httpx2` logger, which tracks request/response summaries, and the low-level `httpcore2` logger, which tracks connection-level events [docs/logging.md:33-42]().

The `httpcore2` layer implements a specialized tracing hook system via the `"trace"` extension. This allows the library to emit detailed events such as `connection.connect_tcp.started`, `http11.send_request_headers.started`, and `start_tls.complete` [docs/logging.md:23-39](), [docs/advanced/extensions.md:48-63](). These events can be captured by the CLI's `trace` callback to provide real-time feedback on connection establishment and protocol handshakes [src/httpx2/httpx2/_main.py:193-195]().

For details, see [Logging and Tracing](#8.2).

### System Overview: CLI to Trace Lifecycle

The following diagram illustrates how a CLI command triggers internal tracing events that are then formatted back to the user.

**CLI Trace Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "User Command"["'httpx2 --verbose'"]
    end

    subgraph "Code Entity Space"
        CLI_Main["httpx2._main:main"]
        Trace_Func["httpx2._main:trace"]
        HTTPX_Client["httpx2._client:Client"]
        Core_Extensions["httpcore2._models:Extensions"]
        
        CLI_Main -->|"instantiates"| HTTPX_Client
        CLI_Main -->|"registers"| Trace_Func
        HTTPX_Client -->|"passes extensions['trace']"| Core_Extensions
        Core_Extensions -->|"calls back"| Trace_Func
        Trace_Func -->|"renders via"| Rich["rich.console:Console"]
    end

    "User Command" -.-> CLI_Main
```
Sources: [src/httpx2/httpx2/_main.py:193-200](), [docs/logging.md:23-39](), [docs/advanced/extensions.md:35-48](), [src/httpcore2/httpcore2/_models.py:19]()

### Component Relationships

The CLI and Logging systems bridge the gap between user interaction and low-level protocol events.

| Component | Responsibility | Primary Entity |
| :--- | :--- | :--- |
| **CLI Entrypoint** | Argument parsing and execution flow. | `httpx2._main:main` [src/httpx2/httpx2/_main.py:8-21]() |
| **Response Rendering** | Syntax highlighting and JSON formatting. | `httpx2._main:print_response` [src/httpx2/httpx2/_main.py:152-169]() |
| **High-level Logging** | INFO/DEBUG logs for HTTP transactions. | `httpx2` logger [docs/logging.md:33-33]() |
| **Network Tracing** | Granular events for TCP/TLS/HTTP states. | `httpcore2` logger / `trace` hooks [docs/logging.md:23-39](), [docs/advanced/extensions.md:35-98]() |

**CLI Component Interaction**
```mermaid
sequenceDiagram
    participant User
    participant CLI as "httpx2._main:main"
    participant Client as "httpx2._client:Client"
    participant Trace as "httpcore2:Tracing"

    User->>CLI: httpx2 https://example.com --verbose
    CLI->>Client: .get(url, extensions={'trace': trace})
    Client->>Trace: Execute Network Operation
    Trace-->>CLI: callback: connection.connect_tcp.started
    CLI->>User: Display "[trace] connection.connect_tcp.started"
    Trace-->>Client: Connection established
    Client-->>CLI: Response object
    CLI->>User: Print Highlighted Response
```
Sources: [src/httpx2/httpx2/_main.py:193-210](), [docs/logging.md:1-42](), [docs/advanced/extensions.md:35-48]()

---
- [Command-Line Interface](#8.1) — Documents the httpx2 CLI (httpx2._main:main): all flags (--method, --json, --content, --verbose, --follow-redirects, --auth, --download), the trace callback for verbose connection output, and syntax-highlighted response rendering via rich/pygments.
- [Logging and Tracing](#8.2) — Covers the httpcore2 _trace.py extension hook, the trace event names (connection.connect_tcp.started, http11.send_request_headers, etc.), how to configure Python logging for httpx2 and httpcore2, and Logfire/OpenTelemetry observability.

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/httpcore2/httpcore2/_models.py](src/httpcore2/httpcore2/_models.py)
- [src/httpx2/httpx2/_main.py](src/httpx2/httpx2/_main.py)
- [src/httpx2/pyproject.toml](src/httpx2/pyproject.toml)
- [tests/httpx2/client/test_client.py](tests/httpx2/client/test_client.py)
- [tests/httpx2/models/test_headers.py](tests/httpx2/models/test_headers.py)
- [tests/httpx2/models/test_responses.py](tests/httpx2/models/test_responses.py)
- [tests/httpx2/test_main.py](tests/httpx2/test_main.py)

</details>



The `httpx2` package includes a command-line interface (CLI) that allows users to interact with HTTP services directly from the terminal. It is designed to be a modern alternative to tools like `curl`, providing features such as automatic syntax highlighting for JSON and HTML, formatted request/response inspection, and connection tracing.

The CLI is implemented using the `click` library and leverages `rich` and `pygments` for terminal rendering [src/httpx2/pyproject.toml:61-63]().

## Implementation Overview

The entry point for the CLI is the `main` function located in `httpx2._main` [src/httpx2/httpx2/_main.py:218-356](). When the package is installed, the `httpx2` command is registered via the `project.scripts` configuration [src/httpx2/pyproject.toml:81]().

### Core Components and Data Flow

The CLI follows a standard lifecycle:
1.  **Argument Parsing**: `click` parses command-line flags into Python variables.
2.  **Client Initialization**: A sync `Client` is instantiated with configurations like `timeout`, `proxy`, and `verify` [src/httpx2/httpx2/_main.py:269-281]().
3.  **Request Execution**: The client executes the request. If `--verbose` is enabled, a `trace` callback is used to capture low-level connection events [src/httpx2/httpx2/_main.py:291-314]().
4.  **Rendering**: The response headers and body are processed and printed to the console using `rich` [src/httpx2/httpx2/_main.py:328-348]().

### CLI Execution Logic
The following diagram illustrates the relationship between the CLI command and the underlying `httpx2` entities.

**CLI to Code Entity Mapping**
```mermaid
graph TD
    subgraph "CLI Layer (httpx2._main)"
        CMD["httpx2 <URL>"] --> MAIN["main()"]
        MAIN --> TRACE["trace() callback"]
        MAIN --> DISP["print_response()"]
    end

    subgraph "Client Layer (httpx2._client)"
        MAIN --> CLIENT["Client"]
        CLIENT --> SEND["Client.send()"]
    end

    subgraph "Models (httpx2._models)"
        SEND --> REQ["Request"]
        SEND --> RESP["Response"]
    end

    subgraph "Rendering (rich/pygments)"
        DISP --> LEXER["get_lexer_for_response()"]
        LEXER --> SYNTAX["rich.syntax.Syntax"]
    end
```
Sources: [src/httpx2/httpx2/_main.py:218-356](), [src/httpx2/client/test_client.py:20-34](), [src/httpx2/httpx2/_main.py:93-101]()

## Command Options

The CLI supports a wide range of options to customize the HTTP request [src/httpx2/httpx2/_main.py:36-90]():

| Flag | Description | Implementation Detail |
| :--- | :--- | :--- |
| `-m, --method` | HTTP method (GET, POST, etc.) | Defaults to POST if body data is provided [src/httpx2/httpx2/_main.py:41-43]() |
| `-j, --json` | JSON body content | Passed to `Client.request(json=...)` [src/httpx2/httpx2/_main.py:54]() |
| `-c, --content` | Raw byte content | Passed to `Client.request(content=...)` [src/httpx2/httpx2/_main.py:48]() |
| `-v, --verbose` | Show request and trace info | Triggers `print_request_headers` and `trace` [src/httpx2/httpx2/_main.py:88]() |
| `--auth` | Username and password | Used for `BasicAuth` [src/httpx2/httpx2/_main.py:61-66]() |
| `--follow-redirects` | Follow HTTP redirects | Sets `follow_redirects=True` in `Client` [src/httpx2/httpx2/_main.py:79]() |
| `--download` | Save content to a file | Streams response to disk [src/httpx2/httpx2/_main.py:84-86]() |

Sources: [src/httpx2/httpx2/_main.py:36-90](), [src/httpx2/httpx2/_main.py:218-267]()

## Verbose Output and Tracing

When the `--verbose` or `-v` flag is used, the CLI provides a detailed view of the request/response lifecycle [src/httpx2/httpx2/_main.py:129-150]().

### Connection Tracing
The CLI utilizes the `httpcore2` tracing extension mechanism. It defines a `trace` function that is passed to the `Client` via the `extensions` dictionary [src/httpx2/httpx2/_main.py:193-215]().

**Tracing Data Flow**
```mermaid
sequenceDiagram
    participant CLI as httpx2._main:main
    participant Client as httpx2:Client
    participant Core as httpcore2:ConnectionPool
    
    CLI->>Client: request(extensions={'trace': trace})
    Client->>Core: handle_request()
    Note over Core: Event: connection.connect_tcp.started
    Core->>CLI: trace("connection.connect_tcp.started", info)
    CLI->>CLI: print("* Connecting to host...")
    Note over Core: Event: http11.send_request_headers
    Core->>CLI: trace("http11.send_request_headers", info)
```
Sources: [src/httpx2/httpx2/_main.py:193-215](), [src/httpx2/httpx2/_main.py:291-300]()

## Response Rendering

The CLI provides sophisticated rendering for response bodies using `rich` and `pygments`.

### Syntax Highlighting
The function `get_lexer_for_response` inspects the `Content-Type` header of the `Response` object to determine the appropriate `pygments` lexer [src/httpx2/httpx2/_main.py:93-101]().
*   If the mime type is `application/json`, it uses the `json` lexer and applies `json.dumps(indent=4)` for pretty-printing [src/httpx2/httpx2/_main.py:156-161]().
*   For other text types (HTML, XML), it uses the corresponding lexer [src/httpx2/httpx2/_main.py:163]().
*   For binary data, it displays a summary of the byte length instead of the raw content [src/httpx2/httpx2/_main.py:168]().

### Header Formatting
Request and response headers are formatted into strings using `format_request_headers` and `format_response_headers` before being passed to `rich.syntax.Syntax` for terminal output [src/httpx2/httpx2/_main.py:104-126]().

Sources: [src/httpx2/httpx2/_main.py:93-126](), [src/httpx2/httpx2/_main.py:152-169]()

---

# Page: Logging and Tracing

# Logging and Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [docs/advanced/extensions.md](docs/advanced/extensions.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/logging.md](docs/logging.md)
- [src/httpcore2/docs/connection-pools.md](src/httpcore2/docs/connection-pools.md)
- [src/httpcore2/docs/connections.md](src/httpcore2/docs/connections.md)
- [src/httpcore2/docs/exceptions.md](src/httpcore2/docs/exceptions.md)
- [src/httpcore2/docs/extensions.md](src/httpcore2/docs/extensions.md)
- [src/httpcore2/docs/logging.md](src/httpcore2/docs/logging.md)
- [src/httpcore2/docs/network-backends.md](src/httpcore2/docs/network-backends.md)
- [src/httpcore2/httpcore2/_trace.py](src/httpcore2/httpcore2/_trace.py)

</details>



Logging and tracing in `httpx2` provide visibility into the request-response lifecycle, from high-level HTTP transactions down to low-level network events like TCP connection establishment and TLS handshakes [docs/logging.md:1-3](). The system is built on two pillars: standard Python `logging` for general debugging and a specialized `Trace` extension hook in `httpcore2` for programmatic instrumentation [src/httpcore2/httpcore2/_trace.py:11-12]().

## Python Logging Configuration

`httpx2` and its underlying engine `httpcore2` use separate loggers that can be configured independently to output debug information [docs/logging.md:42-43]().

### Basic Configuration
To enable debug output for both libraries, use `logging.basicConfig` with a level of `DEBUG` [docs/logging.md:11-15]().

```python
import logging
import httpx2

logging.basicConfig(
    format="%(levelname)s [%(asctime)s] %(name)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    level=logging.DEBUG
)

httpx2.get("https://www.example.com")
```

### Logger Hierarchy
The system utilizes two primary loggers:
*   `httpx2`: Logs high-level request information (Method, URL, Status Code) [docs/logging.md:33]().
*   `httpcore2`: Logs detailed connection and protocol-level events [docs/logging.md:23-40]().

**Sources:** [docs/logging.md:7-40](), [src/httpcore2/docs/logging.md:7-18]()

## The Trace Extension Hook

The `httpcore2` layer implements a flexible tracing mechanism via the `Trace` class in `_trace.py` [src/httpcore2/httpcore2/_trace.py:11](). This mechanism allows users to provide a callback function that receives fine-grained event data. This callback is passed via the `extensions` dictionary on the `httpx2.Request` object, under the key `"trace"` [docs/advanced/extensions.md:48]().

### Implementation Logic
The `Trace` class acts as both a synchronous and asynchronous context manager [src/httpcore2/httpcore2/_trace.py:47-105](). It checks for a `trace` extension within the `Request` object's extensions dictionary [src/httpcore2/httpcore2/_trace.py:21]().

**Trace Data Flow**
1.  **Initialization**: `Trace` is initialized with a name (e.g., `connect_tcp`), a logger, and an optional `Request` [src/httpcore2/httpcore2/_trace.py:12-18]().
2.  **Start Event**: Upon entering the context (`__enter__` or `__aenter__`), it triggers a `.started` event [src/httpcore2/httpcore2/_trace.py:50,90]().
3.  **Completion/Failure**: Upon exiting (`__exit__` or `__aexit__`), it triggers either a `.complete` event with a `return_value` or a `.failed` event with an `exception` [src/httpcore2/httpcore2/_trace.py:62,65,102,105]().

### Trace Event Names
Events are prefixed by the module name (e.g., `connection` or `http11`) [src/httpcore2/httpcore2/_trace.py:26,30](). The `event_name` argument to the trace callback will be in the format `{event_type}.{event_name}.{state}` (e.g., `connection.connect_tcp.started`) [docs/advanced/extensions.md:67-69](). The `info` argument is a dictionary containing details about the event, such as `host`, `port`, `timeout`, `return_value`, or `exception` [docs/advanced/extensions.md:67-69]().

| Component | Event Name Pattern | Description |
| :--- | :--- | :--- |
| **Connection** | `connection.connect_tcp.*` | TCP connection lifecycle, including host, port, and timeout information [docs/advanced/extensions.md:49-50](). |
| **Connection** | `connection.connect_unix_socket.*` | Unix domain socket connection lifecycle [docs/advanced/extensions.md:78](). |
| **Connection** | `connection.start_tls.*` | TLS handshake lifecycle, including SSL context and server hostname [docs/advanced/extensions.md:51-52](). |
| **HTTP/1.1** | `http11.send_request_headers.*` | Sending request headers [docs/advanced/extensions.md:53-54](). |
| **HTTP/1.1** | `http11.send_request_body.*` | Sending request body [docs/advanced/extensions.md:55-56](). |
| **HTTP/1.1** | `http11.receive_response_headers.*` | Receiving response headers, including status code and headers [docs/advanced/extensions.md:57-58](). |
| **HTTP/1.1** | `http11.receive_response_body.*` | Receiving response body [docs/advanced/extensions.md:59-60](). |
| **HTTP/1.1** | `http11.response_closed.*` | Closing the response stream [docs/advanced/extensions.md:61-62](). |
| **HTTP/2** | `http2.send_connection_init.*` | Initializing HTTP/2 connection [docs/advanced/extensions.md:91](). |
| **HTTP/2** | `http2.send_request_headers.*` | Sending HTTP/2 request headers [docs/advanced/extensions.md:92](). |
| **HTTP/2** | `http2.send_request_body.*` | Sending HTTP/2 request body [docs/advanced/extensions.md:93](). |
| **HTTP/2** | `http2.receive_response_headers.*` | Receiving HTTP/2 response headers [docs/advanced/extensions.md:94](). |
| **HTTP/2** | `http2.receive_response_body.*` | Receiving HTTP/2 response body [docs/advanced/extensions.md:95](). |
| **HTTP/2** | `http2.response_closed.*` | Closing HTTP/2 response stream [docs/advanced/extensions.md:96](). |

**Sources:** [src/httpcore2/httpcore2/_trace.py:11-105](), [docs/logging.md:23-40](), [docs/advanced/extensions.md:48-62](), [docs/advanced/extensions.md:73-96]()

## Tracing Architecture

The following diagram illustrates how the `Trace` class bridges the gap between high-level request processing and the internal logging/callback system.

**Trace Context Lifecycle**
```mermaid
sequenceDiagram
    participant C as "Caller (Connection/HTTP Protocol)"
    participant T as "Trace Class (_trace.py)"
    participant E as "Trace Extension (Callback)"
    participant L as "Python Logger"

    C->>T: "Trace(name, logger, request)"
    Note over T: "Extracts 'trace' from request.extensions"
    C->>T: "__enter__() / __aenter__()"
    T->>E: "callback('prefix.name.started', kwargs)"
    T->>L: "debug('prefix.name.started ...')"
    
    Note over C: "Execute Network Operation"
    
    C->>T: "__exit__() / __aexit__(exc_info)"
    alt Success
        T->>E: "callback('prefix.name.complete', {'return_value': val})"
        T->>L: "debug('prefix.name.complete return_value=...')"
    else Failure
        T->>E: "callback('prefix.name.failed', {'exception': err})"
        T->>L: "debug('prefix.name.failed exception=...')"
    end
```
**Sources:** [src/httpcore2/httpcore2/_trace.py:11-105]()

## Entity Mapping: Tracing Infrastructure

This diagram maps the natural language concepts of tracing to the specific code entities in the `httpcore2` package.

**Tracing Entity Relationship**
```mermaid
classDiagram
    class Request {
        +dict extensions
    }
    class Trace {
        +str name
        +Logger logger
        +Callable trace_extension
        +trace(name, info)
        +atrace(name, info)
    }
    class Logger {
        +debug(msg)
        +isEnabledFor(level)
    }

    Request "1" --o "1" Trace : provides extension hook via [src/httpcore2/httpcore2/_trace.py:21]()
    Trace "1" --> "1" Logger : writes to [src/httpcore2/httpcore2/_trace.py:45]()
    Trace ..> Request : initialized with [src/httpcore2/httpcore2/_trace.py:16]()
```
**Sources:** [src/httpcore2/httpcore2/_trace.py:11-26](), [src/httpcore2/httpcore2/_models.py:8]()

## Advanced Configuration: Dictionary Style

For production environments, using `logging.config.dictConfig` is recommended to granularly control the `httpx2` and `httpcore2` loggers [docs/logging.md:44-48]().

```python
LOGGING_CONFIG = {
    "version": 1,
    "handlers": {
        "default": {
            "class": "logging.StreamHandler",
            "formatter": "http",
            "stream": "ext://sys.stderr"
        }
    },
    "formatters": {
        "http": {
            "format": "%(levelname)s [%(asctime)s] %(name)s - %(message)s",
            "datefmt": "%Y-%m-%d %H:%M:%S",
        }
    },
    'loggers': {
        'httpx2': {
            'handlers': ['default'],
            'level': 'DEBUG',
        },
        'httpcore2': {
            'handlers': ['default'],
            'level': 'DEBUG',
        },
    }
}
```
**Sources:** [docs/logging.md:50-75]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/coverage](scripts/coverage)
- [scripts/install](scripts/install)
- [scripts/test](scripts/test)
- [src/httpcore2/httpcore2/_utils.py](src/httpcore2/httpcore2/_utils.py)
- [tests/httpcore2/test_models.py](tests/httpcore2/test_models.py)
- [tests/httpx2/client/test_async_client.py](tests/httpx2/client/test_async_client.py)
- [tests/httpx2/conftest.py](tests/httpx2/conftest.py)

</details>



The `httpx2` project maintains a rigorous testing infrastructure designed to ensure reliability across multiple Python versions and asynchronous backends. The test suite is divided between the high-level `httpx2` client logic and the low-level `httpcore2` networking engine. A core project requirement is **100% code coverage**, enforced by automated scripts and CI pipelines.

### Testing Principles and Requirements

The project follows a "no-compromise" approach to quality. Every pull request must pass a battery of checks including linting, type checking, and exhaustive unit testing.

*   **100% Coverage**: The test suite must cover every line of code. Failure to reach 100% coverage results in a CI failure [scripts/coverage:5-5]().
*   **Async-First Testing**: Tests are written to validate behavior across `asyncio` and `trio`, as well as synchronous execution.
*   **Environment Isolation**: Tests utilize fixtures to ensure that local environment variables (like `HTTP_PROXY`) do not interfere with test results [tests/httpx2/conftest.py:35-50]().

### Test Suite Organization

The repository uses a `uv` workspace layout, separating tests for the two primary packages.

| Component | Test Location | Key Focus |
| :--- | :--- | :--- |
| **httpx2** | `tests/httpx2/` | Client API, Auth, Redirects, Cookies, Models, and CLI. |
| **httpcore2** | `tests/httpcore2/` | Connection pooling, HTTP/1.1 & HTTP/2 protocols, Proxies, and Backends. |

### Automation Scripts

The project provides a set of shell scripts to standardize the development workflow. These scripts are used both locally by developers and in GitHub Actions.

*   `scripts/install`: Sets up the development environment using `uv sync` [scripts/install:5-5]().
*   `scripts/test`: Executes the full test suite using `pytest` and runs coverage reporting [scripts/test:9-12]().
*   `scripts/coverage`: Reports on test coverage, failing if it's below 100% [scripts/coverage:5-5]().

### Bridging Code Entities to Testing Infrastructure

The following diagram illustrates how the testing scripts interact with the codebase and the tools they orchestrate.

**Testing Workflow and Tool Integration**
```mermaid
graph TD
    subgraph "Scripts Space"
        S_TEST["scripts/test"]
        S_COV["scripts/coverage"]
    end

    subgraph "Tool Space"
        PYTEST["pytest"]
        COVERAGE["coverage.py"]
    end

    subgraph "Code Entity Space"
        SRC_HTTPX["src/httpx2"]
        SRC_CORE["src/httpcore2"]
        TEST_HTTPX["tests/httpx2"]
        TEST_CORE["tests/httpcore2"]
    end

    S_TEST --> PYTEST
    S_TEST --> S_COV
    
    PYTEST --> TEST_HTTPX
    PYTEST --> TEST_CORE
    S_COV --> COVERAGE
    COVERAGE --> SRC_HTTPX
    COVERAGE --> SRC_CORE
```
Sources: [scripts/test:1-13](), [scripts/coverage:1-5]()

### Key Testing Patterns

The test suite relies on several advanced patterns to simulate real-world networking without external dependencies:

1.  **Mock Servers**: The `TestServer` class (extending `uvicorn.Server`) allows tests to run a real ASGI application on a local port [tests/httpx2/conftest.py:216-221](). The `app` ASGI callable in `conftest.py` provides various test endpoints like `/slow_response`, `/stream_response`, and `/echo_headers` [tests/httpx2/conftest.py:58-75]().
2.  **SSL Fixtures**: Integration with `trustme` provides dynamic certificate authority (CA) and leaf certificate generation for testing HTTPS and mTLS [tests/httpx2/conftest.py:195-201]().
3.  **Environment Mocking**: The `clean_environ` fixture prevents local machine settings from leaking into tests, specifically targeting proxy and SSL environment variables [tests/httpx2/conftest.py:35-47]().

**Entity Association: Test Fixtures and Infrastructure**
```mermaid
graph LR
    subgraph "Code Entities"
        TS["TestServer (uvicorn.Server)"]
        APP["app (ASGI Callable)"]
        CA["cert_authority (trustme.CA)"]
        LC["localhost_cert (trustme.LeafCert)"]
        ENV["clean_environ (pytest fixture)"]
    end

    subgraph "Testing Scenarios"
        HTTP_REQ["HTTP Requests"]
        HTTPS_REQ["HTTPS/TLS Requests"]
        ENV_VAR_TESTS["Environment Variable Tests"]
    end

    TS --> APP
    TS --> HTTP_REQ
    CA --> LC
    LC --> HTTPS_REQ
    ENV --> ENV_VAR_TESTS
    APP -- "Handles paths like" --> "`/slow_response`"
    APP -- "Handles paths like" --> "`/echo_headers`"
```
Sources: [tests/httpx2/conftest.py:58-75](), [tests/httpx2/conftest.py:195-201](), [tests/httpx2/conftest.py:216-221](), [tests/httpx2/conftest.py:35-47]()

### Child Pages

For detailed information on specific parts of the testing infrastructure, see:

*   [httpx2 Test Suite](#9.1): Documents the `httpx2` test organization (client/, models/, websockets/, fixtures/), the `TestServer` ASGI mock, `trustme` SSL fixtures, `conftest` patterns, and key test categories (auth, redirects, proxies, multipart, cookies, timeouts).
*   [httpcore2 Test Suite and Benchmarks](#9.2): Covers the `httpcore2` test structure (_async/_sync mirroring), the `MockBackend` for network simulation, cancellation and integration tests, and the benchmark harness (benchmark/server.py + client.py + scripts/benchmark + CodSpeed integration).

Sources: [scripts/test:9-9](), [tests/httpx2/conftest.py:1-221](), [tests/httpcore2/test_models.py:1-179](), [tests/httpx2/client/test_async_client.py:1-202]()

---

# Page: httpx2 Test Suite

# httpx2 Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/httpcore2/httpcore2/_utils.py](src/httpcore2/httpcore2/_utils.py)
- [tests/httpcore2/test_models.py](tests/httpcore2/test_models.py)
- [tests/httpx2/client/test_async_client.py](tests/httpx2/client/test_async_client.py)
- [tests/httpx2/client/test_auth.py](tests/httpx2/client/test_auth.py)
- [tests/httpx2/client/test_proxies.py](tests/httpx2/client/test_proxies.py)
- [tests/httpx2/client/test_redirects.py](tests/httpx2/client/test_redirects.py)
- [tests/httpx2/conftest.py](tests/httpx2/conftest.py)
- [tests/httpx2/models/test_cookies.py](tests/httpx2/models/test_cookies.py)
- [tests/httpx2/test_api.py](tests/httpx2/test_api.py)
- [tests/httpx2/test_content.py](tests/httpx2/test_content.py)
- [tests/httpx2/test_timeouts.py](tests/httpx2/test_timeouts.py)

</details>



The `httpx2` test suite is designed to ensure 100% code coverage and verify the library's behavior across a wide range of HTTP scenarios, including complex authentication flows, redirect chains, and multipart encoding. The suite utilizes a combination of live integration tests via a local ASGI server and isolated unit tests using specialized mock transports.

## Test Organization and Structure

The test suite is located in the `tests/httpx2/` directory and is organized by the functional components of the library.

| Directory / File | Description |
|:---|:---|
| `models/` | Tests for core data structures: `Request`, `Response`, `Headers`, `URL`, and `Cookies`. |
| `client/` | High-level tests for `Client` and `AsyncClient`, including request lifecycle and configuration. |
| `conftest.py` | Global fixtures, the `TestServer` implementation, and SSL certificate generation. |
| `test_auth.py` | Unit tests for `BasicAuth`, `DigestAuth`, and custom auth flow protocols. |
| `test_multipart.py` | Tests for RFC 7578 multipart/form-data encoding and file uploads. |
| `test_main.py` | Integration tests for the `httpx2` Command Line Interface (CLI). |

**Sources:**
- [tests/httpx2/conftest.py:1-20]()
- [tests/httpx2/models/test_cookies.py:10-23]()
- [tests/httpx2/client/test_auth.py:1-13]()

## Integration Testing Infrastructure

`httpx2` uses a robust infrastructure to run integration tests against real network sockets without requiring external internet access.

### The TestServer (ASGI Mock)
The `TestServer` class, defined in `tests/httpx2/conftest.py`, is a subclass of `uvicorn.Server`. It runs a specialized ASGI `app` in a background thread to handle requests during tests [tests/httpx2/conftest.py:216-230]().

The `app` function routes requests to specific handlers based on the URL path [tests/httpx2/conftest.py:58-76]():
- `/echo_body`: Returns the exact bytes received in the request body [tests/httpx2/conftest.py:139-156]().
- `/status/{code}`: Returns an empty response with the requested HTTP status code [tests/httpx2/conftest.py:127-137]().
- `/slow_response`: Delays the response to test read timeouts [tests/httpx2/conftest.py:102-111]().
- `/redirect_301`: Returns a permanent redirect to the root path [tests/httpx2/conftest.py:189-192]().
- `/echo_headers`: Returns request headers as JSON [tests/httpx2/conftest.py:177-187]().
- `/stream_response`: Sends a response in chunks with a delay to test streaming [tests/httpx2/conftest.py:114-125]().

### SSL Fixtures with trustme
For testing HTTPS and mTLS, the suite uses the `trustme` library to generate a local Certificate Authority (CA) and leaf certificates [tests/httpx2/conftest.py:194-214]().
- `cert_authority`: A session-scoped CA [tests/httpx2/conftest.py:195-196]().
- `localhost_cert`: A certificate valid for `localhost` [tests/httpx2/conftest.py:200-201]().
- `cert_pem_file`: Provides the path to the generated certificate PEM file [tests/httpx2/conftest.py:205-208]().
- `cert_private_key_file`: Provides the path to the generated private key file [tests/httpx2/conftest.py:211-214]().

### Test Architecture Diagram
The following diagram illustrates how a test case interacts with the `Client` and the background `TestServer`.

```mermaid
graph TD
    subgraph "Test Process"
        TC["test_get(server)"] -- "client.get(server.url)" --> CL["httpx2.Client / AsyncClient"]
        CL -- "HTTP Request" --> TS["TestServer (Thread)"]
    end

    subgraph "TestServer (Uvicorn)"
        TS -- "ASGI Scope" --> APP["app(scope, receive, send)"]
        APP -- "Routes based on path" --> Handler["hello_world() / echo_headers() / etc."]
        Handler -- "ASGI Send" --> TS
    end

    TS -- "HTTP Response" --> CL
    CL -- "Response Object" --> TC
    TC -- "assert response.status_code == 200" --> FIN["Test Success"]
```
**Sources:**
- [tests/httpx2/conftest.py:58-76]()
- [tests/httpx2/conftest.py:216-230]()
- [tests/httpx2/client/test_async_client.py:16-27]()

## Key Test Categories

### Authentication Flows
Authentication tests verify both single-step (Basic) and multi-step (Digest) handshakes.
- **BasicAuth**: Verified to include the `Authorization` header on the very first request [tests/httpx2/client/test_auth.py:148-159]().
- **DigestAuth**: Verified to follow the challenge-response pattern. It first sends a request without credentials, receives a `401 Unauthorized` with a `WWW-Authenticate` header, and then retries with the calculated digest [tests/httpx2/client/test_auth.py:211-222]().
- **Nonce Counting**: The suite verifies that `DigestAuth` correctly increments the `nc` (nonce count) on subsequent requests to prevent replay attacks [tests/httpx2/client/test_auth.py:224-235]().
- **Custom Auth**: The `RepeatAuth` and `ResponseBodyAuth` classes demonstrate and test custom authentication flows using the generator-based `auth_flow` protocol [tests/httpx2/client/test_auth.py:90-125]().

**Sources:**
- [tests/httpx2/client/test_auth.py:148-159]()
- [tests/httpx2/client/test_auth.py:211-222]()
- [tests/httpx2/client/test_auth.py:224-235]()
- [tests/httpx2/client/test_auth.py:90-125]()

### Redirect Handling
The `test_redirects.py` suite uses a `MockTransport` with a `redirects` handler to simulate various complex redirection scenarios [tests/httpx2/client/test_redirects.py:8-119]().
- **Redirect Loops**: Verifies that the client raises a `TooManyRedirects` exception when a loop is detected [tests/httpx2/client/test_redirects.py:200-205]().
- **Cross-Domain Security**: Ensures that sensitive headers (like `Authorization`) are stripped when redirecting from one host to another [tests/httpx2/client/test_redirects.py:214-220]().
- **Method Changes**: Verifies that a `303 See Other` causes a `POST` request to transition to a `GET` request for the follow-up [tests/httpx2/client/test_redirects.py:138-143]().
- **`next_request`**: Tests the `response.next_request` property for manual redirect handling [tests/httpx2/client/test_redirects.py:146-158]().

**Sources:**
- [tests/httpx2/client/test_redirects.py:8-119]()
- [tests/httpx2/client/test_redirects.py:200-205]()
- [tests/httpx2/client/test_redirects.py:214-220]()
- [tests/httpx2/client/test_redirects.py:138-143]()
- [tests/httpx2/client/test_redirects.py:146-158]()

### Proxies
Proxy tests cover various proxy configurations and their interaction with `httpx2` clients.
- **SOCKS Proxies**: Verifies that `socks5://` and `socks5h://` schemes correctly instantiate `httpcore2.SOCKSProxy` and `httpcore2.AsyncSOCKSProxy` transports [tests/httpx2/client/test_proxies.py:20-33]().
- **Mounts and Proxy Selection**: Tests the logic for selecting the correct proxy based on URL patterns defined in `mounts` [tests/httpx2/client/test_proxies.py:38-90]().
- **Environment Variables**: Validates that `HTTP_PROXY`, `HTTPS_PROXY`, `ALL_PROXY`, and `NO_PROXY` environment variables are correctly parsed and applied [tests/httpx2/client/test_proxies.py:132-182]().

**Sources:**
- [tests/httpx2/client/test_proxies.py:20-33]()
- [tests/httpx2/client/test_proxies.py:38-90]()
- [tests/httpx2/client/test_proxies.py:132-182]()

### Multipart and File Uploads
Multipart tests verify the encoding logic for `multipart/form-data`.
- **Boundary Handling**: Tests verify that boundaries are correctly generated or respected if explicitly provided in the `Content-Type` header [tests/httpx2/test_content.py:300-324]().
- **File Tuples**: Verifies that the `(filename, fileobj, content_type)` tuple format correctly populates the `Content-Disposition` and `Content-Type` parts of the payload [tests/httpx2/test_content.py:327-351]().
- **Async Iterators**: Ensures that asynchronous iterators for content are correctly handled and chunked [tests/httpx2/test_content.py:135-168]().

**Sources:**
- [tests/httpx2/test_content.py:300-324]()
- [tests/httpx2/test_content.py:327-351]()
- [tests/httpx2/test_content.py:135-168]()

### Cookies
Cookie tests ensure proper management of `Set-Cookie` headers and `http.cookiejar.CookieJar` integration.
- **CookieJar Integration**: Verifies that `httpx2.Cookies` can wrap a standard `http.cookiejar.CookieJar` and correctly extract cookies from responses [tests/httpx2/models/test_cookies.py:66-75]().
- **Multiple `Set-Cookie` Headers**: Tests the handling of multiple `Set-Cookie` headers in a single response [tests/httpx2/models/test_cookies.py:90-112]().
- **Domain and Path Conflicts**: Tests how `httpx2.Cookies` handles cookies with conflicting names but different domains or paths, raising `CookieConflict` when ambiguous [tests/httpx2/models/test_cookies.py:35-55]().

**Sources:**
- [tests/httpx2/models/test_cookies.py:66-75]()
- [tests/httpx2/models/test_cookies.py:90-112]()
- [tests/httpx2/models/test_cookies.py:35-55]()

### Timeouts
Timeout tests validate the client's behavior under various timeout conditions.
- **Read Timeout**: Verifies that `httpx2.ReadTimeout` is raised when the server takes too long to send data [tests/httpx2/test_timeouts.py:13-20]().
- **Write Timeout**: Ensures `httpx2.WriteTimeout` is raised if sending the request body takes too long [tests/httpx2/test_timeouts.py:23-30]().
- **Connect Timeout**: Tests that `httpx2.ConnectTimeout` occurs if a connection cannot be established within the specified time [tests/httpx2/test_timeouts.py:33-41]().
- **Pool Timeout**: Validates `httpx2.PoolTimeout` when a connection cannot be acquired from the connection pool within the timeout period [tests/httpx2/test_timeouts.py:44-52]().

**Sources:**
- [tests/httpx2/test_timeouts.py:13-20]()
- [tests/httpx2/test_timeouts.py:23-30]()
- [tests/httpx2/test_timeouts.py:33-41]()
- [tests/httpx2/test_timeouts.py:44-52]()

## Model and Utility Testing

### URL and Header Normalization
- **WHATWG Validation**: `tests/httpx2/models/test_whatwg.py` runs the library's `urlparse` against the official WHATWG URL test suite to ensure spec compliance.
- **Case-Insensitive Headers**: Tests for the `Headers` model verify that keys are stored in a way that preserves case for representation but allows case-insensitive lookups.
- **URL Parsing**: `httpcore2.URL` tests cover various URL formats, including those with ports, and ensure proper handling of invalid arguments and unicode characters [tests/httpcore2/test_models.py:10-49]().

### Environment Configuration
The `clean_environ` fixture in `tests/httpx2/conftest.py` ensures that environment variables like `HTTP_PROXY`, `HTTPS_PROXY`, `ALL_PROXY`, `NO_PROXY`, `SSL_CERT_FILE`, `SSL_CERT_DIR`, and `SSLKEYLOGFILE` are cleaned before and restored after each test to prevent interference [tests/httpx2/conftest.py:35-50]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        R["HTTP Request"]
        H["HTTP Headers"]
        U["Target URL"]
        C["Cookies"]
        P["Proxies"]
        T["Timeouts"]
    end

    subgraph "Code Entity Space"
        R --> C_REQ["httpx2.Request"]
        H --> C_HDR["httpx2.Headers"]
        U --> C_URL["httpx2.URL"]
        C --> C_COOKIES["httpx2.Cookies"]
        P --> C_PROXY["httpx2.HTTPTransport / AsyncHTTPTransport"]
        T --> C_TIMEOUT["httpx2.Timeout"]
        
        C_REQ -- "has a" --> C_HDR
        C_REQ -- "targets" --> C_URL
        C_REQ -- "manages" --> C_COOKIES
        C_REQ -- "uses" --> C_PROXY
        C_REQ -- "applies" --> C_TIMEOUT

        subgraph "Internal Logic"
            C_HDR -- "uses" --> C_ENC["_utils.obfuscate_sensitive_headers"]
            C_URL -- "validated by" --> C_WHT["_urlparse.urlparse"]
            C_COOKIES -- "integrates" --> CJ["http.cookiejar.CookieJar"]
            C_PROXY -- "wraps" --> HC_PROXY["httpcore2.HTTPProxy / SOCKSProxy"]
            C_TIMEOUT -- "configures" --> HC_TIMEOUT["httpcore2.Timeout"]
        end
    end
```
**Sources:**
- [tests/httpx2/models/test_cookies.py:10-23]()
- [tests/httpx2/models/test_cookies.py:66-75]()
- [tests/httpcore2/test_models.py:10-49]()
- [tests/httpx2/conftest.py:35-50]()
- [tests/httpx2/client/test_proxies.py:20-33]()
- [tests/httpx2/test_timeouts.py:13-52]()

## CLI Testing
The `httpx2` CLI is tested using the `click.testing.CliRunner`. These tests verify that the command-line flags (e.g., `--follow-redirects`, `--auth`, `--json`) correctly translate to `Client` configurations and that the output is formatted correctly.

**Sources:**
- [tests/httpx2/test_api.py:102-113]()

---

# Page: httpcore2 Test Suite and Benchmarks

# httpcore2 Test Suite and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/README.md](benchmark/README.md)
- [benchmark/client.py](benchmark/client.py)
- [benchmark/run.py](benchmark/run.py)
- [benchmark/server.py](benchmark/server.py)
- [scripts/benchmark](scripts/benchmark)
- [src/httpx2/httpx2/_decoders.py](src/httpx2/httpx2/_decoders.py)
- [tests/httpcore2/_async/test_connection.py](tests/httpcore2/_async/test_connection.py)
- [tests/httpcore2/_async/test_http11.py](tests/httpcore2/_async/test_http11.py)
- [tests/httpcore2/_async/test_integration.py](tests/httpcore2/_async/test_integration.py)
- [tests/httpcore2/_sync/test_connection.py](tests/httpcore2/_sync/test_connection.py)
- [tests/httpcore2/_sync/test_http11.py](tests/httpcore2/_sync/test_http11.py)
- [tests/httpcore2/_sync/test_integration.py](tests/httpcore2/_sync/test_integration.py)
- [tests/httpcore2/test_cancellations.py](tests/httpcore2/test_cancellations.py)
- [tests/httpx2/test_decoders.py](tests/httpx2/test_decoders.py)
- [tests/test_benchmark.py](tests/test_benchmark.py)

</details>



The `httpcore2` testing infrastructure is designed to ensure 100% code coverage and performance stability across both synchronous and asynchronous implementations. It utilizes a strict mirroring strategy for tests, specialized mock backends for network simulation, and a dedicated benchmark harness integrated with CI.

## Test Suite Structure and Mirroring

The test suite is divided into `_async` and `_sync` directories. Because `httpcore2` uses `unasync` to generate synchronous code from asynchronous source, the tests are similarly mirrored to ensure behavior parity between the two execution modes.

### Key Test Components

*   **Async Tests**: Located in `tests/httpcore2/_async/`. These use `pytest.mark.anyio` to run across supported async backends (asyncio/trio) [tests/httpcore2/_async/test_connection.py:22]().
*   **Sync Tests**: Located in `tests/httpcore2/_sync/`. These are generated or manually maintained to test the synchronous `ConnectionPool` and connection classes [tests/httpcore2/_sync/test_connection.py:23]().
*   **Concurrency Helpers**: The suite uses a `concurrency` module to provide consistent synchronization primitives across different test environments.

### Network Simulation with MockBackend

To test networking logic without actual OS sockets, `httpcore2` employs `MockBackend` and `AsyncMockBackend`. These classes simulate network behavior by taking a list of bytes (frames or raw HTTP) and serving them through a simulated `NetworkStream`.

| Class | Purpose | Source |
| :--- | :--- | :--- |
| `AsyncMockBackend` | Simulates TCP/TLS connections for async tests. | [tests/httpcore2/_async/test_connection.py:11]() |
| `MockBackend` | Simulates TCP/TLS connections for sync tests. | [tests/httpcore2/_sync/test_connection.py:11]() |
| `AsyncMockStream` | Simulates an individual async network socket. | [tests/httpcore2/_async/test_connection.py:12]() |
| `MockStream` | Simulates an individual sync network socket. | [tests/httpcore2/_sync/test_connection.py:12]() |

### Code Entity Mapping: Test Infrastructure
The following diagram maps high-level testing concepts to specific classes used in the `httpcore2` test suite.

**Testing Entity Map**
```mermaid
graph TD
    subgraph "Mock Network Space"
        MB["AsyncMockBackend / MockBackend"]
        MS["AsyncMockStream / MockStream"]
    end

    subgraph "Core Entities Under Test"
        CP["AsyncConnectionPool / ConnectionPool"]
        C11["AsyncHTTP11Connection / HTTP11Connection"]
        C2["AsyncHTTP2Connection / HTTP2Connection"]
    end

    MB -- "provides" --> MS
    CP -- "uses" --> MB
    C11 -- "wraps" --> MS
    C2 -- "wraps" --> MS

    style MB stroke-dasharray: 5 5
    style MS stroke-dasharray: 5 5
```
Sources: [tests/httpcore2/_async/test_connection.py:11-13](), [tests/httpcore2/_sync/test_connection.py:11-13](), [tests/httpcore2/_async/test_http11.py:18](), [tests/httpcore2/_sync/test_http11.py:18]()

## Specialized Testing Scenarios

### Cancellation and Timeout Tests
`httpcore2` includes rigorous tests for task cancellation and timeouts. These tests use custom "Slow" streams to trigger timeouts at specific points in the request/response lifecycle:
*   **SlowWriteStream**: A custom `AsyncNetworkStream` that delays writes indefinitely to simulate a slow request [tests/httpcore2/test_cancellations.py:12-20]().
*   **HandshakeThenSlowWriteStream**: Similar to `SlowWriteStream` but allows the initial HTTP/2 handshake to complete before delaying writes [tests/httpcore2/test_cancellations.py:25-43]().
*   **SlowReadStream**: A custom `AsyncNetworkStream` that delays reads indefinitely after exhausting an initial buffer, simulating a slow response [tests/httpcore2/test_cancellations.py:46-64]().
*   **SlowWriteBackend**: An `AsyncNetworkBackend` that returns `SlowWriteStream` instances [tests/httpcore2/test_cancellations.py:66-76]().
*   **SlowReadBackend**: An `AsyncNetworkBackend` that returns `SlowReadStream` instances [tests/httpcore2/test_cancellations.py:79-91]().

These tests verify that `HTTP/1.1` connections are closed on timeout [tests/httpcore2/test_cancellations.py:157-167](), while `HTTP/2` connections remain idle and reusable due to multiplexing [tests/httpcore2/test_cancellations.py:207-209]().

### Proxy and Protocol Tests
The suite covers complex proxying scenarios, including:
*   **Forwarding**: Standard HTTP proxying.
*   **Tunneling**: HTTPS `CONNECT` tunnels, including HTTP/2 over tunnels.
*   **Protocol Errors**: Verification of `RemoteProtocolError` when receiving malformed data [tests/httpcore2/_sync/test_connection.py:169-171]().

## Benchmarks

The benchmark suite evaluates the performance of hot paths (parsing, encoding) and end-to-end request cycles.

### Benchmark Harness
The harness is located in the `benchmark/` directory and consists of:
1.  **`benchmark/server.py`**: A minimal HTTP/1.1 keep-alive origin server implemented using `asyncio.Protocol`. It responds to `GET /<n>` with an `n`-byte body and `POST /echo` by echoing the request body. It's designed to be lightweight so the client under test is the bottleneck [benchmark/server.py:1-10](). It can optionally use `zuvloop` for event loop management [benchmark/server.py:100-107]().
2.  **`benchmark/client.py`**: A single benchmark worker that drives one client library (e.g., `httpx2`, `httpcore2`, `aiohttp`, `punkreq`) at a specified concurrency and body size. It emits a JSON line with requests per second (rps), p50/p99 latency, and per-request CPU time [benchmark/client.py:1-12](). It supports `stream` mode (default, simulating a proxy hot path with raw chunk iteration) and `read` mode (reading the whole body) [benchmark/client.py:10-11]().
3.  **`scripts/benchmark`**: A shell script that orchestrates the benchmark runs. It starts `benchmark/server.py`, runs `benchmark/client.py` across a matrix of scenarios, interpreters, and libraries, and then prints a comparison table [scripts/benchmark:1-10](). It uses `uv run` to execute the Python orchestrator [scripts/benchmark:10]().
4.  **`benchmark/run.py`**: The Python orchestrator script invoked by `scripts/benchmark`. It manages the server, client matrix execution, and result aggregation. It supports comparing different Python interpreters and libraries, and can generate profiles using `pyinstrument` [benchmark/run.py:1-17]().

### Micro-benchmarks
These are defined in `tests/test_benchmark.py` and focus on isolated `httpx2` hot paths:
*   `test_bench_url_parse`: Measures `httpx2.URL` parsing performance [tests/test_benchmark.py:52-53]().
*   `test_bench_url_join`: Benchmarks `URL.join` operations [tests/test_benchmark.py:56-58]().
*   `test_bench_headers_construct`: Measures `httpx2.Headers` construction [tests/test_benchmark.py:61-63]().
*   `test_bench_headers_raw`: Benchmarks accessing raw headers [tests/test_benchmark.py:66-68]().
*   `test_bench_headers_lookup`: Measures header lookup performance [tests/test_benchmark.py:71-73]().
*   `test_bench_queryparams_parse`: Benchmarks `httpx2.QueryParams` parsing [tests/test_benchmark.py:76-78]().
*   `test_bench_queryparams_merge`: Measures `QueryParams.merge` operations [tests/test_benchmark.py:81-83]().
*   `test_bench_gzip_decode`: Benchmarks `GZipDecoder` performance [tests/test_benchmark.py:86-90]().
*   `test_bench_line_decoder`: Measures `LineDecoder` splitting performance [tests/test_benchmark.py:93-99]().
*   `test_bench_sse_many_chunks_without_line_separator`: Benchmarks `EventSource` processing for Server-Sent Events [tests/test_benchmark.py:102-116]().
*   `test_bench_extract_cookies`: Measures cookie extraction performance [tests/test_benchmark.py:119-126]().
*   `test_bench_digest_auth_flow`: Benchmarks the Digest authentication flow [tests/test_benchmark.py:129-145]().
*   `test_bench_request_json_post`: Measures `httpx2.Request` creation with JSON bodies [tests/test_benchmark.py:148-150]().
*   `test_bench_request_multipart`: Benchmarks multipart request building [tests/test_benchmark.py:153-163]().
*   `test_bench_response_read_json`: Measures `Response.json()` parsing [tests/test_benchmark.py:166-174]().
*   `test_bench_client_post_json`: An end-to-end macro-benchmark using `MockTransport` for a JSON POST request [tests/test_benchmark.py:184-186]().

### CodSpeed Integration
The project uses CodSpeed for continuous performance monitoring. Benchmarks are instrumented via `pytest-codspeed` [tests/test_benchmark.py:13-14]() and executed in GitHub Actions.

### Performance Comparison Logic
The `benchmark/client.py` script dynamically builds request functions for different libraries:
*   `build_httpx2`: Configures `httpx2.AsyncClient` for streaming or reading responses [benchmark/client.py:65-99]().
*   `build_httpcore2`: Configures `httpcore2.AsyncConnectionPool` for streaming or reading responses [benchmark/client.py:102-126]().
*   `build_aiohttp`: Configures `aiohttp.ClientSession` for streaming or reading responses [benchmark/client.py:129-151]().
*   `build_punkreq`: Configures `punkreq.asyncio.Client` for streaming or reading responses [benchmark/client.py:154-188]().

The `benchmark/run.py` orchestrator then executes these client builders across a defined matrix of scenarios, interleaving runs to minimize machine noise [benchmark/run.py:10-12](). It reports key metrics like requests per second (rps), p50/p99 latency, and CPU usage per request [benchmark/run.py:173-175]().

**Benchmark Data Flow**
```mermaid
graph TD
    subgraph "Benchmark Orchestration"
        SCRIPTS_BENCHMARK["scripts/benchmark"]
        BENCHMARK_RUN_PY["benchmark/run.py"]
    end

    subgraph "Server Component"
        BENCHMARK_SERVER_PY["benchmark/server.py"]
    end

    subgraph "Client Components"
        BENCHMARK_CLIENT_PY["benchmark/client.py"]
        TESTS_BENCHMARK_PY["tests/test_benchmark.py"]
    end

    subgraph "Libraries Under Test"
        HTTPX2_CLIENT["httpx2.AsyncClient"]
        HTTPCORE2_POOL["httpcore2.AsyncConnectionPool"]
        AIOHTTP_CLIENT["aiohttp.ClientSession"]
        PUNKREQ_CLIENT["punkreq.asyncio.Client"]
    end

    subgraph "Metrics & Reporting"
        COD_SPEED["CodSpeed Integration"]
        TABLE_REPORT["Comparison Table (stdout)"]
    end

    SCRIPTS_BENCHMARK -- "executes" --> BENCHMARK_RUN_PY
    BENCHMARK_RUN_PY -- "starts" --> BENCHMARK_SERVER_PY
    BENCHMARK_RUN_PY -- "launches workers" --> BENCHMARK_CLIENT_PY

    BENCHMARK_CLIENT_PY -- "uses" --> HTTPX2_CLIENT
    BENCHMARK_CLIENT_PY -- "uses" --> HTTPCORE2_POOL
    BENCHMARK_CLIENT_PY -- "uses" --> AIOHTTP_CLIENT
    BENCHMARK_CLIENT_PY -- "uses" --> PUNKREQ_CLIENT

    TESTS_BENCHMARK_PY -- "micro-benchmarks" --> HTTPX2_CLIENT
    TESTS_BENCHMARK_PY -- "micro-benchmarks" --> HTTPCORE2_POOL

    BENCHMARK_CLIENT_PY -- "reports JSON" --> BENCHMARK_RUN_PY
    TESTS_BENCHMARK_PY -- "reports to" --> COD_SPEED
    BENCHMARK_RUN_PY -- "generates" --> TABLE_REPORT

    style SCRIPTS_BENCHMARK fill:#fff,stroke:#333,stroke-width:2px
    style BENCHMARK_RUN_PY fill:#fff,stroke:#333,stroke-width:2px
    style BENCHMARK_SERVER_PY fill:#fff,stroke:#333,stroke-width:2px
    style BENCHMARK_CLIENT_PY fill:#fff,stroke:#333,stroke-width:2px
    style TESTS_BENCHMARK_PY fill:#fff,stroke:#333,stroke-width:2px
    style COD_SPEED fill:#fff,stroke:#333,stroke-width:2px
    style TABLE_REPORT fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [scripts/benchmark:1-10](), [benchmark/run.py:1-17](), [benchmark/server.py:1-10](), [benchmark/client.py:1-12](), [benchmark/client.py:65-188](), [tests/test_benchmark.py:13-14](), [tests/test_benchmark.py:52-186]()

Sources:
- [src/httpx2/httpx2/_decoders.py:1-206]()
- [tests/httpx2/test_decoders.py:1-219]()
- [tests/test_benchmark.py:1-186]()
- [scripts/benchmark:1-10]()
- [benchmark/run.py:1-181]()
- [benchmark/server.py:1-133]()
- [benchmark/client.py:1-188]()
- [benchmark/README.md:1-48]()
- [tests/httpcore2/test_cancellations.py:1-209]()
- [tests/httpcore2/_async/test_connection.py:1-187]()
- [tests/httpcore2/_sync/test_connection.py:1-195]()
- [tests/httpcore2/_sync/test_http11.py:1-194]()

---

# Page: Developer Guide and CI/CD

# Developer Guide and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/zizmor.yml](.github/workflows/zizmor.yml)
- [docs/advanced/extensions.md](docs/advanced/extensions.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/logging.md](docs/logging.md)
- [tests/test_benchmark_memory.py](tests/test_benchmark_memory.py)
- [wrangler.toml](wrangler.toml)

</details>



This page provides a high-level overview of the development lifecycle for the `httpx2` project. It covers the essential tools used for local development, the automated quality assurance pipelines, and the procedures for releasing new versions of the library.

## Development Workflow

The `httpx2` project utilizes a set of shell scripts located in the `scripts/` directory to standardize the development environment and ensure consistency across different contributors' machines. The workflow is designed around a strict "check-before-commit" philosophy, requiring 100% test coverage and rigorous type checking.

### Environment Setup and Maintenance
The development process begins with `scripts/install`, which leverages `uv` to manage dependencies and set up the workspace [docs/contributing.md:52-57](). Developers are encouraged to use `scripts/lint` to automatically format code using `ruff` and `scripts/check` to run static analysis, including `mypy` for type safety [docs/contributing.md:78-88]().

### Testing and Documentation
Testing is performed via `scripts/test`, which wraps `pytest` and handles the complexities of testing both sync and async implementations [docs/contributing.md:64-70](). A critical requirement for any contribution is maintaining full coverage; `scripts/coverage` is used to enforce a 100% threshold [docs/contributing.md:145-147](). For documentation, `scripts/docs` launches a local development server to preview changes in the `docs/` folder [docs/contributing.md:91-98]().

For details, see [Development Workflow](#10.1).

### Workflow Code Association
The following diagram maps the developer commands to the underlying tools and configuration files used in the repository.

**Developer Tooling Map**
```mermaid
graph LR
    subgraph "Developer Commands"
        INSTALL["scripts/install"]
        LINT["scripts/lint"]
        CHECK["scripts/check"]
        TEST["scripts/test"]
        DOCS["scripts/docs"]
    end

    subgraph "Code Entities & Tools"
        UV["uv (Package Manager)"]
        RUFF["ruff (Formatter/Linter)"]
        MYPY["mypy (Type Checker)"]
        PYTEST["pytest (Test Runner)"]
        MKDOCS["mkdocs (Doc Engine)"]
        UNASYNC["unasync.py (Code Gen)"]
    end

    INSTALL --> UV
    LINT --> RUFF
    CHECK --> MYPY
    CHECK --> UNASYNC
    TEST --> PYTEST
    DOCS --> MKDOCS
```
**Sources:** [docs/contributing.md:52-98](), [.github/workflows/main.yml:26-45]()

---

## CI/CD Pipelines and Release Process

The project relies on GitHub Actions to automate validation and deployment. Every pull request triggers a comprehensive suite of checks to ensure that new code does not break existing functionality or degrade code quality.

### Automated Pipelines
The primary **Test Suite** workflow runs on a matrix of Python versions ranging from 3.10 to 3.15 [.github/workflows/main.yml:18-19](). This workflow executes `scripts/check`, `scripts/build`, `scripts/test`, and `scripts/coverage` [.github/workflows/main.yml:35-45](). The **CodSpeed** workflow runs benchmarks for both instrumentation and memory usage on pushes and pull requests to `main` [.github/workflows/benchmark.yml:1-7, .github/workflows/benchmark.yml:33-36, .github/workflows/benchmark.yml:58-61](). A **Docs dispatch** workflow triggers a deployment to `pydantic/unified-docs` on successful merges to `main` [.github/workflows/main.yml:57-80](). Additionally, the **Zizmor** security scanner runs on all pushes and pull requests [.github/workflows/zizmor.yml:1-8, .github/workflows/zizmor.yml:24-25]().

### Release and Distribution
The release process is semi-automated. Maintainers update the changelog and create a GitHub release with a tag (e.g., `0.13.3`) [docs/contributing.md:162-169](). This triggers the **Publish** workflow, which builds the package using `uv build` and uploads the artifacts to PyPI using trusted publishing [docs/contributing.md:171-172, .github/workflows/publish.yml:35-67](). Cloudflare Wrangler redirects are also configured for the documentation site [wrangler.toml:1-10]().

For details, see [CI/CD Pipelines and Release Process](#10.2).

### CI/CD Logic Flow
This diagram illustrates the progression from a code push to a public release on PyPI.

**CI/CD Pipeline Architecture**
```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GH as GitHub Actions
    participant CodSpeed as CodSpeed Benchmarks
    participant Zizmor as Zizmor Scanner
    participant UnifiedDocs as pydantic/unified-docs
    participant PyPI as PyPI Registry

    Dev->>GH: Push PR / Commit
    activate GH
    GH->>GH: "Test Suite" (scripts/check, scripts/test, scripts/coverage)
    GH->>CodSpeed: "CodSpeed" (Run benchmarks)
    GH->>Zizmor: "Zizmor" (Security scan)
    deactivate GH

    alt On successful merge to 'main'
        GH->>UnifiedDocs: "deploy-docs" (Dispatch event)
    end

    Dev->>GH: Tag Release (e.g., v0.1.0)
    activate GH
    GH->>GH: "Publish" (scripts/build)
    GH->>PyPI: "Publish" (uv publish --trusted-publishing)
    deactivate GH
```
**Sources:** [.github/workflows/main.yml:1-80](), [.github/workflows/publish.yml:1-67](), [.github/workflows/benchmark.yml:1-60](), [.github/workflows/zizmor.yml:1-25](), [docs/contributing.md:162-172]()

### Summary of Scripts
| Script | Purpose | Key Commands |
| :--- | :--- | :--- |
| `scripts/install` | Setup dev environment | `uv sync` |
| `scripts/lint` | Auto-format code | `ruff format` |
| `scripts/check` | Static analysis | `mypy`, `unasync` check |
| `scripts/test` | Execute unit tests | `pytest` |
| `scripts/coverage` | Verify 100% coverage | `pytest --cov` |
| `scripts/build` | Package distribution | `uv build` |
| `scripts/docs` | Local doc server | `mkdocs serve` |
| `scripts/publish` | Publish to PyPI (manual fallback) | `uv publish` |

**Sources:** [docs/contributing.md:59-98](), [docs/contributing.md:171-172]()

---

# Page: Development Workflow

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [docs/advanced/extensions.md](docs/advanced/extensions.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/logging.md](docs/logging.md)
- [scripts/check](scripts/check)
- [scripts/coverage](scripts/coverage)
- [scripts/docs](scripts/docs)
- [scripts/install](scripts/install)
- [scripts/lint](scripts/lint)
- [scripts/test](scripts/test)
- [scripts/unasync.py](scripts/unasync.py)

</details>



This page documents the local development lifecycle for the `httpx2` project. The workflow is designed around a set of shell scripts that wrap `uv` commands to ensure consistency across environments, enforce strict typing, and maintain 100% test coverage.

## Local Setup

The project uses `uv` for dependency management and workspace orchestration. To begin development, a contributor should fork the repository and use the provided installation script.

```shell
$ git clone https://github.com/YOUR-USERNAME/httpx2
$ cd httpx2
$ scripts/install
```

The `scripts/install` script executes `uv sync --frozen`, which synchronizes the local environment with the `uv.lock` file to ensure a reproducible development state [scripts/install:1-5]().

Sources: [docs/contributing.md:42-57](), [scripts/install:1-5]()

## The Lint and Check Cycle

Maintaining code quality involves two primary scripts: `scripts/lint` for automated fixes and `scripts/check` for verification.

### Code Formatting and Linting
`scripts/lint` is used to automatically format the codebase and apply safe fixes for linting errors. It targets four main directories defined in `SOURCE_FILES`: `src/httpx2`, `tests/httpx2`, `src/httpcore2`, and `tests/httpcore2`, as well as `benchmark` [scripts/lint:3-3]().

The script performs the following actions:
1. **Ruff Format**: Standardizes code style across the specified source files [scripts/lint:7-7]().
2. **Ruff Check**: Applies linting rules and attempts automatic fixes with `--fix` across the specified source files [scripts/lint:8-8]().
3. **Unasync**: Generates synchronous code from asynchronous source files by running `scripts/unasync.py`. This is run last because the `--check` mode for `unasync` is not aware of code formatters [scripts/lint:10-12]().

### Static Analysis and Verification
`scripts/check` is a non-destructive script used to verify that the codebase adheres to project standards. It is used locally and as a primary gate in CI pipelines [docs/contributing.md:111-125]().

The check sequence includes:
1. **Lockfile Check**: Ensures `uv.lock` is up to date by running `uv lock --check` [scripts/check:7-7]().
2. **Format Check**: Verifies that `ruff format` has been applied without making changes by running `uv run ruff format --check --diff` [scripts/check:8-8]().
3. **Mypy**: Runs static type checking in strict mode across all source and test files defined in `SOURCE_FILES` [scripts/check:9-9]().
4. **Ruff**: Runs the linter without applying fixes using `uv run ruff check` [scripts/check:10-10]().
5. **Unasync Check**: Verifies that the generated synchronous code is perfectly in sync with the async source by running `scripts/unasync.py --check` [scripts/check:11-11]().

### Workflow Diagram: Linting and Code Generation
The following diagram illustrates how `scripts/lint` coordinates various tools to maintain the dual async/sync codebase.

**Code Entity Relationship: Linting Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        LINT_CMD["Linting Command"]
        AUTO_FORMAT["Auto-format Code"]
        AUTO_FIX["Auto-fix Linting Issues"]
        GEN_SYNC_CODE["Generate Sync Code"]
    end

    subgraph "Code Entity Space"
        SL["scripts/lint"]
        RUFF_FORMAT["uv run ruff format"]
        RUFF_CHECK_FIX["uv run ruff check --fix"]
        UNASYNC_SCRIPT["uv run python scripts/unasync.py"]
        SOURCE_FILES_VAR["SOURCE_FILES (env var)"]
    end

    LINT_CMD --> SL
    SL --> SOURCE_FILES_VAR
    SOURCE_FILES_VAR -->|"Targets"| RUFF_FORMAT
    RUFF_FORMAT --> AUTO_FORMAT
    AUTO_FORMAT --> RUFF_CHECK_FIX
    RUFF_CHECK_FIX --> AUTO_FIX
    AUTO_FIX --> UNASYNC_SCRIPT
    UNASYNC_SCRIPT --> GEN_SYNC_CODE
```
Sources: [scripts/lint:1-12](), [scripts/check:1-11](), [docs/contributing.md:80-89]()

## Testing and Coverage

Testing is centralized in `scripts/test`. This script integrates the linting checks, the test runner, and coverage enforcement.

### Running Tests
The `scripts/test` script performs a full validation suite:
1. **Implicit Check**: If not running in GitHub Actions (i.e., `GITHUB_ACTIONS` environment variable is not set), it automatically calls `scripts/check` before starting tests [scripts/test:5-7]().
2. **Pytest Execution**: Runs tests using `uv run coverage run -m pytest`. Any additional arguments passed to `scripts/test` (e.g., specific file paths like `tests/test_multipart.py`) are forwarded to `pytest` [scripts/test:9-9]().
3. **Coverage Report**: If not in CI, it calls `scripts/coverage` after the tests finish [scripts/test:11-13]().

### Coverage Enforcement
The project maintains a strict **100% coverage requirement**. The `scripts/coverage` script executes:
`uv run coverage report --show-missing --skip-covered --fail-under=100` [scripts/coverage:5-5]().

If a Pull Request fails to reach 100% coverage, the CI job will fail even if all unit tests pass [docs/contributing.md:144-148]().

### Workflow Diagram: Testing Lifecycle
This diagram shows the flow of data from the developer's command line through the verification scripts.

**System Flow: Test Execution**
```mermaid
graph LR
    subgraph "Developer Input"
        CMD["scripts/test [pytest_args]"]
    end

    subgraph "Verification Scripts"
        ST["scripts/test"]
        SC["scripts/check"]
        SCV["scripts/coverage"]
    end

    subgraph "Tools"
        PYTEST_RUNNER["uv run coverage run -m pytest"]
        COVERAGE_REPORT["uv run coverage report"]
    end

    CMD --> ST
    ST -- "If not GITHUB_ACTIONS" --> SC
    ST --> PYTEST_RUNNER
    PYTEST_RUNNER -->|"Generates .coverage data"| COVERAGE_REPORT
    COVERAGE_REPORT --> SCV
    SCV -->|"Fails if < 100%"| ST
```
Sources: [scripts/test:1-13](), [scripts/coverage:1-5](), [docs/contributing.md:64-75]()

## Documentation
Documentation is managed via `mkdocs`. Contributors can preview changes locally using the `scripts/docs` script, which executes `uv run zensical serve -f mkdocs.yml` to serve the documentation site at a local URL [scripts/docs:5-5](). Documentation files are located in the `docs/` directory [docs/contributing.md:92-92]().

## Agent Guidance

For developers interacting with AI agents, specific guidelines are provided in `AGENTS.md` and `CLAUDE.md`. These documents outline best practices such as avoiding force pushes, using single backticks for code references, and ensuring that authorship remains with the human engineer [AGENTS.md:1-3]().

## Summary Table of Development Scripts

| Script | Purpose | Key Tools Used |
| :--- | :--- | :--- |
| `scripts/install` | Initialize dev environment | `uv sync --frozen` |
| `scripts/lint` | Auto-format and fix code | `ruff format`, `ruff check --fix`, `scripts/unasync.py` |
| `scripts/check` | Verify types and formatting | `uv lock --check`, `ruff format --check`, `mypy`, `ruff check`, `scripts/unasync.py --check` |
| `scripts/test` | Run test suite | `scripts/check`, `coverage run -m pytest`, `scripts/coverage` |
| `scripts/coverage` | Enforce 100% coverage | `coverage report --fail-under=100` |
| `scripts/docs` | Local documentation server | `zensical serve -f mkdocs.yml` |

Sources: [scripts/install:5](), [scripts/lint:7-12](), [scripts/check:7-11](), [scripts/test:9](), [scripts/coverage:5](), [scripts/docs:5]()

---

# Page: CI/CD Pipelines and Release Process

# CI/CD Pipelines and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/1-issue.md](.github/ISSUE_TEMPLATE/1-issue.md)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/zizmor.yml](.github/workflows/zizmor.yml)
- [.gitignore](.gitignore)
- [docs/code_of_conduct.md](docs/code_of_conduct.md)
- [docs/exceptions.md](docs/exceptions.md)
- [docs/sse.md](docs/sse.md)
- [redirects/.README.md](redirects/.README.md)
- [redirects/_redirects](redirects/_redirects)
- [scripts/build](scripts/build)
- [tests/test_benchmark_memory.py](tests/test_benchmark_memory.py)
- [wrangler.toml](wrangler.toml)

</details>



This section documents the automated infrastructure used by `httpx2` to ensure code quality, security, and streamlined distribution. The project leverages GitHub Actions for its continuous integration (CI) and continuous delivery (CD) pipelines, integrating `uv` for environment management and OIDC for secure PyPI publishing.

## Test Suite Pipeline

The primary CI workflow, defined in `.github/workflows/main.yml`, executes on every push to the `main` branch and for all pull requests targeting `main` or `version-*` branches [.github/workflows/main.yml:3-7]().

### Test Matrix and Execution
The workflow runs a comprehensive test matrix across Python versions 3.10 through 3.15 [.github/workflows/main.yml:17-19](). It utilizes `astral-sh/setup-uv` to manage the Python environment and cache dependencies [.github/workflows/main.yml:26-31]().

The execution sequence for each matrix node is as follows:
1.  **Environment Setup**: Dependencies are installed via `scripts/install` [.github/workflows/main.yml:33]().
2.  **Linting**: Static analysis and formatting checks are performed using `scripts/check` [.github/workflows/main.yml:36]().
3.  **Build Validation**: The package and documentation are built to ensure no regressions in the build process [.github/workflows/main.yml:39]().
4.  **Testing**: The full test suite is executed via `scripts/test` [.github/workflows/main.yml:42]().
5.  **Coverage Enforcement**: The pipeline enforces 100% code coverage using `scripts/coverage` [.github/workflows/main.yml:45]().

### Alls-Green Check
A specialized `check` job uses `re-actors/alls-green` to provide a single aggregate status for the entire matrix. This job is marked as required for branch protection rules [.github/workflows/main.yml:47-56]().

### CI Data Flow: Test Suite
The following diagram illustrates the flow from code submission to status reporting.

**Diagram: Test Suite Workflow Execution**
```mermaid
graph TD
    Trigger["GitHub Event (Push/PR)"] --> Setup["setup-uv (Python Matrix)"]
    Setup --> Install["scripts/install"]
    Install --> Lint["scripts/check (Ruff/Mypy)"]
    Lint --> Build["scripts/build (uv build)"]
    Build --> Test["scripts/test (pytest)"]
    Test --> Cov["scripts/coverage (Enforce 100%)"]
    Cov --> Final["alls-green status"]

    subgraph "Code Entity Space"
        Install
        Lint
        Build
        Test
        Cov
    end
```
Sources: [.github/workflows/main.yml:1-56](), [scripts/build:1-7]()

---

## Documentation Previews

`httpx2` provides automated documentation previews for pull requests to facilitate review of content changes.

### Cloudflare Pages Integration
When a PR is opened from within the main repository, the `deploy-docs` job triggers [.github/workflows/main.yml:58-60](). This job is responsible for dispatching a `docs-update` event to the `pydantic/unified-docs` repository.
1.  **Generate App Token**: A GitHub App token is created with `contents: write` permission for the `unified-docs` repository [.github/workflows/main.yml:63-71]().
2.  **Trigger Deployment**: The `gh api` command is used to dispatch an event to `pydantic/unified-docs`, including the source repository and commit SHA [.github/workflows/main.yml:73-80](). This external workflow then handles the actual documentation build and deployment.

### Cloudflare Wrangler Redirects
The `httpx2` project also maintains Cloudflare redirects for its documentation. The `redirects/_redirects` file defines 301 redirects from old documentation paths to the new `pydantic.dev/docs/httpx2/` structure [.github/workflows/main.yml:58-60](), [redirects/_redirects:1-80](). These redirects are deployed manually using `wrangler deploy` as indicated in the `redirects/.README.md` and `wrangler.toml` files [redirects/_redirects:2](), [wrangler.toml:1-10](). The `wrangler.toml` configures the Cloudflare Pages project named "httpx2-docs" to serve assets from the `redirects` directory [wrangler.toml:1-10]().

**Diagram: Documentation Deployment Flow**
```mermaid
graph TD
    PR["Pull Request to httpx2"] --> DispatchJob["Job: deploy-docs"]
    DispatchJob --> CreateToken["actions/create-github-app-token"]
    CreateToken --> GHA_API["gh api repos/pydantic/unified-docs/dispatches"]
    GHA_API -- "event_type=docs-update" --> UnifiedDocsRepo["pydantic/unified-docs Repository"]
    UnifiedDocsRepo --> UnifiedDocsCI["Unified-Docs CI/CD"]
    UnifiedDocsCI --> PydanticDevDocs["pydantic.dev/docs/httpx2/"]

    OldDocsSite["Old httpx2 Docs Site"] --> CloudflareRedirects["Cloudflare Redirects (wrangler)"]
    CloudflareRedirects --> PydanticDevDocs

    subgraph "Code Entity Space"
        CreateToken
        GHA_API
    end
```
Sources: [.github/workflows/main.yml:57-80](), [redirects/_redirects:1-80](), [wrangler.toml:1-10]()

---

## Release and Publish Process

The release process is triggered by pushing a git tag or via manual `workflow_dispatch` [.github/workflows/publish.yml:3-8](). It is split into two distinct jobs: `build` and `publish`.

### Build Job
The `build` job runs on `ubuntu-latest` and is responsible for creating the distributable artifacts [.github/workflows/publish.yml:12-13]().
1.  **Checkout**: Checks out the repository with `fetch-depth: 0` to ensure all history is available for tag-based operations [.github/workflows/publish.yml:19-23]().
2.  **Install `uv`**: Uses `astral-sh/setup-uv` to install `uv` [.github/workflows/publish.yml:24-27]().
3.  **Set up Python**: Installs Python 3.12 using `uv python install 3.12` [.github/workflows/publish.yml:29-31]().
4.  **Install Dependencies**: Runs `scripts/install` to set up the project's dependencies [.github/workflows/publish.yml:33-34]().
5.  **Build Package & Docs**: Executes `scripts/build` [.github/workflows/publish.yml:36-37](). This script performs the following actions:
    *   `uv build --all-packages`: Builds the source distribution (`.tar.gz`) and wheel (`.whl`) files for both `httpx2` and `httpcore2` packages [scripts/build:5]().
    *   `uv run twine check dist/*`: Validates the generated distributions for correctness [scripts/build:6]().
    *   `uv run zensical build -c -f mkdocs.yml`: Builds the documentation site [scripts/build:7]().
6.  **Upload Artifacts**: The `dist/` directory, containing the built Python packages, is uploaded as a GitHub artifact named `package-distributions` [.github/workflows/publish.yml:39-43]().

### Publish Job
The `publish` job depends on the `build` job and is responsible for publishing the artifacts to PyPI [.github/workflows/publish.yml:45-46]().
1.  **Download Artifacts**: Downloads the `package-distributions` artifact created by the `build` job [.github/workflows/publish.yml:55-59]().
2.  **Install `uv`**: Installs `uv` again in this job's environment [.github/workflows/publish.yml:61-64]().
3.  **Publish to PyPI**: Uses `uv publish --trusted-publishing always dist/*` to upload the distributions to PyPI [.github/workflows/publish.yml:66-67](). This step leverages OpenID Connect (OIDC) for "Trusted Publishing," which allows GitHub Actions to authenticate directly with PyPI without needing long-lived API tokens. The job is configured with `id-token: write` permissions and runs in the `pypi` environment for this purpose [.github/workflows/publish.yml:49-52]().

### Release Data Flow
The following diagram maps the release steps to the specific scripts and tools used.

**Diagram: Release and Artifact Pipeline**
```mermaid
graph LR
    Tag["Git Tag Push / workflow_dispatch"] --> BuildJob["Job: build"]
    BuildJob --> SBuild["scripts/build"]
    SBuild --> UVBuild["uv build --all-packages"]
    SBuild --> TwineCheck["uv run twine check dist/*"]
    SBuild --> ZensicalBuild["uv run zensical build"]
    
    UVBuild --> DistArtifact["Artifact: package-distributions (dist/)"]
    
    DistArtifact --> PubJob["Job: publish"]
    PubJob --> DownloadArtifact["actions/download-artifact"]
    DownloadArtifact --> UVPublish["uv publish --trusted-publishing always dist/*"]
    UVPublish --> PyPI["PyPI"]

    subgraph "Code Entity Space"
        SBuild
        UVBuild
        TwineCheck
        ZensicalBuild
        UVPublish
    end
```
Sources: [.github/workflows/publish.yml:1-67](), [scripts/build:1-7]()

---

## Security and Maintenance

### Zizmor Security Scanner
The project includes a dedicated security analysis workflow using `zizmor` [.github/workflows/zizmor.yml:1-25](). This scanner audits the GitHub Actions workflows themselves for security vulnerabilities, such as script injection or insecure permissions. Results are uploaded as SARIF files to the repository's security tab, requiring `security-events: write` permissions [.github/workflows/zizmor.yml:15-16]().

### Dependabot Configuration
Maintenance is automated via Dependabot, which is configured to check for updates to `uv` packages and GitHub Actions on a monthly basis [.github/workflows/dependabot.yml:1-23](). Updates are grouped into `python-packages` and `github-actions` to minimize PR noise [.github/workflows/dependabot.yml:9-23]().

### Issue and Pull Request Templates
The repository provides templates to guide contributors when opening issues and pull requests.
*   **Issue Configuration**: `.github/ISSUE_TEMPLATE/config.yml` disables blank issues and directs users to discussions or Slack for general questions [.github/ISSUE_TEMPLATE/config.yml:1-11](). A specific template for issues is provided in `.github/ISSUE_TEMPLATE/1-issue.md`.
*   **Pull Request Template**: `.github/PULL_REQUEST_TEMPLATE.md` provides a checklist for contributors, emphasizing prior discussion, test coverage, and documentation updates [.github/PULL_REQUEST_TEMPLATE.md:1-12]().

**Diagram: Security and Maintenance Workflows**
```mermaid
graph TD
    PushPR["Push / Pull Request"] --> ZizmorJob["Job: zizmor"]
    ZizmorJob --> ZizmorAction["zizmorcore/zizmor-action"]
    ZizmorAction --> SARIF["SARIF Report (GitHub Security Tab)"]

    DependabotConfig["dependabot.yml"] --> Dependabot["Dependabot"]
    Dependabot -- "Monthly Schedule" --> PRs["Pull Requests (uv, github-actions)"]

    NewIssue["New Issue"] --> IssueConfig[".github/ISSUE_TEMPLATE/config.yml"]
    IssueConfig --> Discussions["Discussions / Slack"]
    IssueConfig --> IssueTemplate[".github/ISSUE_TEMPLATE/1-issue.md"]

    NewPR["New Pull Request"] --> PRTemplate[".github/PULL_REQUEST_TEMPLATE.md"]
    PRTemplate --> Checklist["Contributor Checklist"]

    subgraph "Code Entity Space"
        ZizmorAction
        DependabotConfig
        IssueConfig
        IssueTemplate
        PRTemplate
    end
```
Sources: [.github/workflows/zizmor.yml:1-25](), [.github/dependabot.yml:1-22](), [.github/ISSUE_TEMPLATE/config.yml:1-11](), [.github/PULL_REQUEST_TEMPLATE.md:1-12]()

---

# Page: Documentation Site and Packaging

# Documentation Site and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/api.md](docs/api.md)
- [docs/async.md](docs/async.md)
- [docs/css/custom.css](docs/css/custom.css)
- [docs/index.md](docs/index.md)
- [docs/quickstart.md](docs/quickstart.md)
- [mkdocs.yml](mkdocs.yml)
- [src/httpcore2/docs/quickstart.md](src/httpcore2/docs/quickstart.md)
- [src/httpcore2/mkdocs.yml](src/httpcore2/mkdocs.yml)
- [src/httpx2/pyproject.toml](src/httpx2/pyproject.toml)

</details>



This page details the setup for the `httpx2` documentation site and the packaging process for the `httpx2` library. It covers the MkDocs configuration, the structure of the documentation, custom CSS, integration of `httpcore2` documentation, and the use of Hatchling with `uv-dynamic-versioning` and `fancy-pypi-readme` for package metadata.

## Documentation Site (MkDocs)

The `httpx2` documentation is built using MkDocs, a static site generator, with the Material for MkDocs theme. The configuration is managed via `mkdocs.yml` [mkdocs.yml:1-80]().

### `mkdocs.yml` Configuration

The `mkdocs.yml` file defines the overall structure and appearance of the documentation site.

*   **`site_name` and `site_description`**: These define the title and a brief description of the documentation [mkdocs.yml:1-2]().
*   **`theme`**: The `material` theme is used, with a `custom_dir` pointing to `docs/overrides` [mkdocs.yml:4-5](). This allows for custom templates or overrides to the theme's default behavior.
    *   **`palette`**: Configures light and dark mode switching, including icons and names for the toggles [mkdocs.yml:7-18]().
*   **`repo_name` and `repo_url`**: Link to the GitHub repository [mkdocs.yml:20-21]().
*   **`edit_uri`**: Set to an empty string, indicating that the "Edit this page" feature is disabled [mkdocs.yml:22]().
*   **`nav`**: This crucial section defines the navigation structure of the documentation, mapping user-friendly titles to Markdown files [mkdocs.yml:24-56](). This includes top-level pages like "Introduction" and "QuickStart", as well as nested sections like "Advanced" and "Guides".
*   **`plugins`**:
    *   **`mkdocstrings`**: This plugin is used to automatically generate API documentation from Python docstrings. It's configured to handle Python, link to Python's standard library documentation (`objects.inv`), and customize the rendering of docstrings (e.g., `show_root_heading`, `show_source`, `line_length`) [mkdocs.yml:58-70]().
*   **`markdown_extensions`**: Enables various Markdown extensions for enhanced content rendering, such as `admonition` for callout blocks and `pymdownx.highlight` for syntax highlighting [mkdocs.yml:72-77]().
*   **`extra_css`**: Includes a custom CSS file (`css/custom.css`) for additional styling [mkdocs.yml:79-80]().

### Documentation Layout

The `docs/` directory contains all the Markdown files and assets for the documentation.

*   **`index.md`**: The main landing page for the documentation [docs/index.md:1-137](). It provides an overview of `httpx2`, installation instructions, and a summary of features.
*   **`quickstart.md`**: A guide to getting started with `httpx2` [docs/quickstart.md:1-262]().
*   **`api.md`**: This page uses `mkdocstrings` to generate the API reference for `httpx2` components like helper functions, `Client`, `AsyncClient`, `Response`, `Request`, `URL`, `Origin`, `Headers`, `Cookies`, `Proxy`, `EventSource`, `ServerSentEvent`, `WebSocketSession`, and `AsyncWebSocketSession` [docs/api.md:1-277](). The `::: httpx2.<module>.<class_or_function>` syntax is used to pull in docstrings.
*   **`advanced/` and `guides/`**: These directories contain more detailed documentation on specific features and usage patterns.
*   **`css/custom.css`**: Provides custom styling rules, for example, to adjust the appearance of `autodoc-docstring` and `autodoc-members` elements generated by `mkdocstrings` [docs/css/custom.css:1-10]().

### `httpcore2` Sub-Documentation

The `httpcore2` library, which `httpx2` depends on, also has its own documentation. This is managed separately within the `src/httpcore2/docs/` directory.

*   **`src/httpcore2/mkdocs.yml`**: Defines the MkDocs configuration for `httpcore2`'s documentation [src/httpcore2/mkdocs.yml:1-35](). It specifies its own `site_name`, `site_description`, `repo_name`, `repo_url`, and `nav` structure.
*   **`src/httpcore2/docs/quickstart.md`**: Provides a quickstart guide for `httpcore2`, demonstrating its top-level `request()` and `stream()` functions [src/httpcore2/docs/quickstart.md:1-147](). It also uses `mkdocstrings` to reference the API of these functions [src/httpcore2/docs/quickstart.md:153-163]().

This separation allows `httpcore2` to have independent documentation while still being part of the larger `httpx2` project.

#### Documentation Build Process

```mermaid
graph TD
    A[Markdown Files in docs/] --> B(MkDocs Build)
    C[mkdocs.yml] --> B
    D[Custom CSS in docs/css/] --> B
    E[Mkdocstrings Plugin] --> B
    F[Python Docstrings] --> E
    G[httpcore2 Docs in src/httpcore2/docs/] --> H(Separate MkDocs Build for httpcore2)
    I[src/httpcore2/mkdocs.yml] --> H
    B --> J[Static HTML Site]
    H --> K[Static HTML Site for httpcore2]
```

Title: Documentation Build Process
Sources:
- [mkdocs.yml:1-80]()
- [docs/index.md:1-137]()
- [docs/api.md:1-277]()
- [docs/css/custom.css:1-10]()
- [src/httpcore2/mkdocs.yml:1-35]()
- [src/httpcore2/docs/quickstart.md:1-147]()

## Packaging

The `httpx2` library uses Hatchling for its packaging, along with `uv-dynamic-versioning` for version management and `fancy-pypi-readme` for generating the PyPI README.

### `pyproject.toml` Configuration

The `src/httpx2/pyproject.toml` file is the central configuration for packaging `httpx2`.

*   **`build-system`**: Specifies the build backend as `hatchling` and includes `hatch-fancy-pypi-readme` and `uv-dynamic-versioning` as build requirements [src/httpx2/pyproject.toml:1-3]().
*   **`tool.hatch.version`**: Configures Hatch to use `uv-dynamic-versioning` as the source for the package version [src/httpx2/pyproject.toml:5-6]().
*   **`tool.uv-dynamic-versioning`**:
    *   `vcs = "git"`: Indicates that the version is derived from Git tags [src/httpx2/pyproject.toml:9]().
    *   `style = "pep440"`: Ensures the version adheres to PEP 440 [src/httpx2/pyproject.toml:10]().
    *   `bump = true`: Allows `uv-dynamic-versioning` to automatically bump versions [src/httpx2/pyproject.toml:11]().
    *   `fallback-version = "0.0.0"`: Provides a fallback version if Git information is unavailable [src/httpx2/pyproject.toml:12]().
*   **`project`**: Contains standard project metadata:
    *   `name`, `description`, `license`, `requires-python`, `authors`, `maintainers` [src/httpx2/pyproject.toml:14-24]().
    *   `classifiers`: A list of PyPI classifiers describing the project [src/httpx2/pyproject.toml:25-43]().
    *   `dynamic = ["readme", "version", "dependencies"]`: Declares that the `readme`, `version`, and `dependencies` fields are dynamically generated [src/httpx2/pyproject.toml:44]().
*   **`tool.hatch.metadata.hooks.uv-dynamic-versioning`**: This hook is used to dynamically generate the `dependencies` list. It includes core dependencies like `truststore`, `httpcore2`, `anyio`, `httpx2-jsfetch` (for Emscripten), `idna`, and `typing_extensions` (for older Python versions) [src/httpx2/pyproject.toml:46-54](). Note the use of `{{ version }}` to ensure `httpcore2`'s version matches `httpx2`'s.
*   **`project.optional-dependencies`**: Defines various optional feature groups that users can install (e.g., `brotli`, `cli`, `http2`, `socks`, `ws`, `zstd`) [src/httpx2/pyproject.toml:56-78]().
*   **`project.scripts`**: Defines the `httpx2` command-line entry point, mapping it to `httpx2._main:main` [src/httpx2/pyproject.toml:80-81]().
*   **`project.urls`**: Provides links to the changelog, homepage, and source repository [src/httpx2/pyproject.toml:83-86]().
*   **`tool.hatch.build.targets.sdist`**: Configures the source distribution (sdist) to include the `httpx2` package and `CHANGELOG.md` [src/httpx2/pyproject.toml:88-89]().
    *   `force-include`: Ensures `README.md` and `LICENSE.md` from the project root are included in the sdist [src/httpx2/pyproject.toml:91-93]().
*   **`tool.hatch.build.targets.wheel`**: Specifies that the wheel package should include the `httpx2` package [src/httpx2/pyproject.toml:95-96]().
*   **`tool.hatch.metadata.hooks.fancy-pypi-readme`**: This hook is responsible for generating the `README.md` content for PyPI.
    *   `content-type = "text/markdown"`: Specifies the README format [src/httpx2/pyproject.toml:99]().
    *   `fragments`: Defines parts of the README to include. It pulls the main `README.md` [src/httpx2/pyproject.toml:101-102](), adds a "Release Information" heading [src/httpx2/pyproject.toml:104-105](), and extracts the latest release notes from `CHANGELOG.md` using a regex pattern [src/httpx2/pyproject.toml:107-109](). Finally, it adds a link to the full changelog [src/httpx2/pyproject.toml:111-113]().
    *   `substitutions`: Defines a pattern to replace relative image paths in the README with absolute GitHub URLs, ensuring images display correctly on PyPI [src/httpx2/pyproject.toml:115-116]().

#### Packaging Workflow

```mermaid
graph TD
    A[src/httpx2/pyproject.toml] --> B(Hatchling Build Backend)
    C[uv-dynamic-versioning] --> B
    D[Git Tags] --> C
    E[fancy-pypi-readme] --> B
    F[README.md (root)] --> E
    G[src/httpx2/CHANGELOG.md] --> E
    H[Python Source Code] --> B
    I[Dependencies defined in pyproject.toml] --> B
    B --> J[sdist (Source Distribution)]
    B --> K[Wheel (Binary Distribution)]
    J --> L[PyPI]
    K --> L
```

Title: Packaging Workflow
Sources:
- [src/httpx2/pyproject.toml:1-116]()
- [README.md:1-160]()

Sources:
- [README.md:1-160]()
- [docs/api.md:1-277]()
- [docs/async.md:1-195]()
- [docs/css/custom.css:1-10]()
- [docs/index.md:1-137]()
- [docs/quickstart.md:1-262]()
- [mkdocs.yml:1-80]()
- [src/httpx2/pyproject.toml:1-116]()
- [src/httpcore2/docs/quickstart.md:1-163]()
- [src/httpcore2/mkdocs.yml:1-35]()

---

# Page: Glossary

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