<!-- source: DeepWiki mcp.deepwiki.com · repo milvus-io/milvus · page 7 Client SDKs and APIs · fetched 2026-11-19 -->

# Client SDKs and APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/column/columns.go](client/column/columns.go)
- [client/column/conversion.go](client/column/conversion.go)
- [client/column/generic_base.go](client/column/generic_base.go)
- [client/column/nullable.go](client/column/nullable.go)
- [client/column/nullable_test.go](client/column/nullable_test.go)
- [client/column/scalar.go](client/column/scalar.go)
- [client/column/scalar_test.go](client/column/scalar_test.go)
- [client/column/struct.go](client/column/struct.go)
- [client/column/struct_test.go](client/column/struct_test.go)
- [client/entity/common.go](client/entity/common.go)
- [client/entity/field.go](client/entity/field.go)
- [client/entity/field_test.go](client/entity/field_test.go)
- [client/entity/schema.go](client/entity/schema.go)
- [client/entity/schema_test.go](client/entity/schema_test.go)
- [client/milvusclient/results_test.go](client/milvusclient/results_test.go)
- [client/milvusclient/text_e2e_test.go](client/milvusclient/text_e2e_test.go)
- [client/milvusclient/write_option_test.go](client/milvusclient/write_option_test.go)
- [client/milvusclient/write_options.go](client/milvusclient/write_options.go)
- [client/row/data.go](client/row/data.go)
- [client/row/data_test.go](client/row/data_test.go)
- [client/row/schema.go](client/row/schema.go)
- [client/row/schema_test.go](client/row/schema_test.go)
- [internal/distributed/proxy/httpserver/constant.go](internal/distributed/proxy/httpserver/constant.go)
- [internal/distributed/proxy/httpserver/handler.go](internal/distributed/proxy/httpserver/handler.go)
- [internal/distributed/proxy/httpserver/handler_test.go](internal/distributed/proxy/httpserver/handler_test.go)
- [internal/distributed/proxy/httpserver/handler_v1.go](internal/distributed/proxy/httpserver/handler_v1.go)
- [internal/distributed/proxy/httpserver/handler_v1_test.go](internal/distributed/proxy/httpserver/handler_v1_test.go)
- [internal/distributed/proxy/httpserver/handler_v2.go](internal/distributed/proxy/httpserver/handler_v2.go)
- [internal/distributed/proxy/httpserver/handler_v2_test.go](internal/distributed/proxy/httpserver/handler_v2_test.go)
- [internal/distributed/proxy/httpserver/request.go](internal/distributed/proxy/httpserver/request.go)
- [internal/distributed/proxy/httpserver/request_v2.go](internal/distributed/proxy/httpserver/request_v2.go)
- [internal/distributed/proxy/httpserver/timeout_middleware.go](internal/distributed/proxy/httpserver/timeout_middleware.go)
- [internal/distributed/proxy/httpserver/utils.go](internal/distributed/proxy/httpserver/utils.go)
- [internal/distributed/proxy/httpserver/utils_test.go](internal/distributed/proxy/httpserver/utils_test.go)
- [internal/distributed/proxy/httpserver/wrap_request.go](internal/distributed/proxy/httpserver/wrap_request.go)
- [internal/distributed/proxy/httpserver/wrap_request_test.go](internal/distributed/proxy/httpserver/wrap_request_test.go)
- [internal/http/constant.go](internal/http/constant.go)
- [internal/json/sonic.go](internal/json/sonic.go)

</details>



## Purpose and Scope

This document covers the client-facing interfaces and SDKs for interacting with Milvus, including the Python SDK (PyMilvus), Go Client, and REST API. It describes how these clients communicate with Milvus through the Proxy layer and documents the available API specifications.

