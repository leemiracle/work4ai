<!-- source: DeepWiki mcp.deepwiki.com · repo MemTensor/MemOS · page 7 Configuration System · fetched 2026-11-18 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/basic_modules/llm.py](examples/basic_modules/llm.py)
- [examples/basic_modules/neo4j_example.py](examples/basic_modules/neo4j_example.py)
- [src/memos/api/config.py](src/memos/api/config.py)
- [src/memos/configs/graph_db.py](src/memos/configs/graph_db.py)
- [src/memos/configs/llm.py](src/memos/configs/llm.py)
- [src/memos/graph_dbs/base.py](src/memos/graph_dbs/base.py)
- [src/memos/graph_dbs/factory.py](src/memos/graph_dbs/factory.py)
- [src/memos/graph_dbs/neo4j.py](src/memos/graph_dbs/neo4j.py)
- [src/memos/graph_dbs/neo4j_community.py](src/memos/graph_dbs/neo4j_community.py)
- [src/memos/graph_dbs/polardb.py](src/memos/graph_dbs/polardb.py)
- [src/memos/llms/factory.py](src/memos/llms/factory.py)
- [src/memos/llms/minimax.py](src/memos/llms/minimax.py)
- [src/memos/llms/openai.py](src/memos/llms/openai.py)
- [tests/configs/test_llm.py](tests/configs/test_llm.py)
- [tests/graph_dbs/graph_dbs.py](tests/graph_dbs/graph_dbs.py)
- [tests/llms/test_enable_thinking.py](tests/llms/test_enable_thinking.py)
- [tests/llms/test_minimax.py](tests/llms/test_minimax.py)

</details>



## Purpose and Scope

The Configuration System provides centralized management of all runtime settings and service credentials in MemOS. It handles configuration from multiple sources including environment variables, `.env` files, and dynamic configuration servers (Nacos), ensuring consistent access to settings across the application.

This page covers the configuration infrastructure, loading mechanisms, and component-specific configuration schemas. 

