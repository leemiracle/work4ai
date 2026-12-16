# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [RAG_with_Reasoning_Models.ipynb](RAG_with_Reasoning_Models.ipynb)
- [README.md](README.md)
- [images/together-color.jpg](images/together-color.jpg)
- [images/together.gif](images/together.gif)

</details>



The Together Cookbook is a comprehensive collection of code examples and guides designed to help developers build applications with open-source models using the Together AI platform. This page provides an introduction to the cookbook repository structure, its purpose, and how to use the provided examples effectively.

The cookbook serves as a practical reference for implementing common AI workflows and techniques, with each example designed to be modular and adaptable for integration into your own projects.

Sources: [README.md:11-13]()

## Repository Structure and Organization

The Together Cookbook is organized into several main categories of examples, each focusing on a different aspect of working with large language models and AI systems:

```mermaid
graph TD
    A["Together Cookbook Repository"] --> B["RAG Systems"]
    A --> C["Fine-tuning"]
    A --> D["Agent Workflows"]
    A --> E["Search & Embeddings"]
    A --> F["Applications"]

    B --> B1["Basic RAG with Reasoning Models"]
    B --> B2["Contextual RAG"]
    B --> B3["Open Contextual RAG"]
    B --> B4["Text RAG"]

    C --> C1["Standard Fine-tuning"]
    C --> C2["Continual Fine-tuning"]
    C --> C3["DPO Fine-tuning"]
    C --> C4["Long Context Fine-tuning"]
    C --> C5["LoRA Fine-tuning"]
    C --> C6["Multiturn Conversation Fine-tuning"]

    D --> D1["Serial Chain Agent"]
    D --> D2["Parallel Agent"]
    D --> D3["Conditional Router Agent"]
    D --> D4["Parallel Subtask Agent"]
    D --> D5["Looping Agent"]
    D --> D6["Open Deep Research"]
    D --> D7["DSPy Agents"]

    E --> E1["Semantic Search"]
    E --> E2["Search with Reranking"]
    E --> E3["Embedding Visualization"]
    E --> E4["Multimodal Search"]

    F --> F1["PDF to Podcast"]
    F --> F2["Text Extraction from Images"]
    F --> F3["Knowledge Graph Generation"]
    F --> F4["Summarization Evaluation"]
    F --> F5["Thinking-Augmented Generation"]
    F --> F6["Flux LoRA Inference"]

    classDef default fill:white,stroke:#333,stroke-width:1px;
```

### Repository Content Details

Each category in the cookbook contains practical examples implemented as Jupyter notebooks that demonstrate specific techniques:

- **RAG Systems**: Implements various approaches to retrieval-augmented generation, from basic implementations to advanced contextual techniques.
- **Fine-tuning**: Demonstrates different methods for customizing foundation models for specific tasks.
- **Agent Workflows**: Shows patterns for orchestrating LLMs to solve complex, multi-step problems.
- **Search & Embeddings**: Covers semantic search techniques and embedding visualization.
- **Applications**: Provides end-to-end examples of practical AI applications.

Sources: [README.md:26-60]()

## Prerequisites and Getting Started

To make the most of the Together Cookbook examples, you need:

