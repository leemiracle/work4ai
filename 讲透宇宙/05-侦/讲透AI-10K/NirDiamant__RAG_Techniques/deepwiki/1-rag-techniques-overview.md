<!-- source: DeepWiki mcp.deepwiki.com · repo NirDiamant/RAG_Techniques · page 1 RAG Techniques Overview · fetched 2026-11-19 -->

# RAG Techniques Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/subscribe-button.svg](images/subscribe-button.svg)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the RAG Techniques repository, which serves as one of the most extensive and dynamic collections of Retrieval-Augmented Generation (RAG) implementations available today. The repository contains **40+ cutting-edge RAG techniques** organized in a pedagogical progression from foundational to advanced, designed to enhance the accuracy, efficiency, and contextual richness of RAG systems.

The repository follows a clear **taxonomic structure** that enables both learning and production deployment:
- **Foundational Techniques (🌱)**: Basic implementations for newcomers (Simple RAG, Reliable RAG, Chunk Optimization)
- **Query Enhancement (🔍)**: Methods for improving query effectiveness (Query Transformations, HyDE, HyPE)
- **Context Enrichment (📚)**: Techniques for enhancing retrieved context (Contextual Headers, Semantic Chunking, Compression)
- **Advanced Retrieval (🚀)**: Sophisticated retrieval strategies (Fusion, Reranking, Hierarchical Indices, Dartboard)
- **Iterative & Adaptive (🔁)**: Systems that improve through feedback (Retrieval with Feedback, Adaptive Retrieval)
- **Advanced Architectures (🏗️)**: State-of-the-art approaches (GraphRAG, RAPTOR, Self-RAG, CRAG, Agentic RAG)
- **Evaluation (📊)**: Comprehensive quality assurance (DeepEval, GroUSE)

The repository provides **dual-framework implementations** (LangChain and LlamaIndex), **runnable production scripts**, and **standardized evaluation pipelines**, making it both an educational resource and a production toolkit. For detailed information about specific foundational techniques, see page 2. For advanced architectures, see page 7. For evaluation methodologies, see page 10.

**Sources:** [README.md:65-128](), [README.md:130-166]()

## Repository Architecture and File Organization

The RAG Techniques repository follows a modular architecture organized around technique categories, implementation frameworks, and supporting infrastructure. All technique implementations are located in the `all_rag_techniques/` directory, with production-ready versions in `all_rag_techniques_runnable_scripts/`.

### High-Level Repository Structure

