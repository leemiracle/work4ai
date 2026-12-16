<!-- source: DeepWiki mcp.deepwiki.com · repo agiresearch/AIOS · extra page LLM Backends · fetched 2026-11-16 -->

# LLM Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aios/config/config_manager.py](aios/config/config_manager.py)
- [aios/llm_core/adapter.py](aios/llm_core/adapter.py)
- [aios/llm_core/local.py](aios/llm_core/local.py)
- [runtime/launch_kernel.sh](runtime/launch_kernel.sh)

</details>



## Purpose and Scope

This document describes the LLM backend infrastructure in AIOS, covering all supported LLM providers and their configuration. LLM backends are the actual model execution engines that process agent requests. AIOS supports multiple backend types: cloud API services (OpenAI, Gemini, Anthropic, etc.) and local/self-hosted models (HuggingFace, Ollama, vLLM).

For information about how requests are routed between backends, see [Routing Strategies](3.1.2). For context management during LLM generation, see [Context Management for LLMs](3.1.3).

## Backend Architecture Overview

The `LLMAdapter` class [aios/llm_core/adapter.py:60-90]() serves as the unified interface to all backend types. It abstracts away the differences between cloud APIs and local models, providing a consistent interface for the scheduler and agents.

Title: LLM Backend Architecture
```mermaid
graph TB
    subgraph "Configuration Layer"
        ConfigYAML["config.yaml<br/>llms.models[]"]
        EnvVars[".env<br/>API Keys"]
        ConfigMgr["ConfigManager<br/>aios/config/config_manager.py"]
    end
    
    subgraph "Adapter Layer"
        LLMAdapter["LLMAdapter<br/>aios/llm_core/adapter.py"]
        LLMConfig["LLMConfig<br/>aios/llm_core/adapter.py"]
        InitMethod["_initialize_llms()<br/>_initialize_single_llm()"]
    end
    
    subgraph "Cloud Backends via litellm"
        OpenAI["OpenAI API<br/>litellm.completion()"]
        Gemini["Gemini API<br/>litellm.completion()"]
        Anthropic["Anthropic API<br/>litellm.completion()"]
        Groq["Groq API<br/>litellm.completion()"]
    end
    
    subgraph "Local Backends"
        HfLocal["HfLocalBackend<br/>aios/llm_core/local.py"]
        Ollama["OllamaBackend<br/>aios/llm_core/local.py"]
        vLLM["VLLMLocalBackend<br/>aios/llm_core/local.py"]
    end
    
    ConfigYAML --> ConfigMgr
    EnvVars --> ConfigMgr
    ConfigMgr --> LLMAdapter
    LLMAdapter --> InitMethod
    InitMethod --> LLMConfig
    
    LLMAdapter -->|"litellm string"| OpenAI
    LLMAdapter -->|"litellm string"| Gemini
    LLMAdapter -->|"litellm string"| Anthropic
    LLMAdapter -->|"litellm string"| Groq
    
    LLMAdapter -->|"HfLocalBackend instance"| HfLocal
    LLMAdapter -->|"OpenAI client (via adapter)"| Ollama
    LLMAdapter -->|"OpenAI client (via adapter)"| vLLM
```

**Sources:** [aios/llm_core/adapter.py:60-275](), [aios/config/config_manager.py:5-23](), [aios/llm_core/local.py:8-12]()

## Supported Backend Types

### Cloud API Backends

Cloud backends use the `litellm` library to provide a unified interface. The `LLMAdapter` stores these as model identifier strings prefixed with the provider name [aios/llm_core/adapter.py:243-270]().

| Provider | `backend` value | Model String Stored | Required API Key |
|----------|----------------|---------------------|------------------|
| OpenAI | `openai` | `openai/{model-name}` | `OPENAI_API_KEY` |
| Gemini | `gemini` | `gemini/{model-name}` | `GEMINI_API_KEY` |
| Anthropic | `anthropic` | `anthropic/{model-name}` | `ANTHROPIC_API_KEY` |
| Groq | `groq` | `groq/{model-name}` | `GROQ_API_KEY` |
| Novita | `novita` | `novita/{model-name}` | `NOVITA_API_KEY` |

During initialization, `_initialize_single_llm()` [aios/llm_core/adapter.py:209-274]() routes to the correct path based on the `backend` value.

