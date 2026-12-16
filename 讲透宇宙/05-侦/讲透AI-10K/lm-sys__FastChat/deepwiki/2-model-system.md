<!-- source: DeepWiki mcp.deepwiki.com · repo lm-sys/FastChat · page 2 Model System · fetched 2026-11-19 -->

# Model System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/model_support.md](docs/model_support.md)
- [fastchat/conversation.py](fastchat/conversation.py)
- [fastchat/model/model_adapter.py](fastchat/model/model_adapter.py)
- [fastchat/model/model_registry.py](fastchat/model/model_registry.py)

</details>



The Model System is the core component of FastChat that enables working with diverse large language models (LLMs). It provides a flexible framework for loading models, handling their specific prompt templates, and customizing behavior across different model architectures. This system abstracts away the complexities of architecture-specific requirements, allowing FastChat to support a wide range of local and API-based models.

For information about serving models, see [Serving System](#3), and for model training, see [Training System](#6).

## Core Components Overview

The Model System consists of three primary components that work together to provide a unified interface:

```mermaid
flowchart TD
    subgraph ModelSystem["Model System"]
        MA["Model Adapter System"]
        CT["Conversation Templates"]
        MR["Model Registry"]
    end
    
    Client["Client Code"] --> ModelSystem
    MA --> |"load_model()"| Model["Model Instance"]
    CT --> |"get_conv_template()"| Prompt["Formatted Prompt"]
    MR --> |"get_model_info()"| Info["Model Information"]
    
    Model --> |"generate_stream()"| Response["Generated Text"]
    Prompt --> Response
```

Sources:
- [fastchat/model/model_adapter.py:97-149]()
- [fastchat/conversation.py:47-91]()
- [fastchat/model/model_registry.py:6-28]()

### 1. Model Adapter System
The Model Adapter System handles the loading and initialization of different model types. It uses a registration pattern to automatically match model paths to the appropriate architecture-specific adapter, handling quantization backends (AWQ, GPTQ, ExLlama) and device-specific optimizations. For details, see [Model Adapter](#2.1).

### 2. Conversation Templates
Conversation Templates define how to format prompts for each model type. Since different models require specific separators and role tags (e.g., `[INST]` for Llama 2 vs `<|im_start|>` for ChatML), this system ensures messages are structured correctly for the target architecture. For details, see [Conversation Templates](#2.2).

### 3. Model Registry
The Model Registry stores metadata about models, such as simple names, official links, and descriptions. This is primarily used for display purposes in the Web UI and Leaderboards. For details, see [Model Registry](#2.3).

## Model Adapter Architecture

The Model Adapter system is based on the `BaseModelAdapter` class, which provides default implementations for model and tokenizer loading using the Hugging Face `transformers` library.

```mermaid
classDiagram
    class BaseModelAdapter {
        +use_fast_tokenizer: bool
        +match(model_path: str) bool
        +load_model(model_path: str, from_pretrained_kwargs: dict) tuple
        +load_compress_model(model_path, device, torch_dtype, revision) tuple
        +get_default_conv_template(model_path: str) Conversation
    }
    
    BaseModelAdapter <|-- VicunaAdapter
    BaseModelAdapter <|-- ChatGLMAdapter
    BaseModelAdapter <|-- LlamaAdapter
    BaseModelAdapter <|-- PeftModelAdapter
    BaseModelAdapter <|-- GoogleT5Adapter
    BaseModelAdapter <|-- ChatGPTAdapter
    BaseModelAdapter <|-- ClaudeAdapter
    
    note for BaseModelAdapter "Default implementation that works with most HF models"
```

Sources:
- [fastchat/model/model_adapter.py:97-145]()

### Adapter Selection Logic
When `load_model` is called, the system uses `get_model_adapter(model_path)` to find the correct handler. It first attempts to match the `basename` of the path against registered adapters, falling back to the full path if no specific match is found.

Sources:
- [fastchat/model/model_adapter.py:157-172]()

## Model Loading Process

The `load_model` function in `fastchat/model/model_adapter.py` is the primary entry point for initializing models. It manages device mapping (CPU, CUDA, MPS, XPU, NPU) and integrates various quantization backends.

```mermaid
flowchart TD
    LoadModel["load_model()"] --> GetAdapter["get_model_adapter(model_path)"]
    GetAdapter --> HandleDevice["Configure device settings"]
    HandleDevice --> Optimization{"Optimization?"}
    
    Optimization -->|"8-bit"| Load8bit["adapter.load_compress_model()"]
    Optimization -->|"GPTQ"| LoadGPTQ["load_gptq_quantized()"]
    Optimization -->|"AWQ"| LoadAWQ["load_awq_quantized()"]
    Optimization -->|"Exllama"| LoadExllama["load_exllama_model()"]
    Optimization -->|"XFT"| LoadXFT["load_xft_model()"]
    Optimization -->|"None"| StandardLoad["adapter.load_model()"]
    
    Load8bit --> ReturnModel["Return model, tokenizer"]
    LoadGPTQ --> ReturnModel
    LoadAWQ --> ReturnModel
    LoadExllama --> ReturnModel
    LoadXFT --> ReturnModel
    StandardLoad --> ReturnModel
```

Sources:
- [fastchat/model/model_adapter.py:201-395]()

## Conversation Templates

The `Conversation` dataclass manages prompt construction. It uses a `SeparatorStyle` enum to determine how to join messages from different roles.

| Style | Description | Example Model |
|-------|-------------|---------------|
| `ADD_COLON_TWO` | Uses two different separators for User/Assistant | Vicuna v1.1 |
| `LLAMA2` | Implements the specific `[INST]` format | Llama-2-chat |
| `LLAMA3` | Implements header IDs and EOT tokens | Llama-3-instruct |
| `CHATML` | Standard ChatML format | Qwen, Mosaic MPT |

Sources:
- [fastchat/conversation.py:16-42]()
- [fastchat/conversation.py:47-91]()

## Model Registry

The registry is an `OrderedDict` of `ModelInfo` namedtuples. It distinguishes between local models (loaded via adapters) and API-based models (like OpenAI or Anthropic).

```python
ModelInfo = namedtuple("ModelInfo", ["simple_name", "link", "description"])
```

The registry includes entries for major model families including:
*   **OpenAI**: `gpt-4o`, `gpt-3.5-turbo` [fastchat/model/model_registry.py:45-54]()
*   **Meta**: `llama-3.2`, `llama-3.1` [fastchat/model/model_registry.py:77-90]()
*   **Google**: `gemini-1.5-pro`, `gemma-2` [fastchat/model/model_registry.py:94-109]()
*   **Anthropic**: `claude-3-5-sonnet`, `claude-3-opus` [fastchat/model/model_registry.py:157-167]()

Sources:
- [fastchat/model/model_registry.py:6-28]()

## Summary of Interaction

The following diagram illustrates the lifecycle of a model request within the system:

```mermaid
sequenceDiagram
    participant Client
    participant LoadFunc as load_model()
    participant Adapter as Model Adapter
    participant Templates as Conversation Templates
    participant Registry as Model Registry
    participant Model
    
    Client->>LoadFunc: load_model("lmsys/vicuna-7b-v1.5")
    LoadFunc->>LoadFunc: get_model_adapter("lmsys/vicuna-7b-v1.5")
    LoadFunc->>Adapter: VicunaAdapter.load_model()
    Adapter->>Model: AutoModelForCausalLM.from_pretrained()
    Model-->>Adapter: model instance
    Adapter-->>LoadFunc: model, tokenizer
    LoadFunc-->>Client: model, tokenizer
    
    Client->>Templates: get_conversation_template("vicuna_v1.1")
    Templates-->>Client: Conversation instance
    
    Client->>Registry: get_model_info("vicuna-7b-v1.5")
    Registry-->>Client: ModelInfo(simple_name, link, description)
```

Sources:
- [fastchat/model/model_adapter.py:201-395]()
- [fastchat/conversation.py:694-710]()
- [fastchat/model/model_registry.py:21-28]()

---

