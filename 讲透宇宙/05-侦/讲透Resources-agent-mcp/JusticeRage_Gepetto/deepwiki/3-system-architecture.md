<!-- source: DeepWiki mcp.deepwiki.com · repo JusticeRage/Gepetto · page 3 System Architecture · fetched 2026-11-16 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [gepetto.py](gepetto.py)
- [gepetto/config.py](gepetto/config.py)
- [gepetto/models/base.py](gepetto/models/base.py)
- [gepetto/models/kluster.py](gepetto/models/kluster.py)
- [readme/comparison.png](readme/comparison.png)
- [readme/usage.png](readme/usage.png)

</details>



This document describes the overall architecture of the Gepetto plugin, explaining its main components and how they interact with each other. For detailed information about the plugin initialization process, see [Plugin Initialization Flow](#3.1). For specifics on how language models are managed, see [Model Management System](#3.2).

## Overview

Gepetto is a Python plugin for IDA Pro that leverages large language models (LLMs) to enhance reverse engineering workflows. The plugin integrates with the IDA Pro environment and connects to various LLM providers to analyze decompiled code and provide contextual understanding.

Sources: [gepetto.py](), [README.md:1-9]()

## High-Level Component Architecture

The architecture of Gepetto can be divided into three main layers:

1. **IDA Pro Environment**: The host application that Gepetto extends
2. **Gepetto Plugin**: The core plugin components 
3. **LLM Services**: External LLM providers that Gepetto connects to

The following diagram illustrates these components and their relationships:

```mermaid
graph TD
    subgraph "IDA_Pro_Environment"
        IdaAPI["IDA API"]
        IdaUI["IDA UI"]
        Decompiler["HexRays Decompiler"]
    end

    subgraph "Gepetto_Plugin"
        EntryPoint["gepetto.py (Entry Point)"]
        ConfigSystem["Configuration System"]
        UISystem["UI Integration"]
        ModelSystem["Model System"]
        
        subgraph "ConfigSystem"
            ConfigManager["config.py"]
            ConfigFile["config.ini"]
        end
        
        subgraph "UISystem"
            GepettoUI["ui.py (GepettoPlugin)"]
            Handlers["handlers.py"]
            CLI["cli.py"]
        end
        
        subgraph "ModelSystem"
            ModelBase["base.py (LanguageModel)"]
            ModelManager["model_manager.py"]
            ModelProviders["Provider Implementations"]
        end
    end

    subgraph "LLM_Services"
        OpenAIAPI["OpenAI API"]
        AzureAPI["Azure OpenAI API"]
        OllamaAPI["Ollama Local API"]
        OtherAPIs["Other LLM APIs"]
    end

    %% Core relationships
    EntryPoint -->|"1. loads"| ConfigSystem
    EntryPoint -->|"2. initializes"| UISystem
    ConfigSystem -->|"loads"| ModelSystem
    
    %% Configuration relationships
    ConfigManager -->|"parses"| ConfigFile
    ConfigManager -->|"provides settings to"| ModelSystem
    ConfigManager -->|"configures"| UISystem
    
    %% UI relationships
    GepettoUI -->|"registers actions"| IdaUI
    GepettoUI -->|"uses"| Handlers
    GepettoUI -->|"registers"| CLI
    Handlers -->|"interacts with"| IdaAPI
    Handlers -->|"gets code from"| Decompiler
    
    %% Model relationships
    ModelManager -->|"instantiates"| ModelBase
    ModelBase -->|"extended by"| ModelProviders
    ModelProviders -->|"connects to"| OpenAIAPI
    ModelProviders -->|"connects to"| AzureAPI
    ModelProviders -->|"connects to"| OllamaAPI
    ModelProviders -->|"connects to"| OtherAPIs
```

Sources: [gepetto.py](), [gepetto/config.py](), [gepetto/models/base.py]()

## Core Components

### Entry Point (gepetto.py)

The `gepetto.py` file serves as the plugin's entry point. It contains the `PLUGIN_ENTRY()` function that IDA Pro calls when loading plugins. This function:

1. Loads the configuration
2. Initializes the Gepetto plugin UI
3. Returns the plugin instance to IDA Pro

```python
def PLUGIN_ENTRY():
    gepetto.config.load_config()  # Loads configuration data from gepetto/config.ini
    from gepetto.ida.ui import GepettoPlugin
    return GepettoPlugin()
```

Sources: [gepetto.py:4-10]()

### Configuration System

The configuration system is responsible for loading settings from the configuration file and providing them to other components of the plugin.

#### Configuration Manager (config.py)

The `config.py` file contains functions to:
- Load and parse the configuration file
- Set up translations based on the selected language
- Initialize the selected LLM model
- Provide a centralized access point for configuration values

Key functions:
- `load_config()`: Loads configuration and initializes models
- `get_config()`: Retrieves configuration values with fallbacks
- `update_config()`: Updates configuration entries

Sources: [gepetto/config.py:11-82]()

#### Configuration File (config.ini)

The `config.ini` file stores user settings including:
- API keys for LLM providers
- Selected language model
- Interface language
- Proxy settings
- Model-specific settings

Sources: [README.md:23-26]()

### Model System

The model system provides a unified interface for interacting with different LLM providers.

#### Model Base Class (base.py)

The `LanguageModel` abstract base class defines the interface that all model implementations must follow:

```mermaid
classDiagram
    class "LanguageModel" {
        <<abstract>>
        +query_model_async(query, cb, stream, additional_model_options)
        +get_menu_name()* string
        +supported_models()* list
        +is_configured_properly()* bool
        +__eq__(other)
        +__hash__()
    }
    
    class "GPT" {
        -model: string
        -client: openai.OpenAI
        +query_model(query, cb, stream, additional_model_options)
        +query_model_async(query, cb, stream, additional_model_options)
    }
    
    class "LMStudio" {
        +get_menu_name()
        +supported_models()
        +is_configured_properly()
        +query_model()
    }
    
    class "Ollama" {
        +get_menu_name()
        +supported_models()
        +is_configured_properly()
        +query_model()
    }
    
    class "AzureOpenAI" {
        +get_menu_name()
        +supported_models()
        +is_configured_properly()
    }
    
    class "OtherProviders" {
        +get_menu_name()
        +supported_models()
        +is_configured_properly()
    }
    
    "LanguageModel" <|-- "GPT"
    "LanguageModel" <|-- "LMStudio"
    "LanguageModel" <|-- "Ollama"
    "GPT" <|-- "AzureOpenAI"
    "GPT" <|-- "OtherProviders"
```

The `LanguageModel` class defines the following abstract methods:
- `query_model_async()`: Asynchronously sends a query to the model
- `get_menu_name()`: Returns the display name for the model provider
- `supported_models()`: Returns a list of supported models
- `is_configured_properly()`: Checks if the provider is properly configured

Sources: [gepetto/models/base.py:1-28]()

#### Model Manager

The model manager is responsible for:
- Loading available models
- Instantiating the requested model
- Providing fallback mechanisms when models fail to initialize
- Registering new model providers

Sources: [gepetto/config.py:11-42]()

#### Model Providers

Gepetto supports various LLM providers, each implemented as a subclass of `LanguageModel`. Most cloud-based providers extend the `GPT` class, which provides common functionality.

For example, the Kluster provider implementation:

```python
class Kluster(GPT):
    @staticmethod
    def get_menu_name() -> str:
        return "Kluster.ai"

    @staticmethod
    def supported_models():
        # Check if custom models are defined in config
        # If not, use the default models
        config_models = gepetto.config.get_config("Kluster", "MODELS")
        if config_models:
            try:
                return json.loads(config_models)
            except json.JSONDecodeError:
                # If it's not valid JSON, treat it as comma-separated list
                return [model.strip() for model in config_models.split(",")]
        return DEFAULT_MODELS

    @staticmethod
    def is_configured_properly() -> bool:
        # The plugin is configured properly if the API key is provided
        return bool(gepetto.config.get_config("Kluster", "API_KEY"))
```

Sources: [gepetto/models/kluster.py:23-44]()

### UI System

The UI system integrates Gepetto into the IDA Pro interface.

#### GepettoPlugin (ui.py)

The `GepettoPlugin` class is the main plugin class that IDA Pro interacts with. It:
- Registers plugin actions and hooks
- Creates the plugin menu
- Integrates with the IDA Pro context menu
- Manages the CLI integration

Sources: [gepetto.py:9-10]()

#### Action Handlers (handlers.py)

The handlers implement the actual functionality of the plugin, such as:
- Extracting decompiled function code
- Formulating prompts for the LLM
- Processing LLM responses
- Applying changes to IDA Pro (renaming variables, adding comments)

Sources: [README.md:83-96]()

#### CLI Interface (cli.py)

The CLI interface allows users to directly interact with the LLM from within IDA Pro, sending custom queries and receiving responses.

Sources: [README.md:82-85]()

## Data Flow

The following diagram illustrates how data flows through the system when a user interacts with Gepetto:

```mermaid
sequenceDiagram
    participant "User" as User
    participant "IDA Pro" as IDA
    participant "GepettoUI" as UI
    participant "Handler" as Handler
    participant "ModelManager" as ModelManager
    participant "LLM" as LLM
    
    User->>IDA: Selects function
    User->>IDA: Invokes Gepetto action
    IDA->>UI: Triggers action
    UI->>Handler: Processes action request
    Handler->>IDA: Gets decompiled code
    
    Handler->>ModelManager: Prepares prompt
    ModelManager->>LLM: Sends query
    
    alt Streaming response
        LLM-->>ModelManager: Streams tokens
        ModelManager-->>Handler: Forwards tokens
        Handler-->>UI: Updates UI progressively
    else Complete response
        LLM-->>ModelManager: Returns complete response
        ModelManager-->>Handler: Returns processed result
    end
    
    Handler->>IDA: Applies changes (comments, renames)
    UI-->>User: Shows result
```

Sources: [README.md:71-76]()

## Language Model Integration

Gepetto integrates with multiple LLM providers through a common interface. The following diagram shows how a user request flows through the model system:

```mermaid
graph TD
    subgraph "User_Request"
        Action["User Action (Explain/Rename/Generate)"]
        Function["Selected Function in IDA"]
    end
    
    subgraph "Request_Processing"
        Handler["Action Handler"]
        Prompt["Prompt Construction"]
    end
    
    subgraph "Model_System"
        ModelManager["Model Manager"]
        ActiveModel["Active LLM Model"]
        APIClient["Provider API Client"]
    end
    
    subgraph "Response_Processing"
        Parser["Response Parser"]
        Renderer["Response Renderer"]
    end
    
    subgraph "IDA_Integration"
        Comment["Add Function Comment"]
        Rename["Rename Variables"]
        Output["Output Window"]
    end
    
    Action -->|"triggers"| Handler
    Function -->|"provides code to"| Handler
    Handler -->|"creates"| Prompt
    Prompt -->|"sends to"| ModelManager
    ModelManager -->|"routes to"| ActiveModel
    ActiveModel -->|"calls"| APIClient
    APIClient -->|"receives"| Parser
    Parser -->|"formats"| Renderer
    
    Renderer -->|"updates"| Comment
    Renderer -->|"performs"| Rename
    Renderer -->|"displays in"| Output
```

Sources: [gepetto/models/base.py:1-28](), [gepetto/models/kluster.py:23-44]()

## Localization System

Gepetto includes a localization system that allows the plugin to be used in different languages. 

- Translations are stored in `.po` files in the `gepetto/locales` directory
- The selected language is configured in the `config.ini` file
- Translations are applied when the plugin is loaded

Sources: [gepetto/config.py:21-27](), [README.md:105-119]()

## Extension Points

Gepetto is designed to be extensible, particularly for adding new LLM providers. The key extension points are:

1. **Adding New Model Providers**: Create a new class that extends `LanguageModel` or `GPT` and register it with the model manager
2. **Extending UI Actions**: Add new actions to the UI system
3. **Adding New Features**: Implement new handlers for additional functionality

Sources: [README.md:67-69]()

## Summary

Gepetto's architecture is organized around several key components that work together to provide LLM-powered analysis of decompiled code:

1. The Entry Point initializes the plugin and loads configuration
2. The Configuration System manages settings and preferences
3. The Model System provides a unified interface to various LLM providers
4. The UI System integrates with IDA Pro and handles user interactions
5. The Localization System enables multilingual support

These components are designed with modularity in mind, allowing for easy extension, particularly for adding support for new LLM providers.

---

