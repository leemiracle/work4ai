<!-- source: DeepWiki mcp.deepwiki.com · repo trustgraph-ai/trustgraph · page 3 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tech-specs/architecture-principles.md](docs/tech-specs/architecture-principles.md)
- [docs/tech-specs/mcp-tool-arguments.md](docs/tech-specs/mcp-tool-arguments.md)
- [docs/tech-specs/more-config-cli.md](docs/tech-specs/more-config-cli.md)
- [docs/tech-specs/schema-refactoring-proposal.md](docs/tech-specs/schema-refactoring-proposal.md)
- [docs/tech-specs/structured-data-schemas.md](docs/tech-specs/structured-data-schemas.md)
- [docs/tech-specs/structured-data.md](docs/tech-specs/structured-data.md)
- [tests/integration/test_config_cli_integration.py](tests/integration/test_config_cli_integration.py)
- [trustgraph-base/trustgraph/base/async_processor.py](trustgraph-base/trustgraph/base/async_processor.py)
- [trustgraph-base/trustgraph/base/backend.py](trustgraph-base/trustgraph/base/backend.py)
- [trustgraph-base/trustgraph/base/consumer_spec.py](trustgraph-base/trustgraph/base/consumer_spec.py)
- [trustgraph-base/trustgraph/base/producer_spec.py](trustgraph-base/trustgraph/base/producer_spec.py)
- [trustgraph-base/trustgraph/schema/core/topic.py](trustgraph-base/trustgraph/schema/core/topic.py)
- [trustgraph-base/trustgraph/schema/services/config.py](trustgraph-base/trustgraph/schema/services/config.py)
- [trustgraph-flow/trustgraph/config/service/config.py](trustgraph-flow/trustgraph/config/service/config.py)
- [trustgraph-flow/trustgraph/tables/config.py](trustgraph-flow/trustgraph/tables/config.py)
- [trustgraph-flow/trustgraph/tables/library.py](trustgraph-flow/trustgraph/tables/library.py)

</details>



TrustGraph implements an event-driven microservices architecture where a message bus (typically **Apache Pulsar**) serves as the central fabric connecting all components. The system is organized into distinct layers: client interfaces, gateway/orchestration, message bus, processing services, and multi-model storage backends. Each layer is independently scalable and uses well-defined interfaces for interaction.

