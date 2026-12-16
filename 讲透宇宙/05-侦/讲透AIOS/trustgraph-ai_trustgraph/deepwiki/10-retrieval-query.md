<!-- source: DeepWiki mcp.deepwiki.com · repo trustgraph-ai/trustgraph · page 10 Retrieval & Query · fetched 2026-11-16 -->

# Retrieval & Query

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/unit/test_retrieval/test_graph_rag.py](tests/unit/test_retrieval/test_graph_rag.py)
- [trustgraph-base/trustgraph/api/async_flow.py](trustgraph-base/trustgraph/api/async_flow.py)
- [trustgraph-base/trustgraph/api/async_socket_client.py](trustgraph-base/trustgraph/api/async_socket_client.py)
- [trustgraph-base/trustgraph/api/flow.py](trustgraph-base/trustgraph/api/flow.py)
- [trustgraph-base/trustgraph/api/socket_client.py](trustgraph-base/trustgraph/api/socket_client.py)
- [trustgraph-base/trustgraph/messaging/translators/retrieval.py](trustgraph-base/trustgraph/messaging/translators/retrieval.py)
- [trustgraph-base/trustgraph/schema/services/retrieval.py](trustgraph-base/trustgraph/schema/services/retrieval.py)
- [trustgraph-cli/trustgraph/cli/invoke_graph_rag.py](trustgraph-cli/trustgraph/cli/invoke_graph_rag.py)
- [trustgraph-flow/trustgraph/retrieval/graph_rag/graph_rag.py](trustgraph-flow/trustgraph/retrieval/graph_rag/graph_rag.py)
- [trustgraph-flow/trustgraph/retrieval/graph_rag/rag.py](trustgraph-flow/trustgraph/retrieval/graph_rag/rag.py)

</details>



This page provides an architectural overview of TrustGraph's retrieval and query subsystem. The retrieval layer acts as the primary conduit between stored knowledge (in vector, graph, relational, and document stores) and LLM-driven synthesis. TrustGraph implements multiple specialized retrieval modes tailored to different knowledge representations and query intent.