```mermaid
graph TB
    subgraph "Root Documentation"
        README["README.md<br/>Central documentation hub"]
        CONTRIB["CONTRIBUTING.md<br/>Development guidelines"]
        REQ["requirements.txt<br/>Package dependencies"]
        LICENSE["LICENSE<br/>Non-commercial license"]
    end
    
    subgraph "Core Infrastructure"
        HELPER["helper_functions.py<br/>Shared utilities:<br/>encode_pdf, split_document,<br/>replace_t_with_space"]
    end
    
    subgraph "Technique Implementations: all_rag_techniques/"
        FOUNDATIONAL["🌱 Foundational<br/>simple_rag.ipynb<br/>simple_rag_with_llamaindex.ipynb<br/>simple_csv_rag.ipynb<br/>reliable_rag.ipynb<br/>choose_chunk_size.ipynb<br/>proposition_chunking.ipynb"]
        QUERY["🔍 Query Enhancement<br/>query_transformations.ipynb<br/>HyDe_Hypothetical_Document_Embedding.ipynb<br/>HyPE_Hypothetical_Prompt_Embeddings.ipynb"]
        CONTEXT["📚 Context Enrichment<br/>contextual_chunk_headers.ipynb<br/>semantic_chunking.ipynb<br/>contextual_compression.ipynb<br/>document_augmentation.ipynb<br/>relevant_segment_extraction.ipynb<br/>context_enrichment_window_around_chunk.ipynb"]
        ADVANCED["🚀 Advanced Retrieval<br/>fusion_retrieval.ipynb<br/>reranking.ipynb<br/>hierarchical_indices.ipynb<br/>dartboard.ipynb<br/>multi_faceted_filtering.ipynb<br/>ensemble_retrieval.ipynb<br/>multi_model_rag_with_captioning.ipynb"]
        ITERATIVE["🔁 Iterative & Adaptive<br/>retrieval_with_feedback_loop.ipynb<br/>adaptive_retrieval.ipynb<br/>iterative_retrieval.ipynb"]
        ARCH["🏗️ Advanced Architectures<br/>Agentic_RAG.ipynb<br/>graph_rag.ipynb<br/>Microsoft_GraphRag.ipynb<br/>graphrag_with_milvus_vectordb.ipynb<br/>raptor.ipynb<br/>self_rag.ipynb<br/>crag.ipynb"]
        EXPLAIN["🔬 Explainability<br/>explainable_retrieval.ipynb"]
    end
    
    subgraph "Production Scripts: all_rag_techniques_runnable_scripts/"
        SCRIPTS["simple_rag.py<br/>choose_chunk_size.py<br/>query_transformations.py<br/>fusion_retrieval.py<br/>reranking.py<br/>hierarchical_indices.py<br/>+ many more..."]
    end
    
    subgraph "Evaluation: evaluation/"
        DEEPEVAL["evaluation_deep_eval.ipynb<br/>GEval, Faithfulness, Relevancy"]
        GROUSE["evaluation_grouse.ipynb<br/>6-metric grounded QA framework"]
    end
    
    subgraph "Testing: tests/"
        TEST_IMPORTS["test_imports.py<br/>Import validation"]
        TEST_SAMPLE["test_sample.py<br/>Sample tests"]
        CONFTEST["conftest.py<br/>pytest fixtures"]
    end
    
    subgraph "CI/CD: .github/workflows/"
        GH_TEST["github-test.yml"]
        LOCAL_TEST["local-test.yml"]
    end
    
    README --> FOUNDATIONAL
    README --> QUERY
    README --> CONTEXT
    README --> ADVANCED
    README --> ITERATIVE
    README --> ARCH
    
    HELPER --> FOUNDATIONAL
    HELPER --> QUERY
    HELPER --> CONTEXT
    
    FOUNDATIONAL --> SCRIPTS
    QUERY --> SCRIPTS
    CONTEXT --> SCRIPTS
    
    ADVANCED --> DEEPEVAL
    ADVANCED --> GROUSE
    
    SCRIPTS --> TEST_IMPORTS
    TEST_IMPORTS --> GH_TEST
```

**Sources:** [README.md:1-10](), [README.md:130-166](), [README.md:167-219](), [README.md:220-327](), [README.md:329-408](), [README.md:409-437]()

## Core Implementation Patterns and Code Architecture

The repository implements consistent patterns across all RAG techniques, utilizing shared infrastructure and standardized interfaces. All implementations follow a common pipeline architecture.

### Standard RAG Pipeline Implementation

```mermaid
graph TB
    subgraph "External Dependencies"
        OPENAI["OpenAI API<br/>ChatOpenAI('gpt-4o')<br/>ChatOpenAI('gpt-4o-mini')<br/>OpenAIEmbeddings('text-embedding-ada-002')"]
        FAISS["FAISS Vector Store<br/>FAISS.from_documents()<br/>FAISS.load_local()"]
        LANGCHAIN["LangChain Core<br/>RecursiveCharacterTextSplitter<br/>PromptTemplate<br/>Document"]
        LLAMAINDEX["LlamaIndex (optional)<br/>SimpleDirectoryReader<br/>VectorStoreIndex<br/>SentenceWindowNodeParser"]
    end
    
    subgraph "Shared Infrastructure: helper_functions.py"
        READ_PDF["read_pdf_to_string(pdf_path: str) -> str"]
        ENCODE_PDF["encode_pdf(path: str, chunk_size: int, chunk_overlap: int)"]
        SPLIT_DOC["split_document(doc: str, max_tokens: int, overlap: int)"]
        REPLACE_T["replace_t_with_space(text: str) -> str"]
    end
    
    subgraph "Standard Implementation Pattern"
        LOAD["1. Load Document<br/>read_pdf_to_string()"]
        CHUNK["2. Chunking<br/>RecursiveCharacterTextSplitter<br/>or split_document()"]
        EMBED["3. Embedding<br/>OpenAIEmbeddings.embed_documents()"]
        STORE["4. Vector Store<br/>FAISS.from_documents(chunks, embeddings)"]
        RETRIEVE["5. Retrieval<br/>vectorstore.as_retriever(search_kwargs={'k': 5})"]
        PROMPT["6. Prompt Construction<br/>PromptTemplate.from_template()"]
        GENERATE["7. Generation<br/>ChatOpenAI.invoke(messages)"]
    end
    
    subgraph "Document Augmentation Pattern (example)"
        GEN_QUESTIONS["generate_questions()<br/>ChatOpenAI('gpt-4o-mini').with_structured_output()"]
        CLEAN_FILTER["clean_and_filter_questions()<br/>ChatOpenAI.with_structured_output(QuestionList)"]
        PROCESS_DOCS["process_documents(pdf_path, strategy)"]
        AUGMENT["Create augmented Documents<br/>metadata={'type': 'AUGMENTED'}"]
    end
    
    READ_PDF --> LOAD
    SPLIT_DOC --> CHUNK
    OPENAI --> EMBED
    OPENAI --> GENERATE
    FAISS --> STORE
    LANGCHAIN --> CHUNK
    LANGCHAIN --> PROMPT
    
    LOAD --> CHUNK
    CHUNK --> EMBED
    EMBED --> STORE
    STORE --> RETRIEVE
    RETRIEVE --> PROMPT
    PROMPT --> GENERATE
    
    GEN_QUESTIONS --> CLEAN_FILTER
    CLEAN_FILTER --> AUGMENT
    AUGMENT --> EMBED
```

