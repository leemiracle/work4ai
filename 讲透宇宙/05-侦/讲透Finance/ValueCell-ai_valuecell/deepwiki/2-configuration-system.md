<!-- source: DeepWiki mcp.deepwiki.com · repo ValueCell-ai/valuecell · page 2 Configuration System · fetched 2026-11-12 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [frontend/src-tauri/tauri.conf.json](frontend/src-tauri/tauri.conf.json)
- [frontend/src/assets/png/model-providers/dashscope.png](frontend/src/assets/png/model-providers/dashscope.png)
- [python/configs/config.yaml](python/configs/config.yaml)
- [python/configs/providers/dashscope.yaml](python/configs/providers/dashscope.yaml)
- [python/pyproject.toml](python/pyproject.toml)
- [python/uv.lock](python/uv.lock)
- [python/valuecell/__init__.py](python/valuecell/__init__.py)
- [python/valuecell/adapters/assets/baostock_adapter.py](python/valuecell/adapters/assets/baostock_adapter.py)
- [python/valuecell/adapters/assets/types.py](python/valuecell/adapters/assets/types.py)
- [python/valuecell/adapters/models/__init__.py](python/valuecell/adapters/models/__init__.py)
- [python/valuecell/adapters/models/factory.py](python/valuecell/adapters/models/factory.py)
- [python/valuecell/config/manager.py](python/valuecell/config/manager.py)
- [python/valuecell/core/constants.py](python/valuecell/core/constants.py)
- [python/valuecell/server/api/routers/models.py](python/valuecell/server/api/routers/models.py)
- [python/valuecell/utils/model.py](python/valuecell/utils/model.py)

</details>



**Purpose and Scope**: This page documents ValueCell's three-tier configuration architecture, which manages settings for LLM providers, agent configurations, and data sources. It covers the priority resolution system, the `ConfigManager` and `ConfigLoader` classes, the `ModelFactory` pattern for provider abstraction, and asset data adapter configuration. For agent-specific configurations and their model overrides, see [Agent Framework](#3.2). For deployment-specific environment setup, see [Environment Configuration](#5.1).

---

## Overview

The configuration system is a foundational component that enables ValueCell to operate across multiple environments (development, production, packaged client) while supporting runtime reconfiguration. It provides three core capabilities:

1. **Hierarchical Configuration Resolution** - Three-tier priority system with automatic placeholder substitution
2. **LLM Provider Management** - Multi-provider support with auto-detection and fallback chains
3. **Asset Data Integration** - Unified interface for market data sources (BaoStock, YFinance, AKShare)

The system is designed for **zero-restart configuration updates** through the Models API ([python/valuecell/server/api/routers/models.py]()) and **graceful degradation** when providers fail via automatic fallback.

**Sources**: [python/valuecell/config/manager.py](), [python/valuecell/adapters/models/factory.py](), [python/configs/config.yaml](), [.env.example]()

---

## Configuration Architecture

```mermaid
graph TB
    subgraph "Configuration Sources (Priority Order)"
        Env1["Environment Variables<br/>(Highest Priority)"]
        Env2[".env File<br/>(System Path)"]
        YAML["YAML Files<br/>(python/configs/)"]
    end
    
    subgraph "Configuration Layer"
        Loader["ConfigLoader<br/>load_config()<br/>load_provider_config()<br/>load_agent_config()"]
        Manager["ConfigManager<br/>get_provider_config()<br/>get_agent_config()<br/>validate_provider()"]
    end
    
    subgraph "Provider Registry"
        Factory["ModelFactory<br/>create_model()<br/>create_embedder()<br/>_providers: Dict"]
        
        subgraph "Provider Implementations"
            OR["OpenRouterProvider"]
            SF["SiliconFlowProvider"]
            Google["GoogleProvider"]
            OAI["OpenAIProvider"]
            Azure["AzureProvider"]
            DS["DeepSeekProvider"]
            Dash["DashScopeProvider"]
            Compat["OpenAICompatibleProvider"]
        end
    end
    
    subgraph "Consumers"
        SuperAgent["SuperAgent"]
        Planner["ExecutionPlanner"]
        StratAgent["Strategy Agent"]
        ResAgent["Research Agent"]
    end
    
    subgraph "Data Adapters"
        AssetRegistry["Asset Data Registry"]
        BaoStock["BaoStockAdapter"]
        YFinance["YFinanceAdapter"]
        AKShare["AKShareAdapter"]
    end
    
    Env1 --> Loader
    Env2 --> Loader
    YAML --> Loader
    
    Loader --> Manager
    Manager --> Factory
    
    Factory --> OR
    Factory --> SF
    Factory --> Google
    Factory --> OAI
    Factory --> Azure
    Factory --> DS
    Factory --> Dash
    Factory --> Compat
    
    SuperAgent --> Factory
    Planner --> Factory
    StratAgent --> Factory
    ResAgent --> Factory
    
    Manager -.->|"Fallback Chain"| Factory
    Manager -.->|"Auto-Detection"| Factory
    
    Manager --> AssetRegistry
    AssetRegistry --> BaoStock
    AssetRegistry --> YFinance
    AssetRegistry --> AKShare
```

