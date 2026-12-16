<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/HuixiangDou · page 1 Overview · fetched 2026-11-19 -->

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