### Key Implementation Classes and Functions

The following core components appear across multiple techniques:

**From `helper_functions.py`:**
- `read_pdf_to_string(pdf_path: str) -> str`: Extract text from PDF files
- `encode_pdf(path: str, chunk_size: int, chunk_overlap: int)`: Full PDF encoding pipeline
- `split_document(doc: str, max_tokens: int, overlap: int) -> List[str]`: Token-based text splitting
- `replace_t_with_space(text: str) -> str`: Text cleaning utility

**From technique implementations:**
- `OpenAIEmbeddingsWrapper`: Custom embedding class extending `langchain_openai.OpenAIEmbeddings`
- `QuestionGeneration`: Enum for generation strategy (`DOCUMENT` or `FRAGMENT` level)
- `QuestionList`: Pydantic model for structured LLM output with `questions: List[str]`
- `Document`: LangChain class with `page_content: str` and `metadata: dict`

**Standard Configuration Constants:**
```python
DOCUMENT_MAX_TOKENS = 4000       # Document chunk size
DOCUMENT_OVERLAP_TOKENS = 100    # Document overlap
FRAGMENT_MAX_TOKENS = 128        # Fragment size for embedding
FRAGMENT_OVERLAP_TOKENS = 16     # Fragment overlap
QUESTIONS_PER_DOCUMENT = 40      # Questions per document
```

**Sources:** [README.md:558-570](), [all_rag_techniques/document_augmentation.ipynb:144-167](), [all_rag_techniques/document_augmentation.ipynb:186-301](), [all_rag_techniques/simple_rag.ipynb]()

## Complete Technique Taxonomy and Implementation Coverage

The repository organizes 40+ RAG techniques into seven primary categories, progressing from foundational concepts to advanced architectures. The following table provides complete coverage:

### Technique Implementation Matrix

