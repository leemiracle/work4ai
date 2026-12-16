<!-- source: DeepWiki mcp.deepwiki.com · repo trustgraph-ai/trustgraph · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pull-request.yaml](.github/workflows/pull-request.yaml)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [context7.json](context7.json)
- [trustgraph-bedrock/pyproject.toml](trustgraph-bedrock/pyproject.toml)
- [trustgraph-cli/pyproject.toml](trustgraph-cli/pyproject.toml)
- [trustgraph-docling/pyproject.toml](trustgraph-docling/pyproject.toml)
- [trustgraph-embeddings-hf/pyproject.toml](trustgraph-embeddings-hf/pyproject.toml)
- [trustgraph-flow/pyproject.toml](trustgraph-flow/pyproject.toml)
- [trustgraph-ocr/pyproject.toml](trustgraph-ocr/pyproject.toml)
- [trustgraph-vertexai/pyproject.toml](trustgraph-vertexai/pyproject.toml)
- [trustgraph/pyproject.toml](trustgraph/pyproject.toml)

</details>



This page provides a high-level introduction to TrustGraph, its purpose as a context orchestration layer for reliable AI systems, and its overall architecture. TrustGraph structures raw enterprise data into rich, verifiable context to empower agentic AI that is deterministic, explainable, and policy-compliant [README.md:21-27]().