For storage layer implementations, see [Storage Systems](#6). For LLM integration and prompt management, see [LLM Integration](#8).

---

## Architecture Overview

Retrieval services are implemented as `FlowProcessor` instances communicating over the Apache Pulsar message bus. Each retrieval request is processed with strict isolation, instantiating fresh logic handlers to avoid request cross-contamination. This isolation aligns with TrustGraph's no-shared-state, multi-tenant design and per-workspace, per-collection scoping [trustgraph-flow/trustgraph/retrieval/graph_rag/rag.py:28-184]().

The retrieval & query architecture composes specialized RAG processors with underlying storage and embedding backends. The major retrieval components include:

- **Graph RAG Processor:** Multi-hop vector-aided graph traversal and subgraph summarization  
- **Document RAG Processor:** Vector search over document chunks with reranking  
- **Triple Query Services:** Pattern-based graph triple retrieval  
- **Structured & NLP Query Services:** Structured data querying from tabular storage  
- **SPARQL Query Service:** Full SPARQL query evaluation over graph data  
- **OntologyRAG:** Ontology-aware retrieval and semantic consistency enforcement  

These retrieval services interface predominantly with the vector embedding databases (Qdrant, Pinecone, Milvus), graph databases (e.g., Neo4j, Cassandra KG), and relational row stores (Cassandra tables). The ApiGateway routes requests to the appropriate flow processors handling the retrieval modes.

```mermaid
flowchart TD
    ApiGateway["ApiGateway"]
    
    subgraph "Retrieval Services"
        GraphRag["Graph RAG Processor\n(trustgraph-flow/trustgraph/retrieval/graph_rag)"]
        DocumentRag["Document RAG Processor\n(trustgraph-flow/trustgraph/retrieval/document_rag)"]
        TripleQuery["Triple Query Services\n(trustgraph-base/trustgraph/knowledge)"]
        StructuredNLP["Structured & NLP Query Services\n(trustgraph-flow/trustgraph/structured)"]
        SparqlQuery["SPARQL Query Service\n(trustgraph-flow/trustgraph/sparql)"]
        OntologyRag["OntologyRAG\n(trustgraph-flow/trustgraph/ontorag)"]
    end
    
    subgraph "Storage & Vector Backends"
        VectorDB["Vector DBs\n(Qdrant / Pinecone / Milvus)"]
        GraphDB["Graph DBs\n(Neo4j / Memgraph / Cassandra KG)"]
        RowStore["Row Store\n(Cassandra Tables)"]
    end

    ApiGateway -->|"graph-rag-request"| GraphRag
    ApiGateway -->|"document-rag-request"| DocumentRag
    ApiGateway -->|"triples-request"| TripleQuery
    ApiGateway -->|"structured-query"| StructuredNLP
    ApiGateway -->|"sparql-request"| SparqlQuery

    GraphRag --> GraphDB
    GraphRag --> VectorDB
    DocumentRag --> VectorDB
    TripleQuery --> GraphDB
    StructuredNLP --> RowStore
    SparqlQuery --> GraphDB
```

Sources: [trustgraph-flow/trustgraph/retrieval/graph_rag/rag.py:28-184](), [trustgraph-flow/trustgraph/retrieval/graph_rag/graph_rag.py:135-216](), [trustgraph-base/trustgraph/schema/services/retrieval.py:8-68]()

---

## 10.1 Graph RAG

The Graph RAG retrieval mode implements a multi-hop graph traversal strategy enriched with vector-based semantic search to locate relevant entities and triples in the knowledge graph.

- It starts by extracting key concepts from the user's natural language query via an LLM prompt [trustgraph-flow/trustgraph/retrieval/graph_rag/graph_rag.py:156-178]().  
- These concepts are embedded independently using the graph embeddings client [trustgraph-flow/trustgraph/retrieval/graph_rag/graph_rag.py:180-190]().  
- The system then retrieves seed entities using vector similarity queries for each concept, distributing the entity limit among the concepts to maximize recall.  
- A constrained traversal follows from these seeds, expanding the subgraph up to configurable limits such as max path length and subgraph size, guided by edge scoring and reranking heuristics.  
- The resulting subgraph is synthesized and returned as a textual response with provenance annotations.

Graph RAG maintains per-request label caches and isolation to ensure low-latency and correctness under concurrent workloads.

For comprehensive implementation details, including concept extraction, multi-hop traversal logic, retrieval policies, and explainability integration, see [Graph RAG](#10.1).

```mermaid
flowchart TD
    subgraph "Graph RAG Request Flow"
        Query["Natural Language Query"]
        Extractor["Concept Extractor (LLM Prompt)"]
        Embedder["Graph Embeddings Client\n(embed concepts)"]
        VectorSearch["Vector Similarity Query\n(entity seeds)"]
        Traversal["Graph Multi-Hop Traversal\n(max_path_length, max_subgraph_size)"]
        Reranker["Edge & Triple Reranking"]
        Synthesizer["Response Synthesis (LLM)"]
        LabelCache["LRU Label Cache (request-level)"]
    end

    Query --> Extractor --> Embedder --> VectorSearch --> Traversal --> Reranker --> Synthesizer
    Traversal --- LabelCache
```

Sources: [trustgraph-flow/trustgraph/retrieval/graph_rag/graph_rag.py:135-216](), [trustgraph-flow/trustgraph/retrieval/graph_rag/rag.py:28-140]()

---

## 10.2 Document RAG

Document RAG provides retrieval augmented generation over unstructured document content segmented into vector-embeddings chunks.

- It queries the vector database to retrieve a candidate pool of document chunks using dense similarity search.  
- It supports hybrid keyword and vector search fusion to improve relevance and diversity of results.  
- A reranker module evaluates and orders chunks to select an optimal subset for prompt input (`doc_limit`).  
- Collection scoping ensures retrieval isolation per workspace and user context.

Document RAG is effective for scenarios requiring natural language question answering over large corpora of documents.

For in-depth coverage of DocumentRag's chunk scoring, diversity heuristics, and vector search tuning, see [Document RAG](#10.2).

Sources: [trustgraph-flow/trustgraph/retrieval/document_rag/document_rag.py:23-60](), [trustgraph-base/trustgraph/schema/services/retrieval.py:46-54]()

---

## 10.3 Vector Search Services

The Vector Search Services component abstracts querying vector embedding databases via unified request/response protocols.

- Supports Qdrant, Pinecone, and Milvus backends with configurable collection names and de-duplication strategies.  
- Provides separate clients for document embeddings queries (`doc-embeddings-query`) and graph embeddings queries (`graph-embeddings-query`).  
- CLI tools facilitate interactive and batch query execution.

These services underpin both Graph RAG and Document RAG retrieval modes to perform similarity search on embedded vectors.

See [Vector Search Services](#10.3) for detailed API definitions and examples of backend CLI invocation.

Sources: [trustgraph-base/trustgraph/schema/services/retrieval.py:8-68]()

---

## 10.4 Triple Query Patterns

TrustGraph's triple query subsystem supports eight fundamental RDF triple query patterns used for precise graph retrieval:

- SPO (all subject, predicate, object specified)  
- SP, SO, S (subject-predicate, subject-object, subject only)  
- PO, P, O (predicate-object, predicate only, object only)  
- All (retrieve all triples)

These patterns allow efficient and flexible access to entity-centric knowledge graph substructures needed for reasoning and query answering.

Query dispatch and backend implementations optimize execution across Neo4j, Memgraph, FalkorDB, and Cassandra knowledge graph stores.

For detailed pattern explanation and backend integration, see [Triple Query Patterns](#10.4).

Sources: [trustgraph-base/trustgraph/schema/services/retrieval.py:2-21]()

---

## 10.5 Structured Query

Structured Query services enable natural language querying over tabular and structured datasets stored in Cassandra row stores.

- The `structured-query` service parses natural language into structured query plans executed over rows.  
- Diagnostic support (`structured-diag`) tracks conversion steps and query execution details.  
- The companion `nlp-query` service supports language understanding and entity linking to augment structured querying.

This subsystem bridges unstructured text queries and structured data retrieval, supporting analytics and entity-centric exploration.

For more details on natural language to structured query pipelines and diagnostics, see [Structured Query](#10.5).

Sources: [trustgraph-flow/trustgraph/retrieval/graph_rag/rag.py:28-115]()

---

## 10.6 SPARQL Query

TrustGraph includes a dedicated SPARQL query service that implements parsing, algebraic evaluation, and solution mapping for SPARQL queries against graph stores.

- Modules for SPARQL algebra, expressions, and solution sequence generation enable flexible query planning.  
- CLI command `tg-invoke-sparql-query` supports batch querying and diagnostics.  
- Backend integration enables efficient execution on underlying graph databases.

This service facilitates standard semantic web querying over TrustGraph knowledge graphs.

For the expression and algebra module details and usage, see [SPARQL Query](#10.6).

Sources: [trustgraph-flow/trustgraph/retrieval/graph_rag/rag.py:28-115]()

---

## 10.7 OntologyRAG

OntologyRAG extends retrieval by making use of domain ontologies to guide retrieval and enforce semantic consistency.

- It includes an ontology matcher, entity normalizer, and embedder to align knowledge with ontology concepts.  
- Query services perform ontology-aware retrieval with monitoring and error handling.  
- Semantic consistency enforcement validates extracted triples against ontology constraints.

This approach supports higher integrity and interpretability for ontology-backed knowledge queries.

For comprehensive OntologyRAG internals and usage, see [OntologyRAG](#10.7).

Sources: [trustgraph-flow/trustgraph/retrieval/graph_rag/rag.py:28-115]()

---

# Summary

The TrustGraph retrieval & query subsystem is a modular collection of flow-based services bridging natural language to structured knowledge via vector search, graph traversal, triple pattern querying, structured data access, and SPARQL. Each retrieval mode operates in strict per-request isolation, integrating LLMs for concept extraction, candidate generation, reranking, and synthesis while leveraging specialized backends adapted to the knowledge representation requirements.

For implementation, user interaction, and tools, please consult the linked child pages. This architecture enables scalable, reliable, and explainable access to the rich TrustGraph knowledge base supporting AI reasoning workflows.

Sources:  
- [trustgraph-flow/trustgraph/retrieval/graph_rag/rag.py:28-184]()  
- [trustgraph-flow/trustgraph/retrieval/graph_rag/graph_rag.py:135-216]()  
- [trustgraph-flow/trustgraph/retrieval/document_rag/document_rag.py:23-60]()  
- [trustgraph-base/trustgraph/schema/services/retrieval.py:2-68]()  
- [trustgraph-flow/trustgraph/retrieval/graph_rag/rag.py:28-115]()

---

