<!-- source: DeepWiki mcp.deepwiki.com · repo agiresearch/AIOS · page 4 Configuration and Deployment · fetched 2026-11-16 -->

# Configuration and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aios/config/config.yaml.example](aios/config/config.yaml.example)
- [aios/config/config_manager.py](aios/config/config_manager.py)
- [aios/llm_core/local.py](aios/llm_core/local.py)
- [runtime/launch_kernel.sh](runtime/launch_kernel.sh)
- [tests/modules/llm/ollama/test_dynamic_registration_pbt.py](tests/modules/llm/ollama/test_dynamic_registration_pbt.py)

</details>



This document covers the configuration management system and deployment strategies for AIOS. It explains how to configure API keys, LLM backends, and system parameters, as well as how to deploy AIOS in various modes (local, remote, and virtualized). For information about using the CLI commands interactively, see [CLI Commands](#4.4). For details on LLM backend configuration, see [LLM Backends](#3.1.1).

## Purpose and Scope

This page documents:
- The configuration system architecture (`ConfigManager`, `config.yaml`, `.env` files)
- Supported deployment modes (Local Kernel, Remote Kernel, Remote Kernel Dev, Personal Remote Kernel, Personal Remote Virtual Kernel)
- Installation procedures using `install.sh`
- Configuration refresh mechanisms
- Environment variable management

---

## Configuration Architecture

### ConfigManager Singleton

The AIOS configuration system is centralized through the `ConfigManager` class, which implements a singleton pattern to ensure consistent configuration access across all components.

```mermaid
graph TB
    subgraph "Configuration Sources"
        ConfigYAML["config.yaml<br/>/aios/config/config.yaml"]
        EnvFile[".env<br/>~/.aios-1/.env"]
        EnvVars["Environment Variables<br/>OPENAI_API_KEY, etc."]
    end
    
    subgraph "ConfigManager Singleton"
        CMInstance["ConfigManager<br/>config_manager.py:5-35"]
        LoadMethod["load_config()<br/>config_manager.py:50-61"]
        SaveMethod["save_config()<br/>config_manager.py:63-68"]
        RefreshMethod["refresh()<br/>config_manager.py:103-107"]
        GetAPIKey["get_api_key(provider)<br/>config_manager.py:109-150"]
        GetLLMsConfig["get_llms_config()<br/>config_manager.py:152-163"]
        GetStorageConfig["get_storage_config()<br/>config_manager.py:174-185"]
        GetMemoryConfig["get_memory_config()<br/>config_manager.py:187-198"]
        GetToolConfig["get_tool_config()<br/>config_manager.py:200-211"]
    end
    
    subgraph "Component Consumers"
        LLMAdapter["LLM Adapter"]
        MemoryMgr["Memory Manager"]
        StorageMgr["Storage Manager"]
        ToolMgr["Tool Manager"]
        Scheduler["Scheduler"]
    end
    
    ConfigYAML -->|Primary Source| LoadMethod
    EnvFile -->|Fallback| GetAPIKey
    EnvVars -->|Fallback| GetAPIKey
    
    LoadMethod --> CMInstance
    CMInstance --> GetAPIKey
    CMInstance --> GetLLMsConfig
    CMInstance --> GetStorageConfig
    CMInstance --> GetMemoryConfig
    CMInstance --> GetToolConfig
    
    RefreshMethod -->|Reloads| LoadMethod
    SaveMethod -->|Writes| ConfigYAML
    
    GetLLMsConfig --> LLMAdapter
    GetMemoryConfig --> MemoryMgr
    GetStorageConfig --> StorageMgr
    GetToolConfig --> ToolMgr
```

**Sources:** [aios/config/config_manager.py:1-211](), [aios/config/config.yaml.example:1-116]()

### Configuration File Structure

The primary configuration file is `config.yaml`, which contains hierarchical configuration for all AIOS subsystems. A template is provided in `config.yaml.example`.

| Section | Purpose | Key Fields |
|---------|---------|------------|
| `api_keys` | API credentials for LLM providers | `openai`, `gemini`, `groq`, `anthropic`, `huggingface` |
| `llms` | LLM model configurations | `models[]`, `router`, `log_mode`, `use_context_manager` |
| `llms.models[]` | Individual model configurations | `name`, `backend`, `hostname`, `max_gpu_memory`, `eval_device` |
| `llms.router` | Routing strategy settings | `strategy` (e.g., "sequential"), `bootstrap_url` |
| `memory` | Memory manager settings | `provider` ("in-house", "mem0", "zep"), `auto_extract`, `auto_inject` |
| `storage` | Storage manager settings | `root_dir`, `use_vector_db` |
| `scheduler` | Scheduler settings | `log_mode` |
| `agent_factory` | Agent factory settings | `max_workers`, `log_mode` |
| `server` | Server network settings | `host`, `port` |

**Sources:** [aios/config/config.yaml.example:1-116](), [aios/config/config_manager.py:152-211]()

### Configuration Loading Priority

The `ConfigManager` follows a specific priority order when loading configuration values, particularly for API keys.

```mermaid
graph TD
    Request["get_api_key(provider)"]
    
    CheckConfig{"config.yaml<br/>api_keys[provider]<br/>exists?"}
    
    CheckEnv{"Environment variable<br/>exists?"}
    
    ReturnConfig["Return value from<br/>config.yaml"]
    ReturnEnv["Return value from<br/>environment variable"]
    ReturnNone["Return None"]
    
    Request --> CheckConfig
    CheckConfig -->|Yes| ReturnConfig
    CheckConfig -->|No| CheckEnv
    CheckEnv -->|Yes| ReturnEnv
    CheckEnv -->|No| ReturnNone
```

The environment variable mapping for API keys as defined in `ConfigManager`:

| Provider | Config Key | Environment Variable |
|----------|-----------|---------------------|
| OpenAI | `api_keys.openai` | `OPENAI_API_KEY` |
| Gemini | `api_keys.gemini` | `GEMINI_API_KEY` |
| Groq | `api_keys.groq` | `GROQ_API_KEY` |
| Anthropic | `api_keys.anthropic` | `ANTHROPIC_API_KEY` |
| HuggingFace | `api_keys.huggingface.auth_token` | `HF_AUTH_TOKEN` |

**Sources:** [aios/config/config_manager.py:109-150](), [aios/config/config.yaml.example:4-11]()

---

## Deployment Modes

AIOS supports multiple deployment architectures to accommodate different use cases, from single-machine development to distributed production environments.

### Mode 1: Local Kernel Mode (Ollama/Local HF)

In this mode, AIOS runs on a single machine, often utilizing local inference engines like Ollama.

```mermaid
graph TB
    subgraph "Single Machine"
        subgraph "AIOS Kernel"
            Launch["runtime.launch"]
            Adapter["LLMAdapter"]
        end
        
        subgraph "Local Backends"
            Ollama["OllamaBackend<br/>local.py:237"]
            HFLocal["HfLocalBackend<br/>local.py:8"]
        end
    end
    
    Launch --> Adapter
    Adapter --> Ollama
    Adapter --> HFLocal
```

**Sources:** [aios/llm_core/local.py:8-237](), [aios/config/config.yaml.example:34-48]()

### Mode 2: Inference Server Mode (vLLM)

This mode utilizes a dedicated high-performance inference server like vLLM, which AIOS communicates with via HTTP.

```mermaid
graph LR
    subgraph "AIOS Machine"
        VLLMBackend["VLLMLocalBackend<br/>local.py:123"]
    end
    
    subgraph "Inference Server"
        VLLMServer["vLLM Serve<br/>Port 8091"]
    end
    
    VLLMBackend -->|"HTTP/JSON"| VLLMServer
```

**Sources:** [aios/llm_core/local.py:123-165](), [aios/config/config.yaml.example:49-56]()

---

## Installation System

### Installation Script

The `install.sh` script automates the creation of the AIOS environment.

1. **Virtual Environment**: Creates a dedicated `venv` in the installation directory.
2. **Dependency Management**: Installs required packages.
3. **Environment Setup**: Configures the `ENV_FILE` (typically `.env`) and `PID_FILE`.

**Sources:** [install/install.sh:1-470]()

---

## CLI Command System

The `aios` CLI provides a unified interface for managing the kernel lifecycle and configuration.

| Command | Implementation Site | Description |
|---------|---------------------|-------------|
| `start` | `install.sh:100-119` | Launches the kernel via `runtime.launch`. |
| `stop` | `install.sh:121-130` | Terminates the process found in `PID_FILE`. |
| `restart` | `install.sh:132-136` | Executes stop followed by start. |
| `update` | `install.sh:138-193` | Pulls latest code and updates dependencies. |
| `env add` | `install.sh:213-244` | Adds API keys to the `.env` file. |
| `refresh` | `install.sh:293-304` | Triggers the `/core/refresh` endpoint to reload `config.yaml`. |

**Sources:** [install/install.sh:100-366]()

---

## LLM Backend Configuration

### Backend Initialization Flow

When the kernel starts, the `LLMAdapter` initializes backends based on `config.yaml`.

```mermaid
graph TD
    GetConfig["config.get_llms_config()"]
    
    subgraph "Initialization"
        InitOllama["OllamaBackend<br/>local.py:237"]
        InitVLLM["VLLMLocalBackend<br/>local.py:123"]
        InitHF["HfLocalBackend<br/>local.py:8"]
    end
    
    GetConfig --> InitOllama
    GetConfig --> InitVLLM
    GetConfig --> InitHF
```

### Dynamic Registration (Ollama)

AIOS supports dynamic registration of Ollama models that are available on the local server but not explicitly listed in `config.yaml`. This is handled by `_dynamic_register_ollama_model` which queries the Ollama `/api/tags` endpoint.

**Sources:** [tests/modules/llm/ollama/test_dynamic_registration_pbt.py:8-13](), [aios/llm_core/local.py:237-302]()

### HuggingFace Local Backend

The `HfLocalBackend` can load models locally using `transformers` or connect to a remote HuggingFace inference endpoint if a `hostname` is provided.

**Sources:** [aios/llm_core/local.py:8-48]()

---

