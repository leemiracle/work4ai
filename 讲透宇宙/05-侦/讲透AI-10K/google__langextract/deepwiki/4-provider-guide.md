<!-- source: DeepWiki mcp.deepwiki.com · repo google/langextract · page 4 Provider Guide · fetched 2026-11-19 -->

# Provider Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [langextract/plugins.py](langextract/plugins.py)
- [langextract/providers/README.md](langextract/providers/README.md)
- [langextract/providers/__init__.py](langextract/providers/__init__.py)
- [langextract/providers/gemini.py](langextract/providers/gemini.py)
- [langextract/providers/router.py](langextract/providers/router.py)
- [tests/extract_schema_integration_test.py](tests/extract_schema_integration_test.py)
- [tests/provider_plugin_test.py](tests/provider_plugin_test.py)

</details>



The LangExtract provider system enables integration with different language model backends through a plugin architecture. Providers implement the `BaseLanguageModel` interface and register themselves using pattern-based routing. The system supports built-in providers (Gemini, OpenAI, Ollama), custom provider development, and community extensions.

**Navigation**: 
- **[Built-in Providers](#4.1)**: Detailed documentation of `GeminiLanguageModel`, `OpenAILanguageModel`, and `OllamaLanguageModel`
- **[Provider Registration and Resolution](#4.2)**: Pattern matching, priority resolution, lazy loading, and caching mechanisms
- **[Creating Custom Providers](#4.3)**: Tutorial for implementing `BaseLanguageModel`, registering patterns, and entry point configuration
- **[Community Provider Registry](#4.4)**: `COMMUNITY_PROVIDERS.md` listing, submission process, and validation
- **[Provider Configuration](#4.5)**: API key hierarchy, environment variables, parameter normalization, and model-specific options
- **[Batch Inference APIs](#4.6)**: Asynchronous batch processing for providers like Gemini/Vertex AI and OpenAI.

## Provider System Architecture

The provider system consists of layers that work together to enable flexible model backend integration. The architecture enforces separation between provider implementations and the inference coordination layer.

### Core Components

| Component | Purpose | Key Classes/Functions | Location |
|-----------|---------|----------------------|----------|
| Provider Interface | Abstract base class defining provider contract | `BaseLanguageModel` | [langextract/core/base_model.py:27-142]() |
| Router/Registry | Pattern-based provider discovery and resolution | `register()`, `register_lazy()`, `resolve()`, `resolve_provider()` | [langextract/providers/router.py:83-214]() |
| Plugin Discovery | Entry point scanning and lazy loading | `load_plugins_once()`, `load_builtins_once()` | [langextract/providers/__init__.py:49-141]() |
| Built-in Config | Centralized registry for bundled providers | `BUILTIN_PROVIDERS` | [langextract/providers/builtin_registry.py:35-51]() |

### Provider Discovery and Resolution Flow

The following diagram maps the logical discovery process to the specific code entities responsible for loading and resolving providers.

```mermaid
graph TB
    subgraph "1_Entry_Point_Discovery"
        A["metadata.entry_points()"]
        B["group='langextract.providers'"]
    end
    
    subgraph "2_Registration"
        D["load_plugins_once()"]
        E["load_builtins_once()"]
        F["router.register_lazy()"]
        G["builtin_registry.BUILTIN_PROVIDERS"]
    end
    
    subgraph "3_Pattern_Storage"
        H["router._entries: list[_Entry]"]
        I["_Entry(patterns, loader, priority)"]
        J["router._entry_keys for deduplication"]
    end
    
    subgraph "4_Resolution"
        K["factory.create_model()"]
        L["router.resolve(model_id)"]
        M["Pattern matching with priority"]
        N["@lru_cache(maxsize=128)"]
    end
    
    subgraph "5_Provider_Instantiation"
        O["entry.loader()"]
        P["importlib.import_module()"]
        Q["Provider class instance"]
    end
    
    A --> B
    B --> D
    D --> F
    E --> F
    G --> E
    F --> H
    H --> I
    I --> J
    K --> L
    L --> M
    M --> N
    N --> O
    O --> P
    P --> Q
```

Sources: [langextract/providers/__init__.py:49-141](), [langextract/providers/router.py:40-106](), [langextract/providers/builtin_registry.py:35-51]()

### Pattern-Based Registration System

The router uses regex patterns to match model IDs to providers. Registration can be immediate (via `@register()` decorator) or lazy (via `register_lazy()` with deferred imports). The `resolve()` function performs pattern matching with priority ordering and caches results using `@lru_cache(maxsize=128)`.

**Registration Methods:**

| Method | Use Case | Import Timing | Example |
|--------|----------|---------------|---------|
| `register()` | Direct class registration | Immediate | Decorator on `GeminiLanguageModel` [langextract/providers/gemini.py:181-184]() |
| `register_lazy()` | Deferred import registration | Lazy (on first match) | Built-in providers in `builtin_registry.BUILTIN_PROVIDERS` [langextract/providers/router.py:83-106]() |

**Pattern Resolution Flow** ([langextract/providers/router.py:139-167]()):

```mermaid
graph TB
    subgraph "Input"
        A["model_id = 'gemini-3.5-flash'"]
    end
    
    subgraph "router.resolve()"
        B["Check @lru_cache"]
        C["Iterate sorted_entries<br/>(by priority descending)"]
        D["Pattern matching<br/>any(pattern.search(model_id))"]
    end
    
    subgraph "Match_Found"
        E["entry.loader()"]
        F["importlib.import_module<br/>('langextract.providers.gemini')"]
        G["getattr(module, 'GeminiLanguageModel')"]
        H["Return provider class"]
    end
    
    subgraph "No_Match"
        I["Collect available_patterns"]
        J["Raise InferenceConfigError"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    D --> I
    E --> F
    F --> G
    G --> H
    I --> J
```

**Built-in Provider Patterns** ([langextract/providers/builtin_registry.py:35-51]()):

| Provider Class | Pattern | Priority | Matches |
|----------------|---------|----------|---------|
| `GeminiLanguageModel` | `patterns.GEMINI_PATTERNS` | 100 | `gemini-3.5-flash`, `gemini-1.5-pro` |
| `OpenAILanguageModel` | `patterns.OPENAI_PATTERNS` | 100 | `gpt-4o`, `gpt-4o-mini` |
| `OllamaLanguageModel` | `patterns.OLLAMA_PATTERNS` | 50 | Local Ollama model names |

Sources: [langextract/providers/router.py:83-106](), [langextract/providers/router.py:139-167](), [langextract/providers/__init__.py:49-72](), [langextract/providers/builtin_registry.py:35-51]()

## BaseLanguageModel Interface

All providers implement the `BaseLanguageModel` abstract interface defined in [langextract/core/base_model.py](). The interface defines required methods and optional methods for schema support.

### Required Methods

| Method | Purpose | Returns | Implementation |
|--------|---------|---------|----------------|
| `infer(batch_prompts, **kwargs)` | Execute model inference on batch of prompts | Iterator of `list[ScoredOutput]` | Must be implemented by all providers [langextract/core/base_model.py:53-67]() |
| `merge_kwargs(runtime_kwargs)` | Merge runtime kwargs with stored `_extra_kwargs` | `dict` | Default implementation in base class [langextract/core/base_model.py:127-142]() |

### Optional Methods (Schema Support)

| Method | Purpose | Returns | Default Behavior |
|--------|---------|---------|------------------|
| `get_schema_class()` | Return provider's schema class | `type[BaseSchema]` or `None` | Returns `None` [langextract/core/base_model.py:100-108]() |
| `apply_schema(schema)` | Apply schema constraints to provider | `None` | No-op [langextract/core/base_model.py:110-118]() |

Sources: [langextract/core/base_model.py:27-142](), [langextract/providers/gemini.py:138-164]()

## Configuration and Parameter Flow

Providers accept configuration through multiple mechanisms with precedence ordering. The `merge_kwargs()` method combines constructor parameters stored in `_extra_kwargs` with runtime parameters, with runtime values taking precedence.

### Configuration Hierarchy

```mermaid
graph TB
    subgraph "1_Environment_Variables"
        A["LANGEXTRACT_API_KEY"]
        B["GEMINI_API_KEY"]
        C["OPENAI_API_KEY"]
    end
    
    subgraph "2_Constructor_Parameters"
        E["ModelConfig(model_id, api_key, provider_kwargs)"]
        F["Provider.__init__(**kwargs)"]
        G["self._extra_kwargs = kwargs"]
    end
    
    subgraph "3_Runtime_Parameters"
        H["lx.extract(language_model_params)"]
        I["model.infer(**kwargs)"]
        J["self.merge_kwargs(kwargs)"]
    end
    
    subgraph "4_Merged_Configuration"
        K["Merged dict with runtime precedence"]
        L["None values filtered"]
        M["API call with final parameters"]
    end
    
    A --> F
    B --> F
    C --> F
    E --> F
    F --> G
    H --> I
    I --> J
    G --> J
    J --> K
    K --> L
    L --> M
```

**Parameter Precedence** (highest to lowest):
1. Runtime parameters in `infer()`/`language_model_params`
2. Constructor parameters in provider `__init__()`
3. Provider-specific defaults (e.g., `temperature=0.0`) [langextract/providers/gemini.py:190]()

Sources: [langextract/core/base_model.py:127-142](), [langextract/providers/gemini.py:166-210]()

## Custom Provider Development

Custom providers extend LangExtract by implementing `BaseLanguageModel` and registering via Python entry points. The plugin system uses `importlib.metadata` for discovery and lazy loading.

### Development Workflow

1.  **Implementation**: Implement `infer()` and optionally override `get_schema_class()`.
2.  **Registration**: Use `@router.register(*patterns)` or define an entry point in `pyproject.toml` under the `langextract.providers` group.
3.  **Discovery**: `load_plugins_once()` automatically registers the provider.

**Example Registration via Entry Point** ([langextract/providers/__init__.py:111-130]()):

```python
# In your package's pyproject.toml
# [project.entry-points."langextract.providers"]
# my_provider = "my_pkg.module:MyProviderClass"
```

For complete implementation guide and schema support tutorial, see **[Creating Custom Providers](#4.3)**.

Sources: [langextract/providers/__init__.py:71-141](), [langextract/providers/router.py:108-135](), [tests/provider_plugin_test.py:73-117]()

---

