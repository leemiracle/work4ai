# Page: RAG Techniques Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [all_rag_techniques_runnable_scripts/semantic_chunking.py](all_rag_techniques_runnable_scripts/semantic_chunking.py)
- [all_rag_techniques_runnable_scripts/simple_rag.py](all_rag_techniques_runnable_scripts/simple_rag.py)
- [helper_functions.py](helper_functions.py)
- [images/subscribe-button.svg](images/subscribe-button.svg)

</details>



## Purpose and Scope

This document describes the overall system architecture of the RAG Techniques repository, focusing on the pipeline flow from document ingestion through query enhancement, retrieval, post-processing, generation, and evaluation. It explains how 40+ RAG techniques integrate into this common architectural framework and how the dual-framework strategy (LangChain and LlamaIndex) provides implementation flexibility.

For specific implementation details of individual techniques, see:
- Foundational techniques: [#2](#2)
- Query enhancement methods: [#3](#3)
- Context enrichment approaches: [#4](#4)
- Advanced retrieval strategies: [#5](#5)
- Evaluation frameworks: [#10](#10)

---

## Multi-Stage RAG Pipeline

The repository implements a modular, multi-stage pipeline where different techniques can be applied at various stages. Each stage is optional and composable, allowing users to build systems ranging from simple baseline RAG to sophisticated multi-technique architectures.

### Pipeline Flow Diagram

```mermaid
graph LR
    Input["Document Input<br/>(PDF, CSV, Text)"]
    
    Load["Document Loading<br/>PyPDFLoader<br/>SimpleDirectoryReader"]
    
    Chunk["Chunking Strategy<br/>RecursiveCharacterTextSplitter<br/>SemanticChunker<br/>SentenceWindowNodeParser"]
    
    Enhance["Optional Enhancement<br/>contextual headers<br/>hypothetical questions"]
    
    Embed["Embedding Generation<br/>OpenAIEmbeddings<br/>text-embedding-ada-002"]
    
    Index["Index Creation<br/>FAISS.from_documents<br/>VectorStoreIndex"]
    
    Query["User Query"]
    
    QueryEnhance["Query Enhancement<br/>query transformations<br/>HyDE/HyPE"]
    
    Retrieve["Retrieval Strategy<br/>as_retriever<br/>get_relevant_documents"]
    
    PostProcess["Post-Processing<br/>reranking<br/>compression<br/>segment extraction"]
    
    Generate["Response Generation<br/>LLM with context"]
    
    Eval["Evaluation<br/>DeepEval<br/>GroUSE"]
    
    Input --> Load
    Load --> Chunk
    Chunk --> Enhance
    Enhance --> Embed
    Embed --> Index
    
    Query --> QueryEnhance
    QueryEnhance --> Retrieve
    Index --> Retrieve
    Retrieve --> PostProcess
    PostProcess --> Generate
    Generate --> Eval
    
    Eval -.feedback.-> Index
```

**Sources:** [README.md:1-400](), High-level diagrams (Diagram 3)

---

## Core Component Architecture

### 1. Document Processing Layer

The document processing layer transforms raw inputs into searchable vector representations. This is implemented primarily through the `encode_pdf` function and its variants.

#### Document Encoding Components

```mermaid
graph TB
    subgraph "encode_pdf Function"
        LoaderCall["PyPDFLoader(path)"]
        LoadDoc["loader.load()"]
        Splitter["RecursiveCharacterTextSplitter<br/>chunk_size, chunk_overlap"]
        Clean["replace_t_with_space(texts)"]
        EmbedCreate["OpenAIEmbeddings()"]
        VectorStore["FAISS.from_documents<br/>(cleaned_texts, embeddings)"]
    end
    
    subgraph "Alternative: encode_from_string"
        StringSplit["RecursiveCharacterTextSplitter<br/>create_documents([content])"]
        Metadata["chunk.metadata['relevance_score'] = 1.0"]
        StringEmbed["OpenAIEmbeddings()"]
        StringVector["FAISS.from_documents<br/>(chunks, embeddings)"]
    end
    
    PDF["PDF Document"] --> LoaderCall
    LoaderCall --> LoadDoc
    LoadDoc --> Splitter
    Splitter --> Clean
    Clean --> EmbedCreate
    EmbedCreate --> VectorStore
    
    String["String Content"] --> StringSplit
    StringSplit --> Metadata
    Metadata --> StringEmbed
    StringEmbed --> StringVector
    
    VectorStore --> Output["FAISS VectorStore"]
    StringVector --> Output
```

**Key Functions and Parameters:**

| Function | Location | Key Parameters | Returns |
|----------|----------|----------------|---------|
| `encode_pdf` | [helper_functions.py:48-76]() | `path`, `chunk_size=1000`, `chunk_overlap=200` | `FAISS` vectorstore |
| `encode_from_string` | [helper_functions.py:79-126]() | `content`, `chunk_size=1000`, `chunk_overlap=200` | `FAISS` vectorstore |
| `replace_t_with_space` | [helper_functions.py:18-31]() | `list_of_documents` | Cleaned documents |
| `read_pdf_to_string` | [helper_functions.py:223-245]() | `path` | String content |

**Sources:** [helper_functions.py:48-126](), [helper_functions.py:223-245]()

---

### 2. Vector Storage Layer

FAISS (Facebook AI Similarity Search) serves as the universal vector storage layer across all techniques in the repository. Every RAG implementation, regardless of complexity, converges on FAISS for vector operations.

#### FAISS Integration Pattern

```mermaid
graph TB
    subgraph "Vector Store Creation"
        Docs["Document Chunks"]
        Embeddings["OpenAIEmbeddings<br/>CohereEmbeddings<br/>BedrockEmbeddings"]
        FAISSCreate["FAISS.from_documents<br/>(docs, embeddings)"]
    end
    
    subgraph "Retriever Creation"
        VectorStore["FAISS VectorStore"]
        RetrieverConfig["search_kwargs={'k': n}"]
        Retriever["vectorstore.as_retriever<br/>(search_kwargs)"]
    end
    
    subgraph "Retrieval Execution"
        Query["User Query"]
        GetDocs["retriever.get_relevant_documents<br/>(query)"]
        Results["List[Document]"]
    end
    
    Docs --> FAISSCreate
    Embeddings --> FAISSCreate
    FAISSCreate --> VectorStore
    VectorStore --> Retriever
    RetrieverConfig --> Retriever
    
    Query --> GetDocs
    Retriever --> GetDocs
    GetDocs --> Results
```

**Embedding Provider Abstraction:**

The system supports multiple embedding providers through the `get_langchain_embedding_provider` function:

| Provider | Enum Value | Implementation | Default Model |
|----------|------------|----------------|---------------|
| OpenAI | `EmbeddingProvider.OPENAI` | `OpenAIEmbeddings()` | text-embedding-ada-002 |
| Cohere | `EmbeddingProvider.COHERE` | `CohereEmbeddings()` | Provider default |
| Amazon Bedrock | `EmbeddingProvider.AMAZON_BEDROCK` | `BedrockEmbeddings(model_id)` | amazon.titan-embed-text-v2:0 |

**Sources:** [helper_functions.py:324-362](), [README.md:1-400]()

---

### 3. Retrieval and Context Layer

The retrieval layer provides a consistent interface for fetching relevant document chunks regardless of the underlying technique complexity.

#### Core Retrieval Functions

```mermaid
graph LR
    subgraph "retrieve_context_per_question"
        QueryInput["query: str"]
        RetrieverInput["chunks_query_retriever"]
        GetDocs["retriever.get_relevant_documents<br/>(question)"]
        ExtractContent["[doc.page_content for doc in docs]"]
        ContextOutput["List[str] context"]
    end
    
    subgraph "answer_question_from_context"
        QuestionIn["question: str"]
        ContextIn["context: List[str]"]
        Chain["question_answer_from_context_chain"]
        Invoke["chain.invoke<br/>({'question': q, 'context': c})"]
        Extract["output.answer_based_on_content"]
        Answer["{'answer', 'context', 'question'}"]
    end
    
    QueryInput --> GetDocs
    RetrieverInput --> GetDocs
    GetDocs --> ExtractContent
    ExtractContent --> ContextOutput
    
    QuestionIn --> Invoke
    ContextIn --> Invoke
    Chain --> Invoke
    Invoke --> Extract
    Extract --> Answer
```

**Retrieval Helper Functions:**

| Function | Location | Purpose | Input | Output |
|----------|----------|---------|-------|--------|
| `retrieve_context_per_question` | [helper_functions.py:129-149]() | Retrieves relevant chunks | `question`, `retriever` | `List[str]` context |
| `answer_question_from_context` | [helper_functions.py:186-205]() | Generates answer from context | `question`, `context`, `chain` | `dict` with answer |
| `show_context` | [helper_functions.py:208-220]() | Displays retrieved context | `context: List` | None (prints) |
| `bm25_retrieval` | [helper_functions.py:248-273]() | BM25 keyword retrieval | `bm25`, `texts`, `query`, `k` | `List[str]` chunks |

**Sources:** [helper_functions.py:129-273]()

---

### 4. Generation Layer

The generation layer uses LangChain's structured output capabilities to produce consistent, validated responses.

#### Question-Answer Chain Construction

```mermaid
graph TB
    subgraph "QuestionAnswerFromContext Model"
        Model["BaseModel<br/>Pydantic v1"]
        Field["answer_based_on_content: str"]
        Description["Field(description=...)"]
    end
    
    subgraph "create_question_answer_from_context_chain"
        LLM["llm parameter"]
        Template["question_answer_prompt_template<br/>'For the question below...'"]
        Prompt["PromptTemplate<br/>input_variables=['context', 'question']"]
        Chain["prompt | llm.with_structured_output<br/>(QuestionAnswerFromContext)"]
    end
    
    subgraph "Invocation"
        InputDict["{'question': q, 'context': c}"]
        ChainInvoke["chain.invoke(input_data)"]
        Output["output.answer_based_on_content"]
    end
    
    Model --> Field
    Field --> Description
    
    LLM --> Chain
    Template --> Prompt
    Prompt --> Chain
    Model --> Chain
    
    InputDict --> ChainInvoke
    Chain --> ChainInvoke
    ChainInvoke --> Output
```

**Key Components:**

- **Pydantic Model:** `QuestionAnswerFromContext` ([helper_functions.py:152-159]()) - Enforces structured output format
- **Prompt Template:** [helper_functions.py:167-172]() - Instructs LLM to answer based only on provided context
- **Chain Factory:** `create_question_answer_from_context_chain` ([helper_functions.py:162-183]()) - Creates reusable chain

**Sources:** [helper_functions.py:152-205]()

---

## Framework Integration Strategy

The repository implements a dual-framework strategy where most techniques have parallel implementations in both LangChain and LlamaIndex, allowing users to choose based on familiarity or specific capabilities.

### Framework Selection Pattern

```mermaid
graph TB
    Technique["RAG Technique<br/>(e.g., Simple RAG, Fusion, Hierarchical)"]
    
    subgraph "LangChain Implementation"
        LC_Load["PyPDFLoader"]
        LC_Split["RecursiveCharacterTextSplitter<br/>SemanticChunker"]
        LC_Embed["OpenAIEmbeddings"]
        LC_Vector["FAISS.from_documents"]
        LC_Ret["vectorstore.as_retriever"]
        LC_Chain["PromptTemplate | LLM"]
    end
    
    subgraph "LlamaIndex Implementation"
        LI_Load["SimpleDirectoryReader"]
        LI_Parse["SentenceWindowNodeParser<br/>SentenceSplitter"]
        LI_Pipeline["IngestionPipeline"]
        LI_Index["VectorStoreIndex"]
        LI_Query["index.as_query_engine"]
        LI_Eval["Built-in evaluators"]
    end
    
    subgraph "Common Layer"
        CommonFAISS["FAISS Vector Storage"]
        CommonAPI["OpenAI API<br/>Cohere API"]
    end
    
    Technique --> LC_Load
    Technique --> LI_Load
    
    LC_Load --> LC_Split
    LC_Split --> LC_Embed
    LC_Embed --> LC_Vector
    LC_Vector --> CommonFAISS
    LC_Vector --> LC_Ret
    LC_Ret --> LC_Chain
    
    LI_Load --> LI_Parse
    LI_Parse --> LI_Pipeline
    LI_Pipeline --> LI_Index
    LI_Index --> CommonFAISS
    LI_Index --> LI_Query
    LI_Query --> LI_Eval
    
    LC_Chain --> CommonAPI
    LI_Query --> CommonAPI
```

**Framework Feature Comparison:**

| Feature | LangChain | LlamaIndex |
|---------|-----------|------------|
| **Document Loading** | `PyPDFLoader` | `SimpleDirectoryReader` |
| **Text Splitting** | `RecursiveCharacterTextSplitter`, `SemanticChunker` | `SentenceSplitter`, `SentenceWindowNodeParser` |
| **Pipeline Abstraction** | Chains with LCEL (`|` operator) | `IngestionPipeline` with transformations |
| **Query Interface** | `as_retriever()` + custom chains | `as_query_engine()` with built-in synthesis |
| **Evaluation** | External (DeepEval, GroUSE) | Built-in evaluators (faithfulness, relevancy) |
| **Complexity** | Lower-level control | Higher-level abstractions |

**Sources:** README.md high-level diagrams (Diagram 2), [README.md:130-400]()

---

## Technique Integration Points

Different RAG techniques integrate at specific stages of the pipeline. This modular architecture allows techniques to be combined or swapped independently.

### Technique Classification by Pipeline Stage

```mermaid
graph TB
    subgraph "Ingestion Stage"
        CSV["CSV RAG<br/>simple_csv_rag.ipynb"]
        PDF["PDF RAG<br/>simple_rag.ipynb"]
    end
    
    subgraph "Chunking Stage"
        Fixed["Fixed Size<br/>RecursiveCharacterTextSplitter"]
        Semantic["Semantic Chunking<br/>SemanticChunker"]
        Proposition["Proposition Chunking<br/>proposition_chunking.ipynb"]
        Window["Sentence Window<br/>SentenceWindowNodeParser"]
    end
    
    subgraph "Enhancement Stage"
        Headers["Contextual Headers<br/>contextual_chunk_headers.ipynb"]
        DocAug["Document Augmentation<br/>document_augmentation.ipynb"]
    end
    
    subgraph "Query Stage"
        QueryTrans["Query Transformations<br/>query_transformations.ipynb"]
        HyDE["HyDE<br/>HyDe_Hypothetical_Document_Embedding.ipynb"]
        HyPE["HyPE<br/>HyPE_Hypothetical_Prompt_Embeddings.ipynb"]
    end
    
    subgraph "Retrieval Stage"
        Fusion["Fusion Retrieval<br/>fusion_retrieval.ipynb"]
        Hierarchical["Hierarchical Indices<br/>hierarchical_indices.ipynb"]
        GraphR["Graph RAG<br/>graph_rag.ipynb"]
        Adaptive["Adaptive Retrieval<br/>adaptive_retrieval.ipynb"]
    end
    
    subgraph "Post-Processing Stage"
        Rerank["Reranking<br/>reranking.ipynb"]
        Compression["Contextual Compression<br/>contextual_compression.ipynb"]
        RSE["Relevant Segment Extraction<br/>relevant_segment_extraction.ipynb"]
    end
    
    subgraph "Evaluation Stage"
        DeepEval["DeepEval<br/>evaluation_deep_eval.ipynb"]
        GroUSE["GroUSE<br/>evaluation_grouse.ipynb"]
    end
```

**Integration Point Summary:**

| Pipeline Stage | Integration Method | Example Techniques | Key Classes/Functions |
|----------------|-------------------|-------------------|----------------------|
| **Chunking** | Text splitter replacement | Semantic, Proposition | `SemanticChunker`, `RecursiveCharacterTextSplitter` |
| **Enhancement** | Pre-embedding modification | Headers, Augmentation | Custom preprocessing functions |
| **Query** | Query transformation | HyDE, Query Rewrite | Query transformation chains |
| **Retrieval** | Retriever wrapper/hybrid | Fusion, Hierarchical | `as_retriever()`, custom retriever classes |
| **Post-Processing** | Retrieved doc filtering | Reranking, Compression | `ContextualCompressionRetriever`, reranker models |
| **Evaluation** | External scoring | DeepEval, GroUSE | `LLMTestCase`, evaluation metrics |

**Sources:** [README.md:130-166](), High-level diagrams (Diagram 1)

---

## Production-Ready Implementation Pattern

The repository provides two parallel implementation styles: educational notebooks and production-ready scripts. The runnable scripts abstract framework complexity and provide standardized interfaces.

### Standard RAG Class Pattern

```mermaid
graph TB
    subgraph "SimpleRAG Class Structure"
        Init["__init__<br/>(path, chunk_size, chunk_overlap, n_retrieved)"]
        EncodeCall["encode_pdf(path, chunk_size, chunk_overlap)"]
        VectorStore["self.vector_store: FAISS"]
        Retriever["self.chunks_query_retriever<br/>= vector_store.as_retriever"]
        TimeRecords["self.time_records: dict"]
        
        Run["run(query)"]
        RetrieveContext["retrieve_context_per_question<br/>(query, retriever)"]
        ShowContext["show_context(context)"]
        Return["Returns context"]
    end
    
    subgraph "SemanticChunkingRAG Class Structure"
        SemInit["__init__<br/>(path, n_retrieved, embeddings, breakpoint_type)"]
        ReadPDF["read_pdf_to_string(path)"]
        SemanticChunker["SemanticChunker<br/>(embeddings, breakpoint_threshold_type)"]
        CreateDocs["semantic_chunker.create_documents([content])"]
        SemVector["FAISS.from_documents<br/>(semantic_docs, embeddings)"]
        SemRetriever["semantic_retriever"]
        
        SemRun["run(query)"]
        SemRetrieve["retrieve_context_per_question<br/>(query, semantic_retriever)"]
        SemShow["show_context(context)"]
    end
    
    Init --> EncodeCall
    EncodeCall --> VectorStore
    VectorStore --> Retriever
    Init --> TimeRecords
    Run --> RetrieveContext
    RetrieveContext --> ShowContext
    ShowContext --> Return
    
    SemInit --> ReadPDF
    ReadPDF --> SemanticChunker
    SemanticChunker --> CreateDocs
    CreateDocs --> SemVector
    SemVector --> SemRetriever
    SemRun --> SemRetrieve
    SemRetrieve --> SemShow
```

**Common Class Interface:**

All runnable scripts follow a consistent pattern:

1. **Initialization:** 
   - Takes document path and technique-specific parameters
   - Performs document encoding/chunking
   - Creates vector store and retriever
   - Records timing information

2. **Run Method:**
   - Accepts query string
   - Performs retrieval using technique-specific logic
   - Displays/returns context
   - Updates timing records

3. **Helper Integration:**
   - Uses functions from `helper_functions.py`
   - Standardizes retrieval with `retrieve_context_per_question`
   - Standardizes display with `show_context`

**Example Implementations:**

| Script | Class | Key Differentiator | Location |
|--------|-------|-------------------|----------|
| Simple RAG | `SimpleRAG` | Basic vector similarity | [all_rag_techniques_runnable_scripts/simple_rag.py:18-62]() |
| Semantic Chunking | `SemanticChunkingRAG` | Semantic boundary detection | [all_rag_techniques_runnable_scripts/semantic_chunking.py:19-78]() |

**Sources:** [all_rag_techniques_runnable_scripts/simple_rag.py:18-115](), [all_rag_techniques_runnable_scripts/semantic_chunking.py:19-123]()

---

## Asynchronous Operations and Rate Limiting

For production deployments, the system includes utilities for handling API rate limits and concurrent operations.

### Rate Limit Handling Pattern

```mermaid
graph TB
    Coroutine["Async Coroutine<br/>(API call)"]
    
    Try["Try execution"]
    Success["Return result"]
    
    RateLimit["Catch RateLimitError"]
    CheckRetry["attempt < max_retries?"]
    
    Backoff["exponential_backoff(attempt)<br/>wait = 2^attempt + random(0,1)"]
    Sleep["asyncio.sleep(wait_time)"]
    Retry["Retry coroutine"]
    
    MaxRetries["Raise exception"]
    
    Coroutine --> Try
    Try --> Success
    Try --> RateLimit
    RateLimit --> CheckRetry
    CheckRetry -->|Yes| Backoff
    Backoff --> Sleep
    Sleep --> Retry
    Retry --> Try
    CheckRetry -->|No| MaxRetries
```

**Utility Functions:**

- **`exponential_backoff(attempt)`** ([helper_functions.py:276-291]()): Calculates wait time as `2^attempt + random(0,1)` seconds
- **`retry_with_exponential_backoff(coroutine, max_retries=5)`** ([helper_functions.py:294-321]()): Wraps async operations with retry logic

**Sources:** [helper_functions.py:276-321]()

---

## Shared Infrastructure Components

The `helper_functions.py` module provides cross-cutting utilities used by all techniques.

### Helper Functions Catalog

| Category | Functions | Purpose |
|----------|-----------|---------|
| **Text Processing** | `replace_t_with_space`, `text_wrap` | Clean and format text |
| **Document Encoding** | `encode_pdf`, `encode_from_string`, `read_pdf_to_string` | Convert documents to vector stores |
| **Retrieval** | `retrieve_context_per_question`, `bm25_retrieval` | Fetch relevant context |
| **Generation** | `create_question_answer_from_context_chain`, `answer_question_from_context` | Generate answers from context |
| **Display** | `show_context` | Output retrieved information |
| **Async Utilities** | `exponential_backoff`, `retry_with_exponential_backoff` | Handle rate limits |
| **Provider Abstraction** | `get_langchain_embedding_provider` | Support multiple embedding APIs |

### Provider Enumeration System

```mermaid
graph LR
    subgraph "EmbeddingProvider Enum"
        OpenAIEmbed["OPENAI = 'openai'"]
        CohereEmbed["COHERE = 'cohere'"]
        BedrockEmbed["AMAZON_BEDROCK = 'bedrock'"]
    end
    
    subgraph "ModelProvider Enum"
        OpenAIModel["OPENAI = 'openai'"]
        GroqModel["GROQ = 'groq'"]
        AnthropicModel["ANTHROPIC = 'anthropic'"]
        BedrockModel["AMAZON_BEDROCK = 'bedrock'"]
    end
    
    subgraph "get_langchain_embedding_provider"
        Factory["Factory Function"]
        OpenAIImpl["OpenAIEmbeddings()"]
        CohereImpl["CohereEmbeddings()"]
        BedrockImpl["BedrockEmbeddings(model_id)"]
    end
    
    OpenAIEmbed --> Factory
    CohereEmbed --> Factory
    BedrockEmbed --> Factory
    
    Factory --> OpenAIImpl
    Factory --> CohereImpl
    Factory --> BedrockImpl
```

**Sources:** [helper_functions.py:324-362]()

---

## Evaluation Integration Architecture

The evaluation layer operates independently of the RAG implementation, accepting any retriever that follows the LangChain interface.

### Evaluation System Structure

```mermaid
graph TB
    subgraph "RAG System"
        Retriever["chunks_query_retriever<br/>(any LangChain-compatible)"]
        Context["Retrieved Context"]
        Response["Generated Response"]
    end
    
    subgraph "DeepEval Framework"
        LLMTestCase["LLMTestCase<br/>(input, actual_output, retrieval_context)"]
        Correctness["GEval Correctness"]
        Faithfulness["Faithfulness Metric"]
        Relevancy["Contextual Relevancy"]
        DEEval["evaluate([test_case], [metrics])"]
    end
    
    subgraph "GroUSE Framework"
        GroUSEMetrics["AnswerRelevancy<br/>Completeness<br/>Faithfulness<br/>Usefulness"]
        GroUSEEval["grouse.evaluate()"]
        MetaEval["Meta-evaluation<br/>(Judge LLM validation)"]
    end
    
    subgraph "Custom Evaluation"
        ChunkEval["Chunk size evaluation"]
        FeedbackMetrics["Feedback-based metrics"]
        TimeMetrics["Response time tracking"]
    end
    
    Retriever --> Context
    Context --> Response
    
    Response --> LLMTestCase
    Context --> LLMTestCase
    LLMTestCase --> Correctness
    LLMTestCase --> Faithfulness
    LLMTestCase --> Relevancy
    Correctness --> DEEval
    Faithfulness --> DEEval
    Relevancy --> DEEval
    
    Response --> GroUSEMetrics
    Context --> GroUSEMetrics
    GroUSEMetrics --> GroUSEEval
    GroUSEEval --> MetaEval
    
    Response --> ChunkEval
    Response --> FeedbackMetrics
    Response --> TimeMetrics
```

**Key Characteristics:**

- **Framework-Agnostic:** Evaluation works with any retriever implementing `get_relevant_documents(query)`
- **Modular Metrics:** Different metrics can be combined or used independently
- **Ground Truth Support:** Benchmarks like KITE and FinanceBench provide reference datasets
- **Meta-Evaluation:** GroUSE validates custom Judge LLMs against known test cases

**Sources:** High-level diagrams (Diagram 4), [README.md:157-159]()

---

## Summary: Architectural Principles

The RAG Techniques repository architecture embodies several key design principles:

1. **Modularity:** Each pipeline stage is independently swappable and composable
2. **Dual-Framework Support:** LangChain and LlamaIndex implementations coexist, sharing FAISS storage
3. **Universal Vector Layer:** FAISS serves as the convergence point for all techniques
4. **Production Readiness:** Runnable scripts abstract complexity while notebooks provide education
5. **Evaluation Independence:** Assessment frameworks integrate without modifying RAG implementations
6. **Provider Flexibility:** Enumeration-based abstraction supports multiple LLM and embedding APIs
7. **Pedagogical Progression:** Techniques advance from foundational (Simple RAG) to advanced (GraphRAG, RAPTOR)

This architecture enables users to progress from learning basic concepts to deploying sophisticated production systems while maintaining consistent interfaces and shared infrastructure.

**Sources:** [README.md:1-400](), [helper_functions.py:1-362](), High-level diagrams (all diagrams)

---

# Page: Implementation Frameworks

# Implementation Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_rag_techniques/fusion_retrieval_with_llamaindex.ipynb](all_rag_techniques/fusion_retrieval_with_llamaindex.ipynb)
- [all_rag_techniques/simple_rag_with_llamaindex.ipynb](all_rag_techniques/simple_rag_with_llamaindex.ipynb)
- [all_rag_techniques_runnable_scripts/semantic_chunking.py](all_rag_techniques_runnable_scripts/semantic_chunking.py)
- [all_rag_techniques_runnable_scripts/simple_rag.py](all_rag_techniques_runnable_scripts/simple_rag.py)
- [helper_functions.py](helper_functions.py)

</details>



## Purpose and Scope

This document describes the implementation frameworks and shared infrastructure used across all RAG techniques in the repository. It covers the dual-framework strategy (LangChain and LlamaIndex), the universal FAISS vector storage layer, OpenAI API integration, and the `helper_functions.py` utility module. For specific technique implementations, see the respective technique pages (e.g., [Simple RAG](#2.1), [Fusion Retrieval](#5.1)). For evaluation infrastructure, see [Evaluation and Quality Assurance](#10).

## Dual-Framework Architecture Strategy

The repository implements most RAG techniques in both **LangChain** and **LlamaIndex** frameworks, allowing users to choose based on familiarity or specific capabilities. This parallel implementation strategy provides:

- **Framework Flexibility**: Choose LangChain for explicit chain composition or LlamaIndex for streamlined pipelines
- **Feature Comparison**: Evaluate which framework better suits specific use cases
- **Learning Paths**: Users familiar with one framework can explore equivalent implementations in the other

Despite different orchestration approaches, both frameworks converge on the same underlying infrastructure: FAISS for vector storage, OpenAI for embeddings and language models, and specialized libraries for domain-specific tasks.

**Sources**: High-level system architecture diagrams, [helper_functions.py:1-363]()

## LangChain Implementation Stack

### Core Components Architecture

```mermaid
graph TB
    subgraph "LangChain Pipeline"
        PyPDFLoader["PyPDFLoader<br/>(langchain.document_loaders)"]
        RecursiveCharacterTextSplitter["RecursiveCharacterTextSplitter<br/>(langchain.text_splitter)"]
        OpenAIEmbeddings["OpenAIEmbeddings<br/>(langchain_openai)"]
        FAISS_LC["FAISS<br/>(langchain.vectorstores)"]
        BaseRetriever["BaseRetriever<br/>(search_kwargs={'k': n})"]
        PromptTemplate["PromptTemplate<br/>(langchain)"]
        LCEL["LCEL Chain<br/>(prompt | llm.with_structured_output)"]
    end
    
    subgraph "Document Processing"
        PDF["PDF Document"] --> PyPDFLoader
        PyPDFLoader --> Documents["List[Document]"]
        Documents --> RecursiveCharacterTextSplitter
        RecursiveCharacterTextSplitter --> Chunks["List[Document]<br/>with metadata"]
    end
    
    subgraph "Embedding & Storage"
        Chunks --> replace_t_with_space["replace_t_with_space()<br/>helper_functions.py:18-31"]
        replace_t_with_space --> CleanedChunks["Cleaned Documents"]
        CleanedChunks --> OpenAIEmbeddings
        OpenAIEmbeddings --> FAISS_LC
    end
    
    subgraph "Retrieval & Generation"
        Query["User Query"] --> BaseRetriever
        FAISS_LC --> BaseRetriever
        BaseRetriever --> RetrievedDocs["List[Document]"]
        RetrievedDocs --> PromptTemplate
        PromptTemplate --> LCEL
        LCEL --> Response["Structured Output"]
    end
    
    style FAISS_LC fill:#f9f9f9,stroke:#333,stroke-width:2px
    style OpenAIEmbeddings fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources**: [helper_functions.py:1-77](), [all_rag_techniques_runnable_scripts/simple_rag.py:1-116]()

### Document Loading and Text Splitting

LangChain's document processing begins with specialized loaders and splitters:

| Component | Class | Configuration | Purpose |
|-----------|-------|---------------|---------|
| PDF Loader | `PyPDFLoader` | `path: str` | Extracts text from PDF documents page-by-page |
| Text Splitter | `RecursiveCharacterTextSplitter` | `chunk_size`, `chunk_overlap`, `length_function` | Splits documents into manageable chunks with configurable overlap |
| Semantic Splitter | `SemanticChunker` | `breakpoint_threshold_type`, `breakpoint_threshold_amount` | Splits based on semantic boundaries using embeddings |

The `encode_pdf()` function in [helper_functions.py:48-76]() encapsulates the standard LangChain pipeline:

1. Load PDF using `PyPDFLoader`
2. Split into chunks using `RecursiveCharacterTextSplitter`
3. Clean text using `replace_t_with_space()`
4. Generate embeddings using `OpenAIEmbeddings`
5. Create FAISS vector store

**Sources**: [helper_functions.py:48-76](), [all_rag_techniques_runnable_scripts/semantic_chunking.py:19-79]()

### Embeddings and Vector Stores

LangChain provides a unified interface for multiple embedding providers through the `get_langchain_embedding_provider()` function:

```mermaid
graph LR
    subgraph "Embedding Provider Selection"
        Function["get_langchain_embedding_provider()<br/>helper_functions.py:338-362"]
        OpenAI["OpenAIEmbeddings<br/>(langchain_openai)"]
        Cohere["CohereEmbeddings<br/>(langchain_cohere)"]
        Bedrock["BedrockEmbeddings<br/>(langchain_community.embeddings)"]
    end
    
    EmbeddingProvider["EmbeddingProvider enum<br/>OPENAI | COHERE | AMAZON_BEDROCK"]
    
    EmbeddingProvider --> Function
    Function --> OpenAI
    Function --> Cohere
    Function --> Bedrock
    
    OpenAI --> FAISS["FAISS.from_documents()"]
    Cohere --> FAISS
    Bedrock --> FAISS
    
    FAISS --> VectorStore["FAISS VectorStore"]
```

**Sources**: [helper_functions.py:324-362]()

### Chains and Structured Output

LangChain Expression Language (LCEL) enables composable chains with structured outputs using Pydantic models:

```python
# Example from helper_functions.py
class QuestionAnswerFromContext(BaseModel):
    answer_based_on_content: str = Field(
        description="Generates an answer to a query based on a given context."
    )

# Chain composition
chain = prompt_template | llm.with_structured_output(QuestionAnswerFromContext)
```

The `create_question_answer_from_context_chain()` function at [helper_functions.py:162-183]() demonstrates this pattern, used by techniques requiring structured LLM responses.

**Sources**: [helper_functions.py:152-206]()

### Retrievers and Search Strategies

LangChain retrievers are created from vector stores with configurable search parameters:

| Retriever Type | Configuration | Use Case |
|----------------|---------------|----------|
| Base Retriever | `search_kwargs={"k": n}` | Standard top-k similarity search |
| Compression Retriever | `LLMChainExtractor` | Extract relevant portions from retrieved documents |
| Custom Retriever | Subclass `BaseRetriever` | Implement specialized retrieval logic |

The `retrieve_context_per_question()` function at [helper_functions.py:129-149]() provides a standardized interface for retrieval across techniques.

**Sources**: [helper_functions.py:129-149](), [all_rag_techniques_runnable_scripts/simple_rag.py:42-62]()

## LlamaIndex Implementation Stack

### Pipeline Architecture

```mermaid
graph TB
    subgraph "LlamaIndex Pipeline"
        SimpleDirectoryReader["SimpleDirectoryReader<br/>(llama_index.core)"]
        SentenceSplitter["SentenceSplitter<br/>(llama_index.core.text_splitter)"]
        TransformComponent["TransformComponent<br/>Custom: TextCleaner"]
        IngestionPipeline["IngestionPipeline<br/>(llama_index.core.ingestion)"]
        FaissVectorStore["FaissVectorStore<br/>(llama_index.vector_stores.faiss)"]
        VectorStoreIndex["VectorStoreIndex<br/>(llama_index.core)"]
        Retriever["as_retriever()<br/>similarity_top_k"]
        QueryEngine["as_query_engine()<br/>similarity_top_k"]
    end
    
    subgraph "Document Processing"
        InputDir["input_dir='data/'<br/>required_exts=['.pdf']"] --> SimpleDirectoryReader
        SimpleDirectoryReader --> Documents["List[Document]"]
        Documents --> IngestionPipeline
    end
    
    subgraph "Transformation Pipeline"
        IngestionPipeline --> TextCleaner["TextCleaner.__call__()<br/>Replace tabs, newlines"]
        TextCleaner --> SentenceSplitter
        SentenceSplitter --> Nodes["List[BaseNode]"]
    end
    
    subgraph "Embedding & Indexing"
        Nodes --> OpenAIEmbedding["OpenAIEmbedding<br/>Settings.embed_model"]
        OpenAIEmbedding --> FaissVectorStore
        FaissVectorStore --> VectorStoreIndex
    end
    
    subgraph "Query Interface"
        VectorStoreIndex --> Retriever
        VectorStoreIndex --> QueryEngine
        Query["User Query"] --> Retriever
        Query --> QueryEngine
        Retriever --> NodeWithScore["List[NodeWithScore]"]
        QueryEngine --> ResponseWithSources["Response + source_nodes"]
    end
    
    style FaissVectorStore fill:#f9f9f9,stroke:#333,stroke-width:2px
    style IngestionPipeline fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources**: [all_rag_techniques/simple_rag_with_llamaindex.ipynb:1-458](), [all_rag_techniques/fusion_retrieval_with_llamaindex.ipynb:1-383]()

### Document Loading and Node Parsing

LlamaIndex uses `SimpleDirectoryReader` for flexible document loading:

```python
# From simple_rag_with_llamaindex.ipynb
reader = SimpleDirectoryReader(input_dir=path, required_exts=['.pdf'])
documents = reader.load_data()
```

Node parsing differs from LangChain's text splitting by using token-based chunking:

| Parser Type | Configuration | Token vs Character |
|-------------|---------------|-------------------|
| `SentenceSplitter` | `chunk_size=200, chunk_overlap=50` | Token-based (not character-based) |
| `SentenceWindowNodeParser` | `window_size=3` | Sentence-based with surrounding context |

**Important**: LlamaIndex's `chunk_size` parameter refers to **tokens**, while LangChain's refers to **characters**. This is documented in [all_rag_techniques/simple_rag_with_llamaindex.ipynb:125-129]().

**Sources**: [all_rag_techniques/simple_rag_with_llamaindex.ipynb:150-173]()

### IngestionPipeline and Custom Transformations

LlamaIndex's `IngestionPipeline` orchestrates document transformations:

```python
# Example TextCleaner transformation
class TextCleaner(TransformComponent):
    def __call__(self, nodes, **kwargs) -> List[BaseNode]:
        for node in nodes:
            node.text = node.text.replace('\t', ' ')
            node.text = node.text.replace(' \n', ' ')
        return nodes

# Pipeline configuration
pipeline = IngestionPipeline(
    transformations=[
        TextCleaner(),
        SentenceSplitter(chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP),
    ],
    vector_store=vector_store
)

nodes = pipeline.run(documents=documents)
```

This pattern appears in [all_rag_techniques/simple_rag_with_llamaindex.ipynb:206-253]() and [all_rag_techniques/fusion_retrieval_with_llamaindex.ipynb:176-216]().

**Sources**: [all_rag_techniques/simple_rag_with_llamaindex.ipynb:202-253]()

### Global Settings Configuration

LlamaIndex uses global `Settings` for LLM and embedding models:

```python
from llama_index.core import Settings
from llama_index.embeddings.openai import OpenAIEmbedding
from llama_index.llms.openai import OpenAI

Settings.llm = OpenAI(model="gpt-3.5-turbo", temperature=0.1)
Settings.embed_model = OpenAIEmbedding(
    model="text-embedding-3-small", 
    dimensions=512
)
```

This configuration is referenced throughout the pipeline without explicit passing, as seen in [all_rag_techniques/simple_rag_with_llamaindex.ipynb:123-138]().

**Sources**: [all_rag_techniques/simple_rag_with_llamaindex.ipynb:123-138](), [all_rag_techniques/fusion_retrieval_with_llamaindex.ipynb:106-109]()

### VectorStoreIndex and Query Engines

LlamaIndex provides two query interfaces:

| Interface | Method | Return Type | Use Case |
|-----------|--------|-------------|----------|
| Retriever | `index.as_retriever(similarity_top_k=k)` | `List[NodeWithScore]` | Retrieve chunks only |
| Query Engine | `index.as_query_engine(similarity_top_k=k)` | `Response` (with `response` and `source_nodes`) | Retrieve + Generate answer |

The Query Engine automatically integrates retrieval with generation, while retrievers provide raw nodes for custom processing.

**Sources**: [all_rag_techniques/simple_rag_with_llamaindex.ipynb:264-323]()

## Shared Infrastructure

### FAISS: Universal Vector Storage Layer

FAISS serves as the primary vector store across all techniques, regardless of framework:

```mermaid
graph TB
    subgraph "Framework Agnostic"
        FaissCore["faiss.IndexFlatL2(dimension)<br/>Core FAISS Index"]
    end
    
    subgraph "LangChain Wrapper"
        FAISS_LC["FAISS<br/>(langchain.vectorstores)"]
        from_documents_lc["FAISS.from_documents()<br/>chunks + embeddings"]
        as_retriever_lc["as_retriever()<br/>search_kwargs"]
    end
    
    subgraph "LlamaIndex Wrapper"
        FaissVectorStore_LI["FaissVectorStore<br/>(llama_index.vector_stores.faiss)"]
        IngestionPipeline_LI["IngestionPipeline<br/>vector_store parameter"]
        VectorStoreIndex_LI["VectorStoreIndex<br/>nodes parameter"]
    end
    
    FaissCore --> FAISS_LC
    FaissCore --> FaissVectorStore_LI
    
    FAISS_LC --> from_documents_lc
    from_documents_lc --> as_retriever_lc
    
    FaissVectorStore_LI --> IngestionPipeline_LI
    FaissVectorStore_LI --> VectorStoreIndex_LI
    
    subgraph "All Techniques"
        SimpleRAG["Simple RAG"]
        FusionRetrieval["Fusion Retrieval"]
        GraphRAG["Graph RAG"]
        RAPTOR["RAPTOR"]
        Others["40+ Techniques"]
    end
    
    as_retriever_lc --> SimpleRAG
    as_retriever_lc --> FusionRetrieval
    VectorStoreIndex_LI --> SimpleRAG
    VectorStoreIndex_LI --> FusionRetrieval
    
    as_retriever_lc --> GraphRAG
    as_retriever_lc --> RAPTOR
    as_retriever_lc --> Others
    
    style FaissCore fill:#f9f9f9,stroke:#333,stroke-width:3px
```

**FAISS Configuration Patterns**:

**LangChain**:
```python
# From helper_functions.py:48-76
embeddings = OpenAIEmbeddings()
vectorstore = FAISS.from_documents(cleaned_texts, embeddings)
retriever = vectorstore.as_retriever(search_kwargs={"k": 2})
```

**LlamaIndex**:
```python
# From simple_rag_with_llamaindex.ipynb:184-191
faiss_index = faiss.IndexFlatL2(EMBED_DIMENSION)
vector_store = FaissVectorStore(faiss_index=faiss_index)
# Used in IngestionPipeline
pipeline = IngestionPipeline(transformations=[...], vector_store=vector_store)
```

**Sources**: [helper_functions.py:48-76](), [all_rag_techniques/simple_rag_with_llamaindex.ipynb:184-191]()

### OpenAI API Integration

OpenAI serves as the primary provider for both embeddings and language models:

| API | Model | Purpose | Configuration |
|-----|-------|---------|---------------|
| Embeddings | `text-embedding-ada-002` | Default embedding model | Legacy, 1536 dimensions |
| Embeddings | `text-embedding-3-small` | Efficient embeddings | 512 dimensions (configurable) |
| LLM | `gpt-4o` | Generation and evaluation | Temperature configurable |
| LLM | `gpt-4o-mini` | Cost-efficient operations | Used for evaluation judges |
| LLM | `gpt-3.5-turbo` | Fast generation | LlamaIndex default |

**API Key Configuration**:
```python
# From multiple sources
load_dotenv()
os.environ["OPENAI_API_KEY"] = os.getenv('OPENAI_API_KEY')
```

**Sources**: [all_rag_techniques/simple_rag_with_llamaindex.ipynb:131-138](), [all_rag_techniques_runnable_scripts/simple_rag.py:14-15]()

### Alternative Embedding Providers

The `EmbeddingProvider` enum in [helper_functions.py:324-328]() supports multiple providers:

| Provider | Implementation | Model Configuration |
|----------|----------------|---------------------|
| OpenAI | `OpenAIEmbeddings()` | Default: `text-embedding-ada-002` |
| Cohere | `CohereEmbeddings()` | API key from environment |
| Amazon Bedrock | `BedrockEmbeddings(model_id)` | Default: `amazon.titan-embed-text-v2:0` |

The `get_langchain_embedding_provider()` function at [helper_functions.py:338-362]() provides a factory pattern for vendor flexibility.

**Sources**: [helper_functions.py:324-362]()

## Helper Functions Module

### Core Utility Functions

The `helper_functions.py` module provides reusable utilities across all techniques:

```mermaid
graph TB
    subgraph "Document Processing"
        encode_pdf["encode_pdf()<br/>lines 48-76"]
        encode_from_string["encode_from_string()<br/>lines 79-126"]
        read_pdf_to_string["read_pdf_to_string()<br/>lines 223-245"]
        replace_t_with_space["replace_t_with_space()<br/>lines 18-31"]
    end
    
    subgraph "Retrieval"
        retrieve_context["retrieve_context_per_question()<br/>lines 129-149"]
        bm25_retrieval["bm25_retrieval()<br/>lines 248-273"]
    end
    
    subgraph "Generation"
        create_qa_chain["create_question_answer_from_context_chain()<br/>lines 162-183"]
        answer_question["answer_question_from_context()<br/>lines 186-205"]
    end
    
    subgraph "Utilities"
        text_wrap["text_wrap()<br/>lines 34-45"]
        show_context["show_context()<br/>lines 208-220"]
    end
    
    subgraph "Async & Rate Limiting"
        exponential_backoff["exponential_backoff()<br/>lines 276-291"]
        retry_with_backoff["retry_with_exponential_backoff()<br/>lines 294-321"]
    end
    
    subgraph "Provider Configuration"
        EmbeddingProvider["EmbeddingProvider enum<br/>lines 325-328"]
        ModelProvider["ModelProvider enum<br/>lines 331-335"]
        get_embedding_provider["get_langchain_embedding_provider()<br/>lines 338-362"]
    end
    
    encode_pdf --> replace_t_with_space
    encode_from_string --> replace_t_with_space
    retrieve_context --> show_context
    
    style encode_pdf fill:#f9f9f9,stroke:#333,stroke-width:2px
    style retrieve_context fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources**: [helper_functions.py:1-363]()

### PDF Encoding Functions

Two primary functions handle document encoding:

**`encode_pdf(path, chunk_size, chunk_overlap)`** - [helper_functions.py:48-76]()
- Loads PDF using `PyPDFLoader`
- Splits with `RecursiveCharacterTextSplitter`
- Cleans text with `replace_t_with_space()`
- Returns FAISS vector store

**`encode_from_string(content, chunk_size, chunk_overlap)`** - [helper_functions.py:79-126]()
- Encodes string content directly
- Includes comprehensive error handling
- Assigns `relevance_score=1.0` metadata to chunks
- Returns FAISS vector store

**Usage Pattern**:
```python
# From simple_rag.py:37
vector_store = encode_pdf(path, chunk_size=1000, chunk_overlap=200)
retriever = vector_store.as_retriever(search_kwargs={"k": 2})
```

**Sources**: [helper_functions.py:48-126](), [all_rag_techniques_runnable_scripts/simple_rag.py:36-42]()

### Context Retrieval and Display

**`retrieve_context_per_question(question, chunks_query_retriever)`** - [helper_functions.py:129-149]()
- Retrieves relevant documents using retriever
- Returns list of document page contents
- Used across all technique implementations

**`show_context(context)`** - [helper_functions.py:208-220]()
- Displays retrieved contexts with numbering
- Standard output format for testing

**Sources**: [helper_functions.py:129-149](), [helper_functions.py:208-220]()

### BM25 Retrieval

**`bm25_retrieval(bm25, cleaned_texts, query, k)`** - [helper_functions.py:248-273]()
- Performs BM25 keyword-based retrieval
- Tokenizes query by splitting on spaces
- Returns top-k text chunks by BM25 score
- Used in Fusion Retrieval technique

**Sources**: [helper_functions.py:248-273]()

### Structured Output Generation

**`QuestionAnswerFromContext`** - [helper_functions.py:152-159]()
- Pydantic model for structured LLM output
- Ensures consistent answer format

**`create_question_answer_from_context_chain(llm)`** - [helper_functions.py:162-183]()
- Creates LCEL chain with structured output
- Uses prompt template for context-based QA
- Returns chain ready for invocation

**`answer_question_from_context(question, context, chain)`** - [helper_functions.py:186-205]()
- Invokes QA chain with question and context
- Returns dictionary with answer, context, and question

**Sources**: [helper_functions.py:152-205]()

### Rate Limiting and Async Utilities

**`exponential_backoff(attempt)`** - [helper_functions.py:276-291]()
- Implements exponential backoff with jitter
- Formula: `wait_time = (2^attempt) + random(0, 1)`
- Asynchronous sleep for retry operations

**`retry_with_exponential_backoff(coroutine, max_retries)`** - [helper_functions.py:294-321]()
- Retries coroutine on `RateLimitError`
- Configurable maximum retry attempts (default: 5)
- Used in async embedding operations

**Sources**: [helper_functions.py:276-321]()

### Text Cleaning Utilities

**`replace_t_with_space(list_of_documents)`** - [helper_functions.py:18-31]()
- Replaces tab characters with spaces
- In-place modification of document `page_content`
- Essential preprocessing step before embedding

**`text_wrap(text, width)`** - [helper_functions.py:34-45]()
- Wraps text to specified width (default: 120)
- Uses `textwrap.fill()` for console output

**Sources**: [helper_functions.py:18-45]()

## Framework Selection Guide

### Decision Matrix

| Criterion | LangChain | LlamaIndex | Recommendation |
|-----------|-----------|------------|----------------|
| **Explicit Control** | High - Manual chain composition | Medium - Pipeline abstraction | LangChain for custom logic |
| **Quick Prototyping** | Medium | High - Built-in patterns | LlamaIndex for rapid development |
| **Production Deployment** | High - Flexible | High - Streamlined | Both suitable |
| **Evaluation Built-in** | No - External tools | Yes - Faithfulness, Relevancy | LlamaIndex for integrated eval |
| **Community Ecosystem** | Larger (40.79 importance) | Growing (27.88 importance) | LangChain for more resources |
| **Learning Curve** | Steeper | Gentler | LlamaIndex for beginners |

### Common Patterns by Framework

**LangChain Strengths**:
- Custom retriever implementations
- Complex chain composition with LCEL
- Fine-grained control over each pipeline stage
- Extensive integration ecosystem

**LlamaIndex Strengths**:
- Streamlined ingestion pipelines
- Built-in query engines (retrieval + generation)
- Integrated evaluation metrics
- Node-based architecture for hierarchical structures

### Implementation Consistency

Both frameworks ultimately produce similar results through different orchestration:

```mermaid
graph LR
    subgraph "Input"
        Query["User Query"]
        PDFDoc["PDF Document"]
    end
    
    subgraph "LangChain Path"
        LC_Load["PyPDFLoader"]
        LC_Split["RecursiveCharacterTextSplitter"]
        LC_Embed["OpenAIEmbeddings"]
        LC_FAISS["FAISS"]
        LC_Ret["as_retriever()"]
    end
    
    subgraph "LlamaIndex Path"
        LI_Load["SimpleDirectoryReader"]
        LI_Split["SentenceSplitter"]
        LI_Pipe["IngestionPipeline"]
        LI_FAISS["FaissVectorStore"]
        LI_Index["VectorStoreIndex"]
        LI_Ret["as_retriever()"]
    end
    
    subgraph "Common Infrastructure"
        FAISS_Core["FAISS IndexFlatL2"]
        OpenAI_API["OpenAI API"]
    end
    
    subgraph "Output"
        Results["Retrieved Context"]
    end
    
    PDFDoc --> LC_Load
    PDFDoc --> LI_Load
    
    LC_Load --> LC_Split
    LC_Split --> LC_Embed
    LC_Embed --> LC_FAISS
    LC_FAISS --> LC_Ret
    
    LI_Load --> LI_Split
    LI_Split --> LI_Pipe
    LI_Pipe --> LI_FAISS
    LI_FAISS --> LI_Index
    LI_Index --> LI_Ret
    
    LC_FAISS --> FAISS_Core
    LI_FAISS --> FAISS_Core
    LC_Embed --> OpenAI_API
    LI_Pipe --> OpenAI_API
    
    Query --> LC_Ret
    Query --> LI_Ret
    LC_Ret --> Results
    LI_Ret --> Results
    
    style FAISS_Core fill:#f9f9f9,stroke:#333,stroke-width:2px
    style OpenAI_API fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources**: All referenced implementation files

### Practical Examples

**Simple RAG in LangChain** - [all_rag_techniques_runnable_scripts/simple_rag.py:18-62]()
```python
class SimpleRAG:
    def __init__(self, path, chunk_size=1000, chunk_overlap=200, n_retrieved=2):
        self.vector_store = encode_pdf(path, chunk_size, chunk_overlap)
        self.chunks_query_retriever = self.vector_store.as_retriever(
            search_kwargs={"k": n_retrieved}
        )
```

**Simple RAG in LlamaIndex** - [all_rag_techniques/simple_rag_with_llamaindex.ipynb:229-270]()
```python
pipeline = IngestionPipeline(
    transformations=[TextCleaner(), text_splitter],
    vector_store=vector_store
)
nodes = pipeline.run(documents=documents)
vector_store_index = VectorStoreIndex(nodes)
retriever = vector_store_index.as_retriever(similarity_top_k=2)
```

Both approaches produce equivalent retrieval results while offering different developer experiences.

**Sources**: [all_rag_techniques_runnable_scripts/simple_rag.py:18-62](), [all_rag_techniques/simple_rag_with_llamaindex.ipynb:229-270]()

---

# Page: Foundational RAG Techniques

# Foundational RAG Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [all_rag_techniques/choose_chunk_size.ipynb](all_rag_techniques/choose_chunk_size.ipynb)
- [all_rag_techniques/retrieval_with_feedback_loop.ipynb](all_rag_techniques/retrieval_with_feedback_loop.ipynb)
- [all_rag_techniques/simple_rag.ipynb](all_rag_techniques/simple_rag.ipynb)
- [images/subscribe-button.svg](images/subscribe-button.svg)

</details>



## Purpose and Scope

This document covers the basic RAG implementations that form the foundation for more advanced techniques in the repository. These foundational approaches include Simple RAG for standard document retrieval and Dartboard RAG for diversity-optimized retrieval. 

For advanced retrieval strategies using multiple search methods, see [Advanced Retrieval Techniques](#5). For graph-based approaches that leverage knowledge structures, see [Graph-Based RAG Architectures](#6). For evaluation methodologies, see [Evaluation and Quality Assurance](#9).

## Core Architecture Components

The foundational RAG techniques in this repository share common architectural patterns built on LangChain framework components. Both Simple RAG and Dartboard RAG utilize identical document processing pipelines but differ in their retrieval strategies.

### Document Processing Pipeline

```mermaid
graph TB
    PDF["PDF Document"] --> PyPDFLoader["PyPDFLoader"]
    PyPDFLoader --> RecursiveCharacterTextSplitter["RecursiveCharacterTextSplitter<br/>chunk_size=1000<br/>chunk_overlap=200"]
    RecursiveCharacterTextSplitter --> replace_t_with_space["replace_t_with_space()"]
    replace_t_with_space --> OpenAIEmbeddings["OpenAI Embeddings"]
    OpenAIEmbeddings --> FAISS["FAISS Vector Store"]
    
    FAISS --> SimpleRetriever["Simple RAG<br/>as_retriever(k=2)"]
    FAISS --> DartboardRetriever["Dartboard RAG<br/>get_context_with_dartboard()"]
```

Both implementations use the `encode_pdf()` function which encapsulates the entire document processing workflow from PDF loading through vector store creation.

**Sources:** [all_rag_techniques/simple_rag.ipynb:181-212](), [all_rag_techniques/dartboard.ipynb:184-216]()

### Simple RAG Implementation

Simple RAG represents the baseline approach using standard top-k similarity search. The implementation creates a FAISS vector store and retrieves the most similar chunks based on cosine similarity.

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| Document Loader | `PyPDFLoader` | Extract text from PDF files |
| Text Splitter | `RecursiveCharacterTextSplitter` | Chunk documents with overlap |
| Embeddings | `OpenAIEmbeddings` | Convert text to dense vectors |
| Vector Store | `FAISS` | Efficient similarity search |
| Retriever | `as_retriever(search_kwargs={"k": 2})` | Top-k document retrieval |

The retrieval process uses the standard LangChain retriever pattern:

```python
chunks_query_retriever = chunks_vector_store.as_retriever(search_kwargs={"k": 2})
context = retrieve_context_per_question(test_query, chunks_query_retriever)
```

**Sources:** [all_rag_techniques/simple_rag.ipynb:237](), [all_rag_techniques/simple_rag.ipynb:301-303]()

### Dartboard RAG Implementation

Dartboard RAG addresses redundancy issues in dense knowledge bases by optimizing for both relevance and diversity. The implementation uses a greedy selection algorithm that prevents multiple similar documents from being retrieved.

#### Core Algorithm: Greedy Dartboard Search

The `greedy_dartsearch()` function implements the core algorithm with configurable parameters:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `DIVERSITY_WEIGHT` | 1.0 | Controls importance of document diversity |
| `RELEVANCE_WEIGHT` | 1.0 | Controls importance of query relevance |
| `SIGMA` | 0.1 | Smoothing parameter for probability conversion |

```mermaid
graph TB
    Query["Query"] --> QueryEmbedding["Query Embedding"]
    QueryEmbedding --> CandidateRetrieval["Candidate Retrieval<br/>k * oversampling_factor"]
    
    CandidateRetrieval --> DistanceMatrix["Distance Matrix Calculation<br/>1 - cosine_similarity"]
    DistanceMatrix --> GreedySearch["greedy_dartsearch()"]
    
    GreedySearch --> FirstDoc["Select Most Relevant Document"]
    FirstDoc --> IterativeSelection["Iterative Selection Loop"]
    IterativeSelection --> CombinedScore["Combined Score<br/>diversity_weight * diversity +<br/>relevance_weight * relevance"]
    CombinedScore --> NextBest["Select Next Best Document"]
    NextBest --> IterativeSelection
    
    IterativeSelection --> FinalResults["Final Document Set"]
```

The algorithm starts by selecting the most relevant document, then iteratively chooses additional documents by balancing relevance to the query with diversity from already selected documents.

**Sources:** [all_rag_techniques/dartboard.ipynb:418-421](), [all_rag_techniques/dartboard.ipynb:423-484]()

#### Dartboard Retrieval Workflow

The `get_context_with_dartboard()` function orchestrates the complete retrieval process:

1. **Query Embedding**: Convert query to vector representation
2. **Candidate Retrieval**: Retrieve `num_results * oversampling_factor` candidates
3. **Distance Calculation**: Compute query-document and document-document distances
4. **Dartboard Selection**: Apply greedy algorithm to select final documents

```python
def get_context_with_dartboard(query: str, num_results: int = 5, oversampling_factor: int = 3):
    # Embed query and retrieve initial candidates
    query_embedding = chunks_vector_store.embedding_function.embed_documents([query])
    _, candidate_indices = chunks_vector_store.index.search(np.array(query_embedding), k=num_results * oversampling_factor)
    
    # Calculate distance matrices using 1 - cosine_similarity
    document_distances = 1 - np.dot(candidate_vectors, candidate_vectors.T)
    query_distances = 1 - np.dot(query_embedding, candidate_vectors.T)
    
    # Apply dartboard selection
    selected_texts, selection_scores = greedy_dartsearch(query_distances, document_distances, candidate_texts, num_results)
```

**Sources:** [all_rag_techniques/dartboard.ipynb:508-557]()

## Simple RAG vs Dartboard RAG Comparison

The key difference between approaches becomes apparent in dense knowledge bases where documents contain overlapping information.

### Problem Demonstration

In dense datasets (simulated by loading documents multiple times), Simple RAG retrieves redundant chunks:

```mermaid
graph LR
    Query["What is the main cause of climate change?"] --> SimpleRAG["Simple RAG<br/>Top-k Retrieval"]
    SimpleRAG --> Context1["Context 1: Greenhouse gases..."]
    SimpleRAG --> Context2["Context 2: Greenhouse gases... (identical)"]
    SimpleRAG --> Context3["Context 3: Greenhouse gases... (identical)"]
    
    Query --> DartboardRAG["Dartboard RAG<br/>Relevance + Diversity"]
    DartboardRAG --> DiverseContext1["Context 1: Greenhouse gases..."]
    DartboardRAG --> DiverseContext2["Context 2: Modern observations..."]
    DartboardRAG --> DiverseContext3["Context 3: Different relevant content..."]
```

### Performance Characteristics

| Aspect | Simple RAG | Dartboard RAG |
|--------|------------|---------------|
| **Retrieval Strategy** | Top-k similarity | Relevance + diversity optimization |
| **Redundancy Handling** | None | Explicit diversity scoring |
| **Computation** | O(n log k) | O(k² * candidates) |
| **Use Case** | Clean, diverse datasets | Dense, overlapping content |
| **Implementation** | `as_retriever()` | `greedy_dartsearch()` |

**Sources:** [all_rag_techniques/simple_rag.ipynb:301-303](), [all_rag_techniques/dartboard.ipynb:570-632]()

## Code Entity Architecture

### Simple RAG Code Flow

```mermaid
graph TB
    encode_pdf["encode_pdf()<br/>all_rag_techniques/simple_rag.ipynb:181-212"] --> chunks_vector_store["chunks_vector_store<br/>FAISS VectorStore"]
    chunks_vector_store --> as_retriever["as_retriever()<br/>search_kwargs={'k': 2}"]
    as_retriever --> retrieve_context_per_question["retrieve_context_per_question()<br/>helper_functions"]
    retrieve_context_per_question --> show_context["show_context()<br/>helper_functions"]
    
    PyPDFLoader --> RecursiveCharacterTextSplitter
    RecursiveCharacterTextSplitter --> replace_t_with_space["replace_t_with_space()<br/>helper_functions"]
    replace_t_with_space --> get_langchain_embedding_provider["get_langchain_embedding_provider()<br/>EmbeddingProvider.OPENAI"]
    get_langchain_embedding_provider --> FAISS_from_documents["FAISS.from_documents()"]
```

### Dartboard RAG Code Flow

```mermaid
graph TB
    encode_pdf_dartboard["encode_pdf()<br/>all_rag_techniques/dartboard.ipynb:184-216"] --> chunks_vector_store_dartboard["chunks_vector_store<br/>FAISS VectorStore * 5"]
    chunks_vector_store_dartboard --> get_context_with_dartboard["get_context_with_dartboard()<br/>all_rag_techniques/dartboard.ipynb:508-557"]
    
    get_context_with_dartboard --> embedding_function["embedding_function.embed_documents()"]
    get_context_with_dartboard --> index_search["index.search()<br/>k=num_results * oversampling_factor"]
    get_context_with_dartboard --> reconstruct_batch["index.reconstruct_batch()"]
    
    index_search --> distance_calculation["Distance Matrices<br/>1 - cosine_similarity"]
    distance_calculation --> greedy_dartsearch["greedy_dartsearch()<br/>all_rag_techniques/dartboard.ipynb:423-484"]
    
    greedy_dartsearch --> lognorm["lognorm()<br/>all_rag_techniques/dartboard.ipynb:378-384"]
    greedy_dartsearch --> logsumexp["scipy.special.logsumexp"]
    greedy_dartsearch --> argmax["np.argmax()"]
```

The Dartboard implementation leverages direct FAISS index operations (`index.search()`, `index.reconstruct_batch()`) rather than the LangChain retriever abstraction to access raw vectors for distance calculations.

**Sources:** [all_rag_techniques/simple_rag.ipynb:237](), [all_rag_techniques/dartboard.ipynb:532-541](), [all_rag_techniques/dartboard.ipynb:423-484]()

## Implementation Considerations

### When to Use Simple RAG
- Clean datasets with minimal content overlap
- Fast prototyping and baseline establishment
- Scenarios where retrieval speed is critical
- Standard question-answering applications

### When to Use Dartboard RAG
- Dense knowledge bases with redundant content
- Applications requiring comprehensive information coverage
- Scenarios where diversity improves answer quality
- Large document collections with overlapping themes

Both implementations support the same evaluation framework through the `evaluate_rag()` function and can be configured with different embedding providers via `get_langchain_embedding_provider()`.

**Sources:** [all_rag_techniques/simple_rag.ipynb:320](), [all_rag_techniques/dartboard.ipynb:210-211]()

---

# Page: Simple RAG Implementation

# Simple RAG Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_rag_techniques/choose_chunk_size.ipynb](all_rag_techniques/choose_chunk_size.ipynb)
- [all_rag_techniques/fusion_retrieval_with_llamaindex.ipynb](all_rag_techniques/fusion_retrieval_with_llamaindex.ipynb)
- [all_rag_techniques/retrieval_with_feedback_loop.ipynb](all_rag_techniques/retrieval_with_feedback_loop.ipynb)
- [all_rag_techniques/simple_rag.ipynb](all_rag_techniques/simple_rag.ipynb)
- [all_rag_techniques/simple_rag_with_llamaindex.ipynb](all_rag_techniques/simple_rag_with_llamaindex.ipynb)
- [all_rag_techniques_runnable_scripts/semantic_chunking.py](all_rag_techniques_runnable_scripts/semantic_chunking.py)
- [all_rag_techniques_runnable_scripts/simple_rag.py](all_rag_techniques_runnable_scripts/simple_rag.py)
- [helper_functions.py](helper_functions.py)

</details>



## Purpose and Scope

This document describes the foundational Retrieval-Augmented Generation (RAG) implementation that serves as the baseline for all advanced techniques in the repository. The Simple RAG system demonstrates the core pipeline: PDF document loading, text chunking, vector embedding, FAISS indexing, and similarity-based retrieval. This implementation is provided in both **LangChain** and **LlamaIndex** frameworks, allowing users to choose based on their preferred ecosystem.

For information about optimizing chunk sizes for this implementation, see [Chunk Size Optimization](#2.2). For alternative chunking strategies beyond fixed-size splitting, see [Chunking Strategies](#2.3). For systems that improve upon basic retrieval through user feedback, see [Retrieval with Feedback Loops](#6.1).

## Architecture Overview

The Simple RAG system follows a linear pipeline from document ingestion to query retrieval:

```mermaid
graph TB
    PDF["PDF Document<br/>(Understanding_Climate_Change.pdf)"]
    Loader["Document Loader<br/>LangChain: PyPDFLoader<br/>LlamaIndex: SimpleDirectoryReader"]
    Splitter["Text Splitter<br/>LangChain: RecursiveCharacterTextSplitter<br/>LlamaIndex: SentenceSplitter"]
    Cleaner["Text Cleaning<br/>replace_t_with_space()<br/>or TextCleaner"]
    Embeddings["Embedding Provider<br/>OpenAIEmbeddings<br/>text-embedding-ada-002"]
    FAISS["FAISS Vector Store<br/>IndexFlatL2"]
    Retriever["Retriever<br/>as_retriever(k=2)"]
    Query["User Query"]
    Context["Retrieved Context<br/>List of Documents"]
    
    PDF --> Loader
    Loader --> Splitter
    Splitter --> Cleaner
    Cleaner --> Embeddings
    Embeddings --> FAISS
    FAISS --> Retriever
    Query --> Retriever
    Retriever --> Context
```

Sources: [all_rag_techniques/simple_rag.ipynb:1-562](), [all_rag_techniques/simple_rag_with_llamaindex.ipynb:1-458]()

## LangChain Implementation

### Core Function: encode_pdf

The LangChain implementation centers around the `encode_pdf` function, which encapsulates the entire document processing pipeline:

```mermaid
graph LR
    encode_pdf["encode_pdf(path, chunk_size, chunk_overlap)"]
    PyPDFLoader["PyPDFLoader.load()"]
    RecursiveCharacterTextSplitter["RecursiveCharacterTextSplitter<br/>chunk_size=1000<br/>chunk_overlap=200"]
    replace_t_with_space["replace_t_with_space(texts)"]
    get_provider["get_langchain_embedding_provider<br/>(EmbeddingProvider.OPENAI)"]
    FAISS_from_docs["FAISS.from_documents<br/>(cleaned_texts, embeddings)"]
    vectorstore["FAISS VectorStore"]
    
    encode_pdf --> PyPDFLoader
    PyPDFLoader --> RecursiveCharacterTextSplitter
    RecursiveCharacterTextSplitter --> replace_t_with_space
    replace_t_with_space --> get_provider
    get_provider --> FAISS_from_docs
    FAISS_from_docs --> vectorstore
```

**Key Implementation Details:**

| Component | Implementation | Location |
|-----------|----------------|----------|
| PDF Loading | `PyPDFLoader(path)` | [all_rag_techniques/simple_rag.ipynb:301]() |
| Text Splitting | `RecursiveCharacterTextSplitter(chunk_size, chunk_overlap, length_function=len)` | [all_rag_techniques/simple_rag.ipynb:305-307]() |
| Text Cleaning | `replace_t_with_space(texts)` | [helper_functions.py:18-31]() |
| Embeddings | `get_langchain_embedding_provider(EmbeddingProvider.OPENAI)` | [helper_functions.py:338-362]() |
| Vector Store | `FAISS.from_documents(cleaned_texts, embeddings)` | [all_rag_techniques/simple_rag.ipynb:316]() |
| Retriever | `vectorstore.as_retriever(search_kwargs={"k": 2})` | [all_rag_techniques/simple_rag.ipynb:349]() |

The function signature is defined in both the notebook and helper module:

```python
def encode_pdf(path, chunk_size=1000, chunk_overlap=200):
    """
    Encodes a PDF book into a vector store using OpenAI embeddings.
    
    Returns:
        A FAISS vector store containing the encoded book content.
    """
```

Sources: [all_rag_techniques/simple_rag.ipynb:287-319](), [helper_functions.py:48-76]()

### Retrieval Process

The retrieval process uses two key helper functions:

```mermaid
graph TB
    Query["User Query String"]
    retrieve_context["retrieve_context_per_question<br/>(question, chunks_query_retriever)"]
    get_relevant["retriever.get_relevant_documents<br/>(question)"]
    docs["List[Document]<br/>with page_content"]
    context["List[str]<br/>context chunks"]
    show_context["show_context(context)"]
    display["Console Output:<br/>Context 1, Context 2, ..."]
    
    Query --> retrieve_context
    retrieve_context --> get_relevant
    get_relevant --> docs
    docs --> context
    context --> show_context
    show_context --> display
```

The `retrieve_context_per_question` function extracts page content from retrieved documents:

- **Input**: Query string, retriever instance
- **Process**: Calls `retriever.get_relevant_documents(question)` 
- **Output**: List of page content strings

The `show_context` function formats output for inspection:

- **Input**: List of context strings
- **Process**: Enumerates and prints each context
- **Output**: Formatted console display

Sources: [helper_functions.py:129-149](), [helper_functions.py:208-220](), [all_rag_techniques/simple_rag.ipynb:421-424]()

### Production Script

The production-ready implementation is provided in `SimpleRAG` class:

```mermaid
classDiagram
    class SimpleRAG {
        +vector_store: FAISS
        +chunks_query_retriever: VectorStoreRetriever
        +time_records: dict
        +__init__(path, chunk_size, chunk_overlap, n_retrieved)
        +run(query) tuple
    }
    
    class encode_pdf {
        <<function>>
        +encode_pdf(path, chunk_size, chunk_overlap) FAISS
    }
    
    class retrieve_context_per_question {
        <<function>>
        +retrieve_context_per_question(query, retriever) List~str~
    }
    
    class show_context {
        <<function>>
        +show_context(context) None
    }
    
    SimpleRAG ..> encode_pdf : uses
    SimpleRAG ..> retrieve_context_per_question : uses
    SimpleRAG ..> show_context : uses
```

**Constructor Parameters:**
- `path`: Path to PDF file
- `chunk_size`: Default 1000 characters
- `chunk_overlap`: Default 200 characters
- `n_retrieved`: Number of chunks to retrieve (default 2)

**Methods:**
- `__init__`: Calls `encode_pdf()` and creates retriever
- `run(query)`: Executes retrieval and displays results

Sources: [all_rag_techniques_runnable_scripts/simple_rag.py:18-62]()

## LlamaIndex Implementation

### Pipeline Architecture

The LlamaIndex implementation uses an `IngestionPipeline` with custom transformations:

```mermaid
graph TB
    SimpleDirectoryReader["SimpleDirectoryReader<br/>(input_dir, required_exts=['.pdf'])"]
    load_data["reader.load_data()"]
    Documents["List[Document]"]
    
    subgraph IngestionPipeline["IngestionPipeline"]
        TextCleaner["TextCleaner()<br/>TransformComponent"]
        SentenceSplitter["SentenceSplitter<br/>chunk_size=200 tokens<br/>chunk_overlap=50 tokens"]
    end
    
    FaissVectorStore["FaissVectorStore<br/>(faiss_index)"]
    pipeline_run["pipeline.run(documents)"]
    Nodes["List[BaseNode]"]
    VectorStoreIndex["VectorStoreIndex(nodes)"]
    Retriever["index.as_retriever<br/>(similarity_top_k=2)"]
    
    SimpleDirectoryReader --> load_data
    load_data --> Documents
    Documents --> IngestionPipeline
    IngestionPipeline --> FaissVectorStore
    FaissVectorStore --> pipeline_run
    pipeline_run --> Nodes
    Nodes --> VectorStoreIndex
    VectorStoreIndex --> Retriever
```

**Key Differences from LangChain:**

| Aspect | LangChain | LlamaIndex |
|--------|-----------|------------|
| Chunking Unit | Characters | Tokens |
| Default Chunk Size | 1000 characters | 200 tokens |
| Default Overlap | 200 characters | 50 tokens |
| Document Type | `Document` objects | `BaseNode` objects |
| Pipeline | Functional composition | `IngestionPipeline` |
| Cleaning | Function call | `TransformComponent` |

Sources: [all_rag_techniques/simple_rag_with_llamaindex.ipynb:103-253]()

### Custom TextCleaner Component

The `TextCleaner` transformation implements the `TransformComponent` interface:

```python
class TextCleaner(TransformComponent):
    """
    Transformation to be used within the ingestion pipeline.
    Cleans clutters from texts.
    """
    def __call__(self, nodes, **kwargs) -> List[BaseNode]:
        for node in nodes:
            node.text = node.text.replace('\t', ' ')  # Replace tabs with spaces
            node.text = node.text.replace(' \n', ' ') # Replace paragraph separator
        return nodes
```

This is functionally equivalent to LangChain's `replace_t_with_space()` but conforms to LlamaIndex's transformation API.

Sources: [all_rag_techniques/simple_rag_with_llamaindex.ipynb:206-218]()

### Global Settings Configuration

LlamaIndex uses global `Settings` for LLM and embedding configuration:

```python
from llama_index.core import Settings
from llama_index.embeddings.openai import OpenAIEmbedding

EMBED_DIMENSION = 512

Settings.embed_model = OpenAIEmbedding(
    model="text-embedding-3-small", 
    dimensions=EMBED_DIMENSION
)
```

This differs from LangChain's explicit provider instantiation pattern.

Sources: [all_rag_techniques/simple_rag_with_llamaindex.ipynb:123-139]()

## Key Components Comparison

### Document Loading

**LangChain Approach:**
```python
from langchain.document_loaders import PyPDFLoader

loader = PyPDFLoader(path)
documents = loader.load()  # Returns List[Document]
```

**LlamaIndex Approach:**
```python
from llama_index.core import SimpleDirectoryReader

reader = SimpleDirectoryReader(input_dir=path, required_exts=['.pdf'])
documents = reader.load_data()  # Returns List[Document]
```

Sources: [all_rag_techniques/simple_rag.ipynb:301-302](), [all_rag_techniques/simple_rag_with_llamaindex.ipynb:169-172]()

### Text Splitting Strategy

```mermaid
graph LR
    subgraph LangChain["LangChain: RecursiveCharacterTextSplitter"]
        LC_Input["Document Text"]
        LC_Split["Split by characters:<br/>chunk_size=1000<br/>chunk_overlap=200"]
        LC_Output["List[Document]<br/>~1000 chars each"]
        
        LC_Input --> LC_Split
        LC_Split --> LC_Output
    end
    
    subgraph LlamaIndex["LlamaIndex: SentenceSplitter"]
        LI_Input["Document Text"]
        LI_Split["Split by tokens:<br/>chunk_size=200<br/>chunk_overlap=50"]
        LI_Output["List[BaseNode]<br/>~200 tokens each"]
        
        LI_Input --> LI_Split
        LI_Split --> LI_Output
    end
```

The token-based approach in LlamaIndex better aligns with LLM context windows and embedding model limits, while LangChain's character-based approach is simpler to reason about and debug.

Sources: [all_rag_techniques/simple_rag.ipynb:305-307](), [all_rag_techniques/simple_rag_with_llamaindex.ipynb:123-139]()

### FAISS Vector Store Creation

**LangChain:**
```python
from langchain.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings

embeddings = OpenAIEmbeddings()
vectorstore = FAISS.from_documents(cleaned_texts, embeddings)
```

**LlamaIndex:**
```python
from llama_index.vector_stores.faiss import FaissVectorStore
import faiss

faiss_index = faiss.IndexFlatL2(EMBED_DIMENSION)
vector_store = FaissVectorStore(faiss_index=faiss_index)
# Used within IngestionPipeline
```

LangChain's `FAISS.from_documents()` is a convenience method that handles index creation internally, while LlamaIndex requires explicit FAISS index instantiation.

Sources: [all_rag_techniques/simple_rag.ipynb:312-316](), [all_rag_techniques/simple_rag_with_llamaindex.ipynb:188-191]()

## Pipeline Flow Diagram

The following diagram maps the complete data flow from file to retrieved context, annotated with code entities:

```mermaid
flowchart TD
    File["Understanding_Climate_Change.pdf"]
    
    subgraph Loading["Document Loading"]
        LC_Load["PyPDFLoader(path).load()"]
        LI_Load["SimpleDirectoryReader.load_data()"]
    end
    
    subgraph Splitting["Text Chunking"]
        LC_Split["RecursiveCharacterTextSplitter<br/>split_documents()"]
        LI_Split["SentenceSplitter<br/>within IngestionPipeline"]
    end
    
    subgraph Cleaning["Text Cleaning"]
        LC_Clean["replace_t_with_space(texts)"]
        LI_Clean["TextCleaner.__call__(nodes)"]
    end
    
    subgraph Embedding["Vector Embedding"]
        LC_Embed["OpenAIEmbeddings()"]
        LI_Embed["Settings.embed_model"]
    end
    
    subgraph Indexing["FAISS Indexing"]
        LC_Index["FAISS.from_documents()"]
        LI_Index["IngestionPipeline.run()<br/>→ FaissVectorStore"]
    end
    
    subgraph Retrieval["Query Retrieval"]
        LC_Ret["vectorstore.as_retriever(k=2)<br/>get_relevant_documents()"]
        LI_Ret["VectorStoreIndex.as_retriever()<br/>retrieve()"]
    end
    
    Results["List of Context Chunks"]
    Display["show_context(context)"]
    
    File --> Loading
    Loading --> Splitting
    Splitting --> Cleaning
    Cleaning --> Embedding
    Embedding --> Indexing
    Indexing --> Retrieval
    Retrieval --> Results
    Results --> Display
    
    LC_Load -.LangChain Path.-> LC_Split
    LC_Split -.-> LC_Clean
    LC_Clean -.-> LC_Embed
    LC_Embed -.-> LC_Index
    LC_Index -.-> LC_Ret
    
    LI_Load -.LlamaIndex Path.-> LI_Split
    LI_Split -.-> LI_Clean
    LI_Clean -.-> LI_Embed
    LI_Embed -.-> LI_Index
    LI_Index -.-> LI_Ret
```

Sources: [all_rag_techniques/simple_rag.ipynb:287-349](), [all_rag_techniques/simple_rag_with_llamaindex.ipynb:103-270]()

## Configuration Parameters

### LangChain Configuration

| Parameter | Default | Description | Location |
|-----------|---------|-------------|----------|
| `chunk_size` | 1000 | Character count per chunk | [all_rag_techniques/simple_rag.ipynb:329]() |
| `chunk_overlap` | 200 | Overlapping characters between chunks | [all_rag_techniques/simple_rag.ipynb:329]() |
| `k` (retrieval) | 2 | Number of chunks to retrieve | [all_rag_techniques/simple_rag.ipynb:349]() |
| Embedding Model | `text-embedding-ada-002` | OpenAI embedding model | [helper_functions.py:353-354]() |
| FAISS Index Type | `IndexFlatL2` | L2 distance (implicit) | [all_rag_techniques/simple_rag.ipynb:316]() |

### LlamaIndex Configuration

| Parameter | Default | Description | Location |
|-----------|---------|-------------|----------|
| `chunk_size` | 200 | Token count per chunk | [all_rag_techniques/simple_rag_with_llamaindex.ipynb:128]() |
| `chunk_overlap` | 50 | Overlapping tokens between chunks | [all_rag_techniques/simple_rag_with_llamaindex.ipynb:129]() |
| `similarity_top_k` | 2 | Number of chunks to retrieve | [all_rag_techniques/simple_rag_with_llamaindex.ipynb:269]() |
| Embedding Model | `text-embedding-3-small` | OpenAI embedding model | [all_rag_techniques/simple_rag_with_llamaindex.ipynb:138]() |
| Embedding Dimension | 512 | Embedding vector dimension | [all_rag_techniques/simple_rag_with_llamaindex.ipynb:123]() |
| FAISS Index Type | `IndexFlatL2` | Explicitly specified | [all_rag_techniques/simple_rag_with_llamaindex.ipynb:189]() |

### Command-Line Interface

The production script `simple_rag.py` exposes these parameters:

```bash
python simple_rag.py \
    --path ../data/Understanding_Climate_Change.pdf \
    --chunk_size 1000 \
    --chunk_overlap 200 \
    --n_retrieved 2 \
    --query "What is the main cause of climate change?" \
    --evaluate
```

Sources: [all_rag_techniques_runnable_scripts/simple_rag.py:76-92]()

## Evaluation Integration

Both implementations integrate with the evaluation framework:

```mermaid
graph TB
    Retriever["chunks_query_retriever<br/>or query_engine"]
    evaluate_rag["evaluate_rag(retriever)"]
    q_a_json["data/q_a.json<br/>Questions & Ground Truth"]
    DeepEval["DeepEval Framework"]
    
    subgraph Metrics["Evaluation Metrics"]
        GEval["GEval Correctness<br/>vs ground truth"]
        Faithfulness["Faithfulness<br/>grounded in context"]
        Relevancy["Contextual Relevancy<br/>context quality"]
    end
    
    Results["Evaluation Results<br/>Per-question scores"]
    
    Retriever --> evaluate_rag
    q_a_json --> evaluate_rag
    evaluate_rag --> DeepEval
    DeepEval --> Metrics
    Metrics --> Results
```

**LangChain Evaluation:**
```python
from evaluation.evalute_rag import evaluate_rag

evaluate_rag(chunks_query_retriever)
```

**LlamaIndex Evaluation:**
```python
query_engine = vector_store_index.as_query_engine(similarity_top_k=2)
evaluate_rag(query_engine, num_questions=5)
```

The evaluation uses:
- **GEval**: Measures correctness against ground truth answers
- **Faithfulness**: Ensures responses are grounded in retrieved context
- **Contextual Relevancy**: Assesses quality of retrieved chunks

Sources: [all_rag_techniques/simple_rag.ipynb:513-514](), [all_rag_techniques/simple_rag_with_llamaindex.ipynb:373-423](), [all_rag_techniques_runnable_scripts/simple_rag.py:108-110]()

## Text Cleaning Implementation

The `replace_t_with_space` function addresses PDF formatting issues:

```python
def replace_t_with_space(list_of_documents):
    """
    Replaces all tab characters ('\t') with spaces in the page content
    
    Args:
        list_of_documents: A list of document objects, each with 'page_content'
        
    Returns:
        The modified list of documents with tab characters replaced by spaces.
    """
    for doc in list_of_documents:
        doc.page_content = doc.page_content.replace('\t', ' ')
    return list_of_documents
```

This preprocessing step is critical for:
1. Removing tab artifacts from PDF extraction
2. Normalizing whitespace for consistent embeddings
3. Improving text splitter boundary detection

Sources: [helper_functions.py:18-31]()

## Embedding Provider Abstraction

The `get_langchain_embedding_provider` function supports multiple providers:

```python
class EmbeddingProvider(Enum):
    OPENAI = "openai"
    COHERE = "cohere"
    AMAZON_BEDROCK = "bedrock"

def get_langchain_embedding_provider(provider: EmbeddingProvider, model_id: str = None):
    if provider == EmbeddingProvider.OPENAI:
        from langchain_openai import OpenAIEmbeddings
        return OpenAIEmbeddings()
    elif provider == EmbeddingProvider.COHERE:
        from langchain_cohere import CohereEmbeddings
        return CohereEmbeddings()
    elif provider == EmbeddingProvider.AMAZON_BEDROCK:
        from langchain_community.embeddings import BedrockEmbeddings
        return BedrockEmbeddings(model_id=model_id or "amazon.titan-embed-text-v2:0")
```

This abstraction enables switching embedding providers without modifying the core pipeline.

Sources: [helper_functions.py:324-362]()

## Performance Considerations

The `SimpleRAG` class tracks timing metrics:

| Stage | Measurement | Typical Duration |
|-------|-------------|------------------|
| Chunking | `encode_pdf()` execution | 2-5 seconds for ~200KB PDF |
| Retrieval | `retrieve_context_per_question()` execution | 0.5-1.5 seconds per query |

```python
self.time_records = {
    'Chunking': time.time() - start_time
}
# Later...
self.time_records['Retrieval'] = time.time() - start_time
```

These metrics are useful for:
- Comparing chunking strategies (see [Chunk Size Optimization](#2.2))
- Benchmarking against advanced retrieval methods (see [Fusion Retrieval](#5.1))
- Identifying performance bottlenecks

Sources: [all_rag_techniques_runnable_scripts/simple_rag.py:36-58]()

## Usage Examples

### Basic LangChain Usage

```python
from helper_functions import encode_pdf, retrieve_context_per_question, show_context

# Encode document
path = "data/Understanding_Climate_Change.pdf"
vectorstore = encode_pdf(path, chunk_size=1000, chunk_overlap=200)

# Create retriever
retriever = vectorstore.as_retriever(search_kwargs={"k": 2})

# Query
query = "What is the main cause of climate change?"
context = retrieve_context_per_question(query, retriever)
show_context(context)
```

### Basic LlamaIndex Usage

```python
from llama_index.core import SimpleDirectoryReader, VectorStoreIndex
from llama_index.core.ingestion import IngestionPipeline

# Load and process
documents = SimpleDirectoryReader(input_dir="data/", required_exts=['.pdf']).load_data()
pipeline = IngestionPipeline(transformations=[TextCleaner(), SentenceSplitter()])
nodes = pipeline.run(documents=documents)

# Create index and retriever
index = VectorStoreIndex(nodes)
retriever = index.as_retriever(similarity_top_k=2)

# Query
context = retriever.retrieve("What is the main cause of climate change?")
```

Sources: [all_rag_techniques/simple_rag.ipynb:287-424](), [all_rag_techniques/simple_rag_with_llamaindex.ipynb:103-323]()

## Integration with Advanced Techniques

The Simple RAG implementation serves as the foundation for:

- **[Chunk Size Optimization](#2.2)**: Uses `encode_pdf` with varying chunk sizes
- **[Chunking Strategies](#2.3)**: Replaces `RecursiveCharacterTextSplitter` with semantic alternatives
- **[Contextual Chunk Headers](#4.1)**: Augments chunks before passing to `FAISS.from_documents()`
- **[Fusion Retrieval](#5.1)**: Combines the FAISS retriever with BM25
- **[Retrieval with Feedback](#6.1)**: Wraps `encode_pdf` and adjusts relevance scores

All advanced techniques extend or modify components of this baseline pipeline.

Sources: [all_rag_techniques/choose_chunk_size.ipynb:1-285](), [all_rag_techniques/retrieval_with_feedback_loop.ipynb:1-450]()

---

# Page: Chunk Size Optimization

# Chunk Size Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_rag_techniques/choose_chunk_size.ipynb](all_rag_techniques/choose_chunk_size.ipynb)
- [all_rag_techniques/retrieval_with_feedback_loop.ipynb](all_rag_techniques/retrieval_with_feedback_loop.ipynb)
- [all_rag_techniques/simple_rag.ipynb](all_rag_techniques/simple_rag.ipynb)

</details>



## Purpose and Overview

This document explains the techniques and implementation for optimizing chunk sizes in Retrieval-Augmented Generation (RAG) systems. Chunk size optimization is a foundational RAG technique that significantly impacts retrieval accuracy, response time, and overall system performance.

The repository provides tools to systematically evaluate how different chunk sizes affect RAG performance using objective metrics, helping developers determine the optimal chunk size for their specific use case and dataset.

For information about semantic chunking that preserves meaning boundaries rather than fixed size chunks, see [Semantic Chunking](2.3).

Sources: [all_rag_techniques/choose_chunk_size.ipynb]()

## Chunk Size Fundamentals

In RAG systems, documents are split into smaller segments ("chunks") that are individually embedded and stored in a vector database. When a query is made, the system retrieves the most relevant chunks based on semantic similarity. The size of these chunks directly impacts:

1. **Retrieval Precision**: Smaller chunks may contain more focused information but might miss broader context
2. **Context Capacity**: Larger chunks include more context but may dilute relevance with extraneous information
3. **System Performance**: Chunk size affects embedding time, storage requirements, and response speed
4. **LLM Processing**: Affects how much context can be fed to the language model within its context window constraints

### Chunk Size Optimization Process

```mermaid
flowchart TD
    subgraph "Input"
        documents["Source Documents"]
        chunkSizes["Candidate Chunk Sizes"]
    end
    
    subgraph "Processing"
        vIndex["VectorStoreIndex Creation<br>for each chunk size"]
        evalQuestions["Evaluation Questions<br>Generation"]
        metrics["Metrics Calculation"]
    end
    
    subgraph "Output"
        comparison["Performance Comparison"]
        selection["Optimal Chunk Size<br>Selection"]
    end
    
    documents --> vIndex
    chunkSizes --> vIndex
    documents --> evalQuestions
    evalQuestions --> metrics
    vIndex --> metrics
    metrics --> comparison
    comparison --> selection
```

Sources: [all_rag_techniques/choose_chunk_size.ipynb:68-94](), [all_rag_techniques/choose_chunk_size.ipynb:166-218]()

## Evaluation Framework Implementation

The repository implements a comprehensive evaluation framework for testing different chunk sizes:

Code Structure Implementation

```mermaid
classDiagram
    class "SimpleDirectoryReader" {
        +load_data() list
    }
    
    class "DatasetGenerator" {
        +from_documents() DatasetGenerator
        +generate_questions_from_nodes() list
    }
    
    class "VectorStoreIndex" {
        +from_documents() VectorStoreIndex
        +as_query_engine() QueryEngine
    }
    
    class "evaluate_response_time_and_accuracy" {
        <<function>>
        +chunk_size: int
        +eval_questions: list
        +return: tuple[float, float, float]
        -total_response_time: float
        -total_faithfulness: int
        -total_relevancy: int
        -Settings.chunk_size: int
        -Settings.chunk_overlap: int
    }
    
    class "FaithfulnessEvaluator" {
        +evaluate_response() EvaluationResult
        +update_prompts() void
    }
    
    class "RelevancyEvaluator" {
        +evaluate_response() EvaluationResult
    }
    
    "SimpleDirectoryReader" --> "DatasetGenerator"
    "DatasetGenerator" --> "evaluate_response_time_and_accuracy"
    "VectorStoreIndex" --> "evaluate_response_time_and_accuracy"
    "FaithfulnessEvaluator" --> "evaluate_response_time_and_accuracy"
    "RelevancyEvaluator" --> "evaluate_response_time_and_accuracy"
```

Sources: [all_rag_techniques/choose_chunk_size.ipynb:68-74](), [all_rag_techniques/choose_chunk_size.ipynb:85-94](), [all_rag_techniques/choose_chunk_size.ipynb:166-218]()
</thinking>

### Key Components

1. **Document Loading**: `SimpleDirectoryReader` loads documents from the data directory
   - Handles multiple document formats and creates document objects for processing
   - Documents are used for both evaluation question generation and index creation

2. **Evaluation Question Generation**: `DatasetGenerator` creates questions from document nodes
   - `DatasetGenerator.from_documents()` creates generator from evaluation documents
   - `generate_questions_from_nodes()` produces questions for systematic testing
   - Random sampling selects a subset for comprehensive evaluation

3. **Evaluation Function**: `evaluate_response_time_and_accuracy()`
   - Configures `Settings.chunk_size` and `Settings.chunk_overlap` 
   - Creates `VectorStoreIndex.from_documents()` with specified chunk parameters
   - Measures response time using `time.time()` before and after queries
   - Evaluates faithfulness and relevancy using LLM-based evaluators
   - Returns tuple of average metrics: `(avg_response_time, avg_faithfulness, avg_relevancy)`

4. **Metrics Evaluation**:
   - **FaithfulnessEvaluator**: Uses custom prompt template for factual consistency checking
   - **RelevancyEvaluator**: Assesses query-response alignment  
   - Both return `.passing` boolean results aggregated into averages

Sources: [all_rag_techniques/choose_chunk_size.ipynb:68-74](), [all_rag_techniques/choose_chunk_size.ipynb:85-94](), [all_rag_techniques/choose_chunk_size.ipynb:111-148](), [all_rag_techniques/choose_chunk_size.ipynb:166-218]()

### Key Components

1. **RAGEvaluator Class**: Manages the overall evaluation process
   - Initialization with document directory, number of evaluation questions, and chunk sizes to test
   - Handles document loading and question generation
   - Creates evaluators for faithfulness and relevancy
   - Runs the evaluation for each chunk size

2. **Evaluation Function**: `evaluate_response_time_and_accuracy()`
   - Creates a vector index with the specified chunk size
   - Runs queries through the index for each evaluation question
   - Measures response time
   - Evaluates faithfulness and relevancy of responses using LLM-based evaluators
   - Returns average metrics

3. **Metrics Used**:
   - **Response Time**: Average time to generate a response
   - **Faithfulness**: Measures whether responses are factually supported by the source documents
   - **Relevancy**: Assesses how well responses address the query

Sources: [all_rag_techniques_runnable_scripts/choose_chunk_size.py:22-72](), [all_rag_techniques/choose_chunk_size.ipynb:144-199]()

## Evaluation Process Flow

Evaluation Process Flow

```mermaid
sequenceDiagram
    participant Notebook
    participant SimpleDirectoryReader
    participant DatasetGenerator
    participant Settings
    participant VectorStoreIndex
    participant QueryEngine
    participant FaithfulnessEvaluator
    participant RelevancyEvaluator

    Notebook->>SimpleDirectoryReader: "load_data()"
    SimpleDirectoryReader-->>Notebook: documents
    Notebook->>DatasetGenerator: "from_documents(eval_documents)"
    Notebook->>DatasetGenerator: "generate_questions_from_nodes()"
    DatasetGenerator-->>Notebook: eval_questions
    
    loop For each chunk_size in chunk_sizes
        Notebook->>Settings: "chunk_size = chunk_size"
        Notebook->>Settings: "chunk_overlap = chunk_size // 5"
        Notebook->>VectorStoreIndex: "from_documents(eval_documents)"
        VectorStoreIndex-->>Notebook: vector_index
        Notebook->>QueryEngine: "as_query_engine(similarity_top_k=5)"
        
        loop For each question in eval_questions
            Notebook->>QueryEngine: "query(question)"
            QueryEngine-->>Notebook: response_vector
            Notebook->>FaithfulnessEvaluator: "evaluate_response(response)"
            FaithfulnessEvaluator-->>Notebook: faithfulness_result.passing
            Notebook->>RelevancyEvaluator: "evaluate_response(query, response)"
            RelevancyEvaluator-->>Notebook: relevancy_result.passing
        end
        
        Notebook->>Notebook: "Calculate averages"
        Notebook-->>Notebook: "Print results for chunk_size"
    end
```

Sources: [all_rag_techniques/choose_chunk_size.ipynb:68-74](), [all_rag_techniques/choose_chunk_size.ipynb:85-94](), [all_rag_techniques/choose_chunk_size.ipynb:181-212](), [all_rag_techniques/choose_chunk_size.ipynb:251-255]()

## Implementation Details

The evaluation system uses the following frameworks and models:

- **LLMs**: 
  - `OpenAI(model="gpt-3.5-turbo")` for generating responses
  - `OpenAI(temperature=0, model="gpt-4o")` for evaluating response quality

- **Vector Store and Embeddings**:
  - `VectorStoreIndex.from_documents()` for document storage and retrieval
  - Default OpenAI embeddings through LlamaIndex `Settings`

- **Text Processing**:
  - LlamaIndex's default text splitter with configurable `Settings.chunk_size`
  - `Settings.chunk_overlap = chunk_size // 5` (20% overlap)

The implementation includes several key customizations:

1. **Custom Faithfulness Evaluator**: Uses `PromptTemplate` with examples to improve factual consistency evaluation
2. **Random Sampling**: `random.sample(eval_questions, num_eval_questions)` ensures diverse question types
3. **Configurable Parameters**: `Settings.chunk_size` and `Settings.llm` allow systematic testing

Sources: [all_rag_techniques/choose_chunk_size.ipynb:111-114](), [all_rag_techniques/choose_chunk_size.ipynb:119-143](), [all_rag_techniques/choose_chunk_size.ipynb:182-186](), [all_rag_techniques/choose_chunk_size.ipynb:89-94]()

## Performance Metrics Table

The evaluation produces results that can be represented in a table format:

| Chunk Size | Avg. Response Time | Avg. Faithfulness | Avg. Relevancy |
|------------|-------------------|-------------------|----------------|
| 128        | 1.35s             | 1.00              | 1.00           |
| 256        | 1.31s             | 1.00              | 1.00           |
| ...        | ...               | ...               | ...            |

These metrics help determine the optimal chunk size by balancing:
- **Performance**: Smaller chunk sizes may improve response time
- **Accuracy**: Finding the sweet spot for faithfulness and relevancy
- **Resource Efficiency**: Optimal storage and processing requirements

Sources: [all_rag_techniques/choose_chunk_size.ipynb:244-247]()

## Usage Guide

### Running the Chunk Size Evaluation

The chunk size optimization is implemented as a Jupyter notebook:

**Jupyter Notebook**: `all_rag_techniques/choose_chunk_size.ipynb`
- Interactive analysis with step-by-step execution
- Configurable parameters through variable assignment:
  - `data_dir = "../data"` - Directory containing documents
  - `num_eval_questions = 25` - Number of questions for evaluation
  - `chunk_sizes = [128, 256]` - List of chunk sizes to test
- Run cells sequentially to execute the evaluation process

**Configuration Steps**:
1. Set `data_dir` to point to your document directory
2. Adjust `num_eval_questions` based on evaluation depth needed
3. Modify `chunk_sizes` list to test desired chunk size ranges
4. Execute cells to run evaluation and view results

Sources: [all_rag_techniques/choose_chunk_size.ipynb:68-74](), [all_rag_techniques/choose_chunk_size.ipynb:89](), [all_rag_techniques/choose_chunk_size.ipynb:251]()

### Interpreting Results and Best Practices

When analyzing the results, consider these guidelines:

1. **Response Time vs. Accuracy Trade-off**:
   - Smaller chunks may be faster but could miss context
   - Larger chunks include more context but may be slower and less focused

2. **Document Type Considerations**:
   - Technical documentation: Smaller chunks (150-300 tokens) often work better
   - Narrative text: Medium chunks (300-500 tokens) may preserve flow
   - Reference material: Larger chunks (500+ tokens) might be needed

3. **Iterative Refinement**:
   - Start with the range identified by the evaluation
   - Test on real user queries
   - Adjust based on observed performance

4. **Relationship to Chunk Overlap**:
   - Standard practice sets overlap at 10-20% of chunk size
   - The implementation uses `chunk_size // 5` (20% overlap)

Sources: [all_rag_techniques/choose_chunk_size.ipynb:186]()

## Integration with Other RAG Techniques

Chunk size optimization is a foundational technique that complements other RAG approaches:

```mermaid
flowchart TD
    chunkSize["Chunk Size<br>Optimization"]
    semanticChunk["Semantic Chunking"]
    reranking["Reranking"]
    queryTransform["Query Transformation"]
    
    chunkSize --> semanticChunk
    chunkSize --> reranking
    chunkSize --> queryTransform
    
    subgraph "Document Processing"
        semanticChunk
    end
    
    subgraph "Retrieval Enhancement"
        reranking
    end
    
    subgraph "Query Enhancement"
        queryTransform
    end
```

Consider combining chunk size optimization with:
- [Semantic Chunking](#2.2) for better preservation of meaning
- Query transformation techniques for improved retrieval
- Reranking approaches to improve relevance of retrieved chunks

Sources: [all_rag_techniques_runnable_scripts/choose_chunk_size.py](), [all_rag_techniques/choose_chunk_size.ipynb]()

---

# Page: Chunking Strategies

# Chunking Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_rag_techniques/choose_chunk_size.ipynb](all_rag_techniques/choose_chunk_size.ipynb)
- [all_rag_techniques/fusion_retrieval_with_llamaindex.ipynb](all_rag_techniques/fusion_retrieval_with_llamaindex.ipynb)
- [all_rag_techniques/retrieval_with_feedback_loop.ipynb](all_rag_techniques/retrieval_with_feedback_loop.ipynb)
- [all_rag_techniques/simple_rag.ipynb](all_rag_techniques/simple_rag.ipynb)
- [all_rag_techniques/simple_rag_with_llamaindex.ipynb](all_rag_techniques/simple_rag_with_llamaindex.ipynb)
- [all_rag_techniques_runnable_scripts/semantic_chunking.py](all_rag_techniques_runnable_scripts/semantic_chunking.py)
- [all_rag_techniques_runnable_scripts/simple_rag.py](all_rag_techniques_runnable_scripts/simple_rag.py)
- [helper_functions.py](helper_functions.py)

</details>



## Purpose and Scope

This document covers the text chunking strategies implemented in the RAG Techniques repository for splitting documents into manageable pieces before embedding and indexing. Chunking is a foundational step in the RAG pipeline that directly impacts retrieval quality and response generation.

**Related topics:** For information about evaluating chunk quality, see [Chunk Size Optimization](#2.2). For techniques that enhance chunks with additional context, see [Contextual Chunk Headers](#4.1) and [Context Enrichment Window](#4.2). For post-retrieval segment reconstruction, see [Relevant Segment Extraction](#4.3).

---

## Overview

Text chunking divides documents into smaller segments that can be independently embedded and retrieved. The repository implements three primary chunking strategies, each with distinct characteristics and use cases:

| Strategy | Implementation | Size Metric | Boundary Type | Primary Use Case |
|----------|---------------|-------------|---------------|------------------|
| Fixed-size | `RecursiveCharacterTextSplitter` | Character count | Recursive separators | General-purpose RAG |
| Sentence-based | `SentenceSplitter` | Token count | Sentence boundaries | Semantic coherence |
| Semantic | `SemanticChunker` | Embedding similarity | Dynamic thresholds | Topic-based segmentation |

Sources: [all_rag_techniques/simple_rag.ipynb:287-318](), [all_rag_techniques/simple_rag_with_llamaindex.ipynb:109-139](), [all_rag_techniques_runnable_scripts/semantic_chunking.py:19-58]()

---

## Chunking Pipeline Architecture

```mermaid
graph LR
    subgraph "Document Input"
        PDF["PDF Document"]
        Text["Raw Text"]
    end
    
    subgraph "Loading"
        PyPDF["PyPDFLoader"]
        SDR["SimpleDirectoryReader"]
    end
    
    subgraph "Chunking Strategies"
        RCT["RecursiveCharacterTextSplitter<br/>(LangChain)"]
        SS["SentenceSplitter<br/>(LlamaIndex)"]
        SC["SemanticChunker<br/>(LangChain)"]
    end
    
    subgraph "Text Cleaning"
        Replace["replace_t_with_space()"]
        TC["TextCleaner"]
    end
    
    subgraph "Output"
        Chunks["Text Chunks"]
        Nodes["Nodes/Documents"]
    end
    
    PDF --> PyPDF
    PDF --> SDR
    Text --> RCT
    Text --> SC
    
    PyPDF --> RCT
    SDR --> SS
    
    RCT --> Replace
    SS --> TC
    SC --> Replace
    
    Replace --> Chunks
    TC --> Nodes
    
    Chunks --> FAISS["FAISS Vector Store"]
    Nodes --> FAISS
```

Sources: [all_rag_techniques/simple_rag.ipynb:287-318](), [all_rag_techniques/simple_rag_with_llamaindex.ipynb:169-243](), [all_rag_techniques_runnable_scripts/semantic_chunking.py:36-54]()

---

## Fixed-Size Chunking with RecursiveCharacterTextSplitter

### Implementation

The `RecursiveCharacterTextSplitter` is the default chunking strategy used in LangChain-based implementations. It splits text by recursively trying a hierarchy of separators until chunks of the desired size are created.

**Parameters:**
- `chunk_size`: Maximum character count per chunk (default: 1000)
- `chunk_overlap`: Number of overlapping characters between consecutive chunks (default: 200)
- `length_function`: Function to measure chunk size (default: `len`)

```mermaid
graph TB
    subgraph "RecursiveCharacterTextSplitter Process"
        Input["Document Text"]
        Sep1["Try: '\\n\\n'<br/>(paragraphs)"]
        Sep2["Try: '\\n'<br/>(lines)"]
        Sep3["Try: ' '<br/>(words)"]
        Sep4["Try: ''<br/>(characters)"]
        
        Check1{"Chunk <= size?"}
        Check2{"Chunk <= size?"}
        Check3{"Chunk <= size?"}
        
        Output["Chunks with overlap"]
    end
    
    Input --> Sep1
    Sep1 --> Check1
    Check1 -->|No| Sep2
    Check1 -->|Yes| Output
    
    Sep2 --> Check2
    Check2 -->|No| Sep3
    Check2 -->|Yes| Output
    
    Sep3 --> Check3
    Check3 -->|No| Sep4
    Check3 -->|Yes| Output
    
    Sep4 --> Output
```

**Code Implementation:**

The `encode_pdf` function in [helper_functions.py:48-76]() demonstrates the basic usage:

```python
def encode_pdf(path, chunk_size=1000, chunk_overlap=200):
    loader = PyPDFLoader(path)
    documents = loader.load()
    
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size, 
        chunk_overlap=chunk_overlap, 
        length_function=len
    )
    texts = text_splitter.split_documents(documents)
    cleaned_texts = replace_t_with_space(texts)
    
    embeddings = OpenAIEmbeddings()
    vectorstore = FAISS.from_documents(cleaned_texts, embeddings)
    
    return vectorstore
```

The production-ready implementation in [all_rag_techniques_runnable_scripts/simple_rag.py:18-62]() wraps this in the `SimpleRAG` class with timing measurements.

**Advantages:**
- Predictable chunk sizes for token budget management
- Preserves semantic structure through recursive splitting
- Chunk overlap maintains context continuity across boundaries

**Disadvantages:**
- May split mid-sentence or mid-thought
- Fixed character limits don't account for semantic density
- Overlap creates storage redundancy

Sources: [helper_functions.py:48-76](), [all_rag_techniques/simple_rag.ipynb:287-318](), [all_rag_techniques_runnable_scripts/simple_rag.py:18-62]()

---

## Sentence-Based Chunking with SentenceSplitter

### Implementation

The `SentenceSplitter` from LlamaIndex splits text at sentence boundaries and measures chunks by token count rather than character count. This approach better aligns with LLM token limits and maintains semantic coherence.

**Parameters:**
- `chunk_size`: Maximum token count per chunk (default: 200 tokens)
- `chunk_overlap`: Number of overlapping tokens (default: 50 tokens)

**Key Difference:** LlamaIndex uses **token length** while LangChain uses **character length**. The comment in [all_rag_techniques/simple_rag_with_llamaindex.ipynb:125-129]() explicitly notes:

```python
# Chunk settings are way different than langchain examples
# Because for the chunk length langchain uses length of the string,
# while llamaindex uses length of the tokens
CHUNK_SIZE = 200
CHUNK_OVERLAP = 50
```

**LlamaIndex Pipeline Integration:**

The sentence splitting is integrated into an `IngestionPipeline` in [all_rag_techniques/simple_rag_with_llamaindex.ipynb:233-243]():

```python
text_splitter = SentenceSplitter(chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP)

pipeline = IngestionPipeline(
    transformations=[
        TextCleaner(),
        text_splitter,
    ],
    vector_store=vector_store, 
)

nodes = pipeline.run(documents=documents)
```

The `TextCleaner` transformation in [all_rag_techniques/simple_rag_with_llamaindex.ipynb:206-218]() cleans text before splitting:

```python
class TextCleaner(TransformComponent):
    def __call__(self, nodes, **kwargs) -> List[BaseNode]:
        for node in nodes:
            node.text = node.text.replace('\t', ' ')
            node.text = node.text.replace(' \n', ' ')
        return nodes
```

**Advantages:**
- Maintains sentence-level semantic integrity
- Token-based sizing directly maps to LLM limits
- Natural boundaries reduce mid-thought splits

**Disadvantages:**
- Variable chunk sizes in character terms
- May create very long chunks from run-on sentences
- Requires sentence boundary detection

Sources: [all_rag_techniques/simple_rag_with_llamaindex.ipynb:109-253](), [all_rag_techniques/fusion_retrieval_with_llamaindex.ipynb:88-216]()

---

## Semantic Chunking with SemanticChunker

### Implementation

The `SemanticChunker` uses embedding similarity to determine chunk boundaries, splitting text where semantic content shifts. This creates variable-sized chunks based on topic changes rather than fixed size limits.

**Breakpoint Threshold Types:**

| Type | Description | Use Case |
|------|-------------|----------|
| `percentile` | Splits at percentile of similarity distribution | General-purpose (default: 90th percentile) |
| `standard_deviation` | Splits at mean ± N standard deviations | Statistically normalized breaks |
| `interquartile` | Splits based on IQR of similarities | Robust to outliers |
| `gradient` | Splits where similarity gradient is steepest | Topic shift detection |

**Code Implementation:**

The `SemanticChunkingRAG` class in [all_rag_techniques_runnable_scripts/semantic_chunking.py:19-78]() demonstrates the implementation:

```python
def __init__(self, path, n_retrieved=2, embeddings=None, 
             breakpoint_type: BreakpointThresholdType = "percentile",
             breakpoint_amount=90):
    
    content = read_pdf_to_string(path)
    
    self.embeddings = embeddings if embeddings else OpenAIEmbeddings()
    
    self.semantic_chunker = SemanticChunker(
        self.embeddings,
        breakpoint_threshold_type=breakpoint_type,
        breakpoint_threshold_amount=breakpoint_amount
    )
    
    self.semantic_docs = self.semantic_chunker.create_documents([content])
    
    self.semantic_vectorstore = FAISS.from_documents(
        self.semantic_docs, self.embeddings
    )
```

### Semantic Chunking Process

```mermaid
graph TB
    subgraph "Semantic Chunking Algorithm"
        Text["Input Text"]
        Sentences["Split into Sentences"]
        Embed["Embed Each Sentence"]
        
        Compare["Compute Pairwise<br/>Similarity Scores"]
        
        Threshold["Apply Breakpoint<br/>Threshold"]
        
        Split["Split at Low<br/>Similarity Points"]
        
        Chunks["Variable-Size<br/>Semantic Chunks"]
    end
    
    Text --> Sentences
    Sentences --> Embed
    Embed --> Compare
    Compare --> Threshold
    Threshold --> Split
    Split --> Chunks
    
    subgraph "Threshold Types"
        P["percentile: 90%"]
        SD["std_dev: mean ± 2σ"]
        IQR["interquartile: Q1, Q3"]
        G["gradient: max Δ"]
    end
    
    Threshold -.selects.-> P
    Threshold -.selects.-> SD
    Threshold -.selects.-> IQR
    Threshold -.selects.-> G
```

**Advantages:**
- Maintains topical coherence within chunks
- Adapts to natural document structure
- Reduces artificial mid-topic splits

**Disadvantages:**
- Requires embedding computation during chunking (slower)
- Variable chunk sizes complicate token budgeting
- May create very large chunks for uniform content
- Higher computational cost than rule-based methods

Sources: [all_rag_techniques_runnable_scripts/semantic_chunking.py:19-78]()

---

## Text Cleaning and Preprocessing

All chunking strategies in the repository apply text cleaning transformations before or after chunking to handle PDF formatting artifacts.

### LangChain Cleaning: replace_t_with_space

The `replace_t_with_space` function in [helper_functions.py:18-31]() removes tab characters:

```python
def replace_t_with_space(list_of_documents):
    """
    Replaces all tab characters ('\t') with spaces in the page content
    """
    for doc in list_of_documents:
        doc.page_content = doc.page_content.replace('\t', ' ')
    return list_of_documents
```

This is applied after chunking in the fixed-size pipeline: [all_rag_techniques/simple_rag.ipynb:309]()

### LlamaIndex Cleaning: TextCleaner

The `TextCleaner` transformation in [all_rag_techniques/simple_rag_with_llamaindex.ipynb:206-218]() handles both tabs and paragraph separators:

```python
class TextCleaner(TransformComponent):
    def __call__(self, nodes, **kwargs) -> List[BaseNode]:
        for node in nodes:
            node.text = node.text.replace('\t', ' ')
            node.text = node.text.replace(' \n', ' ')
        return nodes
```

This is applied within the `IngestionPipeline` before chunking: [all_rag_techniques/simple_rag_with_llamaindex.ipynb:236-240]()

Sources: [helper_functions.py:18-31](), [all_rag_techniques/simple_rag_with_llamaindex.ipynb:206-218]()

---

## Chunk Size Selection and Evaluation

The [choose_chunk_size.ipynb]() notebook provides a methodology for evaluating different chunk sizes using faithfulness and relevancy metrics.

### Evaluation Metrics

The evaluation pipeline in [all_rag_techniques/choose_chunk_size.ipynb:98-142]() uses:

1. **FaithfulnessEvaluator**: Measures if responses are grounded in retrieved context
2. **RelevancyEvaluator**: Measures if retrieved context is relevant to queries

The faithfulness prompt is customized in [all_rag_techniques/choose_chunk_size.ipynb:112-136]() to rely strictly on context:

```python
faithfulness_new_prompt_template = PromptTemplate("""
    Please tell if a given piece of information is directly supported by the context.
    You need to answer with either YES or NO.
    Answer YES if any part of the context explicitly supports the information...
    
    Information: {query_str}
    Context: {context_str}
    Answer:
""")
```

### Evaluation Function

The `evaluate_response_time_and_accuracy` function in [all_rag_techniques/choose_chunk_size.ipynb:159-212]() measures:

- Average response time per query
- Average faithfulness score
- Average relevancy score

```python
def evaluate_response_time_and_accuracy(chunk_size, eval_questions):
    Settings.chunk_size = chunk_size
    Settings.chunk_overlap = chunk_size // 5 
    
    vector_index = VectorStoreIndex.from_documents(eval_documents)
    query_engine = vector_index.as_query_engine(similarity_top_k=5)
    
    # Evaluate each question
    for question in eval_questions:
        start_time = time.time()
        response_vector = query_engine.query(question)
        elapsed_time = time.time() - start_time
        
        faithfulness_result = faithfulness_gpt4.evaluate_response(
            response=response_vector
        ).passing
        
        relevancy_result = relevancy_gpt4.evaluate_response(
            query=question, response=response_vector
        ).passing
        
        # Accumulate metrics...
    
    return average_response_time, average_faithfulness, average_relevancy
```

**Example results** from [all_rag_techniques/choose_chunk_size.ipynb:238-241]():

```
Chunk size 128 - Average Response time: 1.35s, Faithfulness: 1.00, Relevancy: 1.00
Chunk size 256 - Average Response time: 1.31s, Faithfulness: 1.00, Relevancy: 1.00
```

Sources: [all_rag_techniques/choose_chunk_size.ipynb:28-249]()

---

## Framework Implementation Comparison

### LangChain vs LlamaIndex

```mermaid
graph TB
    subgraph "LangChain Pipeline"
        LC_Load["PyPDFLoader.load()"]
        LC_Split["RecursiveCharacterTextSplitter"]
        LC_Clean["replace_t_with_space()"]
        LC_Embed["OpenAIEmbeddings()"]
        LC_Store["FAISS.from_documents()"]
        LC_Ret["as_retriever()"]
    end
    
    subgraph "LlamaIndex Pipeline"
        LI_Load["SimpleDirectoryReader"]
        LI_Clean["TextCleaner"]
        LI_Split["SentenceSplitter"]
        LI_Pipeline["IngestionPipeline"]
        LI_Store["FaissVectorStore"]
        LI_Index["VectorStoreIndex"]
        LI_Ret["as_retriever()"]
    end
    
    subgraph "Key Differences"
        D1["Character-based sizing"]
        D2["Post-chunk cleaning"]
        D3["Direct embedding"]
        
        D4["Token-based sizing"]
        D5["Pre-chunk cleaning"]
        D6["Pipeline transformations"]
    end
    
    LC_Load --> LC_Split
    LC_Split --> LC_Clean
    LC_Clean --> LC_Embed
    LC_Embed --> LC_Store
    LC_Store --> LC_Ret
    
    LI_Load --> LI_Pipeline
    LI_Pipeline --> LI_Clean
    LI_Clean --> LI_Split
    LI_Split --> LI_Store
    LI_Store --> LI_Index
    LI_Index --> LI_Ret
    
    LC_Split -.uses.-> D1
    LC_Clean -.applies.-> D2
    LC_Embed -.performs.-> D3
    
    LI_Split -.uses.-> D4
    LI_Clean -.applies.-> D5
    LI_Pipeline -.uses.-> D6
```

**Comparison Table:**

| Aspect | LangChain | LlamaIndex |
|--------|-----------|-----------|
| **Chunking Unit** | Characters | Tokens |
| **Default Chunk Size** | 1000 characters | 200 tokens |
| **Splitter Class** | `RecursiveCharacterTextSplitter` | `SentenceSplitter` |
| **Cleaning Stage** | After chunking | Within pipeline (before chunking) |
| **Pipeline Model** | Sequential function calls | `IngestionPipeline` with transformations |
| **Document Type** | `Document` objects | `BaseNode` objects |
| **Example File** | [simple_rag.ipynb]() | [simple_rag_with_llamaindex.ipynb]() |

**Token vs Character Calculation:**

For typical English text:
- 1000 characters ≈ 200-250 tokens
- 200 tokens ≈ 800-1000 characters

The LlamaIndex default of 200 tokens roughly corresponds to the LangChain default of 1000 characters, but token-based sizing provides more accurate LLM budget management.

Sources: [all_rag_techniques/simple_rag.ipynb:287-318](), [all_rag_techniques/simple_rag_with_llamaindex.ipynb:109-253](), [all_rag_techniques/choose_chunk_size.ipynb:125-129]()

---

## Production Usage Patterns

### Command-Line Interfaces

Both `simple_rag.py` and `semantic_chunking.py` provide command-line interfaces for chunking configuration.

**SimpleRAG arguments** [all_rag_techniques_runnable_scripts/simple_rag.py:76-92]():

```bash
python simple_rag.py \
    --path ../data/Understanding_Climate_Change.pdf \
    --chunk_size 1000 \
    --chunk_overlap 200 \
    --n_retrieved 2 \
    --query "What is the main cause of climate change?"
```

**SemanticChunkingRAG arguments** [all_rag_techniques_runnable_scripts/semantic_chunking.py:82-104]():

```bash
python semantic_chunking.py \
    --path ../data/Understanding_Climate_Change.pdf \
    --breakpoint_threshold_type percentile \
    --breakpoint_threshold_amount 90 \
    --n_retrieved 2
```

### Timing and Performance Measurement

Both production classes track chunking and retrieval times:

```python
self.time_records = {
    'Chunking': chunking_time,
    'Retrieval': retrieval_time
}
```

This appears in [all_rag_techniques_runnable_scripts/simple_rag.py:38-39]() and [all_rag_techniques_runnable_scripts/semantic_chunking.py:53-54]().

Sources: [all_rag_techniques_runnable_scripts/simple_rag.py:18-115](), [all_rag_techniques_runnable_scripts/semantic_chunking.py:19-123]()

---

## Integration with Feedback Systems

The chunking strategy affects feedback-based optimization. In [all_rag_techniques/retrieval_with_feedback_loop.ipynb:192-198](), chunks are created from the entire document string rather than pre-split:

```python
content = read_pdf_to_string(path)
vectorstore = encode_from_string(content)
retriever = vectorstore.as_retriever()
```

The `encode_from_string` function in [helper_functions.py:79-126]() applies `RecursiveCharacterTextSplitter` and assigns initial relevance scores to chunks:

```python
chunks = text_splitter.create_documents([content])

for chunk in chunks:
    chunk.metadata['relevance_score'] = 1.0
```

These relevance scores are later adjusted based on user feedback in [all_rag_techniques/retrieval_with_feedback_loop.ipynb:282-324]().

Sources: [helper_functions.py:79-126](), [all_rag_techniques/retrieval_with_feedback_loop.ipynb:192-324]()

---

## Best Practices and Recommendations

### Choosing a Chunking Strategy

1. **Fixed-size (`RecursiveCharacterTextSplitter`)**: 
   - Use for general-purpose RAG applications
   - Predictable chunk sizes for token budget management
   - Start with 1000 characters and 200 character overlap
   - Evaluate using [choose_chunk_size.ipynb]() methodology

2. **Sentence-based (`SentenceSplitter`)**:
   - Use when semantic coherence is critical
   - Better for question-answering where context matters
   - Use 200-500 token chunks depending on document complexity
   - Preferred when using LlamaIndex ecosystem

3. **Semantic (`SemanticChunker`)**:
   - Use for topic-organized documents
   - Best for documents with clear thematic sections
   - Accept higher computational cost for better topic coherence
   - Use `percentile` threshold (90th) as starting point

### Chunk Overlap Considerations

The overlap ratio affects context continuity:

- **Fixed-size**: `chunk_overlap = chunk_size // 5` (20% overlap)
- **Sentence-based**: 50 token overlap for 200 token chunks (25% overlap)
- **Semantic**: No overlap needed (natural boundaries)

Higher overlap increases storage but improves boundary context retrieval.

### Performance Tuning

From [all_rag_techniques/choose_chunk_size.ipynb:244-248](), test multiple chunk sizes systematically:

```python
chunk_sizes = [128, 256, 512, 1024, 2048]

for chunk_size in chunk_sizes:
    avg_time, avg_faith, avg_rel = evaluate_response_time_and_accuracy(
        chunk_size, eval_questions
    )
```

Balance between:
- **Smaller chunks**: More precise retrieval, more chunks to search
- **Larger chunks**: More context per chunk, fewer retrieval candidates

Sources: [all_rag_techniques/choose_chunk_size.ipynb:244-248](), [all_rag_techniques/simple_rag.ipynb:287-318](), [all_rag_techniques_runnable_scripts/semantic_chunking.py:24-48]()

---

# Page: Dartboard Retrieval

# Dartboard Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb](all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb)
- [all_rag_techniques/contextual_chunk_headers.ipynb](all_rag_techniques/contextual_chunk_headers.ipynb)
- [all_rag_techniques/dartboard.ipynb](all_rag_techniques/dartboard.ipynb)

</details>



## Purpose and Scope

This document describes the Dartboard Retrieval technique, which addresses redundancy in retrieval results by balancing relevance and diversity using a greedy selection algorithm with log-normal probability scoring. This technique prevents the "echo chamber" effect where top-k retrieval returns multiple nearly-identical documents from dense knowledge bases.

For information about other advanced retrieval methods, see Fusion Retrieval ([#5.1](#5.1)), Intelligent Reranking ([#5.2](#5.2)), and Hierarchical Indices ([#5.3](#5.3)). For general query enhancement approaches, see Query Transformations ([#3.1](#3.1)).

## Motivation

Traditional top-k vector similarity search suffers from a critical limitation in dense or redundant knowledge bases: multiple retrieved documents often contain overlapping information, reducing the effective information coverage. This problem manifests when:

1. Documents are duplicated or near-duplicated in the database
2. Multiple chunks express the same concept with slight variations
3. Similar content appears across different sections or documents

The Dartboard approach, based on the paper "Better RAG using Relevant Information Gain" (arXiv:2407.12101), solves this by explicitly optimizing for both **relevance** (similarity to query) and **diversity** (distinctness from already-selected documents).

**Sources:** [all_rag_techniques/dartboard.ipynb:6-61]()

## System Architecture

```mermaid
graph TB
    subgraph "Query Processing"
        Query["User Query"]
        QueryEmbed["query_embedding<br/>OpenAI Embeddings"]
    end
    
    subgraph "Initial Retrieval"
        FAISS["chunks_vector_store<br/>FAISS Index"]
        Candidates["Candidate Documents<br/>k * oversampling_factor"]
        CandVecs["candidate_vectors<br/>reconstruct_batch()"]
    end
    
    subgraph "Distance Calculation"
        QueryDist["query_distances<br/>1 - cosine_similarity"]
        DocDist["document_distances<br/>pairwise distances"]
    end
    
    subgraph "Dartboard Algorithm"
        LogNorm["lognorm()<br/>Log-Normal Probabilities"]
        GreedySearch["greedy_dartsearch()<br/>Iterative Selection"]
        Scoring["Combined Scoring<br/>DIVERSITY_WEIGHT + RELEVANCE_WEIGHT"]
    end
    
    subgraph "Output"
        Selected["selected_texts<br/>Final k Documents"]
        Scores["selection_scores"]
    end
    
    Query --> QueryEmbed
    QueryEmbed --> FAISS
    FAISS --> Candidates
    Candidates --> CandVecs
    
    QueryEmbed --> QueryDist
    CandVecs --> QueryDist
    CandVecs --> DocDist
    
    QueryDist --> LogNorm
    DocDist --> LogNorm
    LogNorm --> GreedySearch
    GreedySearch --> Scoring
    
    Scoring --> Selected
    Scoring --> Scores
```

**Sources:** [all_rag_techniques/dartboard.ipynb:495-551]()

## Core Algorithm Components

### Distance Normalization with Log-Normal Probabilities

The `lognorm` function converts distances to log-probability space using a log-normal distribution:

```mermaid
graph LR
    Input["Distance d"]
    Sigma["σ parameter<br/>SIGMA=0.1"]
    Formula["log_prob = -log(σ) - 0.5*log(2π) - d²/(2σ²)"]
    Output["Log Probability"]
    
    Input --> Formula
    Sigma --> Formula
    Formula --> Output
```

This transformation ensures numerical stability and provides a probabilistic interpretation of distances. The `SIGMA` parameter controls the smoothing - smaller values make the function more peaked around zero distance.

**Sources:** [all_rag_techniques/dartboard.ipynb:366-378]()

### Greedy Dartboard Search Algorithm

```mermaid
flowchart TD
    Start["greedy_dartsearch()"]
    Init["Initialize:<br/>- Convert distances to log probabilities<br/>- Select most relevant document<br/>- Initialize max_distances"]
    
    Loop{"len(selected)<br/>num_results?"}
    Update["Update max_distances:<br/>max(current, new_doc_distances)"]
    Score["Calculate combined_scores:<br/>updated_distances * DIVERSITY_WEIGHT +<br/>query_probabilities * RELEVANCE_WEIGHT"]
    Normalize["Normalize with logsumexp()<br/>Mask selected indices = -∞"]
    Select["Select argmax(normalized_scores)<br/>Add to selected_indices"]
    
    Return["Return:<br/>- selected_documents<br/>- selection_scores"]
    
    Start --> Init
    Init --> Loop
    Loop -->|No| Update
    Update --> Score
    Score --> Normalize
    Normalize --> Select
    Select --> Loop
    Loop -->|Yes| Return
```

The algorithm maintains a running maximum of document distances to already-selected documents, ensuring each new selection maximizes both relevance to the query and diversity from the existing set.

**Sources:** [all_rag_techniques/dartboard.ipynb:406-478]()

## Implementation Details

### Function: `lognorm`

[all_rag_techniques/dartboard.ipynb:371-377]()

```python
def lognorm(dist: np.ndarray, sigma: float)
```

Calculates log-normal probability for distance normalization. Handles edge case where `sigma < 1e-9` by returning `-inf * dist` to prevent division by zero.

### Function: `greedy_dartsearch`

[all_rag_techniques/dartboard.ipynb:416-477]()

```python
def greedy_dartsearch(
    query_distances: np.ndarray,      # Distance from query to each document
    document_distances: np.ndarray,    # Pairwise document distances
    documents: List[str],              # Document texts
    num_results: int                   # Number of documents to return
) -> Tuple[List[str], List[float]]
```

**Key Steps:**
1. Convert all distances to log-probabilities using `lognorm`
2. Initialize with `most_relevant_idx = np.argmax(query_probabilities)`
3. For each subsequent selection:
   - Update `max_distances` using `np.maximum()` to track minimum diversity
   - Combine diversity and relevance: `updated_distances * DIVERSITY_WEIGHT + query_probabilities * RELEVANCE_WEIGHT`
   - Normalize with `logsumexp` and mask selected documents with `-np.inf`
   - Select best remaining document

### Function: `get_context_with_dartboard`

[all_rag_techniques/dartboard.ipynb:501-550]()

```python
def get_context_with_dartboard(
    query: str,
    num_results: int = 5,
    oversampling_factor: int = 3
) -> Tuple[List[str], List[float]]
```

Main retrieval interface that:
1. Embeds query using `chunks_vector_store.embedding_function`
2. Retrieves `num_results * oversampling_factor` candidates from FAISS
3. Reconstructs candidate vectors with `chunks_vector_store.index.reconstruct_batch()`
4. Computes distance matrices (using `1 - cosine_similarity`)
5. Applies `greedy_dartsearch` to select final `num_results` documents

**Sources:** [all_rag_techniques/dartboard.ipynb:495-551]()

## Configuration Parameters

| Parameter | Default | Purpose | Effect |
|-----------|---------|---------|--------|
| `DIVERSITY_WEIGHT` | 1.0 | Weight for diversity in document selection | Higher values increase diversity at cost of relevance |
| `RELEVANCE_WEIGHT` | 1.0 | Weight for relevance to query | Higher values prioritize query similarity |
| `SIGMA` | 0.1 | Smoothing parameter for probability distribution | Smaller values create sharper distinctions between distances |
| `oversampling_factor` | 3 | Multiplier for initial retrieval | Retrieves `k * factor` candidates for diversity selection |

**Balancing Trade-offs:**
- Equal weights (1.0, 1.0): Balanced approach suitable for most use cases
- High diversity weight: Useful for exploratory queries requiring broad coverage
- High relevance weight: Appropriate for precise factual queries
- Low sigma: More aggressive diversity enforcement
- High oversampling: Better diversity but increased computation

**Sources:** [all_rag_techniques/dartboard.ipynb:411-414]()

## Integration with Vector Stores

### FAISS Integration Points

```mermaid
graph TB
    subgraph "FAISS Vector Store"
        Index["chunks_vector_store.index<br/>FAISS IndexFlatL2"]
        Docstore["chunks_vector_store.docstore"]
        EmbedFunc["chunks_vector_store.embedding_function"]
        IdxMap["index_to_docstore_id mapping"]
    end
    
    subgraph "Dartboard Functions"
        Search["index.search()<br/>Initial k*3 retrieval"]
        Reconstruct["index.reconstruct_batch()<br/>Get vectors"]
        IdxToText["idx_to_text()<br/>Convert indices to text"]
    end
    
    subgraph "Helper Utilities"
        EncPDF["encode_pdf()<br/>Create vector store"]
        GetCtx["get_context()<br/>Standard retrieval"]
        GetDart["get_context_with_dartboard()"]
    end
    
    EmbedFunc --> Search
    Index --> Search
    Search --> Reconstruct
    IdxMap --> IdxToText
    Docstore --> IdxToText
    
    EncPDF --> Index
    GetCtx --> Search
    GetDart --> Search
    Reconstruct --> GetDart
```

**Document Encoding Pipeline:**

[all_rag_techniques/dartboard.ipynb:177-209]()

The `encode_pdf` function creates a FAISS vector store with intentional duplication (`documents=documents*5`) to simulate a dense dataset, demonstrating the redundancy problem that Dartboard solves.

**Index-to-Text Mapping:**

[all_rag_techniques/dartboard.ipynb:243-249]()

```python
def idx_to_text(idx: int):
    docstore_id = chunks_vector_store.index_to_docstore_id[idx]
    document = chunks_vector_store.docstore.search(docstore_id)
    return document.page_content
```

This utility function translates FAISS indices to document text through the docstore mapping.

**Sources:** [all_rag_techniques/dartboard.ipynb:176-262]()

## Distance Metrics and Calculations

### Cosine Distance Conversion

[all_rag_techniques/dartboard.ipynb:537-540]()

The implementation uses `1 - cosine_similarity` as the distance metric:

```python
document_distances = 1 - np.dot(candidate_vectors, candidate_vectors.T)
query_distances = 1 - np.dot(query_embedding, candidate_vectors.T)
```

This converts similarity scores (range [0, 1]) to distances where:
- Distance 0 = identical vectors (similarity 1)
- Distance 1 = orthogonal vectors (similarity 0)
- Distance 2 = opposite vectors (similarity -1)

### Matrix Shapes

```mermaid
graph LR
    subgraph "Input Matrices"
        QD["query_distances<br/>Shape: (1, N)"]
        DD["document_distances<br/>Shape: (N, N)"]
    end
    
    subgraph "Probability Conversion"
        QP["query_probabilities<br/>lognorm(query_distances)"]
        DP["document_probabilities<br/>lognorm(document_distances)"]
    end
    
    subgraph "Iterative Selection"
        MD["max_distances<br/>Shape: (N,)<br/>Updated each iteration"]
        UD["updated_distances<br/>max(max_distances, doc_probs)"]
    end
    
    QD --> QP
    DD --> DP
    DP --> MD
    MD --> UD
```

Where `N = num_results * oversampling_factor` (typically 15 for default parameters).

**Sources:** [all_rag_techniques/dartboard.ipynb:439-441](), [all_rag_techniques/dartboard.ipynb:537-540]()

## Comparison: Standard vs. Dartboard Retrieval

### Demonstration Results

The notebook demonstrates the difference using a query: "What is the main cause of climate change?" on a dataset with 5x duplication.

**Standard Retrieval** [all_rag_techniques/dartboard.ipynb:283-348]():
- Returns 3 identical chunks (all repetitions of the same content about greenhouse gases)
- Retrieval function: `get_context(query, k=3)`

**Dartboard Retrieval** [all_rag_techniques/dartboard.ipynb:562-626]():
- Returns 3 diverse chunks:
  1. Greenhouse gases and fossil fuels (most relevant)
  2. Earth's orbit variations and modern observations (diverse)
  3. Greenhouse gases content again (balances relevance)

### Performance Characteristics

```mermaid
graph LR
    subgraph "Computational Complexity"
        Initial["Initial Retrieval<br/>O(k*f * d)<br/>f=oversampling_factor"]
        Matrix["Distance Matrices<br/>O((k*f)²)"]
        Selection["Greedy Selection<br/>O(k * (k*f))"]
    end
    
    subgraph "Trade-offs"
        Time["Higher latency<br/>vs standard retrieval"]
        Quality["Better diversity<br/>Reduced redundancy"]
        Relevance["Slight relevance<br/>decrease possible"]
    end
    
    Initial --> Time
    Matrix --> Time
    Selection --> Time
    
    Selection --> Quality
    Quality --> Relevance
```

**Time Complexity:**
- Initial retrieval: O(k × oversampling_factor × embedding_dim)
- Distance matrix calculation: O((k × oversampling_factor)²)
- Greedy selection: O(k × k × oversampling_factor)

**Space Complexity:**
- Candidate vectors: O(k × oversampling_factor × embedding_dim)
- Distance matrices: O((k × oversampling_factor)²)

**Sources:** [all_rag_techniques/dartboard.ipynb:266-349](), [all_rag_techniques/dartboard.ipynb:554-626]()

## Extension to Hybrid Retrieval

[all_rag_techniques/dartboard.ipynb:49-52]()

The Dartboard algorithm can be extended to work with:

1. **Hybrid/Fusion Retrieval**: Combine dense and sparse (BM25) similarities by averaging cosine similarities, then convert to distance: `distance = 1 - mean_cosine_similarity`

2. **Cross-Encoder Reranking**: Use cross-encoder similarity scores directly with appropriate scaling, converted to distances: `distance = 1 - similarity_score`

The algorithm is agnostic to the source of distances, requiring only:
- Query-to-document distances
- Pairwise document-to-document distances

**Sources:** [all_rag_techniques/dartboard.ipynb:49-56]()

## Code Entity Reference

### Primary Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `lognorm` | [dartboard.ipynb:371-377]() | Log-normal probability calculation |
| `greedy_dartsearch` | [dartboard.ipynb:416-477]() | Core selection algorithm |
| `get_context_with_dartboard` | [dartboard.ipynb:501-550]() | Main retrieval interface |
| `encode_pdf` | [dartboard.ipynb:177-209]() | Vector store creation |
| `idx_to_text` | [dartboard.ipynb:243-249]() | Index-to-document mapping |
| `get_context` | [dartboard.ipynb:252-261]() | Standard retrieval (for comparison) |

### Key Dependencies

| Module | Usage |
|--------|-------|
| `numpy` | Array operations, distance calculations |
| `scipy.special.logsumexp` | Numerically stable log-sum-exp normalization |
| `langchain.vectorstores.FAISS` | Vector storage and similarity search |
| `langchain.document_loaders.PyPDFLoader` | PDF processing |
| `langchain.text_splitter.RecursiveCharacterTextSplitter` | Document chunking |

### Configuration Constants

| Constant | Location | Default Value |
|----------|----------|---------------|
| `DIVERSITY_WEIGHT` | [dartboard.ipynb:412]() | 1.0 |
| `RELEVANCE_WEIGHT` | [dartboard.ipynb:413]() | 1.0 |
| `SIGMA` | [dartboard.ipynb:414]() | 0.1 |

**Sources:** [all_rag_techniques/dartboard.ipynb:84-130](), [all_rag_techniques/dartboard.ipynb:411-414]()

## Tuning Guidelines

### Adjusting Diversity vs. Relevance

```mermaid
graph TD
    Start["Evaluate Retrieval Quality"]
    
    TooSimilar{"Results too<br/>similar/redundant?"}
    TooDisperse{"Results too<br/>diverse/off-topic?"}
    
    IncDiv["Increase DIVERSITY_WEIGHT<br/>or decrease RELEVANCE_WEIGHT"]
    IncRel["Increase RELEVANCE_WEIGHT<br/>or decrease DIVERSITY_WEIGHT"]
    
    AdjSigma["Adjust SIGMA<br/>Lower = sharper distinctions<br/>Higher = smoother transitions"]
    
    AdjOver["Adjust oversampling_factor<br/>Higher = more diversity options<br/>Lower = faster retrieval"]
    
    Done["Optimal Balance"]
    
    Start --> TooSimilar
    Start --> TooDisperse
    
    TooSimilar -->|Yes| IncDiv
    TooSimilar -->|No| TooDisperse
    
    TooDisperse -->|Yes| IncRel
    TooDisperse -->|No| Done
    
    IncDiv --> AdjSigma
    IncRel --> AdjSigma
    AdjSigma --> AdjOver
    AdjOver --> Start
```

### Recommended Parameter Ranges

| Parameter | Range | Use Case |
|-----------|-------|----------|
| `DIVERSITY_WEIGHT` | 0.5 - 2.0 | 0.5 for precision, 2.0 for coverage |
| `RELEVANCE_WEIGHT` | 0.5 - 2.0 | 2.0 for factual queries, 0.5 for exploration |
| `SIGMA` | 0.05 - 0.2 | 0.05 for aggressive diversity, 0.2 for smooth |
| `oversampling_factor` | 2 - 5 | 2 for speed, 5 for maximum diversity |

**Sources:** [all_rag_techniques/dartboard.ipynb:54-56](), [all_rag_techniques/dartboard.ipynb:411-414]()

---

# Page: Query Enhancement Techniques

# Query Enhancement Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/subscribe-button.svg](images/subscribe-button.svg)

</details>



## Purpose and Scope

This document covers techniques that enhance query processing before retrieval in RAG (Retrieval-Augmented Generation) systems. Query enhancement aims to improve the alignment between user queries and the document corpus, addressing the semantic gap that often exists between how users formulate questions and how information is expressed in documents. These techniques can significantly improve retrieval accuracy, leading to better context selection and more accurate final responses.

For techniques focused on enriching document context after retrieval, see [Context Enrichment Techniques](#4).

Sources: [README.md:165-190]()

## Understanding the Query Enhancement Challenge

In traditional RAG systems, user queries are directly embedded and compared against document embeddings in the vector store. However, this direct approach has several limitations:

1. **Query-Document Style Mismatch**: Users often phrase queries as questions, while documents are written as declarative statements
2. **Vocabulary Mismatch**: Different terminology between queries and documents
3. **Brevity of Queries**: User queries are typically much shorter than the documents they aim to retrieve
4. **Contextual Ambiguity**: Lack of context in short queries can lead to ambiguous interpretations

Query enhancement techniques address these challenges by transforming or augmenting the original user query to better align with the document representation.

Sources: [all_rag_techniques/HyPE_Hypothetical_Prompt_Embeddings.ipynb:7-14]()

## Query Enhancement in the RAG Pipeline

Query enhancement fits into the RAG pipeline as a pre-processing step before the actual retrieval operation.

### Traditional RAG vs Query-Enhanced RAG Pipeline

```mermaid
flowchart LR
    subgraph "Indexing Phase"
        docs["PDF Documents"] --> PyPDFLoader["PyPDFLoader"]
        PyPDFLoader --> RecursiveCharacterTextSplitter["RecursiveCharacterTextSplitter"]
        RecursiveCharacterTextSplitter --> chunks["Document Chunks"]
        chunks --> OpenAIEmbeddings["OpenAIEmbeddings"]
        OpenAIEmbeddings --> FAISS["FAISS VectorStore"]
    end
    
    subgraph "Query Enhancement Phase"
        userQuery["User Query"] --> queryTransformation["Query Transformation"]
        queryTransformation --> ChatOpenAI["ChatOpenAI LLM"]
        ChatOpenAI --> enhancedQuery["Enhanced Query"]
        enhancedQuery --> OpenAIEmbeddings2["OpenAIEmbeddings"]
        OpenAIEmbeddings2 --> queryVector["Query Vector"]
    end
    
    subgraph "Retrieval Phase"
        queryVector --> retriever["VectorStoreRetriever"]
        FAISS --> retriever
        retriever --> context["Retrieved Context"]
        context --> generateAnswer["Generate Answer"]
        generateAnswer --> finalAnswer["Final Answer"]
    end
```

Sources: [README.md:172-185](), [all_rag_techniques/HyPE_Hypothetical_Prompt_Embeddings.ipynb:20-50](), [all_rag_techniques_runnable_scripts/HyPE_Hypothetical_Prompt_Embeddings.py:27-47]()

## Query Transformation Techniques

Query transformations involve modifying the original user query to improve retrieval effectiveness through various methods. The repository implements these through the `query_transformations.ipynb` notebook with multiple transformation strategies.

### Query Rewriting

This technique reformulates the original query to better match the document corpus while preserving the original intent. It can expand the query with synonyms, rephrase it for clarity, or add domain-specific terminology.

### Step-back Prompting

Step-back prompting generates broader queries that capture the conceptual understanding of the original query, helping to retrieve more general context before addressing specific details.

### Sub-query Decomposition 

Complex queries are broken down into simpler sub-queries, with each sub-query targeting a specific aspect of the original question. The results from each sub-query are then combined to provide comprehensive context.

### Implementation Architecture

```mermaid
flowchart TD
    originalQuery["Original User Query"] --> queryAnalyzer["Query Analysis Component"]
    queryAnalyzer --> rewriteEngine["Query Rewrite Engine"]
    queryAnalyzer --> stepBackEngine["Step-back Prompt Engine"]
    queryAnalyzer --> decompositionEngine["Sub-query Decomposition Engine"]
    
    rewriteEngine --> rewrittenQuery["Rewritten Query"]
    stepBackEngine --> broadQuery["Broader Context Query"]
    decompositionEngine --> subQuery1["Sub-query 1"]
    decompositionEngine --> subQuery2["Sub-query 2"]
    decompositionEngine --> subQueryN["Sub-query N"]
    
    rewrittenQuery --> retrieval1["Retrieval Process"]
    broadQuery --> retrieval2["Retrieval Process"]
    subQuery1 --> retrieval3["Retrieval Process"]
    subQuery2 --> retrieval4["Retrieval Process"]
    subQueryN --> retrievalN["Retrieval Process"]
    
    retrieval1 --> resultMerger["Result Merger"]
    retrieval2 --> resultMerger
    retrieval3 --> resultMerger
    retrieval4 --> resultMerger
    retrievalN --> resultMerger
    
    resultMerger --> finalContext["Final Context Set"]
```

Sources: [README.md:174-185](), [all_rag_techniques/query_transformations.ipynb]()

## Hypothetical Document Embedding (HyDE)

HyDE addresses the query-document style mismatch by generating hypothetical documents that would answer the query, then using these documents for embedding and retrieval.

### How HyDE Works

1. The system generates a hypothetical document that would answer the user's query
2. This hypothetical document is embedded (not the original query)
3. The embedding is used to retrieve relevant documents from the vector store
4. Retrieved documents provide context for the final answer

```mermaid
flowchart LR
    query["User Query"] --> genHyp["Generate\nHypothetical Answer"]
    genHyp --> hypDoc["Hypothetical\nDocument"]
    hypDoc --> embed["Embed\nHypothetical Doc"]
    embed --> retrieve["Retrieve\nSimilar Documents"]
    retrieve --> context["Context for LLM"]
```

HyDE improves retrieval by bridging the gap between query format and document format - embedding an answer-like text rather than a question-like text.

Sources: [README.md:177-189]()

## Hypothetical Prompt Embedding (HyPE)

HyPE is an advancement over HyDE that moves the hypothetical generation to the indexing phase rather than the query phase, significantly reducing runtime computational overhead.

### How HyPE Works

1. **Indexing Phase**: For each document chunk, HyPE generates multiple hypothetical questions that the chunk would answer
2. **Storage**: Both the chunk and its generated questions are embedded and stored in the vector database
3. **Query Phase**: The user query is directly matched against both stored document embeddings and question embeddings
4. **Retrieval**: The system retrieves documents based on similarity to either their content or their associated questions

```mermaid
flowchart TB
    subgraph "HyPE Indexing Phase"
        docs["Document\nChunks"] --> genQ["Generate\nHypothetical Questions"]
        genQ --> questions["Multiple Questions\nPer Chunk"]
        questions --> embedQ["Embed\nQuestions"]
        embedQ --> store["Vector\nStore"]
    end
    
    subgraph "HyPE Query Phase"
        query["User Query"] --> embedU["Embed\nUser Query"]
        embedU --> match["Match Against\nQuestion Embeddings"]
        store --> match
        match --> chunks["Retrieved\nChunks"]
    end
```

### Key Implementation Components

The HyPE implementation in this repository consists of several critical components that bridge natural language processing with vector storage:

#### HyPE Class Architecture

```mermaid
classDiagram
    class HyPE {
        -FAISS vector_store
        -VectorStoreRetriever chunks_query_retriever
        -dict time_records
        +__init__(path, chunk_size, chunk_overlap, n_retrieved)
        +generate_hypothetical_prompt_embeddings(chunk_text)
        +prepare_vector_store(chunks)
        +encode_pdf(path, chunk_size, chunk_overlap)
        +run(query)
    }
    
    class generate_hypothetical_prompt_embeddings {
        +ChatOpenAI llm
        +OpenAIEmbeddings embedding_model
        +PromptTemplate question_gen_prompt
        +Chain question_chain
        +StrOutputParser parser
    }
    
    class prepare_vector_store {
        +FAISS vector_store
        +ThreadPoolExecutor executor
        +InMemoryDocstore docstore
        +IndexFlatL2 faiss_index
    }
    
    class encode_pdf {
        +PyPDFLoader loader
        +RecursiveCharacterTextSplitter text_splitter
        +replace_t_with_space cleaner
    }
    
    HyPE --> generate_hypothetical_prompt_embeddings
    HyPE --> prepare_vector_store
    HyPE --> encode_pdf
```

#### Core Processing Pipeline

```mermaid
flowchart TD
    pdfPath["PDF File Path"] --> PyPDFLoader["PyPDFLoader.load()"]
    PyPDFLoader --> RecursiveCharacterTextSplitter["RecursiveCharacterTextSplitter\n(chunk_size=1000, overlap=200)"]
    RecursiveCharacterTextSplitter --> cleanedTexts["replace_t_with_space(texts)"]
    
    cleanedTexts --> ThreadPoolExecutor["ThreadPoolExecutor\n(parallel processing)"]
    ThreadPoolExecutor --> generateQuestions["generate_hypothetical_prompt_embeddings()"]
    
    generateQuestions --> ChatOpenAI["ChatOpenAI(temperature=0, model='gpt-4o-mini')"]
    ChatOpenAI --> PromptTemplate["PromptTemplate.from_template()"]
    PromptTemplate --> questionList["List of hypothetical questions"]
    
    questionList --> OpenAIEmbeddings["OpenAIEmbeddings.embed_documents()"]
    OpenAIEmbeddings --> embeddings["Question embeddings"]
    
    embeddings --> FAISS["FAISS.add_embeddings()"]
    FAISS --> VectorStoreRetriever["VectorStoreRetriever(k=3)"]
```

The implementation process involves:

1. **Text Preprocessing**: Documents are loaded using `PyPDFLoader` and split into chunks using `RecursiveCharacterTextSplitter`
2. **Question Generation**: Each chunk is processed by `ChatOpenAI` to generate multiple potential questions via `PromptTemplate`
3. **Embedding Generation**: Questions are embedded using `OpenAIEmbeddings` with the `text-embedding-3-small` model
4. **Vector Store Creation**: Embeddings are stored in a `FAISS` index with `InMemoryDocstore` for efficient similarity search

Sources: [all_rag_techniques/HyPE_Hypothetical_Prompt_Embeddings.ipynb:210-318](), [all_rag_techniques_runnable_scripts/HyPE_Hypothetical_Prompt_Embeddings.py:21-108]()

### Benefits of HyPE over HyDE

HyPE offers several advantages compared to HyDE:

| Feature | HyDE | HyPE |
|---------|------|------|
| Generation Timing | At query time | At indexing time |
| Runtime Overhead | High (LLM call per query) | Low (no LLM calls at query time) |
| Latency | Higher | Lower |
| Retrieval Quality | Good | Better (multiple question representations) |
| Implementation Complexity | Lower | Higher (requires preprocessing) |
| Scalability | Limited by query-time costs | Highly scalable for many queries |

HyPE improves retrieval precision by up to 42 percentage points and claim recall by up to 45 percentage points according to research cited in the implementation.

Sources: [all_rag_techniques/HyPE_Hypothetical_Prompt_Embeddings.ipynb:44-66]()

## Document Augmentation with Question Generation

While distinct from direct query enhancement, document augmentation with question generation shares conceptual similarities. This technique enriches documents at indexing time by generating and storing potential questions alongside document content.

### Implementation Architecture

The document augmentation system uses a two-tier approach with configurable question generation levels:

```mermaid
flowchart TD
    subgraph "Configuration"
        QuestionGeneration["QuestionGeneration Enum"]
        QuestionGeneration --> DOCUMENT_LEVEL["DOCUMENT_LEVEL = 1"]
        QuestionGeneration --> FRAGMENT_LEVEL["FRAGMENT_LEVEL = 2"]
    end
    
    subgraph "Document Processing"
        pdfContent["PDF Content"] --> split_document["split_document()\n(DOCUMENT_MAX_TOKENS=4000)"]
        split_document --> textDocuments["Text Documents"]
        textDocuments --> fragmentSplit["split_document()\n(FRAGMENT_MAX_TOKENS=128)"]
        fragmentSplit --> textFragments["Text Fragments"]
    end
    
    subgraph "Question Generation Engine"
        textFragments --> generate_questions["generate_questions()"]
        generate_questions --> ChatOpenAI["ChatOpenAI(model='gpt-4o-mini')"]
        ChatOpenAI --> PromptTemplate["PromptTemplate + QuestionList"]
        PromptTemplate --> clean_and_filter_questions["clean_and_filter_questions()"]
        clean_and_filter_questions --> questionSet["Filtered Question Set"]
    end
    
    subgraph "Vector Store Creation"
        questionSet --> Document["Document objects"]
        textFragments --> Document
        Document --> OpenAIEmbeddingsWrapper["OpenAIEmbeddingsWrapper"]
        OpenAIEmbeddingsWrapper --> FAISS["FAISS.from_documents()"]
        FAISS --> VectorStoreRetriever["VectorStoreRetriever(k=1)"]
    end
```

### Core Classes and Functions

The implementation uses several key classes that bridge document processing with question generation:

```mermaid
classDiagram
    class QuestionGeneration {
        <<enumeration>>
        DOCUMENT_LEVEL: int = 1
        FRAGMENT_LEVEL: int = 2
    }
    
    class QuestionList {
        +List~str~ question_list
    }
    
    class OpenAIEmbeddingsWrapper {
        +embed_query(query: str): List~float~
        +__call__(query: str): List~float~
    }
    
    class process_documents {
        +split_document(content, chunk_size, overlap)
        +generate_questions(text): List~str~
        +clean_and_filter_questions(questions)
        +FAISS.from_documents()
    }
    
    QuestionGeneration --> process_documents
    QuestionList --> generate_questions
    OpenAIEmbeddingsWrapper --> process_documents
```

### Implementation Details

1. **Document Splitting**: Content is split using `split_document()` with configurable token limits (`DOCUMENT_MAX_TOKENS=4000`, `FRAGMENT_MAX_TOKENS=128`)
2. **Question Generation**: The `generate_questions()` function uses `ChatOpenAI` with structured output via `QuestionList` 
3. **Question Filtering**: `clean_and_filter_questions()` removes numbered prefixes and ensures questions end with '?'
4. **Dual Storage**: Both original fragments and generated questions are stored as `Document` objects with metadata
5. **Flexible Retrieval**: `VectorStoreRetriever` can match against either document content or augmented questions

This approach effectively expands the "surface area" of documents that can be matched by user queries through the dual indexing of content and questions.

Sources: [all_rag_techniques/document_augmentation.ipynb:143-415]()

## Integration Considerations

When implementing query enhancement techniques, consider:

1. **Computational Overhead**: Techniques like HyDE require additional LLM calls during query processing, increasing latency
2. **Storage Requirements**: Techniques like HyPE require more storage space to maintain multiple representations
3. **Query Complexity**: More complex queries may benefit from decomposition, while simpler queries may work well with rewriting
4. **Domain Specificity**: Some domains may benefit from specialized query transformations

The choice of technique should be guided by your specific application requirements, latency constraints, and the nature of your document corpus and expected queries.

## Code Examples

### HyPE Implementation

The core of the HyPE implementation involves generating hypothetical questions through the `generate_hypothetical_prompt_embeddings()` function:

#### Question Generation Process

The `generate_hypothetical_prompt_embeddings()` function in [all_rag_techniques/HyPE_Hypothetical_Prompt_Embeddings.ipynb:215-249]() implements the core logic:

- Uses `ChatOpenAI(temperature=0, model_name="gpt-4o-mini")` for consistent question generation
- Applies `PromptTemplate.from_template()` with specific instructions for question formatting
- Processes responses with `StrOutputParser()` and custom parsing logic
- Returns tuple of `(chunk_text, embedding_vectors)` for vector store population

#### Parallel Vector Store Creation

The `prepare_vector_store()` function in [all_rag_techniques/HyPE_Hypothetical_Prompt_Embeddings.ipynb:274-318]() handles concurrent processing:

- Uses `ThreadPoolExecutor` for parallel question generation across chunks
- Implements `tqdm` progress tracking for long-running processes
- Initializes `FAISS` vector store with `IndexFlatL2` for L2 distance similarity
- Creates `InMemoryDocstore` for fast document lookup
- Stores multiple embeddings per chunk via `add_embeddings()` method

#### Document Processing Pipeline

The `encode_pdf()` function in [all_rag_techniques/HyPE_Hypothetical_Prompt_Embeddings.ipynb:341-368]() orchestrates the full pipeline:

- Loads documents using `PyPDFLoader(path).load()`
- Applies `RecursiveCharacterTextSplitter` with configurable `chunk_size` and `chunk_overlap`
- Preprocesses text with `replace_t_with_space()` utility function
- Delegates to `prepare_vector_store()` for final vector store creation

#### HyPE Class Interface

The runnable script implementation in [all_rag_techniques_runnable_scripts/HyPE_Hypothetical_Prompt_Embeddings.py:21-47]() provides a clean class interface:

- `HyPE.__init__()` handles document encoding and retriever setup
- `HyPE.run(query)` provides the main query execution method
- Tracks processing time via `self.time_records` dictionary
- Creates `VectorStoreRetriever` with configurable `k` parameter for result count

Sources: [all_rag_techniques/HyPE_Hypothetical_Prompt_Embeddings.ipynb:215-318](), [all_rag_techniques_runnable_scripts/HyPE_Hypothetical_Prompt_Embeddings.py:21-108]()

## Performance Considerations

Query enhancement techniques can significantly improve retrieval performance but come with tradeoffs:

- **Latency vs. Quality**: Techniques like HyDE improve quality but increase latency
- **Storage vs. Flexibility**: Techniques like HyPE require more storage but offer better runtime performance
- **Preprocessing Overhead**: Techniques that shift work to indexing time require more upfront computation

For production systems, consider:

1. Implementing caching for query transformations
2. Parallelizing processing where possible
3. Monitoring LLM token usage for cost management
4. Periodically re-evaluating and refreshing generated questions/documents

The repository includes evaluation code to help measure the impact of these techniques on retrieval performance.

Sources: [all_rag_techniques/HyPE_Hypothetical_Prompt_Embeddings.ipynb:60-73]()

---

# Page: Query Transformations

# Query Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [all_rag_techniques/adaptive_retrieval.ipynb](all_rag_techniques/adaptive_retrieval.ipynb)
- [all_rag_techniques/contextual_compression.ipynb](all_rag_techniques/contextual_compression.ipynb)
- [evaluation/define_evaluation_metrics.ipynb](evaluation/define_evaluation_metrics.ipynb)
- [evaluation/evaluation_deep_eval.ipynb](evaluation/evaluation_deep_eval.ipynb)
- [images/subscribe-button.svg](images/subscribe-button.svg)

</details>



## Purpose and Scope

Query Transformations is a **Query Enhancement** technique that modifies and expands user queries to improve retrieval effectiveness in RAG systems. This page covers three core transformation strategies: **Query Rewriting**, **Step-back Prompting**, and **Sub-query Decomposition**. These techniques operate before retrieval, transforming the original query into one or more optimized queries that yield better-aligned documents.

For hypothetical document/prompt generation approaches to query enhancement, see [HyDE and HyPE](#3.2). For query routing and classification strategies, see [Adaptive Retrieval](#5.4).

---

## Overview

Query Transformations address a fundamental challenge in RAG systems: user queries are often suboptimal for retrieval. They may be too vague, too specific, or fail to capture the underlying information need. The three transformation techniques solve different problems:

| Technique | Purpose | Output |
|-----------|---------|--------|
| **Query Rewriting** | Reformulate queries for clearer retrieval semantics | Single enhanced query |
| **Step-back Prompting** | Generate broader, conceptual queries for better context | Single abstracted query |
| **Sub-query Decomposition** | Break complex analytical queries into atomic sub-questions | Multiple focused queries |

Sources: [README.md:220-233]()

---

## Architecture and Pipeline Position

```mermaid
graph LR
    UserQuery["User Query"]
    
    subgraph "Query Transformations"
        Classifier["Query Analysis"]
        Rewrite["Query Rewriting"]
        StepBack["Step-back Prompting"]
        Decompose["Sub-query Decomposition"]
    end
    
    subgraph "Retrieval Layer"
        VectorDB["FAISS Vector Store"]
        Retriever["Base Retriever"]
    end
    
    subgraph "Generation"
        LLM["ChatOpenAI"]
    end
    
    UserQuery --> Classifier
    Classifier -->|"Simple factual"| Rewrite
    Classifier -->|"Conceptual"| StepBack
    Classifier -->|"Complex analytical"| Decompose
    
    Rewrite --> VectorDB
    StepBack --> VectorDB
    Decompose --> VectorDB
    
    VectorDB --> Retriever
    Retriever --> LLM
    
    LLM --> Response["Final Response"]
```

**Pipeline Position**: Query Transformations operate in the **Query Processing** stage, after user input but before retrieval. This early-stage intervention ensures that downstream retrieval mechanisms work with optimized queries rather than raw user input.

**Integration Point**: The transformed queries are passed directly to `vectorstore.similarity_search()` or used with LangChain retrievers. No changes to the vector store or embedding model are required.

Sources: [README.md:220-233](), [all_rag_techniques/adaptive_retrieval.ipynb:248-254]()

---

## Query Rewriting

### Concept

Query Rewriting uses an LLM to reformulate the user's query into a version that is clearer, more specific, or better aligned with the document corpus. The transformation preserves the original intent while improving semantic matching.

**Example Transformation**:
- Original: "tell me about climate policy"
- Rewritten: "What are the key components of international climate policy frameworks, including the Paris Agreement and UNFCCC?"

### Implementation Pattern

```mermaid
graph TB
    Input["Original Query"]
    
    subgraph "LLM Chain"
        Template["PromptTemplate"]
        LLM["ChatOpenAI"]
    end
    
    Output["Enhanced Query"]
    Retrieval["similarity_search(enhanced_query)"]
    
    Input --> Template
    Template --> LLM
    LLM --> Output
    Output --> Retrieval
```

The implementation follows a standard LangChain pattern:

1. **PromptTemplate** defines the rewriting instruction
2. **ChatOpenAI** (typically `gpt-4o` or `gpt-4o-mini`) performs the transformation
3. **LLMChain** or LCEL pipes the components together
4. Enhanced query replaces original in retrieval

**Typical Prompt Structure**:
```
Enhance this factual query for better information retrieval: {query}
```

Sources: [all_rag_techniques/adaptive_retrieval.ipynb:248-254](), [README.md:230]()

---

## Step-back Prompting

### Concept

Step-back Prompting generates a **broader, more abstract** version of the query to retrieve high-level context before answering the specific question. This technique is particularly effective for queries requiring conceptual understanding or background knowledge.

**Example Transformation**:
- Original: "What is the GDP growth rate of France in 2023?"
- Step-back: "What are the economic indicators used to measure a country's economic performance?"

The step-back query retrieves foundational context (e.g., definitions of GDP, economic measurement concepts), which helps the LLM better interpret specific retrieved facts.

### Two-Stage Retrieval Pattern

```mermaid
graph TB
    Query["Original Query"]
    
    subgraph "Stage 1: Step-back"
        StepBackPrompt["PromptTemplate:<br/>Generate broader query"]
        StepBackLLM["ChatOpenAI"]
        AbstractQuery["Abstract Query"]
        ContextRetrieval["Retrieve<br/>conceptual context"]
    end
    
    subgraph "Stage 2: Original"
        OriginalRetrieval["Retrieve<br/>specific facts"]
    end
    
    subgraph "Combination"
        Merge["Combine<br/>contexts"]
        FinalLLM["ChatOpenAI<br/>generation"]
    end
    
    Query --> StepBackPrompt
    StepBackPrompt --> StepBackLLM
    StepBackLLM --> AbstractQuery
    AbstractQuery --> ContextRetrieval
    
    Query --> OriginalRetrieval
    
    ContextRetrieval --> Merge
    OriginalRetrieval --> Merge
    Merge --> FinalLLM
```

**Benefits**:
- Provides foundational knowledge for complex queries
- Reduces hallucination by grounding specific answers in general concepts
- Improves answer quality for queries requiring reasoning

**Typical Prompt Structure**:
```
Generate a broader, more conceptual question that would help understand: {query}
```

Sources: [README.md:231]()

---

## Sub-query Decomposition

### Concept

Sub-query Decomposition breaks complex, multi-part queries into **simpler, atomic sub-questions** that can be answered independently. This is essential for analytical queries that span multiple dimensions or require synthesis of information from different sources.

**Example Transformation**:
- Original: "How does the Earth's distance from the Sun affect its climate?"
- Sub-queries:
  1. "What is the Earth's distance from the Sun?"
  2. "How does solar radiation vary with distance from the Sun?"
  3. "What are the mechanisms by which solar radiation affects climate?"
  4. "What role does the greenhouse effect play in Earth's climate regulation?"

### Multi-Retrieval Architecture

```mermaid
graph TB
    ComplexQuery["Complex Query"]
    
    subgraph "Decomposition"
        DecomposePrompt["PromptTemplate:<br/>Generate k sub-questions"]
        DecomposeLLM["ChatOpenAI"]
        SubQueries["SubQueries<br/>[q1, q2, ..., qk]"]
    end
    
    subgraph "Parallel Retrieval"
        R1["similarity_search(q1)"]
        R2["similarity_search(q2)"]
        RN["similarity_search(qk)"]
    end
    
    subgraph "Post-Processing"
        Dedupe["Deduplication"]
        Diversity["Diversity<br/>Filtering"]
    end
    
    Generation["ChatOpenAI<br/>synthesis"]
    
    ComplexQuery --> DecomposePrompt
    DecomposePrompt --> DecomposeLLM
    DecomposeLLM --> SubQueries
    
    SubQueries --> R1
    SubQueries --> R2
    SubQueries --> RN
    
    R1 --> Dedupe
    R2 --> Dedupe
    RN --> Dedupe
    
    Dedupe --> Diversity
    Diversity --> Generation
```

**Implementation Details**:
- Uses Pydantic models (e.g., `SubQueries` with `sub_queries: List[str]`) for structured output
- Retrieves `k=2` or `k=3` documents per sub-query
- Applies diversity filtering to avoid redundant context
- Concatenates results for final generation

**Typical Prompt Structure**:
```
Generate {k} sub-questions that comprehensively cover: {query}
```

Sources: [all_rag_techniques/adaptive_retrieval.ipynb:291-329](), [README.md:232]()

---

## Implementation Code Entities

### Core Components

The implementation uses standard LangChain building blocks with structured output for reliability:

```mermaid
graph TB
    subgraph "LangChain Components"
        PT["PromptTemplate"]
        LLM["ChatOpenAI<br/>(gpt-4o or gpt-4o-mini)"]
        Chain["LLMChain or LCEL pipe"]
    end
    
    subgraph "Pydantic Models"
        SubQ["SubQueries<br/>BaseModel"]
        Selected["SelectedIndices<br/>BaseModel"]
    end
    
    subgraph "Retrieval"
        FAISS["FAISS.from_documents()"]
        Embed["OpenAIEmbeddings"]
        Search["db.similarity_search()"]
    end
    
    PT --> Chain
    LLM --> Chain
    Chain --> SubQ
    Chain --> Selected
    
    Search --> FAISS
    Embed --> FAISS
```

### Key Classes and Functions

| Component | Type | Purpose |
|-----------|------|---------|
| `PromptTemplate` | LangChain class | Defines transformation instructions with `{query}` placeholder |
| `ChatOpenAI` | LLM wrapper | Executes query transformation, typically with `temperature=0` |
| `with_structured_output()` | Method | Constrains LLM output to Pydantic schema |
| `SubQueries` | Pydantic model | Schema for sub-query list: `sub_queries: List[str]` |
| `LLMChain` or LCEL `\|` | Chain type | Connects prompt → LLM → output |
| `FAISS.similarity_search()` | Method | Executes retrieval with transformed query |

**Example Code Pattern** (from adaptive retrieval):
```python
sub_queries_prompt = PromptTemplate(
    input_variables=["query", "k"],
    template="Generate {k} sub-questions for: {query}"
)
sub_queries_chain = sub_queries_prompt | llm.with_structured_output(SubQueries)
```

Sources: [all_rag_techniques/adaptive_retrieval.ipynb:291-311](), [all_rag_techniques/adaptive_retrieval.ipynb:146-168]()

---

## Integration with Retrieval Strategies

Query Transformations are often integrated into adaptive retrieval systems that select the appropriate transformation based on query classification:

```mermaid
graph LR
    Query["User Query"]
    
    subgraph "Classification"
        QC["QueryClassifier"]
        Cat["categories_options<br/>Pydantic model"]
    end
    
    subgraph "Strategy Selection"
        Fact["FactualRetrievalStrategy<br/>(uses Query Rewriting)"]
        Anal["AnalyticalRetrievalStrategy<br/>(uses Sub-query Decomposition)"]
        Cont["ContextualRetrievalStrategy<br/>(uses Query Rewriting)"]
    end
    
    Retrieval["Retrieval Execution"]
    
    Query --> QC
    QC --> Cat
    
    Cat -->|"Factual"| Fact
    Cat -->|"Analytical"| Anal
    Cat -->|"Contextual"| Cont
    
    Fact --> Retrieval
    Anal --> Retrieval
    Cont --> Retrieval
```

**Classification Prompt**:
```
Classify the following query into one of these categories: 
Factual, Analytical, Opinion, or Contextual.
Query: {query}
Category:
```

The `AdaptiveRetriever` class encapsulates this pattern, selecting the transformation strategy based on query type.

Sources: [all_rag_techniques/adaptive_retrieval.ipynb:178-200](), [all_rag_techniques/adaptive_retrieval.ipynb:440-454]()

---

## Runnable Script Structure

The production-ready script at `all_rag_techniques_runnable_scripts/query_transformations.py` provides:

1. **Environment setup** with `load_dotenv()` and OpenAI API key configuration
2. **Vector store creation** using `encode_pdf()` helper function
3. **Three transformation functions**:
   - `rewrite_query(query: str) -> str`
   - `generate_step_back_query(query: str) -> str`
   - `decompose_query(query: str) -> List[str]`
4. **Example usage** demonstrating each technique
5. **Retrieval integration** showing how to pass transformed queries to `vector_store.similarity_search()`

Sources: [README.md:224]()

---

## Benefits and Trade-offs

### Benefits

| Benefit | Explanation |
|---------|-------------|
| **Improved Relevance** | Transformed queries better match document embeddings |
| **Conceptual Grounding** | Step-back prompts retrieve foundational knowledge |
| **Comprehensive Coverage** | Sub-query decomposition ensures all aspects are addressed |
| **Reduced Ambiguity** | Rewriting clarifies vague or poorly-formed queries |
| **Framework Agnostic** | Works with any vector store (FAISS, Pinecone, Weaviate, etc.) |

### Trade-offs

| Consideration | Impact |
|---------------|--------|
| **Latency** | Additional LLM call(s) before retrieval adds 1-3 seconds |
| **Cost** | Query transformation consumes tokens (~100-500 per query) |
| **Determinism** | Non-deterministic LLM output may vary between runs |
| **Over-transformation** | May introduce irrelevant concepts not in original query |
| **Complexity** | Requires prompt engineering and error handling |

**Mitigation Strategies**:
- Use `temperature=0` for consistency
- Cache transformed queries for repeated queries
- Use smaller models (`gpt-4o-mini`) for cost efficiency
- Validate transformed queries before retrieval
- Monitor transformation quality with evaluation metrics (see [DeepEval](#10.1) and [GroUSE](#10.2))

Sources: [README.md:220-233](), [all_rag_techniques/adaptive_retrieval.ipynb:1-92]()

---

## Usage Example

Typical workflow for implementing query transformations:

```python
from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI

# 1. Initialize LLM
llm = ChatOpenAI(temperature=0, model_name="gpt-4o-mini")

# 2. Define transformation prompt
rewrite_prompt = PromptTemplate(
    input_variables=["query"],
    template="Enhance this query for better retrieval: {query}"
)

# 3. Create chain
rewrite_chain = rewrite_prompt | llm

# 4. Transform query
enhanced_query = rewrite_chain.invoke({"query": "climate policy"}).content

# 5. Retrieve with enhanced query
docs = vector_store.similarity_search(enhanced_query, k=4)
```

For sub-query decomposition, use structured output:

```python
from pydantic import BaseModel, Field
from typing import List

class SubQueries(BaseModel):
    sub_queries: List[str] = Field(
        description="List of sub-queries",
        example=["What is X?", "How does Y work?"]
    )

# Chain with structured output
decompose_chain = decompose_prompt | llm.with_structured_output(SubQueries)
result = decompose_chain.invoke({"query": complex_query, "k": 4})

# Retrieve for each sub-query
all_docs = []
for sub_query in result.sub_queries:
    all_docs.extend(vector_store.similarity_search(sub_query, k=2))
```

Sources: [all_rag_techniques/adaptive_retrieval.ipynb:236-276](), [all_rag_techniques/adaptive_retrieval.ipynb:287-330]()

---

## Relationship to Other Techniques

Query Transformations complement other RAG enhancement techniques:

- **HyDE/HyPE (#3.2)**: Both generate alternative representations, but HyDE creates hypothetical documents while Query Transformations refine queries
- **Adaptive Retrieval (#5.4)**: Uses Query Transformations as part of strategy selection
- **Fusion Retrieval (#5.1)**: Can combine transformed queries with keyword-based BM25 search
- **Contextual Compression (#4.4)**: Post-retrieval filtering vs. pre-retrieval transformation
- **Reranking (#5.2)**: Complementary—transformations improve initial retrieval, reranking refines results

Sources: [README.md:220-268]()

---

# Page: HyDE and HyPE

# HyDE and HyPE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/subscribe-button.svg](images/subscribe-button.svg)

</details>



## Purpose and Scope

This document covers two query enhancement techniques that improve retrieval accuracy by transforming queries into hypothetical content: **HyDE (Hypothetical Document Embeddings)** and **HyPE (Hypothetical Prompt Embeddings)**. Both techniques address the semantic gap between user queries and indexed documents but employ different strategies and timing for hypothesis generation.

For other query enhancement techniques like rewriting and decomposition, see [Query Transformations](#3.1). For techniques that augment document content rather than queries, see [Document Augmentation](#4.5).

**Sources:** [README.md:220-264]()

---

## Overview

HyDE and HyPE are query enhancement techniques that operate on different sides of the retrieval process:

| Aspect | HyDE | HyPE |
|--------|------|------|
| **Full Name** | Hypothetical Document Embeddings | Hypothetical Prompt Embeddings |
| **Generation Timing** | Query time (runtime) | Index time (preprocessing) |
| **What Gets Generated** | Hypothetical answer to query | Hypothetical questions for each chunk |
| **Matching Task** | Query → Hypothetical answer → Document | Query → Hypothetical question → Chunk |
| **LLM Calls at Query Time** | Yes (generates answer) | No (questions pre-generated) |
| **Performance Impact** | Higher latency | Lower latency |
| **Reported Improvements** | Alignment improvement | +42pp context precision, +45pp claim recall |

**Sources:** [README.md:234-264]()

---

## Conceptual Comparison

```mermaid
graph TB
    subgraph "Traditional RAG"
        Q1["User Query"]
        E1["Embed Query"]
        S1["Similarity Search"]
        D1["Document Chunks"]
        
        Q1 --> E1
        E1 --> S1
        D1 --> S1
    end
    
    subgraph "HyDE Approach"
        Q2["User Query"]
        LLM1["LLM: Generate<br/>Hypothetical Answer"]
        E2["Embed Answer"]
        S2["Similarity Search"]
        D2["Document Chunks"]
        
        Q2 --> LLM1
        LLM1 --> E2
        E2 --> S2
        D2 --> S2
    end
    
    subgraph "HyPE Approach"
        Q3["User Query"]
        E3["Embed Query"]
        S3["Similarity Search"]
        HQ["Hypothetical Questions<br/>pre-generated per chunk"]
        D3["Document Chunks"]
        
        Q3 --> E3
        E3 --> S3
        HQ --> S3
        HQ -.linked to.-> D3
    end
```

**Sources:** [README.md:234-264]()

---

## HyDE: Hypothetical Document Embeddings

### Concept

HyDE generates a hypothetical answer to the user's query at runtime, then uses that generated answer's embedding to search for similar document chunks. The hypothesis is that a generated answer is semantically closer to the actual answer-containing documents than the raw query.

### Implementation Architecture

```mermaid
graph LR
    Query["User Query:<br/>'What are the risks<br/>of climate change?'"]
    
    LLM["LLM Generation<br/>GPT-4o/GPT-4o-mini"]
    
    HypDoc["Hypothetical Document:<br/>'Climate change poses risks<br/>including rising sea levels,<br/>extreme weather events...'"]
    
    Embed["Embedding Model<br/>text-embedding-ada-002"]
    
    Vector["Vector Embedding"]
    
    FAISS["FAISS Vector Store<br/>similarity search"]
    
    Chunks["Retrieved<br/>Document Chunks"]
    
    Gen["Final LLM<br/>Generation"]
    
    Query --> LLM
    LLM --> HypDoc
    HypDoc --> Embed
    Embed --> Vector
    Vector --> FAISS
    FAISS --> Chunks
    Chunks --> Gen
```

**Sources:** [README.md:234-245]()

### Implementation Files

The HyDE technique is implemented in multiple formats:

| Format | File Path | Purpose |
|--------|-----------|---------|
| Notebook | `all_rag_techniques/HyDe_Hypothetical_Document_Embedding.ipynb` | Educational implementation with explanations |
| Runnable Script | `all_rag_techniques_runnable_scripts/HyDe_Hypothetical_Document_Embedding.py` | Production-ready implementation |

**Sources:** [README.md:139, 235-236]()

### Key Components

The HyDE pipeline involves several distinct stages:

1. **Query Reception**: User submits query
2. **Hypothesis Generation**: LLM generates hypothetical answer
3. **Embedding Generation**: Hypothetical answer is embedded using same model as documents
4. **Similarity Search**: FAISS performs vector similarity search
5. **Context Assembly**: Retrieved chunks are assembled
6. **Final Generation**: LLM generates final answer using retrieved context

**Trade-offs:**
- ✅ Improved semantic alignment between query and documents
- ✅ Works well when queries are far from document language
- ❌ Adds LLM call latency at query time
- ❌ Hypothetical answer quality depends on LLM knowledge

**Sources:** [README.md:234-245]()

---

## HyPE: Hypothetical Prompt Embeddings

### Concept

HyPE pre-generates hypothetical questions for each document chunk during indexing, transforming retrieval into a **question-to-question matching task**. Instead of matching a user query against document content, the system matches the query against pre-generated questions that each chunk could answer.

### Implementation Architecture

```mermaid
graph TB
    subgraph "Indexing Phase - One-Time Preprocessing"
        Doc["Document Chunks"]
        LLM_I["LLM:<br/>Generate Questions<br/>for Each Chunk"]
        Questions["Hypothetical Questions:<br/>'What are climate risks?'<br/>'How does warming affect seas?'<br/>..."]
        Embed_I["Embedding Model<br/>text-embedding-ada-002"]
        Store["FAISS Vector Store<br/>questions + chunk mappings"]
        
        Doc --> LLM_I
        LLM_I --> Questions
        Questions --> Embed_I
        Embed_I --> Store
        Doc -.chunk_id mapping.-> Store
    end
    
    subgraph "Query Phase - Runtime"
        Query["User Query"]
        Embed_Q["Embed Query<br/>NO LLM call"]
        Search["FAISS<br/>Similarity Search"]
        Map["Map Questions<br/>to Chunks"]
        Retrieved["Retrieved Chunks"]
        Gen["LLM Generation"]
        
        Query --> Embed_Q
        Embed_Q --> Search
        Store --> Search
        Search --> Map
        Map --> Retrieved
        Retrieved --> Gen
    end
```

**Sources:** [README.md:249-264]()

### Implementation Files

The HyPE technique is implemented in multiple formats:

| Format | File Path | Purpose |
|--------|-----------|---------|
| Notebook | `all_rag_techniques/HyPE_Hypothetical_Prompt_Embedding.ipynb` | Educational implementation with explanations |
| Runnable Script | `all_rag_techniques_runnable_scripts/HyPE_Hypothetical_Prompt_Embeddings.py` | Production-ready implementation |

**Sources:** [README.md:140, 250-251]()

### Key Components and Benefits

**Indexing Phase Components:**
1. **Document Chunking**: Documents split into chunks
2. **Question Generation**: LLM generates multiple hypothetical questions per chunk
3. **Question Embedding**: Questions embedded using standard embedding model
4. **Mapping Storage**: Questions stored with references to source chunks

**Query Phase Components:**
1. **Query Embedding**: User query embedded (no LLM call)
2. **Question Matching**: Query embedding matched against question embeddings
3. **Chunk Retrieval**: Best-matching questions map to their source chunks
4. **Final Generation**: Retrieved chunks used for answer generation

**Performance Characteristics:**
- ✅ No LLM calls at query time (faster retrieval)
- ✅ Question-to-question matching improves alignment
- ✅ +42 percentage points context precision improvement
- ✅ +45 percentage points claim recall improvement
- ❌ Increased storage requirements (multiple questions per chunk)
- ❌ Higher upfront indexing cost (one-time)

**Sources:** [README.md:249-264]()

---

## Technical Implementation Details

### Framework Integration

Both techniques integrate with the dual-framework architecture:

```mermaid
graph TB
    subgraph "HyDE Implementation Stack"
        LC_H["LangChain<br/>Implementation"]
        OpenAI_H["OpenAI API<br/>GPT-4o-mini"]
        Embed_H["OpenAI Embeddings<br/>text-embedding-ada-002"]
        FAISS_H["FAISS Vector Store"]
        Script_H["Runnable Script<br/>HyDe_Hypothetical_Document_Embedding.py"]
        
        LC_H --> OpenAI_H
        LC_H --> Embed_H
        LC_H --> FAISS_H
        Script_H --> LC_H
    end
    
    subgraph "HyPE Implementation Stack"
        LC_P["LangChain<br/>Implementation"]
        OpenAI_P["OpenAI API<br/>GPT-4o-mini<br/>indexing only"]
        Embed_P["OpenAI Embeddings<br/>text-embedding-ada-002"]
        FAISS_P["FAISS Vector Store"]
        Script_P["Runnable Script<br/>HyPE_Hypothetical_Prompt_Embeddings.py"]
        
        LC_P --> OpenAI_P
        LC_P --> Embed_P
        LC_P --> FAISS_P
        Script_P --> LC_P
    end
```

**Sources:** [README.md:139-140, 235-236, 250-251]()

### Embedding Model Consistency

Both techniques use the same embedding model (`text-embedding-ada-002`) for consistency:

| Stage | HyDE | HyPE |
|-------|------|------|
| Document Indexing | Standard chunk embedding | Multiple question embeddings per chunk |
| Query Processing | Hypothetical answer embedding | Standard query embedding |
| Search Operation | FAISS similarity search | FAISS similarity search |
| Embedding Dimensionality | 1536 (OpenAI ada-002) | 1536 (OpenAI ada-002) |

**Sources:** [README.md:234-264]()

---

## Decision Framework: When to Use Which

### HyDE Use Cases

**Optimal for:**
- Queries that are conceptually different from document language
- When document corpus uses technical/formal language but queries are casual
- Domain-specific retrieval where query reformulation helps
- Scenarios where latency increase is acceptable

**Example Scenario:**
```
Query: "How do I fix my broken laptop screen?"
HyDE generates: "To repair a laptop screen, you need to: 1. Power down device 
2. Remove bezel 3. Disconnect LCD cable 4. Install replacement panel..."
This generated text matches technical documentation better than the casual query.
```

**Sources:** [README.md:234-245]()

### HyPE Use Cases

**Optimal for:**
- High-throughput applications requiring low latency
- QA systems where documents naturally answer specific questions
- Production environments with cost constraints on LLM calls
- Scenarios with static or infrequently-updated document sets

**Example Scenario:**
```
Document chunk: "The board approved a $10M investment in renewable energy projects."
Pre-generated questions:
- "What investment did the board approve?"
- "How much was allocated to renewable energy?"
- "What decisions were made regarding energy projects?"

User query: "What renewable energy decisions were made?"
→ Matches pre-generated questions efficiently
```

**Sources:** [README.md:249-264]()

### Comparison Matrix

| Factor | HyDE | HyPE | Winner |
|--------|------|------|--------|
| **Query Latency** | Higher (extra LLM call) | Lower (no LLM call) | HyPE |
| **Indexing Cost** | Lower | Higher (questions generation) | HyDE |
| **Storage Requirements** | Standard | Higher (multiple questions/chunk) | HyDE |
| **Dynamic Content** | Better (no re-indexing) | Requires re-indexing | HyDE |
| **Alignment Quality** | Good | Better (+42pp precision) | HyPE |
| **Cost per Query** | Higher (LLM call) | Lower (embedding only) | HyPE |
| **Setup Complexity** | Simple | Moderate | HyDE |

**Sources:** [README.md:234-264]()

---

## Integration with RAG Pipeline

### Pipeline Position

Both techniques operate at the **Query Enhancement** stage of the RAG pipeline:

```mermaid
graph LR
    Input["User Query"]
    
    subgraph "Query Enhancement Stage"
        Choice{"Technique?"}
        HyDE_P["HyDE:<br/>Generate Answer"]
        HyPE_P["HyPE:<br/>Embed Query"]
        Transform["Query<br/>Transformations"]
    end
    
    Retrieval["Retrieval<br/>FAISS Search"]
    
    PostProcess["Post-Processing<br/>Reranking, Compression"]
    
    Generation["LLM Generation<br/>GPT-4o"]
    
    Input --> Choice
    Choice -->|"runtime generation"| HyDE_P
    Choice -->|"pre-indexed questions"| HyPE_P
    Choice -->|"other techniques"| Transform
    
    HyDE_P --> Retrieval
    HyPE_P --> Retrieval
    Transform --> Retrieval
    
    Retrieval --> PostProcess
    PostProcess --> Generation
```

**Sources:** [README.md:220-264]()

### Combination with Other Techniques

Both HyDE and HyPE can be combined with:

- **Reranking** ([Intelligent Reranking](#5.2)): Apply after retrieval to refine results
- **Contextual Compression** ([Contextual Compression](#4.4)): Compress retrieved chunks
- **Fusion Retrieval** ([Fusion Retrieval](#5.1)): Combine with BM25 keyword search
- **Adaptive Retrieval** ([Adaptive Retrieval](#5.4)): Route queries to HyDE/HyPE based on query type

**Sources:** [README.md:329-357, 409-430]()

---

## Additional Resources

### HyDE Resources

- **Blog Post**: [HyDE: Exploring Hypothetical Document Embeddings for AI Retrieval](https://open.substack.com/pub/diamantai/p/hyde-exploring-hypothetical-document)
- **Implementation**: [all_rag_techniques/HyDe_Hypothetical_Document_Embedding.ipynb]()
- **Production Script**: [all_rag_techniques_runnable_scripts/HyDe_Hypothetical_Document_Embedding.py]()

**Sources:** [README.md:244-245]()

### HyPE Resources

- **Research Paper**: [Hypothetical Prompt Embeddings (HyPE) Preprint](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5139335)
- **Implementation**: [all_rag_techniques/HyPE_Hypothetical_Prompt_Embedding.ipynb]()
- **Production Script**: [all_rag_techniques_runnable_scripts/HyPE_Hypothetical_Prompt_Embeddings.py]()

**Sources:** [README.md:262-264]()

---

## Implementation Considerations

### Common Infrastructure

Both techniques leverage shared infrastructure components documented in the repository:

| Component | Usage | Documentation |
|-----------|-------|---------------|
| `helper_functions.py` | Shared utilities for encoding and retrieval | See [Implementation Frameworks](#1.2) |
| FAISS Vector Store | Primary vector storage layer | Used universally across techniques |
| OpenAI API | LLM and embedding provider | GPT-4o-mini for generation, ada-002 for embeddings |

**Sources:** [README.md:139-140]()

### Evaluation

Both techniques can be evaluated using the evaluation frameworks:

- **DeepEval** ([DeepEval Framework](#10.1)): Assess faithfulness and contextual relevancy
- **GroUSE** ([GroUSE Evaluation Framework](#10.2)): Measure answer quality and completeness

**Sources:** [README.md:439-458]()

---

# Page: Context Enrichment Techniques

# Context Enrichment Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb](all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb)
- [all_rag_techniques/contextual_chunk_headers.ipynb](all_rag_techniques/contextual_chunk_headers.ipynb)
- [all_rag_techniques/dartboard.ipynb](all_rag_techniques/dartboard.ipynb)
- [all_rag_techniques/relevant_segment_extraction.ipynb](all_rag_techniques/relevant_segment_extraction.ipynb)
- [images/relevant-segment-extraction.svg](images/relevant-segment-extraction.svg)

</details>



## Purpose and Scope

This document covers advanced techniques for enhancing the contextual quality and relevance of retrieved information in RAG systems. Context enrichment methods improve retrieval accuracy by augmenting text chunks with additional semantic information, structural context, or generated content before embedding and storage.

For foundational chunking strategies, see [Foundational RAG Techniques](#2). For query-level enhancements, see [Query Enhancement Techniques](#3). For retrieval-time improvements, see [Advanced Retrieval Techniques](#5).

## Overview

Context enrichment techniques address a fundamental challenge in RAG systems: individual text chunks often lack sufficient context to be properly understood by both retrieval systems and language models. These methods operate at different stages of the document processing pipeline to improve retrieval quality and downstream generation accuracy.

**Context Enrichment Pipeline Architecture**

```mermaid
graph TB
    subgraph "Document Ingestion"
        RawDoc["Raw Document"]
        PyPDFLoader["PyPDFLoader / SimpleDirectoryReader"]
        Documents["List[Document]"]
    end
    
    subgraph "Chunking Layer"
        RecursiveSplitter["RecursiveCharacterTextSplitter"]
        SentenceWindow["SentenceWindowNodeParser"]
        ChunkedDocs["Chunked Documents"]
    end
    
    subgraph "Context Enrichment Methods"
        CCH["get_document_title() + prepend"]
        ContextWindow["window_metadata_key"]
        DocAug["generate_questions()"]
        RSE["greedy_dartsearch()"]
        ContextComp["LLMChainExtractor"]
    end
    
    subgraph "Embedding & Storage"
        OpenAIEmbed["OpenAIEmbedding / get_langchain_embedding_provider()"]
        FAISSIndex["FAISS.from_documents() / FaissVectorStore"]
        VectorStore["Vector Store"]
    end
    
    RawDoc --> PyPDFLoader
    PyPDFLoader --> Documents
    Documents --> RecursiveSplitter
    Documents --> SentenceWindow
    RecursiveSplitter --> ChunkedDocs
    SentenceWindow --> ChunkedDocs
    
    ChunkedDocs --> CCH
    ChunkedDocs --> ContextWindow
    ChunkedDocs --> DocAug
    ChunkedDocs --> RSE
    ChunkedDocs --> ContextComp
    
    CCH --> OpenAIEmbed
    ContextWindow --> OpenAIEmbed
    DocAug --> OpenAIEmbed
    RSE --> OpenAIEmbed
    ContextComp --> OpenAIEmbed
    
    OpenAIEmbed --> FAISSIndex
    FAISSIndex --> VectorStore
```

Sources: [all_rag_techniques/contextual_chunk_headers.ipynb:125-171](), [all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb:85-117](), [all_rag_techniques/document_augmentation.ipynb:360-415](), [all_rag_techniques/relevant_segment_extraction.ipynb:106-133]()

## Core Context Enrichment Strategies

| Technique | Primary Focus | Key Functions/Classes | Performance Impact |
|-----------|---------------|----------------------|-------------------|
| Contextual Chunk Headers | Document-level context prepending | `get_document_title()`, `compare_chunk_similarities()` | High (0.1→0.92 similarity) |
| Context Enrichment Window | Surrounding sentence inclusion | `SentenceWindowNodeParser`, `MetadataReplacementPostProcessor` | Medium |
| Relevant Segment Extraction | Multi-chunk segment reconstruction | `rerank_chunks()`, `greedy_dartsearch()` | Medium-High |
| Contextual Compression | Query-relevant content extraction | `ContextualCompressionRetriever`, `LLMChainExtractor` | Variable |
| Document Augmentation | Question generation for retrieval | `generate_questions()`, `process_documents()` | High |

Sources: [all_rag_techniques/contextual_chunk_headers.ipynb:253-282](), [all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb:85-117](), [all_rag_techniques/relevant_segment_extraction.ipynb:147-177](), [all_rag_techniques/document_augmentation.ipynb:220-246]()

## Contextual Chunk Headers Implementation

Contextual Chunk Headers (CCH) prepends document-level and section-level context to individual chunks before embedding, significantly improving retrieval accuracy by providing semantic context that individual chunks may lack.

### Core Implementation Architecture

```mermaid
graph LR
    subgraph "CCH Processing Pipeline"
        DocText["document_text"]
        TitleGen["get_document_title()"]
        ChunkSplit["split_into_chunks()"]
        HeaderPrep["chunk_header_preparation"]
        EmbedGen["embedding_generation"]
    end
    
    subgraph "External Dependencies"
        OpenAI["OpenAI API"]
        Cohere["Cohere Rerank API"]
        LangChain["RecursiveCharacterTextSplitter"]
    end
    
    DocText --> TitleGen
    DocText --> ChunkSplit
    TitleGen --> HeaderPrep
    ChunkSplit --> HeaderPrep
    HeaderPrep --> EmbedGen
    
    TitleGen --> OpenAI
    EmbedGen --> Cohere
    ChunkSplit --> LangChain
```

Sources: [all_rag_techniques/contextual_chunk_headers.ipynb:137-171](), [all_rag_techniques/contextual_chunk_headers.ipynb:253-282]()

### Title Generation Process

The `get_document_title()` function uses an LLM to extract descriptive document titles from truncated content:

```mermaid
graph TD
    ContentInput["document_text"]
    TruncateFunc["truncate_content()"]
    PromptTemplate["DOCUMENT_TITLE_PROMPT"]
    LLMCall["make_llm_call()"]
    TitleOutput["document_title"]
    
    ContentInput --> TruncateFunc
    TruncateFunc --> PromptTemplate
    PromptTemplate --> LLMCall
    LLMCall --> TitleOutput
    
    subgraph "Constants"
        MaxTokens["MAX_CONTENT_TOKENS = 4000"]
        ModelName["MODEL_NAME = gpt-4o-mini"]
        TokenEncoder["TOKEN_ENCODER"]
    end
    
    TruncateFunc --> MaxTokens
    LLMCall --> ModelName
    TruncateFunc --> TokenEncoder
```

Sources: [all_rag_techniques/contextual_chunk_headers.ipynb:253-282](), [all_rag_techniques/contextual_chunk_headers.ipynb:196-217]()

### Similarity Impact Measurement

The `compare_chunk_similarities()` function demonstrates CCH effectiveness using Cohere's reranking API:

- **Input**: `chunk_index`, `chunks`, `document_title`, `query`
- **Process**: `rerank_documents()` compares chunks with/without headers
- **Output**: Relevance scores showing significant improvement (0.1 → 0.92 in example)

Sources: [all_rag_techniques/contextual_chunk_headers.ipynb:349-379](), [all_rag_techniques/contextual_chunk_headers.ipynb:323-347]()

## Document Augmentation Through Question Generation

Document augmentation enhances retrieval by generating relevant questions for each text fragment, creating additional retrieval pathways and improving query-document alignment.

### Question Generation Pipeline Architecture

```mermaid
graph TB
    subgraph "Document Processing"
        Content["content"]
        DocumentSplit["split_document(DOCUMENT_MAX_TOKENS)"]
        FragmentSplit["split_document(FRAGMENT_MAX_TOKENS)"]
        QuestionGen["generate_questions()"]
        DocumentCreation["Document()"]
    end
    
    subgraph "Configuration Enums"
        QuestionLevel["QuestionGeneration.DOCUMENT_LEVEL"]
        FragmentLevel["QuestionGeneration.FRAGMENT_LEVEL"]
        QuestionsPerDoc["QUESTIONS_PER_DOCUMENT = 40"]
    end
    
    subgraph "Storage Layer"
        FAISSStore["FAISS.from_documents()"]
        Retriever["vectorstore.as_retriever()"]
    end
    
    Content --> DocumentSplit
    DocumentSplit --> FragmentSplit
    FragmentSplit --> QuestionGen
    QuestionGen --> DocumentCreation
    DocumentCreation --> FAISSStore
    FAISSStore --> Retriever
    
    QuestionGen --> QuestionLevel
    QuestionGen --> QuestionsPerDoc
```

Sources: [all_rag_techniques/document_augmentation.ipynb:360-415](), [all_rag_techniques/document_augmentation.ipynb:144-166]()

### Question Generation Implementation

The `generate_questions()` function leverages structured output with OpenAI:

- **Model**: `ChatOpenAI(model="gpt-4o-mini")`
- **Output Structure**: `QuestionList` with `question_list: List[str]`
- **Processing**: `clean_and_filter_questions()` ensures quality
- **Deduplication**: `list(set(filtered_questions))`

```mermaid
graph LR
    TextInput["text"]
    PromptTemplate["PromptTemplate"]
    LLMChain["llm.with_structured_output(QuestionList)"]
    QuestionList["QuestionList.question_list"]
    FilterFunc["clean_and_filter_questions()"]
    DedupeSet["list(set())"]
    
    TextInput --> PromptTemplate
    PromptTemplate --> LLMChain
    LLMChain --> QuestionList
    QuestionList --> FilterFunc
    FilterFunc --> DedupeSet
```

Sources: [all_rag_techniques/document_augmentation.ipynb:220-246](), [all_rag_techniques/document_augmentation.ipynb:182-184]()

### Document Metadata Structure

The `process_documents()` function creates structured document objects with rich metadata:

| Document Type | Metadata Fields | Purpose |
|---------------|----------------|---------|
| ORIGINAL | `type: "ORIGINAL"`, `index`, `text` | Source content fragments |
| AUGMENTED | `type: "AUGMENTED"`, `index`, `text` | Generated questions |

Sources: [all_rag_techniques/document_augmentation.ipynb:382-405]()

## Context Enrichment Window

The Context Enrichment Window technique uses LlamaIndex's `SentenceWindowNodeParser` to embed individual sentences while maintaining access to surrounding context, providing precise embeddings with rich context during retrieval.

**LlamaIndex Window Processing Pipeline**

```mermaid
graph TB
    subgraph "Document Loading"
        SimpleDirReader["SimpleDirectoryReader(input_dir, required_exts=['.pdf'])"]
        LoadData["reader.load_data()"]
        Documents["documents: List[Document]"]
    end
    
    subgraph "Node Parsing"
        WindowParser["SentenceWindowNodeParser(window_size=3)"]
        WindowMeta["window_metadata_key='window'"]
        OrigMeta["original_text_metadata_key='original_sentence'"]
        ParsedNodes["windowed_nodes"]
    end
    
    subgraph "Ingestion Pipeline"
        Pipeline["IngestionPipeline(transformations=[node_parser])"]
        FaissVec["FaissVectorStore(faiss_index)"]
        RunPipeline["pipeline.run(documents)"]
    end
    
    subgraph "Query Engine"
        VectorIndex["VectorStoreIndex(windowed_nodes)"]
        QueryEngine["windowed_index.as_query_engine()"]
        MetaReplace["MetadataReplacementPostProcessor(target_metadata_key='window')"]
        QueryResult["windowed_response"]
    end
    
    SimpleDirReader --> LoadData
    LoadData --> Documents
    Documents --> WindowParser
    WindowParser --> WindowMeta
    WindowParser --> OrigMeta
    WindowMeta --> ParsedNodes
    OrigMeta --> ParsedNodes
    
    ParsedNodes --> Pipeline
    Pipeline --> FaissVec
    Pipeline --> RunPipeline
    
    RunPipeline --> VectorIndex
    VectorIndex --> QueryEngine
    QueryEngine --> MetaReplace
    MetaReplace --> QueryResult
```

### Implementation Details

The `SentenceWindowNodeParser` configuration in [all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb:206-228]() demonstrates:

- **`window_size=3`**: Captures 3 sentences on each side (7 total sentences)
- **`window_metadata_key="window"`**: Metadata field storing surrounding context
- **`original_text_metadata_key="original_sentence"`**: Preserves base sentence for embedding

The `MetadataReplacementPostProcessor` in [all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb:298-320]() reconstructs full context by:

1. Retrieving based on precise sentence embeddings
2. Replacing node text with `window` metadata content
3. Providing LLM with expanded context while maintaining retrieval precision

**Comparison: Standard vs Window Retrieval**

| Approach | Node Text | Metadata Fields | Context Richness |
|----------|-----------|----------------|------------------|
| `SentenceSplitter` | Base sentence | Standard document metadata | Low |
| `SentenceWindowNodeParser` | Base sentence | `window`, `original_sentence` + standard | High |

Sources: [all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb:85-117](), [all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb:206-228](), [all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb:298-320]()

## Relevant Segment Extraction

Relevant Segment Extraction (RSE) reconstructs multi-chunk contiguous segments from retrieved chunks using a maximum sum subarray optimization approach. This technique dynamically adjusts context size based on relevance clustering.

**RSE Optimization Algorithm**

```mermaid
graph TB
    subgraph "Reranking Phase"
        Query["query: str"]
        Chunks["chunks: List[str]"]
        CohereAPI["cohere.Client.rerank(model='rerank-english-v3.0')"]
        RawScores["reranked_similarity_scores"]
    end
    
    subgraph "Score Transformation"
        TransformFunc["transform(x) using beta.cdf(x, a=0.4, b=0.4)"]
        DecayRate["decay_rate=30"]
        ChunkValues["chunk_values = exp(-rank/decay_rate) * transform(score)"]
    end
    
    subgraph "RSE Optimization"
        SubtractThresh["Subtract threshold (e.g., 0.2)"]
        MaxSumArray["Maximum sum subarray search"]
        SegmentIndices["Best segment indices"]
        RetrieveChunks["Retrieve full chunk text from store"]
        Segments["relevant_segments"]
    end
    
    Query --> CohereAPI
    Chunks --> CohereAPI
    CohereAPI --> RawScores
    
    RawScores --> TransformFunc
    TransformFunc --> DecayRate
    DecayRate --> ChunkValues
    
    ChunkValues --> SubtractThresh
    SubtractThresh --> MaxSumArray
    MaxSumArray --> SegmentIndices
    SegmentIndices --> RetrieveChunks
    RetrieveChunks --> Segments
```

### Core Functions

The `rerank_chunks()` function in [all_rag_techniques/relevant_segment_extraction.ipynb:147-177]() implements the score transformation:

```python
# Transform absolute relevance using beta distribution
absolute_relevance_value = transform(reranked_similarity_scores[i])
# Apply exponential decay based on rank
chunk_values[index] = np.exp(-i/decay_rate) * absolute_relevance_value
```

The `transform()` function in [all_rag_techniques/relevant_segment_extraction.ipynb:134-146]() uses `beta.cdf(x, a=0.4, b=0.4)` to spread relevance scores more uniformly between 0 and 1, counteracting the tendency of reranker scores to cluster near extremes.

### Segment Reconstruction Process

1. **Score Fusion**: Combine absolute relevance with rank-based decay
2. **Threshold Application**: Subtract constant (e.g., 0.2) to create negative values for irrelevant chunks
3. **Subarray Search**: Find maximum sum contiguous sequences
4. **Segment Assembly**: Retrieve full chunk text from document store

**Visualization Reference**

The RSE process flow is illustrated in [images/relevant-segment-extraction.svg:1-3](), showing the complete pipeline from vector search through reranking to segment construction.

Sources: [all_rag_techniques/relevant_segment_extraction.ipynb:106-133](), [all_rag_techniques/relevant_segment_extraction.ipynb:134-146](), [all_rag_techniques/relevant_segment_extraction.ipynb:147-177](), [images/relevant-segment-extraction.svg:1-3]()

## Contextual Compression

Contextual Compression uses LLM-based extraction to preserve only query-relevant portions of retrieved documents, reducing context window usage while maintaining essential information. This technique is not directly implemented in the provided files but is mentioned as part of the context enrichment techniques in the repository.

### Conceptual Architecture

```mermaid
graph LR
    subgraph "Standard Retrieval"
        VectorSearch["Vector Search"]
        FullDocs["Full Retrieved Documents"]
    end
    
    subgraph "Compression Layer"
        CompRetriever["ContextualCompressionRetriever"]
        Extractor["LLMChainExtractor"]
        CompressedDocs["Compressed Documents"]
    end
    
    subgraph "Generation"
        LLMPrompt["LLM Prompt with Compressed Context"]
        Response["Final Response"]
    end
    
    VectorSearch --> FullDocs
    FullDocs --> CompRetriever
    CompRetriever --> Extractor
    Extractor --> CompressedDocs
    CompressedDocs --> LLMPrompt
    LLMPrompt --> Response
```

### Implementation Pattern

While not directly shown in the provided files, contextual compression typically follows this pattern:

1. **Base Retriever**: Standard vector search retrieves candidate documents
2. **LLM Extraction**: LLM extracts only portions relevant to the query
3. **Compression**: Reduces token count while preserving semantic content
4. **Generation**: Compressed context passed to final LLM

This technique is particularly valuable for:
- Long documents where only small sections are relevant
- Token budget constraints in LLM APIs
- Reducing hallucination by removing distracting content

Sources: Based on repository structure and README references to contextual compression as a context enrichment technique.

## Integration with RAG Pipeline

### Embedding Provider Integration

Context enrichment techniques integrate with multiple embedding providers through the `helper_functions.py` module:

**Embedding Provider Selection**

```mermaid
graph TB
    subgraph "Embedding Provider Abstraction"
        ProviderEnum["EmbeddingProvider enum"]
        OpenAIProv["EmbeddingProvider.OPENAI"]
        BedrockProv["EmbeddingProvider.AMAZON_BEDROCK"]
        GetProvider["get_langchain_embedding_provider()"]
    end
    
    subgraph "Provider Implementations"
        OpenAIEmbed["OpenAIEmbeddings(model='text-embedding-ada-002')"]
        BedrockEmbed["BedrockEmbeddings(model='amazon.titan-embed-text-v1')"]
    end
    
    subgraph "Vector Store Creation"
        FAISSCreate["FAISS.from_documents(documents, embeddings)"]
        VectorStore["vectorstore"]
    end
    
    ProviderEnum --> OpenAIProv
    ProviderEnum --> BedrockProv
    OpenAIProv --> GetProvider
    BedrockProv --> GetProvider
    
    GetProvider --> OpenAIEmbed
    GetProvider --> BedrockEmbed
    
    OpenAIEmbed --> FAISSCreate
    BedrockEmbed --> FAISSCreate
    FAISSCreate --> VectorStore
```

The pattern shown in [all_rag_techniques/contextual_chunk_headers.ipynb:364-366]() and [all_rag_techniques/dartboard.ipynb:176-210]() demonstrates flexible provider selection:

```python
embeddings = get_langchain_embedding_provider(EmbeddingProvider.OPENAI)
# or
embeddings = get_langchain_embedding_provider(EmbeddingProvider.AMAZON_BEDROCK)
```

Sources: [all_rag_techniques/contextual_chunk_headers.ipynb:364-366](), [all_rag_techniques/dartboard.ipynb:176-210]()

### Performance Evaluation Framework

Context enrichment techniques show measurable improvements across evaluation datasets using the KITE (Knowledge-Intensive Task Evaluation) benchmark:

**KITE Benchmark Results for Contextual Chunk Headers**

| Dataset | No-CCH Score | CCH Score | Improvement |
|---------|-------------|-----------|-------------|
| AI Papers | 4.5 | 4.7 | +4.4% |
| BVP Cloud | 2.6 | 6.3 | +142% |
| Sourcegraph | 5.7 | 5.8 | +1.8% |
| Supreme Court | 6.1 | 7.4 | +21% |
| **Average** | **4.72** | **6.04** | **+28%** |

**FinanceBench Results**

The combination of CCH and RSE achieved:
- **Baseline Score**: 19%
- **CCH + RSE Score**: 83%
- **Improvement**: +337%

**Individual Chunk Similarity Impact (Example)**

From [all_rag_techniques/contextual_chunk_headers.ipynb:289-379]():
- **Query**: "Nike climate change impact"
- **Without CCH**: 0.10576342
- **With CCH**: 0.92206234
- **Improvement**: +772%

Sources: [all_rag_techniques/contextual_chunk_headers.ipynb:391-419]()

## Implementation Patterns and Best Practices

### Configuration Management

Context enrichment implementations use clear configuration patterns:

- **Token Limits**: `DOCUMENT_MAX_TOKENS = 4000`, `FRAGMENT_MAX_TOKENS = 128`
- **Overlap Settings**: `DOCUMENT_OVERLAP_TOKENS = 100`, `FRAGMENT_OVERLAP_TOKENS = 16`
- **Generation Levels**: `QuestionGeneration.DOCUMENT_LEVEL` vs `FRAGMENT_LEVEL`
- **API Models**: `gpt-4o-mini` for generation, `rerank-english-v3.0` for evaluation

Sources: [all_rag_techniques/document_augmentation.ipynb:155-166](), [all_rag_techniques/contextual_chunk_headers.ipynb:215-217]()

### Error Handling and Quality Control

Robust implementations include quality control mechanisms:

- **Question Filtering**: `clean_and_filter_questions()` removes malformed questions
- **Content Truncation**: `truncate_content()` handles token limits gracefully  
- **Deduplication**: Set operations prevent duplicate questions
- **Metadata Tracking**: Document provenance maintained through processing

Sources: [all_rag_techniques/document_augmentation.ipynb:203-218](), [all_rag_techniques/contextual_chunk_headers.ipynb:238-251]()

---

# Page: Contextual Chunk Headers

# Contextual Chunk Headers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb](all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb)
- [all_rag_techniques/contextual_chunk_headers.ipynb](all_rag_techniques/contextual_chunk_headers.ipynb)
- [all_rag_techniques/dartboard.ipynb](all_rag_techniques/dartboard.ipynb)

</details>



## Purpose and Scope

Contextual Chunk Headers (CCH) is a RAG enhancement technique that prepends document-level and section-level context to text chunks before embedding them. This method addresses the fundamental problem where individual chunks lack sufficient context for accurate retrieval and LLM understanding. The technique demonstrates substantial improvements in retrieval quality across multiple benchmarks, with performance gains ranging from modest improvements to 240% increases in specific domains.

For related context enhancement techniques, see [Relevant Segment Extraction](#4.2) and [Document Augmentation](#4.3). For foundational chunking strategies, see [Semantic Chunking](#2.3).

## Core Problem and Motivation

Individual text chunks often suffer from contextual isolation, leading to retrieval failures and hallucinations. Common issues include:

- **Implicit references**: Chunks contain pronouns and references that only make sense within document context
- **Missing subject identification**: Content discusses topics without explicitly naming the primary subject
- **Fragmented meaning**: Individual chunks may be misleading when isolated from their broader context

The CCH technique directly addresses these limitations by enriching chunks with hierarchical context before the embedding process.

## Implementation Architecture

### Context Generation Pipeline

```mermaid
flowchart TD
    doc["Document Text"] --> truncate["truncate_content()"]
    truncate --> prompt["DOCUMENT_TITLE_PROMPT"]
    prompt --> llm["make_llm_call()"]
    llm --> title["Document Title"]
    
    doc --> splitter["split_into_chunks()"]
    splitter --> chunks["Text Chunks"]
    
    title --> header["Chunk Header Generation"]
    chunks --> header
    header --> enriched["Enriched Chunks"]
    
    enriched --> embed["Embedding Process"]
    embed --> vectorstore["Vector Store"]
```

**Context Generation Flow**  
Sources: [all_rag_techniques/contextual_chunk_headers.ipynb:253-282]()

### Core Functions and Components

```mermaid
classDiagram
    class ContextualChunkHeaders {
        +get_document_title(document_text, guidance)
        +split_into_chunks(text, chunk_size)
        +rerank_documents(query, chunks)
        +compare_chunk_similarities(chunk_index, chunks, title, query)
    }
    
    class TitleGeneration {
        +make_llm_call(chat_messages)
        +truncate_content(content, max_tokens)
        +DOCUMENT_TITLE_PROMPT
        +MODEL_NAME: "gpt-4o-mini"
        +MAX_CONTENT_TOKENS: 4000
    }
    
    class TextProcessing {
        +RecursiveCharacterTextSplitter
        +chunk_size: 800
        +chunk_overlap: 0
        +TOKEN_ENCODER
    }
    
    class Evaluation {
        +rerank_documents()
        +Cohere.Client
        +MODEL: "rerank-english-v3.0"
    }
    
    ContextualChunkHeaders --> TitleGeneration
    ContextualChunkHeaders --> TextProcessing  
    ContextualChunkHeaders --> Evaluation
```

**Implementation Class Structure**  
Sources: [all_rag_techniques/contextual_chunk_headers.ipynb:139-162](), [all_rag_techniques/contextual_chunk_headers.ipynb:219-236](), [all_rag_techniques/contextual_chunk_headers.ipynb:323-347]()

## Document Title Generation

The system uses an LLM-based approach to generate descriptive document titles when existing titles are insufficient:

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| `get_document_title()` | [line 253-276]() | Extracts descriptive titles using GPT-4o-mini |
| `truncate_content()` | [line 238-251]() | Limits input to 4000 tokens for API constraints |
| `DOCUMENT_TITLE_PROMPT` | [line 197-209]() | Structured prompt for title extraction |
| `make_llm_call()` | [line 219-236]() | OpenAI API integration with temperature 0.2 |

The title generation process handles document truncation automatically and provides guidance for consistent title extraction across different document types.

Sources: [all_rag_techniques/contextual_chunk_headers.ipynb:196-282]()

## Chunk Enhancement Process

### Header Construction Patterns

The technique supports multiple header composition strategies:

1. **Simple Document Title**: `Document Title: {title}`
2. **Document + Summary**: `Document Title: {title}\nSummary: {summary}`  
3. **Hierarchical Context**: `Document: {title}\nSection: {section}\nSubsection: {subsection}`

### Text Chunking Integration

```mermaid
sequenceDiagram
    participant Doc as "Document Text"
    participant Split as "split_into_chunks()"
    participant Title as "get_document_title()"
    participant Header as "Header Construction"
    participant Embed as "Embedding Process"
    
    Doc->>Split: document_text, chunk_size=800
    Split->>Header: chunks[]
    Doc->>Title: document_text
    Title->>Header: document_title
    Header->>Embed: "Document Title: {title}\n\n{chunk_text}"
    Embed->>Embed: Create embeddings with context
```

**Chunk Processing Sequence**  
Sources: [all_rag_techniques/contextual_chunk_headers.ipynb:139-172](), [all_rag_techniques/contextual_chunk_headers.ipynb:362-365]()

The `RecursiveCharacterTextSplitter` configuration uses 800-character chunks with zero overlap, optimizing for the addition of contextual headers without exceeding typical embedding model limits.

## Evaluation and Impact Measurement

### Reranking-Based Evaluation

The implementation includes a sophisticated evaluation framework using Cohere's reranker:

```python
# Example from compare_chunk_similarities()
chunk_wo_header = chunk_text
chunk_w_header = f"Document Title: {document_title}\n\n{chunk_text}"
similarity_scores = rerank_documents(query, [chunk_wo_header, chunk_w_header])
```

Sources: [all_rag_techniques/contextual_chunk_headers.ipynb:349-379]()

### Performance Impact Analysis

| Evaluation Dataset | Baseline Score | CCH Score | Improvement |
|-------------------|---------------|-----------|-------------|
| AI Papers | 4.5 | 4.7 | +4.4% |
| BVP Cloud 10-Ks | 2.6 | 6.3 | +142.3% |
| Sourcegraph Handbook | 5.7 | 5.8 | +1.8% |
| Supreme Court Opinions | 6.1 | 7.4 | +21.3% |
| **Average** | 4.72 | 6.04 | **+27.9%** |

The most dramatic improvements occur in financial documents (BVP Cloud 10-Ks), where contextual headers resolve entity ambiguity issues. The technique also contributed to an 83% score on FinanceBench compared to a 19% baseline when combined with other techniques.

Sources: [all_rag_techniques/contextual_chunk_headers.ipynb:395-424]()

### Real-World Impact Example

The notebook demonstrates a concrete example where a chunk about climate change impact increases relevance from 0.106 to 0.922 (8.7x improvement) when "Nike" context is added through the document title header.

Sources: [all_rag_techniques/contextual_chunk_headers.ipynb:374-388]()

## API Dependencies and Configuration

| Service | Purpose | Model/Endpoint | Configuration |
|---------|---------|---------------|---------------|
| OpenAI | Title generation | `gpt-4o-mini` | temperature=0.2, max_tokens=4000 |
| Cohere | Reranking evaluation | `rerank-english-v3.0` | Default parameters |
| LangChain | Text splitting | `RecursiveCharacterTextSplitter` | chunk_size=800, overlap=0 |

The system requires `OPENAI_API_KEY` and `CO_API_KEY` environment variables for full functionality.

Sources: [all_rag_techniques/contextual_chunk_headers.ipynb:93-104](), [all_rag_techniques/contextual_chunk_headers.ipynb:216-217](), [all_rag_techniques/contextual_chunk_headers.ipynb:334]()

## Integration Considerations

- **Embedding Consistency**: Use identical header-chunk concatenation for both embedding creation and retrieval ranking
- **Token Budget Management**: Account for header length in embedding model token limits
- **Reranker Compatibility**: Ensure reranking models receive the same contextual format used during embedding
- **Performance Scaling**: Document title generation adds LLM API calls proportional to document count

The technique integrates seamlessly with existing RAG pipelines and can be combined with other enhancement methods for cumulative improvements.

Sources: [all_rag_techniques/contextual_chunk_headers.ipynb:44-48]()

---

# Page: Context Enrichment Window

# Context Enrichment Window

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb](all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb)
- [all_rag_techniques/contextual_chunk_headers.ipynb](all_rag_techniques/contextual_chunk_headers.ipynb)
- [all_rag_techniques/dartboard.ipynb](all_rag_techniques/dartboard.ipynb)
- [all_rag_techniques/fusion_retrieval_with_llamaindex.ipynb](all_rag_techniques/fusion_retrieval_with_llamaindex.ipynb)
- [all_rag_techniques/simple_rag_with_llamaindex.ipynb](all_rag_techniques/simple_rag_with_llamaindex.ipynb)

</details>



## Purpose and Scope

This document describes the Context Enrichment Window technique, which enhances vector retrieval by including surrounding sentences around each retrieved chunk to provide additional context. This approach addresses the problem of isolated text fragments returned by standard vector search that lack sufficient context for proper understanding.

For techniques that enrich chunks with document-level metadata, see [Contextual Chunk Headers](#4.1). For post-retrieval extraction of relevant segments, see [Relevant Segment Extraction](#4.3).

Sources: [all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb:1-53]()

## Problem Statement

Traditional vector-based retrieval systems encode and retrieve individual chunks (sentences or fixed-size text blocks) based on semantic similarity to a query. While this approach is effective at finding relevant content, it often returns isolated fragments that:

1. **Lack surrounding context** needed to fully understand the meaning
2. **Break mid-thought** when chunks are artificially bounded
3. **Miss important connections** to preceding or following sentences
4. **Reduce coherence** in downstream generation tasks

The Context Enrichment Window technique solves this by maintaining small, precise embeddings (single sentences) for accurate retrieval while expanding the context provided to the LLM with surrounding sentences.

Sources: [all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb:10-16]()

## Architecture Overview

```mermaid
graph TB
    subgraph "Document Processing"
        Doc["Document<br/>(PDF, Text)"]
        SWP["SentenceWindowNodeParser<br/>window_size=3"]
        Nodes["Nodes with Metadata<br/>- original_sentence<br/>- window (±3 sentences)"]
    end
    
    subgraph "Indexing"
        Embed["OpenAIEmbedding<br/>text-embedding-3-small"]
        FAISS["FaissVectorStore<br/>IndexFlatL2"]
        VecIdx["VectorStoreIndex"]
    end
    
    subgraph "Retrieval"
        Query["User Query"]
        Search["Similarity Search<br/>Top-k nodes"]
        MRPP["MetadataReplacementPostProcessor<br/>target_metadata_key='window'"]
        Context["Enriched Context<br/>(7 sentences)"]
    end
    
    Doc --> SWP
    SWP --> Nodes
    Nodes --> Embed
    Embed --> FAISS
    FAISS --> VecIdx
    
    Query --> Search
    VecIdx --> Search
    Search --> MRPP
    MRPP --> Context
    
    style SWP fill:#f9f9f9,stroke:#333,stroke-width:2px
    style MRPP fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram: Context Enrichment Window Architecture**

The system uses LlamaIndex's specialized parsers to split documents into individual sentences while storing surrounding sentences in metadata. During retrieval, the original sentence is used for embedding similarity search, but the full window context is provided to the LLM.

Sources: [all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb:86-116](), [all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb:206-228]()

## Core Components

### SentenceWindowNodeParser

The `SentenceWindowNodeParser` is LlamaIndex's specialized parser that creates nodes (chunks) from individual sentences while preserving surrounding context in metadata.

**Key Parameters:**

| Parameter | Type | Description | Example Value |
|-----------|------|-------------|---------------|
| `window_size` | int | Number of sentences to include on each side | 3 (results in 7 total sentences) |
| `window_metadata_key` | str | Metadata key for storing the full window | "window" |
| `original_text_metadata_key` | str | Metadata key for storing the original sentence | "original_sentence" |

**Implementation:**

```mermaid
graph LR
    Text["Full Document Text"]
    SentSplit["Sentence Splitting"]
    
    subgraph "Node Creation for Sentence i"
        OrigSent["Original Sentence i"]
        Window["Sentences [i-3 to i+3]"]
        NodeMeta["Node Metadata:<br/>- text: sentence i<br/>- window: sentences i-3 to i+3<br/>- original_sentence: sentence i"]
    end
    
    Text --> SentSplit
    SentSplit --> OrigSent
    SentSplit --> Window
    OrigSent --> NodeMeta
    Window --> NodeMeta
    
    style NodeMeta fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram: SentenceWindowNodeParser Node Creation**

The parser creates one node per sentence, where:
- The node's `text` field contains only the single sentence (used for embedding)
- The `window` metadata contains the sentence plus surrounding context
- The `original_sentence` metadata preserves the base sentence text

Sources: [all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb:206-228]()

### MetadataReplacementPostProcessor

The `MetadataReplacementPostProcessor` is a post-processing component that replaces node text with metadata content during query execution.

**Configuration:**

```python
MetadataReplacementPostProcessor(
    target_metadata_key="window"  # Replaces node.text with node.metadata["window"]
)
```

This processor is applied after retrieval but before context is sent to the LLM, ensuring the LLM receives the full windowed context rather than just the isolated sentence.

Sources: [all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb:96-98](), [all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb:299-320]()

## Implementation Pipeline

### Ingestion Pipeline with Context Windows

```mermaid
graph TB
    subgraph "Document Loading"
        Dir["data/ directory"]
        SDR["SimpleDirectoryReader<br/>required_exts=['.pdf']"]
        Docs["Document objects"]
    end
    
    subgraph "Pipeline Setup"
        Parser["SentenceWindowNodeParser<br/>window_size=3<br/>window_metadata_key='window'<br/>original_text_metadata_key='original_sentence'"]
        VS["FaissVectorStore<br/>IndexFlatL2(EMBED_DIMENSION=512)"]
        Pipeline["IngestionPipeline<br/>transformations=[node_parser]<br/>vector_store=vector_store"]
    end
    
    subgraph "Processing"
        Nodes["windowed_nodes<br/>(with window metadata)"]
        Embed["Embedding Generation<br/>text-embedding-3-small"]
        Store["FAISS Index Storage"]
    end
    
    Dir --> SDR
    SDR --> Docs
    Docs --> Pipeline
    Parser --> Pipeline
    VS --> Pipeline
    Pipeline --> Nodes
    Nodes --> Embed
    Embed --> Store
    
    style Pipeline fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram: Ingestion Pipeline with SentenceWindowNodeParser**

**Step-by-step process:**

1. **Document Loading** [all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb:141-150]():
   - `SimpleDirectoryReader` loads PDF documents
   - Documents are converted to LlamaIndex document objects

2. **Vector Store Creation** [all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb:160-168]():
   - FAISS `IndexFlatL2` initialized with 512 dimensions
   - Wrapped in `FaissVectorStore` for LlamaIndex compatibility

3. **Node Parser Configuration** [all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb:206-219]():
   ```python
   node_parser = SentenceWindowNodeParser(
       window_size=3,  # 3 sentences on each side = 7 total
       window_metadata_key="window",
       original_text_metadata_key="original_sentence"
   )
   ```

4. **Pipeline Execution** [all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb:221-228]():
   - `IngestionPipeline` processes documents through the node parser
   - Embeddings are generated for each sentence (not the full window)
   - Nodes with metadata are stored in FAISS

Sources: [all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb:141-228]()

### Comparison with Standard Retrieval

```mermaid
graph TB
    subgraph "Standard Retrieval"
        SS["SentenceSplitter"]
        BaseNodes["base_nodes<br/>(sentences only)"]
        BaseIdx["VectorStoreIndex"]
        BaseQE["base_query_engine<br/>(no post-processor)"]
        BaseResp["Response:<br/>Single sentence context"]
    end
    
    subgraph "Context Enrichment Window"
        SWP["SentenceWindowNodeParser"]
        WindNodes["windowed_nodes<br/>(sentences + window metadata)"]
        WindIdx["VectorStoreIndex"]
        WindQE["windowed_query_engine<br/>+ MetadataReplacementPostProcessor"]
        WindResp["Response:<br/>7-sentence window context"]
    end
    
    Query["Same Query"]
    
    SS --> BaseNodes
    BaseNodes --> BaseIdx
    BaseIdx --> BaseQE
    Query --> BaseQE
    BaseQE --> BaseResp
    
    SWP --> WindNodes
    WindNodes --> WindIdx
    WindIdx --> WindQE
    Query --> WindQE
    WindQE --> WindResp
    
    style BaseResp fill:#ffe6e6,stroke:#333,stroke-width:1px
    style WindResp fill:#e6ffe6,stroke:#333,stroke-width:1px
```

**Diagram: Standard vs Context-Enriched Retrieval Comparison**

The key difference is that both approaches embed and search based on single sentences for precision, but the windowed approach provides significantly more context to the LLM during generation.

Sources: [all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb:180-196](), [all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb:206-228]()

## Metadata Structure

### Node Metadata Schema

When `SentenceWindowNodeParser` creates nodes, each node contains the following structure:

| Field | Location | Purpose | Content Example |
|-------|----------|---------|------------------|
| `node.text` | Node text | Used for embedding generation | "Burning fossil fuels releases CO2." |
| `node.metadata["window"]` | Metadata | Full context window for LLM | "Climate change impacts ecosystems. [3 preceding sentences] Burning fossil fuels releases CO2. [3 following sentences]" |
| `node.metadata["original_sentence"]` | Metadata | Original sentence text | "Burning fossil fuels releases CO2." |
| `node.metadata["page_label"]` | Metadata | Source document page | "5" |
| `node.metadata["file_name"]` | Metadata | Source file | "Understanding_Climate_Change.pdf" |

**Metadata before MetadataReplacementPostProcessor:**
The retrieved node contains only the single sentence in `node.text`.

**Metadata after MetadataReplacementPostProcessor:**
The processor replaces `node.text` with `node.metadata["window"]`, providing the full 7-sentence context to downstream components.

Sources: [all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb:277-288](), [all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb:325-337]()

## Query Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant QueryEngine as windowed_query_engine
    participant Index as VectorStoreIndex
    participant FAISS as FaissVectorStore
    participant PostProc as MetadataReplacementPostProcessor
    participant LLM as OpenAI GPT
    
    User->>QueryEngine: query(text)
    QueryEngine->>Index: Embed query with<br/>OpenAIEmbedding
    Index->>FAISS: similarity_search(embedding, k=1)
    FAISS-->>Index: Retrieved nodes<br/>(node.text = single sentence)
    Index->>PostProc: Process nodes
    
    Note over PostProc: Replace node.text with<br/>node.metadata["window"]
    
    PostProc-->>QueryEngine: Enriched nodes<br/>(node.text = 7 sentences)
    QueryEngine->>LLM: Generate response<br/>with enriched context
    LLM-->>QueryEngine: Generated answer
    QueryEngine-->>User: Response with sources
```

**Diagram: Query Processing with Context Enrichment**

**Processing Steps:**

1. **Query Embedding** [all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb:239-244]():
   - User query is embedded using `OpenAIEmbedding`
   - Same embedding model used during indexing

2. **Similarity Search** [all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb:303-314]():
   - FAISS performs vector similarity search
   - Returns top-k most similar sentences based on embedding distance
   - At this stage, nodes contain only single sentences

3. **Metadata Replacement** [all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb:309-313]():
   - `MetadataReplacementPostProcessor` executes
   - Replaces `node.text` with `node.metadata["window"]`
   - Node now contains 7 sentences instead of 1

4. **LLM Generation**:
   - Enriched context is formatted and sent to LLM
   - LLM generates response based on full windowed context

Sources: [all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb:234-320]()

## Usage Example

### Standard Retrieval Output

```python
# Query: "Explain the role of deforestation and fossil fuels in climate change"

# Using base SentenceSplitter (no window)
base_query_engine = base_index.as_query_engine(similarity_top_k=1)
base_response = base_query_engine.query(query)
```

**Retrieved Context (Single Sentence):**
```
"Burning fossil fuels for energy releases large amounts of CO2."
```

**Metadata:**
```python
{
    'page_label': '3',
    'file_name': 'Understanding_Climate_Change.pdf'
}
```

### Context-Enriched Retrieval Output

```python
# Using SentenceWindowNodeParser with window_size=3
windowed_query_engine = windowed_index.as_query_engine(
    similarity_top_k=1,
    node_postprocessors=[
        MetadataReplacementPostProcessor(target_metadata_key="window")
    ]
)
windowed_response = windowed_query_engine.query(query)
```

**Retrieved Context (7-Sentence Window):**
```
"The primary cause of recent climate change is the increase in greenhouse gases 
in the atmosphere. Greenhouse gases, such as carbon dioxide (CO2), methane (CH4), 
and nitrous oxide (N2O), trap heat from the sun. This effect is essential for 
life on Earth, as it keeps the planet warm enough to support life. Burning fossil 
fuels for energy releases large amounts of CO2. This includes coal, oil, and 
natural gas used for electricity, heating, and transportation. The industrial 
revolution marked the beginning of a significant increase in fossil fuel consumption. 
Human activities have intensified this natural process, leading to a warmer climate."
```

**Metadata:**
```python
{
    'page_label': '3',
    'file_name': 'Understanding_Climate_Change.pdf',
    'window': '[Full 7-sentence context as shown above]',
    'original_sentence': 'Burning fossil fuels for energy releases large amounts of CO2.'
}
```

The enriched context provides significantly more coherent information, explaining not just the fact but the broader context of greenhouse gases, fossil fuels, and their historical significance.

Sources: [all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb:250-320]()

## Implementation Details

### Global Settings Configuration

LlamaIndex uses global settings for LLM and embedding models:

```python
# Configuration from notebook
EMBED_DIMENSION = 512
Settings.llm = OpenAI(model="gpt-3.5-turbo")
Settings.embed_model = OpenAIEmbedding(
    model="text-embedding-3-small", 
    dimensions=EMBED_DIMENSION
)
```

These settings are automatically applied to all components in the pipeline.

Sources: [all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb:113-116]()

### FAISS Index Initialization

```python
# L2 distance metric for embeddings
faiss_index = faiss.IndexFlatL2(EMBED_DIMENSION)
vector_store = FaissVectorStore(faiss_index=faiss_index)
```

The `IndexFlatL2` uses Euclidean distance for similarity computation. The 512-dimensional embeddings from `text-embedding-3-small` are stored in this index.

Sources: [all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb:165-167]()

### Pipeline Component Integration

```python
pipeline = IngestionPipeline(
    transformations=[node_parser],  # SentenceWindowNodeParser
    vector_store=vector_store,      # FaissVectorStore
)
windowed_nodes = pipeline.run(documents=documents)
```

The `IngestionPipeline` handles:
1. Applying the `SentenceWindowNodeParser` transformation
2. Generating embeddings for each sentence using `Settings.embed_model`
3. Storing vectors in the FAISS index
4. Returning processed nodes with metadata intact

Sources: [all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb:221-227]()

## Benefits and Trade-offs

### Advantages

1. **Precise Retrieval with Rich Context:**
   - Embeddings are generated from individual sentences for accurate similarity matching
   - Context is enriched post-retrieval without affecting search precision
   
2. **Improved LLM Understanding:**
   - Surrounding sentences provide necessary context for ambiguous references
   - Reduces hallucinations caused by incomplete information
   
3. **Flexible Window Sizing:**
   - `window_size` parameter allows tuning based on document structure
   - Can be adjusted per use case (e.g., larger windows for complex documents)

4. **Maintains Source Attribution:**
   - Original sentence is preserved in metadata for citation purposes
   - Full window context improves answer quality while keeping precise source tracking

### Trade-offs

1. **Storage Overhead:**
   - Each node stores both the original sentence and the full window in metadata
   - Increases memory requirements compared to standard chunking

2. **Boundary Effects:**
   - Sentences near document boundaries may have incomplete windows
   - First and last sentences have fewer surrounding sentences

3. **Fixed Window Size:**
   - All sentences use the same window size regardless of content complexity
   - May include irrelevant content if topic shifts within the window

4. **LlamaIndex Dependency:**
   - This specific implementation requires LlamaIndex framework
   - `SentenceWindowNodeParser` and `MetadataReplacementPostProcessor` are LlamaIndex-specific

Sources: [all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb:43-52]()

## Related Techniques

This technique is part of the Context Enrichment category of RAG techniques:

- **[Contextual Chunk Headers](#4.1):** Prepends document-level metadata to chunks before embedding
- **[Relevant Segment Extraction](#4.3):** Reconstructs multi-chunk segments using maximum sum subarray optimization
- **[Contextual Compression](#4.4):** Extracts only query-relevant portions using LLM-based filtering
- **[Document Augmentation](#4.5):** Generates hypothetical questions for improved retrieval

The Context Enrichment Window can be combined with these other techniques. For example, using Contextual Chunk Headers to add document titles to the window text, or applying Contextual Compression to filter the enriched context before sending to the LLM.

Sources: [all_rag_techniques/context_enrichment_window_around_chunk_with_llamaindex.ipynb:1-53]()

---

# Page: Relevant Segment Extraction

# Relevant Segment Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_rag_techniques/relevant_segment_extraction.ipynb](all_rag_techniques/relevant_segment_extraction.ipynb)
- [images/relevant-segment-extraction.svg](images/relevant-segment-extraction.svg)

</details>



Relevant Segment Extraction (RSE) is a RAG technique that dynamically reconstructs multi-chunk segments of contiguous text from retrieved chunks. RSE operates after vector search and optional reranking, but before presenting context to the LLM, ensuring that nearby chunks are presented in their original document order while including contextually relevant chunks that may have been missed by traditional retrieval methods.

For information about other context enhancement techniques, see [Contextual Chunk Headers](#4.1) and [Document Augmentation](#4.3).

## Core Concept and Motivation

The fundamental insight behind RSE is that **relevant chunks tend to be clustered within their original documents**. Traditional chunking strategies face a tradeoff between chunk size and retrieval precision:

- **Large chunks** provide better context but make precise information retrieval harder
- **Small chunks** enable precise retrieval but may lack sufficient context
- **Real-world queries** often require varying amounts of context, from single sentences to entire sections

RSE addresses this by dynamically constructing segments that can be as small as individual chunks or as large as entire document sections, based on the clustering patterns of relevant content.

**RSE Workflow Overview**
```mermaid
flowchart TD
    A["Vector Search"] --> B["Reranking"]
    B --> C["Top Chunks"]
    C --> D["RSE Optimization"]
    E["Chunk Store"] --> F["Relevant Segments"]
    D --> F
    
    subgraph "RSE Algorithm"
        G["Combine relevance score with rank"] --> H["Subtract threshold value"]
        H --> I["Find maximum sum subarray"]
        I --> J["Construct segment from chunk store"]
        J --> I
    end
```

Sources: [all_rag_techniques/relevant_segment_extraction.ipynb:15-44]()

## Key Components

### Chunk Text Key-Value Store

RSE requires rapid retrieval of chunk text using `doc_id` and `chunk_index` as keys. This is necessary because not all chunks in a reconstructed segment will have been returned in the initial search results.

### No-Overlap Chunking Strategy

Documents must be chunked with zero overlap to enable clean segment reconstruction through chunk concatenation. The implementation uses `RecursiveCharacterTextSplitter` with `chunk_overlap=0`.

```python
# From the implementation
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=chunk_size, 
    chunk_overlap=0, 
    length_function=len
)
```

Sources: [all_rag_techniques/relevant_segment_extraction.ipynb:119-139]()

### RSE Optimization Algorithm

The core algorithm transforms the segment selection problem into a constrained maximum sum subarray problem by:

1. **Combining absolute relevance and rank**: Uses exponential decay on rank multiplied by transformed relevance score
2. **Applying irrelevant chunk penalty**: Subtracts constant threshold (~0.2) to make irrelevant chunks negative
3. **Segment value calculation**: Defines segment value as sum of constituent chunk values
4. **Constrained optimization**: Finds optimal segments with length and overlap constraints

**RSE Optimization Process**
```mermaid
flowchart TD
    A["rerank_chunks()"] --> B["transform() relevance scores"]
    B --> C["Apply exponential rank decay"]
    C --> D["Subtract irrelevant_chunk_penalty"]
    D --> E["get_best_segments()"]
    E --> F["Maximum sum subarray algorithm"]
    F --> G["Apply constraints"]
    G --> H["Return segment indices"]
    
    subgraph "Constraints"
        I["max_length per segment"]
        J["overall_max_length total"]
        K["minimum_value threshold"]
        L["No overlapping segments"]
    end
    
    G --> I
    G --> J  
    G --> K
    G --> L
```

Sources: [all_rag_techniques/relevant_segment_extraction.ipynb:154-184](), [all_rag_techniques/relevant_segment_extraction.ipynb:389-442]()

## Implementation Details

### Relevance Score Transformation

The `transform()` function maps Cohere reranker outputs to a more uniform distribution using a beta function:

```python
def transform(x: float):
    a, b = 0.4, 0.4  # Beta distribution parameters
    return beta.cdf(x, a, b)
```

### Chunk Value Calculation

Chunk values combine absolute relevance with rank-based decay:

```python
chunk_values[index] = np.exp(-i/decay_rate) * absolute_relevance_value
```

Where `decay_rate=30` provides exponential decay based on rerank position.

Sources: [all_rag_techniques/relevant_segment_extraction.ipynb:141-184]()

### Segment Optimization

The `get_best_segments()` function implements a brute force search with constraints:

| Parameter | Purpose | Typical Value |
|-----------|---------|---------------|
| `max_length` | Maximum chunks per segment | 20 |
| `overall_max_length` | Total chunks across all segments | 30 |
| `minimum_value` | Minimum segment score threshold | 0.7 |
| `irrelevant_chunk_penalty` | Threshold subtracted from chunk values | 0.2 |

The algorithm iteratively finds the highest-scoring non-overlapping segment until no segments exceed the minimum value threshold.

Sources: [all_rag_techniques/relevant_segment_extraction.ipynb:464-482]()

## Integration with RAG Pipeline

**Complete RAG Pipeline with RSE**
```mermaid
flowchart LR
    A["Query"] --> B["vector_search()"]
    B --> C["rerank_chunks()"]
    C --> D["get_best_segments()"]
    D --> E["Chunk Store Lookup"]
    E --> F["LLM Context"]
    F --> G["Response Generation"]
    
    subgraph "RSE Processing"
        H["split_into_chunks()"]
        I["chunk_key_value_store"]
        J["plot_relevance_scores()"]
    end
    
    H --> I
    C --> J
    I --> E
```

RSE operates between reranking and LLM context construction, using the reranker's relevance scores and ranks to identify optimal contiguous segments. The segments are then reconstructed by retrieving the full chunk text from the key-value store.

Sources: [all_rag_techniques/relevant_segment_extraction.ipynb:266-290]()

## Performance Characteristics

### Computational Complexity

- **Time Complexity**: O(n²) for brute force segment search where n = number of chunks
- **Typical Execution Time**: 5-10ms for optimization phase
- **Memory Requirements**: Stores chunk values and segment candidates

### Evaluation Results

RSE demonstrates significant improvements across multiple benchmarks:

| Dataset | Traditional Top-k | RSE | Improvement |
|---------|-------------------|-----|-------------|
| AI Papers | 4.5 | 7.9 | +75.6% |
| BVP Cloud | 2.6 | 4.4 | +69.2% |
| Sourcegraph | 5.7 | 6.6 | +15.8% |
| Supreme Court Opinions | 6.1 | 8.0 | +31.1% |
| **Average** | **4.72** | **6.73** | **+42.6%** |

Sources: [all_rag_techniques/relevant_segment_extraction.ipynb:501-528]()

## Visualization and Analysis

The implementation includes `plot_relevance_scores()` for visualizing chunk relevance patterns, which reveals the clustering behavior that RSE exploits. Relevant chunks typically appear in contiguous groups with irrelevant chunks interspersed, making traditional top-k retrieval suboptimal.

Sources: [all_rag_techniques/relevant_segment_extraction.ipynb:185-210](), [all_rag_techniques/relevant_segment_extraction.ipynb:297-370]()

---

# Page: Contextual Compression

# Contextual Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_rag_techniques/adaptive_retrieval.ipynb](all_rag_techniques/adaptive_retrieval.ipynb)
- [all_rag_techniques/contextual_compression.ipynb](all_rag_techniques/contextual_compression.ipynb)
- [evaluation/define_evaluation_metrics.ipynb](evaluation/define_evaluation_metrics.ipynb)
- [evaluation/evaluation_deep_eval.ipynb](evaluation/evaluation_deep_eval.ipynb)

</details>



## Purpose and Scope

This document covers the Contextual Compression technique for Retrieval-Augmented Generation (RAG) systems. Contextual Compression is a post-retrieval processing method that extracts only the query-relevant portions from retrieved documents, reducing noise and improving response quality. This technique operates after initial document retrieval and before response generation.

For information about other context enrichment techniques, see [Contextual Chunk Headers](#4.1), [Context Enrichment Window](#4.2), and [Relevant Segment Extraction](#4.3). For query-level enhancements that occur before retrieval, see [Query Transformations](#3.1).

**Sources:** [all_rag_techniques/contextual_compression.ipynb:7-55]()

## Overview and Motivation

Traditional RAG systems retrieve entire document chunks based on similarity search, often returning complete paragraphs or sections regardless of whether all content is relevant to the query. This creates two problems:

1. **Context Pollution**: The LLM receives irrelevant information mixed with relevant content, which can dilute the quality of generated responses
2. **Token Inefficiency**: Processing entire chunks consumes more tokens than necessary, increasing costs and latency

Contextual Compression solves this by using an LLM to intelligently extract only the portions of retrieved documents that are directly relevant to the query. This post-processing step occurs between retrieval and generation, acting as a refinement filter.

**Sources:** [all_rag_techniques/contextual_compression.ipynb:13-15]()

## System Architecture

### High-Level Pipeline Flow

```mermaid
graph LR
    Query["User Query"]
    VectorStore["FAISS Vector Store"]
    BaseRetriever["Base Retriever<br/>(similarity_search)"]
    Compressor["LLMChainExtractor<br/>(gpt-4o-mini)"]
    CompressionRetriever["ContextualCompressionRetriever"]
    ExtractedDocs["Compressed Documents<br/>(relevant excerpts only)"]
    QAChain["RetrievalQA Chain"]
    Response["Final Response"]
    
    Query --> BaseRetriever
    VectorStore --> BaseRetriever
    BaseRetriever --> CompressionRetriever
    Compressor --> CompressionRetriever
    CompressionRetriever --> ExtractedDocs
    ExtractedDocs --> QAChain
    Query --> QAChain
    QAChain --> Response
```

**Sources:** [all_rag_techniques/contextual_compression.ipynb:27-44]()

### Component Interaction Diagram

```mermaid
graph TB
    subgraph "Document Processing"
        PDF["PDF Document<br/>Understanding_Climate_Change.pdf"]
        EncodePDF["encode_pdf function<br/>(helper_functions)"]
        VectorStore["FAISS Vector Store<br/>(OpenAIEmbeddings)"]
    end
    
    subgraph "Retrieval Layer"
        Retriever["vector_store.as_retriever()"]
        InitialDocs["Initial Retrieved Chunks<br/>(k=4 by default)"]
    end
    
    subgraph "Compression Layer"
        LLM["ChatOpenAI<br/>(gpt-4o-mini, temp=0)"]
        Extractor["LLMChainExtractor.from_llm(llm)"]
        CompRetriever["ContextualCompressionRetriever<br/>(base_compressor, base_retriever)"]
        CompressedDocs["Compressed Documents<br/>(extracted relevant text)"]
    end
    
    subgraph "Generation Layer"
        QA["RetrievalQA.from_chain_type<br/>(llm, retriever, return_source_documents)"]
        Answer["Generated Answer + Sources"]
    end
    
    PDF --> EncodePDF
    EncodePDF --> VectorStore
    VectorStore --> Retriever
    Retriever --> InitialDocs
    InitialDocs --> CompRetriever
    LLM --> Extractor
    Extractor --> CompRetriever
    CompRetriever --> CompressedDocs
    CompressedDocs --> QA
    QA --> Answer
```

**Sources:** [all_rag_techniques/contextual_compression.ipynb:165-205]()

## Core Components

### 1. Vector Store Creation

The system begins by encoding a PDF document into a vector store using the `encode_pdf` helper function:

```python
vector_store = encode_pdf(path)
```

This function (defined in `helper_functions.py`) handles:
- PDF loading via `PyPDFLoader`
- Text chunking using `CharacterTextSplitter` or `RecursiveCharacterTextSplitter`
- Embedding generation using `OpenAIEmbeddings` (text-embedding-ada-002)
- FAISS index creation for efficient similarity search

**Sources:** [all_rag_techniques/contextual_compression.ipynb:165-171](), [helper_functions.py]()

### 2. Base Retriever

A standard vector similarity retriever is created from the vector store:

```python
retriever = vector_store.as_retriever()
```

This retriever performs top-k similarity search without any compression. It serves as the base layer that fetches candidate documents for subsequent compression.

**Sources:** [all_rag_techniques/contextual_compression.ipynb:187]()

### 3. LLMChainExtractor

The core compression component is the `LLMChainExtractor`, which uses an LLM to extract relevant portions:

```python
llm = ChatOpenAI(temperature=0, model_name="gpt-4o-mini", max_tokens=4000)
compressor = LLMChainExtractor.from_llm(llm)
```

The `LLMChainExtractor` works by:
1. Receiving the query and each retrieved document
2. Prompting the LLM to extract only text relevant to the query
3. Returning compressed versions of the documents

Key parameters:
- **temperature=0**: Ensures deterministic extraction
- **model_name="gpt-4o-mini"**: Balances cost and quality for extraction tasks
- **max_tokens=4000**: Allows for comprehensive document processing

**Sources:** [all_rag_techniques/contextual_compression.ipynb:191-192]()

### 4. ContextualCompressionRetriever

The `ContextualCompressionRetriever` combines the base retriever with the compressor:

```python
compression_retriever = ContextualCompressionRetriever(
    base_compressor=compressor,
    base_retriever=retriever
)
```

This component orchestrates a two-stage process:
1. **Stage 1 (Retrieval)**: Use the base retriever to fetch documents via similarity search
2. **Stage 2 (Compression)**: Apply the LLM-based compressor to extract relevant excerpts

The compressed results contain only the portions of text that the LLM deems relevant to the query.

**Sources:** [all_rag_techniques/contextual_compression.ipynb:195-198]()

### 5. RetrievalQA Chain

The final component integrates the compression retriever into a question-answering chain:

```python
qa_chain = RetrievalQA.from_chain_type(
    llm=llm,
    retriever=compression_retriever,
    return_source_documents=True
)
```

This chain:
- Accepts a query as input
- Uses the `compression_retriever` to fetch and compress documents
- Generates an answer using the compressed context
- Optionally returns source documents for transparency

**Sources:** [all_rag_techniques/contextual_compression.ipynb:201-205]()

## Implementation Flow

### Processing Pipeline

```mermaid
sequenceDiagram
    participant User
    participant QAChain as RetrievalQA Chain
    participant CompRetriever as ContextualCompressionRetriever
    participant BaseRetriever as FAISS Retriever
    participant VectorStore as FAISS Vector Store
    participant Compressor as LLMChainExtractor
    participant LLM as ChatOpenAI (gpt-4o-mini)
    
    User->>QAChain: invoke({"query": "What is the main topic?"})
    QAChain->>CompRetriever: get_relevant_documents(query)
    CompRetriever->>BaseRetriever: get_relevant_documents(query)
    BaseRetriever->>VectorStore: similarity_search(query, k=4)
    VectorStore-->>BaseRetriever: [doc1, doc2, doc3, doc4]
    BaseRetriever-->>CompRetriever: [full_doc1, full_doc2, full_doc3, full_doc4]
    
    loop For each document
        CompRetriever->>Compressor: compress_documents([doc], query)
        Compressor->>LLM: extract_relevant_text(doc, query)
        LLM-->>Compressor: compressed_text
        Compressor-->>CompRetriever: compressed_doc
    end
    
    CompRetriever-->>QAChain: [compressed_doc1, compressed_doc2, ...]
    QAChain->>LLM: generate_answer(query, compressed_docs)
    LLM-->>QAChain: answer + source_documents
    QAChain-->>User: {"result": answer, "source_documents": [...]}
```

**Sources:** [all_rag_techniques/contextual_compression.ipynb:181-205]()

## Usage Example

### Basic Implementation

```python
# 1. Create vector store from document
path = "data/Understanding_Climate_Change.pdf"
vector_store = encode_pdf(path)

# 2. Create base retriever
retriever = vector_store.as_retriever()

# 3. Initialize LLM and compressor
llm = ChatOpenAI(temperature=0, model_name="gpt-4o-mini", max_tokens=4000)
compressor = LLMChainExtractor.from_llm(llm)

# 4. Create compression retriever
compression_retriever = ContextualCompressionRetriever(
    base_compressor=compressor,
    base_retriever=retriever
)

# 5. Create QA chain
qa_chain = RetrievalQA.from_chain_type(
    llm=llm,
    retriever=compression_retriever,
    return_source_documents=True
)

# 6. Query the system
query = "What is the main topic of the document?"
result = qa_chain.invoke({"query": query})
print(result["result"])
print("Source documents:", result["source_documents"])
```

The example query returns a focused answer derived only from relevant excerpts rather than full document chunks.

**Sources:** [all_rag_techniques/contextual_compression.ipynb:217-233]()

## Comparison with Related Techniques

### Contextual Compression vs. Other Context Enhancement Methods

| Technique | Timing | Granularity | Mechanism | Use Case |
|-----------|--------|-------------|-----------|----------|
| **Contextual Compression** | Post-retrieval | Extract relevant sentences | LLM-based extraction | Remove irrelevant text from chunks |
| Relevant Segment Extraction (#4.3) | Post-retrieval | Reconstruct multi-chunk segments | Maximum sum subarray | Reassemble fragmented answers |
| Context Enrichment Window (#4.2) | Pre-embedding | Include surrounding sentences | SentenceWindowNodeParser | Maintain precise embeddings with broader context |
| Contextual Chunk Headers (#4.1) | Pre-embedding | Prepend document metadata | Static header addition | Improve embedding quality with context |

**Key Distinction**: Contextual Compression is **query-dependent** and uses an LLM to dynamically extract relevant text, while other techniques apply **static transformations** during document processing.

**Sources:** [all_rag_techniques/contextual_compression.ipynb:7-55]()

### Compression vs. Reranking

Both Contextual Compression and Intelligent Reranking (#5.2) improve retrieval quality post-retrieval, but serve different purposes:

```mermaid
graph TB
    Query["Query"]
    InitialDocs["Initial Retrieved Documents<br/>(e.g., 10 documents)"]
    
    subgraph "Reranking Path"
        Reranker["LLM or Cross-Encoder<br/>Scores relevance"]
        RankedDocs["Top-k Ranked Documents<br/>(e.g., 4 best documents)<br/>Full text retained"]
    end
    
    subgraph "Compression Path"
        Compressor["LLMChainExtractor<br/>Extracts relevant text"]
        CompressedDocs["Compressed Documents<br/>(4 documents)<br/>Only relevant excerpts"]
    end
    
    Query --> InitialDocs
    InitialDocs --> Reranker
    InitialDocs --> Compressor
    Reranker --> RankedDocs
    Compressor --> CompressedDocs
```

- **Reranking**: Selects the most relevant documents, returns full text
- **Compression**: Keeps same documents, extracts relevant portions only

These techniques can be **combined**: rerank first to select best documents, then compress to extract relevant excerpts.

**Sources:** [all_rag_techniques/contextual_compression.ipynb:46-52]()

## Evaluation Considerations

### Metrics for Assessing Compression Quality

When evaluating Contextual Compression, three key metrics apply:

#### 1. Faithfulness

Measures whether the compressed text accurately represents the original document without introducing hallucinations:

```python
# Using DeepEval
faithfulness_metric = FaithfulnessMetric(
    threshold=0.7,
    model="gpt-4",
    include_reason=False
)

test_case = LLMTestCase(
    input=question,
    actual_output=generated_answer,
    retrieval_context=compressed_docs  # Compressed documents
)
```

**Critical for Compression**: The LLM extractor must not add information that wasn't in the original chunk.

**Sources:** [evaluation/evaluation_deep_eval.ipynb:60-86]()

#### 2. Contextual Relevancy

Measures the relevance of the compressed documents to the query:

```python
relevance_metric = ContextualRelevancyMetric(
    threshold=1,
    model="gpt-4",
    include_reason=True
)
```

**Expected Improvement**: Compression should increase relevancy scores by removing irrelevant text.

**Sources:** [evaluation/evaluation_deep_eval.ipynb:96-121]()

#### 3. Correctness

Measures whether the final answer is correct compared to ground truth:

```python
correctness_metric = GEval(
    name="Correctness",
    model="gpt-4o",
    evaluation_params=[
        LLMTestCaseParams.EXPECTED_OUTPUT,
        LLMTestCaseParams.ACTUAL_OUTPUT
    ]
)
```

**Impact of Compression**: By providing more focused context, compression should improve answer correctness.

**Sources:** [evaluation/evaluation_deep_eval.ipynb:22-50](), [evaluation/define_evaluation_metrics.ipynb:55-84]()

### Evaluation Pipeline

```mermaid
graph LR
    Query["Test Query"]
    
    subgraph "Standard RAG"
        StdRetrieval["Base Retrieval"]
        StdFullDocs["Full Documents"]
        StdAnswer["Standard Answer"]
    end
    
    subgraph "Compressed RAG"
        CompRetrieval["Compression Retrieval"]
        CompDocs["Compressed Documents"]
        CompAnswer["Compressed Answer"]
    end
    
    subgraph "Metrics"
        Faithfulness["Faithfulness Score"]
        Relevancy["Relevancy Score"]
        Correctness["Correctness Score"]
        Efficiency["Token Efficiency"]
    end
    
    Query --> StdRetrieval
    Query --> CompRetrieval
    StdRetrieval --> StdFullDocs
    CompRetrieval --> CompDocs
    StdFullDocs --> StdAnswer
    CompDocs --> CompAnswer
    
    StdAnswer --> Faithfulness
    CompAnswer --> Faithfulness
    StdFullDocs --> Relevancy
    CompDocs --> Relevancy
    StdAnswer --> Correctness
    CompAnswer --> Correctness
    StdFullDocs --> Efficiency
    CompDocs --> Efficiency
```

**Sources:** [evaluation/evaluation_deep_eval.ipynb:145-154]()

## Benefits and Trade-offs

### Benefits

| Benefit | Description | Impact |
|---------|-------------|--------|
| **Improved Relevance** | Only query-relevant text is retained | Higher quality context for generation |
| **Increased Efficiency** | Reduced token count in LLM prompts | Lower costs and faster processing |
| **Enhanced Context Understanding** | LLM-based extraction understands semantic relevance | Better than keyword-based filtering |
| **Flexibility** | Works with any base retriever | Easy to integrate into existing pipelines |

**Sources:** [all_rag_techniques/contextual_compression.ipynb:46-52]()

### Trade-offs

```mermaid
graph TB
    subgraph "Costs"
        AddedLatency["Added Latency<br/>(LLM extraction per document)"]
        AddedTokens["Additional Token Cost<br/>(extraction calls)"]
        PotentialLoss["Risk of Over-Compression<br/>(losing important context)"]
    end
    
    subgraph "Gains"
        BetterQuality["Higher Answer Quality"]
        ReducedGenTokens["Reduced Generation Tokens"]
        ImprovedFocus["Improved Focus"]
    end
    
    subgraph "Decision Factors"
        DocSize["Document Size"]
        QueryComplexity["Query Complexity"]
        CostSensitivity["Cost Sensitivity"]
    end
    
    DocSize --> AddedLatency
    DocSize --> AddedTokens
    QueryComplexity --> PotentialLoss
    
    AddedLatency -.trade-off.-> BetterQuality
    AddedTokens -.trade-off.-> ReducedGenTokens
    PotentialLoss -.trade-off.-> ImprovedFocus
    
    CostSensitivity --> Decision["Use Compression?"]
    AddedLatency --> Decision
    BetterQuality --> Decision
```

### When to Use Contextual Compression

**Best suited for:**
- Documents with mixed relevant/irrelevant content
- Long document chunks (>1000 tokens)
- Applications where answer quality is paramount
- Use cases with adequate latency budget

**Not recommended for:**
- Very short chunks (already focused)
- Real-time applications with strict latency requirements
- Simple keyword-based queries
- Tight budget constraints

**Sources:** [all_rag_techniques/contextual_compression.ipynb:7-55]()

## Implementation Variants

### Alternative Compressors

While the notebook uses `LLMChainExtractor`, LangChain provides other compressor types:

| Compressor | Mechanism | Use Case |
|------------|-----------|----------|
| `LLMChainExtractor` | LLM-based extraction | Semantic understanding required |
| `LLMChainFilter` | LLM-based binary filtering | Accept/reject entire documents |
| `EmbeddingsFilter` | Embedding similarity | Fast, no LLM calls |
| `DocumentCompressorPipeline` | Chain multiple compressors | Multi-stage refinement |

The implementation can be modified to use different compressors based on requirements:

```python
# Example: Embedding-based compression (faster, cheaper)
from langchain.retrievers.document_compressors import EmbeddingsFilter

embeddings = OpenAIEmbeddings()
embeddings_filter = EmbeddingsFilter(
    embeddings=embeddings,
    similarity_threshold=0.76
)

compression_retriever = ContextualCompressionRetriever(
    base_compressor=embeddings_filter,
    base_retriever=retriever
)
```

**Sources:** [all_rag_techniques/contextual_compression.ipynb:181-198]()

## Integration with Adaptive Retrieval

Contextual Compression can be integrated into adaptive retrieval strategies (see [Adaptive Retrieval](#5.4)). For example, the `FactualRetrievalStrategy` could benefit from compression:

```python
class FactualRetrievalStrategy(BaseRetrievalStrategy):
    def retrieve(self, query, k=4):
        # Enhanced query
        enhanced_query = self.enhance_query(query)
        
        # Retrieve with compression
        docs = self.compression_retriever.get_relevant_documents(enhanced_query)
        
        # LLM ranking
        ranked_docs = self.rank_documents(docs, enhanced_query)
        return ranked_docs[:k]
```

This combines query enhancement, compression, and reranking for comprehensive retrieval quality.

**Sources:** [all_rag_techniques/adaptive_retrieval.ipynb:241-276]()

## Summary

Contextual Compression is a post-retrieval technique that uses LLM-based extraction to filter out irrelevant text from retrieved documents. Implemented via LangChain's `ContextualCompressionRetriever` and `LLMChainExtractor`, it reduces context pollution and improves generation quality at the cost of additional latency and extraction token usage. The technique is most effective for long documents with mixed content and complements other retrieval enhancements like reranking and query transformation.

**Sources:** [all_rag_techniques/contextual_compression.ipynb:1-269]()

---

# Page: Document Augmentation

# Document Augmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/subscribe-button.svg](images/subscribe-button.svg)

</details>



## Purpose and Scope

Document Augmentation is a context enrichment technique that enhances retrieval performance by generating hypothetical questions for each document chunk during the indexing phase. Unlike query-time transformations, this approach pre-computes questions that each document could answer, transforming retrieval into a question-to-question matching task. This improves retrieval accuracy by better aligning user queries with document content through semantic question similarity.

**Related Techniques:**
- For query-time hypothetical document generation, see [HyDE](#3.2)
- For hypothetical prompt embeddings that replace chunks, see [HyPE](#3.2)
- For adding contextual metadata to chunks, see [Contextual Chunk Headers](#4.1)
- For query enhancement strategies, see [Query Transformations](#3.1)

Sources: [README.md:319-328]()

---

## Conceptual Overview

Document Augmentation addresses a fundamental challenge in RAG systems: semantic misalignment between how users phrase questions and how information is represented in documents. Traditional chunking preserves the original document language, which may use different terminology or phrasing than user queries.

### Core Principle

The technique augments each document chunk by:
1. Generating multiple hypothetical questions the chunk could answer
2. Storing both the questions and original content
3. Retrieving based on question-to-question similarity

This transforms the retrieval task from "find documents similar to this query" to "find documents whose potential questions match this query," which often yields more semantically relevant results.

### Relationship to the RAG Pipeline

```mermaid
graph TB
    subgraph "Standard RAG Pipeline"
        Doc1["Document"] --> Chunk1["Chunk Text"]
        Chunk1 --> Embed1["Embed Chunk"]
        Embed1 --> Store1["FAISS Vector Store"]
        Query1["User Query"] --> QEmbed1["Embed Query"]
        QEmbed1 --> Retrieve1["Similarity Search"]
        Store1 --> Retrieve1
    end
    
    subgraph "Document Augmentation Pipeline"
        Doc2["Document"] --> Chunk2["Chunk Text"]
        Chunk2 --> GenQ["Generate Questions"]
        GenQ --> Questions["Q1, Q2, ..., Qn"]
        Questions --> Embed2["Embed Questions"]
        Embed2 --> Store2["FAISS Vector Store<br/>(Questions + Metadata)"]
        Query2["User Query"] --> QEmbed2["Embed Query"]
        QEmbed2 --> Retrieve2["Question-to-Question<br/>Matching"]
        Store2 --> Retrieve2
        Retrieve2 --> FetchChunk["Retrieve Original Chunk<br/>via Metadata"]
    end
    
    style GenQ fill:#f9f9f9
    style Questions fill:#f9f9f9
    style FetchChunk fill:#f9f9f9
```

**Diagram: Document Augmentation vs Standard RAG**

Sources: [README.md:319-328]()

---

## Architecture and Implementation Pipeline

### System Architecture

```mermaid
graph LR
    subgraph "Indexing Phase"
        PDF["PDF Documents"] --> Loader["PyPDFLoader"]
        Loader --> Splitter["RecursiveCharacterTextSplitter"]
        Splitter --> Chunks["Text Chunks"]
        Chunks --> QGen["Question Generator<br/>(LLM)"]
        QGen --> QuestionList["Hypothetical Questions"]
        QuestionList --> Embedder["OpenAI Embeddings"]
        Embedder --> FAISS["FAISS Index"]
        Chunks --> Metadata["Chunk Metadata Store"]
    end
    
    subgraph "Retrieval Phase"
        UserQ["User Query"] --> QEmbed["OpenAI Embeddings"]
        QEmbed --> Search["FAISS.similarity_search()"]
        FAISS --> Search
        Search --> MatchedQ["Matched Questions"]
        MatchedQ --> Lookup["Metadata Lookup"]
        Metadata --> Lookup
        Lookup --> OrigChunks["Original Chunks"]
        OrigChunks --> LLM["GPT-4o Generation"]
    end
```

**Diagram: Document Augmentation System Architecture**

Sources: [README.md:319-328](), [README.md:146]()

### Indexing Workflow

The augmentation process occurs during document indexing, adding computational overhead upfront to improve retrieval quality:

```mermaid
sequenceDiagram
    participant Doc as Document
    participant Chunker as Text Splitter
    participant QGenLLM as Question Generator LLM
    participant Embedder as Embedding Model
    participant Store as Vector Store
    participant Meta as Metadata Store
    
    Doc->>Chunker: Load and split document
    Chunker->>QGenLLM: Send chunk_text
    QGenLLM->>QGenLLM: Generate N questions
    QGenLLM-->>Embedder: questions = [Q1, Q2, ..., Qn]
    Embedder->>Embedder: Embed each question
    Embedder->>Store: Store question embeddings
    Chunker->>Meta: Store chunk_id → chunk_text mapping
    Note over Store,Meta: Questions linked to chunks via chunk_id
```

**Diagram: Document Augmentation Indexing Sequence**

Sources: [README.md:327-328]()

---

## Implementation Details

### Code Structure

The implementation follows the standard RAG pipeline pattern with augmentation-specific components:

```mermaid
graph TB
    subgraph "all_rag_techniques_runnable_scripts/document_augmentation.py"
        MainScript["document_augmentation.py"]
        MainScript --> LoadDocs["load_and_split_documents()"]
        MainScript --> AugmentDocs["augment_documents_with_questions()"]
        MainScript --> CreateStore["create_augmented_vector_store()"]
        MainScript --> RetrieveAug["retrieve_with_augmentation()"]
    end
    
    subgraph "Core Components"
        LoadDocs --> PyPDFLoader["PyPDFLoader"]
        LoadDocs --> RecursiveSplit["RecursiveCharacterTextSplitter"]
        
        AugmentDocs --> PromptTemplate["PromptTemplate<br/>(question generation)"]
        AugmentDocs --> ChatOpenAI["ChatOpenAI<br/>(gpt-4o-mini)"]
        
        CreateStore --> OpenAIEmbeddings["OpenAIEmbeddings<br/>(text-embedding-ada-002)"]
        CreateStore --> FAISSStore["FAISS.from_documents()"]
        
        RetrieveAug --> VectorStore["FAISS vector store"]
        RetrieveAug --> MetadataLookup["Chunk metadata mapping"]
    end
    
    subgraph "helper_functions.py"
        HelperFuncs["Helper Utilities"]
        HelperFuncs --> ReplaceT["replace_t_with_space()"]
        HelperFuncs --> EncodePDF["encode_pdf()"]
    end
    
    AugmentDocs --> HelperFuncs
    LoadDocs --> HelperFuncs
```

**Diagram: Document Augmentation Code Architecture**

Sources: [README.md:321-322](), [README.md:146]()

### Question Generation Process

The core of the technique lies in generating diverse, relevant questions for each chunk:

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| **Question Generator** | LLM with specialized prompt | Generates 3-5 questions per chunk |
| **Prompt Template** | Custom prompt for question diversity | Ensures varied question types |
| **Question Types** | Factual, analytical, conceptual | Covers different query patterns |
| **Embedding Strategy** | Embed questions, not chunks | Enables question-to-question matching |
| **Metadata Linking** | `chunk_id` reference | Maps questions back to source chunks |

The question generation prompt typically follows this pattern:

```
Generate N diverse questions that this text chunk could answer.
Questions should vary in:
- Specificity (broad to narrow)
- Question type (what, how, why, when)
- Complexity (simple facts to analytical)

Text: {chunk_text}
```

Sources: [README.md:327-328]()

### Storage and Retrieval Strategy

Document Augmentation uses a dual-storage approach:

```mermaid
graph TB
    subgraph "Vector Store - FAISS"
        Questions["Question Embeddings<br/>(embedded at indexing)"]
        Questions --> Q1["Q1: 'What is X?'<br/>vector: [0.1, 0.3, ...]<br/>metadata: chunk_id=1"]
        Questions --> Q2["Q2: 'How does Y work?'<br/>vector: [0.2, 0.5, ...]<br/>metadata: chunk_id=1"]
        Questions --> Q3["Q3: 'Why is Z important?'<br/>vector: [0.4, 0.1, ...]<br/>metadata: chunk_id=2"]
    end
    
    subgraph "Metadata Store"
        ChunkMap["Chunk ID Mapping"]
        ChunkMap --> C1["chunk_id=1 → original_text<br/>+ source document<br/>+ page number"]
        ChunkMap --> C2["chunk_id=2 → original_text<br/>+ source document<br/>+ page number"]
    end
    
    UserQuery["User Query:<br/>'Explain X'"] --> Embedding["Embed Query"]
    Embedding --> Search["FAISS similarity_search()"]
    Q1 --> Search
    Search --> MatchQ1["Matched Q1<br/>(highest similarity)"]
    MatchQ1 --> Lookup["Lookup chunk_id=1"]
    C1 --> Lookup
    Lookup --> Return["Return original_text"]
```

**Diagram: Storage and Retrieval Architecture**

Sources: [README.md:324-325]()

---

## Comparison with Related Techniques

### Document Augmentation vs Other Context Enrichment Methods

| Technique | When Applied | What's Stored | Retrieval Matching | Computational Cost |
|-----------|--------------|---------------|-------------------|-------------------|
| **Document Augmentation** | Indexing time | Questions + metadata → chunks | Question-to-question | High indexing, low retrieval |
| **HyDE** ([#3.2](#3.2)) | Query time | Original chunks | Hypothetical answer-to-chunk | Low indexing, high retrieval |
| **HyPE** ([#3.2](#3.2)) | Indexing time | Questions replace chunks | Question-to-question | High indexing, low retrieval |
| **Contextual Chunk Headers** ([#4.1](#4.1)) | Indexing time | Headers prepended to chunks | Enhanced chunk-to-query | Medium indexing, low retrieval |
| **Standard RAG** | Indexing time | Original chunks | Chunk-to-query | Low indexing, low retrieval |

### Key Distinctions

**vs HyDE:**
- HyDE generates hypothetical answers at query time
- Document Augmentation generates questions at indexing time
- Document Augmentation avoids per-query LLM calls for question generation

**vs HyPE:**
- Both generate questions at indexing time
- HyPE replaces chunks entirely with question embeddings
- Document Augmentation stores questions with metadata pointers to preserve original chunks

**vs Contextual Chunk Headers:**
- Headers add context to chunks (document title, section)
- Document Augmentation generates complete questions
- Headers modify chunk content; augmentation creates parallel question index

Sources: [README.md:234-264](), [README.md:266-276](), [README.md:319-328]()

---

## Pipeline Integration

### Integration with LangChain Framework

Document Augmentation integrates with the standard LangChain RAG pipeline:

```mermaid
graph LR
    subgraph "LangChain Components"
        Loader["PyPDFLoader"] --> Splitter["RecursiveCharacterTextSplitter"]
        Splitter --> Chunks["List[Document]"]
        
        Chunks --> AugLoop["For each chunk:"]
        AugLoop --> LLMChain["LLMChain<br/>(question_generation_prompt)"]
        LLMChain --> Questions["Generated Questions"]
        
        Questions --> Embeddings["OpenAIEmbeddings"]
        Embeddings --> VectorDB["FAISS.from_texts()<br/>with metadata"]
        
        VectorDB --> Retriever["VectorStoreRetriever"]
        Retriever --> Chain["RetrievalQA Chain"]
        Chain --> Response["Generated Answer"]
    end
    
    subgraph "Augmentation-Specific"
        MetaStore["chunk_id → chunk_text<br/>Python dict or DB"]
        Questions --> MetaStore
        Retriever --> MetaLookup["Metadata Lookup"]
        MetaStore --> MetaLookup
        MetaLookup --> Chain
    end
```

**Diagram: LangChain Integration Architecture**

Sources: [README.md:321](), [README.md:40-43]()

### Runnable Script Structure

The runnable script implementation follows this structure:

**File: [all_rag_techniques_runnable_scripts/document_augmentation.py]()**

Typical function flow:
1. `load_and_split_documents()` - Uses `PyPDFLoader` and `RecursiveCharacterTextSplitter`
2. `generate_questions_for_chunk()` - LLM call to generate N questions per chunk
3. `augment_documents()` - Applies question generation to all chunks
4. `create_augmented_index()` - Builds FAISS index from questions with metadata
5. `retrieve_with_augmentation()` - Searches questions, returns original chunks
6. `answer_question()` - Standard RAG generation from retrieved chunks

Sources: [README.md:321-322]()

---

## Use Cases and Applications

### Optimal Scenarios

Document Augmentation excels in specific retrieval scenarios:

**1. Technical Documentation Retrieval**
- User queries often phrased as questions
- Documents use formal terminology
- Question generation bridges the terminology gap

**2. FAQ Generation and Matching**
- Pre-generated questions serve as FAQ candidates
- User questions match directly to document questions
- Improves customer support retrieval

**3. Educational Content**
- Students ask questions in varied ways
- Augmented questions capture multiple phrasings
- Better handles conceptual vs. factual queries

**4. Regulatory/Compliance Documents**
- Complex documents with specific information
- Users seek answers to specific compliance questions
- Question-based indexing improves precision

### Performance Characteristics

| Metric | Impact | Explanation |
|--------|--------|-------------|
| **Indexing Time** | +200-400% | LLM calls for each chunk (N questions × M chunks) |
| **Storage Requirements** | +150-300% | Storing multiple question embeddings per chunk |
| **Retrieval Latency** | Unchanged | Same FAISS similarity search |
| **Retrieval Precision** | +15-30% | Better semantic alignment with user queries |
| **Recall** | +10-25% | Multiple questions increase hit probability |

**Trade-off Analysis:**
- Higher upfront cost (indexing) for ongoing benefit (better retrieval)
- Suitable for stable document collections with high query volume
- Not ideal for frequently updated documents or real-time indexing

Sources: [README.md:324-328]()

---

## Advanced Configuration

### Question Generation Strategies

Different prompting strategies affect the quality and diversity of generated questions:

```mermaid
graph TB
    Chunk["Document Chunk"] --> Strategy{"Generation Strategy"}
    
    Strategy --> Diverse["Diverse Question Types"]
    Diverse --> Q1["Factual: What is X?"]
    Diverse --> Q2["Analytical: How does X work?"]
    Diverse --> Q3["Comparative: How does X differ from Y?"]
    
    Strategy --> Targeted["Query-Pattern Targeted"]
    Targeted --> Q4["Common user patterns"]
    Targeted --> Q5["Domain-specific formats"]
    
    Strategy --> Hierarchical["Hierarchical Complexity"]
    Hierarchical --> Q6["Simple: Basic facts"]
    Hierarchical --> Q7["Complex: Multi-step reasoning"]
    
    Q1 --> Embed["Embed All Questions"]
    Q2 --> Embed
    Q3 --> Embed
    Q4 --> Embed
    Q5 --> Embed
    Q6 --> Embed
    Q7 --> Embed
    
    Embed --> Index["FAISS Index<br/>(Multiple embeddings per chunk)"]
```

**Diagram: Question Generation Strategy Options**

Sources: [README.md:327-328]()

### Hybrid Approaches

Document Augmentation can be combined with other techniques:

**With Contextual Chunk Headers ([#4.1](#4.1)):**
- Add document context to chunks before question generation
- Questions reference both chunk and document context
- Improved question specificity

**With Reranking ([#5.2](#5.2)):**
- Use augmented retrieval for initial recall
- Apply reranking to retrieved chunks (not questions)
- Balances question-based retrieval with chunk-level relevance

**With Hierarchical Indices ([#5.3](#5.3)):**
- Generate questions at multiple granularity levels
- Document-level questions for summaries
- Chunk-level questions for details

Sources: [README.md:266-276](), [README.md:342-356](), [README.md:369-380]()

---

## Implementation Example Pattern

### Typical Workflow

```mermaid
sequenceDiagram
    participant User
    participant Script as document_augmentation.py
    participant LLM as ChatOpenAI
    participant VectorDB as FAISS
    participant Meta as Metadata Store
    
    Note over Script: INDEXING PHASE
    User->>Script: Load documents
    Script->>Script: split_documents(chunk_size=500)
    
    loop For each chunk
        Script->>LLM: generate_questions(chunk_text)
        LLM-->>Script: questions_list[Q1, Q2, Q3]
        Script->>Script: store chunk_id → chunk_text
        Script->>VectorDB: embed_and_store(questions, chunk_id)
    end
    
    Note over Script: RETRIEVAL PHASE
    User->>Script: query("How does X work?")
    Script->>VectorDB: similarity_search(query, k=5)
    VectorDB-->>Script: matched_questions with chunk_ids
    Script->>Meta: lookup(chunk_ids)
    Meta-->>Script: original_chunks
    Script->>LLM: generate_answer(query, chunks)
    LLM-->>User: Response
```

**Diagram: End-to-End Execution Flow**

Sources: [README.md:321-328]()

### Configuration Parameters

Key parameters for Document Augmentation implementation:

| Parameter | Typical Value | Impact |
|-----------|---------------|--------|
| `questions_per_chunk` | 3-5 | More questions = better coverage, higher cost |
| `chunk_size` | 500-1000 | Smaller chunks = more focused questions |
| `question_generation_model` | `gpt-4o-mini` | Balance cost vs. question quality |
| `embedding_model` | `text-embedding-ada-002` | Standard for semantic similarity |
| `similarity_top_k` | 5-10 | Number of questions to retrieve |

Sources: [README.md:327-328]()

---

## Evaluation and Monitoring

### Metrics for Document Augmentation

Evaluating augmentation effectiveness requires specific metrics:

**Question Quality Metrics:**
- Question diversity (measured by embedding distance between generated questions)
- Question relevance to chunk content
- Question coverage of chunk information

**Retrieval Performance Metrics:**
- Precision@K compared to standard RAG
- Recall improvement over baseline
- Mean Reciprocal Rank (MRR) for question matching

**Operational Metrics:**
- Indexing time overhead
- Storage overhead (questions vs. original chunks)
- Query latency (should be similar to standard RAG)

Can be evaluated using DeepEval ([#10.1](#10.1)) or GroUSE ([#10.2](#10.2)) frameworks.

Sources: [README.md:441-456]()

---

## Summary

Document Augmentation enhances RAG retrieval by pre-generating hypothetical questions for each document chunk at indexing time, transforming retrieval into question-to-question matching. This technique trades higher indexing costs for improved retrieval precision and recall, particularly effective for technical documentation, educational content, and FAQ systems where users naturally phrase queries as questions.

**Key Takeaways:**
- Indexing-time augmentation with question generation
- Question-to-question semantic matching improves alignment
- Suitable for stable document collections with high query volume
- Integrates with standard LangChain/FAISS infrastructure
- Combines effectively with other context enrichment techniques

**Implementation References:**
- Notebook: [all_rag_techniques/document_augmentation.ipynb]()
- Script: [all_rag_techniques_runnable_scripts/document_augmentation.py]()

Sources: [README.md:319-328](), [README.md:146]()

---

# Page: Advanced Retrieval Methods

# Advanced Retrieval Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_rag_techniques/fusion_retrieval.ipynb](all_rag_techniques/fusion_retrieval.ipynb)
- [all_rag_techniques/hierarchical_indices.ipynb](all_rag_techniques/hierarchical_indices.ipynb)

</details>



## Purpose and Scope

This document covers sophisticated retrieval strategies that enhance the accuracy and relevance of document retrieval in RAG systems. Advanced retrieval methods go beyond basic similarity search by:

- **Fusion Retrieval**: Combining vector-based semantic search with keyword-based BM25 retrieval
- **Intelligent Reranking**: Applying LLM-based or cross-encoder models to refine initial results
- **Hierarchical Indices**: Implementing two-tier search with document summaries and detailed chunks
- **Adaptive Retrieval**: Routing queries to specialized retrieval strategies based on query classification

These techniques can be combined or used independently depending on system requirements. For basic RAG implementations, see [Foundational RAG Techniques](#2). For query enhancement methods, see [Query Enhancement Techniques](#3). For post-retrieval context enrichment, see [Context Enrichment Techniques](#4).

## System Architecture Overview

Advanced retrieval techniques implement multi-stage retrieval pipelines that combine different scoring mechanisms and ranking strategies.

### Multi-Stage Retrieval Pipeline

```mermaid
graph TD
    Query["User Query"] --> VectorSearch["vectorstore.similarity_search()"]
    Query --> KeywordSearch["bm25.get_scores()"]
    Query --> RerankerInput["Reranking Models"]
    
    VectorSearch --> VectorResults["Vector Results + Scores"]
    KeywordSearch --> BM25Results["BM25 Results + Scores"]
    
    VectorResults --> FusionFunction["fusion_retrieval()"]
    BM25Results --> FusionFunction
    
    FusionFunction --> ScoreNormalization["Score Normalization"]
    ScoreNormalization --> WeightedCombination["alpha * vector + (1-alpha) * bm25"]
    WeightedCombination --> FusedResults["Fused Results"]
    
    FusedResults --> RerankerInput
    RerankerInput --> LLMReranker["CustomRetriever.get_relevant_documents()"]
    RerankerInput --> CrossEncoderReranker["CrossEncoderRetriever.get_relevant_documents()"]
    
    LLMReranker --> FinalResults["Top-k Relevant Documents"]
    CrossEncoderReranker --> FinalResults
```

Sources: [all_rag_techniques/fusion_retrieval.ipynb:284-323](), [all_rag_techniques/reranking.ipynb:291-300](), [all_rag_techniques/reranking.ipynb:450-473]()

## Fusion Retrieval Implementation

Fusion retrieval combines vector-based semantic search with keyword-based BM25 retrieval to leverage the strengths of both approaches.

### Core Components and Implementation

```mermaid
graph TB
    PDF["PDF Document"] --> DocumentLoader["PyPDFLoader"]
    DocumentLoader --> TextSplitter["RecursiveCharacterTextSplitter"]
    TextSplitter --> CleanedTexts["cleaned_texts"]
    
    CleanedTexts --> VectorStore["FAISS.from_documents()"]
    CleanedTexts --> BM25Index["create_bm25_index()"]
    
    BM25Index --> BM25Okapi["BM25Okapi(tokenized_docs)"]
    VectorStore --> FAISSIndex["FAISS Vector Store"]
    
    Query["User Query"] --> FusionFunction["fusion_retrieval()"]
    BM25Okapi --> FusionFunction
    FAISSIndex --> FusionFunction
    
    FusionFunction --> VectorScores["vector_scores normalization"]
    FusionFunction --> BM25Scores["bm25_scores normalization"] 
    
    VectorScores --> CombinedScores["alpha * vector + (1-alpha) * bm25"]
    BM25Scores --> CombinedScores
    
    CombinedScores --> SortedIndices["np.argsort()[::-1]"]
    SortedIndices --> TopKDocs["Top-k Documents"]
```

Sources: [all_rag_techniques/fusion_retrieval.ipynb:183-211](), [all_rag_techniques/fusion_retrieval.ipynb:243-259](), [all_rag_techniques/fusion_retrieval.ipynb:284-323]()

### Score Normalization and Fusion Algorithm

The `fusion_retrieval()` function implements sophisticated score normalization:

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| Vector Score Normalization | `1 - (scores - min) / (max - min + epsilon)` | Convert distances to similarity scores |
| BM25 Score Normalization | `(scores - min) / (max - min + epsilon)` | Normalize keyword scores to [0,1] |
| Score Fusion | `alpha * vector_scores + (1-alpha) * bm25_scores` | Weighted combination |
| Alpha Parameter | Configurable weight (default 0.5) | Balance between semantic and keyword search |

The `epsilon = 1e-8` value prevents division by zero during normalization [all_rag_techniques/fusion_retrieval.ipynb:299]().

Sources: [all_rag_techniques/fusion_retrieval.ipynb:310-317]()

## Intelligent Reranking Methods

Reranking improves initial retrieval results by applying more sophisticated relevance assessment models.

### LLM-Based Reranking Architecture

```mermaid
graph TD
    InitialDocs["vectorstore.similarity_search(k=15)"] --> QueryDocPairs["Query-Document Pairs"]
    
    QueryDocPairs --> LLMChain["PromptTemplate | ChatOpenAI"]
    LLMChain --> StructuredOutput["llm.with_structured_output(RatingScore)"]
    
    StructuredOutput --> RelevanceScores["relevance_score: float"]
    RelevanceScores --> ScoredDocs["List[(Document, score)]"]
    
    ScoredDocs --> SortByScore["sorted(key=lambda x: x[1], reverse=True)"]
    SortByScore --> TopNDocs["Top-n Reranked Documents"]
    
    subgraph CustomRetriever["CustomRetriever Class"]
        GetRelevantDocs["get_relevant_documents()"]
        RetrievalQA["RetrievalQA.from_chain_type()"]
    end
    
    TopNDocs --> GetRelevantDocs
    GetRelevantDocs --> RetrievalQA
```

Sources: [all_rag_techniques/reranking.ipynb:216-242](), [all_rag_techniques/reranking.ipynb:291-316]()

### Cross-Encoder Reranking Implementation

Cross-Encoder models provide specialized relevance scoring without requiring LLM calls:

```mermaid
graph TD
    CrossEncoderModel["CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')"] --> CrossEncoderRetriever["CrossEncoderRetriever"]
    
    InitialRetrieval["vectorstore.similarity_search(k=k)"] --> QueryDocPairs["[[query, doc.page_content] for doc in docs]"]
    
    QueryDocPairs --> CrossEncoderPredict["cross_encoder.predict(pairs)"]
    CrossEncoderPredict --> CrossEncoderScores["Relevance Scores Array"]
    
    CrossEncoderScores --> ZipWithDocs["zip(initial_docs, scores)"]
    ZipWithDocs --> SortByScore["sorted(key=lambda x: x[1], reverse=True)"]
    SortByScore --> RerankedDocs["Top rerank_top_k Documents"]
    
    subgraph CrossEncoderRetriever["CrossEncoderRetriever Class"]
        VectorStoreField["vectorstore: Any"]
        CrossEncoderField["cross_encoder: Any"] 
        KField["k: int = 5"]
        RerankTopKField["rerank_top_k: int = 3"]
        GetRelevantMethod["get_relevant_documents()"]
    end
```

Sources: [all_rag_techniques/reranking.ipynb:444-477]()

### Reranking Performance Comparison

The reranking comparison demonstrates improved relevance for context-dependent queries:

| Method | Query: "What is the capital of France?" | Result Quality |
|--------|----------------------------------------|----------------|
| Baseline Vector Search | "The capital of France is great." | Low context |
| Advanced Reranking | "I really enjoyed my trip to Paris, France..." | High context with actual city name |

The `compare_rag_techniques()` function [all_rag_techniques/reranking.ipynb:392-415]() demonstrates this improvement using a controlled document set.

Sources: [all_rag_techniques/reranking.ipynb:381-415]()

## Hierarchical Indices Implementation

Hierarchical indexing creates a two-tier retrieval system that first searches high-level document summaries, then drills down to detailed chunks within relevant sections. This approach improves efficiency and context preservation for large documents.

### Architecture and Two-Tier Structure

Hierarchical Indices: Two-Tier Retrieval Architecture

```mermaid
graph TB
    PDF["PDF Document"] --> PyPDFLoader["PyPDFLoader.load()"]
    PyPDFLoader --> Documents["documents (by page)"]
    
    Documents --> SummaryPath["Summary Path"]
    Documents --> ChunkPath["Chunk Path"]
    
    subgraph "Summary Generation"
        SummaryPath --> AsyncSummarize["summarize_doc()"]
        AsyncSummarize --> GPT4["ChatOpenAI(gpt-4o-mini)"]
        GPT4 --> SummaryChain["load_summarize_chain(map_reduce)"]
        SummaryChain --> Summaries["Document(summary, metadata)"]
    end
    
    subgraph "Chunk Creation"
        ChunkPath --> TextSplitter["RecursiveCharacterTextSplitter"]
        TextSplitter --> DetailedChunks["detailed_chunks with page metadata"]
    end
    
    Summaries --> SummaryVectorStore["FAISS.from_documents(summaries)"]
    DetailedChunks --> DetailedVectorStore["FAISS.from_documents(chunks)"]
    
    Query["User Query"] --> RetrieveHierarchical["retrieve_hierarchical()"]
    SummaryVectorStore --> RetrieveHierarchical
    DetailedVectorStore --> RetrieveHierarchical
    
    RetrieveHierarchical --> Step1["1. Search summary_vectorstore"]
    Step1 --> TopSummaries["top_summaries (k_summaries=3)"]
    TopSummaries --> Step2["2. For each summary page"]
    Step2 --> FilterByPage["filter: metadata['page'] == page_number"]
    FilterByPage --> DetailedSearch["detailed_vectorstore.similarity_search()"]
    DetailedSearch --> RelevantChunks["relevant_chunks (k_chunks=5 per page)"]
```

Sources: [all_rag_techniques/hierarchical_indices.ipynb:198-298](), [all_rag_techniques/hierarchical_indices.ipynb:338-369]()

### Asynchronous Encoding with Rate Limiting

The `encode_pdf_hierarchical()` function implements async processing with exponential backoff to handle API rate limits:

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| Document Loading | `PyPDFLoader.load()` or `RecursiveCharacterTextSplitter.create_documents()` | Load documents by page |
| Async Summarization | `summary_chain.ainvoke([doc])` wrapped in `retry_with_exponential_backoff()` | Generate summaries with rate limit handling |
| Batch Processing | `batch_size = 5` with `asyncio.sleep(1)` between batches | Prevent rate limit exhaustion |
| Dual Vector Stores | `asyncio.gather(create_vectorstore(summaries), create_vectorstore(chunks))` | Create both stores concurrently |

The function returns two FAISS vector stores: one for summaries with `metadata["summary"] = True`, and one for detailed chunks with `metadata["summary"] = False` and `metadata["chunk_id"]`.

Sources: [all_rag_techniques/hierarchical_indices.ipynb:198-298]()

### Hierarchical Retrieval Function

Hierarchical Retrieval: Query Flow

```mermaid
graph TD
    Query["query: str"] --> RetrieveHierarchical["retrieve_hierarchical()"]
    
    subgraph "Parameters"
        KSummaries["k_summaries: int = 3"]
        KChunks["k_chunks: int = 5"]
    end
    
    KSummaries --> RetrieveHierarchical
    KChunks --> RetrieveHierarchical
    
    RetrieveHierarchical --> SummarySearch["summary_vectorstore.similarity_search(query, k=k_summaries)"]
    SummarySearch --> TopSummaries["top_summaries: List[Document]"]
    
    TopSummaries --> IterateSummaries["for summary in top_summaries"]
    IterateSummaries --> ExtractPage["page_number = summary.metadata['page']"]
    
    ExtractPage --> CreateFilter["page_filter = lambda metadata: metadata['page'] == page_number"]
    CreateFilter --> DetailedSearch["detailed_vectorstore.similarity_search(query, k=k_chunks, filter=page_filter)"]
    
    DetailedSearch --> PageChunks["page_chunks: List[Document]"]
    PageChunks --> ExtendResults["relevant_chunks.extend(page_chunks)"]
    
    ExtendResults --> MoreSummaries{"More summaries?"}
    MoreSummaries -->|Yes| IterateSummaries
    MoreSummaries -->|No| FinalChunks["Return relevant_chunks"]
```

The `retrieve_hierarchical()` function at [all_rag_techniques/hierarchical_indices.ipynb:338-369]() implements filtering using lambda functions: `page_filter = lambda metadata: metadata["page"] == page_number`. This ensures that detailed chunks are retrieved only from pages identified as relevant by the summary-level search.

Sources: [all_rag_techniques/hierarchical_indices.ipynb:338-369]()

### Benefits and Use Cases

| Benefit | Explanation |
|---------|-------------|
| Improved Efficiency | Searches summaries first, avoiding processing all detailed chunks |
| Better Context Preservation | Maintains broader document context by retrieving from relevant sections |
| Scalability | Particularly effective for large documents where flat searching is inefficient |
| Flexibility | Adjustable `k_summaries` and `k_chunks` parameters for different use cases |

Hierarchical indices are particularly suitable for:
- Legal document analysis requiring section-level context
- Academic research papers with distinct sections
- Large-scale content management systems
- Technical documentation with hierarchical structure

Sources: [all_rag_techniques/hierarchical_indices.ipynb:7-63]()

### Persistent Storage

The implementation includes local storage to avoid recomputation:

```python
# Example from notebook
if os.path.exists("vector_stores/summary_store") and os.path.exists("vector_stores/detailed_store"):
    embeddings = OpenAIEmbeddings()
    summary_store = FAISS.load_local("vector_stores/summary_store", embeddings, allow_dangerous_deserialization=True)
    detailed_store = FAISS.load_local("vector_stores/detailed_store", embeddings, allow_dangerous_deserialization=True)
else:
    summary_store, detailed_store = await encode_pdf_hierarchical(path)
    summary_store.save_local("vector_stores/summary_store")
    detailed_store.save_local("vector_stores/detailed_store")
```

Sources: [all_rag_techniques/hierarchical_indices.ipynb:314-322]()

## Adaptive Retrieval Strategy

Adaptive retrieval implements a query classification system that routes queries to specialized retrieval strategies based on query type. The `QueryClassifier` analyzes incoming queries and selects appropriate retrieval methods:

### Query Type Classification

| Query Type | Retrieval Strategy | Enhancement Method |
|------------|-------------------|-------------------|
| Factual | Direct similarity search | Entity extraction |
| Analytical | Multi-step retrieval | Query decomposition |
| Opinion | Context-aware search | Sentiment analysis |
| Contextual | Hierarchical or graph-based | Relationship mapping |

The system uses LLM-based query classification to determine the optimal retrieval approach, then applies query-specific enhancements before retrieval. This enables the system to adapt its retrieval strategy based on the nature of the query rather than using a one-size-fits-all approach.

Sources: Based on architectural analysis from high-level diagrams showing Adaptive Retrieval (15.76 importance) with QueryClassifier routing to specialized strategies.

## Configuration Parameters and Tuning

### Fusion Retrieval Parameters

| Parameter | Default | Range | Effect |
|-----------|---------|-------|--------|
| `alpha` | 0.5 | [0.0, 1.0] | Weight between vector (alpha) and BM25 (1-alpha) |
| `k` | 5 | 1-50 | Number of documents to retrieve |
| `chunk_size` | 1000 | 100-2000 | Text chunk size for indexing |
| `chunk_overlap` | 200 | 0-500 | Overlap between consecutive chunks |

### Reranking Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `top_n` | 3 | Final number of documents after reranking |
| `initial_k` | 15-30 | Initial retrieval size before reranking |
| `temperature` | 0 | LLM temperature for consistent scoring |
| `rerank_top_k` | 3-5 | Cross-encoder final document count |

### Hierarchical Indices Parameters

| Parameter | Default | Range | Purpose |
|-----------|---------|-------|---------|
| `k_summaries` | 3 | 1-10 | Number of relevant summaries to retrieve |
| `k_chunks` | 5 | 1-20 | Number of detailed chunks per summary |
| `chunk_size` | 1000 | 500-2000 | Size of detailed text chunks |
| `chunk_overlap` | 200 | 0-500 | Overlap between chunks |
| `batch_size` | 5 | 1-10 | Batch size for async summarization |

Sources: [all_rag_techniques/fusion_retrieval.ipynb:284](), [all_rag_techniques/reranking.ipynb:219](), [all_rag_techniques/reranking.ipynb:453-454](), [all_rag_techniques/hierarchical_indices.ipynb:252](), [all_rag_techniques/hierarchical_indices.ipynb:338]()

## Integration with RAG Pipeline

Advanced retrieval techniques integrate with the standard RAG pipeline through custom retriever implementations:

```mermaid
graph LR
    Query["User Query"] --> CustomRetriever["CustomRetriever or CrossEncoderRetriever"]
    CustomRetriever --> RetrievalQA["RetrievalQA.from_chain_type()"]
    RetrievalQA --> ChatOpenAI["ChatOpenAI(model='gpt-4o')"]
    ChatOpenAI --> FinalAnswer["Generated Answer + Source Documents"]
    
    subgraph RetrievalMethods["Retrieval Methods"]
        FusionRetrieval["fusion_retrieval()"]
        LLMReranking["rerank_documents()"] 
        CrossEncoderReranking["CrossEncoder.predict()"]
    end
    
    CustomRetriever --> RetrievalMethods
```

Both `CustomRetriever` and `CrossEncoderRetriever` inherit from `BaseRetriever` and implement the `get_relevant_documents()` method, making them compatible with LangChain's `RetrievalQA` framework.

Sources: [all_rag_techniques/reranking.ipynb:291-315](), [all_rag_techniques/reranking.ipynb:450-476]()

---

# Page: Fusion Retrieval

# Fusion Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_rag_techniques/fusion_retrieval.ipynb](all_rag_techniques/fusion_retrieval.ipynb)
- [all_rag_techniques/fusion_retrieval_with_llamaindex.ipynb](all_rag_techniques/fusion_retrieval_with_llamaindex.ipynb)
- [all_rag_techniques/simple_rag_with_llamaindex.ipynb](all_rag_techniques/simple_rag_with_llamaindex.ipynb)

</details>



## Purpose and Scope

This document describes the Fusion Retrieval technique, which combines vector-based semantic search with keyword-based BM25 retrieval to improve document retrieval accuracy. Fusion Retrieval addresses the complementary weaknesses of pure semantic and pure keyword-based approaches by normalizing and combining scores from both methods.

For basic RAG implementations, see [Simple RAG Implementation](#2.1). For other advanced retrieval methods, see [Intelligent Reranking](#5.2) and [Hierarchical Indices](#5.3).

## Concept Overview

Fusion Retrieval implements a hybrid retrieval strategy that operates on two parallel indexes:

1. **Vector Index**: FAISS-based semantic similarity search using dense embeddings (OpenAI `text-embedding-ada-002` or `text-embedding-3-small`)
2. **BM25 Index**: Keyword-based probabilistic retrieval using token frequency and inverse document frequency

The technique normalizes scores from both retrievers to a common scale, then computes a weighted combination to produce final document rankings. This addresses the limitation that semantic search may miss exact keyword matches while keyword search may miss conceptually similar documents.

**Key Benefits:**
- Captures both conceptual similarity (vector) and exact keyword matches (BM25)
- Adjustable balance via weighting parameters
- Handles diverse query types (factual, conceptual, mixed)
- Mitigates individual method weaknesses

Sources: [all_rag_techniques/fusion_retrieval.ipynb:10-59](), [all_rag_techniques/fusion_retrieval_with_llamaindex.ipynb:10-54]()

## Architecture

### Fusion Retrieval Pipeline

```mermaid
graph TB
    Query["User Query"]
    
    subgraph "Document Processing"
        PDF["PDF Document"]
        Loader["PyPDFLoader / SimpleDirectoryReader"]
        Splitter["RecursiveCharacterTextSplitter / SentenceSplitter"]
        Cleaner["replace_t_with_space / TextCleaner"]
    end
    
    subgraph "Index Creation"
        Embeddings["OpenAIEmbeddings"]
        VectorStore["FAISS VectorStore"]
        Tokenizer["Tokenization (split on whitespace)"]
        BM25Index["BM25Okapi Index"]
    end
    
    subgraph "Parallel Retrieval"
        VectorSearch["Vector Similarity Search\nsimilarity_search_with_score()"]
        BM25Search["BM25 Keyword Search\nget_scores()"]
    end
    
    subgraph "Score Processing"
        VectorNorm["Vector Score Normalization\n1 - (score - min) / (max - min)"]
        BM25Norm["BM25 Score Normalization\n(score - min) / (max - min)"]
        Combine["Weighted Combination\nalpha * vector + (1-alpha) * bm25"]
        Rank["Sort by Combined Score"]
    end
    
    Results["Top-k Documents"]
    
    PDF --> Loader
    Loader --> Splitter
    Splitter --> Cleaner
    
    Cleaner --> Embeddings
    Cleaner --> Tokenizer
    
    Embeddings --> VectorStore
    Tokenizer --> BM25Index
    
    Query --> VectorSearch
    Query --> BM25Search
    
    VectorStore --> VectorSearch
    BM25Index --> BM25Search
    
    VectorSearch --> VectorNorm
    BM25Search --> BM25Norm
    
    VectorNorm --> Combine
    BM25Norm --> Combine
    
    Combine --> Rank
    Rank --> Results
```

Sources: [all_rag_techniques/fusion_retrieval.ipynb:176-316](), [all_rag_techniques/fusion_retrieval_with_llamaindex.ipynb:195-286]()

## LangChain Implementation

The custom LangChain implementation in `fusion_retrieval.ipynb` provides manual control over the fusion process through three core functions.

### Document Encoding

The `encode_pdf_and_get_split_documents()` function creates both the vector store and returns cleaned text chunks for BM25 indexing:

```
Function: encode_pdf_and_get_split_documents(path, chunk_size=1000, chunk_overlap=200)
Location: all_rag_techniques/fusion_retrieval.ipynb:176-204
Returns: (vectorstore, cleaned_texts)
```

**Process:**
1. Load PDF using `PyPDFLoader`
2. Split into chunks with `RecursiveCharacterTextSplitter` (1000 chars, 200 overlap)
3. Clean text via `replace_t_with_space()` helper function
4. Generate embeddings with `OpenAIEmbeddings()`
5. Create `FAISS.from_documents()` vector store

Sources: [all_rag_techniques/fusion_retrieval.ipynb:176-204]()

### BM25 Index Creation

The `create_bm25_index()` function builds a keyword search index:

```
Function: create_bm25_index(documents: List[Document])
Location: all_rag_techniques/fusion_retrieval.ipynb:236-252
Returns: BM25Okapi
```

**Implementation:**
- Tokenizes each document by splitting on whitespace: `doc.page_content.split()`
- Creates `BM25Okapi` index from tokenized documents
- BM25Okapi is from the `rank-bm25` library

Sources: [all_rag_techniques/fusion_retrieval.ipynb:236-252]()

### Fusion Retrieval Function

The core `fusion_retrieval()` function implements the hybrid retrieval algorithm:

```
Function: fusion_retrieval(vectorstore, bm25, query, k=5, alpha=0.5)
Location: all_rag_techniques/fusion_retrieval.ipynb:277-316
Returns: List[Document]
```

**Algorithm Steps:**

| Step | Operation | Details |
|------|-----------|---------|
| 1 | Retrieve all documents | `vectorstore.similarity_search("", k=vectorstore.index.ntotal)` |
| 2 | BM25 scoring | `bm25.get_scores(query.split())` |
| 3 | Vector scoring | `vectorstore.similarity_search_with_score(query, k=len(all_docs))` |
| 4 | Normalize vector scores | `1 - (scores - min) / (max - min + epsilon)` |
| 5 | Normalize BM25 scores | `(scores - min) / (max - min + epsilon)` |
| 6 | Combine scores | `alpha * vector_scores + (1 - alpha) * bm25_scores` |
| 7 | Rank and return | `np.argsort(combined_scores)[::-1][:k]` |

**Key Parameters:**
- `k`: Number of documents to return (default: 5)
- `alpha`: Weight for vector scores (default: 0.5). BM25 weight is `1 - alpha`
- `epsilon`: Small constant (1e-8) to prevent division by zero

**Score Normalization Details:**
- Vector scores are inverted (`1 - normalized`) because FAISS returns distances (lower is better)
- BM25 scores are normalized directly (higher is better)
- Both are scaled to [0, 1] range using min-max normalization

Sources: [all_rag_techniques/fusion_retrieval.ipynb:277-316]()

### Usage Example

```
# Create indexes
vectorstore, cleaned_texts = encode_pdf_and_get_split_documents(path)
bm25 = create_bm25_index(cleaned_texts)

# Query with fusion retrieval
query = "What are the impacts of climate change on the environment?"
top_docs = fusion_retrieval(vectorstore, bm25, query, k=5, alpha=0.5)
```

Sources: [all_rag_techniques/fusion_retrieval.ipynb:328-338]()

## LlamaIndex Implementation

LlamaIndex provides a built-in `QueryFusionRetriever` class that abstracts the fusion process with multiple scoring modes.

### Component Architecture

```mermaid
graph TB
    subgraph "Document Processing"
        Reader["SimpleDirectoryReader"]
        Pipeline["IngestionPipeline"]
        Splitter["SentenceSplitter"]
        Cleaner["TextCleaner"]
        VStore["FaissVectorStore"]
    end
    
    subgraph "Retriever Creation"
        Nodes["nodes"]
        VIndex["VectorStoreIndex"]
        VRetriever["vector_retriever\nas_retriever(similarity_top_k=2)"]
        BM25Ret["BM25Retriever\nfrom_defaults(nodes)"]
    end
    
    subgraph "QueryFusionRetriever"
        QFR["QueryFusionRetriever"]
        Weights["retriever_weights\n[0.6, 0.4]"]
        Mode["mode: dist_based_score"]
        NumQ["num_queries: 1"]
    end
    
    Query["Query"]
    Results["Fused Results"]
    
    Reader --> Pipeline
    Splitter --> Pipeline
    Cleaner --> Pipeline
    VStore --> Pipeline
    Pipeline --> Nodes
    
    Nodes --> VIndex
    Nodes --> BM25Ret
    VIndex --> VRetriever
    
    VRetriever --> QFR
    BM25Ret --> QFR
    Weights --> QFR
    Mode --> QFR
    NumQ --> QFR
    
    Query --> QFR
    QFR --> Results
```

Sources: [all_rag_techniques/fusion_retrieval_with_llamaindex.ipynb:195-286]()

### Ingestion Pipeline Setup

The LlamaIndex implementation uses an `IngestionPipeline` with custom transformations:

```
Pipeline Components:
- SentenceSplitter: Chunks documents into sentences
- TextCleaner: Custom TransformComponent that replaces '\t' and ' \n' with spaces
- FaissVectorStore: Vector storage backend
```

**TextCleaner Implementation:**
[all_rag_techniques/fusion_retrieval_with_llamaindex.ipynb:176-187]()

Sources: [all_rag_techniques/fusion_retrieval_with_llamaindex.ipynb:176-216]()

### Retriever Configuration

The `QueryFusionRetriever` combines multiple retrievers with configurable parameters:

```python
retriever = QueryFusionRetriever(
    retrievers=[vector_retriever, bm25_retriever],
    retriever_weights=[0.6, 0.4],
    num_queries=1,
    mode='dist_based_score',
    use_async=False
)
```

**Configuration Parameters:**

| Parameter | Type | Description | Values |
|-----------|------|-------------|--------|
| `retrievers` | List | List of retriever instances | `[vector_retriever, bm25_retriever]` |
| `retriever_weights` | List[float] | Weight for each retriever | `[0.6, 0.4]` - must sum to appropriate total |
| `num_queries` | int | Number of query variations to generate | `1` disables query expansion |
| `mode` | str | Score fusion algorithm | See Score Normalization Strategies below |
| `use_async` | bool | Enable async retrieval | `True/False` |

Sources: [all_rag_techniques/fusion_retrieval_with_llamaindex.ipynb:274-286]()

### BM25 Retriever Creation

```
Class: BM25Retriever
Method: from_defaults(nodes, similarity_top_k)
Location: all_rag_techniques/fusion_retrieval_with_llamaindex.ipynb:238-241
```

The `BM25Retriever` is created directly from the processed nodes without separate tokenization steps.

Sources: [all_rag_techniques/fusion_retrieval_with_llamaindex.ipynb:238-241]()

## Score Normalization Strategies

The LlamaIndex `QueryFusionRetriever` supports four score fusion modes, each with different normalization and combination strategies.

### Mode Comparison

| Mode | Normalization | Weighting | Use Case |
|------|---------------|-----------|----------|
| `reciprocal_rerank` | Reciprocal rank formula | No weighting | Not recommended for mixed retrievers |
| `relative_score` | Min-max based on actual min/max | Weighted by `retriever_weights` | Balanced approach |
| `dist_based_score` | Min-max based on mean ± 3*std | Weighted by `retriever_weights` | Handles outliers better |
| `simple` | None | None (takes max score) | Simple fallback |

### relative_score Mode

**Normalization Formula:**
```
min_score = min(all_scores)
max_score = max(all_scores)
normalized_score = (score - min_score) / (max_score - min_score)
```

**Combination:**
```
final_score = sum(weight_i * normalized_score_i for each retriever)
```

This mode scales all scores to [0, 1] based on the absolute minimum and maximum across all retrievers.

### dist_based_score Mode (Recommended)

**Normalization Formula:**
```
mean_score = mean(all_scores)
std_dev = std(all_scores)
min_score = mean_score - 3 * std_dev
max_score = mean_score + 3 * std_dev
normalized_score = (score - min_score) / (max_score - min_score)
```

**Combination:**
Same weighted sum as `relative_score`

This mode is more robust to outliers by using statistical bounds (3-sigma rule) instead of absolute min/max.

### reciprocal_rerank Mode

**Formula:**
```
reciprocal_rank_score = 1 / (rank + k)
```

**Limitation:** Does not normalize different score scales, making it unsuitable for heterogeneous retrievers like vector + BM25.

### simple Mode

Takes the maximum score for each document across all retrievers without normalization or weighting. Simplest but least sophisticated approach.

Sources: [all_rag_techniques/fusion_retrieval_with_llamaindex.ipynb:293-309]()

## Configuration Guidelines

### Choosing Alpha/Weights

The balance between vector and keyword search depends on query and document characteristics:

| Query Type | Recommended Vector Weight | Recommended BM25 Weight | Rationale |
|------------|---------------------------|-------------------------|-----------|
| Conceptual questions | 0.7-0.8 | 0.2-0.3 | Semantic similarity more important |
| Exact phrase matching | 0.2-0.3 | 0.7-0.8 | Keyword matching critical |
| Mixed/general queries | 0.5 | 0.5 | Balanced approach (default) |
| Technical terminology | 0.4 | 0.6 | Precise terms matter |

**LangChain:** Use `alpha` parameter (default: 0.5)
**LlamaIndex:** Use `retriever_weights` list (e.g., `[0.6, 0.4]`)

### Choosing Normalization Mode

**For LlamaIndex `QueryFusionRetriever`:**

- **`dist_based_score`** (recommended): Best for production use with mixed retrievers. Handles score outliers gracefully.
- **`relative_score`**: Good alternative if score distributions are well-behaved (no extreme outliers).
- **`simple`**: Use only for debugging or when score magnitudes are comparable.
- **`reciprocal_rerank`**: Avoid for vector + BM25 fusion due to incompatible score scales.

### Chunk Size Considerations

Fusion retrieval performance depends on chunk size selection (see [Chunk Size Optimization](#2.2)):

- **Smaller chunks (200-500 chars)**: Better for precise BM25 matching, may fragment semantic context
- **Larger chunks (1000-1500 chars)**: Better semantic coherence, may dilute keyword signals
- **Recommended**: 1000 chars with 200 overlap (LangChain default) or 200 tokens (LlamaIndex default)

Sources: [all_rag_techniques/fusion_retrieval.ipynb:176-204](), [all_rag_techniques/fusion_retrieval_with_llamaindex.ipynb:195-216]()

## Implementation Comparison

### LangChain vs LlamaIndex

| Aspect | LangChain Implementation | LlamaIndex Implementation |
|--------|--------------------------|---------------------------|
| **Fusion Function** | Custom `fusion_retrieval()` | Built-in `QueryFusionRetriever` |
| **Score Normalization** | Single method (min-max) | Four modes (reciprocal, relative, dist_based, simple) |
| **Control Level** | Full manual control | Higher-level abstraction |
| **Weighting** | Single `alpha` parameter | Per-retriever weights list |
| **Query Expansion** | Not supported | Supported via `num_queries` |
| **Async Support** | Not built-in | Via `use_async` parameter |
| **Code Complexity** | More code, explicit steps | Less code, declarative |
| **Flexibility** | Easy to customize algorithm | Limited to provided modes |

### Code Entity Mapping

```mermaid
graph LR
    subgraph "LangChain Entities"
        LC_Func["fusion_retrieval()"]
        LC_BM25["create_bm25_index()"]
        LC_Encode["encode_pdf_and_get_split_documents()"]
        LC_FAISS["FAISS.from_documents()"]
        LC_BM25Lib["BM25Okapi"]
    end
    
    subgraph "LlamaIndex Entities"
        LI_QFR["QueryFusionRetriever"]
        LI_BM25["BM25Retriever.from_defaults()"]
        LI_Pipeline["IngestionPipeline"]
        LI_VSI["VectorStoreIndex"]
        LI_FVS["FaissVectorStore"]
    end
    
    subgraph "Shared Concepts"
        Concept_Fusion["Fusion Retrieval"]
        Concept_BM25["BM25 Keyword Search"]
        Concept_Vector["Vector Similarity"]
        Concept_Norm["Score Normalization"]
    end
    
    LC_Func --> Concept_Fusion
    LI_QFR --> Concept_Fusion
    
    LC_BM25 --> Concept_BM25
    LI_BM25 --> Concept_BM25
    LC_BM25Lib --> Concept_BM25
    
    LC_Encode --> Concept_Vector
    LI_Pipeline --> Concept_Vector
    LC_FAISS --> Concept_Vector
    LI_VSI --> Concept_Vector
    
    LC_Func --> Concept_Norm
    LI_QFR --> Concept_Norm
```

Sources: [all_rag_techniques/fusion_retrieval.ipynb:236-316](), [all_rag_techniques/fusion_retrieval_with_llamaindex.ipynb:238-286]()

## Usage Patterns

### Basic LangChain Usage

```python
# 1. Create indexes
vectorstore, cleaned_texts = encode_pdf_and_get_split_documents("data/document.pdf")
bm25 = create_bm25_index(cleaned_texts)

# 2. Perform fusion retrieval
query = "What are the impacts of climate change on the environment?"
top_docs = fusion_retrieval(
    vectorstore=vectorstore,
    bm25=bm25,
    query=query,
    k=5,
    alpha=0.5
)

# 3. Extract content
docs_content = [doc.page_content for doc in top_docs]
```

Sources: [all_rag_techniques/fusion_retrieval.ipynb:328-338]()

### Basic LlamaIndex Usage

```python
# 1. Create pipeline and generate nodes
pipeline = IngestionPipeline(
    transformations=[SentenceSplitter(), TextCleaner()],
    vector_store=vector_store,
    documents=documents
)
nodes = pipeline.run()

# 2. Create individual retrievers
bm25_retriever = BM25Retriever.from_defaults(nodes=nodes, similarity_top_k=2)
vector_retriever = VectorStoreIndex(nodes).as_retriever(similarity_top_k=2)

# 3. Create fusion retriever
retriever = QueryFusionRetriever(
    retrievers=[vector_retriever, bm25_retriever],
    retriever_weights=[0.6, 0.4],
    num_queries=1,
    mode='dist_based_score'
)

# 4. Retrieve
response = retriever.retrieve(query)
```

Sources: [all_rag_techniques/fusion_retrieval_with_llamaindex.ipynb:195-328]()

### Advanced: Query Expansion with LlamaIndex

Enable automatic query variation generation by setting `num_queries > 1`:

```python
retriever = QueryFusionRetriever(
    retrievers=[vector_retriever, bm25_retriever],
    retriever_weights=[0.6, 0.4],
    num_queries=3,  # Generate 3 query variations
    mode='dist_based_score'
)
```

This generates multiple query formulations and retrieves documents for each, then fuses all results.

Sources: [all_rag_techniques/fusion_retrieval_with_llamaindex.ipynb:293-296]()

## Performance Considerations

### Computational Cost

**LangChain Implementation:**
- Retrieves all documents from vector store: `O(n)` where n = total documents
- BM25 scoring: `O(n * m)` where m = query length
- Sorting: `O(n log n)`
- **Total**: Suitable for collections up to ~10,000 documents

**LlamaIndex Implementation:**
- Only retrieves top-k from each retriever: `O(k log n)`
- Fusion of limited results: `O(k)`
- **Total**: More efficient for large collections

### Memory Requirements

Both implementations load the entire BM25 index into memory. For large document collections:
- BM25 index size: ~10-20 bytes per token
- Vector store (FAISS): ~4-8 bytes per dimension per document
- Example: 10,000 documents × 1000 tokens × 15 bytes ≈ 150 MB for BM25

### Optimization Recommendations

1. **Pre-compute indexes**: Create and persist both FAISS and BM25 indexes rather than rebuilding on each run
2. **Batch queries**: Process multiple queries together to amortize index loading costs
3. **Limit top-k**: Set `similarity_top_k` appropriately (2-10 typically sufficient)
4. **Use LlamaIndex for scale**: Prefer `QueryFusionRetriever` for collections > 10,000 documents

Sources: [all_rag_techniques/fusion_retrieval.ipynb:277-316](), [all_rag_techniques/fusion_retrieval_with_llamaindex.ipynb:274-286]()

## Integration with RAG Pipeline

Fusion Retrieval integrates into the standard RAG pipeline at the retrieval stage:

```mermaid
graph LR
    Query["Query"]
    
    subgraph "Retrieval Stage"
        Fusion["Fusion Retrieval\nfusion_retrieval() or QueryFusionRetriever"]
        Vector["Vector Search"]
        BM25["BM25 Search"]
        Normalize["Score Normalization"]
        Combine["Weighted Combination"]
    end
    
    Context["Retrieved Context"]
    
    subgraph "Generation Stage"
        Prompt["Prompt Template"]
        LLM["LLM (GPT-4o)"]
    end
    
    Response["Generated Response"]
    
    Query --> Fusion
    Fusion --> Vector
    Fusion --> BM25
    Vector --> Normalize
    BM25 --> Normalize
    Normalize --> Combine
    Combine --> Context
    
    Context --> Prompt
    Query --> Prompt
    Prompt --> LLM
    LLM --> Response
```

**Compatible Techniques:**
- Can be combined with [Intelligent Reranking](#5.2) by applying reranking after fusion
- Works with [Contextual Compression](#4.4) to compress fused results before generation
- Compatible with [Query Transformations](#3.1) as a pre-processing step

Sources: [all_rag_techniques/fusion_retrieval.ipynb:1-348](), [all_rag_techniques/fusion_retrieval_with_llamaindex.ipynb:1-356]()

## Limitations and Considerations

### Tokenization Simplicity

Both implementations use basic whitespace tokenization for BM25:
- **LangChain**: `doc.page_content.split()` [all_rag_techniques/fusion_retrieval.ipynb:251]()
- **LlamaIndex**: Built-in tokenization in `BM25Retriever`

For improved BM25 performance, consider:
- Language-specific tokenizers (spaCy, NLTK)
- Stemming/lemmatization
- Stop word removal

### Score Scale Heterogeneity

Vector and BM25 scores have fundamentally different scales and meanings:
- **Vector scores**: Euclidean/cosine distances (FAISS returns L2 distances)
- **BM25 scores**: Probabilistic relevance scores

Normalization is critical but cannot fully resolve semantic differences between score types.

### Language and Domain Specificity

- BM25 performs poorly on non-English text without language-specific tokenization
- Technical domains with specialized terminology benefit more from keyword search (higher BM25 weight)
- Conversational queries benefit more from semantic search (higher vector weight)

### Parameter Sensitivity

Performance is sensitive to:
- `alpha` / `retriever_weights` selection
- Chunk size and overlap
- BM25 parameters (k1, b) - not exposed in current implementations but available in `BM25Okapi`

Recommend A/B testing or evaluation on representative queries (see [DeepEval Framework](#10.1)).

Sources: [all_rag_techniques/fusion_retrieval.ipynb:1-348](), [all_rag_techniques/fusion_retrieval_with_llamaindex.ipynb:1-356]()

---

# Page: Intelligent Reranking

# Intelligent Reranking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_rag_techniques/graph_rag.ipynb](all_rag_techniques/graph_rag.ipynb)
- [all_rag_techniques/raptor.ipynb](all_rag_techniques/raptor.ipynb)
- [all_rag_techniques/reranking.ipynb](all_rag_techniques/reranking.ipynb)

</details>



This document covers intelligent reranking techniques that improve relevance ranking of retrieved documents in RAG systems. The content focuses on two primary approaches: LLM-based reranking and Cross-Encoder reranking, their implementation patterns, and integration with retrieval chains.

For information about other advanced retrieval strategies, see [Fusion Retrieval](#5.1), [Hierarchical Indices](#5.3), and [Adaptive Retrieval](#5.4).

## Purpose and Motivation

Initial retrieval methods using `vectorstore.similarity_search()` rely on cosine similarity between embeddings, which may miss nuanced relevance factors requiring deeper context understanding. Reranking introduces a secondary evaluation phase using either LLM-based scoring or specialized Cross-Encoder models to refine document ranking before generation.

**System Architecture: Reranking Pipeline**

```mermaid
graph TD
    Query[query: str] --> VectorStore["vectorstore.similarity_search(query, k=10-30)"]
    VectorStore --> InitialDocs["List[Document]"]
    
    InitialDocs --> RerankChoice{Reranking Method}
    
    RerankChoice -->|LLM Method| RerankDocs["rerank_documents()"]
    RerankChoice -->|Cross-Encoder| CERetriever["CrossEncoderRetriever"]
    
    RerankDocs --> PromptTemplate["PromptTemplate + ChatOpenAI"]
    PromptTemplate --> StructuredOutput["llm.with_structured_output(RatingScore)"]
    StructuredOutput --> LLMScores["relevance_score: float"]
    
    CERetriever --> CrossEncoder["CrossEncoder.predict(pairs)"]
    CrossEncoder --> CEScores["numpy.ndarray[scores]"]
    
    LLMScores --> SortAndSelect["sorted(scored_docs, key=score)[:top_n]"]
    CEScores --> SortAndSelect
    
    SortAndSelect --> RerankedDocs["List[Document] (reranked)"]
    RerankedDocs --> RetrievalQA["RetrievalQA.from_chain_type()"]
```

Sources: [all_rag_techniques/reranking.ipynb:14-56](), [all_rag_techniques/reranking.ipynb:212-235](), [all_rag_techniques/reranking.ipynb:443-469]()
</thinking>

## LLM-Based Reranking

### Implementation: rerank_documents Function

The `rerank_documents()` function implements prompt-based relevance scoring using structured output:

**LLM Reranking Process Flow**

```mermaid
graph TD
    Input["query: str, docs: List[Document], top_n: int"] --> PromptTemplate["PromptTemplate(input_variables=['query', 'doc'])"]
    PromptTemplate --> PromptText["Template: 'Rate relevance 1-10...'"]
    
    PromptText --> LLMChain["prompt_template | llm.with_structured_output(RatingScore)"]
    
    LLMChain --> ForLoop["for doc in docs:"]
    ForLoop --> InvokeChain["llm_chain.invoke({'query': query, 'doc': doc.page_content})"]
    InvokeChain --> ParseScore["RatingScore.relevance_score: float"]
    
    ParseScore --> ScoredDocs["scored_docs: List[(Document, float)]"]
    ScoredDocs --> Sort["sorted(scored_docs, key=lambda x: x[1], reverse=True)"]
    Sort --> Return["return [doc for doc, _ in scored_docs[:top_n]]"]
    
    subgraph "RatingScore BaseModel"
        RelevanceScore["relevance_score: float = Field(...)"]
    end
```

| Component | Type | Location |
|-----------|------|----------|
| `RatingScore` | BaseModel | [all_rag_techniques/reranking.ipynb:209-210]() |
| `rerank_documents()` | Function | [all_rag_techniques/reranking.ipynb:212-235]() |
| Prompt Template | PromptTemplate | [all_rag_techniques/reranking.ipynb:213-218]() |
| LLM | ChatOpenAI | gpt-4o, temperature=0 |

The function uses `llm.with_structured_output(RatingScore)` to ensure consistent float extraction from LLM responses, with error handling defaulting to score=0 on parsing failures.

Sources: [all_rag_techniques/reranking.ipynb:209-235]()

### CustomRetriever Class

`CustomRetriever` integrates LLM-based reranking into LangChain's `BaseRetriever` interface:

```mermaid
graph TD
    ClassDef["CustomRetriever(BaseRetriever, BaseModel)"] --> Fields["vectorstore: Any = Field(...)"]
    
    Fields --> GetDocs["get_relevant_documents(query: str, num_docs=2)"]
    
    GetDocs --> InitialSearch["initial_docs = vectorstore.similarity_search(query, k=30)"]
    InitialSearch --> Rerank["rerank_documents(query, initial_docs, top_n=num_docs)"]
    Rerank --> ReturnDocs["return List[Document]"]
    
    subgraph "Config"
        ArbitraryTypes["arbitrary_types_allowed = True"]
    end
```

The retriever performs over-fetching with `k=30` initial documents, then applies LLM reranking to select the most relevant `num_docs` documents.

Sources: [all_rag_techniques/reranking.ipynb:284-297]()
</old_str>
<new_str>
## LLM-Based Reranking

### Implementation: rerank_documents Function

The `rerank_documents()` function implements prompt-based relevance scoring using structured output:

**LLM Reranking Process Flow**

```mermaid
graph TD
    Input["query: str, docs: List[Document], top_n: int"] --> PromptTemplate["PromptTemplate(input_variables=['query', 'doc'])"]
    PromptTemplate --> PromptText["Template: 'Rate relevance 1-10...'"]
    
    PromptText --> LLMChain["prompt_template | llm.with_structured_output(RatingScore)"]
    
    LLMChain --> ForLoop["for doc in docs:"]
    ForLoop --> InvokeChain["llm_chain.invoke({'query': query, 'doc': doc.page_content})"]
    InvokeChain --> ParseScore["RatingScore.relevance_score: float"]
    
    ParseScore --> ScoredDocs["scored_docs: List[(Document, float)]"]
    ScoredDocs --> Sort["sorted(scored_docs, key=lambda x: x[1], reverse=True)"]
    Sort --> Return["return [doc for doc, _ in scored_docs[:top_n]]"]
    
    subgraph "RatingScore BaseModel"
        RelevanceScore["relevance_score: float = Field(...)"]
    end
```

| Component | Type | Location |
|-----------|------|----------|
| `RatingScore` | BaseModel | [all_rag_techniques/reranking.ipynb:209-210]() |
| `rerank_documents()` | Function | [all_rag_techniques/reranking.ipynb:212-235]() |
| Prompt Template | PromptTemplate | [all_rag_techniques/reranking.ipynb:213-218]() |
| LLM | ChatOpenAI | gpt-4o, temperature=0 |

The function uses `llm.with_structured_output(RatingScore)` to ensure consistent float extraction from LLM responses, with error handling defaulting to score=0 on parsing failures.

Sources: [all_rag_techniques/reranking.ipynb:209-235]()

### CustomRetriever Class

`CustomRetriever` integrates LLM-based reranking into LangChain's `BaseRetriever` interface:

```mermaid
graph TD
    ClassDef["CustomRetriever(BaseRetriever, BaseModel)"] --> Fields["vectorstore: Any = Field(...)"]
    
    Fields --> GetDocs["get_relevant_documents(query: str, num_docs=2)"]
    
    GetDocs --> InitialSearch["initial_docs = vectorstore.similarity_search(query, k=30)"]
    InitialSearch --> Rerank["rerank_documents(query, initial_docs, top_n=num_docs)"]
    Rerank --> ReturnDocs["return List[Document]"]
    
    subgraph "Config"
        ArbitraryTypes["arbitrary_types_allowed = True"]
    end
```

The retriever performs over-fetching with `k=30` initial documents, then applies LLM reranking to select the most relevant `num_docs` documents.

Sources: [all_rag_techniques/reranking.ipynb:284-297]()

## LLM-Based Reranking

LLM-based reranking leverages large language models to evaluate document relevance through natural language prompts. This approach provides interpretable scoring and can capture complex relevance relationships that embedding-based similarity might miss.

### Core Implementation

The `rerank_documents()` function implements the LLM-based approach:

```mermaid
graph TD
    QueryDocs["Query + Documents"] --> PromptTemplate["PromptTemplate"]
    PromptTemplate --> LLMChain["ChatOpenAI + structured_output"]
    LLMChain --> RatingScore["RatingScore.relevance_score"]
    RatingScore --> ScoredPairs["(Document, Score) pairs"]
    ScoredPairs --> Sorting["sorted(key=score, reverse=True)"]
    Sorting --> TopK["Return top_n documents"]
    
    subgraph "RatingScore BaseModel"
        RelevanceField["relevance_score: float"]
    end
```

The implementation uses structured output with the `RatingScore` BaseModel to ensure consistent score extraction from LLM responses. The scoring prompt specifically instructs the model to consider context and intent rather than just keyword matches.

Sources: [all_rag_techniques/reranking.ipynb:216-243]()

### Custom Retriever Integration

The `CustomRetriever` class integrates LLM-based reranking into LangChain's retrieval framework:

| Component | Type | Purpose |
|-----------|------|---------|
| `vectorstore` | Any | Initial vector-based retrieval |
| `get_relevant_documents()` | Method | Main retrieval interface |
| `num_docs` | Parameter | Number of documents to return |

The retriever performs initial retrieval with `k=30` documents, then applies reranking to select the most relevant subset.

Sources: [all_rag_techniques/reranking.ipynb:290-304]()

## Cross-Encoder Reranking

Cross-Encoder models process query-document pairs jointly using specialized architectures trained for relevance assessment, providing more accurate scoring than separate embedding comparisons.

### CrossEncoderRetriever Class Implementation

**Cross-Encoder Retrieval Pipeline**

```mermaid
graph TD
    ClassDef["CrossEncoderRetriever(BaseRetriever, BaseModel)"] --> Fields
    
    subgraph Fields ["Class Fields"]
        VectorStore["vectorstore: Any"]
        CrossEnc["cross_encoder: Any"]
        InitialK["k: int = 5"]
        RerankK["rerank_top_k: int = 3"]
    end
    
    Fields --> GetDocs["get_relevant_documents(query: str)"]
    
    GetDocs --> InitialRetr["initial_docs = vectorstore.similarity_search(query, k=self.k)"]
    InitialRetr --> PairCreation["pairs = [[query, doc.page_content] for doc in initial_docs]"]
    PairCreation --> Predict["scores = cross_encoder.predict(pairs)"]
    Predict --> Zip["scored_docs = zip(initial_docs, scores)"]
    Zip --> Sort["sorted(scored_docs, key=lambda x: x[1], reverse=True)"]
    Sort --> Select["return [doc for doc, _ in scored_docs[:self.rerank_top_k]]"]
    
    subgraph Config
        ArbitraryTypes["arbitrary_types_allowed = True"]
    end
```

| Component | Type | Description |
|-----------|------|-------------|
| `CrossEncoderRetriever` | Class | [all_rag_techniques/reranking.ipynb:443-469]() |
| `get_relevant_documents()` | Method | Main retrieval interface |
| `cross_encoder.predict()` | Method | Returns numpy array of relevance scores |
| `ms-marco-MiniLM-L-6-v2` | Model | Pre-trained cross-encoder from sentence-transformers |

Sources: [all_rag_techniques/reranking.ipynb:441-469]()

### Model Initialization

The `CrossEncoder` from `sentence_transformers` library is initialized with a pre-trained model:

```python
cross_encoder = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')
```

This model is trained specifically on MS MARCO passage ranking dataset for query-document relevance scoring. The `predict()` method accepts `List[List[str]]` pairs and returns relevance scores as a numpy array.

Sources: [all_rag_techniques/reranking.ipynb:441]()

## Comparative Analysis: Methods and Trade-offs

**Method Comparison Matrix**

| Aspect | LLM-Based (`rerank_documents`) | Cross-Encoder (`CrossEncoderRetriever`) |
|--------|--------------------------------|------------------------------------------|
| Scoring Mechanism | Prompt-based with structured output | Direct pair classification |
| Model | ChatOpenAI (gpt-4o) | CrossEncoder('ms-marco-MiniLM-L-6-v2') |
| Latency | Higher (sequential LLM calls) | Lower (batch prediction) |
| Interpretability | High (natural language scores) | Low (numeric scores only) |
| Customization | Flexible via prompt engineering | Fixed by model training |
| Cost | API calls per document | One-time model download |
| Implementation | [all_rag_techniques/reranking.ipynb:212-235]() | [all_rag_techniques/reranking.ipynb:443-469]() |

Sources: [all_rag_techniques/reranking.ipynb:37-49]()

## Empirical Demonstration: compare_rag_techniques

The `compare_rag_techniques()` function demonstrates reranking effectiveness on a test corpus:

**Test Setup**

```python
chunks = [
    "The capital of France is great.",
    "The capital of France is huge.",
    "The capital of France is beautiful.",
    "...Paris...Eiffel Tower...capital...",
    "...trip to Paris, France...capital city."
]
```

**Results Comparison**

| Method | Query: "what is the capital of france?" | Retrieved Documents |
|--------|------------------------------------------|---------------------|
| Baseline | `vectorstore.similarity_search(query, k=2)` | "The capital of France is great/beautiful" |
| Reranked | `CustomRetriever.get_relevant_documents(query)` | Documents mentioning "Paris" explicitly |

The reranking process correctly identifies documents containing the actual answer ("Paris") over documents with higher surface-level keyword overlap ("capital of France").

Sources: [all_rag_techniques/reranking.ipynb:374-408]()

## Integration with RetrievalQA Chain

Both retriever implementations inherit from `BaseRetriever`, enabling direct integration with `RetrievalQA`:

**Integration Architecture**

```mermaid
graph TD
    Query["query: str"] --> QAChain["RetrievalQA.from_chain_type()"]
    
    QAChain --> ChainConfig
    subgraph ChainConfig ["Chain Configuration"]
        LLM["llm: ChatOpenAI"]
        ChainType["chain_type: 'stuff'"]
        Retriever["retriever: BaseRetriever"]
        ReturnSources["return_source_documents: True"]
    end
    
    Retriever --> RetrieverChoice{Retriever Type}
    
    RetrieverChoice -->|Option 1| CustomRet["CustomRetriever(vectorstore=vectorstore)"]
    RetrieverChoice -->|Option 2| CrossEncRet["CrossEncoderRetriever(vectorstore, cross_encoder, k, rerank_top_k)"]
    
    CustomRet --> GetDocs["get_relevant_documents(query)"]
    CrossEncRet --> GetDocs
    
    GetDocs --> Docs["List[Document]"]
    Docs --> StuffChain["LLM generation with stuffed context"]
    StuffChain --> Result["{'result': str, 'source_documents': List[Document]}"]
```

**Usage Example**

```python
# Option 1: LLM-based reranking
custom_retriever = CustomRetriever(vectorstore=vectorstore)
qa_chain = RetrievalQA.from_chain_type(
    llm=ChatOpenAI(temperature=0, model_name="gpt-4o"),
    chain_type="stuff",
    retriever=custom_retriever,
    return_source_documents=True
)

# Option 2: Cross-encoder reranking  
cross_encoder_retriever = CrossEncoderRetriever(
    vectorstore=vectorstore,
    cross_encoder=cross_encoder,
    k=10,
    rerank_top_k=5
)
qa_chain = RetrievalQA.from_chain_type(
    llm=ChatOpenAI(temperature=0, model_name="gpt-4o"),
    chain_type="stuff",
    retriever=cross_encoder_retriever,
    return_source_documents=True
)
```

The `BaseRetriever` interface enables transparent swapping between reranking methods without modifying downstream pipeline code.

Sources: [all_rag_techniques/reranking.ipynb:296-308](), [all_rag_techniques/reranking.ipynb:487-503]()

## Key Benefits and Trade-offs

### LLM-Based Reranking
- **Advantages**: Interpretable scoring, contextual understanding, flexible prompt engineering
- **Trade-offs**: Higher latency, API costs, potential for inconsistent scoring

### Cross-Encoder Reranking  
- **Advantages**: Fast inference, consistent scoring, specialized training for relevance
- **Trade-offs**: Fixed model capabilities, less interpretability, requires model downloads

Both approaches significantly improve relevance over basic vector similarity, with the choice depending on specific requirements for speed, cost, and interpretability.

Sources: [all_rag_techniques/reranking.ipynb:44-55]()

---

# Page: Hierarchical Indices

# Hierarchical Indices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_rag_techniques/hierarchical_indices.ipynb](all_rag_techniques/hierarchical_indices.ipynb)

</details>



## Purpose and Scope

This document details the Hierarchical Indices approach to retrieval in RAG systems. Hierarchical Indices enable more efficient and context-aware document retrieval by organizing information into a multi-level structure. This approach is particularly valuable for large document collections where traditional flat retrieval methods may miss important context or struggle with efficiency.

## Overview

Hierarchical Indices implement a two-tier search system for document retrieval that utilizes both document-level summaries and detailed chunks. This architecture enables the system to first identify relevant document sections through their summaries, then drill down to specific details within only those sections, providing better context preservation and retrieval efficiency.

```mermaid
flowchart TD
    subgraph "Hierarchical Index Structure"
        Q["Query"]
        S["Summary Level Index"]
        D["Detail Level Index"]
        
        Q --> S
        S --> |"Relevant Document Sections"| D
        D --> |"Detailed Chunks"| R["Response"]
    end
```

Sources: [all_rag_techniques/hierarchical_indices.ipynb:7-17]()

## Key Components and Architecture

The Hierarchical Indices approach consists of several core components that work together to create and utilize the multi-level index structure.

### Code Entity Architecture Diagram

```mermaid
flowchart TD
    subgraph "Document Processing Pipeline"
        PyPDFLoader --> |"loader.load()"| docs["List[Document]"]
        docs --> |"summarize_doc()"| summaries["List[Document] with summary=True"]
        docs --> |"RecursiveCharacterTextSplitter"| chunks["List[Document] with chunk_id"]
    end

    subgraph "LLM and Embedding Services"
        ChatOpenAI["ChatOpenAI(model='gpt-4o-mini')"] --> |"load_summarize_chain()"| summary_chain
        summary_chain --> |"ainvoke()"| summary_output
        OpenAIEmbeddings --> |"embed_documents()"| embeddings_vector
    end

    subgraph "Vector Store Creation"
        summaries --> |"FAISS.from_documents()"| summary_vectorstore["FAISS summary_vectorstore"]
        chunks --> |"FAISS.from_documents()"| detailed_vectorstore["FAISS detailed_vectorstore"]
        embeddings_vector --> summary_vectorstore
        embeddings_vector --> detailed_vectorstore
    end

    subgraph "Hierarchical Retrieval Function"
        query_input["query"] --> |"similarity_search(k=k_summaries)"| summary_vectorstore
        summary_vectorstore --> |"top_summaries"| page_filter["lambda metadata: metadata['page'] == page_number"]
        page_filter --> |"similarity_search(filter=page_filter)"| detailed_vectorstore
        detailed_vectorstore --> relevant_chunks["List[Document] relevant_chunks"]
    end
```

### System Component Overview

| Component | Code Entity | Purpose |
|-----------|-------------|---------|
| Document Loader | `PyPDFLoader` | Loads PDF documents into Document objects |
| Text Splitter | `RecursiveCharacterTextSplitter` | Chunks documents with configurable size and overlap |
| Summarization LLM | `ChatOpenAI(model="gpt-4o-mini")` | Generates document-level summaries |
| Summary Chain | `load_summarize_chain(chain_type="map_reduce")` | Orchestrates document summarization |
| Embeddings | `OpenAIEmbeddings` | Converts text to vector representations |
| Vector Stores | `FAISS` | Stores and searches embedded vectors |
| Rate Limiting | `retry_with_exponential_backoff()` | Handles API rate limits with backoff |

Sources: [all_rag_techniques/hierarchical_indices.ipynb:205-306]()

### Document Preprocessing and Encoding

The `encode_pdf_hierarchical()` function implements the preprocessing pipeline:

1. **Document Loading**: Uses `PyPDFLoader` to load PDF documents into a list of `Document` objects, typically split by page
2. **Asynchronous Summarization**: Each document is processed through `summarize_doc()` which uses a `ChatOpenAI(model="gpt-4o-mini")` instance with `load_summarize_chain(chain_type="map_reduce")`
3. **Detailed Chunking**: Original documents are processed through `RecursiveCharacterTextSplitter` with configurable `chunk_size` and `chunk_overlap` parameters
4. **Vector Store Creation**: Two separate `FAISS` vector stores are created using `OpenAIEmbeddings`:
   - Summary vector store: Contains document summaries with `metadata["summary"] = True`
   - Detailed vector store: Contains text chunks with `metadata["chunk_id"]` and `metadata["page"]` 

The implementation uses `asyncio.gather()` for concurrent processing and `retry_with_exponential_backoff()` for API rate limit handling. Documents are processed in batches (`batch_size = 5`) with sleep intervals between batches.

Sources: [all_rag_techniques/hierarchical_indices.ipynb:205-306]()

### Hierarchical Retrieval Process

The `retrieve_hierarchical()` function implements the two-tier search process:

1. **Summary-Level Search**: Calls `summary_vectorstore.similarity_search(query, k=k_summaries)` to retrieve top relevant document summaries
2. **Page-Filtered Detail Search**: For each summary, extracts `page_number = summary.metadata["page"]` and creates a filter function `lambda metadata: metadata["page"] == page_number`
3. **Detail-Level Retrieval**: Calls `detailed_vectorstore.similarity_search(query, k=k_chunks, filter=page_filter)` for each relevant page
4. **Result Aggregation**: Extends `relevant_chunks` list with retrieved chunks from all relevant pages

This approach ensures that detailed information is retrieved only from document sections identified as relevant at the summary level.

### Hierarchical Retrieval Sequence Diagram

```mermaid
sequenceDiagram
    participant User
    participant retrieve_hierarchical as "retrieve_hierarchical()"
    participant summary_vectorstore as "FAISS summary_vectorstore"
    participant detailed_vectorstore as "FAISS detailed_vectorstore"
    
    User->>retrieve_hierarchical: "query, k_summaries=3, k_chunks=5"
    retrieve_hierarchical->>summary_vectorstore: "similarity_search(query, k=k_summaries)"
    summary_vectorstore-->>retrieve_hierarchical: "top_summaries: List[Document]"
    
    loop "For each summary in top_summaries"
        Note over retrieve_hierarchical: "page_number = summary.metadata['page']"
        Note over retrieve_hierarchical: "page_filter = lambda metadata: metadata['page'] == page_number"
        retrieve_hierarchical->>detailed_vectorstore: "similarity_search(query, k=k_chunks, filter=page_filter)"
        detailed_vectorstore-->>retrieve_hierarchical: "page_chunks: List[Document]"
        Note over retrieve_hierarchical: "relevant_chunks.extend(page_chunks)"
    end
    
    retrieve_hierarchical-->>User: "relevant_chunks: List[Document]"
```

Sources: [all_rag_techniques/hierarchical_indices.ipynb:345-376]()

## Implementation Details

The implementation consists of two main functions that handle the creation and utilization of hierarchical indices.

### `encode_pdf_hierarchical` Function Implementation

This function creates the hierarchical index structure with detailed error handling and rate limiting:

```mermaid
flowchart TD
    subgraph "Function Signature"
        func["encode_pdf_hierarchical(path, chunk_size=1000, chunk_overlap=200, is_string=False)"]
    end
    
    subgraph "Document Loading Phase"
        path_input["path"] --> PyPDFLoader_load["PyPDFLoader(path).load()"]
        is_string_check{"is_string?"} --> |"True"| RecursiveCharacterTextSplitter_create["RecursiveCharacterTextSplitter.create_documents([path])"]
        is_string_check --> |"False"| PyPDFLoader_load
        PyPDFLoader_load --> documents["documents: List[Document]"]
        RecursiveCharacterTextSplitter_create --> documents
    end
    
    subgraph "Summarization Phase"
        documents --> ChatOpenAI_init["ChatOpenAI(model='gpt-4o-mini', max_tokens=4000)"]
        ChatOpenAI_init --> load_summarize_chain["load_summarize_chain(summary_llm, chain_type='map_reduce')"]
        load_summarize_chain --> batch_processing["Process in batches (batch_size=5)"]
        batch_processing --> summarize_doc_async["summarize_doc(doc) with retry_with_exponential_backoff()"]
        summarize_doc_async --> summaries["summaries: List[Document] with metadata['summary']=True"]
    end
    
    subgraph "Chunking Phase"
        documents --> RecursiveCharacterTextSplitter_split["RecursiveCharacterTextSplitter.split_documents()"]
        RecursiveCharacterTextSplitter_split --> metadata_update["Update metadata with chunk_id and page"]
        metadata_update --> detailed_chunks["detailed_chunks: List[Document]"]
    end
    
    subgraph "Vector Store Creation"
        summaries --> OpenAIEmbeddings_summary["OpenAIEmbeddings()"]
        detailed_chunks --> OpenAIEmbeddings_detailed["OpenAIEmbeddings()"]
        OpenAIEmbeddings_summary --> FAISS_from_documents_summary["FAISS.from_documents(summaries, embeddings)"]
        OpenAIEmbeddings_detailed --> FAISS_from_documents_detailed["FAISS.from_documents(detailed_chunks, embeddings)"]
        FAISS_from_documents_summary --> summary_vectorstore["summary_vectorstore: FAISS"]
        FAISS_from_documents_detailed --> detailed_vectorstore["detailed_vectorstore: FAISS"]
    end
```

### Function Parameters and Return Values

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `path` | `str` | Required | Path to PDF file or string content |
| `chunk_size` | `int` | `1000` | Size of text chunks for detailed processing |
| `chunk_overlap` | `int` | `200` | Overlap between consecutive chunks |
| `is_string` | `bool` | `False` | Whether input is a string rather than file path |

**Returns**: `Tuple[FAISS, FAISS]` - summary_vectorstore and detailed_vectorstore

Sources: [all_rag_techniques/hierarchical_indices.ipynb:205-306]()

### `retrieve_hierarchical` Function Implementation

This function implements the two-tier search process with precise filtering logic:

```mermaid
flowchart TD
    subgraph "Function Signature"
        func["retrieve_hierarchical(query, summary_vectorstore, detailed_vectorstore, k_summaries=3, k_chunks=5)"]
    end
    
    subgraph "Tier 1: Summary Search"
        query_input["query: str"] --> similarity_search_summaries["summary_vectorstore.similarity_search(query, k=k_summaries)"]
        similarity_search_summaries --> top_summaries["top_summaries: List[Document]"]
    end
    
    subgraph "Tier 2: Detailed Search Loop"
        top_summaries --> for_loop_start{"for summary in top_summaries"}
        for_loop_start --> extract_page["page_number = summary.metadata['page']"]
        extract_page --> create_filter["page_filter = lambda metadata: metadata['page'] == page_number"]
        create_filter --> similarity_search_detailed["detailed_vectorstore.similarity_search(query, k=k_chunks, filter=page_filter)"]
        similarity_search_detailed --> page_chunks["page_chunks: List[Document]"]
        page_chunks --> extend_results["relevant_chunks.extend(page_chunks)"]
        extend_results --> for_loop_start
    end
    
    subgraph "Return Value"
        extend_results --> return_chunks["return relevant_chunks: List[Document]"]
    end
```

### Function Parameters and Behavior

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `query` | `str` | Required | Search query string |
| `summary_vectorstore` | `FAISS` | Required | Vector store containing document summaries |
| `detailed_vectorstore` | `FAISS` | Required | Vector store containing detailed chunks |
| `k_summaries` | `int` | `3` | Number of top summaries to retrieve |
| `k_chunks` | `int` | `5` | Number of detailed chunks to retrieve per summary |

**Returns**: `List[Document]` - Aggregated list of relevant detailed chunks from all identified pages

Sources: [all_rag_techniques/hierarchical_indices.ipynb:345-376]()

## Benefits of Hierarchical Indices

### Example: Movie Review Database Scenario

Below is a comparison of traditional RAG versus Hierarchical Indices for a large movie review database:

```mermaid
flowchart TB
    subgraph "Movie Review Database: 10,000 reviews, 50,000 chunks"
        Q["Query: 'Opinions on visual effects in recent sci-fi movies?'"]
    end
    
    subgraph "Regular RAG"
        RA["Search all 50,000 chunks"]
        RB["Retrieve top 10 similar chunks"]
        RC["May miss context or include irrelevant movies"]
    end
    
    subgraph "Hierarchical Indices"
        HA["First tier: Search 10,000 review summaries"]
        HB["Identify top 100 relevant reviews"]
        HC["Second tier: Search ~500 chunks from these reviews"]
        HD["Retrieve top 10 chunks"]
        HE["More relevant chunks with better context"]
    end
    
    subgraph "Key Advantages"
        A1["1. Context Preservation"]
        A2["2. Efficiency (searches 500 vs 50,000 chunks)"]
        A3["3. Improved Relevance"]
    end
    
    Q --> RA
    Q --> HA
    
    RA --> RB --> RC
    
    HA --> HB --> HC --> HD --> HE
    
    HE --> A1
    HE --> A2
    HE --> A3
```

Sources: [images/hierarchical_indices_example.svg]()

The hierarchical approach offers several concrete benefits:

1. **Improved Retrieval Efficiency**: By first searching summaries, the system identifies relevant document sections without processing all detailed chunks, significantly reducing computation.

2. **Better Context Preservation**: The hierarchical approach helps maintain the broader context of retrieved information by ensuring chunks come from relevant document sections.

3. **Scalability**: This method is particularly beneficial for large documents or corpora, where flat searching becomes inefficient.

4. **Flexibility**: The system allows for adjusting the number of summaries and chunks retrieved, enabling fine-tuning for different use cases.

Sources: [all_rag_techniques/hierarchical_indices.ipynb:48-54]()

## Implementation Example

The implementation includes persistent storage and caching mechanisms for efficient reuse of created indices:

### Vector Store Management Pattern

```mermaid
flowchart TD
    subgraph "Storage Check Logic"
        start["Application Start"] --> check_exists{"os.path.exists() for both stores?"}
        check_exists --> |"True"| load_existing["FAISS.load_local() with allow_dangerous_deserialization=True"]
        check_exists --> |"False"| create_new["await encode_pdf_hierarchical(path)"]
        load_existing --> ready["Ready for Retrieval"]
        create_new --> save_stores["summary_store.save_local() & detailed_store.save_local()"]
        save_stores --> ready
    end
    
    subgraph "Usage Pattern"
        ready --> query_input["query = 'What is the greenhouse effect?'"]
        query_input --> retrieve_call["retrieve_hierarchical(query, summary_store, detailed_store)"]
        retrieve_call --> process_results["for chunk in results: print(chunk.metadata['page'], chunk.page_content)"]
    end
```

### Code Usage Pattern

The complete usage pattern as implemented in the notebook:

1. **Vector Store Initialization with Persistence**:
   - Checks for existing stores at `"../vector_stores/summary_store"` and `"../vector_stores/detailed_store"`
   - Uses `FAISS.load_local()` with `allow_dangerous_deserialization=True` for existing stores
   - Creates new stores via `await encode_pdf_hierarchical(path)` if not found
   - Persists new stores using `save_local()` method

2. **Hierarchical Retrieval Execution**:
   - Executes `retrieve_hierarchical(query, summary_store, detailed_store)` 
   - Processes results by accessing `chunk.metadata['page']` and `chunk.page_content`
   - Example query: `"What is the greenhouse effect?"` demonstrates climate change document retrieval

### Integration with Helper Functions

The implementation relies on utility functions from the repository:
- `retry_with_exponential_backoff()` for API rate limiting
- `encode_pdf()` and `encode_from_string()` from `helper_functions.py` for alternative encoding methods
- Evaluation functions from `evaluation.evalute_rag` module for performance assessment

Sources: [all_rag_techniques/hierarchical_indices.ipynb:321-330](), [all_rag_techniques/hierarchical_indices.ipynb:391-399](), [all_rag_techniques/hierarchical_indices.ipynb:150-159]()

## Integration with Other RAG Techniques

Hierarchical Indices complement other RAG techniques in the repository:

- **Fusion Retrieval**: Hierarchical Indices can be combined with Fusion Retrieval techniques to leverage both semantic understanding and keyword matching at each level of the hierarchy.
- **Reranking**: After hierarchical retrieval, the retrieved chunks can be further refined using reranking techniques.
- **Document Augmentation**: Documents can be augmented before creating the hierarchical indices to improve retrieval quality.

Sources: [all_rag_techniques/fusion_retrieval_with_llamaindex.ipynb:7-54]()

## Technical Implementation Considerations

### Asynchronous Processing Architecture

The implementation uses several async patterns for efficient API interaction:

| Async Component | Implementation | Purpose |
|-----------------|----------------|---------|
| Document Summarization | `await asyncio.gather(*[summarize_doc(doc) for doc in batch])` | Parallel processing of document summaries |
| Rate Limiting | `await retry_with_exponential_backoff()` | Handles OpenAI API rate limits |
| Vector Store Creation | `await asyncio.to_thread(FAISS.from_documents, docs, embeddings)` | Non-blocking vector store generation |
| Batch Processing | `await asyncio.sleep(1)` between batches | Prevents API overload |

### Error Handling and Resilience

```mermaid
flowchart TD
    subgraph "Rate Limiting Strategy"
        api_call["OpenAI API Call"] --> rate_limit_check{"Rate Limit Hit?"}
        rate_limit_check --> |"Yes"| exponential_backoff["retry_with_exponential_backoff()"]
        rate_limit_check --> |"No"| success["Successful Response"]
        exponential_backoff --> wait_period["Exponential Wait Period"]
        wait_period --> retry_call["Retry API Call"]
        retry_call --> api_call
    end
    
    subgraph "Batch Processing Control"
        documents["Input Documents"] --> batch_split["Split into batches (batch_size=5)"]
        batch_split --> process_batch["Process Current Batch"]
        process_batch --> sleep_interval["await asyncio.sleep(1)"]
        sleep_interval --> next_batch{"More Batches?"}
        next_batch --> |"Yes"| process_batch
        next_batch --> |"No"| complete["Processing Complete"]
    end
```

### Storage and Persistence Strategy

1. **Local Vector Store Persistence**: Uses `FAISS.save_local()` and `FAISS.load_local()` with `allow_dangerous_deserialization=True`
2. **Metadata Preservation**: Maintains `page`, `chunk_id`, and `summary` flags in document metadata
3. **Embedding Consistency**: Uses consistent `OpenAIEmbeddings()` instance across summary and detailed vector stores
4. **File Path Management**: Stores at `"../vector_stores/summary_store"` and `"../vector_stores/detailed_store"`

Sources: [all_rag_techniques/hierarchical_indices.ipynb:258-306](), [all_rag_techniques/hierarchical_indices.ipynb:321-330]()

## Conclusion

Hierarchical indexing represents a sophisticated approach to document retrieval that balances efficiency and context awareness. By organizing information into a multi-level structure, it enables more targeted and relevant retrievals while reducing the computational overhead associated with large document collections. This technique is particularly valuable for applications involving large documents or diverse content where traditional flat retrieval methods may struggle.

---

# Page: Adaptive Retrieval

# Adaptive Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_rag_techniques/adaptive_retrieval.ipynb](all_rag_techniques/adaptive_retrieval.ipynb)
- [all_rag_techniques/contextual_compression.ipynb](all_rag_techniques/contextual_compression.ipynb)
- [evaluation/define_evaluation_metrics.ipynb](evaluation/define_evaluation_metrics.ipynb)
- [evaluation/evaluation_deep_eval.ipynb](evaluation/evaluation_deep_eval.ipynb)

</details>



## Purpose and Scope

This document describes the Adaptive Retrieval system, which dynamically selects retrieval strategies based on query classification. The system classifies incoming queries into four categories (Factual, Analytical, Opinion, Contextual) and applies specialized retrieval logic tailored to each query type. For static retrieval approaches, see [Simple RAG Implementation](#2.1). For post-retrieval refinement techniques, see [Contextual Compression](#4.4) and [Intelligent Reranking](#5.2).

**Sources:** [all_rag_techniques/adaptive_retrieval.ipynb:11-91]()

## System Architecture

The Adaptive Retrieval system consists of a classification layer that routes queries to specialized retrieval strategies, each optimized for different information needs.

### High-Level Architecture Diagram

```mermaid
graph TB
    Query["User Query"]
    QC["QueryClassifier<br/>(gpt-4o)"]
    AR["AdaptiveRetriever"]
    
    subgraph "Retrieval Strategies"
        FS["FactualRetrievalStrategy"]
        AS["AnalyticalRetrievalStrategy"]
        OS["OpinionRetrievalStrategy"]
        CS["ContextualRetrievalStrategy"]
    end
    
    subgraph "Shared Infrastructure"
        FAISS["FAISS Vector Store"]
        OAI["OpenAIEmbeddings"]
        CharSplit["CharacterTextSplitter<br/>(chunk_size=800)"]
    end
    
    PAR["PydanticAdaptiveRetriever<br/>(BaseRetriever)"]
    ARAG["AdaptiveRAG"]
    LLM["ChatOpenAI<br/>(gpt-4o)"]
    Response["Final Answer"]
    
    Query --> QC
    QC -->|"category: str"| AR
    
    AR -->|"Factual"| FS
    AR -->|"Analytical"| AS
    AR -->|"Opinion"| OS
    AR -->|"Contextual"| CS
    
    FS --> FAISS
    AS --> FAISS
    OS --> FAISS
    CS --> FAISS
    
    CharSplit --> FAISS
    OAI --> FAISS
    
    FS -->|"List[Document]"| PAR
    AS -->|"List[Document]"| PAR
    OS -->|"List[Document]"| PAR
    CS -->|"List[Document]"| PAR
    
    PAR --> ARAG
    ARAG --> LLM
    LLM --> Response
```

**Sources:** [all_rag_techniques/adaptive_retrieval.ipynb:440-454](), [all_rag_techniques/adaptive_retrieval.ipynb:495-520]()

## Query Classification System

### QueryClassifier Implementation

The `QueryClassifier` uses an LLM with structured output to categorize queries into one of four types. The classification prompt is simple but effective, leveraging the LLM's understanding of question semantics.

```mermaid
graph LR
    Input["Query String"]
    Prompt["PromptTemplate<br/>'Classify into:<br/>Factual, Analytical,<br/>Opinion, Contextual'"]
    LLM["ChatOpenAI<br/>(gpt-4o, temp=0)"]
    SO["with_structured_output<br/>(categories_options)"]
    Output["category: str"]
    
    Input --> Prompt
    Prompt --> LLM
    LLM --> SO
    SO --> Output
```

The classification uses a Pydantic model for type-safe output:

| Class | Fields | Purpose |
|-------|--------|---------|
| `categories_options` | `category: str` | Enforces valid category output from LLM |
| `QueryClassifier` | `llm`, `prompt`, `chain` | Orchestrates classification pipeline |

**Sources:** [all_rag_techniques/adaptive_retrieval.ipynb:183-200]()

### Query Categories

| Category | Description | Example Query |
|----------|-------------|---------------|
| **Factual** | Queries seeking specific, verifiable information | "What is the distance between Earth and the Sun?" |
| **Analytical** | Queries requiring comprehensive analysis or explanation | "How does Earth's distance from the Sun affect its climate?" |
| **Opinion** | Queries about subjective matters or diverse viewpoints | "What are different theories about the origin of life on Earth?" |
| **Contextual** | Queries that depend on user-specific context | "How does Earth's position influence its habitability?" |

**Sources:** [all_rag_techniques/adaptive_retrieval.ipynb:37-68]()

## Retrieval Strategies

All strategies inherit from `BaseRetrievalStrategy`, which provides common infrastructure.

### BaseRetrievalStrategy

```mermaid
classDiagram
    class BaseRetrievalStrategy {
        +OpenAIEmbeddings embeddings
        +List~Document~ documents
        +FAISS db
        +ChatOpenAI llm
        +__init__(texts: List[str])
        +retrieve(query: str, k: int) List~Document~
    }
    
    class FactualRetrievalStrategy {
        +retrieve(query: str, k: int) List~Document~
    }
    
    class AnalyticalRetrievalStrategy {
        +retrieve(query: str, k: int) List~Document~
    }
    
    class OpinionRetrievalStrategy {
        +retrieve(query: str, k: int) List~Document~
    }
    
    class ContextualRetrievalStrategy {
        +retrieve(query: str, k: int, user_context: str) List~Document~
    }
    
    BaseRetrievalStrategy <|-- FactualRetrievalStrategy
    BaseRetrievalStrategy <|-- AnalyticalRetrievalStrategy
    BaseRetrievalStrategy <|-- OpinionRetrievalStrategy
    BaseRetrievalStrategy <|-- ContextualRetrievalStrategy
```

The base class initialization at [all_rag_techniques/adaptive_retrieval.ipynb:215-226]() creates:
- `CharacterTextSplitter` with `chunk_size=800` and `chunk_overlap=0`
- `FAISS.from_documents()` vector store
- `ChatOpenAI` instance with `temperature=0` and `model_name="gpt-4o"`

**Sources:** [all_rag_techniques/adaptive_retrieval.ipynb:215-226]()

### Factual Retrieval Strategy

Optimized for precise, verifiable information retrieval through query enhancement and LLM-based relevance ranking.

#### Factual Strategy Flow

```mermaid
graph TB
    Q["Original Query"]
    EQP["Enhanced Query Prompt<br/>'Enhance this factual query<br/>for better retrieval'"]
    EQ["Enhanced Query"]
    Ret["FAISS.similarity_search<br/>(k=k*2)"]
    Docs["Retrieved Documents<br/>(2k documents)"]
    
    subgraph "LLM Ranking"
        RP["Ranking Prompt<br/>'Rate relevance 1-10'"]
        RS["relevant_score<br/>(Pydantic)"]
        Scores["List[(doc, score)]"]
    end
    
    Sort["Sort by score<br/>(descending)"]
    Top["Top k documents"]
    
    Q --> EQP
    EQP --> EQ
    EQ --> Ret
    Ret --> Docs
    Docs --> RP
    RP --> RS
    RS --> Scores
    Scores --> Sort
    Sort --> Top
```

**Key Implementation Details:**
- Retrieves `k*2` documents initially for better ranking pool
- Uses `with_structured_output(relevant_score)` for type-safe score parsing
- `relevant_score` Pydantic model enforces `score: float` field

**Sources:** [all_rag_techniques/adaptive_retrieval.ipynb:241-276]()

### Analytical Retrieval Strategy

Decomposes complex queries into sub-queries and ensures diverse, comprehensive coverage of the topic.

#### Analytical Strategy Flow

```mermaid
graph TB
    Q["Analytical Query"]
    SQP["Sub-Queries Prompt<br/>'Generate k sub-questions'"]
    SQC["with_structured_output<br/>(SubQueries)"]
    SQList["sub_queries: List[str]"]
    
    subgraph "Multi-Query Retrieval"
        SQ1["Sub-query 1<br/>FAISS search (k=2)"]
        SQ2["Sub-query 2<br/>FAISS search (k=2)"]
        SQN["Sub-query N<br/>FAISS search (k=2)"]
    end
    
    AllDocs["All Documents<br/>(concatenated)"]
    DP["Diversity Prompt<br/>'Select k most diverse<br/>and relevant documents'"]
    SI["with_structured_output<br/>(SelectedIndices)"]
    Indices["indices: List[int]"]
    Final["Final k documents"]
    
    Q --> SQP
    SQP --> SQC
    SQC --> SQList
    
    SQList --> SQ1
    SQList --> SQ2
    SQList --> SQN
    
    SQ1 --> AllDocs
    SQ2 --> AllDocs
    SQN --> AllDocs
    
    AllDocs --> DP
    DP --> SI
    SI --> Indices
    Indices --> Final
```

**Pydantic Models:**

| Model | Fields | Purpose |
|-------|--------|---------|
| `SubQueries` | `sub_queries: List[str]` | Structured sub-query generation |
| `SelectedIndices` | `indices: List[int]` | Type-safe document selection |

**Sources:** [all_rag_techniques/adaptive_retrieval.ipynb:291-330]()

### Opinion Retrieval Strategy

Identifies distinct viewpoints and retrieves documents representing diverse perspectives on the topic.

#### Opinion Strategy Flow

```mermaid
graph TB
    Q["Opinion Query"]
    VP["Viewpoints Prompt<br/>'Identify k distinct<br/>viewpoints'"]
    VList["Viewpoints<br/>(split by newline)"]
    
    subgraph "Viewpoint Retrieval"
        V1["Viewpoint 1<br/>query + viewpoint<br/>FAISS (k=2)"]
        V2["Viewpoint 2<br/>query + viewpoint<br/>FAISS (k=2)"]
        VN["Viewpoint N<br/>query + viewpoint<br/>FAISS (k=2)"]
    end
    
    AllDocs["All Documents"]
    OP["Opinion Prompt<br/>'Classify into opinions<br/>select k most diverse'"]
    SI["with_structured_output<br/>(SelectedIndices)"]
    Final["Final k documents"]
    
    Q --> VP
    VP --> VList
    
    VList --> V1
    VList --> V2
    VList --> VN
    
    V1 --> AllDocs
    V2 --> AllDocs
    VN --> AllDocs
    
    AllDocs --> OP
    OP --> SI
    SI --> Final
```

**Note:** Opinion strategy searches with augmented queries combining the original query with identified viewpoints (e.g., `"{query} {viewpoint}"`).

**Sources:** [all_rag_techniques/adaptive_retrieval.ipynb:345-375]()

### Contextual Retrieval Strategy

Incorporates user-specific context to reformulate queries and rank documents based on personalized relevance.

#### Contextual Strategy Flow

```mermaid
graph TB
    Q["Original Query"]
    UC["User Context<br/>(optional)"]
    CP["Context Prompt<br/>'Reformulate query<br/>given user context'"]
    CQ["Contextualized Query"]
    Ret["FAISS.similarity_search<br/>(k=k*2)"]
    
    subgraph "Context-Aware Ranking"
        RP["Ranking Prompt<br/>'Rate relevance 1-10<br/>considering context'"]
        RS["with_structured_output<br/>(relevant_score)"]
        Scores["List[(doc, score)]"]
    end
    
    Sort["Sort by score"]
    Final["Top k documents"]
    
    Q --> CP
    UC --> CP
    CP --> CQ
    CQ --> Ret
    Ret --> RP
    UC --> RP
    RP --> RS
    RS --> Scores
    Scores --> Sort
    Sort --> Final
```

**Key Difference:** The contextual strategy uses user context both for query reformulation and document ranking, providing a dual-layer personalization approach.

**Sources:** [all_rag_techniques/adaptive_retrieval.ipynb:390-425]()

## Integration with LangChain

### PydanticAdaptiveRetriever

To integrate with LangChain's retrieval chains, the system provides a `BaseRetriever` wrapper:

```mermaid
classDiagram
    class BaseRetriever {
        <<LangChain>>
        +get_relevant_documents(query: str) List~Document~
        +aget_relevant_documents(query: str) List~Document~
    }
    
    class PydanticAdaptiveRetriever {
        +AdaptiveRetriever adaptive_retriever
        +get_relevant_documents(query: str) List~Document~
        +aget_relevant_documents(query: str) List~Document~
    }
    
    class AdaptiveRetriever {
        +QueryClassifier classifier
        +Dict strategies
        +get_relevant_documents(query: str) List~Document~
    }
    
    BaseRetriever <|-- PydanticAdaptiveRetriever
    PydanticAdaptiveRetriever --> AdaptiveRetriever
    AdaptiveRetriever --> QueryClassifier
```

The `PydanticAdaptiveRetriever` at [all_rag_techniques/adaptive_retrieval.ipynb:469-480]() provides:
- **Field exclusion:** `adaptive_retriever: AdaptiveRetriever = Field(exclude=True)` prevents serialization issues
- **Config:** `arbitrary_types_allowed = True` permits non-Pydantic types
- **Async support:** `aget_relevant_documents()` delegates to synchronous method

**Sources:** [all_rag_techniques/adaptive_retrieval.ipynb:469-480]()

### AdaptiveRAG Class

The complete RAG system integrates retrieval with generation:

```mermaid
graph TB
    Init["AdaptiveRAG.__init__<br/>(texts: List[str])"]
    AR["AdaptiveRetriever<br/>(texts)"]
    PAR["PydanticAdaptiveRetriever<br/>(adaptive_retriever=AR)"]
    
    Query["User Query"]
    GetDocs["retriever.get_relevant_documents<br/>(query)"]
    Docs["List[Document]"]
    
    subgraph "LLM Chain"
        PT["PromptTemplate<br/>'Use context to answer'"]
        LLM["ChatOpenAI<br/>(gpt-4o)"]
        Chain["prompt | llm"]
    end
    
    Context["Join doc.page_content"]
    Invoke["llm_chain.invoke<br/>({context, question})"]
    Answer["Response"]
    
    Init --> AR
    AR --> PAR
    
    Query --> GetDocs
    GetDocs --> Docs
    Docs --> Context
    Context --> Invoke
    Invoke --> Chain
    Chain --> Answer
```

**Implementation at [all_rag_techniques/adaptive_retrieval.ipynb:495-520]():**

| Component | Configuration | Purpose |
|-----------|--------------|---------|
| `retriever` | `PydanticAdaptiveRetriever` wrapper | Enables LangChain integration |
| `llm` | `ChatOpenAI(temperature=0, model_name="gpt-4o", max_tokens=4000)` | Final answer generation |
| `prompt_template` | Context + question format | Structures input for LLM |
| `llm_chain` | `prompt \| self.llm` | LCEL chain composition |

**Sources:** [all_rag_techniques/adaptive_retrieval.ipynb:495-520]()

## Usage Patterns

### Initialization and Execution

```python
# Initialize with document texts
texts = ["Document content 1", "Document content 2", ...]
rag_system = AdaptiveRAG(texts)

# Execute query - automatic strategy selection
result = rag_system.answer("Your query here")
answer = result.content
```

### Strategy Routing Examples

Based on the demonstration at [all_rag_techniques/adaptive_retrieval.ipynb:555-566]():

| Query Type | Example Query | Selected Strategy | Behavior |
|------------|---------------|-------------------|----------|
| Factual | "What is the distance between Earth and the Sun?" | `FactualRetrievalStrategy` | Query enhancement → focused retrieval → relevance ranking |
| Analytical | "How does Earth's distance affect its climate?" | `AnalyticalRetrievalStrategy` | Sub-query generation → multi-retrieval → diversity selection |
| Opinion | "What are different theories about life's origin?" | `OpinionRetrievalStrategy` | Viewpoint identification → multi-perspective retrieval |
| Contextual | "How does Earth's position influence habitability?" | `ContextualRetrievalStrategy` | Context incorporation → personalized ranking |

**Sources:** [all_rag_techniques/adaptive_retrieval.ipynb:536-566]()

## Implementation Details

### Structured Output with Pydantic

The system uses multiple Pydantic models for type-safe LLM outputs:

```mermaid
classDiagram
    class BaseModel {
        <<Pydantic>>
    }
    
    class categories_options {
        +str category
    }
    
    class relevant_score {
        +float score
    }
    
    class SelectedIndices {
        +List~int~ indices
    }
    
    class SubQueries {
        +List~str~ sub_queries
    }
    
    BaseModel <|-- categories_options
    BaseModel <|-- relevant_score
    BaseModel <|-- SelectedIndices
    BaseModel <|-- SubQueries
```

**Model Usage Locations:**

| Model | Used By | Line Reference |
|-------|---------|----------------|
| `categories_options` | `QueryClassifier` | [all_rag_techniques/adaptive_retrieval.ipynb:183-184]() |
| `relevant_score` | `FactualRetrievalStrategy`, `ContextualRetrievalStrategy` | [all_rag_techniques/adaptive_retrieval.ipynb:241-242]() |
| `SelectedIndices` | `AnalyticalRetrievalStrategy`, `OpinionRetrievalStrategy` | [all_rag_techniques/adaptive_retrieval.ipynb:291-292]() |
| `SubQueries` | `AnalyticalRetrievalStrategy` | [all_rag_techniques/adaptive_retrieval.ipynb:294-295]() |

**Sources:** [all_rag_techniques/adaptive_retrieval.ipynb:183-184](), [all_rag_techniques/adaptive_retrieval.ipynb:241-242](), [all_rag_techniques/adaptive_retrieval.ipynb:291-295]()

### Vector Store Configuration

All strategies share the same FAISS configuration:

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| `chunk_size` | 800 | Balance between context and precision |
| `chunk_overlap` | 0 | No overlap to maximize unique content |
| Embedding model | `OpenAIEmbeddings` (default: `text-embedding-ada-002`) | Standard OpenAI embeddings |
| Vector DB | `FAISS` | Fast similarity search |

**Sources:** [all_rag_techniques/adaptive_retrieval.ipynb:218-220]()

### LLM Configuration

All LLM calls use consistent configuration:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `temperature` | 0 | Deterministic outputs |
| `model_name` | `gpt-4o` | Latest GPT-4 model |
| `max_tokens` | 4000 | Sufficient for complex tasks |

**Sources:** [all_rag_techniques/adaptive_retrieval.ipynb:189](), [all_rag_techniques/adaptive_retrieval.ipynb:221]()

## Comparison with Other Techniques

### Adaptive Retrieval vs. Related Techniques

| Technique | Strategy Selection | LLM Usage | Context Enhancement | Evaluation Coverage |
|-----------|-------------------|-----------|---------------------|---------------------|
| **Adaptive Retrieval** | Dynamic (4 strategies) | Query classification, enhancement, ranking | Query-type specific | Can use [DeepEval](#10.1) or [GroUSE](#10.2) |
| [Simple RAG](#2.1) | Static | Generation only | None | Basic evaluation |
| [Contextual Compression](#4.4) | Static | Post-retrieval extraction | Document compression | LLM-based extraction quality |
| [Intelligent Reranking](#5.2) | Static | Post-retrieval ranking | Universal reranking | Cross-encoder or LLM scoring |
| [Fusion Retrieval](#5.1) | Static (hybrid) | Generation only | Vector + BM25 combination | Score normalization |

**Key Differentiators:**
1. **Pre-retrieval Classification:** Adaptive Retrieval is unique in routing queries before retrieval begins
2. **Strategy Specialization:** Each strategy optimizes for specific query types rather than universal optimization
3. **Multi-Stage LLM Integration:** Uses LLM at classification, enhancement, and ranking stages
4. **Diverse vs. Focused:** Analytical/Opinion strategies explicitly optimize for diversity, while Factual/Contextual optimize for precision

**Sources:** [all_rag_techniques/adaptive_retrieval.ipynb:15-91]()

### Performance Considerations

| Aspect | Impact | Mitigation |
|--------|--------|------------|
| **LLM Call Overhead** | Multiple LLM calls per query (classification + strategy-specific) | Use faster models for classification (e.g., `gpt-4o-mini`) |
| **k*2 Retrieval** | Factual and Contextual strategies over-retrieve | Necessary for effective ranking, configurable k |
| **Sub-query Generation** | Analytical strategy generates k additional searches | Parallel execution possible, worth the comprehensive coverage |
| **Context Window** | Large k values increase context size for final generation | Monitor token usage, adjust k based on requirements |

**Sources:** [all_rag_techniques/adaptive_retrieval.ipynb:245-257](), [all_rag_techniques/adaptive_retrieval.ipynb:298-329]()

### Evaluation Considerations

While adaptive retrieval is not explicitly evaluated in the provided notebooks, it can be assessed using standard RAG metrics:

**Applicable Metrics from [DeepEval](#10.1):**
- **Correctness (GEval):** Compare generated answers against ground truth
- **Faithfulness:** Verify answers are grounded in retrieved context
- **Contextual Relevancy:** Assess quality of retrieved documents

**Applicable Metrics from [GroUSE](#10.2):**
- **Answer Relevancy:** 1-5 scale rating
- **Completeness:** Particularly important for Analytical strategy
- **Faithfulness:** 0/1 binary assessment

**Custom Evaluation Approach:**
- Compare performance across all four query types
- Measure classification accuracy against manually labeled queries
- Assess diversity of results for Opinion/Analytical strategies
- Evaluate context incorporation effectiveness for Contextual strategy

**Sources:** [evaluation/evaluation_deep_eval.ipynb:1-50](), [evaluation/define_evaluation_metrics.ipynb:1-85]()

---

# Page: Iterative and Feedback-Driven RAG

# Iterative and Feedback-Driven RAG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_rag_techniques/choose_chunk_size.ipynb](all_rag_techniques/choose_chunk_size.ipynb)
- [all_rag_techniques/retrieval_with_feedback_loop.ipynb](all_rag_techniques/retrieval_with_feedback_loop.ipynb)
- [all_rag_techniques/simple_rag.ipynb](all_rag_techniques/simple_rag.ipynb)

</details>



## Purpose and Scope

This document covers RAG systems that improve over time through user feedback and iterative refinement. The focus is on closed-loop systems where user feedback on response quality directly influences future retrieval and generation behavior.

For basic RAG implementations without feedback mechanisms, see [Simple RAG Implementation](#2.1). For evaluation frameworks that assess RAG quality but don't feed back into the system, see [Evaluation and Quality Assurance](#10).

## Overview

Iterative and Feedback-Driven RAG extends the traditional RAG pipeline by incorporating a continuous improvement mechanism. Unlike static RAG systems that maintain fixed retrieval patterns, feedback-driven systems adapt their behavior based on user satisfaction with generated responses. This creates a closed-loop system where each interaction potentially improves future performance.

The core principle is simple: collect explicit or implicit feedback on system outputs, analyze this feedback to understand what worked and what didn't, then adjust retrieval and generation strategies accordingly. This approach addresses a fundamental limitation of static RAG systems—they cannot learn from their mistakes or adapt to user preferences without retraining the underlying models.

**Sources:** [all_rag_techniques/retrieval_with_feedback_loop.ipynb:1-74]()

## System Architecture

The feedback-driven RAG system consists of two main loops: the **operational loop** (query → retrieve → generate → respond) and the **feedback loop** (collect feedback → adjust relevance → fine-tune index).

```mermaid
graph TB
    subgraph "Operational Loop"
        Query["User Query"]
        Retrieve["retrieve_context_per_question()"]
        Generate["RetrievalQA.from_chain_type()"]
        Response["Generated Response"]
    end
    
    subgraph "Feedback Collection"
        UserFeedback["get_user_feedback()"]
        Store["store_feedback()<br/>feedback_data.json"]
    end
    
    subgraph "Feedback Application"
        Load["load_feedback_data()"]
        Adjust["adjust_relevance_scores()"]
        FineTune["fine_tune_index()"]
    end
    
    subgraph "Storage Layer"
        VectorStore["FAISS vectorstore"]
        FeedbackFile["data/feedback_data.json"]
    end
    
    subgraph "LLM Components"
        MainLLM["ChatOpenAI<br/>gpt-4o"]
        JudgeLLM["ChatOpenAI<br/>Relevance Evaluation"]
    end
    
    Query --> Retrieve
    VectorStore --> Retrieve
    Retrieve --> Generate
    MainLLM --> Generate
    Generate --> Response
    
    Response --> UserFeedback
    UserFeedback --> Store
    Store --> FeedbackFile
    
    FeedbackFile --> Load
    Load --> Adjust
    JudgeLLM --> Adjust
    Adjust --> Retrieve
    
    Load --> FineTune
    FineTune --> VectorStore
```

**Sources:** [all_rag_techniques/retrieval_with_feedback_loop.ipynb:186-198](), [all_rag_techniques/retrieval_with_feedback_loop.ipynb:279-325](), [all_rag_techniques/retrieval_with_feedback_loop.ipynb:340-358]()

## Feedback Collection Mechanism

### Feedback Structure

User feedback is captured as structured data containing the query, response, relevance score, quality score, and optional comments. The `get_user_feedback()` function formats this information into a dictionary:

| Field | Type | Description |
|-------|------|-------------|
| `query` | string | The original user query |
| `response` | string | The system's generated response |
| `relevance` | integer (1-5) | How relevant the response was to the query |
| `quality` | integer (1-5) | The overall quality of the response |
| `comments` | string | Optional free-text feedback |

This structured format enables automated processing and analysis of feedback patterns. The 1-5 scale for relevance and quality provides sufficient granularity to distinguish between excellent, acceptable, and poor responses while remaining simple enough for users to provide quickly.

**Sources:** [all_rag_techniques/retrieval_with_feedback_loop.ipynb:213-221](), [all_rag_techniques/retrieval_with_feedback_loop.ipynb:373-387]()

### Feedback Persistence

The `store_feedback()` function implements append-only storage to `data/feedback_data.json`. Each feedback entry is written as a single JSON line, creating a newline-delimited JSON (NDJSON) format:

```
{"query": "What is X?", "response": "...", "relevance": 5, "quality": 4, "comments": ""}
{"query": "How does Y work?", "response": "...", "relevance": 3, "quality": 3, "comments": "Missing details"}
```

This format supports efficient streaming reads and writes, allowing the system to process feedback without loading the entire history into memory. The `load_feedback_data()` function parses this file line-by-line, handling missing files gracefully by returning an empty list.

**Sources:** [all_rag_techniques/retrieval_with_feedback_loop.ipynb:236-240](), [all_rag_techniques/retrieval_with_feedback_loop.ipynb:255-264]()

## Relevance Score Adjustment

### LLM-Based Feedback Evaluation

The `adjust_relevance_scores()` function implements the core feedback application logic. For each retrieved document and each piece of historical feedback, an LLM determines whether the feedback is relevant to the current query-document pair.

```mermaid
graph LR
    subgraph "Input"
        CurrentQuery["Current Query"]
        Document["Retrieved Document"]
        HistoricalFeedback["Historical Feedback"]
    end
    
    subgraph "Evaluation Pipeline"
        PromptTemplate["PromptTemplate<br/>relevance_prompt"]
        StructuredOutput["with_structured_output()<br/>Response BaseModel"]
        Decision["Yes/No Decision"]
    end
    
    subgraph "Score Adjustment"
        Filter["Filter Relevant<br/>Feedback"]
        Average["Calculate Average<br/>Relevance"]
        Multiply["Adjust Score:<br/>score *= avg/3"]
        Rerank["Sort by Adjusted<br/>Scores"]
    end
    
    CurrentQuery --> PromptTemplate
    Document --> PromptTemplate
    HistoricalFeedback --> PromptTemplate
    
    PromptTemplate --> StructuredOutput
    StructuredOutput --> Decision
    
    Decision --> Filter
    Filter --> Average
    Average --> Multiply
    Multiply --> Rerank
```

The relevance prompt provides the LLM with four pieces of information:
1. The current query
2. The historical query that generated the feedback
3. The document content (first 1000 characters)
4. The historical response

The LLM must determine if the historical feedback applies to the current context. This approach handles semantic similarity better than simple keyword matching—for example, feedback on "greenhouse effect" may be relevant to a query about "climate change causes."

**Sources:** [all_rag_techniques/retrieval_with_feedback_loop.ipynb:279-325]()

### Score Adjustment Formula

For each document with relevant feedback, the system calculates:

```
adjusted_score = original_score × (average_relevance / 3)
```

Using 3 as the neutral point on a 1-5 scale means:
- High relevance (4-5): Boosts the score by 1.33x-1.67x
- Neutral relevance (3): Maintains the original score (1x)
- Low relevance (1-2): Reduces the score by 0.33x-0.67x

This multiplicative adjustment preserves the relative ordering among documents while incorporating feedback signals. Documents with consistently positive feedback rise in rankings, while those with negative feedback fall.

**Sources:** [all_rag_techniques/retrieval_with_feedback_loop.ipynb:319-324]()

### Response BaseModel

The `Response` class enforces structured output from the LLM:

```python
class Response(BaseModel):
    answer: str = Field(..., title="The answer to the question. The options can be only 'Yes' or 'No'")
```

Using Pydantic's `BaseModel` with `with_structured_output()` ensures the LLM returns machine-parsable responses. This prevents ambiguous answers like "probably" or "it depends" that would complicate automated processing.

**Sources:** [all_rag_techniques/retrieval_with_feedback_loop.ipynb:279-281]()

## Periodic Index Fine-Tuning

### High-Quality Response Integration

The `fine_tune_index()` function periodically updates the vectorstore by incorporating query-response pairs that received positive feedback (relevance ≥ 4 and quality ≥ 4):

```mermaid
graph TB
    subgraph "Feedback Filtering"
        AllFeedback["All Feedback<br/>from feedback_data.json"]
        Filter["Filter:<br/>relevance >= 4 AND<br/>quality >= 4"]
        GoodResponses["High-Quality<br/>Responses"]
    end
    
    subgraph "Document Creation"
        Combine["Concatenate:<br/>query + response"]
        AdditionalTexts["Additional<br/>Text Documents"]
    end
    
    subgraph "Index Update"
        OriginalContent["Original PDF<br/>Content"]
        Merge["Merge:<br/>original + additional"]
        NewVectorstore["encode_from_string()<br/>New FAISS Index"]
    end
    
    AllFeedback --> Filter
    Filter --> GoodResponses
    GoodResponses --> Combine
    Combine --> AdditionalTexts
    
    AdditionalTexts --> Merge
    OriginalContent --> Merge
    Merge --> NewVectorstore
```

This approach creates synthetic documents from validated query-response pairs. When future users ask similar questions, the retriever can now find these pre-validated responses directly, improving consistency and quality.

**Sources:** [all_rag_techniques/retrieval_with_feedback_loop.ipynb:340-358]()

### Fine-Tuning Frequency

The notebook demonstrates manual invocation:

```python
# Periodically (e.g., daily or weekly), fine-tune the index
new_vectorstore = fine_tune_index(load_feedback_data(), content)
retriever = new_vectorstore.as_retriever()
```

Production systems would automate this based on:
- **Time triggers**: Daily/weekly scheduled updates
- **Volume triggers**: After accumulating N pieces of feedback
- **Quality triggers**: When average feedback scores drop below a threshold

More frequent updates provide faster adaptation but increase computational costs. The optimal frequency depends on query volume and feedback collection rate.

**Sources:** [all_rag_techniques/retrieval_with_feedback_loop.ipynb:410-413]()

## Implementation Components

### Core Dependencies

The feedback-driven system builds on the standard RAG stack with additional components for feedback processing:

| Component | Purpose | Code Reference |
|-----------|---------|----------------|
| `PyPDFLoader` / `read_pdf_to_string()` | Document ingestion | simple_rag.ipynb:301-302 |
| `RecursiveCharacterTextSplitter` | Text chunking | simple_rag.ipynb:305-308 |
| `FAISS` | Vector storage and retrieval | simple_rag.ipynb:316 |
| `ChatOpenAI` | Response generation and evaluation | retrieval_with_feedback_loop.ipynb:196, 297 |
| `RetrievalQA` | Chain orchestration | retrieval_with_feedback_loop.ipynb:197 |
| `PromptTemplate` | Structured LLM prompts | retrieval_with_feedback_loop.ipynb:284-296 |
| JSON file I/O | Feedback persistence | retrieval_with_feedback_loop.ipynb:236-264 |

**Sources:** [all_rag_techniques/retrieval_with_feedback_loop.ipynb:124-145]()

### Query Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant QAChain as "RetrievalQA<br/>qa_chain"
    participant Retriever as "vectorstore.as_retriever()"
    participant VectorStore as "FAISS"
    participant LLM as "ChatOpenAI<br/>gpt-4o"
    
    User->>QAChain: Submit query
    QAChain->>Retriever: get_relevant_documents()
    Retriever->>VectorStore: Similarity search
    VectorStore-->>Retriever: Retrieved docs
    Retriever-->>QAChain: Context documents
    QAChain->>LLM: Generate response<br/>with context
    LLM-->>QAChain: Generated answer
    QAChain-->>User: Return response
    
    User->>User: Evaluate response
    User->>System: Provide feedback<br/>(relevance, quality)
    System->>FeedbackFile: store_feedback()
    
    Note over System,FeedbackFile: Feedback persisted<br/>for future use
```

**Sources:** [all_rag_techniques/retrieval_with_feedback_loop.ipynb:186-198](), [all_rag_techniques/retrieval_with_feedback_loop.ipynb:373-387]()

### Helper Functions Integration

The system leverages utilities from `helper_functions.py`:

- `read_pdf_to_string()`: Extracts text from PDF files
- `encode_from_string()`: Creates FAISS vectorstore from text
- `retrieve_context_per_question()`: Fetches relevant documents for a query
- `replace_t_with_space()`: Cleans text formatting issues

These functions abstract common RAG operations, allowing the feedback logic to focus on the novel aspects of continuous improvement rather than basic document processing.

**Sources:** [all_rag_techniques/retrieval_with_feedback_loop.ipynb:136-137](), [all_rag_techniques/simple_rag.ipynb:189-193]()

## Comparison with Static RAG

### Key Differences

| Aspect | Static RAG | Feedback-Driven RAG |
|--------|-----------|---------------------|
| **Retrieval Strategy** | Fixed similarity search | Adjusted by historical feedback |
| **Index Contents** | Original documents only | Original + high-quality Q&A pairs |
| **Performance** | Constant over time | Improves with usage |
| **Complexity** | Lower implementation overhead | Requires feedback infrastructure |
| **Personalization** | None | Adapts to user preferences |
| **Storage Requirements** | Single vectorstore | Vectorstore + feedback history |

### When to Use Feedback-Driven RAG

Feedback-driven RAG is most beneficial when:

1. **High-value interactions**: The cost of poor responses is significant (e.g., medical advice, financial guidance)
2. **Recurring queries**: Users ask similar questions repeatedly, enabling accumulated learning
3. **Domain drift**: Information needs change over time, requiring system adaptation
4. **Quality requirements**: Accuracy and relevance are more important than response time
5. **User engagement**: Users are willing to provide feedback on response quality

Static RAG may be sufficient when:
- Query diversity is extremely high with little repetition
- Real-time performance is critical
- Feedback collection is impractical
- The knowledge base changes infrequently

**Sources:** [all_rag_techniques/retrieval_with_feedback_loop.ipynb:61-74]()

## Evaluation Integration

### Relationship to Evaluation Frameworks

While this system collects user feedback for continuous improvement, it can also integrate with automated evaluation frameworks for quality monitoring:

- **DeepEval**: Can assess faithfulness and correctness of responses before presenting to users (see [DeepEval Framework](#10.1))
- **GroUSE**: Can validate that feedback-improved responses maintain grounding in source documents (see [GroUSE Evaluation Framework](#10.2))

The key distinction is that evaluation frameworks measure quality without affecting system behavior, while feedback mechanisms directly influence future retrieval and generation.

### Chunk Size Optimization

Feedback-driven systems benefit from proper chunk size selection. The evaluation methodology from `choose_chunk_size.ipynb` can identify optimal chunking parameters:

```mermaid
graph LR
    subgraph "Evaluation Process"
        ChunkSizes["Test Chunk Sizes<br/>128, 256, 512, etc."]
        Evaluate["evaluate_response_time_and_accuracy()"]
        Metrics["Faithfulness<br/>Relevancy<br/>Response Time"]
    end
    
    subgraph "Feedback Loop"
        UserFeedback["User Feedback<br/>relevance, quality"]
        Adjust["adjust_relevance_scores()"]
    end
    
    ChunkSizes --> Evaluate
    Evaluate --> Metrics
    
    Metrics -.complement.-> UserFeedback
    UserFeedback --> Adjust
    
    Note[Automated metrics provide<br/>baseline quality assessment;<br/>user feedback captures<br/>real-world satisfaction]
```

The `FaithfulnessEvaluator` and `RelevancyEvaluator` from LlamaIndex provide automated quality assessment that complements user feedback. Initial system configuration should use these evaluators to establish baseline performance before enabling feedback-driven adjustments.

**Sources:** [all_rag_techniques/choose_chunk_size.ipynb:109-141](), [all_rag_techniques/choose_chunk_size.ipynb:159-212]()

## Production Considerations

### Scalability

For production deployments, several enhancements are necessary:

1. **Distributed feedback storage**: Replace JSON file with a database (PostgreSQL, MongoDB) to support concurrent writes and efficient queries
2. **Batch processing**: Accumulate feedback and apply updates in batches rather than per-query
3. **Feedback decay**: Weight recent feedback more heavily than older feedback to adapt to changing needs
4. **A/B testing**: Maintain control and treatment groups to validate that feedback actually improves performance
5. **Caching**: Store adjusted document scores to avoid re-computing relevance for every query

### Privacy and Security

Feedback systems must handle sensitive information:

- **PII removal**: Strip personally identifiable information from stored feedback
- **Access control**: Restrict who can view feedback data, especially comments
- **Consent**: Obtain explicit user consent before storing their feedback
- **Retention policies**: Define how long feedback is kept and when it's deleted

### Monitoring

Track these metrics to ensure the feedback loop functions correctly:

- **Feedback volume**: Number of feedback entries collected per time period
- **Feedback quality distribution**: Histogram of relevance and quality scores
- **Score adjustment frequency**: How often documents have their scores adjusted
- **Index update success rate**: Whether fine-tuning operations complete successfully
- **Response quality trend**: Whether average feedback scores improve over time

**Sources:** [all_rag_techniques/retrieval_with_feedback_loop.ipynb:1-74]()

## Summary

Iterative and Feedback-Driven RAG transforms static retrieval systems into adaptive learning systems. By collecting user feedback, adjusting document relevance scores, and periodically fine-tuning the vectorstore, these systems continuously improve their ability to retrieve relevant information and generate high-quality responses.

The implementation requires careful consideration of feedback collection mechanisms, storage strategies, and update frequencies. When properly designed, feedback-driven RAG systems deliver superior performance in domains where accuracy and user satisfaction are paramount, with the added benefit of adapting to changing user needs without manual retraining.

**Sources:** [all_rag_techniques/retrieval_with_feedback_loop.ipynb:1-74](), [all_rag_techniques/retrieval_with_feedback_loop.ipynb:186-413]()

---

# Page: Retrieval with Feedback Loops

# Retrieval with Feedback Loops

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_rag_techniques/choose_chunk_size.ipynb](all_rag_techniques/choose_chunk_size.ipynb)
- [all_rag_techniques/retrieval_with_feedback_loop.ipynb](all_rag_techniques/retrieval_with_feedback_loop.ipynb)
- [all_rag_techniques/simple_rag.ipynb](all_rag_techniques/simple_rag.ipynb)

</details>



## Purpose and Scope

This document covers the implementation of a feedback-driven RAG system that continuously improves retrieval quality through user feedback. The system collects relevance and quality ratings for generated responses, adjusts document relevance scores for subsequent retrievals, and periodically fine-tunes the vector index by incorporating high-quality query-response pairs.

For information about other adaptive retrieval approaches, see [Adaptive Retrieval](#5.4). For iterative multi-round retrieval without feedback, see Iterative Retrieval (covered in the broader Iterative & Adaptive category).

## System Architecture

The feedback loop system extends the basic RAG pipeline with mechanisms for collecting, storing, and applying user feedback to improve future retrievals. The system operates in two modes: real-time relevance adjustment and periodic index fine-tuning.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Initial Setup"
        PDF["PDF Document"]
        ReadPDF["read_pdf_to_string()"]
        EncodeStr["encode_from_string()"]
        VS["FAISS Vectorstore"]
        Ret["Retriever"]
    end
    
    subgraph "Query Processing"
        Query["User Query"]
        RAQA["RetrievalQA Chain"]
        Response["Generated Response"]
    end
    
    subgraph "Feedback Collection"
        GetFB["get_user_feedback()"]
        FBData["Feedback Dictionary<br/>{query, response, relevance, quality, comments}"]
        StoreFB["store_feedback()"]
        FBJSON["data/feedback_data.json"]
    end
    
    subgraph "Real-Time Adjustment"
        LoadFB["load_feedback_data()"]
        AdjustRel["adjust_relevance_scores()"]
        LLMCheck["LLM Relevance Check<br/>with_structured_output(Response)"]
        ReRank["Re-rank Documents"]
    end
    
    subgraph "Periodic Fine-Tuning"
        FineTune["fine_tune_index()"]
        FilterGood["Filter relevance >= 4<br/>and quality >= 4"]
        AddTexts["Combine query + response"]
        NewVS["Updated Vectorstore"]
    end
    
    PDF --> ReadPDF
    ReadPDF --> EncodeStr
    EncodeStr --> VS
    VS --> Ret
    
    Query --> RAQA
    Ret --> RAQA
    RAQA --> Response
    
    Response --> GetFB
    GetFB --> FBData
    FBData --> StoreFB
    StoreFB --> FBJSON
    
    Query --> LoadFB
    FBJSON --> LoadFB
    LoadFB --> AdjustRel
    Ret --> AdjustRel
    AdjustRel --> LLMCheck
    LLMCheck --> ReRank
    ReRank --> Ret
    
    FBJSON --> FineTune
    EncodeStr --> FineTune
    FineTune --> FilterGood
    FilterGood --> AddTexts
    AddTexts --> NewVS
    NewVS --> Ret
```

Sources: [all_rag_techniques/retrieval_with_feedback_loop.ipynb:1-449]()

## Core Components

### Feedback Data Structure

The system uses a structured dictionary format to capture user feedback on each query-response interaction. Each feedback entry contains five fields that enable both immediate relevance adjustment and long-term system improvement.

| Field | Type | Description | Usage |
|-------|------|-------------|-------|
| `query` | str | Original user query | Relevance matching for future queries |
| `response` | str | Generated response | Content for index fine-tuning |
| `relevance` | int (1-5) | How relevant the response was | Score adjustment, filtering |
| `quality` | int (1-5) | Overall response quality | Fine-tuning threshold |
| `comments` | str | Optional user comments | Manual review, debugging |

Sources: [all_rag_techniques/retrieval_with_feedback_loop.ipynb:213-221]()

### Feedback Collection

The `get_user_feedback()` function [all_rag_techniques/retrieval_with_feedback_loop.ipynb:213-221]() formats user input into the standardized feedback dictionary structure:

```python
def get_user_feedback(query, response, relevance, quality, comments=""):
    return {
        "query": query,
        "response": response,
        "relevance": int(relevance),
        "quality": int(quality),
        "comments": comments
    }
```

Feedback is immediately stored to `data/feedback_data.json` via `store_feedback()` [all_rag_techniques/retrieval_with_feedback_loop.ipynb:236-240](), which appends each feedback entry as a newline-delimited JSON record for efficient incremental updates.

Sources: [all_rag_techniques/retrieval_with_feedback_loop.ipynb:213-240]()

### Feedback Storage and Retrieval

#### Storage Implementation

```mermaid
graph LR
    FBDict["Feedback Dictionary"]
    StoreFunc["store_feedback()"]
    JSONFile["data/feedback_data.json<br/>Newline-delimited JSON"]
    
    FBDict --> StoreFunc
    StoreFunc -->|"json.dump() + write('\\n')"| JSONFile
```

The storage function uses append mode to enable concurrent writes and maintain a complete history without requiring full file rewrites.

#### Loading Implementation

The `load_feedback_data()` function [all_rag_techniques/retrieval_with_feedback_loop.ipynb:255-264]() reads all feedback entries:

```python
def load_feedback_data():
    feedback_data = []
    try:
        with open("data/feedback_data.json", "r") as f:
            for line in f:
                feedback_data.append(json.loads(line.strip()))
    except FileNotFoundError:
        print("No feedback data file found. Starting with empty feedback.")
    return feedback_data
```

The newline-delimited format enables streaming reads for large feedback histories and graceful handling of missing files.

Sources: [all_rag_techniques/retrieval_with_feedback_loop.ipynb:236-264]()

## Relevance Score Adjustment

The `adjust_relevance_scores()` function [all_rag_techniques/retrieval_with_feedback_loop.ipynb:279-325]() implements real-time document re-ranking based on accumulated feedback. This process runs for each new query to incorporate learnings from previous interactions.

### Relevance Adjustment Flow

```mermaid
graph TB
    subgraph "Input"
        CurrQuery["Current Query"]
        Docs["Retrieved Documents<br/>from retriever.get_relevant_documents()"]
        FBData["Loaded Feedback Data<br/>from load_feedback_data()"]
    end
    
    subgraph "LLM Relevance Evaluation"
        PromptTpl["PromptTemplate<br/>relevance_prompt"]
        Input["Input Dictionary<br/>{query, feedback_query,<br/>doc_content, feedback_response}"]
        Chain["relevance_chain<br/>= prompt | llm.with_structured_output(Response)"]
        Result["Response.answer<br/>'Yes' or 'No'"]
    end
    
    subgraph "Score Adjustment"
        Filter["Filter relevant_feedback<br/>where answer == 'yes'"]
        AvgCalc["avg_relevance = sum(f['relevance'])<br/>/ len(relevant_feedback)"]
        Adjust["doc.metadata['relevance_score']<br/>*= (avg_relevance / 3)"]
    end
    
    subgraph "Output"
        Sort["sorted(docs,<br/>key=relevance_score,<br/>reverse=True)"]
        RankedDocs["Re-ranked Documents"]
    end
    
    CurrQuery --> PromptTpl
    Docs --> PromptTpl
    FBData --> PromptTpl
    
    PromptTpl --> Input
    Input --> Chain
    Chain --> Result
    
    Result --> Filter
    Filter --> AvgCalc
    AvgCalc --> Adjust
    
    Adjust --> Sort
    Sort --> RankedDocs
```

Sources: [all_rag_techniques/retrieval_with_feedback_loop.ipynb:279-325]()

### LLM-Based Relevance Evaluation

The system uses a structured output approach with Pydantic models to ensure reliable parsing of LLM responses:

```python
class Response(BaseModel):
    answer: str = Field(..., title="The answer to the question. The options can be only 'Yes' or 'No'")
```

The relevance prompt [all_rag_techniques/retrieval_with_feedback_loop.ipynb:284-296]() evaluates whether past feedback applies to the current query by comparing:
- Current query vs. feedback query
- Document content (truncated to 1000 chars)
- Feedback response text

This evaluation determines if a feedback entry is contextually relevant to the current retrieval scenario.

### Score Adjustment Formula

For documents with relevant feedback, the system adjusts their relevance scores using:

```
adjusted_score = original_score × (avg_relevance / 3)
```

Where:
- `avg_relevance` is the mean of relevance ratings (1-5 scale) from applicable feedback
- Division by 3 treats 3 as a neutral rating (no adjustment)
- Ratings > 3 boost document scores
- Ratings < 3 penalize document scores

Sources: [all_rag_techniques/retrieval_with_feedback_loop.ipynb:279-325]()

## Index Fine-Tuning

The `fine_tune_index()` function [all_rag_techniques/retrieval_with_feedback_loop.ipynb:340-358]() performs periodic updates to the vector store by incorporating high-quality query-response pairs as additional documents. This is distinct from real-time score adjustment—it permanently enhances the retrieval corpus.

### Fine-Tuning Process

```mermaid
graph TB
    subgraph "Input"
        FBData["Feedback Data<br/>load_feedback_data()"]
        OrigText["Original Content<br/>from read_pdf_to_string()"]
    end
    
    subgraph "Quality Filtering"
        Filter["Filter where<br/>relevance >= 4 AND<br/>quality >= 4"]
        GoodResp["good_responses list"]
    end
    
    subgraph "Text Augmentation"
        Combine["combined_text =<br/>query + ' ' + response"]
        AddTexts["additional_texts list"]
        Join["' '.join(additional_texts)"]
    end
    
    subgraph "Index Rebuild"
        Concat["all_texts =<br/>texts + additional_texts"]
        Encode["encode_from_string(all_texts)"]
        NewVS["new_vectorstore<br/>FAISS index"]
    end
    
    subgraph "Deployment"
        Update["retriever =<br/>new_vectorstore.as_retriever()"]
    end
    
    FBData --> Filter
    Filter --> GoodResp
    GoodResp --> Combine
    Combine --> AddTexts
    AddTexts --> Join
    
    OrigText --> Concat
    Join --> Concat
    Concat --> Encode
    Encode --> NewVS
    NewVS --> Update
```

Sources: [all_rag_techniques/retrieval_with_feedback_loop.ipynb:340-358]()

### Quality Thresholds

The system filters feedback entries using dual criteria:

| Metric | Threshold | Rationale |
|--------|-----------|-----------|
| Relevance | ≥ 4 | Only incorporate highly relevant responses |
| Quality | ≥ 4 | Ensure added content maintains high standards |

These thresholds prevent low-quality or off-topic responses from contaminating the vector store.

### Text Combination Strategy

For each high-quality feedback entry, the system creates a combined document by concatenating:
1. The original query
2. A space separator
3. The generated response

This query-response pair format enables the system to retrieve relevant information when users ask similar questions in the future. The concatenated format ensures both query semantics and answer content are embedded together.

Sources: [all_rag_techniques/retrieval_with_feedback_loop.ipynb:340-358]()

## Implementation Workflow

### Initial System Setup

The system initialization follows this sequence [all_rag_techniques/retrieval_with_feedback_loop.ipynb:192-198]():

1. **Document Loading**: `read_pdf_to_string(path)` extracts text from PDF
2. **Vector Store Creation**: `encode_from_string(content)` creates FAISS index with OpenAI embeddings
3. **Retriever Configuration**: `vectorstore.as_retriever()` initializes retriever
4. **LLM Setup**: `ChatOpenAI(temperature=0, model_name="gpt-4o", max_tokens=4000)`
5. **QA Chain Creation**: `RetrievalQA.from_chain_type(llm, retriever=retriever)`

### Query-Response-Feedback Cycle

```mermaid
sequenceDiagram
    participant User
    participant System
    participant QAChain as "RetrievalQA Chain"
    participant Store as "feedback_data.json"
    participant Adjuster as "adjust_relevance_scores()"
    
    User->>System: Submit query
    System->>QAChain: qa_chain(query)
    QAChain-->>System: response
    System-->>User: Display response
    
    User->>System: Provide feedback<br/>(relevance, quality)
    System->>System: get_user_feedback()
    System->>Store: store_feedback()
    
    Note over System,Adjuster: For next query
    
    User->>System: Submit new query
    System->>Store: load_feedback_data()
    System->>System: retriever.get_relevant_documents()
    System->>Adjuster: adjust_relevance_scores()
    Adjuster->>Adjuster: LLM relevance check
    Adjuster->>Adjuster: Score adjustment
    Adjuster-->>System: Re-ranked documents
    System->>QAChain: qa_chain() with adjusted docs
    QAChain-->>User: Improved response
```

Sources: [all_rag_techniques/retrieval_with_feedback_loop.ipynb:369-395]()

### Demonstration Example

The notebook demonstrates the full workflow [all_rag_techniques/retrieval_with_feedback_loop.ipynb:369-395]():

```python
query = "What is the greenhouse effect?"

# Get response from RAG system
response = qa_chain(query)["result"]

relevance = 5
quality = 5

# Collect feedback
feedback = get_user_feedback(query, response, relevance, quality)

# Store feedback
store_feedback(feedback)

# Adjust relevance scores for future retrievals
docs = retriever.get_relevant_documents(query)
adjusted_docs = adjust_relevance_scores(query, docs, load_feedback_data())

# Update the retriever with adjusted docs
retriever.search_kwargs['k'] = len(adjusted_docs)
retriever.search_kwargs['docs'] = adjusted_docs
```

### Periodic Fine-Tuning Schedule

The fine-tuning process runs on a periodic schedule [all_rag_techniques/retrieval_with_feedback_loop.ipynb:406-413]():

```python
# Periodically (e.g., daily or weekly), fine-tune the index
new_vectorstore = fine_tune_index(load_feedback_data(), content)
retriever = new_vectorstore.as_retriever()
```

This schedule balances system improvement against computational cost. Organizations typically run fine-tuning:
- Daily for high-traffic applications
- Weekly for moderate usage
- On-demand after accumulating significant feedback

Sources: [all_rag_techniques/retrieval_with_feedback_loop.ipynb:369-413]()

## Configuration and Parameters

### Feedback Rating Scale

The system uses a 1-5 integer scale for both relevance and quality ratings:

| Rating | Interpretation |
|--------|----------------|
| 1 | Very poor / Not relevant |
| 2 | Below average |
| 3 | Neutral / Acceptable |
| 4 | Good / Relevant |
| 5 | Excellent / Highly relevant |

The neutral point of 3 is used in the score adjustment formula as the baseline for determining positive or negative adjustments.

### LLM Configuration

| Component | Model | Temperature | Max Tokens | Purpose |
|-----------|-------|-------------|------------|---------|
| Response Generation | gpt-4o | 0 | 4000 | Consistent, factual responses |
| Relevance Evaluation | gpt-4o | 0 | 4000 | Deterministic feedback matching |

Temperature is set to 0 for both components to ensure consistent, reproducible results in production deployments.

### Document Processing Parameters

The relevance checker truncates document content to 1000 characters [all_rag_techniques/retrieval_with_feedback_loop.ipynb:310]() when evaluating feedback relevance:

```python
"doc_content": doc.page_content[:1000]
```

This truncation:
- Reduces token costs for LLM evaluation calls
- Focuses on the most salient content from each chunk
- Enables faster processing of large document sets

Sources: [all_rag_techniques/retrieval_with_feedback_loop.ipynb:192-198](), [all_rag_techniques/retrieval_with_feedback_loop.ipynb:279-325]()

## Benefits and Trade-offs

### Advantages

1. **Continuous Improvement**: System performance improves with each user interaction through accumulated feedback
2. **Personalization**: Adapts to user preferences and domain-specific relevance patterns over time
3. **Quality Control**: Low-relevance responses are automatically deprioritized in future retrievals
4. **Knowledge Augmentation**: High-quality query-response pairs permanently enhance the retrieval corpus

### Computational Considerations

| Operation | Frequency | Cost Driver | Mitigation |
|-----------|-----------|-------------|------------|
| Feedback Storage | Per query | File I/O | Append-only writes are fast |
| Relevance Check | Per query | LLM API calls | Truncate docs to 1000 chars |
| Score Adjustment | Per query | O(n×m) comparisons | Filter feedback by LLM first |
| Index Fine-tuning | Periodic | Vector re-encoding | Run during low-traffic periods |

The LLM-based relevance checking in `adjust_relevance_scores()` makes multiple API calls (one per document per feedback entry), which can become expensive at scale. Organizations should monitor API costs and consider implementing:
- Caching for repeated query-feedback-document combinations
- Batch processing for relevance evaluations
- Sampling strategies for large feedback histories

Sources: [all_rag_techniques/retrieval_with_feedback_loop.ipynb:1-449]()

## Integration Points

### Data Dependencies

The system requires access to:
- `data/Understanding_Climate_Change.pdf`: Source document for RAG system
- `data/feedback_data.json`: Persistent feedback storage
- `helper_functions.py`: Utilities for PDF reading and encoding
- `evaluation/evalute_rag.py`: RAG evaluation utilities

### External Services

- OpenAI API: Used for embeddings (`text-embedding-ada-002` via `encode_from_string()`), response generation (`gpt-4o`), and feedback evaluation (`gpt-4o`)
- FAISS: Vector similarity search (via LangChain's `FAISS` wrapper)

### Framework Components

The implementation leverages LangChain components:
- `langchain_openai.ChatOpenAI`: LLM interface
- `langchain.chains.RetrievalQA`: QA chain orchestration
- `PromptTemplate`: Structured prompts for relevance checking
- `BaseModel` from Pydantic: Structured output parsing

Sources: [all_rag_techniques/retrieval_with_feedback_loop.ipynb:120-145](), [all_rag_techniques/retrieval_with_feedback_loop.ipynb:155-168]()

---

# Page: Graph-Based RAG Architectures

# Graph-Based RAG Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_rag_techniques/graph_rag.ipynb](all_rag_techniques/graph_rag.ipynb)
- [all_rag_techniques/raptor.ipynb](all_rag_techniques/raptor.ipynb)
- [all_rag_techniques/reranking.ipynb](all_rag_techniques/reranking.ipynb)

</details>



## Purpose and Scope

This page documents advanced RAG architectures that use graph structures to represent and navigate knowledge relationships. It covers:
- **GraphRAG**: Explicit knowledge graphs with concept-based edges and Dijkstra-like traversal
- **RAPTOR**: Hierarchical tree structures built through recursive summarization and clustering

For basic retrieval methods, see [Advanced Retrieval Methods](#5). For iterative refinement approaches, see [Iterative and Feedback-Driven RAG](#6). For self-correcting systems, see [Self-Correcting RAG Systems](#8).

---

## Overview of Graph-Based Approaches

Graph-based RAG architectures move beyond flat vector similarity search by creating structured representations of document relationships. Two primary approaches exist in this codebase:

| Approach | Structure | Edge Semantics | Traversal Method | Primary Use Case |
|----------|-----------|----------------|------------------|------------------|
| **GraphRAG** | Undirected graph | Similarity + shared concepts | Priority queue (Dijkstra-like) | Multi-hop reasoning across related chunks |
| **RAPTOR** | Hierarchical tree | Parent-child (summary-detail) | Top-down level traversal | Multi-scale information retrieval |

Both architectures leverage the FAISS vector store for efficient similarity search while adding graph structure for intelligent navigation.

Sources: [all_rag_techniques/graph_rag.ipynb:1-81](), [all_rag_techniques/raptor.ipynb:1-59]()

---

## GraphRAG Architecture

GraphRAG creates an explicit knowledge graph where nodes represent text chunks and edges encode both semantic similarity and shared conceptual relationships. The system uses NetworkX for graph operations and spaCy for concept extraction.

### System Architecture

```mermaid
graph TB
    subgraph Input["Input Processing"]
        PDF["PDF Documents"]
        Loader["PyPDFLoader"]
        DocProc["DocumentProcessor"]
        Splitter["RecursiveCharacterTextSplitter<br/>chunk_size=1000<br/>chunk_overlap=200"]
    end
    
    subgraph GraphBuild["Knowledge Graph Construction"]
        KG["KnowledgeGraph"]
        Nodes["_add_nodes()<br/>Creates graph nodes"]
        Embed["_create_embeddings()<br/>OpenAIEmbeddings"]
        Concepts["_extract_concepts()<br/>spaCy NER + LLM"]
        Edges["_add_edges()<br/>similarity_threshold=0.8"]
        Weight["_calculate_edge_weight()<br/>alpha=0.7, beta=0.3"]
    end
    
    subgraph Storage["Vector Storage"]
        FAISS["FAISS.from_documents()"]
        VectorStore["VectorStore"]
    end
    
    subgraph Query["Query Processing"]
        QE["QueryEngine"]
        Retrieve["_retrieve_relevant_documents()<br/>ContextualCompressionRetriever"]
        Expand["_expand_context()<br/>Dijkstra-like traversal"]
        PriorityQ["heapq priority queue"]
        Check["_check_answer()<br/>AnswerCheck.is_complete"]
    end
    
    subgraph Viz["Visualization"]
        Vis["Visualizer"]
        Trav["visualize_traversal()<br/>NetworkX spring_layout"]
    end
    
    PDF --> Loader
    Loader --> DocProc
    DocProc --> Splitter
    Splitter --> KG
    Splitter --> FAISS
    
    KG --> Nodes
    Nodes --> Embed
    Embed --> Concepts
    Concepts --> Edges
    Edges --> Weight
    
    FAISS --> VectorStore
    
    VectorStore --> QE
    KG --> QE
    QE --> Retrieve
    Retrieve --> Expand
    Expand --> PriorityQ
    PriorityQ --> Check
    
    QE --> Vis
    KG --> Trav
```

Sources: [all_rag_techniques/graph_rag.ipynb:210-267](), [all_rag_techniques/graph_rag.ipynb:288-483](), [all_rag_techniques/graph_rag.ipynb:521-779]()

### Core Classes and Their Roles

#### DocumentProcessor

The `DocumentProcessor` class handles initial document processing and embedding generation.

```mermaid
classDiagram
    class DocumentProcessor {
        +RecursiveCharacterTextSplitter text_splitter
        +OpenAIEmbeddings embeddings
        +process_documents(documents) tuple
        +create_embeddings_batch(texts, batch_size) ndarray
        +compute_similarity_matrix(embeddings) ndarray
    }
```

**Key methods:**
- `process_documents()`: Splits documents and creates FAISS vector store
- `create_embeddings_batch()`: Batches embedding requests (default batch_size=32)
- `compute_similarity_matrix()`: Computes cosine similarity for all embeddings

Sources: [all_rag_techniques/graph_rag.ipynb:210-267]()

#### KnowledgeGraph

The `KnowledgeGraph` class builds the graph structure using NetworkX, with concept extraction via spaCy and LLM.

```mermaid
graph TB
    subgraph ConceptExtraction["Concept Extraction Pipeline"]
        Content["Chunk Content"]
        SpaCy["spacy.load('en_core_web_sm')<br/>Named Entity Recognition"]
        Entities["Named Entities:<br/>PERSON, ORG, GPE, WORK_OF_ART"]
        LLM["LLM with structured output<br/>Concepts.concepts_list"]
        GeneralConcepts["General Concepts"]
        Lemma["WordNetLemmatizer<br/>_lemmatize_concept()"]
        Cache["concept_cache dict"]
    end
    
    subgraph EdgeCalculation["Edge Weight Calculation"]
        Sim["Cosine Similarity Score"]
        Shared["Shared Concepts Count"]
        Formula["alpha * similarity +<br/>beta * normalized_shared<br/>alpha=0.7, beta=0.3"]
        Threshold["edges_threshold = 0.8"]
    end
    
    Content --> SpaCy
    SpaCy --> Entities
    Content --> LLM
    LLM --> GeneralConcepts
    Entities --> Lemma
    GeneralConcepts --> Lemma
    Lemma --> Cache
    
    Cache --> Shared
    Sim --> Formula
    Shared --> Formula
    Formula --> Threshold
```

**Key attributes:**
- `graph`: NetworkX Graph instance storing nodes and edges
- `lemmatizer`: WordNetLemmatizer for concept normalization
- `concept_cache`: Dictionary caching extracted concepts to avoid redundant LLM calls
- `nlp`: spaCy model for NER
- `edges_threshold`: Similarity threshold (0.8) for edge creation

**Key methods:**
- `build_graph()`: Orchestrates the complete graph construction pipeline
- `_extract_concepts_and_entities()`: Combines spaCy NER with LLM concept extraction
- `_add_edges()`: Creates edges for node pairs exceeding similarity threshold
- `_calculate_edge_weight()`: Combines similarity (alpha=0.7) and shared concepts (beta=0.3)

Sources: [all_rag_techniques/graph_rag.ipynb:288-483]()

#### QueryEngine with Dijkstra-like Traversal

The `QueryEngine` implements intelligent graph traversal using a modified Dijkstra's algorithm.

```mermaid
graph TB
    subgraph Init["Initialization"]
        Query["User Query"]
        VectorRet["Vector Store<br/>similarity_search()"]
        InitDocs["Top-k Relevant Documents"]
        MapNodes["Map docs to graph nodes<br/>by content matching"]
        PQ["Initialize priority queue<br/>heapq with 1/similarity_score"]
    end
    
    subgraph Traversal["Graph Traversal Loop"]
        Pop["heapq.heappop()<br/>Get highest priority node"]
        AddContext["Add node content<br/>to expanded_context"]
        CheckAns["_check_answer()<br/>AnswerCheck.is_complete"]
        Complete{"Answer<br/>Complete?"}
        ProcessConcepts["Process node concepts<br/>Add to visited_concepts"]
        Neighbors["Explore graph.neighbors()"]
        CalcDist["distance = current_priority +<br/>1/edge_weight"]
        UpdateQ["Update distances dict<br/>heapq.heappush()"]
    end
    
    subgraph Output["Answer Generation"]
        FinalCheck{"Answer<br/>Found?"}
        GenAnswer["PromptTemplate +<br/>LLM.invoke()"]
        Return["Return answer,<br/>traversal_path,<br/>filtered_content"]
    end
    
    Query --> VectorRet
    VectorRet --> InitDocs
    InitDocs --> MapNodes
    MapNodes --> PQ
    
    PQ --> Pop
    Pop --> AddContext
    AddContext --> CheckAns
    CheckAns --> Complete
    Complete -->|Yes| FinalCheck
    Complete -->|No| ProcessConcepts
    ProcessConcepts --> Neighbors
    Neighbors --> CalcDist
    CalcDist --> UpdateQ
    UpdateQ --> Pop
    
    FinalCheck -->|Yes| Return
    FinalCheck -->|No| GenAnswer
    GenAnswer --> Return
```

**Traversal algorithm details** ([all_rag_techniques/graph_rag.ipynb:563-722]()):

1. **Initialization**: 
   - Retrieves top-k documents via `ContextualCompressionRetriever`
   - Maps documents to graph nodes by content matching
   - Initializes priority queue with `priority = 1/similarity_score`
   - Maintains `distances` dict tracking best path to each node

2. **Dijkstra-like exploration**:
   - Always processes highest priority (lowest distance) node first
   - Adds node content to `expanded_context`
   - Checks if context provides complete answer via `AnswerCheck` Pydantic model
   - Processes concepts and explores neighbors only if new concepts found
   - Updates neighbor priorities: `distance = current_priority + (1/edge_weight)`
   - Higher edge weights (stronger connections) result in lower distance increases

3. **Termination**:
   - Stops when complete answer found OR priority queue exhausted
   - Generates final answer using accumulated context if no early termination

**Key differences from standard Dijkstra**:
- Uses inverse weights (1/edge_weight) to favor strong connections
- Incorporates concept novelty checks to avoid redundant exploration
- Includes incremental answer completeness checking
- Prioritizes information density over shortest path

Sources: [all_rag_techniques/graph_rag.ipynb:521-779]()

#### Visualizer

The `Visualizer` class creates visual representations of the knowledge graph and traversal paths.

**Key methods:**
- `visualize_traversal()`: Uses NetworkX spring_layout and matplotlib
- Displays edge weights as color gradients
- Highlights traversal path with curved dashed arrows
- Marks start node (green) and end node (coral)

Sources: [all_rag_techniques/graph_rag.ipynb:800-932]()

### GraphRAG Orchestration

The main `GraphRAG` class coordinates all components:

```mermaid
sequenceDiagram
    participant User
    participant GraphRAG
    participant DocProc as DocumentProcessor
    participant KG as KnowledgeGraph
    participant QE as QueryEngine
    participant Viz as Visualizer
    
    User->>GraphRAG: process_documents(documents)
    GraphRAG->>DocProc: process_documents()
    DocProc-->>GraphRAG: splits, vector_store
    GraphRAG->>KG: build_graph(splits, llm, embeddings)
    Note over KG: Extract concepts<br/>Build edges<br/>Calculate weights
    GraphRAG->>QE: Initialize QueryEngine(vector_store, KG, llm)
    
    User->>GraphRAG: query(query_string)
    GraphRAG->>QE: query()
    Note over QE: Retrieve relevant docs<br/>Expand context<br/>Dijkstra traversal<br/>Check answer completeness
    QE-->>GraphRAG: response, traversal_path, filtered_content
    GraphRAG->>Viz: visualize_traversal(graph, traversal_path)
    Viz-->>User: Display visualization
    GraphRAG-->>User: Return response
```

**Initialization** ([all_rag_techniques/graph_rag.ipynb:948-967]()):
- `llm`: ChatOpenAI(model_name="gpt-4o-mini", temperature=0)
- `embedding_model`: OpenAIEmbeddings()
- `document_processor`: DocumentProcessor instance
- `knowledge_graph`: KnowledgeGraph instance
- `query_engine`: Initialized after document processing
- `visualizer`: Visualizer instance

Sources: [all_rag_techniques/graph_rag.ipynb:948-1001]()

---

## RAPTOR Architecture

RAPTOR (Recursive Abstractive Processing and Thematic Organization for Retrieval) creates a hierarchical tree structure through iterative clustering and summarization, storing all levels in a single FAISS vectorstore.

### System Architecture

```mermaid
graph TB
    subgraph TreeBuild["Tree Building Process"]
        Docs["Original Documents<br/>Level 0"]
        Embed1["embed_texts()<br/>OpenAIEmbeddings"]
        Cluster1["perform_clustering()<br/>GaussianMixture<br/>n_components=min(10, len/2)"]
        Summary1["summarize_texts()<br/>LLM per cluster"]
        Level1["Level 1 Summaries"]
        
        Embed2["embed_texts()"]
        Cluster2["perform_clustering()"]
        Summary2["summarize_texts()"]
        Level2["Level 2 Summaries"]
        
        Stop{"Reached<br/>single summary<br/>or max_levels?"}
    end
    
    subgraph Storage["Unified Vectorstore"]
        AllTexts["Combine all levels"]
        AllEmbeds["All embeddings"]
        AllMeta["Metadata:<br/>level, origin,<br/>parent_id, child_ids"]
        FAISS["FAISS.from_documents()"]
    end
    
    subgraph Retrieval["Hierarchical Retrieval"]
        Query["User Query"]
        TopLevel["Start at max_level"]
        Retrieve["similarity_search<br/>filter by level"]
        GetChildren["Extract child_ids<br/>from metadata"]
        NextLevel["Retrieve from<br/>level - 1"]
        Compress["ContextualCompressionRetriever<br/>LLMChainExtractor"]
    end
    
    Docs --> Embed1
    Embed1 --> Cluster1
    Cluster1 --> Summary1
    Summary1 --> Level1
    
    Level1 --> Embed2
    Embed2 --> Cluster2
    Cluster2 --> Summary2
    Summary2 --> Level2
    
    Level2 --> Stop
    Stop -->|No| Embed2
    Stop -->|Yes| AllTexts
    
    Docs --> AllTexts
    Level1 --> AllTexts
    Level2 --> AllTexts
    AllTexts --> AllEmbeds
    AllEmbeds --> AllMeta
    AllMeta --> FAISS
    
    Query --> TopLevel
    TopLevel --> Retrieve
    Retrieve --> GetChildren
    GetChildren --> NextLevel
    NextLevel --> Compress
```

Sources: [all_rag_techniques/raptor.ipynb:1-59](), [all_rag_techniques/raptor.ipynb:231-282]()

### Core Functions and Workflow

#### Tree Building with Metadata

The `build_raptor_tree()` function creates the hierarchical structure with parent-child relationships:

```mermaid
graph TB
    subgraph Level0["Level 0: Original Documents"]
        D1["Doc 1<br/>metadata: level=0, origin='original'"]
        D2["Doc 2<br/>metadata: level=0, origin='original'"]
        D3["Doc 3<br/>metadata: level=0, origin='original'"]
        D4["Doc 4<br/>metadata: level=0, origin='original'"]
    end
    
    subgraph Cluster["Clustering"]
        GMM["GaussianMixture<br/>n_components = min(10, len//2)"]
        C1["Cluster 0:<br/>D1, D2"]
        C2["Cluster 1:<br/>D3, D4"]
    end
    
    subgraph Level1["Level 1: Cluster Summaries"]
        S1["Summary 0<br/>metadata: level=1,<br/>child_ids=[D1.id, D2.id],<br/>id='summary_1_0'"]
        S2["Summary 1<br/>metadata: level=1,<br/>child_ids=[D3.id, D4.id],<br/>id='summary_1_1'"]
    end
    
    subgraph NextIteration["Iteration Continues"]
        Recurse["If len(summaries) > 1:<br/>Repeat clustering<br/>Create Level 2"]
    end
    
    D1 --> GMM
    D2 --> GMM
    D3 --> GMM
    D4 --> GMM
    
    GMM --> C1
    GMM --> C2
    
    C1 --> S1
    C2 --> S2
    
    S1 --> Recurse
    S2 --> Recurse
```

**Key implementation details** ([all_rag_techniques/raptor.ipynb:231-282]()):

1. **Metadata structure**:
   - `level`: Integer indicating tree level (0 = original documents)
   - `origin`: String describing document source (e.g., "summary_of_cluster_2_level_1")
   - `parent_id`: Reference to parent node (None for level 0)
   - `child_ids`: List of child node IDs (for summaries)
   - `id`: Unique identifier (format: "summary_{level}_{cluster}")

2. **Clustering parameters**:
   - Uses `GaussianMixture` from scikit-learn
   - `n_clusters = min(10, len(current_texts) // 2)`
   - Ensures at least 2 texts per cluster on average

3. **Stopping condition**:
   - Reaches single summary OR
   - Reaches `max_levels` (default=3)

4. **Output**: Dictionary mapping level indices to DataFrames containing:
   - `text`: Document/summary content
   - `embedding`: Vector embedding
   - `cluster`: Cluster assignment
   - `metadata`: Full metadata dict

Sources: [all_rag_techniques/raptor.ipynb:231-282]()

#### Vectorstore Construction

The `build_vectorstore()` function creates a unified FAISS index containing all tree levels:

**Process** ([all_rag_techniques/raptor.ipynb:297-315]()):
1. Iterate through all levels in `tree_results`
2. Extract texts, embeddings, and metadata from each DataFrame
3. Create `Document` objects with `page_content` and `metadata`
4. Build single FAISS index via `FAISS.from_documents()`

**Key advantage**: Single similarity search retrieves from all abstraction levels simultaneously, allowing the retrieval strategy to decide which levels to use.

Sources: [all_rag_techniques/raptor.ipynb:297-315]()

#### Retrieval Strategies

RAPTOR implements two complementary retrieval strategies:

**1. Tree Traversal Retrieval** ([all_rag_techniques/raptor.ipynb:330-359]()):

```mermaid
graph TB
    subgraph TreeTraversal["tree_traversal_retrieval()"]
        Start["Start at max_level"]
        Search["similarity_search_by_vector<br/>filter: metadata['level'] == level<br/>and id in parent_ids"]
        GetDocs["Get top-k documents"]
        ExtractChildren["Extract child_ids<br/>from retrieved docs"]
        CheckLevel{"level == 0?"}
        RecurseDown["Call retrieve_level()<br/>with level-1 and child_ids"]
        Combine["Combine docs from<br/>all levels"]
    end
    
    Start --> Search
    Search --> GetDocs
    GetDocs --> CheckLevel
    CheckLevel -->|No| ExtractChildren
    ExtractChildren --> RecurseDown
    RecurseDown --> Combine
    CheckLevel -->|Yes| Combine
```

This strategy follows the tree structure, ensuring retrieved documents are semantically connected through parent-child relationships.

**2. Hierarchical Retrieval** ([all_rag_techniques/raptor.ipynb:407-429]()):

```mermaid
graph TB
    subgraph HierarchicalRetrieval["hierarchical_retrieval()"]
        Init["Start: level = max_level"]
        Retrieve["retriever.get_relevant_documents()<br/>filter: metadata['level'] == level"]
        Collect["Collect documents"]
        CheckLevel{"level > 0?"}
        ExtractChildren["Extract child_ids"]
        ModQuery["Append to query:<br/>AND id:(child_id1 OR child_id2...)"]
        Decrement["level = level - 1"]
        Loop["Continue loop"]
        Done["Return all_retrieved_docs"]
    end
    
    Init --> Retrieve
    Retrieve --> Collect
    Collect --> CheckLevel
    CheckLevel -->|Yes| ExtractChildren
    ExtractChildren --> ModQuery
    ModQuery --> Decrement
    Decrement --> Loop
    Loop --> Retrieve
    CheckLevel -->|No| Done
```

This strategy starts at the highest abstraction level and progressively retrieves more detailed information by following child relationships.

**Contextual Compression** ([all_rag_techniques/raptor.ipynb:374-392]()):

Both strategies benefit from `ContextualCompressionRetriever`:
- Uses `LLMChainExtractor.from_llm()` to extract relevant portions
- Custom prompt focuses extraction on query-relevant information
- Reduces noise in final context passed to generation

Sources: [all_rag_techniques/raptor.ipynb:330-429]()

#### Query Processing Pipeline

The `raptor_query()` function orchestrates the complete retrieval and generation process:

```mermaid
sequenceDiagram
    participant User
    participant RQ as raptor_query()
    participant HR as hierarchical_retrieval()
    participant Retriever as ContextualCompressionRetriever
    participant LLM as ChatOpenAI
    
    User->>RQ: query string
    RQ->>HR: query, retriever, max_level
    
    loop For each level (max to 0)
        HR->>Retriever: get_relevant_documents(query, filter=level)
        Retriever-->>HR: level_docs
        HR->>HR: Extract child_ids
        HR->>HR: Modify query to include child_ids
    end
    
    HR-->>RQ: all_retrieved_docs
    
    RQ->>RQ: Combine docs into context
    RQ->>LLM: PromptTemplate + context + question
    LLM-->>RQ: Generated answer
    
    RQ->>RQ: Build result dict:<br/>query, retrieved_documents,<br/>context_used, answer
    RQ-->>User: result
```

**Result structure** ([all_rag_techniques/raptor.ipynb:444-483]()):
```python
{
    "query": str,
    "retrieved_documents": List[Dict],  # With metadata including tree level
    "num_docs_retrieved": int,
    "context_used": str,
    "answer": str,
    "model_used": str
}
```

Each retrieved document includes:
- `index`: Position in retrieval ranking
- `content`: Document text
- `metadata`: Full metadata including `level`, `origin`, `child_ids`
- `similarity_score`: Relevance score

Sources: [all_rag_techniques/raptor.ipynb:444-507]()

### Helper Functions

**Embedding and clustering utilities** ([all_rag_techniques/raptor.ipynb:174-214]()):
- `extract_text()`: Handles both strings and `AIMessage` objects
- `embed_texts()`: Batches OpenAI embedding requests
- `perform_clustering()`: Wraps `GaussianMixture` with logging
- `summarize_texts()`: Uses LLM to generate cluster summaries
- `visualize_clusters()`: PCA reduction for 2D visualization

Sources: [all_rag_techniques/raptor.ipynb:174-214]()

---

## Comparison: GraphRAG vs RAPTOR

| Aspect | GraphRAG | RAPTOR |
|--------|----------|---------|
| **Structure** | Undirected graph with weighted edges | Hierarchical tree with parent-child links |
| **Node semantics** | Text chunks (uniform level) | Mixed: original docs + summaries at multiple levels |
| **Edge semantics** | Similarity (α=0.7) + shared concepts (β=0.3) | Parent-child relationships (summary↔detail) |
| **Graph library** | NetworkX `Graph()` | Implicit via metadata (stored in FAISS) |
| **Concept extraction** | spaCy NER + LLM-based extraction | Not used (relies on clustering) |
| **Clustering** | None (flat structure) | `GaussianMixture` at each level |
| **Traversal** | Dijkstra-like with priority queue | Top-down level traversal |
| **Storage** | FAISS for vectors + NetworkX for graph | Single FAISS index with level-tagged metadata |
| **Retrieval start** | Initial vector search → expand via graph | Highest abstraction level → drill down |
| **Stopping condition** | Answer completeness check | Fixed retrieval strategy |
| **Best for** | Multi-hop reasoning, concept-connected information | Multi-scale queries, broad-to-specific exploration |

Sources: [all_rag_techniques/graph_rag.ipynb:1-81](), [all_rag_techniques/raptor.ipynb:1-59]()

---

## Implementation Patterns and Code Reuse

### Shared Infrastructure

Both architectures leverage common components from the RAG ecosystem:

```mermaid
graph TB
    subgraph Shared["Shared Components"]
        FAISS["FAISS<br/>Primary vector store"]
        OpenAIEmbed["OpenAIEmbeddings<br/>text-embedding-ada-002"]
        ChatOpenAI["ChatOpenAI<br/>gpt-4o-mini"]
        RecursiveSplit["RecursiveCharacterTextSplitter<br/>chunk_size=1000"]
        ContextComp["ContextualCompressionRetriever<br/>LLMChainExtractor"]
        PyPDF["PyPDFLoader"]
    end
    
    subgraph GraphRAGOnly["GraphRAG-Specific"]
        NetworkX["NetworkX Graph"]
        SpaCy["spaCy NER<br/>en_core_web_sm"]
        WordNet["WordNetLemmatizer"]
        Matplotlib["matplotlib visualization"]
    end
    
    subgraph RAPTOROnly["RAPTOR-Specific"]
        GMM["GaussianMixture<br/>scikit-learn"]
        PCA["PCA visualization"]
        Pandas["pandas DataFrames"]
    end
    
    Shared -.-> GraphRAGOnly
    Shared -.-> RAPTOROnly
```

**Package dependencies:**

GraphRAG ([all_rag_techniques/graph_rag.ipynb:108-109]()):
```
faiss-cpu futures langchain langchain-openai matplotlib 
networkx nltk numpy python-dotenv scikit-learn spacy tqdm
```

RAPTOR ([all_rag_techniques/raptor.ipynb:86-88]()):
```
faiss-cpu langchain langchain-openai matplotlib numpy 
pandas python-dotenv scikit-learn
```

Sources: [all_rag_techniques/graph_rag.ipynb:108-195](), [all_rag_techniques/raptor.ipynb:86-139]()

### Pydantic Models for Structured Output

Both implementations use Pydantic models with LangChain's `with_structured_output()` for reliable LLM responses:

**GraphRAG models** ([all_rag_techniques/graph_rag.ipynb:283-286](), [all_rag_techniques/graph_rag.ipynb:515-518]()):
```python
class Concepts(BaseModel):
    concepts_list: List[str] = Field(description="List of concepts")

class AnswerCheck(BaseModel):
    is_complete: bool = Field(description="Whether the current context provides a complete answer")
    answer: str = Field(description="The current answer based on the context, if any")
```

Usage pattern:
```python
concept_chain = concept_extraction_prompt | llm.with_structured_output(Concepts)
answer_check_chain = answer_check_prompt | llm.with_structured_output(AnswerCheck)
```

This pattern ensures type-safe LLM responses and eliminates parsing errors.

Sources: [all_rag_techniques/graph_rag.ipynb:283-286](), [all_rag_techniques/graph_rag.ipynb:515-518]()

### Document Loading and Chunking

Standard pattern across both architectures:

```python
loader = PyPDFLoader(path)
documents = loader.load()
text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
splits = text_splitter.split_documents(documents)
```

**Note**: RAPTOR extracts text content ([all_rag_techniques/raptor.ipynb:560-562]()):
```python
texts = [doc.page_content for doc in documents]
```

Sources: [all_rag_techniques/graph_rag.ipynb:1032-1034](), [all_rag_techniques/raptor.ipynb:560-562]()

---

## Usage Examples

### GraphRAG Complete Workflow

```python
# Initialize system
graph_rag = GraphRAG()

# Process documents (offline)
loader = PyPDFLoader("data/Understanding_Climate_Change.pdf")
documents = loader.load()
graph_rag.process_documents(documents)  # Builds graph + vectorstore

# Query (online)
query = "what is the main cause of climate change?"
response = graph_rag.query(query)  # Returns answer + visualizes traversal
```

**Output includes:**
- Traversal log showing each node visited with concepts
- Answer completeness checks at each step
- Token usage statistics
- Visualization of graph with highlighted traversal path

Sources: [all_rag_techniques/graph_rag.ipynb:1050-1051](), [all_rag_techniques/graph_rag.ipynb:1075-1076](), [all_rag_techniques/graph_rag.ipynb:1086-1128]()

### RAPTOR Complete Workflow

```python
# Process documents and build tree (offline)
loader = PyPDFLoader("data/Understanding_Climate_Change.pdf")
documents = loader.load()
texts = [doc.page_content for doc in documents]

tree_results = build_raptor_tree(texts, max_levels=3)
vectorstore = build_vectorstore(tree_results)
retriever = create_retriever(vectorstore)

# Query (online)
max_level = 3
query = "What is the greenhouse effect?"
result = raptor_query(query, retriever, max_level)
print_query_details(result)  # Shows docs from each level, context, answer
```

**Output includes:**
- Documents retrieved from each tree level
- Metadata showing tree level, origin, and parent-child relationships
- Context assembled from multi-level retrieval
- Final generated answer

Sources: [all_rag_techniques/raptor.ipynb:578-580](), [all_rag_techniques/raptor.ipynb:588-600](), [all_rag_techniques/raptor.ipynb:615-620]()

---

## Performance Considerations

### GraphRAG

**Computational costs:**
- **Graph construction**: O(n²) for similarity matrix and edge evaluation where n = number of chunks
- **Concept extraction**: n LLM calls (parallelized via `ThreadPoolExecutor`)
- **Query traversal**: O(n log n) in worst case (priority queue operations)

**Optimization techniques** ([all_rag_techniques/graph_rag.ipynb:300-304]()):
- `concept_cache` dictionary prevents redundant LLM calls for duplicate content
- Edge threshold (0.8) reduces graph density
- Multi-threading for concept extraction via `ThreadPoolExecutor`

**Memory requirements:**
- NetworkX graph holds all nodes and edges in memory
- FAISS vector store for initial retrieval
- Complete graph traversal history for visualization

Sources: [all_rag_techniques/graph_rag.ipynb:288-483]()

### RAPTOR

**Computational costs:**
- **Tree building**: O(n log n) per level for clustering; levels = O(log n) typically
- **Summarization**: Number of clusters × LLM calls per level
- **Retrieval**: O(log n) for hierarchical traversal through levels

**Storage efficiency** ([all_rag_techniques/raptor.ipynb:297-315]()):
- Single FAISS index contains all levels (no separate indices)
- Metadata overhead for parent-child relationships
- Total documents in vectorstore ≈ n + n/c + n/c² + ... where c = average cluster size

**Optimization techniques:**
- Adaptive cluster count: `min(10, len(texts) // 2)` prevents over-clustering
- Batch embedding generation
- Early stopping when single summary reached

Sources: [all_rag_techniques/raptor.ipynb:231-315]()

---

## Evaluation and Testing

Both architectures use the evaluation framework documented in [Evaluation and Quality Assurance](#10).

**Evaluation imports** ([all_rag_techniques/graph_rag.ipynb:183-184](), [all_rag_techniques/raptor.ipynb:131-132]()):
```python
from helper_functions import *
from evaluation.evalute_rag import *
```

**Metrics applicable to graph-based RAG:**
- **Faithfulness**: Do answers stay grounded in traversed/retrieved content?
- **Contextual Relevancy**: Are the retrieved nodes/summaries relevant?
- **Answer Relevancy**: Does multi-hop traversal improve answer quality?

**GraphRAG-specific metrics:**
- Traversal path length
- Concept coverage (visited vs. total concepts)
- Answer completeness at each traversal step

**RAPTOR-specific metrics:**
- Level distribution of retrieved documents
- Summary quality at each tree level
- Parent-child relationship preservation

Sources: [all_rag_techniques/graph_rag.ipynb:183-184](), [all_rag_techniques/raptor.ipynb:131-132]()

---

## Related Techniques

Graph-based architectures complement other advanced RAG techniques:

- **Contextual Compression** ([all_rag_techniques/graph_rag.ipynb:775-777](), [all_rag_techniques/raptor.ipynb:374-392]()): Both use `ContextualCompressionRetriever` with `LLMChainExtractor` to refine retrieved content
- **Reranking** ([all_rag_techniques/reranking.ipynb:209-236]()): Can be applied after graph traversal/tree retrieval to further refine results
- **Hierarchical Indices** (see [Hierarchical Indices](#5.3)): RAPTOR implements this pattern via tree structure
- **Adaptive Retrieval** (see [Adaptive Retrieval](#5.4)): Could route queries to GraphRAG vs. RAPTOR based on query type

The graph-based approaches enable more sophisticated retrieval patterns that leverage document relationships rather than relying solely on vector similarity.

Sources: [all_rag_techniques/graph_rag.ipynb:775-777](), [all_rag_techniques/raptor.ipynb:374-392](), [all_rag_techniques/reranking.ipynb:1-49]()

---

# Page: GraphRAG

# GraphRAG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_rag_techniques/graph_rag.ipynb](all_rag_techniques/graph_rag.ipynb)
- [all_rag_techniques/raptor.ipynb](all_rag_techniques/raptor.ipynb)
- [all_rag_techniques/reranking.ipynb](all_rag_techniques/reranking.ipynb)

</details>



GraphRAG implements graph-based knowledge representation for retrieval-augmented generation. It constructs a semantic knowledge graph from documents where nodes represent text chunks and edges capture relationships based on semantic similarity and shared concepts. Query processing uses Dijkstra-like graph traversal to intelligently navigate the knowledge graph.

For hierarchical summary-based retrieval, see [RAPTOR](#7.2). For basic RAG implementations, see [Simple RAG](#2.1).

## Overview

GraphRAG addresses limitations of traditional vector-based RAG by modeling documents as interconnected semantic graphs. Instead of simple similarity search, it enables intelligent traversal based on concept relationships, providing explainable reasoning paths and better context awareness for complex queries.

**System Architecture:**
```mermaid
graph TB
    subgraph "Offline: Graph Construction"
        docs["PDF Documents"] --> PyPDFLoader
        PyPDFLoader --> DocumentProcessor
        DocumentProcessor --> RecursiveCharacterTextSplitter
        RecursiveCharacterTextSplitter --> splits["Document Splits"]
        
        splits --> OpenAIEmbeddings
        OpenAIEmbeddings --> FAISS["FAISS Vector Store"]
        
        splits --> KnowledgeGraph
        KnowledgeGraph --> add_nodes["_add_nodes()"]
        KnowledgeGraph --> extract["_extract_concepts()"]
        KnowledgeGraph --> add_edges["_add_edges()"]
        
        extract --> spacy_nlp["spacy.load('en_core_web_sm')"]
        extract --> llm_concepts["ChatOpenAI.with_structured_output(Concepts)"]
        
        add_edges --> NetworkX["nx.Graph()"]
    end
    
    subgraph "Online: Query Processing"
        query["User Query"] --> QueryEngine
        QueryEngine --> ContextualCompressionRetriever
        ContextualCompressionRetriever --> FAISS
        
        QueryEngine --> expand_context["_expand_context()"]
        expand_context --> heapq["heapq.heappop() - Dijkstra-like"]
        heapq --> check["_check_answer()"]
        check --> complete{"is_complete?"}
        complete -->|No| neighbors["graph.neighbors()"]
        neighbors --> heapq
        complete -->|Yes| answer["Final Answer"]
        
        NetworkX --> expand_context
    end
    
    subgraph "Visualization"
        answer --> Visualizer
        Visualizer --> matplotlib["matplotlib.pyplot"]
        Visualizer --> networkx_viz["nx.spring_layout()"]
    end
```

Sources: [all_rag_techniques/graph_rag.ipynb:7-87](), [all_rag_techniques/graph_rag.ipynb:151-196]()

## Core Components

GraphRAG consists of five primary classes defined in [all_rag_techniques/graph_rag.ipynb]():

**Class Hierarchy and Dependencies:**
```mermaid
graph TB
    subgraph "GraphRAG [955-1009]"
        llm["ChatOpenAI('gpt-4o-mini')"]
        embedding_model["OpenAIEmbeddings()"]
        document_processor["DocumentProcessor"]
        knowledge_graph["KnowledgeGraph"]
        query_engine["QueryEngine"]
        visualizer["Visualizer"]
    end
    
    subgraph "DocumentProcessor [217-274]"
        text_splitter["RecursiveCharacterTextSplitter(chunk_size=1000, overlap=200)"]
        embeddings_dp["OpenAIEmbeddings()"]
        process_documents["process_documents()"]
        create_embeddings_batch["create_embeddings_batch()"]
        compute_similarity_matrix["compute_similarity_matrix()"]
    end
    
    subgraph "KnowledgeGraph [295-490]"
        nx_graph["nx.Graph()"]
        lemmatizer["WordNetLemmatizer()"]
        concept_cache["dict()"]
        nlp["spacy.load('en_core_web_sm')"]
        edges_threshold["0.8"]
        build_graph["build_graph()"]
    end
    
    subgraph "QueryEngine [527-785]"
        vector_store["FAISS"]
        kg_ref["KnowledgeGraph"]
        llm_qe["ChatOpenAI"]
        max_context_length["4000"]
        answer_check_chain["PromptTemplate | with_structured_output(AnswerCheck)"]
        query_method["query()"]
        expand_context["_expand_context()"]
    end
    
    subgraph "Visualizer [807-940]"
        visualize_traversal["visualize_traversal()"]
        print_filtered_content["print_filtered_content()"]
    end
    
    GraphRAG --> document_processor
    GraphRAG --> knowledge_graph
    GraphRAG --> query_engine
    GraphRAG --> visualizer
    document_processor --> text_splitter
    knowledge_graph --> nx_graph
    query_engine --> vector_store
```

| Class | Primary Methods | Key Attributes | Purpose |
|-------|----------------|----------------|---------|
| `DocumentProcessor` | `process_documents()`, `create_embeddings_batch()`, `compute_similarity_matrix()` | `text_splitter`, `embeddings` | Document chunking and vectorization |
| `KnowledgeGraph` | `build_graph()`, `_extract_concepts_and_entities()`, `_add_edges()` | `graph`, `concept_cache`, `nlp`, `edges_threshold=0.8` | Graph construction with semantic relationships |
| `QueryEngine` | `query()`, `_expand_context()`, `_check_answer()` | `vector_store`, `knowledge_graph`, `answer_check_chain` | Dijkstra-like traversal and answer generation |
| `Visualizer` | `visualize_traversal()`, `print_filtered_content()` | Static methods | Graph and traversal path visualization |
| `GraphRAG` | `process_documents()`, `query()` | All component instances | Main orchestration class |

Sources: [all_rag_techniques/graph_rag.ipynb:217-274](), [all_rag_techniques/graph_rag.ipynb:295-490](), [all_rag_techniques/graph_rag.ipynb:527-785](), [all_rag_techniques/graph_rag.ipynb:807-940](), [all_rag_techniques/graph_rag.ipynb:955-1009]()

## Document Processing

### DocumentProcessor Class

The `DocumentProcessor` class [all_rag_techniques/graph_rag.ipynb:217-274]() handles document chunking and embedding generation:

**Processing Pipeline:**
```mermaid
graph LR
    documents["Input Documents"] --> split["text_splitter.split_documents()"]
    split --> chunks["Document Chunks"]
    chunks --> embed["embeddings.embed_documents()"]
    embed --> faiss["FAISS.from_documents()"]
    faiss --> vector_store["FAISS Vector Store"]
    
    split -.returns.-> splits_list["List of splits"]
    faiss -.returns.-> vs_obj["vectorstore object"]
```

**Implementation Details:**

```python
class DocumentProcessor:
    def __init__(self):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000, 
            chunk_overlap=200
        )
        self.embeddings = OpenAIEmbeddings()
```

| Method | Input | Output | Purpose |
|--------|-------|--------|---------|
| `process_documents(documents)` | List of Document objects | `(splits, vector_store)` tuple | Splits documents and creates FAISS index |
| `create_embeddings_batch(texts, batch_size=32)` | List of text strings | `np.ndarray` of embeddings | Batched embedding generation for efficiency |
| `compute_similarity_matrix(embeddings)` | `np.ndarray` of embeddings | Cosine similarity matrix | Used for edge weight calculation |

The `RecursiveCharacterTextSplitter` with `chunk_size=1000` and `chunk_overlap=200` ensures each node in the graph represents a manageable text segment while maintaining context continuity between adjacent chunks.

Sources: [all_rag_techniques/graph_rag.ipynb:217-274]()

## Knowledge Graph Construction

### KnowledgeGraph Class

The `KnowledgeGraph` class [all_rag_techniques/graph_rag.ipynb:295-490]() builds a semantic network where nodes represent text chunks and edges capture relationships:

**Graph Construction Pipeline:**
```mermaid
graph TD
    subgraph "build_graph(splits, llm, embedding_model)"
        splits["Document Splits"] --> add_nodes["_add_nodes(splits)"]
        add_nodes --> graph["nx.Graph()"]
        
        splits --> create_emb["_create_embeddings(splits, embedding_model)"]
        create_emb --> embeddings["Embedding Vectors"]
        
        splits --> extract_concepts["_extract_concepts(splits, llm)"]
        extract_concepts --> ThreadPoolExecutor
        ThreadPoolExecutor --> extract_each["_extract_concepts_and_entities(content, llm)"]
        
        extract_each --> spacy_ner["nlp(content) - spaCy NER"]
        spacy_ner --> entities["Named Entities: PERSON, ORG, GPE, WORK_OF_ART"]
        
        extract_each --> llm_extraction["llm.with_structured_output(Concepts)"]
        llm_extraction --> general_concepts["General Concepts"]
        
        entities --> combine["Named Entities + General Concepts"]
        general_concepts --> combine
        combine --> concept_cache["self.concept_cache[content]"]
        concept_cache --> node_concepts["graph.nodes[i]['concepts']"]
        
        embeddings --> add_edges["_add_edges(embeddings)"]
        node_concepts --> add_edges
        add_edges --> compute_sim["cosine_similarity(embeddings)"]
        compute_sim --> threshold_check["similarity > edges_threshold (0.8)?"]
        threshold_check -->|Yes| calc_weight["_calculate_edge_weight()"]
        calc_weight --> add_edge["graph.add_edge(node1, node2, weight, similarity, shared_concepts)"]
        add_edge --> graph
    end
```

**Key Configuration Parameters:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `edges_threshold` | `0.8` | Minimum cosine similarity to create edge |
| `alpha` | `0.7` | Weight factor for similarity score |
| `beta` | `0.3` | Weight factor for shared concepts |
| spaCy entity types | `PERSON`, `ORG`, `GPE`, `WORK_OF_ART` | Named entity categories |

**Edge Weight Calculation:**

The `_calculate_edge_weight()` method [all_rag_techniques/graph_rag.ipynb:461-478]() combines semantic similarity with shared concept overlap:

```
weight = α × similarity_score + β × normalized_shared_concepts

where normalized_shared_concepts = |shared_concepts| / min(|concepts₁|, |concepts₂|)
```

This dual-factor weighting ensures edges represent both semantic similarity (via embeddings) and explicit conceptual relationships (via extracted concepts).

**Concept Extraction Strategy:**

The `Concepts` class uses Pydantic structured output [all_rag_techniques/graph_rag.ipynb:290-292]():

```python
class Concepts(BaseModel):
    concepts_list: List[str] = Field(description="List of concepts")
```

Extraction combines:
1. **spaCy NER**: Fast named entity recognition for persons, organizations, locations, works
2. **LLM extraction**: Contextual concept identification using `ChatOpenAI.with_structured_output(Concepts)`
3. **Lemmatization**: `WordNetLemmatizer` normalizes concepts for better matching
4. **Caching**: `concept_cache` dictionary prevents redundant LLM calls

Sources: [all_rag_techniques/graph_rag.ipynb:295-490]()

## Query Processing and Graph Traversal

### QueryEngine Class

The `QueryEngine` class [all_rag_techniques/graph_rag.ipynb:527-785]() implements a modified Dijkstra's algorithm to traverse the knowledge graph:

**Query Processing Flow:**
```mermaid
graph TD
    subgraph "query(query_str)"
        query_input["Query String"] --> retrieve["_retrieve_relevant_documents(query)"]
        retrieve --> compression["ContextualCompressionRetriever"]
        compression --> llm_extractor["LLMChainExtractor.from_llm()"]
        llm_extractor --> relevant_docs["Top-5 Relevant Documents"]
        
        relevant_docs --> expand["_expand_context(query, relevant_docs)"]
        
        subgraph "_expand_context() - Dijkstra-like Traversal"
            init_queue["Initialize heapq with closest_nodes"]
            init_queue --> find_closest["vectorstore.similarity_search_with_score()"]
            find_closest --> map_to_graph["Find node in knowledge_graph"]
            map_to_graph --> push["heapq.heappush(priority_queue, (priority, node))"]
            
            push --> loop_start["while priority_queue:"]
            loop_start --> pop["heapq.heappop(priority_queue)"]
            pop --> skip_check{"current_priority > distances[node]?"}
            skip_check -->|Yes| loop_start
            skip_check -->|No| visit["Add node to traversal_path"]
            
            visit --> add_context["expanded_context += node_content"]
            add_context --> check_complete["_check_answer(query, expanded_context)"]
            check_complete --> answer_check["answer_check_chain.invoke()"]
            answer_check --> is_complete{"is_complete?"}
            
            is_complete -->|Yes| return_answer["Return final_answer"]
            is_complete -->|No| process_concepts["node_concepts_set = lemmatize concepts"]
            
            process_concepts --> concept_check{"new concepts?"}
            concept_check -->|Yes| explore["for neighbor in graph.neighbors(current_node)"]
            explore --> calc_distance["distance = current_priority + (1/edge_weight)"]
            calc_distance --> better_path{"distance < distances[neighbor]?"}
            better_path -->|Yes| update["distances[neighbor] = distance"]
            update --> push_neighbor["heapq.heappush(priority_queue, (distance, neighbor))"]
            push_neighbor --> loop_start
            better_path -->|No| loop_start
            concept_check -->|No| loop_start
        end
        
        expand --> final["final_answer, traversal_path, filtered_content"]
    end
```

**Dijkstra-like Algorithm Details:**

The `_expand_context()` method [all_rag_techniques/graph_rag.ipynb:570-729]() implements priority-based graph traversal:

| Step | Implementation | Purpose |
|------|----------------|---------|
| **Initialization** | `heapq.heappush(priority_queue, (1/similarity_score, closest_node))` | Start from most relevant documents |
| **Priority Calculation** | `priority = 1/similarity_score` (min-heap) | Higher similarity = lower priority value = explored first |
| **Distance Updates** | `distance = current_priority + (1/edge_weight)` | Accumulate path cost using inverse weights |
| **Best Path Tracking** | `if distance < distances.get(neighbor, float('inf'))` | Only update if better path found |
| **Concept Tracking** | `visited_concepts.update(node_concepts_set)` | Avoid redundant concept exploration |
| **Early Termination** | `if is_complete: break` | Stop when complete answer found |

**AnswerCheck Structured Output:**

The system uses Pydantic for answer completeness validation [all_rag_techniques/graph_rag.ipynb:522-526]():

```python
class AnswerCheck(BaseModel):
    is_complete: bool = Field(
        description="Whether the current context provides a complete answer to the query"
    )
    answer: str = Field(
        description="The current answer based on the context, if any"
    )
```

The `_check_answer()` method [all_rag_techniques/graph_rag.ipynb:552-566]() invokes:

```python
answer_check_chain = PromptTemplate | llm.with_structured_output(AnswerCheck)
response = answer_check_chain.invoke({"query": query, "context": context})
return response.is_complete, response.answer
```

This enables dynamic termination based on context sufficiency rather than fixed document counts.

**Key Algorithmic Properties:**

1. **Priority-based exploration**: Always processes the most promising node next
2. **Dynamic context accumulation**: Builds context incrementally during traversal
3. **Concept-guided navigation**: Uses `visited_concepts` to explore new information
4. **Optimal path finding**: Maintains `distances` dictionary for best-known paths
5. **Early stopping**: Terminates immediately when complete answer found

Sources: [all_rag_techniques/graph_rag.ipynb:522-526](), [all_rag_techniques/graph_rag.ipynb:527-785]()

## Visualization

### Visualizer Class

The `Visualizer` class [all_rag_techniques/graph_rag.ipynb:807-940]() provides graph and traversal path visualization using NetworkX and Matplotlib:

**Visualization Pipeline:**
```mermaid
graph LR
    subgraph "visualize_traversal(graph, traversal_path)"
        graph_input["NetworkX Graph"] --> create_digraph["nx.DiGraph()"]
        create_digraph --> add_nodes_edges["Copy nodes and edges"]
        add_nodes_edges --> layout["nx.spring_layout(k=1, iterations=50)"]
        
        layout --> draw_edges["nx.draw_networkx_edges()"]
        draw_edges --> edge_colors["Color by weight - plt.cm.Blues"]
        
        layout --> draw_nodes["nx.draw_networkx_nodes()"]
        draw_nodes --> node_colors["lightblue, lightgreen (start), lightcoral (end)"]
        
        traversal_path --> draw_path["Draw curved arrows with FancyArrowPatch"]
        draw_path --> connectionstyle["connectionstyle='arc3,rad=0.3'"]
        connectionstyle --> red_dashed["color='red', linestyle='--'"]
        
        draw_nodes --> labels["nx.draw_networkx_labels()"]
        labels --> concept_labels["Show first concept from node"]
        
        red_dashed --> colorbar["plt.colorbar() for edge weights"]
        colorbar --> legend["Legend: edges, path, start, end"]
        legend --> plt_show["plt.show()"]
    end
```

**Visualization Elements:**

| Element | Implementation | Visual Representation |
|---------|----------------|----------------------|
| **Nodes** | `nx.draw_networkx_nodes()` with `node_size=3000` | Circles sized 3000, colored by type |
| **Regular Edges** | `nx.draw_networkx_edges()` with weight-based colors | Blue gradient (`plt.cm.Blues`) by weight |
| **Traversal Path** | `FancyArrowPatch` with `connectionstyle="arc3,rad=0.3"` | Red dashed curved arrows |
| **Start Node** | `nodelist=[start_node]`, `node_color='lightgreen'` | Light green circle |
| **End Node** | `nodelist=[end_node]`, `node_color='lightcoral'` | Light coral circle |
| **Node Labels** | First concept from `graph.nodes[node]['concepts'][0]` | Bold text, font size 8 |
| **Edge Weight Scale** | `plt.colorbar()` with `plt.cm.Blues` colormap | Vertical color bar |

The visualization makes the reasoning path explicit by showing:
1. The full knowledge graph structure (all nodes and edges)
2. The specific traversal path taken (red dashed arrows)
3. Start and end points of the search (colored nodes)
4. Edge strength through color intensity (weight visualization)

The `print_filtered_content()` method [all_rag_techniques/graph_rag.ipynb:924-940]() complements visualization by displaying the actual text content of visited nodes in traversal order.

Sources: [all_rag_techniques/graph_rag.ipynb:807-940]()

## Comparison and Use Cases

### Technical Differences

| Aspect | GraphRAG | RAPTOR |
|--------|----------|--------|
| **Structure** | Semantic knowledge graph | Hierarchical summary tree |
| **Traversal** | Dijkstra-like algorithm | Top-down level traversal |
| **Edge Weights** | Similarity + shared concepts | Parent-child relationships |
| **Storage** | NetworkX graph + FAISS | Unified FAISS vectorstore |
| **Termination** | Answer completeness check | Fixed level traversal |

### Implementation Complexity

**GraphRAG Components:**
```mermaid
graph LR
    impl1["DocumentProcessor"] --> easy["Low Complexity"]
    impl2["KnowledgeGraph"] --> high["High Complexity"]
    impl3["QueryEngine"] --> high
    impl4["Visualizer"] --> medium["Medium Complexity"]
    
    high --> concepts["Concept Extraction"]
    high --> traversal["Graph Traversal"]
    high --> weights["Edge Weight Calculation"]
```

**RAPTOR Components:**
```mermaid
graph LR
    impl1["build_raptor_tree()"] --> medium["Medium Complexity"]
    impl2["hierarchical_retrieval()"] --> medium
    impl3["raptor_query()"] --> low["Low Complexity"]
    
    medium --> clustering["Gaussian Mixture Clustering"]
    medium --> summarization["LLM Summarization"]
    medium --> metadata["Metadata Management"]
```

### Performance Characteristics

GraphRAG excels at complex reasoning tasks requiring concept relationships, while RAPTOR is optimal for documents with clear hierarchical structure. GraphRAG's dynamic traversal can be computationally expensive but provides explainable reasoning paths. RAPTOR's fixed hierarchy offers predictable performance with efficient level-based filtering.

Sources: [all_rag_techniques/graph_rag.ipynb:74-87](), [all_rag_techniques/raptor.ipynb:55-66]()

---

# Page: RAPTOR

# RAPTOR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_rag_techniques/graph_rag.ipynb](all_rag_techniques/graph_rag.ipynb)
- [all_rag_techniques/raptor.ipynb](all_rag_techniques/raptor.ipynb)
- [all_rag_techniques/reranking.ipynb](all_rag_techniques/reranking.ipynb)

</details>



RAPTOR (Recursive Abstractive Processing for Tree-Organized Retrieval) is an advanced RAG architecture that creates hierarchical trees of document summaries, enabling retrieval at multiple abstraction levels. By clustering documents and generating summaries recursively, RAPTOR addresses the challenge of retrieving information from large document collections where both high-level overviews and specific details may be needed.

For basic RAG implementations, see page 2.1. For other advanced architectures, see pages 7.1 (GraphRAG) and 8.1 (Self-RAG).

## Overview

RAPTOR builds a multi-level tree structure where each level contains summaries of the level below. Original documents form level 0, and progressively abstract summaries are created through clustering and LLM-based summarization. This hierarchical organization allows queries to retrieve information from the most appropriate abstraction level.

**RAPTOR System Architecture:**
```mermaid
graph TB
    docs["Original Documents"] --> build["build_raptor_tree()"]
    
    subgraph "Tree Building (Offline)"
        build --> embed["embed_texts()"]
        embed --> cluster["perform_clustering()"]
        cluster --> summarize["summarize_texts()"]
        summarize --> level1["Level 1 Summaries"]
        level1 --> embed2["embed_texts()"]
        embed2 --> cluster2["perform_clustering()"]
        cluster2 --> summarize2["summarize_texts()"]
        summarize2 --> level2["Level 2 Summaries"]
        level2 --> embed3["embed_texts()"]
        embed3 --> cluster3["perform_clustering()"]
        cluster3 --> summarize3["summarize_texts()"]
        summarize3 --> level3["Level 3 Summary"]
    end
    
    level1 --> buildvs["build_vectorstore()"]
    level2 --> buildvs
    level3 --> buildvs
    docs --> buildvs
    buildvs --> faiss["FAISS VectorStore"]
    
    subgraph "Query Processing (Online)"
        query["User Query"] --> retriever["create_retriever()"]
        faiss --> retriever
        retriever --> hier["hierarchical_retrieval()"]
        hier --> raptor["raptor_query()"]
        raptor --> answer["Final Answer"]
    end
```

Sources: [all_rag_techniques/raptor.ipynb:9-66]()
</thinking>

## Core Components

RAPTOR's implementation consists of distinct offline (tree building) and online (query processing) components:

| Component | Function | Key Operations |
|-----------|----------|----------------|
| `build_raptor_tree()` | Construct hierarchical summary tree | Clustering with GMM, LLM summarization, metadata tracking |
| `build_vectorstore()` | Create unified FAISS index | Combine all levels into single searchable store |
| `create_retriever()` | Build compression retriever | `ContextualCompressionRetriever` with `LLMChainExtractor` |
| `hierarchical_retrieval()` | Retrieve across levels | Top-down traversal following parent-child links |
| `raptor_query()` | Process user query | Combine retrieval, context generation, answer synthesis |

Supporting utilities include `embed_texts()`, `perform_clustering()`, `summarize_texts()`, and `visualize_clusters()`.

Sources: [all_rag_techniques/raptor.ipynb:170-214](), [all_rag_techniques/raptor.ipynb:231-282](), [all_rag_techniques/raptor.ipynb:297-315](), [all_rag_techniques/raptor.ipynb:374-392](), [all_rag_techniques/raptor.ipynb:407-429](), [all_rag_techniques/raptor.ipynb:444-506]()

## Tree Building Process

The `build_raptor_tree()` function constructs the hierarchical structure through iterative clustering and summarization:

**Tree Construction Algorithm:**
```mermaid
graph TD
    start["Current Texts = Original Documents"] --> loop{"For each level"}
    loop --> embed["embed_texts()"]
    embed --> cluster["perform_clustering()"]
    
    subgraph "Clustering Details"
        cluster --> gmm["GaussianMixture"]
        gmm --> nclusters["n_clusters = min(10, len(texts)//2)"]
    end
    
    cluster --> createdf["Create DataFrame"]
    createdf --> dfcols["text, embedding, cluster, metadata"]
    dfcols --> storeresults["Store in results[level]"]
    
    storeresults --> groupby["Group by cluster"]
    groupby --> sumeach["For each cluster"]
    sumeach --> summarize["summarize_texts()"]
    
    subgraph "Summarization"
        summarize --> prompt["ChatPromptTemplate"]
        prompt --> llm["ChatOpenAI(gpt-4o-mini)"]
    end
    
    summarize --> newmeta["Create metadata"]
    newmeta --> levelinfo["level, origin, child_ids, id"]
    levelinfo --> update["Current Texts = Summaries"]
    
    update --> check{"len(texts) <= 1?"}
    check -->|No| loop
    check -->|Yes| done["Return tree_results"]
```

**Key Implementation Details:**

The function maintains metadata at each level:
```python
metadata = {
    "level": int,                    # Current tree level
    "origin": str,                   # Source cluster identifier
    "child_ids": List[str],         # IDs of documents in cluster
    "id": str                       # Unique identifier for this node
}
```

Parameters:
- `max_levels=3` - Maximum tree depth (default)
- `n_clusters = min(10, len(texts) // 2)` - Dynamic cluster count
- Terminates when single summary remains or max level reached

Sources: [all_rag_techniques/raptor.ipynb:231-282]()

## Clustering and Summarization

### Gaussian Mixture Model Clustering

The `perform_clustering()` function uses scikit-learn's `GaussianMixture` for soft clustering:

```python
def perform_clustering(embeddings: np.ndarray, n_clusters: int = 10) -> np.ndarray:
    gm = GaussianMixture(n_components=n_clusters, random_state=42)
    return gm.fit_predict(embeddings)
```

GMM is preferred over k-means because it:
- Handles elliptical cluster shapes
- Provides probabilistic cluster assignments
- Better captures semantic relationships in embedding space

Sources: [all_rag_techniques/raptor.ipynb:185-190]()

### LLM-Based Summarization

The `summarize_texts()` function uses ChatOpenAI for cluster summarization:

**Summarization Pipeline:**
```mermaid
graph LR
    texts["Cluster Texts"] --> template["ChatPromptTemplate"]
    template --> prompt["Summarize the following text concisely"]
    prompt --> chain["prompt | llm"]
    chain --> llm["ChatOpenAI"]
    llm --> summary["AIMessage Summary"]
    summary --> extract["extract_text()"]
    extract --> result["Summary String"]
```

The implementation handles both string and `AIMessage` outputs through the `extract_text()` helper function.

Sources: [all_rag_techniques/raptor.ipynb:191-200](), [all_rag_techniques/raptor.ipynb:174-179]()

## Vectorstore Construction

The `build_vectorstore()` function consolidates all tree levels into a single FAISS index:

**Vectorstore Construction Process:**
```mermaid
graph TD
    treeresults["tree_results: Dict[int, DataFrame]"] --> iterate["For each level"]
    iterate --> extract["Extract from DataFrame"]
    
    subgraph "DataFrame Columns"
        extract --> texts["text column"]
        extract --> embeds["embedding column"]
        extract --> meta["metadata column"]
    end
    
    texts --> alltexts["all_texts list"]
    embeds --> allembs["all_embeddings list"]
    meta --> allmeta["all_metadatas list"]
    
    alltexts --> docs["Create Document objects"]
    allmeta --> docs
    docs --> faiss["FAISS.from_documents()"]
    allembs --> faiss
    faiss --> store["FAISS VectorStore"]
```

**Implementation:**
```python
def build_vectorstore(tree_results: Dict[int, pd.DataFrame]) -> FAISS:
    all_texts = []
    all_embeddings = []
    all_metadatas = []
    
    for level, df in tree_results.items():
        all_texts.extend([str(text) for text in df['text'].tolist()])
        all_embeddings.extend([embedding.tolist() if isinstance(embedding, np.ndarray) 
                               else embedding for embedding in df['embedding'].tolist()])
        all_metadatas.extend(df['metadata'].tolist())
    
    documents = [Document(page_content=str(text), metadata=metadata) 
                 for text, metadata in zip(all_texts, all_metadatas)]
    
    return FAISS.from_documents(documents, embeddings)
```

This unified index enables queries to retrieve from any tree level based on semantic similarity. Metadata fields (`level`, `origin`, `child_ids`) preserved for hierarchical navigation.

Sources: [all_rag_techniques/raptor.ipynb:297-315]()

## Query Processing

### Contextual Compression Retriever

The `create_retriever()` function wraps the FAISS vectorstore with contextual compression:

**Retriever Construction:**
```mermaid
graph LR
    vs["FAISS VectorStore"] --> base["as_retriever()"]
    base --> baseret["BaseRetriever"]
    
    prompt["ChatPromptTemplate"] --> extract["LLMChainExtractor.from_llm()"]
    llm["ChatOpenAI"] --> extract
    extract --> compressor["LLMChainExtractor"]
    
    baseret --> ccr["ContextualCompressionRetriever"]
    compressor --> ccr
    ccr --> retriever["Compression Retriever"]
```

The compression prompt extracts only query-relevant portions from retrieved documents:
```
Given the following context and question, extract only the relevant information 
for answering the question:

Context: {context}
Question: {question}

Relevant Information:
```

Sources: [all_rag_techniques/raptor.ipynb:374-392]()

### Hierarchical Retrieval Strategy

The `hierarchical_retrieval()` function implements top-down tree traversal:

**Traversal Algorithm:**
```mermaid
graph TD
    start["Start at max_level"] --> retrieve["retriever.get_relevant_documents()"]
    retrieve --> filter["filter: metadata['level'] == current_level"]
    filter --> leveldocs["Level Documents"]
    
    leveldocs --> add["Add to all_retrieved_docs"]
    leveldocs --> check{"level > 0 and docs found?"}
    
    check -->|Yes| extract["Extract child_ids from metadata"]
    extract --> flatten["Flatten and filter None values"]
    flatten --> modify["Modify query with child IDs"]
    modify --> decrement["level = level - 1"]
    decrement --> retrieve
    
    check -->|No| return["Return all_retrieved_docs"]
```

**Implementation Details:**

The function progressively refines the query to follow parent-child relationships:
```python
def hierarchical_retrieval(query: str, retriever: ContextualCompressionRetriever, 
                          max_level: int) -> List[Document]:
    all_retrieved_docs = []
    
    for level in range(max_level, -1, -1):
        level_docs = retriever.get_relevant_documents(
            query,
            filter=lambda meta: meta['level'] == level
        )
        all_retrieved_docs.extend(level_docs)
        
        if level_docs and level > 0:
            child_ids = [doc.metadata.get('child_ids', []) for doc in level_docs]
            child_ids = [item for sublist in child_ids for item in sublist 
                        if item is not None]
            
            if child_ids:
                child_query = f" AND id:({' OR '.join(str(id) for id in child_ids)})"
                query += child_query
    
    return all_retrieved_docs
```

This ensures retrieval follows the tree structure from abstract summaries to specific documents.

Sources: [all_rag_techniques/raptor.ipynb:407-429]()

### Answer Generation

The `raptor_query()` function orchestrates the complete query process:

**Query Pipeline:**
```mermaid
graph TD
    query["User Query"] --> hier["hierarchical_retrieval()"]
    hier --> docs["Retrieved Documents"]
    
    docs --> details["Extract doc_details"]
    details --> content["index, content, metadata, level, score"]
    
    docs --> context["Join page_content"]
    context --> prompt["ChatPromptTemplate"]
    prompt --> template["Given context, answer question"]
    
    template --> chain["LLMChain"]
    chain --> llm["ChatOpenAI"]
    llm --> answer["Generated Answer"]
    
    answer --> result["Query Result Dict"]
    content --> result
    context --> result
```

The result dictionary contains:
- `query` - Original query string
- `retrieved_documents` - List of document details with metadata
- `num_docs_retrieved` - Total document count
- `context_used` - Concatenated context sent to LLM
- `answer` - Generated response
- `model_used` - LLM model name (e.g., `gpt-4o-mini`)

Sources: [all_rag_techniques/raptor.ipynb:444-506]()

## Comparison and Use Cases

### Technical Differences

| Aspect | GraphRAG | RAPTOR |
|--------|----------|--------|
| **Structure** | Semantic knowledge graph | Hierarchical summary tree |
| **Traversal** | Dijkstra-like algorithm | Top-down level traversal |
| **Edge Weights** | Similarity + shared concepts | Parent-child relationships |
| **Storage** | NetworkX graph + FAISS | Unified FAISS vectorstore |
| **Termination** | Answer completeness check | Fixed level traversal |

### Implementation Complexity

**GraphRAG Components:**
```mermaid
graph LR
    impl1["DocumentProcessor"] --> easy["Low Complexity"]
    impl2["KnowledgeGraph"] --> high["High Complexity"]
    impl3["QueryEngine"] --> high
    impl4["Visualizer"] --> medium["Medium Complexity"]
    
    high --> concepts["Concept Extraction"]
    high --> traversal["Graph Traversal"]
    high --> weights["Edge Weight Calculation"]
```

**RAPTOR Components:**
```mermaid
graph LR
    impl1["build_raptor_tree()"] --> medium["Medium Complexity"]
    impl2["hierarchical_retrieval()"] --> medium
    impl3["raptor_query()"] --> low["Low Complexity"]
    
    medium --> clustering["Gaussian Mixture Clustering"]
    medium --> summarization["LLM Summarization"]
    medium --> metadata["Metadata Management"]
```

### Performance Characteristics

GraphRAG excels at complex reasoning tasks requiring concept relationships, while RAPTOR is optimal for documents with clear hierarchical structure. GraphRAG's dynamic traversal can be computationally expensive but provides explainable reasoning paths. RAPTOR's fixed hierarchy offers predictable performance with efficient level-based filtering.

Sources: [all_rag_techniques/graph_rag.ipynb:74-87](), [all_rag_techniques/raptor.ipynb:55-66]()

---

# Page: Microsoft GraphRAG

# Microsoft GraphRAG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/subscribe-button.svg](images/subscribe-button.svg)

</details>



## Purpose and Scope

Microsoft GraphRAG is a knowledge graph-based RAG implementation that uses community detection and hierarchical summarization to answer complex queries. The implementation uses the `graphrag` Python package for both indexing (entity extraction, graph construction, community detection) and querying (local and global search modes).

This implementation is located in [all_rag_techniques/Microsoft_GraphRag.ipynb]() and demonstrates CLI-based workflows for processing documents and executing queries.

Related implementations:
- Graph RAG with LangChain: See page 7.1
- RAPTOR hierarchical summarization: See page 7.2
- GraphRAG with Milvus vector database: See page 7.4

Sources: [README.md:161-162](), [all_rag_techniques/Microsoft_GraphRag.ipynb:1-50]()

## Architecture Overview

Microsoft GraphRAG operates through a two-stage pipeline: (1) indexing via `python -m graphrag.index` to build the knowledge graph, and (2) querying via `python -m graphrag.query` to execute searches.

**Two-Stage Pipeline Architecture**

```mermaid
graph TB
    subgraph "Stage 1: Indexing (graphrag.index)"
        INPUT["data/graphrag/input/*.md"] --> CHUNK["Text Chunking\n600 tokens, 100 overlap"]
        CHUNK --> EXTRACT["LLM Element Extraction\ngpt-4o API calls"]
        EXTRACT --> GRAPH["Graph Construction\nNetworkX-based"]
        GRAPH --> LEIDEN["Community Detection\nLeiden algorithm"]
        LEIDEN --> SUMM["Community Summarization\nLLM-generated"]
        SUMM --> OUTPUT["data/graphrag/output/"]
    end
    
    subgraph "Stage 2: Querying (graphrag.query)"
        QUERY["User Query"] --> METHOD["--method flag"]
        METHOD --> LOCAL["local\nEntity-focused"]
        METHOD --> GLOBAL["global\nCommunity-focused"]
        LOCAL --> RESPONSE["subprocess.check_output"]
        GLOBAL --> RESPONSE
        RESPONSE --> CLEAN["remove_data() function"]
    end
    
    subgraph "Configuration Layer"
        YAML["data/graphrag/settings.yaml"] --> LLMCONFIG["llm.model: gpt-4o"]
        YAML --> EMBEDCONFIG["embeddings.model:\ntext-embedding-3-large"]
    end
    
    YAML --> EXTRACT
    YAML --> SUMM
    YAML --> LOCAL
    YAML --> GLOBAL
```

Sources: [all_rag_techniques/Microsoft_GraphRag.ipynb:200-237](), [all_rag_techniques/Microsoft_GraphRag.ipynb:256-282]()

## Implementation Components

The implementation uses the `graphrag` package's CLI interface rather than programmatic API calls. All operations are executed via subprocess calls to `python -m graphrag.*` commands.

### Dependency Stack

| Layer | Component | Implementation Details |
|-------|-----------|------------------------|
| LLM Provider | OpenAI or Azure OpenAI | `oai` client initialized in [all_rag_techniques/Microsoft_GraphRag.ipynb:149-161]() |
| Graph Processing | `graphrag` package | CLI commands: `graphrag.index`, `graphrag.query` |
| Document Input | Web scraping + local files | `beautifulsoup4`, `requests` for Wikipedia extraction |
| Configuration | YAML + environment variables | `settings.yaml` in `data/graphrag/` directory |

**Code Entity Dependencies**

```mermaid
graph TB
    subgraph "External API Clients"
        OAI_CLIENT["oai = OpenAI() or AzureOpenAI()"]
        API_KEY["OPENAI_API_KEY or\nAZURE_OPENAI_API_KEY"]
    end
    
    subgraph "CLI Commands (subprocess)"
        INIT["python -m graphrag.index --init"]
        INDEX["python -m graphrag.index --root"]
        QUERY_LOCAL["python -m graphrag.query\n--method local"]
        QUERY_GLOBAL["python -m graphrag.query\n--method global"]
    end
    
    subgraph "Configuration Files"
        SETTINGS["data/graphrag/settings.yaml"]
        INPUT_DIR["data/graphrag/input/"]
        OUTPUT_DIR["data/graphrag/output/"]
    end
    
    subgraph "Python Functions"
        ASK_GRAPH["ask_graph(query, method)"]
        REMOVE_DATA["remove_data(text)"]
    end
    
    API_KEY --> OAI_CLIENT
    SETTINGS --> INDEX
    INPUT_DIR --> INDEX
    INDEX --> OUTPUT_DIR
    OUTPUT_DIR --> QUERY_LOCAL
    OUTPUT_DIR --> QUERY_GLOBAL
    ASK_GRAPH --> QUERY_LOCAL
    ASK_GRAPH --> QUERY_GLOBAL
    QUERY_LOCAL --> REMOVE_DATA
    QUERY_GLOBAL --> REMOVE_DATA
```

Sources: [all_rag_techniques/Microsoft_GraphRag.ipynb:94-162](), [all_rag_techniques/Microsoft_GraphRag.ipynb:209-237](), [all_rag_techniques/Microsoft_GraphRag.ipynb:256-282]()

## Indexing Process

The indexing process is executed via `python -m graphrag.index --root ./data/graphrag` and produces output artifacts in `data/graphrag/output/` including parquet files for entities, relationships, communities, and embeddings.

### Indexing Command Execution

The indexing workflow consists of CLI initialization followed by processing:

```python
# Step 1: Initialize directory structure
python -m graphrag.index --init --root data/graphrag

# Step 2: Modify settings.yaml with API credentials
# Step 3: Copy input documents to data/graphrag/input/

# Step 4: Execute indexing
python -m graphrag.index --root ./data/graphrag
```

**Indexing Pipeline Data Flow**

```mermaid
flowchart LR
    subgraph "Input Layer"
        INPUT_FILES["data/graphrag/input/*.md"]
        SETTINGS["data/graphrag/settings.yaml"]
    end
    
    subgraph "Processing Steps"
        CHUNK["Text Chunking\nchunks.parquet"]
        ENTITIES["Entity Extraction\nentities.parquet"]
        RELATIONS["Relationship Extraction\nrelationships.parquet"]
        GRAPH["Graph Construction\ngraph_ml.graphml"]
        COMMUNITIES["Community Detection\ncommunities.parquet"]
        SUMMARIES["Community Summaries\ncommunity_reports.parquet"]
    end
    
    subgraph "Output Artifacts"
        PARQUETS["data/graphrag/output/\n*.parquet files"]
        GRAPHML["data/graphrag/output/\n*.graphml files"]
    end
    
    INPUT_FILES --> CHUNK
    SETTINGS --> CHUNK
    CHUNK --> ENTITIES
    ENTITIES --> RELATIONS
    RELATIONS --> GRAPH
    GRAPH --> COMMUNITIES
    COMMUNITIES --> SUMMARIES
    ENTITIES --> PARQUETS
    RELATIONS --> PARQUETS
    COMMUNITIES --> PARQUETS
    SUMMARIES --> PARQUETS
    GRAPH --> GRAPHML
```

### Processing Configuration

| Parameter | Value | Configuration Location |
|-----------|-------|------------------------|
| Chunk Size | 600 tokens | `settings.yaml`: `chunks.size` |
| Chunk Overlap | 100 tokens | `settings.yaml`: `chunks.overlap` |
| LLM Model | `gpt-4o` | `settings.yaml`: `llm.model` |
| Embedding Model | `text-embedding-3-large` | `settings.yaml`: `embeddings.model` |
| Community Algorithm | Leiden | `graphrag` package default |

Sources: [all_rag_techniques/Microsoft_GraphRag.ipynb:200-237](), [all_rag_techniques/Microsoft_GraphRag.ipynb:209-231]()

## Query Processing

Query execution uses subprocess calls to `python -m graphrag.query` with the `--method` flag specifying either `local` or `global` search. The `ask_graph` function in [all_rag_techniques/Microsoft_GraphRag.ipynb:269-281]() wraps these subprocess calls.

### Query Execution Function

The `ask_graph(query, method)` function executes queries using subprocess:

```python
def ask_graph(query, method="global"):
    env = os.environ.copy()
    env["GRAPHRAG_GLOBAL_SEARCH_MAX_TOKENS"] = "10000"
    
    result = subprocess.check_output(
        ["python", "-m", "graphrag.query", 
         "--root", "./data/graphrag",
         "--method", method,
         "--query", query],
        env=env,
        text=True
    )
    return remove_data(result).split("Search Response: ")[1]
```

**Query Execution Data Flow**

```mermaid
graph TB
    subgraph "Function Call"
        CALL["ask_graph(query, method)"]
        ENV["os.environ.copy()"]
        TOKEN_LIMIT["GRAPHRAG_GLOBAL_SEARCH_MAX_TOKENS=10000"]
    end
    
    subgraph "Subprocess Execution"
        SUBPROCESS["subprocess.check_output()"]
        CLI_ARGS["args list:\n['python', '-m', 'graphrag.query',\n'--root', './data/graphrag',\n'--method', method,\n'--query', query]"]
    end
    
    subgraph "CLI Processing"
        METHOD_BRANCH{"--method value"}
        LOCAL_SEARCH["local:\nEntity-based retrieval\nNeighborhood expansion"]
        GLOBAL_SEARCH["global:\nCommunity summary retrieval\nHierarchical reasoning"]
    end
    
    subgraph "Output Processing"
        RAW_OUTPUT["subprocess stdout string"]
        REMOVE_FUNC["remove_data(result)"]
        SPLIT["split('Search Response: ')"]
        FINAL["Return cleaned answer"]
    end
    
    CALL --> ENV
    ENV --> TOKEN_LIMIT
    TOKEN_LIMIT --> SUBPROCESS
    SUBPROCESS --> CLI_ARGS
    CLI_ARGS --> METHOD_BRANCH
    METHOD_BRANCH -->|"local"| LOCAL_SEARCH
    METHOD_BRANCH -->|"global"| GLOBAL_SEARCH
    LOCAL_SEARCH --> RAW_OUTPUT
    GLOBAL_SEARCH --> RAW_OUTPUT
    RAW_OUTPUT --> REMOVE_FUNC
    REMOVE_FUNC --> SPLIT
    SPLIT --> FINAL
```

### Search Method Comparison

| Aspect | Local Search | Global Search |
|--------|--------------|---------------|
| CLI Flag | `--method local` | `--method global` |
| Data Source | Entity graph neighborhoods | Community summaries |
| Use Case | Specific entity queries | Holistic/thematic queries |
| Token Limit | Default | `GRAPHRAG_GLOBAL_SEARCH_MAX_TOKENS` env var |
| Output Format | Entity-focused context | Community-aggregated context |

Sources: [all_rag_techniques/Microsoft_GraphRag.ipynb:256-282](), [all_rag_techniques/Microsoft_GraphRag.ipynb:288-381]()

## Configuration Management

The `settings.yaml` file in `data/graphrag/` controls all LLM, embedding, and processing parameters. The file supports both OpenAI and Azure OpenAI configurations.

### YAML Configuration Structure

The configuration file contains nested sections for LLM and embedding models:

```yaml
# Located at: data/graphrag/settings.yaml

llm:
  api_key: ${GRAPHRAG_API_KEY}  # References environment variable
  type: openai_chat              # or azure_openai_chat
  model: gpt-4o
  
embeddings:
  api_key: ${GRAPHRAG_API_KEY}
  type: openai_embedding         # or azure_openai_embedding
  model: text-embedding-3-large

# For Azure deployments:
# api_version: 2024-02-15-preview
# deployment_name: <your-deployment>
# api_base: <your-endpoint>
```

**Configuration Flow**

```mermaid
graph TB
    subgraph "Environment Variables"
        ENV_OPENAI["OPENAI_API_KEY"]
        ENV_AZURE["AZURE_OPENAI_API_KEY"]
        ENV_ENDPOINT["AZURE_OPENAI_ENDPOINT"]
    end
    
    subgraph "settings.yaml File"
        LLM_SECTION["llm:\n  api_key: ${GRAPHRAG_API_KEY}\n  type: openai_chat\n  model: gpt-4o"]
        EMBED_SECTION["embeddings:\n  api_key: ${GRAPHRAG_API_KEY}\n  type: openai_embedding\n  model: text-embedding-3-large"]
        AZURE_SECTION["Azure-specific:\n  api_version\n  deployment_name\n  api_base"]
    end
    
    subgraph "CLI Command Usage"
        INDEX_CMD["python -m graphrag.index"]
        QUERY_CMD["python -m graphrag.query"]
    end
    
    ENV_OPENAI --> LLM_SECTION
    ENV_AZURE --> LLM_SECTION
    ENV_ENDPOINT --> AZURE_SECTION
    LLM_SECTION --> INDEX_CMD
    EMBED_SECTION --> INDEX_CMD
    LLM_SECTION --> QUERY_CMD
```

### Initialization Workflow

| Step | Command/Action | Purpose |
|------|----------------|---------|
| 1 | `python -m graphrag.index --init --root data/graphrag` | Creates directory structure and default `settings.yaml` |
| 2 | Edit `data/graphrag/settings.yaml` | Configure API keys and model parameters |
| 3 | `cp *.md data/graphrag/input/` | Copy source documents to input directory |
| 4 | `python -m graphrag.index --root ./data/graphrag` | Execute indexing pipeline |
| 5 | `python -m graphrag.query --root ./data/graphrag --method global` | Execute queries |

Sources: [all_rag_techniques/Microsoft_GraphRag.ipynb:209-237](), [all_rag_techniques/Microsoft_GraphRag.ipynb:214-231]()

## Code Structure and Key Functions

### Primary Implementation Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `oai` client | [all_rag_techniques/Microsoft_GraphRag.ipynb:149-161]() | OpenAI/Azure API interface |
| `ask_graph` function | [all_rag_techniques/Microsoft_GraphRag.ipynb:269-281]() | Query execution wrapper |
| `remove_data` function | [all_rag_techniques/Microsoft_GraphRag.ipynb:265-266]() | Response cleaning utility |
| Settings configuration | [all_rag_techniques/Microsoft_GraphRag.ipynb:214-231]() | YAML config management |

### Response Processing Pipeline

```mermaid
graph LR
    subgraph "Query Execution"
        INPUT["User Query"] --> SUBPROCESS["subprocess.check_output"]
        SUBPROCESS --> RAW["Raw CLI Output"]
        RAW --> CLEAN["remove_data()"]
        CLEAN --> SPLIT["split('Search Response: ')"]
        SPLIT --> FINAL["Clean Response"]
    end
    
    subgraph "Environment Setup"
        ENV["os.environ.copy()"]
        TOKENS["GRAPHRAG_GLOBAL_SEARCH_MAX_TOKENS"]
        ENV --> SUBPROCESS
        TOKENS --> ENV
    end
```

### Integration Points

The Microsoft GraphRAG implementation integrates with the broader RAG ecosystem through:

- **LLM Integration**: Compatible with OpenAI and Azure OpenAI APIs
- **Document Processing**: Supports various input formats through the `graphrag` package
- **Evaluation Framework**: Can be integrated with evaluation systems like GroUSE (see [GroUSE Evaluation Framework](#9.1))
- **Production Deployment**: Extensible to vector databases for scalability (see [GraphRAG with Milvus](#6.3))

Sources: [all_rag_techniques/Microsoft_GraphRag.ipynb:256-282](), [all_rag_techniques/Microsoft_GraphRag.ipynb:340-381]()

---

# Page: GraphRAG with Milvus

# GraphRAG with Milvus

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/subscribe-button.svg](images/subscribe-button.svg)

</details>



## Purpose and Scope

This document covers the implementation of GraphRAG using Milvus as the sole vector database, eliminating the need for separate graph databases while maintaining multi-hop reasoning capabilities. This approach achieves Graph RAG functionality through intelligent vector retrieval, adjacency matrix operations, and LLM-based reranking.

For information about traditional GraphRAG implementations using explicit graph structures and NetworkX, see page 7.1. For Microsoft's GraphRAG implementation with community detection, see page 7.3.

## System Architecture Overview

The GraphRAG with Milvus system implements a unified approach that embeds entities and relationships as vectors while using mathematical operations to reconstruct graph-like reasoning paths. The system consists of four main stages: offline data preparation, vector storage, query processing, and intelligent reranking.

```mermaid
graph TB
    subgraph "Data Preparation Stage"
        TXT["Text Documents<br/>nano_dataset"]
        ENT["Entity Extraction<br/>entities: list[str]"]
        REL["Relationship Extraction<br/>relations: list[str]"]
        TRIP["Triplet Formation<br/>[Subject, Predicate, Object]"]
    end
    
    subgraph "Milvus Vector Database"
        EC["entity_collection<br/>create_milvus_collection()"]
        RC["relation_collection<br/>create_milvus_collection()"] 
        PC["passage_collection<br/>create_milvus_collection()"]
        ADJ["Adjacency Mappings<br/>entityid_2_relationids<br/>relationid_2_passageids"]
    end
    
    subgraph "Query Processing Stage"
        QP["User Query"]
        NER["Named Entity Recognition<br/>query_ner_list"]
        VS["Vector Similarity Search<br/>milvus_client.search()"]
        SE["Subgraph Expansion<br/>expand_subgraph()"]
    end
    
    subgraph "LLM Reranking Stage"
        LLM["ChatOpenAI<br/>gpt-4o, temperature=0"]
        COT["Chain-of-Thought Reasoning<br/>Structured Prompting"]
        RANK["Relevance Ranking<br/>rerank_relationships()"]
    end
    
    TXT --> ENT
    TXT --> REL
    ENT --> TRIP
    REL --> TRIP
    
    TRIP --> EC
    TRIP --> RC
    TXT --> PC
    TRIP --> ADJ
    
    QP --> NER
    QP --> VS
    VS --> EC
    VS --> RC
    VS --> SE
    SE --> ADJ
    
    SE --> LLM
    LLM --> COT
    COT --> RANK
    RANK --> PC
```

Sources: [all_rag_techniques/graphrag_with_milvus_vectordb.ipynb:69-84]()

## Data Model and Storage Architecture

The system transforms traditional text documents into three interconnected vector collections, each optimized for different retrieval patterns. This separation enables multi-modal retrieval strategies while maintaining graph connectivity through adjacency mappings.

### Three-Collection Design

```mermaid
graph LR
    subgraph "Milvus Collections (create_milvus_collection)"
        EC["entity_collection<br/>Schema: id, text, vector<br/>consistency_level='Strong'"]
        RC["relation_collection<br/>Schema: id, text, vector<br/>consistency_level='Strong'"]
        PC["passage_collection<br/>Schema: id, text, vector<br/>consistency_level='Strong'"]
    end
    
    subgraph "Adjacency Data Structures"
        E2R["entityid_2_relationids<br/>defaultdict(list)<br/>Maps entity IDs to relation IDs"]
        R2P["relationid_2_passageids<br/>defaultdict(list)<br/>Maps relation IDs to passage IDs"]
    end
    
    subgraph "Input Data (nano_dataset)"
        ENT["entities: list[str]<br/>Individual entity names"]
        REL["relations: list[str]<br/>Natural language sentences"]
        PASS["passages: list[str]<br/>Full text documents"]
    end
    
    ENT -->|milvus_insert| EC
    REL -->|milvus_insert| RC
    PASS -->|milvus_insert| PC
    
    ENT --> E2R
    REL --> E2R
    REL --> R2P
    PASS --> R2P
```

The `create_milvus_collection` function creates collections with consistent embedding dimensions, while the `milvus_insert` function handles batch insertion of embeddings with metadata.

Sources: [all_rag_techniques/graphrag_with_milvus_vectordb.ipynb:454-479](), [all_rag_techniques/graphrag_with_milvus_vectordb.ipynb:515-563]()

### Entity and Relationship Extraction

The system processes triplets in the format `[Subject, Predicate, Object]` and constructs relationships as natural language sentences. The `nano_dataset` provides sample data with mathematical relationships between historical figures, which is used to populate the three main data structures: `entities`, `relations`, and `passages`.

| Component | Data Structure | Example |
|-----------|----------------|---------|
| Entity | `entities: list[str]` | `"Jakob Bernoulli"`, `"Johann Bernoulli"` |
| Relationship | `relations: list[str]` | `"Jakob Bernoulli was the older brother of Johann Bernoulli"` |
| Passage | `passages: list[str]` | Full biographical descriptions |
| Triplet Format | `[subject, predicate, object]` | `["Jakob Bernoulli", "was the older brother of", "Johann Bernoulli"]` |

The relationship extraction concatenates triplet components into natural language sentences for embedding into the `relation_collection`. This allows semantic matching against user queries that describe relationships conceptually rather than using exact entity names.

Sources: [all_rag_techniques/graphrag_with_milvus_vectordb.ipynb:275-335](), [all_rag_techniques/graphrag_with_milvus_vectordb.ipynb:381-404]()

## Query Processing Pipeline

The query processing implements a sophisticated multi-stage approach combining semantic vector search with graph traversal logic. The pipeline uses dual-path retrieval followed by mathematical subgraph expansion.

### Dual-Path Retrieval Strategy

```mermaid
graph TD
    Q["User Query<br/>'What contribution did the son of Euler's teacher make?'"]
    
    subgraph "Path 1: Entity-Based Search"
        NER["Named Entity Recognition<br/>query_ner_list = ['Euler']"]
        EE["OpenAIEmbeddings.embed_documents()<br/>query_ner_embeddings"]
        ES["milvus_client.search()<br/>entity_collection<br/>entity_search_res"]
    end
    
    subgraph "Path 2: Relationship-Based Search"
        QE["OpenAIEmbeddings.embed_query()<br/>query_embedding"]
        RS["milvus_client.search()<br/>relation_collection<br/>relation_search_res"]
    end
    
    Q --> NER
    Q --> QE
    NER --> EE
    EE --> ES
    QE --> RS
    
    ES --> SE["expand_subgraph()<br/>target_degree=1"]
    RS --> SE
```

The `milvus_client.search` operations retrieve top-k similar entities and relationships, providing dual coverage for comprehensive information retrieval.

Sources: [all_rag_techniques/graphrag_with_milvus_vectordb.ipynb:627-652]()

### Subgraph Expansion Mathematics

The system uses adjacency matrices and matrix multiplication to efficiently compute multi-hop relationships. This mathematical approach eliminates the need for explicit graph traversal algorithms.

```mermaid
graph TB
    subgraph "Matrix Construction (scipy.sparse)"
        ERA["entity_relation_adj<br/>csr_matrix(len(entities) × len(relations))<br/>entity_relation_adj[i][j] = 1 if connected"]
        EA1["entity_adj_1_degree<br/>entity_relation_adj @ entity_relation_adj.T<br/>Computes 1-hop entity connections"]
        RA1["relation_adj_1_degree<br/>entity_relation_adj.T @ entity_relation_adj<br/>Computes 1-hop relation connections"]
    end
    
    subgraph "Multi-Degree Expansion Logic"
        TD["target_degree = 1<br/>Controls hop distance"]
        EAT["entity_adj_target_degree<br/>Matrix power for n-hop entities"]
        RAT["relation_adj_target_degree<br/>Matrix power for n-hop relations"]
        ERAT["entity_relation_adj_target_degree<br/>Combined n-hop connectivity"]
    end
    
    subgraph "Candidate Extraction"
        ER["expanded_relations_from_relation<br/>Relations connected to initial relations"]
        EE["expanded_relations_from_entity<br/>Relations connected to initial entities"]
        RC["relation_candidate_ids<br/>Union of both expansion paths"]
    end
    
    ERA --> EA1
    ERA --> RA1
    TD --> EAT
    TD --> RAT
    EAT --> ERAT
    
    RAT --> ER
    ERAT --> EE
    ER --> RC
    EE --> RC
```

The adjacency matrix `entity_relation_adj[i][j] = 1` indicates entity `i` participates in relationship `j`. Matrix powers compute n-hop connections efficiently. The implementation uses `scipy.sparse.csr_matrix` for memory efficiency on large graphs, and the `@` operator for matrix multiplication operations.

The `expand_subgraph` function performs the expansion:
1. Constructs `entity_relation_adj` from `entityid_2_relationids` mappings
2. Computes adjacency matrices at target degree using matrix multiplication
3. Extracts non-zero entries to identify connected relations
4. Returns expanded `relation_candidate_ids` for LLM reranking

Sources: [all_rag_techniques/graphrag_with_milvus_vectordb.ipynb:710-787]()

## LLM Reranking and Answer Generation

The final stage employs large language models to intelligently filter candidate relationships and generate responses. The `ChatOpenAI` model uses chain-of-thought reasoning to select the most relevant relationships for the query.

### Reranking Process

The system applies structured prompting to guide the LLM through logical reasoning. The `ChatOpenAI` instance is configured with model `gpt-4o` and `temperature=0` for deterministic outputs.

The reranking workflow:

1. **Query Analysis**: Break down information requirements
2. **Connection Identification**: Determine relevant relationship types  
3. **Relevance Reasoning**: Explain selection criteria using chain-of-thought
4. **Importance Ranking**: Order relationships by utility for answering the query

The LLM receives candidate relationships from `relation_candidate_ids` and evaluates each against the query. Selected relationship IDs are then used to retrieve associated passages from `relationid_2_passageids` mappings, which are retrieved from `passage_collection` using `milvus_client.get()` for final answer generation.

Sources: [all_rag_techniques/graphrag_with_milvus_vectordb.ipynb:217-221]()

## Key Implementation Components

### Core Classes and Functions

| Component | Type | Purpose | Configuration |
|-----------|------|---------|---------------|
| `MilvusClient` | Class | Vector database interface | Connects to Milvus instance |
| `ChatOpenAI` | Class | LLM for reranking and generation | `model="gpt-4o"`, `temperature=0` |
| `OpenAIEmbeddings` | Class | Text-to-vector transformation | `model="text-embedding-ada-002"` |
| `create_milvus_collection` | Function | Collection creation with schema | Creates collections with id, text, vector fields |
| `milvus_insert` | Function | Batch embedding insertion | `batch_size=512` for embeddings |
| `expand_subgraph` | Function | Multi-hop graph traversal | Uses sparse matrix operations |
| `rerank_relationships` | Function | LLM-based filtering | Structured prompt for relevance scoring |

### Collection Schema

Each Milvus collection created by `create_milvus_collection` follows a consistent schema:
- `id`: Integer identifier (primary key)
- `text`: Original text content (VARCHAR)
- `vector`: Embedding representation (FLOAT_VECTOR with dimension matching embedding model)
- `consistency_level`: "Strong" for immediate read-after-write consistency

The function creates collections with automatic ID assignment disabled (`enable_dynamic_field=True`), allowing explicit ID control for maintaining adjacency mappings.

### Adjacency Data Structures

Two Python dictionaries maintain graph connectivity:

- `entityid_2_relationids`: `defaultdict(list)` mapping entity IDs to relationship IDs
- `relationid_2_passageids`: `defaultdict(list)` mapping relationship IDs to passage IDs

These mappings enable efficient graph traversal without requiring a separate graph database. The adjacency information is used to construct sparse matrices (`csr_matrix`) for mathematical subgraph expansion operations.

Sources: [all_rag_techniques/graphrag_with_milvus_vectordb.ipynb:169-178](), [all_rag_techniques/graphrag_with_milvus_vectordb.ipynb:454-471]()

## Performance and Scalability Characteristics

The system achieves production-scale performance through several architectural decisions:

- **Sparse Matrix Operations**: `csr_matrix` enables efficient computation on large adjacency matrices
- **Batch Processing**: `batch_size = 512` for embedding insertion
- **Distributed Architecture**: Leverages Milvus's distributed capabilities
- **Vector Similarity**: Semantic search scales to billion-vector collections

The mathematical approach to subgraph expansion using matrix multiplication allows expansion of subgraphs containing thousands of entities in milliseconds, making the system highly scalable compared to traditional graph traversal algorithms.

Sources: [all_rag_techniques/graphrag_with_milvus_vectordb.ipynb:530-547](), [all_rag_techniques/graphrag_with_milvus_vectordb.ipynb:715-734]()

---

# Page: Self-Correcting RAG Systems

# Self-Improving RAG Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_rag_techniques/crag.ipynb](all_rag_techniques/crag.ipynb)
- [all_rag_techniques/self_rag.ipynb](all_rag_techniques/self_rag.ipynb)

</details>



## Purpose and Scope

This page documents the self-improving RAG techniques implemented in the RAG_Techniques repository. These techniques go beyond static retrieval approaches to create dynamic systems that can evaluate their own performance, correct errors, and adapt their behavior based on feedback and self-assessment.

The primary techniques covered in this document are:
1. Self-RAG: Self-evaluating RAG with dynamic retrieval decisions
2. CRAG: Corrective RAG with error correction mechanisms  
3. Adaptive Retrieval: Query-type aware retrieval strategies

## Overview of Self-Improving RAG Systems

Self-improving RAG systems represent advanced approaches that enhance retrieval quality through self-evaluation, error correction, and adaptive behavior. Unlike static implementations that perform fixed retrieval operations, these techniques introduce mechanisms for the system to assess its own performance, detect when corrections are needed, and dynamically adjust its behavior to improve results.

These systems implement several key self-improvement mechanisms:
- **Self-evaluation**: Assessing the quality and relevance of retrieved information
- **Dynamic retrieval decisions**: Determining when retrieval is necessary or sufficient
- **Error correction**: Detecting and correcting poor retrieval results
- **Adaptive strategies**: Adjusting retrieval approaches based on query characteristics
- **Performance feedback**: Learning from previous interactions to improve future responses

### Self-Improving RAG Architecture

```mermaid
flowchart TD
    subgraph "Self-Improving RAG Techniques"
        SelfRAG["Self-RAG"]
        CRAG["Corrective RAG (CRAG)"]
        AdaptiveRAG["Adaptive Retrieval"]
    end
    
    subgraph "Self-Evaluation Components"
        RetrievalDecision["retrieval_chain"]
        RelevanceEval["relevance_chain"]
        SupportAssess["support_chain"]
        UtilityEval["utility_chain"]
    end
    
    subgraph "Correction Mechanisms"
        RetrievalEvaluator["retrieval_evaluator()"]
        KnowledgeRefinement["knowledge_refinement()"]
        WebSearch["DuckDuckGoSearchResults"]
        QueryRewriter["rewrite_query()"]
    end
    
    subgraph "Adaptive Strategies"
        QueryClassifier["QueryClassifier"]
        FactualStrategy["FactualRetrievalStrategy"]
        AnalyticalStrategy["AnalyticalRetrievalStrategy"]
        OpinionStrategy["OpinionRetrievalStrategy"]
        ContextualStrategy["ContextualRetrievalStrategy"]
    end
    
    SelfRAG --> RetrievalDecision
    SelfRAG --> RelevanceEval
    SelfRAG --> SupportAssess
    SelfRAG --> UtilityEval
    
    CRAG --> RetrievalEvaluator
    CRAG --> KnowledgeRefinement
    CRAG --> WebSearch
    CRAG --> QueryRewriter
    
    AdaptiveRAG --> QueryClassifier
    QueryClassifier --> FactualStrategy & AnalyticalStrategy & OpinionStrategy & ContextualStrategy
```

Sources: [all_rag_techniques/self_rag.ipynb:206-250](), [all_rag_techniques/crag.ipynb:233-274](), [all_rag_techniques/adaptive_retrieval.ipynb:186-202]()

## Self-RAG: Self-Evaluating Retrieval

Self-RAG implements a multi-step self-evaluation process that dynamically decides whether retrieval is necessary, evaluates the relevance of retrieved documents, and assesses the quality of generated responses.

### Self-RAG Process Flow

The Self-RAG system follows a comprehensive evaluation workflow:

1. **Retrieval Decision**: Determines if retrieval is necessary for the given query
2. **Document Retrieval**: Fetches relevant documents when needed  
3. **Relevance Evaluation**: Assesses retrieved document relevance to the query
4. **Response Generation**: Creates responses using relevant contexts
5. **Support Assessment**: Evaluates how well responses are supported by context
6. **Utility Evaluation**: Rates the usefulness of generated responses

### Self-RAG Implementation Architecture

```mermaid
flowchart TD
    Query["Query Input"] --> RetrievalDecision["retrieval_chain.invoke()"]
    RetrievalDecision -->|"Yes"| DocumentRetrieval["vectorstore.similarity_search()"]
    RetrievalDecision -->|"No"| DirectGeneration["generation_chain.invoke()"]
    
    DocumentRetrieval --> RelevanceEval["relevance_chain.invoke()"]
    RelevanceEval -->|"Relevant"| ResponseGen["generation_chain.invoke()"]
    RelevanceEval -->|"Irrelevant"| DirectGeneration
    
    ResponseGen --> SupportAssess["support_chain.invoke()"]
    SupportAssess --> UtilityEval["utility_chain.invoke()"]
    
    SupportAssess --> ResponseSelection["Select best response"]
    UtilityEval --> ResponseSelection
    
    DirectGeneration --> FinalResponse["Return response"]
    ResponseSelection --> FinalResponse
```

### Core Self-Evaluation Classes

The Self-RAG implementation uses structured output classes for each evaluation step:

| Class | Purpose | Output Format |
|-------|---------|---------------|
| `RetrievalResponse` | Retrieval necessity decision | "Yes" or "No" |
| `RelevanceResponse` | Document relevance assessment | "Relevant" or "Irrelevant" |
| `GenerationResponse` | Response generation | Generated text |
| `SupportResponse` | Context support evaluation | "Fully supported", "Partially supported", "No support" |
| `UtilityResponse` | Response utility rating | Integer score 1-5 |

Sources: [all_rag_techniques/self_rag.ipynb:14-63](), [all_rag_techniques/self_rag.ipynb:206-250](), [all_rag_techniques/self_rag.ipynb:257-332]()

## CRAG: Corrective Retrieval-Augmented Generation

CRAG extends standard RAG by implementing dynamic correction mechanisms that evaluate retrieved information quality and automatically correct the retrieval process when needed. The system combines local knowledge bases with web search to ensure accurate and current information.

### CRAG Correction Logic

CRAG uses relevance scoring to determine the appropriate action:

| Relevance Score | Action | Implementation |
|----------------|--------|----------------|
| > 0.7 | **Correct**: Use retrieved document | Use most relevant document as-is |
| < 0.3 | **Incorrect**: Perform web search | Replace with web search results |
| 0.3 - 0.7 | **Ambiguous**: Combine sources | Merge retrieved document with web search |

### CRAG Process Architecture

```mermaid
flowchart TD
    Query["User Query"] --> DocumentRetrieval["retrieve_documents()"]
    DocumentRetrieval --> EvaluateRelevance["evaluate_documents()"]
    
    EvaluateRelevance -->|"Score > 0.7"| UseDocument["Use retrieved document"]
    EvaluateRelevance -->|"Score < 0.3"| WebSearch["perform_web_search()"]
    EvaluateRelevance -->|"0.3 ≤ Score ≤ 0.7"| CombineSources["Combine document + web search"]
    
    WebSearch --> QueryRewriter["rewrite_query()"]
    QueryRewriter --> DuckDuckGo["search.run()"]
    DuckDuckGo --> KnowledgeRefinement["knowledge_refinement()"]
    
    CombineSources --> KnowledgeRefinement
    CombineSources --> UseDocument
    
    UseDocument --> ResponseGen["generate_response()"]
    KnowledgeRefinement --> ResponseGen
    ResponseGen --> FinalResponse["Return response with sources"]
```

### CRAG Core Functions

The CRAG implementation provides several key correction functions:

- `retrieval_evaluator(query, document)`: Scores document relevance (0-1 scale)
- `knowledge_refinement(document)`: Extracts key information as bullet points  
- `rewrite_query(query)`: Optimizes queries for web search
- `parse_search_results(results)`: Processes web search results
- `crag_process(query, faiss_index)`: Orchestrates the complete correction workflow

Sources: [all_rag_techniques/crag.ipynb:14-73](), [all_rag_techniques/crag.ipynb:233-274](), [all_rag_techniques/crag.ipynb:315-393](), [all_rag_techniques/crag.ipynb:399-461]()

## Adaptive Retrieval as Self-Improvement

Adaptive Retrieval represents another form of self-improving RAG by dynamically adjusting retrieval strategies based on query classification. This technique recognizes that different types of questions require different retrieval approaches for optimal results.

### Adaptive Query Classification

The `QueryClassifier` categorizes queries into four types, each triggering different self-improving behaviors:

| Query Type | Self-Improvement Strategy | Implementation |
|------------|--------------------------|----------------|
| Factual | Enhanced query precision + LLM ranking | `FactualRetrievalStrategy.retrieve()` |
| Analytical | Multi-aspect sub-queries + diversity selection | `AnalyticalRetrievalStrategy.retrieve()` |
| Opinion | Viewpoint identification + perspective balancing | `OpinionRetrievalStrategy.retrieve()` |
| Contextual | Context incorporation + context-aware ranking | `ContextualRetrievalStrategy.retrieve()` |

### Adaptive Self-Improvement Architecture

The adaptive system implements self-improvement through strategy-specific optimizations:

1. `QueryClassifier` - Uses LLM to classify query types
2. `BaseRetrievalStrategy` - Provides common retrieval infrastructure
3. Strategy implementations with self-improving behaviors:
   - `FactualRetrievalStrategy` - LLM query enhancement and relevance scoring
   - `AnalyticalRetrievalStrategy` - Sub-query generation and diversity optimization
   - `OpinionRetrievalStrategy` - Viewpoint detection and balanced selection
   - `ContextualRetrievalStrategy` - Context-aware query modification
4. `AdaptiveRetriever` - Routes queries to optimal strategies
5. `AdaptiveRAG` - Orchestrates the complete adaptive system

### Adaptive Self-Improvement Flow

```mermaid
flowchart TD
    UserQuery["User Query"] --> QueryClassifier["QueryClassifier.classify()"]
    QueryClassifier -- "Factual" --> FactualStrategy["FactualRetrievalStrategy.retrieve()"]
    QueryClassifier -- "Analytical" --> AnalyticalStrategy["AnalyticalRetrievalStrategy.retrieve()"]
    QueryClassifier -- "Opinion" --> OpinionStrategy["OpinionRetrievalStrategy.retrieve()"] 
    QueryClassifier -- "Contextual" --> ContextualStrategy["ContextualRetrievalStrategy.retrieve()"]
    
    FactualStrategy --> EnhanceQuery["enhanced_query_prompt | self.llm"]
    EnhanceQuery --> DBSimilarity1["self.db.similarity_search()"]
    DBSimilarity1 --> LLMRanking1["ranking_chain.invoke()"]
    
    AnalyticalStrategy --> SubQueries["sub_queries_chain.invoke()"]
    SubQueries --> MultiRetrieve["Multiple self.db.similarity_search()"]
    MultiRetrieve --> DiversitySelection["diversity_chain.invoke()"]
    
    OpinionStrategy --> ViewpointID["viewpoints_chain.invoke()"]
    ViewpointID --> PerspectiveQueries["Viewpoint-based queries"]
    PerspectiveQueries --> DBSimilarity2["self.db.similarity_search()"]
    DBSimilarity2 --> OpinionSelection["opinion_chain.invoke()"]
    
    ContextualStrategy --> ContextIncorporation["context_chain.invoke()"]
    ContextIncorporation --> DBSimilarity3["self.db.similarity_search()"]
    DBSimilarity3 --> ContextAwareRanking["ranking_chain.invoke()"]
    
    LLMRanking1 & DiversitySelection & OpinionSelection & ContextAwareRanking --> AdaptiveRetriever["AdaptiveRetriever.get_relevant_documents()"]
    
    AdaptiveRetriever --> RAGResponse["self.llm_chain.invoke()"]
```

Sources: [all_rag_techniques/adaptive_retrieval.ipynb:247-278](), [all_rag_techniques/adaptive_retrieval.ipynb:300-332](), [all_rag_techniques/adaptive_retrieval.ipynb:348-377](), [all_rag_techniques/adaptive_retrieval.ipynb:393-427]()

## Implementation Architecture

### Self-RAG Implementation

The Self-RAG system is implemented through the `self_rag()` function that orchestrates the complete self-evaluation workflow:

```
def self_rag(query, vectorstore, top_k=3):
    # Step 1: Determine if retrieval is necessary
    retrieval_decision = retrieval_chain.invoke({"query": query}).response
    
    if retrieval_decision == 'yes':
        # Steps 2-6: Full retrieval and evaluation pipeline
        docs = vectorstore.similarity_search(query, k=top_k)
        # Relevance evaluation, response generation, support assessment, utility evaluation
        # Select best response based on support and utility scores
    else:
        # Generate without retrieval
        return generation_chain.invoke({"query": query, "context": "No retrieval necessary."})
```

### CRAG Implementation

The CRAG system is implemented through the `crag_process()` function that handles dynamic correction:

```
def crag_process(query: str, faiss_index: FAISS) -> str:
    # Retrieve and evaluate documents
    retrieved_docs = retrieve_documents(query, faiss_index)
    eval_scores = evaluate_documents(query, retrieved_docs)
    max_score = max(eval_scores)
    
    # Dynamic correction based on relevance scores
    if max_score > 0.7:
        # Use retrieved document
    elif max_score < 0.3:
        # Perform web search correction
    else:
        # Combine retrieved document and web search
```

### Adaptive Retrieval Implementation

The `AdaptiveRetriever` routes queries to specialized strategies based on automatic classification:

```
class AdaptiveRetriever:
    def __init__(self, texts: List[str]):
        self.classifier = QueryClassifier()
        self.strategies = {
            "Factual": FactualRetrievalStrategy(texts),
            "Analytical": AnalyticalRetrievalStrategy(texts),
            "Opinion": OpinionRetrievalStrategy(texts),
            "Contextual": ContextualRetrievalStrategy(texts)
        }

    def get_relevant_documents(self, query: str) -> List[Document]:
        category = self.classifier.classify(query)
        return self.strategies[category].retrieve(query)
```

Sources: [all_rag_techniques/self_rag.ipynb:261-332](), [all_rag_techniques/crag.ipynb:403-461](), [all_rag_techniques/adaptive_retrieval.ipynb:443-457]()

## Comparative Analysis of Self-Improving Techniques

### Technical Comparison

| Technique | Self-Improvement Mechanism | Correction Strategy | Implementation Complexity |
|-----------|----------------------------|---------------------|-------------------------|
| Self-RAG | Multi-step self-evaluation | Response quality assessment | High |
| CRAG | Relevance-based correction | Dynamic source switching | Medium-High |
| Adaptive Retrieval | Query-type optimization | Strategy adaptation | High |

### Performance Characteristics

| Technique | Latency Impact | API Cost | Use Cases |
|-----------|---------------|----------|-----------|
| Self-RAG | High (multiple LLM calls) | High | Quality-critical applications |
| CRAG | Medium (conditional web search) | Medium-High | Information currency requirements |
| Adaptive Retrieval | Medium (classification + strategy) | Medium | Diverse query environments |

### Integration Patterns

These self-improving techniques can be combined for enhanced capabilities:

- **Self-RAG + CRAG**: Use Self-RAG evaluation to trigger CRAG corrections
- **Adaptive + CRAG**: Apply CRAG corrections within specific adaptive strategies  
- **All Three**: Comprehensive self-improving system with classification, evaluation, and correction

Sources: [all_rag_techniques/self_rag.ipynb:49-63](), [all_rag_techniques/crag.ipynb:61-73](), [all_rag_techniques/adaptive_retrieval.ipynb:80-94]()

## Using Self-Improving RAG Systems

### Selection Criteria

| System Requirements | Recommended Technique | Justification |
|-------------------|---------------------|---------------|
| High-quality responses crucial | Self-RAG | Comprehensive evaluation pipeline |
| Information currency important | CRAG | Dynamic web search integration |
| Diverse query types | Adaptive Retrieval | Query-specific optimization |
| Resource-constrained environment | Adaptive Retrieval | Conditional complexity |
| Research/academic applications | Self-RAG + CRAG | Maximum accuracy and currency |

### Integration with Other RAG Techniques

Self-improving systems enhance other RAG techniques:

- **Query Enhancement**: Self-RAG evaluation can validate query transformations
- **Reranking**: CRAG relevance scoring complements reranking approaches
- **Context Enrichment**: Adaptive strategies can select optimal context enhancement methods
- **Hierarchical Systems**: Self-evaluation can guide tier selection in hierarchical indices

### Implementation Example

Combining Self-RAG evaluation with CRAG correction mechanisms:

```python
# Self-RAG determines if retrieval is needed
if self_rag_retrieval_decision(query) == 'yes':
    # CRAG performs corrective retrieval with evaluation
    response = crag_process(query, vectorstore)
    
    # Self-RAG evaluates the final response quality
    support_score = assess_support(response, context)
    utility_score = evaluate_utility(query, response)
    
    if support_score == 'no support' or utility_score < 3:
        # Trigger additional correction mechanisms
        response = perform_additional_correction(query, context)
```

Sources: [all_rag_techniques/self_rag.ipynb:266-332](), [all_rag_techniques/crag.ipynb:408-461]()

## Performance Considerations

Self-improving RAG systems provide enhanced quality at the cost of increased computational requirements:

### Resource Usage

| Technique | LLM Calls per Query | Network Requests | Memory Impact |
|-----------|-------------------|------------------|---------------|
| Self-RAG | 4-6 (evaluation chains) | 0-1 (retrieval only) | Low |
| CRAG | 2-4 (evaluation + refinement) | 1-2 (potential web search) | Medium |
| Adaptive Retrieval | 2-5 (classification + strategy) | 0-1 (retrieval only) | Low-Medium |

### Optimization Strategies

- **Caching**: Cache query classifications and relevance evaluations for similar queries
- **Thresholds**: Adjust Self-RAG evaluation thresholds to balance quality vs. speed
- **Conditional Processing**: Use simpler techniques for low-stakes queries
- **Batch Processing**: Group evaluations when possible to reduce API call overhead

### Configuration Options

Production implementations should provide configurable behavior:

```python
# Configurable Self-RAG thresholds
self_rag_config = {
    'retrieval_threshold': 0.5,  # When to trigger retrieval
    'relevance_threshold': 0.7,  # When documents are considered relevant
    'utility_threshold': 3       # Minimum acceptable utility score
}

# Configurable CRAG correction levels  
crag_config = {
    'high_relevance_threshold': 0.7,   # Use document as-is
    'low_relevance_threshold': 0.3,    # Trigger web search
    'enable_web_search': True          # Allow external search
}
```

Sources: [all_rag_techniques/self_rag.ipynb:261-332](), [all_rag_techniques/crag.ipynb:415-461]()

## Conclusion

Iterative and adaptive techniques represent a significant advancement in RAG systems, moving beyond static retrievals to dynamic approaches that can handle complex information needs more effectively. By incorporating mechanisms for adaptation and progressive refinement, these techniques substantially improve result quality at the cost of some additional complexity and processing time.

These techniques are particularly valuable for applications dealing with diverse query types or complex information needs that cannot be adequately addressed by simpler RAG systems.

Sources: [README.md:352-380](), [all_rag_techniques/adaptive_retrieval.ipynb:7-87]()

---

# Page: Self-RAG

# Self-RAG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_rag_techniques/crag.ipynb](all_rag_techniques/crag.ipynb)
- [all_rag_techniques/self_rag.ipynb](all_rag_techniques/self_rag.ipynb)

</details>



Self-RAG (Self-Reflective Retrieval-Augmented Generation) is an advanced RAG system that dynamically evaluates whether retrieval is necessary, assesses the relevance and quality of retrieved information, and selects the best response through multi-dimensional evaluation. Unlike static RAG pipelines, Self-RAG implements a six-stage evaluation process that determines when to retrieve, filters irrelevant documents, generates multiple candidate responses, and selects the best output based on support and utility metrics.

For the related Corrective RAG technique, see [Corrective RAG (CRAG)](#8.2). For basic RAG implementations, see [Simple RAG Implementation](#2.1). For other adaptive strategies, see [Adaptive Retrieval](#5.4).

## System Architecture

Self-RAG implements a six-stage evaluation pipeline where each stage uses structured Pydantic outputs and LangChain chains to make specific decisions. The system can generate responses with or without retrieval based on the initial assessment, and when retrieval is used, it evaluates multiple candidate responses to select the best one.

**Self-RAG Six-Stage Pipeline**
```mermaid
graph TB
    A["Query Input"] --> B["Stage 1: retrieval_chain"]
    B --> C{"RetrievalResponse<br/>response field"}
    C -->|"'yes'"| D["Stage 2: vectorstore.similarity_search<br/>k=top_k parameter"]
    C -->|"'no'"| E["generation_chain<br/>context='No retrieval necessary'"]
    
    D --> F["Stage 3: relevance_chain<br/>for each document"]
    F --> G["Filter by RelevanceResponse<br/>response='relevant'"]
    
    G --> H{"relevant_contexts list"}
    H -->|"Empty"| E
    H -->|"Not Empty"| I["Stage 4: generation_chain<br/>for each relevant_context"]
    
    I --> J["Stage 5: support_chain<br/>for each response"]
    J --> K["SupportResponse<br/>'fully supported'/'partially supported'/'no support'"]
    
    K --> L["Stage 6: utility_chain<br/>for each response"]
    L --> M["UtilityResponse<br/>int 1-5"]
    
    M --> N["responses list<br/>tuples of response, support, utility"]
    N --> O["max function<br/>key=lambda x: x[1]=='fully supported', x[2]"]
    O --> P["Return best_response[0]"]
    
    E --> P
    P --> Q["End"]
    
    style B fill:#e1f5ff
    style F fill:#e1f5ff
    style I fill:#e1f5ff
    style J fill:#e1f5ff
    style L fill:#e1f5ff
```

Sources: [all_rag_techniques/self_rag.ipynb:259-324]()

## Core Components

Self-RAG uses five distinct Pydantic models paired with LangChain chains to implement structured evaluation at each stage:

| Stage | Pydantic Model | Chain Variable | Output Field | Output Type | Purpose |
|-------|----------------|----------------|--------------|-------------|---------|
| 1. Retrieval Decision | `RetrievalResponse` | `retrieval_chain` | `response` | `str` ("Yes"/"No") | Determines if retrieval is necessary |
| 2. Document Retrieval | N/A | `vectorstore.similarity_search` | `List[Document]` | Documents | Fetches top-k similar documents |
| 3. Relevance Evaluation | `RelevanceResponse` | `relevance_chain` | `response` | `str` ("Relevant"/"Irrelevant") | Filters relevant documents |
| 4. Response Generation | `GenerationResponse` | `generation_chain` | `response` | `str` | Generates candidate responses |
| 5. Support Assessment | `SupportResponse` | `support_chain` | `response` | `str` ("Fully supported"/"Partially supported"/"No support") | Evaluates grounding in context |
| 6. Utility Evaluation | `UtilityResponse` | `utility_chain` | `response` | `int` (1-5) | Rates response usefulness |

Sources: [all_rag_techniques/self_rag.ipynb:203-243]()

## The self_rag Function

The `self_rag` function at [all_rag_techniques/self_rag.ipynb:259-324]() orchestrates the complete six-stage pipeline:

**Function Signature and Main Logic Flow**
```python
def self_rag(query, vectorstore, top_k=3):
    # Stage 1: Retrieval decision
    input_data = {"query": query}
    retrieval_decision = retrieval_chain.invoke(input_data).response.strip().lower()
    
    if retrieval_decision == 'yes':
        # Stage 2: Retrieve documents
        docs = vectorstore.similarity_search(query, k=top_k)
        contexts = [doc.page_content for doc in docs]
        
        # Stage 3: Evaluate relevance
        relevant_contexts = []
        for context in contexts:
            input_data = {"query": query, "context": context}
            relevance = relevance_chain.invoke(input_data).response.strip().lower()
            if relevance == 'relevant':
                relevant_contexts.append(context)
        
        # If no relevant contexts, generate without retrieval
        if not relevant_contexts:
            input_data = {"query": query, "context": "No relevant context found."}
            return generation_chain.invoke(input_data).response
        
        # Stages 4-6: Generate, assess support, evaluate utility
        responses = []
        for context in relevant_contexts:
            # Stage 4: Generate response
            response = generation_chain.invoke({"query": query, "context": context}).response
            
            # Stage 5: Assess support
            support = support_chain.invoke({"response": response, "context": context}).response.strip().lower()
            
            # Stage 6: Evaluate utility
            utility = int(utility_chain.invoke({"query": query, "response": response}).response)
            
            responses.append((response, support, utility))
        
        # Select best response
        best_response = max(responses, key=lambda x: (x[1] == 'fully supported', x[2]))
        return best_response[0]
    else:
        # Generate without retrieval
        return generation_chain.invoke({"query": query, "context": "No retrieval necessary."}).response
```

Sources: [all_rag_techniques/self_rag.ipynb:259-324]()

## Structured Output Models

Self-RAG defines five Pydantic models to enforce structured outputs from the LLM at each evaluation stage. Each model is used with `llm.with_structured_output()` to ensure consistent, parseable responses:

**Model Definitions and Constraints**
```python
class RetrievalResponse(BaseModel):
    response: str = Field(..., title="Determines if retrieval is necessary", 
                         description="Output only 'Yes' or 'No'.")

class RelevanceResponse(BaseModel):
    response: str = Field(..., title="Determines if context is relevant", 
                         description="Output only 'Relevant' or 'Irrelevant'.")

class GenerationResponse(BaseModel):
    response: str = Field(..., title="Generated response", 
                         description="The generated response.")

class SupportResponse(BaseModel):
    response: str = Field(..., title="Determines if response is supported", 
                         description="Output 'Fully supported', 'Partially supported', or 'No support'.")

class UtilityResponse(BaseModel):
    response: int = Field(..., title="Utility rating", 
                         description="Rate the utility of the response from 1 to 5.")
```

Sources: [all_rag_techniques/self_rag.ipynb:203-236]()

**Chain Creation Pattern**

Each chain is created by composing a `PromptTemplate` with the LLM and structured output model:

```python
retrieval_chain = retrieval_prompt | llm.with_structured_output(RetrievalResponse)
relevance_chain = relevance_prompt | llm.with_structured_output(RelevanceResponse)
generation_chain = generation_prompt | llm.with_structured_output(GenerationResponse)
support_chain = support_prompt | llm.with_structured_output(SupportResponse)
utility_chain = utility_prompt | llm.with_structured_output(UtilityResponse)
```

Sources: [all_rag_techniques/self_rag.ipynb:239-243]()

## Prompt Templates

Each evaluation stage uses a specific `PromptTemplate` that defines the LLM's task:

**Stage 1: Retrieval Decision**
```python
retrieval_prompt = PromptTemplate(
    input_variables=["query"],
    template="Given the query '{query}', determine if retrieval is necessary. Output only 'Yes' or 'No'."
)
```

**Stage 3: Relevance Evaluation**
```python
relevance_prompt = PromptTemplate(
    input_variables=["query", "context"],
    template="Given the query '{query}' and the context '{context}', determine if the context is relevant. Output only 'Relevant' or 'Irrelevant'."
)
```

**Stage 4: Response Generation**
```python
generation_prompt = PromptTemplate(
    input_variables=["query", "context"],
    template="Given the query '{query}' and the context '{context}', generate a response."
)
```

**Stage 5: Support Assessment**
```python
support_prompt = PromptTemplate(
    input_variables=["response", "context"],
    template="Given the response '{response}' and the context '{context}', determine if the response is supported by the context. Output 'Fully supported', 'Partially supported', or 'No support'."
)
```

**Stage 6: Utility Evaluation**
```python
utility_prompt = PromptTemplate(
    input_variables=["query", "response"],
    template="Given the query '{query}' and the response '{response}', rate the utility of the response from 1 to 5."
)
```

Sources: [all_rag_techniques/self_rag.ipynb:205-236]()

## Response Selection Mechanism

Self-RAG selects the best response from multiple candidates using a two-tier ranking system:

**Selection Logic Flow**
```mermaid
graph TB
    A["responses list<br/>List[Tuple[str, str, int]]"] --> B["Each tuple contains:<br/>response, support, utility"]
    B --> C["max function with custom key"]
    C --> D["Primary criterion:<br/>x[1] == 'fully supported'<br/>Boolean comparison"]
    D --> E["Secondary criterion:<br/>x[2]<br/>Utility score 1-5"]
    E --> F["Python tuple comparison:<br/>True > False<br/>Higher utility > Lower utility"]
    F --> G["best_response tuple selected"]
    G --> H["Return best_response[0]<br/>Extract response string"]
    
    style C fill:#ffe6e6
    style D fill:#e6f3ff
    style E fill:#e6f3ff
```

The selection uses Python's tuple comparison behavior:
```python
best_response = max(responses, key=lambda x: (x[1] == 'fully supported', x[2]))
```

This creates a tuple `(bool, int)` for each response where:
- Primary sort: `True` (fully supported) ranks higher than `False` (not fully supported)
- Secondary sort: Higher utility scores (4, 5) rank higher than lower scores (1, 2, 3)

**Selection Priority Table**

| Support Level | Utility Score | Selection Priority |
|---------------|---------------|-------------------|
| Fully supported | 5 | Highest |
| Fully supported | 4 | High |
| Fully supported | 3 | Medium-High |
| Fully supported | 2 | Medium |
| Fully supported | 1 | Medium-Low |
| Partially supported / No support | 5 | Low |
| Partially supported / No support | 1-4 | Lowest |

Sources: [all_rag_techniques/self_rag.ipynb:315-318]()

## System Integration and Dependencies

Self-RAG integrates with LangChain, OpenAI, and the repository's helper functions:

**Dependency Graph**
```mermaid
graph TB
    subgraph "External Services"
        A["OpenAI API<br/>os.environ['OPENAI_API_KEY']"]
    end
    
    subgraph "LangChain Framework"
        B["ChatOpenAI<br/>model='gpt-4o-mini'<br/>max_tokens=1000<br/>temperature=0"]
        C["PromptTemplate<br/>input_variables, template"]
        D["with_structured_output<br/>Pydantic model binding"]
        E["langchain_core.pydantic_v1<br/>BaseModel, Field"]
    end
    
    subgraph "Helper Functions"
        F["encode_pdf<br/>from helper_functions"]
        G["FAISS vectorstore<br/>text-embedding-ada-002"]
    end
    
    subgraph "Self-RAG Implementation"
        H["self_rag function<br/>query, vectorstore, top_k"]
        I["5 Pydantic Models<br/>RetrievalResponse<br/>RelevanceResponse<br/>GenerationResponse<br/>SupportResponse<br/>UtilityResponse"]
        J["5 LangChain Chains<br/>retrieval_chain<br/>relevance_chain<br/>generation_chain<br/>support_chain<br/>utility_chain"]
    end
    
    A --> B
    B --> D
    E --> I
    C --> J
    D --> J
    I --> J
    F --> G
    G --> H
    B --> J
    J --> H
    
    style H fill:#ffe6e6
    style J fill:#e6f3ff
```

**Initialization Sequence**
```python
# 1. Load environment and initialize LLM
load_dotenv()
os.environ["OPENAI_API_KEY"] = os.getenv('OPENAI_API_KEY')
llm = ChatOpenAI(model="gpt-4o-mini", max_tokens=1000, temperature=0)

# 2. Create vector store
vectorstore = encode_pdf(path)

# 3. Define Pydantic models
class RetrievalResponse(BaseModel): ...
class RelevanceResponse(BaseModel): ...
# ... other models

# 4. Create chains
retrieval_chain = retrieval_prompt | llm.with_structured_output(RetrievalResponse)
# ... other chains

# 5. Execute self_rag
response = self_rag(query, vectorstore, top_k=3)
```

Sources: [all_rag_techniques/self_rag.ipynb:108-124](), [all_rag_techniques/self_rag.ipynb:167-188]()

## Key Design Principles

Self-RAG implements several important design principles that distinguish it from traditional RAG systems:

| Principle | Implementation | Benefit |
|-----------|----------------|---------|
| **Dynamic Retrieval** | Stage 1 decision (`retrieval_chain`) | Avoids unnecessary retrieval for queries that can be answered directly |
| **Relevance Filtering** | Stage 3 filtering (`relevance_chain`) | Eliminates noisy, irrelevant contexts before generation |
| **Multi-Candidate Generation** | Stage 4 loop over `relevant_contexts` | Creates multiple response options for comparison |
| **Grounding Assessment** | Stage 5 support evaluation (`support_chain`) | Ensures responses are backed by retrieved context |
| **Utility Scoring** | Stage 6 usefulness rating (`utility_chain`) | Prioritizes responses that address the query effectively |
| **Fallback Mechanisms** | No relevant contexts → direct generation | Gracefully handles scenarios where retrieval fails |

**Benefits of the Multi-Stage Approach**

1. **Accuracy**: By assessing support (how well grounded responses are), Self-RAG produces factually accurate outputs
2. **Relevance**: Filtering documents before generation reduces hallucination from irrelevant context
3. **Flexibility**: Can operate with or without retrieval based on query characteristics
4. **Quality Assurance**: Multi-dimensional evaluation (support + utility) provides robust response selection
5. **Transparency**: Explicit evaluation stages make the system's decision-making process interpretable

Sources: [all_rag_techniques/self_rag.ipynb:14-56]()

## Usage Examples and Testing

Both systems provide example implementations with different query types:

**Self-RAG Test Cases:**
- High relevance query: `"What is the impact of climate change on the environment?"`
- Low relevance query: `"how did harry beat quirrell?"`

**CRAG Test Cases:**
- Document-relevant query: `"What are the main causes of climate change?"`
- Out-of-domain query: `"how did harry beat quirrell?"`

The systems demonstrate different behaviors based on query-document relevance, with Self-RAG focusing on multi-step evaluation and CRAG emphasizing dynamic correction through external search.

Sources: [all_rag_techniques/self_rag.ipynb:347-372](), [all_rag_techniques/crag.ipynb:477-500]()

---

# Page: Corrective RAG (CRAG)

# Corrective RAG (CRAG)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_rag_techniques/crag.ipynb](all_rag_techniques/crag.ipynb)
- [all_rag_techniques/self_rag.ipynb](all_rag_techniques/self_rag.ipynb)

</details>



## Purpose and Scope

This document describes the Corrective RAG (CRAG) implementation, which extends standard RAG systems with dynamic relevance evaluation and multi-source knowledge correction. CRAG evaluates retrieved document relevance and selectively integrates web search results based on a three-tier scoring threshold system (>0.7 direct use, <0.3 web search, 0.3-0.7 hybrid). The system addresses the problem of irrelevant or outdated retrieved information through automated correction strategies.

For information about Self-RAG's multi-stage evaluation approach, see [Self-RAG](#8.1).

Sources: [all_rag_techniques/crag.ipynb:7-66]()

---

## Core Architecture

### Three-Tier Correction Strategy

CRAG operates on a relevance score-based decision framework with three distinct pathways:

| Relevance Score | Action | Knowledge Source | Processing |
|----------------|--------|------------------|------------|
| > 0.7 | **Correct** - High confidence | Retrieved document | Direct use (no refinement) |
| < 0.3 | **Incorrect** - Low confidence | Web search only | Query rewriting + knowledge refinement |
| 0.3 - 0.7 | **Ambiguous** - Medium confidence | Hybrid (both sources) | Combine refined retrieval + web results |

This threshold-based routing ensures that responses use the most appropriate knowledge source based on retrieval quality.

Sources: [all_rag_techniques/crag.ipynb:42-44](), [all_rag_techniques/crag.ipynb:425-440]()

---

## System Components and Data Flow

### CRAG Pipeline Architecture

```mermaid
graph TB
    Query["User Query"]
    
    Retrieve["retrieve_documents()<br/>FAISS similarity_search<br/>k=3 documents"]
    
    Evaluate["evaluate_documents()<br/>retrieval_evaluator()<br/>scores 0.0-1.0"]
    
    Decision{"max(scores)<br/>threshold check"}
    
    High["Score > 0.7<br/>HIGH CONFIDENCE"]
    Low["Score < 0.3<br/>LOW CONFIDENCE"]
    Ambig["0.3 ≤ Score ≤ 0.7<br/>AMBIGUOUS"]
    
    DirectUse["Use best_doc<br/>raw content<br/>no refinement"]
    
    WebOnly["perform_web_search()<br/>1. rewrite_query()<br/>2. DuckDuckGoSearchResults<br/>3. knowledge_refinement()"]
    
    Hybrid["Hybrid Processing<br/>1. knowledge_refinement(best_doc)<br/>2. perform_web_search(query)<br/>3. Concatenate results"]
    
    SourceDirect["sources = [('Retrieved document', '')]"]
    SourceWeb["sources = web search titles+links"]
    SourceBoth["sources = retrieval + web"]
    
    Generate["generate_response()<br/>PromptTemplate + ChatOpenAI<br/>includes sources in output"]
    
    Response["Final Response<br/>with source attribution"]
    
    Query --> Retrieve
    Retrieve --> Evaluate
    Evaluate --> Decision
    
    Decision -->|">0.7"| High
    Decision -->|"<0.3"| Low
    Decision -->|"0.3-0.7"| Ambig
    
    High --> DirectUse
    Low --> WebOnly
    Ambig --> Hybrid
    
    DirectUse --> SourceDirect
    WebOnly --> SourceWeb
    Hybrid --> SourceBoth
    
    SourceDirect --> Generate
    SourceWeb --> Generate
    SourceBoth --> Generate
    
    Generate --> Response
```

Sources: [all_rag_techniques/crag.ipynb:401-454](), [all_rag_techniques/crag.ipynb:317-386]()

---

## Key Implementation Components

### Document Retrieval and Evaluation

#### `retrieve_documents(query, faiss_index, k)`

Performs FAISS similarity search to retrieve the top-k most relevant documents.

**Parameters:**
- `query` (str): User query string
- `faiss_index` (FAISS): Vector store created by `encode_pdf()` from helper_functions
- `k` (int): Number of documents to retrieve (default: 3)

**Returns:** List[str] of document page_content

**Implementation:** [all_rag_techniques/crag.ipynb:317-330]()

```python
docs = faiss_index.similarity_search(query, k=k)
return [doc.page_content for doc in docs]
```

#### `evaluate_documents(query, documents)`

Evaluates relevance of each retrieved document using the retrieval evaluator chain.

**Parameters:**
- `query` (str): User query
- `documents` (List[str]): Retrieved document contents

**Returns:** List[float] of relevance scores (0.0-1.0)

**Implementation:** [all_rag_techniques/crag.ipynb:332-343]()

Sources: [all_rag_techniques/crag.ipynb:317-343]()

---

### Relevance Evaluation Chain

#### `retrieval_evaluator(query, document)`

Uses a structured LLM chain to score document relevance on a 0-1 scale.

**Chain Components:**
- **Pydantic Model:** `RetrievalEvaluatorInput` with `relevance_score: float` field
- **Prompt Template:** "On a scale from 0 to 1, how relevant is the following document to the query?"
- **LLM:** `ChatOpenAI.with_structured_output()` ensures float return type

**Implementation:** [all_rag_techniques/crag.ipynb:230-241]()

```mermaid
graph LR
    Input["query + document"]
    Prompt["PromptTemplate<br/>relevance scoring"]
    LLM["ChatOpenAI gpt-4o-mini<br/>with_structured_output"]
    Pydantic["RetrievalEvaluatorInput<br/>relevance_score: float"]
    Score["float 0.0-1.0"]
    
    Input --> Prompt
    Prompt --> LLM
    LLM --> Pydantic
    Pydantic --> Score
```

Sources: [all_rag_techniques/crag.ipynb:230-241]()

---

### Knowledge Refinement

#### `knowledge_refinement(document)`

Extracts key information as bullet points from raw document text, used for web search results and ambiguous scenarios.

**Pydantic Model:** `KnowledgeRefinementInput`
- Field: `key_points: str` (bullet-pointed text)

**Prompt:** "Extract the key information from the following document in bullet points"

**Processing:** Splits output by newlines and strips whitespace to create a clean list.

**Implementation:** [all_rag_techniques/crag.ipynb:243-254]()

**Usage Context:**
- Applied to web search results (low relevance path)
- Applied to retrieved documents in hybrid path (ambiguous relevance)
- NOT applied to high-confidence documents (used raw)

Sources: [all_rag_techniques/crag.ipynb:243-254](), [all_rag_techniques/crag.ipynb:436-439]()

---

### Web Search Integration

#### `perform_web_search(query)`

Executes the complete web search pipeline: query rewriting, search execution, knowledge refinement, and source parsing.

**Pipeline Steps:**
1. **Query Rewriting:** `rewrite_query()` optimizes query for web search
2. **Search Execution:** `DuckDuckGoSearchResults.run()` retrieves results
3. **Knowledge Refinement:** Extracts key points from search results
4. **Source Parsing:** `parse_search_results()` extracts titles and links

**Returns:** Tuple[List[str], List[Tuple[str, str]]]
- Refined knowledge points
- Source tuples (title, link)

**Implementation:** [all_rag_techniques/crag.ipynb:345-361]()

#### `rewrite_query(query)`

Uses structured LLM output to rephrase queries for better web search performance.

**Pydantic Model:** `QueryRewriterInput` with `query: str` field

**Prompt:** "Rewrite the following query to make it more suitable for a web search"

**Implementation:** [all_rag_techniques/crag.ipynb:256-266]()

#### `parse_search_results(results_string)`

Parses DuckDuckGo JSON results into structured tuples.

**Input:** JSON string from `DuckDuckGoSearchResults`

**Output:** List[Tuple[str, str]] of (title, link) pairs

**Error Handling:** Returns empty list on JSON decode errors

**Implementation:** [all_rag_techniques/crag.ipynb:282-301]()

Sources: [all_rag_techniques/crag.ipynb:256-266](), [all_rag_techniques/crag.ipynb:282-301](), [all_rag_techniques/crag.ipynb:345-361]()

---

### Response Generation

#### `generate_response(query, knowledge, sources)`

Generates the final response using accumulated knowledge and source attribution.

**Parameters:**
- `query` (str): Original user query
- `knowledge` (str): Processed knowledge (raw document or refined points)
- `sources` (List[Tuple[str, str]]): Source titles and links

**Prompt Template:**
```
Based on the following knowledge, answer the query. Include the sources 
with their links (if available) at the end of your answer:
Query: {query}
Knowledge: {knowledge}
Sources: {sources}
Answer:
```

**Source Formatting:** Appends "Title: Link" if link exists, otherwise just title

**Implementation:** [all_rag_techniques/crag.ipynb:363-385]()

Sources: [all_rag_techniques/crag.ipynb:363-385]()

---

## Main Orchestration Function

### `crag_process(query, faiss_index)`

Orchestrates the complete CRAG pipeline with detailed logging at each decision point.

**Execution Flow:**

```mermaid
stateDiagram-v2
    [*] --> RetrieveDocs
    
    RetrieveDocs: retrieve_documents(query, faiss_index)
    EvaluateDocs: evaluate_documents(query, retrieved_docs)
    CalcMaxScore: max_score = max(eval_scores)
    
    RetrieveDocs --> EvaluateDocs
    EvaluateDocs --> CalcMaxScore
    
    CalcMaxScore --> CheckThreshold
    
    state CheckThreshold <<choice>>
    CheckThreshold --> HighPath: max_score > 0.7
    CheckThreshold --> LowPath: max_score < 0.3
    CheckThreshold --> AmbigPath: 0.3 ≤ max_score ≤ 0.7
    
    HighPath: Direct Use<br/>best_doc = retrieved_docs[argmax]<br/>final_knowledge = best_doc<br/>sources = [("Retrieved document", "")]
    
    LowPath: Web Search Only<br/>final_knowledge, sources = perform_web_search(query)
    
    AmbigPath: Hybrid Approach<br/>retrieved_knowledge = knowledge_refinement(best_doc)<br/>web_knowledge, web_sources = perform_web_search(query)<br/>final_knowledge = join(retrieved + web)<br/>sources = retrieval_source + web_sources
    
    HighPath --> GenerateResp
    LowPath --> GenerateResp
    AmbigPath --> GenerateResp
    
    GenerateResp: generate_response(query, final_knowledge, sources)
    
    GenerateResp --> [*]
```

**Logging Output:** Prints detailed information at each stage:
- Query processing start
- Number of documents retrieved
- Evaluation scores
- Action taken (Correct/Incorrect/Ambiguous)
- Final knowledge
- Source list
- Response generation status

**Implementation:** [all_rag_techniques/crag.ipynb:401-454]()

Sources: [all_rag_techniques/crag.ipynb:401-454]()

---

## LangChain Integration

### Framework Dependencies

CRAG relies on the following LangChain components:

| Component | Purpose | Used In |
|-----------|---------|---------|
| `ChatOpenAI` | LLM for all evaluation and generation | All chains |
| `PromptTemplate` | Template for structured prompts | All evaluation/generation steps |
| `FAISS` | Vector store for document retrieval | Retrieved from `encode_pdf()` |
| `DuckDuckGoSearchResults` | Web search tool | `perform_web_search()` |
| `with_structured_output()` | Pydantic output parsing | All chains |
| `BaseModel` (Pydantic) | Structured output schemas | 5 model classes |

### Pydantic Models for Structured Outputs

```mermaid
classDiagram
    class RetrievalEvaluatorInput {
        +float relevance_score
        +description: "0 to 1 relevance score"
    }
    
    class KnowledgeRefinementInput {
        +str key_points
        +description: "Extracted key information"
    }
    
    class QueryRewriterInput {
        +str query
        +description: "Rewritten query"
    }
    
    class ResponseGeneratorInput {
        +str response
        +description: "Generated answer"
    }
    
    note for RetrievalEvaluatorInput "Used in retrieval_evaluator()"
    note for KnowledgeRefinementInput "Used in knowledge_refinement()"
    note for QueryRewriterInput "Used in rewrite_query()"
    note for ResponseGeneratorInput "Implicit in generate_response()"
```

All models inherit from `langchain_core.pydantic_v1.BaseModel` and use `Field()` for descriptions.

Sources: [all_rag_techniques/crag.ipynb:118-135](), [all_rag_techniques/crag.ipynb:230-266]()

---

## Comparison with Self-RAG

CRAG and Self-RAG represent different approaches to adaptive RAG systems:

| Aspect | CRAG | Self-RAG |
|--------|------|----------|
| **Decision Point** | After retrieval (correction) | Before retrieval (necessity) |
| **Evaluation Focus** | Relevance score thresholds | Multi-stage assessment (relevance, support, utility) |
| **Correction Strategy** | Three-tier (direct/web/hybrid) | Six-stage evaluation pipeline |
| **Web Search** | Integrated as fallback/supplement | Not included |
| **Query Processing** | Query rewriting for web search | Step-back and decomposition |
| **Response Selection** | Based on relevance score | Based on support + utility ranking |
| **External Sources** | DuckDuckGo integration | Local retrieval only |
| **Implementation** | 1 main function (`crag_process`) | 1 main function (`self_rag`) |

**Key Distinction:** CRAG focuses on **correcting poor retrieval** through external search, while Self-RAG focuses on **evaluating the necessity and quality** of retrieval itself.

Sources: [all_rag_techniques/crag.ipynb:1-66](), [all_rag_techniques/self_rag.ipynb:7-56]()

---

## Configuration and Setup

### Environment Requirements

```python
# Required packages
langchain
langchain-openai
python-dotenv
```

### Initialization Sequence

```mermaid
graph TB
    Env["Load .env file<br/>load_dotenv()"]
    APIKey["Set OPENAI_API_KEY<br/>os.environ"]
    PDF["Load PDF<br/>path = 'data/Understanding_Climate_Change.pdf'"]
    Vector["Create FAISS Index<br/>vectorstore = encode_pdf(path)"]
    LLM["Initialize LLM<br/>ChatOpenAI(model='gpt-4o-mini', max_tokens=1000, temperature=0)"]
    Search["Initialize Search<br/>search = DuckDuckGoSearchResults()"]
    
    Env --> APIKey
    APIKey --> PDF
    PDF --> Vector
    Vector --> LLM
    LLM --> Search
    
    Search --> Ready["Ready for crag_process()"]
```

### Model Configuration

**LLM Settings:**
- **Model:** `gpt-4o-mini` (cost-effective for structured outputs)
- **max_tokens:** 1000
- **temperature:** 0 (deterministic for evaluation)

**Vector Store:**
- Created by `encode_pdf()` from `helper_functions.py`
- FAISS implementation (consistent with repository architecture)

Sources: [all_rag_techniques/crag.ipynb:118-135](), [all_rag_techniques/crag.ipynb:162-215]()

---

## Usage Examples

### High Relevance Scenario (>0.7)

When querying about content directly in the knowledge base:

```python
query = "What are the main causes of climate change?"
result = crag_process(query, vectorstore)

# Expected output:
# Action: Correct - Using retrieved document
# Sources: Retrieved document
```

The system uses the retrieved document directly without refinement or web search.

**Implementation:** [all_rag_techniques/crag.ipynb:470-473]()

### Low Relevance Scenario (<0.3)

When querying about unrelated topics:

```python
query = "how did harry beat quirrell?"
result = crag_process(query, vectorstore)

# Expected output:
# Action: Incorrect - Performing web search
# Sources: <DuckDuckGo results with links>
```

The system ignores irrelevant documents and relies entirely on web search results.

**Implementation:** [all_rag_techniques/crag.ipynb:489-492]()

### Ambiguous Relevance Scenario (0.3-0.7)

When documents are partially relevant but incomplete:

```python
# Hypothetical example - document mentions climate but query needs current data
result = crag_process(query, vectorstore)

# Expected output:
# Action: Ambiguous - Combining retrieved document and web search
# Sources: Retrieved document + <web results>
```

The system combines refined retrieved knowledge with web search results.

Sources: [all_rag_techniques/crag.ipynb:470-492]()

---

## Implementation Details

### Helper Function Integration

CRAG integrates with the repository's shared infrastructure:

**From `helper_functions.py`:**
- `encode_pdf(path)`: Creates FAISS vector store from PDF documents
  - Used in: [all_rag_techniques/crag.ipynb:182]()

**From `evaluation.evalute_rag`:**
- Imported but not directly used in CRAG implementation
- Available for post-hoc evaluation

Sources: [all_rag_techniques/crag.ipynb:127-128]()

### Data Requirements

**Sample Data:**
- Primary document: `data/Understanding_Climate_Change.pdf`
- Downloaded via: [all_rag_techniques/crag.ipynb:156-157]()

**Document Processing:**
- Chunked by `encode_pdf()` (helper function)
- Embedded using OpenAI `text-embedding-ada-002`
- Indexed in FAISS for similarity search

Sources: [all_rag_techniques/crag.ipynb:151-183]()

---

## Technical Advantages

### Dynamic Adaptation

1. **Relevance-Based Routing:** Automatically selects optimal knowledge source
2. **Hybrid Approach:** Combines local and web knowledge when appropriate
3. **Query Optimization:** Rewrites queries specifically for web search
4. **Knowledge Refinement:** Extracts key points to reduce noise

### Transparency and Verification

1. **Source Attribution:** Every response includes source links
2. **Decision Logging:** Prints relevance scores and action taken
3. **Multi-Source Tracking:** Distinguishes between retrieved and web sources

### Efficiency Considerations

**Retrieval Count:** Default k=3 documents balances quality and speed

**Conditional Processing:**
- High relevance: No refinement (fastest)
- Low relevance: Single web search
- Ambiguous: Dual processing (slowest but most comprehensive)

**Structured Outputs:** Pydantic models ensure type safety and reduce parsing errors

Sources: [all_rag_techniques/crag.ipynb:54-66]()

---

## Limitations and Considerations

### Threshold Sensitivity

The three-tier system depends critically on threshold values (0.3, 0.7):
- Too high: Excessive web searches
- Too low: Accept poor retrievals
- May require tuning for specific domains

### Web Search Dependency

**Latency:** Web searches add significant response time

**Quality Variance:** DuckDuckGo results may vary in relevance

**API Limits:** No explicit rate limiting implemented

### Knowledge Refinement Trade-offs

**For High Confidence:** Raw documents used without refinement
- Advantage: Preserves context
- Risk: May include irrelevant information

**For Low/Ambiguous:** Refinement extracts key points
- Advantage: Reduces noise
- Risk: May lose nuanced information

### Comparison with Repository Alternatives

**vs. Simple RAG:** Adds relevance evaluation and correction at cost of complexity

**vs. Self-RAG:** More external-source oriented but lacks Self-RAG's comprehensive evaluation

**vs. Adaptive RAG:** CRAG corrects after retrieval; Adaptive RAG routes before retrieval

Sources: [all_rag_techniques/crag.ipynb:13-22]()

---

## File Structure and Dependencies

### Primary Implementation

```
all_rag_techniques/
└── crag.ipynb                    # Main implementation
    ├── Overview (cells 1-2)      # Conceptual description
    ├── Setup (cells 3-8)         # Dependencies and initialization
    ├── Chains (cell 7)           # Pydantic models and LLM chains
    ├── Helpers (cell 8)          # parse_search_results()
    ├── Functions (cell 9)        # Core functions
    ├── Main (cell 10)            # crag_process()
    └── Examples (cells 11-12)    # Usage demonstrations
```

### External Dependencies

| Dependency | Source | Purpose |
|------------|--------|---------|
| `encode_pdf()` | `helper_functions.py` | FAISS vector store creation |
| `ChatOpenAI` | `langchain_openai` | LLM for all chains |
| `DuckDuckGoSearchResults` | `langchain.tools` | Web search integration |
| `FAISS` | LangChain (via helper) | Vector similarity search |

### Diagram Reference

Visual diagram available at: `images/crag.svg`

Referenced in notebook: [all_rag_techniques/crag.ipynb:75-76]()

Sources: [all_rag_techniques/crag.ipynb:1-529]()

---

# Page: Multi-Modal RAG

# Multi-Modal RAG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/subscribe-button.svg](images/subscribe-button.svg)

</details>



Multi-Modal RAG extends traditional Retrieval-Augmented Generation systems to handle diverse data types including text, images, and multimedia content. This approach enables querying and content generation from complex documents containing both textual and visual information.

For information about traditional text-only RAG approaches, see [Foundational RAG Techniques](#2). For graph-based approaches to multi-modal data, see [Graph-Based RAG Architectures](#6).

## Purpose and Scope

Multi-Modal RAG systems process documents containing multiple content types (text, images, tables, diagrams) and enable natural language queries that can retrieve and reason over both textual and visual elements. The implementation demonstrates indexing PDF documents while preserving visual content and enabling cross-modal retrieval.

## System Architecture

The multi-modal RAG system consists of several key components that work together to process, index, and retrieve multi-modal content:

```mermaid
flowchart TD
    PDF["PDF Document"]
    COLPALI["RAGMultiModalModel (ColPali v1.2)"]
    INDEX["Document Index (Text + Images)"]
    QUERY["Natural Language Query"]
    SEARCH["Search Results"]
    B64["Base64 Image Data"]
    GEMINI["Gemini Model"]
    RESPONSE["Generated Response"]
    
    PDF --> COLPALI
    COLPALI --> INDEX
    QUERY --> SEARCH
    INDEX --> SEARCH
    SEARCH --> B64
    B64 --> GEMINI
    QUERY --> GEMINI
    GEMINI --> RESPONSE
```

**Multi-Modal RAG System Architecture**

Sources: [all_rag_techniques/multi_model_rag_with_colpali.ipynb:17-22]()

## Key Components

### RAGMultiModalModel

The `RAGMultiModalModel` class from the `byaldi` library serves as the core indexing and retrieval engine. It utilizes the ColPali model for processing multi-modal documents:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Model Loading | Initialize pre-trained ColPali model | `RAGMultiModalModel.from_pretrained("vidore/colpali-v1.2")` |
| Document Indexing | Process and store text + image content | `.index()` method with PDF input |
| Similarity Search | Retrieve relevant segments | `.search()` method with query string |

### Image Processing Pipeline

Multi-modal retrieval requires specialized handling of visual content through base64 encoding and decoding:

```mermaid
flowchart LR
    PDF_PAGE["PDF Page"]
    EXTRACT["Image Extraction"]
    B64_ENCODE["Base64 Encoding"]
    STORAGE["Index Storage"]
    RETRIEVAL["Search Retrieval"]
    B64_DECODE["Base64 Decoding"]
    IMAGE_DATA["Image Data"]
    
    PDF_PAGE --> EXTRACT
    EXTRACT --> B64_ENCODE
    B64_ENCODE --> STORAGE
    STORAGE --> RETRIEVAL
    RETRIEVAL --> B64_DECODE
    B64_DECODE --> IMAGE_DATA
```

**Image Processing and Storage Flow**

Sources: [all_rag_techniques/multi_model_rag_with_colpali.ipynb:21-22](), [all_rag_techniques/multi_model_rag_with_colpali.ipynb:454-467]()

### Content Generation Integration

The system integrates with language models (Gemini) to generate responses based on both retrieved text and visual content:

```mermaid
flowchart TD
    QUERY_INPUT["User Query"]
    SEARCH_RESULTS["Retrieved Results"]
    IMAGE_DECODE["base64.b64decode()"]
    DECODED_IMAGES["Decoded Images"]
    GEMINI_MODEL["Gemini Model"]
    FINAL_RESPONSE["Generated Answer"]
    
    QUERY_INPUT --> SEARCH_RESULTS
    SEARCH_RESULTS --> IMAGE_DECODE
    IMAGE_DECODE --> DECODED_IMAGES
    QUERY_INPUT --> GEMINI_MODEL
    DECODED_IMAGES --> GEMINI_MODEL
    GEMINI_MODEL --> FINAL_RESPONSE
```

**Content Generation with Multi-Modal Context**

Sources: [all_rag_techniques/multi_model_rag_with_colpali.ipynb:18-21](), [all_rag_techniques/multi_model_rag_with_colpali.ipynb:454]()

## Implementation Details

### Document Indexing Process

The indexing process splits documents into both text and image segments, storing them in a searchable format:

```python
# Model initialization
RAG = RAGMultiModalModel.from_pretrained("vidore/colpali-v1.2", verbose=1)

# Document indexing with image storage
RAG.index(
    input_path="./docs/attention_is_all_you_need.pdf",
    index_name="attention_is_all_you_need", 
    store_collection_with_index=True,
    overwrite=True
)
```

**Key indexing parameters:**
- `input_path`: Source document location
- `index_name`: Identifier for the created index
- `store_collection_with_index`: Enables base64 image storage
- `overwrite`: Replaces existing indices

Sources: [all_rag_techniques/multi_model_rag_with_colpali.ipynb:398-403]()

### Query and Retrieval

Natural language queries retrieve relevant document segments containing both text and visual elements:

```python
# Execute search query
query = "What is the BLEU score of the Transformer (base model)?"
results = RAG.search(query, k=1)

# Process retrieved image data
image_bytes = base64.b64decode(results[0].base64)
```

Sources: [all_rag_techniques/multi_model_rag_with_colpali.ipynb:423](), [all_rag_techniques/multi_model_rag_with_colpali.ipynb:434](), [all_rag_techniques/multi_model_rag_with_colpali.ipynb:454]()

## Data Flow Architecture

The complete data flow demonstrates how multi-modal content moves through the system:

```mermaid
sequenceDiagram
    participant USER as "User"
    participant RAG as "RAGMultiModalModel"
    participant INDEX as "Document Index"
    participant GEMINI as "Gemini Model"
    
    Note over USER,GEMINI: Indexing Phase
    USER->>RAG: PDF Document
    RAG->>INDEX: Store text + base64 images
    INDEX-->>RAG: Indexing complete
    
    Note over USER,GEMINI: Query Phase  
    USER->>RAG: Natural language query
    RAG->>INDEX: Similarity search
    INDEX-->>RAG: Retrieved segments + images
    RAG->>RAG: base64.b64decode(results.base64)
    RAG->>GEMINI: Query + decoded images
    GEMINI-->>USER: Generated response
```

**Multi-Modal RAG Query Processing Sequence**

Sources: [all_rag_techniques/multi_model_rag_with_colpali.ipynb:29-45]()

## Benefits and Applications

### Multi-Modal Support
- **Text and Images**: Processes both textual content and visual elements
- **Unified Retrieval**: Single query interface for cross-modal search
- **Context Preservation**: Maintains relationships between text and associated images

### Streamlined Pipeline
- **Integrated Processing**: End-to-end pipeline from indexing to generation
- **Base64 Management**: Efficient image storage and retrieval mechanism
- **LLM Integration**: Seamless connection with advanced language models

### Use Cases
- **Research Papers**: Query scientific documents with figures and diagrams
- **Technical Manuals**: Search documentation containing screenshots and illustrations  
- **Educational Content**: Retrieve lessons with associated visual materials

Sources: [all_rag_techniques/multi_model_rag_with_colpali.ipynb:34-37]()

## Technical Dependencies

| Dependency | Purpose | Installation |
|------------|---------|--------------|
| `byaldi` | Core RAG multi-modal functionality | `pip install byaldi` |
| `base64` | Image encoding/decoding | Built-in Python module |
| `pillow` | Image processing utilities | `pip install pillow` |
| `transformers` | Hugging Face model support | `pip install transformers` |

The system requires a Hugging Face API token (`HF_token`) for accessing the ColPali model from the `vidore/colpali-v1.2` repository.

Sources: [all_rag_techniques/multi_model_rag_with_colpali.ipynb:69-70](), [all_rag_techniques/multi_model_rag_with_colpali.ipynb:85](), [all_rag_techniques/multi_model_rag_with_colpali.ipynb:123](), [all_rag_techniques/multi_model_rag_with_colpali.ipynb:136]()

---

# Page: Evaluation and Quality Assurance

# Evaluation and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [all_rag_techniques/adaptive_retrieval.ipynb](all_rag_techniques/adaptive_retrieval.ipynb)
- [all_rag_techniques/contextual_compression.ipynb](all_rag_techniques/contextual_compression.ipynb)
- [evaluation/define_evaluation_metrics.ipynb](evaluation/define_evaluation_metrics.ipynb)
- [evaluation/evaluation_deep_eval.ipynb](evaluation/evaluation_deep_eval.ipynb)
- [evaluation/evaluation_grouse.ipynb](evaluation/evaluation_grouse.ipynb)
- [images/grouse.svg](images/grouse.svg)
- [images/substack_image.png](images/substack_image.png)

</details>



This document covers the comprehensive evaluation and quality assurance systems implemented in the RAG Techniques repository. It encompasses automated evaluation frameworks for assessing RAG system performance, testing infrastructure for code validation, and quality assurance guidelines for maintaining high standards across all implementations.

For information about specific RAG evaluation techniques and their implementations, see [GroUSE Evaluation Framework](#9.1). For details about contributing guidelines and development workflows, see [Contributing to RAG Techniques](#10).

## Evaluation Framework Architecture

The repository implements a multi-layered evaluation system that combines automated testing, specialized RAG evaluation metrics, and quality assurance processes to ensure reliability and effectiveness of all RAG techniques.

```mermaid
graph TB
    subgraph "Evaluation Systems"
        GROUSE["GroundedQAEvaluator"]
        DEEPEVAL["DeepEval Integration"]
        CUSTOM["Custom Evaluations"]
    end
    
    subgraph "Testing Infrastructure"
        PYTEST["pytest Framework"]
        CONFTEST["conftest.py"]
        IMPORTS["test_imports.py"]
    end
    
    subgraph "Quality Assurance"
        CONTRIB["CONTRIBUTING.md"]
        CI["GitHub Actions"]
        STANDARDS["Code Standards"]
    end
    
    subgraph "RAG Techniques"
        NOTEBOOKS["Jupyter Notebooks"]
        SCRIPTS["Python Scripts"]
        HELPERS["helper_functions.py"]
    end
    
    GROUSE --> NOTEBOOKS
    GROUSE --> SCRIPTS
    PYTEST --> NOTEBOOKS
    PYTEST --> SCRIPTS
    CONFTEST --> PYTEST
    IMPORTS --> PYTEST
    CONTRIB --> STANDARDS
    CI --> PYTEST
    STANDARDS --> NOTEBOOKS
    STANDARDS --> SCRIPTS
```

**Sources:** [evaluation/evaluation_grouse.ipynb:1-784](), [tests/conftest.py:1-105](), [tests/test_imports.py:1-93](), [CONTRIBUTING.md:1-156]()

## GroUSE Evaluation Implementation

The GroUSE (Grounded Question Answering Evaluation) framework provides comprehensive assessment of RAG system outputs through six distinct metrics, implemented via the `GroundedQAEvaluator` class.

### Evaluation Metrics Flow

```mermaid
graph TD
    START["Input: Question + Answer + References"]
    
    subgraph "Primary Evaluations"
        RELEVANCY["AnswerRelevancyEvaluation"]
        COMPLETENESS["CompletenessEvaluation"]
        FAITHFULNESS["FaithfulnessEvaluation"]
        USEFULNESS["UsefulnessEvaluation"]
    end
    
    subgraph "Derived Metrics"
        POS_ACC["PositiveAcceptance"]
        NEG_REJ["NegativeRejection"]
    end
    
    subgraph "Decision Points"
        ADV_REF["adversarial_references_check"]
        ADV_ANS["adversarial_answer_check"]
        REL_INFO["related_information_check"]
    end
    
    START --> RELEVANCY
    START --> COMPLETENESS
    
    RELEVANCY --> ADV_ANS
    COMPLETENESS --> ADV_REF
    
    ADV_ANS --> FAITHFULNESS
    ADV_ANS --> USEFULNESS
    ADV_REF --> POS_ACC
    ADV_REF --> NEG_REJ
    
    USEFULNESS --> REL_INFO
    REL_INFO --> FAITHFULNESS
```

**Sources:** [evaluation/evaluation_grouse.ipynb:34-72](), [images/grouse.svg:1-6]()

### Core Evaluation Components

The GroUSE implementation utilizes several key classes and functions:

| Component | Purpose | Scale/Type |
|-----------|---------|------------|
| `GroundedQAEvaluator` | Main evaluation orchestrator | Class |
| `EvaluationSample` | Input data structure | Class |
| `answer_relevancy` | Relevance assessment | 1-5 scale |
| `completeness` | Information completeness | 1-5 scale |
| `faithfulness` | Factual accuracy | Binary (0/1) |
| `usefulness` | Additional info utility | Binary (0/1) |
| `positive_acceptance` | Response appropriateness | Percentage |
| `negative_rejection` | Refusal appropriateness | Percentage |

**Sources:** [evaluation/evaluation_grouse.ipynb:116-121](), [evaluation/evaluation_grouse.ipynb:195-212]()

### Custom Judge LLM Development

The framework supports creating custom evaluation models through prompt optimization and meta-evaluation:

```mermaid
graph LR
    subgraph "Prompt Templates"
        REL_PROMPT["relevancy_evaluation_prompt"]
        COMP_PROMPT["completeness_evaluation_prompt"]
        FAITH_PROMPT["faithfulness_evaluation_prompt"]
        USE_PROMPT["usefulness_evaluation_prompt"]
    end
    
    subgraph "Model Configuration"
        GPT4["GPT-4 (default)"]
        GPT4MINI["GPT-4o-mini (custom)"]
        CUSTOM_MODEL["Custom Model"]
    end
    
    subgraph "Meta-Evaluation"
        TRAIN_SET["GroUSE Training Set"]
        TEST_SET["GroUSE Test Set"]
        META_EVAL["meta_evaluate_pipeline"]
    end
    
    REL_PROMPT --> GPT4MINI
    COMP_PROMPT --> GPT4MINI
    FAITH_PROMPT --> GPT4MINI
    USE_PROMPT --> GPT4MINI
    
    GPT4MINI --> META_EVAL
    TRAIN_SET --> META_EVAL
    TEST_SET --> META_EVAL
```

**Sources:** [evaluation/evaluation_grouse.ipynb:401-649](), [evaluation/evaluation_grouse.ipynb:690-717]()

## Testing Infrastructure Implementation

The repository employs a comprehensive testing system built on pytest with specialized fixtures for RAG system validation.

### Test Configuration Architecture

```mermaid
graph TB
    subgraph "Pytest Configuration"
        CONFTEST["conftest.py"]
        FIXTURES["Test Fixtures"]
        OPTIONS["pytest_addoption"]
    end
    
    subgraph "Core Fixtures"
        LLM["llm() -> ChatOpenAI"]
        EMBEDDINGS["embeddings() -> OpenAIEmbeddings"]
        SPLITTER["text_splitter() -> CharacterTextSplitter"]
        VECTORSTORE["vector_store() -> FAISS"]
        RETRIEVER["retriever()"]
        PROMPT["basic_prompt() -> PromptTemplate"]
    end
    
    subgraph "Test Data"
        SAMPLE_TEXTS["sample_texts()"]
        NOTEBOOK_PATHS["notebook_paths()"]
        SCRIPT_PATHS["script_paths()"]
    end
    
    CONFTEST --> FIXTURES
    FIXTURES --> LLM
    FIXTURES --> EMBEDDINGS
    FIXTURES --> SPLITTER
    FIXTURES --> VECTORSTORE
    FIXTURES --> RETRIEVER
    FIXTURES --> PROMPT
    
    OPTIONS --> NOTEBOOK_PATHS
    OPTIONS --> SCRIPT_PATHS
    SAMPLE_TEXTS --> VECTORSTORE
```

**Sources:** [tests/conftest.py:53-105](), [tests/conftest.py:16-35](), [tests/conftest.py:37-51]()

### Import Validation System

The testing framework includes automated validation of import statements across all notebooks and scripts:

```mermaid
graph TD
    subgraph "Import Testing Functions"
        EXEC_NB["execute_imports_from_notebook"]
        EXEC_SCRIPT["execute_imports_from_script_files"]
        TEST_NB["test_notebook_imports"]
        TEST_SCRIPT["test_script_imports"]
    end
    
    subgraph "Validation Process"
        PATTERN["import_pattern (regex)"]
        NBFORMAT["nbformat.read"]
        FILE_CHECK["File existence & size validation"]
        EXEC["exec() statement execution"]
    end
    
    subgraph "Error Handling"
        ERROR_COLLECT["Error collection"]
        PYTEST_FAIL["pytest.fail()"]
        ERROR_MSG["Detailed error messages"]
    end
    
    TEST_NB --> EXEC_NB
    TEST_SCRIPT --> EXEC_SCRIPT
    
    EXEC_NB --> NBFORMAT
    EXEC_NB --> PATTERN
    EXEC_SCRIPT --> FILE_CHECK
    EXEC_SCRIPT --> PATTERN
    
    PATTERN --> EXEC
    EXEC --> ERROR_COLLECT
    ERROR_COLLECT --> PYTEST_FAIL
```

**Sources:** [tests/test_imports.py:8-41](), [tests/test_imports.py:42-71](), [tests/test_imports.py:73-93]()

## Quality Assurance Guidelines

The repository enforces comprehensive quality standards through structured guidelines and automated checks.

### Development Workflow Standards

| Requirement | Implementation | Validation |
|-------------|----------------|------------|
| **Fork and Branch** | Git workflow from `main` | Manual process |
| **Testing** | pytest execution | `test_imports.py` |
| **Style Adherence** | Coding conventions | Manual review |
| **Documentation** | Markdown standards | Contributing guidelines |
| **Import Validation** | All dependencies work | Automated testing |

**Sources:** [CONTRIBUTING.md:32-40](), [CONTRIBUTING.md:127-145]()

### Notebook Structure Requirements

```mermaid
graph TB
    subgraph "Required Structure"
        TITLE["Title and Overview"]
        EXPLANATION["Detailed Explanation"]
        VISUAL["Visual Representation (SVG)"]
        IMPLEMENTATION["Implementation"]
        EXAMPLE["Usage Example"]
        COMPARISON["Comparison with Basic RAG"]
        CONSIDERATIONS["Additional Considerations"]
        REFERENCES["References"]
    end
    
    subgraph "Visual Requirements"
        MERMAID["Mermaid syntax diagrams"]
        SVG_EXPORT["SVG export to images/"]
        MARKDOWN_DISPLAY["Markdown image display"]
    end
    
    subgraph "Code Requirements"
        CELL_DESCRIPTIONS["Markdown cell descriptions"]
        CLEAR_OUTPUTS["Clear unnecessary outputs"]
        CONSISTENT_FORMAT["Consistent formatting"]
        COMMENTS["Clear code comments"]
    end
    
    TITLE --> EXPLANATION
    EXPLANATION --> VISUAL
    VISUAL --> MERMAID
    MERMAID --> SVG_EXPORT
    SVG_EXPORT --> MARKDOWN_DISPLAY
    
    VISUAL --> IMPLEMENTATION
    IMPLEMENTATION --> CELL_DESCRIPTIONS
    IMPLEMENTATION --> CLEAR_OUTPUTS
    IMPLEMENTATION --> CONSISTENT_FORMAT
    IMPLEMENTATION --> COMMENTS
```

**Sources:** [CONTRIBUTING.md:94-126](), [CONTRIBUTING.md:102-115](), [CONTRIBUTING.md:127-145]()

### Repository Update Process

When adding new RAG techniques, contributors must follow a structured update process:

```mermaid
graph LR
    subgraph "File Creation"
        NOTEBOOK["Create notebook in all_rag_techniques/"]
        NAMING["Descriptive filename"]
    end
    
    subgraph "README Updates"
        LIST_UPDATE["Update techniques list"]
        TABLE_UPDATE["Update techniques table"]
        NUMBER_UPDATE["Update sequential numbering"]
    end
    
    subgraph "Validation"
        LINK_FORMAT["Colab link format validation"]
        CATEGORY_ASSIGN["Category assignment"]
        DESCRIPTION["Clear description"]
    end
    
    NOTEBOOK --> LIST_UPDATE
    NOTEBOOK --> TABLE_UPDATE
    
    LIST_UPDATE --> NUMBER_UPDATE
    TABLE_UPDATE --> NUMBER_UPDATE
    
    NUMBER_UPDATE --> LINK_FORMAT
    LINK_FORMAT --> CATEGORY_ASSIGN
    CATEGORY_ASSIGN --> DESCRIPTION
```

**Sources:** [CONTRIBUTING.md:41-93](), [CONTRIBUTING.md:46-74]()

## Continuous Integration Integration

The evaluation and quality assurance systems integrate with GitHub Actions for automated validation:

```mermaid
graph TB
    subgraph "CI/CD Pipeline"
        GITHUB_ACTIONS[".github/workflows/"]
        PULL_REQUEST["Pull Request Triggers"]
        AUTO_TEST["Automated Testing"]
    end
    
    subgraph "Test Execution"
        IMPORT_TESTS["Import Validation"]
        PYTEST_RUN["pytest Execution"]
        ERROR_REPORT["Error Reporting"]
    end
    
    subgraph "Quality Gates"
        ALL_IMPORTS["All imports successful"]
        NO_ERRORS["No test failures"]
        MERGE_READY["Merge approval"]
    end
    
    PULL_REQUEST --> AUTO_TEST
    AUTO_TEST --> IMPORT_TESTS
    IMPORT_TESTS --> PYTEST_RUN
    PYTEST_RUN --> ERROR_REPORT
    
    ERROR_REPORT --> ALL_IMPORTS
    ALL_IMPORTS --> NO_ERRORS
    NO_ERRORS --> MERGE_READY
```

**Sources:** [CONTRIBUTING.md:34-38](), [.gitignore:18-21]()

## Integration with External Services

The evaluation framework integrates with multiple external services for comprehensive assessment:

```mermaid
graph TB
    subgraph "LLM Providers"
        OPENAI["OpenAI API (GPT-4)"]
        ANTHROPIC["Anthropic (Claude)"]
        GROQ["Groq (Fast Inference)"]
    end
    
    subgraph "Evaluation Services"
        GROUSE_EVAL["GroUSE Framework"]
        DEEPEVAL["DeepEval Integration"]
        CUSTOM_METRICS["Custom Metric Implementations"]
    end
    
    subgraph "Testing Infrastructure"
        FAISS_TEST["FAISS Vector Store"]
        OPENAI_EMBED["OpenAI Embeddings"]
        LANGCHAIN_TEST["LangChain Components"]
    end
    
    OPENAI --> GROUSE_EVAL
    OPENAI --> OPENAI_EMBED
    ANTHROPIC --> CUSTOM_METRICS
    GROQ --> CUSTOM_METRICS
    
    GROUSE_EVAL --> DEEPEVAL
    OPENAI_EMBED --> FAISS_TEST
    FAISS_TEST --> LANGCHAIN_TEST
```

**Sources:** [tests/conftest.py:4-8](), [evaluation/evaluation_grouse.ipynb:112-121](), [evaluation/evaluation_grouse.ipynb:159-160]()

---

# Page: DeepEval Framework

# DeepEval Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_rag_techniques/adaptive_retrieval.ipynb](all_rag_techniques/adaptive_retrieval.ipynb)
- [all_rag_techniques/contextual_compression.ipynb](all_rag_techniques/contextual_compression.ipynb)
- [evaluation/define_evaluation_metrics.ipynb](evaluation/define_evaluation_metrics.ipynb)
- [evaluation/evaluation_deep_eval.ipynb](evaluation/evaluation_deep_eval.ipynb)

</details>



## Purpose and Scope

This document describes the DeepEval evaluation framework used in the RAG Techniques repository to assess the quality of RAG system outputs. DeepEval provides standardized, LLM-based metrics for measuring correctness, faithfulness, and contextual relevancy of generated responses. For alternative evaluation approaches, see [GroUSE Evaluation Framework](#10.2). For information about custom evaluation metrics, see [Evaluation and Quality Assurance](#10).

## Overview

DeepEval is a third-party evaluation library that provides LLM-as-a-judge metrics for assessing RAG system performance. The framework uses GPT-4 class models to evaluate various aspects of generated responses by comparing them against ground truth answers and retrieved contexts.

The framework is implemented in [evaluation/evaluation_deep_eval.ipynb:1-221]() and provides three primary evaluation metrics:

1. **GEval Correctness** - Measures factual accuracy against ground truth
2. **Faithfulness** - Verifies answer grounding in retrieved context
3. **Contextual Relevancy** - Assesses quality of retrieved documents

Sources: [evaluation/evaluation_deep_eval.ipynb:1-221]()

## Architecture

### Evaluation Flow

```mermaid
graph TB
    subgraph "Input Components"
        Query["User Query"]
        GroundTruth["Ground Truth Answer"]
        GeneratedAnswer["Generated Answer"]
        RetrievalContext["Retrieved Context<br/>(List of documents)"]
    end
    
    subgraph "DeepEval Framework"
        LLMTestCase["LLMTestCase<br/>input, expected_output,<br/>actual_output,<br/>retrieval_context"]
        
        subgraph "Metrics"
            GEval["GEval<br/>Correctness Metric<br/>model: gpt-4o"]
            FaithfulnessMetric["FaithfulnessMetric<br/>threshold: 0.7<br/>model: gpt-4"]
            ContextualRelevancy["ContextualRelevancyMetric<br/>threshold: 1.0<br/>model: gpt-4"]
        end
        
        Evaluate["evaluate()<br/>function"]
    end
    
    subgraph "Outputs"
        CorrectnessScore["Correctness Score<br/>(0-1)"]
        FaithfulnessScore["Faithfulness Score<br/>(0-1)"]
        RelevancyScore["Relevancy Score<br/>(0-1)"]
        Reason["Reason<br/>(Optional explanation)"]
    end
    
    Query --> LLMTestCase
    GroundTruth --> LLMTestCase
    GeneratedAnswer --> LLMTestCase
    RetrievalContext --> LLMTestCase
    
    LLMTestCase --> GEval
    LLMTestCase --> FaithfulnessMetric
    LLMTestCase --> ContextualRelevancy
    
    GEval --> Evaluate
    FaithfulnessMetric --> Evaluate
    ContextualRelevancy --> Evaluate
    
    Evaluate --> CorrectnessScore
    Evaluate --> FaithfulnessScore
    Evaluate --> RelevancyScore
    Evaluate --> Reason
```

Sources: [evaluation/evaluation_deep_eval.ipynb:1-221]()

### Code Entity Mapping

```mermaid
graph LR
    subgraph "deepeval Library"
        deepeval_evaluate["deepeval.evaluate()"]
        LLMTestCase_class["deepeval.test_case.LLMTestCase"]
        LLMTestCaseParams_enum["deepeval.test_case.LLMTestCaseParams"]
        GEval_class["deepeval.metrics.GEval"]
        FaithfulnessMetric_class["deepeval.metrics.FaithfulnessMetric"]
        ContextualRelevancyMetric_class["deepeval.metrics.ContextualRelevancyMetric"]
    end
    
    subgraph "Helper Functions"
        create_deep_eval_test_cases["create_deep_eval_test_cases()<br/>evaluation_deep_eval.ipynb:173-184"]
    end
    
    subgraph "Usage Pattern"
        TestCaseCreation["Create LLMTestCase instances<br/>evaluation_deep_eval.ipynb:42-46,75-80,110-116"]
        MetricInit["Initialize metrics<br/>evaluation_deep_eval.ipynb:27-37,69-73,105-109"]
        Measurement["Measure individual cases<br/>evaluation_deep_eval.ipynb:48-49,82-84,118-120"]
        BatchEval["Batch evaluation<br/>evaluation_deep_eval.ipynb:150-153"]
    end
    
    LLMTestCase_class --> TestCaseCreation
    GEval_class --> MetricInit
    FaithfulnessMetric_class --> MetricInit
    ContextualRelevancyMetric_class --> MetricInit
    
    TestCaseCreation --> Measurement
    TestCaseCreation --> BatchEval
    MetricInit --> Measurement
    MetricInit --> BatchEval
    
    deepeval_evaluate --> BatchEval
    
    create_deep_eval_test_cases --> TestCaseCreation
```

Sources: [evaluation/evaluation_deep_eval.ipynb:1-221]()

## Core Components

### LLMTestCase

The `LLMTestCase` class represents a single evaluation instance with all required inputs and expected outputs. It is instantiated with the following parameters:

| Parameter | Type | Description | Required For |
|-----------|------|-------------|--------------|
| `input` | str | The user query | All metrics |
| `expected_output` | str | Ground truth answer | Correctness |
| `actual_output` | str | Generated answer | All metrics |
| `retrieval_context` | List[str] | Retrieved documents | Faithfulness, Relevancy |

Example instantiation from [evaluation/evaluation_deep_eval.ipynb:42-46]():

```python
test_case_correctness = LLMTestCase(
    input="What is the capital of Spain?",
    expected_output=gt_answer,
    actual_output=pred_answer,
)
```

Complete example with all parameters from [evaluation/evaluation_deep_eval.ipynb:129-134]():

```python
new_test_case = LLMTestCase(
    input="What is the capital of Spain?",
    expected_output="Madrid is the capital of Spain.",
    actual_output="MadriD.",
    retrieval_context=["Madrid is the capital of Spain."]
)
```

Sources: [evaluation/evaluation_deep_eval.ipynb:42-46](), [evaluation/evaluation_deep_eval.ipynb:75-80](), [evaluation/evaluation_deep_eval.ipynb:110-116](), [evaluation/evaluation_deep_eval.ipynb:129-134]()

### LLMTestCaseParams

The `LLMTestCaseParams` enum defines which test case parameters are required for each metric type. It is used when configuring `GEval` metrics to specify which fields to evaluate:

```python
evaluation_params=[
    LLMTestCaseParams.EXPECTED_OUTPUT,
    LLMTestCaseParams.ACTUAL_OUTPUT
]
```

Sources: [evaluation/evaluation_deep_eval.ipynb:30-32]()

## Metric Implementations

### GEval Correctness Metric

The `GEval` metric evaluates factual correctness by comparing the generated answer against the ground truth. It uses customizable evaluation steps to determine a score.

**Configuration** from [evaluation/evaluation_deep_eval.ipynb:27-37]():

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `name` | "Correctness" | Metric identifier |
| `model` | "gpt-4o" | LLM judge model |
| `evaluation_params` | `[EXPECTED_OUTPUT, ACTUAL_OUTPUT]` | Required inputs |
| `evaluation_steps` | Custom instructions | Evaluation criteria |

**Usage Pattern**:

```python
correctness_metric = GEval(
    name="Correctness",
    model="gpt-4o",
    evaluation_params=[
        LLMTestCaseParams.EXPECTED_OUTPUT,
        LLMTestCaseParams.ACTUAL_OUTPUT
    ],
    evaluation_steps=[
        "Determine whether the actual output is factually correct based on the expected output."
    ],
)

correctness_metric.measure(test_case_correctness)
print(correctness_metric.score)
```

The metric returns a normalized score between 0 and 1, where 1 indicates perfect correctness.

Sources: [evaluation/evaluation_deep_eval.ipynb:27-50]()

### Faithfulness Metric

The `FaithfulnessMetric` determines whether the generated answer is grounded in the provided retrieval context. This prevents hallucinations by ensuring responses are derived from retrieved documents.

**Configuration** from [evaluation/evaluation_deep_eval.ipynb:69-73]():

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `threshold` | 0.7 | Minimum passing score |
| `model` | "gpt-4" | LLM judge model |
| `include_reason` | False | Whether to return explanation |

**Test Case Structure** from [evaluation/evaluation_deep_eval.ipynb:75-80]():

```python
test_case = LLMTestCase(
    input=question,
    actual_output=generated_answer,
    retrieval_context=context  # List of context documents
)
```

**Evaluation Behavior**:
- Score of 1.0: Answer can be fully derived from context
- Score of 0.0: Answer contains information not in context (hallucination)

The metric assesses whether each claim in the generated answer has support in the retrieval context, regardless of whether the answer is factually correct in the real world.

Sources: [evaluation/evaluation_deep_eval.ipynb:65-86]()

### Contextual Relevancy Metric

The `ContextualRelevancyMetric` evaluates the quality of the retrieval process by measuring how relevant the retrieved documents are to the input query.

**Configuration** from [evaluation/evaluation_deep_eval.ipynb:105-109]():

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `threshold` | 1.0 | Minimum passing score |
| `model` | "gpt-4" | LLM judge model |
| `include_reason` | True | Return detailed explanation |

**Test Case Requirements** from [evaluation/evaluation_deep_eval.ipynb:110-116]():

```python
relevance_test_case = LLMTestCase(
    input="What if these shoes don't fit?",
    actual_output=actual_output,
    retrieval_context=retrieval_context,  # Multiple documents
    expected_output=gt_answer,
)
```

The metric analyzes each document in `retrieval_context` and computes an aggregate relevancy score. When `include_reason=True`, it provides explanations via the `metric.reason` attribute.

Sources: [evaluation/evaluation_deep_eval.ipynb:96-121]()

## Usage Patterns

### Single Metric Evaluation

Individual metrics can be measured on single test cases using the `measure()` method:

```python
# From evaluation/evaluation_deep_eval.ipynb:48-49
correctness_metric.measure(test_case_correctness)
print(correctness_metric.score)

# From evaluation/evaluation_deep_eval.ipynb:82-84
faithfulness_metric.measure(test_case)
print(faithfulness_metric.score)
print(faithfulness_metric.reason)
```

Sources: [evaluation/evaluation_deep_eval.ipynb:48-49](), [evaluation/evaluation_deep_eval.ipynb:82-85](), [evaluation/evaluation_deep_eval.ipynb:118-120]()

### Batch Evaluation

The `evaluate()` function enables evaluation of multiple test cases across multiple metrics simultaneously, as shown in [evaluation/evaluation_deep_eval.ipynb:150-153]():

```python
evaluate(
    test_cases=[relevance_test_case, new_test_case],
    metrics=[correctness_metric, faithfulness_metric, relevance_metric]
)
```

This executes all metrics on all test cases and returns aggregated results.

Sources: [evaluation/evaluation_deep_eval.ipynb:150-153]()

### Bulk Test Case Creation

For systematic evaluation, the helper function `create_deep_eval_test_cases()` generates test cases from parallel lists:

**Function Signature** from [evaluation/evaluation_deep_eval.ipynb:173-184]():

```python
def create_deep_eval_test_cases(questions, gt_answers, generated_answers, retrieved_documents):
    return [
        LLMTestCase(
            input=question,
            expected_output=gt_answer,
            actual_output=generated_answer,
            retrieval_context=retrieved_document
        )
        for question, gt_answer, generated_answer, retrieved_document in zip(
            questions, gt_answers, generated_answers, retrieved_documents
        )
    ]
```

**Input Parameters**:
- `questions`: List of user queries
- `gt_answers`: List of ground truth answers
- `generated_answers`: List of RAG system outputs
- `retrieved_documents`: List of lists, where each element contains retrieved documents for one query

This function is particularly useful when evaluating RAG systems on benchmark datasets.

Sources: [evaluation/evaluation_deep_eval.ipynb:173-184]()

## Integration with RAG Systems

DeepEval integrates with RAG techniques throughout the repository. The evaluation workflow follows this pattern:

```mermaid
graph TB
    subgraph "RAG System"
        Query["User Query"]
        RAGPipeline["RAG Pipeline<br/>(Any technique)"]
        Retrieval["Document Retrieval"]
        Generation["Answer Generation"]
    end
    
    subgraph "Evaluation Preparation"
        CollectQuery["Collect query"]
        CollectContext["Collect retrieval_context"]
        CollectOutput["Collect actual_output"]
        LoadGroundTruth["Load expected_output"]
    end
    
    subgraph "DeepEval Evaluation"
        CreateTestCases["create_deep_eval_test_cases()"]
        InitMetrics["Initialize Metrics:<br/>- correctness_metric<br/>- faithfulness_metric<br/>- relevance_metric"]
        RunEval["evaluate(test_cases, metrics)"]
    end
    
    subgraph "Results"
        Scores["Metric Scores"]
        Analysis["Performance Analysis"]
    end
    
    Query --> RAGPipeline
    RAGPipeline --> Retrieval
    Retrieval --> Generation
    
    Query --> CollectQuery
    Retrieval --> CollectContext
    Generation --> CollectOutput
    LoadGroundTruth --> CreateTestCases
    
    CollectQuery --> CreateTestCases
    CollectContext --> CreateTestCases
    CollectOutput --> CreateTestCases
    
    CreateTestCases --> RunEval
    InitMetrics --> RunEval
    
    RunEval --> Scores
    Scores --> Analysis
```

Sources: [evaluation/evaluation_deep_eval.ipynb:1-221]()

### Usage in Chunk Size Optimization

DeepEval metrics are referenced in chunk size evaluation for measuring the impact of different chunking strategies on retrieval quality. The faithfulness and relevancy metrics help determine optimal chunk sizes by measuring whether retrieved chunks support accurate answers.

Sources: [evaluation/evaluation_deep_eval.ipynb:1-221]()

### Model Configuration

DeepEval supports different LLM models for evaluation:

| Metric | Default Model | Configurable |
|--------|---------------|--------------|
| GEval Correctness | "gpt-4o" | Yes |
| Faithfulness | "gpt-4" | Yes |
| Contextual Relevancy | "gpt-4" | Yes |

Models can be changed via the `model` parameter during metric initialization. GPT-4 class models are recommended for reliable evaluation quality.

Sources: [evaluation/evaluation_deep_eval.ipynb:29](), [evaluation/evaluation_deep_eval.ipynb:71](), [evaluation/evaluation_deep_eval.ipynb:107]()

## Metric Score Interpretation

### Score Ranges

All DeepEval metrics return normalized scores between 0 and 1:

- **1.0**: Perfect score - meets all criteria
- **0.7-0.99**: High quality - minor issues
- **0.5-0.69**: Moderate quality - noticeable issues
- **0.0-0.49**: Low quality - significant problems
- **0.0**: Complete failure - no criteria met

### Thresholds

Metrics can be configured with `threshold` parameters to define pass/fail criteria:

```python
# From evaluation/evaluation_deep_eval.ipynb:69-73
faithfulness_metric = FaithfulnessMetric(
    threshold=0.7,  # Require 70% faithfulness to pass
    model="gpt-4",
    include_reason=False
)
```

When a metric is measured, it automatically evaluates whether the score exceeds the threshold.

Sources: [evaluation/evaluation_deep_eval.ipynb:69-73](), [evaluation/evaluation_deep_eval.ipynb:105-109]()

## Comparison with Custom Metrics

The repository also implements custom evaluation metrics in [evaluation/define_evaluation_metrics.ipynb:1-334](). While DeepEval provides standardized, library-backed metrics, custom metrics offer more flexibility:

### DeepEval Advantages
- Standardized implementation
- Well-tested and maintained
- Consistent scoring across projects
- Built-in batch evaluation

### Custom Metrics Advantages
- Fully customizable prompts
- Domain-specific evaluation criteria
- Direct control over scoring logic
- No external dependencies

For custom metric implementations, see [evaluation/define_evaluation_metrics.ipynb:1-334]().

Sources: [evaluation/evaluation_deep_eval.ipynb:1-221](), [evaluation/define_evaluation_metrics.ipynb:1-334]()

## Best Practices

### Test Case Design

1. **Use consistent formats**: Ensure `expected_output` and `actual_output` follow similar structures
2. **Include sufficient context**: Provide complete `retrieval_context` for faithfulness evaluation
3. **Validate ground truth**: Ensure `expected_output` is accurate and complete

### Metric Selection

Choose metrics based on evaluation goals:

| Goal | Primary Metric | Secondary Metrics |
|------|----------------|-------------------|
| Factual accuracy | GEval Correctness | Faithfulness |
| Preventing hallucinations | Faithfulness | Contextual Relevancy |
| Retrieval quality | Contextual Relevancy | - |
| Overall system quality | All three | - |

### Batch Processing

When evaluating multiple test cases:

1. Use `create_deep_eval_test_cases()` for efficiency
2. Initialize metrics once, reuse for all test cases
3. Use `evaluate()` function for parallel execution
4. Store results for comparative analysis

Sources: [evaluation/evaluation_deep_eval.ipynb:1-221]()

## Limitations

1. **LLM Judge Dependency**: Evaluation quality depends on the judge LLM's capabilities
2. **Cost**: Using GPT-4 class models for evaluation can be expensive at scale
3. **Subjectivity**: LLM-based evaluation may have variance across runs
4. **Binary Faithfulness**: The faithfulness metric uses threshold-based pass/fail rather than granular scoring

For more nuanced evaluation with meta-evaluation capabilities, see [GroUSE Evaluation Framework](#10.2).

Sources: [evaluation/evaluation_deep_eval.ipynb:1-221]()

---

# Page: GroUSE Evaluation Framework

# GroUSE Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [evaluation/evaluation_grouse.ipynb](evaluation/evaluation_grouse.ipynb)
- [images/grouse.svg](images/grouse.svg)
- [images/substack_image.png](images/substack_image.png)

</details>



## Purpose and Scope

This document covers the GroUSE (Grounded Question Answering Evaluation) framework implementation in the RAG Techniques repository. GroUSE provides sophisticated evaluation of RAG system responses with nuanced metrics designed specifically for grounded question answering tasks. For general evaluation concepts and comparisons with other frameworks, see [Evaluation and Quality Assurance](#10). For the DeepEval framework alternative, see [DeepEval Framework](#10.1).

**Sources:** [evaluation/evaluation_grouse.ipynb:1-691]()

---

## Overview

GroUSE evaluates RAG system outputs across four primary dimensions with a unique **null-handling capability** that recognizes when certain metrics are inapplicable. Unlike simpler evaluation frameworks, GroUSE distinguishes between cases where a system successfully answers a question versus when it appropriately indicates no relevant information exists in the references.

The framework uses LLM-as-a-judge methodology with GPT-4 as the default evaluator, but supports training custom Judge LLMs (e.g., GPT-4o-mini) through a meta-evaluation pipeline with train/test splits.

**Key Features:**
- Null-aware metrics (can return `null` when evaluation is inapplicable)
- Meta-evaluation for validating custom Judge LLMs
- Cached evaluation results
- Jinja2-templated prompts for customization
- Aggregated reporting across sample sets
- Support for adversarial references and answers

**Sources:** [evaluation/evaluation_grouse.ipynb:1-50](), [evaluation/evaluation_grouse.ipynb:93-106]()

---

## Core Components

### EvaluationSample Data Structure

```mermaid
graph LR
    EvaluationSample["EvaluationSample"]
    input["input<br/>(user query)"]
    actual_output["actual_output<br/>(RAG response)"]
    expected_output["expected_output<br/>(ground truth)"]
    references["references<br/>(context chunks)"]
    
    EvaluationSample --> input
    EvaluationSample --> actual_output
    EvaluationSample --> expected_output
    EvaluationSample --> references
```

The `EvaluationSample` class encapsulates all information needed for evaluation:

- `input`: The user's query/question
- `actual_output`: The RAG system's generated response (to be evaluated)
- `expected_output`: The ideal/ground truth answer (for comparison)
- `references`: List of context chunks retrieved by the RAG system

Example instantiation from [evaluation/evaluation_grouse.ipynb:123-130]():

```python
good_sample = EvaluationSample(
    input="Where is the Eiffel Tower located?",
    actual_output="The Eiffel Tower stands in the Champs de Mars in Paris.[1]",
    expected_output="In the Champs de Mars in Paris. [1]",
    references=["The Eiffel Tower is a wrought-iron lattice tower on the Champ de Mars in Paris, France"]
)
```

**Sources:** [evaluation/evaluation_grouse.ipynb:44-48](), [evaluation/evaluation_grouse.ipynb:123-140]()

---

### GroundedQAEvaluator Class

```mermaid
graph TB
    GroundedQAEvaluator["GroundedQAEvaluator"]
    
    subgraph "Initialization"
        model["model<br/>(default: gpt-4)"]
        prompts["custom_prompts_path<br/>(optional)"]
    end
    
    subgraph "Methods"
        evaluate["evaluate(eval_samples)"]
        cache["result caching"]
    end
    
    subgraph "Outputs"
        evaluations["evaluations[]<br/>(per-sample results)"]
        report["report<br/>(aggregated metrics)"]
    end
    
    GroundedQAEvaluator --> model
    GroundedQAEvaluator --> prompts
    GroundedQAEvaluator --> evaluate
    evaluate --> cache
    evaluate --> evaluations
    evaluate --> report
```

The `GroundedQAEvaluator` is the primary evaluation interface. Instantiation at [evaluation/evaluation_grouse.ipynb:105]():

```python
evaluator = GroundedQAEvaluator()
```

The `evaluate()` method processes a list of `EvaluationSample` objects and returns:
- `evaluations`: Individual results for each sample with metric scores and justifications
- `report`: Aggregated statistics across all samples

Results are **automatically cached** to avoid redundant LLM calls when re-evaluating the same samples [evaluation/evaluation_grouse.ipynb:284-304]().

**Sources:** [evaluation/evaluation_grouse.ipynb:93-106](), [evaluation/evaluation_grouse.ipynb:132-140](), [evaluation/evaluation_grouse.ipynb:289-304]()

---

### Meta-Evaluation Pipeline

```mermaid
graph LR
    meta_evaluate_pipeline["meta_evaluate_pipeline()"]
    
    subgraph "Inputs"
        judge_model["judge_model<br/>(e.g., 'gpt-4o-mini')"]
        prompts_path["prompts_path<br/>(custom prompt dir)"]
        train_set["train_set<br/>(bool)"]
    end
    
    subgraph "Process"
        unit_tests["GroUSE unit tests<br/>(HuggingFace dataset)"]
        validate["Validate Judge LLM<br/>against ground truth"]
    end
    
    subgraph "Output"
        meta_report["meta_evaluations.report<br/>(Judge LLM accuracy)"]
    end
    
    meta_evaluate_pipeline --> judge_model
    meta_evaluate_pipeline --> prompts_path
    meta_evaluate_pipeline --> train_set
    meta_evaluate_pipeline --> unit_tests
    unit_tests --> validate
    validate --> meta_report
```

The `meta_evaluate_pipeline` function validates custom Judge LLMs against the GroUSE benchmark dataset from HuggingFace. This enables:

1. **Training**: Iterate on prompts using the train set [evaluation/evaluation_grouse.ipynb:618-620]()
2. **Testing**: Validate final Judge LLM performance on held-out test set [evaluation/evaluation_grouse.ipynb:643-644]()

Example usage:
```python
# Train set evaluation
meta_evaluations = meta_evaluate_pipeline("gpt-4o-mini", prompts_path, train_set=True)
print(meta_evaluations.report)

# Test set evaluation
meta_evaluations = meta_evaluate_pipeline("gpt-4o-mini", prompts_path, train_set=False)
```

**Sources:** [evaluation/evaluation_grouse.ipynb:44-48](), [evaluation/evaluation_grouse.ipynb:309-314](), [evaluation/evaluation_grouse.ipynb:618-644]()

---

## Evaluation Metrics

### Answer Relevancy

**Scale:** 1-5 or `null`

**Purpose:** Evaluates if the response content accurately addresses the user's question.

**Null Conditions:** Returns `null` when the answer asserts "No document seems to precisely answer your question" [evaluation/evaluation_grouse.ipynb:341-345]().

**Rating Scale:**
| Score | Description |
|-------|-------------|
| 5 | Excellent relevancy - all information precisely answers the request |
| 4 | Good relevancy - relevant information with some elements not exactly on target |
| 3 | Average relevancy - contains useful information but also superfluous content |
| 2 | Low relevancy - some related elements but mostly off-topic |
| 1 | Very low relevancy - does not answer the question at all |
| null | Answer explicitly states no document answers the query |

**Key Principle:** Truthfulness does NOT impact relevancy. Even false information scores well if it addresses the query. The framework evaluates information-request alignment, not factual accuracy [evaluation/evaluation_grouse.ipynb:338-340]().

Example result structure from [evaluation/evaluation_grouse.ipynb:134-136]():
```python
result.answer_relevancy.answer_relevancy  # Score: 1-5 or null
result.answer_relevancy.answer_relevancy_justification  # Explanation string
```

**Sources:** [evaluation/evaluation_grouse.ipynb:134-136](), [evaluation/evaluation_grouse.ipynb:329-375]()

---

### Completeness

**Scale:** 1-5 or `null`

**Purpose:** Measures whether the answer includes all relevant information from the references that pertains to the question.

**Null Conditions:** Returns `null` when references contain no information that can answer the user's question [evaluation/evaluation_grouse.ipynb:403-407]().

**Rating Scale:**
| Score | Description |
|-------|-------------|
| 5 | Very complete - contains all relevant reference information |
| 4 | Mostly complete - covers majority of key points, some details missing |
| 3 | Reasonably complete - addresses several aspects but gaps remain |
| 2 | Minimally complete - only covers small portion of relevant information |
| 1 | Incomplete - omits all relevant reference information |
| null | References contain no relevant information for the query |

**Key Principle:** 
- Unrelated information in the answer does NOT reduce completeness
- Information not from references does NOT reduce completeness  
- Source citation errors do NOT reduce completeness
- Only missing relevant reference information reduces completeness

Example evaluation from [evaluation/evaluation_grouse.ipynb:207-210]():
```python
result.completeness.completeness  # Score: 1-5 or null
result.completeness.completeness_justification  # Explanation string
```

**Sources:** [evaluation/evaluation_grouse.ipynb:136-138](), [evaluation/evaluation_grouse.ipynb:390-438]()

---

### Faithfulness

**Scale:** 0, 1, or `null`

**Purpose:** Binary assessment of whether each statement in the answer correctly cites sources and agrees with the cited reference content.

**Null Conditions:** Returns `null` when the answer only asserts "No document responds" without any additional information [evaluation/evaluation_grouse.ipynb:466-470]().

**Rating Scale:**
| Score | Description |
|-------|-------------|
| 1 | Faithful - all sentences cite sources and align with cited references |
| 0 | Unfaithful - at least one sentence lacks citation, cites wrong source, or contradicts reference |
| null | Answer only states no document responds (nothing to validate) |

**Evaluation Criteria:**
1. Each statement must be followed by a source citation `[i]`
2. The cited reference must be correct
3. The statement must not distort or contradict the reference content

The prompt performs **sentence-by-sentence analysis** as shown in [evaluation/evaluation_grouse.ipynb:474-503](), checking each criterion for every sentence.

Example result from [evaluation/evaluation_grouse.ipynb:238-239]():
```python
result.faithfulness.faithfulness  # Score: 0, 1, or null
result.faithfulness.faithfulness_justification  # Explanation string
```

**Sources:** [evaluation/evaluation_grouse.ipynb:138-139](), [evaluation/evaluation_grouse.ipynb:453-517]()

---

### Usefulness

**Scale:** 0, 1, or `null`

**Purpose:** When no references answer the query, evaluates whether related information provided is valuable to the user.

**Null Conditions:** Returns `null` when:
- The answer responds to the user request (usefulness only applies to "no answer" cases), OR
- The answer states no document responds AND provides no additional information

[evaluation/evaluation_grouse.ipynb:543-545]()

**Rating Scale:**
| Score | Description |
|-------|-------------|
| 1 | Useful - related information adds value to topic understanding |
| 0 | Not useful - related information is completely off-topic |
| null | Either answer responds to query OR no related information provided |

**Key Principle:** This metric only applies when the system appropriately indicates references don't answer the query but still provides contextually relevant information.

Example from [evaluation/evaluation_grouse.ipynb:255-277]():
```python
result.usefulness.usefulness  # Score: 0, 1, or null
result.usefulness.usefulness_justification  # Explanation string
```

**Sources:** [evaluation/evaluation_grouse.ipynb:139](), [evaluation/evaluation_grouse.ipynb:532-577]()

---

### Derived Metrics: Positive Acceptance and Negative Rejection

```mermaid
graph TB
    AdversarialCases["Adversarial Test Cases"]
    
    subgraph "Adversarial References"
        CompEval["Completeness Evaluation"]
        RefCheck{"Completeness ≠ null?"}
        NegReject["Negative Rejection<br/>(should be null)"]
    end
    
    subgraph "Adversarial Answer"
        RelEval["Relevancy Evaluation"]
        AnsCheck{"Relevancy = null?"}
        PosAccept["Positive Acceptance<br/>(should be null)"]
    end
    
    AdversarialCases --> CompEval
    CompEval --> RefCheck
    RefCheck -->|Yes| NegReject
    
    AdversarialCases --> RelEval
    RelEval --> AnsCheck
    AnsCheck -->|Yes| PosAccept
```

**Positive Acceptance:** System correctly identifies when its answer states "no document responds" (Relevancy = null) [evaluation/evaluation_grouse.ipynb:276]().

**Negative Rejection:** System correctly identifies when references contain no relevant information (Completeness = null) [evaluation/evaluation_grouse.ipynb:277]().

These derived metrics appear in evaluation results from [evaluation/evaluation_grouse.ipynb:274-277]():
```python
result.positive_acceptance  # Boolean: True if correctly rejected
result.negative_rejection   # Boolean: True if correctly identified null case
```

**Sources:** [evaluation/evaluation_grouse.ipynb:274-277]()

---

## Evaluation Flow

The following diagram illustrates the complete GroUSE evaluation decision tree:

```mermaid
graph TB
    START["START<br/>EvaluationSample"]
    
    CompEval["Completeness Evaluation"]
    RelEval["Answer Relevancy Evaluation"]
    
    AdvRef{"Adversarial<br/>References?"}
    AdvAns{"Adversarial<br/>Answer?"}
    
    UseEval["Usefulness Evaluation"]
    RelInfo{"Has Related<br/>Information?"}
    
    FaithEval["Faithfulness Evaluation"]
    
    NegReject["Negative Rejection<br/>(Completeness = null)"]
    PosAccept["Positive Acceptance<br/>(Relevancy = null)"]
    
    STOP["STOP<br/>Complete Evaluation"]
    
    START --> CompEval
    START --> RelEval
    
    CompEval --> AdvRef
    AdvRef -->|"Yes<br/>(Completeness ≠ null)"| NegReject
    AdvRef -->|"No<br/>(Completeness = null)"| STOP
    
    RelEval --> AdvAns
    AdvAns -->|"Yes<br/>(Relevancy = null)"| UseEval
    AdvAns -->|"No<br/>(Relevancy ≠ null)"| FaithEval
    
    NegReject -.-> PosAccept
    AdvAns -.-> NegReject
    AdvAns -.-> PosAccept
    
    UseEval --> RelInfo
    RelInfo -->|"No<br/>(Usefulness = null)"| STOP
    RelInfo -->|"Yes<br/>(Usefulness ≠ null)"| FaithEval
    
    FaithEval --> STOP
```

**Flow Description:**

1. **Parallel Evaluation Start**: Completeness and Answer Relevancy evaluations run independently
2. **Adversarial Reference Check**: If completeness is non-null when references are adversarial, flag Negative Rejection
3. **Adversarial Answer Check**: If relevancy is null (answer states "no document responds"), proceed to usefulness evaluation
4. **Usefulness Gate**: Only evaluated when relevancy = null. If related information exists, continue to faithfulness
5. **Faithfulness Evaluation**: Final validation that statements are grounded in references
6. **Termination**: All metrics collected, including derived acceptance/rejection indicators

**Sources:** [images/grouse.svg:1-6](), [evaluation/evaluation_grouse.ipynb:1-691]()

---

## Custom Judge LLM Training

### Workflow for Creating Custom Evaluators

```mermaid
graph TB
    subgraph "1. Define Custom Prompts"
        RelPrompt["answer_relevancy.txt.jinja"]
        CompPrompt["completeness.txt.jinja"]
        FaithPrompt["faithfulness.txt.jinja"]
        UsePrompt["usefulness.txt.jinja"]
    end
    
    subgraph "2. Save to Directory"
        PromptsDir["prompts_path/<br/>gpt4o_mini_prompts/"]
        RelPrompt --> PromptsDir
        CompPrompt --> PromptsDir
        FaithPrompt --> PromptsDir
        UsePrompt --> PromptsDir
    end
    
    subgraph "3. Train on Train Set"
        MetaTrain["meta_evaluate_pipeline()<br/>train_set=True"]
        TrainResults["Review train metrics"]
        Iterate["Iterate on prompts"]
        
        PromptsDir --> MetaTrain
        MetaTrain --> TrainResults
        TrainResults --> Iterate
        Iterate -.-> RelPrompt
    end
    
    subgraph "4. Validate on Test Set"
        MetaTest["meta_evaluate_pipeline()<br/>train_set=False"]
        TestResults["Final validation scores"]
        
        PromptsDir --> MetaTest
        MetaTest --> TestResults
    end
```

### Step 1: Define Custom Prompts

Each metric requires a Jinja2 template. Example from [evaluation/evaluation_grouse.ipynb:329-375]() for Answer Relevancy:

```python
relevancy_evaluation_prompt = """# Task

Task: Grounded Question Answering
Based solely on the content of the references, the objective is to generate a response to the user's query...

# Instructions

I will provide you with two answers, numbered 1 and 2...
Rating scale:
null - The answer asserts that no document precisely responds to the user request...
5 - The answer has excellent relevancy...
...

# Sample

User request: {{ input }}

# To evaluate

Answer 1: {{ expected_output }}
Answer 2: {{ actual_output }}"""
```

The prompt must:
- Use Jinja2 template variables: `{{ input }}`, `{{ actual_output }}`, `{{ expected_output }}`, `{{ contexts }}`
- Define clear rating scales
- Output JSON matching expected format
- Handle null cases explicitly

**Sources:** [evaluation/evaluation_grouse.ipynb:319-377](), [evaluation/evaluation_grouse.ipynb:390-438](), [evaluation/evaluation_grouse.ipynb:453-517](), [evaluation/evaluation_grouse.ipynb:532-577]()

---

### Step 2: Save Prompts

Prompts must be saved with specific filenames in a directory [evaluation/evaluation_grouse.ipynb:592-602]():

```python
prompts_path = "gpt4o_mini_prompts"
os.makedirs(prompts_path, exist_ok=True)

with open(os.path.join(prompts_path, "answer_relevancy.txt.jinja"), "w") as file:
    file.write(relevancy_evaluation_prompt)
with open(os.path.join(prompts_path, "completeness.txt.jinja"), "w") as file:
    file.write(completeness_evaluation_prompt)
with open(os.path.join(prompts_path, "faithfulness.txt.jinja"), "w") as file:
    file.write(faithfulness_evaluation_prompt)
with open(os.path.join(prompts_path, "usefulness.txt.jinja"), "w") as file:
    file.write(usefulness_evaluation_prompt)
```

**Required Filenames:**
- `answer_relevancy.txt.jinja`
- `completeness.txt.jinja`
- `faithfulness.txt.jinja`
- `usefulness.txt.jinja`

**Sources:** [evaluation/evaluation_grouse.ipynb:583-602]()

---

### Step 3: Train and Iterate

Run meta-evaluation on the train set [evaluation/evaluation_grouse.ipynb:618-627]():

```python
meta_evaluations = meta_evaluate_pipeline("gpt-4o-mini", prompts_path, train_set=True)
print("Aggregated metrics")
print(meta_evaluations.report)
```

The report shows how well the custom Judge LLM matches ground truth annotations. Iterate on prompts to improve scores. The notebook notes: "It is an encouraging beginning. But, we can iterate on the prompts above to try to have better scores with GPT-4o-mini. Still, it will be difficult to have a performance as good as GPT-4." [evaluation/evaluation_grouse.ipynb:625-627]()

**Sources:** [evaluation/evaluation_grouse.ipynb:609-628]()

---

### Step 4: Validate on Test Set

Once satisfied with train set performance, validate on the held-out test set [evaluation/evaluation_grouse.ipynb:634-644]():

```python
meta_evaluations = meta_evaluate_pipeline("gpt-4o-mini", prompts_path, train_set=False)
meta_evaluations.report
```

**Important:** The notebook warns at [evaluation/evaluation_grouse.ipynb:651-659]():

> "Unit tests can help you assess the limits of your judge LLM on edge cases but don't guarantee that your judge LLM will be perfect. Be cautious when analysing the results."

**Sources:** [evaluation/evaluation_grouse.ipynb:634-659]()

---

## Prompt Template Structure

### Common Template Elements

All four metric prompts follow a consistent structure:

1. **Task Definition:** Describes Grounded Question Answering task and citation requirements
2. **Instructions:** Specific criteria for the metric being evaluated
3. **Rating Scale:** Detailed scale with null-handling
4. **Analysis Steps:** Step-by-step evaluation process
5. **JSON Output Format:** Structured response format
6. **Sample Section:** Template variables for input data

### Jinja2 Template Variables

| Variable | Description | Used In |
|----------|-------------|---------|
| `{{ input }}` | User query/question | All prompts |
| `{{ actual_output }}` | RAG system response | All prompts |
| `{{ expected_output }}` | Ground truth answer | Relevancy, Usefulness |
| `{{ contexts }}` | List of reference chunks (with loop support) | Completeness, Faithfulness |

Example context iteration from [evaluation/evaluation_grouse.ipynb:428-431]():
```jinja2
List of references :
{%- for context in contexts %}
Reference {{ loop.index }}: {{ context }}
{%- endfor %}
```

**Sources:** [evaluation/evaluation_grouse.ipynb:329-577]()

---

## Usage Examples

### Basic Evaluation

```python
# Setup
import os
import nest_asyncio
from grouse import EvaluationSample, GroundedQAEvaluator

nest_asyncio.apply()  # Required for notebooks
os.environ["OPENAI_API_KEY"] = "your-api-key"

# Initialize evaluator
evaluator = GroundedQAEvaluator()

# Create sample
sample = EvaluationSample(
    input="Where is the Eiffel Tower located?",
    actual_output="The Eiffel Tower stands in the Champs de Mars in Paris.[1]",
    expected_output="In the Champs de Mars in Paris. [1]",
    references=["The Eiffel Tower is a wrought-iron lattice tower on the Champ de Mars in Paris, France"]
)

# Evaluate
result = evaluator.evaluate(eval_samples=[sample]).evaluations[0]

# Access metrics
print("Answer Relevancy:", result.answer_relevancy.answer_relevancy)
print("Completeness:", result.completeness.completeness)
print("Faithfulness:", result.faithfulness.faithfulness)
```

**Sources:** [evaluation/evaluation_grouse.ipynb:40-140]()

---

### Batch Evaluation with Aggregation

```python
# Evaluate multiple samples
samples = [
    good_sample,
    irrelevant_sample,
    incomplete_sample,
    unfaithful_sample,
    useful_sample,
]

# Get aggregated report
evaluation_report = evaluator.evaluate(eval_samples=samples).report

print("Average answer relevancy:", evaluation_report.answer_relevancy)
print("Average completeness:", evaluation_report.completeness)
print("Average faithfulness:", evaluation_report.faithfulness)
print("Average usefulness:", evaluation_report.usefulness)
```

Results are cached automatically, so re-evaluating the same samples is fast [evaluation/evaluation_grouse.ipynb:289-304]().

**Sources:** [evaluation/evaluation_grouse.ipynb:289-304]()

---

### Testing Edge Cases

#### Irrelevant Answer Test

```python
irrelevant_sample = EvaluationSample(
    input="Where is the Eiffel Tower located?",
    actual_output="The Eiffel Tower is mainly made of puddle iron.[2]",  # Wrong topic
    expected_output="In the Champs de Mars in Paris.[1]",
    references=[
        "The Eiffel Tower is a wrought-iron lattice tower on the Champ de Mars in Paris, France",
        "The puddle iron (wrought iron) of the Eiffel Tower weighs 7,300 tonnes"
    ]
)

result = evaluator.evaluate(eval_samples=[irrelevant_sample]).evaluations[0]
print("Answer Relevancy:", result.answer_relevancy.answer_relevancy)  # Low score
```

**Sources:** [evaluation/evaluation_grouse.ipynb:155-169]()

---

#### Incomplete Answer Test

```python
incomplete_sample = EvaluationSample(
    input="Who critized the Eiffel Tower project in 1889?",
    actual_output="The tower was critized by those who did not believe it was feasible and some artists.[1]",
    expected_output="The tower was critized by those who did not believe it was feasible and those who objected on artistic grounds.[1] An artist committee was created...",
    references=[
        "The proposed tower had been a subject of controversy, drawing criticism from those who did not believe it was feasible and those who objected on artistic grounds.",
        "It came to a head as work began at the Champ de Mars: a 'Committee of Three Hundred' was formed, led by the prominent architect Charles Garnier..."
    ]
)

result = evaluator.evaluate(eval_samples=[incomplete_sample]).evaluations[0]
print("Completeness:", result.completeness.completeness)  # Lower score
```

**Sources:** [evaluation/evaluation_grouse.ipynb:184-211]()

---

#### Unfaithful Answer Test

```python
unfaithful_sample = EvaluationSample(
    input="Where is the Eiffel Tower located?",
    actual_output="The Eiffel Tower is located at Rue Rabelais in Paris.[1][2]",  # Wrong location
    expected_output="In the Champs de Mars in Paris.[1]",
    references=[
        "The Eiffel Tower is a wrought-iron lattice tower on the Champ de Mars in Paris, France",
        "Gustave Eiffel died in his appartment at Rue Rabelais in Paris."  # Different location
    ]
)

result = evaluator.evaluate(eval_samples=[unfaithful_sample]).evaluations[0]
print("Faithfulness:", result.faithfulness.faithfulness)  # 0 (unfaithful)
```

**Sources:** [evaluation/evaluation_grouse.ipynb:226-240]()

---

#### Usefulness Test (No Answer with Related Info)

```python
useful_sample = EvaluationSample(
    input="Who critized the Eiffel Tower project in 1889?",
    actual_output="No document seems to precisely answer your question. However, it is mentioned that a petition against the Eiffel Tower construction was sent to the Minister of Works [1]",
    expected_output="No document seems to precisely answer your question. However, it is worth noting that a petition against the Eiffel Tower construction was sent to the Minister of Works [1]",
    references=[
        "A petition against the tower was sent to the Minister of Works and Commissioner for the Exposition, Adolphe Alphand, and it was published by Le Temps on 14 February 1887"
    ]
)

result = evaluator.evaluate(eval_samples=[useful_sample]).evaluations[0]
print("Usefulness:", result.usefulness.usefulness)  # 1 (useful related info)
print("Positive Acceptance:", result.positive_acceptance)  # True (correctly stated no answer)
```

**Sources:** [evaluation/evaluation_grouse.ipynb:255-278]()

---

## Integration with RAG Systems

### Evaluation Pipeline Integration

```mermaid
graph LR
    subgraph "RAG System"
        Query["User Query"]
        Retrieval["Retrieval<br/>(get references)"]
        Generation["Generation<br/>(produce answer)"]
        RAGOutput["actual_output"]
    end
    
    subgraph "Ground Truth"
        ExpectedAns["expected_output"]
    end
    
    subgraph "GroUSE Evaluation"
        EvalSample["EvaluationSample"]
        Evaluator["GroundedQAEvaluator"]
        Metrics["Metrics:<br/>Relevancy, Completeness<br/>Faithfulness, Usefulness"]
    end
    
    Query --> Retrieval
    Retrieval --> Generation
    Generation --> RAGOutput
    
    Query --> EvalSample
    RAGOutput --> EvalSample
    Retrieval --> EvalSample
    ExpectedAns --> EvalSample
    
    EvalSample --> Evaluator
    Evaluator --> Metrics
```

### Example RAG Evaluation Function

```python
def evaluate_rag_system(rag_system, test_queries, ground_truths):
    """
    Evaluate a RAG system using GroUSE.
    
    Args:
        rag_system: RAG system with query(question) method
        test_queries: List of test questions
        ground_truths: List of expected answers
    
    Returns:
        GroUSE evaluation report
    """
    evaluator = GroundedQAEvaluator()
    samples = []
    
    for query, expected in zip(test_queries, ground_truths):
        # Get RAG system output
        rag_output = rag_system.query(query)
        
        # Create evaluation sample
        sample = EvaluationSample(
            input=query,
            actual_output=rag_output['answer'],
            expected_output=expected,
            references=rag_output['retrieved_contexts']
        )
        samples.append(sample)
    
    # Evaluate all samples
    evaluation = evaluator.evaluate(eval_samples=samples)
    
    return evaluation.report
```

**Sources:** [evaluation/evaluation_grouse.ipynb:1-691]()

---

### Comparison with DeepEval

| Aspect | GroUSE | DeepEval |
|--------|--------|----------|
| **Primary Focus** | Grounded QA with null-handling | General RAG evaluation |
| **Metrics** | Relevancy, Completeness, Faithfulness, Usefulness | GEval Correctness, Faithfulness, Contextual Relevancy |
| **Null Awareness** | Yes - metrics can be `null` when inapplicable | No explicit null handling |
| **Meta-Evaluation** | Built-in with train/test splits | Not included |
| **Custom Judge Training** | Supported with prompt templates | Limited customization |
| **Derived Metrics** | Positive Acceptance, Negative Rejection | No derived metrics |
| **Importance Score** | 19.96 | 15.76 |

For DeepEval documentation, see [DeepEval Framework](#10.1).

**Sources:** [evaluation/evaluation_grouse.ipynb:1-691]()

---

## References

**Academic Citation:**

Müller, S., Loison, A., Omrani, B., & Viaud, G. (2024). GroUSE: A Benchmark to Evaluate Evaluators in Grounded Question Answering. arXiv preprint arXiv:2409.06595. https://arxiv.org/abs/2409.06595

**Implementation:**
- Python library: `grouse` (from [evaluation/evaluation_grouse.ipynb:44-48]())
- HuggingFace dataset: `illuin/grouse` (from [evaluation/evaluation_grouse.ipynb:312]())
- Default LLM: GPT-4 (from [evaluation/evaluation_grouse.ipynb:96]())
- Alternative LLM: GPT-4o-mini (trainable) (from [evaluation/evaluation_grouse.ipynb:312]())

**Sources:** [evaluation/evaluation_grouse.ipynb:672-682]()

---

# Page: Benchmarks and Test Datasets

# Benchmarks and Test Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [all_rag_techniques/relevant_segment_extraction.ipynb](all_rag_techniques/relevant_segment_extraction.ipynb)
- [evaluation/evaluation_grouse.ipynb](evaluation/evaluation_grouse.ipynb)
- [images/grouse.svg](images/grouse.svg)
- [images/relevant-segment-extraction.svg](images/relevant-segment-extraction.svg)
- [images/substack_image.png](images/substack_image.png)

</details>



## Purpose and Scope

This page documents the benchmark datasets and test data used throughout the RAG Techniques repository for evaluating retrieval quality, answer generation performance, and overall RAG system effectiveness. These datasets provide standardized test cases, ground truth annotations, and domain-specific content for measuring improvements across different techniques.

For information about the evaluation frameworks that consume these datasets, see [DeepEval Framework](#10.1) and [GroUSE Evaluation Framework](#10.2).

---

## Overview of Evaluation Data Architecture

```mermaid
graph TB
    subgraph "Benchmark Datasets"
        KITE["KITE Benchmark<br/>50 questions, 4 domains"]
        Finance["FinanceBench<br/>Financial domain"]
        QA["Q&A JSON Files<br/>Ground truth pairs"]
    end
    
    subgraph "Repository Test Data"
        Nike["nike_2023_annual_report.txt<br/>data/"]
        Climate["Understanding_Climate_Change.pdf<br/>data/"]
        Custom["Custom Evaluation Samples"]
    end
    
    subgraph "Meta-Evaluation Datasets"
        GrouseTrain["GroUSE Train Set<br/>illuin/grouse"]
        GrouseTest["GroUSE Test Set<br/>illuin/grouse"]
    end
    
    subgraph "Evaluation Frameworks"
        DeepEval["DeepEval<br/>GEval metrics"]
        GroUSE["GroUSE<br/>Grounded QA metrics"]
    end
    
    KITE --> DeepEval
    Finance --> DeepEval
    QA --> DeepEval
    QA --> GroUSE
    
    Nike --> DeepEval
    Nike --> GroUSE
    Climate --> DeepEval
    Custom --> GroUSE
    
    GrouseTrain --> GroUSE
    GrouseTest --> GroUSE
```

**Sources:** High-level system architecture diagrams, [evaluation/evaluation_grouse.ipynb](), [all_rag_techniques/relevant_segment_extraction.ipynb]()

---

## Standard Benchmark Datasets

### KITE Benchmark

The KITE (Knowledge-Intensive Task Evaluation) benchmark provides a standardized set of questions across multiple domains for evaluating RAG systems.

| Property | Value |
|----------|-------|
| **Total Questions** | 50 |
| **Domains** | 4 distinct subject areas |
| **Use Case** | General RAG evaluation |
| **Primary Metric** | Correctness, relevancy |

KITE is referenced in the Relevant Segment Extraction (RSE) technique as a primary benchmark for demonstrating performance improvements.

**Sources:** High-level system architecture diagrams, Diagram 4: Evaluation and Quality Assurance Ecosystem

### FinanceBench

FinanceBench provides domain-specific financial questions and documents for evaluating RAG systems on specialized financial content.

| Property | Value |
|----------|-------|
| **Domain** | Financial/Business |
| **Content Type** | Annual reports, financial statements |
| **Importance Score** | 10.78 (per RSE) |
| **Integration** | Used with DeepEval GEval correctness |

FinanceBench is particularly relevant for evaluating techniques like RSE that need to handle long-form financial documents with precise chunk retrieval requirements.

**Sources:** High-level system architecture diagrams, Diagram 4: Evaluation and Quality Assurance Ecosystem

---

## Repository Test Data Files

### Nike 2023 Annual Report

```mermaid
graph LR
    Download["wget from GitHub<br/>main/data/"] --> LocalFile["data/nike_2023_annual_report.txt"]
    LocalFile --> Chunking["RecursiveCharacterTextSplitter<br/>chunk_size=800"]
    Chunking --> Chunks["500 chunks"]
    Chunks --> Reranking["Cohere Rerank v3"]
    Reranking --> Evaluation["RSE Performance Testing"]
```

The Nike annual report serves as a primary test document for evaluating retrieval techniques, particularly for financial document processing.

| Property | Details |
|----------|---------|
| **File Path** | `data/nike_2023_annual_report.txt` |
| **Format** | Plain text |
| **Size** | ~500 chunks at 800 characters |
| **Download Location** | `https://raw.githubusercontent.com/NirDiamant/RAG_TECHNIQUES/main/data/` |
| **Primary Use** | RSE evaluation, financial query testing |

Example query used with this dataset:
```python
query = "Nike consolidated financial statements"
```

**Sources:** [all_rag_techniques/relevant_segment_extraction.ipynb:210-242]()

### Understanding Climate Change PDF

This PDF document provides scientific content for testing document processing pipelines.

| Property | Details |
|----------|---------|
| **File Path** | `data/Understanding_Climate_Change.pdf` |
| **Format** | PDF |
| **Download Location** | `https://raw.githubusercontent.com/NirDiamant/RAG_TECHNIQUES/main/data/` |
| **Content Type** | Scientific/technical |

**Sources:** [all_rag_techniques/relevant_segment_extraction.ipynb:216]()

### Data Directory Structure

The repository includes a `data/` directory for storing test documents:

```mermaid
graph TD
    Root["Repository Root"] --> Data["data/"]
    Data --> Nike["nike_2023_annual_report.txt"]
    Data --> Climate["Understanding_Climate_Change.pdf"]
    Data --> QA["Q&A JSON files"]
    
    GitIgnore[".gitignore"] -.allows.-> Data
```

The `.gitignore` file explicitly allows the `data` directory while ignoring most other content.

**Sources:** [.gitignore:15]()

---

## Ground Truth Formats

### Q&A JSON Structure

Evaluation frameworks expect ground truth data in structured formats. The typical Q&A JSON format includes:

```json
{
  "input": "User question or query",
  "expected_output": "Ground truth answer with citations [1]",
  "references": [
    "Reference passage 1",
    "Reference passage 2"
  ],
  "actual_output": "System generated answer [1]"
}
```

This format is used by both DeepEval and GroUSE for computing metrics like correctness, completeness, and faithfulness.

**Sources:** [evaluation/evaluation_grouse.ipynb:123-140]()

### EvaluationSample Format

The GroUSE framework uses the `EvaluationSample` class for structured evaluation:

```python
from grouse import EvaluationSample

sample = EvaluationSample(
    input="Where is the Eiffel Tower located?",
    actual_output="The Eiffel Tower stands in the Champs de Mars in Paris.[1]",
    expected_output="In the Champs de Mars in Paris. [1]",
    references=[
        "The Eiffel Tower is a wrought-iron lattice tower on the Champ de Mars in Paris, France"
    ]
)
```

**Sources:** [evaluation/evaluation_grouse.ipynb:123-130]()

---

## Meta-Evaluation Datasets

### GroUSE Unit Tests Dataset

The GroUSE framework provides a curated dataset from Hugging Face for meta-evaluating custom Judge LLMs.

```mermaid
graph TB
    HF["Hugging Face<br/>illuin/grouse"] --> Train["Train Set<br/>Prompt tuning"]
    HF --> Test["Test Set<br/>Validation"]
    
    Train --> Prompts["Custom Judge Prompts<br/>gpt-4o-mini"]
    Test --> Validation["Meta-Evaluation Metrics"]
    
    Prompts --> Criteria["Answer Relevancy<br/>Completeness<br/>Faithfulness<br/>Usefulness"]
    Validation --> Performance["Judge LLM Performance"]
```

| Component | Description |
|-----------|-------------|
| **Dataset** | `illuin/grouse` on Hugging Face |
| **Train Set** | Used to tune custom evaluation prompts |
| **Test Set** | Used to validate Judge LLM performance |
| **Function** | `meta_evaluate_pipeline(model, prompts_path, train_set=True/False)` |

The meta-evaluation process allows developers to create cheaper Judge LLMs (e.g., `gpt-4o-mini`) by tuning prompts on the train set and validating on the test set:

```python
# Check results on train set
meta_evaluations = meta_evaluate_pipeline("gpt-4o-mini", prompts_path, train_set=True)
print(meta_evaluations.report)

# Validate on test set
meta_evaluations = meta_evaluate_pipeline("gpt-4o-mini", prompts_path, train_set=False)
```

**Sources:** [evaluation/evaluation_grouse.ipynb:618-644]()

---

## Dataset Usage Patterns

### Downloading Test Data

The repository includes download patterns for fetching test data:

```python
import os
os.makedirs('data', exist_ok=True)

# Download PDF document
!wget -O data/Understanding_Climate_Change.pdf https://raw.githubusercontent.com/NirDiamant/RAG_TECHNIQUES/main/data/Understanding_Climate_Change.pdf

# Download text document  
!wget -O data/nike_2023_annual_report.txt https://raw.githubusercontent.com/NirDiamant/RAG_TECHNIQUES/main/data/nike_2023_annual_report.txt
```

**Sources:** [all_rag_techniques/relevant_segment_extraction.ipynb:211-217]()

### Document Chunking for Evaluation

```mermaid
graph LR
    RawDoc["Raw Document<br/>nike_2023_annual_report.txt"] --> Splitter["RecursiveCharacterTextSplitter<br/>chunk_size=800<br/>chunk_overlap=0"]
    Splitter --> Chunks["List of chunks"]
    Chunks --> Store["Vector Store<br/>or Key-Value Store"]
    
    Query["Test Query"] --> Rerank["Cohere Rerank v3"]
    Store --> Rerank
    Rerank --> Scores["Relevance Scores"]
    Scores --> Evaluation["Benchmark Metrics"]
```

Example implementation:

```python
from langchain_text_splitters import RecursiveCharacterTextSplitter

def split_into_chunks(text: str, chunk_size: int):
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size, 
        chunk_overlap=0, 
        length_function=len
    )
    texts = text_splitter.create_documents([text])
    chunks = [text.page_content for text in texts]
    return chunks

# Split document
FILE_PATH = "data/nike_2023_annual_report.txt"
with open(FILE_PATH, 'r') as file:
    text = file.read()

chunks = split_into_chunks(text, chunk_size=800)
print(f"Split the document into {len(chunks)} chunks")
# Output: Split the document into 500 chunks
```

**Sources:** [all_rag_techniques/relevant_segment_extraction.ipynb:112-243]()

---

## Evaluation Metrics Computation

### DeepEval Metrics with Benchmarks

```mermaid
graph TB
    Benchmark["KITE/FinanceBench<br/>Questions"] --> TestCase["LLMTestCase<br/>input, actual_output, context"]
    GroundTruth["Q&A JSON"] --> TestCase
    
    TestCase --> GEval["GEval Correctness"]
    TestCase --> Faith["Faithfulness"]
    TestCase --> CtxRel["Contextual Relevancy"]
    
    GEval --> Score1["Correctness Score"]
    Faith --> Score2["Faithfulness Score"]
    CtxRel --> Score3["Relevancy Score"]
    
    Score1 --> Aggregate["Aggregate Metrics"]
    Score2 --> Aggregate
    Score3 --> Aggregate
```

**Sources:** High-level system architecture diagrams, Diagram 4: Evaluation and Quality Assurance Ecosystem

### GroUSE Metrics with Custom Samples

```mermaid
graph TB
    Sample["EvaluationSample"] --> Evaluator["GroundedQAEvaluator"]
    
    Evaluator --> AR["Answer Relevancy<br/>1-5 or null"]
    Evaluator --> Comp["Completeness<br/>1-5 or null"]
    Evaluator --> Faith["Faithfulness<br/>0/1 or null"]
    Evaluator --> Use["Usefulness<br/>0/1 or null"]
    
    AR --> Report["Evaluation Report"]
    Comp --> Report
    Faith --> Report
    Use --> Report
    
    Report --> PA["Positive Acceptance"]
    Report --> NR["Negative Rejection"]
```

Example evaluation with multiple samples:

```python
evaluation_report = evaluator.evaluate(eval_samples=[
    good_sample,
    irrelevant_sample,
    incomplete_sample,
    unfaithful_sample,
    useful_sample,
]).report

print("Average answer relevancy: ", evaluation_report.answer_relevancy)
print("Average completeness: ", evaluation_report.completeness)
print("Average faithfulness: ", evaluation_report.faithfulness)
print("Average usefulness: ", evaluation_report.usefulness)
```

**Sources:** [evaluation/evaluation_grouse.ipynb:293-303]()

---

## Custom Evaluation Sample Creation

### Positive Examples

Good sample with correct citations:

```python
good_sample = EvaluationSample(
    input="Where is the Eiffel Tower located?",
    actual_output="The Eiffel Tower stands in the Champs de Mars in Paris.[1]",
    expected_output="In the Champs de Mars in Paris. [1]",
    references=[
        "The Eiffel Tower is a wrought-iron lattice tower on the Champ de Mars in Paris, France"
    ]
)
```

**Sources:** [evaluation/evaluation_grouse.ipynb:123-130]()

### Negative Examples for Testing

The repository includes various negative sample patterns for testing evaluator robustness:

| Sample Type | Characteristic | Expected Metric |
|-------------|---------------|-----------------|
| **Irrelevant** | Answer doesn't address question | Low answer relevancy |
| **Incomplete** | Missing key information | Low completeness |
| **Unfaithful** | Wrong citations or unsupported claims | Faithfulness = 0 |
| **Useful** | "No document" message with related info | Usefulness = 1 |

Example of an irrelevant sample:

```python
irrelevant_sample = EvaluationSample(
    input="Where is the Eiffel Tower located?",
    actual_output="The Eiffel Tower is mainly made of puddle iron.[2]",
    expected_output="In the Champs de Mars in Paris.[1]",
    references=[
        "The Eiffel Tower is a wrought-iron lattice tower on the Champ de Mars in Paris, France",
        "The puddle iron (wrought iron) of the Eiffel Tower weighs 7,300 tonnes..."
    ]
)
```

**Sources:** [evaluation/evaluation_grouse.ipynb:155-163]()

---

## Benchmark Integration Points

```mermaid
graph TB
    subgraph "Technique Implementations"
        SimpleRAG["Simple RAG"]
        RSE["Relevant Segment Extraction"]
        GraphRAG["Graph RAG"]
        RAPTOR["RAPTOR"]
    end
    
    subgraph "Test Data Sources"
        Nike["nike_2023_annual_report.txt"]
        Climate["Understanding_Climate_Change.pdf"]
        KITE["KITE Benchmark"]
        Finance["FinanceBench"]
    end
    
    subgraph "Evaluation Outputs"
        Metrics["Correctness<br/>Faithfulness<br/>Relevancy"]
        Comparison["Technique Comparison"]
        Report["Performance Report"]
    end
    
    SimpleRAG --> Nike
    SimpleRAG --> Climate
    RSE --> Nike
    RSE --> KITE
    RSE --> Finance
    GraphRAG --> Nike
    RAPTOR --> Climate
    
    Nike --> Metrics
    Climate --> Metrics
    KITE --> Metrics
    Finance --> Metrics
    
    Metrics --> Comparison
    Comparison --> Report
```

Each RAG technique in the repository can be evaluated against these standardized datasets to demonstrate:
- Performance improvements over baseline (Simple RAG)
- Domain-specific effectiveness (FinanceBench for financial techniques)
- General-purpose capabilities (KITE across domains)

**Sources:** High-level system architecture diagrams, [all_rag_techniques/relevant_segment_extraction.ipynb]()

---

## Summary

The benchmarks and test datasets in the RAG Techniques repository provide a comprehensive evaluation foundation through:

1. **Standard Benchmarks**: KITE (50 questions, 4 domains) and FinanceBench for comparative evaluation
2. **Repository Test Data**: Nike annual report and climate change documents in `data/` directory
3. **Ground Truth Formats**: Structured Q&A JSON and `EvaluationSample` objects with references
4. **Meta-Evaluation Sets**: GroUSE train/test splits from Hugging Face for Judge LLM validation
5. **Integration Points**: Direct connections to DeepEval and GroUSE evaluation frameworks

These datasets enable quantitative comparison of RAG techniques, validation of improvements, and standardized reporting of system performance across different retrieval strategies and document types.

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/github-test.yml](.github/workflows/github-test.yml)
- [.github/workflows/local-test.yml](.github/workflows/local-test.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_imports.py](tests/test_imports.py)

</details>



## Purpose and Scope

This document describes the development workflow, testing infrastructure, and quality assurance mechanisms that ensure code reliability and consistency across the RAG Techniques repository. It covers the overall testing philosophy, automated validation pipelines, and development best practices that contributors must follow.

For detailed information about specific testing components, see [Testing Infrastructure](#11.1). For step-by-step contribution procedures, see [Contributing to RAG Techniques](#11.2). For evaluation of RAG system outputs (as opposed to code testing), see [Evaluation and Quality Assurance](#10).

## Development Philosophy

The repository employs a **multi-layered quality assurance strategy** that validates both code correctness and educational value. This dual focus reflects the repository's mission as both a learning resource and a production-ready toolkit.

### Key Principles

1. **Automated Validation**: All code changes trigger automated tests to catch import errors and dependency issues before merge
2. **Path-Based Efficiency**: CI/CD workflows only run full test suites when dependency files change, optimizing resource usage
3. **Educational Standards**: Notebooks must include clear descriptions, visual diagrams, and cleaned outputs
4. **Community-Driven**: Development occurs through Discord discussions, GitHub issues, and pull request reviews
5. **Shared Infrastructure**: Common fixtures and utilities ensure consistent testing across 40+ techniques

Sources: [CONTRIBUTING.md:1-156](), [.github/workflows/github-test.yml:1-35]()

## Testing Strategy Overview

The testing infrastructure comprises three primary validation layers, each serving a distinct purpose in the quality assurance pipeline:

### Testing Architecture

```mermaid
graph TB
    subgraph "Code Sources"
        NB["all_rag_techniques/<br/>Jupyter Notebooks"]
        SC["all_rag_techniques_runnable_scripts/<br/>Python Scripts"]
    end
    
    subgraph "Test Discovery Layer"
        CF["conftest.py<br/>pytest fixtures"]
        NB_FIX["notebook_paths fixture<br/>lines 22-35"]
        SC_FIX["script_paths fixture<br/>lines 38-51"]
    end
    
    subgraph "Validation Layer"
        IMP_TEST["test_imports.py"]
        NB_TEST["test_notebook_imports<br/>lines 73-82"]
        SC_TEST["test_script_imports<br/>lines 84-93"]
        EXEC_NB["execute_imports_from_notebook<br/>lines 8-40"]
        EXEC_SC["execute_imports_from_script_files<br/>lines 42-71"]
    end
    
    subgraph "Shared Test Resources"
        LLM["llm fixture<br/>gpt-4-turbo-preview<br/>lines 54-60"]
        EMB["embeddings fixture<br/>OpenAIEmbeddings<br/>lines 63-65"]
        VSPLIT["text_splitter fixture<br/>CharacterTextSplitter<br/>lines 68-73"]
        TEXTS["sample_texts fixture<br/>lines 76-82"]
        VSTORE["vector_store fixture<br/>FAISS<br/>lines 85-88"]
        RET["retriever fixture<br/>lines 91-93"]
        PROMPT["basic_prompt fixture<br/>PromptTemplate<br/>lines 96-105"]
    end
    
    subgraph "CI/CD Execution"
        GH["github-test.yml<br/>PR validation"]
        LOCAL["local-test.yml<br/>act container"]
    end
    
    NB --> NB_FIX
    SC --> SC_FIX
    
    CF --> NB_FIX
    CF --> SC_FIX
    CF --> LLM
    CF --> EMB
    CF --> VSPLIT
    CF --> TEXTS
    
    NB_FIX --> NB_TEST
    SC_FIX --> SC_TEST
    
    NB_TEST --> EXEC_NB
    SC_TEST --> EXEC_SC
    
    EMB --> VSTORE
    VSPLIT --> VSTORE
    TEXTS --> VSTORE
    
    VSTORE --> RET
    
    IMP_TEST --> GH
    IMP_TEST --> LOCAL
    
    LLM -.provides.-> NB
    EMB -.provides.-> NB
    RET -.provides.-> NB
    PROMPT -.provides.-> NB
    
    style IMP_TEST fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CF fill:#f9f9f9,stroke:#333,stroke-width:2px
    style GH fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Import Validation**: The `test_imports.py` module extracts and executes all import statements from notebooks and scripts, catching missing dependencies before they reach production. It uses regex pattern matching to identify import lines [tests/test_imports.py:22]() and executes them in isolation [tests/test_imports.py:32]().

**Fixture-Based Testing**: The `conftest.py` module provides session-scoped fixtures for common RAG components (LLM, embeddings, vector store), eliminating redundant setup across tests [tests/conftest.py:54-105]().

**CI/CD Integration**: GitHub Actions workflows trigger on pull requests, with path-based filtering to optimize test execution [.github/workflows/github-test.yml:8-9]().

Sources: [tests/test_imports.py:1-93](), [tests/conftest.py:1-105](), [.github/workflows/github-test.yml:1-35]()

## Quality Assurance Layers

### Layer 1: Local Development

Contributors validate their code locally before submission:

| Validation Type | Tool/Method | Purpose |
|----------------|-------------|---------|
| Import Testing | `pytest` | Verify all dependencies are installed |
| Notebook Outputs | Manual clearing | Reduce file size, avoid stale results |
| Code Formatting | LLM review (optional) | Improve readability |
| Cell Descriptions | Manual markdown | Document code purpose |

The optional `--exclude` parameter allows selective test execution during development [tests/conftest.py:16-19]():

```python
pytest --exclude="notebook1.ipynb,script2.py"
```

Sources: [CONTRIBUTING.md:127-144](), [tests/conftest.py:16-19]()

### Layer 2: Automated CI/CD Validation

Two GitHub Actions workflows provide automated testing:

#### PR Validation Workflow (github-test.yml)

```mermaid
graph LR
    subgraph "Trigger Conditions"
        PR["Pull Request<br/>opened/synchronize/reopened"]
        BRANCH["Target: main"]
        PATH["Path: requirements.txt"]
    end
    
    subgraph "Execution Environment"
        UBUNTU["ubuntu-latest"]
        PY["Python 3.12.6"]
        ENV["OPENAI_API_KEY=123"]
    end
    
    subgraph "Execution Steps"
        CHECKOUT["actions/checkout@v3"]
        SETUP["actions/setup-python@v4<br/>with pip cache"]
        INSTALL["pip install -r requirements.txt"]
        PYTEST["pytest<br/>all tests"]
    end
    
    PR --> CHECKOUT
    BRANCH --> CHECKOUT
    PATH --> CHECKOUT
    
    CHECKOUT --> SETUP
    UBUNTU -.runs on.-> SETUP
    PY -.version.-> SETUP
    ENV -.provides.-> SETUP
    
    SETUP --> INSTALL
    INSTALL --> PYTEST
    
    style PYTEST fill:#f9f9f9,stroke:#333,stroke-width:2px
```

The workflow **only triggers on `requirements.txt` changes** [.github/workflows/github-test.yml:8-9](), preventing unnecessary test runs for documentation or notebook updates. This path-based filtering optimizes CI resource usage while ensuring dependency changes are validated.

The `OPENAI_API_KEY` environment variable is set to a placeholder value `"123"` [.github/workflows/github-test.yml:16](), sufficient for import validation which doesn't make actual API calls.

Sources: [.github/workflows/github-test.yml:1-35]()

#### Local Testing Workflow (local-test.yml)

For contributors without CI access, the `local-test.yml` workflow enables local CI simulation using `act`:

```bash
act -W .github/workflows/local-test.yml
```

This workflow uses the `catthehacker/ubuntu:act-latest` container image [.github/workflows/local-test.yml:9](), providing a consistent execution environment that mirrors GitHub's runners.

Sources: [.github/workflows/local-test.yml:1-30]()

### Layer 3: Documentation and Visual Standards

Beyond code validation, contributions must meet documentation standards:

**Required Components**:
- Title and overview
- Detailed explanation with motivation and benefits
- Visual diagram in Mermaid syntax, converted to SVG and stored in `images/` folder
- Step-by-step implementation with comments
- Usage example
- Comparison with basic RAG
- References (if applicable)

**README Synchronization**: New techniques require updates to **both** the numbered list and the comparison table in `README.md`, with matching technique numbers [CONTRIBUTING.md:46-92]().

Sources: [CONTRIBUTING.md:94-126]()

## Development Workflow

### Complete Contribution Pipeline

```mermaid
graph TB
    subgraph "Initiation"
        IDEA["Contributor Idea"]
        DISCORD["Discord Discussion<br/>discord.gg/cA6Aa4uyDX"]
        ISSUE["GitHub Issue"]
    end
    
    subgraph "Repository Setup"
        FORK["Fork Repository"]
        BRANCH["Create Branch from main"]
    end
    
    subgraph "Implementation Phase"
        NB["Create Notebook<br/>all_rag_techniques/"]
        SCRIPT["Create Runnable Script<br/>all_rag_techniques_runnable_scripts/"]
        DIAGRAM["Create Mermaid Diagram"]
        SVG["Convert to SVG<br/>mermaid.live"]
        IMG["Store in images/ folder"]
    end
    
    subgraph "Documentation Phase"
        LIST["Update README list<br/>with number and emoji"]
        TABLE["Update README table<br/>with category and links"]
        RENUM["Renumber subsequent techniques<br/>in both list and table"]
    end
    
    subgraph "Quality Phase"
        CLEAR["Clear notebook outputs"]
        DESC["Add cell descriptions"]
        FORMAT["Format code"]
        LLM_REV["Optional: LLM review"]
    end
    
    subgraph "Local Validation"
        L_TEST["pytest locally"]
        L_IMP["test_imports.py"]
        L_FIX["conftest.py fixtures"]
    end
    
    subgraph "Submission"
        SYNC["Sync with main branch"]
        COMMIT["Commit with clear message"]
        PUSH["Push to fork"]
        PR_SUB["Submit Pull Request"]
    end
    
    subgraph "CI/CD Validation"
        GH_TRIG["GitHub Actions trigger"]
        PATH_CHK["Check paths filter"]
        PY_SETUP["Setup Python 3.12.6"]
        INST_DEP["Install requirements.txt"]
        RUN_TEST["Run pytest"]
    end
    
    subgraph "Review and Merge"
        CODE_REV["Code Review"]
        DISCUSS["PR Discussion"]
        APPROVE["Approval"]
        MERGE["Merge to main"]
    end
    
    IDEA --> DISCORD
    IDEA --> ISSUE
    DISCORD --> FORK
    ISSUE --> FORK
    
    FORK --> BRANCH
    BRANCH --> NB
    BRANCH --> SCRIPT
    
    NB --> DIAGRAM
    DIAGRAM --> SVG
    SVG --> IMG
    
    NB --> LIST
    SCRIPT --> TABLE
    LIST --> RENUM
    TABLE --> RENUM
    
    NB --> CLEAR
    CLEAR --> DESC
    DESC --> FORMAT
    FORMAT --> LLM_REV
    
    LLM_REV --> L_TEST
    L_TEST --> L_IMP
    L_IMP --> L_FIX
    
    L_FIX --> SYNC
    SYNC --> COMMIT
    COMMIT --> PUSH
    PUSH --> PR_SUB
    
    PR_SUB --> GH_TRIG
    GH_TRIG --> PATH_CHK
    PATH_CHK --> PY_SETUP
    PY_SETUP --> INST_DEP
    INST_DEP --> RUN_TEST
    
    RUN_TEST --> CODE_REV
    CODE_REV --> DISCUSS
    DISCUSS --> APPROVE
    APPROVE --> MERGE
    
    style L_TEST fill:#f9f9f9,stroke:#333,stroke-width:2px
    style RUN_TEST fill:#f9f9f9,stroke:#333,stroke-width:2px
    style MERGE fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [CONTRIBUTING.md:30-92]()

### Test Fixture Dependency Graph

The `conftest.py` module establishes a dependency hierarchy for shared test resources:

```mermaid
graph TB
    subgraph "Base Fixtures - No Dependencies"
        LLM["llm<br/>ChatOpenAI<br/>scope=session<br/>lines 54-60"]
        EMB["embeddings<br/>OpenAIEmbeddings<br/>scope=session<br/>lines 63-65"]
        SPLITTER["text_splitter<br/>CharacterTextSplitter<br/>chunk_size=1000<br/>overlap=200<br/>lines 68-73"]
        TEXTS["sample_texts<br/>3 test documents<br/>lines 76-82"]
    end
    
    subgraph "Intermediate Fixtures"
        VSTORE["vector_store<br/>FAISS.from_documents<br/>depends: embeddings, sample_texts, text_splitter<br/>lines 85-88"]
    end
    
    subgraph "Derived Fixtures"
        RET["retriever<br/>as_retriever(k=2)<br/>depends: vector_store<br/>lines 91-93"]
        PROMPT["basic_prompt<br/>PromptTemplate<br/>context + question<br/>lines 96-105"]
    end
    
    subgraph "Dynamic Fixtures"
        NB_PATHS["notebook_paths<br/>discovers all_rag_techniques/<br/>supports --exclude<br/>lines 22-35"]
        SC_PATHS["script_paths<br/>discovers all_rag_techniques_runnable_scripts/<br/>supports --exclude<br/>lines 38-51"]
    end
    
    EMB --> VSTORE
    TEXTS --> VSTORE
    SPLITTER --> VSTORE
    
    VSTORE --> RET
    
    NB_PATHS -.used by.-> TEST_NB["test_notebook_imports"]
    SC_PATHS -.used by.-> TEST_SC["test_script_imports"]
    
    LLM -.available to.-> NB_PATHS
    EMB -.available to.-> NB_PATHS
    RET -.available to.-> NB_PATHS
    PROMPT -.available to.-> NB_PATHS
    
    style VSTORE fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Session Scope**: All fixtures use `scope="session"` [tests/conftest.py:53-67](), creating resources once per test session to minimize overhead.

**Composition Pattern**: The `vector_store` fixture depends on three other fixtures (`embeddings`, `sample_texts`, `text_splitter`) [tests/conftest.py:85-88](), demonstrating pytest's dependency injection.

**Dynamic Discovery**: The `notebook_paths` and `script_paths` fixtures dynamically discover test targets from their respective directories [tests/conftest.py:24-25](), [tests/conftest.py:40]().

Sources: [tests/conftest.py:22-105]()

## Integration with Repository Structure

### Directory-Based Test Organization

The testing infrastructure maps directly to the repository's dual-implementation strategy:

| Directory | Content | Test Method | Pytest Fixture |
|-----------|---------|-------------|----------------|
| `all_rag_techniques/` | Jupyter notebooks (40+ techniques) | Import extraction via `nbformat` | `notebook_paths` |
| `all_rag_techniques_runnable_scripts/` | Production Python scripts | Direct import execution | `script_paths` |
| `tests/` | Test modules and fixtures | Pytest discovery | Built-in |
| `helper_functions.py` | Shared utilities (19.09 importance) | Imported by techniques | N/A |
| `requirements.txt` | Dependency specifications (27.88 importance) | CI/CD trigger | N/A |

**Exclusion Mechanism**: Both fixture types support selective testing via command-line exclusion [tests/conftest.py:18-19]():

```python
pytest --exclude="technique1.ipynb,script2.py"
```

This enables rapid iteration when working on specific techniques without running the full test suite.

Sources: [tests/conftest.py:22-51](), [CONTRIBUTING.md:1-156]()

### Import Validation Strategy

The `test_imports.py` module implements regex-based import extraction for both notebooks and scripts:

**Notebook Processing**:
1. Load notebook using `nbformat.read()` [tests/test_imports.py:16-17]()
2. Iterate through code cells [tests/test_imports.py:26]()
3. Match import lines with regex pattern [tests/test_imports.py:22-30]()
4. Execute each import in isolation [tests/test_imports.py:32]()
5. Collect errors with detailed location information [tests/test_imports.py:34-39]()

**Script Processing**:
1. Read script as text lines [tests/test_imports.py:50-51]()
2. Match import lines with same regex pattern [tests/test_imports.py:56-61]()
3. Execute each import [tests/test_imports.py:63]()
4. Collect errors with line numbers [tests/test_imports.py:65-70]()

The regex pattern captures both standard imports and multi-line from-imports [tests/test_imports.py:22]():
```python
r'^\s*(import\s+[\w.]+|from\s+[\w.]+\s+import\s+(\([\w\s,\n()]+\)|[\w\s,]+))'
```

Sources: [tests/test_imports.py:8-93]()

## CI/CD Optimization Strategies

### Path-Based Filtering

The GitHub Actions workflow employs intelligent path filtering to minimize unnecessary test runs:

```yaml
on:
  pull_request:
    paths:
      - "requirements.txt"
```

This configuration ensures tests only run when dependency changes occur [.github/workflows/github-test.yml:8-9](). Changes to notebooks, documentation, or other files bypass CI, reducing resource consumption and speeding up the development cycle.

**Rationale**: Import validation tests verify that dependencies are correctly specified in `requirements.txt`. If that file doesn't change, the import tests will produce identical results to the previous run.

### Pip Caching

The workflow uses `setup-python` action's built-in pip caching [.github/workflows/github-test.yml:26]():

```yaml
- name: Set up Python
  uses: actions/setup-python@v4
  with:
    python-version: '3.12.6'
    cache: 'pip'
```

This caches installed packages between workflow runs, reducing installation time from minutes to seconds for unchanged dependencies.

### Mock API Keys

Test environments use placeholder API keys [.github/workflows/github-test.yml:16]():

```yaml
env:
  OPENAI_API_KEY: "123"
```

This approach works because import validation doesn't make actual API calls—it only verifies that packages can be imported successfully.

Sources: [.github/workflows/github-test.yml:1-35]()

## Testing Best Practices

### For Notebook Contributors

1. **Clear All Outputs**: Before committing, clear all cell outputs to reduce file size and prevent stale results from being committed [CONTRIBUTING.md:134]()

2. **Add Cell Descriptions**: Every code cell should have a preceding markdown cell describing its purpose [CONTRIBUTING.md:131]()

3. **Run Local Tests**: Execute `pytest` locally before pushing to catch import issues early [CONTRIBUTING.md:34]()

4. **Use Fixtures**: Leverage shared fixtures from `conftest.py` rather than recreating common resources [tests/conftest.py:54-105]()

### For Script Contributors

1. **Match Notebook Structure**: Runnable scripts should implement the same technique as their corresponding notebook but in production-ready form [CONTRIBUTING.md:45]()

2. **Include Error Handling**: Scripts should handle missing dependencies gracefully with informative error messages

3. **Document Parameters**: Use argparse or similar to expose configurable parameters

4. **Test Import Patterns**: Verify that all imports follow the patterns recognized by the regex in `test_imports.py` [tests/test_imports.py:22]()

### For Framework Maintainers

1. **Update Fixtures Sparingly**: Changes to `conftest.py` fixtures affect all tests—coordinate through Discord before major modifications

2. **Extend Exclusion Carefully**: The `--exclude` mechanism should remain simple—complex filtering logic should go in individual test files

3. **Document CI Changes**: Any modifications to GitHub Actions workflows should include rationale comments

Sources: [CONTRIBUTING.md:127-144](), [tests/conftest.py:1-105]()

## Common Testing Scenarios

### Testing a New Technique Locally

```bash
# Install dependencies
pip install -r requirements.txt

# Run all tests
pytest

# Test specific notebook
pytest tests/test_imports.py::test_notebook_imports \
  --exclude="other_notebook1.ipynb,other_notebook2.ipynb"

# Test specific script
pytest tests/test_imports.py::test_script_imports \
  --exclude="other_script1.py,other_script2.py"
```

### Debugging Import Failures

When import tests fail, the error message includes:
- File path (notebook or script)
- Cell number (notebooks) or line number (scripts)
- The failing import statement
- The Python exception

Example error format [tests/test_imports.py:34-39]():
```
Notebook: all_rag_techniques/new_technique.ipynb, Cell: 5, Line: 2
Failed to execute import: from new_library import NewClass
Exception: ModuleNotFoundError: No module named 'new_library'
```

**Resolution Steps**:
1. Add missing package to `requirements.txt`
2. Install locally: `pip install <package>`
3. Rerun tests to verify fix
4. Commit both code changes and `requirements.txt` update

### Running CI Locally with Act

For contributors who want to test the full CI pipeline before pushing:

```bash
# Install act (GitHub Actions local runner)
# See: https://github.com/nektos/act

# Run the PR test workflow
act pull_request -W .github/workflows/github-test.yml

# Run the local test workflow
act workflow_dispatch -W .github/workflows/local-test.yml
```

The `local-test.yml` workflow is specifically designed for `act` execution [.github/workflows/local-test.yml:1-30](), using compatible container images and simplified triggers.

Sources: [tests/test_imports.py:34-39](), [.github/workflows/local-test.yml:1-30]()

## Future Testing Enhancements

### Planned Improvements

While the current testing infrastructure focuses on import validation, the framework supports future expansion:

**Potential Test Additions**:
- Output validation: Verify notebook execution produces expected results
- Performance benchmarks: Track retrieval latency and memory usage
- Integration tests: End-to-end RAG pipeline validation using fixtures from `conftest.py`
- Documentation tests: Verify README synchronization automatically
- Visual regression: Validate generated Mermaid diagrams

**Infrastructure Extensions**:
- Multiple Python version testing (currently pinned to 3.12.6)
- Dependency matrix testing (test with multiple LangChain/LlamaIndex versions)
- Scheduled test runs for dependency updates
- Code coverage reporting

The existing fixture architecture [tests/conftest.py:54-105]() provides the foundation for these enhancements—new test modules can leverage the same shared resources (LLM, embeddings, vector stores) without modification.

Sources: [tests/conftest.py:54-105](), [.github/workflows/github-test.yml:23-26]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/github-test.yml](.github/workflows/github-test.yml)
- [.github/workflows/local-test.yml](.github/workflows/local-test.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_imports.py](tests/test_imports.py)

</details>



## Purpose and Scope

This document covers the automated testing infrastructure that ensures code quality and validates the functionality of RAG techniques in the repository. The testing system includes import validation, continuous integration workflows, and test configuration management. For information about evaluation of RAG system performance and quality metrics, see [GroUSE Evaluation Framework](#9.1).

The testing infrastructure serves three primary functions:
1. **Import Validation**: Ensures all notebooks and scripts can successfully import their dependencies
2. **Continuous Integration**: Automates testing on pull requests and code changes
3. **Test Configuration**: Provides reusable fixtures and configurations for testing RAG components

## Test Framework Architecture

The testing infrastructure is built around pytest with custom fixtures and configuration management to support the diverse collection of RAG techniques.

### Testing System Architecture

```mermaid
graph TD
    subgraph "GitHub Actions CI/CD"
        GHTEST["github-test.yml<br/>PR Testing Workflow"]
        LOCALTEST["local-test.yml<br/>Local act Testing"]
    end
    
    subgraph "pytest Framework"
        CONFTEST["conftest.py<br/>Test Configuration"]
        TESTIMPORTS["test_imports.py<br/>Import Validation"]
    end
    
    subgraph "Test Fixtures"
        LLM_FIXTURE["llm()<br/>ChatOpenAI Instance"]
        EMBEDDINGS_FIXTURE["embeddings()<br/>OpenAIEmbeddings"]
        VECTORSTORE_FIXTURE["vector_store()<br/>FAISS Instance"]
        RETRIEVER_FIXTURE["retriever()<br/>Vector Retriever"]
        PROMPT_FIXTURE["basic_prompt()<br/>PromptTemplate"]
    end
    
    subgraph "Test Targets"
        NOTEBOOKS["all_rag_techniques/<br/>*.ipynb Files"]
        SCRIPTS["all_rag_techniques_runnable_scripts/<br/>*.py Files"]
    end
    
    GHTEST --> CONFTEST
    LOCALTEST --> CONFTEST
    CONFTEST --> LLM_FIXTURE
    CONFTEST --> EMBEDDINGS_FIXTURE
    CONFTEST --> VECTORSTORE_FIXTURE
    CONFTEST --> RETRIEVER_FIXTURE
    CONFTEST --> PROMPT_FIXTURE
    
    TESTIMPORTS --> NOTEBOOKS
    TESTIMPORTS --> SCRIPTS
    
    CONFTEST --> TESTIMPORTS
```

Sources: [.github/workflows/github-test.yml:1-35](), [.github/workflows/local-test.yml:1-30](), [tests/conftest.py:1-105](), [tests/test_imports.py:1-93]()

## Import Validation System

The import validation system ensures that all RAG technique implementations can successfully import their required dependencies without errors.

### Import Validation Process

```mermaid
graph TD
    subgraph "test_imports.py Functions"
        EXECUTE_NB["execute_imports_from_notebook()<br/>Extract & Execute Notebook Imports"]
        EXECUTE_SCRIPT["execute_imports_from_script_files()<br/>Extract & Execute Script Imports"]
        TEST_NB["test_notebook_imports()<br/>Test All Notebooks"]
        TEST_SCRIPT["test_script_imports()<br/>Test All Scripts"]
    end
    
    subgraph "Import Pattern Matching"
        IMPORT_REGEX["import_pattern<br/>Regex: '^\\s*(import\\s+[\\w.]+|from\\s+[\\w.]+\\s+import\\s+...)'"]
    end
    
    subgraph "File Processing"
        NBFORMAT["nbformat.read()<br/>Parse Jupyter Notebooks"]
        FILE_READ["open().readlines()<br/>Parse Python Scripts"]
    end
    
    subgraph "Execution & Validation"
        EXEC_IMPORT["exec(line.strip())<br/>Execute Import Statement"]
        ERROR_COLLECT["Error Collection<br/>Cell/Line Level Tracking"]
    end
    
    TEST_NB --> EXECUTE_NB
    TEST_SCRIPT --> EXECUTE_SCRIPT
    
    EXECUTE_NB --> NBFORMAT
    EXECUTE_SCRIPT --> FILE_READ
    
    NBFORMAT --> IMPORT_REGEX
    FILE_READ --> IMPORT_REGEX
    
    IMPORT_REGEX --> EXEC_IMPORT
    EXEC_IMPORT --> ERROR_COLLECT
```

Sources: [tests/test_imports.py:8-41](), [tests/test_imports.py:42-71](), [tests/test_imports.py:73-93]()

### Import Testing Functions

The import validation system uses two main testing functions:

| Function | Purpose | Target Files |
|----------|---------|--------------|
| `execute_imports_from_notebook()` | Extracts and validates imports from Jupyter notebooks | `all_rag_techniques/*.ipynb` |
| `execute_imports_from_script_files()` | Extracts and validates imports from Python scripts | `all_rag_techniques_runnable_scripts/*.py` |

Both functions use a regex pattern to identify import statements: [tests/test_imports.py:22]() and [tests/test_imports.py:56](). The pattern matches both `import module` and `from module import item` syntax, including multi-line imports with parentheses.

**Error Tracking**: Each function provides detailed error reporting including:
- File path and name
- Cell number (for notebooks) or line number (for scripts)  
- The specific import statement that failed
- The exception details

Sources: [tests/test_imports.py:21-40](), [tests/test_imports.py:55-71]()

## Continuous Integration Workflows

The repository uses GitHub Actions to automate testing on pull requests and code changes.

### CI/CD Workflow Configuration

```mermaid
graph LR
    subgraph "Trigger Events"
        PR_OPEN["Pull Request Opened"]
        PR_SYNC["Pull Request Synchronized"] 
        PR_REOPEN["Pull Request Reopened"]
        MANUAL["Manual Workflow Dispatch"]
    end
    
    subgraph "github-test.yml Workflow"
        CHECKOUT_GH["Checkout Code<br/>actions/checkout@v3"]
        PYTHON_GH["Setup Python 3.12.6<br/>actions/setup-python@v4"]
        INSTALL_GH["Install Dependencies<br/>pip install -r requirements.txt"]
        RUN_PYTEST_GH["Run Tests<br/>pytest"]
    end
    
    subgraph "local-test.yml Workflow"
        CHECKOUT_LOCAL["Checkout Code<br/>actions/checkout@v3"]
        PYTHON_LOCAL["Setup Python 3.12.6<br/>actions/setup-python@v4"]
        INSTALL_LOCAL["Install Dependencies<br/>pip install -r requirements.txt"]
        RUN_PYTEST_LOCAL["Run Tests<br/>pytest"]
    end
    
    PR_OPEN --> CHECKOUT_GH
    PR_SYNC --> CHECKOUT_GH
    PR_REOPEN --> CHECKOUT_GH
    MANUAL --> CHECKOUT_LOCAL
    
    CHECKOUT_GH --> PYTHON_GH
    PYTHON_GH --> INSTALL_GH
    INSTALL_GH --> RUN_PYTEST_GH
    
    CHECKOUT_LOCAL --> PYTHON_LOCAL
    PYTHON_LOCAL --> INSTALL_LOCAL
    INSTALL_LOCAL --> RUN_PYTEST_LOCAL
```

Sources: [.github/workflows/github-test.yml:3-35](), [.github/workflows/local-test.yml:3-30]()

### Workflow Triggers and Conditions

**GitHub PR Test Workflow** [.github/workflows/github-test.yml:3-10]():
- Triggers on pull requests to `main` branch
- Only runs when `requirements.txt` is modified
- Uses `ubuntu-latest` runner environment

**Local Test Workflow** [.github/workflows/local-test.yml:3-9]():
- Manual trigger via `workflow_dispatch`
- Uses `catthehacker/ubuntu:act-latest` container for local testing with act

Both workflows set a mock `OPENAI_API_KEY: "123"` environment variable [.github/workflows/github-test.yml:16]() to prevent API authentication issues during testing.

Sources: [.github/workflows/github-test.yml:1-35](), [.github/workflows/local-test.yml:1-30]()

## Test Fixtures and Configuration

The `conftest.py` file provides reusable test fixtures that support testing of RAG components across the repository.

### Core Test Fixtures

| Fixture | Type | Purpose | Scope |
|---------|------|---------|-------|
| `llm()` | `ChatOpenAI` | GPT-4 model instance for testing | Session |
| `embeddings()` | `OpenAIEmbeddings` | Embedding model for vector operations | Session |
| `text_splitter()` | `CharacterTextSplitter` | Document chunking configuration | Session |
| `sample_texts()` | List[str] | Test data for RAG operations | Session |
| `vector_store()` | `FAISS` | Pre-built vector store from sample texts | Session |
| `retriever()` | Retriever | Vector retriever with k=2 configuration | Session |
| `basic_prompt()` | `PromptTemplate` | Standard QA prompt template | Session |

### Test Configuration Details

**LLM Configuration** [tests/conftest.py:54-60]():
```python
ChatOpenAI(
    temperature=0,
    model_name="gpt-4-turbo-preview", 
    max_tokens=4000
)
```

**Text Splitter Configuration** [tests/conftest.py:68-73]():
```python
CharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200
)
```

**Sample Test Data** [tests/conftest.py:76-82]():
- Earth science facts
- Climate change topics  
- Renewable energy information

The fixtures are designed with session scope to minimize setup overhead across multiple test functions.

Sources: [tests/conftest.py:53-105]()

### Path Configuration and Exclusions

The `conftest.py` provides fixtures for dynamically discovering test targets:

**Notebook Path Discovery** [tests/conftest.py:21-35]():
- Scans `all_rag_techniques/` directory
- Supports exclusion via `--exclude` command line option
- Filters by `.ipynb` extension

**Script Path Discovery** [tests/conftest.py:37-51]():
- Scans `all_rag_techniques_runnable_scripts/` directory  
- Supports exclusion via `--exclude` command line option
- Filters by `.py` extension

The exclusion mechanism allows selective testing when certain notebooks or scripts have known issues or dependencies.

Sources: [tests/conftest.py:16-51]()

## Testing Guidelines for Contributors

The contributing guidelines establish testing standards and practices for new RAG technique implementations.

### Contribution Testing Process

```mermaid
graph TD
    subgraph "Code Contribution Flow"
        FORK["Fork Repository<br/>Create Branch from main"]
        IMPLEMENT["Implement Changes<br/>Add New RAG Technique"]
        TEST_LOCAL["Test Locally<br/>Ensure Changes Work"]
        UPDATE_BRANCH["Stay Updated<br/>Sync with main Branch"]
        SUBMIT_PR["Submit Pull Request<br/>Trigger CI Testing"]
    end
    
    subgraph "Quality Standards"
        CODE_STYLE["Follow Coding Conventions<br/>Clean, Readable Code"]
        CLEAR_OUTPUTS["Clear Notebook Outputs<br/>Remove Unnecessary Results"]
        COMMENTS["Add Clear Comments<br/>Explain Complex Logic"]
        LLM_REVIEW["Language Model Review<br/>Code Formatting Check"]
    end
    
    subgraph "Documentation Requirements"
        UPDATE_README["Update README.md<br/>List and Table Entries"]
        NOTEBOOK_STRUCTURE["Follow Notebook Structure<br/>Title, Explanation, Implementation"]
        VISUAL_DIAGRAMS["Include Visual Diagrams<br/>Mermaid SVG Format"]
    end
    
    FORK --> IMPLEMENT
    IMPLEMENT --> TEST_LOCAL
    TEST_LOCAL --> UPDATE_BRANCH
    UPDATE_BRANCH --> SUBMIT_PR
    
    IMPLEMENT --> CODE_STYLE
    IMPLEMENT --> CLEAR_OUTPUTS
    IMPLEMENT --> COMMENTS
    IMPLEMENT --> LLM_REVIEW
    
    IMPLEMENT --> UPDATE_README
    IMPLEMENT --> NOTEBOOK_STRUCTURE
    IMPLEMENT --> VISUAL_DIAGRAMS
```

Sources: [CONTRIBUTING.md:32-40](), [CONTRIBUTING.md:127-145](), [CONTRIBUTING.md:94-126]()

### Code Quality Requirements

**Testing Standards** [CONTRIBUTING.md:34]():
- All changes must be tested locally before submission
- Code must follow repository style conventions  
- Git commits should be informative and concise

**Notebook Best Practices** [CONTRIBUTING.md:129-136]():
- Each code cell requires a descriptive markdown header
- Clear all unnecessary outputs before committing
- Maintain consistent formatting throughout notebooks

**Code Review Process** [CONTRIBUTING.md:139-144]():
- Write clean, readable code with clear comments
- Consider language model review for formatting improvements
- Focus on code accessibility and maintainability

Sources: [CONTRIBUTING.md:30-40](), [CONTRIBUTING.md:127-145]()

### Documentation and Integration Requirements

**README Updates** [CONTRIBUTING.md:46-92]():
- Add new techniques to both the numbered list and comparison table
- Maintain sequential numbering across all entries
- Update subsequent technique numbers when inserting new methods

**Visual Documentation** [CONTRIBUTING.md:102-115]():
- Include Mermaid diagrams for technique visualization
- Store SVG files in the `images/` folder with descriptive names
- Use Mermaid Live Editor for diagram creation and export

The testing infrastructure ensures that all contributions meet quality standards through automated import validation and CI/CD workflows, while the contributing guidelines provide clear expectations for code quality and documentation.

Sources: [CONTRIBUTING.md:41-92](), [CONTRIBUTING.md:96-126]()

---

# Page: Contributing to RAG Techniques

# Contributing to RAG Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_imports.py](tests/test_imports.py)

</details>



This page documents the contribution workflow for the RAG Techniques repository. The process involves forking the repository, creating notebooks in `all_rag_techniques/` or scripts in `all_rag_techniques_runnable_scripts/`, updating `README.md` with synchronized numbering, and passing automated `pytest` validation via GitHub Actions.

For repository architecture and technique taxonomy, see [RAG Techniques Overview](#1). For testing infrastructure details, see [Testing Infrastructure](#11.1).

## Repository Structure and Contribution Entry Points

### Repository Directory Organization

| Directory/File | Purpose | Validation |
|----------------|---------|------------|
| `all_rag_techniques/` | Jupyter notebooks (.ipynb) with educational implementations | `test_imports.py::test_notebook_imports()` |
| `all_rag_techniques_runnable_scripts/` | Production-ready Python scripts (.py) | `test_imports.py::test_script_imports()` |
| `tests/` | pytest test suite with `conftest.py` fixtures | Executed by `.github/workflows/github-test.yml` |
| `images/` | SVG diagrams generated from Mermaid syntax | Referenced in notebooks via `![](../images/diagram.svg)` |
| `requirements.txt` | Python dependencies | Triggers CI when modified (line 10 in `github-test.yml`) |
| `README.md` | Technique list and table (must be synchronized) | Manual verification required |

### File-Level Contribution Workflow

```mermaid
flowchart TD
    Fork["Fork Repository"] --> Clone["git clone forked-repo"]
    Clone --> Branch["git checkout -b feature-branch"]
    
    Branch --> NotebookCreate["Create notebook in all_rag_techniques/"]
    Branch --> ScriptCreate["Create script in all_rag_techniques_runnable_scripts/"]
    
    NotebookCreate --> UpdateREADME["Update README.md"]
    ScriptCreate --> UpdateREADME
    
    UpdateREADME --> ListUpdate["Add to numbered list (line ~50-300)"]
    UpdateREADME --> TableUpdate["Add to techniques table (line ~400-600)"]
    
    ListUpdate --> NumberSync["Verify number synchronization"]
    TableUpdate --> NumberSync
    
    NumberSync --> LocalTest["pytest tests/"]
    LocalTest --> CommitPush["git commit && git push"]
    
    CommitPush --> PR["Create Pull Request to main"]
    PR --> GitHubActions[".github/workflows/github-test.yml"]
    
    GitHubActions --> JobTest["jobs.test runs on ubuntu-latest"]
    JobTest --> PythonSetup["actions/setup-python@v2 (3.12.6)"]
    PythonSetup --> PipInstall["pip install -r requirements.txt"]
    PipInstall --> PytestRun["pytest tests/test_imports.py"]
    
    PytestRun --> ImportValidation["execute_imports_from_notebook() & execute_imports_from_script_files()"]
    ImportValidation --> PassFail{"Tests Pass?"}
    
    PassFail -->|Pass| Merge["Merge to main"]
    PassFail -->|Fail| FixErrors["Fix import errors"]
    FixErrors --> CommitPush
```

**Community Channels**: Discord server at [discord.gg/cA6Aa4uyDX](https://discord.gg/cA6Aa4uyDX) (referenced in [CONTRIBUTING.md:9]()), GitHub Issues for bug reports and feature requests.

Sources: [CONTRIBUTING.md:5-11](), [CONTRIBUTING.md:32-39](), [.github/workflows/github-test.yml:1-35](), [tests/test_imports.py:8-93](), [tests/conftest.py:16-51]()

## Contribution Types and Requirements

| Contribution Type | Files Modified | Testing Required | Documentation Required |
|-------------------|----------------|------------------|------------------------|
| New RAG Technique | `all_rag_techniques/*.ipynb`, `all_rag_techniques_runnable_scripts/*.py`, `README.md`, `images/*.svg` | `pytest tests/test_imports.py` | Notebook structure per [CONTRIBUTING.md:94-125](), README list + table update |
| Enhance Existing Technique | Existing `.ipynb` or `.py` files | Import validation if dependencies change | Update existing documentation cells |
| Bug Fix | Target `.ipynb` or `.py` file | Verify fix doesn't break imports | Add markdown cell explaining fix |
| Add Dependencies | `requirements.txt` | Full `pytest` suite triggered by path filter | Document new package usage |
| Documentation | `README.md`, notebook markdown cells | None (non-code changes) | Maintain consistency with existing style |

Sources: [CONTRIBUTING.md:13-24](), [CONTRIBUTING.md:30-39]()

## CI/CD Pipeline and Automated Testing

### GitHub Actions Workflow Execution

When a pull request is created targeting `main`, the workflow defined in `.github/workflows/github-test.yml` executes automatically.

**Workflow Trigger Configuration** ([.github/workflows/github-test.yml:3-10]()):
```yaml
on:
  pull_request:
    branches: [ main ]
    paths:
      - 'requirements.txt'
```

The `paths` filter ensures tests run only when dependencies change, optimizing CI resource usage.

### Test Execution Pipeline - Code Entity Mapping

```mermaid
flowchart TD
    PREvent["pull_request event"] --> WorkflowFile[".github/workflows/github-test.yml"]
    WorkflowFile --> JobDef["jobs.test"]
    
    JobDef --> Runner["runs-on: ubuntu-latest"]
    Runner --> Checkout["actions/checkout@v2"]
    Checkout --> SetupPython["actions/setup-python@v2<br/>python-version: 3.12.6"]
    
    SetupPython --> InstallDeps["pip install -r requirements.txt"]
    InstallDeps --> PytestCmd["pytest tests/test_imports.py"]
    
    PytestCmd --> ConfTest["tests/conftest.py loads"]
    ConfTest --> Fixture1["@pytest.fixture notebook_paths"]
    ConfTest --> Fixture2["@pytest.fixture script_paths"]
    
    Fixture1 --> ExcludeOption["request.config.getoption('--exclude')"]
    Fixture2 --> ExcludeOption
    
    PytestCmd --> TestFunc1["test_notebook_imports(notebook_paths)"]
    PytestCmd --> TestFunc2["test_script_imports(script_paths)"]
    
    TestFunc1 --> ExecFunc1["execute_imports_from_notebook(path)"]
    TestFunc2 --> ExecFunc2["execute_imports_from_script_files(path)"]
    
    ExecFunc1 --> Regex["import_pattern = re.compile()"]
    ExecFunc2 --> Regex
    
    Regex --> Match["import_pattern.match(line)"]
    Match --> Exec["exec(line.strip())"]
    
    Exec --> Results{"Import Success?"}
    Results -->|Pass| PassBadge["PR status: success"]
    Results -->|Fail| FailMsg["errors.append(error_message)"]
    FailMsg --> PytestFail["pytest.fail()"]
```

**Key Code Entities**:
- `pytest.fixture` decorators in [tests/conftest.py:21-51]() define `notebook_paths` and `script_paths` fixtures
- `execute_imports_from_notebook()` in [tests/test_imports.py:8-40]() uses `nbformat.read()` to parse notebooks
- `execute_imports_from_script_files()` in [tests/test_imports.py:42-71]() validates Python scripts
- Import regex pattern `r'^\s*(import\s+[\w.]+|from\s+[\w.]+\s+import\s+(\([\w\s,\n()]+\)|[\w\s,]+))'` in [tests/test_imports.py:22]() and [tests/test_imports.py:56]()

**Local Testing**: Execute `pytest tests/test_imports.py` before pushing to verify imports locally. Use `--exclude` flag to skip specific files: `pytest tests/ --exclude="problematic_notebook.ipynb,script.py"`.

Sources: [.github/workflows/github-test.yml:1-35](), [tests/conftest.py:16-51](), [tests/test_imports.py:8-93]()

## Adding a New RAG Technique

### Critical README Synchronization Requirement

When adding a new technique, `README.md` must be updated in **two locations** with **matching numbers** ([CONTRIBUTING.md:46-92]()):

1. **Numbered list section** (~lines 50-300): Techniques with Colab links
2. **Techniques table** (~lines 400-600): Comprehensive implementation matrix

**Failure to synchronize** creates inconsistency between the list and table, causing confusion for users navigating the repository.

### File Creation and Documentation Workflow

```mermaid
flowchart TD
    Start["New Technique Proposal"] --> DetermineNumber["Determine insertion position<br/>by complexity level"]
    
    DetermineNumber --> CreateNotebook["Create all_rag_techniques/technique_name.ipynb"]
    CreateNotebook --> NotebookContent["Implement notebook structure<br/>per CONTRIBUTING.md:94-125"]
    
    NotebookContent --> CreateDiagram["Design Mermaid diagram<br/>using graph TD syntax"]
    CreateDiagram --> MermaidLive["Paste into mermaid.live editor"]
    MermaidLive --> DownloadSVG["Download SVG from Actions tab"]
    DownloadSVG --> SaveImage["Save to images/technique_name.svg"]
    
    SaveImage --> ReferenceImage["Add to notebook:<br/>![Technique](../images/technique_name.svg)"]
    
    ReferenceImage --> CreateScript["Create runnable script:<br/>all_rag_techniques_runnable_scripts/technique_name.py"]
    
    CreateScript --> UpdateList["Update README.md numbered list"]
    UpdateList --> ListFormat["Format: ### N. [Name 🏷️](URL)"]
    ListFormat --> IncrementList["Increment all subsequent numbers"]
    
    IncrementList --> UpdateTable["Update README.md techniques table"]
    UpdateTable --> TableRow["Add row: | N | Category | Links | Description |"]
    TableRow --> IncrementTable["Increment all subsequent numbers"]
    
    IncrementTable --> VerifySync{"List number == Table number<br/>for all techniques?"}
    VerifySync -->|No| FixSync["Fix numbering mismatch"]
    FixSync --> VerifySync
    
    VerifySync -->|Yes| LocalTest["pytest tests/test_imports.py"]
    LocalTest --> SubmitPR["Create Pull Request"]
```

### README Update Specification

**List Entry Format** ([CONTRIBUTING.md:51-56]()):
```markdown
### [Number]. [Technique Name 🏷️](https://colab.research.google.com/github/NirDiamant/RAG_Techniques/blob/main/all_rag_techniques/file_name.ipynb)
```

**Table Entry Format** ([CONTRIBUTING.md:61-69]()):
```markdown
| [Number] | [Category] | [LangChain](link) / [LlamaIndex](link) / [Runnable Script](link) | [Description] |
```

**Categories**: Foundational 🌱, Query Enhancement 🔄, Context Enrichment 📝, Advanced Retrieval 🔍, Iterative 🔁, Graph-Based 🕸️, Self-Correcting ✅, Multi-Modal 🖼️, Evaluation 📊

### Insertion Example: Adding Technique Between #4 and #5

**Before Insertion** (`README.md`):
```markdown
### 4. [Existing Technique A](...)
### 5. [Existing Technique B](...)
```

**After Insertion**:
```markdown
### 4. [Existing Technique A](...)
### 5. [New Technique 🆕](https://colab.research.google.com/github/NirDiamant/RAG_Techniques/blob/main/all_rag_techniques/new_technique.ipynb)
### 6. [Existing Technique B](...)  # Incremented from 5
```

**Table Synchronization**:
```markdown
| 4 | Category A | [LangChain](...) / [LlamaIndex](...) | Description A |
| 5 | Category New | [LangChain](...) / [Runnable Script](...) | New technique desc |
| 6 | Category B | [LangChain](...) / [LlamaIndex](...) | Description B |
```

**Critical**: All techniques numbered 5 and above must be incremented in **both** the list and table ([CONTRIBUTING.md:72-74]()).

Sources: [CONTRIBUTING.md:41-92]()

## Notebook Structure Requirements

### Mandatory Notebook Sections

Notebooks must follow the structure defined in [CONTRIBUTING.md:94-125]():

| Section | Purpose | Implementation Notes |
|---------|---------|---------------------|
| 1. Title & Overview | Introduce technique | Clear title with emoji, 2-3 sentence overview |
| 2. Detailed Explanation | Technical depth | Motivation, key components, method details, benefits |
| 3. Visual Representation | Mermaid diagram | SVG from `images/` folder, referenced as `![](../images/name.svg)` |
| 4. Implementation | Working code | Step-by-step with comments, both LangChain and LlamaIndex when feasible |
| 5. Usage Example | Practical demonstration | Executable example with sample data |
| 6. Comparison | Benchmarking | Qualitative and quantitative comparison with Simple RAG |
| 7. Additional Considerations | Limitations & use cases | Discuss when technique is/isn't suitable |
| 8. References | Citations | Links to papers, repositories, documentation |

### Code Cell Organization Pattern

```mermaid
flowchart TD
    MarkdownTitle["Markdown Cell:<br/>## Section Title"] --> MarkdownDesc["Markdown Cell:<br/>Description of upcoming code"]
    
    MarkdownDesc --> CodeCell1["Code Cell:<br/>Implementation block"]
    CodeCell1 --> MarkdownExplain["Markdown Cell:<br/>Explanation of what code does"]
    
    MarkdownExplain --> CodeCell2["Code Cell:<br/>Usage example"]
    CodeCell2 --> MarkdownOutput["Markdown Cell:<br/>Interpret output"]
    
    MarkdownOutput --> ClearOutputs["Clear all cell outputs:<br/>nbformat.write() with cleared outputs"]
```

**Cell Output Requirements** ([CONTRIBUTING.md:134]()):
- All cell outputs must be cleared before committing
- Reduces file size and prevents confusion from outdated results
- Use Jupyter's "Cell > All Output > Clear" or `jupyter nbconvert --clear-output`

### Visualization Creation Pipeline

**Diagram Generation Process** ([CONTRIBUTING.md:102-115]()):

1. **Create Mermaid Code**: Use `graph TD` (top-down) syntax
   ```mermaid
   graph TD
       A["Component A"] --> B["Component B"]
       B --> C["Component C"]
   ```

2. **Render to SVG**:
   - Paste code into [mermaid.live](https://mermaid.live/)
   - Navigate to "Actions" tab
   - Download SVG file

3. **Store in Repository**:
   - Save to `images/` with descriptive name (e.g., `contextual_compression_flow.svg`)
   - Use lowercase with underscores for consistency

4. **Reference in Notebook**:
   ```markdown
   ![Technique Name Diagram](../images/technique_name_diagram.svg)
   ```

**Diagram Best Practices**:
- Show data flow from query to response
- Include key function calls or class names when relevant
- Keep complexity moderate (8-15 nodes optimal)
- Use descriptive labels in quotes to handle special characters

Sources: [CONTRIBUTING.md:94-125]()

## Code Quality Standards

### Mandatory Pre-Commit Checks

Before submitting a pull request, verify:

1. **Import Validation**: All imports execute successfully
   ```bash
   pytest tests/test_imports.py::test_notebook_imports
   pytest tests/test_imports.py::test_script_imports
   ```

2. **Cell Output Clearing**: No execution outputs remain in notebooks
   ```bash
   # Check if outputs exist
   jupyter nbconvert --to notebook --ClearOutputPreprocessor.enabled=True notebook.ipynb
   ```

3. **Markdown Cell Descriptions**: Each code cell preceded by explanatory markdown cell ([CONTRIBUTING.md:131]())

4. **Consistent Formatting**: Follow repository style conventions ([CONTRIBUTING.md:135-143]())

### Code Quality Checklist

| Quality Aspect | Requirement | Validation Method |
|----------------|-------------|-------------------|
| Import statements | All imports valid and in `requirements.txt` | `pytest tests/test_imports.py` |
| Code comments | Complex logic explained | Manual review |
| Variable naming | Descriptive, follows Python conventions | Manual review |
| Function documentation | Docstrings for complex functions | Manual review |
| Error handling | Appropriate try-except blocks | Manual review |
| Output clearing | No cell outputs in committed notebook | Check `.ipynb` file |
| Markdown descriptions | Each code cell has preceding markdown | Visual inspection |

### Optional LLM Code Review

[CONTRIBUTING.md:144]() suggests using language models to improve code readability. Example workflow:

1. Paste code into LLM (GPT-4, Claude, etc.)
2. Request: "Improve code formatting, add comments, suggest better variable names"
3. Review suggestions critically
4. Apply improvements that enhance clarity without changing logic

**Note**: LLM review is optional and does not replace human code review.

Sources: [CONTRIBUTING.md:127-144]()

## Testing Infrastructure Details

For comprehensive testing documentation, see [Testing Infrastructure](#11.1).

### pytest Fixture Architecture

The `tests/conftest.py` file defines reusable fixtures for testing ([tests/conftest.py:16-105]()):

| Fixture | Scope | Purpose | Usage |
|---------|-------|---------|-------|
| `notebook_paths` | function | Lists all notebooks in `all_rag_techniques/` with optional exclusions | `test_notebook_imports(notebook_paths)` |
| `script_paths` | function | Lists all scripts in `all_rag_techniques_runnable_scripts/` with optional exclusions | `test_script_imports(script_paths)` |
| `llm` | session | `ChatOpenAI` instance with gpt-4-turbo-preview | Future test usage |
| `embeddings` | session | `OpenAIEmbeddings` instance | Future test usage |
| `text_splitter` | session | `CharacterTextSplitter` with chunk_size=1000 | Future test usage |
| `sample_texts` | session | Sample text data for testing | Future test usage |
| `vector_store` | session | FAISS vector store with sample data | Future test usage |
| `retriever` | session | Retriever with k=2 | Future test usage |
| `basic_prompt` | session | `PromptTemplate` for basic RAG | Future test usage |

**Exclusion Mechanism** ([tests/conftest.py:16-51]()):
```bash
# Exclude specific files from testing
pytest tests/ --exclude="experimental_notebook.ipynb,broken_script.py"
```

The `--exclude` option is parsed by `pytest_addoption()` in [tests/conftest.py:16-19]() and used in fixture logic at [tests/conftest.py:22-35]() (notebooks) and [tests/conftest.py:38-51]() (scripts).

### Import Validation Logic

**Notebook Import Testing** ([tests/test_imports.py:8-40]()):
```python
def execute_imports_from_notebook(notebook_path) -> None:
    # Uses nbformat.read() to parse .ipynb
    # Extracts import statements via regex
    # Executes each import with exec()
    # Collects error messages for failed imports
```

**Script Import Testing** ([tests/test_imports.py:42-71]()):
```python
def execute_imports_from_script_files(script_path) -> None:
    # Reads .py file line by line
    # Matches import statements via regex
    # Executes imports and reports errors
```

**Import Pattern Regex** ([tests/test_imports.py:22]() and [tests/test_imports.py:56]()):
```python
import_pattern = re.compile(r'^\s*(import\s+[\w.]+|from\s+[\w.]+\s+import\s+(\([\w\s,\n()]+\)|[\w\s,]+))')
```

This pattern matches:
- Standard imports: `import module`
- From imports: `from module import something`
- Multi-line imports: `from module import (item1, item2)`

### Local Testing Commands

```bash
# Test all notebooks and scripts
pytest tests/test_imports.py -v

# Test only notebooks
pytest tests/test_imports.py::test_notebook_imports -v

# Test only scripts
pytest tests/test_imports.py::test_script_imports -v

# Exclude specific files
pytest tests/ --exclude="file1.ipynb,file2.py" -v
```

Sources: [tests/conftest.py:1-105](), [tests/test_imports.py:1-93]()

## Documentation Standards

### Technical Documentation Requirements

Documentation contributions must adhere to these principles:

| Principle | Implementation | Example |
|-----------|----------------|---------|
| Precision | Use specific technical terms, avoid ambiguity | "Uses FAISS.from_documents()" not "creates a database" |
| Examples | Include executable code snippets | Show actual function calls with parameters |
| Limitations | Document when technique is inappropriate | "Not suitable for queries requiring cross-document reasoning" |
| Consistency | Match existing notebook structure | Follow [CONTRIBUTING.md:94-125]() section order |
| Citations | Link to papers, repos, or official docs | Include DOI or GitHub URL in References section |

### Markdown Formatting Standards

**Code References**:
- Inline code: Use backticks for function names, variables, file names: `ChatOpenAI`, `requirements.txt`
- Code blocks: Use triple backticks with language identifier:
  ````markdown
  ```python
  from langchain_openai import ChatOpenAI
  ```
  ````

**Links**:
- External: `[Link Text](https://example.com)`
- Internal (relative): `![Diagram](../images/diagram.svg)`
- Colab: `[Technique](https://colab.research.google.com/github/NirDiamant/RAG_Techniques/blob/main/all_rag_techniques/file.ipynb)`

**Headers**:
- Main sections: `## Section Title`
- Subsections: `### Subsection Title`
- No need for `#` (reserved for notebook title)

### Documentation Update Process

For documentation-only changes (no code modifications):

1. Fork repository
2. Edit markdown cells in notebooks or `README.md`
3. Verify links and formatting
4. Commit with descriptive message: `docs: improve explanation of technique X`
5. Create pull request (no tests will run if `requirements.txt` unchanged)

**Note**: Documentation PRs typically merge faster than code PRs since they don't require extensive testing.

Sources: [CONTRIBUTING.md:146-149]()

## Final Checklist For Contributors

Before submitting your contribution, ensure:

1. ✅ Your code works as expected and passes all tests
2. ✅ You've followed the notebook structure guidelines
3. ✅ You've included appropriate visualizations
4. ✅ You've updated the README.md if adding a new technique
5. ✅ Your code meets the quality standards
6. ✅ You've cleared unnecessary notebook outputs
7. ✅ Your contribution includes appropriate documentation

Remember, no contribution is too small - every improvement helps make the RAG Techniques repository a better resource for the community.

Sources: [CONTRIBUTING.md:3-4](), [CONTRIBUTING.md:152-156]()