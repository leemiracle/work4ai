<!-- source: DeepWiki mcp.deepwiki.com · repo jd-opensource/joyagent-jdgenie · page 5 Multimodal RAG System · fetched 2026-11-19 -->

# Multimodal RAG System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_mrag.md](README_mrag.md)
- [docs/img/mrag/AgenticRAG.png](docs/img/mrag/AgenticRAG.png)

</details>



## Purpose and Scope

The Multimodal RAG (MRAG) system is a comprehensive document understanding and retrieval platform designed to process and query complex multimodal documents. It provides end-to-end capability for parsing documents containing text, tables, images, and mixed content, then making this information retrievable through multiple search strategies.

> **Deployment Note:** MRAG is released on the **`mrag` branch** of the repository, separate from the `main` branch. You must switch to that branch to access the MRAG codebase and its deployment instructions. See [README_mrag.md:26]() for the branch note, and the [deployment video](https://www.bilibili.com/video/BV1EBUYBjEmX) for setup guidance.

This page provides a high-level overview of MRAG and acts as the parent for the following sub-pages:

| Sub-page | Content |
|----------|---------|
| [MRAG Overview](#5.1) | End-to-end pipeline, four decoupled modules, deployment options, web UI and API |
| [Document Parsing and MinerU Framework](#5.2) | Structured information extraction, MinerU role, heterogeneous content unification |
| [Multi-Strategy Retrieval](#5.3) | Keyword, vector, and knowledge graph retrieval channels; fusion and re-ranking |
| [Supported Document Types](#5.4) | PDF, Office suite, images; full-scenario document compatibility |
| [Performance and Benchmarking](#5.5) | DoubleBench results; comparisons with MDocAgent, Colqwen-gen, ViDoRAG, M3DOCRAG |

**Sources:** [README_mrag.md:1-28]()

---

## System Architecture

MRAG is built around four decoupled core modules—parsing, embedding, retrieval, and generation—enabling independent scaling and replacement of each component.

**MRAG Module Architecture and Technology Stack**

```mermaid
graph TB
    subgraph Input["Document Input Layer"]
        PDF[".pdf"]
        Office[".docx / .xlsx / .pptx"]
        Images[".png / .jpg"]
    end

    subgraph ParsingModule["Parsing Module — MinerU"]
        MinerU["MinerU Framework"]
        LayoutDetect["Layout Detection"]
        ContentExtract["Content Extraction\n(Text / Table / Image)"]
    end

    subgraph EmbeddingModule["Embedding Module"]
        Embedder["Embedding Model\n(LLM-based)"]
    end

    subgraph StorageLayer["Storage Layer"]
        Qdrant["Qdrant\n(vector index)"]
        ES["Elasticsearch\n(keyword / BM25 index)"]
        KGStore["Knowledge Graph Store\n(entity relationships)"]
    end

    subgraph RetrievalModule["Retrieval Module — Multi-Strategy"]
        VectorRet["Vector Retrieval\n(Qdrant ANN)"]
        KeywordRet["Keyword Retrieval\n(Elasticsearch BM25)"]
        GraphRet["Graph Retrieval\n(entity traversal)"]
        Fusion["Fusion + Re-ranking"]
    end

    subgraph GenerationModule["Generation Module"]
        AskLLM["ask_llm() / LLM API"]
        Answer["Generated Answer"]
    end

    PDF --> MinerU
    Office --> MinerU
    Images --> MinerU
    MinerU --> LayoutDetect
    LayoutDetect --> ContentExtract
    ContentExtract --> Embedder
    Embedder --> Qdrant
    Embedder --> ES
    Embedder --> KGStore
    Qdrant --> VectorRet
    ES --> KeywordRet
    KGStore --> GraphRet
    VectorRet --> Fusion
    KeywordRet --> Fusion
    GraphRet --> Fusion
    Fusion --> AskLLM
    AskLLM --> Answer
```

**Key Components:**

| Module | Technology | Role |
|--------|-----------|------|
| Parsing | MinerU Framework | Deep structure recognition; layout-aware content extraction |
| Embedding | LLM-based embedding model | Converts heterogeneous content to vector representations |
| Vector Storage | Qdrant | ANN index for semantic similarity search |
| Keyword Storage | Elasticsearch | BM25-based lexical index |
| Retrieval | Hybrid (3 channels) | Parallel keyword, vector, and graph retrieval with fusion |
| Generation | `ask_llm()` / LLM API | Produces grounded natural language answers |

**Sources:** [README_mrag.md:8-17]()

---

## Document Processing Pipeline

Documents flow through a multi-stage pipeline that progressively extracts, structures, and indexes information for retrieval. Detailed treatment of the MinerU parsing stage is covered in [Document Parsing and MinerU Framework](#5.2).

**Document Ingestion to Index Pipeline**

```mermaid
flowchart LR
    Upload["Document Upload\n(PDF / Office / Image)"]
    MinerU["MinerU\nLayout Analysis"]
    Regions["Region Detection\n(Text / Table / Image)"]
    TextExt["Text Extraction\n(OCR if scanned)"]
    TableExt["Table Extraction\n(structure preserved)"]
    ImageExt["Image Extraction\n(with captions)"]
    Chunk["Text Chunking\n(context windows)"]
    Embed["Embedding Generation\n(LLM encoding)"]
    Qdrant["Qdrant\n(vector index)"]
    ES["Elasticsearch\n(BM25 index)"]
    KG["Knowledge Graph\n(entity / relationship store)"]

    Upload --> MinerU
    MinerU --> Regions
    Regions --> TextExt
    Regions --> TableExt
    Regions --> ImageExt
    TextExt --> Chunk
    TableExt --> Chunk
    ImageExt --> Chunk
    Chunk --> Embed
    Embed --> Qdrant
    Embed --> ES
    Embed --> KG
```

**Processing stages:**

| Stage | Component | Description |
|-------|-----------|-------------|
| 1. Ingestion | — | Format validation; file routing |
| 2. Structure Recognition | `MinerU` | Layout analysis; region type detection |
| 3. Content Extraction | MinerU pipeline | Text (with OCR), tables (structure-preserved), images (with captions) |
| 4. Semantic Processing | Embedding model | Chunking → embedding generation → storage in `Qdrant` and `Elasticsearch` |
| 5. Knowledge Graph Build | Graph store | Entity extraction; relationship linking; cross-document references |

**Sources:** [README_mrag.md:14]()

---

## Multi-Strategy Retrieval System

MRAG employs three complementary retrieval strategies that are fused to provide comprehensive search capabilities. Each strategy captures different aspects of document semantics.

```mermaid
graph TB
    subgraph Query["Query Processing"]
        UserQuery["User Query"]
        QueryAnalysis["Query Analysis<br/>Intent Detection"]
        QueryEmbed["Query Embedding<br/>Vector Representation"]
    end
    
    subgraph Strategy1["Keyword Retrieval"]
        Tokenize["Query Tokenization"]
        BM25["BM25 Scoring<br/>Term Frequency"]
        LexicalMatch["Lexical Matching<br/>Exact/Fuzzy"]
        KWResults["Keyword Results<br/>Ranked List"]
    end
    
    subgraph Strategy2["Vector Retrieval"]
        VectorQuery["Query Vector"]
        Similarity["Cosine Similarity<br/>Qdrant Search"]
        ANN["Approximate Nearest<br/>Neighbors"]
        VecResults["Vector Results<br/>Semantic Matches"]
    end
    
    subgraph Strategy3["Graph Retrieval"]
        EntityExtract["Entity Extraction<br/>Named Entities"]
        GraphTraversal["Graph Traversal<br/>Relationship Paths"]
        ContextExpand["Context Expansion<br/>Related Entities"]
        GraphResults["Graph Results<br/>Connected Knowledge"]
    end
    
    subgraph Fusion["Result Fusion & Ranking"]
        Combine["Score Combination<br/>Weighted Average"]
        Rerank["Reranking<br/>Context Relevance"]
        TopK["Top-K Selection<br/>Best Results"]
        FinalResults["Final Results<br/>with Context"]
    end
    
    UserQuery --> QueryAnalysis
    QueryAnalysis --> QueryEmbed
    QueryAnalysis --> Tokenize
    QueryAnalysis --> EntityExtract
    
    Tokenize --> BM25
    BM25 --> LexicalMatch
    LexicalMatch --> KWResults
    
    QueryEmbed --> VectorQuery
    VectorQuery --> Similarity
    Similarity --> ANN
    ANN --> VecResults
    
    EntityExtract --> GraphTraversal
    GraphTraversal --> ContextExpand
    ContextExpand --> GraphResults
    
    KWResults --> Combine
    VecResults --> Combine
    GraphResults --> Combine
    
    Combine --> Rerank
    Rerank --> TopK
    TopK --> FinalResults
```

### Retrieval Strategies

**1. Keyword Search**
- Uses BM25 and lexical matching for exact term retrieval
- Effective for technical terms, proper nouns, and specific phrases
- Handles both exact and fuzzy matching

**2. Vector Search**
- Leverages semantic embeddings stored in Qdrant
- Uses cosine similarity for semantic matching
- Captures conceptual relevance beyond exact keyword matches
- Employs approximate nearest neighbor (ANN) algorithms for efficiency

**3. Knowledge Graph Search**
- Extracts entities from queries and traverses relationship graphs
- Expands context by following entity connections
- Provides structured knowledge about relationships between concepts

**Fusion Mechanism**
- Combines scores from all three strategies using weighted averaging
- Applies reranking based on contextual relevance
- Selects top-K results with supporting context for agent consumption

**Sources:** [README_mrag.md:16]()

---

## Deployment Model

MRAG is a **standalone deployment** on the `mrag` branch. It is not embedded inside `genie-backend` (the main branch Spring Boot service). It ships with its own Web UI and standard HTTP API, and can be deployed locally or in a private cloud environment.

**MRAG Deployment Topology**

```mermaid
graph LR
    subgraph MRAGBranch["mrag branch — Standalone Deployment"]
        WebUI["Web UI\n(visual interface)"]
        MRAGAPI["MRAG HTTP API\n(standard API)"]
        ParsingModule["Parsing Module\n(MinerU)"]
        EmbeddingModule["Embedding Module\n(LLM API)"]
        RetrievalModule["Retrieval Module\n(3-channel fusion)"]
        GenerationModule["Generation Module\n(ask_llm)"]
    end

    subgraph ExternalServices["External Services"]
        Qdrant["Qdrant\n(vector storage)"]
        ES["Elasticsearch\n(keyword index)"]
        LLMApi["LLM API\n(OPENAI_BASE_URL)"]
    end

    subgraph ClientAccess["Client Access"]
        Browser["Browser"]
        AppClient["Application Client\n(REST)"]
    end

    Browser --> WebUI
    AppClient --> MRAGAPI
    WebUI --> MRAGAPI
    MRAGAPI --> ParsingModule
    MRAGAPI --> RetrievalModule
    ParsingModule --> EmbeddingModule
    EmbeddingModule --> Qdrant
    EmbeddingModule --> ES
    RetrievalModule --> Qdrant
    RetrievalModule --> ES
    RetrievalModule --> GenerationModule
    GenerationModule --> LLMApi
    EmbeddingModule --> LLMApi
```

| Access Mode | Description |
|-------------|-------------|
| Web UI | Visual interface for document upload, management, and querying |
| Standard API | RESTful endpoints for programmatic document ingestion and retrieval |
| Local deployment | Supported; suitable for data privacy and air-gapped environments |
| Private cloud | Supported; configuration via environment variables (same pattern as `genie-tool`) |

**Sources:** [README_mrag.md:17](), [README_mrag.md:25-28]()

---

## Supported Document Types

MRAG provides native support for multiple document formats with specialized processing pipelines for each type.

| Format | Extensions | Processing Capabilities | Notes |
|--------|-----------|------------------------|-------|
| **PDF** | `.pdf` | Layout analysis, text extraction, table detection, image extraction | Both text-based and scanned (OCR) PDFs supported |
| **Microsoft Office** | `.docx`, `.xlsx`, `.pptx` | Structure preservation, formatting retention, embedded media extraction | Native Office format parsing |
| **Images** | `.png`, `.jpg`, `.jpeg` | OCR text extraction, visual content understanding, caption generation | Standalone images and embedded document images |

### Document Processing Features

**PDF Documents:**
- Preserves layout and formatting information
- Detects and extracts tables with structure intact
- Handles both digital and scanned PDFs (with OCR)
- Extracts embedded images with context

**Office Documents:**
- Word: Paragraph structure, headings, lists, embedded objects
- Excel: Spreadsheet structure, formulas, charts, data tables
- PowerPoint: Slide layout, text content, images, speaker notes

**Images:**
- Optical Character Recognition (OCR) for text in images
- Visual content understanding for context
- Automatic caption generation for accessibility

**Sources:** [README_mrag.md:13]()

---

## Performance and Benchmarking

MRAG has been evaluated on the **DoubleBench** dataset, a public benchmark for multimodal question answering systems. The evaluation uses GPT-4o as an LLM judge to score answer correctness on a 0-10 scale.

### DoubleBench Results

| System | Correct (≥7) ✅ | Partially Correct (4-6) ❓ | Incorrect (≤3) ❌ |
|--------|----------------|---------------------------|------------------|
| **JoyAgent (MRAG)** | **0.762** | 0.105 | 0.133 |
| MDocAgent | 0.757 | 0.132 | 0.111 |
| Colqwen-gen | 0.676 | 0.160 | 0.164 |
| ViDoRAG | 0.623 | 0.144 | 0.233 |
| M3DOCRAG | 0.538 | 0.138 | 0.324 |

### Key Findings

**Overall Accuracy:**
- JoyAgent achieves **76.2% correct answers**, the highest among evaluated systems
- Outperforms the second-best system (MDocAgent) by 0.5 percentage points
- Significantly exceeds baseline Colqwen-gen (direct GPT-4o without RAG) by 8.6 percentage points

**Error Analysis:**
- 10.5% partially correct answers indicate room for improvement in answer completeness
- 13.3% incorrect answers primarily due to:
  - Complex multi-hop reasoning requirements
  - Ambiguous visual elements requiring human judgment
  - Information not present in source documents

**Comparative Advantages:**
- Superior to university research systems (MDocAgent, M3DOCRAG)
- Better than commercial systems (ViDoRAG from Alibaba NLP Lab)
- Demonstrates effectiveness of multi-strategy retrieval approach

**Evaluation Methodology:**
- LLM-as-judge scoring (GPT-4o) based on methodology from [arXiv:2306.05685](https://arxiv.org/abs/2306.05685)
- Scoring scale: 0-10, with ≥7 considered correct, ≤3 incorrect, 4-6 partially correct
- Dataset: DoubleBench multimodal QA benchmark

**Sources:** [README_mrag.md:30-53]()

---

## Design Principles

| Principle | Implementation |
|-----------|---------------|
| **Module decoupling** | Parsing, embedding, retrieval, and generation are independently replaceable components |
| **Parser independence** | `MinerU` can be swapped without affecting downstream embedding or retrieval |
| **Embedding flexibility** | Any LLM-compatible embedding model can be plugged in via the LLM API configuration |
| **Retrieval extensibility** | New retrieval channels can be added alongside the existing keyword / vector / graph trio |
| **Storage abstraction** | `Qdrant` is the default vector store; `Elasticsearch` handles keyword indexing; both are optional external services |
| **Data sovereignty** | Local and private cloud deployment options; no mandatory external data transmission |

The multi-strategy retrieval approach is a core design choice: rather than relying on a single retrieval method, MRAG dispatches keyword (`Elasticsearch` BM25), semantic (`Qdrant` ANN), and knowledge graph channels in parallel, then fuses and re-ranks results. This provides robustness across different query types and document characteristics.

**Sources:** [README_mrag.md:10-17]()

---

## Summary

The Multimodal RAG system provides JoyAgent with sophisticated document understanding and retrieval capabilities. By combining the MinerU parsing framework with multi-strategy retrieval (keyword, vector, and knowledge graph), MRAG achieves state-of-the-art performance on multimodal QA benchmarks while maintaining flexibility and extensibility.

Key capabilities include:
- **Comprehensive document support**: PDF, Office formats, and images
- **Intelligent extraction**: Preserves structure, tables, and visual content
- **Semantic understanding**: Vector embeddings capture meaning beyond keywords
- **Multi-strategy retrieval**: Fuses keyword, semantic, and graph-based search
- **Seamless integration**: Direct access from all agent types in the framework
- **Proven performance**: 76.2% accuracy on DoubleBench, best among evaluated systems

For detailed information on specific subsystems, see:
- [MRAG Overview](#5.1) - Core capabilities and architecture
- [Document Parsing and MinerU Framework](#5.2) - Parsing pipeline details
- [Multi-Strategy Retrieval](#5.3) - Retrieval algorithm specifics
- [Supported Document Types](#5.4) - Format compatibility matrix
- [Performance and Benchmarking](#5.5) - Detailed evaluation results

**Sources:** [README_mrag.md:1-98]()

---

