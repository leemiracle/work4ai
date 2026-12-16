<!-- source: DeepWiki mcp.deepwiki.com · repo trustgraph-ai/trustgraph · page 15 Provenance & Explainability · fetched 2026-11-16 -->

# Provenance & Explainability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tech-specs/agent-explainability.md](docs/tech-specs/agent-explainability.md)
- [docs/tech-specs/agent-orchestration.md](docs/tech-specs/agent-orchestration.md)
- [docs/tech-specs/extraction-provenance-subgraph.md](docs/tech-specs/extraction-provenance-subgraph.md)
- [docs/tech-specs/extraction-time-provenance.md](docs/tech-specs/extraction-time-provenance.md)
- [docs/tech-specs/python-api-refactor.md](docs/tech-specs/python-api-refactor.md)
- [docs/tech-specs/query-time-explainability.md](docs/tech-specs/query-time-explainability.md)
- [docs/tech-specs/streaming-llm-responses.md](docs/tech-specs/streaming-llm-responses.md)

</details>



TrustGraph provides a comprehensive provenance and explainability system designed to trace every piece of knowledge and agent reasoning back to its original source. This enables transparency and trust in AI outputs by linking user queries and agent decisions to the exact origins of the knowledge used.

The system is divided into two primary domains, which together form a layered provenance architecture:

- **Extraction-Time Provenance**: This domain records the full lifecycle and transformation pipeline of source documents as they are decoded, chunked, and processed into knowledge graph triples. It builds a rich chain of derivation from raw data artifacts through intermediate representations down to extracted facts.

- **Query-Time Explainability**: This domain captures the reasoning steps taken by agents and RAG pipelines when responding to queries. It records which facts were retrieved, selected, and synthesized, along with the reasoning and token usage for each step.

Both domains rely on a shared RDF-based provenance model utilizing the W3C PROV-O vocabulary combined with TrustGraph-specific extensions. This model supports uniform URI schemes, namespaces, and standard graph structures to unify provenance metadata alongside core knowledge data.

