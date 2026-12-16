<!-- source: DeepWiki mcp.deepwiki.com · repo Shubhamsaboo/awesome-llm-apps · page 3 RAG Systems · fetched 2026-11-13 -->

# RAG Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rag_tutorials/agentic_rag_math_agent/rag/query_router.py](rag_tutorials/agentic_rag_math_agent/rag/query_router.py)
- [rag_tutorials/ai_blog_search/README.md](rag_tutorials/ai_blog_search/README.md)
- [rag_tutorials/ai_blog_search/app.py](rag_tutorials/ai_blog_search/app.py)
- [rag_tutorials/ai_blog_search/requirements.txt](rag_tutorials/ai_blog_search/requirements.txt)
- [rag_tutorials/corrective_rag/README.md](rag_tutorials/corrective_rag/README.md)
- [rag_tutorials/corrective_rag/corrective_rag.py](rag_tutorials/corrective_rag/corrective_rag.py)
- [rag_tutorials/corrective_rag/requirements.txt](rag_tutorials/corrective_rag/requirements.txt)
- [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py](rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py)
- [rag_tutorials/rag_database_routing/README.md](rag_tutorials/rag_database_routing/README.md)
- [rag_tutorials/rag_database_routing/rag_database_routing.py](rag_tutorials/rag_database_routing/rag_database_routing.py)
- [rag_tutorials/rag_database_routing/requirements.txt](rag_tutorials/rag_database_routing/requirements.txt)
- [starter_ai_agents/ai_medical_imaging_agent/ai_medical_imaging.py](starter_ai_agents/ai_medical_imaging_agent/ai_medical_imaging.py)
- [starter_ai_agents/ai_medical_imaging_agent/requirements.txt](starter_ai_agents/ai_medical_imaging_agent/requirements.txt)

</details>



## Purpose and Scope

This document covers the various Retrieval-Augmented Generation (RAG) implementations in the repository. RAG is a technique that enhances LLM responses by retrieving relevant information from external knowledge sources (documents, databases, web pages) and incorporating that context into the generation process.

