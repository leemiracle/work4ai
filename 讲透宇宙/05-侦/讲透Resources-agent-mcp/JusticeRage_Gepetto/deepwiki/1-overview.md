<!-- source: DeepWiki mcp.deepwiki.com · repo JusticeRage/Gepetto · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [gepetto.py](gepetto.py)
- [gepetto/models/kluster.py](gepetto/models/kluster.py)
- [readme/comparison.png](readme/comparison.png)
- [readme/usage.png](readme/usage.png)

</details>



This document provides an overview of Gepetto, a Python plugin for IDA Pro that leverages large language models (LLMs) to enhance the reverse engineering process by providing contextual understanding of decompiled functions. For detailed installation instructions, see [Installation and Configuration](#2).

## Purpose and Features

Gepetto integrates with IDA Pro's decompiler to provide several key features:

1. **Function Explanation** - Automatically generates human-readable descriptions of what decompiled functions do
2. **Variable Renaming** - Suggests more meaningful names for variables based on their usage
3. **Code Generation** - Creates equivalent C or Python code from decompiled functions
4. **Command Line Interface** - Allows direct interaction with LLMs from within IDA Pro

The plugin supports multiple LLM providers, including cloud-based options (OpenAI, Azure OpenAI, Groq, etc.) and local models (via Ollama and LM Studio).

Sources: [README.md:3-5](), [README.md:71-85]()

## System Architecture

Gepetto's architecture consists of several core components that work together to provide LLM-assisted reverse engineering capabilities.

### High-Level Architecture

```mermaid
graph TD
    subgraph "IDA_Pro" ["IDA Pro Environment"]
        IdaApi["IDA API"]
        UI["IDA UI"]
        Decompiler["HexRays Decompiler"]
    end

    subgraph "Gepetto_Plugin" ["Gepetto Plugin"]
        EntryPoint["gepetto.py - Entry Point"]
        Config["gepetto/config.py"]
        ConfigINI["gepetto/config.ini"]
        UIIntegration["gepetto/ida/ui.py"]
        Handlers["gepetto/ida/handlers.py"]
        CLI["gepetto/ida/cli.py"]
        
        subgraph "ModelSystem" ["Model System"]
            ModelBase["LanguageModel (base.py)"]
            ModelManager["Model Manager"]
            LLMProviders["LLM Provider Implementations"]
        end
        
        Localization["Localization System"]
    end
    
    subgraph "External_Services" ["LLM Services"]
        CloudAPIs["Cloud LLM APIs"]
        LocalLLMs["Local LLM Deployments"]
    end
    
    EntryPoint --> Config
    Config --> ConfigINI
    EntryPoint --> UIIntegration
    UIIntegration --> Handlers
    UIIntegration --> CLI
    Config --> ModelManager
    
    ModelManager --> ModelBase
    ModelBase --> LLMProviders
    LLMProviders --> CloudAPIs
    LLMProviders --> LocalLLMs
    
    UIIntegration --> UI
    Handlers --> IdaApi
    Handlers --> Decompiler
    CLI --> IdaApi
    
    ConfigINI --> LLMProviders
```

Sources: [gepetto.py:1-10](), [README.md:9-12]()

### Plugin Initialization Flow

When IDA Pro loads the Gepetto plugin, the following sequence occurs:

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant Entry as "gepetto.py"
    participant Config as "config.py"
    participant UI as "ida/ui.py"
    participant Models as "Model Manager"
    
    IDA->>Entry: Load plugin (PLUGIN_ENTRY)
    Entry->>Config: load_config()
    Config->>Config: Parse config.ini
    Config->>Config: Setup translations
    Config->>Models: Load requested model
    Models-->>Config: Return initialized model
    Config-->>Entry: Configuration loaded
    
    Entry->>UI: Import GepettoPlugin
    Entry->>UI: Create plugin instance
    UI->>UI: Register actions
    UI->>UI: Generate model menu
    UI->>UI: Register context menu
    UI->>UI: Register CLI
    UI-->>Entry: Plugin initialized
    Entry-->>IDA: Return plugin instance
```

Sources: [gepetto.py:4-10]()

## Model Management System

Gepetto uses an object-oriented approach to support multiple LLM providers through a common interface. The abstract `LanguageModel` class defines the interface that all specific provider implementations must follow.

```mermaid
classDiagram
    class "LanguageModel" {
        <<abstract>>
        +query_model_async(query, cb, stream)
        +get_menu_name()* string
        +supported_models()* list
        +is_configured_properly()* bool
    }
    
    class "GPT" {
        -model: string
        -client: openai.OpenAI
        +query_model()
        +query_model_async()
    }
    
    class "LMStudio" {
        +get_menu_name() string
        +supported_models() list
        +is_configured_properly() bool
    }
    
    class "Ollama" {
        +get_menu_name() string
        +supported_models() list
        +is_configured_properly() bool
    }
    
    "LanguageModel" <|-- "GPT"
    "LanguageModel" <|-- "LMStudio"
    "LanguageModel" <|-- "Ollama"
    
    "GPT" <|-- "AzureOpenAI"
    "GPT" <|-- "Groq"
    "GPT" <|-- "Kluster"
    "GPT" <|-- "Together"
    "GPT" <|-- "NovitaAI"
    "GPT" <|-- "OpenRouter"
    "GPT" <|-- "DeepSeek"
```

Sources: [README.md:28-67](), [gepetto/models/kluster.py:1-67]()

## User Workflow

Gepetto integrates into IDA Pro's interface, providing access to its features through context menus and hotkeys.

```mermaid
sequenceDiagram
    participant User
    participant IDA as "IDA Pro UI"
    participant Gepetto as "Gepetto Plugin"
    participant LLM as "Language Model"
    
    User->>IDA: Select function in decompiler view
    User->>IDA: Right-click or use hotkey
    IDA->>Gepetto: Trigger action (explain/rename/generate)
    Gepetto->>Gepetto: Extract decompiled code
    Gepetto->>LLM: Send query with instructions
    LLM-->>Gepetto: Return response
    
    alt Explain Function
        Gepetto->>IDA: Add explanation as function comment
    else Rename Variables
        Gepetto->>IDA: Update variable names
    else Generate Code
        Gepetto->>IDA: Display generated code
    end
    
    IDA-->>User: Show updated view
```

Sources: [README.md:71-85](), [README.md:87-97]()

### Key Features in Action

The following table summarizes the main features and their corresponding user interactions:

| Feature | User Interaction | Hotkey | Description |
|---------|-----------------|--------|-------------|
| Explain Function | Context menu: "Explain function" | Ctrl+Alt+G | Adds a detailed explanation of the function's purpose as a comment |
| Rename Variables | Context menu: "Rename variables" | Ctrl+Alt+R | Suggests and applies more meaningful names to variables |
| Generate C Code | Context menu: "Generate C code" | - | Creates equivalent C code for the selected function |
| Generate Python Code | Context menu: "Generate Python code" | - | Creates equivalent Python code for the selected function |
| CLI Interface | Select "Gepetto" in input bar | - | Allows direct interaction with the LLM through text queries |

Sources: [README.md:87-97](), [README.md:71-85]()

## Supported LLM Providers

Gepetto supports a wide range of LLM providers, giving users flexibility in choosing the most appropriate model for their needs:

| Provider | Notable Models | Type |
|----------|---------------|------|
| OpenAI | gpt-3.5-turbo-0125, gpt-4-turbo, gpt-4o | Cloud |
| Azure OpenAI | gpt-35-turbo, gpt-4-turbo | Cloud |
| Ollama | Any locally deployed model | Local |
| LM Studio | Any locally deployed model | Local |
| Groq | llama-3.1-70b-versatile, mixtral-8x7b-32768 | Cloud |
| Together | mistralai/Mixtral-8x22B-Instruct-v0.1 | Cloud |
| Novita AI | deepseek/deepseek-r1, meta-llama/llama-3.1-70b-instruct | Cloud |
| Kluster.ai | Various Llama and DeepSeek models | Cloud |

Sources: [README.md:28-67](), [gepetto/models/kluster.py:9-21]()

## Configuration and Localization

Gepetto uses a configuration file (`gepetto/config.ini`) to store:
- API keys for LLM providers
- Default model selection
- Interface language preference
- Other plugin settings

The plugin supports multiple languages through its localization system, with translations stored in the `gepetto/locales` directory.

Sources: [README.md:23-26](), [README.md:106-119]()

## Limitations

- Gepetto requires the HexRays decompiler to function properly.
- As with any AI-generated content, the results should be critically evaluated for accuracy.

Sources: [README.md:101-103]()

## Summary

Gepetto brings the power of large language models to IDA Pro, enhancing reverse engineering by providing contextual understanding of decompiled functions. Its modular architecture supports multiple LLM providers, and its intuitive integration with IDA Pro makes it simple to use. For more detailed information about specific components and features, please refer to the other sections of this wiki.

---