| # | Technique | Category | LangChain | LlamaIndex | Runnable Script | Notebook File |
|---|-----------|----------|-----------|------------|-----------------|---------------|
| 1 | Agentic RAG | ⭐ Key Collaboration | ✓ | - | - | `Agentic_RAG.ipynb` |
| 2 | Simple RAG | 🌱 Foundational | ✓ | ✓ | ✓ | `simple_rag.ipynb`, `simple_rag_with_llamaindex.ipynb` |
| 3 | RAG with CSV | 🌱 Foundational | ✓ | ✓ | - | `simple_csv_rag.ipynb`, `simple_csv_rag_with_llamaindex.ipynb` |
| 4 | Reliable RAG | 🌱 Foundational | ✓ | - | - | `reliable_rag.ipynb` |
| 5 | Choose Chunk Size | 🌱 Foundational | ✓ | - | ✓ | `choose_chunk_size.ipynb` |
| 6 | Proposition Chunking | 🌱 Foundational | ✓ | - | - | `proposition_chunking.ipynb` |
| 7 | Query Transformations | 🔍 Query Enhancement | ✓ | - | ✓ | `query_transformations.ipynb` |
| 8 | HyDE | 🔍 Query Enhancement | ✓ | - | ✓ | `HyDe_Hypothetical_Document_Embedding.ipynb` |
| 9 | HyPE | 🔍 Query Enhancement | ✓ | - | ✓ | `HyPE_Hypothetical_Prompt_Embeddings.ipynb` |
| 10 | Contextual Chunk Headers | 📚 Context Enrichment | ✓ | - | - | `contextual_chunk_headers.ipynb` |
| 11 | Relevant Segment Extraction | 📚 Context Enrichment | ✓ | - | - | `relevant_segment_extraction.ipynb` |
| 12 | Context Window Enhancement | 📚 Context Enrichment | ✓ | ✓ | ✓ | `context_enrichment_window_around_chunk.ipynb` |
| 13 | Semantic Chunking | 📚 Context Enrichment | ✓ | - | ✓ | `semantic_chunking.ipynb` |
| 14 | Contextual Compression | 📚 Context Enrichment | ✓ | - | ✓ | `contextual_compression.ipynb` |
| 15 | Document Augmentation | 📚 Context Enrichment | ✓ | - | ✓ | `document_augmentation.ipynb` |
| 16 | Fusion Retrieval | 🚀 Advanced Retrieval | ✓ | ✓ | ✓ | `fusion_retrieval.ipynb`, `fusion_retrieval_with_llamaindex.ipynb` |
| 17 | Reranking | 🚀 Advanced Retrieval | ✓ | ✓ | ✓ | `reranking.ipynb`, `reranking_with_llamaindex.ipynb` |
| 18 | Multi-faceted Filtering | 🚀 Advanced Retrieval | ✓ | - | - | `multi_faceted_filtering.ipynb` |
| 19 | Hierarchical Indices | 🚀 Advanced Retrieval | ✓ | - | ✓ | `hierarchical_indices.ipynb` |
| 20 | Ensemble Retrieval | 🚀 Advanced Retrieval | ✓ | - | - | `ensemble_retrieval.ipynb` |
| 21 | Dartboard Retrieval | 🚀 Advanced Retrieval | ✓ | - | - | `dartboard.ipynb` |
| 22 | Multi-modal RAG | 🚀 Advanced Retrieval | ✓ | - | - | `multi_model_rag_with_captioning.ipynb`, `multi_model_rag_with_colpali.ipynb` |
| 23 | Retrieval with Feedback | 🔁 Iterative | ✓ | - | ✓ | `retrieval_with_feedback_loop.ipynb` |
| 24 | Adaptive Retrieval | 🔁 Iterative | ✓ | - | ✓ | `adaptive_retrieval.ipynb` |
| 25 | Iterative Retrieval | 🔁 Iterative | ✓ | - | - | `iterative_retrieval.ipynb` |
| 26 | DeepEval | 📊 Evaluation | ✓ | - | - | `evaluation/evaluation_deep_eval.ipynb` |
| 27 | GroUSE | 📊 Evaluation | ✓ | - | - | `evaluation/evaluation_grouse.ipynb` |
| 28 | Explainable Retrieval | 🔬 Explainability | ✓ | - | ✓ | `explainable_retrieval.ipynb` |
| 29 | GraphRAG (LangChain) | 🏗️ Advanced Architecture | ✓ | - | ✓ | `graph_rag.ipynb` |
| 30 | Microsoft GraphRAG | 🏗️ Advanced Architecture | ✓ | - | - | `Microsoft_GraphRag.ipynb` |
| 31 | GraphRAG with Milvus | 🏗️ Advanced Architecture | ✓ | - | - | `graphrag_with_milvus_vectordb.ipynb` |
| 32 | RAPTOR | 🏗️ Advanced Architecture | ✓ | - | ✓ | `raptor.ipynb` |
| 33 | Self-RAG | 🏗️ Advanced Architecture | ✓ | - | ✓ | `self_rag.ipynb` |
| 34 | Corrective RAG (CRAG) | 🏗️ Advanced Architecture | ✓ | - | ✓ | `crag.ipynb` |
| 35 | Sophisticated Controllable Agent | 🌟 Special | ✓ | - | - | External Repository |

### Pedagogical Progression Path

The techniques are designed to build upon each other in complexity:

