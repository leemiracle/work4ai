# Page: Semantica Overview

# Semantica Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [Dockerfile](Dockerfile)
- [GROWTH.md](GROWTH.md)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [requirements-ci.txt](requirements-ci.txt)
- [semantica/__init__.py](semantica/__init__.py)
- [uv.lock](uv.lock)

</details>



Semantica is the **Context and Accountability Layer** for AI systems. It provides infrastructure to transform unstructured data into structured, auditable knowledge graphs while tracking every AI decision [README.md:15-19](), [pyproject.toml:5-10](). Unlike traditional RAG (Retrieval-Augmented Generation) which often relies on opaque vector similarity models, Semantica implements GraphRAG, causal reasoning, and provenance tracking to ensure outputs are grounded, explainable, and traceable [README.md:19-21](), [pyproject.toml:5-8]().

Sources: [README.md:15-21](), [pyproject.toml:5-10]()

---

## System Purpose and Scope

Semantica targets production-grade, regulated domains where black-box AI systems fail compliance or audit requirements [README.md:27-29](). It provides deterministic entity and relationship identifiers with interoperable semantic structures to enable stable data joins across pipelines [README.md:23-26](). Version 0.8.0 requires Python 3.11–3.13 and organizes heavy ML/NLP components into selective install extras [pyproject.toml:15-26](), [pyproject.toml:92-187]().

The system serves as an AI semantic and context layer beneath embeddings and LLMs, making enterprise data and AI outputs queryable, linked, and traceable by design [README.md:67-71]().

Sources: [README.md:23-71](), [pyproject.toml:15-26](), [pyproject.toml:92-187]()

---

## The Four-Layer Architecture

Semantica’s architecture divides into four modular layers, enabling flexible use cases from standalone modules to a full integrated stack [semantica/__init__.py:71-188]():

1. **Input Layer** — Loads raw data from files, databases, web sources, and APIs into uniform source document structures [pyproject.toml:126-146]().
2. **Core Processing Layer** — Parses, normalizes text, and performs semantic extraction of entities, relations, and events [semantica/__init__.py:113-146]().
3. **Intelligence Layer** — Builds and manages knowledge graphs, vector stores, triplet stores, ontologies, reasoning engines, and decision intelligence [semantica/__init__.py:91-187]().
4. **Output & Orchestration Layer** — Agent-facing APIs, decision tracking, provenance, visualization, and external interfaces (CLI, REST server, MCP) [README.md:59-63]().

### High-Level System Topology Diagram

```mermaid
graph TD
    subgraph "InputLayer"
        FileIngestor["semantica.ingest.FileIngestor"]
        ParquetIngestor["semantica.ingest.ParquetIngestor"]
        FileIngestor --> SourceDocument["SourceDocument"]
        ParquetIngestor --> SourceDocument
    end

    subgraph "CoreProcessingLayer"
        SourceDocument --> DocumentParser["semantica.parse.DocumentParser"]
        DocumentParser --> NERExtractor["semantica.semantic_extract.NERExtractor"]
        NERExtractor --> RelationExtractor["semantica.semantic_extract.RelationExtractor"]
        RelationExtractor --> GraphBuilder["semantica.kg.GraphBuilder"]
    end

    subgraph "IntelligenceLayer"
        GraphBuilder --> ContextGraph["semantica.kg.KnowledgeGraph"]
        GraphBuilder --> VectorStore["semantica.vector_store.VectorStore"]
        ContextGraph --> OntologyEngine["semantica.ontology.OntologyEngine"]
    end

    subgraph "OutputOrchestrationLayer"
        ContextGraph --> AgentContext["semantica.context.AgentContext"]
        VectorStore --> AgentContext
        AgentContext --> DecisionRecorder["semantica.context.decision.DecisionRecorder"]
    end
```

Sources: [semantica/__init__.py:71-188](), [pyproject.toml:55-187]()

---

## Bridging Natural Language Space to Code Entities

Semantica connects high-level natural language concepts with explicit code components. Below are two visualizations showing how natural language inputs map to code artifacts in data extraction and decision processes [README.md:67-71]().

### Diagram: Natural Language to Knowledge Extraction Pipeline

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NLText[""Steve Jobs founded Apple Inc. in Cupertino.""]
    end

    subgraph "CodeEntitySpace"
        NLText --> FI["semantica.ingest.ingest()"]
        FI --> SD["SourceDocument"]
        SD --> DP["semantica.parse.DocumentParser"]
        DP --> NE["semantica.semantic_extract.NERExtractor"]
        NE --> RE["semantica.semantic_extract.RelationExtractor"]
        RE --> GB["semantica.kg.GraphBuilder"]
        GB --> KG["semantica.kg.KnowledgeGraph"]
    end
```

Sources: [semantica/__init__.py:71-188](), [README.md:67-71]()

### Diagram: Natural Language to Decision and Agent Context

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NLDecision[""Select GPT-4 for reasoning pipeline due to benchmark advantage""]
    end

    subgraph "CodeEntitySpace"
        NLDecision --> AC["semantica.context.AgentContext"]
        AC --> RD["DecisionRecorder.record_decision()"]
        RD --> Dec["semantica.context.decision.Decision"]
        Dec --> CG["semantica.kg.KnowledgeGraph"]
    end
```

Sources: [semantica/__init__.py:71-188](), [README.md:67-71]()

---

## Key Subsystems and Major Components

| Subsystem | Responsibility | Core Code Entity / Entry Point |
| :--- | :--- | :--- |
| **Orchestrator & Config** | Framework lifecycle and configuration | `semantica.core` [semantica/__init__.py:22-24]() |
| **Ingestion Pipeline** | Unified data ingestion and source parsing | `semantica.ingest` [semantica/__init__.py:99-103]() |
| **Parsing & Normalization** | Text extraction, normalization, and splitting | `semantica.parse`, `semantica.normalize` [semantica/__init__.py:134-145]() |
| **Semantic Extraction** | Entity, relation, triplet, and event extraction | `semantica.semantic_extract` [semantica/__init__.py:113-117]() |
| **Knowledge Graph** | Graph construction and analytics | `semantica.kg` [semantica/__init__.py:91-96]() |
| **Vector Store** | Embedding storage and similarity search | `semantica.vector_store` [semantica/__init__.py:155-159]() |
| **Graph Store** | Polyglot labeled property graph backends | `semantica.graph_store` [semantica/__init__.py:169-173]() |
| **Triplet Store** | RDF triple storage and SPARQL querying | `semantica.triplet_store` [semantica/__init__.py:162-166]() |
| **Ontology Engine** | Ontology management, validation, and OWL/SHACL support | `semantica.ontology` [semantica/__init__.py:176-180]() |
| **Agent Context** | Memory, decision intelligence, GraphRAG retrieval | `semantica.context` [README.md:19-21]() |
| **Visualization & Export** | Data export and interactive rendering | `semantica.export`, `semantica.visualization` [semantica/__init__.py:121-125](), [semantica/__init__.py:148-152]() |
| **Evaluation Framework** | Evaluator registry and scoring | `semantica.evals` [semantica/__init__.py:183-187]() |

Sources: [semantica/__init__.py:71-188](), [README.md:19-21]()

---

## Child Sections for Deeper Exploration

This page provides a high-level architectural overview. For detailed explanations and practical guides, consult the following child pages:

- [Getting Started & Installation](#1.1) — Setup guide: installation, configuration (`ConfigManager`, YAML/TOML/env vars), `semantica doctor`, `semantica init`, pyproject extras and optional dependencies [pyproject.toml:92-187](), [Dockerfile:26-130]().
- [Core Concepts & Terminology](#1.2) — Foundational concepts: Context Graph, Decision Intelligence, Bi-temporal Model, GraphRAG, Provenance (PROV-O), four-layer topology [README.md:15-25]().
- [Quickstart & Cookbook](#1.3) — Hands-on notebooks and recipes: introduction series, advanced notebooks, integration cookbooks [README.md:39-63](), [GROWTH.md:65-83]().

Sources: [pyproject.toml:92-187](), [Dockerfile:26-130](), [README.md:15-63](), [GROWTH.md:65-83]()

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/installation.md](docs/installation.md)
- [pyproject.toml](pyproject.toml)
- [requirements-ci.txt](requirements-ci.txt)
- [tests/test_toml_config_loading.py](tests/test_toml_config_loading.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page serves as the complete technical setup guide for the Semantica framework [docs/getting-started.md:2-3](). It covers installation requirements, the structure of core dependencies and optional extras (`pyproject.toml`), configuration management via `ConfigManager` supporting YAML, TOML (via Python's standard `tomllib`), and environment variables, as well as CLI diagnostic commands (`semantica doctor`, `semantica init`) [docs/installation.md:65-98](), [semantica/core/config_manager.py:35-37](), [tests/test_toml_config_loading.py:8-14]().

Sources: [docs/getting-started.md:2-3](), [docs/installation.md:65-98](), [semantica/core/config_manager.py:35-37](), [tests/test_toml_config_loading.py:8-14]()

---

## Installation & Optional Dependencies

Semantica enforces a strict Python version policy, supporting Python versions `3.11` up to `<3.14` [pyproject.toml:26](). Python 3.10 support concluded because core dependencies like `pillow>=13.0.0` require Python 3.11+ for security hardening [pyproject.toml:69](). 

The core package is streamlined to include essential numerical, HTTP, serialization, and container utilities [pyproject.toml:55-81](). Heavy ML frameworks, specialized graph databases, document parsing engines, and LLM providers are isolated into fine-grained optional extras [pyproject.toml:92-187]().

### Core Installation

To install the core Semantica framework with safe defaults:

```bash
pip install semantica
```
[docs/installation.md:28-28]()

### Optional Dependencies & Extras Matrix

The framework defines numerous optional extras in `pyproject.toml` to prevent bloated installations [pyproject.toml:92-187]():

| Extra Group | Description | Key Dependencies / Code References |
| :--- | :--- | :--- |
| `documents` | Standard document and spreadsheet parsing | `python-docx>=1.2.0`, `openpyxl>=3.1.5`, `lxml>=6.1.1`, `beautifulsoup4>=4.15.0` [pyproject.toml:113-118]() |
| `parse-docling` | Advanced layout analysis & OCR parsing | `docling>=2.132.0` [pyproject.toml:119-119]() |
| `shacl` | SHACL validation engine for ontologies | `pyshacl>=0.25.0` [pyproject.toml:124-124]() |
| `llm-openai` | OpenAI provider integration | `openai>=1.0.0` [pyproject.toml:95-95]() |
| `llm-anthropic` | Anthropic provider integration | `anthropic>=0.122.0` [pyproject.toml:98-98]() |
| `embeddings-local` | Local embedding generation pipelines | `sentence-transformers>=2.2.0`, `fastembed>=0.9.1`, `onnxruntime>=1.20.1` [pyproject.toml:156-163]() |
| `graph-neo4j` | Neo4j graph store backend driver | `neo4j>=5.0.0` [pyproject.toml:174-174]() |
| `all` | Full bundled installation of all extensions | Composite bundle of all optional features [pyproject.toml:108-110](), [pyproject.toml:147-149]() |

To install Semantica with all optional drivers and capabilities:

```bash
pip install "semantica[all]"
```
[docs/installation.md:34-34]()

Sources: [pyproject.toml:26-187](), [docs/installation.md:28-35]()

---

## Configuration Management (`ConfigManager`)

Semantica provides `ConfigManager` and specialized configuration subclasses to aggregate, validate, and manage operational settings from configuration files (`.yaml`, `.toml`), environment variables, and programmatic keyword overrides [semantica/core/config_manager.py:35-37](), [tests/test_toml_config_loading.py:25-39]().

### Configuration Architecture & Loading Priority

1. **Defaults**: Built-in baseline configuration values defined within module config classes.
2. **Configuration Files**: Loaded via YAML or TOML parsers (utilizing standard library `tomllib` for `.toml` files across configuration domains like `GraphStoreConfig`, `TripletStoreConfig`, and `SemanticExtractConfig`) [tests/test_toml_config_loading.py:8-14]().
3. **Environment Variables**: Variables prefixed with `SEMANTICA_` are automatically parsed and mapped to nested configuration keys using dot notation [semantica/core/config_manager.py:161-189]().
4. **Runtime Overrides**: Programmatic keyword arguments (`kwargs`) supplied directly during component initialization.

Title: ConfigurationResolutionFlow
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        UserConfigYAML["UserConfigFileYAML"] --> ConfigManagerEngine["ConfigManager"]
        UserConfigTOML["UserConfigFileTOML"] --> ConfigManagerEngine
        UserEnvVars["EnvironmentVariablesSEMANTICA"] --> ConfigManagerEngine
    end

    subgraph CodeEntitySpace
        ConfigManagerEngine --> TomllibParser["TomllibBinaryReader"]
        TomllibParser --> ConfigDataclass["ConfigBaseClass"]
        ConfigDataclass --> LifecycleMgr["LifecycleManager"]
        LifecycleMgr --> TargetSubsystem["GraphStoreConfig / SemanticExtractConfig"]
    end
```
**Figure 1:** Configuration resolution flow mapping natural language deployment files and environment parameters into structured code entity configurations via `ConfigManager` and standard library parsers [semantica/core/config_manager.py:35-37](), [tests/test_toml_config_loading.py:8-14]().

Sources: [semantica/core/config_manager.py:35-189](), [tests/test_toml_config_loading.py:8-39]()

---

## CLI Diagnostics & Initialization (`semantica doctor`, `semantica init`)

The Semantica Command-Line Interface (CLI) is built using `click` and `rich` to provide setup wizards, project scaffolding, and runtime health checks.

- `semantica init`: Initializes project scaffolding, generates default configuration templates, and establishes standard directory structures.
- `semantica doctor`: Inspects the execution environment, verifies Python runtime boundaries, checks for the presence of optional dependency extras, and validates graph or database backend connectivity.

Title: CLIExecutionAndModuleProxyFlow
```mermaid
graph LR
    subgraph NaturalLanguageSpace
        UserCLICommand["UserCLICommand"] --> ClickContext["ClickCLIContext"]
    end

    subgraph CodeEntitySpace
        ClickContext --> ConfigMgr["ConfigManager"]
        ConfigMgr --> Orchestrator["SemanticaOrchestrator"]
        Orchestrator --> ModuleProxy["_ModuleProxy"]
        ModuleProxy --> TargetSubmodules["semantica.ingest / semantica.kg / semantica.vector_store"]
    end
```

**Figure 2:** CLI command execution routing through Click invocation contexts, initializing configuration management, instantiating `SemanticaOrchestrator`, and leveraging lazy `_ModuleProxy` loaders to resolve submodules on demand [semantica/core/__init__.py:10-26](), [semantica/core/lifecycle.py:10-10]().

Sources: [semantica/core/__init__.py:10-26](), [semantica/core/lifecycle.py:10-10](), [docs/installation.md:37-41]()

---

## Summary of Core Setup Utilities

| Utility / Command | Purpose | Code Reference |
| :--- | :--- | :--- |
| `pip install semantica` | Core package installation | [docs/installation.md:28-28]() |
| `semantica init` | Project scaffolding and template setup | CLI orchestration routines [docs/quickstart.md:1-220]() |
| `semantica doctor` | Diagnostic health check and environment verification | Environment inspection [docs/installation.md:37-41]() |
| `ConfigManager` | Multi-source configuration aggregation and validation | [semantica/core/config_manager.py:35-37]() |
| `_ModuleProxy` | Lazy import handler for optional subsystem modules | [semantica/core/__init__.py:10-26]() |

Sources: [docs/installation.md:28-41](), [semantica/core/config_manager.py:35-37](), [semantica/core/__init__.py:10-26]()

---

# Page: Core Concepts & Terminology

# Core Concepts & Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs.json](docs/docs.json)
- [docs/faq.md](docs/faq.md)
- [docs/reference/context.md](docs/reference/context.md)
- [docs/reference/grounded_context.md](docs/reference/grounded_context.md)
- [docs/reference/temporal_truth_maintenance.md](docs/reference/temporal_truth_maintenance.md)
- [docs/reference/truth_maintenance.md](docs/reference/truth_maintenance.md)
- [semantica/context/__init__.py](semantica/context/__init__.py)
- [semantica/context/_context_dependencies.py](semantica/context/_context_dependencies.py)
- [semantica/context/context_artifact_index.py](semantica/context/context_artifact_index.py)
- [semantica/context/context_graph.py](semantica/context/context_graph.py)
- [semantica/context/context_retriever.py](semantica/context/context_retriever.py)
- [semantica/context/grounded_context.py](semantica/context/grounded_context.py)
- [semantica/kg/node_embeddings.py](semantica/kg/node_embeddings.py)
- [tests/context/test_causal_chain_active_view.py](tests/context/test_causal_chain_active_view.py)
- [tests/context/test_context_graph_causal_chain_scaling.py](tests/context/test_context_graph_causal_chain_scaling.py)
- [tests/context/test_trace_decision_active_view.py](tests/context/test_trace_decision_active_view.py)

</details>



## Purpose & Scope
This page defines the foundational architectural concepts, data models, and runtime primitives that underpin Semantica. It bridges high-level semantic ideas ("Natural Language Space") with actual codebase implementations ("Code Entity Space"). It covers the four-layer processing topology, thread-safe Context Graphs, Decision Intelligence lifecycles, Bi-temporal data modeling, GraphRAG hybrid retrieval, and W3C PROV-O compliant provenance.

Sources: [docs/reference/context.md:1-30](), [semantica/context/context_graph.py:1-106]()

---

## 1. The Four-Layer Topology

Semantica organizes its architecture into four distinct logical layers, ensuring decoupled yet integrated data flow from raw input to application interfaces.

- **Input Layer (`semantica.ingest`, `semantica.parse`, `semantica.split`, `semantica.normalize`)**: Handles ingestion of raw data from files, web, APIs, databases, streams. Converts diverse sources into structured internal representations.
- **Core Processing Layer (`semantica.semantic_extract`, `semantica.kg`, `semantica.ontology`, `semantica.reasoning`)**: Performs parsing, normalization, Named Entity Recognition (NER), relation extraction, ontology reasoning, and knowledge graph construction.
- **Intelligence Layer (`semantica.context`, `semantica.provenance`, `semantica.change_management`)**: Maintains agent state and memory through `AgentContext`, `ContextGraph`; manages decision intelligence, causal chains, policy enforcement, and provenance tracking [docs/reference/context.md:7-14]().
- **Application & Output Layer (`semantica.export`, `semantica.visualization`, `semantica.pipeline`, `semantica.explorer`)**: Exposes REST APIs, CLI, visualization tools, knowledge explorers, and export functions for user interaction and integration.

### System Topology: Natural Language to Code Mapping

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL1["Input & Ingestion"]
        NL2["Extraction & Knowledge Graph"]
        NL3["Agent Context & Intelligence"]
        NL4["Output & Orchestration"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CE1["semantica.ingest.FileIngestor \n semantica.parse.DocumentParser \n semantica.split.TextSplitter \n semantica.normalize.TextNormalizer"]
        CE2["semantica.semantic_extract.NERExtractor \n semantica.kg.GraphBuilder \n semantica.ontology.OntologyEngine \n semantica.reasoning.Reasoner"]
        CE3["semantica.context.AgentContext \n semantica.provenance.ProvenanceManager \n semantica.change_management.TemporalVersionManager"]
        CE4["semantica.export.RDFExporter \n semantica.visualization.KGVisualizer \n semantica.pipeline.PipelineBuilder \n semantica.explorer.create_app"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4
```

Sources: [docs/reference/context.md:16-29](), [semantica/context/__init__.py:1-65]()

---

## 2. Context Graph & Agent Memory

The **Context Graph** is a thread-safe, in-memory property graph that serves as the primary knowledge representation within Semantica. It stores entities (nodes), relationships (edges), and metadata, all with temporal validity. The graph is enriched at runtime by entity extraction and relationship discovery, supporting multi-agent collaboration and hybrid retrieval.

### Key Classes & Implementation

- **`ContextGraph`**: Implements a property graph with timestamped nodes and edges (`ContextNode`, `ContextEdge`), supporting BFS traversal, proximity search via vector store integration, and advanced analytics (centrality, community detection, and `NodeEmbeddings`) [semantica/context/context_graph.py:4-44](), [semantica/kg/node_embeddings.py:63-92]().
- **`AgentContext`**: The high-level orchestrator object integrating vector stores and the `ContextGraph`. Provides unified APIs like `store()`, `retrieve()`, and decision recording [docs/reference/context.md:20-20]().
- **`AgentMemory`**: Manages short- and long-term memory, semantic embeddings, and hierarchical context windows, backed by a vector store [docs/reference/context.md:22-22]().
- **`ContextRetriever`**: Implements hybrid retrieval combining vector similarity search with multi-hop graph expansion to return rich contextual subgraphs [docs/reference/context.md:24-24]().

### Memory & Retrieval: Natural Language to Code Mapping

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        M1["Agent Memory Observations Facts"]
        M2["GraphRAG Hybrid Retrieval"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CM1["semantica.context.AgentContext"]
        CM2["semantica.context.ContextGraph"]
        CM3["semantica.context.AgentMemory \n semantica.context.ContextRetriever"]
    end

    subgraph DataStorageLayer["Data Storage Layer"]
        SB1["semantica.vector_store.VectorStore"]
        SB2["semantica.context.ContextGraph"]
    end

    M1 --> CM1
    M2 --> CM3
    CM1 --> SB1
    CM1 --> SB2
    CM3 --> SB1
    CM3 --> SB2
```

Sources: [docs/reference/context.md:16-56](), [semantica/context/__init__.py:47-56]()

---

## 3. Decision Intelligence

**Decision Intelligence** captures AI agent decisions as persistent, searchable nodes within the knowledge graph, enabling audit trails, causal tracing, precedent search, and policy enforcement.

### Core Mechanisms

- **Decision Recording**: Implemented via `record_decision()` and `DecisionRecorder`, which create `Decision` nodes with fields for scenario, reasoning, outcome, confidence, timestamp, decision maker, and linked entities [semantica/context/context_graph.py:58-63](), [semantica/context/__init__.py:57-64]().
- **Causal Chains**: Decisions are linked via causality edges, enabling traversal (`CausalChainAnalyzer`, `get_causal_chain()`) to reconstruct the full reasoning and action trail [docs/reference/context.md:27-27](), [tests/context/test_causal_chain_active_view.py:1-46]().
- **Precedent Search**: `find_precedents()` uses vector similarity plus graph-based criteria to find similar historical decisions for consistency and reuse [docs/reference/context.md:25-25](), [semantica/context/context_graph.py:59-59]().
- **Policy Enforcement**: The `PolicyEngine` evaluates decisions against graph-stored policies and rule sets, gating compliance and approval workflows [docs/reference/context.md:26-26]().

### Decision Intelligence Lifecycle and Causal Tracing

```mermaid
graph TD
    subgraph DecisionLayer["Decision Intelligence"]
        DR["semantica.context.DecisionRecorder"]
        CCA["semantica.context.CausalChainAnalyzer"]
        PE["semantica.context.PolicyEngine"]
        CG["semantica.context.ContextGraph"]
    end

    DR -->|records| CG
    CG -->|traverses| CCA
    DR -->|enforces| PE
    CCA -->|produces| AuditTrail["Explainable Audit Trail"]
    PE -->|validates| Compliance["Policy Compliance"]
```

Sources: [docs/reference/context.md:20-28](), [semantica/context/__init__.py:109-158]()

---

## 4. Bi-Temporal Model & Provenance (W3C PROV-O)

Semantica uses a bi-temporal data model combined with standards-compliant provenance to faithfully track both the *real-world validity* of knowledge and the *transaction times* when data is recorded or modified.

### Temporal Dimensions

- **Valid Time (`valid_from`, `valid_until`)**: Indicates when a fact or relationship was true externally in the real-world timeline, supporting bitemporal historical reads and time-travel queries [docs/reference/temporal_truth_maintenance.md:12-19]().
- **Transaction Time (`recorded_at`, `superseded_at`)**: Represents when a fact was ingested or changed inside Semantica, supporting immutable audit trails and rollback operations [docs/reference/temporal_truth_maintenance.md:112-118]().

### Provenance - W3C PROV-O Compliance

- `AlgorithmTrackerWithProvenance` and related provenance managers encode graph metadata using the W3C PROV Ontology standard, linking entities, activities, and agents [semantica/kg/node_embeddings.py:53-53]().
- Cryptographic hash chains authenticate provenance records ensuring tamper-evidence.

### Provenance and Temporal Flow Diagram

```mermaid
graph LR
    RawSource["Raw Source Document"]
    Ingestion["Ingestion Event recorded_at"]
    ProvMgr["semantica.kg.kg_provenance.AlgorithmTrackerWithProvenance"]
    TempMgr["semantica.context.TemporalGraphRetriever"]
    KGQuery["semantica.context.ContextGraph"]

    RawSource -->|ingested| Ingestion
    Ingestion -->|mapped via PROV-O| ProvMgr
    ProvMgr -->|valid time windows| TempMgr
    TempMgr -->|time travel queries| KGQuery
```

Sources: [semantica/kg/node_embeddings.py:53-53](), [docs/reference/temporal_truth_maintenance.md:7-128]()

---

## 5. GraphRAG (Graph-Augmented Retrieval)

**GraphRAG** integrates vector similarity search with knowledge graph traversal to enable structurally aware retrieval that goes beyond flat text matching.

### Concept

- Vector similarity finds relevant documents or text chunks via `VectorStore`.
- Graph traversal (`ContextRetriever`, `TemporalGraphRetriever`) expands from seed entities within those documents, following edges and relationships to retrieve connected evidence [semantica/context/__init__.py:114-118]().
- This approach supports multi-hop discovery, richer contextual grounding, and explainable retrieval.

### Key Configuration Parameters

- `use_graph_expansion`: Boolean flag to enable blending graph traversal into retrieval.
- `max_expansion_hops`: Limits the depth of graph traversal from initial retrieval seeds.

### Retrieval Process Sequence

```mermaid
sequenceDiagram
    participant User as User Query
    participant AC as semantica.context.AgentContext
    participant VS as semantica.vector_store.VectorStore
    participant CG as semantica.context.ContextGraph

    User->>AC: retrieve query, use_graph=True, expand_graph=True
    AC->>VS: search query_embedding
    VS-->>AC: Anchor Nodes & Text Chunks
    AC->>CG: expand_neighbors anchors, hops=max_expansion_hops
    CG-->>AC: Expanded Subgraph & Relationships
    AC-->>User: Retrieved Context Hybrid Scores + Provenance
```

Sources: [semantica/context/__init__.py:109-158](), [docs/reference/context.md:20-56]()

---

## Summary of Core Terminology

| Concept               | Definition                                                                                      | Primary Code Pointers                                   |
|-----------------------|------------------------------------------------------------------------------------------------|--------------------------------------------------------|
| **Context Graph**      | Thread-safe in-memory property graph supporting temporal validity, BFS traversal, and embedding-based search | `[semantica/context/context_graph.py:1-44]()` |
| **Decision Intelligence** | Recording, tracing, and querying AI decisions as graph nodes linked causally, with audit and policy | `[semantica/context/__init__.py:57-64]()` |
| **Bi-Temporal Model**  | Dual time tracking: valid time of facts in the real world and transaction time for changes       | `[docs/reference/temporal_truth_maintenance.md:12-118]()` |
| **W3C PROV-O Provenance** | Standards-based provenance tracking with cryptographic verification and lineages              | `[semantica/kg/node_embeddings.py:53-53]()` |
| **GraphRAG**           | Hybrid retrieval combining vector similarity with multi-hop graph expansion for richer evidence| `[semantica/context/context_retriever.py:1-20]()` |

Sources: [semantica/context/context_graph.py:1-106](), [semantica/context/__init__.py:1-158](), [docs/reference/temporal_truth_maintenance.md:1-145]()

---

# Page: Quickstart & Cookbook

# Quickstart & Cookbook

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cookbook.md](docs/cookbook.md)
- [semantica/ingest/__init__.py](semantica/ingest/__init__.py)
- [semantica/ingest/feed_ingestor.py](semantica/ingest/feed_ingestor.py)
- [semantica/ingest/methods.py](semantica/ingest/methods.py)
- [semantica/ingest/web_ingestor.py](semantica/ingest/web_ingestor.py)
- [tests/change_management/test_performance.py](tests/change_management/test_performance.py)
- [tests/ingest/test_feed_ingestor.py](tests/ingest/test_feed_ingestor.py)
- [tests/ingest/test_notebook_02.py](tests/ingest/test_notebook_02.py)
- [tests/ingest/test_notebook_06.py](tests/ingest/test_notebook_06.py)
- [tests/ingest/test_web_ingestor.py](tests/ingest/test_web_ingestor.py)

</details>



The Quickstart & Cookbook page provides hands-on notebooks, recipes, and integration blueprints designed to bootstrap development with the Semantica framework. It details essential workflows for building knowledge graphs, executing document parsing, implementing vector search, and orchestrating complex semantic pipelines, bridging high-level concepts with production-ready code implementation.

Sources: `cookbook/introduction/01_Welcome_to_Semantica.ipynb:1-124`, `docs/cookbook.md:1-40`

---

## System Onboarding & Verification

Before running any recipes or notebooks, ensure the environment is correctly configured. Semantica utilizes configuration modules to handle settings across multiple sources with a defined priority chain.

### Configuration Flow
Settings are managed through core configuration utilities:
1. **Defaults**: Hardcoded base configurations (`DEFAULT_CONFIG`) `[semantica/core/config_manager.py:60-122]()`.
2. **Configuration Files**: YAML or JSON files loaded via `ConfigManager.load_from_file()` which merge multiple sources and override defaults dynamically `[semantica/core/config_manager.py:39-48]()`.
3. **Environment Variables**: Variables prefixed with `SEMANTICA_` override config values with dot notation parsing and JSON-friendly type conversion `[semantica/core/config_manager.py:161-189]()`.
4. **Programmatic Overrides**: Arguments passed directly to constructors via `kwargs` `[semantica/core/config_manager.py:89-132]()`.

### Health Check & Installation
Users should verify their installation and available modules using package extras. For full cookbook support, the `all` extra is recommended:

```bash
pip install "semantica[all]"
```

This ensures all optional dependencies (such as `bs4` for `WebIngestor` and `FeedIngestor`, or git modules for repository ingestion) are installed to support the full span of recipes `[semantica/ingest/__init__.py:1-128]`, `[tests/ingest/test_notebook_02.py:10-24]()`.

Sources: `semantica/core/config_manager.py:39-189`, `semantica/ingest/__init__.py:1-128`, `docs/cookbook.md:60-70`

---

## The Introduction Series & Advanced Notebooks

The core tutorials are organized as a progressive series of Jupyter notebooks designed to take a user from raw data ingestion to advanced reasoning and persistence.

| Notebook ID | Title | Key Classes / Concepts |
| :--- | :--- | :--- |
| **01** | Welcome to Semantica | Framework Overview, Architecture `[cookbook/introduction/01_Welcome_to_Semantica.ipynb]()` |
| **02** | Data Integration | `FileIngestor`, `WebIngestor`, `DBIngestor`, `StreamIngestor` `[tests/ingest/test_notebook_02.py:27-169]()` |
| **03** | Document Parsing | `DocumentParser`, Format Parsers (PDF, DOCX, CSV, JSON, HTML) `[cookbook/introduction/03_Document_Parsing.ipynb]()` |
| **04** | Data Normalization | Text and entity normalization pipelines (`TextNormalizer`, `EntityNormalizer`) `[cookbook/introduction/04_Data_Normalization.ipynb]()` |
| **07** | Building Knowledge Graphs | `GraphBuilder`, `EntityResolver` for entity merging and relation remapping `[cookbook/introduction/07_Building_Knowledge_Graphs.ipynb]()` |
| **08** | Your First Knowledge Graph | End-to-end example from ingest to visualization `[cookbook/introduction/08_Your_First_Knowledge_Graph.ipynb]()` |
| **10** | Graph Analytics | `GraphAnalyzer`, Centrality calculation, Community detection `[cookbook/introduction/10_Graph_Analytics.ipynb]()` |
| **12** | Embedding Generation | Embedding models and LLM integration `[cookbook/introduction/12_Embedding_Generation.ipynb]()` |
| **13** | Vector Store | `VectorStore`, `HybridSearch`, filtering and search pipelines `[cookbook/introduction/13_Vector_Store.ipynb]()` |
| **14** | Ontology Generation | Formal ontology generation from data `[cookbook/introduction/14_Ontology.ipynb]()` |
| **17** | Conflict Detection & Resolution | `ConflictDetector`, source tracking, and truth discovery `[tests/ingest/test_notebook_06.py:66-74]()` |
| **22** | Provenance Tracking | `ProvenanceManager`, PROV-O compliant lineage auditing `[tests/ingest/test_notebook_06.py:102-107]()` |

Sources: `docs/cookbook.md:24-58`, `tests/ingest/test_notebook_02.py:27-169`, `tests/ingest/test_notebook_06.py:27-144`

---

### Workflow: Natural Language to Code Entity Space (Extraction Pipeline)

This diagram illustrates how raw, unstructured text data is ingested, parsed, semantically extracted into entity mentions and relations, then constructed into a knowledge graph using key classes and modules.

Title: "Natural Language to Code Entity Space Extraction Pipeline"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UnstructuredData"] 
        B["ExampleText"]
    end

    subgraph "CodeEntitySpace"
        C["semantica.ingest.FileIngestor"]
        D["semantica.parse.DocumentParser"]
        E["semantica.semantic_extract.NERExtractor"]
        F["semantica.semantic_extract.RelationExtractor"]
        G["semantica.kg.GraphBuilder"]
        H["semantica.kg.KnowledgeGraph"]
    end

    A -->|"DocumentObject"| C
    C -->|"RawContent"| D
    B -->|"InputString"| E
    E -->|"List[EntityMention]"| F
    F -->|"List[Relationship]"| G
    D -->|"ParsedText"| E
    G -->|"KnowledgeGraphDict"| H
```

This pipeline is demonstrated in the notebooks `07_Building_Knowledge_Graphs.ipynb` and `08_Your_First_Knowledge_Graph.ipynb`.

Sources: `cookbook/introduction/07_Building_Knowledge_Graphs.ipynb:65-86`, `cookbook/introduction/08_Your_First_Knowledge_Graph.ipynb:108-176`, `semantica/ingest/__init__.py:1-118`

---

### Workflow: Natural Language to Code Entity Space (Vector & Search Pipeline)

This diagram maps how textual corpora and user queries are embedded into vector space, stored, and queried with hybrid search, spanning multiple modules responsible for embeddings and vector database interaction.

Title: "Natural Language to Code Entity Space Vector and Hybrid Search Pipeline"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["TextCorpusDocuments"]
        NL2["UserSearchQuery"]
    end

    subgraph "CodeEntitySpace"
        CE1["semantica.embeddings.TextEmbedder"]
        CE2["semantica.vector_store.VectorStore"]
        CE3["semantica.vector_store.MetadataFilter"]
        CE4["semantica.vector_store.HybridSearch"]
    end

    NL1 -->|"RawText"| CE1
    CE1 -->|"EmbeddingsAndMetadata"| CE2
    NL2 -->|"QueryString"| CE1
    CE1 -->|"QueryVector"| CE4
    CE3 -->|"FilteringConditions"| CE4
    CE2 -->|"BackendStorageAccess"| CE4
```

This pipeline is critical for implementing GraphRAG and semantic retrieval capabilities.

Sources: `cookbook/introduction/13_Vector_Store.ipynb:88-113`, `cookbook/introduction/07_Building_Knowledge_Graphs.ipynb:103-134`

---

## Core Recipes & Common Workflows

### 1. Building a Knowledge Graph

- Extract named entity mentions from text with `NERExtractor` `[cookbook/introduction/07_Building_Knowledge_Graphs.ipynb:65-86]()`.
- Extract relations leveraging those mentions with `RelationExtractor` `[cookbook/introduction/07_Building_Knowledge_Graphs.ipynb:65-86]()`.
- Assign unique IDs to entity mentions and build edges using `GraphBuilder` `[cookbook/introduction/07_Building_Knowledge_Graphs.ipynb:103-134]()`.
- Resolve duplicate entities with `EntityResolver` to obtain a deduplicated canonical graph `[cookbook/introduction/07_Building_Knowledge_Graphs.ipynb:169-175]()`, as also tested in multi-source integration flows `[tests/ingest/test_notebook_06.py:38-64]()`.

Example:

```python
from semantica.semantic_extract import NERExtractor, RelationExtractor
from semantica.kg import GraphBuilder, EntityResolver

text = "Apple Inc. is headquartered in Cupertino."

ner_extractor = NERExtractor()
rel_extractor = RelationExtractor()

mentions = ner_extractor.extract(text)
relations = rel_extractor.extract(text, mentions)

entities = []
span_to_id = {}
for i, mention in enumerate(mentions, 1):
    entity_id = f"e{i}"
    span_to_id[(mention.start_char, mention.end_char)] = entity_id
    entities.append({
        "id": entity_id,
        "type": mention.label,
        "name": mention.text,
        "properties": {},
    })

relationships = []
for rel in relations:
    source_id = span_to_id.get((rel.subject.start_char, rel.subject.end_char))
    target_id = span_to_id.get((rel.object.start_char, rel.object.end_char))
    if source_id and target_id:
        relationships.append({
            "source": source_id,
            "target": target_id,
            "type": rel.predicate,
            "properties": {},
        })

builder = GraphBuilder()
graph = builder.build({"entities": entities, "relationships": relationships})

resolver = EntityResolver()
resolved_entities = resolver.resolve_entities(entities)
```

Sources: `cookbook/introduction/07_Building_Knowledge_Graphs.ipynb:73-175`, `tests/ingest/test_notebook_06.py:38-64`

---

### 2. Multi-Source Ingestion & Document Parsing

The ingestion framework handles files, web scraping (with SSRF protection via `request_with_ssrf_guard`), feeds, and databases using unified dispatchers `[semantica/ingest/__init__.py:1-128]`, `[semantica/ingest/web_ingestor.py:51-72]`, `[semantica/ingest/feed_ingestor.py:87-111]()`.

```python
from semantica.ingest import ingest, FileIngestor, WebIngestor, FeedIngestor

# Unified ingestion dispatcher
result = ingest("sample.txt")

# Specialized ingestors with optional dependency handling
file_ingestor = FileIngestor()
file_objects = file_ingestor.ingest_file("source1.txt", read_content=True)

web_ingestor = WebIngestor(respect_robots=True)
web_content = web_ingestor.ingest_url("https://example.com")
```

Sources: `semantica/ingest/__init__.py:1-128`, `semantica/ingest/web_ingestor.py:51-87`, `tests/ingest/test_notebook_02.py:36-58`

---

### 3. Conflict Detection and Provenance Tracking

When merging data across disparate sources, conflict detection and PROV-O compliant provenance tracking ensure data integrity `[tests/ingest/test_notebook_06.py:66-107]()`.

```python
from semantica.conflicts import ConflictDetector
from semantica.provenance import ProvenanceManager, InMemoryStorage

conflict_detector = ConflictDetector()
conflicts = conflict_detector.detect_value_conflicts(all_entities, "name")

provenance_manager = ProvenanceManager(storage=InMemoryStorage())
entry = provenance_manager.track_relationship("r1", "file1", metadata={"type": "CEO_of"})
assert entry is not None
```

Sources: `tests/ingest/test_notebook_06.py:66-107`

---

### 4. Context Graph and Agent Memory Persistence

Semantica supports saving and loading context graphs (agent memories) to markdown files on the filesystem, preserving frontmatter metadata to maintain provenance and semantic data integrity `[tests/context/test_context_graph_markdown.py:151-165]()` (simulated in agent workflows).

```python
from semantica.context import ContextGraph

graph = ContextGraph()
graph.save_to_file("context.md", format="markdown")

restored_graph = ContextGraph()
restored_graph.load_from_file("context.md", format="markdown")
```

Sources: `tests/context/test_context_graph_markdown.py:151-165`

---

## Summary & References

This Quickstart & Cookbook page offers a practical and detailed pathway to mastering Semantica through hands-on notebooks, configuration management, and integration recipes.

| Component           | Key Classes / Modules                | Location / File Path                              |
|---------------------|-----------------------------------|-------------------------------------------------|
| Ingestion           | `FileIngestor`, `WebIngestor`, `ingest` | `semantica.ingest`                              |
| Parsing             | `DocumentParser`, `ContentExtractor`| `semantica.parse` / `semantica.ingest`          |
| Configuration       | `ConfigManager`, `DEFAULT_CONFIG` | `semantica.core.config_manager`                 |
| Semantic Extraction | `NERExtractor`, `RelationExtractor` | `semantica.semantic_extract`                     |
| Knowledge Graph     | `GraphBuilder`, `EntityResolver`    | `semantica.kg`                                  |
| Conflict & Provenance| `ConflictDetector`, `ProvenanceManager`| `semantica.conflicts` / `semantica.provenance`  |
| Persistence & Context| `ContextGraph`, Markdown storage  | `semantica.context`                             |

Sources: `semantica/core/__init__.py:1-89`, `semantica/ingest/__init__.py:1-128`, `cookbook/introduction/01_Welcome_to_Semantica.ipynb:68-124`

---

# Page: Data Ingestion & Processing Pipeline

# Data Ingestion & Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [semantica/conflicts/config.py](semantica/conflicts/config.py)
- [semantica/deduplication/config.py](semantica/deduplication/config.py)
- [semantica/embeddings/config.py](semantica/embeddings/config.py)
- [semantica/export/config.py](semantica/export/config.py)
- [semantica/ingest/config.py](semantica/ingest/config.py)
- [semantica/ingest/public_api_ingestor.py](semantica/ingest/public_api_ingestor.py)
- [semantica/kg/config.py](semantica/kg/config.py)
- [semantica/normalize/config.py](semantica/normalize/config.py)
- [semantica/ontology/config.py](semantica/ontology/config.py)
- [semantica/parse/config.py](semantica/parse/config.py)
- [semantica/semantic_extract/config.py](semantica/semantic_extract/config.py)
- [tests/context/test_soft_floor_node_embeddings.py](tests/context/test_soft_floor_node_embeddings.py)
- [tests/explorer/test_rdf_parser.py](tests/explorer/test_rdf_parser.py)
- [tests/ingest/test_public_api_ingestor.py](tests/ingest/test_public_api_ingestor.py)
- [tests/test_security_regression_pr2.py](tests/test_security_regression_pr2.py)

</details>



The **Data Ingestion & Processing Pipeline** is the foundational entry point of the Semantica framework [docs/reference/ingest.md:7-14](). Its primary role is to transform heterogeneous raw data—ranging from local files and web APIs to databases and real-time streams—into a structured, normalized, and semantically rich Knowledge Graph representation [docs/reference/ingest.md:7-14](). This pipeline unlocks advanced semantic search, reasoning, auditing, and enterprise data integration [docs/reference/ingest.md:7-14]().

The pipeline consists of five sequential stages, each mapped to specific code modules and classes:
1. **Ingest** (`semantica.ingest`) — Load raw data from multiple external sources into typed internal objects [docs/reference/ingest.md:7-14]().
2. **Parse** (`semantica.parse`) — Convert raw inputs into plain text with structural metadata [docs/reference/ingest.md:20-37]().
3. **Normalize** (`semantica.normalize`) — Clean, standardize, and canonicalize textual and metadata contents [docs/reference/normalize.md:7-14]().
4. **Split** (`semantica.split`) — Segment large texts into semantically coherent chunks using entity- and relation-aware strategies [docs/reference/split.md:7-13]().
5. **Extract** (`semantica.semantic_extract`) — Identify entities, relations, events, and other semantic structures [docs/reference/pipeline.md:50-71]().

Sources: [docs/reference/ingest.md:7-14](), [docs/reference/normalize.md:7-14](), [docs/reference/split.md:7-13](), [docs/reference/pipeline.md:50-71]()

---

### Pipeline Data Ingestion and Processing Architecture

Diagram: Pipeline Data Ingestion and Processing Architecture
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space Sources"]
        LocalFiles["Local Files"]
        WebAPIs["Web APIs"]
        Databases["Databases"]
        Streams["Streams"]
        CodeRepos["Code Repositories"]
        Email["Email"]
        Parquet["Parquet Files"]
        Arrow["Arrow/Feather Files"]
        XML["XML Files"]
        PublicAPI["Public APIs"]
        Feeds["RSS/Atom Feeds"]
    end

    subgraph CodeEntitySpace["Code Entity Space Execution"]
        UnifiedIngest["semantica.ingest.ingest()"]
        FileIngestor["semantica.ingest.FileIngestor"]
        WebIngestor["semantica.ingest.WebIngestor"]
        DBIngestor["semantica.ingest.DBIngestor"]
        EmailIngestor["semantica.ingest.EmailIngestor"]
        ParquetIngestor["semantica.ingest.ParquetIngestor"]
        ArrowIngestor["semantica.ingest.ArrowIngestor"]
        XMLIngestor["semantica.ingest.XMLIngestor"]
        PublicAPIIngestor["semantica.ingest.PublicAPIIngestor"]
        FeedIngestor["semantica.ingest.FeedIngestor"]
        StreamIngestor["semantica.ingest.StreamIngestor"]
        RepoIngestor["semantica.ingest.RepoIngestor"]

        DocumentParser["semantica.parse.DocumentParser"]
        DoclingParser["semantica.parse.DoclingParser"]

        EncodingHandler["semantica.normalize.EncodingHandler"]
        TextNormalizer["semantica.normalize.TextNormalizer"]
        EntityNormalizer["semantica.normalize.EntityNormalizer"]
        DateNormalizer["semantica.normalize.DateNormalizer"]
        NumberNormalizer["semantica.normalize.NumberNormalizer"]

        TextSplitter["semantica.split.TextSplitter"]
        SemanticChunker["semantica.split.SemanticChunker"]
        EntityAwareChunker["semantica.split.EntityAwareChunker"]
        RelationAwareChunker["semantica.split.RelationAwareChunker"]

        NERExtractor["semantica.semantic_extract.NERExtractor"]
        RelationExtractor["semantica.semantic_extract.RelationExtractor"]
        TripletExtractor["semantica.semantic_extract.TripletExtractor"]
        EventExtractor["semantica.semantic_extract.EventExtractor"]
        CoreferenceResolver["semantica.semantic_extract.CoreferenceResolver"]

        GraphBuilder["semantica.kg.GraphBuilder"]
    end

    LocalFiles --> UnifiedIngest
    WebAPIs --> UnifiedIngest
    Databases --> UnifiedIngest
    Streams --> UnifiedIngest
    CodeRepos --> UnifiedIngest
    Email --> UnifiedIngest
    Parquet --> UnifiedIngest
    Arrow --> UnifiedIngest
    XML --> UnifiedIngest
    PublicAPI --> UnifiedIngest
    Feeds --> UnifiedIngest

    UnifiedIngest --> FileIngestor
    UnifiedIngest --> WebIngestor
    UnifiedIngest --> DBIngestor
    UnifiedIngest --> EmailIngestor
    UnifiedIngest --> ParquetIngestor
    UnifiedIngest --> ArrowIngestor
    UnifiedIngest --> XMLIngestor
    UnifiedIngest --> PublicAPIIngestor
    UnifiedIngest --> FeedIngestor
    UnifiedIngest --> StreamIngestor
    UnifiedIngest --> RepoIngestor

    FileIngestor --> DocumentParser
    WebIngestor --> DocumentParser
    DBIngestor --> DocumentParser
    EmailIngestor --> DocumentParser
    ParquetIngestor --> DocumentParser
    ArrowIngestor --> DocumentParser
    XMLIngestor --> DocumentParser
    PublicAPIIngestor --> DocumentParser
    FeedIngestor --> DocumentParser
    StreamIngestor --> DocumentParser
    RepoIngestor --> DocumentParser

    DocumentParser --> DoclingParser
    DoclingParser --> EncodingHandler
    EncodingHandler --> TextNormalizer
    TextNormalizer --> EntityNormalizer
    EntityNormalizer --> DateNormalizer
    DateNormalizer --> NumberNormalizer
    NumberNormalizer --> TextSplitter

    TextSplitter --> SemanticChunker
    TextSplitter --> EntityAwareChunker
    TextSplitter --> RelationAwareChunker

    SemanticChunker --> NERExtractor
    EntityAwareChunker --> NERExtractor
    RelationAwareChunker --> NERExtractor

    NERExtractor --> RelationExtractor
    RelationExtractor --> TripletExtractor
    TripletExtractor --> EventExtractor
    EventExtractor --> CoreferenceResolver
    CoreferenceResolver --> GraphBuilder
```

Sources: [docs/reference/ingest.md:20-39](), [docs/reference/pipeline.md:50-71](), [semantica/ingest/__init__.py:88-100](), [semantica/ingest/public_api_ingestor.py:1-60](), [docs/reference/normalize.md:30-40](), [docs/reference/split.md:29-37]()

---

## Pipeline Stages & Child Pages

### 2.1. Data Ingestion ([Data Ingestion (semantica.ingest)](#2.1))

The ingestion stage serves as the primary entry point for external data [docs/reference/ingest.md:7-14](). It provides multiple adapters covering local files, cloud storage, web scraping, public and private REST APIs (e.g. `PublicAPIIngestor`), databases, streaming platforms, Git repositories, and email systems [docs/reference/ingest.md:7-14](), [semantica/ingest/public_api_ingestor.py:1-17](). The unified dispatcher `ingest()` automatically detects source types from paths or URLs and routes execution to the appropriate handler while enforcing SSRF protections and rate-limiting controls [docs/reference/ingest.md:12-13](), [semantica/ingest/public_api_ingestor.py:30-60]().

For detailed information on ingestor classes, the unified dispatcher, registry mechanisms, SSRF guards, and optional-import handling, see [Data Ingestion (semantica.ingest)](#2.1).

Sources: [docs/reference/ingest.md:7-38](), [semantica/ingest/public_api_ingestor.py:1-60]()

---

### 2.2. Document Parsing ([Document Parsing (semantica.parse)](#2.2))

Once ingested, complex documents (such as PDF, DOCX, HTML, emails, and source code) are processed by specialized parsing adapters to extract plain text and structural metadata [docs/reference/ingest.md:20-37](). This stage utilizes parsers like `DocumentParser` and `DoclingParser` to yield standardized `SourceDocument` objects that preserve parse provenance for auditing and downstream tracking [docs/reference/ingest.md:20-37]().

For format-specific parsers, configuration management via `ParseConfig`, and provenance details, see [Document Parsing (semantica.parse)](#2.2).

Sources: [docs/reference/ingest.md:20-37](), [semantica/parse/config.py:1-40]()

---

### 2.3. Normalization & Text Splitting ([Normalization & Text Splitting (semantica.normalize / semantica.split)](#2.3))

Before semantic extraction, raw text is standardized to eliminate noise and inconsistencies. The normalization pipeline handles Unicode formatting, whitespace collapse, entity canonicalization via alias maps, date/number parsing, language detection, and encoding repair [docs/reference/normalize.md:7-14](), [semantica/normalize/config.py:1-45](). Following normalization, documents are segmented into chunks using strategies such as recursive chunking, semantic topic-shift detection, and entity/relation-aware boundary adjustments [docs/reference/split.md:7-13]().

For implementation details on normalizers (`NormalizeConfig`) and chunking strategies, see [Normalization & Text Splitting (semantica.normalize / semantica.split)](#2.3).

Sources: [docs/reference/normalize.md:7-40](), [semantica/normalize/config.py:1-45](), [docs/reference/split.md:7-37]()

---

### 2.4. Semantic Extraction ([Semantic Extraction (semantica.semantic_extract)](#2.4))

Semantic extraction transforms normalized text chunks into structured semantic assertions [docs/reference/pipeline.md:50-71](). It applies named entity recognition (NER), relation extraction, triplet generation, and event detection using ML models, pattern matching, and LLM providers governed by centralized configuration parameters (`Config`) with robust validation and fallback chains [docs/reference/pipeline.md:50-71](), [semantica/semantic_extract/config.py:1-40]().

For details on extractors, coreference resolution, validation, caching, batching, and provider configurations, see [Semantic Extraction (semantica.semantic_extract)](#2.4).

Sources: [docs/reference/pipeline.md:50-71](), [semantica/semantic_extract/config.py:1-40]()

---

### 2.5. Pipeline Orchestration ([Pipeline Orchestration (semantica.pipeline)](#2.5))

The entire data flow is managed declaratively through the orchestration framework [docs/reference/pipeline.md:7-27](). It utilizes a Domain-Specific Language (DSL) via `PipelineBuilder`, structural validation via `PipelineValidator`, and concurrent execution control via `ExecutionEngine` and `ParallelismManager` [docs/reference/pipeline.md:20-25]().

### Pipeline Orchestration Architecture

Diagram: Pipeline Orchestration Architecture
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Config Space"]
        PipelineConfig["Pipeline YAML/DSL Definitions"]
    end

    subgraph CodeEntitySpace["Code Entity Space Execution"]
        PipelineBuilder["semantica.pipeline.PipelineBuilder"]
        PipelineValidator["semantica.pipeline.PipelineValidator"]
        ExecutionEngine["semantica.pipeline.ExecutionEngine"]
        ParallelismManager["semantica.pipeline.ParallelismManager"]
        FailureHandler["semantica.pipeline.FailureHandler"]
        ResourceScheduler["semantica.pipeline.ResourceScheduler"]
        PipelineTemplateManager["semantica.pipeline.PipelineTemplateManager"]
    end

    PipelineConfig --> PipelineBuilder
    PipelineBuilder --> PipelineValidator
    PipelineValidator --> ExecutionEngine
    ExecutionEngine --> ParallelismManager
    ExecutionEngine --> FailureHandler
    ExecutionEngine --> ResourceScheduler
    PipelineTemplateManager --> PipelineBuilder
```

Sources: [docs/reference/pipeline.md:16-27]()

For comprehensive documentation on pipeline templates, failure recovery strategies (`FailureHandler`), resource scheduling, and execution provenance, see [Pipeline Orchestration (semantica.pipeline)](#2.5).

Sources: [docs/reference/pipeline.md:16-27]()

---

## Summary

The data ingestion and processing pipeline bridges external data sources to structured knowledge representation [docs/reference/ingest.md:7-14](). Through modular components—ingestors, parsers, normalizers, splitters, extractors, and orchestrators—Semantica provides a scalable framework for Knowledge Graph construction [docs/reference/ingest.md:7-14](), [docs/reference/pipeline.md:7-27]().

For deep dives into individual subsystems, refer to the child pages:
- [Data Ingestion (semantica.ingest)](#2.1)
- [Document Parsing (semantica.parse)](#2.2)
- [Normalization & Text Splitting (semantica.normalize / semantica.split)](#2.3)
- [Semantic Extraction (semantica.semantic_extract)](#2.4)
- [Pipeline Orchestration (semantica.pipeline)](#2.5)

---

# Page: Data Ingestion (semantica.ingest)

# Data Ingestion (semantica.ingest)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs_check.py](docs_check.py)
- [semantica/context/global_retriever.py](semantica/context/global_retriever.py)
- [semantica/ingest/__init__.py](semantica/ingest/__init__.py)
- [semantica/ingest/email_ingestor.py](semantica/ingest/email_ingestor.py)
- [semantica/ingest/feed_ingestor.py](semantica/ingest/feed_ingestor.py)
- [semantica/ingest/methods.py](semantica/ingest/methods.py)
- [semantica/ingest/public_api_ingestor.py](semantica/ingest/public_api_ingestor.py)
- [semantica/ingest/repo_ingestor.py](semantica/ingest/repo_ingestor.py)
- [semantica/ingest/ssrf.py](semantica/ingest/ssrf.py)
- [semantica/ingest/web_ingestor.py](semantica/ingest/web_ingestor.py)
- [semantica/normalize/__init__.py](semantica/normalize/__init__.py)
- [tests/change_management/test_performance.py](tests/change_management/test_performance.py)
- [tests/context/test_soft_floor_node_embeddings.py](tests/context/test_soft_floor_node_embeddings.py)
- [tests/explorer/test_rdf_parser.py](tests/explorer/test_rdf_parser.py)
- [tests/ingest/test_feed_ingestor.py](tests/ingest/test_feed_ingestor.py)
- [tests/ingest/test_notebook_02.py](tests/ingest/test_notebook_02.py)
- [tests/ingest/test_notebook_06.py](tests/ingest/test_notebook_06.py)
- [tests/ingest/test_optional_imports.py](tests/ingest/test_optional_imports.py)
- [tests/ingest/test_public_api_ingestor.py](tests/ingest/test_public_api_ingestor.py)
- [tests/ingest/test_repo_ingestor_commit_filters.py](tests/ingest/test_repo_ingestor_commit_filters.py)
- [tests/ingest/test_web_ingestor.py](tests/ingest/test_web_ingestor.py)
- [tests/test_llm_typesafe.py](tests/test_llm_typesafe.py)
- [tests/test_python_support_policy.py](tests/test_python_support_policy.py)
- [tests/test_security_regression_pr2.py](tests/test_security_regression_pr2.py)

</details>



The `semantica.ingest` module serves as the universal entry point for loading data into the Semantica ecosystem. It provides a standardized interface for acquiring data from over 15 source types, including local files, web content, streams, repositories, email accounts, and enterprise data warehouses. The module combines unified source-type dispatching, method registries, SSRF (Server-Side Request Forgery) protections, and careful optional-import handling to offer a robust, extensible ingestion layer.

Sources: [semantica/ingest/__init__.py:1-128]()

---

## System Architecture

The ingestion framework follows a modular and extensible architecture based on registries and specialized ingestors. Each `Ingestor` class encapsulates the logic for connecting to, retrieving, and converting data from a particular source type or protocol. The central `ingest()` function acts as a dispatcher, routing ingestion requests to the correct specialized ingestor based on input shape, source type hints, or URL/file characteristics.

### Data Flow: Natural Language Space to Code Entity Space

This diagram maps representative external data sources in the "Natural Language Space" to their corresponding Semantica `semantica.ingest` code entities, spanning local files, web URLs, databases, repositories, streams, MCP resources, emails, XML, and pandas DataFrames.

**Title:** General Natural Language Space to Code Entity Space Mapping

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        LocalFile["Local Files (.pdf, .docx, .txt)"]
        WebURL["Web URLs (HTTPS)"]
        SQLDB["SQL Databases (PostgreSQL, MySQL, SQLite)"]
        GitRepo["Git Repositories (GitHub, GitLab)"]
        DataStream["Message Streams (Kafka, RabbitMQ)"]
        MCPResource["MCP Resources (Model Context Protocol)"]
        EmailAccount["Email Accounts (IMAP, POP3)"]
        XMLFile["XML Files (.xml)"]
        PandasDF["Pandas DataFrame"]
    end

    subgraph CodeEntitySpace["Code Entity Space Ingest"]
        FI["FileIngestor"]
        WI["WebIngestor"]
        DI["DBIngestor"]
        RI["RepoIngestor"]
        SI["StreamIngestor"]
        MCPI["MCPIngestor"]
        EI["EmailIngestor"]
        XI["XMLIngestor"]
        PDI["PandasIngestor"]
        
        Dispatcher["ingest"]
    end

    LocalFile --> FI
    WebURL --> WI
    SQLDB --> DI
    GitRepo --> RI
    DataStream --> SI
    MCPResource --> MCPI
    EmailAccount --> EI
    XMLFile --> XI
    PandasDF --> PDI

    FI --> Dispatcher
    WI --> Dispatcher
    DI --> Dispatcher
    RI --> Dispatcher
    SI --> Dispatcher
    MCPI --> Dispatcher
    EI --> Dispatcher
    XI --> Dispatcher
    PDI --> Dispatcher
```

Sources: [semantica/ingest/methods.py:9-65](), [semantica/ingest/__init__.py:88-101]()

---

### Data Flow: Warehouse & Cloud Data Sources to Code Entity Space

Enterprise data warehouse and cloud storage sources are mapped to specialized connectors and ingestor classes that handle those specific storage platforms and formats.

**Title:** Warehouse and Cloud Space to Code Entity Space Mapping

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        S3Bucket["AWS S3 Bucket"]
        GCSBucket["Google Cloud Storage Bucket"]
        AzureBlob["Azure Blob Storage"]
        SnowflakeWarehouse["Snowflake Data Warehouse"]
        DatabricksLakehouse["Databricks Unity Catalog"]
        BigQueryDataset["Google BigQuery Dataset"]
        ParquetFile["Parquet Files (.parquet)"]
        ArrowFile["Arrow/Feather Files (.arrow)"]
        OntologyFile["Ontology Files (OWL, RDF, TTL)"]
    end

    subgraph CodeEntitySpace["Code Entity Space Ingest"]
        CSI["CloudStorageIngestor"]
        SNOWI["SnowflakeIngestor"]
        SNOWC["SnowflakeConnector"]
        DBRI["DatabricksIngestor"]
        DBRC["DatabricksConnector"]
        BQI["BigQueryIngestor"]
        BQC["BigQueryConnector"]
        PI["ParquetIngestor"]
        AI["ArrowIngestor"]
        OI["OntologyIngestor"]
        
        Dispatcher["ingest"]
    end

    S3Bucket --> CSI
    GCSBucket --> CSI
    AzureBlob --> CSI
    SnowflakeWarehouse --> SNOWI
    SNOWI --> SNOWC
    DatabricksLakehouse --> DBRI
    DBRI --> DBRC
    BigQueryDataset --> BQI
    BQI --> BQC
    ParquetFile --> PI
    ArrowFile --> AI
    OntologyFile --> OI

    CSI --> Dispatcher
    SNOWI --> Dispatcher
    DBRI --> Dispatcher
    BQI --> Dispatcher
    PI --> Dispatcher
    AI --> Dispatcher
    OI --> Dispatcher
```

Sources: [semantica/ingest/__init__.py:136-160](), [semantica/ingest/methods.py:9-65]()

---

## Core Components

### The Unified Dispatcher: `ingest()`

The `ingest()` function in `semantica.ingest` serves as the entry point for all ingestion operations. It auto-detects or uses explicit `source_type` hints (e.g., `"file"`, `"web"`, `"database"`) and dispatches the call to the corresponding specialized ingestor method registered in the central ingestion method registry.

Sources: [semantica/ingest/methods.py:148-162](), [semantica/ingest/__init__.py:105]()

### Specialized Ingestors Overview

| Class | Primary Role | Key Methods |
| :--- | :--- | :--- |
| `FileIngestor` | Local and cloud file processing with type auto-detection | `ingest_file()`, `ingest_directory()` |
| `CloudStorageIngestor` | Integration with AWS S3, GCS, and Azure Blob Storage | `list_objects()`, `download_object()` |
| `WebIngestor` | Web scraping, crawling, robots.txt compliance, dynamic content | `ingest_url()`, `crawl_sitemap()`, `crawl_domain()` |
| `PublicAPIIngestor` | No-auth public API ingestion with pre-configured examples | `ingest_public_api()` |
| `FeedIngestor` | RSS/Atom XML feed ingestion and update monitoring | `ingest_feed()` |
| `StreamIngestor` | Real-time stream ingestion from Kafka, RabbitMQ, Kinesis, Pulsar | `ingest_stream()` |
| `RepoIngestor` | Git repositories: cloning, source extraction, commit analysis | `ingest_repository()`, `analyze_commits()` |
| `DBIngestor` | SQL databases via SQLAlchemy with introspection and queries | `ingest_database()`, `execute_query()` |
| `SnowflakeIngestor` | Snowflake warehouse specific table and query ingestion | `ingest_table()` |
| `DatabricksIngestor` | Databricks Unity Catalog and Delta Lake ingestion | `ingest_table()` |
| `BigQueryIngestor` | Google BigQuery datasets and queries | `ingest_table()`, `ingest_query()` |
| `ParquetIngestor` | Apache Parquet files and partitioned tables ingestion | `ingest_file()` |
| `ArrowIngestor` | Apache Arrow IPC format and Feather files ingestion | `ingest_file()` |
| `XMLIngestor` | Safe XML ingestion with validation and metadata extraction | `ingest_file()`, `validate_file()` |
| `EmailIngestor` | IMAP/POP3 email ingestion with attachment and thread analysis | `ingest_email()` |
| `OntologyIngestor` | OWL/RDF/Turtle ontology files parsing and conversion | `ingest_ontology()` |
| `MCPIngestor` | Model Context Protocol resource ingestion for AI models | `ingest_mcp()` |
| `PandasIngestor` | DataFrame, CSV, JSON, and dictionary based ingestion | `ingest_dataframe()`, `from_csv()` |

Sources: [semantica/ingest/__init__.py:88-118](), [semantica/ingest/pandas_ingestor.py:15-23](), [semantica/ingest/repo_ingestor.py:17-26]()

---

## Implementation Details

### Method Registry and Optional-Import Handling

The ingestion framework implements a `MethodRegistry` that maps ingestion method names to function handlers dynamically. This registry supports extensibility for new source types and ingestion strategies via registration methods.

To minimize install overhead and avoid import errors, many ingestors use lazy imports for optional dependencies, including `pyarrow` for Parquet, `lxml` for XML parsing, and `git` (GitPython) for repository handling. If an ingestor is called without the required backend package installed, it raises a descriptive configuration error instructing the user to install the missing optional component [tests/ingest/test_optional_imports.py:109-149](). For instance, `RepoIngestor` probes fail gracefully if `git` is absent [tests/ingest/test_optional_imports.py:151-168](), and `XMLIngestor` similarly validates the presence of `lxml` [tests/ingest/test_optional_imports.py:170-187]().

Sources: [tests/ingest/test_optional_imports.py:48-235]()

### SSRF Protections and Security Safeguards

Web and public API ingestion functions are wrapped with SSRF guards (`request_with_ssrf_guard`) to prevent requests targeted at private IP ranges, loopback addresses, or cloud metadata endpoints [semantica/ingest/public_api_ingestor.py:59-59](). 

Furthermore, repository cloning restricts keyword arguments to a safe subset (`ALLOWED_CLONE_OPTIONS`) and uses thread-safe DNS caching mechanisms [semantica/ingest/repo_ingestor.py:58-82](). Commit history filters (e.g., `max_commits`, `since`, `until`) are parsed and correctly mapped to revision parameters rather than bare positional flags to prevent execution failures [tests/ingest/test_repo_ingestor_commit_filters.py:1-140](). XML parsing utilizes safe parsers (`_SAFE_XML_PARSER` with entity resolution and network access disabled) or `defusedxml` to protect against XML External Entity (XXE) injection and expansion attacks [semantica/ingest/public_api_ingestor.py:33-55](), [tests/ingest/test_public_api_ingestor.py:170-192]().

Sources: [semantica/ingest/public_api_ingestor.py:33-60](), [semantica/ingest/repo_ingestor.py:58-82](), [tests/ingest/test_public_api_ingestor.py:170-192](), [tests/ingest/test_repo_ingestor_commit_filters.py:1-140]()

---

## Pipeline Integration

Ingestion is the pipeline's first operational stage, feeding structured and typed data objects into subsequent parsing, normalization, and extraction phases to build a rich Knowledge Graph.

**Title:** Ingestion Pipeline Execution Sequence

```mermaid
sequenceDiagram
    participant User as "User"
    participant Dispatcher as "ingest"
    participant Ingestor as "FileIngestor"
    participant Output as "FileObject"

    User->>Dispatcher: "ingest('data/report.pdf')"
    Dispatcher->>Ingestor: "ingest_file('data/report.pdf')"
    Ingestor->>Ingestor: "Detect file type & read content"
    Ingestor->>Output: "Construct FileObject (content, metadata)"
    Output-->>User: "Return typed FileObject"
```

Sources: [semantica/ingest/methods.py:148-162](), [semantica/ingest/__init__.py:104-118]()

---

## Summary Diagram

The ingestion dispatch architecture provides a consistent interface that abstracts heterogeneous ingestion sources and their code implementations.

**Title:** Ingestion Dispatch Architecture Overview

```mermaid
graph LR
    ExternalSources["ExternalSources"]
    IngestorClasses["IngestorClasses"]
    ingestDispatcher["ingestDispatcher"]
    TypedOutputObjects["TypedOutputObjects"]

    ExternalSources --> IngestorClasses
    IngestorClasses --> ingestDispatcher
    ingestDispatcher --> TypedOutputObjects
```

Sources: [semantica/ingest/__init__.py:88-118](), [semantica/ingest/methods.py:148-162]()

---

# Page: Document Parsing (semantica.parse)

# Document Parsing (semantica.parse)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [semantica/parse/code_parser.py](semantica/parse/code_parser.py)
- [semantica/parse/docx_parser.py](semantica/parse/docx_parser.py)
- [semantica/parse/email_parser.py](semantica/parse/email_parser.py)
- [semantica/parse/excel_parser.py](semantica/parse/excel_parser.py)
- [semantica/parse/image_parser.py](semantica/parse/image_parser.py)
- [semantica/parse/json_parser.py](semantica/parse/json_parser.py)
- [semantica/parse/media_parser.py](semantica/parse/media_parser.py)
- [semantica/parse/parse_usage.md](semantica/parse/parse_usage.md)
- [semantica/parse/pdf_parser.py](semantica/parse/pdf_parser.py)
- [semantica/parse/structured_data_parser.py](semantica/parse/structured_data_parser.py)
- [semantica/parse/web_parser.py](semantica/parse/web_parser.py)
- [tests/parse/test_docx_textbox.py](tests/parse/test_docx_textbox.py)
- [tests/parse/test_image_parser.py](tests/parse/test_image_parser.py)
- [tests/parse/test_media_parser.py](tests/parse/test_media_parser.py)
- [tests/parse/test_parse_docstring_examples.py](tests/parse/test_parse_docstring_examples.py)
- [tests/parse/test_pdf_pages_default.py](tests/parse/test_pdf_pages_default.py)

</details>



The `semantica.parse` module transforms unstructured and semi-structured documents into unified data structures for downstream processing in the Semantica framework [semantica/parse/__init__.py:1-6](). It provides comprehensive parsing support across a wide range of file formats—covering text extraction, metadata capture, and structured data extraction such as tables—while maintaining an extensible design to handle emerging data types and complex layouts [semantica/parse/__init__.py:4-13]().

## Purpose and Scope

- **Core goal:** Extract text, metadata, tables, pages, and structural elements consistently from a broad set of source formats [semantica/parse/__init__.py:4-7]().
- **Primary classes** covered:
  - `DocumentParser`: The general-purpose format detector and delegate [semantica/parse/__init__.py:73-73]().
  - `DoclingParser`: Enhanced layout analysis for complex documents, leveraging the optional `docling` library [semantica/parse/__init__.py:13-13,79-183]().
  - Format-specific parsers: `PDFParser`, `DOCXParser`, `ExcelParser`, `ImageParser`, `MediaParser`, `EmailParser`, `WebParser`, `HTMLParser`, `JSONParser`, `CSVParser`, `XMLParser`, `CodeParser`, `StructuredDataParser` [semantica/parse/__init__.py:47-58]().
- **Output format:** Normalized dictionary representation containing keys for `full_text`, `metadata`, `pages`, and `tables` [semantica/parse/docx_parser.py:23-26]().

Sources: [semantica/parse/__init__.py:1-13]()

---

## Architecture and Data Flow

The core design pattern in `semantica.parse` uses **format detection and delegation**. The `DocumentParser` acts as a unified facade: it accepts arbitrary input files or streams and routes them to backend parsers specialized by format. For documents with complex multi-column layouts, merged tables, or scanned content, the `DoclingParser` offers higher-fidelity analysis [semantica/parse/docling_parser.py:79-183]().

### Parsing Pipeline Flow Diagram

```mermaid
graph TD
    subgraph "Input_Layer"
        RawFile["RawFile"]
    end

    subgraph "semantica_parse_Module"
        DP["DocumentParser"]
        DL["DoclingParser"]
        EP["EmailParser"]
        CP["CodeParser"]
        IP["ImageParser"]
        MP["MediaParser"]
        WP["WebParser"]
        SDP["StructuredDataParser"]
    end

    subgraph "Format_Specific_Parsers"
        PDFP["PDFParser"]
        DOCXP["DOCXParser"]
        HTMLP["HTMLParser"]
        CSVP["CSVParser"]
        JSONP["JSONParser"]
        ExcelP["ExcelParser"]
        XMLP["XMLParser"]
    end

    subgraph "Output_Structure"
        SD["SourceDocumentDict"]
        FT["full_text"]
        MD["metadata"]
        PG["pages"]
        TB["tables"]
    end

    RawFile --> DP
    RawFile --> WP
    RawFile --> SDP
    RawFile --> EP
    RawFile --> CP
    RawFile --> MP

    DP -->|"Format detection"| PDFP
    DP -->|"Format detection"| DOCXP
    DP -->|"Format detection"| HTMLP
    DP -->|"Format detection"| ExcelP

    WP -->|"HTML/XML/JS"| HTMLP
    SDP -->|"JSON/CSV/XML/YAML"| JSONP
    SDP -->|"JSON/CSV/XML/YAML"| CSVP
    SDP -->|"JSON/CSV/XML/YAML"| XMLP

    RawFile -->|"Complex layouts"| DL

    PDFP --> SD
    DOCXP --> SD
    HTMLP --> SD
    CSVP --> SD
    JSONP --> SD
    ExcelP --> SD
    XMLP --> SD
    EP --> SD
    CP --> SD
    IP --> SD
    MP --> SD
    DL --> SD

    SD --> FT
    SD --> MD
    SD --> PG
    SD --> TB
```

Sources: [semantica/parse/__init__.py:72-82](), [semantica/parse/docling_parser.py:79-183]()

---

## Core Parsers

### DocumentParser

The `DocumentParser` is the primary unified interface for parsing well-formed, machine-readable documents.

**Responsibilities:**
- Auto-detect file format from extension (supports `.pdf`, `.docx`, `.html`, `.txt`, etc.) [semantica/parse/document_parser.py:90-98]().
- Route to specialized sub-parser for the detected format [semantica/parse/document_parser.py:183-194]().
- Provide single file parsing and batch processing with error isolation [semantica/parse/document_parser.py:106-138]().
- Return parsed content in a standardized dictionary format comprising metadata, full text, and optionally pages and tables.

Sources: [semantica/parse/__init__.py:72-73](), [semantica/parse/document_parser.py:45-138]()

### DoclingParser

The `DoclingParser` provides advanced parsing capabilities leveraging the third-party **Docling** library's `DocumentConverter` [semantica/parse/docling_parser.py:4-19](). It is designed especially for:
- Documents with **complex layouts**, such as multi-column PDFs [semantica/parse/docling_parser.py:10-12]().
- Tables with **merged cells** and complicated header structures [semantica/parse/docling_parser.py:11-11]().
- Scanned or image-based PDFs requiring **OCR** support through `PdfPipelineOptions` [semantica/parse/docling_parser.py:15,156-164]().

Sources: [semantica/parse/docling_parser.py:4-183]()

---

## Format-Specific Parsers & Advanced Features

### DOCXParser & Text Box Extraction
`DOCXParser` leverages `python-docx` to extract text, paragraphs, tables, and sections [semantica/parse/docx_parser.py:4-12](). It features specialized helper routines (`_text_boxes`, `_chosen_branch`, `_box_paragraphs`, `_paragraph_lines`, `_paragraph_text`) to inspect `w:txbxContent` within paragraphs [semantica/parse/docx_parser.py:57-186](). This ensures callouts, text boxes, and nested shapes (stored via DrawingML under `mc:Choice` and VML under `mc:Fallback`) are read exactly once in document order without duplication or omission [semantica/parse/docx_parser.py:57-65]().

Sources: [semantica/parse/docx_parser.py:1-194](), [tests/parse/test_docx_textbox.py:1-152]()

### PDFParser & Page Selection Handling
`PDFParser` utilizes `pdfplumber` for text, table, and image extraction [semantica/parse/pdf_parser.py:4-12](). It includes robust argument normalization: omitting the `pages` parameter or passing explicit `pages=None` defaults to iterating over all document pages (`range(len(pdf.pages))`), preventing `TypeError` during method calls like `extract_text()` or `extract_tables()` [semantica/parse/pdf_parser.py:134-141](). Scanned, image-only PDFs lacking a text layer trigger explicit warnings suggesting OCR fallback [semantica/parse/pdf_parser.py:155-171]().

Sources: [semantica/parse/pdf_parser.py:4-185](), [tests/parse/test_pdf_pages_default.py:1-118]()

### ImageParser & Security Limits
`ImageParser` handles metadata extraction and Tesseract OCR via `pytesseract` and PIL [semantica/parse/image_parser.py:4-15](). To secure against untrusted input, it enforces strict bounds:
- Restricts input formats by default to `DEFAULT_ALLOWED_FORMATS` (`PNG`, `JPEG`, `WEBP`, `BMP`), requiring opt-in for TIFF/GIF, and permanently blocking EPS [semantica/parse/image_parser.py:52-60]().
- Binds maximum file sizes (`DEFAULT_MAX_FILE_SIZE = 50MB`) and pixel counts (`DEFAULT_MAX_PIXELS = 89_478_485`) [semantica/parse/image_parser.py:65-79]().
- Protects against decompression/canvas attacks via header inspection helpers (`_webp_canvas_size`, `_png_canvas_size`) [semantica/parse/image_parser.py:82-162]().
- Ensures OCR preprocessing correctly preserves 16-bit grayscale and transparent alpha layers via `_ocr_copy()` [semantica/parse/image_parser.py:165-188]().

Sources: [semantica/parse/image_parser.py:1-189](), [tests/parse/test_image_parser.py:1-173]()

### Additional Format Parsers
- **ExcelParser**: Parses multi-sheet spreadsheets using `pandas` or `openpyxl`, extracting headers, cell data, and workbook metadata [semantica/parse/excel_parser.py:4-18]().
- **MediaParser**: Automatically detects media types (`image`, `audio`, `video`) and coordinates metadata extraction [semantica/parse/media_parser.py:7-13,92-175]().
- **WebParser & HTMLParser**: Parses HTML/XML content, manages link extraction, and supports JavaScript rendering engines [semantica/parse/web_parser.py:7-14]().
- **StructuredDataParser**: Unified wrapper routing JSON, CSV, XML, and YAML payloads through specialized parsers with validation support [semantica/parse/structured_data_parser.py:7-13,69-122]().

Sources: [semantica/parse/excel_parser.py:4-65](), [semantica/parse/media_parser.py:7-175](), [semantica/parse/web_parser.py:7-143](), [semantica/parse/structured_data_parser.py:7-122]()

---

## Output Format: SourceDocument

All document parsers produce a standardized output dictionary comprising consistent top-level keys with typed content that downstream modules consume uniformly [semantica/parse/docling_parser.py:117-118]().

| Key         | Type         | Description                                                        |
|-------------|--------------|--------------------------------------------------------------------|
| `full_text` | `str`        | Complete extracted raw text concatenated from document            |
| `metadata`  | `dict`       | Metadata including document properties like title, author, dates, page count, and format |
| `pages`     | `list[dict]` | Optional per-page content with `page_number`, `text`, `images`, and `tables` fields |
| `tables`    | `list[dict]` | All tables extracted from the document in parsed structured form   |

Sources: [semantica/parse/docling_parser.py:117-118]()

---

## Implementation Details

### Progress Tracking Integration
Parsing operations integrate with `semantica.utils.progress_tracker` to track execution across modules:
- Each parser starts tracking via `start_tracking()` with submodule identifiers [semantica/parse/pdf_parser.py:103-110]().
- Updates report stage progress (e.g., page iteration counts or engine state) [semantica/parse/pdf_parser.py:142-144]().
- Tracking terminates with completion or failure status [semantica/parse/pdf_parser.py:173-181]().

Sources: [semantica/parse/pdf_parser.py:103-181]()

### Error Handling & Validation
- `ValidationError` is raised for invalid files, unsupported file extensions, or size/pixel limit violations [semantica/parse/image_parser.py:44]().
- `ProcessingError` wraps dependency import failures (e.g., missing `pdfplumber`, `docling`, or `openpyxl`) and unexpected runtime parsing exceptions [semantica/parse/excel_parser.py:99-103]().

Sources: [semantica/parse/image_parser.py:44](), [semantica/parse/excel_parser.py:99-103]()

---

## Bridge Diagrams

### Natural Language Space to Code Entities

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NLSystem["UnstructuredDocumentStream"]
    end

    subgraph "CodeEntitySpace"
        DPNode["DocumentParser"]
        DLPNode["DoclingParser"]
        PDFPNode["PDFParser"]
        DOCXPNode["DOCXParser"]
        ExcelPNode["ExcelParser"]
        IPNode["ImageParser"]
        MPNode["MediaParser"]
        EPNode["EmailParser"]
        HTMLPNode["HTMLParser"]
        JSONPNode["JSONParser"]
        CSVPNode["CSVParser"]
        XMLPNode["XMLParser"]
        CPNode["CodeParser"]
        SourceDoc["SourceDocumentDict"]
    end

    NLSystem -->|"routes file based on format"| DPNode
    NLSystem -->|"complex layout and OCR"| DLPNode
    NLSystem -->|"email content"| EPNode
    NLSystem -->|"web content"| HTMLPNode
    NLSystem -->|"structured data"| JSONPNode
    NLSystem -->|"structured data"| CSVPNode
    NLSystem -->|"structured data"| XMLPNode
    NLSystem -->|"code files"| CPNode
    NLSystem -->|"media files"| MPNode

    DPNode -->|"dispatches"| PDFPNode
    DPNode -->|"dispatches"| DOCXPNode
    DPNode -->|"dispatches"| ExcelPNode
    DPNode -->|"dispatches"| HTMLPNode
    DPNode -->|"dispatches"| IPNode

    PDFPNode --> SourceDoc
    DOCXPNode --> SourceDoc
    ExcelPNode --> SourceDoc
    IPNode --> SourceDoc
    MPNode --> SourceDoc
    EPNode --> SourceDoc
    HTMLPNode --> SourceDoc
    JSONPNode --> SourceDoc
    CSVPNode --> SourceDoc
    XMLPNode --> SourceDoc
    CPNode --> SourceDoc
    DLPNode --> SourceDoc
```

Sources: [semantica/parse/__init__.py:72-82](), [semantica/parse/docling_parser.py:79-183]()

---

### Orchestrator to Parsing Code Entities

```mermaid
graph LR
    subgraph "OrchestrationSpace"
        SemanticaClass["Semantica"]
        PipelineBuilder["PipelineBuilder"]
    end

    subgraph "CodeEntitySpace"
        ParserProp["document_parser"]
        DocumentParserClass["DocumentParser"]
        DoclingParserClass["DoclingParser"]
        ParseMethod["parse()"]
        ParsePDFMethod["parse_pdf()"]
        ParseDOCXMethod["parse_docx()"]
        ParseImageMethod["parse_image()"]
        ParseRegistry["semantica.parse.registry"]
        ParseMethodsModule["semantica.parse.methods"]
    end

    SemanticaClass -->|"lazy loads"| ParserProp
    ParserProp -->|"instantiates"| DocumentParserClass
    ParserProp -->|"may instantiate"| DoclingParserClass

    PipelineBuilder -->|"uses registered methods"| ParseRegistry
    ParseRegistry -->|"provides access to"| ParseMethodsModule
    ParseMethodsModule -->|"wraps specific parsers"| ParsePDFMethod
    ParseMethodsModule -->|"wraps specific parsers"| ParseDOCXMethod
    ParseMethodsModule -->|"wraps specific parsers"| ParseImageMethod

    DocumentParserClass -->|"invokes"| ParseMethod
    DoclingParserClass -->|"invokes"| ParseMethod
    ParsePDFMethod -->|"calls"| PDFParser.parse()
    ParseDOCXMethod -->|"calls"| DOCXParser.parse()
    ParseImageMethod -->|"calls"| ImageParser.parse()
```

Sources: [semantica/parse/docling_parser.py:104-181](), [semantica/parse/methods.py:101-112]()

---

# Page: Normalization & Text Splitting (semantica.normalize / semantica.split)

# Normalization & Text Splitting (semantica.normalize / semantica.split)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [semantica/normalize/date_normalizer.py](semantica/normalize/date_normalizer.py)
- [semantica/normalize/number_normalizer.py](semantica/normalize/number_normalizer.py)
- [semantica/split/config.py](semantica/split/config.py)
- [tests/normalize/test_date_normalizer.py](tests/normalize/test_date_normalizer.py)
- [tests/normalize/test_number_normalizer.py](tests/normalize/test_number_normalizer.py)

</details>



## Purpose and Scope

The `semantica.normalize` and `semantica.split` modules form a critical stage in the Semantica data pipeline situated between raw parsed text and semantic extraction. This stage ensures that input text is cleaned, normalized, and partitioned into chunks that retain semantic, entity, and relational context, preventing common context fragmentation failures in downstream Knowledge Graph (KG) construction and retrieval-augmented generation (RAG) workflows.

Sources:
- [semantica/normalize/text_normalizer.py:42-64]()
- [semantica/split/semantic_chunker.py:53-135]()
- [cookbook/introduction/11_Chunking_and_Splitting.ipynb:10-39]()

---

## Normalization Pipeline (`semantica.normalize`)

The normalization pipeline converts raw textual input into a canonical, standardized form suitable for downstream Knowledge Graph extraction and analysis. It systematically handles encoding corrections, text cleaning, and normalization of dates, entities, numbers, and languages.

### Architecture and Data Flow

At the heart of normalization is the `TextNormalizer` class [semantica/normalize/text_normalizer.py:42-128](), which coordinates specialized normalizers in a sequence to produce clean text ready for splitting.

| Normalization Component | Responsibility | Key Class/Function |
|-------------------------|----------------|-------------------|
| Unicode normalization | Standardizes Unicode forms (NFC/NFD/NFKC/NFKD) | `TextNormalizer` [semantica/normalize/text_normalizer.py:42-128]() |
| Whitespace cleaning | Unifies line breaks and whitespace sequences | `WhitespaceNormalizer` [semantica/normalize/text_normalizer.py:83]() |
| Number normalization | Parses formatted numbers, units, currencies, and scientific notation | `NumberNormalizer` [semantica/normalize/number_normalizer.py:42-163]() |
| Date normalization | Parses dates, time zones, relative dates, and temporal expressions | `DateNormalizer` [semantica/normalize/date_normalizer.py:54-164]() |
| Language detection | Identifies source document language with confidence thresholds | `LanguageDetector` [semantica/normalize/language_detector.py:10-28]() |

Sources:
- [semantica/normalize/text_normalizer.py:42-128]()
- [semantica/normalize/number_normalizer.py:42-163]()
- [semantica/normalize/date_normalizer.py:54-164]()

### Number & Quantity Normalization Details

`NumberNormalizer` coordinates the following specialized components:
- `NumberNormalizer`: Standardizes number inputs, handling percentages, scientific notation, and scale suffixes [semantica/normalize/number_normalizer.py:42-163]().
- `UnitConverter`: Handles unit validation, normalization, and dimensional category-safe conversions [semantica/normalize/number_normalizer.py:80](), [tests/normalize/test_number_normalizer.py:30-57]().
- `CurrencyNormalizer`: Maps currency symbols and codes, handles magnitude expansions like `M`, `MM`, `K`, `B`, `T`, and validates codes [semantica/normalize/number_normalizer.py:81](), [tests/normalize/test_number_normalizer.py:58-135]().
- `ScientificNotationHandler`: Parses and formats scientific notation and controls precision [semantica/normalize/number_normalizer.py:82](), [tests/normalize/test_number_normalizer.py:136-162]().

Sources:
- [semantica/normalize/number_normalizer.py:42-163]()
- [tests/normalize/test_number_normalizer.py:1-167]()

### Date & Time Normalization Details

`DateNormalizer` coordinates temporal standardization across multiple formats:
- `DateNormalizer`: Main coordinator supporting ISO8601 parsing, date-only formats, and custom `strftime` strings [semantica/normalize/date_normalizer.py:54-164]().
- `TimeZoneNormalizer`: Handles timezone normalization and UTC conversion, leveraging `zoneinfo` and fallback mechanisms [semantica/normalize/date_normalizer.py:91](), [tests/normalize/test_date_normalizer.py:58-121]().
- `RelativeDateProcessor`: Processes natural language relative expressions like `"3 days ago"` or `"yesterday"` [semantica/normalize/date_normalizer.py:92](), [tests/normalize/test_date_normalizer.py:122-135]().
- `TemporalExpressionParser`: Parses complex temporal expressions and ranges [semantica/normalize/date_normalizer.py:93](), [tests/normalize/test_date_normalizer.py:50-57]().

Sources:
- [semantica/normalize/date_normalizer.py:54-187]()
- [tests/normalize/test_date_normalizer.py:1-137]()

---

### Diagram: Normalization Pipeline Execution Flow

This diagram illustrates the data flow for normalization bridging natural language space to code execution entities within `semantica.normalize`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RAW["RawTextDocument"]
    end

    subgraph "CodeEntitySpace"
        TN["TextNormalizer.normalize_text()"]
        UN["UnicodeNormalizer.normalize_unicode()"]
        WN["WhitespaceNormalizer.normalize_whitespace()"]
        SC["TextCleaner.clean_text()"]
        NN["NumberNormalizer.normalize_number()"]
        DN["DateNormalizer.normalize_date()"]
        LD["LanguageDetector.detect()"]
    end

    RAW --> TN
    TN --> UN
    UN --> WN
    WN --> SC
    SC --> NN
    NN --> DN
    DN --> LD
    LD --> CANON["CanonicalTextRepresentation"]
```

Sources:
- [semantica/normalize/text_normalizer.py:120-155]()
- [semantica/normalize/number_normalizer.py:91-163]()
- [semantica/normalize/date_normalizer.py:103-164]()

---

## Text Splitting Strategies (`semantica.split`)

Robust text splitting manages large documents within LLM context windows while preserving semantic cohesion and graph-related contexts. Semantica implements multiple text chunking strategies exposed via a unified interface [cookbook/introduction/11_Chunking_and_Splitting.ipynb:74-78](), augmented by specialized chunkers.

### Splitting Configuration Management (`SplitConfig`)

The `SplitConfig` class in `semantica.split.config` provides centralized configuration management supporting environment variables (`SPLIT_CHUNK_SIZE`, `SPLIT_CHUNK_OVERLAP`, `SPLIT_DEFAULT_METHOD`), configuration files (YAML, JSON, TOML), and programmatic setup with priority fallback chains [semantica/split/config.py:49-156]().

Sources:
- [semantica/split/config.py:49-156]()

### Splitting Methods Overview

| Method | Best For | Implementation Reference |
|--------|----------|-------------------------|
| `recursive` | General-purpose default with separator hierarchy | [semantica/split/methods.py:162-175]() |
| `sentence` | Conversational text and QA boundary preservation | [semantica/split/methods.py:66-66]() |
| `token` | Token-limited splitting for LLM contexts | [semantica/split/methods.py:65-65]() |
| `semantic_transformer` | RAG systems where topic coherence matters | [semantica/split/methods.py:70-70]() |
| `entity_aware` | Named Entity Recognition pipelines and GraphRAG | [semantica/split/methods.py:137-145]() |
| `relation_aware` | Knowledge Graph construction preserving triplets | [semantica/split/methods.py:220-234]() |
| `sliding_window` | Dense bi-encoder retrieval chunks | [semantica/split/sliding_window_chunker.py:39-94]() |
| `structural` | Documents with explicit heading hierarchy | [semantica/split/structural_chunker.py:1-50]() |
| `hierarchical` | Multi-level hierarchical chunking | [semantica/split/methods.py:76-76]() |

Sources:
- [semantica/split/config.py:49-156]()
- [semantica/split/semantic_chunker.py:53-135]()

---

### Diagram: Text Splitting & Chunking Architecture

The following diagram shows how the core splitting interface delegates calls to specific chunkers bridging the natural language representation to code entity functions.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CANON["CanonicalText"]
    end

    subgraph "CodeEntitySpace"
        TS["TextSplitter.split()"]
        CFG["SplitConfig.get()"]
        SC["SemanticChunker._chunk_with_spacy()"]
        SW["SlidingWindowChunker.chunk()"]
        EAC["EntityAwareChunker.chunk()"]
        RAC["RelationAwareChunker.chunk()"]
    end

    subgraph "OutputSpace"
        CH["List[Chunk]"]
    end

    CANON --> TS
    TS --> CFG
    CFG --> SC
    CFG --> SW
    CFG --> EAC
    CFG --> RAC
    SC --> CH
    SW --> CH
    EAC --> CH
    RAC --> CH
```

Sources:
- [semantica/split/semantic_chunker.py:97-135]()
- [semantica/split/sliding_window_chunker.py:76-137]()
- [semantica/split/config.py:115-137]()

---

## Provenance Tracking Integration

Proper provenance tracking is integrated into the chunking process ensuring traceability of chunks back to the original source document and its offsets. The provenance manager tracks parent-child chunk relationships for lineage and versioning [semantica/split/provenance_tracker.py:72-117](). The `ProvenanceTracker` leverages `semantica.provenance.ProvenanceManager` for W3C PROV-O compliance and audit-grade tracking, while maintaining backward compatibility [semantica/split/provenance_tracker.py:72-78]().

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        DOC["SourceDocument"]
    end

    subgraph "CodeEntitySpace"
        SPLITTER["TextSplitter.split()"]
        CHUNKS["Chunks[List[Chunk]]"]
        PM["ProvenanceTracker.track_chunk()"]
        UPM["UnifiedProvenanceManager.track_chunk()"]
    end

    DOC --> SPLITTER
    SPLITTER --> CHUNKS
    CHUNKS --> PM
    PM -- "Delegates if enabled" --> UPM
```

Sources:
- [semantica/split/provenance_tracker.py:72-117]()
- [semantica/split/provenance_tracker.py:118-169]()

---

## Usage Example

```python
from semantica.normalize import TextNormalizer
from semantica.split import TextSplitter

# 1. Normalize raw text
normalizer = TextNormalizer(case="preserve")
clean_text = normalizer.normalize_text("  Apple Inc. reported $1.2B revenue...  ")

# 2. Split normalized text while preserving entity boundaries
splitter = TextSplitter(
    method="entity_aware",
    chunk_size=500,
    chunk_overlap=50
)
chunks = splitter.split(clean_text)

for chunk in chunks:
    print(f"Chunk [{chunk.start_index}:{chunk.end_index}]: {chunk.text}")
```

Sources:
- [semantica/normalize/text_normalizer.py:42-128]()
- [cookbook/introduction/11_Chunking_and_Splitting.ipynb:105-124]()

---

# Page: Semantic Extraction (semantica.semantic_extract)

# Semantic Extraction (semantica.semantic_extract)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/llms.md](docs/reference/llms.md)
- [semantica/conflicts/config.py](semantica/conflicts/config.py)
- [semantica/deduplication/config.py](semantica/deduplication/config.py)
- [semantica/embeddings/config.py](semantica/embeddings/config.py)
- [semantica/export/config.py](semantica/export/config.py)
- [semantica/ingest/config.py](semantica/ingest/config.py)
- [semantica/kg/config.py](semantica/kg/config.py)
- [semantica/normalize/config.py](semantica/normalize/config.py)
- [semantica/ontology/config.py](semantica/ontology/config.py)
- [semantica/parse/config.py](semantica/parse/config.py)
- [semantica/semantic_extract/config.py](semantica/semantic_extract/config.py)
- [semantica/semantic_extract/providers.py](semantica/semantic_extract/providers.py)
- [tests/semantic_extract/test_llm_provider_keyword_reaches_factory.py](tests/semantic_extract/test_llm_provider_keyword_reaches_factory.py)
- [tests/semantic_extract/test_openai_stream_disabled.py](tests/semantic_extract/test_openai_stream_disabled.py)

</details>



The `semantica.semantic_extract` module is the core subsystem responsible for extracting structured semantic information from unstructured text, forming the foundational input for knowledge graph construction `[semantica/semantic_extract/__init__.py:1-6]`. It supports a comprehensive extraction pipeline encompassing named entity recognition, relation extraction, triplet extraction, event detection, coreference resolution, semantic network extraction, and extraction validation `[semantica/semantic_extract/__init__.py:8-17]`. It is designed for robustness using fallback chains, ensemble voting, batch processing, and an extensible LLM provider system `[semantica/semantic_extract/__init__.py:18-19]`.

Sources:  
`[semantica/semantic_extract/__init__.py:1-19]()`

---

## Extraction Pipeline Architecture

The extraction system operates as a progressive pipeline, where raw text is transformed through multiple specialized extractors into structured semantic entities that can be easily converted into a knowledge graph. It supports batch processing with provenance tracking for large-scale workflows `[semantica/semantic_extract/__init__.py:18-19]`.

### Data Flow and Component Mapping

The following diagram maps the natural language processing flow into the corresponding classes and modules responsible for extraction, bridging natural language spaces to code entity space identifiers:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        raw_text["RawTextDocument"]
        tokens["SentencesAndTokens"]
    end

    subgraph "ExtractionLogic (semantica.semantic_extract)"
        ner["NERExtractor\n(semantica.semantic_extract.ner_extractor.NERExtractor)"]
        rel["RelationExtractor\n(semantica.semantic_extract.relation_extractor.RelationExtractor)"]
        trip["TripletExtractor\n(semantica.semantic_extract.triplet_extractor.TripletExtractor)"]
        event["EventDetector\n(semantica.semantic_extract.event_detector.EventDetector)"]
        net["SemanticNetworkExtractor\n(semantica.semantic_extract.semantic_network_extractor.SemanticNetworkExtractor)"]
        coref["CoreferenceResolver\n(semantica.semantic_extract.coreference_resolver.CoreferenceResolver)"]
    end

    subgraph "CodeEntitySpace (semantica.semantic_extract.types)"
        entity["Entity\n(semantica.semantic_extract.types.Entity)"]
        relation["Relation\n(semantica.semantic_extract.types.Relation)"]
        triplet["Triplet\n(semantica.semantic_extract.types.Triplet)"]
        evt_obj["Event\n(semantica.semantic_extract.event_detector.Event)"]
        semantic_net["SemanticNetwork\n(semantica.semantic_extract.semantic_network_extractor.SemanticNetwork)"]
        coref_chain["CoreferenceChain\n(semantica.semantic_extract.coreference_resolver.CoreferenceChain)"]
    end

    raw_text --> tokens
    tokens --> ner
    ner --> entity
    tokens --> rel
    entity --> rel
    rel --> relation
    tokens --> trip
    trip --> triplet
    tokens --> event
    event --> evt_obj
    tokens --> net
    net --> semantic_net
    tokens --> coref
    entity --> coref
    coref --> coref_chain
```

Sources:  
`[semantica/semantic_extract/ner_extractor.py:84-140]()`,  
`[semantica/semantic_extract/relation_extractor.py:81-155]()`,  
`[semantica/semantic_extract/triplet_extractor.py:82-147]()`,  
`[semantica/semantic_extract/event_detector.py:1-43]()`,  
`[semantica/semantic_extract/semantic_network_extractor.py:1-39]()`,  
`[semantica/semantic_extract/coreference_resolver.py:1-43]()`

---

## Core Extractors in Detail

### NERExtractor (Named Entity Recognition)

The `NERExtractor` identifies named entities such as persons, organizations, locations, dates, etc., from text with confidence scoring and extraction method metadata `[semantica/semantic_extract/ner_extractor.py:89-157]`. It supports multiple extraction methods: pattern and regex-based, rule-based, ML-based using spaCy (default), HuggingFace transformer models, and LLM-based extraction using providers like OpenAI or Groq `[semantica/semantic_extract/ner_extractor.py:8-15]`.  

- **Merge Strategies:** Explicit strategies include:
  - `"fallback"`: try methods one by one until one produces results,
  - `"union"`: combine entity sets from all methods,
  - `"consensus"`: require minimum votes/agreement among methods `[semantica/semantic_extract/ner_extractor.py:97-104]`.
- **Confidence Scoring:** Combines method confidence and semantic similarity between predicted and user-requested entity types, using:
  
  ```
  Score = 0.5 * Method_Confidence + 0.5 * Type_Similarity_Score
  ```
  
  where semantic similarity incorporates exact matches, synonyms, substring overlaps, and semantic embeddings for similarity-based scoring `[semantica/semantic_extract/ner_extractor.py:23-27]`.  
- **Fallback Chains:** Supports robust fallback chains to guarantee results: e.g., ML → Pattern → Last Resort capitalized word heuristic `[semantica/semantic_extract/ner_extractor.py:38-39]`.  
- **Batch Processing & Entity Grouping:** Supports batch extraction and entity classification/grouping `[semantica/semantic_extract/ner_extractor.py:44-45]`.

**Example usage:**

```python
from semantica.semantic_extract import NERExtractor

# ML method (default)
extractor = NERExtractor(method="ml", model="en_core_web_sm")
entities = extractor.extract_entities("Apple Inc. was founded in 1976.")

# LLM method
extractor = NERExtractor(method="llm", provider="openai", llm_model="gpt-4")
entities = extractor.extract_entities("Apple Inc. was founded in 1976.")

# Fallback chain
extractor = NERExtractor(method=["llm", "pattern"])
entities = extractor.extract_entities("Apple Inc. was founded in 1976.")
```

Sources:  
`[semantica/semantic_extract/ner_extractor.py:1-159]()`

---

### RelationExtractor

The `RelationExtractor` identifies semantic relationships between entities (e.g., `founded_by`, `located_in`, `works_for`) using multiple methods `[semantica/semantic_extract/relation_extractor.py:1-45]`:

- **Supported Methods:**
  - `"pattern"`: predefined regex patterns for common relation expressions (default),
  - `"regex"`: advanced regex,
  - `"cooccurrence"`: proximity-based,
  - `"dependency"`: dependency parsing using spaCy,
  - `"huggingface"`: transformer-based relation models,
  - `"llm"`: large language model extraction `[semantica/semantic_extract/relation_extractor.py:8-14]`.
- **Bidirectional Relations:** Configurable to extract relations in both directions `[semantica/semantic_extract/relation_extractor.py:83-105]`.
- **Regex Relation Patterns:** Includes common natural language templates for relations like "was founded by", "is located in" etc `[semantica/semantic_extract/relation_extractor.py:135-150]`.
- **Fallback Chains:** Similar fallback mechanism as in `NERExtractor` for robustness `[semantica/semantic_extract/relation_extractor.py:38-45]`.

**Example usage:**

```python
from semantica.semantic_extract import RelationExtractor

# Using pattern method (default)
extractor = RelationExtractor(method="pattern")
relations = extractor.extract_relations("Apple was founded by Steve Jobs.", entities)

# Using dependency parsing
extractor = RelationExtractor(method="dependency", model="en_core_web_sm")
relations = extractor.extract_relations("Apple was founded by Steve Jobs.", entities)

# Fallback chain
extractor = RelationExtractor(method=["llm", "dependency", "pattern"])
relations = extractor.extract_relations("Apple was founded by Steve Jobs.", entities)
```

Sources:  
`[semantica/semantic_extract/relation_extractor.py:1-45]()`,  
`[semantica/semantic_extract/relation_extractor.py:81-155]()`

---

### TripletExtractor

The `TripletExtractor` provides extraction of RDF triplets `(subject, predicate, object)` from text or from supplied named entities and relations `[semantica/semantic_extract/triplet_extractor.py:1-43]`.

- **Supported Methods:**
  - `"pattern"`: pattern matching from relations (default),
  - `"ml"`: spaCy dependency-based extraction,
  - `"rules"`: rule-based linguistic extraction,
  - `"huggingface"`: transformer models,
  - `"llm"`: LLM-based extraction `[semantica/semantic_extract/triplet_extractor.py:8-14]`.
- **Internal Coordination:** Internally uses `NERExtractor` and `RelationExtractor` if entities or relations are not passed externally. These extractors share `method` configuration for consistency `[semantica/semantic_extract/triplet_extractor.py:128-134]`.
- **Validation and Serialization:** Supports validation using `TripletValidator` and serialization into RDF formats: Turtle, N-Triples, JSON-LD, XML via `RDFSerializer` `[semantica/semantic_extract/triplet_extractor.py:145-149]`.

**Example usage:**

```python
from semantica.semantic_extract import TripletExtractor

# Pattern method (default)
extractor = TripletExtractor(method="pattern")
triplets = extractor.extract_triplets(text, entities, relations)

# LLM method
extractor = TripletExtractor(method="llm", provider="openai", llm_model="gpt-4")
triplets = extractor.extract_triplets(text, entities, relations)

# Serialize triplets to Turtle RDF
rdf = extractor.serialize_triplets(triplets, format="turtle")
```

Sources:  
`[semantica/semantic_extract/triplet_extractor.py:82-153]()`

---

### EventDetector, CoreferenceResolver & SemanticNetworkExtractor

- **EventDetector**: Extracts events with participants, temporal context, and location using event classifiers and temporal processors. Outputs typed `Event` objects `[semantica/semantic_extract/__init__.py:25-70]`.
- **CoreferenceResolver**: Identifies and clusters entity mentions and resolves pronouns into coreference chains for canonical entity references `[semantica/semantic_extract/__init__.py:73-78]`.
- **SemanticNetworkExtractor**: Builds semantic network graphs with `SemanticNode` and `SemanticEdge` objects, used for ontology and semantic role analysis `[semantica/semantic_extract/__init__.py:94-100]`.

Sources:  
`[semantica/semantic_extract/__init__.py:50-100]()`

---

## Configuration & Optimization (`semantica.semantic_extract.config`)

Centralized configuration management is handled via the `Config` class `[semantica/semantic_extract/config.py:50-71]`. It supports loading parameters from YAML, JSON, TOML files, environment variables, and programmatic updates `[semantica/semantic_extract/config.py:53-73]`.

Key optimization defaults and environment variable overrides include:
- `enable_cache`: Boolean flag (`SEMANTICA_CACHE_ENABLED`) `[semantica/semantic_extract/config.py:59,139-141]`
- `cache_backend`: `"memory"` or `"sqlite"` (`SEMANTICA_CACHE_BACKEND`) `[semantica/semantic_extract/config.py:62-65,120-123]`
- `cache_path`: Persistent database path (`SEMANTICA_CACHE_PATH`) `[semantica/semantic_extract/config.py:63-66,120-123]`
- `cache_ttl` & `cache_size` (`SEMANTICA_CACHE_TTL`, `SEMANTICA_CACHE_SIZE`) `[semantica/semantic_extract/config.py:60-61,128-137]`
- `max_workers` & `batch_size` for parallel and batched execution `[semantica/semantic_extract/config.py:67-70]`

Sources:  
`[semantica/semantic_extract/config.py:1-171]()`

---

## Fallback Chains, Ensemble Voting & Validation

The extractors support *fallback chains*, allowing a prioritized list of methods to be attempted in order until a non-empty result is produced. This greatly improves robustness in real-world scenarios where some methods or providers may fail or be unavailable `[semantica/semantic_extract/ner_extractor.py:38-39]`.

### Execution Pipeline with Caching and Validation

The diagram below illustrates the fallback execution workflow alongside caching and validation, bridging natural language input strings to structured code entities:

```mermaid
graph TD
    subgraph "NaturalLanguageInput"
        input_text["UnstructuredTextString"]
    end

    subgraph "ExecutionPipeline"
        fallback_exec["FallbackOrchestrator\n(NERExtractor / RelationExtractor)"]
        primary_method["PrimaryMethod\n(extract_entities_llm)"]
        fallback_method["FallbackMethod\n(extract_entities_ml)"]
        last_resort["LastResortHeuristic\n(CapitalizedWordHeuristic)"]
    end

    subgraph "CodeValidationSpace"
        validator["ExtractionValidator\n(ExtractionValidator)"]
        cache_layer["ExtractionCache\n(ExtractionCache / SqliteCacheBackend)"]
        typed_entities["EntityList\n(Entity)"]
    end

    input_text --> fallback_exec
    fallback_exec --> cache_layer
    cache_layer --> primary_method
    primary_method --> fallback_method
    fallback_method --> last_resort
    primary_method --> validator
    fallback_method --> validator
    last_resort --> validator
    validator --> typed_entities
```

Key points:

- The fallback orchestrator tries extraction methods sequentially `[semantica/semantic_extract/ner_extractor.py:38-39]`.
- Extraction results are cached by `ExtractionCache` using secure hashing and persistent storage to prevent redundant computation or external API calls `[semantica/semantic_extract/cache.py:8-15]`.
- Extracted entities, relations, or triplets undergo validation for quality assurance through `ExtractionValidator` `[semantica/semantic_extract/__init__.py:106-107]`.
- Last resort heuristics guarantee extraction output by applying simple heuristics like capitalized word detection `[semantica/semantic_extract/ner_extractor.py:28-28]`.

Sources:  
`[semantica/semantic_extract/ner_extractor.py:28-39]()`,  
`[semantica/semantic_extract/cache.py:8-15]()`,  
`[semantica/semantic_extract/__init__.py:106-107]()`

---

## LLM Providers and Model Integration

The extraction pipeline supports multiple LLM and transformer providers abstracted by a unified interface to enable flexible backend swapping `[semantica/semantic_extract/providers.py:4-6]`.

- **BaseProvider:** Abstract base class defining essential interfaces: `generate()` for plain text and `generate_structured()` for JSON outputs `[semantica/semantic_extract/providers.py:148-172]`.
- **Concrete Implementations:**  
  - OpenAI API (GPT-3.5, GPT-4),  
  - Google Gemini,  
  - Groq,  
  - Anthropic Claude,  
  - Ollama (local models),  
  - HuggingFace transformers (local LLMs and task-specific models) `[semantica/semantic_extract/providers.py:8-15]`.
- **ResponseText Metadata:** `ResponseText` extends `str` to carry provider response token usage (`usage`) and cost (`cost`) metadata without mutating provider instances, keeping metrics scoped per request `[semantica/semantic_extract/providers.py:148-170]`.
- **Non-Streaming Enforcement:** OpenAI requests explicitly enforce `stream=False` to ensure parsers can reliably read `response.choices[0]` off a complete response object regardless of gateway defaults `[tests/semantic_extract/test_openai_stream_disabled.py:1-7]`.
- **JSON Extraction:** Internal function `_extract_first_json_value()` scans LLM output for well-formed JSON objects or arrays safely, handling nested structures and embedded strings, improving structured extraction robustness `[semantica/semantic_extract/providers.py:93-144]`.

**Provider creation example:**

```python
from semantica.semantic_extract.providers import create_provider

provider = create_provider("openai", model="gpt-4")
response = provider.generate("Extract entities from this text.")
```

Sources:  
`[semantica/semantic_extract/providers.py:1-181]`,  
`[tests/semantic_extract/test_openai_stream_disabled.py:1-68]()`

---

## Batch Processing, Provenance & Caching

- **Batch Processing:** Extraction methods support processing multiple documents or text chunks by using multi-threading (`ThreadPoolExecutor`) for concurrency and progress tracking to communicate progress over large data sets `[semantica/semantic_extract/methods.py:110-116]`.
- **Provenance Metadata:** Extraction outputs can carry batch metadata such as `batch_index` and `document_id` for source tracking and reproducibility across pipeline stages `[semantica/semantic_extract/__init__.py:18-19]`.
- **ExtractionCache:** Implements thread-safe, pluggable caching with namespaces for entities, relations, and triplets `[semantica/semantic_extract/cache.py:8-15]`. Backends include:
  - In-memory LRU cache with TTL `[semantica/semantic_extract/cache.py:19-19]`,
  - SQLite persistent cache with secure directory and permission management leveraging `$XDG_CACHE_HOME` or `~/.cache` to avoid insecure temp files `[semantica/semantic_extract/methods.py:149-164]`, `[semantica/semantic_extract/cache.py:20-20]`.

This caching prevents redundant calls to computationally expensive or rate-limited LLM APIs and speeds up repeat queries `[semantica/semantic_extract/cache.py:4-6]`.

Sources:  
`[semantica/semantic_extract/methods.py:110-164]()`,  
`[semantica/semantic_extract/cache.py:1-21]()`

---

## Summary Table of Major Classes and Roles

| Class / Module          | Description                                    | Location (file:lines)                    |
|------------------------|------------------------------------------------|-----------------------------------------|
| `NERExtractor`          | Named entity recognition with multiple methods | `[semantica/semantic_extract/ner_extractor.py:94-144]()` |
| `RelationExtractor`     | Typed relation extraction with regex and ML    | `[semantica/semantic_extract/relation_extractor.py:81-115]()` |
| `TripletExtractor`      | RDF triplet extraction and serialization        | `[semantica/semantic_extract/triplet_extractor.py:84-119]()` |
| `EventDetector`         | Event detection with participant and temporal info | `[semantica/semantic_extract/event_detector.py:1-43]()`  |
| `CoreferenceResolver`   | Coreference resolution and entity mention linking | `[semantica/semantic_extract/coreference_resolver.py:1-43]()` |
| `SemanticNetworkExtractor` | Semantic network graph extraction and export  | `[semantica/semantic_extract/semantic_network_extractor.py:1-39]()` |
| `ExtractionValidator`   | Validation of extraction outputs                 | `[semantica/semantic_extract/extraction_validator.py:1-50]()` |
| `BaseProvider`          | Unified LLM and transformer model provider system | `[semantica/semantic_extract/providers.py:148-172]()` |
| `Config`                | Centralized extraction and optimization config  | `[semantica/semantic_extract/config.py:50-71]()` |
| `ExtractionCache`       | Caching layer for extraction results             | `[semantica/semantic_extract/cache.py:17-21]()` |

Sources:  
`[semantica/semantic_extract/ner_extractor.py:94-144]()`,  
`[semantica/semantic_extract/relation_extractor.py:81-115]()`,  
`[semantica/semantic_extract/triplet_extractor.py:84-119]()`,  
`[semantica/semantic_extract/event_detector.py:1-43]()`,  
`[semantica/semantic_extract/coreference_resolver.py:1-43]()`,  
`[semantica/semantic_extract/semantic_network_extractor.py:1-39]()`,  
`[semantica/semantic_extract/extraction_validator.py:1-50]()`,  
`[semantica/semantic_extract/providers.py:148-172]()`,  
`[semantica/semantic_extract/config.py:50-71]()`,  
`[semantica/semantic_extract/cache.py:17-21]()`

---

# Page: Pipeline Orchestration (semantica.pipeline)

# Pipeline Orchestration (semantica.pipeline)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [semantica/conflicts/config.py](semantica/conflicts/config.py)
- [semantica/core/orchestrator.py](semantica/core/orchestrator.py)
- [semantica/deduplication/config.py](semantica/deduplication/config.py)
- [semantica/embeddings/config.py](semantica/embeddings/config.py)
- [semantica/export/config.py](semantica/export/config.py)
- [semantica/ingest/config.py](semantica/ingest/config.py)
- [semantica/kg/config.py](semantica/kg/config.py)
- [semantica/normalize/config.py](semantica/normalize/config.py)
- [semantica/ontology/config.py](semantica/ontology/config.py)
- [semantica/parse/config.py](semantica/parse/config.py)
- [semantica/semantic_extract/config.py](semantica/semantic_extract/config.py)
- [semantica/server.py](semantica/server.py)
- [tests/core/test_build_knowledge_base_repeat.py](tests/core/test_build_knowledge_base_repeat.py)
- [tests/test_server_build.py](tests/test_server_build.py)

</details>



The purpose of this page is to cover the `semantica.pipeline` subsystem, which provides a comprehensive framework to compose, validate, execute, and monitor multi-step data processing workflows [semantica/pipeline/pipeline_builder.py:1-31](). It transforms modular components such as ingestors, parsers, extractors, and storage backends into fault-tolerant, parallelized, and reproducible production pipelines [docs/guides/pipeline.md:1-50]().

Sources: [semantica/pipeline/pipeline_builder.py:1-31](), [docs/guides/pipeline.md:1-50]()

---

## Pipeline Composition (PipelineBuilder DSL)

The `PipelineBuilder` class implements a fluent Domain-Specific Language (DSL) for building complex pipelines as Directed Acyclic Graphs (DAGs) of steps, where each step represents a discrete processing unit such as ingesting, parsing, extracting, or storing data [semantica/pipeline/pipeline_builder.py:83-186]().

### Key Classes and Concepts

| Class | Role | Source Lines |
|-------|------|--------------|
| `PipelineBuilder` | DSL for defining pipeline steps, configuring them, managing dependencies, and setting parallelism before building final `Pipeline` objects. | [semantica/pipeline/pipeline_builder.py:83-186]() |
| `Pipeline` | Dataclass that describes the pipeline: its name, list of ordered `PipelineStep`s, global config, and arbitrary metadata. | [semantica/pipeline/pipeline_builder.py:73-80]() |
| `PipelineStep` | Dataclass that defines an individual step in the pipeline, including `name`, `step_type`, configuration settings, dependencies, function handler, execution status, and parallelism flags. | [semantica/pipeline/pipeline_builder.py:55-71]() |
| `StepStatus` | Enum for tracking the lifecycle of pipeline steps with states such as `PENDING`, `RUNNING`, `COMPLETED`, `FAILED`, and `SKIPPED`. | [semantica/pipeline/pipeline_builder.py:45-53]() |
| `PipelineSerializer` | Serialization utility to convert pipelines to/from dictionary or JSON format, stripping runtime-only handler references for persistence. | [tests/pipeline/test_pipeline_serializer.py:1-103]() |

### Building Pipelines

- Steps are added via the `add_step()` method of `PipelineBuilder`, specifying a unique step name, step type, optional handler function, and configuration parameters [semantica/pipeline/pipeline_builder.py:120-161]().
- Dependencies between steps are declared explicitly with `connect_steps(from_step, to_step)`, where the target step depends on the source step completing first [semantica/pipeline/pipeline_builder.py:163-185]().
- Parallelism can be set globally for the pipeline with `set_parallelism(level)` which accepts only positive integers [semantica/pipeline/pipeline_builder.py:187-206]().
- When ready, `build(name)` finalizes the pipeline into a `Pipeline` object with validation and error checking [semantica/pipeline/pipeline_builder.py:208-217]().

Sources: [semantica/pipeline/pipeline_builder.py:33-217](), [docs/guides/pipeline.md:1-50](), [tests/pipeline/test_pipeline.py:1-188]()

---

## Pipeline Execution Engine (ExecutionEngine)

The `ExecutionEngine` is responsible for executing `Pipeline` instances by orchestrating step execution with dependency resolution, parallelism support, failure recovery, resource management, and progress tracking [semantica/pipeline/execution_engine.py:83-199]().

### Execution Lifecycle

- Upon receiving a `Pipeline`, the `ExecutionEngine` performs a topological sort of the steps according to dependencies [docs/guides/pipeline.md:135-136]().
- Each step's handler is invoked with the combined outputs of all its upstream dependencies passed as `data` and the step's config as keyword arguments [docs/guides/pipeline.md:55-65]().
- Step execution statuses are updated on progress via `ProgressTracker` integration [semantica/pipeline/execution_engine.py:117-146]().
- Independent steps marked as `parallel_safe` are run concurrently in coordination with `ParallelismManager` [tests/pipeline/test_pipeline_parallel.py:98-202]().
- The `ResourceScheduler` tracks resource usage if configured to allocate CPUs, memory, or GPUs per pipeline run [semantica/pipeline/execution_engine.py:192-194]().

### Execution Output

- After completion, the engine returns an `ExecutionResult` dataclass containing `success`, `output`, `errors`, `metrics`, and `metadata` [semantica/pipeline/execution_engine.py:72-81]().

Sources: [semantica/pipeline/execution_engine.py:33-200](), [docs/guides/pipeline.md:51-146](), [tests/pipeline/test_pipeline.py:1-188]()

---

## Parallelism and Resource Management

### ParallelismManager

The `ParallelismManager` coordinates parallel execution of pipeline tasks and operations using thread or process pools [semantica/pipeline/parallelism_manager.py:67-195](). It handles task prioritization, error containment, and worker limits (`max_workers`) [semantica/pipeline/parallelism_manager.py:79-101](). Only steps marked `parallel_safe=True` execute concurrently within dependency layers [tests/pipeline/test_pipeline_parallel.py:98-202]().

### ResourceScheduler

The `ResourceScheduler` manages system resource allocation (CPU cores, memory in GB, disk, GPU) using `psutil` discovery and a thread-safe `threading.RLock` to prevent deadlocks during nested allocations [semantica/pipeline/resource_scheduler.py:77-113](). Insufficient resources trigger a `ValidationError` [tests/test_resource_scheduler_deadlock.py:59-74]().

Sources: [semantica/pipeline/parallelism_manager.py:67-195](), [semantica/pipeline/resource_scheduler.py:30-210](), [tests/pipeline/test_pipeline_parallel.py:18-202](), [tests/test_resource_scheduler_deadlock.py:1-126]()

---

## Failure Handling and Retry Strategies

The `FailureHandler` module manages error recovery during step execution [semantica/pipeline/failure_handler.py:1-80](). It supports exponential, linear, and fixed backoff retry strategies through `RetryPolicy` definitions, evaluating error severities to determine whether to retry, skip, or abort the pipeline [tests/pipeline/test_pipeline_comprehensive.py:39-77]().

Sources: [semantica/pipeline/failure_handler.py:1-80](), [tests/pipeline/test_pipeline_comprehensive.py:37-77]()

---

## Pipeline Validation and Templates

### PipelineValidator

The `PipelineValidator` checks structural integrity before execution, detecting circular dependencies, missing parent steps, and configuration errors [semantica/pipeline/pipeline_validator.py:51-180](). Results are returned in a `ValidationResult` dataclass [semantica/pipeline/pipeline_validator.py:41-49]().

### Pipeline Templates

The `pipeline_templates` module provides pre-defined blueprints for enterprise workflows such as document processing, RAG indexing, and knowledge graph construction [semantica/pipeline/pipeline_templates.py:10-40]().

Sources: [semantica/pipeline/pipeline_validator.py:50-180](), [semantica/pipeline/pipeline_templates.py:10-40]()

---

## Pipeline Provenance

The pipeline subsystem integrates with the PROV-O-compliant provenance framework, capturing step lineage, inputs, outputs, and execution metadata for complete traceability and auditability [semantica/pipeline/pipeline_builder.py:73-80]().

Sources: [semantica/pipeline/pipeline_builder.py:33-82]()

---

## Example: Composing a Multi-step Workflow

```python
from semantica.pipeline import PipelineBuilder, ExecutionEngine
from semantica.ingest import FileIngestor
from semantica.parse import DocumentParser
from semantica.semantic_extract import NERExtractor
from semantica.kg import GraphBuilder

ingestor = FileIngestor()
parser = DocumentParser()
extractor = NERExtractor(method="ml")
kg_builder = GraphBuilder(merge_entities=True)

builder = PipelineBuilder()
builder.add_step("ingest", "file_ingest", handler=ingestor.ingest_file)
builder.add_step("parse", "document_parse", handler=parser.parse)
builder.add_step("extract", "ner_extract", handler=extractor.extract)
builder.add_step("build_kg", "graph_build", handler=kg_builder.build)

builder.connect_steps("ingest", "parse")
builder.connect_steps("parse", "extract")
builder.connect_steps("extract", "build_kg")
builder.set_parallelism(4)

pipeline = builder.build("my_pipeline")

engine = ExecutionEngine(max_workers=4)
result = engine.execute_pipeline(pipeline, data="data/report.pdf")

print(f"Pipeline success: {result.success}")
print(f"Output from last step: {result.output}")
print(f"Execution time: {result.metrics['execution_time']:.2f}s")
```

Sources: [semantica/pipeline/pipeline_builder.py:23-31](), [docs/guides/pipeline.md:75-133](), [tests/pipeline/test_pipeline.py:44-68]()

---

## Diagrams

### Pipeline Execution Engine Internal Flow

```mermaid
graph TD
    PB["PipelineBuilder"] -->|"builds"| P["Pipeline"]
    P -->|"input to"| EE["ExecutionEngine"]

    EE -->|"validates with"| PV["PipelineValidator"]
    EE -->|"allocates with"| RS["ResourceScheduler"]
    EE -->|"manages parallelism with"| PM["ParallelismManager"]
    EE -->|"handles errors via"| FH["FailureHandler"]
    EE -->|"updates progress"| PT["ProgressTracker"]

    EE -->|"iterates steps"| STEP["PipelineStep"]
    STEP -->|"executes"| HANDLER["HandlerCallable"]
```
Sources: [semantica/pipeline/execution_engine.py:33-199](), [semantica/pipeline/pipeline_builder.py:73-217]()

### Mapping Natural Language Pipeline Stages to Code Entities

```mermaid
graph LR
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        ING["Ingestion"]
        PAR["Parsing"]
        NORM["Normalization"]
        EXT["Semantic Extraction"]
        KGC["KG Construction"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        FI["FileIngestor.ingest_file()"]
        DP["DocumentParser.parse()"]
        TN["TextNormalizer.normalize_text()"]
        NE["NERExtractor.extract()"]
        GB["GraphBuilder.build()"]
    end

    subgraph PipelineStepDefinitions["PipelineStepDefinitions"]
        STEP_ING["PipelineStep(name='ingest')"]
        STEP_PAR["PipelineStep(name='parse')"]
        STEP_NORM["PipelineStep(name='normalize')"]
        STEP_EXT["PipelineStep(name='extract')"]
        STEP_KG["PipelineStep(name='build_kg')"]
    end

    ING -.-> FI
    PAR -.-> DP
    NORM -.-> TN
    EXT -.-> NE
    KGC -.-> GB

    FI --> STEP_ING
    DP --> STEP_PAR
    TN --> STEP_NORM
    NE --> STEP_EXT
    GB --> STEP_KG

    STEP_ING -->|"connect_steps"| STEP_PAR
    STEP_PAR -->|"connect_steps"| STEP_NORM
    STEP_NORM -->|"connect_steps"| STEP_EXT
    STEP_EXT -->|"connect_steps"| STEP_KG
```
Sources: [semantica/pipeline/pipeline_builder.py:120-186](), [docs/guides/pipeline.md:36-121]()

### Execution Engine Integration Architecture

```mermaid
graph TD
    EE_ENGINE["ExecutionEngine"] -->|"execute_pipeline()"| PAR_MGR["ParallelismManager"]
    EE_ENGINE -->|"allocate_resources()"| RES_SCHED["ResourceScheduler"]
    EE_ENGINE -->|"handle_failure()"| FAIL_HAND["FailureHandler"]
    
    PAR_MGR -->|"execute_parallel()"| THREAD_EXEC["ThreadPoolExecutor"]
    RES_SCHED -->|"system metrics"| PSUTIL["psutil"]
    FAIL_HAND -->|"retry policy"| RETRY_POL["RetryPolicy"]
```
Sources: [semantica/pipeline/execution_engine.py:83-112](), [semantica/pipeline/parallelism_manager.py:67-105](), [semantica/pipeline/resource_scheduler.py:77-113]()

---

# Summary

`semantica.pipeline` acts as the core orchestrator for constructing, validating, executing, and monitoring data pipelines composed of modular steps. Its key components include:

- **PipelineBuilder**: DSL for declarative, DAG-structured pipeline composition [semantica/pipeline/pipeline_builder.py:83-186]()
- **ExecutionEngine**: Runtime executor with support for dependencies, failures, retries, and concurrency [semantica/pipeline/execution_engine.py:83-199]()
- **ParallelismManager**: Manages parallel workers and task execution strategies [semantica/pipeline/parallelism_manager.py:67-195]()
- **ResourceScheduler**: Allocates system resources ensuring pipelines are resource-aware [semantica/pipeline/resource_scheduler.py:77-204]()
- **FailureHandler**: Implements configurable retry and failure recovery policies [semantica/pipeline/failure_handler.py:1-80]()
- **PipelineValidator**: Guarantees pipeline structural correctness before execution [semantica/pipeline/pipeline_validator.py:51-180]()
- **Pipeline Templates**: Provides reusable blueprint workflows for common tasks [semantica/pipeline/pipeline_templates.py:10-40]()
- **Provenance Support**: Tracks lineage and execution metadata for auditing and debugging [semantica/pipeline/pipeline_builder.py:73-80]()

Sources:
- [semantica/pipeline/pipeline_builder.py:1-217](),
- [semantica/pipeline/execution_engine.py:33-199](),
- [semantica/pipeline/parallelism_manager.py:1-195](),
- [semantica/pipeline/resource_scheduler.py:1-210](),
- [semantica/pipeline/failure_handler.py:1-80](),
- [semantica/pipeline/pipeline_validator.py:1-180](),
- [docs/guides/pipeline.md:1-146](),
- [tests/pipeline/test_pipeline.py:1-188](),
- [tests/pipeline/test_pipeline_parallel.py:18-202](),
- [tests/pipeline/test_pipeline_serializer.py:1-103](),
- [tests/pipeline/test_pipeline_comprehensive.py:37-77](),
- [tests/test_resource_scheduler_deadlock.py:1-126]()

---

# Page: Knowledge Graph Construction & Storage

# Knowledge Graph Construction & Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [semantica/context/context_graph.py](semantica/context/context_graph.py)
- [semantica/kg/_graph_view.py](semantica/kg/_graph_view.py)
- [semantica/kg/centrality_calculator.py](semantica/kg/centrality_calculator.py)
- [semantica/kg/community_detector.py](semantica/kg/community_detector.py)
- [semantica/kg/node_embeddings.py](semantica/kg/node_embeddings.py)
- [tests/context/test_causal_chain_active_view.py](tests/context/test_causal_chain_active_view.py)
- [tests/context/test_context_graph_causal_chain_scaling.py](tests/context/test_context_graph_causal_chain_scaling.py)
- [tests/context/test_trace_decision_active_view.py](tests/context/test_trace_decision_active_view.py)
- [tests/kg/test_context_graph_edge_type_index.py](tests/kg/test_context_graph_edge_type_index.py)

</details>



The **Knowledge Graph (KG) Construction & Storage** layer is the structural core of Semantica. It transforms raw, extracted entities and relationships into a unified, queryable, and multi-dimensional graph. This layer manages the transition from unstructured data fragments to a formal **Knowledge Graph**, supporting bi-temporal versioning, semantic deduplication, and high-performance storage backends.

---

### System Topology: From Extraction to Graph

The following diagrams illustrate how extracted entities from the semantic extraction modules are processed by `GraphBuilder` [semantica/kg/graph_builder.py:30-89]() and persisted into various storage backends, bridging Natural Language Space to Code Entity Space.

#### Knowledge Graph Assembly Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["SourceText"]
    end

    subgraph "Code Entity Space: semantica.kg"
        B["NERExtractor"]
        C["GraphBuilder"]
        D["EntityResolver"]
        E["KnowledgeGraph"]
    end

    subgraph "Storage Space: semantica.graph_store"
        F["GraphStore"]
        G["VectorStore"]
        H["TripletStore"]
    end

    A --> B
    B -- "extract()" --> C
    C <--> D
    C -- "build()" --> E
    E -- "persistence" --> F
    E -- "embeddings" --> G
    E -- "RDF export" --> H
```

This flow shows entities extracted from raw source text by the NER extractor. The `GraphBuilder` consumes these extractions, optionally resolves duplicate entities via the `EntityResolver`, and produces an in-memory `KnowledgeGraph` [semantica/kg/__init__.py:122-145](). This graph can then be persisted to multiple backend stores such as property graph databases, vector similarity stores, or RDF triplestores for semantic querying.

Sources: [semantica/kg/graph_builder.py:30-89](), [semantica/kg/__init__.py:122-145]()

#### Storage Provider Architecture

```mermaid
graph LR
    subgraph "Code Entity Space: semantica.graph_store"
        GS["GraphStore"]
    end

    subgraph "Concrete Implementations"
        NJ["Neo4jStore"]
        FB["FalkorDBStore"]
        AGE["ApacheAgeStore"]
        NP["AmazonNeptuneStore"]
    end

    GS --> NJ
    GS --> FB
    GS --> AGE
    GS --> NP
```

The `GraphStore` facade offers a unified interface to various database backends for labeled property graph storage and querying, abstracting over vendor-specific APIs.

Sources: [semantica/kg/__init__.py:108-133]()

---

## 3.1 Knowledge Graph Module (`semantica.kg`)

The `semantica.kg` module provides core logic for knowledge graph assembly, temporal reasoning, and advanced graph analytics. Key components include `GraphBuilder` for constructing graphs from diverse inputs, `EntityResolver` for deduplication, and graph analytics engines such as `CentralityCalculator` [semantica/kg/centrality_calculator.py:65-86](), `CommunityDetector` [semantica/kg/community_detector.py:71-92](), and `NodeEmbedder` [semantica/kg/node_embeddings.py:63-92]().

For details, see [Knowledge Graph Module (semantica.kg)](#3.1).

Sources: [semantica/kg/__init__.py:72-86](), [semantica/kg/centrality_calculator.py:65-86](), [semantica/kg/community_detector.py:71-92](), [semantica/kg/node_embeddings.py:63-92]()

---

## 3.2 Temporal Knowledge Graphs

Semantica supports bi-temporal graphs that capture factual temporal validity alongside system recording timelines [semantica/kg/__init__.py:43-50](). It incorporates Allen Interval Algebra through `TemporalReasoningEngine` and time-travel capabilities via `TemporalGraphQuery` and `TemporalVersionManager` [docs/reference/reasoning.md:25-39]().

For details, see [Temporal Knowledge Graphs](#3.2).

Sources: [semantica/kg/__init__.py:43-50](), [docs/reference/reasoning.md:25-39]()

---

## 3.3 Graph Store Backends (`semantica.graph_store`)

Persistence for labeled property graphs (LPG) is handled by the `GraphStore` facade and concrete backend drivers for databases such as Neo4j, FalkorDB, Apache AGE, and Amazon Neptune, utilizing parameterized Cypher query generation to ensure security and performance.

For details, see [Graph Store Backends (semantica.graph_store)](#3.3).

Sources: [docs/reference/graph_store.md:7-27]()

---

## 3.4 Vector Store & Embeddings (`semantica.vector_store / semantica.embeddings`)

To facilitate semantic retrieval and GraphRAG operations, Semantica provides node embedding generators (such as `NodeEmbedder` [semantica/kg/node_embeddings.py:63-92]()) and vector store integrations supporting hybrid search, RRF fusion, and metadata filtering.

For details, see [Vector Store & Embeddings (semantica.vector_store / semantica.embeddings)](#3.4).

Sources: [semantica/kg/__init__.py:132-132](), [semantica/kg/node_embeddings.py:63-92]()

---

## 3.5 Triplet Store & SPARQL (`semantica.triplet_store`)

RDF-based graphs are managed via the `TripletStore` module and a SPARQL 1.1 `QueryEngine`. This subsystem supports major RDF backends (Jena, RDF4J, Blazegraph, Oxigraph, Anzo), robust injection defenses, CONSTRUCT templates, and Named Graphs.

For details, see [Triplet Store & SPARQL (semantica.triplet_store)](#3.5).

Sources: [docs/reference/reasoning.md:23-23]()

---

## 3.6 Deduplication & Conflict Resolution

To maintain data integrity across multiple ingestion channels, Semantica features components like `DuplicateDetector`, `SimilarityCalculator`, `EntityMerger`, and `ConflictDetector/Resolver` to reconcile conflicting property values and merge duplicate entities [semantica/kg/__init__.py:35-41]().

For details, see [Deduplication & Conflict Resolution](#3.6).

Sources: [semantica/kg/__init__.py:35-41]()

---

### Comparison of Storage Strategies

| Feature             | Graph Store (LPG)              | Triplet Store (RDF)          | Vector Store                 |
|---------------------|-------------------------------|-----------------------------|-----------------------------|
| **Primary Use**      | Complex Relationships          | Semantic Standards           | Similarity Search            |
| **Query Language**   | Cypher                        | SPARQL                      | Vector Distance / ANN Search |
| **Schema**           | Flexible / Labeled            | Formal Ontologies            | Metadata Filters            |
| **Interoperability** | LPGExporter                   | RDFExporter                 | VectorExporter              |

Sources: [docs/reference/export.md:20-28]()

---

This page serves as the high-level overview of Semantica's graph construction and storage architecture. Detailed technical descriptions, API references, and algorithmic implementations are available on the following linked child pages:

- [Knowledge Graph Module (semantica.kg)](#3.1)
- [Temporal Knowledge Graphs](#3.2)
- [Graph Store Backends (semantica.graph_store)](#3.3)
- [Vector Store & Embeddings (semantica.vector_store / semantica.embeddings)](#3.4)
- [Triplet Store & SPARQL (semantica.triplet_store)](#3.5)
- [Deduplication & Conflict Resolution](#3.6)

---

# Page: Knowledge Graph Module (semantica.kg)

# Knowledge Graph Module (semantica.kg)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [semantica/context/context_graph.py](semantica/context/context_graph.py)
- [semantica/kg/_graph_view.py](semantica/kg/_graph_view.py)
- [semantica/kg/centrality_calculator.py](semantica/kg/centrality_calculator.py)
- [semantica/kg/community_detector.py](semantica/kg/community_detector.py)
- [semantica/kg/node_embeddings.py](semantica/kg/node_embeddings.py)
- [tests/context/test_causal_chain_active_view.py](tests/context/test_causal_chain_active_view.py)
- [tests/context/test_context_graph_causal_chain_scaling.py](tests/context/test_context_graph_causal_chain_scaling.py)
- [tests/context/test_trace_decision_active_view.py](tests/context/test_trace_decision_active_view.py)
- [tests/kg/test_context_graph_edge_type_index.py](tests/kg/test_context_graph_edge_type_index.py)

</details>



## Purpose and Scope
The `semantica.kg` module provides comprehensive knowledge graph construction, structural analysis, entity resolution, temporal modeling, and validation capabilities `[semantica/kg/__init__.py:1-7]()`. It serves as the core component for assembling extracted entities and relationships into structured, queryable knowledge graphs (`KnowledgeGraph`) that can be persisted or consumed by higher-level intelligent modules.

Key capabilities include:
- Building multi-source knowledge graphs with support for temporal edges and incremental updates `[semantica/kg/graph_builder.py:30-40]()`
- Entity resolution with fuzzy, exact, or embedding-based matching strategies to deduplicate and merge nodes `[semantica/kg/__init__.py:15-18]()`
- Rich graph analytics covering centrality (`CentralityCalculator`), community detection (`CommunityDetector`), and connectivity measures `[semantica/kg/__init__.py:21-34]()`, `[semantica/kg/centrality_calculator.py:65-110]()`, `[semantica/kg/community_detector.py:71-112]()`
- Temporal graph querying and reasoning methods supporting time-point and time-range queries `[semantica/kg/__init__.py:43-48]()`
- Validation to ensure graph integrity, schema compliance, and detection of structural issues (`GraphValidator`) `[semantica/kg/graph_validator.py:1-13]()`

Sources: `[semantica/kg/__init__.py:1-7]()`, `[semantica/kg/graph_builder.py:1-23]`, `[semantica/kg/graph_validator.py:1-13]()`, `[semantica/kg/centrality_calculator.py:65-110]()`, `[semantica/kg/community_detector.py:71-112]()`

---

## Module Architecture & Core Data Structures
The knowledge graph module sits between semantic extraction pipelines and graph store backends, orchestrating the assembly, enrichment, and analysis of knowledge graph data.

Significant core classes and their roles:

| Class/Component         | Role                                                                                         |
| ---------------------- | --------------------------------------------------------------------------------------------|
| **GraphBuilder**        | Main orchestrator for graph construction from entities and relationships, with temporal support and conflict resolution `[semantica/kg/graph_builder.py:30-83]()` |
| **KnowledgeGraph**      | Data container for graph entities and relationships, supporting graph operations `[semantica/kg/__init__.py:145-145]()` |
| **EntityResolver**      | Deduplication engine for merging duplicated entities using various matching strategies `[semantica/kg/__init__.py:122-123]()` |
| **GraphAnalyzer**       | Analysis engine combining metrics and structural insights `[semantica/kg/graph_analyzer.py]()` |
| **CentralityCalculator**| Computes node importance metrics such as degree, betweenness, closeness, eigenvector, and PageRank `[semantica/kg/centrality_calculator.py:65-110]()` |
| **CommunityDetector**   | Identifies communities/clusters in the graph via Louvain, Leiden, label propagation, and overlapping methods `[semantica/kg/community_detector.py:71-112]()` |
| **ConnectivityAnalyzer**| Measures graph connected components, bridges, and paths `[semantica/kg/__init__.py:121-121]()` |
| **GraphValidator**      | Validates graph schema compliance, dangling edges, data types, and cycles `[semantica/kg/graph_validator.py:84-118]()` |
| **LinkPredictor**       | Predicts likely missing edges based on existing graph structure and embeddings `[semantica/kg/link_predictor.py]()` |
| **NodeEmbedder**        | Generates node embeddings (e.g., via Node2Vec) to support semantic similarity and ML tasks `[semantica/kg/node_embeddings.py:63-146]()` |
| **PathFinder**          | Computes shortest paths and traversal routes across graph elements `[semantica/kg/path_finder.py]()` |
| **TemporalGraphQuery**  | Enables time-aware graph querying and temporal pattern detection `[semantica/kg/temporal_query.py]()` |

Sources: `[semantica/kg/__init__.py:108-145]()`, `[semantica/kg/graph_builder.py:30-83]()`, `[semantica/kg/community_detector.py:71-112]()`, `[semantica/kg/centrality_calculator.py:65-110]()`, `[semantica/kg/graph_validator.py:84-118]()`, `[semantica/kg/node_embeddings.py:63-146]()`

---

## Graph Construction (`GraphBuilder`)
`GraphBuilder` is the central class responsible for assembling knowledge graphs from a variety of source formats, supporting multi-source merges, entity resolution, conflict resolution, and temporal annotation `[semantica/kg/graph_builder.py:30-83]()`.

### Initialization Parameters Highlights
- `merge_entities`: Whether to merge duplicate entities `[semantica/kg/graph_builder.py:73-74]()`
- `entity_resolution_strategy`: Strategy for entity resolution (`"fuzzy"`, `"exact"`, `"ml-based"`) `[semantica/kg/graph_builder.py:75-75]()`
- `resolve_conflicts`: Whether to resolve conflicts `[semantica/kg/graph_builder.py:76-76]()`
- `enable_temporal`: Enable temporal knowledge graph features `[semantica/kg/graph_builder.py:77-77]()`
- `temporal_granularity`: Time granularity (`"second"`, `"minute"`, `"hour"`, `"day"`, `"week"`, `"month"`, `"year"`) `[semantica/kg/graph_builder.py:78-78]()`

### Build Flow Overview
The `build()` method accepts either a single source (dict) or list of sources, each with entities and relationships. Processing steps include:
1. Extract entities and relationships from sources `[semantica/kg/graph_builder.py:58-63]()`
2. Optionally resolve duplicates via `EntityResolver` if `merge_entities` is `True` `[semantica/kg/graph_builder.py:150-156]()`
3. Optionally resolve conflicts via conflict detection components if `resolve_conflicts` is `True` `[tests/kg/test_kg.py:123-137]()`
4. Apply temporal annotations if `enable_temporal` is `True` `[semantica/kg/graph_builder.py:77-77]()`
5. Assemble final `KnowledgeGraph` data structure with metadata and provenance `[semantica/kg/graph_builder.py:19-20]()`

### Diagram: Extraction to KnowledgeGraph Data Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RawText["RawTextDocuments"]
        NER["semantica.semantic_extract.NERExtractor"]
        RelationExtractor["semantica.semantic_extract.RelationExtractor"]
        RawText --> NER
        RawText --> RelationExtractor
    end

    subgraph "CodeEntitySpace"
        Entities["EntityObjects"]
        Relationships["RelationObjects"]
        NER --> Entities
        RelationExtractor --> Relationships
        Entities --> GB["semantica.kg.graph_builder.GraphBuilder.build()"]
        Relationships --> GB
        
        GB -- "merge_entities=True" --> ER["semantica.kg.entity_resolver.EntityResolver"]
        GB -- "merge_entities=False" --> SkipER[("SkipEntityResolution")]
        
        ER --> DedupedNodes["DeduplicatedNodes"]
        SkipER --> DedupedNodes
        
        DedupedNodes --> ProcessItems["GraphBuilder._process_item()"]
        ProcessItems -- "resolve_conflicts=True" --> ConflictDetector["semantica.conflicts.conflict_detector.ConflictDetector"]
        ConflictDetector --> KnowledgeGraph["semantica.kg.knowledge_graph.KnowledgeGraph"]
        KnowledgeGraph --> GraphStore["semantica.graph_store.GraphStore"]
        KnowledgeGraph --> VectorStore["semantica.vector_store.VectorStore"]
    end
```
Sources: `[semantica/kg/graph_builder.py:30-156]()`, `[semantica/kg/__init__.py:108-145]()`, `[tests/kg/test_kg.py:123-137]()`

---

## Entity Resolution (`EntityResolver`)
The `EntityResolver` module is loaded optionally by `GraphBuilder` when entity merging is enabled. It detects duplicate or equivalent nodes across input sources and merges them to maintain graph coherence `[semantica/kg/__init__.py:15-18]()`.

### Supported Strategies

| Strategy     | Description                                                  | Usage Scenario               |
|--------------|--------------------------------------------------------------|-----------------------------|
| **Exact**    | Case-sensitive string matching on key fields like IDs or names | High precision, less noisy data |
| **Fuzzy**    | Applies string similarity algorithms like Levenshtein or Jaro-Winkler distances via similarity modules `[semantica/kg/__init__.py:37-37]()` | Typo-prone or inconsistent data |
| **Semantic** | Embedding-based semantic similarity using node vectors generated by `NodeEmbedder` `[semantica/kg/__init__.py:38-38]()`, `[semantica/kg/node_embeddings.py:63-146]()` | Synonyms, semantic equivalences |

Sources: `[semantica/kg/__init__.py:35-41]()`, `[semantica/kg/entity_resolver.py]()`, `[semantica/kg/node_embeddings.py:63-146]()`

---

## Graph Analytics Suite
The module provides a rich suite of graph analytics components implemented via `GraphAnalyzer`, `CentralityCalculator`, `CommunityDetector`, and `ConnectivityAnalyzer`. These utilize shared graph views (`semantica.kg._graph_view`) for optimized adjacency list building and edge indexing `[semantica/kg/_graph_view.py:1-67]()`.

### Overview of Key Analytics Components

| Component                 | Description                                                                                              |
|---------------------------|----------------------------------------------------------------------------------------------------------|
| **GraphAnalyzer**         | High-level orchestration of analytics including centrality, community detection, and connectivity analysis `[semantica/kg/graph_analyzer.py]()` |
| **CentralityCalculator**  | Computes various centrality metrics: degree, betweenness, closeness, eigenvector, and PageRank `[semantica/kg/centrality_calculator.py:65-110]()` |
| **CommunityDetector**     | Detects communities/clusters using Louvain, Leiden, label propagation, and overlapping clique methods `[semantica/kg/community_detector.py:71-112]()` |
| **ConnectivityAnalyzer**  | Analyzes connected components, bridges, and path structures to understand graph topology `[semantica/kg/__init__.py:121-121]()` |

### Diagram: Analytics Execution Flow
```mermaid
sequenceDiagram
    participant U as "UserPipeline"
    participant GA as "semantica.kg.graph_analyzer.GraphAnalyzer"
    participant CC as "semantica.kg.centrality_calculator.CentralityCalculator"
    participant CD as "semantica.kg.community_detector.CommunityDetector"
    participant CA as "semantica.kg.connectivity_analyzer.ConnectivityAnalyzer"

    U->>GA: analyze_graph(kg)
    GA->>CC: calculate_all_centrality(graph)
    CC-->>GA: CentralityScores
    GA->>CD: detect_communities(graph)
    CD-->>GA: CommunityMap
    GA->>CA: analyze_connectivity(graph)
    CA-->>GA: ComponentsAndBridges
    GA-->>U: UnifiedAnalysisReport
```
Sources: `[semantica/kg/__init__.py:21-34]()`, `[semantica/kg/centrality_calculator.py:65-110]()`, `[semantica/kg/community_detector.py:71-112]()`, `[semantica/kg/_graph_view.py:1-67]()`

---

## Advanced Graph Intelligence (`LinkPredictor`, `NodeEmbedder`, `PathFinder`)
These components extend analytics with vector-based intelligence and predictive capabilities. `NodeEmbedder` supports algorithms like Node2Vec using random walks and Word2Vec models `[semantica/kg/node_embeddings.py:63-146]()`.

### Diagram: Node Embeddings and Link Prediction
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RawEntityDescriptions["RawEntityDescriptions"]
        NodeEmbedder["semantica.kg.node_embeddings.NodeEmbedder"]
        RawEntityDescriptions --> NodeEmbedder
    end

    subgraph "CodeEntitySpace"
        DenseVectorSpace["DenseVectorRepresentations"]
        LinkPredictor["semantica.kg.link_predictor.LinkPredictor"]
        PredictedLinks["PredictedMissingLinks"]
        
        NodeEmbedder --> DenseVectorSpace
        DenseVectorSpace --> LinkPredictor
        LinkPredictor --> PredictedLinks
    end
```
Sources: `[semantica/kg/node_embeddings.py:63-146]()`, `[semantica/kg/link_predictor.py]()`, `[semantica/kg/path_finder.py]()`

---

## Temporal Knowledge Graphs (`TemporalGraphQuery`, `TemporalVersionManager`)
Supports querying and reasoning over graphs with temporal validity annotations on edges and nodes (e.g., `valid_from` / `valid_until`) `[semantica/kg/__init__.py:43-50]()`.

### Features
- Time-point queries filter graph edges active at a specific time `[semantica/kg/__init__.py:44-44]()`
- Time-range queries aggregate temporal intervals `[semantica/kg/__init__.py:45-45]()`
- Temporal pattern detection identifies sequences, trends, or cycles over time `[semantica/kg/__init__.py:46-46]()`
- Temporal path-finding respects temporal constraints on relationships `[semantica/kg/__init__.py:48-48]()`
- `TemporalGraphQuery.reconstruct_at_time()` provides a self-consistent subgraph for a single point in time `[semantica/kg/temporal_query.py:170-176]()`

Sources: `[semantica/kg/__init__.py:43-50]()`, `[semantica/kg/temporal_query.py:170-176]()`

---

## Validation and Integrity (`GraphValidator`)
`GraphValidator` ensures knowledge graphs meet structural and schema constraints prior to storage or analysis `[semantica/kg/graph_validator.py:84-118]()`.

### Validation Checks
- Graph data structure integrity (must be a dictionary with `entities` and `relationships` lists) `[semantica/kg/graph_validator.py:120-146]()`
- Required fields present on entities and relationships (`id`, `type`, `name` for entities; `source`, `target`, `type` for relationships) `[semantica/kg/graph_validator.py:104-106]()`
- ID uniqueness to avoid duplicate node collisions `[semantica/kg/graph_validator.py:168-178]()`
- Dangling edge detection (edges pointing to missing nodes) `[semantica/kg/graph_validator.py:1-13]()`
- Schema compliance against defined `entity_types` and `relationship_types` `[semantica/kg/graph_validator.py:188-192]()`

Sources: `[semantica/kg/graph_validator.py:37-192]()`

---

## Summary: Mapping Knowledge Graph Concepts to Code Entities
```mermaid
graph TD
    NL["NaturalLanguageSpace"] --> SemanticExtract["semantica.semantic_extract"]
    SemanticExtract --> Entities["EntityObjects"]
    SemanticExtract --> Relations["RelationObjects"]
    Entities --> GraphBuilder["semantica.kg.graph_builder.GraphBuilder"]
    Relations --> GraphBuilder
    GraphBuilder --> EntityResolver["semantica.kg.entity_resolver.EntityResolver"]
    GraphBuilder --> KnowledgeGraph["semantica.kg.knowledge_graph.KnowledgeGraph"]
    KnowledgeGraph --> GraphAnalyzer["semantica.kg.graph_analyzer.GraphAnalyzer"]
    GraphAnalyzer --> CentralityCalculator["semantica.kg.centrality_calculator.CentralityCalculator"]
    GraphAnalyzer --> CommunityDetector["semantica.kg.community_detector.CommunityDetector"]
    GraphAnalyzer --> ConnectivityAnalyzer["semantica.kg.connectivity_analyzer.ConnectivityAnalyzer"]
    KnowledgeGraph --> TemporalGraphQuery["semantica.kg.temporal_query.TemporalGraphQuery"]
    KnowledgeGraph --> GraphValidator["semantica.kg.graph_validator.GraphValidator"]
    KnowledgeGraph --> LinkPredictor["semantica.kg.link_predictor.LinkPredictor"]
    KnowledgeGraph --> NodeEmbedder["semantica.kg.node_embeddings.NodeEmbedder"]
    KnowledgeGraph --> PathFinder["semantica.kg.path_finder.PathFinder"]
```
Sources: `[semantica/kg/__init__.py:1-145]()`, `[semantica/kg/graph_builder.py:30-156]()`, `[semantica/kg/centrality_calculator.py:65-110]()`, `[semantica/kg/community_detector.py:71-112]()`, `[semantica/kg/graph_validator.py:84-118]()`, `[semantica/kg/node_embeddings.py:63-146]()`

---

## References to Key Classes and Files
| Name                  | File Path & Line Range                     | Description                                   |
|-----------------------|-------------------------------------------|-----------------------------------------------|
| `GraphBuilder`        | `[semantica/kg/graph_builder.py:30-83]()`       | Main graph building class                       |
| `KnowledgeGraph`      | `[semantica/kg/__init__.py:145-145]()`           | Knowledge graph container                      |
| `EntityResolver`      | `[semantica/kg/__init__.py:122-123]()`           | Entity deduplication and merging engine       |
| `GraphValidator`      | `[semantica/kg/graph_validator.py:84-118]()`     | Graph validation and integrity checking       |
| `GraphAnalyzer`       | `[semantica/kg/graph_analyzer.py]()`              | Graph structure analytics orchestrator        |
| `CentralityCalculator`| `[semantica/kg/centrality_calculator.py:65-110]()`| Centrality calculations                        |
| `CommunityDetector`   | `[semantica/kg/community_detector.py:71-112]()`   | Community detection algorithms                 |
| `ConnectivityAnalyzer`| `[semantica/kg/__init__.py:121-121]()`           | Connectivity analysis                           |
| `LinkPredictor`       | `[semantica/kg/link_predictor.py]()`              | Missing link prediction                         |
| `NodeEmbedder`        | `[semantica/kg/node_embeddings.py:63-146]()`      | Node embeddings generation                      |
| `PathFinder`          | `[semantica/kg/path_finder.py]()`                 | Shortest path and graph traversal              |
| `TemporalGraphQuery`  | `[semantica/kg/temporal_query.py]()`              | Temporal graph queries and pattern detection   |

Sources: See individual sections above for detailed file citations.

---

# Page: Temporal Knowledge Graphs

# Temporal Knowledge Graphs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [semantica/context/context_graph.py](semantica/context/context_graph.py)
- [semantica/kg/node_embeddings.py](semantica/kg/node_embeddings.py)
- [semantica/reasoning/temporal_truth_maintenance.py](semantica/reasoning/temporal_truth_maintenance.py)
- [tests/context/test_causal_chain_active_view.py](tests/context/test_causal_chain_active_view.py)
- [tests/context/test_context_graph_causal_chain_scaling.py](tests/context/test_context_graph_causal_chain_scaling.py)
- [tests/context/test_grounded_context_temporal.py](tests/context/test_grounded_context_temporal.py)
- [tests/context/test_trace_decision_active_view.py](tests/context/test_trace_decision_active_view.py)

</details>



Temporal Knowledge Graphs (TKGs) in Semantica extend traditional knowledge graphs by incorporating explicit temporal dimensions to facts. This allows representation and querying not only of what is true, but *when* it was true and *when* it was recorded or superseded [semantica/kg/temporal_model.py:17-58](). Semantica employs a **bi-temporal model** that simultaneously tracks **valid time** (the real-world validity period of a fact) and **transaction time** (when facts were recorded and possibly corrected in the graph) [docs/reference/temporal.md:131-141]().

---

## Bi-Temporal Modeling

### Overview

Semantica’s bi-temporal model annotates graph relationships (edges) and entities with temporal fields, wrapped internally by the `BiTemporalFact` data class [semantica/kg/temporal_model.py:27-58]().

| Time Axis | Field | Description |
|---|---|---|
| **Valid Time** | `valid_from` | Start datetime when the fact became true in the real world [semantica/kg/temporal_model.py:27-58](). |
| **Valid Time** | `valid_until` | End datetime when the fact ceased to be true. Open-ended intervals use the sentinel `TemporalBound.OPEN` [semantica/kg/temporal_model.py:17-21](). |
| **Transaction Time** | `recorded_at` | The datetime when the fact was recorded or ingested into the KG system [semantica/kg/temporal_model.py:27-58](). |
| **Transaction Time** | `superseded_at`| The datetime when the fact record was superseded/corrected by a newer version. Open-ended with `TemporalBound.OPEN` [semantica/kg/temporal_model.py:17-21](). |

The model ensures that **historical states, corrections, and multiple timelines** of fact assertion can coexist and be queried independently [semantica/kg/temporal_query.py:41-61]().

### Implementation Details

- `BiTemporalFact` parses a graph relationship via `BiTemporalFact.from_relationship()`, normalizes the temporal fields into `datetime` or the `TemporalBound` sentinel, and provides a canonical temporal wrapper around the raw relationship dictionary [semantica/kg/temporal_model.py:27-58]().
- Open-ended intervals use the enum sentinel `TemporalBound.OPEN` internally and serialize to `None` in JSON [semantica/kg/temporal_model.py:17-21]().
- Temporal parsing supports multiple input formats: ISO 8601 strings, timestamps, and datetime objects, normalized with timezone awareness [semantica/kg/temporal_model.py:83-110]().

### Diagram: Bi-Temporal Extraction Pipeline

This diagram illustrates the flow from natural language temporal input through parsing and normalization into the bi-temporal fact model inside the graph builder.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL[""Alice was CEO from 1980 to 2000""]
    end

    subgraph "CodeEntitySpace"
        GB["GraphBuilder (semantica.kg.graph_builder.GraphBuilder)"]
        TP["parse_temporal_value() (semantica.kg.temporal_model)"]
        BTF["BiTemporalFact (semantica.kg.temporal_model)"]
    end

    NL --> GB
    GB --> TP
    TP --> BTF
```

Sources: [semantica/kg/temporal_model.py:17-110](), [tests/kg/test_kg.py:11-16]()

---

## Temporal Normalization

Before ingestion or time-based querying, raw temporal inputs undergo normalization:

- `parse_temporal_value()` converts various formats (datetimes, ISO strings, timestamps) into fully timezone-aware `datetime` instances [semantica/kg/temporal_model.py:83-110]().
- `parse_temporal_bound()` additionally recognizes open-ended interval sentinels and maps them to `TemporalBound.OPEN` [semantica/kg/temporal_model.py:112-122]().
- These helpers guarantee a unified internal temporal representation for consistent evaluation and reasoning [semantica/kg/temporal_model.py:83-122]().
- Serialization helpers (`serialize_temporal_value()`, `serialize_temporal_bound()`) convert internal `datetime` and `TemporalBound` values into JSON-safe ISO strings or nulls for persistence [semantica/kg/temporal_model.py:124-155]().

Sources: [semantica/kg/temporal_model.py:83-155](), [semantica/kg/temporal_query.py:144-150]()

---

## Temporal Graph Querying & `state_at()` Time Travel

### TemporalGraphQuery Overview

`TemporalGraphQuery` is the core engine enabling **point-in-time** (`query_at_time`) and **range temporal queries** on knowledge graphs [semantica/kg/temporal_query.py:41-61](). It filters graph edges for validity during specified times and reconstructs self-consistent snapshots of the graph state [semantica/kg/temporal_query.py:107-186]().

Key querying methods include:

| Method | Description |
|---|---|
| `query_at_time(graph, query, at_time, ...)` | Returns relationships valid at a specific `at_time`; can optionally include full history [semantica/kg/temporal_query.py:107-168](). |
| `reconstruct_at_time(graph, at_time, ...)` | Low-level method that filters graph nodes and edges to a consistent "live" subgraph snapshot valid at `at_time` [semantica/kg/temporal_query.py:170-186](). |

### Implementation Details

- The `reconstruct_at_time()` method deep-copies the original graph, then filters relationships based on whether the query timestamp falls in their validity interval, respecting `TemporalBound.OPEN` semantics [semantica/kg/temporal_query.py:170-186]().
- Users can query using different **time axes**, primarily `"valid"` time (when facts were true) or `"transaction"` time (when facts were recorded) [semantica/kg/temporal_query.py:114-150]().
- The `TemporalGraphQuery` integrates pattern detection (`TemporalPatternDetector`) and reasoning (`TemporalReasoningEngine`) components for advanced temporal path analysis [semantica/kg/temporal_query.py:102-105]().

### Diagram: Time-Travel Query and State Retrieval Flow

```mermaid
graph TD
    subgraph "QuerySpace"
        QInput[""User Query at Timestamp '2024-06-01'""]
    end

    subgraph "CodeEntitySpace"
        TGQ["TemporalGraphQuery (semantica.kg.temporal_query.TemporalGraphQuery)"]
        RAT["reconstruct_at_time()"]
        Snapshot["Filtered subgraph snapshot"]
    end

    QInput --> TGQ
    TGQ --> RAT
    RAT --> Snapshot
```

Sources: [semantica/kg/temporal_query.py:41-186]()

---

## Allen Interval Algebra & Temporal Reasoning

### Overview

Temporal reasoning in Semantica relies on Allen's Interval Algebra, a calculus describing thirteen fundamental relations between time intervals [semantica/kg/temporal_reasoning.py:43-80](). This is implemented in the `TemporalReasoningEngine` operating over `TemporalInterval` objects and the `IntervalRelation` enum [semantica/kg/temporal_reasoning.py:20-41]().

### Allen's 13 Interval Relations

- `BEFORE`, `AFTER` [semantica/kg/temporal_reasoning.py:27-40]()
- `MEETS`, `MET_BY` [semantica/kg/temporal_reasoning.py:27-40]()
- `OVERLAPS`, `OVERLAPPED_BY` [semantica/kg/temporal_reasoning.py:27-40]()
- `DURING`, `CONTAINS` [semantica/kg/temporal_reasoning.py:27-40]()
- `STARTS`, `STARTED_BY` [semantica/kg/temporal_reasoning.py:27-40]()
- `FINISHES`, `FINISHED_BY` [semantica/kg/temporal_reasoning.py:27-40]()
- `EQUALS` [semantica/kg/temporal_reasoning.py:27-40]()

### Diagram: Temporal Reasoning Flow

```mermaid
graph LR
    subgraph "ReasoningLogic"
        TRE["TemporalReasoningEngine (semantica.kg.temporal_reasoning.TemporalReasoningEngine)"]
        IR["IntervalRelation (semantica.kg.temporal_reasoning.IntervalRelation)"]
    end

    subgraph "DataObjects"
        TI_A["TemporalInterval (semantica.kg.temporal_reasoning.TemporalInterval)"]
        TI_B["TemporalInterval (semantica.kg.temporal_reasoning.TemporalInterval)"]
    end

    TI_A --> TRE
    TI_B --> TRE
    TRE --> IR
```

Sources: [semantica/kg/temporal_reasoning.py:20-80]()

---

## Temporal Version Management (`TemporalVersionManager`)

### Purpose & Features

`TemporalVersionManager` offers version control over knowledge graph snapshots with SQLite or in-memory persistence [tests/change_management/test_temporal_versioning.py:2-6](). It manages:

- Creation of labeled version snapshots with author info, descriptions, and SHA-256 checksums [tests/change_management/test_temporal_versioning.py:65-81]().
- Storage backends: in-memory or SQLite [tests/change_management/test_temporal_versioning.py:46-63]().
- Version listing, comparison (`compare_versions()`), verification (`verify_checksum()`), and audit history traversal [tests/change_management/test_temporal_versioning.py:108-175]().

### Workflow

1. **Snapshot Creation:** `create_snapshot()` accepts a KG graph dictionary and version metadata, computes an integrity checksum, and stores it persistently [tests/change_management/test_temporal_versioning.py:65-81]().
2. **Version Listing and Retrieval:** `list_versions()` and `get_version(label)` retrieve available snapshot metadata or full snapshots [tests/change_management/test_temporal_versioning.py:110-153]().
3. **Diffing:** Compares entity and relationship deltas between snapshots via comparison methods [tests/change_management/test_temporal_versioning.py:176-184]().

### Diagram: Version Management Architecture

```mermaid
classDiagram
    direction LR
    class TemporalVersionManager {
        +create_snapshot(graph, label, author)
        +list_versions()
        +get_version(label)
        +compare_versions(v1_label, v2_label)
        +restore_snapshot(graph, target_label)
        +get_node_history(node_id)
        +verify_checksum(snapshot)
    }
    class TemporalGraphQuery {
        +query_at_time(graph, query, at_time)
        +reconstruct_at_time(graph, at_time)
    }
    class TemporalReasoningEngine {
        +relation(interval_a, interval_b)
    }

    TemporalVersionManager ..> TemporalGraphQuery : uses
    TemporalGraphQuery ..> TemporalReasoningEngine : uses
```

Sources: [tests/change_management/test_temporal_versioning.py:19-184](), [semantica/kg/temporal_query.py:41-186]()

---

## Summary Diagram Bridging Natural Language to Temporal Subsystems

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLTS[""Natural Language Temporal Statements""]
        NLQ[""User Temporal Queries""]
    end

    subgraph "CodeEntitySpace"
        GB["GraphBuilder (semantica.kg.graph_builder.GraphBuilder)"]
        BTF["BiTemporalFact (semantica.kg.temporal_model.BiTemporalFact)"]
        TGQ["TemporalGraphQuery (semantica.kg.temporal_query.TemporalGraphQuery)"]
        TVM["TemporalVersionManager (semantica.kg.temporal_query.TemporalVersionManager)"]
        TRE["TemporalReasoningEngine (semantica.kg.temporal_reasoning.TemporalReasoningEngine)"]
    end

    NLTS --> GB
    GB --> BTF
    NLQ --> TGQ
    TGQ --> TRE
    TGQ --> TVM
    TVM --> GB
```

Sources: [semantica/kg/temporal_model.py:27-58](), [semantica/kg/temporal_query.py:41-168](), [tests/change_management/test_temporal_versioning.py:13-15]()

---

# Page: Graph Store Backends (semantica.graph_store)

# Graph Store Backends (semantica.graph_store)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [semantica/graph_store/config.py](semantica/graph_store/config.py)
- [semantica/kg/_graph_view.py](semantica/kg/_graph_view.py)
- [semantica/kg/centrality_calculator.py](semantica/kg/centrality_calculator.py)
- [semantica/kg/community_detector.py](semantica/kg/community_detector.py)
- [tests/kg/test_context_graph_edge_type_index.py](tests/kg/test_context_graph_edge_type_index.py)

</details>



The `semantica.graph_store` module delivers a unified, backend-agnostic interface for constructing, persisting, and querying property graph data structures as Knowledge Graphs `[semantica/graph_store/graph_store.py:1-33]`. It harmonizes access to multiple graph database backends including Neo4j, FalkorDB, Apache AGE, and Amazon Neptune, abstracting the nuances of their differing protocols—such as Bolt (Neo4j, Neptune), Redis (FalkorDB), and SQL/PostgreSQL extensions (Apache AGE)—behind a consistent API `[semantica/graph_store/__init__.py:1-20]`.

Sources: `[semantica/graph_store/graph_store.py:1-33]`, `[semantica/graph_store/__init__.py:1-20]`

---

## Architecture & Core Components

The module centers on a manager-based pattern. The `GraphStore` class serves as the main facade that manages backend instantiation, connection lifecycles, and delegates graph operations `[semantica/graph_store/graph_store.py:18-24]`. Supporting managers encapsulate domain-specific operations on graph elements and query execution.

### Component Hierarchy and Responsibilities

| Component                 | Description                                                                                          | Sources |
|---------------------------|--------------------------------------------------------------------------------------------------|---------|
| **GraphStore**            | Facade exposing API for node/relationship CRUD, query execution, analytics, and connection management | `[semantica/graph_store/graph_store.py:18-24]` |
| **NodeManager**           | Create, retrieve, update, delete nodes; supports batch operations; delegates to backend `[semantica/graph_store/graph_store.py:44-55]` | `[semantica/graph_store/graph_store.py:44-157]` |
| **RelationshipManager**   | Manage directional relationships with CRUD operations and type handling `[semantica/graph_store/graph_store.py:159-170]` | `[semantica/graph_store/graph_store.py:159-238]` |
| **QueryEngine**           | Executes parameterized Cypher queries safely with caching and sanitization `[semantica/graph_store/graph_store.py:22-23]` | `[semantica/graph_store/graph_store.py:22-23]` |
| **GraphAnalytics**        | Provides graph algorithms such as shortest path, centrality, and neighbors traversal `[semantica/graph_store/graph_store.py:22-23]` | `[semantica/graph_store/graph_store.py:22-23]` |

Sources: `[semantica/graph_store/graph_store.py:18-24]`, `[semantica/graph_store/graph_store.py:44-238]`

### Diagram: Graph Store Facade Layer Mapping

```mermaid
graph TD
    subgraph Natural_Language_Space
        A["Create a Person vertex"]
        B["Compute shortest path between entities"]
        C["Execute parameterized Cypher query"]
    end

    subgraph Code_Entities_semantica_graph_store
        GraphStore["GraphStore"]
        NodeManager["NodeManager"]
        RelationshipManager["RelationshipManager"]
        QueryEngine["QueryEngine"]
        GraphAnalytics["GraphAnalytics"]
        
        GraphStore --> NodeManager
        GraphStore --> RelationshipManager
        GraphStore --> QueryEngine
        GraphStore --> GraphAnalytics
    end

    A -.-> NodeManager
    B -.-> GraphAnalytics
    C -.-> QueryEngine

    NodeManager -- "create()" --> Backend["Concrete Database Backend"]
    RelationshipManager -- "create()" --> Backend
    QueryEngine -- "execute_query()" --> Backend
```
Sources: `[semantica/graph_store/graph_store.py:18-24]`, `[semantica/graph_store/graph_store.py:44-238]`

---

## Supported Graph Store Backends

Semantica supports four main graph database backends, each implemented as a specialized subclass or client wrapper, encapsulating their connection, query, and operation specifics `[semantica/graph_store/__init__.py:54-61]`.

| Backend       | Implementation Class   | Protocol          | Characteristics                                                  | Key Files & Lines |
|---------------|-----------------------|-------------------|------------------------------------------------------------------|-------------------|
| **Neo4j**     | `Neo4jStore`           | Bolt              | Enterprise-grade, supports full Cypher, APOC & GDS libraries     | `[semantica/graph_store/neo4j_store.py:1-31]` |
| **FalkorDB**  | `FalkorDBStore`        | Redis-based       | Ultra-high performance, sparse matrix operations, OpenCypher    | `[semantica/graph_store/falkordb_store.py:1-20]` |
| **Apache AGE**| `ApacheAgeStore`       | PostgreSQL + AGE  | OpenCypher via SQL wrapper, uses `psycopg2`, separates semantic/internal IDs | `[semantica/graph_store/age_store.py:1-44]` |
| **Neptune**   | `AmazonNeptuneStore`   | Bolt (Neo4j driver)| AWS-managed serverless, IAM auth with SigV4 signing              | `[semantica/graph_store/amazon_neptune.py:1-39]` |

Sources: `[semantica/graph_store/neo4j_store.py:1-31]`, `[semantica/graph_store/falkordb_store.py:1-20]`, `[semantica/graph_store/age_store.py:1-44]`, `[semantica/graph_store/amazon_neptune.py:1-39]`

---

## Query Processing and Injection Sanitization

### Query Engine & Execution Flow

Queries flow through the following sequence:

```mermaid
sequenceDiagram
    participant User as "User"
    participant GraphStore as "GraphStore"
    participant QueryEngine as "QueryEngine"
    participant Backend as "BackendDB"
    
    User->>GraphStore: execute_query(cypher_query, parameters)
    GraphStore->>QueryEngine: execute_query()
    Note right of QueryEngine: Enforces parameterized queries to prevent injection
    QueryEngine->>Backend: execute_query(query, params)
    Backend-->>QueryEngine: raw Records / response
    QueryEngine-->>GraphStore: parsed List[Dict] results
    GraphStore-->>User: return results
```
Sources: `[semantica/graph_store/graph_store.py:240-312]`

- **Sanitization**: The `QueryEngine` requires use of parameterized Cypher queries and applies strict identifier sanitization via `sanitize_identifier` to prevent injection attacks `[semantica/graph_store/graph_store.py:41-42]`.
- **Backend Validation**: Apache AGE implements strict regex-based sanitizers `_sanitize_label` and `_sanitize_rel_type` to ensure label and relationship type safety `[tests/graph_store/test_age_store.py:86-109]` and converts property dictionaries into inline Cypher literals (`_props_to_cypher_literal`) as AGE does not support parameter binding inside Cypher calls `[tests/graph_store/test_age_store.py:140-153]`.

Sources: `[semantica/graph_store/graph_store.py:41-42]`, `[tests/graph_store/test_age_store.py:86-153]`

---

## Implementation Details & Data Flow

### Unified GraphStore Facade

The `GraphStore` class orchestrates backend instantiation from config, connection lifecycle management, and delegates node/relationship operations and queries to the appropriate backend instance `[semantica/graph_store/graph_store.py:18-24]`.

- **NodeManager and RelationshipManager** use dependency-injected backend clients that implement low-level CRUD `[semantica/graph_store/graph_store.py:47-54]`, `[semantica/graph_store/graph_store.py:162-169]`.
- **Backend ID Mapping**: The `GraphStore` maintains a mapping `_app_node_id_map` between application-level string IDs and backend-generated internal IDs, crucial for backends like Neo4j that use transient internal numeric IDs `[tests/graph_store/test_app_id_resolution_1136.py:1-13]`.
- When adding edges, source and target node IDs are resolved via this map before backend invocation, preventing "nodes not found" errors common in prior versions `[tests/graph_store/test_app_id_resolution_1136.py:91-112]`.

Sources: `[semantica/graph_store/graph_store.py:18-24]`, `[tests/graph_store/test_app_id_resolution_1136.py:1-112]`

### Apache AGE Backend - Special Considerations

Apache AGE uses the PostgreSQL SQL engine plus a Cypher procedural wrapper:
- **Labels**: AGE supports exactly one label per vertex; additional labels are held in a property array called `labels` `[tests/graph_store/test_age_store.py:159-164]`.
- **ID Separation**: The internal AGE vertex ID is distinct from the semantic application-level ID `[tests/graph_store/test_age_store.py:16-17]`.
- **Parameterization Defense**: AGE’s SQL `cypher()` function embeds Cypher commands, disallowing parameter binding in Cypher literals—thus, values must be safely serialized into literals with sanitization `[tests/graph_store/test_age_store.py:110-139]`.
- **Result Parsing**: Query results returned as `agtype` are parsed back into Python types including nodes and edges with ID, label, and properties `[tests/graph_store/test_age_store.py:154-184]`.

Sources: `[tests/graph_store/test_age_store.py:16-184]`

### Neo4j Backend - Cypher & Identity Preservation

Neo4j integration leverages the official `neo4j` Python Driver `[semantica/graph_store/neo4j_store.py:4-6]`:
- Entities in query results retain metadata including `_labels`, `_type`, and a stable `_element_id` `[semantica/graph_store/neo4j_store.py:72-82]`.
- Query results are recursively converted to plain Python dicts preserving identity metadata `[semantica/graph_store/neo4j_store.py:66-108]`.
- Data flowing from `GraphStore.execute_query()` is carefully converted preserving node and relationship identity keys to avoid information loss `[tests/graph_store/test_neo4j_execute_query_records.py:1-48]`.

Sources: `[semantica/graph_store/neo4j_store.py:4-108]`, `[tests/graph_store/test_neo4j_execute_query_records.py:1-48]`

---

## Graph Analytics & Routing

The `GraphAnalytics` class offers cross-backend graph algorithms `[semantica/graph_store/graph_store.py:22-23]`:

| Algorithm             | Description                                           | Sources |
|-----------------------|-------------------------------------------------------|---------|
| `shortest_path`       | Compute shortest directed/undirected paths           | `[semantica/graph_store/graph_store.py:22-23]` |
| `get_neighbors`       | Multi-hop neighborhood traversal                      | `[semantica/graph_store/graph_store.py:22-23]` |
| `degree_centrality`   | Compute connectivity degree metrics                   | `[semantica/graph_store/graph_store.py:22-23]` |
| `connected_components`| Connected components identification                   | `[semantica/graph_store/graph_store.py:22-23]` |

Sources: `[semantica/graph_store/graph_store.py:22-23]`

### Diagram: Analytics Routing from Intent to Code

```mermaid
graph TD
    subgraph Natural_Language_Space
        AN1["Find connected components"]
        AN2["Calculate node degree centrality"]
        AN3["Traverse N-hop neighbors"]
    end

    subgraph Code_Entities_semantica_graph_store
        GraphAnalytics["GraphAnalytics"]
        GraphStore["GraphStore"]
        Neo4jStore["Neo4jStore"]
        ApacheAgeStore["ApacheAgeStore"]
        
        AN1 -.-> GraphAnalytics
        AN2 -.-> GraphAnalytics
        AN3 -.-> GraphAnalytics

        GraphAnalytics --> GraphStore
        GraphStore --> Neo4jStore
        GraphStore --> ApacheAgeStore
    end
```
Sources: `[semantica/graph_store/graph_store.py:22-23]`, `[semantica/graph_store/neo4j_store.py:1-31]`, `[tests/graph_store/test_age_store.py:42-51]`

---

## Configuration Management

Backend connection parameters and module settings are managed via a centralized configuration system `[semantica/graph_store/config.py:4-13]`:
- `GraphStoreConfig` aggregates configuration from environment variables, optional config files (YAML/JSON/TOML), and programmatic set calls in a precedence hierarchy `[semantica/graph_store/config.py:14-28]`.
- Key configurable parameters include:
  - **Backend selection**: e.g., `"neo4j"`, `"falkordb"`, `"age"`, `"neptune"` `[semantica/graph_store/config.py:116-146]`.
  - **Connection details**: URIs, hosts, ports, user/pwd, database/graph names `[semantica/graph_store/config.py:121-146]`.
  - **Authentication credentials**: Neo4j or AWS IAM credentials for Neptune `[semantica/graph_store/config.py:138-142]`.
  - **Batch sizes, timeouts, retries** for performance tuning `[semantica/graph_store/config.py:117-120]`.
- Programmatic access is provided via the singleton `graph_store_config` instance for consistent configuration retrieval and updates `[semantica/graph_store/config.py:34-37]`.

Sources: `[semantica/graph_store/config.py:4-37]`, `[semantica/graph_store/config.py:116-146]`

---

## Summary

The `semantica.graph_store` module enables seamless Knowledge Graph backend integration via a standardized facade and manager pattern across heterogeneous graph data platforms: Neo4j, FalkorDB, Apache AGE, and Amazon Neptune `[semantica/graph_store/graph_store.py:1-33]`. Its core components provide CRUD operations, Cypher query processing with injection safety, and graph analytics capabilities `[semantica/graph_store/__init__.py:70-81]`. Connection and authentication lifecycles are managed explicitly, while configuration options allow customization at deployment scale `[semantica/graph_store/config.py:4-13]`. Application ID to internal ID resolution assures data integrity across backend boundaries `[tests/graph_store/test_app_id_resolution_1136.py:1-13]`.

Sources: `[semantica/graph_store/graph_store.py:1-33]`, `[semantica/graph_store/__init__.py:70-81]`, `[semantica/graph_store/config.py:4-13]`, `[tests/graph_store/test_app_id_resolution_1136.py:1-13]`

---

# Page: Vector Store & Embeddings (semantica.vector_store / semantica.embeddings)

# Vector Store & Embeddings (semantica.vector_store / semantica.embeddings)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [semantica/cli.py](semantica/cli.py)
- [semantica/embeddings/text_embedder.py](semantica/embeddings/text_embedder.py)
- [semantica/vector_store/config.py](semantica/vector_store/config.py)
- [semantica/vector_store/decision_embedding_pipeline.py](semantica/vector_store/decision_embedding_pipeline.py)
- [semantica/vector_store/pinecone_store.py](semantica/vector_store/pinecone_store.py)
- [semantica/vector_store/qdrant_store.py](semantica/vector_store/qdrant_store.py)
- [semantica/vector_store/sqlite_vec_store.py](semantica/vector_store/sqlite_vec_store.py)
- [semantica/vector_store/vector_store.py](semantica/vector_store/vector_store.py)
- [semantica/vector_store/weaviate_store.py](semantica/vector_store/weaviate_store.py)
- [tests/cli/test_cli_find_path.py](tests/cli/test_cli_find_path.py)
- [tests/embeddings/test_model_switching.py](tests/embeddings/test_model_switching.py)
- [tests/test_cli_commands.py](tests/test_cli_commands.py)
- [tests/vector_store/test_decision_embedding_pipeline.py](tests/vector_store/test_decision_embedding_pipeline.py)
- [tests/vector_store/test_kg_integration.py](tests/vector_store/test_kg_integration.py)
- [tests/vector_store/test_performance_benchmarks.py](tests/vector_store/test_performance_benchmarks.py)
- [tests/vector_store/test_pinecone_score_direction.py](tests/vector_store/test_pinecone_score_direction.py)
- [tests/vector_store/test_qdrant_score_direction.py](tests/vector_store/test_qdrant_score_direction.py)
- [tests/vector_store/test_sqlite_vec_search_filter.py](tests/vector_store/test_sqlite_vec_search_filter.py)
- [tests/vector_store/test_vector_manager_persistent.py](tests/vector_store/test_vector_manager_persistent.py)
- [tests/vector_store/test_weaviate_store.py](tests/vector_store/test_weaviate_store.py)

</details>



The `semantica.vector_store` and `semantica.embeddings` modules provide the foundational infrastructure for representing, storing, and retrieving semantic and structural information within the Semantica framework. Together, they enable the transition from raw text or graph structures into high-dimensional vector spaces, supporting advanced capabilities such as Semantic Search, GraphRAG, and Decision Intelligence.

Sources: [semantica/vector_store/__init__.py:1-91](), [semantica/embeddings/text_embedder.py:1-80]()

---

## 1. Embeddings Module (`semantica.embeddings`)

The `semantica.embeddings` module is responsible for converting text and graph structures into dense vector representations. It provides a provider-agnostic API that abstracts away the complexities of different embedding models and backends, including dynamic model switching and fallback handling.

### Key Classes & Components
* **`EmbeddingGenerator`**  
  The main abstract entry point to embed text. This class offers standardized embedding generation APIs for downstream components, managing batching, provider selection, and dimensionality consistency.  
  Sources: [semantica/embeddings/text_embedder.py:48-71]()

* **`TextEmbedder`**  
  A concrete implementation focused on text embeddings, supporting embedding provider backends such as ONNX-based `fastembed` or HuggingFace Sentence Transformers integration. It handles dynamic switching, batch processing, progress tracking, and automatic fallback mechanisms.  
  Sources: [semantica/embeddings/text_embedder.py:73-80](), [tests/embeddings/test_model_switching.py:37-61]()

### Natural Language Space to Code Entity Space: Embeddings

Title: "Embedding Generation Architecture"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RawText["UnstructuredTextOrDocuments"]
    end

    subgraph "CodeEntitySpace"
        EmbedGen["EmbeddingGenerator"]
        TxtEmbed["TextEmbedder"]
        FastEmbed["FastEmbedStore"]
        SentTrans["SentenceTransformerProvider"]
        OpenAIProv["OpenAIProvider"]
    end

    subgraph "VectorSpace"
        DenseVec["DenseVectorNumPyArray"]
    end

    RawText --> TxtEmbed
    TxtEmbed --> EmbedGen
    EmbedGen --> FastEmbed
    EmbedGen --> SentTrans
    EmbedGen --> OpenAIProv
    FastEmbed --> DenseVec
    SentTrans --> DenseVec
    OpenAIProv --> DenseVec
```

Sources: [semantica/embeddings/text_embedder.py:48-80]()

---

## 2. Vector Store Backends & Facades (`semantica.vector_store`)

The `semantica.vector_store` module provides a unified interface for storing and searching vector embeddings across a broad spectrum of local, relational, and distributed cloud backends. Configuration files for vector stores are loaded via stdlib `tomllib`.

### VectorStore Facade

The `VectorStore` class acts as a facade managing vector data and interactions with multiple supported backends [tests/vector_store/test_vector_store.py:8-37](). It handles vector storage, metadata management, similarity search, batch operations, and decision-related embeddings across backends including `faiss`, `weaviate`, `qdrant`, `milvus`, `pinecone`, `pgvector`, `sqlite`, and `inmemory` [tests/vector_store/test_vector_store.py:33]().

Sources: [tests/vector_store/test_vector_store.py:8-52]()

### Backend Vector Store Implementations & Utilities

| Backend           | Main Classes / Wrappers                                                        | Key Features                                                      |
|-------------------|-------------------------------------------------------------------------------|------------------------------------------------------------------|
| **FAISS**         | `FAISSStore`, `FAISSIndex` [semantica/vector_store/faiss_store.py:17-21]()     | Local RAM/disk index; Flat, IVF, HNSW; supports L2 and Inner Product metrics; lossless JSON metadata serialization [semantica/vector_store/faiss_store.py:53-104](). |
| **Milvus**        | `MilvusStore`, `MilvusClient`, `MilvusCollection` [semantica/vector_store/milvus_store.py:21-25]() | Distributed server-based; expression-based metadata filtering; partition support; L2, Inner Product, Cosine metrics [semantica/vector_store/milvus_store.py:8-19](). |
| **Weaviate**      | `WeaviateStore`, `WeaviateClient`, `WeaviateSchema`, `WeaviateQuery` [semantica/vector_store/weaviate_store.py:17-21]() | GraphQL-based flexible schema; object vectors with rich metadata; cursor pagination (`iter_all`) with offset fallbacks [semantica/vector_store/weaviate_store.py:8-15](), [tests/vector_store/test_weaviate_store.py:44-105](). |
| **Pinecone**      | `PineconeStore`, `PineconeClient`, `PineconeIndex` [semantica/vector_store/pinecone_store.py:17-21]() | Cloud-managed with namespace isolation; serverless or pod-based indexes; metric-aware score orientation during search [semantica/vector_store/pinecone_store.py:9-15](), [tests/vector_store/test_pinecone_score_direction.py:33-56](). |
| **PgVector**      | `PgVectorStore` [semantica/vector_store/pgvector_store.py:80-90]()            | PostgreSQL extension; connection pooling; JSONB metadata filtering; supports IVFFlat, HNSW indexes [semantica/vector_store/pgvector_store.py:8-15](). |
| **SQLiteVec**     | `SQLiteVecStore` [semantica/vector_store/sqlite_vec_store.py:61-70]()        | Disk-backed SQLite with sqlite-vec extension; L2 and Cosine distances; JSON metadata filtering; thread-safe [semantica/vector_store/sqlite_vec_store.py:8-15](). |
| **InMemory**      | In-memory vector map for testing/development                                 | Simple dictionary storage, threading lock for concurrency.      |

Sources: [semantica/vector_store/__init__.py:51-64](), [semantica/vector_store/faiss_store.py:17-21](), [semantica/vector_store/milvus_store.py:21-25](), [semantica/vector_store/weaviate_store.py:17-21](), [semantica/vector_store/pinecone_store.py:17-21](), [semantica/vector_store/pgvector_store.py:80-90](), [semantica/vector_store/sqlite_vec_store.py:61-70]()

### Example Usage of `VectorStore`:
```python
from semantica.vector_store import VectorStore

store = VectorStore(backend="faiss", dimension=384)
store.store_vectors([[0.1, 0.2, 0.3]], [{"type": "document"}])
results = store.search_vectors([0.1, 0.2, 0.3], k=5)
store.update_vectors(vector_ids, new_vectors)
store.delete_vectors(vector_ids)
```

Sources: [semantica/vector_store/__init__.py:76-90](), [tests/vector_store/test_vector_store.py:38-84]()

### Natural Language Space to Vector Backends Architecture

Title: "Vector Store Backend Resolution Architecture"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        QueryText["SemanticSearchQuery"]
    end

    subgraph "CodeEntitySpace"
        VectorStoreFacade["VectorStore"]
        FAISSStore["FAISSStore"]
        MilvusStore["MilvusStore"]
        WeaviateStore["WeaviateStore"]
        PineconeStore["PineconeStore"]
        PgVectorStore["PgVectorStore"]
        SQLiteVecStore["SQLiteVecStore"]
    end

    subgraph "StorageBackends"
        MemoryDisk["LocalRAMOrDiskFile"]
        MilvusSrv["MilvusServerCluster"]
        WeaviateSrv["WeaviateCloudInstance"]
        PineconeCloud["PineconeCloudAPI"]
        PostgresDB["PostgreSQLAndPgvector"]
        SQLiteDB["SQLiteAndSqliteVec"]
    end

    QueryText --> VectorStoreFacade
    VectorStoreFacade --> FAISSStore
    VectorStoreFacade --> MilvusStore
    VectorStoreFacade --> WeaviateStore
    VectorStoreFacade --> PineconeStore
    VectorStoreFacade --> PgVectorStore
    VectorStoreFacade --> SQLiteVecStore

    FAISSStore --> MemoryDisk
    MilvusStore --> MilvusSrv
    WeaviateStore --> WeaviateSrv
    PineconeStore --> PineconeCloud
    PgVectorStore --> PostgresDB
    SQLiteVecStore --> SQLiteDB
```

Sources:  
[semantica/vector_store/faiss_store.py:1-104](),  
[semantica/vector_store/milvus_store.py:1-86](),  
[semantica/vector_store/weaviate_store.py:1-192](),  
[semantica/vector_store/pinecone_store.py:1-161](),  
[semantica/vector_store/pgvector_store.py:1-172](),  
[semantica/vector_store/sqlite_vec_store.py:1-141]()

---

## 3. Hybrid Search, RRF Fusion & Metadata Filtering

This section describes how Semantica integrates vector similarity with structured metadata filtering and fusion strategies to improve the quality and relevance of retrieval results.

### Hybrid Search

The `HybridSearch` class orchestrates combined vector and metadata filtered search operations across one or more vector sources [semantica/vector_store/hybrid_search.py:1-36](). It supports multi-stage searches that filter and rank results using both semantic similarity and contextual metadata.

Sources: [semantica/vector_store/hybrid_search.py:1-36]()

### Metadata Filtering

The `MetadataFilter` class provides a builder pattern interface to define structured metadata conditions with operators such as equality (`eq`), inequality (`ne`), range operators (`gt`, `gte`, `lt`, `lte`), list membership (`in`), and substring contains (`contains`) [semantica/vector_store/hybrid_search.py:48-138]().

Legacy filter arguments passed via `filter=` are safely popped and mapped to `metadata_filter` via `pop_legacy_filter()` [semantica/vector_store/hybrid_search.py:141-170]().

Sources: [semantica/vector_store/hybrid_search.py:48-170]()

### Ranking and Fusion Strategies

`SearchRanker` supports multiple strategies for merging ranked results from multiple search sources [semantica/vector_store/hybrid_search.py:173-182]():

- **Reciprocal Rank Fusion (RRF)**: Combines ranks by summing reciprocal rank scores using formula:

  $$ \text{Score}(d) = \sum_{m \in M} \frac{1}{k + \text{rank}_m(d)} $$

  where $k$ (default 60) smooths ranks and avoids dominance by a single source.

- **Weighted Average** offers weighted score combinations across sources.

Sources: [semantica/vector_store/hybrid_search.py:173-188](), [semantica/vector_store/__init__.py:33-50]()

---

## 4. Decision Embedding Pipeline

The `DecisionEmbeddingPipeline` connects decision intelligence artifacts to vector and graph stores by generating rich multi-part embeddings that capture both semantic content and graph structural context [semantica/vector_store/decision_embedding_pipeline.py:1-52]().

### Pipeline Architecture & Components

- **Input**: Decision records with fields such as `scenario`, `reasoning`, `outcome`, `confidence`, `entities`, and `category` [tests/vector_store/test_decision_embedding_pipeline.py:36-44]().

- **Semantic Embeddings**: Generated by embedding the combined decision textual data using `VectorStore.embed()` (which delegates to the configured embedding backend) [tests/vector_store/test_decision_embedding_pipeline.py:140-148]().

- **Structural Embeddings**: Generated by graph-based embedding of decision-associated entities in the knowledge graph using algorithms like `Node2Vec` from the KG, optionally enhanced with path finding, community detection, centrality weighting, and connectivity analysis [semantica/vector_store/decision_embedding_pipeline.py:53-156]().

- **Combined Embeddings**: Fuse semantic and structural embeddings by weighted linear combination, configurable with parameters like `semantic_weight` and `structural_weight` [semantica/vector_store/decision_embedding_pipeline.py:127-130]().

Sources: [semantica/vector_store/decision_embedding_pipeline.py:1-156](), [tests/vector_store/test_decision_embedding_pipeline.py:36-130]()

### Key Classes & Methods

- `DecisionEmbeddingPipeline.__init__`: Initializes with vector store, optional graph store, and embedding weights [semantica/vector_store/decision_embedding_pipeline.py:80-131]().  
- `process_decision()`: Validates input, generates semantic and structural embeddings, combines them, stores embeddings and metadata in vector store [tests/vector_store/test_decision_embedding_pipeline.py:64-81]().  
- `process_decision_batch()`: Processes multiple decisions efficiently using batching [tests/vector_store/test_decision_embedding_pipeline.py:97-120]().  
- `_generate_semantic_embedding()`: Invokes embedder for textual data, with fallback on vector dimension [tests/vector_store/test_decision_embedding_pipeline.py:140-159]().  
- `_generate_structural_embedding()`: Computes graph-based structural embeddings for linked entities [tests/vector_store/test_decision_embedding_pipeline.py:160-174]().

Sources: [semantica/vector_store/decision_embedding_pipeline.py:80-131](), [tests/vector_store/test_decision_embedding_pipeline.py:64-174]()

### Code to Concept Diagram: Decision Embedding Pipeline

Title: "Decision Embedding Pipeline Architecture"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DecisionText["DecisionTextAttributes"]
        KGEntities["LinkedGraphEntities"]
    end

    subgraph "CodeEntitySpace"
        DecisionPipe["DecisionEmbeddingPipeline"]
        SemanticEmbed["_generate_semantic_embedding"]
        StructuralEmbed["_generate_structural_embedding"]
        VectorStore["VectorStore"]
        HybridSimCalc["HybridSimilarityCalculator"]
        Node2Vec["NodeEmbedder"]
    end

    DecisionText --> SemanticEmbed
    KGEntities --> StructuralEmbed
    StructuralEmbed --> Node2Vec
    SemanticEmbed --> DecisionPipe
    StructuralEmbed --> DecisionPipe
    DecisionPipe --> VectorStore
    DecisionPipe --> HybridSimCalc
```

Sources:  
[semantica/vector_store/decision_embedding_pipeline.py:1-158](),  
[tests/vector_store/test_decision_embedding_pipeline.py:17-150]()

---

# Summary

The `semantica.embeddings` and `semantica.vector_store` modules jointly enable:

- Multiple embedding providers abstracted via `EmbeddingGenerator` with dynamic model switching.
- Multiple vector store backends supporting local, relational, and cloud vector databases.
- Unified vector storage interface with metadata and namespace handling.
- Hybrid semantic + structured metadata filtering search with advanced result fusion strategies (RRF).
- A specialized decision embedding pipeline combining textual and graph-based embeddings with hybrid similarity scoring.

Sources: [semantica/vector_store/__init__.py:76-90]()

---

# Page: Triplet Store & SPARQL (semantica.triplet_store)

# Triplet Store & SPARQL (semantica.triplet_store)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [semantica/triplet_store/blazegraph_store.py](semantica/triplet_store/blazegraph_store.py)
- [semantica/triplet_store/config.py](semantica/triplet_store/config.py)
- [semantica/triplet_store/jena_store.py](semantica/triplet_store/jena_store.py)
- [semantica/triplet_store/rdf4j_store.py](semantica/triplet_store/rdf4j_store.py)
- [tests/triplet_store/test_get_triplets_filters.py](tests/triplet_store/test_get_triplets_filters.py)

</details>



The `semantica.triplet_store` module provides W3C-standard RDF storage and **SPARQL 1.1** query capabilities. It acts as the bridge between Semantica's internal knowledge graph structures and the Semantic Web ecosystem, enabling interoperability with OWL reasoning, SKOS vocabularies, and enterprise RDF databases [semantica/triplet_store/triplet_store.py:1-15]().

## Purpose and Scope

The scope of `semantica.triplet_store` encompasses unified RDF storage abstraction across multiple backend databases, SPARQL 1.1 query execution and optimization, secure parameter escaping against injection vulnerabilities, named graph scoping, and bulk loading operations [semantica/triplet_store/triplet_store.py:1-15]().

Sources: [semantica/triplet_store/triplet_store.py:1-15]()

## System Architecture

The module is built around a unified `TripletStore` interface that abstracts away the differences between specific RDF backends. It handles the translation of internal knowledge graph structures into N-Triples or SPARQL Update commands [semantica/triplet_store/triplet_store.py:40-46]().

### Code-to-Entity Mapping: Core Triplet Store Subsystem

The following diagram bridges high-level architectural concepts (Natural Language Space) to their specific implementation classes and files in the codebase (Code Entity Space).

**Diagram: Triplet Store Component Mapping**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["UserApplication"] --> |"UnifiedTripletStore"| TS_Concept["TripletStoreFacade"]
        TS_Concept --> QE_Concept["SPARQLQueryEngine"]
        TS_Concept --> BL_Concept["BulkDataLoader"]
        TS_Concept --> Backends["RDFStoreBackends"]
    end

    subgraph "CodeEntitySpace"
        User --> TS["TripletStore (semantica/triplet_store/triplet_store.py)"]
        TS --> QE["QueryEngine (semantica/triplet_store/query_engine.py)"]
        TS --> BL["BulkLoader (semantica/triplet_store/bulk_loader.py)"]
        TS --> BG["BlazegraphStore (semantica/triplet_store/blazegraph_store.py)"]
        TS --> JS["JenaStore (semantica/triplet_store/jena_store.py)"]
        TS --> R4["RDF4JStore (semantica/triplet_store/rdf4j_store.py)"]
        TS --> AZ["AnzoStore (semantica/triplet_store/anzo_store.py)"]
        TS --> OX["OxigraphStore (semantica/triplet_store/oxigraph_store.py)"]
    end
```

Sources: [semantica/triplet_store/triplet_store.py:40-156]()

### Code-to-Entity Mapping: Backend Execution & Security Pipeline

This second mapping diagram connects abstract query and insertion workflows to the concrete escaping, validation, and backend execution methods implemented in the codebase.

**Diagram: Query Execution and Security Pipeline Mapping**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Q_Concept["SPARQLQuery"] --> Sanitize["InjectionDefense"]
        Sanitize --> Exec["StoreExecution"]
    end

    subgraph "CodeEntitySpace"
        Q_Concept --> QE_Exec["QueryEngine.execute_query (semantica/triplet_store/query_engine.py)"]
        Sanitize --> Escaping["sparql_escaping.validate_uri (semantica/triplet_store/sparql_escaping.py)"]
        Escaping --> StoreUpdate["BlazegraphStore._build_insert_data (semantica/triplet_store/blazegraph_store.py)"]
        StoreUpdate --> RDF4J_Exec["RDF4JStore.execute_sparql (semantica/triplet_store/rdf4j_store.py)"]
        StoreUpdate --> Jena_Exec["JenaStore.execute_sparql (semantica/triplet_store/jena_store.py)"]
    end
```

Sources: [semantica/triplet_store/query_engine.py:112-184](), [semantica/triplet_store/blazegraph_store.py:136-172](), [semantica/triplet_store/rdf4j_store.py:187-210](), [semantica/triplet_store/jena_store.py:79-111]()

Sources: [semantica/triplet_store/triplet_store.py:40-192](), [semantica/triplet_store/blazegraph_store.py:1-172](), [semantica/triplet_store/rdf4j_store.py:1-186]()

## Core Implementation

### TripletStore Interface

The `TripletStore` class is the primary entry point for all RDF operations. It supports five main backends: `blazegraph`, `jena`, `rdf4j`, `anzo`, and `oxigraph`. During initialization, it validates the selected backend string and configures the correct backend store class, passing endpoint URLs and other configurations [semantica/triplet_store/triplet_store.py:40-156]().

Key capabilities include:
- **Unified CRUD interface**: Provides methods to add, retrieve, and delete RDF triplets in a backend-agnostic manner [semantica/triplet_store/triplet_store.py:8-14]().
- **Backend Selection & Initialization**: Dynamically imports and instantiates the backend adapter based on configuration [semantica/triplet_store/triplet_store.py:96-164]().
- **Knowledge Graph Storage**: The `store()` method accepts knowledge graphs and ontologies in dictionary or object form, converts them to RDF triplets, and uploads them to the backend [semantica/triplet_store/triplet_store.py:165-192]().

```python
from semantica.semantic_extract.triplet_extractor import Triplet
from semantica.triplet_store import TripletStore

store = TripletStore(backend="blazegraph", endpoint="http://localhost:9999/blazegraph")
triplet = Triplet(subject="http://example.org/s", predicate="http://example.org/p", object="http://example.org/o")
store.add_triplet(triplet)
results = store.execute_query("SELECT * WHERE { ?s ?p ?o } LIMIT 10")
```

Sources: [semantica/triplet_store/triplet_store.py:40-192]()

### SPARQL Query Engine

The `QueryEngine` class orchestrates SPARQL 1.1 query execution, caching, optimization, and validation. It works closely with backend store instances to submit queries and process results [semantica/triplet_store/query_engine.py:74-184]().

Features include:
- **Query Caching**: Caches results of identical queries for performance [semantica/triplet_store/query_engine.py:105-169]().
- **Query Optimization**: Optimizes SPARQL queries before execution if enabled [semantica/triplet_store/query_engine.py:106-178]().
- **Named Graph Support**: Honors named graph scope parameters to target subsets of the RDF data [semantica/triplet_store/query_engine.py:133-142]().
- **Alignment Expansion**: Supports expanding URIs via `owl:sameAs` or `skos:exactMatch` alignments to query semantically equivalent entities across ontologies [tests/triplet_store/test_triplet_store.py:112-136]().
- **CONSTRUCT Query Handling**: Distinguishes `CONSTRUCT` queries to process triple results instead of bindings [semantica/triplet_store/query_engine.py:45-60]().

**Data Flow: SPARQL Execution with Alignment Expansion**

```mermaid
sequenceDiagram
    participant App as "UserApplication"
    participant QE as "QueryEngine (semantica/triplet_store/query_engine.py)"
    participant BE as "BlazegraphStore (semantica/triplet_store/blazegraph_store.py)"
    
    App->>QE: "execute_query(sparql, use_alignments=True)"
    QE->>QE: "expand_entity_uri(uri, store_backend, use_alignments=True)"
    Note right of QE: "Finds owl:sameAs or skos:exactMatch via SPARQL"
    QE->>BE: "execute_sparql(SELECT ?aligned WHERE { <uri> owl:sameAs ?aligned })"
    BE-->>QE: "[uri1, uri2]"
    QE->>QE: "build_values_clause('subject', [uri1, uri2])"
    QE->>BE: "execute_sparql(FinalQuery with VALUES clause)"
    BE-->>App: "QueryResult (Bindings)"
```

Sources: [semantica/triplet_store/query_engine.py:74-184](), [tests/triplet_store/test_triplet_store.py:102-161]()

## Backend Specifications

| Backend | Implementation Class | Best For | Capabilities |
| :--- | :--- | :--- | :--- |
| **Blazegraph** | `BlazegraphStore` | Production, High Scale | SPARQL 1.1 Update, Named Graphs, Namespace Management [semantica/triplet_store/blazegraph_store.py:48-58]() |
| **Oxigraph** | `OxigraphStore` | Local Dev, Embedded | In-memory or Persistent, Named Graphs, Zero Infrastructure [docs/storage-backends.md:26]() |
| **Apache Jena** | `JenaStore` | Local Dev, rdflib integration | rdflib Dataset-backed, SPARQL read/update via remote Fuseki endpoint [semantica/triplet_store/jena_store.py:49-55]() |
| **RDF4J** | `RDF4JStore` | Enterprise Java ecosystem | REST API, Transactions, Named Graph support [semantica/triplet_store/rdf4j_store.py:43-49]() |
| **Anzo** | `AnzoStore` | Enterprise Decision Intelligence | Cambridge Semantics Anzo integration, Named Graphs [docs/storage-backends.md:41]() |

Sources: [semantica/triplet_store/triplet_store.py:93-156](), [docs/storage-backends.md:22-46](), [semantica/triplet_store/blazegraph_store.py:48-58](), [semantica/triplet_store/jena_store.py:49-55](), [semantica/triplet_store/rdf4j_store.py:43-49]()

### Blazegraph Implementation

- Connects via REST API to Blazegraph namespaces [semantica/triplet_store/blazegraph_store.py:60-87]().
- Automatically detects `CONSTRUCT` queries using a shared regex from `sparql_escaping` to switch the HTTP Accept header and parse Turtle results into triples [semantica/triplet_store/blazegraph_store.py:120-135]().
- Builds SPARQL Update strings for inserting and deleting triplets [semantica/triplet_store/blazegraph_store.py:136-172]().
- Manages graph namespace and authentication [semantica/triplet_store/blazegraph_store.py:60-83]().

Sources: [semantica/triplet_store/blazegraph_store.py:48-161]()

### RDF4J Implementation

- Integrates with Eclipse RDF4J repositories through HTTP REST interface [semantica/triplet_store/rdf4j_store.py:43-49]().
- Supports repository creation and configuration via POST requests [semantica/triplet_store/rdf4j_store.py:119-154]().
- Manages transactions to batch updates atomically [semantica/triplet_store/rdf4j_store.py:155-186]().
- Uses distinct update and query endpoints derived from the base URL and repository ID [semantica/triplet_store/rdf4j_store.py:102-109]().
- Detects CONSTRUCT queries to control Accept headers and parse Turtle results [semantica/triplet_store/rdf4j_store.py:110-118]().

Sources: [semantica/triplet_store/rdf4j_store.py:43-185]()

### Apache Jena & rdflib Integration

- Uses `rdflib.Dataset` for local named graph support [semantica/triplet_store/jena_store.py:76-90]().
- Connects to remote Fuseki endpoints using `SPARQLUpdateStore` to allow read and write operations [semantica/triplet_store/jena_store.py:92-111]().
- Explicitly disables `default_union` to ensure graph query scoping behaves strictly [semantica/triplet_store/jena_store.py:83-90]().
- Uses careful URL suffix handling to derive `/query` and `/update` service endpoints consistently [semantica/triplet_store/jena_store.py:119-149]().
- Leverages native rdflib parsing for CONSTRUCT query results, preserving literal metadata for datatype and language tags [tests/triplet_store/test_jena_store.py:15-63]().

Sources: [semantica/triplet_store/jena_store.py:50-160](), [tests/triplet_store/test_jena_store.py:15-63]()

### CONSTRUCT Query Templates & Named Graphs

- The `semantica.triplet_store.construct_templates` subsystem manages parametrized SPARQL CONSTRUCT queries, including validation and parameter injection [semantica/triplet_store/construct_templates.py:1-44]().
- Named graphs are supported by backends like `blazegraph`, `rdf4j`, `anzo`, and `oxigraph` to allow scoping of triples within datasets [semantica/triplet_store/triplet_store.py:49-54]().
- Query parameters `graph` and `graphs` enable context isolation and dataset diffing for snapshot comparison [semantica/triplet_store/config.py:112-114]().

Sources: [semantica/triplet_store/construct_templates.py:1-44](), [semantica/triplet_store/triplet_store.py:49-54](), [semantica/triplet_store/config.py:112-114]()

## SPARQL Escaping and Injection Defenses

The module employs comprehensive defenses against injection vulnerabilities from unescaped IRIs or literals:
- **URI Validation**: `sparql_escaping.validate_uri()` rejects syntactically invalid or malicious IRIs before query construction [tests/triplet_store/test_sparql_injection.py:41-46]().
- **Literal Escaping**: `escape_literal()` applies string literal escaping for quotes, backslashes, and manages language tags or typed literals safely [tests/triplet_store/test_blazegraph_store.py:45-99]().
- **Datatype Normalization**: `resolve_datatype_iri()` expands prefixes like `xsd:` or `rdf:` into full absolute IRIs to prevent ambiguity [tests/triplet_store/test_blazegraph_store.py:115-142]().
- **CONSTRUCT Query Detection**: Uses a shared regular expression to detect CONSTRUCT queries and apply correct Accept headers [semantica/triplet_store/blazegraph_store.py:120-135]().

Security regression tests explicitly verify defenses against injection payloads such as closing IRI tokens early to append commands like `CLEAR ALL` [tests/triplet_store/test_sparql_injection.py:1-147]().

Sources: [semantica/triplet_store/sparql_escaping.py:25-106](), [tests/triplet_store/test_sparql_injection.py:1-147]()

## Bulk Loader

- The `BulkLoader` class enables efficient ingestion of large volumes of triples in batches [semantica/triplet_store/triplet_store.py:94]().
- Supports retry logic, progress tracking, and error reporting to maintain robustness.
- Used by `TripletStore.add_triplets()` to optimize load performance during knowledge graph population [tests/triplet_store/test_triplet_store.py:46-74]().
- Tracks execution metrics including total, loaded, failed triplets, and batch counts [tests/triplet_store/test_triplet_store.py:56-62]().

Sources: [semantica/triplet_store/triplet_store.py:94](), [tests/triplet_store/test_triplet_store.py:46-74]()

---

# Page: Deduplication & Conflict Resolution

# Deduplication & Conflict Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [semantica/conflicts/config.py](semantica/conflicts/config.py)
- [semantica/conflicts/conflict_resolver.py](semantica/conflicts/conflict_resolver.py)
- [semantica/deduplication/config.py](semantica/deduplication/config.py)
- [semantica/embeddings/config.py](semantica/embeddings/config.py)
- [semantica/export/config.py](semantica/export/config.py)
- [semantica/ingest/config.py](semantica/ingest/config.py)
- [semantica/kg/config.py](semantica/kg/config.py)
- [semantica/normalize/config.py](semantica/normalize/config.py)
- [semantica/ontology/config.py](semantica/ontology/config.py)
- [semantica/parse/config.py](semantica/parse/config.py)
- [semantica/semantic_extract/config.py](semantica/semantic_extract/config.py)
- [tests/conflicts/test_conflicts.py](tests/conflicts/test_conflicts.py)

</details>



The Deduplication and Conflict Resolution subsystems ensure the Knowledge Graph remains a trusted single source of truth by identifying redundant entities across disparate ingestion sources and resolving semantic or property contradictions. These modules transition data from raw extractions into a unified, high-confidence semantic network via `semantica.deduplication` and `semantica.conflicts`.

Sources: [semantica/deduplication/duplicate_detector.py:4-28](), [semantica/conflicts/conflict_detector.py:4-43]()

---

## Entity Deduplication

The `semantica.deduplication` module provides a multi-stage pipeline for identifying and merging duplicate entities [semantica/deduplication/duplicate_detector.py:4-28](). It supports pairwise comparison for small datasets and cluster-based batch processing for large-scale graphs [semantica/deduplication/duplicate_detector.py:75-96](). Configuration is managed via `DeduplicationConfig`, supporting environment variables (`DEDUP_SIMILARITY_THRESHOLD`, `DEDUP_CONFIDENCE_THRESHOLD`), YAML/JSON/TOML files, and programmatic overrides [semantica/deduplication/config.py:49-136]().

Sources: [semantica/deduplication/duplicate_detector.py:4-28](), [semantica/deduplication/duplicate_detector.py:75-96](), [semantica/deduplication/config.py:49-136]()

### Similarity Calculation

The `SimilarityCalculator` (`[semantica/deduplication/similarity_calculator.py:71-93]()`) is the core engine for entity comparison. It calculates a composite similarity score between two entities based on several weighted factors:

1.  **String Similarity**: Compares entity names or text attributes using algorithms like Levenshtein distance, Jaro, or Jaro-Winkler similarity [semantica/deduplication/similarity_calculator.py:13-15]().

2.  **Property Similarity**: Compares key-value pairs of entity properties with type-aware matching [semantica/deduplication/similarity_calculator.py:18-18]().

3.  **Relationship Similarity**: Computes similarity of entity relationships using Jaccard similarity over sets of predicates and objects [semantica/deduplication/similarity_calculator.py:17-17]().

4.  **Embedding Similarity**: Calculates cosine similarity between entity embedding vectors for semantic comparison [semantica/deduplication/similarity_calculator.py:16-16]().

The calculator normalizes weights and optionally applies prefilters to short-circuit expensive similarity calculations for clearly non-matching pairs. The `_prefilter_pair` method drops pairs based on length ratio, token overlap, type mismatches, or shared tokens [semantica/deduplication/similarity_calculator.py:162-165]().

Tests confirm proper assignment of similarity scores and prevention of duplicates across type mismatches [tests/deduplication/test_deduplication.py:46-66](), [tests/deduplication/test_deduplication.py:92-105]().

Sources: [semantica/deduplication/similarity_calculator.py:71-93](), [semantica/deduplication/similarity_calculator.py:13-18](), [semantica/deduplication/similarity_calculator.py:162-165](), [tests/deduplication/test_deduplication.py:46-66](), [tests/deduplication/test_deduplication.py:92-105]()

### Large-Scale Deduplication & Clustering

To scale deduplication, Semantica offers optimized detection and clustering:

-   `DuplicateDetector`: Handles entity duplicate discovery using configured similarity and confidence thresholds [semantica/deduplication/duplicate_detector.py:75-96](). It provides both pairwise and batch detection capabilities [semantica/deduplication/duplicate_detector.py:97-134]().

-   `ClusterBuilder`: Constructs transitive duplicate groups using the Union-Find (disjoint set union) algorithm. This enables grouping connected duplicates efficiently, ensuring entities transitively linked by duplication merge into a single cluster [semantica/deduplication/duplicate_detector.py:65-73](), [semantica/deduplication/methods.py:101-102]().

The overall flow begins with `SimilarityCalculator` scoring pairs, followed by `DuplicateDetector` filtering candidates, and `ClusterBuilder` grouping duplicates. These groups can then be passed to the entity merging component.

Sources: [semantica/deduplication/duplicate_detector.py:65-96](), [semantica/deduplication/similarity_calculator.py:71-93](), [semantica/deduplication/methods.py:101-102]()

---

Title: "Entity Deduplication Data Flow"

```mermaid
graph TD
    subgraph "Natural Language Space"
        InputApple1["\"Apple Inc.\" (Source A)"]
        InputApple2["\"Apple\" (Source B)"]
    end

    subgraph "Code Entity Space"
        SimilarityCalculator["SimilarityCalculator"]
        DuplicateDetector["DuplicateDetector"]
        ClusterBuilder["ClusterBuilder"]
        EntityMerger["EntityMerger"]
        UnifiedEntity["Unified Entity: \"Apple Inc.\""]
    end

    InputApple1 --> SimilarityCalculator
    InputApple2 --> SimilarityCalculator
    SimilarityCalculator -->|"SimilarityResult"| DuplicateDetector
    DuplicateDetector -->|"DuplicateCandidate"| ClusterBuilder
    ClusterBuilder -->|"DuplicateGroup"| EntityMerger
    EntityMerger -->|"MergeResult"| UnifiedEntity
```

Sources: [semantica/deduplication/similarity_calculator.py:71-93](), [semantica/deduplication/duplicate_detector.py:52-73](), [semantica/deduplication/duplicate_detector.py:75-96](), [semantica/deduplication/similarity_calculator.py:10-12]()

---

## Entity Merging & Strategies

After duplicates are identified and grouped, those entities must be merged into a consolidated canonical representation. This is managed by the `EntityMerger` and guided by customizable merge strategies from the `MergeStrategyManager` [semantica/deduplication/entity_merger.py:9-11](), [semantica/deduplication/merge_strategy.py:85-105]().

### Merge Strategies

Semantica defines several standard strategies encapsulated in the `ResolutionStrategy` / `MergeStrategy` enums:

| Strategy                  | Code Enumeration                      | Description                                                                                 |
| :------------------------ | :------------------------------------ | :------------------------------------------------------------------------------------------ |
| **Keep First**            | `MergeStrategy.KEEP_FIRST`            | Retains the first entity encountered in the duplicate group                                 |
| **Keep Last**             | `MergeStrategy.KEEP_LAST`             | Retains the last entity encountered                                                         |
| **Keep Most Complete**    | `MergeStrategy.KEEP_MOST_COMPLETE`    | Selects the entity with the most non-null properties and relationships                      |
| **Keep Highest Confidence** | `MergeStrategy.KEEP_HIGHEST_CONFIDENCE` | Chooses entity with the highest extraction confidence score                                 |
| **Merge All**             | `MergeStrategy.MERGE_ALL`             | Merges all properties and relationships, resolving conflicts via property-specific rules    |

These strategies allow tuning merge behavior to domain needs. The manager supports registration of custom strategies and per-property merge rules, including custom conflict resolution callbacks [semantica/deduplication/merge_strategy.py:65-74]().

The `EntityMerger` executes merges according to these strategies, preserving provenance and relationships while accumulating or resolving property-level conflicts.

Sources: [semantica/deduplication/merge_strategy.py:54-63](), [semantica/deduplication/merge_strategy.py:65-74](), [semantica/deduplication/merge_strategy.py:85-105](), [semantica/deduplication/entity_merger.py:9-11]()

---

## Conflict Detection & Resolution

As entities from multiple sources are merged, conflicts inevitably arise due to differing or contradictory data values. The `semantica.conflicts` subsystem is responsible for identifying and resolving these conflicts at a granular level [semantica/conflicts/conflict_detector.py:4-17](). Configurations are managed through `ConflictsConfig` [semantica/conflicts/config.py:50-123]().

### ConflictDetector

The `ConflictDetector` identifies different classes of conflicts in entity data:

-   **Value Conflicts**: Disagreements on property values (e.g., different reported revenue figures) [semantica/conflicts/conflict_detector.py:71-71]().

-   **Type Conflicts**: Divergent entity classification types for the same ID (e.g., "Person" vs "Organization") [semantica/conflicts/conflict_detector.py:72-72]().

-   **Relationship Conflicts**: Contradictions in entity relationships or their properties [semantica/conflicts/conflict_detector.py:73-73]().

-   **Temporal Conflicts**: Overlapping or inconsistent time intervals for temporal facts [semantica/conflicts/conflict_detector.py:74-74]().

-   **Logical Conflicts**: Violations of domain logic or ontology constraints [semantica/conflicts/conflict_detector.py:75-75]().

Severity is scored (low, medium, high, critical) based on factors like property importance, value discrepancies, and number of conflicting sources. Confidence scores reflect source credibility and value diversity [semantica/conflicts/conflict_detector.py:19-24](), [semantica/conflicts/conflict_detector.py:79-93]().

Sources: [semantica/conflicts/conflict_detector.py:4-43](), [semantica/conflicts/conflict_detector.py:71-75](), [semantica/conflicts/conflict_detector.py:79-93](), [semantica/conflicts/config.py:50-123]()

### ConflictResolver

Once conflicts are detected, resolution strategies can be applied via the `ConflictResolver` [semantica/conflicts/conflict_resolver.py:128-138]() which supports:

-   **Voting**: Majority selection of the most frequently observed value across sources [semantica/conflicts/conflict_resolver.py:11-14]().

-   **Credibility-Weighted Resolution**: Weighted selection based on source trustworthiness scores from `SourceTracker` [semantica/conflicts/conflict_resolver.py:16-21]().

-   **Temporal Criteria**: Most recent or first seen values chosen based on timestamps [semantica/conflicts/conflict_resolver.py:22-26]().

-   **Highest Confidence**: Value from source with greatest confidence score selected [semantica/conflicts/conflict_resolver.py:27-29]().

-   **Manual or Expert Review**: Flagging conflicts for human analysis when automatic resolution is insufficient [semantica/conflicts/conflict_resolver.py:31-34]().

The resolver utilizes a internal helper function `_hashable_key()` [semantica/conflicts/conflict_resolver.py:71-100]() to safely handle unhashable conflicting values (such as nested dictionaries or lists) using deterministic JSON serialization and fallback tags (`"h"`, `"j"`, `"r"`), ensuring robust Counter-based aggregations and prevent type aliasing bugs.

The resolver integrates with `SourceTracker` to access metadata and provenance, tracking resolution decisions and supporting progress monitoring during large batch operations.

Sources: [semantica/conflicts/conflict_resolver.py:11-34](), [semantica/conflicts/conflict_resolver.py:71-100](), [semantica/conflicts/conflict_resolver.py:128-138]()

---

Title: "Conflict Resolution Architecture"

```mermaid
graph TD
    subgraph "Natural Language Space"
        RawDoc1["\"Apple Revenue: $391B\" (Source: SEC)"]
        RawDoc2["\"Apple Revenue: $383B\" (Source: Reuters)"]
    end

    subgraph "Code Entity Space"
        ConflictDetector["ConflictDetector"]
        ConflictResolver["ConflictResolver"]
        SourceTracker["SourceTracker"]
        InvestigationGuideGenerator["InvestigationGuideGenerator"]
        HumanAuditor["Human Auditor"]
    end

    RawDoc1 --> ConflictDetector
    RawDoc2 --> ConflictDetector
    ConflictDetector -->|"Conflict (Severity: High)"| ConflictResolver
    ConflictResolver -->|"ResolutionResult"| SourceTracker
    ConflictDetector -->|"ConflictReport"| InvestigationGuideGenerator
    InvestigationGuideGenerator -->|"InvestigationGuide"| HumanAuditor
```

Sources: [semantica/conflicts/conflict_detector.py:79-94](), [semantica/conflicts/conflict_resolver.py:70-80](), [semantica/conflicts/source_tracker.py:74-85](), [semantica/conflicts/conflict_resolver.py:83-94]()

---

## Provenance & Investigation

Preserving the provenance and lineage of data is vital for resolving conflicts and auditing decisions.

### SourceTracker

The `SourceTracker` maintains mappings from entities and properties to their original source references [semantica/conflicts/source_tracker.py:98-108](). It uses nested dictionaries mapping entity IDs and property names to `PropertySource` objects, which aggregate `SourceReference` instances. Each `SourceReference` contains document ID, page, timestamp, confidence, and metadata [semantica/conflicts/source_tracker.py:75-85]().

The tracker supports batch updates via `track_sources_batch()` (with failure-safe tracking statistics as tested in [tests/conflicts/test_conflicts.py:88-111]()), registers source credibility scores to weight conflict resolutions, and maintains a traceability chain of provenance enabling detailed auditing and error investigation [semantica/conflicts/source_tracker.py:130-150]().

Sources: [semantica/conflicts/source_tracker.py:74-136](), [tests/conflicts/test_conflicts.py:88-111]()

### InvestigationGuideGenerator

When automated resolution is insufficient (e.g., conflict severity critical), the `InvestigationGuideGenerator` produces detailed step-by-step guides for human analysts [semantica/conflicts/conflict_detector.py:95-104](), [semantica/conflicts/investigation_guide.py:1-30](). These guides summarize conflicting values, source credibility, timestamps, and recommended manual actions, facilitating efficient conflict adjudication and compliance audits.

Sources: [semantica/conflicts/conflict_detector.py:95-104](), [semantica/conflicts/investigation_guide.py:1-30]()

---

# Summary

The Deduplication & Conflict Resolution subsystem in Semantica orchestrates a layered approach to eliminate data redundancy and resolve contradictions:

-   `SimilarityCalculator` robustly scores entity similarity accounting for multiple semantic factors.

-   `DuplicateDetector` and `ClusterBuilder` identify duplicate entity pairs and aggregate them into transitive duplicate groups.

-   `EntityMerger` applies customizable merge strategies to synthesize consolidated entities from duplicates.

-   `ConflictDetector` identifies multiple conflict types across properties, types, relationships, and temporal dimensions.

-   `ConflictResolver` applies configurable automated strategies leveraging source credibility, timestamps, and safe unhashable key hashing (`_hashable_key()`), complemented by manual review workflows.

-   `SourceTracker` preserves detailed provenance for traceability and supports batch conflict analysis.

-   `InvestigationGuideGenerator` produces human-readable diagnostic guides to assist analysts in difficult resolution cases.

Together, these modules maintain a consistent, high-quality Knowledge Graph foundation, enabling reliable downstream intelligence and decision-making.

Sources: [semantica/deduplication/__init__.py](), [semantica/conflicts/__init__.py]()

---

Title: "Deduplication Module Overview"

```mermaid
graph TD
    NLSpace["Natural Language Input Entities"]
    DupDetector["DuplicateDetector"]
    SimCalc["SimilarityCalculator"]
    Clustering["ClusterBuilder"]
    MergeStrategy["MergeStrategyManager"]
    EntityMerger["EntityMerger"]
    UnifiedEntity["Unified Canonical Entity"]

    NLSpace --> SimCalc
    SimCalc --> DupDetector
    DupDetector --> Clustering
    Clustering --> MergeStrategy
    MergeStrategy --> EntityMerger
    EntityMerger --> UnifiedEntity
```

Sources: [semantica/deduplication/duplicate_detector.py:75-96](), [semantica/deduplication/similarity_calculator.py:71-93]()

Title: "Conflict Resolution Module Overview"

```mermaid
graph TD
    InputRecords["Multi-source Raw Entity Records"]
    ConflictDetect["ConflictDetector"]
    SrcTrack["SourceTracker"]
    ConflictResolve["ConflictResolver"]
    GuideGen["InvestigationGuideGenerator"]
    HumanReview["Human Analyst"]

    InputRecords --> ConflictDetect
    ConflictDetect --- SrcTrack
    ConflictDetect --> ConflictResolve
    ConflictResolve --> SrcTrack
    ConflictDetect --> GuideGen
    GuideGen --> HumanReview
```

Sources: [semantica/conflicts/conflict_detector.py:95-104](), [semantica/conflicts/conflict_resolver.py:128-138]()

---

This page is a leaf node in the documentation and does not have child pages.

# End of 3.6 Deduplication & Conflict Resolution

---

# Page: Intelligence Layer: Context, Reasoning & Ontology

# Intelligence Layer: Context, Reasoning & Ontology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs.json](docs/docs.json)
- [docs/reference/context.md](docs/reference/context.md)
- [docs/reference/grounded_context.md](docs/reference/grounded_context.md)
- [docs/reference/temporal_truth_maintenance.md](docs/reference/temporal_truth_maintenance.md)
- [docs/reference/truth_maintenance.md](docs/reference/truth_maintenance.md)
- [semantica/context/__init__.py](semantica/context/__init__.py)
- [semantica/context/_context_dependencies.py](semantica/context/_context_dependencies.py)
- [semantica/context/agent_context.py](semantica/context/agent_context.py)
- [semantica/context/context_artifact_index.py](semantica/context/context_artifact_index.py)
- [semantica/context/context_retriever.py](semantica/context/context_retriever.py)
- [semantica/context/decision_recorder.py](semantica/context/decision_recorder.py)
- [semantica/context/grounded_context.py](semantica/context/grounded_context.py)
- [tests/context/test_context_graph_decisions.py](tests/context/test_context_graph_decisions.py)
- [tests/context/test_decision_eval_hook.py](tests/context/test_decision_eval_hook.py)

</details>



The Intelligence Layer sits atop the Knowledge Graph (KG) and Vector Stores to provide enhanced cognitive capabilities for AI agents. It encompasses agent context and memory management, advanced reasoning, ontology governance, decision tracking, provenance, foundational seed data, and evaluation frameworks.

---

## Layer Architecture & Scope

This page offers a high-level overview of the Intelligence Layer subsystems within the Semantica codebase. Each subcomponent is elaborated in its respective child page. The architecture integrates graph and vector data with agent memory and reasoning to empower stateful, explainable, and compliant AI agents.

The following diagram maps key Intelligence Layer components from natural language concepts to their corresponding concrete classes and modules in the codebase.

**Intelligence Layer Flow**
```mermaid
graph TD
    subgraph "Knowledge Space (Data Layer)"
        KG["KnowledgeGraph semantica.kg"]
        VS["VectorStore semantica.vector_store"]
    end

    subgraph "Intelligence Layer (semantica.context / semantica.reasoning / semantica.ontology)"
        AC["AgentContext semantica.context.agent_context"]
        RE["Reasoning Engines semantica.reasoning.reasoner"]
        OE["OntologyEngine semantica.ontology.ontology_engine"]
        PM["ProvenanceManager semantica.change_management.provenance_manager"]
    end

    subgraph "Application Space"
        Agent["AI Agent / Assistant"]
        Decision["Decision Intelligence semantica.context.decision_recorder"]
    end

    KG --> AC
    VS --> AC
    AC --> Agent
    RE --> AC
    OE --> KG
    PM --> AC
    Agent --> Decision
    Decision --> PM
```
Sources: [semantica/context/agent_context.py:1-50](), [semantica/context/__init__.py:1-158](), [semantica/reasoning/reasoner.py:1-50]()

---

## 4.1 Agent Context & Memory (semantica.context)

The `AgentContext` class serves as the unified high-level API for agent memory and contextual reasoning [semantica/context/__init__.py:47-49](). It orchestrates `AgentMemory` for both short-term conversation history and long-term embedding-backed memory [semantica/context/agent_memory.py:180-187]().

Context retrieval uses hybrid GraphRAG combining vector similarity search with graph traversal to provide richer and more accurate context [semantica/context/context_retriever.py:4-7](). `EntityLinker` supports unique URI assignment and entity disambiguation across contexts [semantica/context/entity_linker.py:1-50](), while `ErasureCoordinator` enables compliant erasure of entities from all memory layers [semantica/context/__init__.py:148](). The system supports deterministic markdown round-trip persistence, allowing memory export, editing, and re-import without loss [tests/context/test_agent_memory_markdown.py:97-130]().

For detailed usage and design, see [Agent Context & Memory (semantica.context)](#4.1).

Sources: [semantica/context/__init__.py:47-56](), [semantica/context/agent_memory.py:180-187](), [semantica/context/context_retriever.py:4-7](), [tests/context/test_agent_memory_markdown.py:97-130](), [semantica/context/entity_linker.py:1-50]()

---

## 4.2 Decision Intelligence (semantica.context.decision*)

Decision Intelligence captures and manages the lifecycle of agent decisions as first-class graph objects within the context graph [semantica/context/__init__.py:57-65](). The `DecisionRecorder` records decisions along with causal chains, confidence scores, and metadata [semantica/context/__init__.py:59](). The `CausalChainAnalyzer` enables tracing upstream influences and downstream impacts of decisions, facilitating explainability [semantica/context/causal_analyzer.py:1-50](). Decision policies are maintained via the `PolicyEngine` for governance and compliance enforcement [semantica/context/__init__.py:62](). Advanced querying for precedents is supported by `DecisionQuery` [semantica/context/__init__.py:138](), and core decision data models define structured representations [semantica/context/__init__.py:136]().

For in-depth detail, see [Decision Intelligence (semantica.context.decision*)](#4.2).

Sources: [semantica/context/__init__.py:57-65](), [semantica/context/__init__.py:136-138](), [semantica/context/causal_analyzer.py:1-50]()

---

## 4.3 Reasoning Engines (semantica.reasoning)

Semantica includes multiple reasoning engines to infer new facts from the knowledge graph data. The `Reasoner` class coordinates forward and backward chaining processes [semantica/reasoning/reasoner.py:1-50](). Specialized implementations include:

- `ReteEngine` for efficient pattern matching and rule execution [semantica/reasoning/rete_engine.py:1-50]()
- `DatalogReasoner` for declarative logic programming queries [semantica/reasoning/datalog_reasoner.py:1-50]()
- `SPARQLReasoner` for inference based on graph queries [semantica/reasoning/sparql_reasoner.py:1-50]()

Additional specialized reasoners cover deductive and abductive reasoning [semantica/reasoning/__init__.py:1-50](). The `ExplanationGenerator` produces human-readable justifications of inferred conclusions [semantica/reasoning/explanation_generator.py:1-50](). Provenance tracking is provided to record the source of deductions [semantica/reasoning/reasoning_provenance.py:1-50]().

For comprehensive reasoning details, see [Reasoning Engines (semantica.reasoning)](#4.3).

Sources: [semantica/reasoning/reasoner.py:1-50](), [semantica/reasoning/__init__.py:1-50](), [semantica/reasoning/rete_engine.py:1-50](), [semantica/reasoning/datalog_reasoner.py:1-50](), [semantica/reasoning/sparql_reasoner.py:1-50](), [semantica/reasoning/explanation_generator.py:1-50](), [semantica/reasoning/reasoning_provenance.py:1-50]()

---

### 4.3.1 Grounded Context & Truth Maintenance

Grounded context assembly ensures that retrieved RAG artifacts remain strictly consistent with an underlying truth-maintenance session [docs/reference/grounded_context.md:7-12](). Key components include `grounded_context`, `truth_maintenance_filter`, `truth_snapshot_provider`, and `context_artifact_index` [docs/reference/grounded_context.md:19-25](). These modules support bitemporal historical reads and incremental artifact reconciliation without mutating stored underlying records [docs/reference/grounded_context.md:10-12]().

For complete implementation details, see [Reasoning Engines (semantica.reasoning)](#4.3).

Sources: [docs/reference/grounded_context.md:7-25](), [semantica/context/context_artifact_index.py:1-50]()

---

## 4.4 Ontology Management (semantica.ontology)

The `OntologyEngine` module governs the formal ontology that structures and constrains the knowledge graph [semantica/ontology/ontology_engine.py:1-50](). It integrates automatic ontology generators, including:

- `ClassInferrer` for inferring ontology classes
- `OWLGenerator` for exporting ontologies in OWL format [semantica/ontology/__init__.py:1-50]()

Validation uses SHACL constraints for graph data integrity [semantica/ontology/__init__.py:1-50](). `NamespaceManager` and `ReuseManager` maintain consistent URI management and facilitate reuse of ontology segments. The ontology evaluation leverages `CompetencyQuestions` and `QualityGate` checks to assert ontology quality and coverage [semantica/ontology/__init__.py:1-50]().

For ontology lifecycle and management details, see [Ontology Management (semantica.ontology)](#4.4).

Sources: [semantica/ontology/ontology_engine.py:1-50](), [semantica/ontology/__init__.py:1-50]()

---

## 4.5 Provenance & Change Management

Provenance provides traceability and integrity for all data modifications, enabling auditing, compliance, and reproducibility. The `ProvenanceManager` implements W3C PROV-O compliant activity logging, hash chaining for tamper resistance, and SQLite-backed storage [semantica/change_management/provenance_manager.py:1-50](). Version managers support bi-temporal snapshots and historical queries:

- `TemporalVersionManager` handles temporal graph state and rollback [semantica/context/agent_context.py:1-50]()
- `OntologyVersionManager` tracks ontology changes over time

`ChangeLogEntry` objects record discrete changes with metadata ensuring compliance adherence [semantica/change_management/__init__.py:1-50]().

For detailed provenance management, see [Provenance & Change Management](#4.5).

Sources: [semantica/context/agent_context.py:1-50](), [semantica/change_management/provenance_manager.py:1-50](), [semantica/change_management/__init__.py:1-50]()

---

## 4.6 Seed Data & Foundation Graph (semantica.seed)

The seed data layer bootstraps the knowledge graph with verified and trusted datasets. `SeedDataManager` controls the ingestion from various `SeedDataSource` implementations supporting CSV, JSON, databases, and API endpoints [semantica/seed/__init__.py:1-50]().

The Foundation Graph acts as an immutable provenance-backed anchor layer that aids entity disambiguation and duplicate resolution by providing authoritative references.

Further information is available at [Seed Data & Foundation Graph (semantica.seed)](#4.6).

Sources: [semantica/seed/__init__.py:1-50]()

---

## 4.7 Evaluation Framework (semantica.evals)

To assess system performance and reasoning quality, Semantica offers an evaluation framework under the `evals` module. It includes an evaluator registry, a unified `evaluate()` runner to execute test cases, and a defined case format. The framework scores Decision records, reasoning outputs, and other artifacts by custom metrics aligned to domain objectives [semantica/evals/__init__.py:1-35]().

For detailed usage and extending evaluations, see [Evaluation Framework (semantica.evals)](#4.7).

Sources: [semantica/evals/__init__.py:1-35]()

---

### System Entity Mapping — Bridging Natural Language and Code

This diagram maps natural language Intelligence Layer components to their concrete code entities spread across the `semantica` modules, which helps quickly locate relevant classes/functions when exploring the codebase.

**Intelligence Layer Class Mapping**
```mermaid
classDiagram
    direction LR

    class AgentContext {
        +store(content)
        +retrieve(query)
        +record_decision(category)
        +find_precedents(query)
    }

    class ContextGraph {
        +add_node()
        +add_edge()
        +record_decision()
        +find_precedents()
    }

    class AgentMemory {
        +store(content)
        +retrieve(query)
        +forget(memory_id)
    }

    class ContextRetriever {
        +hybrid_alpha
        +max_expansion_hops
        +retrieve(query)
    }

    class EntityLinker {
        +assign_uri(entity_id, text, type)
        +link(text, entities)
        +link_entities(source_id, target_id, type)
    }

    class ErasureCoordinator {
        +erase_entity(entity_id)
    }

    class DecisionRecorder {
        +record_decision(category, scenario, reasoning, outcome)
    }

    class DecisionQuery {
        +find_precedents(query)
    }

    class PolicyEngine {
        +add_policy()
        +check_compliance()
    }

    class CausalChainAnalyzer {
        +get_causal_chain(decision_id)
        +analyze_causal_impact(decision_id)
    }

    class Reasoner {
        +add_rule(rule)
        +forward_chain()
        +backward_chain()
    }

    class ReteEngine {
        +add_rule(rule)
        +run()
    }

    class DatalogReasoner {
        +add_rule(rule)
        +query()
    }

    class SPARQLReasoner {
        +add_rule(rule)
        +query()
    }

    class OntologyEngine {
        +load_ontology()
        +validate_shacl()
    }

    class ClassInferrer {
        +infer_classes()
    }

    class OWLGenerator {
        +generate_owl()
    }

    class ProvenanceManager {
        +record_activity()
        +verify_integrity()
    }

    class TemporalVersionManager {
        +state_at(timestamp)
        +create_snapshot()
    }

    class SeedDataManager {
        +load_seed_data()
    }

    class Evaluator {
        +evaluate()
        +register_evaluator()
    }

    AgentContext "1" *-- "1" AgentMemory : "manages"
    AgentContext "1" *-- "1" ContextGraph : "uses"
    AgentContext "1" *-- "1" ContextRetriever : "retrieves using"
    AgentContext "1" *-- "1" EntityLinker : "links entities via"
    AgentContext "1" *-- "1" ErasureCoordinator : "erases entities via"
    AgentContext "1" *-- "1" DecisionRecorder : "records decisions via"
    AgentContext "1" *-- "1" DecisionQuery : "queries decision data via"
    AgentContext "1" *-- "1" PolicyEngine : "enforces policies via"
    AgentContext "1" *-- "1" CausalChainAnalyzer : "analyzes decision causality via"
    AgentContext "1" *-- "1" TemporalVersionManager : "versions context"

    Reasoner <|-- ReteEngine : "extends"
    Reasoner <|-- DatalogReasoner : "extends"
    Reasoner <|-- SPARQLReasoner : "extends"

    OntologyEngine "1" *-- "1" ClassInferrer : "infer classes via"
    OntologyEngine "1" *-- "1" OWLGenerator : "generate OWL via"

    ProvenanceManager "1" *-- "1" TemporalVersionManager : "integrates"
    ProvenanceManager "1" *-- "1" OntologyVersionManager : "integrates"

    SeedDataManager "1" *-- "N" SeedDataSource : "loads from"

    Evaluator "1" *-- "N" Decision : "scores"
    Evaluator "1" *-- "N" InferenceResult : "scores"
```

Sources: [semantica/context/agent_context.py:1-50](), [semantica/context/agent_memory.py:180-187](), [semantica/context/context_graph.py:1-50](), [semantica/context/context_retriever.py:1-50](), [semantica/context/entity_linker.py:1-50](), [semantica/context/__init__.py:1-158](), [semantica/context/decision_recorder.py:1-50](), [semantica/context/decision_query.py:1-50](), [semantica/context/policy_engine.py:1-50](), [semantica/context/causal_analyzer.py:1-50](), [semantica/reasoning/reasoner.py:1-50](), [semantica/reasoning/rete_engine.py:1-50](), [semantica/reasoning/datalog_reasoner.py:1-50](), [semantica/reasoning/sparql_reasoner.py:1-50](), [semantica/ontology/ontology_engine.py:1-50](), [semantica/change_management/provenance_manager.py:1-50](), [semantica/seed/__init__.py:1-50](), [semantica/evals/__init__.py:1-35]()

---

# Page: Agent Context & Memory (semantica.context)

# Agent Context & Memory (semantica.context)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs.json](docs/docs.json)
- [docs/reference/context.md](docs/reference/context.md)
- [docs/reference/grounded_context.md](docs/reference/grounded_context.md)
- [docs/reference/temporal_truth_maintenance.md](docs/reference/temporal_truth_maintenance.md)
- [docs/reference/truth_maintenance.md](docs/reference/truth_maintenance.md)
- [semantica/context/__init__.py](semantica/context/__init__.py)
- [semantica/context/_context_dependencies.py](semantica/context/_context_dependencies.py)
- [semantica/context/agent_context.py](semantica/context/agent_context.py)
- [semantica/context/context_artifact_index.py](semantica/context/context_artifact_index.py)
- [semantica/context/context_graph.py](semantica/context/context_graph.py)
- [semantica/context/context_retriever.py](semantica/context/context_retriever.py)
- [semantica/context/decision_recorder.py](semantica/context/decision_recorder.py)
- [semantica/context/grounded_context.py](semantica/context/grounded_context.py)
- [semantica/kg/node_embeddings.py](semantica/kg/node_embeddings.py)
- [tests/context/test_causal_chain_active_view.py](tests/context/test_causal_chain_active_view.py)
- [tests/context/test_context_dependencies.py](tests/context/test_context_dependencies.py)
- [tests/context/test_context_graph_causal_chain_scaling.py](tests/context/test_context_graph_causal_chain_scaling.py)
- [tests/context/test_context_graph_decisions.py](tests/context/test_context_graph_decisions.py)
- [tests/context/test_context_retriever_local_seam.py](tests/context/test_context_retriever_local_seam.py)
- [tests/context/test_decision_eval_hook.py](tests/context/test_decision_eval_hook.py)
- [tests/context/test_trace_decision_active_view.py](tests/context/test_trace_decision_active_view.py)

</details>



## Purpose and Scope

The `semantica.context` module serves as the primary memory, retrieval, and decision-intelligence foundation for AI agents within Semantica [docs/reference/context.md:7-14](). Its scope covers:

- **`AgentContext`**: The high-level orchestration facade managing memory, retrieval, and decision pipelines [docs/reference/context.md:20]().
- **`ContextGraph`**: An in-memory graph store tracking entities, relationships, temporal bounds, and decisions, integrated with advanced analytics and decision management capabilities [semantica/context/context_graph.py:2-66]().
- **`AgentMemory`**: Tiered memory management combining short-term buffers and long-term vector stores using `MemoryItem` data structures [semantica/context/agent_memory.py:127-166]().
- **`ContextRetriever`**: Hybrid GraphRAG retrieval combining vector similarity (`hybrid_alpha`), graph expansion hops, and multi-source scoring for rich context retrieval [semantica/context/context_retriever.py:5-56]().
- **`EntityLinker`**: URI assignment and entity mention deduplication across external sources, preventing duplicate nodes for equivalent terms [docs/reference/context.md:23,48-50]().
- **`ErasureCoordinator`**: Cross-store GDPR-compliant erasure ensuring complete deletion from graphs, memory buffers, and vector stores with auditable receipts [semantica/context/erasure.py:1-142]().
- **Markdown Round-Trip Persistence**: Lossless file and directory persistence for memory and graph data via frontmatter-backed markdown serialization with revision conflict management [tests/context/test_agent_memory_markdown.py:97-163]().

Sources: [docs/reference/context.md:7-29](), [semantica/context/agent_context.py:90-122](), [semantica/context/agent_memory.py:127-166](), [semantica/context/erasure.py:1-142](), [tests/context/test_agent_memory_markdown.py:97-163]()

---

## Core Architecture & Orchestration (`AgentContext`)

The `AgentContext` class is the unified high-level API for managing agentic memory, retrieval, decision recording, and graph traversal. It abstracts over vector stores, knowledge graphs (`ContextGraph`), memory buffers (`AgentMemory`), entity linking, and decision pipelines [semantica/context/agent_context.py:90-122](). This class supports:

- Content storing with automatic type detection (memory vs document)
- Context retrieval using RAG (vector-only) or GraphRAG (vector + graph expansion)
- Decision recording with scenario, category, confidence, and linked entities
- Precedent search leveraging knowledge graph algorithms and vector similarity
- Causal chain analysis and decision influence tracing
- Policy enforcement via embedded policy engines
- Persistence and checkpointing of agent context state

### System Overview Diagram

This diagram bridges natural language inputs and agent operations to their underlying code entities within the `semantica.context` module:

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Conversation and Facts"]
        QueryIntent["Semantic Query and Retrieval Request"]
        DecisionRequest["Record Decision Request"]
    end

    subgraph "semantica.context (Code Entity Space)"
        AC["AgentContext [agent_context.py]"]
        AM["AgentMemory [agent_memory.py]"]
        CR["ContextRetriever [context_retriever.py]"]
        CG["ContextGraph [context_graph.py]"]
        EL["EntityLinker [entity_linker.py]"]
        DR["DecisionRecorder [decision_recorder.py]"]
        PE["PolicyEngine [policy_engine.py]"]
        CCA["CausalChainAnalyzer [causal_analyzer.py]"]
    end

    subgraph "Storage Layer"
        VS["VectorStore"]
        GS["GraphStore"]
    end

    UserPrompt -->|"store()"| AC
    QueryIntent -->|"retrieve()"| AC
    DecisionRequest -->|"record_decision()"| AC
    
    AC --> AM
    AC --> CR
    AC --> EL
    AC --> DR
    AC --> PE
    AC --> CCA

    AM -->|"add/delete"| VS
    CR -->|"hybrid_alpha search"| VS
    CR -->|"graph expansion hops"| CG
    DR -->|"add_decision()"| CG
    PE -->|"check_compliance()"| CG
    CCA -->|"trace_decision_chain()"| CG
    CG --> GS
```

Sources: [semantica/context/agent_context.py:90-152](), [semantica/context/context_retriever.py:113-145](), [semantica/context/__init__.py:127-130]()

---

## Knowledge & Context Organization (`ContextGraph` & `EntityLinker`)

### ContextGraph

`ContextGraph` is a thread-safe, in-memory graph store that manages entities, relationships, temporal validity windows, and decisions. It supports advanced graph analytics including:

- **Centrality Metrics**: Degree, betweenness, closeness, and eigenvector centralities for nodes [semantica/context/context_graph.py:24-26]().
- **Community Detection**: Identifies clusters and modularity-based communities [semantica/context/context_graph.py:25]().
- **Node Embeddings**: Generates Node2Vec embeddings for similarity and recommendation tasks [semantica/context/context_graph.py:26]().
- **Path Finding**: BFS-based shortest paths and advanced relationship path algorithms [semantica/context/context_graph.py:27]().
- **Decision Management**: Stores decisions as first-class graph nodes, supports precedent and causal influence tracing, policy enforcement, and decision analytics [semantica/context/context_graph.py:15-63]().
- **Export & Serialization**: Export graph data into dictionary formats and integrate with long-term persistence.

### EntityLinker

The `EntityLinker` assigns unique, stable URIs to entities recognized in text inputs to ensure that equivalent concepts (e.g., "Apple," "Apple Inc.," "AAPL") are represented by a canonical graph node [docs/reference/context.md:48-50](). It creates typed edges between these entity IDs, linking semantic mentions into the graph.

### Diagram: Natural Language Entity Extraction to Core Graph Symbols

```mermaid
graph LR
    subgraph "Natural Language Space"
        TextMentions["Raw Text Entity Mentions"]
    end

    subgraph "semantica.context (Code Entity Space)"
        EL["EntityLinker [entity_linker.py]"]
        KG_Nodes["ContextGraph Nodes [context_graph.py]"]
        KG_Edges["ContextGraph Edges [context_graph.py]"]
        Decisions["Decision Nodes [context_graph.py]"]
    end

    TextMentions -->|"assign_uri()"| EL
    EL -->|"add_node()"| KG_Nodes
    EL -->|"add_edge()"| KG_Edges
    Decisions -->|"add_decision()"| KG_Nodes
    Decisions -->|"add_causal_relationship()"| KG_Edges
```

Sources: [semantica/context/context_graph.py:4-43](), [semantica/context/entity_linker.py:1-120](), [docs/reference/context.md:36-38]()

---

## Memory Management (`AgentMemory` & Tiered Storage)

`AgentMemory` manages agent memory supporting both short-term and long-term storage with semantic indexing:

| Memory Tier   | Storage Backend    | Core Purpose                  | Retention & Eviction                       |
|--------------|--------------------|------------------------------|-------------------------------------------|
| **Short-Term** | `AgentMemory` (Deque buffer) | Immediate conversation buffer | LRU eviction by `max_memories` parameter [docs/reference/context.md:39-41]() |
| **Long-Term** | `VectorStore` (e.g., FAISS, Weaviate) | Persistent semantic history | Configurable `retention_days` for cleanup |
| **Structured** | `ContextGraph`           | Entity-relationship & decision graph | Graph persistence, temporal snapshots     |

### MemoryItem Structure

Each stored memory is represented by `MemoryItem`, encapsulating:

- **Content**: Text or document snippet
- **Timestamp**: For temporal retrieval and retention policies
- **Metadata**: Arbitrary key-value data for filtering and context
- **Entities**: Recognized entities linked to this memory chunk
- **Relationships**: Typed links connecting entities within the memory
- **Embedding**: Lazy-loaded vector embedding for similarity search (not persisted in JSON) [semantica/context/agent_memory.py:127-166]().

Sources: [semantica/context/agent_memory.py:127-188](), [docs/reference/context.md:39-41]()

---

## Hybrid Retrieval & GraphRAG (`ContextRetriever` and Hybrid Search)

`ContextRetriever` combines vector-based similarity search with knowledge graph expansion to provide relevance-ranked hybrid retrieval results [semantica/context/context_retriever.py:5-56]().

### Retrieval Data Flow Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["Natural Language Query"]
    end

    subgraph "semantica.context (Code Entity Space)"
        CR["ContextRetriever [context_retriever.py]"]
        VS_Search["VectorStore Search"]
        KG_Expand["Graph Expansion (BFS Multi-Hop)"]
        Mem_Search["AgentMemory Search"]
        Scorer["Hybrid Scoring & Re-ranking"]
    end

    subgraph "Storage Backends"
        VectorStore["VectorStore Backend"]
        ContextGraph["ContextGraph [context_graph.py]"]
        AgentMemoryStore["AgentMemory [agent_memory.py]"]
    end

    UserQuery -->|"retrieve()"| CR
    CR --> VS_Search
    CR --> KG_Expand
    CR --> Mem_Search

    VS_Search --> VectorStore
    KG_Expand --> ContextGraph
    Mem_Search --> AgentMemoryStore

    VS_Search --> Scorer
    KG_Expand --> Scorer
    Mem_Search --> Scorer

    Scorer --> Results["Sorted RetrievedContext List"]
```

### Scoring & Retrieval Mechanics

- **Hybrid Weighting (`hybrid_alpha`)**: Configures the balance between vector similarity and graph-based retrieval, from 0 (vector-only) to 1 (graph-only), defaulting to balanced [semantica/context/context_retriever.py:32]().
- **Multi-Source Boosting**: Scores are boosted when a context appears in both vector and graph sources (+20%) or when graph entities have more relationships (+20%) [semantica/context/context_retriever.py:33-34]().
- **Semantic Re-ranking**: Uses combination (70% original score + 30% query-content similarity) for final ranking, improving precision [semantica/context/context_retriever.py:35]().
- **Deduplication**: Smart merging and deduplication by content hash and entity sets ensure concise, relevant results.

Sources: [semantica/context/context_retriever.py:31-40](), [docs/reference/context.md:51-53]()

---

## Decision Intelligence & Causal Chains (`DecisionRecorder`, `CausalChainAnalyzer`, `PolicyEngine`)

The module models decisions as first-class entities linked into the `ContextGraph` via specialized recording and analysis components:

- **`DecisionRecorder`**: Records decision objects along with confidence scores, reasoning, outcomes, and metadata [semantica/context/agent_context.py:84](). It also integrates with `semantica.evals` to run evaluators and enrich decision metadata with scores and details [semantica/context/decision_recorder.py:89-152]().
- **`CausalChainAnalyzer`**: Traces upstream causes and downstream effects between decisions using explicit graph relationships (`CAUSED`, `INFLUENCED`, `PRECEDENT_FOR`) or entity/temporal heuristics [semantica/context/causal_analyzer.py:101-141](). It supports traversal in "upstream", "downstream", or "both" directions [semantica/context/causal_analyzer.py:121-134]().
- **`PolicyEngine`**: Manages versioned compliance policies and evaluates recorded decisions against applicable rules [docs/reference/context.md:26]().
- **`DecisionQuery`**: Provides advanced querying capabilities for decisions, including precedent search with hybrid semantic and structural similarity, filtering, and multi-hop reasoning [semantica/context/decision_query.py:4-70](). It integrates KG algorithms like centrality, community detection, and node embeddings for enhanced search [semantica/context/decision_query.py:21-33]().

Sources: [docs/reference/context.md:25-27](), [semantica/context/causal_analyzer.py:101-141](), [tests/context/test_decision_causal_edge_regression.py:1-37](), [semantica/context/decision_recorder.py:89-152](), [semantica/context/decision_query.py:4-70]()

---

## Compliance & Data Erasure (`ErasureCoordinator` and GDPR)

Compliance-driven erasure is handled by `ErasureCoordinator`, which orchestrates deletion of a given entity’s data across all relevant stores: `ContextGraph`, `AgentMemory`, and bound `VectorStore` [semantica/context/erasure.py:1-142](), [docs/reference/context.md:28]():

- **Graph Purge**: Removes and tombstones nodes and their edges from the context graph.
- **Memory Deletion**: Finds and deletes all memory items referencing the entity, supporting batch sweeps.
- **Vector Store Deletion**: Deletes embedded vectors associated with the entity when the backend supports deletion APIs.
- **Receipts**: Returns an `ErasureReceipt` recording status per store (`erased`, `not_found`, `unsupported`, `failed`), creating an auditable log of compliance [semantica/context/erasure.py:66-75]().
- **Batch Erasure**: Supports batch operations with unified timestamps for GDPR compliance.

### Erasure Flow Diagram

```mermaid
graph TD
    subgraph "Control Plane"
        EntityID["Target Entity ID"]
        EC["ErasureCoordinator [erasure.py]"]
    end

    subgraph "semantica.context Stores"
        CG["ContextGraph [context_graph.py]"]
        AM["AgentMemory [agent_memory.py]"]
        VS["VectorStore"]
    end

    subgraph "Audit Output"
        Receipt["ErasureReceipt [erasure.py]"]
    end

    EntityID --> EC
    EC --> CG
    EC --> AM
    EC --> VS
    CG --> Receipt
    AM --> Receipt
    VS --> Receipt
```

Sources: [semantica/context/erasure.py:1-142](), [docs/reference/context.md:28]()

---

## Persistence & Markdown Round-Trip (Serialization and Storage)

The module supports durable persistence of `AgentMemory` and `ContextGraph` data leveraging markdown files with YAML frontmatter [tests/context/test_agent_memory_markdown.py:97-163]():

- **Markdown Format**: Memory items serialize content, metadata, and relationships as structured frontmatter, with body content stored below [tests/context/test_agent_memory_markdown.py:62-64]().
- **Lossless Round-Trip**: Export and import maintain identical data, including nested metadata, timestamps, and entity relationships [tests/context/test_agent_memory_markdown.py:97-130]().
- **File System Storage**: Supports single-file and directory-based exports where each memory item is a separate markdown file for easy diffing and editing [tests/context/test_agent_memory_markdown.py:132-163]().
- **Revision Conflict**: Concurrency and identity conflicts are detected using markdown document revision hashes, ensuring safe multi-agent or multi-process editing [semantica/context/markdown.py:25]().

Sources: [tests/context/test_agent_memory_markdown.py:97-163](), [semantica/context/markdown.py:25]()

---

# Page: Decision Intelligence (semantica.context.decision*)

# Decision Intelligence (semantica.context.decision*)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/mcp-server.md](docs/guides/mcp-server.md)
- [semantica/context/agent_context.py](semantica/context/agent_context.py)
- [semantica/context/causal_analyzer.py](semantica/context/causal_analyzer.py)
- [semantica/context/decision_methods.py](semantica/context/decision_methods.py)
- [semantica/context/decision_recorder.py](semantica/context/decision_recorder.py)
- [semantica_mcp/mcp/README.md](semantica_mcp/mcp/README.md)
- [tests/context/test_causal_analyzer.py](tests/context/test_causal_analyzer.py)
- [tests/context/test_causal_analyzer_cypher_vocabulary.py](tests/context/test_causal_analyzer_cypher_vocabulary.py)
- [tests/context/test_causal_analyzer_temporal_trace.py](tests/context/test_causal_analyzer_temporal_trace.py)
- [tests/context/test_context_graph_decisions.py](tests/context/test_context_graph_decisions.py)
- [tests/context/test_decision_eval_hook.py](tests/context/test_decision_eval_hook.py)
- [tests/test_mcp_decisions_causal_chain.py](tests/test_mcp_decisions_causal_chain.py)

</details>



The Decision Intelligence subsystem in Semantica provides a robust framework for managing the complete lifecycle of decisions made by AI agents or human actors. It merges structured graph knowledge with vector-based semantic search to enable auditable decision recording, hybrid precedent search, policy-driven compliance validation, causal chain analysis, and evaluation hooks.

This page covers the core implementation details, dataflow, and interactions among the components in the `semantica.context.decision*` namespace:
- `DecisionRecorder` `[semantica/context/decision_recorder.py:88-163]()`
- `DecisionQuery` `[semantica/context/decision_query.py:102-157]()`
- `DecisionMethods` (convenience APIs) `[semantica/context/decision_methods.py:22-230]()`
- `decision_models` `[semantica/context/decision_models.py:86-147]()`
- `PolicyEngine` `[semantica/context/policy_engine.py:80-164]()`
- `CausalChainAnalyzer` `[semantica/context/causal_analyzer.py:73-152]()`
- `find_precedents` `[semantica/context/decision_methods.py:87-122]()`

Sources: `[semantica/context/decision_recorder.py:1-163]()`, `[semantica/context/decision_query.py:1-157]`, `[semantica/context/decision_methods.py:1-230]()`

---

## Core Architecture and Data Flow

Decision Intelligence builds on top of `AgentContext` `[semantica/context/agent_context.py:91-124]()` and integrates tightly with both a Knowledge Graph backend (`ContextGraph` or other `GraphStore`) and a vector store for embedding-based operations. This dual-structure enables:
- Structured graph representation of decisions, policies, exceptions, approval chains, and their relationships.
- Hybrid semantic-structural search combining vector similarity with graph analytics.
- Causal tracing through decision influence edges to reconstruct explanation chains.
- Policy rule management, versioning, compliance checks, approval workflows, and evaluation integration.

| Component | Role and Key Capabilities | Primary Classes/Modules |
|---|---|---|
| **DecisionRecorder** | Records decisions as graph nodes with metadata, embeddings, provenance, policy enforcement, approvals, and evaluation hooks | `DecisionRecorder` `[semantica/context/decision_recorder.py:88-163]`, `evaluate_and_enrich_decision` `[semantica/context/decision_recorder.py:89-131]()` |
| **DecisionQuery** | Supports querying decisions with hybrid semantic+graph search, precedent finding, similarity scoring | `DecisionQuery` `[semantica/context/decision_query.py:102-157]()` |
| **CausalChainAnalyzer** | Traces causal chains upstream/downstream/both, supports shared Cypher vocabularies, time-eligible edge indexing, and decision influence scoring | `CausalChainAnalyzer` `[semantica/context/causal_analyzer.py:73-152]`, `_causal_rel_pattern` `[semantica/context/causal_analyzer.py:73-98]()` |
| **PolicyEngine** | Manages policies, applies version control, checks decision compliance, analyzes impact and violations | `PolicyEngine` `[semantica/context/policy_engine.py:80-164]()` |
| **DecisionMethods** | Convenience functional APIs wrapping core class usage for common tasks | `decision_methods.py` `[semantica/context/decision_methods.py:22-230]()` |
| **Decision Models** | Data classes modeling decisions, contexts, policies, exceptions, precedents, and approval chains | `decision_models.py` `[semantica/context/decision_models.py:86-147]()` |

### Decision Lifecycle Mapping: Natural Language to Code Entities

Title: Decision Lifecycle Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        U["User Intent: Record Decision or Find Precedents"]
        P["Natural Policy Specification Text"]
        Q["Inquiry: Trace Causes or Check Compliance"]
    end

    subgraph "CodeEntitySpace"
        AC["AgentContext.record_decision"]
        DR["DecisionRecorder.record_decision"]
        EED["evaluate_and_enrich_decision"]
        DQ["DecisionQuery.find_precedents_hybrid"]
        CCA["CausalChainAnalyzer.get_causal_chain"]
        PE["PolicyEngine.check_compliance"]
        DM["semantica.context.decision_models.Decision"]
        POL["semantica.context.decision_models.Policy"]
        PX["semantica.context.decision_models.PolicyException"]
    end

    U --> AC --> DR --> EED --> DM
    P --> POL --> PE
    Q --> DQ
    Q --> CCA
    PE -- "On violation" --> PX
```

Sources: `[semantica/context/decision_recorder.py:88-163]`, `[semantica/context/decision_query.py:102-157]`, `[semantica/context/causal_analyzer.py:73-152]`, `[semantica/context/policy_engine.py:80-164]`, `[semantica/context/decision_models.py:86-147]`, `[semantica/context/decision_methods.py:23-230]()`

---

## Decision Recording and Models

### `Decision` Data Model

Decisions are represented by the `Decision` dataclass `[semantica/context/decision_models.py:86-147]()` which captures essential decision attributes including category, scenario, reasoning text, outcome, confidence, timestamp, and decision maker identity. It also holds optional semantic (`reasoning_embedding`) and structural embeddings (`node2vec_embedding`), validity intervals, and arbitrary metadata.

Key fields of `Decision`:
- `decision_id`: Unique identifier (UUID auto-generated) `[semantica/context/decision_models.py:90-107]()`
- `category`: Decision category (e.g. `"loan_approval"`) `[semantica/context/decision_models.py:91]()`
- `scenario`: Context or scenario description `[semantica/context/decision_models.py:92]()`
- `reasoning`: Textual reasoning behind the decision `[semantica/context/decision_models.py:93]()`
- `outcome`: Decision outcome `[semantica/context/decision_models.py:94]()`
- `confidence`: Confidence score (float in `[0, 1]`) `[semantica/context/decision_models.py:95]()`
- `timestamp`: Decision creation time `[semantica/context/decision_models.py:96]()`
- `decision_maker`: Actor or system that made the decision `[semantica/context/decision_models.py:97]()`

Sources: `[semantica/context/decision_models.py:86-147]()`

### `DecisionRecorder` Class & Evaluation Integration

`DecisionRecorder` `[semantica/context/decision_recorder.py:89-163]()` handles persistent storage of decisions with all related context and bookkeeping:
- **Embeddings**: Generates reasoning embeddings using `EmbeddingGenerator` and optionally node2vec embeddings if enabled `[semantica/context/decision_recorder.py:128-133]()`.
- **Graph Persistence**: Stores decisions as nodes in the graph and connects them to entity nodes with `:ABOUT` relationships `[tests/context/test_decision_query_fallback.py:160-183]()`.
- **Provenance Tracking**: Integrates with `ProvenanceManager` to create W3C PROV-O compliant audit trails `[semantica/context/decision_recorder.py:110-111]()`.
- **Policy Application**: Applies relevant policies through `PolicyEngine`, recording compliance status or triggering exceptions `[semantica/context/decision_recorder.py:88-95]()`.
- **Evaluation Hooks**: Executes `evaluate_and_enrich_decision()` to run opt-in `semantica.evals` quality checks, populating `eval_score`, `eval_passed`, and `eval_details` inside decision metadata without blocking writes if an evaluator fails `[semantica/context/decision_recorder.py:89-151]()`.

Sources: `[semantica/context/decision_recorder.py:88-163]`, `[tests/context/test_decision_eval_hook.py:38-184]()`

---

## Hybrid Precedent Search with `DecisionQuery`

`DecisionQuery` `[semantica/context/decision_query.py:102-157]()` enables advanced querying over recorded decisions with hybrid search capabilities combining semantic vector search and graph structural metrics.

### Features
- **Precedent Search**: Find decisions similar to a given scenario via joint semantic and structural similarity `[semantica/context/decision_query.py:7-38]()`.
- **Similarity Measures**: Combines embedding cosine similarity with graph-based similarity such as Node2Vec and common neighbor counts `[semantica/context/decision_query.py:21-27]()`.
- **Filtering**: Supports filtering by decision category, timestamp ranges, and entities involved `[semantica/context/decision_query.py:47-54]()`.
- **Multi-hop Reasoning**: Ability to traverse decision graphs to reason about complex chains and relationships `[semantica/context/decision_query.py:11-12]()`.

### Search Process Overview

Title: Hybrid Precedent Search Pipeline

```mermaid
flowchart TD
    Input["Input: Scenario text, category, filters"]
    VG["Generate reasoning embedding via EmbeddingGenerator"]
    VS["VectorStore semantic search for similar decision vectors"]
    SG["GraphStore structural analysis: Node2Vec, common neighbors, link prediction"]
    HC["Combine semantic & structural similarities"]
    Filter["Apply temporal, category, entity filters"]
    Output["Return ranked list of precedent Decision objects"]

    Input --> VG --> VS
    VS --> HC
    SG --> HC
    HC --> Filter --> Output
```

Sources: `[semantica/context/decision_query.py:1-157]()`

---

## Causal Chain Analysis (`CausalChainAnalyzer`)

`CausalChainAnalyzer` `[semantica/context/causal_analyzer.py:73-152]()` provides functions to trace and analyze causality downstream, upstream, or in both directions.

### Main Methods & Enhancements
- `get_causal_chain()`: Traces causal edges (e.g., canonical `CAUSES` and present-tense lowercase variants like `causes`, `influences`, `leads_to`, `supports`) upstream, downstream, or `both` directions starting from a decision ID `[semantica/context/causal_analyzer.py:92-164]`, `[tests/context/test_causal_analyzer_cypher_vocabulary.py:29-43]()`.
- `_causal_rel_pattern()`: Helper ensuring external graph store Cypher queries utilize the same shared causal vocabulary as in-memory `ContextGraph` traversals `[semantica/context/causal_analyzer.py:73-98]()`.
- `trace_at_time()`: Efficiently indexes time-eligible edges once per traversal query to avoid $O(V \cdot E)$ bottlenecks during temporal causal audits `[tests/context/test_causal_analyzer_temporal_trace.py:1-12]()`.
- `find_influenced_decisions()` and `find_influencing_decisions()`: Identify decisions impacted by or impacting a given node `[semantica/context/causal_analyzer.py:39-40]()`.

### Causal Chain Query Execution

Title: Causal Chain Traversal Flow

```mermaid
flowchart LR
    Start["Start: decision_id"]
    Direction{"Direction? upstream, downstream, or both"}
    Query["Run graph traversal query with shared vocabulary relation pattern"]
    Results["Receive Decision nodes with causal distance"]
    Process["Map node data to Decision objects"]
    Return["Return list of Decisions with causal metadata"]

    Start --> Direction
    Direction --> Query
    Query --> Results
    Results --> Process
    Process --> Return
```

Sources: `[semantica/context/causal_analyzer.py:73-176]`, `[tests/context/test_causal_analyzer_cypher_vocabulary.py:1-43]`, `[tests/context/test_causal_analyzer_temporal_trace.py:1-12]()`

---

## Policy Engine and Compliance Management

`PolicyEngine` `[semantica/context/policy_engine.py:80-164]()` adds governance on top of decisions by allowing policy definition, versioning, and compliance checking.

### Functional Highlights
- **Policy Storage and Versioning**: Policies are stored in the graph with unique IDs and version strings, tracked with timestamps and metadata `[semantica/context/policy_engine.py:99-164]()`.
- **Rule Support**: Supports rules around confidence thresholds, allowed/disallowed outcomes, required categories, and metadata field constraints `[docs/guides/policy-engine.md:66-78]()`.
- **Compliance Checks**: `check_compliance()` evaluates a decision against a policy's rules and returns compliance status `[semantica/context/policy_engine.py:38]()`.
- **Exception Handling**: Tracks policy exceptions as `PolicyException` nodes allowing waiver approvals or overrides `[tests/context/test_decision_query_fallback.py:184-197]()`.

### Policy Application Flow: Natural Language to Code Entities

Title: Policy Application and Compliance Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL["Natural Language Policy Text & Rules"]
    end

    subgraph "CodeEntitySpace"
        P["semantica.context.decision_models.Policy"]
        PE["PolicyEngine.add_policy"]
        PC["PolicyEngine.check_compliance"]
        PX["semantica.context.decision_models.PolicyException"]
    end

    subgraph "DatabaseSpace"
        PN["Policy Node in GraphStore"]
        DN["Decision Node in GraphStore"]
        EN["Exception Node in GraphStore"]
    end

    NL --> P --> PE --> PN
    DN --> PC
    PN --> PC
    PC -- "Violation Detected" --> PX --> EN
```

Sources: `[semantica/context/policy_engine.py:80-164]`, `[docs/guides/policy-engine.md:1-118]()`

---

## Convenience Functions: `decision_methods`

The `decision_methods.py` module provides easy-to-use functional wrappers combining core classes for common tasks `[semantica/context/decision_methods.py:1-230]()`:
- `record_decision()` `[semantica/context/decision_methods.py:23-80]()`
- `find_precedents()` `[semantica/context/decision_methods.py:87-122]()`
- `get_causal_chain()` `[semantica/context/decision_methods.py:125-151]()`
- `get_applicable_policies()` `[semantica/context/decision_methods.py:154-178]()`
- `multi_hop_query()` `[semantica/context/decision_methods.py:181-215]()`
- `capture_decision_trace()` `[semantica/context/decision_methods.py:218-230]()`

`capture_decision_trace()` supports an `immutable_audit_log=True` flag that chains `DecisionTraceEvent` nodes hashed to form tamper-evident audit records `[tests/context/test_decision_methods_trace.py:27-111]()`.

Sources: `[semantica/context/decision_methods.py:23-230]`, `[tests/context/test_decision_methods_trace.py:27-180]()`

---

## References

- `DecisionRecorder`: decision recording, embedding generation, provenance, and eval hook integration `[semantica/context/decision_recorder.py:88-163]`
- `DecisionQuery`: hybrid search and decision querying `[semantica/context/decision_query.py:102-157]()`
- `CausalChainAnalyzer`: causal chain tracing, influence analysis, and Cypher vocabulary synchronization `[semantica/context/causal_analyzer.py:73-152]`
- `PolicyEngine`: policy management, compliance, and versioning `[semantica/context/policy_engine.py:80-164]()`
- `decision_methods.py`: decision convenience functions `[semantica/context/decision_methods.py:23-230]()`
- `Decision` and related data models `[semantica/context/decision_models.py:86-147]()`

Sources: `[semantica/context/decision_recorder.py:88-163]`, `[semantica/context/decision_query.py:102-157]`, `[semantica/context/causal_analyzer.py:73-152]`, `[semantica/context/policy_engine.py:80-164]`, `[semantica/context/decision_methods.py:23-230]`, `[semantica/context/decision_models.py:86-147]()`

---

# Page: Reasoning Engines (semantica.reasoning)

# Reasoning Engines (semantica.reasoning)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [semantica/context/truth_maintenance_filter.py](semantica/context/truth_maintenance_filter.py)
- [semantica/reasoning/temporal_truth_maintenance.py](semantica/reasoning/temporal_truth_maintenance.py)

</details>



The `semantica.reasoning` module provides a comprehensive suite of inference engines and supporting utilities designed to derive new knowledge from existing facts within the Semantica Knowledge Graph framework [semantica/reasoning/__init__.py:1-8](). It integrates multiple logical paradigms including forward and backward rule-based chaining, incremental Rete pattern matching, native Datalog evaluation, SPARQL reasoning, temporal interval algebra, source-aware truth maintenance, and LLM-powered graph reasoning [semantica/reasoning/__init__.py:10-56](), [docs/guides/reasoning.md:6-7]().

---

## Natural Language Space to Code Entity Mapping: Reasoning Architecture

This diagram maps natural language reasoning tasks to their specific code classes and methods in `semantica.reasoning` for developer navigation.

**Reasoning System Architecture**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        NL_Q["\"Is Alice a Manager?\""]
        NL_Rule["\"If someone manages a team, they are a Manager\""]
        NL_Time["\"Did event A happen during event B?\""]
        NL_Graph_Q["\"Who is the CEO of Apple?\""]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space (semantica.reasoning)"]
        R["Reasoner"]
        DR["DatalogReasoner"]
        TRE["TemporalReasoningEngine"]
        GR["GraphReasoner"]
        EG["ExplanationGenerator"]
        
        R_AC["backward_chain"]
        R_FC["forward_chain"]
        DR_DA["derive_all"]
        TRE_AA["active_at"]
        GR_R["reason"]
        EG_GE["generate_explanation"]
    end

    NL_Q --> R_AC
    NL_Rule --> R_FC
    NL_Rule --> DR_DA
    NL_Time --> TRE_AA
    NL_Graph_Q --> GR_R
    R_FC --> EG_GE
    DR_DA --> EG_GE
    GR_R --> EG_GE
```
Sources: [semantica/reasoning/__init__.py:10-48](), [docs/guides/reasoning.md:77-88]()

---

## Core Reasoning Engine (`Reasoner`)

The `Reasoner` is a high-level, extensible engine combining forward chaining (to saturation) and backward chaining (goal-directed proof) [semantica/reasoning/reasoner.py:1-6](), [docs/guides/reasoning.md:80-81](). It manages rule types via `RuleType` (`IMPLICATION`, `EQUIVALENCE`, `CONSTRAINT`, `TRANSFORMATION`), confidence ratings, and rule priorities [semantica/reasoning/reasoner.py:23-29]().

### Key Data Structures

| Class | Description |
|-------|-------------|
| `Rule` | Dataclass representing an IF/THEN rule with fields: `rule_id`, `name`, `conditions`, `conclusion`, `rule_type` (`RuleType` enum), `confidence`, and `priority` [semantica/reasoning/__init__.py:29-30](). |
| `Fact` | Working memory fact representation with `fact_id`, `predicate`, and `arguments` [semantica/reasoning/rete_engine.py:42](). |
| `InferenceResult` | Represents a derived conclusion including the `rule_used`, matched `premises`, and confidence measure [semantica/reasoning/__init__.py:25](). |

### Core Methods & Behavior

- **Adding Rules** — via `add_rule()`: accepts IF-THEN rule strings or pre-constructed `Rule` objects. Rules are deduplicated based on text matching and sorted by priority to ensure proper evaluation order [tests/reasoning/test_reasoner.py:85-125]().
- **Adding Facts** — via `add_fact()`: facts can be strings or dictionaries representing entities or relationships, which are normalized into canonical fact strings [tests/reasoning/test_reasoner.py:29-46]().
- **Forward Chaining** — `forward_chain()` iteratively applies all rules until no new facts are derived. It ensures termination by tracking unique activations via `_make_activation_key()` based on rule ID, canonical variable bindings, and matched fact tokens [semantica/reasoning/reasoner.py:109-128](), [tests/reasoning/test_reasoner.py:47-56]().
- **Backward Chaining** — `backward_chain(goal, max_depth)` attempts to prove a specific goal fact string recursively by selecting rules whose conclusion matches the goal and recursively proving each premise with depth control [tests/reasoning/test_reasoner.py:57-68]().

Sources: [semantica/reasoning/reasoner.py:1-184](), [tests/reasoning/test_reasoner.py:1-161](), [docs/guides/reasoning.md:80-81]()

---

## Truth Maintenance & Grounded Context

Truth maintenance and grounded context machinery keep derived facts synchronized with changing external evidence while maintaining soundness across sessions [docs/reference/truth_maintenance.md:7-13](), [semantica/reasoning/truth_maintenance.py:1-155](), [semantica/context/truth_maintenance_filter.py:1-11]() . 

For comprehensive details on grounded context assembly, truth-maintenance filters, snapshot providers, artifact indexes, and temporal/differential tests, see [Grounded Context & Truth Maintenance](#4.3.1).

Sources: [semantica/context/truth_maintenance_filter.py:1-165](), [semantica/reasoning/temporal_truth_maintenance.py:1-168](), [docs/reference/truth_maintenance.md:1-144]()

---

## Rete Pattern Matching Engine (`ReteEngine`)

`ReteEngine` implements the Rete algorithm for efficient rule-based reasoning using a network of alpha nodes for single conditions, beta nodes for joins, and terminal nodes for rule activations [semantica/reasoning/rete_engine.py:1-38]().

### Key Components

| Class | Role |
|-------|------|
| `ReteEngine` | Manages the lifecycle of rules and facts, constructs the Rete network, and executes pattern matching [semantica/reasoning/rete_engine.py:16](). |
| `AlphaNode` | Matches single condition patterns against facts using precompiled regular expressions via `_build_condition_regex()` [semantica/reasoning/rete_engine.py:18,47-85](), [tests/reasoning/test_rete_engine.py:88-134](). |
| `BetaNode` | Performs join operations between token sets, ensuring consistent variable bindings across conditions [semantica/reasoning/rete_engine.py:19,136-169](). |
| `TerminalNode` | Emits activations when all rule conditions are successfully matched [semantica/reasoning/rete_engine.py:20](). |

Sources: [semantica/reasoning/rete_engine.py:1-189](), [tests/reasoning/test_rete_engine.py:1-169]()

---

## Datalog and SPARQL Reasoners

### Datalog Reasoner (`DatalogReasoner`)

Implements recursive Horn clause evaluation using a semi-naive fixpoint algorithm guaranteeing termination. Core classes include `DatalogReasoner`, `DatalogFact`, and `DatalogRule` [semantica/reasoning/__init__.py:10-17](). It supports loading facts and rules directly from a knowledge graph and computing derived closures [docs/guides/reasoning.md:55]().

### SPARQL Reasoner (`SPARQLReasoner`)

Provides SPARQL 1.1 compliant query expansion with inferencing capabilities over RDF/OWL datasets using `SPARQLReasoner` and `SPARQLQueryResult` [semantica/reasoning/__init__.py:39-40](), [semantica/reasoning/sparql_reasoner.py:1-199](). It executes queries against triplet stores with injection defenses and result caching [docs/guides/reasoning.md:58]().

Sources: [semantica/reasoning/__init__.py:10-40](), [docs/guides/reasoning.md:55-58](), [semantica/reasoning/sparql_reasoner.py:1-199]()

---

## Specialized Reasoning Engines & Explanation Generation

Semantica includes specialized engines for advanced reasoning use-cases:

- **TemporalReasoningEngine**: Implements all 13 Allen interval algebra relations (`TemporalInterval`, `IntervalRelation`) for temporal reasoning over time windows [semantica/reasoning/__init__.py:40-44](), [docs/guides/reasoning.md:85]().
- **DeductiveReasoner**: Handles deductive inference pipelines [semantica/reasoning/deductive_reasoner.py:1-30]().
- **AbductiveReasoner**: Generates hypothetical causes for observed facts [semantica/reasoning/abductive_reasoner.py:1-30]().
- **GraphReasoner**: Leverages LLMs for natural language query answering over knowledge graphs [docs/guides/reasoning.md:86]().

### Natural Language Space to Code Entity Mapping: Specialized Engines

**Specialized Reasoning Systems Architecture**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        NLS_Hypo["\"What accounts for observation X?\""]
        NLS_Temp["\"Does interval A overlap with interval B?\""]
        NLS_Exp["\"Why did the engine conclude Fact Y?\""]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space (semantica.reasoning)"]
        AR["AbductiveReasoner"]
        DR_Class["DeductiveReasoner"]
        TRE["TemporalReasoningEngine"]
        EG["ExplanationGenerator"]
        
        AR_Infer["infer_hypotheses"]
        DR_Deduce["deduce"]
        TRE_Rel["relation"]
        EG_Gen["generate_explanation"]
    end

    NLS_Hypo --> AR_Infer
    NLS_Temp --> TRE_Rel
    NLS_Exp --> EG_Gen
    AR_Infer --> EG_Gen
    DR_Deduce --> EG_Gen
```
Sources: [semantica/reasoning/__init__.py:10-48](), [docs/guides/reasoning.md:85-87]()

### Explanation Generator (`ExplanationGenerator`)

`ExplanationGenerator` translates inference traces into step-by-step natural language explanations backed by structured justification trees [semantica/reasoning/__init__.py:11-17](), [semantica/reasoning/explanation_generator.py:1-60](). Its main outputs include `Explanation`, `Justification`, `ReasoningPath`, and `ReasoningStep` [semantica/reasoning/__init__.py:11-17]().

Sources: [semantica/reasoning/explanation_generator.py:1-60](), [docs/guides/reasoning.md:87]()

---

## Summary Diagram: Reasoning Engines and Workflow

**Reasoning Engines and Workflow Architecture**
```mermaid
graph LR
  subgraph Reasoning_Engines ["Reasoning Engines (semantica.reasoning)"]
    Reasoner("Reasoner")
    Rete("ReteEngine")
    Datalog("DatalogReasoner")
    SPARQL("SPARQLReasoner")
    Temporal("TemporalReasoningEngine")
    TruthMaint("TruthMaintenanceSession")
    ExplanationGen("ExplanationGenerator")
  end

  subgraph Workflow ["Reasoning Workflow"]
    InputFacts["InputFacts"]
    InputRules["InputRules"]
    ForwardChain["forward_chain"]
    DerivedConclusions["DerivedConclusions"]
    Explanation["Explanation"]
  end

  InputFacts --> Reasoner
  InputRules --> Reasoner
  Reasoner --> ForwardChain
  ForwardChain --> DerivedConclusions
  DerivedConclusions --> ExplanationGen
  TruthMaint --> DerivedConclusions

  ExplanationGen --> User["User"]

  Datalog -.-> DerivedConclusions
  Rete -.-> DerivedConclusions
  SPARQL -.-> DerivedConclusions
  Temporal -.-> DerivedConclusions
```
Sources: [semantica/reasoning/__init__.py:1-38](), [semantica/reasoning/reasoner.py:1-188](), [semantica/reasoning/truth_maintenance.py:1-150]()

---

# Page: Grounded Context & Truth Maintenance

# Grounded Context & Truth Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [semantica/context/grounded_context_types.py](semantica/context/grounded_context_types.py)
- [semantica/context/truth_maintenance_filter.py](semantica/context/truth_maintenance_filter.py)
- [semantica/context/truth_snapshot_provider.py](semantica/context/truth_snapshot_provider.py)
- [tests/context/grounded_helpers.py](tests/context/grounded_helpers.py)
- [tests/context/test_context_artifact_index.py](tests/context/test_context_artifact_index.py)
- [tests/context/test_context_artifact_index_differential.py](tests/context/test_context_artifact_index_differential.py)
- [tests/context/test_grounded_context_assembler.py](tests/context/test_grounded_context_assembler.py)
- [tests/context/test_grounded_context_temporal.py](tests/context/test_grounded_context_temporal.py)
- [tests/context/test_truth_snapshot_provider.py](tests/context/test_truth_snapshot_provider.py)

</details>



## Purpose and Scope

This page documents the grounded context assembly and truth-maintenance machinery in `semantica.context`. This subsystem guarantees that text chunks, summaries, and citations retrieved during vector search or graph expansion are strictly verified against authoritative truth maintenance sessions or bi-temporal adapters before being compiled into agent context. 

The primary components covered are immutable value types (`grounded_context_types.py`), snapshot providers (`truth_snapshot_provider.py`), context filters (`truth_maintenance_filter.py`), artifact registries (`context_artifact_index.py`), and the orchestrating assembler (`grounded_context.py`), along with their temporal and differential test suites.

---

## Architecture & Component Topology

The truth maintenance and grounded context stack sits between raw vector stores / retrieval engines and the downstream LLM reasoning stack. It ensures semantic consistency by binding every retrieved artifact to explicit foundational facts and support identifiers.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language & Retrieval Space"]
        Q["User Query"] --> VS["Vector Store / Semantic Search"]
        VS --> RC["Retrieved Context Candidates"]
    end

    subgraph CodeEntitySpace ["Semantica Code Entity Space"]
        TMS["TruthMaintenanceSession / TemporalAdapter"] --> TSP["TruthSnapshotProvider"]
        TSP --> CRV["ContextReadView (SnapshotStamp)"]
        
        RC --> TMCF["TruthMaintenanceContextFilter"]
        CRV --> TMCF
        
        TMCF --> CAI["ContextArtifactIndex"]
        CAI --> GCA["GroundedContextAssembler"]
        
        GCA --> GB["ContextBlock / ContextCitation"]
    end

    RC --> TMCF
    TMCF --> GCA

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [semantica/context/grounded_context_types.py:1-187](), [semantica/context/truth_maintenance_filter.py:31-165](), [semantica/context/truth_snapshot_provider.py:27-167]()*

---

## Immutable Value Types (`grounded_context_types.py`)

The grounded context stack relies on frozen, self-validating value types to prevent mutable metadata smuggling across context boundaries.

### Key Classes

- **`SnapshotStamp`**: Identifies one consistent read of a truth maintenance source. Tracks `namespace`, `source_kind` (`"session"` or `"temporal"`), `version`, `graph_revision`, `valid_at`, `known_at`, and `provider_id` [semantica/context/grounded_context_types.py:141-168]().
- **`ContextReadView`**: Groups a `SnapshotStamp`, a freshness `read_kind` (`"live"` or `"historical"`), a set of `facts`, and a tuple of `active_supports` [semantica/context/grounded_context_types.py:170-187]().
- **`GroundedArtifact`**: Represents a registered piece of content (summary or citation) tied to explicit `dependencies` (`required_facts`, `required_support_ids`) and a validity policy (`"snapshot"` or `"dependencies"`).
- **`ArtifactInvalidationReport`**: Summarizes changes during registry reconciliation, exposing `invalidated_ids`, `reactivated_ids`, and structured `exclusions`.

Validation helpers (`_word`, `_choice`, `_moment`, `_fact_set`) enforce strict non-empty constraints, timezone-awareness in UTC, and uniqueness of member entries [semantica/context/grounded_context_types.py:55-138]().

*Sources: [semantica/context/grounded_context_types.py:1-390]*

---

## Truth Snapshot Provisioning (`truth_snapshot_provider.py`)

The `TruthSnapshotProvider` class wraps a `TruthMaintenanceSession` or a `TemporalTruthMaintenanceAdapter` to produce immutable `ContextReadView` instances without re-deriving facts unnecessarily [semantica/context/truth_snapshot_provider.py:27-54]().

```mermaid
graph TD
    subgraph CodeEntitySpace ["Snapshot Provisioning Flow"]
        SRC["TruthMaintenanceSession / TemporalAdapter"] -->|Wraps| TSP["TruthSnapshotProvider"]
        TSP -->|"capture(valid_at, known_at)"| CC{Source Kind?}
        CC -->|Session| CS["_capture_session()"]
        CC -->|Temporal & None| TL["_source.snapshot() (Live)"]
        CC -->|Temporal & Coordinates| TH["_source.query_at() (Historical)"]
        CS --> CRV["ContextReadView"]
        TL --> CRV
        TH --> CRV
        
        CRV --> AC["assert_current(view)"]
        AC -->|Version / Revision Mismatch| PE["ProcessingError (Stale)"]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [semantica/context/truth_snapshot_provider.py:27-151]()*

### Key Methods

- `capture(*, valid_at, known_at)`: Captures a read view. Session sources accept no coordinates; temporal sources require either both coordinates (historical recomputation) or neither (live view) [semantica/context/truth_snapshot_provider.py:71-98]().
- `assert_current(view)`: Validates that a previously captured view is not stale by checking current session versions or graph revisions against active state [semantica/context/truth_snapshot_provider.py:99-151]().

*Sources: [semantica/context/truth_snapshot_provider.py:1-182]*

---

## Truth Maintenance Filtering (`truth_maintenance_filter.py`)

`TruthMaintenanceContextFilter` binds retrieval candidates to an active session snapshot, filtering out unsupported assertions prior to ranking [semantica/context/truth_maintenance_filter.py:31-63]().

### Core Operations

- **`filter_contexts(candidates, *, snapshot)`**: Iterates through retrieved context candidates, ensuring that root metadata and graph attachments (entities and relationships) declare valid namespaces matching the session and contain facts/supports fully present in `snapshot.facts` and active support IDs [semantica/context/truth_maintenance_filter.py:75-112](). Passing candidates are returned as deep copies annotated with validation metadata [semantica/context/truth_maintenance_filter.py:106-111]().
- **`assert_current(snapshot)`**: Closes race windows by raising `ProcessingError` if the underlying session version has advanced past the snapshot version during retrieval [semantica/context/truth_maintenance_filter.py:114-128]().

*Sources: [semantica/context/truth_maintenance_filter.py:1-166]*

---

## Context Artifact Index & Invalidation (`context_artifact_index.py`)

The `ContextArtifactIndex` manages the registration of immutable grounded artifacts (summaries and citations) and reconciles their validity against updated truth snapshots.

- **Registration**: Enforces strict constraints — citations must use the dependencies policy and reference support IDs without citing other artifacts; summaries may only cite known citations. Duplicate registration is idempotent, but content or policy modifications on existing IDs raise `ValidationError` [tests/context/test_context_artifact_index.py:91-108]().
- **Reconciliation (`reconcile(view)`)**: Evaluates registered artifacts against new truth snapshots. If required facts or supports are retracted, artifacts are invalidated (and dependent summaries marked as having an `invalid_citation`), generating an `ArtifactInvalidationReport` [tests/context/test_context_artifact_index.py:31-60](). Artifacts can also reactivate if their supporting facts return [tests/context/test_context_artifact_index.py:75-89]().

*Sources: [tests/context/test_context_artifact_index.py:1-356]*

---

## Temporal & Differential Testing Patterns

The reliability of the grounded context stack is verified through specialized test suites:

1. **Differential Testing (`test_context_artifact_index_differential.py`)**: Runs randomized timelines of support mutations against an incremental index reconciler and compares output reports against an independent full-recompute oracle that evaluates all immutable records from scratch [tests/context/test_context_artifact_index_differential.py:1-48]().
2. **Temporal End-to-End Tests (`test_grounded_context_temporal.py`)**: Simulates late schema corrections and corrections in bi-temporal graphs (`TemporalTruthMaintenanceAdapter`), confirming that current assembly empties out when evidence is superseded, while historical coordinate queries successfully reproduce past valid answers [tests/context/test_grounded_context_temporal.py:1-212]().

*Sources: [tests/context/test_context_artifact_index_differential.py:1-292](), [tests/context/test_grounded_context_temporal.py:1-436]()*

---

# Page: Ontology Management (semantica.ontology)

# Ontology Management (semantica.ontology)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [semantica/ontology/domain_ontologies.py](semantica/ontology/domain_ontologies.py)
- [semantica/ontology/llm_generator.py](semantica/ontology/llm_generator.py)
- [standards/catalog.yaml](standards/catalog.yaml)
- [tests/ontology/test_domain_ontologies.py](tests/ontology/test_domain_ontologies.py)
- [tests/ontology/test_llm_output_preservation.py](tests/ontology/test_llm_output_preservation.py)
- [tests/test_standards_catalog.py](tests/test_standards_catalog.py)

</details>



The `semantica.ontology` module provides a comprehensive suite for managing the lifecycle of ontologies within Semantica. It automates the creation, LLM-assisted generation, domain template instantiation, validation, evaluation, export, and reuse of ontologies that serve as the semantic backbone for Knowledge Graphs. Leveraging W3C standards including OWL, SKOS, and SHACL, the module enables robust processing pipelines that transform raw entity data and natural language text into fully structured, consistent ontologies `[semantica/ontology/ontology_generator.py:4-31]()`, `[semantica/ontology/__init__.py:1-100]`.

Sources: `[semantica/ontology/ontology_generator.py:4-31]`, `[semantica/ontology/__init__.py:1-100]`

---

## OntologyEngine (Unified Facade)

`OntologyEngine` acts as the central orchestrating interface for ontology lifecycle management, abstracting integration, generation, validation, and evaluation workflows into a coherent API `[semantica/ontology/ontology_generator.py:54-121]()`, `[tests/ontology/test_ontology_advanced.py:12-13]`. Its design simplifies working with complex ontology processing pipelines by encapsulating:

- **Automated Ontology Generation:** Handles end-to-end processing of raw entity and relationship inputs into OWL ontologies via methods like `generate_ontology()` and `from_data()` implemented in `OntologyGenerator` `[semantica/ontology/ontology_generator.py:124-164]()`, `[semantica/ontology/engine.py:39-51]`.
- **LLM-Assisted and Text-Driven Generation:** Supports ontology extraction from natural language text inputs using `LLMOntologyGenerator` with structured JSON schema constraints and diagnostic retention `[semantica/ontology/llm_generator.py:10-144]()`, `[semantica/ontology/engine.py:53-56]`.
- **Pre-built Domain Ontologies:** Instantiates specialized templates for healthcare, finance, legal, research, and cybersecurity domains via `DomainOntologies` `[semantica/ontology/domain_ontologies.py:39-184]()`.
- **Semantic Alignment and Reuse:** Interfaces with `ReuseManager` to discover, score, and import external ontologies and their terms, managing namespace conflicts `[semantica/ontology/reuse_manager.py:1-100]()`, `[tests/ontology/test_ontology_advanced.py:11-11]`.
- **Quality Gate and Evaluation:** Integrates with `OntologyEvaluator` and quality gate mechanisms to run deterministic checks on ontology coverage, completeness, and granularity `[semantica/ontology/__init__.py:32-37]`, `[semantica/ontology/engine.py:27-31]`.

### OntologyEngine Core Data Flow

```mermaid
flowchart TD
    INPUT_DATA["RawEntitiesAndRelationships"] --> ONTOLOGY_ENGINE["OntologyEngine (semantica.ontology.engine)"]
    ONTOLOGY_ENGINE --> ONTOLOGY_GENERATOR["OntologyGenerator (semantica.ontology.ontology_generator)"]
    ONTOLOGY_ENGINE --> LLM_GENERATOR["LLMOntologyGenerator (semantica.ontology.llm_generator)"]
    ONTOLOGY_ENGINE --> DOMAIN_ONTOLOGIES["DomainOntologies (semantica.ontology.domain_ontologies)"]
    
    ONTOLOGY_GENERATOR --> CLASS_INFERRER["ClassInferrer (semantica.ontology.class_inferrer)"]
    ONTOLOGY_GENERATOR --> PROPERTY_GENERATOR["PropertyGenerator (semantica.ontology.property_generator)"]

    CLASS_INFERRER --> ONTOLOGY_GENERATOR
    PROPERTY_GENERATOR --> ONTOLOGY_GENERATOR

    ONTOLOGY_GENERATOR --> OWL_GENERATOR["OWLGenerator (semantica.ontology.owl_generator)"]
    LLM_GENERATOR --> OWL_GENERATOR
    DOMAIN_ONTOLOGIES --> OWL_GENERATOR
    
    OWL_GENERATOR --> OUTPUT_OWL["SerializedOWLOrTurtleOrJSONLD"]

    OUTPUT_OWL --> ONTOLOGY_VALIDATOR["OntologyValidator (semantica.ontology.ontology_validator)"]
    ONTOLOGY_VALIDATOR --> ONTOLOGY_EVALUATOR["OntologyEvaluator (semantica.ontology.ontology_evaluator)"]

    ONTOLOGY_ENGINE --> REUSE_MANAGER["ReuseManager (semantica.ontology.reuse_manager)"]
```
Sources: `[semantica/ontology/ontology_generator.py:54-164]`, `[semantica/ontology/llm_generator.py:10-144]`, `[semantica/ontology/domain_ontologies.py:39-184]`, `[semantica/ontology/engine.py:17-56]`

---

## Ontology Generation Pipeline & LLM Integration

`OntologyGenerator` implements a multi-stage pipeline converting raw data into a structured OWL ontology `[semantica/ontology/ontology_generator.py:54-72]`. Complementing rule-based generation, `LLMOntologyGenerator` (`semantica/ontology/llm_generator.py`) derives classes, object properties, and data properties directly from unstructured natural language text `[semantica/ontology/llm_generator.py:27-53]`.

### LLMOntologyGenerator Mechanics
- **Structured Provider Dispatch:** Invokes configured LLM providers via `create_provider()` to return strict JSON matching expected class and property schemas `[semantica/ontology/llm_generator.py:7-20]`.
- **Diagnostic Preservation:** Retains operational metadata such as `status`, `clarification_questions`, and `assumptions` without discarding empty or pending diagnostic states `[semantica/ontology/llm_generator.py:132-137]`, `[tests/ontology/test_llm_output_preservation.py:22-78]`.
- **Constraint Enforcement:** Preserves explicit property attributes including `required`, `cardinality`, and `enum` values during output normalization `[semantica/ontology/llm_generator.py:101-122]`, `[tests/ontology/test_llm_output_preservation.py:41-64]`.

### Ontology Generation Data Flow (Natural Language & Data Space to Code Entity Space)

```mermaid
graph TD
    subgraph NaturalLanguage_DataSpace["Natural Language and Data Space"]
        RawKGInput["Raw KG Input: Entities + Relationships (Dict)"]
        NLText["Natural Language Corpus / Specification Text"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        OntologyGen["OntologyGenerator (ontology_generator.py)"]
        LLMGen["LLMOntologyGenerator (llm_generator.py)"]
        CreateProvider["create_provider() (providers.py)"]
        ClassInferrer["ClassInferrer (class_inferrer.py)"]
        PropertyGen["PropertyGenerator (property_generator.py)"]
        NamespaceMgr["NamespaceManager (namespace_manager.py)"]
        OWLGen["OWLGenerator (owl_generator.py)"]
    end

    RawKGInput --> OntologyGen
    NLText --> LLMGen
    LLMGen --> CreateProvider
    CreateProvider --> LLMGen
    
    OntologyGen --> ClassInferrer
    OntologyGen --> PropertyGen
    ClassInferrer --> OntologyGen
    PropertyGen --> OntologyGen

    OntologyGen --> NamespaceMgr
    LLMGen --> NamespaceMgr

    OntologyGen --> OWLGen
    LLMGen --> OWLGen
```
Sources: `[semantica/ontology/ontology_generator.py:54-164]`, `[semantica/ontology/llm_generator.py:10-144]`, `[tests/ontology/test_llm_output_preservation.py:1-94]`

---

## Pre-Built Domain Ontologies

The `DomainOntologies` class (`semantica/ontology/domain_ontologies.py`) provides pre-configured domain models to bootstrap ontological modeling across standard industry verticals `[semantica/ontology/domain_ontologies.py:39-50]`.

### Supported Domain Templates
- **Healthcare:** Classes for `Patient`, `Physician`, `Hospital`, `Diagnosis`, `Treatment`, `Medication` with validated domain-range relationships `[semantica/ontology/domain_ontologies.py:76-106]`.
- **Finance:** Classes for `Account`, `Transaction`, `Bank`, and `Customer` `[semantica/ontology/domain_ontologies.py:108-130]`.
- **Legal:** Classes for `Case`, `Contract`, `Party`, `Court`, `Statute`, and `Attorney` `[semantica/ontology/domain_ontologies.py:132-168]`.
- **Research:** Classes for `Researcher`, `Publication`, `Institution`, `Dataset`, `Experiment`, and `Funding` `[semantica/ontology/domain_ontologies.py:170-184]`.
- **Cybersecurity:** Integrated template definitions registered within the template registry.

Sources: `[semantica/ontology/domain_ontologies.py:39-184]`, `[tests/ontology/test_domain_ontologies.py:1-55]`

---

## Core Components

### ClassInferrer
`ClassInferrer` detects classes based on entity type frequency analysis applying configurable minimum occurrence thresholds. It normalizes class names to PascalCase and detects circular dependencies during taxonomy construction `[semantica/ontology/__init__.py:17-21]`, `[tests/ontology/test_ontology_comprehensive.py:64-103]`.

### PropertyGenerator
`PropertyGenerator` infers object properties (inter-class relationships) and data properties (attributes with XSD datatypes like string, integer, boolean, date), filtering out technical control keys like `"id"`, `"type"`, and `"label"` `[semantica/ontology/property_generator.py:46-191]`.

### NamingConventions
Enforces semantic naming conventions: classes use singular PascalCase nouns; object properties use camelCase verbs; data properties use lowercase or camelCase attributes `[semantica/ontology/naming_conventions.py:40-178]`, `[tests/ontology/test_ontology_comprehensive.py:44-55]`.

### NamespaceManager & ReuseManager
`NamespaceManager` handles IRI generation, base URI resolution, and prefix bindings `[semantica/ontology/namespace_manager.py:1-50]`. `ReuseManager` discovers and aligns external ontologies (such as FOAF or Schema.org) to prevent namespace collisions `[semantica/ontology/reuse_manager.py:1-100]`.

Sources: `[semantica/ontology/class_inferrer.py:1-100]`, `[semantica/ontology/property_generator.py:46-191]`, `[semantica/ontology/naming_conventions.py:40-178]`, `[semantica/ontology/namespace_manager.py:1-50]`, `[semantica/ontology/reuse_manager.py:1-100]`

---

## SHACL Validation & Quality Gate

SHACL (Shapes Constraint Language) provides structural validation to enforce constraints on knowledge graphs before export or downstream utilization `[semantica/ontology/ontology_validator.py:20-185]`, `[docs/guides/shacl-validation.md:7-108]`.

### SHACL Validation Workflow

```mermaid
graph TD
    subgraph KnowledgeGraph_Space["Knowledge Graph Space"]
        GraphNodes["KnowledgeGraph Nodes and Edges"]
        SerialData["Serialized RDF Graph (TTL)"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        SHACLGen["SHACLGenerator (ontology_validator.py)"]
        RunValidator["run_shacl_validation() (ontology_validator.py)"]
        ValReport["SHACLValidationReport (ontology_validator.py)"]
        OntEval["OntologyEvaluator (ontology_evaluator.py)"]
    end

    GraphNodes --> SerialData
    SHACLGen --> RunValidator
    SerialData --> RunValidator
    RunValidator --> ValReport
    ValReport --> OntEval
```
Sources: `[semantica/ontology/ontology_validator.py:20-185]`, `[docs/guides/shacl-validation.md:7-108]`, `[semantica/ontology/ontology_evaluator.py:1-100]`

- **`SHACLGenerator`** produces SHACL shapes directly from ontologies `[docs/guides/shacl-validation.md:11-11]`.
- **`run_shacl_validation`** executes graph validation via pySHACL, returning structured violation reports `[semantica/ontology/ontology_validator.py:148-186]`.
- **`OntologyEvaluator`** merges SHACL results with competency metrics to govern pipeline execution thresholds `[semantica/ontology/ontology_evaluator.py:1-100]`.

Sources: `[semantica/ontology/ontology_validator.py:20-185]`, `[semantica/ontology/ontology_evaluator.py:1-100]`

---

## Standards Catalog Integration

Semantica maintains a machine-readable standards catalog (`standards/catalog.yaml`) inventorying foundational specifications `[standards/catalog.yaml:1-78]`. Automated tests (`tests/test_standards_catalog.py`) ensure catalog entries remain valid, complete, and tied to active repository modules `[tests/test_standards_catalog.py:20-166]`.

- **OWL 2:** Consumed by `semantica/ontology/owl_generator.py`, `semantica/ontology/engine.py`, and `semantica/export/owl_exporter.py` `[standards/catalog.yaml:27-36]`.
- **SHACL:** Consumed by `semantica/ontology/ontology_generator.py`, `semantica/ontology/ontology_validator.py`, and `semantica/ontology/engine.py` `[standards/catalog.yaml:38-47]`.
- **PROV-O:** Consumed by `semantica/provenance/manager.py` `[standards/catalog.yaml:70-77]`.

Sources: `[standards/catalog.yaml:1-78]`, `[tests/test_standards_catalog.py:20-166]`

---

## Summary Diagram: From Natural Language & Standards Inventory to Ontology Execution

```mermaid
graph TD
    subgraph NaturalLanguage_DataSpace["Natural Language and Data Space"]
        NLInput["Natural Language Specifications"]
        KGData["Knowledge Graph Data and Entities"]
        CatalogYaml["Standards Inventory (catalog.yaml)"]
    end
    
    subgraph CodeEntitySpace["Code Entity Space"]
        OntologyEngine["OntologyEngine (engine.py)"]
        LLMOntologyGen["LLMOntologyGenerator (llm_generator.py)"]
        DomainOntos["DomainOntologies (domain_ontologies.py)"]
        OntologyGenerator["OntologyGenerator (ontology_generator.py)"]
        ClassInferrer["ClassInferrer (class_inferrer.py)"]
        PropertyGenerator["PropertyGenerator (property_generator.py)"]
        OWLGenerator["OWLGenerator (owl_generator.py)"]
        OntologyValidator["OntologyValidator (ontology_validator.py)"]
        SHACLRunner["run_shacl_validation() (ontology_validator.py)"]
        OntologyEvaluator["OntologyEvaluator (ontology_evaluator.py)"]
        StandardsTest["TestStandardsCatalog (test_standards_catalog.py)"]
    end

    NLInput --> LLMOntologyGen
    KGData --> OntologyEngine
    CatalogYaml --> StandardsTest

    OntologyEngine --> OntologyGenerator
    OntologyEngine --> LLMOntologyGen
    OntologyEngine --> DomainOntos

    OntologyGenerator --> ClassInferrer
    OntologyGenerator --> PropertyGenerator
    ClassInferrer --> OntologyGenerator
    PropertyGenerator --> OntologyGenerator

    OntologyGenerator --> OWLGenerator
    LLMOntologyGen --> OWLGenerator
    DomainOntos --> OWLGenerator

    OWLGenerator --> OntologyValidator
    OntologyValidator --> SHACLRunner
    SHACLRunner --> OntologyEvaluator
```
Sources: `[semantica/ontology/ontology_generator.py:54-164]`, `[semantica/ontology/llm_generator.py:10-144]`, `[semantica/ontology/domain_ontologies.py:39-184]`, `[standards/catalog.yaml:1-78]`

---

# Page: Provenance & Change Management

# Provenance & Change Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/provenance.md](docs/guides/provenance.md)
- [docs/reference/provenance.md](docs/reference/provenance.md)
- [semantica/explorer/app.py](semantica/explorer/app.py)
- [semantica/ingest/__init__.py](semantica/ingest/__init__.py)
- [semantica/ingest/feed_ingestor.py](semantica/ingest/feed_ingestor.py)
- [semantica/ingest/methods.py](semantica/ingest/methods.py)
- [semantica/ingest/web_ingestor.py](semantica/ingest/web_ingestor.py)
- [semantica/llms/llms_provenance.py](semantica/llms/llms_provenance.py)
- [semantica/provenance/__init__.py](semantica/provenance/__init__.py)
- [semantica/provenance/bridge_axiom.py](semantica/provenance/bridge_axiom.py)
- [semantica/provenance/integrity.py](semantica/provenance/integrity.py)
- [semantica/provenance/manager.py](semantica/provenance/manager.py)
- [semantica/provenance/schemas.py](semantica/provenance/schemas.py)
- [semantica/provenance/storage.py](semantica/provenance/storage.py)
- [semantica/utils/__init__.py](semantica/utils/__init__.py)
- [semantica/utils/exceptions.py](semantica/utils/exceptions.py)
- [tests/change_management/test_performance.py](tests/change_management/test_performance.py)
- [tests/ingest/test_feed_ingestor.py](tests/ingest/test_feed_ingestor.py)
- [tests/ingest/test_notebook_02.py](tests/ingest/test_notebook_02.py)
- [tests/ingest/test_notebook_06.py](tests/ingest/test_notebook_06.py)
- [tests/ingest/test_web_ingestor.py](tests/ingest/test_web_ingestor.py)
- [tests/provenance/test_bridge_axiom.py](tests/provenance/test_bridge_axiom.py)
- [tests/provenance/test_checksum_encoding.py](tests/provenance/test_checksum_encoding.py)
- [tests/provenance/test_llms_provenance_failures.py](tests/provenance/test_llms_provenance_failures.py)
- [tests/provenance/test_llms_provenance_tracking.py](tests/provenance/test_llms_provenance_tracking.py)
- [tests/provenance/test_manager.py](tests/provenance/test_manager.py)
- [tests/provenance/test_strict_diagnostics.py](tests/provenance/test_strict_diagnostics.py)
- [tests/provenance/test_strict_persistence.py](tests/provenance/test_strict_persistence.py)

</details>



The Provenance and Change Management subsystems provide the trust layer of the Semantica framework. This layer ensures that every fact in the Knowledge Graph is traceable to its source, every modification is audited, and every version of the graph or ontology can be verified for integrity. These capabilities are designed to meet rigorous compliance standards, including **HIPAA**, **SOX**, **GDPR**, and **FDA 21 CFR Part 11** [docs/reference/change_management.md:13-17]().

Sources: [docs/reference/change_management.md:13-17]()

---

## Provenance Management

The `ProvenanceManager` provides a unified API for tracking lineage across multiple Semantica modules, consolidating functionality from Knowledge Graph tracking, chunk tracking, and source credibility tracking. It captures W3C PROV-O compliant, tamper-evident provenance entries for entities, relationships, document chunks, and property values across the ingestion and extraction lifecycle [semantica/provenance/manager.py:4-11](), [docs/reference/provenance.md:7-13]().

### Implementation & Data Flow

- **Unified API**:
  `ProvenanceManager` centralizes provenance tracking by integrating legacy modules:
  - `kg.ProvenanceTracker` (entity/relationship tracking with temporal information) [semantica/kg/provenance_tracker.py:18-26](),
  - `split.ProvenanceTracker` (document chunk tracking with hierarchy),
  - `conflicts.SourceTracker` (source credibility tracking).
  This consolidation supports a consistent interface for tracking provenance regardless of the module of origin [semantica/provenance/manager.py:64-83](). The `kg.ProvenanceTracker` is deprecated in favor of `ProvenanceManager` [semantica/kg/provenance_tracker.py:33-39]().

- **Storage Backends**:
  The manager supports two main backends —
  - `InMemoryStorage` for fast, ephemeral tracing suitable in testing and notebooks.
  - `SQLiteStorage` for persistent, tamper-evident storage across sessions with optimized SQLite settings (WAL mode, busy timeout, synchronous=NORMAL) for robustness under concurrency [semantica/provenance/manager.py:145-152](), [tests/provenance/test_sqlite_storage_performance_807.py:21-40]().

- **Tamper-Evident Hash Chains**:
  Each `ProvenanceEntry` stores a SHA-256 checksum computed over its content plus the previous entry's checksum in sequence (`sequence_id`, `previous_checksum`, `checksum`). This linked hash chain ensures that deleting or modifying existing entries breaks cryptographic integrity for subsequent records, providing tamper evidence for audit trails [semantica/provenance/manager.py:161-171](), [semantica/provenance/integrity.py:164-174]().

- **ProvenanceEntry Records**:
  When tracking entities, relationships, or chunks, the manager persists fully populated `ProvenanceEntry` objects which include:
  - Entity or relationship identifiers, types, and relevant metadata.
  - Source document references and optional detailed source locations or quotes.
  - Timestamps and the containing activity provenance.
  - Integrity checksums and sequence IDs linking into the hash chain for trust [semantica/provenance/manager.py:36-40]().

- **Lineage Queries**:
  The provenance store supports lineage retrieval via breadth-first search over provenance entries, enabling users to trace the complete ancestry of an entity or relationship. Descendants can also be traced to understand downstream impacts of sources or versions [semantica/provenance/storage.py:80-95,138-155]().

- **Batch Operations & Concurrency Safety**:
  The manager offers batch tracking methods for entities and chunks which utilize single atomic transactions per batch. Failures roll back partial writes, ensuring counts only reflect successfully committed entries, and concurrency is secured with thread-safe storage management [semantica/provenance/manager.py:154-187](), [tests/provenance/test_sqlite_storage_performance_807.py:56-119]().

Sources: [semantica/provenance/manager.py:4-187](), [docs/reference/provenance.md:7-13](), [semantica/provenance/storage.py:80-155](), [tests/provenance/test_sqlite_storage_performance_807.py:21-119](), [semantica/kg/provenance_tracker.py:18-39](), [semantica/provenance/integrity.py:164-174]()

---

### Logic to Code Mapping: Provenance

This diagram aligns core concepts of provenance lineage and tamper evidence from the natural language domain into specific Semantica code entities:

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        SourceDoc["SourceDocument"]
        EntityLineage["EntityLineage"]
        TamperEvidence["TamperEvidence"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        SourceRef["SourceReference (semantica/provenance/schemas.py)"]
        TrackChunk["ProvenanceManager.track_chunk() (semantica/provenance/manager.py)"]
        ProvEntry["ProvenanceEntry (semantica/provenance/schemas.py)"]
        GetLineage["ProvenanceManager.get_lineage() (semantica/provenance/manager.py)"]
        ComputeHash["compute_checksum() (semantica/provenance/integrity.py)"]
        VerifyHash["verify_checksum() (semantica/provenance/integrity.py)"]
    end

    SourceDoc --> SourceRef
    SourceRef --> TrackChunk
    TrackChunk --> ProvEntry
    EntityLineage --> ProvEntry
    ProvEntry --> GetLineage
    GetLineage --> ProvEntry
    TamperEvidence --> ComputeHash
    ComputeHash --> VerifyHash
    VerifyHash --> ProvEntry
```

Sources: [semantica/provenance/manager.py:36-38](), [docs/reference/provenance.md:108-154](), [semantica/provenance/storage.py:35-41](), [semantica/provenance/schemas.py](), [semantica/provenance/integrity.py]()

---

### Key Functions & Classes

| Function / Class | Role & Behavior |
|------------------|-----------------|
| `ProvenanceManager` [semantica/provenance/manager.py:64-187]() | Central class managing lineage tracking, integrity verification, and persistence |
| `track_entity()` [semantica/provenance/manager.py:154-187]() | Records origin of an entity, preserving history by chaining to prior entries |
| `track_relationship()` [docs/reference/provenance.md:124-129]() | Tracks provenance for relationships between entities |
| `track_chunk()` [docs/reference/provenance.md:132-140]() | Tracks provenance for document chunks created during splitting |
| `track_property_source()` [docs/reference/provenance.md:148-154]() | Links entity properties to rich source references (`SourceReference`) |
| `get_lineage(entity_id)` [docs/reference/provenance.md:178-185]() | Retrieves aggregated lineage metadata and history for an entity |
| `trace_lineage(entity_id, max_depth)` [semantica/provenance/storage.py:80-95]() | BFS-based raw provenance chain retrieval with optional depth limit |
| `trace_descendants(entity_id, max_depth)` [semantica/provenance/storage.py:138-155]() | Traces downstream descendants to analyze influence propagation |
| `compute_checksum()` [semantica/provenance/integrity.py:157-160]() | Computes SHA-256 checksum of a provenance entry for tamper detection |
| `verify_checksum()` [semantica/provenance/integrity.py:300-303]() | Verifies if a stored checksum matches the re-computed value |

Sources: [semantica/provenance/manager.py:38-187](), [docs/reference/provenance.md:108-185](), [semantica/provenance/storage.py:80-155](), [semantica/provenance/integrity.py:157-160](), [semantica/provenance/integrity.py:300-303]()

---

## Change Management & Versioning

The `semantica.change_management` module offers robust version control, diffing, rollback, and audit trails for both knowledge graphs and ontologies. These capabilities facilitate accurate tracking of every snapshot and mutation and ensure compliance with regulatory audit requirements [semantica/change_management/managers.py:4-12]().

### TemporalVersionManager

- Provides snapshot and diff management for Knowledge Graphs with persistent storage backed by SQLite or in-memory implementations [semantica/change_management/managers.py:91-105]().
- Supports dual schema compatibility — storing both `nodes/edges` and legacy `entities/relationships` in snapshots to maintain backward compatibility during migration [semantica/change_management/managers.py:151-163]().
- `create_snapshot()` captures the state of the entire graph at a point in time, annotating it with metadata (version label, author, description) and a cryptographic checksum to ensure data integrity [semantica/change_management/managers.py:120-170]().
- Implements `compare_versions()` for detailed structural and semantic diffs between snapshots, aiding review, rollback decisions, and impact analysis [semantica/change_management/managers.py:72-76]().
- Maintains granular per-entity mutation histories supporting audit queries like retrieving entity history [semantica/change_management/version_storage.py:156-158]().

### OntologyVersionManager

- Manages OWL ontology schema versioning, enabling smooth evolution with structural diffs and migration support [semantica/change_management/ontology_version_manager.py:4-11]().
- Embedded within the ontology architecture, it ensures schema changes are auditable and reversible [semantica/change_management/ontology_version_manager.py:15-16]().

Sources: [semantica/change_management/managers.py:4-170](), [semantica/change_management/version_storage.py:156-158](), [semantica/change_management/ontology_version_manager.py:4-16]()

---

### Logic to Code Mapping: Versioning & Audit Trails

This diagram maps natural language concepts of version snapshots, structural diffs, and audit logging to Semantica’s implementation classes:

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        VersionSnapshot["VersionSnapshot"]
        StructuralDiff["StructuralDiff"]
        AuditLog["AuditLog"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        TVM_Create["TemporalVersionManager.create_snapshot() (semantica/change_management/managers.py)"]
        SQLiteStore["SQLiteVersionStorage (semantica/change_management/version_storage.py)"]
        TVM_Diff["TemporalVersionManager.compare_versions() (semantica/change_management/managers.py)"]
        ChangeLogEntry["ChangeLogEntry (semantica/change_management/change_log.py)"]
        MutationRecord["MutationRecord (semantica/change_management/change_log.py)"]
    end

    VersionSnapshot --> TVM_Create
    TVM_Create --> SQLiteStore
    StructuralDiff --> TVM_Diff
    AuditLog --> ChangeLogEntry
    AuditLog --> MutationRecord
    TVM_Create --> ChangeLogEntry
    TVM_Diff --> SQLiteStore
    SQLiteStore --> MutationRecord
```

Sources: [semantica/change_management/managers.py:91-170](), [semantica/change_management/change_log.py:40-130](), [semantica/change_management/version_storage.py]()

---

### ChangeLogEntry & MutationRecord

The versioning system relies on two key data structures to represent changes:

| Data Structure   | Description |
|------------------|-------------|
| `ChangeLogEntry` [semantica/change_management/change_log.py:40-60]() | Represents standard metadata for a version change snapshot, including:  <br/> - `timestamp` (ISO 8601 format)  <br/> - `author` (validated email address)  <br/> - `description` (max 500 characters)  <br/> - Optional unique change ID and related changes |
| `MutationRecord` [semantica/change_management/change_log.py:115-130]() | Represents fine-grained changes on graph entities (nodes or edges), capturing:  <br/> - `timestamp` of change  <br/> - `operation` type (e.g., ADD_NODE, UPDATE_EDGE)  <br/> - `entity_id` affected  <br/> - `payload` with state after change  <br/> - Optional `version_label` linking to a snapshot |

These structures enable transparent, compliant tracking and reporting of all changes to the graph and ontology over time [semantica/change_management/change_log.py:40-130]().

Sources: [semantica/change_management/change_log.py:39-130]()

---

## Compliance Frameworks

Semantica's provenance and version control architectures are designed to meet strict compliance requirements for regulated domains:

1.  **FDA 21 CFR Part 11**: Achieved through persistent storage using `SQLiteVersionStorage` and cryptographic SHA-256 checksums for non-repudiation and tamper detection [docs/reference/change_management.md:9-13]().
2.  **GDPR**: Facilitated by provenance traceability down to document source and exact property level, including full lineage chains accessible through lineage tracing [semantica/provenance/manager.py:80-83]().
3.  **HIPAA and SOX**: Supported via immutable audit trails, author attributions, fine-grained mutation histories, and secure storage backends with transactional atomicity [docs/reference/change_management.md:13-17]().

Sources: [docs/reference/change_management.md:9-17](), [semantica/provenance/manager.py:80-83]()

---

### Data Integrity Verification Flow

Title: Data Integrity Verification Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant TVM as "TemporalVersionManager"
    participant SVS as "SQLiteVersionStorage"
    participant Util as "ChecksumUtility"

    App->>TVM: create_snapshot(graph, label, author)
    TVM->>Util: compute_checksum(snapshot_data)
    Util-->>TVM: sha256_hash
    TVM->>SVS: save(snapshot_with_hash)

    Note over App, Util: Verification Phase

    App->>TVM: verify_checksum(snapshot)
    TVM->>Util: verify_checksum(snapshot)
    Util-->>App: boolean (Valid/Tampered)
```

Sources: [semantica/change_management/managers.py:120-170](), [semantica/change_management/version_storage.py:30-34]()

---

## Storage Backends

Provenance and version management rely on pluggable storage backends implementing abstract base classes for consistency, concurrency, and reliability:

| Backend | Purpose | Characteristics |
| :--- | :--- | :--- |
| `InMemoryStorage` | Fast in-memory storage for development/testing | Fast O(1) retrieval, no persistence across process restarts, thread-safe via `threading.RLock` |
| `SQLiteStorage` / `SQLiteVersionStorage` [semantica/provenance/storage.py:4-9](), [semantica/change_management/version_storage.py:10-18]() | Production persistent storage | Local SQLite file, Write-Ahead Logging, busy timeout configuration, optimized for concurrency and atomic transactions |

The `ProvenanceManager` includes a global, thread-safe `_default_storage_path` that can be set or temporarily overridden with a context manager, allowing isolated test environments and flexible configuration of the provenance store location [semantica/provenance/manager.py:85-111]().

Sources: [semantica/provenance/manager.py:85-111](), [semantica/provenance/storage.py:4-196](), [semantica/change_management/version_storage.py:10-172]()

---

### Isolation & Thread-safety of Provenance Storage Path

Title: Storage Path Context Manager Isolation Flow

```mermaid
sequenceDiagram
    participant Test as "Test_Or_App_Thread"
    participant ProvMgr as "ProvenanceManager"

    Test->>ProvMgr: Enter default_storage_path(ctx_path)
    ProvMgr->>ProvMgr: Push current path on stack, set _default_storage_path=ctx_path
    Test->>ProvMgr: Create ProvenanceManager instance
    ProvMgr->>ProvMgr: Uses _default_storage_path for SQLiteStorage init
    Test->>ProvMgr: Exit context
    ProvMgr->>ProvMgr: Pop stack, restore _default_storage_path to previous
```

Sources: [semantica/provenance/manager.py:85-111](), [tests/provenance/test_manager.py:19-77]()

---

# Summary

The Provenance & Change Management modules implement a rigorous, traceable, and compliant infrastructure for managing data lineage and version histories throughout Semantica’s Knowledge Graph and Ontology processing pipelines. By leveraging strong standards (W3C PROV-O), cryptographic hashes, robust SQLite backends, and carefully designed APIs like `ProvenanceManager` and `TemporalVersionManager`, Semantica ensures trust, auditability, and regulatory readiness while maintaining developer flexibility.

Sources: [semantica/provenance/manager.py:4-11](), [semantica/change_management/managers.py:4-12]()

---

# References

- Semantica Provenance Manager: `semantica/provenance/manager.py` [1-187]()
- SQLite Storage & Performance: `semantica/provenance/storage.py` [24-100](), `tests/provenance/test_sqlite_storage_performance_807.py` [1-179]()
- Change Management Core: `semantica/change_management/managers.py` [1-189]()
- Change Log Data Structures: `semantica/change_management/change_log.py` [30-130]()
- Version Storage Backends: `semantica/change_management/version_storage.py` [1-204]()
- Provenance Module Reference: `docs/reference/provenance.md` [1-185]()
- Change Management Reference: `docs/reference/change_management.md` [1-152]()
- Provenance Manager Tests: `tests/provenance/test_manager.py` [1-161]()
- Provenance Integrity: `semantica/provenance/integrity.py` [1-174]()
- KG Provenance Tracker (Deprecated): `semantica/kg/provenance_tracker.py` [1-239]()
- Ontology Version Manager: `semantica/change_management/ontology_version_manager.py` [1-16]()

Sources:
[semantica/provenance/manager.py:1-187](),
[semantica/provenance/storage.py:24-100](),
[tests/provenance/test_sqlite_storage_performance_807.py:1-179](),
[semantica/change_management/managers.py:1-189](),
[semantica/change_management/change_log.py:30-130](),
[semantica/change_management/version_storage.py:1-204](),
[docs/reference/provenance.md:1-185](),
[docs/reference/change_management.md:1-152](),
[tests/provenance/test_manager.py:1-161](),
[semantica/provenance/integrity.py:1-174](),
[semantica/kg/provenance_tracker.py:1-238](),
[semantica/change_management/ontology_version_manager.py:1-16]()

---

# Page: Seed Data & Foundation Graph (semantica.seed)

# Seed Data & Foundation Graph (semantica.seed)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [semantica/conflicts/config.py](semantica/conflicts/config.py)
- [semantica/deduplication/config.py](semantica/deduplication/config.py)
- [semantica/embeddings/config.py](semantica/embeddings/config.py)
- [semantica/export/config.py](semantica/export/config.py)
- [semantica/ingest/__init__.py](semantica/ingest/__init__.py)
- [semantica/ingest/config.py](semantica/ingest/config.py)
- [semantica/ingest/feed_ingestor.py](semantica/ingest/feed_ingestor.py)
- [semantica/ingest/methods.py](semantica/ingest/methods.py)
- [semantica/ingest/web_ingestor.py](semantica/ingest/web_ingestor.py)
- [semantica/kg/config.py](semantica/kg/config.py)
- [semantica/normalize/config.py](semantica/normalize/config.py)
- [semantica/ontology/config.py](semantica/ontology/config.py)
- [semantica/parse/config.py](semantica/parse/config.py)
- [semantica/semantic_extract/config.py](semantica/semantic_extract/config.py)
- [tests/change_management/test_performance.py](tests/change_management/test_performance.py)
- [tests/ingest/test_feed_ingestor.py](tests/ingest/test_feed_ingestor.py)
- [tests/ingest/test_notebook_02.py](tests/ingest/test_notebook_02.py)
- [tests/ingest/test_notebook_06.py](tests/ingest/test_notebook_06.py)
- [tests/ingest/test_web_ingestor.py](tests/ingest/test_web_ingestor.py)

</details>



The `semantica.seed` module provides the foundational infrastructure for bootstrapping Knowledge Graphs from verified, structured sources [semantica/seed/seed_manager.py:3-13](). By establishing a **Foundation Graph**—a curated set of anchor entities and relationships—the system ensures that downstream automated extractions possess a reliable "ground truth" reference for entity disambiguation, deduplication, and conflict resolution [semantica/seed/seed_manager.py:3-13]().

Sources: [semantica/seed/seed_manager.py:3-13]()

## Purpose and Scope

In multi-source ingestion pipelines, relying purely on LLM-based extraction often leads to entity fragmentation (e.g., "Apple", "Apple Inc.", and "Apple, Inc." appearing as separate, disconnected nodes). The Seed module addresses this challenge through:

1. **Anchoring Extraction**: Providing canonical entity definitions that freshly extracted data must map to [semantica/seed/seed_manager.py:12-13]().
2. **Verified Knowledge**: Loading immutable facts (ISO country codes, product catalogs, organizational hierarchies) that must not be overwritten by noisy extracted data [semantica/seed/seed_manager.py:51-77]().
3. **Deterministic Testing**: Ensuring reproducible test graphs for CI/CD pipelines and benchmarking suites [tests/test_seed_manager.py:54-110]().

Sources: [semantica/seed/seed_manager.py:3-13](), [semantica/seed/seed_manager.py:51-77](), [tests/test_seed_manager.py:54-110]()

## Architecture and Data Flow

The `SeedDataManager` class acts as the central coordinator, managing a registry of `SeedDataSource` dataclasses and processing them into a unified `SeedData` container [semantica/seed/seed_manager.py:99-113]().

Title: "Seed Data Lifecycle and Loading Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CSV["CSVFile"]
        JSON["JSONFile"]
        DB["RelationalDatabase"]
        API["RESTAPIEndpoint"]
    end

    subgraph "CodeEntitySpace"
        SDM["SeedDataManager"]
        SDS["SeedDataSource"]
        LCSV["load_from_csv()"]
        LJSON["load_from_json()"]
        LDB["load_from_database()"]
        LAPI["load_from_api()"]
        SD["SeedData"]
    end

    CSV --> SDS
    JSON --> SDS
    DB --> SDS
    API --> SDS

    SDS --> SDM
    SDM --> LCSV
    SDM --> LJSON
    SDM --> LDB
    SDM --> LAPI

    LCSV --> SD
    LJSON --> SD
    LDB --> SD
    LAPI --> SD

    SD --> FG["create_foundation_graph()"]
```

Sources: [semantica/seed/seed_manager.py:51-96](), [semantica/seed/seed_manager.py:139-194](), [tests/test_seed_manager.py:54-190]()

## Key Classes and Implementation

### SeedDataManager

Central orchestrator for all seed data operations managing source registries and data aggregation [semantica/seed/seed_manager.py:99-113]().

- **`__init__(config: Optional[Dict[str, Any]] = None, **kwargs)`**  
  Initializes the seed data manager, sets up logger, internal config dictionary, and a progress tracker which is enabled by default as a convenience for loading and validation progress feedback [semantica/seed/seed_manager.py:115-138]().
  
- **`register_source(name, format, location, entity_type=None, relationship_type=None, verified=True, **metadata)`**  
  Registers or updates a seed data source with metadata including its format (`csv`, `json`, `database`, or `api`), physical location (e.g., file path, connection string, API URL), optional entity or relationship typing, verification status, and additional metadata [semantica/seed/seed_manager.py:139-194]().
  
- **Data Loading Methods**  
  - `load_from_csv()` [tests/test_seed_manager.py:54-66]()  
  - `load_from_json()` [tests/test_seed_manager.py:78-91]()  
  - `load_from_database()` [tests/test_seed_manager.py:115-127]()  
  - `load_from_api()` [tests/test_seed_manager.py:174-184]()  
  Each loader reads data from its respective source, parses according to format-specific logic, adds entity or relationship type metadata, and returns a list of records (entity/relationship dicts). API loading uses SSRF-protected HTTP requests with robust response structure detection [semantica/seed/seed_manager.py:139-194](), [tests/test_seed_manager.py:54-190]().

- **`load_source(name)`**  
  Loads records from a registered source by dispatching to the appropriate loader method based on the source's format. Handles errors and logs accordingly [semantica/seed/seed_manager.py:195-250]().

- **`create_foundation_graph(schema_template=None)`**  
  Builds the foundation graph dictionary by combining all loaded seed data entities and relationships from registered sources. Supports optional schema template validation to check mandatory fields and data types [semantica/seed/seed_manager.py:370-398]().

- **`validate_quality(graph)`**  
  Performs data integrity checks on the foundation graph, including detecting duplicate entity IDs, missing required fields, and relationship endpoint consistency [semantica/seed/seed_manager.py:400-470]().

- **`integrate_with_extracted(seed_graph, extracted_graph, strategy='seed_first')`**  
  Merges seed data with an extracted knowledge graph according to defined merge strategies [semantica/seed/seed_manager.py:500-580]().

Sources: [semantica/seed/seed_manager.py:99-650](), [tests/test_seed_manager.py:54-190]()

### SeedDataSource & SeedData

These dataclasses provide strict typing and metadata encapsulation for both the source definition and the aggregated seed content [semantica/seed/seed_manager.py:51-96]().

| Class            | Attributes                              | Description                                                     |
|------------------|---------------------------------------|-----------------------------------------------------------------|
| `SeedDataSource` | `name`, `format`, `location`, `entity_type`, `relationship_type`, `verified`, `version`, `metadata` | Metadata for a particular seed data source (file, DB, or API), capturing format and verification [semantica/seed/seed_manager.py:51-77](). |
| `SeedData`       | `entities`, `relationships`, `properties`, `metadata` | Container holding loaded seed graph components before integration [semantica/seed/seed_manager.py:80-96](). |

Sources: [semantica/seed/seed_manager.py:51-113]()

## Integration and Merge Strategies

The integration process defines how trusted seed data interacts with noisy entities extracted via extraction modules [semantica/seed/seed_manager.py:12-13]().

### Merge Strategies

The framework supports three core merge strategies for data integration conflict resolution [semantica/seed/seed_manager.py:12-13]():

| Strategy          | Description                                                                                   |
|-------------------|-----------------------------------------------------------------------------------------------|
| `seed_first`      | Seed data takes absolute precedence; extracted records only fill missing data gaps.          |
| `extracted_first` | Extracted data takes precedence; seed data acts as fallback for missing extracted attributes. |
| `merge`           | Properties are merged at attribute level; conflicts resolved favoring seed data values.      |

Title: "Integration and Merge Flow"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        RawData["RawExtractedData"]
        SeedFiles["SeedSourceFiles"]
    end

    subgraph "CodeEntitySpace"
        Mgr["SeedDataManager"]
        Method["integrate_with_extracted()"]
        Container["SeedData"]
    end

    subgraph "OutputSpace"
        KG["UnifiedKnowledgeGraph"]
    end

    RawData --> Method
    SeedFiles --> Mgr
    Mgr --> Container
    Container --> Method
    Method --> KG
```

Sources: [semantica/seed/seed_manager.py:12-13]()

## Data Loading Implementation Details & Security

The module employs format-specific parsing logic to preserve structural metadata across sources [semantica/seed/seed_manager.py:9-15]():

- **CSV**: Uses Python’s `csv.DictReader` with configurable delimiters [tests/test_seed_manager.py:54-73]().
- **JSON**: Detects flat lists, dictionaries keyed with `entities`, `data`, `records`, or `results`, and single object records [tests/test_seed_manager.py:78-110]().
- **Database**: Invokes `DBIngestor` to run SQL queries or export tables [tests/test_seed_manager.py:115-165]().
- **API**: Requests are wrapped with `request_with_ssrf_guard` [semantica/seed/seed_manager.py:41](), [tests/test_seed_manager.py:174-190]().

### Security and SSRF Protection

API loading rigorously applies safety checks to prevent Server-Side Request Forgery (SSRF) vulnerabilities [semantica/ingest/ssrf.py:1-180]():

- Blocks access to private, loopback, link-local, and reserved IP ranges by default [semantica/ingest/ssrf.py:161-185]().
- Validates URLs via DNS resolution with bounded timeouts [semantica/ingest/ssrf.py:165-175]().
- Denies schemes outside `http` and `https`.

Sources: [semantica/seed/seed_manager.py:41](), [semantica/ingest/ssrf.py:138-186](), [tests/test_seed_manager.py:54-195]()

## Quality Validation and Metrics

When `validate_quality()` is invoked on the foundation graph, integrity metrics and validations are computed [semantica/seed/seed_manager.py:400-470]():

- **Entity and Relationship Counts**: Total and unique counts to identify duplicates.
- **Missing Required Fields**: Checks if entities have `id`, and relationships have `source_id` and `target_id`.
- **Duplicate IDs**: Detection of entities and relationships with non-unique keys.
- **Reference Integrity**: Relationships must reference valid existing entity IDs.

Sources: [semantica/seed/seed_manager.py:400-470]()

---

# Page: Evaluation Framework (semantica.evals)

# Evaluation Framework (semantica.evals)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs_check.py](docs_check.py)
- [semantica/context/agent_context.py](semantica/context/agent_context.py)
- [semantica/context/decision_recorder.py](semantica/context/decision_recorder.py)
- [semantica/context/global_retriever.py](semantica/context/global_retriever.py)
- [semantica/ingest/ssrf.py](semantica/ingest/ssrf.py)
- [semantica/normalize/__init__.py](semantica/normalize/__init__.py)
- [tests/context/test_context_graph_decisions.py](tests/context/test_context_graph_decisions.py)
- [tests/context/test_decision_eval_hook.py](tests/context/test_decision_eval_hook.py)
- [tests/test_llm_typesafe.py](tests/test_llm_typesafe.py)
- [tests/test_python_support_policy.py](tests/test_python_support_policy.py)

</details>



## Purpose and Scope

The `semantica.evals` module measures the quality of decision intelligence outputs, audit trails, and reasoning texts produced across Semantica pipelines. It provides an extensible registry of deterministic and model-backed evaluators, a lightweight execution harness (`evaluate()`), per-case targeting, and an objective-override system. This framework supports fine-grained scoring primarily of `Decision` records [semantica/evals/decision_evaluators.py:29-90](), but also generic textual and numeric evaluation cases [semantica/evals/evaluators.py:1-181](). Furthermore, it integrates with `DecisionRecorder` and `AgentContext` to provide opt-in evaluation hooks during decision persistence [semantica/context/decision_recorder.py:89-152]().

The public API is versioned and designed with minimal dependencies on standard Python data structures and typing, allowing stable integration and extension.

Sources: [`semantica/evals/__init__.py:1-35`](), [`semantica/evals/usage.md:1-6`]()

---

## Public API & Data Models

The evaluation framework centers on core data models defined in `semantica.evals.types` that capture per-evaluator metrics, per-case results, and aggregate summaries over evaluation runs:

| Data Model | Description | Key Fields |
| :---------- | :----------------------------------------------------------------------------------------------- | :------------------------------------------------------------ |
| `EvalMetric` | Immutable snapshot of one evaluator's output: a numeric `score`, overall `passed` (`bool`), and diagnostic `meta` dictionary | `score: float`, `passed: bool`, `meta: Dict[str,Any]` |
| `CaseResult` | NamedTuple capturing evaluation results for one test case, including a unique ID, status, evaluator metrics, and failure details | `case_id: str`, `status: str`, `metrics: Dict[str,EvalMetric]`, `details: Dict` |
| `EvalSummary` | Aggregate data across all test cases in a run | `total`, `passed`, `failed`, `errors`, `pass_rate`, `cases: List[CaseResult]` |
| `SampleStats` | Immutable statistics over repeated runs of one case for nondeterministic outputs | `n`, `passes`, `errors`, `pass_rate`, `mean_score`, `stddev`, `any_passed`, `all_passed`, `objective_passed`, `samples` (raw metrics) |
| `RepeatedCaseResult` | Result of repeated sampling of a single case, including an aggregate verdict and per-evaluator statistics | `case_id: str`, `verdict: str`, `stats: Dict[str,SampleStats]` |
| `RepeatedSummary` | Aggregate results from repeated evaluations on multiple cases | `runs`, `stable_pass`, `flaky`, `stable_fail`, `errors`, `cases: List[RepeatedCaseResult]` |

Example import usage:

```python
import semantica.evals as evals          # through the root lazy proxy
from semantica.evals import evaluate, list_evaluators
from semantica.evals.types import (
    EvalMetric, CaseResult, EvalSummary,
    SampleStats, RepeatedCaseResult, RepeatedSummary
)
```

Sources: [`semantica/evals/types.py:1-91`](), [`semantica/evals/__init__.py:11-20`](), [`semantica/evals/usage.md:10-12`]()

---

## Evaluator Registry & Built-in Evaluators

Evaluators in Semantica Evals are registered as simple functions via the `@register` decorator inside [`semantica/evals/registry.py`](), keyed by stable string names for dynamic lookup. Each evaluator implements the uniform signature:

```python
fn(actual, expected, config=None, **kwargs) -> EvalMetric
```

The registry pattern decouples implementation from usage, letting `evaluate()` dynamically invoke one or more evaluators by name.

### Evaluator Registry Architecture (Code Space Mapping)

This diagram bridges natural language evaluation concepts (e.g., exact matching, fuzzy thresholds) to concrete code entities in `semantica.evals`.

Title: "EvaluatorRegistryArchitecture"

```mermaid
graph TD
    UserCall["evaluate()"] -->|invokes| RegistryGet["registry.get_evaluator(name)"]
    RegistryGet --> RegistryDict["registry.EVALUATORS"]
    RegistryDict --> ExactMatch["evaluators.exact_match()"]
    RegistryDict --> RegexMatch["evaluators.regex_match()"]
    RegistryDict --> NumericRange["evaluators.numeric_range()"]
    RegistryDict --> DecisionScores["decision_evaluators.decision_scores()"]
    RegistryDict --> LLMJudge["evaluators.llm_as_judge()"]
```

Sources: [`semantica/evals/registry.py:12-34`](), [`semantica/evals/evaluators.py:1-182`](), [`semantica/evals/decision_evaluators.py:29-90`]()

### Registered Built-in Evaluators

| Evaluator Name | Pass Condition & Behavior | Relevant Config Keys | Code Location |
| :-------------- | :------------------------------------------------------------------------------------------- | :--------------------------------------- | :------------------------------------ |
| `exact_match` | Passes if `actual == expected` | None | [`semantica/evals/evaluators.py:18-26`]() |
| `regex_match` | Passes if `re.search(expected, actual)` matches | None | [`semantica/evals/evaluators.py:29-42`]() |
| `numeric_range` | Passes if `min <= actual <= max` | `min`, `max` | [`semantica/evals/evaluators.py:44-54`]() |
| `temporal_range` | Passes if ISO8601 datetime `actual` falls in `[min, max]` | `min`, `max` (ISO strings) | [`semantica/evals/evaluators.py:57-73`]() |
| `length_range` | Passes if `min <= len(actual) <= max` | `min` (default 0), `max` | [`semantica/evals/evaluators.py:75-87`]() |
| `keyword_check` | Passes if all required terms appear in `actual` (word-boundary token matching) | `required` (fallback to `expected`) | [`semantica/evals/evaluators.py:90-103`]() |
| `levenshtein` | Passes if normalized similarity (1 - edit distance) >= threshold (default 0.8) | `threshold` (float) | [`semantica/evals/evaluators.py:123-136`]() |
| `rouge` | Passes if ROUGE-1 F1 (`f1`) > 0 and >= threshold (default 0.0) | `threshold` | [`semantica/evals/evaluators.py:144-161`]() |
| `llm_as_judge` | Passes if a caller-provided callable `judge_fn(actual, expected) -> bool` returns true | `judge_fn` (function) | [`semantica/evals/evaluators.py:164-181`]() |
| `decision_scores` | Composite field-level and governance checks on `Decision` objects or dict representations | See detailed scoring configs below | [`semantica/evals/decision_evaluators.py:29-90`]() |

Sources: [`semantica/evals/evaluators.py:1-182`](), [`semantica/evals/decision_evaluators.py:29-90`](), [`semantica/evals/usage.md:14-21`]()

---

## Scoring Decision Records (`decision_scores`) and Persistence Hooks

The `decision_scores` evaluator specializes in scoring `Decision` records from `semantica.context.decision_models` or compatible dictionaries. It performs multiple checks across fields and policies, aggregates the pass count, and returns an overall pass only when every check passes.

Furthermore, `DecisionRecorder.record_decision()` and related context classes include an opt-in evaluation hook executed via `evaluate_and_enrich_decision()` [semantica/context/decision_recorder.py:89-152](). When `evaluators` are configured on a recorder, the decision is automatically evaluated prior to storage, and results are serialized into `decision.metadata` (`eval_score`, `eval_passed`, `eval_details`) [tests/context/test_decision_eval_hook.py:60-132]().

### Decision Evaluation Data Flow and Code Mapping

This diagram maps the natural language intent of decision auditability to the exact execution functions in `semantica.context.decision_recorder` and `semantica.evals`.

Title: "DecisionEvaluationHookDataFlow"

```mermaid
graph TD
    RecordCall["DecisionRecorder.record_decision()"] --> CheckEvalConfig["evaluate_and_enrich_decision()"]
    CheckEvalConfig --> EvalRunner["semantica.evals.evaluate()"]
    EvalRunner --> DecisionScoresEval["decision_evaluators.decision_scores()"]
    DecisionScoresEval --> MetricResult["EvalMetric"]
    MetricResult --> EnrichMetadata["decision.metadata.update(eval_score, eval_passed)"]
    EnrichMetadata --> PersistNode["GraphStore.execute_query()"]
```

Sources: [`semantica/context/decision_recorder.py:89-152`](), [`semantica/evals/decision_evaluators.py:15-90`](), [`tests/context/test_decision_eval_hook.py:60-132`]()

---

## Evaluation Runner (`evaluate()` & Repeated Sampling)

The orchestration engine executes evaluation test suites across batches of cases. The primary entry point is `evaluate(cases, evaluators, config)`:

- **Case Schema**: Each case in the input iterable is a dictionary containing fields such as `"id"`, `"actual"`, `"expected"`, and optional metadata overrides.
- **Evaluator Execution**: For each case, every specified evaluator function is retrieved from the registry and executed. Errors raised within individual evaluators are caught gracefully and recorded as `status: "error"` with error details captured in the metric metadata.
- **Aggregation**: Results are aggregated into an `EvalSummary` struct computing total counts, passes, failures, and pass rates.

### Repeated Sampling & Flakiness Detection

For nondeterministic systems (such as LLM generation or probabilistic decision engines), `evaluate_repeated()` runs evaluation suites multiple times to quantify variance:

- **`SampleStats`**: Computes passing rates, mean score, standard deviation, and stability indicators (`all_passed`, `any_passed`, `objective_passed`) across $N$ runs.
- **`RepeatedCaseResult`**: Classifies individual case behavior as `stable_pass`, `stable_fail`, or `flaky`.

Sources: [`semantica/evals/runner.py:1-150`]()

---

# Page: Interfaces & Integrations

# Interfaces & Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/reference/mcp_server.md](docs/reference/mcp_server.md)
- [semantica/cli.py](semantica/cli.py)
- [semantica/context/_graph_cache.py](semantica/context/_graph_cache.py)
- [semantica/mcp_server/__init__.py](semantica/mcp_server/__init__.py)
- [semantica/vector_store/vector_store.py](semantica/vector_store/vector_store.py)
- [semantica_mcp/mcp/session.py](semantica_mcp/mcp/session.py)
- [semantica_mcp/mcp/tools/decisions.py](semantica_mcp/mcp/tools/decisions.py)
- [semantica_mcp/mcp/tools/graph.py](semantica_mcp/mcp/tools/graph.py)
- [tests/cli/test_cli_find_path.py](tests/cli/test_cli_find_path.py)
- [tests/test_cli_commands.py](tests/test_cli_commands.py)
- [tests/test_mcp_graph_source_freshness.py](tests/test_mcp_graph_source_freshness.py)
- [tests/test_mcp_server_link_persistence.py](tests/test_mcp_server_link_persistence.py)
- [tests/vector_store/test_vector_manager_persistent.py](tests/vector_store/test_vector_manager_persistent.py)

</details>



Semantica provides a multi-modal interface strategy designed to bridge the gap between human operators, automated pipelines, and Large Language Models. These interfaces range from a comprehensive Command-Line Interface (CLI) for DevOps and local engineering, to a FastAPI-based REST API server, a React-based Knowledge Explorer web-workbench, and native Model Context Protocol (MCP) support for AI agents. Additional integrations include IDE plugins for advanced interactive workflows and connectors to popular AI frameworks.

## Interface Topology

The following diagram illustrates the high-level architecture, showing how the various external interfaces interact with core internal components like the `Semantica` orchestrator and the `ContextGraph`.

### System Interface Map
```mermaid
graph TD
    subgraph "External_Access"
        CLI["semantica CLI"]
        REST["REST API FastAPI"]
        MCP["MCP Server"]
        EXPL["Knowledge Explorer React"]
    end

    subgraph "Core_Layer"
        ORCH["Semantica Orchestrator"]
        CTX["ContextGraph"]
        MEM["AgentMemory"]
    end

    subgraph "External_Integrations"
        AGNO["Agno Framework"]
        LC["LangChain Integration"]
        IDE["IDE Plugins"]
        LLM["LLM Providers"]
    end

    CLI --> ORCH
    REST --> ORCH
    EXPL --> REST
    MCP --> CTX
    AGNO --> CTX
    LC --> CTX
    IDE --> MCP
    ORCH --> CTX
    CTX --> LLM
```
This map shows external users and systems accessing Semantica through multiple channels: the CLI and REST API interface with the Semantica orchestrator directly; the Knowledge Explorer frontend relies on the REST API; the MCP Server interacts closely with the `ContextGraph` [semantica/mcp_server/__init__.py:83-120](); and various AI frameworks and IDE plugins integrate through MCP and context layers.

Sources: [semantica/cli.py:98-113](), [semantica/mcp_server/__init__.py:83-120]()

### Interface to Code Entity Mapping: Core Entrypoints

This diagram bridges natural language interface concepts to the core Python classes and modules responsible for handling CLI execution and server lifecycles.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        CLI_CMD["semantica kg build command"]
        API_ROUTE["POST build HTTP endpoint"]
        EXPL_ROUTE["GET api info HTTP endpoint"]
        MCP_TOOL["GraphSession in MCP Server"]
    end

    subgraph "Code_Entity_Space"
        CLI_ENTRY["semantica.cli:main"]
        SERVER_APP["semantica.server:app"]
        BUILD_ROUTE["semantica.server:build_kb"]
        INFO_ROUTE["semantica.server:root"]
        SESS_OBJ["semantica_mcp.mcp.session:get_graph"]
    end

    CLI_CMD -.-> CLI_ENTRY
    API_ROUTE -.-> BUILD_ROUTE
    EXPL_ROUTE -.-> INFO_ROUTE
    MCP_TOOL -.-> SESS_OBJ
    SERVER_APP --> SESS_OBJ
    BUILD_ROUTE --> SERVER_APP
    INFO_ROUTE --> SERVER_APP
```
This mapping clarifies which Python entities handle particular commands and API routes users invoke at runtime.

Sources: [semantica/cli.py:98-113](), [semantica_mcp/mcp/session.py:38-80]()

### Interface to Code Entity Mapping: Explorer and RDF Parsing

This diagram bridges Explorer workbench operations and RDF file ingestion concepts directly to their backing FastAPI routes, WebSocket managers, and RDF parser utilities.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        EXPLORER_LAUNCH["semantica-explorer CLI"]
        WS_STREAM["ws graph-updates WebSocket"]
        RDF_INGEST["SKOS RDF file parser"]
    end

    subgraph "Code_Entity_Space"
        EXPL_INIT["semantica.explorer:main"]
        WS_MGR["semantica.explorer.ws:ConnectionManager"]
        RDF_PARSER["semantica.explorer.utils.rdf_parser:parse_skos_file"]
        SAFE_RDF["semantica.explorer.utils.rdf_parser:_safe_parse_rdf"]
    end

    EXPLORER_LAUNCH -.-> EXPL_INIT
    WS_STREAM -.-> WS_MGR
    RDF_INGEST -.-> RDF_PARSER
    RDF_PARSER --> SAFE_RDF
```
This diagram links high-level Explorer features and file parsing tasks to their exact module and function implementations.

Sources: [semantica/cli.py:98-113](), [semantica_mcp/mcp/session.py:38-80]()

---

## 5.1 Command-Line Interface (semantica CLI)

The `semantica` CLI serves as the primary interface for local user interaction, scripting, and CI/CD automation workflows. It is implemented primarily with `click` for command parsing and dispatch, and enhanced visually with `rich` to render progress bars, error cards, and formatted tables [semantica/cli.py:44-51]().

- **Shared Runtime Context:** Commands share a centralized `CLIContext` dataclass managing config paths, logging verbosity, JSON output mode, dry-run flags, and references to the core `Semantica` orchestrator instance [semantica/cli.py:98-113]().
- **Error Handling:** The CLI features rich, user-friendly error cards that display descriptive error messages with actionable hints on failures, falling back to JSON-formatted error outputs when `--json` is active [semantica/cli.py:152-164]().
- **Global Options:** Includes options like `--json`, `--quiet`, `--dry-run`, and backend overrides for graph and vector stores [semantica/cli.py:106-111]().
- **Command Groups:** Supports command groups such as `kg` (knowledge graph commands), `ingest`, `parse`, `split`, `normalize`, `extract`, `reason`, `decision`, and service-related commands [semantica/cli.py:98-113]().

For details, see [Command-Line Interface (semantica CLI)](#5.1).

Sources: [semantica/cli.py:44-51](), [semantica/cli.py:98-113](), [semantica/cli.py:152-164]()

---

## 5.2 REST API Server (semantica-server)

The REST API Server implements a FastAPI application that exposes Semantica capabilities over HTTP and WebSockets for integration into external systems.

- **Server Entrypoint:** The `app` FastAPI instance initializes with a lifespan context manager that handles startup and shutdown resource management, managing connection sessions and WebSockets.
- **Security & CORS:** Supports customizable CORS origins via environment variables, defaults limited to safe origins, and applies strict security headers on responses. API key authentication (`SEMANTICA_API_KEY`) is required for protected routes, failing closed if not configured, with an explicit opt-in for anonymous access (`SEMANTICA_ALLOW_ANONYMOUS=true`) for local development.
- **API Routes:** Provides core endpoints such as `/api/info` (framework info), `/health` (basic health check), and `/build` to start knowledge graph construction.

For details, see [REST API Server (semantica-server)](#5.2).

Sources: [semantica/cli.py:98-113]()

---

## 5.3 Knowledge Explorer (semantica-explorer)

The Knowledge Explorer is a web-based interactive workbench for browsing, querying, and managing the `ContextGraph`. It combines FastAPI backend services with a React frontend featuring interactive graph visualizations.

- **Backend:** Uses FastAPI to serve API routes under `/api/*` and hosts frontend static assets bundled by Vite.
- **GraphSession:** Central backend wrapper implementing thread-safe graph querying, mutation, caching, and search index integration [semantica_mcp/mcp/session.py:38-80]().
- **RDF Parsing Utilities:** Supports importing SKOS and RDF vocabularies by parsing `.ttl` and `.rdf` files, guarding against XXE vulnerabilities and extracting structured node and edge dictionaries.

For details, see [Knowledge Explorer (semantica-explorer)](#5.3).

Sources: [semantica_mcp/mcp/session.py:38-80]()

---

## 5.4 MCP Server (semantica-mcp)

The Model Context Protocol (MCP) server implements an interface specifically tailored to enable AI agents to interact with Semantica's `ContextGraph` and Knowledge Intelligence services natively [semantica/mcp_server/__init__.py:1-8]().

- **Protocol:** Exposes 15 MCP tools and readable resources accessible via `semantica://` URIs [docs/reference/mcp_server.md:43-44]().
- **Transport:** Communicates using standard I/O (stdio) transport for lightweight integration in varied environments [docs/reference/mcp_server.md:33-39]().
- **Editor Integration:** Supports editor-specific configurations facilitating seamless usage in platforms such as Claude Desktop, Cursor, Windsurf, VS Code, Cline, and Roo Code [docs/reference/mcp_server.md:60-70]().
- **Persistent Graphs:** Can load a `ContextGraph` from a specified path (`SEMANTICA_KG_PATH`) on startup, allowing state to persist across server restarts [semantica/mcp_server/__init__.py:100-120]().

For details, see [MCP Server (semantica-mcp)](#5.4).

Sources: [semantica/mcp_server/__init__.py:1-8](), [semantica/mcp_server/__init__.py:100-120](), [docs/reference/mcp_server.md:33-44]()

---

## 5.5 IDE Plugins & Skills (plugins/)

Semantica offers a modular plugin system bundled with domain-specific skills and AI agents, providing rich capabilities for interactive knowledge work inside modern AI-enabled editors.

- **Skill Set:** Contains domain skills including causal analysis, temporal reasoning, provenance verification, compliance, and policy enforcement.
- **Agents:** Includes AI agents orchestrating high-level workflows and knowledge contextualization.
- **Manifests:** Ships with per-platform manifests for Claude Code, Cursor, Codex, Cline, Windsurf, Continue, OpenClaw, and VS Code.

For details, see [IDE Plugins & Skills (plugins/)](#5.5).

Sources: [semantica/cli.py:98-113]()

---

## 5.6 Framework Integrations (Agno, CrewAI, LangChain, Google ADK, OpenClaw)

Semantica integrates tightly with multiple AI and enterprise frameworks, providing adapters, toolkits, and connectors for advanced data workflows.

- **LLM Provider Abstraction:** The `semantica.llms` module provides a unified `LLMProvider` interface for various LLM services, allowing interchangeable use of providers without code changes. It supports structured output, streaming, and batch inference.
- **Framework Adapters:** Provides integration layers and tools for Agno toolkits, CrewAI tooling, LangChain retrievers/vectorstores and tools, Google ADK session_service and tools, OpenClaw integration, and ontology verification.

For details, see [Framework Integrations (Agno, CrewAI, LangChain, Google ADK, OpenClaw)](#5.6).

Sources: [semantica/cli.py:98-113]()

---

# Page: Command-Line Interface (semantica CLI)

# Command-Line Interface (semantica CLI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [semantica/cli.py](semantica/cli.py)
- [semantica/utils/logging.py](semantica/utils/logging.py)
- [semantica/vector_store/vector_store.py](semantica/vector_store/vector_store.py)
- [tests/cli/test_cli_find_path.py](tests/cli/test_cli_find_path.py)
- [tests/cli/test_json_stdout_logging.py](tests/cli/test_json_stdout_logging.py)
- [tests/test_cli_commands.py](tests/test_cli_commands.py)
- [tests/vector_store/test_vector_manager_persistent.py](tests/vector_store/test_vector_manager_persistent.py)

</details>



## Purpose and Scope

The `semantica` CLI serves as the primary terminal interface for the Semantica framework, providing a comprehensive suite of tools for knowledge graph construction, document processing, reasoning, decision intelligence, and system administration [semantica/cli.py:1-6](). Built using the `click` library and enhanced with the `rich` package, it supports structured JSON output with strict stdout isolation for automation, a dry-run mode for safe testing, seamless Unicode terminal support (including Windows UTF-8 reconfigurations), and user-friendly Rich error cards for diagnostic feedback [semantica/cli.py:8-45]().

Sources: [semantica/cli.py:1-45]()

---

## Global Options and Context

All CLI commands operate within a shared runtime context encapsulated by the `CLIContext` dataclass [semantica/cli.py:98-113](). This context aggregates global runtime settings such as configuration file path, log levels, JSON output flags, backend store overrides, and execution timing [semantica/cli.py:98-113]().

### Core Global Flags

| Flag | Description | Implementation Reference |
| :---- | :---------- | :----------------------- |
| `--config`, `-c` | Specifies the path to a YAML or JSON configuration file parsed at startup | [`config_path` in `CLIContext`] [semantica/cli.py:101]() |
| `--log-level` | Overrides the logging verbosity (e.g., DEBUG, INFO, WARNING) globally | [`log_level` and `log_level_override` fields] [semantica/cli.py:103-104]() |
| `--json` | Outputs all command results as parseable JSON payloads, reserving stdout exclusively for data and routing logs/warnings to stderr | [`json_output` flag in `CLIContext`] [semantica/cli.py:106](), [semantica/cli.py:62-65]() |
| `--dry-run` | Executes commands in simulation mode without persisting any changes or side effects | [`dry_run_global` indication] [semantica/cli.py:109]() |
| `--store` | Overrides the default graph storage backend (e.g., neo4j, falkordb) | [`store_backend` in `CLIContext`] [semantica/cli.py:110]() |
| `--vector-store` | Overrides the vector store backend for embeddings (e.g., qdrant, faiss) | [`vector_store_backend` in `CLIContext`] [semantica/cli.py:111]() |
| `--no-color` | Disables colored and styled terminal output, reverting to plain text | [`no_color` in `CLIContext`] [semantica/cli.py:108]() |
| `--quiet` | Suppresses non-essential informational output, showing minimal logs | [`quiet` field in `CLIContext`] [semantica/cli.py:107]() |

### Configuration Resolution Flow

Configuration loading proceeds via the `ConfigManager` component in the following order:

1. **Defaults:** Hardcoded system defaults within Semantica.
2. **Configuration File:** Loaded from the path given by `--config`; JSON or YAML formats are supported [semantica/cli.py:184]().
3. **Command-Line Flags:** Highest precedence overrides injected into the runtime context.

### Python Interpreter Compatibility Check

The CLI verifies whether the running Python interpreter version falls within the supported range (`requires-python = ">=3.11,<3.14"`), enforced by `MIN_PYTHON = (3, 11)` and `MAX_PYTHON_EXCLUSIVE = (3, 14)` [semantica/cli.py:66-86](). It warns or fails with diagnostic hints if an unsupported interpreter is detected [semantica/cli.py:74-86]().

Sources: [semantica/cli.py:61-185](), [tests/test_cli_commands.py:89-144]()

---

## Command Groups

The CLI organizes related commands into logical groups reflecting Semantica’s modular architecture layers. Each group maps to functions that execute domain-specific operations.

### 1. Knowledge Graph (`kg`)

Key commands managing knowledge graph lifecycle:
- **`build`**: Runs the pipeline from raw sources through ingestion, parsing, extraction, and graph construction [tests/test_cli_commands.py:93]().
- **`query`**: Executes graph queries against storage backends.
- **`stats`**: Computes graph metrics and entity distributions.
- **`analyze`**: Executes centrality and community detection algorithms.
- **`validate`**: Validates graph structures against ontology schemas.
- **`resolve`**: Runs entity resolution and duplicate detection.

### 2. Data Processing Pipeline (`ingest`, `parse`, `split`, `normalize`, `extract`)
- **`ingest`**: Initiates data ingestion from connector sources.
- **`parse`**: Parses documents into `SourceDocument` structures.
- **`split`**: Chunks text via entity/relation-aware splitting strategies.
- **`normalize`**: Cleans and normalizes text, dates, numbers, and entities.
- **`extract`**: Performs semantic extraction (NER, relation, triplet, event).

### 3. Intelligence Layer (`reason`, `decision`)
- **`reason`**: Invokes reasoning engines (forward/backward chaining, Datalog).
- **`decision`**: Interacts with decision recording, causal chain analysis, and precedent search.

### 4. System & Services (`server`, `explorer`, `mcp`, `doctor`, `init`)
- **`server`**: Launches the FastAPI REST API server.
- **`explorer`**: Starts the Knowledge Explorer UI.
- **`mcp`**: Runs the Model Context Protocol server over stdio.
- **`doctor`**: Executes diagnostic checks on backends and dependencies.
- **`init`**: Scaffolds configuration files via an interactive wizard.

Sources: [tests/test_cli_commands.py:138-190]()

---

## ProgressTracker Architecture

Semantica employs a progress tracking framework that updates execution state across terminals, log files, and Jupyter notebooks [semantica/utils/progress_tracker.py:1-34]().

### Diagram: Progress Tracking Class Hierarchy (Code Entity Space)

```mermaid
graph TD
    subgraph ProgressInfrastructure ["Progress Infrastructure"]
        PT["semantica.utils.progress_tracker.ProgressTracker"]
        PI["semantica.utils.progress_tracker.ProgressItem"]
    end

    subgraph DisplayImplementations ["Display Implementations"]
        PD["semantica.utils.progress_tracker.ProgressDisplay"]
        CPD["semantica.utils.progress_tracker.ConsoleProgressDisplay"]
        JPD["semantica.utils.progress_tracker.JupyterProgressDisplay"]
        FPD["semantica.utils.progress_tracker.FileProgressDisplay"]
    end

    PT -->|"updates"| PI
    PT -->|"manages"| PD
    PD <|-- CPD
    PD <|-- JPD
    PD <|-- FPD

    CPD -->|"uses"| RichProgress["rich.progress.Progress"]
    JPD -->|"uses"| IPYDisplay["IPython.display"]
    FPD -->|"uses"| Logger["semantica.utils.logging"]
```
Sources: [semantica/utils/progress_tracker.py:104-142](), [semantica/cli.py:46-49]()

### Key Classes & Modules
- **`ProgressTracker`**: Coordinates task progress state and display backends.
- **`ConsoleProgressDisplay`**: Renders Rich-based progress bars to `sys.stderr` [semantica/cli.py:64]().
- **`ProgressItem`**: Represents individual units of work with timing and completion metrics [semantica/utils/progress_tracker.py:105-123]().

Sources: [semantica/utils/progress_tracker.py:1-201](), [semantica/cli.py:46-49]()

---

## Error Handling and Diagnostic Flow

The CLI centralizes error handling via `_run_with_error_handling()` [semantica/cli.py:166-182](). When `--json` or local JSON mode is active (`_json_error_mode()`), errors are serialized into JSON objects and printed to `sys.stderr`, ensuring `stdout` remains pristine for machine-readable automation [semantica/cli.py:138-157](). Otherwise, diagnostic Rich error cards are rendered [semantica/cli.py:152-164]().

### Diagram: CLI Error Handling and Diagnostic Flow (Natural Language to Code Entity Space)

```mermaid
graph TD
    User["User runs command"] --> CMD["semantica/cli.py:main()"]
    CMD --> EXEC["semantica/cli.py:_run_with_error_handling()"]
    
    subgraph ErrorTransformation ["Error Transformation"]
        EXEC -->|"catch SemanticaError"| SE["semantica.utils.exceptions.SemanticaError"]
        EXEC -->|"catch Exception"| GE["Exception"]
        SE -->|"lookup hint"| EH["semantica/cli.py:_ERROR_HINTS"]
        GE -->|"lookup hint"| EH
    end

    subgraph VisualFeedback ["Visual Feedback"]
        EH -->|"format"| CARD["semantica/cli.py:_show_error_card()"]
        CARD -->|"check json mode"| JSONCheck["semantica/cli.py:_json_error_mode()"]
        JSONCheck -->|"json=true"| StderrJSON["json.dumps on sys.stderr"]
        JSONCheck -->|"json=false"| RichPanel["rich.panel.Panel on stderr"]
    end

    RichPanel -->|"Hint: run 'semantica doctor'"| Doc["semantica doctor"]
```
Sources: [semantica/cli.py:122-182](), [tests/cli/test_json_stdout_logging.py:1-8]()

### Error Hints (`_ERROR_HINTS`)

A dictionary maps exception types to actionable terminal hints [semantica/cli.py:129-135]():

| Exception Type | Hint |
| -------------- | ---- |
| `ConnectionRefusedError` | Run `semantica doctor` to verify backend connectivity. |
| `FileNotFoundError` | Ensure the file path exists and is readable. |
| `PermissionError` | Verify file and directory permissions. |
| `ImportError` | Install missing optional extras via `pip install semantica[…]`. |
| `TimeoutError` | Backend may be overloaded; retry or increase timeouts in config. |

Sources: [semantica/cli.py:122-182]()

---

## Technical Data Flow

When executing a command (e.g., `semantica kg build -s data.pdf`):
1. **Terminal Setup:** On Windows, `sys.stdout` and `sys.stderr` are reconfigured to UTF-8 to prevent `UnicodeEncodeError` from box-drawing characters [semantica/cli.py:28-33]().
2. **Context Initialization:** `CLIContext` is instantiated with config paths and global flags [semantica/cli.py:98-113]().
3. **Command Dispatch:** Click routes arguments to the target subcommand function [semantica/cli.py:44]().
4. **Logging & Stderr Isolation:** Log handlers are attached to `sys.stderr` so JSON payloads on `stdout` remain uncorrupted [semantica/cli.py:62-65](), [semantica/utils/logging.py:110-115]().
5. **Execution & Feedback:** Progress is reported via `ProgressTracker` while errors are caught and transformed into Rich error cards or structured JSON error lines [semantica/cli.py:152-182]().

Sources: [semantica/cli.py:28-185](), [semantica/utils/logging.py:109-116](), [tests/cli/test_json_stdout_logging.py:1-54]()

---

## Natural Language Interactions Bridging to Code Entities

```mermaid
graph LR
    User["User issues CLI command"] --> CLI["semantica/cli.py:main"]

    CLI --> Context["semantica/cli.py:CLIContext"]
    CLI --> Config["semantica.core.config_manager.ConfigManager"]
    CLI --> ClickDispatch["click dispatcher semantica/cli.py"]

    subgraph CommandGroupsToCodeModules ["Command Groups to Code Modules"]
        KG["kg group build, query, analyze, resolve, validate"]
        Pipeline["Data Pipeline ingest, parse, split, normalize, extract"]
        Intelligence["Intelligence reason, decision"]
        Services["Services server, explorer, mcp, doctor, init"]
    end

    ClickDispatch --> KG
    ClickDispatch --> Pipeline
    ClickDispatch --> Intelligence
    ClickDispatch --> Services

    subgraph ProgressAndErrorDisplay ["Progress and Error Display"]
        ProgTrack["semantica.utils.progress_tracker.ProgressTracker"]
        RunWrap["semantica/cli.py:_run_with_error_handling()"]
        ErrorCard["semantica/cli.py:_show_error_card()"]
        JsonErr["semantica/cli.py:_json_error_mode()"]
    end

    KG --> ProgTrack
    Pipeline --> ProgTrack
    Intelligence --> ProgTrack
    Services --> ProgTrack

    RunWrap --> ErrorCard
    ErrorCard --> JsonErr

    User -. Runs commands and sees output .-> ProgTrack
    User -. Sees structured errors on failures .-> ErrorCard
```
Sources: [semantica/cli.py:1-185](), [semantica/utils/progress_tracker.py:104-142](), [tests/test_cli_commands.py:89-190]()

---

## References

- Core CLI implementation: `semantica/cli.py`
- CLI command tests and validation: `tests/test_cli_commands.py`, `tests/test_cli_foundation.py`
- Progress tracking system: `semantica/utils/progress_tracker.py`
- JSON stdout logging tests: `tests/cli/test_json_stdout_logging.py`

Sources: [semantica/cli.py](), [tests/test_cli_commands.py](), [tests/cli/test_json_stdout_logging.py](), [semantica/utils/progress_tracker.py]()

---

# Page: REST API Server (semantica-server)

# REST API Server (semantica-server)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [semantica/core/orchestrator.py](semantica/core/orchestrator.py)
- [semantica/explorer/routes/ontology.py](semantica/explorer/routes/ontology.py)
- [semantica/explorer/session.py](semantica/explorer/session.py)
- [semantica/ingest/tableau_ingestor.py](semantica/ingest/tableau_ingestor.py)
- [semantica/server.py](semantica/server.py)
- [tests/core/test_build_knowledge_base_repeat.py](tests/core/test_build_knowledge_base_repeat.py)
- [tests/test_bigquery_ingestor.py](tests/test_bigquery_ingestor.py)
- [tests/test_issue_1513_slim_core.py](tests/test_issue_1513_slim_core.py)
- [tests/test_pyproject_extras.py](tests/test_pyproject_extras.py)
- [tests/test_server_build.py](tests/test_server_build.py)

</details>



## Purpose and Scope
The `semantica-server` module provides the REST API server for the Semantica framework [semantica/server.py:1-6](). Built on FastAPI, it exposes the underlying knowledge graph, reasoning engines, decision intelligence capabilities, vocabulary services, and knowledge base construction endpoints (`/build`, `/api/info`, `/health`) to external clients and the Knowledge Explorer interface [semantica/server.py:144-185](). This document details server initialization, lifespan management, CORS, WebSocket integration, graph state management via `GraphSession`, the orchestrator build workflow, and RDF/SKOS parsing utilities [semantica/server.py:40-118](), [semantica/core/orchestrator.py:38-56](), [semantica/explorer/session.py:40-68](), [semantica/explorer/routes/ontology.py:1-30]().

Sources: [semantica/server.py:1-6](), [semantica/server.py:40-118](), [semantica/server.py:144-185](), [semantica/core/orchestrator.py:38-56](), [semantica/explorer/session.py:40-68](), [semantica/explorer/routes/ontology.py:1-30]()

---

## Overview and Purpose

The server provides a unified entry point for both programmatic access and dashboard-driven visualization. It manages application lifecycles, coordinates multi-threaded graph states via `GraphSession`, handles real-time updates via WebSockets, delegates knowledge base builds to the core `Semantica` orchestrator, and implements security hardening for production deployments [semantica/server.py:40-135](), [semantica/server.py:152-160](), [semantica/explorer/session.py:40-48]().

### Key Capabilities
*   **Unified Interface**: Exposes API endpoints covering graph operations, spatial/viewport searches, knowledge base construction (`/build`), and system health [semantica/server.py:167-185]().
*   **Orchestrator Integration**: Wraps `Semantica` framework instantiation and provides thread-safe execution of knowledge base builds via `_run_build()` [semantica/server.py:152-160]().
*   **State Management**: Encapsulates the core `ContextGraph` in a thread-safe `GraphSession` state model supporting concurrent requests [semantica/explorer/session.py:40-50]().
*   **Real-time Synchronization**: Implements a mutation bridge and `ConnectionManager` to broadcast graph state changes to connected WebSocket clients [semantica/server.py:59-72]().
*   **Hybrid Delivery**: Serves JSON API responses and static frontend assets [semantica/server.py:20](), [semantica/server.py:167-185]().
*   **RDF / SKOS Parsing Utilities**: Includes safe RDF parsing and SKOS extraction utilities for vocabulary import [semantica/explorer/routes/ontology.py:1-30]().

Sources: [semantica/server.py:1-6](), [semantica/server.py:20](), [semantica/server.py:40-185](), [semantica/explorer/session.py:40-48](), [semantica/explorer/routes/ontology.py:1-30]()

---

## System Architecture & Lifespan Management

The REST API server mediates HTTP and WebSocket requests, bridging external clients to internal graph session state, orchestrator building functions, and background reasoning components.

### Diagram: Request to Code Entity Space Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        API["FastAPIApp"]
        BuildEndpoint["BuildEndpoint"]
        GraphRouter["GraphRouter"]
        WSManager["WebSocketManager"]
    end

    subgraph "CodeEntitySpace"
        API -->|Route registration| Srv["semantica/server.py::app"]
        BuildEndpoint -->|Calls framework build| SemFramework["semantica/core/orchestrator.py::Semantica"]
        GraphRouter -->|Accesses graph state| GS["semantica/explorer/session.py::GraphSession"]
        WSManager -->|Manages connections| CM["semantica/explorer/ws.py::ConnectionManager"]
        GS -->|Wraps| CG["semantica/context/context_graph.py::ContextGraph"]
    end
```
Sources: [semantica/server.py:87-118](), [semantica/server.py:152-160](), [semantica/core/orchestrator.py:38-56](), [semantica/explorer/session.py:40-48]()

### Lifespan and Initialization

The server uses a FastAPI `lifespan` async context manager to handle startup and shutdown [semantica/server.py:45-90]():

- On startup, it logs API initialization, reads environment configuration flags, and sets up core state components [semantica/server.py:48-62]().
- It initializes a `ContextGraph` instance, wraps it in a `GraphSession`, creates a `ConnectionManager` for WebSocket clients, and installs the mutation bridge [semantica/server.py:64-72]().
- On shutdown, it safely closes the graph connection if supported [semantica/server.py:87-90]().

### Diagram: Server Lifespan Lifecycle
```mermaid
sequenceDiagram
    participant FS as "semantica/server.py"
    participant LX as "lifespan"
    participant CG as "ContextGraph"
    participant GS as "GraphSession"
    participant CM as "ConnectionManager"

    LX->>FS: "On startup"
    FS->>CG: "Initialize ContextGraph"
    FS->>GS: "Wrap ContextGraph in GraphSession"
    FS->>CM: "Create WebSocket ConnectionManager"
    FS->>FS: "Attach Mutation Bridge to GraphSession"
    LX->>FS: "On shutdown"
    FS->>CG: "Close graph connection"
```
Sources: [semantica/server.py:45-90]()

---

## Authentication & Security Architecture

The server enforces access control via API keys or an explicit anonymous access flag [semantica/server.py:50-62]():

- The authentication dependencies enforce the presence and validity of the `X-API-Key` HTTP header, comparing it against the environment variable `SEMANTICA_API_KEY` [semantica/server.py:34]().
- If `SEMANTICA_ALLOW_ANONYMOUS=true`, authentication is bypassed with a warning [semantica/server.py:50-55]().
- Without either configured, protected API routes will return `503 Service Unavailable` [semantica/server.py:59-62]().

### Diagram: Authentication Flow to Code Entity Space
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ClientRequest["ClientHTTPRequest"]
        AuthMiddleware["AuthenticationCheck"]
        RouteHandler["ProtectedRouteHandler"]
    end

    subgraph "CodeEntitySpace"
        ClientRequest -->|Sends 'X-API-Key'| APIKeyHeader["semantica/explorer/dependencies.py::get_expected_api_key"]
        APIKeyHeader -->|Validated by| RequireAuth["semantica/explorer/dependencies.py::require_auth"]
        RequireAuth -->|Validates key via| ValidateAPIKey["semantica/explorer/dependencies.py::get_expected_api_key"]
        ValidateAPIKey -->|Reads| EnvVars["SEMANTICA_API_KEY / SEMANTICA_ALLOW_ANONYMOUS"]
        RequireAuth -->|Grants access to| RouteHandler
    end
```
Sources: [semantica/server.py:34](), [semantica/server.py:50-62]()

---

## Core API Endpoints & Knowledge Base Construction

The server exposes foundational routes for health checks, system info, and building knowledge bases via the orchestrator [semantica/server.py:167-185]():

- `GET /api/info`: Returns framework name, version, status, and explorer capabilities [semantica/server.py:167-177]().
- `GET /health`: Health check endpoint returning a healthy status dictionary [semantica/server.py:179-183]().
- `POST /build`: Accepts a `BuildRequest` payload containing source document paths and optional configuration dictionaries, delegates building to the thread-locked `_run_build()` helper running over the `Semantica` framework instance, and correctly serializes numpy types for JSON responses [semantica/server.py:152-185](), [tests/test_server_build.py:50-59]().

Sources: [semantica/server.py:152-185](), [tests/test_server_build.py:50-59]()

---

## GraphSession State Model

`GraphSession` is the central in-memory model managing the `ContextGraph` instance and related analytics, annotations, and caching [semantica/explorer/session.py:40-68]():

- Holds a `ContextGraph` instance as the canonical knowledge graph representation [semantica/explorer/session.py:48]().
- Uses a `threading.RLock` to guard concurrent read/write operations [semantica/explorer/session.py:50]().
- Maintains annotation storage for UI metadata and user edits [semantica/explorer/session.py:53]().
- Holds a search index for keyword-based graph node lookup [semantica/explorer/session.py:51]().
- Tracks a graph revision counter that increments on mutations to invalidate cached analytics or embeddings [semantica/explorer/session.py:65]().
- Encapsulates provenance management for W3C PROV-O lineage and integrity verification [semantica/explorer/session.py:191-198]().

| Property / Attribute       | Type                       | Description                                  | Source                              |
|---------------------------|----------------------------|----------------------------------------------|-----------------------------------|
| `graph`                   | `ContextGraph`             | The core knowledge graph instance           | [semantica/explorer/session.py:48]()  |
| `_lock`                   | `threading.RLock`          | Reentrant lock for thread safety             | [semantica/explorer/session.py:50]()  |
| `annotations`             | `Dict[str, Dict]`          | UI metadata and user note storage             | [semantica/explorer/session.py:53]()  |
| `_search_index`            | `GraphSearchIndex`         | Search index over graph nodes                 | [semantica/explorer/session.py:51]()  |
| `_graph_revision`          | `int`                      | Monotonic counter for graph state changes    | [semantica/explorer/session.py:65]() |
| `provenance_manager`       | `ProvenanceManager`        | Provenance and change management helper       | [semantica/explorer/session.py:191-198]() |

Sources: [semantica/explorer/session.py:40-68](), [semantica/explorer/session.py:191-198]()

---

## Real-time WebSockets & Mutation Bridge

To enable live update broadcasting to connected clients (e.g., Knowledge Explorer frontends), the server manages WebSocket connections through:

- A `ConnectionManager` that tracks active WebSocket clients and facilitates broadcast messaging [semantica/server.py:33](), [semantica/server.py:67]().
- A mutation bridge installed on app startup attaches callbacks to `GraphSession` mutations; on any graph change, these callbacks are invoked to publish update events through the `ConnectionManager` [semantica/server.py:71]().

### Diagram: Mutation Event Flow for Real-time Sync

```mermaid
sequenceDiagram
    participant Client as "APIClient"
    participant Server as "semantica/server.py"
    participant Session as "GraphSession"
    participant Graph as "ContextGraph"
    participant CM as "ConnectionManager"
    participant UI as "ExplorerFrontend"

    Client->>Server: "POST /api/import"
    Server->>Session: "add_nodes_and_edges"
    Session->>Graph: "Mutate graph state"
    Graph->>Server: "Mutation callback fired"
    Server->>CM: "Broadcast update to WebSocket clients"
    CM-->>UI: "WebSocket message received"
    Server-->>Client: "Respond with import confirmation"
```
Sources: [semantica/server.py:33](), [semantica/server.py:67-71](), [semantica/explorer/session.py:40-48]()

---

## RDF and SKOS Parsing Utilities

The explorer includes utilities to safely parse RDF and SKOS vocabularies from `.ttl` (Turtle), `.rdf`, and XML formats, converting them into flat node and edge dictionaries compatible with ingestion into the `ContextGraph` [semantica/explorer/routes/ontology.py:1-30]().

### XXE Mitigation and Safe Parsing

- Safe parsing guards XML-based RDF parsing by requiring secure configurations to avoid XML External Entity (XXE) vulnerabilities [semantica/explorer/routes/ontology.py:1-30]().
- Unsupported or malformed payloads abort with explicit error responses [semantica/explorer/routes/ontology.py:1-30]().

Sources: [semantica/explorer/routes/ontology.py:1-30]()

### SKOS Extraction Logic

- Vocabulary and ontology file import parses structured nodes and metadata into entity representations [semantica/explorer/routes/ontology.py:1-30]().
- Structural relationships (`skos:broader`, `skos:narrower`, `skos:related`, etc.) are converted into graph edges [semantica/explorer/routes/ontology.py:1-30]().
- The output format is validated and structured into node and edge collections compatible with `ContextGraph` ingestion APIs [semantica/explorer/routes/ontology.py:1-30]().

Sources: [semantica/explorer/routes/ontology.py:1-30]()

---

## Security, CORS & Error Handling

The server adopts several measures to harden security and interoperability:

- **CORS Configuration**: Controlled via environment variables (`SEMANTICA_CORS_ORIGINS`), defaulting to standard local development origins [semantica/server.py:100-118]().
- **Security Headers Middleware**: `_SecurityHeadersMiddleware` injects headers like `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `X-XSS-Protection`, `Referrer-Policy`, and `Permissions-Policy` [semantica/server.py:125-140]().
- **Global Exception Handler**: Unhandled exceptions are logged server-side and produce `500 Internal Server Error` JSON responses; `HTTPException` instances pass through transparently [semantica/server.py:144-150]().

Sources: [semantica/server.py:100-150]()

---

# Summary

The `semantica-server` REST API serves as a robust, secure, and scalable interface to the Semantica platform. It coordinates graph construction via the orchestrator, manages graph state and lifecycle, secures access with strong authentication controls, supports real-time updates via WebSockets, and provides utilities for importing and processing semantic graph data.

Sources: [semantica/server.py:1-185](), [semantica/core/orchestrator.py:38-56](), [semantica/explorer/session.py:40-68](), [semantica/explorer/routes/ontology.py:1-30]()

---

# Page: Knowledge Explorer (semantica-explorer)

# Knowledge Explorer (semantica-explorer)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [explorer/README.md](explorer/README.md)
- [semantica/explorer/routes/ontology.py](semantica/explorer/routes/ontology.py)
- [semantica/explorer/session.py](semantica/explorer/session.py)
- [semantica/ingest/tableau_ingestor.py](semantica/ingest/tableau_ingestor.py)
- [tests/test_bigquery_ingestor.py](tests/test_bigquery_ingestor.py)
- [tests/test_issue_1513_slim_core.py](tests/test_issue_1513_slim_core.py)
- [tests/test_pyproject_extras.py](tests/test_pyproject_extras.py)

</details>





The Knowledge Explorer (`semantica-explorer`) provides a browser-based interactive dashboard for the Semantica platform, enabling visual navigation, graph exploration, analytics, decision tracking, ontology editing, and provenance lineage inspection. For full technical details, refer to the child pages: [Explorer Backend API & Routes](#5.3.1) and [Explorer Frontend Workspaces (React + Sigma.js)](#5.3.2).

---

## 1. Purpose & Overview

The Knowledge Explorer (`semantica-explorer`) serves as the visual interface for managing and querying semantically enriched knowledge graphs without requiring direct code execution after launch [docs/reference/explorer.md:7-13]().

The architecture is split into two tiers:
- A **FastAPI backend** instantiated via `create_app()` [semantica/explorer/app.py:60-125]() managing `GraphSession` state [semantica/explorer/session.py:40-69](), provenance tracking (`ProvenanceManager`) [semantica/explorer/session.py:191-198](), enrichment reasoning, and REST routing for graph, analytics, decisions, ontology, and provenance modules.
- A **React 19 frontend SPA** built with Vite and Sigma.js [explorer/README.md:3](), rendering high-performance WebGL graph visualizations and organizing tools into domain-specific workspaces.

For comprehensive technical specifications, see the child pages:
- [Explorer Backend API & Routes](#5.3.1) — Detailed backend FastAPI app, `create_app()`, `GraphSession`, dependencies, schemas, WebSockets, and all route modules (ontology, SPARQL, provenance, decisions, auth).
- [Explorer Frontend Workspaces (React + Sigma.js)](#5.3.2) — React 19 + Sigma.js frontend workspaces (`GraphWorkspace`, `OntologyWorkspace`, `DecisionWorkspace`, `LineageWorkspace`, `SparqlWorkspace`, `DiffMergeWorkspace`), state stores, Vite build, and tests.

Title: Knowledge Explorer High-Level Architecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["UserBrowserOrAPIClient"]
    end

    subgraph "CodeEntitySpace"
        App["create_app() [semantica/explorer/app.py:60-125]"]
        Router["APIRouterModules [semantica/explorer/app.py:151-167]"]
        Sess["GraphSession [semantica/explorer/session.py:40-69]"]
        WS["ConnectionManager [semantica/explorer/app.py:117]"]
        Bridge["install_mutation_bridge [semantica/explorer/app.py:121]"]
    end

    subgraph "CoreEngineSpace"
        CG["ContextGraph [semantica/context/context_graph.py]"]
        Prov["ProvenanceManager [semantica/explorer/session.py:191-198]"]
    end

    User -->|"HTTP/JSON"| App
    App --> Router
    Router --> Sess
    App --> WS
    Bridge -->|"Broadcast"| WS
    WS -->|"GraphUpdates"| User
    Sess --> CG
    Sess --> Prov
```
Sources: [semantica/explorer/app.py:60-125](), [semantica/explorer/session.py:40-69](), [semantica/explorer/session.py:191-198](), [docs/reference/explorer.md:7-13](), [explorer/README.md:3]()

---

## 2. Backend Architecture & Session Management

The FastAPI backend server is configured and launched via the `create_app()` factory in `semantica/explorer/app.py` [semantica/explorer/app.py:60-125](). It provisions:
- CORS middleware with support for custom allowed origins and credentials [semantica/explorer/app.py:139-146]().
- Exception handlers for `KeyError`, `ValueError`, and general HTTP exceptions [semantica/explorer/app.py:151-167]().
- ASGI lifespan context managing event loops, `ConnectionManager` for WebSockets, active `GraphSession`, and the Markdown resource registry [semantica/explorer/app.py:99-122]().
- A mutation bridge that broadcasts graph updates to connected clients in real-time [semantica/explorer/app.py:121]().

At the core of session management is `GraphSession` [semantica/explorer/session.py:40-69](), which wraps a `ContextGraph` instance [semantica/explorer/session.py:43-48](), handles thread-safe locking [semantica/explorer/session.py:50](), maintains indexed search capabilities [semantica/explorer/session.py:51](), and lazily initializes analytical calculators (centrality, community detection, connectivity, path finding, embeddings, similarity, link prediction, and validation) [semantica/explorer/session.py:55-68]().

For details on the backend API, routes, and dependency models, see [Explorer Backend API & Routes](#5.3.1).

Sources: [semantica/explorer/app.py:60-125](), [semantica/explorer/session.py:40-69](), [semantica/explorer/session.py:191-198](), [semantica/explorer/app.py:139-167]()

---

## 3. Frontend Workspaces & Visualization

The frontend is a React 19 application utilizing Sigma.js for WebGL-accelerated graph rendering [explorer/README.md:3](). It structures functionality across dedicated interactive workspaces:
- **GraphWorkspace:** ForceAtlas2 layout canvas with real-time node/edge inspection, ego-network filtering, and structural path visualization [explorer/README.md:136]().
- **OntologyWorkspace:** SKOS vocabulary management, SHACL shape generation/validation, ontology alignment, and health monitoring [docs/reference/explorer.md:146-150]().
- **DecisionWorkspace:** Audit trails, causal chain inspection, precedent lookup, and compliance rule verification [explorer/README.md:138]().
- **LineageWorkspace & SparqlWorkspace:** W3C PROV-O provenance graphing and SPARQL query execution [explorer/README.md:142-143]().
- **DiffMergeWorkspace:** Graph differencing and conflict resolution workflows [explorer/README.md:3]().

For complete technical documentation on the frontend components, Zustand stores, Graphology integration, and Vite build pipeline, see [Explorer Frontend Workspaces (React + Sigma.js)](#5.3.2).

Title: Frontend Workspaces and REST Integration
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UI_Graph["GraphWorkspaceUI"]
        UI_Onto["OntologyWorkspaceUI"]
        UI_Dec["DecisionWorkspaceUI"]
    end

    subgraph "CodeEntitySpace"
        GW["GraphWorkspace.tsx"]
        GIS["GraphInspectorPanel.tsx"]
        OW["OntologyWorkspace"]
        DW["DecisionWorkspace"]
    end

    subgraph "RESTApiSpace"
        API_Graph["list_nodes [semantica/explorer/routes/graph.py:101-128]"]
        API_Onto["OntologyRouter"]
        API_Dec["DecisionRouter"]
    end

    UI_Graph --> GW
    GW --> GIS
    GW --> API_Graph

    UI_Onto --> OW
    OW --> API_Onto

    UI_Dec --> DW
    DW --> API_Dec
```
Sources: [semantica/explorer/routes/graph.py:101-128](), [explorer/README.md:3]()

---

## 4. Linking the Worlds: Natural Language Space to Code Entities

The Knowledge Explorer bridges natural language user interactions with the underlying Semantica Python codebase.

### Backend Request Execution Pipeline

User requests enter the application through FastAPI route handlers defined in `semantica/explorer/routes/`, executing operations against the singleton `GraphSession` [semantica/explorer/session.py:40-69]() and `ContextGraph` [semantica/context/context_graph.py]().

Title: Backend Request Handling Pipeline
```mermaid
graph LR
  Client["UserBrowserOrAPIClient"]
  createApp["create_app() [semantica/explorer/app.py:60-125]"]

  apiGraph["list_nodes [semantica/explorer/routes/graph.py:101-128]"]
  apiDecisions["DecisionRoutes [semantica/explorer/routes/decisions.py]"]
  apiProvenance["ProvenanceRoutes [semantica/explorer/routes/provenance.py]"]
  apiEnrich["EnrichmentRoutes [semantica/explorer/routes/enrich.py]"]
  apiExportImport["ExportImportRoutes [semantica/explorer/routes/export_import.py]"]
  apiTemporal["TemporalRoutes [semantica/explorer/routes/temporal.py]"]
  apiAnalytics["AnalyticsRoutes [semantica/explorer/routes/analytics.py]"]
  apiAnnotations["AnnotationsRoutes [semantica/explorer/routes/annotations.py]"]

  graphSession["GraphSession [semantica/explorer/session.py:40-69]"]
  contextGraph["ContextGraph [semantica/context/context_graph.py]"]

  Client --> createApp
  createApp --> apiGraph
  createApp --> apiDecisions
  createApp --> apiProvenance
  createApp --> apiEnrich
  createApp --> apiExportImport
  createApp --> apiTemporal
  createApp --> apiAnalytics
  createApp --> apiAnnotations

  apiGraph --> graphSession
  apiDecisions --> graphSession
  apiProvenance --> graphSession
  apiEnrich --> graphSession
  apiExportImport --> graphSession
  apiTemporal --> graphSession
  apiAnalytics --> graphSession
  apiAnnotations --> graphSession

  graphSession --> contextGraph
```
Sources: [semantica/explorer/app.py:60-125](), [semantica/explorer/session.py:40-69](), [semantica/explorer/routes/graph.py:101-128](), [semantica/explorer/routes/decisions.py](), [semantica/explorer/routes/provenance.py](), [semantica/explorer/routes/enrich.py](), [semantica/explorer/routes/export_import.py](), [semantica/explorer/routes/temporal.py](), [semantica/explorer/routes/analytics.py](), [semantica/explorer/routes/annotations.py]()

### Frontend Workspace to Backend API Mapping

Workspace UI components in the React frontend invoke REST and WebSocket APIs corresponding to specific backend controllers and session methods.

Title: Frontend Workspace to Backend API Mapping
```mermaid
graph LR
  GraphWorkspace["GraphWorkspaceUI"]
  OntologyWorkspace["OntologyWorkspaceUI"]
  DecisionWorkspace["DecisionWorkspaceUI"]
  LineageWorkspace["LineageWorkspaceUI"]
  SparqlWorkspace["SparqlWorkspaceUI"]

  API_Graph["list_nodes [semantica/explorer/routes/graph.py:101-128]"]
  API_Ontology["OntologyRouter"]
  API_Decision["DecisionRouter"]
  API_Provenance["ProvenanceRouter [semantica/explorer/routes/provenance.py]"]
  API_Sparql["SparqlRouter"]

  GraphWorkspace --> API_Graph
  OntologyWorkspace --> API_Ontology
  DecisionWorkspace --> API_Decision
  LineageWorkspace --> API_Provenance
  SparqlWorkspace --> API_Sparql
```
Sources: [semantica/explorer/routes/graph.py:101-128](), [semantica/explorer/routes/provenance.py]()

---

## 5. Child Pages

- **[Explorer Backend API & Routes](#5.3.1):** Detailed coverage of `create_app()`, `GraphSession`, dependencies, request/response schemas, WebSocket connection management, and route modules including ontology (SHACL Studio, SSRF pinning), SPARQL, provenance, and authentication.
- **[Explorer Frontend Workspaces (React + Sigma.js)](#5.3.2):** In-depth architecture of the React 19 + Sigma.js frontend, covering individual workspaces (`GraphWorkspace`, `OntologyWorkspace`, `DecisionWorkspace`, `LineageWorkspace`, `SparqlWorkspace`, `DiffMergeWorkspace`), state management stores, Vite build system, and test suites.

Sources: [semantica/explorer/app.py:60-125](), [semantica/explorer/session.py:40-69]()

---

# Page: Explorer Backend API & Routes

# Explorer Backend API & Routes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [semantica/explorer/app.py](semantica/explorer/app.py)
- [semantica/explorer/routes/ontology.py](semantica/explorer/routes/ontology.py)
- [semantica/explorer/session.py](semantica/explorer/session.py)
- [semantica/ingest/public_api_ingestor.py](semantica/ingest/public_api_ingestor.py)
- [semantica/ingest/tableau_ingestor.py](semantica/ingest/tableau_ingestor.py)
- [semantica/provenance/__init__.py](semantica/provenance/__init__.py)
- [tests/context/test_soft_floor_node_embeddings.py](tests/context/test_soft_floor_node_embeddings.py)
- [tests/explorer/test_rdf_parser.py](tests/explorer/test_rdf_parser.py)
- [tests/ingest/test_public_api_ingestor.py](tests/ingest/test_public_api_ingestor.py)
- [tests/provenance/test_manager.py](tests/provenance/test_manager.py)
- [tests/test_bigquery_ingestor.py](tests/test_bigquery_ingestor.py)
- [tests/test_issue_1513_slim_core.py](tests/test_issue_1513_slim_core.py)
- [tests/test_pyproject_extras.py](tests/test_pyproject_extras.py)
- [tests/test_security_regression_pr2.py](tests/test_security_regression_pr2.py)

</details>



## Purpose and Scope
This page documents the Semantica Knowledge Explorer backend API, detailing its comprehensive FastAPI implementation. It covers the primary application factory method `create_app()`, the thread-safe session wrapper `GraphSession`, request-scoped FastAPI dependencies for handling authentication and resource injection, core Pydantic data schemas, real-time WebSocket communication infrastructure, and all backend route modules. These modules include ontology management (SHACL Studio with SSRF/DNS pinning defenses and alignment), read-only SPARQL querying, audit provenance, authentication controls, enrichment pipelines, and temporal graph analytics.

Sources: [semantica/explorer/app.py:62-131](), [semantica/explorer/session.py:40-208]()

---

## 1. Application Factory: `create_app()`

The Explorer backend instance is constructed via the asynchronous factory function `create_app()` in `semantica/explorer/app.py` [semantica/explorer/app.py:62-131]().

### Key Responsibilities
- Reads environment settings through `_read_explorer_settings()`, extracting CORS allowed origins, FalkorDB connection parameters, and provenance SQLite database paths [semantica/explorer/app.py:37-57]().
- Instantiates or accepts an existing `GraphSession` instance wrapping the live `ContextGraph` [semantica/explorer/app.py:87-93](), [semantica/context/context_graph]().
- Integrates optional `AgentMemory` instances to support the memory workspace [semantica/explorer/app.py:63-73]().
- Configures FastAPI metadata, lifespan context managers, and exception handlers for standard python exceptions (`KeyError`, `ValueError`, `HTTPException`) [semantica/explorer/app.py:148-167]().
- Initializes application state components including the WebSocket connection manager (`ConnectionManager`), markdown resource registry (`MarkdownResourceRegistry`), and mutation bridge (`install_mutation_bridge`) [semantica/explorer/app.py:116-121]().

```mermaid
graph TD
    A["create_app"] --> B["_read_explorer_settings"]
    B --> C["GraphSession"]
    C --> D["MarkdownResourceRegistry"]
    D --> E["FastAPI"]
    E --> F["CORSMiddleware"]
    E --> G["LifespanContext"]
    G --> H["app_state_session"]
    G --> I["app_state_ws_manager"]
    G --> J["install_mutation_bridge"]
    E --> K["RouterRegistration"]
```
Sources: [semantica/explorer/app.py:26-167]()

### Configuration Environment Variables
- `ALLOWED_ORIGINS` / `EXPLORER_CORS_ORIGINS`: Allowed origins list for cross-origin resource sharing [semantica/explorer/app.py:38-42]().
- `FALKORDB_HOST` / `FALKORDB_PORT`: Target FalkorDB server parameters [semantica/explorer/app.py:54-55]().
- `SEMANTICA_API_KEY`: Expected API token for authentication [semantica/explorer/app.py:108-109]().
- `SEMANTICA_ALLOW_ANONYMOUS`: Flag enabling unauthenticated access when set to `true` [semantica/explorer/app.py:102-107]().

Sources: [semantica/explorer/app.py:26-158]()

---

## 2. Session Management: `GraphSession`

`GraphSession`, implemented in `semantica/explorer/session.py`, provides a thread-safe wrapper around a loaded `ContextGraph` [semantica/explorer/session.py:40-52](). It uses a reentrant lock (`threading.RLock()`) to coordinate concurrent operations across async route handlers.

### Core Components & Lazy Analytics
- **Graph & Search Index**: Stores the core `ContextGraph` instance alongside a `GraphSearchIndex` for performant text and attribute searches [semantica/explorer/session.py:48-51]().
- **Analytics Subsystems**: Lazily loads graph analysis engines:
  - `CentralityCalculator` for PageRank and degree analysis [semantica/explorer/session.py:135-139]().
  - `CommunityDetector` for graph partitioning [semantica/explorer/session.py:141-146]().
  - `ConnectivityAnalyzer`, `PathFinder`, `NodeEmbedder`, `SimilarityCalculator`, and `LinkPredictor` [semantica/explorer/session.py:149-182]().
  - `GraphValidator` for structural consistency checks [semantica/explorer/session.py:194-198]().
- **Provenance Integration**: Manages lineage tracking via `ProvenanceManager` [semantica/explorer/session.py:200-208]().

```mermaid
graph TD
    GS["GraphSession"]
    CG["ContextGraph"]
    SI["GraphSearchIndex"]
    PM["ProvenanceManager"]
    CC["CentralityCalculator"]
    CD["CommunityDetector"]
    CA["ConnectivityAnalyzer"]
    PF["PathFinder"]
    NE["NodeEmbedder"]
    SC["SimilarityCalculator"]
    LP["LinkPredictor"]
    GV["GraphValidator"]

    GS --> CG
    GS --> SI
    GS --> PM
    GS --> CC
    GS --> CD
    GS --> CA
    GS --> PF
    GS --> NE
    GS --> SC
    GS --> LP
    GS --> GV
```
Sources: [semantica/explorer/session.py:40-208]()

---

## 3. Dependencies, Authentication & Security

- **Session Injection**: `get_session()` provides request-scoped access to the active `GraphSession` [semantica/explorer/dependencies.py]().
- **Authentication**: `require_auth()` validates incoming `X-API-Key` or `Authorization` headers against `SEMANTICA_API_KEY`, unless bypassed by `SEMANTICA_ALLOW_ANONYMOUS=true` [semantica/explorer/app.py:102-116](), [semantica/explorer/dependencies.py]().
- **SSRF Defenses**: Ontology loading utilities validate target URLs and IP addresses to prevent local network scanning and DNS rebinding attacks [semantica/explorer/routes/ontology.py:5-14]().
- **Payload & Size Limits**: Import files are capped at `50 MB` (`_IMPORT_MAX_BYTES`) [semantica/explorer/routes/export_import.py:21-21](), and SHACL validation payloads are restricted by byte and triple constraints [semantica/explorer/routes/ontology.py:136-141]().
- **Header Injection Mitigations**: Filenames for provenance downloads are sanitized via `_safe_content_disposition_filename()` to neutralize CRLF injection vectors [semantica/explorer/routes/provenance.py:31-40]().

Sources: [semantica/explorer/dependencies.py](), [semantica/explorer/routes/ontology.py:5-14](), [semantica/explorer/routes/export_import.py:21-84](), [semantica/explorer/routes/provenance.py:31-40]()

---

## 4. Shared Schemas (Pydantic)

Data contracts for request validation and response serialization are defined in `semantica/explorer/schemas.py` [semantica/explorer/schemas.py:1-222]().

| Schema Name | Description |
| :--- | :--- |
| `NodeResponse` | Knowledge graph node representation with ID, type, content, properties, and valid time ranges [semantica/explorer/schemas.py:11-18](). |
| `EdgeResponse` | Directed graph edge with weight, family ID, type, and temporal attributes [semantica/explorer/schemas.py:20-30](). |
| `NodeListResponse` | Paginated collection of nodes containing cursors and totals [semantica/explorer/schemas.py:32-38](). |
| `DecisionResponse` | Decision entity schema with epoch-to-ISO8601 timestamp normalization [semantica/explorer/schemas.py:132-171](). |
| `EnrichExtractRequest` | Text extraction payload with strict maximum character length [semantica/explorer/schemas.py:196-200](). |
| `LinkPredictionRequest` | Parameters for missing link estimation queries [semantica/explorer/schemas.py:207-212](). |

Sources: [semantica/explorer/schemas.py:1-222]()

---

## 5. Real-Time WebSocket Infrastructure

Real-time notification of graph mutations is handled via WebSockets (`ConnectionManager`) and installed through `install_graph_updates_websocket()` in `semantica/explorer/ws.py` [semantica/explorer/ws.py:1-134](). It broadcasts node and edge changes instantly to connected clients without requiring polling loops [semantica/explorer/app.py:23-23]().

Sources: [semantica/explorer/ws.py:1-134](), [semantica/explorer/app.py:23-23]()

---

## 6. Core API Route Modules

### 6.1 Graph Routes (`graph.py`)
- Prefix: `/api/graph` [semantica/explorer/routes/graph.py:35-35]()
- Endpoints provide node and edge search, cursor pagination (`paginate_nodes()`, `paginate_edges()`), exact lookups, neighborhood expansion, and BFS/Dijkstra pathfinding enriched with distance banding and bottleneck detection [semantica/explorer/routes/graph.py:102-208]().

Sources: [semantica/explorer/routes/graph.py:1-645]()

### 6.2 Decisions and Reasoning (`decisions.py`)
- Manages decision record persistence, scenario tracking, outcome logging, and causal chain analysis [semantica/explorer/routes/decisions.py]().

Sources: [semantica/explorer/routes/decisions.py]()

### 6.3 Temporal Analytics (`temporal.py`)
- Prefix: `/api/temporal` [semantica/explorer/routes/temporal.py:25-25]()
- Exposes historical graph snapshots, temporal diff computations (`TemporalDiffResponse`), and pattern detection over time ranges [semantica/explorer/routes/temporal.py:1-183](), [semantica/explorer/schemas.py:185-190]().

Sources: [semantica/explorer/routes/temporal.py:1-183]()

### 6.4 Enrichment & Reasoning (`enrich.py`)
- Prefix: `/api/enrich` [semantica/explorer/routes/enrich.py:28-28]()
- Implements semantic extraction, link prediction (`predict_links`), node deduplication, and fallback Datalog rule reasoning [semantica/explorer/routes/enrich.py:32-188](). Bounded by strict node/edge caps (`_LINK_PREDICTION_MAX_NODES = 10_000`) for resource protection [semantica/explorer/routes/enrich.py:45-46]().

Sources: [semantica/explorer/routes/enrich.py:1-438]()

### 6.5 Analytics (`analytics.py`)
- Computes graph-wide network metrics, centrality scores, and connectivity analyses.

Sources: [semantica/explorer/routes/analytics.py]()

### 6.6 Annotations (`annotations.py`)
- Attaches custom metadata, comments, and tags to graph elements.

Sources: [semantica/explorer/routes/annotations.py]()

### 6.7 Export & Import (`export_import.py`)
- Handles CSV and JSON dataset imports up to `50 MB`, sanitized against header injection attacks (`_sanitize_import_node_id`) [semantica/explorer/routes/export_import.py:21-51](), alongside structured export endpoints.

Sources: [semantica/explorer/routes/export_import.py:1-430]()

### 6.8 Ontology Hub: SHACL Studio & SSRF Pinning (`ontology.py`)
- Prefix: `/api/ontology` [semantica/explorer/routes/ontology.py:33-33]()
- Core features include ontology registry browsing, format autodetection, SSRF IP-pinning checks, and SHACL constraint validation restricted by concurrency semaphores (`_MAX_SHACL_CONCURRENCY = 4`), timeouts (`15.0s`), and size caps (`256 KB`) [semantica/explorer/routes/ontology.py:5-168]().

```mermaid
graph TD
    REQ["LoadOntologyURLorUpload"]
    ROUTE["POST_api_ontology_load"]
    SSRF["SSRFIGuard"]
    PARSE["_safe_parse_rdf"]
    SESSION["GraphSession"]
    SHACL["SHACLValidationEngine"]

    REQ --> ROUTE
    ROUTE --> SSRF
    SSRF --> PARSE
    PARSE --> SESSION
    SESSION --> SHACL
```
Sources: [semantica/explorer/routes/ontology.py:1-213]()

### 6.9 Provenance & Audit Lineage (`provenance.py`)
- Prefix: `/api/provenance` [semantica/explorer/routes/provenance.py:21-21]()
- Serves lineage graphs and audit reports, classifying entities into swimlane groups (`Entity`, `Agent`, `Activity`) via `_classify_prov()` and sanitizing export filenames [semantica/explorer/routes/provenance.py:31-51]().

Sources: [semantica/explorer/routes/provenance.py:1-363]()

### 6.10 SPARQL Read-Only Query Engine (`sparql.py`)
- Prefix: `/api/sparql` [semantica/explorer/routes/sparql.py:31-31]()
- Implements an in-memory `rdflib` SPARQL query engine enforcing strict read-only semantics (`_ALLOWED_QUERY_TYPES`, `_FORBIDDEN_KEYWORDS`), stripping comments and prefix declarations, and capping graph size to prevent memory exhaustion [semantica/explorer/routes/sparql.py:33-140]().

Sources: [semantica/explorer/routes/sparql.py:1-310]()

### 6.11 Vocabulary & SKOS Management (`vocabulary.py`)
- Provides SKOS concept scheme management, hierarchy browsing, and vocabulary alignment tools.

Sources: [semantica/explorer/routes/vocabulary.py]()

---

## 7. Natural Language & User Interactions Mapped to Backend Code Entities

```mermaid
graph TD
    User["UserInteraction"]
    TextInput["SemanticExtractionInput"]
    OntologyLoad["OntologyLoadRequest"]
    GraphQuery["GraphQueryAction"]
    SPARQLQuery["SPARQLQueryExecution"]
    ProvenanceView["ProvenanceLineageRequest"]
    LiveUpdates["WebSocketRealtimeFeed"]
    DecisionMgmt["DecisionIntelligenceRequest"]

    subgraph CodeEntitySpace["Explorer Backend Code Entities"]
        CG["ContextGraph"]
        GS["GraphSession"]
        API_APP["create_app"]
        DEP["require_auth"]
        SCHEMAS["PydanticSchemas"]
        WS["ConnectionManager"]
        ONT["ontology_router"]
        GRAPH["graph_router"]
        SPARQL["sparql_router"]
        PROV["provenance_router"]
        ENRICH["enrich_router"]
        DECISIONS["decisions_router"]
        TEMPORAL["temporal_router"]

        User --> TextInput
        User --> OntologyLoad
        User --> GraphQuery
        User --> SPARQLQuery
        User --> ProvenanceView
        User --> LiveUpdates
        User --> DecisionMgmt

        TextInput --> ENRICH
        OntologyLoad --> ONT
        GraphQuery --> GRAPH
        SPARQLQuery --> SPARQL
        ProvenanceView --> PROV
        LiveUpdates --> WS
        DecisionMgmt --> DECISIONS

        ONT --> GS
        GRAPH --> GS
        SPARQL --> GS
        PROV --> GS
        ENRICH --> GS
        DECISIONS --> GS
        TEMPORAL --> GS

        GS --> CG
        API_APP --> WS
        API_APP --> DEP
    end
```
Sources: [semantica/explorer/app.py:1-167](), [semantica/explorer/session.py:1-208](), [semantica/explorer/routes/ontology.py:1-213](), [semantica/explorer/routes/graph.py:1-35](), [semantica/explorer/routes/sparql.py:1-31](), [semantica/explorer/routes/provenance.py:1-21]()

---

## 8. Advanced Power-User Workflows & Code Entity Mapping

```mermaid
graph TD
    PowerUser["PowerUserOperation"]
    BatchImport["MultipartFileUpload"]
    SHACLValidate["SHACLValidationStudio"]
    LinkPredict["LinkPredictionQuery"]
    TemporalDiff["TemporalSnapshotDiff"]

    subgraph PowerUserCodeSpace["Advanced Router & Session Code Entities"]
        IMPORT_ROUTE["export_import_router"]
        ONT_ROUTE["ontology_router"]
        ENRICH_ROUTE["enrich_router"]
        TEMP_ROUTE["temporal_router"]
        GS_SESSION["GraphSession"]
        PROV_MGR["ProvenanceManager"]

        PowerUser --> BatchImport
        PowerUser --> SHACLValidate
        PowerUser --> LinkPredict
        PowerUser --> TemporalDiff

        BatchImport --> IMPORT_ROUTE
        SHACLValidate --> ONT_ROUTE
        LinkPredict --> ENRICH_ROUTE
        TemporalDiff --> TEMP_ROUTE

        IMPORT_ROUTE --> GS_SESSION
        ONT_ROUTE --> GS_SESSION
        ENRICH_ROUTE --> GS_SESSION
        TEMP_ROUTE --> GS_SESSION
        GS_SESSION --> PROV_MGR
    end
```
Sources: [semantica/explorer/routes/export_import.py:1-65](), [semantica/explorer/routes/ontology.py:133-168](), [semantica/explorer/routes/enrich.py:32-48](), [semantica/explorer/routes/temporal.py:1-183](), [semantica/explorer/session.py:40-198]()

---

## Conclusion
The Semantica Explorer Backend API provides a robust, secure FastAPI application exposing the full knowledge graph and intelligence capabilities. Through the `create_app()` factory, thread-safe `GraphSession`, modular routers, and robust security guardrails (SSRF, SHACL bounds, SPARQL query filtering), the backend delivers a reliable foundation for interactive knowledge exploration.

Sources: [semantica/explorer/app.py:62-131](), [semantica/explorer/session.py:40-208]()

---

# Page: Explorer Frontend Workspaces (React + Sigma.js)

# Explorer Frontend Workspaces (React + Sigma.js)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/requirements/uv-tool.in](.github/requirements/uv-tool.in)
- [.github/requirements/uv-tool.txt](.github/requirements/uv-tool.txt)
- [explorer/README.md](explorer/README.md)
- [explorer/package-lock.json](explorer/package-lock.json)
- [explorer/package.json](explorer/package.json)

</details>



## Purpose and Scope
This document provides full technical documentation for the React 19 and Sigma.js frontend application powering the Semantica Knowledge Explorer (`explorer/`). It details the component architecture, graph rendering engine, specialized workspaces (`GraphWorkspace`, `OntologyWorkspace`, `DecisionWorkspace`, `LineageWorkspace`, `SparqlWorkspace`, `DiffMergeWorkspace`), state management stores, Vite build system, and test suite infrastructure.

Sources: `[explorer/package.json:1-67]`, `[explorer/README.md:1-50]`

---

## Frontend Architecture & Core Technology Stack
The Semantica Explorer frontend is implemented as a React 19 single-page application built with TypeScript. It relies heavily on:

- **React 19** for UI component rendering (`[explorer/package.json:23-25]()`).
- **Sigma.js v3** for high-performance WebGL graph visualization (`[explorer/package.json:29]()`).
- **Graphology** for in-memory graph data structures and analytics (`[explorer/package.json:16-20]()`).
- **TanStack React Query** for server state data fetching and caching (`[explorer/package.json:14]()`).
- **Lucide React** for UI iconography (`[explorer/package.json:28]()`).
- **Vite** as the build system for rapid development and optimized production bundling (`[explorer/package.json:52-59]()`).

The workspace architecture consists of multiple independent workspaces, each implementing a distinct domain of functionality, rendering and interacting with specialized views of the knowledge graph and ontology.

Title: Natural Language Space to Code Entity Space: Explorer Architecture
```mermaid
graph TD
  subgraph "NaturalLanguageSpace:UserDomains"
    NL_SHELL["ApplicationShellAndTabs"]
    NL_GRAPH["InteractiveGraphExplorer"]
    NL_ONTO["OntologyAndVocabularyStudio"]
    NL_DECISION["DecisionIntelligence"]
    NL_LINEAGE["DataLineage"]
    NL_SPARQL["SparqlQueryEditor"]
    NL_DIFFMERGE["DiffAndMerge"]
    NL_MANAGE["KgOverviewAndManagement"]
  end

  subgraph "CodeEntitySpace:FrontendModules"
    NL_SHELL --> CE_TABS["ExploreWorkspaceTabs.tsx"]
    CE_TABS --> CE_GW["GraphWorkspace.tsx"]
    CE_TABS --> CE_OM["OntologyManager.tsx"]
    CE_TABS --> CE_DW["DecisionWorkspace.tsx"]
    CE_TABS --> CE_LW["LineageDiagram.tsx"]
    CE_TABS --> CE_SW["SparqlWorkspace.tsx"]
    CE_TABS --> CE_DMW["DiffMergeWorkspace.tsx"]
    CE_TABS --> CE_KGO["KGOverviewTab.tsx"]

    CE_GW --> CE_GC["GraphCanvas.tsx"]
    CE_GW --> CE_MC["MarkdownContentViewer.tsx"]
    CE_GW --> CE_GIP["GraphInspectorPanel.tsx"]
    CE_GC --> CE_SS["graphSceneState.ts"]
    CE_GC --> CE_GS["graphStore.ts"]

    CE_OM --> CE_AT["AlignmentsTab.tsx"]
    CE_OM --> CE_SKS["SKOSVocabularyManager.tsx"]
    CE_OM --> CE_SHACL["ShaclStudio.tsx"]
  end
```

Sources: `[explorer/package.json:1-67]`, `[explorer/README.md:132-144]`

---

## GraphWorkspace & Sigma.js Rendering Pipeline
The `GraphWorkspace` is the main interface for interactive graph exploration. It provides dynamic rendering, interaction handlers, and plugin extensibility, encapsulating low-level Sigma.js rendering with higher-level domain logic.

### Key Components & Concepts

- **`GraphWorkspace.tsx`** — The root component for graph exploration, controlling graph data loading, UI state inspection, panel toggles, and plugin lifecycles (`[explorer/package.json:11-15]()`).
- **Graph Plugins** — Modular subcomponents enhancing the graph with overlays, inspection panels, and toolbar commands.
- **`GraphCanvas.tsx`** — Manages the Sigma.js instance lifecycle, integrating the Graphology graph, rendering layers, and ForceAtlas2 layout worker (`[explorer/package.json:18-29]()`).
- **ForceAtlas2 Layout Worker** — Sigma executes graph layout asynchronously using the `graphology-layout-forceatlas2` worker package (`[explorer/package.json:18]()`).
- **`graphSceneState.ts`** — Contains logic for graph data transformation into visual state snapshots, including structural distance BFS (`buildStructuralDistanceSnapshot`), semantic heatmap sampling (`buildHeatmapRenderSnapshot`), and visual style resolution (`resolveDistanceNodeStyle`, `resolveDistanceEdgeStyle`) (`[explorer/package.json:11-15]()`).
- **`MarkdownContentViewer.tsx`** — Renders Markdown content associated with graph nodes using `react-markdown` and `remark-gfm` (`[explorer/package.json:27-28]()`).
- **`GraphInspectorPanel.tsx`** — Displays detailed node metadata, provenance fields, and advanced path distance intelligence (`[explorer/package.json:11-15]()`).

Sources: `[explorer/package.json:14-38]`, `[explorer/README.md:136]`

### Data Flow Overview

Title: Natural Language Space to Code Entity Space: Graph Workflow
```mermaid
graph TD
  subgraph "NaturalLanguageSpace:GraphActions"
    NL_LOAD["LoadGraphData"]
    NL_INTERACT["UserInteractionOrHoverOrSelect"]
    NL_ANALYZE["GraphAnalyticsOrPathfinding"]
    NL_EDIT_MD["EditNodeMarkdown"]
  end

  subgraph "CodeEntitySpace:GraphPipeline"
    NL_LOAD --> CE_LOAD["useLoadGraph.ts"]
    CE_LOAD --> CE_STORE["graphStore.ts"]
    CE_STORE --> CE_STATE["graphSceneState.ts"]
    CE_STATE --> CE_CANVAS["GraphCanvas.tsx"]
    NL_INTERACT --> CE_CANVAS
    CE_CANVAS --> CE_FA2["ForceAtlas2LayoutWorker"]
    CE_CANVAS --> CE_SIGMA["SigmaInstance"]
    NL_ANALYZE --> CE_GIP["GraphInspectorPanel.tsx"]
    CE_GIP --> CE_API_PATH["/api/graph/path"]
    CE_GIP --> CE_API_PREDICT["/api/graph/predict"]
    NL_EDIT_MD --> CE_MC["MarkdownContentViewer.tsx"]
    CE_MC --> CE_API_MD["/api/markdown"]
  end
```

Sources: `[explorer/package.json:11-38]`, `[explorer/README.md:136]`

---

## OntologyWorkspace & Management Tabs
The Ontology Workspace provides schema and vocabulary management features including ontology loading, validation, alignment, and SKOS navigation.

- **`OntologyManager.tsx`** — Manages the ontology registry list, displaying ontology URI, status badges, format badges, and entity counts (`[explorer/package.json:11-15]()`).
- **`AlignmentsTab.tsx`** — Handles semantic alignment links between ontologies, supporting OWL and SKOS mapping relations (`[explorer/package.json:11-15]()`).
- **SHACL Studio & SKOSVocabularyManager** — Provides editors for SHACL constraints (`ShaclStudio.tsx`) and vocabulary concept scheme browsing (`SKOSVocabularyManager.tsx`) (`[explorer/package.json:11-15]()`).

Sources: `[explorer/package.json:11-38]`, `[explorer/README.md:142]`

---

## Specialized Workspaces
The frontend includes other domain-specific workspaces implemented as React modules:

- **DecisionWorkspace** — Focuses on decision intelligence lifecycle management, including recording, querying, policy evaluation, and visualization of causal chains (`[explorer/README.md:138]()`).
- **LineageWorkspace** — Renders detailed lineage and provenance diagrams tracing data sources to graph entities (`[explorer/README.md:143]()`).
- **SparqlWorkspace** — Provides a SPARQL 1.1 query interface to execute triple store queries with syntax highlighting (`[explorer/README.md:138]()`).
- **DiffMergeWorkspace** — Enables ontology diff and merge workflows for change management and conflict resolution (`[explorer/README.md:134]()`).
- **KGOverviewTab** — Provides a quick-view dashboard for the Knowledge Graph, showing node/edge counts, type distributions, and top connected nodes (`[explorer/README.md:141]()`).

Sources: `[explorer/package.json:11-38]`, `[explorer/README.md:132-144]`

---

## State Management & Stores
The frontend uses lightweight stores implemented via React state and Context to manage shared data:

- **`graphStore.ts`** — Core graph store holding the singleton Graphology graph instance, exposing batch mutation utilities (`batchMergeNodes`, `batchMergeEdges`) (`[explorer/package.json:11-15]()`).
- **`registryStore.ts`** — Manages event logs and plugin registration state tracking (`[explorer/package.json:11-15]()`).

Sources: `[explorer/package.json:11-38]`, `[explorer/README.md:132-140]`

---

## Vite Build, Testing & Quality Assurance

### Build Setup
- The frontend project uses **Vite** (`vite`) for fast development and production bundling (`[explorer/package.json:52-59]()`).
- TypeScript builds are managed via `tsc -b` with type checking (`[explorer/package.json:8]()`).
- React plugin for Vite (`@vitejs/plugin-react`) enables fast refresh and optimized JSX compilation (`[explorer/package.json:42()`]).

### Testing Framework & Script Commands
- Tests run via Node.js built-in test runner with auxiliary `tsx` import support (`[explorer/package.json:11-15]()`).

| Test Script | Description |
|-------------|-------------|
| `test:graph-store` | Tests for the graph store's multi-edge capabilities (`[explorer/package.json:11]()`). |
| `test:graph-workspace` | Unit and integration tests for graph workspace, markdown viewers, scene state, temporal lifecycles, and layout behavior (`[explorer/package.json:12]()`). |
| `test:deterministic-e2e` | End-to-end deterministic rendering tests for explorer UI (`[explorer/package.json:13]()`). |
| `test:graph-legend-e2e` | Testing for graph color legend rendering and interaction (`[explorer/package.json:14]()`). |
| `test:plugin-registry` | Tests verifying plugin load predicates and state lifecycle logic (`[explorer/package.json:15]()`). |

Sources: `[explorer/package.json:1-67]`, `[explorer/README.md:159-182]`

---

# Page: MCP Server (semantica-mcp)

# MCP Server (semantica-mcp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/mcp_server.md](docs/reference/mcp_server.md)
- [semantica/context/_graph_cache.py](semantica/context/_graph_cache.py)
- [semantica/mcp_server/__init__.py](semantica/mcp_server/__init__.py)
- [semantica_mcp/mcp/session.py](semantica_mcp/mcp/session.py)
- [semantica_mcp/mcp/tools/decisions.py](semantica_mcp/mcp/tools/decisions.py)
- [semantica_mcp/mcp/tools/graph.py](semantica_mcp/mcp/tools/graph.py)
- [tests/test_mcp_decisions_causal_chain.py](tests/test_mcp_decisions_causal_chain.py)
- [tests/test_mcp_graph_source_freshness.py](tests/test_mcp_graph_source_freshness.py)
- [tests/test_mcp_server_causal_chain.py](tests/test_mcp_server_causal_chain.py)
- [tests/test_mcp_server_link_persistence.py](tests/test_mcp_server_link_persistence.py)

</details>



The `semantica-mcp` module implements the Model Context Protocol (MCP) server that exposes Semantica's core capabilities—including the Knowledge Graph, Decision Intelligence, Semantic Extraction, Reasoning, and Semantic Retrieval—as a local `stdio` JSON-RPC service. This design allows seamless integration with MCP-compatible AI clients and IDEs such as Claude Desktop, Windsurf, Cline, Continue, VS Code, Roo Code, and Cursor. The server runs as a subprocess using standard input/output transport, providing a secure, zero-configuration interface for AI-assisted graph analysis and manipulation.

Sources: 
[semantica/mcp_server/__init__.py:1-41](), [docs/reference/mcp_server.md:7-12]()

---

## Architecture & Data Flow

The MCP Server is architected as a JSON-RPC 2.0 dispatcher listening for incoming `stdio` requests from AI clients. Requests are parsed and routed to internal tool handlers, which invoke Semantica's Python classes such as `ContextGraph` for stateful operations. The server supports a lazy-loaded singleton graph instance across incoming calls, optionally persisted to disk via a JSON snapshot file defined by `SEMANTICA_KG_PATH` or managed via `_PersistedGraphCache` when auto-reload is enabled.

### Key Classes and Components

- **`ContextGraph` (`semantica.context.ContextGraph`)**: The primary data structure representing the knowledge graph and decision intelligence store.
- **Session Management (`semantica_mcp/mcp/session.py`)**: Manages shared singleton instances across tool execution (`get_graph`, `get_embedder`, `get_vector_store`) [semantica_mcp/mcp/session.py:23-36]().
- **Persisted Graph Cache (`semantica.context._graph_cache._PersistedGraphCache`)**: Detects native atomic replacements via file metadata (`_FileRevision`) without full hashing on every query [semantica/context/_graph_cache.py:10-24]().
- **Tool Handlers (`semantica_mcp/mcp/tools/`)**: Modules implementing discrete MCP tools, such as decision recording (`handle_record_decision`) and graph manipulation (`handle_add_entity`) [semantica_mcp/mcp/tools/decisions.py:25-26](), [semantica_mcp/mcp/tools/graph.py:16-17]().

### Diagram: Natural Language Space to Code Entity Space — Execution Pipeline

```mermaid
graph TD
    AI["AIClient"] -->|"JSON-RPC over stdio"| ST["StdioTransport"]
    ST --> MCP["semantica.mcp_server"]
    MCP --> G["_get_graph()"]
    MCP --> Tools["ToolHandlers semantica_mcp.mcp.tools"]
    Tools --> Decisions["handle_record_decision()"]
    Tools --> Extraction["_tool_extract_entities()"]
    Tools --> GraphOps["handle_add_entity()"]
    MCP --> Resources["handle_resource_read()"]
    
    G --> CG["ContextGraph semantica.context.ContextGraph"]
    Decisions --> CG
    Extraction --> NER["NamedEntityRecognizer semantica.semantic_extract.NamedEntityRecognizer"]
    GraphOps --> CG
```

Sources: 
[semantica/mcp_server/__init__.py:83-120](), [semantica_mcp/mcp/tools/decisions.py:25-92](), [semantica_mcp/mcp/session.py:38-80]()

---

## Capabilities

The MCP Server registers tools covering entity/relation extraction, graph mutations, decision intelligence, reasoning, export, and semantic retrieval, alongside read-only resources accessed via `semantica://` URIs.

### 1. Tools — Key Executable Interfaces

| Category | Tool Name | Code Reference & Location | Description |
| :--- | :--- | :--- | :--- |
| **Extraction** | `extract_entities` | [semantica/mcp_server/__init__.py:143-172]() | Extracts named entities using `NamedEntityRecognizer`. |
| | `extract_relations` | [semantica/mcp_server/__init__.py:175-200]() | Extracts relations and triplets from text. |
| **Decision Intelligence** | `record_decision` | [semantica_mcp/mcp/tools/decisions.py:25-92]() | Records decisions with contextual metadata and persistence. |
| | `query_decisions` | [semantica_mcp/mcp/tools/decisions.py:111-160]() | Queries decisions by natural language or structured filters. |
| | `get_causal_chain` | [tests/test_mcp_decisions_causal_chain.py:13-160]() | Traces decision causal chains (upstream/downstream). |
| **Knowledge Graph** | `add_entity` | [semantica_mcp/mcp/tools/graph.py:16-64]() | Adds new nodes/entities to the graph. |
| | `add_relationship` | [semantica_mcp/mcp/tools/graph.py:70-130]() | Adds directed edges between entities. |
| | `search_graph` | [semantica_mcp/mcp/tools/graph.py:136-155]() | Searches graph nodes by label or metadata. |

Sources: 
[semantica/mcp_server/__init__.py:143-200](), [semantica_mcp/mcp/tools/decisions.py:25-160](), [semantica_mcp/mcp/tools/graph.py:16-155]()

### 2. Resources — Live Queryable URIs

| URI | Description | Code Reference |
| :--- | :--- | :--- |
| `semantica://graph/summary` | Aggregated node and edge counts, and type distributions. | [docs/reference/mcp_server.md:41-47]() |
| `semantica://decisions/list` | Most recent decision records and summaries. | [docs/reference/mcp_server.md:41-47]() |
| `semantica://schema/info` | Semantica schema version, node/edge types, and tools. | [docs/reference/mcp_server.md:41-47]() |

Sources: 
[docs/reference/mcp_server.md:41-47]()

---

## Implementation Details

### Lifecycle, Persistence, and Rollback Safety

The MCP Server maintains a lazy singleton graph session accessed via `_get_graph()` [semantica/mcp_server/__init__.py:83-120]() or `get_graph()` [semantica_mcp/mcp/session.py:38-80](). On initialization, it creates a `ContextGraph` with `advanced_analytics=True`. If `SEMANTICA_KG_PATH` is set and non-empty, the loader populates the snapshot. If loading fails, `_kg_load_ok` is set to `False` to prevent overwriting original files with empty graphs. Mutating operations (`handle_record_decision`, `handle_add_entity`, `handle_add_relationship`) execute atomic save checks and roll back in-memory changes if persistence fails.

When `SEMANTICA_KG_AUTO_RELOAD=true` is set, `_PersistedGraphCache` tracks file revisions (`_FileRevision`) to reload updated graph files safely before execution.

### Diagram: Natural Language Space to Code Entity Space — Lifecycle & Auto-Reload State Machine

```mermaid
sequenceDiagram
    participant AI as "AIClient"
    participant Srv as "semantica.mcp_server"
    participant Cache as "_PersistedGraphCache semantica.context._graph_cache"
    participant CG as "ContextGraph semantica.context.ContextGraph"
    participant FS as "SEMANTICA_KG_PATH"

    AI->>Srv: "JSON-RPC request"
    Srv->>Cache: "get_graph(graph, path)"
    Cache->>FS: "_revision(path)"
    alt file unchanged
        Cache-->>Srv: "Return cached graph"
    else file changed or new
        Cache->>CG: "load_from_file(path)"
        CG-->>Cache: "Loaded ContextGraph"
        Cache-->>Srv: "Return candidate graph"
    end
    Srv->>CG: "Mutation tool execution"
    alt save fails or unsafe
        CG->>CG: "_drop_node_from_indexes() / Roll back"
        Srv-->>AI: "Error: Mutation rolled back"
    else save succeeds
        CG->>FS: "save_to_file(path)"
        Srv-->>AI: "Success result"
    end
```

Sources: 
[semantica/mcp_server/__init__.py:83-141](), [semantica/context/_graph_cache.py:10-111](), [semantica_mcp/mcp/tools/graph.py:31-63]()

---

### Transport Safety, Logging, and Vector Backends

- **Stdio Framing Isolation**: MCP uses `stdout` for JSON-RPC framing. All logs are directed to `stderr`, and `SEMANTICA_DISABLE_PROGRESS=1` is forcibly set to prevent progress bars from corrupting the stream [semantica/mcp_server/__init__.py:61-71]().
- **Vector Backends for Retrieval**: Retrieval tools use `get_vector_store()` and `resolve_vector_backend()`. Supported backends are strictly restricted to `inmemory` and `sqlite` (`SUPPORTED_VECTOR_BACKENDS`), ensuring compatibility with metadata-scoped delete operations [semantica_mcp/mcp/session.py:21-21](), [semantica_mcp/mcp/session.py:139-181]().

Sources: 
[semantica/mcp_server/__init__.py:61-71](), [semantica_mcp/mcp/session.py:21-181]()

---

## Configuration & Client Setup

### Server Invocation

Start the MCP server process via the console entry point or Python module execution:

```bash
# Recommended console entry point
semantica-mcp

# Or via python module invocation
python -m semantica.mcp_server
```

Sources: 
[semantica/mcp_server/__init__.py:32-35](), [docs/reference/mcp_server.md:26-31]()

### Environment Variables

| Variable | Default | Description |
| :--- | :--- | :--- |
| `SEMANTICA_KG_PATH` | _(none)_ | Path to persisted graph file loaded on startup. |
| `SEMANTICA_KG_AUTO_RELOAD` | `false` | Set to `true` to reload changed graph-file revisions automatically. |
| `SEMANTICA_LOG_LEVEL` | `WARNING` | Log verbosity level (`DEBUG`, `INFO`, `WARNING`). |
| `SEMANTICA_VECTOR_BACKEND` | `inmemory` | Vector store backend (`inmemory` or `sqlite`). |

Sources: 
[semantica/mcp_server/__init__.py:37-41](), [semantica_mcp/mcp/session.py:151-167](), [docs/reference/mcp_server.md:146-153]()

### Per-Editor Configuration Examples

Configure your editor's MCP settings (e.g., in Claude Desktop, Cursor, or VS Code):

```json
{
  "mcpServers": {
    "semantica": {
      "command": "semantica-mcp",
      "env": {
        "SEMANTICA_KG_PATH": "/absolute/path/to/my_graph.json",
        "SEMANTICA_LOG_LEVEL": "INFO"
      }
    }
  }
}
```

Sources: 
[semantica/mcp_server/__init__.py:9-30](), [docs/reference/mcp_server.md:76-124]()

---

# Page: IDE Plugins & Skills (plugins/)

# IDE Plugins & Skills (plugins/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/.claude-plugin/README.md](plugins/.claude-plugin/README.md)
- [plugins/.cline-plugin/README.md](plugins/.cline-plugin/README.md)
- [plugins/.continue-plugin/README.md](plugins/.continue-plugin/README.md)
- [plugins/.openclaw-plugin/README.md](plugins/.openclaw-plugin/README.md)
- [plugins/.pi-plugin/README.md](plugins/.pi-plugin/README.md)
- [plugins/.vscode-plugin/README.md](plugins/.vscode-plugin/README.md)
- [plugins/.windsurf-plugin/README.md](plugins/.windsurf-plugin/README.md)

</details>



The `plugins/` directory contains the shared bundle of domain-specific skills, specialized agents, lifecycle hooks, and per-platform manifests that bridge the Semantica knowledge engine with modern AI-integrated development environments (IDEs) and coding assistants [plugins/.claude-plugin/README.md:5-11](). This layer allows developers to perform complex knowledge engineering tasks—such as recording decisions, tracing causal chains, or validating ontologies—directly within their workflow using natural language slash commands or dedicated agent personas.

Sources: [plugins/.claude-plugin/README.md:5-11]()

---

## Plugin Architecture & Bundle Structure

Semantica uses a unified "bundle" approach where the core intelligence logic (skills and agents) is defined once and projected into multiple IDE formats via per-platform manifests [plugins/.claude-plugin/README.md:11](). This design enables consistent functionality and experience across supported platforms while maintaining a single source code and configuration base.

### Directory Layout

The bundle is organized into several key directories and platform-specific manifests:

- **`skills/`**: Contains 17 domain-specific executable skills, each exposing a slash command interface for tasks like extraction, reasoning, and decision management [plugins/.claude-plugin/README.md:28-30]().
- **`agents/`**: Houses 3 specialized agent personas that orchestrate multiple skills to solve complex user intents [plugins/.claude-plugin/README.md:31]().
- **`hooks/`**: Contains lifecycle hooks (`hooks.json`) used for platform integration specifics like context injection and event triggers [plugins/.claude-plugin/README.md:32]().
- **Platform Manifests**: Nine subdirectories named with a leading dot correspond to each supported platform and provide their manifests and installation metadata:
  
| # | Platform       | Directory            | Manifest Files                 | Integration Type           |
|---|----------------|----------------------|-------------------------------|----------------------------|
| 1 | Claude Code    | `.claude-plugin/`    | `plugin.json`, `marketplace.json` | Native plugin              |
| 2 | Cursor         | `.cursor-plugin/`    | `plugin.json`, `marketplace.json` | Native plugin              |
| 3 | Codex          | `.codex-plugin/`     | `plugin.json`                  | Native plugin              |
| 4 | Cline          | `.cline-plugin/`     | `README.md`                   | MCP server configuration   |
| 5 | Windsurf       | `.windsurf-plugin/`  | `README.md`                   | MCP server configuration   |
| 6 | Continue       | `.continue-plugin/`  | `README.md`                   | MCP server configuration   |
| 7 | OpenClaw       | `.openclaw-plugin/`  | `README.md`                   | MCP server configuration   |
| 8 | VS Code        | `.vscode-plugin/`    | `README.md`                   | MCP server configuration   |
| 9 | pi             | `.pi-plugin/`        | `package.json`, `README.md`   | Skills bundle only          |

The `pi` plugin uniquely loads only the skills bundle directly via its `package.json` manifest and accesses the agents/hooks workflows through the skills [plugins/.claude-plugin/README.md:11-12](), [plugins/.pi-plugin/README.md:1-23](). 

Crucially, platform schema requirements differ; for instance, Claude Code requires `agents` to be explicitly declared as an array of `.md` file paths rather than a bare directory string [plugins/.claude-plugin/plugin.json:28-32]().

Sources: [plugins/.claude-plugin/README.md:9-43](), [plugins/.pi-plugin/README.md:1-23]()

---

## Domain Skills (17)

Skills form the principal interaction units exposed as slash commands within supported IDEs. They are organized under the `plugins/skills/` folder and map to underlying Python modules in the `semantica` codebase providing core functionality.

### Skill-to-Engine Mapping Diagram

Title: "Skill to Engine Mapping"
```mermaid
graph LR
    subgraph NaturalLanguageSpace_IDE
        S1["/semantica:extract"]
        S2["/semantica:ingest"]
        S3["/semantica:query"]
        S4["/semantica:ontology"]
        S5["/semantica:validate"]
        S6["/semantica:deduplicate"]
        S7["/semantica:embed"]
        S8["/semantica:reason"]
        S9["/semantica:decision"]
        S10["/semantica:causal"]
        S11["/semantica:temporal"]
        S12["/semantica:provenance"]
        S13["/semantica:policy"]
        S14["/semantica:explain"]
        S15["/semantica:export"]
        S16["/semantica:change"]
        S17["/semantica:visualize"]
    end

    subgraph CodeEntitySpace_semantica
        E1["semantica.semantic_extract"]
        E2["semantica.ingest"]
        E3["semantica.context.ContextGraph.query"]
        E4["semantica.ontology.OntologyEngine"]
        E5["semantica.ontology.OntologyValidator"]
        E6["semantica.deduplication.DuplicateDetector"]
        E7["semantica.embeddings.EmbeddingGenerator"]
        E8["semantica.reasoning.Reasoner"]
        E9["semantica.context.decision.DecisionRecorder"]
        E10["semantica.context.decision.CausalChainAnalyzer"]
        E11["semantica.kg.TemporalGraphQuery"]
        E12["semantica.provenance.ProvenanceManager"]
        E13["semantica.context.PolicyEngine"]
        E14["semantica.reasoning.ExplanationGenerator"]
        E15["semantica.export.ReportGenerator"]
        E16["semantica.change_management.VersionManager"]
        E17["semantica.visualization.KGVisualizer"]
    end

    S1 --> E1
    S2 --> E2
    S3 --> E3
    S4 --> E4
    S5 --> E5
    S6 --> E6
    S7 --> E7
    S8 --> E8
    S9 --> E9
    S10 --> E10
    S11 --> E11
    S12 --> E12
    S13 --> E13
    S14 --> E14
    S15 --> E15
    S16 --> E16
    S17 --> E17
```

Sources: [plugins/.claude-plugin/README.md:45]()

### Comprehensive Skill List

The 17 bundled skills are categorized by domain:

- **Data Handling & Extraction**: `extract`, `ingest`, `embed`, `export` [plugins/.claude-plugin/README.md:47]().
- **Intelligence & Query**: `query`, `reason`, `decision`, `causal`, `temporal`, `explain` [plugins/.claude-plugin/README.md:47]().
- **Governance & Validation**: `ontology`, `validate`, `policy`, `provenance`, `change` [plugins/.claude-plugin/README.md:47]().
- **Maintenance & Visualization**: `deduplicate`, `visualize` [plugins/.claude-plugin/README.md:47]().

Each skill's documentation includes example CLI commands and the corresponding Python API usage. For example, the `ontology` skill leverages `OntologyEngine` and `OntologyValidator` classes, while the `provenance` skill interacts with `ProvenanceManager` [plugins/.claude-plugin/README.md:47](). The `query` skill uses multiple backend-specific querying mechanisms such as in-memory `ContextGraph.query()`, SPARQL over `TripletStore`, and Cypher via `Neo4jStore`. The `change` skill exposes both temporal graph snapshots through `ContextGraph.state_at()` and ontology version diffs via `change_management.VersionManager`. The `policy` skill integrates with `PolicyEngine` for decision rule checks [plugins/.claude-plugin/README.md:47]().

Sources: [plugins/.claude-plugin/README.md:45-48]()

---

## Specialized Agents (3)

Agents provide higher-level coordinated workflows by composing multiple skills and orchestrating them with tailored system prompts [plugins/.claude-plugin/README.md:49-51]().

### Agent-to-Code Mapping Diagram

Title: "Agent to Code Mapping"
```mermaid
graph LR
    subgraph NaturalLanguageAgents_plugins
        A1["decision-advisor.md"]
        A2["explainability.md"]
        A3["kg-assistant.md"]
    end

    subgraph CodeEntitySpace_semantica
        EA1["semantica.context.decision.DecisionRecorder"]
        EA2["semantica.context.decision.CausalChainAnalyzer"]
        EA3["semantica.reasoning.ExplanationGenerator"]
        EA4["semantica.kg.KnowledgeGraph"]
        EA5["semantica.ontology.OntologyValidator"]
        EA6["semantica.context.ContextGraph"]
        EA7["semantica.context.PolicyEngine"]
    end

    A1 --> EA1
    A1 --> EA6
    A1 --> EA7
    A2 --> EA2
    A2 --> EA3
    A3 --> EA4
    A3 --> EA5
    A3 --> EA6
```

Sources: [plugins/.claude-plugin/README.md:49-51]()

### Agent Summaries

- **Decision Advisor (`decision-advisor`)**  
  Focuses on the decision intelligence lifecycle. It helps users record decisions, verify policy compliance, and find precedents. Internally, it utilizes `DecisionRecorder`, `ContextGraph`, and `PolicyEngine` [plugins/.claude-plugin/README.md:49-51]().

- **Explainability Agent (`explainability`)**  
  Specializes in post-hoc causal analysis and explanation of decisions or AI outputs. It leverages `CausalChainAnalyzer` and `ExplanationGenerator` [plugins/.claude-plugin/README.md:49-51]().

- **KG Assistant (`kg-assistant`)**  
  Acts as a versatile knowledge graph assistant enabling entity creation, relationship management, and validation using `KnowledgeGraph`, `OntologyValidator`, and `ContextGraph` [plugins/.claude-plugin/README.md:49-51]().

Sources: [plugins/.claude-plugin/README.md:49-51]()

---

## Data Flow: IDE to Semantica Engine

The integration between IDE plugins and the Semantica knowledge engine operates through a layered request-response architecture mediated by platform-specific plugin hosts or the Model Context Protocol (MCP) server (`semantica.mcp_server`) [plugins/.claude-plugin/README.md:136-184]().

Title: "IDE to Semantica Engine Data Flow"
```mermaid
sequenceDiagram
    participant U as "Developer_IDE"
    participant P as "PlatformPlugin_Cursor"
    participant MCP as "MCPServer_semantica_mcp_server"
    participant C as "CoreOrchestrator_semantica_core"
    participant KG as "ContextGraph_semantica_context"

    U->>P: "Slash Command (/semantica:decision record)"
    P->>MCP: "Call Tool 'record_decision'"
    MCP->>C: "Invoke Semantica.run_pipeline()"
    C->>KG: "graph.record_decision(...)"
    KG-->>C: "decision_id (UUID)"
    C-->>MCP: "Structured Result"
    MCP-->>P: "JSON Response"
    P-->>U: "Formatted Markdown Table"
```

Sources: [plugins/.claude-plugin/README.md:136-237](), [plugins/.openclaw-plugin/README.md:7-27]()

---

## Installation & Setup

### Prerequisites

The complete plugin bundle requires the core `semantica` Python package to be installed in the environment hosting the IDE or MCP bridge [plugins/.claude-plugin/README.md:55-61](), [plugins/.pi-plugin/README.md:33-35]():

```bash
pip install semantica
```

Sources: [plugins/.claude-plugin/README.md:55-61](), [plugins/.pi-plugin/README.md:33-35]()

### Platform-Specific Integration Examples

#### 1. Claude Code

- Launch Claude with a plugin directory specified:
  ```bash
  claude --plugin-dir ./plugins
  ```
- Or within Claude shell:
  ```
  /plugin marketplace add ./plugins
  /plugin install semantica@semantica-local
  ```

Sources: [plugins/.claude-plugin/README.md:87-98]()

#### 2. Cursor

Cursor auto-discovers `.cursor-plugin/plugin.json` and `.cursor-plugin/marketplace.json`. Publish your updated `plugins/` folder and refresh Cursor Marketplace [plugins/.claude-plugin/README.md:109-112]().

Sources: [plugins/.claude-plugin/README.md:109-112]()

#### 3. Codex

Adjust the Codex marketplace entry to point `source.path` to `./plugins`, restart, then install from the marketplace UI [plugins/.claude-plugin/README.md:123-127]().

Sources: [plugins/.claude-plugin/README.md:123-127]()

#### 4. MCP Server Platforms (Cline, Windsurf, Continue, OpenClaw, VS Code)

Configure each platform to run the MCP server using the `semantica.mcp_server` Python module [plugins/.claude-plugin/README.md:138-239](). Example for VS Code (`settings.json`):

```json
{
  "github.copilot.chat.mcp.servers": {
    "semantica": {
      "command": "python",
      "args": ["-m", "semantica.mcp_server"]
    }
  }
}
```

Sources: [plugins/.claude-plugin/README.md:138-239](), [plugins/.openclaw-plugin/README.md:7-27]()

#### 5. pi Plugin

Install directly from Git:
```
pi install git:github.com/semantica-agi/semantica
```

Sources: [plugins/.pi-plugin/README.md:7-10]()

---

# Summary

The `plugins/` directory is the shared plugin ecosystem for Semantica’s knowledge graph features integrated into multiple AI code assistants and IDE products. It provides 17 domain skills, 3 specialized agents, lifecycle hooks, and robust platform manifests.

Sources: [plugins/.claude-plugin/README.md:1-262]()

---

# Page: Framework Integrations (Agno, CrewAI, LangChain, Google ADK, OpenClaw)

# Framework Integrations (Agno, CrewAI, LangChain, Google ADK, OpenClaw)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/llm-integrations.md](docs/guides/llm-integrations.md)
- [integrations/openclaw/README.md](integrations/openclaw/README.md)
- [integrations/openclaw/__init__.py](integrations/openclaw/__init__.py)

</details>



This page details Semantica's integration modules located under `integrations/`. These integration packages enable Semantica to serve as the intelligence backbone—providing Knowledge Graph construction, hybrid GraphRAG retrieval, Decision Intelligence, and strict semantic verification—for external multi-agent and LLM orchestration frameworks. Each integration is self-contained, independently installable via `extras_require`, and maintains zero impact on core Semantica.

Sources: [integrations/agno/kg_toolkit.py:1-27](), [integrations/crewai/kg_tool.py:1-31]()

---

## 1. Agno Integration (`integrations/agno`)

Semantica provides native integration with the Agno framework, enabling Agno agents and teams to interact directly with Semantica's Knowledge Graph, Decision Intelligence, and Context Graph subsystems via standard Agno `Toolkit`, `MemoryDb`, and `AgentKnowledge` protocols.

### Key Components & Classes

- **`AgnoSharedContext`**: Coordinates a single `ContextGraph` and `AgentContext` across an Agno `Team` [integrations/agno/shared_context.py:131-189](). It ensures thread-safety via a reentrant lock (`threading.RLock`) for concurrent agent access and supports role-scoped views through `bind_agent(role)` which returns an `_AgentScopedStore` namespaced to the agent's role, preventing contradictory decisions and enabling reuse without coupling [integrations/agno/shared_context.py:51-72]().

- **`AgnoDecisionKit`**: Exposes Semantica’s Decision Intelligence capabilities such as decision recording, precedent search, causal chain tracing, impact analysis, policy checking, and summary generation as native Agno tools [integrations/agno/decision_kit.py:63-131]().

- **`AgnoKGToolkit`**: Bridges Agno agents to the Semantica Knowledge Graph pipeline by exposing entity extraction, relation extraction, graph updating, querying, related concept finding, fact inference, and subgraph exporting as Agno tools [integrations/agno/kg_toolkit.py:58-131]().

- **`AgnoContextStore`**: Implements the Agno agent memory protocol (`MemoryDb`) backed by Semantica’s `AgentContext` [integrations/agno/context_store.py:96-186]().

- **`AgnoKnowledgeGraph`**: Implements Agno's `AgentKnowledge` interface to allow agents to query a structured `ContextGraph` via multi-hop GraphRAG [integrations/agno/knowledge_graph.py:90-194]().

### Diagram: Natural Language Space to Code Entity Space (Agno)

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Agent[""Analyst / Researcher Agent Query""]
        NL_Prompt[""Record Loan Approval Decision""]
    end

    subgraph "Code_Entity_Space_Integrations_Agno"
        Shared["AgnoSharedContext\n(integrations/agno/shared_context.py:131)"]
        Scoped["_AgentScopedStore\n(integrations/agno/shared_context.py:51)"]
        DecKit["AgnoDecisionKit\n(integrations/agno/decision_kit.py:63)"]
        KGKit["AgnoKGToolkit\n(integrations/agno/kg_toolkit.py:58)"]
        Store["AgnoContextStore\n(integrations/agno/context_store.py:96)"]
        KG["AgnoKnowledgeGraph\n(integrations/agno/knowledge_graph.py:90)"]
    end

    subgraph "Semantica_Core_Space"
        CoreCtx["AgentContext\n(semantica.context.AgentContext)"]
        CoreGraph["ContextGraph\n(semantica.context.ContextGraph)"]
        CoreNER["NERExtractor\n(semantica.semantic_extract)"]
    end

    NL_Agent -->|bind_agent('analyst')| Scoped
    Scoped --> Shared
    NL_Prompt -->|tool call| DecKit
    DecKit -->|record_decision()| CoreCtx
    CoreCtx --> CoreGraph
    KGKit -->|extract_entities()| CoreNER
    Store -->|store()| CoreCtx
    KG -->|search()| CoreCtx
```

Sources: [integrations/agno/shared_context.py:51-189](), [integrations/agno/decision_kit.py:63-131](), [integrations/agno/kg_toolkit.py:58-131](), [integrations/agno/context_store.py:96-186](), [integrations/agno/knowledge_graph.py:90-194]()

---

## 2. Google ADK Integration (`integrations/google_adk`)

The Google Agent Development Kit (ADK) integration enables Google-based agent architectures to interface with Semantica’s graph and decision layers.

### Key Components

- **`session_service`**: Provides session management to bind Google conversational contexts with Semantica’s `AgentContext` and session identifiers [integrations/google_adk/session_service.py:1-40]().

- **`kg_tools`**: Exposes graph traversal, node/relationship lookup, and subgraph extraction tools designed to be invoked as Google ADK function calls [integrations/google_adk/kg_tools.py:1-40]().

- **`decision_tools`**: Offers decision recording and precedent searching as Google ADK callable tools [integrations/google_adk/decision_tools.py:1-40]().

Sources: [integrations/google_adk/session_service.py:1-40](), [integrations/google_adk/kg_tools.py:1-40](), [integrations/google_adk/decision_tools.py:1-40]()

---

## 3. CrewAI Integration (`integrations/crewai`)

Semantica integrates with CrewAI frameworks allowing autonomous multi-agent teams to leverage structured knowledge graphs and decision audit trails.

### Key Components & Classes

- **`SemanticaKGTool`**: Extends CrewAI's `BaseTool` to query and interact with the Semantica `ContextGraph` using natural language or structured filters [integrations/crewai/kg_tool.py:116-173](). It handles input validation via `SemanticaKGToolInput` [integrations/crewai/kg_tool.py:70-110]() and manages thread safety using reentrant locks per graph [integrations/crewai/kg_tool.py:56-65](). It also supports Pydantic serialization safety by excluding volatile runtime state during checkpointing and restoring defaults via `model_post_init()` [integrations/crewai/kg_tool.py:144-183]().

- **`SemanticaDecisionTool`**: Permits agents to record decisions directly into Semantica's decision intelligence system from CrewAI tasks [integrations/crewai/decision_tool.py:1-100]().

- **`SemanticaKnowledgeSource`**: Implements the CrewAI knowledge source interface (`BaseKnowledgeSource`) by serializing graph nodes and edges into readable text chunks [integrations/crewai/knowledge_source.py:1-331]().

Sources: [integrations/crewai/knowledge_source.py:1-331](), [integrations/crewai/decision_tool.py:1-100](), [integrations/crewai/kg_tool.py:56-183]()

---

## 4. LangChain Integration (`integrations/langchain`)

Semantica provides drop-in adapters for LangChain and LangGraph pipelines enabling hybrid search retrieval and vector store synchronization with Knowledge Graph traversal.

### Key Components & Classes

- **`SemanticaRetriever`**: Extends LangChain’s `BaseRetriever` to perform hybrid search combining vector similarity and multi-hop graph traversal [integrations/langchain/retriever.py:1-100]().

- **`SemanticaVectorStore`**: Implements LangChain’s `VectorStore` interface [integrations/langchain/vectorstore.py:1-100]().

- **Agent Tools (`SemanticaKGTool`, `SemanticaDecisionTool`)**: Subclasses of LangChain’s `BaseTool` exposing graph querying and decision querying functionality [integrations/langchain/tools.py:1-100]().

### Diagram: Natural Language Space to Code Entity Space (LangChain)

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        LC_Query[""User Prompt / Question""]
        LC_Search[""Vector + Graph Hop Query""]
    end

    subgraph "Code_Entity_Space_Integrations_LangChain"
        Retriever["SemanticaRetriever\n(integrations/langchain/retriever.py)"]
        Store["SemanticaVectorStore\n(integrations/langchain/vectorstore.py)"]
        Tools["SemanticaKGTool / SemanticaDecisionTool\n(integrations/langchain/tools.py)"]
    end

    subgraph "Semantica_Core_Space"
        Hybrid["HybridSearch\n(semantica.vector_store)"]
        Graph["ContextGraph\n(semantica.context.ContextGraph)"]
        VS["VectorStore\n(semantica.vector_store)"]
    end

    LC_Query --> Retriever
    Retriever -->|vector seed| Hybrid
    Retriever -->|hop expansion| Graph
    LC_Search --> Store
    Store --> VS
    Tools --> Graph
```

Sources: [integrations/langchain/retriever.py:1-100](), [integrations/langchain/vectorstore.py:1-100](), [integrations/langchain/tools.py:1-100]()

---

## 5. OpenClaw Integration (`integrations/openclaw`)

The OpenClaw integration allows Semantica to serve as the context and knowledge backend for OpenClaw autonomous research and coding agents via MCP (Model Context Protocol) or lightweight REST wrappers [integrations/openclaw/__init__.py:1-48]().

### Key Components & Classes

- **`OpenClawMCPConfig`**: Generates the `mcporter.json` configuration snippet required to connect Semantica’s MCP server to the OpenClaw Gateway [integrations/openclaw/mcp_tool.py:27-77]().

- **`OpenClawKGTool`**: A Python class wrapper over Semantica’s REST API exposing entity extraction, decision recording, and graph querying [integrations/openclaw/mcp_tool.py:86-116](), as well as asynchronous and sync invocation patterns [integrations/openclaw/README.md:78-97]().

- **Skill Mapping**: Semantica domain skills are mapped to OpenClaw action hooks via the shared plugin bundle (`plugins/.openclaw-plugin/plugin.json` and `plugins/.openclaw-plugin/marketplace.json`) [integrations/openclaw/README.md:110-131]().

Sources: [integrations/openclaw/__init__.py:1-48](), [integrations/openclaw/mcp_tool.py:7-116](), [integrations/openclaw/README.md:78-131]()

---

## 6. Open Ontologies Verification (`integrations/open_ontologies`)

The `integrations/open_ontologies` package provides semantic verification and validation of RDF graph exports using external RDF engines.

### Key Functions & Classes

- **`verified_export_rdf()`**: Exports the Knowledge Graph to RDF Turtle, then parses and validates it with strict RDF libraries [tests/integrations/open_ontologies/test_verified_export.py:65-71]().

- **`verify_rdf()`**: Validates RDF exports against RDF syntax, IRI compliance, and SHACL ontology shapes [tests/integrations/open_ontologies/test_verified_export.py:82-118]().

- **`register()`**: Registers verification hooks and exporters to Semantica's core export dispatcher [tests/integrations/open_ontologies/test_verified_export.py:120-128]().

Sources: [tests/integrations/open_ontologies/test_verified_export.py:65-128]()

---

# Summary

Semantica’s modular integration approach enables seamless interaction with multiple advanced frameworks, providing robust, verifiable, and scalable knowledge graph augmented intelligence across heterogeneous AI ecosystems.

---

# Page: Export & Visualization

# Export & Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [semantica/export/arrow_exporter.py](semantica/export/arrow_exporter.py)
- [semantica/export/csv_exporter.py](semantica/export/csv_exporter.py)
- [semantica/export/graph_exporter.py](semantica/export/graph_exporter.py)
- [semantica/visualization/config.py](semantica/visualization/config.py)
- [tests/export/test_nested_confidence_export.py](tests/export/test_nested_confidence_export.py)

</details>



The **Export & Visualization** module bridges Semantica's internal Knowledge Graph (KG) representations (`KnowledgeGraph`, `ContextGraph`) with external systems, persistence layers, and human analysts. It handles the serialization of graph structures, bi-temporal facts, and decision metadata into industry-standard graph formats, relational columns, and interactive visual dashboards (`semantica.export`, `semantica.visualization`) [semantica/export/graph_exporter.py:1-46](), [semantica/visualization/config.py:1-37]().

### Architectural Positioning

Export and visualization operate as the final tier of the pipeline, consuming graph instances and query results from backend stores (`GraphStore`, vector stores, and relational registries) to produce structured interchange files or visual artifacts.

### Diagram: Export Data Flow and Subsystem Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        EKG["KnowledgeGraph Instance"]
        ONT["OntologyEngine Schema"]
        DEC["DecisionRecorder Records"]
    end

    subgraph "Code Entity Space"
        EXP["semantica.export.GraphExporter"]
        PARQ["semantica.export.ParquetExporter"]
        CSV["semantica.export.CSVExporter"]
        ARROW["semantica.export.ArrowExporter"]
    end

    EKG -->|graph data| EXP
    EKG -->|entities/relations| PARQ
    EKG -->|entities/relations| CSV
    EKG -->|entities/relations| ARROW
    ONT -->|schemas| EXP
    DEC -->|records| EXP

    EXP --> Files[/"Files: GraphML, GEXF, DOT, JSON"/]
    PARQ --> ParquetFiles[/"Files: Parquet Columnar Storage"/]
    CSV --> CsvFiles[/"Files: CSV Entities & Relations"/]
    ARROW --> ArrowFiles[/"Files: Apache Arrow IPC"/]
```

Sources: [semantica/export/graph_exporter.py:1-67](), [semantica/export/arrow_exporter.py:146-204](), [semantica/export/csv_exporter.py:51-115]()

---

## 6.1 Export Module (`semantica.export`)

The `semantica.export` module provides a unified serialization interface for Knowledge Graphs and structured metadata. It supports a broad range of export formats widely used in semantic web, multi-model graph databases, analytics warehouses, and tabular exchange:

- **RDF Formats:** Turtle, RDF/XML, JSON-LD, N-Triples, N3 via dedicated exporters.
- **Graph & LPG Formats:** GraphML, GEXF, DOT, and JSON via `GraphExporter` [semantica/export/graph_exporter.py:46-67]().
- **Tabular & Columnar Formats:** Standard CSV via `CSVExporter`, Neo4j bulk import CSV, Apache Parquet via `ParquetExporter`, and Apache Arrow IPC via `ArrowExporter` [semantica/export/arrow_exporter.py:146-204](), [semantica/export/csv_exporter.py:51-115]().
- **Semantic Network, OWL, & Vector Formats:** YAML semantic networks, OWL/XML, and Vector formats [semantica/export/graph_exporter.py:1-23]().
- **Report Generation:** HTML, Markdown, JSON, and plain text reports via `ReportGenerator`.

For details on configuration, method registries, endpoint handling (`canonical_endpoints`), and custom exporters, see the child page [Export Module (semantica.export)](#6.1).

Sources: [semantica/export/graph_exporter.py:1-188](), [semantica/export/csv_exporter.py:51-186](), [semantica/export/arrow_exporter.py:146-204]()

---

## 6.2 Visualization (`semantica.visualization`)

The `semantica.visualization` module facilitates the rendering of knowledge graphs, ontologies, embeddings, temporal data, semantic networks, and analytics into interactive and static visual formats. Key visualizer coordinators and configuration components include:

- **`VisualizationConfig`:** Manages environment variables, YAML/JSON/TOML config files, and programmatic settings for layouts, color schemes, and projection parameters [semantica/visualization/config.py:46-63]().
- **`KGVisualizer`:** Renders interactive network graphs, communities, and centrality-based node sizing.
- **`OntologyVisualizer`:** Displays class hierarchy trees, property graphs, and class-property matrices.
- **`EmbeddingVisualizer`:** Projects high-dimensional vectors into 2D/3D via UMAP, t-SNE, or PCA.
- **`TemporalVisualizer` & `AnalyticsVisualizer`:** Illustrate bi-temporal lifelines, timelines, and metric evolution.

### Diagram: Visualization Normalization and Layout Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        RAW["KnowledgeGraph Instance / Dict"]
        ONT_IN["Ontology Structure / Classes"]
        EMB_IN["Embedding Matrix (n_samples, n_features)"]
    end

    subgraph "Code Entity Space"
        CFG["semantica.visualization.VisualizationConfig"]
        NORM["semantica.visualization.KGVisualizer"]
        LAYOUT["Layout Engines: ForceDirected / Hierarchical"]
        RENDER["Plotly / Matplotlib Render Engines"]
    end

    RAW -->|raw graph| NORM
    ONT_IN -->|ontology dict| RENDER
    EMB_IN -->|vectors| RENDER
    CFG -->|configuration parameters| LAYOUT
    NORM -->|canonical dict| LAYOUT
    LAYOUT -->|coordinates| RENDER
    RENDER -->|HTML/SVG/PNG/Interactive| Outputs[/"Visual Dashboards & Charts"/]
```

Sources: [semantica/visualization/config.py:46-165]()

For complete technical coverage, see the child page [Visualization (semantica.visualization)](#6.2).

---

# Summary

The Export & Visualization layer forms a critical interface between Semantica's internal graph data structures and external consumers or analysts. Exporters convert KG and ontology data into interoperable formats suitable for storage, ingestion, or analytics. Visualizers provide graphical and temporal context to the data, enabling human users to explore and interpret knowledge graphs interactively.

For detailed usage and API references, please visit the dedicated child pages:  
- [Export Module (semantica.export)](#6.1)  
- [Visualization (semantica.visualization)](#6.2)

---

# Page: Export Module (semantica.export)

# Export Module (semantica.export)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [semantica/export/arango_aql_exporter.py](semantica/export/arango_aql_exporter.py)
- [semantica/export/arrow_exporter.py](semantica/export/arrow_exporter.py)
- [semantica/export/csv_exporter.py](semantica/export/csv_exporter.py)
- [semantica/export/endpoint_names.py](semantica/export/endpoint_names.py)
- [semantica/export/graph_exporter.py](semantica/export/graph_exporter.py)
- [semantica/export/json_exporter.py](semantica/export/json_exporter.py)
- [semantica/export/lpg_exporter.py](semantica/export/lpg_exporter.py)
- [semantica/export/neo4j_csv_exporter.py](semantica/export/neo4j_csv_exporter.py)
- [semantica/export/parquet_exporter.py](semantica/export/parquet_exporter.py)
- [semantica/export/rdf_exporter.py](semantica/export/rdf_exporter.py)
- [tests/export/test_columnar_exporters_endpoint_names.py](tests/export/test_columnar_exporters_endpoint_names.py)
- [tests/export/test_endpoint_names_empty_values.py](tests/export/test_endpoint_names_empty_values.py)
- [tests/export/test_graph_exporters_endpoint_names.py](tests/export/test_graph_exporters_endpoint_names.py)
- [tests/export/test_jsonld_endpoint_names.py](tests/export/test_jsonld_endpoint_names.py)
- [tests/export/test_lpg_exporter_endpoint_names.py](tests/export/test_lpg_exporter_endpoint_names.py)
- [tests/export/test_lpg_exporter_values.py](tests/export/test_lpg_exporter_values.py)
- [tests/export/test_nested_confidence_export.py](tests/export/test_nested_confidence_export.py)
- [tests/export/test_rdf_exporter_endpoint_names.py](tests/export/test_rdf_exporter_endpoint_names.py)

</details>



`semantica.export` provides comprehensive exporters for knowledge graphs, entities, relationships, ontologies, vectors, and reports. The module covers semantic-web formats, graph-database import formats, columnar analytics formats, and common interchange formats [semantica/export/__init__.py:1-7](), [semantica/export/__init__.py:119-140]().

Sources: [semantica/export/__init__.py:1-7](), [semantica/export/__init__.py:119-140]()

## Purpose and Scope

The export module provides serialization paths for RDF, OWL, JSON and JSON-LD, CSV, graph formats, LPG/Cypher, ArangoDB AQL, Apache Arrow, Parquet, YAML, vector data, distance data, Neo4j bulk-import CSV, and reports. Exporter classes provide format-specific interfaces; `methods.py` documents functional wrappers and named export methods [semantica/export/__init__.py:1-7](), [semantica/export/methods.py:9-58](), [semantica/export/methods.py:141-152]().

Sources: [semantica/export/__init__.py:1-7](), [semantica/export/methods.py:9-58](), [semantica/export/methods.py:141-152]()

## Module Architecture

The package exposes specialized exporter classes, including `RDFExporter`, `JSONExporter`, `CSVExporter`, `Neo4jCSVExporter`, `ParquetExporter`, `GraphExporter`, `YAMLExporter`, `OWLExporter`, and `VectorExporter` [semantica/export/__init__.py:131-140](). `methods.py` documents wrapper functions such as `export_rdf`, `export_json`, and `export_lpg`, as well as method lookup and listing functions [semantica/export/methods.py:141-152](). The package also documents a method registry for extensibility [semantica/export/__init__.py:119-129]().

### Export System Overview

This diagram maps export needs to code entities and representative output formats. The named output formats and exporter roles are documented in the package and methods module [semantica/export/__init__.py:9-118](), [semantica/export/methods.py:9-58]().

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        KG["Knowledge graph data"]
        Ontology["Ontology definitions"]
        Analytics["Columnar analytics data"]
        Vectors["Vector data"]
        Reports["Report data"]
    end

    subgraph "Code_Entity_Space"
        Methods["semantica/export/methods.py"]
        RDF["semantica/export/rdf_exporter.py:RDFExporter"]
        JSON["semantica/export/json_exporter.py:JSONExporter"]
        CSV["semantica/export/csv_exporter.py:CSVExporter"]
        OWL["OWLExporter"]
        LPG["semantica/export/lpg_exporter.py:LPGExporter"]
        AQL["semantica/export/arango_aql_exporter.py:ArangoAQLExporter"]
        Graph["semantica/export/graph_exporter.py:GraphExporter"]
        Arrow["semantica/export/arrow_exporter.py:ArrowExporter"]
        Parquet["semantica/export/parquet_exporter.py:ParquetExporter"]
        Vector["VectorExporter"]
        Distance["DistanceExporter"]
        YAML["YAMLExporter"]
        Neo4j["Neo4jCSVExporter"]
        Report["ReportGenerator"]
    end

    KG --> Methods
    Methods --> RDF
    Methods --> JSON
    KG --> CSV
    KG --> LPG
    KG --> AQL
    KG --> Graph
    KG --> Arrow
    KG --> Parquet
    KG --> Neo4j
    Ontology --> OWL
    Ontology --> YAML
    Vectors --> Vector
    KG --> Distance
    Reports --> Report

    RDF --> RDFFormats["Turtle RDF/XML JSON-LD N-Triples N3"]
    JSON --> JSONFormats["JSON JSON-LD"]
    CSV --> CSVFormat["CSV"]
    OWL --> OWLFormats["OWL/XML Turtle"]
    LPG --> Cypher["Cypher LPG"]
    AQL --> AQLFormat["ArangoDB AQL"]
    Graph --> GraphFormats["GraphML GEXF DOT JSON"]
    Arrow --> ArrowFormat["Arrow IPC"]
    Parquet --> ParquetFormat["Parquet"]
    Vector --> VectorFormats["JSON NumPy binary FAISS"]
    Distance --> DistanceFormats["Distance output"]
    YAML --> YAMLFormat["YAML semantic network schema"]
    Neo4j --> Neo4jFormat["Neo4j bulk-import CSV"]
    Report --> ReportFormats["HTML Markdown JSON text"]
```

Sources: [semantica/export/__init__.py:9-118](), [semantica/export/__init__.py:131-140](), [semantica/export/methods.py:9-58]()

### Export Data Flow and Code Entities

Export calls may use a format-specific class directly or one of the functional wrappers documented in `methods.py`. The code snippets provided show concrete `export()` flows for RDF, JSON, CSV, LPG, AQL, and graph formats; the other listed exporters are documented in the package’s public class inventory [semantica/export/methods.py:141-159](), [semantica/export/rdf_exporter.py:16-26](), [semantica/export/json_exporter.py:85-102](), [semantica/export/csv_exporter.py:51-75](), [semantica/export/lpg_exporter.py:33-50](), [semantica/export/arango_aql_exporter.py:37-58](), [semantica/export/graph_exporter.py:46-67]().

```mermaid
flowchart LR
    Input["Knowledge graph dictionary"]
    API["semantica/export/methods.py"]
    RDF["semantica/export/rdf_exporter.py:RDFExporter.export_to_rdf"]
    JSON["semantica/export/json_exporter.py:JSONExporter.export"]
    CSV["semantica/export/csv_exporter.py:CSVExporter.export"]
    LPG["semantica/export/lpg_exporter.py:LPGExporter.export"]
    AQL["semantica/export/arango_aql_exporter.py:ArangoAQLExporter.export"]
    GRAPH["semantica/export/graph_exporter.py:GraphExporter.export"]
    FILES["Serialized output files"]

    Input --> API
    Input --> RDF
    Input --> JSON
    Input --> CSV
    Input --> LPG
    Input --> AQL
    Input --> GRAPH
    API --> RDF
    API --> JSON
    API --> CSV
    API --> LPG
    RDF --> FILES
    JSON --> FILES
    CSV --> FILES
    LPG --> FILES
    AQL --> FILES
    GRAPH --> FILES
```

Sources: [semantica/export/methods.py:141-159](), [semantica/export/rdf_exporter.py:22-26](), [semantica/export/json_exporter.py:150-171](), [semantica/export/csv_exporter.py:117-155](), [semantica/export/lpg_exporter.py:87-110](), [semantica/export/arango_aql_exporter.py:107-134](), [semantica/export/graph_exporter.py:108-146]()

---

## Core Exporters

### RDF and OWL Export

`RDFExporter` is the RDF export class (`[semantica/export/rdf_exporter.py:17-17]()`). Its module documents support for Turtle, RDF/XML, JSON-LD, N-Triples, and N3, along with RDF serialization, validation, namespace management, and knowledge-graph conversion [semantica/export/rdf_exporter.py:4-20](). The RDF namespace constant is `SEMANTICA_NS` (`[semantica/export/rdf_exporter.py:51-51]()`), with default entity and relationship types represented by `DEFAULT_ENTITY_TYPE` and `DEFAULT_RELATION_TYPE` [semantica/export/rdf_exporter.py:57-60]().

- **IRI minting:** `mint_entity_iri()` (`[semantica/export/rdf_exporter.py:136-136]()`) derives an entity IRI from a stable hash of its text; `mint_relationship_iri()` (`[semantica/export/rdf_exporter.py:149-149]()`) derives a relationship IRI from the relationship endpoints and index [semantica/export/rdf_exporter.py:136-152]().
- **Confidence normalization:** `normalize_confidence()` (`[semantica/export/rdf_exporter.py:81-81]()`) rejects values that cannot be safely represented as decimal and returns a canonical decimal lexical form for acceptable values [semantica/export/rdf_exporter.py:73-133]().
- **Confidence datatype:** `CONFIDENCE_DATATYPE` (`[semantica/export/rdf_exporter.py:73-73]()`) is the XML Schema decimal IRI [semantica/export/rdf_exporter.py:62-73]().
- **IRI normalization evidence:** regression tests demonstrate serialization of identifiers containing spaces, preservation of absolute IRIs, and encoding of invalid percent escapes in RDF formats [tests/export/test_rdf_exporter_turtle_iris.py:9-49](), [tests/export/test_rdf_exporter_turtle_iris.py:51-95](), [tests/export/test_rdf_exporter_turtle_iris.py:151-184]().

The package lists `OWLExporter` for ontology export. The methods module documents OWL/XML and Turtle as OWL export formats, including class hierarchy and property export [semantica/export/__init__.py:131-140](), [semantica/export/methods.py:36-38](), [semantica/export/methods.py:112-118]().

Sources: [semantica/export/rdf_exporter.py:4-20](), [semantica/export/rdf_exporter.py:51-73](), [semantica/export/rdf_exporter.py:73-152](), [semantica/export/__init__.py:131-140](), [semantica/export/methods.py:36-38](), [semantica/export/methods.py:112-118](), [tests/export/test_rdf_exporter_turtle_iris.py:9-49](), [tests/export/test_rdf_exporter_turtle_iris.py:51-95](), [tests/export/test_rdf_exporter_turtle_iris.py:151-184]()

---

### Columnar & Analytics Export (Arrow & Parquet)

`ArrowExporter` (`[semantica/export/arrow_exporter.py:146-146]`) and `ParquetExporter` (`[semantica/export/parquet_exporter.py:94-94]`) define explicit schemas for entities and relationships and provide columnar export paths [semantica/export/arrow_exporter.py:8-15](), [semantica/export/arrow_exporter.py:46-86](), [semantica/export/parquet_exporter.py:8-17](), [semantica/export/parquet_exporter.py:41-81]().

| Feature | `ArrowExporter` | `ParquetExporter` |
|---|---|---|
| **Format** | Arrow IPC file [semantica/export/arrow_exporter.py:8-15]() | Parquet file [semantica/export/parquet_exporter.py:8-17]() |
| **Schema** | Explicit `ENTITY_SCHEMA` and `RELATIONSHIP_SCHEMA` [semantica/export/arrow_exporter.py:46-86]() | Explicit `ENTITY_SCHEMA` and `RELATIONSHIP_SCHEMA` [semantica/export/parquet_exporter.py:41-81]() |
| **Metadata** | Metadata represented by a struct containing keys and values [semantica/export/arrow_exporter.py:55-64]() | Metadata represented by a struct containing keys and values [semantica/export/parquet_exporter.py:50-59]() |
| **Compression** | Optional compression; documented codecs include LZ4 and Zstandard [semantica/export/arrow_exporter.py:168-194]() | Configurable compression, including Snappy, GZIP, Brotli, Zstandard, and LZ4 [semantica/export/parquet_exporter.py:118-147]() |
| **Optional dependency** | Initialization raises `ImportError` when `pyarrow` is unavailable [semantica/export/arrow_exporter.py:87-91](), [semantica/export/arrow_exporter.py:168-194]() | Initialization raises `ImportError` when `pyarrow` is unavailable [semantica/export/parquet_exporter.py:82-85](), [semantica/export/parquet_exporter.py:118-147]() |

The module descriptions identify Arrow as compatible with Pandas and DuckDB, and Parquet as compatible with analytics systems including pandas, Spark, Snowflake, BigQuery, and Databricks [semantica/export/arrow_exporter.py:8-15](), [semantica/export/parquet_exporter.py:8-17]().

Sources: [semantica/export/arrow_exporter.py:8-15](), [semantica/export/arrow_exporter.py:46-91](), [semantica/export/arrow_exporter.py:146-194](), [semantica/export/parquet_exporter.py:8-17](), [semantica/export/parquet_exporter.py:41-85](), [semantica/export/parquet_exporter.py:94-147]()

---

### Graph, Database & Tabular Exporters

- **`LPGExporter`** (`[semantica/export/lpg_exporter.py:33-33]()`) generates Cypher queries for graph databases such as Neo4j and Memgraph. Its `export()` method calls `_generate_cypher_queries()` and writes the resulting queries to a file; the generation path validates and normalizes graph payloads before generating indexes and node queries [semantica/export/lpg_exporter.py:33-50](), [semantica/export/lpg_exporter.py:87-141](), [semantica/export/lpg_exporter.py:143-183]().
- **`ArangoAQLExporter`** (`[semantica/export/arango_aql_exporter.py:37-37]()`) generates AQL `INSERT` statements for vertex and edge collections. Its constructor accepts collection names and a batch size; `export()` allows collection-name overrides and writes generated statements to a file [semantica/export/arango_aql_exporter.py:37-58](), [semantica/export/arango_aql_exporter.py:60-105](), [semantica/export/arango_aql_exporter.py:107-164]().
- **`GraphExporter`** (`[semantica/export/graph_exporter.py:46-46]()`) supports JSON, GraphML, GEXF, and DOT. Its `export()` method dispatches to format-specific private methods and rejects unsupported formats [semantica/export/graph_exporter.py:108-139](), [semantica/export/graph_exporter.py:163-188]().
- **`Neo4jCSVExporter`** (`[semantica/export/neo4j_csv_exporter.py:47-47]()`) writes deterministic node and relationship files (`nodes.csv` and `relationships.csv`) for Neo4j's offline bulk importer (`neo4j-admin database import`), reusing existing node IDs or deriving deterministic ones [semantica/export/neo4j_csv_exporter.py:47-74](), [semantica/export/neo4j_csv_exporter.py:159-188]().
- **`CSVExporter`** (`[semantica/export/csv_exporter.py:51-51]()`) accepts a list of records for one CSV file or a dictionary of list-valued groups for multiple files. Its configuration includes delimiter, encoding, and header control [semantica/export/csv_exporter.py:51-75](), [semantica/export/csv_exporter.py:77-115](), [semantica/export/csv_exporter.py:117-155]().
- **`JSONExporter`** (`[semantica/export/json_exporter.py:85-85]()`) handles JSON and JSON-LD output and exposes options for indentation, ASCII escaping, format, metadata, and provenance [semantica/export/json_exporter.py:85-108](), [semantica/export/json_exporter.py:110-158]().
- **`YAMLExporter`, `VectorExporter`, `DistanceExporter`, and `ReportGenerator`** are included in the package’s exporter inventory. The package and methods module describe semantic-network/schema YAML, vector formats, distance output, and reports [semantica/export/__init__.py:79-118](), [semantica/export/methods.py:31-34](), [semantica/export/methods.py:40-44](), [semantica/export/methods.py:53-57]().

Sources: [semantica/export/lpg_exporter.py:33-50](), [semantica/export/lpg_exporter.py:87-183](), [semantica/export/arango_aql_exporter.py:37-105](), [semantica/export/arango_aql_exporter.py:107-164](), [semantica/export/graph_exporter.py:108-188](), [semantica/export/neo4j_csv_exporter.py:47-74](), [semantica/export/neo4j_csv_exporter.py:159-188](), [semantica/export/__init__.py:64-71](), [semantica/export/__init__.py:79-140](), [semantica/export/csv_exporter.py:51-155](), [semantica/export/json_exporter.py:85-158](), [semantica/export/methods.py:31-57]()

---

## Implementation Details & Data Flow

### Data Flow: Knowledge Graph to ArangoDB AQL

`ArangoAQLExporter.export()` (`[semantica/export/arango_aql_exporter.py:107-107]()`) ensures the output directory exists, starts progress tracking, resolves and validates collection-name overrides, calls `_generate_aql_statements()`, writes the generated statements, and records completion or failure in the progress tracker [semantica/export/arango_aql_exporter.py:107-176](). The class documentation describes generated AQL `INSERT` statements for vertex and edge collections and support for batching [semantica/export/arango_aql_exporter.py:37-58]().

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Exp as "semantica/export/arango_aql_exporter.py:ArangoAQLExporter"
    participant PT as "ProgressTracker"
    participant FS as "Output file"

    App->>Exp: "export(knowledge_graph, file_path)"
    Exp->>PT: "start_tracking"
    Exp->>Exp: "resolve collection overrides"
    Exp->>Exp: "_generate_aql_statements"
    Exp->>FS: "write generated statements"
    Exp->>PT: "stop_tracking completed"
    Exp-->>App: "return"
```

Sources: [semantica/export/arango_aql_exporter.py:37-58](), [semantica/export/arango_aql_exporter.py:107-176]()

---

### JSON and JSON-LD Export Details

`JSONExporter` supports JSON and JSON-LD output, configurable formatting, and metadata and provenance options [semantica/export/json_exporter.py:85-108](), [semantica/export/json_exporter.py:110-158]().

- **Stable document identifiers:** `_content_iri()` (`[semantica/export/json_exporter.py:43-43]()`) hashes canonicalized JSON content, using sorted keys and `default=str`, to produce an IRI based on exported content [semantica/export/json_exporter.py:43-63]().
- **JSON-LD document detection:** `_is_jsonld_document()` (`[semantica/export/json_exporter.py:66-66]()`) identifies a dictionary containing `@context` [semantica/export/json_exporter.py:66-82]().
- **Vocabulary mapping:** `semantica-ns.ttl` declares `sem:KnowledgeGraph` as the document-level type and documents the JSON-LD terms used for entities, relationships, export time, and format [semantica/ontology/vocabulary/semantica-ns.ttl:36-41](), [semantica/ontology/vocabulary/semantica-ns.ttl:107-137]().

Sources: [semantica/export/json_exporter.py:43-82](), [semantica/export/json_exporter.py:85-158](), [semantica/ontology/vocabulary/semantica-ns.ttl:36-41](), [semantica/ontology/vocabulary/semantica-ns.ttl:107-137]()

---

### Endpoint Name Canonicalization & Backend Compatibility

Exporters (`LPGExporter`, `JSONExporter`, `RDFExporter`, `CSVExporter`, `ArrowExporter`, etc.) rely on `endpoint_names.py` utilities to resolve relationship source and target endpoints seamlessly across multiple backend naming conventions (`source_id`, `source`, `start_node_id`, `start_id`, `target_id`, `target`, `end_node_id`, `end_id`) [semantica/export/endpoint_names.py:1-40](), [tests/export/test_lpg_exporter_endpoint_names.py:1-53](), [tests/export/test_jsonld_endpoint_names.py:1-34](), [tests/export/test_rdf_exporter_endpoint_names.py:1-68]().

- **Endpoint Resolution:** `first_set_id()` and `canonical_endpoints()` inspect relationship dictionaries in precedence order, correctly falling back across aliases while preserving zero values (`0`) and unset status [semantica/export/endpoint_names.py:1-50](), [tests/export/test_lpg_exporter_endpoint_names.py:68-87]().

Sources: [semantica/export/endpoint_names.py:1-50](), [tests/export/test_lpg_exporter_endpoint_names.py:1-87](), [tests/export/test_jsonld_endpoint_names.py:1-34](), [tests/export/test_rdf_exporter_endpoint_names.py:1-68]()

---

### Nested Confidence Resolution

Decisions added via `ContextGraph.add_decision` store confidence under `properties["confidence"]` rather than at the entity root level [tests/export/test_nested_confidence_export.py:1-10](). Exporters like `GraphExporter`, `CSVExporter`, and `ArrowExporter` resolve this nested value correctly during export [tests/export/test_nested_confidence_export.py:48-88]().

Sources: [tests/export/test_nested_confidence_export.py:1-88]()

---

### Distance and Proximity Export

`DistanceExporter` is included in the package’s export class inventory, and the methods module lists distance export as part of the supported export approaches [semantica/export/__init__.py:131-140](), [semantica/export/methods.py:134-153]().

Sources: [semantica/export/__init__.py:131-140](), [semantica/export/methods.py:134-153]()

---

## Vocabulary Consistency: `semantica-ns` Ontology

The vocabulary file declares the Semantica namespace as an OWL ontology and states that its terms correspond to terms emitted by exporters and provenance code [semantica/ontology/vocabulary/semantica-ns.ttl:8-18]().

| Term | RDF type | Documented role |
|---|---|---|
| `sem:Entity` | `owl:Class` | Default type used when an extracted entity has no source type [semantica/ontology/vocabulary/semantica-ns.ttl:20-27]() |
| `sem:Relationship` | `owl:Class` | Reified relationship representation in JSON-LD [semantica/ontology/vocabulary/semantica-ns.ttl:29-34]() |
| `sem:KnowledgeGraph` | `owl:Class` | Document-level type for a JSON-LD graph export [semantica/ontology/vocabulary/semantica-ns.ttl:36-41]() |
| `sem:text` | `owl:DatatypeProperty` | Surface text of an extracted entity [semantica/ontology/vocabulary/semantica-ns.ttl:43-52]() |
| `sem:confidence` | `owl:DatatypeProperty` | Confidence value with `xsd:decimal` range [semantica/ontology/vocabulary/semantica-ns.ttl:54-67]() |
| `sem:source`, `sem:target` | `owl:ObjectProperty` | Subject and object entities of a reified relationship [semantica/ontology/vocabulary/semantica-ns.ttl:86-96]() |
| `sem:entities`, `sem:relationships` | `owl:ObjectProperty` | Entity and relationship collections in an exported graph document [semantica/ontology/vocabulary/semantica-ns.ttl:107-119]() |
| `sem:exportedAt` | `owl:DatatypeProperty` | Export timestamp with `xsd:dateTimeStamp` range [semantica/ontology/vocabulary/semantica-ns.ttl:121-129]() |
| `sem:format` | `owl:DatatypeProperty` | Serialization-format label on a JSON-LD document [semantica/ontology/vocabulary/semantica-ns.ttl:131-137]() |
| `sem:numEntities` | `owl:DatatypeProperty` | Entity count from graph construction [semantica/ontology/vocabulary/semantica-ns.ttl:139-151]() |

`rdf_exporter.py` defines the namespace base `https://semantica.dev/ns#`, default entity and relationship types, and the decimal datatype used for confidence values [semantica/export/rdf_exporter.py:51-73]().

Sources: [semantica/ontology/vocabulary/semantica-ns.ttl:8-18](), [semantica/ontology/vocabulary/semantica-ns.ttl:20-151](), [semantica/export/rdf_exporter.py:51-73]()

---

# Summary

`semantica.export` provides multiple serialization paths for knowledge graphs and related data, including RDF/OWL, JSON/JSON-LD, CSV, graph formats, database import formats, Arrow, Parquet, YAML, vector data, distance data, and reports [semantica/export/__init__.py:1-7](), [semantica/export/__init__.py:64-140](). Format-specific classes handle exporter behavior, while `methods.py` documents functional export wrappers and method lookup [semantica/export/methods.py:141-153](). The `semantica-ns` vocabulary defines terms used in Semantica RDF and JSON-LD output [semantica/ontology/vocabulary/semantica-ns.ttl:8-18]().

Sources: [semantica/export/__init__.py:1-7](), [semantica/export/__init__.py:64-140](), [semantica/export/methods.py:141-153](), [semantica/ontology/vocabulary/semantica-ns.ttl:8-18]()

---

# Page: Visualization (semantica.visualization)

# Visualization (semantica.visualization)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [semantica/kg/_graph_view.py](semantica/kg/_graph_view.py)
- [semantica/kg/centrality_calculator.py](semantica/kg/centrality_calculator.py)
- [semantica/kg/community_detector.py](semantica/kg/community_detector.py)
- [semantica/visualization/config.py](semantica/visualization/config.py)
- [tests/kg/test_context_graph_edge_type_index.py](tests/kg/test_context_graph_edge_type_index.py)

</details>



The `semantica.visualization` module provides a comprehensive suite for rendering Knowledge Graphs, ontologies, embedding spaces, and temporal data as interactive HTML or static images. It serves as a standalone visualization engine that delivers detailed insights into knowledge artifacts without requiring the full `semantica-explorer` server [semantica/visualization/__init__.py:1-7](), [semantica/visualization/__init__.py:66-73]().

---

## Architecture and Data Flow

The visualization layer acts as a bridge between the internal graph representation (such as dictionaries or `KnowledgeGraph` objects) and the visual presentation space. It features a normalization layer that reconciles diverse input formats—including duck-typed objects and canonical dictionaries—making them compatible with the layout algorithms and rendering engines.

### High-Level Data Flow

```mermaid
graph TD
    UserRequest[""User visualization request""]
    DataInput[""Input Data (KnowledgeGraph, Ontology, Embeddings, Temporal Graph)""]
    Normalize[""_normalize_graph / _normalize_input""]
    Visualizer[""Specific Visualizer Class""]
    Layout[""Layout Algorithms (ForceDirectedLayout, HierarchicalLayout, CircularLayout)""]
    Render[""Rendering Engine (Plotly, Matplotlib, Graphviz)""]
    Output[""Output Formats (Interactive HTML, PNG, SVG, DOT)""]

    UserRequest --> DataInput
    DataInput --> Normalize
    Normalize --> Visualizer
    Visualizer --> Layout
    Layout --> Render
    Render --> Output
```
Sources: [semantica/visualization/kg_visualizer.py:130-186](), [semantica/visualization/utils/layout_algorithms.py:1-53](), [semantica/visualization/ontology_visualizer.py:107-120]()

---

## Natural Language to Code Entity Space Mappings

### Diagram 1: Visualizer Selection Space

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A[""Visualize Knowledge Graph""]
        B[""Project Embeddings""]
        C[""Show Temporal Changes""]
        D[""Explore Ontology""]
        E[""Run Graph Analytics""]
        F[""View Semantic Network""]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        A --> KG["KGVisualizer"]
        B --> EV["EmbeddingVisualizer"]
        C --> TV["TemporalVisualizer"]
        D --> OV["OntologyVisualizer"]
        E --> AV["AnalyticsVisualizer"]
        F --> SNV["SemanticNetworkVisualizer"]
    end
```
Sources: [semantica/visualization/kg_visualizer.py:17-27](), [semantica/visualization/embedding_visualizer.py:67-99](), [semantica/visualization/temporal_visualizer.py:53-65](), [semantica/visualization/ontology_visualizer.py:73-82](), [semantica/visualization/analytics_visualizer.py:58-67](), [semantica/visualization/semantic_network_visualizer.py:51-56]()

### Diagram 2: Sub-Component and Algorithm Binding Space

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A1[""Compute Node Spring Layout""]
        A2[""Perform Dimensionality Reduction""]
        A3[""Build Temporal Dashboard""]
        A4[""Export Graphviz DOT""]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        A1 --> LA["ForceDirectedLayout, HierarchicalLayout, CircularLayout"]
        A2 --> DR["PCA, TSNE, umap"]
        A3 --> TD["TemporalVisualizer.visualize_temporal_dashboard()"]
        A4 --> GV["OntologyVisualizer._check_dependencies"]
    end
```
Sources: [semantica/visualization/kg_visualizer.py:118-120](), [semantica/visualization/embedding_visualizer.py:49-58](), [semantica/visualization/temporal_visualizer.py:89-140](), [semantica/visualization/ontology_visualizer.py:107-114]()

---

## Key Visualizer Classes

| Class                         | Role                                                                              | Primary Methods                                   | Source                              |
|-------------------------------|-----------------------------------------------------------------------------------|--------------------------------------------------|-----------------------------------|
| `KGVisualizer`                | Interactive knowledge graph rendering including node sizing, centrality, communities | `visualize_network()`, `visualize_communities()`, `visualize_centrality()` | [semantica/visualization/kg_visualizer.py:79-88]()        |
| `OntologyVisualizer`          | Visualizes ontologies: class hierarchies, property graphs, metrics, structure     | `visualize_hierarchy()`, `visualize_properties()`, `visualize_metrics()` | [semantica/visualization/ontology_visualizer.py:73-82]()  |
| `EmbeddingVisualizer`         | Visualization for vector embeddings using dimensionality reduction and clustering | `visualize_2d_projection()`, `visualize_3d_projection()`, `visualize_clustering()` | [semantica/visualization/embedding_visualizer.py:67-99]() |
| `TemporalVisualizer`          | Temporal knowledge graph visualization: timelines, snapshots, metrics over time   | `visualize_temporal_dashboard()`, `visualize_timeline()` | [semantica/visualization/temporal_visualizer.py:53-65]()  |
| `AnalyticsVisualizer`         | Graph analytics visualizations: centrality rankings, degree distributions          | `visualize_centrality_rankings()`, `visualize_degree_distribution()` | [semantica/visualization/analytics_visualizer.py:58-67]() |
| `SemanticNetworkVisualizer`  | Visualizations for semantic networks extracted from text: network structure, node/edge types | `visualize_network()`, `visualize_node_types()`, `visualize_edge_types()` | [semantica/visualization/semantic_network_visualizer.py:51-56]() |

Sources: [semantica/visualization/__init__.py:11-48](), [semantica/visualization/kg_visualizer.py:79-88](), [semantica/visualization/ontology_visualizer.py:73-82](), [semantica/visualization/embedding_visualizer.py:67-99](), [semantica/visualization/temporal_visualizer.py:53-65](), [semantica/visualization/analytics_visualizer.py:58-67](), [semantica/visualization/semantic_network_visualizer.py:51-56]()

---

## KGVisualizer and Layout Algorithms

`KGVisualizer` is the central class for knowledge graph visualization, supporting multiple graph layout algorithms [semantica/visualization/kg_visualizer.py:79-121]():
- `ForceDirectedLayout`: Physics-inspired spring model for positioning nodes.
- `HierarchicalLayout`: Layered tree-like structure suitable for taxonomies.
- `CircularLayout`: Arranges nodes along a circle.

### Input Normalization Pipeline

```mermaid
sequenceDiagram
    participant User
    participant KGVis as KGVisualizer
    participant Normalize as _normalize_graph()
    participant LayoutAlg as LayoutAlgorithms
    participant Plotly as PlotlyRenderer

    User->>KGVis: visualize_network(graph, layout)
    KGVis->>Normalize: _normalize_graph(graph)
    Normalize-->>KGVis: normalized_graph
    KGVis->>LayoutAlg: compute node positions
    LayoutAlg-->>KGVis: node coordinates
    KGVis->>Plotly: export_plotly_figure()
    Plotly-->>User: interactive HTML or static image
```
Sources: [semantica/visualization/kg_visualizer.py:79-183](), [semantica/visualization/utils/layout_algorithms.py:1-53]()

---

## EmbeddingVisualizer: Dimensionality Reduction and Clustering

`EmbeddingVisualizer` reduces high-dimensional vector embeddings into 2D or 3D spaces [semantica/visualization/embedding_visualizer.py:67-76]():
- **UMAP**: Preserves local and global structure [semantica/visualization/embedding_visualizer.py:56-58]().
- **t-SNE (`TSNE`)**: Highlights local clusters [semantica/visualization/embedding_visualizer.py:49-53]().
- **PCA (`PCA`)**: Linear variance-based projection [semantica/visualization/embedding_visualizer.py:49-53]().

Optional dependencies like `umap-learn` and `scikit-learn` are checked dynamically at runtime via `_check_dependencies()` [semantica/visualization/embedding_visualizer.py:101-112](), [tests/visualization/test_optional_dependencies.py:36-47]().

Sources: [semantica/visualization/embedding_visualizer.py:67-181](), [tests/visualization/test_optional_dependencies.py:36-47]()

---

## OntologyVisualizer: Class Hierarchies and Properties

`OntologyVisualizer` handles ontology representations, offering:
- Class hierarchy tree visualization with Graphviz DOT export [semantica/visualization/ontology_visualizer.py:122-131]().
- Property graphs showing domain and range mappings [semantica/visualization/ontology_visualizer.py:25]().
- Ontology structure networks [semantica/visualization/ontology_visualizer.py:26]().
- Class-property relationship matrices [semantica/visualization/ontology_visualizer.py:27]().

Graphviz is required for DOT format output, while Plotly handles interactive rendering [semantica/visualization/ontology_visualizer.py:107-120](), [tests/visualization/test_optional_dependencies.py:49-66]().

Sources: [semantica/visualization/ontology_visualizer.py:73-187](), [tests/visualization/test_optional_dependencies.py:49-66]()

---

## TemporalVisualizer: Visualizing Bi-temporal Graphs Over Time

`TemporalVisualizer` supports temporal knowledge graphs, rendering entity and relationship lifespans [semantica/visualization/temporal_visualizer.py:53-65](). It provides timeline views, temporal network dynamics, snapshot comparisons, and analytics metrics evolution over time [semantica/visualization/temporal_visualizer.py:58-165]().

Sources: [semantica/visualization/temporal_visualizer.py:53-140]()

---

## SemanticNetworkVisualizer and AnalyticsVisualizer

`SemanticNetworkVisualizer` renders networks derived from unstructured text, supporting `SemanticNetwork` dataclasses and dictionaries [semantica/visualization/semantic_network_visualizer.py:51-147](). 

`AnalyticsVisualizer` handles centrality rankings, community structures, degree distributions, and graph metrics dashboards [semantica/visualization/analytics_visualizer.py:58-67]().

Sources: [semantica/visualization/semantic_network_visualizer.py:51-147](), [semantica/visualization/analytics_visualizer.py:58-67]()

---

## Static vs Interactive Rendering

Visualizers support multiple output targets:
- **Interactive**: Dynamic HTML using Plotly (`export_plotly_figure()`) [semantica/visualization/config.py:1-37]().
- **Static Images**: PNG, SVG, PDF generated via Matplotlib (`export_matplotlib_figure()`).
- **DOT Export**: Hierarchical structures for Graphviz `.dot` files [semantica/visualization/ontology_visualizer.py:122-131]().

Missing dependencies trigger a `ProcessingError` with installation guidance (`pip install 'semantica[viz]'`) [semantica/visualization/kg_visualizer.py:124-129]().

Sources: [semantica/visualization/kg_visualizer.py:124-129](), [semantica/visualization/ontology_visualizer.py:107-120](), [semantica/visualization/config.py:1-37]()

---

# Page: Core Infrastructure & Utilities

# Core Infrastructure & Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [semantica/__init__.py](semantica/__init__.py)
- [semantica/core/orchestrator.py](semantica/core/orchestrator.py)
- [semantica/server.py](semantica/server.py)
- [tests/core/test_build_knowledge_base_repeat.py](tests/core/test_build_knowledge_base_repeat.py)
- [tests/test_server_build.py](tests/test_server_build.py)

</details>



The **Core Infrastructure & Utilities** page provides a high-level overview of the foundational modules that underpin the entire Semantica framework [semantica/core/orchestrator.py:1-25](). This includes the central orchestrator (`Semantica`), configuration management (`ConfigManager`), lifecycle tracking (`LifecycleManager`), plugin and method registries (`PluginRegistry`) [semantica/core/orchestrator.py:38-90](), shared helper utilities and exception hierarchies (`SemanticaError`), and the unified LLM provider abstraction layer. 

As a parent overview page, this section introduces the core services and outlines their responsibilities. For deep technical details, implementation specifics, and advanced usage, please refer to the respective child pages.

---

### Core Architecture Overview

At the heart of semantica's infrastructure is the `Semantica` orchestrator class, which serves as the primary API entry point and coordinates the operation of all major subsystems [semantica/core/orchestrator.py:38-56](). The orchestrator internally manages configuration via `ConfigManager`, tracks system lifecycle using `LifecycleManager`, and supports runtime extensibility through `PluginRegistry` [semantica/core/orchestrator.py:68-91]().

Title: Core Infrastructure Architecture Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A[""Build a Knowledge Base""]
        B[""Check System Health""]
        C[""Run Extraction Pipeline""]
    end

    subgraph "CodeEntitySpace"
        direction TB
        Orchestrator["Semantica<br/>[semantica/core/orchestrator.py:38]"]
        Config["ConfigManager<br/>[semantica/core/config_manager.py:1]"]
        Lifecycle["LifecycleManager<br/>[semantica/core/lifecycle.py]"]
        Registry["PluginRegistry<br/>[semantica/core/plugin_registry.py]"]

        Orchestrator -->|loads| Config
        Orchestrator -->|monitors| Lifecycle
        Orchestrator -->|loads custom logic| Registry
    end

    A --> Orchestrator
    B --> Lifecycle
    C --> Orchestrator
```
Sources: [semantica/core/orchestrator.py:38-91](), [semantica/core/config_manager.py:1-30]()

---

## 7.1 Core Orchestrator & Configuration (`semantica.core`)

The core orchestrator module provides the backbone for the entire framework’s execution [semantica/core/orchestrator.py:1-25](). The primary `Semantica` class offers a unified interface to initialize the system, configure modules, manage lifecycle states, and coordinate plugins [semantica/core/orchestrator.py:38-91](). 

The `ConfigManager` supports deep configuration loading and merging from diverse sources including Python dictionaries, YAML/JSON files, and environment variables (`SEMANTICA_` prefix) with priority management [semantica/core/config_manager.py:1-60](). The `LifecycleManager` governs framework states across initialization, execution, shutdown, and error handling phases. Submodule access across the codebase leverages the lazy `_ModuleProxy` pattern implemented in `semantica/__init__.py` [semantica/__init__.py:48-68]().

For comprehensive details on these subsystems, their APIs, and TOML config loading conventions, see [Core Orchestrator & Configuration (semantica.core)](#7.1).

Sources: [semantica/core/orchestrator.py:1-91](), [semantica/core/config_manager.py:1-60](), [semantica/__init__.py:48-68]()

---

## 7.2 Utilities & Shared Infrastructure (`semantica.utils`)

Semantica's utilities module centralizes common helper functions, error abstractions, logging configuration, validators, and progress tracking tools that are used broadly across the codebase [semantica/utils/__init__.py:1-38]().

Title: Utility and Exception Execution Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1[""Clean messy input text""]
        NL2[""Track execution progress""]
        NL3[""Raise configuration error""]
    end

    subgraph "CodeEntitySpace"
        direction TB
        Helpers["clean_text() / merge_dicts()<br/>[semantica/utils/helpers.py]"]
        Progress["get_progress_tracker()<br/>[semantica/utils/progress_tracker.py]"]
        Exceptions["ConfigurationError<br/>[semantica/utils/exceptions.py]"]
    end

    NL1 --> Helpers
    NL2 --> Progress
    NL3 --> Exceptions
```
Sources: [semantica/utils/helpers.py:1-40](), [semantica/utils/progress_tracker.py:1-50](), [semantica/utils/exceptions.py:1-40]()

Key utilities include:
- The error hierarchy rooted at `SemanticaError` provides standardized exceptions with rich context for validation, processing, and configuration faults [semantica/utils/exceptions.py:1-60]().
- Progress tracking, accessed via `get_progress_tracker()`, allows components to report operation progress with pluggable backends [semantica/core/orchestrator.py:110-114]().
- Helper functions offer text cleaning (`clean_text`), data formatting, hash generation, and deep dictionary merging (`merge_dicts`) [semantica/utils/helpers.py:1-50]().
- Validators protect system integrity by verifying schema adherence and configuration correctness before actions.

For a detailed exploration of utility functions, error types, validators, logging setup, and progress tracking backends, see [Utilities & Shared Infrastructure (semantica.utils)](#7.2).

Sources: [semantica/utils/helpers.py:1-50](), [semantica/utils/exceptions.py:1-60](), [semantica/core/orchestrator.py:110-114]()

---

## 7.3 LLM Provider Abstraction (`semantica.llms`)

To harness the power of Large Language Models across various cloud and local runtimes, Semantica defines a unified abstraction for LLM providers. This layer supports switching seamlessly between multiple backends—such as OpenAI, Groq, Anthropic, Gemini, Ollama, LiteLLM, DeepSeek, Novita, and HuggingFace—while guaranteeing consistent structured output formats and provenance metadata.

Core features of this abstraction include:
- Structured output enforcement with typed schemas (`generate_with_schema()`) to convert LLM responses directly into graph data.
- Provenance tracking to securely record prompt and response lineage.
- Robust JSON repair mechanisms to recover from malformed or partial outputs, enhancing reliability during semantic extraction.

| Provider       | Implementation          | Role                                  |
|----------------|-------------------------|---------------------------------------|
| OpenAI         | `OpenAIProvider`        | Standard cloud GPT model integration  |
| Groq           | `GroqProvider`          | High-speed local/LPU inference        |
| Anthropic      | `AnthropicProvider`     | Claude series language models         |
| LiteLLM        | `LiteLLMProvider`       | Universal proxy for multi-provider routing |
| Instructor     | Structured extraction   | Guaranteed schema-compliant outputs   |

This abstraction empowers the framework to leverage diverse LLM models suited to specific use cases and deployment constraints without changing downstream code.

For an in-depth discussion of the `LLMProvider` interface, implementations, and helper functions, see [LLM Provider Abstraction (semantica.llms)](#7.3).

Sources: [semantica/core/orchestrator.py:1-46]()

---

By consolidating these foundational services and abstractions, the Core Infrastructure & Utilities layer ensures that all Semantica subsystems operate on a stable, unified platform that supports extensibility, reproducibility, and robustness. For detailed deep-dives into each sub-module, please explore the linked child pages.

---

# Page: Core Orchestrator & Configuration (semantica.core)

# Core Orchestrator & Configuration (semantica.core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [semantica/__init__.py](semantica/__init__.py)
- [semantica/conflicts/config.py](semantica/conflicts/config.py)
- [semantica/core/orchestrator.py](semantica/core/orchestrator.py)
- [semantica/deduplication/config.py](semantica/deduplication/config.py)
- [semantica/embeddings/config.py](semantica/embeddings/config.py)
- [semantica/export/config.py](semantica/export/config.py)
- [semantica/ingest/config.py](semantica/ingest/config.py)
- [semantica/kg/config.py](semantica/kg/config.py)
- [semantica/normalize/config.py](semantica/normalize/config.py)
- [semantica/ontology/config.py](semantica/ontology/config.py)
- [semantica/parse/config.py](semantica/parse/config.py)
- [semantica/semantic_extract/config.py](semantica/semantic_extract/config.py)
- [semantica/server.py](semantica/server.py)
- [tests/core/test_build_knowledge_base_repeat.py](tests/core/test_build_knowledge_base_repeat.py)
- [tests/test_server_build.py](tests/test_server_build.py)
- [tests/test_toml_config_loading.py](tests/test_toml_config_loading.py)

</details>



The `semantica.core` module serves as the foundational coordination layer for the entire framework. It manages the application lifecycle, hierarchical configuration loading with environment variable overrides, per-module configuration conventions, extension registries, and optimizes startup overhead using lazy-loading proxies.

This page provides an in-depth technical overview of the core orchestrator `Semantica`, the `ConfigManager` for configuration handling, the lifecycle system, plugin and method registries, per-module `config.py` conventions, and the lazy `_ModuleProxy` architecture for efficient imports.

---

## 1. Semantica Orchestrator (`semantica.core.orchestrator.Semantica`)

The `Semantica` class is the primary entry point for end-to-end orchestration of the framework. It manages the lifecycle of all internal subsystems, coordinates the flow from raw data ingestion to knowledge graph construction, and exposes flexible API methods for pipeline execution and system status [semantica/core/orchestrator.py:38-116]().

```python
from semantica.core import Semantica

framework = Semantica(config=config)
framework.initialize()

result = framework.build_knowledge_base(
    sources=["doc1.pdf", "doc2.docx"],
    embeddings=True,
    graph=True
)

status = framework.get_status()
framework.shutdown(graceful=True)
```

### Initialization

At instantiation, `Semantica` creates and configures the following core components:

- **ConfigManager**: Loads and validates the global configuration from a dict, file, or environment variables [semantica/core/orchestrator.py:69-78]().
- **LifecycleManager**: Controls system startup, shutdown, and state transitions [semantica/core/orchestrator.py:81-91]().
- **PluginRegistry**: Manages the discovery and loading of runtime plugins [semantica/core/orchestrator.py:82-90]().

Additionally, it configures global provenance storage paths if specified in the config (e.g., `provenance.storage_path`) by calling `ProvenanceManager.set_default_storage_path()` to unify audit trail persistence across all components [semantica/core/orchestrator.py:93-101]().

A global `ProgressTracker` instance is also initialized for progress reporting on long-running tasks [semantica/core/orchestrator.py:109-114]().

### Lazy Initialization of Subsystems via Properties

To avoid upfront heavy imports and improve startup latency, subsystems are lazy-loaded on-demand through property getters that initialize and cache the components when first accessed [semantica/core/orchestrator.py:118-189]():

- `embedding_generator` — initializes `semantica.embeddings.EmbeddingGenerator` with embedding config [semantica/core/orchestrator.py:118-134]()
- `reasoner` — provides a `GraphReasoner` instance for knowledge graph inference [semantica/core/orchestrator.py:137-151]()
- `graph_builder` — loads `GraphBuilder` for knowledge graph assembly [semantica/core/orchestrator.py:154-170]()
- `document_parser` — initializes `DocumentParser` for document content extraction [semantica/core/orchestrator.py:173-189]()

### Key Orchestration Methods

| Method | Description |
| :------ | :---------- |
| `initialize()` | Performs system startup, transitioning the lifecycle state to READY and running startup hooks [semantica/core/orchestrator.py:58-116]() |
| `build_knowledge_base(sources, **kwargs)` | Coordinates the entire pipeline from ingestion through KG construction, optionally including embedding generation and graph storage [semantica/core/orchestrator.py:38-170]() |
| `run_pipeline(pipeline, data)` | Runs an existing pipeline with supplied data inputs [semantica/core/orchestrator.py:38-116]() |
| `get_status()` | Returns current system health, lifecycle state, and component status [semantica/core/orchestrator.py:38-116]() |

### Diagram: Orchestrator Initialization and Lazy Subsystem Access

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_INIT[""Initialize Semantica framework with config""]
        NL_EMB[""Get embedding generator instance""]
    end

    subgraph "Code Entity Space (semantica.core.orchestrator)"
        NL_INIT --> S_INIT["Semantica.__init__()"]
        S_INIT --> CM["ConfigManager()"]
        S_INIT --> LM["LifecycleManager()"]
        S_INIT --> PR["PluginRegistry()"]

        NL_EMB --> PROP["Semantica.embedding_generator"]
        PROP --> IMP["from ..embeddings import EmbeddingGenerator"]
        IMP --> EG["EmbeddingGenerator(config=self.config.get('embedding', {}))"]
    end
```

Sources: [semantica/core/orchestrator.py:38-189]()

---

## 2. Configuration Management (`ConfigManager`) & TOML Loading

`ConfigManager` is responsible for loading, merging, validating, and managing the entire framework configuration [semantica/core/config_manager.py:1-658](). It supports loading from YAML or JSON files, dictionaries, and environment variables prefixed with `SEMANTICA_` [semantica/core/config_manager.py:71-189]().

### Configuration Loading & Merging

The `Config` class builds the final configuration dictionary by merging these sources in order of precedence:

- Defaults (internal `DEFAULT_CONFIG`) [semantica/core/config_manager.py:122-122]()
- Configuration dictionary passed in [semantica/core/config_manager.py:125-126]()
- Keyword arguments [semantica/core/config_manager.py:128-130]()
- Environment variable overrides [semantica/core/config_manager.py:101-101]()

Merging is done with deep recursive merges to allow partial overrides at nested levels [semantica/core/config_manager.py:106-132]().

### TOML Parsing via Standard Library `tomllib`

Per-module config classes (such as `GraphStoreConfig`, `TripletStoreConfig`, `VectorStoreConfig`, `ParseConfig`, `KGConfig`, `ExportConfig`, etc.) utilize Python's standard library `tomllib` to load `.toml` configuration files from binary file handles [tests/test_toml_config_file_is_applied:1-86](), [semantica/parse/config.py:73-82](), [semantica/kg/config.py:83-92](), [semantica/export/config.py:76-85](). 

### Environment Variable Overrides

Environment variables starting with `SEMANTICA_` override and update the configuration dynamically [semantica/core/config_manager.py:161-189]().

- Variable names are normalized by stripping prefix, lowercasing, and replacing double underscores with dots to navigate nested configuration keys [semantica/core/config_manager.py:161-189]().
- Values are parsed as JSON first to support complex types and fallback to automatic conversion to int, float, or bool as needed [semantica/core/config_manager.py:161-189]().
- Example:

```bash
export SEMANTICA_PROCESSING__BATCH_SIZE=64
export SEMANTICA_LLM_PROVIDER__MODEL=gpt-4o
```

Sources: [semantica/core/config_manager.py:1-189](), [tests/test_toml_config_file_is_applied:1-86](), [semantica/parse/config.py:73-82](), [semantica/kg/config.py:83-92](), [semantica/export/config.py:76-85]()

---

## 3. Per-Module Configuration Conventions

Within the Semantica codebase, individual submodules such as `semantica.kg`, `semantica.parse`, `semantica.ontology`, and others provide a local `config.py` module that exposes local configuration management classes [semantica/ingest/config.py:46-56](), [semantica/kg/config.py:46-63](), [semantica/parse/config.py:46-55](), [semantica/ontology/config.py:46-55]() containing default parameter dictionaries and validation rules [semantica/kg/config.py:53-60]().

These local settings ingress and harmonize with the global `ConfigManager` structure for their operation. This allows each module to have sane defaults and isolate config validation, while still participating in the central configuration ecosystem.

Example modules implementing this pattern:
- `semantica.ingest.config` [semantica/ingest/config.py:1-207]()
- `semantica.kg.config` [semantica/kg/config.py:1-189]()
- `semantica.parse.config` [semantica/parse/config.py:1-169]()
- `semantica.ontology.config` [semantica/ontology/config.py:1-170]()
- `semantica.conflicts.config` [semantica/conflicts/config.py:1-169]()

Sources: [semantica/ingest/config.py:1-207](), [semantica/kg/config.py:1-189](), [semantica/parse/config.py:1-169](), [semantica/ontology/config.py:1-170](), [semantica/conflicts/config.py:1-169]()

---

## 4. Lifecycle & State Management (`LifecycleManager`)

`LifecycleManager` provides a robust lifecycle and state machine framework that governs the initialization, running, and shutdown states of Semantica [semantica/core/__init__.py:19-22]().

### System States

The system transitions through defined lifecycle states and health statuses [semantica/core/__init__.py:52-52]():
- `SystemState`: INITIALIZING, READY, RUNNING, STOPPING, STOPPED, ERROR
- `HealthStatus`: HEALTHY, DEGRADED, UNHEALTHY

### Lifecycle Hooks & Priority

- **Startup Hooks:** Registered via component registration and startup hook mechanisms, executed in priority order [semantica/core/__init__.py:19-22]().
- **Shutdown Hooks:** Executed during shutdown sequences to ensure graceful cleanup of resources [semantica/core/__init__.py:21-21]().

### Health Monitoring

Registered components can provide health checks [semantica/core/__init__.py:22-22](). The lifecycle manager aggregates these into a health summary with component statuses, timestamps, and overall system health.

### Diagram: Lifecycle State Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_START[""System is starting""]
        NL_READY[""System is idle or ready""]
        NL_RUN[""System is processing pipeline""]
    end

    subgraph "Code Entity Space (semantica.core.lifecycle)"
        NL_START --> LS_INIT["SystemState.INITIALIZING"]
        NL_READY --> LS_READY["SystemState.READY"]
        NL_RUN --> LS_RUN["SystemState.RUNNING"]

        LS_INIT -- "startup_hooks" --> LS_READY
        LS_READY -- "Semantica.build_knowledge_base()" --> LS_RUN
    end
```

Sources: [semantica/core/lifecycle.py:1-270](), [semantica/core/__init__.py:52-52]()

---

## 5. Extension Systems: Registries

Semantica supports extensibility through dedicated registries to decouple runtime loading from static imports [semantica/core/__init__.py:13-15]().

### PluginRegistry

- Handles dynamic discovery and registration of plugins [semantica/core/plugin_registry.py:1-100]()
- Plugins can be registered by name, queried, and loaded on demand [semantica/core/__init__.py:20-20]()

### MethodRegistry

- Provides a global registry for custom orchestration methods callable by name (`method_registry`) [semantica/core/registry.py:1-81]()
- Enables method registration and dispatching dynamically, facilitating custom pipeline logic integration [semantica/core/__init__.py:15-15]()

### Diagram: Registry Dispatch Pattern

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_REQ[""Use the custom ingestion method via registry""]
    end

    subgraph "Code Entity Space (semantica.core.registry)"
        NL_REQ --> PR["PluginRegistry.load_plugin('neo4j_ingestor')"]
        PR --> INST["LoadedPlugin.initialize()"]

        MR["MethodRegistry.register('knowledge_base', 'custom', fast_kb_builder)"]
        INST -- "used by" --> MR
    end
```

Sources: [semantica/core/plugin_registry.py:1-100](), [semantica/core/registry.py:1-81](), [semantica/core/__init__.py:13-30]()

---

## 6. Lazy-Loading Architecture (`_ModuleProxy`)

To optimize framework startup time and manage a large dependency graph, `semantica/__init__.py` employs a lazy-loading pattern utilizing proxy structures [semantica/__init__.py:1-219]().

### Mechanism

- Defers actual module imports until an attribute or submodule is accessed [semantica/__init__.py:1-219]()
- Intercepts attribute access and triggers `importlib.import_module()` on first access [semantica/__init__.py:1-219]()
- Enables a lightweight initial import of `import semantica` without costly submodule imports [semantica/__init__.py:1-219]()

### Impact

- Reduces import-time overhead for CLI tools or scripts that only need a subset of functionality [semantica/__init__.py:1-219]()
- Supports modular development and plugin systems by delaying import until needed [semantica/__init__.py:1-219]()

Sources: [semantica/__init__.py:1-219]()

---

## Summary Diagram: From Natural Language to Core Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Orch[""High-level orchestrator for KG construction""]
        NL_Config[""Load config from YAML/env vars with overrides""]
        NL_Lifecycle[""Manage system startup, shutdown, and health""]
        NL_Plugin[""Register and load runtime plugins""]
        NL_Method[""Register orchestration methods dynamically""]
        NL_Lazy[""Optimize startup with lazy imports""]
    end

    subgraph "Code Entity Space (semantica.core)"
        NL_Orch --> Orch["Semantica (semantica.core.orchestrator.Semantica)"]
        NL_Config --> Conf["ConfigManager (semantica.core.config_manager.ConfigManager)"]
        NL_Lifecycle --> Life["LifecycleManager (semantica.core.lifecycle.LifecycleManager)"]
        NL_Plugin --> Plug["PluginRegistry (semantica.core.plugin_registry.PluginRegistry)"]
        NL_Method --> Meth["MethodRegistry (semantica.core.registry.MethodRegistry)"]
        NL_Lazy --> Lazy["_ModuleProxy (semantica/__init__.py)"]
    end
```

Sources: [semantica/core/orchestrator.py:1-1033](), [semantica/core/config_manager.py:1-658](), [semantica/core/lifecycle.py:1-270](), [semantica/core/plugin_registry.py:1-100](), [semantica/core/registry.py:1-81](), [semantica/__init__.py:1-219]()

---

# Page: Utilities & Shared Infrastructure (semantica.utils)

# Utilities & Shared Infrastructure (semantica.utils)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/provenance.md](docs/reference/provenance.md)
- [docs_check.py](docs_check.py)
- [semantica/context/global_retriever.py](semantica/context/global_retriever.py)
- [semantica/ingest/ssrf.py](semantica/ingest/ssrf.py)
- [semantica/normalize/__init__.py](semantica/normalize/__init__.py)
- [semantica/provenance/bridge_axiom.py](semantica/provenance/bridge_axiom.py)
- [semantica/provenance/manager.py](semantica/provenance/manager.py)
- [semantica/utils/__init__.py](semantica/utils/__init__.py)
- [semantica/utils/exceptions.py](semantica/utils/exceptions.py)
- [semantica/utils/logging.py](semantica/utils/logging.py)
- [tests/cli/test_json_stdout_logging.py](tests/cli/test_json_stdout_logging.py)
- [tests/provenance/test_bridge_axiom.py](tests/provenance/test_bridge_axiom.py)
- [tests/provenance/test_strict_diagnostics.py](tests/provenance/test_strict_diagnostics.py)
- [tests/provenance/test_strict_persistence.py](tests/provenance/test_strict_persistence.py)
- [tests/test_llm_typesafe.py](tests/test_llm_typesafe.py)
- [tests/test_python_support_policy.py](tests/test_python_support_policy.py)

</details>



The `semantica.utils` package provides foundational utilities and shared infrastructure used throughout the Semantica framework. Its scope includes data helpers, error and exception classes, constants definitions, entity ID management, SKOS ontology helpers, custom method handling, data validators, logging setup, progress tracking backend implementations, and SSRF security helpers. This module is a leaf in the module hierarchy, consolidating infrastructure widely reused by domain modules.

---

## 1. Helpers (`semantica.utils.helpers`)

This submodule offers a broad set of common utilities supporting data formatting, normalization, hashing, file handling, string manipulation, dictionary operations, retry decorators, and safe imports. It serves as a utility toolbox to standardize and simplify common programming tasks across Semantica.

### Key Functions & Features

- **Data Formatting:**  
  `format_data(data: Any, format_type: str = "json") -> str` [semantica/utils/helpers.py:78-103]()  
  Supports JSON and YAML serialization (YAML requires `pyyaml` installed). Raises errors for unsupported formats.

- **Text Cleaning:**  
  `clean_text(text: str, preserve_whitespace: bool = False) -> str` [semantica/utils/helpers.py:105-134]()  
  Normalizes whitespace, removes zero-width and BOM characters.

- **Entity Normalization:**  
  `normalize_entities(entities: List[Dict[str, Any]]) -> List[Dict[str, Any]]` [semantica/utils/helpers.py:137-170]()  
  Converts heterogeneous entity representations to a canonical form with consistent keys like `"id"`, `"text"`, and `"type"`.

- **Hashing:**  
  `hash_data(data: Union[str, bytes, Dict[str, Any]]) -> str` [semantica/utils/helpers.py:172-190]()  
  Produces stable SHA-256 hashes for strings, bytes, or dictionaries (serializing dicts with sorted keys).

- **Safe Filename Generation:**  
  `safe_filename(filename: str, max_length: int = 255) -> str` [semantica/utils/helpers.py:192-205]()  
  Strips unsafe characters and truncates for filesystem compatibility.

- **Directory/File Operations:**  
  Includes utilities like `ensure_directory` and JSON file reading/writing helpers.

- **Dictionary Manipulation:**  
  Provides facilities to merge multiple dictionaries deeply, flatten nested dictionaries (`flatten_dict` with key collision checks) [tests/utils/test_utils.py:35-68](), and access or set nested values via dot-separated keys.

- **List Chunking:**  
  Splits iterables into fixed-size chunks (`chunk_list`), useful for batching.

- **Retry Decorator:**  
  `retry_on_error` decorator for retrying flaky operations with delays.

- **Safe Import:**  
  `safe_import` dynamically imports optional modules, gracefully handling `ImportError` or `OSError` [tests/utils/test_utils.py:77-81]().

### Data Normalization and Helper Flow from Natural Language Space

```mermaid
graph TD
    RawNaturalLanguageInput["Raw Natural Language Input"] -->|"raw string"| clean_text["semantica.utils.helpers.clean_text"]
    clean_text -->|"normalized string"| normalize_entities["semantica.utils.helpers.normalize_entities"]
    normalize_entities -->|"canonical entity dict"| get_entity_id["semantica.utils.entity_ids.get_entity_id"]
    get_entity_id -->|"deterministic id"| GraphBuilder["semantica.kg.GraphBuilder"]
```
Sources: `semantica/utils/helpers.py:1-205`, `semantica/utils/entity_ids.py`

---

## 2. Exception Hierarchy (`semantica.utils.exceptions`)

A structured exception hierarchy is defined to support consistent error handling across Semantica's subsystems. All framework errors derive from `SemanticaError`, which adds contextual metadata and error codes for better diagnostics [semantica/utils/exceptions.py:49-121]().

| Exception Class           | Error Code | Description                                              |
|--------------------------|------------|----------------------------------------------------------|
| `SemanticaError`          | `SEM000`   | Base error class for all framework exceptions             |
| `ValidationError`         | `SEM001`   | Errors related to invalid data or schema violations       |
| `TemporalValidationError` | `SEM001T`  | Specialized validation error for temporal inconsistencies |
| `ProcessingError`         | `SEM002`   | Raised during processing stages or pipeline failures      |
| `ConfigurationError`      | `SEM003`   | Raised for invalid or missing configuration               |
| `QualityError`            | `SEM004`   | Data quality gate violations                               |
| `ProvenanceRecordingError`| `SEM005`   | Errors during provenance record creation or update        |

This hierarchy supports mapping of error causes to specific codes and enables layered error handling strategies.

Sources: `semantica/utils/exceptions.py:49-255`, `semantica/utils/__init__.py:61-70`

---

## 3. Progress Tracking (`semantica.utils.progress_tracker`)

Semantica integrates a robust progress tracking subsystem that adapts to various runtime environments such as terminal consoles, Jupyter notebooks, and file logs. It offers modular displays, automatic environment detection, and fine-grained progress updates for tasks spanning ingestion, parsing, analysis, and KG building stages.

### Progress Tracker and Display Backend Dispatch (Natural Language to Code Space)

```mermaid
graph TD
    NaturalLanguageTaskInput["Natural Language Execution Task"] -->|"triggers execution"| track_progress["semantica.utils.progress_tracker.track_progress"]
    track_progress --> ProgressTracker["semantica.utils.progress_tracker.ProgressTracker"]
    ProgressTracker -->|"updates item state"| ConsoleProgressDisplay["semantica.utils.progress_tracker.ConsoleProgressDisplay"]
    ProgressTracker -->|"updates item state"| JupyterProgressDisplay["semantica.utils.progress_tracker.JupyterProgressDisplay"]
    ProgressTracker -->|"updates item state"| FileProgressDisplay["semantica.utils.progress_tracker.FileProgressDisplay"]
```
Sources: `semantica/utils/progress_tracker.py:1-201`, `tests/utils/test_progress_stream.py`

### Key Implementation Details

- **Automatic Module/Submodule Detection:** Uses Python's `inspect` module to identify the current executing context for rich labeling and emoji assignment [semantica/utils/progress_tracker.py:36-47]().

- **Console Display:**  
  `ConsoleProgressDisplay` outputs dynamic progress lines with emoji indicators if supported. It targets `sys.stderr` to avoid corrupting stdout protocols (critical for stdio MCP servers passing JSON-RPC). Thread-safe updates use `threading.Lock` [semantica/utils/progress_tracker.py:144-192]().

- **Jupyter Support:** Conditional `IPython` imports enable widget-style progress bars if in a Jupyter environment unless disabled via `SEMANTICA_DISABLE_JUPYTER_PROGRESS` [semantica/utils/progress_tracker.py:50-101]().

- **Toggle via Environment Variables:**  
  - `SEMANTICA_DISABLE_PROGRESS`: disables all progress output [semantica/utils/progress_tracker.py:58-65]().  
  - `SEMANTICA_FORCE_PROGRESS`: forces progress output even if stdout is non-interactive [semantica/utils/progress_tracker.py:68-75]().

- **Decorator Integration:**  
  A `@track_progress` decorator wraps functions to automatically record progress [semantica/utils/progress_tracker.py:22-34]().

Sources: `semantica/utils/progress_tracker.py:1-201`, `tests/utils/test_progress_stream.py`, `tests/test_progress_tracker_regressions.py`

---

## 4. Logging Setup (`semantica.utils.logging`)

Logging in Semantica uses standardized initialization to unify message format across all components.

- The `setup_logging` function configures root logger handlers for both console and optionally file logging [semantica/utils/logging.py:90-102]().

- The `get_logger(name: str)` function standardizes logger acquisition across the framework using consistent names and formats.

- The `@log_execution_time` decorator wraps functions to record invocation durations for performance monitoring.

Sources: `semantica/utils/logging.py`, `semantica/utils/__init__.py:95-102`

---

## 5. Constants Definitions (`semantica.utils.constants`)

The module contains a variety of constants shared across subsystems, such as:

- Default timezones and formats for timestamps.
- Common string literals for metadata keys.
- Environment variable names used for global configuration toggles.
- Supported file formats for various media types (`SUPPORTED_DOCUMENT_FORMATS`, `SUPPORTED_IMAGE_FORMATS`, etc.) [semantica/utils/constants.py]().
- Configuration defaults for caching, retries, and performance thresholds [semantica/utils/constants.py]().
- Defined entity and relationship types [semantica/utils/constants.py]().

Sources: `semantica/utils/constants.py`

---

## 6. Entity ID Utilities (`semantica.utils.entity_ids`)

Entity identifiers within Semantica's Knowledge Graph require consistency and uniqueness. The `entity_ids` module supports this:

- **`get_entity_id(entity: dict) -> str`**: Extracts an entity's unique ID from keys `"id"` or `"entity_id"`. If missing, computes a deterministic hash based on entity content for fallback.

Sources: `semantica/utils/entity_ids.py`

---

## 7. SKOS Helpers (`semantica.utils.skos`)

This module aids interoperability with SKOS vocabularies used in ontology management and knowledge alignment.

- **Conversion Utilities:** Functions to transform SKOS concepts into dictionary representations and back, supporting manipulations and serializations consistent with the SKOS model.

Sources: `semantica/utils/skos.py`

---

## 8. Validators (`semantica.utils.validators`)

Collection of validation functions for various data types used in Semantica:

- **Data Validator:** Checks if dictionaries satisfy required fields and types [tests/utils/test_utils.py:84-98]().

- **Entity Validator:** Validates entity dictionaries for necessary attributes [tests/utils/test_utils.py:100-108]().

- **URL/Email Validators:** Regular-expression based checks to confirm valid URL or email formats [tests/utils/test_utils.py:110-117]().

- **Schema Validation:** `validate_schema` checks data against a Pydantic model or JSON schema [semantica/utils/validators.py]().

- **Type and Constraint Validation:** Functions like `validate_types`, `validate_string_constraints`, `validate_numeric_constraints`, and `validate_list_constraints` provide granular validation capabilities [semantica/utils/validators.py]().

Sources: `semantica/utils/validators.py`, `tests/utils/test_utils.py:83-117`

---

## 9. Custom Methods & Registry (`semantica.utils.custom_methods`, `semantica.deduplication.registry`)

Semantica supports dynamic registration of custom methods to override or extend base functionality such as similarity calculations, duplicate detection, entity merging, and clustering. The method registry allows:

- **Registration:** Users can register custom functions under specified namespaces and method names [semantica/deduplication/registry.py]().

- **Lookup:** Retrieval of registered methods at runtime, enabling flexible method dispatch.

- **Dispatch Wrappers:** Core deduplication functions delegate to registered methods, falling back to built-in implementations [semantica/deduplication/methods.py:111-157]().

Sources: `semantica/deduplication/registry.py`, `semantica/deduplication/methods.py:111-255`

---

## 10. SSRF Helpers (`semantica.ingest.ssrf`)

To protect ingestion pipelines from Server-Side Request Forgery (SSRF) attacks when fetching remote URLs, Semantica incorporates validation utilities that inspect target hosts, block private IP ranges (RFC 1918, loopback, link-local), and restrict permitted URI schemes.

Sources: `semantica/ingest/ssrf.py`

---

# Summary

The `semantica.utils` module consolidates essential utilities and shared foundations that enable robustness, extensibility, and consistent behavior across the Semantica framework. Its coverage includes:

- Rich helper functions for data manipulation and resilience.  
- A hierarchical exception model for consistent error handling.  
- Flexible, environment-aware progress tracking components.  
- Logging setup for structured, uniform diagnostics.  
- Entity ID management for unique referencing.  
- SKOS ontology helpers for semantic interoperability.  
- Validation utilities for data quality assurance.  
- Dynamic custom method registration enabling framework extension.  
- SSRF protection helpers for secure remote data ingestion.

---

# References to Source Code

- Helpers and utility functions: [semantica/utils/helpers.py:1-205]()  
- Progress Tracker with multiple display backends: [semantica/utils/progress_tracker.py:1-201]()  
- Exception class hierarchy: [semantica/utils/exceptions.py:49-255]()  
- Logging infrastructure: [semantica/utils/logging.py]()  
- Entity ID utilities: [semantica/utils/entity_ids.py]()  
- SKOS helpers: [semantica/utils/skos.py]()  
- Validators: [semantica/utils/validators.py]()  
- Custom methods and registry: [semantica/deduplication/registry.py](), [semantica/deduplication/methods.py:111-255]()  
- SSRF helpers: [semantica/ingest/ssrf.py]()

---

# Page: LLM Provider Abstraction (semantica.llms)

# LLM Provider Abstraction (semantica.llms)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/llms.md](docs/reference/llms.md)
- [docs_check.py](docs_check.py)
- [semantica/context/global_retriever.py](semantica/context/global_retriever.py)
- [semantica/ingest/ssrf.py](semantica/ingest/ssrf.py)
- [semantica/llms/litellm.py](semantica/llms/litellm.py)
- [semantica/llms/llms_provenance.py](semantica/llms/llms_provenance.py)
- [semantica/normalize/__init__.py](semantica/normalize/__init__.py)
- [tests/provenance/test_llms_provenance_failures.py](tests/provenance/test_llms_provenance_failures.py)
- [tests/provenance/test_llms_provenance_tracking.py](tests/provenance/test_llms_provenance_tracking.py)
- [tests/semantic_extract/test_llm_provider_keyword_reaches_factory.py](tests/semantic_extract/test_llm_provider_keyword_reaches_factory.py)
- [tests/test_llm_litellm.py](tests/test_llm_litellm.py)
- [tests/test_llm_typesafe.py](tests/test_llm_typesafe.py)
- [tests/test_python_support_policy.py](tests/test_python_support_policy.py)

</details>



## Purpose and Scope

The `semantica.llms` module provides a unified, provider-agnostic abstraction layer for interacting with Large Language Models (LLMs), local execution runtimes, and specialized decision engines [docs/reference/llms.md:7-16](). It standardizes text generation, structured JSON extraction, and typed Pydantic validation across major commercial APIs and local inference environments [docs/reference/llms.md:7-16]().

This page details the core architecture, concrete provider wrapper implementations, structured generation mechanics using `instructor` and manual fallback loops, robust JSON extraction utilities, and audit/provenance tracking via `LLMProvenanceMixin`.

Sources: [docs/reference/llms.md:7-16]()

## Core Architecture & Provider Hierarchy

The abstraction layer decouples application logic from specific LLM provider APIs [docs/reference/llms.md:45-53](). Generative providers conform to a unified interface supporting text generation, structured dictionary extraction, and schema-validated Pydantic output [docs/reference/llms.md:7-16]().

### LLM Provider Data Flow and Code Entity Mapping

The following diagram maps inputs from Natural Language Space to the concrete code entities within `semantica.llms`.

Diagram: LLM Provider Abstraction and Execution Mapping
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        PromptString["PromptString"]
        PydanticModelSchema["PydanticModelSchema"]
    end

    subgraph CodeEntitySpace ["semantica.llms Code Entities"]
        LLMProviderBaseClasses["LLMProviderBaseClasses"]
        LLMProviderBaseClasses --> generate["generate"]
        LLMProviderBaseClasses --> generate_structured["generate_structured"]
        LLMProviderBaseClasses --> generate_typed["generate_typed"]
        LLMProviderBaseClasses --> is_available["is_available"]
        
        subgraph ConcreteProviders ["Provider Wrapper Implementations"]
            OpenAI["OpenAI"]
            Groq["Groq"]
            LiteLLM["LiteLLM"]
            HuggingFaceLLM["HuggingFaceLLM"]
            Jev["Jev"]
            AsyncJev["AsyncJev"]
        end
        
        LLMProviderBaseClasses --> OpenAI
        LLMProviderBaseClasses --> Groq
        LLMProviderBaseClasses --> LiteLLM
        LLMProviderBaseClasses --> HuggingFaceLLM
        LLMProviderBaseClasses --> Jev
        LLMProviderBaseClasses --> AsyncJev
    end

    subgraph ExecutionSpace ["External & Local Execution"]
        OpenAIAPIGateway["OpenAIAPIGateway"]
        GroqCloudAPI["GroqCloudAPI"]
        LiteLLMCompletionClient["LiteLLMCompletionClient"]
        HuggingFaceTransformersRuntime["HuggingFaceTransformersRuntime"]
        TypeSafeSystemOne["TypeSafeSystemOne"]
    end

    PromptString --> generate
    PromptString --> generate_structured
    PromptString --> generate_typed
    PydanticModelSchema --> generate_typed
    OpenAI --> OpenAIAPIGateway
    Groq --> GroqCloudAPI
    LiteLLM --> LiteLLMCompletionClient
    HuggingFaceLLM --> HuggingFaceTransformersRuntime
    Jev --> TypeSafeSystemOne
    AsyncJev --> TypeSafeSystemOne
```

Sources: [docs/reference/llms.md:7-16](), [semantica/llms/litellm.py:90-187](), [tests/test_llm_typesafe.py:100-146]()

## Key Provider Implementations

The framework includes wrapper implementations for diverse commercial and local providers:

| Class | Provider | API Key Required | Module Reference |
| :----- | :-------- | :---------------- | :---------------- |
| `Groq` | Groq Cloud | `GROQ_API_KEY` | [docs/reference/llms.md:34-34]() |
| `OpenAI` | OpenAI / OpenAI-compatible gateway | `OPENAI_API_KEY` | [docs/reference/llms.md:35-35]() |
| `LiteLLM` | 100+ Providers via LiteLLM routing | Depends on model | [docs/reference/llms.md:36-36]() |
| `HuggingFaceLLM` | Local HuggingFace Transformers | None (Local execution) | [docs/reference/llms.md:37-37]() |
| `Jev` / `AsyncJev` | TypeSafe System One (Decision Engine) | `TYPESAFE_API_KEY` | [docs/reference/llms.md:38-39](), [tests/test_llm_typesafe.py:70-79]() |

Sources: [docs/reference/llms.md:32-40](), [tests/test_llm_typesafe.py:70-79]()

## Structured Output, Typed Generation & JSON Repair Loop

### Structured Generation Mechanics

For schema-validated generation, `generate_typed()` coordinates between native schema wrappers (`instructor`) and robust manual validation loops [tests/test_llm_litellm.py:1-9](). When `instructor` is importable, it wraps the completion client (`instructor.from_litellm()`) [tests/test_llm_litellm.py:50-62](). If unavailable or initialization fails, it falls back to a validate-and-retry loop on top of `generate_structured()` [tests/test_llm_litellm.py:65-81](), [tests/test_llm_litellm.py:139-154]().

### JSON Extraction and Parsing

When parsing raw text responses into structured dictionaries, `_extract_first_json()` scans text character-by-character to isolate top-level JSON objects or arrays [semantica/llms/litellm.py:32-46](). It correctly handles nested structures, escaped quotes, and trailing/leading prose [semantica/llms/litellm.py:36-45]().

### Structured Generation & Provenance Pipeline

Diagram: Structured Generation and Provenance Pipeline
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        RawUserPrompt["RawUserPrompt"]
        TargetPydanticSchema["TargetPydanticSchema"]
    end

    subgraph CodeEntitySpace ["semantica.llms Code Entities"]
        LLMProvenanceMixin["LLMProvenanceMixin"]
        generate_structured["generate_structured"]
        generate_typed["generate_typed"]
        _extract_first_json["_extract_first_json"]
        
        LLMProvenanceMixin --> generate_structured
        LLMProvenanceMixin --> generate_typed
        generate_structured --> _extract_first_json
        generate_typed --> _extract_first_json
    end

    subgraph StorageSpace ["Audit and Provenance Store"]
        ProvenanceManager["ProvenanceManager"]
        SQLiteAuditLog["SQLiteAuditLog"]
    end

    RawUserPrompt --> generate_structured
    RawUserPrompt --> generate_typed
    TargetPydanticSchema --> generate_typed
    LLMProvenanceMixin --> ProvenanceManager
    ProvenanceManager --> SQLiteAuditLog
```

Sources: [semantica/llms/llms_provenance.py:78-115](), [semantica/llms/litellm.py:32-87](), [tests/test_llm_litellm.py:106-181]()

## Provenance Tracking & LLM Auditing

All LLM wrapper classes can be augmented with `LLMProvenanceMixin` (`semantica.llms.llms_provenance`) to record detailed API telemetry [semantica/llms/llms_provenance.py:78-85](). 

When enabled (`provenance=True`), `_track_llm_call()` logs:
- Unique call identifiers, agent identifiers, and execution timestamps [semantica/llms/llms_provenance.py:174-183]()
- Resolved model names, prompt previews, and response previews [semantica/llms/llms_provenance.py:154-185]()
- Performance metrics (latency in seconds) and token usage statistics [semantica/llms/llms_provenance.py:184-191]()

Model resolution follows a strict priority rule: a per-call `model=` parameter overrides the default constructor model only if it is a non-empty string [semantica/llms/llms_provenance.py:126-172](). Failed API calls are caught and recorded to the audit log alongside their raised exceptions without altering the upstream error [tests/provenance/test_llms_provenance_failures.py:47-97]().

Sources: [semantica/llms/llms_provenance.py:78-191](), [tests/provenance/test_llms_provenance_failures.py:47-97]()

## Error Handling and Environment Variables

- **Exceptions**: Unavailability of provider libraries or runtime execution failures raise a standard `ProcessingError` [semantica/llms/litellm.py:125-128](), [tests/test_llm_typesafe.py:61-68]().
- **Credentials**: Authentication credentials check environment variables (`OPENAI_API_KEY`, `GROQ_API_KEY`, `TYPESAFE_API_KEY`, etc.) or accept explicit constructor arguments [docs/reference/llms.md:32-40](), [tests/test_llm_typesafe.py:70-79](). Whitespace-only or missing environment credentials raise validation errors [tests/test_llm_typesafe.py:81-98]().

Sources: [semantica/llms/litellm.py:125-128](), [tests/test_llm_typesafe.py:61-98]()

---

# Page: CI/CD, Deployment, Testing & Security

# CI/CD, Deployment, Testing & Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/requirements/security-scan-tools-overrides.txt](.github/requirements/security-scan-tools-overrides.txt)
- [.github/requirements/security-scan-tools.txt](.github/requirements/security-scan-tools.txt)
- [.github/workflows/security-scan.yml](.github/workflows/security-scan.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [SECURITY.md](SECURITY.md)
- [osv-scanner.toml](osv-scanner.toml)
- [pyproject.toml](pyproject.toml)
- [requirements-ci.txt](requirements-ci.txt)
- [uv.lock](uv.lock)

</details>



This page provides an overview of the continuous integration and delivery automation, containerization and deployment strategies, test infrastructure, security scanning mechanisms, and dependency management embedded in the Semantica codebase. As a parent page, it summarizes the key components and links to dedicated child pages for deep technical details.

---

### Purpose and Scope

The CI/CD, deployment, testing, and security subsystems ensure the continuous correctness, security posture, and deployability of Semantica across its Python backend core (`semantica/`), React/TypeScript frontend (`explorer/`), and infrastructure layers. 

For detailed deep-dives, consult the child pages:
- [CI/CD Workflows & Release Pipeline](#8.1) — GitHub Actions workflows, security scanning, pinned requirements, and PyPI release with OIDC.
- [Deployment & Containerization](#8.2) — Dockerfile, docker-compose, and deployment targets (Kubernetes, Cloud Run, Azure Bicep, Fly.io, etc.).
- [Testing Infrastructure & Patterns](#8.3) — Test suite organization, smoke/regression tests, notebook simulations, and `docs_check.py`.
- [Benchmarks & Worked Examples](#8.4) — Performance runners, datasets, and worked examples in `examples/`.

Sources: [.github/workflows/ci.yml:1-150](), [.github/workflows/release.yml:1-96]()

---

### Automation Architecture Overview

Semantica utilizes GitHub Actions to automate continuous integration, documentation deployment, security scanning, benchmarking, and package releases. The automation suite coordinates tasks across both the Python backend core in `semantica/` and the React/TypeScript frontend workspace in `explorer/`, packaging assets into unified versioned releases.

#### Pipeline Flow: Source to Distributable Artifact

```mermaid
graph TD
    subgraph "SourceSpace"
        PythonSource["semantica/ Python Source"]
        ReactSource["explorer/ React TS Source"]
    end

    subgraph "CIPipeline"
        NPM_Build["explorer npm ci and npm run build Vite"]
        StaticAssets["semantica/static/ Build Artifacts"]
        PythonBuild["python -m build Wheel Creation"]
        WheelCheck["Wheel Content Verification"]
    end

    ReactSource --> NPM_Build
    NPM_Build --> StaticAssets
    PythonSource --> PythonBuild
    StaticAssets --> PythonBuild
    PythonBuild --> WheelCheck
```

The React frontend is compiled using Vite via npm commands (`explorer/package.json`), outputting static files directly into `semantica/static/`. These frontend assets are packaged inside the Python wheel during `python -m build`, after which verification checks confirm the inclusion of `index.html` and assets.

Sources: [.github/workflows/ci.yml:83-99](), [.github/workflows/release.yml:34-65](), [explorer/package.json:6-10]()

---

### CI/CD Workflows & Release Pipeline

The automation workflows handle specific lifecycle phases across the repository:
- **CI Workflows (`ci.yml`)**: Executes on pushes and pull requests to `main` (excluding documentation paths), validating Python dependencies, running frontend tests via Playwright, and building the wheel [.github/workflows/ci.yml:1-150]().
- **Documentation (`docs.yml`)**: Validates docs integrity using `docs_check.py` and deploys static exports via Mintlify to GitHub Pages [.github/workflows/docs.yml:1-68]().
- **Release Pipeline (`release.yml`)**: Triggered by version tags (`v*`), builds the package, validates asset inclusion, publishes to PyPI using Sigstore-attested OIDC credentials, and creates GitHub releases with SLSA provenance [.github/workflows/release.yml:1-96]().
- **Action Pin Verification (`verify-action-pins.yml`)**: Ensures all external GitHub Actions are pinned to immutable commit SHAs.
- **Dependency Management**: Automated updates and vulnerability checks are configured via `.github/dependabot.yml:1-182]().

For complete workflow definitions, requirements pinning rules, and release mechanics, see [CI/CD Workflows & Release Pipeline](#8.1).

Sources: [.github/workflows/ci.yml:1-150](), [.github/workflows/docs.yml:1-68](), [.github/workflows/release.yml:1-96](), [.github/dependabot.yml:1-181]()

---

### Deployment & Containerization

Semantica provides robust multi-stage containerization and cloud-native deployment configurations:
- **Dockerfile & .dockerignore**: Uses a multi-stage build starting from Python slim images (`python:3.13-slim`), copying frontend build outputs, installing pinned hash-verified requirements, and executing non-root runtime commands as user `semantica` [Dockerfile:26-130]().
- **Deployment Targets**: Integrates with Kubernetes Helm charts, GCP Cloud Run, Azure Bicep, Fly.io, Railway, and Render.
- **Container Scanning**: Automated Trivy scans inspect image layers for vulnerabilities and report findings in SARIF format [.github/workflows/container-scan.yml:1-75]().

For deployment templates, compose files, and cloud configurations, see [Deployment & Containerization](#8.2).

Sources: [Dockerfile:1-130](), [.github/workflows/container-scan.yml:1-75]()

---

### Testing Infrastructure & Patterns

Testing spans multiple integration levels to maintain correctness and prevent regressions:
- **Test Organization**: Mirrors the `semantica/` package structure under `tests/` covering unit tests, integration tests, smoke suites, and security checks.
- **Frontend & Core Verification**: Employs Playwright for React workspace verification [.github/workflows/ci.yml:86-96]() and tests core-only package installation limits [.github/workflows/ci.yml:116-123]().
- **Benchmarking & Docs Check**: Runs performance evaluations via `.github/workflows/benchmark.yml:1-77]()` and validates link and page consistency with `docs_check.py`.

For test harness details, patterns, and runner instructions, see [Testing Infrastructure & Patterns](#8.3).

Sources: [.github/workflows/ci.yml:86-123](), [.github/workflows/benchmark.yml:1-77]()

---

### Security Scanning & Compliance

Security enforcement relies on automated static analysis and dependency audits across pipelines:

```mermaid
graph LR
    subgraph "ScanEngines"
        PIPAUDIT["pip-audit Package Vulnerability Scan"]
        BANDIT["Bandit Python Security Linter"]
        SEMGREP["Semgrep Security Rule-based Scan"]
        CODEQL["CodeQL Semantic Analysis"]
        CHECKOV["Checkov IaC Scan"]
        MSDO_TOOLS["Microsoft Security DevOps ESLint, TemplateAnalyzer, Terrascan"]
        TRIVY["Trivy Container Image Scan"]
    end

    subgraph "Enforcement"
        FAIL_VULN_PIPAUDIT["Fail on found vulnerabilities"]
        FAIL_HIGH_BANDIT["Fail on Bandit HIGH severity"]
        UPLOAD_SARIF_SEMGREP["Upload Semgrep SARIF"]
        UPLOAD_SARIF_CODEQL["Upload CodeQL SARIF"]
        UPLOAD_SARIF_CHECKOV["Upload Checkov SARIF"]
        UPLOAD_SARIF_MSDO["Upload MSDO SARIF"]
        UPLOAD_SARIF_TRIVY["Upload Trivy SARIF"]
    end

    PIPAUDIT --> FAIL_VULN_PIPAUDIT
    BANDIT --> FAIL_HIGH_BANDIT
    SEMGREP --> UPLOAD_SARIF_SEMGREP
    CODEQL --> UPLOAD_SARIF_CODEQL
    CHECKOV --> UPLOAD_SARIF_CHECKOV
    MSDO_TOOLS --> UPLOAD_SARIF_MSDO
    TRIVY --> UPLOAD_SARIF_TRIVY
```

| Tool | Purpose | Enforcement | Workflow |
|-------|---------|-------------|----------|
| **pip-audit** | Audits installed Python packages for known vulnerabilities in pinned dependencies. | CI fails if vulnerabilities found. | `security-scan.yml` [.github/workflows/security-scan.yml:117-149]() |
| **Bandit** | Scans Python code for security issues. | CI fails on any HIGH severity issues. | `security-scan.yml` |
| **Semgrep** | Runs security-focused static analysis with custom rules. | Uploads detailed SARIF results, comments on PRs. | `security-scan.yml` |
| **CodeQL** | Performs semantic code analysis to find complex issues. | Scheduled weekly and on PRs, uploads SARIF. | `codeql.yml` [.github/workflows/codeql.yml:1-83]() |
| **Checkov** | Scans infrastructure-as-code frameworks for misconfigurations. | Runs with soft-fail but uploads SARIF for visibility. | `defender-for-devops.yml` [.github/workflows/defender-for-devops.yml:70-106]() |
| **Microsoft Security DevOps (MSDO)** | Runs ESLint, TemplateAnalyzer, Terrascan for static and IaC checks. | Uploads SARIF; integrated with GitHub Security tab. | `defender-for-devops.yml` [.github/workflows/defender-for-devops.yml:1-65]() |
| **Trivy** | Container vulnerability scanner on built Docker images. | Reports critical and high severity issues, uploads SARIF. | `container-scan.yml` [.github/workflows/container-scan.yml:53-68]() |

Sources: [.github/workflows/security-scan.yml:117-149](), [.github/workflows/codeql.yml:1-83](), [.github/workflows/defender-for-devops.yml:1-106](), [.github/workflows/container-scan.yml:53-68]()

---

### Bridging Natural Language & Code Entity Spaces in CI/CD

The automation pipeline connects natural language documentation, frontend UI components, and Python backend entities within a unified release process. The following diagram illustrates key system components in the workflow spanning from documentation and frontend assets ("Natural Language Space") through their packaging and testing in Python artifacts ("Code Entity Space").

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Docs["Markdown Docs docs/ and markdown files"]
        ReactSource["explorer React TS code"]
    end

    subgraph "CodeEntitySpace"
        PythonCore["semantica Python modules"]
        StaticAssets["semantica/static embedded frontend"]
        PythonWheel["Built Python Wheel whl"]
        PyPI["PyPI Release / GitHub Release"]
    end

    Docs --> DocsChecker["docs_check.py validation"]
    ReactSource --> NPMBuild["npm ci and build Vite"]
    NPMBuild --> StaticAssets
    PythonCore --> PythonWheel
    StaticAssets --> PythonWheel
    PythonWheel --> PyPI

    DocsChecker -. ensures doc correctness .-> PyPI
```

Sources: [.github/workflows/ci.yml:83-99](), [.github/workflows/release.yml:25-65]()

Another view focuses on security tools mapped to the components they scan and enforce on, bridging repository layers to security gates.

```mermaid
graph LR
    subgraph "RepositoryLayers"
        PythonCore["semantica Python code"]
        PipDeps["Pinned Python dependencies"]
        Containers["Docker container images Dockerfile"]
        IaC["Infrastructure as Code Helm Kubernetes Bicep"]
    end

    subgraph "SecurityTools"
        PipAudit["pip-audit"]
        Bandit["Bandit"]
        CodeQL["CodeQL"]
        Semgrep["Semgrep"]
        Checkov["Checkov"]
        MSDO["MSDO eslint TemplateAnalyzer Terrascan"]
        Trivy["Trivy"]
    end

    PipDeps --> PipAudit
    PythonCore --> Bandit
    PythonCore --> Semgrep
    PythonCore --> CodeQL
    IaC --> Checkov
    IaC --> MSDO
    Containers --> Trivy
```

Sources: [.github/workflows/security-scan.yml:117-149](), [.github/workflows/codeql.yml:1-83](), [.github/workflows/defender-for-devops.yml:40-106](), [.github/workflows/container-scan.yml:53-68]()

---

For detailed exploration of each sub-area, see the child pages:
- [CI/CD Workflows & Release Pipeline](#8.1)
- [Deployment & Containerization](#8.2)
- [Testing Infrastructure & Patterns](#8.3)
- [Benchmarks & Worked Examples](#8.4)

---

# Page: CI/CD Workflows & Release Pipeline

# CI/CD Workflows & Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-semantica/action.yml](.github/actions/setup-semantica/action.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/requirements/base-deps.txt](.github/requirements/base-deps.txt)
- [.github/requirements/benchmark-extra.txt](.github/requirements/benchmark-extra.txt)
- [.github/requirements/bootstrap.txt](.github/requirements/bootstrap.txt)
- [.github/requirements/checkov.txt](.github/requirements/checkov.txt)
- [.github/requirements/explorer-extra-py311.txt](.github/requirements/explorer-extra-py311.txt)
- [.github/requirements/explorer-extra-py313.txt](.github/requirements/explorer-extra-py313.txt)
- [.github/requirements/open-ontologies-extra.txt](.github/requirements/open-ontologies-extra.txt)
- [.github/requirements/pep517-build.in](.github/requirements/pep517-build.in)
- [.github/requirements/pep517-build.txt](.github/requirements/pep517-build.txt)
- [.github/requirements/pip-audit.txt](.github/requirements/pip-audit.txt)
- [.github/requirements/security-scan-tools-overrides.txt](.github/requirements/security-scan-tools-overrides.txt)
- [.github/requirements/security-scan-tools.txt](.github/requirements/security-scan-tools.txt)
- [.github/requirements/twine.txt](.github/requirements/twine.txt)
- [.github/scripts/verify-action-pins.sh](.github/scripts/verify-action-pins.sh)
- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/container-scan.yml](.github/workflows/container-scan.yml)
- [.github/workflows/defender-for-devops.yml](.github/workflows/defender-for-devops.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/install-matrix.yml](.github/workflows/install-matrix.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/security-scan.yml](.github/workflows/security-scan.yml)
- [.github/workflows/verify-action-pins.yml](.github/workflows/verify-action-pins.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [osv-scanner.toml](osv-scanner.toml)

</details>



The Semantica framework employs a comprehensive CI/CD automation suite powered by GitHub Actions located under `.github/workflows/` [`.github/workflows/ci.yml:1-151`](). The infrastructure manages testing across Python and TypeScript, documentation validation, container builds, security analysis via `pip-audit`, CodeQL, OpenSSF Scorecard, automated supply-chain action-pin verification, and tag-triggered PyPI releases leveraging OIDC Trusted Publishing, SLSA build provenance, and Sigstore cryptographic signing [`.github/workflows/release.yml:1-96](), [SECURITY.md:115-148]().

Sources:  
[.github/workflows/ci.yml:1-151](),  
[.github/workflows/release.yml:1-96](),  
[SECURITY.md:115-148]()

---

## Continuous Integration & Dual-Package Build

The primary CI pipeline (`.github/workflows/ci.yml`) validates repository commits across both the Python core package and the React Knowledge Explorer frontend (`explorer/`) [`.github/workflows/ci.yml:1-151`](). It enforces a packaging constraint where frontend compilation artifacts are bundled inside the Python resource tree (`semantica/static/`), ensuring standard PyPI installations contain the full Knowledge Explorer UI [`.github/workflows/ci.yml:97-99`]().

### Trigger and Change Detection

- CI executes on pushes and pull requests targeting `main` [`.github/workflows/ci.yml:6-14`]().
- The `changes` job computes a three-dot merge-base diff to isolate non-documentation changes [`.github/workflows/ci.yml:23-55`]().
  - Documentation-only pull requests set `src=false`, allowing downstream build jobs to skip and conserve CI execution minutes [`.github/workflows/ci.yml:40-54`]().
  - Code changes set `src=true`, triggering complete compilation and test workflows [`.github/workflows/ci.yml:50-54`]().

### Build Execution Phases

When code changes are detected or on direct pushes to `main`, the `build` job proceeds sequentially [`.github/workflows/ci.yml:56-151`]():
1. **Frontend Environment & Testing:** Initializes Node.js 20 with npm caching, installs dependencies via `npm ci` inside `explorer/`, executes unit and end-to-end test suites (`test:graph-store`, `test:graph-workspace`, `test:plugin-registry`, `test:deterministic-e2e`, `test:graph-legend-e2e`), and compiles production assets [`.github/workflows/ci.yml:78-99`]().
2. **Core Package Installation & Slim Verification:** Installs PEP 517 build dependencies from `.github/requirements/pep517-build.txt` with strict hash checking, performs an editable install (`pip install --no-deps --no-build-isolation -e .`), and runs core import sanity checks alongside slim behavior tests (`tests/test_issue_1513_slim_core.py`) [`.github/workflows/ci.yml:100-123`]().
3. **Explorer Backend & Pinned Integration Tests:** Installs backend extras from `.github/requirements/explorer-extra-py311.txt`, validates deterministic rendering via `tests/explorer/test_explorer_deterministic_rendering_e2e.py`, and installs the full hash-pinned dependency graph from `requirements-ci.txt` [`.github/workflows/ci.yml:128-151`]().

#### Diagram: "CI Build and Packaging Contract" (Code Entity Bridge)

```mermaid
graph TD
    Trigger["github_event_push_or_pr"] --> ChangesJob["job_changes_filter"]
    ChangesJob -->|"src=true"| BuildJob["job_build_execution"]
    BuildJob --> SetupNode["actions_setup_node_v7"]
    SetupNode --> ExplorerNpmCI["explorer_npm_ci"]
    ExplorerNpmCI --> RunTests["npm_run_test_suites"]
    RunTests --> BuildFrontend["npm_run_build"]
    BuildFrontend --> PipPep517["pip_install_pep517_build_txt"]
    PipPep517 --> EditableInstall["pip_install_editable_semantica"]
    EditableInstall --> SlimCheck["pytest_test_issue_1513_slim_core"]
    SlimCheck --> ExplorerBackend["pip_install_explorer_extra_py311"]
    ExplorerBackend --> PinnedDeps["pip_install_requirements_ci"]
```

Sources:  
[.github/workflows/ci.yml:1-151]()

---

## Supply-Chain Security & Action-Pin Verification

Semantica hardens its GitHub Actions pipelines against supply-chain attacks (such as mutable action tag hijacking) through mandatory commit SHA pinning and automated verification [SECURITY.md:115-148]().

### Action-Pin Verification Workflow

- **`verify-action-pins.yml`**: Automatically inspects every workflow file to guarantee that all referenced GitHub Actions use full 40-character commit SHAs rather than mutable floating tags, maintaining human-readable tags strictly as trailing comments (e.g., `actions/checkout@3d3c42e5... # v7.0.1`) [SECURITY.md:125-132]().
- **`verify-action-pins.sh`**: The underlying shell script invoked by the workflow to resolve tags via the GitHub API and verify that pin hashes have not drifted [`.github/scripts/verify-action-pins.sh:1-50`]().

#### Diagram: "Supply Chain Pin Verification" (Code Entity Bridge)

```mermaid
graph TD
    WorkflowChange["push_or_pr_workflow_change"] --> VerifyActionPinsWorkflow["verify_action_pins_yml"]
    VerifyActionPinsWorkflow --> VerifyActionPinsScript["verify_action_pins_sh"]
    VerifyActionPinsScript --> ParseUses["parse_github_action_uses_directives"]
    ParseUses --> ValidateSha["validate_forty_char_commit_sha"]
    ValidateSha --> ApiQuery["query_github_api_tag_resolution"]
    ApiQuery -->|"Drift Detected"| FailCheck["fail_closed_validation_error"]
    ApiQuery -->|"Match Confirmed"| PassCheck["success_exit_zero"]
```

Sources:  
[SECURITY.md:115-148](),  
[.github/workflows/verify-action-pins.yml:1-31](),  
[.github/scripts/verify-action-pins.sh:1-50]()

---

## Release Pipeline & Cryptographic Distribution

The release workflow (`.github/workflows/release.yml`) activates upon pushing version tags matching `v*` [`.github/workflows/release.yml:1-5`](). It executes inside a protected `pypi` GitHub Environment that enforces concurrency limits and mandatory human approval [`.github/workflows/release.yml:11-23`]().

### Release Workflow Steps

1. **Frontend Compilation & Wheel Build:** Compiles the Knowledge Explorer frontend and runs `python -m build --no-isolation` utilizing pinned build dependencies from `.github/requirements/build-tools.txt` [`.github/workflows/release.yml:34-48`]().
2. **Packaging Verification:** Executes an inline Python check asserting that `semantica/static/index.html` and associated assets are present inside the built wheel distribution [`.github/workflows/release.yml:49-65`]().
3. **Metadata Validation:** Runs `twine check dist/*` using `.github/requirements/twine.txt` to confirm README and metadata rendering compatibility [`.github/workflows/release.yml:66-69`]().
4. **Trusted Publishing (OIDC):** Uploads distributions to PyPI via `pypa/gh-action-pypi-publish` using ephemeral OIDC tokens without long-lived credentials [`.github/workflows/release.yml:75`]().
5. **Provenance & Sigstore Signing:** Generates SLSA build provenance attestations via `actions/attest-build-provenance` and signs release artifacts cryptographically via `sigstore/gh-action-sigstore-python`, attaching `.sigstore.json` bundles to the GitHub Release [`.github/workflows/release.yml:76-96`]().

#### Diagram: "Release and Signing Architecture" (Code Entity Bridge)

```mermaid
graph TD
    TagTrigger["git_push_tag_v_star"] --> ReleaseJob["job_release_execution"]
    ReleaseJob --> BuildFrontend["explorer_npm_run_build"]
    BuildFrontend --> BuildPython["python_m_build_no_isolation"]
    BuildPython --> VerifyWheel["verify_wheel_contains_static_index"]
    VerifyWheel --> TwineCheck["twine_check_dist_files"]
    TwineCheck --> PyPIPublish["pypa_gh_action_pypi_publish"]
    PyPIPublish --> AttestProvenance["actions_attest_build_provenance"]
    AttestProvenance --> SigstoreSign["sigstore_gh_action_sigstore_python"]
    SigstoreSign --> GitHubRelease["softprops_action_gh_release"]
```

Sources:  
[.github/workflows/release.yml:1-96]()

---

## Security Scanning Suite, CodeQL & Scorecard

Semantica automates continuous security auditing and vulnerability management across multiple specialized workflows:

| Workflow File | Scanning Tool | Target / Scope | Key Mechanism |
|---|---|---|---|
| `.github/workflows/security-scan.yml` | `pip-audit` | Python Dependencies | Audits `requirements-ci.txt` and `open-ontologies-extra.txt` with JSON report validation guards [`.github/workflows/security-scan.yml:1-150`]() |
| `.github/workflows/codeql.yml` | CodeQL Engine | Python Source Code | Static application security testing (SAST) with a 3-attempt retry wrapper for reliable bundle downloads [`.github/workflows/codeql.yml:1-83`]() |
| `.github/workflows/scorecard.yml` | OpenSSF Scorecard | Repository Supply Chain | Evaluates supply-chain security posture and publishes results to OpenSSF API [`.github/workflows/scorecard.yml:1-50`]() |
| `.github/workflows/defender-for-devops.yml` | MSDO & Checkov | IaC, Kubernetes, Dockerfiles | Static analysis with filtered alert suppression via `.github/scripts/filter_checkov_skipped.py` [`.github/workflows/defender-for-devops.yml:1-107`]() |
| `.github/workflows/container-scan.yml` | Trivy & Syft | Container Image (`semantica:scan`) | Performs container vulnerability scans and generates SPDX SBOM outputs [`.github/workflows/container-scan.yml:1-75`]() |
| `.github/dependabot.yml` | Dependabot | Pip, npm, Docker, Actions | Automated weekly dependency update PRs with version pinning and grouping rules [`.github/dependabot.yml:1-180`]() |

In addition, OSV-Scanner ignore configurations (`osv-scanner.toml`) manage advisory exceptions for transitive constraints without fixed upstream releases [osv-scanner.toml:1-16]().

Sources:  
[.github/workflows/security-scan.yml:1-150](),  
[.github/workflows/codeql.yml:1-83](),  
[.github/workflows/scorecard.yml:1-45](),  
[.github/workflows/defender-for-devops.yml:1-106](),  
[.github/workflows/container-scan.yml:1-75](),  
[.github/dependabot.yml:1-179](),  
[osv-scanner.toml:1-16]()

---

## Documentation Deployment & Integrity Checks

Documentation under `docs/` is verified and published via GitHub Actions (`.github/workflows/docs.yml`) [`.github/workflows/docs.yml:1-68`]().

### Pre-Deployment Validation

- The `validate` job executes `docs_check.py` to ensure documentation integrity prior to publishing [`.github/workflows/docs.yml:28-40`]().
- `docs_check.py` verifies internal Markdown linking, validates YAML frontmatter across reference pages, and ensures all core modules are documented [docs_check.py:1-189]().
- Successful validation unlocks the `deploy` job, which exports the Mintlify documentation package and deploys artifacts to GitHub Pages [`.github/workflows/docs.yml:41-68`]().

Sources:  
[.github/workflows/docs.yml:1-68](),  
[docs_check.py:1-189]()

---

## Performance Benchmarking & Pinned Requirements

Performance regression testing is managed via `.github/workflows/benchmark.yml` on manual dispatch (`workflow_dispatch`), running `benchmarks/benchmarks_runner.py` with real engines enabled and storing JSON reports as workflow artifacts [`.github/workflows/benchmark.yml:1-77`]().

### Pinned Requirement Artifacts

- `requirements-ci.txt`: Fully hash-pinned transitive dependency graph compiled via `uv` for Python 3.11 [requirements-ci.txt:1-2]().
- `.github/requirements/pep517-build.txt`: Pinned build-system requirements for isolated packaging builds [`.github/workflows/ci.yml:112`]().
- `.github/requirements/explorer-extra-py311.txt`: Locked runtime dependencies for the Explorer backend API [`.github/workflows/ci.yml:142`]().

Sources:  
[.github/workflows/benchmark.yml:1-77](),  
[requirements-ci.txt:1-2]()

---

# Page: Deployment & Containerization

# Deployment & Containerization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-semantica/action.yml](.github/actions/setup-semantica/action.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/requirements/base-deps.txt](.github/requirements/base-deps.txt)
- [.github/requirements/explorer-extra-py311.txt](.github/requirements/explorer-extra-py311.txt)
- [.github/requirements/explorer-extra-py313.txt](.github/requirements/explorer-extra-py313.txt)
- [.github/requirements/open-ontologies-extra.txt](.github/requirements/open-ontologies-extra.txt)
- [.github/scripts/verify-action-pins.sh](.github/scripts/verify-action-pins.sh)
- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/container-scan.yml](.github/workflows/container-scan.yml)
- [.github/workflows/defender-for-devops.yml](.github/workflows/defender-for-devops.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [Dockerfile](Dockerfile)
- [pyproject.toml](pyproject.toml)
- [requirements-ci.txt](requirements-ci.txt)
- [uv.lock](uv.lock)

</details>



This page details how the Semantica Knowledge Explorer application is containerized, scanned, and deployed across various cloud and container platforms. It covers the multi-stage Docker build process, `.dockerignore` context minimization, container security scanning (`.github/workflows/container-scan.yml`), local orchestration, and specific deployment configurations for Kubernetes, Helm, GCP Cloud Run, Azure Bicep, Fly.io, Railway, and Render.

Sources: [Dockerfile:1-131](), [.github/workflows/container-scan.yml:1-75](), [deploy/gcp/cloudrun-service.yaml:1-58](), [deploy/helm/knowledge-explorer/templates/deployment.yaml:1-107]()

---

## Dockerfile and .dockerignore

The `Dockerfile` defines a secure, multi-stage build process for the `semantica-knowledge-explorer` Docker image, compiling the React frontend and packaging the Semantica Python backend [Dockerfile:1-130]().

### Multi-stage Build Process

- **Frontend Build Stage (`frontend-builder`)**:  
  Uses the `node:26-alpine` base image to build the React frontend inside `/app/explorer` [Dockerfile:2-10](). It copies package specifications, installs dependencies via `npm ci`, copies source code, and runs `npm run build` to generate static assets in `/app/semantica/static` [Dockerfile:5-10]().

- **Runtime Stage (`runtime`)**:  
  Based on `python:3.13-slim` pinned by digest for consistency and security, the runtime stage configures the execution environment [Dockerfile:26-32]().  
  - Sets environment variables to disable Python bytecode writes (`PYTHONDONTWRITEBYTECODE=1`), enable unbuffered output (`PYTHONUNBUFFERED=1`), and configure FalkorDB connection defaults [Dockerfile:28-32]().  
  - Updates specific Debian packages via `apt-get install --only-upgrade` to patch security vulnerabilities in `perl-base`, `libpcre2-8-0`, `libsqlite3-0`, `gzip`, `openssl`, `libssl3t64`, `openssl-provider-legacy`, `apt`, `libapt-pkg7.0`, and `zlib1g` without breaking reproducible builds [Dockerfile:73-84]().  
  - Creates a system user and group `semantica` and drops privileges to run as this non-root user (`USER semantica`) [Dockerfile:86-87,130]().  
  - Copies project files including `pyproject.toml`, source code (`semantica/` and `integrations/`), requirements hashes, and built frontend static assets [Dockerfile:89-93]().  
  - Installs dependencies using `pip install` with hash verification via `.github/requirements/explorer-extra-py313.txt` and `.github/requirements/pep517-build.txt` with `--no-build-isolation` [Dockerfile:124-125]().  
  - Uninstalls `pip` post-installation to prevent vulnerabilities associated with vendored packages like `urllib3` [Dockerfile:127]().  

### .dockerignore File

The `.dockerignore` file minimizes build context size by excluding git metadata, CI/CD workflows, caches, tests, logs, large generated outputs, node modules, and local environment files, allowing only essential source and configuration assets.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        FE["Frontend Build: React Static Assets"] --> RP["Runtime: Python App & Static Assets"]
    end

    subgraph "CodeEntitySpace"
        D["Dockerfile"]
        FE --> NodeBase["node:26-alpine"]
        FE --> NPMInstall["npm ci"]
        FE --> NPMScript["npm run build"]
        RP --> PythonBase["python:3.13-slim"]
        RP --> AptUpgrade["Apt-get package upgrades perl-base libpcre2 libsqlite3 openssl zlib1g"]
        RP --> UserSetup["Create semantica system user"]
        RP --> PipInstall["pip install explorer-extra-py313.txt pep517-build.txt"]
        RP --> RemovePip["python -m pip uninstall --yes pip"]
        RP --> Entrypoint["CMD uvicorn semantica.explorer.app:app"]
    end

    D --> FE
    D --> RP
```

**Title: Docker Build Stages and Code Entities**  
Sources: [Dockerfile:1-131]()

---

## Container Security Scanning and Supply Chain

Container images undergo automated security vulnerability scanning and Software Bill of Materials (SBOM) generation via GitHub Actions workflows [.github/workflows/container-scan.yml:1-75]().

- **Dependency and Build Pinning**:  
  Requirements are managed through strict hash-pinning in `.github/requirements/` [.github/workflows/container-scan.yml:15-16](). Files like `explorer-extra-py313.txt` ensure that every fetched package is verified against known cryptographic hashes during container builds [Dockerfile:95-125]().
- **Vulnerability Management (Trivy & Syft)**:  
  The `.github/workflows/container-scan.yml` workflow builds the image (`semantica:scan`), executes a Trivy vulnerability scan (`aquasec/trivy`) outputting a SARIF report uploaded to GitHub Code Scanning, and generates an SPDX SBOM via Anchore Syft (`anchore/sbom-action`) [.github/workflows/container-scan.yml:37-75]().

Sources: [.github/workflows/container-scan.yml:1-75](), [Dockerfile:66-84]()

---

## Local Orchestration (Docker Compose)

Local development and multi-container validation rely on Docker Compose specifications (`docker-compose.yml`, `docker-compose.dev.yml`).

- Orchestrates the Semantica Knowledge Explorer container alongside graph storage backends such as FalkorDB or Neo4j.
- Mounts source code volumes for live reload during development while mapping container ports to host interfaces.

Sources: [Dockerfile:28-32]()

---

## Kubernetes Native Deployment & Helm Chart

The Semantica Knowledge Explorer can be deployed on Kubernetes using raw manifests or via the Helm chart located under `deploy/helm/knowledge-explorer/`.

- **Core Kubernetes Deployment (`deploy/kubernetes/deployment.yaml`)**:
  - Manages application replicas with a rolling update strategy (`maxUnavailable: 0`, `maxSurge: 1`) [deploy/helm/knowledge-explorer/templates/deployment.yaml:16-20]().  
  - Enforces pod security hardening, including non-root execution (`runAsNonRoot: true`), Seccomp profiles set to `RuntimeDefault`, and dropping all capabilities [deploy/helm/knowledge-explorer/templates/deployment.yaml]().  
  - Injects environment variables via `ConfigMapRef` and secret references [deploy/helm/knowledge-explorer/templates/deployment.yaml:59-71]().  
  - Configures liveness and readiness probes targeting health endpoints [deploy/helm/knowledge-explorer/templates/deployment.yaml:72-87]().  
  - Mounts temporary storage using `emptyDir` volumes at `/tmp` [deploy/helm/knowledge-explorer/templates/deployment.yaml:90-95]().

- **Helm Chart (`deploy/helm/knowledge-explorer/`)**:
  - Dynamically binds namespaces via `.Release.Namespace` across templates (`deployment.yaml`, `service.yaml`, `configmap.yaml`) [deploy/helm/knowledge-explorer/templates/deployment.yaml:5]().  
  - Implements strict network policies and ingress routing with TLS termination.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        K8sRaw["Kubernetes Raw Deployment"] --> Helm["Helm Chart Deployment"]
    end

    subgraph "CodeEntitySpace"
        K8sFile["deploy/kubernetes/deployment.yaml"]
        HelmDir["deploy/helm/knowledge-explorer/"]
        HelmDeployTempl["deployment.yaml template"]
        HelmServiceTempl["service.yaml template"]
        HelmConfigTempl["configmap.yaml template"]

        K8sFile --> K8sContainer["semantica-knowledge-explorer container"]
        HelmDeployTempl --> HelmServiceTempl
        HelmDeployTempl --> HelmConfigTempl
    end
```

**Title: Kubernetes and Helm Deployment Entities**  
Sources: [deploy/helm/knowledge-explorer/templates/deployment.yaml:1-107]()

---

## Cloud Deployment Targets

### Google Cloud Run

Deployment to GCP Cloud Run is defined by the Knative service manifest at `deploy/gcp/cloudrun-service.yaml`.

Key configuration aspects:
- Autoscaling configured to scale-to-zero with `minScale: "0"` and `maxScale: "10"` [deploy/gcp/cloudrun-service.yaml:16-17]().  
- Container security context enforces non-root execution (`runAsUser: 1000`) and disallows privilege escalation [deploy/gcp/cloudrun-service.yaml:26-29]().  
- FalkorDB parameters are injected securely via secret references (`secretKeyRef`) [deploy/gcp/cloudrun-service.yaml:37-46]().  
- Ingress is restricted via `run.googleapis.com/ingress: internal-and-cloud-load-balancing` [deploy/gcp/cloudrun-service.yaml:11]().  
- Liveness checks probe health endpoints periodically [deploy/gcp/cloudrun-service.yaml:51-58]().  

Sources: [deploy/gcp/cloudrun-service.yaml:1-58]()

### Azure Container Apps (via Bicep)

Azure deployments are automated using infrastructure-as-code templates located in `deploy/azure/main.bicep`.
- Provisions a Log Analytics workspace and managed container app environment [deploy/azure/main.bicep:30-54]().  
- Deploys container app revisions running the Semantica explorer image, attaching environment variables and health probes [deploy/azure/main.bicep:56-130]().  
- Implements HTTP-triggered autoscaling rules ranging from 0 to 10 replicas [deploy/azure/main.bicep:114-126]().  

Sources: [deploy/azure/main.bicep:1-132]()

### Other Cloud Deployment Targets

- **Fly.io**: Managed via custom TOML app configuration targets (`deploy/fly/fly.toml`).
- **Railway**: Declarative deployment configurations and documentation under `deploy/railway/`.
- **Render**: Configured using `render.yaml` manifests for seamless request-based container hosting.

Sources: [Dockerfile:1-131]()

---

## Bridging Natural Language System Components to Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Dockerization"] --> B["Container Security Scanning"]
        A --> C["Local Development Orchestration"]
        A --> D["Cloud and Kubernetes Deployment Targets"]
    end

    subgraph "CodeEntitySpace"
        Dockerfile["Dockerfile multi-stage build"]
        ContainerScan["container-scan.yml workflow"]
        DockerCompose["docker-compose files"]
        K8sManifest["deploy/kubernetes/deployment.yaml"]
        HelmChart["deploy/helm/knowledge-explorer/"]
        CloudRunYaml["deploy/gcp/cloudrun-service.yaml"]
        AzureBicep["deploy/azure/main.bicep"]

        A --> Dockerfile
        B --> ContainerScan
        C --> DockerCompose
        D --> K8sManifest
        D --> HelmChart
        D --> CloudRunYaml
        D --> AzureBicep
    end
```

**Title: System Deployment Concepts and Corresponding Code Entities**  
Sources: [Dockerfile:1-131](), [.github/workflows/container-scan.yml:1-75](), [deploy/gcp/cloudrun-service.yaml:1-58](), [deploy/azure/main.bicep:1-132]()

---

## Summary Table of Deployment Types

| Deployment Target         | Configuration Location                          | Key Features                                                      |
|--------------------------|------------------------------------------------|------------------------------------------------------------------|
| Local Docker Compose      | `docker-compose.yml`, `docker-compose.dev.yml` | Multi-container orchestration for local dev with FalkorDB        |
| Docker Container Image   | `Dockerfile`, `.dockerignore`                  | Multi-stage build, frontend + backend, pinned versions, sec hardening |
| Container Security Scan  | `.github/workflows/container-scan.yml`         | Automated Trivy scanning and Syft SBOM generation               |
| Kubernetes Raw YAML      | `deploy/kubernetes/deployment.yaml`             | Pod security contexts, healthchecks, resource management         |
| Helm Chart               | `deploy/helm/knowledge-explorer/`               | Template-driven K8s deployment with namespace-agnostic design    |
| Google Cloud Run         | `deploy/gcp/cloudrun-service.yaml`               | Knative service, scale to zero, secret injection, network policy |
| Azure Container Apps     | `deploy/azure/main.bicep`                         | Managed environment, autoscaling, secrets, outputs               |
| Fly.io                   | `deploy/fly/fly.toml`                            | Simple app deployment on Fly.io                                   |
| Railway                  | `deploy/railway/README.md`                        | Configuration and docs for Railway deployment                     |
| Render                   | `deploy/render/render.yaml`                       | Declarative request-based deployment on Render                   |

Sources: [Dockerfile:1-131](), [.github/workflows/container-scan.yml:1-75](), [deploy/gcp/cloudrun-service.yaml:1-58]()

---

# Page: Testing Infrastructure & Patterns

# Testing Infrastructure & Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs_check.py](docs_check.py)
- [semantica/context/global_retriever.py](semantica/context/global_retriever.py)
- [semantica/explorer/routes/ontology.py](semantica/explorer/routes/ontology.py)
- [semantica/explorer/session.py](semantica/explorer/session.py)
- [semantica/ingest/public_api_ingestor.py](semantica/ingest/public_api_ingestor.py)
- [semantica/ingest/ssrf.py](semantica/ingest/ssrf.py)
- [semantica/ingest/tableau_ingestor.py](semantica/ingest/tableau_ingestor.py)
- [semantica/normalize/__init__.py](semantica/normalize/__init__.py)
- [tests/context/test_soft_floor_node_embeddings.py](tests/context/test_soft_floor_node_embeddings.py)
- [tests/explorer/test_rdf_parser.py](tests/explorer/test_rdf_parser.py)
- [tests/ingest/test_public_api_ingestor.py](tests/ingest/test_public_api_ingestor.py)
- [tests/test_bigquery_ingestor.py](tests/test_bigquery_ingestor.py)
- [tests/test_issue_1513_slim_core.py](tests/test_issue_1513_slim_core.py)
- [tests/test_llm_typesafe.py](tests/test_llm_typesafe.py)
- [tests/test_pyproject_extras.py](tests/test_pyproject_extras.py)
- [tests/test_python_support_policy.py](tests/test_python_support_policy.py)
- [tests/test_security_regression_pr2.py](tests/test_security_regression_pr2.py)

</details>



### Purpose and Scope
This page details the test suite organization, verification patterns, security regression suites, and documentation integrity mechanisms in the Semantica codebase (`https://github.com/semantica-agi/semantica`). The test infrastructure mirrors the package hierarchy under `tests/` to guarantee coverage across all subsystems—from low-level SSRF defenses `[semantica/ingest/ssrf.py:1-6]()` and date normalization `[semantica/normalize/__init__.py:1-30]()` to advanced KG provenance integration `[tests/context/test_soft_floor_node_embeddings.py:1-14]()`, security regressions `[tests/test_security_regression_pr2.py:1-10]`, and python support policy enforcement `[tests/test_python_support_policy.py:1-7]()`.

Sources: `[semantica/ingest/ssrf.py:1-6]()`, `[semantica/normalize/__init__.py:1-30]()`, `[tests/context/test_soft_floor_node_embeddings.py:1-14]()`, `[tests/test_security_regression_pr2.py:1-10]`, `[tests/test_python_support_policy.py:1-7]()`

---

## Test Suite Organization

The `tests/` directory mirrors the `semantica/` package structure, ensuring that every core subsystem has dedicated verification suites.

| Directory / File | Target Module | Test Focus |
|---|---|---|
| `tests/context/` | `semantica.context` | Context graphs, memory persistence, ranking semantics (`soft_floor`), and node embedding persistence `[tests/context/test_soft_floor_node_embeddings.py:1-14]()` |
| `tests/semantic_extract/` | `semantica.semantic_extract` | LLM extraction, NER configurations, and retry logic `[tests/semantic_extract/test_retry_logic.py:53-125]()` |
| `tests/kg/` | `semantica.kg` | Graph construction, temporal modeling, and algorithm tracking `[tests/kg/test_provenance_integration.py:24-110]()` |
| `tests/utils/` | `semantica.utils` | Progress tracking, exceptions, and SKOS helpers |
| `tests/explorer/` | `semantica.explorer` | Backend API endpoints, WebSocket states, and RDF/SKOS parsing `[tests/explorer/test_rdf_parser.py:1-14]()` |
| `tests/ingest/` | `semantica.ingest` | Ingestors, SSRF protections, XML entity defenses, and public API parsing `[tests/ingest/test_public_api_ingestor.py:1-33]()` |
| `tests/test_security_regression_pr2.py` | Cross-cutting | Security regressions: header injections (CWE-113), unbounded memory DoS (CWE-770), and import sanitization `[tests/test_security_regression_pr2.py:1-10]` |
| `tests/test_python_support_policy.py` | Cross-cutting | Python runtime range consistency across `pyproject.toml`, Docker, CLI, and CI matrix `[tests/test_python_support_policy.py:1-8]()` |
| `tests/test_pyproject_extras.py` | Cross-cutting | Aggregate `all` optional-dependencies bundling validation `[tests/test_pyproject_extras.py:1-6]()` |
| `tests/test_issue_1513_slim_core.py` | Cross-cutting | Slim core dependency counts (exactly 22) and optional package lazy-import error hints `[tests/test_issue_1513_slim_core.py:1-25]()` |

### Suite-Wide Conformance & Isolation (`conftest.py`)
Root configuration in `tests/conftest.py` governs suite-wide test execution:
1. **Known Failures Handling**: Reads `.github/full-suite-known-failures.txt` and dynamically applies `pytest.mark.xfail` to listed test node IDs `[tests/conftest.py:64-108]()`. In CI environments (`CI=true`), this marker is strict (`strict=in_ci and strict_ok`), causing any unexpected pass (`XPASS`) to fail the build so the exclusion list cannot quietly rot `[.github/full-suite-known-failures.txt:1-21]()`, `[tests/conftest.py:102-108]()`.
2. **Process-Wide Config Isolation**: An autouse fixture `_isolate_semantic_extract_config()` deep-copies and restores `semantica.semantic_extract.config` before and after every test, preventing state leaks across LLM provider tests `[tests/conftest.py:48-62]()`.

Sources: `[tests/conftest.py:1-108]()`, `[.github/full-suite-known-failures.txt:1-69]()`, `[tests/context/test_soft_floor_node_embeddings.py:1-14]()`, `[tests/explorer/test_rdf_parser.py:1-14]()`, `[tests/ingest/test_public_api_ingestor.py:1-33]()`, `[tests/test_security_regression_pr2.py:1-10]`, `[tests/test_python_support_policy.py:1-8]()`, `[tests/test_pyproject_extras.py:1-6]`, `[tests/test_issue_1513_slim_core.py:1-25]()`

---

## Key Testing Patterns

Semantica employs multiple distinct testing patterns to safeguard system behavior across its architecture:

### 1. Smoke & Optional Import Isolation Tests
Tests verify that core modules import cleanly under minimal dependency constraints, utilizing patch decorators to intercept optional packages (`git`, `etree`, `gensim`, `BeautifulSoup`) and assert that explicit installation hints (e.g., `semantica[documents]`, `semantica[ingest-git]`) are raised on invocation `[tests/test_issue_1513_slim_core.py:111-201]()`.

### 2. Regression & Security Testing
Targeted test suites prevent historical regressions across vulnerabilities and configuration drifts:
- **Security Regressions (`tests/test_security_regression_pr2.py`)**: Validates fixes for CWE-113 header injection via `node_id` in `Content-Disposition`, CWE-770 unbounded memory DoS in link prediction endpoints by enforcing node caps and semaphores, and CWE-20 header injections via unsanitized import node IDs `[tests/test_security_regression_pr2.py:4-113]()`.
- **XML Entity Defenses (`tests/ingest/test_public_api_ingestor.py`)**: Confirms that XML public API responses rejecting malicious external entities (XXE) raise `ProcessingError` through hardened `lxml` or `defusedxml` parsers `[tests/ingest/test_public_api_ingestor.py:170-192]()`.
- **Ranking Semantics (`tests/context/test_soft_floor_node_embeddings.py`)**: Tests `soft_floor` query parameter handling in decision search, ensuring ranking semantics bypass stale hard thresholds while filtering out complete noise `[tests/context/test_soft_floor_node_embeddings.py:41-151]()`.

### 3. Notebook Simulation & Comprehensive End-to-End Tests
Comprehensive suites like `tests/test_030_realworld_comprehensive.py` and enhanced algorithm tests (`tests/kg/test_enhanced_algorithms_e2e.py`) simulate real-world workloads, validating context graphs, causal chains, policy engines, and KG algorithms programmatically `[tests/test_030_realworld_comprehensive.py:1-38]()`, `[tests/kg/test_enhanced_algorithms_e2e.py:25-72]()`.

Sources: `[tests/test_issue_1513_slim_core.py:111-201]()`, `[tests/test_security_regression_pr2.py:4-113]()`, `[tests/ingest/test_public_api_ingestor.py:170-192]()`, `[tests/context/test_soft_floor_node_embeddings.py:41-151]()`, `[tests/test_030_realworld_comprehensive.py:1-38]()`, `[tests/kg/test_enhanced_algorithms_e2e.py:25-72]()`

### Testing Execution Flow

Title: "TestingExecutionFlow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["TestSuiteRunner"] -- "invokes" --> B["PytestInvocation"]
    end

    subgraph "CodeEntitySpace"
        B --> C["tests_test_security_regression[tests/test_security_regression_pr2.py]"]
        B --> D["tests_test_python_support[tests/test_python_support_policy.py]"]
        B --> E["tests_test_slim_core[tests/test_issue_1513_slim_core.py]"]
        B --> F["tests_test_soft_floor[tests/context/test_soft_floor_node_embeddings.py]"]
    end

    subgraph "VerificationTarget"
        C --> G["semantica_explorer_routes_enrich[semantica/explorer/routes/enrich.py]"]
        D --> H["semantica_cli_doctor[semantica/cli/__init__.py]"]
        E --> I["pyproject_toml[pyproject.toml]"]
        F --> J["semantica_context_graph[semantica/context/context_graph.py]"]
    end
```
Sources: `[tests/test_security_regression_pr2.py:1-160]()`, `[tests/test_python_support_policy.py:1-51]()`, `[tests/test_issue_1513_slim_core.py:1-55]()`, `[tests/context/test_soft_floor_node_embeddings.py:41-151]()`

---

## Python Support Policy & Dependency Verification

To prevent drift between declared requirements, documentation, diagnostics (`semantica doctor`), and container targets, Semantica maintains dedicated policy verification tests `[tests/test_python_support_policy.py:1-105]()`.

### Python Support Policy Tests (`tests/test_python_support_policy.py`)
- **`requires-python` Source of Truth**: Parses the version range (e.g. `>=3.11,<3.14`) in `pyproject.toml` and validates that `cli.MIN_PYTHON` and `cli.MAX_PYTHON_EXCLUSIVE` match precisely `[tests/test_python_support_policy.py:27-50]()`.
- **Package Classifiers**: Checks that PyPI classifiers list exactly the supported minor versions `[tests/test_python_support_policy.py:52-59]()`.
- **Install Matrix Workflow**: Reads `.github/workflows/install-matrix.yml` to verify CI job matrices test the exact supported Python versions `[tests/test_python_support_policy.py:61-70]()`.
- **Docker Runtime Image**: Inspects `Dockerfile` to confirm runtime base images fall within the supported range `[tests/test_python_support_policy.py:72-79]()`.
- **Doctor Diagnostics**: Parameterizes checks for `cli._python_version_check()` across unsupported (`3.8`, `3.9`, `3.10`), supported (`3.11`, `3.13`), and warning (`3.14`) Python versions `[tests/test_python_support_policy.py:88-105]()`.

### Python Support Policy Verification Flow

Title: "PythonSupportPolicyVerificationFlow"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        A["SupportPolicyGate"] -- "validates" --> B["TestPythonSupportPolicy[tests/test_python_support_policy.py]"]
    end

    subgraph "CodeEntitySpace"
        B --> C["test_doctor_constants_match_requires_python"]
        B --> D["test_install_matrix_tests_exactly_the_supported_versions"]
        B --> E["test_docker_runtime_image_is_inside_the_supported_range"]
    end

    subgraph "VerificationTarget"
        C --> F["cli_module[semantica/cli/__init__.py]"]
        D --> G["install_matrix_yml[.github/workflows/install-matrix.yml]"]
        E --> H["dockerfile[Dockerfile]"]
    end
```
Sources: `[tests/test_python_support_policy.py:1-105]()`, `[pyproject.toml:1-30]()`

---

## Automated Documentation Validation (`docs_check.py`)

The `docs_check.py` script acts as a pre-merge gate for documentation integrity. It executes static verification passes across the documentation folder (`docs/`), guarding against broken references, stale URLs, missing frontmatter, and module coverage gaps `[docs_check.py:1-50]()`.

### Validation Checks Provided
- **Nav Integrity**: Verifies that every page referenced in `docs/docs.json` exists as a markdown file on disk `[docs_check.py:80-107]()`.
- **Internal Card Hrefs**: Validates all card references within documentation markdown files `[docs_check.py:110-120]()`.
- **Stale Repo URLs**: Detects outdated repository URLs or superseded forks `[docs_check.py:123-134]()`.
- **Frontmatter Presence**: Ensures reference page markdown files include valid YAML frontmatter `[docs_check.py:136-144]()`.
- **Banned Class Names**: Detects usage of known-deprecated class names in code snippets `[docs_check.py:146-166]()`.
- **Module Coverage**: Verifies module presence in index pages `[docs_check.py:168-183]()`.

### Documentation Validation Flow

Title: "DocumentationValidationFlow"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        A["DocumentationCheckGate"] -- "executes" --> B["DocsCheckScript[docs_check.py]"]
    end

    subgraph "CodeEntitySpace"
        B --> C["check_decorator[_check_decorator_functions]"]
        C --> D["nav_pages_validator[_check_nav_pages]"]
        C --> E["card_href_validator[_check_internal_card_hrefs]"]
    end

    subgraph "VerificationTarget"
        D --> F["docs_json_target[docs/docs.json]"]
        E --> G["markdown_files[docs/**/*.md]"]
    end
```
Sources: `[docs_check.py:1-120]()`, `[.github/workflows/docs.yml:1-40]()`

---

## Running the Test Suite

Developers can execute tests locally using standard `pytest` commands or validation scripts:

| Command | Description |
|---|---|
| `pytest` | Run all core unit tests |
| `pytest tests/test_security_regression_pr2.py` | Run security regression tests `[tests/test_security_regression_pr2.py:1-10]()` |
| `pytest tests/test_python_support_policy.py` | Run Python support policy consistency checks `[tests/test_python_support_policy.py:1-15]()` |
| `pytest tests/context/test_soft_floor_node_embeddings.py` | Run ranking semantics and node embedding tests `[tests/context/test_soft_floor_node_embeddings.py:1-20]()` |
| `python docs_check.py` | Run documentation validation checks `[docs_check.py:1-9]()` |

Sources: `[tests/test_security_regression_pr2.py:1-10]`, `[tests/test_python_support_policy.py:1-15]()`, `[tests/context/test_soft_floor_node_embeddings.py:1-20]()`, `[docs_check.py:1-9]()`

---

# Page: Benchmarks & Worked Examples

# Benchmarks & Worked Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/epcis/README.md](examples/epcis/README.md)
- [examples/epcis/events.json](examples/epcis/events.json)
- [examples/epcis/events_missing_parent.json](examples/epcis/events_missing_parent.json)
- [examples/epcis/walk_chain.py](examples/epcis/walk_chain.py)
- [examples/fibo-lei/README.md](examples/fibo-lei/README.md)
- [examples/fibo-lei/fibo-slice.ttl](examples/fibo-lei/fibo-slice.ttl)
- [examples/fibo-lei/records/1595HU08XQEECLKNGF93.ttl](examples/fibo-lei/records/1595HU08XQEECLKNGF93.ttl)
- [examples/fibo-lei/records/506700GE1G29325QX363.ttl](examples/fibo-lei/records/506700GE1G29325QX363.ttl)
- [examples/fibo-lei/records/HB7FFAZI0OMZ8PP8OE26.ttl](examples/fibo-lei/records/HB7FFAZI0OMZ8PP8OE26.ttl)
- [examples/fibo-lei/records/HWUPKR0MPOU8FGXBT394.ttl](examples/fibo-lei/records/HWUPKR0MPOU8FGXBT394.ttl)
- [examples/fibo-lei/records/UXIATLMNPCXXT5KR1S08.ttl](examples/fibo-lei/records/UXIATLMNPCXXT5KR1S08.ttl)
- [examples/fibo-lei/run.py](examples/fibo-lei/run.py)
- [tests/test_epcis_example.py](tests/test_epcis_example.py)
- [tests/test_fibo_lei_example.py](tests/test_fibo_lei_example.py)
- [tests/vector_store/test_performance_benchmarks.py](tests/vector_store/test_performance_benchmarks.py)

</details>



This leaf page documents the benchmarking infrastructure housed within `semantica/benchmarks` (including performance benchmarks for vector stores and decision intelligence) and the comprehensive collection of worked examples in the `examples/` directory. It details the benchmark runner, dataset loaders, system configurations, the benchmarking CLI, and production-grade examples such as FIBO-LEI financial records, EPCIS supply chain data, CI automation scripts, and high-performance Apache Arrow/Parquet columnar exports.

---

## 1. Benchmark Architecture & Core Infrastructure (`semantica/benchmarks`)

The benchmarking suite evaluates extraction accuracy, graph construction latency, vector retrieval relevance, and end-to-end pipeline throughput across different retrieval and extraction systems. The architecture decouples test datasets from execution runners and system adapters. Performance benchmarks are validated through modules like `tests/vector_store/test_performance_benchmarks.py`, which measures single-decision processing latency, batch processing throughput, search performance, and memory utilization using `psutil`.

```mermaid
graph TD
    DatasetLoader["NL Space: Benchmark Dataset Loader"] -->|Loads| BenchmarkDataset["Code Entity Space: BenchmarkDataset"]
    BenchmarkDataset -->|Feeds| BenchmarkRunner["Code Entity Space: BenchmarkRunner"]
    BenchmarkRunner -->|Evaluates| SystemAdapter["Code Entity Space: SystemAdapter"]
    SystemAdapter -->|Invokes| VectorStore["Code Entity Space: VectorStore / DecisionEmbeddingPipeline"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Benchmark runner pipeline bridging dataset definitions to system execution adapters and vector storage performance evaluations.*
Sources: `[.github/requirements/benchmark-extra.txt:1-89](), [tests/vector_store/test_performance_benchmarks.py:37-140]()`

---

## 2. Apache Arrow and Parquet Export Examples

To support analytics workloads and integration with data warehouses like Snowflake, BigQuery, Databricks, and DuckDB, Semantica provides explicit columnar export modules. These bypass dynamic type inference in favor of static Apache Arrow schemas.

### Arrow Exporter Implementation
The `ArrowExporter` class serializes entities and relationships into IPC file formats (`.arrow`) using rigid schemas.

### Parquet Exporter Implementation
The `ParquetExporter` class supports configurable compression codecs (`snappy`, `gzip`, `brotli`, `zstd`, `lz4`) for optimized storage and analytical retrieval.

```mermaid
graph TD
    RawData["NL Space: Raw Knowledge Graph Dict"] -->|Passed to| ParquetExporter["Code Entity Space: ParquetExporter.export"]
    ParquetExporter -->|Applies Schema| EntitySchema["Code Entity Space: ENTITY_SCHEMA"]
    ParquetExporter -->|Applies Codec| CompressionCodec["Code Entity Space: snappy / zstd / gzip"]
    EntitySchema & CompressionCodec -->|Writes File| ParquetWriter["Code Entity Space: PyArrow ParquetWriter"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Columnar export pipeline showing schema enforcement and compression routing.*
Sources: `[examples/parquet_export_example.py:1-50]()`

---

## 3. FIBO-LEI Financial Records Worked Example (`examples/fibo-lei`)

The `examples/fibo-lei/` directory provides an end-to-end financial ontology integration using the Financial Industry Business Ontology (FIBO) combined with Legal Entity Identifier (LEI) registry records.

- **`fibo-slice.ttl`**: A curated OWL/Turtle ontology slice containing corporate ownership structures, legal entity classifications, and issuing jurisdictions [examples/fibo-lei/fibo-slice.ttl:1-57](). This file includes copyright notices from the source ontologies (FIBO and OMG Commons) and is redistributed under the MIT License [examples/fibo-lei/fibo-slice.ttl:1-42]().
- **`records/`**: Individual Turtle files representing specific LEI entities (e.g., `HWUPKR0MPOU8FGXBT394.ttl`, `HB7FFAZI0OMZ8PP8OE26.ttl`, `UXIATLMNPCXXT5KR1S08.ttl`) [examples/fibo-lei/records/HWUPKR0MPOU8FGXBT394.ttl:1-35](). These records are sourced from GLEIF and converted to FIBO terms [examples/fibo-lei/records/UXIATLMNPCXXT5KR1S08.ttl:1-5]().
- **`run.py`**: Orchestrates the loading of the LEI turtle records, derives SHACL shapes from the FIBO slice, and runs SHACL validation against them [examples/fibo-lei/run.py:20-38](). It prints PASS or FAIL for each record and exits with code 0 only if all records conform [examples/fibo-lei/README.md:15-35](). The script defines namespaces for FIBO and Commons ontologies [examples/fibo-lei/run.py:40-55]() and specifies constraints derived from OWL axioms and external standards like ISO 17442 and GLEIF LEI-CDF [examples/fibo-lei/run.py:61-90](). It also includes a hand-written SHACL shape for inverse paths not generated by `SHACLGenerator` [examples/fibo-lei/run.py:96-107]() and checks for required types in records [examples/fibo-lei/run.py:113]().
- **`README.md`**: Provides detailed instructions on how to run the example, explains the files, and lists the specific constraints checked [examples/fibo-lei/README.md:1-117](). It highlights that the example runs offline without network access or credentials [examples/fibo-lei/README.md:9-10]().
- **`test_fibo_lei_example.py`**: Contains pytest tests that verify the `fibo-lei` example works as expected, both for conforming records and for various failure scenarios when constraints are violated [tests/test_fibo_lei_example.py:1-183](). This includes tests for invalid LEI format, missing legal names, incorrect jurisdiction codes, and invalid registration statuses [tests/test_fibo_lei_example.py:39-88]().

```mermaid
graph TD
    CLIRequest["NL Space: User CLI Request"] -->|Executes| RunScript["Code Entity Space: examples/fibo-lei/run.py"]
    RunScript -->|Calls| OntologyIngestor["Code Entity Space: semantica.ingest.OntologyIngestor"]
    OntologyIngestor -->|Parses| FiboSlice["Code Entity Space: examples/fibo-lei/fibo-slice.ttl"]
    RunScript -->|Calls| SHACLGenerator["Code Entity Space: semantica.ontology.SHACLGenerator"]
    SHACLGenerator -->|Derives Shapes| ValidationGraph["Code Entity Space: Validation Graph"]
    RunScript -->|Loads| RecordFiles["Code Entity Space: examples/fibo-lei/records/*.ttl"]
    RecordFiles & ValidationGraph -->|Validates via| SHACLValidator["Code Entity Space: semantica.ontology.run_shacl_validation"]
    SHACLValidator -->|Outputs Result| ConsoleOutput["Code Entity Space: System Console Exit Code"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: FIBO-LEI Worked Example Data Flow bridging Natural Language invocation to core extraction and validation modules.*
Sources: `[examples/fibo-lei/run.py:33-38](), [examples/fibo-lei/README.md:1-10]()`

---

## 4. Supply Chain Tracking, CI, and Additional Recipes

The wider `examples/` collection demonstrates operational deployments of Semantica subsystems:

- **EPCIS Supply Chain Tracking (`examples/epcis`)**: Models serial-shipping-container codes, event timestamps, and transformation events using semantic event graphs (`examples/epcis/walk_chain.py`, `examples/epcis/events.json`). The module validates event chains via `parentEventID` constraints and exports product passports as RDF turtles through `RDFExporter.export_to_rdf()` [examples/epcis/README.md:1-30](). Gaps or broken parent references in event sets trigger structured validation failures rather than raw tracebacks [examples/epcis/README.md:74-87]().
- **Arrow/Parquet Export Integration**: `examples/parquet_export_example.py` shows how extracted entity streams are dumped directly into compressed Parquet tables for offline analytical querying via DuckDB.
- **CI Workflow Integration**: Demonstrates headless execution of benchmark suites and regression verification within GitHub Actions pipelines (`.github/workflows/`). The `Dockerfile` also includes steps for installing benchmark-specific dependencies, ensuring a consistent environment for performance testing. The `.dockerignore` file explicitly excludes the `examples/` directory from the Docker build context to optimize image size [.dockerignore:1-100](). The `pep517-build.txt` and `pep517-build.in` files define the exact versions of build-system requirements (setuptools, wheel) used during CI and Docker builds, ensuring reproducibility and security `[.github/requirements/pep517-build.txt:1-14](), [.github/requirements/pep517-build.in:1-2]()`.

Sources: `[examples/fibo-lei/run.py](), [examples/epcis/README.md:1-99](), [.github/requirements/pep517-build.txt:1-14](), [.github/requirements/pep517-build.in:1-2]()`

---

# Page: Contributing & Community

# Contributing & Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/requirements/security-scan-tools-overrides.txt](.github/requirements/security-scan-tools-overrides.txt)
- [.github/requirements/security-scan-tools.txt](.github/requirements/security-scan-tools.txt)
- [.github/workflows/security-scan.yml](.github/workflows/security-scan.yml)
- [CITATION.cff](CITATION.cff)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [GROWTH.md](GROWTH.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [osv-scanner.toml](osv-scanner.toml)

</details>



Semantica is an open-source framework built in collaboration with researchers, engineers, and practitioners across multiple domains [CONTRIBUTING.md:1-3](). This page provides a high-level overview of the project's development workflow, community governance, security policies, support channels, and contribution guidelines.

As a parent page, it introduces core concepts and links directly to detailed child pages: [Contributing Guide](#9.1) and [Community, Governance & Citation](#9.2).

Sources: [CONTRIBUTING.md:1-3]()

## Overview of the Ecosystem

The Semantica ecosystem relies on a modular, plugin-based architecture designed for flexibility and community extensibility. Custom modules—such as specialized ingestors, vector stores, and reasoning engines—can be integrated without altering internal orchestration code [README.md:67-75]().

The project governance and security model is maintained by the core team in collaboration with the open-source community [SECURITY.md:1-25](). Contributors follow a standard fork-and-pull-request workflow, with issue assignment coordinated via `CONTRIBUTING.md` to prevent duplicate implementation efforts [CONTRIBUTING.md:22-41](). Academic and research use is supported through standardized metadata defined in `CITATION.cff` [CITATION.cff:1-20]().

### Mapping Natural Language to Code Entities

The following diagram bridges natural language community processes to the exact code entities and configuration files that implement them within the Semantica codebase.

**Community-to-Code Entity Map**

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserReport[""Bug_Report_Or_Feature_Request""]
        CodeContrib[""Feature_Implementation""]
        ReviewProcess[""Maintainer_Code_Review""]
        CommunitySupport[""Community_Support_&_Discussions""]
    end

    subgraph "Code_Entity_Space"
        GH_Issues[""GitHub_Issues_And_Discussions""]
        GH_Discussions[""GitHub_Discussions""]
        DiscordChannel[""Discord_Server""]
        CONTRIBUTING_MD[""CONTRIBUTING.md""]
        SECURITY_MD[""SECURITY.md""]
        CITATION_CFF[""CITATION.cff""]
    end

    UserReport -- "Reported_via" --> GH_Issues
    CodeContrib -- "Guided_by" --> CONTRIBUTING_MD
    ReviewProcess -- "Governed_by" --> SECURITY_MD
    CommunitySupport -- "Channels" --> GH_Discussions
    CommunitySupport -- "Channels" --> DiscordChannel
    CommunitySupport -- "Metadata" --> CITATION_CFF
```

Sources: [CONTRIBUTING.md:22-41](), [SECURITY.md:1-25](), [CITATION.cff:1-20]()

## Contributing Guide

We welcome contributions of all kinds, including code enhancements, documentation improvements, test coverage expansion, and cookbook tutorials [CONTRIBUTING.md:60-158](). Contributors are guided by explicit issue assignment and duplicate prevention protocols [CONTRIBUTING.md:22-57]().

To begin developing, contributors fork the repository, install development dependencies, and execute validation checks. All pull requests are verified against code style standards and automated security scans [SECURITY.md:23-35]().

For step-by-step instructions on forking, environment setup, pre-commit hooks, and code review criteria, see [Contributing Guide](#9.1).

Sources: [CONTRIBUTING.md:22-57](), [SECURITY.md:23-35]()

### Development and Quality Control Workflow

The lifecycle of a contribution from local implementation to verification is mapped to code quality tools and runners below.

**Contribution Validation Workflow**

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        LocalClone[""Fork_&_Clone_Repository""]
        DevInstall[""Setup_Dev_Environment""]
        CodeChanges[""Implement_Changes""]
        PR_Submission[""Submit_Pull_Request""]
    end

    subgraph "Code_Entity_Space"
        GitBranch[""git_checkout_-b_feature/fix""]
        SecurityScan[""security-scan.yml""]
        PytestSuite[""pytest_test_suite""]
        GitHubActionsCI[""ci.yml""]
    end

    LocalClone --> DevInstall
    DevInstall --> GitBranch
    GitBranch --> CodeChanges
    CodeChanges -- "Scanned_by" --> SecurityScan
    CodeChanges -- "Verified_by" --> PytestSuite
    PytestSuite --> PR_Submission
    PR_Submission -- "Automated_Checks" --> GitHubActionsCI
```

Sources: [CONTRIBUTING.md:34-38](), [.github/workflows/security-scan.yml:1-149]()

## Community, Governance & Citation

Semantica is licensed under the terms of the **MIT License**, permitting free personal and commercial use [CITATION.cff:1-9](). 

Community support is organized across real-time channels like Discord and long-form channels like GitHub Discussions [CONTRIBUTING.md:5](). Security vulnerabilities are handled privately under a structured disclosure and response framework [SECURITY.md:17-50]().

For detailed coverage of governance roles, support tiers, citation formats, and security policies, see [Community, Governance & Citation](#9.2).

Sources: [CITATION.cff:1-9](), [CONTRIBUTING.md:5](), [SECURITY.md:17-50]()

## Summary Table

| Resource | Purpose | Link |
| :--- | :--- | :--- |
| **Contributing Guide** | Development setup, coding standards, and PR process. | [Contributing Guide](#9.1) |
| **Governance & Citation** | Decision model, project roles, support channels, and citation format. | [Community, Governance & Citation](#9.2) |

Sources: [CONTRIBUTING.md:1-158](), [SECURITY.md:1-150](), [CITATION.cff:1-20]()

---

# Page: Contributing Guide

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/requirements/security-scan-tools-overrides.txt](.github/requirements/security-scan-tools-overrides.txt)
- [.github/requirements/security-scan-tools.txt](.github/requirements/security-scan-tools.txt)
- [.github/workflows/security-scan.yml](.github/workflows/security-scan.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [SECURITY.md](SECURITY.md)
- [osv-scanner.toml](osv-scanner.toml)
- [pyproject.toml](pyproject.toml)
- [requirements-ci.txt](requirements-ci.txt)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

The scope of this guide encompasses all code, documentation, tests, and community contributions within the Semantica repository (`semantica-agi/semantica`). It establishes rigorous patterns to maintain high code quality, consistent versioning, and seamless collaboration across subsystems [CONTRIBUTING.md:1-3](). Note that Semantica requires **Python 3.11–3.13** (Python 3.10 is no longer supported as of release 0.8.0 due to upstream security requirements in core dependencies like Pillow) [pyproject.toml:26-26](), [SECURITY.md:10-10]().

Sources: `CONTRIBUTING.md:1-3`, `pyproject.toml:26-26`, `SECURITY.md:10-10`

---

## Forking & Development Environment Setup

To begin contributing, set up your local development environment with the appropriate dependencies and developer extras [CONTRIBUTING.md:11-16]().

1.  **Fork and Clone**: Fork the repository on GitHub and clone your fork locally [CONTRIBUTING.md:14-16]().
    ```bash
    git clone https://github.com/your-username/semantica.git
    cd semantica
    git remote add upstream https://github.com/semantica-agi/semantica.git
    ```
2.  **Virtual Environment & Dependencies**: Ensure you are running Python 3.11, 3.12, or 3.13 [pyproject.toml:26-26]():
    ```bash
    python -m venv venv
    source venv/bin/activate  # Windows: venv\Scripts\activate
    pip install -e ".[dev]"
    ```
    The `[dev]` extra installs necessary dependencies for testing, formatting, and linting.
3.  **Health Check**: Use the CLI diagnostic tool (`semantica doctor`) and initialization wizard (`semantica init`) for environment validation and initial configuration.

### Diagram: Setup & Environment Natural Language to Code Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        "DeveloperSetup"["Environment Setup & Installation [CONTRIBUTING.md:11-16]"]
        "DiagnosticCheck"["Health Check & Diagnostics [semantica doctor]"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        "PyProject"["Package Configuration [pyproject.toml:26-26]"]
        "VirtualEnv"["Virtual Environment [venv/]"]
        "CLIModule"["CLI Package [semantica/cli/]"]
    end

    "DeveloperSetup" --> "PyProject"
    "PyProject" --> "VirtualEnv"
    "DiagnosticCheck" --> "CLIModule"
```

Sources: `CONTRIBUTING.md:11-16`, `pyproject.toml:26-26`

---

## Coding Conventions & Quality Checks

To maintain code health, Semantica enforces formatting, import sorting, and linting standards through pre-commit hooks and CI workflows [CONTRIBUTING.md:60-70]().

### Essential Tools & Commands

| Tool       | Purpose               | Command                              |
|:-----------|:----------------------|:-------------------------------------|
| Black      | Code formatter        | `black semantica/ tests/`            |
| isort      | Import sorting        | `isort semantica/ tests/`            |
| flake8     | Linting & style check | `flake8 semantica/`                  |
| pre-commit | Git hooks automation  | `pre-commit install` (run once)      |

### Style Guidelines

-   Use meaningful variable and function names.
-   Adhere to PEP 8 standards for Python code.
-   Write clear docstrings for all public functions and classes [CONTRIBUTING.md:67-67]().
-   Include type hints for parameters and return values [CONTRIBUTING.md:67-67]().
-   Avoid long function bodies; prefer modular design.

Sources: `CONTRIBUTING.md:60-70`

---

## Pre-Commit Hooks Setup

The project uses [pre-commit](https://pre-commit.com/) to manage hooks that automate checks before commits.

### Installation & Usage

Install once in your repository after cloning:

```bash
pip install pre-commit
pre-commit install
```

Pre-commit will automatically run configured linters, formatters, and static analysis on changed files before allowing the commit to proceed. To manually run all hooks on all files:

```bash
pre-commit run --all-files
```

Sources: `CONTRIBUTING.md:60-70`

---

## Running Tests & Validation Infrastructure

Testing is mandatory for feature additions and bug fixes. The `tests/` directory mirrors the primary package structure `semantica/` facilitating easy navigation [CONTRIBUTING.md:104-111]().

### Running Tests and Building Packages

-   **Run All Tests**:
    ```bash
    pytest
    ```
    This runs the complete test suite including unit and integration tests.

-   **Build Distribution Artifacts**:
    ```bash
    python -m build
    ```
    Ensures your changes package correctly before submitting a PR.

### Diagram: Testing Space to Code Entities Mapping

```mermaid
graph LR
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        "TestRequirement"["Test Specification & Quality Goals [CONTRIBUTING.md:104-111]"]
        "VersionTracking"["Audit & Compliance Requirements [SECURITY.md:1-12]"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        "TestsDir"["Test Directory [tests/]"]
        "CorePkg"["Core Module [semantica/]"]
        "PytestRunner"["Pytest Engine [pytest CLI]"]
    end

    "TestRequirement" --> "TestsDir"
    "VersionTracking" --> "CorePkg"
    "TestsDir" --> "PytestRunner"
```

Sources: `CONTRIBUTING.md:104-111`, `SECURITY.md:1-12`

---

## Submitting PRs, Issue Workflows & Code Review Process

Semantica follows a structured issue-first workflow to coordinate efforts and prevent duplicate implementations [CONTRIBUTING.md:22-31]().

### Steps for Working on Issues and PRs

1.  **Find an Issue**: Choose an open issue, preferably labeled [`good first issue`](https://github.com/semantica-agi/semantica/labels/good%20first%20issue) [CONTRIBUTING.md:13-13]().
2.  **Reserve the Issue**: Comment *"I'd like to take this on"* to signal intent and request assignment [CONTRIBUTING.md:28-28]().
3.  **Wait for Maintainer Assignment**: The maintainers will assign the issue to you before work starts [CONTRIBUTING.md:30-30]().
4.  **Branch Creation and Development**:
    -   Create a topic branch:
        ```bash
        git checkout -b feature/short-description
        ```
    -   Implement your changes isolated to the issue's scope [CONTRIBUTING.md:34-36]().
5.  **Open a Focused Pull Request (PR)**: Link your PR to the issue with keywords like `Closes #<issue-number>` for automated issue closure [CONTRIBUTING.md:38-38]().

### PR Triage & Duplicate Management

Maintain a smooth review process by following the project's priority rules:
-   PRs from the original issue author get precedence [CONTRIBUTING.md:50-50]().
-   Assigned contributors' PRs are reviewed ahead [CONTRIBUTING.md:51-51]().
-   Contributors with consistent repository activity get preference [CONTRIBUTING.md:52-52]().
-   Duplicate or conflicting PRs may be closed early to avoid wasted effort [CONTRIBUTING.md:53-53]().

Sources: `CONTRIBUTING.md:22-40`, `CONTRIBUTING.md:48-56`

---

## Security & Supply-Chain Considerations

Contributors must ensure that all contributions adhere to Semantica's security policies [SECURITY.md:1-12]():
-   **Never commit API keys or credentials** to the repository [SECURITY.md:96-98]().
-   **Validate and sanitize inputs** to prevent injection attacks [SECURITY.md:103-105]().
-   Third-party Actions and dependencies are strictly audited and pinned via workflows like `verify-action-pins.yml` [SECURITY.md:128-132]().
-   Security scanning tools like `pip-audit` and static analyzers are integrated into [.github/workflows/security-scan.yml]() to identify vulnerabilities.

Sources: `SECURITY.md:1-12`, `SECURITY.md:96-105`, `SECURITY.md:128-132`, `.github/workflows/security-scan.yml:1-149`

---

# Page: Community, Governance & Citation

# Community, Governance & Citation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CITATION.cff](CITATION.cff)
- [GROWTH.md](GROWTH.md)
- [README.md](README.md)
- [semantica/cli.py](semantica/cli.py)
- [semantica/vector_store/vector_store.py](semantica/vector_store/vector_store.py)
- [tests/cli/test_cli_find_path.py](tests/cli/test_cli_find_path.py)
- [tests/test_cli_commands.py](tests/test_cli_commands.py)
- [tests/vector_store/test_vector_manager_persistent.py](tests/vector_store/test_vector_manager_persistent.py)

</details>



## Purpose & Scope

This page details the community ecosystem, open governance model, support channels, issue and discussion templates, contribution guidelines, versioning and changelog conventions, academic citation formats, and licensing terms governing Semantica [docs/community.md:7-8](), [docs/governance.md:7-8](), [docs/project-license.md:3-7](), [SUPPORT.md:69-76](). It establishes the operational framework for how contributors and users interact with the project repository, report security vulnerabilities, adhere to the Code of Conduct, and integrate Semantica into academic or commercial workloads.

Sources: [docs/community.md:7-8](), [docs/governance.md:7-8](), [docs/project-license.md:3-7](), [SUPPORT.md:69-76]()

## Community Ecosystem & Support Channels

The Semantica community encompasses researchers, enterprise engineers, and open-source practitioners building structured, auditable knowledge systems in regulated domains [docs/community.md:7-8](), [docs/community-projects.md:11-35]().

### Community Projects & Integrations

Deployments and extensions span several domains:
- **Research & Academia**: Academic literature citation mapping, biomedical knowledge graphs linking PubMed/preprint feeds, and social network analysis over entity-linked graphs [docs/community-projects.md:16-24]().
- **Enterprise & Industry**: Business intelligence knowledge bases, cybersecurity threat intelligence graphs, healthcare patient safety tracking, financial compliance pipelines (SOX/GDPR/MiFID II), and legal contract analysis [docs/community-projects.md:25-35]().
- **Supported Integrations**: Built-in support spans vector databases (FAISS, Pinecone, Weaviate, Qdrant, Milvus, PgVector), graph databases (Neo4j, FalkorDB, Apache AGE, Amazon Neptune), LLM providers (OpenAI, Anthropic, Google Gemini, Groq, Ollama, HuggingFace, DeepSeek, Novita AI, LiteLLM), and NLP libraries (spaCy, NLTK, Sentence Transformers, FastEmbed) [docs/community-projects.md:43-85]().
- **Plugin Registry Extensibility**: Custom extensions can be registered via `semantica.ingest.registry` method registry patterns [docs/community-projects.md:90-110]().

Sources: [docs/community-projects.md:11-110]()

### Support & Communication Channels

Users can access community support and report issues through designated channels:
- **GitHub Discussions**: Used for general questions (`Q&A`), feature ideas, and project showcases [docs/community.md:10-16](), [.github/SUPPORT.md:9-17]().
- **Discord Server**: Real-time community chat and coordination [docs/community.md:61-67](), [SUPPORT.md:26-30]().
- **GitHub Issues**: Structured bug reports and feature requests [docs/community.md:10-16](), [SUPPORT.md:32-38]().
- **Security Disclosures**: Private vulnerability reporting via security advisories or designated reporting contacts rather than public issue trackers [SUPPORT.md:69-76](), [CODE_OF_CONDUCT.md:57-62]().

Sources: [docs/community.md:10-16](), [SUPPORT.md:32-76](), [.github/SUPPORT.md:9-17](), [CODE_OF_CONDUCT.md:57-62]()

### Code Entity Space: Support & Community Flow

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        "UserQuestion"["User Question or Q&A"]
        "BugReport"["Bug Report or Issue"]
        "SecurityReport"["Vulnerability Disclosure"]
    end

    subgraph "Code_Entity_Space"
        "GitHubDiscussions"["GitHub Discussions .github/DISCUSSION_TEMPLATE"]
        "GitHubIssues"["GitHub Issues SUPPORT.md"]
        "SecurityPolicy"["Security Policy SUPPORT.md"]
        "DiscordServer"["Discord Server Link docs/community.md"]
    end

    "UserQuestion" --> "GitHubDiscussions"
    "UserQuestion" --> "DiscordServer"
    "BugReport" --> "GitHubIssues"
    "SecurityReport" --> "SecurityPolicy"
```

Sources: [docs/community.md:10-16](), [SUPPORT.md:69-76](), [.github/SUPPORT.md:9-17]()

## Governance Model, Roles & Review Process

Semantica is maintained under an open governance model balancing maintainer oversight with broad community participation [docs/governance.md:7-8]().

### Project Roles

- **Maintainers**: Core team members who review and merge pull requests, oversee releases, maintain code quality, and define project direction [docs/governance.md:12-12]().
- **Contributors**: Individuals contributing code, documentation, tests, or bug reports, recognized via the `CONTRIBUTORS.md` specification [docs/governance.md:13-13](), [CONTRIBUTORS.md:1-114]().
- **Community Members**: Users participating in discussions, sharing use cases, and providing feedback [docs/governance.md:14-14]().

Sources: [docs/governance.md:10-15](), [CONTRIBUTORS.md:1-114]()

### Decision Process & Release Cadence

- **Code Contributions**: Initiated via GitHub Issues, discussed by the community, implemented in a pull request, reviewed by maintainers, and merged upon passing CI checks [docs/governance.md:21-27]().
- **Major Decisions**: Require an RFC posted in GitHub Issues with a minimum one-week community discussion window [docs/governance.md:29-34]().
- **Semantic Versioning**: Adheres to `MAJOR.MINOR.PATCH` cadence (`MAJOR` for breaking changes, `MINOR` for backward-compatible features, `PATCH` for bug fixes) [docs/governance.md:36-45]().

Sources: [docs/governance.md:17-45]()

### Code Review & Project Goals

- **Code Review**: Evaluated against functionality, code quality, test coverage, documentation, performance, and security [docs/governance.md:47-56]().
- **Project Goals**: Usability, reliability, performance, extensibility via the `PluginRegistry` pattern, and an inclusive community [docs/governance.md:66-73]().

Sources: [docs/governance.md:47-73]()

## Issue, Discussion Templates & Contribution Infrastructure

Structured templates govern community inputs to ensure sufficient context is provided for triage.

### Templates & Conduct

- **Discussion & Issue Templates**: Categorized templates (such as `.github/DISCUSSION_TEMPLATE/ideas.md`) capture question details, objectives, reproduction attempts, code examples, and environment metadata [docs/community.md:10-16](), [.github/DISCUSSION_TEMPLATE/ideas.md:1-73]().
- **Code of Conduct**: Enforces the Contributor Covenant Code of Conduct across all communication spaces [CODE_OF_CONDUCT.md:1-125](), [docs/community.md:18-28]().
- **Contributor Guidelines**: Step-by-step instructions for setting up the development environment, running tests via `pytest`, and maintaining style conventions (`Black`, `isort`, `flake8`) [docs/contributing-guide.md:10-49]().

Sources: [docs/community.md:10-28](), [docs/contributing-guide.md:10-49](), [CODE_OF_CONDUCT.md:1-125](), [.github/DISCUSSION_TEMPLATE/ideas.md:1-73]()

## Licensing & Academic Citation

### Licensing

Semantica is open source under the permissive **MIT License**, permitting free personal and commercial use [docs/project-license.md:3-7](). Third-party dependencies maintain compatible licenses (PSF, BSD, Apache 2.0, MIT) [docs/project-license.md:59-70]().

Sources: [docs/project-license.md:1-78]()

### Academic Citation

When citing Semantica in research, use the standard citation format defined in `CITATION.cff`:
```bibtex
@software{semantica2026,
  title  = {Semantica: Graph-Native Infrastructure for Context and Accountable AI Systems},
  author = {Semantica},
  year   = {2026},
  url    = {https://github.com/semantica-agi/semantica},
  doi    = {10.5281/zenodo.XXXXXXX}
}
```

Sources: [CITATION.cff:1-20](), [docs/project-license.md:77-80]()

### Code Entity Space: Governance, Licensing & Metadata

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        "LicenseTerms"["MIT License Terms"]
        "ProjectVersion"["Semantic Versioning Data"]
        "CitationFormat"["BibTeX Academic Citation"]
    end

    subgraph "Code_Entity_Space"
        "ProjectLicense"["docs/project-license.md"]
        "GovernanceDoc"["docs/governance.md"]
        "SecurityMd"["SUPPORT.md"]
        "CitationCff"["CITATION.cff"]
    end

    "LicenseTerms" --> "ProjectLicense"
    "ProjectVersion" --> "GovernanceDoc"
    "CitationFormat" --> "CitationCff"
    "LicenseTerms" --> "SecurityMd"
```

Sources: [CITATION.cff:1-20](), [docs/project-license.md:1-35](), [docs/governance.md:1-45](), [SUPPORT.md:1-78]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/reference/mcp_server.md](docs/reference/mcp_server.md)
- [docs/reference/provenance.md](docs/reference/provenance.md)
- [semantica/cli.py](semantica/cli.py)
- [semantica/context/_graph_cache.py](semantica/context/_graph_cache.py)
- [semantica/context/context_graph.py](semantica/context/context_graph.py)
- [semantica/export/arrow_exporter.py](semantica/export/arrow_exporter.py)
- [semantica/export/csv_exporter.py](semantica/export/csv_exporter.py)
- [semantica/export/graph_exporter.py](semantica/export/graph_exporter.py)
- [semantica/kg/node_embeddings.py](semantica/kg/node_embeddings.py)
- [semantica/mcp_server/__init__.py](semantica/mcp_server/__init__.py)
- [semantica/provenance/bridge_axiom.py](semantica/provenance/bridge_axiom.py)
- [semantica/provenance/manager.py](semantica/provenance/manager.py)
- [semantica/utils/__init__.py](semantica/utils/__init__.py)
- [semantica/utils/exceptions.py](semantica/utils/exceptions.py)
- [semantica/vector_store/vector_store.py](semantica/vector_store/vector_store.py)
- [semantica_mcp/mcp/session.py](semantica_mcp/mcp/session.py)
- [semantica_mcp/mcp/tools/decisions.py](semantica_mcp/mcp/tools/decisions.py)
- [semantica_mcp/mcp/tools/graph.py](semantica_mcp/mcp/tools/graph.py)
- [tests/cli/test_cli_find_path.py](tests/cli/test_cli_find_path.py)
- [tests/context/test_causal_chain_active_view.py](tests/context/test_causal_chain_active_view.py)
- [tests/context/test_context_graph_causal_chain_scaling.py](tests/context/test_context_graph_causal_chain_scaling.py)
- [tests/context/test_trace_decision_active_view.py](tests/context/test_trace_decision_active_view.py)
- [tests/export/test_nested_confidence_export.py](tests/export/test_nested_confidence_export.py)
- [tests/provenance/test_bridge_axiom.py](tests/provenance/test_bridge_axiom.py)
- [tests/provenance/test_strict_diagnostics.py](tests/provenance/test_strict_diagnostics.py)
- [tests/provenance/test_strict_persistence.py](tests/provenance/test_strict_persistence.py)
- [tests/test_cli_commands.py](tests/test_cli_commands.py)
- [tests/test_mcp_graph_source_freshness.py](tests/test_mcp_graph_source_freshness.py)
- [tests/test_mcp_server_link_persistence.py](tests/test_mcp_server_link_persistence.py)
- [tests/vector_store/test_vector_manager_persistent.py](tests/vector_store/test_vector_manager_persistent.py)

</details>



This page provides full technical definitions for codebase-specific terms, architectural patterns, abbreviations, and domain concepts used across the Semantica codebase. It bridges high-level architectural concepts to the concrete Python classes, functions, and modules that implement them, serving as a comprehensive reference for onboarding engineers and technical contributors.

---

## Core Concepts & Architecture

### Context Graph
A structured, queryable graph representation of an agent's knowledge, decisions, and reasoning paths. Unlike a static Knowledge Graph, a Context Graph is dynamic, in-memory capable, and supports advanced analytics like community detection, centrality, and path finding. It also supports deterministic, human-editable Markdown round-trip persistence.

- **Implementation:** `ContextGraph` class in `[semantica/context/agent_memory.py:180-188]()`.
- **Key Features:** In-memory GraphStore, decision recording (`record_decision()`), precedent search, causal analysis, centrality and community detection, node embeddings, path finding, and link prediction.
- **Core Methods:** `record_decision()` `[semantica/context/agent_memory.py:180-188]()`, `trace_decision_causality()` `[semantica/context/context_retriever.py:116-127]()`.

The `ContextGraph` serves as the fundamental knowledge structure that the AI agent interacts with, enabling reasoning, explainability, and analytics over the agent's memory and knowledge.

Sources: `[semantica/context/agent_memory.py:180-188]()`, `[semantica/context/context_retriever.py:116-127]()`

### Decision Intelligence
The framework treating AI agent decisions as first-class, auditable graph objects with full provenance and causal links.

- **Core Interface:** Provided by `AgentContext` (`decision_tracking=True`) `[docs/reference/context.md:20-69]()`.
- **Recording:** Done mainly via `DecisionRecorder` and `ContextGraph.record_decision()` methods. `DecisionRecorder` and `AgentContext` can gain opt-in `evaluators`/`eval_config` constructor parameters that run `semantica.evals` evaluators automatically during `record_decision()`, storing `eval_score`/`eval_passed`/`eval_details` in `Decision.metadata` `[CHANGELOG.md:10-14]()`.
- **Decision Model:** Decisions include attributes like category, scenario, reasoning, outcome, confidence, associated entities, and decision maker.
- **Analysis & Tracing:** Includes finding decision precedents, analyzing influence, tracing causal chains, and policy enforcement.

This allows the system to build an auditable, explainable chain of decisions linked to their reasons and outcomes, crucial for regulatory compliance and enterprise-grade AI governance.

Sources: `[CHANGELOG.md:10-14]`, `[docs/reference/context.md:20-69]`, `[semantica/context/agent_memory.py:180-188]()`

### Bi-temporal Modeling
A temporal data modeling strategy capturing two dimensions of time:

1. **Valid Time:** When a fact was true in the real world (`valid_from`, `valid_until`).
2. **Record Time:** When a fact was recorded or asserted in the system (`recorded_at`).

This supports querying the state of the knowledge graph at any point in time with auditability.

- **Implementation:** `TemporalGraphQuery` for querying temporal snapshots `[docs/modules.md:145-153]()`.
- **Temporal Reasoning:** Incorporates Allen's Interval Algebra relations for reasoning about temporal intervals.

Sources: `[docs/modules.md:145-153]()`

### Provenance (W3C PROV-O)
Data lineage mechanism to track and manage the origin, history, and transformations of graph data.

- **Implementation:** Encapsulated in `ProvenanceManager` `[semantica/provenance/manager.py:79-115]()`.
- **Storage:** Provenance data stored in SQLite with tamper-evident hashes and hash chaining enforcing data integrity.
- **Key Functions:** `compute_checksum()`, linkage via `previous_checksum`.

This layer ensures every fact in the graph can be traced back to its original source and transformations, vital for accountability and compliance with standards like HIPAA, SOX, and GDPR.

Sources: `[semantica/provenance/manager.py:79-115]`, `[docs/reference/provenance.md:16-28]()`

### Schema-Guided Extraction Validation
A deterministic extraction validator ensuring that extracted entities and relations conform to a domain ontology schema.

- **Components:** `SchemaValidator` and `ExtractionSchema`
- **Purpose:** To verify entity labels and predicates strictly follow ontology `domain`/`range` constraints.
- **Introduced:** As a complement to confidence-based validators.

This validator performs offline, rule-based compliance checks on extraction outputs for higher data quality.

Sources: `[semantica/provenance/manager.py:79-115]()`

---

## Data Pipeline Terminology

### Ingestor
A class responsible for loading raw data from various external sources and converting it into a uniform internal representation (`SourceDocument` or structured records).

- **Examples:** `FileIngestor`, `DatabricksIngestor`, `SnowflakeIngestor` `[CHANGELOG.md:20-22]()`
- **Role:** Abstracts file system, web, API, and database ingestion.
- **Output:** Documents with `.text` and `.metadata` or structured tabular data.

Sources: `[CHANGELOG.md:20-22]()`

### Semantic Extraction
The NLP process extracting structured knowledge from text: named entities, relations, and triplets.

- **Extractors:** `NamedEntityRecognizer`, `RelationExtractor`, `TripletExtractor` `[semantica/mcp_server/__init__.py:143-172]()`
- **Methods:** Pattern-based (fast, no API key), ML-based (spaCy), and LLM-based (multiple providers).
- **Providers:** OpenAI, Groq, Gemini, Anthropic, Ollama, DeepSeek, Novita, LiteLLM, Instructor.

Sources: `[semantica/mcp_server/__init__.py:143-172]()`

### Entity Resolution / Deduplication
The process of detecting and merging multiple graph nodes that represent the same real-world entity during graph construction.

- **Implementation:** Enabled via `GraphBuilder(merge_entities=True)` which uses semantic similarity metrics.
- **Impact:** Prevents duplication of entities like "Apple", "Apple Inc.", or "AAPL".

Sources: `[semantica/export/graph_exporter.py:46-67]()`

---

## Technical Mapping Diagrams

### Diagram 1: Transformation from Natural Language to Code Entities via Semantic Extraction
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL["RawTextAppleIncFounders"]
    end

    subgraph "Semantic_Extraction_Module"
        NER["NamedEntityRecognizer_extract"]
        REL["RelationExtractor_extract"]
        LLM["LLMProvider_generate_with_schema"]
    end

    subgraph "Code_Entity_Space"
        ENT["EntityObject"]
        RELN["RelationObject"]
    end

    NL --> NER
    NL --> REL
    NER --> LLM
    REL --> LLM
    LLM --> ENT
    LLM --> RELN
```
This diagram shows how input text flows through semantic extractors, optionally invoking LLM providers, to produce structured entity and relation objects.

Sources: `[semantica/mcp_server/__init__.py:143-172]()`

### Diagram 2: Agent Decision Recording & Intelligence Layer Integration
```mermaid
graph LR
    subgraph "Agent_Layer"
        AC["AgentContext_record_decision"]
    end

    subgraph "Context_Graph_Layer"
        CG["ContextGraph_record_decision"]
        CA["CausalChainAnalyzer_get_causal_chain"]
        PE["PolicyEngine_check_compliance"]
    end

    subgraph "Provenance_Storage"
        DS["DecisionDataclass"]
        PM["ProvenanceManager_save_entry"]
        SS["SQLiteStorageStore"]
    end

    AC --> CG
    CG --> CA
    CG --> PE
    CG --> DS
    CG --> PM
    PM --> SS
```
This diagram captures the flow from agent-initiated decision recording through the `ContextGraph`, integration with causal and policy engines, and recording provenance.

Sources: `[semantica/context/agent_memory.py:180-188]`, `[semantica/provenance/manager.py:169-187]()`

### Diagram 3: Context Retrieval with Trust-Tier Grading
```mermaid
graph TD
    subgraph "Query_Input"
        Q[("UserQuery")]
    end

    subgraph "Context_Retrieval"
        CR["ContextRetriever_retrieve"]
        VS["VectorStore_search"]
        KG["KnowledgeGraph_query"]
        MEM["AgentMemory_retrieve"]
    end

    subgraph "Trust_Tier_Grading"
        TC["TierCalculator_grade_fact"]
        PM["ProvenanceManager_get_all_sources"]
    end

    subgraph "Output"
        RC["RetrievedContextWithTrustTier"]
    end

    Q --> CR
    CR --> VS
    CR --> KG
    CR --> MEM
    CR --> TC
    TC --> PM
    TC --> RC
    VS --> RC
    KG --> RC
    MEM --> RC
```
This diagram illustrates the process of context retrieval, highlighting the integration of `Trust-tier grading`. The `ContextRetriever` gathers information from various sources, which is then passed to the `TierCalculator` to assign a trust tier based on evidence quality, including the number of distinct sources from the `ProvenanceManager`. The final `RetrievedContext` includes this trust tier.

Sources: `[CHANGELOG.md:15-18]`, `[semantica/provenance/manager.py:79-115]()`

### Diagram 4: Relational Schema Mapping to Graph Entities
```mermaid
graph TD
    subgraph "Relational_Data_Source"
        DBI["DBIngestor"]
        SFI["SnowflakeIngestor"]
        DBRI["DatabricksIngestor"]
        DF["DataFrame"]
        RD["RowDicts"]
    end

    subgraph "Schema_Mapping"
        RSM["RelationalSchemaMapper"]
    end

    subgraph "Graph_Construction"
        GB["GraphBuilder"]
        OG["OntologyGenerator"]
    end

    DBI --> RSM
    SFI --> RSM
    DBRI --> RSM
    DF --> RSM
    RD --> RSM
    RSM --> GB
    RSM --> OG
```
This diagram shows how relational data from various ingestors or data structures like DataFrames and row dictionaries are processed by the `RelationalSchemaMapper`. This mapper transforms the relational schema into the `{"entities", "relationships"}` format consumed by the `GraphBuilder` and `OntologyGenerator`, tagging each entity and relationship with its source for credibility tracking.

Sources: `[CHANGELOG.md:20-22]`, `[semantica/export/graph_exporter.py:46-67]()`

---

## Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **AgentContext** | High-level API for agent memory, retrieval, decision tracking, and graph-backed context. | `AgentContext` class `[docs/reference/context.md:20-20]()` |
| **AgentMemory** | Persistent, vector-backed memory manager integrating semantic embeddings and knowledge graph context. | `AgentMemory` class `[semantica/context/agent_memory.py:180-188]()` |
| **Allen Interval** | Temporal relations for reasoning about intervals (before, overlaps, during, etc.). | Referenced in temporal reasoning `[docs/modules.md:145-153]()` |
| **Causal Chain** | A linked sequence of decisions showing their influence on subsequent decisions. | `CausalChainAnalyzer` `[docs/reference/context.md:27-27]()` |
| **ContextRetriever** | Fuses vector similarity, graph traversal, and agent memory for hybrid retrieval, including trust-tier grading. | `ContextRetriever` class `[semantica/context/context_retriever.py:116-127]()` |
| **Datalog** | Declarative language for recursive logical reasoning and querying over graph data. | `DatalogReasoner` `[docs/modules.md:176-180]()` |
| **DecisionRecorder** | Records decisions with embeddings, causal chains, and metadata, optionally running evaluators. | `DecisionRecorder` class `[CHANGELOG.md:10-14]()` |
| **Docling** | Advanced PDF parser supporting layout, tables, and OCR for complex documents. | `DoclingParser` `[docs/modules.md:70-80]()` |
| **Entity Linker** | Resolves entity mentions to canonical URIs and creates typed edges linking them in the graph. | `EntityLinker` `[semantica/context/agent_memory.py:134-134]()` |
| **ErasureCoordinator** | Handles GDPR-compliant erasure of entities across memory, graph, and vector stores, generating audit receipts. | `ErasureCoordinator` `[docs/reference/context.md:28-28]()` |
| **GraphRAG** | Retrieval-Augmented Generation using graph traversal for grounded LLM responses. | `ContextRetriever` `[docs/reference/context.md:24-24]()` |
| **Hybrid Search** | Combination of semantic vector search and structural graph search to retrieve rich context. | `ContextGraph` hybrid search functionality `[semantica/context/agent_memory.py:180-188]()` |
| **Namespace Manager** | Manages RDF namespaces and handles conflicts in ontologies. | `NamespaceManager` `[semantica/provenance/manager.py:47-53]()` |
| **ProvenanceManager** | Tracks data lineage using W3C PROV-O in a tamper-evident SQLite store with hash chain integrity. | `ProvenanceManager` `[semantica/provenance/manager.py:79-115]()` |
| **SourceDocument** | Unified internal data structure representing ingested documents with text and metadata. | Represented in ingestion and parsing modules `[docs/modules.md:31-34]()` |
| **Triplet** | A semantic triple representing subject-predicate-object relationships extracted from text. | `TripletExtractor` `[docs/modules.md:124-125]()` |
| **Trust-tier grading** | System for grading retrieved context based on evidence quality (e.g., number of distinct sources). | `ContextRetriever` `[CHANGELOG.md:15-18]()` |

Sources:
- `[semantica/context/agent_memory.py:134-188]()`
- `[CHANGELOG.md:10-22]()`
- `[docs/reference/context.md:1-117]()`
- `[docs/modules.md:1-170]()`
- `[semantica/provenance/manager.py:47-115]()`
- `[semantica/context/context_retriever.py:116-127]()`