1. A **Together AI API key** (sign up at [api.together.ai/signin](https://api.together.ai/signin))
2. Familiarity with **Python** or **JavaScript** (though concepts can be adapted to other languages)

```mermaid
flowchart LR
    A["Get Together AI API Key"] --> B["Install Required Libraries"]
    B --> C["Explore Cookbook Examples"]
    C --> D["Copy & Adapt Code to Your Project"]
    
    subgraph "Environment Setup"
        B1["pip install together"]
        B2["pip install other dependencies"]
    end
    
    B --> B1
    B --> B2
    
    classDef default fill:white,stroke:#333,stroke-width:1px;
```

Most examples are provided as Jupyter notebooks and can be run directly in Google Colab or in your local environment after installing the required dependencies.

Sources: [README.md:19-24](), [RAG_with_Reasoning_Models.ipynb:57-58]()

## Integration with Together AI Platform

The Together Cookbook examples demonstrate how to integrate with the Together AI platform, which provides access to a variety of open-source models. The integration typically follows this pattern:

```mermaid
sequenceDiagram
    participant D as "Developer Code"
    participant TC as "Together Client"
    participant TA as "Together API"
    participant M as "LLM/Embedding Models"
    
    D->>TC: "Initialize client with API key"
    TC->>TA: "Authenticate"
    D->>TC: "Request completion/embedding"
    TC->>TA: "Send API request"
    TA->>M: "Process with appropriate model"
    M->>TA: "Return results"
    TA->>TC: "Return response"
    TC->>D: "Process and utilize results"
    
    Note over D,M: "Examples show this workflow for different use cases"
    
    classDef default fill:white,stroke:#333,stroke-width:1px;
```

Common integration points include:

- **Model Access**: Running inference with various foundation models
- **Embedding Generation**: Creating vector representations for text and other data
- **Fine-tuning**: Customizing models for specific use cases
- **Deployment**: Utilizing fine-tuned models in applications

Sources: [README.md:62-68](), [RAG_with_Reasoning_Models.ipynb:66-71]()

## Core Example Categories

### Retrieval-Augmented Generation (RAG)
The cookbook provides multiple RAG implementations with varying levels of complexity. For detailed information about these techniques, see the dedicated [RAG page](#2).

Key examples include:
- **RAG with Reasoning Models**: Demonstrates using models like DeepSeek R1 to answer questions with source citations
- **Open Contextual RAG**: Enhanced RAG approach that adds LLM-generated context to retrieval chunks

```python
# Standard pattern for Together API usage in RAG examples
import os
from together import Together

# Initialize client with API key
client = Together(api_key=os.environ.get("TOGETHER_API_KEY"))

# Generate embeddings, perform retrieval, then run inference
```

Sources: [RAG_with_Reasoning_Models.ipynb:66-71](), [README.md:44-48]()

### Fine-tuning
The cookbook contains examples for customizing models through various fine-tuning approaches. For more details, see the [Fine-tuning page](#3).

Key examples include:
- **End-to-end Fine-tuning Guide**: Comprehensive guide covering fine-tuning basics
- **LoRA Fine-tuning**: Parameter-efficient fine-tuning with Low-Rank Adaptation
- **DPO Fine-tuning**: Alignment through Direct Preference Optimization

Sources: [README.md:36-43]()

### Agent Workflows
The cookbook demonstrates different patterns for orchestrating LLMs to solve complex tasks. For more details, see the [Agent Workflows page](#4).

Key examples include:
- **Serial Chain Agent**: Sequential LLM calls to process complex tasks
- **Parallel Agent Workflow**: Running multiple LLMs concurrently
- **Conditional Router Agent**: Routing tasks to specialized models

Sources: [README.md:29-35]()

### Search & Embeddings
The cookbook includes examples for leveraging embeddings for semantic search and other applications. For more details, see the [Search and Embeddings page](#5).

Key examples include:
- **Semantic Search**: Vector search with embedding models
- **Search with Reranking**: Improved search with reranking techniques
- **Embedding Visualization**: Tools for visualizing vector embeddings

Sources: [README.md:49-53]()

### Applications
The cookbook features complete application examples that combine multiple techniques. These demonstrate end-to-end solutions for practical use cases.

Key examples include:
- **PDF to Podcast**: Convert PDF documents to podcast-style audio
- **Knowledge Graphs**: Generate knowledge graphs with structured outputs
- **Text Extraction from Images**: Extract structured text from images

Sources: [README.md:54-60]()

## Example Usage Pattern

Most cookbook examples follow a similar pattern, making them easy to adapt for your own projects:

```mermaid
graph LR
    A["Import Libraries"] --> B["Initialize Together Client"]
    B --> C["Prepare Input Data"]
    C --> D["Call Together API"]
    D --> E["Process Results"]
    E --> F["Generate Output"]
    
    subgraph "Common API Patterns"
        D1["Completion/Chat"]
        D2["Embedding Generation"]
        D3["Fine-tuning"]
    end
    
    D --> D1
    D --> D2
    D --> D3
    
    classDef default fill:white,stroke:#333,stroke-width:1px;
```

This modular design allows you to:
1. Copy relevant code snippets
2. Modify inputs and parameters
3. Integrate the code into your own applications
4. Build more complex workflows by combining examples

Sources: [RAG_with_Reasoning_Models.ipynb:20-36](), [README.md:13]()

## Additional Resources

To enhance your experience with the Together Cookbook, you can access these additional resources:

- **Developer Documentation**: [Together AI docs](https://docs.together.ai/docs/introduction)
- **API Reference**: [Together AI API docs](https://docs.together.ai/reference/chat-completions-1)
- **Community Support**: [Together AI Discord](https://discord.gg/9Rk6sSeWEG)
- **Research Publications**: [Together AI Research](https://www.together.ai/research)
- **Technical Blog**: [Together AI Blog](https://www.together.ai/blog)

Sources: [README.md:64-73]()

## Licensing

The Together Cookbook repository is released under the MIT License, which allows for unrestricted use, modification, and distribution of the code examples, subject to the license conditions.

Sources: [LICENSE:1-21]()

---

# Page: Retrieval-Augmented Generation (RAG)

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

# Page: Basic RAG with Reasoning Models

# Basic RAG with Reasoning Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [RAG_with_Reasoning_Models.ipynb](RAG_with_Reasoning_Models.ipynb)
- [README.md](README.md)
- [images/together-color.jpg](images/together-color.jpg)
- [images/together.gif](images/together.gif)

</details>



## Purpose and Scope

This page documents the implementation of a basic Retrieval-Augmented Generation (RAG) system using reasoning models in the Together Cookbook. The system focuses on providing answers based on document context while citing sources and providing explicit reasoning. Unlike more complex RAG implementations, this approach prioritizes transparency in the reasoning process and handles cases where relevant context is not available. For more advanced RAG implementations, see [Contextual RAG on Union](#2.2) or [Open Contextual RAG](#2.3).

Sources: [RAG_with_Reasoning_Models.ipynb:7-36]()

## System Overview

The Basic RAG with Reasoning Models implementation demonstrates a straightforward approach to combining document retrieval with reasoning capabilities. It processes documents, generates embeddings, performs semantic search to retrieve relevant context, and uses a reasoning-optimized model to provide answers with source citations.

```mermaid
flowchart TD
    subgraph "Basic RAG with Reasoning Models"
        A["Document Processing"] --> B["Chunking"]
        B --> C["Embedding Generation"]
        C --> D["Vector Storage"]
        E["Query Processing"] --> F["Vector Retrieval"]
        F --> G["Context Assembly"]
        G --> H["Reasoning LLM Response"]
    end

    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
    style G fill:#f9f9f9,stroke:#333
    style H fill:#f9f9f9,stroke:#333
```

Sources: [RAG_with_Reasoning_Models.ipynb:19-36]()

## System Components

### Document Processing and Chunking

The system begins by processing a document (in the example, a legislative bill) and dividing it into manageable chunks using a simple fixed-size chunking strategy with overlap.

```python
def create_chunks(document, chunk_size=300, overlap=50):
    return [document[i : i + chunk_size] for i in range(0, len(document), chunk_size - overlap)]
```

This approach ensures that each chunk is small enough to be processed efficiently while the overlap helps preserve context that might be split between chunks.

Sources: [RAG_with_Reasoning_Models.ipynb:176-177](), [RAG_with_Reasoning_Models.ipynb:223-226]()

### Embedding Generation

Document chunks are converted into vector embeddings using the `bge-large-en-v1.5` model via the Together AI API. The system defines a function to handle batch embedding generation:

```mermaid
flowchart LR
    A["Chunks"] --> B["generate_embeddings()"]
    B --> C["Together API"]
    C --> D["bge-large-en-v1.5\nembedding model"]
    D --> E["Vector Embeddings"]

    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
```

The `generate_embeddings` function uses the Together client to create embeddings for a list of input texts. These embeddings are 1024-dimensional vectors that represent the semantic meaning of each chunk.

Sources: [RAG_with_Reasoning_Models.ipynb:248-262](), [RAG_with_Reasoning_Models.ipynb:271-273]()

### Vector Storage and Retrieval

The system uses NumPy arrays to store vectors in memory. Retrieval is performed using cosine similarity to find the most semantically relevant chunks for a given query:

```mermaid
flowchart TD
    A["Query Text"] --> B["Query Embedding"]
    B --> C["Cosine Similarity Calculation"]
    D["Document Embeddings"] --> C
    C --> E["Sorted Similarity Scores"]
    E --> F["Top-k Chunks"]

    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
```

The retrieval process:
1. Generates an embedding for the query
2. Calculates cosine similarity between the query embedding and all document embeddings
3. Sorts the chunks by similarity score
4. Returns the top-k most relevant chunks

Sources: [RAG_with_Reasoning_Models.ipynb:316-321](), [RAG_with_Reasoning_Models.ipynb:378-398]()

### LLM Response Generation with Reasoning

The system uses DeepSeek R1, a reasoning-optimized language model, to generate responses based on the retrieved context chunks. This model is instructed to:

1. Answer the question using the provided context
2. Cite sources for each claim
3. Include reasoning in its response

```mermaid
flowchart LR
    A["User Query"] --> B["Formulated Prompt"]
    C["Retrieved Chunks"] --> B
    B --> D["DeepSeek-R1 Model"]
    D --> E[""]
    E --> F["Final Answer with\nSource Citations"]

    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
```

The prompt template instructs the model to use the provided information and cite sources:

```
Answer the question: {query}. 
IMPORTANT RULE: Use the information provided to answer the question. For each claim in the answer provide a source from the information provided. 
Here is relevant information: {formatted_chunks}
```

This prompting approach results in responses that include:
- Explicit reasoning in the `
```

Sources: [RAG_with_Reasoning_Models.ipynb:491-507]()

### Source Citation

The system instructs the model to provide source citations for each claim, improving answer traceability:

```
The maximum allowable floating point operations per second (FLOPs) for model training under the bill is **10^26 FLOPs**. Models trained with computing power exceeding this threshold are classified as "covered models" and subject to regulation. 

**Sources:**
- Context 3 explicitly states that a model trained with "greater than 10^26 integer or floating-point operations" in 2024 qualifies as a covered model.  
- Context 5 reiterates this threshold, defining a covered model as one trained with "greater than 10^26 integer or floating-point operations" (subdivision (f)(1)).  

Thus, the bill prohibits training models above 10^26 FLOPs without compliance (§11547.7 and §22602).
```

Sources: [RAG_with_Reasoning_Models.ipynb:509-515]()

### Handling No Relevant Context

The system gracefully handles cases where the retrieved chunks don't contain relevant information to answer the query:

```
The question about the circumference of the moon cannot be answered using the provided information. The contexts focus on legislative bills, definitions of computing clusters, and regulations for artificial intelligence models (e.g., computing power thresholds like 10^26 operations in Context 3 and 5). There is no mention of astronomical data, lunar measurements, or related topics in any of the provided contexts.  

**Sources Checked:**  
- Context 1: Computing clusters and hazardous capability definitions.  
- Context 2: Legislative bill details (SB 1047).  
- Context 3: AI model training benchmarks (10^26 operations).  
- Context 4: CalCompute cloud cluster creation.  
- Context 5: Criteria for "covered models" (computing power thresholds).  

No relevant lunar data is included in these sources.
```

Sources: [RAG_with_Reasoning_Models.ipynb:570-579]()

## Technical Implementation

### Code Component Relationships

The following diagram illustrates the relationship between the key functions in the implementation:

```mermaid
classDiagram
    class create_chunks {
        +document
        +chunk_size
        +overlap
        +return chunks
    }
    
    class generate_embeddings {
        +input_texts
        +model_api_string
        +return embeddings
    }
    
    class vector_retrieval {
        +query
        +top_k
        +vector_index
        +chunks
        +return relevant_chunks
    }
    
    class Together_Client {
        +api_key
        +chat.completions.create()
        +embeddings.create()
    }
    
    create_chunks -- vector_retrieval: provides chunks
    generate_embeddings -- vector_retrieval: creates vectors
    vector_retrieval -- Together_Client: uses for embeddings
    Together_Client -- DeepSeekR1: accesses model
    
    class DeepSeekR1 {
        +thinking tags
        +source citations
        +reasoning
    }
```

Sources: [RAG_with_Reasoning_Models.ipynb:176-177](), [RAG_with_Reasoning_Models.ipynb:248-262](), [RAG_with_Reasoning_Models.ipynb:378-398](), [RAG_with_Reasoning_Models.ipynb:66-71]()

### Data Flow

The system's data flow can be represented as:

```mermaid
flowchart LR
    A["Raw Document"] --> B["create_chunks()"]
    B --> C["Document Chunks"]
    C --> D["generate_embeddings()"]
    D --> E["Chunk Embeddings"]
    
    F["User Query"] --> G["generate_embeddings()"]
    G --> H["Query Embedding"]
    
    E --> I["vector_retrieval()"]
    H --> I
    I --> J["Top Relevant Chunks"]
    
    J --> K["Prompt Template"]
    F --> K
    K --> L["LLM API Call"]
    L --> M["Final Response"]

    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
    style G fill:#f9f9f9,stroke:#333
    style H fill:#f9f9f9,stroke:#333
    style I fill:#f9f9f9,stroke:#333
    style J fill:#f9f9f9,stroke:#333
    style K fill:#f9f9f9,stroke:#333
    style L fill:#f9f9f9,stroke:#333
    style M fill:#f9f9f9,stroke:#333
```

Sources: [RAG_with_Reasoning_Models.ipynb:125-157](), [RAG_with_Reasoning_Models.ipynb:176-177](), [RAG_with_Reasoning_Models.ipynb:248-262](), [RAG_with_Reasoning_Models.ipynb:378-398](), [RAG_with_Reasoning_Models.ipynb:523-543]()

## Summary

The Basic RAG with Reasoning Models system provides a straightforward implementation of RAG that focuses on transparency in the reasoning process. Key distinguishing features include:

1. **Explicit reasoning**: The model shows its thinking process before providing an answer
2. **Source citations**: Each claim is traced back to specific retrieved chunks
3. **Graceful handling of irrelevant context**: The model explicitly acknowledges when it can't answer a question from the provided information

This implementation serves as a foundation for understanding RAG systems, with more advanced implementations building upon these core concepts.

Sources: [RAG_with_Reasoning_Models.ipynb:7-36](), [RAG_with_Reasoning_Models.ipynb:491-516](), [RAG_with_Reasoning_Models.ipynb:570-579]()

---

# Page: Contextual RAG on Union

# Contextual RAG on Union

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [contextual_rag_on_union/Contextual_RAG_on_Union.ipynb](contextual_rag_on_union/Contextual_RAG_on_Union.ipynb)
- [contextual_rag_on_union/fastapi_app.py](contextual_rag_on_union/fastapi_app.py)
- [contextual_rag_on_union/gradio_app.py](contextual_rag_on_union/gradio_app.py)
- [images/Union_serving.png](images/Union_serving.png)

</details>



## Purpose and Scope

This page documents the implementation of a Contextual RAG (Retrieval-Augmented Generation) workflow deployed using Union as an orchestration platform. Contextual RAG enhances traditional RAG by adding LLM-generated context to document chunks before indexing, providing richer context during retrieval. This implementation uses Together AI's embedding, reranking, and language models within a production-ready workflow.

This page focuses specifically on the Union-based implementation. For information about other RAG approaches, see [Basic RAG with Reasoning Models](#2.1) or [Open Contextual RAG](#2.3).

Sources: [contextual_rag_on_union/Contextual_RAG_on_Union.ipynb:6-54]()

## System Architecture Overview

Contextual RAG on Union integrates several components into a cohesive workflow that scrapes web content, processes documents, generates contextual embeddings, and serves responses through a user interface.

### High-Level Workflow Diagram

```mermaid
flowchart TD
    A["Web Scraping"] --> B["Document Processing"]
    B --> C["Context Generation"]
    C --> D["Vector Indexing"]
    C --> E["Keyword Indexing"]
    D --> F["Retrieval & Ranking"]
    E --> F
    F --> G["Response Generation"]
    G --> H["User Interface"]
    
    subgraph "Union Orchestration"
        A
        B
        C
        D
        E
        F
        G
        H
    end
```

Sources: [contextual_rag_on_union/Contextual_RAG_on_Union.ipynb:16-31]()

### Component Integration Diagram

```mermaid
flowchart TD
    A["parse_main_page"] --> B["scrape_pg_essays"]
    B --> C["create_chunks"]
    C --> D["generate_context"]
    D --> E["create_vector_index"]
    D --> F["create_bm25s_index"]
    
    G["build_indices_wf"] --> H["vector_db_ingestion_activate"]
    H --> I["Scheduled Updates"]
    
    J["fastapi_app"] --> K["gradio_app"]
    
    E --> J
    F --> J
    
    subgraph "Data Collection & Processing"
        A
        B
        C
    end
    
    subgraph "Context Generation & Indexing"
        D
        E
        F
    end
    
    subgraph "Workflow & Scheduling"
        G
        H
        I
    end
    
    subgraph "Serving Layer"
        J
        K
    end
```

Sources: [contextual_rag_on_union/Contextual_RAG_on_Union.ipynb:132-176](), [contextual_rag_on_union/Contextual_RAG_on_Union.ipynb:623-676]()

## Union Actor Environment

The workflow uses Union Actors to execute tasks efficiently by reusing the same container environment across tasks. The actor environment is defined with required dependencies, resource limits, and secret configurations.

```python
actor = ActorEnvironment(
    name="contextual-rag",
    replica_count=10,
    ttl_seconds=120,
    container_image=union.ImageSpec(
        name="contextual-rag",
        packages=[
            "together==1.3.10",
            "beautifulsoup4==4.12.3",
            "bm25s==0.2.5",
            "pydantic>2",
            "pymilvus>=2.5.4",
            "union>=0.1.139",
            "flytekit>=1.15.0b5",
        ],
    ),
    secret_requests=[...]
)
```

Key actor environment features:
- **Replica count**: 10 workers provisioned to handle tasks in parallel
- **TTL**: 120 seconds of idle time before actor termination
- **Container image**: Defined through `ImageSpec` with all required packages
- **Secret management**: Together API key and Milvus credentials managed through Union secrets

Sources: [contextual_rag_on_union/Contextual_RAG_on_Union.ipynb:79-121]()

## Workflow Components

### 1. Data Collection

The workflow begins by collecting data from Paul Graham's essays website:

```mermaid
flowchart LR
    A["Base URL"] --> B["parse_main_page"]
    B --> C["Document List"]
    C --> D["scrape_pg_essays"]
    D --> E["Documents with Content"]
    
    subgraph "Document Model"
        F["idx: int"]
        G["title: str"]
        H["url: str"]
        I["content: Optional[str]"]
        J["chunks: Optional[list[str]]"]
        K["contextual_chunks: Optional[list[str]]"]
    end
```

Sources: [contextual_rag_on_union/Contextual_RAG_on_Union.ipynb:138-168](), [contextual_rag_on_union/Contextual_RAG_on_Union.ipynb:185-203](), [contextual_rag_on_union/Contextual_RAG_on_Union.ipynb:114-122]()

### 2. Document Processing

After collecting the documents, the workflow processes them by:
1. Splitting documents into chunks with optional overlap
2. Generating context for each chunk using Together AI models
3. Building embeddings for the contextual chunks

```mermaid
flowchart TD
    A["Documents with Content"] --> B["create_chunks"]
    B --> C["Documents with Chunks"]
    C --> D["generate_context"]
    D --> E["Documents with Contextual Chunks"]
    
    subgraph "Context Generation"
        F["Together AI API"] --> G["CONTEXTUAL_RAG_PROMPT"]
        G --> H["LLM Processing"]
        H --> I["Contextual Explanation"]
        I --> J["Append to Original Chunk"]
    end
```

Sources: [contextual_rag_on_union/Contextual_RAG_on_Union.ipynb:214-227](), [contextual_rag_on_union/Contextual_RAG_on_Union.ipynb:246-286]()

### 3. Indexing and Storage

The workflow creates two types of indices for efficient retrieval:
1. Vector index using Milvus vector database for similarity search
2. BM25S keyword index for term-based retrieval

```mermaid
flowchart TD
    A["Documents with Contextual Chunks"] --> B["get_embedding"]
    B --> C["create_vector_index"]
    A --> D["create_bm25s_index"]
    
    C --> E["Milvus Vector Database"]
    D --> F["BM25S Index Directory"]
    D --> G["Contextual Chunks JSON"]
    
    subgraph "Milvus Schema"
        H["id: INT64 (Primary)"]
        I["document_index: VARCHAR"]
        J["embedding: FLOAT_VECTOR (1024)"]
        K["title: VARCHAR"]
    end
```

Sources: [contextual_rag_on_union/Contextual_RAG_on_Union.ipynb:308-373](), [contextual_rag_on_union/Contextual_RAG_on_Union.ipynb:390-417]()

## Retrieval and Response Generation

The retrieval process combines vector search and keyword search with reranking to provide accurate answers:

```mermaid
flowchart LR
    A["User Query"] --> B["vector_retrieval"]
    A --> C["bm25_retrieval"]
    
    B --> D["Top K Vector Results"]
    C --> E["Top K BM25 Results"]
    
    D --> F["reciprocal_rank_fusion"]
    E --> F
    
    F --> G["Hybrid Top K Document IDs"]
    G --> H["rerank"]
    H --> I["Top Reranked Documents"]
    
    I --> J["generate_final_response"]
    A --> J
    
    J --> K["Streaming Response"]
```

Sources: [contextual_rag_on_union/fastapi_app.py:49-121]()

The key retrieval features include:
1. **Vector retrieval** using embeddings for semantic similarity
2. **Keyword retrieval** using BM25 for term matching
3. **Reciprocal Rank Fusion** to combine results from both retrieval methods
4. **Reranking** to further refine the top results
5. **Response generation** with Together AI's LLM

The retrieval process is exposed through a FastAPI endpoint that accepts chat requests and returns streaming responses.

Sources: [contextual_rag_on_union/fastapi_app.py:155-175]()

## Serving Architecture

The workflow sets up two applications for serving:
1. **FastAPI application**: Handles retrieval and response generation
2. **Gradio application**: Provides a user-friendly chat interface

```mermaid
flowchart TB
    A["User"] --> B["Gradio Interface"]
    B --> C["FastAPI Endpoint"]
    
    C --> D["Vector Retrieval"]
    C --> E["BM25 Retrieval"]
    
    D --> F["Reciprocal Rank Fusion"]
    E --> F
    
    F --> G["Reranking"]
    G --> H["Response Generation"]
    H --> I["Streaming Response"]
    I --> B
    
    subgraph "fastapi_app"
        C
        D
        E
        F
        G
        H
        I
    end
    
    subgraph "gradio_app"
        B
    end
    
    subgraph "External Services"
        J["Together API"]
        K["Milvus Vector DB"]
    end
    
    H --> J
    D --> J
    G --> J
    D --> K
```

Sources: [contextual_rag_on_union/Contextual_RAG_on_Union.ipynb:684-780](), [contextual_rag_on_union/fastapi_app.py:1-175](), [contextual_rag_on_union/gradio_app.py:1-34]()

## Deployment with Union

The workflow can be executed both locally and on a Union cluster:

### Local Execution

Local execution runs the workflow in a simplified environment for testing and development.

```mermaid
sequenceDiagram
    participant D as "Developer"
    participant W as "build_indices_wf"
    participant A as "Actor Tasks"
    participant T as "Together AI"
    participant M as "Local Milvus DB"
    
    D->>W: Execute workflow locally
    W->>A: Execute actor tasks
    A->>T: Generate embeddings and contexts
    A->>M: Store vectors locally
    W->>D: Return artifacts (BM25 index, JSON file)
    D->>D: Test retrieval with retrieve task
```

Sources: [contextual_rag_on_union/Contextual_RAG_on_Union.ipynb:442-548]()

### Remote Execution

Remote execution deploys the workflow on a Union cluster for production use.

```mermaid
sequenceDiagram
    participant D as "Developer"
    participant U as "Union Remote"
    participant W as "Registered Workflow"
    participant S as "Scheduled Launch Plan"
    participant A as "Apps (FastAPI + Gradio)"
    
    D->>U: Register workflow
    D->>S: Create launch plan with schedule
    D->>A: Deploy FastAPI app with artifacts
    D->>A: Deploy Gradio app with FastAPI endpoint
    
    Note over S,W: Runs daily to update indices
    
    U->>W: Execute workflow on schedule
    W->>A: Update artifacts for serving
```

Sources: [contextual_rag_on_union/Contextual_RAG_on_Union.ipynb:556-676](), [contextual_rag_on_union/Contextual_RAG_on_Union.ipynb:684-780]()

## Implementation Details

### Actor Tasks

| Task | Purpose | Cache Enabled | Retries |
|------|---------|--------------|---------|
| `parse_main_page` | Extract document URLs and titles | No | 0 |
| `scrape_pg_essays` | Retrieve document content | No | 3 |
| `create_chunks` | Split documents into chunks | Yes | 0 |
| `generate_context` | Add contextual explanations | Yes | 0 |
| `create_vector_index` | Generate embeddings and store in Milvus | Yes | 5 |
| `create_bm25s_index` | Create keyword index and context mapping | Yes | 0 |

Sources: [contextual_rag_on_union/Contextual_RAG_on_Union.ipynb:138-417]()

### FastAPI Implementation

The FastAPI application provides a `/chat` endpoint that:
1. Receives a query and optional chat history
2. Retrieves relevant documents using vector and keyword search
3. Combines results using reciprocal rank fusion
4. Reranks documents for better relevance
5. Generates a streaming response using Together AI's LLM

```python
@app.post("/chat")
async def chat(request: ChatRequest) -> StreamingResponse:
    query = request.query
    history = request.history or []

    vector_top_k = vector_retrieval(query=query, model_api_string="BAAI/bge-large-en-v1.5")
    bm25_top_k = bm25_retrieval(query=query)

    hybrid_top_k_ids = reciprocal_rank_fusion(vector_top_k, bm25_top_k)
    hybrid_top_k_docs = [
        data["contextual_chunks_data"][index] for index in hybrid_top_k_ids
    ]

    retrieved_chunks = rerank(query=query, hybrid_top_k_docs=hybrid_top_k_docs)

    return StreamingResponse(
        generate_final_response(query, retrieved_chunks, history),
        media_type="text/plain",
    )
```

Sources: [contextual_rag_on_union/fastapi_app.py:155-175]()

### Gradio Interface

The Gradio application provides a simple chat interface that forwards requests to the FastAPI endpoint and displays streaming responses.

```python
def stream_query_to_fastapi(query, history):
    history.append({"role": "user", "content": query})

    try:
        response = requests.post(
            os.environ["FASTAPI_ENDPOINT"] + "/chat",
            json={"query": query, "history": history},
            stream=True,
        )
        response.raise_for_status()

        result = ""
        for chunk in response.iter_content(chunk_size=128):
            result += chunk.decode("utf-8")
            yield result
    except Exception as e:
        yield f"An error occurred: {str(e)}"
```

Sources: [contextual_rag_on_union/gradio_app.py:7-23]()

## Advanced Features

### Caching

Union's caching capabilities help avoid redundant computation:
- Tasks like `create_chunks`, `generate_context`, and `create_vector_index` use caching
- Cache versions are specified to invalidate cache when implementation changes
- Reduces API calls to Together AI and improves workflow efficiency

Sources: [contextual_rag_on_union/Contextual_RAG_on_Union.ipynb:214-227](), [contextual_rag_on_union/Contextual_RAG_on_Union.ipynb:246-286](), [contextual_rag_on_union/Contextual_RAG_on_Union.ipynb:321-373]()

### Parallel Execution

The workflow leverages map tasks to process documents in parallel:
- `map_task` applies a function to a collection of inputs
- Concurrency parameter controls the level of parallelism
- Set to 2 for document scraping and vector indexing to avoid overloading services

Sources: [contextual_rag_on_union/Contextual_RAG_on_Union.ipynb:462-475]()

### Scheduling

The workflow uses a Cron schedule to update indices regularly:
- Launch plan with `CronSchedule` runs daily at 1:00 AM
- Ensures data stays fresh and synchronized
- Auto-activates the launch plan after registration

Sources: [contextual_rag_on_union/Contextual_RAG_on_Union.ipynb:637-676]()

## Key Models Used

| Component | Model | Purpose |
|-----------|-------|---------|
| Embedding Generation | `BAAI/bge-large-en-v1.5` | Generate vector embeddings for chunks |
| Context Generation | `deepseek-ai/DeepSeek-R1` | Generate contextual explanations for chunks |
| Reranking | `Salesforce/Llama-Rank-V1` | Rerank retrieved documents |
| Response Generation | `deepseek-ai/DeepSeek-R1` | Generate final responses |

Sources: [contextual_rag_on_union/fastapi_app.py:18-20](), [contextual_rag_on_union/Contextual_RAG_on_Union.ipynb:456]()

## Conclusion

Contextual RAG on Union demonstrates how to build a production-ready RAG system that enhances document chunks with context before indexing. The implementation leverages Union for orchestration, Together AI for models, and Milvus for vector storage. This approach provides several advantages:

1. **Enhanced retrieval quality** through contextually enriched document chunks
2. **Production readiness** with scheduled updates and comprehensive error handling
3. **Scalability** through parallel processing and efficient resource management
4. **Hybrid retrieval** combining vector search, keyword search, and reranking

The same principles can be applied to different document collections beyond Paul Graham's essays, making this approach versatile for various knowledge retrieval applications.

---

# Page: Open Contextual RAG

# Open Contextual RAG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Open_Contextual_RAG.ipynb](Open_Contextual_RAG.ipynb)
- [images/cRAG.png](images/cRAG.png)
- [images/cRAG_indexing.png](images/cRAG_indexing.png)
- [images/cRAG_querytime.png](images/cRAG_querytime.png)

</details>



Open Contextual RAG is an enhanced retrieval-augmented generation approach that improves upon standard RAG techniques by augmenting document chunks with LLM-generated context. This implementation uses open-source models and components to create a more effective RAG system capable of returning more relevant and contextually accurate answers.

For basic RAG implementations, see [Basic RAG with Reasoning Models](#2.1). For contextual RAG using Union, see [Contextual RAG on Union](#2.2).

## System Overview

Open Contextual RAG addresses a key limitation of traditional RAG systems: the loss of document context when chunking text into smaller pieces. By enhancing each chunk with an LLM-generated explanation that places it in the context of the full document, retrieval quality and answer generation significantly improve.

The system consists of two main phases:
1. **Data Ingestion Phase** - Document processing, chunking, context generation, and indexing
2. **Query Time Phase** - Hybrid retrieval, reranking, and answer generation

```mermaid
flowchart TD
    subgraph "Data Ingestion Phase"
        A["Document Processing"] --> B["Chunking"]
        B --> C["Context Generation"]
        C --> D1["Vector Embedding and Indexing"]
        C --> D2["BM25 Keyword Indexing"]
    end
    
    subgraph "Query Time Phase"
        E["User Query"] --> F["Vector Retrieval"]
        E --> G["Keyword Retrieval"]
        F --> H["Rank Fusion"]
        G --> H
        H --> I["Reranking"]
        I --> J["LLM Answer Generation"]
    end
    
    D1 --> F
    D2 --> G
```

Sources: [Open_Contextual_RAG.ipynb:19-66]()

## Key Components and Implementation

### Data Ingestion Process

#### 1. Document Processing and Chunking

The first step involves loading documents and splitting them into manageable chunks. The implementation uses a simple chunking strategy with overlap:

```python
def create_chunks(document, chunk_size=300, overlap=50):
    return [document[i : i + chunk_size] for i in range(0, len(document), chunk_size - overlap)]
```

This approach creates overlapping chunks to help maintain context across chunk boundaries. The default size of 300 characters with 50 character overlap works well for most documents.

Sources: [Open_Contextual_RAG.ipynb:156-242]()

#### 2. Context Generation

The core innovation of Contextual RAG is the context generation step. Each chunk is enhanced with a small contextual description generated by a language model. This requires:

1. Passing the entire document along with the chunk to the LLM
2. Having the LLM generate a concise explanation of what the chunk represents in the context of the document
3. Prepending this context to the original chunk

The implementation uses a quantized small model (Llama 3.2-3B-Instruct-Turbo) to generate this context efficiently.

```mermaid
flowchart LR
    A["Original Document"] --> B["Chunking"]
    B --> C["Chunks"]
    
    subgraph "Context Generation for Each Chunk"
        D["Whole Document + Current Chunk"] --> E["Small LLM<br>(Llama 3.2 3B)"]
        E --> F["Contextual Description"]
        C --> G["Combine"]
        F --> G
        G --> H["Contextual Chunk"]
    end
    
    C -->|"For each chunk"| D
    H --> I["Vector Index"]
    H --> J["BM25 Index"]
```

The prompt format for context generation:

```
Given the document below, we want to explain what the chunk captures in the document.

{WHOLE_DOCUMENT}

Here is the chunk we want to explain:

{CHUNK_CONTENT}

Answer ONLY with a succinct explaination of the meaning of the chunk in the context of the whole document above.
```

Sources: [Open_Contextual_RAG.ipynb:302-358](), [Open_Contextual_RAG.ipynb:580-631]()

#### 3. Vector Embedding Generation

After context generation, each enhanced chunk is embedded using an embedding model. The implementation uses `BAAI/bge-large-en-v1.5` to generate 1024-dimensional embedding vectors.

```python
def generate_embeddings(input_texts: List[str], model_api_string: str) -> List[List[float]]:
    outputs = client.embeddings.create(
        input=input_texts,
        model=model_api_string,
    )
    return [x.embedding for x in outputs.data]
```

Sources: [Open_Contextual_RAG.ipynb:664-707]()

#### 4. BM25 Keyword Indexing

In parallel with vector embedding, the system also creates a BM25 keyword index for lexical search. This creates a hybrid search approach that combines semantic (vector) search with keyword-based search.

Sources: [Open_Contextual_RAG.ipynb:883-1102]()

### Query Time Process

#### 1. Hybrid Search

When a query is received, the system performs two types of retrieval in parallel:

1. **Vector Search**: The query is embedded using the same embedding model, and similar chunks are retrieved through cosine similarity.
2. **BM25 Search**: A lexical search is performed to find keyword matches.

```python
def vector_retrieval(query: str, top_k: int = 5, vector_index: np.ndarray = None) -> List[int]:
    query_embedding = generate_embeddings([query], 'BAAI/bge-large-en-v1.5')[0]
    similarity_scores = cosine_similarity([query_embedding], vector_index)
    return list(np.argsort(-similarity_scores)[0][:top_k])
```

Sources: [Open_Contextual_RAG.ipynb:759-851]()

#### 2. Rank Fusion

The results from both search methods are combined using Reciprocal Rank Fusion (RRF), which gives a balanced representation of semantic and lexical search results.

```mermaid
flowchart TD
    A["User Query"] --> B["Embedding Generation"]
    A --> C["Keyword Processing"]
    
    B --> D["Vector Search<br>(Cosine Similarity)"]
    C --> E["BM25 Search"]
    
    D --> F["Vector Results<br>(Top K)"]
    E --> G["BM25 Results<br>(Top K)"]
    
    F --> H["Reciprocal Rank Fusion"]
    G --> H
    
    H --> I["Combined Results"]
    I --> J["Re-ranking"]
    J --> K["Top N for LLM"]
```

Sources: [Open_Contextual_RAG.ipynb:1440-1520]()

#### 3. Reranking

The fused results are then passed through a reranker model, which further refines the relevance of retrieved chunks to the query. This step helps filter out less relevant chunks and improves the quality of the input to the final LLM.

Sources: [Open_Contextual_RAG.ipynb:1521-1595]()

#### 4. Answer Generation

Finally, the top reranked chunks are passed to a larger language model (like Llama 3 70B) to generate the final answer. The model receives the question and the relevant contextual chunks and produces a comprehensive response.

Sources: [Open_Contextual_RAG.ipynb:1596-1670]()

## Performance Considerations

### Token Usage and Cost Analysis

Generating context for each chunk requires sending the entire document along with the chunk to an LLM, which can be expensive if not optimized. The implementation addresses this by:

1. Using a small, efficient LLM (Llama 3.2 3B) for context generation
2. Leveraging prompt caching to avoid redundant processing
3. Batching requests where possible

Analysis of token usage:
- Average tokens per context generation request: ~1560 tokens
- Approximate cost: $0.06 per million tokens (for Llama 3.2 3B)
- Estimated cost per contextual chunk: $0.0003
- Number of chunks processed for $1.00: ~10,000 chunks

This makes the approach feasible even for larger document collections.

```
Cost to generate contextual chunks = $0.0031872
Number of Chunks Processed with $1.00 = 10040.16 chunks
```

Sources: [Open_Contextual_RAG.ipynb:416-568]()

### System Comparison

Here's how Open Contextual RAG compares to other RAG approaches:

| Feature | Standard RAG | Open Contextual RAG | Contextual RAG on Union |
|---------|-------------|---------------------|-------------------------|
| Context Understanding | Limited by chunk boundaries | Enhanced with LLM-generated context | Enhanced with LLM-generated context |
| Search Method | Vector search only | Hybrid (Vector + BM25) | Hybrid (Vector + BM25) |
| Result Ranking | Basic similarity | RRF + Reranking | RRF + Reranking |
| Implementation | Simple | Moderate complexity | High complexity with deployment |
| Model Requirements | Embedding model + LLM | Small LLM for context + Embedding model + LLM | Commercial API integration |
| Cost Efficiency | High | Moderate | Lower (commercial API costs) |
| Customizability | Limited | High | Moderate |

## Technical Implementation Details

The Open Contextual RAG system can be broken down into the following sequence of operations:

```mermaid
sequenceDiagram
    participant User
    participant Processor as "Document Processor"
    participant Chunker as "Text Chunker"
    participant ContextGen as "Context Generator"
    participant Embedder as "Vector Embedder"
    participant BM25 as "BM25 Indexer"
    participant Retriever as "Hybrid Retriever"
    participant Reranker as "Reranker"
    participant LLM as "LLM Generator"
    
    Note over Processor,BM25: Data Ingestion Phase
    
    Processor->>Chunker: Raw document
    Chunker->>ContextGen: Document chunks
    ContextGen->>ContextGen: Generate context for each chunk
    ContextGen->>Embedder: Contextual chunks
    ContextGen->>BM25: Contextual chunks
    Embedder->>Embedder: Generate vector embeddings
    BM25->>BM25: Create keyword index
    
    Note over User,LLM: Query Time Phase
    
    User->>Retriever: Query
    Retriever->>Embedder: Get query embedding
    Retriever->>BM25: Get keyword matches
    Embedder->>Retriever: Vector search results
    BM25->>Retriever: Keyword search results
    Retriever->>Retriever: Fuse results (RRF)
    Retriever->>Reranker: Combined candidate chunks
    Reranker->>LLM: Top reranked chunks
    LLM->>User: Generated answer
```

Sources: [Open_Contextual_RAG.ipynb:19-66]()

## Limitations and Considerations

While Open Contextual RAG offers significant improvements over standard RAG approaches, there are some limitations to consider:

1. **Computational overhead**: Generating context for each chunk requires additional LLM calls, increasing the processing time and cost during indexing.

2. **Document size limitations**: Very large documents may require chunking strategies beyond the simple approach implemented in this example.

3. **Context quality**: The quality of the generated context depends on the capabilities of the small LLM used. Better context models lead to better retrieval.

4. **Prompt engineering**: The prompt used for context generation significantly impacts the quality of the contextual chunks.

In practical implementations, you may need to balance between the quality of context generation and the computational efficiency, especially for large document collections.

Sources: [Open_Contextual_RAG.ipynb:405-568]()

## Summary

Open Contextual RAG represents an effective enhancement to standard RAG pipelines by adding context to chunks before embedding and retrieval. By using a combination of small, efficient LLMs for context generation and hybrid search techniques, it delivers improved retrieval quality without prohibitive computational costs.

The implementation showcases how open-source models can be leveraged to create sophisticated RAG systems that better understand document context, resulting in more accurate and relevant responses to user queries.

---

# Page: Text RAG

# Text RAG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Text_RAG.ipynb](Text_RAG.ipynb)
- [images/simple_RAG.png](images/simple_RAG.png)
- [images/text_RAG.png](images/text_RAG.png)

</details>



## Purpose and Scope

This document covers the implementation of a simplified text-based Retrieval-Augmented Generation (RAG) system within the Together Cookbook. The Text RAG system demonstrates a straightforward approach to semantic search over documents, focusing on the core components of the RAG pattern without advanced features. It serves as an excellent starting point for understanding basic RAG concepts before exploring more complex implementations like [Basic RAG with Reasoning Models](#2.1), [Contextual RAG on Union](#2.2), or [Open Contextual RAG](#2.3).

Sources: [Text_RAG.ipynb:15-21]()

## Overview of Text RAG

Text RAG implements a basic RAG pipeline that enhances large language model responses by retrieving and incorporating relevant information from a knowledge base. The system focuses on the fundamental components:

1. **Document Processing** - Preparing text documents for embedding
2. **Embedding Generation** - Converting documents to vector representations
3. **Vector Search** - Retrieving relevant documents based on query similarity
4. **Response Generation** - Augmenting LLM prompts with retrieved content

This implementation uses the Together AI API to access both embedding models for retrieval and LLMs for generation, demonstrating a concise end-to-end RAG workflow.

```mermaid
flowchart LR
    subgraph "Text RAG System"
        direction TB
        A["Document Processing"] --> B["Embedding Generation"]
        B --> C["Vector Storage"]
        D["Query"] --> E["Query Embedding"]
        E --> F["Semantic Search"]
        C --> F
        F --> G["Top-K Results"]
        G --> H["Prompt Augmentation"]
        H --> I["LLM Response"]
    end

    classDef primary stroke-width:2px;
    class A,B,C,D,E,F,G,H,I primary;
```

Sources: [Text_RAG.ipynb:28-43]()

## How Text RAG Works

The Text RAG system operates in two main phases: the indexing phase and the query phase, as illustrated in the diagram below.

```mermaid
flowchart TB
    subgraph "Indexing Phase"
        direction LR
        A1["Raw Documents"] --> B1["Document Preparation"]
        B1 --> C1["Embedding Generation"]
        C1 --> D1["Vector Storage"]
    end
    
    subgraph "Query Phase"
        direction LR
        A2["User Query"] --> B2["Query Embedding"]
        B2 --> C2["Similarity Search"]
        D1 --> C2
        C2 --> D2["Top-K Documents"]
        D2 --> E2["Prompt Construction"]
        E2 --> F2["LLM Generation"]
        F2 --> G2["Enhanced Response"]
    end

    classDef primary stroke-width:2px;
    class A1,B1,C1,D1,A2,B2,C2,D2,E2,F2,G2 primary;
```

Sources: [Text_RAG.ipynb:28-43](), [Text_RAG.ipynb:196-201]()

## Implementation Components

### 1. Document Processing

Before embedding, the system processes raw documents to create meaningful text representations. In the example implementation, this involves concatenating the title, overview, and tagline of movie data to create richer document representations.

```mermaid
flowchart LR
    A["Raw JSON Data"] --> B["Field Extraction"]
    B --> C["Text Concatenation"]
    C --> D["Processed Documents"]
    
    classDef primary stroke-width:2px;
    class A,B,C,D primary;
```

Sources: [Text_RAG.ipynb:266-278]()

### 2. Embedding Generation

The system leverages Together AI's embedding models to convert processed text documents into vector representations. The implementation uses the `generate_embeddings` function that calls the Together API with the specified embedding model.

```mermaid
flowchart LR
    A["Processed Documents"] --> B["generate_embeddings()"]
    B --> C["Together Embedding API"]
    C --> D["Document Vectors"]
    
    classDef primary stroke-width:2px;
    class A,B,C,D primary;
```

Sources: [Text_RAG.ipynb:210-232](), [Text_RAG.ipynb:290]()

### 3. Retrieval Pipeline

The retrieval component performs semantic search using cosine similarity between the query embedding and document embeddings to identify the most relevant documents.

```mermaid
flowchart LR
    A["User Query"] --> B["Query Embedding"]
    B --> C["Cosine Similarity Calculation"]
    D["Document Embeddings"] --> C
    C --> E["Similarity Scores"]
    E --> F["Top-K Selection"]
    
    classDef primary stroke-width:2px;
    class A,B,C,D,E,F primary;
```

Sources: [Text_RAG.ipynb:303-305](), [Text_RAG.ipynb:314-319](), [Text_RAG.ipynb:414-428]()

### 4. Generation with Augmented Context

The final component combines the retrieved information with the user query to create an augmented prompt for the LLM, leading to more informed responses.

```mermaid
flowchart LR
    A["Retrieved Documents"] --> B["Context Extraction"]
    C["User Query"] --> D["Prompt Template"]
    B --> D
    D --> E["Together LLM API"]
    E --> F["Enhanced Response"]
    
    classDef primary stroke-width:2px;
    class A,B,C,D,E,F primary;
```

Sources: [Text_RAG.ipynb:460-531]()

## Technical Implementation Details

### Embedding Function

The system uses the `generate_embeddings` function to convert text to vector representations through the Together API. This function handles the API call and returns the resulting embeddings.

Key characteristics:
- Input: List of text strings to embed
- Output: Array of embedding vectors
- API Parameters: Text inputs and model identifier

Sources: [Text_RAG.ipynb:210-232]()

### Retrieval Function

The `retreive` function encapsulates the retrieval logic, handling:
1. Query embedding generation
2. Similarity calculation with document embeddings
3. Selection of top-k most similar documents

```
Function: retreive(query, top_k, index)
- Parameters:
  - query: The search query string
  - top_k: Number of results to return
  - index: Array of document embeddings
- Returns: Indices of top-k most similar documents
```

Sources: [Text_RAG.ipynb:414-428]()

### End-to-End Pipeline

The complete pipeline combines all components in sequence:

1. Document processing and embedding (indexing phase)
2. Query embedding and retrieval
3. Context extraction from retrieved documents
4. Prompt construction with retrieved context
5. LLM generation with the augmented prompt

Sources: [Text_RAG.ipynb:523-531]()

## Integration with Together AI

The Text RAG implementation integrates with Together AI through two main interfaces:

1. **Embeddings API** - For generating vector representations
2. **Chat Completions API** - For LLM generation with augmented prompts

```mermaid
flowchart LR
    subgraph "Text RAG System"
        DP["Document Processing"]
        RE["Retrieval Engine"]
        PC["Prompt Construction"]
    end
    
    subgraph "Together AI Platform"
        EM["Embedding Models"]
        LM["LLM Models"]
        API["Together Client"]
    end
    
    DP --> API
    API --> EM
    EM --> RE
    RE --> PC
    PC --> API
    API --> LM
    
    classDef primary stroke-width:2px;
    class DP,RE,PC,EM,LM,API primary;
```

Sources: [Text_RAG.ipynb:226-231](), [Text_RAG.ipynb:523-531]()

## Key API Components

| Component | Together API Element | Purpose |
|-----------|----------------------|---------|
| Embedding Generation | `together.embeddings.create()` | Convert text to vector embeddings |
| LLM Generation | `together.chat.completions.create()` | Generate responses with augmented prompts |
| Client Initialization | `Together(api_key=API_KEY)` | Initialize the API client |

Sources: [Text_RAG.ipynb:226-231](), [Text_RAG.ipynb:523-531]()

## Sample Usage

The example implementation demonstrates using the Text RAG system with a movie dataset:

1. **Data Loading**: Load and process movie data
2. **Embedding**: Generate embeddings for all movies
3. **Retrieval**: Find movies similar to a query
4. **Generation**: Create a story that combines elements from retrieved movies

This example showcases how even a simple RAG implementation can provide meaningful context to guide LLM outputs.

Sources: [Text_RAG.ipynb:185-190](), [Text_RAG.ipynb:290](), [Text_RAG.ipynb:523-531]()

## Comparison with Other RAG Implementations

Text RAG is designed to be a simpler, more accessible implementation compared to other RAG systems in the cookbook:

| Feature | Text RAG | Basic RAG | Contextual RAG | Open Contextual RAG |
|---------|----------|-----------|----------------|---------------------|
| Complexity | Low | Medium | High | High |
| Context Enhancement | No | No | Yes | Yes |
| Chunk Processing | Basic | Advanced | Advanced | Advanced |
| Reranking | No | No | Yes | Yes |
| Query Reformulation | No | No | No | Yes |

The Text RAG implementation focuses on the fundamental aspects of retrieval and generation, making it an excellent starting point for understanding the RAG pattern.

Sources: [Text_RAG.ipynb:15-21]()

## Conclusion

Text RAG provides a streamlined implementation of the RAG pattern, focusing on text document search and retrieval to enhance LLM outputs. By demonstrating the core components of a RAG system without additional complexity, it serves as both a learning tool and a foundation for building more advanced applications.

Sources: [Text_RAG.ipynb:538-540]()

---

# Page: Fine-tuning

# Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Finetuning/Continual_Finetuning.ipynb](Finetuning/Continual_Finetuning.ipynb)
- [Finetuning/DPO_Finetuning.ipynb](Finetuning/DPO_Finetuning.ipynb)
- [Finetuning/Finetuning_Guide.ipynb](Finetuning/Finetuning_Guide.ipynb)
- [LoRA_Finetuning&Inference.ipynb](LoRA_Finetuning&Inference.ipynb)
- [LongContext_Finetuning_RepetitionTask.ipynb](LongContext_Finetuning_RepetitionTask.ipynb)
- [Summarization_LongContext_Finetuning.ipynb](Summarization_LongContext_Finetuning.ipynb)
- [datasets/small_coqa_10.jsonl](datasets/small_coqa_10.jsonl)
- [images/lora.png](images/lora.png)

</details>



Fine-tuning allows you to customize large language models (LLMs) for specific tasks or domains by training them on targeted datasets. The Together AI platform offers various approaches to fine-tuning, from standard supervised fine-tuning to more specialized techniques like LoRA, DPO, and long context fine-tuning. This page explains the fine-tuning capabilities available through Together AI, including preparation steps, execution, monitoring, and inference using fine-tuned models.

For specialized fine-tuning approaches, refer to the following pages:
- Continual Fine-tuning in [Fine-tuning Guide](#3.1)
- Direct Preference Optimization in [DPO Fine-tuning](#3.3)
- Long Context Fine-tuning in [Long Context Fine-tuning](#3.4)
- LoRA Fine-tuning in [LoRA Fine-tuning and Inference](#3.5)
- Multi-turn Conversation Fine-tuning in [Multiturn Conversation Fine-tuning](#3.6)

## Fine-tuning Approaches Overview

Together AI supports multiple fine-tuning approaches, each with specific use cases and advantages.

### Fine-tuning Approaches Diagram

```mermaid
graph TD
    A["Fine-tuning Approaches"] --> B["Standard Fine-tuning"]
    A --> C["Continual Fine-tuning (CFT)"]
    A --> D["LoRA (Low-Rank Adaptation)"]
    A --> E["Direct Preference Optimization (DPO)"]
    A --> F["Long Context Fine-tuning"]
    
    B --> B1["General purpose task adaptation"]
    C --> C1["Sequential learning on multiple datasets"]
    D --> D1["Parameter-efficient fine-tuning"]
    E --> E1["Learning from human preferences"]
    F --> F1["Specialized for long input contexts"]
    
    B1 --> BA["Full parameter updates"]
    C1 --> CA["Builds on previous checkpoints"]
    D1 --> DA["Small adapter matrices"]
    E1 --> EA["Preference pair optimization"]
    F1 --> FA["Context length extension"]
    
    classDef approach fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef detail fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class B,C,D,E,F approach;
    class B1,C1,D1,E1,F1,BA,CA,DA,EA,FA detail;
```

Sources: [Finetuning/Finetuning_Guide.ipynb:14-27](), [Finetuning/Continual_Finetuning.ipynb:19-31](), [LoRA_Finetuning&Inference.ipynb:19-38](), [Finetuning/DPO_Finetuning.ipynb:18-26](), [LongContext_Finetuning_RepetitionTask.ipynb:20-38]()

### Standard Fine-tuning
Standard fine-tuning adapts a pre-trained model to specific tasks or domains by training on a targeted dataset. This approach updates all model parameters and is suitable for general-purpose adaptation of model behavior to specific tasks.

### Continual Fine-tuning (CFT)
Continual fine-tuning sequentially trains a model on multiple datasets over time, building upon previous checkpoints. This approach allows for:
- Efficient learning that retains knowledge from previous training
- Iterative improvement of models with new data
- Reduced catastrophic forgetting compared to independent fine-tuning sessions

### LoRA (Low-Rank Adaptation)
LoRA is a parameter-efficient fine-tuning technique that adds small trainable parameters (adapter matrices) alongside original model weights instead of updating all parameters. Benefits include:
- Dramatically reduced computing resources required
- Faster training time
- The ability to swap between multiple adapters during inference
- Maintained performance comparable to full fine-tuning

### Direct Preference Optimization (DPO)
DPO fine-tunes models using pairs of responses where one is preferred over the other. Unlike Reinforcement Learning from Human Feedback (RLHF), DPO:
- Directly optimizes the model using preference data
- Doesn't require a separate reward model
- Is more efficient while achieving comparable or better results

### Long Context Fine-tuning
Long context fine-tuning specializes models for handling extended input sequences (32k-128k tokens). This approach is useful for tasks requiring comprehension of lengthy documents, such as:
- Document summarization
- Information extraction from long sources
- Content repetition from distant parts of the input

Sources: [Finetuning/Finetuning_Guide.ipynb:14-27](), [Finetuning/Continual_Finetuning.ipynb:19-31](), [LoRA_Finetuning&Inference.ipynb:19-38](), [Finetuning/DPO_Finetuning.ipynb:18-26](), [LongContext_Finetuning_RepetitionTask.ipynb:20-38](), [Summarization_LongContext_Finetuning.ipynb:19-34]()

## Fine-tuning Workflow

The standard fine-tuning process on Together AI follows these key steps:

### Fine-tuning Process Diagram

```mermaid
flowchart LR
    A["Data Preparation"] --> B["Dataset Upload"]
    B --> C["Job Configuration"]
    C --> D["Job Execution"]
    D --> E["Monitoring"]
    E --> F["Evaluation"]
    F --> G["Inference"]
    
    subgraph "Data Pipeline"
        A --> A1["Format Selection\n(Chat/Instruction/Preference)"]
        A --> A2["JSON/JSONL Conversion"]
        A --> A3["Data Validation"]
    end
    
    subgraph "Job Parameters"
        C --> C1["Base Model Selection"]
        C --> C2["Hyperparameter Selection"]
        C --> C3["Fine-tuning Approach"]
    end
    
    subgraph "Monitoring Tools"
        E --> E1["Together AI Dashboard"]
        E --> E2["Weights & Biases Integration"]
        E --> E3["API Status Checks"]
    end
    
    subgraph "Deployment Options"
        G --> G1["Serverless Inference"]
        G --> G2["Dedicated Endpoints"]
        G --> G3["LoRA Adapter Inference"]
    end
    
    classDef mainStep fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef subStep fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class A,B,C,D,E,F,G mainStep;
    class A1,A2,A3,C1,C2,C3,E1,E2,E3,G1,G2,G3 subStep;
```

Sources: [Finetuning/Finetuning_Guide.ipynb:33-42](), [Finetuning/Finetuning_Guide.ipynb:56-73](), [Finetuning/Finetuning_Guide.ipynb:435-452](), [Finetuning/Finetuning_Guide.ipynb:483-494]()

### Data Preparation
The first step is to prepare your data in the format required by Together AI:

#### Data Format Requirements by Fine-tuning Type

| Fine-tuning Type | Required Format | Example Structure |
|------------------|-----------------|-------------------|
| Standard (Chat) | JSONL with messages array | `{"messages": [{"role": "system", "content": "..."}, {"role": "user", "content": "..."}, {"role": "assistant", "content": "..."}]}` |
| Standard (Instruction) | JSONL with input/output | `{"input": "...", "output": "..."}` |
| Preference (DPO) | JSONL with preferred/non-preferred | `{"input": {"messages": [...]}, "preferred_output": [...], "non_preferred_output": [...]}` |
| Generic Text | JSONL with text field | `{"text": "..."}` |

The most common format for conversation data requires:
- A JSON object per line
- Each object containing a list of messages under the `"messages"` key
- Each message having a `"role"` (`system`, `user`, or `assistant`) and `"content"`

```
{"messages": [{"role": "system", "content": "You are a helpful assistant."}, 
              {"role": "user", "content": "Hello!"}, 
              {"role": "assistant", "content": "Hi! How can I help you?"}]}
```

Sources: [Finetuning/Finetuning_Guide.ipynb:56-73](), [Finetuning/DPO_Finetuning.ipynb:192-225]()

### Dataset Upload
Once you've prepared your dataset, use the Together Python client to:
1. Validate the format with `check_file`
2. Upload to Together AI with `files.upload()`

```python
from together.utils import check_file
sft_report = check_file("your_dataset.jsonl")
train_file_resp = client.files.upload("your_dataset.jsonl", check=True)
training_file_id = train_file_resp.id
```

Sources: [Finetuning/Finetuning_Guide.ipynb:389-429](), [LoRA_Finetuning&Inference.ipynb:96-126]()

### Job Configuration and Execution
Configure your fine-tuning job using the `fine_tuning.create()` method with appropriate parameters:

```python
ft_resp = client.fine_tuning.create(
    training_file = training_file_id,
    model = "meta-llama/Meta-Llama-3.1-8B-Instruct-Reference",
    train_on_inputs = "auto",
    n_epochs = 3,
    n_checkpoints = 1,
    wandb_api_key = WANDB_API_KEY,
    lora = True,  # For LoRA fine-tuning
    learning_rate = 1e-5,
    suffix = "my-custom-model",
)
```

#### Key Configuration Parameters

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `model` | Base model to fine-tune | `"meta-llama/Meta-Llama-3.1-8B-Instruct-Reference"` |
| `training_file` | ID of uploaded dataset | `"file-xxxx-xxxx-xxxx"` |
| `validation_file` | Optional validation dataset ID | `"file-xxxx-xxxx-xxxx"` |
| `n_epochs` | Training iterations over data | `1-5` |
| `learning_rate` | Step size for updates | `1e-6` to `1e-4` |
| `batch_size` | Examples processed per iteration | `"auto"` or numeric value |
| `lora` | Enable LoRA fine-tuning | `True/False` |
| `suffix` | Custom name component | `"my-custom-model"` |
| `train_on_inputs` | Include input tokens in training | `True/False/"auto"` |

Sources: [Finetuning/Finetuning_Guide.ipynb:435-475](), [LoRA_Finetuning&Inference.ipynb:131-163](), [Finetuning/DPO_Finetuning.ipynb:356-380]()

### Monitoring and Evaluation
Monitor your fine-tuning job using:

```python
# Get job status
job_status = client.fine_tuning.retrieve(ft_resp.id)

# View logs and events
for event in client.fine_tuning.list_events(id=ft_resp.id).data:
    print(event.message)
```

The job status will be one of:
- `STATUS_PENDING`: Job is in queue
- `STATUS_RUNNING`: Fine-tuning is in progress
- `STATUS_SUCCEEDED`: Job completed successfully
- `STATUS_FAILED`: Job failed with errors
- `STATUS_CANCELLED`: Job was manually cancelled

You can also monitor training metrics and progress through Weights & Biases if you provided a `wandb_api_key`.

Sources: [Finetuning/Finetuning_Guide.ipynb:483-546]()

## Inference with Fine-tuned Models

Once fine-tuning completes, you can use your fine-tuned model in two ways:

### Inference Methods Diagram

```mermaid
graph TD
    A["Inference with Fine-tuned Models"] --> B["Serverless Inference"]
    A --> C["Dedicated Endpoints"]
    A --> D["LoRA Adapter Inference"]
    
    B --> B1["model = ft_resp.output_name"]
    B --> B2["client.chat.completions.create(model=model)"]
    
    C --> C1["Deploy via Together Dashboard"]
    C --> C2["Use Custom Endpoint URL"]
    
    D --> D1["model = ft_resp.output_name + '-adapter'"]
    D --> D2["Swap Between Multiple Adapters"]
    
    classDef methods fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef impl fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class A,B,C,D methods;
    class B1,B2,C1,C2,D1,D2 impl;
```

Sources: [Finetuning/Finetuning_Guide.ipynb:561-599](), [LoRA_Finetuning&Inference.ipynb:220-239](), [LoRA_Finetuning&Inference.ipynb:255-333](), [Summarization_LongContext_Finetuning.ipynb:221-224]()

### Serverless Inference
Inference with fine-tuned models follows the same pattern as regular model inference:

```python
# Get the fine-tuned model name
finetuned_model = ft_resp.output_name

# Run inference
response = client.chat.completions.create(
    model = finetuned_model,
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "What is the capital of France?"},
    ],
    temperature=0.7,
)
```

For LoRA models, append `-adapter` to the model name for serverless LoRA inference:

```python
response = client.chat.completions.create(
    model = finetuned_model + '-adapter',
    messages=[ ... ],
)
```

### Dedicated Endpoint Deployment
For high-throughput or low-latency requirements, you can deploy your model to a dedicated endpoint through the Together AI dashboard. This gives you:
- Consistent performance
- Higher throughput
- Custom hardware selection
- Reserve capacity for your use case

### LoRA Adapter Swapping
A unique benefit of LoRA fine-tuning is the ability to swap between different fine-tuned adapters while using the same base model. This allows efficient evaluation of multiple fine-tunes:

```python
# Define multiple LoRA adapters
adapters = [
    "account/model-name-adapter-1",
    "account/model-name-adapter-2",
    "account/model-name-adapter-3"
]

# Loop through adapters with the same query
for adapter in adapters:
    response = client.chat.completions.create(
        model = adapter,
        messages=[ ... ],
    )
    print(f"Response from {adapter}:\n{response.choices[0].message.content}")
```

Sources: [Finetuning/Finetuning_Guide.ipynb:561-653](), [LoRA_Finetuning&Inference.ipynb:220-239](), [LoRA_Finetuning&Inference.ipynb:255-333]()

## Evaluation

Evaluate your fine-tuned model's performance by comparing it to the base model on appropriate metrics:

### Evaluation Approaches

| Task Type | Evaluation Metrics | Implementation |
|-----------|-------------------|----------------|
| General/Classification | Accuracy, F1, Precision/Recall | Compare predictions to ground truth |
| Summarization | ROUGE scores | Use `rouge` package from HuggingFace |
| Long-context tasks | Levenshtein distance, ROUGE | Compare with expected outputs |
| Text generation | Human evaluation, automated metrics | Quality, coherence, relevance |

The most common pattern is:
1. Define test examples with known ground truth
2. Get predictions from both base and fine-tuned models
3. Calculate metrics for both sets of predictions
4. Compare the results to quantify improvement

Sources: [Finetuning/Finetuning_Guide.ipynb:654-689](), [LongContext_Finetuning_RepetitionTask.ipynb:436-495](), [Summarization_LongContext_Finetuning.ipynb:330-441]()

## Fine-tuning Implementations by Type

Together AI provides specialized implementations for various fine-tuning approaches:

### Fine-tuning Implementation Comparison

```mermaid
graph TD
    A["Together AI Fine-tuning Implementations"] --> B["Standard\nFine-tuning"]
    A --> C["Continual\nFine-tuning"]
    A --> D["LoRA\nFine-tuning"]
    A --> E["DPO\nFine-tuning"]
    A --> F["Long-Context\nFine-tuning"]
    
    B --> B1["client.fine_tuning.create()"]
    B --> B2["Full Parameter Updates"]
    B --> B3["General Task Adaptation"]
    
    C --> C1["Sequential Training"]
    C --> C2["Use Previous Checkpoints"]
    C --> C3["Reduced Forgetting"]
    
    D --> D1["lora=True Parameter"]
    D --> D2["Low-Rank Adaptation Matrices"]
    D --> D3["Adapter Swappable"]
    
    E --> E1["Preference Data Format"]
    E --> E2["Preferred/Non-preferred Pairs"]
    E --> E3["No Reward Model Required"]
    
    F --> F1["Extended Context Windows"]
    F --> F2["Task-specific Long-input Data"]
    F --> F3["32k-128k Token Support"]
    
    classDef mainTypes fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef details fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class A,B,C,D,E,F mainTypes;
    class B1,B2,B3,C1,C2,C3,D1,D2,D3,E1,E2,E3,F1,F2,F3 details;
```

Sources: [Finetuning/Finetuning_Guide.ipynb](), [Finetuning/Continual_Finetuning.ipynb](), [LoRA_Finetuning&Inference.ipynb](), [Finetuning/DPO_Finetuning.ipynb](), [LongContext_Finetuning_RepetitionTask.ipynb](), [Summarization_LongContext_Finetuning.ipynb]()

### Standard Fine-tuning Implementation
Standard fine-tuning updates all model parameters with your custom dataset:

```python
ft_resp = client.fine_tuning.create(
    training_file = training_file_id,
    model = "meta-llama/Meta-Llama-3.1-8B-Instruct-Reference",
    n_epochs = 3,
    learning_rate = 2e-5,
    suffix = "my-custom-model",
)
```

### Continual Fine-tuning Implementation
Continual fine-tuning builds upon previous fine-tuning checkpoints:

```python
# First fine-tuning job
ft1_resp = client.fine_tuning.create(
    training_file = dataset1_id,
    model = "meta-llama/Meta-Llama-3.1-8B-Instruct-Reference",
    suffix = "stage1",
)

# Subsequent fine-tuning starting from previous checkpoint
ft2_resp = client.fine_tuning.create(
    training_file = dataset2_id,
    model = ft1_resp.output_name,  # Use previous fine-tuned model as base
    suffix = "stage2",
)
```

### LoRA Fine-tuning Implementation
LoRA fine-tuning uses parameter-efficient adapters:

```python
ft_resp = client.fine_tuning.create(
    training_file = training_file_id,
    model = "meta-llama/Meta-Llama-3.1-8B-Instruct-Reference",
    lora = True,  # Enable LoRA
    lora_r = 32,  # LoRA rank
    lora_alpha = 64,  # LoRA scaling
    lora_dropout = 0.05,  # LoRA dropout
    suffix = "lora-adapter",
)
```

### DPO Fine-tuning Implementation
DPO fine-tuning uses preference data for alignment:

```python
ft_resp = client.fine_tuning.create(
    training_file = preference_file_id,
    validation_file = validation_file_id,
    model = "meta-llama/Meta-Llama-3.1-8B-Instruct-Reference", 
    suffix = "dpo-helpfulness",
    method = "dpo",  # Specify DPO method
    dpo_beta = 0.1,  # DPO hyperparameter
    learning_rate = 5e-7,
    n_epochs = 1,
)
```

### Long Context Fine-tuning Implementation
Fine-tune models specifically for handling long contexts:

```python
ft_resp = client.fine_tuning.create(
    training_file = long_context_file_id, 
    model = "meta-llama/Meta-Llama-3.1-8B-32k-Instruct-Reference",  # Long context base model
    learning_rate = 7e-5,
    n_epochs = 4,
    lora = True,
    suffix = "long-context-summarization",
)
```

Sources: [Finetuning/Finetuning_Guide.ipynb:454-475](), [Finetuning/Continual_Finetuning.ipynb:47-69](), [LoRA_Finetuning&Inference.ipynb:128-163](), [Finetuning/DPO_Finetuning.ipynb:356-380](), [Summarization_LongContext_Finetuning.ipynb:126-195]()

## Summary

Fine-tuning on Together AI offers a flexible way to customize LLMs for specific applications. The platform supports multiple approaches from standard supervised fine-tuning to specialized techniques like LoRA and DPO. The workflow involves data preparation, job configuration, execution, monitoring, and deployment for inference. By selecting the appropriate fine-tuning approach and carefully preparing your data, you can significantly enhance model performance for your specific use cases.

---

# Page: Fine-tuning Guide

# Fine-tuning Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Finetuning/Continual_Finetuning.ipynb](Finetuning/Continual_Finetuning.ipynb)
- [Finetuning/DPO_Finetuning.ipynb](Finetuning/DPO_Finetuning.ipynb)
- [Finetuning/Finetuning_Guide.ipynb](Finetuning/Finetuning_Guide.ipynb)

</details>



This guide provides a comprehensive overview of fine-tuning Large Language Models (LLMs) using the Together AI platform. Fine-tuning adapts pre-trained models on specific datasets to enhance performance for particular tasks or domains. Whether you need to improve a model for specialized knowledge, adapt its output style, or align it with specific preferences, this guide will walk you through the entire process.

For information about continual fine-tuning, see [Continual Fine-tuning](#3.2). For details on Direct Preference Optimization (DPO), see [Direct Preference Optimization](#3.3).

## Overview of Fine-tuning

Fine-tuning allows you to take a pre-trained model and further train it on your specific data to:

- Improve performance on domain-specific tasks
- Teach the model new capabilities
- Align outputs with preferred styles or formats
- Reduce hallucinations or biases in particular contexts

The fine-tuning process generally consists of these key steps:

```mermaid
flowchart LR
    A["Data Preparation"] --> B["Upload to Together AI"]
    B --> C["Launch Fine-tuning Job"]
    C --> D["Monitor Progress"]
    D --> E["Inference & Evaluation"]
```

Sources: [Finetuning/Finetuning_Guide.ipynb:12-28]()

## Data Preparation

Fine-tuning requires properly formatted data that follows Together AI's specifications. The format depends on the type of fine-tuning you're performing.

### Format Types

Together AI supports different data formats for fine-tuning:

```mermaid
flowchart TD
    A["Fine-tuning Data Formats"] --> B["Chat Data"]
    A --> C["Instruction Data"]
    A --> D["Preference Data"]
    A --> E["Generic Text Data"]
    
    B --> F["Multi-turn Conversations"]
    C --> G["Single-turn Instructions"]
    D --> H["Preferred vs. Non-preferred Outputs"]
    E --> I["Completions or Continuations"]
```

### Chat Data Format

For conversation fine-tuning, data should be formatted as JSON objects with a `messages` array containing message objects with `role` and `content`:

```json
{
  "messages": [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "Hello!"},
    {"role": "assistant", "content": "Hi! How can I help you?"}
  ]
}
```

This format is used for training models on multi-turn conversations, where each example represents a complete conversation exchange.

Sources: [Finetuning/Finetuning_Guide.ipynb:56-73]()

### Data Transformation Example

The following diagram shows how raw data (in this case, from the CoQA dataset) gets transformed into the required chat format:

```mermaid
flowchart LR
    A["Raw CoQA Dataset"] --> B["Map to Chat Format"]
    B --> C["JSONL File"]
    C --> D["Upload to Together AI"]
    
    subgraph "Transformation Function"
    E["Extract Story"] --> F["Create System Message"]
    G["Extract Questions"] --> H["Create User Messages"]
    I["Extract Answers"] --> J["Create Assistant Messages"]
    end
```

Sources: [Finetuning/Finetuning_Guide.ipynb:80-252](), [Finetuning/Finetuning_Guide.ipynb:220-245]()

### Data Validation

Before uploading, validate your data using the `check_file` function to ensure it meets Together AI's format requirements:

```mermaid
flowchart TD
    A["Prepare JSONL file"] --> B["Run check_file()"]
    B --> C{"Format Valid?"}
    C -->|Yes| D["Upload to Together AI"]
    C -->|No| E["Fix Format Issues"]
    E --> B
```

The validation checks for:
- UTF-8 encoding
- Proper JSONL format
- Required fields presence
- Minimum sample count

Sources: [Finetuning/Finetuning_Guide.ipynb:343-402]()

## Launching a Fine-tuning Job

Once your data is prepared and uploaded, you can launch a fine-tuning job with specific configuration parameters.

### Configuration Parameters

Key parameters for configuring a fine-tuning job include:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `model` | Base model to fine-tune | `meta-llama/Meta-Llama-3.1-8B-Instruct` |
| `training_file` | ID of uploaded training file | `file-xxxx` |
| `validation_file` | ID of uploaded validation file | `file-xxxx` |
| `n_epochs` | Number of training passes through data | `1-3` |
| `learning_rate` | Step size for updates | `1e-5` to `2e-5` |
| `batch_size` | Samples processed per iteration | Model-dependent |
| `n_checkpoints` | Number of models saved during training | `1-3` |
| `lora` | Whether to use parameter-efficient fine-tuning | `True/False` |
| `suffix` | Identifier for your fine-tuned model | Custom string |

Sources: [Finetuning/Finetuning_Guide.ipynb:435-452](), [Finetuning/Finetuning_Guide.ipynb:454-475]()

### Fine-tuning Approaches

Together AI supports multiple fine-tuning methods:

```mermaid
flowchart TD
    A["Fine-tuning Methods"] --> B["Supervised Fine-tuning (SFT)"]
    A --> C["Direct Preference Optimization (DPO)"]
    A --> D["Continual Fine-tuning (CFT)"]
    A --> E["LoRA Fine-tuning"]
    
    B --> F["Standard approach for teaching\nmodel new capabilities"]
    C --> G["Aligns model with human preferences\nusing pair comparisons"]
    D --> H["Further training pre-fine-tuned models"]
    E --> I["Parameter-efficient fine-tuning\nfor faster training/inference"]
```

Sources: [Finetuning/Finetuning_Guide.ipynb:435-452](), [Finetuning/DPO_Finetuning.ipynb:11-27]()

### LoRA Fine-tuning

Low-Rank Adaptation (LoRA) is a parameter-efficient fine-tuning technique:

```mermaid
flowchart TD
    A["Standard Fine-tuning"] --> B["Updates all model parameters"]
    C["LoRA Fine-tuning"] --> D["Updates a small set of\nadapter parameters"]
    
    subgraph "Benefits"
    E["Faster training"]
    F["Lower memory requirements"]
    G["Smaller checkpoint size"]
    H["Faster inference (serverless)"]
    end
    
    D --> E
    D --> F
    D --> G
    D --> H
```

To enable LoRA, set `lora=True` in your fine-tuning configuration.

Sources: [Finetuning/Finetuning_Guide.ipynb:460-475]()

## Monitoring Fine-tuning Progress

During fine-tuning, you can monitor job progress using several API methods.

### Status Tracking

```mermaid
flowchart TD
    A["client.fine_tuning.retrieve()"] --> B["Check job status"]
    C["client.fine_tuning.list_events()"] --> D["View detailed logs"]
    E["WandB Dashboard"] --> F["Monitor training metrics"]
```

The job status will transition through these states:
- `STATUS_VALIDATING_FILES` - Checking data format
- `STATUS_QUEUED` - Waiting for resources
- `STATUS_RUNNING` - Fine-tuning in progress
- `STATUS_COMPLETED` - Successfully finished
- `STATUS_FAILED` - Error occurred

Sources: [Finetuning/Finetuning_Guide.ipynb:482-546]()

### Training Metrics

During fine-tuning, you can monitor key metrics through the Weights & Biases (WandB) integration:

```mermaid
flowchart LR
    A["Training Metrics"] --> B["Loss Curves"]
    A --> C["Learning Rate"]
    A --> D["Validation Metrics"]
    
    subgraph "DPO Specific Metrics"
    E["Reward Accuracy"]
    F["KL Divergence"]
    end
```

For DPO fine-tuning, pay special attention to:
- **Reward Accuracy**: Percentage of correctly ranked responses
- **KL Divergence**: How much the model diverges from the reference model

Sources: [Finetuning/Finetuning_Guide.ipynb:547-555](), [Finetuning/DPO_Finetuning.ipynb:449-466]()

## Using Fine-tuned Models

After fine-tuning completes, you can use your model in two ways: serverless LoRA inference or dedicated endpoint deployment.

### Serverless LoRA Inference

For models fine-tuned with LoRA, you can use them immediately through the Together API:

```mermaid
flowchart LR
    A["LoRA Fine-tuned Model"] --> B["API Request"]
    B --> C["Base Model + LoRA Adapter"]
    C --> D["Response"]
```

This approach allows immediate use without deploying dedicated hardware:

```python
response = client.chat.completions.create(
    model = "your-account/model-name-suffix-id",
    messages=[{"role": "user", "content": "Your prompt"}]
)
```

Sources: [Finetuning/Finetuning_Guide.ipynb:566-619]()

### Dedicated Endpoint Deployment

For higher throughput or specialized needs, you can deploy to a dedicated endpoint:

```mermaid
flowchart TD
    A["Fine-tuned Model"] --> B["Create Dedicated Endpoint"]
    B --> C["Select Hardware Configuration"]
    C --> D["Configure Autoscaling"]
    D --> E["Deployed Model"]
```

This approach provides:
- Dedicated resources
- Consistent performance
- Higher throughput with autoscaling
- Reduced latency

Sources: [Finetuning/Finetuning_Guide.ipynb:630-704]()

## Evaluating Fine-tuned Models

To assess improvement, compare your fine-tuned model with the base model on a test dataset.

### Evaluation Process

```mermaid
flowchart TD
    A["Select Test Dataset"] --> B["Generate Responses\nfrom Base Model"]
    A --> C["Generate Responses\nfrom Fine-tuned Model"]
    B --> D["Compare Results"]
    C --> D
    D --> E["Calculate Evaluation Metrics"]
```

Common evaluation metrics include:
- Accuracy
- ROUGE/BLEU scores for text generation
- F1 scores for extractive tasks
- Human evaluation of quality

Sources: [Finetuning/Finetuning_Guide.ipynb:714-836]()

## Direct Preference Optimization (DPO)

Direct Preference Optimization is a technique for aligning models with human preferences without needing a separate reward model.

### DPO vs. RLHF

```mermaid
flowchart TD
    subgraph "Traditional RLHF"
    A1["SFT Model"] --> B1["Train Reward Model\non Preferences"]
    B1 --> C1["RL Optimization"]
    C1 --> D1["Aligned Model"]
    end
    
    subgraph "DPO Approach"
    A2["SFT Model"] --> B2["Direct Optimization\nusing Preferences"]
    B2 --> D2["Aligned Model"]
    end
```

### DPO Data Format

DPO requires preference pairs showing chosen vs. rejected responses:

```json
{
  "input": {
    "messages": [{"role": "user", "content": "..."}]
  },
  "preferred_output": [{"role": "assistant", "content": "..."}],
  "non_preferred_output": [{"role": "assistant", "content": "..."}]
}
```

The `dpo_beta` parameter controls how aggressively the model optimizes toward preferences:
- Lower values (0.1): More aggressive optimization, potentially less stable
- Higher values (0.7): More conservative, stays closer to reference model

Sources: [Finetuning/DPO_Finetuning.ipynb:90-226](), [Finetuning/DPO_Finetuning.ipynb:382-395]()

## Best Practices

### Dataset Size

| Model Size | Minimum Samples | Recommended Samples |
|------------|-----------------|---------------------|
| 7B         | 100             | 1,000+              |
| 13B        | 500             | 5,000+              |
| 70B+       | 1,000           | 10,000+             |

### Hyperparameters

| Parameter      | Small Datasets   | Large Datasets   |
|----------------|------------------|------------------|
| Learning Rate  | 1e-5 to 2e-5     | 5e-6 to 1e-5     |
| Epochs         | 3-5              | 1-3              |
| Batch Size     | 1-4              | 8-32             |

### Common Issues and Solutions

| Issue | Possible Solution |
|-------|-------------------|
| Overfitting | Reduce epochs, increase dataset size, add validation set |
| Underfitting | Increase epochs, increase learning rate, check data quality |
| Format Errors | Use `check_file()` to validate data format |
| High Loss | Check data quality, reduce learning rate |
| Poor Generalization | Diversify training data, use validation set |

Sources: [Finetuning/Finetuning_Guide.ipynb:79-402](), [Finetuning/Finetuning_Guide.ipynb:435-546](), [Finetuning/DPO_Finetuning.ipynb:382-402]()

## Advanced Fine-tuning Strategies

### Two-Stage Approach: SFT + DPO

For optimal results with preference tuning:

```mermaid
flowchart LR
    A["Base Model"] --> B["Supervised Fine-tuning (SFT)"]
    B --> C["SFT Model"]
    C --> D["Preference Optimization (DPO)"]
    D --> E["Fully Aligned Model"]
```

This approach first teaches the model to generate responses similar to the preferred examples, then refines it to better distinguish between preferred and non-preferred outputs.

Sources: [Finetuning/DPO_Finetuning.ipynb:516-559]()

### Continual Learning

Continual fine-tuning allows iterative improvement of models:

```mermaid
flowchart LR
    A["Base Model"] --> B["Initial Fine-tuning"]
    B --> C["Fine-tuned Model v1"]
    C --> D["Continual Fine-tuning"]
    D --> E["Fine-tuned Model v2"]
```

This strategy is useful for:
- Gradually introducing new capabilities
- Adapting to evolving data
- Maintaining previously learned skills while adding new ones

Sources: [Finetuning/Continual_Finetuning.ipynb:18-32]()

## Summary

Fine-tuning on Together AI enables you to tailor large language models to your specific needs, whether that's improving performance on domain-specific tasks, teaching new capabilities, or aligning outputs with preferred styles. By following this guide, you can prepare your data, launch fine-tuning jobs, monitor progress, and deploy the resulting models for inference.

For more specific fine-tuning approaches, refer to:
- [Continual Fine-tuning](#3.2) for sequential improvement
- [Direct Preference Optimization](#3.3) for preference alignment
- [Long Context Fine-tuning](#3.4) for extending context capabilities
- [LoRA Fine-tuning](#3.5) for parameter-efficient approaches
- [Multiturn Conversation Fine-tuning](#3.6) for dialogue systems

---

# Page: Continual Fine-tuning

# Continual Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Finetuning/Continual_Finetuning.ipynb](Finetuning/Continual_Finetuning.ipynb)
- [Finetuning/DPO_Finetuning.ipynb](Finetuning/DPO_Finetuning.ipynb)
- [Finetuning/Finetuning_Guide.ipynb](Finetuning/Finetuning_Guide.ipynb)

</details>



Continual Fine-tuning (CFT) is a training approach where a model is sequentially fine-tuned on multiple datasets over time. Unlike traditional fine-tuning that treats each training run as independent, CFT builds upon previous training iterations by using model checkpoints from earlier fine-tuning sessions. This allows for iterative model improvement while efficiently preserving previously learned knowledge.

For standard one-time fine-tuning information, see [Fine-tuning Guide](#3.1).

## Key Benefits of Continual Fine-tuning

Continual fine-tuning offers several advantages over traditional fine-tuning approaches:

1. **Knowledge Retention**: The model preserves knowledge from previous training sessions while learning new capabilities
2. **Iterative Improvement**: Models can be enhanced incrementally with new data or skills
3. **Efficiency**: Reduces the need to retrain from scratch for each improvement
4. **Reduced Catastrophic Forgetting**: By building on previous checkpoints, the model is less likely to lose earlier learned abilities

| Traditional Fine-tuning | Continual Fine-tuning |
|-------------------------|------------------------|
| Starts with base model for each training | Uses previously fine-tuned model as starting point |
| Potential loss of prior learned capabilities | Preserves knowledge from previous training sessions |
| Requires full retraining for updates | Allows incremental updates with new data |
| Higher computational cost for multiple updates | More efficient for sequential improvements |

Sources: [Finetuning/Continual_Finetuning.ipynb:19-31]()

## Continual Fine-tuning Process

The continual fine-tuning process involves sequential training stages where each stage builds upon the model created in the previous stage.

```mermaid
flowchart TD
    subgraph "Continual Fine-tuning Flow"
        A["Base Model"] --> |"Initial Fine-tuning"|B["Fine-tuned Model v1"]
        B --> |"Continue Training with New Data"|C["Fine-tuned Model v2"]
        C --> |"Further Training with Additional Data"|D["Fine-tuned Model v3"]
    end
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
```

Diagram: Continual Fine-tuning Process Flow

Sources: [Finetuning/Continual_Finetuning.ipynb:21-31]()

## Implementation with Together AI

Implementing continual fine-tuning with Together AI involves several key components:

```mermaid
flowchart TD
    subgraph "Continual Fine-tuning Implementation"
        A["Base Model"] --> B["First Fine-tuning Job"]
        B --> C["Checkpoint Model"]
        C --> D["Continue Fine-tuning"]
        D --> E["Final Fine-tuned Model"]
        
        F["Training Data Set 1"] --> B
        G["Training Data Set 2"] --> D
        
        H["together.fine_tuning.create()"] --> B
        I["together.fine_tuning.create()"] --> D
    end
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
    style I fill:white,stroke:black
```

Diagram: Together AI Continual Fine-tuning Implementation

Sources: [Finetuning/Continual_Finetuning.ipynb:460-475](), [Finetuning/Finetuning_Guide.ipynb:454-476]()

### Setting Up the Environment

Before you start with continual fine-tuning, you need to set up the Together AI client and necessary libraries:

```python
!pip install -qU together datasets matplotlib
from together import Together
import os

TOGETHER_API_KEY = os.getenv("TOGETHER_API_KEY")
client = Together(api_key=TOGETHER_API_KEY)
```

Sources: [Finetuning/Continual_Finetuning.ipynb:54-67]()

### Initial Fine-tuning Stage

The first step in continual fine-tuning is to perform an initial fine-tuning job on your base model:

```python
# Initial fine-tuning job
ft_resp = client.fine_tuning.create(
    training_file = "file-id-for-first-dataset",
    model = 'meta-llama/Meta-Llama-3.1-8B-Instruct-Reference',
    train_on_inputs= "auto",
    n_epochs = 3,
    n_checkpoints = 1,
    learning_rate = 1e-5,
    suffix = 'stage1',
    lora = True
)
```

Sources: [Finetuning/Continual_Finetuning.ipynb:460-475]()

### Subsequent Fine-tuning Stages

For continual fine-tuning, you use the output model from the previous stage as the input model for the next stage:

```python
# Continuing fine-tuning from previous checkpoint
ft_resp_continuing = client.fine_tuning.create(
    training_file = "file-id-for-second-dataset",
    model = ft_resp.output_name,  # Use the previous fine-tuned model
    train_on_inputs= "auto",
    n_epochs = 3,
    n_checkpoints = 1,
    learning_rate = 1e-5,
    suffix = 'stage2',
    lora = True
)
```

Sources: [Finetuning/Continual_Finetuning.ipynb:460-475]()

## Monitoring Fine-tuning Jobs

You can monitor your continual fine-tuning jobs using the Together AI API:

```python
# Check status of the job
resp = client.fine_tuning.retrieve(ft_resp.id)
print(resp.status)

# View logs of the job
for event in client.fine_tuning.list_events(id=ft_resp.id).data:
    print(event.message)
```

The logs provide insights into the training process, including completion of epochs and overall progress.

Sources: [Finetuning/Finetuning_Guide.ipynb:494-546]()

## Evaluation and Comparison

After completing your continual fine-tuning, you can evaluate the performance differences between the base model, the intermediate fine-tuned models, and the final fine-tuned model:

```mermaid
flowchart TD
    A["Original Base Model"] --> B["Evaluation Metrics"]
    C["Intermediate Fine-tuned Model"] --> B
    D["Final Fine-tuned Model"] --> B
    
    B --> E["Performance Comparison"]
    E --> F["Further Fine-tuning Decisions"]
    
    subgraph "Evaluation Process"
        G["Test Dataset"] --> H["Inference with Each Model"]
        H --> I["Calculate Metrics"]
        I --> J["Compare Results"]
    end
    
    B --- G
```

Diagram: Model Evaluation and Comparison Process

Sources: [Finetuning/Finetuning_Guide.ipynb:709-796]()

### Evaluation Code Example

```python
# Generate responses from different model versions
base_model_responses = get_model_answers("base-model-name")
intermediate_model_responses = get_model_answers("intermediate-model-name")
final_model_responses = get_model_answers("final-model-name")

# Compare performance metrics
evaluation_results = compare_model_performance(
    base_model_responses,
    intermediate_model_responses,
    final_model_responses,
    reference_answers
)
```

Sources: [Finetuning/Finetuning_Guide.ipynb:777-833]()

## Use Cases for Continual Fine-tuning

Continual fine-tuning is particularly useful in the following scenarios:

1. **Progressively enhancing capabilities**: Adding new skills to a model while preserving existing ones
2. **Domain adaptation in stages**: Gradually adapting a model to multiple specialized domains
3. **Data availability constraints**: When training data becomes available incrementally over time
4. **Iterative improvement**: Based on user feedback or performance metrics from earlier versions

Sources: [Finetuning/Continual_Finetuning.ipynb:19-31]()

## Best Practices

When implementing continual fine-tuning, consider these best practices:

1. **Monitor knowledge retention**: Evaluate the model on previous tasks to ensure it maintains performance
2. **Adjust learning rates**: Use lower learning rates for later stages to prevent catastrophic forgetting
3. **Balance new and old data**: Consider including samples from previous datasets in later training stages
4. **Track performance across stages**: Compare metrics at each stage to ensure consistent improvement
5. **Manage checkpoints carefully**: Maintain a clear versioning system for your model checkpoints

Sources: [Finetuning/Continual_Finetuning.ipynb:21-31](), [Finetuning/Finetuning_Guide.ipynb:432-452]()

## Advanced Continual Fine-tuning Techniques

For more complex continual fine-tuning scenarios, you can explore:

1. **Mixed objective training**: Combining multiple training objectives in sequential stages
2. **Domain-specific adaptation**: Tailoring different stages to different domains or capabilities
3. **Combining with other methods**: Implementing continual fine-tuning with DPO (Direct Preference Optimization) or LoRA (Low-Rank Adaptation)

```mermaid
flowchart LR
    subgraph "Advanced CFT Patterns"
        A["Base Model"] --> B["Domain A Fine-tuning"]
        B --> C["Domain B Fine-tuning"]
        C --> D["Task-specific Fine-tuning"]
        D --> E["Preference Optimization"]
    end
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
```

Diagram: Advanced Continual Fine-tuning Patterns

Sources: [Finetuning/DPO_Finetuning.ipynb:18-27](), [Finetuning/Continual_Finetuning.ipynb:28-31]()

## Example: Two-Stage Fine-tuning (SFT + DPO)

A common pattern is to combine Supervised Fine-Tuning (SFT) with Direct Preference Optimization (DPO) in a continual fashion:

1. Standard Fine-Tuning (SFT): First train the model to generate responses similar to preferred examples
2. Preference Optimization (DPO): Further refine the SFT model to better distinguish between preferred and non-preferred outputs

```python
# Stage 1: SFT training
sft_training = client.fine_tuning.create(
    training_file=sft_train_file.id,
    model="base-model-name",
    n_epochs=1,
    suffix="stage1_sft",
    lora=True
)

# Stage 2: DPO training continuing from SFT model
dpo_training = client.fine_tuning.create(
    training_method='dpo',
    training_file=dpo_train_file.id,
    model=sft_training.output_name,  # Use the SFT model as starting point
    dpo_beta=0.1,
    n_epochs=1,
    suffix="stage2_dpo",
    lora=True
)
```

Sources: [Finetuning/DPO_Finetuning.ipynb:516-534](), [Finetuning/DPO_Finetuning.ipynb:700-733]()

## Conclusion

Continual fine-tuning provides a powerful approach for iteratively improving language models while maintaining previously learned capabilities. By building on prior fine-tuned checkpoints rather than starting from scratch each time, CFT offers a more efficient and effective way to enhance model performance over time. With the Together AI platform, implementing continual fine-tuning is straightforward, allowing you to progressively improve your models as new data or requirements emerge.

For specific fine-tuning techniques that can be combined with continual fine-tuning, see:
- [Direct Preference Optimization (DPO)](#3.3)
- [Long Context Fine-tuning](#3.4)
- [LoRA Fine-tuning and Inference](#3.5)

---

# Page: Direct Preference Optimization (DPO)

# Direct Preference Optimization (DPO)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Finetuning/Continual_Finetuning.ipynb](Finetuning/Continual_Finetuning.ipynb)
- [Finetuning/DPO_Finetuning.ipynb](Finetuning/DPO_Finetuning.ipynb)
- [Finetuning/Finetuning_Guide.ipynb](Finetuning/Finetuning_Guide.ipynb)
- [images/DPO_SFT_KL.png](images/DPO_SFT_KL.png)
- [images/DPO_SFT_acc.png](images/DPO_SFT_acc.png)

</details>



## Purpose and Scope

This document explains Direct Preference Optimization (DPO), a technique for aligning language models with human preferences without requiring a separate reward model. It covers how DPO works, its advantages over traditional methods like RLHF, and how to implement it using the Together AI platform. For standard supervised fine-tuning techniques, see [Fine-tuning Guide](#3.1), and for continual learning approaches, see [Continual Fine-tuning](#3.2).

## Introduction to DPO

Direct Preference Optimization (DPO) is a method for aligning language models with human preferences by training directly on pairs of responses where one is preferred over the other. Unlike traditional Reinforcement Learning from Human Feedback (RLHF), which requires training a separate reward model and using reinforcement learning, DPO simplifies the process by directly optimizing the model weights based on human preference data.

This simplified approach makes preference tuning more accessible and efficient while maintaining or improving the quality of alignment compared to more complex methods.

Sources: [Finetuning/DPO_Finetuning.ipynb:14-27]()

## DPO vs. RLHF: A Simplified Approach

Traditional RLHF involves a multi-stage process:
1. Train a supervised model
2. Collect human preferences on model outputs
3. Train a reward model on these preferences
4. Optimize the language model against this reward using reinforcement learning (typically PPO)

DPO, on the other hand, directly optimizes the model using preference data without the need for a separate reward model or complex RL algorithms, making it:
- More computationally efficient
- Simpler to implement
- Often more stable during training

### DPO Architecture

```mermaid
flowchart TD
    subgraph "RLHF Pipeline"
        A1["SFT Model"] --> B1["Reward Model Training"]
        B1 --> C1["RL Optimization with PPO"]
        D1["Human Preference Data"] --> B1
    end
    
    subgraph "DPO Pipeline"
        A2["Reference Model"] --> C2["Direct Preference Optimization"]
        D2["Human Preference Data"] --> C2
    end
    
    style RLHF fill:none,stroke:#333,stroke-width:1px
    style DPO fill:none,stroke:#333,stroke-width:1px
```

Sources: [Finetuning/DPO_Finetuning.ipynb:18-25]()

## How DPO Works

DPO directly optimizes a language model using preference data without the intermediate step of learning a reward function. The algorithm relies on a simple mathematical formulation derived from the Bradley-Terry preference model.

### Mathematical Formulation

At its core, DPO frames the preference optimization problem as a classification task. Given:
- A reference model πref
- A pair of responses (y_w, y_l) where y_w is preferred over y_l
- An input/prompt x

DPO optimizes the policy π to maximize the probability of generating preferred responses over non-preferred ones, while regularizing against the reference model to prevent excessive divergence.

### Key Parameters: DPO Beta (β)

The `dpo_beta` parameter controls how much the model can deviate from the reference behavior:

- **Lower values** (e.g., 0.1): More aggressive optimization toward preferred responses, potentially more creative outputs but higher risk of instability
- **Higher values** (e.g., 0.7): More conservative updates, staying closer to reference model behavior, greater stability but potentially less improvement

```mermaid
flowchart LR
    A["Reference Model"] --> B["DPO Training"]
    C["Human Preference Data"] --> B
    B -- "β=0.1 (aggressive)" --> D1["Optimized Model A"]
    B -- "β=0.7 (conservative)" --> D2["Optimized Model B"]
    
    style A fill:none,stroke:#333,stroke-width:1px
    style B fill:none,stroke:#333,stroke-width:1px
    style C fill:none,stroke:#333,stroke-width:1px
    style D1 fill:none,stroke:#333,stroke-width:1px
    style D2 fill:none,stroke:#333,stroke-width:1px
```

Sources: [Finetuning/DPO_Finetuning.ipynb:384-394]()

## Implementing DPO with Together AI

Together AI provides a streamlined API for implementing DPO. The process involves:
1. Preparing preference data
2. Uploading data to Together AI
3. Configuring and launching a DPO fine-tuning job
4. Monitoring training progress

### Data Preparation for DPO

Preference data for DPO must include:
- User inputs/prompts
- Preferred (chosen) responses
- Non-preferred (rejected) responses

The required format is a JSON structure with specific fields:

```
{
    "input": {
        "messages": [
            {"role": "user", "content": "..."},
        ],
    },
    "preferred_output": [
        {"role": "assistant", "content": "..."}
    ],
    "non_preferred_output": [
        {"role": "assistant", "content": "..."}
    ]
}
```

Here's how to process a dataset into this format:

```mermaid
flowchart TD
    A["Raw Dataset"] --> B["Extract Prompts"]
    A --> C["Extract Chosen Responses"]
    A --> D["Extract Rejected Responses"]
    B --> E["Format as JSON"]
    C --> E
    D --> E
    E --> F["Export as JSONL"]
    F --> G["Upload to Together AI"]
    
    style A fill:none,stroke:#333,stroke-width:1px
    style B fill:none,stroke:#333,stroke-width:1px
    style C fill:none,stroke:#333,stroke-width:1px
    style D fill:none,stroke:#333,stroke-width:1px
    style E fill:none,stroke:#333,stroke-width:1px
    style F fill:none,stroke:#333,stroke-width:1px
    style G fill:none,stroke:#333,stroke-width:1px
```

The `convert_to_preference_dataset` function handles this conversion by correctly mapping from source data to the required DPO format:

Sources: [Finetuning/DPO_Finetuning.ipynb:234-270]()

### Launching a DPO Fine-tuning Job

To start a DPO fine-tuning job with Together AI, use the `fine_tuning.create()` method with `training_method='dpo'`:

```python
dpo_training = client.fine_tuning.create(
    training_method='dpo',  # Specify DPO as training method
    dpo_beta=0.1,           # Control regularization strength
    training_file=dpo_train_file.id,
    validation_file=dpo_validation_file.id,
    model=MODEL_NAME,
    suffix="helpsteer2_dpo_training",
    n_epochs=1,
    learning_rate=1e-5,
    lora=True,              # Use LoRA for parameter-efficient fine-tuning
)
```

Sources: [Finetuning/DPO_Finetuning.ipynb:402-420]()

### Monitoring DPO Training

During DPO training, pay attention to these key metrics:

1. **Reward Accuracy** (`eval/reward/accuracy`): Percentage of times the model correctly assigns higher reward to preferred responses. Higher is better.

2. **KL Divergence** (`eval/approx. KL/rejected`, `eval/approx. KL/chosen`): Measures how much the model diverges from the reference model. Indicates the magnitude of behavioral change.

As training progresses, you typically want to see accuracy increase while KL divergence rises gradually, showing the model is learning preferences without deviating too far from its original behavior.

```mermaid
flowchart LR
    A["Start Training"] --> B["Monitor Metrics"]
    B --> C{"Evaluate Progress"}
    C -- "Good Accuracy<br/>Stable KL" --> D["Continue Training"]
    C -- "Poor Accuracy<br/>High KL" --> E["Adjust dpo_beta"]
    C -- "Good Accuracy<br/>Low KL" --> F["Decrease dpo_beta"]
    C -- "Training Complete" --> G["Evaluate Final Model"]
    
    style A fill:none,stroke:#333,stroke-width:1px
    style B fill:none,stroke:#333,stroke-width:1px
    style C fill:none,stroke:#333,stroke-width:1px
    style D fill:none,stroke:#333,stroke-width:1px
    style E fill:none,stroke:#333,stroke-width:1px
    style F fill:none,stroke:#333,stroke-width:1px
    style G fill:none,stroke:#333,stroke-width:1px
```

Sources: [Finetuning/DPO_Finetuning.ipynb:453-466]()

## Advanced DPO Implementation: Two-Stage Approach

For optimal results, a two-stage approach is often recommended:

1. **Standard Fine-Tuning (SFT)**: First train the model to generate responses similar to the preferred examples
2. **Preference Optimization (DPO)**: Further refine the model to better distinguish between preferred and non-preferred outputs

This combined approach typically yields better results than applying DPO directly to a base model.

### DPO Two-Stage Pipeline

```mermaid
flowchart TD
    A["Base Model"] --> B["SFT Training<br/>(Using Preferred Responses)"]
    B --> C["SFT Model"]
    C --> D["DPO Training<br/>(Using Preference Pairs)"]
    E["Preferred Responses Dataset"] --> B
    F["Preference Pairs Dataset"] --> D
    D --> G["Final Aligned Model"]
    
    style A fill:none,stroke:#333,stroke-width:1px
    style B fill:none,stroke:#333,stroke-width:1px
    style C fill:none,stroke:#333,stroke-width:1px
    style D fill:none,stroke:#333,stroke-width:1px
    style E fill:none,stroke:#333,stroke-width:1px
    style F fill:none,stroke:#333,stroke-width:1px
    style G fill:none,stroke:#333,stroke-width:1px
```

To implement this approach:

1. Convert preference data to SFT format (using only the preferred responses)
2. Perform standard fine-tuning with this data
3. Use the resulting model as the starting point for DPO fine-tuning

Sources: [Finetuning/DPO_Finetuning.ipynb:516-529]()

## Use Cases for DPO

DPO is particularly valuable for:

1. **Helpfulness & Quality Alignment**: Training models to produce more helpful and higher-quality responses (as shown with the HelpSteer2 dataset)

2. **Reducing Harmful Content**: Aligning models to avoid generating harmful, toxic, or misleading content

3. **Style & Tone Adjustment**: Aligning models to adopt specific communication styles or tones

4. **Domain-Specific Alignment**: Tuning models to match preferences of experts in specific domains (e.g., medical, legal, technical)

## Inference with DPO-tuned Models

After DPO fine-tuning, the model can be used like any other model on the Together AI platform:

```python
response = client.chat.completions.create(
    model = finetuned_model_name,  # The name of your DPO-tuned model
    messages=[
        {
            "role": "user",
            "content": user_prompt,
        }
    ]
)
```

### Serverless LoRA Inference

For parameter-efficient fine-tuning with LoRA, Together AI supports serverless LoRA inference, allowing you to use your DPO-tuned model without deploying a dedicated endpoint.

Sources: [Finetuning/DPO_Finetuning.ipynb:476-510]()

## Comparison of Fine-tuning Methods

| Method | Description | Advantages | Disadvantages |
|--------|-------------|------------|--------------|
| Standard Fine-tuning (SFT) | Training on high-quality examples | Simple implementation<br>Good for task adaptation | No explicit preference learning<br>Requires high-quality data |
| RLHF | Training a reward model + RL optimization | Highly effective for alignment<br>Industry standard | Complex implementation<br>Computationally expensive |
| DPO | Direct optimization on preference pairs | Simpler than RLHF<br>More efficient | Still requires preference data<br>Sensitive to hyperparameters |
| Continual Fine-tuning | Sequential training on multiple datasets | Preserves earlier skills<br>Incremental improvement | Can be complex to manage |

Sources: [Finetuning/Finetuning_Guide.ipynb:15-27](), [Finetuning/DPO_Finetuning.ipynb:18-25](), [Finetuning/Continual_Finetuning.ipynb:19-32]()

## Best Practices for DPO

1. **Start with a strong base model**: The better your base or SFT model, the better the results from DPO.

2. **Use high-quality preference data**: Ensure your preference pairs genuinely reflect human preferences and are consistent.

3. **Monitor KL divergence**: Too much divergence from the reference model can lead to instability or degeneration.

4. **Tune the `dpo_beta` parameter**: Start with the default (0.1) and adjust based on training dynamics.

5. **Consider the two-stage approach**: For best results, start with SFT before applying DPO.

6. **Evaluate comprehensively**: Test your model on diverse prompts, not just those similar to your training data.

## Integration with Together AI Platform

DPO fine-tuning is fully integrated into the Together AI platform, allowing you to use the same workflow as standard fine-tuning with just a few additional parameters.

```mermaid
flowchart TD
    A["Prepare Preference Dataset"] --> B["Upload to Together AI"]
    B --> C["Configure DPO Parameters"]
    C --> D["Launch Fine-tuning Job"]
    D --> E["Monitor Training"]
    E --> F["Deploy Model"]
    F --> G["Inference"]
    
    style A fill:none,stroke:#333,stroke-width:1px
    style B fill:none,stroke:#333,stroke-width:1px
    style C fill:none,stroke:#333,stroke-width:1px
    style D fill:none,stroke:#333,stroke-width:1px
    style E fill:none,stroke:#333,stroke-width:1px
    style F fill:none,stroke:#333,stroke-width:1px
    style G fill:none,stroke:#333,stroke-width:1px
```

Together AI supports:
- Serverless LoRA inference for DPO-tuned models
- Training visualization through integration with Weights & Biases
- Simple API for launching and monitoring DPO jobs
- Dedicated endpoints for deployed models

Sources: [Finetuning/DPO_Finetuning.ipynb:402-420](), [Finetuning/DPO_Finetuning.ipynb:476-510]()

## Conclusion

Direct Preference Optimization (DPO) provides an efficient, simplified approach to aligning language models with human preferences. By eliminating the need for a separate reward model and complex reinforcement learning algorithms, DPO makes preference-based fine-tuning more accessible while maintaining or improving alignment quality.

The Together AI platform offers a streamlined implementation of DPO, enabling developers to easily align models with human preferences for a wide range of applications.

---

# Page: Long Context Fine-tuning

# Long Context Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LongContext_Finetuning_RepetitionTask.ipynb](LongContext_Finetuning_RepetitionTask.ipynb)
- [Summarization_LongContext_Finetuning.ipynb](Summarization_LongContext_Finetuning.ipynb)

</details>



## Purpose and Scope

This document covers techniques and methods for fine-tuning language models to handle longer contexts effectively. While most standard language models work well with contexts up to 32,000 tokens, their performance often degrades with longer contexts. Long context fine-tuning addresses these limitations, focusing on tasks that require understanding and processing lengthy documents, such as repetition tasks and summarization.

For standard fine-tuning approaches, see [Fine-tuning Guide](#3.1). For training models to generate responses based on user preferences, see [Direct Preference Optimization (DPO)](#3.3).

## Introduction to Long Context Fine-tuning

Long context fine-tuning is a specialized fine-tuning approach targeted at improving model performance on tasks involving lengthy input sequences. Despite Large Language Models (LLMs) having theoretical context windows of 32k-128k tokens, they often struggle with efficiently utilizing the full context length, exhibiting degraded performance on tasks requiring information recall from early parts of the context or maintaining coherence across long documents.

```mermaid
flowchart TD
    A["Standard LLM
    (e.g., Llama 3.1 8B)"] --> B["Long Context Issues"]
    B --> C1["Repetition Failures"]
    B --> C2["Poor Summarization"]
    B --> C3["Information Retrieval Degradation"]
    
    A --> D["Long Context Fine-tuning"]
    D --> E1["Task-specific Training Data"]
    D --> E2["Context-aware Tasks"]
    D --> E3["Parameter-efficient Methods"]
    
    E1 & E2 & E3 --> F["Fine-tuned LLM"]
    F --> G1["Improved Repetition"]
    F --> G2["Better Summarization"]
    F --> G3["Enhanced Information Retrieval"]
```

Sources: [LongContext_Finetuning_RepetitionTask.ipynb:20-38](), [Summarization_LongContext_Finetuning.ipynb:20-34]()

## Key Challenges in Long Context Processing

Despite advances in model architecture and training, LLMs face several challenges when processing long contexts:

1. **Attention Mechanism Limitations**: The attention mechanism in transformer-based models struggles with very long sequences, leading to:
   - Difficulty recalling information from the beginning of lengthy documents
   - Computational complexity increases quadratically with sequence length
   - Attention dilution over very long contexts

2. **Task-specific Degradation**: Models trained on standard mixed-length data often show specific forms of degradation:
   - Inability to repeat sequences verbatim (induction head failures)
   - Poor summarization quality for lengthy documents
   - Decreased performance in information extraction tasks

Sources: [LongContext_Finetuning_RepetitionTask.ipynb:24-32](), [Summarization_LongContext_Finetuning.ipynb:24-27]()

## Example Tasks for Long Context Fine-tuning

Long context fine-tuning typically focuses on two representative tasks that demonstrate different aspects of context handling:

### Repetition Task

The repetition task tests a model's ability to recall and reproduce specific information from long input sequences. Despite appearing simple, this task challenges models' attention mechanisms over long contexts.

```mermaid
graph TD
    A["Long Document
    (32k-128k tokens)"] --> B["Prompt: 
    Return last K words 
    from this text"]
    B --> C["Baseline LLM"]
    B --> D["Fine-tuned LLM"]
    C --> E["Poor Performance
    (37% accuracy)"]
    D --> F["Improved Performance
    (81% accuracy)"]
    
    G["Dataset Creation"] --> H["Extract documents
    from fineweb-edu"]
    H --> I["Filter for
    64k-128k token docs"]
    I --> J["Create repetition tasks
    with random K (1-100)"]
    J --> K["Split into
    train/test sets"]
```

In this task:
1. The model is given a document ranging from 32k to 128k tokens
2. The model is instructed to repeat the last K words (where K is a random number between 1-100)
3. Performance is evaluated using Levenshtein distance to measure the similarity between the model's output and the correct sequence

Baseline models often struggle with this task, achieving only 37% accuracy, while fine-tuned models can reach up to 81% accuracy, demonstrating significant improvement.

Sources: [LongContext_Finetuning_RepetitionTask.ipynb:32-38](), [LongContext_Finetuning_RepetitionTask.ipynb:222-231](), [LongContext_Finetuning_RepetitionTask.ipynb:782-787]()

### Summarization Task

The summarization task evaluates a model's ability to comprehend and condense long documents, requiring both global understanding and selective focus on key information.

```mermaid
graph TD
    A["Long Document
    (32k-128k tokens)"] --> B["Summarization Task"]
    B --> C["Standard LLM"]
    B --> D["Fine-tuned LLM"]
    C --> E["Limited Summary Quality
    (ROUGE: ~21.6)"]
    D --> F["Improved Summary Quality
    (ROUGE: ~24.0)"]
    
    G["Dataset Sources"] --> H1["Synthetic dataset
    (Llama 3.1 405B generated)"]
    G --> H2["GovReport dataset
    (government reports + summaries)"]
    
    H1 & H2 --> I["Fine-tuning Data"]
```

This task requires the model to:
1. Process and understand complete documents of 32k-128k tokens
2. Identify the most important information
3. Generate a coherent, comprehensive summary

Evaluation typically uses ROUGE scores, with fine-tuned models showing approximately 2-3 point improvements over baseline models.

Sources: [Summarization_LongContext_Finetuning.ipynb:20-34](), [Summarization_LongContext_Finetuning.ipynb:98-104](), [Summarization_LongContext_Finetuning.ipynb:421-432]()

## Fine-tuning Process

The process for long context fine-tuning follows these key steps:

### Data Preparation

```mermaid
flowchart TD
    A["Dataset Selection"] --> B1["Web-based Content
    (e.g., FineWeb)"]
    A --> B2["Domain-specific Data
    (e.g., GovReport)"]
    
    B1 & B2 --> C["Document Filtering"]
    C --> D1["Length Filtering
    (32k-128k tokens)"]
    C --> D2["Quality Filtering
    (high-quality content)"]
    
    D1 & D2 --> E["Task Definition"]
    E --> F1["Repetition Tasks"]
    E --> F2["Summarization Tasks"]
    
    F1 & F2 --> G["Dataset Creation"]
    G --> H["Training/Test Split"]
```

For repetition tasks:
- Documents are extracted from datasets like FineWeb
- Filtered for appropriate token length (32k-128k)
- Prompts are generated asking for the last K words

For summarization tasks:
- High-quality documents with corresponding summaries are selected
- Data from GovReport provides examples of professional summaries
- Synthetic data can be generated using larger models

Sources: [LongContext_Finetuning_RepetitionTask.ipynb:126-149](), [LongContext_Finetuning_RepetitionTask.ipynb:223-253](), [Summarization_LongContext_Finetuning.ipynb:98-104]()

### Fine-tuning Configuration

The optimal configuration for long context fine-tuning includes:

```mermaid
flowchart LR
    A["Fine-tuning Setup"] --> B["Model Selection"]
    B --> C1["Base Model
    (e.g., Llama 3.1 8B)"]
    
    A --> D["Training Configuration"]
    D --> D1["Learning Rate: 4e-5 to 7e-5"]
    D --> D2["Epochs: 1-4"]
    D --> D3["Batch Size: max"]
    D --> D4["Parameter-efficient Methods"]
    D4 --> D4a["LoRA (r=32, alpha=64)"]
    
    A --> E["Infrastructure"]
    E --> E1["A100 GPUs"]
    E --> E2["Together AI Platform"]
```

Key configuration details:
- Models like Llama 3.1 8B with 32k context support are commonly used
- Parameter-efficient methods like LoRA are effective
- Learning rates between 4e-5 and 7e-5 work well
- Training typically requires only 1-4 epochs

Sources: [LongContext_Finetuning_RepetitionTask.ipynb:696-708](), [Summarization_LongContext_Finetuning.ipynb:155-173]()

### Fine-tuning API Implementation

Fine-tuning with the Together AI platform is implemented using a straightforward API approach:

```python
# Example fine-tuning job submission
response = client.fine_tuning.create(
  training_file = file_id,
  model = 'meta-llama/Meta-Llama-3.1-8B-32k-Instruct-Reference',
  n_epochs = 1,
  n_checkpoints = 1,
  batch_size = "max",
  learning_rate = 7e-5,
  suffix = 'long-context-finetune',
  wandb_api_key = WANDB_API_KEY,
  lora=True,
)
```

For summarization tasks, additional LoRA parameters may be specified:

```python
# Additional LoRA parameters for summarization tasks
lora_r=32,
lora_alpha=64,
lora_dropout=0.05,
```

Sources: [LongContext_Finetuning_RepetitionTask.ipynb:696-708](), [Summarization_LongContext_Finetuning.ipynb:155-173]()

## Deployment and Evaluation

### Model Deployment

After fine-tuning, models need to be deployed for evaluation and use:

```mermaid
flowchart TD
    A["Fine-tuned Model"] --> B["Model Deployment"]
    B --> C["Dedicated Endpoint"]
    C --> D["Hardware Selection
    (e.g., A100-80GB GPU)"]
    
    D --> E["Deployment Configuration"]
    E --> F["Inference Parameters
    (temperature, max_tokens)"]
    
    F --> G["Testing Interface"]
    G --> H["API Access"]
```

The Together AI platform provides a straightforward deployment process through the dashboard:
1. Navigate to Models section
2. Select the fine-tuned model
3. Click Deploy
4. Choose appropriate hardware (typically A100-80GB GPU)
5. Configure inference parameters

Sources: [LongContext_Finetuning_RepetitionTask.ipynb:721-724](), [Summarization_LongContext_Finetuning.ipynb:217-222]()

### Evaluation Methods

Different evaluation metrics are used for each task type:

For repetition tasks:
- **Levenshtein Distance**: Measures the minimum number of single-character edits required to change one string into another
- **Ratio Calculation**: `1 - (levenshtein_distance / (len1 + len2))` to produce a score between 0 and 1, with higher scores indicating better performance
- **Output Length Difference**: Measuring the absolute difference between expected and actual output lengths

For summarization tasks:
- **ROUGE Scores**: Particularly ROUGE-L, measuring the longest common subsequence between generated and reference summaries
- **Visual Inspection**: Manual review of summary quality and content coverage

Sources: [LongContext_Finetuning_RepetitionTask.ipynb:446-472](), [LongContext_Finetuning_RepetitionTask.ipynb:482-486](), [Summarization_LongContext_Finetuning.ipynb:329-356](), [Summarization_LongContext_Finetuning.ipynb:396-409]()

### Performance Results

Testing shows significant improvements after fine-tuning for both tasks:

#### Repetition Task Results

| Model | Accuracy Score | Length Difference |
|-------|----------------|-------------------|
| Llama 3.1 70B (baseline) | 0.37 | 103.44 |
| Llama 3.1 8B (fine-tuned) | 0.81 | 15.08 |

The fine-tuned 8B model outperforms the much larger 70B model that hasn't been fine-tuned for long context tasks, demonstrating that specialized fine-tuning is more important than raw model size for these tasks.

Sources: [LongContext_Finetuning_RepetitionTask.ipynb:560-565](), [LongContext_Finetuning_RepetitionTask.ipynb:752-758](), [LongContext_Finetuning_RepetitionTask.ipynb:784-788]()

#### Summarization Task Results

| Model | Dataset | ROUGE-L Score |
|-------|---------|---------------|
| Baseline 8B | Synthetic | 21.56 |
| Fine-tuned 8B | Synthetic | 23.55 |
| Baseline 8B | GovReport | 21.66 |
| Fine-tuned 8B | GovReport | 24.05 |

Fine-tuning produces a consistent ~2-3 point improvement in ROUGE scores across different datasets, indicating better summary quality.

Sources: [Summarization_LongContext_Finetuning.ipynb:421-432](), [Summarization_LongContext_Finetuning.ipynb:565-577]()

## Best Practices and Recommendations

Based on the experimental results, the following best practices are recommended for long context fine-tuning:

1. **Task-specific Data Creation**:
   - Create datasets that specifically target long context challenges
   - Include examples with varying context lengths within the target range
   - For repetition tasks, vary the amount of text to be repeated
   - For summarization, include diverse document types and lengths

2. **Model Selection**:
   - Start with models that already support the target context length (e.g., Llama 3.1 8B with 32k context)
   - Smaller models fine-tuned for specific long-context tasks often outperform larger general models

3. **Fine-tuning Configuration**:
   - Use parameter-efficient methods like LoRA to reduce computational requirements
   - Apply moderate learning rates (4e-5 to 7e-5) to avoid catastrophic forgetting
   - Even a single epoch of training can produce significant improvements
   - Monitor training using tools like Weights & Biases for early stopping

4. **Evaluation Strategy**:
   - Use task-appropriate metrics (Levenshtein for repetition, ROUGE for summarization)
   - Compare performance across different context lengths
   - Conduct both automated and manual evaluation of outputs

Sources: [LongContext_Finetuning_RepetitionTask.ipynb:434-439](), [LongContext_Finetuning_RepetitionTask.ipynb:782-788](), [Summarization_LongContext_Finetuning.ipynb:565-577]()

## Conclusion

Long context fine-tuning provides significant improvements for models working with lengthy documents, addressing limitations in standard pre-trained models. The examples presented—repetition and summarization tasks—demonstrate that even relatively small models can be effectively fine-tuned to handle long contexts, achieving performance that exceeds much larger baseline models.

For users working with long documents, investing in domain-specific fine-tuning yields substantial benefits and can be achieved with reasonable computational resources using parameter-efficient techniques like LoRA on the Together AI platform.

---

# Page: LoRA Fine-tuning and Inference

# LoRA Fine-tuning and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Flux_LoRA_Inference.ipynb](Flux_LoRA_Inference.ipynb)
- [LoRA_Finetuning&Inference.ipynb](LoRA_Finetuning&Inference.ipynb)
- [datasets/small_coqa_10.jsonl](datasets/small_coqa_10.jsonl)
- [images/lora.png](images/lora.png)
- [images/lora_pandas.png](images/lora_pandas.png)

</details>



## Introduction

This document provides technical documentation for Low-Rank Adaptation (LoRA) fine-tuning and inference using the Together AI platform. LoRA is a parameter-efficient fine-tuning technique that significantly reduces computational requirements while maintaining model performance. 

This guide covers:
- How LoRA works and its benefits
- Setting up and running LoRA fine-tuning jobs
- Performing inference with LoRA adapters
- Swapping between multiple LoRA adapters

For standard fine-tuning approaches, see [Fine-tuning Guide](#3.1).

Sources: [LoRA_Finetuning&Inference.ipynb:9-39]()

## How LoRA Works

LoRA is a fine-tuning technique that adds a small number of trainable parameters alongside the original model weights rather than updating all model parameters. This approach significantly reduces the computational cost and memory requirements of fine-tuning.

```mermaid
flowchart LR
    subgraph "LoRA Architecture"
        direction TB
        A["Original Model Parameters"] --> C["Original Output"]
        B["Low-Rank Matrices (LoRA Parameters)"] --> D["LoRA Output"]
        C --> E["+ Combined Output"]
        D --> E
    end

    subgraph "Traditional Fine-tuning"
        F["All Model Parameters Updated"] --> G["Output"]
    end
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
```

### Key Features

- **Parameter Efficiency**: Instead of updating all model parameters (which can be billions), LoRA only trains a small set of adapter matrices
- **Storage Efficiency**: LoRA adapters are typically a fraction of the size of a fully fine-tuned model
- **Fast Inference**: Enables quick swapping between different fine-tuned versions of the same base model
- **Reduced Training Time**: Training converges faster due to fewer parameters

Sources: [LoRA_Finetuning&Inference.ipynb:19-39]()

## LoRA Fine-tuning Process

The fine-tuning process with LoRA consists of the following steps:

```mermaid
flowchart TB
    A["Prepare Dataset"] --> B["Upload Dataset to Together AI"]
    B --> C["Configure Fine-tuning Job"]
    C --> D["Set LoRA Parameters"]
    D --> E["Execute Fine-tuning"]
    E --> F["Monitor Training Progress"]
    F --> G["Retrieve Fine-tuned Adapter"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
```

### Dataset Preparation

To perform LoRA fine-tuning, you first need to prepare a training dataset in a compatible format. The Together AI platform supports JSONL files containing conversational or instructional data.

Sources: [LoRA_Finetuning&Inference.ipynb:95-127](), [datasets/small_coqa_10.jsonl:1-4]()

### Uploading Dataset

Upload your dataset to the Together AI platform using the Together API client:

```python
train_file_resp = client.files.upload("datasets/small_coqa_10.jsonl", check=True)
```

Sources: [LoRA_Finetuning&Inference.ipynb:122-127]()

### Fine-tuning Configuration

Configure your LoRA fine-tuning job by specifying the following parameters:

```python
ft_resp = client.fine_tuning.create(
    training_file = train_file_resp.id,
    model = 'meta-llama/Llama-3.2-1B-Instruct',
    train_on_inputs = "auto",
    n_epochs = 3,
    n_checkpoints = 1,
    wandb_api_key = WANDB_API_KEY,
    lora = True,  # Enable LoRA fine-tuning
    warmup_ratio = 0,
    learning_rate = 1e-5,
    suffix = 'fine-tune-name',
)
```

Key parameters for LoRA fine-tuning:
- `model`: Base model to fine-tune
- `lora`: Set to `True` to enable LoRA fine-tuning
- `learning_rate`: Learning rate for the training process
- `n_epochs`: Number of epochs to train for

Sources: [LoRA_Finetuning&Inference.ipynb:149-164]()

### Monitoring and Output

After initiating the fine-tuning job, you can monitor progress through the Together AI web interface or API. Once complete, the fine-tuned adapter will have a name in the format:

```
username/base-model-name-suffix-identifier
```

For example: `username/Llama-3.2-1B-Instruct-fine-tune-name-12345678`

Sources: [LoRA_Finetuning&Inference.ipynb:168-193]()

## LoRA Inference

There are two ways to perform inference with a LoRA-fine-tuned model:

1. Using the adapter-specific endpoint
2. Swapping between multiple adapters during inference

```mermaid
flowchart LR
    A["Client"] --> B["LoRA Adapter Request"]
    B --> C["Together API"]
    C --> D["Base Model + LoRA Parameters"]
    D --> E["Inference Result"]
    E --> A
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
```

### Basic LoRA Inference

To perform inference with your fine-tuned LoRA adapter:

```python
model_name = ft_resp.output_name  # From fine-tuning response
user_prompt = "What is the capital of France?"

response = client.chat.completions.create(
    model = model_name + '-adapter',  # Append '-adapter' to the model name
    messages=[
        {
            "role": "user",
            "content": user_prompt,
        }
    ],
    max_tokens=124,
    temperature=0.7,
)
```

When making an inference request, append `-adapter` to the model name to use the LoRA adapter.

Sources: [LoRA_Finetuning&Inference.ipynb:199-238]()

## Swapping Between Multiple LoRA Adapters

One of the key advantages of LoRA is the ability to quickly swap between different adapters at inference time, allowing for different behaviors without loading separate full models.

```mermaid
flowchart TB
    A["Base Language Model"] --> B["Adapter Selection"]
    B --> C["LoRA Adapter 1"]
    B --> D["LoRA Adapter 2"]
    B --> E["LoRA Adapter 3"]
    C --> F["Combined Model 1"]
    D --> G["Combined Model 2"]
    E --> H["Combined Model 3"]
    F --> I["Inference Results"]
    G --> I
    H --> I
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
    style I fill:white,stroke:black
```

### Using Multiple Adapters

To loop through different LoRA adapters with the same prompt:

```python
# List of LoRA fine-tunes
LoRA_adapters = [
    "username/model-name-adapter1",
    "username/model-name-adapter2",
    "username/model-name-adapter3"
]

# Loop over different LoRA fine-tunes and call with same query
for adapter in LoRA_adapters:
    response = client.chat.completions.create(
        model = adapter,
        messages=[
            {
                "role": "user",
                "content": "Your prompt here",
            }
        ],
        max_tokens=124,
        temperature=0.7,
    )
    print(f"Response from {adapter}:\n")
    print(response.choices[0].message.content)
```

This allows you to compare the behavior of different fine-tuned versions of the same model on the same input.

Sources: [LoRA_Finetuning&Inference.ipynb:246-333]()

## LoRA for Image Generation (FLUX)

LoRA can also be used for fine-tuning image generation models such as FLUX. This section covers how to use LoRA with image generation models on the Together AI platform.

```mermaid
flowchart TB
    A["FLUX Base Model"] --> B["Image Generation Request"]
    B --> C["LoRA Selection"]
    C --> D["Single LoRA Adapter"] 
    C --> E["Multiple LoRA Adapters"]
    D --> F["Apply Scaling"]
    E --> G["Apply Scaling Per Adapter"]
    F --> H["Image Generation"]
    G --> H
    H --> I["Generated Image"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
    style I fill:white,stroke:black
```

### Trigger Words

Many LoRA fine-tunes for image generation models require specific "trigger words" in the prompt to activate the style or features of the fine-tune. These trigger words are typically documented with the fine-tune.

For example, a tarot card style LoRA might require the trigger phrase `in the style of TOK a trtcrd tarot style` to properly activate.

Sources: [Flux_LoRA_Inference.ipynb:163-172]()

### Combining Multiple LoRA Adapters

For image generation, you can combine multiple LoRA adapters to achieve complex effects. Each adapter can have a different scale value to control its influence on the final image:

```python
def generate_image(
    prompt: str,
    lora1: str,
    scale1: float = 1.0,
    lora2: Optional[str] = None, 
    scale2: Optional[float] = 1.0
) -> str:
    # Build LoRA configurations
    lora_config: List[LoraConfig] = [LoraConfig(path=lora1, scale=scale1)]
    
    if lora2:
        lora_config.append(LoraConfig(path=lora2, scale=scale2))

    # Convert LoraConfig objects to dictionaries
    image_loras = [{"path": lora.path, "scale": lora.scale} for lora in lora_config]

    response = client.images.generate(
        prompt=prompt,
        model="black-forest-labs/FLUX.1-dev-lora",
        width=1024,
        height=768,
        steps=28,
        n=1,
        response_format="url",
        image_loras=image_loras
    )
    
    return response.data[0].url
```

Key parameters for LoRA image generation:
- `lora1`, `lora2`: Paths to LoRA adapter files
- `scale1`, `scale2`: Scale factors to control the influence of each adapter (typically 0.3-1.2)
- `image_loras`: List of LoRA configurations passed to the model

Sources: [Flux_LoRA_Inference.ipynb:73-129]()

### LoRA Scaling

The `scale` parameter determines the strength of each LoRA adapter's influence on the generated image:

- Values of 0.3-1.2 typically produce good results
- Higher values increase the adapter's effect
- Negative values can invert or counter certain effects (for some adapters)

For example, to generate an image using multiple LoRA adapters with different scales:

```python
generated_image = generate_image(
    prompt="a subject description with trigger words",
    lora1="https://huggingface.co/path/to/first-lora",
    scale1=1.0,
    lora2="https://huggingface.co/path/to/second-lora",
    scale2=0.8
)
```

Sources: [Flux_LoRA_Inference.ipynb:205-245]()

## External LoRA Adapters

The Together AI platform supports using LoRA adapters from external sources such as Hugging Face. This allows you to leverage community-created fine-tunes.

Sources: [LoRA_Finetuning&Inference.ipynb:339-344](), [Flux_LoRA_Inference.ipynb:31-46]()

## Best Practices

When working with LoRA fine-tuning and inference:

1. **Training Data Quality**: Ensure your training data is high-quality and representative of your target task
2. **Hyperparameter Tuning**: Experiment with learning rates, epoch counts, and LoRA-specific parameters
3. **Adapter Management**: Maintain a clear naming scheme for your adapters to track different experiments
4. **Inference Optimization**: The first inference with a LoRA adapter might be slower; subsequent calls will be faster
5. **Trigger Words**: When using image generation LoRAs, make sure to include the appropriate trigger words

Sources: [LoRA_Finetuning&Inference.ipynb:246-333](), [Flux_LoRA_Inference.ipynb:163-172]()

---

# Page: Multiturn Conversation Fine-tuning

# Multiturn Conversation Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Multiturn_Conversation_Finetuning.ipynb](Multiturn_Conversation_Finetuning.ipynb)
- [images/CoQA.png](images/CoQA.png)
- [images/conversation.png](images/conversation.png)
- [images/deploy_CFT.png](images/deploy_CFT.png)
- [images/ft_model.png](images/ft_model.png)
- [images/repetition_task.png](images/repetition_task.png)
- [images/wandb_model.png](images/wandb_model.png)

</details>



## Purpose and Scope

This guide demonstrates how to fine-tune language models specifically for multi-turn conversations using the CoQA (Conversational Question Answering) dataset. By following this approach, you can significantly improve your model's ability to maintain context and generate coherent responses across multiple conversation turns.

For more general fine-tuning approaches, see [Fine-tuning Guide](#3.1). For parameter-efficient fine-tuning techniques, see [LoRA Fine-tuning and Inference](#3.5).

Sources: [Multiturn_Conversation_Finetuning.ipynb:19-27]()

## Understanding Multiturn Conversation Fine-tuning

Multiturn conversation fine-tuning addresses a common limitation in large language models: their ability to track context and maintain coherence across multiple back-and-forth exchanges. This technique is particularly valuable for applications like:

- Customer support chatbots
- Virtual assistants
- Educational dialogue systems
- Interactive storytelling applications

The approach uses training data that explicitly captures the interdependencies between questions and answers in a conversation thread.

### The CoQA Dataset

CoQA (Conversational Question Answering) is a large-scale dataset designed for building conversational question answering systems. Key characteristics include:

- 127,000+ questions with answers collected from 8,000+ conversations
- Questions and answers created by pairs of crowdworkers chatting about a text passage
- Contains challenging conversational phenomena including coreference and pragmatic reasoning
- Covers multiple domains: Wikipedia, news, fiction, and more

The goal of CoQA is to measure a model's ability to understand a text passage and correctly answer a series of interconnected questions that appear in a conversation.

Sources: [Multiturn_Conversation_Finetuning.ipynb:19-27](), [Multiturn_Conversation_Finetuning.ipynb:74-86]()

## Multiturn Conversation Fine-tuning Process

### Diagram: Multiturn Conversation Fine-tuning Pipeline

```mermaid
graph TD
    A["CoQA Dataset"] --> B["Data Preparation"]
    B --> C["Fine-tuning Job Setup"]
    C --> D["Fine-tuning Execution"]
    D --> E["Model Evaluation"]
    E --> F["Model Deployment"]

    subgraph "Data Preparation Process"
        B1["Load CoQA Dataset"] --> B2["Extract Story & QA Pairs"]
        B2 --> B3["Format as Conversation JSONL"]
        B3 --> B4["Upload to Together AI Platform"]
    end

    subgraph "Fine-tuning Configuration"
        C1["Select Base Model"] --> C
        C2["Configure Hyperparameters"] --> C
        C3["Enable LoRA for Efficiency"] --> C
    end

    subgraph "Evaluation Process"
        E1["Generate Model Responses"] --> E
        E2["Calculate F1 Score"] --> E
        E3["Calculate Exact Match"] --> E
    end
```

Sources: [Multiturn_Conversation_Finetuning.ipynb:41-45](), [Multiturn_Conversation_Finetuning.ipynb:54-59](), [Multiturn_Conversation_Finetuning.ipynb:647-664]()

## Step 1: Data Preparation

The first step involves loading and preparing the CoQA dataset into a format suitable for conversation fine-tuning.

### Understanding the CoQA Data Structure

The CoQA dataset has a specific structure that needs to be transformed into a conversation format:

```mermaid
graph TD
    A["CoQA Dataset Entry"] --> B["story"]
    A --> C["questions"]
    A --> D["answers"]
    
    B["story: Text passage the conversation is about"]
    C["questions: List of questions asked sequentially"]
    D["answers: Dictionary with 'input_text' list of answers"]
    
    E["Conversion Process"] --> F["Conversation Format"]
    
    F --> G["system: Contains story context"]
    F --> H["user: Contains first question"]
    F --> I["assistant: Contains first answer"]
    F --> J["user: Contains second question"]
    F --> K["assistant: Contains second answer"]
    F --> L["...and so on"]
```

Sources: [Multiturn_Conversation_Finetuning.ipynb:89-101]()

### Loading the Dataset

First, load the CoQA dataset using the Hugging Face datasets library:

[Multiturn_Conversation_Finetuning.ipynb:67-69]()

### Formatting Data for Fine-tuning

The CoQA dataset must be converted to a conversational format suitable for Together AI's fine-tuning API. This requires structuring the data as a series of messages with alternating "user" and "assistant" roles, and a "system" message containing the context.

The following mapping function transforms each CoQA example into the required format:

[Multiturn_Conversation_Finetuning.ipynb:448-487]()

This function processes each CoQA example by:
1. Creating a system message with the story context
2. For each question-answer pair, adding a user message with the question
3. Following each question with an assistant message containing the answer

The result is a conversation format that follows this structure:

```json
{
  "messages": [
    {"role": "system", "content": "Read the story and extract answers for the questions.\nStory: {...}"},
    {"role": "user", "content": "Question 1"},
    {"role": "assistant", "content": "Answer 1"},
    {"role": "user", "content": "Question 2"},
    {"role": "assistant", "content": "Answer 2"},
    ...
  ]
}
```

Sources: [Multiturn_Conversation_Finetuning.ipynb:420-437](), [Multiturn_Conversation_Finetuning.ipynb:448-487]()

### Processing and Saving the Dataset

The formatted dataset is then processed and saved as a JSONL file:

[Multiturn_Conversation_Finetuning.ipynb:498-529]()

The resulting JSONL file contains all the conversational examples needed for fine-tuning.

Sources: [Multiturn_Conversation_Finetuning.ipynb:498-529](), [Multiturn_Conversation_Finetuning.ipynb:576-583]()

## Step 2: Fine-tuning Configuration and Execution

### Uploading the Dataset

First, upload the prepared JSONL file to the Together AI platform:

[Multiturn_Conversation_Finetuning.ipynb:638-642]()

### Fine-tuning Job Configuration

Configure the fine-tuning job with appropriate parameters:

[Multiturn_Conversation_Finetuning.ipynb:651-664]()

Key parameters for multiturn conversation fine-tuning:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `model` | 'meta-llama/Meta-Llama-3.1-8B-Instruct-Reference' | Base model to fine-tune |
| `train_on_inputs` | "auto" | Whether to train on input tokens |
| `n_epochs` | 3 | Number of training epochs |
| `n_checkpoints` | 1 | Number of checkpoints to save |
| `lora` | True | Enables parameter-efficient LoRA fine-tuning |
| `warmup_ratio` | 0 | Ratio of steps for learning rate warmup |
| `learning_rate` | 1e-5 | Learning rate for training |

Using LoRA (Low-Rank Adaptation) enables more efficient fine-tuning by focusing on a small subset of parameters while maintaining performance.

Sources: [Multiturn_Conversation_Finetuning.ipynb:651-664]()

### Monitoring Fine-tuning Progress

After submitting the fine-tuning job, you can monitor its progress through:

1. The Together AI dashboard
2. Weights & Biases (W&B) integration if enabled with `wandb_api_key`

The fine-tuning process typically takes several hours depending on dataset size and model.

Sources: [Multiturn_Conversation_Finetuning.ipynb:669-677]()

## Step 3: Model Deployment and Evaluation

### Deploying the Fine-tuned Model

Once fine-tuning completes, deploy the model as a dedicated endpoint:

1. Access the model through the Together AI dashboard
2. Select "Deploy" for your fine-tuned model
3. Choose appropriate hardware (e.g., A100-80GB GPU)
4. Configure instance settings
5. Launch the deployment

The deployed model will receive a unique endpoint URL that can be used for inference.

Sources: [Multiturn_Conversation_Finetuning.ipynb:803-808]()

### Evaluation Process

Evaluate the fine-tuned model's performance on conversation tasks using two key metrics:

1. **Exact Match (EM)**: Requires the prediction to exactly match one of the ground truth answers
2. **F1 Score**: Measures word overlap between predicted and ground truth answers (primary metric as it handles partial correctness better)

```mermaid
graph LR
    A["Evaluation Process"] --> B["Generate Predictions"]
    B --> C["Calculate Metrics"]
    C --> D["Compare Performance"]
    
    subgraph "Prediction Generation"
        B1["Load Validation Set"] --> B
        B2["Run Model Inference"] --> B
        B3["Collect Predicted Answers"] --> B
    end
    
    subgraph "Metric Calculation"
        C1["Calculate Exact Match"] --> C
        C2["Calculate F1 Score"] --> C
    end
    
    subgraph "Performance Analysis"
        D1["Compare Base vs Fine-tuned"] --> D
        D2["Identify Improvement Ratio"] --> D
    end
```

The evaluation code includes functions to:
1. Generate model answers for questions in the validation set
2. Calculate metrics by comparing predicted answers with ground truths

Sources: [Multiturn_Conversation_Finetuning.ipynb:683-797]()

### Performance Results

The evaluation typically shows significant improvement in the model's ability to handle conversational question answering:

| Model | Exact Match (EM) | F1 Score |
|-------|------------------|----------|
| Base Model (Llama 3.1 8B) | 0.043 | 0.232 |
| Fine-tuned Model | 0.62 | 0.78 |
| Improvement | ~12x | ~3x |

These results demonstrate that fine-tuning dramatically improves the model's ability to maintain conversational context and generate accurate responses to follow-up questions.

Sources: [Multiturn_Conversation_Finetuning.ipynb:835-840]()

## Conclusion and Best Practices

Multiturn conversation fine-tuning provides significant benefits for applications requiring extended dialogue capabilities. Key takeaways:

1. **Data preparation is crucial**: Properly formatting conversational data determines the quality of fine-tuning
2. **System prompts matter**: Including context in system prompts helps the model understand the conversation scope
3. **LoRA efficiency**: Using LoRA fine-tuning provides comparable results with less computational overhead
4. **Evaluation metrics**: F1 score is generally more informative than Exact Match for conversational evaluation

By following this approach, you can create models with significantly enhanced abilities to maintain context across turns, resolve references, and provide coherent multiturn conversations.

Sources: [Multiturn_Conversation_Finetuning.ipynb:19-27](), [Multiturn_Conversation_Finetuning.ipynb:835-840]()

---

# Page: Agent Workflows

# Agent Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/Conditional_Router_Agent_Workflow.ipynb](Agents/Conditional_Router_Agent_Workflow.ipynb)
- [Agents/Parallel_Agent_Workflow.ipynb](Agents/Parallel_Agent_Workflow.ipynb)
- [Agents/README.md](Agents/README.md)
- [Agents/Serial_Chain_Agent_Workflow.ipynb](Agents/Serial_Chain_Agent_Workflow.ipynb)
- [Agents/Together_Open_Deep_Research_CookBook.ipynb](Agents/Together_Open_Deep_Research_CookBook.ipynb)
- [images/if_router.png](images/if_router.png)
- [images/parallel_same.png](images/parallel_same.png)
- [images/serial_chain.png](images/serial_chain.png)

</details>



This page provides an overview of agent workflows in the Together Cookbook - orchestration patterns for combining multiple LLM calls to solve complex tasks. Agent workflows enable developers to build systems that decompose problems, distribute work across specialized models, and coordinate multiple steps of reasoning or processing.

For information about search and embedding systems that can be integrated with agents, see [Search and Embeddings](#5). For information about using fine-tuned models in agent workflows, see [Fine-tuning](#3).

## Overview of Agent Workflows

Agent workflows provide structured approaches to combining multiple LLM calls to accomplish tasks that a single call cannot handle effectively. These patterns allow developers to:

1. Break down complex tasks into manageable steps
2. Apply specialized models to specific subtasks
3. Coordinate multiple reasoning or processing steps
4. Implement feedback loops for iterative improvement
5. Combine model outputs to produce comprehensive results

The Together Cookbook implements several agent workflow patterns, each with distinct characteristics and use cases.

```mermaid
flowchart TD
    subgraph "Agent Workflow Patterns"
        A["Serial Chain Agent"] --> |"Sequential Processing"| A1["Chained LLM Calls"]
        B["Parallel Agent"] --> |"Concurrent Execution"| B1["Multi-Model Aggregation"]
        C["Conditional Router"] --> |"Dynamic Routing"| C1["Task-Specific Model Selection"]
        D["Parallel Subtask"] --> |"Task Decomposition"| D1["Orchestrated Subtasks"]
        E["Looping Agent"] --> |"Iterative Refinement"| E1["Evaluator Feedback Loop"]
        F["Open Deep Research"] --> |"Research Workflow"| F1["Multi-Step Search & Synthesis"]
    end

    subgraph "Core Components"
        G["Prompt Templates"]
        H["LLM Calls"]
        I["Task Decomposition"]
        J["Result Aggregation"]
        K["Evaluation"]
    end

    A & B & C & D & E & F --- G & H
    A & D & F --- I
    B & D & F --- J
    C & E & F --- K
```

Sources: [Agents/README.md](), [Agents/Serial_Chain_Agent_Workflow.ipynb](), [Agents/Parallel_Agent_Workflow.ipynb](), [Agents/Conditional_Router_Agent_Workflow.ipynb](), [Agents/Together_Open_Deep_Research_CookBook.ipynb]()

## Agent Workflow Types

The Together Cookbook implements six primary agent workflow patterns:

### 1. Serial Chain Agent

The Serial Chain Agent pattern processes inputs through a sequence of LLM calls, where each LLM receives the output from the previous LLM in the chain. This allows breaking down complex tasks into sequential steps, with each step building upon the previous one.

```mermaid
flowchart LR
    Input["User Input"] --> LLM1["LLM Call 1"]
    LLM1 --> LLM2["LLM Call 2"]
    LLM2 --> LLM3["LLM Call 3"]
    LLM3 --> Output["Final Output"]
    
    subgraph "Optional Components"
        Check1["Evaluation Check"] -.-> |"Optional break"| Output
        Check2["Evaluation Check"] -.-> |"Optional break"| Output
    end
    
    LLM1 -.-> Check1
    LLM2 -.-> Check2
```

**Key Implementation Components:**
- Sequential LLM calls with output from each step feeding into the next
- Optional evaluation checks between steps
- Simple implementation using a list of prompts and a loop

**Example Use Case:** PDF to Podcast conversion through extract → outline → script → audio generation steps.

**Code Implementation:**
The core implementation pattern is straightforward, typically involving a sequence of LLM calls where output is passed to the next step:

```python
def serial_chain_workflow(input_query: str, prompt_chain : List[str]) -> List[str]:
    response_chain = []
    response = input_query
    for i, prompt in enumerate(prompt_chain):
        response = run_llm(f"{prompt}\nInput:\n{response}", model='model_name')
        response_chain.append(response)
    return response_chain
```

Sources: [Agents/Serial_Chain_Agent_Workflow.ipynb:164-178](), [Agents/Serial_Chain_Agent_Workflow.ipynb:17-29]()

### 2. Parallel Agent

The Parallel Agent pattern leverages multiple LLMs to solve the same task simultaneously, then combines their outputs through an aggregator model. This pattern is based on the Mixture of Agents approach, where diverse models contribute unique strengths to produce better results than any single model alone.

```mermaid
flowchart TD
    Input["User Query"] --> Proposer1["LLM Proposer 1"]
    Input --> Proposer2["LLM Proposer 2"]
    Input --> Proposer3["LLM Proposer 3"]
    Input --> ProposerN["LLM Proposer N"]
    
    Proposer1 --> |"Solution 1"| Aggregator["Aggregator LLM"]
    Proposer2 --> |"Solution 2"| Aggregator
    Proposer3 --> |"Solution 3"| Aggregator
    ProposerN --> |"Solution N"| Aggregator
    
    Aggregator --> Output["Final Response"]
```

**Key Implementation Components:**
- Multiple "proposer" LLMs running simultaneously on the same task
- Asynchronous execution for efficiency
- An aggregator LLM that synthesizes the individual proposals

**Example Use Case:** Solving complex mathematical or reasoning problems by combining approaches from different models.

**Code Implementation:**
The implementation leverages asynchronous execution to run multiple models in parallel:

```python
async def parallel_workflow(prompt: str, proposer_models: List[str], aggregator_model: str, aggregator_prompt: str):
    # Gather intermediate responses from proposer models
    proposed_responses = await asyncio.gather(*[run_llm_parallel(prompt, model) for model in proposer_models])
    
    # Aggregate responses using an aggregator model
    final_output = run_llm(
        user_prompt=prompt,
        model=aggregator_model,
        system_prompt=aggregator_prompt + "\n" + "\n".join(f"{i+1}. {str(element)}" for i, element in enumerate(proposed_responses))
    )
    
    return final_output, proposed_responses
```

Sources: [Agents/Parallel_Agent_Workflow.ipynb:126-134](), [Agents/Parallel_Agent_Workflow.ipynb:33-46]()

### 3. Conditional Router Agent

The Conditional Router Agent pattern dynamically selects the most appropriate LLM for a specific task based on the task characteristics. This allows optimizing for specialized capabilities of different models (e.g., choosing a code-optimized model for programming tasks).

```mermaid
flowchart TD
    Input["User Query"] --> Router["Router LLM"]
    Router --> |"Model Choice + Reason"| Selector["Model Selector"]
    
    Selector --> |"Task Type A"| ModelA["Specialized Model A"]
    Selector --> |"Task Type B"| ModelB["Specialized Model B"]
    Selector --> |"Task Type C"| ModelC["Specialized Model C"]
    
    ModelA & ModelB & ModelC --> Output["Task Response"]
```

**Key Implementation Components:**
- Router LLM that analyzes tasks and determines the best model
- JSON-structured output for model selection
- System prompt defining model specializations
- Execution of the selected model on the original task

**Example Use Case:** A chat application that routes coding questions to code-specialized models, creative tasks to storytelling models, and reasoning tasks to math-optimized models.

**Code Implementation:**
The router determines which specialized model should handle a task:

```python
def run_router_workflow(user_prompt: str):
    # Which route to take
    selected_model = JSON_llm(
        ROUTER_PROMPT.format(user_query=user_prompt),
        ModelOutput,
        system_prompt=ROUTER_SYSTEM_PROMPT
    )
    
    # Take that route and run the LLM model
    response = run_llm(
        user_prompt=user_prompt, 
        model=selected_model['model']
    )
    return selected_model['model'], selected_model['reason'], response
```

Sources: [Agents/Conditional_Router_Agent_Workflow.ipynb:224-237](), [Agents/Conditional_Router_Agent_Workflow.ipynb:36-44]()

### 4. Parallel Subtask Agent

The Parallel Subtask Agent (Orchestrator) breaks down complex tasks into multiple subtasks that can be executed in parallel, then aggregates the results into a cohesive output. Unlike the Parallel Agent pattern, each subtask addresses a different part of the overall problem.

```mermaid
flowchart TD
    Input["Task Input"] --> Orchestrator["Orchestrator LLM"]
    Orchestrator --> |"Decompose"| TaskList["Subtask List"]
    
    TaskList --> SubTask1["SubTask 1"]
    TaskList --> SubTask2["SubTask 2"]
    TaskList --> SubTask3["SubTask 3"]
    
    SubTask1 --> |"Result 1"| Aggregator["Aggregator LLM"]
    SubTask2 --> |"Result 2"| Aggregator
    SubTask3 --> |"Result 3"| Aggregator
    
    Aggregator --> Output["Final Response"]
```

**Key Implementation Components:**
- Task decomposition to identify independent subtasks
- Parallel execution of subtasks using appropriate models
- Result aggregation to synthesize a comprehensive solution

**Example Use Case:** Analyzing a document by having different models extract key facts, generate summaries, and evaluate sentiment in parallel, then aggregating the insights.

Sources: [Agents/README.md:17]()

### 5. Looping Agent

The Looping Agent pattern implements an iterative improvement process, where outputs are evaluated and refined through repeated LLM calls until they meet quality criteria or reach a maximum iteration count.

```mermaid
flowchart TD
    Input["Task Input"] --> Generator["Generator LLM"]
    Generator --> Output["Generated Output"]
    Output --> Evaluator["Evaluator LLM"]
    
    Evaluator --> |"Quality Check"| Decision{"Meets Criteria?"}
    Decision --> |"No"| Feedback["Feedback"]
    Feedback --> Generator
    
    Decision --> |"Yes"| FinalOutput["Final Output"]
```

**Key Implementation Components:**
- Generator LLM that creates initial outputs
- Evaluator LLM that assesses output quality and provides feedback
- Loop mechanism that continues until quality criteria are met
- Maximum iteration count to prevent infinite loops

**Example Use Case:** Iteratively improving text generation, such as refining a business document until it meets specific quality criteria.

Sources: [Agents/README.md:18]()

### 6. Open Deep Research Agent

The Open Deep Research Agent implements a comprehensive research workflow combining web search with LLM processing to answer complex research questions. This multi-stage workflow includes query generation, information retrieval, content processing, gap analysis, and report synthesis.

```mermaid
flowchart TD
    Research["Research Topic"] --> PlanningLLM["Planning LLM"]
    PlanningLLM --> |"Generates"| Queries["Search Queries"]
    
    Queries --> Search["Web Search"]
    Search --> |"Results"| Processing["Content Processing LLM"]
    
    Processing --> |"Processed Results"| Evaluation["Completeness Evaluation LLM"]
    Evaluation --> |"Gaps Found"| FollowUp["Follow-up Queries"]
    FollowUp --> Search
    
    Evaluation --> |"Complete"| Filtering["Source Filtering LLM"]
    Filtering --> |"Relevant Sources"| Synthesis["Report Generation LLM"]
    Synthesis --> Report["Research Report"]
```

**Key Implementation Components:**
- Multiple specialized LLMs for different stages of the research process
- External search API integration
- Content filtering and summarization
- Iterative refinement based on information gaps
- Source evaluation and citation
- Structured report generation

**Example Use Case:** Conducting comprehensive research on complex topics requiring multiple sources and structured output, such as market analysis or literature review.

**Implementation Details:**
The Open Deep Research workflow involves:
1. Research planning to generate initial queries
2. Searching for information using external APIs
3. Processing and summarizing search results
4. Evaluating completeness and generating follow-up queries
5. Filtering sources for relevance and credibility
6. Synthesizing findings into a structured report

Sources: [Agents/Together_Open_Deep_Research_CookBook.ipynb:15-47](), [Agents/Together_Open_Deep_Research_CookBook.ipynb:344-421]()

## Implementation Patterns and Components

Agent workflows in the Together Cookbook share several common components and implementation patterns:

### Core Components

```mermaid
classDiagram
    class "Prompt Templates" {
        System prompts
        Task instructions
        Few-shot examples
        Output formatting guides
    }
    
    class "LLM Calls" {
        Model selection
        Temperature setting
        Token limits
        Response formatting
    }
    
    class "Task Decomposition" {
        Breaking complex tasks
        Identifying subtasks
        Dependency mapping
        Work distribution
    }
    
    class "Result Aggregation" {
        Combining outputs
        Conflict resolution
        Synthesis strategies
        Output formatting
    }
    
    class "Evaluation" {
        Quality assessment
        Feedback generation
        Completion criteria
        Decision points
    }
    
    "Prompt Templates" --> "LLM Calls" : Guides
    "Task Decomposition" --> "LLM Calls" : Distributes work to
    "LLM Calls" --> "Result Aggregation" : Outputs feed into
    "LLM Calls" --> "Evaluation" : Outputs assessed by
    "Evaluation" --> "LLM Calls" : Provides feedback to
```

1. **Prompt Templates** - Structured instructions that guide LLM behavior:
   - System prompts defining agent roles and capabilities
   - Task-specific instructions
   - Few-shot examples for complex patterns
   - Output formatting guidelines

2. **LLM Calls** - Interfaces to language models:
   - Model selection based on task requirements
   - Parameter settings (temperature, tokens, etc.)
   - Structured output formats (JSON, markdown, etc.)
   - Error handling and retry logic

3. **Task Decomposition** - Breaking complex tasks into manageable parts:
   - Problem analysis and subtask identification
   - Dependency mapping between subtasks
   - Distribution of work across models

4. **Result Aggregation** - Combining multiple outputs:
   - Merging strategies for multiple responses
   - Conflict resolution between contradictory outputs
   - Structure preservation in final outputs

5. **Evaluation** - Assessing output quality:
   - Quality metrics and assessment criteria
   - Feedback generation for improvement
   - Decision logic for workflow routing

Sources: [Agents/Serial_Chain_Agent_Workflow.ipynb](), [Agents/Parallel_Agent_Workflow.ipynb](), [Agents/Conditional_Router_Agent_Workflow.ipynb](), [Agents/Together_Open_Deep_Research_CookBook.ipynb]()

### Helper Functions and Common Patterns

Most agent implementations in the cookbook use similar helper functions:

1. **Basic LLM Call Function**:
```python
def run_llm(user_prompt: str, model: str, system_prompt: Optional[str] = None):
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    
    messages.append({"role": "user", "content": user_prompt})
    
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0.7,
        max_tokens=4000,        
    )

    return response.choices[0].message.content
```

2. **JSON-structured Output Function**:
```python
def JSON_llm(user_prompt: str, schema: BaseModel, system_prompt: Optional[str] = None):
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    
    messages.append({"role": "user", "content": user_prompt})
    
    extract = client.chat.completions.create(
        messages=messages,
        model="meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo",
        response_format={
            "type": "json_object",
            "schema": schema.model_json_schema(),
        },
    )
    
    response = json.loads(extract.choices[0].message.content)
    return response
```

3. **Parallel Processing Pattern**:
```python
async def run_llm_parallel(user_prompt: str, model: str, system_prompt: str = None):
    # Implement retry logic and async processing
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    
    messages.append({"role": "user", "content": user_prompt})

    response = await async_client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0.7,
        max_tokens=2000,
    )
    return response.choices[0].message.content
```

Sources: [Agents/Serial_Chain_Agent_Workflow.ipynb:108-149](), [Agents/Parallel_Agent_Workflow.ipynb:94-110](), [Agents/Conditional_Router_Agent_Workflow.ipynb:90-130]()

## Best Practices for Agent Workflows

### Model Selection

| Agent Type | Recommended Model Types | Considerations |
|------------|-------------------------|----------------|
| Serial Chain | Consistent models for related steps | Balance capability with consistency |
| Parallel Agent | Diverse models with complementary strengths | Include specialized models for task type |
| Conditional Router | Strong router model + specialized execution models | Router needs good task classification ability |
| Looping Agent | Strong evaluator model | Evaluator should be on par or stronger than generator |
| Deep Research | Balance performance with cost | Different tasks may need different strengths |

### Prompt Design

1. **Clear Role Definition**: Establish each agent's specific role in the workflow
2. **Explicit Task Boundaries**: Define exactly what each step should and shouldn't handle
3. **Context Preservation**: Ensure important context is maintained throughout multi-step processes
4. **Structured Outputs**: Use JSON mode or clear formatting instructions for predictable outputs
5. **Error Handling Guidance**: Include instructions for handling edge cases or unexpected inputs

### Error Handling and Robustness

1. Implement retry logic for API failures
2. Include fallback options when specialized models fail
3. Validate outputs against expected schemas
4. Add timeout mechanisms for long-running processes
5. Include circuit breakers to prevent cascading failures

Sources: [Agents/Serial_Chain_Agent_Workflow.ipynb](), [Agents/Parallel_Agent_Workflow.ipynb](), [Agents/Conditional_Router_Agent_Workflow.ipynb](), [Agents/Together_Open_Deep_Research_CookBook.ipynb]()

## When to Use Different Agent Patterns

| Pattern | Best For | Not Recommended For |
|---------|----------|---------------------|
| **Serial Chain** | Sequential dependent steps, progressive refinement | Tasks with independent components |
| **Parallel Agent** | Improving output quality through diverse perspectives | Simple tasks where a single model is sufficient |
| **Conditional Router** | Systems with diverse task types needing specialized handling | Homogeneous task sets |
| **Parallel Subtask** | Complex tasks with independent components | Simple tasks or highly sequential processes |
| **Looping Agent** | Tasks requiring iterative improvement to meet criteria | Time-sensitive applications with strict latency requirements |
| **Open Deep Research** | Comprehensive research requiring synthesis across sources | Simple factual queries or creative tasks |

Sources: [Agents/README.md](), [Agents/Serial_Chain_Agent_Workflow.ipynb](), [Agents/Parallel_Agent_Workflow.ipynb](), [Agents/Conditional_Router_Agent_Workflow.ipynb](), [Agents/Together_Open_Deep_Research_CookBook.ipynb]()

## Integration with Together AI Platform

Agent workflows leverage the Together AI API for model access, utilizing different models for specific tasks within the workflow. The integration relies on the `Together` and `AsyncTogether` client classes from the Together Python SDK.

```mermaid
flowchart TD
    subgraph "Together AI Platform"
        API["Together API"] --- Models["LLM Models"]
        API --- AsyncAPI["Async API Support"]
    end
    
    subgraph "Agent Workflow Components"
        Client["Together Client"] --- Workflow["Agent Workflow"]
        AsyncClient["AsyncTogether Client"] --- ParallelWorkflow["Parallel Execution"]
        
        Workflow --- SerialAgent["serial_chain_workflow()"]
        Workflow --- RouterAgent["run_router_workflow()"]
        ParallelWorkflow --- ParallelAgent["parallel_workflow()"]
        ParallelWorkflow --- ResearchAgent["perform_search()"]
    end
    
    API --> Client
    AsyncAPI --> AsyncClient
```

Key components for Together AI integration:
1. Initialize client with API key:
   ```python
   client = Together(api_key=TOGETHER_API_KEY)
   async_client = AsyncTogether(api_key=TOGETHER_API_KEY)  # For parallel operations
   ```

2. Model selection considerations:
   - Balance performance and cost
   - Match model capabilities to task requirements
   - Consider using specialized models for specific roles (e.g., code generation, creative tasks)

3. Asynchronous processing:
   - Use `AsyncTogether` for parallel workflows
   - Implement retry logic and error handling
   - Use `asyncio.gather()` for concurrent API calls

Sources: [Agents/Serial_Chain_Agent_Workflow.ipynb:97-99](), [Agents/Parallel_Agent_Workflow.ipynb:84-85](), [Agents/Conditional_Router_Agent_Workflow.ipynb:80-81](), [Agents/Together_Open_Deep_Research_CookBook.ipynb:319-320]()

---

# Page: Serial Chain Agent

# Serial Chain Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/Serial_Chain_Agent_Workflow.ipynb](Agents/Serial_Chain_Agent_Workflow.ipynb)
- [images/serial_chain.png](images/serial_chain.png)

</details>



The Serial Chain Agent is a workflow pattern where multiple LLM calls are executed consecutively, with each subsequent LLM receiving the output from the previous one as input. This forms a processing "chain" where information flows through multiple specialized LLM calls to produce a refined final output. For information about other agent patterns like parallel processing, see [Parallel Agent Workflows](#4.2).

## Overview

The Serial Chain Agent pattern follows a simple yet powerful concept: break down a complex task into a sequence of steps, where each step is performed by an LLM that specializes in a particular aspect of the task. The output of each LLM step becomes the input for the next, creating a sequential processing pipeline.

```mermaid
graph TD
    I["Input Data/Prompt"] --> LLM1["LLM Call 1"]
    LLM1 --> V1{"Optional\nValidation"}
    V1 -->|"Continue"| LLM2["LLM Call 2"]
    V1 -->|"Exit Early"| E1["Return Result"]
    LLM2 --> V2{"Optional\nValidation"}
    V2 -->|"Continue"| LLM3["LLM Call 3"]
    V2 -->|"Exit Early"| E2["Return Result"]
    LLM3 --> O["Final Output"]
```

Sources: [Agents/Serial_Chain_Agent_Workflow.ipynb:36-42]()

## Core Implementation

The Serial Chain Agent can be implemented with a simple function that processes an input query through a series of LLM calls defined by a sequence of prompts:

```mermaid
graph TD
    subgraph "serial_chain_workflow Function"
        I["input_query"] --> LC["Loop through\nprompt_chain"]
        LC --> R["run_llm API call"]
        R --> S["Store response"]
        S --> N{"More prompts?"}
        N -->|"Yes"| LC
        N -->|"No"| O["Return response_chain"]
    end
```

Sources: [Agents/Serial_Chain_Agent_Workflow.ipynb:165-178]()

The basic implementation shown in the example code:
- Takes an initial input query and a list of prompts
- Iterates through each prompt in the chain
- Calls the LLM with the current prompt and the result from the previous step
- Stores all responses in a list and returns them

## Use Case: PDF to Podcast Conversion

A real-world application of the Serial Chain Agent pattern is the PDF to podcast conversion workflow, where multiple consecutive LLM calls transform PDF text into a structured podcast script.

```mermaid
graph LR
    PDFText["PDF Text"] --> Extract["1. Extract Details\nrun_llm()"]
    Extract --> Outline["2. Generate Outline\nrun_llm()"]
    Outline --> Script["3. Generate Script\nJSON_llm()"]
    Script --> TTS["4. Text-to-Speech\ngenerate_audio()"]
    TTS --> Podcast["Final Podcast Audio"]
    
    classDef step stroke-width:2px;
    class Extract,Outline,Script,TTS step;
```

The workflow consists of these specific steps:
1. **Extract Details**: Parse and clean the PDF text, extracting relevant information
2. **Generate Outline**: Create a structured outline based on the extracted information
3. **Generate Script**: Produce a formatted JSON script with dialogue for host and guest
4. **Text-to-Speech**: Convert the script to audio using speech synthesis

Sources: [Agents/Serial_Chain_Agent_Workflow.ipynb:22-27](), [Agents/Serial_Chain_Agent_Workflow.ipynb:707-723]()

## Technical Components

The Serial Chain Agent implementation in the cookbook uses several key components:

```mermaid
graph TD
    SCW["serial_chain_workflow()"] --> RL["run_llm()"]
    SCW --> RLC["response_chain[]"]
    
    PCPW["prompt_chain_podcast_workflow()"] --> GPT["get_PDF_text()"]
    PCPW --> RL
    PCPW --> JL["JSON_llm()"]
    
    JL --> BM["BaseModel Schema"]
    JL --> API["API Call with\nJSON Response Format"]
    
    RLC --> O["Output: List of Responses"]
    
    classDef func fill:#fff,stroke:#333,stroke-width:2px;
    classDef data fill:#fff,stroke:#333,stroke-dasharray: 5 5;
    class SCW,RL,PCPW,JL,GPT func;
    class RLC,O,BM,API data;
```

Sources: [Agents/Serial_Chain_Agent_Workflow.ipynb:108-125](), [Agents/Serial_Chain_Agent_Workflow.ipynb:127-149](), [Agents/Serial_Chain_Agent_Workflow.ipynb:165-178]()

### Key Functions

1. `serial_chain_workflow(input_query, prompt_chain)`: The core function that implements the serial chain pattern.
   - Takes an input query and a list of prompts.
   - Returns a list of responses from each step in the chain.

2. `run_llm(user_prompt, model, system_prompt)`: A helper function for making standard LLM API calls.
   - Handles formatting messages and processing responses.

3. `JSON_llm(user_prompt, schema, system_prompt)`: A specialized LLM call function for JSON-structured outputs.
   - Uses a Pydantic BaseModel schema to validate and structure the response.

4. `prompt_chain_podcast_workflow(file)`: A specific implementation of the serial chain pattern for PDF to podcast conversion.
   - Orchestrates the full workflow from PDF text to structured script.

## Comparison with Other Agent Patterns

The Serial Chain Agent is one of several agent workflows in the Together Cookbook. Here's how it compares with related patterns:

```mermaid
graph TD
    subgraph "Agent Workflow Patterns"
        SC["Serial Chain Agent\n(Current Page)"]
        PA["Parallel Agent\n(#4.2)"]
        CR["Conditional Router\n(#4.3)"]
        LA["Looping Agent\n(#4.4)"]
    end
    
    SC -->|"Sequential Processing"| SCP["LLM1 → LLM2 → LLM3"]
    PA -->|"Concurrent Execution"| PAP["LLM1, LLM2, LLM3 → Aggregate"]
    CR -->|"Dynamic Routing"| CRP["Router → LLM1/LLM2/LLM3"]
    LA -->|"Iterative Refinement"| LAP["LLM → Evaluate → Loop/Output"]
```

Sources: [Agents/Serial_Chain_Agent_Workflow.ipynb:29-36]()

- **Serial Chain Agent**: Processes inputs through a predefined sequence of LLM calls, with each step building upon the previous.
- **Parallel Agent**: Runs multiple LLM calls concurrently and then aggregates their outputs.
- **Conditional Router**: Dynamically selects which LLM to use based on the input or intermediate results.
- **Looping Agent**: Iteratively improves a solution by running repeated LLM calls with evaluator feedback.

## Best Practices

When implementing a Serial Chain Agent, consider the following best practices:

1. **Task Decomposition**: Break complex tasks into well-defined steps that can be handled by specialized LLM calls.
2. **Prompt Engineering**: Design clear, specific prompts for each step in the chain to ensure each LLM focuses on its particular task.
3. **Intermediate Validation**: Consider implementing validation steps between LLM calls to ensure quality and potentially exit early if needed.
4. **Structured Outputs**: Use structured outputs (like JSON) when transferring complex data between chain links to ensure proper parsing.
5. **Error Handling**: Implement robust error handling to manage cases where an LLM in the chain fails to produce expected output.

## Summary

The Serial Chain Agent pattern provides a structured approach to handling complex tasks by decomposing them into a sequence of simpler LLM calls. This pattern is particularly useful when:
- A task naturally breaks down into sequential steps
- Each step builds upon or refines the output of the previous step
- Different specialized models or prompts are needed for different aspects of a task

The PDF to podcast conversion example demonstrates how this pattern can transform raw text into a completely different format through a series of specialized processing steps.

---

# Page: Parallel Agent Workflows

# Parallel Agent Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/Conditional_Router_Agent_Workflow.ipynb](Agents/Conditional_Router_Agent_Workflow.ipynb)
- [Agents/Parallel_Agent_Workflow.ipynb](Agents/Parallel_Agent_Workflow.ipynb)
- [Agents/Parallel_Subtask_Agent_Workflow.ipynb](Agents/Parallel_Subtask_Agent_Workflow.ipynb)
- [images/if_router.png](images/if_router.png)
- [images/parallel_different.png](images/parallel_different.png)
- [images/parallel_same.png](images/parallel_same.png)

</details>



This page describes how to implement agent workflows that execute multiple Large Language Models (LLMs) in parallel to enhance performance and capability. These workflows are particularly useful for complex tasks that benefit from multiple perspectives or decomposition into parallel subtasks.

For information on sequential agent workflows, see [Serial Chain Agent](#4.1). For workflows that conditionally route to different agents, see [Conditional Router Agent](#4.3).

## Overview

Parallel Agent Workflows enable the execution of multiple LLMs simultaneously to either:

1. Solve the same task independently (Mixture of Agents approach)
2. Solve different subtasks of a decomposed main task (Orchestrator Subtask approach)

Both approaches leverage the collective intelligence of multiple models and combine their outputs to produce enhanced final results.

### Diagram: Parallel Agent Workflow Patterns

```mermaid
flowchart TD
    subgraph "Parallel Agent Workflows"
        A["User Query"] --> B["Parallel Processing"]
        B --> C1["Mixture of Agents Pattern"]
        B --> C2["Orchestrator Subtask Pattern"]
        
        subgraph "Mixture of Agents"
            D1["Input Query"] --> E1["LLM 1"]
            D1 --> E2["LLM 2"]
            D1 --> E3["LLM 3"]
            E1 --> F1["Aggregator LLM"]
            E2 --> F1
            E3 --> F1
            F1 --> G1["Final Response"]
        end
        
        subgraph "Orchestrator Subtask"
            D2["Input Query"] --> E4["Orchestrator LLM"]
            E4 --> F2["Subtask 1\nLLM Worker 1"]
            E4 --> F3["Subtask 2\nLLM Worker 2"]
            E4 --> F4["Subtask 3\nLLM Worker 3"]
            F2 --> G2["Final Response"]
            F3 --> G2
            F4 --> G2
        end
    end
```

Sources: 
- [Agents/Parallel_Agent_Workflow.ipynb:17-47]()
- [Agents/Parallel_Subtask_Agent_Workflow.ipynb:17-46]()

## Mixture of Agents Pattern

The Mixture of Agents pattern runs multiple LLMs in parallel on the same task, collecting independent proposed solutions which are then synthesized by an aggregator LLM.

### Key Components

1. **User Query**: The original task or question from the user
2. **Proposer Models**: Multiple LLMs that work on the same task independently
3. **Aggregator Model**: A model that analyzes all proposals and synthesizes a final answer

### Implementation Flow

```mermaid
sequenceDiagram
    participant User
    participant Proposer1 as "Proposer LLM 1"
    participant Proposer2 as "Proposer LLM 2"
    participant Proposer3 as "Proposer LLM 3"
    participant Aggregator as "Aggregator LLM"
    
    User->>Proposer1: Same task
    User->>Proposer2: Same task
    User->>Proposer3: Same task
    
    par Parallel execution
        Proposer1->>Aggregator: Proposed solution 1
        Proposer2->>Aggregator: Proposed solution 2
        Proposer3->>Aggregator: Proposed solution 3
    end
    
    Aggregator->>User: Synthesized final response
```

Sources:
- [Agents/Parallel_Agent_Workflow.ipynb:33-47]()

### Code Implementation

The core of this implementation uses asynchronous execution to call multiple models in parallel:

1. Async LLM call function:
```python
async def run_llm_parallel(user_prompt: str, model: str, system_prompt: str = None):
    # Run LLM in parallel with prompt and model
```

2. Parallel workflow function:
```python
async def parallel_workflow(prompt: str, proposer_models: List[str], 
                            aggregator_model: str, aggregator_prompt: str):
    # Run proposer models in parallel
    # Aggregate responses
```

Sources:
- [Agents/Parallel_Agent_Workflow.ipynb:126-147]()
- [Agents/Parallel_Agent_Workflow.ipynb:518-534]()

### Example Usage

```python
reference_models = [
    "microsoft/WizardLM-2-8x22B",
    "Qwen/Qwen2.5-72B-Instruct-Turbo",
    "google/gemma-2-27b-it",
    "meta-llama/Llama-3.3-70B-Instruct-Turbo",
]

aggregator_model = "deepseek-ai/DeepSeek-V3"

answer, intermediate_responses = await parallel_workflow(
    prompt=user_prompt, 
    proposer_models=reference_models, 
    aggregator_model=aggregator_model, 
    aggregator_prompt=aggregator_system_prompt
)
```

Sources:
- [Agents/Parallel_Agent_Workflow.ipynb:543-568]()

## Orchestrator Subtask Pattern

The Orchestrator Subtask pattern employs an orchestrator LLM to break a complex task into distinct subtasks, which are then processed in parallel by specialized worker LLMs.

### Key Components

1. **User Query**: The original task or question from the user
2. **Orchestrator LLM**: Analyzes the task and breaks it into distinct subtasks
3. **Worker LLMs**: Multiple models that process different subtasks in parallel
4. **Final Integration**: Either presenting multiple results or synthesizing them

### Implementation Flow

```mermaid
sequenceDiagram
    participant User
    participant Orchestrator as "Orchestrator LLM"
    participant Worker1 as "Worker LLM 1"
    participant Worker2 as "Worker LLM 2"
    participant Worker3 as "Worker LLM 3"
    participant Synthesizer as "Optional Synthesizer LLM"
    
    User->>Orchestrator: Main task
    Orchestrator->>Orchestrator: Task decomposition
    
    Orchestrator->>Worker1: Subtask 1
    Orchestrator->>Worker2: Subtask 2
    Orchestrator->>Worker3: Subtask 3
    
    par Parallel execution
        Worker1-->>Synthesizer: Subtask 1 result
        Worker2-->>Synthesizer: Subtask 2 result
        Worker3-->>Synthesizer: Subtask 3 result
    end
    
    alt Direct presentation
        Worker1-->>User: Subtask 1 result
        Worker2-->>User: Subtask 2 result
        Worker3-->>User: Subtask 3 result
    else Synthesized response
        Synthesizer->>User: Unified response
    end
```

Sources:
- [Agents/Parallel_Subtask_Agent_Workflow.ipynb:30-46]()

### Code Implementation

1. Task definition using Pydantic:
```python
class Task(BaseModel):
    type: Literal["plan", "code/solve", "test"]
    description: str

class TaskList(BaseModel):
    analysis: str
    tasks: List[Task] = Field(..., default_factory=list)
```

2. Orchestrator workflow function:
```python
async def orchestrator_workflow(task: str, orchestrator_prompt: str, worker_prompt: str):
    # Use orchestrator model to break down task into sub-tasks
    # Gather and process responses from worker models
```

Sources:
- [Agents/Parallel_Subtask_Agent_Workflow.ipynb:229-256]()
- [Agents/Parallel_Subtask_Agent_Workflow.ipynb:187-218]()

### Example Usage

```python
task = "Write a program that prints the next 20 leap years."

ORCHESTRATOR_PROMPT = """
Analyze this task and break it down into 2-3 distinct approaches:
Task: {task}
...
"""

WORKER_PROMPT = """
Generate content based on:
Task: {original_task}
Style: {task_type}
Guidelines: {task_description}
...
"""

tasks, worker_resp = await orchestrator_workflow(
    task, 
    orchestrator_prompt=ORCHESTRATOR_PROMPT, 
    worker_prompt=WORKER_PROMPT
)

# Optionally synthesize a final answer from worker responses
final_answer = run_llm(
    SYNTHESIZER_PROMPT.format(task=task, worker_responses=concatenated_responses), 
    model="meta-llama/Llama-3.3-70B-Instruct-Turbo"
)
```

Sources:
- [Agents/Parallel_Subtask_Agent_Workflow.ipynb:185-221]()
- [Agents/Parallel_Subtask_Agent_Workflow.ipynb:290-295]()
- [Agents/Parallel_Subtask_Agent_Workflow.ipynb:473-481]()

## Core Components and Implementation

Both parallel workflow patterns share key implementation components:

### Diagram: Core Technical Components

```mermaid
classDiagram
    class AsyncTogether {
        +async chat.completions.create()
    }
    
    class run_llm_parallel {
        +user_prompt: str
        +model: str
        +system_prompt: str
        +Returns async LLM response
    }
    
    class parallel_workflow {
        +prompt: str
        +proposer_models: List[str]
        +aggregator_model: str
        +aggregator_prompt: str
        +Returns final output and intermediate responses
    }
    
    class orchestrator_workflow {
        +task: str
        +orchestrator_prompt: str
        +worker_prompt: str
        +Returns tasks and worker responses
    }
    
    class TaskList {
        +analysis: str
        +tasks: List[Task]
    }
    
    class Task {
        +type: Literal["plan", "code/solve", "test"]
        +description: str
    }
    
    AsyncTogether --> run_llm_parallel: used by
    run_llm_parallel --> parallel_workflow: used by
    run_llm_parallel --> orchestrator_workflow: used by
    Task --> TaskList: contains
    TaskList --> orchestrator_workflow: structures output
```

Sources:
- [Agents/Parallel_Agent_Workflow.ipynb:73-85]()
- [Agents/Parallel_Agent_Workflow.ipynb:126-147]()
- [Agents/Parallel_Agent_Workflow.ipynb:518-534]()
- [Agents/Parallel_Subtask_Agent_Workflow.ipynb:229-254]()

### Asynchronous Execution

Both patterns leverage asynchronous programming to run LLM calls in parallel, using Python's `asyncio` library:

```python
# Gather intermediate responses from proposer models
proposed_responses = await asyncio.gather(*[run_llm_parallel(prompt, model) for model in proposer_models])
```

This enables efficient concurrent execution, significantly reducing the total latency compared to sequential execution.

Sources:
- [Agents/Parallel_Agent_Workflow.ipynb:526-526]()
- [Agents/Parallel_Subtask_Agent_Workflow.ipynb:254-254]()

### Aggregation and Synthesis

Both patterns may use an additional LLM to synthesize the results:

1. **Mixture of Agents**: Always uses an aggregator model to create a unified response from multiple solutions to the same problem.

2. **Orchestrator Subtask**: May present individual results directly or use a synthesizer model to combine them into a unified response.

Example Synthesizer Prompt:
```
Given the task: {task} and the following responses below, that each address different aspects of the task, synthesize a final response.

{worker_responses}
```

Sources:
- [Agents/Parallel_Agent_Workflow.ipynb:411-420]()
- [Agents/Parallel_Subtask_Agent_Workflow.ipynb:474-481]()

## Best Practices and Usage Guidelines

### When to Use Each Pattern

| Pattern | Best For | Example Use Cases |
|---------|----------|-------------------|
| **Mixture of Agents** | Problems with multiple valid approaches where combining perspectives improves quality | Math problems, reasoning tasks, creative writing, complex analysis |
| **Orchestrator Subtask** | Complex tasks that can be naturally broken down into distinct components | Software development (planning, coding, testing), research projects, multi-faceted analysis |

### Model Selection Considerations

For optimal performance, consider these guidelines when selecting models:

1. **Proposer/Worker Models**:
   - Choose diverse models with complementary strengths
   - Include specialized models for specific subtasks (e.g., coding models for programming tasks)
   - Consider balancing model size and performance requirements

2. **Orchestrator/Aggregator Models**:
   - Use models with strong reasoning and synthesis capabilities
   - Often beneficial to use a more capable model for these roles
   - Ensure the model can handle the combined context length of all responses

### System Requirements and Scalability

- **API Usage**: Running multiple LLMs in parallel increases API usage and costs
- **Error Handling**: Implement proper error handling for API failures
- **Timeout Management**: Set appropriate timeouts for parallel calls
- **Rate Limiting**: Account for potential API rate limits when making parallel requests

## Conclusion

Parallel Agent Workflows offer powerful approaches for leveraging multiple LLMs to solve complex tasks more effectively. By choosing the appropriate pattern—Mixture of Agents or Orchestrator Subtask—developers can build sophisticated systems that combine the strengths of different models or break complex problems into manageable components.

For more complex workflow patterns that involve conditional routing or looping, see [Conditional Router Agent](#4.3) and [Looping Agent](#4.4).

---

# Page: Conditional Router Agent

# Conditional Router Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/Conditional_Router_Agent_Workflow.ipynb](Agents/Conditional_Router_Agent_Workflow.ipynb)
- [Agents/Parallel_Agent_Workflow.ipynb](Agents/Parallel_Agent_Workflow.ipynb)
- [images/if_router.png](images/if_router.png)
- [images/parallel_same.png](images/parallel_same.png)

</details>



The Conditional Router Agent is a workflow that dynamically selects the most appropriate language model (LLM) for a given task. Unlike the Serial Chain Agent ([4.1](#4.1)) or Parallel Agent ([4.2](#4.2)) which use multiple models in sequence or parallel respectively, the Conditional Router Agent implements dynamic routing to direct user tasks to the single most suitable model based on task analysis. This approach optimizes response quality by matching specialized models to the tasks they excel at.

## Architecture Overview

The Conditional Router Agent follows a two-stage process: task analysis followed by specialized execution.

```mermaid
graph TD
    subgraph "Router_Stage"
        UP["User Prompt"] --> RA["Router LLM (JSON_llm)"]
        RA -- "JSON with model selection" --> RS["Route Selection"]
    end
    
    subgraph "Execution_Stage"
        RS -- "Code tasks" --> M1["Qwen/Qwen2.5-Coder-32B-Instruct"]
        RS -- "Creative tasks" --> M2["Gryphe/MythoMax-L2-13b"]
        RS -- "Reasoning tasks" --> M3["Qwen/QwQ-32B-Preview"]
        RS -- "General tasks" --> M4["Llama-3.3-70B-Instruct-Turbo"]
        RS -- "Default tasks" --> M5["DeepSeek-V3"]
        
        M1 --> FR["Final Response"]
        M2 --> FR
        M3 --> FR
        M4 --> FR
        M5 --> FR
    end
```

Sources:
- [Agents/Conditional_Router_Agent_Workflow.ipynb:33-44]()

## Workflow Sequence

The Conditional Router Agent's operation follows this sequence:

```mermaid
sequenceDiagram
    participant "User" as U
    participant "run_router_workflow()" as RW
    participant "JSON_llm()" as JL
    participant "ModelOutput" as MO
    participant "run_llm()" as RL
    
    U->>RW: Submit user prompt
    RW->>JL: Forward prompt with routing options
    JL->>MO: Validate against schema
    MO->>JL: Return structured JSON
    JL->>RW: Return selected model + reason
    RW->>RL: Execute chosen model with original prompt
    RL->>RW: Return model response
    RW->>U: Deliver final answer
```

Sources:
- [Agents/Conditional_Router_Agent_Workflow.ipynb:224-238]()

## Implementation Details

### Output Schema Definition

The router uses a Pydantic model to define the expected output structure:

```python
class ModelOutput(BaseModel):
    model: Literal["deepseek-ai/DeepSeek-V3",  
                   "Qwen/Qwen2.5-Coder-32B-Instruct", 
                   "Gryphe/MythoMax-L2-13b", 
                   "Qwen/QwQ-32B-Preview",
                   "meta-llama/Llama-3.3-70B-Instruct-Turbo"]
    
    reason: str = Field(
        description="Reason why this model was selected for the task specified in the prompt/query."
    )
```

This schema ensures the Router LLM outputs a valid model choice plus a justification.

Sources:
- [Agents/Conditional_Router_Agent_Workflow.ipynb:157-170]()

### Router System Prompt

The Router LLM uses this system prompt to understand model capabilities:

```
ROUTER_SYSTEM_PROMPT = """Given a user prompt/query, select the best model from the available options to solve the task and provide a reason for your choice.
Each model has different capabilities - select the best model for the task provided:
- deepseek-ai/DeepSeek-V3: Good generic model to default to incase no better alternative is selected
- Qwen/Qwen2.5-Coder-32B-Instruct: Best for code generation tasks
- Gryphe/MythoMax-L2-13b: Best model for story-telling and role-play and fantasy tasks
- Qwen/QwQ-32B-Preview: Best model for reasoning, math and muiltistep tasks
- meta-llama/Llama-3.3-70B-Instruct-Turbo: Best model for general enterprise usecases and tasks"""
```

Sources:
- [Agents/Conditional_Router_Agent_Workflow.ipynb:193-199]()

### Core Router Function

The main implementation is in the `run_router_workflow` function:

```python
def run_router_workflow(user_prompt: str):
    # Which route to take
    selected_model = JSON_llm(ROUTER_PROMPT.format(user_query=user_prompt),
                            ModelOutput,
                            system_prompt=ROUTER_SYSTEM_PROMPT)
    
    # Take that route and run the LLM model
    response = run_llm(user_prompt=user_prompt, 
                   model=selected_model['model']
    )
    return selected_model['model'], selected_model['reason'], response
```

This function handles both routing and execution, returning the selected model, reason for selection, and final response.

Sources:
- [Agents/Conditional_Router_Agent_Workflow.ipynb:224-238]()

### JSON Mode Implementation

The Router LLM leverages JSON mode to ensure structured outputs:

```python
def JSON_llm(user_prompt: str, schema: BaseModel, system_prompt: Optional[str] = None):
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    
    messages.append({"role": "user", "content": user_prompt})
    
    extract = client.chat.completions.create(
        messages=messages,
        model="meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo",
        response_format={
            "type": "json_object",
            "schema": schema.model_json_schema(),
        },
    )
    
    response = json.loads(extract.choices[0].message.content)
    return response
```

Sources:
- [Agents/Conditional_Router_Agent_Workflow.ipynb:108-131]()

## Task-Model Mapping

The router matches task types to specialized models:

```mermaid
graph LR
    subgraph "Task Types"
        T1["Code Generation"] 
        T2["Story Creation"]
        T3["Math/Reasoning"]
        T4["Enterprise Tasks"]
        T5["General Tasks"]
    end
    
    subgraph "Specialized Models"
        M1["Qwen/Qwen2.5-Coder-32B-Instruct"]
        M2["Gryphe/MythoMax-L2-13b"]
        M3["Qwen/QwQ-32B-Preview"]
        M4["meta-llama/Llama-3.3-70B-Instruct-Turbo"]
        M5["deepseek-ai/DeepSeek-V3"]
    end
    
    T1 --> M1
    T2 --> M2
    T3 --> M3
    T4 --> M4
    T5 --> M5
```

Sources:
- [Agents/Conditional_Router_Agent_Workflow.ipynb:193-199]()

## Customizable Generic Implementation

A more customizable implementation allows for flexible route definitions:

```python
def router_workflow(input_query: str, routes: Dict[str, str]) -> str:
    # Router prompt template
    ROUTER_PROMPT = """Given a user prompt/query: {user_query}, select the best option 
    out of the following routes: {routes}. Answer only in JSON format."""

    # Create schema from routes dictionary
    class Schema(BaseModel):
        route: Literal[tuple(routes.keys())]
        reason: str = Field(description="Short explanation for route selection.")

    # Select route
    selected_route = JSON_llm(ROUTER_PROMPT.format(
        user_query=input_query, routes=routes), Schema)
    
    # Execute selected route
    response = run_llm(user_prompt=input_query, model=selected_route['route'])
    return response
```

This implementation enables easy customization of available models with descriptive capabilities:

```python
model_routes = {
    "Qwen/Qwen2.5-Coder-32B-Instruct": "Best model choice for code generation tasks.",
    "Gryphe/MythoMax-L2-13b": "Best model choice for story-telling, role-playing and fantasy tasks.",
    "Qwen/QwQ-32B-Preview": "Best model for reasoning, planning and muilti-step tasks",
}
```

Sources:
- [Agents/Conditional_Router_Agent_Workflow.ipynb:319-345]()
- [Agents/Conditional_Router_Agent_Workflow.ipynb:517-526]()

## Example Use Cases

The Conditional Router Agent excels at handling diverse tasks by routing each to a specialized model:

| Task Type | Example Prompt | Selected Model |
|-----------|---------------|---------------|
| Code Generation | "Produce python code to check if a number is prime." | Qwen/Qwen2.5-Coder-32B-Instruct |
| Trip Planning | "Plan a 2-week vacation in Europe." | Qwen/QwQ-32B-Preview |
| Creative Writing | "Write a short story about a dragon and a knight." | Gryphe/MythoMax-L2-13b |

Sample implementation:

```python
# Tasks demonstrating different model specialties
prompt_list = [
    "Produce python snippet to check to see if a number is prime or not.",
    "Plan and provide a short itenary for a 2 week vacation in Europe.",
    "Write a short story about a dragon and a knight."
]

# Process each task through the router
for prompt in prompt_list:
    router_workflow(prompt, model_routes)
```

Sources:
- [Agents/Conditional_Router_Agent_Workflow.ipynb:511-527]()

## Best Practices and Considerations

### When to Use a Conditional Router Agent

Consider using a Conditional Router Agent when:
- Your application handles diverse task types that benefit from specialized models
- Response quality is more important than minimizing latency
- You have access to multiple models with different strengths

### Route Definition Guidelines

For effective routing:
- Provide specific, clear descriptions of each model's strengths
- Include task categories each model excels at
- Consider performance metrics to objectively compare models
- Keep route definitions updated as model capabilities evolve

### Performance Considerations

The Conditional Router Agent introduces:
- Additional latency (one extra LLM call)
- Additional cost (one extra API call)

However, this overhead is typically justified by the improved response quality from using task-specific models.

### Alternatives and Complementary Approaches

- For tasks requiring multiple perspectives, consider a Parallel Agent ([4.2](#4.2)) instead
- For complex multi-step tasks requiring sequential processing, use a Serial Chain Agent ([4.1](#4.1))
- For iterative improvement of responses, consider the Looping Agent ([4.4](#4.4))

---

# Page: Looping Agent

# Looping Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/Looping_Agent_Workflow.ipynb](Agents/Looping_Agent_Workflow.ipynb)
- [images/loop.png](images/loop.png)

</details>



## Purpose and Overview

The Looping Agent is an agent workflow that continuously improves responses to a task through iterative feedback cycles. It uses two LLMs in different roles to create a self-improvement loop that terminates only when predefined quality criteria are met. This pattern is particularly useful for tasks requiring high precision or multiple refinement steps, such as coding problems, essay writing, or content creation that must satisfy specific requirements.

Sources: [Agents/Looping_Agent_Workflow.ipynb:17-26]()

## Architecture and Workflow

The Looping Agent architecture consists of two specialized components working in tandem:

1. **Generator LLM**: Creates potential solutions to the given task
2. **Evaluator LLM**: Assesses solutions against specified criteria

Unlike single-pass agents that produce a response in one attempt, the Looping Agent continuously refines solutions based on feedback until they meet all requirements.

```mermaid
flowchart TD
    subgraph "Looping Agent Workflow"
        Start["Input Task"] --> Generator["Generator LLM\n(generate function)"]
        Generator --> Solution["Proposed Solution"]
        Solution --> Evaluator["Evaluator LLM\n(evaluate function)"]
        Evaluator --> Decision{"Evaluation\n(PASS/FAIL)"}
        Decision -->|"FAIL"| Feedback["Structured Feedback"]
        Feedback --> Context["Context\n(previous attempts + feedback)"]
        Context --> Generator
        Decision -->|"PASS"| FinalSolution["Final Solution"]
    end
```

Sources: [Agents/Looping_Agent_Workflow.ipynb:33-41]()

## Core Components

### Generator Component

The Generator is responsible for creating solutions to the given task. It operates in a Chain of Thought (CoT) manner and responds to feedback from previous iterations.

Key characteristics:
- Takes the original task as input
- Receives feedback from previous attempts
- Outputs thoughts and a proposed solution
- Maintains a memory of previous attempts for context

Implementation:

```mermaid
flowchart LR
    Task["Task Input"] --> GeneratorPrompt["GENERATOR_PROMPT"]
    Feedback["Feedback History"] --> Context["Context Builder"]
    Context --> GenerateFunction["generate() function"]
    GeneratorPrompt --> GenerateFunction
    Task --> GenerateFunction
    GenerateFunction --> RunLLM["run_llm() function"]
    RunLLM --> Response["Generated Response"]
```

Sources: [Agents/Looping_Agent_Workflow.ipynb:152-175]()

### Evaluator Component

The Evaluator assesses solutions against predefined criteria and provides structured feedback. It is implemented to output JSON responses following a specific schema, making the feedback machine-readable.

Key characteristics:
- Evaluates proposed solutions against specific criteria
- Outputs a PASS/FAIL verdict
- Provides detailed feedback for improvement
- Uses structured JSON output for consistent evaluation

Implementation:

```mermaid
flowchart LR
    Solution["Generated Solution"] --> EvaluatorPrompt["EVALUATOR_PROMPT"]
    Task["Original Task"] --> EvaluateFunction["evaluate() function"]
    EvaluatorPrompt --> EvaluateFunction
    Solution --> EvaluateFunction
    Schema["Evaluation Schema"] --> EvaluateFunction
    EvaluateFunction --> JSONLLM["JSON_llm() function"]
    JSONLLM --> Result["Evaluation Result\n(PASS/FAIL + feedback)"]
```

Sources: [Agents/Looping_Agent_Workflow.ipynb:192-221]()

## Implementation Details

### Core Functions

The Looping Agent workflow is implemented through three main functions:

1. `generate()`: Creates solutions based on the task and feedback
2. `evaluate()`: Assesses solutions against criteria
3. `loop_workflow()`: Orchestrates the entire process

#### Helper Functions

Two utility functions support the core components:

1. `run_llm()`: Simple LLM call helper used by the Generator
2. `JSON_llm()`: Structured JSON output helper used by the Evaluator

These functions abstract the interaction with the Together AI platform, allowing the workflow to focus on the logic rather than API details.

Sources: [Agents/Looping_Agent_Workflow.ipynb:87-128]()

### Workflow Implementation

The `loop_workflow()` function is the central orchestrator that manages the entire process:

```mermaid
flowchart TD
    Start["loop_workflow()"] --> InitMemory["Initialize memory"]
    InitMemory --> FirstGeneration["Generate initial response"]
    FirstGeneration --> EvalLoop["Evaluation loop"]
    EvalLoop --> Evaluate["evaluate() - Check solution"]
    Evaluate --> Decision{"PASS?"}
    Decision -->|"Yes"| Return["Return final solution"]
    Decision -->|"No"| BuildContext["Build context with feedback"]
    BuildContext --> Regenerate["generate() - Create improved solution"]
    Regenerate --> EvalLoop
```

Key implementation aspects:
- Uses a terminating condition (evaluation `PASS`)
- Maintains a memory of previous generations
- Provides context to the Generator that includes:
  - Previous solution attempts
  - Evaluator feedback

Sources: [Agents/Looping_Agent_Workflow.ipynb:236-266]()

## Schema Definition

The Evaluator uses a structured schema to ensure consistent feedback:

```python
class Evaluation(BaseModel):
    evaluation: Literal["PASS", "NEEDS_IMPROVEMENT", "FAIL"]
    feedback: str
```

This schema enforces that feedback is provided in a standardized format that can be parsed and utilized for subsequent generation attempts.

Sources: [Agents/Looping_Agent_Workflow.ipynb:246-248]()

## Prompt Design

### Generator Prompt

The Generator prompt is designed to encourage reflective thinking and incorporate feedback:

```
Your goal is to complete the task based on <user input>. If there are feedback 
from your previous generations, you should reflect on them to improve your solution

Output your answer concisely in the following format: 

Thoughts:
[Your understanding of the task and feedback and how you plan to improve]

Response:
[Your code implementation here]
```

This prompt structure encourages the model to:
1. Reflect on the task and any feedback
2. Plan improvements
3. Output a structured response with reasoning

Sources: [Agents/Looping_Agent_Workflow.ipynb:152-163]()

### Evaluator Prompt

The Evaluator prompt is structured to perform a rigorous assessment:

```
Evaluate this following code implementation for:
1. code correctness
2. time complexity
3. style and best practices

You should be evaluating only and not attemping to solve the task.

Only output "PASS" if all criteria are met and you have no further suggestions for improvements.

Provide detailed feedback if there are areas that need improvement. You should specify what needs improvement and why.

Only output JSON.
```

This prompt instructs the evaluator to:
1. Check specific criteria
2. Only pass if all requirements are met
3. Provide detailed, actionable feedback
4. Output in JSON format for structured processing

Sources: [Agents/Looping_Agent_Workflow.ipynb:192-206]()

## Example Use Case: Stack Implementation

The Looping Agent workflow is demonstrated with a coding problem that requires implementing a stack with specific operations:

1. `push(x)`: Add an element to the stack
2. `pop()`: Remove the top element
3. `getMin()`: Retrieve the minimum element
4. All operations must have O(1) time complexity

The workflow shows how the solution is iteratively refined:

1. Initial implementation: Basic stack with minimum tracking
2. First feedback: Improve error handling and style
3. Second iteration: Return `None` instead of raising exceptions
4. Third iteration: Improve docstrings and consistency
5. Fourth iteration: Rename methods for consistency and improve documentation
6. Fifth iteration: Final solution with consistent naming, proper error handling, and complete documentation

Through this process, the original implementation is gradually improved until it meets all the specified criteria.

Sources: [Agents/Looping_Agent_Workflow.ipynb:684-693]()

## When to Use Looping Agents

Looping Agents are particularly useful in scenarios where:

1. **Quality Requirements**: Solutions must meet specific, well-defined criteria
2. **Iterative Refinement**: Tasks benefit from multiple passes and incremental improvement
3. **Complex Tasks**: Problems that are difficult to solve perfectly in a single attempt
4. **Feedback Integration**: Situations where feedback can be systematically incorporated

Common applications include:
- Code generation with specific requirements
- Content creation with style guidelines
- Problem-solving with multiple constraints
- Educational settings where step-by-step improvement is valuable

Sources: [Agents/Looping_Agent_Workflow.ipynb:17-41]()

## Comparison with Other Agent Patterns

| Agent Pattern | Key Characteristics | Best For | Limitations |
|---------------|---------------------|----------|-------------|
| Looping Agent | Iterative refinement with feedback | Tasks with clear success criteria | Requires well-defined evaluation criteria |
| Serial Chain Agent | Sequential processing through steps | Multi-stage reasoning tasks | Fixed sequence, no backtracking |
| Parallel Agent | Concurrent task execution | Diverse perspective gathering | May produce inconsistent outputs |
| Conditional Router | Dynamic path selection | Tasks requiring specialized handling | Depends on accurate routing decisions |

Sources: [Agents/Looping_Agent_Workflow.ipynb:17-26]()

---

# Page: Open Deep Research Agent

# Open Deep Research Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/README.md](Agents/README.md)
- [Agents/Together_Open_Deep_Research_CookBook.ipynb](Agents/Together_Open_Deep_Research_CookBook.ipynb)

</details>



The Open Deep Research Agent is an advanced, open-source implementation of a research agent that can answer complex research questions by combining large language models (LLMs) with structured web search techniques. This system breaks down the research process into clear, modular steps that can be independently understood, customized, and improved. It provides evidence-based synthesis with proper citations, making it particularly valuable for comprehensive research tasks requiring authoritative sources.

For simpler agent implementations like sequential chaining or parallel processing, see [Serial Chain Agent](#4.1) or [Parallel Agent Workflows](#4.2).

## System Overview

The Open Deep Research Agent uses a multi-stage, iterative workflow to progressively explore information, identify knowledge gaps, and refine its search strategy until it produces a comprehensive research report. This approach mimics how human researchers conduct thorough investigations.

```mermaid
flowchart TD
    subgraph "Research Pipeline"
        A["Research Topic\nInput"] --> B["Query Generation"]
        B --> C["Information Gathering"]
        C --> D["Content Processing"]
        D --> E["Completeness Evaluation"]
        E -->|"Information Gaps"| B
        E -->|"Research Complete"| F["Source Filtering"]
        F --> G["Report Generation"]
        G --> H["Final Research Report"]
    end

    subgraph "Key Technologies"
        I["LLM Planning\n(query generation)"]
        J["Web Search API\n(information retrieval)"]
        K["LLM Summarization\n(content processing)"]
        L["LLM Evaluation\n(gap analysis)"]
        M["LLM Synthesis\n(report creation)"]
    end

    B -.-> I
    C -.-> J
    D -.-> K
    E -.-> L
    G -.-> M
```

Sources: [Agents/Together_Open_Deep_Research_CookBook.ipynb:1-48](), [Agents/Together_Open_Deep_Research_CookBook.ipynb:78-119]()

## Core Components and Data Model

The Open Deep Research Agent is built on a modular architecture with well-defined data models that facilitate the research workflow. These components enable structured handling of research plans, search results, and content processing.

### Data Models

```mermaid
classDiagram
    class ResearchPlan {
        +List~str~ queries
        +JSON schema representation
    }
    
    class SourceList {
        +List~int~ sources
        +JSON schema representation
    }
    
    class SearchResult {
        +str title
        +str link
        +str content
        +str filtered_raw_content
        +__str__()
        +short_str()
    }
    
    class SearchResults {
        +List~SearchResult~ results
        +__str__()
        +__add__(other)
        +short_str()
        +dedup()
    }
    
    SearchResults "1" --> "*" SearchResult : contains
```

The system uses two types of data models:
1. **Pydantic models** (`ResearchPlan`, `SourceList`) for structured JSON parsing
2. **Dataclasses** (`SearchResult`, `SearchResults`) for internal data representation and manipulation

Sources: [Agents/Together_Open_Deep_Research_CookBook.ipynb:129-212]()

## Research Workflow Components

The Open Deep Research Agent follows a systematic process that can be divided into four key phases:

### 1. Query Generation

The query generation phase transforms a broad research topic into specific, targeted search queries that will guide the information gathering process.

```mermaid
sequenceDiagram
    participant User
    participant generate_initial_queries as "generate_initial_queries()"
    participant generate_research_queries as "generate_research_queries()"
    participant Planning_Model as "Planning LLM"
    participant JSON_Model as "JSON LLM"
    
    User->>generate_initial_queries: Research Topic
    activate generate_initial_queries
    generate_initial_queries->>generate_research_queries: Topic
    activate generate_research_queries
    generate_research_queries->>Planning_Model: System prompt + Topic
    Planning_Model-->>generate_research_queries: Generated plan
    generate_research_queries->>JSON_Model: Parse plan into queries
    JSON_Model-->>generate_research_queries: Structured ResearchPlan
    generate_research_queries-->>generate_initial_queries: List of queries
    deactivate generate_research_queries
    generate_initial_queries->>generate_initial_queries: Apply query limits
    generate_initial_queries-->>User: Initial queries for research
    deactivate generate_initial_queries
```

Key functions:
- `generate_initial_queries()`: Coordinates the query generation process and applies limits
- `generate_research_queries()`: Uses LLMs to create and structure search queries

Sources: [Agents/Together_Open_Deep_Research_CookBook.ipynb:344-385]()

### 2. Information Gathering

This phase executes the generated queries to retrieve relevant information from the web and processes the content to extract what's most pertinent to the research topic.

```mermaid
flowchart TD
    subgraph "perform_search()"
        A["Input Queries"] --> B["Create Tasks"]
        B --> C["Run Searches in Parallel"]
        C --> D["Combine Results"]
        D --> E["Deduplicate Results"]
        E --> F["Return Combined Results"]
    end
    
    subgraph "tavily_search()"
        G["Single Query"] --> H["Web Search API Call"]
        H --> I["Create Summarization Tasks"]
        I --> J["Process Results in Parallel"]
        J --> K["Format Results"]
    end
    
    subgraph "summarize_content()"
        L["Raw Content"] --> M["LLM Summarization"]
        M --> N["Return Relevant Excerpt"]
    end
    
    C -.-> G
    J -.-> L
```

Key functions:
- `perform_search()`: Executes searches for all queries in parallel
- `tavily_search()`: Performs a single search and processes results
- `summarize_content()`: Uses LLM to extract relevant information from raw content

Sources: [Agents/Together_Open_Deep_Research_CookBook.ipynb:540-713]()

### 3. Iterative Refinement

The agent evaluates the completeness of gathered information and identifies knowledge gaps, generating additional targeted queries to fill those gaps in an iterative process.

```mermaid
stateDiagram-v2
    [*] --> InitialSearch
    
    state "conduct_iterative_research()" as ResearchLoop {
        InitialSearch --> EvaluateCompleteness
        EvaluateCompleteness --> NeedMoreInfo
        NeedMoreInfo --> GenerateFollowupQueries
        GenerateFollowupQueries --> PerformSearch
        PerformSearch --> EvaluateCompleteness
        EvaluateCompleteness --> ResearchComplete
    }
    
    ResearchComplete --> [*]
    
    state "evaluate_research_completeness()" as Evaluation {
        state "Check Research Gaps" as Check
        state "Generate Follow-up Queries" as Generate
        state "Parse Structured Output" as Parse
    }
    
    EvaluateCompleteness --> Evaluation
```

Key functions:
- `conduct_iterative_research()`: Manages the research refinement process
- `evaluate_research_completeness()`: Determines if more research is needed

Sources: [Agents/Together_Open_Deep_Research_CookBook.ipynb:1066-1173]()

### 4. Source Filtering and Report Generation

The final phase filters the most relevant sources and synthesizes the gathered information into a comprehensive, well-structured research report with proper citations.

The system uses specialized prompts for:
- Evaluating source relevance and reliability
- Creating structured research reports with sections and citations
- Ensuring clear attribution to maintain credibility

Sources: [Agents/Together_Open_Deep_Research_CookBook.ipynb:253-320]()

## Implementation Architecture

The Open Deep Research Agent uses a functional design pattern where each component has explicit inputs and outputs, making the system highly modular and testable.

```mermaid
graph TD
    subgraph "Core Functions"
        A["generate_initial_queries()"] --> B["perform_search()"]
        B --> C["conduct_iterative_research()"]
        C --> D["Filter Sources (not shown in code)"]
        D --> E["Generate Report (not shown in code)"]
    end
    
    subgraph "Helper Functions"
        F["generate_research_queries()"] --> A
        G["tavily_search()"] --> B
        H["summarize_content()"] --> G
        I["evaluate_research_completeness()"] --> C
    end
    
    subgraph "LLM Operations"
        J["Planning (query generation)"]
        K["JSON Parsing (structured output)"]
        L["Summarization (content processing)"]
        M["Evaluation (gap analysis)"]
    end
    
    J --> F
    K --> F
    L --> H
    J --> I
    K --> I
```

Sources: [Agents/Together_Open_Deep_Research_CookBook.ipynb:344-385](), [Agents/Together_Open_Deep_Research_CookBook.ipynb:540-713](), [Agents/Together_Open_Deep_Research_CookBook.ipynb:1066-1173]()

## Configuration

The Open Deep Research Agent is highly configurable through a set of parameters that control its behavior:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `planning_model` | LLM for research planning and evaluation | `"Qwen/Qwen2.5-72B-Instruct-Turbo"` |
| `json_model` | LLM for structured data parsing | `"meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo"` |
| `summary_model` | LLM for web content summarization | `"meta-llama/Llama-4-Scout-17B-16E-Instruct"` |
| `answer_model` | LLM for final answer synthesis | `"meta-llama/Llama-4-Maverick-17B-128E-Instruct-FP8"` |
| `budget` | Number of research refinement cycles | `2` |
| `max_queries` | Maximum queries per research cycle | `2` |
| `max_sources` | Maximum sources for final synthesis | `10` |
| `max_tokens` | Maximum tokens in generated report | `8192` |

The system also uses specialized prompts for each stage of the research process, which can be customized according to specific research needs.

Sources: [Agents/Together_Open_Deep_Research_CookBook.ipynb:253-320]()

## Data Flow Through the System

The following diagram illustrates how data flows through the Open Deep Research Agent from initial topic to final research report:

```mermaid
graph TD
    A["Research Topic"] --> B["ResearchPlan\n(queries)"]
    B --> C["Web Search Results"]
    C --> D["Processed Content\n(SearchResults)"]
    D --> E["Evaluation\n(gap analysis)"]
    E -->|"Need more info"| F["Additional Queries"]
    F --> C
    E -->|"Research complete"| G["Filtered Sources\n(SourceList)"]
    G --> H["Final Research Report"]

    subgraph "LLM Operations"
        I["generate_research_queries()"]
        J["summarize_content()"]
        K["evaluate_research_completeness()"]
        L["filter_sources() (implied)"]
        M["generate_report() (implied)"]
    end

    A -.-> I -.-> B
    C -.-> J -.-> D
    D -.-> K -.-> E
    G -.-> L
    G -.-> M -.-> H
```

Sources: [Agents/Together_Open_Deep_Research_CookBook.ipynb:1-48](), [Agents/Together_Open_Deep_Research_CookBook.ipynb:78-119](), [Agents/Together_Open_Deep_Research_CookBook.ipynb:344-385](), [Agents/Together_Open_Deep_Research_CookBook.ipynb:540-713](), [Agents/Together_Open_Deep_Research_CookBook.ipynb:1066-1173]()

## Integration with External Systems

The Open Deep Research Agent relies on two primary external systems:

1. **Together AI API**: Provides access to various LLMs for different stages of the research process
2. **Tavily API**: Enables web search capabilities for information gathering

```mermaid
graph TD
    subgraph "Open Deep Research Agent"
        A["Query Generation"]
        B["Information Gathering"]
        C["Content Processing"]
        D["Evaluation and Refinement"]
        E["Report Generation"]
    end
    
    subgraph "Together AI API"
        F["Planning Model\n(Qwen2.5-72B)"]
        G["JSON Model\n(Llama-3.1-70B)"]
        H["Summary Model\n(Llama-4-Scout)"]
        I["Answer Model\n(Llama-4-Maverick)"]
    end
    
    subgraph "Tavily API"
        J["Web Search\nwith raw content"]
    end
    
    A --> F
    A --> G
    B --> J
    C --> H
    D --> F
    D --> G
    E --> I
```

Sources: [Agents/Together_Open_Deep_Research_CookBook.ipynb:253-320]()

## Key Advantages

The Open Deep Research Agent offers several advantages over traditional research methods:

1. **Progressive Exploration**: Starts with initial queries and intelligently explores information, identifying gaps and refining search strategy
2. **Evidence-Based Synthesis**: All findings are grounded in verified sources with proper citations
3. **Adaptive Search with Completeness Evaluation**: Evaluates information gaps against research goals and generates targeted follow-up queries
4. **Source Filtering**: Evaluates and prioritizes the most relevant and reliable sources
5. **Structured Output**: Presents results as well-organized reports with clear sections and citations

Sources: [Agents/Together_Open_Deep_Research_CookBook.ipynb:1-48]()

## Usage Considerations

When using the Open Deep Research Agent, keep in mind:

1. **API Usage**: The system makes multiple LLM calls and web search requests, which can incur costs from service providers
2. **API Keys**: Requires both Together AI and Tavily API keys
3. **Research Quality**: Results depend on the quality of web content available for the research topic
4. **Prompt Engineering**: The system's performance can be enhanced by optimizing the prompts for specific research domains

Sources: [Agents/Together_Open_Deep_Research_CookBook.ipynb:216-244](), [Agents/Together_Open_Deep_Research_CookBook.ipynb:253-320]()

---

# Page: DSPy Agents

# DSPy Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/DSPy/DSPy_Agents.ipynb](Agents/DSPy/DSPy_Agents.ipynb)
- [Agents/DSPy/optimized_react.json](Agents/DSPy/optimized_react.json)
- [images/Agno.png](images/Agno.png)
- [images/ag2.png](images/ag2.png)
- [images/dspy.png](images/dspy.png)
- [images/pydanticai.png](images/pydanticai.png)

</details>



This document describes DSPy Agents in the Together Cookbook, explaining how to optimize LLM-powered agents using DSPy's ReAct module and MIPRO optimizer with the Together AI platform. The focus is on building agents that can improve performance by leveraging prompt optimization strategies.

For information about other agent workflows such as serial chain agents, see [Agent Workflows](#4).

## Overview

DSPy Agents represent a sophisticated framework for designing and optimizing LLM-powered agents that can perform multi-step reasoning and action. This implementation uses DSPy's ReAct module and MIPRO optimizer to improve agent performance, using the Together AI platform for LLM inference.

The key advantage of DSPy Agents is the ability to:
- Define LLM-powered agents with clear input/output specifications
- Equip agents with tools for interacting with external systems (like Wikipedia)
- Optimize prompts automatically using more powerful "teacher" models
- Achieve significant performance improvements without changing the agent's core logic

Sources: [Agents/DSPy/DSPy_Agents.ipynb:6-34]()

## Architecture

The DSPy Agents system integrates several key components to create optimizable agents within the Together Cookbook framework.

```mermaid
graph TD
    subgraph "DSPy Framework"
        A["DSPy ReAct Module"] --> B["Agent Definition"]
        C["DSPy MIPRO Optimizer"] --> B
        B --> D["Optimized Agent"]
    end
    
    subgraph "Together AI Platform"
        E["Together API"] --> F["Llama-3.1-8B-Instruct-Turbo"]
        E --> G["Llama-3.3-70B-Instruct-Turbo"]
    end
    
    subgraph "Tools & Resources"
        H["Wikipedia Search"] --> I["ColBERTv2 Service"]
        J["Fact Verification Dataset"] --> K["HoVer Dataset"]
    end
    
    F --> A
    G --> C
    H --> B
    J --> B
```

Sources: [Agents/DSPy/DSPy_Agents.ipynb:51-63](), [Agents/DSPy/DSPy_Agents.ipynb:155-216]()

## Key Components

### DSPy ReAct Module

The ReAct (Reasoning + Acting) module enables agents to interleave reasoning steps with tool actions to solve complex tasks. In the context of the Together Cookbook implementation, it's used to create a fact-checking agent that can search through Wikipedia to verify claims.

```mermaid
graph LR
    subgraph "ReAct Agent Components"
        A["Signature Definition"] --> B["Tool Configuration"]
        B --> C["Reasoning Loop"]
        C --> D["Tool Execution"]
        D --> C
        C --> E["Final Output"]
    end
    
    subgraph "Tools"
        F["search_wikipedia()"] 
        G["lookup_wikipedia()"]
    end
    
    B -.uses.-> F
    B -.uses.-> G
    D -.calls.-> F
    D -.calls.-> G
```

The core ReAct agent is implemented with the following code pattern:

```python
instructions = "Find all Wikipedia titles relevant to verifying (or refuting) the claim."
signature = dspy.Signature("claim -> titles: list[str]", instructions)
react = dspy.ReAct(signature, tools=[search_wikipedia, lookup_wikipedia], max_iters=20)
```

Sources: [Agents/DSPy/DSPy_Agents.ipynb:234-242]()

### Wikipedia Search Tools

Two primary tools are provided to the agent for interacting with Wikipedia:

1. **search_wikipedia**: Returns the top search results for a query
2. **lookup_wikipedia**: Retrieves the text of a specific Wikipedia page

These tools are implemented to interact with a ColBERTv2 search service that indexes Wikipedia article abstracts.

Sources: [Agents/DSPy/DSPy_Agents.ipynb:155-216]()

### MIPRO Optimizer

MIPRO (Model-guided Instruction Programming and Optimization) is a key component that optimizes the agent's prompts and few-shot examples. It uses a larger, more capable model (70B) as a "teacher" to improve the performance of a smaller, faster model (8B).

```mermaid
graph TD
    subgraph "MIPRO Optimization Process"
        A["Baseline Agent Definition"] --> B["Evaluation Metric"]
        B --> C["Bootstrap Examples"]
        C --> D["Generate Instruction Candidates"]
        D --> E["Evaluate Candidates"]
        E --> F["Select Best Combination"]
        F --> G["Optimized Agent"]
    end
    
    subgraph "Models"
        H["Student Model (8B)"] -.evaluated.-> B
        I["Teacher Model (70B)"] -.generates.-> C
        I -.refines.-> D
    end
    
    subgraph "Datasets"
        J["Training Data"] -.used for.-> C
        K["Validation Data"] -.used for.-> E
    end
```

The optimization is configured and executed with a pattern similar to:

```python
# Configure the optimizer with a teacher model
optimizer = dspy.teleprompt.MIPROv2(
    metric=top5_recall,
    teacher_lm=llama3_70b,
    max_bootstrapped_demos=3,
    max_labeled_demos=9,
)

# Run optimization
optimized_react = optimizer.optimize(react, trainset=trainset, valset=devset)
```

Sources: [Agents/DSPy/DSPy_Agents.ipynb:528-605]()

## Implementation Workflow

The DSPy Agents implementation follows a structured workflow:

1. **Setup the environment**:
   - Configure Together AI API with appropriate models
   - Load and preprocess the evaluation dataset (HoVer dataset)

2. **Define tools and agent**:
   - Implement Wikipedia search and lookup tools
   - Define the agent signature and create a ReAct agent
   - Configure the agent with the tools

3. **Establish evaluation metrics**:
   - Implement the `top5_recall` metric
   - Create an evaluation harness

4. **Evaluate baseline performance**:
   - Run the baseline agent on the validation set
   - Record performance metrics

5. **Optimize with MIPRO**:
   - Configure the MIPRO optimizer with a teacher model
   - Run optimization to generate better prompts and examples
   - Save the optimized agent configuration

6. **Evaluate optimized performance**:
   - Run the optimized agent on the validation set
   - Compare with baseline metrics to measure improvement

Sources: [Agents/DSPy/DSPy_Agents.ipynb:36-499](), [Agents/DSPy/DSPy_Agents.ipynb:520-747]()

## Performance Comparison

The DSPy Agents implementation demonstrates significant performance improvement through optimization. The notebook shows:

- Baseline agent (using 8B model without optimization): 49.3% top-5 recall
- Optimized agent (using 8B model with MIPRO optimization): 70.3% top-5 recall
- Overall improvement: ~21% increase in performance

This improvement is achieved without changing the agent's core logic or requiring the larger 70B model at inference time - only the prompts and examples are optimized.

Sources: [Agents/DSPy/DSPy_Agents.ipynb:314-496](), [Agents/DSPy/DSPy_Agents.ipynb:664-746]()

## Example Use Case: Fact Verification

The primary use case demonstrated in the notebook is fact verification. The agent takes a claim as input and returns a list of Wikipedia titles relevant to verifying or refuting the claim.

```mermaid
sequenceDiagram
    participant User
    participant Agent as "DSPy ReAct Agent"
    participant Search as "search_wikipedia()"
    participant Lookup as "lookup_wikipedia()"
    participant Output as "Final Output"
    
    User->>Agent: Input Claim
    loop Reasoning and Acting
        Agent->>Agent: Reason about next steps
        Agent->>Search: Search for relevant information
        Search-->>Agent: Return search results
        Agent->>Agent: Analyze results
        Agent->>Lookup: Look up specific article
        Lookup-->>Agent: Return article content
        Agent->>Agent: Update reasoning
    end
    Agent->>Output: Return relevant Wikipedia titles
    Output-->>User: List of Titles for Verification
```

Example claim: "The director of the film 'Miss Potter' was nominated for an Academy Award for his work on the film 'Babe'."

The agent would:
1. Search for "Miss Potter director"
2. Learn that Chris Noonan directed "Miss Potter"
3. Search for "Chris Noonan Babe nomination" 
4. Confirm that Chris Noonan was nominated for Academy Awards for "Babe"
5. Return relevant titles: ["Chris Noonan", "Babe (film)", "Miss Potter", ...]

Sources: [Agents/DSPy/DSPy_Agents.ipynb:663-746](), [Agents/DSPy/optimized_react.json:6-64]()

## Integration with Together AI

The DSPy Agents system is integrated with Together AI's platform for LLM access:

```python
llama8b = dspy.LM('together_ai/meta-llama/Meta-Llama-3.1-8B-Instruct-Turbo', 
                 api_key=TOGETHER_API_KEY, 
                 api_base='https://api.together.xyz/v1', 
                 temperature=0.7)

llama3_70b = dspy.LM('together_ai/meta-llama/Llama-3.3-70B-Instruct-Turbo', 
                    api_key=TOGETHER_API_KEY, 
                    api_base='https://api.together.xyz/v1', 
                    temperature=0.7)

dspy.configure(lm=llama8b)
```

This configuration allows DSPy to:
1. Use the 8B model for regular agent execution
2. Use the 70B model specifically for the optimization process
3. Seamlessly handle API calls to Together's platform

Sources: [Agents/DSPy/DSPy_Agents.ipynb:51-63]()

## Using DSPy Agents in Applications

To apply DSPy Agents to your own tasks:

1. **Define your agent signature** with appropriate input/output specifications
2. **Implement necessary tools** specific to your task domain
3. **Create a ReAct agent** configured with your tools
4. **Establish evaluation metrics** relevant to your task
5. **Optimize the agent** using MIPRO with a teacher model
6. **Deploy the optimized agent** for production use

The pattern demonstrated in the cookbook can be extended to various applications where multi-step reasoning and interaction with external systems are required, such as:

- Question answering over specialized knowledge bases
- Multi-step planning for complex tasks
- Information retrieval and synthesis
- Automated research assistants

Sources: [Agents/DSPy/DSPy_Agents.ipynb:234-242](), [Agents/DSPy/DSPy_Agents.ipynb:528-605]()

---

# Page: Search and Embeddings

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

# Page: Semantic Search

# Semantic Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Semantic_Search.ipynb](Semantic_Search.ipynb)
- [images/semantic_search.png](images/semantic_search.png)

</details>



Semantic search is a search technique that focuses on understanding the intent and contextual meaning of search queries to deliver more relevant results. Unlike traditional keyword-based search methods, semantic search leverages vector embeddings to capture the semantic meaning of text, enabling more intelligent and context-aware search experiences.

This page explains how to implement semantic search using the Together AI platform and embedding models. For related topics on enhancing search with reranking, see [Search with Reranking](#5.2), and for visualizing embeddings, see [Embedding Visualization](#5.3).

## How Semantic Search Works

At a high level, semantic search works by converting both the query and documents into vector embeddings (numerical representations in high-dimensional space), then finding documents whose embeddings are most similar to the query embedding.

```mermaid
graph TD
    A["Query"] --> B["Query Embedding"]
    C["Documents"] --> D["Document Embeddings"]
    B --> E["Similarity Calculation"]
    D --> E
    E --> F["Ranked Results"]
    
    subgraph "Pre-processing"
        C
        D
    end
    
    subgraph "Search Time"
        A
        B
        E
        F
    end
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [Semantic_Search.ipynb:15-25]()

The key steps in the semantic search process are:

1. **Document Embedding**: Convert all documents in your corpus into vector embeddings
2. **Query Embedding**: When a search query is received, convert it into the same vector space
3. **Similarity Calculation**: Compute the similarity (typically cosine similarity) between the query vector and all document vectors
4. **Ranking**: Sort documents by similarity score to return the most relevant results

## Implementation with Together AI

Together AI provides pre-trained embedding models that can be used to quickly implement semantic search. The implementation involves setting up the Together client, generating embeddings, and calculating similarity scores.

### Setting Up the Together Client

First, you need to install the Together Python library and initialize the client with your API key:

```mermaid
sequenceDiagram
    participant "Application" as app
    participant "Together Client" as client
    participant "Together API" as api
    
    app->>client: "Initialize(API_KEY)"
    client->>api: "Authenticate"
    api-->>client: "Authentication Success"
    app->>client: "Generate Embeddings(text, model)"
    client->>api: "Request Embeddings"
    api-->>client: "Return Embeddings"
```

Sources: [Semantic_Search.ipynb:85-98]()

### Generating Embeddings

The core of semantic search is the embedding generation process, which converts text into high-dimensional vectors:

```mermaid
graph TD
    A["Input Text"] --> B["Embedding Model"]
    B --> C["Vector Representation"]
    C --> D["Vector Database/Storage"]
    
    subgraph "Embedding Generation"
        A
        B
        C
    end
    
    subgraph "Storage"
        D
    end
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [Semantic_Search.ipynb:182-199]()

The `generate_embeddings` function in the example code handles this process:

1. Takes input texts and model name
2. Calls the Together API to generate embeddings
3. Returns vector representations of the input texts

### Computing Similarity and Ranking

Once you have embeddings for both your documents and query, you can compute similarities and rank the results:

```mermaid
graph LR
    A["Query Vector"] --> C["Cosine Similarity"]
    B["Document Vectors"] --> C
    C --> D["Similarity Scores"]
    D --> E["Sort and Rank"]
    E --> F["Top Results"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [Semantic_Search.ipynb:484-606]()

## Example: Movie Search Implementation

Let's examine the steps in the semantic search example from the cookbook:

1. **Data Preparation**: The example uses a dataset of movies, each with title, overview, and tagline fields.

2. **Document Embedding**: Each movie is represented by concatenating its title, overview, and tagline, which is then embedded using the `BAAI/bge-base-en-v1.5` model.

3. **Query Processing**: A user query like "super hero action movie with a timeline twist" is embedded using the same model.

4. **Similarity Calculation**: Cosine similarity is calculated between the query embedding and all movie embeddings.

5. **Result Ranking**: Movies are ranked by similarity score, and the top results are returned.

### Implementation Components

The semantic search implementation consists of these key components:

```mermaid
graph TD
    A["TogetherClient"] --> B["EmbeddingGenerator"]
    B --> C["DocumentEmbeddings"]
    B --> D["QueryEmbedding"]
    C --> E["SimilarityCalculator"]
    D --> E
    E --> F["ResultRanker"]
    
    subgraph "Together AI"
        A
    end
    
    subgraph "Application Components"
        B
        C
        D
        E
        F
    end
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [Semantic_Search.ipynb:182-199](), [Semantic_Search.ipynb:441-447](), [Semantic_Search.ipynb:484-488]()

## Implementation Details

### Generating Embeddings

The `generate_embeddings` function is the core component for creating vector representations:

```python
def generate_embeddings(input_texts, model_api_string):
    together_client = together.Together(api_key=TOGETHER_API_KEY)
    outputs = together_client.embeddings.create(
        input=input_texts,
        model=model_api_string,
    )
    return [x.embedding for x in outputs.data]
```

This function:
- Accepts a list of input texts and the model identifier
- Uses the Together client to call the embeddings API
- Returns a list of embedding vectors

Sources: [Semantic_Search.ipynb:182-199]()

### Data Preparation

For best results, the example combines relevant text fields to create richer embeddings:

```python
to_embed = []
for movie in movies_data:
    text = ''
    for field in ['title', 'overview', 'tagline']:
        value = movie.get(field, '')
        text += str(value) + ' '
    to_embed.append(text.strip())
```

Sources: [Semantic_Search.ipynb:227-238]()

### Similarity Calculation and Ranking

The example uses cosine similarity from scikit-learn to calculate the similarity between vectors:

```python
from sklearn.metrics.pairwise import cosine_similarity

similarity_scores = cosine_similarity([query_embedding], embeddings)
indices = np.argsort(-similarity_scores)
```

This creates a ranked list of indices, from most similar to least similar.

Sources: [Semantic_Search.ipynb:484-615]()

## Best Practices

For effective semantic search implementations:

1. **Choose the right embedding model**: Different models have strengths for different domains and languages.

2. **Combine relevant fields**: Rather than embedding a single field, combining multiple fields (like title, description, and metadata) can produce richer embeddings.

3. **Precompute embeddings**: Generate and store embeddings for your corpus in advance to avoid recalculating them on each query.

4. **Consider dimensionality**: Higher-dimensional embeddings may capture more nuance but require more storage and computation.

5. **Hybrid approaches**: Consider combining semantic search with keyword search or other techniques for better results.

## Integration Patterns

Semantic search can be integrated into applications in various ways:

```mermaid
graph TD
    A["Application"] --> B["Search Interface"]
    B --> C["Search Service"]
    C --> D["Embedding Service"]
    C --> E["Database/Vector Store"]
    D --> F["Together AI Embeddings"]
    
    subgraph "Frontend"
        A
        B
    end
    
    subgraph "Backend"
        C
        D
        E
    end
    
    subgraph "External Services"
        F
    end
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Common integration patterns include:
- Standalone search service
- Part of a RAG (Retrieval Augmented Generation) system
- Integrated with filtering and faceted search
- Combined with reranking for improved results

Sources: [Semantic_Search.ipynb:15-25]()

## Performance Considerations

When implementing semantic search at scale, consider:

1. **Storage**: Vector databases or specialized indexes can improve retrieval performance
2. **Batch processing**: Generate embeddings in batches rather than individually
3. **Approximation algorithms**: For large datasets, approximate nearest neighbor algorithms can significantly speed up retrieval
4. **Caching**: Frequently used query embeddings can be cached to improve response times

With these considerations in mind, semantic search can provide a powerful way to find semantically related content and improve search experiences across applications.

---

# Page: Search with Reranking

# Search with Reranking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Search_with_Reranking.ipynb](Search_with_Reranking.ipynb)
- [images/reranking.png](images/reranking.png)

</details>



## Purpose and Scope

This page explains how to implement and use reranking techniques to improve semantic search results. While basic semantic search can retrieve relevant documents, reranking provides a more refined ordering of search results by more closely analyzing the relationship between queries and candidate documents. For basic semantic search without reranking, see [Semantic Search](#5.1).

Sources: [Search_with_Reranking.ipynb:19-29]()

## Overview

Reranking is a technique that enhances semantic search by adding a second evaluation phase to the search pipeline. It works by first retrieving a set of candidate documents using standard embedding-based semantic search, and then applying a more sophisticated model to reorder these candidates based on their relevance to the query.

```mermaid
flowchart TD
    subgraph "Two-Phase Search Process"
        A["Query"] --> B["Embedding Generation"]
        B --> C["Initial Retrieval\n(Semantic Search)"]
        C --> D["Top-N Candidates"]
        D --> E["Reranking Phase"]
        E --> F["Final Ranked Results"]
    end
```

Sources: [Search_with_Reranking.ipynb:19-29]()

## Why Use Reranking?

Reranking offers several advantages over basic semantic search:

1. **Improved Precision**: Rerankers can better assess the relevance of documents by analyzing the query and document together.
2. **Computational Efficiency**: By only reranking the top N candidates rather than the entire document set, reranking maintains efficiency.
3. **Context Analysis**: Rerankers can analyze the semantic relationship between query and documents more deeply than embedding-based similarity.

The key difference between embedding-based retrieval and reranking is that:
- Embedding models process the query and documents separately
- Rerankers process the query and each document together as a pair

Sources: [Search_with_Reranking.ipynb:19-29]()

## System Architecture

The reranking search system consists of two main phases:

```mermaid
flowchart TD
    Query["Query"] --> EmbModel["Embedding Model"]
    Docs["Documents"] --> EmbModel
    
    EmbModel --> Embeddings["Document & Query\nEmbeddings"]
    Embeddings --> SimCalc["Similarity\nCalculation"]
    SimCalc --> TopCandidates["Top-N\nCandidates"]
    
    TopCandidates --> Reranker["Reranker Model"]
    Query --> Reranker
    
    Reranker --> FinalResults["Final Ranked\nResults"]
    
    subgraph "Phase 1: Retrieval"
        EmbModel
        Embeddings
        SimCalc
        TopCandidates
    end
    
    subgraph "Phase 2: Reranking"
        Reranker
        FinalResults
    end
```

Sources: [Search_with_Reranking.ipynb:19-29](), [Search_with_Reranking.ipynb:189-194]()

## Implementation Components

### 1. Embedding Generation

The first step is to generate embeddings for all documents in the collection and the query using an embedding model.

```mermaid
classDiagram
    class "generate_embeddings()" {
        +input_texts: List[str]
        +model_api_string: str
        +return: List[List[float]]
    }
    
    class "Together API" {
        +embeddings.create()
    }
    
    "generate_embeddings()" --> "Together API" : calls
```

Key implementation details:
- Function: `generate_embeddings()`
- Input: List of text documents and embedding model identifier
- Output: List of embedding vectors
- Uses Together AI's Python library to generate embeddings
- Default model: `BAAI/bge-base-en-v1.5` (768 dimensions)

Sources: [Search_with_Reranking.ipynb:204-223]()

### 2. Initial Semantic Search

After generating embeddings, the system calculates similarity between the query and all documents.

Key implementation details:
- Uses cosine similarity to measure the distance between vector embeddings
- Returns a sorted list of documents based on similarity scores
- Implementation leverages `sklearn.metrics.pairwise.cosine_similarity`
- Top N results (e.g., 25) are selected as candidates for reranking

Sources: [Search_with_Reranking.ipynb:334-337](), [Search_with_Reranking.ipynb:427-431]()

### 3. Reranking

The reranking phase takes the top N candidates from initial retrieval and reassesses them.

```mermaid
classDiagram
    class "Together.rerank.create()" {
        +model: str
        +query: str
        +documents: List[str]
        +top_n: int
        +return: RerankedResults
    }
    
    class "RerankedResults" {
        +results: List[RerankedDocument]
    }
    
    class "RerankedDocument" {
        +index: int
        +relevance_score: float
    }
    
    "Together.rerank.create()" --> "RerankedResults" : returns
    "RerankedResults" --> "RerankedDocument" : contains
```

Key implementation details:
- Uses the `Together.rerank.create()` method
- Default reranker model: `Salesforce/Llama-Rank-V1`
- Input: Original query and list of candidate documents
- Output: Reordered list of documents with relevance scores
- Can specify `top_n` parameter to limit the number of returned results

Sources: [Search_with_Reranking.ipynb:542-559]()

## Complete Workflow Example

Below is the complete workflow for implementing search with reranking:

1. **Data Preparation**
   - Structure document data for embedding generation
   - Concatenate relevant fields (e.g., title, overview, tagline) to create rich document representations

2. **Generate Document Embeddings**
   - Call `generate_embeddings()` with document texts and embedding model
   - Store resulting vectors for similarity calculation

3. **Process Query**
   - Generate embedding for user query using same model as documents
   - Calculate similarity with all document embeddings
   - Select top N candidates based on similarity scores

4. **Apply Reranking**
   - Pass query and top candidates to reranker model
   - Reranker evaluates each candidate-query pair individually
   - Return final ordered list based on reranker scores

Sources: [Search_with_Reranking.ipynb:258-269](), [Search_with_Reranking.ipynb:280-281](), [Search_with_Reranking.ipynb:334-337](), [Search_with_Reranking.ipynb:542-559]()

## Performance Comparison Example

The following shows an example of how reranking improves search results for the query "super hero mystery action movie about bats":

| Rank | Before Reranking (Semantic Search) | After Reranking (LlamaRank) |
|------|-----------------------------------|----------------------------|
| 1    | The Dark Knight                   | Batman Returns             |
| 2    | Watchmen                          | Batman Begins              |
| 3    | Predator                          | Batman & Robin             |
| 4    | Despicable Me 2                   | Batman v Superman: Dawn of Justice |
| 5    | Night at the Museum: Secret of the Tomb | Super 8              |

As shown in the table, the reranker greatly improved the quality of results by elevating Batman-related movies to the top positions, which better matches the query's intent about superhero movies featuring bats.

Sources: [Search_with_Reranking.ipynb:472-485](), [Search_with_Reranking.ipynb:542-559]()

## Technical Implementation with Together AI

### Required API Calls

1. **Embedding Generation**:
   ```python
   together_client.embeddings.create(
       input=input_texts,
       model=model_api_string,
   )
   ```

2. **Reranking**:
   ```python
   client.rerank.create(
     model="Salesforce/Llama-Rank-V1",
     query=query,
     documents=candidate_documents,
     top_n=5
   )
   ```

### Supported Models

**Embedding Models**:
- `BAAI/bge-base-en-v1.5` (default in example, 768 dimensions)
- Other embedding models available through Together AI platform

**Rerankers**:
- `Salesforce/Llama-Rank-V1` (used in example)

Sources: [Search_with_Reranking.ipynb:204-223](), [Search_with_Reranking.ipynb:542-559]()

## Best Practices

1. **Retrieval Set Size**:
   - Retrieve 15-25 candidates from initial semantic search
   - Pass only these candidates to the reranker to balance quality and efficiency

2. **Document Preparation**:
   - Concatenate multiple fields (title, description, etc.) to create richer document representations
   - This improves the quality of both embedding-based similarity and reranking

3. **Query Formulation**:
   - Use the same query for both initial retrieval and reranking
   - Ensure queries are clear and specific to get the best results

4. **Performance Optimization**:
   - Use efficient embedding models for initial retrieval to handle large document collections
   - Apply reranking only to the most promising candidates to control computational costs

Sources: [Search_with_Reranking.ipynb:19-29](), [Search_with_Reranking.ipynb:258-269]()

## Summary

The Search with Reranking system provides a powerful two-phase approach to information retrieval:

1. A fast embedding-based semantic search to identify candidate documents
2. A detailed reranking phase that more closely examines each candidate's relevance to the query

This combination offers better precision than embedding-based retrieval alone, while maintaining computational efficiency by only applying the more expensive reranking step to a small subset of documents.

Sources: [Search_with_Reranking.ipynb:19-29](), [Search_with_Reranking.ipynb:568-572]()

---

# Page: Embedding Visualization

# Embedding Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Embedding_Visualization.ipynb](Embedding_Visualization.ipynb)
- [images/UMAP.png](images/UMAP.png)

</details>



## Purpose and Scope

This page describes the Embedding Visualization system within the Together Cookbook, which provides tools and techniques for visualizing high-dimensional vector embeddings in lower dimensional spaces. Embedding visualization helps users understand the relationships between different data points in the vector space, identify clusters, and evaluate the quality of embeddings. The system demonstrates how to use Together AI's embedding models to create vector representations of text data and visualize them using dimensionality reduction techniques.

For information about semantic search implementations, see [Semantic Search](#5.1). For details on using reranking techniques with embeddings, see [Search with Reranking](#5.2).

Sources: [Embedding_Visualization.ipynb:6-21]()

## System Overview

The Embedding Visualization system enables the transformation of text data into vector embeddings and their subsequent visualization in lower-dimensional space. This process helps to understand the semantic relationships between different text items by revealing how they cluster in vector space.

### Embedding Visualization Process Flow

```mermaid
flowchart TD
    A["Data Preparation"] --> B["Generate Embeddings"]
    B --> C["Dimensionality Reduction"]
    C --> D["Visualization"]
    
    subgraph "Input"
        A
    end
    
    subgraph "Vector Creation"
        B
    end
    
    subgraph "Processing"
        C
    end
    
    subgraph "Output"
        D
    end

    A1["Text Data\n(e.g., Movie Descriptions)"] --> A
    B1["Together API\nEmbedding Models"] --> B
    C1["UMAP\nAlgorithm"] --> C
    D1["Scatter Plot\nwith Color Coding"] --> D
```

Sources: [Embedding_Visualization.ipynb:14-21](), [Embedding_Visualization.ipynb:242-247]()

## Key Components

### 1. Data Preparation

The system begins with preparing the data for embedding. This involves cleaning text data and concatenating relevant fields to create rich text representations for embedding.

For example, in the movie dataset implementation:
- Movie title, overview, and tagline are concatenated to create a comprehensive text representation
- This combined text better captures the semantic meaning of each movie

```mermaid
flowchart LR
    A["Movie Dataset"] --> B["Text Processing"]
    B --> C["Embedding Input"]
    
    subgraph "Processing Steps"
        B1["Extract Fields\n(title, overview, tagline)"]
        B2["Concatenate\nFields"]
        B3["Clean Text"]
        B1 --> B2 --> B3
    end
    
    B --> B1
    B3 --> C
```

Sources: [Embedding_Visualization.ipynb:323-334]()

### 2. Embedding Generation

The system uses Together AI's embedding API to generate vector representations of the text data. These embeddings capture the semantic meaning of the text in a high-dimensional space.

Key implementation details include:
- Using the `together.embeddings.create()` method to generate embeddings
- Default model: `BAAI/bge-base-en-v1.5` producing 768-dimensional vectors
- Batching of text inputs for efficient processing

Sources: [Embedding_Visualization.ipynb:269-288](), [Embedding_Visualization.ipynb:345-346]()

### 3. Dimensionality Reduction with UMAP

The system employs UMAP (Uniform Manifold Approximation and Projection) to reduce the high-dimensional embeddings to a 2D space for visualization while preserving the relative distances between points.

```mermaid
flowchart TD
    A["High-Dimensional\nEmbeddings (768D)"] --> B["UMAP\nAlgorithm"]
    B --> C["2D Projection\nof Embeddings"]
    
    subgraph "UMAP Configuration"
        D["n_neighbors parameter\n(local structure preservation)"]
        E["min_dist parameter\n(compactness of visualization)"]
        F["n_components=2\n(output dimensions)"]
    end
    
    D --> B
    E --> B
    F --> B
```

Sources: [Embedding_Visualization.ipynb:427-431](), [Embedding_Visualization.ipynb:434-450]()

### 4. Visualization

The final component involves plotting the reduced-dimensional embeddings as a scatter plot, with points colored based on categorical features (like genre) to reveal patterns and clusters.

Sources: [Embedding_Visualization.ipynb:427-450]()

## Implementation Details

### Data Loading and Preparation

The implementation demonstrates loading a JSON dataset of movies and preparing it for embedding by concatenating multiple fields:

```python
# Concatenate the title, overview, and tagline of each movie
to_embed = []
for movie in movies_data[:1000]:
    text = ''
    for field in ['title', 'overview', 'tagline']:
        value = movie.get(field, '')
        text += str(value) + ' '
    to_embed.append(text.strip())
```

Sources: [Embedding_Visualization.ipynb:323-334]()

### Generating Embeddings with Together AI

The system provides a function for generating embeddings using the Together AI API:

```python
def generate_embeddings(input_texts: List[str], model_api_string: str) -> List[List[float]]:
    """Generate embeddings from Together python library.

    Args:
        input_texts: a list of string input texts.
        model_api_string: str. An API string for a specific embedding model of your choice.

    Returns:
        embeddings_list: a list of embeddings. Each element corresponds to the each input text.
    """
    together_client = together.Together(api_key = TOGETHER_API_KEY)
    outputs = together_client.embeddings.create(
        input=input_texts,
        model=model_api_string,
    )
    return [x.embedding for x in outputs.data]
```

The embeddings are generated using a specific model:

```python
# We will use the bge-base-en-v1.5 model to generate embeddings for the movies
embeddings = generate_embeddings(to_embed, 'BAAI/bge-base-en-v1.5')
```

Sources: [Embedding_Visualization.ipynb:269-288](), [Embedding_Visualization.ipynb:345-346]()

### Dimensionality Reduction and Visualization with UMAP

The system uses UMAP for dimensionality reduction and visualization:

```python
import umap
import matplotlib.pyplot as plt

# Create UMAP reducer
reducer = umap.UMAP()

# Perform dimensionality reduction
embedding_2d = reducer.fit_transform(embeddings_np)

# Plot the embeddings
plt.figure(figsize=(10, 8))
scatter = plt.scatter(embedding_2d[:, 0], embedding_2d[:, 1], c=genre_colors, cmap='viridis')
plt.colorbar(scatter)
plt.title('UMAP projection of movie embeddings colored by genre')
plt.show()
```

Sources: [Embedding_Visualization.ipynb:434-450]()

## Usage and Applications

### When to Use Embedding Visualization

Embedding visualization is particularly useful in the following scenarios:

| Scenario | Description | Benefits |
|----------|-------------|----------|
| Exploratory Data Analysis | Understanding the structure of your text data | Identify natural clusters and outliers |
| Embedding Model Evaluation | Comparing different embedding models or parameters | Visual assessment of embedding quality |
| Feature Engineering | Identifying valuable features for downstream tasks | Discover semantic relationships between data points |
| Quality Control | Checking for biases or unexpected patterns in embeddings | Identify and address potential issues early |

Sources: [Embedding_Visualization.ipynb:14-21]()

### Integration with Other Systems

The Embedding Visualization system complements other components in the Together Cookbook:

```mermaid
flowchart TD
    A["Embedding Visualization"] 
    B["Semantic Search"]
    C["RAG Systems"]
    D["Search with Reranking"]
    
    A -->|"informs model\nselection"| B
    A -->|"evaluates embedding\nquality"| C
    A -->|"helps understand\nreranking behavior"| D
    
    subgraph "Related Systems"
        B
        C
        D
    end
```

Sources: [Embedding_Visualization.ipynb:14-21]()

## Example: Movie Dataset Visualization

The example implementation uses a dataset of movies to demonstrate the embedding visualization process:

1. Movies are represented by their title, overview, and tagline
2. Embeddings are generated using the BAAI/bge-base-en-v1.5 model
3. UMAP reduces the 768-dimensional embeddings to 2 dimensions
4. Movies are visualized with colors representing their primary genre

The visualization reveals how movies of similar genres tend to cluster together in the embedding space, demonstrating that the embedding model captures meaningful semantic relationships between movies.

Sources: [Embedding_Visualization.ipynb:171-221](), [Embedding_Visualization.ipynb:427-450]()

---

# Page: Applications and Use Cases

# Applications and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Knowledge_Graphs_with_Structured_Outputs.ipynb](Knowledge_Graphs_with_Structured_Outputs.ipynb)
- [PDF_to_Podcast.ipynb](PDF_to_Podcast.ipynb)
- [Structured_Text_Extraction_from_Images.ipynb](Structured_Text_Extraction_from_Images.ipynb)
- [Summarization_Evaluation.ipynb](Summarization_Evaluation.ipynb)
- [images/BERTScore.png](images/BERTScore.png)
- [images/MoA_podcast.mp4](images/MoA_podcast.mp4)
- [images/cluster.png](images/cluster.png)
- [images/structured_text_image.png](images/structured_text_image.png)
- [images/summarization.png](images/summarization.png)

</details>



This section explores practical applications built using Together AI's models, demonstrating real-world implementations that leverage the techniques covered elsewhere in the cookbook. The applications here show how to combine multiple AI capabilities into complete end-to-end solutions for various business and informational needs.

For information about general RAG systems, see [Retrieval-Augmented Generation (RAG)](#2). For agent workflows, see [Agent Workflows](#4). For search and embedding systems, see [Search and Embeddings](#5).

## Overview of Applications

The Together Cookbook demonstrates several stand-alone applications that solve specific business problems:

```mermaid
graph TD
    A["Together AI Applications"] --> B["PDF to Podcast"]
    A --> C["Text Extraction from Images"]
    A --> D["Knowledge Graph Generation"]
    A --> E["Summarization Evaluation"]
    
    B --> B1["PDF Text Extraction"]
    B --> B2["Script Generation with LLMs"]
    B --> B3["Text-to-Speech Conversion"]
    
    C --> C1["Vision Model Text Recognition"]
    C --> C2["Structured JSON Extraction"]
    C --> C3["Schema Validation"]
    
    D --> D1["Knowledge Graph Schema Definition"]
    D --> D2["LLM-based Node/Edge Extraction"]
    D --> D3["Graph Visualization"]
    
    E --> E1["Document Summarization"]
    E --> E2["BERTScore Evaluation"]
    E --> E3["Summary Quality Assessment"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: 
- PDF_to_Podcast.ipynb
- Structured_Text_Extraction_from_Images.ipynb
- Knowledge_Graphs_with_Structured_Outputs.ipynb
- Summarization_Evaluation.ipynb

## PDF to Podcast

The PDF to Podcast application demonstrates converting PDF documents into podcast-style audio content, creating an engaging conversation between a host and guest that discusses the document's content.

### Architecture

```mermaid
sequenceDiagram
    participant User
    participant PDFReader as "PDF Reader (PyPDF)"
    participant LLM as "Llama-3.1-70B with JSON Mode"
    participant TTS as "Text-to-Speech (Cartesia)"
    
    User->>PDFReader: Input PDF document
    PDFReader->>LLM: Extract text content
    LLM->>LLM: Generate structured dialogue script
    LLM->>TTS: Host and guest dialogue lines
    TTS->>User: Audio podcast
    
    Note over LLM: Uses DialogueItem and Dialogue Pydantic models
```

Sources:
- [PDF_to_Podcast.ipynb:228-241](). DialogueItem and Dialogue Pydantic models
- [PDF_to_Podcast.ipynb:421-437](). PDF text extraction function
- [PDF_to_Podcast.ipynb:326-339](). LLM function for script generation

### Implementation Details

The application works in three main stages:

1. **PDF Content Extraction**: Uses PyPDF to extract text content from a PDF document:

```python
def get_PDF_text(file: str):
    text = ''
    try:
        with Path(file).open("rb") as f:
            reader = PdfReader(f)
            text = "\n\n".join([page.extract_text() for page in reader.pages])
    except Exception as e:
        raise f"Error reading the PDF file: {str(e)}"
    return text
```

2. **Structured Dialogue Generation**: Uses Llama-3.1-70B with JSON mode to generate a conversation script following a specific Pydantic schema. The model generates a conversation between a host (Jane) and a guest discussing the PDF content:

```python
class DialogueItem(BaseModel):
    """A single dialogue item."""
    speaker: Literal["Host (Jane)", "Guest"]
    text: str

class Dialogue(BaseModel):
    """The dialogue between the host and guest."""
    scratchpad: str
    name_of_guest: str
    dialogue: List[DialogueItem]
```

3. **Text-to-Speech Conversion**: Converts the dialogue into audio using the Cartesia text-to-speech API, assigning different voices to the host and guest speakers.

### Use Cases

- Converting academic papers into accessible audio discussions
- Creating explanatory content from technical documents
- Making educational materials more engaging through conversation
- Accessibility applications for visual or reading impairments

Sources:
- [PDF_to_Podcast.ipynb:228-241](). Pydantic models
- [PDF_to_Podcast.ipynb:252-306](). System prompt for podcast generation
- [PDF_to_Podcast.ipynb:326-365](). LLM integration

## Text Extraction from Images

This application demonstrates how to extract structured text from images, particularly useful for applications like receipt processing, document digitization, and form data extraction.

### Architecture

```mermaid
flowchart TD
    A["Input Image"] --> B["meta-llama/Llama-3.2-90B-Vision-Instruct"]
    B --> C["Extracted Text Description"]
    C --> D["meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo with JSON Mode"]
    D --> E["Structured JSON Output"]
    
    subgraph "Pydantic Schema"
        F["Item"] --> G["Receipt"]
    end
    
    E -.-> G
    
    subgraph "Image Processing"
        A
        B
    end
    
    subgraph "Structured Data Extraction"
        C
        D
        E
    end
```

Sources:
- [Structured_Text_Extraction_from_Images.ipynb:129-137](). Pydantic schema definition
- [Structured_Text_Extraction_from_Images.ipynb:178-196](). Vision model extraction
- [Structured_Text_Extraction_from_Images.ipynb:268-284](). JSON structure extraction

### Implementation Details

The application follows a two-stage process:

1. **Raw Text Extraction from Images**: Uses Llama 3.2 90B Vision to analyze the image and extract raw text information:

```python
response = client.chat.completions.create(
    model="meta-llama/Llama-3.2-90B-Vision-Instruct-Turbo",
    messages=[
        {
            "role": "user",
            "content": [
                {"type": "text", "text": getDescriptionPrompt},
                {
                    "type": "image_url",
                    "image_url": {
                        "url": imageUrl,
                    },
                },
            ],
        }
    ],
)
```

2. **Structured Data Extraction**: Uses Llama 3.1 70B with JSON mode to convert the raw text into a structured format defined by Pydantic models:

```python
class Item(BaseModel):
    name: str
    price: float
    quantity: int = Field(default=1)

class Receipt(BaseModel):
    items: list[Item]
    total: float
```

The final output is a structured JSON object representing the extracted data from the image, which can be easily integrated into downstream applications.

### Use Cases

- Receipt and invoice processing
- ID document information extraction
- Form data digitization
- Business card scanning
- Document management and archiving

Sources:
- [Structured_Text_Extraction_from_Images.ipynb:129-137](). Data models
- [Structured_Text_Extraction_from_Images.ipynb:172-196](). Vision model integration
- [Structured_Text_Extraction_from_Images.ipynb:268-284](). JSON extraction

## Knowledge Graph Generation

This application demonstrates how to generate knowledge graphs from text using LLMs and structured output formats. It extracts entities and their relationships to create a visual representation of information.

### Architecture

```mermaid
flowchart TD
    A["Input Text"] --> B["meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo"]
    B --> C["JSON Structure with Nodes and Edges"]
    C --> D["GraphViz Visualization"]
    
    subgraph "Pydantic Schema"
        E["Node(id, label)"] --> F["Edge(source, target, label)"]
        F --> G["KnowledgeGraph(nodes, edges)"]
    end
    
    subgraph "Knowledge Graph Generator"
        A
        B
        C
    end
    
    subgraph "Visualization"
        D
    end
    
    C -.-> G
    G -.-> D
```

Sources:
- [Knowledge_Graphs_with_Structured_Outputs.ipynb:135-146](). Knowledge graph schema definitions
- [Knowledge_Graphs_with_Structured_Outputs.ipynb:214-234](). LLM graph generation function
- [Knowledge_Graphs_with_Structured_Outputs.ipynb:310-325](). Graph visualization function

### Implementation Details

The application has three main components:

1. **Knowledge Graph Schema Definition**: Uses Pydantic models to define the structure of nodes, edges, and the complete knowledge graph:

```python
class Node(BaseModel, frozen=True):
    id: int
    label: str

class Edge(BaseModel, frozen=True):
    source: int
    target: int
    label: str

class KnowledgeGraph(BaseModel):
    nodes: List[Node] = Field(..., default_factory=list)
    edges: List[Edge] = Field(..., default_factory=list)
```

2. **LLM-based Knowledge Graph Generation**: Uses Llama 3.1 70B with JSON mode to generate a knowledge graph from an input text, conforming to the defined schema:

```python
def generate_graph(input) -> KnowledgeGraph:
    extract = together.chat.completions.create(
        messages=[
            {
                "role": "user",
                "content": f"Build a knowledge graph to explain: {input}. Only answer in JSON.",
            }
        ],
        model="meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo",
        response_format={
            "type": "json_object",
            "schema": KnowledgeGraph.model_json_schema(),
        },
    )
    output = json.loads(extract.choices[0].message.content)
    return output
```

3. **Graph Visualization**: Uses GraphViz to create a visual representation of the knowledge graph:

```python
def visualize_knowledge_graph(kg):
    dot = Digraph(comment="Knowledge Graph", format='png')
    # Add nodes
    for node in kg['nodes']:
        dot.node(str(node['id']), node['label'])
    # Add edges
    for edge in kg['edges']:
        dot.edge(str(edge['source']), str(edge['target']), label=edge['label'])
    # Render the graph
    output_path = dot.render("knowledge_graph", view=True)
```

### Use Cases

- Extracting entity relationships from documents
- Creating explainable representations of complex information
- Building knowledge bases from unstructured text
- Educational content visualization
- Research paper analysis

Sources:
- [Knowledge_Graphs_with_Structured_Outputs.ipynb:135-146](). Knowledge graph schema definitions
- [Knowledge_Graphs_with_Structured_Outputs.ipynb:214-234](). LLM graph generation function
- [Knowledge_Graphs_with_Structured_Outputs.ipynb:310-325](). Graph visualization function

## Summarization Evaluation

This application demonstrates how to generate summaries of documents and evaluate their quality using BERTScore, providing insights into which parts of the original document are preserved in the summary.

### Architecture

```mermaid
flowchart TD
    A["Input Document"] --> B["Document Chunking"]
    B --> C["LLM Summarization"]
    C --> D["Generated Summary"]
    D --> E["BERTScore Evaluation"]
    A --> E
    E --> F["Summary Quality Metrics"]
    
    subgraph "Document Processing"
        A
        B
    end
    
    subgraph "Summary Generation"
        C
        D
    end
    
    subgraph "Quality Evaluation"
        E
        F
    end
```

Sources:
- [Summarization_Evaluation.ipynb:42-49](). Introduction to summarization approaches
- [Summarization_Evaluation.ipynb:168-236](). Document processing and summary generation
- [Summarization_Evaluation.ipynb:257-286](). BERTScore evaluation

### Implementation Details

The application consists of three main stages:

1. **Document Processing**: Loads and processes the input document, potentially splitting it into chunks if it exceeds the model's context length.

2. **Summary Generation**: Uses an LLM to generate a concise summary of the document:

```python
def summarize_text(input_text, system_prompt):
    response = client.chat.completions.create(
        model="meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": input_text}
        ],
        temperature=0.7,
        max_tokens=1024
    )
    return response.choices[0].message.content
```

3. **BERTScore Evaluation**: Evaluates how well the summary captures different parts of the original document using BERTScore, which measures semantic similarity between text segments:

```python
def calculate_bert_scores(chunks, summary):
    P, R, F1 = bert_score.score(
        [summary] * len(chunks),
        chunks,
        lang="en",
        rescale_with_baseline=True
    )
    return P.numpy(), R.numpy(), F1.numpy()
```

The application visualizes the BERTScore results, showing which parts of the original document are well-represented in the summary and which parts might be missing.

### Use Cases

- Evaluating summary quality for document processing systems
- Improving summarization prompts through evaluation
- Understanding information loss in text summarization
- Developing better document summarization techniques
- Research on text compression and information retention

Sources:
- [Summarization_Evaluation.ipynb:42-49](). Summarization techniques overview
- [Summarization_Evaluation.ipynb:168-236](). Document handling and summarization
- [Summarization_Evaluation.ipynb:257-286](). Evaluation with BERTScore

## Integration Patterns

The applications presented in this section can be integrated together or with other components from the Together Cookbook to create more complex solutions.

```mermaid
graph TD
    A["RAG Systems"] --> B["Knowledge Graph Generation"]
    C["Agent Workflows"] --> D["PDF to Podcast"]
    E["Search & Embeddings"] --> F["Summarization Evaluation"]
    G["Vision Models"] --> H["Text Extraction from Images"]
    
    B --> I["Enhanced Document Understanding"]
    D --> I
    F --> I
    H --> I
    
    subgraph "Together API Integration Points"
        J["Text Generation Models"]
        K["Vision-Language Models"]
        L["Embedding Models"]
        M["JSON Mode"]
    end
    
    J --- D
    J --- B
    J --- F
    K --- H
    L --- F
    M --- B
    M --- H
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources:
- PDF_to_Podcast.ipynb
- Structured_Text_Extraction_from_Images.ipynb
- Knowledge_Graphs_with_Structured_Outputs.ipynb
- Summarization_Evaluation.ipynb

## Conclusion

The applications demonstrated in this section showcase how to build practical solutions using Together AI's models. They serve as starting points for developing custom applications that combine multiple AI capabilities to solve specific business problems.

Key takeaways from these applications include:

1. Using JSON mode and Pydantic models for structured output generation
2. Combining vision and language models for multimodal applications
3. Evaluating AI-generated content quality with metrics like BERTScore
4. Visualizing complex information with techniques like knowledge graphs
5. Converting between different content formats (text to audio, image to text)

These applications can be extended and adapted to meet specific requirements for various industries and use cases.

Sources:
- PDF_to_Podcast.ipynb
- Structured_Text_Extraction_from_Images.ipynb
- Knowledge_Graphs_with_Structured_Outputs.ipynb
- Summarization_Evaluation.ipynb

---

# Page: PDF to Podcast

# PDF to Podcast

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PDF_to_Podcast.ipynb](PDF_to_Podcast.ipynb)
- [images/MoA_podcast.mp4](images/MoA_podcast.mp4)

</details>



## Purpose and Scope

This document describes the PDF to Podcast system, which converts PDF documents into audio podcasts featuring a conversation between a host and a guest discussing the PDF's content. The system uses large language models (LLMs) to generate a natural-sounding dialogue script from the PDF text, and text-to-speech (TTS) technology to bring this dialogue to life as an audio podcast.

Sources: [PDF_to_Podcast.ipynb:6-19]()

## System Overview

The PDF to Podcast system transforms academic papers, articles, and other PDF documents into engaging podcast-style conversations. It extracts text from PDFs, uses LLMs to generate a conversational script about the content, and then applies TTS to create the final audio podcast.

```mermaid
graph LR
    A["PDF Document"] --> B["PDF Processor"]
    B --> C["Extracted Text"]
    C --> D["Script Generator (LLM)"]
    D --> E["Podcast Script"]
    E --> F["TTS Converter"]
    F --> G["Podcast Audio"]
```

Sources: [PDF_to_Podcast.ipynb:52-60](), [PDF_to_Podcast.ipynb:7-9]()

## Key Components

### PDF Text Extraction

The system uses PyPDF to extract text content from PDF documents. This component handles reading PDF files and converting them into plain text that can be processed by the language model.

```mermaid
graph TD
    subgraph "PDF Processing"
        A["PDF File"] --> B["get_PDF_text()"]
        B --> C["Extracted Text"]
    end
    
    subgraph "Error Handling"
        B --> D["Check file readability"]
        B --> E["Verify text length < 131,072 chars"]
    end
```

The `get_PDF_text` function reads a PDF file page by page, extracts the text content, and concatenates it with newline separators. It also performs validation to ensure the text doesn't exceed the context length limit of the LLM.

Sources: [PDF_to_Podcast.ipynb:421-438]()

### Dialogue Structure

The conversation structure is defined using Pydantic models, which provide a clear schema for the LLM output:

```mermaid
classDiagram
    Dialogue "1" *-- "many" DialogueItem
    
    class DialogueItem {
        speaker: "Host (Jane)" | "Guest"
        text: str
    }
    
    class Dialogue {
        scratchpad: str
        name_of_guest: str
        dialogue: List[DialogueItem]
    }
```

- `DialogueItem`: Represents a single line of dialogue with a speaker (either "Host (Jane)" or "Guest") and the text they speak
- `Dialogue`: Contains the full script, including a scratchpad for the LLM to brainstorm ideas, the name of the guest, and a list of dialogue items

The scratchpad allows the LLM to plan the conversation flow before generating the actual dialogue, improving coherence and structure.

Sources: [PDF_to_Podcast.ipynb:211-219](), [PDF_to_Podcast.ipynb:229-242]()

### Script Generation with LLM

The system uses the Together AI platform to access large language models (specifically Llama-3.1-70B) for script generation. The process involves:

```mermaid
graph TD
    A["Extracted PDF Text"] --> B["System Prompt"]
    A --> C["call_llm()"]
    B --> C
    C --> D["JSON Response"]
    D --> E["generate_script()"]
    E --> F["Structured Dialogue Object"]
    
    subgraph "Error Handling"
        E --> G["Validation Error?"]
        G -- "Yes" --> H["Retry with Error Context"]
        H --> C
        G -- "No" --> F
    end
```

The script generation process:
1. The extracted PDF text and a detailed system prompt are sent to the LLM
2. The `call_llm` function makes an API request to the Together AI platform
3. The model generates a structured JSON response
4. The `generate_script` function validates the response using the Pydantic schema
5. If validation fails, it retries with error context
6. The result is a structured dialogue object

The system prompt instructs the LLM to create a podcast-like conversation that:
- Analyzes the input text to identify key topics and insights
- Creates a natural dialogue between a host (Jane) and a guest expert
- Includes verbal fillers and natural interruptions for authenticity
- Maintains appropriate pacing and structure
- Keeps each line of dialogue under 100 characters for optimal TTS performance

Sources: [PDF_to_Podcast.ipynb:253-306](), [PDF_to_Podcast.ipynb:326-339](), [PDF_to_Podcast.ipynb:350-365]()

### Text-to-Speech Conversion

The final component converts the generated script into an audio podcast using Cartesia's TTS service:

```mermaid
graph TD
    A["Dialogue Object"] --> B["WebSocket Connection"]
    B --> C["For Each Line"]
    C --> D{"Speaker = Host or Guest?"}
    D -- "Host" --> E["Use Host Voice ID"]
    D -- "Guest" --> F["Use Guest Voice ID"]
    E --> G["Send to TTS Service"]
    F --> G
    G --> H["Audio Buffer"]
    H --> I["Write to PCM File"]
    I --> J["Convert to WAV"]
    J --> K["Final Podcast Audio"]
```

The TTS conversion process:
1. Establish a WebSocket connection to the Cartesia TTS service
2. For each line in the dialogue:
   - Determine the appropriate voice ID based on the speaker (host or guest)
   - Send the text to the TTS service with the selected voice
   - Receive audio buffers and write them to a file
3. Convert the raw PCM audio to a WAV file using FFmpeg
4. Play or distribute the final podcast audio

Each speaker has a distinct voice, creating a more natural and engaging listening experience.

Sources: [PDF_to_Podcast.ipynb:534-539](), [PDF_to_Podcast.ipynb:567-611]()

## Integration and Data Flow

The complete PDF to Podcast system integrates these components into a seamless pipeline:

```mermaid
sequenceDiagram
    participant User
    participant PDFProcessor as "PDF Processor (PyPDF)"
    participant LLM as "LLM (Llama-3.1-70B)"
    participant TTS as "TTS Service (Cartesia)"
    
    User->>PDFProcessor: Provide PDF file
    PDFProcessor->>PDFProcessor: Extract text with get_PDF_text()
    PDFProcessor->>LLM: Send extracted text
    Note over LLM: Process with system prompt
    LLM->>LLM: Generate structured script
    LLM-->>User: Return Dialogue object
    
    User->>TTS: Send dialogue lines
    loop For each line in dialogue
        TTS->>TTS: Select voice based on speaker
        TTS->>TTS: Generate audio segment
        TTS-->>User: Stream audio buffer
    end
    
    User->>User: Combine audio segments
    User->>User: Convert to WAV format
    Note over User: Final podcast ready
```

The primary interfaces between components:
- PDF Processing → Script Generation: Plain text from PDF
- Script Generation → TTS Conversion: Structured dialogue object with speaker assignments
- TTS Conversion → Output: Audio buffers combined into a WAV file

Sources: [PDF_to_Podcast.ipynb:171-192](), [PDF_to_Podcast.ipynb:420-469](), [PDF_to_Podcast.ipynb:480-528](), [PDF_to_Podcast.ipynb:565-611]()

## API Integration

The system integrates with two external APIs:

1. **Together AI API**: For accessing large language models
   - Used for script generation from PDF text
   - Specifically uses the `meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo` model
   - Configured to output structured JSON matching the dialogue schema

2. **Cartesia API**: For text-to-speech conversion
   - Used to generate natural-sounding voices for the host and guest
   - Supports voice selection with unique voice IDs
   - Streams audio via WebSocket connection

```mermaid
graph TD
    subgraph "External APIs"
        A["Together AI API"] --- B["LLM Access"]
        C["Cartesia API"] --- D["TTS Service"]
    end
    
    subgraph "PDF to Podcast System"
        E["Script Generator"] --- A
        F["Audio Generator"] --- C
    end
```

Sources: [PDF_to_Podcast.ipynb:196-205](), [PDF_to_Podcast.ipynb:326-339](), [PDF_to_Podcast.ipynb:567-578]()

## Usage Example

The notebook demonstrates the complete flow using an academic paper ("Mixture-of-Agents Enhances Large Language Model Capabilities") as an example. The process generates a podcast that explains complex AI research in an accessible conversational format.

The workflow follows these steps:
1. Install required dependencies
2. Set up API clients for Together AI and Cartesia
3. Define the dialogue structure using Pydantic models
4. Create the system prompt for LLM guidance
5. Implement functions for calling the LLM and generating the script
6. Load and extract text from the PDF
7. Generate the script using the LLM
8. Convert the script to audio using TTS
9. Output the final podcast as a WAV file

Sources: [PDF_to_Podcast.ipynb:370-376](), [PDF_to_Podcast.ipynb:440-468](), [PDF_to_Podcast.ipynb:477-529](), [PDF_to_Podcast.ipynb:564-611]()

## Technical Considerations

### Dependencies

The system relies on several key libraries:
- `pypdf`: For reading and extracting text from PDF files
- `together`: To access Together AI's language models
- `cartesia`: To access the TTS service
- `pydantic`: For defining and validating data structures
- `ffmpeg`: For audio file conversion and processing

### Performance and Limitations

- **PDF Text Extraction**: Limited by the quality and structure of the original PDF
- **Context Length**: The system checks that extracted text is under 131,072 characters to fit within the LLM's context window
- **Script Generation**: The output quality depends on the LLM's capabilities and the system prompt
- **Audio Quality**: Dependent on the TTS service's voice models
- **Processing Time**: End-to-end processing can take several minutes, depending on PDF size and complexity

Sources: [PDF_to_Podcast.ipynb:420-438](), [PDF_to_Podcast.ipynb:161-168]()

## Conclusion

The PDF to Podcast system demonstrates a practical application of LLMs and TTS technology to transform technical content into an accessible audio format. By converting dense PDF documents into conversational podcasts, the system makes information more engaging and easier to consume.

---

# Page: Text Extraction from Images

# Text Extraction from Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Structured_Text_Extraction_from_Images.ipynb](Structured_Text_Extraction_from_Images.ipynb)
- [images/structured_text_image.png](images/structured_text_image.png)

</details>



## Purpose and Scope

This document describes the system for extracting structured text data from images using vision-language models (VLMs) in the Together Cookbook. The system demonstrates how to convert unstructured visual information into structured, machine-readable formats like JSON. It specifically covers the extraction of textual data from documents such as receipts and invoices, but the approach can be applied to other image types containing text.

Sources: [Structured_Text_Extraction_from_Images.ipynb:15-21]()

## System Overview

The text extraction system employs a two-stage approach:

1. **Image Analysis**: A vision-language model examines the image and extracts the text content
2. **Structured Formatting**: A language model with structured output capabilities converts the extracted text into a well-defined JSON format

This approach combines the visual understanding capabilities of VLMs with the structured output generation of LLMs to create a powerful data extraction pipeline.

Sources: [Structured_Text_Extraction_from_Images.ipynb:157-160](), [Structured_Text_Extraction_from_Images.ipynb:253-257]()

## System Architecture

### High-Level Architecture

```mermaid
flowchart LR
    subgraph "Input"
        A["Image\nContaining Text"]
    end
    
    subgraph "Processing"
        B["Vision Model\n(Llama 3.2 90B Vision)"]
        C["LLM with JSON Mode\n(Llama 3.1 70B)"]
        D["JSON Schema\n(Pydantic Model)"]
    end
    
    subgraph "Output"
        E["Structured JSON\nData"]
    end
    
    A --> B
    B --"Extracted Text"--> C
    D --"Schema Definition"--> C
    C --> E
```

Sources: [Structured_Text_Extraction_from_Images.ipynb:157-160](), [Structured_Text_Extraction_from_Images.ipynb:253-257]()

### Components and Data Flow

```mermaid
sequenceDiagram
    participant User
    participant TogetherClient as "Together Client"
    participant VisionModel as "Llama 3.2 90B Vision"
    participant LLM as "Llama 3.1 70B"
    participant PydanticModel as "Pydantic Schema"
    
    User->>TogetherClient: Provide image URL
    TogetherClient->>VisionModel: Send image + extraction prompt
    VisionModel->>TogetherClient: Return extracted text information
    TogetherClient->>LLM: Send extracted information
    PydanticModel->>LLM: Provide JSON schema
    LLM->>TogetherClient: Return structured JSON
    TogetherClient->>User: Deliver parsed JSON object
```

Sources: [Structured_Text_Extraction_from_Images.ipynb:168-196](), [Structured_Text_Extraction_from_Images.ipynb:268-284]()

## Implementation Components

### 1. Data Structure Definition

The system uses Pydantic models to define the structure of the data to be extracted. For the receipt example, two models are defined:

1. `Item` - representing an individual line item on a receipt
2. `Receipt` - containing a list of items and a total amount

```python
class Item(BaseModel):
    name: str
    price: float
    quantity: int = Field(default=1)

class Receipt(BaseModel):
    items: list[Item]
    total: float
```

These Pydantic models serve two important purposes:
- They define the expected structure of the extracted data
- They provide a JSON schema that guides the structured output generation

Sources: [Structured_Text_Extraction_from_Images.ipynb:126-137]()

### 2. Vision Model Processing

The system uses `meta-llama/Llama-3.2-90B-Vision-Instruct-Turbo` to process the image and extract the relevant text information. This involves:

1. Creating a Together client instance
2. Formulating a prompt that instructs the model what to look for
3. Sending the image URL and prompt to the vision model
4. Receiving a text description of the image content

The model is instructed to identify specific pieces of information (e.g., item names, prices, and quantities) through a targeted prompt.

Sources: [Structured_Text_Extraction_from_Images.ipynb:168-196]()

### 3. Structured JSON Generation

After obtaining text information from the vision model, the system uses `meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo` with JSON mode to convert this information into structured JSON:

1. The extracted text is sent to the LLM
2. A JSON schema derived from the Pydantic models is provided
3. The LLM is instructed to output only valid JSON conforming to that schema
4. The resulting JSON is parsed into a Python object

The schema enforcement ensures that the output strictly follows the defined structure, making it immediately usable in downstream applications.

Sources: [Structured_Text_Extraction_from_Images.ipynb:268-284](), [Structured_Text_Extraction_from_Images.ipynb:396-397]()

## Usage Example

The system is demonstrated with an example of extracting line items from a receipt image:

| Step | Description |
|------|-------------|
| 1 | Define Pydantic models for the receipt structure |
| 2 | Initialize the Together client with an API key |
| 3 | Send the receipt image to the vision model with an extraction prompt |
| 4 | Pass the extracted text to the LLM with the JSON schema |
| 5 | Parse the resulting JSON output |

The full workflow can be run from a Jupyter notebook environment with the Together Python SDK installed.

Sources: [Structured_Text_Extraction_from_Images.ipynb:168-196](), [Structured_Text_Extraction_from_Images.ipynb:268-284](), [Structured_Text_Extraction_from_Images.ipynb:396-397]()

## Limitations and Optimizations

### Current Limitations

The system's effectiveness depends on several factors:

1. **OCR Accuracy**: The vision model's ability to correctly recognize text in images
2. **Structure Recognition**: The model's capacity to understand the semantic structure of documents
3. **Zero-shot Performance**: The models are using general instructions without domain-specific training

In the example provided, the model was able to extract many line items correctly but missed some information, demonstrating these limitations.

Sources: [Structured_Text_Extraction_from_Images.ipynb:245-246]()

### Potential Optimizations

For production applications, several improvements could be made:

1. **Model Fine-tuning**: Visual instruction tuning on domain-specific images (e.g., receipts, invoices)
2. **Prompt Engineering**: Developing more effective prompts for specific document types
3. **Post-processing**: Adding validation steps to verify the extracted data

The notebook specifically recommends fine-tuning the vision model on a domain-specific dataset to improve accuracy for production scenarios.

Sources: [Structured_Text_Extraction_from_Images.ipynb:403-406]()

## Related Resources

For more information about:
- JSON mode capabilities, refer to the Together AI documentation
- Fine-tuning vision models, see the fine-tuning guide in the Together Cookbook

Sources: [Structured_Text_Extraction_from_Images.ipynb:403-406]()

---

# Page: Knowledge Graph Generation

# Knowledge Graph Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Knowledge_Graphs_with_Structured_Outputs.ipynb](Knowledge_Graphs_with_Structured_Outputs.ipynb)
- [images/cluster.png](images/cluster.png)

</details>



## Purpose and Scope

This wiki page covers the process of generating knowledge graphs using Large Language Models (LLMs) with structured outputs. It explains how to transform unstructured text into structured knowledge graph representations that can be visualized and analyzed. The system leverages Together AI's JSON mode to extract structured knowledge from text and GraphViz to visualize the resulting knowledge graphs.

## Overview

Knowledge graphs are structured representations of information that show relationships between entities. They consist of nodes (representing entities) and edges (representing relationships between those entities). This system allows users to automatically generate knowledge graphs from text inputs by using LLMs to extract meaningful relationships in a structured format.

```mermaid
graph TD
    A["Text Input"] --> B["LLM with JSON Mode"]
    B --> C["Structured Knowledge Graph Data"]
    C --> D["GraphViz Visualization"]
    
    classDef node stroke-width:2px;
    class A,B,C,D node;
```

Sources: [Knowledge_Graphs_with_Structured_Outputs.ipynb:1-22]()

## System Architecture

The knowledge graph generation system follows a simple pipeline architecture that transforms unstructured text into structured graph visualizations:

```mermaid
flowchart LR
    A["Input Text"] --> B["Together AI\nJSON Mode API"]
    B --> C["Structured JSON Output"]
    C --> D["Pydantic Models\n(KnowledgeGraph)"]
    D --> E["GraphViz\nVisualization"]
    
    subgraph "Schema Definition"
        F["Node Class"] 
        G["Edge Class"]
        H["KnowledgeGraph Class"]
    end
    
    F --> D
    G --> D
    H --> D
    
    classDef component stroke-width:2px;
    class A,B,C,D,E,F,G,H component;
```

Sources: 
- [Knowledge_Graphs_with_Structured_Outputs.ipynb:14-22]()
- [Knowledge_Graphs_with_Structured_Outputs.ipynb:113-147]()
- [Knowledge_Graphs_with_Structured_Outputs.ipynb:198-205]()

## Implementation Components

### 1. Required Dependencies

The system requires the following libraries:
- Together AI client library
- GraphViz for visualization
- Pydantic for schema definitions

```python
# Required libraries
from together import Together
import together
import os, json
from pydantic import BaseModel, Field
from typing import List
from graphviz import Digraph
```

Sources: [Knowledge_Graphs_with_Structured_Outputs.ipynb:88-106](), [Knowledge_Graphs_with_Structured_Outputs.ipynb:132-133](), [Knowledge_Graphs_with_Structured_Outputs.ipynb:310]()

### 2. Knowledge Graph Schema Definition

The system uses Pydantic models to define the structure of the knowledge graph. This schema is used both for validating the LLM's output and for ensuring a consistent structure.

```mermaid
classDiagram
    class Node {
        +int id
        +string label
    }
    
    class Edge {
        +int source
        +int target
        +string label
    }
    
    class KnowledgeGraph {
        +List~Node~ nodes
        +List~Edge~ edges
    }
    
    KnowledgeGraph "1" o-- "many" Node: contains
    KnowledgeGraph "1" o-- "many" Edge: contains
```

The Pydantic models define:
- `Node`: Represents entities with a unique ID and a label
- `Edge`: Represents relationships between nodes with source, target, and a label
- `KnowledgeGraph`: The container for all nodes and edges

Sources: [Knowledge_Graphs_with_Structured_Outputs.ipynb:125-147]()

### 3. LLM Integration for Knowledge Graph Generation

The system uses the Together AI API with JSON mode to generate knowledge graphs from text inputs. The key component is the `generate_graph` function that:

1. Takes a text input to be transformed into a knowledge graph
2. Calls the Together AI API with the JSON schema as a constraint
3. Returns a structured JSON object representing the knowledge graph

```python
def generate_graph(input) -> KnowledgeGraph:
    # Connect to Together API
    # Send prompt with JSON schema constraint
    # Process and return the structured knowledge graph
```

The function uses the Meta-Llama-3.1-70B-Instruct-Turbo model and enforces the JSON schema to ensure the output matches the expected knowledge graph format.

Sources: [Knowledge_Graphs_with_Structured_Outputs.ipynb:204-234]()

### 4. Visualization with GraphViz

After generating the knowledge graph structure, the system uses GraphViz to create a visual representation:

```python
def visualize_knowledge_graph(kg):
    # Create a new directed graph
    # Add nodes with their IDs and labels
    # Add edges with their relationships
    # Render and display the graph
```

This function transforms the structured knowledge graph into a visual diagram where:
- Nodes appear as circles or boxes with their labels
- Edges appear as arrows with relationship labels

Sources: [Knowledge_Graphs_with_Structured_Outputs.ipynb:297-326]()

## Usage Example

The following example demonstrates how to generate a knowledge graph about the 2019 NBA playoffs:

```
# Generate knowledge graph about the NBA playoffs
graph = generate_graph("NBA 2019 playoffs")

# Visualize the generated knowledge graph
visualize_knowledge_graph(graph)
```

The resulting knowledge graph includes teams, conferences, and playoff rounds with their relationships:

```
{
  'nodes': [
    {'id': 1, 'label': 'NBA 2019 playoffs'},
    {'id': 2, 'label': 'Eastern Conference'},
    {'id': 3, 'label': 'Western Conference'},
    {'id': 4, 'label': 'Milwaukee Bucks'},
    ...
    {'id': 11, 'label': 'First Round'}
  ],
  'edges': [
    {'source': 1, 'target': 2, 'label': 'conference'},
    {'source': 1, 'target': 3, 'label': 'conference'},
    ...
    {'source': 11, 'target': 10, 'label': 'preceded by'}
  ]
}
```

Sources: [Knowledge_Graphs_with_Structured_Outputs.ipynb:238-291]()

## Detailed Workflow

The complete workflow for generating knowledge graphs consists of the following steps:

```mermaid
sequenceDiagram
    participant User
    participant LLM as "Together LLM API"
    participant JSON as "JSON Parser"
    participant GraphViz as "GraphViz Renderer"
    
    User->>LLM: Input text to analyze
    LLM->>LLM: Process text with knowledge graph schema constraint
    LLM->>JSON: Return structured JSON
    JSON->>JSON: Parse and validate against Pydantic models
    JSON->>GraphViz: Send validated graph structure
    GraphViz->>GraphViz: Create visual representation
    GraphViz->>User: Return visualization
    
    Note over User,GraphViz: Complete knowledge graph generation process
```

1. **Input Processing**: The user provides a text prompt to analyze
2. **LLM Processing**: The Together AI LLM processes the input with the JSON schema constraint
3. **Structured Output**: The LLM returns a structured JSON representation of the knowledge graph
4. **Validation**: The output is validated against the Pydantic models
5. **Visualization**: GraphViz converts the structured data into a visual knowledge graph

Sources: 
- [Knowledge_Graphs_with_Structured_Outputs.ipynb:204-234]()
- [Knowledge_Graphs_with_Structured_Outputs.ipynb:297-326]()
- [Knowledge_Graphs_with_Structured_Outputs.ipynb:331-349]()

## Technical Implementation Details

### JSON Schema Definition

The system uses the Pydantic models' JSON schema to constrain the LLM output:

```python
# Define the schema for the LLM output
schema = KnowledgeGraph.model_json_schema()

# Use the schema when calling the Together API
extract = together.chat.completions.create(
    messages=[{
        "role": "user",
        "content": f"Build a knowledge graph to explain: {input}. Only answer in JSON."
    }],
    model="meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo",
    response_format={
        "type": "json_object",
        "schema": schema,
    },
)
```

The schema ensures that the LLM produces output with the correct structure for nodes and edges, making it easy to process the result.

Sources: [Knowledge_Graphs_with_Structured_Outputs.ipynb:218-231]()

### GraphViz Rendering

The GraphViz rendering function creates a directed graph and adds all nodes and edges from the knowledge graph:

```python
def visualize_knowledge_graph(kg):
    dot = Digraph(comment="Knowledge Graph", format='png')

    # Add nodes
    for node in kg['nodes']:
        dot.node(str(node['id']), node['label'])

    # Add edges
    for edge in kg['edges']:
        dot.edge(str(edge['source']), str(edge['target']), label=edge['label'])

    # Render the graph to a file and open it
    output_path = dot.render("knowledge_graph", view=True)
    print(f"Graph rendered and saved to {output_path}")
```

This creates a visual representation where entities are represented as nodes and relationships as directed edges with labels.

Sources: [Knowledge_Graphs_with_Structured_Outputs.ipynb:310-326]()

## Limitations and Considerations

While this system provides a powerful way to generate knowledge graphs, there are some considerations to keep in mind:

1. **Quality Dependency**: The quality of the generated knowledge graph depends on the LLM's understanding of the input text
2. **Complexity Limits**: Very complex topics might result in oversimplified knowledge graphs
3. **Determinism**: Different runs with the same input might produce slightly different knowledge graphs

For more advanced use cases, consider enhancing the system with:
- Custom styling and layout options for GraphViz
- Additional processing of the LLM output before visualization
- Integration with domain-specific knowledge bases

Sources: [Knowledge_Graphs_with_Structured_Outputs.ipynb:1-349]()

## Conclusion

The Knowledge Graph Generation system provides a powerful way to automatically extract structured knowledge from text inputs using LLMs. By leveraging JSON mode capabilities and GraphViz visualization, it creates understandable representations of relationships between entities in any given text.

This approach bridges the gap between unstructured text and structured knowledge, enabling applications in:
- Information extraction
- Document summarization
- Knowledge management
- Educational content creation

Sources: [Knowledge_Graphs_with_Structured_Outputs.ipynb:1-349]()

---

# Page: Summarization Evaluation

# Summarization Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Summarization_Evaluation.ipynb](Summarization_Evaluation.ipynb)
- [images/BERTScore.png](images/BERTScore.png)
- [images/summarization.png](images/summarization.png)

</details>



## Purpose and Scope

This document describes a system for generating and evaluating summaries of text documents using Large Language Models (LLMs). The system focuses on two key aspects:

1. Creating high-quality summaries of documents using well-crafted prompts and LLMs
2. Evaluating how well the summaries capture the content of the original document using BERTScore

The system is designed for scenarios where the entire document fits within the context window of the LLM. For handling longer documents that exceed context limits, see other summarization techniques mentioned later in this document.

Sources: [Summarization_Evaluation.ipynb:26-36]()

## Summarization Approaches

There are two primary approaches to document summarization with LLMs, depending on document size:

**Direct Summarization** (covered in this document):
- Used when the entire document fits within the LLM's context window
- The complete document is sent to the LLM with an appropriate prompt
- The LLM generates a single summary in one call

**Recursive Summarization** (for longer documents):
- Used when the document exceeds the LLM's context window
- The document is split into chunks
- Each chunk is summarized individually
- The chunk summaries are then combined and summarized again

```mermaid
graph TD
    A["Document"] --> B{"Fits in\nContext Window?"}
    B -->|"Yes"| C["Direct Summarization\n(Single LLM Call)"]
    B -->|"No"| D["Split into Chunks"]
    D --> E["Summarize Each Chunk"]
    E --> F["Combine Chunk Summaries"]
    F --> G["Summarize Combined Summaries"]
    
    C --> H["Final Summary"]
    G --> H
    
    H --> I["BERTScore Evaluation"]
```

Diagram: Summarization Approaches Based on Document Size

Sources: [Summarization_Evaluation.ipynb:42-48]()

## System Architecture

The Summarization Evaluation system consists of several components that work together to generate and evaluate summaries:

```mermaid
graph LR
    A["Document\nAcquisition"] --> B["Document\nPreprocessing"]
    B --> C["Token\nCounting"]
    C --> D["LLM\nSummarization"]
    D --> E["BERTScore\nEvaluation"]
    
    subgraph "Input Processing"
        A
        B
    end
    
    subgraph "Model Preparation"
        C
    end
    
    subgraph "Generation"
        D
    end
    
    subgraph "Evaluation"
        E
    end
```

Diagram: Summarization Evaluation System Architecture

Sources: [Summarization_Evaluation.ipynb:58-173](), [Summarization_Evaluation.ipynb:383-397](), [Summarization_Evaluation.ipynb:407-419]()

## Implementation Details

### Document Acquisition and Preprocessing

The system begins by acquiring document text. In the example implementation, text is fetched from a web page using the `requests` library and parsed with `BeautifulSoup` to extract clean text content.

```mermaid
graph TD
    A["URL Input"] --> B["HTTP Request\n(requests)"]
    B --> C["HTML Parsing\n(BeautifulSoup)"]
    C --> D["Text Extraction\n(get_text())"]
    D --> E["Clean Document Text"]
```

Diagram: Document Acquisition Process

Sources: [Summarization_Evaluation.ipynb:292-322]()

### Token Counting

Before summarization, the system counts tokens to ensure the document fits within the context window:

1. Uses `tiktoken` library to tokenize text in a way that matches the LLM's tokenization
2. Returns the total token count to verify against model limits

Sources: [Summarization_Evaluation.ipynb:334-340](), [Summarization_Evaluation.ipynb:365]()

### Prompt Engineering for Summarization

The system uses a carefully crafted prompt template designed for high-quality summarization:

```
SUMMARIZATION_PROMPT = """As a professional summarizer, create a concise and comprehensive summary of the provided text, be it an article, post, conversation, or passage, while adhering to these guidelines:

1. Craft a summary that is detailed, thorough, in-depth, and complex, while maintaining clarity and conciseness.

2. Incorporate main ideas and essential information, eliminating extraneous language and focusing on critical aspects.

3. Rely strictly on the provided text, without including external information.

4. Format the summary into a paragraph form for easy understanding.

The input may be unstructured or messy, sourced from PDFs or web pages. Disregard irrelevant information or formatting issues.

{full_text}
"""
```

The prompt provides clear instructions to:
- Create detailed yet concise summaries
- Include main ideas and essential information
- Eliminate extraneous language
- Use only information from the provided text
- Format the summary as a paragraph

Sources: [Summarization_Evaluation.ipynb:383-397]()

### LLM Model Selection and API Calling

The system leverages the Together AI platform to call an LLM for summarization. The implementation:

1. Creates a Together client with an API key
2. Defines a `summarize()` function that:
   - Formats the prompt with the document text
   - Makes an API call to the model (default: Meta-Llama-3.1-70B-Instruct-Turbo)
   - Returns the generated summary

Sources: [Summarization_Evaluation.ipynb:407-419]()

## BERTScore Evaluation

After generating a summary, the system uses BERTScore to evaluate how well the summary captures the content of the original document. This metric provides several advantages over traditional metrics:

```mermaid
graph TD
    A["Original Document"] --> B["Split into Chunks"]
    C["Generated Summary"] --> D["BERTScore Calculation"]
    B --> D
    D --> E["Per-Chunk Relevance Score"]
    E --> F["Analysis of\nIncluded/Omitted Content"]
    
    subgraph "BERTScore Process"
        B
        D
        E
    end
    
    subgraph "Interpretation"
        F
    end
```

Diagram: BERTScore Evaluation Process

BERTScore works by:
1. Computing contextual embeddings for both the reference text (document chunks) and candidate text (summary)
2. Calculating cosine similarity between these embeddings
3. Providing a semantic similarity score that indicates how well the summary captures the meaning of the original text

The system can visualize which chunks of the original document are well-represented in the summary, helping to identify what information was included or omitted.

Sources: [Summarization_Evaluation.ipynb:35]()

## Usage Example

The example implementation demonstrates summarizing the California AI bill SB1047:

1. Fetch the text from LegiScan using the `get_legiscan_text()` function
2. Count tokens using `num_tokens()` to ensure it fits the model's context window
3. Format the prompt with the document text
4. Call the LLM using the `summarize()` function
5. Evaluate the summary using BERTScore

This process provides both a high-quality summary and an evaluation of how well different parts of the bill are represented in that summary.

Sources: [Summarization_Evaluation.ipynb:292-322](), [Summarization_Evaluation.ipynb:334-365](), [Summarization_Evaluation.ipynb:407-419]()

## Best Practices and Considerations

When using this summarization evaluation system, consider the following:

1. **Document Size**:
   - Verify document token count before attempting direct summarization
   - Use recursive summarization for documents exceeding context limits

2. **Prompt Engineering**:
   - Tailor the prompt to your specific document type and summarization needs
   - Be clear about desired level of detail, format, and focus areas

3. **Model Selection**:
   - Larger models (like Meta-Llama-3.1-70B) generally produce better summaries
   - Balance quality against cost and latency requirements

4. **Evaluation Interpretation**:
   - Higher BERTScore values indicate better semantic capture of the original text
   - Analyze which parts of the document are well-represented or omitted
   - Use evaluation results to iteratively improve your prompts

5. **Legal and Policy Documents**:
   - When summarizing legal content (like bills), ensure the summary captures key provisions
   - Be aware that summarization may omit important legal details

Sources: [Summarization_Evaluation.ipynb:42-48](), [Summarization_Evaluation.ipynb:383-397]()

## Required Libraries

The system uses several key libraries:
- `together`: For accessing LLM APIs
- `bert_score`: For summary evaluation
- `tiktoken`: For token counting
- `requests` and `BeautifulSoup`: For document fetching and parsing
- `numpy` and `matplotlib`: For visualization and analysis

Sources: [Summarization_Evaluation.ipynb:168-172]()