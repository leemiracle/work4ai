<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/HuixiangDou · page 2 System Architecture · fetched 2026-11-19 -->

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

