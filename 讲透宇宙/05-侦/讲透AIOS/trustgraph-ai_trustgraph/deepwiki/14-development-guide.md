<!-- source: DeepWiki mcp.deepwiki.com · repo trustgraph-ai/trustgraph · page 14 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEVELOPER_GUIDE.md](DEVELOPER_GUIDE.md)

</details>



This page is the top-level reference for developers who want to **extend, modify, or contribute to** TrustGraph. It covers the repository structure, local build process, release management workflow, and the major extension points in the codebase.

For detailed guides on specific extension topics, see the child pages:

- **Module Structure** — Explain the `trustgraph-*` package naming convention, module boundaries, and inter-package dependencies. For details, see [Module Structure](#14.1).
- **Creating Processors** — Guide for implementing custom processors: inheriting from `AsyncProcessor`/`FlowProcessor`, registering `ConsumerSpec`/`ProducerSpec`/`ParameterSpec`, and handling messages. For details, see [Creating Processors](#14.2).
- **Adding LLM Providers** — Guide for adding new LLM providers: extending `LlmService`, implementing `generate_content`/`generate_content_stream`, and handling provider-specific APIs. For details, see [Adding LLM Providers](#14.3).
- **Adding Storage Backends** — Guide for adding new storage backends: implementing `TriplesStoreService` or vector query services, collection management, and indexing strategies. For details, see [Adding Storage Backends](#14.4).
- **Testing Strategy** — Explain unit tests (`test_agent/`, `test_retrieval/`), integration tests, contract tests (translator completion flags), and test utilities. For details, see [Testing Strategy](#14.5).

---

## Repository Layout

TrustGraph is a mono-repo organized around Python packages, container definitions, and deployment templates.

**Top-Level Directories**

| Directory                | Contents                                                       |
|--------------------------|----------------------------------------------------------------|
| `trustgraph-base/`       | Core framework: base classes, message bus abstractions, schema definitions |
| `trustgraph-flow/`       | All processing services (LLM, embedding, RAG, KG extraction, chunkers, etc.) |
| `trustgraph-cli/`        | CLI tools (`tg-*` commands) and Python API client              |
| `trustgraph-bedrock/`    | AWS Bedrock LLM integration                                    |
| `trustgraph-vertexai/`   | GCP Vertex AI LLM integration                                  |
| `trustgraph-embeddings-hf/` | HuggingFace embedding service                                 |
| `trustgraph-ocr/`        | OCR document ingestion                                         |

Sources: [DEVELOPER_GUIDE.md:1-78]()

---

## Architecture at a Glance

TrustGraph implements every capability as a message bus-driven processing service built on shared base classes in `trustgraph-base`.

### Extension Point Map

```mermaid
flowchart TB
    subgraph "trustgraph-base"
        AP["AsyncProcessor"]
        WP["WorkspaceProcessor"]
        FP["FlowProcessor"]
        SPEC["ConsumerSpec"]
    end

    subgraph "trustgraph-flow"
        IAM["trustgraph.iam.service.Processor"]
        CHUNK["trustgraph.chunking.recursive.Processor"]
        KGE["trustgraph.extract.kg.agent.Processor"]
        RAG["trustgraph.retrieval.graph_rag.Processor"]
    end

    subgraph "Infrastructure Classes"
        PUB["get_async_pubsub"]
        RRC["RequestResponseClient"]
        MET["ProcessorMetrics"]
        RP["ReceiverPool"]
        SP["SenderPool"]
    end

    AP -->|"uses"| RP
    AP -->|"uses"| SP
    WP -->|"inherits"| AP
    FP -->|"inherits"| WP
    IAM --> AP
    CHUNK & KGE & RAG --> FP
    AP -->|"uses"| PUB
    AP -->|"manages"| RRC
    AP -->|"records"| MET
    FP -->|"wired via"| SPEC
```

Sources: [trustgraph-base/trustgraph/base/async_processor.py:30-60](), [trustgraph-base/trustgraph/base/receiver_pool.py:45-55](), [trustgraph-base/trustgraph/base/sender_pool.py:1-10]()

---

## Core Development Patterns

Every processing service in TrustGraph follows this pattern:

1. **Subclassing**  
   Implement your processor by subclassing `AsyncProcessor` for standalone services or `FlowProcessor` for flow-hosted processors, both defined in `trustgraph-base` [trustgraph-base/trustgraph/base/async_processor.py:30-30]().

2. **Registering I/O Specifications**  
   Declare your message consumers and producers with `ConsumerSpec` and `ProducerSpec`. Register these specs typically inside your processor's `__init__` method [trustgraph-base/trustgraph/base/tool_service.py:34-49]().

3. **Implementing Handlers**  
   Define async handlers like `on_request` or `on_message` to process incoming messages and produce outputs [trustgraph-base/trustgraph/base/tool_service.py:56-56]().

### Service Lifecycle and Message Flow

```mermaid
sequenceDiagram
    participant "Entry" as Entry
    participant "AsyncProcessor" as AP
    participant "ReceiverPool" as RP
    participant "SenderPool" as SP
    participant "RequestResponseClient" as RRC

    Entry ->> AP: "__init__(**params)"
    AP ->> RP: "ReceiverPool(backend, concurrency)"
    AP ->> SP: "SenderPool(backend)"
    Entry ->> AP: "start()"
    AP ->> RP: "start()"
    AP ->> SP: "start()"
    AP ->> RRC: "_create_config_client()"
    Note over AP, RRC: On ConfigPush
    RP ->> AP: "config_notify_handler(message)"
    AP ->> AP: "fetch_and_apply_config()"
```

Sources: [trustgraph-base/trustgraph/base/async_processor.py:32-60](), [trustgraph-base/trustgraph/base/async_processor.py:143-163](), [trustgraph-base/trustgraph/base/async_processor.py:86-94]()

---

## Local Build and Development Tools

Developers working on TrustGraph typically use the local build process described below.

### 1. Set the Version

Edit the `VERSION` variable in the `Makefile` to avoid conflicts with existing public versions. You can use `0.0.0` for local builds [DEVELOPER_GUIDE.md:43-49]().

### 2. Build Containers

Run the default build target to compile all container images:

```bash
make
```

This command uses the Containerfile definitions for all TrustGraph images [DEVELOPER_GUIDE.md:58-61]().

### 3. Generate Deployment Templates (Optional)

If you changed deployment templates or version, regenerate `deploy.zip` templates:

```bash
templates/generate-all deploy.zip V.V.V
```

Replace `V.V.V` with your version [DEVELOPER_GUIDE.md:50-56]().

### 4. Build Python Packages (Optional)

If changes affect schemas or CLI commands, rebuild packages:

```bash
make packages
```

Packages will be output to `dist/`, which you can install into a Python environment like a `venv` [DEVELOPER_GUIDE.md:65-76]().

---

## Request/Response Messaging Pattern

Some services provide synchronous API request/response behavior built on the asynchronous message bus using `RequestResponseClient`.

### Request/Response Architecture

```mermaid
graph TD
    subgraph "RequestingProcessor"
        RRC["RequestResponseClient"]
        SPReq["SenderPool"]
        RPResp["ReceiverPool"]
    end
    
    subgraph "MessageBus"
        RT["RequestTopic"]
        RespT["ResponseTopic"]
    end

    subgraph "TargetProcessor"
        H["Handler"]
        SPResp["SenderPool"]
    end

    RRC --> SPReq
    RPResp --> RRC
    SPReq --> RT
    RT --> H
    H --> SPResp
    SPResp --> RespT
    RespT --> RPResp
```

Sources: [trustgraph-base/trustgraph/base/async_processor.py:86-94](), [trustgraph-base/trustgraph/base/receiver_pool.py:45-62](), [trustgraph-base/trustgraph/base/sender_pool.py:64-79]()

---

## Release Process

Key steps to perform a public release:

| Step                    | Command / Action                                                                                  | Source                         |
|-------------------------|-------------------------------------------------------------------------------------------------|--------------------------------|
| Tag the commit          | `git tag -a v1.2.3 -m ''` then `git push --tags`                                                | [DEVELOPER_GUIDE.md:10-15]()   |
| Generate deployment zip | `templates/generate-all deploy.zip 1.2.3`                                                       | [DEVELOPER_GUIDE.md:17-21]()   |
| Create GitHub release   | Use GitHub UI → Code → Tags → Create Release → Upload `deploy.zip`                              | [DEVELOPER_GUIDE.md:23-29]()   |
| Publish Python packages | `make packages` then `make pypi-upload`                                                         | [DEVELOPER_GUIDE.md:31-34]()   |
| Publish container images| `make` then `make push`                                                                          | [DEVELOPER_GUIDE.md:36-39]()   |

Sources: [DEVELOPER_GUIDE.md:4-39]()

---

## Key Abstractions for Developers

| Objective              | Base Class / Service              | Package             |
|------------------------|---------------------------------|---------------------|
| Generic processing      | `FlowProcessor`                 | `trustgraph-base`   |
| LLM provider integration | `LlmService`                   | `trustgraph-base`   |
| Embedding service      | `EmbeddingsService`             | `trustgraph-base`   |
| Graph storage writer    | `TriplesStoreService`           | `trustgraph-base`   |
| Triple query service    | `TriplesQueryService`           | `trustgraph-base`   |
| Vector query service    | `DocumentEmbeddingsQueryService`, `GraphEmbeddingsQueryService` | `trustgraph-base` |
| Agent tool service      | `ToolService`                   | `trustgraph-base`   |

**Observability Integration**  
Prometheus metrics capture service runtime parameters via `ProcessorMetrics` initialized in `AsyncProcessor`.

### Observability Metrics Architecture

```mermaid
flowchart LR
    subgraph "MetricsClasses"
        CM["ConsumerMetrics"]
        PM["ProducerMetrics"]
        PrM["ProcessorMetrics"]
    end
    
    subgraph "Instrumentation"
        RP["ReceiverPool"]
        SP["SenderPool"]
    end

    RP -->|"uses"| CM
    SP -->|"uses"| PM
    PrM -->|"tracks"| AP["AsyncProcessor"]
```

Sources: [trustgraph-base/trustgraph/base/metrics.py:1-203](), [trustgraph-base/trustgraph/base/async_processor.py:40-45](), [trustgraph-base/trustgraph/base/receiver_pool.py:152-160](), [trustgraph-base/trustgraph/base/sender_pool.py:141-153]()

---

## Bridging Concepts: Natural Language & Code Entity Spaces

The natural language annotations and system names in the documentation map directly to code entities, making development intuitive.

### 1. From "Processors" to Code Entities

```mermaid
flowchart TD
    NLP["Natural Language Concept: Processor"] -->|implemented as| Code["FlowProcessor / AsyncProcessor"]
    Code -->|register specs| Spec["ConsumerSpec / ProducerSpec"]
    Code -->|receive messages via| RP["ReceiverPool"]
    Code -->|send messages via| SP["SenderPool"]
    RP -->|runs handlers| Handler["on_request / on_message methods"]
```

### 2. From "LLM Provider" to Code Entities

```mermaid
flowchart LR
    NLP["Natural Language: LLM Provider"] -->|base class| LLM["LlmService"]
    LLM -->|implements| Gen["generate_content / generate_content_stream"]
    Gen -->|uses| API["Provider-specific API calls"]
    LLM -->|registered in| Flow["FlowProcessor subclasses"]
```

Sources: [trustgraph-base/trustgraph/base/async_processor.py:30-60](), [trustgraph-base/trustgraph/base/tool_service.py:34-49]()

---

## Next Steps

| Task                                      | Page                      |
|-------------------------------------------|---------------------------|
| Set up a local dev environment and understand the mono-repo structure | [Module Structure](#14.1) |
| Implement a new processing service from scratch | [Creating Processors](#14.2) |
| Integrate a new LLM provider               | [Adding LLM Providers](#14.3) |
| Implement a new storage backend            | [Adding Storage Backends](#14.4) |
| Write and run tests                        | [Testing Strategy](#14.5) |

---

This guide provides a high-level orientation for software engineers developing on the TrustGraph platform. For implementation detail and concrete examples, please consult the linked child pages.

---