**System Configuration Flow**

This diagram illustrates how configuration data flows from multiple sources through the configuration layer to consumers. The `ConfigLoader` handles raw file loading and placeholder substitution, while `ConfigManager` provides validated, typed access. The `ModelFactory` registry pattern enables runtime provider switching with automatic fallback.

**Sources**: [python/valuecell/config/manager.py:78-414](), [python/valuecell/adapters/models/factory.py:567-788](), [python/configs/config.yaml]()

---

## Three-Tier Configuration Priority

ValueCell uses a three-tier configuration system where each tier can override values from lower tiers. This design enables developer defaults, user customization, and runtime overrides without code changes.

### Priority Resolution Order

| Priority | Source | Location | Use Case |
|----------|--------|----------|----------|
| **1 (Highest)** | Environment Variables | System environment | Runtime overrides, CI/CD, deployment-specific |
| **2** | `.env` File | System application directory | User preferences, API keys |
| **3 (Lowest)** | YAML Files | `python/configs/` | Developer defaults, documentation |

### Configuration Lookup Flow

```mermaid
sequenceDiagram
    participant App as Application Code
    participant CM as ConfigManager
    participant CL as ConfigLoader
    participant Env as Environment Variables
    participant DotEnv as .env File
    participant YAML as YAML Files
    
    App->>CM: get_provider_config("openrouter")
    CM->>CL: load_provider_config("openrouter")
    
    CL->>YAML: Read providers/openrouter.yaml
    YAML-->>CL: Raw config with ${ENV_VAR} placeholders
    
    CL->>CL: Parse placeholders (e.g., ${OPENROUTER_API_KEY})
    
    alt Environment Variable Exists
        CL->>Env: os.getenv("OPENROUTER_API_KEY")
        Env-->>CL: "sk-or-v1-..."
    else .env File Override
        CL->>DotEnv: Read OPENROUTER_API_KEY=...
        DotEnv-->>CL: "sk-or-v1-..."
    else Use YAML Default
        CL->>CL: Use default value from ${VAR:default}
    end
    
    CL-->>CM: Resolved configuration dict
    CM->>CM: Construct ProviderConfig dataclass
    CM-->>App: ProviderConfig object
```

**Configuration Resolution Sequence**

This sequence shows how `ConfigManager` and `ConfigLoader` resolve configuration values. The `ConfigLoader` parses YAML files and substitutes `${ENV_VAR:default}` placeholders by checking environment variables, then `.env` file, then using the specified default.

**Sources**: [python/valuecell/config/loader.py]() (referenced), [python/valuecell/config/manager.py:88-97]()

### System `.env` File Location

The `.env` file is stored in the **system application directory**, not the project root. This ensures packaged clients and development environments use the same configuration mechanism.

| Platform | Location |
|----------|----------|
| **macOS** | `~/Library/Application Support/ValueCell/.env` |
| **Windows** | `%APPDATA%\ValueCell\.env` |
| **Linux** | `~/.config/ValueCell/.env` |

The system automatically copies `.env.example` to this location on first run if it doesn't exist.

**Sources**: [python/valuecell/__init__.py:24-76](), [python/valuecell/utils/env.py]() (referenced in imports)

### Placeholder Substitution

YAML configuration files support environment variable substitution using the syntax:

```yaml
connection:
  api_key_env: OPENROUTER_API_KEY  # Direct env var name
  base_url: ${OPENROUTER_BASE_URL:https://openrouter.ai/api/v1}  # With default
```

The `ConfigLoader` parses these placeholders and resolves them according to the three-tier priority.

**Sources**: [python/configs/providers/openrouter.yaml](), [python/valuecell/config/loader.py]() (referenced)

---

## ConfigManager and ConfigLoader

### ConfigLoader Class

The `ConfigLoader` is responsible for **loading raw configuration files** and **resolving placeholders**. It provides caching to avoid repeated file I/O.

**Key Methods**:

| Method | Purpose | Returns |
|--------|---------|---------|
| `load_config()` | Load main `config.yaml` | `Dict[str, Any]` |
| `load_provider_config(name)` | Load provider YAML (e.g., `providers/openrouter.yaml`) | `Dict[str, Any]` |
| `load_agent_config(name)` | Load agent YAML (e.g., `agents/research_agent.yaml`) | `Dict[str, Any]` |
| `list_providers()` | List all provider YAML files in `configs/providers/` | `List[str]` |
| `clear_cache()` | Invalidate cached configs (used by runtime API) | `None` |

