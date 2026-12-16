<!-- source: DeepWiki mcp.deepwiki.com · repo chroma-core/chroma · page 2 Client Libraries · fetched 2026-11-19 -->

# Client Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chromadb/__init__.py](chromadb/__init__.py)
- [chromadb/api/__init__.py](chromadb/api/__init__.py)
- [chromadb/api/async_api.py](chromadb/api/async_api.py)
- [chromadb/api/async_client.py](chromadb/api/async_client.py)
- [chromadb/api/async_fastapi.py](chromadb/api/async_fastapi.py)
- [chromadb/api/client.py](chromadb/api/client.py)
- [chromadb/api/fastapi.py](chromadb/api/fastapi.py)
- [chromadb/api/models/AsyncCollection.py](chromadb/api/models/AsyncCollection.py)
- [chromadb/api/models/Collection.py](chromadb/api/models/Collection.py)
- [chromadb/api/segment.py](chromadb/api/segment.py)
- [chromadb/api/types.py](chromadb/api/types.py)
- [chromadb/db/__init__.py](chromadb/db/__init__.py)
- [chromadb/server/fastapi/__init__.py](chromadb/server/fastapi/__init__.py)
- [chromadb/server/fastapi/types.py](chromadb/server/fastapi/types.py)
- [chromadb/test/test_api.py](chromadb/test/test_api.py)
- [clients/js/DEVELOP.md](clients/js/DEVELOP.md)
- [clients/js/package.json](clients/js/package.json)
- [clients/js/packages/chromadb-client/package.json](clients/js/packages/chromadb-client/package.json)
- [clients/js/packages/chromadb-core/package.json](clients/js/packages/chromadb-core/package.json)
- [clients/js/packages/chromadb-core/src/ChromaClient.ts](clients/js/packages/chromadb-core/src/ChromaClient.ts)
- [clients/js/packages/chromadb-core/src/Collection.ts](clients/js/packages/chromadb-core/src/Collection.ts)
- [clients/js/packages/chromadb-core/test/auth.basic.test.ts](clients/js/packages/chromadb-core/test/auth.basic.test.ts)
- [clients/js/packages/chromadb-core/test/collection.client.test.ts](clients/js/packages/chromadb-core/test/collection.client.test.ts)
- [clients/js/packages/chromadb/package.json](clients/js/packages/chromadb/package.json)
- [clients/js/pnpm-lock.yaml](clients/js/pnpm-lock.yaml)
- [clients/new-js/packages/chromadb/examples/conditional-transactions.ts](clients/new-js/packages/chromadb/examples/conditional-transactions.ts)
- [clients/new-js/packages/chromadb/package.json](clients/new-js/packages/chromadb/package.json)
- [clients/new-js/packages/chromadb/src/chroma-client.ts](clients/new-js/packages/chromadb/src/chroma-client.ts)
- [clients/new-js/packages/chromadb/src/chroma-fetch.ts](clients/new-js/packages/chromadb/src/chroma-fetch.ts)
- [clients/new-js/packages/chromadb/src/collection-configuration.ts](clients/new-js/packages/chromadb/src/collection-configuration.ts)
- [clients/new-js/packages/chromadb/src/collection.ts](clients/new-js/packages/chromadb/src/collection.ts)
- [clients/new-js/packages/chromadb/src/embedding-function.ts](clients/new-js/packages/chromadb/src/embedding-function.ts)
- [clients/new-js/packages/chromadb/src/errors.ts](clients/new-js/packages/chromadb/src/errors.ts)
- [clients/new-js/packages/chromadb/src/index.ts](clients/new-js/packages/chromadb/src/index.ts)
- [clients/new-js/packages/chromadb/src/schema.ts](clients/new-js/packages/chromadb/src/schema.ts)
- [clients/new-js/packages/chromadb/test/collection.handle.test.ts](clients/new-js/packages/chromadb/test/collection.handle.test.ts)
- [clients/new-js/packages/chromadb/test/conditional-transaction.test.ts](clients/new-js/packages/chromadb/test/conditional-transaction.test.ts)
- [clients/new-js/packages/chromadb/test/schema.test.ts](clients/new-js/packages/chromadb/test/schema.test.ts)
- [deployments/aws/chroma.cf.json](deployments/aws/chroma.cf.json)
- [deployments/azure/chroma.tfvars.tf](deployments/azure/chroma.tfvars.tf)
- [deployments/azure/main.tf](deployments/azure/main.tf)
- [deployments/gcp/chroma.tfvars](deployments/gcp/chroma.tfvars)
- [deployments/gcp/main.tf](deployments/gcp/main.tf)
- [docs/mintlify/cloud/schema/index-reference.mdx](docs/mintlify/cloud/schema/index-reference.mdx)

