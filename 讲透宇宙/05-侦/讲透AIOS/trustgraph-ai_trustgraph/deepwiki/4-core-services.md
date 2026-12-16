<!-- source: DeepWiki mcp.deepwiki.com · repo trustgraph-ai/trustgraph · page 4 Core Services · fetched 2026-11-16 -->

# Core Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/unit/test_gateway/test_dispatch_manager.py](tests/unit/test_gateway/test_dispatch_manager.py)
- [trustgraph-base/trustgraph/base/__init__.py](trustgraph-base/trustgraph/base/__init__.py)
- [trustgraph-base/trustgraph/base/audit_publisher.py](trustgraph-base/trustgraph/base/audit_publisher.py)
- [trustgraph-base/trustgraph/base/request_response_spec.py](trustgraph-base/trustgraph/base/request_response_spec.py)
- [trustgraph-base/trustgraph/base/sparql_client.py](trustgraph-base/trustgraph/base/sparql_client.py)
- [trustgraph-base/trustgraph/schema/services/__init__.py](trustgraph-base/trustgraph/schema/services/__init__.py)
- [trustgraph-base/trustgraph/schema/services/passthrough.py](trustgraph-base/trustgraph/schema/services/passthrough.py)
- [trustgraph-flow/trustgraph/config/service/service.py](trustgraph-flow/trustgraph/config/service/service.py)
- [trustgraph-flow/trustgraph/gateway/dispatch/manager.py](trustgraph-flow/trustgraph/gateway/dispatch/manager.py)
- [trustgraph-flow/trustgraph/gateway/dispatch/passthrough.py](trustgraph-flow/trustgraph/gateway/dispatch/passthrough.py)
- [trustgraph-flow/trustgraph/gateway/service.py](trustgraph-flow/trustgraph/gateway/service.py)
- [trustgraph-flow/trustgraph/iam/service/service.py](trustgraph-flow/trustgraph/iam/service/service.py)
- [trustgraph-flow/trustgraph/rev_gateway/service.py](trustgraph-flow/trustgraph/rev_gateway/service.py)

</details>



## Purpose and Scope

This document details TrustGraph's core infrastructure services—the coordination and management layer that orchestrates the platform. These services form the control plane, handling system configuration, workflow management, API access, and knowledge graph lifecycle operations. Unlike processing services that transform data (covered in [Data Ingestion & Processing](#5)), core services manage the state and communication of the entire system.