The repository contains multiple RAG strategies ranging from basic retrieval to advanced corrective and agentic approaches. This page provides an overview of common patterns and architectural components. For detailed information on specific implementations, see:
- [Gemini Agentic RAG](#3.1) — Document the agentic RAG system using Gemini models with query rewriting, web search fallback, and Qdrant vector storage.
- [Database Routing RAG](#3.2) — Explain the intelligent query routing system across multiple specialized databases with vector similarity and LLM-based routing strategies.
- [Deepseek Local RAG](#3.3) — Cover the fully local RAG agent using Deepseek models via Ollama with Qdrant vector storage.
- [Corrective and Hybrid RAG](#3.4) — Document the corrective RAG system with LangGraph workflow, relevance grading, query transformation, and web search fallback, plus hybrid search implementation.
- [Cohere RAG Agent](#3.5) — Explain the RAG agent using Cohere models with LangGraph for orchestration and web search fallback.
- [Local RAG with Agno](#3.6) — Document the fully local RAG implementation using Agno framework, Ollama for LLM/embeddings, and Qdrant.
- [Autonomous RAG](#3.7) — Cover the autonomous RAG system with PgVector integration and web search augmentation.
- [RAG with Reasoning](#3.8) — Document RAG systems that incorporate explicit reasoning steps and thinking processes.
- [Multimodal and Knowledge Graph RAG](#3.9) — Document Vision RAG, multimodal agentic RAG, and Knowledge Graph RAG with Neo4j.
- [Specialized RAG Implementations](#3.10) — Cover PydanticAI typed RAG, Contextual AI RAG, and diagnostic clinics.

**Sources:** README.md of various RAG subdirectories.

---

## Core RAG Architecture

All RAG systems in the repository follow a common pipeline with three primary phases: document ingestion, retrieval, and generation.

### Basic RAG Flow

```mermaid
graph TB
    subgraph Ingestion["Document Ingestion Phase"]
        Docs["Document Sources<br/>(PDFs, URLs, Text)"]
        Loader["Document Loaders<br/>PyPDFLoader, WebBaseLoader"]
        Splitter["Text Splitter<br/>RecursiveCharacterTextSplitter"]
        Embedder["Embedding Model<br/>GoogleGenerativeAIEmbeddings, OpenAIEmbeddings"]
        VectorDB["Vector Store<br/>QdrantVectorStore, QdrantClient"]
        
        Docs --> Loader
        Loader --> Splitter
        Splitter --> Embedder
        Embedder --> VectorDB
    end
    
    subgraph Retrieval["Retrieval Phase"]
        Query["User Query"]
        QueryEmbed["Query Embedding<br/>embed_query()"]
        Retriever["Retriever<br/>similarity_search_with_score()"]
        RetrievedDocs["Retrieved Documents<br/>with metadata"]
        
        Query --> QueryEmbed
        QueryEmbed --> VectorDB
        VectorDB --> Retriever
        Retriever --> RetrievedDocs
    end
    
    subgraph Generation["Generation Phase"]
        Context["Context Assembly<br/>join page_content"]
        LLM["Language Model<br/>Gemini, Claude, GPT-4o"]
        Response["Final Response<br/>with sources"]
        
        RetrievedDocs --> Context
        Query --> Context
        Context --> LLM
        LLM --> Response
    end
```

**Sources:** [rag_tutorials/ai_blog_search/app.py:6-28](), [rag_tutorials/rag_database_routing/rag_database_routing.py:5-23](), [rag_tutorials/corrective_rag/corrective_rag.py:7-22]()

---

## RAG Implementation Strategies

The repository demonstrates multiple RAG strategies, each optimized for different use cases:

| Strategy | Key Features | Vector Store | LLM Provider | Framework |
|----------|-------------|--------------|--------------|-----------|
| **Gemini Agentic RAG** | Query rewriting, web search fallback | Qdrant | Google Gemini | Agno / LangGraph |
| **Database Routing RAG** | Routing across specialized DBs (Products, Support, Finance) | Qdrant | OpenAI | LangChain / Agno |
| **Corrective RAG** | Relevance grading, query transformation | Qdrant | Claude / OpenAI | LangGraph |
| **Knowledge Graph RAG** | Multi-hop reasoning and verifiable citations | Neo4j | Ollama (Llama) | Custom / Streamlit |
| **Math Agent RAG** | Guardrails and academic validation | Qdrant | OpenAI | LlamaIndex / DSPy |

**Sources:** [rag_tutorials/rag_database_routing/rag_database_routing.py:42-68](), [rag_tutorials/corrective_rag/README.md:1-12](), [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py:1-10]()

---

## Intelligent Routing Pattern

The Database Routing RAG implementation uses a sophisticated routing mechanism to select between specialized document collections.

### Routing Architecture

```mermaid
graph TB
    UserQuery["User Query"]
    
    subgraph RouterAgent["Router Agent (Agno)"]
        RA_Model["OpenAIChat(gpt-4o)"]
        RA_Logic["route_query() logic"]
    end
    
    subgraph Collections["Qdrant Collections"]
        DB_Prod["products_collection"]
        DB_Supp["support_collection"]
        DB_Fin["finance_collection"]
    end
    
    subgraph Fallback["Fallback Mechanism"]
        DDG["DuckDuckGoSearchRun"]
        LG_Agent["LangGraph Fallback Agent"]
    end
    
    UserQuery --> RouterAgent
    RouterAgent -->|"Similarity > Threshold"| Collections
    RouterAgent -->|"No Match / Ambiguous"| Fallback
    Collections --> Response["Final Answer"]
    Fallback --> Response
```

The system initializes three distinct collections: `products_collection`, `support_collection`, and `finance_collection` [rag_tutorials/rag_database_routing/rag_database_routing.py:52-68](). The `route_query` function performs a similarity search across all databases and compares relevance scores [rag_tutorials/rag_database_routing/rag_database_routing.py:158-180](). If scores are below a `confidence_threshold` of 0.5, it falls back to a routing agent or web search [rag_tutorials/rag_database_routing/rag_database_routing.py:181-190]().

**Sources:** [rag_tutorials/rag_database_routing/rag_database_routing.py:42-180]()

---

## Corrective RAG Workflow

The Corrective RAG implementation uses LangGraph to manage a stateful workflow that validates retrieved information before generating a response.

### LangGraph State Machine

```mermaid
graph TD
    START((Start)) --> Agent[agent node]
    Agent --> Action{Action?}
    Action -->|"retrieve"| GradeDocs[grade_documents]
    GradeDocs --> Decision{Relevant?}
    Decision -->|"yes"| Generate[generate node]
    Decision -->|"no"| Rewrite[rewrite node]
    Rewrite --> WebSearch[web_search node]
    WebSearch --> Generate
    Generate --> END((End))
```

The `grade_documents` function [rag_tutorials/ai_blog_search/app.py:104-160]() uses a binary scorer to assess relevance. If the document is graded "no", the system triggers the `rewrite` node [rag_tutorials/ai_blog_search/app.py:184-210]() to optimize the query and then performs a `web_search` using `TavilySearchResults` [rag_tutorials/corrective_rag/corrective_rag.py:85-153]().

**Sources:** [rag_tutorials/ai_blog_search/app.py:104-210](), [rag_tutorials/corrective_rag/corrective_rag.py:85-153]()

---

## Knowledge Graph and Reasoning

Advanced implementations utilize structured data for multi-hop reasoning. The `KnowledgeGraphManager` class [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py:75-167]() interacts with Neo4j to manage entities and relationships.

### Graph Data Model

| Class | Attributes | Purpose |
|-------|------------|---------|
| `Entity` | `id`, `name`, `type`, `description` | Nodes in the graph [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py:33-41]() |
| `Relationship` | `source`, `target`, `type` | Edges between entities [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py:44-51]() |
| `Citation` | `claim`, `source_doc`, `confidence` | Verifiable attribution [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py:54-61]() |

The `extract_entities_with_llm` function [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py:173-203]() uses models like `llama3.2` to parse text into these structured components, enabling multi-hop reasoning via Cypher queries like `MATCH path = (start:Entity)-[*1..{hops}]-(related:Entity)` [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py:132]().

**Sources:** [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py:32-203]()

---

## Key Components and Code Entities

### Vector Store Management

The repository primarily uses **Qdrant** for vector storage. The initialization pattern involves creating a `QdrantClient` [rag_tutorials/rag_database_routing/rag_database_routing.py:81-84]() and ensuring collections exist with correct `VectorParams` (e.g., size 1536 for OpenAI or 768 for Gemini) [rag_tutorials/rag_database_routing/rag_database_routing.py:95-98](), [rag_tutorials/ai_blog_search/app.py:81-84]().

### Document Processing

Documents are processed using `RecursiveCharacterTextSplitter` [rag_tutorials/rag_database_routing/rag_database_routing.py:125-129]() with typical settings of `chunk_size=1000` and `chunk_overlap=200`. Loaders include `PyPDFLoader` for files and `WebBaseLoader` for URLs [rag_tutorials/corrective_rag/corrective_rag.py:156-175]().

### Guardrails and Validation

The `answer_math_question` implementation [rag_tutorials/agentic_rag_math_agent/rag/query_router.py:92-149]() demonstrates the use of input and output validators. It checks queries against an `InputValidator` [rag_tutorials/agentic_rag_math_agent/rag/query_router.py:95]() and final answers against an `OutputValidator` [rag_tutorials/agentic_rag_math_agent/rag/query_router.py:142](), falling back to web search if validation fails.

**Sources:** [rag_tutorials/rag_database_routing/rag_database_routing.py:81-129](), [rag_tutorials/agentic_rag_math_agent/rag/query_router.py:92-149]()

---

