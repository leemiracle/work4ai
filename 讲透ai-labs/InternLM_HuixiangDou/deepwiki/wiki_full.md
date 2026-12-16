# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/figures/huixiangdou.png](docs/figures/huixiangdou.png)
- [huixiangdou/primitive/query.py](huixiangdou/primitive/query.py)
- [huixiangdou/service/llm_server_hybrid.py](huixiangdou/service/llm_server_hybrid.py)
- [requirements.txt](requirements.txt)

</details>



HuixiangDou is a professional knowledge assistant built on Large Language Models (LLMs) that provides domain-specific information retrieval and response generation. It is designed to overcome challenges in both personal and group chat scenarios through a structured pipeline approach, specialized retrieval methods, and flexible LLM integration.

This document provides a high-level overview of the HuixiangDou system, its core architecture, and key components. For more detailed information about specific subsystems, please refer to:
- [Pipeline System](#2.1)
- [LLM Integration](#2.2)
- [Knowledge Management](#2.3)
- [Frontend Systems](#3)

## Purpose and Core Features

HuixiangDou addresses the challenge of providing accurate domain knowledge in conversational contexts through several key capabilities:

| Feature | Description |
|---------|-------------|
| Three-stage Pipeline | Processing flow: Preprocess → Rejection → Response generation |
| Dual Pipeline Modes | `chat_in_group` for group scenarios, `chat_with_repo` for real-time chat |
| Flexible Deployment | Support for CPU-only, 2GB GPU, and 10GB GPU configurations |
| Multiple Retrieval Methods | Dense vectors, sparse indexing, knowledge graphs, web search |
| Various Frontends | Web UI, WeChat, Lark/Feishu, API server, ReadTheDocs integration |
| Multimodal Support | Text and image retrieval and processing (with sufficient resources) |

Sources: [README.md:40-46](), [README.md:171-174]()

## System Architecture

HuixiangDou uses a modular architecture that connects frontend interfaces with knowledge retrieval and LLM components through a core pipeline system.

### High-Level Architecture

```mermaid
graph TB
    User["User"] -->|"Queries"| Frontend

    subgraph "Frontend Interfaces"
        WebUI["Web UI (web/frontend)"]
        WeChatIntegration["WeChat Integration (android/)"]
        LarkIntegration["Lark Integration (lark_bot.py)"]
        APIServer["API Server (api_server.py)"]
        GradioUI["Gradio UI (gradio_ui.py)"]
    end

    subgraph "Core Processing"
        Pipeline["Pipeline (pipeline.py)"]
        ParallelPipeline["ParallelPipeline (parallel_pipeline.py)"]
        FeatureStore["FeatureStore (feature_store.py)"]
        WebSearch["WebSearch (web_search.py)"]
    end

    subgraph "LLM Services"
        HybridLLM["HybridLLMServer (llm_server_hybrid.py)"]
        HybridLLM --> LocalLLM["Local LLM (InferenceWrapper)"]
        HybridLLM --> RemoteLLM["Remote LLM Services"]
    end

    Frontend --> Pipeline
    Frontend --> ParallelPipeline
    Pipeline --> FeatureStore
    Pipeline --> WebSearch
    Pipeline --> HybridLLM
    ParallelPipeline --> FeatureStore
    ParallelPipeline --> WebSearch
    ParallelPipeline --> HybridLLM
    FeatureStore <-->|"Index & Query"| KnowledgeBase[("Knowledge Base (workdir/)")]
    WebSearch <-->|"Retrieve"| Internet(("Internet"))
```

Sources: [README.md:40-46](), [huixiangdou/service/llm_server_hybrid.py:158-166]()

### Query Processing Flow

The core functionality of HuixiangDou is implemented in its pipeline system, which processes user queries through several stages:

```mermaid
flowchart TD
    Query["Query (primitive/query.py)"] --> Pipeline["Pipeline System"]
    
    subgraph "Pipeline Processing"
        Preprocessing["Preprocessing\nIntent & Topic Extraction"]
        RejectionFilter["Rejection Filter"]
        
        subgraph "RetrievalSystem"
            DenseRetrieval["Dense Retrieval (Text2Vec)"]
            SparseRetrieval["Sparse Retrieval (Inverted Index)"]
            CodeRetrieval["Code Retrieval"]
            WebRetrieval["WebSearch (web_search.py)"]
        end
        
        Reranker["Reranker"]
        ResponseGen["Response Generation"]
    end
    
    Pipeline --> Preprocessing
    Preprocessing --> RejectionFilter
    
    RejectionFilter -->|"Relevant Query"| RetrievalSystem
    RejectionFilter -->|"Irrelevant Query"| RejectResponse["Rejection Response"]
    
    RetrievalSystem --> Reranker
    Reranker --> ResponseGen
    
    ResponseGen --> LLMService["HybridLLMServer.chat()"]
    LLMService --> FinalResponse["Final Response"]
    
    FeatureStore["FeatureStore (feature_store.py)"] <--> DenseRetrieval
    FeatureStore <--> SparseRetrieval
    FeatureStore <--> CodeRetrieval
    Internet(("Internet")) <--> WebRetrieval
```

Sources: [README.md:42-46](), [huixiangdou/primitive/query.py:34-62]()

## Core Components

### Pipeline System

HuixiangDou offers two pipeline implementations for different use cases:

1. **chat_in_group**: Optimized for group chat scenarios, with advanced filtering to prevent message flooding
2. **chat_with_repo**: Designed for real-time streaming conversation with direct knowledge base access

Both pipeline implementations follow the three-stage architecture:

| Stage | Purpose | Implementation |
|-------|---------|----------------|
| Preprocessing | Extract intent and topic from queries | Uses LLM to analyze query intent and relevance |
| Rejection | Filter out irrelevant questions | Compares similarity with positive/negative examples |
| Response Generation | Create informative answers | Retrieves relevant context and generates responses using LLM |

Sources: [README.md:44-46]()

### LLM Integration

HuixiangDou uses a flexible `HybridLLMServer` to integrate with various LLM services:

```mermaid
graph TD
    Pipeline["Pipeline/ParallelPipeline"] -->|"Prompt"| HybridLLM["HybridLLMServer (llm_server_hybrid.py)"]
    
    HybridLLM -->|"chat_stream()"| Backend{"LLM Backend Selection"}
    
    Backend -->|"enable_local=true"| Local["Local LLM"]
    Backend -->|"enable_remote=true"| Remote["Remote LLM APIs"]
    
    Local -->|"InferenceWrapper"| LocalModels["Qwen/InternLM Models"]
    Remote -->|"API Clients"| RemoteServices["Remote Services"]
    
    subgraph "RemoteLLMServices"
        Kimi["call_kimi()"]
        Step["call_step()"]
        DeepSeek["call_openai() with deepseek base_url"]
        OpenAI["call_openai()"]
        Zhipu["call_openai() with zhipuai base_url"]
        SiliconCloud["call_openai() with siliconcloud base_url"]
    end
    
    RemoteServices --> Kimi
    RemoteServices --> Step
    RemoteServices --> DeepSeek
    RemoteServices --> OpenAI
    RemoteServices --> Zhipu
    RemoteServices --> SiliconCloud
    
    HybridLLM -->|"Response"| Pipeline
```

The `HybridLLMServer` provides:

- **Local LLM Support**: Using `InferenceWrapper` for Qwen, InternLM, and other models
- **Remote API Integration**: Support for services like Kimi, DeepSeek, Zhipu, and more
- **Automatic Fallback**: Retry mechanism between providers in case of failures
- **Rate Limiting**: Built-in RPM (Requests Per Minute) and TPM (Tokens Per Minute) controls

Sources: [huixiangdou/service/llm_server_hybrid.py:157-483](), [README.md:112-120]()

### Knowledge Management

HuixiangDou's knowledge management system processes documents into searchable vectors and indexes:

```mermaid
graph TB
    Documents["Source Documents (repodir/)"] --> FeatureStore["FeatureStore (feature_store.py)"]
    
    subgraph "DocumentProcessing"
        DocumentPreprocessing["Document Preprocessing"]
        TextSplitting["Text Splitting"]
        Embedding["Text Embedding (bce-embedding)"]
        Indexing["Index Building (FAISS)"]
    end
    
    FeatureStore --> DocumentPreprocessing
    DocumentPreprocessing --> TextSplitting
    TextSplitting --> Embedding
    Embedding --> Indexing
    
    Indexing -->|"Store"| VectorIndex["Vector Indexes (workdir/)"]
    
    Query["User Query"] --> Retriever["Retriever"]
    VectorIndex -->|"Search"| Retriever
    
    subgraph "RetrievalMethods"
        DenseRetrieval["Dense Retrieval (FAISS)"]
        SparseRetrieval["Sparse Retrieval (BM25)"]
        KGRetrieval["Knowledge Graph"]
        Reranking["Reranker (bge-reranker)"]
    end
    
    Retriever --> DenseRetrieval
    Retriever --> SparseRetrieval
    Retriever --> KGRetrieval
    DenseRetrieval --> Reranking
    SparseRetrieval --> Reranking
    KGRetrieval --> Reranking
    
    Reranking -->|"Relevant Contexts"| Pipeline["Pipeline System"]
```

The knowledge management system supports:

- **Multiple Document Formats**: Excel, HTML, Markdown, PDF, PowerPoint, Text, Word
- **Retrieval Methods**: Dense vectors for documents, sparse indexing for code, knowledge graphs for entity relationships
- **Reranking**: Fine-tuned models to improve context relevance

Sources: [README.md:124-132](), [README.md:136-143]()

### Frontend Integrations

HuixiangDou provides several frontend interfaces:

```mermaid
graph TB
    subgraph "MessagingPlatforms"
        WeChat["WeChat"]
        LarkFeishu["Lark/Feishu"]
    end
    
    subgraph "WebInterfaces"
        WebUI["Web UI (web/frontend)"]
        GradioUI["Gradio UI (gradio_ui.py)"]
        APIServer["API Server (api_server.py)"]
        ReadTheDocs["ReadTheDocs Integration"]
    end
    
    subgraph "IntegrationComponents"
        WeChatAgent["WeChatAgent"]
        LarkAgent["LarkAgent (lark_bot.py)"]
        ChatService["ChatService"]
    end
    
    MessagingPlatforms --> IntegrationComponents
    WebInterfaces --> ChatService
    
    subgraph "CommunicationSystem"
        RedisQueue["Redis Queue"]
        TaskProcessor["Task Processor"]
    end
    
    IntegrationComponents --> RedisQueue
    ChatService --> RedisQueue
    RedisQueue --> TaskProcessor
    
    TaskProcessor --> Pipeline["Pipeline System"]
```

These frontend options enable:

- **Web Access**: Through Gradio UI or custom Web frontend
- **Messaging Integration**: WeChat and Lark/Feishu for group chat scenarios
- **API Access**: HTTP server for integration with custom applications
- **Documentation Integration**: Chat widget for ReadTheDocs sites

Sources: [README.md:146-153](), [README.md:288-307]()

## Deployment Options

HuixiangDou can be deployed in different configurations based on available hardware:

| Configuration | Hardware | Features | Use Case |
|---------------|----------|----------|----------|
| CPU-only | Standard CPU | Text retrieval via API services | Resource-constrained environments |
| Standard | 2GB GPU | Local or API-based LLM with text retrieval | Most professional knowledge scenarios |
| Multimodal | 10GB+ GPU | Image and text retrieval, larger models | Enhanced visual understanding |

Sources: [README.md:171-174]()

## Getting Started

The basic workflow for setting up HuixiangDou involves:

1. Installing dependencies from `requirements.txt`
2. Creating a knowledge base with domain-specific documents in the `repodir/` directory
3. Running `python -m huixiangdou.service.feature_store` to build indexes
4. Configuring LLM service in `config.ini`
5. Starting the system using one of the available interfaces:
   - CLI: `python -m huixiangdou.main`
   - Gradio UI: `python -m huixiangdou.gradio_ui`
   - API Server: `python -m huixiangdou.api_server`

Sources: [README.md:177-266]()

## Conclusion

HuixiangDou provides a comprehensive framework for building domain-specific knowledge assistants. Its modular architecture allows for flexibility in deployment options, supported LLMs, and frontend interfaces. The three-stage pipeline approach with preprocess, rejection, and response phases enables effective filtering of irrelevant queries while providing accurate information for relevant ones.

The system's ability to work across different hardware configurations (from CPU-only to GPU-equipped systems) and its support for both local and remote LLM services make it adaptable to various operational environments and use cases.

Sources: [README.md:40-53]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/figures/huixiangdou.png](docs/figures/huixiangdou.png)
- [huixiangdou/primitive/query.py](huixiangdou/primitive/query.py)
- [huixiangdou/service/config.py](huixiangdou/service/config.py)
- [huixiangdou/service/llm_server_hybrid.py](huixiangdou/service/llm_server_hybrid.py)
- [requirements.txt](requirements.txt)
- [web/README.md](web/README.md)
- [web/model/chat.py](web/model/chat.py)
- [web/model/huixiangdou.py](web/model/huixiangdou.py)
- [web/service/agent.py](web/service/agent.py)
- [web/service/cache.py](web/service/cache.py)
- [web/service/chat.py](web/service/chat.py)

</details>



This document provides a comprehensive overview of HuixiangDou's system architecture, explaining the core components and their interactions. It covers the high-level design, component relationships, and data flow within the system, enabling developers to understand how HuixiangDou processes queries and delivers responses using domain-specific knowledge.

For information about specific frontend interfaces, see [Frontend Systems](#3). For details on configuration options and customization, see [Configuration](#5.1).

## High-Level System Overview

HuixiangDou is a professional knowledge assistant that implements a modular architecture with several interconnected subsystems.

```mermaid
graph TB
    User["User"] -->|"Queries"| Frontend
    
    subgraph Frontend ["Frontend Interfaces"]
        Web["Web UI"]
        WeChat["WeChat Integration"]
        Lark["Lark/Feishu Integration"]
        API["API Server"]
    end
    
    subgraph Core ["Core Processing"]
        Pipeline["Pipeline System"]
        FeatureStore["Feature Store"]
        WebSearch["Web Search"]
    end
    
    subgraph LLM ["LLM Services"]
        LocalLLM["Local LLM"]
        RemoteLLM["Remote LLM Services"]
    end
    
    Frontend --> Pipeline
    Pipeline --> FeatureStore
    Pipeline --> WebSearch
    Pipeline --> LLM
    FeatureStore <-.->|"Index & Query"| KnowledgeBase[("Knowledge Base")]
    WebSearch <-.->|"Retrieve"| Internet(("Internet"))
```

The system consists of four primary subsystems:

1. **Frontend Interfaces**: Multiple ways for users to interact with the system, including web UI, WeChat, Lark/Feishu integration, and API server.

2. **Core Processing**: The pipeline system responsible for query processing, with serial and parallel implementation variants.

3. **Knowledge Management**: Feature store that handles document storage, indexing, and retrieval.

4. **LLM Services**: Provides access to both local and remote LLM backends for generating responses.

Sources: 
- [README.md:40-46]()
- [README.md:89-106]()

## Communication Architecture

HuixiangDou uses Redis as a message queue to facilitate communication between components. This architecture allows for asynchronous processing and better separation of concerns.

```mermaid
graph TB
    subgraph Frontends ["Frontend Layer"]
        Web["Web Frontend"]
        WeChat["WeChat Agent"]
        Lark["Lark Agent"]
        API["API Server"]
    end
    
    subgraph Queue ["Message Queue"]
        TaskQueue["Redis Task Queue"]
        ResponseQueue["Redis Response Queue"]
    end
    
    subgraph Backend ["Backend Layer"]
        Processor["Task Processor"]
        FeatureStore["Feature Store"]
        Pipeline["Pipeline System"]
        LLMServer["HybridLLM Server"]
    end
    
    Frontends -->|"Submit Tasks"| TaskQueue
    TaskQueue -->|"Task Distribution"| Processor
    Processor -->|"Process Tasks"| Backend
    Backend -->|"Store Results"| ResponseQueue
    ResponseQueue -->|"Return Results"| Frontends
```

This architecture provides several advantages:

1. **Decoupling**: Front and backend services communicate through defined message formats
2. **Scalability**: Multiple processors can handle tasks in parallel
3. **Resilience**: Failed tasks can be retried without losing state
4. **Service Distribution**: Components can be deployed across multiple machines

Sources:
- [web/README.md:5-12]()
- [huixiangdou/service/config.py:1-30]()

## Pipeline System

The Pipeline System is the core processing component that handles user queries through several stages. HuixiangDou supports two main pipeline variants: `chat_in_group` for group chat scenarios and `chat_with_repo` for real-time streaming conversations.

```mermaid
flowchart TD
    Query["User Query"] --> Pipeline["Pipeline System"]
    
    subgraph Pipeline
        PPNode["Preprocessing\nIntent & Topic Extraction"]
        Rejection["Rejection Filter"]
        
        subgraph Retrieval ["Retrieval Layer"]
            TextRet["Text2Vec Retrieval"]
            InvRet["Inverted Index Retrieval"]
            CodeRet["Code Retrieval"]
            WebRet["Web Search Retrieval"]
        end
        
        Reranker["Reranker"]
        ResponseGen["Response Generation"]
    end
    
    Pipeline --> PPNode
    PPNode --> Rejection
    
    Rejection -->|"Relevant Query"| Retrieval
    Rejection -->|"Irrelevant Query"| Reject["Rejection Response"]
    
    Retrieval --> Reranker
    Reranker --> ResponseGen
    
    ResponseGen --> LLM["LLM Service"]
    LLM --> FinalResponse["Final Response"]
    
    FeatureStore[("Feature Store")] <-.-> TextRet
    FeatureStore <-.-> InvRet
    FeatureStore <-.-> CodeRet
    Internet(("Internet")) <-.-> WebRet
```

### Processing Stages

1. **Preprocessing**: Analyzes the query to extract intent and topic, including potential coreference resolution.

2. **Rejection Filter**: Determines if the query is relevant to the knowledge domain using a configurable threshold.
   - Uses positive and negative examples (`good_questions.json` and `bad_questions.json`)
   - Prevents responses to out-of-domain questions
   - Configurable through `reject_throttle` parameter

3. **Retrieval Layer**: Employs multiple retrieval methods:
   - Dense retrieval for document content (using FAISS)
   - Sparse retrieval for code content (using BM25)
   - Knowledge graph retrieval for conceptual connections
   - Web search for supplementary information

4. **Reranker**: Prioritizes the most relevant retrieved content using models like `bge-reranker-v2`.

5. **Response Generation**: Formulates the final response by sending context and query to the LLM.

Sources:
- [README.md:44-45]()
- [README.md:99-100]()
- [README.md:136-142]()
- [README.md:373-381]()

## LLM Integration

The LLM Integration system provides a flexible interface to multiple Large Language Model backends through the `HybridLLMServer` component.

```mermaid
graph TD
    Pipeline["Pipeline System"] -->|"Prompt"| HybridLLM["HybridLLMServer"]
    
    HybridLLM -->|"Select"| Backend{"LLM Backend"}
    
    Backend -->|"if enable_local=true"| Local["Local LLM"]
    Backend -->|"if enable_remote=true"| Remote["Remote LLM"]
    
    Local -->|"InferenceWrapper"| LocalModel["Qwen/InternLM Model"]
    Remote -->|"API Client"| RemoteServices
    
    subgraph RemoteServices ["Remote LLM Services"]
        Kimi["Kimi API"]
        Step["Step API"]
        DeepSeek["DeepSeek API"]
        OpenAI["OpenAI API"]
        Zhipu["ZhipuAI"]
        SiliconCloud["SiliconCloud API"]
    end
    
    HybridLLM -->|"Response"| Pipeline
```

### HybridLLMServer

The `HybridLLMServer` class (in [huixiangdou/service/llm_server_hybrid.py:157-452]()) manages access to different LLM backends with key features:

- **Unified Interface**: Provides consistent chat methods regardless of underlying LLM
- **Configurable Backend Selection**: Chooses between local and remote LLMs based on configuration
- **Multiple Remote Providers**: Supports various remote APIs including:
  - Kimi
  - StepFun
  - DeepSeek
  - ZhipuAI
  - SiliconCloud
  - OpenAI-compatible services
- **Resilient Operation**: Implements retry mechanisms with exponential backoff
- **Rate Limiting**: Manages requests (RPM) and tokens (TPM) per minute

Sources:
- [huixiangdou/service/llm_server_hybrid.py:157-184]()
- [README.md:109-119]()
- [README.md:201-252]()

### Local LLM Support

When `enable_local=true`, the server uses the `InferenceWrapper` class to manage local models:

- **Model Support**: Handles Qwen, Qwen1.5, InternLM2, and InternLM2_5 models
- **Hardware Adaptation**: Configures models based on available GPU memory
- **Streaming Generation**: Supports both synchronous and streaming response modes
- **Tokenization**: Manages prompt formatting and token generation

Sources:
- [huixiangdou/service/llm_server_hybrid.py:54-154]()
- [huixiangdou/service/llm_server_hybrid.py:91-101]()
- [README.md:237-243]()

### Remote LLM Integration

When `enable_remote=true`, the server interfaces with various remote API services:

- **Provider-Specific Adapters**: Specialized methods for each LLM provider (e.g., `call_kimi`, `call_step`)
- **Context Length Management**: Selects appropriate model variants based on input length
- **Error Handling**: Implements robust error detection and recovery
- **Credential Management**: Handles API keys from configuration or environment variables

The remote LLM configuration is specified in the `config.ini` file, with settings for API keys, model names, and connection parameters.

Sources:
- [huixiangdou/service/llm_server_hybrid.py:211-347]()
- [README.md:223-247]()

## Knowledge Management

The Knowledge Management system handles document storage, indexing, and retrieval through the Feature Store component.

```mermaid
graph TB
    Sources["Source Documents"] --> FeatureStore["FeatureStore"]
    
    subgraph FeatureStore
        Preprocess["Preprocess"]
        Splitter["Text Splitters"]
        Embedding["Text Embedding"]
        Indexing["Build Indexes"]
    end
    
    Preprocess --> Splitter
    Splitter --> Embedding
    Embedding --> Indexing
    
    Indexing -->|"Store"| Indexes[("Vector & Sparse Indexes")]
    
    Query["User Query"] --> Retriever["Retriever"]
    Indexes -->|"Search"| Retriever
    
    subgraph Retriever
        DenseRet["Dense Retrieval (FAISS)"]
        SparseRet["Sparse Retrieval (BM25)"]
        KGRet["Knowledge Graph Retrieval"]
        Reranker["Reranker"]
    end
    
    Retriever -->|"Relevant Documents"| Context["Context for LLM"]
```

### Document Processing Workflow

1. **Document Ingestion**: Processes multiple file formats (PDF, Word, HTML, Markdown, etc.)
2. **Preprocessing**: Cleans and normalizes the text
3. **Text Splitting**: Divides documents into manageable chunks
4. **Embedding**: Converts text chunks into vector representations
5. **Indexing**: Builds both dense and sparse indexes for efficient retrieval

The Feature Store is initialized during system setup and updated when new documents are added:

```bash
python3 -m huixiangdou.service.feature_store
```

Sources:
- [README.md:124-132]()
- [README.md:210-215]()

### Retrieval Methods

HuixiangDou implements multiple complementary retrieval strategies:

1. **Dense Retrieval**: Vector embeddings with FAISS
   - Primary method for document content
   - Uses embedding models like BCE or BGE
   - Optimized for semantic similarity

2. **Sparse Retrieval**: Inverted indexes (BM25)
   - Better for code and technical content
   - Emphasizes exact term matches
   - Used for code retrieval

3. **Knowledge Graph Retrieval**: Concept relationships
   - Improves precision for domain-specific queries
   - Creates connections between related concepts
   - Hybrid approach with dense retrieval

4. **Web Search**: External information
   - Supplements knowledge base with internet information
   - Can be enabled/disabled in configuration
   - Uses external search APIs

Sources:
- [README.md:136-142]()
- [README.md:65-69]()

## Task Processing System

The Task Processing System coordinates activities across components using a Redis-based message queue.

```mermaid
graph LR
    subgraph TaskTypes ["Task Types"]
        AddDocTask["FS_ADD_DOC"]
        UpdateSampleTask["FS_UPDATE_SAMPLE"]
        UpdatePipelineTask["FS_UPDATE_PIPELINE"]
        ChatTask["CHAT"]
    end
    
    Frontend["Frontend Systems"] -->|"Submit Tasks"| TaskQueue[("Redis Task Queue")]
    
    TaskQueue --> TaskProcessor["Task Processor"]
    
    TaskProcessor -->|"Process"| AddDocTask
    TaskProcessor -->|"Process"| UpdateSampleTask
    TaskProcessor -->|"Process"| UpdatePipelineTask
    TaskProcessor -->|"Process"| ChatTask
    
    AddDocTask --> FeatureStore["Feature Store"]
    UpdateSampleTask --> Retriever["Retriever"]
    UpdatePipelineTask --> WebSearch["Web Search"]
    ChatTask --> Pipeline["Pipeline System"]
    
    TaskProcessor -->|"Response"| ResponseQueue[("Redis Response Queue")]
    ResponseQueue --> Frontend
```

### Task Types

The system defines several task types in `HxdTaskType` enum [web/model/huixiangdou.py:35-39]():

1. **`ADD_DOC`**: Add new documents to the Feature Store
   - Processes uploaded files
   - Updates embeddings and indexes

2. **`UPDATE_SAMPLE`**: Update examples for rejection system
   - Updates positive and negative examples
   - Recalculates rejection thresholds

3. **`UPDATE_PIPELINE`**: Modify pipeline configuration
   - Updates pipeline behavior
   - Configures web search integration

4. **`CHAT`**: Process user chat interactions
   - Handles query processing and response generation
   - Manages conversation state

Sources:
- [web/model/huixiangdou.py:35-44]()
- [web/model/huixiangdou.py:21-32]()

### Chat Processing Flow

When a chat request is received:

1. **Request Submission**: Frontend creates a `ChatRequestBody` with content and optional images
2. **Query ID Generation**: System generates a unique query ID for tracking
3. **Task Creation**: A `HxdTask` of type `CHAT` is created and submitted to Redis
4. **Processing**: Task processor routes the request to the appropriate pipeline
5. **Response Generation**: Pipeline generates a response with the LLM
6. **Response Storage**: Response is stored in Redis with the query ID
7. **Result Retrieval**: Frontend fetches the response using the query ID

The `ChatService` class [web/service/chat.py:25-175]() manages this workflow, while `ChatCache` [web/service/cache.py:15-165]() handles the storage and retrieval of requests and responses.

Sources:
- [web/service/chat.py:25-175]()
- [web/service/cache.py:15-165]()
- [web/model/chat.py:9-31]()

## Web Server Architecture

The Web Server architecture provides both frontend and backend components for web-based interaction with HuixiangDou.

```mermaid
graph TB
    subgraph ClientLayer ["Client Layer"]
        Browser["Web Browser"]
        MobilePlatforms["Mobile Apps"]
    end
    
    subgraph ServerLayer ["Web Server Layer"]
        WebFrontend["TypeScript Frontend"]
        APIBackend["Python Backend"]
        GradioUI["Gradio UI"]
    end
    
    subgraph IntegrationLayer ["Integration Layer"]
        LarkAgent["LarkAgent"]
        WechatAgent["WechatAgent"]
        ChatService["ChatService"]
    end
    
    subgraph CommunicationLayer ["Communication Layer"]
        RedisQueues["Redis Task/Response Queues"]
    end
    
    subgraph CoreLayer ["Core Layer"]
        TaskProcessor["Task Processor"]
        FeatureStore["Feature Store"]
        Pipeline["Pipeline System"]
        HybridLLM["HybridLLM Server"]
    end
    
    ClientLayer -->|"HTTP/WebSocket"| ServerLayer
    ServerLayer --> IntegrationLayer
    IntegrationLayer --> CommunicationLayer
    CommunicationLayer --> CoreLayer
    CoreLayer --> CommunicationLayer
    CommunicationLayer --> IntegrationLayer
    IntegrationLayer --> ServerLayer
    ServerLayer --> ClientLayer
```

### Component Responsibilities

1. **Web Frontend**: TypeScript-based user interface
   - Knowledge base management
   - Chat interface
   - Document management
   - Platform integration configuration

2. **Backend Service**: Python-based server
   - API endpoints for frontend interaction
   - Task management and submission
   - Authentication and authorization
   - Platform integration webhooks
   
3. **Integration Agents**: Platform-specific adapters
   - `LarkAgent`: Handles Lark/Feishu integration
   - `WechatAgent`: Manages WeChat integration
   - `ChatService`: Processes chat requests from web interface

4. **Communication Layer**: Redis message queue
   - `TaskQueue`: Queues tasks for processing
   - `ResponseQueue`: Stores and delivers responses

Sources:
- [web/README.md:1-13]()
- [web/service/agent.py:42-389]()
- [web/service/chat.py:25-78]()

## Deployment Configurations

HuixiangDou supports multiple deployment configurations based on hardware availability and performance requirements.

### Hardware Requirements Table

| Configuration | GPU Memory | Description | Reference Config File |
|---------------|------------|-------------|------------------------|
| CPU-only | None | Uses remote LLM APIs for inference | `config-cpu.ini` |
| Standard Edition | 2GB | Local or remote LLM, text retrieval only | `config.ini` |
| Multimodal Edition | 10GB | LLM with image and text retrieval | `config-multimodal.ini` |

### Deployment Options

The system can be deployed in various ways:

1. **Standalone Mode**: All components on a single machine
   - Simplest deployment option
   - Suitable for testing and personal use
   - Limited by single machine resources

2. **Distributed Mode**: Components across multiple machines
   - Redis as the communication backbone
   - Separate machines for frontend, backend, and LLM services
   - More scalable for production use

3. **Containerized Deployment**: Docker-based deployment
   - Pre-built Docker images available
   - Kubernetes-friendly architecture
   - Better resource isolation and scaling

Sources:
- [README.md:167-176]()
- [web/README.md:14-115]()
- [README.md:316-332]()

## Summary

HuixiangDou's system architecture combines modular components connected through a Redis message queue to create a flexible, scalable knowledge assistant. The three-stage pipeline (preprocess, rejection, response) provides an efficient framework for handling queries while the HybridLLM system enables integration with multiple LLM backends. The Feature Store manages document processing and retrieval, while multiple frontend options allow for integration into different platforms and use cases.

This architecture allows HuixiangDou to be deployed in various configurations, from lightweight CPU-only implementations to powerful multimodal systems with extensive knowledge bases.

---

# Page: Pipeline System

# Pipeline System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [huixiangdou/__init__.py](huixiangdou/__init__.py)
- [huixiangdou/api_server.py](huixiangdou/api_server.py)
- [huixiangdou/primitive/__init__.py](huixiangdou/primitive/__init__.py)
- [huixiangdou/primitive/faiss.py](huixiangdou/primitive/faiss.py)
- [huixiangdou/primitive/splitter.py](huixiangdou/primitive/splitter.py)
- [huixiangdou/service/llm.py](huixiangdou/service/llm.py)
- [huixiangdou/service/parallel_pipeline.py](huixiangdou/service/parallel_pipeline.py)

</details>



The Pipeline System is the core processing engine in HuixiangDou that orchestrates the handling of user queries from initial reception to final response generation. It manages the flow of information through multiple stages including query preprocessing, retrieval from various knowledge sources, and response generation using large language models.

For information about how the pipeline integrates with LLMs, see [LLM Integration](#2.2). For details on knowledge retrieval systems, see [Knowledge Management](#2.3).

## Overview

HuixiangDou implements two pipeline variants:

1. **ParallelPipeline**: Processes multiple retrieval strategies concurrently to improve response time while maintaining quality. Designed for repository question-answering use cases.
   
2. **SerialPipeline**: Processes stages sequentially in a more controlled flow. Used for group chat scenarios.

This document focuses primarily on the `ParallelPipeline` implementation, which represents the main query processing workflow.

## Pipeline Architecture

```mermaid
graph TD
    Query["User Query"] --> Pipeline["Pipeline System"]
    
    subgraph "Pipeline System"
        Preproc["PreprocNode"]
        
        subgraph "Parallel Retrieval Layer"
            TextVec["Text2vecRetrieval"]
            Inverted["InvertedIndexRetrieval"]
            Code["CodeRetrieval"]
            Web["WebSearchRetrieval"]
        end
        
        Reduce["ReduceGenerate"]
    end
    
    Preproc -->|"Filter bad queries"| Filter{"Valid Query?"}
    Filter -->|"Yes"| ParallelExec["Parallel Execution"]
    Filter -->|"No"| DirectChat["Direct Chat (no retrieval)"]
    
    ParallelExec --> TextVec
    ParallelExec --> Inverted
    ParallelExec --> Code
    ParallelExec --> Web
    
    TextVec --> Combine["Combine Results"]
    Inverted --> Combine
    Code --> Combine
    Web --> Combine
    
    Combine --> Reduce
    DirectChat --> Reduce
    
    Reduce -->|"Citation Generation"| LLMService["LLM Service"]
    LLMService -->|"Stream Response"| Response["Response to User"]
    
    FeatureStore[("Feature Store")] <--> TextVec
    FeatureStore <--> Inverted
    FeatureStore <--> Code
    Internet(("Internet")) <--> Web
```

Sources: [huixiangdou/service/parallel_pipeline.py:209-235](), [huixiangdou/service/parallel_pipeline.py:243-316]()

## Core Components

### ParallelPipeline

The `ParallelPipeline` class orchestrates the entire query processing workflow. It initializes necessary components like the LLM client and retriever, and coordinates the flow of data between components.

Key responsibilities:
- Initialize processing nodes
- Execute retrieval strategies in parallel
- Combine results and generate responses

Sources: [huixiangdou/service/parallel_pipeline.py:209-242]()

### PreprocNode

This component performs initial query analysis to determine if the query requires knowledge retrieval or can be answered directly.

Key functions:
- Extract user intention and query topic
- Filter out non-questions like greetings
- Provide early rejection for irrelevant queries

```mermaid
flowchart LR
    Query["User Query"] --> PreprocNode
    PreprocNode -->|"Extract intent"| IntentAnalysis["LLM Intent Analysis"]
    IntentAnalysis --> Filter{"Filter Check"}
    Filter -->|"Greeting/Identity"| Reject["Reject: NOT_A_QUESTION"]
    Filter -->|"Valid question"| Accept["Accept for retrieval"]
```

Sources: [huixiangdou/service/parallel_pipeline.py:23-80]()

### Retrieval Nodes

The pipeline implements multiple retrieval strategies that run in parallel:

1. **Text2vecRetrieval**: Vector embedding-based semantic search.
   
   ```python
   # Retrieve from knowledge base using text embeddings
   sess.parallel_chunks = await asyncio.to_thread(self.retriever.text2vec_retrieve, sess.query)
   ```
   
   Sources: [huixiangdou/service/parallel_pipeline.py:81-91]()

2. **InvertedIndexRetrieval**: Traditional keyword-based search using inverted indices.
   
   ```python
   # Retrieve using inverted index (BM25)
   sess.parallel_chunks = await asyncio.to_thread(self.retriever.inverted_index_retrieve, sess.query)
   ```
   
   Sources: [huixiangdou/service/parallel_pipeline.py:92-103]()

3. **CodeRetrieval**: Specialized for retrieving relevant code snippets.
   
   ```python
   # Retrieve from codebase
   sess.parallel_chunks = self.retriever.bm25.get_top_n(query=sess.query.text)
   ```
   
   Sources: [huixiangdou/service/parallel_pipeline.py:104-119]()

4. **WebSearchRetrieval**: Searches the internet for additional information.
   
   ```python
   # Search the web using optimized keywords
   articles, error = await asyncio.to_thread(engine.get, search_keywords, 4)
   ```
   
   Sources: [huixiangdou/service/parallel_pipeline.py:121-179]()

### ReduceGenerate

This component combines retrieved chunks, reranks them, and generates a response using the LLM.

Key functions:
- Combine chunks from all retrieval strategies
- Apply reranking to prioritize the most relevant information
- Generate a citation-enhanced prompt for the LLM
- Stream the generated response back to the user

Sources: [huixiangdou/service/parallel_pipeline.py:181-207]()

## Query Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant Pipeline as ParallelPipeline
    participant Preproc as PreprocNode
    participant Retrieval as Retrieval System
    participant LLM as LLM Service
    
    User->>Pipeline: query, history
    Pipeline->>Pipeline: Create Session
    Pipeline->>Preproc: process(sess)
    
    alt Not a valid question
        Preproc-->>Pipeline: sess.code = NOT_A_QUESTION
        Pipeline->>LLM: Direct chat without context
    else Valid question
        Preproc-->>Pipeline: Continue processing
        
        par Parallel Retrieval
            Pipeline->>Retrieval: Text2Vec retrieval
            Pipeline->>Retrieval: Inverted Index retrieval
            Pipeline->>Retrieval: Code retrieval
            Pipeline->>Retrieval: Web search
        end
        
        Retrieval-->>Pipeline: Return relevant chunks
        Pipeline->>LLM: Generate response with context
    end
    
    LLM-->>Pipeline: Stream response parts
    loop For each response part
        Pipeline-->>User: sess.delta (response part)
    end
```

Sources: [huixiangdou/service/parallel_pipeline.py:243-316]()

## Implementation Details

The parallel execution is implemented using Python's `asyncio` library. The `generate` method in `ParallelPipeline` uses `asyncio.gather()` to execute multiple retrieval strategies concurrently:

```python
# Execute retrieval tasks in parallel
tasks = [text2vec.process_coroutine(copy.deepcopy(sess)), 
         inverted_index.process_coroutine(copy.deepcopy(sess))]

if enable_web_search:
    tasks.append(websearch.process_coroutine(copy.deepcopy(sess)))

if enable_code_search:
    tasks.append(coderetrieval.process_coroutine(copy.deepcopy(sess)))

task_results = await asyncio.gather(*tasks, return_exceptions=True)
```

Sources: [huixiangdou/service/parallel_pipeline.py:296-311]()

### Session Object

The `Session` object serves as a container that tracks the state of query processing through the pipeline:

- `query`: The original user query
- `history`: Chat history for context
- `code`: Error code indicating current state
- `parallel_chunks`: Retrieved chunks from all sources
- `delta`: Current response part (for streaming)
- `references`: Citation sources for the generated response

## Integration with Other Systems

### Retriever Integration

The pipeline uses a `CacheRetriever` that interfaces with the Feature Store. This component manages:

- Vector embeddings retrieval (using FAISS)
- Sparse retrieval (using BM25)
- Reranking of combined results

```mermaid
flowchart LR
    Query["Query"] --> Retriever["CacheRetriever"]
    
    Retriever --> Dense["FAISS Vector Retrieval"]
    Retriever --> Sparse["BM25 Sparse Retrieval"]
    
    Dense -->|"chunks"| Reranker["Reranker"]
    Sparse -->|"chunks"| Reranker
    
    FeatureStore[("Feature Store")]
    Dense <--> FeatureStore
    Sparse <--> FeatureStore
    
    Reranker --> RankedChunks["Ranked Chunks"]
```

Sources: [huixiangdou/primitive/faiss.py:29-71]()

### LLM Integration

The pipeline integrates with the LLM service for:
- Intent analysis and query classification
- Web search keyword generation
- Final response generation with context

## Usage in API Server

The API server initializes and uses the pipeline based on the specified use case:

```python
# Initialize based on scenario
if 'chat_with_repo' in args.pipeline:
    assistant = ParallelPipeline(work_dir=args.work_dir, config_path=args.config_path)
elif 'chat_in_group' in args.pipeline:
    assistant = SerialPipeline(work_dir=args.work_dir, config_path=args.config_path)
```

And then processes requests through it:

```python
# Stream response
async for sess in assistant.generate(query=query, enable_web_search=False):
    if sentence == '' and len(sess.references) > 0:
        sentence = format_refs(sess.references)
    
    if len(sess.delta) > 0:
        sentence += sess.delta
        yield sentence
```

Sources: [huixiangdou/api_server.py:110-117](), [huixiangdou/api_server.py:77-86]()

## Conclusion

The Pipeline System is a flexible and powerful orchestration mechanism that forms the backbone of HuixiangDou's query processing capabilities. Through its parallel retrieval architecture, it efficiently combines multiple knowledge sources to provide comprehensive and relevant responses to user queries.

The system's modular design makes it adaptable to different use cases and extensible for adding new retrieval or processing strategies. The asynchronous processing model enables responsive user interactions through streaming responses even for complex queries that require extensive retrieval and processing.

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [config-cpu.ini](config-cpu.ini)
- [huixiangdou/service/__init__.py](huixiangdou/service/__init__.py)
- [huixiangdou/service/helper.py](huixiangdou/service/helper.py)
- [huixiangdou/service/llm_client.py](huixiangdou/service/llm_client.py)
- [huixiangdou/service/llm_server_hybrid.py](huixiangdou/service/llm_server_hybrid.py)
- [huixiangdou/service/web_search.py](huixiangdou/service/web_search.py)
- [requirements.txt](requirements.txt)
- [tests/test_kimi.py](tests/test_kimi.py)
- [tests/test_pyppeteer.py](tests/test_pyppeteer.py)
- [unittest/service/test_llm_server_remote.py](unittest/service/test_llm_server_remote.py)

</details>



This document explains the LLM (Large Language Model) integration system in HuixiangDou. It details how HuixiangDou connects to and uses both local and remote LLM services to provide natural language understanding and generation capabilities. For information about the knowledge retrieval system that works alongside LLMs, see [Knowledge Management](#2.3).

## Overview

HuixiangDou implements a flexible LLM integration system that can connect to multiple LLM backends through a unified interface. The system supports both local model inference and remote API-based LLMs, with automatic fallbacks and a consistent API interface. LLM services provide the core intelligence for answering user queries, reasoning about retrieved documents, and determining when to reject out-of-scope questions.

### Architecture Diagram

```mermaid
flowchart TD
    subgraph "Application Layer"
        Pipeline["Pipeline System"]
        SerialPipeline["SerialPipeline"]
        ParallelPipeline["ParallelPipeline"]
    end

    subgraph "LLM Integration Layer"
        LLM["LLM Class"]
        HybridLLM["HybridLLMServer"]
        
        subgraph "Local LLM"
            InferenceWrapper["InferenceWrapper"]
            ModelTypes["Supported Models:
            - Qwen2
            - Qwen1.5 
            - InternLM2"]
        end
        
        subgraph "Remote LLM APIs"
            KimiAPI["Kimi API"]
            StepAPI["Step API"]
            DeepSeekAPI["DeepSeek API"]
            OpenAIAPI["OpenAI API"]
            ZhipuAPI["Zhipu AI"]
            SiliconCloudAPI["SiliconCloud API"]
            VllmAPI["VLLM API"]
        end
    end

    Pipeline --> LLM
    SerialPipeline --> LLM
    ParallelPipeline --> LLM
    
    LLM --> HybridLLM
    
    HybridLLM --> LocalOrRemote{Choose Local or Remote}
    LocalOrRemote -->|Local| InferenceWrapper
    LocalOrRemote -->|Remote| RemoteSelector

    InferenceWrapper --> ModelTypes
    
    RemoteSelector{Remote LLM Selector} --> KimiAPI
    RemoteSelector --> StepAPI
    RemoteSelector --> DeepSeekAPI
    RemoteSelector --> OpenAIAPI
    RemoteSelector --> ZhipuAPI
    RemoteSelector --> SiliconCloudAPI
    RemoteSelector --> VllmAPI
```

Sources: [huixiangdou/service/llm_server_hybrid.py:157-483](), [README.md:108-120](), [config-cpu.ini:33-58]()

## Core Components

### HybridLLMServer

The `HybridLLMServer` is the central component for LLM integration, providing a unified interface for both local and remote LLM services. It handles initialization of LLM backends, text generation, error handling, and retry logic.

```mermaid
classDiagram
    class HybridLLMServer {
        +device: str
        +retry: int
        +llm_config: dict
        +server_config: dict
        +enable_remote: bool
        +enable_local: bool
        +local_max_length: int
        +remote_max_length: int
        +remote_type: str
        +rpm: RPM
        +tpm: TPM
        +inference: InferenceWrapper
        +backend2model: dict
        +__init__(llm_config, device, retry)
        +call_kimi(prompt, history, remote_api_key, model)
        +call_step(prompt, history, remote_api_key, model)
        +call_openai(prompt, history, remote_api_key, model, base_url, system)
        +chat_stream(prompt, history, backend)
        +chat(prompt, history, backend)
    }
    
    class InferenceWrapper {
        +model_path: str
        +tokenizer
        +streamer
        +model
        +__init__(model_path)
        +chat_stream(prompt, history)
        +chat(prompt, history)
    }
    
    class RPM {
        +limit: int
        +wait()
    }
    
    class TPM {
        +limit: int
        +wait(token_count)
    }
    
    HybridLLMServer --> InferenceWrapper: uses for local models
    HybridLLMServer --> RPM: for rate limiting
    HybridLLMServer --> TPM: for token limiting
```

Sources: [huixiangdou/service/llm_server_hybrid.py:157-483](), [huixiangdou/service/llm_server_hybrid.py:54-155]()

The HybridLLMServer decides whether to use local or remote LLM based on:
1. Configuration settings (`enable_local` and `enable_remote`)
2. The requested backend in the call
3. Input text length compared to configured maximum lengths

### Rate Limiting

The system implements rate limiting through two classes:
- `RPM` (Requests Per Minute): Limits the number of requests sent to LLM services
- `TPM` (Tokens Per Minute): Limits the total number of tokens processed

These are important for managing API costs and preventing rate limit errors when using remote services.

Sources: [huixiangdou/service/llm_server_hybrid.py:193-194]()

### Web Service

The HybridLLMServer is exposed as a FastAPI web service, providing HTTP endpoints for LLM interactions:

```mermaid
flowchart LR
    Client[Client Applications] -->|HTTP POST| APIServer[API Server]
    
    subgraph APIServer
        InferenceEndpoint["/inference\n(Sync API)"]
        StreamEndpoint["/stream\n(Streaming API)"]
    end
    
    APIServer --> HybridLLM[HybridLLMServer]
    HybridLLM --> LocalOrRemote{Local or Remote}
    LocalOrRemote -->|Local| Local[Local Model]
    LocalOrRemote -->|Remote| Remote[Remote API]
```

Sources: [huixiangdou/service/llm_server_hybrid.py:553-562]()

## Local LLM Integration

HuixiangDou can run LLMs locally using the `InferenceWrapper` class. This wrapper provides a uniform interface for different model architectures.

### Supported Local Models

The system supports various model architectures including:
- **Qwen2 models**: Loaded with model-specific configurations
- **Qwen1.5 models**: Loaded with trusted remote code
- **InternLM2 models**: Loaded with half-precision for memory efficiency
- **VLLM-served models**: Via HTTP API

### Local Model Configuration

To configure local model usage:

```ini
[llm]
enable_local = 1

[llm.server]
local_llm_path = "/path/to/model"
local_llm_max_text_length = 8000
local_llm_bind_port = 8000
```

Sources: [huixiangdou/service/llm_server_hybrid.py:54-155](), [huixiangdou/service/llm_server_hybrid.py:192-210]()

## Remote LLM Integration

HuixiangDou supports multiple remote LLM services through their respective APIs. The system provides specialized handlers for each service to accommodate their unique requirements.

### Supported Remote Services

| Provider | Configuration Type | Supported Models | Notes |
|----------|-------------------|------------------|-------|
| Kimi | `kimi` | `moonshot-v1-8k`, `moonshot-v1-32k`, `moonshot-v1-128k` | Auto-selects model based on prompt length |
| Step | `step` | `step-1-8k`, `step-1-32k`, `step-1-128k`, `step-1-256k` | Auto-selects model based on prompt length |
| DeepSeek | `deepseek` | `deepseek-chat` | |
| Zhipu AI | `zhipuai` | `glm-4` | |
| OpenAI | `gpt` | Any OpenAI model | |
| Xi-API | `xi-api` | `gpt-4-0613` | Chinese GPT proxy |
| SiliconCloud | `siliconcloud` | `alibaba/Qwen1.5-110B-Chat` | |
| VLLM | `vllm` | Any model served by VLLM | |

### Remote Service Configuration

Example configuration for remote LLM service:

```ini
[llm]
enable_remote = 1

[llm.server]
remote_type = "kimi"
remote_api_key = "sk-xxxxxxxxxxxxxxxxxxxxxxxx"
remote_llm_model = "auto"
remote_llm_max_text_length = 128000
rpm = 500
tpm = 200000
```

Sources: [huixiangdou/service/llm_server_hybrid.py:382-450](), [config-cpu.ini:33-58](), [README.md:224-250]()

## Integration Flow

```mermaid
sequenceDiagram
    participant Application as "Application (Pipeline)"
    participant LLM as "LLM Class"
    participant HybridLLM as "HybridLLMServer"
    participant Backend as "LLM Backend"
    
    Application->>LLM: chat(prompt, history)
    LLM->>HybridLLM: chat_stream(prompt, history, backend)
    
    alt Local Backend
        HybridLLM->>Backend: InferenceWrapper.chat_stream()
    else Remote Backend
        HybridLLM->>HybridLLM: Select appropriate API handler
        HybridLLM->>Backend: Call remote API (with retries)
    end
    
    Backend-->>HybridLLM: Generated text chunks
    HybridLLM-->>LLM: Text chunks via async generator
    LLM-->>Application: Complete response
```

Sources: [huixiangdou/service/llm_server_hybrid.py:349-482]()

## Error Handling and Retries

HuixiangDou implements robust error handling for LLM interactions:

1. **Exponential Backoff Retries**: Failed requests to remote services are retried with exponential backoff
2. **Automatic Fallback**: Can fall back from local to remote model (or vice versa) based on configuration
3. **API Key Validation**: Detects API key errors and raises appropriate exceptions
4. **Rate Limiting**: Prevents overwhelming services with too many requests

Sources: [huixiangdou/service/llm_server_hybrid.py:427-449]()

## Client Usage

The system provides two client interfaces to interact with LLM services:

1. **LLM Class**: The recommended modern interface
2. **ChatClient Class**: A legacy client (deprecated)

### Example Usage with LLM Class

```python
from huixiangdou.service import LLM

# Initialize LLM with configuration
llm = LLM(config_path="config.ini")

# Synchronous chat
response = await llm.chat(prompt="What is HuixiangDou?")

# Stream response
async for chunk in llm.chat_stream(prompt="Tell me about LLMs"):
    print(chunk, end="")
```

Sources: [huixiangdou/service/helper.py:336-373](), [huixiangdou/service/__init__.py:9]()

## Configuration Options

The LLM integration system is highly configurable, with options defined in configuration files:

### LLM Server Configuration

```ini
[llm]
enable_local = 1  # Enable/disable local LLM
enable_remote = 1  # Enable/disable remote LLM

[llm.server]
# Local model configuration
local_llm_path = "/path/to/model"
local_llm_max_text_length = 8000
local_llm_bind_port = 8000

# Remote model configuration
remote_type = "kimi"  # One of supported remote services
remote_api_key = "sk-xxxxxxxx"
remote_llm_model = "auto"
remote_llm_max_text_length = 128000

# Rate limiting
rpm = 500  # Requests per minute
tpm = 200000  # Tokens per minute
```

Sources: [config-cpu.ini:33-58](), [README.md:224-250]()

## Testing LLM Integration

HuixiangDou includes comprehensive tests for LLM integration:

- **Remote API Tests**: Verify connectivity and response quality from different remote LLM services
- **Local Model Tests**: Test local model loading and inference
- **Prompt Handling**: Verify correct handling of prompts and history

These tests help ensure reliable LLM integration across different deployment scenarios.

Sources: [unittest/service/test_llm_server_remote.py:1-208](), [tests/test_kimi.py:1-49]()

## Best Practices

When working with the LLM integration system in HuixiangDou:

1. **API Keys Management**: Store API keys securely and use environment variables when possible
2. **Rate Limiting**: Configure appropriate RPM and TPM values based on your API tier
3. **Model Selection**: Choose the appropriate model based on your requirements for quality and speed
4. **Local vs Remote**: For development, local models are convenient; for production, remote APIs often provide better performance
5. **Error Handling**: Always handle potential LLM errors in your application code

Sources: [huixiangdou/service/llm_server_hybrid.py:427-449](), [README.md:224-250]()

---

# Page: Knowledge Management

# Knowledge Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/end2end/main.py](evaluation/end2end/main.py)
- [evaluation/rejection/kg_filter.py](evaluation/rejection/kg_filter.py)
- [huixiangdou/primitive/embedder.py](huixiangdou/primitive/embedder.py)
- [huixiangdou/primitive/limitter.py](huixiangdou/primitive/limitter.py)
- [huixiangdou/primitive/llm_reranker.py](huixiangdou/primitive/llm_reranker.py)
- [huixiangdou/service/feature_store.py](huixiangdou/service/feature_store.py)
- [huixiangdou/service/retriever.py](huixiangdou/service/retriever.py)
- [tests/test_reranker.py](tests/test_reranker.py)

</details>



## Purpose and Scope

The Knowledge Management system in HuixiangDou is responsible for processing, storing, and retrieving knowledge from various documents to provide relevant context for answering user queries. This page details the components that handle document processing, indexing, retrieval mechanisms, and result ranking.

This document focuses on the core knowledge management infrastructure, which is primarily implemented in the Feature Store and Retriever systems. For information about how these components integrate with the broader pipeline system, see [Pipeline System](#2.1).

## Overall Architecture

```mermaid
graph TD
    subgraph "Document Processing"
        Documents["Source Documents"] --> FS["FeatureStore"]
        FS --> Preprocess["Preprocess Files"]
        Preprocess --> Chunk["Split into Chunks"]
        Chunk --> FeatExtract["Extract Features/Embeddings"]
        
        FeatExtract --> DenseIndex["Dense Index (FAISS)"]
        FeatExtract --> SparseIndex["Sparse Index (BM25)"]
        FeatExtract --> InvIndex["Inverted Index (Named Entity)"]
    end
    
    subgraph "Query Processing"
        Query["User Query"] --> Retriever["Retriever"]
        DenseIndex -.-> Retriever
        SparseIndex -.-> Retriever
        InvIndex -.-> Retriever
        KG["Knowledge Graph"] -.-> Retriever
        
        Retriever --> IsRelevant{"Is Relevant?"}
        IsRelevant -->|"No"| Reject["Reject Query"]
        IsRelevant -->|"Yes"| Retrieve["Retrieve Chunks"]
        Retrieve --> Rerank["Rerank Chunks"]
        Rerank --> AssembleContext["Assemble Context"]
        AssembleContext --> FinalContext["Final Context for LLM"]
    end
```

Sources: [huixiangdou/service/feature_store.py](), [huixiangdou/service/retriever.py]()

The Knowledge Management system consists of two main components:
1. **Feature Store**: Processes documents, extracts features, and builds indexes
2. **Retriever**: Handles query processing, retrieval, reranking, and context assembly

## Document Processing and Indexing

### Document Preprocessing

```mermaid
flowchart TD
    Files["Source Files"] --> Detect["Detect File Type"]
    Detect --> MD["Markdown"]
    Detect --> PDF["PDF/Word/Excel/HTML"]
    Detect --> Code["Code Files"]
    Detect --> Image["Images"]
    
    MD --> MDCopy["Copy to Preprocess Dir"]
    PDF --> ExtractText["Extract Text"]
    Code --> CodeCopy["Copy to Preprocess Dir"]
    Image --> Skip["Skip (Not Processed)"]
    
    ExtractText --> SaveText["Save as Text"]
    MDCopy --> Preprocessed["Preprocessed Files"]
    CodeCopy --> Preprocessed
    SaveText --> Preprocessed
```

Sources: [huixiangdou/service/feature_store.py:248-311]()

The preprocessing phase handles various file types:
- Markdown and text files are copied to the preprocess directory
- PDF, Word, Excel, and HTML files have their text extracted and saved
- Code files are copied for special processing
- Images are skipped (unless multimodal embeddings are used)

The preprocessing occurs in the `preprocess` method of the `FeatureStore` class, which uses multiprocessing (Pool with 8 processes) for efficiency. Each file is assigned a unique identifier (MD5 hash) to track it through the system.

### Text Chunking

```mermaid
flowchart TD
    Preprocessed["Preprocessed Files"] --> FileType["Check File Type"]
    FileType --> MDFile["Markdown File"]
    FileType --> TextFile["Plain Text File"]
    FileType --> CodeFile["Code File"]
    
    MDFile --> MDSplit["nested_split_markdown"]
    TextFile --> LangCheck["Check Language"]
    CodeFile --> CodeSplit["split_python_code"]
    
    LangCheck --> ZH["Chinese"]
    LangCheck --> Other["Other Languages"]
    
    ZH --> ChineseSplitter["ChineseRecursiveTextSplitter"]
    Other --> GenericSplitter["RecursiveCharacterTextSplitter"]
    
    MDSplit --> Chunks["Text Chunks with Metadata"]
    ChineseSplitter --> Chunks
    GenericSplitter --> Chunks
    CodeSplit --> Chunks
```

Sources: [huixiangdou/service/feature_store.py:174-217](), [huixiangdou/service/feature_store.py:104-119]()

Documents are split into manageable chunks:
- Markdown files use `parse_markdown` which employs `nested_split_markdown` to preserve structure
- Text files use language-specific splitters based on the configured language:
  - Chinese: `ChineseRecursiveTextSplitter` with keep_separator=True
  - Other languages: `RecursiveCharacterTextSplitter`
- Code files are split by functions, classes, and annotations using `split_python_code`
- Each chunk contains content and metadata about its source document

The default chunk size is 900 characters with 32 character overlap, which can be configured when initializing the FeatureStore. This value defines the approximate size of text segments.

### Index Building

```mermaid
flowchart TD
    Chunks["Text Chunks"] --> Dense["Build Dense Index"]
    Chunks --> Sparse["Build Sparse Index for Code"]
    Chunks --> InvertedEntity["Build Inverted Index"]
    
    Dense --> Embeddings["Create Embeddings via Embedder"]
    Embeddings --> FAISS["FAISS Vector Index"]
    
    Sparse --> BM25["BM25 Index"]
    
    InvertedEntity --> NER["Named Entity Recognition"]
    NER --> EntityIndex["Entity-to-Chunk Mapping"]
```

Sources: [huixiangdou/service/feature_store.py:174-217](), [huixiangdou/service/feature_store.py:156-172](), [huixiangdou/service/feature_store.py:121-154]()

Three types of indexes are built:

1. **Dense Index** (build_dense method):
   - Uses embeddings and FAISS for vector similarity search
   - Supports both text and image content (if multimodal embeddings are enabled)
   - Embeddings are created using the provided `Embedder` class
   - Index is stored in the `db_dense` directory in the working directory

2. **Sparse Index** (build_sparse method):
   - Uses BM25 for keyword matching, primarily for code
   - Code files are split by function, class, and annotation
   - Index is stored in the `db_sparse` directory

3. **Inverted Index** (build_inverted_index method):
   - Maps named entities to their relevant chunks
   - Requires a pre-defined list of named entities (provided via ner_file)
   - Creates a bidirectional mapping between entities and chunks
   - Index is stored in the `db_reverted_index` directory

The `initialize` method in `FeatureStore` orchestrates the entire process from preprocessing to index building.

## Retrieval System

### Embedders

The `Embedder` class provides embedding functionality for both text and images:

```mermaid
graph TD
    subgraph Embedder["Embedder Class"]
        Init["Initialize with model_config"] --> DetectType["Detect Model Type"]
        DetectType --> ModelTypes{"Model Type"}
        
        ModelTypes -->|"bce"| BCE["SentenceTransformer Model"]
        ModelTypes -->|"bge"| BGE["Visualized_BGE (Multimodal)"]
        ModelTypes -->|"siliconcloud"| API["Remote API Client"]
        
        BCE --> EmbedMethods["Embedding Methods"]
        BGE --> EmbedMethods
        API --> EmbedMethods
        
        EmbedMethods --> EmbedQuery["embed_query()"]
        EmbedMethods --> EmbedBatch["embed_query_batch_text()"]
        EmbedMethods --> Distance["distance()"]
    end
```

Sources: [huixiangdou/primitive/embedder.py:17-157]()

The `Embedder` supports multiple types of embedding models:
- `bce`: Text-only embeddings using SentenceTransformer
- `bge`: Multimodal embeddings supporting both text and images
- `siliconcloud`: Remote API-based embeddings with rate limiting

The embedding model is used for both document processing and query processing, ensuring consistent vector representations.

### Query Processing and Retrieval

```mermaid
flowchart TD
    Query["User Query"] --> Embed["Embed Query"]
    Embed --> IsRelevant{"Is Relevant?"}
    IsRelevant -->|"No"| Reject["Reject Query"]
    IsRelevant -->|"Yes"| Retrieve["Retrieve Chunks"]
    
    Retrieve --> Text2Vec["text2vec_retrieve (FAISS)"]
    Text2Vec --> KGBoost["Knowledge Graph Boost"]
    KGBoost --> RetrievedChunks["Retrieved Chunks"]
    
    RetrievedChunks --> LLMReranker["LLM-based Reranker"]
    LLMReranker --> TopChunks["Top Relevant Chunks"]
```

Sources: [huixiangdou/service/retriever.py:224-256](), [huixiangdou/service/retriever.py:117-146](), [huixiangdou/service/retriever.py:258-286]()

Query processing involves:

1. **Query Embedding**: The query is embedded using the same embedding model as the documents

2. **Relevance Check**: The `is_relative` method determines if the query is relevant to the knowledge base
   - Uses a threshold-based approach with vector similarity
   - Can be adjusted based on knowledge graph results
   - Returns a boolean indicating relevance and a similarity score

3. **Chunk Retrieval**: The `text2vec_retrieve` method retrieves relevant chunks
   - Uses FAISS for efficient similarity search
   - Integrates with Knowledge Graph to boost relevance
   - Returns a list of relevant chunks

4. **Reranking**: The retrieved chunks are then reranked for more precise relevance

### Reranking

```mermaid
flowchart TD
    Chunks["Retrieved Chunks"] --> Pairs["Create Query-Chunk Pairs"]
    Pairs --> RerankerType{"Reranker Type"}
    RerankerType -->|"BGE"| BGERerank["BGE LLM Reranker"]
    RerankerType -->|"BCE"| BCERerank["BCE Reranker"]
    RerankerType -->|"API"| APIRerank["Cloud API Reranker"]
    
    BGERerank --> Scores["Relevance Scores"]
    BCERerank --> Scores
    APIRerank --> Scores
    
    Scores --> Sort["Sort Chunks by Score"]
    Sort --> TopN["Top-N Chunks"]
```

Sources: [huixiangdou/primitive/llm_reranker.py:16-189]()

The `LLMReranker` improves retrieval quality:
- Uses more sophisticated models than initial retrieval
- Supports multiple reranker types:
  - `bge`: BGE LLM Reranker using an autoregressive model
  - `bce`: BCE Reranker using a cross-encoder
  - `siliconcloud`: API-based reranking with rate limiting
- Creates query-chunk pairs for precise relevance assessment
- Sorts chunks by relevance score
- Returns the top-N most relevant chunks

The reranker is initialized with a model configuration and a `topn` parameter that determines how many chunks to return.

### Context Assembly

```mermaid
flowchart TD
    TopChunks["Top Reranked Chunks"] --> Process["Process Each Chunk"]
    Process --> AddContent["Add Chunk Content to Context"]
    AddContent --> GetSourceDoc["Get Source Document"]
    GetSourceDoc --> AddContext["Add Document Context"]
    AddContext --> TrackRefs["Track References"]
    TrackRefs --> CheckSize{"Context Size > Limit?"}
    CheckSize -->|"Yes"| TruncateContext["Truncate Context"]
    CheckSize -->|"No"| Continue["Continue Processing"]
    
    TruncateContext --> FinalContext["Final Context"]
    Continue --> Process
```

Sources: [huixiangdou/service/retriever.py:147-222]()

The final context is assembled from the reranked chunks in the `rerank_fuse` method:
- Takes the top reranked chunks from the reranker
- For each chunk, adds its content to the context
- Retrieves the original file content when available
- Adds document context centered around the chunk
- Tracks references to original documents for citation
- Truncates context if it exceeds the maximum length (parameter `context_max_length`)
- Returns the final context, the references, and the original chunks for the LLM

The context assembly process ensures that the LLM has relevant information while staying within token limits.

## Implementation Classes

### Feature Store

The `FeatureStore` class handles document processing and index building:

| Method | Purpose |
|--------|---------|
| `__init__` | Initialize with embedder, config, language, and chunk size |
| `preprocess` | Process files based on type and copy/extract text |
| `parse_markdown` | Special handling for markdown files |
| `build_dense` | Build FAISS vector index for dense retrieval |
| `build_sparse` | Build BM25 index for code retrieval |
| `build_inverted_index` | Build inverted index based on named entities |
| `initialize` | Orchestrate the entire indexing process |

Sources: [huixiangdou/service/feature_store.py:55-340]()

### Retriever

The `Retriever` class handles query processing, retrieval, and context assembly:

| Method | Purpose |
|--------|---------|
| `__init__` | Initialize with models, config, and work directory |
| `text2vec_retrieve` | Retrieve chunks using vector similarity |
| `inverted_index_retrieve` | Retrieve chunks using named entities |
| `rerank_fuse` | Rerank chunks and assemble context |
| `query` | Process query and retrieve relevant context |
| `is_relative` | Check if query is relevant to knowledge base |
| `update_throttle` | Update rejection threshold based on examples |

Sources: [huixiangdou/service/retriever.py:18-286]()

### CacheRetriever

The `CacheRetriever` class provides a caching layer for efficient retriever management:

| Method | Purpose |
|--------|---------|
| `__init__` | Initialize with embedder and reranker models |
| `get` | Get or create a retriever instance |
| `pop` | Remove a retriever from cache |

Sources: [huixiangdou/service/retriever.py:288-350]()

## Performance Considerations

The knowledge management system includes several optimizations:

1. **Multiprocessing**: Document preprocessing uses a process pool for parallel processing
2. **Caching**: The `CacheRetriever` maintains a cache of retriever instances
3. **Rate Limiting**: API-based embedders and rerankers use `RPM` and `TPM` limiters
4. **Efficient Indexing**: FAISS provides efficient similarity search with GPU support
5. **Selective Reranking**: Only top results from initial retrieval are reranked

Sources: [huixiangdou/primitive/limitter.py:6-121]()

## Integration with Evaluation Framework

The knowledge management components integrate with the evaluation framework for measuring performance:

- Retrieval quality can be evaluated with precision, recall, and F1 score
- Embedding distance is used to measure response quality
- ROUGE scores can compare generated responses to ground truth

Sources: [evaluation/end2end/main.py:62-83](), [evaluation/rejection/kg_filter.py:30-82]()

This comprehensive knowledge management system enables efficient storage, retrieval, and ranking of document knowledge to provide highly relevant context for answering user queries.

---

# Page: Frontend Systems

# Frontend Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [huixiangdou/service/config.py](huixiangdou/service/config.py)
- [web/README.md](web/README.md)
- [web/front-end/src/locales/en-US/home.ts](web/front-end/src/locales/en-US/home.ts)
- [web/front-end/src/locales/zh-CN/home.ts](web/front-end/src/locales/zh-CN/home.ts)
- [web/front-end/src/pages/home/home.module.less](web/front-end/src/pages/home/home.module.less)
- [web/front-end/src/pages/home/home.tsx](web/front-end/src/pages/home/home.tsx)
- [web/model/chat.py](web/model/chat.py)
- [web/model/huixiangdou.py](web/model/huixiangdou.py)
- [web/service/agent.py](web/service/agent.py)
- [web/service/cache.py](web/service/cache.py)
- [web/service/chat.py](web/service/chat.py)

</details>



This document provides a comprehensive overview of the frontend systems in HuixiangDou, including the web interface, WeChat and Lark (Feishu) integrations, and how they communicate with the backend services. For information about the backend systems that process the queries, see [Backend Systems](#4).

## Introduction

HuixiangDou provides multiple frontend interfaces to make the knowledge assistant accessible across different platforms. The frontend systems are responsible for:

1. Providing a web interface for direct user interaction
2. Integrating with messaging platforms (WeChat and Lark/Feishu)
3. Managing chat state and queries
4. Handling image uploads and processing
5. Communicating with the backend systems through Redis queues

## Frontend Architecture

The overall frontend architecture is comprised of various interfaces that connect to the backend through integration agents and a messaging system.

```mermaid
graph TB
    User(("User"))
    
    subgraph "Frontend Interfaces"
        WebUI["Web UI"]
        WeChat["WeChat"]
        Lark["Lark/Feishu"]
    end
    
    subgraph "Integration Layer"
        WebService["Chat Service"]
        WechatAgent["Wechat Agent"]
        LarkAgent["Lark Agent"]
    end
    
    subgraph "Communication Layer"
        RedisQueue[("Redis Queues")]
    end
    
    Backend["Backend Systems"]
    
    User --> WebUI
    User --> WeChat
    User --> Lark
    
    WebUI --> WebService
    WeChat --> WechatAgent
    Lark --> LarkAgent
    
    WebService --> RedisQueue
    WechatAgent --> RedisQueue
    LarkAgent --> RedisQueue
    
    RedisQueue --> Backend
    Backend --> RedisQueue
```

Sources: [web/README.md:5-11](), [web/service/agent.py](), [web/service/chat.py]()

## Web Interface

The web interface provides a user-friendly way to interact with HuixiangDou. It includes a login page, knowledge base management, and a chat interface.

### Home Page

The home page serves as the entry point to the web interface. It features:

1. A login form to access or create a knowledge base
2. System statistics (number of knowledge bases, WeChat/Lark integrations, users served)
3. Language selection (supports English and Chinese localization)

```mermaid
sequenceDiagram
    actor User
    participant HomeUI as "Home Page"
    participant API as "API Server"
    participant DB as "Knowledge Base"
    
    User->>HomeUI: Enter knowledge base name & password
    HomeUI->>API: loginBean(name, password)
    API->>DB: Validate or create knowledge base
    DB-->>API: Return feature store ID
    API-->>HomeUI: Success/Error response
    alt Success
        HomeUI->>User: Navigate to knowledge base detail
    else Error
        HomeUI->>User: Display error message
    end
```

The home page displays statistics about system usage, including:
- Total knowledge bases ("beans")
- Monthly active knowledge bases
- WeChat integrations
- Lark/Feishu integrations
- Total chat counts
- Unique user interactions

Sources: [web/front-end/src/pages/home/home.tsx](), [web/front-end/src/locales/zh-CN/home.ts](), [web/front-end/src/locales/en-US/home.ts]()

## Chat System

The chat system handles conversations between users and HuixiangDou through various interfaces. It manages chat state, processes queries, and handles responses.

### Chat Service

The `ChatService` class is a core component that:
1. Processes chat requests
2. Generates unique query IDs
3. Handles image uploads
4. Creates and submits chat tasks to the backend
5. Manages response retrieval

```mermaid
classDiagram
    class ChatService {
        +chat_online(body: ChatRequestBody) async
        +fetch_response(body: ChatOnlineResponseBody) async
        +chat_by_agent(body, type, detail, user_id, query_id) boolean
        +generate_query_id(content) string
        +_store_images(images, query_id) List~string~
        +gen_image_store_path(query_id, name, agent) string
        +case_feedback(body: ChatCaseFeedbackBody) async
    }
    
    class ChatRequestBody {
        +content: string
        +images: List~string~
        +history: List~HxdTaskChatHistory~
    }
    
    class ChatQueryInfo {
        +featureStoreId: string
        +queryId: string
        +type: ChatType
        +request: ChatRequestBody
        +response: ChatResponse
        +detail: object
    }
    
    class ChatType {
        <<enumeration>>
        LARK
        WECHAT
        ONLINE
    }
    
    ChatService --> ChatRequestBody: processes
    ChatService --> ChatQueryInfo: creates and manages
    ChatQueryInfo --> ChatType: has
```

Sources: [web/service/chat.py](), [web/model/chat.py]()

### Chat Flow

When a user sends a message via any frontend interface, the system follows this general flow:

```mermaid
graph TD
    UserQuery["User Query\n(text/image)"]
    
    subgraph "Frontend Processing"
        QueryProcessing["Parse Query"]
        GenerateID["Generate Query ID"]
        StoreImages["Store Images\n(if present)"]
        CreateTaskPayload["Create Task Payload"]
    end
    
    subgraph "Redis Communication"
        SendTask["Send Task to Queue"]
        MonitorResponse["Monitor for Response"]
    end
    
    subgraph "Response Handling"
        ProcessResponse["Process Response"]
        FormatOutput["Format Output\nfor Interface"]
    end
    
    UserResponse["Response to User"]
    
    UserQuery --> QueryProcessing
    QueryProcessing --> GenerateID
    GenerateID --> StoreImages
    StoreImages --> CreateTaskPayload
    CreateTaskPayload --> SendTask
    SendTask --> MonitorResponse
    MonitorResponse --> ProcessResponse
    ProcessResponse --> FormatOutput
    FormatOutput --> UserResponse
```

Sources: [web/service/chat.py:25-78](), [web/service/agent.py:305-389]()

## Messaging Platform Integrations

HuixiangDou integrates with popular messaging platforms to make the knowledge assistant accessible in group chats and direct messages.

### Lark/Feishu Integration

The Lark (also known as Feishu) integration enables HuixiangDou to be used within Lark workspaces. The `LarkAgent` class handles:

1. Processing incoming messages from Lark
2. Extracting text content and handling @mentions
3. Processing and storing images
4. Sending queries to the appropriate knowledge base
5. Responding back to Lark chats

```mermaid
sequenceDiagram
    actor User
    participant LarkChat as "Lark Chat"
    participant LarkAPI as "Lark API"
    participant LarkAgent as "LarkAgent"
    participant ChatSvc as "ChatService"
    participant Redis as "Redis Queues"
    participant Backend as "Backend System"
    
    User->>LarkChat: Send message (text/@mention/image)
    LarkChat->>LarkAPI: Event webhook
    LarkAPI->>LarkAgent: _on_im_message_received()
    LarkAgent->>LarkAgent: _parse_lark_content()
    
    alt Contains Image
        LarkAgent->>LarkAgent: _store_image()
    end
    
    LarkAgent->>ChatSvc: chat_by_agent()
    ChatSvc->>Redis: Push task
    
    Backend->>Redis: Process task
    Backend->>Redis: Push response
    
    LarkAgent->>Redis: Poll for response
    LarkAgent->>LarkAPI: response_callback()
    LarkAPI->>LarkChat: Display response
    LarkChat->>User: Show response
```

Sources: [web/service/agent.py:32-304]()

### WeChat Integration

The WeChat integration allows HuixiangDou to be used in WeChat groups. The `WechatAgent` class handles:

1. Processing incoming messages from WeChat
2. Handling text and image messages
3. Sending queries to the appropriate knowledge base
4. Polling for responses
5. Delivering responses back to WeChat

```mermaid
sequenceDiagram
    actor User
    participant WeChat as "WeChat Group"
    participant WechatAgent as "WechatAgent"
    participant ChatSvc as "ChatService"
    participant Redis as "Redis Queues"
    participant Backend as "Backend System"
    
    User->>WeChat: Send message (text/image)
    WeChat->>WechatAgent: action()
    
    alt Contains Image
        WechatAgent->>WechatAgent: _store_image()
    end
    
    WechatAgent->>ChatSvc: chat_by_agent()
    WechatAgent->>Redis: Record query_id_to_fetch
    ChatSvc->>Redis: Push task
    
    Backend->>Redis: Process task
    Backend->>Redis: Push response
    
    WeChat->>WechatAgent: Poll for response
    WechatAgent->>Redis: _fetch_response()
    WechatAgent->>WeChat: Return response
    WeChat->>User: Show response
```

Sources: [web/service/agent.py:306-389]()

## Frontend-Backend Communication

Communication between the frontend and backend systems is facilitated through Redis queues, which act as a message bus.

### Redis Queue System

The Redis queuing system enables asynchronous communication between frontend interfaces and backend processing components:

```mermaid
graph LR
    subgraph "Frontend"
        WebUI["Web UI"]
        LarkAgent["Lark Agent"]
        WechatAgent["WeChat Agent"]
    end
    
    subgraph "Redis Queues"
        TaskQueue["Task Queue"]
        ResponseQueue["Response Queue"]
    end
    
    subgraph "Backend"
        TaskProcessor["Task Processor"]
        Pipeline["Pipeline System"]
    end
    
    WebUI -->|"HxdTask (CHAT)"| TaskQueue
    LarkAgent -->|"HxdTask (CHAT)"| TaskQueue
    WechatAgent -->|"HxdTask (CHAT)"| TaskQueue
    
    TaskQueue --> TaskProcessor
    TaskProcessor --> Pipeline
    Pipeline --> ResponseQueue
    
    ResponseQueue -->|"ChatResponse"| WebUI
    ResponseQueue -->|"ChatResponse"| LarkAgent
    ResponseQueue -->|"ChatResponse"| WechatAgent
```

Sources: [web/README.md:5-11](), [web/service/chat.py](), [web/model/huixiangdou.py]()

### Chat Query Information Flow

Chat queries follow a structured flow through the system:

```mermaid
graph TD
    UserQuery["User Query"] --> ChatRequestBody
    
    subgraph "Request Structure"
        ChatRequestBody["ChatRequestBody\n- content\n- images\n- history"]
        --> ChatQueryInfo["ChatQueryInfo\n- featureStoreId\n- queryId\n- type\n- request\n- response\n- detail"]
    end
    
    ChatQueryInfo --> HxdTask["HxdTask\n- type: CHAT\n- payload"]
    
    HxdTask --> RedisQueue["Redis Queue"]
    RedisQueue --> Backend["Backend Processing"]
    
    Backend --> ResponseQueue["Response Queue"]
    ResponseQueue --> ChatResponse["ChatResponse\n- code\n- state\n- text\n- references"]
    
    ChatResponse --> ChatQueryInfo
    ChatQueryInfo --> UserInterface["User Interface"]
```

Sources: [web/model/chat.py](), [web/model/huixiangdou.py](), [web/service/cache.py]()

## Data Management and Caching

The frontend systems use Redis for caching query information, responses, and various statistics.

### Chat Cache System

The `ChatCache` class manages:

1. Query requests and responses
2. Feedback on chat cases (good/bad)
3. Query ID tracking for polling mechanisms
4. Usage statistics for platforms and users

This caching system enables efficient response retrieval, platform usage tracking, and system statistics collection.

```mermaid
classDiagram
    class ChatCache {
        +set_query_request(query_id, feature_store_id, info)
        +set_query_response(query_id, feature_store_id, response)
        +get_query_info(query_id, feature_store_id)
        +mget_query_info(query_id_list, feature_store_id)
        +update_case_feedback(feature_store_id, case_type, feedback)
        +record_query_id_to_fetch(feature_store_id, query_id)
        +mget_query_id_to_fetch(feature_store_id)
        +mark_query_id_complete(feature_store_id, query_id_list)
        +mark_agent_used(agent_identifier, agent)
        +hlen_agent_used(agent)
        +mark_monthly_active(feature_store_id)
        +get_monthly_active()
        +add_inference_number()
        +get_inference_number()
        +mark_unique_inference_user(user_identifier, agent)
        +get_unique_inference_user_number()
    }
```

Sources: [web/service/cache.py]()

## Configuration and Deployment

To deploy the frontend systems, several configuration steps are required:

1. Redis server setup with proper authentication
2. Environment variable configuration for Redis connection, JWT secrets, and endpoints
3. For WeChat and Lark integrations, additional configuration for webhook endpoints

Key environment variables include:
- `REDIS_HOST`, `REDIS_PORT`, `REDIS_PASSWORD`: Redis connection settings
- `JWT_SECRET`: For securing web sessions
- `SERVER_PORT`: Port for the backend server
- `HUIXIANGDOU_MESSAGE_ENDPOINT`: Public endpoint for messaging platform callbacks
- `COOKIE_SECURE`: Security setting for HTTPS connections

Sources: [web/README.md:14-73]()

## Summary

The frontend systems of HuixiangDou provide flexible access to the knowledge assistant through:

1. A web interface for direct interaction
2. WeChat integration for group chats
3. Lark/Feishu integration for workspace communication

These interfaces communicate with the backend systems through Redis queues, enabling asynchronous processing and stateless backend architecture. The design allows for horizontal scaling of backend components while maintaining a consistent user experience across all frontend interfaces.

---

# Page: Web Interface

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/front-end/src/locales/en-US/bean-detail.ts](web/front-end/src/locales/en-US/bean-detail.ts)
- [web/front-end/src/locales/en-US/home.ts](web/front-end/src/locales/en-US/home.ts)
- [web/front-end/src/locales/zh-CN/bean-detail.ts](web/front-end/src/locales/zh-CN/bean-detail.ts)
- [web/front-end/src/locales/zh-CN/home.ts](web/front-end/src/locales/zh-CN/home.ts)
- [web/front-end/src/pages/bean-detail/bean-detail.module.less](web/front-end/src/pages/bean-detail/bean-detail.module.less)
- [web/front-end/src/pages/bean-detail/bean-detail.tsx](web/front-end/src/pages/bean-detail/bean-detail.tsx)
- [web/front-end/src/pages/bean-detail/components/integrate-feishu/integrate-feishu.tsx](web/front-end/src/pages/bean-detail/components/integrate-feishu/integrate-feishu.tsx)
- [web/front-end/src/pages/bean-detail/components/toggle-search/toggle-search.tsx](web/front-end/src/pages/bean-detail/components/toggle-search/toggle-search.tsx)
- [web/front-end/src/pages/home/home.module.less](web/front-end/src/pages/home/home.module.less)
- [web/front-end/src/pages/home/home.tsx](web/front-end/src/pages/home/home.tsx)
- [web/front-end/src/services/home.ts](web/front-end/src/services/home.ts)

</details>



The Web Interface component of HuixiangDou provides a user-friendly frontend for creating, managing, and interacting with knowledge bases. This page documents the web UI architecture, key components, and functionality.

For information about messaging platform integrations like WeChat and Lark/Feishu, see [WeChat Integration](#3.4) and [Lark/Feishu Integration](#3.5). For details on the document management interface specifically, see [Document Management](#3.2).

## Architecture Overview

The Web Interface is built using React and TypeScript with a component-based architecture. It communicates with backend services through REST API endpoints defined in the services directory.

### Web Interface Component Structure

```mermaid
graph TD
    subgraph "User Interface"
        Home["Home Page"]
        BeanDetail["Bean Detail Page"]
        
        subgraph "Bean Detail Components"
            Chat["Chat Component"]
            ImportDocs["Document Import"]
            Example["Example Management"]
            IntegrateWeChat["WeChat Integration"]
            IntegrateFeishu["Feishu Integration"]
            ToggleSearch["Web Search Toggle"]
        end
    end
    
    Home --> BeanDetail
    BeanDetail --> Chat
    BeanDetail --> ImportDocs
    BeanDetail --> Example
    BeanDetail --> IntegrateWeChat
    BeanDetail --> IntegrateFeishu
    BeanDetail --> ToggleSearch
    
    subgraph "API Services"
        loginBean["loginBean()"]
        getInfo["getInfo()"]
        addDocs["addDocs()"]
        deleteDocs["deleteDocs()"]
        updateSampleInfo["updateSampleInfo()"]
        getSampleInfo["getSampleInfo()"]
        integrateLark["integrateLark()"]
        integrateWebSearch["integrateWebSearch()"]
        online["online()"]
        onlineResponse["onlineResponse()"]
    end
    
    Home --> loginBean
    BeanDetail --> getInfo
    ImportDocs --> addDocs
    ImportDocs --> deleteDocs
    Example --> updateSampleInfo
    Example --> getSampleInfo
    IntegrateFeishu --> integrateLark
    ToggleSearch --> integrateWebSearch
    Chat --> online
    Chat --> onlineResponse
```

Sources: [web/front-end/src/pages/bean-detail/bean-detail.tsx:1-207](), [web/front-end/src/services/home.ts:1-207]()

## Main Components

### Home Page

The Home page serves as the entry point for users to access or create knowledge bases. It displays system statistics and handles authentication.

```mermaid
sequenceDiagram
    actor "User"
    participant "Home" as HomePage
    participant "loginBean()" as API
    participant "Backend"
    
    User->>HomePage: Enter knowledge base name and password
    HomePage->>API: loginBean(name, password)
    API->>Backend: POST /api/v1/access/v1/login
    Backend-->>API: Return authentication response
    
    alt Authentication Success
        API-->>HomePage: Return { data: { featureStoreId } }
        HomePage->>User: Redirect to Bean Detail page
    else Authentication Failure
        API-->>HomePage: Return error message
        HomePage->>User: Display error message
    end
```

Sources: [web/front-end/src/pages/home/home.tsx:1-162](), [web/front-end/src/services/home.ts:101-112]()

### Bean Detail Page

The Bean Detail page serves as the primary dashboard for managing a specific knowledge base. It displays the knowledge base status and provides access to various functional modules.

```mermaid
flowchart TD
    User --> BeanDetail["Bean Detail (BeanDetail Component)"]
    
    BeanDetail --> getInfo["getInfo() API Call"]
    getInfo --> BeanState["Knowledge Base State:
    - created (0)
    - finished (1)
    - processing (11)
    - failed (-1)
    - processingError (12)
    - paramsError (13)
    - internalError (14)"]
    
    BeanDetail --> |"if beanState === BeanState.finished"| FullFeatures["All Features"]
    BeanDetail --> |"if beanState !== BeanState.finished"| LimitedFeatures["Limited Features"]
    
    FullFeatures --> ImportDocs["Document Management"]
    FullFeatures --> Example["Example Management"]
    FullFeatures --> IntegrateWeChat["WeChat Integration"]
    FullFeatures --> IntegrateFeishu["Feishu Integration"]
    FullFeatures --> ToggleSearch["Web Search Toggle"]
    FullFeatures --> Chat["Chat Testing"]
    
    LimitedFeatures --> ImportDocs2["Document Management Only"]
```

Sources: [web/front-end/src/pages/bean-detail/bean-detail.tsx:19-31](), [web/front-end/src/pages/bean-detail/bean-detail.tsx:109-152](), [web/front-end/src/pages/bean-detail/bean-detail.tsx:195-202]()

### Knowledge Base State Management

The Bean Detail component implements a state management system to track the knowledge base's current status. The component polls the backend for updates when the knowledge base is in the "created" state and documents are being processed.

```mermaid
stateDiagram-v2
    [*] --> Created: New knowledge base
    Created --> Processing: Document upload
    Processing --> Finished: Processing complete
    Processing --> ProcessingError: Error during processing
    Created --> Failed: Creation failed
    Created --> ParamsError: Parameter error
    Created --> InternalError: Internal error
    
    state "Created (0)" as Created
    state "Finished (1)" as Finished
    state "Processing (11)" as Processing
    state "Failed (-1)" as Failed
    state "ProcessingError (12)" as ProcessingError
    state "ParamsError (13)" as ParamsError
    state "InternalError (14)" as InternalError
```

Sources: [web/front-end/src/pages/bean-detail/bean-detail.tsx:23-31](), [web/front-end/src/pages/bean-detail/bean-detail.tsx:46-63](), [web/front-end/src/pages/bean-detail/bean-detail.tsx:96-107]()

## Feature Modules

### Document Management

The Import Documents component allows users to upload and manage documents in the knowledge base. It displays the status of uploaded documents and provides functionality to add or delete documents.

| Supported Document Formats |
|---------------------------|
| PDF                       |
| Word (docx)               |
| Markdown                  |
| Excel                     |
| PowerPoint                |
| HTML                      |
| TXT                       |

Sources: [web/front-end/src/pages/bean-detail/bean-detail.tsx:115-120](), [web/front-end/src/locales/en-US/bean-detail.ts:22-23]()

### Example Management

The Example Management component allows users to provide positive and negative examples to train the knowledge base's response behavior.

- **Positive examples**: Real questions that should receive responses
- **Negative examples**: Idle chatter that should not receive responses

Sources: [web/front-end/src/pages/bean-detail/bean-detail.tsx:123-125](), [web/front-end/src/locales/en-US/bean-detail.ts:30-33]()

### External Integrations

#### WeChat Integration

The WeChat Integration component provides the callback URL needed to configure WeChat integration and links to configuration guidance.

Sources: [web/front-end/src/pages/bean-detail/bean-detail.tsx:128-130](), [web/front-end/src/locales/en-US/bean-detail.ts:41-46]()

#### Feishu/Lark Integration

The Feishu Integration component allows users to configure integration with the Feishu/Lark platform by providing necessary credentials (App ID and App Secret) and displays encryption settings.

```mermaid
sequenceDiagram
    actor "User"
    participant "IntegrateFeishu" as FeishuComponent
    participant "integrateLark()" as API
    participant "Backend"
    
    User->>FeishuComponent: Enter App ID and App Secret
    FeishuComponent->>API: integrateLark(appId, appSecret)
    API->>Backend: POST /api/v1/qalib/v1/integrateLark
    Backend-->>API: Return configuration response
    API-->>FeishuComponent: Return encryption keys and event URL
    FeishuComponent->>User: Display configuration success and parameters
```

Sources: [web/front-end/src/pages/bean-detail/components/integrate-feishu/integrate-feishu.tsx:1-149](), [web/front-end/src/pages/bean-detail/bean-detail.tsx:133-135]()

### Web Search Integration

The Web Search Toggle component enables users to integrate web search capabilities with their knowledge base. When enabled, the knowledge assistant can provide answers based on both local documents and web search results.

```mermaid
sequenceDiagram
    actor "User"
    participant "ToggleSearch" as SearchComponent
    participant "integrateWebSearch()" as API
    participant "Backend"
    
    alt Enable Web Search
        User->>SearchComponent: Toggle web search on
        SearchComponent->>User: Display token input dialog
        User->>SearchComponent: Enter web search token
        SearchComponent->>API: integrateWebSearch(token)
        API->>Backend: POST /api/v1/qalib/v1/integrateWebSearch
        Backend-->>API: Return success response
        API-->>SearchComponent: Update web search status
        SearchComponent->>User: Display success message
    else Disable Web Search
        User->>SearchComponent: Toggle web search off
        SearchComponent->>API: integrateWebSearch("")
        API->>Backend: POST /api/v1/qalib/v1/integrateWebSearch
        Backend-->>API: Return success response
        API-->>SearchComponent: Update web search status
        SearchComponent->>User: Display disabled message
    end
```

Sources: [web/front-end/src/pages/bean-detail/components/toggle-search/toggle-search.tsx:1-99](), [web/front-end/src/pages/bean-detail/bean-detail.tsx:138-140]()

### Chat Testing

The Chat component provides an interface for testing interactions with the knowledge base. It supports text input, emoji, and image uploads.

Sources: [web/front-end/src/pages/bean-detail/bean-detail.tsx:196-201](), [web/front-end/src/locales/en-US/bean-detail.ts:27-29]()

## API Integration

The Web Interface communicates with backend services through a set of REST API endpoints. The primary functions are:

| Function | Purpose | Endpoint |
|----------|---------|----------|
| `loginBean` | Authenticate user and retrieve knowledge base | `/api/v1/access/v1/login` |
| `getInfo` | Get knowledge base details | `/api/v1/qalib/v1/getInfo` |
| `addDocs` | Upload documents | `/api/v1/qalib/v1/addDocs` |
| `deleteDocs` | Remove documents | `/api/v1/qalib/v1/deleteDocs` |
| `updateSampleInfo` | Update example samples | `/api/v1/qalib/v1/updateSampleInfo` |
| `getSampleInfo` | Retrieve example samples | `/api/v1/qalib/v1/getSampleInfo` |
| `integrateLark` | Configure Feishu integration | `/api/v1/qalib/v1/integrateLark` |
| `integrateWebSearch` | Configure web search | `/api/v1/qalib/v1/integrateWebSearch` |
| `online` | Send chat query | `/api/v1/chat/v1/online` |
| `onlineResponse` | Get chat response | `/api/v1/chat/v1/onlineResponse` |
| `caseFeedback` | Provide feedback on responses | `/api/v1/chat/v1/caseFeedback` |

Sources: [web/front-end/src/services/home.ts:95-207]()

## Localization

The Web Interface supports multiple languages through localization files located in the `locales` directory:

- English: [web/front-end/src/locales/en-US/bean-detail.ts](), [web/front-end/src/locales/en-US/home.ts]()
- Chinese: [web/front-end/src/locales/zh-CN/bean-detail.ts](), [web/front-end/src/locales/zh-CN/home.ts]()

Localization is implemented using the `useLocale` hook, which retrieves text based on the current language setting.

Sources: [web/front-end/src/pages/bean-detail/bean-detail.tsx:35](), [web/front-end/src/pages/home/home.tsx:19]()

## User Flow

```mermaid
sequenceDiagram
    actor "User"
    participant "Home" as HomePage
    participant "Bean Detail" as DetailPage
    participant "Backend"
    
    User->>HomePage: Access web interface
    HomePage->>User: Display login form and statistics
    User->>HomePage: Enter knowledge base name and password
    HomePage->>Backend: Authenticate user
    Backend-->>HomePage: Return authentication result
    
    alt Authentication Success
        HomePage->>DetailPage: Redirect to Bean Detail page
        DetailPage->>Backend: Get knowledge base details
        Backend-->>DetailPage: Return knowledge base information
        DetailPage->>User: Display knowledge base dashboard
        
        alt Upload Documents
            User->>DetailPage: Upload documents
            DetailPage->>Backend: Add documents to knowledge base
            Backend-->>DetailPage: Update document status
            DetailPage->>User: Show document processing status
        end
        
        alt Configure Integrations
            User->>DetailPage: Configure external integrations
            DetailPage->>Backend: Save integration settings
            Backend-->>DetailPage: Return integration parameters
            DetailPage->>User: Display integration success
        end
        
        alt Test Chat
            User->>DetailPage: Send test message
            DetailPage->>Backend: Submit chat query
            DetailPage->>Backend: Poll for response
            Backend-->>DetailPage: Return chat response
            DetailPage->>User: Display response and references
        end
    else Authentication Failure
        HomePage->>User: Display error message
    end
```

Sources: [web/front-end/src/pages/home/home.tsx:26-43](), [web/front-end/src/pages/bean-detail/bean-detail.tsx:74-94]()

## Summary

The Web Interface provides a comprehensive frontend for HuixiangDou, allowing users to:

1. Create and access knowledge bases
2. Manage documents and training examples
3. Configure integrations with external platforms like WeChat and Feishu/Lark
4. Enable web search capabilities
5. Test interactions with the knowledge base through a chat interface

The modular architecture allows for easy extension and maintenance, while the responsive design provides a consistent user experience across devices.

---

# Page: Document Management

# Document Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/api/qalib.py](web/api/qalib.py)
- [web/constant/biz_constant.py](web/constant/biz_constant.py)
- [web/front-end/src/components/upload/upload.module.less](web/front-end/src/components/upload/upload.module.less)
- [web/front-end/src/components/upload/upload.tsx](web/front-end/src/components/upload/upload.tsx)
- [web/front-end/src/locales/en-US/components.ts](web/front-end/src/locales/en-US/components.ts)
- [web/front-end/src/locales/zh-CN/components.ts](web/front-end/src/locales/zh-CN/components.ts)
- [web/front-end/src/pages/bean-detail/components/import-docs/import-docs.tsx](web/front-end/src/pages/bean-detail/components/import-docs/import-docs.tsx)
- [web/model/qalib.py](web/model/qalib.py)
- [web/scheduler/huixiangdou_task.py](web/scheduler/huixiangdou_task.py)
- [web/service/qalib.py](web/service/qalib.py)

</details>



## Introduction and Purpose

The Document Management system in HuixiangDou enables users to upload, view, manage, and delete documents that serve as the knowledge base for the assistant. This system forms a crucial component of HuixiangDou's knowledge management infrastructure, providing the interface between user-supplied documents and the feature store system that processes and indexes them for retrieval during chat interactions.

For information about how documents are processed into retrievable knowledge once uploaded, see the Knowledge Management section [2.3](#2.3).

Sources: [web/front-end/src/components/upload/upload.tsx](), [web/service/qalib.py]()

## Document Management Architecture

The document management system consists of several interconnected components that handle the entire lifecycle of documents from upload to deletion.

**Document Management System Architecture**
```mermaid
graph TB
    User["User"] -->|"Uploads Documents"| WebUI["Web UI"]
    
    subgraph "Frontend"
        WebUI -->|"Uses"| UploadComponent["Upload Component"]
        UploadComponent -->|"Makes API calls"| APIClient["API Client"]
    end
    
    subgraph "Backend"
        APIClient -->|"Calls"| QalibAPI["qalib_api"]
        QalibAPI -->|"Uses"| QaLibService["QaLibService"]
        QaLibService -->|"Stores and Updates"| QaLibCache["QaLibCache"]
        QaLibService -->|"Creates Task"| TaskQueue["RDS_KEY_HXD_TASK"]
    end
    
    subgraph "Storage & Processing"
        QaLibCache -->|"Updates"| RedisCache["Redis (RDS_KEY_QALIB_INFO)"]
        QaLibService -->|"Stores Files"| FileSystem["File System (/qa/{feature_store_id})"]
        TaskQueue -->|"Processes"| HuixiangDouTask["HuixiangDou Task Processor"]
        HuixiangDouTask -->|"Updates"| FeatureStore["Feature Store"]
        HuixiangDouTask -->|"Returns Results"| TaskResponse["RDS_KEY_HXD_TASK_RESPONSE"]
    end
    
    TaskResponse -->|"Processed by"| Scheduler["sync_hxd_task_response"]
    Scheduler -->|"Updates"| RedisCache
```

Sources: [web/service/qalib.py:73-147](), [web/scheduler/huixiangdou_task.py:20-44](), [web/api/qalib.py]()

## Document Upload Workflow

The document upload process involves several components working together to handle file validation, storage, and processing.

**Document Upload Flow**
```mermaid
sequenceDiagram
    participant User
    participant WebUI as "Upload Component"
    participant API as "qalib_api.qalib_add_docs()"
    participant Service as "QaLibService.add_docs()"
    participant Redis as "QaLibCache"
    participant FileSystem as "File System"
    participant TaskQueue as "HuixiangDouTask"
    participant Processor as "Feature Store"
    
    User->>WebUI: Select files to upload
    WebUI->>WebUI: Validate file size and type
    Note over WebUI: Checks file size limit (35MB per file)
    Note over WebUI: Validates filename length

    WebUI->>API: POST /v1/addDocs with files
    API->>Service: add_docs(files)
    
    Service->>Service: Check total upload size limit
    Note over Service: Limit: HXD_ADD_DOCS_ONCE_MAX = 1GB
    
    Service->>FileSystem: Store files in /qa/{feature_store_id}
    Service->>Redis: Update docs list via QaLibCache.update_qalib_docs()
    Service->>TaskQueue: Create ADD_DOC task
    TaskQueue->>Processor: Process documents asynchronously
    
    Processor-->>TaskQueue: Return processing result to RDS_KEY_HXD_TASK_RESPONSE
    
    Note over Redis,WebUI: The scheduler processes responses
    Redis-->>WebUI: Document state updated and retrieved
    WebUI-->>User: Display updated document list with status
```

Sources: [web/front-end/src/components/upload/upload.tsx:133-221](), [web/service/qalib.py:93-150](), [web/scheduler/huixiangdou_task.py:20-44]()

### Supported File Types

The system supports a variety of document formats that can be uploaded for knowledge extraction:

```
.pdf, .txt, .md, .docx, .doc, .xlsx, .xls, .csv, .java, .cpp, .py, .js, .go, .html, .pptx
```

Sources: [web/front-end/src/components/upload/upload.tsx:35]()

### File Validation

Before upload, files undergo several validation checks:
- Maximum 200 files per upload operation
- Maximum file size: 35MB per file
- Maximum filename byte length: 255 bytes
- Maximum total upload size: 1GB

Sources: [web/front-end/src/components/upload/upload.tsx:143-159](), [web/service/qalib.py:105-118]()

## Document Status Tracking

Documents go through several states during their lifecycle in the system. The UI provides visibility into these states to help users understand the processing status.

**Document Processing States**
```mermaid
stateDiagram-v2
    [*] --> Pending: File selected
    Pending --> Uploading: Upload button clicked
    Uploading --> Uploaded: Files stored in filesystem
    Uploaded --> Processing: Files sent to task queue
    Processing --> Success: Documents processed successfully
    Processing --> Failed: Error during processing
    
    Success --> [*]: Documents ready for search
    Failed --> [*]: Display error message
```

The system tracks document states through several mechanisms:
1. Frontend transient states: `init`, `uploading`, `done`, `error`
2. Backend processing status stored in Redis: `filesState` in `QalibInfo`

Sources: [web/front-end/src/components/upload/upload.tsx:8](), [web/model/qalib.py:22-25](), [web/scheduler/huixiangdou_task.py:35-38]()

## Document Management UI

The Document Management UI provides a user-friendly interface for uploading, viewing, managing, and deleting documents.

### Upload Interface

The upload interface consists of:
1. A drop zone for selecting files
2. A list of pending uploads showing upload status
3. A list of already uploaded documents with their processing status
4. Search functionality to find specific documents
5. Batch selection and deletion capability

Sources: [web/front-end/src/components/upload/upload.tsx:249-337](), [web/front-end/src/components/upload/upload.module.less]()

### Document List and Management

The document list shows all uploaded documents along with their processing status:
- Processing: Documents that have been uploaded but are still being indexed
- Successful: Documents that have been successfully processed and are available for search
- Failed: Documents that encountered errors during processing

Users can:
- Search for specific documents by name
- Select individual or all documents
- Delete selected documents

Sources: [web/front-end/src/components/upload/upload.tsx:273-334](), [web/front-end/src/locales/en-US/components.ts:10-25]()

## Backend Document Storage

Documents uploaded to the system are stored on the filesystem in a directory structure organized by feature store ID.

### File Storage Structure

```
web/qa/{feature_store_id}/
  ├── document1.pdf
  ├── document2.txt
  ├── document3.docx
  └── ...
```

The system creates directories on demand when documents are uploaded to a new feature store. This location is stored in the `docBase` field of the `QalibInfo` object.

Sources: [web/service/qalib.py:32-43](), [web/model/qalib.py:28-39]()

### Redis Document Tracking

The system uses Redis to track documents associated with each feature store:

| Redis Key | Purpose |
|-----------|---------|
| `HuixiangDou:qalib:info` | Stores `QalibInfo` objects including document lists |
| `HuixiangDou:Task` | Queues document processing tasks |
| `HuixiangDou:TaskResponse` | Stores document processing results |

Each feature store has a corresponding entry in the Redis hash `HuixiangDou:qalib:info` containing information about its documents.

Sources: [web/constant/biz_constant.py:9-14](), [web/service/qalib.py:282-304]()

## Document Processing Task Flow

When documents are uploaded, the system creates asynchronous tasks to process them. This prevents the UI from blocking during potentially lengthy document processing operations.

**Document Processing Task Flow**
```mermaid
graph TB
    Upload["QaLibService.add_docs()"] -->|"Creates"| AddDocTask["HxdTask(type=ADD_DOC)"]
    AddDocTask -->|"Pushed to"| TaskQueue["Redis: HuixiangDou:Task"]
    
    subgraph "Asynchronous Processing"
        TaskQueue -->|"Consumed by"| HuixiangDou["Feature Store Processing"]
        HuixiangDou -->|"Creates"| Response["HxdTaskResponse"]
        Response -->|"Pushed to"| ResponseQueue["Redis: HuixiangDou:TaskResponse"]
    end
    
    subgraph "Response Handling"
        ResponseQueue -->|"Consumed by"| Scheduler["sync_hxd_task_response()"]
        Scheduler -->|"Processes"| HandleAddDoc["handle_task_add_doc_response()"]
        HandleAddDoc -->|"Updates"| QalibInfo["QalibInfo in Redis"]
    end
    
    QalibInfo -->|"Reflected in"| UI["Web UI Document List"]
```

Sources: [web/service/qalib.py:139-146](), [web/scheduler/huixiangdou_task.py:20-44](), [web/model/huixiangdou.py]()

### Task Response Handling

The system processes document task responses asynchronously:

1. A scheduler function `sync_hxd_task_response()` runs periodically
2. It retrieves responses from the Redis queue `HuixiangDou:TaskResponse`
3. For document additions, it calls `handle_task_add_doc_response()`
4. This function updates the document status in Redis

Documents have individual status tracking that can show which documents were successfully processed and which encountered errors.

Sources: [web/scheduler/huixiangdou_task.py:81-105](), [web/model/qalib.py:22-25]()

## Document Deletion

The system also supports document deletion through a similar flow:

1. User selects documents to delete in the UI
2. The UI calls the `deleteDocs` API
3. Backend removes files from the filesystem
4. Updates the document list in Redis
5. Creates a task to update the feature store

**Document Deletion Flow**
```mermaid
sequenceDiagram
    participant User
    participant UI as "Upload Component"
    participant API as "qalib_api.qalib_delete_docs()"
    participant Service as "QaLibService.delete_docs()"
    participant FileSystem as "File System"
    participant Redis as "QaLibCache"
    participant TaskQueue as "HuixiangDouTask"
    
    User->>UI: Select documents to delete
    User->>UI: Click delete button
    UI->>API: POST /v1/deleteDocs with file list
    API->>Service: delete_docs(filenames)
    
    Service->>FileSystem: Remove files from disk
    Service->>Redis: Update document list via rewrite_qalib_docs()
    Service->>TaskQueue: Create ADD_DOC task with updated file list
    
    TaskQueue-->>Redis: Processing results
    Redis-->>UI: Updated document list
    UI-->>User: Display updated document list
```

Note that document deletion triggers a rebuild of the knowledge base with the remaining documents.

Sources: [web/front-end/src/components/upload/upload.tsx:224-237](), [web/service/qalib.py:152-189](), [web/api/qalib.py:45-50]()

## Integration with Knowledge Management

The Document Management system integrates with the Knowledge Management system by:

1. Storing documents in a filesystem location accessible to the feature store
2. Creating asynchronous tasks to trigger document processing by the feature store
3. Updating document status based on processing results

This integration enables uploaded documents to be processed into embeddings and indexed for retrieval during chat sessions.

Sources: [web/service/qalib.py:139-146](), [web/scheduler/huixiangdou_task.py:20-44]()

---

# Page: Chat Interface

# Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/front-end/scripts/proxy.ts](web/front-end/scripts/proxy.ts)
- [web/front-end/src/components/upload/delete-btn.tsx](web/front-end/src/components/upload/delete-btn.tsx)
- [web/front-end/src/pages/bean-detail/components/chat/chat.module.less](web/front-end/src/pages/bean-detail/components/chat/chat.module.less)
- [web/front-end/src/pages/bean-detail/components/chat/chat.tsx](web/front-end/src/pages/bean-detail/components/chat/chat.tsx)
- [web/front-end/src/pages/bean-detail/components/example/example.module.less](web/front-end/src/pages/bean-detail/components/example/example.module.less)
- [web/front-end/src/pages/bean-detail/components/example/example.tsx](web/front-end/src/pages/bean-detail/components/example/example.tsx)
- [web/front-end/src/pages/bean-detail/components/example/index.tsx](web/front-end/src/pages/bean-detail/components/example/index.tsx)

</details>



This documentation covers the Chat Interface component in HuixiangDou, which provides the core user interaction mechanism for communicating with the knowledge assistant. The Chat Interface handles message display, user input, response retrieval, and feedback collection within the web frontend.

For information about the web frontend as a whole, see [Web Interface](#3.1). For WeChat and Lark integration interfaces, see [WeChat Integration](#3.4) and [Lark/Feishu Integration](#3.5).

## Overview

The Chat Interface is implemented as a React component that provides a real-time messaging experience between users and the HuixiangDou knowledge assistant. It supports text input, displays formatted responses with references, and allows users to provide feedback on responses.

```mermaid
graph TB
    subgraph "Chat Interface Components"
        Chat["Chat Component"]
        MessageItem["MessageItem Component"]
        InputArea["Input Area"]
        MessageList["Message List"]
        FeedbackMechanism["Feedback Mechanism"]
    end
    
    User(("User")) -->|"Types message"| InputArea
    InputArea -->|"handleSendMessage()"| Chat
    Chat -->|"API Request"| Backend[("Backend API")]
    Backend -->|"Response"| Chat
    Chat -->|"Render messages"| MessageList
    MessageList -->|"Display"| MessageItem
    MessageItem -->|"Show to"| User
    User -->|"Feedback"| FeedbackMechanism
    FeedbackMechanism -->|"sendFeedback()"| Backend
```

Sources: [web/front-end/src/pages/bean-detail/components/chat/chat.tsx:133-297]()

## Message Structure

Messages in the Chat Interface follow a defined structure that captures various attributes needed for proper display and interaction.

```mermaid
classDiagram
    class Message {
        queryId: string
        sender: number
        content: string
        code: number
        state: string
        images: string[]
        references: string[]
    }

    class Feedback {
        <<enum>>
        good: 1
        bad: 0
    }
    
    Message -- Feedback : "supports"
```

Each message contains:
- `queryId`: Unique identifier for responses to enable feedback
- `sender`: Indicates message source (0 for user, 1 for assistant)
- `content`: The text content of the message
- `code`: Status code indicating success or failure
- `state`: Current processing state
- `images`: Array of image URLs/base64 strings
- `references`: Array of reference strings shown below the message

Sources: [web/front-end/src/pages/bean-detail/components/chat/chat.tsx:14-22](), [web/front-end/src/pages/bean-detail/components/chat/chat.tsx:24-27]()

## Chat Interaction Flow

The Chat Interface implements an asynchronous communication pattern with the backend server. When a user sends a message, it initiates a sequence of events for message processing and response retrieval.

```mermaid
sequenceDiagram
    participant User
    participant ChatComponent
    participant APIService
    participant BackendServer
    
    User->>ChatComponent: Enter message
    ChatComponent->>ChatComponent: handleSendMessage()
    Note over ChatComponent: Collect message content and images
    ChatComponent->>APIService: online({ content, history, images })
    APIService->>BackendServer: POST /api/online
    BackendServer-->>APIService: Return queryId
    APIService-->>ChatComponent: Return queryId
    
    ChatComponent->>ChatComponent: Display pending message
    loop Every 3 seconds (until response or timeout)
        ChatComponent->>APIService: onlineResponse(queryId)
        APIService->>BackendServer: GET /api/online/response
        BackendServer-->>APIService: Return response status
        APIService-->>ChatComponent: Return response data
        
        alt Response complete
            ChatComponent->>ChatComponent: Update message with response
            ChatComponent->>ChatComponent: Stop polling
        else Timeout (60 attempts)
            ChatComponent->>ChatComponent: Display timeout message
            ChatComponent->>ChatComponent: Stop polling
        end
    end
    
    User->>ChatComponent: Provide feedback (optional)
    ChatComponent->>APIService: caseFeedback(queryId, type)
    APIService->>BackendServer: POST /api/feedback
```

Sources: [web/front-end/src/pages/bean-detail/components/chat/chat.tsx:149-197](), [web/front-end/src/pages/bean-detail/components/chat/chat.tsx:199-262]()

## Key Components

### MessageItem Component

The `MessageItem` component renders individual messages in the chat interface with different styling based on the sender. It also handles the feedback mechanism for assistant responses.

Key features include:
- Different styling for user and assistant messages
- Support for displaying images
- References section for knowledge sources
- Feedback buttons (thumbs up/down) with state tracking
- State information display for error cases

Sources: [web/front-end/src/pages/bean-detail/components/chat/chat.tsx:29-131]()

### Message Input Area

The input area provides a rich text editing experience with the following capabilities:
- Text input with proper styling
- Image embedding support
- Submit on Enter key (with composition handling for IME input)
- Autoscrolling to keep newest messages visible
- Clear after sending

The component uses a `contentEditable` div instead of a standard input field to support rich content.

Sources: [web/front-end/src/pages/bean-detail/components/chat/chat.tsx:274-294](), [web/front-end/src/pages/bean-detail/components/chat/chat.module.less:73-150]()

## API Integration

The Chat Interface integrates with the backend server through three main API endpoints:

```mermaid
graph TD
    subgraph "Chat API Endpoints"
        online["online()"]
        onlineResponse["onlineResponse()"]
        caseFeedback["caseFeedback()"]
    end
    
    subgraph "API Functions"
        sendMessage["Send New Message"]
        pollResponse["Poll for Response"]
        sendFeedback["Send User Feedback"]
    end
    
    online -->|"Implements"| sendMessage
    onlineResponse -->|"Implements"| pollResponse
    caseFeedback -->|"Implements"| sendFeedback
    
    sendMessage -->|"POST"| Backend["/api/online"]
    pollResponse -->|"GET"| Backend2["/api/online/response"]
    sendFeedback -->|"POST"| Backend3["/api/feedback"]
```

These API calls are defined in the services module and are used by the Chat component to:
1. Send new messages to the backend
2. Poll for responses to those messages
3. Send user feedback on responses

The actual API routes are proxied through the development server as configured in `proxy.ts`.

Sources: [web/front-end/src/pages/bean-detail/components/chat/chat.tsx:5](), [web/front-end/scripts/proxy.ts:1-13]()

## Styling and User Experience

The Chat Interface implements a clean, modern chat UI with several UX features:

1. Message bubbles with different colors for user (gray) and assistant (light green)
2. Hover effects for feedback buttons
3. References section with distinct styling
4. Input area with focus and hover states
5. Auto-scrolling to keep the latest messages visible
6. Placeholder text for the input area

The styling is implemented using CSS modules in `chat.module.less` to ensure style encapsulation.

Sources: [web/front-end/src/pages/bean-detail/components/chat/chat.module.less:1-151]()

## Feedback Mechanism

The feedback system allows users to rate assistant responses as helpful or unhelpful:

1. Each assistant message includes feedback buttons (👍 and 👎)
2. Buttons appear on hover with a smooth transition
3. Once feedback is given, only the selected option remains visible
4. Feedback is sent to the backend via the `caseFeedback` API call
5. Feedback is associated with specific responses via the `queryId`

This feedback mechanism helps improve the system over time by collecting user satisfaction data.

Sources: [web/front-end/src/pages/bean-detail/components/chat/chat.tsx:46-48](), [web/front-end/src/pages/bean-detail/components/chat/chat.tsx:81-127]()

## Connection to Example Management

The Chat Interface works alongside the Example system, which allows users to define positive and negative examples to train the system. While not directly part of the Chat component, the Example component works in tandem to improve the quality of responses by providing training data.

Users can access the Example management interface to add positive and negative examples, which are then used to train the underlying retrieval and response systems.

Sources: [web/front-end/src/pages/bean-detail/components/example/example.tsx:1-116]()

## Implementation Details

### State Management

The Chat component maintains several key state variables:
- `messages`: Array of message objects in the conversation
- `queryId`: Tracks the current ongoing query (or empty if none)
- `isComposing`: Tracks IME composition state for proper Enter key handling
- Various refs for DOM manipulation

### Response Polling

When a message is sent:
1. A pending message with "..." content is immediately displayed
2. Polling begins with 3-second intervals
3. Polling continues until a complete response is received or 60 attempts are made (3 minutes timeout)
4. When a response is received, the pending message is replaced with the actual response

This approach provides feedback to users while waiting for responses that might take time to generate.

Sources: [web/front-end/src/pages/bean-detail/components/chat/chat.tsx:199-262]()

---

# Page: WeChat Integration

# WeChat Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.ini](config.ini)
- [huixiangdou/frontend/wechat.py](huixiangdou/frontend/wechat.py)
- [huixiangdou/main.py](huixiangdou/main.py)
- [tests/test_reranker.py](tests/test_reranker.py)

</details>



This page documents the WeChat integration in HuixiangDou, which allows users to interact with the HuixiangDou knowledge assistant through WeChat groups. The integration connects to WeChat using the WKTEAM service API, processes incoming messages, and sends responses back to users.

## System Overview

The WeChat integration serves as a frontend interface in the HuixiangDou system, enabling communication between WeChat users and the core processing pipeline.

### WeChat Integration Architecture

```mermaid
graph TB
    User((WeChat User)) -->|Sends Message| WeChat[(WeChat Platform)]
    WeChat -->|Forwards to| WKTeam["WKTEAM Server"]
    WKTeam -->|HTTP Callback| WkteamManager["WkteamManager"]
    
    subgraph "HuixiangDou System"
        subgraph "Frontend Layer"
            WkteamManager --> RedisQueue["Queue (Redis)"]
            WkteamManager --> MessageParsing["Message Parsing"]
        end
        
        RedisQueue -->|Dequeued messages| Loop["WkteamManager.loop"]
        Loop -->|Creates/Updates| UserObj["User Objects"]
        UserObj -->|Stores| History["Conversation History"]
        
        Loop -->|Query| Pipeline["HuixiangDou Pipeline"]
        Pipeline -->|Response| Loop
        
        Loop -->|Response| WkteamManager
    end
    
    WkteamManager -->|HTTP API| WKTeam
    WKTeam -->|Message| WeChat
    WeChat -->|Displays to| User
```

Sources: [huixiangdou/frontend/wechat.py:392-866](), [huixiangdou/main.py:167-170]()

## Message Processing Flow

The following diagram illustrates how messages flow through the WeChat integration system:

```mermaid
sequenceDiagram
    participant User as "WeChat User"
    participant WX as "WeChat Platform"
    participant WKTeam as "WKTEAM Server"
    participant Manager as "WkteamManager"
    participant Queue as "Redis Queue"
    participant Loop as "manager.loop"
    participant Pipeline as "HuixiangDou Pipeline"
    
    User->>WX: Sends message
    WX->>WKTeam: Forwards message
    WKTeam->>Manager: HTTP callback with message
    Manager->>Queue: Parse & enqueue message
    
    Loop->>Queue: Check for new messages
    Queue->>Loop: Return message
    Loop->>Loop: Parse message into Message object
    
    alt Message is from a new user
        Loop->>Loop: Create new User object
    else Message is from existing user
        Loop->>Loop: Update existing User object
    end
    
    Loop->>Loop: Wait for message completion (12s)
    Loop->>Loop: Concat related messages
    Loop->>Pipeline: Send query to pipeline
    Pipeline->>Loop: Return response
    
    Loop->>Manager: Format and send response
    Manager->>WKTeam: HTTP API call to send message
    WKTeam->>WX: Forward response
    WX->>User: Display response
```

Sources: [huixiangdou/frontend/wechat.py:889-1001]()

## Core Components

### WkteamManager

The `WkteamManager` class is the main controller for WeChat integration. It manages authentication with WKTEAM, handles callbacks, processes messages, and sends responses.

```mermaid
classDiagram
    class WkteamManager {
        +auth: str
        +wId: str
        +wcId: str
        +group_whitelist: dict
        +users: dict
        +messages: list
        +sent_msg: dict
        
        +__init__(config_path)
        +login()
        +set_callback()
        +bind(logdir, port, forward)
        +serve(forward)
        +loop(assistant)
        +send_message(groupId, text)
        +send_image(groupId, image_url)
        +send_emoji(groupId, md5, length)
        +send_url(groupId, description, title, thumb_url, url)
        +revert(groupId)
        +revert_all()
        +download_image(param)
        +fetch_groupchats(user, max_length)
    }
```

Sources: [huixiangdou/frontend/wechat.py:392-888]()

### Message Class

The `Message` class represents a message from WeChat, with methods to parse different message types.

```mermaid
classDiagram
    class Message {
        +data: dict
        +type: str
        +query: str
        +group_id: str
        +global_user_id: str
        +_id: int
        +status: str
        +sender: str
        +url: str
        +content: str
        +push_content: str
        +title: str
        +desc: str
        +thumburl: str
        +md5: str
        +length: int
        
        +__init__()
        +parse(wx_msg, bot_wxid, auth, wkteam_ip_port)
    }
```

Sources: [huixiangdou/frontend/wechat.py:135-291]()

### User Class

The `User` class manages a user's conversation history and message context.

```mermaid
classDiagram
    class User {
        +history: list[Talk]
        +last_msg_time: float
        +last_msg_id: int
        +last_process_time: float
        +_id: str
        +group_id: str
        
        +__init__()
        +feed(msg)
        +concat()
        +update_history(query, reply, refs)
    }
```

Sources: [huixiangdou/frontend/wechat.py:321-389]()

### Redis Queue

The `Queue` class implements a Redis-based queue for message storage and processing.

```mermaid
classDiagram
    class Queue {
        +key: str
        
        +__init__(name, namespace, **redis_kwargs)
        +qsize()
        +empty()
        +put(item)
        +peek_tail()
        +get(block, timeout)
        +get_all()
        +get_nowait()
    }
```

Sources: [huixiangdou/frontend/wechat.py:50-106]()

## Configuration

The WeChat integration is configured in the `config.ini` file. Here are the key configuration parameters:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `frontend.type` | Set to "wechat_wkteam" | `wechat_wkteam` |
| `callback_ip` | Public IP for WeChat callbacks | `101.133.161.11` |
| `callback_port` | Port for WeChat callbacks | `9528` |
| `redis_host` | Redis server hostname | `101.133.161.11` |
| `redis_port` | Redis server port | `6380` |
| `redis_passwd` | Redis server password | `password` |
| `account` | WKTEAM account | `username` |
| `password` | WKTEAM password | `password` |
| `proxy` | WKTEAM proxy location code | `1` (Beijing) |
| `dir` | Directory for WKTEAM data | `wkteam` |

Example group configuration:

```ini
[frontend.wechat_wkteam.43925126702]
name = "茴香豆群（大暑）"
introduction = "github https://github.com/InternLM/HuixiangDou 用户体验群"
```

Sources: [config.ini:74-149]()

## Integration with Main Application

The WeChat integration is initialized in the main application when the frontend type is set to `wechat_wkteam`:

```mermaid
graph LR
    Main["huixiangdou.main.py"] -->|"Read config"| Config["config.ini"]
    Main -->|"Check frontend.type"| Check{"frontend.type == 'wechat_wkteam'?"}
    Check -->|"Yes"| CreateManager["Create WkteamManager"]
    CreateManager -->|"Pass assistant"| StartLoop["Run manager.loop"]
```

Sources: [huixiangdou/main.py:167-170]()

## Key Features

### Message Type Handling

The system supports various WeChat message types:

| Message Type | Code | Description | Handling |
|--------------|------|-------------|----------|
| Text | 80001, 60001 | Plain text messages | Direct processing |
| Reference | 80014, 60014 | Messages quoting other messages | Extract content from XML |
| Image | 80002, 60002 | Image messages | Download and process with OCR if enabled |
| URL | 80007, 60007, 90001 | URL/Link messages | Extract URL, title and description |
| Emoji | 80006 | Custom emoji messages | Extract MD5 and length |

Sources: [huixiangdou/frontend/wechat.py:155-274]()

### Message Revocation

The system can revoke (delete) messages sent by the bot when users send the command `xrevert`:

```mermaid
graph TD
    Message["Incoming Message"] -->|"Contains 'xrevert'?"| Check{"is_revert_command()"}
    Check -->|"Yes"| Revert["revert_all()"]
    Revert -->|"For each recent message"| TimeCheck{"Less than 120 seconds old?"}
    TimeCheck -->|"Yes"| RevokeSingle["Call WKTEAM API to revoke message"]
```

Sources: [huixiangdou/frontend/wechat.py:108-132](), [huixiangdou/frontend/wechat.py:476-509]()

### Image Processing

For image messages, the system:
1. Downloads the image through the WKTEAM API
2. Saves it locally
3. Uses OCR (if configured with Kimi) to extract text from the image
4. Processes the extracted text as a query

Sources: [huixiangdou/frontend/wechat.py:511-572](), [huixiangdou/frontend/wechat.py:908-916]()

### Message Forwarding

The system can forward messages between WeChat groups when the `--forward` flag is enabled:

```mermaid
graph TD
    Msg["Incoming Message"] -->|"forward=true?"| Check{"Is forwarding enabled?"}
    Check -->|"Yes"| GroupCheck{"Is message from whitelist group?"}
    GroupCheck -->|"Yes"| Loop["For each other whitelist group"]
    Loop -->|"Based on message type"| Send["Send to other group"]
    Send -->|"Text"| SendText["send_message()"]
    Send -->|"Image"| SendImage["send_image()"]
    Send -->|"Emoji"| SendEmoji["send_emoji()"]
    Send -->|"Link"| SendURL["send_url()"]
```

Sources: [huixiangdou/frontend/wechat.py:781-823](), [huixiangdou/frontend/wechat.py:1022-1024]()

## Setup Process

### Authentication Process

```mermaid
graph TD
    Config["Read config.ini"] -->|"Load WKTEAM credentials"| Login["login()"]
    Login -->|"Authenticate with WKTEAM"| AuthCheck{"Authentication successful?"}
    AuthCheck -->|"Yes"| GetQR["Get QR code URL"]
    GetQR -->|"Display to user"| Scan["User scans QR code"]
    Scan -->|"WeChat login complete"| GetInfo["Get login info"]
    GetInfo -->|"Save credentials"| SetCallback["set_callback()"]
    SetCallback -->|"Configure callback URL"| Ready["Ready to receive messages"]
```

Sources: [huixiangdou/frontend/wechat.py:574-663]()

### Running the Integration

To start the WeChat integration:

1. Configure the `config.ini` file with proper WKTEAM credentials and WeChat group IDs
2. Run authentication if needed:
   ```
   python -m huixiangdou.frontend.wechat --login --config_path config.ini
   ```
3. Start the HuixiangDou system with WeChat integration:
   ```
   python -m huixiangdou.main --config_path config.ini
   ```

Sources: [huixiangdou/frontend/wechat.py:1029-1040](), [huixiangdou/main.py:151-179]()

## Troubleshooting

### Common Issues

1. **Authentication Failures**:
   - Ensure WKTEAM credentials are correct
   - Check that the proxy location code is accurate
   - Verify the QR code was successfully scanned

2. **Message Delivery Issues**:
   - Check that `callback_ip` is publicly accessible
   - Ensure `callback_port` is open in the firewall
   - Verify Redis connection parameters are correct

3. **Redis Connection Problems**:
   - Redis connection parameters can be set in `config.ini` or environment variables:
     - `REDIS_HOST`
     - `REDIS_PORT`
     - `REDIS_PASSWORD`

Sources: [huixiangdou/frontend/wechat.py:28-47](), [huixiangdou/frontend/wechat.py:427-432]()

## Conclusion

The WeChat integration module enables HuixiangDou to interact with users through WeChat groups using the WKTEAM service as a bridge. It handles various message types, maintains conversation context, and provides features like message revocation and forwarding between groups.

This integration makes the HuixiangDou knowledge assistant accessible to users directly in their WeChat groups, allowing for seamless knowledge sharing and assistance without requiring users to leave their preferred messaging platform.

---

# Page: Lark/Feishu Integration

# Lark/Feishu Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [huixiangdou/service/config.py](huixiangdou/service/config.py)
- [web/README.md](web/README.md)
- [web/front-end/src/pages/bean-detail/components/integrate-feishu/integrate-feishu.tsx](web/front-end/src/pages/bean-detail/components/integrate-feishu/integrate-feishu.tsx)
- [web/front-end/src/pages/bean-detail/components/toggle-search/toggle-search.tsx](web/front-end/src/pages/bean-detail/components/toggle-search/toggle-search.tsx)
- [web/front-end/src/services/home.ts](web/front-end/src/services/home.ts)
- [web/model/chat.py](web/model/chat.py)
- [web/model/huixiangdou.py](web/model/huixiangdou.py)
- [web/service/agent.py](web/service/agent.py)
- [web/service/cache.py](web/service/cache.py)
- [web/service/chat.py](web/service/chat.py)

</details>



## Overview

This document details the Lark/Feishu integration capabilities in HuixiangDou, which enable users to interact with the knowledge assistant through Lark/Feishu messaging platform. The integration allows HuixiangDou to receive messages from Lark/Feishu, process them through its pipeline system, and send responses back to the user in the Lark/Feishu app.

This page focuses specifically on the Lark/Feishu integration components. For information on other messaging platforms, see [WeChat Integration](#3.4). For details on the underlying pipeline processing, see [Pipeline System](#2.1).

## Architecture

### Lark/Feishu Integration Flow Diagram

```mermaid
sequenceDiagram
    participant User as "Lark/Feishu User"
    participant Lark as "Lark/Feishu Platform"
    participant LarkAgent as "LarkAgent"
    participant ChatService as "ChatService"
    participant Redis as "Redis Queue"
    participant Pipeline as "HuixiangDou Pipeline"
    
    User->>Lark: Send message
    Lark->>LarkAgent: Event callback (P2ImMessageReceiveV1)
    LarkAgent->>LarkAgent: _parse_lark_content()
    LarkAgent->>LarkAgent: Process message content
    
    alt Contains image
        LarkAgent->>LarkAgent: _store_image()
    end
    
    LarkAgent->>ChatService: chat_by_agent()
    ChatService->>Redis: Create task (HxdTask)
    
    Note over Redis,Pipeline: Asynchronous processing
    Pipeline->>Redis: Get task
    Pipeline->>Pipeline: Process query
    Pipeline->>Redis: Store response
    
    LarkAgent->>Redis: Poll for response
    LarkAgent->>LarkAgent: response_callback()
    LarkAgent->>Lark: Send response via Lark API
    Lark->>User: Display response
```

Sources: [web/service/agent.py:42-303](), [web/service/chat.py:79-113]()

### Component Architecture

```mermaid
classDiagram
    class LarkAgent {
        +parse_req()
        +parse_rsp()
        +get_event_handler()
        -_on_im_message_received()
        -_get_chat_name()
        -_get_lark_client()
        -_parse_lark_content()
        -_check_should_process()
        -_get_content_type_when_at_user_exists()
        -_store_image()
        +response_callback()
    }
    
    class ChatService {
        -hxd_info
        +chat_by_agent()
        +generate_query_id()
        +gen_image_store_path()
    }
    
    class ChatCache {
        +set_query_request()
        +set_query_response()
        +mark_agent_used()
        +record_query_id_to_fetch()
    }
    
    class QaLibCache {
        +get_lark_info_by_app_id()
        +get_qalib_feature_store_id_by_suffix()
        +get_qalib_info()
    }
    
    class HuixiangDouTask {
        +updateTask()
    }
    
    class ChatQueryInfo {
        +featureStoreId
        +queryId
        +type
        +request
        +response
        +detail
    }
    
    class LarkChatDetail {
        +appId
        +appSecret
        +messageId
    }
    
    class ChatRequestBody {
        +content
        +images
        +history
    }
    
    LarkAgent --> ChatService: Uses
    LarkAgent --> QaLibCache: Gets configuration
    LarkAgent --> ChatQueryInfo: Creates
    LarkAgent --> LarkChatDetail: Creates
    
    ChatService --> ChatCache: Stores information
    ChatService --> HuixiangDouTask: Creates tasks
    ChatService --> ChatRequestBody: Processes
    
    ChatQueryInfo --> LarkChatDetail: Contains
    ChatQueryInfo --> ChatRequestBody: Contains
```

Sources: [web/service/agent.py:42-303](), [web/service/chat.py:25-166](), [web/model/chat.py:44-47]()

## Configuration

### Required Environment Variables

For Lark/Feishu integration to work, the following environment variables must be configured:

```bash
# Lark/Feishu specific configuration
export HUIXIANGDOU_LARK_ENCRYPT_KEY=thisiskey
export HUIXIANGDOU_LARK_VERIFY_TOKEN=sMzyjKi9vMlEhKCZOVtBMhhl8x23z0AG

# Callback endpoint for receiving events from Lark/Feishu
export HUIXIANGDOU_MESSAGE_ENDPOINT=http://your-public-ip:port
```

Sources: [web/README.md:46-56]()

### Integration Parameters

The following parameters are required for Lark/Feishu integration:

| Parameter | Description | Source |
|-----------|-------------|--------|
| appId | Lark application ID | Provided by developer when registering app in Lark developer console |
| appSecret | Lark application secret | Provided by developer when registering app in Lark developer console |
| encryptKey | Key used to decrypt messages from Lark | Generated by HuixiangDou and configured in Lark developer console |
| verificationToken | Token used to verify callback requests | Generated by HuixiangDou and configured in Lark developer console |
| eventUrl | URL for Lark to send events to | Generated by HuixiangDou based on HUIXIANGDOU_MESSAGE_ENDPOINT |

Sources: [web/front-end/src/pages/bean-detail/components/integrate-feishu/integrate-feishu.tsx:23-146](), [web/front-end/src/services/home.ts:23-30]()

## Setup and Configuration Process

### Setting Up Lark/Feishu Integration

Setting up the Lark/Feishu integration requires configuration both in the HuixiangDou system and in the Lark Developer Console:

1. Create a Lark application in the Lark Developer Console
2. Configure the HuixiangDou system with the app credentials
3. Configure the Lark application with event callbacks and security parameters

### Configuration UI

HuixiangDou provides a UI component for configuring Lark/Feishu integration:

```mermaid
flowchart TD
    A["Open Knowledge Base Settings"] --> B["Click 'View Detail' for Lark/Feishu Integration"]
    B --> C["Enter appId and appSecret"]
    C --> D["Save Configuration"]
    D --> E["Copy encryptKey and verificationToken"]
    E --> F["Configure in Lark Developer Console"]
    F --> G["Copy eventUrl"]
    G --> H["Configure as Event Subscription URL in Lark Developer Console"]
```

Sources: [web/front-end/src/pages/bean-detail/components/integrate-feishu/integrate-feishu.tsx:75-143]()

## Message Processing

### Message Types and Content Processing

The `LarkContentType` enum defines the types of messages that can be received from Lark:

| Type | Value | Description | Processed |
|------|-------|-------------|-----------|
| NORMAL_TEXT | 0 | Regular text message | Yes |
| AT_ALL_TEXT | 1 | Message that @mentions all members | Yes |
| AT_BOT_TEXT | 2 | Message that @mentions the bot | Yes |
| AT_OTHER_PERSON_TEXT | 3 | Message that @mentions other users | No |
| IMAGE | 4 | Image message | Yes |
| OTHER | 5 | Other message types | No |
| REPLY | 6 | Reply to a message | No |

Sources: [web/service/agent.py:32-38](), [web/service/agent.py:237-238]()

### Message Processing Flow

```mermaid
flowchart TD
    A["Receive P2ImMessageReceiveV1 event"] --> B["Extract message data\n(chat_id, message_id, app_id)"]
    B --> C["Get app_secret from QaLibCache"]
    C --> D["Get Lark client"]
    D --> E["Get chat name from chat_id"]
    E --> F["Extract feature_store_id from chat name"]
    F --> G["Parse Lark content"]
    
    G --> H{"Content type?"}
    H -->|"NORMAL_TEXT, AT_BOT_TEXT,\nAT_ALL_TEXT"| I["Extract text content"]
    H -->|"IMAGE"| J["Extract image_key"]
    H -->|"Other"| K["Ignore message"]
    
    J --> L["Store image file locally"]
    I --> M["Create ChatRequestBody with text"]
    L --> N["Create ChatRequestBody with image path"]
    
    M --> O["Call chat_by_agent with ChatRequestBody"]
    N --> O
    
    O --> P["Create ChatQueryInfo with request details"]
    P --> Q["Store in ChatCache"]
    Q --> R["Create HxdTask for processing"]
    R --> S["Submit task to Redis queue"]
```

Sources: [web/service/agent.py:89-167](), [web/service/agent.py:198-234]()

### Image Handling

When an image is received in a Lark message, the following process occurs:

1. The image key is extracted from the message content
2. The image is fetched from Lark using the `GetMessageResourceRequest`
3. The image is stored locally in the feature store's image directory
4. The path to the local image file is included in the `ChatRequestBody`

Sources: [web/service/agent.py:253-271](), [web/service/chat.py:155-165]()

## Response Handling

### Response Flow

```mermaid
flowchart TD
    A["Pipeline system generates response"] --> B["Response stored in Redis"]
    B --> C["LarkAgent.response_callback called"]
    C --> D["Extract LarkChatDetail from chat_info"]
    D --> E["Get Lark client"]
    E --> F["Create ReplyMessageRequestBody with response text"]
    F --> G["Create ReplyMessageRequest with original message_id"]
    G --> H["Call client.im.v1.message.areply"]
    H --> I["Response sent to Lark user"]
```

Sources: [web/service/agent.py:274-303]()

### Response Structure

The response sent back to Lark uses the following structure:

```
{
    "text": "<response_text>",
    "msg_type": "text",
    "reply_in_thread": false
}
```

The response is sent as a reply to the original message using the Lark API's `message.reply` endpoint.

Sources: [web/service/agent.py:291-295]()

## Error Handling and Logging

The `LarkAgent` class includes robust error handling and logging throughout the message processing flow:

- If the app_id is not found in the QaLibCache, the message is ignored and an error is logged
- If the chat name cannot be retrieved, the message is ignored and an error is logged
- If the feature store ID cannot be determined from the chat name, the message is ignored and an error is logged
- If an image cannot be fetched or stored, an error is logged
- If the response cannot be sent, an error is logged

All errors are logged with detailed information to help diagnose issues.

Sources: [web/service/agent.py:95-99](), [web/service/agent.py:105-108](), [web/service/agent.py:113-115](), [web/service/agent.py:258-263](), [web/service/agent.py:298-302]()

## Usage Statistics

HuixiangDou tracks usage statistics for Lark/Feishu integration:

1. Each time a message is processed through the Lark agent, the app_id is marked as used
2. The number of unique Lark integrations used is tracked for statistical purposes
3. Usage statistics can be viewed in the administrative dashboard

Sources: [web/service/agent.py:127](), [web/service/cache.py:112-129]()

## Integration with Other Systems

The Lark/Feishu integration interacts with several other components of the HuixiangDou system:

1. **Chat Service**: Handles the processing of chat messages and interaction with the pipeline
2. **Feature Store**: Stores and retrieves knowledge base information
3. **Redis Queue**: Facilitates asynchronous processing of chat tasks
4. **Pipeline System**: Processes queries and generates responses

For more information on these systems, see:
- [Pipeline System](#2.1)
- [Knowledge Management](#2.3)
- [Task Processing](#4.2)

## Conclusion

The Lark/Feishu integration provides a complete solution for interacting with HuixiangDou through the Lark/Feishu messaging platform. It handles message receiving, content parsing, image processing, and response sending, allowing users to leverage the full capabilities of HuixiangDou directly in their Lark/Feishu workspace.

---

# Page: Backend Systems

# Backend Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [huixiangdou/__init__.py](huixiangdou/__init__.py)
- [huixiangdou/api_server.py](huixiangdou/api_server.py)
- [huixiangdou/service/llm.py](huixiangdou/service/llm.py)
- [web/config/env.py](web/config/env.py)
- [web/main.py](web/main.py)
- [web/model/integrate.py](web/model/integrate.py)
- [web/orm/redis.py](web/orm/redis.py)
- [web/proxy/logs/work.txt](web/proxy/logs/work.txt)
- [web/proxy/main.py](web/proxy/main.py)
- [web/proxy/test.py](web/proxy/test.py)
- [web/service/access.py](web/service/access.py)

</details>



This document provides an overview of the backend components that power HuixiangDou, focusing on the server architecture, task processing system, API endpoints, and service integrations. For information about frontend interfaces, see [Frontend Systems](#3), and for details about the knowledge retrieval system, see [Knowledge Management](#2.3).

## Architecture Overview

HuixiangDou's backend is built as a distributed system around asynchronous task processing using Redis queues, with several specialized services handling different types of operations.

### Backend Component Architecture

```mermaid
flowchart TB
    subgraph "Frontend Interfaces"
        WebUI["Web UI"]
        Wechat["WeChat"]
        Lark["Lark/Feishu"]
    end

    subgraph "Backend Systems"
        APIServer["API Server (FastAPI)"]
        TaskProcessor["Task Processor"]
        LLMServer["LLM Server"]
        QALibService["QA Library Service"]
        WebSearch["Web Search Service"]
        
        subgraph "Redis Queues"
            TaskQueue["Task Queue"]
            TaskResponseQueue["Task Response Queue"]
            ChatResponseQueue["Chat Response Queue"]
        end
    end

    subgraph "Data Storage"
        Redis[(Redis DB)]
        FeatureStore[(Feature Store)]
    end

    WebUI --> APIServer
    Wechat --> APIServer
    Lark --> APIServer
    
    APIServer --> TaskQueue
    TaskQueue --> TaskProcessor
    TaskProcessor --> TaskResponseQueue
    TaskProcessor --> ChatResponseQueue
    TaskProcessor --> LLMServer
    TaskProcessor --> QALibService
    TaskProcessor --> WebSearch
    TaskProcessor --> FeatureStore
    
    TaskResponseQueue --> APIServer
    ChatResponseQueue --> APIServer
    
    Redis --- TaskQueue
    Redis --- TaskResponseQueue
    Redis --- ChatResponseQueue
```

Sources: [web/proxy/main.py:350-387](), [web/main.py:1-107]()

## API Server

The API server provides RESTful endpoints for interfacing with HuixiangDou's functionality. It is built using FastAPI and serves as the main entry point for all frontend interfaces.

### Server Configuration

The API server runs with the following configuration:

- Default port: 23333 (configurable via environment variables)
- Multiple workers (default: 3)
- CORS enabled for all origins
- JWT-based authentication

```mermaid
flowchart TB
    subgraph "API Server"
        FastAPI["FastAPI App"]
        
        subgraph "Routers"
            AccessAPI["Access API"]
            QALibAPI["QA Library API"] 
            IntegrateAPI["Integration API"]
            StatisticAPI["Statistics API"]
            ChatAPI["Chat API"]
            MessageAPI["Message API"]
        end
        
        subgraph "Middleware"
            TokenMiddleware["Token Middleware"]
            CORSMiddleware["CORS Middleware"]
        end
    end
    
    Client["Client Requests"] --> FastAPI
    FastAPI --> Middleware
    Middleware --> Routers
    
    AccessAPI --> Authentication["Authentication Service"]
    QALibAPI --> QALibService["QA Library Service"]
    ChatAPI --> TaskQueue[(Redis Task Queue)]
    MessageAPI --> NotificationService["Notification Service"]
    IntegrateAPI --> ExternalServices["External Services"]
```

Sources: [web/main.py:7-56]()

### API Endpoints

The API server exposes the following main endpoints:

| Endpoint | Description | Authentication Required |
|----------|-------------|------------------------|
| `/api/v1/access` | Authentication and user management | No |
| `/api/v1/qalib` | QA library management and integration | Yes |
| `/api/v1/statistic` | Usage statistics and analytics | Partial |
| `/api/v1/chat` | Chat interface and history | Yes |
| `/api/v1/message` | Message handling and notifications | No |

Sources: [web/main.py:44-57]()

## Task Processing System

The task processing system is the core component of HuixiangDou's backend, handling asynchronous processing of various operations through Redis queues.

### Redis Queue Architecture

```mermaid
flowchart LR
    APIServer["API Server"] -->|Tasks| TaskQueue[("Task Queue\n(Redis)")]
    
    TaskQueue --> TaskProcessor["Task Processor"]
    
    TaskProcessor -->|Responses| TaskResponseQueue[("Task Response Queue\n(Redis)")]
    TaskProcessor -->|Chat Responses| ChatResponseQueue[("Chat Response Queue\n(Redis)")]
    
    TaskResponseQueue --> APIServer
    ChatResponseQueue --> APIServer
    
    TaskProcessor --> FeatureStore["Feature Store"]
    TaskProcessor --> WebSearchService["Web Search Service"]
    TaskProcessor --> ChatService["Chat Service"]
```

Sources: [web/proxy/main.py:1-20](), [web/proxy/main.py:350-387]()

### Task Types and Processing Flow

The task processing system handles four main types of tasks:

1. **FS_ADD_DOC**: Adding documents to the feature store
2. **FS_UPDATE_SAMPLE**: Updating samples for retrieval model training
3. **FS_UPDATE_PIPELINE**: Updating pipeline configurations (e.g., web search tokens)
4. **CHAT**: Processing chat requests

```mermaid
flowchart TB
    subgraph "Task Processing Pipeline"
        TaskQueue[("Task Queue")]
        
        subgraph "Task Processor"
            ProcessTask["Process Task"]
            TaskRouter{"Task Type?"}
        end
        
        ProcessTask --> TaskRouter
        
        TaskRouter -->|"FS_ADD_DOC"| BuildFeatureStore["Build Feature Store"]
        TaskRouter -->|"FS_UPDATE_SAMPLE"| UpdateSample["Update Sample"]
        TaskRouter -->|"FS_UPDATE_PIPELINE"| UpdatePipeline["Update Pipeline Config"]
        TaskRouter -->|"CHAT"| ChatWithFeatureStore["Chat With Feature Store"]
        
        BuildFeatureStore --> TaskCallback["Task Callback"]
        UpdateSample --> TaskCallback
        UpdatePipeline --> TaskCallback
        ChatWithFeatureStore --> ChatCallback["Chat Callback"]
        
        TaskCallback --> TaskResponseQueue[("Task Response Queue")]
        ChatCallback --> ChatResponseQueue[("Chat Response Queue")]
    end
```

Sources: [web/proxy/main.py:350-387](), [web/proxy/main.py:34-70]()

### Task Processing Implementation

The task processor continuously polls the task queue for new tasks, deserializes them, and routes them to the appropriate handler based on the task type. After processing, it sends responses back through dedicated response queues.

The core task processing loop:

```python
# Simplified representation of the task processing loop
def process():
    que = Queue(name='Task')
    fs_cache = CacheRetriever('config.ini')
    
    while True:
        msg_pop = que.get(timeout=16)
        if msg_pop is None:
            continue
        msg, error = parse_json_str(msg_pop)
        
        if msg.type == TaskCode.FS_ADD_DOC.value:
            build_feature_store(fs_cache, msg.payload)
        elif msg.type == TaskCode.FS_UPDATE_SAMPLE.value:
            update_sample(fs_cache, msg.payload)
        elif msg.type == TaskCode.FS_UPDATE_PIPELINE.value:
            update_pipeline(msg.payload)
        elif msg.type == TaskCode.CHAT.value:
            loop = always_get_an_event_loop()
            loop.run_until_complete(chat_with_featue_store(fs_cache, msg.payload))
```

Sources: [web/proxy/main.py:350-387]()

## QA Library Service

The QA Library Service manages question and answer pairs that form the knowledge base for HuixiangDou. It provides functionality for creating, updating, and querying QA libraries.

### QA Library Creation and Management

```mermaid
flowchart TB
    subgraph "QA Library Service"
        CreateQALib["Create QA Library"]
        InitQALibInfo["Initialize QA Library Info"]
        SetSuffixMapping["Set Suffix to QA Library Mapping"]
        
        AccessInfo[("Access Info DB")]
        QALibInfo[("QA Library Info DB")]
        SuffixMapping[("Suffix Mapping DB")]
    end
    
    LoginService["Login Service"] --> CreateQALib
    CreateQALib --> InitQALibInfo
    InitQALibInfo --> SetSuffixMapping
    
    CreateQALib -->|"Store"| AccessInfo
    InitQALibInfo -->|"Store"| QALibInfo
    SetSuffixMapping -->|"Store"| SuffixMapping
```

Sources: [web/service/access.py:39-71]()

Each QA library has an associated feature store ID, which is used to store the documents and knowledge base. When a user logs in, the system either retrieves their existing QA library or creates a new one if it doesn't exist.

## LLM Integration

HuixiangDou integrates with various Large Language Model (LLM) providers through a unified interface, enabling flexible switching between models and services.

### LLM Server Architecture

```mermaid
flowchart TB
    subgraph "LLM Integration"
        LLMServer["LLM Server"]
        
        subgraph "Backend Management"
            BackendRegistry["Backend Registry"]
            RateLimiter["Rate Limiter (RPM/TPM)"]
            TokenCounter["Token Counter"]
        end
        
        subgraph "LLM Backends"
            Kimi["Kimi API"]
            Step["Step API"]
            DeepSeek["DeepSeek API"]
            ZhipuAI["ZhipuAI"]
            SiliconCloud["SiliconCloud API"]
            Others["Other LLM APIs"]
        end
    end
    
    TaskProcessor["Task Processor"] --> LLMServer
    LLMServer --> BackendRegistry
    BackendRegistry --> LLMBackends{"Select Backend"}
    
    LLMBackends --> Kimi
    LLMBackends --> Step
    LLMBackends --> DeepSeek
    LLMBackends --> ZhipuAI
    LLMBackends --> SiliconCloud
    LLMBackends --> Others
    
    LLMServer --> RateLimiter
    LLMServer --> TokenCounter
```

Sources: [huixiangdou/service/llm.py:65-289]()

### LLM Backend Management

The LLM server supports multiple backends with automatic model selection based on token size requirements:

```python
def choose_model(self, backend: Backend, token_size: int) -> str:
    model = backend.model
    response_reserve_length = 2048
    # Automatically select appropriate model based on token size
    if backend.name == 'kimi' and model == 'auto':
        if token_size <= 8192 - response_reserve_length:
            model = 'moonshot-v1-8k'
        elif token_size <= 32768 - response_reserve_length:
            model = 'moonshot-v1-32k'
        elif token_size <= 128000 - response_reserve_length:
            model = 'moonshot-v1-128k'
        else:
            raise ValueError('Input token length exceeds 128k')
    # Similar logic for other backends...
    return model
```

Sources: [huixiangdou/service/llm.py:104-129]()

### LLM Request Handling

The LLM server handles both regular chat requests and streaming chat requests with retry logic and rate limiting:

- `chat()` - Standard chat request that returns a complete response
- `chat_stream()` - Streaming chat request that yields incremental response chunks

Both methods implement:
- Input token truncation if necessary
- Rate limiting (RPM and TPM)
- Retry logic for failures
- Token counting for usage tracking

Sources: [huixiangdou/service/llm.py:138-288]()

## Web Search Integration

HuixiangDou integrates with web search services to enhance its knowledge base with up-to-date information from the internet.

### Web Search Configuration

Web search integration is configured through the pipeline configuration and can be updated via the task processing system:

```python
def update_pipeline(payload: types.SimpleNamespace):
    fs_id = payload.feature_store_id
    token = payload.web_search_token
    
    # ...
    
    with open(configpath, encoding='utf8') as f:
        config = pytoml.load(f)
    config['web_search']['x_api_key'] = token
    with open(configpath, 'w', encoding='utf8') as f:
        pytoml.dump(config, f)
    task_state(code=ErrorCode.SUCCESS.value,
               state=ErrorCode.SUCCESS.describe())
```

Sources: [web/proxy/main.py:317-347]()

## Environment Configuration

HuixiangDou's backend services are configured through environment variables, which are managed by the `HuixiangDouEnv` class.

Key environment variables include:

| Variable | Description | Default |
|----------|-------------|---------|
| `SERVER_PORT` | API server port | 23333 |
| `JWT_SECRET` | JWT token secret | "HuixiangDou_is_awesome" |
| `REDIS_HOST` | Redis server host | "localhost" |
| `REDIS_PASSWORD` | Redis server password | "default_password" |
| `REDIS_PORT` | Redis server port | 6379 |
| `COOKIE_SECURE` | Use secure cookies | False |

Sources: [web/config/env.py:10-86]()

## Error Handling and Response Codes

The backend uses a standardized error code system to communicate the status of operations:

```mermaid
flowchart TD
    Operation["Operation"] --> Status{"Success?"}
    
    Status -->|"Yes"| SuccessCode["SUCCESS (Code 0)"]
    Status -->|"No"| ErrorType{"Error Type"}
    
    ErrorType -->|"Parameter"| ParameterError["PARAMETER_ERROR"]
    ErrorType -->|"Internal"| InternalError["INTERNAL_ERROR"]
    ErrorType -->|"Timeout"| TimeoutError["TIMEOUT_ERROR"]
    ErrorType -->|"Not Found"| NotFoundError["NOT_FOUND_ERROR"]
    ErrorType -->|"Auth"| AuthError["AUTH_ERROR"]
    
    SuccessCode --> Response["Response with Results"]
    ParameterError --> ErrorResponse["Error Response with Code/Message"]
    InternalError --> ErrorResponse
    TimeoutError --> ErrorResponse
    NotFoundError --> ErrorResponse
    AuthError --> ErrorResponse
```

Sources: [web/proxy/main.py:34-70](), [huixiangdou/__init__.py:4]()

---

The backend systems in HuixiangDou are designed as a modular, asynchronous architecture that efficiently handles various types of requests through specialized components. The use of Redis queues for task processing enables scalability and fault tolerance, while the flexible LLM integration allows for easy switching between different language model providers.

---

# Page: API Server

# API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [huixiangdou/__init__.py](huixiangdou/__init__.py)
- [huixiangdou/api_server.py](huixiangdou/api_server.py)
- [huixiangdou/service/llm.py](huixiangdou/service/llm.py)
- [web/config/env.py](web/config/env.py)
- [web/main.py](web/main.py)
- [web/model/integrate.py](web/model/integrate.py)
- [web/orm/redis.py](web/orm/redis.py)
- [web/service/access.py](web/service/access.py)

</details>



The API Server is a core backend component of the HuixiangDou system, providing interfaces for clients to interact with the knowledge assistant capabilities. This document details the API architecture, endpoints, and integration points with other system components.

## 1. Overview

HuixiangDou implements two distinct API servers:

1. **Web API Server**: The main API service providing comprehensive endpoints for authentication, knowledge base management, chat functionality, and integrations with messaging platforms.
2. **Inference API Server**: A dedicated server handling query processing and LLM inference, optimized for both streaming and non-streaming responses.

Together, these servers enable multiple frontend interfaces to communicate with HuixiangDou's core pipeline system and knowledge management capabilities.

Sources: [web/main.py:1-107](), [huixiangdou/api_server.py:1-118]()

## 2. Web API Server

### 2.1 Architecture

The Web API Server is built using FastAPI and serves as the primary entry point for client applications interacting with HuixiangDou.

```mermaid
flowchart TB
    subgraph "Clients"
        WebUI["Web UI"]
        WeChat["WeChat Client"]
        Lark["Lark Client"]
        External["External Apps"]
    end

    subgraph "Web API Server"
        CORSMiddleware["CORS Middleware"]
        TokenMiddleware["Token Authentication"]
        
        subgraph "API Routers"
            AccessAPI["access_api<br>(/api/v1/access)"]
            QALibAPI["qalib_api<br>(/api/v1/qalib)"]
            IntegrateAPI["integrate_api<br>(/api/v1/qalib)"]
            StatisticAPI["statistic_api<br>(/api/v1/statistic)"]
            ChatAPI["chat_api<br>(/api/v1/chat)"]
            MessageAPI["message_api<br>(/api/v1/message)"]
        end
        
        StaticFiles["Static File Serving"]
    end
    
    subgraph "Backend Services"
        RedisDB[(Redis DB)]
        TaskQueue["Task Processing System"]
        Pipeline["HuixiangDou Pipeline"]
        FeatureStore["Feature Store"]
    end
    
    Clients --> CORSMiddleware
    CORSMiddleware --> TokenMiddleware
    TokenMiddleware --> API Routers
    
    AccessAPI --> RedisDB
    QALibAPI --> FeatureStore
    IntegrateAPI --> TaskQueue
    ChatAPI --> Pipeline
    MessageAPI --> TaskQueue
    
    StaticFiles --> Clients
```

Sources: [web/main.py:5-57](), [web/main.py:77-89]()

### 2.2 API Endpoints

The Web API Server exposes several API groups, each handling different aspects of the system:

| API Group | Path | Authentication | Purpose |
|-----------|------|----------------|---------|
| Access API | `/api/v1/access` | None | User authentication and access control |
| QA Library API | `/api/v1/qalib` | Token Required | Knowledge base management |
| Integration API | `/api/v1/qalib` | Token Required | External system integrations |
| Statistic API | `/api/v1/statistic` | None | Usage statistics and metrics |
| Chat API | `/api/v1/chat` | Token Required | Chat functionality |
| Message API | `/api/v1/message` | None | Message handling for integrations |

Sources: [web/main.py:44-57]()

### 2.3 Authentication

HuixiangDou implements token-based authentication using JWT (JSON Web Tokens):

```mermaid
sequenceDiagram
    participant Client
    participant AccessAPI as "Access API"
    participant Redis as "Redis DB"
    participant Auth as "Token Middleware"
    participant ProtectedAPI as "Protected API Endpoints"
    
    Client->>AccessAPI: POST /api/v1/access/login (credentials)
    AccessAPI->>Redis: Check credentials
    Redis-->>AccessAPI: Return access info
    AccessAPI->>AccessAPI: Generate JWT token
    AccessAPI-->>Client: Return token via cookie
    
    Client->>Auth: Request to protected endpoint
    Auth->>Auth: Validate JWT token
    alt Valid Token
        Auth->>ProtectedAPI: Forward request
        ProtectedAPI-->>Client: Return response
    else Invalid Token
        Auth-->>Client: Return 401 Unauthorized
    end
```

The token validation is implemented as a FastAPI dependency through the `check_hxd_token` function, which is applied to protected endpoints.

Sources: [web/main.py:47-55](), [web/service/access.py:71-140](), [web/middleware/token.py]()

### 2.4 Configuration

The Web API Server's behavior can be configured through environment variables:

| Environment Variable | Purpose | Default |
|----------------------|---------|---------|
| `SERVER_PORT` | Port for the API server | 23333 |
| `JWT_SECRET` | Secret for JWT token generation | "HuixiangDou_is_awesome" |
| `COOKIE_SECURE` | Whether cookies require HTTPS | False |
| `REDIS_HOST` | Redis server hostname | "localhost" |
| `REDIS_PASSWORD` | Redis server password | "default_password" |
| `REDIS_PORT` | Redis server port | 6379 |
| `REDIS_DB` | Redis database number | 0 |

Sources: [web/config/env.py:10-86]()

## 3. Inference API Server

### 3.1 Architecture

The Inference API Server is a dedicated FastAPI application that focuses specifically on handling inference requests, providing both streaming and non-streaming response capabilities.

```mermaid
flowchart TB
    subgraph "Clients"
        API["API Client"]
    end
    
    subgraph "Inference API Server"
        huixiangdou_inference["POST /huixiangdou_inference"]
        huixiangdou_stream["POST /huixiangdou_stream"]
    end
    
    subgraph "Pipelines"
        SerialPipeline["SerialPipeline"]
        ParallelPipeline["ParallelPipeline"]
    end
    
    subgraph "LLM Services"
        LLMModule["LLM Module"]
        LLMBackends["Multiple LLM Backends"]
    end
    
    API --> huixiangdou_inference
    API --> huixiangdou_stream
    
    huixiangdou_inference --> SerialPipeline
    huixiangdou_inference --> ParallelPipeline
    huixiangdou_stream --> SerialPipeline
    huixiangdou_stream --> ParallelPipeline
    
    SerialPipeline --> LLMModule
    ParallelPipeline --> LLMModule
    LLMModule --> LLMBackends
```

Sources: [huixiangdou/api_server.py:1-118]()

### 3.2 API Endpoints

The Inference API Server offers two main endpoints:

1. **POST /huixiangdou_inference**: Processes user queries and returns a complete response
2. **POST /huixiangdou_stream**: Processes user queries and returns responses as a stream, enabling real-time updates

Both endpoints accept the `Talk` model, which contains:
- `text`: The user's query text
- `image`: Optional image data (empty string if no image)

Sources: [huixiangdou/api_server.py:15-90]()

### 3.3 Response Formats

Depending on the pipeline type used (Serial or Parallel), the responses have different formats:

**SerialPipeline Response (Non-Streaming)**:
```json
{
  "step": [
    {
      "state": "<state_code>",
      "response": "<response_text>",
      "refs": ["<reference1>", "<reference2>", ...]
    },
    ...
  ],
  "debug": "<debug_info>"
}
```

**ParallelPipeline Response (Non-Streaming)**:
```
<formatted_references><response_text>
```

For streaming responses, the data is sent incrementally as it's generated.

Sources: [huixiangdou/api_server.py:30-90]()

### 3.4 Configuration

The Inference API Server can be configured through command-line arguments:

| Argument | Purpose | Default |
|----------|---------|---------|
| `--work_dir` | Working directory | "workdir" |
| `--config_path` | Configuration file path | "config.ini" |
| `--pipeline` | Pipeline type (chat_with_repo or chat_in_group) | "chat_with_repo" |
| `--port` | Server port | 23333 |

The `chat_with_repo` pipeline uses ParallelPipeline while `chat_in_group` uses SerialPipeline.

Sources: [huixiangdou/api_server.py:92-117]()

## 4. Integration with LLM Services

Both API servers ultimately interact with LLM services for generating responses. The LLM module provides a unified interface to multiple backends:

```mermaid
flowchart LR
    subgraph "API Servers"
        WebAPI["Web API Server"]
        InferenceAPI["Inference API Server"]
    end
    
    subgraph "Pipeline"
        Pipeline["HuixiangDou Pipeline"]
    end
    
    subgraph "LLM Service"
        LLMModule["LLM Module"]
        
        subgraph "Backends"
            kimi["Kimi API"]
            step["Step API"]
            deepseek["DeepSeek API"]
            openai["OpenAI API"]
            zhipuai["ZhipuAI"]
            siliconcloud["SiliconCloud API"]
            local["Local Model"]
        end
    end
    
    WebAPI --> Pipeline
    InferenceAPI --> Pipeline
    Pipeline --> LLMModule
    LLMModule --> Backends
```

The LLM module manages:
- Backend selection
- Rate limiting (RPM and TPM)
- Context truncation for long inputs
- Token counting
- Error handling and retries

Sources: [huixiangdou/service/llm.py:1-327]()

## 5. API Integration Examples

### 5.1 Using the Web API Server for Chat

Client applications typically follow this flow when using the chat API:

```mermaid
sequenceDiagram
    participant Client
    participant AccessAPI as "Access API"
    participant ChatAPI as "Chat API"
    participant Pipeline as "HuixiangDou Pipeline"
    
    Client->>AccessAPI: POST /api/v1/access/login
    AccessAPI-->>Client: Return token via cookie
    
    Client->>ChatAPI: POST /api/v1/chat (with query)
    ChatAPI->>Pipeline: Process query
    Pipeline-->>ChatAPI: Return response
    ChatAPI-->>Client: Return formatted response
```

### 5.2 Using the Inference API Server

Applications that need direct inference can use the Inference API Server:

```mermaid
sequenceDiagram
    participant Client
    participant InferenceAPI as "Inference API"
    participant Pipeline as "HuixiangDou Pipeline"
    
    Client->>InferenceAPI: POST /huixiangdou_inference
    InferenceAPI->>Pipeline: Process query
    Pipeline-->>InferenceAPI: Return response
    InferenceAPI-->>Client: Return formatted response
    
    Client->>InferenceAPI: POST /huixiangdou_stream
    InferenceAPI->>Pipeline: Process query
    loop For each generated chunk
        Pipeline-->>InferenceAPI: Return chunk
        InferenceAPI-->>Client: Stream chunk
    end
```

Sources: [huixiangdou/api_server.py:30-90]()

## 6. Relation to Other System Components

The API Server is part of the Backend Systems in the HuixiangDou architecture, interacting closely with other components:

| Component | Relationship |
|-----------|--------------|
| [Task Processing](#4.2) | API Server initiates tasks that are processed asynchronously by the Task Processing system |
| [QA Library Service](#4.3) | API Server provides endpoints to manage the QA Library |
| [Web Search Integration](#4.4) | API Server can initiate web searches via the dedicated integration |
| [Pipeline System](#2.1) | API Server routes requests to the appropriate pipeline for processing |
| [Knowledge Management](#2.3) | API Server provides access to manage and query the knowledge base |

## 7. Summary

The API Server system in HuixiangDou consists of two complementary servers that provide different interfaces for interacting with the core functionality:

1. The Web API Server provides a comprehensive set of endpoints for managing all aspects of the system, including authentication, knowledge base management, and chat functionality.

2. The Inference API Server provides a streamlined interface specifically for processing queries and generating responses, with support for both complete and streaming responses.

Together, these servers enable various frontend interfaces (Web UI, WeChat, Lark, etc.) to access HuixiangDou's capabilities in a flexible and robust manner.

---

# Page: Task Processing

# Task Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [huixiangdou/gradio_ui.py](huixiangdou/gradio_ui.py)
- [huixiangdou/service/serial_pipeline.py](huixiangdou/service/serial_pipeline.py)
- [web/proxy/logs/work.txt](web/proxy/logs/work.txt)
- [web/proxy/main.py](web/proxy/main.py)
- [web/proxy/test.py](web/proxy/test.py)
- [web/proxy/web_worker.py](web/proxy/web_worker.py)

</details>



The Task Processing system in HuixiangDou provides asynchronous task handling capabilities that decouple frontend user interactions from potentially time-consuming backend operations. This system enables responsive user experiences by allowing tasks to be submitted to a queue for background processing while immediately freeing up the frontend interface. For information about the API server that interfaces with this system, see [API Server](#4.1).

## Overview

The Task Processing system acts as a central communication layer between user interfaces (Web UI, WeChat, Lark) and the core processing components of HuixiangDou. It uses Redis queues to manage task distribution, execution, and response handling.

```mermaid
flowchart TD
    subgraph "Frontend Interfaces"
        WebUI["Web UI"]
        WeChat["WeChat Integration"]
        Lark["Lark Integration"]
        API["API Server"]
    end

    subgraph "Task Processing System"
        TaskQueue["Task Queue"]
        TaskProcessor["Task Processor"]
        ResponseQueue["Response Queue"]
        ChatResponseQueue["Chat Response Queue"]
    end

    subgraph "Core Services"
        FS["Feature Store"]
        Pipeline["Pipeline System"]
        WebSearch["Web Search"]
        LLM["LLM Services"]
    end

    WebUI -->|"Submit Task"| TaskQueue
    WeChat -->|"Submit Task"| TaskQueue
    Lark -->|"Submit Task"| TaskQueue
    API -->|"Submit Task"| TaskQueue
    
    TaskQueue -->|"Pull Tasks"| TaskProcessor
    
    TaskProcessor -->|"Process FS_ADD_DOC"| FS
    TaskProcessor -->|"Process FS_UPDATE_SAMPLE"| FS
    TaskProcessor -->|"Process FS_UPDATE_PIPELINE"| WebSearch
    TaskProcessor -->|"Process CHAT"| Pipeline
    Pipeline --> LLM
    
    TaskProcessor -->|"Task Status Updates"| ResponseQueue
    TaskProcessor -->|"Chat Responses"| ChatResponseQueue
    
    ResponseQueue -->|"Status Notifications"| WebUI
    ResponseQueue -->|"Status Notifications"| WeChat
    ResponseQueue -->|"Status Notifications"| Lark
    ResponseQueue -->|"Status Notifications"| API
    
    ChatResponseQueue -->|"Chat Responses"| WebUI
    ChatResponseQueue -->|"Chat Responses"| WeChat
    ChatResponseQueue -->|"Chat Responses"| Lark
    ChatResponseQueue -->|"Chat Responses"| API
```

Sources: [web/proxy/main.py:1-408](), [web/proxy/test.py:1-201]()

## Task Types

The system supports four primary task types, each dealing with different aspects of the HuixiangDou functionality:

| Task Type | Enum Value | Description | Handler Function |
|-----------|------------|-------------|-----------------|
| `FS_ADD_DOC` | `add_doc` | Add documents to a feature store | `build_feature_store()` |
| `FS_UPDATE_SAMPLE` | `update_sample` | Update positive/negative examples for retrieval tuning | `update_sample()` |
| `FS_UPDATE_PIPELINE` | `update_pipeline` | Update pipeline configuration, especially web search tokens | `update_pipeline()` |
| `CHAT` | `chat` | Process a chat query and generate a response | `chat_with_featue_store()` |

Sources: [web/proxy/test.py:85-90](), [web/proxy/main.py:366-376]()

## Queue System Architecture

The Task Processing system uses Redis queues to manage the asynchronous workflow. Three primary queues are used for different purposes:

```mermaid
flowchart LR
    Frontend["Frontend Systems"]
    
    subgraph "Redis Queues"
        TaskQueue["Task\n(Input Queue)"]
        TaskRespQueue["TaskResponse\n(Status Queue)"]
        ChatRespQueue["ChatResponse\n(Chat Results Queue)"]
    end
    
    TaskProcessor["Task Processor"]
    
    Frontend -->|"1. Submit Tasks"| TaskQueue
    TaskQueue -->|"2. Pull Tasks"| TaskProcessor
    TaskProcessor -->|"3a. Return Task Status"| TaskRespQueue
    TaskProcessor -->|"3b. Return Chat Results"| ChatRespQueue
    TaskRespQueue -->|"4a. Status Updates"| Frontend
    ChatRespQueue -->|"4b. Chat Responses"| Frontend
```

Sources: [web/proxy/main.py:39-52](), [web/proxy/main.py:55-70](), [web/proxy/test.py:30-82](), [web/proxy/test.py:93-95]()

## Task Processing Flow

The task processing workflow consists of several steps, from task submission to response handling:

```mermaid
sequenceDiagram
    participant Frontend as Frontend System
    participant TaskQ as Task Queue
    participant Processor as Task Processor
    participant Service as Core Service
    participant RespQ as Response Queue

    Frontend->>TaskQ: Submit task with payload
    Processor->>TaskQ: Poll for new tasks
    TaskQ->>Processor: Return task if available
    
    alt Task Type: FS_ADD_DOC
        Processor->>Service: build_feature_store()
        Service->>Processor: Return processing result
    else Task Type: FS_UPDATE_SAMPLE
        Processor->>Service: update_sample()
        Service->>Processor: Return processing result
    else Task Type: FS_UPDATE_PIPELINE
        Processor->>Service: update_pipeline()
        Service->>Processor: Return processing result
    else Task Type: CHAT
        Processor->>Service: chat_with_featue_store()
        Service->>Processor: Return chat response
    end
    
    Processor->>RespQ: Send result with status code
    Frontend->>RespQ: Poll for response
    RespQ->>Frontend: Return processing result
```

Sources: [web/proxy/main.py:350-386](), [web/proxy/test.py:98-200]()

## Task Implementation Details

### Task Processor

The central component of the Task Processing system is the `process()` function, which continuously polls the task queue, routes tasks to appropriate handlers, and manages the cache of retrievers.

```mermaid
flowchart TD
    start["Start process()"]
    initialize["Initialize Queue and CacheRetriever"]
    wait["Wait for task from queue"]
    parse["Parse JSON task message"]
    
    subgraph "Task Type Routing"
        checkType{"Check task type"}
        fsAddDoc["Process FS_ADD_DOC\n(build_feature_store)"]
        fsUpdateSample["Process FS_UPDATE_SAMPLE\n(update_sample)"]
        fsUpdatePipeline["Process FS_UPDATE_PIPELINE\n(update_pipeline)"]
        chat["Process CHAT\n(chat_with_featue_store)"]
        unknown["Log unknown task type"]
    end
    
    start --> initialize
    initialize --> wait
    wait --> parse
    parse --> checkType
    
    checkType -->|"FS_ADD_DOC"| fsAddDoc
    checkType -->|"FS_UPDATE_SAMPLE"| fsUpdateSample
    checkType -->|"FS_UPDATE_PIPELINE"| fsUpdatePipeline
    checkType -->|"CHAT"| chat
    checkType -->|"Unknown"| unknown
    
    fsAddDoc --> wait
    fsUpdateSample --> wait
    fsUpdatePipeline --> wait
    chat --> wait
    unknown --> wait
```

Sources: [web/proxy/main.py:350-386]()

### Task Message Structure

Tasks are serialized as JSON objects with a standard structure:

```
{
    "type": "<task_type>",
    "payload": {
        // Task-specific fields...
    }
}
```

Each task type has a specific payload structure:

#### FS_ADD_DOC Payload
```
{
    "name": "STRING",
    "feature_store_id": "STRING",
    "file_abs_base": "STRING",
    "file_list": ["STRING"]
}
```

#### FS_UPDATE_SAMPLE Payload
```
{
    "name": "STRING",
    "feature_store_id": "STRING",
    "positive": ["STRING"],
    "negative": ["STRING"]
}
```

#### FS_UPDATE_PIPELINE Payload
```
{
    "name": "STRING",
    "feature_store_id": "STRING",
    "web_search_token": "STRING"
}
```

#### CHAT Payload
```
{
    "feature_store_id": "STRING",
    "query_id": "STRING",
    "content": "STRING",
    "images": ["STRING"],
    "history": [
        {
            "sender": Integer, // 0 for user, 1 for assistant
            "content": "STRING"
        }
    ]
}
```

Sources: [web/proxy/test.py:98-193](), [web/proxy/main.py:118-127]()

## Task Handler Implementation

### Document Addition Handler

The `build_feature_store()` function processes document addition tasks:

1. Processes file list and determines file types
2. Creates workspace and configuration if needed
3. Initializes the feature store with the specified files
4. Provides feedback on success/failure status for each file
5. Returns a consolidated status update via the callback mechanism

Sources: [web/proxy/main.py:176-255]()

### Sample Update Handler

The `update_sample()` function updates positive and negative example samples:

1. Validates the sample data quality
2. Ensures feature store exists and is properly initialized
3. Updates the retriever's throttle settings based on new examples
4. Returns success/failure status via the callback mechanism

Sources: [web/proxy/main.py:257-314]()

### Pipeline Update Handler

The `update_pipeline()` function updates pipeline configuration:

1. Validates the feature store exists
2. Updates configuration file with new web search token
3. Returns success/failure status via the callback mechanism

Sources: [web/proxy/main.py:317-347]()

### Chat Handler

The `chat_with_featue_store()` function processes chat interactions:

1. Validates feature store exists and is properly initialized
2. Formats chat history into appropriate structure
3. Creates an `OpenXLabWorker` to process the query
4. Calls `generate()` to produce a response 
5. Returns the response with relevant references via the callback mechanism

This function is unique among the handlers as it uses asyncio for asynchronous processing.

Sources: [web/proxy/main.py:116-173](), [web/proxy/web_worker.py:162-308]()

## Response Handling

The system uses two types of response callbacks:

1. `callback_task_state()` - For task status updates (FS_ADD_DOC, FS_UPDATE_SAMPLE, FS_UPDATE_PIPELINE)
   - Returns feature store ID, status code, task type, state description, and file-specific status details

2. `callback_chat_state()` - For chat responses (CHAT)
   - Returns feature store ID, query ID, response code, state description, response text, and references

These callbacks send JSON-serialized responses to the appropriate Redis queue.

Sources: [web/proxy/main.py:34-70]()

## Scalability and Concurrency

The task processing system supports both single-process and multi-process modes to handle various load scenarios:

- Single-process mode: Default operation with a single task processor
- Multi-process mode: Supports parallel task processing with multiple worker processes (currently commented out in the code)

The scaling approach allows for horizontal scaling by running multiple task processor instances that all pull from the same Redis queue.

Sources: [web/proxy/main.py:387-407]()

## Integration with Frontend Systems

The task processing system integrates with frontend interfaces through Redis queues. Frontend code can:

1. Create a task by serializing it to JSON and placing it in the Task queue
2. Poll for responses from the TaskResponse or ChatResponse queues
3. Process responses to update UI state or display results to users

The integration provides a clean separation between frontend and backend processing, enabling responsive user interfaces.

Sources: [huixiangdou/gradio_ui.py:99-158]()

## Error Handling

Errors are communicated back to the frontend using error codes defined in the `ErrorCode` enum, allowing for consistent error reporting and handling across the system. Common error scenarios include:

- Invalid or missing parameters
- Feature store not properly initialized
- Processing failures for specific files
- LLM service errors

Sources: [web/proxy/main.py:143-146](), [web/proxy/main.py:164-169](), [web/proxy/main.py:242-254]()

## Summary

The Task Processing system in HuixiangDou provides robust asynchronous task handling through Redis queues, enabling responsive frontend interfaces while efficiently processing potentially time-consuming backend operations. The system supports document management, retrieval tuning, pipeline configuration, and chat interaction tasks, making it a central component for overall system operation.

---

# Page: QA Library Service

# QA Library Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/api/qalib.py](web/api/qalib.py)
- [web/constant/biz_constant.py](web/constant/biz_constant.py)
- [web/model/qalib.py](web/model/qalib.py)
- [web/scheduler/huixiangdou_task.py](web/scheduler/huixiangdou_task.py)
- [web/service/qalib.py](web/service/qalib.py)

</details>



The QA Library Service is a backend component in HuixiangDou that manages knowledge bases used by the question-answering system. It handles the creation, configuration, and maintenance of QA libraries, including document management, training samples, and integration with external services like Lark/Feishu and WeChat.

This page details the implementation and functionality of the QA Library Service. For information about the retrieval and knowledge management, see [Knowledge Management](#2.3).

## Architecture and Component Overview

The QA Library Service consists of two main components:

1. **QaLibService**: Handles operations like document management, sample management, and integration with external services
2. **QaLibCache**: Manages the persistence of QA library information in Redis

```mermaid
graph TB
    QALibAPI["QA Library API"] --> QALibService["QaLibService"]
    
    subgraph "QA Library Service Components"
        QALibService --> InfoManagement["Library Info Management"]
        QALibService --> DocManagement["Document Management"]
        QALibService --> SampleManagement["Sample Management"]
        QALibService --> IntegrationManagement["Integration Management"]
    end
    
    InfoManagement --> QALibCache["QaLibCache"]
    DocManagement --> DocumentOperations["Document Operations"]
    SampleManagement --> SampleOperations["Sample Operations"]
    IntegrationManagement --> LarkIntegration["Lark Integration"]
    IntegrationManagement --> WebSearchIntegration["Web Search Integration"]
    
    DocumentOperations --> FileSystemStorage["File System Storage"]
    DocumentOperations --> TaskQueue[("RDS_KEY_HXD_TASK Queue")]
    SampleOperations --> TaskQueue
    IntegrationManagement --> TaskQueue
    
    QALibCache <--> RedisCache[("Redis Cache")]
    TaskQueue --> TaskProcessor["Task Processor"]
    
    TaskProcessor --> FeatureStore["Feature Store"]
```

Sources: [web/service/qalib.py:74-257](), [web/model/qalib.py:1-74]()

## System Integration

The QA Library Service interacts with multiple components in the HuixiangDou system:

```mermaid
graph TB
    User --> FrontendSystems
    
    subgraph "Frontend Systems"
        WebUI["Web UI"]
        LarkInt["Lark Integration"]
        WeChatInt["WeChat Integration"]
    end
    
    FrontendSystems --> APIServer["API Server"]
    
    APIServer --> QALibAPI["QA Library API"]
    
    subgraph "QA Library Service"
        QALibAPI --> QALibService["QaLibService"]
        QALibService --> QALibCache["QaLibCache"]
        QALibCache <--> RedisCache[("RDS_KEY_QALIB_INFO, RDS_KEY_SAMPLE_INFO")]
    end
    
    QALibService --> TaskQueue[("RDS_KEY_HXD_TASK Queue")]
    
    TaskQueue --> TaskProcessor["HuixiangDouTask"]
    TaskProcessor --> FeatureStore["Feature Store"]
    
    TaskProcessor --> ResponseQueue[("RDS_KEY_HXD_TASK_RESPONSE Queue")]
    ResponseQueue --> TaskScheduler["Task Scheduler"]
    TaskScheduler --> QALibCache
    
    FeatureStore <--> Pipeline["Pipeline System"]
```

Sources: [web/service/qalib.py:1-73](), [web/scheduler/huixiangdou_task.py:20-79]()

## QA Library Models

The QA Library Service uses the following data models:

### QalibInfo

The core model representing a QA library configuration:

```mermaid
classDiagram
    class QalibInfo {
        featureStoreId: string
        name: string
        docs: List[string]
        docBase: string
        status: int
        status_desc: string
        suffix: string
        lark: Lark
        wechat: Wechat
        webSearch: WebSearch
        filesState: List[FilesState]
    }
    
    class Lark {
        appId: string
        appSecret: string
        encryptKey: string
        verificationToken: string
        eventUrl: string
    }
    
    class Wechat {
        onMessageUrl: string
    }
    
    class WebSearch {
        token: string
    }
    
    class FilesState {
        file: string
        status: boolean
        desc: string
    }
    
    QalibInfo --> Lark
    QalibInfo --> Wechat
    QalibInfo --> WebSearch
    QalibInfo --> FilesState
```

### QalibSample

Model for storing positive and negative examples for training:

```mermaid
classDiagram
    class QalibSample {
        name: string
        featureStoreId: string
        positives: List
        negatives: List
        confirmed: boolean
    }
```

Sources: [web/model/qalib.py:1-74]()

## Service Implementation

### Document Management

The QA Library Service provides functionality for adding and deleting documents:

```mermaid
sequenceDiagram
    participant Client
    participant QALibAPI as "QA Library API"
    participant QALibService as "QaLibService"
    participant FileSystem
    participant QALibCache
    participant Redis
    participant TaskQueue
    participant FeatureStore

    Client->>QALibAPI: POST /v1/addDocs
    QALibAPI->>QALibService: add_docs(files)
    QALibService->>FileSystem: Store files in docBase
    QALibService->>QALibCache: update_qalib_docs()
    QALibCache->>Redis: Update QalibInfo in RDS_KEY_QALIB_INFO
    QALibService->>TaskQueue: Create ADD_DOC task
    TaskQueue->>FeatureStore: Process documents
    FeatureStore-->>TaskQueue: Response
    TaskQueue-->>Redis: Store in RDS_KEY_HXD_TASK_RESPONSE
    
    Client->>QALibAPI: POST /v1/deleteDocs
    QALibAPI->>QALibService: delete_docs(filenames)
    QALibService->>FileSystem: Delete files
    QALibService->>QALibCache: rewrite_qalib_docs()
    QALibCache->>Redis: Update QalibInfo in RDS_KEY_QALIB_INFO
    QALibService->>TaskQueue: Create ADD_DOC task with remaining files
    TaskQueue->>FeatureStore: Reindex documents
```

Key implementation details:
- Documents are stored in a filesystem directory managed by `get_store_dir()`
- Document information is tracked in the QA library's Redis entry
- Document processing is handled asynchronously through the task queue

Sources: [web/service/qalib.py:93-189](), [web/api/qalib.py:19-50]()

### Sample Management

The service manages positive and negative examples for training:

```mermaid
sequenceDiagram
    participant Client
    participant QALibAPI as "QA Library API"
    participant QALibService as "QaLibService"
    participant QALibCache
    participant Redis
    participant TaskQueue
    participant FeatureStore

    Client->>QALibAPI: POST /v1/getSampleInfo
    QALibAPI->>QALibService: get_sample_info()
    QALibService->>QALibCache: get_sample_info()
    QALibCache->>Redis: Get from RDS_KEY_SAMPLE_INFO
    Redis-->>QALibCache: QalibSample data
    QALibCache-->>QALibService: QalibSample
    QALibService-->>Client: Response with sample info

    Client->>QALibAPI: POST /v1/updateSampleInfo
    QALibAPI->>QALibService: update_sample_info(data)
    QALibService->>QALibCache: set_sample_info()
    QALibCache->>Redis: Store in RDS_KEY_SAMPLE_INFO
    QALibService->>TaskQueue: Create UPDATE_SAMPLE task
    TaskQueue->>FeatureStore: Update samples in feature store
    FeatureStore-->>TaskQueue: Response
    TaskQueue-->>Redis: Store in RDS_KEY_HXD_TASK_RESPONSE
```

Key implementation details:
- Sample information is stored in Redis under `RDS_KEY_SAMPLE_INFO`
- Sample processing is handled asynchronously through the task queue

Sources: [web/service/qalib.py:191-217](), [web/api/qalib.py:27-42]()

### External Service Integration

The QA Library Service supports integration with Lark and web search:

```mermaid
sequenceDiagram
    participant QALibService as "QaLibService"
    participant QALibCache
    participant Redis
    participant TaskQueue
    participant Pipeline

    QALibService->>QALibCache: get_qalib_info()
    QALibCache->>Redis: Get from RDS_KEY_QALIB_INFO
    Redis-->>QALibCache: QalibInfo
    
    alt Lark Integration
        QALibService->>QALibService: Update Lark credentials
        QALibService->>QALibCache: set_qalib_info() and set_lark_info()
        QALibCache->>Redis: Update in RDS_KEY_QALIB_INFO and RDS_KEY_LARK_CONFIG
    else Web Search Integration
        QALibService->>QALibService: Update WebSearch token
        QALibService->>TaskQueue: Create UPDATE_PIPELINE task
        TaskQueue->>Pipeline: Update pipeline configuration
        QALibService->>QALibCache: set_qalib_info()
        QALibCache->>Redis: Update in RDS_KEY_QALIB_INFO
    end
```

Sources: [web/service/qalib.py:219-256]()

## Redis Cache Management

The `QaLibCache` class manages persistence in Redis:

| Method | Description | Redis Key |
|--------|-------------|-----------|
| `get_qalib_info()` | Retrieve QA library information | `RDS_KEY_QALIB_INFO` |
| `set_qalib_info()` | Store QA library information | `RDS_KEY_QALIB_INFO` |
| `init_qalib_info()` | Initialize a new QA library | `RDS_KEY_QALIB_INFO` |
| `del_qalib_info()` | Delete a QA library | `RDS_KEY_QALIB_INFO` |
| `update_qalib_docs()` | Add documents to a QA library | `RDS_KEY_QALIB_INFO` |
| `rewrite_qalib_docs()` | Replace documents in a QA library | `RDS_KEY_QALIB_INFO` |
| `get_sample_info()` | Retrieve sample information | `RDS_KEY_SAMPLE_INFO` |
| `set_sample_info()` | Store sample information | `RDS_KEY_SAMPLE_INFO` |
| `set_suffix_to_qalib()` | Map a suffix to a QA library | `RDS_KEY_SUFFIX_TO_QALIB` |
| `get_qalib_feature_store_id_by_suffix()` | Look up QA library by suffix | `RDS_KEY_SUFFIX_TO_QALIB` |
| `get_lark_info_by_app_id()` | Look up Lark integration by app ID | `RDS_KEY_LARK_CONFIG` |
| `set_lark_info()` | Store Lark integration information | `RDS_KEY_LARK_CONFIG` |

Sources: [web/service/qalib.py:259-421](), [web/constant/biz_constant.py:8-26]()

## API Endpoints

The QA Library Service exposes these API endpoints:

| Endpoint | Method | Description | Handler |
|----------|--------|-------------|---------|
| `/v1/getInfo` | POST | Get QA library information | `QaLibService.info()` |
| `/v1/addDocs` | POST | Add documents to a QA library | `QaLibService.add_docs()` |
| `/v1/deleteDocs` | POST | Delete documents from a QA library | `QaLibService.delete_docs()` |
| `/v1/getSampleInfo` | POST | Get sample information | `QaLibService.get_sample_info()` |
| `/v1/updateSampleInfo` | POST | Update sample information | `QaLibService.update_sample_info()` |

All endpoints require authentication via `check_hxd_token` middleware, which retrieves the QA library information from the user's token.

Sources: [web/api/qalib.py:1-50]()

## Task Processing

The QA Library Service uses asynchronous tasks for operations that may take time:

```mermaid
flowchart TB
    TaskCreation["Task Creation"] --> TaskQueue[("RDS_KEY_HXD_TASK")]
    TaskQueue --> FeatureStore["Feature Store Processing"]
    FeatureStore --> ResponseQueue[("RDS_KEY_HXD_TASK_RESPONSE")]
    
    Scheduler["Scheduler\nsync_hxd_task_response()"] --> ResponseQueue
    
    ResponseQueue --> TaskHandler{"Task Type?"}
    
    TaskHandler -->|"ADD_DOC"| HandleAddDoc["handle_task_add_doc_response()"]
    TaskHandler -->|"UPDATE_SAMPLE"| HandleUpdateSample["handle_task_update_sample_response()"]
    TaskHandler -->|"UPDATE_PIPELINE"| HandleUpdatePipeline["handle_task_update_pipeline_response()"]
    
    HandleAddDoc --> UpdateQALibInfo["Update QA Library Status\nRDS_KEY_QALIB_INFO"]
    HandleUpdateSample --> UpdateSampleInfo["Update Sample Confirmation\nRDS_KEY_SAMPLE_INFO"]
    HandleUpdatePipeline --> UpdatePipelineInfo["Update Pipeline Status\nRDS_KEY_PIPELINE"]
```

The scheduler periodically checks for task responses in the Redis queue and processes them according to their type:
- `ADD_DOC`: Updates the QA library status based on document processing results
- `UPDATE_SAMPLE`: Updates the sample confirmation status
- `UPDATE_PIPELINE`: Updates the pipeline configuration status

Sources: [web/scheduler/huixiangdou_task.py:20-105]()

## Error Handling

The QA Library Service defines several error codes for handling error conditions:

| Error Code | Description |
|------------|-------------|
| `ERR_QALIB_INFO_NOT_FOUND` | QA library information not found |
| `ERR_QALIB_ADD_DOCS_ONCE_MAX` | Maximum size for document upload exceeded |
| `ERR_INFO_UPDATE_FAILED` | Failed to update QA library information |

Sources: [web/constant/biz_constant.py:34-50]()

---

# Page: Web Search Integration

# Web Search Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [huixiangdou/service/__init__.py](huixiangdou/service/__init__.py)
- [huixiangdou/service/helper.py](huixiangdou/service/helper.py)
- [huixiangdou/service/llm_client.py](huixiangdou/service/llm_client.py)
- [huixiangdou/service/web_search.py](huixiangdou/service/web_search.py)

</details>



This document provides an in-depth explanation of the web search integration in HuixiangDou. It covers how the system leverages internet search capabilities to augment its knowledge base and provide more comprehensive responses to user queries. This component is a critical part of the retrieval layer, allowing the system to find relevant information from the web when local knowledge sources are insufficient.

For information about the overall retrieval system, see [Knowledge Management](#2.3).

## 1. Web Search Architecture

Web search integration is implemented as a standalone component that can be called by the pipeline system when additional information is needed from the internet. The `WebSearch` class serves as the primary interface for performing web searches, processing results, and returning structured content.

### Web Search in the System Architecture

```mermaid
graph TB
    UserQuery["User Query"] -->|"process()"| PipelineSystem["SerialPipeline or ParallelPipeline"]
    PipelineSystem -->|"WebSearch Retrieval"| WebSearchClass["WebSearch Class (web_search.py)"]
    WebSearchClass -->|"get() Method"| InternetSearch["Internet Search"]
    InternetSearch -->|"Search Results"| WebSearchClass
    WebSearchClass -->|"Return Article Objects"| PipelineSystem
    PipelineSystem -->|"Final Response"| UserResponse["User Response"]
```

Sources: [huixiangdou/service/web_search.py:68-320](), [huixiangdou/service/__init__.py:11]()

## 2. Core Components

### 2.1 WebSearch Class

The `WebSearch` class is the central component of the web search integration, responsible for:

1. Configuring search parameters
2. Performing searches using different engines
3. Retrieving and processing web content
4. Returning structured results as `Article` objects

```python
class WebSearch:
    def __init__(self, config_path: str, retry: int = 1, language:str='zh') -> None:
        # Initialize with config path, retry count, and language preference
        
    def get(self, query: str, max_article=1):
        # Main method for performing web searches
        
    def google(self, query: str, max_article: int):
        # Use Google Serper API for searches
        
    def ddgs(self, query: str, max_article: int):
        # Use DuckDuckGo for searches
        
    def fetch_url(self, query: str, target_link: str, brief: str = ''):
        # Extract content from a URL
        
    def save_search_result(self, query: str, articles: list):
        # Save search results to disk
        
    def logging_search_query(self, query: str):
        # Log search queries for analytics
```

Sources: [huixiangdou/service/web_search.py:68-320]()

### 2.2 Article Class

The `Article` class represents content retrieved from the web:

```python
class Article:
    def __init__(self, content: str = '', source='', brief=''):
        self.content = content  # The full text content
        self.source = source    # Source URL
        self.brief = brief      # Brief summary/snippet
```

This class provides methods for handling the retrieved content, including string representation, length calculation, and content trimming.

Sources: [huixiangdou/service/web_search.py:48-67]()

## 3. Implementation Details

### 3.1 Web Search Process Flow

```mermaid
graph TD
    ConfigFile["config.ini"] -->|"Load"| WebSearchInit["WebSearch.__init__() (web_search.py)"]
    WebSearchInit -->|"Configure"| WebSearchObj["WebSearch Object"]
    
    UserQuery["User Query"] -->|"Input to"| GetMethod["WebSearch.get() (web_search.py:293-320)"]
    
    GetMethod -->|"Engine selection"| EngineChoice{"engine config parameter"}
    EngineChoice -->|"if 'ddgs'"| DDGSMethod["WebSearch.ddgs() (web_search.py:160-181)"]
    EngineChoice -->|"if 'serper'"| GoogleMethod["WebSearch.google() (web_search.py:183-250)"]
    
    DDGSMethod -->|"URLs"| FetchURLMethod["WebSearch.fetch_url() (web_search.py:101-158)"]
    GoogleMethod -->|"URLs"| FetchURLMethod
    
    FetchURLMethod -->|"HTML Content"| ProcessContent["Process using readability (web_search.py:134-146)"]
    ProcessContent -->|"Creates"| ArticleObjects["Article Objects (web_search.py:48-67)"]
    
    ArticleObjects -->|"Return"| PipelineSystem["Pipeline System"]
```

Sources: [huixiangdou/service/web_search.py:293-320](), [huixiangdou/service/web_search.py:160-250]()

### 3.2 Search Engines Support

The `WebSearch` class supports two search engines:

1. **Google (via Serper API)**: Uses the Serper.dev API to perform Google searches
   - Configured with an API key in the configuration file
   - Implements domain filtering and priority ordering
   - Handles search result filtering and URL extraction

2. **DuckDuckGo Search**: Uses the `duckduckgo_search` library for searches
   - Does not require an API key
   - Useful as a fallback option
   - Implements similar domain filtering

The search engine is selected based on the `engine` configuration parameter in the config file.

Sources: [huixiangdou/service/web_search.py:160-250]()

### 3.3 Content Extraction

The content extraction process involves:

1. Fetching the HTML content of a URL
2. Using the `readability` library to extract the main content
3. Cleaning up the text (removing extra whitespace, etc.)
4. Creating an `Article` object with the processed content

For PDF and DOCX files, the system downloads the file and uses a separate file operation to extract the text content.

Sources: [huixiangdou/service/web_search.py:101-158]()

## 4. Configuration

The web search functionality is configured through the `config.ini` file with the following parameters:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `engine` | The search engine to use ("serper" or "ddgs") | `serper` |
| `serper_x_api_key` | API key for Google Serper | `your-api-key` |
| `save_dir` | Directory to save search results | `./web_search_results` |
| `domain_partial_order` | Preferred domains for search results (ordered by priority) | `["github.com", "stackoverflow.com"]` |

Here's an example configuration section:

```ini
[web_search]
engine = "serper"
serper_x_api_key = "your-api-key-here"
save_dir = "./web_search_results"
domain_partial_order = ["github.com", "stackoverflow.com", "docs.python.org"]
```

Sources: [huixiangdou/service/web_search.py:82-90]()

## 5. Error Handling

The web search integration includes robust error handling:

1. **Network Errors**: Handles connection issues when fetching URLs
2. **API Limitations**: Deals with API rate limits and quota issues
3. **Content Extraction Failures**: Handles cases where content cannot be extracted
4. **Invalid Content**: Filters out low-quality or irrelevant content

The system defines a specific error code for web search failures: `WEB_SEARCH_FAIL = 15, 'Web search fail, please check network, TOKEN and quota'`.

Sources: [huixiangdou/service/helper.py:53](), [huixiangdou/service/web_search.py:156-158](), [huixiangdou/service/web_search.py:318-319]()

## 6. Integration with Pipeline System

The web search functionality integrates with the pipeline system as part of the retrieval layer. When a user query requires information not available in the local knowledge base, the pipeline can trigger a web search to find relevant information.

The web search results are returned as a list of `Article` objects, which are then processed by the pipeline's response generation components to create a coherent answer.

The implementation allows for both:
- Sequential search in a `SerialPipeline` where web search may be used as a fallback
- Parallel search in a `ParallelPipeline` where web search runs concurrently with other retrievers

Sources: [huixiangdou/service/__init__.py:11-13]()

## 7. Performance Considerations

The web search implementation includes several optimizations:

1. **Caching**: Search results are saved to disk to avoid redundant searches
2. **Query Logging**: Queries are logged for analysis and improvement
3. **Domain Prioritization**: Preferred domains are prioritized in search results
4. **Content Filtering**: Low-quality content is filtered out before processing
5. **Retry Mechanism**: Failed requests can be retried with configurable retry counts

Sources: [huixiangdou/service/web_search.py:252-276](), [huixiangdou/service/web_search.py:278-292]()

## 8. Usage Example

To use the web search functionality in your code:

```python
from huixiangdou.service import WebSearch

# Initialize the web search with configuration
web_search = WebSearch(config_path="config.ini")

# Perform a search
articles, error = web_search.get(query="Python asyncio tutorial", max_article=3)

# Process the results
if error is None:
    for article in articles:
        print(f"Source: {article.source}")
        print(f"Content: {article.content[:200]}...")
        print("---")
else:
    print(f"Error: {error}")
```

Sources: [huixiangdou/service/web_search.py:293-320]()

## Summary

The web search integration in HuixiangDou provides a powerful capability to augment the system's knowledge with up-to-date information from the internet. By supporting multiple search engines and implementing robust content extraction, the system can retrieve relevant information to enhance its responses to user queries.

The implementation is designed to be configurable, resilient, and performant, making it a valuable component in the overall knowledge retrieval architecture of HuixiangDou.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [huixiangdou/service/llm_server_hybrid.py](huixiangdou/service/llm_server_hybrid.py)
- [requirements.txt](requirements.txt)
- [tests/test_kimi.py](tests/test_kimi.py)
- [tests/test_pyppeteer.py](tests/test_pyppeteer.py)

</details>



This guide provides comprehensive technical information for developers working with HuixiangDou. It covers environment setup, system architecture, component development, and best practices for extending the system.

For configuration details, see [Configuration](#5.1). For testing methodologies, see [Testing and Evaluation](#5.2).

## Development Environment Setup

Before starting development with HuixiangDou, you need to set up your environment properly.

### Prerequisites

- Python 3.10 (recommended) or 3.8+
- CUDA-compatible GPU (for GPU acceleration)
- Git

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/InternLM/HuixiangDou.git
   cd HuixiangDou
   ```

2. Install system dependencies for document parsing:
   ```bash
   apt update
   apt install python-dev libxml2-dev libxslt1-dev antiword unrtf poppler-utils \
       pstotext tesseract-ocr flac ffmpeg lame libmad0 libsox-fmt-mp3 sox \
       libjpeg-dev swig libpulse-dev
   ```

3. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Login to Hugging Face (for model downloads):
   ```bash
   huggingface-cli login
   ```

Sources: [README.md:180-197](), [requirements.txt:1-41]()

## System Architecture for Developers

The following diagram illustrates the key components developers interact with most frequently:

```mermaid
graph TB
    subgraph "Development Components"
        Config["Configuration Files\nconfig.ini/config-cpu.ini"]
        FeatureStore["FeatureStore\nknowledge indexing & retrieval"]
        Pipeline["Pipeline System\nquery processing workflow"]
        LLMService["LLM Service Integration\nHybridLLMServer"]
        Interfaces["Frontend Interfaces\nAPI/Gradio/Web"]
    end

    Developer(["Developer"]) --> Config
    Developer --> FeatureStore
    Developer --> Pipeline
    Developer --> LLMService
    Developer --> Interfaces

    Config --> FeatureStore
    Config --> Pipeline
    Config --> LLMService
    Config --> Interfaces

    FeatureStore --> Pipeline
    LLMService --> Pipeline
    Pipeline --> Interfaces
```

Sources: [README.md:40-48](), [huixiangdou/service/llm_server_hybrid.py:158-166]()

### Core Development Components

HuixiangDou follows a modular architecture. The main components developers work with include:

1. **Feature Store** - Handles document ingestion, splitting, embedding, and indexing
2. **Pipeline System** - Processes queries through preprocessing, rejection, retrieval, and response generation
3. **LLM Service** - Provides unified interface to both local and remote LLM models
4. **Frontend Interfaces** - Web UI, API server, and integrations with messaging platforms

```mermaid
flowchart TD
    subgraph "Developer Workflow"
        direction LR
        UpdateDocs["Update Documents\nin repodir/"]
        BuildIndex["Build Feature Store\nfeature_store module"]
        ConfigureLLM["Configure LLM\nconfig.ini"]
        Test["Test Pipeline\nmain module"]
        Deploy["Deploy Interface\napi_server/gradio_ui"]
    end

    UpdateDocs --> BuildIndex
    BuildIndex --> ConfigureLLM
    ConfigureLLM --> Test
    Test --> Deploy

    subgraph "Code Components"
        direction TB
        FS["huixiangdou.service.feature_store"]
        LL["huixiangdou.service.llm_server_hybrid"]
        PP["huixiangdou.service.parallel_pipeline"]
        AS["huixiangdou.api_server"]
        GU["huixiangdou.gradio_ui"]
    end

    BuildIndex -.-> FS
    ConfigureLLM -.-> LL
    Test -.-> PP
    Deploy -.-> AS
    Deploy -.-> GU
```

Sources: [README.md:205-214](), [README.md:252-264]()

## Developing with Core Components

### LLM Integration Development

HuixiangDou uses a hybrid approach to LLM integration through the `HybridLLMServer` class, which supports both local and remote LLM models. This allows developers to use different backends based on requirements.

#### Adding a New LLM Provider

To add support for a new LLM provider, follow these steps:

1. Add the provider to the `backend2model` dictionary in `HybridLLMServer.__init__`
2. Create a new call method (e.g., `call_new_provider`) following the pattern of existing methods
3. Add the provider to the `map_fn` dictionary in `chat_stream`
4. If needed, add a base URL to the `map_base_url` dictionary

```mermaid
classDiagram
    class HybridLLMServer {
        +__init__(llm_config, device, retry)
        +chat_stream(prompt, history, backend)
        +chat(prompt, history, backend)
        -call_kimi(prompt, history, remote_api_key, model)
        -call_step(prompt, history, remote_api_key, model)
        -call_openai(prompt, history, remote_api_key, model, base_url, system)
    }

    class InferenceWrapper {
        +__init__(model_path)
        +chat_stream(prompt, history)
        +chat(prompt, history)
    }

    HybridLLMServer --> InferenceWrapper: uses for local LLM
```

Sources: [huixiangdou/service/llm_server_hybrid.py:158-482]()

### Knowledge Base Development

The Feature Store is responsible for processing documents and building indexes for retrieval. To develop with this component:

1. Place documents in the `repodir/` directory
2. Update positive examples in `resource/good_questions.json`
3. Update negative examples in `resource/bad_questions.json`
4. Run `python -m huixiangdou.service.feature_store` to build the index

The system supports multiple retrieval methods:
- Dense retrieval for documents (using FAISS)
- Sparse retrieval for code (using BM25)
- Knowledge graph retrieval 
- Image and text retrieval (with suitable configuration)

Sources: [README.md:205-214](), [README.md:97-143]()

### Pipeline Development

HuixiangDou provides two main pipeline implementations:

1. `chat_in_group` - Optimized for group chat scenarios with rejection filtering
2. `chat_with_repo` - Optimized for real-time streaming chat

To extend or modify pipeline behavior, you'll typically work with:

```mermaid
flowchart TD
    subgraph "Pipeline Development"
        PreProcess["Preprocessing\nIntent & Topic Extraction"]
        Rejection["Rejection Filter\nThreshold-based"]
        Retrieval["Retrieval System\nDense, Sparse, KG"]
        Reranker["Reranker\nRefine Results"]
        ResponseGen["Response Generation\nLLM Prompting"]
    end

    UserQuery["User Query"] --> PreProcess
    PreProcess --> Rejection
    Rejection -->|Accept| Retrieval
    Rejection -->|Reject| RejectResponse["Rejection Response"]
    Retrieval --> Reranker
    Reranker --> ResponseGen
    ResponseGen --> FinalResponse["Final Response"]
```

Sources: [README.md:43-46]()

## Frontend Integration Development

### API Server Development

HuixiangDou provides an API server at port 23333 that you can extend or integrate with:

1. **Stream API** - `/huixiangdou_stream` for asynchronous streaming responses
2. **Sync API** - `/huixiangdou_inference` for synchronous responses

Example for testing the API:
```bash
# Test streaming API
curl -X POST http://127.0.0.1:23333/huixiangdou_stream -H "Content-Type: application/json" -d '{"text": "query text", "image": ""}'

# Test sync API  
curl -X POST http://127.0.0.1:23333/huixiangdou_inference -H "Content-Type: application/json" -d '{"text": "query text", "image": ""}'
```

Sources: [README.md:274-282]()

### Web UI Development

For developing with the web user interface:

1. The project provides a simple Gradio UI:
   ```bash
   python -m huixiangdou.gradio_ui
   ```

2. For more advanced web interface development, the project includes TypeScript frontend and Python backend code in the `web/` directory:
   - Multi-tenant management
   - Zero-programming access to Feishu and WeChat
   - Kubernetes-compatible architecture

Sources: [README.md:266-270](), [README.md:295-303]()

## Testing and Debugging

### Local Testing

Use the following commands to test different components:

```bash
# Test basic functionality
python -m huixiangdou.main

# Test with specific configuration
python -m huixiangdou.main --config_path config-cpu.ini

# Test Gradio UI
python -m huixiangdou.gradio_ui

# Test LLM server directly
python -m huixiangdou.service.llm_server_hybrid --unittest
```

### Common Debug Points

- LLM integration issues: Check API keys, model names, and network connectivity
- Document retrieval problems: Verify document indexing and embedding model configuration
- Performance bottlenecks: Monitor memory usage, especially with large documents or complex queries

Sources: [huixiangdou/service/llm_server_hybrid.py:585-602](), [README.md:252-264](), [tests/test_kimi.py:1-48]()

## Deployment Workflows

### Local Development to Production

```mermaid
flowchart LR
    subgraph "Development Environment"
        Dev["Local Development\nPython Modules"]
        Test["Testing\nGradio UI"]
    end

    subgraph "Production Environment"
        API["API Server\nREST API"]
        Integration["Platform Integration\nWeChat/Feishu"]
        WebUI["Web UI\nFrontend+Backend"]
    end

    Dev --> Test
    Test --> API
    API --> Integration
    API --> WebUI
```

### Docker Deployment

For CPU-only deployment with Docker:

```bash
# Start container
docker run -v /path/to/huixiangdou:/huixiangdou -p 7860:7860 -p 23333:23333 -it continuumio/miniconda3 /bin/bash

# Install dependencies and build knowledge base
cd /huixiangdou
apt update
apt install python-dev libxml2-dev libxslt1-dev antiword unrtf poppler-utils pstotext tesseract-ocr flac ffmpeg lame libmad0 libsox-fmt-mp3 sox libjpeg-dev swig libpulse-dev
python3 -m pip install -r requirements-cpu.txt
python3 -m huixiangdou.service.feature_store --config_path config-cpu.ini

# Run server
python3 -m huixiangdou.api_server --config_path config-cpu.ini
```

Sources: [README.md:317-332]()

## Advanced Development Topics

### Extending the System for Multimodal Capabilities

For image and text retrieval (requires ~10GB GPU memory):

1. Download necessary models:
   - `bge-m3` and `Visualized_m3.pth`
   - Place in appropriate directories

2. Update configuration in `config-multimodal.ini`:
   ```ini
   embedding_model_path = "BAAI/bge-m3"
   reranker_model_path = "BAAI/bge-reranker-v2-minicpm-layerwise"
   ```

3. Install additional dependencies:
   ```bash
   pip install -r requirements/multimodal.txt
   ```

Sources: [README.md:335-355]()

### LLM Streaming Implementation

The LLM server supports streaming responses for both local and remote models. For local models, it uses the model's native streaming capabilities. For remote models, it connects to their APIs and forwards the streaming responses.

This is implemented in the `chat_stream` method of `HybridLLMServer` and exposed through the `stream` endpoint in the API server.

Sources: [huixiangdou/service/llm_server_hybrid.py:349-450](), [huixiangdou/service/llm_server_hybrid.py:540-551]()

## Troubleshooting Common Development Issues

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Local LLM out of memory | Insufficient GPU memory | Use smaller models, enable quantization, or switch to remote LLM |
| Remote API errors | Incorrect API key or rate limiting | Check API key, implement retries with exponential backoff |
| Knowledge retrieval not working | Index not built properly | Rebuild the index with `feature_store` module |
| Rejection threshold too strict | Inappropriate threshold values | Update positive/negative examples and rebuild, or manually adjust `reject_throttle` |

Sources: [README.md:373-381]()

## Best Practices

1. **Document Management**:
   - Keep documents in `repodir/` focused on the domain knowledge
   - Remove irrelevant content to avoid confusing the model

2. **LLM Integration**:
   - Use the most appropriate backend for your use case
   - Implement proper error handling with retries

3. **Performance Optimization**:
   - Use streaming responses for better user experience
   - Consider chunking large documents appropriately

4. **Testing**:
   - Test with both in-domain and out-of-domain queries
   - Periodically update the positive and negative examples

Sources: [README.md:373-381](), [README.md:74-82]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [config-cpu.ini](config-cpu.ini)
- [huixiangdou/service/llm_server_hybrid.py](huixiangdou/service/llm_server_hybrid.py)
- [requirements.txt](requirements.txt)
- [unittest/service/test_llm_server_remote.py](unittest/service/test_llm_server_remote.py)

</details>



This page documents the configuration options available in HuixiangDou, describing the various settings that control the system's behavior. HuixiangDou uses TOML-formatted `.ini` files for configuration, with different preset configurations available for various hardware environments and use cases.

## Configuration File Overview

HuixiangDou uses a configuration file system with several preset configurations:

- `config-cpu.ini` - For CPU-only deployments without GPU
- `config.ini` - Standard edition requiring minimal GPU memory (2GB)
- `config-multimodal.ini` - For deployments with image and text retrieval (10GB GPU memory)
- `config-advanced.ini` - Advanced configuration for optimization

Configuration files are loaded using the `pytoml` library and are typically passed to programs using the `--config_path` command line argument.

```mermaid
graph TD
    subgraph "Configuration Files"
        ConfigCPU["config-cpu.ini"]
        ConfigStd["config.ini"]
        ConfigMulti["config-multimodal.ini"]
        ConfigAdv["config-advanced.ini"]
    end

    subgraph "Hardware Requirements"
        CPU["CPU-only"]
        GPU2G["GPU 2GB"]
        GPU10G["GPU 10GB"]
    end

    subgraph "Features"
        TextRetrieval["Text Retrieval"]
        ImageTextRetrieval["Image & Text Retrieval"]
        CodeRetrieval["Code Retrieval"]
        WebSearch["Web Search"]
    end

    ConfigCPU --> CPU
    ConfigStd --> GPU2G
    ConfigMulti --> GPU10G
    
    ConfigCPU --> TextRetrieval
    ConfigStd --> TextRetrieval
    ConfigMulti --> ImageTextRetrieval
    ConfigAdv --> CodeRetrieval
    ConfigAdv --> WebSearch
```

Sources: [README.md:167-175](), [README_zh.md:166-174](), [config-cpu.ini]()

## Main Configuration Sections

HuixiangDou's configuration file is divided into several sections, each controlling a different aspect of the system.

### Feature Store Configuration

The `[feature_store]` section controls the document retrieval and embedding system:

```toml
[feature_store]
reject_throttle = -1.0
embedding_model_path = "https://api.siliconflow.cn/v1/embeddings"
reranker_model_path = "https://api.siliconflow.cn/v1/rerank"
api_token = ""
api_rpm = 800
api_tpm = 40000
work_dir = "workdir"
```

Key settings:
- `reject_throttle`: Threshold for distinguishing relevant from irrelevant questions
- `embedding_model_path`: Model for text vector embeddings (local path, HuggingFace repo, or API URL)
- `reranker_model_path`: Model for reranking results
- `api_token`: Token for cloud-based embedding services
- `api_rpm`/`api_tpm`: Rate limits for API requests/tokens per minute
- `work_dir`: Working directory for storing feature vectors and indices

Sources: [config-cpu.ini:1-21](), [README.md:211-214](), [README_zh.md:211-214]()

### LLM Server Configuration

The `[llm]` and `[llm.server]` sections configure which Large Language Model services to use:

```toml
[llm]
[llm.server]
remote_type = "siliconcloud"
remote_api_key = ""
remote_llm_max_text_length = 40000
remote_llm_model = "alibaba/Qwen1.5-110B-Chat"
rpm = 500
tpm = 200000
```

Key settings:
- `remote_type`: LLM service provider (supports "kimi", "step", "deepseek", "zhipuai", "gpt", "vllm", "siliconcloud", etc.)
- `remote_api_key`: API key for the selected service
- `remote_llm_max_text_length`: Maximum text length to send to the LLM
- `remote_llm_model`: Model name to use (depends on service provider)
- `rpm`/`tpm`: Rate limits for requests/tokens per minute

Sources: [config-cpu.ini:32-58](), [huixiangdou/service/llm_server_hybrid.py:157-210](), [README.md:226-247](), [README_zh.md:226-247]()

### Web Search Configuration

The `[web_search]` section configures internet search capabilities:

```toml
[web_search]
engine = "serper"
serper_x_api_key = "YOUR-API-KEY-HERE"
domain_partial_order = ["openai.com", "pytorch.org", "readthedocs.io", "nvidia.com", "stackoverflow.com", "juejin.cn", "zhuanlan.zhihu.com", "www.cnblogs.com"]
save_dir = "logs/web_search_result"
```

Key settings:
- `engine`: Search engine to use ("ddgs" or "serper")
- `serper_x_api_key`: API key for Serper.dev
- `domain_partial_order`: Priority order for domains in search results
- `save_dir`: Directory to save search results

Sources: [config-cpu.ini:23-30]()

### Worker Configuration

The `[worker]` section controls the behavior of the processing worker:

```toml
[worker]
enable_web_search = 1
save_path = "logs/work.txt"

[worker.time]
enable = 0
start = "00:00:00"
end = "23:59:59"
has_weekday = 1
```

Key settings:
- `enable_web_search`: Enable/disable web search enhancement
- `save_path`: Path to save worker logs
- Time-based settings to control when the worker is active

Sources: [config-cpu.ini:60-71]()

### Frontend Configuration

The `[frontend]` section configures how HuixiangDou interacts with messaging platforms:

```toml
[frontend]
type = "none"
webhook_url = "https://open.feishu.cn/open-apis/bot/v2/hook/xxxxxxxxxxxxxxx"
message_process_policy = "immediate"
```

Key settings:
- `type`: Integration type ("lark_group", "wechat_personal", "wechat_wkteam", or "none")
- `webhook_url`: Webhook URL for sending replies
- `message_process_policy`: How to process new messages

Additional subsections provide platform-specific configurations:
- `[frontend.lark_group]`: Feishu/Lark integration settings
- `[frontend.wechat_personal]`: Personal WeChat integration settings
- `[frontend.wechat_wkteam]`: WeChat team integration settings
- `[frontend.wechat_wkteam.XXXXX]`: Specific WeChat group settings

Sources: [config-cpu.ini:73-149](), [README.md:290-307](), [README_zh.md:290-307]()

## Architecture of Configuration Loading

The following diagram shows how configuration is loaded and used in HuixiangDou:

```mermaid
flowchart TD
    subgraph "Configuration Flow"
        ConfigFile["Configuration File"]
        PyTOML["pytoml.load()"]
        ConfigDict["Configuration Dictionary"]
        HybridLLM["HybridLLMServer"]
        MainSystems["Feature Store/Pipeline/Frontend"]
    end

    ConfigFile -->|"Loaded by"| PyTOML
    PyTOML -->|"Creates"| ConfigDict
    ConfigDict -->|"Initializes"| HybridLLM
    ConfigDict -->|"Configures"| MainSystems

    subgraph "Command Line Interface"
        CLI["CLI Arguments"]
        ConfigPathArg["--config_path"]
    end

    CLI -->|"Specifies"| ConfigPathArg
    ConfigPathArg -->|"Points to"| ConfigFile
```

Sources: [huixiangdou/service/llm_server_hybrid.py:484-498](), [huixiangdou/service/llm_server_hybrid.py:566-582]()

## Hybrid LLM Configuration

HuixiangDou uses a hybrid approach to LLM integration, allowing both local and remote LLM services to be used. The `HybridLLMServer` class manages this integration.

```mermaid
graph TD
    subgraph "HybridLLMServer Configuration"
        Config["Configuration File"]
        HLLMS["HybridLLMServer"]
        
        subgraph "Local LLM Options"
            Local["Local LLM"]
            Qwen["Qwen2ForCausalLM"]
            InternLM["InternLM2ForCausalLM"]
        end
        
        subgraph "Remote LLM Options"
            Remote["Remote LLM API"]
            Kimi["Kimi API"]
            Step["Step API"]
            DeepSeek["DeepSeek API"]
            OpenAI["OpenAI API"]
            ZhipuAI["ZhipuAI"]
            Silicon["SiliconCloud API"]
            PPIO["PPIO API"]
            XiApi["Xi-Api"]
        end
    end
    
    Config -->|"Loads"| HLLMS
    HLLMS -->|"enable_local=true"| Local
    HLLMS -->|"enable_remote=true"| Remote
    
    Local -->|"model_path"| Qwen
    Local -->|"model_path"| InternLM
    
    Remote -->|"remote_type='kimi'"| Kimi
    Remote -->|"remote_type='step'"| Step
    Remote -->|"remote_type='deepseek'"| DeepSeek
    Remote -->|"remote_type='gpt'"| OpenAI
    Remote -->|"remote_type='zhipuai'"| ZhipuAI
    Remote -->|"remote_type='siliconcloud'"| Silicon
    Remote -->|"remote_type='ppio'"| PPIO
    Remote -->|"remote_type='xi-api'"| XiApi
```

Sources: [huixiangdou/service/llm_server_hybrid.py:157-210](), [huixiangdou/service/llm_server_hybrid.py:349-450](), [unittest/service/test_llm_server_remote.py]()

## Example Configurations

### CPU-only Configuration

For environments without a GPU, use the `config-cpu.ini` configuration, which relies on remote LLM API services like SiliconCloud:

```toml
[llm]
[llm.server]
remote_type = "siliconcloud"
remote_api_key = ""
remote_llm_max_text_length = 40000
remote_llm_model = "alibaba/Qwen1.5-110B-Chat"
```

Installation example:
```bash
# Install CPU dependencies
pip install -r requirements-cpu.txt
# Build knowledge base with CPU config
python3 -m huixiangdou.service.feature_store --config_path config-cpu.ini
# Start the service
python3 -m huixiangdou.main --config_path config-cpu.ini
```

Sources: [README.md:316-335](), [README_zh.md:315-332](), [config-cpu.ini:32-58]()

### Standard Configuration (2GB GPU)

For environments with minimal GPU (2GB), use the `config.ini` configuration. This typically uses remote LLM APIs to minimize GPU memory usage while still enabling local processing for other components:

```toml
[llm.server]
remote_type = "kimi"
remote_api_key = "sk-dp3GriuhhLXnYo0KUuWbFUWWKOXXXXXXXXXX"
remote_llm_model = "auto"
```

You can choose from several LLM providers:
- Kimi: `remote_type = "kimi"`
- Step: `remote_type = "step"`
- DeepSeek: `remote_type = "deepseek"`
- vLLM (local): `remote_type = "vllm"`
- SiliconCloud: `remote_type = "siliconcloud"`
- PPIO: `remote_type = "ppio"`

Sources: [README.md:226-247](), [README_zh.md:226-247]()

### Multimodal Configuration (10GB GPU)

For environments with more GPU memory (10GB), use the `config-multimodal.ini` configuration to enable image and text retrieval:

```toml
# config-multimodal.ini
embedding_model_path = "BAAI/bge-m3"
reranker_model_path = "BAAI/bge-reranker-v2-minicpm-layerwise"
```

Additional requirements:
1. Download `Visualized_m3.pth` to the `bge-m3` directory
2. Install FlagEmbedding from the main branch
3. Install additional requirements from `requirements/multimodal.txt`

Sources: [README.md:336-356](), [README_zh.md:333-355]()

## Loading and Using Configuration

Configuration files are loaded using the `pytoml` library. Here's how configuration is typically loaded and used:

1. In command-line tools, the configuration path is specified with `--config_path`:
   ```python
   parser.add_argument(
       '--config_path',
       default='config.ini',
       help='Hybrid LLM Server configuration path. Default value is config.ini'
   )
   ```

2. The configuration is loaded from the specified file:
   ```python
   with open(config_path, encoding='utf8') as f:
       llm_config = pytoml.load(f)['llm']
   ```

3. The configuration is passed to the relevant components:
   ```python
   server = HybridLLMServer(llm_config=llm_config)
   ```

Sources: [huixiangdou/service/llm_server_hybrid.py:484-498](), [huixiangdou/service/llm_server_hybrid.py:505-522]()

## Troubleshooting Configuration Issues

### Common Issues

1. **Cold/Chatty Responses**: If the bot is too cold (rejects too many questions) or too chatty (answers irrelevant questions):
   - Adjust example questions in `resource/good_questions.json` and `resource/bad_questions.json`
   - Adjust the `reject_throttle` value in your configuration
   - Re-run `feature_store` to update thresholds

2. **Out of Memory During Runtime**: When LLM processing requires more memory than available:
   - Enable KV cache quantization on the model
   - Use Docker to deploy Hybrid LLM Service independently

3. **API Key Issues**: If you encounter authentication failures:
   - Check that your API keys are correctly specified in the configuration
   - Verify the API key hasn't expired or reached usage limits

Sources: [README.md:372-386](), [README_zh.md:367-380]()

## Integration with Task Processing Pipeline

HuixiangDou's configuration system works closely with its task processing pipeline. The configuration determines which components are enabled and how they interact:

```mermaid
graph TD
    Config["Configuration File"]
    
    subgraph "Core Components"
        FeatureStore["Feature Store"]
        Pipeline["Pipeline System"]
        LLMServer["LLM Server"]
        WebSearch["Web Search"]
    end
    
    subgraph "Frontend/Integration"
        FrontendSys["Frontend System"]
        Lark["Lark/Feishu"]
        WeChat["WeChat"]
        WebUI["Web UI"]
    end
    
    Config -->|"feature_store.*"| FeatureStore
    Config -->|"llm.*"| LLMServer
    Config -->|"web_search.*"| WebSearch
    Config -->|"worker.*"| Pipeline
    Config -->|"frontend.*"| FrontendSys
    
    FrontendSys -->|"frontend.type='lark_group'"| Lark
    FrontendSys -->|"frontend.type='wechat_*'"| WeChat
    FrontendSys -->|"frontend.type='none'"| WebUI
```

Sources: [README.md:73-107](), [README_zh.md:88-106]()

## Best Practices for Configuration

1. **Start with a preset configuration** that matches your hardware capabilities:
   - CPU-only: Use `config-cpu.ini`
   - Minimal GPU (2GB): Use `config.ini`
   - More GPU (10GB): Use `config-multimodal.ini`

2. **Customize reject thresholds** based on your use case:
   - Higher values (e.g., 0.5) are more strict (fewer responses)
   - Lower values (e.g., 0.2) are more lenient (more responses)
   - Re-run `feature_store` after adjusting examples to update thresholds

3. **Choose the appropriate LLM backend** based on your needs:
   - For high-quality responses: Kimi, DeepSeek, or SiliconCloud
   - For local deployment: vLLM with Qwen2.5-7B-Instruct model
   - For code-specific questions: Consider enabling code retrieval

4. **Monitor and adjust rate limits** based on your usage patterns:
   - Adjust `rpm` and `tpm` settings to avoid API rate limit errors
   - Smaller models typically have higher rate limits than larger ones

5. **Keep sensitive information secure**:
   - Store API keys in environment variables when possible
   - Use placeholder values in configuration files that are version-controlled

Sources: [README.md:372-386](), [README_zh.md:367-380](), [huixiangdou/service/llm_server_hybrid.py:422-425]()

---

# Page: Testing and Evaluation

# Testing and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/README.md](evaluation/README.md)
- [evaluation/README_zh.md](evaluation/README_zh.md)
- [evaluation/rejection/build_fs_and_filter.py](evaluation/rejection/build_fs_and_filter.py)
- [evaluation/rejection/gt_bad.txt](evaluation/rejection/gt_bad.txt)
- [evaluation/rejection/gt_good.txt](evaluation/rejection/gt_good.txt)
- [tests/test_kimi.py](tests/test_kimi.py)
- [tests/test_pyppeteer.py](tests/test_pyppeteer.py)

</details>



This page documents the testing methodologies, tools, and evaluation metrics used in the HuixiangDou system. It focuses on how different components are tested and how the overall system performance is evaluated to ensure quality and reliability.

## 1. Overview of Testing Approach

HuixiangDou implements a comprehensive testing strategy focusing on several key areas:

1. **Rejection Capability Testing**: Evaluating the system's ability to correctly determine whether a query is relevant to the knowledge base
2. **Component Testing**: Verifying individual components like embedding models and LLM integrations
3. **System Evaluation**: Assessing end-to-end system performance with real-world queries

The testing infrastructure is designed to provide quantitative metrics that guide parameter optimization and model selection decisions.

Sources: [evaluation/README.md:1-5](), [evaluation/README_zh.md:1-5]()

## 2. Rejection Testing Framework

Rejection testing is a critical aspect of HuixiangDou's evaluation process, as it determines whether the system can correctly identify queries that are relevant to its knowledge base.

```mermaid
flowchart TD
    subgraph "Rejection Testing Framework"
        TestData["Test Data Repository"]
        EvalScript["Evaluation Script
        build_fs_and_filter.py"]
        FeatureStore["Feature Store"]
        MetricCalculation["Metric Calculation
        F1/Precision/Recall"]
        VisualizationTool["Visualization Tool
        plot.py"]
    end

    TestData -->|"Load positive samples
    (gt_good.txt)"| EvalScript
    TestData -->|"Load negative samples
    (gt_bad.txt)"| EvalScript
    
    KnowledgeBase[(Knowledge Base)] --> FeatureStore
    FeatureStore -->|"Create feature store
    with various parameters"| EvalScript
    
    EvalScript -->|"Process queries with
    different thresholds"| MetricCalculation
    MetricCalculation -->|"Output results
    to JSON files"| VisualizationTool
    
    VisualizationTool -->|"Generate 
    performance plots"| Results["Performance Metrics
    F1@throttle"]
```

### 2.1 Test Data Collection

The test data consists of:
- Positive examples (queries relevant to the knowledge base)
- Negative examples (queries irrelevant to the knowledge base)

These are stored in simple text files with one query per line.

Sources: [evaluation/rejection/gt_good.txt:1-1](), [evaluation/rejection/gt_bad.txt:1-1](), [evaluation/README.md:26-27]()

### 2.2 Knowledge Base Construction

For testing purposes, a standard knowledge base is constructed using documents from multiple repositories:

| Repository | Description |
|------------|-------------|
| opencompass | Evaluation platform for language models |
| mmpose | Toolbox for pose estimation |
| mmdeploy | Model deployment toolbox |
| mmdetection | Object detection toolbox |
| lmdeploy | Large model deployment toolkit |
| huixiangdou | The system itself |
| xtuner | Fine-tuning toolkit for LLMs |
| mmyolo | YOLO series implementation |
| mmcv | Computer vision foundation library |

This knowledge base construction provides a realistic test environment with diverse document types.

Sources: [evaluation/README.md:9-25](), [evaluation/README_zh.md:9-25]()

### 2.3 Evaluation Process

The evaluation script (`build_fs_and_filter.py`) performs the following steps:

1. Loads positive and negative test examples
2. Creates a feature store with specified parameters (chunk size, embedding model)
3. Processes test queries through the feature store
4. Calculates precision, recall, and F1 scores at different threshold settings
5. Outputs results to JSON files for visualization

```mermaid
sequenceDiagram
    participant TestScript as "build_fs_and_filter.py"
    participant FeatureStore as "FeatureStore"
    participant Retriever as "CacheRetriever"
    participant Metrics as "Sklearn Metrics"
    
    TestScript->>TestScript: "Load test data from gt_good.txt and gt_bad.txt"
    TestScript->>FeatureStore: "Create FeatureStore with specified chunk_size"
    FeatureStore->>FeatureStore: "Process documents"
    FeatureStore->>FeatureStore: "Build dense vector index"
    TestScript->>Retriever: "Initialize with specified parameters"
    
    loop For each throttle value
        loop For each test query
            TestScript->>Retriever: "is_relative(query, throttle)"
            Retriever-->>TestScript: "relevance prediction and score"
        end
        TestScript->>Metrics: "Calculate precision, recall, F1"
        Metrics-->>TestScript: "Evaluation metrics"
        TestScript->>TestScript: "Record results to JSON"
    end
```

Sources: [evaluation/rejection/build_fs_and_filter.py:217-307](), [evaluation/README.md:29-52]()

### 2.4 Performance Visualization

Results are visualized to show F1 scores across different parameters:
- X-axis: Throttle values (rejection threshold)
- Y-axis: F1 score
- Different curves for different chunk sizes

This helps identify optimal parameter settings for the system.

Sources: [evaluation/README.md:53-56]()

## 3. Embedding Model Evaluation

HuixiangDou evaluates different embedding models to determine which provides the best performance for rejection and retrieval tasks.

### 3.1 Model Comparison Results

The evaluation includes testing various embedding models with different configurations:

| Approach | F1 score | Description |
|:--------:|:--------:|-------------|
| bce+knowledgegraph | 77.57 | Combined approach with knowledge graph (20% weight) |
| bce-embedding-base_v1 | 75.88 | BCE embedding with optimized splitter configuration |
| bge-large-zh-v1.5 | 72.23 | BGE large Chinese model |
| bge-m3 | 70.62 | M3 dense retrieval (limited by token length) |
| hybrid search | 63.85 | Combined dense and sparse retrieval |

The evaluation shows that:
1. Knowledge graph integration improves performance
2. BCE embeddings outperform BGE for this specific task
3. Hybrid approaches need careful tuning of component weights

Sources: [evaluation/README.md:78-88](), [evaluation/README_zh.md:78-88]()

### 3.2 Parameter Optimization Findings

Key findings from parameter optimization:

For BCE embedding model:
- Optimal chunk size range: 512-1500 tokens
- Best F1 score: 75.88 at chunk size 640
- Optimal rejection threshold: 0.41

For BGE large model:
- Optimal chunk size range: 423-1240 tokens
- Best F1 score: 72.23
- Optimal rejection threshold: 0.34

Text splitter recommendations:
- Chinese text: `ChineseTextSplitter` (may have centrifugal values)
- English text: `RecursiveTextSplitter` (more granular for Chinese corpus)
- Avoid direct use of `CharacterTextSplitter`

Sources: [evaluation/README.md:58-76](), [evaluation/README_zh.md:58-76]()

## 4. LLM Integration Testing

HuixiangDou tests the integration with various LLM providers to ensure reliable and accurate responses.

```mermaid
flowchart TD
    subgraph "LLM Integration Testing"
        TestCases["Test Cases"]
        TestRunner["Test Runner Scripts"]
        LLMInterface["HybridLLMServer Interface"]
        ResponseEvaluation["Response Evaluation"]
    end
    
    TestCases -->|"Provide test prompts"| TestRunner
    TestRunner -->|"Send queries"| LLMInterface
    
    subgraph "LLM Providers"
        Moonshot["Moonshot/Kimi API"]
        OpenAI["OpenAI API"]
        LocalLLM["Local LLMs
        (InternLM/Qwen)"]
        OtherProviders["Other Providers
        (DeepSeek/Zhipu/etc)"]
    end
    
    LLMInterface -->|"Route requests"| Moonshot
    LLMInterface -->|"Route requests"| OpenAI
    LLMInterface -->|"Route requests"| LocalLLM
    LLMInterface -->|"Route requests"| OtherProviders
    
    Moonshot -->|"Return responses"| ResponseEvaluation
    OpenAI -->|"Return responses"| ResponseEvaluation
    LocalLLM -->|"Return responses"| ResponseEvaluation
    OtherProviders -->|"Return responses"| ResponseEvaluation
    
    ResponseEvaluation -->|"Evaluate quality"| Results["Test Results"]
```

### 4.1 LLM Response Testing

Tests for LLM integrations evaluate:
1. Response correctness
2. API reliability
3. Error handling
4. Response formatting

The system uses test scripts like `test_kimi.py` to verify integration with specific providers.

Sources: [tests/test_kimi.py:1-48]()

### 4.2 Web Search Integration Testing

Web search integration is tested using scripts like `test_pyppeteer.py` to verify:
1. Correct content extraction from web pages
2. Handling of different content formats
3. Integration with the retrieval pipeline

Sources: [tests/test_pyppeteer.py:1-27]()

## 5. End-to-End Testing

End-to-end testing evaluates the complete HuixiangDou pipeline from user query to final response.

```mermaid
flowchart TD
    UserQuery["Test Query"] -->|"1. Submit"| Frontend["Frontend Interface"]
    Frontend -->|"2. Process"| Pipeline["Pipeline System"]
    
    subgraph "Testing Points"
        RejectionCheck["3. Rejection Check"]
        RetrievalEval["4. Retrieval Evaluation"]
        LLMIntegration["5. LLM Generation"]
        ResponseQuality["6. Response Quality"]
    end
    
    Pipeline --> RejectionCheck
    RejectionCheck -->|"If relevant"| RetrievalEval
    RejectionCheck -->|"If irrelevant"| RejectionResponse["Rejection Response"]
    
    RetrievalEval --> LLMIntegration
    LLMIntegration --> ResponseQuality
    
    ResponseQuality --> Metrics["Evaluation Metrics:
    - Relevance
    - Accuracy
    - Completeness"]
```

### 5.1 Pipeline Testing

The pipeline testing evaluates:
1. Correct query preprocessing
2. Appropriate rejection of irrelevant queries
3. Effective retrieval of relevant documents
4. Proper selection of LLM service
5. Generation of accurate and helpful responses

This testing ensures all components work together correctly.

### 5.2 Frontend Integration Testing

Frontend integration testing verifies:
1. Correct rendering of responses
2. Proper handling of user interactions
3. Integration with the backend pipeline
4. Cross-platform compatibility (web, WeChat, Lark/Feishu)

## 6. Testing Tools and Utilities

HuixiangDou provides several tools to facilitate testing and evaluation:

1. **build_fs_and_filter.py**: Main script for rejection capability testing
   - Can test multiple chunk sizes and threshold values
   - Supports parallel processing for faster evaluation
   - Outputs detailed metrics in JSON format

2. **plot.py**: Visualization tool for test results
   - Creates graphs showing F1 scores across different parameters
   - Helps identify optimal configurations

3. **Test data files**:
   - `gt_good.txt`: Contains positive test examples
   - `gt_bad.txt`: Contains negative test examples

Sources: [evaluation/rejection/build_fs_and_filter.py:1-323](), [evaluation/README.md:53-54]()

## 7. Best Practices for Testing

Based on the evaluation results, the following best practices are recommended:

1. **Rejection parameter optimization**:
   - Use F1 score as the primary metric
   - Test across multiple throttle values (0.3-0.5 range)
   - Optimize chunk size based on the embedding model

2. **Knowledge base preparation**:
   - Use diverse document types
   - Select appropriate text splitters based on language
   - Consider hybrid approaches combining dense retrieval and knowledge graphs

3. **LLM integration**:
   - Test with multiple LLM providers
   - Evaluate response quality and reliability
   - Monitor API stability

These practices ensure the system maintains high quality and reliability.

Sources: [evaluation/README.md:58-76](), [evaluation/README_zh.md:58-76]()