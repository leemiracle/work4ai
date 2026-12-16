<!-- source: DeepWiki mcp.deepwiki.com · repo chatchat-space/Langchain-Chatchat · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to **Langchain-Chatchat**, covering its purpose, key features, architecture, and primary use cases. It is intended for new users, developers, and decision-makers who want to understand what Langchain-Chatchat offers and how it can be applied.

For detailed information about specific subsystems:
- System architecture and design patterns: see [System Architecture](#2)
- Installation procedures and deployment options: see [Installation and Deployment](#3)
- Knowledge base operations and management: see [Knowledge Base Management](#4.1)
- API endpoint specifications: see [API Reference](#5)
- Configuration file details: see [Configuration Reference](#6)

---

## What is Langchain-Chatchat?

**Langchain-Chatchat** (formerly Langchain-ChatGLM) is an open-source, offline-deployable RAG (Retrieval-Augmented Generation) and Agent application framework built on large language models and the LangChain application framework. The project aims to establish a knowledge base Q&A solution that is friendly to Chinese scenarios and open-source models, while supporting fully offline private deployment.

**Sources:** [README.md:10-12](), [README.md:31-41]()

### Key Characteristics

| Characteristic | Description |
|----------------|-------------|
| **Open Source** | Apache-2.0 licensed, full source code available |
| **Offline Deployment** | Supports complete offline operation with local models |
| **Chinese-Friendly** | Optimized for Chinese language scenarios and local LLM providers |
| **OpenAI-Compatible** | All model integrations expose OpenAI SDK-compatible APIs |
| **Multi-Platform** | Runs on CPU, GPU, NPU, MPS across Windows, macOS, Linux |
| **Flexible Architecture** | Clean separation between application logic and model serving |

**Sources:** [README.md:45-46](), [README.md:132-134]()

---

## Core Capabilities

### 1. Knowledge Base and RAG System

The Knowledge Base system manages document ingestion, chunking, embedding, and retrieval. Multiple vector store backends are supported through a unified service abstraction.

#### RAG Pipeline Architecture

```mermaid
graph TB
    subgraph "Document Ingestion"
        upload_docs["upload_docs API<br/>kb_routes.py"]
        file_to_text["FileToTextLoader<br/>Supports PDF, DOCX, TXT, MD"]
        text_splitter["TextSplitter<br/>RecursiveCharacterTextSplitter<br/>CHUNK_SIZE: 250<br/>OVERLAP_SIZE: 50"]
        zh_title_enhance["zh_title_enhance()<br/>Chinese title enhancement"]
    end
    
    subgraph "Embedding & Storage"
        embed_model["Embedding Model<br/>bge-large-zh-v1.5<br/>OpenAI SDK call"]
        KBServiceFactory["KBServiceFactory.get_service()<br/>kb_service/base.py<br/>Route by DEFAULT_VS_TYPE"]
        FaissService["FaissKBService<br/>Local FAISS index"]
        MilvusService["MilvusKBService<br/>Distributed vector DB"]
        ESService["ESKBService<br/>Elasticsearch backend"]
        PGService["PGKBService<br/>PostgreSQL pgvector"]
    end
    
    subgraph "Retrieval"
        search_docs["search_docs()<br/>kb_service/base.py"]
        similarity_search["Similarity Search<br/>top_k, score_threshold"]
        reranker["Optional Reranker<br/>bge-reranker-large"]
        context_assembly["Context Assembly<br/>Format for LLM prompt"]
    end
    
    subgraph "Vector Store Files"
        faiss_index["vector_store/<br/>embed_model_name/<br/>index.faiss, index.pkl"]
        milvus_collection["Milvus Collection"]
        es_index["ES Index"]
        pg_table["PG Table with pgvector"]
    end
    
    upload_docs --> file_to_text
    file_to_text --> text_splitter
    text_splitter --> zh_title_enhance
    zh_title_enhance --> embed_model
    
    embed_model --> KBServiceFactory
    KBServiceFactory --> FaissService
    KBServiceFactory --> MilvusService
    KBServiceFactory --> ESService
    KBServiceFactory --> PGService
    
    FaissService --> faiss_index
    MilvusService --> milvus_collection
    ESService --> es_index
    PGService --> pg_table
    
    faiss_index --> search_docs
    search_docs --> similarity_search
    similarity_search --> reranker
    reranker --> context_assembly
```

**Knowledge Base Configuration (`kb_settings.yaml`):**

```yaml
DEFAULT_VS_TYPE: faiss          # Vector store type
CHUNK_SIZE: 250                 # Text chunk size
OVERLAP_SIZE: 50                # Chunk overlap
VECTOR_SEARCH_TOP_K: 3          # Documents to retrieve
SCORE_THRESHOLD: 1.0            # Minimum similarity score
```

**Vector Store Implementations:**

| Class | Backend | Storage | Use Case |
|-------|---------|---------|----------|
| `FaissKBService` | FAISS | Local files: `index.faiss`, `index.pkl` | Fast local search, single machine |
| `MilvusKBService` | Milvus | Remote cluster | Distributed deployment, billions of vectors |
| `ESKBService` | Elasticsearch | ES cluster | Full-text + vector hybrid search |
| `PGKBService` | PostgreSQL | pgvector extension | SQL + vector in one database |

**Key Functions:**

- **`upload_docs()`**: [kb_routes.py]() - Accepts files, extracts text, chunks, embeds, stores
- **`search_docs()`**: [base.py]() - Performs vector similarity search with configurable `top_k` and `score_threshold`
- **`zh_title_enhance()`**: [kb_service/utils.py]() - Adds enhanced titles to Chinese documents for better retrieval
- **`KBServiceFactory.get_service()`**: [base.py]() - Returns appropriate KB service based on `DEFAULT_VS_TYPE`

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/base.py:1-200](), [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/faiss_kb_service.py:1-100](), [libs/chatchat-server/chatchat/settings/kb_settings.py:1-50](), [README.md:48-57]()

### 2. Agent System with Tool Execution

The Agent system implements a ReAct-style reasoning loop where LLMs iteratively select and execute tools. Different agent types are optimized for specific models (GLM-3/4, Qwen series).

```mermaid
graph TB
    subgraph "Agent Factory"
        agents_registry["agents_registry()<br/>agent_factory/agents_registry.py<br/>Factory function"]
    end
    
    subgraph "Agent Types by Model"
        platform_knowledge["platform-knowledge-mode<br/>XML output format<br/>MCP tool support"]
        platform_agent["platform-agent<br/>Standard tool calling"]
        glm3_agent["glm3<br/>GLM-3/4 specific<br/>create_structured_glm3_chat_agent()"]
        qwen_agent["qwen<br/>Qwen-2/1.5 specific<br/>create_structured_qwen_chat_agent()"]
        tool_calling["tool-calling<br/>Native function calling APIs"]
    end
    
    subgraph "Execution Engine"
        PTR["PlatformToolsRunnable<br/>platform_agent_base.py<br/>Core orchestrator"]
        PlatformAgentExecutor["PlatformToolsAgentExecutor<br/>agent_executor.py<br/>ReAct loop implementation"]
        OutputParser["Output Parsers<br/>Parse LLM text to actions"]
    end
    
    subgraph "Tool Registration System"
        regist_tool["@regist_tool decorator<br/>tools_factory.py"]
        tools_registry["tools_registry/<br/>Tool modules"]
    end
    
    subgraph "Built-in Tools"
        kb_tool["search_local_knowledgebase<br/>search_knowledgebase_*.py"]
        sql_tool["text2sql<br/>text2sql.py"]
        search_tool["search_internet<br/>search_internet.py"]
        image_tool["text2images<br/>text2images.py"]
        calc_tool["calculate<br/>calculate.py"]
        weather_tool["weather<br/>weather.py"]
    end
    
    subgraph "MCP External Tools"
        MCPClient["MultiServerMCPClient<br/>mcp/client.py<br/>Stdio/SSE connections"]
        MCPTools["Dynamic MCP Tools<br/>Loaded from external servers"]
    end
    
    agents_registry --> platform_knowledge
    agents_registry --> platform_agent
    agents_registry --> glm3_agent
    agents_registry --> qwen_agent
    agents_registry --> tool_calling
    
    platform_knowledge --> PTR
    platform_agent --> PTR
    glm3_agent --> PTR
    qwen_agent --> PTR
    
    PTR --> PlatformAgentExecutor
    PlatformAgentExecutor --> OutputParser
    
    tools_registry --> regist_tool
    regist_tool --> kb_tool
    regist_tool --> sql_tool
    regist_tool --> search_tool
    
    PTR --> kb_tool
    PTR --> sql_tool
    PTR --> search_tool
    PTR --> image_tool
    PTR --> calc_tool
    PTR --> weather_tool
    
    PTR --> MCPClient
    MCPClient --> MCPTools
```

**Agent Types and Selection:**

| Agent Type | File | Use Case | Key Feature |
|------------|------|----------|-------------|
| `platform-knowledge-mode` | [structured_knowledge_agent.py]() | MCP integration | XML output format |
| `platform-agent` | [structured_platform_agent.py]() | General purpose | Standard tool calling |
| `glm3` | [structured_glm3_agent.py]() | GLM-3/GLM-4 models | Model-specific optimizations |
| `qwen` | [structured_qwen_agent.py]() | Qwen-1.5/Qwen-2 | Model-specific prompts |
| `tool-calling` | [tool_calling_agent.py]() | Native function calling | Uses model's built-in tool APIs |

**Built-in Tools (registered via `@regist_tool`):**

| Tool Function | Module | Purpose |
|---------------|--------|---------|
| `search_local_knowledgebase()` | [search_knowledgebase_complex.py]() | Vector search in knowledge bases |
| `text2sql()` | [text2sql.py]() | Natural language to SQL queries |
| `search_internet()` | [search_internet.py]() | DuckDuckGo web search |
| `text2images()` | [text2images.py]() | Image generation via model APIs |
| `calculate()` | [calculate.py]() | Mathematical expression evaluation |
| `weather()` | [weather.py]() | Weather information lookup |
| `search_youtube()` | [search_youtube.py]() | YouTube video search |
| `wolfram()` | [wolfram.py]() | Wolfram Alpha computations |

**Sources:** [libs/chatchat-server/chatchat/server/agent/agent_factory/agents_registry.py:1-60](), [libs/chatchat-server/chatchat/server/agent/tools_factory/tools_registry/:1-100](), [libs/chatchat-server/chatchat/server/agent/platform_agent_base.py:1-50](), [README.md:70-96]()

### 3. Multi-Model Integration

Chatchat abstracts model serving behind OpenAI-compatible APIs. The `model_settings.yaml` file defines model platforms and their endpoints, enabling load balancing across multiple backends.

```mermaid
graph TB
    subgraph "Configuration"
        model_yaml["model_settings.yaml"]
        MODEL_PLATFORMS["MODEL_PLATFORMS:<br/>- platform_name<br/>- api_base_url<br/>- llm_models[]<br/>- embed_models[]"]
        DEFAULT_LLM["DEFAULT_LLM_MODEL:<br/>qwen2-instruct"]
        DEFAULT_EMBED["DEFAULT_EMBEDDING_MODEL:<br/>bge-large-zh-v1.5"]
    end
    
    subgraph "Runtime Model Client"
        create_models["create_models_from_config()<br/>chat/chat.py"]
        openai_client["OpenAI SDK Client<br/>openai.OpenAI(base_url, api_key)"]
        model_worker["get_model_worker_config()<br/>Selects platform + model"]
    end
    
    subgraph "External Model Platforms"
        xinference["Xinference<br/>http://localhost:9997/v1<br/>Cluster support"]
        ollama["Ollama<br/>http://localhost:11434/v1<br/>GGUF models"]
        oneapi["One API<br/>http://localhost:3000/v1<br/>Cloud gateway"]
        localai["LocalAI<br/>OpenAI alternative"]
    end
    
    subgraph "Model Types Served"
        llm_models["LLM Models:<br/>glm-4-chat<br/>qwen2-instruct<br/>llama-3-8b"]
        embed_models["Embedding Models:<br/>bge-large-zh-v1.5<br/>text-embedding-3-small"]
        rerank_models["Rerank Models:<br/>bge-reranker-large"]
        vision_models["Vision Models:<br/>qwen-vl-chat"]
    end
    
    model_yaml --> MODEL_PLATFORMS
    model_yaml --> DEFAULT_LLM
    model_yaml --> DEFAULT_EMBED
    
    MODEL_PLATFORMS --> create_models
    DEFAULT_LLM --> model_worker
    create_models --> openai_client
    model_worker --> openai_client
    
    openai_client -->|api_base_url| xinference
    openai_client -->|api_base_url| ollama
    openai_client -->|api_base_url| oneapi
    openai_client -->|api_base_url| localai
    
    xinference --> llm_models
    xinference --> embed_models
    xinference --> rerank_models
    xinference --> vision_models
    
    ollama --> llm_models
    ollama --> embed_models
    
    oneapi --> llm_models
```

**`model_settings.yaml` Structure:**

```yaml
DEFAULT_LLM_MODEL: qwen2-instruct
DEFAULT_EMBEDDING_MODEL: bge-large-zh-v1.5

MODEL_PLATFORMS:
  - platform_name: xinference
    platform_type: xinference
    api_base_url: http://127.0.0.1:9997/v1
    api_key: EMPTY
    api_concurrencies: 5
    llm_models:
      - qwen2-instruct
      - glm-4-chat
    embed_models:
      - bge-large-zh-v1.5
    
  - platform_name: ollama
    platform_type: ollama
    api_base_url: http://127.0.0.1:11434/v1
    api_key: EMPTY
    llm_models:
      - llama3:8b
```

**Model Platform Selection Logic:**

1. **Configuration Loading**: `model_settings.yaml` is parsed into `MODEL_PLATFORMS` list
2. **Model Worker Selection**: `get_model_worker_config(model_name)` finds which platform serves the requested model
3. **Client Creation**: `OpenAI(base_url=platform.api_base_url, api_key=platform.api_key)` creates API client
4. **Load Balancing**: If multiple platforms serve the same model, requests are distributed via `api_concurrencies`

**Supported Model Platforms:**

| Platform | Port | Inference Engines | Configuration Key |
|----------|------|-------------------|-------------------|
| **Xinference** | 9997 | vLLM, GPTQ, GGML, TensorRT, MLX | `platform_type: xinference` |
| **Ollama** | 11434 | GGUF, GGML | `platform_type: ollama` |
| **One API** | 3000 | N/A (Gateway to cloud APIs) | `platform_type: oneapi` |
| **LocalAI** | 8080 | GPTQ, GGML, vLLM | `platform_type: localai` |
| **FastChat** | 8000 | vLLM | `platform_type: fastchat` |

**Sources:** [libs/chatchat-server/chatchat/settings/model_settings.py:1-100](), [libs/chatchat-server/chatchat/server/chat/chat.py:50-150](), [README.md:99-125](), [README.md:154-169]()

---

## System Architecture Overview

Langchain-Chatchat follows a three-tier architecture with clear separation between the user interface, API gateway, and backend services. The system is designed around OpenAI-compatible APIs and YAML-based configuration.

### Three-Tier Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        WebUI["WebUI Server<br/>libs/chatchat-server/chatchat/webui/<br/>Streamlit Port 8501"]
        dialogue_page["dialogue_page.py<br/>Main chat interface"]
        kb_page["knowledge_base_page.py<br/>KB management"]
        mcp_page["mcp_management_page.py<br/>MCP connections"]
    end
    
    subgraph "API Gateway Layer"
        API["API Server<br/>libs/chatchat-server/chatchat/server/api_server/<br/>FastAPI Port 7861"]
        chat_routes["chat_routes.py<br/>/chat/completions"]
        kb_routes["kb_routes.py<br/>/knowledge_base/*"]
        mcp_routes["mcp_routes.py<br/>/mcp/*"]
        server_routes["server_routes.py<br/>/server/*"]
    end
    
    subgraph "Business Logic Layer"
        chat_py["chat.py<br/>chat() function<br/>Model orchestration"]
        KBService["KBServiceFactory<br/>kb_service/base.py<br/>Vector store abstraction"]
        agent_registry["agents_registry()<br/>agent/agent_factory/<br/>Agent factory"]
        PlatformTools["PlatformToolsRunnable<br/>platform_agent_base.py<br/>Tool execution"]
        tools_factory["tools_factory.py<br/>@regist_tool decorator"]
    end
    
    subgraph "Configuration System"
        basic_yaml["basic_settings.yaml<br/>CHATCHAT_ROOT, LOG_PATH"]
        model_yaml["model_settings.yaml<br/>MODEL_PLATFORMS, DEFAULT_LLM_MODEL"]
        kb_yaml["kb_settings.yaml<br/>DEFAULT_VS_TYPE, CHUNK_SIZE"]
        prompt_yaml["prompt_settings.yaml<br/>Agent templates"]
        tool_yaml["tool_settings.yaml<br/>Tool configurations"]
    end
    
    subgraph "Data Layer"
        VectorDB["Vector Stores<br/>FAISS/Milvus/ES/PG<br/>kb_service/*/faiss_kb_service.py"]
        MetadataDB["SQLite/PostgreSQL<br/>SQLALCHEMY_DATABASE_URI<br/>KB metadata"]
        FileStorage["File System<br/>KB_ROOT_PATH<br/>Original documents"]
        memo_pool["memo_faiss_pool<br/>Temporary KB cache"]
    end
    
    WebUI --> dialogue_page
    WebUI --> kb_page
    WebUI --> mcp_page
    dialogue_page --> API
    kb_page --> API
    
    API --> chat_routes
    API --> kb_routes
    API --> mcp_routes
    API --> server_routes
    
    chat_routes --> chat_py
    chat_py --> agent_registry
    agent_registry --> PlatformTools
    PlatformTools --> tools_factory
    
    kb_routes --> KBService
    KBService --> VectorDB
    KBService --> MetadataDB
    KBService --> FileStorage
    
    chat_py --> memo_pool
    
    chat_py -.->|reads| model_yaml
    chat_py -.->|reads| prompt_yaml
    KBService -.->|reads| kb_yaml
    PlatformTools -.->|reads| tool_yaml
```

**Key Architectural Principles:**

| Principle | Implementation |
|-----------|----------------|
| **Three-tier separation** | WebUI (Streamlit) → API (FastAPI) → Business Logic (Python modules) |
| **OpenAI compatibility** | All endpoints follow OpenAI's `/chat/completions` schema |
| **Configuration-driven** | Five YAML files control behavior without code changes |
| **Hot-reload support** | Settings automatically reload on file modification |
| **Model-agnostic** | Business logic uses OpenAI SDK, actual model serving is external |
| **Streaming-first** | Server-Sent Events (SSE) for real-time response updates |

**Sources:** [libs/chatchat-server/chatchat/webui/dialogue_page.py:1-50](), [libs/chatchat-server/chatchat/server/chat/chat.py:1-100](), [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/base.py:1-50](), [README.md:171-224]()

### Request Flow: User Query to Response

This diagram shows how a user query flows through the system with actual code entities involved:

```mermaid
sequenceDiagram
    participant User
    participant dialogue_page["dialogue_page.py<br/>get_messages_history()"]
    participant chat_routes["chat_routes.py<br/>/chat/completions"]
    participant chat_py["chat.py<br/>chat() function"]
    participant agent_exec["PlatformToolsAgentExecutor<br/>agent_executor.py"]
    participant llm_model["LLM Backend<br/>OpenAI SDK"]
    participant tools["Tool Functions<br/>@regist_tool decorated"]
    participant db["Database<br/>add_message_to_db()"]
    
    User->>dialogue_page: Enter query + select tools
    dialogue_page->>dialogue_page: Build message history
    dialogue_page->>chat_routes: POST /chat/completions<br/>(OpenAI format)
    
    chat_routes->>db: add_message_to_db(query)
    db-->>chat_routes: message_id
    
    chat_routes->>chat_py: chat(query, conversation_id,<br/>tools, history_len)
    chat_py->>chat_py: create_models_from_config()
    chat_py->>chat_py: create_models_chains()
    
    alt Agent Mode Enabled
        chat_py->>agent_exec: invoke(input, tools)
        loop Agent ReAct Loop
            agent_exec->>llm_model: Generate next action
            llm_model-->>agent_exec: Action/Observation/FinalAnswer
            alt Tool Execution
                agent_exec->>tools: Execute tool(args)
                tools-->>agent_exec: Tool output
            end
        end
        agent_exec-->>chat_py: Stream events (ToolStart, ToolEnd, Finish)
    else Direct LLM
        chat_py->>llm_model: Generate response
        llm_model-->>chat_py: Response chunks
    end
    
    loop SSE Streaming
        chat_py-->>chat_routes: OpenAIChatOutput(chunk)
        chat_routes-->>dialogue_page: Server-Sent Event
        dialogue_page->>dialogue_page: update_msg()
        dialogue_page-->>User: Display update
    end
    
    chat_routes->>db: update_message(response, metadata)
```

**Key Code Entities:**

- **`dialogue_page.py`**: Streamlit UI that manages chat state and renders messages
- **`chat_routes.py`**: FastAPI endpoint at `/chat/completions` that accepts OpenAI-formatted requests
- **`chat.py:chat()`**: Core orchestration function that creates model chains and handles streaming
- **`agent_executor.py`**: Implements the ReAct loop for tool-calling agents
- **`@regist_tool`**: Decorator in [tools_factory.py]() that registers Python functions as agent tools
- **`add_message_to_db()`**: Persists conversation history in SQLite/PostgreSQL

**Sources:** [libs/chatchat-server/chatchat/webui/dialogue_page.py:100-300](), [libs/chatchat-server/chatchat/server/api_server/chat_routes.py:1-100](), [libs/chatchat-server/chatchat/server/chat/chat.py:50-200](), [libs/chatchat-server/chatchat/server/agent/agent_executor.py:1-50]()

---

## Primary Use Cases

### 1. Enterprise Knowledge Management
Deploy a private, offline Q&A system over internal documents, manuals, and knowledge bases without data leaving the organization.

**Configuration:** Local deployment with Xinference/Ollama + FAISS vector store + local LLM

### 2. Multi-Domain Task Automation
Use Agent capabilities to automate complex workflows involving multiple tools (search, calculation, database queries, image generation).

**Configuration:** Cloud LLM via One API + Agent mode enabled + multiple tools registered

### 3. Research and Development Platform
Experiment with different LLMs, embedding models, and RAG strategies in a unified framework.

**Configuration:** Multiple model platforms configured + Docker Compose for reproducibility

### 4. Chinese Language Applications
Build applications optimized for Chinese users with access to local Chinese LLM providers (智谱, 百川, 通义千问).

**Configuration:** One API gateway + Chinese LLM providers + Chinese embedding models

**Sources:** [README.md:31-46](), [README.md:117-119]()

---

## Project Goals and Design Philosophy

### Goals
1. **Accessibility**: Make advanced RAG and Agent capabilities accessible to Chinese developers and enterprises
2. **Flexibility**: Support diverse deployment scenarios from local CPU to cloud GPU clusters
3. **Open Source**: Provide full transparency and extensibility for customization
4. **Production-Ready**: Include features like hot-reload, load balancing, and Docker deployment for real-world use

### Design Philosophy
- **OpenAI Compatibility First**: Minimize learning curve by following OpenAI API standards
- **Configuration Over Code**: Enable behavior changes through YAML files rather than code modifications
- **Model Agnosticism**: Support any model that provides an OpenAI-compatible endpoint
- **Separation of Application and Serving**: Keep Chatchat in a separate Python environment from model serving frameworks

**Sources:** [README.md:31-41](), [README.md:167-168]()

---

## Getting Started

To begin using Langchain-Chatchat:

1. **Install via pip**: `pip install langchain-chatchat -U`
2. **Start a model serving framework** (e.g., Xinference, Ollama)
3. **Initialize project**: `chatchat init`
4. **Configure models**: Edit `model_settings.yaml`
5. **Initialize knowledge base**: `chatchat kb -r`
6. **Start services**: `chatchat start -a`

For detailed installation instructions, see [Quick Start](#3.1).

**Sources:** [README.md:126-287]()

---

## Version History and Maturity

| Version | Release Date | Key Features |
|---------|--------------|--------------|
| **0.1.0** | April 2023 | Initial release with ChatGLM-6B support |
| **0.2.0** | August 2023 | Renamed to Chatchat, FastChat integration |
| **0.2.5** | October 2023 | Agent functionality introduced |
| **0.3.0** | June 2024 | Major architecture redesign, model platform abstraction |
| **0.3.1+** | 2024 | YAML-based configuration, improved stability |

**Project Metrics:**
- **20K+ GitHub Stars** (as of December 2023)
- **Active Development**: Regular updates and community contributions
- **Production Use**: Deployed in enterprises and research institutions

**Sources:** [README.md:324-333]()

---

## Deployment and Configuration

### Configuration System

Langchain-Chatchat uses YAML-based configuration with hot-reload support. The system is organized into five configuration files:

| Configuration File | Purpose | Key Settings |
|-------------------|---------|--------------|
| `basic_settings.yaml` | Paths and logging | `CHATCHAT_ROOT`, `LOG_PATH`, `DATA_PATH` |
| `model_settings.yaml` | Model platforms and selection | `MODEL_PLATFORMS`, `DEFAULT_LLM_MODEL`, `DEFAULT_EMBEDDING_MODEL` |
| `kb_settings.yaml` | Vector store configuration | `DEFAULT_VS_TYPE`, `CHUNK_SIZE`, `OVERLAP_SIZE` |
| `tool_settings.yaml` | Agent tool configurations | Tool-specific API keys and parameters |
| `prompt_settings.yaml` | Agent system prompts | Model-specific prompt templates |

**Configuration Loading:**

The `SettingsContainer` singleton loads and caches all configuration files. File modification timestamps are tracked, and settings are automatically reloaded when files change:

```python
# From settings/__init__.py
class SettingsContainer:
    basic_settings: BasicSettings
    model_settings: ApiModelSettings
    kb_settings: KBSettings
    tool_settings: ToolSettings
    prompt_settings: PromptSettings
```

### CLI Commands

The `chatchat` CLI provides commands for initialization, knowledge base management, and service startup:

```bash
# Initialize configuration and data directories
chatchat init

# Initialize or rebuild knowledge base
chatchat kb -r                          # Recreate all KBs
chatchat kb --recreate-vs               # Recreate vector stores

# Start services
chatchat start -a                       # Start API + WebUI
chatchat start --api-only               # API server only
chatchat start --webui-only             # WebUI only
```

**Sources:** [libs/chatchat-server/chatchat/cli.py:1-200](), [libs/chatchat-server/chatchat/settings/__init__.py:1-100](), [README.md:171-193]()

### Docker Deployment

Chatchat provides multi-architecture Docker images with automated CI/CD:

```yaml
# docker-compose.yaml structure
services:
  xinference:
    image: xprobe/xinference:latest
    ports:
      - "9997:9997"
    volumes:
      - ./xinference:/root/.xinference
    runtime: nvidia                     # GPU support
  
  chatchat:
    image: chatimage/chatchat:0.3.1.3
    ports:
      - "7861:7861"                     # API
      - "8501:8501"                     # WebUI
    depends_on:
      - xinference
    environment:
      - CHATCHAT_ROOT=/app/chatchat_data
    volumes:
      - ./chatchat_data:/app/chatchat_data
```

**Docker Image Features:**
- **Multi-platform**: Built for AMD64 and ARM64 architectures
- **Pre-initialized**: Includes default configuration and sample knowledge base
- **Automated builds**: GitHub Actions triggers on master branch push
- **Dual registry**: Docker Hub for global, Tencent CCR for China

**Sources:** [docker-compose.yaml:1-50](), [Dockerfile:1-100](), [README.md:304-314]()

## Key Differentiators

Langchain-Chatchat's key technical features include:

| Feature | Implementation | Benefit |
|---------|----------------|---------|
| **OpenAI API Compatibility** | All endpoints follow `/chat/completions` schema | Drop-in replacement for OpenAI SDK |
| **Configuration Hot-Reload** | YAML files monitored for changes | Zero-downtime configuration updates |
| **Multi-Vector Store** | Unified `KBService` abstraction | Switch between FAISS, Milvus, ES, PG without code changes |
| **Agent Optimization** | Custom implementations for GLM-3/4, Qwen | Better tool calling for Chinese models |
| **Model Platform Abstraction** | `MODEL_PLATFORMS` configuration | Load balancing across Xinference, Ollama, One API |
| **Temporary KB Support** | `memo_faiss_pool` for file-based chat | Ephemeral document Q&A without persistence |
| **Streaming Architecture** | SSE from agent → chat → API → WebUI | Real-time token-by-token updates |
| **MCP Integration** | `MultiServerMCPClient` for stdio/SSE | Connect to external tool servers |

**Sources:** [libs/chatchat-server/chatchat/server/agent/agent_factory/agents_registry.py:1-60](), [libs/chatchat-server/chatchat/settings/__init__.py:50-150](), [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/base.py:1-100]()

---

This overview provides the foundation for understanding Langchain-Chatchat's purpose and capabilities. For implementation details, proceed to the [System Architecture](#2) section or explore specific components based on your needs.

---

