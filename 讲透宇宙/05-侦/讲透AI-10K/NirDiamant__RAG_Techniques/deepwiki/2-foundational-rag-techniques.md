<!-- source: DeepWiki mcp.deepwiki.com · repo NirDiamant/RAG_Techniques · page 2 Foundational RAG Techniques · fetched 2026-11-19 -->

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

