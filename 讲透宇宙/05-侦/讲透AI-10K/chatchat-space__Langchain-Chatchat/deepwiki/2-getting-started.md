<!-- source: DeepWiki mcp.deepwiki.com · repo chatchat-space/Langchain-Chatchat · page 2 Getting Started · fetched 2026-11-19 -->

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