1. **Start Here**: Simple RAG → Reliable RAG → Choose Chunk Size
2. **Query Optimization**: Query Transformations → HyDE → HyPE
3. **Context Quality**: Contextual Headers → Semantic Chunking → Compression
4. **Retrieval Power**: Fusion → Reranking → Hierarchical Indices
5. **Adaptation**: Feedback Loops → Adaptive Retrieval → Iterative Retrieval
6. **Advanced Systems**: GraphRAG → RAPTOR → Self-RAG → CRAG → Agentic RAG

**Sources:** [README.md:130-166](), [README.md:167-219](), [README.md:220-327](), [README.md:329-408](), [README.md:409-437](), [README.md:439-470](), [README.md:472-545]()

## Infrastructure Components and Framework Integration

The repository's infrastructure is built on a dual-framework strategy with shared utilities, enabling users to choose between LangChain and LlamaIndex based on their needs.

### Framework and Service Integration

```mermaid
graph TB
    subgraph "External API Services"
        OPENAI_API["OpenAI API<br/>Models: gpt-4o, gpt-4o-mini<br/>Embeddings: text-embedding-ada-002"]
        COHERE_API["Cohere API<br/>Rerank v3<br/>Used in: reranking.ipynb"]
        BEDROCK_API["Amazon Bedrock<br/>Alternative embedding provider"]
        DUCKDUCK["DuckDuckGo Web Search<br/>Used in: crag.ipynb"]
    end
    
    subgraph "Primary Frameworks"
        LANGCHAIN_PKG["LangChain<br/>langchain-core<br/>langchain-openai<br/>langchain-community<br/>Used in: 40+ techniques"]
        LLAMAINDEX_PKG["LlamaIndex<br/>llama-index<br/>llama-index-embeddings-openai<br/>Used in: 10+ techniques"]
    end
    
    subgraph "Vector Storage Layer"
        FAISS_DB["FAISS<br/>Primary: faiss-cpu<br/>All techniques use FAISS<br/>Methods: from_documents(), load_local(), save_local()"]
        MILVUS_DB["Milvus<br/>Used in: graphrag_with_milvus_vectordb.ipynb<br/>MilvusClient, DataType"]
        CHROMA_DB["Chroma<br/>Optional alternative"]
    end
    
    subgraph "Specialized Libraries"
        NETWORKX["NetworkX<br/>Used in: graph_rag.ipynb<br/>Graph operations, Dijkstra traversal"]
        BM25["rank-bm25<br/>BM25Retriever<br/>Used in: fusion_retrieval.ipynb"]
        SPACY["spaCy<br/>NER extraction<br/>Used in: graph_rag.ipynb"]
        SKLEARN["scikit-learn<br/>GaussianMixture clustering<br/>Used in: raptor.ipynb"]
        SENTENCE_TRANS["sentence-transformers<br/>Cross-encoders<br/>Used in: reranking.ipynb"]
    end
    
    subgraph "Evaluation Libraries"
        DEEPEVAL_LIB["deepeval<br/>LLMTestCase, GEval<br/>evaluation_deep_eval.ipynb"]
        GROUSE_LIB["grouse<br/>6-metric framework<br/>evaluation_grouse.ipynb"]
    end
    
    subgraph "Core Infrastructure"
        REQUIREMENTS["requirements.txt<br/>All package specifications"]
        HELPER_PY["helper_functions.py<br/>read_pdf_to_string()<br/>encode_pdf()<br/>split_document()"]
        CONFTEST["tests/conftest.py<br/>pytest fixtures"]
    end
    
    OPENAI_API --> LANGCHAIN_PKG
    OPENAI_API --> LLAMAINDEX_PKG
    COHERE_API --> LANGCHAIN_PKG
    BEDROCK_API --> LANGCHAIN_PKG
    DUCKDUCK --> LANGCHAIN_PKG
    
    LANGCHAIN_PKG --> FAISS_DB
    LLAMAINDEX_PKG --> FAISS_DB
    
    LANGCHAIN_PKG --> NETWORKX
    LANGCHAIN_PKG --> BM25
    LANGCHAIN_PKG --> SPACY
    LANGCHAIN_PKG --> SKLEARN
    LANGCHAIN_PKG --> SENTENCE_TRANS
    
    LANGCHAIN_PKG --> DEEPEVAL_LIB
    LANGCHAIN_PKG --> GROUSE_LIB
    
    REQUIREMENTS --> LANGCHAIN_PKG
    REQUIREMENTS --> LLAMAINDEX_PKG
    REQUIREMENTS --> FAISS_DB
    
    HELPER_PY --> LANGCHAIN_PKG
    HELPER_PY --> LLAMAINDEX_PKG
```

