<!-- source: DeepWiki mcp.deepwiki.com · repo trustgraph-ai/trustgraph · page 16 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [context7.json](context7.json)
- [schema.ttl](schema.ttl)
- [test-api/test-config-api](test-api/test-config-api)
- [trustgraph-base/trustgraph/knowledge/__init__.py](trustgraph-base/trustgraph/knowledge/__init__.py)
- [trustgraph-base/trustgraph/knowledge/defs.py](trustgraph-base/trustgraph/knowledge/defs.py)
- [trustgraph-base/trustgraph/knowledge/document.py](trustgraph-base/trustgraph/knowledge/document.py)
- [trustgraph-base/trustgraph/knowledge/identifier.py](trustgraph-base/trustgraph/knowledge/identifier.py)
- [trustgraph-base/trustgraph/knowledge/organization.py](trustgraph-base/trustgraph/knowledge/organization.py)
- [trustgraph-base/trustgraph/knowledge/publication.py](trustgraph-base/trustgraph/knowledge/publication.py)
- [trustgraph-base/trustgraph/schema/__init__.py](trustgraph-base/trustgraph/schema/__init__.py)

</details>



This glossary defines the core terminology, technical jargon, and domain-specific concepts used throughout the TrustGraph codebase. It serves as a reference for onboarding engineers to understand how abstract concepts map to specific Python classes and message schemas.

## Core System Concepts

### Context Backend
The primary role of TrustGraph as a "context engineering platform" is to serve as a foundational semantic intelligence layer. It manages the end-to-end lifecycle of knowledge — from document ingestion, knowledge extraction, to structured storage and semantic retrieval — to provide high-fidelity context for LLM-powered applications. TrustGraph stores knowledge in RDF 1.2–compliant hypergraphs enriched with provenance and ontological semantics, ensuring unambiguous shared understanding [README.md:11-27]().

### Multi-model Database System
TrustGraph orchestrates multiple storage engines specialized for different data modalities. These include:
- Vector databases for embeddings (Qdrant, Pinecone, Milvus),
- Knowledge graph stores backing triples and relationships (Cassandra entity-centric KG, Neo4j, Memgraph),
- Object (blob) storage for document content (S3-compatible),
- Relational/tabular stores for structured data ingestion.
These backends are abstracted and coordinated via their respective base classes to form a cohesive storage layer [trustgraph-base/trustgraph/schema/__init__.py:1-10]().

### Context Core
Context Cores are portable, versioned bundles of semantic knowledge comprising ontologies, entities, relationships, and provenance. They encapsulate a reusable, snapshot-compliant subgraph of knowledge enabling offline processing, transfer, or sharing. The Knowledge Graph Manager and flow services load/unload these cores within workspace-scoped collections to support RAG pipelines [README.md:96-100]().

Sources: [README.md:11-127](), [trustgraph-base/trustgraph/schema/__init__.py:1-10]()

---

## Data Model & Knowledge Representation

### Triple
The RDF triple is TrustGraph's foundational representation of knowledge, consisting of a **Subject**, **Predicate**, and **Object**. TrustGraph follows RDF 1.2 semantics, supporting quoted triples (RDF-star) to allow triples as subjects or objects — a crucial feature for provenance and statements about statements.

- **Subject/Predicate/Object**: Represented by `Uri`, `Literal`, or nested `QuotedTriple` types defined in `trustgraph.knowledge.defs` [trustgraph-base/trustgraph/knowledge/defs.py:26-58]().

- **QuotedTriple**: Enables reification, allowing provenance claims to be attached to triples themselves by representing a triple as a node within the graph.

### Librarian Service
Manages document libraries by handling metadata lifecycle, chunked uploads, and provenance. Documents are represented by the `DigitalDocument` class with associated metadata such as copyright, license, keywords, and publication events.

- **DigitalDocument**: Encodes document-level information and emits corresponding RDF triples on demand [trustgraph-base/trustgraph/knowledge/document.py:15-43]().

- **PublicationEvent & Organization**: Support describing document provenance and origin within the graph model [trustgraph-base/trustgraph/knowledge/publication.py:15-26](), [trustgraph-base/trustgraph/knowledge/organization.py:15-19]().

### Named Graphs & Provenance
TrustGraph uses named graphs and RDF-star quoted triples to isolate semantic metadata, provenance information, and intermediate reasoning steps. This architecture enables fine-grained tracing of knowledge origins, versioning, and multi-tenant data isolation.

---

### Natural Language to Code Entity Mapping

