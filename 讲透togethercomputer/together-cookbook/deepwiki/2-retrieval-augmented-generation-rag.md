<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/together-cookbook · page 2 Retrieval-Augmented Generation (RAG) · fetched 2026-12-02 -->

# Retrieval-Augmented Generation (RAG)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [Open_Contextual_RAG.ipynb](Open_Contextual_RAG.ipynb)
- [RAG_with_Reasoning_Models.ipynb](RAG_with_Reasoning_Models.ipynb)
- [README.md](README.md)
- [Text_RAG.ipynb](Text_RAG.ipynb)
- [contextual_rag_on_union/Contextual_RAG_on_Union.ipynb](contextual_rag_on_union/Contextual_RAG_on_Union.ipynb)
- [contextual_rag_on_union/fastapi_app.py](contextual_rag_on_union/fastapi_app.py)
- [contextual_rag_on_union/gradio_app.py](contextual_rag_on_union/gradio_app.py)
- [images/Union_serving.png](images/Union_serving.png)
- [images/cRAG.png](images/cRAG.png)
- [images/cRAG_indexing.png](images/cRAG_indexing.png)
- [images/cRAG_querytime.png](images/cRAG_querytime.png)
- [images/simple_RAG.png](images/simple_RAG.png)
- [images/text_RAG.png](images/text_RAG.png)
- [images/together-color.jpg](images/together-color.jpg)
- [images/together.gif](images/together.gif)

</details>



Retrieval-Augmented Generation (RAG) is a technique that enhances Large Language Models (LLMs) by retrieving relevant information from external knowledge sources before generating responses. This page covers the RAG implementations available in the Together Cookbook, explaining the core concepts, architecture, and comparing the different RAG approaches.

