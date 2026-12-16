<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/together-cookbook · page 5 Search and Embeddings · fetched 2026-12-02 -->

# Search and Embeddings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Embedding_Visualization.ipynb](Embedding_Visualization.ipynb)
- [Search_with_Reranking.ipynb](Search_with_Reranking.ipynb)
- [Semantic_Search.ipynb](Semantic_Search.ipynb)
- [images/UMAP.png](images/UMAP.png)
- [images/reranking.png](images/reranking.png)
- [images/semantic_search.png](images/semantic_search.png)

</details>



This page provides an overview of the search and embedding capabilities available in the Together Cookbook. It covers semantic search functionality, search result enhancement through reranking, and techniques for visualizing embeddings. These components form a foundation for building search features and understanding semantic relationships in text data.

For information about Retrieval-Augmented Generation (RAG), see [Retrieval-Augmented Generation (RAG)](#2).

## Architecture Overview

The search and embedding systems in the Together Cookbook leverage pre-trained embedding models accessed through the Together AI API to convert text into vector representations. These vectors enable semantic understanding and comparison of text content.

```mermaid
flowchart TD
    subgraph "Search and Embedding Architecture"
        A["User Query"] --> B["Embedding Generation"]
        D["Document Corpus"] --> E["Document Embedding"]
        B --> F["Vector Comparison"]
        E --> F
        F --> G["Initial Results"]
        G --> H["Optional Reranking"]
        H --> I["Final Results"]
        
        subgraph "Visualization Path"
            E --> J["Dimensionality Reduction"]
            J --> K["UMAP Visualization"]
        end
    end
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [Search_with_Reranking.ipynb:18-29](), [Semantic_Search.ipynb:14-25](), [Embedding_Visualization.ipynb:14-21]()

## Core Concepts

### Embeddings

Embeddings are dense vector representations of text that capture semantic meaning. The Together Cookbook uses embeddings to:

1. Convert text data into vector form for efficient comparison
2. Enable semantic similarity calculations between texts
3. Support visualization of semantic relationships

By default, the cookbook uses the `BAAI/bge-base-en-v1.5` embedding model, which generates 768-dimensional vectors.

```mermaid
flowchart LR
    A["Text Input"] --> B["Together Embedding API"]
    B -- "generate_embeddings()" --> C["768-dimensional Vector"]
    C --> D["Vector Operations<br/>(Search, Compare, Visualize)"]
```

Sources: [Semantic_Search.ipynb:182-199](), [Search_with_Reranking.ipynb:204-223](), [Embedding_Visualization.ipynb:269-289]()

### Embedding Generation

The cookbook provides a utility function for generating embeddings using the Together AI API:

```python
def generate_embeddings(input_texts: List[str], model_api_string: str) -> List[List[float]]:
    """Generate embeddings from Together python library."""
    together_client = together.Together(api_key = TOGETHER_API_KEY)
    outputs = together_client.embeddings.create(
        input=input_texts,
        model=model_api_string,
    )
    return [x.embedding for x in outputs.data]
```

This function is used consistently across the cookbook's search and embedding examples.

Sources: [Semantic_Search.ipynb:182-199](), [Search_with_Reranking.ipynb:204-223](), [Embedding_Visualization.ipynb:269-289]()

## Semantic Search

Semantic search goes beyond keyword matching by understanding the meaning and context of search queries. The cookbook implements semantic search in the following steps:

1. **Embed documents**: Convert the document corpus into vector representations
2. **Embed query**: Convert the user query into the same vector space
3. **Calculate similarity**: Compute cosine similarity between the query vector and all document vectors
4. **Rank results**: Sort documents by similarity score

```mermaid
sequenceDiagram
    participant User
    participant App
    participant EmbeddingAPI as "Together Embedding API"
    participant Processor as "Similarity Processor"
    
    Note over User,Processor: Document Preparation (One-time)
    App->>EmbeddingAPI: generate_embeddings(documents)
    EmbeddingAPI-->>App: document_embeddings
    
    Note over User,Processor: Search Process
    User->>App: query
    App->>EmbeddingAPI: generate_embeddings(query)
    EmbeddingAPI-->>App: query_embedding
    App->>Processor: calculate_similarity(query_embedding, document_embeddings)
    Processor-->>App: ranked_results
    App-->>User: search results
```

The key function for calculating similarity is:

```python
similarity_scores = cosine_similarity([query_embedding], embeddings)
```

This function computes the cosine similarity between the query vector and all document vectors, resulting in similarity scores that can be used to rank documents.

Sources: [Semantic_Search.ipynb:190-275](), [Semantic_Search.ipynb:310-365]()

## Search with Reranking

While semantic search provides good initial results, reranking can significantly improve result quality. Reranking works by:

1. Using semantic search to identify candidate documents (typically 15-25)
2. Applying a specialized reranker model to reassess these candidates
3. Reordering candidates based on the reranker's assessment

The cookbook uses the Salesforce Llama Rank reranker model for this purpose.

```mermaid
flowchart TD
    A["User Query"] --> B["Initial Search<br/>via Embeddings"]
    B --> C["Candidate Pool<br/>(Top 15-25 Results)"]
    C --> D["Reranker Model<br/>(Llama-Rank-V1)"]
    D --> E["Reordered Results"]
    
    subgraph "Reranking Detail"
        F["Query + Document Pairs"] --> G["Pairwise Assessment"]
        G --> H["Relevance Scores"]
        H --> I["Reordered List"]
    end
    
    C -.-> F
    I -.-> E
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Implementation example:

```python
response = client.rerank.create(
  model="Salesforce/Llama-Rank-V1",
  query=query,
  documents=top_25_sorted_titles,
  top_n=5 # return only top 5 results
)
```

The reranking process is effective at improving precision by:
- Demoting irrelevant results that may have high embedding similarity
- Promoting truly relevant documents by examining query-document pairs in detail

Sources: [Search_with_Reranking.ipynb:18-29](), [Search_with_Reranking.ipynb:489-566]()

### Comparison: Before and After Reranking

For example, when searching for "super hero mystery action movie about bats", standard semantic search returns these top results:

| Rank | Movie Title (Before Reranking) |
|------|--------------------------------|
| 1    | The Dark Knight               |
| 2    | Watchmen                      |
| 3    | Predator                      |
| 4    | Despicable Me 2               |
| 5    | Night at the Museum: Secret of the Tomb |

After reranking, the results become:

| Rank | Movie Title (After Reranking) |
|------|-------------------------------|
| 1    | Batman Returns               |
| 2    | Batman Begins                |
| 3    | Batman & Robin               |
| 4    | Batman v Superman: Dawn of Justice |
| 5    | Super 8                      |

The reranker successfully identifies and prioritizes Batman-related movies that more closely match the query's intent.

Sources: [Search_with_Reranking.ipynb:567-573]()

## Embedding Visualization

Visualizing embeddings helps understand the semantic relationships between data points. The cookbook uses UMAP (Uniform Manifold Approximation and Projection) to reduce 768-dimensional embeddings to 2 dimensions for visualization.

```mermaid
flowchart TD
    A["Document Collection"] --> B["Embedding Generation<br/>(768 dimensions)"]
    B --> C["Dimensionality Reduction<br/>(UMAP)"]
    C --> D["2D Visualization"]
    E["Metadata (e.g., genres)"] --> F["Color Coding"]
    F --> D
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

The process involves:
1. Generating embeddings for a dataset
2. Applying UMAP to reduce dimensions while preserving local relationships
3. Plotting the resulting 2D points
4. Color-coding points based on metadata (e.g., movie genres)

This visualization helps identify clusters of semantically similar items and analyze how well the embedding model captures relevant relationships.

Sources: [Embedding_Visualization.ipynb:14-21](), [Embedding_Visualization.ipynb:427-430]()

## Integration Points

The search and embedding components integrate with other parts of the Together Cookbook:

```mermaid
flowchart TD
    subgraph "Search & Embedding Components"
        A["Semantic Search"] 
        B["Reranking"]
        C["Embedding Visualization"]
    end
    
    subgraph "Together AI Platform"
        D["Embedding API"]
        E["Reranker API"]
        F["LLM API"]
    end
    
    subgraph "Related Cookbook Sections"
        G["RAG Systems"]
        H["Agent Workflows"]
        I["Applications"]
    end
    
    A --> D
    B --> E
    A --> G
    A --> H
    B --> G
    C -.-> I
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [Search_with_Reranking.ipynb:18-29](), [Semantic_Search.ipynb:14-25](), [Embedding_Visualization.ipynb:14-21]()

## Implementation Details

### Creating a Semantic Search Pipeline

The basic semantic search pipeline consists of:

1. **Data preparation**: Concatenating relevant document fields (title, description, etc.)
2. **Embedding generation**: Creating vector representations for documents and queries
3. **Similarity computation**: Using cosine similarity to compare vectors
4. **Results ranking**: Sorting by similarity score

```python
# Generate embeddings for documents and query
embeddings = generate_embeddings(document_texts, 'BAAI/bge-base-en-v1.5')
query_embedding = generate_embeddings([query], 'BAAI/bge-base-en-v1.5')[0]

# Calculate similarity and get indices of most similar documents
similarity_scores = cosine_similarity([query_embedding], embeddings)
indices = np.argsort(-similarity_scores)[0]  # Sort in descending order

# Get top results
top_results = [documents[index] for index in indices[:10]]
```

Sources: [Semantic_Search.ipynb:226-239](), [Semantic_Search.ipynb:310-365]()

### Implementing Reranking

To enhance search results with reranking:

1. Perform semantic search to get an initial set of candidates
2. Pass the candidates to the reranker with the original query
3. Sort the results based on the returned relevance scores

```python
from together import Together

client = Together(api_key=TOGETHER_API_KEY)

# After performing semantic search to get top_k_results
response = client.rerank.create(
  model="Salesforce/Llama-Rank-V1",
  query=query,
  documents=top_k_results,
  top_n=5  # Number of results to return
)

# Process reranked results
for result in response.results:
    print(f"Document: {top_k_results[result.index]}")
    print(f"Relevance Score: {result.relevance_score}")
```

Sources: [Search_with_Reranking.ipynb:542-559]()

### Creating Embedding Visualizations

The process for visualizing embeddings involves:

1. Generate embeddings for the dataset
2. Convert embeddings to a NumPy array
3. Apply UMAP for dimensionality reduction
4. Plot the results using appropriate coloring and labeling

```python
# Generate embeddings
embeddings = generate_embeddings(texts, 'BAAI/bge-base-en-v1.5')
embeddings_np = np.array(embeddings)

# Apply UMAP
import umap
reducer = umap.UMAP()
embedding_2d = reducer.fit_transform(embeddings_np)

# Plot results
# (visualization code would follow)
```

Sources: [Embedding_Visualization.ipynb:345-346](), [Embedding_Visualization.ipynb:373-376](), [Embedding_Visualization.ipynb:434-450]()

## Further Resources

For more detailed implementations of each concept, refer to:

- **Semantic Search**: [Semantic Search](#5.1)
- **Search with Reranking**: [Search with Reranking](#5.2)
- **Embedding Visualization**: [Embedding Visualization](#5.3)

For applications that use these techniques, see:
- **RAG Systems**: [Retrieval-Augmented Generation (RAG)](#2)
- **Applications and Use Cases**: [Applications and Use Cases](#6)

---