### Key Dependencies and Package Structure

The `requirements.txt` file defines all dependencies. Key packages include:

**Framework Core:**
- `langchain>=0.1.0`, `langchain-core`, `langchain-openai`, `langchain-community`
- `llama-index>=0.9.0`, `llama-index-embeddings-openai`

**Vector Storage:**
- `faiss-cpu` (primary), `milvus>=2.3.0`, `chromadb`

**Specialized Processing:**
- `networkx>=3.0` (graph operations), `rank-bm25` (keyword search)
- `spacy>=3.5.0` (NER), `scikit-learn` (clustering)
- `sentence-transformers` (cross-encoders)

**Evaluation:**
- `deepeval>=0.20.0`, `grouse>=0.1.0`

**Testing & CI/CD:**
- `pytest>=7.0.0`, GitHub Actions workflows in `.github/workflows/`

**Sources:** [README.md:558-570](), [requirements.txt](), [tests/conftest.py](), [.github/workflows/github-test.yml]()

## Multi-Stage Document Processing Pipeline

The repository implements a standardized document processing pipeline that varies by technique complexity. The following diagram shows the comprehensive pipeline with all optional stages.

### Complete Pipeline Architecture

```mermaid
flowchart TD
    subgraph "Input Sources"
        PDF["PDF Documents<br/>PyPDFLoader"]
        CSV["CSV Files<br/>CSVLoader"]
        TEXT["Raw Text<br/>TextLoader"]
    end
    
    subgraph "Loading Stage: helper_functions.py"
        READ_PDF["read_pdf_to_string(pdf_path)"]
        ENCODE["encode_pdf(path, chunk_size, chunk_overlap)"]
    end
    
    subgraph "Chunking Strategies"
        RECURSIVE["RecursiveCharacterTextSplitter<br/>chunk_size, chunk_overlap<br/>Used in: simple_rag.ipynb"]
        SPLIT_DOC["split_document(doc, max_tokens, overlap)<br/>Used in: document_augmentation.ipynb"]
        SEMANTIC["SemanticChunker<br/>Used in: semantic_chunking.ipynb"]
        SENTENCE_WINDOW["SentenceWindowNodeParser<br/>LlamaIndex<br/>Used in: context_enrichment_window.ipynb"]
        PROPOSITION["Proposition-based chunking<br/>Used in: proposition_chunking.ipynb"]
    end
    
    subgraph "Enhancement Layer (Optional)"
        HEADERS["Add Contextual Headers<br/>prepend_document_title()<br/>contextual_chunk_headers.ipynb"]
        QUESTIONS["Generate Hypothetical Questions<br/>generate_questions()<br/>document_augmentation.ipynb"]
        CLEAN["Text Cleaning<br/>replace_t_with_space()"]
    end
    
    subgraph "Embedding Generation"
        EMBED_OPENAI["OpenAIEmbeddings('text-embedding-ada-002')<br/>embed_documents(texts)"]
        EMBED_WRAPPER["OpenAIEmbeddingsWrapper<br/>Custom implementation"]
    end
    
    subgraph "Index Creation"
        FAISS_CREATE["FAISS.from_documents(chunks, embeddings)<br/>Primary storage"]
        BM25_INDEX["BM25Retriever.from_documents()<br/>fusion_retrieval.ipynb"]
        GRAPH_STRUCT["NetworkX Graph<br/>add_nodes, add_edges<br/>graph_rag.ipynb"]
        HIER_INDEX["Two-tier: summaries + chunks<br/>hierarchical_indices.ipynb"]
        RAPTOR_TREE["Hierarchical clustering tree<br/>raptor.ipynb"]
    end
    
    subgraph "Retrieval Execution"
        BASIC_RET["vectorstore.as_retriever(search_kwargs={'k': 5})"]
        FUSION_RET["Combine vector + BM25<br/>RRF normalization"]
        HIER_RET["Summary search → Detail retrieval"]
        GRAPH_RET["Graph traversal<br/>Dijkstra shortest path"]
        DART_RET["Dartboard selection<br/>relevance + diversity"]
    end
    
    subgraph "Post-Retrieval Processing (Optional)"
        RERANK["Reranking<br/>CohereRerank or LLM-based<br/>reranking.ipynb"]
        COMPRESS["Contextual Compression<br/>LLMChainExtractor<br/>contextual_compression.ipynb"]
        SEGMENT["Segment Extraction<br/>RSE algorithm<br/>relevant_segment_extraction.ipynb"]
    end
    
    subgraph "Generation Stage"
        PROMPT_TMPL["PromptTemplate.from_template()"]
        LLM_GEN["ChatOpenAI('gpt-4o').invoke(messages)"]
    end
    
    PDF --> READ_PDF
    CSV --> READ_PDF
    TEXT --> READ_PDF
    
    READ_PDF --> RECURSIVE
    READ_PDF --> SPLIT_DOC
    READ_PDF --> SEMANTIC
    READ_PDF --> SENTENCE_WINDOW
    
    RECURSIVE --> CLEAN
    SPLIT_DOC --> CLEAN
    
    CLEAN --> HEADERS
    CLEAN --> QUESTIONS
    
    HEADERS --> EMBED_OPENAI
    QUESTIONS --> EMBED_WRAPPER
    
    EMBED_OPENAI --> FAISS_CREATE
    EMBED_WRAPPER --> FAISS_CREATE
    EMBED_OPENAI --> BM25_INDEX
    EMBED_OPENAI --> GRAPH_STRUCT
    EMBED_OPENAI --> HIER_INDEX
    
    FAISS_CREATE --> BASIC_RET
    FAISS_CREATE --> FUSION_RET
    BM25_INDEX --> FUSION_RET
    HIER_INDEX --> HIER_RET
    GRAPH_STRUCT --> GRAPH_RET
    FAISS_CREATE --> DART_RET
    
    BASIC_RET --> RERANK
    FUSION_RET --> RERANK
    HIER_RET --> RERANK
    
    RERANK --> COMPRESS
    RERANK --> SEGMENT
    
    COMPRESS --> PROMPT_TMPL
    SEGMENT --> PROMPT_TMPL
    BASIC_RET --> PROMPT_TMPL
    
    PROMPT_TMPL --> LLM_GEN
```

