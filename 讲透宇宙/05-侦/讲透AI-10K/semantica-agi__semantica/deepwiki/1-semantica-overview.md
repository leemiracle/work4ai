<!-- source: DeepWiki mcp.deepwiki.com · repo semantica-agi/semantica · page 1 Semantica Overview · fetched 2026-11-19 -->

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

