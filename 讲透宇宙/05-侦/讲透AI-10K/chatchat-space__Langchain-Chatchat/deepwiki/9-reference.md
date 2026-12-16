<!-- source: DeepWiki mcp.deepwiki.com · repo chatchat-space/Langchain-Chatchat · page 9 Reference · fetched 2026-11-19 -->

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