**Sources**: [python/valuecell/config/loader.py]() (class definition not provided, but referenced extensively)

### ConfigManager Class

The `ConfigManager` provides **high-level, typed access** to configurations with validation. It wraps the `ConfigLoader` and converts raw dictionaries into typed dataclasses.

```mermaid
classDiagram
    class ConfigManager {
        +ConfigLoader loader
        +Dict config
        +str primary_provider
        +List~str~ fallback_providers
        +get_provider_config(name) ProviderConfig
        +get_agent_config(name) AgentConfig
        +get_enabled_providers() List~str~
        +validate_provider(name) Tuple~bool, str~
        +validate_agent(name) Tuple~bool, List~str~~
    }
    
    class ProviderConfig {
        +str name
        +bool enabled
        +str api_key
        +str base_url
        +str default_model
        +List~Dict~ models
        +Dict parameters
        +str default_embedding_model
        +List~Dict~ embedding_models
        +Dict embedding_parameters
        +Dict extra_config
    }
    
    class AgentConfig {
        +str name
        +bool enabled
        +AgentModelConfig primary_model
        +AgentModelConfig embedding_model
        +Dict api_keys
        +Dict capabilities
        +Dict extra_config
    }
    
    class AgentModelConfig {
        +str model_id
        +str provider
        +Dict parameters
        +Dict provider_models
    }
    
    ConfigManager --> ProviderConfig : creates
    ConfigManager --> AgentConfig : creates
    AgentConfig --> AgentModelConfig : contains
```

**ConfigManager Type System**

This class diagram shows the typed dataclasses that `ConfigManager` returns. The `ProviderConfig` includes both chat models and embedding models, while `AgentConfig` contains `AgentModelConfig` for both primary and embedding models with provider-specific fallback mappings.

**Sources**: [python/valuecell/config/manager.py:21-76]()

### Primary Provider Auto-Detection

The `ConfigManager.primary_provider` property implements intelligent auto-detection:

**Priority**:
1. `PRIMARY_PROVIDER` environment variable (explicit override)
2. Auto-detect based on available API keys (if `AUTO_DETECT_PROVIDER=true`)
3. `config.yaml` default (`primary_provider: "openrouter"`)

**Auto-Detection Logic**:

```python
# Preferred provider order for auto-selection
preferred_order = [
    "openrouter",      # First choice: third-party aggregator
    "siliconflow",     # Second choice: cost-effective
    "google",          # Third choice: Gemini models
    "openai",          # Fourth choice: official OpenAI
    "openai-compatible",
    "azure",
]

# Returns first provider in preferred_order with valid API key
```

This enables zero-configuration startup for new users who set an API key.

**Sources**: [python/valuecell/config/manager.py:104-159]()

### Fallback Provider Chain

The `ConfigManager.fallback_providers` property returns all enabled providers except the primary. This enables automatic failover when the primary provider fails.

**Fallback Resolution**:
1. `FALLBACK_PROVIDERS` env var (comma-separated list)
2. All enabled providers with valid API keys, excluding primary

**Example**: If primary is `"openrouter"` and user has configured `"google"` and `"siliconflow"`, fallback chain is `["google", "siliconflow"]`.

**Sources**: [python/valuecell/config/manager.py:161-189]()

### Usage Example

```python
from valuecell.config.manager import get_config_manager

# Get singleton ConfigManager instance
manager = get_config_manager()

# Get provider config with API key validation
provider_config = manager.get_provider_config("openrouter")
if provider_config and provider_config.api_key:
    print(f"Using model: {provider_config.default_model}")

# Get agent config with full three-tier overrides
agent_config = manager.get_agent_config("research_agent")
print(f"Agent model: {agent_config.primary_model.model_id}")
print(f"Provider: {agent_config.primary_model.provider}")

# List all enabled providers (with valid API keys)
enabled = manager.get_enabled_providers()
print(f"Available providers: {enabled}")
```

**Sources**: [python/valuecell/config/manager.py:78-414](), [python/valuecell/utils/model.py:141-199]()

---

## LLM Provider Management

### ModelFactory Pattern

The `ModelFactory` implements the **factory pattern** to abstract provider-specific model creation logic. It maintains a registry of provider implementations and supports dynamic provider registration.