For information about fine-tuning models, see [Fine-tuning](#3). For implementing agent workflows, see [Agent Workflows](#4).

## What is RAG?

RAG combines the strengths of retrieval-based and generation-based approaches to create more accurate, grounded responses. Instead of relying solely on a model's parametric knowledge (information learned during training), RAG systems retrieve relevant information from a knowledge base and augment the prompt with this context before generating a response.

```mermaid
flowchart LR
    subgraph "Basic RAG Pipeline"
        A["Document Collection"] --> B["Processing & Chunking"]
        B --> C["Embedding Generation"]
        C --> D["Vector Storage"]
        
        Q["User Query"] --> R["Query Processing"]
        R --> S["Retrieval"]
        D --> S
        S --> T["Context Augmentation"]
        T --> U["Response Generation"]
    end
    
    classDef primary fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class A,B,C,D,Q,R,S,T,U primary;
```

Sources: [Open_Contextual_RAG.ipynb:20-41](), [Text_RAG.ipynb:14-43]()

## RAG Implementations in the Cookbook

The Together Cookbook includes several RAG implementations, each with different features and capabilities:

| Implementation | Description | Key Features |
|----------------|-------------|--------------|
| Standard RAG | Basic RAG implementation using reasoning models | Source citations, reasoning capabilities |
| Contextual RAG | Enhanced RAG with context for each chunk | Context generation, deployed on Union platform |
| Open Contextual RAG | Open source implementation of Contextual RAG | Hybrid search, reranking, RRF fusion |
| Text RAG | Simpler text-based RAG system | Basic semantic search |

Sources: [README.md:44-48]()

### Core Components of RAG Systems

```mermaid
flowchart TD
    subgraph "RAG System Components"
        direction TB
        DocProc["Document Processing"]
        Chunking["Chunking Strategies"]
        Embedding["Embedding Generation"]
        VectorDB["Vector Storage"]
        IndexGen["Index Generation"]
        QueryProc["Query Processing"]
        Retrieval["Retrieval Mechanisms"]
        Rerank["Reranking"]
        Context["Context Assembly"]
        Response["Response Generation"]
        
        DocProc --> Chunking
        Chunking --> Embedding
        Embedding --> VectorDB
        Embedding --> IndexGen
        
        QueryProc --> Retrieval
        VectorDB --> Retrieval
        IndexGen --> Retrieval
        Retrieval --> Rerank
        Rerank --> Context
        Context --> Response
    end
    
    classDef primary fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class DocProc,Chunking,Embedding,VectorDB,IndexGen,QueryProc,Retrieval,Rerank,Context,Response primary;
```

Sources: [contextual_rag_on_union/Contextual_RAG_on_Union.ipynb:20-35](), [Open_Contextual_RAG.ipynb:50-66]()

## Standard RAG with Reasoning Models

The Standard RAG implementation uses reasoning models to answer questions with source citations. This approach particularly shines in its ability to provide justifications for answers and indicate when it doesn't have sufficient relevant information.

```mermaid
flowchart LR
    Documents["Document Collection"] --> Chunking["create_chunks()"]
    Chunking --> Embeddings["generate_embeddings()"]
    Embeddings --> VectorStore["vector_retrieval()"]
    
    Query["User Query"] --> VectorStore
    VectorStore --> FormattedChunks["formatted_chunks"]
    FormattedChunks --> ResponseGen["DeepSeek-R1 Model"]
    ResponseGen --> Answer["Answer with Sources"]
    
    classDef primary fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class Documents,Chunking,Embeddings,VectorStore,Query,FormattedChunks,ResponseGen,Answer primary;
```

Key features:
- Uses `DeepSeek-R1` reasoning model to generate responses with source citations
- Provides thinking tokens that explain the reasoning process
- Handles scenarios where no relevant context is found

Sources: [RAG_with_Reasoning_Models.ipynb:20-36](), [RAG_with_Reasoning_Models.ipynb:477-546]()

## Contextual RAG

Contextual RAG enhances traditional RAG by adding explanatory context to each chunk. This approach uses an LLM to generate context snippets that explain what each chunk represents within the overall document, improving retrieval quality and response accuracy.

### Open Contextual RAG Implementation

```mermaid
flowchart TD
    subgraph "Data Ingestion Phase"
        A["Document Collection"] --> B["create_chunks()"]
        B --> C["generate_context()"]
        C --> D["Vector Embedding"]
        C --> E["BM25 Keyword Index"]
    end
    
    subgraph "Query Phase"
        Q["User Query"] --> R1["Vector Retrieval"]
        Q --> R2["BM25 Retrieval"]
        D --> R1
        E --> R2
        R1 --> F["Reciprocal Rank Fusion"]
        R2 --> F
        F --> H["rerank()"]
        H --> I["Final LLM Generation"]
    end
    
    classDef primary fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class A,B,C,D,E,Q,R1,R2,F,H,I primary;
```

Key features:
- Enhances chunks with LLM-generated context explaining the chunk's meaning in relation to the full document
- Implements hybrid search using both sparse (keyword) and dense (semantic) embeddings
- Uses Reciprocal Rank Fusion (RRF) algorithm to combine results from different retrieval methods
- Employs reranking to improve retrieval quality

Implementation details:
- Uses `generate_context()` with the `CONTEXTUAL_RAG_PROMPT` template to create context for each chunk
- Embeds chunks using `BAAI/bge-large-en-v1.5` embedding model
- Implements hybrid search with vector embeddings and BM25 keyword search
- Uses `Salesforce/Llama-Rank-V1` for reranking

Sources: [Open_Contextual_RAG.ipynb:20-41](), [Open_Contextual_RAG.ipynb:342-356](), [Open_Contextual_RAG.ipynb:365-375]()

### Contextual RAG on Union

The Contextual RAG on Union implementation provides a production-grade deployment of the Contextual RAG approach using Union for orchestration.

```mermaid
flowchart TD
    subgraph "Union Workflow"
        ParsePage["parse_main_page()"] --> Scrape["scrape_pg_essays()"]
        Scrape --> CreateChunks["create_chunks()"]
        CreateChunks --> GenContext["generate_context()"]
        GenContext --> CreateVectorIndex["create_vector_index()"]
        CreateVectorIndex --> CreateBM25["create_bm25s_index()"]
        
        API["FastAPI Server"]
        UI["Gradio UI"]
        
        CreateBM25 --> API
        API --> UI
    end
    
    subgraph "Query Processing"
        UserQuery["User Query"] --> VectorRetrieval["vector_retrieval()"]
        UserQuery --> BM25Retrieval["bm25_retrieval()"]
        VectorRetrieval --> RRF["reciprocal_rank_fusion()"]
        BM25Retrieval --> RRF
        RRF --> Rerank["rerank()"]
        Rerank --> Generate["generate_final_response()"]
    end
    
    classDef primary fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class ParsePage,Scrape,CreateChunks,GenContext,CreateVectorIndex,CreateBM25,API,UI,UserQuery,VectorRetrieval,BM25Retrieval,RRF,Rerank,Generate primary;
```

Union-specific features:
- Uses Union actors for efficient task execution
- Implements proper caching to avoid redundant computations
- Provides map tasks for parallel processing
- Offers scheduled workflows for regular updates
- Deploys both FastAPI backend and Gradio frontend

Technical components:
- `ActorEnvironment` for shared execution environment
- `UnionRemote` for workflow orchestration
- `BM25Index` and `ContextualChunksJSON` as artifacts
- `MilvusClient` for vector database operations

Sources: [contextual_rag_on_union/Contextual_RAG_on_Union.ipynb:79-123](), [contextual_rag_on_union/Contextual_RAG_on_Union.ipynb:304-373](), [contextual_rag_on_union/fastapi_app.py:24-145]()

## Text RAG

Text RAG represents a simpler implementation focused on semantic search over documents. It demonstrates the basic RAG workflow without the additional context generation or hybrid search features.

```mermaid
flowchart LR
    subgraph "Text RAG Pipeline"
        Documents["Movie Dataset"] --> Embedding["generate_embeddings()"]
        Embedding --> VectorDB["Vector Database"]
        
        Query["User Query"] --> QueryEmbed["Query Embedding"]
        QueryEmbed --> Retrieval["Retrieve Similar Documents"]
        VectorDB --> Retrieval
        Retrieval --> Prompt["Augmented Prompt"]
        Prompt --> LLM["LLM Generation"]
    end
    
    classDef primary fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class Documents,Embedding,VectorDB,Query,QueryEmbed,Retrieval,Prompt,LLM primary;
```

Key features:
- Straightforward implementation for semantic search
- Uses cosine similarity for retrieval
- Simple but effective for many use cases

Sources: [Text_RAG.ipynb:14-43]()

## Implementation Details

### Document Processing and Chunking

Document processing and chunking are the first steps in any RAG pipeline. They involve breaking down large documents into manageable chunks that can be embedded and retrieved efficiently.

```python
def create_chunks(document, chunk_size=300, overlap=50):
    return [document[i : i + chunk_size] for i in range(0, len(document), chunk_size - overlap)]
```

Key chunking considerations:
- **Chunk size**: Balancing context completeness with retrieval granularity
- **Overlap**: Ensuring semantic continuity between chunks
- **Document structure**: Considering natural boundaries (paragraphs, sections)

Sources: [Open_Contextual_RAG.ipynb:238-241](), [RAG_with_Reasoning_Models.ipynb:173-177]()

### Context Generation

A distinctive feature of Contextual RAG is the generation of explanatory context for each chunk. This is done using an LLM to understand what each chunk represents within the overall document.

The core prompt template:

```python
CONTEXTUAL_RAG_PROMPT = """
Given the document below, we want to explain what the chunk captures in the document.

{WHOLE_DOCUMENT}

Here is the chunk we want to explain:

{CHUNK_CONTENT}

Answer ONLY with a succinct explanation of the meaning of the chunk in the context of the whole document above.
"""
```

Sources: [Open_Contextual_RAG.ipynb:342-356](), [contextual_rag_on_union/Contextual_RAG_on_Union.ipynb:250-259]()

### Embedding Generation

Embedding generation converts text chunks into vector representations that can be efficiently searched for semantic similarity.

```python
def generate_embeddings(input_texts, model_api_string):
    outputs = client.embeddings.create(
        input=input_texts,
        model=model_api_string,
    )
    return outputs
```

Popular embedding models used:
- `BAAI/bge-large-en-v1.5` - High-quality general-purpose embedding model

Sources: [RAG_with_Reasoning_Models.ipynb:248-262](), [contextual_rag_on_union/fastapi_app.py:24-29]()

### Retrieval Mechanisms

The cookbook implements several retrieval approaches:

1. **Vector Retrieval**: Semantic search using embeddings and cosine similarity
2. **BM25 Retrieval**: Keyword-based search using the BM25 algorithm
3. **Hybrid Retrieval**: Combining vector and keyword search results

For hybrid retrieval, the Reciprocal Rank Fusion (RRF) algorithm is used to combine results:

```python
def reciprocal_rank_fusion(*list_of_list_ranks_system, K=60):
    # Dictionary to store RRF mapping
    rrf_map = defaultdict(float)

    # Calculate RRF score for each result in each list
    for rank_list in list_of_list_ranks_system:
        for rank, item in enumerate(rank_list, 1):
            rrf_map[item] += 1 / (rank + K)

    # Sort items based on their RRF scores in descending order
    sorted_items = sorted(rrf_map.items(), key=lambda x: x[1], reverse=True)

    return [item for item, _ in sorted_items]
```

Sources: [contextual_rag_on_union/fastapi_app.py:90-103](), [Open_Contextual_RAG.ipynb:731-762]()

### Reranking

Reranking improves retrieval quality by applying a more sophisticated model to re-score the initial set of retrieved documents:

```python
def rerank(query: str, hybrid_top_k_docs: list[str]) -> str:
    response = client.rerank.create(
        model=RERANKER_MODEL,
        query=query,
        documents=hybrid_top_k_docs,
        top_n=3,  # we only want the top 3 results but this can be a lot higher
    )

    retrieved_chunks = ""
    for result in response.results:
        retrieved_chunks += hybrid_top_k_docs[result.index] + "\n\n"

    return retrieved_chunks
```

Common reranker models:
- `Salesforce/Llama-Rank-V1`

Sources: [contextual_rag_on_union/fastapi_app.py:106-118]()

### Response Generation

The final step in the RAG pipeline is generating a response based on the retrieved context:

```python
def generate_final_response(
    query: str, retrieved_chunks: str, history: Optional[list[dict[str, str]]] = None
) -> Generator[str, None, None]:
    if history:
        history[-1][
            "content"
        ] = f"Answer the question: {query}. Here is relevant information: {retrieved_chunks}"

    response = client.chat.completions.create(
        messages=history
        or [
            {
                "role": "user",
                "content": f"Answer the question: {query}. Here is relevant information: {retrieved_chunks}",
            }
        ],
        model=FINAL_RESPONSE_MODEL,
        stream=True,
    )

    for chunk in response:
        content = chunk.choices[0].delta.content
        if content:
            yield content
```

Sources: [contextual_rag_on_union/fastapi_app.py:121-144]()

## Deployment Options

### Local Deployment

All RAG implementations in the cookbook can be run locally using the provided Jupyter notebooks. The general steps for local deployment are:

1. Install required dependencies
2. Set up your Together API key
3. Prepare your document collection
4. Run the chunking and embedding pipeline
5. Set up the retrieval and generation components
6. Query the system

Sources: [Open_Contextual_RAG.ipynb:144-148](), [RAG_with_Reasoning_Models.ipynb:57-58]()

### Production Deployment with Union

For production deployment, the cookbook provides a comprehensive example using Union for orchestration:

```mermaid
flowchart TD
    subgraph "Union Deployment Architecture"
        WF["build_indices_wf()"] --> |"Returns"| Artifacts["BM25Index, ContextualChunksJSON"]
        
        Artifacts --> FastAPI["FastAPI App"]
        FastAPI --> |"Exposes"| Endpoint["REST Endpoint"]
        
        Endpoint --> GradioApp["Gradio UI App"]
        
        User["End User"] --> GradioApp
        
        Schedule["LaunchPlan with CronSchedule"] --> |"Triggers"| WF
    end
    
    classDef primary fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class WF,Artifacts,FastAPI,Endpoint,GradioApp,User,Schedule primary;
```

Key Union components:
- `ActorEnvironment`: Container environment for tasks
- `workflow`: Workflow definition decorator
- `map_task`: Parallel task execution
- `UnionRemote`: Remote workflow execution
- `LaunchPlan`: Scheduled execution
- `App`: Application deployment

Sources: [contextual_rag_on_union/Contextual_RAG_on_Union.ipynb:79-112](), [contextual_rag_on_union/Contextual_RAG_on_Union.ipynb:458-481](), [contextual_rag_on_union/Contextual_RAG_on_Union.ipynb:662-780]()

## Best Practices and Considerations

### Chunking Strategies

- **Size**: Smaller chunks improve retrieval granularity but may lose context; larger chunks preserve context but reduce retrieval precision
- **Overlap**: Include overlap between chunks to maintain continuity
- **Semantic boundaries**: Consider natural document breakpoints

### Hybrid Search

Combining multiple search methods can improve retrieval quality:
- Vector search for semantic understanding
- Keyword search for exact matches
- Using Reciprocal Rank Fusion to combine results

### Context Enhancement

- Adding LLM-generated context to chunks can significantly improve retrieval quality
- Consider trade-offs between context generation cost and improved performance
- Cache generated context to improve efficiency

### Model Selection

- Embedding models: Choose models with good semantic understanding
- Rerankers: Use specialized models for improved ranking
- Generation models: Balance quality and speed based on use case

Sources: [Open_Contextual_RAG.ipynb:20-41](), [contextual_rag_on_union/Contextual_RAG_on_Union.ipynb:47-54]()

## Conclusion

Retrieval-Augmented Generation represents a powerful approach for enhancing LLM responses with external knowledge. The Together Cookbook provides several implementations that showcase different RAG techniques, from simple text-based approaches to sophisticated contextual systems with hybrid retrieval and production deployment capabilities.

By combining these approaches and adapting them to specific use cases, developers can create RAG systems that deliver accurate, context-aware, and well-grounded responses across a wide range of applications.

---

