<!-- source: DeepWiki mcp.deepwiki.com · repo JusticeRage/Gepetto · page 5 Model Integrations · fetched 2026-11-16 -->

# Model Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gepetto/config.ini](gepetto/config.ini)
- [gepetto/models/base.py](gepetto/models/base.py)
- [gepetto/models/kluster.py](gepetto/models/kluster.py)

</details>



This page provides a comprehensive overview of all Language Model (LLM) integrations supported by the Gepetto plugin. It explains the architecture of how various models are integrated, configured, and used within the system. For specific configuration instructions, see [Installation and Configuration](#2). For details on how to select and manage models within the UI, see [Model Selection and Management](#4.4).

## Architecture Overview

Gepetto employs a plugin architecture that supports multiple LLM providers through a common interface. This architecture enables users to switch seamlessly between different models while maintaining consistent functionality.

```mermaid
graph TD
    subgraph "LanguageModel System"
        LMBase["LanguageModel (base.py)"]
        ModelMgr["Model Manager"]
        
        subgraph "OpenAI-Compatible Models"
            GPT["GPT (openai.py)"]
            AzureOpenAI["AzureOpenAI"]
            Groq["Groq"]
            Together["Together"]
            NovitaAI["NovitaAI"]
            Kluster["Kluster"]
            DeepSeek["DeepSeek"]
            OpenRouter["OpenRouter"]
            SiliconFlow["SiliconFlow"]
            Aliyun["Aliyun"]
            OpenAICompatible["OpenAICompatible"]
        end
        
        subgraph "Other Model Interfaces"
            Ollama["Ollama"]
            LMStudio["LMStudio"]
        end
    end
    
    Config["Configuration System"]
    UIMenu["UI Model Selection Menu"]
    
    %% Relationships
    LMBase <-- "Inherits" --- GPT
    LMBase <-- "Inherits" --- Ollama
    LMBase <-- "Inherits" --- LMStudio
    
    GPT <-- "Inherits" --- AzureOpenAI
    GPT <-- "Inherits" --- Groq
    GPT <-- "Inherits" --- Together
    GPT <-- "Inherits" --- NovitaAI
    GPT <-- "Inherits" --- Kluster
    GPT <-- "Inherits" --- DeepSeek
    GPT <-- "Inherits" --- OpenRouter
    GPT <-- "Inherits" --- SiliconFlow
    GPT <-- "Inherits" --- Aliyun
    GPT <-- "Inherits" --- OpenAICompatible
    
    ModelMgr --- LMBase
    ModelMgr --- Config
    ModelMgr --- UIMenu
```

Sources: [gepetto/models/base.py:1-28](), [gepetto/models/kluster.py:1-68](), [README.md:28-69]()

## Base Model Interface

All model integrations in Gepetto implement a common interface defined by the abstract `LanguageModel` class. This ensures consistent functionality across different providers.

```mermaid
classDiagram
    class LanguageModel {
        <<abstract>>
        +query_model_async(query, cb, stream, additional_model_options)
        +get_menu_name()* string
        +supported_models()* list
        +is_configured_properly()* bool
        +__eq__(other)
        +__hash__()
    }
    
    class GPT {
        -model: string
        -client: openai.OpenAI
        +query_model(query, cb, stream, additional_model_options)
        +query_model_async(query, cb, stream, additional_model_options)
    }
    
    class Ollama {
        +get_menu_name() string
        +supported_models() list
        +is_configured_properly() bool
        +query_model() override
    }
    
    class LMStudio {
        +get_menu_name() string
        +supported_models() list
        +is_configured_properly() bool
        +query_model() override
    }
    
    LanguageModel <|-- GPT
    LanguageModel <|-- Ollama
    LanguageModel <|-- LMStudio
```

Sources: [gepetto/models/base.py:1-28]()

The abstract base class requires all model implementations to provide:

1. `query_model_async()` - Sends queries to the model and processes responses asynchronously
2. `supported_models()` - Returns a list of model identifiers supported by this provider
3. `get_menu_name()` - Returns the display name shown in the UI menu
4. `is_configured_properly()` - Validates whether the necessary configuration is present

## Supported Model Providers

Gepetto supports a variety of model providers, each implementing the common `LanguageModel` interface.

### OpenAI-Compatible Models

Many of the supported models use the OpenAI API format, inheriting from the `GPT` class which itself extends `LanguageModel`.

| Provider | Base URL | Models | Configuration Section |
|----------|----------|--------|------------------------|
| OpenAI | api.openai.com | gpt-3.5-turbo-0125, gpt-4-turbo, gpt-4o | [OpenAI] |
| Azure OpenAI | Custom Azure endpoint | gpt-35-turbo, gpt-35-turbo-1106, gpt-35-turbo-16k, gpt-4-turbo | [AzureOpenAI] |
| Groq | api.groq.com | llama-3.1-70b-versatile, llama-3.2-90b-text-preview, mixtral-8x7b-32768 | [Groq] |
| Together | api.together.ai | mistralai/Mixtral-8x22B-Instruct-v0.1 | [Together] |
| NovitaAI | Custom endpoint | deepseek/deepseek-r1, deepseek/deepseek-v3, meta-llama models | [NovitaAI] |
| Kluster.ai | api.kluster.ai | Various models including DeepSeek, Meta-Llama, Gemma | [Kluster] |
| DeepSeek | Custom endpoint | DeepSeek models | [DeepSeek] |
| OpenRouter | Custom endpoint | Various models | [OpenRouter] |
| SiliconFlow | Custom endpoint | Various models | [SiliconFlow] |
| Aliyun | Custom endpoint | Various models | [Aliyun] |
| OpenAICompatible | Custom endpoint | User-defined models | [OpenAICompatible] |

Sources: [gepetto/config.ini:10-118](), [README.md:28-69]()

### Local Model Providers

Gepetto also supports locally-hosted models through specialized interfaces:

| Provider | Interface | Configuration |
|----------|-----------|---------------|
| Ollama | REST API endpoint | [Ollama] section, default endpoint at http://localhost:11434 |
| LM Studio | REST API endpoint | [LMStudio] section, requires LM Studio Developer server running |

Sources: [gepetto/config.ini:52-56](), [README.md:40-42](), [README.md:64-65]()

## Configuration System

Model integrations are configured through the `config.ini` file, which contains sections for each supported provider.

```mermaid
graph TD
    subgraph "Configuration Flow"
        ConfigFile["config.ini"]
        EnvVars["Environment Variables"]
        ConfigObj["Config Object"]
        ModelInit["Model Initialization"]
        
        ConfigFile --> ConfigObj
        EnvVars --> ConfigObj
        ConfigObj --> ModelInit
    end
    
    subgraph "Config Sections"
        GepettoSection["[Gepetto] Section"]
        OpenAISection["[OpenAI] Section"]
        AzureSection["[AzureOpenAI] Section"]
        GroqSection["[Groq] Section"]
        TogetherSection["[Together] Section"]
        OllamaSection["[Ollama] Section"]
        LMStudioSection["[LMStudio] Section"]
        OtherSections["Other Provider Sections"]
    end
    
    ConfigFile --- GepettoSection
    ConfigFile --- OpenAISection
    ConfigFile --- AzureSection
    ConfigFile --- GroqSection
    ConfigFile --- TogetherSection
    ConfigFile --- OllamaSection
    ConfigFile --- LMStudioSection
    ConfigFile --- OtherSections
```

Sources: [gepetto/config.ini:1-118]()

Each provider section typically contains:

1. `API_KEY` - Authentication key for the provider
2. `BASE_URL` - Endpoint URL (often allows redirection to alternative/local endpoints)
3. `MODELS` - Optional list of supported models to display in the UI

The configuration can be accessed using `gepetto.config.get_config(section, key, default)` method, which will check both the config file and environment variables.

## Model Registration and Selection

Models are registered with the Model Manager and made available for selection in the UI.

```mermaid
sequenceDiagram
    participant ModelClass as "Model Class"
    participant ModelMgr as "Model Manager"
    participant Config as "Config System"
    participant UI as "UI Menu System"
    
    ModelClass->>ModelMgr: register_model(ModelClass)
    Note over ModelMgr: Stores reference to model class
    
    UI->>ModelMgr: get_available_models()
    ModelMgr->>ModelClass: is_configured_properly()
    ModelClass->>Config: get_config(section, key)
    Config-->>ModelClass: configuration value
    ModelClass-->>ModelMgr: configuration status
    
    ModelMgr->>ModelClass: supported_models()
    ModelClass-->>ModelMgr: list of supported models
    
    ModelMgr-->>UI: list of available models
    
    UI->>ModelMgr: set_current_model(model_name)
    ModelMgr->>ModelClass: instantiate(model_name)
    ModelClass-->>ModelMgr: model instance
    ModelMgr-->>UI: success/failure
```

Sources: [gepetto/models/kluster.py:67-67](), [gepetto/models/base.py:1-28]()

## Model Implementation Example

Kluster.ai provides a good example of a typical model integration:

```mermaid
classDiagram
    class LanguageModel {
        <<abstract>>
        +query_model_async(query, cb, stream, additional_model_options)
        +get_menu_name()* string
        +supported_models()* list
        +is_configured_properly()* bool
    }
    
    class GPT {
        -model: string
        -client: openai.OpenAI
        +query_model()
        +query_model_async()
    }
    
    class Kluster {
        +get_menu_name() string
        +supported_models() list
        +is_configured_properly() bool
        -__init__(model)
    }
    
    LanguageModel <|-- GPT
    GPT <|-- Kluster
    
    note for Kluster "1. Inherits from GPT\n2. Provides configuration\n3. Registers with model manager"
```

Sources: [gepetto/models/kluster.py:1-68]()

The Kluster class demonstrates several common patterns:

1. It inherits from `GPT` which provides OpenAI-compatible functionality
2. It implements required methods: `get_menu_name()`, `supported_models()`, and `is_configured_properly()`
3. It initializes the OpenAI client with provider-specific parameters
4. It registers itself with the model manager at module import time

## Adding New Model Providers

For information on extending Gepetto with new model providers, see [Adding New Model Providers](#7.1).

Sources: [README.md:67-69]()

---