```mermaid
classDiagram
    class ModelFactory {
        -Dict~str, type~ _providers
        +ConfigManager config_manager
        +register_provider(name, class) None
        +create_model(model_id, provider, **kwargs) Model
        +create_embedder(model_id, provider, **kwargs) Embedder
        +get_available_providers() List~str~
        -_create_model_internal(model_id, provider, **kwargs) Model
    }
    
    class ModelProvider {
        <<abstract>>
        +ProviderConfig config
        +create_model(model_id, **kwargs) Model*
        +create_embedder(model_id, **kwargs) Embedder
        +is_available() bool
        +has_embedding_support() bool
    }
    
    class OpenRouterProvider {
        +create_model(model_id, **kwargs) OpenRouter
    }
    
    class GoogleProvider {
        +create_model(model_id, **kwargs) Gemini
        +create_embedder(model_id, **kwargs) GeminiEmbedder
    }
    
    class AzureProvider {
        +create_model(model_id, **kwargs) AzureOpenAI
        +create_embedder(model_id, **kwargs) OpenAIEmbedder
        +is_available() bool
    }
    
    class SiliconFlowProvider {
        +create_model(model_id, **kwargs) Siliconflow
        +create_embedder(model_id, **kwargs) OpenAIEmbedder
    }
    
    class OpenAIProvider {
        +create_model(model_id, **kwargs) OpenAIChat
        +create_embedder(model_id, **kwargs) OpenAIEmbedder
    }
    
    class DeepSeekProvider {
        +create_model(model_id, **kwargs) OpenAILike
    }
    
    class DashScopeProvider {
        +create_model(model_id, **kwargs) DashScope
        +create_embedder(model_id, **kwargs) OpenAIEmbedder
    }
    
    class OpenAICompatibleProvider {
        +create_model(model_id, **kwargs) OpenAILike
        +create_embedder(model_id, **kwargs) OpenAIEmbedder
        +is_available() bool
    }
    
    ModelFactory --> ModelProvider : uses
    ModelProvider <|-- OpenRouterProvider
    ModelProvider <|-- GoogleProvider
    ModelProvider <|-- AzureProvider
    ModelProvider <|-- SiliconFlowProvider
    ModelProvider <|-- OpenAIProvider
    ModelProvider <|-- DeepSeekProvider
    ModelProvider <|-- DashScopeProvider
    ModelProvider <|-- OpenAICompatibleProvider
    
    ModelFactory --> ConfigManager : uses
```

**ModelFactory Class Hierarchy**

The factory maintains a registry mapping provider names to `ModelProvider` subclasses. Each provider implements `create_model()` and optionally `create_embedder()`. The factory delegates to the appropriate provider based on configuration and supports automatic fallback.

**Sources**: [python/valuecell/adapters/models/factory.py:19-788]()

### Provider Registry

The factory maintains a static registry of provider implementations:

```python
# ModelFactory._providers registry
_providers: Dict[str, type[ModelProvider]] = {
    "openrouter": OpenRouterProvider,
    "google": GoogleProvider,
    "azure": AzureProvider,
    "siliconflow": SiliconFlowProvider,
    "openai": OpenAIProvider,
    "openai-compatible": OpenAICompatibleProvider,
    "deepseek": DeepSeekProvider,
    "dashscope": DashScopeProvider,
}
```

Custom providers can be registered at runtime using `ModelFactory.register_provider(name, provider_class)`.

**Sources**: [python/valuecell/adapters/models/factory.py:579-588]()

### Model Creation Flow

```mermaid
sequenceDiagram
    participant Code as Application Code
    participant Factory as ModelFactory
    participant Manager as ConfigManager
    participant Provider as ModelProvider
    participant Agno as Agno Library
    
    Code->>Factory: create_model(model_id="gpt-4o", provider="openrouter")
    Factory->>Manager: get_provider_config("openrouter")
    Manager-->>Factory: ProviderConfig(api_key="sk-...", default_model="gpt-4o")
    
    Factory->>Factory: _providers["openrouter"]
    Factory->>Provider: OpenRouterProvider(config)
    Factory->>Provider: create_model(model_id="gpt-4o", temperature=0.7)
    
    Provider->>Provider: Merge config.parameters with kwargs
    Provider->>Agno: OpenRouter(id="gpt-4o", api_key="sk-...", temperature=0.7)
    Agno-->>Provider: OpenRouter model instance
    Provider-->>Factory: OpenRouter model instance
    Factory-->>Code: OpenRouter model instance
    
    alt Model Creation Fails
        Factory->>Manager: Get fallback_providers
        Manager-->>Factory: ["google", "siliconflow"]
        loop For each fallback
            Factory->>Factory: Try create_model with fallback provider
        end
    end
```

**Model Creation with Fallback**

This sequence shows how `ModelFactory.create_model()` resolves provider configuration, instantiates the appropriate provider class, and delegates model creation. If the primary provider fails and `use_fallback=True`, the factory tries each fallback provider in order.