For detailed technical specifications of each interface, refer to the following child pages:
- [Python Client SDK](#7.1) — Documents the `pymilvus` SDK structure, the `MilvusClient` API, and common usage patterns.
- [gRPC and HTTP APIs](#7.2) — Documents gRPC service definitions, HTTP REST API v2 endpoints, and request/response formats.
- [Go Client SDK](#7.3) — Document the native Go SDK under client/: milvusclient API surface, column/entity/index packages, read and write options, and bulkwriter.
- [Client Testing Framework](#7.4) — Explains the test client architecture, `ApiCollectionWrapper`, and internal test utilities.

---

## Client SDK Overview

Milvus provides multiple client interfaces for different programming languages and use cases. All client SDKs communicate with Milvus through the **Proxy** component, which serves as the unified entry point.

| Client Type | Primary Use Case | Protocol | Repository/Package |
|-------------|------------------|----------|-------------------|
| Python SDK (PyMilvus) | Data science, ML workflows | gRPC | `pymilvus` package |
| Go Client | System integration, high-performance applications | gRPC | `github.com/milvus-io/milvus/client/v3` |
| REST API v2 | Cross-language access, HTTP/JSON | Built into Proxy service |

**Sources:** [client/go.mod:1-5](), [tests/go_client/go.mod:8-8]()

---

## Client-Proxy Communication Architecture

The following diagram bridges the natural language concepts of "Client Requests" to the specific code entities in the `Proxy` service that handle them.

### Request Handling Flow
```mermaid
graph TB
    subgraph "Natural Language Space"
        User["User/Application"]
        Req["Search/Insert Request"]
    end

    subgraph "Code Entity Space (Proxy)"
        Server["internal/distributed/proxy/service.go:Server"]
        HandlerV2["internal/distributed/proxy/httpserver/handler_v2.go:HandlersV2"]
        ProxyImpl["internal/proxy/impl.go:Proxy"]
        MetaCache["internal/proxy/meta_cache.go:globalMetaCache"]
    end

    User -->|"gRPC"| Server
    User -->|"HTTP/JSON"| HandlerV2
    Server -->|"Invoke"| ProxyImpl
    HandlerV2 -->|"Invoke"| ProxyImpl
    ProxyImpl -->|"Validate Schema"| MetaCache
    ProxyImpl -->|"Route Task"| Queues["DD/DM/DQ Task Queues"]
```

**Analysis:** The `Proxy` service implements the `MilvusServiceServer` interface defined in the proto files. It uses `globalMetaCache` to validate incoming requests against the current collection schema before enqueuing them as tasks.
**Sources:** [internal/distributed/proxy/httpserver/handler_v2.go:64-69](), [internal/distributed/proxy/service.go:92-105]()

---

## Python Client SDK (PyMilvus)

PyMilvus is the most widely used SDK, providing both a high-level `MilvusClient` for ease of use and a low-level ORM-style interface for complex operations.

- **MilvusClient**: A simplified API that combines connection management and data operations into a single object.
- **ORM Interface**: Includes `Collection`, `Partition`, and `Index` classes for fine-grained control over Milvus entities.

For details on the Python SDK structure and usage, see [Python Client SDK](#7.1).

**Sources:** [client/go.mod:1-5]()

---

## Go Client SDK

The Go client is maintained as a sub-module within the main repository. It is designed for high-concurrency applications and provides a strongly-typed interface to the Milvus gRPC API.

- **Module path**: `github.com/milvus-io/milvus/client/v3`
- **Key Features**: Context support, interceptor integration, and direct mapping to `milvus-proto` structures. The `milvusclient` package provides the main API surface, while `column`, `entity`, and `index` packages offer data structures and utilities. `InsertOption` and `UpsertOption` interfaces ([client/milvusclient/write_options.go:35-45]()) define how data is prepared for write operations, and the `bulkwriter` handles efficient data ingestion.

For details, see [Go Client SDK](#7.3).

**Sources:** [client/milvusclient/write_options.go:35-45](), [client/column/columns.go:30-50](), [client/entity/field.go:20-30](), [client/entity/schema.go:20-30](), [client/row/data.go:30-50]()

---

## gRPC and HTTP APIs

Milvus exposes two primary network interfaces through the Proxy service.

### gRPC Interface
The primary interface for all SDKs. It uses the `MilvusService` definition from the `milvus-proto` repository. It supports streaming for certain operations and provides the lowest latency. The `Server` struct in [internal/distributed/proxy/service.go:93-113]() implements `milvuspb.UnimplementedMilvusServiceServer`.

### HTTP REST API (v1 and v2)
The Proxy includes an embedded `gin` server that provides RESTful interfaces for both v1 and v2 APIs. The `registerHTTPServer` function in [internal/distributed/proxy/service.go:157-186]() sets up the HTTP server.

The `HandlersV1` ([internal/distributed/proxy/httpserver/handler_v1.go:65-70]()) and `HandlersV2` ([internal/distributed/proxy/httpserver/handler_v2.go:64-69]()) structs manage the routing and request handling for their respective API versions. `HandlersV2` includes a `dqlAdmission` middleware ([internal/distributed/proxy/httpserver/handler_v2.go:94-121]()) to reject DQL requests when the proxy's DQL queue is full.

The `routeToMethod` map ([internal/distributed/proxy/httpserver/handler_v2.go:124-147]()) in `HandlersV2` explicitly maps HTTP routes to their corresponding gRPC method names, such as `/v2/vectordb/collections/list` to `ShowCollections`.

| Route Example | Internal Method Mapping |
|---------------|-------------------------|
| `/v1/vector/collections` | `ShowCollections` |
| `/v2/vectordb/collections/create` | `CreateCollection` |
| `/v2/vectordb/entities/insert` | `Insert` |

For a complete list of endpoints and request formats, see [gRPC and HTTP APIs](#7.2).

**Sources:** [internal/distributed/proxy/service.go:157-186](), [internal/distributed/proxy/service.go:93-113](), [internal/distributed/proxy/httpserver/handler_v1.go:65-70](), [internal/distributed/proxy/httpserver/handler_v2.go:64-69](), [internal/distributed/proxy/httpserver/handler_v2.go:94-121](), [internal/distributed/proxy/httpserver/handler_v2.go:124-147]()

---

## Client Testing Framework

Milvus maintains a robust testing infrastructure for its clients, located primarily in the `tests/` directory. This includes:
- **Go Client Tests**: Located in `tests/go_client/`, utilizing `testify` for functional verification.
- **API Wrappers**: Tools like `ApiCollectionWrapper` help standardize testing across different API versions.
- **HTTP Server Tests**: `handler_v1_test.go` and `handler_v2_test.go` contain extensive tests for the HTTP API endpoints, including authentication, request body validation, and error handling. The `sendReqAndVerify` function ([internal/distributed/proxy/httpserver/handler_v2_test.go:107-120]()) is a common utility for sending requests and verifying responses.

For details on the testing architecture, see [Client Testing Framework](#7.4).

**Sources:** [tests/go_client/go.mod:1-19](), [internal/distributed/proxy/httpserver/handler_v1_test.go:1-211](), [internal/distributed/proxy/httpserver/handler_v2_test.go:1-204](), [internal/distributed/proxy/httpserver/handler_v2_test.go:107-120]()

---

## Security and Authentication

The Proxy layer enforces security policies for all incoming client requests.

### Authentication Flow
```mermaid
graph LR
    subgraph "Client"
        C["Client SDK"]
    end

    subgraph "Proxy Security Layer"
        AuthMiddleware["internal/distributed/proxy/httpserver/handler_v1_test.go:genAuthMiddleWare"]
        ParseAuth["internal/distributed/proxy/httpserver/utils.go:ParseUsernamePassword"]
        CheckAuthV1["internal/distributed/proxy/httpserver/handler_v1.go:checkAuthorization"]
        CheckAuthV2["internal/distributed/proxy/httpserver/handler_v2.go:checkAuth"]
    end

    C -- "HTTP Basic Auth / Bearer Token" --> ParseAuth
    ParseAuth -- "Username/Password" --> AuthMiddleware
    AuthMiddleware -- "V1 Request" --> CheckAuthV1
    AuthMiddleware -- "V2 Request" --> CheckAuthV2
```

**Analysis:** The `genAuthMiddleWare` function ([internal/distributed/proxy/httpserver/handler_v1_test.go:150-170]()) is used in HTTP server tests to mock authentication. In production, `ParseUsernamePassword` ([internal/distributed/proxy/httpserver/utils.go:142-155]()) extracts credentials. For HTTP API v1, `checkAuthorization` ([internal/distributed/proxy/httpserver/handler_v1.go:47-60]()) handles authorization. For v2, the `checkAuth` field in `HandlersV2` ([internal/distributed/proxy/httpserver/handler_v2.go:68-69]()) indicates if authorization is enabled.

**Sources:** [internal/distributed/proxy/httpserver/handler_v1_test.go:150-170](), [internal/distributed/proxy/httpserver/utils.go:142-155](), [internal/distributed/proxy/httpserver/handler_v1.go:47-60](), [internal/distributed/proxy/httpserver/handler_v2.go:68-69]()

---

## API Operation Categories

The following table summarizes the primary operation categories exposed to clients:

| Category | Description | Key Code Symbols |
|----------|-------------|------------------|
| **DDL** | Database and Collection management | `CreateCollection`, `DropCollection`, `CreateDatabase` |
| **DML** | Data manipulation (Insert, Upsert, Delete) | `Insert`, `Upsert`, `Delete` |
| **DQL** | Data retrieval and search | `Search`, `Query`, `HybridSearch` |
| **Administrative** | System health and metadata | `CheckHealth`, `DescribeCollection`, `GetVersion` |

**Sources:** [internal/distributed/proxy/httpserver/constant.go:49-96](), [internal/distributed/proxy/httpserver/handler_v2.go:124-147]()

---

