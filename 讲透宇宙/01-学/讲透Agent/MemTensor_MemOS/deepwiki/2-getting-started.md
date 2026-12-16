<!-- source: DeepWiki mcp.deepwiki.com · repo MemTensor/MemOS · page 2 Getting Started · fetched 2026-11-13 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [assets/readme/memos-agent-ecosystem.png](assets/readme/memos-agent-ecosystem.png)
- [docker/.env.example](docker/.env.example)
- [docker/.env.example-full](docker/.env.example-full)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/requirements-full.txt](docker/requirements-full.txt)
- [docker/requirements.txt](docker/requirements.txt)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [src/memos/__init__.py](src/memos/__init__.py)
- [tests/api/test_search_pipeline_hooks.py](tests/api/test_search_pipeline_hooks.py)
- [tests/memories/textual/test_tree_retriever.py](tests/memories/textual/test_tree_retriever.py)
- [tests/memories/textual/test_tree_searcher.py](tests/memories/textual/test_tree_searcher.py)

</details>



This page provides an overview of how to get started with MemOS, covering deployment options, system architecture, and initial setup steps. For detailed installation instructions, see [Installation](#2.1). For hands-on tutorials with code examples, see [Configuration Quick Start](#2.2) and [Your First Memory Operation](#2.3).

---

## Deployment Options

MemOS supports two primary deployment modes to cater to different infrastructure needs:

| Deployment Mode | Description | Best For | Authentication |
|-----------------|-------------|----------|----------------|
| **Cloud API** | Hosted service at `https://memos.memtensor.cn/api/openmem/v1` | Quick evaluation, production use without infrastructure management | API key via `Token` header [README.md:127-132]() |
| **Self-Hosted** | Local or private infrastructure deployment | Teams requiring full control, data privacy, and custom LLM backends | Optional (configurable) |
| **Local Plugin** | 100% on-device memory with persistent SQLite | DeepSeek Harness, Hermes, or OpenClaw users | None (Local-first) [README.md:62-69]() |

**Cloud API** requires only an API key obtained from the [MemOS dashboard](https://memos-dashboard.openmem.net/). 

**Self-Hosted** deployment runs the full stack locally using Docker [docker/Dockerfile:1-35]() or direct Python execution. The system is exposed via a `memos` CLI entry point [pyproject.toml:64-64](). Configuration is managed through environment variables in `.env` files [docker/.env.example:1-49]().

Sources: [docker/.env.example:1-49](), [pyproject.toml:54-64](), [docker/Dockerfile:1-35](), [README.md:106-114]()

---

## System Components

When deploying MemOS self-hosted, the following components interact to provide the memory operating system functionality:

Title: MemOS Component Interaction and Code Mapping
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        User["User_Query"]
        Memory["New_Memory_Content"]
    end

    subgraph "Code_Entity_Space_Application"
        API["FastAPI_Server<br/>memos.api.server_api:app<br/>Port: 8000"]
        MOS["MOS_Core<br/>memos.mem_os.main:MOS"]
        Scheduler["GeneralScheduler<br/>memos.mem_scheduler.general_scheduler:GeneralScheduler"]
    end
    
    subgraph "Code_Entity_Space_Storage"
        Neo4j["Neo4jGraphDB<br/>memos.graph_dbs.neo4j"]
        Qdrant["Qdrant_Client<br/>(Similarity_Search)"]
    end
    
    subgraph "External_AI_Services"
        LLM["LLM_Provider<br/>(OpenAI/Ollama/vLLM)"]
        Embedder["Embedder_Factory<br/>memos.embedders.factory"]
    end
    
    User --> API
    Memory --> API
    API --> MOS
    API --> Scheduler
    MOS --> Neo4j
    MOS --> Qdrant
    MOS --> LLM
    MOS --> Embedder
    
    Scheduler -->|"Redis_Streams"| MOS
```

**Core Components (Required):**
- **MemOS API**: FastAPI application handling REST endpoints such as `/product/add` and `/product/search` [docker/Dockerfile:35]().
- **Neo4j**: Graph database storing hierarchical memory structures (e.g., `TreeTextualMemory`) and knowledge graphs [docker/.env.example:33-41](), [pyproject.toml:75-78]().
- **Qdrant**: Vector database for similarity search and high-dimensional embeddings [docker/docker-compose.yml:49-62]().

**Optional Components:**
- **Redis**: Message queue for async task processing via `GeneralScheduler` [pyproject.toml:81-84](), [docker/.env.example:44]().
- **Milvus**: Alternative vector store specifically used for `PreferenceTextMemory` [pyproject.toml:101-105]().

Sources: [src/memos/__init__.py:1-20](), [docker/docker-compose.yml:1-71](), [docker/.env.example:1-49](), [pyproject.toml:38-116]()

---

## Prerequisites

### For Cloud API Deployment

- **Python**: 3.10 or higher [pyproject.toml:11]().
- **API Key**: Obtained from [MemOS Dashboard](https://memos-dashboard.openmem.net/).
- **Dependencies**: Basic `openai` and `requests` libraries [pyproject.toml:39]().

### For Self-Hosted Deployment

**Docker Method (Recommended):**
- Docker Engine 20.10+
- Docker Compose 2.0+ [docker/docker-compose.yml:1-71]()

**Direct Python Method:**
- Python 3.10 to 3.13 [pyproject.toml:31-34]().
- Neo4j 5.x (Community or Enterprise) [pyproject.toml:120]().
- Qdrant or Milvus running and accessible [docker/docker-compose.yml:49-62]().
- Core dependencies including `fastapi`, `openai`, and `sqlalchemy` [pyproject.toml:39-44]().

Sources: [pyproject.toml:11-52](), [docker/requirements.txt:1-127](), [docker/docker-compose.yml:1-71]()

---

## Configuration Overview

MemOS configuration follows a hierarchical precedence model. System-level settings are defined in `MOSConfig` and cube-level settings in `GeneralMemCubeConfig` [src/memos/__init__.py:3-4]().

Title: Configuration Precedence and Code Mapping
```mermaid
flowchart LR
    subgraph "Input_Sources"
        EnvFile[".env_File<br/>docker/.env.example"]
        EnvVars["Environment_Variables"]
    end

    subgraph "Config_Entities"
        MOSConfig["memos.configs.mem_os:MOSConfig"]
        CubeConfig["memos.configs.mem_cube:GeneralMemCubeConfig"]
    end
    
    EnvFile --> MOSConfig
    EnvVars --> MOSConfig
    
    MOSConfig --> LLMFactory["memos.llms.factory:LLMFactory"]
    MOSConfig --> GraphFactory["memos.graph_dbs.factory:GraphStoreFactory"]
    MOSConfig --> EmbedFactory["memos.embedders.factory:EmbedderFactory"]
    MOSConfig --> SchedFactory["memos.mem_scheduler.scheduler_factory:SchedulerFactory"]
    
    style MOSConfig stroke-width:2px
```

**Key Configuration Categories:**

| Category | Environment Variables | Purpose |
|----------|----------------------|---------|
| **LLM Services** | `OPENAI_API_KEY`, `MOS_CHAT_MODEL` | Main dialogue and memory reasoning [docker/.env.example:5-10]() |
| **Embeddings** | `MOS_EMBEDDER_BACKEND`, `MOS_EMBEDDER_MODEL` | Vector generation for retrieval [docker/.env.example:21-29]() |
| **Graph DB** | `NEO4J_URI`, `NEO4J_USER`, `NEO4J_PASSWORD` | Memory graph storage backend [docker/.env.example:33-40]() |
| **Scheduler** | `DEFAULT_USE_REDIS_QUEUE` | Async ingestion settings [docker/.env.example:44]() |

Sources: [docker/.env.example:1-49](), [src/memos/__init__.py:3-5](), [pyproject.toml:38-52]()

---

## Setup Workflow

1. **Clone Repository**: `git clone https://github.com/MemTensor/MemOS.git`
2. **Install Dependencies**: `pip install -r ./docker/requirements.txt` [docker/requirements.txt:1-127]()
3. **Configure Environment**: Copy `docker/.env.example` to `.env` and set required variables [docker/.env.example:1-49]()
4. **Launch Services**: Run `docker compose up` from the `docker/` directory to start MemOS API, Neo4j, and Qdrant [docker/docker-compose.yml:1-71]()
5. **Verify Deployment**: Access the auto-generated API documentation at `http://localhost:8000/docs` [docker/Dockerfile:35]().

For detailed installation instructions, see [Installation](#2.1).

Sources: [docker/requirements.txt:1-127](), [docker/.env.example:1-49](), [docker/docker-compose.yml:1-71]()

---

## Basic Usage Patterns

### Using the Python SDK Directly

For programmatic usage within Python applications, the `MOS` class serves as the primary entry point [src/memos/__init__.py:7]().

```python
from memos import MOS, MOSConfig, GeneralMemCubeConfig

# Initialize MOS instance
config = MOSConfig()
mos = MOS(config=config)

# Create or load a memory cube
cube_config = GeneralMemCubeConfig(
    mem_cube_id="my-cube",
    owner_id="alice"
)
# Cube management and memory operations follow
```

The main classes exported from the package [src/memos/__init__.py:12-20]() are:
- `MOS`: Main memory operating system interface [src/memos/mem_os/main.py]().
- `MOSConfig`: System-level configuration.
- `GeneralMemCube`: Memory cube container for isolated knowledge [src/memos/mem_cube/general.py]().
- `GeneralMemCubeConfig`: Cube-level configuration.
- `GeneralScheduler`: Async task scheduler for background ingestion [src/memos/mem_scheduler/general_scheduler.py]().

For comprehensive usage examples, see [Your First Memory Operation](#2.3).

Sources: [src/memos/__init__.py:1-20](), [README.md:191-196]()

---

## Common Setup Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| **Neo4j connection refused** | Neo4j not started or wrong URI | Verify `NEO4J_URI` in `.env` matches the Bolt port (default 7687) [docker/.env.example:37]() |
| **LLM API errors** | Invalid API key or base URL | Verify `OPENAI_API_KEY` and `OPENAI_API_BASE` [docker/.env.example:6-8]() |
| **Import errors** | Missing optional dependencies | Run `pip install MemoryOS[all]` to include specialized drivers [pyproject.toml:118-145]() |
| **Task queue not moving** | Redis not configured | Set `DEFAULT_USE_REDIS_QUEUE=false` for sync mode if Redis is absent [docker/.env.example:44]() |

Sources: [docker/.env.example:1-49](), [pyproject.toml:69-145]()

---