**Sources**: [python/valuecell/adapters/models/factory.py:610-705]()

### Provider Implementations

#### OpenRouterProvider

OpenRouter is a **third-party aggregator** that provides unified access to models from multiple providers (OpenAI, Anthropic, Google, etc.). It does not support embeddings.

**Configuration**: [python/configs/providers/openrouter.yaml]()

**Implementation**: [python/valuecell/adapters/models/factory.py:83-117]()

**Key Features**:
- Supports `extra_headers` for site/app identification
- Uses Agno's `OpenRouter` model class
- No embedding support

#### GoogleProvider

Provides access to Google Gemini models with native embedding support.

**Configuration**: [python/configs/providers/google.yaml]()

**Implementation**: [python/valuecell/adapters/models/factory.py:119-168]()

**Key Features**:
- `create_model()` → `Gemini` model
- `create_embedder()` → `GeminiEmbedder` (supports `dimensions`, `task_type` parameters)
- Default embedding model: `text-embedding-004` (768 dimensions)

#### AzureProvider

Azure OpenAI service uses **deployment names** instead of model IDs. Requires both `AZURE_OPENAI_API_KEY` and `AZURE_OPENAI_ENDPOINT`.

**Configuration**: [python/configs/providers/azure.yaml]()

**Implementation**: [python/valuecell/adapters/models/factory.py:170-291]()

**Key Features**:
- Uses `deployment_name` instead of `model_id`
- Requires `azure_endpoint` and `api_version`
- `is_available()` validates both API key and endpoint
- Embedding via OpenAI-compatible `OpenAIEmbedder`

#### SiliconFlowProvider

SiliconFlow provides cost-effective access to open-source models with OpenAI-compatible API.

**Configuration**: [python/configs/providers/siliconflow.yaml]()

**Implementation**: [python/valuecell/adapters/models/factory.py:293-343]()

**Key Features**:
- Uses Agno's `Siliconflow` model class
- Embedding via OpenAI-compatible `OpenAIEmbedder`
- Default embedding model: `BAAI/bge-large-zh-v1.5` (1024 dimensions)

#### DeepSeekProvider

DeepSeek provides OpenAI-compatible API for their models. Uses `OpenAILike` to handle compatibility issues.

**Configuration**: [python/configs/providers/deepseek.yaml]()

**Implementation**: [python/valuecell/adapters/models/factory.py:473-503]()

