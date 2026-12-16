<!-- source: DeepWiki mcp.deepwiki.com · repo NirDiamant/RAG_Techniques · page 4 Context Enrichment Techniques · fetched 2026-11-19 -->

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