</details>



## Purpose and Scope

This document provides an overview of ChromaDB's client libraries across Python, JavaScript, and Rust, and describes how they connect to ChromaDB servers. It covers the client factory pattern, deployment modes, and communication protocols used by clients.

For detailed API documentation of the Python client, see [Python Client API](#2.1). For information about specific deployment modes (EphemeralClient, PersistentClient, etc.), see [Client Factory and Deployment Modes](#2.2). For Rust and JavaScript client implementation details, see [Rust Client Library](#2.3) and [JavaScript Client](#2.4) respectively.

For server-side API implementation, see [API Layer](#4). For authentication mechanisms, see [Authentication and Authorization](#4.3).

## Client Library Architecture

ChromaDB provides client libraries in three languages: Python, JavaScript, and Rust. All clients share a common architectural pattern where they abstract server communication and provide a consistent API for collection operations.

### Client-Server Communication Model

```mermaid
graph TB
    subgraph "Client Languages"
        PythonApp["Python Application"]
        JSApp["JavaScript Application"]
        RustApp["Rust Application"]
    end
    
    subgraph "Python Client Library<br/>chromadb package"
        ClientFactory["chromadb.__init__<br/>HttpClient()<br/>CloudClient()<br/>EphemeralClient()"]
        FastAPIClient["chromadb.api.fastapi.FastAPI<br/>ServerAPI implementation"]
        SegmentAPIClient["chromadb.api.segment.SegmentAPI<br/>In-process ServerAPI"]
        AsyncFastAPIClient["chromadb.api.async_fastapi.AsyncFastAPI<br/>Async ServerAPI"]
        ClientClass["chromadb.api.client.Client<br/>ClientAPI facade"]
        CollectionClass["chromadb.api.models.Collection<br/>Collection operations"]
    end
    
    subgraph "JavaScript Client"
        JSClient["ChromaClient<br/>@chromadb/chromadb"]
        JSCollection["Collection<br/>Operations wrapper"]
    end
    
    subgraph "Rust Client"
        RustClient["ChromaClient<br/>chroma crate"]
        RustCollection["Collection<br/>Type-safe operations"]
    end
    
    subgraph "Server Layer"
        FastAPIServer["FastAPI Server<br/>chromadb.server.fastapi"]
        RustFrontend["Rust Frontend Service<br/>chroma-frontend"]
    end
    
    PythonApp --> ClientFactory
    ClientFactory --> ClientClass
    ClientClass --> FastAPIClient
    ClientClass --> SegmentAPIClient
    ClientClass --> AsyncFastAPIClient
    ClientClass --> CollectionClass
    
    JSApp --> JSClient
    JSClient --> JSCollection
    
    RustApp --> RustClient
    RustClient --> RustCollection
    
    FastAPIClient -->|"HTTP/REST"| FastAPIServer
    FastAPIClient -->|"HTTP/REST"| RustFrontend
    AsyncFastAPIClient -->|"HTTP/REST"| FastAPIServer
    JSClient -->|"HTTP/REST"| FastAPIServer
    JSClient -->|"HTTP/REST"| RustFrontend
    RustClient -->|"HTTP/REST"| RustFrontend
    
    SegmentAPIClient -->|"In-process"| SegmentAPIClient
Sources: [chromadb/__init__.py:6-49](), [chromadb/api/client.py:6-30](), [chromadb/api/fastapi.py:73-109](), [chromadb/api/segment.py:127-151](), [chromadb/api/models/Collection.py:46-95]()

### Client Hierarchy and Interfaces

ChromaDB defines core API interfaces that clients implement to ensure consistency across deployment modes:

| Interface | Purpose | Key Implementations |
|-----------|---------|---------------------|
| `BaseAPI` | Core collection operations (create, get, list, delete) | All client types |
| `ClientAPI` | User-facing client interface with tenant/database scoping | `Client`, `AsyncClient` |
| `ServerAPI` | Server-side implementation interface | `FastAPI`, `SegmentAPI`, `AsyncFastAPI` |
| `AdminAPI` | Administrative operations (tenant/database management) | `AdminClient` |

```mermaid
graph TB
    BaseAPI["BaseAPI<br/>chromadb.api.BaseAPI<br/>Abstract base class"]
    ClientAPI["ClientAPI<br/>chromadb.api.ClientAPI<br/>Extends BaseAPI"]
    ServerAPI["ServerAPI<br/>chromadb.api.ServerAPI<br/>Extends BaseAPI"]
    AdminAPI["AdminAPI<br/>chromadb.api.AdminAPI<br/>Admin operations"]
    
    Client["Client<br/>chromadb.api.client.Client<br/>Main sync client"]
    
    FastAPI["FastAPI<br/>chromadb.api.fastapi.FastAPI<br/>HTTP client"]
    SegmentAPI["SegmentAPI<br/>chromadb.api.segment.SegmentAPI<br/>In-process API"]
    
    AdminClient["AdminClient<br/>chromadb.api.client.AdminClient"]
    
    BaseAPI --> ClientAPI
    BaseAPI --> ServerAPI
    ClientAPI --> Client
    ServerAPI --> FastAPI
    ServerAPI --> SegmentAPI
    
    Client --> FastAPI
    Client --> SegmentAPI
    
    AdminAPI --> AdminClient
Sources: [chromadb/api/__init__.py:93-121](), [chromadb/api/client.py:43-60](), [chromadb/api/fastapi.py:73-75](), [chromadb/api/segment.py:127-140]()

## Available Client Libraries

### Python Client Library

The Python client library is the most feature-complete implementation and serves as the reference implementation. It is distributed via PyPI as the `chromadb` package. For details, see [Python Client API](#2.1).

**Package Structure:**
- **Factory Functions:** `EphemeralClient()`, `PersistentClient()`, `RustClient()`, `HttpClient()` [chromadb/__init__.py:172-258]()
- **Client Implementation:** `Client` class [chromadb/api/client.py:43-100]()
- **Server API Implementations:** 
  - `FastAPI` for HTTP communication [chromadb/api/fastapi.py:73-139]()
  - `SegmentAPI` for in-process operation [chromadb/api/segment.py:127-156]()
- **Collection Wrapper:** `Collection` class [chromadb/api/models/Collection.py:46-192]()

**Key Features:**
- Synchronous and asynchronous client variants
- Multiple deployment modes (embedded, client-server)
- Built-in embedding functions and validation
- Type hints and validation using Pydantic [chromadb/api/types.py:24-41]()

Sources: [chromadb/__init__.py:1-258](), [chromadb/api/client.py:1-100](), [chromadb/api/types.py:1-134]()

### JavaScript Client Library

The JavaScript/TypeScript client library provides browser and Node.js compatibility. It is distributed via NPM as `chromadb`. For details, see [JavaScript Client](#2.4).

**Key Features:**
- TypeScript type definitions [clients/new-js/packages/chromadb/package.json:15]()
- Browser and Node.js support [clients/new-js/packages/chromadb/package.json:13]()
- HTTP/REST communication
- Optional peer dependencies for embedding providers like OpenAI and Cohere [clients/js/package.json:70-93]()

Sources: [clients/js/package.json:1-99](), [clients/new-js/packages/chromadb/package.json:1-88]()

### Rust Client Library

The Rust client library provides a type-safe, high-performance client implementation. It is available as the `chroma` crate. For details, see [Rust Client Library](#2.3).

**Key Features:**
- Type-safe API using Rust's type system
- Async/await support using `reqwest`
- Support for dense and sparse embeddings
- Integrated embedding functions like Qwen

Sources: [rust/chroma/src/lib.rs](), [rust/chroma/src/collection.rs:1-173](), [rust/chroma/src/client/chroma_http_client.rs]()

## Client Factory Pattern

ChromaDB uses a factory pattern to create clients with different configurations. The factory functions in [chromadb/__init__.py]() instantiate the appropriate client type based on settings. For details, see [Client Factory and Deployment Modes](#2.2).

### Factory Function to Client Type Mapping

```mermaid
graph LR
    subgraph "Factory Functions<br/>chromadb.__init__"
        EphemeralClient["EphemeralClient()<br/>Line 172"]
        PersistentClient["PersistentClient()<br/>Line 201"]
        RustClient["RustClient()<br/>Line 233"]
        HttpClient["HttpClient()<br/>Line 265"]
        CloudClient["CloudClient()<br/>Line 297"]
    end
    
    subgraph "Settings Configuration<br/>chromadb.config.Settings"
        Settings["Settings object<br/>chroma_api_impl<br/>is_persistent<br/>persist_directory"]
    end
    
    subgraph "Client Implementations"
        ClientClass["chromadb.api.client.Client<br/>ClientCreator"]
    end
    
    subgraph "Server API Implementations"
        SegmentAPI["chromadb.api.segment.SegmentAPI<br/>In-process"]
        FastAPI["chromadb.api.fastapi.FastAPI<br/>HTTP client"]
    end
    
    EphemeralClient --> Settings
    PersistentClient --> Settings
    RustClient --> Settings
    HttpClient --> Settings
    CloudClient --> Settings
    
    Settings --> ClientClass
    
    ClientClass --> SegmentAPI
    ClientClass --> FastAPI
Sources: [chromadb/__init__.py:172-309](), [chromadb/api/client.py:43-100]()

### Client Configuration via Settings

Each factory function configures a `Settings` object that determines the underlying implementation:

| Factory Function | `chroma_api_impl` | `is_persistent` | `persist_directory` | Use Case |
|------------------|-------------------|-----------------|---------------------|----------|
| `EphemeralClient()` | Default | `False` | N/A | In-memory testing [chromadb/__init__.py:192]() |
| `PersistentClient()` | Default | `True` | User path | Local development [chromadb/__init__.py:223-224]() |
| `RustClient()` | `chromadb.api.rust...` | Configurable | Optional path | Rust-backed local [chromadb/__init__.py:251]() |
| `HttpClient()` | `chromadb.api.fastapi.FastAPI` | N/A | N/A | Remote HTTP server [chromadb/__init__.py:274]() |
| `CloudClient()` | `chromadb.api.fastapi.FastAPI` | N/A | N/A | Chroma Cloud service [chromadb/__init__.py:306]() |

Sources: [chromadb/__init__.py:172-309]()

## Communication Protocols

### HTTP/REST Communication

Remote clients communicate with ChromaDB servers using HTTP/REST.

**HTTP Client Configuration:**
- **Python FastAPI Client:** [chromadb/api/fastapi.py:73-109]()
  - Uses `httpx.Client` for synchronous requests.
  - URL construction: `resolve_url()` method combining host, port, and SSL settings [chromadb/api/fastapi.py:83-88]().
  - Request serialization: `orjson` for fast JSON encoding [chromadb/api/fastapi.py:128-130]().
  - Headers: User-Agent set to identify the Python client and version [chromadb/api/fastapi.py:101-105]().

**API Endpoints:**
HTTP clients make requests to versioned API endpoints. Example patterns from [chromadb/api/fastapi.py:148-210]():
- `POST /tenants/{tenant}/databases` - Create database
- `GET /tenants/{tenant}/databases/{name}` - Get database
- `GET /heartbeat` - Check server status [chromadb/api/fastapi.py:144]()

Sources: [chromadb/api/fastapi.py:73-210](), [chromadb/server/fastapi/__init__.py:192-213]()

### Authentication and Headers

Clients support authentication via headers, often managed by a `ClientAuthProvider`.

**Header Management:**
- **Custom Headers:** [chromadb/api/fastapi.py:99-100]()
  - Clients accept a dictionary of headers from settings.
  - `Content-Type` is forced to `application/json` [chromadb/api/fastapi.py:100]().
- **Auth Provider:** [chromadb/api/fastapi.py:110-114]()
  - If a `chroma_client_auth_provider` is specified, it is used to generate authentication headers (e.g., Bearer tokens).

Sources: [chromadb/api/fastapi.py:99-114](), [chromadb/__init__.py:11]()

### Request Serialization and Validation

ChromaDB clients serialize data efficiently before sending to servers.

**Embedding Serialization:**
- **Base64 Encoding:** Dense embeddings are encoded as base64 strings for efficient transmission [chromadb/api/types.py:181-202]().
  - `pack_embedding_safely()` uses `struct.pack` to convert float arrays to binary before base64 encoding [chromadb/api/types.py:181-190]().

**Validation:**
- `validate_batch()` ensures that IDs, embeddings, and metadata arrays have matching lengths before submission [chromadb/api/segment.py:56]().
- Server-side validation uses Pydantic models like `AddEmbedding` and `QueryEmbedding` [chromadb/server/fastapi/types.py:61-71]().

Sources: [chromadb/api/types.py:164-202](), [chromadb/server/fastapi/types.py:61-71](), [chromadb/api/fastapi.py:128-130]()

## Collection Operations

All clients provide access to collections through a common `Collection` interface. The collection object wraps the client and provides methods for data operations.

**Collection Methods:**
The `Collection` class [chromadb/api/models/Collection.py:46-192]() provides:
- `add()` - Add records with IDs, embeddings, and metadata [chromadb/api/models/Collection.py:96-145]().
- `get()` - Retrieve records by ID or filter [chromadb/api/models/Collection.py:147-192]().
- `query()` - K-nearest neighbor search (documented in child pages).
- `count()` - Return the number of records in the collection [chromadb/api/models/Collection.py:61-78]().
- `get_indexing_status()` - Check progress of background indexing [chromadb/api/models/Collection.py:80-94]().

Sources: [chromadb/api/models/Collection.py:46-192](), [rust/chroma/src/collection.rs:70-74]()

---

