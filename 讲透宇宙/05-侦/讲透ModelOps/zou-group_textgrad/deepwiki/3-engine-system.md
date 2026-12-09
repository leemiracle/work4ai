<!-- source: DeepWiki mcp.deepwiki.com · repo zou-group/textgrad · page 3 Engine System · fetched 2026-11-28 -->

# Engine System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [textgrad/config.py](textgrad/config.py)
- [textgrad/engine/__init__.py](textgrad/engine/__init__.py)
- [textgrad/engine/groq.py](textgrad/engine/groq.py)

</details>



The Engine System provides TextGrad's interface layer to various Large Language Model (LLM) providers and local model deployments. It implements a factory pattern for engine instantiation, manages global engine configuration through a singleton pattern, and abstracts different provider APIs behind a common interface.

This system handles the creation, configuration, and lifecycle management of LLM engines that power TextGrad's automatic differentiation capabilities. For information about how engines are used within loss functions and optimization, see [Loss Functions](#2.2) and [Optimization (TGD)](#2.4).

## Engine Factory Architecture

The core of the Engine System is the `get_engine()` factory function that routes engine requests to appropriate provider implementations based on naming conventions and prefixes.

```mermaid
graph TB
    Client["Client Code"] --> get_engine["get_engine(engine_name, **kwargs)"]
    get_engine --> shortcuts["__ENGINE_NAME_SHORTCUTS__"]
    get_engine --> validation["Parameter Validation"]
    
    validation --> experimental["experimental: prefix"]
    validation --> azure["azure- prefix"] 
    validation --> gpt["gpt-4/gpt-3.5 patterns"]
    validation --> claude["claude patterns"]
    validation --> gemini["gemini patterns"]
    validation --> together["together patterns"]
    validation --> cohere["command patterns"]
    validation --> ollama["ollama- prefix"]
    validation --> vllm["vllm patterns"]
    validation --> groq["groq patterns"]
    
    experimental --> LiteLLMEngine["LiteLLMEngine"]
    azure --> AzureChatOpenAI["AzureChatOpenAI"]
    gpt --> ChatOpenAI["ChatOpenAI"]
    claude --> ChatAnthropic["ChatAnthropic"]
    gemini --> ChatGemini["ChatGemini"]
    together --> ChatTogether["ChatTogether"]
    cohere --> ChatCohere["ChatCohere"]
    ollama --> ollama_openai["ChatOpenAI with OLLAMA_BASE_URL"]
    vllm --> ChatVLLM["ChatVLLM"]
    groq --> ChatGroq["ChatGroq"]
    
    get_engine --> multimodal_check["_check_if_multimodal()"]
    multimodal_check --> is_multimodal["is_multimodal flag"]
```

**Engine Name Resolution Flow**

Sources: [textgrad/engine/__init__.py:31-84]()

The factory function performs several resolution steps:

1. **Shortcut Resolution**: Maps friendly names to full model identifiers using `__ENGINE_NAME_SHORTCUTS__`
2. **Parameter Validation**: Validates provider-specific parameters like `seed` and `cache`
3. **Prefix Routing**: Routes to appropriate provider based on engine name patterns
4. **Multimodal Detection**: Determines multimodal capabilities from `__MULTIMODAL_ENGINES__` list

## Engine Management System

TextGrad uses a singleton pattern to manage the global backward engine used for gradient computation across the framework.

```mermaid
graph TB
    subgraph "Singleton Management"
        SingletonBackwardEngine["SingletonBackwardEngine"]
        instance["_instance (class variable)"]
        engine_attr["engine: EngineLM"]
    end
    
    subgraph "Public Interface"
        set_backward_engine["set_backward_engine(engine, override=False)"]
        validate_engine_or_get_default["validate_engine_or_get_default(engine)"]
    end
    
    subgraph "Instance Methods"
        set_engine["set_engine(engine, override=False)"]
        get_engine_method["get_engine()"]
    end
    
    Client --> set_backward_engine
    Client --> validate_engine_or_get_default
    
    set_backward_engine --> SingletonBackwardEngine
    validate_engine_or_get_default --> SingletonBackwardEngine
    
    SingletonBackwardEngine --> set_engine
    SingletonBackwardEngine --> get_engine_method
    
    set_engine --> engine_attr
    get_engine_method --> engine_attr
    
    instance --> SingletonBackwardEngine
```

**Singleton Engine Management**

Sources: [textgrad/config.py:4-60]()

The `SingletonBackwardEngine` class ensures only one global engine instance exists:

- **Creation**: Uses `__new__` method to enforce singleton pattern
- **Engine Setting**: `set_engine()` with optional override protection
- **Engine Retrieval**: `get_engine()` returns the current global engine
- **Validation**: `validate_engine_or_get_default()` ensures an engine is available

## Base Engine Architecture

All engine implementations inherit from abstract base classes that define the common interface and provide optional caching capabilities.

