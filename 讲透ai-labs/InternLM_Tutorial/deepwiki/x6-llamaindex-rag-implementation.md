<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/Tutorial · extra page LlamaIndex RAG Implementation · fetched 2026-11-19 -->

# LlamaIndex RAG Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/L1/LlamaIndex/readme.md](docs/L1/LlamaIndex/readme.md)
- [docs/L1/LlamaIndex/readme_api.md](docs/L1/LlamaIndex/readme_api.md)
- [docs/L1/LlamaIndex/readme_local.md](docs/L1/LlamaIndex/readme_local.md)
- [docs/L1/LlamaIndex/task.md](docs/L1/LlamaIndex/task.md)

</details>



## Purpose and Scope

This document covers the implementation of Retrieval Augmented Generation (RAG) using LlamaIndex with InternLM models. It provides technical guidance on setting up and using LlamaIndex to enhance Large Language Models (LLMs) with external knowledge sources without requiring model retraining. The document focuses on two implementation approaches: using InternLM API or deploying InternLM locally.

For API integration details only, see [LlamaIndex+InternLM API Practice](#2.2.2.1).

Sources: [docs/L1/LlamaIndex/readme.md:1-27](). [docs/L1/LlamaIndex/readme_api.md:12-21]()

## Understanding RAG and LlamaIndex

Retrieval Augmented Generation (RAG) is a technique that enhances LLMs by providing them with external knowledge without modifying their parameters.

There are two main approaches to injecting new knowledge into LLMs:
1. **Internal (parameter-based)**: Update the model's weights through training or fine-tuning
2. **External (context-based)**: Provide additional context or information to the model without changing its weights

RAG follows the second approach, which is more efficient and less resource-intensive. LlamaIndex is a framework that facilitates this process by providing tools to index, retrieve, and augment LLMs with external information.

### RAG Architecture and Data Flow

```mermaid
flowchart LR
    U["User"] -->|"Query"| QP["Query Processor"]
    QP --> VE["Vector Embedding"]
    VE --> VS["Vector Search"]
    KB[("Knowledge Base")] --> VS
    VS -->|"Relevant Documents"| CA["Context Augmenter"]
    CA -->|"Query + Context"| LLM["InternLM Model"]
    LLM -->|"Enhanced Response"| U
```

This diagram illustrates how RAG works: user queries are processed, converted to vector embeddings, used to retrieve relevant documents from a knowledge base, and then combined with the original query to provide context to the LLM.

Sources: [docs/L1/LlamaIndex/readme.md:13-21](). [docs/L1/LlamaIndex/readme_api.md:15-21]()

## LlamaIndex Components for RAG

```mermaid
flowchart TD
    D["Documents"] --> SDR["SimpleDirectoryReader"]
    SDR -->|"load_data()"| DC["Document Collection"]
    DC --> VSI["VectorStoreIndex"]
    EM["Embedding Model\n(Sentence Transformer)"] --> VSI
    VSI --> VS[("Vector Store")]
    
    Q["User Query"] --> QE["index.as_query_engine()"]
    VS --> QE
    EM --> QE
    QE -->|"query(text)"| LM["LLM\n(InternLM API or Local)"]
    LM --> R["Enhanced Response"]
```

The diagram shows the main components of LlamaIndex used in RAG implementation:
- **SimpleDirectoryReader**: Reads documents from a directory
- **VectorStoreIndex**: Converts documents to vector embeddings and stores them
- **Embedding Model**: Transforms text into vector representations
- **Query Engine**: Processes queries, finds relevant documents, and generates responses

Sources: [docs/L1/LlamaIndex/readme_api.md:260-265](). [docs/L1/LlamaIndex/readme_local.md:263-298]()

## Environment Setup

### Creating Conda Environment
```bash
conda create -n llamaindex python=3.10
conda activate llamaindex
pip install einops==0.7.0 protobuf==5.26.1
```

### API-Based Implementation Dependencies
```bash
pip install llama-index==0.11.20
pip install llama-index-llms-replicate==0.3.0
pip install llama-index-llms-openai-like==0.2.0
pip install llama-index-embeddings-huggingface==0.3.1
pip install llama-index-embeddings-instructor==0.2.1
pip install torch==2.5.0 torchvision==0.20.0 torchaudio==2.5.0 --index-url https://download.pytorch.org/whl/cu121
```

### Local Implementation Dependencies
```bash
pip install llama-index==0.10.38 llama-index-llms-huggingface==0.2.0 "transformers[torch]==4.41.1"
pip install huggingface_hub==0.23.1 sentence-transformers==2.7.0 sentencepiece==0.2.0
pip install llama-index-embeddings-huggingface==0.2.0 llama-index-embeddings-instructor==0.1.3
conda install pytorch==2.0.1 torchvision==0.15.2 torchaudio==2.0.2 pytorch-cuda=11.7 -c pytorch -c nvidia
```

Sources: [docs/L1/LlamaIndex/readme_api.md:45-83](). [docs/L1/LlamaIndex/readme_local.md:45-144]()

## Embedding Model Setup

The implementation requires a Sentence Transformer model for embedding text into vector form. The repository recommends using `paraphrase-multilingual-MiniLM-L12-v2`.

```python
# Download the model
import os
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'
os.system('huggingface-cli download --resume-download sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 --local-dir /root/model/sentence-transformer')

# Use the model in LlamaIndex
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
embed_model = HuggingFaceEmbedding(
    model_name="/root/model/sentence-transformer"
)
Settings.embed_model = embed_model
```

Sources: [docs/L1/LlamaIndex/readme_api.md:85-118](). [docs/L1/LlamaIndex/readme_local.md:146-196]()

## Implementation Approaches

### API-Based Implementation

This approach uses InternLM's API endpoints to interact with the hosted model.

```mermaid
flowchart LR
    Q["User Query"] --> VE["Vector Embeddings\nHuggingFaceEmbedding"]
    VE --> VS["Vector Search"]
    VS --> RC["Retrieved Context"]
    RC --> P["Augmented Prompt"]
    P --> API["OpenAILike API Client"]
    API -->|"HTTP Request"| EP["InternLM API Endpoint"]
    EP -->|"HTTP Response"| R["Enhanced Response"]
```

The key components for API implementation are:
1. **OpenAILike Client** from `llama_index.llms.openai_like`
2. **API Configuration** including base URL and API key
3. **LlamaIndex Setup** with the client as the LLM provider

```python
from llama_index.llms.openai_like import OpenAILike

api_base_url = "https://internlm-chat.intern-ai.org.cn/puyu/api/v1/"
model = "internlm2.5-latest"
api_key = "your_api_key"

llm = OpenAILike(
    model=model, 
    api_base=api_base_url, 
    api_key=api_key, 
    is_chat_model=True,
    callback_manager=callback_manager
)

Settings.llm = llm
```

Sources: [docs/L1/LlamaIndex/readme_api.md:232-255](). [docs/L1/LlamaIndex/readme_api.md:309-317]()

### Local Deployment Implementation

This approach runs InternLM locally on your machine using Hugging Face's model loading capabilities.

```mermaid
flowchart LR
    Q["User Query"] --> VE["Vector Embeddings\nHuggingFaceEmbedding"]
    VE --> VS["Vector Search"]
    VS --> RC["Retrieved Context"]
    RC --> P["Augmented Prompt"]
    P --> HFLLM["HuggingFaceLLM"]
    HFLLM --> LM["Local InternLM Model"]
    LM --> R["Enhanced Response"]
```

The key components for local implementation are:
1. **HuggingFaceLLM** from `llama_index.llms.huggingface`
2. **Local Model Path** to the downloaded InternLM model
3. **LlamaIndex Setup** with the local model as the LLM provider

```python
from llama_index.llms.huggingface import HuggingFaceLLM

llm = HuggingFaceLLM(
    model_name="/root/model/internlm2-chat-1_8b",
    tokenizer_name="/root/model/internlm2-chat-1_8b",
    model_kwargs={"trust_remote_code": True},
    tokenizer_kwargs={"trust_remote_code": True}
)

Settings.llm = llm
```

Sources: [docs/L1/LlamaIndex/readme_local.md:218-229](). [docs/L1/LlamaIndex/readme_local.md:280-287]()

## Creating and Using a Knowledge Base

### Building the Knowledge Base

```mermaid
flowchart TD
    D1["Document 1"] --> SDR["SimpleDirectoryReader"]
    D2["Document 2"] --> SDR
    D3["Document N"] --> SDR
    
    SDR --> DL["documents = reader.load_data()"]
    DL --> VSI["VectorStoreIndex.from_documents()"]
    EM["HuggingFaceEmbedding"] --> VSI
    VSI --> VI["Vector Index"]
```

To create a knowledge base with LlamaIndex:

1. Prepare documents in a directory
2. Use `SimpleDirectoryReader` to load documents
3. Create a `VectorStoreIndex` from the documents

```python
# Load documents
documents = SimpleDirectoryReader("/root/llamaindex_demo/data").load_data()

# Create index
index = VectorStoreIndex.from_documents(documents)

# Create query engine
query_engine = index.as_query_engine()
```

Sources: [docs/L1/LlamaIndex/readme_api.md:258-263](). [docs/L1/LlamaIndex/readme_local.md:289-295]()

### Querying the Knowledge Base

Once the index is created, you can query it to retrieve information:

```python
# Process a query
response = query_engine.query("xtuner是什么?")
print(response)
```

The query process:
1. Query is converted to a vector using the embedding model
2. Vector similarity search finds relevant documents in the index
3. Retrieved documents are used to augment the context
4. LLM generates a response based on the augmented context

Sources: [docs/L1/LlamaIndex/readme_api.md:264-266](). [docs/L1/LlamaIndex/readme_local.md:296-298]()

## Web Interface with Streamlit

Both implementations include a Streamlit web interface for interactive use of the RAG system.

```mermaid
flowchart TD
    UI["Streamlit UI"] -->|"User Input"| QP["Query Processing"]
    QP --> QE["Query Engine"]
    QE --> LLM["LLM\n(API or Local)"]
    LLM --> RG["Response Generation"]
    RG --> UI
    
    subgraph "Backend"
        QP
        QE
        LLM
        RG
    end
    
    subgraph "Frontend"
        UI
    end
```

Key components of the Streamlit implementation:
- **@st.cache_resource**: Initializes models and index only once
- **Session state**: Stores conversation history
- **Chat interface**: Provides user input and displays responses

```python
@st.cache_resource
def init_models():
    # Initialize embedding model
    # Initialize LLM (API or local)
    # Load documents and create index
    # Return query engine

# Process user input
def generate_llama_index_response(prompt_input):
    response = st.session_state['query_engine'].query(prompt_input)
    return response
```

To run the Streamlit interface:
```bash
streamlit run app.py
```

Sources: [docs/L1/LlamaIndex/readme_api.md:300-383](). [docs/L1/LlamaIndex/readme_local.md:331-403]()

## Performance Comparison

### Without RAG vs. With RAG

The following table compares model responses with and without RAG for information not in the training data:

| Query | Without RAG | With RAG |
|-------|-------------|----------|
| "xtuner是什么?" | Inaccurate/general response with no specific details about XTuner | Accurate information retrieved from XTuner documentation in the knowledge base |

Using RAG significantly improves model responses for queries about topics not covered in the model's training data, as demonstrated by the XTuner example where the model initially couldn't answer correctly but provided accurate information after RAG implementation.

Sources: [docs/L1/LlamaIndex/readme_api.md:24-27](). [docs/L1/LlamaIndex/readme_api.md:193-196](). [docs/L1/LlamaIndex/readme_local.md:240-241]()

## Conclusion

LlamaIndex provides a powerful framework for implementing RAG with InternLM models, allowing users to enhance model responses with external knowledge without retraining. Both API-based and local deployment approaches offer effective solutions depending on your resource availability and requirements.

The implementation demonstrated here shows how to:
1. Set up the necessary environment and dependencies
2. Create a knowledge base from document files
3. Query the knowledge base using LlamaIndex
4. Deploy a user-friendly web interface with Streamlit

This approach enables models to provide more accurate and informed responses by leveraging external knowledge sources, as demonstrated by the improved answers to queries about information not present in the model's training data.

Sources: [docs/L1/LlamaIndex/readme_api.md:405-406](). [docs/L1/LlamaIndex/readme_local.md:425-426]()

---