### Document Metadata Standards

Implementations use consistent metadata structures:

**Basic Document Metadata:**
```python
metadata = {
    "source": str,          # File path
    "page": int,           # Page number (for PDFs)
    "chunk_index": int     # Sequential chunk index
}
```

**Augmented Document Metadata (document_augmentation.ipynb):**
```python
metadata = {
    "type": "ORIGINAL" | "AUGMENTED",  # Chunk type indicator
    "index": int,                       # Sequential index
    "text": str                         # Parent document context
}
```

**Hierarchical Index Metadata (hierarchical_indices.ipynb):**
```python
summary_metadata = {
    "document_id": str,
    "type": "summary"
}
detail_metadata = {
    "document_id": str,
    "type": "detail",
    "parent_summary": str
}
```

**Sources:** [all_rag_techniques/document_augmentation.ipynb:360-415](), [all_rag_techniques/simple_rag.ipynb](), [all_rag_techniques/hierarchical_indices.ipynb](), [helper_functions.py]()

## Evaluation Framework Integration

The repository includes comprehensive evaluation capabilities through two specialized frameworks designed to assess different aspects of RAG system quality.

### Evaluation Architecture

```mermaid
graph TB
    subgraph "RAG System Under Evaluation"
        RAG_IMPL["Any RAG Technique<br/>e.g., simple_rag.ipynb"]
        QUERY["User Query"]
        CONTEXT["Retrieved Context"]
        RESPONSE["Generated Response"]
    end
    
    subgraph "DeepEval Framework: evaluation/evaluation_deep_eval.ipynb"
        DE_TESTCASE["LLMTestCase<br/>input, actual_output, retrieval_context"]
        DE_GEVAL["GEvalMetric<br/>Correctness vs ground truth"]
        DE_FAITH["FaithfulnessMetric<br/>Grounded in context?"]
        DE_RELEVANCY["ContextualRelevancyMetric<br/>Context quality assessment"]
    end
    
    subgraph "GroUSE Framework: evaluation/evaluation_grouse.ipynb"
        GR_METRICS["6 Core Metrics<br/>1. Answer Relevancy (1-5 or null)<br/>2. Completeness (1-5 or null)<br/>3. Faithfulness (0/1 or null)<br/>4. Usefulness (0/1 or null)<br/>5. Positive Acceptance<br/>6. Negative Rejection"]
        GR_JUDGE["Judge LLM<br/>GPT-4o or custom"]
        GR_META["Meta-Evaluation<br/>Validate custom judge<br/>using unit tests"]
    end
    
    subgraph "Benchmark Datasets"
        KITE["KITE Benchmark<br/>50 questions, 4 domains<br/>Used in: relevant_segment_extraction.ipynb"]
        FINANCE["FinanceBench<br/>Financial QA dataset"]
        QA_JSON["Custom Q&A JSON files<br/>Ground truth annotations"]
    end
    
    RAG_IMPL --> QUERY
    RAG_IMPL --> CONTEXT
    RAG_IMPL --> RESPONSE
    
    QUERY --> DE_TESTCASE
    CONTEXT --> DE_TESTCASE
    RESPONSE --> DE_TESTCASE
    
    DE_TESTCASE --> DE_GEVAL
    DE_TESTCASE --> DE_FAITH
    DE_TESTCASE --> DE_RELEVANCY
    
    QUERY --> GR_METRICS
    CONTEXT --> GR_METRICS
    RESPONSE --> GR_METRICS
    
    GR_METRICS --> GR_JUDGE
    GR_JUDGE --> GR_META
    
    KITE --> DE_GEVAL
    FINANCE --> DE_GEVAL
    QA_JSON --> DE_TESTCASE
    QA_JSON --> GR_METRICS
```

