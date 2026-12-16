# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-build.yaml](.github/workflows/docker-build.yaml)
- [README.md](README.md)
- [README_en.md](README_en.md)
- [docker/.dockerignore](docker/.dockerignore)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/data.tar.gz](docker/data.tar.gz)
- [docker/docker-compose.yaml](docker/docker-compose.yaml)
- [docs/install/README_docker.md](docs/install/README_docker.md)
- [libs/chatchat-server/README.md](libs/chatchat-server/README.md)
- [libs/chatchat-server/README_en.md](libs/chatchat-server/README_en.md)
- [libs/chatchat-server/chatchat/cli.py](libs/chatchat-server/chatchat/cli.py)

</details>



## Purpose and Scope

This document provides an overview of the initial setup process for Langchain-Chatchat, covering prerequisites, installation methods, configuration, and first run. It is designed to help new users get a working Chatchat system running quickly.

For step-by-step quick start instructions, see [Quick Start Guide](#2.1). For detailed installation options, see [Installation Methods](#2.2). For model backend configuration, see [Model Backend Setup](#2.3).

---

## Prerequisites

### Software Requirements

Langchain-Chatchat requires:

| Component | Requirement |
|-----------|-------------|
| **Python Version** | 3.8, 3.9, 3.10, or 3.11 |
| **Operating System** | Windows, macOS, or Linux (tested) |
| **Package Manager** | pip (recommended: use official PyPI or Tsinghua mirror) |
| **Virtual Environment** | Recommended: conda, venv, or virtualenv |

> **Important**: Install Chatchat in a separate virtual environment from model inference frameworks like Xinference to avoid dependency conflicts.

### Hardware Requirements

Starting from version 0.3.0, Chatchat supports multiple hardware configurations:

- **CPU**: Fully supported (no GPU required)
- **GPU**: NVIDIA GPUs with CUDA support
- **NPU**: Neural Processing Unit support
- **MPS**: Apple Metal Performance Shaders (macOS)

The actual hardware requirements depend on your chosen model deployment framework and models. See [Model Backend Setup](#2.3) for specific requirements.

**Sources:** [README.md:130-142]()

---

## Installation Overview

The Chatchat setup process follows a structured sequence that ensures all components are properly configured before first use.

### Getting Started Flow

```mermaid
flowchart TD
    Start["Start"] --> CheckPrereq["Verify Prerequisites<br/>Python 3.8-3.11<br/>Virtual Environment"]
    CheckPrereq --> InstallMethod{"Choose Installation<br/>Method"}
    
    InstallMethod -->|"Fastest"| PipInstall["pip install langchain-chatchat"]
    InstallMethod -->|"Production"| Docker["docker-compose up"]
    InstallMethod -->|"Development"| Source["git clone + poetry install"]
    
    PipInstall --> SetupBackend["Setup Model Backend<br/>Xinference/Ollama/etc."]
    Docker --> ConfigureDocker["Configure docker-compose.yaml<br/>Volume mounts"]
    Source --> SetupBackend
    
    SetupBackend --> LoadModels["Load Models<br/>LLM + Embedding"]
    ConfigureDocker --> LoadModels
    
    LoadModels --> SetEnv["Set Environment Variable<br/>export CHATCHAT_ROOT=/path"]
    
    SetEnv --> InitProject["chatchat init<br/>Creates data dirs<br/>Generates YAML configs"]
    
    InitProject --> EditConfig["Edit Configuration Files<br/>model_settings.yaml<br/>basic_settings.yaml<br/>kb_settings.yaml"]
    
    EditConfig --> InitKB["chatchat kb -r<br/>Initialize Knowledge Base"]
    
    InitKB --> StartServices["chatchat start -a<br/>Launch API + WebUI"]
    
    StartServices --> AccessUI["Access WebUI<br/>http://localhost:8501"]
    
    AccessUI --> End["Ready to Use"]
    
    style PipInstall fill:#e1f5ff
    style Docker fill:#fff4e1
    style Source fill:#f0fff0
    style InitProject fill:#ffe1e1
    style StartServices fill:#f0e1ff
```

**Sources:** [README.md:126-295](), [libs/chatchat-server/README.md:16-82]()

---

## Installation Methods

Chatchat offers three primary installation methods, each suited to different use cases:

### Installation Method Comparison

| Method | Best For | Pros | Cons |
|--------|----------|------|------|
| **pip** | Quick evaluation, single-machine deployment | Fast setup, easy updates | Requires manual model backend setup |
| **Docker** | Production deployment, reproducible environments | Isolated, pre-configured | Larger disk footprint, Docker knowledge needed |
| **Source** | Development, contribution, customization | Full code access, debugging | More complex setup, dependency management |

### pip Installation (Recommended for First-Time Users)

```bash
# Basic installation
pip install langchain-chatchat -U

# With Xinference support (includes extra dependencies)
pip install "langchain-chatchat[xinference]" -U
```

The CLI command `chatchat` becomes available after installation, providing access to initialization, knowledge base management, and service startup commands.

### Docker Installation

```bash
# Pull from Docker Hub
docker pull chatimage/chatchat:0.3.1.3-93e2c87-20240829

# Or pull from Tencent CCR (China mirror)
docker pull ccr.ccs.tencentyun.com/langchain-chatchat/chatchat:0.3.1.3-93e2c87-20240829
```

Docker deployment uses `docker-compose` to orchestrate Chatchat and Xinference services together. See [Installation Methods](#2.2) for complete Docker setup instructions.

### Source Installation

```bash
git clone https://github.com/chatchat-space/Langchain-Chatchat.git
cd Langchain-Chatchat/libs/chatchat-server
poetry install --with lint,test -E xinference
```

Source installation requires Poetry for dependency management. This method is recommended for developers who need to modify or extend Chatchat.

For detailed instructions for each method, see [Installation Methods](#2.2).

**Sources:** [README.md:136-158](), [docker/docker-compose.yaml:1-37](), [docker/Dockerfile:1-43]()

---

## Configuration System

Chatchat uses a YAML-based configuration system that allows runtime updates without service restarts. Understanding this system is essential for proper setup.

### Configuration Architecture

```mermaid
graph TB
    subgraph "Environment Setup"
        EnvVar["Environment Variable<br/>CHATCHAT_ROOT<br/>(optional, defaults to current dir)"]
    end
    
    subgraph "Initialization Command"
        InitCmd["chatchat init<br/>libs/chatchat-server/chatchat/cli.py:init()"]
    end
    
    subgraph "Generated Directory Structure"
        DataDirs["Data Directories<br/>knowledge_base/<br/>logs/<br/>media/<br/>temp/"]
        SampleKB["samples/ Knowledge Base<br/>Copied from package"]
        ConfigFiles["YAML Configuration Files"]
    end
    
    subgraph "Configuration Files"
        BasicYAML["basic_settings.yaml<br/>Paths, logging, server settings"]
        ModelYAML["model_settings.yaml<br/>LLM, embedding, platform configs"]
        KBYAML["kb_settings.yaml<br/>Vector store, chunking params"]
        ToolYAML["tool_settings.yaml<br/>Tool enable/disable, API keys"]
        PromptYAML["prompt_settings.yaml<br/>Model-specific prompts"]
    end
    
    subgraph "Runtime System"
        Settings["SettingsContainer<br/>Singleton, auto-reload"]
        Services["API Server + WebUI<br/>Read configs on startup"]
    end
    
    EnvVar --> InitCmd
    InitCmd --> DataDirs
    InitCmd --> SampleKB
    InitCmd --> ConfigFiles
    
    ConfigFiles --> BasicYAML
    ConfigFiles --> ModelYAML
    ConfigFiles --> KBYAML
    ConfigFiles --> ToolYAML
    ConfigFiles --> PromptYAML
    
    BasicYAML --> Settings
    ModelYAML --> Settings
    KBYAML --> Settings
    ToolYAML --> Settings
    PromptYAML --> Settings
    
    Settings --> Services
    
    style InitCmd fill:#ffe1e1
    style ConfigFiles fill:#fff9e6
    style Settings fill:#e1f5ff
```

### Key Configuration Files

After running `chatchat init`, these YAML files are created in `CHATCHAT_ROOT`:

1. **basic_settings.yaml**: Core paths and server configuration
   - `CHATCHAT_ROOT`: Root data directory
   - `KB_ROOT_PATH`: Knowledge base storage location
   - `DEFAULT_BIND_HOST`: Server listening address (default: 127.0.0.1)
   - `LOG_PATH`: Log file directory

2. **model_settings.yaml**: Model platform and model selection
   - `DEFAULT_LLM_MODEL`: Default language model name
   - `DEFAULT_EMBEDDING_MODEL`: Default embedding model name
   - `MODEL_PLATFORMS`: List of model platform configurations (API endpoints, keys)

3. **kb_settings.yaml**: Knowledge base behavior
   - `DEFAULT_VS_TYPE`: Vector store type (faiss, milvus, es, pg)
   - `CHUNK_SIZE`: Text splitting chunk size (default: 250)
   - `OVERLAP_SIZE`: Chunk overlap size (default: 50)

4. **tool_settings.yaml**: Tool availability and API configurations
   - Tool-specific API keys and endpoints
   - Enable/disable individual tools

5. **prompt_settings.yaml**: System prompts and templates
   - Model-specific prompt templates
   - Agent system messages

The configuration system supports hot-reload, so changes to YAML files take effect automatically without restarting services.

**Sources:** [README.md:170-229](), [libs/chatchat-server/chatchat/cli.py:37-77]()

---

## Initialization Process

The `chatchat init` command performs several critical setup operations. Understanding these steps helps troubleshoot initialization issues.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant User
    participant CLI as chatchat CLI<br/>cli.py:init()
    participant Settings as SettingsContainer
    participant FS as File System
    participant DB as SQLite Database
    
    User->>CLI: chatchat init [options]
    
    Note over CLI: Parse options:<br/>--xinference-endpoint<br/>--llm-model<br/>--embed-model<br/>--recreate-kb
    
    CLI->>Settings: Settings.basic_settings.make_dirs()
    Settings->>FS: Create data directories
    FS-->>Settings: Directories created
    
    Note over FS: Creates:<br/>- knowledge_base/<br/>- logs/<br/>- media/<br/>- temp/<br/>- nltk_data/
    
    CLI->>FS: Copy samples knowledge base
    Note over FS: shutil.copytree(<br/>  PACKAGE_ROOT/data/knowledge_base/samples,<br/>  KB_ROOT_PATH/samples)
    FS-->>CLI: Samples copied
    
    CLI->>DB: create_tables()
    Note over DB: Initialize knowledge_base_info,<br/>knowledge_file, file_doc tables
    DB-->>CLI: Tables created
    
    CLI->>Settings: Update model settings<br/>(if options provided)
    
    CLI->>FS: Settings.createl_all_templates()
    Note over FS: Generate YAML files:<br/>- basic_settings.yaml<br/>- model_settings.yaml<br/>- kb_settings.yaml<br/>- tool_settings.yaml<br/>- prompt_settings.yaml
    FS-->>CLI: YAML configs created
    
    CLI->>Settings: Settings.set_auto_reload(True)
    
    alt --recreate-kb flag set
        CLI->>CLI: folder2db(kb_names, mode="recreate_vs")
        Note over CLI: Process documents<br/>Generate embeddings<br/>Build vector store
        CLI-->>User: Knowledge base initialized
    else No --recreate-kb flag
        CLI-->>User: Init complete<br/>(run 'chatchat kb -r' next)
    end
```

### Command Options

The `chatchat init` command accepts the following options:

```bash
chatchat init [OPTIONS]

Options:
  -x, --xinference-endpoint  Specify Xinference API endpoint (default: http://127.0.0.1:9997/v1)
  -l, --llm-model           Specify default LLM model (default: glm4-chat)
  -e, --embed-model         Specify default embedding model (default: bge-large-zh-v1.5)
  -r, --recreate-kb         Also rebuild knowledge base (requires embed model running)
  -k, --kb-names            Knowledge base names to rebuild (default: samples)
```

### Critical Initialization Steps

1. **Directory Creation**: [libs/chatchat-server/chatchat/cli.py:48-49]()
   - Creates `knowledge_base/`, `logs/`, `media/`, `temp/`, `nltk_data/` directories

2. **Sample Knowledge Base**: [libs/chatchat-server/chatchat/cli.py:50-52]()
   - Copies pre-built sample KB from package to data directory
   - Provides immediate content for testing

3. **Database Initialization**: [libs/chatchat-server/chatchat/cli.py:53-54]()
   - Creates SQLite database with schemas for KB metadata
   - Tables: `knowledge_base_info`, `knowledge_file`, `file_doc`

4. **Configuration Generation**: [libs/chatchat-server/chatchat/cli.py:63-66]()
   - Generates all YAML configuration files with default values
   - Can be modified after initialization

**Sources:** [libs/chatchat-server/chatchat/cli.py:21-77](), [README.md:170-196]()

---

## Model Backend Setup

Before starting Chatchat services, you must have a model inference framework running with loaded models. Chatchat acts as an orchestration layer that calls these backends via OpenAI-compatible APIs.

### Model Backend Requirements

```mermaid
graph LR
    subgraph "Chatchat Layer"
        API["Chatchat API Server<br/>Port 7861"]
        WebUI["Chatchat WebUI<br/>Port 8501"]
    end
    
    subgraph "Model Inference Layer<br/>(Required, runs separately)"
        Xinference["Xinference<br/>Port 9997<br/>Local or remote"]
        Ollama["Ollama<br/>Port 11434<br/>GGUF models"]
        OneAPI["One API<br/>Proxy for cloud APIs"]
        Other["LocalAI, FastChat<br/>Other backends"]
    end
    
    subgraph "Models<br/>(Must be loaded before Chatchat starts)"
        LLM["LLM Model<br/>e.g., glm4-chat, qwen2-instruct"]
        Embedding["Embedding Model<br/>e.g., bge-large-zh-v1.5"]
    end
    
    API -.->|"OpenAI-compatible API calls"| Xinference
    API -.->|"OpenAI-compatible API calls"| Ollama
    API -.->|"OpenAI-compatible API calls"| OneAPI
    API -.->|"OpenAI-compatible API calls"| Other
    
    Xinference --> LLM
    Xinference --> Embedding
    Ollama --> LLM
    Ollama --> Embedding
    OneAPI --> LLM
    OneAPI --> Embedding
    
    WebUI --> API
    
    style API fill:#fff4e1
    style WebUI fill:#e1f5ff
    style LLM fill:#ffe1e1
    style Embedding fill:#f0fff0
```

### Required Models

At minimum, you must load:

1. **One LLM (Large Language Model)**: For chat and reasoning
   - Examples: glm4-chat, qwen2-instruct, llama3
   - Configured in `model_settings.yaml` as `DEFAULT_LLM_MODEL`

2. **One Embedding Model**: For knowledge base vectorization
   - Examples: bge-large-zh-v1.5, text-embedding-3-small
   - Configured in `model_settings.yaml` as `DEFAULT_EMBEDDING_MODEL`

### Configuration in model_settings.yaml

After models are loaded in your backend, update `model_settings.yaml`:

```yaml
# Select which models to use by default
DEFAULT_LLM_MODEL: qwen2-instruct
DEFAULT_EMBEDDING_MODEL: bge-large-zh-v1.5

# Configure platform connection
MODEL_PLATFORMS:
  - platform_name: xinference
    platform_type: xinference
    api_base_url: http://127.0.0.1:9997/v1
    api_key: EMPTY
    api_concurrencies: 5
    llm_models:
      - qwen2-instruct
      - glm4-chat
    embed_models:
      - bge-large-zh-v1.5
    image_models: []
    reranking_models: []
    speech2text_models: []
    tts_models: []
```

For detailed model backend setup instructions, see [Model Backend Setup](#2.3).

**Sources:** [README.md:154-168](), [README.md:200-212]()

---

## Knowledge Base Initialization

After configuring models, initialize the knowledge base to enable RAG (Retrieval-Augmented Generation) functionality.

### Knowledge Base Initialization Command

```bash
# Initialize default 'samples' knowledge base
chatchat kb -r

# Initialize with specific embedding model
chatchat kb -r --embed-model=bge-large-zh-v1.5

# Initialize specific knowledge bases
chatchat kb -r --kb-names=samples,custom_kb
```

### What Happens During KB Initialization

```mermaid
flowchart TD
    Start["chatchat kb -r"] --> LoadSettings["Load Settings<br/>KB_ROOT_PATH<br/>DEFAULT_VS_TYPE<br/>Embedding model"]
    
    LoadSettings --> ScanKB["Scan knowledge_base/ directory<br/>Find all document files"]
    
    ScanKB --> ProcessDocs["For each document:"]
    
    ProcessDocs --> LoadDoc["Load with appropriate loader<br/>PDF, DOCX, TXT, MD, etc."]
    
    LoadDoc --> SplitText["Split into chunks<br/>CHUNK_SIZE=250<br/>OVERLAP_SIZE=50"]
    
    SplitText --> Enhance["Enhance (optional)<br/>zh_title_enhance<br/>Add metadata"]
    
    Enhance --> Embed["Generate embeddings<br/>Call embedding model API"]
    
    Embed --> Store["Store in vector database<br/>FAISS/Milvus/ES/PG"]
    
    Store --> UpdateDB["Update metadata database<br/>knowledge_file table<br/>file_doc table"]
    
    UpdateDB --> NextDoc{"More documents?"}
    NextDoc -->|Yes| ProcessDocs
    NextDoc -->|No| Complete["Initialization complete<br/>Display summary stats"]
    
    Complete --> End["Knowledge base ready"]
    
    style Start fill:#ffe1e1
    style Embed fill:#f0fff0
    style Store fill:#e1f5ff
    style Complete fill:#fff9e6
```

### Successful Initialization Output

```text
----------------------------------------------------------------------------------------------------
知识库名称      ：samples
知识库类型      ：faiss
向量模型：      ：bge-large-zh-v1.5
知识库路径      ：/root/chatchat_data/knowledge_base/samples
文件总数量      ：47
入库文件数      ：42
知识条目数      ：740
用时            ：0:02:29.701002
----------------------------------------------------------------------------------------------------

总计用时        ：0:02:33.414425
```

**Warning**: Ensure your embedding model is loaded and accessible before running `chatchat kb -r`. Otherwise, the command will fail with connection errors.

**Sources:** [README.md:229-257](), [libs/chatchat-server/chatchat/cli.py:69-76]()

---

## Starting Services

Once configuration and knowledge base initialization are complete, start the Chatchat services.

### Service Startup Command

```bash
# Start all services (API + WebUI)
chatchat start -a

# Or use the shorthand
chatchat -a
```

### What Gets Started

The `chatchat start -a` command launches two services:

1. **API Server**: FastAPI backend on port 7861 (configurable)
   - REST API endpoints for chat, knowledge base, tools
   - OpenAI-compatible `/chat/completions` endpoint
   - Server-Sent Events (SSE) streaming support

2. **WebUI Server**: Streamlit frontend on port 8501 (configurable)
   - Chat interface with tool selection
   - Knowledge base management UI
   - MCP connection management
   - Multi-session support

### Service Ports and Access

| Service | Default Port | Access URL | Configurable In |
|---------|--------------|------------|-----------------|
| API Server | 7861 | http://localhost:7861 | `basic_settings.yaml`: `API_SERVER_PORT` |
| WebUI | 8501 | http://localhost:8501 | `basic_settings.yaml`: `WEBUI_SERVER_PORT` |

### Changing Bind Address

By default, services bind to `127.0.0.1` (localhost only). To allow external access:

1. Edit `basic_settings.yaml`:
   ```yaml
   DEFAULT_BIND_HOST: 0.0.0.0  # Changed from 127.0.0.1
   ```

2. Restart services

This is necessary when running on remote servers or in containerized environments.

### Successful Startup

After successful startup:
- Browser window automatically opens to `http://localhost:8501`
- API documentation available at `http://localhost:7861/docs`
- Both services log to `{CHATCHAT_ROOT}/logs/`

**Sources:** [README.md:279-295](), [libs/chatchat-server/chatchat/cli.py:79-80](), [libs/chatchat-server/README.md:72-82]()

---

## Troubleshooting Common Issues

### Cannot Access WebUI from Remote Machine

**Problem**: WebUI only accessible from localhost, not from other machines.

**Solution**: Change `DEFAULT_BIND_HOST` to `0.0.0.0` in `basic_settings.yaml`:

```yaml
DEFAULT_BIND_HOST: 0.0.0.0
```

### Knowledge Base Initialization Fails

**Problem**: `chatchat kb -r` hangs or fails with connection errors.

**Solutions**:
1. **Verify embedding model is running**: Check your model backend (Xinference/Ollama) has the embedding model loaded
2. **Check model name matches**: Ensure `DEFAULT_EMBEDDING_MODEL` in `model_settings.yaml` matches the loaded model name
3. **Test embedding endpoint**: Use curl or browser to verify `http://localhost:9997/v1/embeddings` is accessible

### Windows: Knowledge Base Hangs During Creation

**Problem**: On Windows, adding files to knowledge base causes process to hang.

**Solution**: This is a known issue with `python-magic-bin`. Fix with:

```bash
pip uninstall python-magic-bin
# Check the version that was uninstalled
pip install 'python-magic-bin=={version}'
```

Then retry knowledge base initialization.

### Dependency Conflicts

**Problem**: Installing Chatchat breaks Xinference or vice versa.

**Solution**: Always install in separate virtual environments:

```bash
# Environment 1: Xinference
conda create -n xinference python=3.11
conda activate xinference
pip install xinference

# Environment 2: Chatchat  
conda create -n chatchat python=3.11
conda activate chatchat
pip install langchain-chatchat
```

**Sources:** [README.md:290-293](), [README.md:260-277](), [README.md:166-168]()

---

## Next Steps

After successfully starting Chatchat, explore these areas:

1. **Use the Chat Interface**: Access the WebUI at `http://localhost:8501`
   - Try chatting with the LLM
   - Enable tools (knowledge base search, internet search)
   - Upload files for temporary file-based chat

2. **Explore the API**: Access API documentation at `http://localhost:7861/docs`
   - OpenAI-compatible chat endpoint
   - Knowledge base management endpoints
   - Tool and MCP endpoints

3. **Manage Knowledge Bases**: See [Knowledge Base System](#5)
   - Create custom knowledge bases
   - Add/remove documents
   - Configure different vector stores

4. **Configure Agents**: See [Agent and Tool System](#4)
   - Enable different agent types
   - Add custom tools
   - Set up MCP connections for external tools

5. **Deploy to Production**: See [Deployment](#7)
   - Docker deployment with docker-compose
   - GPU configuration for Xinference
   - Volume management for persistence

**Sources:** [README.md:279-295]()

---

# Page: Quick Start Guide

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-build.yaml](.github/workflows/docker-build.yaml)
- [README.md](README.md)
- [README_en.md](README_en.md)
- [docker/.dockerignore](docker/.dockerignore)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/data.tar.gz](docker/data.tar.gz)
- [docker/docker-compose.yaml](docker/docker-compose.yaml)
- [docs/install/README_docker.md](docs/install/README_docker.md)
- [libs/chatchat-server/README.md](libs/chatchat-server/README.md)
- [libs/chatchat-server/README_en.md](libs/chatchat-server/README_en.md)
- [libs/chatchat-server/chatchat/cli.py](libs/chatchat-server/chatchat/cli.py)

</details>



This page provides step-by-step instructions for the fastest way to get Langchain-Chatchat up and running, from installation to launching your first knowledge base Q&A application. This guide uses pip installation and assumes minimal configuration for a local development setup.

For production Docker-based deployment, see [Docker Deployment](#3.2). For development setup with source code, see [Development Environment Setup](#3.3). For detailed configuration options, refer to [Configuration System](#2.1) and [Configuration Reference](#6).

---

## Prerequisites

### Software Requirements

Langchain-Chatchat supports the following Python environments:

| Requirement | Supported Versions |
|-------------|-------------------|
| Python | 3.8, 3.9, 3.10, 3.11 (excluding 3.9.7) |
| Operating Systems | Windows, macOS, Linux |
| Package Manager | pip (official PyPI or Tsinghua mirror recommended) |

**Sources:** [README.md:130-142](), [libs/chatchat-server/pyproject.toml:16]()

### Hardware Requirements

Starting from version 0.3.0, Langchain-Chatchat delegates model inference to external frameworks, allowing deployment across diverse hardware:

| Hardware Type | Support | Notes |
|--------------|---------|-------|
| CPU | ✅ | Supported via Xinference, Ollama, LocalAI |
| GPU (NVIDIA) | ✅ | Recommended for production workloads |
| GPU (AMD) | ✅ | Via compatible frameworks |
| Apple Silicon (MPS) | ✅ | Native support through Ollama, Xinference |
| NPU | ✅ | Framework-dependent |

**Note:** The application itself is lightweight. Resource requirements depend primarily on the chosen model inference framework and models.

**Sources:** [README.md:132-134](), [README_en.md:136-141]()

---

## Quick Start Process Overview

The following diagram illustrates the complete quick start workflow, mapping to CLI commands and code entities:

```mermaid
flowchart TD
    Start["Start"] --> InstallCheck["Check Prerequisites<br/>Python 3.8-3.11"]
    InstallCheck --> InstallPkg["pip install langchain-chatchat<br/>or langchain-chatchat[xinference]"]
    InstallPkg --> VenvSep["Create Separate Virtualenv<br/>for Model Framework"]
    
    VenvSep --> SetupModel["Start Model Framework<br/>xinference-local -H 0.0.0.0<br/>or ollama serve"]
    SetupModel --> LoadModels["Load Models in Framework<br/>LLM + Embedding"]
    
    LoadModels --> SetRoot["export CHATCHAT_ROOT<br/>(optional)"]
    SetRoot --> InitDir["chatchat init<br/>Calls Settings.createl_all_templates()"]
    InitDir --> ConfigFiles["Edit YAML Files<br/>model_settings.yaml<br/>basic_settings.yaml"]
    
    ConfigFiles --> InitKB["chatchat kb -r<br/>Calls folder2db()"]
    InitKB --> StartApp["chatchat start -a<br/>Starts api_start() + webui_start()"]
    
    StartApp --> AccessUI["Access http://127.0.0.1:8501<br/>dialogue_page rendered"]
    AccessUI --> End["Ready to Use"]
    
    SetupModel -.->|OpenAI-compatible API| XinferenceAPI["Xinference API<br/>http://127.0.0.1:9997/v1"]
    StartApp -.->|FastAPI routes| APIServer["API Server<br/>Port 7861<br/>chat_routes, kb_routes"]
    StartApp -.->|Streamlit app| WebUI["WebUI Server<br/>Port 8501<br/>webui/dialogue.py"]
    
    style InstallPkg fill:#e1f5ff
    style VenvSep fill:#ffe1e1
    style InitDir fill:#e1f5ff
    style InitKB fill:#e1f5ff
    style StartApp fill:#e1f5ff
```

**Sources:** [README.md:126-295](), [libs/chatchat-server/chatchat/cli.py:16-85](), [docker/docker-compose.yaml:3-37]()

---

## Step 1: Install Langchain-Chatchat

Install the Langchain-Chatchat package from PyPI:

```bash
pip install langchain-chatchat -U
```

### Optional: Install with Xinference Support

If you plan to use Xinference as your model framework, install with additional dependencies:

```bash
pip install "langchain-chatchat[xinference]" -U
```

### Version Information

The current stable version can be found in [libs/chatchat-server/chatchat/__init__.py:1](), which defines `__version__ = "0.3.1.3"`.

**Sources:** [README.md:138-152](), [libs/chatchat-server/pyproject.toml:2-3]()

---

## Step 2: Setup Model Inference Framework

Langchain-Chatchat delegates all model inference to external frameworks. The application communicates with these frameworks via OpenAI-compatible APIs defined in `MODEL_PLATFORMS` configuration.

### Supported Model Frameworks

| Framework | Model Types Supported | API Compatibility | Installation |
|-----------|----------------------|-------------------|--------------|
| **Xinference** | LLM, Embedding, Rerank, Vision, Audio, Text-to-Image | OpenAI `/v1/*` | [Xinference Docs](https://inference.readthedocs.io/zh-cn/latest/getting_started/installation.html) |
| **Ollama** | LLM, Vision, Text-to-Image | OpenAI `/v1/*` | [Ollama Docs](https://github.com/ollama/ollama) |
| **LocalAI** | LLM, Embedding, Vision, Audio | OpenAI `/v1/*` | [LocalAI Docs](https://localai.io/) |
| **FastChat** | LLM, Vision | OpenAI `/v1/*` | [FastChat Docs](https://github.com/lm-sys/FastChat) |
| **One API** | Aggregated cloud APIs | OpenAI `/v1/*` | [One API Docs](https://github.com/songquanpeng/one-api) |

**Framework Architecture:**

```mermaid
graph TB
    subgraph ChatchatEnv["Chatchat Environment<br/>(Python 3.8-3.11)"]
        ChatchatApp["chatchat CLI<br/>libs/chatchat-server/chatchat/cli.py"]
        Settings["Settings.model_settings.MODEL_PLATFORMS"]
        ModelClient["OpenAI Client<br/>Configured from api_base_url"]
    end
    
    subgraph ModelEnv["Model Framework Environment<br/>(Separate virtualenv)"]
        XinferenceServer["xinference-local<br/>Port 9997<br/>Command: xinference-local -H 0.0.0.0"]
        LoadedModels["Loaded Models<br/>LLM: qwen1.5-chat<br/>Embed: bge-large-zh-v1.5"]
    end
    
    ChatchatApp --> Settings
    Settings --> ModelClient
    ModelClient -->|"HTTP POST /v1/chat/completions<br/>HTTP POST /v1/embeddings"| XinferenceServer
    XinferenceServer --> LoadedModels
    
    Note1["⚠️ Keep in separate<br/>virtualenvs to avoid<br/>dependency conflicts"]
    
    ChatchatEnv -.-> Note1
    ModelEnv -.-> Note1
```

### Example: Setting up Xinference

1. **Create separate virtual environment**:
   ```bash
   # Using conda
   conda create -n xinference python=3.10
   conda activate xinference
   
   # Install Xinference
   pip install "xinference[all]"
   ```

2. **Start Xinference server**:
   ```bash
   xinference-local --host 0.0.0.0 --port 9997
   ```
   
   Access the web UI at `http://localhost:9997` to verify it's running.

3. **Launch required models** via web UI or CLI:
   ```bash
   # Launch LLM (required)
   xinference launch --model-name qwen1.5-chat --size-in-billions 7 --model-format pytorch
   
   # Launch embedding model (required)
   xinference launch --model-name bge-large-zh-v1.5 --model-type embedding
   ```

4. **Verify models are running**:
   ```bash
   curl http://localhost:9997/v1/models
   ```

**Critical:** Xinference and Chatchat must be in separate Python environments. Mixing dependencies (especially `xinference-client`) can cause bugs like file upload failures.

**Sources:** [README.md:154-169](), [README.md:99-115](), [README.md:33-35](), [docker/docker-compose.yaml:3-26]()

---

## Step 3: Initialize Project Configuration

### 3.1 Set Root Directory (Optional)

Define where Chatchat stores configuration and data files:

```bash
# Linux/macOS
export CHATCHAT_ROOT=/path/to/chatchat_data

# Windows
set CHATCHAT_ROOT=C:\path\to\chatchat_data
```

If not set, the current directory is used.

**Sources:** [README.md:174-184]()

### 3.2 Run Initialization Command

Execute the initialization command to create the directory structure and default configuration files:

```bash
chatchat init
```

This command performs the following operations:

1. Creates data directory structure:
   - `data/knowledge_base/` - Knowledge base storage
   - `data/logs/` - Application logs
   - `data/temp/` - Temporary files
   - `data/media/` - Media files
   - `data/nltk_data/` - NLTK data

2. Copies sample knowledge base to `data/knowledge_base/samples/`

3. Generates default YAML configuration files:
   - `basic_settings.yaml` - Basic paths and logging
   - `model_settings.yaml` - Model platform configuration
   - `kb_settings.yaml` - Knowledge base settings
   - `prompt_settings.yaml` - Model-specific prompts
   - `tool_settings.yaml` - Agent tool configuration

**Sources:** [README.md:186-196]()

### 3.3 Directory Structure After Initialization

```mermaid
graph TB
    Root["CHATCHAT_ROOT/"] --> Data["data/"]
    Root --> Config["Config Files (YAML)"]
    
    Data --> KB["knowledge_base/"]
    Data --> Logs["logs/"]
    Data --> Temp["temp/"]
    Data --> Media["media/"]
    Data --> NLTK["nltk_data/"]
    
    KB --> Samples["samples/<br/>(Sample KB)"]
    KB --> InfoDB["info.db<br/>(SQLite metadata)"]
    
    Samples --> Content["content/<br/>(Source documents)"]
    Samples --> VectorStore["vector_store/<br/>(FAISS indices)"]
    
    Config --> BasicYAML["basic_settings.yaml"]
    Config --> ModelYAML["model_settings.yaml"]
    Config --> KBYAML["kb_settings.yaml"]
    Config --> PromptYAML["prompt_settings.yaml"]
    Config --> ToolYAML["tool_settings.yaml"]
```

**Sources:** [README.md:193-196](), [.gitignore:6-9]()

---

## Step 4: Configure Model Integration

Edit the generated `model_settings.yaml` to connect Chatchat to your model inference framework.

### 4.1 Configure Default Models

Specify which models to use by default:

```yaml
# Default LLM for chat
DEFAULT_LLM_MODEL: qwen1.5-chat

# Default embedding model for vectorization
DEFAULT_EMBEDDING_MODEL: bge-large-zh-v1.5

# Agent-capable model (optional, defaults to DEFAULT_LLM_MODEL)
Agent_MODEL: qwen1.5-chat
```

### 4.2 Configure Model Platforms

Edit `model_settings.yaml` to add your model framework endpoints in the `MODEL_PLATFORMS` list. Each `PlatformConfig` entry requires:

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `platform_name` | str | Unique identifier | `"xinference"` |
| `platform_type` | str | Framework type | `"xinference"` |
| `api_base_url` | str | OpenAI-compatible endpoint | `"http://127.0.0.1:9997/v1"` |
| `api_key` | str | Authentication key | `"EMPTY"` (for local Xinference) |
| `api_concurrencies` | int | Max concurrent requests | `5` |
| `llm_models` | List[str] | Available LLM models | `["qwen1.5-chat"]` |
| `embed_models` | List[str] | Available embedding models | `["bge-large-zh-v1.5"]` |
| `image_models` | List[str] | Available image generation models | `[]` |
| `reranking_models` | List[str] | Available reranking models | `[]` |

**Example configuration for Xinference:**

```yaml
MODEL_PLATFORMS:
  - platform_name: xinference
    platform_type: xinference
    api_base_url: http://127.0.0.1:9997/v1
    api_key: EMPTY
    api_concurrencies: 5
    llm_models:
      - qwen1.5-chat
      - glm4-chat
    embed_models:
      - bge-large-zh-v1.5
    image_models: []
    reranking_models: []
    speech2text_models: []
    tts_models: []
```

**Multi-platform load balancing:**

You can configure multiple platforms serving the same models. The system automatically balances load:

```yaml
MODEL_PLATFORMS:
  - platform_name: xinference-1
    platform_type: xinference
    api_base_url: http://127.0.0.1:9997/v1
    llm_models: [qwen1.5-chat]
    
  - platform_name: ollama-1
    platform_type: ollama
    api_base_url: http://127.0.0.1:11434/v1
    llm_models: [qwen1.5-chat]  # Same model, different platform
```

When `qwen1.5-chat` is requested, the system will automatically distribute requests across both platforms.

**Sources:** [README.md:198-227](), [README.md:200-212]()

### 4.3 Model Platform Communication Flow

```mermaid
sequenceDiagram
    participant ChatAPI as "chat() function<br/>chatchat/server/chat/chat.py"
    participant Settings as "Settings.model_settings"
    participant ModelFactory as "create_models_from_config()"
    participant OpenAIClient as "OpenAI Client"
    participant XF as "Xinference Server<br/>localhost:9997/v1"
    participant OL as "Ollama Server<br/>localhost:11434/v1"
    
    ChatAPI->>Settings: Get MODEL_PLATFORMS
    Settings-->>ChatAPI: List[PlatformConfig]
    
    ChatAPI->>ModelFactory: create_models_from_config(model_name)
    
    ModelFactory->>ModelFactory: Find platforms with model<br/>Filter by llm_models list
    Note over ModelFactory: Finds both Xinference<br/>and Ollama serve qwen1.5-chat
    
    ModelFactory->>OpenAIClient: Create client(api_base=XF)
    ModelFactory->>OpenAIClient: Create client(api_base=OL)
    ModelFactory-->>ChatAPI: List of configured clients
    
    ChatAPI->>OpenAIClient: chat.completions.create()<br/>model="qwen1.5-chat"
    OpenAIClient->>XF: POST /v1/chat/completions<br/>(Load balanced selection)
    XF-->>OpenAIClient: Stream chunks
    OpenAIClient-->>ChatAPI: Stream response
    
    ChatAPI->>OpenAIClient: embeddings.create()<br/>model="bge-large-zh-v1.5"
    OpenAIClient->>XF: POST /v1/embeddings
    XF-->>OpenAIClient: Vector array
    OpenAIClient-->>ChatAPI: Embedding vectors
```

**Key code entities:**
- `Settings.model_settings.MODEL_PLATFORMS` - Platform configuration list
- `create_models_from_config()` - Factory that instantiates OpenAI clients
- Platform selection uses `api_base_url` to route to correct framework

**Sources:** [README.md:154-169](), [README.md:200-212]()

---

## Step 5: Initialize Knowledge Base

After configuring your models, initialize the sample knowledge base to create vector indices.

### Prerequisites Checklist

- ✅ Model inference framework (e.g., Xinference) is running
- ✅ Embedding model (e.g., `bge-large-zh-v1.5`) is loaded and accessible
- ✅ `model_settings.yaml` has correct `DEFAULT_EMBEDDING_MODEL` configuration
- ✅ Can successfully call: `curl http://localhost:9997/v1/models`

### Run Initialization

```bash
chatchat kb -r
```

**What this command does** (calls `folder2db()` in [libs/chatchat-server/chatchat/init_database.py]()):

1. **Scans documents** in `KB_ROOT_PATH/samples/content/`
2. **Loads documents** using `UnstructuredFileLoader` for each file type:
   - PDF → Extracts text and metadata
   - DOCX → Parses Word documents
   - TXT, MD → Direct text loading
   - And 40+ other formats
3. **Splits into chunks** using configured strategy:
   - `CHUNK_SIZE`: Default 250 characters
   - `OVERLAP_SIZE`: Default 50 characters  
   - Configured in `kb_settings.yaml`
4. **Generates embeddings** by calling embedding model API:
   ```
   POST http://localhost:9997/v1/embeddings
   {
     "model": "bge-large-zh-v1.5",
     "input": ["chunk text 1", "chunk text 2", ...]
   }
   ```
5. **Creates vector store** (default FAISS):
   - Saves to `KB_ROOT_PATH/samples/vector_store/bge-large-zh-v1.5/`
   - Files: `index.faiss`, `index.pkl`
6. **Updates metadata** in SQLite (`info.db`):
   - `knowledge_base` table
   - `knowledge_file` table

### Expected Output

```text
----------------------------------------------------------------------------------------------------
知识库名称      ：samples
知识库类型      ：faiss
向量模型：      ：bge-large-zh-v1.5
知识库路径      ：/root/anaconda3/envs/chatchat/lib/python3.11/site-packages/chatchat/data/knowledge_base/samples
文件总数量      ：47
入库文件数      ：42
知识条目数      ：740
用时            ：0:02:29.701002
----------------------------------------------------------------------------------------------------

总计用时        ：0:02:33.414425
```

### Knowledge Base CLI Options

View additional CLI options:

```bash
chatchat kb --help
```

**Common operations:**
```bash
# Recreate knowledge base (delete and rebuild)
chatchat kb -r

# Recreate with specific embedding model
chatchat kb -r --embed-model text-embedding-3-small

# Recreate specific knowledge bases (comma-separated)
chatchat kb -r --kb-names samples,my-kb

# List all knowledge bases
chatchat kb --list
```

Implemented in [libs/chatchat-server/chatchat/cli.py:79-80]() which calls `kb_main` from `init_database.py`.

**Sources:** [README.md:229-257](), [libs/chatchat-server/chatchat/cli.py:33-36](), [libs/chatchat-server/chatchat/cli.py:69-73]()

### Common Issue: Windows Hanging on Document Processing

**Symptom:** The process hangs when loading documents, typically when importing `unstructured.partition.auto`.

**Solution:**

```bash
pip uninstall python-magic-bin
# Note the version that was uninstalled
pip install 'python-magic-bin=={version}'
```

Then re-run `chatchat kb -r`.

**Sources:** [README.md:264-276]()

---

## Step 6: Start the Application

Launch both the API server and WebUI:

```bash
chatchat start -a
```

**Command implementation** ([libs/chatchat-server/chatchat/cli.py:79]()):
```python
main.add_command(startup_main, "start")
```

The `startup_main` function from `chatchat/startup.py` starts services:

### Service Ports

| Service | Default Port | Code Reference | URL |
|---------|--------------|----------------|-----|
| FastAPI API Server | 7861 | `Settings.basic_settings.API_SERVER_PORT` | `http://127.0.0.1:7861` |
| Streamlit WebUI | 8501 | `Settings.basic_settings.WEBUI_SERVER_PORT` | `http://127.0.0.1:8501` |

### Startup Process with Code Entities

```mermaid
sequenceDiagram
    participant CLI as "chatchat start -a<br/>cli.py"
    participant Startup as "startup_main()<br/>startup.py"
    participant Settings as "Settings.load_all()"
    participant API as "api_start()<br/>FastAPI app"
    participant WebUI as "webui_start()<br/>Streamlit"
    participant Models as "Model Platforms<br/>via OpenAI clients"
    participant VectorDB as "FAISS/Milvus/ES<br/>Vector stores"
    
    CLI->>Startup: Execute startup_main
    Startup->>Settings: Load all YAML configs
    Settings-->>Startup: basic_settings<br/>model_settings<br/>kb_settings
    
    Startup->>API: Launch api_start()
    activate API
    Note over API: Loads routes:<br/>chat_routes<br/>kb_routes<br/>mcp_routes<br/>server_routes
    
    API->>Models: Test connectivity<br/>list_models()
    Models-->>API: Available models confirmed
    
    API->>VectorDB: Initialize KB connections<br/>KBServiceFactory
    VectorDB-->>API: Vector stores ready
    
    Startup->>WebUI: Launch webui_start()
    activate WebUI
    Note over WebUI: Renders:<br/>dialogue_page<br/>kb_management_page<br/>mcp_management_page
    
    WebUI->>API: Test API connection<br/>GET /server/configs
    API-->>WebUI: Config response
    
    Note over API,WebUI: Both services running<br/>and connected
    
    Startup-->>CLI: Display URLs
```

### Expected Output

You should see output indicating both services have started:

```text
==============================Langchain-Chatchat Configuration==============================
操作系统：Linux
python版本：3.11.9
项目版本：v0.3.1.3
CHATCHAT_ROOT: /path/to/chatchat_data
...

2024-08-29 10:00:00 - Starting API server...
INFO:     Started server process [12345]
INFO:     Uvicorn running on http://127.0.0.1:7861

2024-08-29 10:00:05 - Starting WebUI server...
INFO:     Streamlit running on http://127.0.0.1:8501

=========================================================================================
API 服务已启动 http://127.0.0.1:7861
WebUI 服务已启动 http://127.0.0.1:8501
=========================================================================================
```

### Starting Individual Services

You can also start services separately:

```bash
# Start only API server
chatchat start --api

# Start only WebUI  
chatchat start --webui

# Start with custom ports (edit basic_settings.yaml first)
# Then restart
chatchat start -a
```

**Sources:** [README.md:279-287](), [libs/chatchat-server/chatchat/cli.py:79]()

### Accessing from Remote Machines

By default, Chatchat listens on `127.0.0.1` (localhost only). To access from other machines:

1. Edit `basic_settings.yaml`:
   ```yaml
   DEFAULT_BIND_HOST: 0.0.0.0
   ```

2. Restart the application

**Warning:** Binding to `0.0.0.0` exposes the service to your network. Ensure proper firewall and authentication measures are in place for production use.

**Sources:** [README.md:289-293]()

---

## WebUI Interface Overview

After starting the application, navigate to `http://127.0.0.1:8501` to access the WebUI.

### WebUI Architecture

```mermaid
graph TB
    Browser["Web Browser<br/>Port 8501"] --> StreamlitApp["Streamlit App<br/>webui_start()"]
    
    StreamlitApp --> DialoguePage["dialogue_page()<br/>webui/dialogue.py<br/>Main chat interface"]
    StreamlitApp --> KBPage["kb_management_page()<br/>Knowledge base CRUD"]
    StreamlitApp --> MCPPage["mcp_management_page()<br/>MCP tool management"]
    
    DialoguePage --> ModeSelector["Chat Mode Selector"]
    
    ModeSelector --> LLMMode["LLM Mode<br/>Direct model chat"]
    ModeSelector --> KBMode["Knowledge Base Mode<br/>RAG with vector search"]
    ModeSelector --> AgentMode["Agent Mode<br/>Tool calling enabled"]
    ModeSelector --> FileMode["File Chat Mode<br/>upload_temp_docs"]
    
    DialoguePage --> ToolSelector["Tool Selection<br/>@regist_tool decorated tools"]
    DialoguePage --> HistoryMgmt["Message History<br/>st.session_state"]
    
    subgraph APIBackend["Backend API :7861"]
        ChatAPI["POST /chat/completions<br/>chat_routes.py"]
        KBAPI["POST /knowledge_base/*<br/>kb_routes.py"]
        MCPAPI["POST /mcp/*<br/>mcp_routes.py"]
    end
    
    DialoguePage -->|OpenAI SDK format| ChatAPI
    KBPage --> KBAPI
    MCPPage --> MCPAPI
    
    ChatAPI --> AgentSystem["PlatformToolsRunnable<br/>Agent execution"]
    ChatAPI --> KBService["KBService.search()<br/>Vector similarity"]
```

### Main Features by Tab

**1. Dialogue Tab** (`dialogue_page`):
- LLM conversations with model selection dropdown
- Knowledge base chat with RAG retrieval
- Agent mode with multi-tool support
- File upload for temporary document chat (without adding to KB)
- System message customization
- Message history with regeneration

**2. Knowledge Base Management Tab**:
- Create new knowledge bases (specify vector store type)
- Upload documents to existing KBs
- View and delete KB files
- Rebuild vector indices
- View KB statistics

**3. MCP Management Tab** (`mcp_management_page`):
- Add MCP server connections (stdio or SSE transport)
- Enable/disable MCP tools
- Configure global MCP settings
- Test MCP tool availability

### Tool Selection UI Flow

When "Enable Agent" is checked in the dialogue page:

| User Selection | System Behavior | Use Case |
|---------------|-----------------|----------|
| Enable Agent + Multiple tools | LLM decides which tools to use | Models with strong agent capability (GLM-4, Qwen2) |
| Enable Agent + Single tool | LLM only parses parameters | Models with moderate agent capability |
| No Agent + Single tool | Manual parameter input | Models without agent capability |
| No tools + Image upload | Multimodal chat | Vision models (qwen-vl-chat) |

**Sources:** [README.md:43](), [README.md:70-96]()

---

## Verification Checklist

After completing the quick start, verify your installation using these technical checks:

| Component | Verification Command / Action | Expected Result | Troubleshooting |
|-----------|------------------------------|-----------------|-----------------|
| **Xinference** | `curl http://localhost:9997/v1/models` | JSON with loaded models | Check `xinference-local` process is running |
| **API Server** | `curl http://127.0.0.1:7861/server/configs` | JSON config response | Check logs in `data/logs/chatchat.log` |
| **API Docs** | Visit `http://127.0.0.1:7861/docs` | Swagger UI with all routes | Verify API server started successfully |
| **WebUI** | Visit `http://127.0.0.1:8501` | Streamlit interface loads | Check port 8501 not in use |
| **LLM Test** | Send message "Hello" in WebUI | Model responds | Verify `DEFAULT_LLM_MODEL` is loaded |
| **KB Test** | Select "samples" KB, ask question | Cites documents from KB | Verify `chatchat kb -r` completed |
| **Vector Store** | `ls data/knowledge_base/samples/vector_store/bge-large-zh-v1.5/` | `index.faiss` and `index.pkl` files exist | Re-run `chatchat kb -r` |
| **Database** | `sqlite3 data/knowledge_base/info.db ".tables"` | Tables: `knowledge_base`, `knowledge_file`, etc. | Run `create_tables()` |
| **Logs** | `tail -f data/logs/chatchat.log` | No ERROR level messages | Check for connectivity issues |

### Quick Diagnostic Script

```bash
#!/bin/bash
# Quick verification script

echo "=== Xinference Check ==="
curl -s http://localhost:9997/v1/models | jq '.data[] | {id: .id}'

echo -e "\n=== API Server Check ==="
curl -s http://127.0.0.1:7861/server/configs | jq '.model_platforms'

echo -e "\n=== Vector Store Check ==="
ls -lh data/knowledge_base/samples/vector_store/*/

echo -e "\n=== Database Check ==="
sqlite3 data/knowledge_base/info.db "SELECT kb_name, vs_type, embed_model FROM knowledge_base;"

echo -e "\n=== Recent Logs ==="
tail -20 data/logs/chatchat.log | grep -E "(ERROR|SUCCESS)"
```

---

## Next Steps

Now that you have Chatchat running:

1. **Explore Knowledge Base Management** - See [Knowledge Base Management](#4.1) for creating custom knowledge bases
2. **Learn About Chat Modes** - See [Chat and RAG System](#4.2) for understanding different interaction modes
3. **Configure Advanced Settings** - See [Configuration Reference](#6) for detailed configuration options
4. **Setup Production Deployment** - See [Docker Deployment](#3.2) for containerized deployment

---

## Configuration File Reference

The `chatchat init` command creates five YAML configuration files via `Settings.createl_all_templates()`. Here's a technical reference:

| File | Python Class | Key Configuration Fields | Hot-Reload |
|------|--------------|-------------------------|------------|
| `basic_settings.yaml` | `BasicSettings` | `KB_ROOT_PATH`: str<br/>`DEFAULT_BIND_HOST`: str ("127.0.0.1")<br/>`LOG_PATH`: Path<br/>`DATA_PATH`: Path | ✅ Yes |
| `model_settings.yaml` | `ApiModelSettings` | `MODEL_PLATFORMS`: List[PlatformConfig]<br/>`DEFAULT_LLM_MODEL`: str<br/>`DEFAULT_EMBEDDING_MODEL`: str<br/>`HISTORY_LEN`: int | ✅ Yes |
| `kb_settings.yaml` | `KBSettings` | `DEFAULT_VS_TYPE`: str ("faiss")<br/>`CHUNK_SIZE`: int (250)<br/>`OVERLAP_SIZE`: int (50)<br/>`VECTOR_SEARCH_TOP_K`: int (3)<br/>`SCORE_THRESHOLD`: float (1.0) | ✅ Yes |
| `prompt_settings.yaml` | `PromptSettings` | Model-specific prompt templates<br/>System message templates<br/>Agent instruction templates | ✅ Yes |
| `tool_settings.yaml` | `ToolSettings` | Tool-specific API keys<br/>Search engine configuration<br/>Database connection strings | ✅ Yes |

### How Hot-Reload Works

The `Settings` singleton checks file modification times and automatically reloads changed YAML files:

```python
# Pseudocode from Settings system
class Settings:
    _last_modified = {}
    
    def get_setting(self, name):
        yaml_file = f"{name}_settings.yaml"
        current_mtime = os.path.getmtime(yaml_file)
        
        if current_mtime > self._last_modified.get(yaml_file, 0):
            self._reload_yaml(yaml_file)
            self._last_modified[yaml_file] = current_mtime
        
        return self._cached_settings[name]
```

**Exception:** Port binding changes (`DEFAULT_BIND_HOST`, `WEBUI_SERVER_PORT`, `API_SERVER_PORT`) require service restart.

### Accessing Settings in Code

```python
from chatchat.settings import Settings

# Access model settings
llm_model = Settings.model_settings.DEFAULT_LLM_MODEL
platforms = Settings.model_settings.MODEL_PLATFORMS

# Access KB settings  
vs_type = Settings.kb_settings.DEFAULT_VS_TYPE
chunk_size = Settings.kb_settings.CHUNK_SIZE

# Access basic settings
kb_root = Settings.basic_settings.KB_ROOT_PATH
bind_host = Settings.basic_settings.DEFAULT_BIND_HOST
```

**Sources:** [README.md:171-227](), [README.md:295-298](), [libs/chatchat-server/chatchat/cli.py:63]()

---

## Troubleshooting

### Model Connection Failed

**Symptom:** API returns "Model not available" or connection errors.

**Solution:**
1. Verify model framework is running: `curl http://localhost:9997/v1/models`
2. Check model is loaded in framework UI
3. Verify `api_base_url` in `model_settings.yaml` matches framework address
4. Ensure model name in config matches exact name in framework

### Knowledge Base Initialization Fails

**Symptom:** `chatchat kb -r` exits with errors or hangs.

**Solutions:**
1. Verify embedding model is loaded and accessible
2. Check `model_settings.yaml` has correct embedding model configuration
3. On Windows, try the `python-magic-bin` fix described in Step 5
4. Check logs in `data/logs/` for specific errors

### WebUI Not Accessible from Remote Machine

**Symptom:** Cannot access WebUI from another computer.

**Solution:**
1. Edit `basic_settings.yaml`:
   ```yaml
   DEFAULT_BIND_HOST: 0.0.0.0
   ```
2. Restart with `chatchat start -a`
3. Access using machine's IP: `http://<machine-ip>:8501`

### Port Already in Use

**Symptom:** "Address already in use" error on startup.

**Solution:**
1. Edit `basic_settings.yaml` to change ports:
   ```yaml
   WEBUI_SERVER_PORT: 8502  # Change from 8501
   API_SERVER_PORT: 7862    # Change from 7861
   ```
2. Or stop existing services using those ports

**Sources:** [README.md:260-293]()

---

**Sources for entire document:** [README.md](), [README_en.md](), [libs/chatchat-server/pyproject.toml](), [libs/chatchat-server/chatchat/__init__.py]()

---

# Page: Installation Methods

# Installation Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-build.yaml](.github/workflows/docker-build.yaml)
- [README.md](README.md)
- [README_en.md](README_en.md)
- [docker/.dockerignore](docker/.dockerignore)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/data.tar.gz](docker/data.tar.gz)
- [docker/docker-compose.yaml](docker/docker-compose.yaml)
- [docs/contributing/README.md](docs/contributing/README.md)
- [docs/contributing/README_dev.md](docs/contributing/README_dev.md)
- [docs/contributing/code.md](docs/contributing/code.md)
- [docs/install/README_docker.md](docs/install/README_docker.md)
- [docs/install/README_xinference.md](docs/install/README_xinference.md)
- [docs/install/README_xinference_en.md](docs/install/README_xinference_en.md)
- [libs/chatchat-server/README.md](libs/chatchat-server/README.md)
- [libs/chatchat-server/README_en.md](libs/chatchat-server/README_en.md)
- [libs/chatchat-server/chatchat/cli.py](libs/chatchat-server/chatchat/cli.py)
- [libs/chatchat-server/chatchat/server/knowledge_base/utils.py](libs/chatchat-server/chatchat/server/knowledge_base/utils.py)

</details>



This page provides detailed coverage of the three primary methods for installing Langchain-Chatchat: pip installation, Docker deployment, and source code/development installation. Each method is suitable for different use cases and technical requirements.

For information about initial configuration after installation, see [Quick Start Guide](#2.1). For setting up model backends, see [Model Backend Setup](#2.3).

## Overview of Installation Methods

Langchain-Chatchat supports multiple installation approaches to accommodate different deployment scenarios and user needs. The following table summarizes the available methods:

| Method | Use Case | Requirements | Isolation Level |
|--------|----------|--------------|-----------------|
| pip Install | Production deployment, end users | Python 3.8-3.11, pip | Virtual environment recommended |
| Docker | Containerized deployment, reproducibility | Docker, Docker Compose, NVIDIA Container Toolkit (for GPU) | Full containerization |
| Source/Development | Contributing, debugging, customization | Python 3.8-3.11, Poetry, git | Development environment |

**Sources:** [README.md:126-302](), [README_en.md:131-176]()

## System Requirements

### Software Requirements

Langchain-Chatchat has been tested on the following platforms:

- **Python Versions:** 3.8, 3.9, 3.10, 3.11
- **Operating Systems:** Windows, macOS, Linux
- **Package Manager:** pip ≥ 21.0 (for pip installation) or Poetry 1.5+ (for development)

**Sources:** [README.md:132](), [libs/chatchat-server/README.md:5]()

### Hardware Requirements

Starting from version 0.3.0, Chatchat supports multiple model deployment frameworks, enabling flexible hardware configurations:

- **CPU-only:** Supported for inference with frameworks like Ollama (GGUF models)
- **GPU:** NVIDIA GPUs supported via CUDA (recommended for production)
- **NPU/MPS:** Supported through compatible model frameworks
- **Memory:** Minimum 8GB RAM; 16GB+ recommended for knowledge base operations

The hardware requirements are primarily determined by the model backend rather than Chatchat itself.

**Sources:** [README.md:134](), [README_en.md:140-141]()

## Installation Method 1: pip Installation

### Installation Flow

```mermaid
graph TB
    Start[Start] --> CheckPython[Check Python 3.8-3.11]
    CheckPython --> CreateEnv[Create Virtual Environment<br/>conda/venv/virtualenv]
    CreateEnv --> ActivateEnv[Activate Environment]
    ActivateEnv --> PipInstall[pip install langchain-chatchat -U]
    PipInstall --> CheckXinference{Using Xinference?}
    CheckXinference -->|Yes| InstallXinference[pip install langchain-chatchat[xinference] -U]
    CheckXinference -->|No| SetEnv[Set CHATCHAT_ROOT environment variable]
    InstallXinference --> SetEnv
    SetEnv --> InitProject[chatchat init]
    InitProject --> ConfigModel[Configure model_settings.yaml]
    ConfigModel --> InitKB[chatchat kb -r]
    InitKB --> StartService[chatchat start -a]
    StartService --> End[Access WebUI at :8501]
```

**Sources:** [README.md:138-283](), [libs/chatchat-server/README.md:18-79]()

### Step-by-Step Installation

#### 1. Create and Activate Virtual Environment

It is **strongly recommended** to use an isolated virtual environment to avoid dependency conflicts:

```bash
# Using conda
conda create -n chatchat python=3.11
conda activate chatchat

# Using venv
python -m venv chatchat_env
source chatchat_env/bin/activate  # Linux/macOS
# or
chatchat_env\Scripts\activate  # Windows
```

**Warning:** Do not install Chatchat in the same environment as model frameworks like Xinference, as this can cause dependency conflicts and plugin errors.

**Sources:** [README.md:167-168](), [libs/chatchat-server/README.md:33]()

#### 2. Install Langchain-Chatchat

```bash
# Standard installation
pip install langchain-chatchat -U

# Installation with Xinference support (includes additional dependencies)
pip install "langchain-chatchat[xinference]" -U
```

The package is distributed via PyPI. Use the official PyPI source or Tsinghua mirror to ensure the latest version.

**Sources:** [README.md:140-152](), [libs/chatchat-server/README.md:20-24]()

#### 3. Set Data Root Directory (Optional)

```bash
# Linux/macOS
export CHATCHAT_ROOT=/path/to/chatchat_data

# Windows
set CHATCHAT_ROOT=C:\path\to\chatchat_data
```

If not set, the current directory will be used as the data root.

**Sources:** [README.md:174-184](), [libs/chatchat-server/README.md:63-64]()

#### 4. Initialize Project

```bash
chatchat init
```

This command performs the following operations:
- Creates all required data directories
- Copies the sample knowledge base (`samples`)
- Generates default YAML configuration files: `basic_settings.yaml`, `model_settings.yaml`, `kb_settings.yaml`, `tool_settings.yaml`, `prompt_settings.yaml`

**Sources:** [README.md:189-196](), [libs/chatchat-server/chatchat/cli.py:21-76]()

#### 5. Configure Model Settings

Edit `model_settings.yaml` in the `CHATCHAT_ROOT` directory:

```yaml
# Default LLM model name
DEFAULT_LLM_MODEL: qwen1.5-chat

# Default Embedding model name
DEFAULT_EMBEDDING_MODEL: bge-large-zh-v1.5

# Configure MODEL_PLATFORMS with your model backend details
MODEL_PLATFORMS:
  - platform_name: xinference
    platform_type: xinference
    api_base_url: http://127.0.0.1:9997/v1
    api_key: EMPTY
    api_concurrencies: 5
    llm_models:
      - qwen1.5-chat
    embed_models:
      - bge-large-zh-v1.5
```

See [Model Backend Setup](#2.3) for detailed configuration of specific model platforms.

**Sources:** [README.md:200-212](), [libs/chatchat-server/README.md:70]()

#### 6. Initialize Knowledge Base

```bash
chatchat kb -r
```

This command initializes the sample knowledge base by processing documents, generating embeddings, and building vector indices. Ensure your embedding model is running before executing this step.

Expected output:
```text
----------------------------------------------------------------------------------------------------
知识库名称      ：samples
知识库类型      ：faiss
向量模型：      ：bge-large-zh-v1.5
知识库路径      ：/path/to/chatchat/data/knowledge_base/samples
文件总数量      ：47
入库文件数      ：42
知识条目数      ：740
用时            ：0:02:29.701002
----------------------------------------------------------------------------------------------------
```

**Sources:** [README.md:234-257](), [libs/chatchat-server/README.md:76-77]()

#### 7. Start Services

```bash
chatchat start -a
```

The `-a` flag starts all services (API server on port 7861 and WebUI on port 8501). Access the WebUI by navigating to `http://localhost:8501` in your browser.

To allow access from other machines, modify `basic_settings.yaml`:
```yaml
DEFAULT_BIND_HOST: 0.0.0.0  # Change from 127.0.0.1
```

**Sources:** [README.md:281-293](), [libs/chatchat-server/chatchat/cli.py:79]()

## Installation Method 2: Docker Deployment

### Docker Architecture

```mermaid
graph TB
    subgraph "Docker Host"
        subgraph "Xinference Container"
            XinService[xinference-local service<br/>Port 9997<br/>Image: xprobe/xinference:v0.12.3]
            XinModels[Model Cache<br/>~/xinference volume]
            XinGPU[NVIDIA GPU Runtime<br/>nvidia driver]
        end
        
        subgraph "Chatchat Container"
            ChatService[chatchat start -a<br/>Ports 7861, 8501<br/>Image: chatimage/chatchat:0.3.1.3]
            ChatData[CHATCHAT_ROOT data<br/>Optional volume mount]
        end
        
        ComposeFile[docker-compose.yaml<br/>Orchestration]
    end
    
    subgraph "External Access"
        Browser[Web Browser]
        API[API Clients]
    end
    
    ComposeFile -.->|Defines| XinService
    ComposeFile -.->|Defines| ChatService
    XinService --> XinModels
    XinService --> XinGPU
    ChatService --> ChatData
    ChatService -->|API Requests| XinService
    Browser -->|:8501| ChatService
    API -->|:7861| ChatService
```

**Sources:** [docker/docker-compose.yaml:1-37](), [docs/install/README_docker.md:1-173]()

### Docker Compose Deployment

#### 1. Prerequisites

Install Docker Compose and NVIDIA Container Toolkit:

```bash
# Download docker-compose (Linux x86_64 example)
wget https://github.com/docker/compose/releases/download/v2.27.3/docker-compose-linux-x86_64
sudo mv docker-compose-linux-x86_64 /usr/bin/docker-compose
sudo chmod +x /usr/bin/docker-compose
docker-compose -v  # Verify installation
```

For GPU support, install NVIDIA Container Toolkit following the [official guide](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html).

**Sources:** [docs/install/README_docker.md:9-28]()

#### 2. Create Volume Directories

```bash
# Create directory for Xinference model cache (recommended)
mkdir -p ~/xinference

# Create directory for Chatchat data (for persistent storage)
mkdir -p ~/chatchat
```

**Sources:** [docs/install/README_docker.md:33-35]()

#### 3. Download Docker Compose Configuration

```bash
wget https://github.com/chatchat-space/Langchain-Chatchat/blob/master/docker/docker-compose.yaml
```

The `docker-compose.yaml` file defines two services:

| Service | Image | Ports | Network | GPU |
|---------|-------|-------|---------|-----|
| `xinference` | `xprobe/xinference:v0.12.3` | 9997 | host | Required (nvidia runtime) |
| `chatchat` | `chatimage/chatchat:0.3.1.3-93e2c87-20240829` | 7861, 8501 | host | Optional |

**Sources:** [docker/docker-compose.yaml:3-37](), [README.md:307-310]()

#### 4. Start Services

```bash
docker-compose up -d
```

Check service status:
```bash
docker-compose ps
ss -anptl | grep -E '(8501|7861|9997)'
```

**Sources:** [docs/install/README_docker.md:44-73]()

#### 5. Configure and Initialize

Access Xinference UI at `http://<host_ip>:9997` to load models, then access Chatchat at `http://<host_ip>:8501`.

For persistent data storage, uncomment and configure volumes in `docker-compose.yaml`:

```yaml
chatchat:
  image: chatimage/chatchat:0.3.1.3-93e2c87-20240829
  volumes:
    - ~/chatchat:/root/chatchat_data  # Mount data directory
```

**Sources:** [docs/install/README_docker.md:86-151](), [docker/docker-compose.yaml:36-37]()

### Docker Image Build Process

The CI/CD pipeline automatically builds multi-platform Docker images on push to master:

```mermaid
graph LR
    Push[Push to master branch] --> GHAction[GitHub Actions Workflow]
    GHAction --> BuildMulti[Multi-platform Build<br/>linux/amd64, linux/arm64]
    BuildMulti --> PushHub[Push to Docker Hub<br/>chatimage/chatchat]
    BuildMulti --> PushTencent[Push to Tencent CCR<br/>ccr.ccs.tencentyun.com]
    PushHub --> Tag[Tag: version-commit-date]
    PushTencent --> Tag
    Tag --> UpdateDocs[Update README.md<br/>docker-compose.yaml]
```

Image naming convention: `<version>-<commit_hash>-<date>` (e.g., `0.3.1.3-93e2c87-20240829`)

**Sources:** [.github/workflows/docker-build.yaml:1-144](), [docker/Dockerfile:1-43]()

### Dockerfile Build Stages

The Dockerfile performs the following build steps:

1. **Base Image:** `python:3.11`
2. **Environment Setup:** Install Poetry via pipx, configure timezone (Asia/Shanghai)
3. **Clone Repository:** `git clone` from GitHub
4. **Install Dependencies:** `poetry install --with lint,test -E xinference`
5. **Initialize Configuration:** `python cli.py init`
6. **Extract Sample Data:** `ADD data.tar.gz $CHATCHAT_ROOT/`
7. **Expose Ports:** 7861 (API), 8501 (WebUI)
8. **Entry Point:** `python cli.py start -a`

**Sources:** [docker/Dockerfile:1-43]()

## Installation Method 3: Source/Development Installation

### Development Setup Flow

```mermaid
graph TB
    Start[Start] --> CloneRepo[git clone repository]
    CloneRepo --> CheckPoetry{Poetry installed?}
    CheckPoetry -->|No| InstallPoetry[Install Poetry via pipx]
    CheckPoetry -->|Yes| CreateConda[Optional: Create conda env<br/>conda create -n chatchat python=3.11]
    InstallPoetry --> CreateConda
    CreateConda --> ConfigPoetry[poetry config virtualenvs.prefer-active-python true]
    ConfigPoetry --> NavToServer[cd libs/chatchat-server/]
    NavToServer --> PoetryInstall[poetry install --with lint,test -E xinference]
    PoetryInstall --> SetRoot[export CHATCHAT_ROOT=/path/to/data]
    SetRoot --> DevInit[python chatchat/cli.py init]
    DevInit --> DevKB[python chatchat/cli.py kb --recreate-vs]
    DevKB --> DevStart[python chatchat/cli.py start -a]
    DevStart --> DevEnd[Development environment ready]
```

**Sources:** [docs/contributing/README_dev.md:1-96](), [docs/contributing/code.md:12-60]()

### Step-by-Step Development Installation

#### 1. Clone Repository

```bash
git clone https://github.com/chatchat-space/Langchain-Chatchat.git
cd Langchain-Chatchat
```

**Sources:** [docs/contributing/README_dev.md:5-9]()

#### 2. Install Poetry

Poetry is required for dependency management in development mode:

```bash
# Install via pipx (recommended)
pip install pipx
pipx install poetry

# Verify installation
poetry --version
```

If using Conda or Pyenv, configure Poetry to respect the active Python environment:

```bash
poetry config virtualenvs.prefer-active-python true
```

**Sources:** [docs/contributing/README_dev.md:16-27](), [docs/contributing/code.md:14-24]()

#### 3. Install Dependencies

Navigate to the server package and install all dependencies including development tools:

```bash
cd libs/chatchat-server/
poetry install --with lint,test -E xinference

# Alternative: Install in editable mode with pip
pip install -e .
```

This creates a `chatchat-<version>.dist-info` folder in `site-packages` with a `direct_url.json` file pointing to your development directory, enabling live code changes.

**Sources:** [docs/contributing/README_dev.md:30-43](), [docs/contributing/code.md:30-39]()

#### 4. Set Source Code Root

Configure your IDE to recognize `Langchain-Chatchat/libs/chatchat-server/` as the source root.

Set the data directory:
```bash
cd libs/chatchat-server/chatchat
export CHATCHAT_ROOT=/path/to/chatchat_data
```

**Sources:** [docs/contributing/README_dev.md:58-66]()

#### 5. Initialize Configuration

```bash
cd libs/chatchat-server
python chatchat/cli.py init
```

Configuration files are generated as YAML in `CHATCHAT_ROOT`. All settings use YAML format starting from version 0.3.1.

**Sources:** [docs/contributing/README_dev.md:70-76](), [libs/chatchat-server/chatchat/cli.py:21-76]()

#### 6. Initialize Knowledge Base

```bash
python chatchat/cli.py kb --recreate-vs

# Initialize specific knowledge base with custom embedding model
python chatchat/cli.py kb --recreate-vs --embed-model text-embedding-3-small --kb-names samples
```

**Sources:** [docs/contributing/README_dev.md:82-87]()

#### 7. Start Development Server

```bash
python chatchat/cli.py start -a
```

For development, you can also start services individually:
- API Server: `python chatchat/cli.py start --api`
- WebUI: `python chatchat/cli.py start --webui`

**Sources:** [docs/contributing/README_dev.md:89-96]()

### Development Tools and Commands

#### Code Formatting

```bash
cd libs/chatchat-server
make format          # Format all code
make format_diff     # Format only changed files
```

#### Linting and Testing

```bash
make lint            # Run linters
make test            # Run tests
```

**Sources:** [docs/contributing/code.md:42-60]()

## Post-Installation: CLI Command Reference

### `chatchat` Command Structure

```mermaid
graph TB
    CLI[chatchat CLI] --> Init[chatchat init]
    CLI --> KB[chatchat kb]
    CLI --> Start[chatchat start]
    
    Init --> InitFlags[Options:<br/>-x --xinference-endpoint<br/>-l --llm-model<br/>-e --embed-model<br/>-r --recreate-kb<br/>-k --kb-names]
    
    KB --> KBFlags[Options:<br/>-r --recreate-vs<br/>--embed-model<br/>--kb-names]
    
    Start --> StartFlags[Options:<br/>-a --all-webui<br/>--api-only<br/>--webui-only]
```

**Sources:** [libs/chatchat-server/chatchat/cli.py:1-85]()

### Key CLI Commands

| Command | Description | Key Options |
|---------|-------------|-------------|
| `chatchat init` | Initialize project data and configuration | `-x` (Xinference endpoint), `-l` (LLM model), `-e` (embed model), `-r` (recreate KB) |
| `chatchat kb -r` | Rebuild knowledge base vector stores | `--embed-model`, `--kb-names` |
| `chatchat start -a` | Start all services (API + WebUI) | `-a` (all services), `--api-only`, `--webui-only` |

**Sources:** [libs/chatchat-server/chatchat/cli.py:21-84](), [README.md:234-283]()

## Common Installation Issues

### Issue 1: Windows File Processing Hangs

**Symptom:** Knowledge base initialization hangs when adding files on Windows.

**Solution:**
```bash
pip uninstall python-magic-bin
pip install 'python-magic-bin=={version}'  # Reinstall the same version
```

Test with: `from unstructured.partition.auto import partition`

**Sources:** [README.md:264-276]()

### Issue 2: Dependency Conflicts with Xinference

**Symptom:** Plugin errors or file upload failures when Chatchat and Xinference share the same environment.

**Solution:** Install in separate virtual environments:
```bash
# Terminal 1: Xinference environment
conda create -n xinference python=3.11
conda activate xinference
pip install xinference

# Terminal 2: Chatchat environment
conda create -n chatchat python=3.11
conda activate chatchat
pip install langchain-chatchat
```

**Sources:** [README.md:167-168](), [libs/chatchat-server/README.md:33-35]()

### Issue 3: Network Access Restriction

**Symptom:** Cannot access services from other machines.

**Solution:** Modify `basic_settings.yaml`:
```yaml
DEFAULT_BIND_HOST: 0.0.0.0  # Change from default 127.0.0.1
```

**Sources:** [README.md:290-293]()

## Version Migration Notes

### Migrating from 0.2.x to 0.3.x

**Important:** Version 0.3.x has significant architectural changes. It is strongly recommended to perform a fresh installation rather than migration.

If migrating:
1. Backup your existing `knowledge_base` directory
2. Install 0.3.x following the instructions above
3. Configure `KB_ROOT_PATH` in `basic_settings.yaml`
4. Copy the backed-up `knowledge_base` directory to the new `KB_ROOT_PATH`
5. Rebuild vector stores: `chatchat kb -r`

**Sources:** [README.md:315-321](), [README_en.md:494-502]()

## Summary: Choosing an Installation Method

| Consideration | pip | Docker | Source/Development |
|---------------|-----|--------|-------------------|
| **Best for** | Production deployment | Reproducible environments | Contributing code |
| **Isolation** | Virtual env | Full container | Virtual env |
| **Updates** | `pip install -U` | Pull new images | `git pull` + `poetry update` |
| **Customization** | Configuration files | Limited | Full access to code |
| **GPU Support** | Direct hardware access | NVIDIA Container Toolkit | Direct hardware access |
| **Complexity** | Low | Medium | High |

For most users, **pip installation** provides the best balance of simplicity and functionality. Use **Docker** for guaranteed reproducibility or when managing multiple services. Choose **source installation** only if you plan to contribute to the project or need to modify core functionality.

**Sources:** [README.md:126-302](), [README_en.md:131-189](), [docs/contributing/README_dev.md:1-96]()

---

# Page: Model Backend Setup

# Model Backend Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [docs/contributing/README.md](docs/contributing/README.md)
- [docs/contributing/README_dev.md](docs/contributing/README_dev.md)
- [docs/contributing/code.md](docs/contributing/code.md)
- [docs/install/README_xinference.md](docs/install/README_xinference.md)
- [docs/install/README_xinference_en.md](docs/install/README_xinference_en.md)
- [libs/chatchat-server/chatchat/server/knowledge_base/utils.py](libs/chatchat-server/chatchat/server/knowledge_base/utils.py)

</details>



This document explains how to set up and configure model backends for Langchain-Chatchat. Model backends are separate inference frameworks that host and serve LLM, embedding, and other AI models. Chatchat connects to these backends via OpenAI-compatible APIs.

**Scope**: This page covers backend selection, installation, model loading, and configuration. For initial Chatchat installation, see [Installation Methods](#2.2). For deployment-specific backend configuration, see [Model Backend Deployment](#7.2).

---

## Overview

Starting from version 0.3.0, Langchain-Chatchat no longer loads models directly. Instead, it connects to external model inference frameworks through standardized APIs. This architecture provides:

- **Separation of concerns**: Model serving runs in isolated environments
- **Flexibility**: Switch between frameworks without code changes
- **Scalability**: Distribute model serving across multiple servers
- **Hardware optimization**: Each framework optimizes for specific hardware (GPU, CPU, NPU, MPS)

```mermaid
graph TB
    subgraph "Chatchat Application"
        API["API Server<br/>FastAPI<br/>Port 7861"]
        Chat["Chat System<br/>chat.py"]
        KB["Knowledge Base<br/>kb_service"]
    end
    
    subgraph "Model Backend Layer"
        Xinf["Xinference<br/>Port 9997<br/>vLLM, GPTQ, GGML"]
        Ollama["Ollama<br/>Port 11434<br/>GGUF models"]
        OneAPI["One API<br/>Port 3000<br/>OpenAI, Claude, etc."]
        LocalAI["LocalAI<br/>Custom port<br/>Multi-format support"]
        FastChat["FastChat<br/>Custom port<br/>vLLM backend"]
    end
    
    subgraph "Configuration"
        ModelYAML["model_settings.yaml<br/>MODEL_PLATFORMS<br/>DEFAULT_LLM_MODEL<br/>DEFAULT_EMBEDDING_MODEL"]
    end
    
    Chat -->|OpenAI SDK| Xinf
    Chat -->|OpenAI SDK| Ollama
    Chat -->|OpenAI SDK| OneAPI
    Chat -->|OpenAI SDK| LocalAI
    Chat -->|OpenAI SDK| FastChat
    KB -->|Embedding requests| Xinf
    KB -->|Embedding requests| Ollama
    
    ModelYAML -.->|Configures| Chat
    ModelYAML -.->|Configures| KB
    
    style ModelYAML fill:#f9f9f9
    style Xinf fill:#e8f4f8
    style Ollama fill:#e8f4f8
```

**Sources**: [README.md:100-119](), [README.md:154-162]()

---

## Supported Model Deployment Frameworks

Chatchat supports five major model deployment frameworks. Each has different strengths and use cases:

| Framework | Xinference | LocalAI | Ollama | FastChat | One API |
|-----------|------------|---------|---------|----------|---------|
| **OpenAI API Compatible** | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Inference Engines** | GPTQ, GGML, vLLM, TensorRT, mlx | GPTQ, GGML, vLLM, TensorRT | GGUF, GGML | vLLM | N/A (proxy) |
| **Model Types** | LLM, Embedding, Rerank, Text-to-Image, Vision, Audio | LLM, Embedding, Rerank, Text-to-Image, Vision, Audio | LLM, Text-to-Image, Vision | LLM, Vision | All (proxies to other APIs) |
| **Function Calling** | ✅ | ✅ | ✅ | ❌ | Depends on backend |
| **CPU/Metal Support** | ✅ | ✅ | ✅ | ✅ | N/A |
| **Heterogeneous** | ✅ | ✅ | ❌ | ❌ | N/A |
| **Cluster Support** | ✅ | ✅ | ❌ | ❌ | N/A |
| **Best For** | Production deployments, cluster setups | Self-hosted, all-in-one | Quick local setup, GGUF models | Research, specific models | Unified API gateway for cloud services |
| **Documentation** | [Xinference Docs](https://inference.readthedocs.io/zh-cn/latest/models/builtin/index.html) | [LocalAI Docs](https://localai.io/model-compatibility/) | [Ollama Docs](https://github.com/ollama/ollama?tab=readme-ov-file#model-library) | [FastChat Docs](https://github.com/lm-sys/FastChat#install) | [One API Docs](https://github.com/songquanpeng/one-api) |

**Sources**: [README.md:105-119]()

---

## Architecture: Backend Separation

Chatchat and model backends **must run in separate Python virtual environments** to avoid dependency conflicts.

```mermaid
graph TB
    subgraph "Environment 1: Chatchat"
        ChatchatEnv["Python 3.8-3.11<br/>Conda/venv: chatchat"]
        ChatchatPkg["langchain-chatchat<br/>langchain<br/>fastapi<br/>streamlit"]
        ChatchatEnv --> ChatchatPkg
    end
    
    subgraph "Environment 2: Model Backend"
        BackendEnv["Python 3.8-3.11<br/>Conda/venv: xinference"]
        BackendPkg["xinference<br/>OR ollama<br/>OR localai"]
        BackendEnv --> BackendPkg
    end
    
    subgraph "Network Communication"
        HTTP["HTTP/REST API<br/>OpenAI-compatible<br/>localhost:9997 (Xinference)<br/>localhost:11434 (Ollama)"]
    end
    
    ChatchatPkg -->|API calls| HTTP
    HTTP -->|Responses| ChatchatPkg
    BackendPkg -->|Serves| HTTP
    
    style ChatchatEnv fill:#e8f4f8
    style BackendEnv fill:#f4e8f8
```

**Important**: Install Chatchat and model backends in **different virtual environments**. Example:

```bash
# Environment 1: Chatchat
conda create -n chatchat python=3.11
conda activate chatchat
pip install langchain-chatchat -U

# Environment 2: Xinference (separate terminal/environment)
conda create -n xinference python=3.11
conda activate xinference
pip install xinference
```

**Sources**: [README.md:166-168](), [docs/contributing/README_dev.md:18]()

---

## Backend-Specific Setup

### Xinference

Xinference is the **recommended** backend for production use. It supports cluster deployment, multiple inference engines, and automatic model discovery.

#### Installation

```bash
# Create dedicated environment
conda create -n xinference python=3.11
conda activate xinference

# Install Xinference
pip install xinference

# Optional: GPU support
pip install xinference[vllm]  # For vLLM engine
pip install xinference[transformers]  # For PyTorch
```

#### Starting Xinference

```bash
# Local mode (single machine)
xinference-local --host 0.0.0.0 --port 9997

# Cluster mode (supervisor node)
xinference-supervisor -H 0.0.0.0 --port 9997

# Cluster mode (worker node)
xinference-worker -e http://supervisor-host:9997
```

#### Loading Models via Web UI

1. Access Xinference UI at `http://localhost:9997`
2. Navigate to "Launch Model" tab
3. Select model type (LLM, Embedding, Rerank, etc.)
4. Choose model and configuration:
   - **Model Name**: e.g., `qwen2-instruct`, `glm-4-chat`, `bge-large-zh-v1.5`
   - **Model Format**: `pytorch`, `ggufv2`, `gptq`, etc.
   - **Quantization**: `none`, `4-bit`, `8-bit`
   - **GPU Configuration**: Number of GPUs, memory limits
5. Click "Launch"

#### Loading Models via API

Use the model registration API for programmatic model loading:

```bash
# Register custom model
curl -X POST 'http://127.0.0.1:9997/v1/model_registrations/LLM' \
  -H 'Content-Type: application/json' \
  --data-raw '{
    "model": {
      "version": 1,
      "model_name": "my-glm4-chat",
      "model_family": "glm4-chat",
      "model_specs": [{
        "model_uri": "/path/to/glm-4-9b-chat",
        "model_format": "pytorch",
        "quantizations": ["none"]
      }]
    },
    "persist": true
  }'

# Launch model
curl -X POST 'http://127.0.0.1:9997/v1/models' \
  -H 'Content-Type: application/json' \
  --data-raw '{
    "model_name": "my-glm4-chat",
    "model_type": "LLM",
    "model_engine": "Transformers",
    "n_gpu": "auto"
  }'
```

#### Using Local Model Directories

To use pre-downloaded models instead of auto-download:

1. Start Xinference service
2. Navigate to `Langchain-Chatchat/tools/model_loaders/`
3. Run: `streamlit run xinference_manager.py`
4. Set local paths for each model in the UI

**Sources**: [README.md:122-124](), [docs/install/README_xinference.md:32-130]()

---

### Ollama

Ollama specializes in running GGUF-quantized models with minimal setup.

#### Installation

```bash
# macOS/Linux
curl -fsSL https://ollama.com/install.sh | sh

# Windows: Download from https://ollama.com/download

# Docker
docker run -d -v ollama:/root/.ollama -p 11434:11434 --name ollama ollama/ollama
```

#### Loading Models

```bash
# Pull model from Ollama library
ollama pull qwen2:7b
ollama pull llama3:8b
ollama pull nomic-embed-text

# List available models
ollama list

# Start server (if not auto-started)
ollama serve
```

#### Creating Custom Models

Create a `Modelfile`:

```
FROM /path/to/model.gguf
PARAMETER temperature 0.7
PARAMETER top_p 0.9
SYSTEM "You are a helpful assistant."
```

Build and run:

```bash
ollama create my-model -f Modelfile
ollama run my-model
```

**Sources**: [README.md:105-115]()

---

### LocalAI

LocalAI is an all-in-one solution supporting multiple model formats.

#### Installation

```bash
# Docker (recommended)
docker run -p 8080:8080 \
  -v $PWD/models:/models \
  localai/localai:latest

# Or with GPU
docker run --gpus all -p 8080:8080 \
  -v $PWD/models:/models \
  localai/localai:latest-gpu-cuda-12
```

#### Configuration

Create `models.yaml`:

```yaml
- name: llama2-chat
  backend: llama-cpp
  parameters:
    model: llama-2-7b-chat.Q4_K_M.gguf
  context_size: 4096
  f16: true
  
- name: text-embedding
  backend: bert-embeddings
  parameters:
    model: bge-large-zh-v1.5
```

**Sources**: [README.md:105-115]()

---

### FastChat

FastChat is designed for research and supports vLLM backend for high throughput.

#### Installation

```bash
pip install fschat[model_worker,webui]
```

#### Starting Services

```bash
# Start controller
python -m fastchat.serve.controller

# Start model worker
python -m fastchat.serve.model_worker \
  --model-path lmsys/vicuna-7b-v1.5 \
  --controller-address http://localhost:21001

# Start OpenAI-compatible API server
python -m fastchat.serve.openai_api_server \
  --host localhost \
  --port 8000 \
  --controller-address http://localhost:21001
```

**Sources**: [README.md:105-115]()

---

### One API

One API is a unified gateway for accessing multiple cloud AI APIs (OpenAI, Claude, Zhipu, etc.) through a single endpoint.

#### Installation

```bash
# Docker
docker run -d \
  -p 3000:3000 \
  -e TZ=Asia/Shanghai \
  -v /data/one-api:/data \
  --name one-api \
  justsong/one-api:latest
```

#### Configuration

1. Access UI at `http://localhost:3000`
2. Add API keys for various providers (OpenAI, Anthropic, Azure, etc.)
3. Create channel configurations with load balancing rules
4. Generate access tokens for Chatchat

**Sources**: [README.md:117-119]()

---

## Configuring Chatchat Model Platform

After starting your model backend and loading models, configure Chatchat to connect to them.

### Configuration File: model_settings.yaml

Configuration is managed through YAML files. Initialize default configuration:

```bash
# Set data directory (optional)
export CHATCHAT_ROOT=/path/to/chatchat_data

# Initialize configuration
chatchat init
```

This creates `model_settings.yaml` in `$CHATCHAT_ROOT/configs/`.

### Key Configuration Parameters

**File**: `model_settings.yaml`

```yaml
# Default models
DEFAULT_LLM_MODEL: qwen2-instruct
DEFAULT_EMBEDDING_MODEL: bge-large-zh-v1.5

# Model platform configurations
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
    image_models: []
    reranking_models: []
    speech2text_models: []
    tts_models: []
```

**Sources**: [README.md:200-212]()

---

## Model Platform Configuration Structure

```mermaid
graph TB
    subgraph "model_settings.yaml Structure"
        Root["model_settings.yaml"]
        
        subgraph "Global Settings"
            DefLLM["DEFAULT_LLM_MODEL<br/>Default LLM name"]
            DefEmb["DEFAULT_EMBEDDING_MODEL<br/>Default embedding name"]
            AgentModel["Agent_MODEL<br/>Agent-specific model"]
            HistLen["HISTORY_LEN<br/>Context length"]
            MaxTokens["MAX_TOKENS<br/>Generation limit"]
        end
        
        subgraph "MODEL_PLATFORMS Array"
            Platform1["Platform 1"]
            Platform2["Platform 2"]
            PlatformN["Platform N"]
            
            subgraph "Platform Configuration"
                PName["platform_name<br/>Unique identifier"]
                PType["platform_type<br/>xinference/ollama/etc"]
                ApiBase["api_base_url<br/>http://host:port/v1"]
                ApiKey["api_key<br/>Authentication token"]
                Concur["api_concurrencies<br/>Max parallel requests"]
                
                subgraph "Model Lists"
                    LLMList["llm_models: []<br/>Available LLM models"]
                    EmbedList["embed_models: []<br/>Available embedding models"]
                    ImageList["image_models: []<br/>Text-to-image models"]
                    RerankList["reranking_models: []<br/>Reranking models"]
                    S2TList["speech2text_models: []"]
                    TTSList["tts_models: []"]
                end
            end
        end
    end
    
    Root --> DefLLM
    Root --> DefEmb
    Root --> AgentModel
    Root --> Platform1
    Root --> Platform2
    Root --> PlatformN
    
    Platform1 --> PName
    Platform1 --> PType
    Platform1 --> ApiBase
    Platform1 --> Concur
    Platform1 --> LLMList
    Platform1 --> EmbedList
```

**Sources**: [README.md:200-212](), [README_en.md:323-363]()

---

## Configuration Examples

### Single Xinference Backend

```yaml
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
    image_models: []
    reranking_models: []
    speech2text_models: []
    tts_models: []
```

### Multiple Backends with Load Balancing

Different frameworks can host the same model name. Chatchat automatically load balances across them:

```yaml
MODEL_PLATFORMS:
  - platform_name: xinference-gpu1
    platform_type: xinference
    api_base_url: http://gpu1.local:9997/v1
    api_key: EMPTY
    api_concurrencies: 5
    llm_models:
      - qwen2-instruct
    embed_models:
      - bge-large-zh-v1.5
      
  - platform_name: xinference-gpu2
    platform_type: xinference
    api_base_url: http://gpu2.local:9997/v1
    api_key: EMPTY
    api_concurrencies: 5
    llm_models:
      - qwen2-instruct  # Same model name - automatic load balancing
    embed_models:
      - bge-large-zh-v1.5
      
  - platform_name: ollama-local
    platform_type: ollama
    api_base_url: http://localhost:11434/v1
    api_key: EMPTY
    api_concurrencies: 3
    llm_models:
      - llama3:8b
    embed_models:
      - nomic-embed-text
```

### Mixed Local and Cloud Backends

```yaml
MODEL_PLATFORMS:
  - platform_name: xinference-local
    platform_type: xinference
    api_base_url: http://127.0.0.1:9997/v1
    api_key: EMPTY
    api_concurrencies: 5
    llm_models:
      - qwen2-instruct
    embed_models:
      - bge-large-zh-v1.5
      
  - platform_name: openai-cloud
    platform_type: openai
    api_base_url: https://api.openai.com/v1
    api_key: sk-your-key-here
    api_concurrencies: 10
    llm_models:
      - gpt-4
      - gpt-3.5-turbo
    embed_models:
      - text-embedding-3-large
      
  - platform_name: oneapi-gateway
    platform_type: oneapi
    api_base_url: http://localhost:3000/v1
    api_key: your-oneapi-token
    api_concurrencies: 10
    llm_models:
      - claude-3-opus
      - zhipu-glm4
    embed_models: []
```

**Sources**: [README.md:200-212](), [README_en.md:323-363]()

---

## Auto-Detection Features

Xinference supports automatic model discovery. Enable in configuration:

```yaml
MODEL_PLATFORMS:
  - platform_name: xinference
    platform_type: xinference
    api_base_url: http://127.0.0.1:9997/v1
    api_key: EMPTY
    auto_detect_models: true  # Enable auto-detection
    api_concurrencies: 5
```

When enabled, Chatchat periodically queries the Xinference API to discover newly launched models without manual configuration updates.

**Sources**: [README.md:122-124]()

---

## Configuration Loading and Settings Architecture

```mermaid
graph TB
    subgraph "Configuration Files"
        BasicYAML["basic_settings.yaml<br/>CHATCHAT_ROOT<br/>DATA_PATH<br/>KB_ROOT_PATH"]
        ModelYAML["model_settings.yaml<br/>MODEL_PLATFORMS<br/>DEFAULT_LLM_MODEL"]
        KBYAML["kb_settings.yaml<br/>Vector store configs"]
        ToolYAML["tool_settings.yaml<br/>Tool configurations"]
        PromptYAML["prompt_settings.yaml<br/>Model prompts"]
    end
    
    subgraph "Settings Classes"
        SettingsContainer["SettingsContainer<br/>Singleton instance"]
        
        BasicSettings["BasicSettings<br/>from basic_settings.yaml"]
        ApiModelSettings["ApiModelSettings<br/>from model_settings.yaml"]
        KBSettings["KBSettings<br/>from kb_settings.yaml"]
        ToolSettings["ToolSettings<br/>from tool_settings.yaml"]
        PromptSettings["PromptSettings<br/>from prompt_settings.yaml"]
    end
    
    subgraph "Runtime Access"
        ChatSystem["Chat System<br/>create_models_from_config()"]
        KBService["KB Service<br/>KBServiceFactory"]
        AgentRegistry["Agent Registry<br/>agents_registry()"]
    end
    
    BasicYAML -.->|Loaded by| BasicSettings
    ModelYAML -.->|Loaded by| ApiModelSettings
    KBYAML -.->|Loaded by| KBSettings
    ToolYAML -.->|Loaded by| ToolSettings
    PromptYAML -.->|Loaded by| PromptSettings
    
    BasicSettings --> SettingsContainer
    ApiModelSettings --> SettingsContainer
    KBSettings --> SettingsContainer
    ToolSettings --> SettingsContainer
    PromptSettings --> SettingsContainer
    
    SettingsContainer -.->|Settings.model_settings| ChatSystem
    SettingsContainer -.->|Settings.model_settings| KBService
    SettingsContainer -.->|Settings.model_settings| AgentRegistry
    
    style SettingsContainer fill:#f9f9f9
    style ModelYAML fill:#e8f4f8
```

The `Settings` singleton provides centralized access to all configuration:

```python
from chatchat.settings import Settings

# Access model settings
llm_model = Settings.model_settings.DEFAULT_LLM_MODEL
embed_model = Settings.model_settings.DEFAULT_EMBEDDING_MODEL
platforms = Settings.model_settings.MODEL_PLATFORMS

# Access KB settings
kb_path = Settings.basic_settings.KB_ROOT_PATH
```

**Sources**: [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:15](), [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:34]()

---

## Verifying Model Backend Setup

### Check Backend Status

**Xinference**:
```bash
# List running models
curl http://127.0.0.1:9997/v1/models

# Check specific model
curl http://127.0.0.1:9997/v1/models/{model_uid}
```

**Ollama**:
```bash
# List loaded models
curl http://localhost:11434/api/tags

# Test generation
curl http://localhost:11434/api/generate -d '{
  "model": "qwen2:7b",
  "prompt": "Hello"
}'
```

**One API**:
```bash
# Check available models
curl http://localhost:3000/v1/models \
  -H "Authorization: Bearer your-token"
```

### Test Model Inference

Test LLM:
```bash
curl http://127.0.0.1:9997/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen2-instruct",
    "messages": [{"role": "user", "content": "Hello"}]
  }'
```

Test Embedding:
```bash
curl http://127.0.0.1:9997/v1/embeddings \
  -H "Content-Type: application/json" \
  -d '{
    "model": "bge-large-zh-v1.5",
    "input": "Hello world"
  }'
```

### Verify Chatchat Configuration

```bash
# View current model configuration
cat $CHATCHAT_ROOT/configs/model_settings.yaml

# Or check via Python
python -c "from chatchat.settings import Settings; print(Settings.model_settings.MODEL_PLATFORMS)"
```

**Sources**: [README.md:154-162]()

---

## Common Issues and Troubleshooting

### Issue: Connection Refused

**Symptom**: Chatchat cannot connect to model backend

**Solutions**:
1. Verify backend is running: `curl http://localhost:9997/v1/models`
2. Check `api_base_url` in `model_settings.yaml` matches backend address
3. If using Docker, ensure ports are exposed: `-p 9997:9997`
4. If running on remote server, change `--host` to `0.0.0.0`:
   ```bash
   xinference-local --host 0.0.0.0 --port 9997
   ```

### Issue: Model Not Found

**Symptom**: Error: "Model 'xxx' not found"

**Solutions**:
1. Verify model is loaded in backend:
   - Xinference: Check UI at `http://localhost:9997`
   - Ollama: Run `ollama list`
2. Check model name in `model_settings.yaml` exactly matches backend
3. Ensure model is listed in correct array (`llm_models`, `embed_models`, etc.)
4. Restart Chatchat after configuration changes

### Issue: Dependency Conflicts

**Symptom**: Import errors, version conflicts

**Solution**: Use separate virtual environments:
```bash
# Chatchat environment
conda create -n chatchat python=3.11
conda activate chatchat
pip install langchain-chatchat

# Separate terminal/session for backend
conda create -n xinference python=3.11
conda activate xinference
pip install xinference
```

**Sources**: [README.md:166-168](), [docs/contributing/README_dev.md:18]()

### Issue: Out of Memory (OOM)

**Symptom**: Backend crashes or hangs during model loading

**Solutions**:
1. Use quantized models (4-bit, 8-bit) instead of full precision
2. Reduce `n_gpu` parameter when launching models
3. For Xinference, use GGUF format with lower quantization:
   ```bash
   # Launch 4-bit quantized model
   xinference launch --model-name qwen2-instruct --model-format ggufv2 --quantization Q4_K_M
   ```
4. Adjust GPU memory limits in backend configuration

### Issue: Slow Inference

**Symptom**: Model responses take too long

**Solutions**:
1. Use inference-optimized engines:
   - Xinference: Enable vLLM engine
   - Ollama: Already optimized for GGUF
2. Increase `api_concurrencies` in `model_settings.yaml`
3. Enable GPU support if available
4. Use smaller or quantized models for faster generation

### Issue: Embedding Model Mismatch

**Symptom**: Knowledge base retrieval returns poor results after changing embedding model

**Solution**: Rebuild knowledge base with new embedding model:
```bash
chatchat kb --recreate-vs --embed-model new-embedding-model
```

Knowledge bases are tied to specific embedding models and must be regenerated when switching models.

**Sources**: [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:333-380]()

---

## Next Steps

After completing model backend setup:

1. **Initialize Knowledge Base** [Section 2.1](#2.1): Create and populate knowledge bases using configured embedding models
2. **Model Integration Layer** [Section 3.3](#3.3): Understand how Chatchat communicates with model backends
3. **Model Backend Deployment** [Section 7.2](#7.2): Production deployment strategies for model backends

---

**Key Configuration Files Referenced**:
- `model_settings.yaml`: Model platform and model selection configuration
- `basic_settings.yaml`: Data paths and logging configuration
- `kb_settings.yaml`: Knowledge base and vector store configuration

**Key Settings Classes Referenced**:
- `Settings`: [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:15]()
- `Settings.basic_settings`: [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:34]()
- `Settings.kb_settings`: [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:230]()
- `Settings.model_settings`: Used throughout codebase for model configuration access

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [libs/chatchat-server/chatchat/pydantic_settings_file.py](libs/chatchat-server/chatchat/pydantic_settings_file.py)
- [libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py](libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py)
- [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/es_kb_service.py](libs/chatchat-server/chatchat/server/knowledge_base/kb_service/es_kb_service.py)
- [libs/chatchat-server/chatchat/settings.py](libs/chatchat-server/chatchat/settings.py)
- [libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/client.py](libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/client.py)
- [libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/tools.py](libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/tools.py)
- [libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_knowledge_output_parsers.py](libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_knowledge_output_parsers.py)
- [libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_tools.py](libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_tools.py)
- [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py](libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py)
- [libs/chatchat-server/langchain_chatchat/agents/react/create_prompt_template.py](libs/chatchat-server/langchain_chatchat/agents/react/create_prompt_template.py)
- [libs/chatchat-server/langchain_chatchat/agents/structured_chat/platform_knowledge_bind.py](libs/chatchat-server/langchain_chatchat/agents/structured_chat/platform_knowledge_bind.py)
- [libs/chatchat-server/tests/data/knowledge_base/test_kb_for_migrate/content/readme.md](libs/chatchat-server/tests/data/knowledge_base/test_kb_for_migrate/content/readme.md)
- [libs/chatchat-server/tests/integration_tests/mcp_platform_tools/test_mcp_platform_tools.py](libs/chatchat-server/tests/integration_tests/mcp_platform_tools/test_mcp_platform_tools.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Langchain-Chatchat system architecture, explaining how the major components interact to deliver RAG (Retrieval-Augmented Generation) and Agent capabilities. It covers the three-tier architecture, configuration management, and core execution flows.

For detailed information on specific subsystems:
- **Configuration details and YAML file structure**: See [Configuration System](#3.2)
- **Model backend integration and API compatibility**: See [Model Integration Layer](#3.3)  
- **Database schemas and file storage**: See [Data Layer and Persistence](#3.4)
- **Agent types and tool execution**: See [Agent and Tool System](#4)
- **Vector store implementations**: See [Knowledge Base System](#5)

## Architectural Overview

Langchain-Chatchat implements a **three-tier architecture** separating presentation, business logic, and data concerns:

```mermaid
graph TB
    subgraph "Presentation Layer"
        WebUI["WebUI (Streamlit)<br/>Port 8501<br/>dialogue_page.py<br/>mcp_management_page.py"]
    end
    
    subgraph "API Gateway Layer"
        APIServer["API Server (FastAPI)<br/>Port 7861<br/>chat_routes.py<br/>kb_routes.py<br/>mcp_routes.py"]
    end
    
    subgraph "Business Logic Layer"
        ChatEngine["Chat Engine<br/>chat.py<br/>file_chat.py"]
        AgentSystem["Agent System<br/>PlatformToolsRunnable<br/>agents_registry()"]
        KBService["KB Service<br/>KBService<br/>FaissKBService<br/>MilvusKBService"]
        ToolFactory["Tool Factory<br/>@regist_tool<br/>AdapterAllTool"]
        MCPClient["MCP Client<br/>MultiServerMCPClient<br/>MCPStructuredTool"]
    end
    
    subgraph "External Services"
        ModelBackends["Model Backends<br/>Xinference (Port 9997)<br/>Ollama (Port 11434)<br/>One API (Port 3000)"]
    end
    
    subgraph "Data Layer"
        DB["Database<br/>SQLALCHEMY_DATABASE_URI<br/>info.db"]
        VectorDB["Vector Stores<br/>FAISS/Milvus/ES<br/>KB_ROOT_PATH"]
        FileSystem["File Storage<br/>CHATCHAT_ROOT/data<br/>BASE_TEMP_DIR"]
    end
    
    subgraph "Configuration"
        Settings["Settings Classes<br/>BasicSettings<br/>ApiModelSettings<br/>KBSettings<br/>ToolSettings<br/>PromptSettings"]
    end
    
    WebUI -->|HTTP/SSE| APIServer
    APIServer --> ChatEngine
    APIServer --> KBService
    APIServer --> MCPClient
    
    ChatEngine --> AgentSystem
    ChatEngine --> KBService
    AgentSystem --> ToolFactory
    AgentSystem --> MCPClient
    
    ChatEngine -->|OpenAI API| ModelBackends
    AgentSystem -->|OpenAI API| ModelBackends
    
    ChatEngine --> DB
    KBService --> VectorDB
    KBService --> FileSystem
    ChatEngine --> FileSystem
    
    Settings -.->|Configures| APIServer
    Settings -.->|Configures| ChatEngine
    Settings -.->|Configures| AgentSystem
    Settings -.->|Configures| KBService
```

**Sources:** [README.md:1-372](), [libs/chatchat-server/chatchat/settings.py:1-99]()

## Component Layers

### Presentation Layer

The **WebUI** runs on Streamlit and provides the user interface on port 8501 by default. Key configuration:

| Setting | Default | Description |
|---------|---------|-------------|
| `DEFAULT_BIND_HOST` | `0.0.0.0` (Linux) / `127.0.0.1` (Windows) | Server bind address |
| `WEBUI_SERVER.port` | `8501` | WebUI server port |

The WebUI communicates with the API server using standard HTTP requests and receives streaming responses via Server-Sent Events (SSE).

**Sources:** [libs/chatchat-server/chatchat/settings.py:104-114]()

### API Gateway Layer

The **API Server** is built with FastAPI and exposes RESTful endpoints on port 7861. All routes follow OpenAI-compatible specifications where applicable:

| Route Module | Purpose | Key Endpoints |
|--------------|---------|---------------|
| `chat_routes.py` | LLM conversations | `/chat/completions`, `/chat/feedback` |
| `kb_routes.py` | Knowledge base operations | `/knowledge_base/create_kb`, `/knowledge_base/upload_docs` |
| `mcp_routes.py` | MCP connection management | `/mcp/connections`, `/mcp/profile` |
| `server_routes.py` | Server status | `/server/configs`, `/server/list_search_engines` |

**Sources:** [libs/chatchat-server/chatchat/settings.py:110-114]()

### Business Logic Layer

The business logic layer contains five major subsystems:

#### 1. Chat Engine
Coordinates conversation flow, manages history, and routes requests to appropriate handlers. Main entry point is the `chat()` function.

#### 2. Agent System  
The `PlatformToolsRunnable` class orchestrates agent execution:

```mermaid
graph LR
    AgentInput["Agent Input<br/>{input, chat_history,<br/>intermediate_steps}"]
    AgentRegistry["agents_registry()<br/>Factory Function"]
    AgentExecutor["PlatformToolsAgentExecutor<br/>Execution Loop"]
    OutputParser["PlatformToolsAgentOutputParser<br/>Parse LLM Output"]
    
    AgentInput --> AgentRegistry
    AgentRegistry -->|Returns| AgentExecutor
    AgentExecutor -->|Streams| OutputParser
    OutputParser -->|PlatformToolsAction<br/>PlatformToolsFinish| AgentInput
```

Supported agent types are registered via `agents_registry()`:
- `platform-knowledge-mode` - XML-based output format with MCP tool support
- `platform-agent` - Standard OpenAI function calling
- `glm3` - Optimized for ChatGLM3/GLM-4 models
- `qwen` - Optimized for Qwen series models
- `tool-calling` - Native function calling for compatible models

**Sources:** [libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py:46-226](), [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:114-158]()

#### 3. Knowledge Base Service
The `KBService` class hierarchy provides an abstraction over different vector stores:

```mermaid
classDiagram
    class KBService {
        <<abstract>>
        +kb_name: str
        +embed_model: str
        +vs_type() str
        +do_search(query, top_k, score_threshold)
        +do_add_doc(docs)
        +do_delete_doc(kb_file)
    }
    
    class FaissKBService {
        +vs_path: Path
        +db: FAISS
    }
    
    class MilvusKBService {
        +host: str
        +port: int
        +db: Milvus
    }
    
    class ESKBService {
        +es_client_python: Elasticsearch
        +db: ElasticsearchStore
    }
    
    class PGKBService {
        +connection_uri: str
        +db: PGVector
    }
    
    KBService <|-- FaissKBService
    KBService <|-- MilvusKBService
    KBService <|-- ESKBService
    KBService <|-- PGKBService
```

The active implementation is determined by `KBSettings.DEFAULT_VS_TYPE`.

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/es_kb_service.py:24-134]()

#### 4. Tool Factory
Tools are registered using the `@regist_tool` decorator and wrapped in the `AdapterAllTool` class. The factory pattern in `PlatformToolsRunnable.paser_all_tools()` instantiates tools based on type configuration.

**Sources:** [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:160-174]()

#### 5. MCP Client
The `MultiServerMCPClient` manages connections to external Model Context Protocol servers:

```mermaid
graph TB
    MCPClient["MultiServerMCPClient<br/>connections: dict"]
    StdioConn["StdioConnection<br/>command, args, env"]
    SSEConn["SSEConnection<br/>url, headers"]
    ClientSession["ClientSession<br/>read, write"]
    MCPStructuredTool["MCPStructuredTool<br/>server_name, name,<br/>args_schema"]
    
    MCPClient -->|Creates| StdioConn
    MCPClient -->|Creates| SSEConn
    StdioConn -->|Spawns| ClientSession
    SSEConn -->|Connects| ClientSession
    ClientSession -->|Loads| MCPStructuredTool
    MCPClient -->|get_tools()| MCPStructuredTool
```

MCP tools are dynamically loaded and wrapped as LangChain-compatible `BaseTool` instances.

**Sources:** [libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/client.py:66-119](), [libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/tools.py:25-147]()

## Request Flow Through the System

The following sequence diagram shows a complete request flow from user input to streaming response, using actual class and function names:

```mermaid
sequenceDiagram
    participant User
    participant WebUI as dialogue_page
    participant API as chat_routes
    participant Chat as chat.py::chat()
    participant AgentExec as PlatformToolsAgentExecutor
    participant LLM as ChatPlatformAI
    participant Tool as AdapterAllTool
    participant DB as SQLALCHEMY_DATABASE_URI
    
    User->>WebUI: Enter query
    WebUI->>WebUI: get_messages_history()
    WebUI->>API: POST /chat/completions
    
    API->>DB: add_message_to_db()
    API->>Chat: chat(query, history, tools)
    Chat->>Chat: create_models_from_config()
    Chat->>DB: filter_message(conversation_id)
    
    Chat->>AgentExec: ainvoke({input, chat_history,<br/>intermediate_steps})
    
    loop Agent Loop
        AgentExec->>LLM: Generate action
        LLM-->>AgentExec: PlatformToolsAction
        AgentExec->>Tool: _arun(**tool_input)
        Tool-->>AgentExec: BaseToolOutput
        AgentExec->>LLM: Process observation
    end
    
    AgentExec-->>Chat: PlatformToolsFinish
    
    loop SSE Stream
        Chat-->>API: callback.aiter()
        API-->>WebUI: Server-Sent Event
        WebUI->>WebUI: update_msg()
        WebUI-->>User: Display chunk
    end
    
    Chat->>DB: update_message()
```

**Key execution points:**

1. **WebUI** (`dialogue_page`) retrieves conversation history
2. **API** (`chat_routes.py`) receives OpenAI-format request, stores message
3. **Chat** (`chat.py::chat()`) creates model instances and agent executor
4. **AgentExecutor** (`PlatformToolsAgentExecutor`) runs the agent loop:
   - Calls `ChatPlatformAI` to generate actions
   - Executes tools via `AdapterAllTool._arun()`
   - Repeats until `PlatformToolsFinish` received
5. **Callback Handler** (`AgentExecutorAsyncIteratorCallbackHandler`) streams events
6. **API** converts events to SSE format
7. **WebUI** updates display incrementally

**Sources:** [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:259-378](), [libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py:46-55]()

## Key Abstractions and Classes

| Class/Function | Location | Purpose |
|----------------|----------|---------|
| `PlatformToolsRunnable` | [langchain_chatchat/agents/platform_tools/base.py:114-379]() | Main orchestrator for agent execution, manages tools and MCP connections |
| `agents_registry()` | [chatchat/server/agents_registry/agents_registry.py:46-226]() | Factory function returning configured `AgentExecutor` based on agent type |
| `PlatformToolsAgentExecutor` | `langchain_chatchat/agents/all_tools_agent.py` | Extends LangChain `AgentExecutor` with custom tool handling |
| `PlatformToolsAgentOutputParser` | [langchain_chatchat/agents/output_parsers/platform_tools.py:60-108]() | Parses LLM output into `AgentAction` or `AgentFinish` objects |
| `MultiServerMCPClient` | [langchain_chatchat/agent_toolkits/mcp_kit/client.py:66-316]() | Manages multiple MCP server connections (stdio/SSE) |
| `MCPStructuredTool` | [langchain_chatchat/agent_toolkits/mcp_kit/tools.py:25-27]() | LangChain tool wrapper for MCP tools |
| `KBService` | `chatchat/server/knowledge_base/kb_service/base.py` | Abstract base for vector store implementations |
| `ChatPlatformAI` | `langchain_chatchat/chat_models/base.py` | OpenAI-compatible LLM wrapper |
| `AdapterAllTool` | `langchain_chatchat/agent_toolkits/all_tools/tool.py` | Base class for built-in tools |
| `Settings` classes | [chatchat/settings.py:25-617]() | Configuration management (Basic, KB, ApiModel, Tool, Prompt) |

**Sources:** [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:1-379](), [libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py:1-227](), [libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/client.py:1-316]()

## Configuration Architecture

All configuration is managed through YAML files loaded into Pydantic settings classes:

| Settings Class | YAML File | Purpose |
|----------------|-----------|---------|
| `BasicSettings` | `basic_settings.yaml` | Server ports, paths, logging, CORS |
| `ApiModelSettings` | `model_settings.yaml` | LLM/embedding models, platform configs |
| `KBSettings` | `kb_settings.yaml` | Vector store type, chunking, retrieval params |
| `ToolSettings` | `tool_settings.yaml` | Tool enable/disable, API keys |
| `PromptSettings` | `prompt_settings.yaml` | System prompts, agent templates |

Configuration values are accessed via singleton pattern with automatic file monitoring for hot-reload:

```python
from chatchat.settings import Settings

# Access configuration
default_llm = Settings.model_settings.DEFAULT_LLM_MODEL
kb_root = Settings.basic_settings.KB_ROOT_PATH
```

The `CHATCHAT_ROOT` environment variable determines the base directory for all data and configuration files.

**Sources:** [libs/chatchat-server/chatchat/settings.py:14-617](), [libs/chatchat-server/chatchat/pydantic_settings_file.py:175-256]()

## Model Integration Strategy

Langchain-Chatchat achieves model-agnostic operation through **OpenAI API compatibility**:

```mermaid
graph TB
    Agent["Agent/Chat Logic"]
    ChatPlatformAI["ChatPlatformAI<br/>(OpenAI SDK)"]
    
    subgraph "Model Platforms"
        Xinference["Xinference<br/>localhost:9997/v1"]
        Ollama["Ollama<br/>localhost:11434/v1"]
        OneAPI["One API<br/>localhost:3000/v1"]
        OpenAI["OpenAI<br/>api.openai.com/v1"]
    end
    
    Agent -->|Uses| ChatPlatformAI
    ChatPlatformAI -->|api_base_url| Xinference
    ChatPlatformAI -->|api_base_url| Ollama
    ChatPlatformAI -->|api_base_url| OneAPI
    ChatPlatformAI -->|api_base_url| OpenAI
```

Each platform is configured in `MODEL_PLATFORMS` with:
- `api_base_url` - OpenAI-compatible endpoint
- `api_key` - Authentication token
- `llm_models` - Available LLM model names
- `embed_models` - Available embedding model names
- `auto_detect_model` - Whether to query platform for available models

**Sources:** [libs/chatchat-server/chatchat/settings.py:258-464]()

## Data Flow and Persistence

The system maintains three types of persistent state:

| Data Type | Storage | Location Variable | Purpose |
|-----------|---------|-------------------|---------|
| Conversation history | SQLite/PostgreSQL | `SQLALCHEMY_DATABASE_URI` | Message records, metadata |
| Vector embeddings | FAISS/Milvus/ES/PG | `KB_ROOT_PATH` | Semantic search indexes |
| Original documents | File system | `KB_ROOT_PATH` | Source files for knowledge bases |
| Temporary files | File system | `BASE_TEMP_DIR` | File upload staging, temp RAG |
| Generated media | File system | `MEDIA_PATH` | AI-generated images/audio |

The database schema tracks:
- `conversation_messages` - User/assistant messages
- `knowledge_file` - File metadata and processing status  
- `knowledge_base` - KB configuration and statistics
- `mcp_connection` - MCP server connection configs
- `mcp_profile` - Global MCP settings

**Sources:** [libs/chatchat-server/chatchat/settings.py:86-99]()

## Agent Output Streaming

Agent execution generates typed events streamed to the client:

```mermaid
graph LR
    AgentCallback["AgentExecutorAsync<br/>IteratorCallbackHandler"]
    
    Events["Event Types:<br/>- llm_start<br/>- llm_new_token<br/>- llm_end<br/>- agent_action<br/>- tool_start<br/>- tool_end<br/>- agent_finish"]
    
    Wrapper["PlatformToolsRunnable<br/>.invoke()"]
    
    TypedEvents["Typed Events:<br/>- PlatformToolsLLMStatus<br/>- PlatformToolsAction<br/>- PlatformToolsActionToolStart<br/>- PlatformToolsActionToolEnd<br/>- PlatformToolsFinish"]
    
    AgentCallback -->|callback.aiter()| Events
    Events --> Wrapper
    Wrapper -->|AsyncIterator| TypedEvents
```

This streaming architecture enables real-time UI updates showing:
- LLM reasoning process
- Tool calls being made
- Intermediate results
- Final answers

**Sources:** [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:259-378]()

---

# Page: Core Architecture Overview

# Core Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [docs/install/README_text2sql.md](docs/install/README_text2sql.md)
- [libs/chatchat-server/chatchat/server/agent/tools_factory/search_local_knowledgebase.py](libs/chatchat-server/chatchat/server/agent/tools_factory/search_local_knowledgebase.py)
- [libs/chatchat-server/chatchat/server/agent/tools_factory/text2image.py](libs/chatchat-server/chatchat/server/agent/tools_factory/text2image.py)
- [libs/chatchat-server/chatchat/server/agent/tools_factory/text2sql.py](libs/chatchat-server/chatchat/server/agent/tools_factory/text2sql.py)
- [libs/chatchat-server/chatchat/server/api_server/chat_routes.py](libs/chatchat-server/chatchat/server/api_server/chat_routes.py)
- [libs/chatchat-server/chatchat/server/api_server/server_routes.py](libs/chatchat-server/chatchat/server/api_server/server_routes.py)
- [libs/chatchat-server/chatchat/server/chat/chat.py](libs/chatchat-server/chatchat/server/chat/chat.py)
- [libs/chatchat-server/chatchat/server/chat/completion.py](libs/chatchat-server/chatchat/server/chat/completion.py)
- [libs/chatchat-server/chatchat/server/chat/file_chat.py](libs/chatchat-server/chatchat/server/chat/file_chat.py)
- [libs/chatchat-server/chatchat/server/utils.py](libs/chatchat-server/chatchat/server/utils.py)
- [libs/chatchat-server/chatchat/startup.py](libs/chatchat-server/chatchat/startup.py)
- [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py](libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py)
- [libs/chatchat-server/langchain_chatchat/agent_toolkits/all_tools/tool.py](libs/chatchat-server/langchain_chatchat/agent_toolkits/all_tools/tool.py)
- [libs/chatchat-server/tests/api/test_server_state_api.py](libs/chatchat-server/tests/api/test_server_state_api.py)

</details>



## Purpose and Scope

This page describes the **three-tier architecture** of Langchain-Chatchat: the WebUI layer (Streamlit), API Gateway layer (FastAPI), and the backend business logic layer. It explains how HTTP requests flow through these layers and identifies the key code entry points for each component.

For detailed information about:
- Configuration files and settings management, see [Configuration System](#3.2)
- Model backend integration and OpenAI compatibility, see [Model Integration Layer](#3.3)  
- Database schema and persistence, see [Data Layer and Persistence](#3.4)

---

## Three-Tier Architecture

Langchain-Chatchat follows a **layered architecture** that separates user interaction, API routing, and business logic into distinct tiers. This design enables:

- **Independent scaling** of UI and API components
- **Multiple access methods** (WebUI or direct API calls)
- **OpenAI SDK compatibility** for easy client integration

### Architecture Diagram

```mermaid
graph TB
    subgraph "Tier 1: User Interface"
        Browser["Web Browser"]
        WebUI["dialogue_page()<br/>Port 8501<br/>chatchat/webui_pages/dialogue/dialogue.py"]
    end
    
    subgraph "Tier 2: API Gateway"
        ChatRoutes["chat_completions()<br/>/chat/completions<br/>chatchat/server/api_server/chat_routes.py"]
        KBRoutes["/knowledge_base/*<br/>kb_routes.py"]
        ServerRoutes["/server/*<br/>server_routes.py"]
    end
    
    subgraph "Tier 3: Backend Business Logic"
        ChatFunc["chat()<br/>chatchat/server/chat/chat.py"]
        KBChat["kb_chat()<br/>chatchat/server/chat/kb_chat.py"]
        FileChat["file_chat()<br/>chatchat/server/chat/file_chat.py"]
        
        subgraph "Agent System"
            CreateModels["create_models_from_config()"]
            CreateChains["create_models_chains()"]
            AgentExec["PlatformToolsRunnable"]
        end
        
        subgraph "Supporting Services"
            KBService["KB Service Factory"]
            ToolRegistry["@regist_tool decorated tools"]
            MCPClient["MultiServerMCPClient"]
        end
    end
    
    subgraph "Data & External"
        DB[("SQLite/PostgreSQL<br/>message_repository")]
        VectorDB[("FAISS/Milvus<br/>Vector Stores")]
        ModelBackend["Xinference/Ollama<br/>Port 9997"]
    end
    
    Browser -->|HTTP| WebUI
    WebUI -->|openai.Client| ChatRoutes
    ChatRoutes --> ChatFunc
    ChatRoutes --> KBChat
    ChatRoutes --> FileChat
    
    ChatFunc --> CreateModels
    ChatFunc --> CreateChains
    CreateChains --> AgentExec
    
    AgentExec --> ToolRegistry
    AgentExec --> MCPClient
    AgentExec --> ModelBackend
    
    KBChat --> KBService
    KBService --> VectorDB
    
    ChatFunc --> DB
    KBChat --> DB
```

**Sources:** [libs/chatchat-server/chatchat/startup.py:40-69](), [libs/chatchat-server/chatchat/startup.py:72-173](), [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:149-586](), [libs/chatchat-server/chatchat/server/api_server/chat_routes.py:45-125](), [libs/chatchat-server/chatchat/server/chat/chat.py:134-318]()

---

## Tier 1: WebUI Layer (Streamlit)

The WebUI layer provides a browser-based interface built with **Streamlit**. It communicates with the API server using the **OpenAI Python SDK**, allowing it to use the same client code as external applications.

### Key Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `dialogue_page()` | [chatchat/webui_pages/dialogue/dialogue.py:149-586]() | Main chat interface function |
| `chat_box` | [chatchat/webui_pages/dialogue/dialogue.py:27]() | ChatBox instance for message management |
| `run_webui()` | [chatchat/startup.py:72-173]() | Webui server startup with Streamlit bootstrap |

### OpenAI Client Integration

The WebUI constructs an `openai.Client` pointing to the local API server:

```python
client = openai.Client(base_url=f"{api_address()}/chat", api_key="NONE", timeout=100000)
```

**Source:** [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:394]()

This allows the WebUI to call `client.chat.completions.create()` with standard OpenAI SDK parameters, which are then routed to the local FastAPI server.

### Session Management

The WebUI maintains conversation state using Streamlit's session state:

| Function | Purpose |
|----------|---------|
| `save_session()` | Persists chat context from session state |
| `restore_session()` | Loads chat context into session state |
| `get_messages_history()` | Retrieves formatted message history for LLM input |

**Source:** [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:30-77]()

---

## Tier 2: API Gateway Layer (FastAPI)

The API Gateway exposes **OpenAI-compatible REST endpoints** implemented with FastAPI. All endpoints follow the OpenAI API specification, enabling direct use of the OpenAI SDK with the local server.

### Primary Endpoints

```mermaid
graph LR
    Client["OpenAI Client"]
    
    subgraph "chat_routes.py"
        Completions["/chat/completions<br/>chat_completions()"]
        KBChat["/kb_chat<br/>kb_chat()"]
        FileChat["/file_chat<br/>file_chat()"]
        Feedback["/feedback<br/>chat_feedback()"]
    end
    
    subgraph "kb_routes.py"
        ListKB["/knowledge_base/list_knowledge_bases"]
        CreateKB["/knowledge_base/create_knowledge_base"]
        UploadDocs["/knowledge_base/upload_docs"]
    end
    
    subgraph "server_routes.py"
        GetConfigs["/server/configs"]
        GetPrompt["/server/get_prompt_template"]
    end
    
    Client --> Completions
    Client --> KBChat
    Client --> FileChat
```

**Sources:** [libs/chatchat-server/chatchat/server/api_server/chat_routes.py](), [libs/chatchat-server/chatchat/server/api_server/server_routes.py]()

### OpenAI Compatibility Layer

The `/chat/completions` endpoint accepts standard OpenAI parameters:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `messages` | List[Dict] | Chat history in OpenAI message format |
| `model` | str | Model name (maps to configured models) |
| `tools` | List[str/Dict] | Tool names or OpenAI tool schemas |
| `tool_choice` | str/Dict | Specific tool to invoke |
| `stream` | bool | Enable SSE streaming |
| `max_tokens` | int | Token limit for response |

**Source:** [libs/chatchat-server/chatchat/server/api_server/api_schemas.py]()

The endpoint performs **tool name resolution**, converting string tool names to full OpenAI tool schemas:

```python
if isinstance(body.tools, list):
    for i in range(len(body.tools)):
        if isinstance(body.tools[i], str):
            if t := get_tool(body.tools[i]):
                body.tools[i] = {
                    "type": "function",
                    "function": {
                        "name": t.name,
                        "description": t.description,
                        "parameters": t.args,
                    },
                }
```

**Source:** [libs/chatchat-server/chatchat/server/api_server/chat_routes.py:78-89]()

### Server Initialization

The API server is launched by `run_api_server()` which:

1. Imports `create_app()` from `server_app.py`
2. Configures HTTP client settings via `set_httpx_config()`
3. Starts uvicorn on configured host/port

**Source:** [libs/chatchat-server/chatchat/startup.py:40-69]()

---

## Tier 3: Backend Business Logic

The backend layer contains the core chat, RAG, and agent execution logic. It is organized into specialized modules:

### Module Organization

```mermaid
graph TB
    subgraph "Chat Module<br/>chatchat/server/chat/"
        ChatPy["chat.py<br/>Agent-based chat"]
        KBChatPy["kb_chat.py<br/>Knowledge base RAG"]
        FileChatPy["file_chat.py<br/>Temporary file RAG"]
        CompletionPy["completion.py<br/>Simple LLM completion"]
    end
    
    subgraph "Agent Module<br/>chatchat/server/agents_registry/"
        AgentRegistry["agents_registry.py<br/>Agent factory function"]
        PlatformKnowledge["platform-knowledge-mode"]
        PlatformAgent["platform-agent"]
        GLM3["glm3"]
        Qwen["qwen"]
    end
    
    subgraph "Tools Module<br/>chatchat/server/agent/tools_factory/"
        SearchKB["search_local_knowledgebase.py"]
        Text2SQL["text2sql.py"]
        SearchNet["search_internet.py"]
        Text2Image["text2image.py"]
        ToolsRegistry["tools_registry.py<br/>@regist_tool decorator"]
    end
    
    subgraph "Knowledge Base Module<br/>chatchat/server/knowledge_base/"
        KBService["kb_service/*<br/>FaissKBService, MilvusKBService"]
        KBUtils["utils.py<br/>Document processing"]
        KBCache["kb_cache/faiss_cache.py<br/>memo_faiss_pool"]
    end
    
    ChatPy --> AgentRegistry
    ChatPy --> ToolsRegistry
    KBChatPy --> KBService
    FileChatPy --> KBCache
    
    AgentRegistry --> PlatformKnowledge
    AgentRegistry --> PlatformAgent
```

**Sources:** [libs/chatchat-server/chatchat/server/chat/](), [libs/chatchat-server/chatchat/server/agents_registry/](), [libs/chatchat-server/chatchat/server/agent/tools_factory/]()

### Core Chat Function

The `chat()` function in [chatchat/server/chat/chat.py:134-318]() orchestrates the entire agent execution flow:

**Function Signature:**
```python
async def chat(
    query: str,
    metadata: dict = {},
    conversation_id: str = "",
    message_id: str = None,
    history_len: int = -1,
    stream: bool = True,
    chat_model_config: dict = {},
    tool_config: dict = {},
    use_mcp: bool = False,
    max_tokens: int = None,
)
```

**Execution Steps:**

1. **Model Creation** - `create_models_from_config()` initializes LLM and action models
2. **Chain Creation** - `create_models_chains()` builds the agent executor with tools
3. **Database Logging** - `add_message_to_db()` persists the user query
4. **Agent Invocation** - `full_chain.invoke()` executes the agent loop
5. **Event Streaming** - Yields `OpenAIChatOutput` events to client
6. **Result Persistence** - `update_message()` saves final response and metadata

**Source:** [libs/chatchat-server/chatchat/server/chat/chat.py:134-318]()

### Model Initialization

The `create_models_from_config()` function creates model instances based on configuration:

```python
def create_models_from_config(configs, callbacks, stream, max_tokens):
    configs = configs or Settings.model_settings.LLM_MODEL_CONFIG
    models = {}
    prompts = {}
    for model_type, params in configs.items():
        model_name = params.get("model", "").strip() or get_default_llm()
        if model_type == "action_model":
            llm_params = get_ChatPlatformAIParams(...)
            model_instance = ChatPlatformAI(**llm_params)
        else:
            model_instance = get_ChatOpenAI(...)
        models[model_type] = model_instance
        prompt_template = get_prompt_template(type=model_type, name=prompt_name)
        prompts[model_type] = prompt_template
    return models, prompts
```

**Source:** [libs/chatchat-server/chatchat/server/chat/chat.py:43-73]()

### Agent Chain Creation

The `create_models_chains()` function assembles the agent executor:

1. **History Retrieval** - Calls `filter_message()` to get conversation history from database
2. **Intermediate Steps Recovery** - Deserializes previous agent actions from metadata
3. **MCP Connection Setup** - Configures Model Context Protocol connections if enabled
4. **Agent Executor Creation** - Calls `PlatformToolsRunnable.create_agent_executor()`

**Source:** [libs/chatchat-server/chatchat/server/chat/chat.py:76-131]()

The resulting chain structure:
```python
full_chain = {"chat_input": lambda x: x["input"]} | agent_executor
```

---

## Request Flow: User Query to Response

The following sequence diagram traces a complete request from browser to model and back:

```mermaid
sequenceDiagram
    participant Browser
    participant dialogue_page as dialogue_page()<br/>dialogue.py
    participant openai_client as openai.Client
    participant chat_completions as chat_completions()<br/>chat_routes.py
    participant chat_func as chat()<br/>chat.py
    participant create_models as create_models_from_config()
    participant create_chains as create_models_chains()
    participant filter_msg as filter_message()<br/>message_repository
    participant agent_exec as PlatformToolsRunnable
    participant tools as Tool Functions
    participant llm as LLM Backend<br/>Xinference
    participant update_msg as update_message()<br/>message_repository
    
    Browser->>dialogue_page: User enters query
    dialogue_page->>dialogue_page: get_messages_history()
    dialogue_page->>openai_client: client.chat.completions.create()
    openai_client->>chat_completions: POST /chat/completions
    
    chat_completions->>chat_completions: Tool name resolution
    chat_completions->>chat_func: await chat(query, tools, ...)
    
    chat_func->>create_models: Initialize models
    create_models-->>chat_func: models, prompts
    
    chat_func->>create_chains: Build agent chain
    create_chains->>filter_msg: Get conversation history
    filter_msg-->>create_chains: messages, intermediate_steps
    create_chains->>agent_exec: PlatformToolsRunnable.create_agent_executor()
    agent_exec-->>create_chains: agent_executor
    create_chains-->>chat_func: full_chain
    
    chat_func->>chat_func: add_message_to_db(query)
    chat_func->>agent_exec: full_chain.invoke({"input": query})
    
    loop Agent Execution Loop
        agent_exec->>llm: Generate action/response
        llm-->>agent_exec: Action or Final Answer
        
        alt Tool Invocation
            agent_exec->>tools: Execute tool(args)
            tools-->>agent_exec: Observation
            agent_exec->>chat_func: PlatformToolsActionToolStart
            chat_func->>openai_client: SSE: tool_start event
            openai_client->>dialogue_page: Stream chunk
            agent_exec->>chat_func: PlatformToolsActionToolEnd
            chat_func->>openai_client: SSE: tool_end event
            openai_client->>dialogue_page: Stream chunk
        else Final Answer
            agent_exec->>chat_func: PlatformToolsFinish
            chat_func->>openai_client: SSE: agent_finish event
            openai_client->>dialogue_page: Stream chunk
        end
    end
    
    chat_func->>update_msg: update_message(response, metadata)
    update_msg-->>chat_func: Success
    
    chat_func-->>openai_client: Complete
    openai_client-->>dialogue_page: Complete
    dialogue_page->>Browser: Display final response
```

**Sources:** [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:360-527](), [libs/chatchat-server/chatchat/server/api_server/chat_routes.py:45-125](), [libs/chatchat-server/chatchat/server/chat/chat.py:134-318]()

### Event Types

During streaming, the backend emits structured events that the WebUI renders incrementally:

| Event Type | Class | Purpose |
|------------|-------|---------|
| `llm_start` | `PlatformToolsLLMStatus` | LLM begins generating |
| `llm_new_token` | `PlatformToolsLLMStatus` | Token streamed from LLM |
| `llm_end` | `PlatformToolsLLMStatus` | LLM completes generation |
| `tool_start` | `PlatformToolsActionToolStart` | Tool invocation begins |
| `tool_end` | `PlatformToolsActionToolEnd` | Tool returns observation |
| `agent_finish` | `PlatformToolsFinish` | Agent execution complete |

**Source:** [libs/chatchat-server/chatchat/server/chat/chat.py:190-275]()

---

## Key Entry Points

The following table maps **user-facing operations** to **code entry points**:

| User Action | WebUI Entry Point | API Entry Point | Backend Entry Point |
|-------------|-------------------|-----------------|---------------------|
| Start chat conversation | `dialogue_page()` | `/chat/completions` | `chat()` |
| Query knowledge base | `dialogue_page()` with KB tool | `/chat/completions` with tools | `search_local_knowledgebase()` |
| Upload and chat with file | File upload widget | `/file_chat` | `file_chat()` |
| Execute database query | `dialogue_page()` with text2sql tool | `/chat/completions` with tools | `text2sql()` |
| Generate image | `dialogue_page()` with text2images tool | `/chat/completions` with tools | `text2images()` |
| Manage knowledge bases | KB management page | `/knowledge_base/*` | KB service methods |
| Configure models | Settings page | `/server/configs` | `get_config_platforms()` |

### Startup Sequence

When `chatchat start -a` is executed:

1. **Main Process** - `main()` in [startup.py:349-373]() parses CLI arguments
2. **DB Initialization** - `create_tables()` creates database schema
3. **Process Forking**:
   - **API Process** - `run_api_server()` starts FastAPI on port 7861
   - **WebUI Process** - `run_webui()` starts Streamlit on port 8501
4. **Event Signaling** - Each process sets `started_event` when ready
5. **Info Display** - `dump_server_info()` prints access URLs

**Source:** [libs/chatchat-server/chatchat/startup.py:208-326]()

---

## Summary

The three-tier architecture provides:

- **Separation of Concerns** - UI, routing, and logic are independently maintainable
- **OpenAI Compatibility** - Standard SDK works with local deployment
- **Flexible Access** - Use WebUI or call API directly
- **Streaming Support** - SSE enables real-time response rendering
- **Extensibility** - New tools and models can be added without changing core architecture

The key design principle is **OpenAI API compatibility**: both the WebUI and external clients use the same OpenAI SDK to communicate with the local FastAPI server, which internally handles tool resolution, agent execution, and model orchestration.

**Sources:** [README.md:1-372](), [libs/chatchat-server/chatchat/startup.py](), [libs/chatchat-server/chatchat/server/api_server/chat_routes.py](), [libs/chatchat-server/chatchat/server/chat/chat.py](), [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/chatchat-server/chatchat/pydantic_settings_file.py](libs/chatchat-server/chatchat/pydantic_settings_file.py)
- [libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py](libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py)
- [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/es_kb_service.py](libs/chatchat-server/chatchat/server/knowledge_base/kb_service/es_kb_service.py)
- [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py](libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py)
- [libs/chatchat-server/chatchat/settings.py](libs/chatchat-server/chatchat/settings.py)
- [libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/client.py](libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/client.py)
- [libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/tools.py](libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/tools.py)
- [libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_knowledge_output_parsers.py](libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_knowledge_output_parsers.py)
- [libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_tools.py](libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_tools.py)
- [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py](libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py)
- [libs/chatchat-server/langchain_chatchat/agents/react/create_prompt_template.py](libs/chatchat-server/langchain_chatchat/agents/react/create_prompt_template.py)
- [libs/chatchat-server/langchain_chatchat/agents/structured_chat/platform_knowledge_bind.py](libs/chatchat-server/langchain_chatchat/agents/structured_chat/platform_knowledge_bind.py)
- [libs/chatchat-server/tests/data/knowledge_base/test_kb_for_migrate/content/readme.md](libs/chatchat-server/tests/data/knowledge_base/test_kb_for_migrate/content/readme.md)
- [libs/chatchat-server/tests/integration_tests/mcp_platform_tools/test_mcp_platform_tools.py](libs/chatchat-server/tests/integration_tests/mcp_platform_tools/test_mcp_platform_tools.py)

</details>



## Purpose and Scope

This document provides a comprehensive explanation of the configuration system in Langchain-Chatchat. It covers the YAML-based settings architecture, the auto-reload mechanism, platform configuration for multiple model backends, and how configuration is accessed throughout the codebase.

For information about how settings are used in specific subsystems:
- Model integration and platform configuration: see [Model Integration Layer](#3.3)
- Knowledge base settings: see [Knowledge Base Architecture](#5.1)
- Tool-specific configuration: see [Tool Framework](#4.2)

---

## Configuration Architecture Overview

The configuration system is built on a hierarchy of `BaseFileSettings` classes that load from YAML files and provide automatic reload when files change. The system uses the `CHATCHAT_ROOT` environment variable to determine the data directory location.

### Configuration Hierarchy Diagram

```mermaid
graph TB
    ENV["Environment Variable<br/>CHATCHAT_ROOT"]
    
    subgraph "Base Classes"
        BaseFileSettings["BaseFileSettings<br/>pydantic_settings_file.py:175"]
        YamlTemplate["YamlTemplate<br/>Template generation"]
    end
    
    subgraph "Settings Classes"
        BasicSettings["BasicSettings<br/>settings.py:25<br/>basic_settings.yaml"]
        KBSettings["KBSettings<br/>settings.py:130<br/>kb_settings.yaml"]
        ApiModelSettings["ApiModelSettings<br/>settings.py:304<br/>model_settings.yaml"]
        ToolSettings["ToolSettings<br/>settings.py:467<br/>tool_settings.yaml"]
        PromptSettings["PromptSettings<br/>settings.py:618<br/>prompt_settings.yaml"]
    end
    
    subgraph "Platform Configuration"
        PlatformConfig["PlatformConfig<br/>settings.py:258<br/>Per-backend model config"]
    end
    
    subgraph "Access Layer"
        Settings["Settings Singleton<br/>Cached access via<br/>_cached_settings"]
    end
    
    ENV -->|"Defines base path"| BasicSettings
    BaseFileSettings -->|"Inherits"| BasicSettings
    BaseFileSettings -->|"Inherits"| KBSettings
    BaseFileSettings -->|"Inherits"| ApiModelSettings
    BaseFileSettings -->|"Inherits"| ToolSettings
    BaseFileSettings -->|"Inherits"| PromptSettings
    
    ApiModelSettings -->|"Contains list"| PlatformConfig
    
    BasicSettings -->|"Accessed via"| Settings
    KBSettings -->|"Accessed via"| Settings
    ApiModelSettings -->|"Accessed via"| Settings
    ToolSettings -->|"Accessed via"| Settings
    PromptSettings -->|"Accessed via"| Settings
    
    YamlTemplate -.->|"Generates"| BasicSettings
    YamlTemplate -.->|"Generates"| KBSettings
    YamlTemplate -.->|"Generates"| ApiModelSettings
    YamlTemplate -.->|"Generates"| ToolSettings
    YamlTemplate -.->|"Generates"| PromptSettings
```

**Sources:** [chatchat/settings.py:1-1308](), [chatchat/pydantic_settings_file.py:175-227]()

---

## Configuration Files

The system uses five primary YAML configuration files, all stored in the `CHATCHAT_ROOT` directory:

| File | Settings Class | Purpose |
|------|----------------|---------|
| `basic_settings.yaml` | `BasicSettings` | Server configuration, paths, logging, HTTP timeouts |
| `kb_settings.yaml` | `KBSettings` | Knowledge base defaults, vector store configs, text splitting |
| `model_settings.yaml` | `ApiModelSettings` | LLM and embedding model platforms, default models |
| `tool_settings.yaml` | `ToolSettings` | Tool enable/disable flags, API keys, tool-specific parameters |
| `prompt_settings.yaml` | `PromptSettings` | System prompts and templates for different agent types |

### Configuration File Initialization

The `chatchat init` command generates these configuration files with default values:

```mermaid
sequenceDiagram
    participant User
    participant CLI["CLI Command<br/>chatchat init"]
    participant YamlTemplate["YamlTemplate<br/>pydantic_settings_file.py:47"]
    participant Settings["Settings Classes"]
    participant FileSystem["CHATCHAT_ROOT"]
    
    User->>CLI: chatchat init
    CLI->>Settings: Instantiate default settings
    Settings->>YamlTemplate: create_yaml_template()
    YamlTemplate->>YamlTemplate: _create_yaml_object()
    YamlTemplate->>YamlTemplate: Add field comments
    YamlTemplate->>FileSystem: Write *_settings.yaml
    FileSystem-->>User: Configuration files created
```

**Sources:** [chatchat/pydantic_settings_file.py:47-164](), [chatchat/settings.py:25-255]()

---

## Core Settings Classes

### BasicSettings

`BasicSettings` provides fundamental server configuration and path definitions. It uses `@cached_property` decorators to derive paths from `CHATCHAT_ROOT`.

```mermaid
graph LR
    CHATCHAT_ROOT["CHATCHAT_ROOT<br/>Environment Variable"]
    
    BasicSettings["BasicSettings<br/>settings.py:25"]
    
    subgraph "Configuration Properties"
        log_verbose["log_verbose: bool<br/>Enable verbose logging"]
        HTTPX_TIMEOUT["HTTPX_DEFAULT_TIMEOUT<br/>HTTP timeout seconds"]
        API_SERVER["API_SERVER<br/>Host/port config"]
        WEBUI_SERVER["WEBUI_SERVER<br/>WebUI host/port"]
    end
    
    subgraph "Computed Paths"
        DATA_PATH["DATA_PATH<br/>{CHATCHAT_ROOT}/data"]
        LOG_PATH["LOG_PATH<br/>{DATA_PATH}/logs"]
        MEDIA_PATH["MEDIA_PATH<br/>{DATA_PATH}/media"]
        BASE_TEMP_DIR["BASE_TEMP_DIR<br/>{DATA_PATH}/temp"]
        KB_ROOT_PATH["KB_ROOT_PATH<br/>{DATA_PATH}/knowledge_base"]
    end
    
    CHATCHAT_ROOT -->|"Base directory"| BasicSettings
    BasicSettings --> log_verbose
    BasicSettings --> HTTPX_TIMEOUT
    BasicSettings --> API_SERVER
    BasicSettings --> WEBUI_SERVER
    BasicSettings --> DATA_PATH
    DATA_PATH --> LOG_PATH
    DATA_PATH --> MEDIA_PATH
    DATA_PATH --> BASE_TEMP_DIR
    DATA_PATH --> KB_ROOT_PATH
```

**Key Properties:**

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `log_verbose` | `bool` | `False` | Enable detailed logging |
| `HTTPX_DEFAULT_TIMEOUT` | `float` | `300` | HTTP request timeout (seconds) |
| `API_SERVER` | `dict` | `{"host": "0.0.0.0", "port": 7861}` | API server bind configuration |
| `WEBUI_SERVER` | `dict` | `{"host": "0.0.0.0", "port": 8501}` | WebUI server bind configuration |
| `KB_ROOT_PATH` | `str` | `"{CHATCHAT_ROOT}/data/knowledge_base"` | Knowledge base storage path |
| `SQLALCHEMY_DATABASE_URI` | `str` | `"sqlite:///.../info.db"` | Database connection string |

**Sources:** [chatchat/settings.py:25-128]()

---

### KBSettings

`KBSettings` manages knowledge base configuration including vector store backends, chunking parameters, and search engine settings.

**Key Configuration:**

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `DEFAULT_VS_TYPE` | `Literal["faiss", "milvus", ...]` | `"faiss"` | Default vector store type |
| `CHUNK_SIZE` | `int` | `750` | Document chunk size in characters |
| `OVERLAP_SIZE` | `int` | `150` | Overlap between adjacent chunks |
| `VECTOR_SEARCH_TOP_K` | `int` | `3` | Number of vectors to retrieve |
| `SCORE_THRESHOLD` | `float` | `2.0` | Similarity score threshold |
| `ZH_TITLE_ENHANCE` | `bool` | `False` | Enable Chinese title enhancement |
| `kbs_config` | `dict` | Multiple backends | Vector store connection configs |
| `text_splitter_dict` | `dict` | Multiple splitters | Text splitting strategies |

**Vector Store Configuration Example:**

The `kbs_config` dictionary contains connection parameters for each supported vector store:

```yaml
kbs_config:
  faiss: {}  # No additional config needed
  milvus:
    host: "127.0.0.1"
    port: "19530"
    user: ""
    password: ""
    secure: false
  pg:
    connection_uri: "postgresql://postgres:postgres@127.0.0.1:5432/langchain_chatchat"
  es:
    scheme: "http"
    host: "127.0.0.1"
    port: "9200"
    user: ""
    password: ""
```

**Sources:** [chatchat/settings.py:130-255]()

---

### ApiModelSettings and PlatformConfig

`ApiModelSettings` manages model platform configurations. It contains a list of `PlatformConfig` objects, each representing a model serving backend (Xinference, Ollama, OneAPI, OpenAI, etc.).

```mermaid
graph TB
    ApiModelSettings["ApiModelSettings<br/>settings.py:304"]
    
    subgraph "Global Model Settings"
        DEFAULT_LLM["DEFAULT_LLM_MODEL<br/>Default LLM name"]
        DEFAULT_EMB["DEFAULT_EMBEDDING_MODEL<br/>Default embedding model"]
        HISTORY_LEN["HISTORY_LEN<br/>Default history turns"]
        TEMPERATURE["TEMPERATURE<br/>LLM temperature"]
    end
    
    subgraph "Model Platform List"
        PLATFORMS["MODEL_PLATFORMS<br/>List[PlatformConfig]"]
    end
    
    subgraph "PlatformConfig"
        platform_name["platform_name: str<br/>e.g., 'xinference'"]
        platform_type["platform_type<br/>Literal['xinference', 'ollama', ...]"]
        api_base_url["api_base_url: str<br/>OpenAI-compatible endpoint"]
        api_key["api_key: str<br/>Authentication key"]
        auto_detect["auto_detect_model: bool<br/>Auto-discover models"]
        llm_models["llm_models: List[str]<br/>Available LLM models"]
        embed_models["embed_models: List[str]<br/>Available embedding models"]
        text2image_models["text2image_models: List[str]"]
        image2text_models["image2text_models: List[str]"]
        rerank_models["rerank_models: List[str]"]
    end
    
    ApiModelSettings --> DEFAULT_LLM
    ApiModelSettings --> DEFAULT_EMB
    ApiModelSettings --> HISTORY_LEN
    ApiModelSettings --> TEMPERATURE
    ApiModelSettings --> PLATFORMS
    PLATFORMS -->|"Contains"| platform_name
    PLATFORMS -->|"Contains"| platform_type
    PLATFORMS -->|"Contains"| api_base_url
    PLATFORMS -->|"Contains"| api_key
    PLATFORMS -->|"Contains"| auto_detect
    PLATFORMS -->|"Contains"| llm_models
    PLATFORMS -->|"Contains"| embed_models
    PLATFORMS -->|"Contains"| text2image_models
    PLATFORMS -->|"Contains"| image2text_models
    PLATFORMS -->|"Contains"| rerank_models
```

**PlatformConfig Properties:**

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `platform_name` | `str` | `"xinference"` | Unique platform identifier |
| `platform_type` | `Literal` | `"xinference"` | Backend type |
| `api_base_url` | `str` | `"http://127.0.0.1:9997/v1"` | OpenAI-compatible API endpoint |
| `api_key` | `str` | `"EMPTY"` | API authentication key |
| `api_proxy` | `str` | `""` | HTTP proxy for API calls |
| `api_concurrencies` | `int` | `5` | Maximum concurrent requests |
| `auto_detect_model` | `bool` | `False` | Enable automatic model discovery |
| `llm_models` | `List[str]` | `[]` | Available LLM model names |
| `embed_models` | `List[str]` | `[]` | Available embedding model names |

**Auto-Detection Feature:**

When `auto_detect_model=True`, the system queries the platform's model list endpoint at startup. For Xinference, this happens via the `/v1/models` endpoint.

**Sources:** [chatchat/settings.py:258-465]()

---

### ToolSettings

`ToolSettings` provides per-tool configuration with enable/disable flags, API keys, and tool-specific parameters.

**Structure:**

Each tool has a dictionary with its configuration:

```yaml
tool_name:
  use: bool          # Enable/disable the tool
  # Tool-specific parameters...
```

**Example Tool Configurations:**

| Tool | Configuration Keys | Purpose |
|------|-------------------|---------|
| `search_local_knowledgebase` | `use`, `top_k`, `score_threshold`, `conclude_prompt` | Vector search in knowledge bases |
| `search_internet` | `use`, `search_engine_name`, `search_engine_config`, `top_k` | Web search via multiple engines |
| `text2sql` | `use`, `model_name`, `sqlalchemy_connect_str`, `read_only`, `top_k` | Natural language to SQL |
| `text2images` | `use`, `model`, `size` | Image generation |
| `calculate` | `use` | Math calculations via numexpr |
| `amap` | `use`, `api_key` | Amap location/weather services |

**Sources:** [chatchat/settings.py:467-615]()

---

### PromptSettings

`PromptSettings` stores prompt templates for different agent types and use cases. Templates use Jinja2 format (except Agent templates which use f-strings).

**Template Categories:**

| Category | Purpose | Example Keys |
|----------|---------|--------------|
| `preprocess_model` | Intent recognition prompts | `"default"` |
| `llm_model` | Standard LLM conversation | `"default"`, `"with_history"` |
| `rag` | RAG-specific prompts | `"default"`, `"empty"` |
| `action_model` | Agent system prompts | `"default"`, `"glm3"`, `"qwen"`, `"platform-agent"`, `"platform-knowledge-mode"` |

**Agent-Specific Prompts:**

The `action_model` dictionary contains prompts for different agent types. Each agent type has a `SYSTEM_PROMPT` and `HUMAN_MESSAGE` template:

```yaml
action_model:
  glm3:
    SYSTEM_PROMPT: "Answer questions using these tools:\n{tools}"
    HUMAN_MESSAGE: "Let's start! Human:{input}\n\n{agent_scratchpad}"
  
  platform-knowledge-mode:
    SYSTEM_PROMPT: "You are ChatChat, a content manager..."  # Very long prompt
    HUMAN_MESSAGE: "{input}"
```

The `platform-knowledge-mode` prompt is particularly extensive, defining XML-based tool usage format for MCP integration.

**Sources:** [chatchat/settings.py:618-1308]()

---

## Auto-Reload Mechanism

The configuration system implements automatic reload when YAML files are modified, using file modification timestamps as cache keys.

### Auto-Reload Architecture

```mermaid
sequenceDiagram
    participant Code["Application Code"]
    participant Cache["_cached_settings<br/>pydantic_settings_file.py:242"]
    participant KeyMaker["_lazy_load_key<br/>pydantic_settings_file.py:229"]
    participant FileSystem["File System"]
    participant Settings["Settings Instance"]
    
    Code->>Cache: Access Settings
    Cache->>KeyMaker: Generate cache key
    KeyMaker->>FileSystem: os.path.getmtime(yaml_file)
    FileSystem-->>KeyMaker: modification timestamp
    KeyMaker-->>Cache: (class, mtime1, mtime2, ...)
    
    alt Cache Hit (same mtime)
        Cache-->>Code: Return cached instance
    else Cache Miss (file modified)
        Cache->>Settings: __init__()
        Settings->>FileSystem: Load YAML files
        FileSystem-->>Settings: New configuration
        Cache->>Cache: Update cache
        Cache-->>Code: Return new instance
    end
```

**Implementation Details:**

The `_lazy_load_key()` function creates cache keys from file modification times:

```python
def _lazy_load_key(settings: BaseSettings):
    keys = [settings.__class__]
    for n in ["env_file", "json_file", "yaml_file", "toml_file"]:
        key = None
        if file := settings.model_config.get(n):
            if os.path.isfile(file) and os.path.getsize(file) > 0:
                key = int(os.path.getmtime(file))
        keys.append(key)
    return tuple(keys)
```

The `@cached` decorator with `custom_key_maker=_lazy_load_key` automatically reloads when file timestamps change:

```python
@cached(max_size=1, algorithm=CachingAlgorithmFlag.LRU, 
        thread_safe=True, custom_key_maker=_lazy_load_key)
def _cached_settings(settings: _T) -> _T:
    if settings.auto_reload:
        settings.__init__()
    return settings
```

**Sources:** [chatchat/pydantic_settings_file.py:229-255]()

---

## Settings Access Patterns

### Direct Instantiation Pattern

Settings classes are instantiated with their YAML file paths defined in `model_config`:

```python
class BasicSettings(BaseFileSettings):
    model_config = SettingsConfigDict(
        yaml_file=CHATCHAT_ROOT / "basic_settings.yaml"
    )
```

When instantiated, Pydantic automatically loads from the YAML file via custom settings sources.

### Settings Container Pattern

While not explicitly shown in the provided files, the architectural diagrams reference a `SettingsContainer` for centralized access. The typical usage pattern is:

```python
from chatchat.settings import Settings

# Access configuration
kb_config = Settings.kb_settings.kbs_config["milvus"]
default_model = Settings.model_settings.DEFAULT_LLM_MODEL
```

**Sources:** [chatchat/settings.py:25-128](), [chatchat/pydantic_settings_file.py:175-204]()

---

## Platform Configuration in Practice

### Multi-Backend Model Selection

The system iterates through `MODEL_PLATFORMS` to find models:

```mermaid
graph TB
    Request["Model Request<br/>get_ChatPlatformAIParams"]
    
    Platforms["MODEL_PLATFORMS<br/>List of PlatformConfig"]
    
    subgraph "Platform 1: Xinference"
        XF_API["api_base_url<br/>http://127.0.0.1:9997/v1"]
        XF_Models["llm_models<br/>['glm-4', 'qwen2-7b', ...]"]
    end
    
    subgraph "Platform 2: Ollama"
        OL_API["api_base_url<br/>http://127.0.0.1:11434/v1"]
        OL_Models["llm_models<br/>['qwen:7b', 'llama3', ...]"]
    end
    
    subgraph "Platform 3: OneAPI"
        ONE_API["api_base_url<br/>http://127.0.0.1:3000/v1"]
        ONE_Models["llm_models<br/>['chatglm_pro', 'qwen-plus', ...]"]
    end
    
    Match["Model Found?"]
    ChatPlatformAI["ChatPlatformAI<br/>with platform config"]
    
    Request --> Platforms
    Platforms --> XF_API
    Platforms --> OL_API
    Platforms --> ONE_API
    XF_API --> XF_Models
    OL_API --> OL_Models
    ONE_API --> ONE_Models
    
    XF_Models --> Match
    OL_Models --> Match
    ONE_Models --> Match
    
    Match -->|"Model found"| ChatPlatformAI
```

**Model Resolution Process:**

1. Code requests a model by name (e.g., `"glm-4"`)
2. System iterates through `MODEL_PLATFORMS`
3. For each platform, checks if model name is in `llm_models` list
4. Returns the first matching platform's configuration
5. Creates `ChatPlatformAI` instance with that platform's `api_base_url` and `api_key`

### Auto-Detection in Xinference

For Xinference platforms with `auto_detect_model=True`:

1. System calls `/v1/models` endpoint at startup
2. Parses response to extract available models
3. Populates `llm_models`, `embed_models`, etc. automatically
4. Updates the platform configuration in memory

**Sources:** [chatchat/settings.py:258-465]()

---

## Configuration Usage Examples

### Knowledge Base Service

Vector store backends read their configuration from `KBSettings.kbs_config`:

```python
# From es_kb_service.py
kb_config = Settings.kb_settings.kbs_config[self.vs_type()]
self.scheme = kb_config.get("scheme", "http")
self.IP = kb_config["host"]
self.PORT = kb_config["port"]
self.user = kb_config.get("user", "")
```

**Sources:** [chatchat/server/knowledge_base/kb_service/es_kb_service.py:28-37](), [chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:60-68]()

### Agent Registry

Agent creation uses prompt templates from `PromptSettings`:

```python
# From agents_registry.py
template = get_prompt_template_dict("action_model", agent_type)
prompt = create_prompt_glm3_template(agent_type, template=template)
agent = create_structured_glm3_chat_agent(
    llm=llm,
    tools=tools,
    prompt=prompt,
    llm_with_platform_tools=llm_with_platform_tools
)
```

The `get_prompt_template_dict()` function retrieves the appropriate prompt template based on agent type (e.g., `"glm3"`, `"qwen"`, `"platform-knowledge-mode"`).

**Sources:** [chatchat/server/agents_registry/agents_registry.py:58-75]()

### MCP Platform Tools

MCP client configuration uses connection dictionaries that mirror the settings structure:

```python
# From test_mcp_platform_tools.py
agent_executor = PlatformToolsRunnable.create_agent_executor(
    agent_type="platform-knowledge-mode",
    agents_registry=agents_registry,
    llm=llm,
    mcp_connections={
        "math": {
            "command": "python",
            "args": [f"{os.path.dirname(__file__)}/math_server.py"],
            "transport": "stdio"
        }
    },
)
```

The MCP system applies environment variable defaults in `create_mcp_client()`:

```python
# From platform_tools/base.py
for server_name, connection in connections.items(): 
    if connection["transport"] == "stdio":
        connection["env"] = {
            **os.environ,
            "PYTHONHASHSEED": "0",
        }
```

**Sources:** [libs/chatchat-server/tests/integration_tests/mcp_platform_tools/test_mcp_platform_tools.py:118-148](), [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:138-157]()

---

## Configuration File Generation

### YAML Template Creation

The `YamlTemplate` class generates configuration files with comments:

```mermaid
graph TB
    ModelClass["Settings Model Class"]
    YamlTemplate["YamlTemplate<br/>pydantic_settings_file.py:47"]
    
    subgraph "Template Generation"
        model_dump["model_dump()<br/>Export to dict"]
        create_yaml["_create_yaml_object()<br/>Convert to YAML object"]
        add_comments["Add comments<br/>from field descriptions"]
    end
    
    OutputFile["*_settings.yaml"]
    
    ModelClass -->|"model_obj"| YamlTemplate
    YamlTemplate --> model_dump
    model_dump --> create_yaml
    create_yaml --> add_comments
    add_comments --> OutputFile
```

**Comment Extraction:**

The template system extracts field descriptions from Pydantic schema:

```python
def get_field_comment(self, field_name: str, model_obj: BaseModel=None) -> str | None:
    if model_obj is None:
        schema = self.model_cls.model_json_schema().get("properties", {})
    else:
        fields_schema = model_obj.model_json_schema().get("properties", {})
    if field := fields_schema.get(field_name):
        lines = [field.get("description", "")]
        if enum := field.get("enum"):
            lines.append(f"可选值：{enum}")
        return "\n".join(lines)
```

This allows field docstrings to automatically appear as comments in generated YAML files.

**Sources:** [chatchat/pydantic_settings_file.py:47-164]()

---

## Advanced Configuration Features

### Environment Variable Support

All `BaseFileSettings` classes support environment variable overrides via Pydantic's built-in mechanism:

- Environment variables are read with prefix matching the class name
- Example: `BASICSETTINGS_LOG_VERBOSE=true` overrides `BasicSettings.log_verbose`

### Multiple File Format Support

The `BaseFileSettings` class supports multiple configuration file formats:

```python
model_config = SettingsConfigDict(
    yaml_file=CHATCHAT_ROOT / "tool_settings.yaml",
    json_file=CHATCHAT_ROOT / "tool_settings.json",
    extra="allow"
)
```

The system attempts to load from YAML first, then JSON if YAML is not found.

### Extra Fields Handling

- `BasicSettings`: `extra="ignore"` - Unknown fields are silently ignored
- `ToolSettings`: `extra="allow"` - Unknown fields are preserved for custom tools
- `PromptSettings`: `extra="allow"` - Allows custom prompt categories

**Sources:** [chatchat/pydantic_settings_file.py:175-204](), [chatchat/settings.py:467-471]()

---

## Summary

The Langchain-Chatchat configuration system provides:

1. **YAML-based configuration** with automatic template generation and inline comments
2. **Auto-reload mechanism** that detects file changes via modification timestamps
3. **Multi-backend model support** through `PlatformConfig` with auto-detection capabilities
4. **Hierarchical settings organization** across five main configuration files
5. **Type-safe access** via Pydantic models with validation
6. **Environment variable overrides** for deployment flexibility
7. **Centralized access pattern** through settings singleton with caching

The system balances ease of use (simple YAML editing) with programmatic power (full Pydantic validation and computed properties), making it suitable for both development and production deployments.

---

# Page: Model Integration Layer

# Model Integration Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [libs/chatchat-server/chatchat/pydantic_settings_file.py](libs/chatchat-server/chatchat/pydantic_settings_file.py)
- [libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py](libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py)
- [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/es_kb_service.py](libs/chatchat-server/chatchat/server/knowledge_base/kb_service/es_kb_service.py)
- [libs/chatchat-server/chatchat/settings.py](libs/chatchat-server/chatchat/settings.py)
- [libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/client.py](libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/client.py)
- [libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/tools.py](libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/tools.py)
- [libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_knowledge_output_parsers.py](libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_knowledge_output_parsers.py)
- [libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_tools.py](libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_tools.py)
- [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py](libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py)
- [libs/chatchat-server/langchain_chatchat/agents/react/create_prompt_template.py](libs/chatchat-server/langchain_chatchat/agents/react/create_prompt_template.py)
- [libs/chatchat-server/langchain_chatchat/agents/structured_chat/platform_knowledge_bind.py](libs/chatchat-server/langchain_chatchat/agents/structured_chat/platform_knowledge_bind.py)
- [libs/chatchat-server/tests/data/knowledge_base/test_kb_for_migrate/content/readme.md](libs/chatchat-server/tests/data/knowledge_base/test_kb_for_migrate/content/readme.md)
- [libs/chatchat-server/tests/integration_tests/mcp_platform_tools/test_mcp_platform_tools.py](libs/chatchat-server/tests/integration_tests/mcp_platform_tools/test_mcp_platform_tools.py)

</details>



The Model Integration Layer abstracts multiple model deployment platforms (Xinference, Ollama, One API, OpenAI, etc.) through OpenAI-compatible APIs. The system uses `PlatformConfig` instances in `model_settings.yaml` to define backend endpoints, then accesses models through helper functions in [server/utils.py]() that construct LangChain-compatible model objects.

Core components:
- `ApiModelSettings` and `PlatformConfig` classes in [settings.py:304-465]()
- Model access functions in [server/utils.py:58-396]()
- Auto-detection for Xinference via `detect_xf_models()` in [server/utils.py:66-110]()

## System Architecture

The Model Integration Layer consists of configuration classes in `settings.py` and access functions in `server/utils.py`. Model platforms are accessed through OpenAI SDK-compatible interfaces.

**Model Integration Layer Architecture**

```mermaid
flowchart TD
    subgraph "Configuration (YAML + Python)"
        model_settings_yaml["model_settings.yaml<br/>CHATCHAT_ROOT"]
        ApiModelSettings["ApiModelSettings<br/>settings.py:304"]
        MODEL_PLATFORMS["MODEL_PLATFORMS<br/>List[PlatformConfig]"]
        
        model_settings_yaml -->|"YamlConfigSettingsSource"| ApiModelSettings
        ApiModelSettings -->|"Field"| MODEL_PLATFORMS
    end
    
    subgraph "Access Functions (server/utils.py)"
        get_config_platforms["get_config_platforms()<br/>:58-63"]
        get_config_models["get_config_models()<br/>:113-180"]
        detect_xf_models["detect_xf_models()<br/>:66-110<br/>@cached(60s)"]
        get_model_info["get_model_info()<br/>:183-197"]
        get_ChatOpenAI["get_ChatOpenAI()<br/>:219-260"]
        get_Embeddings["get_Embeddings()<br/>:305-342"]
        get_OpenAIClient["get_OpenAIClient()<br/>:359-396"]
        
        get_config_platforms -->|"Returns Dict"| MODEL_PLATFORMS
        get_config_models --> get_config_platforms
        get_config_models --> detect_xf_models
        get_model_info --> get_config_models
        get_ChatOpenAI --> get_model_info
        get_Embeddings --> get_model_info
        get_OpenAIClient --> get_config_platforms
    end
    
    subgraph "LangChain Model Objects"
        ChatOpenAI["ChatOpenAI<br/>langchain_openai"]
        OpenAIEmbeddings["OpenAIEmbeddings<br/>langchain_openai"]
        LocalAIEmbeddings["LocalAIEmbeddings<br/>localai_embeddings.py"]
        OllamaEmbeddings["OllamaEmbeddings<br/>langchain_community"]
        OpenAI_Client["openai.Client<br/>openai.AsyncClient"]
        
        get_ChatOpenAI -->|"Constructs"| ChatOpenAI
        get_Embeddings -->|"platform_type=='openai'"| OpenAIEmbeddings
        get_Embeddings -->|"platform_type=='ollama'"| OllamaEmbeddings
        get_Embeddings -->|"other types"| LocalAIEmbeddings
        get_OpenAIClient -->|"Constructs"| OpenAI_Client
    end
    
    subgraph "Model Backend Platforms"
        Xinference["Xinference<br/>127.0.0.1:9997/v1"]
        Ollama["Ollama<br/>127.0.0.1:11434/v1"]
        OneAPI["One API<br/>127.0.0.1:3000/v1"]
        OpenAI_API["OpenAI<br/>api.openai.com/v1"]
        
        ChatOpenAI -->|"api_base_url"| Xinference
        ChatOpenAI -->|"api_base_url"| Ollama
        ChatOpenAI -->|"api_base_url"| OneAPI
        ChatOpenAI -->|"api_base_url"| OpenAI_API
        
        OpenAIEmbeddings -->|"api_base_url"| Xinference
        OpenAIEmbeddings -->|"api_base_url"| OneAPI
        OpenAIEmbeddings -->|"api_base_url"| OpenAI_API
        LocalAIEmbeddings -->|"api_base_url"| Xinference
        OllamaEmbeddings -->|"base_url"| Ollama
        
        OpenAI_Client -->|"base_url"| Xinference
        OpenAI_Client -->|"base_url"| Ollama
        OpenAI_Client -->|"base_url"| OneAPI
        OpenAI_Client -->|"base_url"| OpenAI_API
    end
    
    subgraph "Application Layer"
        chat_routes["chat_routes.py<br/>/chat/completions"]
        dialogue_py["dialogue.py<br/>WebUI"]
        kb_service["ESKBService.do_init()<br/>MilvusKBService.do_init()"]
        text2sql_tool["text2sql()<br/>tools_factory/text2sql.py"]
        
        chat_routes --> get_OpenAIClient
        dialogue_py --> get_OpenAIClient
        kb_service --> get_Embeddings
        text2sql_tool --> get_ChatOpenAI
    end
```

Sources:
- [libs/chatchat-server/chatchat/settings.py:258-464]()
- [libs/chatchat-server/chatchat/server/utils.py:58-396]()
- [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:400-432]()
- [libs/chatchat-server/chatchat/server/api_server/chat_routes.py:45-210]()

## Configuration Classes

Model configuration is defined in [libs/chatchat-server/chatchat/settings.py]() through two primary classes: `ApiModelSettings` and `PlatformConfig`.

**Configuration Class Structure**

```mermaid
classDiagram
    class SettingsContainer_Settings {
        <<singleton>>
        +model_settings: ApiModelSettings
        +kb_settings: KBSettings
        +tool_settings: ToolSettings
        +prompt_settings: PromptSettings
    }
    
    class ApiModelSettings {
        <<settings.py:304-465>>
        +DEFAULT_LLM_MODEL: str
        +DEFAULT_EMBEDDING_MODEL: str
        +TEMPERATURE: float
        +MAX_TOKENS: Optional~int~
        +HISTORY_LEN: int
        +SUPPORT_AGENT_MODELS: List~str~
        +LLM_MODEL_CONFIG: Dict~str,Dict~
        +MODEL_PLATFORMS: List~PlatformConfig~
    }
    
    class PlatformConfig {
        <<settings.py:258-302>>
        +platform_name: str
        +platform_type: str
        +api_base_url: str
        +api_key: str
        +api_proxy: str
        +api_concurrencies: int
        +auto_detect_model: bool
        +llm_models: List~str~
        +embed_models: List~str~
        +text2image_models: List~str~
        +image2text_models: List~str~
        +rerank_models: List~str~
        +speech2text_models: List~str~
        +text2speech_models: List~str~
    }
    
    class BaseFileSettings {
        <<pydantic_settings_file.py:175-227>>
        +auto_reload: bool
        +create_template_file()
        +settings_customise_sources()
    }
    
    class YamlConfigSettingsSource {
        <<pydantic_settings>>
        +load from model_settings.yaml
    }
    
    SettingsContainer_Settings "1" *-- "1" ApiModelSettings
    ApiModelSettings "1" *-- "1..*" PlatformConfig
    ApiModelSettings --|> BaseFileSettings
    BaseFileSettings ..> YamlConfigSettingsSource
```

The `Settings` object (instance of `SettingsContainer`) is accessed throughout the codebase as a singleton. Configuration is loaded from `model_settings.yaml` in `CHATCHAT_ROOT` directory via `YamlConfigSettingsSource`.

Sources:
- [libs/chatchat-server/chatchat/settings.py:258-303]()
- [libs/chatchat-server/chatchat/settings.py:304-465]()
- [libs/chatchat-server/chatchat/settings.py:774-802]()

### YAML Configuration Structure

Configuration is stored in `model_settings.yaml` located at `CHATCHAT_ROOT`. The file is loaded by `ApiModelSettings` via `YamlConfigSettingsSource`.

**Top-Level Configuration Fields:**

| Field | Type | Purpose | Default Value |
|-------|------|---------|---------------|
| `DEFAULT_LLM_MODEL` | str | Default LLM identifier | `"glm4-chat"` |
| `DEFAULT_EMBEDDING_MODEL` | str | Default embedding model | `"bge-m3"` |
| `TEMPERATURE` | float | Default sampling temperature | `0.7` |
| `MAX_TOKENS` | int/None | Token limit for generation | `None` |
| `HISTORY_LEN` | int | Chat history length | `3` |
| `SUPPORT_AGENT_MODELS` | List[str] | Models with agent capability | See settings.py:327-335 |
| `LLM_MODEL_CONFIG` | Dict | Per-model-role configuration | See settings.py:338-376 |
| `MODEL_PLATFORMS` | List[PlatformConfig] | Platform definitions | See settings.py:382-463 |

**Platform Configuration Example:**

```yaml
MODEL_PLATFORMS:
  - platform_name: xinference
    platform_type: xinference
    api_base_url: http://127.0.0.1:9997/v1
    api_key: EMPTY
    api_concurrencies: 5
    auto_detect_model: true
    llm_models: []
    embed_models: []
```

When `auto_detect_model` is `true`, the `llm_models` and `embed_models` lists are populated by `detect_xf_models()` in [server/utils.py:66-110]().

Sources:
- [libs/chatchat-server/chatchat/settings.py:304-465]()
- [libs/chatchat-server/chatchat/pydantic_settings_file.py:196-204]()

## Model Discovery

The `detect_xf_models()` function in [server/utils.py:66-110]() implements automatic model detection for Xinference platforms. Results are cached for 60 seconds using the `@cached` decorator from `memoization`.

**Xinference Model Auto-Detection Flow**

```mermaid
sequenceDiagram
    participant Caller
    participant get_config_models["get_config_models()<br/>utils.py:113"]
    participant detect_xf_models["detect_xf_models()<br/>utils.py:66<br/>@cached(60s)"]
    participant Cache["memoization<br/>LRU Cache"]
    participant RESTfulClient["xinference_client<br/>.RESTfulClient"]
    participant Xinference["Xinference Server<br/>:9997"]

    Caller->>get_config_models: "model_type='llm', platform_name=None"
    
    loop "For each PlatformConfig in MODEL_PLATFORMS"
        alt "config.auto_detect_model == True"
            get_config_models->>detect_xf_models: "api_base_url"
            detect_xf_models->>Cache: "Check cache key"
            
            alt "Cache miss or expired"
                detect_xf_models->>RESTfulClient: "Client(base_url)"
                RESTfulClient->>Xinference: "list_models()"
                Xinference-->>RESTfulClient: "Dict[uid, model_dict]"
                RESTfulClient-->>detect_xf_models: "model_dict"
                
                Note over detect_xf_models: Filter by model_type=="LLM"<br/>and "vision" not in model_ability
                Note over detect_xf_models: Filter by model_type=="embedding"
                Note over detect_xf_models: Filter by model_type=="image"
                Note over detect_xf_models: Filter by "vision" in model_ability
                Note over detect_xf_models: Filter by model_type=="rerank"
                Note over detect_xf_models: Filter speech2text/text2speech<br/>by model_family
                
                detect_xf_models->>Cache: "Store for 60s"
            end
            
            Cache-->>detect_xf_models: "categorized_models dict"
            detect_xf_models-->>get_config_models: "Update config.llm_models,<br/>config.embed_models, etc."
        end
    end
    
    get_config_models-->>Caller: "Dict[model_name: str, info: Dict]"
```

The function populates these keys in the result dictionary:
- `llm_models`
- `embed_models` 
- `text2image_models`
- `image2image_models`
- `image2text_models`
- `rerank_models`
- `speech2text_models`
- `text2speech_models`

Filter logic is defined in [server/utils.py:74-94]().

Sources:
- [libs/chatchat-server/chatchat/server/utils.py:66-110]()
- [libs/chatchat-server/chatchat/server/utils.py:113-180]()
- [libs/chatchat-server/chatchat/settings.py:17-22]()

## Model Access Functions

Functions in [server/utils.py]() provide the interface for accessing models. These functions are called by chat routes, agent code, knowledge base services, and tool implementations.

### Function Reference

| Function | Parameters | Return Type | Line Numbers |
|----------|------------|-------------|--------------|
| `get_config_platforms()` | None | `Dict[str, Dict]` | 58-63 |
| `get_config_models()` | `model_name`, `model_type`, `platform_name` | `Dict[str, Dict]` | 113-180 |
| `get_model_info()` | `model_name`, `platform_name`, `multiple` | `Dict` | 183-197 |
| `get_default_llm()` | None | `str` | 200-207 |
| `get_default_embedding()` | None | `str` | 209-216 |
| `get_ChatOpenAI()` | `model_name`, `temperature`, `max_tokens`, etc. | `ChatOpenAI` | 219-260 |
| `get_OpenAI()` | `model_name`, `temperature`, `max_tokens`, etc. | `OpenAI` | 263-302 |
| `get_Embeddings()` | `embed_model`, `local_wrap` | `Embeddings` | 305-342 |
| `check_embed_model()` | `embed_model` | `Tuple[bool, str]` | 344-356 |
| `get_OpenAIClient()` | `platform_name`, `model_name`, `is_async` | `openai.Client/AsyncClient` | 359-396 |

**Model Access Function Call Chain**

```mermaid
flowchart TB
    subgraph "Layer 1: Configuration Access"
        get_config_platforms["get_config_platforms()<br/>utils.py:58"]
        MODEL_PLATFORMS["Settings.model_settings<br/>.MODEL_PLATFORMS"]
        
        get_config_platforms -->|"Returns Dict[name, config]"| MODEL_PLATFORMS
    end
    
    subgraph "Layer 2: Model Discovery"
        get_config_models["get_config_models()<br/>utils.py:113"]
        detect_xf_models["detect_xf_models()<br/>utils.py:66"]
        
        get_config_models --> get_config_platforms
        get_config_models -->|"If auto_detect_model"| detect_xf_models
    end
    
    subgraph "Layer 3: Model Info Lookup"
        get_model_info["get_model_info()<br/>utils.py:183"]
        get_default_llm["get_default_llm()<br/>utils.py:200"]
        get_default_embedding["get_default_embedding()<br/>utils.py:209"]
        
        get_model_info --> get_config_models
        get_default_llm -->|"model_type='llm'"| get_config_models
        get_default_embedding -->|"model_type='embed_models'"| get_config_models
    end
    
    subgraph "Layer 4: Model Object Construction"
        get_ChatOpenAI["get_ChatOpenAI()<br/>utils.py:219"]
        get_Embeddings["get_Embeddings()<br/>utils.py:305"]
        get_OpenAIClient["get_OpenAIClient()<br/>utils.py:359"]
        
        get_ChatOpenAI -->|"Get api_base_url,<br/>api_key, api_proxy"| get_model_info
        get_Embeddings -->|"If model_name not provided"| get_default_embedding
        get_Embeddings -->|"Get platform config"| get_model_info
        get_OpenAIClient -->|"Get platform config"| get_config_platforms
    end
    
    subgraph "Layer 5: LangChain/OpenAI SDK"
        ChatOpenAI["ChatOpenAI<br/>langchain_openai"]
        OpenAIEmbeddings["OpenAIEmbeddings<br/>langchain_openai"]
        LocalAIEmbeddings["LocalAIEmbeddings<br/>localai_embeddings.py"]
        OllamaEmbeddings["OllamaEmbeddings<br/>langchain_community"]
        Client["openai.Client<br/>openai.AsyncClient"]
        
        get_ChatOpenAI -->|"Return ChatOpenAI(**params)"| ChatOpenAI
        get_Embeddings -->|"If platform_type=='openai'"| OpenAIEmbeddings
        get_Embeddings -->|"If platform_type=='ollama'"| OllamaEmbeddings
        get_Embeddings -->|"Else"| LocalAIEmbeddings
        get_OpenAIClient -->|"Return Client(base_url=...)"| Client
    end
```

Sources:
- [libs/chatchat-server/chatchat/server/utils.py:58-396]()

### Usage Examples

**LLM Access via `get_ChatOpenAI()`:**

The function in [server/utils.py:219-260]() constructs a `langchain_openai.ChatOpenAI` instance. It calls `get_model_info()` to retrieve `api_base_url`, `api_key`, and `api_proxy` from the platform configuration.

```python
from chatchat.server.utils import get_ChatOpenAI

llm = get_ChatOpenAI(
    model_name="glm4-chat",
    temperature=0.7,
    streaming=True,
    callbacks=[],
    verbose=True,
)
```

The `local_wrap` parameter causes the function to use `api_address()` instead of the platform's configured URL, routing through the local chat API wrapper.

**Embedding Model Access via `get_Embeddings()`:**

The function in [server/utils.py:305-342]() returns different embedding classes based on `platform_type`:
- `"openai"` → `langchain_openai.OpenAIEmbeddings`
- `"ollama"` → `langchain_community.embeddings.OllamaEmbeddings`  
- Other types → `LocalAIEmbeddings` from [server/localai_embeddings.py]()

```python
from chatchat.server.utils import get_Embeddings

embeddings = get_Embeddings(embed_model="bge-m3")
vector = embeddings.embed_query("What is Langchain-Chatchat?")
```

**Direct OpenAI Client via `get_OpenAIClient()`:**

The function in [server/utils.py:359-396]() constructs an `openai.Client` or `openai.AsyncClient` instance for direct API access. This is used in [webui_pages/dialogue/dialogue.py:400]() and [server/api_server/chat_routes.py:69]().

```python
from chatchat.server.utils import get_OpenAIClient

client = get_OpenAIClient(model_name="glm4-chat", is_async=True)
response = await client.chat.completions.create(
    model="glm4-chat",
    messages=[{"role": "user", "content": "Hello"}]
)
```

Sources:
- [libs/chatchat-server/chatchat/server/utils.py:219-260]()
- [libs/chatchat-server/chatchat/server/utils.py:305-342]()
- [libs/chatchat-server/chatchat/server/utils.py:359-396]()

## Request Flow

User requests from the WebUI pass through the chat API to model platforms. The flow differs based on whether tools are involved.

**Chat Completion Request Flow with Model Selection**

```mermaid
sequenceDiagram
    participant User
    participant dialogue_py["dialogue.py<br/>dialogue_page()"]
    participant chat_routes["chat_routes.py<br/>chat_completions()"]
    participant get_OpenAIClient["utils.py<br/>get_OpenAIClient(:359)"]
    participant get_config_platforms["utils.py<br/>get_config_platforms(:58)"]
    participant openai_AsyncClient["openai.AsyncClient"]
    participant platform["Xinference/Ollama/OneAPI<br/>api_base_url from PlatformConfig"]
    
    User->>dialogue_py: "Enter message"
    dialogue_py->>dialogue_py: "model_name = ctx['llm_model']"
    dialogue_py->>dialogue_py: "Construct OpenAIChatInput<br/>with body.model=model_name"
    dialogue_py->>chat_routes: "POST /chat/completions"
    
    chat_routes->>get_OpenAIClient: "model_name=body.model,<br/>is_async=True"
    get_OpenAIClient->>get_config_platforms: "Get MODEL_PLATFORMS"
    get_config_platforms-->>get_OpenAIClient: "Dict[platform_name, config]"
    
    Note over get_OpenAIClient: Find platform with model_name<br/>in llm_models list
    
    get_OpenAIClient->>openai_AsyncClient: "AsyncClient(<br/>base_url=config.api_base_url,<br/>api_key=config.api_key,<br/>http_client=httpx.AsyncClient(proxy=...))"
    get_OpenAIClient-->>chat_routes: "client instance"
    
    alt "body.tool_choice with tool_input"
        chat_routes->>chat_routes: "tool = get_tool(body.tool_choice)"
        chat_routes->>chat_routes: "result = await tool.ainvoke(tool_input)"
        chat_routes->>chat_routes: "Apply rag_prompt template"
        chat_routes->>openai_AsyncClient: "chat.completions.create(<br/>model=body.model,<br/>messages=[...],<br/>stream=True)"
    else "body.tools (agent mode)"
        chat_routes->>chat_routes: "chat(query, tools, callbacks)"
    else "No tools (direct LLM)"
        chat_routes->>openai_AsyncClient: "chat.completions.create(<br/>model=body.model,<br/>messages=body.messages,<br/>stream=True)"
    end
    
    openai_AsyncClient->>platform: "POST /v1/chat/completions<br/>to api_base_url"
    platform-->>openai_AsyncClient: "SSE stream chunks"
    
    loop "Stream response"
        openai_AsyncClient-->>chat_routes: "ChatCompletionChunk"
        chat_routes-->>dialogue_py: "EventSourceResponse chunk"
        dialogue_py-->>User: "Update UI with delta"
    end
```

The `body.model` field determines which platform is contacted via the `api_base_url` in the corresponding `PlatformConfig`.

Sources:
- [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:366-432]()
- [libs/chatchat-server/chatchat/server/api_server/chat_routes.py:45-210]()
- [libs/chatchat-server/chatchat/server/utils.py:359-396]()

## Supported Platforms

Configuration for each platform is defined as a `PlatformConfig` instance in `MODEL_PLATFORMS`. Each platform type has specific requirements for `api_base_url` format and supported model types.

### Platform Configuration Matrix

| Platform | Default Port | `platform_type` | Auto-Detect | Model Types | Config Lines |
|----------|--------------|-----------------|-------------|-------------|--------------|
| Xinference | 9997 | `"xinference"` | Yes (via `detect_xf_models`) | LLM, Embed, Text2Image, Image2Text, Rerank, Speech2Text, Text2Speech | [settings.py:383-397]() |
| Ollama | 11434 | `"ollama"` | No | LLM, Embed | [settings.py:398-412]() |
| One API | 3000 | `"oneapi"` | No | LLM, Embed | [settings.py:413-447]() |
| OpenAI | N/A | `"openai"` | No | LLM, Embed | [settings.py:448-462]() |
| LocalAI | Variable | Custom | No | LLM, Embed, Vision | Documented in README |
| FastChat | Variable | Custom | No | LLM | Documented in README |

### Xinference

Xinference serves models via the endpoint format `http://host:9997/v1`. When `auto_detect_model` is `true`, the `detect_xf_models()` function connects via `xinference_client.RESTfulClient` and populates model lists automatically.

Supported inference engines per [README.md:105-114]():
- GPTQ
- GGML
- vLLM
- TensorRT
- mlx

Default configuration in [settings.py:383-397]():
```yaml
platform_name: xinference
platform_type: xinference
api_base_url: http://127.0.0.1:9997/v1
api_key: EMPTY
api_concurrencies: 5
auto_detect_model: true
```

### Ollama

Ollama serves models at `http://host:11434/v1`. The embedding model class `OllamaEmbeddings` in [server/utils.py:334-337]() requires `base_url` without the `/v1` suffix.

Default configuration in [settings.py:398-412]():
```yaml
platform_name: ollama
platform_type: ollama
api_base_url: http://127.0.0.1:11434/v1
api_key: EMPTY
api_concurrencies: 5
llm_models:
  - qwen:7b
  - qwen2:7b
embed_models:
  - quentinz/bge-large-zh-v1.5
```

Supports GGUF and GGML model formats per [README.md:105-114]().

### One API

One API aggregates multiple LLM provider APIs behind a unified interface at `http://host:3000/v1`. This is used to access commercial APIs like ChatGLM (智谱), Qwen (千问), ERNIE (千帆), and SparkDesk (星火).

Default configuration in [settings.py:413-447]():
```yaml
platform_name: oneapi
platform_type: oneapi
api_base_url: http://127.0.0.1:3000/v1
api_key: sk-
api_concurrencies: 5
llm_models:
  - chatglm_pro
  - qwen-turbo
  - ERNIE-Bot
  - SparkDesk
embed_models:
  - text-embedding-v1
  - Embedding-V1
```

### OpenAI

Direct access to OpenAI's API at `https://api.openai.com/v1`.

Default configuration in [settings.py:448-462]():
```yaml
platform_name: openai
platform_type: openai
api_base_url: https://api.openai.com/v1
api_key: sk-proj-
api_concurrencies: 5
llm_models:
  - gpt-4o
  - gpt-3.5-turbo
embed_models:
  - text-embedding-3-small
  - text-embedding-3-large
```

Sources:
- [README.md:99-119]()
- [libs/chatchat-server/chatchat/settings.py:382-463]()
- [libs/chatchat-server/chatchat/server/utils.py:66-110]()
- [libs/chatchat-server/chatchat/server/utils.py:331-340]()

## Model Types

Each `PlatformConfig` instance contains separate model lists for different model types. The `get_config_models()` function in [server/utils.py:113-180]() accepts `model_type` parameter to filter results.

### Model Type Configuration

| Model Type | Config Field | Used By | Detection Logic |
|------------|--------------|---------|-----------------|
| LLM | `llm_models` | Chat, Agent | `model_type=="LLM"` and `"vision" not in model_ability` |
| Embedding | `embed_models` | KB search, RAG | `model_type=="embedding"` |
| Text-to-Image | `text2image_models` | `text2images` tool | `model_type=="image"` |
| Image-to-Image | `image2image_models` | Not currently used | `model_type=="image"` |
| Vision/Multimodal | `image2text_models` | Vision chat | `model_type=="LLM"` and `"vision" in model_ability` |
| Reranking | `rerank_models` | Document reranking | `model_type=="rerank"` |
| Speech-to-Text | `speech2text_models` | Audio tools | Family in `XF_MODELS_TYPES["speech2text"]` |
| Text-to-Speech | `text2speech_models` | Audio generation | Family in `XF_MODELS_TYPES["text2speech"]` |

### Type-Specific Constants

The `XF_MODELS_TYPES` dictionary in [settings.py:17-22]() defines model family filters for Xinference audio models:

```python
XF_MODELS_TYPES = {
    "text2image": {"model_family": ["stable_diffusion"]},
    "image2image": {"model_family": ["stable_diffusion"]},
    "speech2text": {"model_family": ["whisper"]},
    "text2speech": {"model_family": ["ChatTTS"]},
}
```

These are used in the `detect_xf_models()` filter lambdas at [server/utils.py:89-94]().

Sources:
- [libs/chatchat-server/chatchat/settings.py:17-22]()
- [libs/chatchat-server/chatchat/settings.py:282-301]()
- [libs/chatchat-server/chatchat/server/utils.py:74-94]()
- [libs/chatchat-server/chatchat/server/utils.py:113-180]()

## Integration Points

Model access functions are called from multiple locations in the codebase. The following examples show how different components integrate with the model layer.

### Chat API Integration

The `/chat/completions` endpoint in [chat_routes.py:45-210]() processes requests and dispatches to models.

**Chat Completions Decision Flow**

```mermaid
flowchart TD
    chat_completions["chat_completions()<br/>chat_routes.py:45"]
    get_OpenAIClient["get_OpenAIClient()<br/>utils.py:359"]
    
    chat_completions --> get_OpenAIClient
    
    chat_completions --> tool_choice_check{"body.tool_choice?"}
    
    tool_choice_check -->|Yes| tool_input_check{"extra.tool_input?"}
    tool_input_check -->|Yes| direct_invoke["tool.ainvoke()<br/>Line 122"]
    tool_input_check -->|No| agent_tool["Agent with tool<br/>Line 158-188"]
    
    tool_choice_check -->|No| tools_check{"body.tools?"}
    tools_check -->|Yes| agent_chat["chat() agent mode<br/>Line 176"]
    tools_check -->|No| direct_llm["client.chat.completions<br/>.create()<br/>Line 208"]
    
    direct_invoke --> rag_prompt["Apply rag prompt<br/>Line 123-128"]
    rag_prompt --> client_create["client.chat.completions<br/>.create()<br/>Line 150"]
```

The `body.model` parameter determines which platform configuration is used via `get_OpenAIClient()`.

Sources:
- [libs/chatchat-server/chatchat/server/api_server/chat_routes.py:45-210]()
- [libs/chatchat-server/chatchat/server/utils.py:359-396]()

### Knowledge Base Integration

Embedding models are accessed in knowledge base services for document vectorization and search.

**KB Service Embedding Flow**

```mermaid
flowchart TD
    ESKBService["ESKBService.do_init()<br/>es_kb_service.py:25"]
    get_Embeddings["get_Embeddings()<br/>utils.py:305"]
    embeddings_model["self.embeddings_model"]
    ElasticsearchStore["ElasticsearchStore<br/>Line 103"]
    
    ESKBService -->|embed_model param| get_Embeddings
    get_Embeddings --> embeddings_model
    embeddings_model --> ElasticsearchStore
    
    do_search["do_search()<br/>Line 136"]
    get_Retriever["get_Retriever('vectorstore')"]
    retriever["retriever.get_relevant_documents()"]
    
    do_search --> get_Retriever
    get_Retriever --> retriever
    retriever -->|Uses embeddings_model| vector_search["Vector similarity search"]
```

The `embed_model` parameter passed to `ESKBService.__init__()` determines which embedding model is used via `get_Embeddings()` at [es_kb_service.py:39]().

Sources:
- [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/es_kb_service.py:25-109]()
- [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/es_kb_service.py:136-144]()
- [libs/chatchat-server/chatchat/server/utils.py:305-342]()

### Agent Tool Integration

Tools access models via `get_ChatOpenAI()` for specialized tasks.

**Text-to-SQL Tool Flow**

```mermaid
flowchart TD
    text2sql["text2sql() tool<br/>text2sql.py:132"]
    get_tool_config["get_tool_config('text2sql')<br/>utils.py"]
    query_database["query_database()<br/>Line 47"]
    get_ChatOpenAI["get_ChatOpenAI()<br/>utils.py:219"]
    
    text2sql --> get_tool_config
    text2sql --> query_database
    query_database -->|config['model_name']| get_ChatOpenAI
    
    get_ChatOpenAI --> llm["llm instance"]
    
    query_database --> chain_choice{"table_names<br/>specified?"}
    chain_choice -->|Yes| SQLDatabaseChain["SQLDatabaseChain<br/>Line 98"]
    chain_choice -->|No| SQLDatabaseSequentialChain["SQLDatabaseSequentialChain<br/>Line 108"]
    
    SQLDatabaseChain --> llm
    SQLDatabaseSequentialChain --> llm
    
    llm --> sql_generation["Generate SQL"]
    sql_generation --> execute["Execute query<br/>Line 105/115"]
```

The `model_name` in tool configuration at [tool_settings.yaml]() determines which LLM is used.

Sources:
- [libs/chatchat-server/chatchat/server/agent/tools_factory/text2sql.py:47-141]()
- [docs/install/README_text2sql.md:31-34]()
- [libs/chatchat-server/chatchat/server/utils.py:219-260]()

### Image Generation Tool

The `text2images` tool accesses image generation models via OpenAI client.

**Text-to-Image Flow**

```mermaid
flowchart TD
    text2images["text2images() tool<br/>text2image.py:17"]
    get_tool_config["get_tool_config('text2images')<br/>Line 26"]
    get_model_info["get_model_info()<br/>Line 27"]
    
    text2images --> get_tool_config
    get_tool_config -->|tool_config['model']| get_model_info
    get_model_info --> model_config["model_config dict<br/>api_base_url<br/>api_key<br/>model_name"]
    
    model_config --> openai_Client["openai.Client()<br/>Line 30-34"]
    openai_Client --> images_generate["client.images.generate()<br/>Line 35-41"]
    
    images_generate --> save["Save to MEDIA_PATH<br/>Line 49"]
    save --> return_paths["Return image paths<br/>Line 52"]
```

The model is configured in [tool_settings.yaml]() `text2images.model` field, which must match a model in `MODEL_PLATFORMS` with `text2image_models` list.

Sources:
- [libs/chatchat-server/chatchat/server/agent/tools_factory/text2image.py:17-54]()
- [libs/chatchat-server/chatchat/server/utils.py:183-197]()

## Conclusion

Langchain-Chatchat's model integration architecture provides a flexible system for working with different types of AI models across multiple deployment frameworks. By standardizing access through consistent interfaces and supporting multiple model types, the system enables a wide range of capabilities from basic text generation to complex multi-modal and specialized AI tasks.

The key strengths of the model integration system are:

1. **Unified API Interface** - Consistent access to models through standard interfaces
2. **Flexible Platform Support** - Support for multiple model deployment frameworks
3. **Multi-Modal Capabilities** - Integration of text, image, and potentially audio models
4. **Configuration-Driven** - Easy to configure and extend through YAML configuration
5. **Automatic Model Discovery** - Ability to automatically detect available models

This architecture enables Langchain-Chatchat to leverage the latest developments in AI models while providing a consistent user experience.

---

# Page: Data Layer and Persistence

# Data Layer and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/install/README_text2sql.md](docs/install/README_text2sql.md)
- [libs/chatchat-server/chatchat/server/agent/tools_factory/search_local_knowledgebase.py](libs/chatchat-server/chatchat/server/agent/tools_factory/search_local_knowledgebase.py)
- [libs/chatchat-server/chatchat/server/agent/tools_factory/text2image.py](libs/chatchat-server/chatchat/server/agent/tools_factory/text2image.py)
- [libs/chatchat-server/chatchat/server/agent/tools_factory/text2sql.py](libs/chatchat-server/chatchat/server/agent/tools_factory/text2sql.py)
- [libs/chatchat-server/chatchat/server/api_server/api_schemas.py](libs/chatchat-server/chatchat/server/api_server/api_schemas.py)
- [libs/chatchat-server/chatchat/server/api_server/chat_routes.py](libs/chatchat-server/chatchat/server/api_server/chat_routes.py)
- [libs/chatchat-server/chatchat/server/api_server/mcp_routes.py](libs/chatchat-server/chatchat/server/api_server/mcp_routes.py)
- [libs/chatchat-server/chatchat/server/api_server/server_app.py](libs/chatchat-server/chatchat/server/api_server/server_app.py)
- [libs/chatchat-server/chatchat/server/chat/chat.py](libs/chatchat-server/chatchat/server/chat/chat.py)
- [libs/chatchat-server/chatchat/server/db/models/mcp_connection_model.py](libs/chatchat-server/chatchat/server/db/models/mcp_connection_model.py)
- [libs/chatchat-server/chatchat/server/db/repository/mcp_connection_repository.py](libs/chatchat-server/chatchat/server/db/repository/mcp_connection_repository.py)
- [libs/chatchat-server/chatchat/server/knowledge_base/migrate.py](libs/chatchat-server/chatchat/server/knowledge_base/migrate.py)
- [libs/chatchat-server/chatchat/server/utils.py](libs/chatchat-server/chatchat/server/utils.py)
- [libs/chatchat-server/chatchat/webui.py](libs/chatchat-server/chatchat/webui.py)
- [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py](libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py)
- [libs/chatchat-server/chatchat/webui_pages/mcp/__init__.py](libs/chatchat-server/chatchat/webui_pages/mcp/__init__.py)
- [libs/chatchat-server/chatchat/webui_pages/mcp/dialogue.py](libs/chatchat-server/chatchat/webui_pages/mcp/dialogue.py)
- [libs/chatchat-server/chatchat/webui_pages/utils.py](libs/chatchat-server/chatchat/webui_pages/utils.py)
- [libs/chatchat-server/langchain_chatchat/agent_toolkits/all_tools/tool.py](libs/chatchat-server/langchain_chatchat/agent_toolkits/all_tools/tool.py)

</details>



This page documents the data persistence layer in Langchain-Chatchat, including database schema, repository patterns, session management, and file storage. The system uses a relational database for metadata and conversation history, complemented by file system storage for documents and media.

For information about vector store implementations used for knowledge base embeddings, see [Vector Store Backends](#5.2). For knowledge base file processing, see [Document Processing Pipeline](#5.3).

## Database Architecture

### Supported Database Engines

Chatchat supports both SQLite and PostgreSQL as the underlying database engine. The database connection is managed through SQLAlchemy ORM, providing database-agnostic operations.

```mermaid
graph TB
    subgraph "Application Layer"
        Repositories["Repository Functions<br/>add_message_to_db()<br/>add_mcp_connection()<br/>get_mcp_profile()"]
        SessionMgr["Session Management<br/>@with_session decorator<br/>session_scope()"]
    end
    
    subgraph "ORM Layer"
        Base["SQLAlchemy Base"]
        Models["Database Models<br/>MessageModel<br/>ConversationModel<br/>MCPConnectionModel<br/>MCPProfileModel"]
    end
    
    subgraph "Database Engine"
        Engine["SQLAlchemy Engine"]
        SQLite["SQLite<br/>info.db"]
        PostgreSQL["PostgreSQL"]
    end
    
    Repositories --> SessionMgr
    SessionMgr --> Models
    Models --> Base
    Base --> Engine
    Engine --> SQLite
    Engine --> PostgreSQL
    
    style Models fill:#f0e1ff
    style SessionMgr fill:#fff4e1
```

**Sources:** [chatchat/server/db/base.py](), [chatchat/server/db/session.py](), [chatchat/server/knowledge_base/migrate.py:42-48]()

### Database Initialization

Tables are created automatically on first run through the migration system:

```mermaid
sequenceDiagram
    participant CLI as chatchat CLI
    participant Migrate as migrate.py
    participant Base as SQLAlchemy Base
    participant Engine as Database Engine
    
    CLI->>Migrate: create_tables()
    Migrate->>Base: Base.metadata.create_all(engine)
    Base->>Engine: CREATE TABLE IF NOT EXISTS...
    Engine-->>Base: Tables created
    Base-->>Migrate: Success
    
    Note over Migrate: All registered models<br/>are created as tables
```

**Sources:** [chatchat/server/knowledge_base/migrate.py:42-48]()

## Data Models

### Core Database Tables

The system maintains several core tables for persistent state:

| Table Name | Model Class | Primary Key | Purpose |
|------------|-------------|-------------|---------|
| `message` | `MessageModel` | `id` (String) | Chat messages and agent responses |
| `conversation` | `ConversationModel` | `id` (String) | Conversation metadata and grouping |
| `mcp_connection` | `MCPConnectionModel` | `id` (String) | MCP server connection configurations |
| `mcp_profile` | `MCPProfileModel` | `id` (Integer) | Global MCP settings |
| `knowledge_base` | Not shown | `kb_name` | Knowledge base metadata |
| `knowledge_file` | Not shown | `id` | File records in knowledge bases |

**Sources:** [chatchat/server/db/models/mcp_connection_model.py:8-79](), [chatchat/server/knowledge_base/migrate.py:9-18]()

### MCP Connection Model Schema

```mermaid
classDiagram
    class MCPConnectionModel {
        +String id
        +String server_name
        +String transport
        +JSON args
        +JSON env
        +String cwd
        +Integer timeout
        +Boolean enabled
        +Text description
        +JSON config
        +DateTime last_connected_at
        +String connection_status
        +Text error_message
        +DateTime create_time
        +DateTime update_time
        +to_dict() Dict
    }
    
    class MCPProfileModel {
        +Integer id
        +Integer timeout
        +String working_dir
        +JSON env_vars
        +DateTime create_time
        +DateTime update_time
    }
```

**Column Details:**

- **`id`**: 32-character hexadecimal unique identifier
- **`server_name`**: Unique server name (max 100 chars)
- **`transport`**: Either "stdio" or "sse"
- **`args`**: JSON array of command-line arguments
- **`env`**: JSON object of environment variables
- **`config`**: JSON object containing transport-specific configuration (e.g., `command`, `url`, `headers`)
- **`timeout`**: Connection timeout in seconds (default 30)
- **`enabled`**: Boolean flag for connection status

**Sources:** [chatchat/server/db/models/mcp_connection_model.py:8-79]()

### Message and Conversation Models

While the full schema isn't shown in the provided files, we can infer the structure from usage:

```mermaid
classDiagram
    class MessageModel {
        +String id
        +String conversation_id
        +String chat_type
        +String query
        +String response
        +JSON metadata
        +DateTime create_time
    }
    
    class ConversationModel {
        +String id
        +String name
        +DateTime create_time
    }
    
    MessageModel "*" --> "1" ConversationModel : belongs to
```

The `metadata` field in `MessageModel` stores structured data including:
- **`intermediate_steps`**: Serialized agent execution steps
- **`message_id`**: Database message identifier
- **Tool execution results**: JSON-encoded tool outputs

**Sources:** [chatchat/server/chat/chat.py:5](), [chatchat/server/chat/chat.py:181-185](), [chatchat/server/chat/chat.py:277-285]()

## Repository Pattern

### Session Management with Decorators

All database operations use the `@with_session` decorator to manage SQLAlchemy sessions:

```python
@with_session
def add_mcp_connection(
    session,
    server_name: str,
    args: List[str] = None,
    ...
):
    mcp_connection = MCPConnectionModel(...)
    session.add(mcp_connection)
    session.commit()
    return mcp_connection.id
```

The decorator pattern ensures:
1. **Automatic session creation** for each database operation
2. **Transaction management** with automatic commit/rollback
3. **Session cleanup** after operation completes
4. **Thread-safe** database access

**Sources:** [chatchat/server/db/repository/mcp_connection_repository.py:8-50]()

### Repository Function Categories

```mermaid
graph LR
    subgraph "MCP Repository"
        MCPCreate["add_mcp_connection()"]
        MCPRead["get_mcp_connection_by_id()<br/>get_all_mcp_connections()<br/>get_enabled_mcp_connections()"]
        MCPUpdate["update_mcp_connection()<br/>enable_mcp_connection()"]
        MCPDelete["delete_mcp_connection()"]
        MCPSearch["search_mcp_connections()"]
    end
    
    subgraph "Message Repository"
        MsgCreate["add_message_to_db()"]
        MsgRead["filter_message()"]
        MsgUpdate["update_message()"]
    end
    
    subgraph "Profile Repository"
        ProfileCreate["create_mcp_profile()"]
        ProfileRead["get_mcp_profile()"]
        ProfileUpdate["update_mcp_profile()"]
        ProfileReset["reset_mcp_profile()"]
    end
    
    style MCPCreate fill:#e1f5ff
    style MsgCreate fill:#e1f5ff
    style ProfileCreate fill:#e1f5ff
```

**Sources:** [chatchat/server/db/repository/mcp_connection_repository.py:1-414]()

### CRUD Operation Examples

#### Create Operation
```python
@with_session
def add_mcp_connection(session, server_name: str, args: List[str] = None, ...):
    if not connection_id:
        connection_id = uuid.uuid4().hex
    
    mcp_connection = MCPConnectionModel(
        id=connection_id,
        server_name=server_name,
        args=args or [],
        env=env or {},
        ...
    )
    session.add(mcp_connection)
    session.commit()
    return mcp_connection.id
```

**Sources:** [chatchat/server/db/repository/mcp_connection_repository.py:8-50]()

#### Read Operations

The repository provides multiple read methods with different query patterns:

| Function | Query Pattern | Return Type |
|----------|---------------|-------------|
| `get_mcp_connection_by_id()` | Filter by primary key | Single dict or None |
| `get_mcp_connections_by_server_name()` | Filter by server name | List of dicts |
| `get_all_mcp_connections()` | All records, optional enabled filter | List of dicts |
| `get_enabled_mcp_connections()` | Filter `enabled=True` | List of dicts |
| `search_mcp_connections()` | LIKE query on name/description | List of dicts |

**Sources:** [chatchat/server/db/repository/mcp_connection_repository.py:98-294]()

#### Update Operation
```python
@with_session
def update_mcp_connection(session, connection_id: str, **kwargs):
    mcp_connection = session.query(MCPConnectionModel).filter_by(id=connection_id).first()
    
    if mcp_connection is not None:
        if server_name is not None:
            mcp_connection.server_name = server_name
        # ... update other fields
        
        session.add(mcp_connection)
        session.commit()
        return mcp_connection.id
    return None
```

**Sources:** [chatchat/server/db/repository/mcp_connection_repository.py:52-95]()

## State Persistence in Chat System

### Conversation History Storage

```mermaid
sequenceDiagram
    participant User as User/WebUI
    participant API as chat_routes.py
    participant Chat as chat.py
    participant Repo as message_repository
    participant DB as Database
    
    User->>API: POST /chat/completions
    API->>Repo: add_message_to_db(query, conversation_id)
    Repo->>DB: INSERT INTO message
    DB-->>Repo: message_id
    Repo-->>API: message_id
    
    API->>Chat: chat(query, conversation_id, message_id)
    Chat->>Repo: filter_message(conversation_id, limit)
    Repo->>DB: SELECT * FROM message WHERE conversation_id=?
    DB-->>Repo: messages[]
    Repo-->>Chat: history[]
    
    Note over Chat: Process with agent
    
    Chat->>Repo: update_message(message_id, response, metadata)
    Repo->>DB: UPDATE message SET response=?, metadata=?
    DB-->>Repo: Success
```

**Sources:** [chatchat/server/chat/chat.py:134-319](), [chatchat/server/api_server/chat_routes.py:93-106]()

### Message Creation and Retrieval

Messages are stored with comprehensive metadata:

```python
# Store new message (chat.py:181-185)
message_id = add_message_to_db(
    chat_type="llm_chat",
    query=query,
    conversation_id=conversation_id,
)

# Retrieve history (chat.py:81-89)
messages = filter_message(conversation_id=conversation_id, limit=history_len)
messages = list(reversed(messages))  # Convert to chronological order

history: List[Union[List, Tuple]] = []
for message in messages:
    history.append({"role": "user", "content": message["query"]}) 
    history.append({"role": "assistant", "content": message["response"]})
```

**Sources:** [chatchat/server/chat/chat.py:81-89](), [chatchat/server/chat/chat.py:181-185]()

### Agent Intermediate Steps Persistence

The system persists agent execution state to enable conversation continuity:

```mermaid
graph TB
    subgraph "Agent Execution"
        Agent["PlatformToolsRunnable<br/>agent_executor"]
        Steps["intermediate_steps[]<br/>List of tool calls and results"]
    end
    
    subgraph "Serialization"
        Dumps["dumps(intermediate_steps)<br/>langchain serialization"]
        Loads["loads(metadata['intermediate_steps'])<br/>with valid_namespaces"]
    end
    
    subgraph "Database Storage"
        Metadata["message.metadata JSON<br/>{'intermediate_steps': '...'}"]
    end
    
    Agent --> Steps
    Steps --> Dumps
    Dumps --> Metadata
    Metadata --> Loads
    Loads --> Steps
    
    style Metadata fill:#f0e1ff
```

**Code Example:**

```python
# Save intermediate steps (chat.py:277-285)
string_intermediate_steps = dumps(agent_executor.intermediate_steps, pretty=True)

update_message(
    message_id, 
    agent_executor.history[-1].get("content"),
    metadata = {
        "intermediate_steps": string_intermediate_steps
    }
)

# Load intermediate steps (chat.py:91)
intermediate_steps = loads(
    messages[-1].get("metadata", {}).get("intermediate_steps"),
    valid_namespaces=["langchain_chatchat", "agent_toolkits", "all_tools", "tool"]
) if len(messages)>0 and messages[-1].get("metadata") is not None else []
```

**Sources:** [chatchat/server/chat/chat.py:91](), [chatchat/server/chat/chat.py:277-285]()

### Session State in WebUI

The Streamlit WebUI maintains ephemeral session state separately from database persistence:

```python
# Conversation context (dialogue.py:32-41)
def save_session(conv_name: str = None):
    """save session state to chat context"""
    chat_box.context_from_session(
        conv_name, exclude=["selected_page", "prompt", "cur_conv_name", "upload_image"]
    )

def restore_session(conv_name: str = None):
    """restore sesstion state from chat context"""
    chat_box.context_to_session(
        conv_name, exclude=["selected_page", "prompt", "cur_conv_name", "upload_image"]
    )
```

Session state includes:
- **`uid`**: Unique session identifier
- **`file_chat_id`**: Temporary file conversation ID
- **`llm_model`**: Selected LLM model name
- **`temperature`**: Model temperature setting
- **Conversation name tracking**: Current and last conversation names

**Sources:** [chatchat/webui_pages/dialogue/dialogue.py:30-49](), [chatchat/webui_pages/dialogue/dialogue.py:153-165]()

## MCP Configuration Persistence

### Connection Storage Architecture

```mermaid
graph TB
    subgraph "WebUI Layer"
        MCPPage["mcp_management_page"]
        Form["add_new_connection_form"]
    end
    
    subgraph "API Layer"
        MCPRoutes["mcp_routes.py<br/>/api/v1/mcp_connections"]
        Endpoints["POST /<br/>GET /<br/>PUT /{id}<br/>DELETE /{id}<br/>POST /{id}/enable"]
    end
    
    subgraph "Repository Layer"
        MCPRepo["mcp_connection_repository<br/>add_mcp_connection()<br/>update_mcp_connection()<br/>get_enabled_mcp_connections()"]
    end
    
    subgraph "Database"
        MCPTable["mcp_connection table"]
        ProfileTable["mcp_profile table"]
    end
    
    MCPPage --> Form
    Form --> MCPRoutes
    MCPRoutes --> MCPRepo
    MCPRepo --> MCPTable
    MCPRepo --> ProfileTable
    
    style MCPTable fill:#f0e1ff
    style ProfileTable fill:#f0e1ff
```

**Sources:** [chatchat/webui_pages/mcp/dialogue.py:1-1043](), [chatchat/server/api_server/mcp_routes.py:1-574]()

### MCP Profile (Global Settings)

The system maintains a single global profile with default settings:

```python
# Get or create profile (mcp_connection_repository.py:314-349)
@with_session
def create_mcp_profile(
    session,
    timeout: int = 30,
    working_dir: str = "/tmp",
    env_vars: Dict[str, str] = None,
):
    if env_vars is None:
        env_vars = {
            "PATH": "/usr/local/bin:/usr/bin:/bin",
            "PYTHONPATH": "/app",
            "HOME": "/tmp"
        }
    
    # Check if profile exists
    existing_profile = session.query(MCPProfileModel).first()
    if existing_profile:
        return update_mcp_profile(session, timeout, working_dir, env_vars)
    
    profile = MCPProfileModel(timeout=timeout, working_dir=working_dir, env_vars=env_vars)
    session.add(profile)
    session.commit()
    return profile.id
```

**Default Profile Values:**

| Field | Default Value | Description |
|-------|---------------|-------------|
| `timeout` | 30 | Default connection timeout (seconds) |
| `working_dir` | `/tmp` or `CHATCHAT_ROOT` | Default working directory for processes |
| `env_vars` | `PATH`, `PYTHONPATH`, `HOME` | Default environment variables |

**Sources:** [chatchat/server/db/repository/mcp_connection_repository.py:296-402]()

### MCP Connection Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: add_mcp_connection()
    Created --> Enabled: enabled=True (default)
    Created --> Disabled: enabled=False
    
    Enabled --> InUse: get_enabled_mcp_connections()
    InUse --> Enabled: Connection idle
    
    Enabled --> Disabled: disable_mcp_connection()
    Disabled --> Enabled: enable_mcp_connection()
    
    Enabled --> Updated: update_mcp_connection()
    Disabled --> Updated: update_mcp_connection()
    Updated --> Enabled: if enabled=True
    Updated --> Disabled: if enabled=False
    
    Enabled --> [*]: delete_mcp_connection()
    Disabled --> [*]: delete_mcp_connection()
```

**Sources:** [chatchat/server/db/repository/mcp_connection_repository.py:224-250]()

### Loading MCP Connections in Chat

When a chat session uses MCP tools, enabled connections are loaded:

```python
# Load enabled connections (chat.py:94)
connections = get_enabled_mcp_connections()

# Convert to MCP connection format (chat.py:97-117)
mcp_connections = {}
for conn in connections:
    if conn["transport"] == "stdio":
        mcp_connections[conn["server_name"]] = {
            "transport": "stdio",
            "command": conn["config"].get("command", conn["args"][0] if conn["args"] else ""),
            "args": conn["args"][1:] if len(conn["args"]) > 1 else [],
            "env": conn["env"],
            "encoding": "utf-8",
            ...
        }
    elif conn["transport"] == "sse":
        mcp_connections[conn["server_name"]] = {
            "transport": "sse",
            "url": conn["config"].get("url", ""),
            "headers": conn["config"].get("headers", {}),
            "timeout": conn.get("timeout", 30.0),
            ...
        }
```

**Sources:** [chatchat/server/chat/chat.py:94-117]()

## File Storage System

### Directory Structure

```mermaid
graph TB
    Root["CHATCHAT_ROOT"]
    
    Root --> Data["data/"]
    Root --> Media["media/"]
    Root --> Logs["logs/"]
    Root --> Temp["temp/"]
    
    Data --> KB["knowledge_base/"]
    KB --> KB1["kb_name_1/"]
    KB --> KB2["kb_name_2/"]
    KB1 --> Content["content/<br/>Original files"]
    KB1 --> VS["vector_store/<br/>FAISS indices"]
    
    Media --> Images["image/YYYY-MM-DD/<br/>Generated images"]
    
    Temp --> TempKB["uuid/<br/>Temporary KB files"]
    
    style Root fill:#fff9e6
    style Data fill:#e1f5ff
    style Media fill:#ffe1e1
```

**Base Paths:**
- **`CHATCHAT_ROOT`**: Configurable root directory (default: `~/chatchat_data`)
- **`DATA_PATH`**: `CHATCHAT_ROOT/data`
- **`KB_ROOT_PATH`**: `DATA_PATH/knowledge_base`
- **`MEDIA_PATH`**: `CHATCHAT_ROOT/media`
- **`BASE_TEMP_DIR`**: `CHATCHAT_ROOT/temp`

**Sources:** [chatchat/settings/basic_settings.py (inferred)]()

### Temporary File Management

Temporary files for file-based chat use UUID-based directories:

```python
# Create temporary directory (server/utils.py:916-933)
def get_temp_dir(id: str = None) -> Tuple[str, str]:
    """
    创建一个临时目录，返回（路径，文件夹名称）
    """
    import uuid
    from chatchat.settings import Settings
    
    if id is not None:  # If specified temp dir exists, return it
        path = os.path.join(Settings.basic_settings.BASE_TEMP_DIR, id)
        if os.path.isdir(path):
            return path, id
    
    id = uuid.uuid4().hex
    path = os.path.join(Settings.basic_settings.BASE_TEMP_DIR, id)
    os.mkdir(path)
    return path, id
```

**Temporary File Workflow:**

```mermaid
sequenceDiagram
    participant UI as WebUI
    participant API as upload_temp_docs
    participant Util as get_temp_dir()
    participant FS as File System
    participant KB as Temporary KB
    
    UI->>API: Upload files
    API->>Util: get_temp_dir()
    Util->>FS: Create temp/{uuid}/
    FS-->>Util: path, id
    Util-->>API: temp directory
    
    API->>FS: Save uploaded files
    API->>KB: Create FAISS index
    KB->>FS: Save to temp/{uuid}/
    
    API-->>UI: Return knowledge_id={uuid}
    
    Note over UI,KB: Files remain until<br/>session ends or cleanup
```

**Sources:** [chatchat/server/utils.py:916-933](), [chatchat/webui_pages/dialogue/dialogue.py:81-86]()

### Media File Storage

Generated media files (e.g., text-to-image outputs) are stored with date-based organization:

```python
# Store generated image (text2image.py:52-62)
uid = uuid.uuid4().hex
today = datetime.now().strftime("%Y-%m-%d")
path = os.path.join(Settings.basic_settings.MEDIA_PATH, "image", today)
os.makedirs(path, exist_ok=True)
filename = f"image/{today}/{uid}.png"
with open(os.path.join(Settings.basic_settings.MEDIA_PATH, filename), "wb") as fp:
    fp.write(base64.b64decode(x.b64_json))
images.append(filename)
```

**Media URL Pattern:**
- Base URL: `{api_address}/media/`
- Full URL: `http://localhost:7861/media/image/2024-01-15/{uuid}.png`

**Sources:** [chatchat/server/agent/tools_factory/text2image.py:52-67](), [chatchat/server/api_server/server_app.py:57]()

## Database Migration and Maintenance

### Migration Operations

```mermaid
graph LR
    subgraph "Migration Modes"
        Recreate["recreate_vs<br/>Clear and rebuild vector stores"]
        UpdateDB["update_in_db<br/>Update using DB file list"]
        Increment["increment<br/>Add new files only"]
    end
    
    subgraph "Maintenance Operations"
        PruneDB["prune_db_docs()<br/>Delete DB records for missing files"]
        PruneFolder["prune_folder_files()<br/>Delete files not in DB"]
        Import["import_from_db()<br/>Import from backup"]
    end
    
    Recreate --> Result["Updated vector stores<br/>+ database records"]
    UpdateDB --> Result
    Increment --> Result
    
    PruneDB --> Cleanup["Synchronized state"]
    PruneFolder --> Cleanup
    
    style Recreate fill:#ffe1e1
    style PruneDB fill:#fff4e1
```

**Sources:** [chatchat/server/knowledge_base/migrate.py:107-243]()

### Migration Function Examples

#### Folder to Database Migration

```python
# migrate.py:107-209
def folder2db(
    kb_names: List[str],
    mode: Literal["recreate_vs", "update_in_db", "increment"],
    vs_type: str = Settings.kb_settings.DEFAULT_VS_TYPE,
    embed_model: str = get_default_embedding(),
    ...
):
    """
    Use existed files in local folder to populate database and/or vector store.
    
    Modes:
    - recreate_vs: Recreate all vector store and fill info to database
    - update_in_db: Update vector store using files that exist in database
    - increment: Create vector store for files not yet in database
    """
    for kb_name in kb_names:
        kb = KBServiceFactory.get_service(kb_name, vs_type, embed_model)
        
        if mode == "recreate_vs":
            kb.clear_vs()
            kb.create_kb()
            kb_files = file_to_kbfile(kb_name, list_files_from_folder(kb_name))
            files2vs(kb_name, kb_files)
            kb.save_vector_store()
        # ... other modes
```

**Sources:** [chatchat/server/knowledge_base/migrate.py:107-209]()

#### Database Pruning

```python
# migrate.py:211-227
def prune_db_docs(kb_names: List[str]):
    """
    Delete docs in database that not existed in local folder.
    Used after user deleted files in file browser.
    """
    for kb_name in kb_names:
        kb = KBServiceFactory.get_service_by_name(kb_name)
        if kb is not None:
            files_in_db = kb.list_files()
            files_in_folder = list_files_from_folder(kb_name)
            files = list(set(files_in_db) - set(files_in_folder))
            
            for kb_file in file_to_kbfile(kb_name, files):
                kb.delete_doc(kb_file, not_refresh_vs_cache=True)
            kb.save_vector_store()
```

**Sources:** [chatchat/server/knowledge_base/migrate.py:211-227]()

### Initial Setup and Profile Creation

```python
# migrate.py:20-22
from chatchat.server.db.repository.mcp_connection_repository import (
    create_mcp_profile,
)

# On first run, MCP profile is created with defaults
# This ensures global settings exist before any connections are added
```

**Sources:** [chatchat/server/knowledge_base/migrate.py:20-22]()

## Data Flow Summary

### Complete Request-Response Data Flow

```mermaid
sequenceDiagram
    participant UI as WebUI Session
    participant API as FastAPI Routes
    participant Chat as chat() function
    participant Agent as Agent Executor
    participant MsgRepo as message_repository
    participant MCPRepo as mcp_repository
    participant DB as SQLite/PostgreSQL
    participant FS as File System
    
    UI->>UI: save_session() to context
    UI->>API: POST /chat/completions
    
    API->>MsgRepo: add_message_to_db(query, conversation_id)
    MsgRepo->>DB: INSERT message
    DB-->>MsgRepo: message_id
    
    API->>Chat: chat(query, message_id, ...)
    Chat->>MsgRepo: filter_message(conversation_id)
    MsgRepo->>DB: SELECT messages WHERE conversation_id
    DB-->>MsgRepo: history[]
    
    Chat->>MCPRepo: get_enabled_mcp_connections()
    MCPRepo->>DB: SELECT * FROM mcp_connection WHERE enabled=true
    DB-->>MCPRepo: connections[]
    
    Chat->>Agent: invoke(input, history, mcp_connections)
    Agent-->>Chat: Stream events
    
    Chat->>MsgRepo: update_message(message_id, response, metadata)
    MsgRepo->>DB: UPDATE message SET response, metadata
    
    Note over Chat,FS: If media generated (e.g., images)
    Chat->>FS: Write to media/image/{date}/{uuid}.png
    
    Chat-->>API: Stream response chunks
    API-->>UI: SSE events
    UI->>UI: restore_session() from context
```

**Sources:** Multiple files across [chatchat/webui_pages/dialogue/dialogue.py](), [chatchat/server/chat/chat.py](), [chatchat/server/db/repository/]()

---

This data layer architecture provides:
- **Persistent conversation history** across sessions via database storage
- **MCP configuration management** with enable/disable control
- **Agent state preservation** through serialized intermediate steps
- **File and media storage** with organized directory structure
- **Migration and maintenance tools** for database synchronization
- **Session-based ephemeral state** in the WebUI for UI-specific data

---

# Page: Agent and Tool System

# Agent and Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/contributing/agent.md](docs/contributing/agent.md)
- [libs/chatchat-server/chatchat/pydantic_settings_file.py](libs/chatchat-server/chatchat/pydantic_settings_file.py)
- [libs/chatchat-server/chatchat/server/agents_registry/__init__.py](libs/chatchat-server/chatchat/server/agents_registry/__init__.py)
- [libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py](libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py)
- [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/es_kb_service.py](libs/chatchat-server/chatchat/server/knowledge_base/kb_service/es_kb_service.py)
- [libs/chatchat-server/chatchat/settings.py](libs/chatchat-server/chatchat/settings.py)
- [libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/client.py](libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/client.py)
- [libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/tools.py](libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/tools.py)
- [libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_knowledge_output_parsers.py](libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_knowledge_output_parsers.py)
- [libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_tools.py](libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_tools.py)
- [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py](libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py)
- [libs/chatchat-server/langchain_chatchat/agents/react/create_prompt_template.py](libs/chatchat-server/langchain_chatchat/agents/react/create_prompt_template.py)
- [libs/chatchat-server/langchain_chatchat/agents/structured_chat/platform_knowledge_bind.py](libs/chatchat-server/langchain_chatchat/agents/structured_chat/platform_knowledge_bind.py)
- [libs/chatchat-server/tests/data/knowledge_base/test_kb_for_migrate/content/readme.md](libs/chatchat-server/tests/data/knowledge_base/test_kb_for_migrate/content/readme.md)
- [libs/chatchat-server/tests/integration_tests/mcp_platform_tools/test_mcp_platform_tools.py](libs/chatchat-server/tests/integration_tests/mcp_platform_tools/test_mcp_platform_tools.py)

</details>



The Agent and Tool System in Langchain-Chatchat provides a comprehensive framework for enabling Large Language Models (LLMs) to interact with external tools, execute complex multi-step reasoning, and integrate with external systems through the Model Context Protocol (MCP). This system orchestrates the interaction between agents, tools, and execution engines to support both built-in tools and dynamically loaded external capabilities.

The system consists of four major subsections documented on separate pages:
- [Agent Types and Registry](#4.1) - Different agent implementations and the registry factory
- [Tool Framework](#4.2) - Built-in tools and the @regist_tool decorator system
- [Agent Execution Engine](#4.3) - PlatformToolsRunnable and the execution loop
- [MCP Integration](#4.4) - External tool servers via Model Context Protocol

**System Architecture Overview**

```mermaid
graph TB
    UserQuery[User Query] --> PTR[PlatformToolsRunnable]
    
    PTR --> Registry[agents_registry]
    Registry --> AgentTypes[Agent Types]
    
    subgraph AgentTypes[Agent Type Selection]
        PKM[platform-knowledge-mode]
        PA[platform-agent]
        GLM3[glm3]
        Qwen[qwen]
        TC[tool-calling]
    end
    
    PTR --> Executor[PlatformToolsAgentExecutor]
    
    subgraph ToolEcosystem[Tool Ecosystem]
        BuiltIn[Built-in Tools<br/>@regist_tool]
        MCPTools[MCP Tools<br/>MultiServerMCPClient]
    end
    
    Executor --> BuiltIn
    Executor --> MCPTools
    
    Executor --> OutputParser[Output Parsers]
    
    subgraph Parsers[Output Parser Types]
        PKParser[PlatformKnowledgeOutputParserCustom]
        GLM3Parser[StructuredGLM3ChatOutputParser]
        QwenParser[QwenChatAgentOutputParserCustom]
    end
    
    OutputParser --> Parsers
    Parsers --> Action[AgentAction/<br/>MCPToolAction]
    Action --> ToolExec[Tool Execution]
    ToolExec --> Response[Response]
```

Sources: [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:114-258](), [libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py:46-226](), [libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_tools.py:60-108]()

## 4.1 Agent Types and Registry

The agent registry system provides a factory function `agents_registry()` that creates model-specific agent executors based on the `agent_type` parameter. Each agent type is optimized for specific LLM capabilities and output formats.

**Agent Registry Factory Pattern**

```mermaid
graph TB
    Input[agents_registry<br/>agent_type parameter] --> Router{agent_type}
    
    Router -->|"glm3"| GLM3[create_structured_glm3_chat_agent]
    Router -->|"qwen"| Qwen[create_qwen_chat_agent]
    Router -->|"platform-agent"| PA[create_platform_tools_agent]
    Router -->|"platform-knowledge-mode"| PKM[create_platform_knowledge_agent]
    Router -->|"structured-chat-agent"| SCA[create_chat_agent]
    Router -->|"openai-functions"| OAF[create_openai_tools_agent]
    Router -->|"tool-calling"| TC[create_tool_calling_agent]
    Router -->|"default"| Default[Single chat agent]
    
    GLM3 --> Executor1[PlatformToolsAgentExecutor]
    Qwen --> Executor2[PlatformToolsAgentExecutor]
    PA --> Executor3[PlatformToolsAgentExecutor]
    PKM --> Executor4[PlatformToolsAgentExecutor<br/>with MCP tools]
    SCA --> Executor5[PlatformToolsAgentExecutor]
    OAF --> Executor6[AgentExecutor]
    TC --> Executor7[AgentExecutor]
    Default --> Executor8[AgentExecutor]
```

Sources: [libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py:46-226]()

### Agent Type Specifications

Each agent type has specific characteristics and use cases:

| Agent Type | Agent Creator Function | Output Parser | LLM Streaming | MCP Support | Use Case |
|------------|----------------------|---------------|---------------|-------------|----------|
| `platform-knowledge-mode` | `create_platform_knowledge_agent` | `PlatformKnowledgeOutputParserCustom` | Yes | Yes | Advanced agent with XML-based tool calling and MCP integration |
| `platform-agent` | `create_platform_tools_agent` | Native function calling | Yes | No | Standard function-calling capable models (GPT-4, Claude, etc.) |
| `glm3` | `create_structured_glm3_chat_agent` | `StructuredGLM3ChatOutputParser` | Yes | No | Optimized for GLM-3/GLM-4 models |
| `qwen` | `create_qwen_chat_agent` | `QwenChatAgentOutputParserCustom` | No | No | Optimized for Qwen-2/Qwen-1.5 models |
| `structured-chat-agent` | `create_chat_agent` | `StructuredChatOutputParserLC` | Yes | No | General structured chat agent |
| `tool-calling` | `create_tool_calling_agent` | Native | Yes | No | Native tool calling support |
| `openai-functions` | `create_openai_tools_agent` | Native | Yes | No | OpenAI function calling format |
| `default` | `create_chat_agent` | N/A | Yes | No | Simple chat without tools |

Sources: [libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py:58-218](), [libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_tools.py:71-104]()

### Platform-Knowledge-Mode Agent

The `platform-knowledge-mode` agent is the most advanced agent type, specifically designed to support MCP tool integration with XML-based output format:

**Key Characteristics:**
- Uses XML tags for tool invocation: `<use_mcp_tool>`, `<use_mcp_resource>`, `<thinking>`
- Supports MCP servers for external tool integration
- Custom output parser handles XML parsing and creates `MCPToolAction` objects
- Detailed system prompt with critical parameter rules and output structure requirements

The system prompt template for this agent is defined in `prompt_settings.yaml` under `action_model.platform-knowledge-mode.SYSTEM_PROMPT` [chatchat/settings.py:736-906]().

**XML Output Format Example:**
```xml
<thinking>Analyzing the user's request...</thinking>
<use_mcp_tool>
<server_name>weather-server</server_name>
<tool_name>get_forecast</tool_name>
<arguments>
{
  "city": "San Francisco",
  "days": 5
}
</arguments>
</use_mcp_tool>
```

Sources: [libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py:199-218](), [libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_knowledge_output_parsers.py:47-121](), [chatchat/settings.py:736-906]()

### GLM3 and Qwen Agents

The `glm3` and `qwen` agent types are optimized for specific Chinese LLM families:

**GLM3 Agent:**
- Specialized for ChatGLM-3 and GLM-4 models
- Custom output parser handles GLM's specific function calling format
- Optimized prompt template from `prompt_settings.yaml` [chatchat/settings.py:679-683]()

**Qwen Agent:**
- Designed for Qwen-2 and Qwen-1.5 models
- Streaming disabled by default (`llm.streaming = False`) due to compatibility
- Custom output parser for Qwen's structured output format
- ReAct-style prompt template [chatchat/settings.py:685-703]()

Sources: [libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py:58-93](), [libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_tools.py:14-15]()

### Prompt Templates and Customization

Agent prompts are customizable via `prompt_settings.yaml`. Each agent type can have custom system prompts and human message templates:

```yaml
action_model:
  glm3:
    SYSTEM_PROMPT: "..."
    HUMAN_MESSAGE: "..."
  qwen:
    SYSTEM_PROMPT: "..."
    HUMAN_MESSAGE: "..."
  platform-knowledge-mode:
    SYSTEM_PROMPT: "..."
    HUMAN_MESSAGE: "..."
```

Prompt templates are retrieved using `get_prompt_template_dict()` and converted to `ChatPromptTemplate` objects using specific creator functions like `create_prompt_glm3_template()`, `create_prompt_platform_knowledge_mode_template()`, etc.

Sources: [chatchat/settings.py:665-727](), [libs/chatchat-server/langchain_chatchat/agents/react/create_prompt_template.py:10-197]()

## 4.2 Tool Framework

The Tool Framework provides a registry system for both built-in tools and dynamically loaded MCP tools. Tools are registered using the `@regist_tool` decorator and converted to `AdapterAllTool` instances that implement LangChain's `BaseTool` interface.

**Tool Registration and Conversion Flow**

```mermaid
graph LR
    Define["Tool Definition<br/>@regist_tool"] --> Registry[TOOL_STRUCT_TYPE_TO_TOOL_CLASS]
    Registry --> Adapter[AdapterAllTool]
    
    User[User selects tools] --> ToolDict["Tool Dict<br/>{type: tool_name}"]
    ToolDict --> Parser[paser_all_tools]
    Parser --> Adapter
    
    Adapter --> Executor[PlatformToolsAgentExecutor]
    
    MCP[MCP Servers] --> MCPClient[MultiServerMCPClient]
    MCPClient --> MCPTools[MCPStructuredTool]
    MCPTools --> Executor
```

Sources: [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:159-174](), [libs/chatchat-server/langchain_chatchat/agent_toolkits/all_tools/registry.py]()

### Built-in Tools

Chatchat includes numerous pre-built tools configured in `tool_settings.yaml`:

| Tool Name | Configuration Key | Description | Requires API Key |
|-----------|------------------|-------------|------------------|
| `search_local_knowledgebase` | `search_local_knowledgebase` | Vector search in knowledge base | No |
| `search_internet` | `search_internet` | Web search (DuckDuckGo, Bing, Metaphor, Searx) | Depends on engine |
| `text2sql` | `text2sql` | Natural language to SQL query | No |
| `text2images` | `text2images` | Image generation | No |
| `calculate` | `calculate` | Math expression evaluation using numexpr | No |
| `weather_check` | `weather_check` | Weather query (Seniverse API) | Yes |
| `amap` | `amap` | Amap POI search and weather | Yes |
| `arxiv` | `arxiv` | ARXIV paper search | No |
| `wolfram` | `wolfram` | WolframAlpha computation | Yes |
| `search_youtube` | `search_youtube` | YouTube video search | No |
| `text2promql` | `text2promql` | Natural language to Prometheus query | No |
| `url_reader` | `url_reader` | URL content reading via Jina AI | No |

Sources: [chatchat/settings.py:473-615](), [docs/contributing/agent.md:14-31]()

### Tool Registration Pattern

Tools are registered using the `@regist_tool` decorator which associates metadata with the tool function:

```python
from chatchat.server.agent_toolkits.tools_registry import regist_tool, BaseToolOutput
from chatchat.server.pydantic_v1 import Field

@regist_tool(title="Math Calculator")
def calculate(text: str = Field(description="A math expression")) -> BaseToolOutput:
    """
    Useful to answer questions about simple calculations.
    Translate user question to a math expression that can be evaluated by numexpr.
    """
    import numexpr
    try:
        ret = str(numexpr.evaluate(text))
    except Exception as e:
        ret = f"wrong: {e}"
    return BaseToolOutput(ret)
```

**Key Components:**
- `@regist_tool(title="...")` - Registers tool in `TOOL_STRUCT_TYPE_TO_TOOL_CLASS`
- Parameter annotations with `Field(description="...")` - Help LLM understand parameters
- Docstring - Provides tool description for LLM
- `BaseToolOutput` - Standardized return type for tool results

Sources: [docs/contributing/agent.md:38-60]()

### Tool Configuration

Tools are enabled/disabled and configured via `tool_settings.yaml`:

```yaml
search_local_knowledgebase:
  use: true
  top_k: 3
  score_threshold: 2.0
  conclude_prompt:
    with_result: "..."
    without_result: "..."

search_internet:
  use: true
  search_engine_name: "duckduckgo"
  search_engine_config:
    bing:
      bing_search_url: "..."
      bing_key: ""
    duckduckgo: {}
  top_k: 5
  verbose: "Origin"
  conclude_prompt: "..."
```

Tool configuration includes:
- `use` - Enable/disable the tool
- Tool-specific parameters (API keys, endpoints, thresholds)
- `conclude_prompt` - Templates for processing tool output

Sources: [chatchat/settings.py:473-615]()

### Adapter Pattern for Tools

Built-in tools implement the `AdapterAllTool` pattern which converts tool dictionaries to LangChain-compatible tools:

1. Tool dictionary format: `{"type": "search_internet", "search_internet": {...config...}}`
2. `paser_all_tools()` converts to `AdapterAllTool` instance [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:159-174]()
3. Tool callbacks are injected for streaming and monitoring
4. Tool is registered with the agent executor

The tool execution flow:
```
User Query → Agent determines tool needed → Tool parameters parsed → 
AdapterAllTool.invoke() → Tool implementation → BaseToolOutput → 
Agent processes result
```

Sources: [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:159-174](), [libs/chatchat-server/langchain_chatchat/agent_toolkits/all_tools/tool.py]()

### Creating Custom Tools

To add a custom tool:

1. **Create tool function:**
```python
@regist_tool(title="Custom Tool")
def my_custom_tool(
    param1: str = Field(description="Description of param1"),
    param2: int = Field(default=10, description="Description of param2")
) -> BaseToolOutput:
    """
    Detailed description of what the tool does.
    Be specific about when to use this tool.
    """
    # Implementation
    result = perform_operation(param1, param2)
    return BaseToolOutput(result)
```

2. **Add configuration to `tool_settings.yaml`:**
```yaml
my_custom_tool:
  use: true
  custom_param: "value"
```

3. **Tool will be automatically discovered** when the tool type is included in the user's tool selection.

Sources: [docs/contributing/agent.md:35-78]()

## 4.3 Agent Execution Engine

The execution engine is built around `PlatformToolsRunnable` and `PlatformToolsAgentExecutor`, which orchestrate the interaction between the LLM, tools, and user queries.

**Execution Architecture**

```mermaid
graph TB
    ChatInput[Chat Input] --> PTR[PlatformToolsRunnable.invoke]
    
    PTR --> CreateTask[Create asyncio task<br/>with wrap_done]
    CreateTask --> Executor[agent_executor.ainvoke]
    
    subgraph ExecutionLoop[Agent Execution Loop]
        Executor --> LLM[LLM generates response]
        LLM --> Parser[Output Parser]
        Parser --> ActionCheck{Action Type?}
        
        ActionCheck -->|AgentAction| ToolCall[Execute Tool]
        ActionCheck -->|MCPToolAction| MCPCall[Execute MCP Tool]
        ActionCheck -->|AgentFinish| Finish[Final Answer]
        
        ToolCall --> Observation[Tool Observation]
        MCPCall --> Observation
        Observation --> FormatScratch[format_to_platform_tool_messages]
        FormatScratch --> LLM
    end
    
    PTR --> Callback[AgentExecutorAsyncIteratorCallbackHandler]
    Callback --> Stream{Event Type}
    
    Stream -->|llm_start/llm_new_token/llm_end| LLMStatus[PlatformToolsLLMStatus]
    Stream -->|agent_action| ActionStatus[PlatformToolsAction]
    Stream -->|tool_start| ToolStart[PlatformToolsActionToolStart]
    Stream -->|tool_end| ToolEnd[PlatformToolsActionToolEnd]
    Stream -->|agent_finish| FinishStatus[PlatformToolsFinish]
```

Sources: [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:114-379]()

### PlatformToolsRunnable

`PlatformToolsRunnable` is a `RunnableSerializable` that wraps the agent executor and provides streaming output through an async iterator:

**Key Components:**
- `agent_executor: AgentExecutor` - The underlying agent executor (usually `PlatformToolsAgentExecutor`)
- `agent_type: str` - Identifies which agent type is being used
- `callback: AgentExecutorAsyncIteratorCallbackHandler` - Callback for streaming events
- `intermediate_steps: List[Tuple[AgentAction, BaseToolOutput]]` - Stores action/observation pairs
- `history: List[Union[List, Tuple, Dict]]` - Conversation history
- `mcp_connections: dict` - MCP server connection configurations

Sources: [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:114-136]()

### Creating Agent Executors

The static method `PlatformToolsRunnable.create_agent_executor()` handles the full initialization:

**Initialization Steps:**

1. **Validate LLM**: Ensures LLM is `ChatPlatformAI` instance
2. **Setup callbacks**: Creates `AgentExecutorAsyncIteratorCallbackHandler` and combines with LLM callbacks
3. **Convert tools to platform format**: Uses `_get_assistants_tool()` to convert tools
4. **Separate built-in and custom tools**: 
   - Built-in tools (e.g., `{"type": "search_internet"}`) are parsed via `paser_all_tools()`
   - Custom LangChain tools are passed through directly
5. **Initialize MCP client**: Creates `MultiServerMCPClient` and loads MCP tools
6. **Create agent via registry**: Calls `agents_registry()` with all parameters
7. **Return PlatformToolsRunnable**: Wraps the executor with streaming capabilities

Sources: [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:175-258]()

### Execution Loop

The `invoke()` method implements the execution loop with streaming:

**Execution Flow:**

```mermaid
sequenceDiagram
    participant User
    participant PTR as PlatformToolsRunnable
    participant Executor as AgentExecutor
    participant Callback as CallbackHandler
    participant LLM
    participant Tool
    
    User->>PTR: invoke(chat_input)
    PTR->>PTR: Convert history to messages
    PTR->>Executor: ainvoke({input, chat_history, intermediate_steps})
    
    loop Agent Loop
        Executor->>LLM: Generate with tools
        LLM->>Callback: on_llm_start
        Callback-->>PTR: Yield PlatformToolsLLMStatus
        
        LLM->>Callback: on_llm_new_token
        Callback-->>PTR: Yield PlatformToolsLLMStatus
        
        LLM->>Executor: Return message with tool_calls
        Executor->>Callback: on_agent_action
        Callback-->>PTR: Yield PlatformToolsAction
        
        Executor->>Tool: Execute tool
        Tool->>Callback: on_tool_start
        Callback-->>PTR: Yield PlatformToolsActionToolStart
        
        Tool->>Callback: on_tool_end
        Callback-->>PTR: Yield PlatformToolsActionToolEnd
        
        alt Need more tools
            Executor->>LLM: Continue with observation
        else Final answer
            Executor->>Callback: on_agent_finish
            Callback-->>PTR: Yield PlatformToolsFinish
        end
    end
    
    PTR->>PTR: Update history and intermediate_steps
    PTR-->>User: Stream complete
```

Sources: [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:259-379]()

### PlatformToolsAgentExecutor

`PlatformToolsAgentExecutor` extends LangChain's `AgentExecutor` with additional capabilities:

**Enhanced Features:**
- Support for MCP tools alongside regular tools
- Custom intermediate step handling
- Integration with `AgentExecutorAsyncIteratorCallbackHandler` for streaming
- Stores both regular tools and MCP tools separately

**Key Methods:**
- `_call()` / `_acall()` - Execute the agent with tools
- `_take_next_step()` / `_atake_next_step()` - Execute single iteration of agent loop
- `_return()` / `_areturn()` - Format final output

The executor maintains `intermediate_steps` which stores the sequence of `(AgentAction, Observation)` tuples throughout execution, allowing the agent to reason over previous tool uses.

Sources: [libs/chatchat-server/langchain_chatchat/agents/all_tools_agent.py]()

### Output Event Types

The streaming system emits typed events throughout execution:

| Event Class | AgentStatus | Triggered By | Contains |
|-------------|-------------|--------------|----------|
| `PlatformToolsLLMStatus` | `llm_start` | LLM begins generation | `run_id`, `text=""` |
| `PlatformToolsLLMStatus` | `llm_new_token` | Token streamed | `run_id`, `text="token"` |
| `PlatformToolsLLMStatus` | `llm_end` | LLM completes | `run_id`, `text="full response"` |
| `PlatformToolsAction` | `agent_action` | Agent decides action | `run_id`, `tool`, `tool_input`, `log` |
| `PlatformToolsActionToolStart` | `tool_start` | Tool begins execution | `run_id`, `tool`, `tool_input` |
| `PlatformToolsActionToolEnd` | `tool_end` | Tool completes | `run_id`, `tool`, `tool_output` |
| `PlatformToolsFinish` | `agent_finish` | Final answer ready | `run_id`, `output`, `log` |
| `PlatformToolsApprove` | `tool_require_approval` | Tool needs approval | `run_id`, `tool`, `tool_input` |

These events are emitted by `AgentExecutorAsyncIteratorCallbackHandler` and yielded to the client via `PlatformToolsRunnable.invoke()`.

Sources: [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:283-368](), [libs/chatchat-server/langchain_chatchat/agents/platform_tools/schema.py]()

### Scratchpad Formatting

The `format_to_platform_tool_messages()` function converts `intermediate_steps` to message format for the LLM:

```
intermediate_steps = [
  (AgentAction(tool="search", tool_input="query"), "result1"),
  (AgentAction(tool="calculate", tool_input="2+2"), "4"),
]
```

This is formatted into messages that the LLM can understand, maintaining context across multiple tool invocations.

Sources: [libs/chatchat-server/langchain_chatchat/agents/format_scratchpad/all_tools.py]()

## 5. Extending the System

### 5.1 Adding Custom Tools

To add custom tools to the framework:

1. Create a new Python file in the tools registry directory
2. Define your tool function with appropriate parameter annotations
3. Use the `@regist_tool` decorator to register your tool
4. Ensure your tool returns a `BaseToolOutput` object with the result

Custom tools should include descriptive docstrings and parameter descriptions to help the model understand their purpose and usage.

Sources: [docs/contributing/agent.md:35-60]()

### 5.2 Custom Agent Prompts

For models that don't work well with the default Langchain prompts, you can customize the system prompts in the configuration file:

```yaml
# In prompt_settings.yaml
AGENT_PROMPT_TEMPLATES:
  glm3: >
    You can answer using the tools. Respond to the human as helpfully and
    accurately as possible...
```

This allows for optimization of prompts for specific model families to improve tool usage.

Sources: [docs/contributing/agent.md:112-131]()

## 6. Common Challenges and Solutions

### 6.1 Improving Tool Usage

To improve the likelihood of a model using tools when appropriate:

1. Use descriptive tool names and detailed descriptions
2. Include examples of when each tool should be used
3. In user prompts, explicitly indicate when tools should be used

For example, to encourage search tool usage:

```
Use the search_internet tool when:
- User asks to search for something online
- User wants to know recent news
- User clearly needs factual information you don't have
```

Sources: [docs/contributing/agent.md:83-108]()

### 6.2 Custom Agent Implementation for Non-standard Models

Some models may not produce output compatible with Langchain's default structured agent parsing. In these cases:

1. Create a custom agent implementation similar to the GLM3 and Qwen implementations
2. Customize the output parsing to handle the model's specific format
3. Register the custom agent implementation in the agent registry

This approach ensures that models with unique function calling formats can still be effectively used with the framework.

Sources: [docs/contributing/agent.md:130-132]()

## Summary

The Agent and Tool Framework provides a flexible, extensible system for enabling LLMs to interact with external tools. By accommodating different model families and providing easy tool registration, it allows Langchain-Chatchat to support complex, multi-step reasoning and information retrieval beyond what is possible with text generation alone. The framework is designed to be easily extended with new tools and agent implementations to support emerging models and use cases.

---

# Page: Agent Types and Registry

# Agent Types and Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/contributing/agent.md](docs/contributing/agent.md)
- [libs/chatchat-server/chatchat/pydantic_settings_file.py](libs/chatchat-server/chatchat/pydantic_settings_file.py)
- [libs/chatchat-server/chatchat/server/agents_registry/__init__.py](libs/chatchat-server/chatchat/server/agents_registry/__init__.py)
- [libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py](libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py)
- [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/es_kb_service.py](libs/chatchat-server/chatchat/server/knowledge_base/kb_service/es_kb_service.py)
- [libs/chatchat-server/chatchat/settings.py](libs/chatchat-server/chatchat/settings.py)
- [libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/client.py](libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/client.py)
- [libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/tools.py](libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/tools.py)
- [libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_knowledge_output_parsers.py](libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_knowledge_output_parsers.py)
- [libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_tools.py](libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_tools.py)
- [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py](libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py)
- [libs/chatchat-server/langchain_chatchat/agents/react/create_prompt_template.py](libs/chatchat-server/langchain_chatchat/agents/react/create_prompt_template.py)
- [libs/chatchat-server/langchain_chatchat/agents/structured_chat/platform_knowledge_bind.py](libs/chatchat-server/langchain_chatchat/agents/structured_chat/platform_knowledge_bind.py)
- [libs/chatchat-server/tests/data/knowledge_base/test_kb_for_migrate/content/readme.md](libs/chatchat-server/tests/data/knowledge_base/test_kb_for_migrate/content/readme.md)
- [libs/chatchat-server/tests/integration_tests/mcp_platform_tools/test_mcp_platform_tools.py](libs/chatchat-server/tests/integration_tests/mcp_platform_tools/test_mcp_platform_tools.py)

</details>



## Purpose and Scope

This page documents the agent type system in Langchain-Chatchat, which provides multiple specialized implementations for different large language models (LLMs) and use cases. The **agent registry** serves as a factory that routes requests to the appropriate agent implementation based on the specified `agent_type` parameter.

This page covers:
- Available agent types and their characteristics
- The `agents_registry()` function that creates agent executors
- Model-specific prompt templates and output parsers
- Guidelines for selecting the appropriate agent type

For information about tool integration and the `@regist_tool` decorator, see [Tool Framework](#4.2). For details on the execution engine (`PlatformToolsRunnable`, `PlatformToolsAgentExecutor`), see [Agent Execution Engine](#4.3). For MCP tool integration, see [MCP Integration](#4.4).

---

## Overview of Agent Types

Langchain-Chatchat supports seven distinct agent types, each optimized for specific LLM capabilities or interaction patterns:

| Agent Type | Primary Use Case | Output Format | Streaming Support |
|------------|------------------|---------------|-------------------|
| `platform-knowledge-mode` | MCP integration, XML-based tool calling | XML tags | Yes |
| `platform-agent` | Standard function calling with Platform AI | OpenAI tool format | Yes |
| `glm3` | GLM-3/GLM-4 models with custom tool calling | JSON blob | Yes |
| `qwen` | Qwen-2/Qwen-1.5 models | ReAct-style format | No |
| `tool-calling` | Native tool calling (OpenAI-compatible) | Function calls | Yes |
| `openai-functions` | OpenAI function calling with history | Function calls | Yes |
| `structured-chat-agent` | Generic structured chat | JSON blob | Yes |

**Sources:** [chatchat/server/agents_registry/agents_registry.py:46-226](), [chatchat/settings.py:327-336]()

---

## The Agent Registry System

### Registry Architecture

The agent registry is implemented as a factory function that constructs the appropriate agent executor based on the `agent_type` parameter:

```mermaid
graph TB
    subgraph "Agent Creation Flow"
        Input["agents_registry()<br/>agent_type, llm, tools, callbacks"]
        Router{agent_type<br/>value}
        
        Router -->|"glm3"| GLM3["create_structured_glm3_chat_agent()<br/>+ PlatformToolsAgentExecutor"]
        Router -->|"qwen"| Qwen["create_qwen_chat_agent()<br/>+ PlatformToolsAgentExecutor"]
        Router -->|"platform-agent"| Platform["create_platform_tools_agent()<br/>+ PlatformToolsAgentExecutor"]
        Router -->|"platform-knowledge-mode"| Knowledge["create_platform_knowledge_agent()<br/>+ PlatformToolsAgentExecutor"]
        Router -->|"structured-chat-agent"| Struct["create_chat_agent()<br/>+ PlatformToolsAgentExecutor"]
        Router -->|"openai-functions"| Functions["create_openai_tools_agent()<br/>+ RunnableMultiActionAgent"]
        Router -->|"tool-calling"| ToolCall["create_tool_calling_agent()<br/>+ RunnableMultiActionAgent"]
        
        Input --> Router
        
        GLM3 --> Executor["AgentExecutor instance"]
        Qwen --> Executor
        Platform --> Executor
        Knowledge --> Executor
        Struct --> Executor
        Functions --> Executor
        ToolCall --> Executor
    end
    
    subgraph "Configuration Sources"
        PromptSettings["prompt_settings.yaml<br/>action_model templates"]
        ModelSettings["model_settings.yaml<br/>SUPPORT_AGENT_MODELS"]
        
        PromptSettings -.->|"get_prompt_template_dict()"| Router
        ModelSettings -.->|"model compatibility"| Router
    end
```

**Diagram: Agent Registry Request Routing**

### Registry Function Signature

The `agents_registry()` function has the following signature:

```python
def agents_registry(
    agent_type: str,
    llm: BaseLanguageModel,
    llm_with_platform_tools: List[Dict[str, Any]] = [],
    tools: Sequence[Union[Dict[str, Any], Type[BaseModel], Callable, BaseTool]] = [],
    mcp_tools: Sequence[MCPStructuredTool] = [],
    callbacks: List[BaseCallbackHandler] = [],
    verbose: bool = False,
    **kwargs: Any,
) -> Union[PlatformToolsAgentExecutor, AgentExecutor]
```

**Key Parameters:**
- `agent_type`: String identifier for the agent implementation
- `llm`: The language model instance (typically `ChatPlatformAI`)
- `tools`: Built-in tools (search, knowledge base, calculate, etc.)
- `mcp_tools`: MCP-provided tools (only used by `platform-knowledge-mode`)
- `llm_with_platform_tools`: Tool definitions in OpenAI format for the LLM
- `callbacks`: Callback handlers for streaming and monitoring

**Sources:** [chatchat/server/agents_registry/agents_registry.py:46-55]()

---

## Agent Type Details

### platform-knowledge-mode

**Purpose:** Optimized for MCP (Model Context Protocol) tool integration with XML-based structured output.

**Key Characteristics:**
- Uses XML tags for tool invocation (e.g., `<use_mcp_tool>`, `<thinking>`)
- Supports both MCP tools and standard tools
- Custom output parser: `PlatformKnowledgeOutputParserCustom`
- Includes detailed system prompt for MCP operations

**Output Format Example:**
```xml
<thinking>
I need to calculate 2 times 5
</thinking>

<use_mcp_tool>
<server_name>math</server_name>
<tool_name>multiply</tool_name>
<arguments>
{
  "a": 2,
  "b": 5
}
</arguments>
</use_mcp_tool>
```

**Configuration:**
- Prompt template: `prompt_settings.yaml` → `action_model.platform-knowledge-mode`
- Creates agent using `create_platform_knowledge_agent()`
- Returns `PlatformToolsAgentExecutor` with both `tools` and `mcp_tools`

**When to Use:**
- Integrating external MCP servers for tool capabilities
- Need for structured thinking output before tool calls
- Complex multi-step reasoning with external tools

**Sources:** [chatchat/server/agents_registry/agents_registry.py:199-218](), [langchain_chatchat/agents/structured_chat/platform_knowledge_bind.py:91-134](), [chatchat/settings.py:736-927]()

---

### platform-agent

**Purpose:** Standard agent implementation for models supporting OpenAI-style function calling.

**Key Characteristics:**
- Uses OpenAI tool format (native function calling)
- Output parser: `parse_ai_message_to_platform_tool_action()`
- Supports streaming responses
- Simple system prompt configuration

**Output Format:**
The LLM returns tool calls as structured function call objects parsed by `parse_ai_message_to_platform_tool_action()`.

**Configuration:**
- Prompt template: `prompt_settings.yaml` → `action_model.platform-agent`
- Creates agent using `create_platform_tools_agent()`
- Returns `PlatformToolsAgentExecutor`

**When to Use:**
- Default choice for most modern LLMs with function calling support
- When you want straightforward tool integration without custom parsing
- Models that support OpenAI-compatible function calling

**Sources:** [chatchat/server/agents_registry/agents_registry.py:94-110](), [langchain_chatchat/agents/output_parsers/platform_tools.py:30-57](), [chatchat/settings.py:728-735]()

---

### glm3

**Purpose:** Specialized implementation for GLM-3 and GLM-4 series models.

**Key Characteristics:**
- Custom output parser: `StructuredGLM3ChatOutputParser`
- JSON blob format for tool calls
- Optimized prompt template for GLM models
- Includes special formatting for tool descriptions

**Output Format Example:**
```json
{
  "action": "search_internet",
  "action_input": {
    "query": "latest news"
  }
}
```

**Configuration:**
- Prompt template: `prompt_settings.yaml` → `action_model.glm3`
- Creates agent using `create_structured_glm3_chat_agent()`
- Returns `PlatformToolsAgentExecutor`
- Model compatibility: Listed in `SUPPORT_AGENT_MODELS`

**When to Use:**
- Using GLM-3-6B, GLM-4, or similar models
- Need for Chinese-optimized tool calling
- Models that work better with explicit JSON blob format

**Sources:** [chatchat/server/agents_registry/agents_registry.py:58-75](), [chatchat/settings.py:679-683](), [chatchat/settings.py:327-336]()

---

### qwen

**Purpose:** Specialized implementation for Qwen-2 and Qwen-1.5 models.

**Key Characteristics:**
- **Streaming disabled:** `llm.streaming = False` (model limitation)
- ReAct-style prompt format (Thought → Action → Observation)
- Custom output parser: `QwenChatAgentOutputParserCustom`
- Explicit action/action_input structure

**Output Format (ReAct style):**
```
Thought: I need to search for information
Action: search_internet
Action Input: {"query": "latest AI news"}
```

**Configuration:**
- Prompt template: `prompt_settings.yaml` → `action_model.qwen`
- Creates agent using `create_qwen_chat_agent()`
- Returns `PlatformToolsAgentExecutor`
- **Important:** Sets `llm.streaming = False`

**When to Use:**
- Using Qwen-2, Qwen-1.5, or similar models
- Models that follow ReAct reasoning patterns
- Acceptable to disable streaming

**Sources:** [chatchat/server/agents_registry/agents_registry.py:76-93](), [chatchat/settings.py:685-703]()

---

### tool-calling and openai-functions

**Purpose:** Native support for OpenAI-compatible tool calling APIs.

**Key Characteristics:**
- Uses LangChain's built-in `create_tool_calling_agent()` or `create_openai_tools_agent()`
- Returns `RunnableMultiActionAgent` (not `PlatformToolsAgentExecutor`)
- Minimal custom logic
- Direct OpenAI API compatibility

**Differences:**
- `openai-functions`: Supports `MessagesPlaceholder` for chat history
- `tool-calling`: Simpler implementation without explicit history support

**Configuration:**
- Prompt template: `prompt_settings.yaml` → `action_model.openai-functions`
- Creates agent using LangChain's built-in functions
- Returns `AgentExecutor` (standard LangChain, not Platform variant)

**When to Use:**
- Using OpenAI models (GPT-4, GPT-3.5-turbo)
- Need maximum compatibility with OpenAI API
- Want to leverage LangChain's native tool calling support

**Sources:** [chatchat/server/agents_registry/agents_registry.py:148-197](), [chatchat/settings.py:671-678]()

---

### structured-chat-agent

**Purpose:** Generic structured chat agent for models without native function calling.

**Key Characteristics:**
- JSON blob format with explicit action/action_input keys
- Output parser: `StructuredChatOutputParserLC`
- More verbose prompt template
- Fallback for models without specialized support

**Configuration:**
- Prompt template: `prompt_settings.yaml` → `action_model.structured-chat-agent`
- Creates agent using `create_chat_agent()`
- Returns `PlatformToolsAgentExecutor`

**When to Use:**
- Models without native function calling support
- Need for explicit structured reasoning format
- Fallback when other agent types are incompatible

**Sources:** [chatchat/server/agents_registry/agents_registry.py:111-128](), [chatchat/settings.py:704-727]()

---

## Prompt Templates and Configuration

### Prompt Template Structure

Each agent type has a corresponding prompt template in `prompt_settings.yaml` under the `action_model` key:

```yaml
action_model:
  glm3:
    SYSTEM_PROMPT: "... system instructions ..."
    HUMAN_MESSAGE: "Let's start! Human:{input}\n\n{agent_scratchpad}"
  
  qwen:
    SYSTEM_PROMPT: "... ReAct format instructions ..."
    HUMAN_MESSAGE: "Question: {input}\n\n{agent_scratchpad}\n\n"
  
  platform-agent:
    SYSTEM_PROMPT: "You are a helpful assistant"
    HUMAN_MESSAGE: "{input}\n\n"
  
  platform-knowledge-mode:
    SYSTEM_PROMPT: "... extensive MCP instructions ..."
    HUMAN_MESSAGE: "{input}"
```

### Prompt Template Retrieval

The registry uses `get_prompt_template_dict()` to load templates:

```python
template = get_prompt_template_dict("action_model", agent_type)
prompt = create_prompt_glm3_template(agent_type, template=template)
```

**Sources:** [chatchat/settings.py:665-927](), [langchain_chatchat/agents/react/create_prompt_template.py:10-197]()

---

## Output Parser Selection

```mermaid
graph LR
    subgraph "PlatformToolsAgentOutputParser"
        Instance["instance_type attribute"]
        
        Instance -->|"glm3"| GLM3Parser["StructuredGLM3ChatOutputParser"]
        Instance -->|"qwen"| QwenParser["QwenChatAgentOutputParserCustom"]
        Instance -->|"platform-agent"| PlatformParser["parse_ai_message_to_platform_tool_action()"]
        Instance -->|"platform-knowledge-mode"| KnowledgeParser["PlatformKnowledgeOutputParserCustom"]
        Instance -->|"GPT-4"| GPTParser["StructuredChatOutputParser"]
        Instance -->|"base"| BaseParser["StructuredChatOutputParserLC"]
    end
    
    GLM3Parser --> Action["AgentAction / AgentFinish"]
    QwenParser --> Action
    PlatformParser --> Action
    KnowledgeParser --> MCPAction["AgentAction / MCPToolAction / AgentFinish"]
    GPTParser --> Action
    BaseParser --> Action
```

**Diagram: Output Parser Routing by Instance Type**

The `PlatformToolsAgentOutputParser` class routes to different parsers based on the `instance_type` attribute:

- **glm3**: Parses JSON blobs with GLM-specific formatting
- **qwen**: Parses ReAct-style Thought/Action/Action Input format
- **platform-agent**: Uses `parse_ai_message_to_platform_tool_action()` for OpenAI tool format
- **platform-knowledge-mode**: Uses `PlatformKnowledgeOutputParserCustom` for XML parsing, returns `MCPToolAction` for MCP tools
- **GPT-4** / **base**: Generic structured chat parsing

**Sources:** [langchain_chatchat/agents/output_parsers/platform_tools.py:60-108](), [langchain_chatchat/agents/output_parsers/platform_knowledge_output_parsers.py:47-121]()

---

## Agent Creation in PlatformToolsRunnable

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant PTR as "PlatformToolsRunnable"
    participant Registry as "agents_registry()"
    participant Prompt as "Prompt Template"
    participant Agent as "Agent Creator Function"
    participant Executor as "PlatformToolsAgentExecutor"
    
    Client->>PTR: create_agent_executor(agent_type, llm, tools)
    PTR->>PTR: Initialize AgentExecutorAsyncIteratorCallbackHandler
    PTR->>PTR: Create MCP client (if connections provided)
    PTR->>PTR: Load MCP tools from client
    PTR->>Registry: agents_registry(agent_type, llm, tools, mcp_tools)
    
    Registry->>Prompt: get_prompt_template_dict(agent_type)
    Prompt-->>Registry: template dict
    
    Registry->>Agent: create_xxx_agent(llm, tools, prompt)
    Agent-->>Registry: agent runnable
    
    Registry->>Executor: PlatformToolsAgentExecutor(agent, tools)
    Executor-->>Registry: executor instance
    Registry-->>PTR: executor
    
    PTR-->>Client: PlatformToolsRunnable instance
```

**Diagram: Agent Creation Flow in PlatformToolsRunnable**

**Key Steps:**

1. **Callback Setup**: Creates `AgentExecutorAsyncIteratorCallbackHandler` for streaming
2. **MCP Client**: If `mcp_connections` provided, creates `MultiServerMCPClient` and loads MCP tools
3. **Registry Call**: Invokes `agents_registry()` with agent type, LLM, tools, and MCP tools
4. **Prompt Loading**: Registry loads appropriate prompt template from settings
5. **Agent Creation**: Calls model-specific agent creator function
6. **Executor Wrapping**: Wraps agent in executor with tools and callbacks
7. **Return**: Returns `PlatformToolsRunnable` instance ready for invocation

**Sources:** [langchain_chatchat/agents/platform_tools/base.py:175-257]()

---

## Supported Models Configuration

The `SUPPORT_AGENT_MODELS` list in settings defines which model names are compatible with agent functionality:

```python
SUPPORT_AGENT_MODELS: List[str] = [
    "chatglm3-6b",
    "glm-4",
    "openai-api",
    "Qwen-2",
    "qwen2-instruct",
    "gpt-3.5-turbo",
    "gpt-4o",
]
```

This list is used to validate model selection for agent-based chat. Models not in this list may not support tool calling or may require custom agent implementations.

**Sources:** [chatchat/settings.py:327-336]()

---

## Agent Selection Guide

### Decision Matrix

| Use Case | Recommended Agent Type | Reasoning |
|----------|------------------------|-----------|
| GLM-3 or GLM-4 models | `glm3` | Custom output parser for GLM format |
| Qwen-2 or Qwen-1.5 | `qwen` | ReAct-style prompt optimized for Qwen |
| OpenAI models (GPT-4, GPT-3.5) | `openai-functions` or `tool-calling` | Native OpenAI compatibility |
| MCP tool integration | `platform-knowledge-mode` | XML-based MCP tool support |
| General function calling | `platform-agent` | Standard OpenAI-style tools |
| Unknown/generic models | `structured-chat-agent` | Fallback with explicit JSON format |

### Configuration Checklist

When setting up a new agent:

1. **Select Agent Type**: Choose based on model capabilities
2. **Configure Prompt Template**: Edit `prompt_settings.yaml` → `action_model.<agent_type>`
3. **Set Model Name**: Ensure model is listed in `SUPPORT_AGENT_MODELS`
4. **Test Tool Calling**: Verify the model can parse tool descriptions and generate valid outputs
5. **Adjust Temperature**: Lower temperature (0.01-0.1) for more deterministic tool calling
6. **Enable Callbacks**: Use `AgentExecutorAsyncIteratorCallbackHandler` for streaming

### Common Issues

**Issue**: Model not calling tools
- **Solution**: Check if model is in `SUPPORT_AGENT_MODELS`, adjust prompt template to be more explicit

**Issue**: Output parsing errors
- **Solution**: Verify agent type matches model's output format, check output parser implementation

**Issue**: Streaming not working
- **Solution**: Ensure agent type uses `PlatformToolsAgentExecutor` (not standard `AgentExecutor`), check callback configuration

**Issue**: MCP tools not available
- **Solution**: Use `platform-knowledge-mode` agent type, verify MCP connections are established

---

**Sources:** [chatchat/server/agents_registry/agents_registry.py:46-226](), [chatchat/settings.py:304-464](), [langchain_chatchat/agents/platform_tools/base.py:114-257](), [langchain_chatchat/agents/output_parsers/platform_tools.py:60-108]()

---

# Page: Tool Framework

# Tool Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/contributing/agent.md](docs/contributing/agent.md)
- [docs/install/README_text2sql.md](docs/install/README_text2sql.md)
- [libs/chatchat-server/chatchat/server/agent/tools_factory/search_local_knowledgebase.py](libs/chatchat-server/chatchat/server/agent/tools_factory/search_local_knowledgebase.py)
- [libs/chatchat-server/chatchat/server/agent/tools_factory/text2image.py](libs/chatchat-server/chatchat/server/agent/tools_factory/text2image.py)
- [libs/chatchat-server/chatchat/server/agent/tools_factory/text2sql.py](libs/chatchat-server/chatchat/server/agent/tools_factory/text2sql.py)
- [libs/chatchat-server/chatchat/server/agents_registry/__init__.py](libs/chatchat-server/chatchat/server/agents_registry/__init__.py)
- [libs/chatchat-server/chatchat/server/api_server/chat_routes.py](libs/chatchat-server/chatchat/server/api_server/chat_routes.py)
- [libs/chatchat-server/chatchat/server/chat/chat.py](libs/chatchat-server/chatchat/server/chat/chat.py)
- [libs/chatchat-server/chatchat/server/utils.py](libs/chatchat-server/chatchat/server/utils.py)
- [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py](libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py)
- [libs/chatchat-server/langchain_chatchat/agent_toolkits/all_tools/tool.py](libs/chatchat-server/langchain_chatchat/agent_toolkits/all_tools/tool.py)

</details>



## Purpose and Scope

The Tool Framework provides the infrastructure for extending Langchain-Chatchat with custom capabilities that agents can invoke during conversations. This document covers the tool registration system, built-in tools, output formats, and the process of creating custom tools. For information about how agents execute tools, see [Agent Execution Engine](#4.3). For the overall agent architecture, see [Agent Types and Registry](#4.1).

Sources: [chatchat/server/agent/tools_factory/](https://github.com/chatchat-space/Langchain-Chatchat), [docs/contributing/agent.md:1-133]()

---

## Tool Registration Architecture

The tool framework uses a decorator-based registration system that automatically integrates tools into the agent ecosystem. Tools are registered at module import time and made available to agents through a centralized registry.

```mermaid
graph TB
    subgraph "Tool Definition"
        Decorator["@regist_tool decorator<br/>tools_registry.py"]
        Function["Tool Function<br/>with Field parameters"]
        Output["BaseToolOutput<br/>return value"]
    end
    
    subgraph "Tool Registry"
        Registry["tools_registry<br/>_TOOLS_REGISTRY"]
        ToolWrapper["BaseModel-wrapped Tool<br/>name, description, args"]
    end
    
    subgraph "Tool Discovery"
        GetTool["get_tool()<br/>server/utils.py:960"]
        UpdateKB["update_search_local_knowledgebase_tool()<br/>server/utils.py:936"]
        ListTools["list_tools API<br/>dialogue.py:145"]
    end
    
    subgraph "Tool Configuration"
        ToolSettings["tool_settings.yaml<br/>use, model_name, config"]
        GetToolConfig["get_tool_config()<br/>returns config dict"]
    end
    
    subgraph "Agent Integration"
        ChatSystem["chat()<br/>chat.py:134"]
        AgentExecutor["PlatformToolsRunnable<br/>executes tools"]
    end
    
    Decorator --> Function
    Function --> Output
    Decorator --> Registry
    Function --> ToolWrapper
    ToolWrapper --> Registry
    
    Registry --> GetTool
    Registry --> UpdateKB
    Registry --> ListTools
    
    ToolSettings --> GetToolConfig
    GetToolConfig --> Function
    
    GetTool --> ChatSystem
    ChatSystem --> AgentExecutor
    AgentExecutor --> Function
```

**Tool Registration Flow:**

1. **Definition**: Tools are defined as Python functions decorated with `@regist_tool`
2. **Registration**: The decorator adds the tool to `tools_registry._TOOLS_REGISTRY` at import time
3. **Discovery**: `get_tool()` retrieves registered tools, applying dynamic updates (e.g., for knowledge base lists)
4. **Configuration**: Tool-specific settings are loaded from `tool_settings.yaml` via `get_tool_config()`
5. **Execution**: Agents invoke tools through `PlatformToolsRunnable`, receiving `BaseToolOutput` responses

Sources: [chatchat/server/utils.py:936-971](), [chatchat/webui_pages/dialogue/dialogue.py:145-147](), [chatchat/server/chat/chat.py:168-170]()

---

## Tool Structure and Components

### Basic Tool Anatomy

Every tool in the framework consists of four key components:

```mermaid
graph LR
    subgraph "Tool Components"
        Decorator["@regist_tool<br/>title, description, return_direct"]
        Signature["Function Signature<br/>typed parameters"]
        Params["Field Descriptors<br/>description, choices, defaults"]
        Return["BaseToolOutput<br/>data, format, extras"]
    end
    
    Decorator --> Signature
    Signature --> Params
    Params --> Return
```

**Component Specifications:**

| Component | Purpose | Key Attributes |
|-----------|---------|----------------|
| `@regist_tool` | Register tool in global registry | `title`: display name<br/>`description`: LLM usage instructions<br/>`return_direct`: skip LLM interpretation |
| Function signature | Define tool interface | Function name becomes tool identifier<br/>Type hints for parameters |
| `Field` descriptors | Parameter metadata for LLM | `description`: parameter purpose<br/>`choices`: valid enum values<br/>Default values |
| `BaseToolOutput` | Structured return value | `data`: actual result<br/>`format`: "json" or callable<br/>`extras`: additional metadata |

Sources: [langchain_chatchat/agent_toolkits/all_tools/tool.py:45-83](), [docs/contributing/agent.md:38-76]()

### Example: Calculator Tool

```python
from chatchat.server.agent.tools_factory.tools_registry import regist_tool
from chatchat.server.pydantic_v1 import Field
from langchain_chatchat.agent_toolkits.all_tools.tool import BaseToolOutput

@regist_tool(title="数学计算器")
def calculate(text: str = Field(description="a math expression")) -> BaseToolOutput:
    """
    Useful to answer questions about simple calculations.
    Translate user question to a math expression that can be evaluated by numexpr.
    """
    import numexpr
    
    try:
        ret = str(numexpr.evaluate(text))
    except Exception as e:
        ret = f"wrong: {e}"
    
    return BaseToolOutput(ret)
```

**Key Elements:**
- **Decorator**: `@regist_tool(title="数学计算器")` registers the tool with a display name
- **Parameter**: `text` with `Field(description=...)` tells the LLM what to pass
- **Docstring**: Provides additional context for the LLM about when to use this tool
- **Return**: `BaseToolOutput(ret)` wraps the result for agent consumption

Sources: [docs/contributing/agent.md:42-56]()

---

## Built-in Tools

Langchain-Chatchat includes a comprehensive set of built-in tools covering various domains:

### Tool Inventory

| Tool Name | Module | Description | Key Features |
|-----------|--------|-------------|--------------|
| `search_local_knowledgebase` | `search_local_knowledgebase.py` | Vector search in local knowledge bases | Dynamic KB list, top_k, score_threshold |
| `text2sql` | `text2sql.py` | Natural language to SQL query | Read-only mode, table filtering, SQLDatabaseChain |
| `text2images` | `text2image.py` | Generate images from text | Multiple sizes, image storage, return_direct |
| `search_internet` | - | Web search via search engines | Configurable search provider |
| `calculate` | - | Mathematical expression evaluation | numexpr-based evaluation |
| `shell` | - | Execute system shell commands | Uses LangChain ShellTool |

Sources: [docs/contributing/agent.md:14-32](), [chatchat/server/agent/tools_factory/]()

### Tool Registration Pattern

Tools follow two registration patterns:

**1. Native Chatchat Tools** (direct implementation):

```mermaid
graph LR
    Function["Tool Function<br/>e.g., text2sql"]
    Config["get_tool_config()<br/>from tool_settings.yaml"]
    Logic["Business Logic<br/>SQLDatabaseChain, etc."]
    Output["BaseToolOutput<br/>formatted result"]
    
    Function --> Config
    Config --> Logic
    Logic --> Output
```

**2. LangChain Tool Wrappers** (adapter pattern):

```mermaid
graph LR
    Wrapper["@regist_tool wrapper"]
    LCTool["LangChain Tool<br/>e.g., ShellTool"]
    Invoke["tool.run()"]
    Output["BaseToolOutput<br/>wrapped result"]
    
    Wrapper --> LCTool
    LCTool --> Invoke
    Invoke --> Output
```

Sources: [docs/contributing/agent.md:62-78]()

---

## Tool Configuration System

Tools are configured through the `tool_settings.yaml` file, which controls availability, model selection, and tool-specific parameters.

### Configuration Structure

```yaml
# tool_settings.yaml structure
tool_name:
  use: true|false                    # Enable/disable tool
  model_name: "model-id"             # Specific model for this tool
  # Tool-specific configuration
  param1: value1
  param2: value2
```

### Example: text2sql Configuration

The `text2sql` tool demonstrates comprehensive configuration:

```yaml
text2sql:
  model_name: qwen-plus              # Dedicated model for SQL generation
  use: false                          # Disabled by default
  sqlalchemy_connect_str: mysql+pymysql://user:pass@host/db
  read_only: false                    # Allow write operations
  top_k: 50                           # Limit result rows
  return_intermediate_steps: true     # Include SQL in response
  table_names: []                     # Filter to specific tables
  table_comments: {}                  # Table descriptions for LLM
```

**Configuration Parameters:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `use` | boolean | Global enable/disable for tool |
| `model_name` | string | Override default model for this tool |
| `sqlalchemy_connect_str` | string | Database connection (text2sql) |
| `read_only` | boolean | Prevent write operations (text2sql) |
| `top_k` | integer | Result count limit |
| `table_names` | list | Restrict to specific tables |
| `table_comments` | dict | Additional context for LLM |

Sources: [docs/install/README_text2sql.md:14-70](), [chatchat/server/agent/tools_factory/text2sql.py:9-11]()

### Accessing Configuration at Runtime

Tools access their configuration through `get_tool_config()`:

```python
from chatchat.server.utils import get_tool_config

@regist_tool(title="Database Chat")
def text2sql(query: str = Field(description="Natural language query")):
    """Convert natural language to SQL and execute"""
    tool_config = get_tool_config("text2sql")  # Load from tool_settings.yaml
    
    model_name = tool_config["model_name"]
    top_k = tool_config["top_k"]
    read_only = tool_config["read_only"]
    
    # Use configuration in tool logic
    result = query_database(query=query, config=tool_config)
    return BaseToolOutput(result)
```

Sources: [chatchat/server/agent/tools_factory/text2sql.py:136-144](), [chatchat/server/api_server/chat_routes.py:108-112]()

---

## BaseToolOutput Format System

The `BaseToolOutput` class provides a flexible output format that serves both LLM consumption (as string) and programmatic use (as structured data).

### BaseToolOutput Architecture

```mermaid
graph TB
    subgraph "BaseToolOutput Structure"
        Class["BaseToolOutput<br/>Serializable"]
        Data["data: Any<br/>actual result"]
        Format["format: str | Callable<br/>serialization method"]
        Alias["data_alias: str<br/>alternate key name"]
        Extras["extras: dict<br/>additional metadata"]
    end
    
    subgraph "Serialization Methods"
        StrMethod["__str__()<br/>for LLM"]
        JsonFormat["format='json'<br/>JSON.dumps()"]
        CallableFormat["format=callable<br/>custom formatter"]
        DefaultFormat["default<br/>str(data)"]
    end
    
    subgraph "Serialization Context"
        LCSerializable["is_lc_serializable()<br/>LangChain integration"]
        Namespace["get_lc_namespace()<br/>['langchain_chatchat', ...]"]
    end
    
    Class --> Data
    Class --> Format
    Class --> Alias
    Class --> Extras
    
    StrMethod --> JsonFormat
    StrMethod --> CallableFormat
    StrMethod --> DefaultFormat
    
    Class --> LCSerializable
    Class --> Namespace
```

**BaseToolOutput Signature:**

```python
class BaseToolOutput(Serializable):
    def __init__(
        self,
        data: Any,                    # Primary result data
        format: str | Callable = None, # Serialization method
        data_alias: str = "",          # Alternative key for 'data'
        **extras: Any,                 # Additional metadata
    ) -> None: ...
```

Sources: [langchain_chatchat/agent_toolkits/all_tools/tool.py:45-83]()

### Format Options

**1. Default String Format** (simple text output):

```python
return BaseToolOutput("The calculation result is 42")
# LLM sees: "The calculation result is 42"
```

**2. JSON Format** (structured data):

```python
return BaseToolOutput(
    {"images": ["image1.png", "image2.png"], "message_type": 2},
    format="json"
)
# LLM sees: '{"images": ["image1.png", "image2.png"], "message_type": 2}'
```

**3. Custom Formatter** (callable):

```python
def format_context(output: BaseToolOutput) -> str:
    """Format knowledge base search results"""
    kb_name = output.data["knowledge_base"]
    docs = output.data["docs"]
    return f"Knowledge Base: {kb_name}\n" + "\n".join(
        f"- {doc['content'][:100]}..." for doc in docs
    )

return BaseToolOutput(
    {"knowledge_base": "samples", "docs": search_results},
    format=format_context
)
```

Sources: [chatchat/server/agent/tools_factory/search_local_knowledgebase.py:25-48](), [langchain_chatchat/agent_toolkits/all_tools/tool.py:66-73]()

### Output Examples from Built-in Tools

**text2images Tool** (multimodal output):

```python
@regist_tool(title="文本生成图片工具", return_direct=True)
def text2images(prompt: str, n: int = 1, size: str = "1024x1024"):
    """Generate images from text description"""
    # ... generate images ...
    return BaseToolOutput(
        {"message_type": MsgType.IMAGE, "images": ["image/2024-01-01/abc123.png"]},
        format="json"
    )
```

**search_local_knowledgebase Tool** (structured with custom format):

```python
@regist_tool(description=template_knowledge, title="本地知识库")
def search_local_knowledgebase(database: str, query: str):
    """Search local knowledge base"""
    ret = search_knowledgebase(query=query, database=database, config=tool_config)
    # ret = {"knowledge_base": "samples", "docs": [...]}
    return BaseToolOutput(ret, format=format_context)
```

Sources: [chatchat/server/agent/tools_factory/text2image.py:20-67](), [chatchat/server/agent/tools_factory/search_local_knowledgebase.py:38-48]()

---

## Creating Custom Tools

### Step-by-Step Tool Creation

**Step 1: Create Tool Module**

Create a new Python file in `chatchat/server/agent/tools_factory/` (e.g., `my_custom_tool.py`).

**Step 2: Define Tool Function**

```python
from chatchat.server.agent.tools_factory.tools_registry import regist_tool
from chatchat.server.pydantic_v1 import Field
from langchain_chatchat.agent_toolkits.all_tools.tool import BaseToolOutput
from chatchat.server.utils import get_tool_config

@regist_tool(
    title="My Custom Tool",              # Display name in UI
    description="Custom tool description" # Optional: override function docstring
)
def my_custom_tool(
    param1: str = Field(description="First parameter"),
    param2: int = Field(default=10, description="Second parameter"),
) -> BaseToolOutput:
    """
    This tool performs a custom operation.
    The LLM uses this docstring to understand when to invoke the tool.
    """
    # Load configuration (optional)
    config = get_tool_config("my_custom_tool")
    
    # Implement tool logic
    result = perform_custom_operation(param1, param2, config)
    
    # Return wrapped output
    return BaseToolOutput(result)
```

**Step 3: Add Configuration** (optional)

In `tool_settings.yaml`:

```yaml
my_custom_tool:
  use: true
  model_name: "gpt-4"  # Optional: specific model
  custom_param: "value"
```

Sources: [docs/contributing/agent.md:33-78]()

### Advanced Tool Patterns

**Pattern 1: Enum Parameter with Choices**

```python
@regist_tool(title="Weather Tool")
def get_weather(
    city: str = Field(description="City name"),
    unit: str = Field(
        default="celsius",
        description="Temperature unit",
        choices=["celsius", "fahrenheit"]  # LLM will only use these values
    ),
):
    """Get current weather for a city"""
    # Implementation
    return BaseToolOutput(f"Temperature in {city}: 20°{unit[0].upper()}")
```

**Pattern 2: Tool with External API**

```python
@regist_tool(title="External API Tool")
def call_external_api(query: str = Field(description="API query")):
    """Call external REST API"""
    config = get_tool_config("call_external_api")
    api_key = config["api_key"]
    api_url = config["api_url"]
    
    import requests
    response = requests.post(
        api_url,
        headers={"Authorization": f"Bearer {api_key}"},
        json={"query": query}
    )
    
    return BaseToolOutput(response.json(), format="json")
```

**Pattern 3: LangChain Tool Wrapper**

```python
from langchain_community.tools import WikipediaQueryRun
from langchain_community.utilities import WikipediaAPIWrapper

@regist_tool(title="Wikipedia Search")
def search_wikipedia(query: str = Field(description="Search query")):
    """Search Wikipedia for information"""
    wikipedia = WikipediaQueryRun(api_wrapper=WikipediaAPIWrapper())
    result = wikipedia.run(query)
    return BaseToolOutput(result)
```

Sources: [docs/contributing/agent.md:62-78](), [chatchat/server/agent/tools_factory/search_local_knowledgebase.py:38-48]()

---

## Tool Discovery and Dynamic Updates

### Tool Registry System

The tool registry maintains a global mapping of tool names to tool objects, which is populated at module import time.

```mermaid
graph TB
    subgraph "Import Time Registration"
        ImportFactory["import tools_factory<br/>__init__.py"]
        LoadModules["Load tool modules<br/>*.py in tools_factory/"]
        ExecuteDecorators["@regist_tool decorators<br/>execute"]
        PopulateRegistry["tools_registry._TOOLS_REGISTRY<br/>populated"]
    end
    
    subgraph "Runtime Discovery"
        GetTool["get_tool(name)<br/>utils.py:960"]
        ImportLib["importlib.reload<br/>refresh registry"]
        UpdateKB["update_search_local_knowledgebase_tool()<br/>utils.py:936"]
        ListKBs["list_kbs_from_db()<br/>get current KB list"]
    end
    
    subgraph "Agent Access"
        ChatSystem["chat() function<br/>chat.py:168"]
        FilterTools["Filter by tool_config<br/>enabled tools only"]
        AgentExec["PlatformToolsRunnable<br/>receives tools list"]
    end
    
    ImportFactory --> LoadModules
    LoadModules --> ExecuteDecorators
    ExecuteDecorators --> PopulateRegistry
    
    PopulateRegistry --> GetTool
    GetTool --> ImportLib
    GetTool --> UpdateKB
    UpdateKB --> ListKBs
    
    GetTool --> ChatSystem
    ChatSystem --> FilterTools
    FilterTools --> AgentExec
```

**Tool Discovery Flow:**

1. **Registration**: `@regist_tool` adds tools to `_TOOLS_REGISTRY` at import
2. **Refresh**: `get_tool()` calls `importlib.reload(tools_factory)` to ensure fresh registry
3. **Dynamic Update**: `update_search_local_knowledgebase_tool()` modifies tool descriptions/parameters based on current knowledge bases
4. **Filtering**: Only tools specified in `tool_config` are passed to agents

Sources: [chatchat/server/utils.py:936-971](), [chatchat/server/chat/chat.py:168-170]()

### Dynamic Knowledge Base Tool Updates

The `search_local_knowledgebase` tool has its description and parameter choices dynamically updated based on available knowledge bases:

```python
def update_search_local_knowledgebase_tool():
    """Update tool description with current KB list"""
    from chatchat.server.agent.tools_factory import tools_registry
    from chatchat.server.db.repository.knowledge_base_repository import list_kbs_from_db
    
    kbs = list_kbs_from_db()  # Get current knowledge bases
    
    # Build dynamic description
    KB_info_str = "\n".join([f"{kb.kb_name}: {kb.kb_info}" for kb in kbs])
    template = "Use local knowledgebase from one or more of these:\n{KB_info}\n..."
    template_knowledge = template.format(KB_info=KB_info_str, ...)
    
    # Update registered tool
    tool = tools_registry._TOOLS_REGISTRY.get("search_local_knowledgebase")
    if tool:
        tool.description = template_knowledge  # Update description
        tool.args["database"]["choices"] = [kb.kb_name for kb in kbs]  # Update choices
```

This ensures that agents always see the current list of available knowledge bases when deciding whether to use the tool.

Sources: [chatchat/server/utils.py:936-958](), [chatchat/server/agent/tools_factory/search_local_knowledgebase.py:17-23]()

---

## Tool Integration with Chat System

### Tool Selection Flow

```mermaid
sequenceDiagram
    participant UI as WebUI<br/>dialogue.py
    participant API as API<br/>chat_routes.py
    participant Utils as get_tool()<br/>utils.py
    participant Registry as tools_registry<br/>_TOOLS_REGISTRY
    participant Chat as chat()<br/>chat.py
    participant Agent as PlatformToolsRunnable
    
    UI->>API: POST /chat/completions<br/>body.tools=["search_local_knowledgebase"]
    API->>API: Convert tool names to OpenAI format
    
    loop For each tool name
        API->>Utils: get_tool_config(name)
        Utils-->>API: tool config dict
    end
    
    API->>Chat: chat(tool_config={...})
    
    Chat->>Utils: get_tool().values()
    Utils->>Registry: importlib.reload(tools_factory)
    Utils->>Utils: update_search_local_knowledgebase_tool()
    Registry-->>Utils: all registered tools
    Utils-->>Chat: List[BaseTool]
    
    Chat->>Chat: Filter tools by tool_config keys
    Chat->>Agent: PlatformToolsRunnable.create_agent_executor(tools=filtered_tools)
    Agent-->>Chat: agent_executor
    
    Note over Agent: Agent can now invoke filtered tools
```

**Integration Points:**

1. **UI Layer** ([dialogue.py:211-223]()): User selects tools from `list_tools()` API
2. **API Layer** ([chat_routes.py:74-90]()): Converts tool names to OpenAI-compatible format
3. **Tool Discovery** ([chat.py:168-170]()): `get_tool()` retrieves all registered tools
4. **Tool Filtering** ([chat.py:169]()): Only tools in `tool_config` are passed to agent
5. **Agent Execution** ([chat.py:119-127]()): `PlatformToolsRunnable` receives filtered tool list

Sources: [chatchat/server/api_server/chat_routes.py:45-125](), [chatchat/server/chat/chat.py:134-180](), [chatchat/webui_pages/dialogue/dialogue.py:145-235]()

### Tool Execution in Agent Loop

Once tools are passed to the agent, they are invoked during the agent execution loop:

```mermaid
graph TB
    subgraph "Agent Execution Loop"
        Input["User Query"]
        LLM["LLM generates action<br/>tool name + arguments"]
        Decision{Action Type}
        ToolCall["Invoke Tool<br/>tool.invoke(args)"]
        Observation["Tool Returns<br/>BaseToolOutput"]
        ProcessObs["LLM processes observation<br/>continues or finishes"]
        FinalAnswer["Final Answer"]
    end
    
    Input --> LLM
    LLM --> Decision
    Decision -->|"Use Tool"| ToolCall
    Decision -->|"Final Answer"| FinalAnswer
    ToolCall --> Observation
    Observation --> ProcessObs
    ProcessObs --> LLM
```

**Tool Invocation Details:**

- **Action Generation**: LLM selects tool name and generates arguments based on tool description and parameter `Field` descriptors
- **Tool Execution**: Agent calls `tool.invoke(args)`, which executes the tool function
- **Output Processing**: `BaseToolOutput.__str__()` is called to serialize result for LLM
- **Iteration**: LLM sees the observation and decides to call more tools or provide final answer

Sources: [chatchat/server/chat/chat.py:186-293]()

---

## Tool Output Processing Pipeline

### From Tool Execution to User Display

```mermaid
graph TB
    subgraph "Tool Execution"
        ToolFunc["Tool Function<br/>e.g., text2images()"]
        BaseOutput["BaseToolOutput<br/>(data, format, extras)"]
    end
    
    subgraph "Agent Processing"
        AgentExec["PlatformToolsRunnable<br/>tool invocation"]
        ToolEnd["PlatformToolsActionToolEnd<br/>tool_output field"]
        Serialize["BaseToolOutput.__str__()<br/>serialization"]
    end
    
    subgraph "Chat Iterator"
        ChatIter["chat_iterator_event()<br/>chat.py:148"]
        ParseOutput["Parse tool_output<br/>JSON if message_type"]
        OpenAIOutput["OpenAIChatOutput<br/>tool_calls array"]
    end
    
    subgraph "API Response"
        SSE["EventSourceResponse<br/>streaming chunks"]
        OpenAIClient["openai.Client<br/>dialogue.py:394"]
    end
    
    subgraph "WebUI Display"
        ProcessEvent["Process d.status<br/>AgentStatus.tool_end"]
        DisplayImage["Insert Image<br/>chat_box.insert_msg()"]
        DisplayText["Display Text<br/>chat_box.update_msg()"]
    end
    
    ToolFunc --> BaseOutput
    BaseOutput --> AgentExec
    AgentExec --> ToolEnd
    ToolEnd --> Serialize
    Serialize --> ChatIter
    ChatIter --> ParseOutput
    ParseOutput --> OpenAIOutput
    OpenAIOutput --> SSE
    SSE --> OpenAIClient
    OpenAIClient --> ProcessEvent
    ProcessEvent --> DisplayImage
    ProcessEvent --> DisplayText
```

**Processing Steps:**

1. **Tool Returns** `BaseToolOutput`: Tool function wraps result in `BaseToolOutput(data, format="json")`
2. **Agent Serializes**: `BaseToolOutput.__str__()` converts to string for LLM context
3. **Chat Iterator Parses**: `chat_iterator_event()` extracts `tool_output` from `PlatformToolsActionToolEnd`
4. **Message Type Detection**: If `tool_output` is JSON with `message_type`, sets `data["message_type"]`
5. **OpenAI Format**: Converts to `OpenAIChatOutput` with `tool_calls` array
6. **WebUI Processes**: Checks `d.message_type == MsgType.IMAGE` to display images vs text

**Special Cases:**

- **MsgType.IMAGE** ([chat.py:254-257]()): Image URLs extracted from tool output and displayed
- **Reference Documents** ([dialogue.py:492-508]()): Knowledge base search results shown in expander
- **Tool Details** ([dialogue.py:466-487]()): Function call details shown in collapsible section

Sources: [chatchat/server/chat/chat.py:244-258](), [chatchat/webui_pages/dialogue/dialogue.py:466-513]()

---

## Best Practices and Recommendations

### Tool Design Guidelines

**1. Clear and Specific Descriptions**

The LLM uses the docstring and `description` parameter to decide when to invoke a tool. Be explicit about:
- What the tool does
- When it should be used
- What it should NOT be used for

```python
@regist_tool(title="Internet Search")
def search_internet(query: str = Field(description="Search query")):
    """
    Use this tool when the user needs current information from the internet.
    Examples of when to use:
    - User asks to "search online for..."
    - Question requires recent/current information
    - You don't have knowledge about the topic
    
    Do NOT use this tool for:
    - Questions about your own capabilities
    - Simple math calculations
    - Questions that can be answered from existing knowledge
    """
```

**2. Parameter Field Descriptors**

Provide clear `Field(description=...)` for each parameter so the LLM knows what to pass:

```python
def search_local_knowledgebase(
    database: str = Field(
        description="Database for Knowledge Search",
        choices=["samples", "company_docs"]  # Enum values
    ),
    query: str = Field(description="Natural language search query"),
):
```

**3. Use Appropriate Output Formats**

Choose the right output format based on how the data will be consumed:

| Use Case | Format | Example |
|----------|--------|---------|
| Simple text result | Default | `BaseToolOutput("Result text")` |
| Structured data for LLM | `"json"` | `BaseToolOutput({"key": "value"}, format="json")` |
| Formatted display | Callable | `BaseToolOutput(data, format=format_func)` |
| Multimodal (images) | `"json"` with `message_type` | `BaseToolOutput({"message_type": MsgType.IMAGE, "images": [...]}, format="json")` |

**4. Configuration-Driven Behavior**

Avoid hardcoding values that may need to change:

```python
@regist_tool(title="Database Tool")
def query_db(query: str):
    config = get_tool_config("query_db")  # Load from tool_settings.yaml
    connection_str = config["connection_str"]
    timeout = config["timeout"]
    # Use config values...
```

Sources: [docs/contributing/agent.md:79-109](), [docs/install/README_text2sql.md:1-11]()

### Security Considerations

**1. Read-Only Operations** (text2sql example)

For database tools, implement read-only mode with multiple layers of protection:

```python
if read_only:
    # Layer 1: LLM pre-check
    read_only_result = llm.invoke("Can this SQL be executed in read-only mode?")
    if "cannot be executed" in read_only_result:
        return "Database is read-only, cannot fulfill request"
    
    # Layer 2: SQL interception
    event.listen(db._engine, "before_cursor_execute", intercept_sql)
```

Where `intercept_sql` blocks write operations:

```python
def intercept_sql(conn, cursor, statement, parameters, context, executemany):
    write_operations = ("insert", "update", "delete", "create", "drop", "alter", ...)
    if any(statement.strip().lower().startswith(op) for op in write_operations):
        raise OperationalError("Write operations not allowed in read-only mode")
```

**2. API Key Management**

Store API keys in `tool_settings.yaml`, never in code:

```yaml
external_api_tool:
  use: true
  api_key: "your-secret-key"
  api_url: "https://api.example.com"
```

**3. Input Validation**

Validate tool inputs before executing:

```python
@regist_tool(title="File Reader")
def read_file(filepath: str = Field(description="File path to read")):
    # Validate path is within allowed directory
    allowed_dir = Path("/safe/directory")
    requested_path = Path(filepath).resolve()
    
    if not requested_path.is_relative_to(allowed_dir):
        return BaseToolOutput("Error: Path outside allowed directory")
    
    # Safe to read file
    return BaseToolOutput(requested_path.read_text())
```

Sources: [chatchat/server/agent/tools_factory/text2sql.py:30-49](), [docs/install/README_text2sql.md:1-11]()

---

## Troubleshooting

### Common Issues

**Issue 1: Tool Not Appearing in Agent**

**Symptom**: Tool is registered but not available to agent

**Solutions**:
- Check `tool_settings.yaml` has `use: true` for the tool
- Verify tool is in the `tool_config` dict passed to `chat()`
- Check that `get_tool()` returns the tool (it reloads the registry)

```python
# Debug: List all registered tools
from chatchat.server.utils import get_tool
all_tools = get_tool()
print(all_tools.keys())  # Should include your tool name
```

**Issue 2: LLM Not Calling Tool**

**Symptom**: Agent doesn't invoke tool when it should

**Solutions**:
- Improve tool description to be more specific about when to use it
- Add examples in the docstring
- Check that parameter `Field` descriptions are clear
- Verify the LLM model has tool-calling capabilities
- Consider using prompt engineering to encourage tool use (see [docs/contributing/agent.md:79-109]())

**Issue 3: Tool Returns Wrong Format**

**Symptom**: Agent doesn't properly process tool output

**Solutions**:
- Ensure tool returns `BaseToolOutput`, not raw data
- For JSON data, use `format="json"` parameter
- For images, include `message_type` in output dict
- Check that `__str__()` serialization produces expected format

```python
# Correct format for image output
return BaseToolOutput(
    {"message_type": MsgType.IMAGE, "images": ["path/to/image.png"]},
    format="json"  # Important: serialize as JSON
)
```

Sources: [chatchat/server/chat/chat.py:254-257](), [chatchat/server/agent/tools_factory/text2image.py:65-67]()

---

# Page: Agent Execution Engine

# Agent Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/chatchat-server/.env](libs/chatchat-server/.env)
- [libs/chatchat-server/chatchat/__init__.py](libs/chatchat-server/chatchat/__init__.py)
- [libs/chatchat-server/chatchat/pydantic_settings_file.py](libs/chatchat-server/chatchat/pydantic_settings_file.py)
- [libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py](libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py)
- [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/es_kb_service.py](libs/chatchat-server/chatchat/server/knowledge_base/kb_service/es_kb_service.py)
- [libs/chatchat-server/chatchat/settings.py](libs/chatchat-server/chatchat/settings.py)
- [libs/chatchat-server/chatchat/utils.py](libs/chatchat-server/chatchat/utils.py)
- [libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/client.py](libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/client.py)
- [libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/tools.py](libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/tools.py)
- [libs/chatchat-server/langchain_chatchat/agents/format_scratchpad/all_tools.py](libs/chatchat-server/langchain_chatchat/agents/format_scratchpad/all_tools.py)
- [libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_knowledge_output_parsers.py](libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_knowledge_output_parsers.py)
- [libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_tools.py](libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_tools.py)
- [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py](libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py)
- [libs/chatchat-server/langchain_chatchat/agents/react/create_prompt_template.py](libs/chatchat-server/langchain_chatchat/agents/react/create_prompt_template.py)
- [libs/chatchat-server/langchain_chatchat/agents/structured_chat/platform_knowledge_bind.py](libs/chatchat-server/langchain_chatchat/agents/structured_chat/platform_knowledge_bind.py)
- [libs/chatchat-server/pyproject.toml](libs/chatchat-server/pyproject.toml)
- [libs/chatchat-server/tests/data/knowledge_base/test_kb_for_migrate/content/readme.md](libs/chatchat-server/tests/data/knowledge_base/test_kb_for_migrate/content/readme.md)
- [libs/chatchat-server/tests/integration_tests/mcp_platform_tools/test_mcp_platform_tools.py](libs/chatchat-server/tests/integration_tests/mcp_platform_tools/test_mcp_platform_tools.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

The Agent Execution Engine is the core orchestration system that manages the iterative reasoning loop for agent-based interactions in Langchain-Chatchat. This page documents `PlatformToolsRunnable`, the agent executor, output parsers, and the event streaming system that enables real-time tool execution and response generation.

For information about agent types and the registry system, see [Agent Types and Registry](#4.1). For tool framework details, see [Tool Framework](#4.2). For MCP integration specifics, see [MCP Integration](#4.4).

---

## Architecture Overview

The execution engine follows a layered architecture where `PlatformToolsRunnable` serves as the primary entry point, delegating to `PlatformToolsAgentExecutor` for the actual agent loop execution. Output parsers translate LLM responses into structured actions, and a callback system streams execution events to the caller.

```mermaid
graph TB
    subgraph "Entry Point"
        PTR["PlatformToolsRunnable<br/>create_agent_executor()"]
        Invoke["invoke(chat_input)"]
    end
    
    subgraph "Orchestration Layer"
        Executor["PlatformToolsAgentExecutor<br/>ainvoke()"]
        Agent["RunnableAgent<br/>from agents_registry()"]
        Callback["AgentExecutorAsyncIteratorCallbackHandler"]
    end
    
    subgraph "Parsing Layer"
        OutputParser["PlatformToolsAgentOutputParser"]
        GLM3Parser["StructuredGLM3ChatOutputParser"]
        QwenParser["QwenChatAgentOutputParserCustom"]
        KnowledgeParser["PlatformKnowledgeOutputParserCustom"]
    end
    
    subgraph "Execution Context"
        History["History<br/>List[Dict]"]
        IntermediateSteps["intermediate_steps<br/>List[Tuple[AgentAction, Output]]"]
        MCPClient["MultiServerMCPClient<br/>MCP connections"]
    end
    
    subgraph "Output Events"
        Action["PlatformToolsAction"]
        ToolStart["PlatformToolsActionToolStart"]
        ToolEnd["PlatformToolsActionToolEnd"]
        Finish["PlatformToolsFinish"]
        LLMStatus["PlatformToolsLLMStatus"]
    end
    
    PTR -->|creates| Executor
    PTR -->|creates| Agent
    PTR -->|creates| Callback
    PTR -->|creates| MCPClient
    Invoke -->|async for| Callback
    
    Executor -->|uses| Agent
    Executor -->|emits to| Callback
    
    Agent -->|uses| OutputParser
    OutputParser -->|routes to| GLM3Parser
    OutputParser -->|routes to| QwenParser
    OutputParser -->|routes to| KnowledgeParser
    
    Executor -->|reads| History
    Executor -->|reads/writes| IntermediateSteps
    Executor -->|calls tools via| MCPClient
    
    Callback -->|yields| Action
    Callback -->|yields| ToolStart
    Callback -->|yields| ToolEnd
    Callback -->|yields| Finish
    Callback -->|yields| LLMStatus
    
    style PTR fill:#f0fff0
    style OutputParser fill:#fff4e1
    style Callback fill:#e1f5ff
```

**Sources:** [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:114-379](), [libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py:46-226]()

---

## PlatformToolsRunnable: Core Orchestrator

`PlatformToolsRunnable` is the primary execution engine class, implementing `RunnableSerializable[Dict, OutputType]`. It provides a factory method for creating agent executors and an `invoke()` method that returns an async iterator of execution events.

### Class Structure

```mermaid
graph LR
    subgraph "PlatformToolsRunnable"
        Fields["agent_executor: AgentExecutor<br/>agent_type: str<br/>callback: Callback<br/>intermediate_steps: List<br/>history: List<br/>mcp_connections: dict"]
        
        Create["create_agent_executor()<br/>@classmethod"]
        Invoke["invoke(chat_input)<br/>→ AsyncIterable"]
        CreateMCP["create_mcp_client()<br/>@staticmethod"]
        ParseTools["paser_all_tools()<br/>@staticmethod"]
    end
    
    Create -->|instantiates| Fields
    Invoke -->|uses| Fields
    CreateMCP -->|initializes| Fields
    
    style Create fill:#f0fff0
    style Invoke fill:#ffe1e1
```

**Key Responsibilities:**

| Responsibility | Method | Description |
|---------------|--------|-------------|
| **Agent Creation** | `create_agent_executor()` | Factory method that creates agent executor with tools, LLM, and MCP connections |
| **Execution** | `invoke()` | Returns async iterator that streams execution events |
| **MCP Setup** | `create_mcp_client()` | Initializes `MultiServerMCPClient` with stdio/SSE connections |
| **Tool Parsing** | `paser_all_tools()` | Converts tool dictionaries to `AdapterAllTool` instances |

**Sources:** [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:114-136](), [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:176-257]()

### Factory Method: create_agent_executor()

The `create_agent_executor()` class method is the primary entry point for creating a configured agent execution engine.

```mermaid
sequenceDiagram
    participant Caller
    participant Factory as create_agent_executor()
    participant Registry as agents_registry()
    participant MCPClient as MultiServerMCPClient
    participant Executor as PlatformToolsAgentExecutor
    
    Caller->>Factory: agent_type, llm, tools, mcp_connections
    Factory->>Factory: Create callback handler
    Factory->>Factory: Parse tools (built-in + custom)
    Factory->>MCPClient: create_mcp_client(connections)
    MCPClient-->>Factory: MCP client with sessions
    Factory->>MCPClient: get_tools()
    MCPClient-->>Factory: mcp_tools list
    Factory->>Registry: agent_type, llm, tools, mcp_tools
    Registry-->>Factory: AgentExecutor instance
    Factory->>Executor: Instantiate PlatformToolsRunnable
    Executor-->>Caller: PlatformToolsRunnable
```

**Parameters:**
- `agent_type` (str): Type identifier for agent routing (e.g., "platform-knowledge-mode", "glm3")
- `llm` (BaseLanguageModel): Must be `ChatPlatformAI` instance
- `tools` (Sequence): List of tools (dicts, callables, or BaseTool instances)
- `mcp_connections` (dict): MCP server connection configurations
- `callbacks` (List[BaseCallbackHandler]): Additional callback handlers

**Process:**
1. Creates `AgentExecutorAsyncIteratorCallbackHandler` for event streaming
2. Merges callbacks: `[callback] + llm.callbacks + callbacks`
3. Parses built-in tools via `paser_all_tools()` using `TOOL_STRUCT_TYPE_TO_TOOL_CLASS` registry
4. Creates MCP client via `create_mcp_client()` and loads MCP tools
5. Calls `agents_registry()` to create agent-specific executor
6. Returns configured `PlatformToolsRunnable` instance

**Sources:** [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:176-257]()

### MCP Client Initialization

The `create_mcp_client()` static method sets up MCP connections for external tool servers:

```python
@staticmethod
async def create_mcp_client(connections: dict[str, StdioConnection | SSEConnection]) -> MultiServerMCPClient:
    # Auto-inject PYTHONHASHSEED=0 for stdio connections
    for server_name, connection in connections.items():
        if connection["transport"] == "stdio":
            connection["env"] = {
                **os.environ,
                "PYTHONHASHSEED": "0",
            }
    
    # Create and initialize client
    client = MultiServerMCPClient(connections)
    await client.__aenter__()
    return client
```

**Environment Handling:**
- Automatically injects `os.environ` + `PYTHONHASHSEED=0` for stdio connections
- Ensures consistent subprocess environment for reproducible execution
- Uses `nest_asyncio.apply()` to handle nested event loops

**Sources:** [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:138-157](), [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:225-236]()

---

## Agent Executor and Execution Loop

The execution loop is managed by `PlatformToolsAgentExecutor`, which is created by `agents_registry()` based on the agent type. Different agent types use different prompt formats and output parsers.

### Agent Executor Creation via agents_registry()

The `agents_registry()` function is a factory that routes to agent-specific implementations:

```mermaid
graph TB
    Registry["agents_registry()<br/>agent_type, llm, tools, mcp_tools"]
    
    GLM3["glm3<br/>StructuredGLM3ChatOutputParser"]
    Qwen["qwen<br/>QwenChatAgentOutputParserCustom"]
    PlatformAgent["platform-agent<br/>ToolsAgentOutputParser"]
    Knowledge["platform-knowledge-mode<br/>PlatformKnowledgeOutputParserCustom"]
    ToolCalling["tool-calling/openai-tools<br/>Native function calling"]
    
    Executor["PlatformToolsAgentExecutor<br/>return_intermediate_steps=True"]
    StandardExecutor["AgentExecutor<br/>Standard LangChain"]
    
    Registry -->|glm3| GLM3
    Registry -->|qwen| Qwen
    Registry -->|platform-agent| PlatformAgent
    Registry -->|platform-knowledge-mode| Knowledge
    Registry -->|tool-calling| ToolCalling
    
    GLM3 --> Executor
    Qwen --> Executor
    PlatformAgent --> Executor
    Knowledge --> Executor
    ToolCalling --> StandardExecutor
    
    style Registry fill:#fff4e1
    style Knowledge fill:#f0fff0
```

**Agent Type Routing:**

| Agent Type | Prompt Template | Output Parser | Use Case |
|-----------|-----------------|---------------|----------|
| `glm3` | `create_prompt_glm3_template` | `StructuredGLM3ChatOutputParser` | ChatGLM-3/4 models |
| `qwen` | `create_prompt_structured_react_template` | `QwenChatAgentOutputParserCustom` | Qwen-2/1.5 models |
| `platform-agent` | `create_prompt_platform_template` | Standard tools parser | General tool calling |
| `platform-knowledge-mode` | `create_prompt_platform_knowledge_mode_template` | `PlatformKnowledgeOutputParserCustom` | XML-based with MCP support |
| `tool-calling` | GPT function format | Native function calling | OpenAI-compatible models |

**Sources:** [libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py:46-226]()

### Execution Loop Implementation

The execution loop in `PlatformToolsAgentExecutor` follows the ReAct (Reasoning + Acting) pattern:

```mermaid
stateDiagram-v2
    [*] --> Initialize
    Initialize --> LLM_Call: Agent receives input
    LLM_Call --> Parse_Output: LLM generates response
    Parse_Output --> Is_Action: Output parser extracts actions
    
    Is_Action --> Tool_Execution: Action detected
    Is_Action --> Final_Answer: AgentFinish detected
    
    Tool_Execution --> Tool_Start_Event: Emit tool start
    Tool_Start_Event --> Execute_Tool: Run tool coroutine
    Execute_Tool --> Tool_End_Event: Emit tool end
    Tool_End_Event --> Store_Steps: Append to intermediate_steps
    Store_Steps --> LLM_Call: Feed observation back
    
    Final_Answer --> Update_History: Store in history
    Update_History --> [*]
    
    note right of LLM_Call
        Includes:
        - input (query)
        - chat_history
        - intermediate_steps
    end note
    
    note right of Tool_Execution
        For MCP tools:
        - Call via MCPStructuredTool
        - Use server session
        - Return CallToolResult
    end note
```

**Loop Variables:**

| Variable | Type | Purpose |
|----------|------|---------|
| `input` | str | User query |
| `chat_history` | List[BaseMessage] | Converted from `History` objects |
| `intermediate_steps` | List[Tuple[AgentAction, Output]] | Accumulated tool calls and results |
| `agent_scratchpad` | List[BaseMessage] | Formatted via `format_to_platform_tool_messages()` |

**Sources:** [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:259-378](), [libs/chatchat-server/langchain_chatchat/agents/format_scratchpad/all_tools.py:56-136]()

---

## Output Parsers

Output parsers are responsible for converting raw LLM output into structured `AgentAction` or `AgentFinish` objects. The system uses a polymorphic parser that routes to agent-specific implementations.

### PlatformToolsAgentOutputParser

The `PlatformToolsAgentOutputParser` is a multi-action parser that routes based on `instance_type`:

```mermaid
graph TB
    Input["LLM Output<br/>ChatGeneration"]
    Router["PlatformToolsAgentOutputParser<br/>instance_type: str"]
    
    GPT["StructuredChatOutputParser<br/>JSON format"]
    GLM3["StructuredGLM3ChatOutputParser<br/>Custom GLM format"]
    Qwen["QwenChatAgentOutputParserCustom<br/>ReAct format"]
    Platform["parse_ai_message_to_platform_tool_action<br/>Function calling"]
    Knowledge["PlatformKnowledgeOutputParserCustom<br/>XML format"]
    Base["StructuredChatOutputParserLC<br/>Fallback"]
    
    Output["List[AgentAction] | AgentFinish"]
    
    Input --> Router
    Router -->|instance_type=="GPT-4"| GPT
    Router -->|instance_type=="glm3"| GLM3
    Router -->|instance_type=="qwen"| Qwen
    Router -->|instance_type=="platform-agent"| Platform
    Router -->|instance_type=="platform-knowledge-mode"| Knowledge
    Router -->|instance_type=="base"| Base
    
    GPT --> Output
    GLM3 --> Output
    Qwen --> Output
    Platform --> Output
    Knowledge --> Output
    Base --> Output
    
    style Router fill:#fff4e1
    style Knowledge fill:#f0fff0
```

**Parser Selection Logic:**
```python
def parse_result(self, result: List[Generation], *, partial: bool = False):
    if self.instance_type == "GPT-4":
        return self.gpt_base_parser.parse(result[0].text)
    elif self.instance_type == "glm3":
        return self.glm3_base_parser.parse(result[0].text)
    elif self.instance_type == "platform-agent":
        message = result[0].message
        return parse_ai_message_to_platform_tool_action(message)
    elif self.instance_type == "platform-knowledge-mode":
        return self.knowledge_parser.parse_result(result, partial=partial)
    # ... other types
```

**Sources:** [libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_tools.py:60-108]()

### XML-Based Knowledge Mode Parser

The `PlatformKnowledgeOutputParserCustom` handles the specialized XML format used by the `platform-knowledge-mode` agent, including MCP tool calls:

```mermaid
graph TB
    XMLInput["LLM Response<br/>&lt;thinking&gt; &lt;use_mcp_tool&gt;"]
    Parser["PlatformKnowledgeOutputParserCustom"]
    
    Clean["Remove &lt;/think&gt; prefix"]
    Wrap["Wrap in &lt;root&gt;&lt;/root&gt;"]
    Parse["ET.fromstring()"]
    
    Iterate["Iterate top-level tags"]
    
    MCPTag["&lt;use_mcp_tool&gt;<br/>Extract server_name, tool_name, arguments"]
    OtherTag["Other tool tags<br/>Extract tag name and child elements"]
    ThinkingTag["&lt;thinking&gt;<br/>Skip (internal reasoning)"]
    
    MCPAction["MCPToolAction<br/>server_name, tool, tool_input"]
    GenericAction["AgentAction<br/>tool, tool_input"]
    
    FinalResult["List[AgentAction | MCPToolAction]<br/>or AgentFinish"]
    
    XMLInput --> Parser
    Parser --> Clean
    Clean --> Wrap
    Wrap --> Parse
    Parse --> Iterate
    
    Iterate --> MCPTag
    Iterate --> OtherTag
    Iterate --> ThinkingTag
    
    MCPTag --> MCPAction
    OtherTag --> GenericAction
    ThinkingTag -.->|ignore| Iterate
    
    MCPAction --> FinalResult
    GenericAction --> FinalResult
    
    style Parser fill:#f0fff0
    style MCPAction fill:#e1f5ff
```

**XML Parsing Logic:**

```python
# Extract cleaned content
cleaned_content = str(message.content).replace("</think>", "")
wrapped_xml = f"<root>{cleaned_content}</root>"
root = ET.fromstring(wrapped_xml)

# Iterate all top-level tags
for elem in root:
    if elem.tag == 'use_mcp_tool':
        server_name = elem.find("server_name").text.strip()
        tool_name = elem.find("tool_name").text.strip()
        arguments_raw = elem.find("arguments").text.strip()
        _, json_input = try_parse_json_object(arguments_raw)
        
        act = MCPToolAction(
            server_name=server_name,
            tool=tool_name,
            tool_input=json_input,
            log=log_text
        )
    elif elem.tag == 'thinking':
        continue  # Skip internal reasoning
    else:
        # Generic tool call
        tool_name = elem.tag
        tool_input = {child.tag: child.text.strip() for child in elem}
        act = AgentAction(tool=tool_name, tool_input=tool_input, log=log_text)
```

**MCP Tool Action Structure:**
- `MCPToolAction` extends `AgentAction` with `server_name` attribute
- Enables tool execution routing to specific MCP server sessions
- Arguments are parsed as JSON objects via `try_parse_json_object()`

**Sources:** [libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_knowledge_output_parsers.py:47-121]()

---

## Event Streaming System

The execution engine streams typed events back to callers through the callback handler. This enables real-time UI updates and progress tracking.

### Event Type Hierarchy

```mermaid
classDiagram
    class OutputType {
        <<union>>
    }
    
    class PlatformToolsAction {
        +str run_id
        +AgentStatus status
        +str tool
        +dict tool_input
        +str log
        +to_json() dict
    }
    
    class PlatformToolsActionToolStart {
        +str run_id
        +AgentStatus status
        +str tool
        +dict tool_input
        +to_json() dict
    }
    
    class PlatformToolsActionToolEnd {
        +str run_id
        +AgentStatus status
        +str tool
        +str tool_output
        +to_json() dict
    }
    
    class PlatformToolsFinish {
        +str run_id
        +AgentStatus status
        +dict return_values
        +str log
        +to_json() dict
    }
    
    class PlatformToolsLLMStatus {
        +str run_id
        +AgentStatus status
        +str text
        +to_json() dict
    }
    
    class AgentStatus {
        <<enumeration>>
        llm_start
        llm_new_token
        llm_end
        agent_action
        tool_start
        tool_end
        agent_finish
        error
    }
    
    OutputType <|-- PlatformToolsAction
    OutputType <|-- PlatformToolsActionToolStart
    OutputType <|-- PlatformToolsActionToolEnd
    OutputType <|-- PlatformToolsFinish
    OutputType <|-- PlatformToolsLLMStatus
    
    PlatformToolsAction --> AgentStatus
    PlatformToolsActionToolStart --> AgentStatus
    PlatformToolsActionToolEnd --> AgentStatus
    PlatformToolsFinish --> AgentStatus
    PlatformToolsLLMStatus --> AgentStatus
```

**Event Types:**

| Event Type | Status | Purpose |
|-----------|--------|---------|
| `PlatformToolsAction` | `agent_action` | Agent decided to use a tool |
| `PlatformToolsActionToolStart` | `tool_start` | Tool execution began |
| `PlatformToolsActionToolEnd` | `tool_end` | Tool execution completed |
| `PlatformToolsFinish` | `agent_finish` | Agent produced final answer |
| `PlatformToolsLLMStatus` | `llm_start`, `llm_new_token`, `llm_end` | LLM generation events |

**Sources:** [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:105-111]()

### Event Generation Flow

The `invoke()` method in `PlatformToolsRunnable` transforms callback events into typed output objects:

```mermaid
sequenceDiagram
    participant Caller
    participant Invoke as invoke()
    participant Executor as agent_executor.ainvoke()
    participant Callback as AgentExecutorCallback
    participant Transform as Event Transform
    
    Caller->>Invoke: chat_input
    Invoke->>Invoke: Convert history to messages
    Invoke->>Executor: input, chat_history, intermediate_steps
    
    par Execution
        Executor->>Executor: Run agent loop
        Executor->>Callback: Emit events
    and Streaming
        loop async for chunk
            Callback->>Invoke: JSON event
            Invoke->>Transform: Parse event
            
            alt status == agent_action
                Transform->>Caller: PlatformToolsAction
            else status == tool_start
                Transform->>Caller: PlatformToolsActionToolStart
            else status == tool_end
                Transform->>Caller: PlatformToolsActionToolEnd
            else status == agent_finish
                Transform->>Caller: PlatformToolsFinish
            else status == llm_new_token
                Transform->>Caller: PlatformToolsLLMStatus(text)
            end
        end
    end
    
    Invoke->>Invoke: Update history with final output
    Invoke->>Invoke: Extend intermediate_steps
```

**Event Transformation Logic:**
```python
async for chunk in self.callback.aiter():
    data = json.loads(chunk)
    
    if data["status"] == AgentStatus.agent_action:
        class_status = PlatformToolsAction(
            run_id=data["run_id"], 
            status=data["status"], 
            **data["action"]
        )
    elif data["status"] == AgentStatus.tool_start:
        class_status = PlatformToolsActionToolStart(
            run_id=data["run_id"],
            status=data["status"],
            tool_input=data["tool_input"],
            tool=data["tool"],
        )
    # ... other status types
    
    yield class_status
```

**Sources:** [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:259-378]()

---

## Complete Execution Flow

This sequence diagram shows the complete lifecycle of an agent execution, from invocation through tool calls to final answer.

```mermaid
sequenceDiagram
    participant User
    participant PTR as PlatformToolsRunnable
    participant Executor as PlatformToolsAgentExecutor
    participant Agent as RunnableAgent
    participant LLM as ChatPlatformAI
    participant Parser as OutputParser
    participant Tool as BaseTool/MCPTool
    participant Callback as Callback Handler
    
    User->>PTR: invoke("Calculate 2*5")
    PTR->>PTR: Convert history to messages
    PTR->>Executor: ainvoke({input, chat_history, intermediate_steps})
    
    activate Executor
    
    Executor->>Callback: chain_start
    Callback-->>User: PlatformToolsLLMStatus(chain_start)
    
    loop Agent Loop
        Executor->>Agent: invoke({input, agent_scratchpad})
        Agent->>LLM: Generate with prompt + tools
        
        LLM->>Callback: llm_start
        Callback-->>User: PlatformToolsLLMStatus(llm_start)
        
        loop Token Streaming
            LLM->>Callback: llm_new_token
            Callback-->>User: PlatformToolsLLMStatus(text="...")
        end
        
        LLM->>Callback: llm_end
        Callback-->>User: PlatformToolsLLMStatus(llm_end)
        
        Agent->>Parser: parse_result(generation)
        
        alt AgentAction
            Parser-->>Agent: List[AgentAction]
            Agent-->>Executor: AgentAction
            
            Executor->>Callback: agent_action
            Callback-->>User: PlatformToolsAction(tool, tool_input)
            
            Executor->>Tool: execute(tool_input)
            
            Tool->>Callback: tool_start
            Callback-->>User: PlatformToolsActionToolStart
            
            Tool->>Tool: Run tool logic
            
            Tool-->>Executor: observation
            
            Executor->>Callback: tool_end
            Callback-->>User: PlatformToolsActionToolEnd(tool_output)
            
            Executor->>Executor: Append to intermediate_steps
            
        else AgentFinish
            Parser-->>Agent: AgentFinish
            Agent-->>Executor: AgentFinish(return_values)
            
            Executor->>Callback: agent_finish
            Callback-->>User: PlatformToolsFinish(output)
            
            Note over Executor: Exit loop
        end
    end
    
    deactivate Executor
    
    PTR->>PTR: history.append(user message)
    PTR->>PTR: history.append(assistant message)
    PTR->>PTR: intermediate_steps.extend()
    PTR-->>User: Iterator complete
```

**Key Execution Points:**

1. **Initialization** [base.py:263-279]():
   - Convert `History` objects to LangChain messages
   - Create async task for `agent_executor.ainvoke()`
   - Start consuming callback events

2. **Agent Loop** [agents_registry.py:46-226]():
   - Format agent scratchpad from intermediate_steps
   - Call LLM with prompt, chat_history, and scratchpad
   - Parse output into actions or finish

3. **Tool Execution**:
   - Extract tool name and arguments from action
   - Execute tool coroutine (async)
   - Capture observation/output
   - Append (action, output) to intermediate_steps

4. **Event Streaming** [base.py:284-367]():
   - Transform JSON events from callback to typed objects
   - Yield to caller for real-time updates
   - Continue until `agent_finish` or error

5. **Finalization** [base.py:372-376]():
   - Update history with user and assistant messages
   - Store intermediate_steps for potential follow-up queries

**Sources:** [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:259-379](), [libs/chatchat-server/tests/integration_tests/mcp_platform_tools/test_mcp_platform_tools.py:23-63]()

---

## MCP Tool Execution

MCP tools require special handling due to their server-specific execution context. The execution engine maintains MCP client sessions and routes tool calls to the appropriate server.

### MCP Tool Call Routing

```mermaid
graph TB
    Action["MCPToolAction<br/>server_name, tool_name, arguments"]
    
    Executor["PlatformToolsAgentExecutor"]
    
    Lookup["Look up tool by name"]
    
    MCPTool["MCPStructuredTool<br/>server_name attribute"]
    
    Session["Get ClientSession<br/>for server_name"]
    
    Call["session.call_tool(tool_name, arguments)"]
    
    Result["CallToolResult<br/>content: List[TextContent | ImageContent]"]
    
    Convert["_convert_call_tool_result()"]
    
    Observation["Tool observation<br/>(str or BaseToolOutput)"]
    
    Action --> Executor
    Executor --> Lookup
    Lookup --> MCPTool
    MCPTool --> Session
    Session --> Call
    Call --> Result
    Result --> Convert
    Convert --> Observation
    Observation --> Executor
    
    style MCPTool fill:#e1f5ff
    style Call fill:#f0fff0
```

**Execution Steps:**

1. **Action Detection**: Parser extracts `MCPToolAction` with `server_name` attribute
2. **Tool Lookup**: Executor finds matching `MCPStructuredTool` in tool list
3. **Session Retrieval**: Gets active `ClientSession` for the MCP server
4. **Tool Invocation**: Calls `session.call_tool(tool_name, arguments)` async
5. **Result Processing**: Converts `CallToolResult` to string observation
6. **Error Handling**: If `isError=True`, raises `ToolException`

**MCPStructuredTool Implementation:**

```python
class MCPStructuredTool(StructuredTool):
    server_name: str
    
    async def call_tool(self, **arguments: dict[str, Any]):
        call_tool_result = await session.call_tool(tool.name, arguments)
        return _convert_call_tool_result(call_tool_result)
```

**Result Conversion:**
- Extracts `TextContent` items into string list
- Non-text content (images, embedded resources) stored separately
- Single text content returned as plain string
- Multiple text contents returned as list of strings

**Sources:** [libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/tools.py:109-148](), [libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_knowledge_output_parsers.py:25-36]()

---

## State Management

The execution engine maintains stateful context across multiple invocations, enabling multi-turn conversations and iterative tool usage.

### State Variables

| Variable | Location | Type | Purpose |
|----------|----------|------|---------|
| `history` | `PlatformToolsRunnable` | `List[Union[List, Tuple, Dict]]` | Conversation history (user + assistant messages) |
| `intermediate_steps` | `PlatformToolsRunnable` | `List[Tuple[AgentAction, Output]]` | Tool call history within current session |
| `agent_scratchpad` | Agent input | `List[BaseMessage]` | Formatted intermediate_steps for LLM context |
| `chat_history` | Agent input | `List[BaseMessage]` | Formatted history for LLM context |

### State Flow Diagram

```mermaid
stateDiagram-v2
    [*] --> Fresh_State: create_agent_executor()
    
    Fresh_State: history = []<br/>intermediate_steps = []
    
    Fresh_State --> First_Invoke: invoke(query1)
    
    First_Invoke: Convert history to messages<br/>Format scratchpad
    
    First_Invoke --> Execute_1: ainvoke()
    
    Execute_1: Agent loop<br/>Tool calls stored
    
    Execute_1 --> Update_1: Store results
    
    Update_1: history.append(user, assistant)<br/>intermediate_steps.extend()
    
    Update_1 --> Second_Invoke: invoke(query2)
    
    Second_Invoke: Previous context available<br/>chat_history includes query1<br/>intermediate_steps preserved
    
    Second_Invoke --> Execute_2: ainvoke()
    
    Execute_2 --> Update_2: Further accumulation
    
    Update_2 --> [*]
    
    note right of Fresh_State
        Initial state from factory
    end note
    
    note right of Update_1
        State mutation happens here
        history: user/assistant messages
        intermediate_steps: tool actions
    end note
```

**State Update Logic:**

```python
# After agent_executor completes
self.history.append({"role": "user", "content": chat_input})
self.history.append({
    "role": "assistant", 
    "content": self.callback.outputs["output"]
})
self.intermediate_steps.extend(self.callback.intermediate_steps)
```

**History Conversion:**
```python
if self.history:
    _history = [History.from_data(h) for h in self.history]
    _chat_history = [h.to_msg_tuple() for h in _history]
    history_message.extend(convert_to_messages(_chat_history))
```

**Scratchpad Formatting:**
```python
agent_scratchpad = format_to_platform_tool_messages(x["intermediate_steps"])
```

The `format_to_platform_tool_messages()` function converts `(AgentAction, observation)` tuples into `AIMessage` and `ToolMessage` pairs for LLM consumption.

**Sources:** [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:123-126](), [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:264-277](), [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:372-376]()

---

## Error Handling

The execution engine includes comprehensive error handling at multiple levels:

### Error Types

```mermaid
graph TB
    Errors["Error Sources"]
    
    Parse["Parse Errors<br/>Invalid LLM output"]
    Tool["Tool Errors<br/>Tool execution failures"]
    MCP["MCP Errors<br/>Connection/server failures"]
    LLM["LLM Errors<br/>API failures, timeouts"]
    
    Handler["wrap_done()<br/>Exception catcher"]
    
    ErrorEvent["PlatformToolsLLMStatus<br/>status=error"]
    
    ToolException["ToolException<br/>isError=True from MCP"]
    
    Fallback["AgentFinish<br/>return_values with error"]
    
    Errors --> Parse
    Errors --> Tool
    Errors --> MCP
    Errors --> LLM
    
    Parse --> Handler
    Tool --> Handler
    MCP --> ToolException
    LLM --> Handler
    
    ToolException --> ErrorEvent
    Handler --> ErrorEvent
    
    ErrorEvent --> Fallback
    
    style Handler fill:#ffe1e1
    style ErrorEvent fill:#ffe1e1
```

**Error Handling Mechanisms:**

1. **Execution Wrapper** [base.py:93-102]():
```python
async def wrap_done(fn: Awaitable, event: asyncio.Event):
    try:
        await fn
    except Exception as e:
        logger.error(f"{e.__class__.__name__}: {msg}", exc_info=e)
    finally:
        event.set()  # Signal iterator to stop
```

2. **Parser Fallback** [platform_knowledge_output_parsers.py:113-115]():
```python
except Exception as e:
    logger.error(e)
    return AgentFinish(
        return_values={"output": str(message.content)}, 
        log=str(message.content)
    )
```

3. **MCP Tool Errors** [tools.py:103-104]():
```python
if call_tool_result.isError:
    raise ToolException(tool_content)
```

4. **Event Error Status** [base.py:348-353]():
```python
elif data["status"] == AgentStatus.error:
    class_status = PlatformToolsLLMStatus(
        run_id=data.get("run_id", "abc"),
        status=data["status"],
        text=json.dumps(data, ensure_ascii=False),
    )
```

**Recovery Strategies:**
- Parse errors: Return raw LLM output as `AgentFinish`
- Tool errors: Log error, return error observation to agent
- MCP errors: Raise `ToolException`, caught by executor
- Execution errors: Logged, event set to complete iterator gracefully

**Sources:** [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:93-102](), [libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_knowledge_output_parsers.py:113-116](), [libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/tools.py:88-106]()

---

## Usage Example

A complete example demonstrating agent executor creation and event consumption:

```python
from chatchat.server.agents_registry.agents_registry import agents_registry
from chatchat.server.utils import get_ChatPlatformAIParams
from langchain_chatchat import ChatPlatformAI
from langchain_chatchat.agents import PlatformToolsRunnable
from langchain_chatchat.agents.platform_tools import (
    PlatformToolsAction, PlatformToolsFinish, 
    PlatformToolsActionToolStart, PlatformToolsActionToolEnd
)

# Create LLM
llm_params = get_ChatPlatformAIParams(
    model_name="glm-4.5",
    temperature=0.01,
    max_tokens=12000,
)
llm = ChatPlatformAI(**llm_params)

# Create agent executor with MCP connections
agent_executor = PlatformToolsRunnable.create_agent_executor(
    agent_type="platform-knowledge-mode",
    agents_registry=agents_registry,
    llm=llm,
    mcp_connections={
        "math": {
            "command": "python",
            "args": ["/path/to/math_server.py"],
            "transport": "stdio"
        }
    },
)

# Execute with streaming
chat_iterator = agent_executor.invoke(chat_input="Calculate 2 * 5")

async for item in chat_iterator:
    if isinstance(item, PlatformToolsAction):
        print(f"Action: {item.tool} with input {item.tool_input}")
    elif isinstance(item, PlatformToolsActionToolStart):
        print(f"Tool {item.tool} starting...")
    elif isinstance(item, PlatformToolsActionToolEnd):
        print(f"Tool result: {item.tool_output}")
    elif isinstance(item, PlatformToolsFinish):
        print(f"Final answer: {item.return_values['output']}")
```

**Sources:** [libs/chatchat-server/tests/integration_tests/mcp_platform_tools/test_mcp_platform_tools.py:24-63]()

---

## Performance Considerations

### Async Event Loop Handling

The execution engine uses `nest_asyncio` to handle nested event loops, which is necessary when running async code in environments that already have an event loop (e.g., Jupyter notebooks):

```python
import nest_asyncio
nest_asyncio.apply()

if sys.version_info < (3, 10):
    loop = asyncio.get_event_loop()
else:
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
```

### Callback Merging

Callbacks are merged from multiple sources to ensure comprehensive event capture:

```python
callback = AgentExecutorAsyncIteratorCallbackHandler()
final_callbacks = [callback] + llm.callbacks
if callbacks:
    final_callbacks.extend(callbacks)
llm.callbacks = final_callbacks
```

This ensures:
- Custom callbacks from caller are preserved
- LLM's built-in callbacks are maintained
- Execution callback receives all events

### Intermediate Steps Accumulation

The `intermediate_steps` list grows with each tool call within a session. For long conversations:
- Consider periodic clearing of old steps
- Balance between context retention and memory usage
- LLMs have context length limits that may truncate scratchpad

**Sources:** [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:225-236](), [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:195-200]()

---

## Summary

The Agent Execution Engine provides a robust, extensible framework for agent-based interactions in Langchain-Chatchat:

**Key Components:**
- `PlatformToolsRunnable`: Main orchestrator with factory method for creating configured agents
- `PlatformToolsAgentExecutor`: Manages the ReAct execution loop
- Polymorphic output parsers: Support multiple agent types (GLM3, Qwen, platform-agent, knowledge-mode)
- Event streaming: Real-time updates via typed event objects
- MCP integration: Server-specific tool execution with session management
- State management: Conversation history and intermediate steps for multi-turn interactions

**Design Principles:**
- **Separation of concerns**: Parsing, execution, and event streaming are distinct layers
- **Extensibility**: New agent types added via registry pattern
- **Type safety**: Strongly-typed event objects for compile-time checking
- **Async-first**: Full async/await support for concurrent tool execution
- **Error resilience**: Comprehensive error handling with graceful degradation

For related information, see [Agent Types and Registry](#4.1), [Tool Framework](#4.2), and [MCP Integration](#4.4).

---

# Page: MCP Integration

# MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/chatchat-server/chatchat/pydantic_settings_file.py](libs/chatchat-server/chatchat/pydantic_settings_file.py)
- [libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py](libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py)
- [libs/chatchat-server/chatchat/server/api_server/api_schemas.py](libs/chatchat-server/chatchat/server/api_server/api_schemas.py)
- [libs/chatchat-server/chatchat/server/api_server/mcp_routes.py](libs/chatchat-server/chatchat/server/api_server/mcp_routes.py)
- [libs/chatchat-server/chatchat/server/api_server/server_app.py](libs/chatchat-server/chatchat/server/api_server/server_app.py)
- [libs/chatchat-server/chatchat/server/db/models/mcp_connection_model.py](libs/chatchat-server/chatchat/server/db/models/mcp_connection_model.py)
- [libs/chatchat-server/chatchat/server/db/repository/mcp_connection_repository.py](libs/chatchat-server/chatchat/server/db/repository/mcp_connection_repository.py)
- [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/es_kb_service.py](libs/chatchat-server/chatchat/server/knowledge_base/kb_service/es_kb_service.py)
- [libs/chatchat-server/chatchat/server/knowledge_base/migrate.py](libs/chatchat-server/chatchat/server/knowledge_base/migrate.py)
- [libs/chatchat-server/chatchat/settings.py](libs/chatchat-server/chatchat/settings.py)
- [libs/chatchat-server/chatchat/webui.py](libs/chatchat-server/chatchat/webui.py)
- [libs/chatchat-server/chatchat/webui_pages/mcp/__init__.py](libs/chatchat-server/chatchat/webui_pages/mcp/__init__.py)
- [libs/chatchat-server/chatchat/webui_pages/mcp/dialogue.py](libs/chatchat-server/chatchat/webui_pages/mcp/dialogue.py)
- [libs/chatchat-server/chatchat/webui_pages/utils.py](libs/chatchat-server/chatchat/webui_pages/utils.py)
- [libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/client.py](libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/client.py)
- [libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/tools.py](libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/tools.py)
- [libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_knowledge_output_parsers.py](libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_knowledge_output_parsers.py)
- [libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_tools.py](libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_tools.py)
- [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py](libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py)
- [libs/chatchat-server/langchain_chatchat/agents/react/create_prompt_template.py](libs/chatchat-server/langchain_chatchat/agents/react/create_prompt_template.py)
- [libs/chatchat-server/langchain_chatchat/agents/structured_chat/platform_knowledge_bind.py](libs/chatchat-server/langchain_chatchat/agents/structured_chat/platform_knowledge_bind.py)
- [libs/chatchat-server/tests/data/knowledge_base/test_kb_for_migrate/content/readme.md](libs/chatchat-server/tests/data/knowledge_base/test_kb_for_migrate/content/readme.md)
- [libs/chatchat-server/tests/integration_tests/mcp_platform_tools/test_mcp_platform_tools.py](libs/chatchat-server/tests/integration_tests/mcp_platform_tools/test_mcp_platform_tools.py)

</details>



The MCP Integration system enables Langchain-Chatchat to connect to external Model Context Protocol (MCP) servers and dynamically load their tools for use in agent workflows. This document covers the complete architecture from database storage through client connections to agent execution.

For information about the broader agent system that MCP tools integrate into, see [Agent Types and Registry](#4.1) and [Agent Execution Engine](#4.3). For general tool framework concepts, see [Tool Framework](#4.2).

## Architecture Overview

The MCP integration follows a layered architecture:

```mermaid
graph TB
    subgraph "UI Layer"
        MCPPage["mcp_management_page<br/>Streamlit UI"]
    end
    
    subgraph "API Layer"
        MCPRoutes["mcp_router<br/>/api/v1/mcp_connections"]
    end
    
    subgraph "Repository Layer"
        Repo["mcp_connection_repository<br/>add/update/get/delete"]
    end
    
    subgraph "Database Layer"
        ConnModel["MCPConnectionModel<br/>server_name, transport, config"]
        ProfileModel["MCPProfileModel<br/>timeout, working_dir, env_vars"]
    end
    
    subgraph "Client Layer"
        Client["MultiServerMCPClient<br/>manages sessions"]
        StdioConn["StdioConnection<br/>subprocess transport"]
        SSEConn["SSEConnection<br/>HTTP/SSE transport"]
    end
    
    subgraph "Tool Layer"
        LoadTools["load_mcp_tools()<br/>discovers available tools"]
        MCPTool["MCPStructuredTool<br/>LangChain-compatible wrapper"]
    end
    
    subgraph "Agent Layer"
        AgentExec["PlatformToolsRunnable<br/>agent executor"]
        AgentRegistry["agents_registry()<br/>platform-knowledge-mode"]
    end
    
    MCPPage -->|"HTTP requests"| MCPRoutes
    MCPRoutes -->|"CRUD ops"| Repo
    Repo -->|"ORM"| ConnModel
    Repo -->|"ORM"| ProfileModel
    
    AgentExec -->|"creates"| Client
    Client -->|"manages"| StdioConn
    Client -->|"manages"| SSEConn
    Client -->|"calls"| LoadTools
    LoadTools -->|"creates"| MCPTool
    AgentRegistry -->|"configures"| AgentExec
    MCPTool -->|"registered in"| AgentRegistry
```

**Sources:**
- [chatchat/webui_pages/mcp/dialogue.py:10-563]()
- [chatchat/server/api_server/mcp_routes.py:39-617]()
- [chatchat/server/db/repository/mcp_connection_repository.py:8-414]()
- [langchain_chatchat/agent_toolkits/mcp_kit/client.py:66-256]()
- [langchain_chatchat/agents/platform_tools/base.py:114-257]()

## Database Schema

MCP connection data is persisted in two database models:

### MCPConnectionModel

Stores individual MCP server connection configurations. Each connection represents a single MCP server that can be enabled/disabled independently.

| Column | Type | Description |
|--------|------|-------------|
| `id` | String(32) | Primary key, connection UUID |
| `server_name` | String(100) | Unique server identifier |
| `transport` | String(20) | Transport type: "stdio" or "sse" |
| `args` | JSON | Command-line arguments (for stdio) |
| `env` | JSON | Environment variables |
| `cwd` | String(500) | Working directory |
| `timeout` | Integer | Connection timeout in seconds |
| `enabled` | Boolean | Whether connection is active |
| `description` | Text | User-provided description |
| `config` | JSON | Transport-specific config (command, url, etc) |
| `create_time` | DateTime | Creation timestamp |
| `update_time` | DateTime | Last update timestamp |

**Sources:**
- [chatchat/server/db/models/mcp_connection_model.py:8-61]()

### MCPProfileModel

Stores global MCP configuration settings that apply as defaults to all connections.

| Column | Type | Description |
|--------|------|-------------|
| `id` | Integer | Auto-increment primary key |
| `timeout` | Integer | Default timeout (30 seconds) |
| `working_dir` | String(500) | Default working directory |
| `env_vars` | JSON | Default environment variables |
| `create_time` | DateTime | Creation timestamp |
| `update_time` | DateTime | Last update timestamp |

**Sources:**
- [chatchat/server/db/models/mcp_connection_model.py:64-79]()

## Connection Management

### Repository Operations

The `mcp_connection_repository` module provides database CRUD operations:

**Connection Operations:**
- `add_mcp_connection()` - Create new connection with UUID generation
- `update_mcp_connection()` - Update existing connection fields
- `get_mcp_connection_by_id()` - Retrieve single connection
- `get_all_mcp_connections()` - List all connections (optionally enabled only)
- `get_enabled_mcp_connections()` - List enabled connections
- `delete_mcp_connection()` - Remove connection
- `enable_mcp_connection()` / `disable_mcp_connection()` - Toggle status
- `search_mcp_connections()` - Search by keyword, transport, or enabled state

**Profile Operations:**
- `get_mcp_profile()` - Retrieve global profile
- `create_mcp_profile()` - Initialize profile with defaults
- `update_mcp_profile()` - Modify profile settings
- `reset_mcp_profile()` - Restore default values

**Sources:**
- [chatchat/server/db/repository/mcp_connection_repository.py:8-414]()

### API Endpoints

REST API endpoints exposed via `mcp_router` at `/api/v1/mcp_connections`:

**Profile Endpoints:**
```
GET    /profile                 - Get global MCP profile
POST   /profile                 - Create/update profile
PUT    /profile                 - Update profile
POST   /profile/reset           - Reset to defaults
DELETE /profile                 - Delete profile
```

**Connection Endpoints:**
```
POST   /                        - Create connection
GET    /                        - List connections (?enabled_only=true)
GET    /{connection_id}         - Get connection details
PUT    /{connection_id}         - Update connection
DELETE /{connection_id}         - Delete connection
POST   /{connection_id}/enable  - Enable connection
POST   /{connection_id}/disable - Disable connection
POST   /search                  - Search connections
GET    /server/{server_name}    - Get by server name
GET    /enabled/list            - List enabled connections
```

**Sources:**
- [chatchat/server/api_server/mcp_routes.py:39-617]()
- [chatchat/server/api_server/api_schemas.py:179-267]()

## Client Implementation

### MultiServerMCPClient

The `MultiServerMCPClient` class manages connections to multiple MCP servers simultaneously. It uses an `AsyncExitStack` to manage session lifecycles.

```mermaid
graph TB
    subgraph "Client Initialization"
        Client["MultiServerMCPClient<br/>__init__(connections)"]
        ExitStack["AsyncExitStack<br/>manages context managers"]
        Sessions["sessions: dict[str, ClientSession]"]
    end
    
    subgraph "Connection Types"
        StdioConfig["StdioConnection<br/>command, args, env"]
        SSEConfig["SSEConnection<br/>url, headers, timeout"]
    end
    
    subgraph "Transport Layer"
        StdioClient["stdio_client()<br/>subprocess spawn"]
        SSEClient["sse_client()<br/>HTTP connection"]
    end
    
    subgraph "Session Management"
        InitSession["_initialize_session_and_load_tools()<br/>per server"]
        ClientSession["ClientSession<br/>MCP protocol handler"]
    end
    
    subgraph "Tool Discovery"
        ListTools["session.list_tools()<br/>query server capabilities"]
        ConvertTools["convert_mcp_tool_to_langchain_tool()"]
        ToolRegistry["server_name_to_tools<br/>dict[str, list[BaseTool]]"]
    end
    
    Client --> ExitStack
    Client --> Sessions
    
    StdioConfig -->|"connects via"| StdioClient
    SSEConfig -->|"connects via"| SSEClient
    
    StdioClient --> ClientSession
    SSEClient --> ClientSession
    
    ClientSession -->|"initializes"| InitSession
    InitSession -->|"queries"| ListTools
    ListTools -->|"converts"| ConvertTools
    ConvertTools -->|"stores in"| ToolRegistry
```

**Sources:**
- [langchain_chatchat/agent_toolkits/mcp_kit/client.py:66-256]()

### Connection Configuration

Two transport types are supported:

**StdioConnection** - Local subprocess communication:
```python
{
    "transport": "stdio",
    "command": "python",                    # Executable to run
    "args": ["/path/to/server.py"],        # Command arguments
    "env": {...},                          # Environment variables
    "encoding": "utf-8",                   # Text encoding
    "encoding_error_handler": "strict"     # Error handling mode
}
```

**SSEConnection** - Remote HTTP/SSE communication:
```python
{
    "transport": "sse",
    "url": "http://example.com/mcp/sse",   # SSE endpoint
    "headers": {...},                       # HTTP headers
    "timeout": 5.0,                        # HTTP timeout
    "sse_read_timeout": 300.0              # SSE read timeout
}
```

**Sources:**
- [langchain_chatchat/agent_toolkits/mcp_kit/client.py:26-64]()
- [chatchat/server/api_server/api_schemas.py:180-191]()

### Session Lifecycle

```mermaid
sequenceDiagram
    participant Agent as PlatformToolsRunnable
    participant Factory as create_mcp_client()
    participant Client as MultiServerMCPClient
    participant Stack as AsyncExitStack
    participant Transport as stdio_client/sse_client
    participant Session as ClientSession
    participant Server as MCP Server
    
    Agent->>Factory: create_mcp_client(connections)
    Factory->>Client: __init__(connections)
    Factory->>Client: __aenter__()
    
    loop For each connection
        Client->>Stack: enter_async_context()
        
        alt Stdio Transport
            Stack->>Transport: stdio_client(command, args, env)
            Transport->>Server: spawn subprocess
        else SSE Transport
            Stack->>Transport: sse_client(url, headers)
            Transport->>Server: HTTP connection
        end
        
        Transport-->>Session: create session
        Client->>Session: initialize()
        Session->>Server: MCP handshake
        Server-->>Session: capabilities
        
        Client->>Session: list_tools()
        Session->>Server: query tools
        Server-->>Session: tool definitions
        
        Client->>Client: convert to LangChain tools
        Client->>Client: store in server_name_to_tools
    end
    
    Client-->>Agent: return client instance
    
    Note over Agent,Server: Client remains active for agent execution
    
    Agent->>Client: get_tools()
    Client-->>Agent: all MCP tools
```

**Sources:**
- [langchain_chatchat/agents/platform_tools/base.py:138-157]()
- [langchain_chatchat/agent_toolkits/mcp_kit/client.py:104-256]()

## Tool Integration

### Tool Discovery and Conversion

MCP tools are discovered from connected servers and converted to LangChain-compatible tools:

```mermaid
graph TB
    subgraph "MCP Server"
        MCPTools["MCPTool<br/>name, description, inputSchema"]
    end
    
    subgraph "Tool Discovery"
        ListTools["load_mcp_tools(server_name, session)"]
        QueryServer["session.list_tools()<br/>queries server capabilities"]
    end
    
    subgraph "Schema Conversion"
        ParseSchema["schema_dict_to_model(schema)"]
        CreateModel["create_model()<br/>dynamic Pydantic model"]
        FieldValidation["Field(..., required=True)<br/>required parameter enforcement"]
    end
    
    subgraph "Tool Wrapping"
        ConvertTool["convert_mcp_tool_to_langchain_tool()"]
        AsyncWrapper["async call_tool(**arguments)"]
        MCPStruct["MCPStructuredTool<br/>server_name, name, args_schema, coroutine"]
    end
    
    subgraph "LangChain Integration"
        BaseTool["BaseTool<br/>LangChain tool interface"]
        ToolExecution["Agent executes tool<br/>via coroutine"]
    end
    
    MCPTools -->|"queried by"| QueryServer
    QueryServer -->|"returns list"| ListTools
    
    ListTools -->|"for each tool"| ParseSchema
    ParseSchema -->|"generates"| CreateModel
    CreateModel -->|"validates"| FieldValidation
    
    ListTools -->|"converts"| ConvertTool
    ConvertTool -->|"creates"| AsyncWrapper
    ConvertTool -->|"wraps in"| MCPStruct
    
    MCPStruct -.->|"implements"| BaseTool
    BaseTool -->|"executed by"| ToolExecution
    AsyncWrapper -->|"calls"| MCPTools
```

**Sources:**
- [langchain_chatchat/agent_toolkits/mcp_kit/tools.py:109-148]()
- [langchain_chatchat/agent_toolkits/mcp_kit/tools.py:29-86]()

### MCPStructuredTool Class

Extends LangChain's `StructuredTool` with MCP-specific metadata:

**Key Attributes:**
- `server_name: str` - Identifies which MCP server provides this tool
- `name: str` - Tool name from MCP definition
- `description: str` - Tool description for LLM prompting
- `args_schema: BaseModel` - Dynamically generated Pydantic model from JSON schema
- `coroutine: Callable` - Async function that calls `session.call_tool()`
- `response_format: str` - Set to `"content_and_artifact"` for structured returns

**Sources:**
- [langchain_chatchat/agent_toolkits/mcp_kit/tools.py:25-27]()
- [langchain_chatchat/agent_toolkits/mcp_kit/tools.py:134-141]()

### Schema to Model Conversion

The `schema_dict_to_model()` function converts JSON Schema to Pydantic models with strict required field validation:

```python
# For required fields
Field(..., min_length=1, required=True, description="...")

# For optional fields  
Field(None, required=False, description="...")
```

This ensures that required MCP tool parameters cannot be passed as empty or null values, preventing tool execution failures.

**Sources:**
- [langchain_chatchat/agent_toolkits/mcp_kit/tools.py:29-86]()

## Agent Integration

### Platform Knowledge Mode

MCP tools are integrated into the `platform-knowledge-mode` agent type, which uses XML-based tool invocation:

```mermaid
graph TB
    subgraph "Agent Creation"
        CreateAgent["PlatformToolsRunnable.create_agent_executor()"]
        MCPConns["mcp_connections config"]
        CreateClient["create_mcp_client(connections)"]
    end
    
    subgraph "MCP Client Setup"
        Client["MultiServerMCPClient<br/>manages sessions"]
        GetTools["client.get_tools()<br/>retrieve all MCP tools"]
        MCPToolList["list[MCPStructuredTool]"]
    end
    
    subgraph "Agent Registry"
        Registry["agents_registry(agent_type, mcp_tools)"]
        KnowledgeAgent["platform-knowledge-mode<br/>XML output format"]
        PromptTemplate["create_prompt_platform_knowledge_mode_template()"]
    end
    
    subgraph "Prompt Construction"
        RenderTools["render_knowledge_mcp_tools(mcp_tools)"]
        PromptContent["System prompt with:<br/>- Built-in tools<br/>- MCP tools by server<br/>- use_mcp_tool instruction"]
    end
    
    subgraph "Agent Execution"
        Executor["PlatformToolsAgentExecutor<br/>tools + mcp_tools"]
        OutputParser["PlatformKnowledgeOutputParserCustom<br/>parses XML tool calls"]
        MCPAction["MCPToolAction<br/>server_name, tool, tool_input"]
    end
    
    CreateAgent -->|"provides config"| MCPConns
    MCPConns -->|"initializes"| CreateClient
    CreateClient -->|"creates"| Client
    Client -->|"discovers"| GetTools
    GetTools -->|"returns"| MCPToolList
    
    CreateAgent -->|"calls"| Registry
    Registry -->|"creates"| KnowledgeAgent
    MCPToolList -->|"passed to"| Registry
    
    KnowledgeAgent -->|"generates"| PromptTemplate
    MCPToolList -->|"rendered in"| RenderTools
    RenderTools -->|"injected into"| PromptContent
    
    Registry -->|"returns"| Executor
    Executor -->|"uses"| OutputParser
    OutputParser -->|"creates"| MCPAction
    MCPAction -->|"executed by"| Executor
```

**Sources:**
- [langchain_chatchat/agents/platform_tools/base.py:176-257]()
- [chatchat/server/agents_registry/agents_registry.py:199-218]()

### MCP Tool Invocation Format

The agent uses XML tags to invoke MCP tools:

```xml
<use_mcp_tool>
  <server_name>server name here</server_name>
  <tool_name>tool name here</tool_name>
  <arguments>
  {
    "param1": "value1",
    "param2": "value2"
  }
  </arguments>
</use_mcp_tool>
```

**Sources:**
- [chatchat/settings.py:775-792]()
- [langchain_chatchat/agents/output_parsers/platform_knowledge_output_parsers.py:68-83]()

### Output Parsing

The `PlatformKnowledgeOutputParserCustom` class parses LLM responses containing XML tool invocations:

1. **Extract XML**: Parse `<use_mcp_tool>` tags from LLM output
2. **Parse Arguments**: Extract `server_name`, `tool_name`, and JSON `arguments`
3. **Create Action**: Instantiate `MCPToolAction` with parsed data
4. **Validate**: Ensure required fields are present
5. **Return**: List of actions for agent executor to process

The parser also handles regular (non-MCP) tool invocations in the same response.

**Sources:**
- [langchain_chatchat/agents/output_parsers/platform_knowledge_output_parsers.py:25-121]()

### Prompt Rendering

MCP tools are rendered into the system prompt with server grouping:

```python
def render_knowledge_mcp_tools(tools: List[MCPStructuredTool]) -> str:
    # Group tools by server_name
    grouped_tools = defaultdict(list)
    for tool in tools:
        text = f"- {tool.name}: {tool.description}\n  Input Schema:\n  {params_text}"
        grouped_tools[tool.server_name].append(text)
    
    # Generate output with server sections
    output = []
    for server_name, tool_texts in grouped_tools.items():
        section = f"## {server_name}\n### Available Tools\n" + "\n".join(tool_texts)
        output.append(section)
    
    return "\n\n".join(output)
```

This organizes tools by their source server, making it easier for the LLM to understand which tools come from which MCP server.

**Sources:**
- [langchain_chatchat/agents/structured_chat/platform_knowledge_bind.py:20-56]()

## UI Management

### MCP Management Page

The Streamlit-based `mcp_management_page` provides a graphical interface for managing MCP connections:

**Key Features:**
1. **Global Profile Settings** - Configure default timeout, working directory, and environment variables
2. **Connection List** - Display enabled and disabled connections
3. **Add Connection Form** - Create new MCP connections with stdio or SSE transport
4. **Enable/Disable Toggle** - Control which connections are active
5. **Environment Variable Editor** - Dynamic key-value pair management

**Sources:**
- [chatchat/webui_pages/mcp/dialogue.py:10-563]()

### Connection Form Structure

The add connection form adapts based on transport type:

```mermaid
graph TB
    subgraph "Form Inputs"
        Basic["Server Name<br/>Transport Type"]
        
        subgraph "Stdio Configuration"
            StdioCmd["Command *"]
            StdioArgs["Arguments (list)"]
            StdioEnc["Encoding"]
            StdioErr["Error Handler"]
        end
        
        subgraph "SSE Configuration"
            SSEURL["SSE URL *"]
            SSEHeaders["Headers (JSON)"]
            SSEEnc["Encoding"]
            SSEErr["Error Handler"]
        end
        
        Common["Timeout<br/>Working Directory<br/>Description<br/>Enabled"]
    end
    
    subgraph "Form Processing"
        Validate["Validate required fields"]
        BuildPayload["Build connection payload"]
        APICall["POST /api/v1/mcp_connections/"]
    end
    
    subgraph "Backend Storage"
        AddRepo["add_mcp_connection()"]
        DBModel["MCPConnectionModel"]
    end
    
    Basic -->|"stdio"| StdioCmd
    Basic -->|"sse"| SSEURL
    
    StdioCmd --> Common
    SSEURL --> Common
    
    Common -->|"submit"| Validate
    Validate -->|"success"| BuildPayload
    BuildPayload -->|"HTTP POST"| APICall
    APICall -->|"calls"| AddRepo
    AddRepo -->|"creates"| DBModel
```

**Sources:**
- [chatchat/webui_pages/mcp/dialogue.py:565-856]()

### Session State Management

The UI uses Streamlit session state to cache data and minimize API calls:

**State Variables:**
- `mcp_profile_loaded: bool` - Whether profile has been loaded
- `mcp_connections_loaded: bool` - Whether connections have been loaded
- `mcp_connections: list` - Cached connection list
- `mcp_profile: dict` - Cached profile data
- `env_vars_list: list[dict]` - Environment variable key-value pairs
- `connection_args: list[str]` - Command arguments being edited
- `show_add_conn: bool` - Whether add connection form is visible

This caching reduces redundant API calls and improves UI responsiveness.

**Sources:**
- [chatchat/webui_pages/mcp/dialogue.py:18-29]()
- [chatchat/webui_pages/mcp/dialogue.py:243-273]()
- [chatchat/webui_pages/mcp/dialogue.py:422-432]()

### Enable/Disable Workflow

```mermaid
sequenceDiagram
    participant User
    participant UI as mcp_management_page
    participant API as /api/v1/mcp_connections
    participant Repo as mcp_connection_repository
    participant DB as Database
    
    User->>UI: Click "启用/禁用" button
    UI->>API: POST /{connection_id}/enable or /disable
    API->>Repo: enable_mcp_connection(connection_id)
    Repo->>DB: UPDATE mcp_connection SET enabled=true
    DB-->>Repo: success
    Repo-->>API: True
    API-->>UI: MCPConnectionStatusResponse(success=True)
    UI->>UI: Invalidate cache (mcp_connections_loaded=False)
    UI->>UI: st.rerun()
    UI->>API: GET /api/v1/mcp_connections/
    API->>Repo: get_all_mcp_connections()
    Repo->>DB: SELECT * FROM mcp_connection
    DB-->>Repo: connection list
    Repo-->>API: list[dict]
    API-->>UI: MCPConnectionListResponse
    UI->>User: Display updated connection list
```

**Sources:**
- [chatchat/webui_pages/mcp/dialogue.py:479-516]()
- [chatchat/server/api_server/mcp_routes.py:428-503]()
- [chatchat/server/db/repository/mcp_connection_repository.py:224-249]()

## Testing

Integration tests validate MCP tool execution:

### Test Structure

```python
@pytest.mark.asyncio
async def test_mcp_stdio_tools(logging_conf):
    # Create agent with MCP connection
    agent_executor = PlatformToolsRunnable.create_agent_executor(
        agent_type="platform-knowledge-mode",
        llm=llm,
        mcp_connections={
            "math": {
                "command": "python",
                "args": ["/path/to/math_server.py"],
                "transport": "stdio"
            }
        },
    )
    
    # Execute query using MCP tools
    chat_iterator = agent_executor.invoke(chat_input="计算下 2 乘以 5")
    
    # Process streaming events
    async for item in chat_iterator:
        if isinstance(item, PlatformToolsAction):
            # Tool invocation event
        elif isinstance(item, PlatformToolsActionToolEnd):
            # Tool result event
        elif isinstance(item, PlatformToolsFinish):
            # Final answer event
```

**Test Coverage:**
- Single MCP server (stdio transport)
- Multiple MCP servers (stdio + SSE)
- Mixed MCP and built-in tools
- Streaming event handling
- Tool result processing

**Sources:**
- [tests/integration_tests/mcp_platform_tools/test_mcp_platform_tools.py:23-164]()

## Configuration Example

Complete configuration for an MCP connection stored in the database:

```json
{
  "id": "abc123def456",
  "server_name": "playwright",
  "transport": "stdio",
  "args": ["@playwright/mcp@latest"],
  "env": {
    "PATH": "/usr/local/bin:/usr/bin:/bin",
    "PYTHONPATH": "/app"
  },
  "cwd": "/tmp",
  "timeout": 30,
  "enabled": true,
  "description": "Browser automation via Playwright MCP server",
  "config": {
    "command": "npx",
    "encoding": "utf-8",
    "encoding_error_handler": "strict"
  },
  "create_time": "2024-01-15T10:30:00",
  "update_time": "2024-01-15T10:30:00"
}
```

This configuration will spawn `npx @playwright/mcp@latest` as a subprocess and communicate via stdio, making browser automation tools available to the agent.

**Sources:**
- [chatchat/server/db/models/mcp_connection_model.py:8-61]()
- [tests/integration_tests/mcp_platform_tools/test_mcp_platform_tools.py:90-97]()

---

# Page: Knowledge Base System

# Knowledge Base System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [docs/contributing/README.md](docs/contributing/README.md)
- [docs/contributing/README_dev.md](docs/contributing/README_dev.md)
- [docs/contributing/code.md](docs/contributing/code.md)
- [docs/install/README_xinference.md](docs/install/README_xinference.md)
- [docs/install/README_xinference_en.md](docs/install/README_xinference_en.md)
- [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py](libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py)
- [libs/chatchat-server/chatchat/server/knowledge_base/utils.py](libs/chatchat-server/chatchat/server/knowledge_base/utils.py)

</details>



## Purpose and Scope

The Knowledge Base System manages the complete lifecycle of knowledge bases in Langchain-Chatchat, from document ingestion and vectorization to retrieval and search. This page provides an overview of the KB architecture, core components, and data flows. For specific topics, see:
- [Knowledge Base Architecture](#5.1) - Service abstraction, storage layer, and metadata management
- [Vector Store Backends](#5.2) - FAISS, Milvus, Elasticsearch, and PostgreSQL implementations
- [Document Processing Pipeline](#5.3) - File upload, loading, chunking, and embedding
- [File-Based Chat](#5.4) - Temporary knowledge bases and ephemeral RAG

## System Overview

The Knowledge Base System implements the document ingestion and retrieval components of the RAG (Retrieval-Augmented Generation) pipeline. It handles multiple knowledge bases simultaneously, each containing documents that are processed, chunked, embedded, and stored in vector databases for semantic search. The system supports both persistent knowledge bases (stored in `KB_ROOT_PATH`) and temporary knowledge bases for one-off file-based queries.

**Key Responsibilities:**
- **Document Management**: Upload, store, and track documents in knowledge bases
- **Text Processing**: Load various file formats, split into chunks, enhance metadata
- **Vectorization**: Embed text chunks using configured embedding models
- **Vector Storage**: Store embeddings in pluggable vector database backends
- **Retrieval**: Perform similarity search with configurable scoring thresholds
- **Metadata Tracking**: Maintain database records of files, chunks, and embeddings

Sources: [README.md:48-57](), [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:1-30]()

## System Architecture

```mermaid
graph TB
    subgraph "API Layer"
        KBAPI["KB API Routes<br/>/knowledge_base/*<br/>create, list, delete, upload"]
    end
    
    subgraph "Service Factory Layer"
        KBServiceFactory["get_kb_service()<br/>Factory function"]
        SupportedVSType["SupportedVSType enum<br/>FAISS, MILVUS, ES, PG, etc."]
    end
    
    subgraph "KB Service Implementations"
        FaissKB["FaissKBService"]
        MilvusKB["MilvusKBService"]
        ESKB["ESKBService"]
        PGKB["PGKBService"]
    end
    
    subgraph "Core Utilities"
        KnowledgeFile["KnowledgeFile class<br/>file2docs(), docs2texts()"]
        PathUtils["Path utilities<br/>get_kb_path()<br/>get_doc_path()<br/>get_vs_path()"]
        LoaderDict["LOADER_DICT<br/>File extension → Loader mapping"]
        TextSplitter["make_text_splitter()<br/>Chunk size, overlap config"]
    end
    
    subgraph "Storage Layer"
        FileSystem["File System<br/>KB_ROOT_PATH/<br/>  kb_name/<br/>    content/<br/>    vector_store/"]
        VectorDB["Vector Databases<br/>Embeddings + metadata"]
        MetadataDB["Metadata DB<br/>knowledge_base_model<br/>knowledge_file_model<br/>file_doc_model"]
    end
    
    subgraph "Document Processing"
        DocLoaders["Document Loaders<br/>RapidOCRPDFLoader<br/>UnstructuredMarkdownLoader<br/>JSONLoader, CSVLoader, etc."]
        TitleEnhance["zh_title_enhance()<br/>Chinese title enhancement"]
    end
    
    KBAPI --> KBServiceFactory
    KBServiceFactory --> SupportedVSType
    SupportedVSType --> FaissKB
    SupportedVSType --> MilvusKB
    SupportedVSType --> ESKB
    SupportedVSType --> PGKB
    
    FaissKB --> KnowledgeFile
    MilvusKB --> KnowledgeFile
    ESKB --> KnowledgeFile
    PGKB --> KnowledgeFile
    
    KnowledgeFile --> PathUtils
    KnowledgeFile --> LoaderDict
    KnowledgeFile --> TextSplitter
    
    LoaderDict --> DocLoaders
    TextSplitter --> TitleEnhance
    
    FaissKB --> FileSystem
    FaissKB --> VectorDB
    FaissKB --> MetadataDB
    
    MilvusKB --> VectorDB
    MilvusKB --> MetadataDB
    
    PathUtils --> FileSystem
```

**Architecture Diagram: Knowledge Base System Components**

The system uses a factory pattern where `get_kb_service()` routes to the appropriate KB service implementation based on `vs_type` (vector store type). Each implementation extends the abstract `KBService` base class and implements operations like `do_create_kb()`, `do_add_doc()`, `do_search()`, etc.

Sources: [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:26-95](), [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:19-76]()

## Core Components

### KB Service Abstraction

The `KBService` base class defines the interface for all vector store implementations:

| Method | Purpose |
|--------|---------|
| `do_create_kb()` | Initialize knowledge base structure |
| `do_drop_kb()` | Delete knowledge base and all data |
| `do_init()` | Load vector store connection |
| `do_add_doc()` | Add document chunks to vector store |
| `do_delete_doc()` | Remove document from vector store |
| `do_search()` | Perform similarity search |
| `do_clear_vs()` | Clear all vectors while keeping structure |

Each vector store backend (FAISS, Milvus, Elasticsearch, PostgreSQL) implements these methods according to its specific API and capabilities.

Sources: [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:19-123]()

### Storage Organization

Knowledge bases are organized in a hierarchical directory structure:

```
KB_ROOT_PATH/
├── kb_name_1/
│   ├── content/              # Original uploaded documents
│   │   ├── file1.pdf
│   │   ├── file2.md
│   │   └── subfolder/
│   │       └── file3.docx
│   └── vector_store/         # Vector database files
│       ├── bge-large-zh-v1.5/   # Per embedding model
│       │   └── index.faiss
│       └── text-embedding-3-small/
│           └── index.faiss
└── kb_name_2/
    ├── content/
    └── vector_store/
```

**Path Management Functions:**
- `get_kb_path(kb_name)` → `KB_ROOT_PATH/kb_name`
- `get_doc_path(kb_name)` → `KB_ROOT_PATH/kb_name/content`
- `get_vs_path(kb_name, vector_name)` → `KB_ROOT_PATH/kb_name/vector_store/vector_name`
- `get_file_path(kb_name, doc_name)` → Full path with security validation

The system supports symlinks in the content directory, which are automatically resolved when listing files.

Sources: [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:33-94]()

### Document Loaders

The `LOADER_DICT` maps file extensions to appropriate document loader classes:

| Loader Class | Supported Extensions | Use Case |
|--------------|---------------------|----------|
| `RapidOCRPDFLoader` | `.pdf` | PDF with OCR capability |
| `RapidOCRDocLoader` | `.docx` | Word documents with OCR |
| `UnstructuredMarkdownLoader` | `.md` | Markdown files |
| `JSONLoader` | `.json` | JSON documents |
| `CSVLoader` | `.csv` | CSV files with encoding detection |
| `UnstructuredEmailLoader` | `.eml`, `.msg` | Email messages |
| `NotebookLoader` | `.ipynb` | Jupyter notebooks |

The system includes custom loaders in `chatchat.server.file_rag.document_loaders` for enhanced functionality (e.g., RapidOCR integration), falling back to Langchain community loaders when unavailable.

**Automatic Encoding Detection**: For `CSVLoader`, the system uses `chardet` to detect file encoding when not explicitly specified, preventing encoding errors during loading.

Sources: [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:97-217]()

### KnowledgeFile Class

The `KnowledgeFile` class encapsulates a single document in a knowledge base:

```python
# Core workflow
kb_file = KnowledgeFile(filename="document.pdf", knowledge_base_name="my_kb")
docs = kb_file.file2docs()           # Load document → List[Document]
chunks = kb_file.docs2texts(docs)     # Split → List[Document] with chunks
```

**Key Methods:**
- `file2docs(refresh=False)` - Loads raw document using appropriate loader
- `docs2texts(docs, zh_title_enhance, chunk_size, chunk_overlap)` - Splits documents into chunks
- `file2text()` - Combined load and split operation
- `file_exist()`, `get_mtime()`, `get_size()` - File metadata operations

**Text Splitting**: The system uses `make_text_splitter()` to create splitters based on configuration in `kb_settings.yaml`. Supported splitters include:
- `RecursiveCharacterTextSplitter` (default)
- `MarkdownHeaderTextSplitter` - Preserves markdown structure
- `SpacyTextSplitter` - Uses spaCy for language-aware splitting
- Tokenizer-based splitters (from tiktoken or HuggingFace)

**Chinese Title Enhancement**: When `ZH_TITLE_ENHANCE=True`, the system uses `zh_title_enhance()` to extract and prepend Chinese section titles to chunks, improving retrieval accuracy for Chinese documents.

Sources: [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:312-410]()

## Document Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant API as "KB API<br/>/knowledge_base/upload_docs"
    participant Service as "KBService<br/>(FAISS/Milvus/etc)"
    participant KBFile as "KnowledgeFile"
    participant Loader as "Document Loader"
    participant Splitter as "Text Splitter"
    participant Enhance as "zh_title_enhance"
    participant Embed as "Embedding Model"
    participant VS as "Vector Store"
    participant DB as "Metadata DB"
    
    User->>API: Upload files to KB
    API->>Service: add_doc(kb_name, file)
    Service->>KBFile: Create KnowledgeFile instance
    
    Service->>KBFile: file2docs()
    KBFile->>Loader: get_loader(ext)
    Loader->>KBFile: List[Document]
    
    KBFile->>Splitter: make_text_splitter(chunk_size, overlap)
    Splitter->>KBFile: TextSplitter instance
    KBFile->>Splitter: split_documents(docs)
    Splitter->>KBFile: List[Document] chunks
    
    alt ZH_TITLE_ENHANCE enabled
        KBFile->>Enhance: zh_title_enhance(chunks)
        Enhance->>KBFile: Enhanced chunks
    end
    
    Service->>Embed: embed_documents(chunks)
    Embed->>Service: embeddings
    
    Service->>VS: add_documents(chunks, embeddings)
    VS->>Service: doc_ids
    
    Service->>DB: Insert file_doc_model records
    DB->>Service: Success
    
    Service->>API: {doc_count, doc_ids}
    API->>User: Upload complete
```

**Document Processing Sequence Diagram**

The processing pipeline transforms uploaded files through multiple stages:
1. **Loading**: File extension mapped to loader via `LOADER_DICT`
2. **Parsing**: Loader extracts text content and metadata
3. **Splitting**: Text divided into chunks with overlap
4. **Enhancement**: Optional title extraction for Chinese documents
5. **Embedding**: Chunks vectorized using configured embedding model
6. **Storage**: Vectors stored in vector database, metadata in SQL database

Sources: [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:334-400](), [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:412-460]()

## Batch Processing

The `files2docs_in_thread()` function enables parallel document processing:

```python
files = [
    ("file1.pdf", "kb_name"),
    ("file2.md", "kb_name"),
    {"filename": "file3.docx", "kb_name": "kb_name", "custom_param": value}
]

for success, (kb_name, filename, result) in files2docs_in_thread(files):
    if success:
        docs = result  # List[Document]
    else:
        error = result  # Error message
```

This generator function uses `run_in_thread_pool()` to process multiple files concurrently, yielding results as they complete. It supports flexible input formats (tuples or dicts) and propagates exceptions as error messages.

Sources: [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:423-460]()

## Retrieval and Search

### Search Flow

```mermaid
graph LR
    Query["User Query"] --> Service["KBService.search_docs()"]
    Service --> DoSearch["do_search(query, top_k, score_threshold)"]
    DoSearch --> EmbedQuery["Embed query"]
    EmbedQuery --> VSSearch["Vector similarity search"]
    VSSearch --> ScoreFilter["Filter by score_threshold"]
    ScoreFilter --> GetMetadata["Retrieve metadata from DB"]
    GetMetadata --> Format["format_reference()"]
    Format --> Response["List of source documents<br/>with URLs and content"]
```

**Search Process Diagram**

The search process:
1. Query text embedded using the same model as documents
2. Vector store performs similarity search (cosine/L2 distance)
3. Results filtered by `score_threshold` (configurable in `kb_settings.yaml`)
4. Metadata enriched from SQL database
5. Results formatted with download URLs via `format_reference()`

**Configuration Parameters:**
- `DEFAULT_VS_TYPE` - Which vector store to use (faiss, milvus, es, pg)
- `CHUNK_SIZE` - Size of text chunks (default: 250)
- `OVERLAP_SIZE` - Overlap between chunks (default: 50)
- `VECTOR_SEARCH_TOP_K` - Number of results to return (default: 3)
- `SCORE_THRESHOLD` - Minimum similarity score (default: 1.0)

Sources: [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:78-89](), [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:462-487]()

## CLI Operations

The `chatchat kb` command provides knowledge base management:

| Command | Description |
|---------|-------------|
| `chatchat kb --recreate-vs` | Recreate all knowledge bases from files |
| `chatchat kb -r` | Alias for --recreate-vs |
| `chatchat kb --help` | Show additional options |

**Example initialization workflow:**
```bash
# Initialize with default embedding model
chatchat kb -r

# Use specific embedding model
chatchat kb -r --embed-model=text-embedding-3-small
```

The initialization process:
1. Scans `KB_ROOT_PATH` for knowledge base directories
2. Lists all files in each `content/` directory
3. Processes files using configured `TEXT_SPLITTER_NAME` and `CHUNK_SIZE`
4. Embeds chunks using specified or default embedding model
5. Stores vectors in configured `DEFAULT_VS_TYPE`
6. Updates metadata database with file and chunk records

Sources: [README.md:229-257](), [docs/contributing/README_dev.md:79-88]()

## Configuration

Knowledge base behavior is controlled by `kb_settings.yaml`:

```yaml
DEFAULT_VS_TYPE: faiss                    # Vector store backend
CHUNK_SIZE: 250                           # Text chunk size
OVERLAP_SIZE: 50                          # Chunk overlap
ZH_TITLE_ENHANCE: true                    # Enable Chinese title extraction
TEXT_SPLITTER_NAME: ChineseRecursiveTextSplitter

# Vector store specific configurations
kbs_config:
  milvus:
    host: 127.0.0.1
    port: 19530
    user: ""
    password: ""
  milvus_kwargs:
    index_params:
      metric_type: "L2"
      index_type: "HNSW"
    search_params:
      metric_type: "L2"
      params: {ef: 10}
```

The settings system uses hot-reload: changes to `kb_settings.yaml` are detected and applied automatically without restarting the server.

Sources: [README.md:213-228]()

## Integration with Chat System

The Knowledge Base System integrates with the Chat System (see [Chat and RAG System](#6)) through the `search_local_knowledgebase` tool:

**Tool Registration:**
```python
@regist_tool()
def search_local_knowledgebase(
    query: str,
    knowledge_base_name: str,
    top_k: int = 3,
    score_threshold: float = 1.0
) -> str:
    # Retrieves relevant chunks from specified KB
    # Returns formatted context for LLM prompt
```

When an agent decides to use the knowledge base tool:
1. Agent calls tool with query and KB name
2. Tool performs similarity search via `KBService.search_docs()`
3. Results formatted and returned as observation
4. Agent includes context in next LLM prompt

This enables the RAG pattern where retrieved knowledge augments the LLM's generation capabilities.

Sources: [README.md:88-96]()

## Temporary Knowledge Bases

For ephemeral file-based chat without persistence, the system provides `memo_faiss_pool` - a dictionary of temporary FAISS vector stores. See [File-Based Chat](#5.4) for details on the `upload_temp_docs` and `file_chat` endpoints that enable one-off document queries without creating persistent knowledge bases.

Sources: High-level diagram "Diagram 4: Knowledge Base System Architecture"

---

# Page: Knowledge Base Architecture

# Knowledge Base Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/contributing/README.md](docs/contributing/README.md)
- [docs/contributing/README_dev.md](docs/contributing/README_dev.md)
- [docs/contributing/code.md](docs/contributing/code.md)
- [docs/install/README_xinference.md](docs/install/README_xinference.md)
- [docs/install/README_xinference_en.md](docs/install/README_xinference_en.md)
- [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py](libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py)
- [libs/chatchat-server/chatchat/server/knowledge_base/utils.py](libs/chatchat-server/chatchat/server/knowledge_base/utils.py)

</details>



This document describes the architecture of the Knowledge Base (KB) system in Langchain-Chatchat, including the service abstraction layer, storage components, metadata management, and knowledge base lifecycle. For details on vector store implementations and their configuration, see [Vector Store Backends](#5.2). For information about document processing and indexing, see [Document Processing Pipeline](#5.3). For temporary knowledge bases used in file-based chat, see [File-Based Chat](#5.4).

## Overview

The Knowledge Base system provides a unified abstraction layer for managing multiple vector store backends while maintaining consistent APIs for document storage, retrieval, and search. The architecture separates concerns between the service layer (business logic), storage layer (persistence), and API layer (external interface).

The core design principle is **pluggability**: different vector store backends can be swapped without changing the API contract or client code. This is achieved through the `KBService` base class and a factory pattern that routes requests to the appropriate implementation.

## KB Service Abstraction Layer

The KB service layer provides a uniform interface for all knowledge base operations, regardless of the underlying vector store technology.

### Class Hierarchy

```mermaid
classDiagram
    class KBService {
        <<abstract>>
        +kb_name: str
        +embed_model: str
        +vs_type() str
        +do_create_kb()
        +do_init()
        +do_drop_kb()
        +do_search(query, top_k, score_threshold)
        +do_add_doc(docs)
        +do_delete_doc(kb_file)
        +do_clear_vs()
        +get_doc_by_ids(ids)
        +del_doc_by_ids(ids)
    }
    
    class FaissKBService {
        +faiss: FAISS
        +vs_type() "faiss"
        +do_create_kb()
        +do_init()
        +_load_faiss()
    }
    
    class MilvusKBService {
        +milvus: Milvus
        +vs_type() "milvus"
        +get_collection(milvus_name)
        +do_create_kb()
        +do_init()
        +_load_milvus()
    }
    
    class ESKBService {
        +es_client_python: ElasticsearchStore
        +vs_type() "es"
        +do_create_kb()
        +do_init()
    }
    
    class PGKBService {
        +pg: PGVector
        +vs_type() "pg"
        +do_create_kb()
        +do_init()
    }
    
    class KBServiceFactory {
        <<factory>>
        +get_kb_service(kb_name, vs_type, embed_model)
        +get_service_by_name(kb_name)
    }
    
    KBService <|-- FaissKBService
    KBService <|-- MilvusKBService
    KBService <|-- ESKBService
    KBService <|-- PGKBService
    KBServiceFactory ..> KBService : creates
```

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/base.py](), [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:19-123]()

### Abstract Methods

All KB service implementations must implement these abstract methods defined in `KBService`:

| Method | Purpose | Returns |
|--------|---------|---------|
| `vs_type()` | Identify the vector store type | `str` (e.g., "faiss", "milvus") |
| `do_create_kb()` | Create underlying KB structure | `None` |
| `do_init()` | Initialize/load the vector store | `None` |
| `do_drop_kb()` | Delete the entire knowledge base | `None` |
| `do_search(query, top_k, score_threshold)` | Perform similarity search | `List[Document]` |
| `do_add_doc(docs, **kwargs)` | Add documents to vector store | `List[Dict]` |
| `do_delete_doc(kb_file, **kwargs)` | Delete documents by file | `None` |
| `do_clear_vs()` | Clear all vectors from KB | `None` |
| `get_doc_by_ids(ids)` | Retrieve documents by IDs | `List[Document]` |
| `del_doc_by_ids(ids)` | Delete documents by IDs | `bool` |

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/base.py]()

### Example Implementation: MilvusKBService

The Milvus implementation demonstrates the service pattern:

```python
class MilvusKBService(KBService):
    milvus: Milvus
    
    def vs_type(self) -> str:
        return SupportedVSType.MILVUS
    
    def _load_milvus(self):
        self.milvus = Milvus(
            embedding_function=get_Embeddings(self.embed_model),
            collection_name=self.kb_name,
            connection_args=Settings.kb_settings.kbs_config.get("milvus"),
            index_params=Settings.kb_settings.kbs_config.get("milvus_kwargs")["index_params"],
            search_params=Settings.kb_settings.kbs_config.get("milvus_kwargs")["search_params"],
            auto_id=True,
        )
```

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:19-68]()

## Storage Architecture

The Knowledge Base system uses a three-tier storage architecture to manage different aspects of knowledge base data.

### Storage Layers Diagram

```mermaid
graph TB
    subgraph "API Layer"
        KBAPI["KB API Endpoints<br/>/knowledge_base/create_kb<br/>/knowledge_base/upload_docs<br/>/knowledge_base/delete_kb"]
    end
    
    subgraph "Service Layer"
        KBServiceFactory["KBServiceFactory<br/>get_kb_service()"]
        KBService["KBService Instance<br/>kb_name, embed_model, vs_type"]
    end
    
    subgraph "Storage Layer - Three Tier"
        VectorDB["Vector Database<br/>Embeddings + Chunk Text<br/>FAISS/Milvus/ES/PG"]
        FileSystem["File System Storage<br/>KB_ROOT_PATH/kb_name/content/<br/>Original documents"]
        MetadataDB["Metadata Database<br/>knowledge_base_model<br/>knowledge_file_model<br/>file_doc_model"]
    end
    
    subgraph "Helper Functions"
        GetKBPath["get_kb_path(kb_name)<br/>KB_ROOT_PATH/kb_name"]
        GetDocPath["get_doc_path(kb_name)<br/>KB_ROOT_PATH/kb_name/content"]
        GetVSPath["get_vs_path(kb_name, vector_name)<br/>KB_ROOT_PATH/kb_name/vector_store/vector_name"]
        GetFilePath["get_file_path(kb_name, doc_name)<br/>Validates and returns file path"]
    end
    
    KBAPI --> KBServiceFactory
    KBServiceFactory --> KBService
    KBService --> VectorDB
    KBService --> FileSystem
    KBService --> MetadataDB
    
    KBService -.uses.-> GetKBPath
    KBService -.uses.-> GetDocPath
    KBService -.uses.-> GetVSPath
    KBService -.uses.-> GetFilePath
    
    GetKBPath -.returns.-> FileSystem
    GetDocPath -.returns.-> FileSystem
    GetVSPath -.returns.-> FileSystem
```

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:33-50]()

### 1. Vector Database Storage

Stores document embeddings and associated text chunks for similarity search. Each vector store implementation manages this differently:

- **FAISS**: Local index files in `{KB_ROOT_PATH}/{kb_name}/vector_store/{vector_name}/`
- **Milvus**: Remote distributed collection with name `{kb_name}`
- **Elasticsearch**: Index with name derived from `{kb_name}`
- **PostgreSQL**: Table with pgvector extension

The vector database is accessed through the `KBService.do_search()` method, which returns documents ordered by similarity score.

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:60-89]()

### 2. File System Storage

Original document files are stored in a hierarchical directory structure:

```
{KB_ROOT_PATH}/
├── {knowledge_base_name_1}/
│   ├── content/              # Original files
│   │   ├── document1.pdf
│   │   ├── subfolder/
│   │   │   └── document2.docx
│   └── vector_store/         # Vector store data
│       └── {vector_name}/
│           └── index files
├── {knowledge_base_name_2}/
│   └── ...
```

The file system paths are managed by utility functions:

- `get_kb_path(knowledge_base_name)` → `{KB_ROOT_PATH}/{knowledge_base_name}`
- `get_doc_path(knowledge_base_name)` → `{KB_ROOT_PATH}/{knowledge_base_name}/content`
- `get_vs_path(knowledge_base_name, vector_name)` → `{KB_ROOT_PATH}/{knowledge_base_name}/vector_store/{vector_name}`
- `get_file_path(knowledge_base_name, doc_name)` → Validated full file path with security checks

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:33-50]()

### 3. Metadata Database Storage

Relational database tables track knowledge base metadata, files, and document chunks:

| Table | Purpose | Key Fields |
|-------|---------|------------|
| `knowledge_base_model` | KB registry | `kb_name`, `vs_type`, `embed_model`, `create_time` |
| `knowledge_file_model` | File tracking | `kb_name`, `file_name`, `file_version`, `document_loader_name`, `text_splitter_name` |
| `file_doc_model` | Chunk tracking | `kb_name`, `file_name`, `doc_id`, `metadata` |

This metadata enables:
- Tracking which files belong to which knowledge bases
- Storing document processing parameters for reproducibility
- Managing incremental updates and version control
- Mapping vector store IDs to source files

**Sources:** [libs/chatchat-server/chatchat/server/db/models/knowledge_base_model.py](), [libs/chatchat-server/chatchat/server/db/models/knowledge_file_model.py]()

## Directory Structure and File Organization

### File Listing and Validation

The system provides utilities for enumerating and validating knowledge base files:

```mermaid
graph LR
    ListKBs["list_kbs_from_folder()<br/>Returns: List[str]"]
    ListFiles["list_files_from_folder(kb_name)<br/>Returns: List[str]"]
    ValidateKB["validate_kb_name(kb_id)<br/>Returns: bool"]
    GetFilePath["get_file_path(kb_name, doc_name)<br/>Returns: str | None"]
    
    ListKBs -.scans.-> KBRoot["KB_ROOT_PATH"]
    ListFiles -.scans.-> ContentDir["content/ directory"]
    ValidateKB -.checks.-> PathTraversal["Prevents ../ attacks"]
    GetFilePath -.validates.-> SecureAccess["Ensures file within KB"]
    
    KBRoot -->|directories| ListKBs
    ContentDir -->|files recursively| ListFiles
    ListFiles -->|skips| TempFiles["temp, tmp, ., ~$ prefixed"]
    ListFiles -->|follows| Symlinks["symbolic links"]
```

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:26-94]()

The `list_files_from_folder()` function at [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:60-94]() recursively scans the `content/` directory with these features:

- Skips temporary files (prefixed with `temp`, `tmp`, `.`, or `~$`)
- Follows symbolic links to other directories
- Returns POSIX-style relative paths for cross-platform compatibility
- Uses `os.scandir()` for efficient directory traversal

### Security Validation

Path validation prevents directory traversal attacks:

```python
def validate_kb_name(knowledge_base_id: str) -> bool:
    if "../" in knowledge_base_id:
        return False
    return True

def get_file_path(knowledge_base_name: str, doc_name: str):
    doc_path = Path(get_doc_path(knowledge_base_name)).resolve()
    file_path = (doc_path / doc_name).resolve()
    if str(file_path).startswith(str(doc_path)):
        return str(file_path)
```

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:26-50]()

## Knowledge Base Lifecycle

The KB lifecycle consists of distinct phases, each managed by specific methods in the `KBService` class.

### Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> NonExistent
    NonExistent --> Creating: do_create_kb()
    Creating --> Uninitialized: Success
    Creating --> NonExistent: Failure
    
    Uninitialized --> Initialized: do_init()
    Initialized --> Active: Load successful
    
    Active --> Active: do_add_doc()
    Active --> Active: do_delete_doc()
    Active --> Active: do_search()
    Active --> Cleared: do_clear_vs()
    
    Cleared --> Active: do_add_doc()
    
    Active --> Dropped: do_drop_kb()
    Cleared --> Dropped: do_drop_kb()
    Dropped --> [*]
```

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/base.py]()

### Lifecycle Operations

#### 1. Creation (`do_create_kb()`)

Creates the knowledge base structure:
- Initializes directory structure in file system
- Creates vector store collection/index (if applicable)
- Registers KB in metadata database

**Example (Milvus):**
```python
def do_create_kb(self):
    pass  # Milvus creates collection automatically on first insert
```

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:54-55]()

#### 2. Initialization (`do_init()`)

Loads or connects to an existing knowledge base:
- Establishes connection to vector store
- Loads index into memory (for local stores like FAISS)
- Validates KB exists in metadata database

**Example (Milvus):**
```python
def do_init(self):
    self._load_milvus()

def _load_milvus(self):
    self.milvus = Milvus(
        embedding_function=get_Embeddings(self.embed_model),
        collection_name=self.kb_name,
        connection_args=Settings.kb_settings.kbs_config.get("milvus"),
        # ... additional configuration
    )
```

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:60-72]()

#### 3. Document Operations

- **Add Documents (`do_add_doc(docs)`)**: Embeds and indexes new documents
- **Delete Documents (`do_delete_doc(kb_file)`)**: Removes documents by file reference
- **Delete by IDs (`del_doc_by_ids(ids)`)**: Removes specific document chunks
- **Retrieve by IDs (`get_doc_by_ids(ids)`)**: Fetches documents for display

**Example (Milvus add):**
```python
def do_add_doc(self, docs: List[Document], **kwargs) -> List[Dict]:
    for doc in docs:
        for k, v in doc.metadata.items():
            doc.metadata[k] = str(v)
        for field in self.milvus.fields:
            doc.metadata.setdefault(field, "")
        doc.metadata.pop(self.milvus._text_field, None)
        doc.metadata.pop(self.milvus._vector_field, None)
    
    ids = self.milvus.add_documents(docs)
    doc_infos = [{"id": id, "metadata": doc.metadata} for id, doc in zip(ids, docs)]
    return doc_infos
```

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:91-102]()

#### 4. Search (`do_search()`)

Performs similarity search with optional score threshold:
- Embeds the query using the KB's embedding model
- Searches vector store for similar documents
- Filters results by score threshold
- Returns top-k documents

**Example (Milvus):**
```python
def do_search(self, query: str, top_k: int, score_threshold: float):
    self._load_milvus()
    retriever = get_Retriever("milvusvectorstore").from_vectorstore(
        self.milvus,
        top_k=top_k,
        score_threshold=score_threshold,
    )
    docs = retriever.get_relevant_documents(query)
    return docs
```

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:78-89]()

#### 5. Clearing and Deletion

- **Clear (`do_clear_vs()`)**: Removes all vectors but keeps KB structure
- **Drop (`do_drop_kb()`)**: Completely deletes the knowledge base

**Example (Milvus):**
```python
def do_clear_vs(self):
    if self.milvus.col:
        self.do_drop_kb()
        self.do_init()

def do_drop_kb(self):
    if self.milvus.col:
        self.milvus.col.release()
        self.milvus.col.drop()
```

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:73-122]()

## KB Service Factory and Routing

The factory pattern enables dynamic instantiation of the correct KB service implementation based on the vector store type.

### Factory Method Flow

```mermaid
sequenceDiagram
    participant Client
    participant Factory as KBServiceFactory
    participant Settings
    participant Service as KBService Implementation
    participant VectorStore as Vector Store
    
    Client->>Factory: get_kb_service(kb_name, vs_type, embed_model)
    Factory->>Settings: Get kb_settings.DEFAULT_VS_TYPE
    
    alt vs_type provided
        Factory->>Factory: Use specified vs_type
    else vs_type not provided
        Factory->>Settings: Use DEFAULT_VS_TYPE
    end
    
    Factory->>Factory: Match vs_type to implementation class
    
    alt FAISS
        Factory->>Service: Create FaissKBService instance
    else MILVUS
        Factory->>Service: Create MilvusKBService instance
    else ELASTICSEARCH
        Factory->>Service: Create ESKBService instance
    else PGVECTOR
        Factory->>Service: Create PGKBService instance
    end
    
    Service->>Service: do_init()
    Service->>VectorStore: Load/connect to vector store
    VectorStore-->>Service: Connection established
    Service-->>Factory: Initialized service instance
    Factory-->>Client: KBService instance
```

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/base.py]()

### Service Type Enumeration

The system defines supported vector store types in `SupportedVSType`:

| Type | Identifier | Implementation Class |
|------|------------|---------------------|
| FAISS | `"faiss"` | `FaissKBService` |
| Milvus | `"milvus"` | `MilvusKBService` |
| Elasticsearch | `"es"` | `ESKBService` |
| PostgreSQL | `"pg"` | `PGKBService` |
| Zilliz | `"zilliz"` | `MilvusKBService` (same as Milvus) |
| ChromaDB | `"chromadb"` | `ChromaKBService` |

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/base.py]()

## Document Processing Integration

The KB service integrates with the document processing pipeline through the `KnowledgeFile` class.

### KnowledgeFile Class

The `KnowledgeFile` class at [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:312-410]() provides a unified interface for document processing:

```mermaid
graph TB
    KnowledgeFile["KnowledgeFile<br/>filename, kb_name, loader_kwargs"]
    
    subgraph "Document Loading"
        LoaderDict["LOADER_DICT<br/>Maps extensions to loaders"]
        GetLoader["get_loader(loader_name, file_path)<br/>Returns DocumentLoader instance"]
        File2Docs["file2docs()<br/>Returns: List[Document]"]
    end
    
    subgraph "Text Splitting"
        TextSplitter["make_text_splitter(splitter_name)<br/>chunk_size, chunk_overlap"]
        Docs2Texts["docs2texts(docs)<br/>Returns: List[Document]"]
        ZhTitleEnhance["zh_title_enhance(docs)<br/>Chinese title enhancement"]
    end
    
    subgraph "Complete Pipeline"
        File2Text["file2text()<br/>Returns: List[Document]"]
    end
    
    KnowledgeFile --> LoaderDict
    LoaderDict --> GetLoader
    GetLoader --> File2Docs
    
    File2Docs --> TextSplitter
    TextSplitter --> Docs2Texts
    Docs2Texts --> ZhTitleEnhance
    
    File2Docs --> File2Text
    Docs2Texts --> File2Text
    ZhTitleEnhance --> File2Text
```

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:312-410]()

### Supported Document Formats

The `LOADER_DICT` at [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:97-140]() maps file extensions to document loaders:

| Loader | Extensions |
|--------|------------|
| `RapidOCRPDFLoader` | `.pdf` |
| `RapidOCRDocLoader` | `.docx` |
| `RapidOCRPPTLoader` | `.ppt`, `.pptx` |
| `RapidOCRLoader` | `.png`, `.jpg`, `.jpeg`, `.bmp` |
| `UnstructuredMarkdownLoader` | `.md` |
| `JSONLoader` | `.json` |
| `JSONLinesLoader` | `.jsonl` |
| `CSVLoader` | `.csv` |
| `UnstructuredExcelLoader` | `.xlsx`, `.xls`, `.xlsd` |
| `UnstructuredFileLoader` | `.eml`, `.msg`, `.rst`, `.rtf`, `.txt`, `.xml`, `.epub`, `.odt`, `.tsv` |

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:97-140]()

### Batch Processing

The `files2docs_in_thread()` function at [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:423-459]() enables parallel document processing:

- Accepts list of `KnowledgeFile` instances or file tuples
- Uses thread pool for concurrent document loading
- Yields results as generator for streaming progress
- Returns `(status, (kb_name, filename, docs_or_error))` tuples

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:423-459]()

## Reference Formatting

The system provides utilities to format search results for display:

### format_reference Function

The `format_reference()` function at [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:462-486]() converts raw search results into formatted markdown references:

```python
def format_reference(kb_name: str, docs: List[Dict], api_base_url: str="") -> List[Dict]:
    '''
    将知识库检索结果格式化为参考文档的格式
    '''
    source_documents = []
    for inum, doc in enumerate(docs):
        filename = doc.get("metadata", {}).get("source")
        parameters = urlencode({
            "knowledge_base_name": kb_name,
            "file_name": filename,
        })
        url = f"{api_base_url}/knowledge_base/download_doc?{parameters}"
        page_content = doc.get("page_content")
        ref = f"""出处 [{inum + 1}] [{filename}]({url}) \n\n{page_content}\n\n"""
        source_documents.append(ref)
    return source_documents
```

This creates clickable references with:
- Sequential numbering
- Source filename
- Download URL for original document
- Excerpt of relevant content

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:462-486]()

## Configuration and Settings

Knowledge base behavior is controlled through `kb_settings.yaml`:

| Setting | Purpose | Default |
|---------|---------|---------|
| `DEFAULT_VS_TYPE` | Default vector store backend | `"faiss"` |
| `KB_ROOT_PATH` | Root directory for all KBs | `"{CHATCHAT_ROOT}/data/knowledge_base"` |
| `CHUNK_SIZE` | Text chunk size in tokens | `250` |
| `OVERLAP_SIZE` | Chunk overlap size | `50` |
| `ZH_TITLE_ENHANCE` | Enable Chinese title enhancement | `True` |
| `TEXT_SPLITTER_NAME` | Default text splitter | `"ChineseRecursiveTextSplitter"` |
| `kbs_config` | Vector store connection configs | Various per backend |

**Sources:** [libs/chatchat-server/chatchat/configs/kb_settings.yaml]()

## Summary

The Knowledge Base Architecture provides:

1. **Unified Service Interface**: Abstract base class enables consistent APIs across vector store implementations
2. **Three-Tier Storage**: Separates vector data, original files, and metadata for optimal performance and flexibility
3. **Secure File Management**: Path validation and structured directories prevent security vulnerabilities
4. **Pluggable Backends**: Factory pattern enables easy addition of new vector store implementations
5. **Complete Lifecycle Management**: Well-defined state machine from creation through deletion
6. **Batch Processing Support**: Thread-based parallel document processing for performance
7. **Configuration-Driven**: YAML-based settings enable deployment customization without code changes

The architecture is designed for **scalability** (supporting distributed vector stores like Milvus), **maintainability** (clear separation of concerns), and **extensibility** (easy addition of new backends or document formats).

---

# Page: Vector Store Backends

# Vector Store Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py](libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py)

</details>



This page details the vector store backend implementations supported by Langchain-Chatchat for knowledge base storage and retrieval. The system provides a pluggable architecture that supports multiple vector database technologies, each with different performance characteristics and deployment requirements.

For information about the overall knowledge base service architecture and the KB service abstraction layer, see [Knowledge Base Architecture](#5.1). For details on how documents are processed before being stored in these vector stores, see [Document Processing Pipeline](#5.3).

---

## Overview

Langchain-Chatchat supports four vector store backends out of the box:

| Vector Store | Type | Best For | Deployment Complexity |
|--------------|------|----------|----------------------|
| **FAISS** | Local file-based | Single-machine deployments, fast prototyping | Low |
| **Milvus** | Distributed database | Production deployments, horizontal scaling | High |
| **Elasticsearch** | Search engine | Existing ES infrastructure, hybrid search | Medium |
| **PostgreSQL (pgvector)** | Relational database | Unified storage, transactional consistency | Medium |

The default vector store is **FAISS**, configured in `kb_settings.yaml` via the `DEFAULT_VS_TYPE` setting [README.md:227]().

Sources: [README.md:45-46](), [README.md:225-227]()

---

## Service Abstraction Architecture

All vector store implementations inherit from a common `KBService` base class, providing a consistent interface regardless of the underlying backend. The system uses a factory pattern to instantiate the appropriate service based on configuration.

### Class Hierarchy Diagram

```mermaid
classDiagram
    class KBService {
        <<abstract>>
        +kb_name: str
        +embed_model: str
        +vs_type() str*
        +do_init()*
        +do_create_kb()*
        +do_drop_kb()*
        +do_search(query, top_k, score_threshold)*
        +do_add_doc(docs)*
        +do_delete_doc(kb_file)*
        +do_clear_vs()*
        +get_doc_by_ids(ids)*
    }
    
    class FaissKBService {
        +faiss: FAISS
        +vs_type() "faiss"
        +_load_faiss()
        +do_search()
        +do_add_doc()
    }
    
    class MilvusKBService {
        +milvus: Milvus
        +vs_type() "milvus"
        +_load_milvus()
        +get_collection()
        +do_search()
        +do_add_doc()
    }
    
    class ESKBService {
        +es: ElasticsearchStore
        +vs_type() "es"
        +_load_es()
        +do_search()
        +do_add_doc()
    }
    
    class PGKBService {
        +pg: PGVector
        +vs_type() "pg"
        +_load_pg()
        +do_search()
        +do_add_doc()
    }
    
    class KBServiceFactory {
        <<factory>>
        +get_kb_service(kb_name, vs_type) KBService
        +list_kbs_from_folder()
    }
    
    KBService <|-- FaissKBService
    KBService <|-- MilvusKBService
    KBService <|-- ESKBService
    KBService <|-- PGKBService
    
    KBServiceFactory ..> KBService : creates
```

Sources: [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:19-123]()

### Service Lifecycle

Each KB service implementation follows a standard lifecycle:

1. **Initialization** (`do_init`): Load vector store connection and configure embedding model
2. **Document Operations**: Add, delete, or retrieve documents via abstract methods
3. **Search**: Perform similarity search with configurable `top_k` and `score_threshold`
4. **Cleanup** (`do_drop_kb`, `do_clear_vs`): Remove collections or clear data

Sources: [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:70-123]()

---

## Vector Store Implementations

### FAISS (Facebook AI Similarity Search)

**Type**: Local file-based vector index

**Characteristics**:
- Stores embeddings in local files on disk
- Fast in-memory similarity search using optimized index structures
- No external service dependencies
- Single-machine deployment only
- Suitable for small to medium knowledge bases (up to millions of vectors)

**Storage Location**: Configured via `KB_ROOT_PATH` in `basic_settings.yaml`, vector indices stored under `{KB_ROOT_PATH}/{kb_name}/vector_store/` [README.md:216-217]()

**Configuration**: Enabled by setting `DEFAULT_VS_TYPE: faiss` in `kb_settings.yaml` [README.md:227]()

**Use Cases**:
- Development and testing environments
- Single-server deployments
- Offline/air-gapped environments
- Knowledge bases with < 10 million vectors

Sources: [README.md:213-227]()

---

### Milvus

**Type**: Distributed vector database

**Implementation Class**: `MilvusKBService` [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:19]()

**Characteristics**:
- Distributed architecture supporting horizontal scaling
- GPU acceleration support for index building and search
- Advanced indexing algorithms (IVF, HNSW, DiskANN)
- High availability and disaster recovery
- Suitable for large-scale production deployments

**Key Methods**:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `_load_milvus()` | Initialize Milvus connection | [milvus_kb_service.py:60-68]() |
| `get_collection()` | Access Milvus collection object | [milvus_kb_service.py:22-26]() |
| `do_add_doc()` | Add documents with metadata handling | [milvus_kb_service.py:91-102]() |
| `do_search()` | Similarity search with retriever | [milvus_kb_service.py:78-89]() |
| `do_delete_doc()` | Delete by file ID list | [milvus_kb_service.py:104-109]() |

**Configuration Structure**:

The Milvus backend is configured through `kb_settings.yaml` under the `kbs_config.milvus` section. Connection parameters are passed to the Milvus constructor [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:61-68]():

```yaml
kbs_config:
  milvus:
    host: "localhost"
    port: 19530
    user: ""
    password: ""
  
  milvus_kwargs:
    index_params:
      metric_type: "L2"
      index_type: "IVF_FLAT"
      params: {"nlist": 1024}
    
    search_params:
      metric_type: "L2"
      params: {"nprobe": 10}
```

**Metadata Handling**: The implementation ensures all metadata fields are strings and populates default values for missing fields [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:92-98]():

```python
for doc in docs:
    for k, v in doc.metadata.items():
        doc.metadata[k] = str(v)
    for field in self.milvus.fields:
        doc.metadata.setdefault(field, "")
```

**Document Deletion**: Supports deletion by primary key expression [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:105-109]():

```python
id_list = list_file_num_docs_id_by_kb_name_and_file_name(
    kb_file.kb_name, kb_file.filename
)
if self.milvus.col:
    self.milvus.col.delete(expr=f"pk in {id_list}")
```

**Use Cases**:
- Production deployments with millions to billions of vectors
- Multi-tenant knowledge base systems
- Applications requiring high availability
- Scenarios with GPU resources available

Sources: [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:19-137]()

---

### Search Operation Flow

The following diagram illustrates how a search query flows through different vector store backends:

```mermaid
sequenceDiagram
    participant User as "User/Agent"
    participant KBService as "KBService<br/>(factory)"
    participant VSImpl as "Vector Store Impl<br/>(Faiss/Milvus/ES/PG)"
    participant Embedder as "Embedding Model<br/>(get_Embeddings)"
    participant Retriever as "Retriever<br/>(get_Retriever)"
    participant VectorDB as "Vector Database<br/>(Storage Layer)"
    
    User->>KBService: search_docs(query, top_k)
    KBService->>VSImpl: do_search(query, top_k, score_threshold)
    
    VSImpl->>VSImpl: _load_[backend]()
    VSImpl->>Embedder: get_Embeddings(embed_model)
    Embedder-->>VSImpl: embedding_function
    
    VSImpl->>Retriever: get_Retriever(backend_type)
    Retriever->>Retriever: from_vectorstore(vs, top_k, score_threshold)
    Retriever-->>VSImpl: retriever
    
    VSImpl->>Retriever: get_relevant_documents(query)
    Retriever->>Embedder: embed_query(query)
    Embedder-->>Retriever: query_embedding
    
    Retriever->>VectorDB: similarity_search_with_score(embedding, top_k)
    VectorDB-->>Retriever: [(doc, score), ...]
    
    Retriever->>Retriever: score_threshold_process(docs, score_threshold)
    Retriever-->>VSImpl: filtered_docs
    
    VSImpl-->>KBService: List[Document]
    KBService-->>User: search_results
```

**Key Components**:

- **`get_Embeddings()`**: Factory function returning embedding model instance [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:62]()
- **`get_Retriever()`**: Factory function creating retriever with backend-specific configuration [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:83]()
- **`score_threshold_process()`**: Filters results by similarity score threshold [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:14]()

Sources: [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:78-89](), [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:9-10]()

---

### Elasticsearch

**Type**: Search engine with vector search capabilities

**Characteristics**:
- Built on top of Elasticsearch/OpenSearch
- Supports hybrid search (combining vector similarity and BM25)
- Leverages existing Elasticsearch infrastructure
- Rich query DSL for filtering and aggregation
- Horizontal scaling via sharding

**Configuration**: Configured in `kb_settings.yaml` under `kbs_config.es` section with connection details (host, port, credentials)

**Use Cases**:
- Organizations with existing Elasticsearch deployments
- Applications requiring hybrid (semantic + keyword) search
- Scenarios needing complex filtering alongside vector search
- Analytics and aggregation over knowledge base metadata

---

### PostgreSQL (pgvector)

**Type**: Relational database with vector extension

**Characteristics**:
- Uses PostgreSQL's `pgvector` extension for vector storage
- Unified storage for vectors and relational metadata
- ACID compliance and transactional consistency
- Familiar SQL interface for queries and management
- Suitable for moderate-scale deployments

**Configuration**: Configured in `kb_settings.yaml` under `kbs_config.pg` section, typically using `SQLALCHEMY_DATABASE_URI` connection string [README.md:222-223]()

**Use Cases**:
- Organizations standardized on PostgreSQL
- Applications requiring transactional consistency
- Knowledge bases with < 1 million vectors
- Development environments requiring ease of setup

Sources: [README.md:219-223]()

---

## Configuration Reference

### kb_settings.yaml Structure

```yaml
# Default vector store type
DEFAULT_VS_TYPE: faiss  # Options: faiss, milvus, es, pg

# Chunking configuration (applies to all vector stores)
CHUNK_SIZE: 750
OVERLAP_SIZE: 150
SCORE_THRESHOLD: 1.0

# Vector store specific configurations
kbs_config:
  faiss: {}  # No additional config needed
  
  milvus:
    host: "127.0.0.1"
    port: 19530
    user: ""
    password: ""
    secure: false
  
  milvus_kwargs:
    index_params:
      metric_type: "L2"  # or "IP" for inner product
      index_type: "IVF_FLAT"  # or "HNSW", "IVF_SQ8", etc.
      params: {"nlist": 1024}
    search_params:
      metric_type: "L2"
      params: {"nprobe": 10}
  
  es:
    host: "127.0.0.1"
    port: 9200
    user: ""
    password: ""
    index_name: "chatchat_kb"
  
  pg:
    connection_uri: "postgresql://user:pass@localhost:5432/chatchat"
```

### Switching Vector Store Backends

To change the vector store backend for a knowledge base:

1. Modify `DEFAULT_VS_TYPE` in `kb_settings.yaml`
2. Configure backend-specific settings in `kbs_config`
3. Reinitialize knowledge base: `chatchat kb -r` [README.md:235]()
4. The system will automatically use the new backend for subsequent operations

**Note**: Existing knowledge bases must be reindexed when switching backends, as vector data is not automatically migrated.

Sources: [README.md:225-227](), [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:64-66]()

---

## Backend Comparison Table

| Feature | FAISS | Milvus | Elasticsearch | PostgreSQL |
|---------|-------|--------|---------------|------------|
| **Deployment** | Embedded | Standalone service | Standalone service | Extension-based |
| **Scalability** | Single machine | Distributed | Distributed | Single machine (with replication) |
| **Max Vectors** | ~10M | Billions | Hundreds of millions | ~1M recommended |
| **Memory Usage** | High (in-memory index) | Configurable | Medium | Medium |
| **Search Latency** | Very low (<10ms) | Low (<50ms) | Medium (50-200ms) | Medium (50-200ms) |
| **GPU Support** | Yes (with faiss-gpu) | Yes | No | No |
| **Index Types** | Multiple (Flat, IVF, HNSW) | Multiple (IVF, HNSW, DiskANN) | HNSW | IVFFlat, HNSW |
| **Hybrid Search** | No | No | Yes (native BM25) | Yes (via queries) |
| **Metadata Filtering** | Limited | Advanced | Advanced (query DSL) | Advanced (SQL) |
| **Persistence** | File-based | Database | Database | Database |
| **Backup/Restore** | File copy | Native tools | Snapshot API | pg_dump/restore |
| **Operational Complexity** | Very low | High | Medium | Low |
| **Resource Requirements** | Low | High | Medium | Low |

---

## Document Addition Flow

```mermaid
graph TB
    subgraph "API Layer"
        UploadAPI["upload_docs API<br/>(kb_routes.py)"]
    end
    
    subgraph "KB Service Layer"
        KBFactory["KBService Factory<br/>get_kb_service(vs_type)"]
        DoAddDoc["do_add_doc(docs)<br/>(implementation-specific)"]
    end
    
    subgraph "Document Processing"
        PrepDocs["Prepare Documents<br/>- Add metadata<br/>- Validate fields"]
        PrepMeta["Metadata Processing<br/>- Convert to strings<br/>- Set defaults"]
    end
    
    subgraph "Vector Store Backends"
        FAISSAdd["FaissKBService<br/>faiss.add_documents()"]
        MilvusAdd["MilvusKBService<br/>milvus.add_documents()"]
        ESAdd["ESKBService<br/>es.add_documents()"]
        PGAdd["PGKBService<br/>pg.add_documents()"]
    end
    
    subgraph "Storage Layer"
        VectorDB[("Vector Database<br/>(embeddings + metadata)")]
        MetaDB[("Metadata DB<br/>(file tracking)")]
    end
    
    UploadAPI --> KBFactory
    KBFactory --> DoAddDoc
    DoAddDoc --> PrepDocs
    PrepDocs --> PrepMeta
    
    PrepMeta --> FAISSAdd
    PrepMeta --> MilvusAdd
    PrepMeta --> ESAdd
    PrepMeta --> PGAdd
    
    FAISSAdd --> VectorDB
    MilvusAdd --> VectorDB
    ESAdd --> VectorDB
    PGAdd --> VectorDB
    
    DoAddDoc --> MetaDB
```

**Metadata Handling Details**:

For Milvus specifically, the implementation performs special metadata processing [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:92-98]():

1. Convert all metadata values to strings (Milvus requirement)
2. Add default empty values for missing schema fields
3. Remove internal fields (`_text_field`, `_vector_field`)

Sources: [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:91-102]()

---

## Storage Layout

### FAISS Storage Structure

```
CHATCHAT_ROOT/data/knowledge_base/
└── {kb_name}/
    ├── vector_store/
    │   └── {embed_model}/        # e.g., bge-large-zh-v1.5
    │       ├── index.faiss       # Vector index
    │       └── index.pkl         # Metadata
    └── content/
        └── {files}               # Original documents
```

### Milvus Collection Structure

Milvus organizes data into collections (analogous to tables):

- **Collection Name**: Same as `kb_name` [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:63]()
- **Primary Key**: Auto-generated integer ID (`auto_id=True`) [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:67]()
- **Schema**: Dynamic based on document metadata fields
- **Vector Field**: Embeddings from configured embedding model
- **Text Field**: Original document content

**Index Configuration**: Specified in `milvus_kwargs.index_params` [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:65]()

Sources: [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:61-68]()

---

## Advanced Topics

### Custom Retriever Integration

The system uses a retriever factory pattern (`get_Retriever()`) that creates backend-specific retriever instances [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:83-88]():

```python
retriever = get_Retriever("milvusvectorstore").from_vectorstore(
    self.milvus,
    top_k=top_k,
    score_threshold=score_threshold,
)
docs = retriever.get_relevant_documents(query)
```

This abstraction allows for backend-specific optimizations while maintaining a consistent interface.

Sources: [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:10](), [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:83-88]()

---

### Adding Custom Vector Store Backends

To add a new vector store backend:

1. **Create Service Class**: Inherit from `KBService` base class
2. **Implement Required Methods**:
   - `vs_type()`: Return unique type identifier
   - `do_init()`: Initialize connection to vector store
   - `do_create_kb()`: Create collection/index
   - `do_search()`: Implement similarity search
   - `do_add_doc()`: Add documents with embeddings
   - `do_delete_doc()`: Remove documents by file
   - `do_drop_kb()`: Delete collection/index
   - `get_doc_by_ids()`: Retrieve documents by ID list

3. **Register in Factory**: Add to KB service factory mapping
4. **Add Configuration**: Define settings schema in `kb_settings.yaml`
5. **Update Enum**: Add to `SupportedVSType` enum [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:13]()

Example skeleton:

```python
class CustomKBService(KBService):
    custom_vs: CustomVectorStore
    
    def vs_type(self) -> str:
        return "custom"
    
    def do_init(self):
        self.custom_vs = CustomVectorStore(
            embedding_function=get_Embeddings(self.embed_model),
            connection_args=Settings.kb_settings.kbs_config.get("custom")
        )
    
    # ... implement other required methods
```

Sources: [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:11-16](), [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:19-123]()

---

## Troubleshooting

### Common Issues

**Issue**: "Collection not found" error in Milvus
- **Cause**: Collection hasn't been created or was dropped
- **Solution**: Call `do_create_kb()` or reinitialize with `chatchat kb -r`

**Issue**: High memory usage with FAISS
- **Cause**: FAISS loads entire index into memory
- **Solution**: Use Milvus or ES for large knowledge bases, or enable FAISS disk-backed indices

**Issue**: Slow search performance
- **Cause**: Suboptimal index configuration or large `top_k`
- **Solution**: Tune index parameters (e.g., `nprobe` for IVF, `ef_search` for HNSW), reduce `top_k`

**Issue**: Connection timeout to vector store
- **Cause**: Service not running or network issues
- **Solution**: Verify backend service is running and accessible via configured host/port

Sources: [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:78-123]()

---

## Related Pages

- [Knowledge Base Architecture](#5.1) - Overall KB service design and abstraction
- [Document Processing Pipeline](#5.3) - How documents are chunked and embedded before storage
- [File-Based Chat](#5.4) - Temporary knowledge bases using in-memory vector stores
- [Configuration System](#3.2) - Details on `kb_settings.yaml` structure and hot-reload

---

# Page: Document Processing Pipeline

# Document Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/contributing/README.md](docs/contributing/README.md)
- [docs/contributing/README_dev.md](docs/contributing/README_dev.md)
- [docs/contributing/code.md](docs/contributing/code.md)
- [docs/install/README_xinference.md](docs/install/README_xinference.md)
- [docs/install/README_xinference_en.md](docs/install/README_xinference_en.md)
- [libs/chatchat-server/chatchat/server/api_server/server_routes.py](libs/chatchat-server/chatchat/server/api_server/server_routes.py)
- [libs/chatchat-server/chatchat/server/chat/completion.py](libs/chatchat-server/chatchat/server/chat/completion.py)
- [libs/chatchat-server/chatchat/server/chat/file_chat.py](libs/chatchat-server/chatchat/server/chat/file_chat.py)
- [libs/chatchat-server/chatchat/server/knowledge_base/utils.py](libs/chatchat-server/chatchat/server/knowledge_base/utils.py)
- [libs/chatchat-server/chatchat/startup.py](libs/chatchat-server/chatchat/startup.py)
- [libs/chatchat-server/tests/api/test_server_state_api.py](libs/chatchat-server/tests/api/test_server_state_api.py)

</details>



## Purpose and Scope

This document explains the document processing pipeline in Langchain-Chatchat, which transforms uploaded files into searchable vector embeddings stored in knowledge bases. The pipeline consists of five main stages: file upload, document loading, text splitting, title enhancement, and embedding/indexing.

For information about knowledge base architecture and management, see [Knowledge Base Architecture](#5.1). For details on vector store backends where processed documents are stored, see [Vector Store Backends](#5.2). For temporary file-based chat without persistence, see [File-Based Chat](#5.4).

## Pipeline Overview

The document processing pipeline transforms raw files into searchable knowledge base chunks through a series of transformations:

```mermaid
graph LR
    A["File Upload"] --> B["Document Loading"]
    B --> C["Text Splitting"]
    C --> D["Title Enhancement"]
    D --> E["Embedding Generation"]
    E --> F["Vector Store Indexing"]
    
    B -.->|"get_loader()"| B1["LOADER_DICT"]
    C -.->|"make_text_splitter()"| C1["TextSplitter"]
    D -.->|"zh_title_enhance()"| D1["func_zh_title_enhance"]
    E -.->|"get_Embeddings()"| E1["Embedding Model"]
    F -.->|"add_documents()"| F1["Vector Database"]
```

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:312-410](), [libs/chatchat-server/chatchat/server/chat/file_chat.py:76-111]()

## File Upload and Validation

### Upload Process

Files can be uploaded either for persistent knowledge bases or temporary chat sessions. The upload process performs validation, saves files to disk, and prepares them for processing.

```mermaid
sequenceDiagram
    participant User
    participant API as "upload_temp_docs()"
    participant Parser as "_parse_files_in_thread()"
    participant KF as "KnowledgeFile"
    participant FS as "File System"
    
    User->>API: Upload files
    API->>Parser: Process files in parallel
    
    loop For each file
        Parser->>FS: Write file to disk
        FS-->>Parser: file_path
        Parser->>KF: Create KnowledgeFile object
        KF->>KF: file2text()
        KF-->>Parser: Document chunks
    end
    
    Parser-->>API: All documents
    API-->>User: Upload result + failed_files
```

**Sources:** [libs/chatchat-server/chatchat/server/chat/file_chat.py:34-74](), [libs/chatchat-server/chatchat/server/chat/file_chat.py:76-111]()

### File Path Management

Files are stored in a structured directory hierarchy:

| Path Type | Function | Example |
|-----------|----------|---------|
| KB Root | `get_kb_path(kb_name)` | `KB_ROOT_PATH/samples` |
| Document Path | `get_doc_path(kb_name)` | `KB_ROOT_PATH/samples/content` |
| Vector Store Path | `get_vs_path(kb_name, vector_name)` | `KB_ROOT_PATH/samples/vector_store/faiss` |
| File Path | `get_file_path(kb_name, doc_name)` | `KB_ROOT_PATH/samples/content/test.pdf` |

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:33-50]()

### Path Validation

The system validates paths to prevent directory traversal attacks:

```python
# From utils.py
def validate_kb_name(knowledge_base_id: str) -> bool:
    # Check for path traversal
    if "../" in knowledge_base_id:
        return False
    return True

def get_file_path(knowledge_base_name: str, doc_name: str):
    doc_path = Path(get_doc_path(knowledge_base_name)).resolve()
    file_path = (doc_path / doc_name).resolve()
    # Ensure resolved path is within doc_path
    if str(file_path).startswith(str(doc_path)):
        return str(file_path)
```

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:26-50]()

## Document Loading

### Supported File Formats

The system supports 20+ file formats through the `LOADER_DICT` mapping, which associates file extensions with their appropriate document loaders:

```mermaid
graph TB
    subgraph "Document Loaders"
        PDF["RapidOCRPDFLoader<br/>.pdf"]
        DOC["RapidOCRDocLoader<br/>.docx"]
        PPT["RapidOCRPPTLoader<br/>.ppt, .pptx"]
        IMG["RapidOCRLoader<br/>.png, .jpg, .jpeg"]
        CSV["CSVLoader<br/>.csv"]
        JSON["JSONLoader<br/>.json"]
        JSONL["JSONLinesLoader<br/>.jsonl"]
        MD["TextLoader<br/>.md"]
        HTML["UnstructuredHTMLLoader<br/>.html, .htm"]
        XLS["UnstructuredExcelLoader<br/>.xlsx, .xls"]
        TXT["UnstructuredFileLoader<br/>.txt, .xml, .epub, etc"]
    end
    
    subgraph "Custom Loaders"
        RAPID["chatchat.server.file_rag.document_loaders"]
    end
    
    subgraph "LangChain Loaders"
        LC["langchain_community.document_loaders"]
    end
    
    PDF --> RAPID
    DOC --> RAPID
    PPT --> RAPID
    IMG --> RAPID
    
    CSV --> LC
    JSON --> LC
    MD --> LC
    HTML --> LC
    XLS --> LC
```

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:97-140]()

### Loader Dictionary

The complete mapping of file extensions to loaders:

| Loader Class | File Extensions | Source |
|--------------|-----------------|--------|
| `RapidOCRPDFLoader` | `.pdf` | Custom (chatchat) |
| `RapidOCRDocLoader` | `.docx` | Custom (chatchat) |
| `RapidOCRPPTLoader` | `.ppt`, `.pptx` | Custom (chatchat) |
| `RapidOCRLoader` | `.png`, `.jpg`, `.jpeg`, `.bmp` | Custom (chatchat) |
| `CSVLoader` | `.csv` | LangChain |
| `JSONLoader` | `.json` | LangChain |
| `JSONLinesLoader` | `.jsonl` | Custom (patched) |
| `TextLoader` | `.md` | LangChain |
| `UnstructuredHTMLLoader` | `.html`, `.htm` | LangChain |
| `UnstructuredExcelLoader` | `.xlsx`, `.xls`, `.xlsd` | LangChain |
| `UnstructuredFileLoader` | `.eml`, `.msg`, `.rst`, `.rtf`, `.txt`, `.xml`, `.epub`, `.odt`, `.tsv` | LangChain (fallback) |

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:97-140]()

### Loader Selection and Instantiation

The `get_loader()` function dynamically instantiates the appropriate loader based on file extension:

```mermaid
flowchart TD
    Start["get_loader(loader_name, file_path)"] --> Custom{"Is Custom Loader?"}
    Custom -->|Yes| ImportCustom["Import from<br/>chatchat.server.file_rag.document_loaders"]
    Custom -->|No| ImportLC["Import from<br/>langchain_community.document_loaders"]
    
    ImportCustom --> GetClass["Get DocumentLoader class"]
    ImportLC --> GetClass
    
    GetClass --> Special{"Special Config?"}
    Special -->|CSVLoader| DetectEncode["Auto-detect encoding<br/>using chardet"]
    Special -->|JSONLoader| SetJQ["Set jq_schema='.'"]
    Special -->|UnstructuredFileLoader| SetAuto["Set autodetect_encoding=True"]
    Special -->|None| Instantiate["Instantiate loader"]
    
    DetectEncode --> Instantiate
    SetJQ --> Instantiate
    SetAuto --> Instantiate
    
    Instantiate --> Return["Return loader instance"]
```

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:169-217]()

### KnowledgeFile Class

The `KnowledgeFile` class encapsulates a file and its processing pipeline:

```python
# Core attributes
class KnowledgeFile:
    kb_name: str              # Knowledge base name
    filename: str             # File name (POSIX format)
    ext: str                  # File extension
    filepath: str             # Full file path on disk
    loader_kwargs: Dict       # Loader-specific parameters
    document_loader_name: str # Loader class name
    text_splitter_name: str   # Splitter name from settings
    
    docs: List[Document]           # Raw documents from loader
    splited_docs: List[Document]   # Chunked documents
```

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:312-332]()

### Document Loading Methods

```mermaid
graph LR
    KB["KnowledgeFile"] --> M1["file2docs()"]
    KB --> M2["docs2texts()"]
    KB --> M3["file2text()"]
    
    M1 --> L["get_loader()"]
    L --> Load["loader.load()"]
    Load --> D1["self.docs"]
    
    M2 --> Split["text_splitter.split_documents()"]
    Split --> Enhance["zh_title_enhance()"]
    Enhance --> D2["self.splited_docs"]
    
    M3 --> M1
    M3 --> M2
```

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:334-400]()

## Text Splitting

Text splitting divides large documents into smaller chunks that fit within the context window of embedding models and LLMs.

### Text Splitter Configuration

Text splitters are configured in `kb_settings.yaml` and instantiated via `make_text_splitter()`:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `CHUNK_SIZE` | 250 | Maximum characters per chunk |
| `OVERLAP_SIZE` | 50 | Overlapping characters between chunks |
| `TEXT_SPLITTER_NAME` | "SpacyTextSplitter" | Splitter implementation to use |

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:220-309](), [libs/chatchat-server/chatchat/server/chat/file_chat.py:79-81]()

### Splitter Types and Sources

```mermaid
graph TB
    subgraph "Splitter Selection"
        MTS["make_text_splitter(splitter_name, chunk_size, chunk_overlap)"]
    end
    
    subgraph "Source: Custom (chatchat)"
        Custom["chatchat.server.file_rag.text_splitter"]
    end
    
    subgraph "Source: LangChain"
        LC["langchain.text_splitter"]
    end
    
    subgraph "Source: Tiktoken"
        TK["TextSplitter.from_tiktoken_encoder()"]
    end
    
    subgraph "Source: HuggingFace"
        HF["TextSplitter.from_huggingface_tokenizer()"]
    end
    
    MTS --> Check{"Check Source"}
    Check -->|"source='custom'"| Custom
    Check -->|"source='langchain'"| LC
    Check -->|"source='tiktoken'"| TK
    Check -->|"source='huggingface'"| HF
    
    Custom --> Instance["TextSplitter instance"]
    LC --> Instance
    TK --> Instance
    HF --> Instance
    
    Instance --> Cache["@lru_cache"]
```

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:220-309]()

### Splitter Implementation Details

The `make_text_splitter()` function handles multiple splitter configurations:

```python
# Pseudocode from utils.py
@lru_cache()
def make_text_splitter(splitter_name, chunk_size, chunk_overlap):
    # Special case: Markdown header splitter
    if splitter_name == "MarkdownHeaderTextSplitter":
        headers_to_split_on = Settings.kb_settings.text_splitter_dict[splitter_name]["headers_to_split_on"]
        return MarkdownHeaderTextSplitter(headers_to_split_on, strip_headers=False)
    
    # Try custom splitter first
    try:
        module = importlib.import_module("chatchat.server.file_rag.text_splitter")
        TextSplitter = getattr(module, splitter_name)
    except:
        # Fall back to LangChain splitter
        module = importlib.import_module("langchain.text_splitter")
        TextSplitter = getattr(module, splitter_name)
    
    # Load from tiktoken
    if source == "tiktoken":
        return TextSplitter.from_tiktoken_encoder(
            encoding_name=tokenizer_name,
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )
    
    # Load from HuggingFace
    if source == "huggingface":
        tokenizer = AutoTokenizer.from_pretrained(tokenizer_name)
        return TextSplitter.from_huggingface_tokenizer(
            tokenizer=tokenizer,
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )
    
    # Default: character-based splitting
    return TextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
```

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:220-309]()

### Document Splitting Process

```mermaid
sequenceDiagram
    participant KB as "KnowledgeFile"
    participant D2T as "docs2texts()"
    participant MTS as "make_text_splitter()"
    participant TS as "TextSplitter"
    participant Enhance as "func_zh_title_enhance()"
    
    KB->>D2T: Call with docs
    D2T->>MTS: Get splitter instance
    MTS-->>D2T: TextSplitter (cached)
    
    alt CSV files
        D2T->>D2T: Skip splitting
    else Other formats
        D2T->>TS: split_documents(docs)
        TS-->>D2T: Chunked documents
    end
    
    alt zh_title_enhance=True
        D2T->>Enhance: Enhance Chinese titles
        Enhance-->>D2T: Enhanced docs
    end
    
    D2T->>KB: Store in self.splited_docs
    D2T-->>KB: Return splited_docs
```

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:349-380]()

## Title Enhancement

The `zh_title_enhance` feature improves retrieval quality for Chinese documents by adding contextual headers to each chunk.

### Chinese Title Enhancement

```mermaid
graph LR
    Input["Document Chunks"] --> Check{"zh_title_enhance?"}
    Check -->|False| Output["Original Chunks"]
    Check -->|True| Func["func_zh_title_enhance()"]
    Func --> Process["Add hierarchical<br/>headers to each chunk"]
    Process --> Output2["Enhanced Chunks"]
```

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:17-18](), [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:377-378]()

### Enhancement Configuration

The feature is controlled by configuration settings:

| Configuration | Location | Default |
|---------------|----------|---------|
| `ZH_TITLE_ENHANCE` | `kb_settings.yaml` | `True` |
| Function | `chatchat.server.file_rag.text_splitter` | `zh_title_enhance()` |

**Sources:** [libs/chatchat-server/chatchat/server/chat/file_chat.py:81]()

### How Title Enhancement Works

The function prepends hierarchical headers to each document chunk, providing context that improves semantic search:

```
Original chunk:
"This section discusses embeddings."

Enhanced chunk:
"# Main Document Title
## Chapter 1: Introduction
### Section 1.1: Background
This section discusses embeddings."
```

This contextual information helps the embedding model understand the document structure and improves retrieval accuracy.

**Sources:** [libs/chatchat-server/chatchat/server/file_rag/text_splitter]() (referenced), [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:377-378]()

## Embedding Generation and Indexing

After documents are loaded and split, they must be converted to vector embeddings and stored in a vector database.

### Embedding Pipeline

```mermaid
graph TB
    Docs["Document Chunks"] --> Embed["get_Embeddings()"]
    Embed --> Model["Embedding Model<br/>(e.g., bge-large-zh-v1.5)"]
    Model --> Vectors["Vector Embeddings<br/>(e.g., 768 dimensions)"]
    Vectors --> VS["Vector Store"]
    
    VS --> FAISS["FAISS<br/>(Local)"]
    VS --> Milvus["Milvus<br/>(Distributed)"]
    VS --> ES["Elasticsearch"]
    VS --> PG["PostgreSQL<br/>(pgvector)"]
    
    subgraph "Vector Store Operations"
        ADD["add_documents()"]
        SEARCH["similarity_search()"]
    end
    
    Vectors --> ADD
    ADD --> FAISS
    ADD --> Milvus
    ADD --> ES
    ADD --> PG
```

**Sources:** [libs/chatchat-server/chatchat/server/chat/file_chat.py:104-109](), [libs/chatchat-server/chatchat/server/chat/file_chat.py:181-186]()

### Persistent Knowledge Base Indexing

For persistent knowledge bases, documents are added through the KB service layer (see [Knowledge Base Architecture](#5.1)):

1. Documents are processed through `files2docs_in_thread()`
2. Each KB service implementation handles `add_documents()`
3. Metadata is stored in the database
4. Original files are retained in the file system

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:423-459]()

### Temporary Document Indexing

For temporary file chat (see [File-Based Chat](#5.4)), documents are indexed in ephemeral FAISS stores:

```mermaid
sequenceDiagram
    participant Upload as "upload_temp_docs()"
    participant Pool as "memo_faiss_pool"
    participant FAISS as "FAISS Vector Store"
    participant Chat as "file_chat()"
    
    Upload->>Pool: load_vector_store(id)
    Pool->>FAISS: Create/get store
    FAISS-->>Pool: Vector store context
    
    Upload->>FAISS: add_documents(documents)
    FAISS-->>Upload: Success
    
    Note over Pool: Store cached in memory
    
    Chat->>Pool: acquire(knowledge_id)
    Pool->>FAISS: Get cached store
    FAISS-->>Chat: Vector store for search
    
    Chat->>FAISS: similarity_search_with_score_by_vector()
    FAISS-->>Chat: Top-k documents
```

**Sources:** [libs/chatchat-server/chatchat/server/chat/file_chat.py:104-109](), [libs/chatchat-server/chatchat/server/chat/file_chat.py:183-187]()

## Batch Processing

The system supports parallel processing of multiple files for efficiency.

### Multi-threaded File Processing

```mermaid
graph TB
    Input["List of files"] --> Prepare["Prepare kwargs_list"]
    Prepare --> Pool["run_in_thread_pool()"]
    
    Pool --> T1["Thread 1:<br/>files2docs_in_thread_file2docs()"]
    Pool --> T2["Thread 2:<br/>files2docs_in_thread_file2docs()"]
    Pool --> T3["Thread 3:<br/>files2docs_in_thread_file2docs()"]
    Pool --> TN["Thread N:<br/>files2docs_in_thread_file2docs()"]
    
    T1 --> F1["KnowledgeFile.file2text()"]
    T2 --> F2["KnowledgeFile.file2text()"]
    T3 --> F3["KnowledgeFile.file2text()"]
    TN --> FN["KnowledgeFile.file2text()"]
    
    F1 --> R1["(True, kb_name, filename, docs)"]
    F2 --> R2["(False, kb_name, filename, error)"]
    F3 --> R3["(True, kb_name, filename, docs)"]
    FN --> RN["(status, kb_name, filename, result)"]
    
    R1 --> Gen["Generator yields results"]
    R2 --> Gen
    R3 --> Gen
    RN --> Gen
```

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:423-459](), [libs/chatchat-server/chatchat/server/chat/file_chat.py:34-74]()

### Batch Processing Functions

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `files2docs_in_thread()` | Process multiple files in parallel | Generator yielding `(status, (kb_name, filename, docs/error))` |
| `files2docs_in_thread_file2docs()` | Process single file (called by thread pool) | `(bool, (kb_name, filename, docs/error))` |
| `_parse_files_in_thread()` | Upload and parse files for temporary chat | Generator yielding `(success, filename, msg, docs)` |

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:412-459](), [libs/chatchat-server/chatchat/server/chat/file_chat.py:34-74]()

## Error Handling

The pipeline handles errors at each stage and provides detailed error messages.

### Error Handling Strategy

```mermaid
flowchart TD
    Start["Process File"] --> Validate{"Validate Extension"}
    Validate -->|Invalid| E1["ValueError:<br/>Unsupported format"]
    Validate -->|Valid| Load["Load Document"]
    
    Load --> LoadOK{"Load Success?"}
    LoadOK -->|No| E2["Return error message<br/>with exception details"]
    LoadOK -->|Yes| Split["Split Document"]
    
    Split --> SplitOK{"Split Success?"}
    SplitOK -->|No| E3["Log error,<br/>return empty docs"]
    SplitOK -->|Yes| Embed["Generate Embeddings"]
    
    Embed --> EmbedOK{"Embed Success?"}
    EmbedOK -->|No| E4["Log error,<br/>continue with others"]
    EmbedOK -->|Yes| Success["Add to vector store"]
```

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:412-421](), [libs/chatchat-server/chatchat/server/chat/file_chat.py:46-69]()

### Error Response Format

Batch processing returns both successful and failed files:

```python
# From upload_temp_docs
{
    "code": 200,
    "msg": "success",
    "data": {
        "id": "temp_kb_id_12345",
        "failed_files": [
            {"corrupted.pdf": "文件上传失败，报错信息为: Invalid PDF structure"}
        ]
    }
}
```

**Sources:** [libs/chatchat-server/chatchat/server/chat/file_chat.py:90-110]()

## Configuration Reference

### Key Configuration Parameters

| Parameter | Location | Default | Description |
|-----------|----------|---------|-------------|
| `CHUNK_SIZE` | `kb_settings.yaml` | 250 | Maximum characters per chunk |
| `OVERLAP_SIZE` | `kb_settings.yaml` | 50 | Overlapping characters between chunks |
| `TEXT_SPLITTER_NAME` | `kb_settings.yaml` | "SpacyTextSplitter" | Text splitter implementation |
| `ZH_TITLE_ENHANCE` | `kb_settings.yaml` | True | Enable Chinese title enhancement |
| `VECTOR_SEARCH_TOP_K` | `kb_settings.yaml` | 3 | Number of chunks to retrieve |
| `SCORE_THRESHOLD` | `kb_settings.yaml` | 0.5 | Minimum similarity score threshold |

**Sources:** [libs/chatchat-server/chatchat/server/chat/file_chat.py:79-119]()

### Text Splitter Dictionary Structure

The `text_splitter_dict` in `kb_settings.yaml` configures different splitter types:

```yaml
text_splitter_dict:
  SpacyTextSplitter:
    source: "custom"
    tokenizer_name_or_path: "zh_core_web_sm"
  
  CharacterTextSplitter:
    source: "tiktoken"
    tokenizer_name_or_path: "cl100k_base"
  
  MarkdownHeaderTextSplitter:
    source: "custom"
    headers_to_split_on:
      - ["#", "Header 1"]
      - ["##", "Header 2"]
      - ["###", "Header 3"]
```

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:228-232]()

## Complete Pipeline Example

Here is a complete trace of a document being processed from upload to retrieval:

```mermaid
sequenceDiagram
    participant U as "User"
    participant API as "upload_temp_docs()"
    participant KF as "KnowledgeFile"
    participant Loader as "DocumentLoader"
    participant Splitter as "TextSplitter"
    participant Enhance as "zh_title_enhance()"
    participant Embed as "Embedding Model"
    participant VS as "Vector Store"
    
    U->>API: POST /file/upload (test.pdf)
    
    API->>KF: Create KnowledgeFile("test.pdf", "temp")
    API->>KF: file2text(chunk_size=250, chunk_overlap=50)
    
    KF->>Loader: RapidOCRPDFLoader("test.pdf")
    Loader->>Loader: OCR extraction
    Loader-->>KF: [Document(page_content="...full text...")]
    
    KF->>Splitter: split_documents(docs)
    Splitter-->>KF: [Document("chunk 1"), Document("chunk 2"), ...]
    
    KF->>Enhance: Add hierarchical headers
    Enhance-->>KF: [Enhanced chunks]
    
    KF-->>API: List[Document] (all chunks)
    
    API->>Embed: embed_query() for each chunk
    Embed-->>API: Vector embeddings
    
    API->>VS: add_documents(documents)
    VS-->>API: Success
    
    API-->>U: {"id": "temp_123", "failed_files": []}
    
    Note over U,VS: Document now searchable
    
    U->>API: POST /file/chat (query="What is X?")
    API->>VS: similarity_search(query_embedding)
    VS-->>API: Top-k chunks
    API-->>U: Streaming response with citations
```

**Sources:** [libs/chatchat-server/chatchat/server/chat/file_chat.py:34-236](), [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:312-400]()

---

# Page: File-Based Chat

# File-Based Chat

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/chatchat-server/chatchat/server/api_server/server_routes.py](libs/chatchat-server/chatchat/server/api_server/server_routes.py)
- [libs/chatchat-server/chatchat/server/chat/completion.py](libs/chatchat-server/chatchat/server/chat/completion.py)
- [libs/chatchat-server/chatchat/server/chat/file_chat.py](libs/chatchat-server/chatchat/server/chat/file_chat.py)
- [libs/chatchat-server/chatchat/startup.py](libs/chatchat-server/chatchat/startup.py)
- [libs/chatchat-server/tests/api/test_server_state_api.py](libs/chatchat-server/tests/api/test_server_state_api.py)

</details>



## Purpose and Scope

File-Based Chat provides ephemeral RAG (Retrieval Augmented Generation) functionality for querying uploaded documents without creating persistent knowledge bases. This system allows users to upload files, perform vector search and question-answering on them, and automatically discard the data when the session ends or when explicitly cleared.

For information about persistent knowledge bases, see [Knowledge Base Architecture](#5.1). For details on vector store backends used in persistent knowledge bases, see [Vector Store Backends](#5.2).

**Sources:** [libs/chatchat-server/chatchat/server/chat/file_chat.py:1-237]()

---

## Overview

File-Based Chat is designed for temporary document analysis scenarios where:

- Users need to analyze documents without creating a persistent knowledge base
- Documents are uploaded on-demand for a specific conversation session
- No long-term storage or indexing is required
- Fast setup is prioritized over persistence

### Key Characteristics

| Characteristic | File-Based Chat | Persistent Knowledge Base |
|---------------|-----------------|---------------------------|
| **Storage** | Temporary directory | Persistent file system + DB |
| **Vector Store** | In-memory FAISS via `memo_faiss_pool` | FAISS/Milvus/ES/PG |
| **Lifecycle** | Session-scoped | Permanent until deleted |
| **Setup** | Immediate (upload → chat) | Multi-step (create → upload → build) |
| **ID Management** | Temporary UUID | Named knowledge base |
| **Metadata Tracking** | None | Database-backed |

The system uses a temporary directory structure and an in-memory FAISS vector store pool to enable immediate querying without database overhead.

**Sources:** [libs/chatchat-server/chatchat/server/chat/file_chat.py:76-111](), [libs/chatchat-server/chatchat/server/knowledge_base/kb_cache/faiss_cache.py]()

---

## System Architecture

```mermaid
graph TB
    subgraph "API Layer"
        UploadAPI["upload_temp_docs()<br/>POST /knowledge_base/upload_temp_docs"]
        FileChatAPI["file_chat()<br/>POST /chat/file_chat"]
    end
    
    subgraph "File Processing"
        ParseThread["_parse_files_in_thread()<br/>Multi-threaded file parsing"]
        KBFile["KnowledgeFile<br/>file2text()"]
        Splitter["Text splitter<br/>chunk_size, chunk_overlap"]
        Enhance["zh_title_enhance<br/>Chinese title enhancement"]
    end
    
    subgraph "Temporary Storage"
        TempDir["get_temp_dir(prev_id)<br/>Returns (path, uuid)"]
        FileSystem["Temporary File System<br/>{CHATCHAT_ROOT}/temp/{uuid}/"]
    end
    
    subgraph "Vector Store Management"
        MemoPool["memo_faiss_pool<br/>ThreadSafeFaiss singleton"]
        FAISSStore["FAISS Vector Store<br/>In-memory, per knowledge_id"]
        Embeddings["get_Embeddings()<br/>Embedding model"]
    end
    
    subgraph "Chat Execution"
        Retrieval["similarity_search_with_score_by_vector()<br/>top_k, score_threshold"]
        PromptTemplate["get_prompt_template('rag', 'default')<br/>or 'empty' if no docs"]
        LLMChain["LLMChain<br/>ChatPromptTemplate"]
        Model["get_ChatOpenAI()<br/>Streaming callbacks"]
    end
    
    subgraph "Response Streaming"
        Callback["AsyncIteratorCallbackHandler<br/>Token streaming"]
        SSE["EventSourceResponse<br/>Server-Sent Events"]
    end
    
    UploadAPI --> ParseThread
    ParseThread --> KBFile
    KBFile --> Splitter
    Splitter --> Enhance
    Enhance --> TempDir
    TempDir --> FileSystem
    
    ParseThread --> Embeddings
    Embeddings --> MemoPool
    MemoPool --> FAISSStore
    
    FileChatAPI --> MemoPool
    MemoPool --> Retrieval
    Retrieval --> PromptTemplate
    PromptTemplate --> LLMChain
    LLMChain --> Model
    Model --> Callback
    Callback --> SSE
    
    style MemoPool fill:#f9f9f9
    style FAISSStore fill:#f9f9f9
    style TempDir fill:#f9f9f9
```

**Architecture Components:**

- **`memo_faiss_pool`**: Singleton pool managing temporary FAISS vector stores, keyed by `knowledge_id`
- **Temporary Directory**: Created via `get_temp_dir()`, returns UUID-based path under `{CHATCHAT_ROOT}/temp/`
- **File Processing Pipeline**: Upload → Parse (multi-threaded) → Split → Enhance → Embed → Index
- **Retrieval**: Direct FAISS similarity search without database queries
- **Streaming**: Async callback handler with SSE for real-time token delivery

**Sources:** [libs/chatchat-server/chatchat/server/chat/file_chat.py:1-237]()

---

## Upload Pipeline

### `upload_temp_docs` Endpoint

The upload pipeline processes files and creates a temporary vector store for immediate querying.

```mermaid
sequenceDiagram
    actor User
    participant API as "upload_temp_docs()"
    participant Thread as "_parse_files_in_thread()"
    participant KBFile as "KnowledgeFile"
    participant TempDir as "get_temp_dir()"
    participant Pool as "memo_faiss_pool"
    participant FAISS as "FAISS VectorStore"
    
    User->>API: POST /knowledge_base/upload_temp_docs<br/>files, prev_id, chunk_size, chunk_overlap
    
    alt prev_id is not None
        API->>Pool: pop(prev_id)<br/>Clear previous temp KB
    end
    
    API->>TempDir: get_temp_dir(prev_id)
    TempDir-->>API: (path, new_id)
    
    API->>Thread: _parse_files_in_thread(files, path)
    
    loop For each file
        Thread->>Thread: Save file to temp directory
        Thread->>KBFile: Create KnowledgeFile(filename, "temp")
        KBFile->>KBFile: file2text(zh_title_enhance, chunk_size, chunk_overlap)
        KBFile-->>Thread: docs (list of Documents)
    end
    
    Thread-->>API: Yield (success, filename, msg, docs)
    
    API->>API: Collect all documents
    
    API->>Pool: load_vector_store(kb_name=id).acquire()
    Pool->>FAISS: Create/get FAISS store
    API->>FAISS: add_documents(documents)
    FAISS-->>API: Success
    
    API-->>User: BaseResponse(data={"id": id, "failed_files": []})
```

### Implementation Details

**File Upload and Storage** [libs/chatchat-server/chatchat/server/chat/file_chat.py:76-111]()

The `upload_temp_docs` function accepts:
- `files`: List of `UploadFile` objects (multiple files supported)
- `prev_id`: Optional previous knowledge base ID to replace
- `chunk_size`: Text chunk size (default from `Settings.kb_settings.CHUNK_SIZE`)
- `chunk_overlap`: Overlap between chunks (default from `Settings.kb_settings.OVERLAP_SIZE`)
- `zh_title_enhance`: Chinese title enhancement flag (default from `Settings.kb_settings.ZH_TITLE_ENHANCE`)

**Multi-threaded File Parsing** [libs/chatchat-server/chatchat/server/chat/file_chat.py:34-74]()

The `_parse_files_in_thread` function:
1. Creates a temporary directory for file storage
2. Uses `run_in_thread_pool` for parallel file processing
3. For each file:
   - Saves file content to temporary path
   - Creates `KnowledgeFile` instance with `knowledge_base_name="temp"`
   - Calls `file2text()` to extract and split text into documents
4. Returns generator yielding `(success, filename, message, docs)` tuples

**Vector Store Population** [libs/chatchat-server/chatchat/server/chat/file_chat.py:104-109]()

After document collection:
- Acquires FAISS vector store from `memo_faiss_pool.load_vector_store(kb_name=id)`
- Calls `add_documents(documents)` to embed and index all chunks
- Returns `knowledge_id` for use in subsequent `file_chat` requests

**Sources:** [libs/chatchat-server/chatchat/server/chat/file_chat.py:34-111]()

---

## File Chat Endpoint

### `file_chat` Query Processing

The `file_chat` endpoint performs RAG on the temporary knowledge base.

```mermaid
graph TB
    Request["file_chat() Request<br/>query, knowledge_id, top_k, score_threshold"]
    
    ValidateID["Validate knowledge_id<br/>Check if exists in memo_faiss_pool"]
    
    HistoryConvert["Convert history<br/>History.from_data()"]
    
    EmbedQuery["get_Embeddings()<br/>aembed_query(query)"]
    
    AcquireVS["memo_faiss_pool.acquire(knowledge_id)<br/>Get FAISS vector store"]
    
    Search["similarity_search_with_score_by_vector()<br/>embeddings, top_k, score_threshold"]
    
    CheckDocs{"len(docs) == 0?"}
    
    EmptyPrompt["get_prompt_template('rag', 'empty')<br/>No context template"]
    
    DefaultPrompt["get_prompt_template('rag', 'default')<br/>Standard RAG template"]
    
    BuildContext["Build context string<br/>doc.page_content concatenation"]
    
    CreateChain["LLMChain(prompt=ChatPromptTemplate, llm=model)<br/>With AsyncIteratorCallbackHandler"]
    
    Execute["chain.acall({'context': context, 'question': query})<br/>Async task"]
    
    StreamLoop["Async iteration over callback.aiter()"]
    
    YieldTokens["Yield SSE events<br/>{'answer': token}"]
    
    YieldDocs["Yield SSE event<br/>{'docs': source_documents}"]
    
    Response["EventSourceResponse<br/>Server-Sent Events stream"]
    
    Request --> ValidateID
    ValidateID -->|404 if not found| Response
    ValidateID -->|Found| HistoryConvert
    HistoryConvert --> EmbedQuery
    EmbedQuery --> AcquireVS
    AcquireVS --> Search
    Search --> CheckDocs
    CheckDocs -->|Yes| EmptyPrompt
    CheckDocs -->|No| DefaultPrompt
    EmptyPrompt --> BuildContext
    DefaultPrompt --> BuildContext
    BuildContext --> CreateChain
    CreateChain --> Execute
    Execute --> StreamLoop
    StreamLoop --> YieldTokens
    YieldTokens --> YieldDocs
    YieldDocs --> Response
    
    style ValidateID fill:#f9f9f9
    style AcquireVS fill:#f9f9f9
    style Search fill:#f9f9f9
```

### Implementation Details

**Knowledge Base Validation** [libs/chatchat-server/chatchat/server/chat/file_chat.py:144-150]()

The function first checks if `knowledge_id` exists in `memo_faiss_pool.keys()`. If not found, returns `BaseResponse` with code 404 and an error message.

**Embedding and Retrieval** [libs/chatchat-server/chatchat/server/chat/file_chat.py:181-188]()

```python
# Asynchronously embed the query
embed_func = get_Embeddings()
embeddings = await embed_func.aembed_query(query)

# Acquire FAISS vector store and search
with memo_faiss_pool.acquire(knowledge_id) as vs:
    docs = vs.similarity_search_with_score_by_vector(
        embeddings, k=top_k, score_threshold=score_threshold
    )
    docs = [x[0] for x in docs]  # Extract documents from (doc, score) tuples
```

**Prompt Selection** [libs/chatchat-server/chatchat/server/chat/file_chat.py:189-197]()

Two prompt templates are used based on retrieval results:
- **"rag/default"**: Used when `len(docs) > 0`, includes document context
- **"rag/empty"**: Used when `len(docs) == 0`, prompts LLM to answer without context

**LLM Chain Construction** [libs/chatchat-server/chatchat/server/chat/file_chat.py:194-199]()

```python
input_msg = History(role="user", content=prompt_template).to_msg_template(False)
chat_prompt = ChatPromptTemplate.from_messages(
    [i.to_msg_template() for i in history] + [input_msg]
)
chain = LLMChain(prompt=chat_prompt, llm=model)
```

The prompt template includes:
- Previous conversation history
- Retrieved document context (if any)
- Current user query

**Streaming Response** [libs/chatchat-server/chatchat/server/chat/file_chat.py:219-230]()

Two streaming modes:
1. **Stream mode** (`stream=True`): Yields individual tokens as SSE events
2. **Non-stream mode** (`stream=False`): Accumulates all tokens and yields complete response

Format:
- Answer chunks: `{"answer": token}`
- Source documents: `{"docs": source_documents}` (sent after answer completion)

**Langfuse Integration** [libs/chatchat-server/chatchat/server/chat/file_chat.py:163-173]()

Optional observability support via Langfuse if environment variables are set:
- `LANGFUSE_SECRET_KEY`
- `LANGFUSE_PUBLIC_KEY`
- `LANGFUSE_HOST`

**Sources:** [libs/chatchat-server/chatchat/server/chat/file_chat.py:113-237]()

---

## Temporary Vector Store Management

### `memo_faiss_pool`

The `memo_faiss_pool` is a singleton instance of `ThreadSafeFaiss` that manages temporary FAISS vector stores in memory.

**Key Operations:**

| Operation | Method | Description |
|-----------|--------|-------------|
| **Create/Load** | `load_vector_store(kb_name)` | Returns context manager for FAISS store |
| **Acquire** | `acquire(kb_name)` | Returns context manager for existing store |
| **Remove** | `pop(kb_name)` | Removes temporary vector store from pool |
| **Check Existence** | `kb_name in pool.keys()` | Validates knowledge base exists |

**Context Manager Pattern** [libs/chatchat-server/chatchat/server/chat/file_chat.py:105-106]()

```python
with memo_faiss_pool.load_vector_store(kb_name=id).acquire() as vs:
    vs.add_documents(documents)
```

The context manager ensures thread-safe access to the FAISS vector store. Multiple operations on the same `knowledge_id` are serialized.

**Memory Management:**

- Vector stores are kept in memory for fast access
- Previous knowledge bases can be explicitly cleared using `prev_id` parameter in `upload_temp_docs`
- No automatic cleanup mechanism (manual removal or process restart required)

**Sources:** [libs/chatchat-server/chatchat/server/chat/file_chat.py:16](), [libs/chatchat-server/chatchat/server/knowledge_base/kb_cache/faiss_cache.py]()

---

## Complete Request Flow

```mermaid
sequenceDiagram
    actor User
    participant WebUI as "WebUI<br/>(dialogue_page)"
    participant UploadAPI as "/knowledge_base/upload_temp_docs"
    participant Parse as "_parse_files_in_thread()"
    participant Pool as "memo_faiss_pool"
    participant ChatAPI as "/chat/file_chat"
    participant FAISS as "FAISS VectorStore"
    participant LLM as "LLM Backend"
    
    Note over User,WebUI: Phase 1: File Upload
    User->>WebUI: Select and upload files
    WebUI->>UploadAPI: POST with files, chunk_size, chunk_overlap
    UploadAPI->>Parse: Process files in parallel
    Parse->>Parse: Save to temp directory
    Parse->>Parse: KnowledgeFile.file2text()
    Parse-->>UploadAPI: Document chunks
    UploadAPI->>Pool: load_vector_store(knowledge_id).acquire()
    Pool->>FAISS: Create FAISS instance
    UploadAPI->>FAISS: add_documents(documents)
    FAISS->>FAISS: Embed and index chunks
    UploadAPI-->>WebUI: {"id": knowledge_id, "failed_files": []}
    WebUI-->>User: Display knowledge_id
    
    Note over User,LLM: Phase 2: Query
    User->>WebUI: Enter query
    WebUI->>ChatAPI: POST /chat/file_chat<br/>query, knowledge_id, top_k, score_threshold
    ChatAPI->>ChatAPI: Validate knowledge_id in pool
    ChatAPI->>ChatAPI: get_Embeddings().aembed_query(query)
    ChatAPI->>Pool: acquire(knowledge_id)
    Pool->>FAISS: Get vector store
    ChatAPI->>FAISS: similarity_search_with_score_by_vector()
    FAISS-->>ChatAPI: Top-k documents
    ChatAPI->>ChatAPI: Build context from docs
    ChatAPI->>ChatAPI: Select prompt template<br/>(default or empty)
    ChatAPI->>ChatAPI: Create LLMChain with ChatPromptTemplate
    ChatAPI->>LLM: chain.acall(context, question)
    
    loop Streaming Response
        LLM-->>ChatAPI: Token
        ChatAPI-->>WebUI: SSE: {"answer": token}
        WebUI-->>User: Display incremental answer
    end
    
    ChatAPI-->>WebUI: SSE: {"docs": source_documents}
    WebUI-->>User: Display source references
```

**Sources:** [libs/chatchat-server/chatchat/server/chat/file_chat.py:1-237]()

---

## Configuration

File-based chat respects several settings from the configuration system:

### Knowledge Base Settings

From `Settings.kb_settings`:

| Setting | Purpose | Default |
|---------|---------|---------|
| `CHUNK_SIZE` | Maximum length of text chunks | Configurable in `kb_settings.yaml` |
| `OVERLAP_SIZE` | Overlap between adjacent chunks | Configurable in `kb_settings.yaml` |
| `ZH_TITLE_ENHANCE` | Enable Chinese title enhancement | Boolean flag |
| `VECTOR_SEARCH_TOP_K` | Number of documents to retrieve | Integer |
| `SCORE_THRESHOLD` | Minimum similarity score (0-2 range) | Float |

### Prompt Templates

From `Settings.prompt_settings`:

| Template Key | Usage | Location |
|--------------|-------|----------|
| `rag.default` | Standard RAG prompt with context | `prompt_settings.yaml` |
| `rag.empty` | Fallback when no documents found | `prompt_settings.yaml` |

### Model Settings

- `DEFAULT_LLM_MODEL`: Default model for chat if not specified
- `DEFAULT_EMBEDDING_MODEL`: Embedding model for document vectorization

**Sources:** [libs/chatchat-server/chatchat/server/chat/file_chat.py:79-81](), [libs/chatchat-server/chatchat/server/chat/file_chat.py:116-120](), [libs/chatchat-server/chatchat/server/chat/file_chat.py:191-193]()

---

## API Endpoints Reference

### `POST /knowledge_base/upload_temp_docs`

**Purpose:** Upload files to create temporary knowledge base

**Request Body (Form Data):**
```python
files: List[UploadFile]  # Multiple file upload
prev_id: Optional[str]   # Previous KB ID to replace
chunk_size: int          # Default: CHUNK_SIZE from settings
chunk_overlap: int       # Default: OVERLAP_SIZE from settings
zh_title_enhance: bool   # Default: ZH_TITLE_ENHANCE from settings
```

**Response:**
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "id": "uuid-string",
    "failed_files": []
  }
}
```

The `id` field is the `knowledge_id` to use in subsequent `file_chat` requests.

---

### `POST /chat/file_chat`

**Purpose:** Query the temporary knowledge base

**Request Body (JSON):**
```python
{
  "query": str,              # User question
  "knowledge_id": str,       # ID from upload_temp_docs
  "top_k": int,              # Default: VECTOR_SEARCH_TOP_K
  "score_threshold": float,  # Default: SCORE_THRESHOLD (0.0-2.0)
  "history": List[History],  # Conversation history
  "stream": bool,            # Default: False
  "model_name": str,         # Optional: override default LLM
  "temperature": float,      # Default: 0.01
  "max_tokens": int,         # Optional: limit output tokens
  "prompt_name": str         # Default: "default"
}
```

**Response (SSE Stream):**

When `stream=True`:
```json
{"answer": "token"}
{"answer": "token"}
...
{"docs": ["出处 [1] [filename] \n\ncontent\n\n", ...]}
```

When `stream=False`:
```json
{
  "answer": "complete answer text",
  "docs": ["出处 [1] [filename] \n\ncontent\n\n", ...]
}
```

**Error Response (404):**
```json
{
  "code": 404,
  "msg": "未找到临时知识库 {knowledge_id}，请先上传文件"
}
```

**Sources:** [libs/chatchat-server/chatchat/server/chat/file_chat.py:76-237]()

---

## Comparison with Persistent Knowledge Bases

### Architectural Differences

| Aspect | File-Based Chat | Persistent KB |
|--------|-----------------|---------------|
| **API Endpoints** | `upload_temp_docs`, `file_chat` | `create_knowledge_base`, `upload_docs`, `knowledge_base_chat` |
| **Vector Store** | `memo_faiss_pool` (in-memory) | `KBServiceFactory` (persistent) |
| **Database** | None | SQLite/PostgreSQL for metadata |
| **File Storage** | Temporary directory | Permanent directory |
| **Cleanup** | Manual or process restart | Explicit deletion via API |
| **Use Case** | Quick queries, disposable data | Long-term knowledge management |

### When to Use File-Based Chat

**Advantages:**
- No setup overhead (no need to create KB first)
- Faster for one-time analysis
- Automatic cleanup on replacement (via `prev_id`)
- No database footprint

**Disadvantages:**
- No persistence across server restarts
- No metadata tracking (upload date, file counts, etc.)
- Limited to FAISS (no Milvus/ES/PG options)
- No sharing across users (session-isolated by `knowledge_id`)

**Sources:** [libs/chatchat-server/chatchat/server/chat/file_chat.py:1-237]()

---

## Related Components

- **Document Processing Pipeline:** See [Document Processing Pipeline](#5.3) for details on `KnowledgeFile.file2text()`, text splitting, and title enhancement
- **Vector Store Backends:** See [Vector Store Backends](#5.2) for FAISS implementation details used by `memo_faiss_pool`
- **Chat System:** See [Chat System Core](#6.1) for related chat functionality and streaming patterns
- **Configuration:** See [Configuration System](#3.2) for settings affecting file-based chat behavior

**Sources:** [libs/chatchat-server/chatchat/server/chat/file_chat.py:1-237]()

---

# Page: Chat and RAG System

# Chat and RAG System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/install/README_text2sql.md](docs/install/README_text2sql.md)
- [libs/chatchat-server/chatchat/server/agent/tools_factory/search_local_knowledgebase.py](libs/chatchat-server/chatchat/server/agent/tools_factory/search_local_knowledgebase.py)
- [libs/chatchat-server/chatchat/server/agent/tools_factory/text2image.py](libs/chatchat-server/chatchat/server/agent/tools_factory/text2image.py)
- [libs/chatchat-server/chatchat/server/agent/tools_factory/text2sql.py](libs/chatchat-server/chatchat/server/agent/tools_factory/text2sql.py)
- [libs/chatchat-server/chatchat/server/api_server/chat_routes.py](libs/chatchat-server/chatchat/server/api_server/chat_routes.py)
- [libs/chatchat-server/chatchat/server/api_server/server_routes.py](libs/chatchat-server/chatchat/server/api_server/server_routes.py)
- [libs/chatchat-server/chatchat/server/chat/chat.py](libs/chatchat-server/chatchat/server/chat/chat.py)
- [libs/chatchat-server/chatchat/server/chat/completion.py](libs/chatchat-server/chatchat/server/chat/completion.py)
- [libs/chatchat-server/chatchat/server/chat/file_chat.py](libs/chatchat-server/chatchat/server/chat/file_chat.py)
- [libs/chatchat-server/chatchat/server/utils.py](libs/chatchat-server/chatchat/server/utils.py)
- [libs/chatchat-server/chatchat/startup.py](libs/chatchat-server/chatchat/startup.py)
- [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py](libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py)
- [libs/chatchat-server/langchain_chatchat/agent_toolkits/all_tools/tool.py](libs/chatchat-server/langchain_chatchat/agent_toolkits/all_tools/tool.py)
- [libs/chatchat-server/tests/api/test_server_state_api.py](libs/chatchat-server/tests/api/test_server_state_api.py)

</details>



## Purpose and Scope

This document covers the complete chat and RAG (Retrieval-Augmented Generation) system in Langchain-Chatchat, including the WebUI interface, API endpoints, streaming architecture, and RAG implementation. The chat system serves as the primary user-facing interface, orchestrating interactions between users, language models, knowledge bases, and tools.

For information about the underlying agent framework and tool execution, see [Agent and Tool System](#4). For knowledge base management and vector stores, see [Knowledge Base System](#5). For deployment considerations, see [Deployment](#7).

---

## System Overview

The chat system implements an **OpenAI-compatible chat interface** with RAG capabilities, supporting both direct LLM chat and agent-based tool calling. It provides three primary chat modes:

1. **Direct LLM Chat**: Standard conversation with language models
2. **Knowledge Base Chat**: RAG-enhanced responses using vector search
3. **Agent Chat**: Tool-enabled conversations with function calling

The system is built on a three-tier architecture:
- **WebUI Layer**: Streamlit-based interface in [dialogue.py:149-586]()
- **API Layer**: FastAPI endpoints in [chat_routes.py:1-126]()
- **Business Logic**: Core chat engine in [chat.py:1-319]()

---

## High-Level Architecture

```mermaid
graph TB
    subgraph "WebUI Layer - dialogue.py"
        ChatBox["ChatBox<br/>streamlit_chatbox"]
        UserInput["User Input<br/>prompt, files, tools"]
        SessionState["Session State<br/>conversation history<br/>context management"]
    end
    
    subgraph "API Layer - chat_routes.py"
        ChatCompletions["/chat/completions<br/>OpenAI-compatible endpoint"]
        KBChat["/kb_chat<br/>Knowledge base chat"]
        FileChat["/file_chat<br/>Temporary file chat"]
    end
    
    subgraph "Chat Engine - chat.py"
        ChatFunction["chat() function<br/>Main orchestrator"]
        CreateModels["create_models_from_config()<br/>LLM initialization"]
        CreateChains["create_models_chains()<br/>Agent executor setup"]
        FilterMessage["filter_message()<br/>History retrieval"]
    end
    
    subgraph "Agent System"
        PlatformToolsRunnable["PlatformToolsRunnable<br/>Agent execution"]
        AgentRegistry["agents_registry<br/>Agent type selection"]
    end
    
    subgraph "RAG Components"
        SearchKB["search_local_knowledgebase<br/>Vector search tool"]
        MemoFAISS["memo_faiss_pool<br/>Temporary vector stores"]
        KBService["KB Service<br/>Knowledge base backends"]
    end
    
    subgraph "Storage"
        MessageDB[(Message Repository<br/>add_message_to_db<br/>update_message)]
    end
    
    UserInput --> ChatBox
    ChatBox -->|OpenAI SDK| ChatCompletions
    ChatBox -->|Direct API| KBChat
    ChatBox -->|Direct API| FileChat
    
    ChatCompletions --> ChatFunction
    KBChat --> SearchKB
    FileChat --> MemoFAISS
    
    ChatFunction --> CreateModels
    ChatFunction --> CreateChains
    ChatFunction --> FilterMessage
    
    CreateChains --> PlatformToolsRunnable
    CreateChains --> AgentRegistry
    
    PlatformToolsRunnable --> SearchKB
    SearchKB --> KBService
    
    ChatFunction --> MessageDB
    FilterMessage --> MessageDB
    
    style ChatFunction fill:#f9f9f9
    style PlatformToolsRunnable fill:#f9f9f9
    style MessageDB fill:#f9f9f9
```

**Sources**: [dialogue.py:1-586](), [chat_routes.py:1-126](), [chat.py:1-319]()

---

## Request Flow: User Query to Response

### Complete Flow with Code Entities

```mermaid
sequenceDiagram
    participant User
    participant dialogue.py as dialogue.py<br/>dialogue_page()
    participant openai_sdk as OpenAI SDK<br/>client.chat.completions
    participant chat_routes.py as chat_routes.py<br/>chat_completions()
    participant chat.py as chat.py<br/>chat()
    participant create_models as create_models_from_config()
    participant create_chains as create_models_chains()
    participant message_repo as message_repository<br/>add_message_to_db()
    participant agent_exec as PlatformToolsRunnable<br/>invoke()
    participant llm as LLM Backend
    
    User->>dialogue.py: Enter query + select tools
    dialogue.py->>dialogue.py: get_messages_history()
    
    dialogue.py->>openai_sdk: POST /chat/completions<br/>messages, tools, extra_body
    openai_sdk->>chat_routes.py: HTTP Request
    
    chat_routes.py->>message_repo: add_message_to_db(<br/>chat_type, query,<br/>conversation_id)
    message_repo-->>chat_routes.py: message_id
    
    chat_routes.py->>chat.py: chat(query, metadata,<br/>conversation_id,<br/>tool_config, use_mcp)
    
    chat.py->>create_models: Create LLM instances
    create_models-->>chat.py: models dict
    
    chat.py->>create_chains: Setup agent executor
    create_chains->>message_repo: filter_message(<br/>conversation_id)
    message_repo-->>create_chains: history + intermediate_steps
    create_chains-->>chat.py: full_chain, agent_executor
    
    chat.py->>agent_exec: invoke({"input": query})
    
    loop Agent Execution
        agent_exec->>llm: Generate action
        llm-->>agent_exec: Action/Finish
        
        alt Tool Call
            agent_exec->>agent_exec: Execute tool
            agent_exec-->>chat.py: PlatformToolsActionToolStart
            chat.py-->>openai_sdk: OpenAIChatOutput chunk
            openai_sdk-->>dialogue.py: SSE event
            
            agent_exec-->>chat.py: PlatformToolsActionToolEnd
            chat.py-->>openai_sdk: OpenAIChatOutput chunk
            openai_sdk-->>dialogue.py: SSE event
        end
        
        agent_exec->>llm: Process observation
        llm-->>agent_exec: LLM tokens
        agent_exec-->>chat.py: PlatformToolsLLMStatus
        chat.py-->>openai_sdk: OpenAIChatOutput chunk
        openai_sdk-->>dialogue.py: SSE event
        dialogue.py->>dialogue.py: update_msg()
    end
    
    agent_exec-->>chat.py: PlatformToolsFinish
    
    chat.py->>message_repo: update_message(<br/>message_id, response,<br/>intermediate_steps)
```

**Sources**: [dialogue.py:360-518](), [chat_routes.py:45-125](), [chat.py:134-319]()

---

## OpenAI-Compatible API Interface

The chat system exposes an **OpenAI-compatible endpoint** at `/chat/completions`, allowing seamless integration with OpenAI SDK and tools.

### Endpoint: `/chat/completions`

**Implementation**: [chat_routes.py:45-125]()

```python
@chat_router.post("/chat/chat/completions")
async def chat_completions(request: Request, body: OpenAIChatInput)
```

### Request Format

| Field | Type | Description |
|-------|------|-------------|
| `messages` | `List[Dict]` | OpenAI-format message history |
| `model` | `str` | LLM model name |
| `stream` | `bool` | Enable streaming responses |
| `tools` | `List[str/Dict]` | Tool names or full tool definitions |
| `tool_choice` | `str/Dict` | Specific tool to use |
| `max_tokens` | `int` | Maximum tokens to generate |
| `extra_body.conversation_id` | `str` | Persistent conversation ID |
| `extra_body.chat_model_config` | `Dict` | Model-specific configuration |
| `extra_body.tool_input` | `Dict` | Direct tool invocation parameters |
| `extra_body.use_mcp` | `bool` | Enable MCP tool servers |

### Tool Name Resolution

The endpoint automatically converts tool names to full OpenAI tool definitions:

[chat_routes.py:74-89]()
```python
# Convert tool names to full definitions
if isinstance(body.tools, list):
    for i in range(len(body.tools)):
        if isinstance(body.tools[i], str):
            if t := get_tool(body.tools[i]):
                body.tools[i] = {
                    "type": "function",
                    "function": {
                        "name": t.name,
                        "description": t.description,
                        "parameters": t.args,
                    },
                }
```

**Sources**: [chat_routes.py:45-125](), [server/utils.py:960-974]()

---

## Chat System Core

### Function: `chat()`

**Location**: [chat.py:134-319]()

The main orchestration function for agent-based chat with the following responsibilities:

1. **Model Initialization**: Creates LLM and embedding model instances
2. **Chain Setup**: Builds agent executor with tools and history
3. **Message Persistence**: Stores queries and responses in database
4. **Streaming**: Yields incremental responses as `OpenAIChatOutput` objects
5. **State Management**: Tracks intermediate steps for conversation continuity

### Model Creation Pipeline

```mermaid
graph LR
    A["create_models_from_config()"] --> B["Parse LLM_MODEL_CONFIG"]
    B --> C{Model Type}
    C -->|action_model| D["ChatPlatformAI"]
    C -->|llm_model| E["ChatOpenAI"]
    C -->|embed_model| F["OpenAIEmbeddings"]
    
    D --> G["get_ChatPlatformAIParams()"]
    E --> H["get_ChatOpenAI()"]
    F --> I["get_Embeddings()"]
    
    G --> J["Model Info Lookup"]
    H --> J
    I --> J
    
    J --> K["API Base URL<br/>API Key<br/>Proxy"]
    
    K --> L[Models Dict]
```

**Sources**: [chat.py:43-73](), [server/utils.py:226-397]()

### Agent Chain Assembly

[chat.py:76-131]() implements `create_models_chains()`:

1. **History Retrieval**: `filter_message(conversation_id, limit=history_len)` from database
2. **Intermediate Steps**: Deserialize previous agent actions using `loads()`
3. **MCP Connections**: Load enabled MCP servers from database
4. **Agent Creation**: `PlatformToolsRunnable.create_agent_executor()`
5. **Chain Composition**: `{"chat_input": lambda x: x["input"]} | agent_executor`

### History Format Conversion

Messages are stored in the database and converted to agent-compatible format:

[chat.py:86-89]()
```python
history: List[Union[List, Tuple]] = []
for message in messages:
    history.append({"role": "user", "content": message["query"]}) 
    history.append({"role": "assistant", "content": message["response"]})
```

**Sources**: [chat.py:76-131](), [db/repository/message_repository.py]()

---

## RAG Implementation

### Knowledge Base RAG Flow

```mermaid
graph TB
    subgraph "User Request"
        Query["User Query"]
        KBName["Knowledge Base Name"]
    end
    
    subgraph "Tool Invocation"
        SearchTool["search_local_knowledgebase<br/>@regist_tool"]
        ToolConfig["get_tool_config()<br/>top_k, score_threshold"]
    end
    
    subgraph "Vector Search"
        EmbedQuery["embed_func.aembed_query()"]
        VSSearch["vs.similarity_search_<br/>with_score_by_vector()"]
        FilterDocs["Filter by score_threshold"]
    end
    
    subgraph "Knowledge Base Backend"
        KBService["KB Service Factory"]
        FAISS["FaissKBService"]
        Milvus["MilvusKBService"]
        ES["ESKBService"]
    end
    
    subgraph "Context Assembly"
        FormatDocs["format_reference()<br/>Create markdown refs"]
        ContextString["Context string for LLM"]
    end
    
    Query --> SearchTool
    KBName --> SearchTool
    SearchTool --> ToolConfig
    
    SearchTool --> EmbedQuery
    EmbedQuery --> VSSearch
    VSSearch --> FilterDocs
    
    VSSearch --> KBService
    KBService --> FAISS
    KBService --> Milvus
    KBService --> ES
    
    FilterDocs --> FormatDocs
    FormatDocs --> ContextString
    
    style SearchTool fill:#f9f9f9
    style KBService fill:#f9f9f9
```

**Sources**: [tools_factory/search_local_knowledgebase.py:1-49]()

### Tool: `search_local_knowledgebase`

**Location**: [search_local_knowledgebase.py:38-48]()

```python
@regist_tool(description=template_knowledge, title="本地知识库")
def search_local_knowledgebase(
    database: str = Field(..., choices=[kb.kb_name for kb in list_kbs().data]),
    query: str = Field(description="Query for Knowledge Search"),
):
    tool_config = get_tool_config("search_local_knowledgebase")
    ret = search_knowledgebase(query=query, database=database, config=tool_config)
    return BaseToolOutput(ret, format=format_context)
```

### Configuration Parameters

From `tool_settings.yaml`:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `top_k` | `int` | Number of documents to retrieve | Configured per KB |
| `score_threshold` | `float` | Minimum similarity score | Configured per KB |
| `use` | `bool` | Enable the tool | `true` |

**Sources**: [search_local_knowledgebase.py:25-34](), [kb_doc_api.py]()

---

## File-Based RAG Chat

### Temporary Knowledge Base System

The file chat system enables **ephemeral RAG** without permanent knowledge base creation using `memo_faiss_pool`.

```mermaid
graph TB
    subgraph "Upload Flow"
        UploadFiles["upload_temp_docs()"]
        ParseFiles["_parse_files_in_thread()"]
        KnowledgeFile["KnowledgeFile.file2text()"]
        Chunks["Document chunks"]
    end
    
    subgraph "Temporary Storage"
        GetTempDir["get_temp_dir(prev_id)"]
        TempPath["BASE_TEMP_DIR/{uuid}"]
        MemoFAISS["memo_faiss_pool"]
        LoadVS["load_vector_store(kb_name=id)"]
    end
    
    subgraph "Vector Store"
        AddDocs["vs.add_documents()"]
        FaissIndex["FAISS Index"]
    end
    
    subgraph "Query Flow"
        FileChat["file_chat(query, knowledge_id)"]
        EmbedQuery["embed_func.aembed_query()"]
        SearchVS["vs.similarity_search_<br/>with_score_by_vector()"]
        Context["Assemble context"]
    end
    
    UploadFiles --> ParseFiles
    ParseFiles --> KnowledgeFile
    KnowledgeFile --> Chunks
    
    UploadFiles --> GetTempDir
    GetTempDir --> TempPath
    Chunks --> MemoFAISS
    MemoFAISS --> LoadVS
    LoadVS --> AddDocs
    AddDocs --> FaissIndex
    
    FileChat --> MemoFAISS
    FileChat --> EmbedQuery
    EmbedQuery --> SearchVS
    SearchVS --> FaissIndex
    SearchVS --> Context
    
    style MemoFAISS fill:#f9f9f9
    style TempPath fill:#f9f9f9
```

**Sources**: [file_chat.py:76-236]()

### Function: `upload_temp_docs()`

**Location**: [file_chat.py:76-110]()

Creates a temporary knowledge base from uploaded files:

1. **Generate Unique ID**: `get_temp_dir(prev_id)` creates a UUID-based directory
2. **Parse Files**: Multi-threaded file parsing with `run_in_thread_pool()`
3. **Text Splitting**: `KnowledgeFile.file2text(chunk_size, chunk_overlap, zh_title_enhance)`
4. **Vectorization**: Documents added to FAISS via `memo_faiss_pool.load_vector_store(id)`
5. **Return ID**: Temporary knowledge base ID returned to client

### Function: `file_chat()`

**Location**: [file_chat.py:113-236]()

RAG chat against temporary knowledge base:

1. **Validate ID**: Check if `knowledge_id` exists in `memo_faiss_pool`
2. **Embed Query**: `embed_func.aembed_query(query)`
3. **Vector Search**: `vs.similarity_search_with_score_by_vector(embeddings, k=top_k, score_threshold)`
4. **Prompt Template**: Use "default" or "empty" prompt based on search results
5. **LLM Chain**: Stream response with context from retrieved documents

**Sources**: [file_chat.py:113-236](), [kb_cache/faiss_cache.py]()

---

## WebUI Integration

### Streamlit Dialogue Page

**Location**: [dialogue.py:149-586]()

The primary user interface implementing:

- **Chat History**: `ChatBox` from `streamlit_chatbox` library
- **Session Management**: `save_session()` and `restore_session()` for conversation context
- **Tool Selection**: Multi-select for agent tools with configuration UI
- **File Upload**: Image upload for vision models
- **Model Configuration**: Dynamic model/platform selection

### Key UI Components

```mermaid
graph TB
    subgraph "Sidebar - Tool Settings"
        UseAgent["use_agent checkbox"]
        UseMCP["use_mcp checkbox"]
        ToolSelect["selected_tools multiselect"]
        ToolInput["tool_input configuration"]
    end
    
    subgraph "Sidebar - Conversation Settings"
        ConvButtons["Conversation buttons<br/>New/Rename/Delete"]
        ConvName["cur_conv_name"]
    end
    
    subgraph "Main Area"
        ChatOutput["chat_box.output_messages()"]
        ChatInput["cols[2].chat_input()"]
        ImageUpload["upload_image file_uploader"]
    end
    
    subgraph "Session State"
        Context["chat_box.context<br/>uid, llm_model,<br/>temperature"]
        SessionState["st.session_state<br/>cur_conv_name,<br/>upload_image"]
    end
    
    UseAgent --> ToolSelect
    UseMCP --> ToolSelect
    ToolSelect --> ToolInput
    
    ConvButtons --> ConvName
    ConvName --> Context
    
    ChatInput --> Context
    ImageUpload --> SessionState
    
    Context --> ChatOutput
    SessionState --> ChatOutput
    
    style Context fill:#f9f9f9
    style SessionState fill:#f9f9f9
```

**Sources**: [dialogue.py:149-586]()

### OpenAI SDK Client Configuration

[dialogue.py:394]()
```python
client = openai.Client(base_url=f"{api_address()}/chat", api_key="NONE", timeout=100000)
```

The WebUI uses the OpenAI SDK pointing to the local `/chat` endpoint, enabling:
- Standard OpenAI message format
- Tool calling via `tools` and `tool_choice` parameters
- Streaming via `stream=True`
- Custom parameters via `extra_body`

**Sources**: [dialogue.py:394-434]()

---

## Streaming Architecture

### Event Processing Pipeline

```mermaid
graph LR
    subgraph "Agent Layer"
        AgentExec["agent_executor.invoke()"]
        Events["PlatformTools Events"]
    end
    
    subgraph "Event Types"
        Action["PlatformToolsAction<br/>tool, tool_input, log"]
        ToolStart["PlatformToolsActionToolStart<br/>run_id, tool, tool_input"]
        ToolEnd["PlatformToolsActionToolEnd<br/>tool_output, is_error"]
        LLMStatus["PlatformToolsLLMStatus<br/>text chunks"]
        Finish["PlatformToolsFinish<br/>return_values, log"]
    end
    
    subgraph "Chat Layer - chat.py"
        Iterator["chat_iterator_event()"]
        Transform["Transform to<br/>OpenAIChatOutput"]
    end
    
    subgraph "API Layer"
        SSE["EventSourceResponse<br/>Server-Sent Events"]
    end
    
    subgraph "WebUI Layer"
        Stream["client.chat.completions<br/>.create(stream=True)"]
        UpdateMsg["chat_box.update_msg()"]
    end
    
    AgentExec --> Events
    
    Events --> Action
    Events --> ToolStart
    Events --> ToolEnd
    Events --> LLMStatus
    Events --> Finish
    
    Action --> Iterator
    ToolStart --> Iterator
    ToolEnd --> Iterator
    LLMStatus --> Iterator
    Finish --> Iterator
    
    Iterator --> Transform
    Transform --> SSE
    SSE --> Stream
    Stream --> UpdateMsg
    
    style Iterator fill:#f9f9f9
    style Transform fill:#f9f9f9
```

**Sources**: [chat.py:148-293](), [dialogue.py:435-527]()

### OpenAIChatOutput Schema

**Location**: [api_schemas.py]()

Standardized output format for streaming:

| Field | Type | Description |
|-------|------|-------------|
| `id` | `str` | Unique message ID |
| `object` | `str` | "chat.completion.chunk" or "chat.completion" |
| `content` | `str` | Text content |
| `role` | `str` | "assistant" |
| `tool_calls` | `List[Dict]` | Function calls with outputs |
| `model` | `str` | Model name |
| `status` | `AgentStatus` | Execution status enum |
| `message_type` | `MsgType` | TEXT, IMAGE, AUDIO, VIDEO |
| `message_id` | `str` | Database message ID |

### Status Codes

From `AgentStatus` enum:

- `llm_start`: LLM begins generating
- `llm_new_token`: New token available
- `llm_end`: LLM generation complete
- `tool_start`: Tool execution begins
- `tool_end`: Tool execution complete
- `agent_finish`: Final answer ready
- `error`: Error occurred

**Sources**: [chat.py:190-275](), [callbacks/agent_callback_handler.py]()

---

## Multimodal Support

### Vision Model Integration

The system supports **vision models** through image upload and multimodal message format.

### Image Upload Flow

```mermaid
sequenceDiagram
    participant User
    participant FileUploader as st.file_uploader
    participant Upload as upload_image_file()
    participant FileAPI as /v1/files endpoint
    participant Storage as File Storage
    participant Client as OpenAI Client
    
    User->>FileUploader: Upload image (png/jpg)
    FileUploader->>FileUploader: on_upload_file_change()
    FileUploader->>FileUploader: Store in session_state
    
    FileUploader->>Upload: (filename, bytes)
    Upload->>Client: client.files.create()
    Client->>FileAPI: POST /v1/files
    FileAPI->>Storage: Save file
    Storage-->>FileAPI: file_id
    FileAPI-->>Client: upload_file dict
    Client-->>Upload: {id, filename, ...}
    
    Note over Upload: get_image_file_url(upload_file)
    Upload->>Upload: Generate URL:<br/>/v1/files/{file_id}/content
```

**Sources**: [dialogue.py:89-99](), [dialogue.py:261-284]()

### Multimodal Message Format

[dialogue.py:395-402]()
```python
if is_vision_chat:  # multimodal chat
    content = [
        {"type": "text", "text": prompt},
        {"type": "image_url", "image_url": {"url": get_image_file_url(upload_image)}}
    ]
    messages = [{"role": "user", "content": content}]
else:
    messages = history + [{"role": "user", "content": prompt}]
```

### Vision Chat Detection

Vision chat is enabled when:
1. Image is uploaded (`upload_image` is not None)
2. No tools are selected (`not selected_tools`)

Streaming is disabled for vision chat due to model limitations:
[dialogue.py:421]()
```python
stream = not is_vision_chat  # xinference qwen-vl-chat has streaming issues
```

**Sources**: [dialogue.py:367-402]()

---

## Message Persistence

### Database Schema

Messages are stored with the following structure:

| Field | Type | Description |
|-------|------|-------------|
| `message_id` | `str` | Primary key |
| `chat_type` | `str` | "llm_chat" or "agent_chat" |
| `query` | `str` | User input |
| `response` | `str` | Assistant output |
| `conversation_id` | `str` | Conversation grouping |
| `metadata` | `Dict` | JSON field with intermediate_steps |
| `create_time` | `datetime` | Timestamp |

### Message Lifecycle

```mermaid
graph TB
    subgraph "Request Start"
        AddMsg["add_message_to_db(<br/>chat_type, query,<br/>conversation_id)"]
        GetID["Return message_id"]
    end
    
    subgraph "During Execution"
        Stream["Stream responses"]
        Intermediate["Collect intermediate_steps"]
    end
    
    subgraph "Request End"
        UpdateMsg["update_message(<br/>message_id, response,<br/>metadata)"]
        Serialize["dumps(intermediate_steps)"]
    end
    
    subgraph "Next Request"
        Filter["filter_message(<br/>conversation_id, limit)"]
        Deserialize["loads(metadata)"]
        History["Restore history +<br/>intermediate_steps"]
    end
    
    AddMsg --> GetID
    GetID --> Stream
    Stream --> Intermediate
    Intermediate --> UpdateMsg
    UpdateMsg --> Serialize
    
    Filter --> Deserialize
    Deserialize --> History
    
    style AddMsg fill:#f9f9f9
    style UpdateMsg fill:#f9f9f9
    style Filter fill:#f9f9f9
```

**Sources**: [chat.py:181-185](), [chat.py:277-285](), [chat.py:81-83]()

### Serialization of Agent State

Agent intermediate steps are serialized using LangChain's `dumps()` and `loads()`:

[chat.py:277-284]()
```python
string_intermediate_steps = dumps(agent_executor.intermediate_steps, pretty=True)

update_message(
    message_id, 
    agent_executor.history[-1].get("content"),
    metadata = {
        "intermediate_steps": string_intermediate_steps
    }
)
```

This preserves the complete agent execution trace across conversation turns.

**Sources**: [chat.py:81-91](), [chat.py:277-285](), [db/repository/message_repository.py]()

---

## Integration Points

### With Agent System

The chat system delegates to the agent framework:
- **Agent Selection**: Via `agents_registry()` with agent type
- **Tool Execution**: Through `PlatformToolsRunnable.create_agent_executor()`
- **MCP Tools**: Loaded from database and passed to agent

See [Agent and Tool System](#4) for details.

### With Knowledge Base System

RAG is implemented through:
- **KB Tool**: `search_local_knowledgebase` registered tool
- **Vector Search**: Via KB service factory
- **Temporary KB**: `memo_faiss_pool` for file chat

See [Knowledge Base System](#5) for details.

### With Configuration System

Chat behavior is controlled by:
- `model_settings.yaml`: LLM models, temperature, max_tokens
- `tool_settings.yaml`: Tool configuration (top_k, score_threshold)
- `prompt_settings.yaml`: System prompts and templates

See [Configuration System](#3.2) for details.

---

## Error Handling

### Streaming Interruption

[chat.py:287-289]()
```python
except asyncio.exceptions.CancelledError:
    logger.warning("streaming progress has been interrupted by user.")
    return
```

### WebUI Error Display

[dialogue.py:519-520]()
```python
except Exception as e:
    st.error(e.body)
```

### API Error Response

Errors are wrapped in `OpenAIChatOutput` with `status=AgentStatus.error`:

[chat.py:450-451]()
```python
if d.status == AgentStatus.error:
    st.error(d.choices[0].delta.content)
```

**Sources**: [chat.py:287-293](), [dialogue.py:519-526]()

---

## Performance Considerations

### Caching

- **Model Detection**: `@cached(max_size=10, ttl=60)` on `detect_xf_models()` [server/utils.py:67-111]()
- **Temporary Docs**: `@st.cache_data` on `upload_temp_docs()` [dialogue.py:80-86]()

### Threading

- **File Parsing**: `run_in_thread_pool()` for parallel file processing [file_chat.py:34-73]()
- **Document Loading**: Multi-threaded in `_parse_files_in_thread()`

### Async Operations

- **Embedding**: `embed_func.aembed_query()` for async embedding generation
- **Chain Execution**: `chain.acall()` with async callback handlers
- **Streaming**: Native async/await throughout chat pipeline

**Sources**: [server/utils.py:67-111](), [file_chat.py:34-73](), [file_chat.py:154-236]()

---

## Summary

The Chat and RAG System is the primary user-facing component of Langchain-Chatchat, implementing:

1. **OpenAI Compatibility**: Standard interface for tools and SDKs
2. **Flexible RAG**: Both permanent KB and temporary file-based RAG
3. **Agent Integration**: Seamless tool calling and execution
4. **Streaming Architecture**: Real-time response delivery with status updates
5. **Multimodal Support**: Vision model integration for image understanding
6. **State Persistence**: Conversation history and agent state across sessions
7. **Three-Tier Design**: Clear separation of UI, API, and business logic

The system's key strength is its ability to unify direct LLM chat, RAG-enhanced responses, and agent-based tool calling under a single, OpenAI-compatible interface while maintaining extensibility through its plugin-based architecture.

---

# Page: Chat System Core

# Chat System Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/install/README_text2sql.md](docs/install/README_text2sql.md)
- [libs/chatchat-server/chatchat/server/agent/tools_factory/search_local_knowledgebase.py](libs/chatchat-server/chatchat/server/agent/tools_factory/search_local_knowledgebase.py)
- [libs/chatchat-server/chatchat/server/agent/tools_factory/text2image.py](libs/chatchat-server/chatchat/server/agent/tools_factory/text2image.py)
- [libs/chatchat-server/chatchat/server/agent/tools_factory/text2sql.py](libs/chatchat-server/chatchat/server/agent/tools_factory/text2sql.py)
- [libs/chatchat-server/chatchat/server/api_server/chat_routes.py](libs/chatchat-server/chatchat/server/api_server/chat_routes.py)
- [libs/chatchat-server/chatchat/server/chat/chat.py](libs/chatchat-server/chatchat/server/chat/chat.py)
- [libs/chatchat-server/chatchat/server/utils.py](libs/chatchat-server/chatchat/server/utils.py)
- [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py](libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py)
- [libs/chatchat-server/langchain_chatchat/agent_toolkits/all_tools/tool.py](libs/chatchat-server/langchain_chatchat/agent_toolkits/all_tools/tool.py)

</details>



## Purpose and Scope

This document covers the core chat system implementation in Langchain-Chatchat, focusing on the `chat()` function, model instantiation, agent chain construction, conversation history management, and response streaming mechanics. This is the central orchestration layer that integrates LLM models, tools, and conversation state.

For information about:
- WebUI interaction and user interface components, see [WebUI and User Interface](#6.2)
- Server-Sent Events and incremental update handling, see [Streaming and Event Processing](#6.3)
- Vision models and file handling, see [Multimodal Support](#6.4)
- Agent types and tool execution details, see [Agent and Tool System](#4)

---

## Architecture Overview

The chat system follows a three-phase execution model: initialization (model and chain creation), invocation (agent execution), and streaming (event processing and response delivery).

```mermaid
graph TB
    subgraph "Phase 1: Initialization"
        ChatFunc["chat()<br/>chat.py:134"]
        CreateModels["create_models_from_config()<br/>chat.py:43"]
        CreateChains["create_models_chains()<br/>chat.py:76"]
        FilterMsg["filter_message()<br/>message_repository"]
    end
    
    subgraph "Phase 2: Model Construction"
        ActionModel["ChatPlatformAI<br/>action_model"]
        LLMModel["ChatOpenAI<br/>llm_model"]
        GetTools["get_tool()<br/>utils.py:960"]
    end
    
    subgraph "Phase 3: Chain Assembly"
        PTR["PlatformToolsRunnable.create_agent_executor()<br/>Agent orchestrator"]
        History["History from DB<br/>List[Dict]"]
        IntermediateSteps["Intermediate Steps<br/>Deserialized actions"]
        MCPConn["MCP Connections<br/>External tools"]
    end
    
    subgraph "Phase 4: Execution & Streaming"
        Invoke["full_chain.invoke({'input': query})"]
        AsyncIter["Async Iterator<br/>Yields events"]
        Events["PlatformToolsAction<br/>PlatformToolsFinish<br/>PlatformToolsLLMStatus"]
        Output["OpenAIChatOutput<br/>SSE chunks"]
    end
    
    subgraph "Phase 5: Persistence"
        AddMsg["add_message_to_db()<br/>message_repository"]
        UpdateMsg["update_message()<br/>Save intermediate steps"]
    end
    
    ChatFunc --> CreateModels
    ChatFunc --> CreateChains
    ChatFunc --> GetTools
    
    CreateModels --> ActionModel
    CreateModels --> LLMModel
    
    CreateChains --> FilterMsg
    FilterMsg --> History
    FilterMsg --> IntermediateSteps
    CreateChains --> MCPConn
    CreateChains --> PTR
    
    ActionModel --> PTR
    LLMModel --> PTR
    GetTools --> PTR
    History --> PTR
    IntermediateSteps --> PTR
    MCPConn --> PTR
    
    PTR --> Invoke
    Invoke --> AsyncIter
    AsyncIter --> Events
    Events --> Output
    
    ChatFunc --> AddMsg
    Output --> UpdateMsg
    
    style ChatFunc fill:#fff
    style PTR fill:#fff
    style Invoke fill:#fff
```

**Sources:** [chatchat/server/chat/chat.py:1-319]()

---

## Core Function: chat()

The `chat()` function in [chatchat/server/chat/chat.py:134-319]() is the primary entry point for agent-based conversations. It orchestrates model creation, chain construction, execution, and response streaming.

### Function Signature

```python
async def chat(
    query: str,
    metadata: dict = {},
    conversation_id: str = "",
    message_id: str = None,
    history_len: int = -1,
    stream: bool = True,
    chat_model_config: dict = {},
    tool_config: dict = {},
    use_mcp: bool = False,
    max_tokens: int = None,
)
```

### Parameter Definitions

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `query` | `str` | User's natural language input | Required |
| `metadata` | `dict` | Attachments (images, files, etc.) | `{}` |
| `conversation_id` | `str` | Unique conversation identifier for history retrieval | `""` |
| `message_id` | `str` | Database message ID for updates | `None` |
| `history_len` | `int` | Number of historical messages to retrieve from DB | `-1` (all) |
| `stream` | `bool` | Enable Server-Sent Events streaming | `True` |
| `chat_model_config` | `dict` | Per-model configuration overrides | `{}` |
| `tool_config` | `dict` | Tool-specific configurations | `{}` |
| `use_mcp` | `bool` | Enable Model Context Protocol tools | `False` |
| `max_tokens` | `int` | Maximum tokens for LLM response | `None` |

### Execution Flow

```mermaid
sequenceDiagram
    participant API as chat_routes.py
    participant Chat as chat()
    participant Models as create_models_from_config()
    participant Chains as create_models_chains()
    participant DB as Message Repository
    participant Agent as PlatformToolsRunnable
    participant Stream as chat_iterator_event()
    
    API->>Chat: Invoke with query
    Chat->>Models: Create LLM instances
    Models-->>Chat: action_model, llm_model
    
    Chat->>Chains: Setup agent executor
    Chains->>DB: filter_message(conversation_id)
    DB-->>Chains: history + intermediate_steps
    Chains->>Agent: create_agent_executor()
    Agent-->>Chains: full_chain
    
    Chat->>DB: add_message_to_db(query)
    DB-->>Chat: message_id
    
    Chat->>Stream: Start async iteration
    Stream->>Agent: full_chain.invoke()
    
    loop Event Processing
        Agent-->>Stream: PlatformToolsAction
        Stream-->>API: OpenAIChatOutput chunk
        Agent-->>Stream: PlatformToolsActionToolStart
        Stream-->>API: OpenAIChatOutput chunk
        Agent-->>Stream: PlatformToolsActionToolEnd
        Stream-->>API: OpenAIChatOutput chunk
        Agent-->>Stream: PlatformToolsLLMStatus
        Stream-->>API: OpenAIChatOutput chunk
    end
    
    Stream->>DB: update_message(response, intermediate_steps)
    Stream-->>API: Complete
```

**Sources:** [chatchat/server/chat/chat.py:134-319](), [chatchat/server/api_server/chat_routes.py:45-125]()

---

## Model Creation and Configuration

The `create_models_from_config()` function in [chatchat/server/chat/chat.py:43-73]() instantiates LLM models based on configuration dictionaries. It supports multiple model types with different roles in the conversation pipeline.

### Model Types

```mermaid
graph LR
    Config["chat_model_config<br/>Dict[str, Dict]"]
    
    subgraph "Model Types"
        ActionModel["action_model<br/>ChatPlatformAI"]
        LLMModel["llm_model<br/>ChatOpenAI"]
        OtherModels["Other model types<br/>(extensible)"]
    end
    
    subgraph "Configuration"
        ModelName["model_name<br/>from config or default"]
        Temperature["temperature<br/>0.0-1.0"]
        MaxTokens["max_tokens<br/>API parameter or config"]
        Callbacks["callbacks<br/>Optional handlers"]
        Streaming["streaming<br/>bool"]
    end
    
    subgraph "Factory Functions"
        GetChatPlatform["get_ChatPlatformAIParams()<br/>utils.py:270"]
        GetChatOpenAI["get_ChatOpenAI()<br/>utils.py:226"]
    end
    
    Config --> ActionModel
    Config --> LLMModel
    Config --> OtherModels
    
    ModelName --> GetChatPlatform
    Temperature --> GetChatPlatform
    MaxTokens --> GetChatPlatform
    GetChatPlatform --> ActionModel
    
    ModelName --> GetChatOpenAI
    Temperature --> GetChatOpenAI
    MaxTokens --> GetChatOpenAI
    Callbacks --> GetChatOpenAI
    Streaming --> GetChatOpenAI
    GetChatOpenAI --> LLMModel
```

### Implementation Details

The function iterates through model types defined in `Settings.model_settings.LLM_MODEL_CONFIG`:

```python
# From chat.py:43-73
for model_type, params in configs.items():
    model_name = params.get("model", "").strip() or get_default_llm()
    
    if model_type == "action_model":
        llm_params = get_ChatPlatformAIParams(
            model_name=model_name,
            temperature=params.get("temperature", 0.5),
            max_tokens=max_tokens_value,
        )
        model_instance = ChatPlatformAI(**llm_params)
    else:
        model_instance = get_ChatOpenAI(
            model_name=model_name,
            temperature=params.get("temperature", 0.5),
            max_tokens=max_tokens_value,
            callbacks=callbacks,
            streaming=stream,
            local_wrap=True,
        )
```

**Key Distinctions:**

- **action_model**: Uses `ChatPlatformAI` for agent decision-making and tool calling
- **llm_model**: Uses `ChatOpenAI` for text generation with streaming support
- **local_wrap=True**: Routes requests through local API wrapper at `/v1` endpoint

### Prompt Template Association

Each model type is paired with a prompt template from [chatchat/server/utils.py:702-710]():

```python
prompt_name = params.get("prompt_name", "default")
prompt_template = get_prompt_template(type=model_type, name=prompt_name)
prompts[model_type] = prompt_template
```

**Sources:** [chatchat/server/chat/chat.py:43-73](), [chatchat/server/utils.py:226-267](), [chatchat/server/utils.py:270-307]()

---

## Chain Construction and Agent Setup

The `create_models_chains()` function in [chatchat/server/chat/chat.py:76-131]() assembles the agent executor with conversation history, intermediate steps, and tool connections.

### History Retrieval and Reconstruction

```mermaid
graph TB
    FilterMsg["filter_message()<br/>conversation_id, limit"]
    DBMessages["List[Message]<br/>Ordered by timestamp DESC"]
    Reverse["Reverse to chronological order"]
    
    subgraph "Message Processing"
        UserMsg["{'role': 'user', 'content': query}"]
        AssistantMsg["{'role': 'assistant', 'content': response}"]
        History["history: List[Dict]"]
    end
    
    subgraph "Intermediate Steps"
        LastMsg["messages[-1]"]
        Metadata["metadata.get('intermediate_steps')"]
        Deserialize["loads()<br/>Reconstruct AgentAction objects"]
        IntSteps["intermediate_steps: List[Tuple]"]
    end
    
    FilterMsg --> DBMessages
    DBMessages --> Reverse
    
    Reverse --> UserMsg
    Reverse --> AssistantMsg
    UserMsg --> History
    AssistantMsg --> History
    
    Reverse --> LastMsg
    LastMsg --> Metadata
    Metadata --> Deserialize
    Deserialize --> IntSteps
```

**Implementation from [chat.py:81-91]():**

```python
messages = filter_message(conversation_id=conversation_id, limit=history_len)
messages = list(reversed(messages))  # DB returns DESC, convert to ASC
history: List[Union[List, Tuple]] = []

for message in messages:
    history.append({"role": "user", "content": message["query"]}) 
    history.append({"role": "assistant", "content": message["response"]})

intermediate_steps = loads(
    messages[-1].get("metadata", {}).get("intermediate_steps"), 
    valid_namespaces=["langchain_chatchat", "agent_toolkits", "all_tools", "tool"]
) if len(messages) > 0 and messages[-1].get("metadata") is not None else []
```

### MCP Connection Configuration

When `use_mcp=True`, the function transforms database MCP connection records into the format expected by `PlatformToolsRunnable`:

```python
# From chat.py:94-117
connections = get_enabled_mcp_connections()
mcp_connections = {}

for conn in connections:
    if conn["transport"] == "stdio":
        mcp_connections[conn["server_name"]] = {
            "transport": "stdio",
            "command": conn["config"].get("command", conn["args"][0]),
            "args": conn["args"][1:],
            "env": conn["env"],
            "encoding": "utf-8",
        }
    elif conn["transport"] == "sse":
        mcp_connections[conn["server_name"]] = {
            "transport": "sse",
            "url": conn["config"].get("url", ""),
            "headers": conn["config"].get("headers", {}),
            "timeout": conn.get("timeout", 30.0),
        }
```

### Agent Executor Creation

```mermaid
graph LR
    PTR["PlatformToolsRunnable.create_agent_executor()"]
    
    subgraph "Required Inputs"
        AgentType["agent_type='platform-knowledge-mode'"]
        Registry["agents_registry<br/>Factory function"]
        LLM["llm: action_model"]
        Tools["tools: List[BaseTool]"]
        History["history: List[Dict]"]
        IntSteps["intermediate_steps<br/>Deserialized"]
        MCPConns["mcp_connections<br/>Dict[str, Dict]"]
    end
    
    subgraph "Output"
        AgentEx["agent_executor<br/>PlatformToolsRunnable"]
        FullChain["full_chain<br/>{'chat_input': lambda} | agent_executor"]
    end
    
    AgentType --> PTR
    Registry --> PTR
    LLM --> PTR
    Tools --> PTR
    History --> PTR
    IntSteps --> PTR
    MCPConns --> PTR
    
    PTR --> AgentEx
    AgentEx --> FullChain
```

The chain is constructed with an input mapper at [chat.py:129]():

```python
full_chain = {"chat_input": lambda x: x["input"]} | agent_executor
```

This allows invocation with a simple dictionary: `full_chain.invoke({"input": query})`.

**Sources:** [chatchat/server/chat/chat.py:76-131](), [chatchat/server/db/repository/message_repository.py](), [chatchat/server/db/repository/mcp_connection_repository.py]()

---

## History Management

Conversation history is persisted in a relational database and synchronized with the agent executor's state throughout the conversation lifecycle.

### Database Schema Integration

```mermaid
graph TB
    subgraph "Message Table"
        ID["id: str (UUID)"]
        ConvID["conversation_id: str"]
        ChatType["chat_type: str"]
        Query["query: str"]
        Response["response: str"]
        Metadata["metadata: JSON<br/>{'intermediate_steps': str}"]
        CreateTime["create_time: datetime"]
    end
    
    subgraph "Write Operations"
        AddMsg["add_message_to_db()<br/>repository.py"]
        UpdateMsg["update_message()<br/>repository.py"]
    end
    
    subgraph "Read Operations"
        FilterMsg["filter_message()<br/>conversation_id, limit"]
    end
    
    subgraph "Serialization"
        Dumps["dumps()<br/>langchain.core.load"]
        Loads["loads()<br/>langchain.core.load"]
    end
    
    AddMsg -->|"Insert"| ConvID
    AddMsg -->|"Insert"| Query
    FilterMsg -->|"SELECT"| ConvID
    FilterMsg -->|"ORDER BY create_time DESC"| CreateTime
    
    UpdateMsg -->|"UPDATE"| Response
    UpdateMsg -->|"UPDATE"| Metadata
    
    Dumps -->|"Serialize"| Metadata
    Loads -->|"Deserialize"| Metadata
```

### Message Lifecycle

**1. Pre-Execution: Add Query** [chat.py:181-185]()

```python
message_id = add_message_to_db(
    chat_type="llm_chat",
    query=query,
    conversation_id=conversation_id,
)
```

**2. Post-Execution: Update Response** [chat.py:277-285]()

```python
string_intermediate_steps = dumps(agent_executor.intermediate_steps, pretty=True)

update_message(
    message_id, 
    agent_executor.history[-1].get("content"),
    metadata = {
        "intermediate_steps": string_intermediate_steps
    }
)
```

### Intermediate Steps Serialization

Intermediate steps are serialized to JSON strings using LangChain's `dumps()` function, which preserves the full object hierarchy including:

- `AgentAction` objects with tool name, tool input, and log
- `AgentFinish` objects with return values
- Custom action types (e.g., `PlatformToolsAction`)

The `valid_namespaces` parameter in `loads()` [chat.py:91]() ensures that custom classes can be deserialized:

```python
valid_namespaces=["langchain_chatchat", "agent_toolkits", "all_tools", "tool"]
```

**Sources:** [chatchat/server/chat/chat.py:181-185](), [chatchat/server/chat/chat.py:277-285](), [chatchat/server/db/repository/__init__.py]()

---

## Response Streaming

The streaming system uses an async generator `chat_iterator_event()` that yields `OpenAIChatOutput` objects as Server-Sent Events. This enables real-time updates to the client as the agent processes the request.

### Event Type Processing

```mermaid
graph TB
    AsyncIter["async for item in chat_iterator"]
    
    subgraph "Event Types"
        PTAction["PlatformToolsAction<br/>Tool decision made"]
        PTToolStart["PlatformToolsActionToolStart<br/>Tool execution begins"]
        PTToolEnd["PlatformToolsActionToolEnd<br/>Tool execution completes"]
        PTFinish["PlatformToolsFinish<br/>Final answer ready"]
        PTLLMStatus["PlatformToolsLLMStatus<br/>LLM token generation"]
    end
    
    subgraph "Output Construction"
        Data["data: Dict<br/>status, text, tool_calls, message_type"]
        ToolCall["tool_call: Dict<br/>id, type, function, tool_output"]
        OpenAIOut["OpenAIChatOutput<br/>SSE-compatible format"]
    end
    
    subgraph "Client Delivery"
        JSONDump["model_dump_json()"]
        SSE["Server-Sent Event"]
    end
    
    AsyncIter --> PTAction
    AsyncIter --> PTToolStart
    AsyncIter --> PTToolEnd
    AsyncIter --> PTFinish
    AsyncIter --> PTLLMStatus
    
    PTAction --> Data
    PTToolStart --> Data
    PTToolEnd --> Data
    PTFinish --> Data
    PTLLMStatus --> Data
    
    Data --> ToolCall
    ToolCall --> OpenAIOut
    OpenAIOut --> JSONDump
    JSONDump --> SSE
```

### Event Type Handler Matrix

| Event Type | Status | Action Performed | Data Extracted |
|------------|--------|------------------|----------------|
| `PlatformToolsAction` | `tool_start` | Log tool selection | `tool`, `tool_input`, `run_id`, `log` |
| `PlatformToolsActionToolStart` | `tool_start` | Begin tool execution | `tool`, `tool_input`, `run_id` |
| `PlatformToolsActionToolEnd` | `tool_end` | Complete tool execution | `tool_output`, `is_error` |
| `PlatformToolsFinish` | `agent_finish` | Return final answer | `output`, `message_type` |
| `PlatformToolsLLMStatus` | `llm_start`/`llm_new_token`/`llm_end` | Stream LLM tokens | `text` |

### Implementation Example: Tool End Event

From [chat.py:244-258]():

```python
elif isinstance(item, PlatformToolsActionToolEnd):
    logger.info("PlatformToolsActionToolEnd:" + str(item.to_json()))
    last_tool.update(
        tool_output=item.tool_output,
        is_error=False,
    )
    data["tool_calls"] = [last_tool]
    
    last_tool = {}
    try:
        tool_output = json.loads(item.tool_output)
        if message_type := tool_output.get("message_type"):
            data["message_type"] = message_type
    except:
        ...
```

### OpenAIChatOutput Construction

Each event is transformed into an OpenAI-compatible response format at [chat.py:263-274]():

```python
ret = OpenAIChatOutput(
    id=f"chat{uuid.uuid4()}",
    object="chat.completion.chunk",
    content=data.get("text", ""),
    role="assistant",
    tool_calls=data["tool_calls"],
    model=models["llm_model"].model_name,
    status=data["status"],
    message_type=data["message_type"],
    message_id=message_id,
    class_name=item.class_name()
)
yield ret.model_dump_json()
```

### Non-Streaming Mode

When `stream=False`, the function accumulates all chunks in memory before returning a single response [chat.py:295-318]():

```python
ret = OpenAIChatOutput(
    id=f"chat{uuid.uuid4()}",
    object="chat.completion",
    content="",
    role="assistant",
    finish_reason="stop",
    tool_calls=[],
    status=AgentStatus.agent_finish,
    message_type=MsgType.TEXT,
    message_id=message_id,
)

async for chunk in chat_iterator_event():
    data = json.loads(chunk)
    if text := data["choices"][0]["delta"]["content"]:
        ret.content += text
    if data["status"] == AgentStatus.tool_end:
        ret.tool_calls += data["choices"][0]["delta"]["tool_calls"]
```

**Sources:** [chatchat/server/chat/chat.py:148-293](), [chatchat/server/api_server/api_schemas.py](), [langchain_chatchat/agents/platform_tools.py]()

---

## API Integration

The chat system exposes an OpenAI-compatible `/chat/completions` endpoint that serves as the unified interface for all chat interactions.

### Endpoint Implementation

From [chatchat/server/api_server/chat_routes.py:45-125]():

```python
@chat_router.post("/chat/chat/completions", summary="兼容 openai 的统一 chat 接口")
async def chat_completions(
    request: Request,
    body: OpenAIChatInput,
) -> Dict:
```

### Request Flow Diagram

```mermaid
sequenceDiagram
    participant Client as OpenAI SDK Client
    participant Endpoint as /chat/completions
    participant Validation as Request Validation
    participant ToolConv as Tool Conversion
    participant DB as add_message_to_db()
    participant ChatFunc as chat()
    
    Client->>Endpoint: POST with OpenAIChatInput
    Endpoint->>Validation: Check max_tokens, model
    Validation->>Validation: Apply Settings.MAX_TOKENS if null
    
    Endpoint->>ToolConv: Convert tool names to configs
    
    alt Tools provided as strings
        ToolConv->>ToolConv: get_tool(name)
        ToolConv->>ToolConv: Build function schema
    end
    
    Endpoint->>DB: Store initial message
    DB-->>Endpoint: message_id
    
    Endpoint->>ChatFunc: Invoke with params
    ChatFunc-->>Endpoint: EventSourceResponse or Dict
    Endpoint-->>Client: SSE stream or JSON
```

### Tool Name Resolution

The endpoint supports passing tool names as strings, which are automatically resolved to full tool configurations:

```python
# From chat_routes.py:74-89
if isinstance(body.tool_choice, str):
    if t := get_tool(body.tool_choice):
        body.tool_choice = {"function": {"name": t.name}, "type": "function"}

if isinstance(body.tools, list):
    for i in range(len(body.tools)):
        if isinstance(body.tools[i], str):
            if t := get_tool(body.tools[i]):
                body.tools[i] = {
                    "type": "function",
                    "function": {
                        "name": t.name,
                        "description": t.description,
                        "parameters": t.args,
                    },
                }
```

### Extra Body Parameters

Additional parameters are passed via `extra_body` in the OpenAI client and extracted from `body.model_extra`:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `conversation_id` | `str` | Link message to conversation history |
| `metadata` | `dict` | Attachments (images, files) |
| `chat_model_config` | `dict` | Override model configurations |
| `tool_input` | `dict` | Pre-filled tool parameters |
| `use_mcp` | `bool` | Enable MCP tool integration |

### WebUI Integration

The WebUI in [dialogue.py:394-434]() creates an OpenAI client pointing to the local endpoint:

```python
client = openai.Client(base_url=f"{api_address()}/chat", api_key="NONE", timeout=100000)

params = dict(
    messages=messages,
    model=llm_model,
    stream=stream,
    extra_body=dict(
        metadata=files_upload,
        chat_model_config=chat_model_config,
        conversation_id=conversation_id,
        tool_input=tool_input,
        upload_image=upload_image,
        use_mcp=use_mcp,
    ),
)

if tools:
    params["tools"] = tools
if tool_choice:
    params["tool_choice"] = tool_choice
```

**Sources:** [chatchat/server/api_server/chat_routes.py:45-125](), [chatchat/webui_pages/dialogue/dialogue.py:394-434]()

---

## Integration with Tool System

The chat system integrates with the tool framework to enable agent-based function calling. Tools are retrieved dynamically and filtered based on user selection.

### Tool Loading and Filtering

```mermaid
graph LR
    GetTool["get_tool()<br/>utils.py:960"]
    Registry["tools_registry._TOOLS_REGISTRY"]
    ToolsList["all_tools: List[BaseTool]"]
    
    subgraph "Tool Configuration"
        ToolConfig["tool_config: Dict[str, Dict]"]
        ToolSettings["Settings.tool_settings"]
        GetToolConfig["get_tool_config(name)"]
    end
    
    subgraph "Filtering"
        Selected["tools = [tool for tool<br/>if tool.name in tool_config]"]
        CopyCallbacks["t.copy(update={'callbacks': callbacks})"]
    end
    
    GetTool --> Registry
    Registry --> ToolsList
    
    ToolConfig --> GetToolConfig
    GetToolConfig --> ToolSettings
    
    ToolsList --> Selected
    ToolConfig --> Selected
    Selected --> CopyCallbacks
```

From [chat.py:168-170]():

```python
all_tools = get_tool().values()
tools = [tool for tool in all_tools if tool.name in tool_config]
tools = [t.copy(update={"callbacks": callbacks}) for t in tools]
```

### Tool Registration

Tools are registered using the `@regist_tool` decorator. Examples:

**Knowledge Base Search** [search_local_knowledgebase.py:37-48]():

```python
@regist_tool(description=template_knowledge, title="本地知识库")
def search_local_knowledgebase(
    database: str = Field(description="Database for Knowledge Search"),
    query: str = Field(description="Query for Knowledge Search"),
):
    tool_config = get_tool_config("search_local_knowledgebase")
    ret = search_knowledgebase(query=query, database=database, config=tool_config)
    return BaseToolOutput(ret, format=format_context)
```

**Text to SQL** [text2sql.py:136-144]():

```python
@regist_tool(title="数据库对话")
def text2sql(
    query: str = Field(description="Natural language that you want to chat with database"),
):
    tool_config = get_tool_config("text2sql")
    return BaseToolOutput(query_database(query=query, config=tool_config))
```

**Text to Image** [text2image.py:20-67]():

```python
@regist_tool(title="文本生成图片工具", return_direct=True)
def text2images(
    prompt: str = Field(description="用户的描述"),
    n: int = Field(1, description="需生成图片的数量"),
    size: Literal["1024x1024", ...] = Field(description="图片尺寸"),
):
    # ... generate images using OpenAI client
    return BaseToolOutput(
        {"message_type": MsgType.IMAGE, "images": images}, format="json"
    )
```

### Tool Output Format

Tools return `BaseToolOutput` objects that support dual representation:

- **String representation** for LLM consumption (via `__str__()`)
- **Structured data** for programmatic access (via `data` attribute)

From [tool.py:45-82]():

```python
class BaseToolOutput(Serializable):
    data: Any
    format: str = None
    
    def __str__(self) -> str:
        if self.format == "json":
            return json.dumps(self.data, ensure_ascii=False, indent=2)
        elif hasattr(self, "_format_callable") and callable(self._format_callable):
            return self._format_callable(self)
        else:
            return str(self.data)
```

**Sources:** [chatchat/server/chat/chat.py:168-170](), [chatchat/server/utils.py:960-973](), [chatchat/server/agent/tools_factory/tools_registry.py](), [langchain_chatchat/agent_toolkits/all_tools/tool.py:45-82]()

---

## Error Handling and Edge Cases

The chat system implements comprehensive error handling to ensure graceful degradation and informative error messages.

### Exception Handling in Streaming

From [chat.py:287-293]():

```python
except asyncio.exceptions.CancelledError:
    logger.warning("streaming progress has been interrupted by user.")
    return
except Exception as e:
    logger.error(f"error in chat: {e}")
    yield {"data": json.dumps({"error": str(e)})}
    return
```

### Callback Integration

The system supports Langfuse for observability when environment variables are configured [chat.py:153-163]():

```python
langfuse_secret_key = os.environ.get("LANGFUSE_SECRET_KEY")
langfuse_public_key = os.environ.get("LANGFUSE_PUBLIC_KEY")
langfuse_host = os.environ.get("LANGFUSE_HOST")

if langfuse_secret_key and langfuse_public_key and langfuse_host:
    from langfuse import Langfuse
    from langfuse.callback import CallbackHandler
    
    langfuse_handler = CallbackHandler()
    callbacks.append(langfuse_handler)
```

### Max Tokens Configuration Priority

From [chat_routes.py:66-67]():

```python
if body.max_tokens in [None, 0]:
    body.max_tokens = Settings.model_settings.MAX_TOKENS
```

Priority order:
1. Explicit request parameter (`body.max_tokens`)
2. Global settings (`Settings.model_settings.MAX_TOKENS`)
3. Per-model configuration in `chat_model_config`

### Database Error Handling

From [chat_routes.py:93-105]():

```python
try:
    message_id = (
        add_message_to_db(
            chat_type="agent_chat",
            query=body.messages[-1]["content"],
            conversation_id=conversation_id,
        )
        if conversation_id
        else None
    )
except Exception as e:
    logger.warning(f"failed to add message to db: {e}")
    message_id = None
```

**Sources:** [chatchat/server/chat/chat.py:153-163](), [chatchat/server/chat/chat.py:287-293](), [chatchat/server/api_server/chat_routes.py:66-67](), [chatchat/server/api_server/chat_routes.py:93-105]()

---

## Summary

The Chat System Core orchestrates the complete lifecycle of agent-based conversations:

1. **Initialization**: Models and prompts are created from configuration
2. **History Retrieval**: Conversation context is loaded from the database
3. **Chain Assembly**: Agent executor is constructed with tools and MCP connections
4. **Execution**: The agent processes the query through a reasoning loop
5. **Streaming**: Events are transformed into OpenAI-compatible SSE chunks
6. **Persistence**: Final response and intermediate steps are saved to the database

The system maintains compatibility with OpenAI's API specification while providing extensions for tool calling, MCP integration, and conversation persistence. The streaming architecture enables real-time user feedback as the agent executes tools and generates responses.

---

# Page: WebUI and User Interface

# WebUI and User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/install/README_text2sql.md](docs/install/README_text2sql.md)
- [libs/chatchat-server/chatchat/server/agent/tools_factory/search_local_knowledgebase.py](libs/chatchat-server/chatchat/server/agent/tools_factory/search_local_knowledgebase.py)
- [libs/chatchat-server/chatchat/server/agent/tools_factory/text2image.py](libs/chatchat-server/chatchat/server/agent/tools_factory/text2image.py)
- [libs/chatchat-server/chatchat/server/agent/tools_factory/text2sql.py](libs/chatchat-server/chatchat/server/agent/tools_factory/text2sql.py)
- [libs/chatchat-server/chatchat/server/api_server/api_schemas.py](libs/chatchat-server/chatchat/server/api_server/api_schemas.py)
- [libs/chatchat-server/chatchat/server/api_server/chat_routes.py](libs/chatchat-server/chatchat/server/api_server/chat_routes.py)
- [libs/chatchat-server/chatchat/server/api_server/mcp_routes.py](libs/chatchat-server/chatchat/server/api_server/mcp_routes.py)
- [libs/chatchat-server/chatchat/server/api_server/server_app.py](libs/chatchat-server/chatchat/server/api_server/server_app.py)
- [libs/chatchat-server/chatchat/server/chat/chat.py](libs/chatchat-server/chatchat/server/chat/chat.py)
- [libs/chatchat-server/chatchat/server/db/models/mcp_connection_model.py](libs/chatchat-server/chatchat/server/db/models/mcp_connection_model.py)
- [libs/chatchat-server/chatchat/server/db/repository/mcp_connection_repository.py](libs/chatchat-server/chatchat/server/db/repository/mcp_connection_repository.py)
- [libs/chatchat-server/chatchat/server/knowledge_base/migrate.py](libs/chatchat-server/chatchat/server/knowledge_base/migrate.py)
- [libs/chatchat-server/chatchat/server/utils.py](libs/chatchat-server/chatchat/server/utils.py)
- [libs/chatchat-server/chatchat/webui.py](libs/chatchat-server/chatchat/webui.py)
- [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py](libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py)
- [libs/chatchat-server/chatchat/webui_pages/mcp/__init__.py](libs/chatchat-server/chatchat/webui_pages/mcp/__init__.py)
- [libs/chatchat-server/chatchat/webui_pages/mcp/dialogue.py](libs/chatchat-server/chatchat/webui_pages/mcp/dialogue.py)
- [libs/chatchat-server/chatchat/webui_pages/utils.py](libs/chatchat-server/chatchat/webui_pages/utils.py)
- [libs/chatchat-server/langchain_chatchat/agent_toolkits/all_tools/tool.py](libs/chatchat-server/langchain_chatchat/agent_toolkits/all_tools/tool.py)

</details>



This page documents the **Streamlit-based WebUI** that provides the user-facing interface for Langchain-Chatchat. It covers the page structure, session management, chat interactions, tool selection, and API communication patterns.

For the API Server that the WebUI communicates with, see [Chat System Core](#6.1). For streaming response handling, see [Streaming and Event Processing](#6.3). For multimodal capabilities, see [Multimodal Support](#6.4).

---

## WebUI Architecture Overview

The WebUI is built on **Streamlit** and runs on port 8501 by default. It provides a multi-page interface with sidebar navigation and communicates with the FastAPI backend through the `ApiRequest` class using OpenAI SDK conventions.

```mermaid
graph TB
    subgraph "Streamlit WebUI Layer"
        Entry["webui.py<br/>Main Entry Point<br/>Port 8501"]
        
        subgraph "Page Modules"
            DialoguePage["dialogue_page()<br/>Multi-function Chat"]
            KBChat["kb_chat()<br/>RAG Dialogue"]
            KBPage["knowledge_base_page()<br/>KB Management"]
            MCPPage["mcp_management_page()<br/>MCP Configuration"]
        end
        
        subgraph "UI Components"
            ChatBox["ChatBox<br/>streamlit-chatbox<br/>Message Display"]
            SessionState["st.session_state<br/>Conversation Context"]
            Sidebar["st.sidebar<br/>Tool Selection & Settings"]
        end
    end
    
    subgraph "API Communication"
        ApiRequest["ApiRequest<br/>webui_pages/utils.py<br/>HTTP Client Wrapper"]
        OpenAIClient["openai.Client<br/>OpenAI SDK<br/>Points to Local API"]
    end
    
    subgraph "Backend API Server"
        ChatAPI["/chat/completions<br/>FastAPI Endpoint<br/>Port 7861"]
        MCPAPI["/api/v1/mcp_connections<br/>MCP Routes"]
        KBAPI["/knowledge_base/*<br/>KB Routes"]
    end
    
    Entry --> DialoguePage
    Entry --> KBChat
    Entry --> KBPage
    Entry --> MCPPage
    
    DialoguePage --> ChatBox
    DialoguePage --> SessionState
    DialoguePage --> Sidebar
    
    DialoguePage --> OpenAIClient
    MCPPage --> ApiRequest
    KBPage --> ApiRequest
    
    OpenAIClient --> ChatAPI
    ApiRequest --> MCPAPI
    ApiRequest --> KBAPI
    
    style Entry fill:#e1f5ff
    style ChatBox fill:#fff4e1
    style ApiRequest fill:#ffe1e1
```

**Sources:** [libs/chatchat-server/chatchat/webui.py:1-78](), [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:1-586](), [libs/chatchat-server/chatchat/webui_pages/utils.py:25-46]()

---

## Main Entry Point

The application entry point is `webui.py`, which sets up the Streamlit page configuration and renders the selected page based on sidebar navigation.

### Page Structure

```mermaid
graph LR
    subgraph "webui.py Main"
        Config["st.set_page_config()<br/>Title, Icon, Layout"]
        Sidebar["Sidebar Menu<br/>sac.menu()"]
        Router["Page Router<br/>if/elif Conditions"]
    end
    
    subgraph "Page Functions"
        P1["dialogue_page(api, is_lite)"]
        P2["kb_chat(api)"]
        P3["knowledge_base_page(api, is_lite)"]
        P4["mcp_management_page(api)"]
    end
    
    Config --> Sidebar
    Sidebar --> Router
    Router --> P1
    Router --> P2
    Router --> P3
    Router --> P4
```

**Key Components:**
- **sac.menu**: Streamlit Ant Design Components menu for navigation
- **ApiRequest instance**: Created with `api_address()` as base URL
- **Page selection**: Stored in `st.session_state["selected_page"]`
- **Version display**: Shows `__version__` in sidebar

**Navigation Menu:**
```python
selected_page = sac.menu([
    sac.MenuItem("多功能对话", icon="chat"),          # Multi-function dialogue
    sac.MenuItem("RAG 对话", icon="database"),       # RAG dialogue  
    sac.MenuItem("知识库管理", icon="hdd-stack"),    # KB management
    sac.MenuItem("MCP 管理", icon="hdd-stack"),      # MCP management
], key="selected_page", open_index=0)
```

**Sources:** [libs/chatchat-server/chatchat/webui.py:16-78]()

---

## Dialogue Page Implementation

The `dialogue_page()` function implements the main chat interface with tool selection, model configuration, and conversation management.

### Dialogue Page Components

```mermaid
graph TB
    subgraph "dialogue_page Function"
        Context["ChatBox Context<br/>ctx = chat_box.context"]
        SessionInit["Session Initialization<br/>cur_conv_name, llm_model"]
        
        subgraph "Sidebar Configuration"
            Tab1["Tab 1: Tool Settings<br/>use_agent checkbox<br/>Tool selection"]
            Tab2["Tab 2: Conversation Settings<br/>Conversation list<br/>Add/Delete/Rename"]
            ImageUpload["Image Upload<br/>st.file_uploader<br/>paste_image_button"]
        end
        
        subgraph "Main Chat Area"
            History["chat_box.output_messages()<br/>Display Message History"]
            Input["st.chat_input()<br/>User Input Field"]
            Buttons["Model Config Button<br/>Clear Conversation Button"]
        end
        
        subgraph "Message Flow"
            UserSay["chat_box.user_say(prompt)"]
            AIThinking["chat_box.ai_say('正在思考...')"]
            StreamResp["OpenAI Stream Response<br/>Update Messages"]
        end
    end
    
    Context --> SessionInit
    SessionInit --> Tab1
    SessionInit --> Tab2
    Tab1 --> ImageUpload
    
    History --> Input
    Input --> UserSay
    UserSay --> AIThinking
    AIThinking --> StreamResp
    
    style Context fill:#f0fff0
    style Tab1 fill:#fff4e1
    style StreamResp fill:#ffe1e1
```

**Sources:** [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:149-586]()

### Session State Management

The dialogue page uses two layers of state management:

1. **ChatBox Context** (`chat_box.context`): Persists across conversation switches
2. **Streamlit Session State** (`st.session_state`): UI-specific state

**Session Save/Restore Pattern:**

```python
def save_session(conv_name: str = None):
    """save session state to chat context"""
    chat_box.context_from_session(
        conv_name, exclude=["selected_page", "prompt", "cur_conv_name", "upload_image"]
    )

def restore_session(conv_name: str = None):
    """restore session state from chat context"""
    chat_box.context_to_session(
        conv_name, exclude=["selected_page", "prompt", "cur_conv_name", "upload_image"]
    )
```

**Key Context Variables:**

| Variable | Type | Purpose |
|----------|------|---------|
| `uid` | str | Unique conversation identifier |
| `file_chat_id` | str | Temporary file vector store ID |
| `llm_model` | str | Selected LLM model name |
| `temperature` | float | Model temperature setting |
| `system_message` | str | Custom system prompt |

**Sources:** [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:30-50](), [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:153-165]()

---

## Chat Request Flow

The dialogue page uses the **OpenAI SDK** pointing to the local `/chat/completions` endpoint. This provides compatibility with OpenAI's API while using local models.

### Request Construction

```mermaid
sequenceDiagram
    participant User
    participant DialoguePage as dialogue_page
    participant GetHistory as get_messages_history()
    participant OpenAIClient as openai.Client
    participant ChatAPI as /chat/completions
    participant ChatFunc as chat()
    
    User->>DialoguePage: Enter prompt
    DialoguePage->>GetHistory: Retrieve history
    GetHistory-->>DialoguePage: history messages
    
    DialoguePage->>DialoguePage: Construct OpenAI request<br/>messages, tools, extra_body
    
    DialoguePage->>OpenAIClient: client.chat.completions.create()
    OpenAIClient->>ChatAPI: POST /chat/completions
    ChatAPI->>ChatFunc: Call chat() function
    
    loop Streaming Response
        ChatFunc-->>ChatAPI: SSE event
        ChatAPI-->>OpenAIClient: Stream chunk
        OpenAIClient-->>DialoguePage: OpenAIChatOutput
        DialoguePage->>DialoguePage: chat_box.update_msg()
        DialoguePage-->>User: Display incremental update
    end
```

**Sources:** [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:360-527]()

### Message History Retrieval

The `get_messages_history()` function prepares chat history for the LLM:

**History Filtering Logic:**
```python
def get_messages_history(history_len: int, content_in_expander: bool = False) -> List[Dict]:
    def filter(msg):
        # Extract only text/markdown elements
        content = [x for x in msg["elements"] if x._output_method in ["markdown", "text"]]
        if not content_in_expander:
            content = [x for x in content if not x._in_expander]  # Exclude expanders
        content = [x.content for x in content]
        
        return {
            "role": msg["role"],
            "content": "\n\n".join(content),
        }
    
    messages = chat_box.filter_history(history_len=history_len, filter=filter)
    if sys_msg := chat_box.context.get("system_message"):
        messages = [{"role": "system", "content": sys_msg}] + messages
    
    return messages
```

**Features:**
- Filters out expander content (tool outputs, references) when passing to LLM
- Combines multiple content elements with `\n\n` separator
- Prepends system message if configured
- Limits history to `history_len` messages

**Sources:** [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:52-77]()

---

## Tool Selection Interface

The sidebar provides comprehensive tool configuration through two tabs.

### Tool Settings Tab

```mermaid
graph TB
    subgraph "Tool Settings Tab"
        AgentCheck["use_agent Checkbox<br/>Enable Agent Mode"]
        
        Decision{Agent Mode?}
        
        MultiSelect["st.multiselect()<br/>Select Multiple Tools<br/>selected_tools"]
        ToolParams["Tool Parameters<br/>Dynamic Inputs<br/>tool_input dict"]
        
        MCPCheck["use_mcp Checkbox<br/>Enable MCP Tools"]
        
        ImageUpload["Image Upload Section<br/>st.file_uploader()<br/>paste_image_button"]
    end
    
    AgentCheck --> Decision
    Decision -->|True| MultiSelect
    Decision -->|False| ToolParams
    MultiSelect --> MCPCheck
    MCPCheck --> ImageUpload
    
    style AgentCheck fill:#fff4e1
    style MultiSelect fill:#e1f5ff
```

**Tool Configuration Pattern:**

```python
# List available tools
tools = list_tools(api)  # Returns {"tool_name": {"title": ..., "config": ..., "args": ...}}

if use_agent:
    # Multi-tool agent mode
    selected_tools = st.multiselect(
        "选择工具",
        list(tools),
        format_func=lambda x: tools[x]["title"],
        key="selected_tools"
    )
else:
    # Single tool direct invocation (no agent)
    if len(selected_tools) == 1:
        # Display parameter inputs for the single tool
        with st.expander("工具参数", True):
            for k, v in tools[selected_tools[0]]["args"].items():
                if choices := v.get("choices", v.get("enum")):
                    tool_input[k] = st.selectbox(v["title"], choices)
                # ... other input types
```

**Tool Configuration Structure:**
```python
selected_tool_configs = {
    name: tool["config"]
    for name, tool in tools.items()
    if name in selected_tools
}
```

**Sources:** [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:202-256]()

### Conversation Management Tab

```mermaid
graph LR
    subgraph "Conversation Settings Tab"
        ConvList["sac.buttons()<br/>Current Conversations<br/>cur_conv_name"]
        NewBtn["New Button<br/>add_conv()"]
        RenameBtn["Rename Button<br/>rename_conversation()"]
        DelBtn["Delete Button<br/>del_conv()"]
    end
    
    ConvList --> NewBtn
    ConvList --> RenameBtn
    ConvList --> DelBtn
    
    NewBtn --> SaveSession["save_session(old_name)"]
    RenameBtn --> RestoreSession["restore_session(new_name)"]
    DelBtn --> ChatBox["chat_box.del_chat_name()"]
```

**Conversation Operations:**

| Function | Purpose | Key Logic |
|----------|---------|-----------|
| `add_conv(name)` | Create new conversation | Generates name like "会话1", "会话2" if not provided |
| `del_conv(name)` | Delete conversation | Prevents deletion if it's the last conversation |
| `clear_conv(name)` | Clear message history | Calls `chat_box.reset_history()` |
| `rename_conversation()` | Rename current conversation | Uses `st.experimental_dialog()` for modal |

**Sources:** [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:286-310](), [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:101-142]()

---

## Chat Message Display and Streaming

The dialogue page uses `streamlit-chatbox` for message display with real-time streaming updates.

### Message Display Flow

```mermaid
graph TB
    subgraph "Message Display Pipeline"
        UserInput["User Input<br/>chat_box.user_say(prompt)"]
        InitMsg["Initial AI Message<br/>chat_box.ai_say('正在思考...')"]
        
        subgraph "Stream Processing Loop"
            StreamChunk["Receive SSE Chunk<br/>OpenAIChatOutput"]
            ParseStatus["Parse d.status<br/>AgentStatus enum"]
            
            Decision{Status Type?}
            
            LLMToken["llm_new_token<br/>Append text"]
            ToolStart["tool_start<br/>Show function call"]
            ToolEnd["tool_end<br/>Show observation"]
            AgentFinish["agent_finish<br/>Final answer"]
            Reference["is_ref=True<br/>Show in expander"]
        end
        
        UpdateMsg["chat_box.update_msg()<br/>Refresh Display"]
    end
    
    UserInput --> InitMsg
    InitMsg --> StreamChunk
    StreamChunk --> ParseStatus
    ParseStatus --> Decision
    
    Decision -->|llm_new_token| LLMToken
    Decision -->|tool_start| ToolStart
    Decision -->|tool_end| ToolEnd
    Decision -->|agent_finish| AgentFinish
    Decision -->|is_ref| Reference
    
    LLMToken --> UpdateMsg
    ToolStart --> UpdateMsg
    ToolEnd --> UpdateMsg
    AgentFinish --> UpdateMsg
    Reference --> UpdateMsg
    
    UpdateMsg --> StreamChunk
    
    style UserInput fill:#f0fff0
    style StreamChunk fill:#fff4e1
    style UpdateMsg fill:#ffe1e1
```

**Sources:** [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:390-527]()

### Status-Based Message Handling

The streaming loop handles different `AgentStatus` values to display appropriate UI elements:

**Status Handling Table:**

| Status | UI Action | Code Reference |
|--------|-----------|----------------|
| `llm_start` | Insert "正在解读工具输出结果..." message | [dialogue.py:452-454]() |
| `llm_new_token` | Append token to text, update with streaming=True | [dialogue.py:455-459]() |
| `llm_end` | Finalize message with streaming=False | [dialogue.py:460-464]() |
| `tool_start` | Display function call in expandable Markdown | [dialogue.py:466-474]() |
| `tool_end` | Show tool output/observation, handle images | [dialogue.py:475-487]() |
| `agent_finish` | Display final answer | [dialogue.py:488-490]() |
| `None` (non-agent) | Handle reference documents or regular text | [dialogue.py:491-517]() |

**Tool Output Display Example:**
```python
if d.status == AgentStatus.tool_start:
    formatted_data = {
        "Function": d.choices[0].delta.tool_calls[0].function.name,
        "function_input": d.choices[0].delta.tool_calls[0].function.arguments,
    }
    formatted_json = json.dumps(formatted_data, indent=2, ensure_ascii=False)
    text = """\n```{}\n```\n""".format(formatted_json)
    chat_box.insert_msg(
        Markdown(text, title="Function call", in_expander=True, expanded=True, state="running")
    )
```

**Sources:** [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:435-518]()

---

## Model Configuration Dialog

The dialogue page provides a modal dialog for configuring model settings.

### Model Configuration UI

```mermaid
graph TB
    subgraph "llm_model_setting Dialog"
        PlatformSelect["Platform Selectbox<br/>get_config_platforms()"]
        ModelSelect["LLM Model Selectbox<br/>Filtered by platform"]
        TempSlider["Temperature Slider<br/>0.0 to 1.0"]
        SysMsg["System Message Textarea<br/>Custom prompt"]
        OKBtn["OK Button<br/>Saves to context<br/>Triggers rerun()"]
    end
    
    PlatformSelect --> ModelSelect
    ModelSelect --> TempSlider
    TempSlider --> SysMsg
    SysMsg --> OKBtn
    
    OKBtn --> SaveContext["Save to chat_box.context"]
    SaveContext --> Rerun["st.rerun()"]
```

**Configuration Scope:**
- Settings are saved to `chat_box.context`, persisting across page reloads
- Configuration is conversation-specific (each conversation can have different settings)
- Uses `st.experimental_dialog()` decorator for modal behavior

**Model Selection Logic:**
```python
platforms = ["所有"] + list(get_config_platforms())
platform = st.selectbox("选择模型平台", platforms, key="platform")

llm_models = list(get_config_models(
    model_type="llm", 
    platform_name=None if platform == "所有" else platform
))
llm_models += list(get_config_models(
    model_type="image2text",  # Vision models
    platform_name=None if platform == "所有" else platform
))

llm_model = st.selectbox("选择LLM模型", llm_models, key="llm_model")
```

**Sources:** [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:171-191](), [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:348-353]()

---

## Image Upload and Multimodal Chat

The dialogue page supports image input for vision-capable models.

### Image Upload Flow

```mermaid
graph TB
    subgraph "Image Upload Components"
        FileUpload["st.file_uploader()<br/>Supported: bmp, jpg, jpeg, png"]
        PasteBtn["paste_image_button()<br/>Clipboard paste"]
        
        Callback["on_upload_file_change()<br/>Session state callback"]
        
        CurImage["st.session_state['cur_image']<br/>Tuple: (filename, PIL.Image)"]
        Display["st.image()<br/>Preview uploaded image"]
        
        UploadAPI["upload_image_file()<br/>openai.files.create()"]
        FileID["File ID returned<br/>Used to generate URL"]
    end
    
    FileUpload --> Callback
    PasteBtn --> CurImage
    Callback --> CurImage
    CurImage --> Display
    CurImage --> UploadAPI
    UploadAPI --> FileID
    
    style FileUpload fill:#fff4e1
    style UploadAPI fill:#ffe1e1
```

**Image Upload Implementation:**

```python
@st.cache_data
def upload_image_file(file_name: str, content: bytes) -> dict:
    '''upload image for vision model using openai sdk'''
    client = openai.Client(base_url=f"{api_address()}/v1", api_key="NONE")
    return client.files.create(file=(file_name, content), purpose="assistants").to_dict()

def get_image_file_url(upload_file: dict) -> str:
    file_id = upload_file.get("id")
    return f"{api_address(True)}/v1/files/{file_id}/content"
```

**Multimodal Message Construction:**

When an image is uploaded and no tools are selected, the message is formatted for vision models:

```python
if is_vision_chat:  # upload_image and not selected_tools
    chat_box.user_say([
        Image(get_image_file_url(upload_image), width=100), 
        Markdown(prompt)
    ])
    
    content = [
        {"type": "text", "text": prompt},
        {"type": "image_url", "image_url": {"url": get_image_file_url(upload_image)}}
    ]
    messages = [{"role": "user", "content": content}]
```

**Sources:** [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:89-99](), [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:261-285](), [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:367-400]()

---

## MCP Management Page

The `mcp_management_page()` provides a comprehensive UI for managing Model Context Protocol connections.

### MCP Page Architecture

```mermaid
graph TB
    subgraph "MCP Management Page"
        Header["Page Title<br/>连接器管理"]
        
        subgraph "General Settings Expander"
            Timeout["Timeout Slider<br/>10-300 seconds"]
            WorkDir["Working Directory<br/>Text input"]
            EnvVars["Environment Variables<br/>Key-value pairs list"]
            SaveProfile["Save Button<br/>update_mcp_profile()"]
        end
        
        subgraph "Enabled Connections"
            EnabledList["Display enabled connections<br/>Connection cards"]
            DisableBtn["Disable Button<br/>toggle_connection_status()"]
        end
        
        subgraph "Browse Connections"
            DisabledList["Display disabled connections<br/>Grid of cards"]
            EnableBtn["Enable Button<br/>toggle_connection_status()"]
        end
        
        subgraph "Add New Connection"
            AddBtn["Add New Connector Button<br/>Opens form"]
            AddForm["add_new_connection_form()<br/>st.form() with validation"]
        end
    end
    
    Header --> Timeout
    Timeout --> WorkDir
    WorkDir --> EnvVars
    EnvVars --> SaveProfile
    
    SaveProfile --> EnabledList
    EnabledList --> DisableBtn
    
    DisableBtn --> DisabledList
    DisabledList --> EnableBtn
    
    EnableBtn --> AddBtn
    AddBtn --> AddForm
    
    style Header fill:#e1f5ff
    style AddForm fill:#fff4e1
    style EnabledList fill:#f0fff0
```

**Sources:** [libs/chatchat-server/chatchat/webui_pages/mcp/dialogue.py:10-563]()

### MCP Profile Configuration

The general settings section manages global MCP configuration:

**Profile State Management:**
```python
if 'mcp_profile_loaded' not in st.session_state:
    st.session_state.mcp_profile_loaded = False
    
if not st.session_state.mcp_profile_loaded:
    profile_data = api.get_mcp_profile()
    if profile_data:
        st.session_state.mcp_profile = profile_data
        env_vars = st.session_state.mcp_profile.get("env_vars", {})
        st.session_state.env_vars_list = [
            {"key": k, "value": v} for k, v in env_vars.items()
        ]
        st.session_state.mcp_profile_loaded = True
```

**Environment Variables Editor:**
- Dynamic list of key-value pairs
- Add/delete individual variables
- Preview in bash format
- Auto-save on delete operation

**Profile Update Flow:**
```python
if st.button("💾 保存设置", type="primary"):
    env_vars_dict = {}
    for env_var in st.session_state.env_vars_list:
        if env_var["key"] and env_var["value"]:
            env_vars_dict[env_var["key"]] = env_var["value"]
    
    result = api.update_mcp_profile(
        timeout=timeout_value,
        working_dir=working_dir,
        env_vars=env_vars_dict
    )
```

**Sources:** [libs/chatchat-server/chatchat/webui_pages/mcp/dialogue.py:240-415]()

### Connection Management

**Connection Display Pattern:**

```mermaid
graph LR
    subgraph "Connection Card Display"
        LoadConns["Load Connections<br/>get_all_mcp_connections()"]
        FilterEnabled["Filter by enabled status"]
        
        subgraph "Enabled Connections Section"
            EnabledCards["Connection Cards<br/>server_name, transport, config"]
            DisableAction["Disable Button<br/>POST /{id}/disable"]
        end
        
        subgraph "Disabled Connections Section"
            DisabledGrid["3-Column Grid<br/>Browse cards"]
            EnableAction["Enable Button<br/>POST /{id}/enable"]
        end
    end
    
    LoadConns --> FilterEnabled
    FilterEnabled --> EnabledCards
    FilterEnabled --> DisabledGrid
    EnabledCards --> DisableAction
    DisabledGrid --> EnableAction
```

**Connection Toggle Implementation:**
```python
def toggle_connection_status(api: ApiRequest, connection_id: str, enabled: bool):
    if enabled:
        result = api.enable_mcp_connection(connection_id)
    else:
        result = api.disable_mcp_connection(connection_id)
    
    if result.get("success"):
        st.session_state.mcp_connections_loaded = False
        st.rerun()
```

**Sources:** [libs/chatchat-server/chatchat/webui_pages/mcp/dialogue.py:418-518]()

### Add Connection Form

The form uses `st.form()` for atomic submission with transport-specific fields:

**Form Structure:**

| Transport Type | Required Fields | Optional Fields |
|----------------|-----------------|-----------------|
| `stdio` | server_name, command | args, encoding, encoding_error_handler |
| `sse` | server_name, url | headers, encoding, encoding_error_handler |

**Form Validation Logic:**
```python
with st.form("new_mcp_connection"):
    server_name = st.text_input("服务器名称 *", ...)
    transport = st.selectbox("传输方式 *", options=["sse", "stdio"], ...)
    
    if transport == "stdio":
        command = st.text_input("启动命令 *", ...)
        encoding = st.selectbox("文本编码", options=["utf-8", "gbk", ...], ...)
    else:
        sse_url = st.text_input("SSE 服务器地址 *", ...)
        sse_headers = st.text_area("SSE Headers（可选，JSON）", ...)
    
    submitted = st.form_submit_button("✅ 创建连接")
    if submitted:
        # Validation and API call
        ...
```

**Connection Creation:**
```python
result = api.create_mcp_connection(
    server_name=server_name,
    transport=transport,
    config={"command": command, "url": sse_url, ...},
    args=st.session_state.connection_args,
    env=env_dict,
    ...
)
```

**Sources:** [libs/chatchat-server/chatchat/webui_pages/mcp/dialogue.py:565-858]()

---

## API Communication Layer

The `ApiRequest` class in `webui_pages/utils.py` provides a unified interface for WebUI-to-API communication.

### ApiRequest Architecture

```mermaid
graph TB
    subgraph "ApiRequest Class"
        Init["__init__(base_url, timeout)<br/>Configures httpx client"]
        
        subgraph "HTTP Methods"
            Get["get(url, params, retry, stream)"]
            Post["post(url, data, json, retry, stream)"]
            Delete["delete(url, ...)"]
            Put["put(url, ...)"]
        end
        
        subgraph "Helper Methods"
            StreamGen["_httpx_stream2generator()<br/>SSE to Python generator"]
            ResponseValue["_get_response_value()<br/>Extract JSON/value"]
        end
        
        subgraph "Specific API Methods"
            ChatChat["chat_chat(query, history, ...)"]
            UploadDocs["upload_temp_docs(files, ...)"]
            FileChat["file_chat(query, knowledge_id, ...)"]
            ListKBS["list_knowledge_bases()"]
            GetMCPProfile["get_mcp_profile()"]
            CreateMCPConn["create_mcp_connection(...)"]
            EnableMCPConn["enable_mcp_connection(id)"]
        end
    end
    
    Init --> Get
    Init --> Post
    Get --> StreamGen
    Post --> StreamGen
    StreamGen --> ResponseValue
    
    ChatChat --> Post
    UploadDocs --> Post
    GetMCPProfile --> Get
    CreateMCPConn --> Post
    EnableMCPConn --> Post
    
    style Init fill:#fff4e1
    style StreamGen fill:#ffe1e1
    style ChatChat fill:#f0fff0
```

**Sources:** [libs/chatchat-server/chatchat/webui_pages/utils.py:25-903]()

### HTTP Request Pattern

The class uses `get_httpx_client()` with automatic retry logic:

```python
def post(self, url: str, data: Dict = None, json: Dict = None, 
         retry: int = 3, stream: bool = False, **kwargs) -> Union[httpx.Response, Iterator, None]:
    while retry > 0:
        try:
            if stream:
                return self.client.stream("POST", url, data=data, json=json, **kwargs)
            else:
                return self.client.post(url, data=data, json=json, **kwargs)
        except Exception as e:
            logger.error(f"{e.__class__.__name__}: error when post {url}: {e}")
            retry -= 1
```

**Features:**
- Automatic retry on failure (default 3 attempts)
- Stream support for SSE responses
- Timeout configuration from `Settings.basic_settings.HTTPX_DEFAULT_TIMEOUT`
- Base URL prepended to all requests

**Sources:** [libs/chatchat-server/chatchat/webui_pages/utils.py:67-88]()

### Stream Response Processing

The `_httpx_stream2generator()` method converts httpx streams to Python generators:

**JSON Stream Parsing:**
```python
def ret_sync(response, as_json):
    try:
        with response as r:
            chunk_cache = ""
            for chunk in r.iter_text(None):
                if not chunk:
                    continue
                if as_json:
                    try:
                        if chunk.startswith("data: "):
                            data = json.loads(chunk_cache + chunk[6:-2])
                        elif chunk.startswith(":"):  # skip SSE comment
                            continue
                        else:
                            data = json.loads(chunk_cache + chunk)
                        
                        chunk_cache = ""
                        yield data
                    except Exception:
                        # Accumulate partial JSON
                        chunk_cache += chunk[6:-2] if chunk.startswith("data: ") else chunk
                else:
                    yield chunk
```

**Error Handling:**
- Catches `httpx.ConnectError` → API server not running
- Catches `httpx.ReadTimeout` → API timeout
- Yields error dict: `{"code": 500, "msg": error_message}`

**Sources:** [libs/chatchat-server/chatchat/webui_pages/utils.py:134-236]()

### MCP-Specific API Methods

The `ApiRequest` class includes methods for MCP management:

**MCP API Methods Table:**

| Method | Endpoint | Purpose |
|--------|----------|---------|
| `get_mcp_profile()` | GET `/api/v1/mcp_connections/profile` | Retrieve global MCP settings |
| `update_mcp_profile(timeout, working_dir, env_vars)` | PUT `/api/v1/mcp_connections/profile` | Update global settings |
| `reset_mcp_profile()` | POST `/api/v1/mcp_connections/profile/reset` | Reset to defaults |
| `get_all_mcp_connections()` | GET `/api/v1/mcp_connections/` | List all connections |
| `get_mcp_connection(id)` | GET `/api/v1/mcp_connections/{id}` | Get single connection |
| `create_mcp_connection(...)` | POST `/api/v1/mcp_connections/` | Create new connection |
| `update_mcp_connection(id, ...)` | PUT `/api/v1/mcp_connections/{id}` | Update connection |
| `enable_mcp_connection(id)` | POST `/api/v1/mcp_connections/{id}/enable` | Enable connection |
| `disable_mcp_connection(id)` | POST `/api/v1/mcp_connections/{id}/disable` | Disable connection |
| `delete_mcp_connection(id)` | DELETE `/api/v1/mcp_connections/{id}` | Delete connection |

**Example Implementation:**
```python
def get_mcp_profile(self, **kwargs) -> Dict:
    response = self.get("/api/v1/mcp_connections/profile", **kwargs)
    return self._get_response_value(response, as_json=True)

def create_mcp_connection(self, server_name: str, transport: str, 
                          config: Dict, args: List[str] = None, ...) -> Dict:
    data = {
        "server_name": server_name,
        "transport": transport,
        "config": config,
        "args": args or [],
        ...
    }
    response = self.post("/api/v1/mcp_connections/", json=data, **kwargs)
    return self._get_response_value(response, as_json=True)
```

**Sources:** [libs/chatchat-server/chatchat/webui_pages/utils.py:830-900]()

---

## Export and Conversation Persistence

The dialogue page provides conversation export functionality:

**Export Features:**
- Download button exports chat history to Markdown
- Filename format: `{timestamp}_对话记录.md`
- Uses `chat_box.export2md()` method
- Includes full conversation content with timestamps

**Export Button Implementation:**
```python
export_btn.download_button(
    "导出记录",
    "".join(chat_box.export2md()),
    file_name=f"{now:%Y-%m-%d %H.%M}_对话记录.md",
    mime="text/markdown",
    use_container_width=True,
)
```

**Sources:** [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:577-583]()

---

## Summary

The WebUI layer provides a comprehensive Streamlit-based interface with the following key characteristics:

**Architecture Patterns:**
- **Streamlit pages** with sidebar navigation (`sac.menu`)
- **Session state management** through `ChatBox` context and `st.session_state`
- **OpenAI SDK compatibility** pointing to local API
- **SSE streaming** for real-time response updates
- **Modal dialogs** for configuration (`st.experimental_dialog`)

**Key Components:**
- **dialogue_page**: Main chat interface with tool selection and model configuration
- **mcp_management_page**: MCP connection and profile management
- **ChatBox**: Message display with expandable elements and streaming support
- **ApiRequest**: Unified HTTP client for API communication

**Communication Flow:**
1. User input captured in Streamlit UI
2. `ApiRequest` or `openai.Client` makes HTTP request to FastAPI backend
3. SSE streaming response processed through generator
4. `ChatBox` displays incremental updates with status-based formatting
5. Session state persisted to `chat_box.context`

**Sources:** [libs/chatchat-server/chatchat/webui.py:1-78](), [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:1-586](), [libs/chatchat-server/chatchat/webui_pages/mcp/dialogue.py:10-563](), [libs/chatchat-server/chatchat/webui_pages/utils.py:25-903]()

---

# Page: Streaming and Event Processing

# Streaming and Event Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/install/README_text2sql.md](docs/install/README_text2sql.md)
- [libs/chatchat-server/.env](libs/chatchat-server/.env)
- [libs/chatchat-server/chatchat/__init__.py](libs/chatchat-server/chatchat/__init__.py)
- [libs/chatchat-server/chatchat/server/agent/tools_factory/search_local_knowledgebase.py](libs/chatchat-server/chatchat/server/agent/tools_factory/search_local_knowledgebase.py)
- [libs/chatchat-server/chatchat/server/agent/tools_factory/text2image.py](libs/chatchat-server/chatchat/server/agent/tools_factory/text2image.py)
- [libs/chatchat-server/chatchat/server/agent/tools_factory/text2sql.py](libs/chatchat-server/chatchat/server/agent/tools_factory/text2sql.py)
- [libs/chatchat-server/chatchat/server/api_server/chat_routes.py](libs/chatchat-server/chatchat/server/api_server/chat_routes.py)
- [libs/chatchat-server/chatchat/server/chat/chat.py](libs/chatchat-server/chatchat/server/chat/chat.py)
- [libs/chatchat-server/chatchat/server/utils.py](libs/chatchat-server/chatchat/server/utils.py)
- [libs/chatchat-server/chatchat/utils.py](libs/chatchat-server/chatchat/utils.py)
- [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py](libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py)
- [libs/chatchat-server/langchain_chatchat/agent_toolkits/all_tools/tool.py](libs/chatchat-server/langchain_chatchat/agent_toolkits/all_tools/tool.py)
- [libs/chatchat-server/langchain_chatchat/agents/format_scratchpad/all_tools.py](libs/chatchat-server/langchain_chatchat/agents/format_scratchpad/all_tools.py)
- [libs/chatchat-server/pyproject.toml](libs/chatchat-server/pyproject.toml)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document explains the streaming and event processing architecture in Langchain-Chatchat. The system uses Server-Sent Events (SSE) to deliver real-time incremental responses from LLMs and agents to the WebUI, enabling users to see partial responses as they are generated rather than waiting for complete answers.

For information about the chat system architecture that produces these events, see [6.1](#6.1). For details on how the WebUI displays these events, see [6.2](#6.2).

## Architecture Overview

Chatchat implements a streaming architecture where events flow through multiple layers from the agent execution engine to the user interface:

```mermaid
graph TB
    subgraph "Backend Layer"
        Agent["PlatformToolsRunnable<br/>Agent Executor"]
        ChatIterator["chat_iterator_event()<br/>AsyncIterable generator"]
        OpenAIOutput["OpenAIChatOutput<br/>SSE data structure"]
    end
    
    subgraph "API Layer"
        ChatRoute["/chat/completions<br/>chat_routes.py"]
        EventSource["EventSourceResponse<br/>sse_starlette"]
    end
    
    subgraph "Transport Layer"
        SSE["Server-Sent Events<br/>HTTP streaming"]
    end
    
    subgraph "WebUI Layer"
        OpenAIClient["openai.Client<br/>streaming=True"]
        StreamLoop["for d in stream:<br/>process events"]
        ChatBox["chat_box.update_msg()<br/>Incremental display"]
    end
    
    Agent -->|"async for item"| ChatIterator
    ChatIterator -->|"yield"| OpenAIOutput
    OpenAIOutput -->|"model_dump_json()"| EventSource
    EventSource --> SSE
    SSE --> OpenAIClient
    OpenAIClient --> StreamLoop
    StreamLoop --> ChatBox
    
    style Agent fill:#f0fff0
    style EventSource fill:#fff4e1
    style SSE fill:#e1f5ff
    style ChatBox fill:#ffe1e1
```

**Sources:** [libs/chatchat-server/chatchat/server/chat/chat.py:134-319](), [libs/chatchat-server/chatchat/server/api_server/chat_routes.py:45-125](), [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:394-527]()

The streaming flow is fully asynchronous and supports multiple concurrent conversations. Each conversation generates an independent stream of events that are multiplexed through the SSE transport.

## Event Types and Data Model

### AgentStatus Enumeration

The system defines several agent execution states that are communicated through events:

| Status | Description | When Emitted |
|--------|-------------|--------------|
| `llm_start` | LLM begins generating | Agent starts invoking LLM |
| `llm_new_token` | New token generated | Each token during streaming |
| `llm_end` | LLM generation complete | Agent finishes LLM call |
| `tool_start` | Tool execution begins | Agent decides to use a tool |
| `tool_end` | Tool execution complete | Tool returns observation |
| `agent_finish` | Agent reaches final answer | Agent execution complete |
| `error` | Error occurred | Exception during execution |

**Sources:** [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:450-490](), [libs/chatchat-server/chatchat/server/chat/chat.py:190-275]()

### Event Class Hierarchy

```mermaid
graph TB
    Base["Base Event Classes<br/>(from agents module)"]
    
    Action["PlatformToolsAction<br/>Tool invocation request"]
    Finish["PlatformToolsFinish<br/>Final answer"]
    ToolStart["PlatformToolsActionToolStart<br/>Tool begins executing"]
    ToolEnd["PlatformToolsActionToolEnd<br/>Tool execution complete"]
    LLMStatus["PlatformToolsLLMStatus<br/>LLM token generation"]
    
    Base --> Action
    Base --> Finish
    Base --> ToolStart
    Base --> ToolEnd
    Base --> LLMStatus
    
    Action -->|"contains"| ToolInfo["tool: str<br/>tool_input: dict<br/>log: str<br/>run_id: str"]
    ToolEnd -->|"contains"| Observation["tool_output: str<br/>is_error: bool"]
    LLMStatus -->|"contains"| Token["text: str<br/>partial response"]
```

**Sources:** [libs/chatchat-server/chatchat/server/chat/chat.py:23-24](), [libs/chatchat-server/chatchat/server/chat/chat.py:197-262]()

### OpenAIChatOutput Format

The `OpenAIChatOutput` class wraps events in an OpenAI-compatible format for streaming:

| Field | Type | Description |
|-------|------|-------------|
| `id` | str | Unique chat completion ID |
| `object` | str | "chat.completion.chunk" for streaming |
| `content` | str | Text content (partial or complete) |
| `role` | str | Always "assistant" |
| `tool_calls` | list | Tool invocation details |
| `status` | AgentStatus | Current agent execution status |
| `message_type` | MsgType | TEXT, IMAGE, AUDIO, or VIDEO |
| `message_id` | str | Database message identifier |
| `model` | str | Model name used for generation |

**Sources:** [libs/chatchat-server/chatchat/server/chat/chat.py:263-274](), [libs/chatchat-server/chatchat/server/api_server/api_schemas.py]() (referenced but not provided)

## Backend Streaming Implementation

### Chat Iterator Generator

The core streaming logic is implemented in `chat_iterator_event()`, an async generator that yields `OpenAIChatOutput` events:

```mermaid
sequenceDiagram
    participant Request as chat() function
    participant Iterator as chat_iterator_event()
    participant Chain as full_chain.invoke()
    participant Agent as agent_executor
    participant DB as Database
    
    Request->>Iterator: Create async generator
    Iterator->>Chain: full_chain.invoke({"input": query})
    
    loop Agent Execution
        Chain->>Agent: Process next step
        Agent-->>Chain: Emit event (Action/LLM/Finish)
        Chain-->>Iterator: async for item
        
        alt PlatformToolsAction
            Iterator->>Iterator: Extract tool call info
            Iterator-->>Request: yield OpenAIChatOutput<br/>(status=tool_start)
        else PlatformToolsLLMStatus
            Iterator->>Iterator: Accumulate text
            Iterator-->>Request: yield OpenAIChatOutput<br/>(status=llm_new_token)
        else PlatformToolsActionToolEnd
            Iterator->>Iterator: Attach tool output
            Iterator-->>Request: yield OpenAIChatOutput<br/>(status=tool_end)
        else PlatformToolsFinish
            Iterator->>Iterator: Extract final answer
            Iterator-->>Request: yield OpenAIChatOutput<br/>(status=agent_finish)
        end
    end
    
    Iterator->>DB: update_message(response, metadata)
    Iterator-->>Request: Generator complete
```

**Sources:** [libs/chatchat-server/chatchat/server/chat/chat.py:148-293]()

### Event Processing Logic

The iterator processes different event types as follows:

**PlatformToolsAction** - Tool invocation decision:
```python
# Lines 197-211
if isinstance(item, PlatformToolsAction):
    data["text"] = item.log
    tool_call = {
        "index": 0,
        "id": item.run_id,
        "type": "function",
        "function": {
            "name": item.tool,
            "arguments": item.tool_input,
        },
        "tool_output": None,
        "is_error": False,
    }
    data["tool_calls"].append(tool_call)
```

**PlatformToolsLLMStatus** - Token streaming:
```python
# Lines 259-262
elif isinstance(item, PlatformToolsLLMStatus):
    data["text"] = item.text
```

**PlatformToolsActionToolEnd** - Tool execution result:
```python
# Lines 244-258
elif isinstance(item, PlatformToolsActionToolEnd):
    last_tool.update(
        tool_output=item.tool_output,
        is_error=False,
    )
    data["tool_calls"] = [last_tool]
    
    # Parse message_type for special outputs (images, etc.)
    try:
        tool_output = json.loads(item.tool_output)
        if message_type := tool_output.get("message_type"):
            data["message_type"] = message_type
    except:
        ...
```

**Sources:** [libs/chatchat-server/chatchat/server/chat/chat.py:197-262]()

### Intermediate Steps Persistence

After streaming completes, the agent's intermediate steps are serialized and stored in the database for conversation continuity:

```python
# Lines 277-285
string_intermediate_steps = dumps(agent_executor.intermediate_steps, pretty=True)

update_message(
    message_id, 
    agent_executor.history[-1].get("content"),
    metadata = {
        "intermediate_steps": string_intermediate_steps
    }
)
```

This allows future turns in the conversation to resume from the exact agent state, including tools invoked and observations received.

**Sources:** [libs/chatchat-server/chatchat/server/chat/chat.py:277-285]()

## API Layer Integration

### EventSourceResponse

The API layer wraps the async generator in an `EventSourceResponse` to enable SSE transport:

```python
# chat_routes.py lines 113-125
result = await chat(
    query=body.messages[-1]["content"],
    metadata=extra.get("metadata", {}),
    conversation_id=extra.get("conversation_id", ""),
    message_id=message_id,
    history_len=-1,
    stream=body.stream,
    chat_model_config=extra.get("chat_model_config", chat_model_config),
    tool_config=tool_config,
    use_mcp=extra.get("use_mcp", False),
    max_tokens=body.max_tokens,
)
return result
```

When `stream=True`, the `chat()` function returns:
```python
# chat.py line 296
if stream:
    return EventSourceResponse(chat_iterator_event())
```

**Sources:** [libs/chatchat-server/chatchat/server/api_server/chat_routes.py:113-125](), [libs/chatchat-server/chatchat/server/chat/chat.py:295-296]()

### OpenAI SDK Compatibility

The `/chat/completions` endpoint is designed for OpenAI SDK compatibility:

```mermaid
graph LR
    Client["openai.Client<br/>base_url=local_api"]
    Request["client.chat.completions.create()<br/>stream=True"]
    API["/chat/completions"]
    Response["Iterator[ChatCompletionChunk]"]
    
    Client --> Request
    Request -->|"POST"| API
    API -->|"SSE stream"| Response
    Response -->|"for chunk in response"| Client
    
    style API fill:#fff4e1
    style Response fill:#e1f5ff
```

This allows the WebUI to use the standard OpenAI Python SDK to consume streaming responses:

```python
# dialogue.py lines 394-437
client = openai.Client(base_url=f"{api_address()}/chat", api_key="NONE", timeout=100000)
# ...
for d in client.chat.completions.create(**params):
    # Process streaming chunk
```

**Sources:** [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:394-437]()

## WebUI Event Consumption

### Streaming Loop

The WebUI implements a streaming loop that processes events and updates the chat display incrementally:

```mermaid
graph TB
    Start["Stream starts"]
    Loop["for d in stream:"]
    CheckStatus{"Check d.status"}
    
    Error["d.status == error<br/>st.error(content)"]
    LLMStart["d.status == llm_start<br/>chat_box.insert_msg()"]
    NewToken["d.status == llm_new_token<br/>text += content<br/>chat_box.update_msg()"]
    LLMEnd["d.status == llm_end<br/>chat_box.update_msg()<br/>streaming=False"]
    ToolStart["d.status == tool_start<br/>chat_box.insert_msg()<br/>Show function call"]
    ToolEnd["d.status == tool_end<br/>chat_box.update_msg()<br/>Show observation"]
    AgentFinish["d.status == agent_finish<br/>Final update"]
    
    Start --> Loop
    Loop --> CheckStatus
    CheckStatus --> Error
    CheckStatus --> LLMStart
    CheckStatus --> NewToken
    CheckStatus --> LLMEnd
    CheckStatus --> ToolStart
    CheckStatus --> ToolEnd
    CheckStatus --> AgentFinish
    
    Error --> Loop
    LLMStart --> Loop
    NewToken --> Loop
    LLMEnd --> Loop
    ToolStart --> Loop
    ToolEnd --> Loop
    AgentFinish --> Loop
```

**Sources:** [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:435-527]()

### Event Handler Implementation

Each event type triggers specific UI updates:

**Error Events:**
```python
# Lines 450-451
if d.status == AgentStatus.error:
    st.error(d.choices[0].delta.content)
```

**LLM Token Streaming:**
```python
# Lines 452-464
elif d.status == AgentStatus.llm_start:
    chat_box.insert_msg("正在解读工具输出结果...")
    text = d.choices[0].delta.content or ""
elif d.status == AgentStatus.llm_new_token:
    text += d.choices[0].delta.content or ""
    chat_box.update_msg(
        text.replace("\n", "\n\n"), streaming=True, metadata=metadata
    )
elif d.status == AgentStatus.llm_end:
    text += d.choices[0].delta.content or ""
    chat_box.update_msg(
        text.replace("\n", "\n\n"), streaming=False, metadata=metadata
    )
```

**Tool Execution Display:**
```python
# Lines 466-487
elif d.status == AgentStatus.tool_start:
    formatted_data = {
        "Function": d.choices[0].delta.tool_calls[0].function.name,
        "function_input": d.choices[0].delta.tool_calls[0].function.arguments,
    }
    formatted_json = json.dumps(formatted_data, indent=2, ensure_ascii=False)
    text = """\n```{}\n```\n""".format(formatted_json)
    chat_box.insert_msg(
        Markdown(text, title="Function call", in_expander=True, expanded=True, state="running"))
elif d.status == AgentStatus.tool_end:
    tool_output = d.choices[0].delta.tool_calls[0].tool_output
    if d.message_type == MsgType.IMAGE:
        for url in json.loads(tool_output).get("images", []):
            if not url.startswith("http"):
                url = f"{api.base_url}/media/{url}"
            chat_box.insert_msg(Image(url), pos=-2)
        chat_box.update_msg(text, streaming=False, expanded=True, state="complete")
    else:
        text += """\n```\nObservation:\n{}\n```\n""".format(tool_output)
        chat_box.update_msg(text, streaming=False, expanded=False, state="complete")
```

**Sources:** [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:450-487]()

### ChatBox State Management

The `chat_box` object (from `streamlit-chatbox` library) manages message display state:

| Method | Purpose |
|--------|---------|
| `chat_box.insert_msg()` | Add a new message to the chat |
| `chat_box.update_msg()` | Update the last message (for streaming) |
| `streaming=True` | Show message as being typed |
| `streaming=False` | Finalize message display |
| `in_expander=True` | Collapsible section for tool details |

**Sources:** [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:27](), [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:450-518]()

## Message Type Handling

### MsgType Enumeration

The system supports multiple message content types:

```python
# utils.py lines 454-458
class MsgType:
    TEXT = 1
    IMAGE = 2
    AUDIO = 3
    VIDEO = 4
```

**Sources:** [libs/chatchat-server/chatchat/server/utils.py:454-458]()

### Multimodal Content Processing

When tools return non-text content (e.g., generated images), the `message_type` field controls display:

```mermaid
graph TB
    ToolOutput["Tool returns output"]
    ParseJSON["Parse JSON output"]
    CheckType{"message_type<br/>present?"}
    
    SetType["Set data['message_type']"]
    Frontend["Frontend receives event"]
    
    DisplayText["Display as text"]
    DisplayImage["Display as image<br/>chat_box.insert_msg(Image())"]
    DisplayMedia["Display as audio/video"]
    
    ToolOutput --> ParseJSON
    ParseJSON --> CheckType
    CheckType -->|Yes| SetType
    SetType --> Frontend
    
    Frontend --> DisplayText
    Frontend --> DisplayImage
    Frontend --> DisplayMedia
```

**Image Generation Example:**
```python
# dialogue.py lines 477-484
if d.message_type == MsgType.IMAGE:
    for url in json.loads(tool_output).get("images", []):
        if not url.startswith("http"):
            url = f"{api.base_url}/media/{url}"
        chat_box.insert_msg(Image(url), pos=-2)
```

**Sources:** [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:477-484](), [libs/chatchat-server/chatchat/server/agent/tools_factory/text2image.py:65-67]()

### Tool Output Format

Tools return `BaseToolOutput` objects that can specify their display format:

```python
# tool.py lines 45-72
class BaseToolOutput(Serializable):
    data: Any
    format: str = None  # "json" or custom callable
    data_alias: str = ""
    extras: dict = {}
    
    def __str__(self) -> str:
        if self.format == "json":
            return json.dumps(self.data, ensure_ascii=False, indent=2)
        elif hasattr(self, "_format_callable") and callable(self._format_callable):
            return self._format_callable(self)
        else:
            return str(self.data)
```

This allows tools to control how their output appears in the streaming response.

**Sources:** [libs/chatchat-server/langchain_chatchat/agent_toolkits/all_tools/tool.py:45-72]()

## Special Cases and Edge Handling

### Reference Documentation Display

When knowledge base tools are invoked without full agent mode, the system displays reference documents in an expandable section:

```python
# dialogue.py lines 491-508
elif d.status is None:  # not agent chat
    if getattr(d, "is_ref", False):
        context = str(d.tool_output)
        if isinstance(d.tool_output, dict):
            docs = d.tool_output.get("docs", [])
            source_documents = format_reference(
                kb_name=d.tool_output.get("knowledge_base"),
                docs=docs,
                api_base_url=api_address(is_public=True)
            )
            context = "\n".join(source_documents)
        
        chat_box.insert_msg(
            Markdown(
                context,
                in_expander=True,
                state="complete",
                title="参考资料",
            )
        )
```

This provides transparency about which documents informed the response.

**Sources:** [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:491-508]()

### Non-Streaming Fallback

For vision models that don't support streaming, the system falls back to non-streaming mode:

```python
# dialogue.py lines 421-527
stream = not is_vision_chat
params = dict(
    messages=messages,
    model=llm_model,
    stream=stream,  # False for vision chat
    extra_body=extra_body,
)

if stream:
    try:
        for d in client.chat.completions.create(**params):
            # Streaming loop
    except Exception as e:
        st.error(e.body)
else:
    try:
        d = client.chat.completions.create(**params)
        chat_box.update_msg(d.choices[0].message.content or "", streaming=False)
    except Exception as e:
        st.error(e.body)
```

**Sources:** [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:421-526]()

### Error Handling

Exceptions during streaming are caught and displayed to the user:

```python
# chat.py lines 287-293
except asyncio.exceptions.CancelledError:
    logger.warning("streaming progress has been interrupted by user.")
    return
except Exception as e:
    logger.error(f"error in chat: {e}")
    yield {"data": json.dumps({"error": str(e)})}
    return
```

This ensures the stream terminates gracefully and the user sees meaningful error messages.

**Sources:** [libs/chatchat-server/chatchat/server/chat/chat.py:287-293]()

## Performance Considerations

### Async Iterator Efficiency

The use of Python async generators (`async for item in chat_iterator`) provides several benefits:

1. **Memory Efficiency**: Events are yielded one at a time rather than buffering the entire response
2. **Low Latency**: First tokens reach the user within milliseconds of generation
3. **Concurrent Handling**: Multiple conversations can stream simultaneously without blocking
4. **Backpressure**: If the WebUI is slow to consume events, the backend naturally slows production

**Sources:** [libs/chatchat-server/chatchat/server/chat/chat.py:186-189]()

### SSE vs WebSocket Trade-offs

The system uses SSE rather than WebSockets:

| Aspect | SSE | Reason for Choice |
|--------|-----|-------------------|
| **Directionality** | Server → Client only | Chat responses are unidirectional |
| **Protocol** | HTTP | Works through proxies/firewalls |
| **Reconnection** | Automatic | Built-in browser support |
| **Compatibility** | OpenAI SDK | Standards compliance |

**Sources:** [libs/chatchat-server/pyproject.toml:26]() (sse_starlette dependency)

### Token Buffering Strategy

The WebUI accumulates LLM tokens and updates the display on each event:

```python
# dialogue.py lines 455-459
elif d.status == AgentStatus.llm_new_token:
    text += d.choices[0].delta.content or ""
    chat_box.update_msg(
        text.replace("\n", "\n\n"), streaming=True, metadata=metadata
    )
```

This approach balances display smoothness with UI update frequency. Each token triggers one Streamlit rerun, which is acceptable given typical token generation rates (10-50 tokens/second).

**Sources:** [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:455-459]()

## Summary

The streaming and event processing system in Langchain-Chatchat provides:

1. **Real-time responsiveness**: Users see partial responses as they're generated
2. **Transparency**: Tool invocations and observations are displayed during execution
3. **OpenAI compatibility**: Standard SDK can consume the streaming API
4. **Type safety**: Strongly-typed events with clear semantics
5. **Multimodal support**: Images, audio, and video can be streamed alongside text
6. **Error resilience**: Graceful handling of exceptions and network issues

The architecture cleanly separates concerns: agents emit events, the chat layer transforms them to OpenAI format, the API layer provides SSE transport, and the WebUI consumes events to update the display. This modular design allows each layer to be modified or replaced independently.

---

# Page: Multimodal Support

# Multimodal Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/install/README_text2sql.md](docs/install/README_text2sql.md)
- [libs/chatchat-server/chatchat/server/agent/tools_factory/search_local_knowledgebase.py](libs/chatchat-server/chatchat/server/agent/tools_factory/search_local_knowledgebase.py)
- [libs/chatchat-server/chatchat/server/agent/tools_factory/text2image.py](libs/chatchat-server/chatchat/server/agent/tools_factory/text2image.py)
- [libs/chatchat-server/chatchat/server/agent/tools_factory/text2sql.py](libs/chatchat-server/chatchat/server/agent/tools_factory/text2sql.py)
- [libs/chatchat-server/chatchat/server/api_server/chat_routes.py](libs/chatchat-server/chatchat/server/api_server/chat_routes.py)
- [libs/chatchat-server/chatchat/server/chat/chat.py](libs/chatchat-server/chatchat/server/chat/chat.py)
- [libs/chatchat-server/chatchat/server/utils.py](libs/chatchat-server/chatchat/server/utils.py)
- [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py](libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py)
- [libs/chatchat-server/langchain_chatchat/agent_toolkits/all_tools/tool.py](libs/chatchat-server/langchain_chatchat/agent_toolkits/all_tools/tool.py)

</details>



This document covers Langchain-Chatchat's support for multimodal interactions, specifically image-based capabilities including vision model integration, image upload, and image generation. The system supports both image input (via vision-capable LLMs) and image output (via text-to-image generation tools).

For general chat functionality without multimodal features, see [Chat System Core](#6.1). For tool-based image generation specifically, see [Tool Framework](#4.2).

---

## Overview

Chatchat implements multimodal support through three primary mechanisms:

1. **Image Upload**: Users can upload images via file uploader or clipboard paste in the WebUI
2. **Vision Model Integration**: Uploaded images are processed by vision-capable LLMs (image2text models)
3. **Image Generation**: The `text2images` tool generates images from text descriptions

The system uses OpenAI-compatible message formats with `image_url` content type and maintains a `MsgType` classification system to handle different response types including images.

Sources: [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:1-586](), [libs/chatchat-server/chatchat/server/utils.py:454-458]()

---

## Image Upload and Storage

### Upload Mechanisms

The WebUI provides two methods for image input:

**File Upload Widget**
```python
st.file_uploader("上传图片", ["bmp", "jpg", "jpeg", "png"],
                accept_multiple_files=False,
                key="upload_image",
                on_change=on_upload_file_change)
```

**Clipboard Paste**
```python
paste_image = paste_image_button("黏贴图像", key="paste_image")
```

When an image is provided through either method, it is converted to PNG format and stored in session state as a tuple of `(filename, PIL.Image)`.

Sources: [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:271-284]()

### File Upload API

Images are uploaded to the server using an OpenAI-compatible files API:

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "dialogue.py"
    participant FileAPI as "OpenAI Files API<br/>/v1/files"
    participant Storage as "Server Storage"
    
    User->>WebUI: "Upload/Paste Image"
    WebUI->>WebUI: "Convert to PNG BytesIO"
    WebUI->>FileAPI: "client.files.create()<br/>(file_name, content)"
    FileAPI->>Storage: "Store file"
    Storage-->>FileAPI: "file_id"
    FileAPI-->>WebUI: "{'id': file_id, ...}"
    WebUI->>WebUI: "Store upload_image dict"
    
    Note over WebUI: "Ready for vision chat"
```

**Function: `upload_image_file()`**

The `upload_image_file()` function creates a file resource on the server:

```python
def upload_image_file(file_name: str, content: bytes) -> dict:
    '''upload image for vision model using openai sdk'''
    client = openai.Client(base_url=f"{api_address()}/v1", api_key="NONE")
    return client.files.create(file=(file_name, content), purpose="assistants").to_dict()
```

**Function: `get_image_file_url()`**

The URL for accessing the uploaded image:

```python
def get_image_file_url(upload_file: dict) -> str:
    file_id = upload_file.get("id")
    return f"{api_address(True)}/v1/files/{file_id}/content"
```

Sources: [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:89-99]()

---

## Vision Model Integration

### Model Type Detection

The system automatically detects vision-capable models (image2text models) through the model configuration system:

```python
xf_model_type_maps = {
    "image2text_models": lambda xf_models: [k for k, v in xf_models.items()
                                            if "LLM" == v["model_type"]
                                            and "vision" in v["model_ability"]],
}
```

Vision models are distinguished from regular LLMs by having `"vision"` in their `model_ability` field.

Sources: [libs/chatchat-server/chatchat/server/utils.py:85-87]()

### Vision Chat Detection

```mermaid
graph TB
    UserInput["User Input<br/>+ Query<br/>+ upload_image<br/>+ selected_tools"]
    
    CheckVision{"is_vision_chat =<br/>upload_image and<br/>not selected_tools"}
    
    VisionChat["Vision Chat Mode"]
    RegularChat["Regular Chat Mode"]
    
    VisionFormat["Multimodal Content Format<br/>[text, image_url]"]
    TextFormat["Text-only Format<br/>string"]
    
    UserInput --> CheckVision
    CheckVision -->|"True"| VisionChat
    CheckVision -->|"False"| RegularChat
    
    VisionChat --> VisionFormat
    RegularChat --> TextFormat
    
    style VisionChat fill:#f9f9f9
    style RegularChat fill:#f9f9f9
```

The WebUI determines whether to use vision mode based on:
- `upload_image` exists: An image has been uploaded
- `not selected_tools`: No tools are selected (prevents mixing vision with tool use)

Sources: [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:367]()

---

## Multimodal Message Format

### OpenAI-Compatible Content Structure

When vision chat is active, messages use the OpenAI multimodal format:

```python
if is_vision_chat: # multimodal chat
    content = [
        {"type": "text", "text": prompt},
        {"type": "image_url", "image_url": {"url": get_image_file_url(upload_image)}}
    ]
    messages = [{"role": "user", "content": content}]
else:
    messages = history + [{"role": "user", "content": prompt}]
```

**Content Array Elements:**
- **Text element**: `{"type": "text", "text": "<user query>"}`
- **Image element**: `{"type": "image_url", "image_url": {"url": "<file_url>"}}`

The image URL points to the uploaded file resource: `/v1/files/{file_id}/content`

Sources: [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:395-402]()

### WebUI Display

In the WebUI, multimodal user messages are displayed using a combination of Image and Markdown elements:

```python
if is_vision_chat: # multimodal chat
    chat_box.user_say([Image(get_image_file_url(upload_image), width=100), Markdown(prompt)])
else:
    chat_box.user_say(prompt)
```

Sources: [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:369-372]()

### Streaming Behavior

Vision models typically do not support streaming:

```python
stream = not is_vision_chat  # TODO: xinference qwen-vl-chat streaming has issues
params = dict(
    messages=messages,
    model=llm_model,
    stream=stream,
    extra_body=extra_body,
)
```

When `is_vision_chat=True`, the response is received as a complete message rather than streamed chunks.

Sources: [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:421-427](), [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:522-526]()

---

## Message Type System

### MsgType Classification

The system uses a message type classification to handle different response formats:

```python
class MsgType:
    TEXT = 1
    IMAGE = 2
    AUDIO = 3
    VIDEO = 4
```

This classification allows the chat system and WebUI to appropriately handle and display different content types.

Sources: [libs/chatchat-server/chatchat/server/utils.py:454-458]()

### Message Type in Tool Execution

Tools can specify output message types through the tool output:

```python
try:
    tool_output = json.loads(item.tool_output)
    if message_type := tool_output.get("message_type"):
        data["message_type"] = message_type
except:
    ...
```

When a tool returns `{"message_type": MsgType.IMAGE, ...}`, the system recognizes the output as an image and displays it accordingly.

Sources: [libs/chatchat-server/chatchat/server/chat/chat.py:221-226](), [libs/chatchat-server/chatchat/server/chat/chat.py:253-257]()

### Image Display in WebUI

When tool execution returns images (e.g., from `text2images`), they are inserted into the chat:

```python
elif d.status == AgentStatus.tool_end:
    tool_output = d.choices[0].delta.tool_calls[0].tool_output
    if d.message_type == MsgType.IMAGE:
        for url in json.loads(tool_output).get("images", []):
            # Ensure URL includes domain
            if not url.startswith("http"):
                url = f"{api.base_url}/media/{url}"
            chat_box.insert_msg(Image(url), pos=-2)
        chat_box.update_msg(text, streaming=False, expanded=True, state="complete")
```

Sources: [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:476-484]()

---

## Image Generation Tool

### text2images Tool

The `text2images` tool generates images from text descriptions using configured image generation models:

```mermaid
graph TB
    UserQuery["User Query:<br/>'Draw a house with trees'"]
    
    Agent["Agent Execution"]
    
    Tool["text2images Tool"]
    
    Config["Tool Config<br/>get_tool_config('text2images')"]
    ModelInfo["Model Info<br/>get_model_info(model)"]
    
    OpenAIClient["OpenAI Client<br/>images.generate()"]
    
    SaveImage["Save to MEDIA_PATH<br/>/image/{date}/{uid}.png"]
    
    Output["BaseToolOutput<br/>message_type: IMAGE<br/>images: [filename]"]
    
    Display["WebUI Display<br/>Image Component"]
    
    UserQuery --> Agent
    Agent --> Tool
    Tool --> Config
    Tool --> ModelInfo
    Tool --> OpenAIClient
    OpenAIClient --> SaveImage
    SaveImage --> Output
    Output --> Agent
    Agent --> Display
    
    style Tool fill:#f9f9f9
    style Output fill:#f9f9f9
```

**Tool Signature:**

```python
@regist_tool(title="文本生成图片工具", return_direct=True)
def text2images(
    prompt: str = Field(description="用户的描述"),
    n: int = Field(1, description="需生成图片的数量"),
    size: Literal["1024x1024", "768x1344", ...] = Field(description="图片尺寸"),
):
    """根据用户的描述生成图片"""
```

**Return Format:**

```python
return BaseToolOutput(
    {"message_type": MsgType.IMAGE, "images": images}, 
    format="json"
)
```

The tool returns a `BaseToolOutput` with:
- `message_type`: Set to `MsgType.IMAGE` to indicate image content
- `images`: Array of image filenames or URLs

Sources: [libs/chatchat-server/chatchat/server/agent/tools_factory/text2image.py:20-67]()

### Image Storage

Generated images are saved to the media directory:

```python
path = os.path.join(Settings.basic_settings.MEDIA_PATH, "image", today)
os.makedirs(path, exist_ok=True)
filename = f"image/{today}/{uid}.png"
with open(os.path.join(Settings.basic_settings.MEDIA_PATH, filename), "wb") as fp:
    fp.write(base64.b64decode(x.b64_json))
```

Images are organized by date: `MEDIA_PATH/image/YYYY-MM-DD/{uuid}.png`

Sources: [libs/chatchat-server/chatchat/server/agent/tools_factory/text2image.py:56-62]()

---

## BaseToolOutput and Format Control

### BaseToolOutput Class

Tools use `BaseToolOutput` to wrap return values, enabling both structured data and string serialization:

```python
class BaseToolOutput(Serializable):
    """
    LLM requires Tool output as str, but Tool used elsewhere wants structured data.
    Wrapping Tool return value with this class satisfies both needs.
    """
    
    data: Any
    format: str = None
    data_alias: str = ""
    extras: dict = {}
    
    def __str__(self) -> str:
        if self.format == "json":
            return json.dumps(self.data, ensure_ascii=False, indent=2)
        elif hasattr(self, "_format_callable") and callable(self._format_callable):
            return self._format_callable(self)
        else:
            return str(self.data)
```

When the format is `"json"`, the output is serialized as JSON for the LLM to interpret, which is essential for structured outputs like image metadata.

Sources: [libs/chatchat-server/langchain_chatchat/agent_toolkits/all_tools/tool.py:45-72]()

---

## Complete Multimodal Flow

### Vision Input Flow

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "dialogue.py"
    participant FileAPI as "/v1/files"
    participant ChatAPI as "/chat/completions"
    participant VisionModel as "Vision LLM<br/>(image2text)"
    
    User->>WebUI: "Upload/Paste Image"
    WebUI->>FileAPI: "upload_image_file(name, bytes)"
    FileAPI-->>WebUI: "{'id': file_id}"
    
    User->>WebUI: "Enter text query"
    WebUI->>WebUI: "Detect: is_vision_chat = True"
    
    WebUI->>ChatAPI: "POST /chat/completions<br/>messages=[{<br/>  role: 'user',<br/>  content: [<br/>    {type: 'text', text: query},<br/>    {type: 'image_url', url: ...}<br/>  ]<br/>}]"
    
    ChatAPI->>VisionModel: "Process multimodal input"
    VisionModel-->>ChatAPI: "Text response"
    ChatAPI-->>WebUI: "Response (non-streaming)"
    WebUI->>WebUI: "chat_box.update_msg()"
    WebUI-->>User: "Display response"
```

### Image Generation Flow

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "dialogue.py"
    participant Agent as "Agent Executor"
    participant Tool as "text2images"
    participant ImageModel as "Image Gen Model"
    participant Storage as "MEDIA_PATH"
    
    User->>WebUI: "'Draw a house'"
    WebUI->>Agent: "Agent with text2images tool"
    
    Agent->>Tool: "tool_input: {<br/>  prompt: 'house',<br/>  size: '1024x1024'<br/>}"
    
    Tool->>ImageModel: "client.images.generate()"
    ImageModel-->>Tool: "b64_json image data"
    
    Tool->>Storage: "Save to /image/{date}/{uid}.png"
    Storage-->>Tool: "filename"
    
    Tool-->>Agent: "BaseToolOutput({<br/>  message_type: IMAGE,<br/>  images: [filename]<br/>})"
    
    Agent-->>WebUI: "AgentStatus.tool_end<br/>message_type=IMAGE"
    
    WebUI->>WebUI: "Insert Image component"
    WebUI-->>User: "Display generated image"
```

Sources: [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:360-527](), [libs/chatchat-server/chatchat/server/agent/tools_factory/text2image.py:29-67]()

---

## Configuration

### Model Selection

Vision models and image generation models are configured in `model_settings.yaml` and detected based on model capabilities:

- **Vision Models**: Detected as `image2text_models` with `"vision"` in `model_ability`
- **Image Generation Models**: Detected as `text2image_models` with `model_type == "image"`

The WebUI includes both LLM and image2text models in the model selection:

```python
llm_models = list(get_config_models(model_type="llm", platform_name=...))
llm_models += list(get_config_models(model_type="image2text", platform_name=...))
```

Sources: [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:177-186](), [libs/chatchat-server/chatchat/server/utils.py:114-146]()

### Tool Configuration

The `text2images` tool requires configuration in `tool_settings.yaml`:

```yaml
text2images:
  model: "model_name"  # Image generation model to use
```

Sources: [libs/chatchat-server/chatchat/server/agent/tools_factory/text2image.py:36-38]()

---

## Limitations and Considerations

1. **No Tool + Vision**: Vision chat mode is disabled when tools are selected to avoid complexity in mixing multimodal input with tool execution

2. **No Streaming for Vision**: Most vision models do not support streaming responses, so vision chats receive complete responses

3. **Session State Management**: Images are stored in session state and excluded from conversation context serialization to avoid data bloat

4. **Single Image Per Message**: Current implementation supports one image per user message

Sources: [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:33-34](), [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:367](), [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:421]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-build.yaml](.github/workflows/docker-build.yaml)
- [README.md](README.md)
- [README_en.md](README_en.md)
- [docker/.dockerignore](docker/.dockerignore)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/data.tar.gz](docker/data.tar.gz)
- [docker/docker-compose.yaml](docker/docker-compose.yaml)
- [docs/install/README_docker.md](docs/install/README_docker.md)
- [libs/chatchat-server/README.md](libs/chatchat-server/README.md)
- [libs/chatchat-server/README_en.md](libs/chatchat-server/README_en.md)
- [libs/chatchat-server/chatchat/cli.py](libs/chatchat-server/chatchat/cli.py)

</details>



This page covers production deployment of Langchain-Chatchat, including containerized deployment using Docker, model backend configuration, CI/CD pipelines, and operational considerations. For development setup, see [Development](#8). For initial configuration and installation, see [Getting Started](#2).

## Deployment Architecture

Langchain-Chatchat uses a **two-service architecture** for production deployments:

1. **Model Backend Service**: Runs the LLM inference framework (Xinference, Ollama, etc.)
2. **Application Service**: Runs the Chatchat API server and WebUI

This separation allows independent scaling of compute-intensive model inference from the application layer.

### Service Architecture

```mermaid
graph TB
    subgraph "Docker Host"
        subgraph "Xinference Container"
            XinService["xinference-local<br/>Port: 9997<br/>Image: xprobe/xinference:v0.12.3"]
            XinCache["Model Cache<br/>~/xinference"]
            GPU["NVIDIA GPU<br/>runtime: nvidia"]
        end
        
        subgraph "Chatchat Container"
            ChatService["chatchat start -a<br/>Ports: 7861, 8501<br/>Image: chatimage/chatchat"]
            ChatData["CHATCHAT_ROOT<br/>Optional: ~/chatchat"]
        end
        
        HostNetwork["Host Network Mode<br/>network_mode: host"]
    end
    
    subgraph "Client Access"
        Browser["Web Browser"]
        APIClient["API Client"]
    end
    
    Browser -->|":8501"| ChatService
    APIClient -->|":7861"| ChatService
    ChatService -->|"Model API :9997"| XinService
    XinService --> XinCache
    XinService --> GPU
    ChatService --> ChatData
    
    XinService -.-> HostNetwork
    ChatService -.-> HostNetwork
    
    style XinService fill:#f9f9f9
    style ChatService fill:#f9f9f9
    style GPU fill:#f9f9f9
```

**Sources**: [docker/docker-compose.yaml:1-37](), [README.md:304-314](), [docs/install/README_docker.md:1-173]()

### Port Allocation

| Service | Port | Protocol | Purpose |
|---------|------|----------|---------|
| Xinference API | 9997 | HTTP | Model inference endpoint (OpenAI-compatible) |
| Chatchat API | 7861 | HTTP | FastAPI backend server |
| Chatchat WebUI | 8501 | HTTP | Streamlit web interface |

**Sources**: [docker/docker-compose.yaml:7-33](), [README.md:290-293]()

## Docker Compose Deployment

The recommended production deployment method uses Docker Compose to orchestrate both services.

### Prerequisites

1. **Docker and Docker Compose**: Version 2.27.3+ recommended
2. **NVIDIA Container Toolkit**: Required for GPU support
3. **Disk Space**: Minimum 20GB for models and data
4. **GPU**: NVIDIA GPU with CUDA support (optional but recommended)

**Sources**: [docs/install/README_docker.md:9-29]()

### Docker Compose Configuration

The [docker/docker-compose.yaml:1-37]() file defines the complete stack:

```yaml
version: '3.9'
services:
  xinference:
    image: xprobe/xinference:v0.12.3
    restart: always
    command: xinference-local -H 0.0.0.0
    network_mode: "host"
    volumes:
      - ~/xinference:/root/.xinference
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: all
              capabilities: [gpu]
    runtime: nvidia
    
  chatchat:
    image: chatimage/chatchat:0.3.1.3-93e2c87-20240829
    restart: always
    network_mode: "host"
    # volumes:
    #   - ~/chatchat:/root/chatchat_data
```

**Key configuration options**:

- **`network_mode: "host"`**: Both services use host networking for direct port access without port mapping overhead
- **`restart: always`**: Automatic restart on failure or system reboot
- **`volumes`**: Persistent storage for models (Xinference) and data (Chatchat)
- **`runtime: nvidia`**: Enables GPU access in Xinference container

**Sources**: [docker/docker-compose.yaml:1-37]()

### Deployment Steps

#### 1. Prepare Directories

```shell
mkdir -p ~/xinference  # Model cache
mkdir -p ~/chatchat    # Application data (optional)
```

**Sources**: [docs/install/README_docker.md:33-35](), [docs/install/README_docker.md:86-90]()

#### 2. Download Compose Configuration

```shell
wget https://github.com/chatchat-space/Langchain-Chatchat/blob/master/docker/docker-compose.yaml
```

**Sources**: [docs/install/README_docker.md:37-41]()

#### 3. Start Services

```shell
docker-compose up -d
```

This command:
- Downloads container images (first run only)
- Creates and starts both containers
- Configures networking and GPU access
- Mounts persistent volumes

Expected output:
```
[+] Running 2/2
 ✔ Container root-chatchat-1    Started
 ✔ Container root-xinference-1  Started
```

**Sources**: [docs/install/README_docker.md:43-53]()

#### 4. Verify Services

```shell
docker-compose ps
ss -anptl | grep -E '(8501|7861|9997)'
```

All three ports should be listening:
```
LISTEN 0  128  0.0.0.0:9997  0.0.0.0:*
LISTEN 0  128  0.0.0.0:8501  0.0.0.0:*
LISTEN 0  128  0.0.0.0:7861  0.0.0.0:*
```

**Sources**: [docs/install/README_docker.md:55-73]()

### Persistent Data Configuration

To persist Chatchat application data across container restarts, uncomment the volume mount in [docker/docker-compose.yaml:36-37]():

```yaml
chatchat:
  volumes:
    - ~/chatchat:/root/chatchat_data
```

Then initialize the data directory structure:

```shell
cd ~/chatchat
wget https://github.com/chatchat-space/Langchain-Chatchat/blob/master/docker/data.tar.gz
tar -xvf data.tar.gz
```

This creates the following structure:
```
~/chatchat/data/
├── knowledge_base/  # Vector store data
├── logs/           # Application logs
├── media/          # Uploaded files
├── nltk_data/      # NLP resources
└── temp/           # Temporary files
```

**Sources**: [docs/install/README_docker.md:86-143]()

## Container Image Architecture

### Chatchat Image Build Process

The [docker/Dockerfile:1-43]() defines the image build:

```mermaid
graph LR
    Base["python:3.11<br/>Base Image"] --> Env["Environment Setup<br/>Timezone, Dependencies"]
    Env --> Poetry["Install Poetry<br/>Package Manager"]
    Poetry --> Clone["Clone Repository<br/>Langchain-Chatchat"]
    Clone --> Install["poetry install<br/>Install Dependencies"]
    Install --> Init["chatchat init<br/>Generate Config"]
    Init --> Data["Extract data.tar.gz<br/>Initialize KB Files"]
    Data --> Final["Final Image<br/>EXPOSE 7861 8501"]
```

**Key build stages**:

1. **Base Image** ([Dockerfile:2]()): `python:3.11` provides Python runtime
2. **Environment** ([Dockerfile:10-16]()): System packages (git, libgl1, libglib2.0-0)
3. **Poetry Installation** ([Dockerfile:17-22]()): Installed via pipx for reproducible builds
4. **Repository Clone** ([Dockerfile:25]()): Pulls latest Chatchat code
5. **Dependency Installation** ([Dockerfile:28-30]()): `poetry install --with lint,test -E xinference`
6. **Initialization** ([Dockerfile:36-40]()): Runs `chatchat init` and extracts sample data
7. **Entrypoint** ([Dockerfile:43]()): `python cli.py start -a` starts all services

**Sources**: [docker/Dockerfile:1-43]()

### Environment Variables

The container uses these environment variables:

| Variable | Default | Purpose |
|----------|---------|---------|
| `CHATCHAT_ROOT` | `/root/chatchat_data` | Data directory root path |
| `PYTHONPATH` | `/root/Langchain-Chatchat/libs/chatchat-server:...` | Python module search path |
| `PATH` | `/root/.local/bin:...` | Includes Poetry binaries |
| `TZ` | `Asia/Shanghai` | Timezone for logs |

**Sources**: [docker/Dockerfile:7](), [docker/Dockerfile:22](), [docker/Dockerfile:33]()

## CI/CD Pipeline

### Automated Image Building

The [.github/workflows/docker-build.yaml:1-144]() workflow automates multi-platform image builds:

```mermaid
graph TB
    Trigger["Push to master<br/>or PR merge"]
    
    subgraph "Build Pipeline"
        Optimize["Optimize Disk Space<br/>Remove unnecessary tools"]
        Checkout["Checkout Repository"]
        Version["Extract Version<br/>__version__ from __init__.py"]
        Tag["Generate Image Tag<br/>{version}-{commit}-{date}"]
        Setup["Setup QEMU & Buildx<br/>Multi-platform support"]
        Build["Build & Push<br/>AMD64 + ARM64"]
    end
    
    subgraph "Registry Targets"
        DockerHub["Docker Hub<br/>chatimage/chatchat"]
        TencentCCR["Tencent CCR<br/>ccr.ccs.tencentyun.com"]
    end
    
    subgraph "Post-Build"
        UpdateDocs["Update README<br/>docker-compose.yaml"]
        CreatePR["Create Pull Request<br/>Automated PR"]
    end
    
    Trigger --> Optimize
    Optimize --> Checkout
    Checkout --> Version
    Version --> Tag
    Tag --> Setup
    Setup --> Build
    Build --> DockerHub
    Build --> TencentCCR
    DockerHub --> UpdateDocs
    TencentCCR --> UpdateDocs
    UpdateDocs --> CreatePR
```

**Sources**: [.github/workflows/docker-build.yaml:1-144]()

### Image Tagging Strategy

Version tags are generated from three components ([.github/workflows/docker-build.yaml:85-92]()):

```python
# Extracted from workflow
VERSION = __version__  # e.g., "0.3.1.3"
COMMIT = git rev-parse --short HEAD  # e.g., "93e2c87"
DATE = date +%Y%m%d  # e.g., "20240829"

image_tag = f"{VERSION}-{COMMIT}-{DATE}"
# Result: "0.3.1.3-93e2c87-20240829"
```

**Registry locations**:
- **Docker Hub**: `chatimage/chatchat:{tag}`
- **Tencent CCR** (China): `ccr.ccs.tencentyun.com/langchain-chatchat/chatchat:{tag}`

**Sources**: [.github/workflows/docker-build.yaml:85-92](), [.github/workflows/docker-build.yaml:97-107](), [.github/workflows/docker-build.yaml:116-118]()

### Multi-Platform Support

The workflow builds for both AMD64 and ARM64 architectures ([.github/workflows/docker-build.yaml:119-120]()):

```yaml
platforms: |
  linux/amd64, linux/arm64
```

This enables deployment on:
- x86_64 servers (Intel/AMD)
- ARM servers (AWS Graviton, Apple Silicon)
- Development machines (M1/M2 Macs)

**Sources**: [.github/workflows/docker-build.yaml:93-120]()

## Model Backend Configuration

For detailed model backend setup, see [Model Backend Deployment](#7.2). This section covers deployment-specific considerations.

### Xinference Container Configuration

The Xinference service requires specific configuration for production use:

**Volume Mounts** ([docker/docker-compose.yaml:12-15]()):
```yaml
volumes:
  - ~/xinference:/root/.xinference  # Model cache
  # - ~/xinference/cache/huggingface:/root/.cache/huggingface
  # - ~/xinference/cache/modelscope:/root/.cache/modelscope
```

**GPU Configuration** ([docker/docker-compose.yaml:16-23]()):
```yaml
deploy:
  resources:
    reservations:
      devices:
        - driver: nvidia
          count: all
          capabilities: [gpu]
runtime: nvidia
```

**Model Source** ([docker/docker-compose.yaml:24-26]()):
```yaml
# Uncomment to use ModelScope (China) instead of HuggingFace
# environment:
#   - XINFERENCE_MODEL_SRC=modelscope
```

**Sources**: [docker/docker-compose.yaml:3-26]()

### Model Loading Workflow

After deploying Xinference, models must be loaded before Chatchat can function:

1. Access Xinference UI at `http://<host>:9997`
2. Load required models:
   - **LLM model** (e.g., `glm4-chat`, `qwen2-instruct`)
   - **Embedding model** (e.g., `bge-large-zh-v1.5`)
3. Verify models are running via API: `GET http://<host>:9997/v1/models`
4. Update Chatchat configuration to reference loaded models

**Sources**: [docs/install/README_docker.md:75-80](), [README.md:154-212]()

## Environment Configuration

### Configuration File Management

Chatchat uses YAML configuration files stored in `CHATCHAT_ROOT`:

| File | Purpose | Key Settings |
|------|---------|--------------|
| `basic_settings.yaml` | Paths, logging, server | `DEFAULT_BIND_HOST`, `LOG_PATH`, `DATA_PATH` |
| `model_settings.yaml` | Model platforms | `DEFAULT_LLM_MODEL`, `MODEL_PLATFORMS` |
| `kb_settings.yaml` | Knowledge base | `DEFAULT_VS_TYPE`, `CHUNK_SIZE` |
| `tool_settings.yaml` | Tool configurations | Tool enable/disable, API keys |
| `prompt_settings.yaml` | System prompts | Model-specific templates |

**Sources**: [README.md:172-224](), [libs/chatchat-server/README.md:58-71]()

### Network Binding Configuration

By default, Chatchat binds to `127.0.0.1`, restricting access to localhost. For remote access, modify [basic_settings.yaml]()`DEFAULT_BIND_HOST`:

```yaml
# For access via machine IP
DEFAULT_BIND_HOST: 0.0.0.0

# Public host for reverse proxy scenarios
API_SERVER:
  host: 0.0.0.0
  port: 7861
  public_host: your-domain.com  # Optional: for generating public URLs
  public_port: 443
```

**Sources**: [README.md:290-293](), [libs/chatchat-server/README.md:92-98]()

### Command-Line Initialization

The [libs/chatchat-server/chatchat/cli.py:21-77]() provides initialization commands:

```shell
# Set data root directory
export CHATCHAT_ROOT=/path/to/chatchat_data

# Initialize with default config
chatchat init

# Initialize with custom model endpoints
chatchat init \
  --xinference-endpoint http://192.168.1.100:9997/v1 \
  --llm-model qwen2-instruct \
  --embed-model bge-large-zh-v1.5 \
  --recreate-kb
```

**Initialization steps** ([cli.py:48-76]()):
1. Create data directories
2. Copy sample knowledge base
3. Initialize database tables
4. Generate YAML configuration templates
5. Optionally recreate knowledge bases

**Sources**: [libs/chatchat-server/chatchat/cli.py:21-77](), [README.md:170-276]()

## Operational Considerations

### Resource Requirements

**Minimum Requirements**:
- **CPU**: 4 cores
- **RAM**: 8GB (16GB+ recommended with LLM loaded)
- **Disk**: 20GB (50GB+ for multiple models)
- **GPU**: Optional, but significantly improves inference speed

**With GPU**:
- **VRAM**: Depends on model size (8GB for 7B models, 16GB+ for 13B+)
- **CUDA**: Version compatible with chosen LLM framework

**Sources**: [README.md:130-134](), [README_en.md:136-141]()

### Service Management

**Start services**:
```shell
docker-compose up -d
```

**Stop services**:
```shell
docker-compose down
```

**Restart specific service**:
```shell
docker-compose restart chatchat
```

**View logs**:
```shell
docker-compose logs -f chatchat
docker-compose logs -f xinference
```

**Update to latest image**:
```shell
docker-compose pull
docker-compose up -d
```

**Sources**: [docs/install/README_docker.md:43-53](), [docs/install/README_docker.md:144-172]()

### Log Management

Logs are stored in `$CHATCHAT_ROOT/data/logs/` ([cli.py:9]()):

```
logs/
├── chatchat.log          # Main application log
├── api_server.log        # API server specific
└── webui.log            # WebUI specific
```

Configure logging via `basic_settings.yaml`:
```yaml
LOG_PATH: /path/to/logs
LOG_FORMAT: "%(asctime)s - %(filename)s[line:%(lineno)d] - %(levelname)s: %(message)s"
```

**Sources**: [libs/chatchat-server/chatchat/cli.py:9-13]()

### Data Backup

Critical data to backup:

1. **Knowledge Base Data**: `$CHATCHAT_ROOT/data/knowledge_base/`
   - Vector store files (FAISS indices, etc.)
   - Original uploaded documents
   - Metadata database (`info.db`)

2. **Configuration Files**: `$CHATCHAT_ROOT/*_settings.yaml`

3. **Conversation History**: SQLite/PostgreSQL database files

4. **Xinference Models**: `~/xinference/` (large, can be re-downloaded)

**Backup command**:
```shell
tar -czf chatchat-backup-$(date +%Y%m%d).tar.gz \
  $CHATCHAT_ROOT/data/knowledge_base \
  $CHATCHAT_ROOT/*_settings.yaml
```

**Sources**: [docs/install/README_docker.md:119-120]()

### Scaling Considerations

**Horizontal Scaling**:
- Deploy multiple Chatchat instances behind a load balancer
- Share database and vector store via networked storage (Milvus, PostgreSQL)
- Use external model serving platform (e.g., multiple Xinference instances)

**Vertical Scaling**:
- Increase GPU count for Xinference (supports multi-GPU)
- Increase memory for larger models or concurrent requests
- Use faster storage (NVMe) for vector databases

For distributed vector stores, see [Vector Store Backends](#5.2).

## Troubleshooting

### Common Issues

**Port conflicts**:
```shell
# Check if ports are already in use
ss -anptl | grep -E '(8501|7861|9997)'

# Solution: Stop conflicting services or change ports in docker-compose.yaml
```

**GPU not detected**:
```shell
# Verify NVIDIA runtime
docker run --rm --gpus all nvidia/cuda:11.0-base nvidia-smi

# Solution: Install NVIDIA Container Toolkit
```

**Xinference models not loading**:
- Verify sufficient disk space in `~/xinference`
- Check VRAM availability: `nvidia-smi`
- Review Xinference logs: `docker-compose logs xinference`

**Chatchat cannot connect to Xinference**:
- Verify Xinference is running: `curl http://localhost:9997/v1/models`
- Check `model_settings.yaml` has correct `api_base_url`
- Ensure host network mode is enabled

**Sources**: [docs/install/README_docker.md:55-73]()

### Health Checks

**Xinference API**:
```shell
curl http://localhost:9997/v1/models
```

**Chatchat API**:
```shell
curl http://localhost:7861/
```

**WebUI Access**:
```shell
curl -I http://localhost:8501
```

### Version Migration

When upgrading from 0.2.x to 0.3.x:

1. Backup existing knowledge base directory
2. Follow fresh installation steps
3. Copy knowledge base files to new `$CHATCHAT_ROOT/data/knowledge_base/`
4. Recreate vector indices: `chatchat kb -r`

**Warning**: 0.3.x has significant structural changes; migration is not guaranteed to be 100% compatible.

**Sources**: [README.md:315-321](), [README_en.md:494-503]()

## Related Documentation

- **[Docker Deployment](#7.1)**: Detailed Docker setup and configuration
- **[Model Backend Deployment](#7.2)**: Xinference, Ollama, and other model backend setup
- **[CI/CD and Image Building](#7.3)**: Automated build pipeline details
- **[Getting Started](#2)**: Initial installation and configuration
- **[Development](#8)**: Development environment setup

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-build.yaml](.github/workflows/docker-build.yaml)
- [docker/.dockerignore](docker/.dockerignore)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/data.tar.gz](docker/data.tar.gz)
- [docker/docker-compose.yaml](docker/docker-compose.yaml)
- [docs/install/README_docker.md](docs/install/README_docker.md)
- [libs/chatchat-server/README.md](libs/chatchat-server/README.md)
- [libs/chatchat-server/README_en.md](libs/chatchat-server/README_en.md)
- [libs/chatchat-server/chatchat/cli.py](libs/chatchat-server/chatchat/cli.py)

</details>



This page provides a comprehensive guide for deploying Langchain-Chatchat using Docker. Docker deployment offers a simplified setup process that isolates the application from your host system and ensures consistent environments across different installations. This guide covers basic and advanced deployment options, including configuration, volume management, and GPU integration.

## Overview of Docker Deployment Architecture

Langchain-Chatchat's Docker deployment consists of two primary containers orchestrated by `docker-compose`:

1. **chatchat service**: Runs the main application (API server on port 7861, WebUI on port 8501)
2. **xinference service**: Provides LLM and embedding model inference with GPU acceleration (port 9997)

Docker Deployment Architecture:

```mermaid
graph TB
    subgraph "Host System"
        DockerCompose["docker-compose.yaml"]
        HostXinference["~/xinference"]
        HostChatchat["~/chatchat"]
        NVIDIAGPU["NVIDIA GPU<br>runtime: nvidia"]
    end
    
    subgraph "xinference Container"
        XinferenceService["xprobe/xinference:v0.12.3<br>xinference-local -H 0.0.0.0"]
        XinferenceVolume["Volume: /root/.xinference<br>Model cache storage"]
        XinferencePort["Port: 9997"]
    end
    
    subgraph "chatchat Container"
        ChatchatService["chatimage/chatchat:0.3.1.3-93e2c87-20240829<br>ENTRYPOINT: chatchat start -a"]
        ChatchatRoot["CHATCHAT_ROOT=/root/chatchat_data"]
        APIServer["API Server<br>Port: 7861"]
        WebUI["Streamlit WebUI<br>Port: 8501"]
    end
    
    subgraph "User Access"
        Browser["Web Browser"]
        APIClient["API Client"]
    end
    
    DockerCompose -->|starts| XinferenceService
    DockerCompose -->|starts| ChatchatService
    
    HostXinference -->|mounted to| XinferenceVolume
    HostChatchat -->|optional mount| ChatchatRoot
    
    NVIDIAGPU -->|accessed via| XinferenceService
    
    ChatchatService -->|Model API calls| XinferencePort
    
    Browser -->|http://host:8501| WebUI
    Browser -->|http://host:9997| XinferencePort
    APIClient -->|http://host:7861| APIServer
    
    style ChatchatService fill:#f9f9f9
    style XinferenceService fill:#f9f9f9
```

Sources: [docker/docker-compose.yaml:1-37](), [docker/Dockerfile:6-7](), [docker/Dockerfile:42-43]()

## Prerequisites

Before deploying Langchain-Chatchat with Docker, ensure you have the following prerequisites installed:

1. **Docker Engine**: Latest stable version
2. **Docker Compose**: Version 2.0+ recommended
3. **NVIDIA Container Toolkit** (for GPU support): Required for GPU acceleration

### GPU Support Setup

For GPU acceleration support, the NVIDIA Container Toolkit must be properly installed and configured:

```mermaid
flowchart TD
    A["Install NVIDIA Drivers"] --> B["Install NVIDIA Container Toolkit"]
    B --> C["Configure Docker to use NVIDIA Runtime"]
    C --> D["Restart Docker Service"]
    D --> E["Verify GPU Support<br>nvidia-smi"]
```

Sources: [docs/install/README_docker.md:25-29]()

## Quick Deployment

The fastest way to deploy Langchain-Chatchat is using the pre-built Docker images with docker-compose.

### Step 1: Create Directory Structure

Create directories for Xinference model storage:

```bash
mkdir -p ~/xinference
```

Sources: [docs/install/README_docker.md:30-35]()

### Step 2: Download Docker Compose Configuration

Download the [docker/docker-compose.yaml:1-37]() file:

```bash
cd ~
wget https://github.com/chatchat-space/Langchain-Chatchat/raw/master/docker/docker-compose.yaml
```

For users in China, the docker-compose.yaml includes a Tencent CCR mirror registry configuration that can be uncommented for faster downloads:

```yaml
# image: chatimage/chatchat:0.3.1.3-93e2c87-20240829
image: ccr.ccs.tencentyun.com/chatchat/chatchat:0.3.1.3-93e2c87-20240829
```

Sources: [docs/install/README_docker.md:37-41](), [docker/docker-compose.yaml:28-29]()

### Step 3: Start the Services

Launch both services using docker-compose:

```bash
docker-compose up -d
```

This command starts both the Xinference and ChatChat containers in detached mode.

Sources: [docs/install/README_docker.md:43-53]()

### Step 4: Verify Deployment

Check that all services are running correctly:

```bash
docker-compose ps
ss -anptl | grep -E '(8501|7861|9997)'
```

You should see both containers running and the ports 8501 (WebUI), 7861 (API), and 9997 (Xinference) listening.

Sources: [docs/install/README_docker.md:55-72]()

### Step 5: Initialize Models and Access Applications

**Model Setup in Xinference**:

1. Access Xinference UI at `http://<your_ip>:9997`
2. Launch the required models:
   - **LLM Model**: e.g., `glm4-chat` (default in [model_settings.yaml]())
   - **Embedding Model**: e.g., `bge-large-zh-v1.5` (default in [model_settings.yaml]())

**Access ChatChat**:

Once models are running, access the ChatChat WebUI at `http://<your_ip>:8501`. The application will automatically connect to Xinference at `http://127.0.0.1:9997/v1` (configured in `model_settings.yaml`).

Sources: [docs/install/README_docker.md:74-80](), [libs/chatchat-server/chatchat/cli.py:22-27]()

## Docker Compose Configuration

The [docker/docker-compose.yaml:1-37]() file defines the configuration for both services:

| Service | Image | Command | Ports | Network Mode | Volumes | GPU Configuration |
|---------|-------|---------|-------|--------------|---------|------------------|
| xinference | xprobe/xinference:v0.12.3 | `xinference-local -H 0.0.0.0` | 9997 | host | `~/xinference:/root/.xinference` | `runtime: nvidia`, `count: all`, `capabilities: [gpu]` |
| chatchat | chatimage/chatchat:0.3.1.3-93e2c87-20240829 | `chatchat start -a` | 7861, 8501 | host | `~/chatchat:/root/chatchat_data` (optional) | Via xinference |

### Service Configuration Details

**Xinference Service** [docker/docker-compose.yaml:3-23]():
- Uses host networking (`network_mode: "host"`) for direct port exposure
- GPU allocation via `deploy.resources.reservations.devices` with `driver: nvidia`
- Model cache persisted in `~/xinference` volume
- Optional environment variable `XINFERENCE_MODEL_SRC=modelscope` to use ModelScope instead of HuggingFace

**ChatChat Service** [docker/docker-compose.yaml:27-37]():
- Exposes API server (7861) and WebUI (8501) via host networking
- Environment variable `CHATCHAT_ROOT=/root/chatchat_data` defines data directory
- Optional volume mount for data persistence
- Alternative China mirror: `ccr.ccs.tencentyun.com/langchain-chatchat/chatchat:0.3.1.3-93e2c87-20240829`

Sources: [docker/docker-compose.yaml:1-37]()

## Advanced Deployment

For production deployments or more customized setups, you may want to configure data persistence and customize the deployment.

### Data Persistence Configuration

To ensure that your data persists across container restarts and updates, configure volume mappings:

1. For ChatChat data:

```yaml
volumes:
  - ~/chatchat:/root/chatchat_data
```

2. For Xinference model cache:

```yaml
volumes:
  - ~/xinference:/root/.xinference
  - ~/xinference/cache/huggingface:/root/.cache/huggingface
  - ~/xinference/cache/modelscope:/root/.cache/modelscope
```

Sources: [docker/docker-compose.yaml:10-16](), [docker/docker-compose.yaml:35-37](), [docs/install/README_docker.md:82-142]()

### Initializing Data Directory

For a fresh installation with data persistence, you need to initialize the data directory:

```bash
mkdir -p ~/chatchat
wget https://github.com/chatchat-space/Langchain-Chatchat/blob/master/docker/data.tar.gz
tar -xvf data.tar.gz -C ~/chatchat
```

This creates the necessary directory structure and includes sample files for the knowledge base.

Sources: [docs/install/README_docker.md:86-142](), [docker/Dockerfile:39-40]()

### Container Network Configuration

By default, the docker-compose.yaml uses `network_mode: "host"` for simplicity. For more secure or complex deployments, you can switch to using regular port mappings:

```yaml
# For xinference
# network_mode: "host"
ports:
  - "9997:9997"

# For chatchat
# network_mode: "host" 
ports:
  - "7861:7861"
  - "8501:8501"
```

Sources: [docker/docker-compose.yaml:6-9](), [docker/docker-compose.yaml:30-34]()

## Docker Image Details

### ChatChat Image Build Process

The ChatChat image [docker/Dockerfile:1-43]() is built from `python:3.11` base and follows this build sequence:

Docker Image Build Steps:

```mermaid
flowchart TD
    Base["FROM python:3.11<br>WORKDIR /root"] --> Env["ENV CHATCHAT_ROOT=/root/chatchat_data"]
    Env --> SystemDeps["System Dependencies<br>apt-get: git, libgl1, libglib2.0-0"]
    SystemDeps --> PythonTools["Python Tools<br>pip install pipx<br>pipx install poetry"]
    PythonTools --> AddPath["ENV PATH=/root/.local/bin:$PATH"]
    AddPath --> Clone["git clone<br>Langchain-Chatchat repo"]
    Clone --> WorkDir["WORKDIR<br>/root/Langchain-Chatchat/libs/chatchat-server"]
    WorkDir --> PoetryConfig["poetry config virtualenvs.create false"]
    PoetryConfig --> PoetryInstall["poetry install<br>--with lint,test -E xinference"]
    PoetryInstall --> PythonPath["ENV PYTHONPATH=<br>/root/Langchain-Chatchat/libs/chatchat-server"]
    PythonPath --> Init["python cli.py init<br>Initialize config templates"]
    Init --> DataTar["ADD data.tar.gz $CHATCHAT_ROOT/<br>Extract sample KB data"]
    DataTar --> Expose["EXPOSE 7861 8501"]
    Expose --> Entrypoint["ENTRYPOINT<br>python cli.py start -a"]
```

**Key Configuration**:
- `CHATCHAT_ROOT=/root/chatchat_data` [docker/Dockerfile:7]() - Default data directory
- `poetry install -E xinference` [docker/Dockerfile:30]() - Includes Xinference client dependencies
- `python cli.py init` [docker/Dockerfile:37]() - Runs [libs/chatchat-server/chatchat/cli.py:21-77]() to generate default YAML configs
- `data.tar.gz` [docker/Dockerfile:40]() - Contains pre-initialized knowledge base samples and directory structure

Sources: [docker/Dockerfile:1-43](), [docker/.dockerignore:1-13]()

### Xinference Image Configuration

The Xinference container [docker/docker-compose.yaml:3-26]() provides model inference with GPU support:

Xinference GPU Configuration:

```mermaid
flowchart LR
    XinferenceImage["xprobe/xinference:v0.12.3"] --> Command["xinference-local -H 0.0.0.0"]
    Command --> RuntimeConfig["runtime: nvidia"]
    RuntimeConfig --> DeployConfig["deploy.resources.reservations.devices"]
    DeployConfig --> GPUDriver["driver: nvidia"]
    DeployConfig --> GPUCount["count: all"]
    DeployConfig --> GPUCap["capabilities: gpu"]
    
    VolumeMount["~/xinference:/root/.xinference"] --> ModelCache["Model Cache Storage"]
    
    EnvVar["XINFERENCE_MODEL_SRC=modelscope"] -.->|optional| ModelSource["Switch to ModelScope registry"]
```

**GPU Configuration** [docker/docker-compose.yaml:16-23]():
```yaml
deploy:
  resources:
    reservations:
      devices:
        - driver: nvidia
          count: all
          capabilities: [gpu]
runtime: nvidia
```

**Model Source Options** [docker/docker-compose.yaml:24-26]():
- Default: HuggingFace
- Alternative: Set `XINFERENCE_MODEL_SRC=modelscope` for ModelScope (recommended for China)

Sources: [docker/docker-compose.yaml:3-26]()

## Automated Image Builds and Updates

### CI/CD Pipeline

Docker images are automatically built and published via GitHub Actions [.github/workflows/docker-build.yaml:1-144]() on every push to the `master` branch:

Automated Docker Build Pipeline:

```mermaid
flowchart TD
    GitPush["Push to master branch"] --> Trigger["docker-build.yaml workflow"]
    Trigger --> DiskOpt["Optimize Disk Space<br>Free up ~40GB"]
    DiskOpt --> Checkout["Checkout Repository"]
    Checkout --> GetVersion["Extract version from<br>chatchat/__init__.py"]
    GetVersion --> SetTag["Set image tag:<br>VERSION-COMMIT-DATE"]
    SetTag --> SetupQEMU["Setup QEMU<br>Multi-platform support"]
    SetupQEMU --> SetupBuildx["Setup Docker Buildx"]
    SetupBuildx --> LoginHub["Login to Docker Hub<br>chatimage/chatchat"]
    LoginHub --> LoginCCR["Login to Tencent CCR<br>ccr.ccs.tencentyun.com"]
    LoginCCR --> Build["Build and push<br>platforms: linux/amd64, linux/arm64"]
    Build --> UpdateDocs["Update docker-compose.yaml<br>with new image tag"]
    UpdateDocs --> CreatePR["Create Pull Request<br>with updated tag"]
```

**Image Tag Format** [.github/workflows/docker-build.yaml:88-92]():
```bash
VERSION-COMMIT_HASH-YYYYMMDD
# Example: 0.3.1.3-93e2c87-20240829
```

**Dual Registry Publishing** [.github/workflows/docker-build.yaml:97-124]():
1. Docker Hub: `chatimage/chatchat:<tag>`
2. Tencent CCR (China): `ccr.ccs.tencentyun.com/langchain-chatchat/chatchat:<tag>`

### Updating Deployed Containers

To update to the latest image:

```bash
# Pull latest images
docker-compose pull

# Recreate containers with new images
docker-compose down
docker-compose up -d
```

Check latest versions in [libs/chatchat-server/README.md:44-47]() or on Docker Hub registry.

Sources: [.github/workflows/docker-build.yaml:1-144](), [libs/chatchat-server/README.md:44-47]()

## Troubleshooting

### Common Issues and Solutions

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Container fails to start | Insufficient memory/disk space | Check system resources with `docker stats` |
| GPU not detected | NVIDIA Container Toolkit misconfiguration | Verify with `nvidia-smi` and check runtime configuration |
| Port conflicts | Another service using the same ports | Change ports or stop conflicting services |
| Xinference connection error | Xinference container not started | Ensure xinference is running before using ChatChat |
| Data persistence issues | Incorrect volume mapping | Check volume paths and permissions |

Sources: [docs/install/README_docker.md:72-80](), [docker/docker-compose.yaml:1-37]()

### Checking Logs

For troubleshooting issues with the containers, check the logs:

```bash
# View logs for ChatChat container
docker-compose logs chatchat

# View logs for Xinference container
docker-compose logs xinference

# Follow logs in real-time
docker-compose logs -f
```

## Conclusion

Docker deployment provides a streamlined method for setting up Langchain-Chatchat that minimizes configuration complexities and ensures consistent environments. By following this guide, you should be able to successfully deploy and manage a Langchain-Chatchat instance using Docker.

For information about setting up a development environment instead of using Docker, see [Development Environment Setup](#3.2).

---

# Page: Model Backend Deployment

# Model Backend Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [docs/contributing/README.md](docs/contributing/README.md)
- [docs/contributing/README_dev.md](docs/contributing/README_dev.md)
- [docs/contributing/code.md](docs/contributing/code.md)
- [docs/install/README_xinference.md](docs/install/README_xinference.md)
- [docs/install/README_xinference_en.md](docs/install/README_xinference_en.md)
- [libs/chatchat-server/chatchat/server/knowledge_base/utils.py](libs/chatchat-server/chatchat/server/knowledge_base/utils.py)

</details>



## Purpose and Scope

This page covers the deployment and configuration of model inference backends for production use with Langchain-Chatchat. Starting from version 0.3.0, Chatchat operates as a client to separately deployed model serving frameworks rather than loading models directly. This architectural separation enables better scalability, GPU resource management, and support for heterogeneous deployment scenarios.

For initial setup instructions, see [Model Backend Setup](#2.3). For containerized deployment of the complete stack, see [Docker Deployment](#7.1).

---

## Architecture Overview

Langchain-Chatchat connects to model backends through OpenAI-compatible REST APIs. Each backend runs as an independent service, potentially on different hardware, with Chatchat routing requests based on configuration in `model_settings.yaml`.

```mermaid
graph TB
    subgraph "Chatchat Application"
        API["API Server<br/>Port 7861"]
        Settings["model_settings.yaml<br/>MODEL_PLATFORMS<br/>DEFAULT_LLM_MODEL"]
        LoadBalancer["Model Request Router<br/>create_models_from_config()"]
    end
    
    subgraph "Model Backend Infrastructure"
        Xinference["Xinference<br/>Port 9997<br/>/v1/chat/completions<br/>/v1/embeddings"]
        Ollama["Ollama<br/>Port 11434<br/>/api/chat<br/>/api/embeddings"]
        OneAPI["One API<br/>Port 3000<br/>Multi-provider proxy"]
        LocalAI["LocalAI<br/>Custom port<br/>OpenAI-compatible"]
        FastChat["FastChat<br/>Custom port<br/>OpenAI-compatible"]
    end
    
    subgraph "Model Storage"
        XinModels["Model Cache<br/>~/.xinference"]
        OllamaModels["Model Cache<br/>~/.ollama"]
        LocalModels["Local Model Files<br/>/path/to/models"]
    end
    
    subgraph "Compute Resources"
        GPU1["GPU Node 1<br/>CUDA runtime"]
        GPU2["GPU Node 2<br/>CUDA runtime"]
        CPU["CPU Nodes<br/>GGUF models"]
    end
    
    API --> Settings
    API --> LoadBalancer
    LoadBalancer -->|HTTP POST| Xinference
    LoadBalancer -->|HTTP POST| Ollama
    LoadBalancer -->|HTTP POST| OneAPI
    LoadBalancer -->|HTTP POST| LocalAI
    LoadBalancer -->|HTTP POST| FastChat
    
    Xinference --> XinModels
    Xinference --> GPU1
    Xinference --> CPU
    
    Ollama --> OllamaModels
    Ollama --> GPU2
    Ollama --> CPU
    
    LocalAI --> LocalModels
    FastChat --> LocalModels
    
    style Settings fill:#fff9e6
    style LoadBalancer fill:#e1f5ff
```

**Sources:** [README.md:99-119](), [README.md:154-162]()

### Backend Comparison

The following table summarizes the capabilities of supported model backends:

| Feature | Xinference | Ollama | LocalAI | FastChat | One API |
|---------|-----------|---------|---------|----------|---------|
| OpenAI API Compatible | ✅ | ✅ | ✅ | ✅ | ✅ |
| Acceleration Engines | GPTQ, GGML, vLLM, TensorRT, mlx | GGUF, GGML | GPTQ, GGML, vLLM, TensorRT | vLLM | N/A (proxy) |
| Model Types | LLM, Embedding, Rerank, Vision, Audio, Text-to-Image | LLM, Vision, Text-to-Image | LLM, Embedding, Rerank, Vision, Audio, Text-to-Image | LLM, Vision | All (proxy) |
| Function Calling | ✅ | ✅ | ✅ | ❌ | Varies |
| Cluster Support | ✅ | ❌ | ✅ | ❌ | N/A |
| GPU Heterogeneity | ✅ | ❌ | ✅ | ❌ | N/A |
| Auto Model Download | ✅ | ✅ | ✅ | ❌ | N/A |
| Best For | Production clusters, multiple model types | Single-node, GGUF models | Flexibility, CPU inference | Simple LLM serving | Cloud API aggregation |

**Sources:** [README.md:105-115]()

---

## Xinference Deployment

Xinference is the recommended production backend for Langchain-Chatchat due to its comprehensive model support, cluster capabilities, and enterprise features.

### Installation and Environment Setup

Xinference must be installed in a **separate Python environment** from Chatchat to avoid dependency conflicts.

```bash
# Create dedicated Xinference environment
conda create -n xinference python=3.10
conda activate xinference

# Install Xinference with GPU support
pip install "xinference[all]"

# For specific acceleration backends:
pip install "xinference[transformers]"  # For PyTorch models
pip install "xinference[vllm]"          # For vLLM acceleration
pip install "xinference[ggml]"          # For GGML/GGUF models
```

**Sources:** [README.md:166-168](), [docs/install/README_xinference.md:24-30]()

### Starting Xinference Service

Xinference can run in local mode (single node) or distributed mode (cluster).

#### Local Mode

```bash
# Start local service (default port 9997)
xinference-local

# Start with specific host and port
xinference-local --host 0.0.0.0 --port 9997

# Start with specific model cache directory
export XINFERENCE_HOME=/path/to/model/cache
xinference-local
```

#### Distributed Mode

For production deployments requiring horizontal scaling:

```bash
# On supervisor node
xinference-supervisor -H 0.0.0.0 -p 9997

# On worker nodes (repeat for each worker)
xinference-worker -e http://supervisor-host:9997
```

The supervisor coordinates model distribution and request routing across workers. Each worker can be configured with specific GPU resources.

**Sources:** [README.md:163-164](), [docs/install/README_xinference.md:32-36]()

### Model Registration and Loading

Xinference supports both built-in models (auto-downloaded) and custom model registration for locally stored models.

#### Built-in Models

Built-in models are automatically downloaded when launched. View available models at [Xinference Model Hub](https://inference.readthedocs.io/en/latest/models/builtin/index.html).

```bash
# Launch via CLI
xinference launch --model-name qwen2-instruct --size-in-billions 7 --model-format pytorch

# Or via Web UI at http://localhost:9997/ui/
```

#### Custom Model Registration

For models already downloaded locally, register them via the API:

```bash
curl 'http://127.0.0.1:9997/v1/model_registrations/LLM' \
  -H 'Content-Type: application/json' \
  --data-raw '{
    "model": {
      "version": 1,
      "model_name": "custom-glm4-9b",
      "context_length": 8192,
      "model_lang": ["en", "zh"],
      "model_ability": ["generate", "chat"],
      "model_family": "glm4-chat",
      "model_specs": [{
        "model_uri": "/path/to/glm-4-9b-chat",
        "model_size_in_billions": 9,
        "model_format": "pytorch",
        "quantizations": ["none"]
      }],
      "prompt_style": {
        "style_name": "CHATGLM3",
        "roles": ["user", "assistant"],
        "stop": ["<|endoftext|>", "<|user|>"],
        "stop_token_ids": [151329, 151336, 151338]
      }
    },
    "persist": true
  }'
```

Then launch the registered model:

```bash
curl 'http://127.0.0.1:9997/v1/models' \
  -H 'Content-Type: application/json' \
  --data-raw '{
    "model_name": "custom-glm4-9b",
    "model_type": "LLM",
    "model_engine": "Transformers",
    "n_gpu": "auto",
    "replica": 1
  }'
```

**Sources:** [docs/install/README_xinference.md:38-101](), [README.md:122-124]()

#### Embedding Model Registration

```bash
curl 'http://127.0.0.1:9997/v1/model_registrations/embedding' \
  -H 'Content-Type: application/json' \
  --data-raw '{
    "model": {
      "model_name": "custom-bge-large-zh",
      "dimensions": 1024,
      "max_tokens": 512,
      "model_uri": "/path/to/bge-large-zh-v1.5",
      "language": ["en", "zh"]
    },
    "persist": true
  }'
```

**Sources:** [docs/install/README_xinference.md:59-79]()

### GPU Configuration

Xinference provides flexible GPU allocation strategies:

```bash
# Auto-detect and use all available GPUs
xinference launch --model-name qwen2-instruct --n-gpu auto

# Use specific GPUs
xinference launch --model-name qwen2-instruct --gpu-idx 0,1

# Specify number of GPUs
xinference launch --model-name qwen2-instruct --n-gpu 2

# CPU-only inference (for GGUF models)
xinference launch --model-name qwen2-instruct --n-gpu 0
```

For cluster deployments, configure GPU resources per worker node during worker startup.

---

## Ollama Deployment

Ollama specializes in GGUF/GGML quantized models with simple CLI-based management, ideal for single-node deployments or development environments.

### Installation

```bash
# Linux
curl -fsSL https://ollama.com/install.sh | sh

# macOS
brew install ollama

# Windows
# Download installer from https://ollama.com/download
```

Ollama installs as a system service and starts automatically on port 11434.

**Sources:** [README.md:105-115]()

### Model Management

Ollama's model library is available at [https://ollama.com/library](https://ollama.com/library).

```bash
# Pull and run a model
ollama pull qwen2:7b
ollama run qwen2:7b

# List available models
ollama list

# Remove a model
ollama rm qwen2:7b

# Show model information
ollama show qwen2:7b
```

### Custom Model Import

Import models from other formats (PyTorch, Safetensors) using Modelfiles:

```dockerfile
# Modelfile
FROM /path/to/model/weights

TEMPLATE """[INST] {{ .Prompt }} [/INST]"""
PARAMETER stop "[INST]"
PARAMETER stop "[/INST]"
```

```bash
ollama create custom-model -f Modelfile
```

### Service Configuration

Ollama configuration via environment variables:

```bash
# Custom host and port
export OLLAMA_HOST=0.0.0.0:11434

# GPU selection
export CUDA_VISIBLE_DEVICES=0,1

# Model cache directory
export OLLAMA_MODELS=/path/to/model/cache

# Restart service
systemctl restart ollama
```

**Sources:** [README.md:109-115]()

---

## One API Deployment

One API aggregates multiple cloud LLM providers (OpenAI, Claude, Azure, etc.) behind a unified OpenAI-compatible interface, useful for hybrid cloud/local deployments.

### Installation

```bash
# Docker deployment (recommended)
docker run -d \
  --name one-api \
  -p 3000:3000 \
  -v /path/to/data:/data \
  justsong/one-api:latest

# Access at http://localhost:3000
# Default credentials: root / 123456
```

### Provider Configuration

1. **Add Providers**: Navigate to Channels → Add Channel
2. **Configure API Keys**: Add keys for OpenAI, Anthropic, Azure, etc.
3. **Set Model Mapping**: Map internal model names to provider endpoints
4. **Enable Load Balancing**: Configure multiple channels for the same model

### Token Management

One API provides token-based access control:

```bash
# Create tokens via Web UI: Tokens → Add Token
# Configure token quotas, rate limits, and allowed models
```

Use the generated token as the API key when configuring Chatchat.

**Sources:** [README.md:117-119]()

---

## LocalAI and FastChat Deployment

### LocalAI

LocalAI provides OpenAI-compatible API for multiple model formats with strong CPU inference support.

```bash
# Docker deployment
docker run -p 8080:8080 \
  -v /path/to/models:/models \
  localai/localai:latest

# Models are automatically loaded from /models directory
# Configuration via models/*.yaml files
```

### FastChat

FastChat serves models using vLLM backend for optimized inference.

```bash
# Install FastChat
pip install "fschat[model_worker,webui]"

# Start controller
python -m fastchat.serve.controller

# Start model worker
python -m fastchat.serve.model_worker \
  --model-path /path/to/model \
  --device cuda

# Start OpenAI API server
python -m fastchat.serve.openai_api_server \
  --host 0.0.0.0 --port 8000
```

**Sources:** [README.md:105-115]()

---

## Chatchat Integration Configuration

Once model backends are deployed, configure Chatchat to connect to them via `model_settings.yaml`.

### Configuration Schema

```mermaid
graph LR
    subgraph "model_settings.yaml Structure"
        Root["Settings"]
        Defaults["Default Models<br/>DEFAULT_LLM_MODEL<br/>DEFAULT_EMBEDDING_MODEL"]
        Platforms["MODEL_PLATFORMS<br/>List of PlatformConfig"]
        
        Platform1["Platform Entry"]
        Name["platform_name: str"]
        Type["platform_type: str"]
        BaseURL["api_base_url: str"]
        Key["api_key: str"]
        Models["Model Lists"]
        
        LLMs["llm_models: List[str]"]
        Embeds["embed_models: List[str]"]
        Images["image_models: List[str]"]
        Rerank["reranking_models: List[str]"]
    end
    
    Root --> Defaults
    Root --> Platforms
    Platforms --> Platform1
    Platform1 --> Name
    Platform1 --> Type
    Platform1 --> BaseURL
    Platform1 --> Key
    Platform1 --> Models
    Models --> LLMs
    Models --> Embeds
    Models --> Images
    Models --> Rerank
```

**Sources:** [README.md:200-212]()

### Example Configuration

Edit `$CHATCHAT_ROOT/data/model_settings.yaml`:

```yaml
# Default model selection
DEFAULT_LLM_MODEL: qwen2-instruct
DEFAULT_EMBEDDING_MODEL: bge-large-zh-v1.5

# Model platform configurations
MODEL_PLATFORMS:
  - platform_name: xinference
    platform_type: xinference
    api_base_url: http://192.168.1.100:9997/v1
    api_key: EMPTY
    api_concurrencies: 5
    llm_models:
      - qwen2-instruct
      - glm-4-chat
    embed_models:
      - bge-large-zh-v1.5
    image_models: []
    reranking_models:
      - bge-reranker-large
    speech2text_models: []
    tts_models: []

  - platform_name: ollama
    platform_type: ollama
    api_base_url: http://192.168.1.101:11434/v1
    api_key: EMPTY
    api_concurrencies: 3
    llm_models:
      - llama3:8b
      - qwen2:7b
    embed_models:
      - nomic-embed-text
    image_models: []
    reranking_models: []
    speech2text_models: []
    tts_models: []

  - platform_name: oneapi
    platform_type: oneapi
    api_base_url: http://localhost:3000/v1
    api_key: sk-xxxxxxxxxxxxxx
    api_concurrencies: 10
    llm_models:
      - gpt-4-turbo
      - claude-3-opus
    embed_models:
      - text-embedding-3-large
    image_models: []
    reranking_models: []
    speech2text_models: []
    tts_models: []
```

**Sources:** [README.md:200-224](), [docs/install/README_xinference.md:139-158]()

### Model Request Routing

Chatchat's model router (`create_models_from_config`) implements load balancing when multiple platforms provide the same model:

```mermaid
graph TB
    Request["User Request<br/>model: qwen2-instruct"]
    Router["Model Router<br/>create_models_from_config()"]
    
    subgraph "Platform Selection"
        Lookup["Find Platforms<br/>with model"]
        Balance["Load Balance<br/>based on api_concurrencies"]
        Select["Select Platform"]
    end
    
    subgraph "Available Platforms"
        Xin["Xinference<br/>qwen2-instruct<br/>concurrency: 5"]
        Ollama["Ollama<br/>qwen2:7b<br/>concurrency: 3"]
    end
    
    Request --> Router
    Router --> Lookup
    Lookup --> Xin
    Lookup --> Ollama
    Lookup --> Balance
    Balance --> Select
    Select --> SelectedPlatform["Selected Platform<br/>Forward Request"]
    
    SelectedPlatform -->|"POST /v1/chat/completions"| Backend["Backend API"]
```

The router maintains connection pools per platform and distributes requests based on configured `api_concurrencies` values.

**Sources:** [README.md:200-212]()

### Configuration Reload

Chatchat automatically detects changes to YAML configuration files and reloads them without requiring service restart. File modification timestamps are checked before each request.

**Sources:** [README.md:172-173]()

---

## Production Deployment Considerations

### Resource Allocation

#### GPU Memory Management

Calculate required VRAM per model:

| Model Size | Format | Precision | VRAM (GB) | Recommended GPU |
|-----------|--------|-----------|-----------|-----------------|
| 7B | PyTorch | FP16 | ~14 | RTX 3090 (24GB) |
| 7B | PyTorch | INT8 | ~8 | RTX 3060 (12GB) |
| 7B | GGUF | Q4_K_M | ~5 | GTX 1660 Ti (6GB) |
| 13B | PyTorch | FP16 | ~26 | A100 (40GB) |
| 13B | GGUF | Q4_K_M | ~8 | RTX 3090 (24GB) |
| 70B | PyTorch | FP16 | ~140 | A100 (80GB) x2 |
| 70B | GGUF | Q4_K_M | ~40 | A100 (80GB) |

For embedding models:
- Small models (< 100M params): ~1GB VRAM
- Base models (110M-400M params): ~2-4GB VRAM
- Large models (> 400M params): ~4-8GB VRAM

#### CPU Fallback

GGUF models can run efficiently on CPU for development or low-throughput scenarios:

```bash
# Xinference CPU inference
xinference launch --model-name qwen2-instruct --n-gpu 0

# Ollama automatically uses CPU if no GPU available
ollama run qwen2:7b
```

Expect 10-50 tokens/second on modern CPUs (depends on quantization and model size).

### High Availability

#### Multi-Replica Deployment

Deploy multiple backend instances for fault tolerance:

```yaml
MODEL_PLATFORMS:
  - platform_name: xinference-primary
    api_base_url: http://backend1.internal:9997/v1
    llm_models: [qwen2-instruct]
    
  - platform_name: xinference-secondary
    api_base_url: http://backend2.internal:9997/v1
    llm_models: [qwen2-instruct]
```

Chatchat automatically distributes load and retries on failure.

#### Health Checks

Implement health check endpoints for each backend:

```bash
# Xinference health check
curl http://localhost:9997/v1/models

# Ollama health check  
curl http://localhost:11434/api/tags

# One API health check
curl http://localhost:3000/api/status
```

Integrate with orchestration systems (Kubernetes, Docker Swarm) for automatic restarts.

### Monitoring and Observability

#### Log Aggregation

Xinference logs include:
- Model loading events
- Request latency metrics
- GPU memory utilization
- Error traces

Enable verbose logging:

```bash
export XINFERENCE_LOG_LEVEL=DEBUG
xinference-local
```

#### Metrics Collection

Key metrics to monitor:

- **Request rate**: requests/second per model
- **Latency**: p50, p95, p99 response times
- **GPU utilization**: percentage per device
- **GPU memory**: used/total per device
- **Queue depth**: pending requests per model
- **Error rate**: failed requests/total requests

Xinference exposes metrics at `/v1/cluster/metrics` in JSON format.

### Security

#### Network Isolation

Deploy model backends on internal networks:

```yaml
# Chatchat accesses backends via internal IPs
MODEL_PLATFORMS:
  - api_base_url: http://10.0.1.100:9997/v1  # Internal only
```

Configure firewall rules to prevent external access to backend ports (9997, 11434, etc.).

#### API Key Management

For One API and cloud providers, use environment variables:

```bash
export ONEAPI_KEY=$(cat /run/secrets/oneapi_key)
```

Update `model_settings.yaml` to reference:

```yaml
api_key: ${ONEAPI_KEY}
```

Rotate keys periodically and use different keys per environment (dev/staging/prod).

---

## Troubleshooting

### Connection Errors

**Symptom**: `Failed to connect to model backend`

**Solutions**:
1. Verify backend service is running:
   ```bash
   curl http://localhost:9997/v1/models
   ```
2. Check firewall rules allow Chatchat → backend communication
3. Verify `api_base_url` in `model_settings.yaml` matches backend listen address
4. For Docker deployments, ensure services are on same network

**Sources:** [README.md:154-168]()

### Model Loading Failures

**Symptom**: `Model not found` or `Failed to load model`

**Solutions**:
1. Verify model is registered:
   ```bash
   curl http://localhost:9997/v1/models
   ```
2. Check model name matches exactly (case-sensitive)
3. Verify model files exist at specified path
4. Check disk space and VRAM availability
5. Review backend logs for detailed error messages

### Out of Memory Errors

**Symptom**: `CUDA out of memory` or `torch.cuda.OutOfMemoryError`

**Solutions**:
1. Use quantized model (INT8 or GGUF Q4/Q5)
2. Reduce `n_gpu` or enable multi-GPU:
   ```bash
   xinference launch --model-name qwen2 --n-gpu 2
   ```
3. Enable CPU offloading for Xinference:
   ```bash
   xinference launch --model-name qwen2 --n-gpu 1 --cpu-offload
   ```
4. Reduce context length in model configuration
5. Close other GPU processes

### Slow Inference

**Symptom**: High latency (> 5 seconds for first token)

**Solutions**:
1. Switch to vLLM engine:
   ```bash
   xinference launch --model-name qwen2 --model-engine vllm
   ```
2. Enable KV cache optimization
3. Reduce `max_tokens` in requests
4. Use smaller model or quantized version
5. Check CPU/GPU utilization (may indicate resource contention)
6. For GGUF models, ensure running on GPU not CPU

### Xinference Cluster Issues

**Symptom**: Workers not connecting to supervisor

**Solutions**:
1. Verify supervisor address is reachable from workers:
   ```bash
   curl http://supervisor-host:9997/v1/cluster
   ```
2. Check firewall allows worker → supervisor communication on port 9997
3. Ensure supervisor started with `--host 0.0.0.0`
4. Review supervisor logs for connection attempts
5. Verify same Xinference version on supervisor and workers

### Configuration Not Reloading

**Symptom**: Changes to `model_settings.yaml` not taking effect

**Solutions**:
1. Check file permissions (must be readable by Chatchat process)
2. Verify YAML syntax is valid:
   ```bash
   python -c "import yaml; yaml.safe_load(open('model_settings.yaml'))"
   ```
3. Wait 1-2 seconds after saving (file modification time check)
4. Restart Chatchat service if issue persists
5. Check logs for configuration parsing errors

**Sources:** [README.md:172-173]()

---

## Summary

Model backend deployment in Langchain-Chatchat follows a microservices architecture where inference services run independently from the application layer. This design enables:

1. **Horizontal scaling**: Deploy multiple backend instances with automatic load balancing
2. **Resource optimization**: Dedicate GPU resources to inference while Chatchat runs on CPU
3. **Technology diversity**: Mix quantized models (Ollama) with full-precision models (Xinference) and cloud APIs (One API)
4. **Operational flexibility**: Update, restart, or scale backends without Chatchat downtime

For production deployments, Xinference clusters provide the most comprehensive feature set including multi-GPU support, model heterogeneity, and distributed inference. Ollama serves as an efficient single-node solution for GGUF models. One API enables seamless integration with cloud providers for hybrid architectures.

Configuration management through `model_settings.yaml` with automatic reload ensures changes propagate without service interruption, critical for production environments requiring high availability.

---

# Page: CI/CD and Image Building

# CI/CD and Image Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/poetry_setup/action.yml](.github/actions/poetry_setup/action.yml)
- [.github/workflows/docker-build.yaml](.github/workflows/docker-build.yaml)
- [docker/.dockerignore](docker/.dockerignore)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/data.tar.gz](docker/data.tar.gz)
- [docker/docker-compose.yaml](docker/docker-compose.yaml)
- [docs/install/README_docker.md](docs/install/README_docker.md)
- [libs/chatchat-server/README.md](libs/chatchat-server/README.md)
- [libs/chatchat-server/README_en.md](libs/chatchat-server/README_en.md)
- [libs/chatchat-server/chatchat/cli.py](libs/chatchat-server/chatchat/cli.py)

</details>



This document describes the automated Docker image build pipeline, multi-platform image generation, registry publishing, and version management for Langchain-Chatchat. It covers the GitHub Actions workflow, Dockerfile structure, and image distribution strategy.

For information about deploying the resulting Docker images, see [Docker Deployment](#7.1). For configuring model backends within the containerized environment, see [Model Backend Deployment](#7.2).

---

## Overview

The Chatchat project uses GitHub Actions to automatically build and publish Docker images on every push to the `master` branch. The pipeline builds multi-platform images (AMD64 and ARM64), publishes to both Docker Hub and Tencent Cloud Container Registry (CCR), and automatically updates documentation with the new image tags.

### Key Components

| Component | Purpose | Location |
|-----------|---------|----------|
| **GitHub Actions Workflow** | Orchestrates the build and publish process | [.github/workflows/docker-build.yaml:1-144]() |
| **Dockerfile** | Defines the image build steps | [docker/Dockerfile:1-43]() |
| **Image Registries** | Docker Hub (global) and Tencent CCR (China) | Configured in workflow |
| **Version Tagging** | Semantic version + git commit + date | Generated dynamically |

**Sources:** [.github/workflows/docker-build.yaml:1-144](), [docker/Dockerfile:1-43]()

---

## GitHub Actions Workflow

### Workflow Triggers

The `docker-build` workflow is triggered by:

```yaml
on:
  push:
    branches:
      - master
    paths-ignore:
      - 'README.md'
      - 'README_en.md'
      - 'docs/**'
      - '.github/actions/**'
      - '.github/ISSUE_TEMPLATE/**'
      - 'docker/docker-compose.yaml'
  pull_request:
    branches:
      - master
    types:
      - closed
```

The workflow ignores documentation-only changes to avoid unnecessary builds.

**Sources:** [.github/workflows/docker-build.yaml:2-24]()

---

### Build Pipeline Architecture

```mermaid
graph TB
    Trigger["GitHub Push to master"]
    OptimizeDisk["Optimize Disk Space<br/>hugoalh/disk-space-optimizer-ghaction"]
    RemoveTools["Remove Unnecessary Tools<br/>dotnet, llvm, php, etc."]
    MaximizeBuild["Free Up Disk Space<br/>easimon/maximize-build-space"]
    Checkout["Checkout Repository<br/>actions/checkout@v4"]
    GetVersion["Get Version<br/>Extract from __init__.py"]
    SetTag["Set DockerImage Tag<br/>VERSION-COMMIT-DATE"]
    SetupQEMU["Set Up QEMU<br/>docker/setup-qemu-action"]
    SetupBuildx["Set Up Docker Buildx<br/>docker/setup-buildx-action"]
    LoginDH["Login To Docker Hub<br/>DOCKERHUB_REGISTRY_USERNAME"]
    LoginCCR["Login To Tencent CCR<br/>CCR_REGISTRY_USERNAME"]
    BuildPush["Build and Push<br/>docker/build-push-action"]
    Logout["Logout from Registries"]
    UpdateDocs["Update Documentation<br/>Create Pull Request"]
    
    Trigger --> OptimizeDisk
    OptimizeDisk --> RemoveTools
    RemoveTools --> MaximizeBuild
    MaximizeBuild --> Checkout
    Checkout --> GetVersion
    GetVersion --> SetTag
    SetTag --> SetupQEMU
    SetupQEMU --> SetupBuildx
    SetupBuildx --> LoginDH
    LoginDH --> LoginCCR
    LoginCCR --> BuildPush
    BuildPush --> Logout
    Logout --> UpdateDocs
```

**Sources:** [.github/workflows/docker-build.yaml:28-144]()

---

### Disk Space Optimization

Building Docker images in GitHub Actions requires significant disk space. The workflow uses three optimization strategies:

#### 1. Disk Space Optimizer Action

Uses `hugoalh/disk-space-optimizer-ghaction@v0.8.0` to clean up unnecessary files:

- Removes build tools (GCC, G++, Clang, LLVM - excluding specific versions)
- Prunes Docker cache
- Cleans APT and Homebrew caches
- Enables swap space

**Sources:** [.github/workflows/docker-build.yaml:31-50]()

#### 2. Manual Tool Removal

Removes large packages and development environments:

```bash
sudo apt-get remove -y '^dotnet-.*' '^llvm-.*' 'php.*' azure-cli \
  google-chrome-stable firefox powershell mono-devel
sudo rm -rf /usr/share/dotnet /usr/local/lib/android /opt/ghc \
  /etc/mysql /etc/php /usr/local/lib/node_modules
```

**Sources:** [.github/workflows/docker-build.yaml:51-72]()

#### 3. Maximize Build Space

Uses `easimon/maximize-build-space@master` to:
- Reserve 20GB for root filesystem (for Docker)
- Remove .NET, Android, Haskell, CodeQL, and Docker images

**Sources:** [.github/workflows/docker-build.yaml:73-82]()

---

### Version and Tag Generation

The workflow generates a composite image tag from three components:

```mermaid
graph LR
    InitPy["__init__.py<br/>__version__"]
    GitCommit["git rev-parse --short HEAD"]
    CurrentDate["date +%Y%m%d"]
    
    InitPy --> Version["RELEASE_VERSION"]
    GitCommit --> Commit["SHORT_COMMIT"]
    CurrentDate --> Date["DATE"]
    
    Version --> ImageTag["image_tag"]
    Commit --> ImageTag
    Date --> ImageTag
    
    ImageTag --> Final["VERSION-COMMIT-DATE<br/>e.g., 0.3.1.3-93e2c87-20240829"]
```

**Implementation:**

```bash
# Extract version from __init__.py
VERSION=$(awk -F'"' '/__version__ =/ {print $2}' \
  libs/chatchat-server/chatchat/__init__.py)
echo "RELEASE_VERSION=$VERSION" >> $GITHUB_ENV

# Generate composite tag
echo "image_tag=${RELEASE_VERSION}-$(git rev-parse --short HEAD)-$(date +%Y%m%d)" \
  >> $GITHUB_ENV
```

**Sources:** [.github/workflows/docker-build.yaml:85-92]()

---

### Multi-Platform Build Setup

The workflow uses QEMU and Docker Buildx to build images for multiple architectures:

```mermaid
graph TB
    QEMU["QEMU Emulation<br/>docker/setup-qemu-action@v2"]
    Buildx["Docker Buildx<br/>docker/setup-buildx-action@v2"]
    BuildAction["docker/build-push-action@v4"]
    
    QEMU --> Buildx
    Buildx --> BuildAction
    
    BuildAction --> AMD64["linux/amd64 Image"]
    BuildAction --> ARM64["linux/arm64 Image"]
    
    AMD64 --> DockerHub["Docker Hub Registry"]
    AMD64 --> TencentCCR["Tencent CCR Registry"]
    ARM64 --> DockerHub
    ARM64 --> TencentCCR
```

**Configuration:**

| Setting | Value |
|---------|-------|
| **Platforms** | `linux/amd64, linux/arm64` |
| **Context** | `./docker` |
| **Dockerfile** | `./docker/Dockerfile` |
| **Push** | `true` (on master branch) |

**Sources:** [.github/workflows/docker-build.yaml:93-120]()

---

### Registry Publishing

Images are published to two registries for global and China-based users:

#### Docker Hub Registry

```yaml
tags: |
  chatimage/chatchat:${{ env.image_tag }}
```

**Authentication:** Uses `DOCKERHUB_REGISTRY_USERNAME` and `DOCKERHUB_REGISTRY_PASSWORD` secrets

#### Tencent Cloud Container Registry (CCR)

```yaml
tags: |
  ccr.ccs.tencentyun.com/langchain-chatchat/chatchat:${{ env.image_tag }}
```

**Authentication:** Uses `CCR_REGISTRY_USERNAME` and `CCR_REGISTRY_PASSWORD` secrets

**Registry URLs:**
- Docker Hub: `docker.io/chatimage/chatchat`
- Tencent CCR: `ccr.ccs.tencentyun.com/langchain-chatchat/chatchat`

**Sources:** [.github/workflows/docker-build.yaml:97-120]()

---

### Automated Documentation Updates

After successful build and push, the workflow automatically updates documentation files and creates a pull request:

```mermaid
graph TB
    BuildSuccess["Docker Build Success"]
    UpdateFiles["Update README.md, README_en.md,<br/>docker-compose.yaml"]
    ConfigGit["Configure Git User<br/>action@github.com"]
    CreateBranch["Create Branch<br/>update-docker-image-TAG"]
    CommitChanges["Commit Changes<br/>feat: update docker image to TAG"]
    PushBranch["Push to GitHub"]
    InstallHub["Install hub CLI Tool"]
    CreatePR["Create Pull Request<br/>with labels: docker, automated-pr"]
    
    BuildSuccess --> UpdateFiles
    UpdateFiles --> ConfigGit
    ConfigGit --> CreateBranch
    CreateBranch --> CommitChanges
    CommitChanges --> PushBranch
    PushBranch --> InstallHub
    InstallHub --> CreatePR
```

**Files Updated:**
- `README.md` - Updates image tag references
- `README_en.md` - Updates image tag references
- `docker/docker-compose.yaml` - Updates the default image

**Update Command:**
```bash
sed -i -E "s|chatimage/chatchat:[a-zA-Z0-9._-]+|chatimage/chatchat:${{ env.image_tag }}|g" \
  README.md README_en.md docker/docker-compose.yaml
sed -i -E "s|ccr.ccs.tencentyun.com/langchain-chatchat/chatchat:[a-zA-Z0-9._-]+|\
  ccr.ccs.tencentyun.com/langchain-chatchat/chatchat:${{ env.image_tag }}|g" \
  README.md README_en.md docker/docker-compose.yaml
```

**Sources:** [.github/workflows/docker-build.yaml:125-144]()

---

## Dockerfile Structure

### Base Image and Environment Setup

The Dockerfile uses Python 3.11 as the base image and sets up the Chatchat environment:

```dockerfile
FROM python:3.11
LABEL maintainer=Langchain-Chatchat
WORKDIR /root

ENV CHATCHAT_ROOT=/root/chatchat_data
```

**Environment Variables:**
- `CHATCHAT_ROOT`: Default data directory for Chatchat runtime
- `PYTHONPATH`: Includes the Chatchat module path
- `PATH`: Includes Poetry installation location

**Sources:** [docker/Dockerfile:1-8]()

---

### Build Stages

```mermaid
graph TB
    Base["Base: python:3.11"]
    Timezone["Set Timezone<br/>Asia/Shanghai"]
    InstallSys["Install System Packages<br/>git, libgl1, libglib2.0-0"]
    UpgradePip["Upgrade pip, setuptools"]
    InstallPoetry["Install Poetry via pipx"]
    Clone["Clone Repository<br/>github.com/chatchat-space/Langchain-Chatchat"]
    PoetryConfig["Configure Poetry<br/>virtualenvs.create false"]
    InstallDeps["poetry install<br/>--with lint,test -E xinference"]
    SetPythonPath["Set PYTHONPATH"]
    InitConfig["chatchat init<br/>Initialize configuration"]
    ExtractData["Extract data.tar.gz<br/>Sample knowledge base"]
    ExposePort["Expose Ports<br/>7861, 8501"]
    Entrypoint["ENTRYPOINT<br/>python cli.py start -a"]
    
    Base --> Timezone
    Timezone --> InstallSys
    InstallSys --> UpgradePip
    UpgradePip --> InstallPoetry
    InstallPoetry --> Clone
    Clone --> PoetryConfig
    PoetryConfig --> InstallDeps
    InstallDeps --> SetPythonPath
    SetPythonPath --> InitConfig
    InitConfig --> ExtractData
    ExtractData --> ExposePort
    ExposePort --> Entrypoint
```

**Sources:** [docker/Dockerfile:9-43]()

---

### System Dependencies

The image includes minimal system dependencies for Python packages:

| Package | Purpose |
|---------|---------|
| `git` | Repository cloning |
| `libgl1` | OpenCV dependencies |
| `libglib2.0-0` | GTK/GLib dependencies |
| `pipx` | Isolated Poetry installation |

**Installation:**
```dockerfile
RUN apt-get update -y && \
    apt-get install -y git && \
    apt-get install -y --no-install-recommends libgl1 libglib2.0-0 && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*
```

**Sources:** [docker/Dockerfile:10-16]()

---

### Poetry Installation and Dependency Management

The image uses Poetry for dependency management:

```dockerfile
# Install Poetry via pipx
RUN pip install --index-url https://pypi.python.org/simple/ pipx && \
    pipx install poetry --force

# Add poetry to PATH
ENV PATH="/root/.local/bin:${PATH}"

# Configure Poetry to not create virtual environments
RUN poetry config virtualenvs.create false

# Install dependencies with optional xinference support
RUN poetry install --with lint,test -E xinference
```

**Key Decisions:**
- **No virtual environment:** `virtualenvs.create false` installs packages globally in the container
- **Optional dependencies:** `-E xinference` includes Xinference client support
- **Development tools:** `--with lint,test` includes development dependencies for debugging

**Sources:** [docker/Dockerfile:17-30]()

---

### Repository and Module Setup

The Dockerfile clones the repository and configures Python module paths:

```dockerfile
# Clone repository
RUN git clone https://github.com/chatchat-space/Langchain-Chatchat.git

# Set working directory
WORKDIR /root/Langchain-Chatchat/libs/chatchat-server

# Ensure Python can find chatchat module
ENV PYTHONPATH="/root/Langchain-Chatchat/libs/chatchat-server:${PYTHONPATH}"
```

**Module Structure:**
- Repository root: `/root/Langchain-Chatchat`
- Chatchat server: `/root/Langchain-Chatchat/libs/chatchat-server`
- CLI entry point: `/root/Langchain-Chatchat/libs/chatchat-server/chatchat/cli.py`

**Sources:** [docker/Dockerfile:24-33]()

---

### Configuration Initialization

The image includes pre-initialized configuration and sample data:

```dockerfile
# Initialize default configuration
WORKDIR /root/Langchain-Chatchat/libs/chatchat-server/chatchat
RUN python cli.py init

# Extract sample knowledge base
ADD data.tar.gz $CHATCHAT_ROOT/
```

**Initialization Steps:**

1. **`chatchat init`:** Creates default YAML configuration files (see [Configuration System](#3.2))
2. **`data.tar.gz`:** Contains sample knowledge base and directory structure

**Pre-initialized Content:**
- `basic_settings.yaml`
- `model_settings.yaml`
- `kb_settings.yaml`
- `tool_settings.yaml`
- `prompt_settings.yaml`
- Sample knowledge base in `$CHATCHAT_ROOT/knowledge_base/samples`

**Sources:** [docker/Dockerfile:35-40]()

---

### Container Entry Point

The container starts both API and WebUI servers by default:

```dockerfile
EXPOSE 7861 8501
ENTRYPOINT ["python", "cli.py", "start", "-a"]
```

**Exposed Ports:**
| Port | Service | Description |
|------|---------|-------------|
| `7861` | API Server | FastAPI REST endpoints |
| `8501` | WebUI | Streamlit interface |

**Startup Command:**
- `python cli.py start -a`: Starts both API and WebUI servers (equivalent to `chatchat start -a`)

**Sources:** [docker/Dockerfile:42-43]()

---

## Image Versioning Strategy

### Version Components

Each image tag consists of three parts:

```mermaid
graph LR
    SemanticVer["Semantic Version<br/>0.3.1.3"]
    GitCommit["Git Commit SHA<br/>93e2c87"]
    BuildDate["Build Date<br/>20240829"]
    
    SemanticVer --> Tag["Complete Tag"]
    GitCommit --> Tag
    BuildDate --> Tag
    
    Tag --> Example["0.3.1.3-93e2c87-20240829"]
```

### Version Source

The semantic version is extracted from the package `__init__.py`:

```python
# libs/chatchat-server/chatchat/__init__.py
__version__ = "0.3.1.3"
```

**Extraction Method:**
```bash
VERSION=$(awk -F'"' '/__version__ =/ {print $2}' \
  libs/chatchat-server/chatchat/__init__.py)
```

**Sources:** [.github/workflows/docker-build.yaml:86-89](), [libs/chatchat-server/chatchat/__init__.py]()

---

### Tag Format Examples

| Version | Commit | Date | Full Tag |
|---------|--------|------|----------|
| 0.3.1.2 | 2024-0720 | - | `0.3.1.2-2024-0720` (legacy format) |
| 0.3.1.3 | 93e2c87 | 20240829 | `0.3.1.3-93e2c87-20240829` |

**Sources:** [docker/docker-compose.yaml:28](), [libs/chatchat-server/README.md:45]()

---

## Image Registry Configuration

### Docker Hub

**Repository:** `chatimage/chatchat`

**Pull Command:**
```bash
docker pull chatimage/chatchat:0.3.1.3-93e2c87-20240829
```

**Use Case:** Global users with good Docker Hub connectivity

**Sources:** [docker/docker-compose.yaml:28](), [libs/chatchat-server/README.md:45]()

---

### Tencent Cloud Container Registry

**Repository:** `ccr.ccs.tencentyun.com/langchain-chatchat/chatchat`

**Pull Command:**
```bash
docker pull ccr.ccs.tencentyun.com/langchain-chatchat/chatchat:0.3.1.3-93e2c87-20240829
```

**Use Case:** China-based users requiring faster download speeds

**Sources:** [docker/docker-compose.yaml:29](), [libs/chatchat-server/README.md:47]()

---

## Build Optimization

### Disk Space Management

The workflow implements aggressive disk space management because:

1. **Large image size:** Multi-platform builds require significant space
2. **GitHub Actions limits:** Runners have limited disk space (~14GB free by default)
3. **Build artifacts:** Intermediate layers and cache consume space

**Space Optimization Summary:**

| Strategy | Space Reclaimed |
|----------|-----------------|
| Remove unused tools | ~10GB |
| Docker prune | ~2-3GB |
| APT cache cleanup | ~500MB |
| Maximize build space | Reorganizes partitions |

**Sources:** [.github/workflows/docker-build.yaml:31-82]()

---

### Docker Layer Caching

The workflow uses Docker Buildx with default cache settings:

```yaml
- name: Set Up Docker Buildx
  uses: docker/setup-buildx-action@v2
```

**Cache Benefits:**
- Reuses unchanged layers from previous builds
- Speeds up subsequent builds
- Reduces bandwidth usage

**Cache Location:** GitHub Actions automatically manages Buildx cache between runs

**Sources:** [.github/workflows/docker-build.yaml:95-96]()

---

### Multi-Stage Build Considerations

While the current Dockerfile doesn't use multi-stage builds, it could be optimized with:

```dockerfile
# Build stage (not currently used)
FROM python:3.11 as builder
# ... install dependencies ...

# Runtime stage
FROM python:3.11-slim
# ... copy artifacts from builder ...
```

**Current Approach:** Single-stage build includes all development tools for in-container debugging

**Sources:** [docker/Dockerfile:1-43]()

---

## Docker Compose Integration

The CI/CD pipeline automatically updates the `docker-compose.yaml` file with new image tags:

```yaml
services:
  chatchat:
    image: chatimage/chatchat:0.3.1.3-93e2c87-20240829
    # OR for China region:
    # image: ccr.ccs.tencentyun.com/chatchat/chatchat:0.3.1.3-93e2c87-20240829
```

**Update Process:**
1. Build succeeds and images are pushed
2. Workflow runs `sed` to update image references
3. Creates PR with updated `docker-compose.yaml`
4. Users can merge PR to update documentation

**Sources:** [.github/workflows/docker-build.yaml:126-144](), [docker/docker-compose.yaml:28-29]()

---

## Monitoring and Troubleshooting

### Build Status

Check build status at:
- GitHub Actions tab: `https://github.com/chatchat-space/Langchain-Chatchat/actions`
- Workflow file: `.github/workflows/docker-build.yaml`

### Common Build Failures

| Issue | Cause | Solution |
|-------|-------|----------|
| **Disk space error** | Insufficient space | Optimize cleanup steps |
| **QEMU timeout** | ARM64 emulation slow | Increase timeout or split builds |
| **Registry auth failure** | Invalid credentials | Update GitHub secrets |
| **Version extraction failure** | `__init__.py` format changed | Update `awk` command pattern |

**Sources:** [.github/workflows/docker-build.yaml:1-144]()

---

### Disk Space Monitoring

The workflow includes a disk space check step:

```yaml
- name: Show Runner Disk
  run: df -hT
```

**Output Example:**
```
Filesystem     Type      Size  Used Avail Use% Mounted on
/dev/root      ext4       84G   24G   60G  29% /
```

**Sources:** [.github/workflows/docker-build.yaml:108-109]()

---

## Security Considerations

### Secrets Management

The workflow uses GitHub Secrets for sensitive credentials:

| Secret Name | Purpose | Used For |
|-------------|---------|----------|
| `DOCKERHUB_REGISTRY_USERNAME` | Docker Hub username | Authentication |
| `DOCKERHUB_REGISTRY_PASSWORD` | Docker Hub token | Authentication |
| `CCR_REGISTRY_USERNAME` | Tencent CCR username | Authentication |
| `CCR_REGISTRY_PASSWORD` | Tencent CCR password | Authentication |
| `GITHUB_TOKEN` | GitHub API access | PR creation |

**Best Practices:**
- Use access tokens instead of passwords
- Rotate tokens regularly
- Limit token permissions to minimum required

**Sources:** [.github/workflows/docker-build.yaml:100-107]()

---

### Image Scanning

**Current State:** No automated vulnerability scanning is configured

**Recommendations:**
- Add Trivy or Snyk scanning
- Fail builds on critical vulnerabilities
- Generate security reports

**Example Addition:**
```yaml
- name: Run Trivy vulnerability scanner
  uses: aquasecurity/trivy-action@master
  with:
    image-ref: chatimage/chatchat:${{ env.image_tag }}
    format: 'sarif'
    output: 'trivy-results.sarif'
```

---

## Maintenance and Updates

### Updating Base Image

To update the Python base image:

1. Modify `docker/Dockerfile:2`:
   ```dockerfile
   FROM python:3.11  # Change version here
   ```

2. Test locally:
   ```bash
   docker build -t chatchat-test ./docker
   ```

3. Commit and push to trigger CI/CD

**Sources:** [docker/Dockerfile:2]()

---

### Updating Dependencies

Dependencies are managed by Poetry in the repository:

1. Update `pyproject.toml` in `libs/chatchat-server`
2. Run `poetry lock` to update `poetry.lock`
3. Commit changes
4. CI/CD will rebuild image with new dependencies

**Sources:** [docker/Dockerfile:28-30]()

---

### Manual Image Building

To build images manually without CI/CD:

```bash
# Clone repository
git clone https://github.com/chatchat-space/Langchain-Chatchat.git
cd Langchain-Chatchat/docker

# Build single-platform image
docker build -t chatchat:local .

# Build multi-platform image
docker buildx build --platform linux/amd64,linux/arm64 \
  -t chatimage/chatchat:custom-tag \
  --push .
```

**Requirements:**
- Docker with Buildx support
- QEMU for cross-platform builds
- Authentication for registry push

**Sources:** [docker/Dockerfile:1-43](), [.github/workflows/docker-build.yaml:110-120]()

---

## Image Distribution Workflow

```mermaid
graph TB
    Developer["Developer Commits<br/>to master branch"]
    Trigger["GitHub Actions Trigger"]
    Build["Multi-Platform Build<br/>AMD64 + ARM64"]
    
    Build --> DHPush["Push to Docker Hub<br/>chatimage/chatchat:TAG"]
    Build --> CCRPush["Push to Tencent CCR<br/>ccr.ccs.tencentyun.com/.../chatchat:TAG"]
    
    DHPush --> GlobalUser["Global Users<br/>docker pull chatimage/chatchat:TAG"]
    CCRPush --> ChinaUser["China Users<br/>docker pull ccr.ccs.../chatchat:TAG"]
    
    DHPush --> UpdateDocs["Update Documentation<br/>README, docker-compose.yaml"]
    UpdateDocs --> CreatePR["Create Pull Request<br/>Automated PR"]
    CreatePR --> Merge["Merge PR"]
    
    Merge --> NextCycle["Next Development Cycle"]
```

**Sources:** [.github/workflows/docker-build.yaml:1-144]()

---

## Summary

The Chatchat CI/CD pipeline provides:

- **Automated builds:** Triggered on every master branch push
- **Multi-platform support:** Native images for AMD64 and ARM64
- **Dual registry publishing:** Global (Docker Hub) and China (Tencent CCR) distribution
- **Version tracking:** Semantic version + commit SHA + build date
- **Documentation automation:** Automatic PR creation with updated image tags
- **Disk optimization:** Aggressive cleanup to handle large multi-platform builds

**Key Files:**
- Workflow: [.github/workflows/docker-build.yaml:1-144]()
- Dockerfile: [docker/Dockerfile:1-43]()
- Compose: [docker/docker-compose.yaml:1-37]()
- CLI: [libs/chatchat-server/chatchat/cli.py:1-85]()

**Sources:** [.github/workflows/docker-build.yaml:1-144](), [docker/Dockerfile:1-43](), [docker/docker-compose.yaml:1-37]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/contributing/README.md](docs/contributing/README.md)
- [docs/contributing/README_dev.md](docs/contributing/README_dev.md)
- [docs/contributing/code.md](docs/contributing/code.md)
- [docs/install/README_xinference.md](docs/install/README_xinference.md)
- [docs/install/README_xinference_en.md](docs/install/README_xinference_en.md)
- [libs/chatchat-server/.env](libs/chatchat-server/.env)
- [libs/chatchat-server/chatchat/__init__.py](libs/chatchat-server/chatchat/__init__.py)
- [libs/chatchat-server/chatchat/server/knowledge_base/utils.py](libs/chatchat-server/chatchat/server/knowledge_base/utils.py)
- [libs/chatchat-server/chatchat/utils.py](libs/chatchat-server/chatchat/utils.py)
- [libs/chatchat-server/langchain_chatchat/agents/format_scratchpad/all_tools.py](libs/chatchat-server/langchain_chatchat/agents/format_scratchpad/all_tools.py)
- [libs/chatchat-server/pyproject.toml](libs/chatchat-server/pyproject.toml)
- [pyproject.toml](pyproject.toml)

</details>



This page provides a comprehensive guide for developers who want to contribute to or extend the Langchain-Chatchat codebase. It covers development environment setup, project structure, coding standards, logging practices, and contribution workflows.

For information about deploying Chatchat in production, see [Deployment](#7). For API usage and reference, see [API Reference](#9.2).

---

## Development Environment Setup

### Prerequisites

Langchain-Chatchat requires Python 3.10 or 3.11 (but not 3.9.7 or 3.12+) as specified in [libs/chatchat-server/pyproject.toml:16](). The project uses **Poetry** for dependency management instead of traditional `requirements.txt` files to avoid version conflicts and support pip-based installation.

**Sources:** [libs/chatchat-server/pyproject.toml:16](), [docs/contributing/README_dev.md:13-14]()

### Installing Poetry

If using Conda for environment management, first create and activate a new environment:

```bash
conda create -n chatchat python=3.10
conda activate chatchat
```

Then install Poetry following the [official documentation](https://python-poetry.org/docs/#installing-with-pipx). You can use either `pipx` or `pip`:

```bash
# Using pipx (recommended)
pipx install poetry

# Or using pip
pip install poetry
```

After installation, if using Conda or Pyenv, configure Poetry to use your active Python environment:

```bash
poetry config virtualenvs.prefer-active-python true
```

**Sources:** [docs/contributing/README_dev.md:16-27](), [docs/contributing/code.md:14-24]()

### Cloning and Installing Dependencies

Clone the repository and navigate to the main package directory:

```bash
git clone https://github.com/chatchat-space/Langchain-Chatchat.git
cd Langchain-Chatchat/libs/chatchat-server/
```

Install all dependencies including optional development tools:

```bash
# Install with linting and testing dependencies
poetry install --with lint,test -E xinference

# Alternative: Install in editable mode with pip
pip install -e .
```

The `poetry install` command creates a `chatchat-<version>.dist-info` folder in your `site-packages` directory with a `direct_url.json` file pointing to your development directory, enabling live code changes without reinstallation.

**Sources:** [docs/contributing/README_dev.md:29-42](), [docs/contributing/code.md:27-39]()

### Initializing Configuration

Set the `CHATCHAT_ROOT` environment variable to specify where configuration and data files will be stored:

```bash
cd Langchain-Chatchat/libs/chatchat-server/chatchat
export CHATCHAT_ROOT=/path/to/chatchat_data
```

Initialize the project configuration files and data directories:

```bash
cd libs/chatchat-server
python chatchat/cli.py init
```

This creates default YAML configuration files in your `CHATCHAT_ROOT` directory as specified in [Configuration System](#3.2).

**Sources:** [docs/contributing/README_dev.md:58-76]()

### IDE Configuration

Set your IDE's source root to the main package directory for proper imports and IntelliSense:

```
Source Root: Langchain-Chatchat/libs/chatchat-server/
```

**Sources:** [docs/contributing/README_dev.md:58-60]()

### Development Workflow Diagram

```mermaid
graph TB
    subgraph "Environment Setup"
        Clone["git clone repository"]
        Poetry["Install Poetry<br/>poetry config virtualenvs"]
        Install["poetry install --with lint,test"]
        Init["python chatchat/cli.py init"]
    end
    
    subgraph "Development Cycle"
        Code["Write Code<br/>libs/chatchat-server/"]
        Format["Code Formatting<br/>make format"]
        Test["Run Tests<br/>pytest tests/"]
        Lint["Linting<br/>ruff check"]
    end
    
    subgraph "Contribution Flow"
        Fork["Fork Repository"]
        Branch["Create Feature Branch"]
        Commit["Commit Changes"]
        PR["Submit Pull Request"]
        CI["CI Checks<br/>Formatting, Linting, Tests"]
    end
    
    Clone --> Poetry
    Poetry --> Install
    Install --> Init
    Init --> Code
    
    Code --> Format
    Format --> Lint
    Lint --> Test
    Test --> Code
    
    Fork --> Branch
    Branch --> Code
    Test --> Commit
    Commit --> PR
    PR --> CI
    
    style Code fill:#f9f9f9
    style Format fill:#f9f9f9
    style Lint fill:#f9f9f9
    style Test fill:#f9f9f9
```

**Sources:** [docs/contributing/README_dev.md:1-97](), [docs/contributing/code.md:1-63]()

---

## Project Structure

### Monorepo Layout

Langchain-Chatchat uses a monorepo structure with the main application code located in `libs/chatchat-server/`:

```
Langchain-Chatchat/
├── pyproject.toml                    # Root project metadata (no packages)
├── docs/                             # Documentation
│   ├── contributing/                 # Contribution guides
│   └── install/                      # Installation guides
├── libs/
│   └── chatchat-server/              # Main package directory
│       ├── pyproject.toml            # Package metadata and dependencies
│       ├── chatchat/                 # Main application package
│       └── langchain_chatchat/       # Extended functionality package
└── tests/                            # Test suite
```

The root [pyproject.toml:9]() specifies `package-mode = false`, indicating this is a monorepo container. The actual package configuration is in [libs/chatchat-server/pyproject.toml:1-261]().

**Sources:** [pyproject.toml:1-44](), [libs/chatchat-server/pyproject.toml:1-20]()

### Package Organization

The codebase consists of two main packages defined in [libs/chatchat-server/pyproject.toml:7-10]():

| Package | Purpose | Key Modules |
|---------|---------|-------------|
| `chatchat` | Core application (CLI, server, settings) | `cli.py`, `settings/`, `server/` |
| `langchain_chatchat` | Agent and tool framework | `agents/`, `agent_toolkits/` |

**Sources:** [libs/chatchat-server/pyproject.toml:7-10]()

### Entry Points and CLI

The CLI entry point is defined in [libs/chatchat-server/pyproject.toml:12-13]():

```toml
[tool.poetry.scripts]
chatchat = 'chatchat.cli:main'
```

This maps the `chatchat` command to the `main()` function in `chatchat/cli.py`, which provides commands:
- `chatchat init` - Initialize configuration
- `chatchat kb` - Knowledge base management
- `chatchat start` - Start servers

**Sources:** [libs/chatchat-server/pyproject.toml:12-13](), [docs/contributing/README_dev.md:72-94]()

### Core Module Structure

```mermaid
graph TB
    subgraph "chatchat Package"
        CLI["chatchat/cli.py<br/>CLI commands: init, kb, start"]
        Settings["chatchat/settings/<br/>SettingsContainer, YAML configs"]
        Utils["chatchat/utils.py<br/>build_logger, LoggerNameFilter"]
        
        subgraph "Server Module"
            API["chatchat/server/api_server/<br/>FastAPI routes"]
            WebUI["chatchat/server/webui_pages/<br/>Streamlit UI"]
            KB["chatchat/server/knowledge_base/<br/>KBService, utils.py"]
            Chat["chatchat/server/chat/<br/>chat.py, file_chat.py"]
        end
    end
    
    subgraph "langchain_chatchat Package"
        Agents["langchain_chatchat/agents/<br/>agents_registry, format_scratchpad"]
        Toolkits["langchain_chatchat/agent_toolkits/<br/>Tool implementations"]
    end
    
    CLI --> Settings
    CLI --> API
    CLI --> WebUI
    
    API --> Chat
    API --> KB
    
    Chat --> Agents
    Chat --> Toolkits
    
    KB --> Utils
    Chat --> Utils
    
    Settings -.->|Configures| API
    Settings -.->|Configures| Chat
    Settings -.->|Configures| KB
```

**Sources:** [libs/chatchat-server/pyproject.toml:7-10](), [libs/chatchat-server/chatchat/utils.py:1-135](), [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:1-502]()

### Dependency Management

The project dependencies are organized in several groups in [libs/chatchat-server/pyproject.toml:15-146]():

| Dependency Group | Purpose | Installation Flag |
|-----------------|---------|-------------------|
| Main dependencies | Core functionality (FastAPI, LangChain, Streamlit) | Installed by default |
| `[tool.poetry.extras]` | Optional integrations (xinference, zhipuai, ollama) | `-E xinference` |
| `[tool.poetry.group.test]` | Testing tools (pytest, pytest-asyncio) | `--with test` |
| `[tool.poetry.group.lint]` | Code quality (ruff) | `--with lint` |
| `[tool.poetry.group.dev]` | Development tools (jupyter) | `--with dev` |

Key dependencies include:
- `langchain = "0.1.17"` - LangChain framework
- `fastapi = "~0.109.2"` - API server
- `streamlit = "1.34.0"` - Web UI
- `mcp = ">=1.4.1,<1.5"` - Model Context Protocol
- `pydantic = "~2.11.1"` - Data validation

**Sources:** [libs/chatchat-server/pyproject.toml:15-146]()

### Configuration Files

The project uses multiple YAML files for configuration as referenced in [Configuration System](#3.2). The default mirror for Python packages is configured in [libs/chatchat-server/pyproject.toml:257-260]():

```toml
[[tool.poetry.source]]
name = "tsinghua"
url = "https://pypi.tuna.tsinghua.edu.cn/simple/"
priority = "primary"
```

**Sources:** [libs/chatchat-server/pyproject.toml:257-260]()

---

## Logging and Debugging

### Logger Architecture

Langchain-Chatchat uses the `loguru` library for colorized, structured logging. The logging system is implemented in [chatchat/utils.py:1-135]() with a memoized factory function `build_logger()`.

```mermaid
graph TB
    subgraph "Logger Creation"
        BuildLogger["build_logger(log_file)<br/>@cached decorator<br/>chatchat/utils.py:25-48"]
        Filter["_filter_logs(record)<br/>chatchat/utils.py:13-20"]
        LogFile["Log File Path<br/>Settings.basic_settings.LOG_PATH"]
    end
    
    subgraph "Logger Configuration"
        Loguru["loguru.logger<br/>Core logger instance"]
        Colors["opt(colors=True)<br/>Colorized output"]
        FileHandler["File Handler<br/>{log_file}.log"]
    end
    
    subgraph "Log Filtering"
        DebugFilter["Hide DEBUG if<br/>log_verbose=False"]
        TracebackFilter["Hide traceback if<br/>log_verbose=False"]
    end
    
    BuildLogger --> Filter
    BuildLogger --> Loguru
    BuildLogger --> LogFile
    
    Loguru --> Colors
    Loguru --> FileHandler
    
    Filter --> DebugFilter
    Filter --> TracebackFilter
    
    FileHandler --> LogFile
```

**Sources:** [libs/chatchat-server/chatchat/utils.py:13-48]()

### Logger Factory Function

The `build_logger()` function in [chatchat/utils.py:25-48]() creates a cached logger instance:

```python
@cached(max_size=100, algorithm=CachingAlgorithmFlag.LRU)
def build_logger(log_file: str = "chatchat"):
    """
    build a logger with colorized output and a log file
    
    user can set basic_settings.log_verbose=True to output debug logs
    use logger.exception to log errors with exceptions
    """
    loguru.logger._core.handlers[0]._filter = _filter_logs
    logger = loguru.logger.opt(colors=True)
    logger.opt = partial(loguru.logger.opt, colors=True)
    logger.warn = logger.warning
    
    if log_file:
        if not log_file.endswith(".log"):
            log_file = f"{log_file}.log"
        if not os.path.isabs(log_file):
            log_file = str((Settings.basic_settings.LOG_PATH / log_file).resolve())
        logger.add(log_file, colorize=False, filter=_filter_logs)
    
    return logger
```

The `@cached` decorator prevents duplicate handler registration when `build_logger()` is called multiple times with the same parameters.

**Sources:** [libs/chatchat-server/chatchat/utils.py:24-48]()

### Log Filtering

The `_filter_logs()` function in [chatchat/utils.py:13-20]() controls log visibility based on `Settings.basic_settings.log_verbose`:

| Condition | Action |
|-----------|--------|
| `record["level"].no <= 10` and `log_verbose=False` | Hide DEBUG logs |
| `record["level"].no == 40` and `log_verbose=False` | Remove traceback from ERROR logs |

This allows users to enable verbose logging for development/debugging without flooding production logs.

**Sources:** [libs/chatchat-server/chatchat/utils.py:13-20]()

### Using the Logger

Throughout the codebase, modules create loggers by calling `build_logger()`:

```python
from chatchat.utils import build_logger

logger = build_logger()  # Creates logger writing to chatchat.log
logger.info("<green>some message</green>")  # Colorized console output
logger.error("error occurred")  # Logged to file without color
logger.exception("error with traceback")  # Includes exception info if log_verbose=True
```

Example usage in [chatchat/server/knowledge_base/utils.py:23]():

```python
logger = build_logger()
```

**Sources:** [libs/chatchat-server/chatchat/utils.py:25-34](), [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:23]()

### Log File Locations

Log files are stored in the directory specified by `Settings.basic_settings.LOG_PATH`. The path resolution in [chatchat/utils.py:45]() ensures log files are created relative to this directory:

```python
log_file = str((Settings.basic_settings.LOG_PATH / log_file).resolve())
```

Common log files include:
- `chatchat.log` - General application logs
- `api.log` - API server logs
- `kb.log` - Knowledge base operation logs

**Sources:** [libs/chatchat-server/chatchat/utils.py:42-46]()

### Debugging Techniques

**1. Enable Verbose Logging**

Set `log_verbose: true` in your `basic_settings.yaml` or via CLI:

```bash
chatchat-config basic --verbose true
```

This enables DEBUG level logs and full exception tracebacks.

**2. Use Logger Methods Appropriately**

| Method | Use Case |
|--------|----------|
| `logger.debug()` | Detailed diagnostic information |
| `logger.info()` | General informational messages |
| `logger.warning()` | Warning messages for unexpected but handled situations |
| `logger.error()` | Error messages without exceptions |
| `logger.exception()` | Error messages with full stack traces |

**3. Live Development**

Since the package is installed in editable mode (`pip install -e .`), code changes take effect immediately without reinstallation. Simply restart the server:

```bash
python chatchat/cli.py start -a
```

**4. Debugging Example from Knowledge Base Utils**

The [chatchat/server/knowledge_base/utils.py:191-192]() demonstrates error logging:

```python
msg = f"为文件{file_path}查找加载器{loader_name}时出错：{e}"
logger.error(f"{e.__class__.__name__}: {msg}")
```

This pattern includes the exception class name and a descriptive message for easier debugging.

**Sources:** [libs/chatchat-server/chatchat/utils.py:13-48](), [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:191-192]()

---

## Code Quality and Formatting

### Ruff Configuration

The project uses `ruff` for linting and code formatting, configured in [libs/chatchat-server/pyproject.toml:193-206]():

```toml
[tool.ruff]
exclude = [
    "tests/examples/non-utf8-encoding.py",
    "tests/integration_tests/examples/non-utf8-encoding.py",
]

[tool.ruff.lint]
select = [
    "E",     # pycodestyle
    "F",     # pyflakes
    "I",     # isort (import sorting)
    "T201",  # print statement detection
]
```

The linting rules enforce:
- **E** - PEP 8 style guidelines
- **F** - Logical errors (undefined names, unused imports)
- **I** - Import ordering (isort)
- **T201** - No `print()` statements (use logger instead)

**Sources:** [libs/chatchat-server/pyproject.toml:193-205]()

### Running Code Formatters

Format code before committing:

```bash
cd libs/chatchat-server
make format
```

To format only files changed in your current branch:

```bash
make format_diff
```

These commands run `ruff` to automatically fix import ordering, whitespace, and other style issues.

**Sources:** [docs/contributing/code.md:44-60]()

### Pre-PR Checklist

Before submitting a pull request, ensure:

1. **Code is formatted**: Run `make format`
2. **Linting passes**: Run `ruff check`
3. **Tests pass**: Run `pytest tests/`
4. **Documentation updated**: If adding features, update relevant docs
5. **Type hints added**: Follow existing patterns for type annotations

The CI system automatically runs these checks on pull requests.

**Sources:** [docs/contributing/code.md:1-63]()

---

## Contributing Guidelines

### Fork and Pull Request Workflow

1. **Fork the repository** on GitHub
2. **Clone your fork**:
   ```bash
   git clone https://github.com/YOUR_USERNAME/Langchain-Chatchat.git
   ```
3. **Create a feature branch**:
   ```bash
   git checkout -b feature/your-feature-name
   ```
4. **Make changes** following coding standards
5. **Commit with descriptive messages**:
   ```bash
   git commit -m "Add feature: description of changes"
   ```
6. **Push to your fork**:
   ```bash
   git push origin feature/your-feature-name
   ```
7. **Submit a pull request** to the `master` branch

Do not commit directly to the master branch unless you are a project maintainer.

**Sources:** [docs/contributing/code.md:1-4](), [docs/contributing/README_dev.md:5]()

### Contribution Requirements

When contributing, follow these guidelines based on the type of change:

| Change Type | Requirements |
|-------------|--------------|
| **New Feature** | Update documentation, add usage examples |
| **Bug Fix** | Add unit test in `tests/unit_tests` or `tests/integration_tests` |
| **Dependency Change** | Update [pyproject.toml:15-146]() and run `poetry update` |
| **Documentation** | Follow existing structure and markdown style |

**Sources:** [docs/contributing/code.md:5-9]()

### Testing Requirements

Add tests for bug fixes when possible. Test files should be placed in:
- `tests/unit_tests/` - Fast, isolated unit tests
- `tests/integration_tests/` - Tests requiring external dependencies

The pytest configuration is in [libs/chatchat-server/pyproject.toml:221-239]():

```toml
[tool.pytest.ini_options]
addopts = "--strict-markers --strict-config --durations=5 --snapshot-warn-unused -svv"
markers = [
    "requires: mark tests as requiring a specific library",
    "scheduled: mark tests to run in scheduled testing",
    "compile: mark placeholder test used to compile integration tests without running them"
]
asyncio_mode = "auto"
```

Run tests with:
```bash
pytest tests/
```

**Sources:** [libs/chatchat-server/pyproject.toml:221-239](), [docs/contributing/code.md:5-10]()

### Code Review Process

1. **CI checks must pass**: GitHub Actions runs formatting, linting, and tests
2. **Maintainer review**: At least one maintainer must approve changes
3. **Address feedback**: Respond to review comments and make requested changes
4. **Merge**: Maintainers will merge approved PRs

Issues with no response for 15 days may be closed.

**Sources:** [docs/contributing/README.md:15-25]()

### Community Support

- **GitHub Issues**: Report bugs or request features using issue templates
- **GitHub Discussions**: Ask questions and discuss ideas
- **Pull Requests**: Contribute code following this guide

For questions about rules, linting, or contribution process, contact the maintainers. The project aims to make contribution accessible, and rules can be adjusted for valuable contributions.

**Sources:** [docs/contributing/README.md:1-33]()

---

## Development Reference

### Updating Dependencies

When dependencies need to be updated:

1. **Edit** [libs/chatchat-server/pyproject.toml:15-146]()
2. **Update lock file**:
   ```bash
   cd libs/chatchat-server
   poetry update
   ```
3. **Test** that the application still works
4. **Commit** both `pyproject.toml` and `poetry.lock`

**Sources:** [docs/contributing/README_dev.md:44-46]()

### Building Distribution Package

To build a wheel package for distribution:

```bash
cd libs/chatchat-server
poetry build
```

This creates distribution files in the `dist/` directory:
- `langchain_chatchat-<version>-py3-none-any.whl`
- `langchain_chatchat-<version>.tar.gz`

**Sources:** [docs/contributing/README_dev.md:48-56]()

### Version Management

The version is defined in two places:
- [libs/chatchat-server/pyproject.toml:3](): `version = "0.3.1.3"`
- [libs/chatchat-server/chatchat/__init__.py:1](): `__version__ = "0.3.1.3"`

Update both when releasing a new version.

**Sources:** [libs/chatchat-server/pyproject.toml:3](), [libs/chatchat-server/chatchat/__init__.py:1]()

### Environment Variables

The [libs/chatchat-server/.env:1]() file sets:

```
PYTHON_KEYRING_BACKEND=keyring.backends.null.Keyring
```

This disables the system keyring for Poetry, preventing interactive password prompts during CI/CD or automated setups.

**Sources:** [libs/chatchat-server/.env:1]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/poetry_setup/action.yml](.github/actions/poetry_setup/action.yml)
- [docs/contributing/README.md](docs/contributing/README.md)
- [docs/contributing/README_dev.md](docs/contributing/README_dev.md)
- [docs/contributing/code.md](docs/contributing/code.md)
- [docs/install/README_xinference.md](docs/install/README_xinference.md)
- [docs/install/README_xinference_en.md](docs/install/README_xinference_en.md)
- [libs/chatchat-server/chatchat/server/knowledge_base/utils.py](libs/chatchat-server/chatchat/server/knowledge_base/utils.py)

</details>



This guide covers setting up a local development environment for contributing to or extending Langchain-Chatchat. It includes installing Poetry for dependency management, cloning the repository, configuring the development environment, and running the project from source.

**Audience**: Developers who want to contribute code, modify functionality, or debug issues in Langchain-Chatchat.

**Scope**: This page focuses on initial environment setup. For information about project structure and module organization, see [Project Structure](#8.2). For testing and contribution guidelines, see [Contributing Guide](#8.4). For production deployment, see [Docker Deployment](#7.1).

---

## Prerequisites

Before setting up the development environment, ensure you have:

| Requirement | Version | Notes |
|------------|---------|-------|
| Python | 3.8 - 3.11 | Python 3.11 recommended |
| Git | Any recent version | For cloning the repository |
| Conda (Optional) | Latest | Recommended for environment isolation |
| Pyenv (Optional) | Latest | Alternative to Conda |

**Important**: Langchain-Chatchat uses **Poetry** for dependency management starting from version 0.3.0. The older `requirements.txt` approach is no longer used in development deployments to avoid dependency conflicts and provide better package management.

Sources: [docs/contributing/README_dev.md:1-14](), [docs/contributing/code.md:12-24]()

---

## Development Environment Setup Workflow

```mermaid
flowchart TD
    Start["Start Development Setup"]
    CheckConda{"Using Conda<br/>or Pyenv?"}
    CreateEnv["Create Virtual Environment<br/>conda create -n chatchat python=3.9"]
    ActivateEnv["Activate Environment<br/>conda activate chatchat"]
    InstallPoetry["Install Poetry<br/>pipx install poetry"]
    ConfigPoetry["Configure Poetry for Virtual Env<br/>poetry config virtualenvs.prefer-active-python true"]
    CloneRepo["Clone Repository<br/>git clone https://github.com/chatchat-space/Langchain-Chatchat.git"]
    NavToLib["Navigate to Library<br/>cd libs/chatchat-server/"]
    PoetryInstall["Install Dependencies<br/>poetry install --with lint,test -E xinference"]
    SetRoot["Set CHATCHAT_ROOT<br/>export CHATCHAT_ROOT=/path/to/data"]
    InitConfig["Initialize Configuration<br/>python chatchat/cli.py init"]
    InitKB["Initialize Knowledge Base<br/>python chatchat/cli.py kb --recreate-vs"]
    StartDev["Start Development Server<br/>python chatchat/cli.py start -a"]
    Complete["Development Environment Ready"]
    
    Start --> CheckConda
    CheckConda -->|Yes| CreateEnv
    CheckConda -->|No| InstallPoetry
    CreateEnv --> ActivateEnv
    ActivateEnv --> InstallPoetry
    InstallPoetry --> ConfigPoetry
    ConfigPoetry --> CloneRepo
    CloneRepo --> NavToLib
    NavToLib --> PoetryInstall
    PoetryInstall --> SetRoot
    SetRoot --> InitConfig
    InitConfig --> InitKB
    InitKB --> StartDev
    StartDev --> Complete
```

**Figure 1**: Complete development environment setup workflow from prerequisites to running server

Sources: [docs/contributing/README_dev.md:11-95](), [docs/contributing/code.md:12-38]()

---

## Step 1: Clone the Repository

Clone the Langchain-Chatchat repository from GitHub:

```shell
git clone https://github.com/chatchat-space/Langchain-Chatchat.git
cd Langchain-Chatchat
```

For active development, ensure you're on the `master` branch, which contains the latest stable development code:

```shell
git checkout master
git pull origin master
```

Sources: [docs/contributing/README_dev.md:3-9]()

---

## Step 2: Create Virtual Environment (Optional but Recommended)

Using Conda or Pyenv to create an isolated environment prevents dependency conflicts:

### Using Conda

```shell
conda create -n chatchat python=3.9
conda activate chatchat
```

### Using Pyenv

```shell
pyenv virtualenv 3.9.0 chatchat
pyenv activate chatchat
```

**Note**: Creating a dedicated environment is strongly recommended before installing Poetry to ensure Poetry uses the correct Python interpreter.

Sources: [docs/contributing/README_dev.md:16-18](), [docs/contributing/code.md:14-16]()

---

## Step 3: Install Poetry

Poetry is the dependency management tool used by Langchain-Chatchat. Install it using `pipx` (recommended) or `pip`:

### Method 1: Install with pipx (Recommended)

```shell
python -m pip install --user pipx
python -m pipx ensurepath
pipx install poetry
```

### Method 2: Install with pip

```shell
pip install poetry
```

### Configure Poetry for Virtual Environments

If you're using Conda or Pyenv, configure Poetry to use your active Python environment:

```shell
poetry config virtualenvs.prefer-active-python true
```

This ensures Poetry creates its virtual environment using the Python from your Conda/Pyenv environment rather than the system Python.

### Verify Installation

```shell
poetry --version
```

Expected output: `Poetry (version 1.x.x)`

Sources: [docs/contributing/README_dev.md:16-27](), [docs/contributing/code.md:14-24](), [.github/actions/poetry_setup/action.yml:72-79]()

---

## Step 4: Install Project Dependencies

Navigate to the main library directory and install dependencies:

```shell
cd libs/chatchat-server/
poetry install --with lint,test -E xinference
```

### Command Breakdown

| Component | Purpose |
|-----------|---------|
| `poetry install` | Installs all dependencies from `pyproject.toml` |
| `--with lint,test` | Includes optional dependency groups for linting and testing |
| `-E xinference` | Installs extras for Xinference model backend support |

### What Happens During Installation

1. Poetry reads `pyproject.toml` and resolves all dependencies
2. Creates a `poetry.lock` file (if not present) with pinned versions
3. Installs packages into the virtual environment
4. Creates `chatchat-<version>.dist-info` folder in `site-packages` with a `direct_url.json` pointing to your development directory

This makes the local source code available as an editable package, so changes you make are immediately reflected without reinstallation.

### Alternative: pip editable install

For simpler setups without Poetry's advanced features:

```shell
pip install -e .
```

Sources: [docs/contributing/README_dev.md:29-43](), [docs/contributing/code.md:27-39]()

---

## Step 5: Configure IDE and Project Root

### Set Source Root

If your IDE (PyCharm, VS Code, etc.) requires specifying a source root, set it to:

```
Langchain-Chatchat/libs/chatchat-server/
```

This ensures proper import resolution and code navigation.

### VS Code Configuration Example

Create `.vscode/settings.json` in the repository root:

```json
{
    "python.defaultInterpreterPath": "${workspaceFolder}/../.venv/bin/python",
    "python.analysis.extraPaths": [
        "${workspaceFolder}/libs/chatchat-server"
    ]
}
```

### PyCharm Configuration

1. Open **Settings → Project Structure**
2. Mark `libs/chatchat-server/` as **Sources Root**
3. Select the Poetry virtual environment as the project interpreter

Sources: [docs/contributing/README_dev.md:58-61]()

---

## Step 6: Set Data Directory

Langchain-Chatchat requires a data directory for configuration files, knowledge bases, logs, and databases. Set the `CHATCHAT_ROOT` environment variable:

```shell
export CHATCHAT_ROOT=/path/to/chatchat_data
```

**Linux/macOS**: Add to `~/.bashrc` or `~/.zshrc`:
```shell
echo 'export CHATCHAT_ROOT=/path/to/chatchat_data' >> ~/.bashrc
source ~/.bashrc
```

**Windows PowerShell**:
```powershell
$env:CHATCHAT_ROOT="C:\path\to\chatchat_data"
[System.Environment]::SetEnvironmentVariable('CHATCHAT_ROOT', 'C:\path\to\chatchat_data', 'User')
```

If not set, Chatchat uses a default location based on your OS.

Sources: [docs/contributing/README_dev.md:62-66]()

---

## Step 7: Initialize Configuration

Initialize the project configuration files and data directory structure:

```shell
cd libs/chatchat-server
python chatchat/cli.py init
```

### What Gets Created

```mermaid
graph TB
    Root["CHATCHAT_ROOT/"]
    
    Data["data/"]
    KB["knowledge_base/"]
    
    Config["basic_settings.yaml"]
    Model["model_settings.yaml"]
    KBConf["kb_settings.yaml"]
    Tool["tool_settings.yaml"]
    Prompt["prompt_settings.yaml"]
    
    DBFile["chatchat.db<br/>(SQLite database)"]
    
    Logs["logs/<br/>(application logs)"]
    
    Root --> Data
    Root --> KB
    Root --> Config
    Root --> Model
    Root --> KBConf
    Root --> Tool
    Root --> Prompt
    Root --> DBFile
    Root --> Logs
    
    Data -.->|"Contains"| SampleDocs["Sample documents"]
    KB -.->|"Contains"| SamplesKB["samples/<br/>content/, vector_store/"]
```

**Figure 2**: Directory structure created by `chatchat init` command

### Configuration Files Created

| File | Purpose |
|------|---------|
| `basic_settings.yaml` | Server ports, logging levels, paths |
| `model_settings.yaml` | LLM and embedding model configurations |
| `kb_settings.yaml` | Vector store settings, chunking parameters |
| `tool_settings.yaml` | Tool enable/disable, API keys |
| `prompt_settings.yaml` | System prompts, model-specific templates |

**Warning**: Running `chatchat init` will overwrite existing configuration files. Back up custom configurations before re-running.

Sources: [docs/contributing/README_dev.md:68-76]()

---

## Step 8: Initialize Knowledge Base

Create the initial knowledge base with sample documents:

```shell
python chatchat/cli.py kb --recreate-vs
```

### Command Options

| Option | Description |
|--------|-------------|
| `--recreate-vs` | Drops existing vector stores and recreates from scratch |
| `--embed-model` | Specify embedding model (default from `model_settings.yaml`) |
| `--kb-names` | Recreate only specific knowledge bases |

### Example: Recreate Specific KB

```shell
python chatchat/cli.py kb --recreate-vs --kb-names samples
```

**Warning**: The `--recreate-vs` flag **deletes all existing knowledge base data**. Back up important knowledge bases before running.

### What Happens During KB Initialization

```mermaid
sequenceDiagram
    participant CLI as chatchat/cli.py
    participant KBService as KB Service Factory
    participant Loader as Document Loaders
    participant Splitter as Text Splitter
    participant Embedder as Embedding Model
    participant VectorDB as Vector Store
    
    CLI->>KBService: kb --recreate-vs
    KBService->>KBService: Drop existing vector stores
    KBService->>Loader: Load sample documents
    Loader->>Loader: Detect file types<br/>(PDF, DOCX, etc.)
    Loader-->>Splitter: Return Document[]
    Splitter->>Splitter: Chunk with overlap<br/>(CHUNK_SIZE, OVERLAP_SIZE)
    Splitter-->>Embedder: Return split Documents
    Embedder->>Embedder: Generate embeddings<br/>(bge-large-zh-v1.5)
    Embedder-->>VectorDB: Embeddings + metadata
    VectorDB->>VectorDB: Store in FAISS/Milvus/etc.
    VectorDB-->>CLI: KB initialized
```

**Figure 3**: Knowledge base initialization process showing document loading, splitting, embedding, and storage

Sources: [docs/contributing/README_dev.md:78-87](), [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:312-410]()

---

## Step 9: Start Development Server

Start all services (API server and WebUI):

```shell
python chatchat/cli.py start -a
```

### Command Options

| Option | Description | Default |
|--------|-------------|---------|
| `-a, --all-webui` | Start API server + WebUI | API only |
| `--api-host` | API server host | `0.0.0.0` |
| `--api-port` | API server port | `7861` |
| `--webui-port` | WebUI port | `8501` |
| `--nohup` | Run in background | Foreground |

### Example: Custom Ports

```shell
python chatchat/cli.py start -a --api-port 8000 --webui-port 8080
```

### Service Endpoints

Once started, access:

| Service | URL | Description |
|---------|-----|-------------|
| API Server | http://localhost:7861 | FastAPI backend with REST endpoints |
| API Documentation | http://localhost:7861/docs | Interactive Swagger UI |
| WebUI | http://localhost:8501 | Streamlit chat interface |

### Development Server Architecture

```mermaid
graph TB
    subgraph "Development Process"
        CliStart["chatchat/cli.py start -a"]
        CliMain["chatchat/cli.py::main()"]
        StartCmd["chatchat/cli.py::start_command()"]
    end
    
    subgraph "API Server Process"
        Startup["chatchat/server/api_server/server_app.py::create_app()"]
        FastAPI["FastAPI Application Instance"]
        
        Routes["API Routes"]
        ChatRoutes["api_server/chat_routes.py"]
        KBRoutes["api_server/kb_routes.py"]
        MCPRoutes["api_server/mcp_routes.py"]
        
        FastAPI --> Routes
        Routes --> ChatRoutes
        Routes --> KBRoutes
        Routes --> MCPRoutes
    end
    
    subgraph "WebUI Process"
        WebUIEntry["webui.py::main()"]
        StreamlitApp["Streamlit Application"]
        DialoguePage["webui_pages/dialogue/dialogue.py"]
        KBPage["webui_pages/knowledge_base/knowledge_base.py"]
        MCPPage["webui_pages/mcp_management/mcp_management_page.py"]
        
        WebUIEntry --> StreamlitApp
        StreamlitApp --> DialoguePage
        StreamlitApp --> KBPage
        StreamlitApp --> MCPPage
    end
    
    subgraph "Ports"
        Port7861["Port 7861<br/>API Server"]
        Port8501["Port 8501<br/>WebUI Server"]
    end
    
    CliStart --> CliMain
    CliMain --> StartCmd
    StartCmd --> Startup
    StartCmd --> WebUIEntry
    
    Startup --> Port7861
    WebUIEntry --> Port8501
    
    Port8501 -.->|"HTTP Requests"| Port7861
```

**Figure 4**: Development server startup process showing CLI entry points and how services are launched

Sources: [docs/contributing/README_dev.md:89-95]()

---

## Updating Dependencies

When dependencies in `pyproject.toml` change (e.g., after pulling updates from upstream), update your environment:

```shell
cd libs/chatchat-server
poetry update
```

This updates packages to their latest compatible versions and regenerates `poetry.lock`.

### Selective Updates

Update specific packages only:

```shell
poetry update langchain langchain-core
```

### Adding New Dependencies

When contributing code that requires new packages:

```shell
poetry add package-name
poetry add --group dev package-name  # For development dependencies
```

Sources: [docs/contributing/README_dev.md:44-46]()

---

## Building the Package

To test packaging changes or create a distributable wheel:

```shell
cd libs/chatchat-server
poetry build
```

This creates distribution files in `dist/`:
- `chatchat-<version>.tar.gz` (source distribution)
- `chatchat-<version>-py3-none-any.whl` (wheel)

### Testing the Built Package

Install the built package in a clean environment:

```shell
pip install dist/chatchat-<version>-py3-none-any.whl
```

Sources: [docs/contributing/README_dev.md:48-56]()

---

## Common Development Tasks

### Running Tests

```shell
cd libs/chatchat-server
poetry run pytest tests/
```

### Code Formatting

Format code with `ruff`:

```shell
make format
```

Format only changed files:

```shell
make format_diff
```

### Linting

Run linters:

```shell
make lint
```

### Type Checking

Run type checker:

```shell
poetry run mypy chatchat/
```

Sources: [docs/contributing/code.md:41-61]()

---

## Troubleshooting

### Poetry Installation Issues

**Problem**: `poetry: command not found` after installation

**Solution**: Ensure `pipx` bin directory is in PATH:
```shell
pipx ensurepath
# Restart shell
```

### Import Errors

**Problem**: `ModuleNotFoundError: No module named 'chatchat'`

**Solution**: Ensure you're in the correct directory and Poetry environment is activated:
```shell
cd libs/chatchat-server
poetry shell
```

### Port Already in Use

**Problem**: `Address already in use` when starting server

**Solution**: Kill existing process or use different ports:
```shell
# Find and kill process
lsof -ti:7861 | xargs kill -9

# Or use different port
python chatchat/cli.py start -a --api-port 7862
```

### Configuration Not Found

**Problem**: `Configuration file not found`

**Solution**: Ensure `CHATCHAT_ROOT` is set and `chatchat init` was run:
```shell
echo $CHATCHAT_ROOT  # Should show your data directory
python chatchat/cli.py init
```

### Poetry Virtual Environment Issues

**Problem**: Poetry creates environment in wrong location

**Solution**: Configure Poetry to use active Python:
```shell
poetry config virtualenvs.prefer-active-python true
poetry config virtualenvs.in-project true  # Creates .venv in project dir
poetry install --no-root  # Reinstall
```

Sources: [docs/contributing/README_dev.md:1-97](), [docs/contributing/code.md:1-63]()

---

## Next Steps

With your development environment set up, you can:

1. **Explore the codebase**: See [Project Structure](#8.2) for an overview of modules and packages
2. **Make changes**: Edit code and see changes reflected immediately (editable install)
3. **Run tests**: Ensure your changes don't break existing functionality
4. **Submit contributions**: See [Contributing Guide](#8.4) for PR guidelines

For debugging techniques and logging configuration, see [Logging and Debugging](#8.3).

Sources: [docs/contributing/README.md:1-33]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/contributing/README.md](docs/contributing/README.md)
- [docs/contributing/README_dev.md](docs/contributing/README_dev.md)
- [docs/contributing/code.md](docs/contributing/code.md)
- [docs/install/README_xinference.md](docs/install/README_xinference.md)
- [docs/install/README_xinference_en.md](docs/install/README_xinference_en.md)
- [libs/chatchat-server/.env](libs/chatchat-server/.env)
- [libs/chatchat-server/chatchat/__init__.py](libs/chatchat-server/chatchat/__init__.py)
- [libs/chatchat-server/chatchat/server/knowledge_base/utils.py](libs/chatchat-server/chatchat/server/knowledge_base/utils.py)
- [libs/chatchat-server/chatchat/utils.py](libs/chatchat-server/chatchat/utils.py)
- [libs/chatchat-server/langchain_chatchat/agents/format_scratchpad/all_tools.py](libs/chatchat-server/langchain_chatchat/agents/format_scratchpad/all_tools.py)
- [libs/chatchat-server/pyproject.toml](libs/chatchat-server/pyproject.toml)
- [pyproject.toml](pyproject.toml)

</details>



This document describes the physical and logical organization of the Langchain-Chatchat codebase, including package layout, dependency management, module hierarchy, and key entry points. For information about setting up a development environment, see [Development Environment Setup](#8.1). For details about configuration file structure, see [Configuration System](#3.2).

## Overview

Langchain-Chatchat is organized as a Poetry-managed Python package with a monorepo structure. The main application code resides in `libs/chatchat-server/`, which contains two top-level Python packages:
- `chatchat`: Core server, API, WebUI, and knowledge base functionality
- `langchain_chatchat`: Agent system, tools, and LangChain integrations

The project uses Poetry for dependency management and includes a CLI tool (`chatchat`) for initialization, knowledge base management, and server startup.

Sources: [libs/chatchat-server/pyproject.toml:1-261](), [docs/contributing/README_dev.md:1-97]()

---

## Physical Directory Layout

The repository follows a monorepo structure with the main application in a subdirectory:

```mermaid
graph TB
    Root["Langchain-Chatchat/<br/>(Repository Root)"]
    
    Root --> RootPyproject["pyproject.toml<br/>(Workspace config)"]
    Root --> Docs["docs/<br/>(Documentation)"]
    Root --> LibsDir["libs/<br/>(Main packages)"]
    
    LibsDir --> ChatchatServer["chatchat-server/<br/>(Main application)"]
    
    ChatchatServer --> ServerPyproject["pyproject.toml<br/>(Package definition)"]
    ChatchatServer --> ChatchatPkg["chatchat/<br/>(Core package)"]
    ChatchatServer --> LangchainChatchatPkg["langchain_chatchat/<br/>(Agent package)"]
    ChatchatServer --> DotEnv[".env<br/>(Environment variables)"]
    
    ChatchatPkg --> CLI["cli.py<br/>(Entry point)"]
    ChatchatPkg --> Settings["settings/<br/>(Configuration)"]
    ChatchatPkg --> Server["server/<br/>(API & services)"]
    ChatchatPkg --> Utils["utils.py<br/>(Logging, utilities)"]
    ChatchatPkg --> Init["__init__.py<br/>(Version: 0.3.1.3)"]
    
    Server --> KnowledgeBase["knowledge_base/<br/>(KB services)"]
    Server --> Chat["chat/<br/>(Chat logic)"]
    Server --> API["api_server/<br/>(FastAPI routes)"]
    Server --> WebUI["webui/<br/>(Streamlit UI)"]
    
    LangchainChatchatPkg --> Agents["agents/<br/>(Agent implementations)"]
    LangchainChatchatPkg --> AgentToolkits["agent_toolkits/<br/>(Tool definitions)"]
    
    style ChatchatServer fill:#e1f5ff
    style ChatchatPkg fill:#fff4e1
    style LangchainChatchatPkg fill:#ffe1e1
```

**Runtime Data Directory:** The application uses a separate data directory (configured via `CHATCHAT_ROOT` environment variable or `basic_settings.DATA_PATH`) for storing:
- Knowledge base files (`KB_ROOT_PATH`)
- Vector stores
- SQLite/PostgreSQL database
- Log files (`LOG_PATH`)
- Configuration YAML files (after `chatchat init`)

Sources: [libs/chatchat-server/pyproject.toml:7-10](), [docs/contributing/README_dev.md:58-66](), [libs/chatchat-server/chatchat/__init__.py:1]()

---

## Package Organization and Entry Points

The project is distributed as `langchain-chatchat` on PyPI but contains two internal packages with distinct responsibilities:

```mermaid
graph LR
    subgraph "PyPI Package: langchain-chatchat"
        subgraph "chatchat (Core)"
            CLI[cli.py]
            Settings[settings/]
            Server[server/]
            Utils[utils.py]
        end
        
        subgraph "langchain_chatchat (Extensions)"
            Agents[agents/]
            Toolkits[agent_toolkits/]
            FormatScratchpad[format_scratchpad/]
        end
    end
    
    subgraph "Entry Points"
        CLICmd["$ chatchat<br/>(Poetry script)"]
        APIStart["API Server<br/>(FastAPI on port 7861)"]
        WebUIStart["WebUI<br/>(Streamlit on port 8501)"]
    end
    
    CLICmd -->|"chatchat.cli:main"| CLI
    CLI -->|"start -a"| APIStart
    CLI -->|"start -a"| WebUIStart
    CLI -->|init| Settings
    CLI -->|kb| Server
    
    Server --> KBAPI["api_server/api/kb_routes.py"]
    Server --> ChatAPI["api_server/api/chat_routes.py"]
    Server --> WebUIPages["webui/pages/dialogue_page.py"]
    
    ChatAPI --> Agents
    Toolkits --> Agents
    
    style chatchat fill:#fff4e1
    style langchain_chatchat fill:#ffe1e1
    style Entry Points fill:#f0fff0
```

**Package Definitions:**

| Package | Purpose | Key Modules |
|---------|---------|-------------|
| `chatchat` | Core server, API, WebUI, knowledge base | `cli`, `settings`, `server`, `utils` |
| `langchain_chatchat` | Agent system, tool definitions, LangChain integrations | `agents`, `agent_toolkits` |

**CLI Entry Point:** Defined in [libs/chatchat-server/pyproject.toml:12-13]() as `chatchat = 'chatchat.cli:main'`

Sources: [libs/chatchat-server/pyproject.toml:7-13](), [docs/contributing/README_dev.md:33-39]()

---

## Dependency Management with Poetry

The project uses Poetry (not `requirements.txt`) for dependency management. This ensures reproducible builds and simplifies environment setup.

### Core Dependencies

From [libs/chatchat-server/pyproject.toml:15-73]():

| Category | Key Dependencies | Purpose |
|----------|------------------|---------|
| **LangChain** | `langchain`, `langchain-community`, `langchain-openai` | Agent orchestration, tool calling, model integrations |
| **API Framework** | `fastapi`, `uvicorn`, `sse_starlette` | REST API server with streaming support |
| **WebUI** | `streamlit`, `streamlit-chatbox`, `streamlit-antd-components` | Interactive web interface |
| **Document Processing** | `unstructured`, `PyMuPDF`, `rapidocr_onnxruntime`, `python-docx` | PDF, DOCX, image OCR |
| **Vector Stores** | `faiss-cpu`, `elasticsearch`, `pymysql` | Knowledge base backends |
| **Database** | `SQLAlchemy` | ORM for message persistence |
| **Configuration** | `pydantic`, `pydantic_settings`, `ruamel_yaml` | Settings validation and YAML parsing |
| **MCP Support** | `mcp` | Model Context Protocol integration |
| **Logging** | `loguru` | Structured logging |

### Optional Dependencies

Defined as Poetry extras in [libs/chatchat-server/pyproject.toml:74-77]():

```toml
[tool.poetry.extras]
xinference = ["xinference_client"]
zhipuai = ["zhipuai"]
ollama = ["ollama"]
```

Install with: `poetry install -E xinference` or `pip install langchain-chatchat[xinference]`

### Development Dependencies

Three optional dependency groups for development:

| Group | Purpose | Install Command |
|-------|---------|-----------------|
| `test` | pytest, mocking, fixtures | `poetry install --with test` |
| `lint` | ruff (formatter/linter) | `poetry install --with lint` |
| `dev` | jupyter, development tools | `poetry install --with dev` |

**Standard Development Install:**
```bash
cd libs/chatchat-server
poetry install --with lint,test -E xinference
```

Sources: [libs/chatchat-server/pyproject.toml:15-190](), [docs/contributing/README_dev.md:29-39](), [docs/contributing/code.md:27-40]()

---

## Module Hierarchy and Responsibilities

The following diagram maps high-level system components (from the architecture overview) to their concrete implementation modules:

```mermaid
graph TB
    subgraph "chatchat Package"
        direction TB
        
        subgraph "CLI (chatchat.cli)"
            CLIMain["cli.py:main()"]
            CLIInit["init command"]
            CLIKb["kb command"]
            CLIStart["start command"]
        end
        
        subgraph "Settings (chatchat.settings)"
            SettingsContainer["SettingsContainer<br/>(Singleton)"]
            BasicSettings["BasicSettings<br/>(LOG_PATH, KB_ROOT_PATH)"]
            KBSettings["KBSettings<br/>(CHUNK_SIZE, DEFAULT_VS_TYPE)"]
            ApiModelSettings["ApiModelSettings<br/>(MODEL_PLATFORMS)"]
        end
        
        subgraph "Server (chatchat.server)"
            direction LR
            
            subgraph "API Routes"
                ChatRoutes["api_server/api/chat_routes.py<br/>POST /chat/completions"]
                KBRoutes["api_server/api/kb_routes.py<br/>KB CRUD endpoints"]
                MCPRoutes["api_server/api/mcp_routes.py<br/>MCP management"]
            end
            
            subgraph "Knowledge Base"
                KBService["knowledge_base/kb_service/<br/>KBServiceFactory"]
                KBUtils["knowledge_base/utils.py<br/>KnowledgeFile, text splitters"]
                FaissKB["kb_service/faiss_kb_service.py"]
                MilvusKB["kb_service/milvus_kb_service.py"]
            end
            
            subgraph "Chat Logic"
                ChatEngine["chat/chat.py<br/>chat() function"]
                FileChat["chat/file_chat.py<br/>file_chat() function"]
            end
            
            subgraph "WebUI"
                DialoguePage["webui/pages/dialogue_page.py<br/>Streamlit chat interface"]
                MCPPage["webui/pages/mcp_management_page.py"]
            end
        end
        
        subgraph "Utils"
            Logger["utils.py:build_logger()<br/>Loguru-based logging"]
        end
    end
    
    subgraph "langchain_chatchat Package"
        direction TB
        
        subgraph "Agents"
            AgentRegistry["agents/agents_registry.py<br/>agents_registry() factory"]
            PlatformKnowledge["agents/platform_knowledge_mode.py"]
            PlatformAgent["agents/platform_agent.py"]
        end
        
        subgraph "Agent Toolkits"
            ToolsFactory["agent_toolkits/tools_factory.py<br/>@regist_tool decorator"]
            SearchKB["agent_toolkits/all_tools/search_kb.py"]
            Text2SQL["agent_toolkits/all_tools/text2sql.py"]
            MCPTools["agent_toolkits/all_tools/mcp_tool.py"]
        end
        
        subgraph "Format Scratchpad"
            FormatMessages["format_scratchpad/all_tools.py<br/>format_to_platform_tool_messages()"]
        end
    end
    
    CLIStart --> ChatRoutes
    CLIStart --> DialoguePage
    CLIInit --> SettingsContainer
    CLIKb --> KBService
    
    ChatRoutes --> ChatEngine
    ChatEngine --> AgentRegistry
    AgentRegistry --> PlatformKnowledge
    PlatformKnowledge --> ToolsFactory
    ToolsFactory --> SearchKB
    SearchKB --> KBService
    
    KBRoutes --> KBService
    KBService --> FaissKB
    KBService --> KBUtils
    
    DialoguePage --> ChatRoutes
    MCPPage --> MCPRoutes
    
    style "chatchat Package" fill:#fff9e6
    style "langchain_chatchat Package" fill:#f0fff0
```

Sources: [libs/chatchat-server/chatchat/cli.py:1]() (implied), [libs/chatchat-server/chatchat/settings/]() (implied), [libs/chatchat-server/chatchat/server/]() (implied), [libs/chatchat-server/langchain_chatchat/]() (implied)

---

## Key Module Details

### CLI Module (`chatchat/cli.py`)

Entry point for all command-line operations. Registered as a Poetry script in [libs/chatchat-server/pyproject.toml:12-13]().

**Commands:**
- `chatchat init`: Initializes configuration YAML files in `CHATCHAT_ROOT`
- `chatchat kb`: Knowledge base operations (create, delete, rebuild)
- `chatchat start -a`: Starts both API server and WebUI

Sources: [docs/contributing/README_dev.md:72-94]()

---

### Settings Module (`chatchat/settings/`)

Centralized configuration management using Pydantic models. Settings are loaded from YAML files in `CHATCHAT_ROOT`.

**Key Classes:**
- `SettingsContainer`: Singleton that caches all settings
- `BasicSettings`: Paths, logging, server config from `basic_settings.yaml`
- `KBSettings`: Vector store config, chunking params from `kb_settings.yaml`
- `ApiModelSettings`: Model platforms, API keys from `model_settings.yaml`
- `ToolSettings`: Tool enable/disable from `tool_settings.yaml`
- `PromptSettings`: System prompts from `prompt_settings.yaml`

Sources: [docs/contributing/README_dev.md:68-76]()

---

### Knowledge Base Module (`chatchat/server/knowledge_base/`)

Handles document processing, vector storage, and retrieval.

**Key Files:**
- `kb_service/kb_service.py`: Abstract base class for KB implementations
- `kb_service/faiss_kb_service.py`: FAISS vector store implementation
- `kb_service/milvus_kb_service.py`: Milvus vector store implementation
- `utils.py`: Document loaders, text splitters, `KnowledgeFile` class

**Document Processing Pipeline:**

From [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:312-410]():

```mermaid
graph LR
    File["KnowledgeFile<br/>(filename, kb_name)"]
    Loader["get_loader()<br/>(by file extension)"]
    Docs["file2docs()<br/>(langchain Documents)"]
    Splitter["make_text_splitter()<br/>(TextSplitter)"]
    Chunks["docs2texts()<br/>(chunked Documents)"]
    Enhance["zh_title_enhance()<br/>(optional title enhancement)"]
    
    File --> Loader
    Loader --> Docs
    Docs --> Splitter
    Splitter --> Chunks
    Chunks --> Enhance
    
    style File fill:#e1f5ff
    style Chunks fill:#f0fff0
```

**Supported File Types:** Defined in `LOADER_DICT` at [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:97-140]():
- Documents: PDF, DOCX, DOC, TXT, MD, RTF
- Spreadsheets: CSV, XLSX, XLS
- Images: PNG, JPG, JPEG, BMP (with OCR)
- Presentations: PPT, PPTX
- Others: HTML, JSON, XML, EPUB, IPYNB

Sources: [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:1-502]()

---

### Chat Module (`chatchat/server/chat/`)

Orchestrates LLM conversations with tool calling and knowledge base retrieval.

**Key Functions:**
- `chat()`: Main chat function with agent execution
- `file_chat()`: Temporary knowledge base chat for uploaded files
- `create_models_from_config()`: Initializes LLM/embedding models
- `create_models_chains()`: Sets up LangChain chains

Sources: Inferred from architecture diagrams

---

### Agent Module (`langchain_chatchat/agents/`)

Implements different agent types for various LLM capabilities.

**Agent Implementations:**
- `platform_knowledge_mode.py`: XML output format with MCP tool support
- `platform_agent.py`: Standard tool calling
- `glm3.py`: GLM-3/4 specific format
- `qwen.py`: Qwen-2/1.5 specific format
- `tool_calling.py`: Native function calling

**Factory Function:** `agents_registry()` routes to appropriate agent based on `agent_type` parameter

Sources: Inferred from architecture diagrams

---

### Agent Toolkits Module (`langchain_chatchat/agent_toolkits/`)

Defines tools available to agents using the `@regist_tool` decorator.

**Built-in Tools:**
- `search_kb.py`: Knowledge base vector search
- `text2sql.py`: Natural language to SQL conversion
- `search_internet.py`: Web search integration
- `text2images.py`: Image generation
- `calculate.py`: Mathematical operations
- `mcp_tool.py`: Dynamic MCP tool loading

Sources: Inferred from architecture diagrams

---

### WebUI Module (`chatchat/server/webui/`)

Streamlit-based web interface running on port 8501.

**Key Pages:**
- `dialogue_page.py`: Main chat interface with tool selection
- `mcp_management_page.py`: MCP connection management UI

Sources: Inferred from architecture diagrams

---

### Utilities Module (`chatchat/utils.py`)

Logging and helper functions.

**Key Functions:**
- `build_logger()`: Creates Loguru logger instance with file output
- `get_config_dict()`: Generates logging configuration
- `_filter_logs()`: Filters logs based on verbosity setting

**Logging Configuration:** Log files are written to `Settings.basic_settings.LOG_PATH`. Debug logs are hidden unless `Settings.basic_settings.log_verbose=True`.

Sources: [libs/chatchat-server/chatchat/utils.py:1-135]()

---

## Python Version Requirements

The project requires Python 3.10 or 3.11, excluding version 3.9.7:

From [libs/chatchat-server/pyproject.toml:16]():
```toml
python = ">=3.10,<3.12,!=3.9.7"
```

This constraint is inherited from LangChain dependencies.

Sources: [libs/chatchat-server/pyproject.toml:16]()

---

## Environment Variables and Configuration Files

**Environment Variables:**
- `CHATCHAT_ROOT`: Data directory path (defaults to `~/chatchat-data`)
- `PYTHON_KEYRING_BACKEND`: Set to `keyring.backends.null.Keyring` in development

From [libs/chatchat-server/.env:1-2]():
```
PYTHON_KEYRING_BACKEND=keyring.backends.null.Keyring
```

**Configuration Files (in `CHATCHAT_ROOT`):**
- `basic_settings.yaml`: Paths, logging, server config
- `model_settings.yaml`: LLM/embedding model platforms
- `kb_settings.yaml`: Vector store and chunking config
- `tool_settings.yaml`: Tool enable/disable flags
- `prompt_settings.yaml`: System prompts and templates

These files are created by `chatchat init` command.

Sources: [libs/chatchat-server/.env:1-2](), [docs/contributing/README_dev.md:68-76]()

---

## Build and Distribution

### Building the Package

From [docs/contributing/README_dev.md:48-56]():

```bash
cd libs/chatchat-server
poetry build
```

This creates wheel and source distributions in the `dist/` directory.

### Package Metadata

From [libs/chatchat-server/pyproject.toml:1-10]():

```toml
[tool.poetry]
name = "langchain-chatchat"
version = "0.3.1.3"
description = "Langchain-Chatchat (formerly langchain-ChatGLM), local knowledge based LLM (like ChatGLM, Qwen and Llama) RAG and Agent app with langchain"
authors = ["chatchat"]
packages = [
    {include = "chatchat"},
    {include = "langchain_chatchat"}
]
```

**Version Number:** Also defined in [libs/chatchat-server/chatchat/__init__.py:1]() as `__version__ = "0.3.1.3"`

Sources: [libs/chatchat-server/pyproject.toml:1-10](), [libs/chatchat-server/chatchat/__init__.py:1](), [docs/contributing/README_dev.md:48-56]()

---

## Development Workflow

### Installing in Editable Mode

From [docs/contributing/README_dev.md:33-39]():

**With Poetry:**
```bash
cd libs/chatchat-server
poetry install --with lint,test -E xinference
```

**With pip:**
```bash
pip install -e .
```

This creates a `.dist-info` folder in `site-packages` with a `direct_url.json` pointing to your development directory, allowing you to edit code without reinstalling.

### Code Formatting and Linting

The project uses `ruff` for formatting and linting. From [docs/contributing/code.md:44-60]():

```bash
cd libs/chatchat-server
make format           # Format all code
make format_diff      # Format only changed files
```

Sources: [docs/contributing/README_dev.md:29-56](), [docs/contributing/code.md:27-60]()

---

## Summary

The Langchain-Chatchat project structure is organized around two main Python packages:

1. **`chatchat`**: Core server functionality (API, WebUI, knowledge base, settings)
2. **`langchain_chatchat`**: Agent system and tool definitions

Key characteristics:
- **Poetry-based**: All dependencies managed through `pyproject.toml`
- **CLI-driven**: Single `chatchat` command for initialization, KB management, and server startup
- **Configuration-centric**: YAML files in `CHATCHAT_ROOT` control all behavior
- **Modular**: Clear separation between API layer, business logic, agent system, and data layer
- **Extensible**: `@regist_tool` decorator enables easy addition of custom tools

For development, install with `poetry install --with lint,test` from `libs/chatchat-server/`. The package can be installed system-wide via `pip install langchain-chatchat` or used in editable mode for development.

---

# Page: Logging and Debugging

# Logging and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/chatchat-server/.env](libs/chatchat-server/.env)
- [libs/chatchat-server/chatchat/__init__.py](libs/chatchat-server/chatchat/__init__.py)
- [libs/chatchat-server/chatchat/server/api_server/server_routes.py](libs/chatchat-server/chatchat/server/api_server/server_routes.py)
- [libs/chatchat-server/chatchat/server/chat/completion.py](libs/chatchat-server/chatchat/server/chat/completion.py)
- [libs/chatchat-server/chatchat/server/chat/file_chat.py](libs/chatchat-server/chatchat/server/chat/file_chat.py)
- [libs/chatchat-server/chatchat/startup.py](libs/chatchat-server/chatchat/startup.py)
- [libs/chatchat-server/chatchat/utils.py](libs/chatchat-server/chatchat/utils.py)
- [libs/chatchat-server/langchain_chatchat/agents/format_scratchpad/all_tools.py](libs/chatchat-server/langchain_chatchat/agents/format_scratchpad/all_tools.py)
- [libs/chatchat-server/pyproject.toml](libs/chatchat-server/pyproject.toml)
- [libs/chatchat-server/tests/api/test_server_state_api.py](libs/chatchat-server/tests/api/test_server_state_api.py)
- [pyproject.toml](pyproject.toml)

</details>



This document covers the logging infrastructure and debugging techniques in Langchain-Chatchat. It explains how logs are generated, where they are stored, how to configure logging behavior, and how to effectively debug issues in the system.

For information about development environment setup, see [Development Environment Setup](#8.1). For project structure and module organization, see [Project Structure](#8.2).

---

## Logging Architecture

Langchain-Chatchat employs a **dual logging system** that combines `loguru` for application-level logging with Python's standard `logging` module for framework and dependency logging. This hybrid approach provides colorized, human-readable console output while maintaining compatibility with libraries that use standard logging.

### Logging System Components

```mermaid
graph TB
    subgraph "Application Layer"
        AppCode["Application Code<br/>(chat.py, file_chat.py, etc)"]
    end
    
    subgraph "Logging Layer"
        BuildLogger["build_logger()<br/>chatchat/utils.py"]
        LoguruCore["loguru.logger<br/>Colorized, filtered"]
        StdLogging["logging.config<br/>Standard Python logging"]
    end
    
    subgraph "Configuration"
        Settings["Settings.basic_settings<br/>LOG_PATH, log_verbose"]
        GetConfig["get_config_dict()<br/>Logging configuration"]
        FilterLogs["_filter_logs()<br/>Debug/traceback filtering"]
    end
    
    subgraph "Output Targets"
        Console["Console Output<br/>Colorized (loguru)"]
        FileLoguru["Log Files<br/>(loguru handlers)"]
        FileStd["Log Files<br/>(RotatingFileHandler)"]
    end
    
    AppCode -->|"build_logger('name')"| BuildLogger
    BuildLogger --> LoguruCore
    BuildLogger --> Settings
    
    LoguruCore --> FilterLogs
    FilterLogs --> Console
    FilterLogs --> FileLoguru
    
    StdLogging --> GetConfig
    GetConfig --> Settings
    StdLogging --> FileStd
    
    style BuildLogger fill:#f9f9f9
    style LoguruCore fill:#f9f9f9
    style Settings fill:#f9f9f9
```

**Sources**: [libs/chatchat-server/chatchat/utils.py:1-135](), [libs/chatchat-server/chatchat/startup.py:1-378]()

### Dual Logging Strategy

| Component | Library | Purpose | Configuration |
|-----------|---------|---------|---------------|
| **Application Logging** | `loguru` | User-facing logs with colors, filtering | `build_logger()` function |
| **Framework Logging** | `logging` | uvicorn, FastAPI, dependencies | `logging.config.dictConfig()` |
| **Console Output** | `loguru` | Colorized terminal output | Default handler with filter |
| **File Output** | Both | Persistent log storage | `LOG_PATH` + subdirectories |

---

## The `build_logger()` Function

The primary interface for application logging is the `build_logger()` function, which creates cached, filtered `loguru` logger instances.

### Function Signature and Behavior

```python
@cached(max_size=100, algorithm=CachingAlgorithmFlag.LRU)
def build_logger(log_file: str = "chatchat"):
    """
    Build a logger with colorized output and a log file
    - Caches logger instances (max 100) to prevent duplicate handlers
    - Filters logs based on Settings.basic_settings.log_verbose
    - Adds file handler if log_file is specified
    """
```

**Sources**: [libs/chatchat-server/chatchat/utils.py:23-48]()

### Log Filtering Logic

```mermaid
graph LR
    LogRecord["Log Record"]
    CheckLevel{"Level <= DEBUG<br/>(level.no <= 10)"}
    CheckVerbose{"log_verbose<br/>enabled?"}
    CheckError{"Level == ERROR<br/>(level.no == 40)"}
    StripTrace["Strip traceback<br/>if not verbose"]
    Output["Output Log"]
    Drop["Drop Log"]
    
    LogRecord --> CheckLevel
    CheckLevel -->|Yes| CheckVerbose
    CheckLevel -->|No| CheckError
    CheckVerbose -->|No| Drop
    CheckVerbose -->|Yes| Output
    CheckError -->|Yes| CheckVerbose
    CheckError -->|No| Output
    CheckVerbose -->|No| StripTrace
    StripTrace --> Output
```

**Sources**: [libs/chatchat-server/chatchat/utils.py:13-20]()

The `_filter_logs()` function implements this logic:
- **Debug logs** (level ≤ 10): Only shown when `Settings.basic_settings.log_verbose=True`
- **Error tracebacks** (level = 40): Stripped when `log_verbose=False` by setting `record["exception"] = None`
- **Other logs**: Always displayed

---

## Log Files and Storage Structure

### Log File Organization

```mermaid
graph TB
    subgraph "File System"
        Root["CHATCHAT_ROOT"]
        LogPath["LOG_PATH<br/>(logs/)"]
        
        subgraph "Timestamped Subdirectories"
            ApiDir["run_api_server_{timestamp}/"]
            WebUIDir["run_webui_{timestamp}/"]
            MainDir["start_main_server_{timestamp}/"]
            
            ApiLog["run_api_server_{timestamp}.log"]
            WebUILog["run_webui_{timestamp}.log"]
            MainLog["start_main_server_{timestamp}.log"]
        end
        
        subgraph "Application Logs"
            ChatchatLog["chatchat.log"]
            ApiAppLog["api.log"]
            OtherLogs["Other component logs"]
        end
    end
    
    Root --> LogPath
    LogPath --> ApiDir
    LogPath --> WebUIDir
    LogPath --> MainDir
    LogPath --> ChatchatLog
    LogPath --> ApiAppLog
    LogPath --> OtherLogs
    
    ApiDir --> ApiLog
    WebUIDir --> WebUILog
    MainDir --> MainLog
```

**Sources**: [libs/chatchat-server/chatchat/startup.py:62-68](), [libs/chatchat-server/chatchat/utils.py:63-70]()

### Log File Path Construction

The `get_log_file()` function creates timestamped log directories:

```python
def get_log_file(log_path: str, sub_dir: str):
    """
    sub_dir should contain a timestamp from get_timestamp_ms()
    Creates a new directory for each run
    """
    log_dir = os.path.join(log_path, sub_dir)
    os.makedirs(log_dir, exist_ok=False)  # Fails if exists
    return os.path.join(log_dir, f"{sub_dir}.log")
```

**Example paths**:
- API Server: `{LOG_PATH}/run_api_server_1703123456789/run_api_server_1703123456789.log`
- WebUI: `{LOG_PATH}/run_webui_1703123456790/run_webui_1703123456790.log`
- Application: `{LOG_PATH}/chatchat.log` (via `build_logger()`)

**Sources**: [libs/chatchat-server/chatchat/utils.py:63-70](), [libs/chatchat-server/chatchat/utils.py:132-134]()

---

## Standard Logging Configuration

For framework and dependency logging, Chatchat uses Python's standard `logging` module with a `RotatingFileHandler`.

### Logging Configuration Dictionary

```mermaid
graph TB
    subgraph "get_config_dict() Parameters"
        LogLevel["log_level: str<br/>(INFO, DEBUG, etc)"]
        LogFile["log_file_path: str"]
        MaxBytes["log_max_bytes: int<br/>(1GB default)"]
        BackupCount["log_backup_count: int<br/>(3 files default)"]
    end
    
    subgraph "Configuration Structure"
        Formatters["Formatters<br/>timestamp + level + message"]
        Handlers["Handlers<br/>stream + rotating file"]
        Loggers["Loggers<br/>chatchat_core + root"]
        Filters["Filters<br/>LoggerNameFilter"]
    end
    
    subgraph "Handlers Detail"
        StreamH["StreamHandler<br/>Console output"]
        FileH["RotatingFileHandler<br/>File output with rotation"]
    end
    
    LogLevel --> Formatters
    LogLevel --> Handlers
    LogFile --> FileH
    MaxBytes --> FileH
    BackupCount --> FileH
    
    Formatters --> Handlers
    Handlers --> StreamH
    Handlers --> FileH
    Handlers --> Loggers
    Filters --> Handlers
```

**Sources**: [libs/chatchat-server/chatchat/utils.py:73-129]()

### Configuration Applied at Startup

Each server component applies logging configuration during startup:

| Component | Invocation Location | Log File Pattern |
|-----------|---------------------|------------------|
| **API Server** | `run_api_server()` | `run_api_server_{timestamp}/` |
| **WebUI Server** | `run_webui()` | `run_webui_{timestamp}/` |
| **Main Server** | `start_main_server()` | `start_main_server_{timestamp}/` |

**Sources**: [libs/chatchat-server/chatchat/startup.py:40-69](), [libs/chatchat-server/chatchat/startup.py:72-172](), [libs/chatchat-server/chatchat/startup.py:208-373]()

---

## Using the Logger in Code

### Creating a Logger Instance

```python
from chatchat.utils import build_logger

# Default logger (writes to chatchat.log)
logger = build_logger()

# Component-specific logger (writes to api.log)
logger = build_logger("api")

# Logger without file output
logger = build_logger(log_file=None)
```

**Sources**: [libs/chatchat-server/chatchat/server/chat/file_chat.py:28-31](), [libs/chatchat-server/chatchat/server/chat/completion.py:10-13]()

### Logging Methods and Colored Output

`loguru` supports colored output with XML-style tags:

```python
# Standard logging levels
logger.debug("Debug message")
logger.info("Info message")
logger.warning("Warning message")
logger.error("Error message")

# Colored output (only visible in console)
logger.info("<green>Success!</green>")
logger.warning("<yellow>Caution</yellow>")
logger.error("<red>Error occurred</red>")

# Exception logging with traceback
try:
    risky_operation()
except Exception as e:
    logger.exception("Operation failed")  # Includes traceback
```

### Logger Usage Examples in Codebase

| Location | Logger Creation | Usage |
|----------|----------------|-------|
| **file_chat.py** | `logger = build_logger()` | `logger.error(f"Failed to add documents: {e}")` |
| **completion.py** | `logger = build_logger()` | `logger.warning("streaming progress interrupted")` |
| **startup.py** | `logger = build_logger()` | `logger.info(f"正在启动服务")`, `logger.error(e)` |

**Sources**: [libs/chatchat-server/chatchat/server/chat/file_chat.py:28-31](), [libs/chatchat-server/chatchat/server/chat/file_chat.py:108](), [libs/chatchat-server/chatchat/server/chat/completion.py:13](), [libs/chatchat-server/chatchat/server/chat/completion.py:73](), [libs/chatchat-server/chatchat/startup.py:24-27](), [libs/chatchat-server/chatchat/startup.py:256-257]()

---

## Debugging Techniques

### Enabling Verbose Logging

The `log_verbose` setting in `basic_settings.yaml` controls debug output visibility:

```yaml
# basic_settings.yaml
log_verbose: true  # Show debug logs and exception tracebacks
```

When `log_verbose=True`:
- All debug-level logs (level ≤ 10) are displayed
- Full exception tracebacks are included in error logs
- Useful for troubleshooting complex issues

When `log_verbose=False` (default):
- Debug logs are filtered out
- Exception tracebacks are stripped from error logs
- Cleaner output for production

**Sources**: [libs/chatchat-server/chatchat/utils.py:13-20]()

### Component-Specific Debugging

```mermaid
graph TB
    subgraph "Debug by Component"
        APIDebug["API Server Logs<br/>run_api_server_{timestamp}"]
        WebUIDebug["WebUI Logs<br/>run_webui_{timestamp}"]
        ChatDebug["Chat System<br/>Application logs"]
        KBDebug["Knowledge Base<br/>Application logs"]
        AgentDebug["Agent Execution<br/>Application logs"]
    end
    
    subgraph "Log Locations"
        TimestampDirs["Timestamped directories<br/>in LOG_PATH"]
        AppLogs["Component-specific .log files<br/>in LOG_PATH"]
    end
    
    APIDebug --> TimestampDirs
    WebUIDebug --> TimestampDirs
    ChatDebug --> AppLogs
    KBDebug --> AppLogs
    AgentDebug --> AppLogs
```

**Steps to debug a specific component**:

1. **Identify the component**: API server, WebUI, chat system, knowledge base, etc.
2. **Enable verbose logging**: Set `log_verbose: true` in `basic_settings.yaml`
3. **Locate the log file**: 
   - For API/WebUI: Check timestamped directories in `LOG_PATH`
   - For application logic: Check component-specific `.log` files
4. **Examine the logs**: Look for error messages, exception tracebacks, and debug output
5. **Add additional logging**: Insert `logger.debug()` calls in relevant code sections

**Sources**: [libs/chatchat-server/chatchat/startup.py:62-68](), [libs/chatchat-server/chatchat/startup.py:163-169](), [libs/chatchat-server/chatchat/startup.py:220-228]()

### Debugging Asynchronous and Streaming Code

Many components use async/await and streaming responses. When debugging these:

**Asyncio Cancellation**:
```python
try:
    async for token in callback.aiter():
        yield token
except asyncio.exceptions.CancelledError:
    logger.warning("streaming progress has been interrupted by user.")
    return
```

**Sources**: [libs/chatchat-server/chatchat/server/chat/file_chat.py:232-234](), [libs/chatchat-server/chatchat/server/chat/completion.py:72-74]()

This pattern is used throughout the codebase to handle client disconnections during streaming responses. When debugging streaming issues:
- Check for `CancelledError` warnings in logs
- Verify that cleanup happens properly after cancellation
- Look for stuck tasks or resource leaks

### Debugging Agent Execution

Agent execution involves multiple components. To debug agent issues:

```mermaid
sequenceDiagram
    participant Code as "Application Code"
    participant Agent as "PlatformToolsRunnable"
    participant Tools as "Tool Execution"
    participant Model as "LLM Backend"
    participant Logger as "Log Output"
    
    Code->>Logger: logger.debug("Starting agent")
    Code->>Agent: invoke(input)
    Agent->>Logger: Log action decision
    Agent->>Model: Generate action
    Model-->>Agent: Action response
    Agent->>Logger: Log tool call
    Agent->>Tools: Execute tool
    Tools-->>Agent: Tool output
    Tools->>Logger: Log tool result
    Agent->>Logger: Log final answer
    Agent-->>Code: Return result
```

**Key logging points for agent debugging**:
- Action selection by LLM
- Tool invocation with arguments
- Tool execution results
- Observation processing
- Final answer generation

**Sources**: [libs/chatchat-server/langchain_chatchat/agents/format_scratchpad/all_tools.py:56-136]()

---

## Log Rotation and Management

### Rotating File Handler Configuration

The standard logging system uses `RotatingFileHandler` with these defaults:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `maxBytes` | 3GB (1024³ × 3) | Maximum size before rotation |
| `backupCount` | 3 | Number of backup files to keep |
| `encoding` | utf-8 | File encoding |
| `mode` | append | Open mode |

**Sources**: [libs/chatchat-server/chatchat/startup.py:62-68](), [libs/chatchat-server/chatchat/utils.py:73-129]()

### Log File Lifecycle

```mermaid
graph LR
    Active["Active Log File<br/>name.log"]
    Rotate1["First Rotation<br/>name.log.1"]
    Rotate2["Second Rotation<br/>name.log.2"]
    Rotate3["Third Rotation<br/>name.log.3"]
    Delete["Deleted"]
    
    Active -->|"Reaches maxBytes"| Rotate1
    Rotate1 -->|"Next rotation"| Rotate2
    Rotate2 -->|"Next rotation"| Rotate3
    Rotate3 -->|"Next rotation"| Delete
```

**Behavior**:
- When `name.log` reaches 3GB, it's renamed to `name.log.1`
- Previous `name.log.1` becomes `name.log.2`, etc.
- After 3 backups, oldest file is deleted
- New logs write to fresh `name.log`

---

## Configuration Reference

### Basic Settings Related to Logging

From `basic_settings.yaml`:

```yaml
# Log directory path (relative to CHATCHAT_ROOT)
LOG_PATH: logs

# Enable verbose logging (debug output and tracebacks)
log_verbose: false
```

### Programmatic Access to Log Settings

```python
from chatchat.settings import Settings

# Access log path
log_path = Settings.basic_settings.LOG_PATH

# Check verbose mode
is_verbose = Settings.basic_settings.log_verbose

# Log path is relative to CHATCHAT_ROOT
full_log_path = Settings.CHATCHAT_ROOT / Settings.basic_settings.LOG_PATH
```

**Sources**: [libs/chatchat-server/chatchat/utils.py:10](), [libs/chatchat-server/chatchat/utils.py:14-19](), [libs/chatchat-server/chatchat/utils.py:45]()

---

## Common Debugging Scenarios

### Scenario 1: API Request Failures

**Symptoms**: API returns errors, no response, or unexpected behavior

**Debugging steps**:
1. Enable verbose logging: `log_verbose: true`
2. Check API server logs: `{LOG_PATH}/run_api_server_{timestamp}/`
3. Look for request handling errors
4. Check model backend connectivity
5. Verify request/response format

### Scenario 2: Knowledge Base Indexing Issues

**Symptoms**: Documents not indexed, search returns no results

**Debugging steps**:
1. Check for upload errors in logs
2. Look for embedding model failures
3. Verify vector store connection
4. Check document parsing errors
5. Example: `logger.error(f"Failed to add documents to faiss: {e}")`

**Sources**: [libs/chatchat-server/chatchat/server/chat/file_chat.py:107-108]()

### Scenario 3: Streaming Response Interruptions

**Symptoms**: Partial responses, connection drops, `CancelledError` logs

**Debugging steps**:
1. Check for `CancelledError` warnings in logs
2. Verify client connection stability
3. Check for timeout issues
4. Look for resource cleanup after cancellation
5. Example: `logger.warning("streaming progress has been interrupted by user.")`

**Sources**: [libs/chatchat-server/chatchat/server/chat/file_chat.py:232-234](), [libs/chatchat-server/chatchat/server/chat/completion.py:72-74]()

### Scenario 4: Agent Tool Execution Failures

**Symptoms**: Agent doesn't call tools, tools return errors, infinite loops

**Debugging steps**:
1. Enable verbose logging
2. Add debug logging to tool execution
3. Check tool registration and availability
4. Verify tool input/output formats
5. Look for action parsing errors

**Sources**: [libs/chatchat-server/langchain_chatchat/agents/format_scratchpad/all_tools.py:28-136]()

---

## Best Practices for Logging

### When Adding New Logs

1. **Use appropriate log levels**:
   - `debug()`: Detailed diagnostic information
   - `info()`: General informational messages
   - `warning()`: Warning messages for recoverable issues
   - `error()`: Error messages for failures
   - `exception()`: Error messages with full traceback

2. **Create component-specific loggers**:
   ```python
   logger = build_logger("my_component")
   ```

3. **Include context in log messages**:
   ```python
   logger.error(f"Failed to process file {filename}: {error}")
   ```

4. **Use structured logging for complex data**:
   ```python
   logger.info(f"Request params: {params}")
   ```

5. **Guard expensive debug operations**:
   ```python
   if Settings.basic_settings.log_verbose:
       logger.debug(f"Expensive debug info: {expensive_operation()}")
   ```

### Log Message Guidelines

| Do | Don't |
|----|-------|
| Include relevant variable values | Log sensitive data (API keys, passwords) |
| Use descriptive error messages | Use generic "Error occurred" messages |
| Log at decision points | Over-log in tight loops |
| Include timestamps (automatic) | Manually format timestamps |
| Use colored output for emphasis | Rely on colors in log files |

---

## Monitoring and Production Logging

### Log Monitoring Strategies

For production deployments:

1. **Centralized log collection**: Use tools like ELK stack, Splunk, or CloudWatch to aggregate logs from multiple instances
2. **Log parsing**: Extract structured data from log messages for analysis
3. **Alerting**: Set up alerts for error patterns or anomalies
4. **Log retention**: Implement appropriate retention policies for compliance
5. **Performance monitoring**: Track log file sizes and rotation frequency

### Key Log Patterns to Monitor

| Pattern | Severity | Action |
|---------|----------|--------|
| `CancelledError` | INFO | Normal streaming interruption |
| `Failed to add documents` | ERROR | KB indexing issue |
| `Model request failed` | ERROR | Backend connectivity problem |
| `Exception` with traceback | ERROR | Application error requiring investigation |
| Repeated connection errors | CRITICAL | Infrastructure issue |

**Sources**: [libs/chatchat-server/chatchat/server/chat/file_chat.py:232-234](), [libs/chatchat-server/chatchat/server/chat/file_chat.py:107-108](), [libs/chatchat-server/chatchat/server/chat/completion.py:72-74]()

---

## Summary

Langchain-Chatchat's logging system provides:

- **Dual logging**: `loguru` for applications, standard `logging` for frameworks
- **Filtered output**: Controlled by `log_verbose` setting
- **Organized storage**: Timestamped directories for each component
- **Colored console output**: Enhanced readability during development
- **Rotating log files**: Automatic management with configurable size and retention
- **Cached logger instances**: Performance optimization via `@cached` decorator

The primary interface is `build_logger()`, which should be used in all application code to ensure consistent logging behavior and filtering.

---

# Page: Contributing Guide

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/contributing/README.md](docs/contributing/README.md)
- [docs/contributing/README_dev.md](docs/contributing/README_dev.md)
- [docs/contributing/agent.md](docs/contributing/agent.md)
- [docs/contributing/code.md](docs/contributing/code.md)
- [docs/install/README_xinference.md](docs/install/README_xinference.md)
- [docs/install/README_xinference_en.md](docs/install/README_xinference_en.md)
- [libs/chatchat-server/chatchat/server/agents_registry/__init__.py](libs/chatchat-server/chatchat/server/agents_registry/__init__.py)
- [libs/chatchat-server/chatchat/server/knowledge_base/utils.py](libs/chatchat-server/chatchat/server/knowledge_base/utils.py)

</details>



This document provides guidelines for developers who wish to contribute to the Langchain-Chatchat project. It covers the development environment setup, code quality standards, testing requirements, pull request process, and guidelines for extending the system with custom tools and agents.

For information about setting up a development environment for daily use, see [Development Environment Setup](#8.1). For details on the project structure and codebase organization, see [Project Structure](#8.2). For logging and debugging techniques, see [Logging and Debugging](#8.3).

## Ways to Contribute

The Langchain-Chatchat project welcomes contributions in multiple forms:

| Contribution Type | Description | Key Areas |
|------------------|-------------|-----------|
| **Code** | Bug fixes, feature implementations, infrastructure improvements | Core logic, API endpoints, agent systems, tools |
| **Documentation** | User guides, API documentation, code comments | Wiki pages, inline documentation, README files |
| **Testing** | Unit tests, integration tests, bug reports | `tests/unit_tests/`, `tests/integration_tests/` |
| **Discussions** | Answering user questions, feature discussions | GitHub Issues, Discussions |

Accepted contributions result in automatic addition to the project's contributor list once merged to the `master` branch.

Sources: [docs/contributing/README.md:1-33]()

## Development Environment Setup

### Installation Process

The project uses Poetry for dependency management starting from version 0.3.0. The development setup requires Python 3.8+ and follows this workflow:

```mermaid
flowchart TD
    Start["Clone Repository"] --> Conda["Create Conda Environment<br/>(Optional)"]
    Conda --> Poetry["Install Poetry<br/>pipx or pip"]
    Poetry --> Config["Configure Poetry<br/>poetry config virtualenvs.prefer-active-python true"]
    Config --> Dir["Navigate to Project Directory<br/>cd libs/chatchat-server/"]
    Dir --> Install["Install Dependencies<br/>poetry install --with lint,test -E xinference"]
    Install --> SetRoot["Set CHATCHAT_ROOT<br/>export CHATCHAT_ROOT=/path/to/data"]
    SetRoot --> Init["Initialize Configuration<br/>python chatchat/cli.py init"]
    Init --> KB["Initialize Knowledge Base<br/>python chatchat/cli.py kb --recreate-vs"]
    KB --> Start2["Start Services<br/>python chatchat/cli.py start -a"]
    
    style Poetry fill:#f9f9f9
    style Install fill:#f9f9f9
    style Init fill:#f9f9f9
```

**Installation Commands:**

```bash
# Clone the repository
git clone https://github.com/chatchat-space/Langchain-Chatchat.git
cd Langchain-Chatchat/libs/chatchat-server/

# Install Poetry (if using Conda, create environment first)
conda create -n chatchat python=3.9
conda activate chatchat
poetry config virtualenvs.prefer-active-python true

# Install dependencies with development extras
poetry install --with lint,test -E xinference

# Alternative: pip editable install
pip install -e .

# Set data root directory
cd chatchat
export CHATCHAT_ROOT=/path/to/chatchat_data

# Initialize configuration files
python chatchat/cli.py init

# Initialize knowledge base
python chatchat/cli.py kb --recreate-vs

# Start all services
python chatchat/cli.py start -a
```

Sources: [docs/contributing/README_dev.md:1-97](), [docs/contributing/code.md:12-38]()

### Key Directory Structure

When developing, set the source root to `Langchain-Chatchat/libs/chatchat-server/`. The project structure includes:

| Directory | Purpose |
|-----------|---------|
| `chatchat/server/` | Main server code: API routes, chat logic, agents |
| `chatchat/server/agent/` | Agent implementations and tool registry |
| `chatchat/server/knowledge_base/` | KB services, document processing |
| `chatchat/settings/` | Configuration system, YAML settings |
| `chatchat/cli.py` | Command-line interface entry point |
| `tests/unit_tests/` | Unit test files |
| `tests/integration_tests/` | Integration test files |

Poetry creates a `chatchat-<version>.dist-info` folder in `site-packages` with `direct_url.json` pointing to your development environment, enabling live code changes without reinstallation.

Sources: [docs/contributing/README_dev.md:58-66](), [docs/contributing/code.md:27-39]()

### Updating Dependencies

When dependencies change in `pyproject.toml`, update the development environment:

```bash
cd libs/chatchat-server/
poetry update
```

To build and test the package distribution:

```bash
poetry build  # Creates dist/ with .whl and .tar.gz files
```

Sources: [docs/contributing/README_dev.md:43-56]()

## Code Standards and Quality

### Formatting and Linting

The project uses `ruff` for code formatting and linting. All code must pass these checks before being merged.

**Formatting Commands:**

```bash
cd libs/chatchat-server/
make format  # Format all files in the library

# Or format only changed files in current branch
make format_diff
```

The `format_diff` command is useful when modifying only part of the codebase, as it formats only files changed relative to the `master` branch.

The CI system automatically runs linting and formatting checks on all pull requests. Ensure these pass locally before submitting:

```bash
make lint  # Run linting checks
make test  # Run test suite
```

Sources: [docs/contributing/code.md:41-63]()

### Testing Requirements

When contributing code changes, follow these testing guidelines:

| Change Type | Testing Requirement |
|------------|-------------------|
| **New Feature** | Add unit tests in `tests/unit_tests/` or integration tests in `tests/integration_tests/` |
| **Bug Fix** | Add a test case that reproduces the bug and verifies the fix |
| **Refactoring** | Ensure existing tests still pass |
| **Documentation** | Update affected documentation pages |

Test files should mirror the structure of the source code. For example, tests for `chatchat/server/agent/tools_factory.py` should be in `tests/unit_tests/server/agent/test_tools_factory.py`.

Sources: [docs/contributing/code.md:1-10]()

## Pull Request Process

### Fork and Pull Request Workflow

Contributors should follow the "fork and pull request" workflow. Do not commit directly to the `master` branch unless you are a project maintainer.

```mermaid
flowchart LR
    Fork["Fork Repository"] --> Clone["Clone Fork Locally"]
    Clone --> Branch["Create Feature Branch<br/>git checkout -b feature/my-feature"]
    Branch --> Develop["Make Code Changes"]
    Develop --> Format["Run Formatting<br/>make format"]
    Format --> Lint["Run Linting<br/>make lint"]
    Lint --> Test["Run Tests<br/>make test"]
    Test --> Commit["Commit Changes<br/>git commit -m 'description'"]
    Commit --> Push["Push to Fork<br/>git push origin feature/my-feature"]
    Push --> PR["Create Pull Request"]
    PR --> Review["Code Review"]
    Review --> CI["CI Checks<br/>Formatting, Linting, Tests"]
    CI --> Changes{"Changes<br/>Requested?"}
    Changes -->|Yes| Develop
    Changes -->|No| Merge["Merge to master"]
    
    style Format fill:#f9f9f9
    style Lint fill:#f9f9f9
    style Test fill:#f9f9f9
    style CI fill:#f9f9f9
```

**Pull Request Checklist:**

1. Follow the pull request template provided in the repository
2. Ensure all CI checks pass (linting, formatting, tests)
3. Add tests for new features or bug fixes
4. Update documentation if adding new functionality
5. Keep changes focused - one feature or fix per PR
6. Write clear commit messages describing the changes

The CI system automatically runs quality checks. Pull requests cannot be merged until all checks pass.

Sources: [docs/contributing/code.md:1-10]()

## Extending Chatchat

### Adding Custom Tools

The tool system uses the `@regist_tool` decorator for registering new tools. Tools are stored in `chatchat/server/agent/tools_factory/` and become available to all agent types.

**Tool Registration Flow:**

```mermaid
flowchart TB
    Define["Define Tool Function<br/>with @regist_tool decorator"] --> Params["Specify Parameters<br/>with Field descriptions"]
    Params --> Logic["Implement Tool Logic"]
    Logic --> Output["Return BaseToolOutput"]
    Output --> Registry["tools_registry.py<br/>Tool automatically registered"]
    Registry --> Load["Agent Factory<br/>load_mcp_tools() or similar"]
    Load --> Available["Tool Available to Agents<br/>platform-knowledge-mode, platform-agent, etc."]
    Available --> Agent["PlatformToolsRunnable<br/>Agent Executor"]
    Agent --> Execute["Tool Execution<br/>LLM calls tool with args"]
    Execute --> Result["Observation returned to LLM"]
    
    style Define fill:#f9f9f9
    style Registry fill:#f9f9f9
    style Agent fill:#f9f9f9
```

**Example: Simple Calculator Tool**

```python
# File: chatchat/server/agent/tools_factory/calculate.py
from chatchat.server.agent.tools_registry import regist_tool, BaseToolOutput
from chatchat.server.pydantic_v1 import Field

@regist_tool(title="数学计算器")
def calculate(text: str = Field(description="a math expression")) -> BaseToolOutput:
    """
    Useful to answer questions about simple calculations.
    Translate user question to a math expression that can be evaluated by numexpr.
    """
    import numexpr
    
    try:
        ret = str(numexpr.evaluate(text))
    except Exception as e:
        ret = f"wrong: {e}"
    
    return BaseToolOutput(ret)
```

**Example: Wrapping LangChain Tool**

```python
# File: chatchat/server/agent/tools_factory/shell.py
from langchain_community.tools import ShellTool
from chatchat.server.pydantic_v1 import Field
from chatchat.server.agent.tools_registry import BaseToolOutput, regist_tool

@regist_tool(title="系统命令")
def shell(query: str = Field(description="The command to execute")):
    """Use Shell to execute system shell commands"""
    tool = ShellTool()
    return BaseToolOutput(tool.run(tool_input=query))
```

**Key Components:**

- `@regist_tool(title="...")`: Decorator that registers the tool with the agent system
- `Field(description="...")`: Pydantic field with description used for LLM function calling
- `BaseToolOutput`: Wrapper class for tool return values
- Function docstring: Provides guidance to the LLM on when to use the tool

Sources: [docs/contributing/agent.md:33-78]()

### Built-in Tools

The project includes these built-in tools in `chatchat/server/agent/tools_factory/`:

| Tool | File/Function | Purpose |
|------|---------------|---------|
| `calculate` | `calculate.py` | Mathematical expression evaluation |
| `search_internet` | Tool implementation | Web search via search engines |
| `search_local_knowledgebase` | Tool implementation | Vector search in knowledge bases |
| `text2sql` | Tool implementation | Natural language to SQL conversion |
| `text2images` | Tool implementation | Image generation from text |
| `shell` | Tool implementation | System command execution |
| Various others | Multiple files | Weather, maps, Wikipedia, Wolfram, etc. |

Sources: [docs/contributing/agent.md:12-32]()

### Optimizing Tool Usage

To improve the likelihood of the LLM calling your tool, include strong hints in user prompts. For example:

**For Internet Search:**
```
使用这个工具是因为用户需要在联网进行搜索。这些问题通常是你不知道的,这些问题具有特点:
- 联网帮我查询 xxx
- 我想知道最新的新闻
```

**For Local Knowledge Base:**
```
使用这个工具是希望用户能够获取本地的知识,这些知识通常是你自身能力不具备的专业问题,或者用户指定了某个任务的。
例如:
- 告诉我 关于 xxx 的 xxx 信息
- xxx 中 xxx 的 xxx 是什么
```

Sources: [docs/contributing/agent.md:79-109]()

### Creating Custom Agents

Custom agent implementations are stored in `chatchat/server/agent/agents_registry/`. The agent registry in `agents_registry()` routes to different agent types based on model capabilities.

**Agent Types:**

| Agent Type | Purpose | Models |
|-----------|---------|--------|
| `platform-knowledge-mode` | XML output format, MCP tool support | General models with XML parsing |
| `platform-agent` | Standard tool calling | General models with function calling |
| `glm3` / `glm4` | GLM-specific prompts and parsers | GLM-3, GLM-4 |
| `qwen` | Qwen-specific prompts and parsers | Qwen-2, Qwen-1.5 |
| `tool-calling` | Native function calling | Models with native tool calling |

To create a custom agent:

1. Create a new file in `chatchat/server/agent/agents_registry/`
2. Implement the agent class extending appropriate base classes
3. Register in `agents_registry()` function
4. Add model-specific prompts to `prompt_settings.yaml` if needed

**Customizing Agent Prompts:**

Agent prompts are defined in `prompt_settings.yaml`. If your model doesn't work with LangChain's default Struct Agent template, customize the prompt:

```yaml
# Example GLM-3 prompt customization
agent_prompts:
  glm3:
    template: |
      You can answer using the tools. Respond to the human as helpfully and
      accurately as possible.
      You have access to the following tools:
      {tools}
      
      Use a json blob to specify a tool by providing an action key (tool name)
      and an action_input key (tool input).
      ...
```

If the model's output format doesn't match LangChain's expected format, you must also implement custom parsing logic similar to GLM-3/GLM-4 implementations.

Sources: [docs/contributing/agent.md:1-11](), [docs/contributing/agent.md:110-133]()

## Issue Management

### GitHub Issue Guidelines

The project tracks bugs and feature requests through GitHub Issues. When reporting issues:

1. Use the provided issue template
2. Provide detailed context, steps to reproduce, and expected vs. actual behavior
3. Include version information and environment details
4. Avoid one-sentence issue descriptions without context

Issues without adequate information or responses within 15 days will be closed. Maintainers will prompt for additional details if needed.

### Feature Requests

Feature requests related to RAG (Retrieval-Augmented Generation) topics receive priority consideration if they attract community attention. Well-documented feature requests with clear use cases are more likely to be incorporated into the development roadmap.

Sources: [docs/contributing/README.md:15-26]()

## Getting Help

The maintainers aim to make development accessible. When encountering issues:

1. **Documentation Issues**: Check related wiki pages ([Development Environment Setup](#8.1), [Project Structure](#8.2))
2. **Technical Questions**: Open a GitHub Discussion or comment on relevant Issues
3. **Build/CI Problems**: Contact maintainers if linting, formatting, or testing rules seem incorrect
4. **Conceptual Contributions**: If your approach is sound but conflicts with current rules, maintainers may adjust standards

The project values developer experience. If tooling (diff checking, formatting, linting, testing) blocks your contribution, reach out for assistance. Rules can be adjusted when contributions provide sufficient value.

Sources: [docs/contributing/README.md:27-33]()

## Git Ignore Configuration

The project uses `.gitignore` to exclude generated files and sensitive data:

**Key Exclusions:**
- Configuration files: `*.yaml`, `*.json`, `config/`
- Logs: `*.log`, `*.log.*`
- Data directories: `/libs/chatchat-server/chatchat/data/*` (except samples)
- Python artifacts: `__pycache__/`, `*.pyc`, `.pytest_cache/`, `dist/`, `build/`
- IDE files: `.vscode/`, `.idea/`
- Poetry lock file: `poetry.lock` (for library projects)
- Environment files: `.env`, `venv/`, `.venv/`

When contributing, avoid committing configuration files containing local paths, API keys, or generated data. The `.gitignore` preserves sample data in `knowledge_base/samples/` but excludes vector stores and user-generated content.

Sources: [.gitignore:1-184]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [libs/chatchat-server/chatchat/pydantic_settings_file.py](libs/chatchat-server/chatchat/pydantic_settings_file.py)
- [libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py](libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py)
- [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/es_kb_service.py](libs/chatchat-server/chatchat/server/knowledge_base/kb_service/es_kb_service.py)
- [libs/chatchat-server/chatchat/settings.py](libs/chatchat-server/chatchat/settings.py)
- [libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/client.py](libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/client.py)
- [libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/tools.py](libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/tools.py)
- [libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_knowledge_output_parsers.py](libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_knowledge_output_parsers.py)
- [libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_tools.py](libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_tools.py)
- [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py](libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py)
- [libs/chatchat-server/langchain_chatchat/agents/react/create_prompt_template.py](libs/chatchat-server/langchain_chatchat/agents/react/create_prompt_template.py)
- [libs/chatchat-server/langchain_chatchat/agents/structured_chat/platform_knowledge_bind.py](libs/chatchat-server/langchain_chatchat/agents/structured_chat/platform_knowledge_bind.py)
- [libs/chatchat-server/tests/data/knowledge_base/test_kb_for_migrate/content/readme.md](libs/chatchat-server/tests/data/knowledge_base/test_kb_for_migrate/content/readme.md)
- [libs/chatchat-server/tests/integration_tests/mcp_platform_tools/test_mcp_platform_tools.py](libs/chatchat-server/tests/integration_tests/mcp_platform_tools/test_mcp_platform_tools.py)

</details>



This section provides complete reference documentation for Langchain-Chatchat's command-line interface, REST API endpoints, and configuration files. Use this as a lookup guide for all available commands, API endpoints, and configuration options.

**For detailed API endpoint documentation**, see [9.2 API Reference](#9.2).

**For complete configuration file documentation**, see [9.3 Configuration Reference](#9.3).

**For CLI usage examples and tutorials**, see [2. Getting Started](#2).

---

## Overview of Reference Components

Langchain-Chatchat provides three main interface layers for system interaction and configuration:

```mermaid
graph TB
    User["Developer/User"]
    
    subgraph "Interface Layers"
        CLI["CLI Commands<br/>chatchat init, kb, start"]
        API["REST API<br/>Port 7861<br/>OpenAI-compatible"]
        Config["YAML Configuration<br/>*_settings.yaml files"]
    end
    
    subgraph "Core System"
        Services["Application Services<br/>API Server, WebUI"]
        KB["Knowledge Base System"]
        Models["Model Backends"]
    end
    
    User -->|Executes| CLI
    User -->|Configures| Config
    User -->|Calls| API
    
    CLI -->|Manages| Services
    CLI -->|Manages| KB
    Config -->|Configures| Services
    Config -->|Configures| Models
    API -->|Provides Access| Services
    
    style CLI fill:#f9f9f9
    style API fill:#f9f9f9
    style Config fill:#f9f9f9
```

**Sources:** [README.md:1-373](), [libs/chatchat-server/chatchat/settings.py:1-100]()

---

## CLI Commands Reference

The `chatchat` command-line tool provides project management, knowledge base operations, and service control.

### Command Structure

```mermaid
graph LR
    chatchat["chatchat"]
    
    subgraph "Primary Commands"
        init["init<br/>Initialize project"]
        kb["kb<br/>Knowledge base ops"]
        start["start<br/>Start services"]
    end
    
    subgraph "KB Subcommands"
        kb_r["-r, --recreate<br/>Rebuild KB"]
        kb_e["--embed-model<br/>Specify embed model"]
    end
    
    subgraph "Start Options"
        start_a["-a, --all<br/>Start all services"]
        start_api["--api-only<br/>API server only"]
        start_webui["--webui-only<br/>WebUI only"]
    end
    
    chatchat --> init
    chatchat --> kb
    chatchat --> start
    
    kb --> kb_r
    kb --> kb_e
    
    start --> start_a
    start --> start_api
    start --> start_webui
```

**Sources:** [README.md:189-283](), [README_en.md:61-82]()

### chatchat init

**Purpose:** Initialize project configuration and data directories.

**Syntax:**
```bash
chatchat init [OPTIONS]
```

**Operations Performed:**
1. Creates `CHATCHAT_ROOT` directory structure
2. Generates default YAML configuration templates:
   - `basic_settings.yaml`
   - `model_settings.yaml`
   - `kb_settings.yaml`
   - `tool_settings.yaml`
   - `prompt_settings.yaml`
3. Copies sample knowledge base content
4. Creates required subdirectories (`data/`, `logs/`, `media/`, `temp/`)

**Environment Variables:**
- `CHATCHAT_ROOT`: Root directory for data and config files (defaults to current directory if not set)

**Example:**
```bash
# Set custom data directory
export CHATCHAT_ROOT=/path/to/chatchat_data

# Initialize
chatchat init
```

**Output:** Creates directory structure and prints confirmation messages.

**Sources:** [README.md:173-197](), [libs/chatchat-server/chatchat/settings.py:14-15, 116-128]()

---

### chatchat kb

**Purpose:** Manage knowledge base operations including creation, rebuilding, and deletion.

**Syntax:**
```bash
chatchat kb [OPTIONS]
```

**Options:**

| Option | Long Form | Description | Example |
|--------|-----------|-------------|---------|
| `-r` | `--recreate` | Rebuild all knowledge bases | `chatchat kb -r` |
| | `--embed-model MODEL` | Specify embedding model for initialization | `chatchat kb -r --embed-model=text-embedding-3-small` |

**Recreate Process:**
1. Loads documents from `KB_ROOT_PATH/KB_NAME/content/`
2. Splits documents using configured `TEXT_SPLITTER_NAME`
3. Generates embeddings using specified or default `EMBEDDING_MODEL`
4. Indexes vectors in configured `DEFAULT_VS_TYPE` (FAISS/Milvus/ES/etc)
5. Stores metadata in database at `DB_ROOT_PATH`

**Output Example:**
```text
----------------------------------------------------------------------------------------------------
知识库名称      ：samples
知识库类型      ：faiss
向量模型：      ：bge-large-zh-v1.5
知识库路径      ：/path/to/chatchat/data/knowledge_base/samples
文件总数量      ：47
入库文件数      ：42
知识条目数      ：740
用时            ：0:02:29.701002
----------------------------------------------------------------------------------------------------

总计用时        ：0:02:33.414425
```

**Prerequisites:**
- Model backend (e.g., Xinference) must be running
- Embedding model must be loaded and configured in `model_settings.yaml`

**Common Issues:**
- **Windows hang on rebuild**: Run `pip uninstall python-magic-bin` then reinstall with specific version
- **Connection timeout**: Ensure `HTTPX_DEFAULT_TIMEOUT` in `basic_settings.yaml` is sufficient

**Sources:** [README.md:229-257](), [README_en.md:372-409]()

---

### chatchat start

**Purpose:** Start application services (API server and/or WebUI).

**Syntax:**
```bash
chatchat start [OPTIONS]
```

**Options:**

| Option | Long Form | Description | Default Ports |
|--------|-----------|-------------|---------------|
| `-a` | `--all` | Start both API server and WebUI | API: 7861, WebUI: 8501 |
| | `--api-only` | Start only API server | 7861 |
| | `--webui-only` | Start only WebUI server | 8501 |

**Service Architecture:**
```mermaid
graph TB
    subgraph "chatchat start -a"
        API["API Server<br/>FastAPI<br/>Port: DEFAULT_BIND_HOST:7861"]
        WebUI["WebUI Server<br/>Streamlit<br/>Port: DEFAULT_BIND_HOST:8501"]
    end
    
    subgraph "Configuration Sources"
        BasicSettings["BasicSettings<br/>DEFAULT_BIND_HOST<br/>API_SERVER<br/>WEBUI_SERVER"]
        ModelSettings["ApiModelSettings<br/>DEFAULT_LLM_MODEL<br/>DEFAULT_EMBEDDING_MODEL<br/>MODEL_PLATFORMS"]
    end
    
    Browser["Web Browser"] -->|HTTP :8501| WebUI
    Browser -->|HTTP :7861| API
    WebUI -->|Internal API Calls| API
    
    BasicSettings -.->|Configures| API
    BasicSettings -.->|Configures| WebUI
    ModelSettings -.->|Model Config| API
    
    style API fill:#f9f9f9
    style WebUI fill:#f9f9f9
```

**Startup Sequence:**
1. Loads configuration from `CHATCHAT_ROOT/*_settings.yaml`
2. Validates model platform connections
3. Initializes database connections
4. Starts API server on configured `API_SERVER` port
5. Starts WebUI server on configured `WEBUI_SERVER` port (if `-a` or `--webui-only`)
6. Auto-opens browser to WebUI (if WebUI started)

**Access URLs:**
- API Server: `http://DEFAULT_BIND_HOST:7861`
- API Documentation: `http://DEFAULT_BIND_HOST:7861/docs`
- WebUI: `http://DEFAULT_BIND_HOST:8501`

**Network Configuration:**

By default, `DEFAULT_BIND_HOST` is:
- `127.0.0.1` on Windows (localhost only)
- `0.0.0.0` on Linux/macOS (all interfaces)

To allow external access on Windows, modify `basic_settings.yaml`:
```yaml
DEFAULT_BIND_HOST: 0.0.0.0
```

**Prerequisites:**
- Model backend (Xinference/Ollama/etc) must be running
- Models specified in `model_settings.yaml` must be loaded
- Knowledge bases must be initialized if using KB features

**Sources:** [README.md:279-293](), [libs/chatchat-server/chatchat/settings.py:104-114]()

---

## Configuration Files Reference

Langchain-Chatchat uses five YAML configuration files stored in `CHATCHAT_ROOT`:

```mermaid
graph TB
    subgraph "Configuration Files"
        BasicYAML["basic_settings.yaml<br/>System paths, logging, server ports"]
        ModelYAML["model_settings.yaml<br/>LLM, embedding, model platforms"]
        KBYAML["kb_settings.yaml<br/>Vector stores, chunking, retrieval"]
        ToolYAML["tool_settings.yaml<br/>Tool enable/disable, API keys"]
        PromptYAML["prompt_settings.yaml<br/>System prompts, templates"]
    end
    
    subgraph "Settings Classes"
        BasicSettings["BasicSettings"]
        ApiModelSettings["ApiModelSettings"]
        KBSettings["KBSettings"]
        ToolSettings["ToolSettings"]
        PromptSettings["PromptSettings"]
    end
    
    subgraph "Runtime System"
        Services["Application Services"]
        Models["Model Integration"]
        KB["Knowledge Base"]
        Agents["Agent System"]
    end
    
    BasicYAML -.->|Loaded by| BasicSettings
    ModelYAML -.->|Loaded by| ApiModelSettings
    KBYAML -.->|Loaded by| KBSettings
    ToolYAML -.->|Loaded by| ToolSettings
    PromptYAML -.->|Loaded by| PromptSettings
    
    BasicSettings -->|Configures| Services
    ApiModelSettings -->|Configures| Models
    KBSettings -->|Configures| KB
    ToolSettings -->|Configures| Agents
    PromptSettings -->|Configures| Agents
```

**Auto-Reload:** Configuration files are automatically reloaded when modified. Changes take effect without server restart (except for `DEFAULT_BIND_HOST` and port changes).

**File Locations:** All files located at `$CHATCHAT_ROOT/*_settings.yaml` or current directory if `CHATCHAT_ROOT` not set.

**Sources:** [libs/chatchat-server/chatchat/settings.py:25-256, 304-465, 467-615, 618-end]()

---

### Configuration File Overview

**For complete field-by-field documentation**, see [9.3 Configuration Reference](#9.3).

#### basic_settings.yaml

**Purpose:** System-level configuration including paths, logging, and server binding.

**Key Settings:**

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `log_verbose` | bool | `false` | Enable detailed logging |
| `HTTPX_DEFAULT_TIMEOUT` | float | `300.0` | HTTP request timeout (seconds) |
| `KB_ROOT_PATH` | string | `{CHATCHAT_ROOT}/data/knowledge_base` | Knowledge base storage path |
| `DB_ROOT_PATH` | string | `{CHATCHAT_ROOT}/data/knowledge_base/info.db` | Database file path |
| `SQLALCHEMY_DATABASE_URI` | string | `sqlite:///...` | Database connection string |
| `OPEN_CROSS_DOMAIN` | bool | `false` | Enable CORS for API |
| `DEFAULT_BIND_HOST` | string | `0.0.0.0` / `127.0.0.1` | Server bind address |
| `API_SERVER` | dict | `{host, port, public_host, public_port}` | API server configuration |
| `WEBUI_SERVER` | dict | `{host, port}` | WebUI server configuration |

**Computed Paths:**
- `DATA_PATH`: `{CHATCHAT_ROOT}/data`
- `LOG_PATH`: `{CHATCHAT_ROOT}/data/logs`
- `MEDIA_PATH`: `{CHATCHAT_ROOT}/data/media`
- `BASE_TEMP_DIR`: `{CHATCHAT_ROOT}/data/temp`

**Sources:** [libs/chatchat-server/chatchat/settings.py:25-128]()

---

#### model_settings.yaml

**Purpose:** Model backend configuration including platforms, models, and generation parameters.

**Key Settings:**

| Setting | Type | Description |
|---------|------|-------------|
| `DEFAULT_LLM_MODEL` | string | Default LLM name (e.g., `"glm4-chat"`) |
| `DEFAULT_EMBEDDING_MODEL` | string | Default embedding model (e.g., `"bge-m3"`) |
| `Agent_MODEL` | string | Optional: Lock agent to specific model |
| `HISTORY_LEN` | int | Default conversation history length (default: `3`) |
| `TEMPERATURE` | float | LLM generation temperature (default: `0.7`) |
| `MAX_TOKENS` | int | Maximum tokens per generation |
| `SUPPORT_AGENT_MODELS` | list | Models with agent capabilities |
| `LLM_MODEL_CONFIG` | dict | Per-model-type generation parameters |
| `MODEL_PLATFORMS` | list[PlatformConfig] | Platform connection configurations |

**LLM_MODEL_CONFIG Structure:**
```yaml
LLM_MODEL_CONFIG:
  preprocess_model:  # Intent recognition
    model: ""
    temperature: 0.05
    max_tokens: 4096
    history_len: 10
    prompt_name: "default"
    callbacks: false
  
  llm_model:  # Standard chat
    model: ""
    temperature: 0.9
    max_tokens: 4096
    history_len: 10
    prompt_name: "default"
    callbacks: true
  
  action_model:  # Tool calling
    model: ""
    temperature: 0.01
    max_tokens: 4096
    history_len: 10
    prompt_name: "ChatGLM3"
    callbacks: true
```

**MODEL_PLATFORMS Structure:**
```yaml
MODEL_PLATFORMS:
  - platform_name: "xinference"
    platform_type: "xinference"
    api_base_url: "http://127.0.0.1:9997/v1"
    api_key: "EMPTY"
    api_proxy: ""
    api_concurrencies: 5
    auto_detect_model: true
    llm_models: []  # Auto-detected or manual list
    embed_models: []
    text2image_models: []
    image2text_models: []
    rerank_models: []
    speech2text_models: []
    text2speech_models: []
```

**Platform Types:**
- `xinference`: Xorbits Inference
- `ollama`: Ollama
- `oneapi`: One API gateway
- `fastchat`: FastChat
- `openai`: OpenAI API
- `custom openai`: Custom OpenAI-compatible endpoint

**Sources:** [libs/chatchat-server/chatchat/settings.py:258-465]()

---

#### kb_settings.yaml

**Purpose:** Knowledge base and vector store configuration.

**Key Settings:**

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `DEFAULT_KNOWLEDGE_BASE` | string | `"samples"` | Default KB name |
| `DEFAULT_VS_TYPE` | string | `"faiss"` | Vector store type |
| `CACHED_VS_NUM` | int | `1` | Number of cached vector stores |
| `CACHED_MEMO_VS_NUM` | int | `10` | Cached temporary vector stores |
| `CHUNK_SIZE` | int | `750` | Document chunk size (characters) |
| `OVERLAP_SIZE` | int | `150` | Chunk overlap size |
| `VECTOR_SEARCH_TOP_K` | int | `3` | Number of vectors to retrieve |
| `SCORE_THRESHOLD` | float | `2.0` | Similarity score threshold (0-2) |
| `DEFAULT_SEARCH_ENGINE` | string | `"duckduckgo"` | Web search engine |
| `SEARCH_ENGINE_TOP_K` | int | `3` | Web search result count |
| `ZH_TITLE_ENHANCE` | bool | `false` | Chinese title enhancement |
| `PDF_OCR_THRESHOLD` | tuple | `(0.6, 0.6)` | PDF OCR trigger threshold |
| `TEXT_SPLITTER_NAME` | string | `"ChineseRecursiveTextSplitter"` | Text splitter type |

**Supported Vector Store Types:**
- `faiss`: FAISS (local, fast)
- `milvus`: Milvus (distributed)
- `zilliz`: Zilliz Cloud
- `pg`: PostgreSQL with pgvector
- `es`: Elasticsearch
- `relyt`: Relyt
- `chromadb`: ChromaDB

**Vector Store Configuration (`kbs_config`):**
```yaml
kbs_config:
  faiss: {}
  
  milvus:
    host: "127.0.0.1"
    port: "19530"
    user: ""
    password: ""
    secure: false
  
  pg:
    connection_uri: "postgresql://postgres:postgres@127.0.0.1:5432/langchain_chatchat"
  
  es:
    scheme: "http"
    host: "127.0.0.1"
    port: "9200"
    index_name: "test_index"
    user: ""
    password: ""
```

**Sources:** [libs/chatchat-server/chatchat/settings.py:130-256]()

---

#### tool_settings.yaml

**Purpose:** Configure individual tools including enable/disable and tool-specific parameters.

**Structure:** Each tool has a configuration block with:
- `use`: Enable/disable tool
- Tool-specific parameters (API keys, endpoints, etc.)

**Available Tools:**

| Tool | Configuration Key | Description |
|------|-------------------|-------------|
| Local Knowledge Base | `search_local_knowledgebase` | Vector search in KBs |
| Internet Search | `search_internet` | Web search (Bing/DuckDuckGo/Metaphor/Searx) |
| ArXiv | `arxiv` | Scientific paper search |
| Weather | `weather_check` | Weather information (心知天气) |
| YouTube Search | `search_youtube` | YouTube search |
| Wolfram | `wolfram` | Wolfram Alpha queries |
| Calculator | `calculate` | Mathematical calculations |
| Text to Image | `text2images` | Image generation |
| Text to SQL | `text2sql` | Natural language to SQL |
| Amap | `amap` | 高德地图 services |
| Text to PromQL | `text2promql` | Prometheus query generation |
| URL Reader | `url_reader` | Read URL content via Jina AI |

**Example Tool Configuration:**
```yaml
search_internet:
  use: false
  search_engine_name: "duckduckgo"
  search_engine_config:
    bing:
      bing_search_url: "https://api.bing.microsoft.com/v7.0/search"
      bing_key: ""
    metaphor:
      metaphor_api_key: ""
      split_result: false
      chunk_size: 500
      chunk_overlap: 0
    duckduckgo: {}
    searx:
      host: "https://metasearx.com"
      engines: []
      categories: []
      language: "zh-CN"
  top_k: 5
  verbose: "Origin"
  conclude_prompt: "<指令>这是搜索到的互联网信息...</指令>"
```

**Sources:** [libs/chatchat-server/chatchat/settings.py:467-615]()

---

#### prompt_settings.yaml

**Purpose:** System prompts and templates for different agent types and scenarios.

**Structure:**
```yaml
preprocess_model:  # Intent recognition prompts
  default: "你只要回复0 和 1..."

llm_model:  # Standard LLM prompts
  default: "{{input}}"
  with_history: "The following is a friendly conversation..."

rag:  # RAG prompts
  default: "【指令】根据已知信息，简洁和专业的来回答问题..."
  empty: "请你回答我的问题..."

action_model:  # Agent/tool-calling prompts
  default:
    SYSTEM_PROMPT: "You are a helpful assistant"
  
  openai-functions:
    SYSTEM_PROMPT: "You are a helpful assistant"
    HUMAN_MESSAGE: "{input}"
  
  glm3:
    SYSTEM_PROMPT: "Answer the following questions..."
    HUMAN_MESSAGE: "Let's start! Human:{input}..."
  
  qwen:
    SYSTEM_PROMPT: "Answer the following questions as best you can..."
    HUMAN_MESSAGE: "Question: {input}..."
  
  platform-agent:
    SYSTEM_PROMPT: "You are a helpful assistant"
    HUMAN_MESSAGE: "{input}"
  
  platform-knowledge-mode:
    SYSTEM_PROMPT: "You are ChatChat, a content manager..."
    HUMAN_MESSAGE: "Current time: {datetime}..."
```

**Template Variables:**
- `{input}`: User input
- `{history}`: Conversation history
- `{context}`: Retrieved context (RAG)
- `{question}`: User question
- `{tools}`: Available tools description
- `{tool_names}`: Comma-separated tool names
- `{agent_scratchpad}`: Agent intermediate steps
- `{datetime}`: Current timestamp
- `{current_working_directory}`: Working directory

**Prompt Types:**
- **preprocess_model**: Intent recognition (determine if tools needed)
- **llm_model**: Standard LLM conversation
- **rag**: RAG-based responses (KB search, file chat)
- **action_model**: Agent prompts for tool calling

**Sources:** [libs/chatchat-server/chatchat/settings.py:618-end]()

---

## API Reference Overview

Langchain-Chatchat provides a REST API on port 7861 (configurable) that is OpenAI-compatible for chat endpoints.

**API Base URL:** `http://DEFAULT_BIND_HOST:7861`

**API Documentation:** Interactive Swagger UI available at `http://DEFAULT_BIND_HOST:7861/docs`

### Main API Categories

```mermaid
graph TB
    subgraph "API Endpoints"
        Chat["Chat API<br/>/chat/*<br/>OpenAI-compatible chat"]
        KB["Knowledge Base API<br/>/knowledge_base/*<br/>KB management"]
        Tools["Tools API<br/>/tools/*<br/>Tool execution"]
        Server["Server API<br/>/server/*<br/>System info"]
        MCP["MCP API<br/>/mcp/*<br/>MCP connections"]
    end
    
    subgraph "Request Flow"
        Client["HTTP Client<br/>OpenAI SDK compatible"]
    end
    
    subgraph "Backend Systems"
        ChatEngine["Chat Engine"]
        KBService["KB Service"]
        AgentExecutor["Agent Executor"]
        MCPClient["MCP Client"]
    end
    
    Client -->|POST /chat/completions| Chat
    Client -->|POST /knowledge_base/create_kb| KB
    Client -->|POST /tools/call| Tools
    Client -->|GET /server/configs| Server
    Client -->|POST /mcp/create| MCP
    
    Chat --> ChatEngine
    Chat --> AgentExecutor
    KB --> KBService
    Tools --> AgentExecutor
    MCP --> MCPClient
    
    style Chat fill:#f9f9f9
    style KB fill:#f9f9f9
    style Tools fill:#f9f9f9
```

**Key Features:**
- OpenAI SDK compatible for chat endpoints
- Streaming response support (SSE)
- File upload for multimodal chat
- Knowledge base CRUD operations
- Tool execution via agents
- MCP server connection management

**Authentication:** Currently no authentication required (configurable via `OPEN_CROSS_DOMAIN` in `basic_settings.yaml`)

**For complete endpoint documentation**, see [9.2 API Reference](#9.2).

**Sources:** [README.md:40-41](), [libs/chatchat-server/chatchat/settings.py:110-114]()

---

## Environment Variables

```mermaid
graph LR
    subgraph "Environment Variables"
        CHATCHAT_ROOT["CHATCHAT_ROOT<br/>Data root directory"]
    end
    
    subgraph "Derived Paths"
        Data["DATA_PATH<br/>{CHATCHAT_ROOT}/data"]
        KB["KB_ROOT_PATH<br/>{CHATCHAT_ROOT}/data/knowledge_base"]
        DB["DB_ROOT_PATH<br/>{CHATCHAT_ROOT}/data/knowledge_base/info.db"]
        Logs["LOG_PATH<br/>{CHATCHAT_ROOT}/data/logs"]
        Media["MEDIA_PATH<br/>{CHATCHAT_ROOT}/data/media"]
        Temp["BASE_TEMP_DIR<br/>{CHATCHAT_ROOT}/data/temp"]
    end
    
    subgraph "Configuration Files"
        BasicYAML["basic_settings.yaml"]
        ModelYAML["model_settings.yaml"]
        KBYAML["kb_settings.yaml"]
        ToolYAML["tool_settings.yaml"]
        PromptYAML["prompt_settings.yaml"]
    end
    
    CHATCHAT_ROOT --> Data
    CHATCHAT_ROOT --> KB
    CHATCHAT_ROOT --> DB
    CHATCHAT_ROOT --> Logs
    CHATCHAT_ROOT --> Media
    CHATCHAT_ROOT --> Temp
    
    CHATCHAT_ROOT -.->|Contains| BasicYAML
    CHATCHAT_ROOT -.->|Contains| ModelYAML
    CHATCHAT_ROOT -.->|Contains| KBYAML
    CHATCHAT_ROOT -.->|Contains| ToolYAML
    CHATCHAT_ROOT -.->|Contains| PromptYAML
```

### CHATCHAT_ROOT

**Purpose:** Root directory for all Langchain-Chatchat data and configuration files.

**Default:** Current working directory if not set.

**Usage:**
```bash
# Linux/macOS
export CHATCHAT_ROOT=/path/to/chatchat_data

# Windows
set CHATCHAT_ROOT=C:\path\to\chatchat_data
```

**Directory Structure Created:**
```
$CHATCHAT_ROOT/
├── basic_settings.yaml
├── model_settings.yaml
├── kb_settings.yaml
├── tool_settings.yaml
├── prompt_settings.yaml
└── data/
    ├── knowledge_base/
    │   ├── samples/
    │   │   ├── content/
    │   │   └── vector_store/
    │   └── info.db
    ├── logs/
    │   └── chatchat.log
    ├── media/
    │   ├── image/
    │   ├── audio/
    │   └── video/
    └── temp/
        └── openai_files/
```

**Sources:** [README.md:174-185](), [libs/chatchat-server/chatchat/settings.py:14-15]()

---

## Quick Reference Tables

### Common Configuration Paths

| Configuration File | Class | Purpose |
|-------------------|-------|---------|
| `basic_settings.yaml` | `BasicSettings` | System paths, server config, logging |
| `model_settings.yaml` | `ApiModelSettings` | Model platforms, LLM/embedding selection |
| `kb_settings.yaml` | `KBSettings` | Vector stores, chunking, retrieval params |
| `tool_settings.yaml` | `ToolSettings` | Tool enable/disable, API keys |
| `prompt_settings.yaml` | `PromptSettings` | System prompts, agent templates |

### CLI Quick Reference

| Command | Purpose | Example |
|---------|---------|---------|
| `chatchat init` | Initialize project | `chatchat init` |
| `chatchat kb -r` | Rebuild knowledge bases | `chatchat kb -r` |
| `chatchat kb -r --embed-model=MODEL` | Rebuild with specific model | `chatchat kb -r --embed-model=text-embedding-3-small` |
| `chatchat start -a` | Start all services | `chatchat start -a` |
| `chatchat start --api-only` | Start API only | `chatchat start --api-only` |
| `chatchat start --webui-only` | Start WebUI only | `chatchat start --webui-only` |

### Model Platform Types

| Platform Type | Description | Default URL |
|--------------|-------------|-------------|
| `xinference` | Xorbits Inference | `http://127.0.0.1:9997/v1` |
| `ollama` | Ollama | `http://127.0.0.1:11434/v1` |
| `oneapi` | One API Gateway | `http://127.0.0.1:3000/v1` |
| `openai` | OpenAI API | `https://api.openai.com/v1` |
| `fastchat` | FastChat | Varies |
| `custom openai` | Custom endpoint | User-defined |

### Vector Store Types

| Type | Name | Use Case |
|------|------|----------|
| `faiss` | FAISS | Local, fast, small-medium datasets |
| `milvus` | Milvus | Distributed, scalable, large datasets |
| `zilliz` | Zilliz Cloud | Managed Milvus service |
| `pg` | PostgreSQL | Using existing PostgreSQL with pgvector |
| `es` | Elasticsearch | Full-text + vector search |
| `chromadb` | ChromaDB | Simple, local vector store |

**Sources:** [libs/chatchat-server/chatchat/settings.py:25-615]()

---

## MCP (Model Context Protocol) Reference

### MCP Connection Configuration

MCP connections can be configured programmatically or via the MCP management UI.

**Connection Types:**

```mermaid
graph TB
    subgraph "MCP Transports"
        Stdio["Stdio Transport<br/>Local subprocess"]
        SSE["SSE Transport<br/>Remote HTTP"]
    end
    
    subgraph "Connection Config"
        StdioConfig["StdioConnection<br/>command, args, env"]
        SSEConfig["SSEConnection<br/>url, headers, timeout"]
    end
    
    subgraph "MCP Client"
        Client["MultiServerMCPClient"]
        Sessions["ClientSession per server"]
        Tools["MCPStructuredTool instances"]
    end
    
    Stdio --> StdioConfig
    SSE --> SSEConfig
    
    StdioConfig --> Client
    SSEConfig --> Client
    
    Client --> Sessions
    Sessions --> Tools
    
    style Client fill:#f9f9f9
```

**Stdio Connection Example:**
```python
{
    "math": {
        "command": "python",
        "args": ["/path/to/math_server.py"],
        "transport": "stdio",
        "env": {
            "PYTHONHASHSEED": "0"
        }
    }
}
```

**SSE Connection Example:**
```python
{
    "weather": {
        "url": "http://localhost:8000/sse",
        "transport": "sse",
        "headers": {"Authorization": "Bearer token"},
        "timeout": 5,
        "sse_read_timeout": 300
    }
}
```

**MCP Tool Integration:**

MCP tools are automatically loaded and wrapped as `MCPStructuredTool` instances with:
- `server_name`: Identifying the source MCP server
- `name`: Tool name
- `description`: Tool description from MCP server
- `args_schema`: Dynamically generated Pydantic model from JSON schema
- Required field validation ensuring non-empty inputs

**Agent Types Supporting MCP:**
- `platform-knowledge-mode`: Primary MCP-enabled agent with XML-based tool calling

**Sources:** [libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/client.py:66-316](), [libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/tools.py:1-148](), [libs/chatchat-server/tests/integration_tests/mcp_platform_tools/test_mcp_platform_tools.py:23-164]()

---

## Agent Types Reference

Langchain-Chatchat supports multiple agent types optimized for different LLM capabilities:

### Agent Type Selection

```mermaid
graph TB
    AgentType["Select Agent Type"]
    
    subgraph "Agent Implementations"
        GLM3["glm3<br/>GLM-3/4 specific<br/>Optimized tool calling"]
        Qwen["qwen<br/>Qwen-2/1.5 specific<br/>ReAct-style"]
        PlatformAgent["platform-agent<br/>Standard OpenAI tools<br/>Function calling"]
        PlatformKnowledge["platform-knowledge-mode<br/>XML-based output<br/>MCP tool support"]
        StructuredChat["structured-chat-agent<br/>JSON tool calling<br/>Generic approach"]
        OpenAIFunctions["openai-functions<br/>OpenAI function calling"]
        ToolCalling["tool-calling<br/>Native tool calling API"]
    end
    
    AgentType --> GLM3
    AgentType --> Qwen
    AgentType --> PlatformAgent
    AgentType --> PlatformKnowledge
    AgentType --> StructuredChat
    AgentType --> OpenAIFunctions
    AgentType --> ToolCalling
    
    style PlatformKnowledge fill:#f9f9f9
```

### Agent Type Characteristics

| Agent Type | LLM Support | Output Format | MCP Support | Use Case |
|-----------|-------------|---------------|-------------|----------|
| `glm3` | ChatGLM-3/4 | GLM-specific | No | Optimized for GLM models |
| `qwen` | Qwen-2/1.5 | ReAct-style | No | Optimized for Qwen models |
| `platform-agent` | OpenAI-compatible | Function calls | No | Standard tool calling |
| `platform-knowledge-mode` | OpenAI-compatible | XML tags | Yes | MCP integration, complex workflows |
| `structured-chat-agent` | Generic | JSON blobs | No | Fallback for generic LLMs |
| `openai-functions` | OpenAI | Function calls | No | OpenAI function calling |
| `tool-calling` | OpenAI | Tool calls | No | Native OpenAI tool API |

**Registry Function:** Agent creation is handled by `agents_registry()` in [libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py:46-226]()

**Output Parsers:**

Each agent type uses a specific output parser:
- `glm3`: `StructuredGLM3ChatOutputParser`
- `qwen`: `QwenChatAgentOutputParserCustom`
- `platform-agent`: `parse_ai_message_to_platform_tool_action`
- `platform-knowledge-mode`: `PlatformKnowledgeOutputParserCustom`

**Sources:** [libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py:46-226](), [libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_tools.py:60-108](), [libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_knowledge_output_parsers.py:47-121]()

---

## Configuration Reload Behavior

### Hot-Reload Settings

Most configuration changes take effect immediately without server restart:

| Setting File | Hot-Reload | Restart Required For |
|--------------|-----------|---------------------|
| `basic_settings.yaml` | Partial | `DEFAULT_BIND_HOST`, port changes |
| `model_settings.yaml` | Yes | None |
| `kb_settings.yaml` | Yes | Vector store connection changes |
| `tool_settings.yaml` | Yes | None |
| `prompt_settings.yaml` | Yes | None |

**Reload Mechanism:**

Configuration classes inherit from `BaseFileSettings` which uses `@cached` decorator with file modification time checking:

```python
@cached(max_size=1, algorithm=CachingAlgorithmFlag.LRU, 
        thread_safe=True, custom_key_maker=_lazy_load_key)
def _cached_settings(settings: _T) -> _T:
    if settings.auto_reload:
        settings.__init__()
    return settings
```

The cache key includes file modification timestamp, so changes are automatically detected on next access.

**Sources:** [libs/chatchat-server/chatchat/pydantic_settings_file.py:229-256]()

---

## Error Codes and Troubleshooting

### Common Configuration Errors

| Error | Cause | Solution |
|-------|-------|----------|
| `Connection timeout` | Model backend not responding | Increase `HTTPX_DEFAULT_TIMEOUT` in `basic_settings.yaml` |
| `Model not found` | Model not loaded in platform | Verify model is loaded in Xinference/Ollama, check `MODEL_PLATFORMS` |
| `Knowledge base path error` | `KB_ROOT_PATH` doesn't exist | Check path in `basic_settings.yaml`, ensure directory exists |
| `SQLAlchemy connection error` | Database URI invalid | Verify `SQLALCHEMY_DATABASE_URI` format |
| `Windows hang on init` | `python-magic-bin` conflict | Run `pip uninstall python-magic-bin` then reinstall |

### Validation

Configuration files are validated on load. Invalid YAML or missing required fields will raise errors with descriptive messages.

**Sources:** [README.md:260-277](), [libs/chatchat-server/chatchat/settings.py:25-615]()

---

**For detailed API endpoint documentation**, proceed to [9.2 API Reference](#9.2).

**For complete configuration field reference**, proceed to [9.3 Configuration Reference](#9.3).

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-build.yaml](.github/workflows/docker-build.yaml)
- [docker/.dockerignore](docker/.dockerignore)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/data.tar.gz](docker/data.tar.gz)
- [docker/docker-compose.yaml](docker/docker-compose.yaml)
- [docs/install/README_docker.md](docs/install/README_docker.md)
- [libs/chatchat-server/README.md](libs/chatchat-server/README.md)
- [libs/chatchat-server/README_en.md](libs/chatchat-server/README_en.md)
- [libs/chatchat-server/chatchat/cli.py](libs/chatchat-server/chatchat/cli.py)
- [libs/chatchat-server/chatchat/server/api_server/server_routes.py](libs/chatchat-server/chatchat/server/api_server/server_routes.py)
- [libs/chatchat-server/chatchat/server/chat/completion.py](libs/chatchat-server/chatchat/server/chat/completion.py)
- [libs/chatchat-server/chatchat/server/chat/file_chat.py](libs/chatchat-server/chatchat/server/chat/file_chat.py)
- [libs/chatchat-server/chatchat/startup.py](libs/chatchat-server/chatchat/startup.py)
- [libs/chatchat-server/tests/api/test_server_state_api.py](libs/chatchat-server/tests/api/test_server_state_api.py)

</details>



This page documents all command-line interface (CLI) commands provided by Langchain-Chatchat for project initialization, service management, and knowledge base operations. For information about programmatic API usage, see [API Reference](#5). For configuration file details, see [Configuration Reference](#6).

## Overview

Langchain-Chatchat provides three primary CLI commands accessible via the `chatchat` executable:

- **`chatchat init`** - Initialize project directories, configuration files, and optionally create knowledge bases
- **`chatchat start`** - Start API server and WebUI services
- **`chatchat kb`** - Manage knowledge base vector stores and database entries

All commands use Click framework for argument parsing and support `--help` flags to display usage information.

## Command Structure

```mermaid
graph TD
    chatchat["chatchat<br/>(main entry point)"]
    
    init["init<br/>Project initialization"]
    start["start<br/>Service startup"]
    kb["kb<br/>Knowledge base operations"]
    
    init_opts["Options:<br/>-x: xinference endpoint<br/>-l: LLM model<br/>-e: embed model<br/>-r: recreate KB<br/>-k: KB names"]
    
    start_opts["Options:<br/>-a: start all<br/>--api-only<br/>--webui-only"]
    
    kb_opts["Options:<br/>-r: recreate vector store<br/>-u: update in DB<br/>-i: increment<br/>--prune-db<br/>--prune-folder<br/>-n: KB names<br/>-e: embed model"]
    
    chatchat --> init
    chatchat --> start
    chatchat --> kb
    
    init --> init_opts
    start --> start_opts
    kb --> kb_opts
```

**Sources:** [libs/chatchat-server/chatchat/cli.py:1-85](), [libs/chatchat-server/chatchat/init_database.py:64-165]()

---

## chatchat init

Initialize the Langchain-Chatchat project by creating necessary directories, configuration files, and optionally initializing knowledge bases.

### Command Signature

```bash
chatchat init [OPTIONS]
```

### Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `-x, --xinference-endpoint` | TEXT | `http://127.0.0.1:9997/v1` | Xinference API service endpoint URL |
| `-l, --llm-model` | TEXT | `glm4-chat` | Default LLM model name |
| `-e, --embed-model` | TEXT | `bge-large-zh-v1.5` | Default embedding model name |
| `-r, --recreate-kb` | FLAG | `False` | Recreate knowledge base during initialization |
| `-k, --kb-names` | TEXT | `samples` | Comma-separated list of knowledge base names to initialize |

### Behavior

The `init` command performs the following operations sequentially:

1. **Directory Creation** - Calls `Settings.basic_settings.make_dirs()` to create:
   - `DATA_PATH` - Root data directory
   - `KB_ROOT_PATH` - Knowledge base storage
   - `LOG_PATH` - Application logs
   - `MEDIA_PATH` - Media files
   - `BASE_TEMP_DIR` - Temporary files

2. **Sample Knowledge Base** - Copies sample knowledge base from package:
   ```
   {PACKAGE_ROOT}/data/knowledge_base/samples → {KB_ROOT_PATH}/samples
   ```

3. **Database Initialization** - Calls `create_tables()` to initialize SQLite database schema

4. **Configuration Files** - Generates YAML configuration files:
   - `basic_settings.yaml` - Paths, logging, timeout
   - `model_settings.yaml` - Model platforms, LLM/embedding models
   - `kb_settings.yaml` - Vector store, chunking parameters
   - `prompt_settings.yaml` - Model-specific prompts
   - `tool_settings.yaml` - Agent tool configurations

5. **Knowledge Base Vectorization** (if `-r` specified) - Calls `folder2db()` to process documents

### Configuration Flow

```mermaid
sequenceDiagram
    participant CLI as chatchat init
    participant Settings as Settings System
    participant FS as File System
    participant DB as SQLite Database
    participant VS as Vector Store
    
    CLI->>Settings: Set auto_reload=False
    CLI->>Settings: basic_settings.make_dirs()
    Settings->>FS: Create directories
    
    CLI->>FS: Copy samples KB
    CLI->>DB: create_tables()
    DB->>DB: Create schema
    
    alt Model configuration provided
        CLI->>Settings: Update MODEL_PLATFORMS
        CLI->>Settings: Update DEFAULT_LLM_MODEL
        CLI->>Settings: Update DEFAULT_EMBEDDING_MODEL
    end
    
    CLI->>Settings: createl_all_templates()
    Settings->>FS: Write YAML configs
    
    CLI->>Settings: Set auto_reload=True
    
    opt recreate_kb flag set
        CLI->>VS: folder2db(kb_names, mode="recreate_vs")
        VS->>FS: Read documents
        VS->>VS: Generate embeddings
        VS->>VS: Build FAISS index
    end
```

**Sources:** [libs/chatchat-server/chatchat/cli.py:21-77](), [libs/chatchat-server/chatchat/settings/basic.py](), [libs/chatchat-server/chatchat/server/db/base.py:38-39]()

### Usage Examples

**Basic initialization:**
```bash
chatchat init
```

**Initialize with custom Xinference endpoint:**
```bash
chatchat init -x http://192.168.1.100:9997/v1
```

**Initialize with specific models and create knowledge base:**
```bash
chatchat init \
  -l qwen2-instruct \
  -e bge-large-zh-v1.5 \
  -r \
  -k samples,custom_kb
```

### Environment Variables

The `init` command respects the `CHATCHAT_ROOT` environment variable to determine the base directory for all data and configuration:

```bash
# Linux/macOS
export CHATCHAT_ROOT=/path/to/chatchat_data
chatchat init

# Windows
set CHATCHAT_ROOT=C:\path\to\chatchat_data
chatchat init
```

If not set, the current working directory is used.

**Sources:** [README.md:174-191](), [libs/chatchat-server/chatchat/cli.py:37-77]()

---

## chatchat start

Start the Langchain-Chatchat services including the FastAPI backend server and Streamlit WebUI.

### Command Signature

```bash
chatchat start [OPTIONS]
```

### Options

| Option | Short | Description |
|--------|-------|-------------|
| `-a, --all` | | Start both API server and WebUI |
| `--api-only` | | Start only the FastAPI server (port 7861) |
| `--webui-only` | | Start only the Streamlit WebUI (port 8501) |

### Service Architecture

```mermaid
graph TB
    subgraph "chatchat start -a"
        StartCmd["startup_main()"]
    end
    
    subgraph "FastAPI Server<br/>Port 7861"
        APIServer["api_server.py"]
        ChatRoutes["/chat/*"]
        KBRoutes["/knowledge_base/*"]
        ServerRoutes["/server/*"]
    end
    
    subgraph "Streamlit WebUI<br/>Port 8501"
        WebUI["webui.py"]
        KBPage["knowledge_base.py"]
        ChatPage["dialogue.py"]
    end
    
    subgraph "Configuration"
        Settings["Settings.basic_settings"]
        BindHost["DEFAULT_BIND_HOST<br/>default: 127.0.0.1"]
        APIPorts["API_SERVER_PORT: 7861<br/>WEBUI_SERVER_PORT: 8501"]
    end
    
    StartCmd -->|launches| APIServer
    StartCmd -->|launches| WebUI
    
    APIServer --> ChatRoutes
    APIServer --> KBRoutes
    APIServer --> ServerRoutes
    
    WebUI --> KBPage
    WebUI --> ChatPage
    
    Settings --> BindHost
    Settings --> APIPorts
```

**Sources:** [libs/chatchat-server/chatchat/cli.py:79-80](), [libs/chatchat-server/chatchat/startup.py](), [README.md:279-293]()

### Usage Examples

**Start all services:**
```bash
chatchat start -a
```

**Start only API server for programmatic access:**
```bash
chatchat start --api-only
```

**Start only WebUI (requires API server running separately):**
```bash
chatchat start --webui-only
```

### Network Configuration

By default, services bind to `127.0.0.1` (localhost only). To allow external access, modify the `DEFAULT_BIND_HOST` setting in `basic_settings.yaml`:

```yaml
# Allow access from any IP address
DEFAULT_BIND_HOST: 0.0.0.0
```

Alternatively, configure via environment variables before starting services.

**Sources:** [README.md:290-293](), [README_en.md:439-492]()

### Service URLs

Once started, services are available at:

- **API Server:** `http://127.0.0.1:7861` (or configured host/port)
  - API Documentation: `http://127.0.0.1:7861/docs`
  - OpenAPI Schema: `http://127.0.0.1:7861/openapi.json`

- **WebUI:** `http://127.0.0.1:8501` (or configured host/port)

---

## chatchat kb

Manage knowledge base operations including vector store creation, updating, and synchronization between the file system and database.

### Command Signature

```bash
chatchat kb [OPTIONS]
```

### Options

| Option | Short | Type | Default | Description |
|--------|-------|------|---------|-------------|
| `--recreate-vs` | `-r` | FLAG | False | Recreate vector store from scratch using local files |
| `--create-tables` | | FLAG | False | Create empty database tables if not exist |
| `--clear-tables` | | FLAG | False | Drop and recreate all database tables |
| `--update-in-db` | `-u` | FLAG | False | Update vectors for files that exist in database |
| `--increment` | `-i` | FLAG | False | Add new files from folder that don't exist in database |
| `--prune-db` | | FLAG | False | Delete database entries for files not in local folder |
| `--prune-folder` | | FLAG | False | Delete local files that don't exist in database |
| `--kb-name` | `-n` | TEXT | All KBs | Specify knowledge base names (can be used multiple times) |
| `--embed-model` | `-e` | TEXT | Default embed model | Embedding model to use for vectorization |
| `--import-db` | | PATH | None | Import tables from specified SQLite database |

### Knowledge Base Operation Modes

```mermaid
graph LR
    subgraph "Local File System"
        Folder["KB Content Folder<br/>{KB_ROOT_PATH}/{kb_name}/content/"]
        Files["*.pdf, *.docx, *.txt, *.md"]
    end
    
    subgraph "Database"
        FileTable["knowledge_file table"]
        FileRecords["file_name, docs_count,<br/>custom_docs, etc."]
    end
    
    subgraph "Vector Store"
        FAISS["FAISS Index<br/>{KB_ROOT_PATH}/{kb_name}/vector_store/"]
        Embeddings["Document embeddings"]
    end
    
    subgraph "Operations"
        RecreateVS["-r<br/>recreate-vs"]
        UpdateInDB["-u<br/>update-in-db"]
        Increment["-i<br/>increment"]
        PruneDB["--prune-db"]
        PruneFolder["--prune-folder"]
    end
    
    Files -.-> Folder
    FileRecords -.-> FileTable
    Embeddings -.-> FAISS
    
    RecreateVS -->|"Clear VS + Process all files"| FAISS
    UpdateInDB -->|"Re-process files in DB"| FAISS
    Increment -->|"Process new files only"| FAISS
    PruneDB -->|"Delete entries"| FileTable
    PruneFolder -->|"Delete files"| Folder
    
    Folder <-->|sync| FileTable
    FileTable <-->|vectors| FAISS
```

**Sources:** [libs/chatchat-server/chatchat/init_database.py:64-165](), [libs/chatchat-server/chatchat/server/knowledge_base/migrate.py:103-205]()

### Operation Modes Explained

#### 1. Recreate Vector Store (`-r`)

**Purpose:** Rebuild entire vector store from local files, clearing existing vectors.

**Use case:** Initial knowledge base setup, or after changing embedding models or chunking parameters.

**Process:**
1. Clear existing vector store via `kb.clear_vs()`
2. Create new vector store via `kb.create_kb()`
3. Scan all files in `{KB_ROOT_PATH}/{kb_name}/content/`
4. For each file:
   - Load document with appropriate loader
   - Split text into chunks
   - Generate embeddings
   - Add to vector store
5. Update database with file metadata

**Implementation:** [libs/chatchat-server/chatchat/server/knowledge_base/migrate.py:103-205]()

#### 2. Update in Database (`-u`)

**Purpose:** Re-vectorize files that already exist in the database.

**Use case:** Update vectors after modifying chunking parameters without re-processing all files.

**Process:**
1. Query database for existing file list via `kb.list_files()`
2. For each file in database:
   - Re-load and re-chunk document
   - Generate new embeddings
   - Update vector store

#### 3. Increment (`-i`)

**Purpose:** Add only new files from the local folder that don't exist in the database.

**Use case:** Regularly sync new documents after initial knowledge base creation.

**Process:**
1. Get files from folder via `list_files_from_folder()`
2. Get files from database via `kb.list_files()`
3. Calculate difference: `folder_files - db_files`
4. Process only the new files

#### 4. Prune Database (`--prune-db`)

**Purpose:** Remove database entries for files that have been manually deleted from the local folder.

**Use case:** Clean up database after deleting files through file browser.

**Process:**
```python
files_in_db = kb.list_files()
files_in_folder = list_files_from_folder(kb_name)
files_to_delete = set(files_in_db) - set(files_in_folder)
# Delete from both database and vector store
```

#### 5. Prune Folder (`--prune-folder`)

**Purpose:** Delete local files that don't have corresponding database entries.

**Use case:** Free disk space by removing orphaned files.

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/migrate.py:207-239]()

### Document Processing Pipeline

```mermaid
sequenceDiagram
    participant CLI as chatchat kb -r
    participant Migrate as migrate.folder2db()
    participant KBService as KBService
    participant Loader as Document Loaders
    participant Splitter as Text Splitters
    participant Embeddings as Embedding Model
    participant VS as Vector Store
    participant DB as SQLite Database
    
    CLI->>Migrate: folder2db(kb_names, mode="recreate_vs")
    
    loop For each knowledge base
        Migrate->>KBService: get_service(kb_name, vs_type, embed_model)
        Migrate->>KBService: clear_vs()
        Migrate->>KBService: create_kb()
        
        loop For each document file
            Migrate->>Loader: Load document
            Loader-->>Migrate: Raw Document
            
            Migrate->>Splitter: Split into chunks
            Note over Splitter: chunk_size=250<br/>chunk_overlap=50<br/>zh_title_enhance=True
            Splitter-->>Migrate: List[Document]
            
            Migrate->>Embeddings: Generate embeddings
            Embeddings-->>Migrate: Vectors
            
            Migrate->>VS: add_documents(docs)
            Migrate->>DB: add_file_to_db(kb_file, doc_infos)
        end
        
        Migrate->>VS: save_vector_store()
    end
```

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/migrate.py:103-178](), [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/base.py:117-154]()

### Usage Examples

**Initialize default knowledge base:**
```bash
chatchat kb -r
```

**Recreate specific knowledge base with custom embedding model:**
```bash
chatchat kb -r -n samples -e text-embedding-3-small
```

**Add newly uploaded files incrementally:**
```bash
chatchat kb -i -n my_kb
```

**Update existing knowledge base with new chunking parameters:**
```bash
# First modify kb_settings.yaml to adjust CHUNK_SIZE, OVERLAP_SIZE
# Then update vectors
chatchat kb -u -n my_kb
```

**Clean up database after manually deleting files:**
```bash
chatchat kb --prune-db -n my_kb
```

**Specify multiple knowledge bases:**
```bash
chatchat kb -r -n samples -n technical_docs -n legal_kb
```

**Import knowledge base from backup database:**
```bash
chatchat kb --import-db /path/to/backup.db
```

### Multi-Knowledge Base Processing

When no `-n` option is specified, the command processes all knowledge bases found in `KB_ROOT_PATH`:

```python
kb_names = kb_names or list_kbs_from_folder()
for kb_name in kb_names:
    # Process each knowledge base
    ...
```

This allows batch operations across all knowledge bases with a single command.

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/migrate.py:142-204]()

### Output Format

The `kb` command provides detailed progress information:

```
----------------------------------------------------------------------------------------------------
知识库名称      ：samples
知识库类型      ：faiss
向量模型：      ：bge-large-zh-v1.5
知识库路径      ：/path/to/chatchat/data/knowledge_base/samples
文件总数量      ：47
入库文件数      ：42
知识条目数      ：740
用时            ：0:02:29.701002
----------------------------------------------------------------------------------------------------

总计用时        ：0:02:33.414425
```

**Sources:** [README.md:241-257](), [libs/chatchat-server/chatchat/server/knowledge_base/migrate.py:186-204]()

---

## Common Workflows

### Initial Setup Workflow

```bash
# 1. Set data directory (optional)
export CHATCHAT_ROOT=/opt/chatchat_data

# 2. Initialize project
chatchat init -l qwen2-instruct -e bge-large-zh-v1.5

# 3. Initialize knowledge base
chatchat kb -r

# 4. Start services
chatchat start -a
```

### Adding New Documents

```bash
# 1. Copy documents to knowledge base content folder
cp /path/to/new_docs/* $CHATCHAT_ROOT/data/knowledge_base/samples/content/

# 2. Incrementally add to vector store
chatchat kb -i -n samples
```

### Changing Embedding Models

```bash
# 1. Update model_settings.yaml with new embedding model
# 2. Recreate vector store with new embeddings
chatchat kb -r -e new-embedding-model -n samples
```

### Database Maintenance

```bash
# Clean up orphaned database entries
chatchat kb --prune-db

# Clean up orphaned files
chatchat kb --prune-folder

# Import from backup
chatchat kb --import-db /backup/info.db
```

---

## Troubleshooting

### Common Issues

**Issue: `chatchat: command not found`**

Solution: Ensure Langchain-Chatchat is installed in the active Python environment:
```bash
pip install langchain-chatchat -U
```

**Issue: Knowledge base initialization hangs on Windows**

Root cause: `python-magic-bin` package conflict

Solution:
```bash
pip uninstall python-magic-bin
pip install 'python-magic-bin=={version}'
```

**Sources:** [README.md:263-277]()

**Issue: Permission denied when accessing API externally**

Root cause: `DEFAULT_BIND_HOST` set to `127.0.0.1`

Solution: Edit `basic_settings.yaml`:
```yaml
DEFAULT_BIND_HOST: 0.0.0.0
```

**Sources:** [README.md:290-293]()

### Logging

All CLI commands log to `{CHATCHAT_ROOT}/data/logs/`. Check logs for detailed error information:

```bash
tail -f $CHATCHAT_ROOT/data/logs/chatchat.log
```

---

## CLI Implementation Details

### Entry Point Mapping

The `chatchat` CLI is registered as a console script in the package setup:

```python
# Entry point in setup.py or pyproject.toml
[project.scripts]
chatchat = "chatchat.cli:main"
```

### Command Registration

Commands are registered using Click's group and command decorators:

```python
@click.group(help="chatchat 命令行工具")
def main():
    ...

@main.command("init", help="项目初始化")
@click.option("-x", "--xinference-endpoint", ...)
def init(...):
    ...

# Commands can also be added dynamically
main.add_command(startup_main, "start")
main.add_command(kb_main, "kb")
```

**Sources:** [libs/chatchat-server/chatchat/cli.py:16-81]()

### Process Management

The `kb` command runs in a separate daemon process to handle keyboard interrupts gracefully:

```python
p = mp.Process(target=worker, args=(kwds,), daemon=True)
p.start()
while p.is_alive():
    try:
        time.sleep(0.1)
    except KeyboardInterrupt:
        logger.warning("Caught KeyboardInterrupt! Setting stop event...")
        p.terminate()
        sys.exit()
```

This allows users to safely cancel long-running operations like knowledge base recreation without corrupting data.

**Sources:** [libs/chatchat-server/chatchat/init_database.py:150-160]()

---

## Related Documentation

- [Installation and Deployment](#3) - Detailed setup instructions
- [Knowledge Base Management](#4.1) - Programmatic KB operations
- [Configuration Reference](#6) - Configuration file documentation
- [API Reference](#5) - REST API equivalents of CLI operations

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/install/README_text2sql.md](docs/install/README_text2sql.md)
- [libs/chatchat-server/chatchat/server/agent/tools_factory/search_local_knowledgebase.py](libs/chatchat-server/chatchat/server/agent/tools_factory/search_local_knowledgebase.py)
- [libs/chatchat-server/chatchat/server/agent/tools_factory/text2image.py](libs/chatchat-server/chatchat/server/agent/tools_factory/text2image.py)
- [libs/chatchat-server/chatchat/server/agent/tools_factory/text2sql.py](libs/chatchat-server/chatchat/server/agent/tools_factory/text2sql.py)
- [libs/chatchat-server/chatchat/server/api_server/api_schemas.py](libs/chatchat-server/chatchat/server/api_server/api_schemas.py)
- [libs/chatchat-server/chatchat/server/api_server/chat_routes.py](libs/chatchat-server/chatchat/server/api_server/chat_routes.py)
- [libs/chatchat-server/chatchat/server/api_server/mcp_routes.py](libs/chatchat-server/chatchat/server/api_server/mcp_routes.py)
- [libs/chatchat-server/chatchat/server/api_server/server_app.py](libs/chatchat-server/chatchat/server/api_server/server_app.py)
- [libs/chatchat-server/chatchat/server/chat/chat.py](libs/chatchat-server/chatchat/server/chat/chat.py)
- [libs/chatchat-server/chatchat/server/db/models/mcp_connection_model.py](libs/chatchat-server/chatchat/server/db/models/mcp_connection_model.py)
- [libs/chatchat-server/chatchat/server/db/repository/mcp_connection_repository.py](libs/chatchat-server/chatchat/server/db/repository/mcp_connection_repository.py)
- [libs/chatchat-server/chatchat/server/knowledge_base/migrate.py](libs/chatchat-server/chatchat/server/knowledge_base/migrate.py)
- [libs/chatchat-server/chatchat/server/utils.py](libs/chatchat-server/chatchat/server/utils.py)
- [libs/chatchat-server/chatchat/webui.py](libs/chatchat-server/chatchat/webui.py)
- [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py](libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py)
- [libs/chatchat-server/chatchat/webui_pages/mcp/__init__.py](libs/chatchat-server/chatchat/webui_pages/mcp/__init__.py)
- [libs/chatchat-server/chatchat/webui_pages/mcp/dialogue.py](libs/chatchat-server/chatchat/webui_pages/mcp/dialogue.py)
- [libs/chatchat-server/chatchat/webui_pages/utils.py](libs/chatchat-server/chatchat/webui_pages/utils.py)
- [libs/chatchat-server/langchain_chatchat/agent_toolkits/all_tools/tool.py](libs/chatchat-server/langchain_chatchat/agent_toolkits/all_tools/tool.py)

</details>



This document provides comprehensive reference documentation for the Langchain-Chatchat REST API. The API is built on FastAPI and provides endpoints for chat interactions, knowledge base management, and server configuration. The API follows OpenAI-compatible standards where applicable, enabling seamless integration with OpenAI SDKs and clients.

For information about CLI commands and initialization, see [CLI Reference](#4.4). For details on configuration files and settings, see [Configuration Reference](#6).

**Sources:** [libs/chatchat-server/chatchat/server/api_server/chat_routes.py](), [libs/chatchat-server/chatchat/server/api_server/server_routes.py]()

---

## API Architecture Overview

```mermaid
graph TB
    subgraph "API Server (FastAPI:7861)"
        APIApp[FastAPI Application]
        
        subgraph "Chat Routes (/chat)"
            ChatCompletions["/chat/completions<br/>POST<br/>OpenAI-compatible unified chat"]
            KBChat["/kb_chat<br/>POST<br/>Knowledge base chat"]
            FileChat["/file_chat<br/>POST<br/>File-based chat"]
            Feedback["/feedback<br/>POST<br/>Chat feedback"]
        end
        
        subgraph "Knowledge Base Routes (/kb)"
            ListKBs["/list_knowledge_bases<br/>GET<br/>List all KBs"]
            CreateKB["/create_knowledge_base<br/>POST<br/>Create KB"]
            DeleteKB["/delete_knowledge_base<br/>DELETE<br/>Delete KB"]
            UploadDocs["/upload_docs<br/>POST<br/>Upload documents"]
            SearchDocs["/search_docs<br/>POST<br/>Search in KB"]
        end
        
        subgraph "Server Routes (/server)"
            Configs["/configs<br/>POST<br/>Get server config"]
            PromptTemplate["/get_prompt_template<br/>POST<br/>Get prompt template"]
        end
        
        subgraph "OpenAI-Compatible Routes (/v1)"
            V1ChatCompletions["/v1/chat/completions<br/>POST<br/>OpenAI chat API"]
            V1Files["/v1/files<br/>POST<br/>Upload files"]
            V1FilesContent["/v1/files/{file_id}/content<br/>GET<br/>Get file content"]
        end
    end
    
    Client[API Client<br/>OpenAI SDK/HTTP Client]
    
    Client -->|HTTP Request| APIApp
    APIApp --> ChatCompletions
    APIApp --> KBChat
    APIApp --> FileChat
    APIApp --> Feedback
    APIApp --> ListKBs
    APIApp --> CreateKB
    APIApp --> DeleteKB
    APIApp --> UploadDocs
    APIApp --> SearchDocs
    APIApp --> Configs
    APIApp --> PromptTemplate
    APIApp --> V1ChatCompletions
    APIApp --> V1Files
    APIApp --> V1FilesContent
    
    ChatCompletions -.delegates to.-> chat_function[chat.chat]
    ChatCompletions -.or delegates to.-> tool_call[Tool invocation]
    ChatCompletions -.or delegates to.-> openai_request[Direct LLM call]
    
    KBChat -.uses.-> kb_chat_function[kb_chat.kb_chat]
    FileChat -.uses.-> file_chat_function[file_chat.file_chat]
```

**Sources:** [libs/chatchat-server/chatchat/server/api_server/chat_routes.py:28-211](), [libs/chatchat-server/chatchat/server/api_server/server_routes.py:9-31]()

---

## Base Configuration

### API Server Address

The API server runs on the address configured in `basic_settings.yaml`:

```yaml
API_SERVER:
  host: "0.0.0.0"          # Bind address
  port: 7861               # Default port
  public_host: "127.0.0.1" # Public access URL
  public_port: 7861        # Public access port
```

Default base URL: `http://127.0.0.1:7861`

**Sources:** [libs/chatchat-server/chatchat/settings.py:110-111](), [libs/chatchat-server/chatchat/server/utils.py:620-636]()

### Authentication

Currently, the API does not implement authentication. API keys in OpenAI-compatible endpoints can be set to `"EMPTY"` or any placeholder value.

For production deployments, consider implementing reverse proxy authentication or API gateway solutions.

**Sources:** [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:92-93]()

### CORS Configuration

Cross-Origin Resource Sharing can be enabled via configuration:

```yaml
OPEN_CROSS_DOMAIN: false  # Set to true to enable CORS
```

**Sources:** [libs/chatchat-server/chatchat/settings.py:101-102]()

---

## Standard Response Models

All API endpoints return responses using standard Pydantic models:

### BaseResponse

```python
class BaseResponse(BaseModel):
    code: int = 200           # HTTP status code
    msg: str = "success"      # Status message
    data: Any = None          # Response data
```

**Example:**
```json
{
  "code": 200,
  "msg": "success",
  "data": {"id": "temp_kb_123"}
}
```

### ListResponse

```python
class ListResponse(BaseResponse):
    data: List[Any]  # List of data items
```

**Example:**
```json
{
  "code": 200,
  "msg": "success",
  "data": ["kb1", "kb2", "kb3"]
}
```

**Sources:** [libs/chatchat-server/chatchat/server/utils.py:406-430]()

---

## OpenAI-Compatible Chat API

The primary chat interface is OpenAI-compatible, allowing seamless integration with OpenAI SDKs.

### POST /chat/completions

Unified chat endpoint that handles Agent mode, RAG mode, and direct LLM chat based on parameters.

#### Request Schema

```typescript
interface ChatCompletionRequest {
  model: string;                    // LLM model name
  messages: Array<ChatMessage>;     // Conversation messages
  stream?: boolean;                 // Enable streaming (default: true)
  tools?: Array<Tool | string>;     // Tool definitions or names
  tool_choice?: Tool | string;      // Specific tool to use
  max_tokens?: number;              // Maximum tokens to generate
  temperature?: number;             // Sampling temperature (0-1)
  extra_body?: {                    // Additional parameters
    conversation_id?: string;       // Conversation ID for history
    message_id?: string;            // Message ID for database
    chat_model_config?: object;     // Model configuration
    tool_config?: object;           // Tool configuration
    tool_input?: object;            // Direct tool input
    metadata?: object;              // Additional metadata
    upload_image?: object;          // Uploaded image data
  }
}

interface ChatMessage {
  role: "user" | "assistant" | "system";
  content: string | Array<ContentPart>;
}

interface ContentPart {
  type: "text" | "image_url";
  text?: string;
  image_url?: { url: string };
}
```

#### Response Schema (Streaming)

Server-Sent Events format:

```typescript
interface ChatCompletionChunk {
  id: string;                       // Unique chunk ID
  object: "chat.completion.chunk";
  created: number;                  // Unix timestamp
  model: string;                    // Model name
  choices: Array<{
    index: number;
    delta: {
      role?: "assistant";
      content?: string;             // Text content
      tool_calls?: Array<ToolCall>; // Tool calls
    };
    finish_reason?: string;
  }>;
  status?: AgentStatus;             // Agent execution status
  message_type?: number;            // Message type (TEXT/IMAGE/etc)
  message_id?: string;              // Database message ID
  is_ref?: boolean;                 // Is reference material
  tool_output?: any;                // Tool execution output
}

interface ToolCall {
  index: number;
  id: string;
  type: "function";
  function: {
    name: string;
    arguments: string;              // JSON string
  };
  tool_output?: any;
  is_error?: boolean;
}
```

#### Response Schema (Non-Streaming)

```typescript
interface ChatCompletionResponse {
  id: string;
  object: "chat.completion";
  created: number;
  model: string;
  choices: Array<{
    index: number;
    message: {
      role: "assistant";
      content: string;
      tool_calls?: Array<ToolCall>;
    };
    finish_reason: "stop" | "length" | "tool_calls";
  }>;
  usage?: {
    prompt_tokens: number;
    completion_tokens: number;
    total_tokens: number;
  };
}
```

**Sources:** [libs/chatchat-server/chatchat/server/api_server/chat_routes.py:45-211](), [libs/chatchat-server/chatchat/server/api_server/api_schemas.py]()

---

## Chat Mode Routing

```mermaid
graph TD
    Request["POST /chat/completions<br/>Request Body"]
    
    CheckToolChoice{"tool_choice<br/>specified?"}
    CheckToolInput{"tool_input in<br/>extra_body?"}
    CheckTools{"tools<br/>specified?"}
    
    DirectToolCall["Direct Tool Call Mode<br/>Execute tool_choice(tool_input)"]
    AgentToolCall["Agent Tool Call Mode<br/>LLM selects tool via agent"]
    AgentChat["Agent Chat Mode<br/>Multi-tool reasoning loop"]
    LLMChat["Direct LLM Chat<br/>Simple conversation"]
    
    ToolResult["Format tool result<br/>as context"]
    RAGPrompt["Build RAG prompt<br/>with context"]
    LLMResponse["Generate LLM response"]
    
    StreamResponse["Stream response<br/>Server-Sent Events"]
    DirectResponse["Return tool output<br/>if return_direct=true"]
    
    Request --> CheckToolChoice
    CheckToolChoice -->|Yes| CheckToolInput
    CheckToolChoice -->|No| CheckTools
    
    CheckToolInput -->|Yes| DirectToolCall
    CheckToolInput -->|No| AgentToolCall
    
    CheckTools -->|Yes| AgentChat
    CheckTools -->|No| LLMChat
    
    DirectToolCall --> ToolResult
    ToolResult --> RAGPrompt
    RAGPrompt --> LLMResponse
    LLMResponse --> StreamResponse
    
    DirectToolCall -.return_direct=true.-> DirectResponse
    
    AgentToolCall --> AgentChat
    AgentChat --> StreamResponse
    LLMChat --> StreamResponse
```

**Sources:** [libs/chatchat-server/chatchat/server/api_server/chat_routes.py:74-210]()

---

## Usage Examples

### Example 1: Simple LLM Chat

```python
import openai

client = openai.Client(
    base_url="http://127.0.0.1:7861/chat",
    api_key="EMPTY"
)

response = client.chat.completions.create(
    model="glm4-chat",
    messages=[
        {"role": "user", "content": "What is Langchain-Chatchat?"}
    ],
    stream=True
)

for chunk in response:
    if chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="")
```

### Example 2: Agent Chat with Tools

```python
response = client.chat.completions.create(
    model="glm4-chat",
    messages=[
        {"role": "user", "content": "Search for Python tutorials online"}
    ],
    tools=["search_internet"],  # Tool name or full definition
    stream=True,
    extra_body={
        "conversation_id": "conv_123",
        "tool_config": {
            "search_internet": {
                "search_engine_name": "duckduckgo",
                "top_k": 5
            }
        }
    }
)

for chunk in response:
    data = chunk.model_dump()
    if data.get("status") == "tool_start":
        tool_calls = data["choices"][0]["delta"].get("tool_calls", [])
        for tc in tool_calls:
            print(f"Tool: {tc['function']['name']}")
            print(f"Args: {tc['function']['arguments']}")
    elif data.get("status") == "tool_end":
        print(f"Result: {data.get('tool_output')}")
    elif chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="")
```

### Example 3: Direct Tool Call (RAG)

```python
response = client.chat.completions.create(
    model="glm4-chat",
    messages=[
        {"role": "user", "content": "What features does the samples KB contain?"}
    ],
    tool_choice="search_local_knowledgebase",
    stream=True,
    extra_body={
        "tool_input": {
            "database": "samples",
            "query": "features"
        }
    }
)

# First chunk contains reference materials (is_ref=true)
# Subsequent chunks contain LLM response based on context
for chunk in response:
    if chunk.is_ref:
        print("References:", chunk.tool_output)
    elif chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="")
```

### Example 4: Vision Model Chat

```python
# First, upload image
with open("diagram.png", "rb") as f:
    upload_response = client.files.create(
        file=("diagram.png", f),
        purpose="assistants"
    )

# Then chat with image
response = client.chat.completions.create(
    model="qwen-vl-chat",
    messages=[{
        "role": "user",
        "content": [
            {"type": "text", "text": "What's in this image?"},
            {"type": "image_url", "image_url": {
                "url": f"http://127.0.0.1:7861/v1/files/{upload_response.id}/content"
            }}
        ]
    }],
    stream=False  # Vision models may not support streaming
)

print(response.choices[0].message.content)
```

**Sources:** [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:400-534]()

---

## Legacy Chat APIs

These endpoints provide specialized chat functionality but are largely superseded by the unified `/chat/completions` endpoint.

### POST /chat/kb_chat

Knowledge base chat (now handled by `/chat/completions` with `tool_choice="search_local_knowledgebase"`).

#### Request Body

```typescript
interface KBChatRequest {
  query: string;                    // User question
  knowledge_base_name: string;      // KB to search
  top_k?: number;                   // Number of chunks (default: 3)
  score_threshold?: number;         // Similarity threshold (default: 2.0)
  history?: Array<{                 // Conversation history
    role: "user" | "assistant";
    content: string;
  }>;
  stream?: boolean;                 // Stream response
  model_name?: string;              // LLM model
  temperature?: number;             // Sampling temperature
  max_tokens?: number;              // Max tokens
  prompt_name?: string;             // Prompt template name
}
```

#### Response

Server-Sent Events with JSON chunks:

```json
{"answer": "Based on the documents..."}
{"docs": ["[1] source.pdf: content...", "[2] readme.md: content..."]}
```

**Sources:** [libs/chatchat-server/chatchat/server/chat/kb_chat.py]()

### POST /chat/file_chat

Temporary file-based chat without persisting to knowledge base.

#### Request Body

```typescript
interface FileChatRequest {
  query: string;                    // User question
  knowledge_id: string;             // Temporary KB ID from upload
  top_k?: number;                   // Number of chunks
  score_threshold?: number;         // Similarity threshold
  history?: Array<ChatMessage>;     // History
  stream?: boolean;                 // Stream response
  model_name?: string;              // LLM model
  temperature?: number;             // Sampling temperature
  max_tokens?: number;              // Max tokens
  prompt_name?: string;             // Prompt template
}
```

#### Response Format

Same as `kb_chat` - Server-Sent Events with answer and docs.

**Sources:** [libs/chatchat-server/chatchat/server/chat/file_chat.py:113-236]()

### POST /chat/feedback

Submit user feedback for chat responses.

#### Request Body

```typescript
interface FeedbackRequest {
  message_id: string;               // Message ID from response
  score: number;                    // Rating score (e.g., 1-5)
  reason?: string;                  // Optional feedback text
}
```

#### Response

```json
{
  "code": 200,
  "msg": "success"
}
```

**Sources:** [libs/chatchat-server/chatchat/server/chat/feedback.py]()

---

## File Upload API

### POST /chat/upload_temp_docs

Upload documents to a temporary knowledge base for file chat.

#### Request (Multipart Form)

```typescript
interface UploadTempDocsRequest {
  files: File[];                    // Multiple files
  prev_id?: string;                 // Previous KB ID to replace
  chunk_size?: number;              // Chunk size (default: 750)
  chunk_overlap?: number;           // Overlap size (default: 150)
  zh_title_enhance?: boolean;       // Chinese title enhancement
}
```

#### Response

```typescript
interface UploadTempDocsResponse {
  code: number;
  msg: string;
  data: {
    id: string;                     // Temporary KB ID
    failed_files: Array<{           // Failed file info
      [filename: string]: string;   // filename -> error message
    }>;
  };
}
```

**Example:**
```python
import requests

files = [
    ('files', open('report1.pdf', 'rb')),
    ('files', open('report2.docx', 'rb'))
]

response = requests.post(
    'http://127.0.0.1:7861/chat/upload_temp_docs',
    files=files,
    data={
        'chunk_size': 500,
        'chunk_overlap': 100
    }
)

data = response.json()
kb_id = data['data']['id']  # Use this ID for file_chat
```

**Sources:** [libs/chatchat-server/chatchat/server/chat/file_chat.py:76-110](), [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:81-86]()

### POST /v1/files (OpenAI-Compatible)

Upload files using OpenAI SDK for vision models.

#### Request (Multipart Form)

```typescript
interface FilesCreateRequest {
  file: File;                       // Single file
  purpose: "assistants";            // Purpose field
}
```

#### Response

```typescript
interface FileObject {
  id: string;                       // File ID
  object: "file";
  bytes: number;                    // File size
  created_at: number;               // Unix timestamp
  filename: string;                 // Original filename
  purpose: string;                  // Purpose field
}
```

### GET /v1/files/{file_id}/content

Retrieve uploaded file content by ID.

#### Path Parameters

- `file_id` (string): File identifier from upload response

#### Response

Raw file bytes with appropriate `Content-Type` header.

**Sources:** [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:90-99]()

---

## Knowledge Base Management APIs

### List Knowledge Bases

**Endpoint:** `GET /kb/list_knowledge_bases`

#### Response

```typescript
interface ListKBsResponse {
  code: number;
  msg: string;
  data: Array<{
    kb_name: string;                // Knowledge base name
    vs_type: string;                // Vector store type
    embed_model: string;            // Embedding model
    file_count: number;             // Number of documents
    create_time: string;            // Creation timestamp
  }>;
}
```

### Create Knowledge Base

**Endpoint:** `POST /kb/create_knowledge_base`

#### Request Body

```typescript
interface CreateKBRequest {
  knowledge_base_name: string;      // KB name
  vector_store_type?: string;       // VS type (default: faiss)
  embed_model?: string;             // Embedding model
}
```

### Delete Knowledge Base

**Endpoint:** `DELETE /kb/delete_knowledge_base`

#### Request Body

```typescript
interface DeleteKBRequest {
  knowledge_base_name: string;      // KB to delete
}
```

### Upload Documents

**Endpoint:** `POST /kb/upload_docs`

#### Request (Multipart Form)

```typescript
interface UploadDocsRequest {
  files: File[];                    // Documents to upload
  knowledge_base_name: string;      // Target KB
  override?: boolean;               // Overwrite existing
  to_vector_store?: boolean;        // Vectorize immediately
  chunk_size?: number;              // Text chunk size
  chunk_overlap?: number;           // Chunk overlap
  zh_title_enhance?: boolean;       // Chinese title enhancement
  docs?: string;                    // JSON of custom docs
  not_refresh_vs_cache?: boolean;   // Skip cache refresh
}
```

#### Response

```typescript
interface UploadDocsResponse {
  code: number;
  msg: string;
  data: {
    failed_files: Record<string, string>;  // Failed files
    doc_infos: Array<{
      id: string;                   // Document ID
      metadata: object;             // Document metadata
    }>;
  };
}
```

### Search Documents

**Endpoint:** `POST /kb/search_docs`

#### Request Body

```typescript
interface SearchDocsRequest {
  query: string;                    // Search query
  knowledge_base_name: string;      // KB to search
  top_k?: number;                   // Results count
  score_threshold?: number;         // Similarity threshold
  file_name?: string;               // Filter by file
  metadata?: object;                // Metadata filters
}
```

#### Response

```typescript
interface SearchDocsResponse {
  code: number;
  msg: string;
  data: Array<{
    id: string;                     // Document ID
    score: number;                  // Similarity score
    page_content: string;           // Document text
    metadata: {
      source: string;               // Source file
      [key: string]: any;           // Custom metadata
    };
  }>;
}
```

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/kb_api.py](), [libs/chatchat-server/chatchat/server/knowledge_base/kb_doc_api.py]()

---

## Server Management APIs

### POST /server/configs

Retrieve complete server configuration.

#### Request Body

None required (empty POST request).

#### Response

```typescript
interface ServerConfigResponse {
  code: number;
  msg: string;
  data: {
    basic_settings: object;         // Basic configuration
    kb_settings: object;            // KB settings
    model_settings: object;         // Model configuration
    tool_settings: object;          // Tool configuration
    prompt_settings: object;        // Prompt templates
  };
}
```

**Example:**
```python
import requests

response = requests.post('http://127.0.0.1:7861/server/configs')
config = response.json()['data']

print("Default LLM:", config['model_settings']['DEFAULT_LLM_MODEL'])
print("Vector Store:", config['kb_settings']['DEFAULT_VS_TYPE'])
```

**Sources:** [libs/chatchat-server/chatchat/server/api_server/server_routes.py:14-17](), [libs/chatchat-server/chatchat/server/utils.py:get_server_configs]()

### POST /server/get_prompt_template

Retrieve a specific prompt template.

#### Request Body

```typescript
interface GetPromptTemplateRequest {
  type: string;                     // Template type
  name?: string;                    // Template name (default: "default")
}
```

Valid `type` values:
- `"llm_model"` - General LLM prompts
- `"rag"` - RAG prompts  
- `"action_model"` - Agent prompts
- `"preprocess_model"` - Intent recognition prompts
- `"postprocess_model"` - Post-processing prompts

#### Response

```typescript
interface PromptTemplateResponse {
  code: number;
  msg: string;
  data: string;                     // Jinja2 template string
}
```

**Example:**
```python
response = requests.post(
    'http://127.0.0.1:7861/server/get_prompt_template',
    json={
        "type": "rag",
        "name": "default"
    }
)

template = response.json()['data']
print(template)
# Output: "【指令】根据已知信息，简洁和专业的来回答问题..."
```

**Sources:** [libs/chatchat-server/chatchat/server/api_server/server_routes.py:20-30](), [libs/chatchat-server/chatchat/server/utils.py:647-655](), [tests/api/test_server_state_api.py:17-24]()

---

## Agent Status Codes

When using Agent mode, the response includes a `status` field indicating execution state:

```python
class AgentStatus:
    llm_start = "llm_start"         # LLM generation starting
    llm_new_token = "llm_new_token" # New token generated
    llm_end = "llm_end"             # LLM generation complete
    tool_start = "tool_start"       # Tool execution starting
    tool_end = "tool_end"           # Tool execution complete
    agent_finish = "agent_finish"   # Agent task complete
    error = "error"                 # Error occurred
```

**Typical Flow:**
1. `tool_start` - Agent decides to use a tool
2. `tool_end` - Tool execution completes
3. `llm_start` - Agent processes tool output
4. `llm_new_token` (repeated) - Streaming response
5. `llm_end` - Response complete
6. (Repeat 1-5 if more tools needed)
7. `agent_finish` - Final answer ready

**Sources:** [libs/chatchat-server/chatchat/server/callback_handler/agent_callback_handler.py](), [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:455-498]()

---

## Message Types

The `message_type` field in responses indicates content format:

```python
class MsgType:
    TEXT = 1    # Text message
    IMAGE = 2   # Image content
    AUDIO = 3   # Audio content
    VIDEO = 4   # Video content
```

Tools can return different message types. For example, the `text2images` tool returns `MsgType.IMAGE`.

**Sources:** [libs/chatchat-server/chatchat/server/utils.py:399-403](), [libs/chatchat-server/chatchat/server/agent/tools_factory/text2image.py:52-54]()

---

## Error Handling

### Standard Error Response

```typescript
interface ErrorResponse {
  code: number;                     // HTTP status code
  msg: string;                      // Error message
  data?: any;                       // Additional error details
}
```

### Common Error Codes

| Code | Meaning | Example |
|------|---------|---------|
| 200 | Success | Request completed successfully |
| 400 | Bad Request | Invalid parameters or malformed request |
| 404 | Not Found | Knowledge base or file not found |
| 500 | Internal Server Error | Server-side processing error |

### Error Response Example

```json
{
  "code": 404,
  "msg": "Knowledge base 'nonexistent' not found",
  "data": null
}
```

**Sources:** [libs/chatchat-server/chatchat/server/utils.py:406-417]()

---

## Rate Limiting and Concurrency

### Platform Concurrency Limits

Each model platform has a configurable concurrency limit:

```yaml
MODEL_PLATFORMS:
  - platform_name: "xinference"
    api_concurrencies: 5           # Max concurrent requests
```

### HTTPX Timeout Configuration

Default timeout for HTTP requests to model platforms:

```yaml
HTTPX_DEFAULT_TIMEOUT: 300         # 300 seconds
```

Adjust this if experiencing timeout errors with slow models or large contexts.

**Sources:** [libs/chatchat-server/chatchat/settings.py:40-41](), [libs/chatchat-server/chatchat/settings.py:276-277]()

---

## API Client Libraries

### Python OpenAI SDK

```python
import openai

client = openai.Client(
    base_url="http://127.0.0.1:7861/chat",
    api_key="EMPTY"
)

# Use standard OpenAI SDK methods
response = client.chat.completions.create(...)
```

### Custom HTTP Client

```python
import requests

response = requests.post(
    "http://127.0.0.1:7861/chat/completions",
    json={
        "model": "glm4-chat",
        "messages": [{"role": "user", "content": "Hello"}],
        "stream": False
    }
)

data = response.json()
print(data["choices"][0]["message"]["content"])
```

### JavaScript/TypeScript

```typescript
import OpenAI from 'openai';

const client = new OpenAI({
  baseURL: 'http://127.0.0.1:7861/chat',
  apiKey: 'EMPTY'
});

const response = await client.chat.completions.create({
  model: 'glm4-chat',
  messages: [{ role: 'user', content: 'Hello' }],
  stream: true
});

for await (const chunk of response) {
  process.stdout.write(chunk.choices[0]?.delta?.content || '');
}
```

**Sources:** [libs/chatchat-server/chatchat/webui_pages/dialogue/dialogue.py:400-442]()

---

## Advanced Usage

### Custom Tool Configuration

Pass tool-specific configuration via `extra_body.tool_config`:

```python
response = client.chat.completions.create(
    model="glm4-chat",
    messages=[{"role": "user", "content": "Query database"}],
    tools=["text2sql"],
    extra_body={
        "tool_config": {
            "text2sql": {
                "model_name": "qwen-plus",
                "sqlalchemy_connect_str": "mysql+pymysql://user:pass@host/db",
                "read_only": True,
                "top_k": 50,
                "table_names": ["users", "orders"]
            }
        }
    }
)
```

**Sources:** [libs/chatchat-server/chatchat/server/agent/tools_factory/text2sql.py:47-129](), [docs/install/README_text2sql.md:18-69]()

### Conversation Memory

Enable persistent conversation history:

```python
# Initial message
response = client.chat.completions.create(
    model="glm4-chat",
    messages=[{"role": "user", "content": "My name is Alice"}],
    extra_body={
        "conversation_id": "user_123_session_1"
    }
)

# Follow-up message - history automatically loaded
response = client.chat.completions.create(
    model="glm4-chat",
    messages=[{"role": "user", "content": "What's my name?"}],
    extra_body={
        "conversation_id": "user_123_session_1"  # Same ID
    }
)
# Response will know the name is Alice
```

**Sources:** [libs/chatchat-server/chatchat/server/memory/conversation_db_buffer_memory.py](), [libs/chatchat-server/chatchat/server/chat/chat.py:75-80]()

### Model-Specific Configuration

Configure different models for different stages via `extra_body.chat_model_config`:

```python
response = client.chat.completions.create(
    model="glm4-chat",
    messages=[{"role": "user", "content": "Help me search and summarize"}],
    tools=["search_internet"],
    extra_body={
        "chat_model_config": {
            "action_model": {
                "model": "qwen-plus",      # Use Qwen for tool selection
                "temperature": 0.01,
                "max_tokens": 4096
            },
            "llm_model": {
                "model": "glm4-chat",      # Use GLM for final response
                "temperature": 0.7,
                "max_tokens": 4096
            }
        }
    }
)
```

**Sources:** [libs/chatchat-server/chatchat/settings.py:338-376](), [libs/chatchat-server/chatchat/server/chat/chat.py:37-58]()

---

## Complete Request Flow Diagram

```mermaid
sequenceDiagram
    participant Client
    participant FastAPI["FastAPI Server<br/>/chat/completions"]
    participant Router["chat_routes.py<br/>chat_completions()"]
    participant OpenAIClient["OpenAI Client<br/>get_OpenAIClient()"]
    participant ChatFunc["chat.chat()<br/>or tool invocation"]
    participant Agent["Agent Executor"]
    participant Tool["Tool (e.g., search_kb)"]
    participant LLM["LLM Platform<br/>(Xinference/Ollama/etc)"]
    participant DB["Database<br/>Conversation History"]
    
    Client->>FastAPI: POST /chat/completions<br/>{model, messages, tools, extra_body}
    FastAPI->>Router: Route request
    
    Router->>Router: Parse request body<br/>Check tool_choice, tools
    
    alt Direct Tool Call (tool_choice + tool_input)
        Router->>Tool: ainvoke(tool_input)
        Tool-->>Router: Tool result
        Router->>Router: Format as RAG context
        Router->>OpenAIClient: Create client for model
        Router->>LLM: Chat completion with context
        LLM-->>Router: Response chunks (SSE)
        Router-->>Client: Stream response
    else Agent Chat (tools specified)
        Router->>DB: Add message to DB
        Router->>ChatFunc: Call chat() with tools
        ChatFunc->>Agent: Create agent executor
        
        loop Agent Reasoning Loop
            Agent->>LLM: Generate with tool descriptions
            LLM-->>Agent: Tool selection
            Agent->>Tool: Execute selected tool
            Tool-->>Agent: Tool output
            Agent->>LLM: Process tool output
            LLM-->>Agent: Continue or finish
        end
        
        Agent->>LLM: Generate final answer
        LLM-->>ChatFunc: Final response
        ChatFunc-->>Router: Stream chunks with status
        Router-->>Client: Stream response (SSE)
    else Direct LLM Chat (no tools)
        Router->>DB: Add message to DB
        Router->>OpenAIClient: Create client for model
        Router->>LLM: Chat completion request
        LLM-->>Router: Response chunks (SSE)
        Router-->>Client: Stream response
    end
```

**Sources:** [libs/chatchat-server/chatchat/server/api_server/chat_routes.py:45-211](), [libs/chatchat-server/chatchat/server/chat/chat.py:102-273]()

---

This API reference provides comprehensive documentation for integrating with Langchain-Chatchat. For additional examples and detailed configuration options, refer to the [Configuration Reference](#6) and [Core Components](#4) sections.

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/chatchat-server/chatchat/pydantic_settings_file.py](libs/chatchat-server/chatchat/pydantic_settings_file.py)
- [libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py](libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py)
- [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/es_kb_service.py](libs/chatchat-server/chatchat/server/knowledge_base/kb_service/es_kb_service.py)
- [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py](libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py)
- [libs/chatchat-server/chatchat/settings.py](libs/chatchat-server/chatchat/settings.py)
- [libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/client.py](libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/client.py)
- [libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/tools.py](libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/tools.py)
- [libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_knowledge_output_parsers.py](libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_knowledge_output_parsers.py)
- [libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_tools.py](libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_tools.py)
- [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py](libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py)
- [libs/chatchat-server/langchain_chatchat/agents/react/create_prompt_template.py](libs/chatchat-server/langchain_chatchat/agents/react/create_prompt_template.py)
- [libs/chatchat-server/langchain_chatchat/agents/structured_chat/platform_knowledge_bind.py](libs/chatchat-server/langchain_chatchat/agents/structured_chat/platform_knowledge_bind.py)
- [libs/chatchat-server/tests/data/knowledge_base/test_kb_for_migrate/content/readme.md](libs/chatchat-server/tests/data/knowledge_base/test_kb_for_migrate/content/readme.md)
- [libs/chatchat-server/tests/integration_tests/mcp_platform_tools/test_mcp_platform_tools.py](libs/chatchat-server/tests/integration_tests/mcp_platform_tools/test_mcp_platform_tools.py)

</details>



This page provides a complete reference for all YAML configuration files used in Langchain-Chatchat. These files control model backends, knowledge base behavior, tool settings, and prompt templates.

For information about initializing and setting up configuration files, see [Getting Started](#2). For architectural details about how the configuration system works, see [Configuration System](#3.2).

## Overview

Langchain-Chatchat uses five YAML configuration files located in `CHATCHAT_ROOT` (or the current directory if not set). All configuration files are automatically generated with default values when you run `chatchat init`.

| Configuration File | Settings Class | Purpose |
|-------------------|----------------|---------|
| `basic_settings.yaml` | `BasicSettings` | Server binding, paths, database, logging |
| `model_settings.yaml` | `ApiModelSettings` | LLM and embedding model platforms and parameters |
| `kb_settings.yaml` | `KBSettings` | Knowledge base vector stores and document processing |
| `tool_settings.yaml` | `ToolSettings` | Tool enable/disable switches and API keys |
| `prompt_settings.yaml` | `PromptSettings` | System prompts and model-specific templates |

**Sources:** [libs/chatchat-server/chatchat/settings.py:1-257]()

## Configuration System Architecture

```mermaid
graph TB
    subgraph "Configuration Files (CHATCHAT_ROOT)"
        BasicYAML["basic_settings.yaml"]
        ModelYAML["model_settings.yaml"]
        KBYAML["kb_settings.yaml"]
        ToolYAML["tool_settings.yaml"]
        PromptYAML["prompt_settings.yaml"]
    end
    
    subgraph "Settings Classes"
        BasicSettings["BasicSettings<br/>BaseFileSettings"]
        ApiModelSettings["ApiModelSettings<br/>BaseFileSettings"]
        KBSettings["KBSettings<br/>BaseFileSettings"]
        ToolSettings["ToolSettings<br/>BaseFileSettings"]
        PromptSettings["PromptSettings<br/>BaseFileSettings"]
    end
    
    subgraph "Access Layer"
        SettingsContainer["SettingsContainer<br/>Singleton Instance"]
        CachedSettings["_cached_settings()<br/>File Modification Time Check"]
    end
    
    subgraph "Consumers"
        APIServer["API Server<br/>chat_routes, kb_routes"]
        Chat["Chat System<br/>chat.py"]
        KB["KB Service<br/>kb_service/*"]
        Agents["Agent Registry<br/>agents_registry()"]
    end
    
    BasicYAML -->|"YamlConfigSettingsSource"| BasicSettings
    ModelYAML -->|"YamlConfigSettingsSource"| ApiModelSettings
    KBYAML -->|"YamlConfigSettingsSource"| KBSettings
    ToolYAML -->|"YamlConfigSettingsSource"| ToolSettings
    PromptYAML -->|"YamlConfigSettingsSource"| PromptSettings
    
    BasicSettings --> CachedSettings
    ApiModelSettings --> CachedSettings
    KBSettings --> CachedSettings
    ToolSettings --> CachedSettings
    PromptSettings --> CachedSettings
    
    CachedSettings --> SettingsContainer
    SettingsContainer --> APIServer
    SettingsContainer --> Chat
    SettingsContainer --> KB
    SettingsContainer --> Agents
```

**Sources:** [libs/chatchat-server/chatchat/settings.py:1-100](), [libs/chatchat-server/chatchat/pydantic_settings_file.py:229-256]()

## Configuration File Locations

All configuration files are loaded from the directory specified by the `CHATCHAT_ROOT` environment variable. If not set, the current working directory is used.

```python
# Set CHATCHAT_ROOT before initialization
export CHATCHAT_ROOT=/path/to/chatchat_data

# Initialize configuration files
chatchat init
```

The `CHATCHAT_ROOT` constant is defined at [libs/chatchat-server/chatchat/settings.py:15]() and used as the base path for all configuration files.

**Sources:** [libs/chatchat-server/chatchat/settings.py:14-15]()

---

## basic_settings.yaml

The `basic_settings.yaml` file controls server binding addresses, data paths, database connections, and HTTP timeouts. It corresponds to the `BasicSettings` class.

### Server Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `version` | `str` | `__version__` | Project code version that generated this configuration |
| `log_verbose` | `bool` | `False` | Enable detailed logging |
| `HTTPX_DEFAULT_TIMEOUT` | `float` | `300.0` | Default timeout in seconds for HTTPX requests |
| `OPEN_CROSS_DOMAIN` | `bool` | `False` | Enable CORS for API |

**Sources:** [libs/chatchat-server/chatchat/settings.py:25-103]()

### Server Binding

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `DEFAULT_BIND_HOST` | `str` | `"0.0.0.0"` (Linux/Mac)<br/>`"127.0.0.1"` (Windows) | Default host binding address |
| `API_SERVER` | `dict` | See below | API server configuration |
| `WEBUI_SERVER` | `dict` | See below | WebUI server configuration |

**API_SERVER Structure:**
```yaml
API_SERVER:
  host: "0.0.0.0"           # Bind address
  port: 7861                 # Bind port
  public_host: "127.0.0.1"  # Public hostname for generated links
  public_port: 7861          # Public port for generated links
```

**WEBUI_SERVER Structure:**
```yaml
WEBUI_SERVER:
  host: "0.0.0.0"
  port: 8501
```

The `public_host` and `public_port` in `API_SERVER` are used to generate public-facing URLs for knowledge base document links when deployed behind a reverse proxy or on cloud services.

**Sources:** [libs/chatchat-server/chatchat/settings.py:104-114]()

### Data Paths

All data paths are computed properties relative to `CHATCHAT_ROOT`:

| Property | Default Path | Description |
|----------|--------------|-------------|
| `PACKAGE_ROOT` | `<package_location>` | Chatchat package code directory |
| `DATA_PATH` | `<CHATCHAT_ROOT>/data` | User data root directory |
| `IMG_DIR` | `<PACKAGE_ROOT>/img` | Project images directory |
| `NLTK_DATA_PATH` | `<PACKAGE_ROOT>/data/nltk_data` | NLTK models storage |
| `LOG_PATH` | `<DATA_PATH>/logs` | Log files directory |
| `MEDIA_PATH` | `<DATA_PATH>/media` | Generated media (images, audio, video) |
| `BASE_TEMP_DIR` | `<DATA_PATH>/temp` | Temporary files for file chat |
| `KB_ROOT_PATH` | `<CHATCHAT_ROOT>/data/knowledge_base` | Knowledge base storage root |

**Sources:** [libs/chatchat-server/chatchat/settings.py:44-94]()

### Database Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `DB_ROOT_PATH` | `str` | `<CHATCHAT_ROOT>/data/knowledge_base/info.db` | SQLite database file path |
| `SQLALCHEMY_DATABASE_URI` | `str` | `sqlite:///<DB_ROOT_PATH>` | SQLAlchemy connection URI |

To use PostgreSQL instead of SQLite, modify `SQLALCHEMY_DATABASE_URI`:
```yaml
SQLALCHEMY_DATABASE_URI: "postgresql://user:password@localhost:5432/chatchat"
```

**Sources:** [libs/chatchat-server/chatchat/settings.py:95-99]()

---

## model_settings.yaml

The `model_settings.yaml` file defines model backends, default models, and model-specific parameters. It corresponds to the `ApiModelSettings` class.

### Default Models

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `DEFAULT_LLM_MODEL` | `str` | `"glm4-chat"` | Default LLM model name |
| `DEFAULT_EMBEDDING_MODEL` | `str` | `"bge-m3"` | Default embedding model name |
| `Agent_MODEL` | `str` | `""` | Lock agent chain to specific model (empty = use DEFAULT_LLM_MODEL) |
| `HISTORY_LEN` | `int` | `3` | Default conversation history length |
| `MAX_TOKENS` | `int` | `None` | Maximum token length (None = use model default) |
| `TEMPERATURE` | `float` | `0.7` | LLM sampling temperature |

**Sources:** [libs/chatchat-server/chatchat/settings.py:304-326]()

### Supported Agent Models

```yaml
SUPPORT_AGENT_MODELS:
  - "chatglm3-6b"
  - "glm-4"
  - "openai-api"
  - "Qwen-2"
  - "qwen2-instruct"
  - "gpt-3.5-turbo"
  - "gpt-4o"
```

Only models in this list are available for agent-based workflows.

**Sources:** [libs/chatchat-server/chatchat/settings.py:327-336]()

### Model Chain Configuration

The `LLM_MODEL_CONFIG` dictionary defines parameters for different model chains in the agent workflow:

| Chain | Purpose | Key Parameters |
|-------|---------|----------------|
| `preprocess_model` | Intent recognition | Low temperature (0.05), no callbacks |
| `llm_model` | Main conversation | High temperature (0.9), callbacks enabled |
| `action_model` | Tool selection | Very low temperature (0.01), callbacks enabled |
| `postprocess_model` | Response refinement | Very low temperature (0.01), callbacks enabled |
| `image_model` | Image generation | Size specification |

**Example Configuration:**
```yaml
LLM_MODEL_CONFIG:
  preprocess_model:
    model: ""              # Empty = use DEFAULT_LLM_MODEL
    temperature: 0.05
    max_tokens: 4096
    history_len: 10
    prompt_name: "default"
    callbacks: false

  llm_model:
    model: ""
    temperature: 0.9
    max_tokens: 4096
    history_len: 10
    prompt_name: "default"
    callbacks: true

  action_model:
    model: ""
    temperature: 0.01
    max_tokens: 4096
    history_len: 10
    prompt_name: "ChatGLM3"
    callbacks: true

  image_model:
    model: "sd-turbo"
    size: "256*256"
```

**Sources:** [libs/chatchat-server/chatchat/settings.py:338-376]()

### Model Platforms

The `MODEL_PLATFORMS` list defines available model backend platforms. Each platform is a `PlatformConfig` object:

```mermaid
graph LR
    PlatformConfig["PlatformConfig"]
    
    subgraph "Platform Configuration Fields"
        platform_name["platform_name: str"]
        platform_type["platform_type: Literal"]
        api_base_url["api_base_url: str"]
        api_key["api_key: str"]
        api_proxy["api_proxy: str"]
        api_concurrencies["api_concurrencies: int"]
        auto_detect_model["auto_detect_model: bool"]
        llm_models["llm_models: List[str]"]
        embed_models["embed_models: List[str]"]
        text2image_models["text2image_models: List[str]"]
        image2text_models["image2text_models: List[str]"]
        rerank_models["rerank_models: List[str]"]
        speech2text_models["speech2text_models: List[str]"]
        text2speech_models["text2speech_models: List[str]"]
    end
    
    PlatformConfig --> platform_name
    PlatformConfig --> platform_type
    PlatformConfig --> api_base_url
    PlatformConfig --> api_key
    PlatformConfig --> api_proxy
    PlatformConfig --> api_concurrencies
    PlatformConfig --> auto_detect_model
    PlatformConfig --> llm_models
    PlatformConfig --> embed_models
    PlatformConfig --> text2image_models
    PlatformConfig --> image2text_models
    PlatformConfig --> rerank_models
    PlatformConfig --> speech2text_models
    PlatformConfig --> text2speech_models
```

**Sources:** [libs/chatchat-server/chatchat/settings.py:258-302]()

#### PlatformConfig Fields

| Field | Type | Description |
|-------|------|-------------|
| `platform_name` | `str` | Unique platform identifier |
| `platform_type` | `Literal` | One of: `"xinference"`, `"ollama"`, `"oneapi"`, `"fastchat"`, `"openai"`, `"custom openai"` |
| `api_base_url` | `str` | OpenAI-compatible API base URL |
| `api_key` | `str` | API authentication key |
| `api_proxy` | `str` | HTTP proxy for API requests |
| `api_concurrencies` | `int` | Maximum concurrent requests per model |
| `auto_detect_model` | `bool` | Auto-discover available models from platform |
| `llm_models` | `List[str]` or `"auto"` | Available LLM model names |
| `embed_models` | `List[str]` or `"auto"` | Available embedding model names |
| `text2image_models` | `List[str]` or `"auto"` | Available image generation model names |
| `image2text_models` | `List[str]` or `"auto"` | Available multimodal model names |
| `rerank_models` | `List[str]` or `"auto"` | Available rerank model names |
| `speech2text_models` | `List[str]` or `"auto"` | Available STT model names |
| `text2speech_models` | `List[str]` or `"auto"` | Available TTS model names |

When `auto_detect_model` is `True`, model lists set to `"auto"` are automatically populated by querying the platform API.

**Sources:** [libs/chatchat-server/chatchat/settings.py:258-302]()

#### Default Platform Configurations

**Xinference Platform:**
```yaml
- platform_name: "xinference"
  platform_type: "xinference"
  api_base_url: "http://127.0.0.1:9997/v1"
  api_key: "EMPTY"
  api_concurrencies: 5
  auto_detect_model: true
  llm_models: []
  embed_models: []
  text2image_models: []
  image2text_models: []
  rerank_models: []
  speech2text_models: []
  text2speech_models: []
```

**Ollama Platform:**
```yaml
- platform_name: "ollama"
  platform_type: "ollama"
  api_base_url: "http://127.0.0.1:11434/v1"
  api_key: "EMPTY"
  api_concurrencies: 5
  llm_models:
    - "qwen:7b"
    - "qwen2:7b"
  embed_models:
    - "quentinz/bge-large-zh-v1.5"
```

**One API Platform:**
```yaml
- platform_name: "oneapi"
  platform_type: "oneapi"
  api_base_url: "http://127.0.0.1:3000/v1"
  api_key: "sk-"
  api_concurrencies: 5
  llm_models:
    - "chatglm_pro"
    - "qwen-turbo"
    - "ERNIE-Bot"
    - "SparkDesk"
  embed_models:
    - "text-embedding-v1"
    - "Embedding-V1"
```

**OpenAI Platform:**
```yaml
- platform_name: "openai"
  platform_type: "openai"
  api_base_url: "https://api.openai.com/v1"
  api_key: "sk-proj-"
  api_concurrencies: 5
  llm_models:
    - "gpt-4o"
    - "gpt-3.5-turbo"
  embed_models:
    - "text-embedding-3-small"
    - "text-embedding-3-large"
```

**Sources:** [libs/chatchat-server/chatchat/settings.py:382-463]()

---

## kb_settings.yaml

The `kb_settings.yaml` file configures knowledge base vector stores, document processing, and retrieval parameters. It corresponds to the `KBSettings` class.

### Basic Knowledge Base Settings

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `DEFAULT_KNOWLEDGE_BASE` | `str` | `"samples"` | Default knowledge base name |
| `DEFAULT_VS_TYPE` | `Literal` | `"faiss"` | Default vector store type |
| `CACHED_VS_NUM` | `int` | `1` | Number of FAISS vector stores to cache in memory |
| `CACHED_MEMO_VS_NUM` | `int` | `10` | Number of temporary FAISS stores for file chat |

Supported `DEFAULT_VS_TYPE` values: `"faiss"`, `"milvus"`, `"zilliz"`, `"pg"`, `"es"`, `"relyt"`, `"chromadb"`

**Sources:** [libs/chatchat-server/chatchat/settings.py:130-145]()

### Document Processing

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `CHUNK_SIZE` | `int` | `750` | Document chunk length in characters |
| `OVERLAP_SIZE` | `int` | `150` | Overlap between adjacent chunks |
| `TEXT_SPLITTER_NAME` | `str` | `"ChineseRecursiveTextSplitter"` | Text splitter implementation |
| `ZH_TITLE_ENHANCE` | `bool` | `False` | Enable Chinese title enhancement |
| `PDF_OCR_THRESHOLD` | `Tuple[float, float]` | `(0.6, 0.6)` | PDF OCR thresholds (width_ratio, height_ratio) |

The `CHUNK_SIZE` and `OVERLAP_SIZE` parameters do not apply when using `MarkdownHeaderTextSplitter`.

**Sources:** [libs/chatchat-server/chatchat/settings.py:147-172]()

### Retrieval Settings

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `VECTOR_SEARCH_TOP_K` | `int` | `3` | Number of vectors to retrieve |
| `SCORE_THRESHOLD` | `float` | `2.0` | Relevance score threshold (0-2, lower = more relevant) |
| `DEFAULT_SEARCH_ENGINE` | `Literal` | `"duckduckgo"` | Default web search engine |
| `SEARCH_ENGINE_TOP_K` | `int` | `3` | Number of search results to retrieve |

The `SCORE_THRESHOLD` range is 0-2, where 0 is most relevant and 2 effectively disables filtering. Recommended value: 0.5.

**Sources:** [libs/chatchat-server/chatchat/settings.py:153-163]()

### Knowledge Base Info

```yaml
KB_INFO:
  samples: "关于本项目issue的解答"
```

This dictionary provides descriptions for knowledge bases, used in agent tool calling and UI display.

**Sources:** [libs/chatchat-server/chatchat/settings.py:174-175]()

### Vector Store Configuration

The `kbs_config` dictionary contains connection parameters for each vector store type:

```mermaid
graph TB
    kbs_config["kbs_config: Dict[str, Dict]"]
    
    subgraph "Vector Store Types"
        FAISS["faiss: {}"]
        Milvus["milvus:<br/>host, port, user,<br/>password, secure"]
        Zilliz["zilliz:<br/>host, port, user,<br/>password, secure"]
        PG["pg:<br/>connection_uri"]
        Relyt["relyt:<br/>connection_uri"]
        ES["es:<br/>scheme, host, port,<br/>user, password,<br/>verify_certs, ca_certs,<br/>client_cert, client_key"]
        MilvusKwargs["milvus_kwargs:<br/>search_params,<br/>index_params"]
        ChromaDB["chromadb: {}"]
    end
    
    kbs_config --> FAISS
    kbs_config --> Milvus
    kbs_config --> Zilliz
    kbs_config --> PG
    kbs_config --> Relyt
    kbs_config --> ES
    kbs_config --> MilvusKwargs
    kbs_config --> ChromaDB
```

**Sources:** [libs/chatchat-server/chatchat/settings.py:177-221]()

#### FAISS Configuration

```yaml
faiss: {}
```

FAISS requires no additional configuration. Files are stored locally at `<KB_ROOT_PATH>/<kb_name>/vector_store/`.

#### Milvus Configuration

```yaml
milvus:
  host: "127.0.0.1"
  port: "19530"
  user: ""
  password: ""
  secure: false
```

Used for self-hosted Milvus instances.

**Sources:** [libs/chatchat-server/chatchat/settings.py:179-185](), [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:60-68]()

#### Zilliz Configuration

```yaml
zilliz:
  host: "in01-a7ce524e41e3935.ali-cn-hangzhou.vectordb.zilliz.com.cn"
  port: "19530"
  user: ""
  password: ""
  secure: true
```

Zilliz is the managed cloud version of Milvus. Set `secure: true` for HTTPS connections.

**Sources:** [libs/chatchat-server/chatchat/settings.py:186-192]()

#### PostgreSQL (pgvector) Configuration

```yaml
pg:
  connection_uri: "postgresql://postgres:postgres@127.0.0.1:5432/langchain_chatchat"
```

Requires PostgreSQL with the pgvector extension installed.

**Sources:** [libs/chatchat-server/chatchat/settings.py:193-195]()

#### Relyt Configuration

```yaml
relyt:
  connection_uri: "postgresql+psycopg2://postgres:postgres@127.0.0.1:7000/langchain_chatchat"
```

Relyt is a PostgreSQL-compatible analytical database.

**Sources:** [libs/chatchat-server/chatchat/settings.py:196-198]()

#### Elasticsearch Configuration

```yaml
es:
  scheme: "http"
  host: "127.0.0.1"
  port: "9200"
  index_name: "test_index"
  user: ""
  password: ""
  verify_certs: true
  ca_certs: null
  client_cert: null
  client_key: null
```

For HTTPS connections, set `scheme: "https"` and provide SSL certificates.

**Sources:** [libs/chatchat-server/chatchat/settings.py:199-210](), [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/es_kb_service.py:24-119]()

#### Milvus Index and Search Parameters

```yaml
milvus_kwargs:
  search_params:
    metric_type: "L2"
  index_params:
    metric_type: "L2"
    index_type: "HNSW"
```

These parameters control Milvus indexing and similarity search behavior. `L2` refers to Euclidean distance.

**Sources:** [libs/chatchat-server/chatchat/settings.py:211-219]()

#### ChromaDB Configuration

```yaml
chromadb: {}
```

ChromaDB requires no additional configuration.

**Sources:** [libs/chatchat-server/chatchat/settings.py:220-221]()

### Text Splitter Configuration

The `text_splitter_dict` defines available text splitter implementations and their parameters:

```yaml
text_splitter_dict:
  ChineseRecursiveTextSplitter:
    source: ""
    tokenizer_name_or_path: ""
  
  SpacyTextSplitter:
    source: "huggingface"
    tokenizer_name_or_path: "gpt2"
  
  RecursiveCharacterTextSplitter:
    source: "tiktoken"
    tokenizer_name_or_path: "cl100k_base"
  
  MarkdownHeaderTextSplitter:
    headers_to_split_on:
      - ["#", "head1"]
      - ["##", "head2"]
      - ["###", "head3"]
      - ["####", "head4"]
```

| Splitter | Source | Purpose |
|----------|--------|---------|
| `ChineseRecursiveTextSplitter` | Default | Optimized for Chinese text |
| `SpacyTextSplitter` | HuggingFace | Uses spaCy tokenization |
| `RecursiveCharacterTextSplitter` | tiktoken | Uses OpenAI tiktoken |
| `MarkdownHeaderTextSplitter` | None | Splits by markdown headers |

**Sources:** [libs/chatchat-server/chatchat/settings.py:224-245]()

### Embedding Keywords

```yaml
EMBEDDING_KEYWORD_FILE: "embedding_keywords.txt"
```

Path to a file containing custom vocabulary for the embedding model.

**Sources:** [libs/chatchat-server/chatchat/settings.py:254-255]()

---

## tool_settings.yaml

The `tool_settings.yaml` file controls which tools are enabled and configures their API keys and parameters. It corresponds to the `ToolSettings` class. Each tool has a `use` field to enable/disable it.

### Local Knowledge Base Tool

```yaml
search_local_knowledgebase:
  use: false
  top_k: 3
  score_threshold: 2.0
  conclude_prompt:
    with_result: |
      <指令>根据已知信息,简洁和专业的来回答问题。如果无法从中得到答案,请说 "根据已知信息无法回答该问题",
      不允许在答案中添加编造成分,答案请使用中文。 </指令>
      <已知信息>{{ context }}</已知信息>
      <问题>{{ question }}</问题>
    without_result: |
      请你根据我的提问回答我的问题:
      {{ question }}
      请注意,你必须在回答结束后强调,你的回答是根据你的经验回答而不是参考资料回答的。
```

| Field | Type | Description |
|-------|------|-------------|
| `use` | `bool` | Enable this tool |
| `top_k` | `int` | Number of knowledge base chunks to retrieve |
| `score_threshold` | `float` | Relevance score threshold |
| `conclude_prompt.with_result` | `str` | Prompt template when KB results found |
| `conclude_prompt.without_result` | `str` | Prompt template when no KB results found |

**Sources:** [libs/chatchat-server/chatchat/settings.py:473-486]()

### Internet Search Tool

```yaml
search_internet:
  use: false
  search_engine_name: "duckduckgo"
  search_engine_config:
    bing:
      bing_search_url: "https://api.bing.microsoft.com/v7.0/search"
      bing_key: ""
    metaphor:
      metaphor_api_key: ""
      split_result: false
      chunk_size: 500
      chunk_overlap: 0
    duckduckgo: {}
    searx:
      host: "https://metasearx.com"
      engines: []
      categories: []
      language: "zh-CN"
  top_k: 5
  verbose: "Origin"
  conclude_prompt: |
    <指令>这是搜索到的互联网信息,请你根据这些信息进行提取并有调理,简洁的回答问题。如果无法从中得到答案,请说 "无法搜索到能回答问题的内容"。 </指令>
    <已知信息>{{ context }}</已知信息>
    <问题>
    {{ question }}
    </问题>
```

| Field | Type | Description |
|-------|------|-------------|
| `use` | `bool` | Enable this tool |
| `search_engine_name` | `str` | One of: `"bing"`, `"metaphor"`, `"duckduckgo"`, `"searx"` |
| `search_engine_config` | `dict` | Engine-specific configuration |
| `top_k` | `int` | Number of search results |
| `verbose` | `str` | Output verbosity level |
| `conclude_prompt` | `str` | Prompt template for synthesizing search results |

**Recommended:** Deploy your own searx instance for best results in China.

**Sources:** [libs/chatchat-server/chatchat/settings.py:489-518]()

### arXiv Tool

```yaml
arxiv:
  use: false
```

Searches academic papers on arXiv. No additional configuration required.

**Sources:** [libs/chatchat-server/chatchat/settings.py:521-523]()

### Weather Check Tool

```yaml
weather_check:
  use: false
  api_key: ""
```

Uses the Seniverse weather API (https://www.seniverse.com/). Requires API key registration.

**Sources:** [libs/chatchat-server/chatchat/settings.py:525-528]()

### YouTube Search Tool

```yaml
search_youtube:
  use: false
```

Searches YouTube videos. No additional configuration required.

**Sources:** [libs/chatchat-server/chatchat/settings.py:531-533]()

### Wolfram Alpha Tool

```yaml
wolfram:
  use: false
  appid: ""
```

Queries Wolfram Alpha computational knowledge engine. Requires App ID from Wolfram Alpha.

**Sources:** [libs/chatchat-server/chatchat/settings.py:535-538]()

### Calculate Tool

```yaml
calculate:
  use: false
```

Uses `numexpr` for mathematical expression evaluation. No additional configuration required.

**Sources:** [libs/chatchat-server/chatchat/settings.py:540-542]()

### Text to Image Tool

```yaml
text2images:
  use: false
  model: "sd-turbo"
  size: "256*256"
```

| Field | Type | Description |
|-------|------|-------------|
| `use` | `bool` | Enable this tool |
| `model` | `str` | Model name (must be configured in `model_settings.yaml`) |
| `size` | `str` | Image dimensions in format "width*height" |

**Sources:** [libs/chatchat-server/chatchat/settings.py:545-550]()

### Text to SQL Tool

```yaml
text2sql:
  model_name: "qwen-plus"
  use: false
  sqlalchemy_connect_str: "mysql+pymysql://username:password@host/database"
  read_only: false
  top_k: 50
  return_intermediate_steps: true
  table_names: []
  table_comments: {}
```

| Field | Type | Description |
|-------|------|-------------|
| `model_name` | `str` | LLM model for SQL generation |
| `use` | `bool` | Enable this tool |
| `sqlalchemy_connect_str` | `str` | SQLAlchemy connection string |
| `read_only` | `bool` | Restrict to SELECT queries only |
| `top_k` | `int` | Maximum rows to return |
| `return_intermediate_steps` | `bool` | Return SQL generation steps |
| `table_names` | `List[str]` | Specific tables to use (empty = auto-detect) |
| `table_comments` | `Dict[str, str]` | Table descriptions to help LLM |

**Supported Databases:** crate, duckdb, googlesql, mssql, mysql, mariadb, oracle, postgresql, sqlite, clickhouse, prestodb

**Security Recommendations:**
1. Test thoroughly in a test environment
2. Use read-only database replicas for production queries
3. Enable `read_only: true` and revoke write permissions at database level
4. Ensure table and column names are descriptive with proper comments

**Sources:** [libs/chatchat-server/chatchat/settings.py:552-585]()

### AMap Tool

```yaml
amap:
  use: false
  api_key: "高德地图 API KEY"
```

Provides map and weather services via AMap API. Requires API key from AMap.

**Sources:** [libs/chatchat-server/chatchat/settings.py:587-591]()

### Text to PromQL Tool

```yaml
text2promql:
  use: false
  prometheus_endpoint: "http://127.0.0.1:9090"
  username: ""
  password: ""
```

Converts natural language to Prometheus queries. Currently supports single Prometheus instances only.

**Sources:** [libs/chatchat-server/chatchat/settings.py:593-607]()

### URL Reader Tool

```yaml
url_reader:
  use: false
  timeout: "10000"
```

Reads and processes URL content using the Jina AI Reader service (https://r.jina.ai/). Requires good network connectivity.

**Sources:** [libs/chatchat-server/chatchat/settings.py:609-614]()

---

## prompt_settings.yaml

The `prompt_settings.yaml` file defines system prompts and model-specific templates. It corresponds to the `PromptSettings` class. All prompts use Jinja2 format except Agent prompts which use f-string format.

### Preprocess Model Prompts

Used for intent recognition to determine if tools are needed:

```yaml
preprocess_model:
  default: |
    你只要回复0 和 1 ,代表不需要使用工具。以下几种问题不需要使用工具:
    1. 需要联网查询的内容
    2. 需要计算的内容
    3. 需要查询实时性的内容
    如果我的输入满足这几种情况,返回1。其他输入,请你回复0,你只要返回一个数字
    这是我的问题:
```

**Sources:** [libs/chatchat-server/chatchat/settings.py:625-634]()

### LLM Model Prompts

Standard conversation prompts:

```yaml
llm_model:
  default: "{{input}}"
  with_history: |
    The following is a friendly conversation between a human and an AI.
    The AI is talkative and provides lots of specific details from its context.
    If the AI does not know the answer to a question, it truthfully says it does not know.

    Current conversation:
    {{history}}
    Human: {{input}}
    AI:
```

**Sources:** [libs/chatchat-server/chatchat/settings.py:637-648]()

### RAG Prompts

Used for knowledge base Q&A, file chat, and search engine results:

```yaml
rag:
  default: |
    【指令】根据已知信息,简洁和专业的来回答问题。如果无法从中得到答案,请说 "根据已知信息无法回答该问题",不允许在答案中添加编造成分,答案请使用中文。

    【已知信息】{{context}}

    【问题】{{question}}
  
  empty: |
    请你回答我的问题:
    {{question}}
```

**Sources:** [libs/chatchat-server/chatchat/settings.py:651-662]()

### Action Model Prompts

Agent prompts for tool calling. Each agent type has its own prompt structure:

#### Default Agent

```yaml
action_model:
  default:
    SYSTEM_PROMPT: "You are a helpful assistant"
```

**Sources:** [libs/chatchat-server/chatchat/settings.py:665-670]()

#### OpenAI Functions Agent

```yaml
openai-functions:
  SYSTEM_PROMPT: "You are a helpful assistant"
  HUMAN_MESSAGE: "{input}"
```

**Sources:** [libs/chatchat-server/chatchat/settings.py:671-678]()

#### GLM3 Agent

```yaml
glm3:
  SYSTEM_PROMPT: |
    Answer the following questions as best as you can. You have access to the following tools:
    {tools}
  HUMAN_MESSAGE: "Let's start! Human:{input}\n\n{agent_scratchpad}"
```

**Sources:** [libs/chatchat-server/chatchat/settings.py:679-683]()

#### Qwen Agent

```yaml
qwen:
  SYSTEM_PROMPT: |
    Answer the following questions as best you can. You have access to the following APIs:

    {tools}

    Use the following format:

    Question: the input question you must answer
    Thought: you should always think about what to do
    Action: the action to take, should be one of [{tool_names}]
    Action Input: the input to the action
    Observation: the result of the action
    ... (this Thought/Action/Action Input/Observation can be repeated zero or more times)
    Thought: I now know the final answer
    Final Answer: the final answer to the original input question

    Format the Action Input as a JSON object.

    Begin!

  HUMAN_MESSAGE: |
    Question: {input}

    {agent_scratchpad}
```

**Sources:** [libs/chatchat-server/chatchat/settings.py:685-703]()

#### Structured Chat Agent

```yaml
structured-chat-agent:
  SYSTEM_PROMPT: |
    Respond to the human as helpfully and accurately as possible. You have access to the following tools:

    {tools}

    Use a json blob to specify a tool by providing an action key (tool name) and an action_input key (tool input).

    Valid "action" values: "Final Answer" or {tool_names}

    Provide only ONE action per $JSON_BLOB, as shown:

    ```
    {{
      "action": $TOOL_NAME,
      "action_input": $INPUT
    }}
    ```

    Follow this format:

    Question: input question to answer
    Thought: consider previous and subsequent steps
    Action:
    ```
    $JSON_BLOB
    ```
    Observation: action result
    ... (repeat Thought/Action/Observation N times)
    Thought: I know what to respond
    Action:
    ```
    {{
      "action": "Final Answer",
      "action_input": "Final response to human"
    }}

    Begin! Reminder to ALWAYS respond with a valid json blob of a single action. Use tools if necessary. Respond directly if appropriate. Format is Action:```$JSON_BLOB```then Observation
  
  HUMAN_MESSAGE: |
    {input}

    {agent_scratchpad}
```

**Sources:** [libs/chatchat-server/chatchat/settings.py:704-727]()

#### Platform Agent

```yaml
platform-agent:
  SYSTEM_PROMPT: "You are a helpful assistant"
  HUMAN_MESSAGE: "{input}\n\n"
```

**Sources:** [libs/chatchat-server/chatchat/settings.py:728-735]()

#### Platform Knowledge Mode Agent

This is an extensive prompt (900+ lines) designed for MCP tool integration. Key sections include:

**Prompt Structure:**
```yaml
platform-knowledge-mode:
  SYSTEM_PROMPT: |
    You are ChatChat, a content manager...
    
    TOOL USE FORMATTING: (XML-style tags)
    <tool_name>
    <parameter1_name>value1</parameter1_name>
    </tool_name>
    
    TOOLS:
    {tools}
    
    MCP TOOLS:
    {mcp_tools}
    
    CRITICAL RULES:
    - All tool usage MUST follow specified structured format
    - All MCP tool usage MUST follow Output Structure rules
    - Required parameters MUST have actual content
    
  HUMAN_MESSAGE: |
    {input}
    
    {agent_scratchpad}
```

**MCP Tool Format:**
```xml
<use_mcp_tool>
<server_name>server name</server_name>
<tool_name>tool name</tool_name>
<arguments>
{
  "param1": "value1",
  "param2": "value2"
}
</arguments>
</use_mcp_tool>
```

The prompt emphasizes:
1. XML-style structured output for parsing
2. Strict enforcement of required parameters
3. MCP tool and resource access patterns
4. Iterative tool usage with thinking process

**Sources:** [libs/chatchat-server/chatchat/settings.py:736-927]()

---

## Configuration Hot Reload

All settings classes support automatic hot reload when configuration files are modified. The system uses file modification time (`mtime`) to detect changes.

```mermaid
graph LR
    ConfigFile["Configuration File<br/>(YAML)"]
    LazyLoadKey["_lazy_load_key()<br/>Check mtime"]
    CachedSettings["_cached_settings()<br/>LRU Cache"]
    SettingsInstance["Settings Instance"]
    
    ConfigFile -->|"File Modified"| LazyLoadKey
    LazyLoadKey -->|"Cache Key Changed"| CachedSettings
    CachedSettings -->|"Reload __init__()"| SettingsInstance
    
    ConfigFile -.->|"File Unchanged"| LazyLoadKey
    LazyLoadKey -.->|"Cache Hit"| CachedSettings
    CachedSettings -.->|"Return Cached"| SettingsInstance
```

**Implementation Details:**
- Cache key includes: `(SettingsClass, env_file_mtime, json_file_mtime, yaml_file_mtime, toml_file_mtime)`
- Cache size: 1 (LRU algorithm)
- Thread-safe: Yes
- Auto-reload can be disabled by setting `settings.auto_reload = False`

**Sources:** [libs/chatchat-server/chatchat/pydantic_settings_file.py:229-256]()

---

## Environment Variable Override

Configuration values can be overridden using environment variables. The priority order is:

1. **Init settings** (passed directly to constructor)
2. **Environment variables** (from `os.environ`)
3. **Dotenv files** (`.env` file)
4. **YAML/JSON/TOML files** (configuration files)

Environment variables follow the pattern `{PREFIX}_{FIELD_NAME}` where prefix is typically the class name in uppercase.

**Sources:** [libs/chatchat-server/chatchat/pydantic_settings_file.py:195-204]()

---

## Creating Custom Configuration Templates

The `BaseFileSettings` class provides methods to generate configuration templates:

```python
from chatchat.settings import Settings

# Generate YAML template
template = Settings.basic_settings.create_template_file(
    write_file=True,
    file_format="yaml"
)

# Generate JSON template
template = Settings.basic_settings.create_template_file(
    write_file="/path/to/config.json",
    file_format="json"
)
```

Templates include:
- Field descriptions as comments (YAML) or docstrings
- Default values
- Enum value options
- Nested model structures

**Sources:** [libs/chatchat-server/chatchat/pydantic_settings_file.py:206-226]()

---

## MCP Connection Configuration

While MCP connections can be configured through the database (see [MCP Integration](#4.4)), they can also be passed programmatically when creating agents:

```python
mcp_connections = {
    "math": {
        "command": "python",
        "args": ["/path/to/math_server.py"],
        "transport": "stdio",
        "env": {
            **os.environ,
            "PYTHONHASHSEED": "0",
        }
    },
    "playwright": {
        "command": "npx",
        "args": ["@playwright/mcp@latest"],
        "transport": "stdio"
    },
    "weather": {
        "url": "http://localhost:8000/sse",
        "transport": "sse",
        "headers": {},
        "timeout": 5,
        "sse_read_timeout": 300
    }
}
```

**Stdio Connection Fields:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `transport` | `str` | Yes | Must be `"stdio"` |
| `command` | `str` | Yes | Executable to run |
| `args` | `List[str]` | Yes | Command line arguments |
| `env` | `Dict[str, str]` | No | Environment variables |
| `encoding` | `str` | No | Text encoding (default: `"utf-8"`) |
| `encoding_error_handler` | `str` | No | Error handler (default: `"strict"`) |

**SSE Connection Fields:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `transport` | `str` | Yes | Must be `"sse"` |
| `url` | `str` | Yes | SSE endpoint URL |
| `headers` | `Dict[str, Any]` | No | HTTP headers |
| `timeout` | `float` | No | HTTP timeout (default: 5) |
| `sse_read_timeout` | `float` | No | SSE read timeout (default: 300) |

**Sources:** [libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/client.py:26-65](), [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:136-157](), [libs/chatchat-server/tests/integration_tests/mcp_platform_tools/test_mcp_platform_tools.py:37-98]()

---

## Configuration Validation

All settings classes use Pydantic validation. Invalid configuration values will raise `ValidationError` at initialization time with detailed error messages.

Common validation rules:
- Type checking (str, int, float, bool, List, Dict)
- Enum validation (Literal types)
- URL format validation
- Path existence checking
- Range constraints (min/max values)

**Sources:** [libs/chatchat-server/chatchat/pydantic_settings_file.py:167-173]()