This page provides a high-level overview of TrustGraph's layered architecture and core design patterns. As a parent page, this section introduces high-level concepts and links to detailed child pages for each subsystem:
- Layer composition and component relationships: [System Components](#3.1)
- Message bus backends, topic naming, and patterns: [Message Bus Architecture](#3.2)
- Document ingestion through storage pipeline: [Data Flow Pipeline](#3.3)
- Per-request isolation and collection-based partitioning: [Multi-Tenancy & Collections](#3.4)
- Base classes for service implementation: [Processor Base Classes](#3.5)
- Schemas and message translators: [Schemas & Message Translators](#3.6)

Sources: [trustgraph-base/trustgraph/base/async_processor.py:30-75]()

---

## Architectural Principles

TrustGraph's architecture is founded on several core principles that enable scalability, extensibility, and maintainability:

| Principle | Description |
| :--- | :--- |
| **Event-Driven Communication** | Services communicate via a pub/sub backend, avoiding direct service-to-service calls. This pattern enables loose coupling and asynchronous event handling. [trustgraph-base/trustgraph/base/async_processor.py:141-161]() |
| **Broker Agnosticism** | The system uses a generic async pub/sub backend abstraction to support different brokers (Pulsar, RabbitMQ, Kafka). This is implemented by the factory function `get_async_pubsub`, allowing runtime backend selection. [trustgraph-base/trustgraph/base/async_processor.py:36-37](), [trustgraph-base/trustgraph/base/backend.py:116-216]() |
| **Stateless Processing** | Processors are designed as stateless services where all necessary context is passed via messages or queried on-demand from storage components. This improves scalability and fault tolerance. [trustgraph-base/trustgraph/base/async_processor.py:30-75]() |
| **Asynchronous Concurrency** | Each processor manages concurrency through dedicated `ReceiverPool` and `SenderPool` components to handle multiple incoming and outgoing messages concurrently. [trustgraph-base/trustgraph/base/async_processor.py:49-60](), [trustgraph-base/trustgraph/base/consumer_spec.py:7-35](), [trustgraph-base/trustgraph/base/producer_spec.py:7-22]() |
| **Multi-Tenancy and Isolation** | The architecture enforces isolation boundaries using Workspaces and Collections, enforced structurally across messaging, storage, and API gateway layers ensuring no shared mutable state across tenants. [trustgraph-flow/trustgraph/config/service/config.py:12-15]() |

Sources: [trustgraph-base/trustgraph/base/async_processor.py:36-75](), [trustgraph-base/trustgraph/base/backend.py:116-216]()

---

## System Topology

The diagram below captures the main components of TrustGraph, their interaction layers, and communication flows. It reflects how code entity names and infrastructure components correspond to conceptual system elements.

### High-Level Component Interaction
```mermaid
graph TB
    subgraph ExternalInterfaces ["ExternalInterfaces"]
        CLI["CLI Tools tg-load-knowledge tg-invoke-agent"]
        Workbench["Workbench UI Port 8888"]
    end
    
    subgraph GatewayLayer ["GatewayLayer"]
        ApiGateway["api-gateway trustgraph.gateway"]
    end
    
    subgraph MessageBus ["MessageBus"]
        Backend["AsyncPubSubBackend Pulsar / RabbitMQ / Kafka"]
        Topics["Topic Schemas config_push_queue config_request_queue"]
    end
    
    subgraph CoreServices ["CoreServices"]
        ConfigSvc["config-svc trustgraph.config.service"]
        Librarian["librarian trustgraph.tables.library"]
    end
    
    subgraph ProcessingPipeline ["ProcessingPipeline"]
        Proc["AsyncProcessor trustgraph.base.async_processor"]
        ConsumerSpec["ConsumerSpec trustgraph.base.consumer_spec"]
        ProducerSpec["ProducerSpec trustgraph.base.producer_spec"]
    end
    
    subgraph StorageLayer ["StorageLayer"]
        ConfigStore["ConfigTableStore trustgraph.tables.config"]
        LibraryStore["LibraryTableStore trustgraph.tables.library"]
    end
    
    CLI --> ApiGateway
    Workbench --> ApiGateway
    ApiGateway <--> Backend
    
    Backend <--> ConfigSvc
    Backend <--> Librarian
    
    Backend <--> Proc
    Proc --> ConsumerSpec
    Proc --> ProducerSpec
    
    ConfigSvc --> ConfigStore
    Librarian --> LibraryStore
```
Sources: [trustgraph-base/trustgraph/base/async_processor.py:30-75](), [trustgraph-base/trustgraph/base/consumer_spec.py:7-35](), [trustgraph-flow/trustgraph/config/service/config.py:18-27]()

---

## Layered Architecture Overview

TrustGraph separates responsibilities across clearly defined operational layers. For full sub-component specifications, consult [System Components](#3.1).

| Layer | Components | Responsibility |
| :--- | :--- | :--- |
| **Client Interfaces** | `trustgraph-cli` | Command-line utilities responsible for data ingestion, flow execution, agent invocation, and configuration management. |
| **Gateway Layer** | `api-gateway` | Provides REST and WebSocket endpoints that act as entry points into TrustGraph, dispatching requests onto the internal message bus. |
| **Message Bus Layer** | `PubSubBackend` and implementations | Abstracts the asynchronous messaging substrate using Pulsar by default, with full support for RabbitMQ and Kafka as alternatives. [trustgraph-base/trustgraph/base/async_processor.py:36-37](), [trustgraph-base/trustgraph/base/backend.py:116-216]() |
| **Processing Layer** | `AsyncProcessor`, `ConsumerSpec`, `ProducerSpec` | These base classes and helpers provide structured async message consumption with concurrency and flow-based processing. Used for most business logic services. [trustgraph-base/trustgraph/base/async_processor.py:30-75](), [trustgraph-base/trustgraph/base/consumer_spec.py:7-35]() |
| **Storage Layer** | `ConfigTableStore`, `LibraryTableStore`, database drivers | Multi-model backend layer supporting configuration, document metadata, graph triples, vector embeddings, and retrieval mechanisms. [trustgraph-flow/trustgraph/tables/config.py:18-55](), [trustgraph-flow/trustgraph/tables/library.py:38-75]() |

Sources: [trustgraph-base/trustgraph/base/async_processor.py:30-75](), [trustgraph-base/trustgraph/base/backend.py:116-216]()

---

## Core Design Patterns

### Message Backend Abstraction
TrustGraph decouples the messaging backend from the processing logic via the `PubSubBackend` protocol interface, which instantiates Pulsar, RabbitMQ, or Kafka backends depending on runtime configuration. For detailed transport semantics, see [Message Bus Architecture](#3.2).

### Request-Response over Pub/Sub
Request-response messaging is implemented as a pattern over asynchronous pub/sub topics using `RequestResponseClient`, which handles correlation between request and response messages with timeout support.

### ReceiverPool and SenderPool for Concurrency
To manage concurrency, message consumption and publishing are handled by `ReceiverPool` and `SenderPool` respectively, ensuring backpressure control and efficient coroutine task distribution.

### Flow-Based Processing and Specifications
TrustGraph uses `ConsumerSpec` and `ProducerSpec` abstractions to declaratively define message consumers and producers for flow-based processors. For detailed processor semantics, see [Processor Base Classes](#3.5).

Sources: [trustgraph-base/trustgraph/base/async_processor.py:36-60](), [trustgraph-base/trustgraph/base/backend.py:116-216]()

---

## Bridging Natural Language Concepts to Code Entities

These diagrams highlight the correspondence between high-level domain concepts and the specific code classes or services implementing them, making it easier to navigate the codebase.

### Messaging and Processing Components Mapping
```mermaid
graph TD
    subgraph CodeEntities ["CodeEntities"]
        APSB["PubSubBackend trustgraph.base.backend"]
        AP["AsyncProcessor trustgraph.base.async_processor"]
        CPS["ConsumerSpec trustgraph.base.consumer_spec"]
        PPS["ProducerSpec trustgraph.base.producer_spec"]
    end

    subgraph ConceptualDomain ["ConceptualDomain"]
        MB["Message Bus / Broker"]
        PL["Processor Logic"]
        WP["Work Pool Handlers"]
        OM["Outgoing Message Dispatch"]
    end

    MB --- APSB
    PL --- AP
    WP --- CPS
    OM --- PPS
```
Sources: [trustgraph-base/trustgraph/base/async_processor.py:30-75](), [trustgraph-base/trustgraph/base/consumer_spec.py:7-35]()

### Storage and Configuration Services Mapping
```mermaid
graph LR
    subgraph StorageCodeEntities ["StorageCodeEntities"]
        CTS["ConfigTableStore trustgraph.tables.config"]
        LTS["LibraryTableStore trustgraph.tables.library"]
        CFG["Configuration trustgraph.config.service.config"]
    end

    subgraph KnowledgeConcepts ["KnowledgeConcepts"]
        CSTORE["Configuration Storage Cassandra"]
        LSTORE["Library Document Metadata Storage"]
        CSVC["Configuration Service Management"]
    end

    CSTORE --- CTS
    LSTORE --- LTS
    CSVC --- CFG
```
Sources: [trustgraph-flow/trustgraph/tables/config.py:18-55](), [trustgraph-flow/trustgraph/tables/library.py:38-75](), [trustgraph-flow/trustgraph/config/service/config.py:16-27]()

---

## Summary

TrustGraph’s architecture is a layered, decoupled system structured around asynchronous communication channels provided by broker-agnostic pub/sub backends. Core design patterns such as request-response messaging over pub/sub, stateless concurrent processing, and holonic knowledge organization underpin its scalability and flexibility.

For detailed architectural subsystems, please refer to the linked child pages:
- [System Components](#3.1)
- [Message Bus Architecture](#3.2)
- [Data Flow Pipeline](#3.3)
- [Multi-Tenancy & Collections](#3.4)
- [Processor Base Classes](#3.5)
- [Schemas & Message Translators](#3.6)

Sources: [trustgraph-base/trustgraph/base/async_processor.py:30-210]()

---