### DeepEval Framework Details

**File**: `evaluation/evaluation_deep_eval.ipynb`

**Core Components:**
- `LLMTestCase`: Test case structure with `input`, `actual_output`, `expected_output`, `retrieval_context`
- `GEvalMetric`: Correctness evaluation against ground truth
- `FaithfulnessMetric`: Verifies response is grounded in retrieved context
- `ContextualRelevancyMetric`: Assesses quality of retrieved context

**Usage Pattern:**
```python
from deepeval.test_case import LLMTestCase
from deepeval.metrics import GEvalMetric, FaithfulnessMetric

test_case = LLMTestCase(
    input=query,
    actual_output=response,
    retrieval_context=retrieved_chunks
)
```

### GroUSE Framework Details

**File**: `evaluation/evaluation_grouse.ipynb`

**Core Metrics:**
1. **Answer Relevancy**: 1-5 scale or null if question unanswerable
2. **Completeness**: 1-5 scale or null if question unanswerable  
3. **Faithfulness**: Binary 0/1 or null
4. **Usefulness**: Binary 0/1 or null
5. **Positive Acceptance**: Correctly answers answerable questions
6. **Negative Rejection**: Correctly rejects unanswerable questions

**Meta-Evaluation Capability:**
- Training set for custom judge LLM prompt tuning
- Test set for validating judge LLM performance
- Supports custom judges (e.g., Llama 3.1 405B) beyond GPT-4

**Key Features:**
- Null-handling for inapplicable metrics
- Contextually-grounded evaluation
- Judge LLM validation framework

**Sources:** [README.md:439-457](), [evaluation/evaluation_deep_eval.ipynb](), [evaluation/evaluation_grouse.ipynb]()

## Community and Contribution Framework

The repository maintains an active community-driven development model:

### Development Infrastructure
- **Testing**: pytest framework with import validation via GitHub Actions
- **Documentation**: Comprehensive README.md with technique categorization
- **Community**: Discord server for collaboration and knowledge sharing
- **Contribution Guidelines**: Structured process defined in `CONTRIBUTING.md`

### Quality Assurance Process
- Automated CI/CD through GitHub Actions
- Pull request validation and review process
- Import validation testing for all techniques
- Community feedback integration through Discord

The repository encourages contributions across all skill levels, from basic technique implementations to advanced architectural patterns, fostering collaborative advancement of RAG technologies.

**Sources:** [README.md:61-70](), [CONTRIBUTING.md](), [README.md:1-10]()

---

