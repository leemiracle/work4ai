<!-- source: DeepWiki mcp.deepwiki.com · repo NirDiamant/RAG_Techniques · page 5 Advanced Retrieval Methods · fetched 2026-11-19 -->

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