```mermaid
graph TB
    subgraph "Abstract Base Classes"
        EngineLM["EngineLM (ABC)"]
        CachedEngine["CachedEngine"]
    end
    
    subgraph "Concrete Implementations"
        ChatOpenAI["ChatOpenAI"]
        AzureChatOpenAI["AzureChatOpenAI"] 
        ChatAnthropic["ChatAnthropic"]
        ChatGroq["ChatGroq"]
        ChatVLLM["ChatVLLM"]
        ChatGemini["ChatGemini"]
        ChatTogether["ChatTogether"]
        ChatCohere["ChatCohere"]
        LiteLLMEngine["LiteLLMEngine"]
    end
    
    subgraph "Configuration"
        cache_path["cache_path (platformdirs)"]
        model_string["model_string"]
        system_prompt["system_prompt"]
        is_multimodal["is_multimodal flag"]
    end
    
    EngineLM -.-> ChatOpenAI
    EngineLM -.-> ChatAnthropic
    EngineLM -.-> ChatVLLM
    EngineLM -.-> ChatGemini
    EngineLM -.-> ChatTogether
    EngineLM -.-> ChatCohere
    EngineLM -.-> LiteLLMEngine
    
    CachedEngine -.-> ChatOpenAI
    CachedEngine -.-> ChatGroq
    CachedEngine -.-> ChatVLLM
    
    ChatOpenAI -.-> AzureChatOpenAI
    ChatOpenAI -.-> ChatGroq
    
    cache_path --> CachedEngine
    model_string --> EngineLM
    system_prompt --> EngineLM
    is_multimodal --> EngineLM
```

**Engine Class Hierarchy**

Sources: [textgrad/engine/__init__.py:1](), [textgrad/engine/groq.py:17-48]()

Key architectural components:

- **EngineLM**: Abstract base class defining the engine interface
- **CachedEngine**: Mixin providing disk caching via `platformdirs` and cache databases
- **Inheritance Patterns**: Concrete engines inherit from both base classes when caching is supported

## Provider Integration Patterns

Each provider integration follows specific patterns for authentication, model selection, and feature support.

| Provider | Engine Class | Authentication | Special Features |
|----------|--------------|----------------|------------------|
| OpenAI | `ChatOpenAI` | `OPENAI_API_KEY` | Seed support, multimodal |
| Azure OpenAI | `AzureChatOpenAI` | Azure credentials | Enterprise deployment |
| Anthropic | `ChatAnthropic` | `ANTHROPIC_API_KEY` | Claude models, multimodal |
| Groq | `ChatGroq` | `GROQ_API_KEY` | High-speed inference |
| VLLM | `ChatVLLM` | Local deployment | Local model serving |
| Gemini | `ChatGemini` | Google credentials | Google models |
| Together | `ChatTogether` | Together credentials | Hosted open models |
| Cohere | `ChatCohere` | Cohere credentials | Command models |
| Ollama | `ChatOpenAI` + base_url | Local | OpenAI-compatible local |

Sources: [textgrad/engine/__init__.py:45-83]()

## Multimodal Engine Support

The system tracks which engines support multimodal inputs (text + images) through a predefined list and validation functions.

```mermaid
graph LR
    subgraph "Multimodal Detection"
        __MULTIMODAL_ENGINES__["__MULTIMODAL_ENGINES__ list"]
        _check_if_multimodal["_check_if_multimodal(engine_name)"]
        validate_multimodal_engine["validate_multimodal_engine(engine)"]
    end
    
    subgraph "Supported Models"
        gpt4_turbo["gpt-4-turbo"]
        gpt4o["gpt-4o"] 
        claude3_sonnet["claude-3-5-sonnet-20240620"]
        claude3_opus["claude-3-opus-20240229"]
        claude3_haiku["claude-3-haiku-20240307"]
    end
    
    __MULTIMODAL_ENGINES__ --> _check_if_multimodal
    _check_if_multimodal --> validate_multimodal_engine
    
    __MULTIMODAL_ENGINES__ -.-> gpt4_turbo
    __MULTIMODAL_ENGINES__ -.-> gpt4o
    __MULTIMODAL_ENGINES__ -.-> claude3_sonnet
    __MULTIMODAL_ENGINES__ -.-> claude3_opus
    __MULTIMODAL_ENGINES__ -.-> claude3_haiku
```

**Multimodal Validation System**

Sources: [textgrad/engine/__init__.py:14-30]()

The multimodal system provides:

- **Engine List**: `__MULTIMODAL_ENGINES__` defines supported multimodal models
- **Detection**: `_check_if_multimodal()` returns boolean for engine capability  
- **Validation**: `validate_multimodal_engine()` raises errors for incompatible engines
- **Flag Setting**: `is_multimodal` parameter passed to engine constructors

## Caching and Performance

Engine implementations support disk-based caching to improve performance and reduce API costs during development and experimentation.

**Caching Implementation**

Sources: [textgrad/engine/groq.py:35-37]()

- **Cache Location**: Uses `platformdirs.user_cache_dir("textgrad")` for cross-platform cache directories
- **Cache Naming**: Per-engine cache databases named `cache_{provider}_{model}.db`
- **Cache Integration**: `CachedEngine` mixin class provides caching functionality
- **Cache Control**: Some engines support cache-related parameters in `get_engine()`

The caching system allows engines to store and retrieve previous API responses, significantly improving performance during iterative development and reducing costs when working with paid API providers.

---