*   For details on `APIConfig` and dynamic updates, see [System Configuration](#7.1).
*   For details on LLM and embedding service integration, see [LLM and Embedder Configuration](#7.2).
*   For details on backend storage and retrieval settings, see [Backend Configuration](#7.3).

**Sources:** [src/memos/api/config.py:1-258]()

---

## Configuration Architecture Overview

The configuration system is organized into three layers: configuration sources, the central configuration access layer (`APIConfig`), and component-specific configuration factories.

### Configuration Flow: Natural Language to Code Entities

The following diagram illustrates how high-level configuration concepts map to specific code entities, managers, and factories.

**Configuration Mapping Diagram**
```mermaid
graph TB
    subgraph "Natural Language Space (Concepts)"
        Env["Environment Variables"]
        DynConfig["Dynamic Config (Nacos)"]
        LLMSettings["LLM & Model Settings"]
        StorageSettings["Database & Vector Settings"]
    end
    
    subgraph "Code Entity Space (Implementation)"
        ConfigPy["src/memos/api/config.py"]
        NacosMgr["NacosConfigManager"]
        LLMFactory["LLMConfigFactory"]
        GraphDBFactory["GraphDBConfigFactory"]
        ConfigBuilders["config_builders.py"]
    end
    
    Env -.->|Parsed by| ConfigPy
    DynConfig -.->|Managed by| NacosMgr
    LLMSettings -.->|Instantiated by| LLMFactory
    StorageSettings -.->|Instantiated by| GraphDBFactory
    
    NacosMgr -->|Updates| os_environ["os.environ"]
    ConfigPy -->|Data Source| ConfigBuilders
    ConfigBuilders -->|Validates| LLMFactory
    ConfigBuilders -->|Validates| GraphDBFactory
```

**Sources:** [src/memos/api/config.py:25-258](), [src/memos/configs/llm.py:154-185](), [src/memos/graph_dbs/factory.py:1-27]()

---

## Configuration Components

### System Configuration
The core of the system relies on `APIConfig` and `NacosConfigManager`. `APIConfig` acts as a static provider for environment-based settings, while `NacosConfigManager` enables real-time configuration watching and synchronization.

*   **`APIConfig`**: Provides standardized access to LLM, database, and scheduler settings via methods like `get_openai_config` or `get_neo4j_config`.
*   **`NacosConfigManager`**: Implements a watch loop `start_watch_if_enabled` [src/memos/api/config.py:179-195]() to poll Nacos servers and update `os.environ` dynamically using `_update_env_from_dict` [src/memos/api/config.py:31-60](). It supports type inference for booleans, integers, and floats during property parsing [src/memos/api/config.py:114-143]().

For details, see [System Configuration](#7.1).

### LLM and Embedder Configuration
MemOS utilizes a factory pattern to manage diverse AI backends. `LLMConfigFactory` translates raw configuration dictionaries into typed objects for OpenAI, vLLM, Ollama, Azure, DeepSeek, and MiniMax.

**LLM Configuration Mapping**
```mermaid
graph LR
    subgraph "Code Entities (Backends)"
        OAI["OpenAILLMConfig"]
        VLLM["VLLMLLMConfig"]
        OLL["OllamaLLMConfig"]
        AZ["AzureLLMConfig"]
        DS["DeepSeekLLMConfig"]
        MM["MinimaxLLMConfig"]
    end
    
    subgraph "Factory Logic"
        Factory["LLMConfigFactory<br/>src/memos/configs/llm.py"]
    end
    
    Factory -->|backend='openai'| OAI
    Factory -->|backend='vllm'| VLLM
    Factory -->|backend='ollama'| OLL
    Factory -->|backend='azure'| AZ
    Factory -->|backend='deepseek'| DS
    Factory -->|backend='minimax'| MM
```

*   **Thinking Support**: Modern models (e.g., DeepSeek-R1) are supported via the `enable_thinking` field in `OpenAILLMConfig` [src/memos/configs/llm.py:31-35]() and `AzureLLMConfig` [src/memos/configs/llm.py:100-104]().
*   **Backup Clients**: Primary LLM failures can trigger fallback to a secondary provider if `backup_client` is enabled in the configuration [src/memos/configs/llm.py:36-51]().

For details, see [LLM and Embedder Configuration](#7.2).

### Backend Configuration
Storage and retrieval behavior is governed by specific configuration schemas for Graph Databases (Neo4j, PolarDB, PostgreSQL) and Vector Stores.

*   **Graph Databases**: `GraphStoreFactory` creates instances based on the `backend` key [src/memos/graph_dbs/factory.py:14-19](). 
*   **Neo4j Multi-Tenancy**: Supports `use_multi_db` for physical isolation or `user_name` for logical isolation in shared databases [src/memos/configs/graph_db.py:47-70]().
*   **Neo4j Community**: Explicitly requires an external vector database configuration via `vec_config` because the Community edition lacks native vector indexes [src/memos/configs/graph_db.py:83-96]().
*   **PolarDB Integration**: `PolarDBGraphDB` utilizes the Apache AGE extension and supports advanced connection pool settings like `warm_up_on_startup_by_full` to reduce initial query latency [src/memos/configs/graph_db.py:167-173]().

For details, see [Backend Configuration](#7.3).

---

## Configuration Factories and Validation

MemOS uses Pydantic-based factories to ensure that configuration data is valid before components are initialized.

| Factory | Responsibility | Key File |
|---------|----------------|----------|
| `LLMConfigFactory` | Validates backend types and model parameters | [src/memos/configs/llm.py:154-185]() |
| `GraphDBConfigFactory` | Configures Neo4j, PolarDB, or PostgreSQL connections | [src/memos/configs/graph_db.py:9-210]() |
| `EmbedderConfigFactory` | Manages local vs. API-based embedding models | [examples/basic_modules/neo4j_example.py:25-37]() |

**Validation Example:**
The `LLMConfigFactory` uses a `backend_to_class` mapping to resolve the correct configuration model at runtime [src/memos/configs/llm.py:160-171](), ensuring required fields like `model_name_or_path` are present [src/memos/configs/llm.py:11]().

**Sources:** [src/memos/configs/llm.py:154-185](), [src/memos/configs/graph_db.py:1-210]()

---

## Usage in Component Initialization

Configuration is typically loaded from environment variables (often using `dotenv` [src/memos/api/config.py:26]()) and passed to factory methods. For example, the `GraphStoreFactory` takes a `GraphDBConfigFactory` to instantiate the appropriate database driver [src/memos/graph_dbs/factory.py:21-27]().

```python
# Initialization Pattern in examples
config = GraphDBConfigFactory(
    backend="neo4j",
    config={
        "uri": NEO4J_URI,
        "user": NEO4J_USER,
        "password": NEO4J_PASSWORD,
        "db_name": db_name,
        "use_multi_db": True,
    },
)
graph = GraphStoreFactory.from_config(config)
```

**Sources:** [examples/basic_modules/neo4j_example.py:64-78](), [src/memos/graph_dbs/factory.py:11-27](), [src/memos/llms/openai.py:33-51]()

---