For detailed technical specifications and implementation details, see the child pages:
- [Provenance Data Model](#15.1)
- [Extraction-Time Provenance](#15.2)
- [Query-Time Explainability](#15.3)

---

## Provenance Architecture Overview

TrustGraph organizes provenance data using named RDF graphs to isolate different provenance layers from the core knowledge graph triples. This separation allows flexible query, management, and storage of provenance without conflating it with the primary knowledge base.

| Named Graph URI   | Purpose                                                        |
|-------------------|----------------------------------------------------------------|
| `GRAPH_DEFAULT`   | Core extracted knowledge triples                               |
| `GRAPH_SOURCE`    | Extraction provenance linking knowledge facts to source data  |
| `GRAPH_RETRIEVAL` | Query-time explainability capturing agent reasoning traces    |

The system uses the standard PROV-O (Provenance Ontology) as a basis, extended by TrustGraph-specific predicates and classes for detailed provenance semantics. The provenance vocabulary and namespaces are bootstrapped in the system to guarantee consistent labeling and interpretation.

Sources: [trustgraph-base/trustgraph/provenance/namespaces.py:7-146](); [trustgraph-base/trustgraph/provenance/vocabulary.py:128-151]()

---

## Extraction-Time Provenance

Extraction-time provenance tracks the journey of source data through the TrustGraph ingestion and extraction pipelines. It constructs a directed acyclic graph (DAG) of artifacts and transformations, starting from source documents, through pages and chunks, to finally extracted knowledge triples.

### Key Concepts

- **Stable URIs** are generated at each level using helper functions such as:
  - `document_uri()`
  - `page_uri()`
  - `chunk_uri()`
  
- Each transformation step (e.g., decoding PDF pages, chunking text) creates nodes linked by `prov:wasDerivedFrom` predicates, building a detailed source lineage.

- Extraction provenance triples reside in the `GRAPH_SOURCE` named graph to allow separation from the core knowledge triples.

### Subgraph Model for Provenance Efficiency

To avoid redundant provenance metadata for each extracted triple, TrustGraph employs a **Subgraph Model** that groups all triples extracted from a single chunk under one provenance "subgraph" entity:

```mermaid
graph TD
    Doc["document_uri() [tg:Document]"] -- "prov:wasDerivedFrom" --> Page["page_uri() [tg:Page]"]
    Page -- "prov:wasDerivedFrom" --> Chunk["chunk_uri() [tg:Chunk]"]
    Chunk -- "prov:wasGeneratedBy" --> Act["activity_uri() [prov:Activity]"]
    Act -- "prov:wasAssociatedWith" --> Agt["agent_uri() [prov:Agent]"]

    Subgraph["subgraph_uri() [tg:Subgraph]"] -- "prov:wasDerivedFrom" --> Chunk
    Subgraph -- "tg:contains" --> T1["Triple1"]
    Subgraph -- "tg:contains" --> T2["Triple2"]

    subgraph "trustgraph-base/trustgraph/provenance/triples.py"
    T1["Triple1"]
    T2["Triple2"]
    end
```

This approach significantly reduces provenance triple volume while accurately representing shared extraction activities and agents responsible for the knowledge.

### Integration

- The Librarian component maintains document metadata with parent-child links, supporting multi-level provenance chains.
- Extraction processors emit provenance triples via helpers like `document_triples()` and `derived_entity_triples()`, tagging facts with component and model versions.

For detailed implementation and code examples, see **[Extraction-Time Provenance](#15.2)**.

Sources: [trustgraph-base/trustgraph/provenance/triples.py:97-204](); [trustgraph-base/trustgraph/provenance/uris.py:4-63](); [trustgraph-base/trustgraph/provenance/namespaces.py:7-88]()

---

## Query-Time Explainability

Query-time explainability records the step-by-step reasoning of agents and RAG pipelines as they answer user queries. This domain provides an auditable trace from the final answer back through selected evidence and supporting data.

### Agent Reasoning Trace

Agents produce explainability provenance for each session and iteration, structured as:

```mermaid
graph LR
    Req["AgentRequest"] --> AS["agent_session_uri()"]
    AS --> AI["agent_iteration_uri()"]
    AI --> AT["agent_thought_uri()"]
    AI --> AO["agent_observation_uri()"]
    AI --> Tri["agent_iteration_triples()"]
    Tri --> GR["GRAPH_RETRIEVAL"]

    subgraph "trustgraph-base/trustgraph/provenance/uris.py"
    AS["agent_session_uri()"]
    AI["agent_iteration_uri()"]
    AT["agent_thought_uri()"]
    AO["agent_observation_uri()"]
    end

    subgraph "trustgraph-base/trustgraph/provenance/agent.py"
    Tri["agent_iteration_triples()"]
    end
```

Each iteration records thoughts (reasoning), observations (tool results), and conclusions, all linked via explicit provenance predicates and stored in the `GRAPH_RETRIEVAL` graph.

### RAG Pipeline Explainability

For GraphRAG and Document RAG, explainability captures these phases:

1. **Grounding** — Decomposing the question into concepts.
2. **Exploration** — Retrieving candidate facts or chunks.
3. **Focus** — Selecting edges or chunks with LLM reasoning.
4. **Synthesis** — Generating the final answer.

Each phase corresponds to uniquely identified entities (`grounding_uri()`, `exploration_uri()`, `focus_uri()`, `synthesis_uri()`), linked together by provenance relations and enriched with reasoning texts and token usage metrics.

### Multi-Pattern Agent Orchestration Provenance

TrustGraph also supports recording provenance for advanced multi-pattern agent orchestration such as:

- **Plan-then-Execute** plans and step results.
- **Supervisor/Subagent** decomposition and findings.
- **PatternDecision** for meta-router routing choices.

Token counts (`TG_IN_TOKEN`, `TG_OUT_TOKEN`) and execution durations (`TG_LLM_DURATION_MS`, `TG_TOOL_DURATION_MS`) are also recorded for detailed cost and performance analysis.

### Tools & CLI

- The provenance tracing integrates with CLI commands `tg-show-explain-trace` and `tg-list-explain-traces`.
- The `ExplainabilityClient` consolidates access to explainability data.
- The `explainable-ai` dev tool visualizes trace graphs and detailed reasoning.

For comprehensive details, visit **[Query-Time Explainability](#15.3)**.

Sources: [docs/tech-specs/query-time-explainability.md:7-216](); [docs/tech-specs/agent-explainability.md:1-174](); [trustgraph-base/trustgraph/provenance/uris.py:82-225](); [trustgraph-base/trustgraph/provenance/namespaces.py:91-141]()

---

# Links to Child Pages

- **[Provenance Data Model](#15.1)** — RDF-based provenance structure, PROV-O vocabulary, namespace constants, URI generation patterns for sessions, thoughts, and provenance triples.

- **[Extraction-Time Provenance](#15.2)** — Details of extraction-time provenance emission during knowledge graph extraction, component metadata, subgraph provenance, and provenance triple generation.

- **[Query-Time Explainability](#15.3)** — Agent provenance tracing mechanics, inline explainability message streaming, CLI commands for explain trace inspection, and explainability client architecture.

---

This layered provenance and explainability framework ensures TrustGraph maintains full traceability across ingestion, knowledge extraction, and agent interactions, fulfilling its mission as a reliable context orchestration layer for trustworthy AI.

Sources:  
[docs/tech-specs/query-time-explainability.md:1-216]()  
[docs/tech-specs/extraction-time-provenance.md:1-149]()  
[docs/tech-specs/extraction-provenance-subgraph.md:1-212]()  
[docs/tech-specs/agent-explainability.md:1-174]()  
[trustgraph-base/trustgraph/provenance/namespaces.py:7-146]()  
[trustgraph-base/trustgraph/provenance/uris.py:1-225]()  
[trustgraph-base/trustgraph/provenance/triples.py:97-204]()

---