**Key Features**:
- Uses `OpenAILike` for role compatibility (DeepSeek doesn't support `developer` role)
- No embedding support currently

#### DashScopeProvider

Alibaba Cloud's DashScope (Bailian) provides Qwen models via OpenAI-compatible API.

**Configuration**: [python/configs/providers/dashscope.yaml]()

**Implementation**: [python/valuecell/adapters/models/factory.py:506-565]()

**Key Features**:
- Uses native `DashScope` class for chat models
- Embedding via OpenAI-compatible endpoint
- Default embedding: `text-embedding-v4` (2048 dimensions)

#### OpenAICompatibleProvider

Generic provider for any OpenAI-compatible API (vLLM, Ollama, etc.). Requires manual configuration of `base_url`.

**Configuration**: [python/configs/providers/openai-compatible.yaml]()

**Implementation**: [python/valuecell/adapters/models/factory.py:404-471]()

**Key Features**:
- Uses `OpenAILike` for maximum compatibility
- Requires both `api_key` and `base_url` to be available
- Useful for self-hosted models

**Sources**: All provider implementations: [python/valuecell/adapters/models/factory.py:83-565]()

### Provider Configuration Structure

Each provider YAML file follows this structure:

```yaml
name: ProviderName
provider_type: provider_key
enabled: true

connection:
  base_url: https://api.provider.com/v1
  api_key_env: PROVIDER_API_KEY
  # Azure-specific
  endpoint_env: AZURE_OPENAI_ENDPOINT

default_model: model-name

defaults:
  temperature: 0.7
  max_tokens: 4096

models:
  - id: model-id
    name: Display Name
    context_length: 128000
    max_output_tokens: 4096
    description: Model description
    supported_inputs:
      - text
    supported_outputs:
      - text

# Optional: Embedding configuration
embedding:
  default_model: embedding-model-name
  
  defaults:
    dimensions: 1536
    encoding_format: float
  
  models:
    - id: embedding-model-id
      name: Embedding Model Name
      dimensions: 1536
      max_input: 8192
```

**Sources**: [python/configs/providers/openrouter.yaml](), [python/configs/providers/google.yaml](), [python/configs/providers/azure.yaml]()

### Convenience Functions

The `valuecell.utils.model` module provides convenience functions that wrap the factory:

| Function | Purpose | Usage |
|----------|---------|-------|
| `get_model(env_key, **kwargs)` | Create model with env var override | `get_model("PLANNER_MODEL_ID")` |
| `get_model_for_agent(agent_name, **kwargs)` | Create model using agent config | `get_model_for_agent("research_agent")` |
| `create_model_with_provider(provider, model_id, **kwargs)` | Force specific provider | `create_model_with_provider("google", "gemini-2.0-flash")` |
| `get_embedder(env_key, **kwargs)` | Create embedder with env var override | `get_embedder("EMBEDDER_MODEL_ID")` |
| `get_embedder_for_agent(agent_name, **kwargs)` | Create embedder using agent config | `get_embedder_for_agent("research_agent")` |

**Sources**: [python/valuecell/utils/model.py:141-465]()

---

## Runtime Configuration API

The Models API Router enables **zero-restart configuration updates** through REST endpoints. It modifies `.env` files and YAML configs, then refreshes the `ConfigManager` cache.

### API Endpoints

```mermaid
graph LR
    subgraph "Models API Router"
        ListProviders["/models/providers<br/>GET"]
        GetProvider["/models/providers/:provider<br/>GET"]
        UpdateProvider["/models/providers/:provider/config<br/>PUT"]
        AddModel["/models/providers/:provider/models<br/>POST"]
        RemoveModel["/models/providers/:provider/models<br/>DELETE"]
        SetDefault["/models/providers/default<br/>PUT"]
        SetProviderDefault["/models/providers/:provider/default-model<br/>PUT"]
    end
    
    subgraph "Operations"
        ReadEnv["Read .env"]
        WriteEnv["Write .env"]
        ReadYAML["Read provider YAML"]
        WriteYAML["Write provider YAML"]
        Refresh["ConfigLoader.clear_cache()<br/>ConfigManager reload"]
    end
    
    ListProviders --> ReadYAML
    GetProvider --> ReadEnv
    GetProvider --> ReadYAML
    UpdateProvider --> WriteEnv
    UpdateProvider --> WriteYAML
    UpdateProvider --> Refresh
    AddModel --> WriteYAML
    AddModel --> Refresh
    RemoveModel --> WriteYAML
    RemoveModel --> Refresh
    SetDefault --> WriteEnv
    SetDefault --> Refresh
    SetProviderDefault --> WriteYAML
    SetProviderDefault --> Refresh
```

**Models API Operations**

The Models API provides CRUD operations for provider configurations. Update operations modify persistent storage (`.env` or YAML) and then invalidate the cache to force config reload.

**Sources**: [python/valuecell/server/api/routers/models.py:38-461]()

### Key Operations

#### Update Provider Config

```python
PUT /models/providers/{provider}/config
Body: {
  "api_key": "sk-...",
  "base_url": "https://api.example.com/v1"
}
```

Updates provider API key (via `.env`) and base URL (via env var or YAML depending on provider setup). Automatically calls `_refresh_configs()` to reload.

**Implementation**: [python/valuecell/server/api/routers/models.py:207-294]()

#### Add/Remove Models

```python
POST /models/providers/{provider}/models
Body: {
  "model_id": "gpt-4o-mini",
  "model_name": "GPT-4o Mini"
}

DELETE /models/providers/{provider}/models?model_id=gpt-4o-mini
```

Modifies provider YAML `models` list. If provider has no `default_model` set, the first added model becomes the default.

**Implementation**: [python/valuecell/server/api/routers/models.py:296-391]()

#### Set Primary Provider

```python
PUT /models/providers/default
Body: {
  "provider": "google"
}
```

Updates `PRIMARY_PROVIDER` in `.env` file and refreshes config. This changes the provider used by `ConfigManager.primary_provider`.

**Implementation**: [python/valuecell/server/api/routers/models.py:393-413]()

**Sources**: [python/valuecell/server/api/routers/models.py:38-461]()

---

## Asset Data Adapters

Asset data adapters provide a **unified interface** for accessing market data from multiple sources. Each adapter implements the `BaseDataAdapter` abstract class and handles source-specific data formats and API quirks.

### Adapter Architecture

```mermaid
classDiagram
    class BaseDataAdapter {
        <<abstract>>
        +DataSource source
        +Dict config
        +initialize() None*
        +validate_ticker(ticker) bool*
        +get_real_time_price(ticker) AssetPrice*
        +get_historical_prices(ticker, start, end, interval) List~AssetPrice~*
        +search_assets(query) List~AssetSearchResult~*
        +get_supported_exchanges() List~Exchange~*
        +get_supported_asset_types() List~AssetType~*
    }
    
    class BaoStockAdapter {
        +Dict exchange_mapping
        +Dict interval_mapping
        +int timeout
        +validate_ticker(ticker) bool
        +get_real_time_price(ticker) AssetPrice
        +get_historical_prices(ticker, start, end, interval) List~AssetPrice~
        +search_assets(query) List~AssetSearchResult~
        -_get_exchange_and_ticker_code(ticker) Tuple
        -_baostock_api_call_wrapper(func) Any
        -_is_index_code(code) bool
    }
    
    class YFinanceAdapter {
        +validate_ticker(ticker) bool
        +get_real_time_price(ticker) AssetPrice
        +get_historical_prices(ticker, start, end, interval) List~AssetPrice~
        +search_assets(query) List~AssetSearchResult~
    }
    
    class AKShareAdapter {
        +validate_ticker(ticker) bool
        +get_real_time_price(ticker) AssetPrice
        +get_historical_prices(ticker, start, end, interval) List~AssetPrice~
        +search_assets(query) List~AssetSearchResult~
    }
    
    class DataSource {
        <<enumeration>>
        YFINANCE
        AKSHARE
        BAOSTOCK
    }
    
    class AssetType {
        <<enumeration>>
        STOCK
        CRYPTO
        ETF
        INDEX
    }
    
    class Exchange {
        <<enumeration>>
        NASDAQ
        NYSE
        SSE
        SZSE
        HKEX
        CRYPTO
    }
    
    BaseDataAdapter <|-- BaoStockAdapter
    BaseDataAdapter <|-- YFinanceAdapter
    BaseDataAdapter <|-- AKShareAdapter
    BaseDataAdapter --> DataSource
    BaseDataAdapter --> AssetType
    BaseDataAdapter --> Exchange
```

**Asset Data Adapter Class Hierarchy**

Each adapter implements the `BaseDataAdapter` interface with source-specific logic. The `DataSource`, `AssetType`, and `Exchange` enums provide standardized identifiers across adapters.

**Sources**: [python/valuecell/adapters/assets/base.py]() (referenced), [python/valuecell/adapters/assets/types.py:16-71](), [python/valuecell/adapters/assets/baostock_adapter.py:46-617]()

### Asset Data Types

The asset system uses strongly-typed dataclasses with internationalization support:

#### Core Types

| Type | Purpose | Key Fields |
|------|---------|------------|
| `Asset` | Financial asset representation | `ticker`, `asset_type`, `names`, `market_info`, `source_mappings` |
| `AssetPrice` | Price data snapshot | `ticker`, `price`, `timestamp`, `volume`, `open_price`, `high_price`, `low_price` |
| `MarketInfo` | Exchange/market metadata | `exchange`, `country`, `currency`, `timezone`, `trading_hours` |
| `LocalizedName` | Multi-language asset names | `names: Dict[str, str]` with `get_name(language)` method |
| `AssetSearchResult` | Search result entry | `ticker`, `asset_type`, `names`, `exchange`, `data_sources` |

**Sources**: [python/valuecell/adapters/assets/types.py:83-362]()

#### Ticker Format

ValueCell uses a **standardized ticker format**: `EXCHANGE:SYMBOL`

**Examples**:
- `NASDAQ:AAPL` - Apple on NASDAQ
- `NYSE:TSLA` - Tesla on NYSE
- `SSE:600000` - Pudong Development Bank on Shanghai Stock Exchange
- `CRYPTO:BTC-USD` - Bitcoin

Each adapter converts this format to its source-specific format via `source_mappings`:

```python
asset = Asset(
    ticker="SSE:600000",
    asset_type=AssetType.STOCK,
    source_mappings={
        DataSource.BAOSTOCK: "sh.600000",     # BaoStock format
        DataSource.YFINANCE: "600000.SS",     # YFinance format
        DataSource.AKSHARE: "sh600000",       # AKShare format
    }
)
```

**Sources**: [python/valuecell/adapters/assets/types.py:127-214]()

### BaoStockAdapter Implementation

BaoStock provides free access to Chinese stock market data (SSE, SZSE) with historical K-line data.

#### Key Features

- **Supported Exchanges**: `Exchange.SSE` (Shanghai), `Exchange.SZSE` (Shenzhen)
- **Asset Types**: `STOCK`, `INDEX`, `ETF`
- **Data Coverage**: Historical K-line data, basic stock info, no real-time quotes (uses latest daily close as "current")
- **Thread Safety**: Uses `_baostock_lock` for global session state

#### Ticker Validation

```python
def validate_ticker(self, ticker: str) -> bool:
    """Validate ticker format: SSE:600000 or SZSE:000001"""
    result = self._get_exchange_and_ticker_code(ticker)  # Returns ("SSE", "sh.600000")
    if result is None:
        return False
    
    exchange, baostock_code = result
    
    # Must be SSE or SZSE and code must be 9 chars (e.g., "sh.600000")
    return exchange in [Exchange.SSE, Exchange.SZSE] and len(baostock_code) == 9
```

**Implementation**: [python/valuecell/adapters/assets/baostock_adapter.py:80-106]()

#### Historical Data Intervals

BaoStock supports different intervals with source-specific API methods:

| Interval | BaoStock Frequency | API Method |
|----------|-------------------|------------|
| `5m`, `15m`, `30m`, `60m` | `"5"`, `"15"`, `"30"`, `"60"` | `query_history_k_data()` (minute data) |
| `1d` | `"d"` | `query_history_k_data_plus()` (daily data) |
| `1w` | `"w"` | `query_history_k_data_plus()` (weekly data) |
| `1mo` | `"m"` | `query_history_k_data_plus()` (monthly data) |

**Implementation**: [python/valuecell/adapters/assets/baostock_adapter.py:195-231]()

#### Thread Safety Wrapper

BaoStock uses global session state, requiring synchronization:

```python
def _baostock_api_call_wrapper(self, func: Callable) -> Any:
    """Thread-safe wrapper for BaoStock API calls with timeout"""
    with _baostock_lock:  # Global lock
        try:
            # Login to BaoStock (establishes session)
            lg = bs.login()
            if lg.error_code != "0":
                logger.error(f"BaoStock login failed: {lg.error_msg}")
                return None
            
            # Execute API call with timeout (default 10s)
            result = func_timeout(self.timeout, func)
            return result
        finally:
            bs.logout()  # Always logout to clean session
```

**Implementation**: [python/valuecell/adapters/assets/baostock_adapter.py]() (method exists but not in provided excerpt)

**Sources**: [python/valuecell/adapters/assets/baostock_adapter.py:1-617]()

### Adapter Configuration

Adapters are configured via `python/configs/assets/` (not provided in files, but referenced in code structure). Configuration includes:

- **Timeout settings** - API call timeout durations
- **Exchange mappings** - Internal exchange codes to source-specific codes
- **Interval mappings** - Standard intervals to source-specific frequency codes
- **Asset type filters** - Which asset types are supported by each source

**Sources**: [python/valuecell/adapters/assets/baostock_adapter.py:60-78]()

---

## Configuration Best Practices

### Environment Variables vs YAML

| Use Environment Variables For | Use YAML For |
|-------------------------------|--------------|
| API keys and secrets | Default model selections |
| Deployment-specific URLs | Model parameter defaults |
| Runtime overrides (CI/CD) | Provider capability documentation |
| User preferences (language, timezone) | Exchange/interval mappings |

### Provider Fallback Strategy

Configure fallback providers in order of preference:

```bash
# .env file
PRIMARY_PROVIDER=openrouter
FALLBACK_PROVIDERS=google,siliconflow,openai
```

The factory will try providers in order until one succeeds. This ensures high availability even if a provider is down.

### Agent-Specific Model Overrides

Agents can specify provider-specific model mappings for intelligent fallback:

```yaml
# configs/agents/research_agent.yaml
models:
  primary:
    model_id: anthropic/claude-3.5-sonnet  # OpenRouter model
    provider: openrouter
    provider_models:
      siliconflow: deepseek-ai/DeepSeek-V3.1-Terminus
      google: gemini-2.0-flash-exp
```

When OpenRouter fails, the factory uses DeepSeek on SiliconFlow or Gemini on Google as fallback.

**Sources**: [python/valuecell/config/manager.py:48-63](), [python/valuecell/adapters/models/factory.py:610-705]()

### Cache Invalidation

The configuration system uses caching for performance. To force reload after manual edits:

```python
from valuecell.config.loader import get_config_loader
from valuecell.config.manager import get_config_manager

# Clear ConfigLoader cache (file-level)
loader = get_config_loader()
loader.clear_cache()

# Reload ConfigManager (re-parses all configs)
manager = get_config_manager()
manager._config = manager.loader.load_config()
```

The Models API automatically performs this refresh after updates.

**Sources**: [python/valuecell/server/api/routers/models.py:95-99]()

---

## Related Pages

- **[Configuration Hierarchy](#2.1)** - Detailed priority resolution rules and placeholder syntax
- **[LLM Provider Management](#2.2)** - Provider implementations, factory pattern, and fallback logic
- **[Asset Data Adapters](#2.3)** - Market data source integration and ticker format specifications
- **[Agent Framework](#3.2)** - How agents consume configuration and override settings
- **[Environment Configuration](#5.1)** - Deployment-specific setup procedures and environment variables reference

---

