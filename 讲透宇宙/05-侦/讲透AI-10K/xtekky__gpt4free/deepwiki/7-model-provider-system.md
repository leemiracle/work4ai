<!-- source: DeepWiki mcp.deepwiki.com · repo xtekky/gpt4free · page 7 Model & Provider System · fetched 2026-11-19 -->

# Model & Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/__init__.py](g4f/Provider/__init__.py)
- [g4f/Provider/needs_auth/__init__.py](g4f/Provider/needs_auth/__init__.py)
- [g4f/models.py](g4f/models.py)
- [g4f/providers/any_model_map.py](g4f/providers/any_model_map.py)
- [g4f/providers/any_provider.py](g4f/providers/any_provider.py)

</details>



The Model & Provider System is the core routing and selection mechanism in `g4f` that maps AI model names to appropriate provider implementations. This system manages predefined models, dynamically discovers provider capabilities, implements automatic failover across providers, and normalizes model names for consistent access across the unified API.

For information about specific provider implementations, see [Provider Implementations](#8). For details on authentication strategies used by providers, see [Authentication & Session Management](#9). For HTTP API endpoints that expose this system, see [API Endpoints](#5.2).

---

## Model Registry Architecture

The `ModelRegistry` class provides centralized model discovery and lookup functionality. Models auto-register themselves upon instantiation via the `__post_init__` method in the `Model` dataclass [g4f/models.py:91-95]().

### Model Registration Flow

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        UserReq["User requests 'gpt-4o'"]
    end

    subgraph "Code Entity Space"
        ModelDef["g4f.models.gpt_4o = VisionModel(...)"]
        PostInit["Model.__post_init__()"]
        Register["ModelRegistry.register()"]
        Registry["ModelRegistry._models : Dict[str, Model]"]
        Aliases["ModelRegistry._aliases : Dict[str, str]"]
        
        ModelDef --> PostInit
        PostInit --> Register
        Register --> Registry
        Register --> Aliases
        
        UserReq -->|"ModelRegistry.get('gpt-4o')"| Registry
    end
```

**Model Registration Process**

Sources: [g4f/models.py:10-43](), [g4f/models.py:91-95]()

The registration system uses a dataclass pattern with automatic discovery:

| Component | File Location | Purpose |
|-----------|---------------|---------|
| `ModelRegistry` | [g4f/models.py:10-68]() | Centralized registry with `_models` and `_aliases` dicts. |
| `Model.__post_init__()` | [g4f/models.py:91-95]() | Auto-registration hook called after model instantiation. |
| `ModelRegistry.register()` | [g4f/models.py:17-24]() | Adds model to registry and processes aliases. |
| `ModelRegistry.get()` | [g4f/models.py:26-32]() | Retrieves model by name or alias. |

**Model Class Hierarchy**

```mermaid
classDiagram
    class Model {
        +str name
        +str base_provider
        +ProviderType best_provider
        +str long_name
        +__post_init__()
        +get_long_name()
    }
    
    class ImageModel {
        <<ImageModel>>
    }
    
    class AudioModel {
        <<AudioModel>>
    }
    
    class VideoModel {
        <<VideoModel>>
    }
    
    class VisionModel {
        <<VisionModel>>
    }
    
    Model <|-- ImageModel
    Model <|-- AudioModel
    Model <|-- VideoModel
    Model <|-- VisionModel
    
    Model --> ModelRegistry : "registers via __post_init__"
```

Sources: [g4f/models.py:71-115]()

Model specializations (`ImageModel`, `AudioModel`, `VideoModel`, `VisionModel`) inherit from `Model` and are used to categorize models by capability. These types are checked during provider selection to route requests appropriately. 

For details on how models are registered, stored, queried, and aliased, see [Model Registry](#7.1).

Sources: [g4f/models.py:10-115]()

---

## Provider Selection & AnyProvider

`AnyProvider` implements dynamic provider selection based on model name, media type, and provider availability. It utilizes a `model_map` generated from registered models and provider capabilities.

### AnyProvider Selection Logic

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        Input["User Input: 'Generate an image of a cat'"]
    end

    subgraph "Code Entity Space"
        Request["AnyProvider.create_async_generator()"]
        CheckMedia{"is_data_an_audio() / media_type?"}
        
        SelectSpecial["Select specialized providers:<br/>- Image: PollinationsImage<br/>- Audio: OpenAIFM"]
        
        CheckModelMap["g4f.providers.any_model_map.model_map"]
        GetProviders["Extract providers from model_map"]
        
        FilterWorking["Filter: provider.working == True"]
        
        Delegate["Execute via RetryProvider/RotatedProvider"]
        
        Input --> Request
        Request --> CheckMedia
        CheckMedia -->|Yes| SelectSpecial
        CheckMedia -->|No| CheckModelMap
        
        SelectSpecial --> FilterWorking
        CheckModelMap --> GetProviders
        GetProviders --> FilterWorking
        FilterWorking --> Delegate
    end
```

Sources: [g4f/providers/any_provider.py:8-31](), [g4f/providers/any_provider.py:140-170]()

The system uses a mixin `AnyModelProviderMixin` to maintain `model_map`, `image_models`, and `vision_models` by scanning registered models and provider attributes [g4f/providers/any_provider.py:83-138](). 

For the AnyProvider routing system, `model_map`, and intelligent provider selection details, see [Provider Selection & AnyProvider](#7.2).

Sources: [g4f/providers/any_provider.py:83-138]()

---

## Retry & Failover Logic

The system provides several retry strategies implemented as provider wrappers in `g4f/Provider/` and retry modules.

### Retry Provider Hierarchy

```mermaid
classDiagram
    class BaseProvider {
        <<interface>>
    }
    
    class RotatedProvider {
        +int current_index
        +bool shuffle
        +_rotate_provider()
    }
    
    class IterListProvider {
        +bool shuffle
        +get_providers()
    }
    
    class RetryProvider {
        +int max_retries
    }
    
    BaseProvider <|-- RotatedProvider
    BaseProvider <|-- IterListProvider
    IterListProvider <|-- RetryProvider
```

Sources: [g4f/Provider/__init__.py:5-7]()

- **RotatedProvider**: Rotates through a list of providers, attempting one per request to distribute load.
- **IterListProvider**: Iterates through providers in a single request until one succeeds. It is the primary mechanism for the `best_provider` field in `g4f/models.py`.
- **RetryProvider**: Extends iteration logic with specific retry counts and error handling.

For detailed failover logic, circuit breakers, and error handling strategies, see [Retry & Failover Logic](#7.3).

Sources: [g4f/Provider/__init__.py:5-7]()

---

## Provider Base Classes

All providers must implement the `BaseProvider` interface and typically extend `AsyncGeneratorProvider` or use `ProviderModelMixin`.

| Class | Purpose | File Location |
|-------|---------|---------------|
| `BaseProvider` | Top-level interface for all providers | [g4f/Provider/__init__.py:5]() |
| `AsyncGeneratorProvider` | Standard for streaming providers | [g4f/Provider/__init__.py:7]() |
| `ProviderModelMixin` | Mixin for model-related methods and registry | [g4f/providers/any_provider.py:83]() |

For implementation details, base classes, and interface contracts, see [Provider Base Classes](#7.4).

Sources: [g4f/Provider/__init__.py:5-7](), [g4f/providers/any_provider.py:83]()

---

## Model Name Normalization

The system normalizes model names to ensure consistent mapping across different providers that might name the same model differently. This involves alias resolution and standardizing strings via normalization utilities.

The `ModelRegistry` handles aliases defined during model instantiation, allowing users to request a common name and have it resolved to the correct canonical model object. The `any_model_map.py` file serves as a static cache of these normalized mappings, associating model keys with provider-specific strings [g4f/providers/any_model_map.py:5-212]().

For the full list of normalization rules, `clean_name` functions, and alias resolution logic, see [Model Name Normalization](#7.5).

Sources: [g4f/models.py:17-32](), [g4f/providers/any_model_map.py:5-212]()

---

