<!-- source: DeepWiki mcp.deepwiki.com · repo qdrant/qdrant · page 9 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/config.yaml](config/config.yaml)
- [docs/redoc/master/openapi.json](docs/redoc/master/openapi.json)
- [lib/api/src/grpc/proto/collections.proto](lib/api/src/grpc/proto/collections.proto)
- [lib/api/src/grpc/qdrant.rs](lib/api/src/grpc/qdrant.rs)
- [lib/collection/src/common/snapshots_manager.rs](lib/collection/src/common/snapshots_manager.rs)
- [lib/common/common/src/flags.rs](lib/common/common/src/flags.rs)
- [lib/segment/src/data_types/collection_defaults.rs](lib/segment/src/data_types/collection_defaults.rs)
- [lib/storage/src/content_manager/collection_meta_ops.rs](lib/storage/src/content_manager/collection_meta_ops.rs)
- [lib/storage/src/content_manager/consensus_state_machine/mod.rs](lib/storage/src/content_manager/consensus_state_machine/mod.rs)
- [lib/storage/src/content_manager/toc/collection_meta_ops.rs](lib/storage/src/content_manager/toc/collection_meta_ops.rs)
- [lib/storage/src/content_manager/toc/mod.rs](lib/storage/src/content_manager/toc/mod.rs)
- [lib/storage/src/dispatcher.rs](lib/storage/src/dispatcher.rs)

</details>



This document provides a high-level overview of Qdrant's external API interfaces, supporting both REST and gRPC protocols. It outlines the architectural relationship between client requests and internal dispatchers, and introduces the core endpoints, services, and data structures.

For deep technical details, endpoint listings, service definitions, and conversion rules, refer to the child pages:
- [REST API Endpoints](#9.1)
- [gRPC API Services](#9.2)
- [Data Types and Conversions](#9.3)

## API Architecture Overview

Qdrant exposes two parallel API interfaces: a REST API powered by Actix Web and a gRPC API powered by Tonic. Both interfaces translate client requests into internal operations handled by the `Dispatcher` and `TableOfContent` components.

Title: API Layer to Code Entity Mapping
```mermaid
graph TB
    subgraph "Client Interfaces"
        REST_CLIENT["REST Client<br/>(HTTP/JSON)"]
        GRPC_CLIENT["gRPC Client<br/>(Protocol Buffers)"]
    end
    
    subgraph "API Layer - src/actix/"
        ACTIX["Actix Web Server<br/>Port 6333"]
        REST_HANDLERS["REST Handlers<br/>collections_api.rs<br/>points_api.rs<br/>cluster_api.rs"]
    end
    
    subgraph "API Layer - lib/api/"
        TONIC["Tonic gRPC Server<br/>Port 6334"]
        GRPC_SERVICES["gRPC Services<br/>PointsService<br/>CollectionsService<br/>SnapshotsService"]
        CONVERSIONS["conversions.rs<br/>gRPC ↔ Internal Types"]
    end
    
    subgraph "Service Layer - lib/storage/"
        DISPATCHER["Dispatcher<br/>dispatcher.rs"]
        TOC["TableOfContent<br/>Collection Manager"]
    end
    
    REST_CLIENT --> ACTIX
    GRPC_CLIENT --> TONIC
    
    ACTIX --> REST_HANDLERS
    TONIC --> GRPC_SERVICES
    
    REST_HANDLERS --> DISPATCHER
    GRPC_SERVICES --> CONVERSIONS
    CONVERSIONS --> DISPATCHER
    
    DISPATCHER --> TOC
```

**Sources:** [lib/api/src/grpc/conversions.rs:1-60](), [lib/storage/src/dispatcher.rs:25-54](), [docs/redoc/master/openapi.json:1-100]()

---

## 9.1 REST API Endpoints

The REST API provides HTTP/JSON endpoints for collection management, point CRUD, vector search, cluster administration, snapshots, and telemetry. The OpenAPI specification is automatically generated and maintained within the codebase.

For a comprehensive list of all routes, parameters, request bodies, response schemas, and details on the OpenAPI schema generation pipeline in `openapi/` and `tools/schema2openapi`, see [REST API Endpoints](#9.1).

**Sources:** [docs/redoc/master/openapi.json:1-222]()

---

## 9.2 gRPC API Services

The gRPC API provides high-performance, strongly-typed remote procedure calls over HTTP/2 using Protocol Buffers. It includes public services for client interactions as well as internal cluster communication services.

For detailed documentation on the gRPC services (`Collections`, `Points`, `Snapshots`, internal Raft service, and internal collections service), see [gRPC API Services](#9.2).

**Sources:** [lib/api/src/grpc/proto/collections.proto:1-159](), [lib/api/src/grpc/proto/points.proto:1-230]()

---

## 9.3 Data Types and Conversions

Qdrant uses strict data validation and type mapping to convert external representations (JSON objects or protobuf messages) into internal structures (`ExtendedPointId`, `Filter`, `VectorInternal`, etc.). 

Title: PointId Natural Language to Code Mapping
```mermaid
graph LR
    subgraph "External Representations"
        REST_NUM["REST: JSON number<br/>example: 42"]
        REST_UUID["REST: JSON string<br/>example: '550e8400-...'"]
        GRPC_NUM["gRPC: PointId.num<br/>uint64"]
        GRPC_UUID["gRPC: PointId.uuid<br/>string"]
    end
    
    subgraph "Internal Type [lib/segment/src/types.rs]"
        EXTENDED["ExtendedPointId<br/>(enum)"]
        NUMID["NumId(u64)"]
        UUIDID["Uuid(Uuid)"]
    end
    
    REST_NUM --> EXTENDED
    REST_UUID --> EXTENDED
    GRPC_NUM --> EXTENDED
    GRPC_UUID --> EXTENDED
    
    EXTENDED --> NUMID
    EXTENDED --> UUIDID
```

For a full reference on API data types, validation rules, and conversion functions between external and internal representations, see [Data Types and Conversions](#9.3).

**Sources:** [lib/segment/src/types.rs:163-182](), [lib/api/src/grpc/qdrant.rs:99-116]()

---

