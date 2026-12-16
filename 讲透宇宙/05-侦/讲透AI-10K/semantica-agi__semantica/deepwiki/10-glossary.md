<!-- source: DeepWiki mcp.deepwiki.com · repo semantica-agi/semantica · page 10 Glossary · fetched 2026-11-19 -->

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