For details on specific services, see the following child pages:
- **API Gateway**: [API Gateway](#4.1) — HTTP/WebSocket entry point and request dispatching via `DispatcherManager` (`trustgraph.gateway.dispatch.manager.DispatcherManager`) and `Api` (`trustgraph.gateway.service.Api`) [trustgraph-flow/trustgraph/gateway/service.py:41-139]()
- **Configuration Service**: [Configuration Service](#4.2) — Centralized state storage, `ConfigPush` distribution, and workspace-scoped operations via `Processor` (`trustgraph.config.service.service.Processor`) [trustgraph-flow/trustgraph/config/service/service.py:62-124]()
- **Flow Management**: [Flow Management](#4.3) — Workflow blueprints, parameter resolution, and flow lifecycle via `Processor` (`trustgraph.flow.service.service.Processor`) [trustgraph-flow/trustgraph/flow/service/service.py:134-177]()
- **Knowledge Graph Manager**: [Knowledge Graph Manager](#4.4) — Management of Context Cores and integration with flows via `Processor` (`trustgraph.storage.knowledge.store.Processor`) [trustgraph-flow/trustgraph/storage/knowledge/store.py:19-64]()
- **Librarian Service**: [Librarian Service](#4.5) — Document metadata management, processing metadata, and chunked uploads. For details, see [Librarian Service](#4.5).
- **Identity & Access Management**: [Identity & Access Management](#4.6) — Authentication, API keys, JWT tokens, and role-based access control via `Processor` (`trustgraph.iam.service.service.Processor`) [trustgraph-flow/trustgraph/iam/service/service.py:42-173]()
- **Bootstrap Service**: [Bootstrap Service](#4.7) — Pluggable framework for one-time system initialization, Pulsar topology, and workspace setup via `Processor` (`trustgraph.bootstrap.bootstrapper.service.Processor`) [trustgraph-flow/trustgraph/bootstrap/bootstrapper/service.py:103-161]()
- **Audit & Metering**: [Audit & Metering](#4.8) — Audit event pipeline via `AuditPublisher` (`trustgraph.base.audit_publisher.AuditPublisher`) and token cost metering [trustgraph-base/trustgraph/base/audit_publisher.py:12-58]()

Sources: [trustgraph-flow/trustgraph/gateway/service.py:41-139](), [trustgraph-flow/trustgraph/config/service/service.py:62-124](), [trustgraph-flow/trustgraph/flow/service/service.py:134-177](), [trustgraph-flow/trustgraph/storage/knowledge/store.py:19-64](), [trustgraph-flow/trustgraph/iam/service/service.py:42-173](), [trustgraph-flow/trustgraph/bootstrap/bootstrapper/service.py:103-161](), [trustgraph-base/trustgraph/base/audit_publisher.py:12-58]()

---

## Core Services Architecture

Core services coordinate operations via an asynchronous message bus (backed by Apache Pulsar or an equivalent pub/sub backend) and an event-driven architecture. They expose APIs, manage authentication, store system configuration, and orchestrate AI workflows and knowledge graphs.

Title: Core Services Code Entity Topology
```mermaid
graph TB
    subgraph "External Access"
        HTTP["HTTP/WebSocket Client"]
        CLI["Command Line Interface"]
    end
    
    subgraph "Core Services Layer"
        ApiGateway["trustgraph.gateway.service.Api"]
        RevGateway["trustgraph.rev_gateway.service.ReverseGateway"]
        ConfigSvc["trustgraph.config.service.service.Processor"]
        FlowSvc["trustgraph.flow.service.service.Processor"]
        IAMSvc["trustgraph.iam.service.service.Processor"]
        LibrarianSvc["trustgraph.librarian.service.service.Processor"]
        Bootstrapper["trustgraph.bootstrap.bootstrapper.service.Processor"]
        AuditMetering["trustgraph.base.audit_publisher.AuditPublisher"]
    end
    
    subgraph "Message Bus & Auth"
        PubSub["trustgraph.base.pubsub"]
        AuthComp["trustgraph.gateway.auth.IamAuth"]
    end
    
    HTTP --> ApiGateway
    CLI --> ApiGateway
    
    ApiGateway --> PubSub
    RevGateway --> PubSub
    
    PubSub <--> ConfigSvc
    PubSub <--> FlowSvc
    PubSub <--> IAMSvc
    PubSub <--> LibrarianSvc
    PubSub <--> Bootstrapper
    PubSub <--> AuditMetering
    
    ApiGateway -- "authenticates via" --> AuthComp
    RevGateway -- "authenticates via" --> AuthComp
    AuthComp -- "queries" --> IAMSvc
```

Sources: [trustgraph-flow/trustgraph/gateway/service.py:41-139](), [trustgraph-flow/trustgraph/rev_gateway/service.py:28-80](), [trustgraph-flow/trustgraph/config/service/service.py:62-124](), [trustgraph-flow/trustgraph/flow/service/service.py:134-177](), [trustgraph-flow/trustgraph/iam/service/service.py:42-173](), [trustgraph-flow/trustgraph/bootstrap/bootstrapper/service.py:103-161](), [trustgraph-base/trustgraph/base/audit_publisher.py:12-58]()

---

## API Gateway & Dispatcher Management

The API Gateway (`api-gateway`) is implemented by `trustgraph.gateway.service.Api` and exposes HTTP/WebSocket endpoints on port 8888 [trustgraph-flow/trustgraph/gateway/service.py:39-43](). It translates external requests into asynchronous messaging operations on the pub/sub bus using a `DispatcherManager` [trustgraph-flow/trustgraph/gateway/service.py:118-125](). This manager routes requests and responses to core services such as IAM, configuration, flow, librarian, and knowledge management.

Authentication is handled by `IamAuth` collaborating with the IAM service [trustgraph-flow/trustgraph/gateway/service.py:68-71](). The gateway also integrates an audit middleware built via `make_audit_middleware` using `AuditPublisher` [trustgraph-flow/trustgraph/gateway/service.py:127-130](). For detailed architecture, see [API Gateway](#4.1).

Sources: [trustgraph-flow/trustgraph/gateway/service.py:41-139](), [trustgraph-flow/trustgraph/gateway/dispatch/manager.py:10-189]()

---

## High-Level Overview of Core Services

### API Gateway
- **Role**: Entry point for HTTP and WebSocket client traffic.
- **Key Class**: `trustgraph.gateway.service.Api` [trustgraph-flow/trustgraph/gateway/service.py:41]()
- **Mechanism**: Translates requests into asynchronous message dispatches via `DispatcherManager`. For details, see [API Gateway](#4.1).

### Configuration Service
- **Role**: Manages global and workspace-scoped configuration backed by Cassandra.
- **Key Class**: `trustgraph.config.service.service.Processor` [trustgraph-flow/trustgraph/config/service/service.py:62]()
- **Mechanism**: Publishes `ConfigPush` updates to per-workspace queues. For details, see [Configuration Service](#4.2).

### Flow Management
- **Role**: Oversees workflow blueprints, parameter resolution, and flow lifecycle.
- **Key Class**: `trustgraph.flow.service.service.Processor` [trustgraph-flow/trustgraph/flow/service/service.py:134]()
- **Mechanism**: Coordinates execution topologies over asynchronous message channels. For details, see [Flow Management](#4.3).

### Knowledge Graph Manager
- **Role**: Manages Context Core lifecycle and knowledge graph persistence tables.
- **Key Class**: `trustgraph.storage.knowledge.store.Processor` [trustgraph-flow/trustgraph/storage/knowledge/store.py:19]()
- **Mechanism**: Handles loading and unloading of portable knowledge bundles. For details, see [Knowledge Graph Manager](#4.4).

### Librarian Service
- **Role**: Document library management, `DocumentMetadata`, and chunked uploads.
- **Mechanism**: Interfaces with blob storage (`BlobStore`) for document ingestion pipelines. For details, see [Librarian Service](#4.5).

### Identity & Access Management (IAM)
- **Role**: Manages user accounts, API keys, JWT tokens, and role-based access control.
- **Key Class**: `trustgraph.iam.service.service.Processor` [trustgraph-flow/trustgraph/iam/service/service.py:42]()
- **Mechanism**: Enforces bootstrap authorization modes and Cassandra-backed persistence. For details, see [Identity & Access Management](#4.6).

### Bootstrap Service
- **Role**: Pluggable framework for one-time system initialization and topology setup.
- **Key Class**: `trustgraph.bootstrap.bootstrapper.service.Processor` [trustgraph-flow/trustgraph/bootstrap/bootstrapper/service.py:103]()
- **Mechanism**: Seeds initial workspaces, collections, and default flows. For details, see [Bootstrap Service](#4.7).

### Audit & Metering
- **Role**: Publishes security and operation audit logs.
- **Key Class**: `trustgraph.base.audit_publisher.AuditPublisher` [trustgraph-base/trustgraph/base/audit_publisher.py:12]()
- **Mechanism**: Emits `AuditEvent` payloads asynchronously to the audit queue [trustgraph-base/trustgraph/base/audit_publisher.py:42-50](). For details, see [Audit & Metering](#4.8).

Sources: [trustgraph-flow/trustgraph/gateway/service.py:41-138](), [trustgraph-flow/trustgraph/config/service/service.py:62-124](), [trustgraph-flow/trustgraph/flow/service/service.py:134-177](), [trustgraph-flow/trustgraph/storage/knowledge/store.py:19-64](), [trustgraph-flow/trustgraph/iam/service/service.py:42-173](), [trustgraph-flow/trustgraph/bootstrap/bootstrapper/service.py:103-161](), [trustgraph-base/trustgraph/base/audit_publisher.py:12-58]()

---

## Service Communication Pattern: Request Dispatch

TrustGraph core services communicate primarily via asynchronous request/response messaging patterns. Below is a sequence diagram illustrating how requests traverse from the client through `trustgraph.gateway.service.Api` and `DispatcherManager` to target core services.

Title: Request Dispatch Sequence
```mermaid
sequenceDiagram
    participant Client as "HTTP Client"
    participant Api as "trustgraph.gateway.service.Api"
    participant Auth as "trustgraph.gateway.auth.IamAuth"
    participant Dispatcher as "trustgraph.gateway.dispatch.manager.DispatcherManager"
    participant PubSub as "trustgraph.base.pubsub"
    participant Service as "AsyncProcessor"

    Client->>Api: "Send HTTP Request"
    Api->>Auth: "Validate Credentials"
    Auth-->>Api: "Identity Validated"
    Api->>Dispatcher: "Dispatch Request"
    Dispatcher->>PubSub: "Publish to Request Queue"
    PubSub->>Service: "Deliver Message"
    Service->>Service: "Execute Operation"
    Service->>PubSub: "Publish to Response Queue"
    PubSub->>Dispatcher: "Receive Response"
    Dispatcher->>Api: "Return Response Data"
    Api->>Client: "HTTP Response"
```

Sources: [trustgraph-flow/trustgraph/gateway/service.py:118-138](), [trustgraph-flow/trustgraph/gateway/auth.py:50-73](), [trustgraph-base/trustgraph/base/request_response_spec.py:15-86]()

---

## Summary

TrustGraph's core services establish the foundational control plane for secure, multi-tenant AI workflow orchestration. By combining a robust API gateway, centralized configuration management, dynamic flow coordination, and strict identity verification, the platform ensures decoupled yet cohesive operations across all subsystems. Detailed subsystem specifications are maintained in the respective child pages linked above.

---