For detailed explanations of core terminology such as Collections, HyperGraphs, Hyperflows, and Context Cores, see [Key Concepts](#1.1). For information about the modular package architecture and dependencies, see [Package Structure](#1.2).

Sources: 
[README.md:21-27]()

---

## What is TrustGraph

TrustGraph is an **open-source context orchestration layer** designed to power enterprise AI applications [README.md:21-27](). It addresses the limitation that large language models (LLMs) hallucinate and misbehave without structured, unified context. TrustGraph builds a **hypergraph-based semantic context fabric** that converts raw enterprise data into AI-ready structured knowledge [README.md:47-56](). 

This semantic context is explicitly represented using RDF 1.2 standards with N-Quads and Named Graphs, driven by OWL ontologies to enforce domain semantics [README.md:47-98](). Furthermore, TrustGraph provides detailed fact lineage and extraction metadata via `PROV-O` to guarantee verifiability and explainability across agent reasoning loops [README.md:98]().

For details on the underlying data models, see [Key Concepts](#1.1).

Sources: 
[README.md:21-98]()

---

### Why Vector Embeddings and Semantic Search Alone Are Insufficient

Semantic similarity and vector embeddings often fail to resolve linguistic ambiguity and complex domain semantics. For example, standard RAG pipelines break when handling ambiguous proper nouns or multi-turn pronouns because embedding spaces map words based on statistical probability rather than formal definitions [README.md:33-46]().

TrustGraph’s hypergraph semantics eliminate this ambiguity by encoding explicit relationships and entity classes. Agents query and traverse these graphs using SPARQL or GraphRAG services (`trustgraph.retrieval.graph_rag:run`), ensuring deterministic context retrieval [README.md:47-94](), [trustgraph-flow/pyproject.toml:83]().

Sources: 
[README.md:33-94]()  
[trustgraph-flow/pyproject.toml:83]()

---

### Workspaces, Collections, and Flows

TrustGraph isolates knowledge and processing through three primary structural tiers:
- **Workspaces**: Tenant-isolated environments controlling users, API keys, data partitions, and services [README.md:110-130]().
- **Collections**: Domain-specific logical groupings of context cores, embeddings, documents, and graphs within a workspace [README.md:110-130]().
- **Flows**: Asynchronous processing pipelines defined via blueprints that orchestrate ingestion, extraction, embedding, storage, and retrieval components [trustgraph-cli/pyproject.toml:93-108]().

For details on configuration and management, see [Key Concepts](#1.1).

Sources: 
[README.md:110-130]()  
[trustgraph-cli/pyproject.toml:93-108]()

---

## High-Level Architecture

TrustGraph is implemented as a message-driven microservices system using **Apache Pulsar** (`pulsar-client`) as its central asynchronous messaging fabric [README.md:82](), [trustgraph-flow/pyproject.toml:34]().

### System Architecture and Code Mapping

```mermaid
graph TB
    subgraph Natural_Language_Space["Natural Language Space"]
        NL_CLI["CLI Tools (tg-*)"]
        NL_WebUI["Workbench UI (port 8888)"]
        NL_PythonAPI["Python API Client (trustgraph-cli)"]
    end
    
    subgraph Gateway_Services["Gateway & Ingestion"]
        ApiGateway["api-gateway (trustgraph.gateway:run)"]
        MCPServer["mcp-tool (trustgraph.agent.mcp_tool:run)"]
    end
    
    subgraph Message_Bus["Message Bus Layer"]
        Pulsar["Apache Pulsar (pulsar-client)"]
    end
    
    subgraph Core_Processors["Core Service Processors"]
        AgentService["agent-manager-react (trustgraph.agent.react:run)"]
        FlowManager["flow-svc (trustgraph.flow.service:run)"]
        LibrarianService["librarian (trustgraph.librarian:run)"]
        ConfigService["config-svc (trustgraph.config.service:run)"]
    end
    
    subgraph Pipeline_Processors["Pipeline Processors"]
        Chunker["chunker-recursive (trustgraph.chunking.recursive:run)"]
        EmbeddingsGen["document-embeddings (trustgraph.embeddings.document_embeddings:run)"]
        KGExtractor["kg-extract-agent (trustgraph.extract.kg.agent:run)"]
        DoclingDecoder["docling-decoder (trustgraph.decoding.docling:run)"]
    end
    
    subgraph Retrieval_Processors["Retrieval & Query Processors"]
        DocumentRAG["document-rag (trustgraph.retrieval.document_rag:run)"]
        GraphRAG["graph-rag (trustgraph.retrieval.graph_rag:run)"]
        DocEmbedQuery["doc-embeddings-query-qdrant (trustgraph.query.doc_embeddings.qdrant:run)"]
        GraphEmbedQuery["graph-embeddings-query-qdrant (trustgraph.query.graph_embeddings.qdrant:run)"]
    end
    
    subgraph Storage_Backends["Storage Entity Space"]
        VectorDB["Vector DBs (Qdrant, Pinecone, Milvus)"]
        GraphDB["Graph DBs (Neo4j, Memgraph, FalkorDB, Cassandra)"]
        ObjectStorage["Object Storage (Garage S3)"]
    end
    
    NL_CLI --> ApiGateway
    NL_WebUI --> ApiGateway
    NL_PythonAPI --> ApiGateway
    
    ApiGateway <--> Pulsar
    
    Pulsar <--> AgentService
    Pulsar <--> FlowManager
    Pulsar <--> LibrarianService
    Pulsar <--> ConfigService
    Pulsar <--> Chunker
    Pulsar <--> EmbeddingsGen
    Pulsar <--> KGExtractor
    Pulsar <--> DoclingDecoder
    Pulsar <--> DocumentRAG
    Pulsar <--> GraphRAG
    
    DocumentRAG --> DocEmbedQuery
    GraphRAG --> GraphEmbedQuery
    
    DocEmbedQuery --> VectorDB
    GraphEmbedQuery --> VectorDB
    
    EmbeddingsGen --> VectorDB
    KGExtractor --> GraphDB
    LibrarianService --> ObjectStorage
```

Sources: 
[README.md:21-130]()  
[trustgraph-flow/pyproject.toml:34-130]()  
[trustgraph-cli/pyproject.toml:30-127]()

---

### Message Bus Architecture

TrustGraph relies on Apache Pulsar to facilitate asynchronous publishing and subscription across loosely coupled services [README.md:82](), [trustgraph-flow/pyproject.toml:34](). Topics are dynamically named and scoped by workspace and collection parameters, ensuring strict message isolation and multi-tenant security.

Sources: 
[README.md:82]()  
[trustgraph-flow/pyproject.toml:34]()

---

### Multi-Model Storage Architecture

TrustGraph separates storage concerns across specialized backends to optimize heterogeneous data modalities:

| Data Modality | Storage Backend | Core Service / Module |
|---|---|---|
| Vector Embeddings | Qdrant, Pinecone, Milvus | `trustgraph.storage.doc_embeddings` / `trustgraph.query.doc_embeddings` [trustgraph-flow/pyproject.toml:65-70]() |
| Hypergraph Triples | Neo4j, Memgraph, FalkorDB, Cassandra | `trustgraph.storage.triples` / `trustgraph.query.triples` [trustgraph-flow/pyproject.toml:121-128]() |
| Raw Documents | S3-Compatible Blob Store (Garage) | `trustgraph.librarian` [trustgraph-flow/pyproject.toml:93]() |
| Structured Rows | Cassandra | `trustgraph.storage.rows` [trustgraph-flow/pyproject.toml:97]() |

Sources: 
[README.md:102-130]()  
[trustgraph-flow/pyproject.toml:65-128]()

---

## Core Capabilities

### Retrieval-Augmented Generation (RAG) Pipelines
TrustGraph offers multiple specialized RAG implementations:
- **DocumentRAG**: Vector retrieval over chunked document embeddings [trustgraph-flow/pyproject.toml:72]().
- **GraphRAG**: Hybrid multi-hop graph traversal combined with vector search over knowledge triples [trustgraph-flow/pyproject.toml:83]().
- **OntologyRAG**: Semantic retrieval grounded in loaded OWL ontologies [README.md:95]().

Sources: 
[README.md:95]()  
[trustgraph-flow/pyproject.toml:72-83]()

### Agent System and Workflows
The agent system (`trustgraph.agent.react:run`) coordinates multi-step reasoning using the ReAct (Reasoning and Acting) paradigm [trustgraph-flow/pyproject.toml:55](). Agents interact with retrieval services, tools, and external MCP servers (`trustgraph.agent.mcp_tool:run`) within bounded execution loops [trustgraph-flow/pyproject.toml:94]().

Sources: 
[trustgraph-flow/pyproject.toml:55-94]()

### LLM Integration
LLM providers are abstracted via the `LlmService` class hierarchy, supporting major cloud APIs (OpenAI, Anthropic, Azure OpenAI, Google AI Studio, Vertex AI, AWS Bedrock) and self-hosted runtimes (Ollama, Llamafile, LM Studio, TGI, vLLM) [trustgraph-flow/pyproject.toml:15-120](), [trustgraph-vertexai/pyproject.toml:29-30](), [trustgraph-bedrock/pyproject.toml:27]().

Sources: 
[trustgraph-flow/pyproject.toml:15-120]()  
[trustgraph-vertexai/pyproject.toml:29-30]()  
[trustgraph-bedrock/pyproject.toml:27]()

---

## Next Steps

For detailed technical documentation on core subsystems, explore the child pages:
- [Key Concepts](#1.1) — Core domain model including hypergraphs, hyperflows, collections, RAG variants, and provenance
- [Package Structure](#1.2) — Detailed module architecture and package dependencies

Sources: 
[README.md:21-130]()

---