This diagram illustrates how natural language domain concepts map to core Python schema entity classes and their relationships:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        direction TB
        NL1["\"The Fact\""] --> A["Triple"]
        NL2["\"The Source\""] --> B["Metadata"]
        NL3["\"The Document\""] --> D["DigitalDocument"]
        NL4["\"The Publication\""] --> E["PublicationEvent"]
        NL5["\"The Organization\""] --> F["Organization"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        A --> A1["trustgraph.knowledge.defs.QuotedTriple"]
        B --> B1["trustgraph.knowledge.defs.Literal"]
        D --> D1["trustgraph.knowledge.document.DigitalDocument"]
        E --> E1["trustgraph.knowledge.publication.PublicationEvent"]
        F --> F1["trustgraph.knowledge.organization.Organization"]
    end

    A1 -->|"Used in"| W1["KnowledgeGraph"]
    D1 -->|"Emits Triples"| A1
    E1 -->|"Emits Triples"| A1
    F1 -->|"Emits Triples"| A1
```

Sources: [trustgraph-base/trustgraph/knowledge/defs.py:26-64](), [trustgraph-base/trustgraph/knowledge/document.py:15-43](), [trustgraph-base/trustgraph/knowledge/publication.py:15-26](), [trustgraph-base/trustgraph/knowledge/organization.py:15-19]()

---

## Agentic & RAG Terminology

### ReAct (Reasoning and Acting)
An agentic operational pattern where an LLM iteratively produces thoughts, decides on actions (e.g., queries, calls tools), observes results, and refines its reasoning. TrustGraph supports ReAct with tightly integrated tools and provenance tracking to ground agent behavior in trusted knowledge [README.md:96-98]().

### Tool
An abstraction enabling agents to perform specialized tasks such as:

- Querying knowledge graphs,
- Completing text via LLM calls,
- Interacting with Model Context Protocol (MCP) external tools.

Tools encapsulate invocation logic and expose interfaces that can be dynamically filtered and composed during reasoning [README.md:96-98]().

### Retrieval Augmented Generation (RAG) Variants
- **DocumentRAG**: Retrieval via vector search over document chunks enriched with semantic reranking [README.md:94-98]().

- **GraphRAG**: Combines multi-hop traversal of the knowledge graph, vector search, and semantic filtering to find relevant graph nodes and facts [README.md:94-98]().

- **OntologyRAG**: Leverages OWL ontologies with formal class hierarchies and constraints for focused semantic retrieval and reasoning [README.md:95-98]().

---

### System Component Mapping (Processors)

This diagram maps high-level functional system names to specific processor classes, API endpoints, and code artifacts used in TrustGraph:

```mermaid
graph LR
    subgraph "SystemFunction"
        direction TB
        F1["ExecuteAgent"]
        F2["KnowledgeManager"]
        F3["DocumentLibrarian"]
        F4["ConfigurationService"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        F1 -->|"Class"| S1["trustgraph.agent.agent_service.AgentService"]
        F2 -->|"Class"| S2["trustgraph.kgmanager.processor.KgCoreService"]
        F3 -->|"Class"| S3["trustgraph.library.processor.LibrarianService"]
        F4 -->|"API Endpoint"| S4["test-api/test-config-api"]
    end

    S1 -->|"Invokes"| ID1["Agent Tools & Flows"]
    S2 -->|"Manages"| ID2["Context Cores & Collections"]
    S3 -->|"Handles"| ID3["Document Metadata & Ingestion"]
    S4 -->|"Handles"| OP1["Config CRUD Operations"]
```

Sources: [test-api/test-config-api:11-226](), inferred from README and package structure

---

## Technical Abbreviations & Jargon

| Term             | Definition                                                                                         | Relevant Code / Files                      |
|------------------|--------------------------------------------------------------------------------------------------|-------------------------------------------|
| **MCP**          | Model Context Protocol; a standard protocol allowing agents to interact with external tools.    | [README.md:96-98]()                        |
| **Hypergraph**   | An RDF 1.2–compliant graph model supporting statement nodes and richer semantic expresses.       | [README.md:96-106]()                       |
| **Workspace**    | The highest level of multi-tenancy isolation, grouping collections and semantic contexts.         | [README.md:96-98]()                        |
| **Collection**   | Sub-groups or domains within a workspace containing holons, documents, and context cores.         | [README.md:96-98]()                        |
| **IAM**          | Identity and Access Management service handling users, API keys, roles, and capability scopes.   | [README.md:96-98]()                        |
| **RDF 1.2**      | W3C Resource Description Framework, enhanced for quoted triples and statement references.        | [trustgraph-base/trustgraph/knowledge/defs.py:36-58]() |
| **N-Quads**      | RDF serialization format extending N-Triple with graph context (4-tuple).                        | [README.md:98-98]()                        |
| **OWL**          | Web Ontology Language for rich, logical domain modeling, used in semantic intelligence.           | [README.md:102-102]()                      |

Sources: [README.md:96-106](), [trustgraph-base/trustgraph/knowledge/defs.py:36-58]()

---

## Messaging & Infrastructure

### Agent Explainability Trace
TrustGraph tracks LLM agent reasoning with fine-grained provenance events: Thought, Observation, Answer, and intermediate retrieval steps. These are stored as named graphs with linked triples, enabling complete traceability and user-facing explainability tools [trustgraph-base/trustgraph/knowledge/defs.py:36-58]().

### Container Architecture
TrustGraph is delivered as modular containers corresponding to ingestion, flow processing, LLM providers, OCR, MCP, and API services. The Python packages interoperate across these containers to form the end-to-end platform [README.md:96-100]().

---

This glossary is a living document and will evolve as the TrustGraph codebase grows.

Sources: [README.md:11-127](), [trustgraph-base/trustgraph/schema/__init__.py:1-10](), [trustgraph-base/trustgraph/knowledge/defs.py:26-58](), [trustgraph-base/trustgraph/knowledge/document.py:15-43](), [trustgraph-base/trustgraph/knowledge/publication.py:15-26](), [trustgraph-base/trustgraph/knowledge/organization.py:15-19](), [test-api/test-config-api:11-226]()