Title: Backend Dispatch Logic in _initialize_single_llm
```mermaid
graph TB
    Start["_initialize_single_llm(config: LLMConfig)"]
    CheckBackend{"config.backend"}
    
    subgraph "HuggingFace Path"
        CreateHF["HfLocalBackend(model_name, max_gpu_memory, eval_device)"]
    end
    
    subgraph "OpenAI-Compatible Path (vllm/sglang)"
        CheckHostname{"config.hostname set?"}
        CreateOAI["OpenAI(base_url=config.hostname)"]
    end
    
    subgraph "LiteLLM Path (openai/gemini/etc)"
        BuildString["Return backend + '/' + config.name"]
    end
    
    Start --> CheckBackend
    CheckBackend -->|"huggingface"| CreateHF
    CheckBackend -->|"vllm"| CheckHostname
    CheckBackend -->|"openai/gemini/..."| BuildString
    
    CheckHostname -->|Yes| CreateOAI
    CreateOAI --> ReturnModel["Return model identifier"]
    CreateHF --> ReturnModel
    BuildString --> ReturnModel
```

**Sources:** [aios/llm_core/adapter.py:209-274](), [aios/llm_core/adapter.py:145-161]()

### Local and Self-Hosted Backends

#### HuggingFace Local Backend (`HfLocalBackend`)

`HfLocalBackend` [aios/llm_core/local.py:8-122]() loads models using `transformers`.

- **Model Loading:** Uses `AutoModelForCausalLM.from_pretrained()` with `device_map="auto"` [aios/llm_core/local.py:38-42]().
- **Tokenization:** Uses `AutoTokenizer` and sets a default chat template [aios/llm_core/local.py:43-47]().
- **Inference:** Supports local `generate()` [aios/llm_core/local.py:68-121]() and remote `inference_online()` [aios/llm_core/local.py:49-66]().

**Sources:** [aios/llm_core/local.py:8-122]()

#### vLLM Local Backend (`VLLMLocalBackend`)

`VLLMLocalBackend` [aios/llm_core/local.py:123-235]() provides an interface for high-throughput inference.

- **Initialization:** Can initialize a local `vllm.LLM` instance [aios/llm_core/local.py:170-173]() or connect to a hosted instance via `hostname`.
- **Note:** In the `LLMAdapter`, `vllm` backends with a `hostname` are initialized as `openai.OpenAI` clients for compatibility [aios/llm_core/adapter.py:232-241]().

**Sources:** [aios/llm_core/local.py:123-235](), [aios/llm_core/adapter.py:232-241]()

#### Ollama Backend (`OllamaBackend`)

`OllamaBackend` [aios/llm_core/local.py:237-302]() handles requests to local Ollama servers.

- **Protocol:** Uses the OpenAI-compatible endpoint of Ollama if a `hostname` is provided [aios/llm_core/local.py:257-261]().
- **Fallback:** The `LLMAdapter` often treats `ollama` as a LiteLLM provider [aios/llm_core/adapter.py:243-270]().

**Sources:** [aios/llm_core/local.py:237-302](), [aios/llm_core/adapter.py:243-270]()

## Backend Initialization Process

Title: LLMAdapter Initialization Sequence
```mermaid
sequenceDiagram
    participant CM as ConfigManager
    participant LA as LLMAdapter
    participant SAK as _setup_api_keys()
    participant ILLM as _initialize_llms()
    participant ISLLM as _initialize_single_llm()

    LA->>SAK: Initialize API keys
    SAK->>CM: get_api_key(provider)
    CM-->>SAK: return key
    SAK->>SAK: Set os.environ[ENV_VAR]

    LA->>ILLM: Start loop over configs
    loop for each config
        ILLM->>ISLLM: _initialize_single_llm(config)
        ISLLM-->>ILLM: return backend_instance
    end
    ILLM-->>LA: Populate self.llms
```

**Sources:** [aios/llm_core/adapter.py:116-117](), [aios/llm_core/adapter.py:145-180](), [aios/llm_core/adapter.py:209-274]()

## Configuration and Invocation

### Configuration (config.yaml)

The `ConfigManager` [aios/config/config_manager.py:5-23]() reads the `llms` section of `config.yaml`.

- **API Keys:** Managed via `get_api_key(provider)` [aios/config/config_manager.py:109-150]().
- **LLM Configs:** Retrieved via `get_llms_config()` [aios/config/config_manager.py:152-163]().

### Invocation

The primary entry point for inference is `LLMAdapter.address_request()` [aios/llm_core/adapter.py:440-481]().

1. **Routing:** Selects a model index using `self.router.get_active_model_index()` [aios/llm_core/adapter.py:449]().
2. **Response Generation:** Calls `_get_model_response()` [aios/llm_core/adapter.py:456]().
3. **Execution:** Depending on the model type, it calls `litellm.completion()` [aios/llm_core/adapter.py:734](), `HfLocalBackend.generate()` [aios/llm_core/adapter.py:787](), or an `OpenAI` client [aios/llm_core/adapter.py:756]().

**Sources:** [aios/llm_core/adapter.py:440-481](), [aios/llm_core/adapter.py:672-800](), [aios/config/config_manager.py:152-163]()

---

