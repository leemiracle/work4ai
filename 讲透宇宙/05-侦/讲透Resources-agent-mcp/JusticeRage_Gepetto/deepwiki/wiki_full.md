# Page: Overview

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

# Page: Installation and Configuration

# Installation and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gepetto/config.ini](gepetto/config.ini)
- [gepetto/models/kluster.py](gepetto/models/kluster.py)
- [requirements.txt](requirements.txt)

</details>



This document provides detailed instructions for installing the Gepetto plugin for IDA Pro and configuring it to work with various LLM providers. It covers the setup process, dependency installation, and configuration of API credentials for different model providers. For information about specific LLM provider settings, see [Configuration File Reference](#2.1).

## Prerequisites

Before installing Gepetto, ensure you have:

- IDA Pro version 7.4 or higher
- The HexRays decompiler
- Python environment that matches IDA Pro's interpreter
- API keys for your desired LLM providers (OpenAI, Azure OpenAI, etc.)

## Installation Steps

```mermaid
flowchart TD
    A["Download Gepetto Plugin"] --> B["Locate IDA Plugins Folder"]
    B --> C["Copy Plugin Files to Folder"]
    C --> D["Install Python Requirements"]
    D --> E["Edit Configuration File"]
    E --> F["Start/Restart IDA Pro"]
    F --> G["Verify Installation"]

    B -- "Default Location" --> B1["Windows: %AppData%\Hex-Rays\IDA Pro\plugins"]
    D -- "Find IDA Python" --> D1["Check Registry: HKEY_CURRENT_USER\Software\Hex-Rays\IDA"]
    D1 --> D2["Run pip with IDA's Python"] 
```

### 1. Download the Plugin

First, download the Gepetto plugin from the GitHub repository. You need the main `gepetto.py` file and the entire `gepetto/` folder.

### 2. Locate Your IDA Plugins Folder

The plugin should be placed in your IDA Pro plugins folder:
- Windows: `%AppData%\Hex-Rays\IDA Pro\plugins` (typically `C:\Users\[username]\AppData\Roaming\Hex-Rays\IDA Pro\plugins`)
- You may need to create this folder if it doesn't exist

### 3. Copy Plugin Files

Copy the `gepetto.py` file and the `gepetto/` folder to your IDA plugins folder.

### 4. Install Dependencies

Gepetto requires several Python packages to communicate with LLM services. You need to install these packages using the IDA Pro Python interpreter:

1. Identify which Python interpreter IDA is using by checking the registry key:
   `Computer\HKEY_CURRENT_USER\Software\Hex-Rays\IDA`
   (default on Windows: `%LOCALAPPDATA%\Programs\Python\Python39`)

2. Install the required packages using pip:
   ```
   [path/to/python] -m pip install -r requirements.txt
   ```

The required packages include:
- openai (version 1.0.0 or higher)
- groq (version 0.8.0 or higher)
- together (version 1.2.0 or higher)
- ollama (version 0.4.5 or higher)
- azure-identity (version 1.21.0 or higher)

Sources: [README.md:9-21](), [requirements.txt:1-5]()

## Configuration

The plugin uses a configuration file located at `gepetto/config.ini` to store API keys and other settings. You must edit this file to provide your API credentials before using the plugin.

```mermaid
flowchart LR
    subgraph "config.ini"
        A["Gepetto Section"] 
        B["Provider Sections"]
    end
    
    subgraph "Gepetto Settings"
        A --> A1["MODEL Selection"]
        A --> A2["LANGUAGE Setting"]
        A --> A3["PROXY Configuration"]
    end
    
    subgraph "Provider Configurations"
        B --> B1["OpenAI"]
        B --> B2["Azure OpenAI"]
        B --> B3["Local Models\nOllama/LM Studio"]
        B --> B4["Cloud Providers\nGroq/Together/etc."]
    end
    
    subgraph "Model System"
        C["Model Manager"]
        D["Language Model Classes"]
    end
    
    B1 --> D
    B2 --> D
    B3 --> D
    B4 --> D
    D --> C
    A1 --> C
```

### Basic Configuration

The main settings are in the `[Gepetto]` section of the config file:

```ini
[Gepetto]
MODEL = gpt-4o
LANGUAGE = 
PROXY = 
```

- `MODEL`: Default model to use (e.g., `gpt-4o`)
- `LANGUAGE`: Interface language (e.g., `fr_FR` for French, leave empty for English)
- `PROXY`: Optional proxy URL for routing requests

Sources: [gepetto/config.ini:1-8]()

### LLM Provider Configuration

#### OpenAI

```ini
[OpenAI]
API_KEY = your_api_key_here
BASE_URL = 
```

- `API_KEY`: Your OpenAI API key (can also be set via `OPENAI_API_KEY` environment variable)
- `BASE_URL`: Optional custom endpoint URL (typically left empty unless using a custom deployment)

Sources: [gepetto/config.ini:10-17]()

#### Azure OpenAI

```ini
[AzureOpenAI]
BASE_URL = your_azure_resource_url
API_KEY = your_azure_api_key
```

- `BASE_URL`: Your Azure OpenAI resource URL
- `API_KEY`: Your Azure API key (if not set, the plugin will use Entra ID authentication)

Sources: [gepetto/config.ini:19-24]()

#### Local Models

Gepetto supports locally hosted models through Ollama and LM Studio:

```ini
[Ollama]
HOST = http://localhost:11434

[LMStudio]
BASE_URL = 
```

- For Ollama, set `HOST` to the endpoint where Ollama is running
- For LM Studio, set `BASE_URL` to the LM Studio Developer server URL

Sources: [gepetto/config.ini:52-54](), [gepetto/config.ini:26-27]()

#### Cloud Providers

Gepetto supports several other cloud LLM providers, each with their own configuration section:

```ini
[Groq]
API_KEY = your_groq_api_key
BASE_URL = 

[Together]
API_KEY = your_together_api_key
BASE_URL = 

[NovitaAI]
API_KEY = your_novitaai_api_key

[DeepSeek]
API_KEY = your_deepseek_api_key
BASE_URL =

[OpenRouter]
API_KEY = your_openrouter_api_key
BASE_URL =
MODELS =

[SiliconFlow]
API_KEY = your_siliconflow_api_key
BASE_URL =
MODELS =

[Aliyun]
API_KEY = your_aliyun_api_key
BASE_URL =
MODELS =

[OpenAICompatible]
NAME = provider_name
API_KEY = your_api_key
BASE_URL = provider_endpoint
MODELS = supported_models_list

[Kluster]
API_KEY = your_kluster_api_key
BASE_URL = https://api.kluster.ai/v1
MODELS = 
```

For most providers, you need to configure:
- `API_KEY`: Your API key for the service
- `BASE_URL`: Endpoint URL (usually only needed for custom deployments)
- `MODELS`: Optional list of specific models to include in the UI (some providers like Kluster have default models if none specified)

Sources: [gepetto/config.ini:29-118](), [gepetto/models/kluster.py:10-20]()

## Model Selection and Environment Variables

For each LLM provider, you can supply the API key in two ways:
1. Directly in the config.ini file
2. Through environment variables (e.g., `OPENAI_API_KEY`, `AZURE_OPENAI_API_KEY`)

Environment variables take precedence over values in the config file.

## Verifying Installation

After installing and configuring the plugin:

1. Start or restart IDA Pro
2. Open a binary file in IDA Pro
3. Navigate to the `Edit` menu - you should see a `Gepetto` submenu
4. Open a decompiled function and right-click in the pseudocode window - you should see Gepetto options in the context menu

If IDA shows an error message when loading the plugin, check the error message for details about missing dependencies or configuration issues.

```mermaid
flowchart TD
    A["Start IDA Pro"] --> B["Check Edit Menu for Gepetto"]
    B -- "Not Present" --> C["Check Installation Path"]
    B -- "Present" --> D["Open Decompiled Function"]
    D --> E["Right-click in Pseudocode Window"]
    E --> F["Check for Gepetto Context Menu"]
    F -- "Not Present" --> G["Check HexRays Decompiler"]
    F -- "Present" --> H["Test Model Connection"]
    H -- "Error" --> I["Verify API Keys"]
    H -- "Success" --> J["Installation Complete"]
```

## Troubleshooting

Common installation issues:

1. **Plugin not loading**: Ensure the files are in the correct IDA plugins directory
2. **Python dependency errors**: Make sure you installed requirements using the correct Python interpreter
3. **API errors**: Verify your API keys and check that you have proper credits/billing set up with the provider
4. **No context menu options**: Ensure you're viewing a decompiled function and that the HexRays decompiler is available
5. **Model not appearing in selection menu**: For local models (Ollama/LM Studio), ensure the service is running

Sources: [README.md:100-103]()

## Supported Models

Gepetto supports a wide range of models from various providers. Some of the key supported models include:

| Provider | Notable Models |
|----------|---------------|
| OpenAI | gpt-3.5-turbo-0125, gpt-4-turbo, gpt-4o |
| Azure OpenAI | gpt-35-turbo, gpt-4-turbo, gpt-4-turbo-2024-0409-gs |
| Ollama | Any local model exposed through Ollama |
| LM Studio | Any local model exposed through LM Studio |
| Groq | llama-3.1-70b-versatile, llama-3.2-90b-text-preview |
| Kluster | DeepSeek-R1, Meta-Llama-3.3-70B, Llama-4 models |
| Together | Mixtral-8x22B-Instruct |
| Novita AI | DeepSeek-R1, Llama-3 models |

See the full list in the README for all supported models.

Sources: [README.md:28-65]()

---

# Page: Configuration File Reference

# Configuration File Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gepetto/config.ini](gepetto/config.ini)
- [gepetto/config.py](gepetto/config.py)

</details>



## Purpose and Scope

This document provides a comprehensive reference for Gepetto's configuration file (`config.ini`), which controls the behavior of the plugin and configures various language model providers. This file is essential for configuring your preferred language models, API keys, proxy settings, and localization options.

For information about installation steps, see [Installation and Configuration](#2). For details on how the configuration is loaded during plugin initialization, see [Plugin Initialization Flow](#3.1).

## Configuration File Location and Format

The main configuration file is located at [gepetto/config.ini](). It uses the standard INI file format with sections (marked by `[SectionName]`) containing key-value pairs.

The configuration file is loaded by the `load_config()` function in [gepetto/config.py:11-42](), which initializes the plugin's language model and localization settings.

```mermaid
graph TD
    subgraph "Configuration System"
        ConfigINI["config.ini"]
        ConfigPY["config.py"]
        LoadConfig["load_config()"]
        GetConfig["get_config()"]
        UpdateConfig["update_config()"]
    end
    
    subgraph "Model System"
        ModelManager["Model Manager"]
        LoadModels["load_available_models()"]
        InstModel["instantiate_model()"]
        FallbackModel["get_fallback_model()"]
    end
    
    subgraph "Localization System"
        Translations["gettext translations"]
    end
    
    ConfigINI --> LoadConfig
    LoadConfig --> Translations
    LoadConfig --> LoadModels
    LoadModels --> InstModel
    InstModel --> FallbackModel
    ConfigINI --> GetConfig
    UpdateConfig --> ConfigINI
```

Sources: [gepetto/config.ini](), [gepetto/config.py:11-42]()

## General Settings

The `[Gepetto]` section contains general settings that affect the overall behavior of the plugin.

| Setting   | Description | Default | Example |
|-----------|-------------|---------|---------|
| MODEL     | The default language model to use | gpt-4o | `MODEL = gpt-4o` |
| LANGUAGE  | The interface language (folder name in locales) | English | `LANGUAGE = fr_FR` |
| PROXY     | Proxy server to route API requests through | None | `PROXY = http://proxy.example.com:8080` |

Sources: [gepetto/config.ini:1-8]()

## LLM Provider Configuration

Gepetto supports multiple LLM providers, each with its own configuration section. The relationship between configuration sections and model classes is shown below:

```mermaid
graph TD
    subgraph "config.ini Sections"
        ConfigGepetto["[Gepetto]"]
        ConfigOpenAI["[OpenAI]"]
        ConfigAzure["[AzureOpenAI]"]
        ConfigLMStudio["[LMStudio]"]
        ConfigOllama["[Ollama]"]
        ConfigGroq["[Groq]"]
        ConfigTogether["[Together]"]
        ConfigNovita["[NovitaAI]"]
        ConfigDeepSeek["[DeepSeek]"]
        ConfigOpenRouter["[OpenRouter]"]
        ConfigSilicon["[SiliconFlow]"]
        ConfigAliyun["[Aliyun]"]
        ConfigCompat["[OpenAICompatible]"]
        ConfigKluster["[Kluster]"]
    end
    
    subgraph "Model Implementation Classes"
        GPTClass["GPT class"]
        AzureClass["AzureOpenAI class"]
        LMStudioClass["LMStudio class"]
        OllamaClass["Ollama class"]
        GroqClass["Groq class"]
        TogetherClass["Together class"]
        NovitaClass["NovitaAI class"]
        DeepSeekClass["DeepSeek class"]
        OpenRouterClass["OpenRouter class"]
        SiliconClass["SiliconFlow class"]
        AliyunClass["Aliyun class"]
        CompatClass["OpenAICompatible class"]
        KlusterClass["Kluster class"]
    end
    
    ConfigOpenAI --> GPTClass
    ConfigAzure --> AzureClass
    ConfigLMStudio --> LMStudioClass
    ConfigOllama --> OllamaClass
    ConfigGroq --> GroqClass
    ConfigTogether --> TogetherClass
    ConfigNovita --> NovitaClass
    ConfigDeepSeek --> DeepSeekClass
    ConfigOpenRouter --> OpenRouterClass
    ConfigSilicon --> SiliconClass
    ConfigAliyun --> AliyunClass
    ConfigCompat --> CompatClass
    ConfigKluster --> KlusterClass
    
    ConfigGepetto --> GPTClass
    ConfigGepetto --> AzureClass
    ConfigGepetto --> LMStudioClass
    ConfigGepetto --> OllamaClass
    ConfigGepetto -.-> GPTClass
    ConfigGepetto -.-> AzureClass
```

Sources: [gepetto/config.ini:1-118]()

### OpenAI

The `[OpenAI]` section configures access to OpenAI's models (e.g., GPT-4, GPT-3.5-turbo).

| Setting  | Description | Environment Variable | Example |
|----------|-------------|---------------------|---------|
| API_KEY  | Your OpenAI API key | OPENAI_API_KEY | `API_KEY = sk-abcd1234...` |
| BASE_URL | Alternative API endpoint URL | OPENAI_BASE_URL | `BASE_URL = https://api.openai.com/v1` |

Sources: [gepetto/config.ini:10-17]()

### Azure OpenAI

The `[AzureOpenAI]` section configures access to Microsoft Azure-hosted OpenAI models.

| Setting  | Description | Environment Variable | Example |
|----------|-------------|---------------------|---------|
| BASE_URL | Your Azure OpenAI resource URL | AZURE_OPENAI_URL | `BASE_URL = https://my-resource.openai.azure.com` |
| API_KEY  | Your Azure OpenAI API key | AZURE_OPENAI_API_KEY | `API_KEY = 1234abcd...` |

**Note:** If `API_KEY` is not set, the plugin will use Entra ID authentication.

Sources: [gepetto/config.ini:19-24]()

### Local Model Providers

#### LM Studio

| Setting  | Description | Example |
|----------|-------------|---------|
| BASE_URL | URL to your LM Studio instance | `BASE_URL = http://localhost:1234/v1` |

Sources: [gepetto/config.ini:26-27]()

#### Ollama

| Setting | Description | Default | Example |
|---------|-------------|---------|---------|
| HOST    | Endpoint for the Ollama API | http://localhost:11434 | `HOST = http://localhost:11434` |

Sources: [gepetto/config.ini:52-54]()

### Cloud Provider Configurations

#### Groq

| Setting  | Description | Environment Variable | Example |
|----------|-------------|---------------------|---------|
| API_KEY  | Your Groq API key | GROQ_API_KEY | `API_KEY = gsk_abcd1234...` |
| BASE_URL | Alternative API endpoint | GROQ_BASE_URL | `BASE_URL = https://api.groq.com/openai/v1` |

Sources: [gepetto/config.ini:29-36]()

#### Together AI

| Setting  | Description | Environment Variable | Example |
|----------|-------------|---------------------|---------|
| API_KEY  | Your Together AI API key | TOGETHER_API_KEY | `API_KEY = abcd1234...` |
| BASE_URL | Alternative API endpoint | TOGETHER_BASE_URL | `BASE_URL = https://api.together.xyz/v1` |

Sources: [gepetto/config.ini:38-45]()

#### NovitaAI

| Setting  | Description | Environment Variable | Example |
|----------|-------------|---------------------|---------|
| API_KEY  | Your Novita.AI API key | NOVITAAI_API_KEY | `API_KEY = abcd1234...` |

Sources: [gepetto/config.ini:47-50]()

#### DeepSeek

| Setting  | Description | Environment Variable | Example |
|----------|-------------|---------------------|---------|
| API_KEY  | Your DeepSeek API key | DEEPSEEK_API_KEY | `API_KEY = abcd1234...` |
| BASE_URL | Alternative API endpoint | DEEPSEEK_BASE_URL | `BASE_URL = https://api.deepseek.com` |

Sources: [gepetto/config.ini:56-62]()

#### OpenRouter

| Setting  | Description | Environment Variable | Example |
|----------|-------------|---------------------|---------|
| API_KEY  | Your OpenRouter API key | OPENROUTER_API_KEY | `API_KEY = sk-or-v1-abcd1234...` |
| BASE_URL | Alternative API endpoint | OPENROUTER_BASE_URL | `BASE_URL = https://openrouter.ai/api/v1` |
| MODELS   | List of models to show in menu | N/A | `MODELS = model1,model2,model3` |

Sources: [gepetto/config.ini:64-73]()

#### SiliconFlow

| Setting  | Description | Example |
|----------|-------------|---------|
| API_KEY  | Your SiliconFlow API key | `API_KEY = abcd1234...` |
| BASE_URL | Alternative API endpoint | `BASE_URL = https://api.siliconflow.com/v1` |
| MODELS   | List of models to show in menu | `MODELS = model1,model2,model3` |

Sources: [gepetto/config.ini:75-83]()

#### Aliyun

| Setting  | Description | Example |
|----------|-------------|---------|
| API_KEY  | Your Aliyun API key | `API_KEY = abcd1234...` |
| BASE_URL | Alternative API endpoint | `BASE_URL = https://api.aliyun.com/v1` |
| MODELS   | List of models to show in menu | `MODELS = model1,model2,model3` |

Sources: [gepetto/config.ini:85-93]()

#### OpenAI-Compatible Providers

This section can be used to configure any API provider that implements the OpenAI API spec.

| Setting  | Description | Example |
|----------|-------------|---------|
| NAME     | Display name for this provider | `NAME = MyCustomProvider` |
| API_KEY  | Your API key | `API_KEY = abcd1234...` |
| BASE_URL | API endpoint URL | `BASE_URL = https://api.custom-provider.com/v1` |
| MODELS   | List of models to show in menu | `MODELS = model1,model2,model3` |

Sources: [gepetto/config.ini:95-106]()

#### Kluster.ai

| Setting  | Description | Default | Example |
|----------|-------------|---------|---------|
| API_KEY  | Your Kluster.ai API key | N/A | `API_KEY = abcd1234...` |
| BASE_URL | Alternative API endpoint | https://api.kluster.ai/v1 | `BASE_URL = https://api.kluster.ai/v1` |
| MODELS   | Optional: Override default models | All available models | `MODELS = model1,model2,model3` |

Sources: [gepetto/config.ini:108-118]()

## Configuration Access Mechanism

Gepetto uses a hierarchical configuration resolution system, which checks for values in the following order:

1. Configuration file (`config.ini`)
2. Environment variables
3. Default values

This is implemented in the `get_config()` function in [gepetto/config.py:45-66]().

```mermaid
flowchart TD
    Start["get_config(section, option, env_var, default)"] --> CheckFile{"Config file\nhas value?"}
    CheckFile -->|Yes| ReturnFileValue["Return value from config.ini"]
    CheckFile -->|No| CheckEnv{"Environment\nvariable set?"}
    CheckEnv -->|Yes| ReturnEnvValue["Return value from environment"]
    CheckEnv -->|No| ReturnDefault["Return default value"]
```

Sources: [gepetto/config.py:45-66]()

## Updating Configuration

The `update_config()` function in [gepetto/config.py:69-82]() allows programmatic modification of configuration values. Changes made through this function are persisted to the `config.ini` file.

Usage example:
```python
from gepetto.config import update_config

# Change the default model
update_config('Gepetto', 'MODEL', 'gpt-4-turbo')

# Update an API key
update_config('OpenAI', 'API_KEY', 'sk-newapikey1234')
```

Sources: [gepetto/config.py:69-82]()

## Environment Variables

Many configuration options can be provided through environment variables instead of in the config file. This is particularly useful for sensitive values like API keys that you may not want to store in a file.

| Configuration Section | Option | Environment Variable |
|----------------------|--------|---------------------|
| OpenAI | API_KEY | OPENAI_API_KEY |
| OpenAI | BASE_URL | OPENAI_BASE_URL |
| AzureOpenAI | BASE_URL | AZURE_OPENAI_URL |
| AzureOpenAI | API_KEY | AZURE_OPENAI_API_KEY |
| Groq | API_KEY | GROQ_API_KEY |
| Groq | BASE_URL | GROQ_BASE_URL |
| Together | API_KEY | TOGETHER_API_KEY |
| Together | BASE_URL | TOGETHER_BASE_URL |
| NovitaAI | API_KEY | NOVITAAI_API_KEY |
| DeepSeek | API_KEY | DEEPSEEK_API_KEY |
| DeepSeek | BASE_URL | DEEPSEEK_BASE_URL |
| OpenRouter | API_KEY | OPENROUTER_API_KEY |
| OpenRouter | BASE_URL | OPENROUTER_BASE_URL |

Sources: [gepetto/config.ini:1-118](), [gepetto/config.py:45-66]()

## Configuration Loading Process

When Gepetto starts, the configuration loading process follows these steps:

```mermaid
sequenceDiagram
    participant Plugin as gepetto.py
    participant Config as config.py
    participant Parser as configparser
    participant Translation as gettext
    participant ModelManager as model_manager.py
    
    Plugin->>Config: load_config()
    Config->>Parser: read("config.ini")
    Parser-->>Config: parsed_ini
    
    Config->>Translation: translation.install()
    
    Config->>Config: requested_model = parsed_ini.get('Gepetto', 'MODEL')
    Config->>ModelManager: load_available_models()
    
    alt Requested model is available
        Config->>ModelManager: instantiate_model(requested_model)
        ModelManager-->>Config: model instance
    else Requested model not available
        Config->>ModelManager: get_fallback_model()
        alt Fallback model available
            ModelManager-->>Config: fallback model instance
        else No models available
            ModelManager-->>Config: None
        end
    end
    
    Config-->>Plugin: Configuration loaded
```

Sources: [gepetto/config.py:11-42]()

---

# Page: System Architecture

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

# Page: Plugin Initialization Flow

# Plugin Initialization Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [gepetto.py](gepetto.py)
- [gepetto/config.py](gepetto/config.py)
- [gepetto/ida/ui.py](gepetto/ida/ui.py)
- [readme/comparison.png](readme/comparison.png)
- [readme/usage.png](readme/usage.png)

</details>



This page documents the initialization sequence of the Gepetto plugin when it is loaded by IDA Pro. Understanding this flow is essential for both users configuring the plugin and developers extending it. We cover the entry point, configuration loading, model initialization, and UI setup processes.

For information about the overall plugin architecture, see [System Architecture](#3). For details on model management specifically, see [Model Management System](#3.2).

## Entry Point

The entry point for any IDA Pro plugin is a function called `PLUGIN_ENTRY()`. In Gepetto, this function is defined in the root `gepetto.py` file and serves as the initial entry point when IDA Pro loads the plugin.

```mermaid
graph TD
    idaProAPI["IDA Pro API"] --> pluginEntry["PLUGIN_ENTRY()"]
    pluginEntry --> loadConfig["gepetto.config.load_config()"]
    pluginEntry --> createPlugin["Create GepettoPlugin instance"]
    createPlugin --> returnPlugin["Return plugin instance to IDA Pro"]
```

The entry point function is quite simple:

```python
def PLUGIN_ENTRY():
    gepetto.config.load_config()  # Loads configuration data from gepetto/config.ini
    
    # Only import the rest of the code after the translations have been loaded
    from gepetto.ida.ui import GepettoPlugin
    return GepettoPlugin()
```

The function performs two key operations:
1. Loads the plugin configuration using `gepetto.config.load_config()`
2. Creates and returns an instance of `GepettoPlugin`

Sources: [gepetto.py:4-10]()

## Configuration Loading

The configuration loading process is handled by the `load_config()` function in `gepetto/config.py`. This function is responsible for:

1. Reading the configuration file (`config.ini`)
2. Setting up language translations
3. Initializing the requested language model

```mermaid
graph TD
    loadConfig["load_config()"] --> readConfigFile["Read config.ini"]
    loadConfig --> setupTranslations["Setup language translations"]
    loadConfig --> loadModel["Initialize language model"]
    
    loadModel --> requestedModel["Try requested model"]
    requestedModel --> modelAvailable{"Model available?"}
    
    modelAvailable -->|"Yes"| useRequestedModel["Use requested model"]
    modelAvailable -->|"No"| tryFallback["Try fallback model"]
    
    tryFallback --> fallbackAvailable{"Fallback available?"}
    fallbackAvailable -->|"Yes"| useFallbackModel["Use fallback model"]
    fallbackAvailable -->|"No"| noModel["Set model = None"]
```

The configuration loading process is as follows:

1. The configuration file is read using Python's `configparser`
2. The language specified in the configuration is used to set up translations
3. The `MODEL` configuration option is used to determine which language model to load
4. If the requested model cannot be initialized, a fallback model is attempted
5. If no models can be loaded, the `model` variable is set to `None`

Sources: [gepetto/config.py:11-42]()

## Plugin Initialization

After loading the configuration, the plugin is initialized through the `GepettoPlugin.init()` method in `gepetto/ida/ui.py`. This method is called by IDA Pro when the plugin is being loaded.

### Plugin Initialization Flow

```mermaid
graph TD
    init["GepettoPlugin.init()"] --> checkDecompiler["Check if decompiler is available"]
    checkDecompiler --> decompilerAvailable{"Decompiler available?"}
    
    decompilerAvailable -->|"No"| skipPlugin["Return PLUGIN_SKIP"]
    decompilerAvailable -->|"Yes"| checkModel["Check if model is available"]
    
    checkModel --> modelAvailable{"Model available?"}
    modelAvailable -->|"No"| skipPlugin
    modelAvailable -->|"Yes"| registerActions["Register plugin actions"]
    
    registerActions --> explainAction["Register Explain function action"]
    registerActions --> renameAction["Register Rename variables action"]
    registerActions --> generatePythonAction["Register Generate Python code action"]
    registerActions --> generateCAction["Register Generate C code action"]
    
    registerActions --> attachMenus["Attach actions to menus"]
    attachMenus --> generateModelMenu["Generate model selection menu"]
    generateModelMenu --> registerContextMenu["Register context menu hooks"]
    registerContextMenu --> registerCLI["Register CLI"]
    
    registerCLI --> keepPlugin["Return PLUGIN_KEEP"]
```

The plugin initialization process:

1. Checks if the HexRays decompiler is available (required for the plugin)
2. Verifies that at least one language model was loaded properly
3. Registers the plugin's actions (explain function, rename variables, etc.)
4. Attaches actions to IDA Pro menus
5. Generates the model selection menu
6. Registers context menu hooks
7. Sets up the command-line interface

If the decompiler is not available or no language models could be loaded, the plugin returns `PLUGIN_SKIP`, indicating to IDA Pro that it should not load the plugin.

Sources: [gepetto/ida/ui.py:39-107]()

### Action Registration

During initialization, Gepetto registers several actions with IDA Pro:

| Action Name | Handler | Hotkey | Description |
|-------------|---------|--------|-------------|
| Explain function | `ExplainHandler` | Ctrl+Alt+G | Uses the language model to explain the currently selected function |
| Rename variables | `RenameHandler` | Ctrl+Alt+R | Uses the language model to suggest better variable names |
| Generate Python Code | `GeneratePythonCodeHandler` | Ctrl+Alt+P | Generates Python code equivalent to the selected function |
| Generate C Code | `GenerateCCodeHandler` | Ctrl+Alt+C | Generates C code from the selected function |

Each action is registered with IDA Pro using `idaapi.register_action()` and attached to both the main menu and context menu.

Sources: [gepetto/ida/ui.py:47-91]()

## Model Menu Generation

The model selection menu is generated by the `generate_model_select_menu()` method in `GepettoPlugin`. This method creates menu entries for each available language model provider and their supported models.

```mermaid
graph TD
    generateMenu["generate_model_select_menu()"] --> detachExistingActions["Detach existing actions"]
    detachExistingActions --> listModels["List available model providers"]
    listModels --> forEachProvider["For each provider..."]
    forEachProvider --> forEachModel["For each supported model..."]
    forEachModel --> bindAction["Bind model switch action"]
```

The menu generation process:

1. Removes any existing model selection menu actions
2. Lists all available language model providers
3. For each provider, lists all supported models
4. Creates menu entries for each model
5. Binds each menu entry to an action that switches to the corresponding model

This process is run in a separate thread to avoid blocking the UI, as building the list of available models (especially for local providers like Ollama) can take some time.

Sources: [gepetto/ida/ui.py:147-162]()

## Complete Initialization Flow

The following sequence diagram shows the complete initialization flow of the Gepetto plugin:

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant PLUGIN_ENTRY as "gepetto.py:PLUGIN_ENTRY()"
    participant Config as "gepetto/config.py:load_config()"
    participant ModelManager as "gepetto/models/model_manager.py"
    participant GepettoPlugin as "gepetto/ida/ui.py:GepettoPlugin"
    participant Handlers as "gepetto/ida/handlers.py"
    participant CLI as "gepetto/ida/cli.py"
    
    IDA->>PLUGIN_ENTRY: Load plugin
    PLUGIN_ENTRY->>Config: Call load_config()
    Config->>Config: Read config.ini
    Config->>Config: Setup translations
    
    Config->>ModelManager: instantiate_model(requested_model)
    alt Requested model available
        ModelManager-->>Config: Return initialized model
    else Requested model not available
        Config->>ModelManager: get_fallback_model()
        alt Fallback model available
            ModelManager-->>Config: Return fallback model
        else No models available
            ModelManager-->>Config: Return None
        end
    end
    
    Config-->>PLUGIN_ENTRY: Configuration loaded
    
    PLUGIN_ENTRY->>GepettoPlugin: Create instance
    IDA->>GepettoPlugin: Call init()
    
    GepettoPlugin->>GepettoPlugin: Check if decompiler available
    GepettoPlugin->>GepettoPlugin: Check if model available
    
    alt Decompiler and model available
        GepettoPlugin->>GepettoPlugin: Register ExplainHandler
        GepettoPlugin->>GepettoPlugin: Register RenameHandler
        GepettoPlugin->>GepettoPlugin: Register GeneratePythonCodeHandler
        GepettoPlugin->>GepettoPlugin: Register GenerateCCodeHandler
        
        GepettoPlugin->>GepettoPlugin: Attach actions to menus
        GepettoPlugin->>GepettoPlugin: generate_model_select_menu()
        GepettoPlugin->>GepettoPlugin: Register context menu
        GepettoPlugin->>CLI: register_cli()
        
        GepettoPlugin-->>IDA: Return PLUGIN_KEEP
    else Decompiler or model not available
        GepettoPlugin-->>IDA: Return PLUGIN_SKIP
    end
```

This sequence diagram illustrates how the Gepetto plugin initializes when loaded by IDA Pro, from the initial entry point to the complete setup of the plugin's UI components and functionality.

Sources: [gepetto.py:4-10](), [gepetto/config.py:11-42](), [gepetto/ida/ui.py:39-107]()

## Key Components and Their Roles

The following table lists the key components involved in the Gepetto plugin initialization:

| Component | File | Role |
|-----------|------|------|
| `PLUGIN_ENTRY()` | gepetto.py | IDA Pro entry point function that loads configuration and returns plugin instance |
| `load_config()` | gepetto/config.py | Loads configuration, sets up translations, and initializes the language model |
| `GepettoPlugin` | gepetto/ida/ui.py | Main plugin class that integrates with IDA Pro and manages UI components |
| `ExplainHandler, RenameHandler, etc.` | gepetto/ida/handlers.py | Action handlers that process user requests and interact with the language model |
| `register_cli()` | gepetto/ida/cli.py | Sets up the command-line interface for direct text interactions |
| `Model Manager` | gepetto/models/model_manager.py | Manages language model providers and handles model initialization |

## Initialization Components

The following component diagram shows the key components involved in the Gepetto plugin initialization:

```mermaid
graph TD
    subgraph IDAProEnv["IDA Pro Environment"]
        IdaAPI["IDA Pro API"]
        HexRays["HexRays Decompiler"]
    end
    
    subgraph PluginEntry["Plugin Entry"]
        PLUGIN_ENTRY["gepetto.py:PLUGIN_ENTRY()"]
    end
    
    subgraph ConfigSystem["Configuration System"]
        Config["gepetto/config.py"]
        ConfigINI["gepetto/config.ini"]
        Translations["Translation System"]
    end
    
    subgraph ModelSystem["Model System"]
        ModelManager["Model Manager"]
        LanguageModels["Language Models"]
    end
    
    subgraph UIComponents["UI Components"]
        GepettoPlugin["GepettoPlugin"]
        ActionHandlers["Action Handlers"]
        ContextMenu["Context Menu Hooks"]
        CLISystem["CLI System"]
    end
    
    IdaAPI --> PLUGIN_ENTRY
    PLUGIN_ENTRY --> Config
    Config --> ConfigINI
    Config --> Translations
    Config --> ModelManager
    ModelManager --> LanguageModels
    
    PLUGIN_ENTRY --> GepettoPlugin
    GepettoPlugin --> HexRays
    GepettoPlugin --> ActionHandlers
    GepettoPlugin --> ContextMenu
    GepettoPlugin --> CLISystem
    GepettoPlugin --> Config
```

This component diagram shows the relationships between the various components involved in the Gepetto plugin initialization, highlighting how the plugin integrates with IDA Pro and manages its own internal components.

Sources: [gepetto.py](), [gepetto/config.py](), [gepetto/ida/ui.py]()

## Summary

The Gepetto plugin initialization flow follows a structured process:

1. The `PLUGIN_ENTRY()` function in `gepetto.py` serves as the entry point when IDA Pro loads the plugin.
2. Configuration is loaded from `config.ini` using `gepetto.config.load_config()`.
3. Language translations are set up based on the configured language.
4. The requested language model is initialized, with fallback options if needed.
5. The `GepettoPlugin` class is instantiated to represent the plugin within IDA Pro.
6. Plugin actions, menus, and interfaces are registered with IDA Pro.
7. If critical components (decompiler, model) are not available, the plugin is skipped.

This initialization flow ensures that the plugin is properly configured and integrated with IDA Pro, ready to assist in reverse engineering tasks with the power of language models.

---

# Page: Model Management System

# Model Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gepetto/config.py](gepetto/config.py)
- [gepetto/models/base.py](gepetto/models/base.py)
- [gepetto/models/kluster.py](gepetto/models/kluster.py)

</details>



## Purpose and Scope

The Model Management System in Gepetto is responsible for handling all aspects of language model integration, including defining a common interface for all model providers, registering available models, instantiating model objects, and managing model selection. This page documents the architecture and implementation of this system, explaining how Gepetto interfaces with various LLM providers through a unified abstraction layer.

For information about how to select and switch between models from the user interface, see [Model Selection and Management](#4.4).

Sources: [gepetto/models/base.py:1-28](), [gepetto/config.py:1-83]()

## System Overview

The Model Management System implements a plugin architecture that allows Gepetto to interact with multiple LLM providers through a standardized interface. The system consists of three main components:

1. **LanguageModel Abstract Base Class**: Defines the interface that all model implementations must adhere to
2. **Model Manager**: Handles registration, instantiation, and fallback logic for models
3. **Model Implementations**: Provider-specific classes that implement the LanguageModel interface

The diagram below illustrates the structure and relationships in the Model Management System:

```mermaid
graph TD
    subgraph "Model Management System"
        ModelBase["LanguageModel\n(Abstract Base Class)"]
        ModelManager["Model Manager"]
        ModelRegistry["Model Registry"]
        
        subgraph "Model Implementations"
            GPT["GPT\n(Base for OpenAI-like APIs)"]
            DirectLLM["Direct LLM Implementations"]
            
            GPTModels["OpenAI-compatible Models\n- OpenAI\n- Azure OpenAI\n- Groq\n- SiliconFlow\n- Aliyun\n- Kluster\n- Together\n- NovitaAI\n- OpenRouter\n- DeepSeek"]
            OtherModels["Other Model Implementations\n- Ollama\n- LMStudio"]
        end
        
        Config["Configuration System"]
    end
    
    Client["Gepetto Client Code\n(UI/Handlers)"]

    ModelBase --> GPT
    ModelBase --> DirectLLM
    GPT --> GPTModels
    DirectLLM --> OtherModels
    
    Client --> ModelManager
    ModelManager --> ModelBase
    ModelManager --> ModelRegistry
    ModelRegistry --> GPTModels
    ModelRegistry --> OtherModels
    
    Config --> ModelManager
```

Sources: [gepetto/models/base.py:1-28](), [gepetto/config.py:5-42]()

## LanguageModel Abstract Base Class

The `LanguageModel` class serves as the foundational interface for all model implementations in Gepetto. It is defined as an abstract base class that enforces a contract that all model providers must implement.

```mermaid
classDiagram
    class LanguageModel {
        <<abstract>>
        +query_model_async(query, cb, stream, additional_model_options)* void
        +__eq__(other) bool
        +__hash__() int
        +supported_models()* list~string~
        +get_menu_name()* string
        +is_configured_properly()* bool
    }
```

Key methods in the `LanguageModel` abstract base class:

1. `query_model_async`: Abstract method that sends queries to the LLM, handles streaming responses, and invokes callbacks with results
2. `supported_models`: Static abstract method that returns a list of models supported by this provider
3. `get_menu_name`: Static abstract method that returns the display name for the model provider in the UI
4. `is_configured_properly`: Static abstract method that checks whether the necessary configuration (API keys, etc.) is available

The class also provides implementations for equality comparison and hashing, which are based on the menu name provided by each implementation.

Sources: [gepetto/models/base.py:1-28]()

## Model Manager

The Model Manager component is responsible for discovering, registering, and instantiating model implementations. While the full source of the model manager is not provided in the excerpts, we can infer its key functions based on their usage in other files.

```mermaid
sequenceDiagram
    participant GepettoPlugin as "Gepetto Plugin"
    participant Config as "gepetto/config.py"
    participant ModelManager as "Model Manager"
    participant Registry as "Model Registry"
    participant ModelImpl as "Model Implementation"

    GepettoPlugin->>Config: load_config()
    Config->>ModelManager: load_available_models()
    ModelManager->>Registry: Discover and register models
    
    Note over Registry: Each model provider calls register_model() during import
    
    Config->>ModelManager: instantiate_model(requested_model)
    ModelManager->>Registry: Look up model provider
    Registry-->>ModelManager: Return model provider class
    ModelManager->>ModelImpl: Create instance
    ModelImpl-->>ModelManager: Return instance
    ModelManager-->>Config: Return model instance
    
    alt Model instantiation fails
        Config->>ModelManager: get_fallback_model()
        ModelManager->>Registry: Find first available model
        Registry-->>ModelManager: Return fallback model provider
        ModelManager->>ModelImpl: Create instance
        ModelImpl-->>ModelManager: Return instance
        ModelManager-->>Config: Return fallback model instance
    end
    
    Config-->>GepettoPlugin: Return selected model
```

Key functions of the Model Manager:

1. `load_available_models()`: Discovers and loads all available model providers
2. `instantiate_model(model_name)`: Creates an instance of a model with the given name
3. `get_fallback_model()`: Returns the first available model when the requested one cannot be loaded
4. `register_model(model_class)`: Registers a model provider class with the system

Sources: [gepetto/config.py:5-42](), [gepetto/models/kluster.py:67]()

## Model Implementations

The system includes numerous model implementations, each targeting a specific LLM provider. Most of these implementations inherit from either the `LanguageModel` base class directly or from the `GPT` class, which provides common functionality for OpenAI-compatible APIs.

### GPT Base Class

The `GPT` class serves as a base implementation for providers with OpenAI-compatible APIs. While the full source is not available in the provided excerpts, we can infer from the Kluster implementation that it provides common functionality such as:

- Managing API keys and base URLs
- Handling HTTP client creation (including proxy support)
- Implementing the `query_model` and `query_model_async` methods

### Provider-Specific Implementations

Each provider implementation defines its unique characteristics:

1. Supported models list
2. Configuration requirements
3. Authentication and API endpoint details

For example, the Kluster implementation includes:

```python
class Kluster(GPT):
    @staticmethod
    def get_menu_name() -> str:
        return "Kluster.ai"

    @staticmethod
    def supported_models():
        # Returns models from config or defaults
        ...

    @staticmethod
    def is_configured_properly() -> bool:
        # Checks if API key is configured
        ...

    def __init__(self, model):
        # Configures the client with appropriate settings
        ...
```

After defining the implementation, each model provider registers itself with the model manager:

```python
gepetto.models.model_manager.register_model(Kluster)
```

This registration allows the model to be discovered and used by the system.

Sources: [gepetto/models/kluster.py:1-67]()

## Model Configuration and Loading

The model configuration and loading process is handled primarily by the `load_config()` function in `gepetto/config.py`:

```mermaid
flowchart TD
    Start["load_config()"] --> ReadConfig["Read config.ini file"]
    ReadConfig --> SetupTranslation["Set up translations"]
    SetupTranslation --> GetRequestedModel["Get requested model from config"]
    GetRequestedModel --> LoadModels["Load available models"]
    LoadModels --> AttemptLoad["Attempt to instantiate requested model"]
    
    AttemptLoad -->|Success| ModelLoaded["Model loaded successfully"]
    AttemptLoad -->|Failure| TryFallback["Try fallback model"]
    
    TryFallback -->|Success| FallbackLoaded["Fallback model loaded"]
    TryFallback -->|Failure| NoModel["No model available"]
    
    FallbackLoaded --> End["Return model"]
    ModelLoaded --> End
    NoModel --> End
```

Key components of the model loading process:

1. Configuration is read from the INI file
2. Translations are set up based on the configured language
3. The requested model name is retrieved from the configuration
4. Available models are loaded through the Model Manager
5. The system attempts to instantiate the requested model
6. If that fails, a fallback model is tried
7. If no model can be loaded, the plugin won't function properly

The configuration system also provides utility functions for retrieving configuration values from the INI file or environment variables, with optional default values.

Sources: [gepetto/config.py:11-42](), [gepetto/config.py:45-66]()

## Model Inheritance Hierarchy

The complete model inheritance hierarchy shows the relationships between the abstract base class, intermediate classes, and concrete implementations:

```mermaid
classDiagram
    class LanguageModel {
        <<abstract>>
        +query_model_async(query, cb, stream, additional_model_options)* void
        +supported_models()* list
        +get_menu_name()* string
        +is_configured_properly()* bool
    }
    
    class GPT {
        -model: string
        -client: openai.OpenAI
        +query_model(query, cb, stream, additional_model_options)
        +query_model_async(query, cb, stream, additional_model_options)
    }
    
    class LMStudio {
        +get_menu_name() string
        +supported_models() list
        +is_configured_properly() bool
        +query_model() override
    }
    
    class Ollama {
        +get_menu_name() string
        +supported_models() list
        +is_configured_properly() bool
        +query_model() override
    }
    
    class OpenAI {
        +get_menu_name() string
        +supported_models() list
        +is_configured_properly() bool
    }
    
    class AzureOpenAI {
        +get_menu_name() string
        +supported_models() list
        +is_configured_properly() bool
    }
    
    class Kluster {
        +get_menu_name() string
        +supported_models() list
        +is_configured_properly() bool
    }
    
    class OtherProviders {
        <<other GPT-based providers>>
        +get_menu_name() string
        +supported_models() list
        +is_configured_properly() bool
    }
    
    LanguageModel <|-- GPT
    LanguageModel <|-- LMStudio
    LanguageModel <|-- Ollama
    GPT <|-- OpenAI
    GPT <|-- AzureOpenAI
    GPT <|-- Kluster
    GPT <|-- OtherProviders
```

This diagram illustrates how model providers are organized in the codebase, with most implementations inheriting from the `GPT` intermediate class, which provides common functionality for OpenAI-compatible APIs. Some providers like `LMStudio` and `Ollama` implement the `LanguageModel` interface directly, likely because they use APIs that differ significantly from the OpenAI format.

Sources: [gepetto/models/base.py:1-28](), [gepetto/models/kluster.py:23-67]()

## Integration with Other Systems

The Model Management System interfaces with several other components in Gepetto:

1. **Configuration System**: Provides API keys, model preferences, and other settings
2. **UI System**: Uses model information to populate menus and display available models
3. **Handler System**: Invokes models to process user requests like function explanation and variable renaming

```mermaid
graph TD
    subgraph "Gepetto Plugin"
        ConfigSystem["Configuration System"]
        UISystem["UI System"]
        HandlerSystem["Handler System"]
        
        ModelSystem["Model Management System"]
        
        ConfigSystem -->|"Provides settings"| ModelSystem
        ModelSystem -->|"Provides model list"| UISystem
        ModelSystem <-->|"Processes requests"| HandlerSystem
        UISystem -->|"User selections"| HandlerSystem
    end
    
    subgraph "External Services"
        OpenAIAPI["OpenAI API"]
        AzureAPI["Azure OpenAI API"]
        LocalLLM["Local LLM Services\n(Ollama, LM Studio)"]
        OtherAPIs["Other LLM APIs"]
    end
    
    ModelSystem -->|"API requests"| OpenAIAPI
    ModelSystem -->|"API requests"| AzureAPI
    ModelSystem -->|"API requests"| LocalLLM
    ModelSystem -->|"API requests"| OtherAPIs
```

The Model Management System acts as a bridge between the Gepetto plugin and various LLM providers, abstracting away the differences between APIs and providing a unified interface for the rest of the plugin to use.

Sources: [gepetto/config.py:1-83](), [README.md:28-69]()

## Adding New Model Providers

New model providers can be added to Gepetto by following these steps:

1. Create a new class that inherits from `LanguageModel` or `GPT` (for OpenAI-compatible APIs)
2. Implement all required abstract methods
3. Configure the model with settings from the configuration file
4. Register the model with the Model Manager

For detailed instructions on implementing new model providers, see [Adding New Model Providers](#7.1).

Sources: [gepetto/models/kluster.py:1-67](), [README.md:67-69]()

---

# Page: Features and Usage

# Features and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gepetto/ida/handlers.py](gepetto/ida/handlers.py)
- [gepetto/ida/ui.py](gepetto/ida/ui.py)
- [gepetto/models/kluster.py](gepetto/models/kluster.py)

</details>



This document provides a comprehensive overview of Gepetto's main features and how to use them within IDA Pro. It covers the core functionality, user interface options, and practical workflows for reverse engineering with LLM assistance.

For installation instructions, please refer to [Installation and Configuration](#2).

## User Interface and Access Methods

Gepetto provides multiple ways to access its features within IDA Pro:

### Context Menu

The most direct way to access Gepetto is through the context menu in the Pseudocode view:

1. Navigate to a function in IDA Pro
2. Open the decompiler view (Press F5)
3. Right-click anywhere in the decompiled code
4. Select one of the Gepetto options from the context menu

```mermaid
flowchart TD
    subgraph "IDA_Pro_UI"
        DecompView["Decompiler View"]
        ContextMenu["Context Menu"]
    end
    
    subgraph "Gepetto_Features"
        ExplainFunc["Explain function"]
        RenameVars["Rename variables"]
        GenCCode["Generate C Code"]
        GenPyCode["Generate Python Code"]
    end
    
    DecompView -->|"Right-click"| ContextMenu
    ContextMenu -->|"Select"| ExplainFunc
    ContextMenu -->|"Select"| RenameVars
    ContextMenu -->|"Select"| GenCCode
    ContextMenu -->|"Select"| GenPyCode
```

Sources: [gepetto/ida/ui.py:180-187]()

### Edit Menu

Gepetto features can also be accessed through the Edit menu:

1. Click on Edit in the IDA Pro menu bar
2. Navigate to the Gepetto submenu
3. Select the desired feature

The Edit menu also provides access to model selection, allowing you to switch between different LLM providers and models.

```mermaid
flowchart TD
    subgraph "IDA_Pro_Menu_Bar"
        EditMenu["Edit Menu"]
        GepettoMenu["Gepetto Submenu"]
        SelectModel["Select model"]
        ModelProviders["Model Providers"]
        ModelList["Available Models"]
    end
    
    subgraph "Gepetto_Features"
        ExplainFunc["Explain function"]
        RenameVars["Rename variables"]
        GenCCode["Generate C Code"]
        GenPyCode["Generate Python Code"]
    end
    
    EditMenu --> GepettoMenu
    GepettoMenu --> ExplainFunc
    GepettoMenu --> RenameVars
    GepettoMenu --> GenCCode
    GepettoMenu --> GenPyCode
    GepettoMenu --> SelectModel
    SelectModel --> ModelProviders
    ModelProviders --> ModelList
```

Sources: [gepetto/ida/ui.py:93-96](), [gepetto/ida/ui.py:147-162]()

### Hotkeys

Gepetto provides hotkeys for quick access to frequently used features:

| Feature | Hotkey |
|---------|--------|
| Explain function | Ctrl+Alt+G |
| Rename variables | Ctrl+Alt+R |
| Generate C Code | Ctrl+Alt+C |
| Generate Python Code | Ctrl+Alt+P |

Sources: [gepetto/ida/ui.py:48-91]()

### Command Line Interface

Gepetto provides a CLI interface that allows you to directly interact with the selected LLM:

1. Select "Gepetto" in the input bar at the bottom of IDA Pro
2. Type your question or prompt
3. Press Enter to send your query to the LLM

Sources: [gepetto/ida/ui.py:105](), [README.md:81-85]()

## Core Features

### Function Explanation

The function explanation feature uses the selected LLM to analyze a decompiled function and provide a human-readable explanation of its purpose and behavior.

**Usage**:
1. Navigate to a function in IDA Pro
2. Open the decompiler view (Press F5)
3. Either:
   - Right-click and select "Gepetto > Explain function" from the context menu
   - Use the hotkey Ctrl+Alt+G
   - Select "Edit > Gepetto > Explain function" from the menu bar

**Result**: The LLM will analyze the decompiled code and return an explanation, which is automatically added as a function comment in IDA Pro.

```mermaid
sequenceDiagram
    participant User as "User"
    participant IDA as "IDA Pro"
    participant ExplainHandler as "ExplainHandler"
    participant Model as "Language Model"
    participant Callback as "comment_callback"
    
    User->>IDA: Select function
    User->>IDA: Press F5 (Decompile)
    User->>IDA: Ctrl+Alt+G or context menu
    IDA->>ExplainHandler: activate()
    ExplainHandler->>IDA: Get decompiled code
    ExplainHandler->>Model: query_model_async(...)
    Note over ExplainHandler,Model: Request sent to LLM
    Model-->>Callback: Response with explanation
    Callback->>IDA: Set function comment
    Callback->>IDA: Refresh view
    IDA-->>User: Display updated view with comment
```

Sources: [gepetto/ida/handlers.py:63-86](), [gepetto/ida/handlers.py:15-41]()

### Variable Renaming

The variable renaming feature analyzes a decompiled function and suggests more meaningful names for variables based on their usage and context.

**Usage**:
1. Navigate to a function in IDA Pro
2. Open the decompiler view (Press F5)
3. Either:
   - Right-click and select "Gepetto > Rename variables" from the context menu
   - Use the hotkey Ctrl+Alt+R
   - Select "Edit > Gepetto > Rename variables" from the menu bar

**Result**: The LLM will suggest better variable names, which are automatically applied to the decompiled view and IDA's database.

```mermaid
sequenceDiagram
    participant User as "User"
    participant IDA as "IDA Pro"
    participant RenameHandler as "RenameHandler"
    participant Model as "Language Model"
    participant Callback as "rename_callback"
    
    User->>IDA: Select function
    User->>IDA: Press F5 (Decompile)
    User->>IDA: Ctrl+Alt+R or context menu
    IDA->>RenameHandler: activate()
    RenameHandler->>IDA: Get decompiled code
    RenameHandler->>Model: query_model_async(...)
    Note over RenameHandler,Model: Request JSON response format
    Model-->>Callback: JSON with old/new names
    Callback->>IDA: Rename variables
    Callback->>IDA: Update function comment
    Callback->>IDA: Refresh view
    IDA-->>User: Display updated variable names
```

Sources: [gepetto/ida/handlers.py:131-156](), [gepetto/ida/handlers.py:91-127]()

**Tip**: It's often more effective to use the "Explain function" feature first, and then use "Rename variables". This gives the LLM more context about the function's purpose, leading to better variable name suggestions.

### Code Generation

Gepetto provides two code generation features:

#### Generate C Code

This feature generates compilable C code based on the decompiled function, adding any necessary header files and structure definitions.

**Usage**:
1. Navigate to a function in IDA Pro
2. Open the decompiler view (Press F5)
3. Either:
   - Right-click and select "Gepetto > Generate C Code" from the context menu
   - Use the hotkey Ctrl+Alt+C
   - Select "Edit > Gepetto > Generate C Code" from the menu bar

**Result**: The LLM will generate C code, which is saved to a file named `<project_name>_<function_name>.c` in the current directory.

Sources: [gepetto/ida/handlers.py:184-222]()

#### Generate Python Code

This feature generates equivalent Python code for the decompiled function, including an example of how to call the function.

**Usage**:
1. Navigate to a function in IDA Pro
2. Open the decompiler view (Press F5)
3. Either:
   - Right-click and select "Gepetto > Generate Python Code" from the context menu
   - Use the hotkey Ctrl+Alt+P
   - Select "Edit > Gepetto > Generate Python Code" from the menu bar

**Result**: The LLM will generate Python code, which is saved to a file named `<project_name>_<function_name>.py` in the current directory.

Sources: [gepetto/ida/handlers.py:225-263]()

```mermaid
sequenceDiagram
    participant User as "User"
    participant IDA as "IDA Pro"
    participant Handler as "GenerateCodeHandler"
    participant Model as "Language Model"
    participant Callback as "save_code_callback"
    participant FileSystem as "File System"
    
    User->>IDA: Select function
    User->>IDA: Press F5 (Decompile)
    User->>IDA: Select code generation option
    IDA->>Handler: activate()
    Handler->>IDA: Get decompiled code
    Handler->>Model: query_model_async(...)
    Model-->>Callback: Generated code
    Callback->>FileSystem: Save to file
    Callback->>IDA: Print confirmation
    IDA-->>User: Display confirmation message
```

Sources: [gepetto/ida/handlers.py:184-263]()

### Model Selection and Management

Gepetto supports multiple LLM providers and models, which can be selected through the Edit menu.

**Usage**:
1. Click on Edit in the IDA Pro menu bar
2. Navigate to Gepetto > Select model
3. Choose a provider (e.g., OpenAI, Azure OpenAI, Ollama)
4. Select a specific model from the provider's list

**Result**: The selected model becomes the active model for all Gepetto features.

```mermaid
classDiagram
    class LanguageModel {
        <<abstract>>
        +query_model_async()
        +get_menu_name()*
        +supported_models()*
        +is_configured_properly()*
    }
    
    class SwapModelHandler {
        -new_model
        -plugin
        +activate()
        +update()
    }
    
    class GepettoPlugin {
        -model_action_map
        +generate_model_select_menu()
        +bind_model_switch_action()
    }
    
    class Config {
        +model
        +update_config()
    }
    
    class ModelManager {
        +instantiate_model()
        +list_models()
    }
    
    GepettoPlugin --> SwapModelHandler : creates
    SwapModelHandler --> ModelManager : uses
    ModelManager --> LanguageModel : instantiates
    SwapModelHandler --> Config : updates
    Config --> LanguageModel : references
```

Sources: [gepetto/ida/handlers.py:160-181](), [gepetto/ida/ui.py:147-162](), [gepetto/models/kluster.py:1-67]()

## Feature Interaction and Workflow

For the best reverse engineering experience with Gepetto, consider the following workflow:

1. **Initial Analysis**: Use the "Explain function" feature to get a high-level understanding of the function's purpose and behavior.
2. **Improve Readability**: Use the "Rename variables" feature to make the decompiled code more readable with meaningful variable names.
3. **Further Analysis**: If needed, use the code generation features to create equivalent C or Python code for testing or further analysis.
4. **Direct Queries**: Use the CLI interface to ask specific questions about the function or related concepts.

```mermaid
graph TD
    subgraph "Analysis_Workflow"
        direction LR
        Start["Select Function"] --> Decompile["Decompile (F5)"]
        Decompile --> Explain["Explain Function\n(Ctrl+Alt+G)"]
        Explain --> Rename["Rename Variables\n(Ctrl+Alt+R)"]
        Rename --> GenerateCode["Generate Code\n(C or Python)"]
        GenerateCode --> CLI["Use CLI for\nSpecific Questions"]
        
        Explain -.-> CLI
        Rename -.-> CLI
    end
    
    subgraph "Code_Entities"
        ExplainHandler["ExplainHandler\n(handles explain action)"]
        RenameHandler["RenameHandler\n(handles rename action)"]
        GenerateCCodeHandler["GenerateCCodeHandler\n(handles C code generation)"]
        GeneratePythonCodeHandler["GeneratePythonCodeHandler\n(handles Python code generation)"]
        CLI_Module["gepetto/ida/cli.py\n(handles CLI interaction)"]
    end
    
    Explain --> ExplainHandler
    Rename --> RenameHandler
    GenerateCode --> GenerateCCodeHandler
    GenerateCode --> GeneratePythonCodeHandler
    CLI --> CLI_Module
```

Sources: [gepetto/ida/handlers.py:63-263](), [gepetto/ida/ui.py:1-188](), [README.md:70-97]()

## Best Practices and Tips

1. **Start with Function Explanation**: Always begin by getting an explanation of the function. This provides context that improves the results of other features.

2. **Iterative Renaming**: If you're not satisfied with the variable names suggested, you can run the "Rename variables" feature multiple times to get different suggestions.

3. **Model Selection**: Different models excel at different tasks:
   - For general-purpose use, GPT-4o is recommended for beginners
   - Local models through Ollama can be faster but may provide less detailed results
   - Specialized models may perform better for specific languages or domains

4. **Configuration**: Ensure your API keys are properly configured in `gepetto/config.ini` for the models you intend to use.

5. **Limitations**: Remember that while LLMs are powerful, they can still make mistakes. Always verify the results and use the plugin as an aid rather than relying on it entirely.

Sources: [README.md:1-129](), [gepetto/ida/handlers.py:1-263](), [gepetto/ida/ui.py:1-188]()

## Summary of Features

| Feature | Description | Access Method | Output |
|---------|-------------|---------------|--------|
| Explain Function | Get a human-readable explanation of what a function does | Context menu, Ctrl+Alt+G, Edit menu | Function comment |
| Rename Variables | Get better, more meaningful variable names | Context menu, Ctrl+Alt+R, Edit menu | Renamed variables in pseudocode |
| Generate C Code | Create compilable C code from the function | Context menu, Ctrl+Alt+C, Edit menu | `.c` file |
| Generate Python Code | Create equivalent Python code | Context menu, Ctrl+Alt+P, Edit menu | `.py` file |
| CLI Interface | Directly ask questions to the LLM | Input bar (select "Gepetto") | Console output |
| Model Selection | Switch between different LLM providers and models | Edit > Gepetto > Select model | Changes active model |

Sources: [README.md:70-97](), [gepetto/ida/handlers.py:1-263](), [gepetto/ida/ui.py:1-188]()

For more detailed information about specific features, please refer to the dedicated wiki pages:

- [Function Explanation](#4.1)
- [Variable Renaming](#4.2)
- [Code Generation](#4.3)
- [Model Selection and Management](#4.4)
- [Command Line Interface](#4.5)

---

# Page: Function Explanation

# Function Explanation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gepetto/ida/handlers.py](gepetto/ida/handlers.py)
- [gepetto/models/kluster.py](gepetto/models/kluster.py)

</details>



The Function Explanation feature is a core capability of Gepetto that uses large language models to automatically analyze and describe the purpose and behavior of decompiled functions in IDA Pro. This document details how to use this feature and explains its internal implementation.

For information about other features like variable renaming, see [Variable Renaming](#4.2) or for code generation capabilities, see [Code Generation](#4.3).

## Overview

The Function Explanation feature allows reverse engineers to quickly understand what a decompiled function does by having an LLM explain it in natural language. The explanation is added as a comment to the function, making it easier to understand complex code without manual analysis.

Sources: [README.md:3-5](), [README.md:71-73]()

## Usage

### Triggering the Function Explanation Feature

There are two ways to trigger the function explanation feature:

1. **Context Menu**: Right-click in the pseudocode window and select "Ask the model to explain the function"
2. **Hotkey**: Press `Ctrl` + `Alt` + `G`

Both methods will send the currently displayed decompiled function to the configured language model for analysis.

Sources: [README.md:71-76](), [README.md:89-91]()

### Example Workflow

```mermaid
flowchart TD
    subgraph "User Actions"
        A["Navigate to function in IDA Pro"]
        B["Trigger Explain Function feature"]
        C["Wait for LLM response"]
        D["Review explanation comment"]
    end
    
    A --> B
    B --> C
    C --> D
```

Sources: [README.md:3-7]()

## Internal Implementation

The Function Explanation feature consists of two main components:

1. `ExplainHandler`: Handles the user request and sends the decompiled code to the language model
2. `comment_callback`: Receives the response from the language model and adds it as a function comment

### Request Handling Process

```mermaid
sequenceDiagram
    actor "User" as User
    participant "IDA UI" as IDA
    participant "ExplainHandler" as Handler
    participant "LLM Model" as Model
    participant "comment_callback" as Callback
    
    User->>IDA: Trigger "Explain Function"
    IDA->>Handler: activate()
    Handler->>IDA: decompile(idaapi.get_screen_ea())
    IDA-->>Handler: Return decompiled function
    Handler->>Model: query_model_async(...)
    Note over Handler,Model: Sends decompiled code with prompt
    Model-->>Callback: Response with explanation
    Callback->>IDA: set_func_cmt(...)
    Callback->>IDA: refresh_view()
    IDA-->>User: Display function with explanation
```

Sources: [gepetto/ida/handlers.py:63-86](), [gepetto/ida/handlers.py:15-41]()

### ExplainHandler Class

The `ExplainHandler` class is an `idaapi.action_handler_t` implementation that:

1. Gets the decompiled output of the current function
2. Sends a request to the configured language model
3. Sets up a callback to handle the response

The handler creates a query that asks the model to:
- Explain what the function does
- Suggest a better name for the function

Sources: [gepetto/ida/handlers.py:63-86]()

### Query Formation

```mermaid
flowchart TD
    subgraph "Query Composition"
        P["Prompt: 'Can you explain what the following C function does and suggest a better name for it?'"]
        D["Decompiled Function Code"]
        Q["Complete Query"]
    end
    
    P --> Q
    D --> Q
    Q --> M["Language Model"]
```

Sources: [gepetto/ida/handlers.py:77-80]()

### Response Handling

The `comment_callback` function:

1. Formats the response by wrapping text at 80 characters
2. Preserves any existing non-Gepetto comments
3. Adds the formatted explanation as a function comment
4. Refreshes the view to display the new comment

The comment is formatted as:

```
----- Comment generated by Gepetto -----

[Model explanation here]

----------------------------------------

[Original comment if any]
```

Sources: [gepetto/ida/handlers.py:15-41]()

## Data Flow

```mermaid
flowchart LR
    subgraph "IDA Pro Environment"
        F["Selected Function"]
        D["HexRays Decompiler"]
        U["IDA UI"]
    end
    
    subgraph "Gepetto Plugin"
        H["ExplainHandler"]
        C["comment_callback"]
    end
    
    subgraph "External Service"
        L["Language Model"]
    end
    
    F --> D
    D --"Decompiled C code"--> H
    H --"Prompt + Code"--> L
    L --"Function explanation"--> C
    C --"Formatted comment"--> U
```

Sources: [gepetto/ida/handlers.py:63-86](), [gepetto/ida/handlers.py:15-41]()

## Performance Considerations

The function explanation feature tracks the time it takes to receive a response from the language model and displays this information when the operation completes. The elapsed time is calculated as the difference between when the request was sent and when the response was received.

```
{model} query finished in {time:.2f} seconds!
```

This helps users gauge the performance of different models and monitor response times.

Sources: [gepetto/ida/handlers.py:21-22](), [gepetto/ida/handlers.py:41]()

## Implementation Details

### Code Components

| Component | File | Purpose |
|-----------|------|---------|
| `ExplainHandler` | gepetto/ida/handlers.py | Sends decompiled code to LLM |
| `comment_callback` | gepetto/ida/handlers.py | Formats and adds the explanation as a comment |
| Action registration | gepetto/ida/ui.py | Registers the action with IDA Pro |
| Hotkey setup | gepetto/ida/ui.py | Associates the Ctrl+Alt+G hotkey with the action |

Sources: [gepetto/ida/handlers.py:63-86](), [gepetto/ida/handlers.py:15-41]()

### Function Explanation Mechanism

```mermaid
flowchart TD
    subgraph "Trigger Methods"
        CM["Context Menu"]
        HK["Hotkey (Ctrl+Alt+G)"]
    end
    
    subgraph "Gepetto Processing"
        EH["ExplainHandler.activate()"]
        DC["decompiler_output = ida_hexrays.decompile()"]
        QM["model.query_model_async()"]
        CC["comment_callback()"]
        FC["idc.set_func_cmt()"]
        RV["view.refresh_view()"]
    end
    
    CM --> EH
    HK --> EH
    EH --> DC
    DC --> QM
    QM --> CC
    CC --> FC
    CC --> RV
```

Sources: [gepetto/ida/handlers.py:63-86](), [gepetto/ida/handlers.py:15-41]()

## Best Practices

1. **Function Size**: The explanation feature works best on functions of moderate size. Extremely large functions may exceed token limits of some models.

2. **Model Selection**: Different LLM models may provide varying quality of explanations. For complex functions, more capable models like GPT-4o are recommended.

3. **Sequential Usage**: For best results, use the function explanation feature before using the variable renaming feature, as the model can use its own explanation to make more accurate variable name suggestions.

Sources: [README.md:94-97]()

## Related Features

The Function Explanation feature works well in conjunction with other Gepetto features:

1. **Variable Renaming**: After understanding a function, you can improve its readability by renaming variables with more descriptive names.

2. **Code Generation**: Based on the understanding of a function, you can generate equivalent C or Python code.

Sources: [README.md:94-97](), [gepetto/ida/handlers.py:131-155](), [gepetto/ida/handlers.py:184-263]()

## Limitations

- The Function Explanation feature requires access to the HexRays decompiler.
- The accuracy of explanations depends on the quality and capabilities of the selected language model.
- All supported LLMs are general-purpose and may not always provide perfectly accurate explanations for highly specialized or obfuscated code.

Sources: [README.md:100-103]()

---

# Page: Variable Renaming

# Variable Renaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gepetto/ida/handlers.py](gepetto/ida/handlers.py)
- [gepetto/models/kluster.py](gepetto/models/kluster.py)

</details>



## Purpose and Overview

The Variable Renaming feature in Gepetto allows users to leverage large language models to automatically suggest more meaningful names for local variables in decompiled functions. This functionality significantly improves code readability during reverse engineering by replacing generic compiler-generated variable names (like `v1`, `a2`, etc.) with descriptive names that reflect the variables' actual purposes and semantics.

For related functionality that helps understand function behavior, see [Function Explanation](#4.1). For information about the models that power these suggestions, see [Model Management System](#3.2).

Sources: [README.md:3-7]()

## User Workflow

### Variable Renaming Process

```mermaid
sequenceDiagram
    participant "User" as user
    participant "IDA Pro UI" as ida
    participant "RenameHandler" as handler
    participant "Language Model" as model
    participant "rename_callback" as callback
    participant "IDA Decompiler API" as api

    user->>ida: "Select function in decompiler view"
    user->>ida: "Right-click or press Ctrl+Alt+R"
    ida->>handler: "activate(ctx)"
    handler->>api: "decompile(get_screen_ea())"
    handler->>model: "query_model_async()"
    Note over handler,model: "Request JSON with original names as keys<br>and suggested names as values"
    model-->>callback: "JSON response"
    callback->>callback: "Parse JSON response"
    callback->>api: "rename_lvar() for each variable"
    callback->>ida: "Update function comment if needed"
    callback->>ida: "refresh_view()"
    ida-->>user: "Display renamed variables"
```

Sources: [gepetto/ida/handlers.py:131-155](), [gepetto/ida/handlers.py:91-126]()

## How to Use Variable Renaming

### Access Methods

There are two ways to trigger the Variable Renaming feature:

1. **Context Menu**: Right-click in the decompiler window and select "Suggest better variable names"
2. **Hotkey**: Press `Ctrl + Alt + R` while in the decompiler view

### Best Practices

For optimal results:

- Request a function explanation first (using `Ctrl + Alt + G`) before requesting variable renaming. This allows the model to better understand the function's purpose and provide more accurate variable names.
- If you're not satisfied with the suggested names, you can run the command again to get different suggestions due to the element of randomness in LLM responses.

Sources: [README.md:88-97]()

## Implementation Details

### Component Architecture

```mermaid
graph TD
    subgraph "User Interface"
        ContextMenu["Context Menu: Suggest better variable names"]
        Hotkey["Hotkey: Ctrl+Alt+R"]
    end
    
    subgraph "Gepetto Plugin"
        RenameHandler["RenameHandler class"]
        rename_callback["rename_callback function"]
        model["gepetto.config.model"]
    end
    
    subgraph "IDA Pro API"
        decompile["ida_hexrays.decompile()"]
        rename_lvar["ida_hexrays.rename_lvar()"]
        refresh_view["view.refresh_view()"]
        func_cmt["idc.get_func_cmt() / set_func_cmt()"]
    end
    
    ContextMenu-->RenameHandler
    Hotkey-->RenameHandler
    RenameHandler-->decompile
    RenameHandler-->|"query_model_async()"|model
    model-->rename_callback
    rename_callback-->rename_lvar
    rename_callback-->func_cmt
    rename_callback-->refresh_view
```

Sources: [gepetto/ida/handlers.py:131-155](), [gepetto/ida/handlers.py:91-126]()

## Technical Process

### Query Formation

When the user triggers the Variable Renaming feature, the following happens:

1. The `RenameHandler.activate()` method constructs a query to the language model that includes:
   - The decompiled C code of the current function
   - Instructions to analyze the function and suggest better variable names
   - A specific request to return the suggestions as a JSON object
   - A format specification (keys = original names, values = proposed names)

2. The query is sent to the configured language model via the `query_model_async()` method, with the `rename_callback` function set to handle the response.

```
Analyze the following C function:
[decompiled code here]
Suggest better variable names, reply with a JSON array where keys are the original
names and values are the proposed names. Do not explain anything, only print the 
JSON dictionary.
```

Sources: [gepetto/ida/handlers.py:143-149]()

### Response Processing

When the LLM responds:

1. The `rename_callback` function parses the JSON response into a dictionary of original and suggested variable names
2. It iterates through each variable name pair and:
   - Calls `ida_hexrays.rename_lvar()` to rename each variable in the decompiler
   - Keeps track of successfully renamed variables
3. It updates any function comments to reflect the new variable names
4. It refreshes the decompiler view to show the changes immediately

Sources: [gepetto/ida/handlers.py:91-126]()

## Example

### Before Renaming

```c
int __cdecl sub_401000(int a1, int a2) {
  int v1;
  int v2;
  int v3;
  
  v1 = a1 + a2;
  v2 = 0;
  while (v2 < v1) {
    v3 = v2 * 2;
    if (v3 > 10) {
      break;
    }
    v2++;
  }
  return v2;
}
```

### After Renaming

```c
int __cdecl sub_401000(int first_param, int second_param) {
  int sum;
  int counter;
  int doubled_value;
  
  sum = first_param + second_param;
  counter = 0;
  while (counter < sum) {
    doubled_value = counter * 2;
    if (doubled_value > 10) {
      break;
    }
    counter++;
  }
  return counter;
}
```

## Integration with Other Features

The Variable Renaming feature works well in combination with the Function Explanation feature. When you use Function Explanation first, the LLM gains context about the function's purpose, which helps it generate more accurate variable names. Additionally, if you use the Variable Renaming feature after an explanation has been added as a comment, the rename process will also update variable references within that explanation comment.

Sources: [gepetto/ida/handlers.py:116-120]()

## Technical Considerations

- The feature requires the HexRays decompiler to be available in IDA Pro
- The LLM must support JSON response formatting for this feature to work properly
- Certain models may provide better variable naming suggestions than others

As indicated in the model manager configurations, all supported models are capable of performing the variable renaming task, though the quality of suggestions may vary.

Sources: [README.md:100-103](), [gepetto/models/kluster.py:1-67]()

---

# Page: Code Generation

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gepetto/ida/handlers.py](gepetto/ida/handlers.py)
- [gepetto/models/kluster.py](gepetto/models/kluster.py)

</details>



## Purpose and Scope

The Code Generation feature in Gepetto enables users to convert decompiled C functions into executable C code or equivalent Python code. When reverse engineering binary files, the HexRays decompiler produces C-like code that may be missing headers, contain artifacts, or use compiler-specific constructs. This feature leverages large language models to transform this decompiled output into clean, compilable code that retains the original functionality.

For information about other Gepetto features like explaining functions or renaming variables, see [Function Explanation](#4.1) and [Variable Renaming](#4.2).

## Feature Overview

Gepetto provides two code generation options:

1. **C Code Generation:** Transforms decompiled C code into compilable C code with proper headers
2. **Python Code Generation:** Converts decompiled C code into equivalent Python code with usage examples

Both generators use the configured language model to interpret the decompiler output and produce cleaned-up, executable code that's saved to a file in the current working directory.

Sources: [gepetto/ida/handlers.py:184-222](), [gepetto/ida/handlers.py:225-263]()

## Usage

The Code Generation feature is accessible through the IDA Pro context menu in the pseudocode window. Simply right-click on a decompiled function and select either "Generate C Code" or "Generate Python Code" from the Gepetto submenu.

![Code Generation Usage Diagram](diagram)

```mermaid
sequenceDiagram
    participant "User" as U
    participant "IDA Pro UI" as IDA
    participant "Gepetto Plugin" as GP
    participant "LLM" as LLM
    participant "File System" as FS
    
    U->>IDA: Right-click in decompiler window
    U->>IDA: Select "Generate C Code" or "Generate Python Code"
    IDA->>GP: Invoke handler
    GP->>IDA: Get decompiled function
    GP->>LLM: Send prompt with decompiled code
    Note over GP,LLM: For C: Request executable C code with headers
    Note over GP,LLM: For Python: Request equivalent Python code with examples
    LLM-->>GP: Return generated code
    GP->>FS: Save to [project_name]_[function_name].[c/py]
    GP->>IDA: Display confirmation message
```

Sources: [README.md:72-86](), [gepetto/ida/handlers.py:184-222](), [gepetto/ida/handlers.py:225-263]()

## Implementation Details

The Code Generation feature is implemented through two handler classes in the Gepetto plugin:

### Internal Components

```mermaid
classDiagram
    class "GenerateCCodeHandler" {
        +activate(ctx)
        -_save_c_code(view, response)
    }
    
    class "GeneratePythonCodeHandler" {
        +activate(ctx)
        -_save_python_code(view, response)
    }
    
    class "LanguageModel" {
        +query_model_async()
    }
    
    "GenerateCCodeHandler" --> "LanguageModel" : uses
    "GeneratePythonCodeHandler" --> "LanguageModel" : uses
```

Sources: [gepetto/ida/handlers.py:184-222](), [gepetto/ida/handlers.py:225-263]()

### C Code Generation

The `GenerateCCodeHandler` class handles the generation of C code:

1. When activated, it obtains the decompiled function's content
2. It constructs a prompt asking the LLM to generate executable C code with necessary headers
3. The prompt and a callback function are passed to the language model asynchronously
4. The callback function `_save_c_code` receives the generated code and saves it to a file

Sources: [gepetto/ida/handlers.py:184-222]()

### Python Code Generation

The `GeneratePythonCodeHandler` class works similarly:

1. When activated, it obtains the decompiled function's content
2. It constructs a prompt asking the LLM to generate equivalent Python code with usage examples
3. The prompt and a callback function are passed to the language model asynchronously
4. The callback function `_save_python_code` receives the generated code and saves it to a file

Sources: [gepetto/ida/handlers.py:225-263]()

## Code Generation Workflow

### Code Generation Process Flow

```mermaid
graph TB
    subgraph "User Action"
        A["Select function in IDA"]
        B["Right-click and select code generation option"]
    end
    
    subgraph "Gepetto Processing"
        C["GenerateCCodeHandler or GeneratePythonCodeHandler"]
        D["ida_hexrays.decompile() gets function text"]
        E["Construct prompt with decompiled code"]
        F["Call LanguageModel.query_model_async()"]
    end
    
    subgraph "LLM Processing"
        G["Process decompiled code"]
        H["Generate clean, executable code"]
    end
    
    subgraph "Result Handling"
        I["_save_c_code() or _save_python_code()"]
        J["Write to [project_name]_[function_name].[c/py]"]
        K["Refresh view and display confirmation"]
    end
    
    A-->B
    B-->C
    C-->D
    D-->E
    E-->F
    F-->G
    G-->H
    H-->I
    I-->J
    J-->K
```

Sources: [gepetto/ida/handlers.py:184-222](), [gepetto/ida/handlers.py:225-263]()

## Implementation Details

### C Code Generation Prompt

The C code generation feature uses the following prompt to instruct the language model:

```
Please generate executable C code based on the following decompiled C code 
and ensure it includes all necessary header files and other information:
[decompiled_function_text]
```

This prompt asks the model to:
1. Analyze the decompiled function
2. Add missing header files
3. Generate compilable C code that preserves the original functionality

Sources: [gepetto/ida/handlers.py:198-202]()

### Python Code Generation Prompt

The Python code generation feature uses this prompt:

```
Please generate equivalent Python code based on the following decompiled C code, 
and provide an example of the function call:
[decompiled_function_text]
```

This prompt asks the model to:
1. Analyze the decompiled C function
2. Create equivalent Python code
3. Provide an example of how to call the function

Sources: [gepetto/ida/handlers.py:239-243]()

## Output Handling

### File Naming Convention

Both code generators save their output to files using a consistent naming pattern:
- For C code: `[project_name]_[function_name].c`
- For Python code: `[project_name]_[function_name].py`

Where:
- `project_name` is obtained from `idaapi.get_root_filename()`
- `function_name` is obtained from `idc.get_func_name(idaapi.get_screen_ea())`

This naming convention ensures that generated files are easily associated with their source functions.

Sources: [gepetto/ida/handlers.py:212-215](), [gepetto/ida/handlers.py:253-256]()

## Integration with Model System

### Code Generation and Model System Relationship

```mermaid
graph TD
    subgraph "Code Generation Handlers"
        GCHandler["GenerateCCodeHandler"]
        GPHandler["GeneratePythonCodeHandler"]
    end
    
    subgraph "Model System"
        MM["gepetto.models.model_manager"]
        LM["LanguageModel<br>(Base Class)"]
        GPT["GPT Models"]
        AZ["Azure Models"]
        LLMS["LM Studio Models"]
        OLL["Ollama Models"]
        KLU["Kluster Models"]
        GRQ["Groq Models"]
    end
    
    GCHandler-->LM
    GPHandler-->LM
    LM-->GPT
    LM-->LLMS
    LM-->OLL
    GPT-->AZ
    GPT-->KLU
    GPT-->GRQ
    
    MM-->GPT
    MM-->LLMS
    MM-->OLL
```

The code generation feature works with any language model configured in Gepetto, as it uses the common `query_model_async()` interface implemented by all model types.

Sources: [gepetto/ida/handlers.py:198-202](), [gepetto/ida/handlers.py:239-243](), [gepetto/models/kluster.py:10-67]()

## Best Practices and Limitations

### Best Practices

1. **Review Generated Code**: Always review the generated code before using it, as LLMs may sometimes misinterpret the decompiled function or introduce errors.

2. **Use with Explanation Feature**: For better results, use the [Function Explanation](#4.1) feature before generating code to give the model more context.

3. **Model Selection**: More powerful models (like GPT-4o) generally produce better code generation results compared to smaller models.

### Limitations

1. **Complex Functions**: Very complex or obfuscated functions may not be accurately translated.

2. **Platform-Specific Code**: The generated C code may need adjustments for specific platforms or compilers.

3. **External Dependencies**: The model has no knowledge of external dependencies or custom types used in the original binary.

## Conclusion

The Code Generation feature provides a powerful way to transform decompiled functions into clean, executable code that can be used for further analysis or reimplementation. By leveraging LLMs, it saves significant time compared to manual code reconstruction while providing both C and Python versions of the analyzed functions.

---

# Page: Model Selection and Management

# Model Selection and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gepetto/config.ini](gepetto/config.ini)
- [gepetto/ida/ui.py](gepetto/ida/ui.py)
- [gepetto/models/kluster.py](gepetto/models/kluster.py)

</details>



This document explains how to select and switch between different large language models (LLMs) within the Gepetto plugin. It covers the model selection UI, the underlying implementation, and how the system handles model configuration. For details on adding new model providers to Gepetto, see [Adding New Model Providers](#7.1).

## Overview of Model System

Gepetto supports a wide variety of language models from different providers. These models can be selected through the IDA Pro interface, with the currently active model used for all Gepetto operations (function explanation, variable renaming, code generation, etc.).

The model selection system consists of:
1. A menu-based UI for selecting models
2. Configuration management for model API keys and endpoints
3. A model manager that handles registration and initialization of model providers

Sources: [gepetto/ida/ui.py:147-162](), [README.md:78-80]()

## Model Selection UI

Gepetto adds a model selection menu to IDA Pro's interface, organized by provider. Each supported model is listed under its respective provider's submenu.

### Model Selection Menu

![Model Selection UI Structure](https://github.com/JusticeRage/Gepetto/blob/main/readme/select_model.png?raw=true)

The model selection UI is accessible via:
- The **Edit > Gepetto > Select model** menu in IDA Pro
- Each provider has its own submenu containing individual models
- The currently selected model is indicated with a checkmark

```mermaid
flowchart TD
    subgraph "Gepetto Menu Structure"
        EditMenu["Edit Menu"]
        GepettoMenu["Gepetto Menu"]
        SelectModel["Select model"]
        Provider1["Provider (e.g. OpenAI)"]
        Provider2["Provider (e.g. Ollama)"]
        Model1["Model (e.g. gpt-4o)"]
        Model2["Model (e.g. llama3)"]
        
        EditMenu --> GepettoMenu
        GepettoMenu --> SelectModel
        SelectModel --> Provider1
        SelectModel --> Provider2
        Provider1 --> Model1
        Provider2 --> Model2
    end
```

Sources: [gepetto/ida/ui.py:147-162](), [README.md:78-80]()

## Model Selection Implementation

When a user selects a model, Gepetto updates the active model and refreshes the UI to reflect the change.

```mermaid
sequenceDiagram
    participant User
    participant Menu as "IDA Menu"
    participant Handler as "SwapModelHandler"
    participant Config as "gepetto.config"
    participant UI as "GepettoPlugin"
    
    User->>Menu: Select model from menu
    Menu->>Handler: Activate model (SwapModelHandler)
    Handler->>Config: Update active model
    Handler->>UI: regenerate_model_select_menu()
    UI->>UI: detach_actions()
    UI->>UI: bind_model_switch_action()
    UI-->>User: Update UI (checkmark on selected model)
```

The model switching process:

1. The user selects a model from the menu
2. The `SwapModelHandler` class processes the selection
3. The configuration is updated with the new model
4. The menu is regenerated to show the currently active model

Sources: [gepetto/ida/ui.py:111-129](), [gepetto/ida/ui.py:147-162]()

## Supported Model Providers

Gepetto supports various model providers, each with their own set of models. The following table lists the main providers and their configuration requirements:

| Provider | Config Section | Key Configuration Items |
|----------|---------------|-------------------------|
| OpenAI | `[OpenAI]` | `API_KEY`, `BASE_URL` |
| Azure OpenAI | `[AzureOpenAI]` | `BASE_URL`, `API_KEY` |
| Ollama | `[Ollama]` | `HOST` |
| LM Studio | `[LMStudio]` | `BASE_URL` |
| Groq | `[Groq]` | `API_KEY`, `BASE_URL` |
| Together | `[Together]` | `API_KEY`, `BASE_URL` |
| Novita AI | `[NovitaAI]` | `API_KEY` |
| Kluster | `[Kluster]` | `API_KEY`, `BASE_URL` |
| DeepSeek | `[DeepSeek]` | `API_KEY`, `BASE_URL` |
| OpenRouter | `[OpenRouter]` | `API_KEY`, `BASE_URL` |
| SiliconFlow | `[SiliconFlow]` | `API_KEY`, `BASE_URL` |
| Aliyun | `[Aliyun]` | `API_KEY`, `BASE_URL` |
| OpenAICompatible | `[OpenAICompatible]` | `NAME`, `API_KEY`, `BASE_URL` |

Sources: [gepetto/config.ini:1-118](), [README.md:28-66]()

## Model Class Architecture

Gepetto uses a class hierarchy to manage different model providers. All models inherit from a base class that provides a common interface for interacting with language models.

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
        +query_model(query, cb, stream, additional_model_options)
    }
    
    class Kluster {
        +get_menu_name() string
        +supported_models() list
        +is_configured_properly() bool
    }
    
    LanguageModel <|-- GPT
    GPT <|-- Kluster
    
    note for LanguageModel "Base class for all model providers"
    note for GPT "Common implementation for OpenAI-compatible APIs"
    note for Kluster "Example of a specific model provider"
```

Key components of each model class:
- `get_menu_name()`: Returns the display name for the provider in the menu
- `supported_models()`: Lists available models for this provider
- `is_configured_properly()`: Checks if required configuration is present
- `query_model_async()`: Method for sending queries to the model

Sources: [gepetto/models/kluster.py:23-67]()

## Configuration and Model Management

The model system uses a configuration file (`config.ini`) to store API keys, endpoints, and other settings. The main configuration is located in the `[Gepetto]` section, which includes the currently selected model.

```mermaid
graph TB
    subgraph "Model Configuration System"
        ConfigFile["config.ini"]
        ConfigModule["gepetto.config"]
        ModelManager["Model Manager"]
        ModelInstance["Initialized Model Instance"]
        
        ConfigFile -->|"Loads settings"| ConfigModule
        ConfigModule -->|"Initializes"| ModelManager
        ModelManager -->|"Creates"| ModelInstance
        
        GepettoSection["[Gepetto]\nMODEL = gpt-4o"]
        ModelSections["Provider Sections\n[OpenAI], [Ollama], etc."]
        
        ConfigFile --> GepettoSection
        ConfigFile --> ModelSections
    end
```

Key features:
- The active model is stored in `config.ini` under `[Gepetto]` section
- Each provider has its own configuration section with API keys and other settings
- The model manager handles registration and initialization of all model providers
- Some providers can list available models dynamically (e.g., Ollama lists local models)

Sources: [gepetto/config.ini:1-10](), [gepetto/ida/ui.py:147-162]()

## Configuring Model Providers

To use a specific model provider:

1. Edit the `gepetto/config.ini` file to add your API key for the desired provider
2. Ensure any required services are running (e.g., Ollama or LM Studio for local models)
3. Restart IDA Pro or reload the Gepetto plugin
4. Select your model from the Edit > Gepetto > Select model menu

Example configuration for OpenAI:
```ini
[OpenAI]
API_KEY = your_api_key_here
```

For local models via Ollama:
```ini
[Ollama]
HOST = http://localhost:11434
```

Sources: [gepetto/config.ini:10-25](), [gepetto/config.ini:52-54]()

## Default Model Configuration

The default model is set in the configuration file:

```ini
[Gepetto]
MODEL = gpt-4o
```

This setting determines which model is active when the plugin starts. If the specified model isn't available (e.g., if its API key isn't configured), Gepetto will attempt to use a fallback model.

Sources: [gepetto/config.ini:1-3]()

## Model Selection UI Implementation

The model selection menu is dynamically generated when the plugin initializes:

```mermaid
flowchart TD
    subgraph "Model Selection Implementation"
        Init["GepettoPlugin.init()"]
        GenMenu["generate_model_select_menu()"]
        ThreadStart["Start background thread"]
        DetachActions["detach_actions()"]
        ListModels["model_manager.list_models()"]
        BindModels["For each model:\nbind_model_switch_action()"]
        
        Init -->|"Calls"| GenMenu
        GenMenu -->|"For UI responsiveness"| ThreadStart
        ThreadStart -->|"First"| DetachActions
        DetachActions -->|"Then"| ListModels
        ListModels -->|"For each provider"| BindModels
    end
```

Key implementation details:
- Menu generation happens in a background thread to avoid blocking the UI
- Each model is bound to a unique action that handles model switching
- The currently selected model is marked with a checkmark
- When a model is selected, the menu is regenerated to reflect the change

Sources: [gepetto/ida/ui.py:97-98](), [gepetto/ida/ui.py:147-162]()

## Model Registration System

Models are registered with the model manager, which maintains a list of available model providers:

```mermaid
sequenceDiagram
    participant ModelFile as "Model Implementation File"
    participant ModelClass as "Model Class (e.g., Kluster)"
    participant ModelManager as "gepetto.models.model_manager"
    participant UI as "UI Generation"
    
    ModelFile->>ModelClass: Define model class
    ModelClass->>ModelManager: register_model(ModelClass)
    Note over ModelManager: Adds to available models
    UI->>ModelManager: list_models()
    ModelManager-->>UI: Return registered models
    UI->>ModelClass: supported_models()
    ModelClass-->>UI: Return available models
    UI->>UI: Generate menu entries
```

To add a new model:
1. Create a new model class implementing the required interface
2. Register the model with the model manager
3. Implement the necessary methods to interact with the model provider's API

Sources: [gepetto/models/kluster.py:67]()

## Special Cases: Local Models

Local model providers like Ollama and LM Studio require:
1. A running local service (Ollama or LM Studio Developer server)
2. Proper configuration of the connection endpoint in `config.ini`

These models only appear in the model selection menu if their corresponding services are running when Gepetto initializes.

Sources: [README.md:41](), [README.md:64-65]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gepetto/ida/cli.py](gepetto/ida/cli.py)
- [gepetto/ida/ui.py](gepetto/ida/ui.py)
- [gepetto/models/local_ollama.py](gepetto/models/local_ollama.py)

</details>



## Purpose and Overview

The Command Line Interface (CLI) provides direct text interaction with the selected language model from within IDA Pro. This feature allows users to ask questions, request explanations, or get assistance directly through a command-line interface, without the need to interact with the decompiled code view.

For information about other features like function explanation, variable renaming, and code generation, see [Features and Usage](#4).

Sources: [gepetto/ida/cli.py:1-65]()

## Architecture and Integration

The CLI component is integrated with IDA Pro's built-in command-line interface system. It maintains a conversation history to provide context to the language model, simulating memory across multiple interactions.

```mermaid
graph TD
    subgraph "IDA Pro Environment"
        IdaCLI["ida_kernwin.cli_t\n(IDA Pro CLI System)"]
        IdaUI["IDA Pro UI"]
        IdaEvents["IDA Events\n(Open/Close DB, Termination)"]
    end

    subgraph "Gepetto CLI Component"
        GepettoCLI["GepettoCLI Class"]
        ConversationHistory["MESSAGES List\n(Conversation History)"]
        RegisterCLI["register_cli() Function"]
        LifecycleCallback["cli_lifecycle_callback() Function"]
    end

    subgraph "Model System"
        ModelConfig["gepetto.config.model"]
        ModelQuery["query_model_async()"]
        StreamHandler["Stream Response Handler"]
    end

    %% Relationships
    IdaCLI --> GepettoCLI
    GepettoCLI --> ConversationHistory
    GepettoCLI --> ModelQuery
    ModelQuery --> StreamHandler
    RegisterCLI --> GepettoCLI
    RegisterCLI --> LifecycleCallback
    IdaEvents --> LifecycleCallback
    ModelConfig --> ModelQuery
```

Sources: [gepetto/ida/cli.py:10-21](), [gepetto/ida/cli.py:16-42](), [gepetto/ida/cli.py:47-64]()

## Technical Implementation

### CLI Class

The CLI is implemented as a class named `GepettoCLI` that inherits from IDA Pro's built-in `ida_kernwin.cli_t` class. This class defines the CLI's behavior, appearance, and response to user input.

```mermaid
classDiagram
    class "ida_kernwin.cli_t" {
        <<IDA Pro Base Class>>
        +OnExecuteLine(line)
        +OnKeydown(line, x, sellen, vkey, shift)
    }
    
    class "GepettoCLI" {
        +flags: int
        +sname: str
        +lname: str
        +hint: str
        +OnExecuteLine(line)
        +OnKeydown(line, x, sellen, vkey, shift)
    }
    
    "ida_kernwin.cli_t" <|-- "GepettoCLI"
```

The `GepettoCLI` class overrides:
- `OnExecuteLine`: Processes user input and sends it to the language model
- `OnKeydown`: Available for custom key handling (currently not implemented)

Sources: [gepetto/ida/cli.py:16-42]()

### Conversation Management

The CLI maintains a conversation history in the global `MESSAGES` list. This list starts with a system message that sets the context for the language model, establishing its role as a helpful assistant for reverse engineering tasks.

Each time a user enters a command, it's added to the conversation history with the "user" role. When the model responds, its output is printed directly to the console.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "GepettoCLI"
    participant History as "MESSAGES List"
    participant Model as "LLM Model"
    
    User->>CLI: Input command
    CLI->>History: Add user message
    CLI->>Model: query_model_async(MESSAGES, stream=True)
    loop For each chunk in response
        Model-->>CLI: stream_callback(content)
        CLI-->>User: Print content chunk
    end
    Note over CLI,Model: This streaming approach provides immediate feedback
```

Sources: [gepetto/ida/cli.py:11-14](), [gepetto/ida/cli.py:22-41]()

### Response Streaming

The CLI uses the LLM's streaming capabilities to display responses as they're generated, rather than waiting for the complete response. This provides immediate feedback to the user.

The streaming is handled through a callback function that:
1. Prints each chunk of content as it arrives
2. Adds a newline when the stream is finished

Sources: [gepetto/ida/cli.py:24-35](), [gepetto/models/local_ollama.py:46-77]()

### Lifecycle Management

The CLI is registered during Gepetto plugin initialization and is managed through IDA Pro's notification system. A lifecycle callback handles various events:

- When a database is opened (`NW_OPENIDB`): The CLI is registered
- When a database is closed (`NW_CLOSEIDB`) or IDA terminates (`NW_TERMIDA`): The CLI is unregistered

This ensures proper cleanup and prevents resource leaks.

Sources: [gepetto/ida/cli.py:47-64](), [gepetto/ida/ui.py:105]()

## Using the CLI

### Accessing the CLI

The CLI can be accessed in IDA Pro by:
1. Opening the CLI panel in IDA Pro (typically available from the View menu or by pressing the backtick key `` ` ``)
2. Typing the prefix "Gepetto" to select the Gepetto CLI

### Interaction Pattern

The CLI operates as a conversational interface:
1. You enter a query or command
2. The language model processes your input, considering previous interactions
3. Responses appear in real-time as they are generated

### Example Use Cases

1. **General Code Understanding**:
   ```
   What does the SHA-256 algorithm do?
   ```

2. **Specific Function Analysis**:
   ```
   How would a function that implements RC4 encryption typically look?
   ```

3. **Assembly Pattern Recognition**:
   ```
   What high-level operation might this assembly represent: xor eax, eax; loop_start: mov ecx, [esi+eax]; add ebx, ecx; inc eax; cmp eax, edx; jl loop_start
   ```

4. **Reversing Strategy**:
   ```
   I'm analyzing malware with heavy string obfuscation. What approaches should I consider?
   ```

The CLI maintains context throughout the conversation, allowing for follow-up questions and continuous dialogue.

## Integration with Other Components

The CLI component interacts with several key parts of the Gepetto system:

```mermaid
graph TD
    subgraph "Gepetto Plugin"
        CLI["Command Line Interface\n(GepettoCLI)"]
        PluginInit["Plugin Initialization\n(GepettoPlugin.init)"]
        ModelManager["Model Management System"]
        ModelConfig["gepetto.config.model"]
    end
    
    subgraph "IDA Pro"
        IdaCLI["IDA CLI System"]
        IdaEvents["IDA Lifecycle Events"]
    end
    
    %% Relationships
    PluginInit -->|"Registers"| CLI
    CLI -->|"Inherits from"| IdaCLI
    CLI -->|"Uses"| ModelConfig
    ModelConfig -->|"Provided by"| ModelManager
    IdaEvents -->|"Triggers lifecycle\ncallbacks"| CLI
```

Sources: [gepetto/ida/ui.py:102-105](), [gepetto/ida/cli.py:37-41]()

## Limitations and Considerations

1. **History Persistence**: The conversation history is maintained in memory and is reset when IDA Pro is closed or a new database is loaded.

2. **Model Selection**: The CLI uses the currently selected language model (as set in the Gepetto configuration). To change the model used by the CLI, you need to switch the model through the menu. For more information on model selection, see [Model Selection and Management](#4.4).

3. **Authentication**: The CLI uses the same authentication and configuration as the rest of Gepetto. Ensure your model is properly configured before using the CLI.

4. **Performance**: For complex queries or when using local models with limited resources, responses may take time to generate.

## Summary

The Command Line Interface provides a direct, text-based way to interact with language models within IDA Pro. By maintaining conversation history and using streaming responses, it creates a responsive, chat-like experience for users seeking assistance with reverse engineering tasks.

---

# Page: Model Integrations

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

# Page: OpenAI Integration

# OpenAI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gepetto/config.ini](gepetto/config.ini)
- [gepetto/models/openai.py](gepetto/models/openai.py)

</details>



This page documents how Gepetto integrates with OpenAI's models, including GPT-3.5 Turbo, GPT-4 Turbo, GPT-4o, and GPT-4o Mini. The integration allows Gepetto to leverage these models for analyzing decompiled functions in IDA Pro. For other model providers, see [Azure OpenAI Integration](#5.2), [Local Model Integrations](#5.3), or [Other Cloud Model Integrations](#5.4).

## Overview

OpenAI integration is implemented through the `GPT` class, which serves as both a standalone model provider and a base class for other OpenAI API-compatible integrations. By default, Gepetto is configured to use GPT-4o, though users can select from several available OpenAI models.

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
        +query_model(query, cb, stream, additional_model_options)
        +query_model_async(query, cb, stream, additional_model_options)
        +get_menu_name() string
        +supported_models() list
        +is_configured_properly() bool
    }
    
    class "Other OpenAI API Compatible Providers" {
        AzureOpenAI
        Groq
        SiliconFlow
        OpenAICompatible
        Aliyun
        Kluster
        Together
        NovitaAI
        OpenRouter
        DeepSeek
    }
    
    LanguageModel <|-- GPT
    GPT <|-- "Other OpenAI API Compatible Providers"
```

Sources: [gepetto/models/openai.py:20-116]()

## Configuration

To use OpenAI integration, users must configure their API key and optionally set a base URL and proxy in the `config.ini` file.

### Required Configuration

| Setting | Location | Description |
|---------|----------|-------------|
| `API_KEY` | `[OpenAI]` section | Your OpenAI API key (can also be set via `OPENAI_API_KEY` environment variable) |
| `MODEL` | `[Gepetto]` section | Default model to use (e.g., `gpt-4o`) |

### Optional Configuration

| Setting | Location | Description |
|---------|----------|-------------|
| `BASE_URL` | `[OpenAI]` section | Alternative endpoint URL (can also be set via `OPENAI_BASE_URL` environment variable) |
| `PROXY` | `[Gepetto]` section | HTTP proxy for API requests |

### Example Configuration

```ini
[Gepetto]
MODEL = gpt-4o
PROXY = http://my-proxy:8080

[OpenAI]
API_KEY = sk-your-api-key-here
BASE_URL = 
```

Sources: [gepetto/config.ini:1-17]()

## Supported Models

The OpenAI integration supports the following models:

| Model Name | Variable | Description |
|------------|----------|-------------|
| `gpt-3.5-turbo-0125` | `GPT3_MODEL_NAME` | Faster and more cost-effective model |
| `gpt-4-turbo` | `GPT4_MODEL_NAME` | More powerful model with larger context window |
| `gpt-4o` | `GPT4o_MODEL_NAME` | Default model, latest multimodal GPT-4 |
| `gpt-4o-mini` | `GPT4o_MINI_MODEL_NAME` | Smaller, faster version of GPT-4o |

Sources: [gepetto/models/openai.py:14-17](), [gepetto/models/openai.py:26-27]()

## Integration Architecture

The OpenAI integration follows this architecture when handling requests:

```mermaid
sequenceDiagram
    participant User as "User in IDA Pro"
    participant Handler as "Gepetto Handler"
    participant GPTClass as "GPT Class"
    participant OpenAIAPI as "OpenAI API"
    
    User->>Handler: Select function & request action
    Handler->>Handler: Format prompt with function code
    Handler->>GPTClass: query_model_async(prompt, callback)
    
    GPTClass->>GPTClass: Format OpenAI API request
    GPTClass->>OpenAIAPI: Send API request
    
    alt Stream=True
        OpenAIAPI-->>GPTClass: Stream response chunks
        loop For each chunk
            GPTClass-->>Handler: Process and deliver chunk
            Handler-->>User: Update UI with chunk
        end
    else Stream=False
        OpenAIAPI-->>GPTClass: Return complete response
        GPTClass-->>Handler: Return complete text
        Handler-->>User: Update UI with response
    end
```

Sources: [gepetto/models/openai.py:56-103](), [gepetto/models/openai.py:106-115]()

## Implementation Details

### Class Structure

The OpenAI integration is implemented through the `GPT` class in [gepetto/models/openai.py](), which inherits from the abstract `LanguageModel` class. This class:

1. Configures connection to OpenAI API with proper authentication
2. Provides methods to query models with streaming and non-streaming options
3. Handles error conditions like context length exceeded
4. Serves as a base class for other providers that use OpenAI-compatible APIs

```mermaid
flowchart TD
    subgraph "Config System"
        config_ini["config.ini"]
        env_vars["Environment Variables"]
    end
    
    subgraph "GPT Class Implementation"
        constructor["__init__() Constructor"]
        query["query_model()"]
        query_async["query_model_async()"]
        supported["supported_models()"]
        configured["is_configured_properly()"]
        menu_name["get_menu_name()"]
    end
    
    subgraph "External Libraries"
        openai_lib["openai Python Library"]
        httpx["httpx HTTP Client"]
    end
    
    config_ini -->|"API_KEY, BASE_URL"| constructor
    env_vars -->|"OPENAI_API_KEY, OPENAI_BASE_URL"| constructor
    constructor -->|"Creates"| openai_lib
    constructor -->|"Configures"| httpx
    
    query -->|"Uses"| openai_lib
    query_async -->|"Calls in thread"| query
```

Sources: [gepetto/models/openai.py:20-116]()

### Query Processing Flow

When a user requests an analysis of a function, the query process follows these steps:

1. The handler formats a prompt with the decompiled function code
2. The handler calls `query_model_async()` with the prompt and a callback function
3. `query_model_async()` creates a new thread and calls `query_model()`
4. `query_model()` formats the query as a message and sends it to the OpenAI API
5. Depending on the `stream` parameter:
   - If `stream=False`: Wait for complete response and call callback once
   - If `stream=True`: Process response chunks as they arrive and call callback for each chunk
6. Handle any errors that occur during the process

Sources: [gepetto/models/openai.py:56-115]()

### Error Handling

The OpenAI integration includes specific error handling for common issues:

- Context length exceeded: Detected with regex and user-friendly message shown
- OpenAI API errors: Caught and displayed with model information
- General exceptions: Caught and displayed with error information

Sources: [gepetto/models/openai.py:92-102]()

## Registration with Model Manager

The `GPT` class is registered with Gepetto's model manager system, making it available for selection in the UI:

```python
gepetto.models.model_manager.register_model(GPT)
```

This registration makes the OpenAI integration available in the model selection menu, allowing users to choose between different OpenAI models.

Sources: [gepetto/models/openai.py:117]()

## Usage Tips

1. **API Key Management**: For security, consider using environment variables (`OPENAI_API_KEY`) instead of storing your API key in the configuration file.

2. **Model Selection**: 
   - Use `gpt-3.5-turbo-0125` for faster, cheaper analysis of simpler functions
   - Use `gpt-4o` for more complex functions that require deeper understanding

3. **Proxy Configuration**: If you're behind a corporate firewall, configure the `PROXY` setting in the `[Gepetto]` section to route API requests properly.

4. **Base URL Override**: The `BASE_URL` setting allows redirecting requests to alternative endpoints, which can be useful in air-gapped environments with local API-compatible servers.

5. **Error Troubleshooting**:
   - If you see "context length exceeded" errors, try analyzing smaller functions
   - If authentication fails, verify your API key is correct and has not expired

## Related Pages

- [Azure OpenAI Integration](#5.2) - For using OpenAI models hosted on Azure
- [Model Management System](#3.2) - For understanding how models are managed in Gepetto
- [Local Model Integrations](#5.3) - For using local models as alternatives to OpenAI

---

# Page: Azure OpenAI Integration

# Azure OpenAI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gepetto/config.ini](gepetto/config.ini)
- [gepetto/models/azure_openai.py](gepetto/models/azure_openai.py)

</details>



This page documents the Azure OpenAI integration in Gepetto, explaining how to configure and use Azure-hosted OpenAI models with the plugin. For information about standard OpenAI integration, see [OpenAI Integration](#5.1). For local model alternatives, see [Local Model Integrations](#5.3).

## Overview

The Azure OpenAI integration allows Gepetto to connect to Microsoft's Azure OpenAI Service, enabling users to leverage Azure-hosted language models for reverse engineering tasks. This integration is particularly useful for organizations that have compliance, data residency, or enterprise security requirements that necessitate using Azure's managed service instead of the standard OpenAI API.

```mermaid
graph TB
    subgraph "Gepetto Plugin"
        Config["Configuration System"]
        ModelManager["Model Manager"]
        AzureClass["AzureOpenAI Class"]
    end
    
    subgraph "External Services"
        AzureOpenAI["Azure OpenAI Service"]
    end
    
    Config -->|"Loads Azure settings"| AzureClass
    ModelManager -->|"Registers & manages"| AzureClass
    AzureClass -->|"API Requests"| AzureOpenAI
    AzureOpenAI -->|"Model Responses"| AzureClass
```

Sources: [gepetto/models/azure_openai.py:1-67](), [gepetto/config.ini:19-24]()

## Configuration

The Azure OpenAI integration requires configuration in Gepetto's `config.ini` file. The following settings are used:

| Setting | Description | Environment Variable | Required |
|---------|-------------|---------------------|----------|
| BASE_URL | Azure OpenAI resource URL | AZURE_OPENAI_URL | Yes |
| API_KEY | Azure OpenAI API key | AZURE_OPENAI_API_KEY | No (if using Entra ID) |

Example configuration:

```ini
[AzureOpenAI]
# Set your Azure OpenAI resource URL here
BASE_URL = https://your-resource-name.openai.azure.com/
# Set your API key here
API_KEY = your-api-key
```

The `BASE_URL` is required for the integration to function. Without it, the AzureOpenAI provider will not be available in Gepetto's model selection menu.

Sources: [gepetto/config.ini:19-24](), [gepetto/models/azure_openai.py:30-32]()

## Authentication Methods

The Azure OpenAI integration supports two authentication methods:

### API Key Authentication

If the `API_KEY` is provided in the configuration, Gepetto will use it to authenticate with the Azure OpenAI service.

### Entra ID Authentication

If no `API_KEY` is provided, Gepetto will use Azure Entra ID (formerly Azure Active Directory) authentication. This method opens an interactive browser window to authenticate the user, which is useful in enterprise environments with Single Sign-On (SSO) or when API keys are not desired for security reasons.

```mermaid
flowchart TD
    Start["Initialize AzureOpenAI"]
    CheckKey{"API Key\nPresent?"}
    ApiAuth["Use API Key\nAuthentication"]
    EntraAuth["Use Entra ID\nAuthentication"]
    Browser["Open Browser for\nInteractive Login"]
    Client["Create Azure OpenAI Client"]
    
    Start --> CheckKey
    CheckKey -->|"Yes"| ApiAuth
    CheckKey -->|"No"| EntraAuth
    EntraAuth --> Browser
    Browser -->|"User authenticates"| EntraAuth
    ApiAuth --> Client
    EntraAuth --> Client
```

Sources: [gepetto/models/azure_openai.py:34-63]()

## Supported Models

The Azure OpenAI integration supports the following models:

- gpt-35-turbo
- gpt-35-turbo-1106
- gpt-35-turbo-16k
- gpt-4-turbo
- gpt-4-turbo-2024-0409-gs

These models are defined in the `AZURE_OPENAI_MODELS` list in the code. The actual availability of these models depends on which models have been deployed to your Azure OpenAI resource.

```mermaid
classDiagram
    class LanguageModel {
        <<abstract>>
        +query_model_async()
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
    
    class AzureOpenAI {
        -model: string
        -client: openai.AzureOpenAI
        -API_VERSION: string
        +get_menu_name() string
        +supported_models() list
        +is_configured_properly() bool
    }
    
    LanguageModel <|-- GPT
    GPT <|-- AzureOpenAI
```

Sources: [gepetto/models/azure_openai.py:9-15](), [gepetto/models/azure_openai.py:18-66]()

## Implementation Details

The Azure OpenAI integration is implemented in the `AzureOpenAI` class, which extends the `GPT` base class. The key components include:

### Class Structure

- `AzureOpenAI`: The main class implementing the Azure OpenAI integration
  - Inherits from `GPT`, which provides common functionality for OpenAI-compatible models
  - Uses the OpenAI Python SDK's `AzureOpenAI` client
  - Configures the client with the appropriate authentication method based on configuration

### API Version

The integration uses a specific API version (`2024-05-01-preview`) to ensure compatibility with Azure OpenAI Service features. This is defined as a class constant:

```python
API_VERSION = "2024-05-01-preview"
```

### Request Flow

When a user interacts with a function in IDA Pro and triggers a Gepetto action:

1. The action handler prepares a prompt based on the selected function
2. The model manager selects the configured Azure OpenAI model
3. The `AzureOpenAI` instance sends the request to the Azure OpenAI service
4. The response is processed and displayed in IDA Pro

```mermaid
sequenceDiagram
    participant User as "User (IDA Pro)"
    participant Gepetto as "Gepetto Plugin"
    participant AzureOpenAI as "AzureOpenAI Class"
    participant Azure as "Azure OpenAI Service"
    
    User->>Gepetto: Select function and trigger action
    Gepetto->>AzureOpenAI: query_model_async(prompt)
    AzureOpenAI->>Azure: Send API request
    Azure->>AzureOpenAI: Stream response tokens
    AzureOpenAI->>Gepetto: Process streamed tokens
    Gepetto->>User: Display results in UI
```

Sources: [gepetto/models/azure_openai.py:18-66]()

## Proxy Support

The Azure OpenAI integration respects the global proxy configuration in Gepetto. If a proxy is specified in the `[Gepetto]` section of the configuration file, the Azure OpenAI client will route requests through this proxy.

```python
proxy = gepetto.config.get_config("Gepetto", "PROXY")
# ...
http_client=_httpx.Client(proxy=proxy) if proxy else None
```

This is useful for environments where direct internet access is restricted or when traffic needs to be routed through a corporate proxy.

Sources: [gepetto/models/azure_openai.py:36-48](), [gepetto/models/azure_openai.py:55-62](), [gepetto/config.ini:8]()

## Registration with Model Manager

The `AzureOpenAI` class is registered with the model manager system, which makes it available for selection in Gepetto's model menu. This registration happens automatically when the module is imported:

```python
gepetto.models.model_manager.register_model(AzureOpenAI)
```

Sources: [gepetto/models/azure_openai.py:66]()

## Best Practices and Troubleshooting

### Best Practices

1. **Resource URL Format**: Ensure your Azure OpenAI resource URL is in the correct format: `https://your-resource-name.openai.azure.com/`
2. **API Version**: The plugin uses a specific API version. If you encounter compatibility issues, check if your Azure OpenAI resource supports this version.
3. **Model Deployment**: Ensure that the models you want to use are actually deployed to your Azure OpenAI resource.

### Troubleshooting

1. **Authentication Issues**: 
   - For API key authentication, verify your API key is correct and has not expired
   - For Entra ID authentication, ensure you have the proper permissions to access the Azure OpenAI resource
   
2. **Model Not Available**: 
   - Verify that the model is deployed to your Azure OpenAI resource
   - Check that the deployment name matches the model name in the Gepetto model selection

3. **Connection Issues**:
   - If behind a corporate firewall, ensure the proxy settings are correctly configured
   - Verify that your network allows connections to Azure OpenAI endpoints

Sources: [gepetto/models/azure_openai.py:18-66](), [gepetto/config.ini:19-24]()

---

# Page: Local Model Integrations

# Local Model Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gepetto/config.ini](gepetto/config.ini)
- [gepetto/ida/cli.py](gepetto/ida/cli.py)
- [gepetto/models/local_lmstudio.py](gepetto/models/local_lmstudio.py)
- [gepetto/models/local_ollama.py](gepetto/models/local_ollama.py)

</details>



## Purpose and Scope

This document details how Gepetto integrates with locally-hosted language models through Ollama and LM Studio. These integrations allow users to run language models on their own hardware instead of relying on cloud-based LLM services. For information about cloud-based model integrations, see [OpenAI Integration](#5.1), [Azure OpenAI Integration](#5.2), and [Other Cloud Model Integrations](#5.4).

Sources: [gepetto/models/local_lmstudio.py](), [gepetto/models/local_ollama.py](), [gepetto/config.ini]()

## Overview of Local Model Integrations

Gepetto supports two primary methods for integrating with locally-hosted language models:

1. **Ollama** - A lightweight framework for running LLMs locally
2. **LM Studio** - A desktop application for running and testing local LLMs

Both integrations allow users to leverage their own hardware for inference, providing benefits such as:

- Improved privacy (no data transmitted to external services)
- No API usage costs
- Offline operation capability
- Flexibility to use custom or fine-tuned models

### Local Model Architecture

```mermaid
graph TD
    subgraph "Gepetto"
        Config["gepetto/config.py"]
        ModelManager["Model Manager"]
        
        subgraph "Local Model Classes"
            LMStudioClass["LMStudio Class"]
            OllamaClass["Ollama Class"]
        end
    end
    
    subgraph "Local Backends"
        LMStudioServer["LM Studio Server"]
        OllamaServer["Ollama Server"]
    end
    
    subgraph "Language Models"
        LMModels["Local LLM Files\n(Llama, Mistral, etc.)"]
    end
    
    Config --> ModelManager
    ModelManager --> LMStudioClass
    ModelManager --> OllamaClass
    
    LMStudioClass --> LMStudioServer
    OllamaClass --> OllamaServer
    
    LMStudioServer --> LMModels
    OllamaServer --> LMModels
```

Sources: [gepetto/models/local_lmstudio.py](), [gepetto/models/local_ollama.py]()

## Ollama Integration

Ollama is a framework for running LLMs locally that simplifies model management and provides an API interface similar to OpenAI's. Gepetto integrates with Ollama through the `Ollama` class.

### Configuration

To configure Ollama integration, modify the following section in `config.ini`:

```ini
[Ollama]
# Endpoint used to connect to the Ollama API. Default is http://localhost:11434
HOST =
```

If you're running Ollama on the same machine as IDA Pro, you can leave the HOST setting empty to use the default. If Ollama is running on a different machine or non-default port, specify the full URL (e.g., `http://192.168.1.100:11434`).

### Implementation Details

The Ollama integration is implemented in the `Ollama` class which directly extends the `LanguageModel` base class:

```mermaid
classDiagram
    class "LanguageModel" {
        <<abstract>>
        +query_model_async(query, cb, stream, additional_model_options)
        +get_menu_name()* string
        +supported_models()* list
        +is_configured_properly()* bool
    }
    
    class "Ollama" {
        -model: string
        -client: ollama.Client
        +get_menu_name() string
        +supported_models() list
        +is_configured_properly() bool
        +query_model(query, cb, stream, additional_model_options)
        +query_model_async(query, cb, stream, additional_model_options)
    }
    
    LanguageModel <|-- Ollama
```

When Gepetto initializes, it attempts to connect to the Ollama server to retrieve available models:

```mermaid
sequenceDiagram
    participant "Gepetto" as G
    participant "Ollama Class" as OC
    participant "Ollama Server" as OS
    
    G->>OC: Check if configured properly
    OC->>OC: supported_models()
    OC->>OS: client.list() with 2s timeout
    alt Connection successful
        OS-->>OC: Return list of available models
        OC-->>G: Return True (configured properly)
    else Connection failed
        OS-->>OC: Connection error
        OC-->>G: Return False (not configured)
    end
    
    G->>OC: Initialize model
    OC->>OS: Create client connection
    
    G->>OC: query_model_async()
    OC->>OC: Start thread for query_model()
    OC->>OS: client.chat(model, messages, stream)
    OS-->>OC: Stream response chunks
    OC-->>G: Process each chunk with callback
```

The Ollama integration specifically handles:

1. Model discovery by querying the Ollama API
2. Chat-based interactions (using the user/assistant message format)
3. Streaming responses for real-time feedback
4. JSON formatting conversion between Gepetto's OpenAI-like format and Ollama's requirements

Sources: [gepetto/models/local_ollama.py:1-80]()

## LM Studio Integration

LM Studio is a desktop application for downloading, running, and testing local LLMs. It provides an OpenAI-compatible API server that Gepetto can connect to.

### Configuration

To configure LM Studio integration, modify the following section in `config.ini`:

```ini
[LMStudio]
BASE_URL =
```

The default URL is `http://127.0.0.1:1234/v1/` if left blank. If your LM Studio server is running on a different address or port, specify the full base URL.

### Implementation Details

The LM Studio integration is implemented in the `LMStudio` class which extends the `GPT` class (which itself extends `LanguageModel`):

```mermaid
classDiagram
    class "LanguageModel" {
        <<abstract>>
        +query_model_async(query, cb, stream, additional_model_options)
        +get_menu_name()* string
        +supported_models()* list
        +is_configured_properly()* bool
    }
    
    class "GPT" {
        -model: string
        -client: openai.OpenAI
        +query_model(query, cb, stream, additional_model_options)
        +query_model_async(query, cb, stream, additional_model_options)
    }
    
    class "LMStudio" {
        +get_menu_name() string
        +supported_models() list
        +is_configured_properly() bool
        +query_model() override
    }
    
    LanguageModel <|-- GPT
    GPT <|-- LMStudio
```

When Gepetto initializes, it attempts to connect to the LM Studio server to retrieve available models:

```mermaid
sequenceDiagram
    participant "Gepetto" as G
    participant "LMStudio Class" as LS
    participant "LMStudio Server" as LSS
    
    G->>LS: Check if configured properly
    LS->>LS: supported_models()
    LS->>LSS: HTTP GET /v1/models with 2s timeout
    alt Connection successful
        LSS-->>LS: Return list of available models
        LS-->>G: Return True (configured properly)
    else Connection failed
        LSS-->>LS: Connection error
        LS-->>G: Return False (not configured)
    end
    
    G->>LS: Initialize model
    LS->>LSS: Create OpenAI client with LMStudio base_url
    
    G->>LS: query_model()
    LS->>LS: Adapt JSON format if needed
    LS->>LSS: OpenAI API call
    LSS-->>LS: Return response
    LS-->>G: Process response with callback
```

Since LM Studio provides an OpenAI-compatible API, the integration leverages the OpenAI client but configures it to connect to the local LM Studio server instead of OpenAI's servers.

Sources: [gepetto/models/local_lmstudio.py:1-79]()

## Setup and Usage Guide

### Setting Up Ollama

1. **Install Ollama**: Download and install Ollama from the [official website](https://ollama.ai/).
2. **Start the Ollama server**: Run the Ollama application to start the local server.
3. **Pull models**: Use the Ollama CLI or UI to pull models (e.g., `ollama pull llama3`).
4. **Configure Gepetto**: Make sure the `[Ollama]` section in `config.ini` has the correct HOST value.
5. **Select an Ollama model**: In Gepetto's model selection menu, choose one of the Ollama models.

### Setting Up LM Studio

1. **Install LM Studio**: Download and install LM Studio from the [official website](https://lmstudio.ai/).
2. **Download models**: Use LM Studio to download the models you want to use.
3. **Start the Local Inference Server**: In LM Studio, go to the "Local Inference Server" tab and start the server.
4. **Configure Gepetto**: Make sure the `[LMStudio]` section in `config.ini` has the correct BASE_URL value.
5. **Select an LM Studio model**: In Gepetto's model selection menu, choose one of the LM Studio models.

### Model Selection and Usage Flow

```mermaid
graph TD
    Start["Start IDA Pro\nwith Gepetto plugin"]
    Config["Load config.ini"]
    CheckLocal["Check for local model availability"]
    ModelMenu["Generate model menu"]
    UserSelect["User selects local model"]
    Connect["Connect to selected\nlocal model server"]
    UseModel["Use model for\nfunction explanation,\nvariable renaming, etc."]
    
    Start --> Config
    Config --> CheckLocal
    CheckLocal --> ModelMenu
    ModelMenu --> UserSelect
    UserSelect --> Connect
    Connect --> UseModel
```

Sources: [gepetto/config.ini:26-28](), [gepetto/config.ini:52-54](), [gepetto/models/local_lmstudio.py](), [gepetto/models/local_ollama.py]()

## Troubleshooting

### Common Issues with Local Model Integrations

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Models not appearing in menu | Local server not running | Start Ollama or LM Studio server |
| | Incorrect HOST/BASE_URL | Check configuration in `config.ini` |
| | Connection timeout | Increase timeout or check firewall settings |
| Slow responses | Model too large for hardware | Use a smaller model or upgrade hardware |
| | Limited resources | Close other resource-intensive applications |
| Error when requesting JSON format | Model doesn't support JSON output | Try a different model with JSON capability |
| | Incorrect format conversion | Check the LM Studio or Ollama documentation |

### Verifying Server Connectivity

To verify if your local model server is running and accessible:

1. **For Ollama**: Open a web browser and navigate to your configured HOST (e.g., `http://localhost:11434`). You should see a simple page indicating Ollama is running.

2. **For LM Studio**: Open a web browser and navigate to your configured BASE_URL + "models" (e.g., `http://127.0.0.1:1234/v1/models`). You should see a JSON response listing available models.

If these checks fail, make sure your local server is running and there are no firewall or network issues preventing the connection.

Sources: [gepetto/models/local_lmstudio.py:22-36](), [gepetto/models/local_ollama.py:24-32]()

## Performance Considerations

Local model performance depends on your hardware resources. Consider the following:

- **Model size**: Larger models (e.g., Llama 70B) require more RAM and VRAM
- **GPU acceleration**: Models run significantly faster with GPU support
- **Quantization**: Quantized models (4-bit, 8-bit) use less memory but may have reduced quality
- **First inference**: The first query may take longer as the model loads into memory

For optimal performance with limited hardware, consider using smaller quantized models like Llama 3 8B or Mistral 7B in 4-bit quantization.

Sources: [gepetto/models/local_lmstudio.py](), [gepetto/models/local_ollama.py]()

---

# Page: Other Cloud Model Integrations

# Other Cloud Model Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gepetto/config.ini](gepetto/config.ini)
- [gepetto/models/aliyun.py](gepetto/models/aliyun.py)
- [gepetto/models/deepseek.py](gepetto/models/deepseek.py)
- [gepetto/models/groq.py](gepetto/models/groq.py)
- [gepetto/models/novita_ai.py](gepetto/models/novita_ai.py)
- [gepetto/models/openai_compatible.py](gepetto/models/openai_compatible.py)
- [gepetto/models/openrouter.py](gepetto/models/openrouter.py)
- [gepetto/models/siliconflow.py](gepetto/models/siliconflow.py)
- [gepetto/models/together.py](gepetto/models/together.py)

</details>



## Overview

This page documents the alternative cloud-based LLM providers integrated into Gepetto beyond OpenAI and Azure OpenAI. These integrations allow you to leverage a variety of cutting-edge language models from different providers while maintaining a consistent interface within IDA Pro.

For information about OpenAI integration, see [OpenAI Integration](#5.1).
For information about Azure OpenAI integration, see [Azure OpenAI Integration](#5.2).
For information about local model integrations (Ollama and LM Studio), see [Local Model Integrations](#5.3).

Sources: [gepetto/config.ini:1-118]()

## Common Integration Architecture

All cloud model integrations in Gepetto follow a common architecture pattern. Each provider is implemented as a class that inherits from the base `GPT` class, with provider-specific customizations for initialization, authentication, and model support.

```mermaid
classDiagram
    class "LanguageModel" {
        <<abstract>>
        +query_model_async(query, cb, stream, additional_model_options)
        +get_menu_name()* string
        +supported_models()* list
        +is_configured_properly()* bool
    }
    
    class "GPT" {
        -model: string
        -client: openai.OpenAI
        +query_model(query, cb, stream, additional_model_options)
        +query_model_async(query, cb, stream, additional_model_options)
    }
    
    class "Groq" {
        +get_menu_name() string
        +supported_models() list
        +is_configured_properly() bool
    }
    
    class "OpenRouter" {
        +get_menu_name() string
        +supported_models() list
        +is_configured_properly() bool
    }
    
    class "NovitaAI" {
        +get_menu_name() string
        +supported_models() list
        +is_configured_properly() bool
    }
    
    class "DeepSeek" {
        +get_menu_name() string
        +supported_models() list
        +is_configured_properly() bool
    }
    
    class "SiliconFlow" {
        +get_menu_name() string
        +supported_models() list
        +is_configured_properly() bool
    }
    
    class "Aliyun" {
        +get_menu_name() string
        +supported_models() list
        +is_configured_properly() bool
    }
    
    class "OpenAICompatible" {
        +get_menu_name() string
        +supported_models() list
        +is_configured_properly() bool
    }
    
    class "Together" {
        +get_menu_name() string
        +supported_models() list
        +is_configured_properly() bool
    }
    
    class "Kluster" {
        +get_menu_name() string
        +supported_models() list
        +is_configured_properly() bool
    }
    
    "LanguageModel" <|-- "GPT"
    "GPT" <|-- "Groq"
    "GPT" <|-- "OpenRouter"
    "GPT" <|-- "NovitaAI"
    "GPT" <|-- "DeepSeek"
    "GPT" <|-- "SiliconFlow"
    "GPT" <|-- "Aliyun"
    "GPT" <|-- "OpenAICompatible"
    "GPT" <|-- "Together"
    "GPT" <|-- "Kluster"
```

Sources: [gepetto/models/groq.py:1-50](), [gepetto/models/openrouter.py:1-64](), [gepetto/models/novita_ai.py:1-54](), [gepetto/models/deepseek.py:1-47](), [gepetto/models/siliconflow.py:1-71](), [gepetto/models/aliyun.py:1-74](), [gepetto/models/openai_compatible.py:1-71](), [gepetto/models/together.py:1-41]()

## Configuration Pattern

Each cloud provider integration follows a consistent configuration pattern through the `config.ini` file, with the following common elements:

```mermaid
flowchart TD
    subgraph "Configuration Flow"
        config["config.ini"]
        env["Environment Variables"]
        model["ProviderModel Instance"]
        
        subgraph "Provider Section"
            api_key["API_KEY"]
            base_url["BASE_URL (optional)"]
            models["MODELS (optional)"]
        end
        
        config --> api_key
        env --> api_key
        config --> base_url
        env --> base_url
        config --> models
        
        api_key --> model
        base_url --> model
        models --> model
    end
```

Common configuration parameters:

| Parameter | Purpose | Example |
|-----------|---------|---------|
| API_KEY | Authentication key for the service | `API_KEY = sk-abcdef123456` |
| BASE_URL | Optional URL override for the API endpoint | `BASE_URL = https://custom-endpoint.com/v1` |
| MODELS | Optional list of models to expose in UI (comma-separated or JSON) | `MODELS = model1,model2,model3` |

The global `PROXY` setting in the `[Gepetto]` section applies to all cloud providers, allowing requests to be routed through a proxy server if needed.

Sources: [gepetto/config.ini:1-118]()

## Supported Cloud Providers

### Groq

Groq provides access to LLaMA models with high-performance inference. 

#### Implementation Details
- Class: `Groq` extends `GPT` 
- Models supported:
  - `llama-3.1-70b-versatile`
  - `llama-3.2-90b-text-preview`
  - `mixtral-8x7b-32768`
- Configuration section: `[Groq]`
- API client: Uses the official `groq` Python package

#### Configuration Example

```ini
[Groq]
API_KEY = gsk_abcdef123456
BASE_URL = 
```

Sources: [gepetto/models/groq.py:1-50](), [gepetto/config.ini:29-36]()

### OpenRouter

OpenRouter provides a unified API for accessing models from various AI providers, including Anthropic, Google, and others.

#### Implementation Details
- Class: `OpenRouter` extends `GPT`
- Default models:
  - `anthropic/claude-3-5-sonnet`
  - `anthropic/claude-3.7-sonnet`
  - `google/gemini-2.0-flash-thinking-exp:free`
  - `deepseek/deepseek-r1`
- Configuration section: `[OpenRouter]`
- API client: Uses `openai.OpenAI` with custom base URL
- Allows custom model list via configuration

#### Configuration Example

```ini
[OpenRouter]
API_KEY = sk_abcdef123456
BASE_URL = https://openrouter.ai/api/v1
MODELS = ["anthropic/claude-3-5-sonnet", "google/gemini-2.0-flash-thinking-exp:free"]
```

Sources: [gepetto/models/openrouter.py:1-64](), [gepetto/config.ini:64-73]()

### NovitaAI

NovitaAI provides access to various LLM models including LLaMA, Mixtral, and DeepSeek.

#### Implementation Details
- Class: `NovitaAI` extends `GPT`
- Models supported:
  - `deepseek/deepseek-r1`
  - `deepseek/deepseek_v3`
  - `meta-llama/llama-3.3-70b-instruct`
  - `meta-llama/llama-3.1-70b-instruct`
  - `meta-llama/llama-3.1-405b-instruct`
- Configuration section: `[NovitaAI]`
- API client: Uses `openai.OpenAI` with fixed base URL `https://api.novita.ai/v3/openai`

#### Configuration Example

```ini
[NovitaAI]
API_KEY = sk_abcdef123456
```

Sources: [gepetto/models/novita_ai.py:1-54](), [gepetto/config.ini:47-50]()

### DeepSeek

DeepSeek provides access to advanced language models designed for coding and general text tasks.

#### Implementation Details
- Class: `DeepSeek` extends `GPT`
- Models supported:
  - `deepseek-chat`
- Configuration section: `[DeepSeek]`
- API client: Uses `openai.OpenAI` with custom base URL (defaults to `https://api.deepseek.com/v1`)

#### Configuration Example

```ini
[DeepSeek]
API_KEY = sk_abcdef123456
BASE_URL = https://api.deepseek.com/v1
```

Sources: [gepetto/models/deepseek.py:1-47](), [gepetto/config.ini:56-62]()

### SiliconFlow

SiliconFlow provides access to various models including DeepSeek and Qwen models.

#### Implementation Details
- Class: `SiliconFlow` extends `GPT`
- Default models:
  - `deepseek-ai/DeepSeek-V3`
  - `deepseek-ai/DeepSeek-R1`
  - `Pro/deepseek-ai/DeepSeek-V3`
  - `Pro/deepseek-ai/DeepSeek-R1`
  - `Qwen/Qwen2.5-72B-Instruct-128K`
  - `Qwen/Qwen2.5-Coder-32B-Instruct`
  - `Qwen/Qwen2.5-Coder-7B-Instruct`
- Configuration section: `[SiliconFlow]`
- API client: Uses `openai.OpenAI` with custom base URL (defaults to `https://api.siliconflow.cn/v1`)
- Allows custom model list via configuration

#### Configuration Example

```ini
[SiliconFlow]
API_KEY = sk_abcdef123456
BASE_URL = https://api.siliconflow.cn/v1
MODELS = deepseek-ai/DeepSeek-V3,Qwen/Qwen2.5-Coder-32B-Instruct
```

Sources: [gepetto/models/siliconflow.py:1-71](), [gepetto/config.ini:75-83]()

### Aliyun

Aliyun provides access to Chinese AI models including Qwen and DeepSeek.

#### Implementation Details
- Class: `Aliyun` extends `GPT`
- Default models:
  - `qwen-max`
  - `qwen-plus`
  - `qwq-plus`
  - `qwq-32b`
  - `deepseek-v3`
  - `deepseek-r1`
  - `qwen-coder-plus`
  - `qwen-omni-turbo`
- Configuration section: `[Aliyun]`
- API client: Uses `openai.OpenAI` with custom base URL (defaults to `https://dashscope.aliyuncs.com/compatible-mode/v1`)
- Allows custom model list via configuration

#### Configuration Example

```ini
[Aliyun]
API_KEY = sk_abcdef123456
BASE_URL = https://dashscope.aliyuncs.com/compatible-mode/v1
MODELS = qwen-coder-plus,deepseek-r1
```

Sources: [gepetto/models/aliyun.py:1-74](), [gepetto/config.ini:85-93]()

### OpenAICompatible

This is a generic provider that allows integration with any OpenAI API-compatible service.

#### Implementation Details
- Class: `OpenAICompatible` extends `GPT`
- Default models:
  - `default`
- Configuration section: `[OpenAICompatible]`
- API client: Uses `openai.OpenAI` with custom base URL
- Allows custom provider name, base URL, and model list

#### Configuration Example

```ini
[OpenAICompatible]
NAME = My Custom Provider
API_KEY = sk_abcdef123456
BASE_URL = https://api.custom-provider.com/v1
MODELS = model1,model2,model3
```

Sources: [gepetto/models/openai_compatible.py:1-71](), [gepetto/config.ini:95-106]()

### Together

Together AI provides access to open-source models like Mistral.

#### Implementation Details
- Class: `Together` extends `GPT`
- Models supported:
  - `mistralai/Mixtral-8x22B-Instruct-v0.1`
- Configuration section: `[Together]`
- API client: Uses the official `together` Python package

#### Configuration Example

```ini
[Together]
API_KEY = sk_abcdef123456
BASE_URL = 
```

Sources: [gepetto/models/together.py:1-41](), [gepetto/config.ini:38-45]()

### Kluster

Kluster.ai provides access to various AI models through a unified API.

#### Implementation Details
- Configuration section: `[Kluster]`
- Specifics of implementation not visible in the provided code files
- Uses default base URL of `https://api.kluster.ai/v1`

#### Configuration Example

```ini
[Kluster]
API_KEY = sk_abcdef123456
BASE_URL = https://api.kluster.ai/v1
MODELS = 
```

Sources: [gepetto/config.ini:108-118]()

## Provider Registration and Usage Flow

The following diagram illustrates how cloud model providers are registered and used within the Gepetto system:

```mermaid
sequenceDiagram
    participant Config as gepetto/config.py
    participant ModelManagerSystem as Model Manager System
    participant ProviderClass as Cloud Provider Class
    participant Client as Provider API Client
    participant UI as gepetto/ida/ui.py
    
    Note over ProviderClass: Provider classes register with Model Manager
    ProviderClass->>ModelManagerSystem: register_model(ProviderClass)
    
    Note over UI: User selects model via UI
    UI->>ModelManagerSystem: get_language_model(model_name)
    ModelManagerSystem->>Config: Load configuration
    Config->>ProviderClass: Create provider instance
    ProviderClass->>ProviderClass: Check configuration
    ProviderClass->>Client: Initialize API client
    ProviderClass-->>ModelManagerSystem: Return initialized model
    ModelManagerSystem-->>UI: Return model instance
    
    Note over UI: User performs action (explain function, etc.)
    UI->>ProviderClass: query_model_async(prompt, callback, stream)
    ProviderClass->>Client: Make API request
    Client-->>ProviderClass: Return response
    ProviderClass-->>UI: Return processed result
```

Sources: [gepetto/models/groq.py:50](), [gepetto/models/openrouter.py:64](), [gepetto/models/novita_ai.py:54](), [gepetto/models/deepseek.py:47](), [gepetto/models/siliconflow.py:71](), [gepetto/models/aliyun.py:74](), [gepetto/models/openai_compatible.py:71](), [gepetto/models/together.py:41]()

## Common Implementation Pattern

All cloud providers follow a similar implementation pattern:

1. Static methods define provider metadata and configuration requirements:
   - `get_menu_name()`: Returns the display name for the UI
   - `supported_models()`: Returns a list of available models
   - `is_configured_properly()`: Checks if the API key is set

2. Initialization performs:
   - API key retrieval from config or environment variables
   - Base URL configuration (default or custom)
   - Client initialization with proxy support if configured

3. Model registration:
   - Each provider calls `gepetto.models.model_manager.register_model(ProviderClass)` to register itself

Example implementation pattern:

```python
class CloudProvider(GPT):
    @staticmethod
    def get_menu_name() -> str:
        return "Provider Name"

    @staticmethod
    def supported_models():
        return ["model1", "model2"]

    @staticmethod
    def is_configured_properly() -> bool:
        return bool(gepetto.config.get_config("Provider", "API_KEY", "PROVIDER_API_KEY"))

    def __init__(self, model):
        try:
            super().__init__(model)
        except ValueError:
            pass  # We don't need OpenAI's API key

        self.model = model
        api_key = gepetto.config.get_config("Provider", "API_KEY", "PROVIDER_API_KEY")
        if not api_key:
            raise ValueError("No API key provided")
            
        proxy = gepetto.config.get_config("Gepetto", "PROXY")
        base_url = gepetto.config.get_config("Provider", "BASE_URL", "PROVIDER_BASE_URL", "https://default-url.com")
        
        self.client = create_client(api_key, base_url, proxy)

# Register the provider
gepetto.models.model_manager.register_model(CloudProvider)
```

Sources: [gepetto/models/groq.py:13-48](), [gepetto/models/openrouter.py:19-62](), [gepetto/models/novita_ai.py:17-52](), [gepetto/models/deepseek.py:10-45]()

---

# Page: IDA Pro Integration

# IDA Pro Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gepetto/ida/handlers.py](gepetto/ida/handlers.py)
- [gepetto/ida/ui.py](gepetto/ida/ui.py)
- [gepetto/models/kluster.py](gepetto/models/kluster.py)

</details>



This document details how Gepetto integrates with IDA Pro at both the UI and API level. It explains the plugin's initialization process, how it interacts with IDA's pseudocode view, and how it processes user actions to leverage language models for reverse engineering tasks.

For information about specific features like function explanation or variable renaming, see [Features and Usage](#4). For details about the model management system, see [Model Management System](#3.2).

## Plugin Initialization

When IDA Pro loads the Gepetto plugin, a series of initialization steps occur to integrate with IDA's interface and check for requirements. The `GepettoPlugin` class in `gepetto/ida/ui.py` handles this process.

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant Plugin as "GepettoPlugin"
    participant Decompiler as "HexRays Decompiler"
    participant Config as "Gepetto Config"
    participant ModelMgr as "Model Manager"
    participant UI as "IDA UI"
    
    IDA->>Plugin: Load plugin (init method)
    Plugin->>Decompiler: Check availability (ida_hexrays.init_hexrays_plugin)
    alt Decompiler unavailable
        Plugin-->>IDA: Return PLUGIN_SKIP
    end
    Plugin->>Config: Check for configured model
    alt No model available
        Plugin-->>IDA: Return PLUGIN_SKIP
    end
    
    Plugin->>Plugin: Register explain action
    Plugin->>Plugin: Register rename action
    Plugin->>Plugin: Register code generation actions
    Plugin->>Plugin: Attach actions to menus
    Plugin->>Plugin: Generate model selection menu
    Plugin->>Plugin: Register context menu hooks
    Plugin->>Plugin: Register CLI
    
    Plugin-->>IDA: Return PLUGIN_KEEP
```

The initialization process:

1. Checks if the HexRays decompiler is available
2. Verifies at least one language model is properly configured
3. Registers actions with IDA Pro (with hotkeys)
4. Attaches actions to the Edit menu
5. Creates the model selection submenu
6. Sets up context menu hooks
7. Registers the CLI interface

Sources: [gepetto/ida/ui.py:19-107]()

## UI Components

Gepetto integrates with IDA Pro's user interface through multiple components, providing a seamless user experience.

### Menu Integration

Gepetto adds the following items to IDA Pro's Edit menu:

```mermaid
graph TD
    subgraph "IDA Pro UI"
        EditMenu["Edit Menu"]
        ContextMenu["Context Menu"]
        CLI["Command Line"]
        Hotkeys["Hotkeys"]
    end
    
    subgraph "Gepetto Menu Items"
        GepettoMenu["Gepetto"]
        ExplainFunction["Explain function (Ctrl+Alt+G)"]
        RenameVars["Rename variables (Ctrl+Alt+R)"]
        GenCCode["Generate C Code (Ctrl+Alt+C)"]
        GenPyCode["Generate Python Code (Ctrl+Alt+P)"]
        SelectModel["Select model"]
        ModelProviders["Model providers..."]
    end
    
    EditMenu --> GepettoMenu
    GepettoMenu --> ExplainFunction
    GepettoMenu --> RenameVars
    GepettoMenu --> GenCCode
    GepettoMenu --> GenPyCode
    GepettoMenu --> SelectModel
    SelectModel --> ModelProviders
    
    ContextMenu --> GepettoMenu
    
    Hotkeys --> ExplainFunction
    Hotkeys --> RenameVars
    Hotkeys --> GenCCode
    Hotkeys --> GenPyCode
    
    CLI --> CLI_Queries["Direct LLM queries"]
```

The context menu provides a convenient way to access Gepetto features directly from the pseudocode view. Each feature is bound to a hotkey for quick access.

Sources: [gepetto/ida/ui.py:38-96](), [gepetto/ida/ui.py:179-188]()

### Model Selection Menu

The model selection menu is dynamically generated based on available LLM providers and models. It displays a checkmark next to the currently active model.

Sources: [gepetto/ida/ui.py:110-162]()

## Action Handlers

Gepetto uses IDA Pro's action handler system to process user requests and interact with language models. Each handler is responsible for a specific feature.

```mermaid
sequenceDiagram
    participant User
    participant IDA as "IDA Pro"
    participant Handler as "Action Handler"
    participant Decompiler as "HexRays Decompiler"
    participant LLM as "Language Model"
    participant Callback as "Response Callback"
    
    User->>IDA: Select function in pseudocode view
    User->>IDA: Trigger action (menu/hotkey)
    IDA->>Handler: Activate handler
    Handler->>Decompiler: Get decompiled code (ida_hexrays.decompile)
    Handler->>LLM: Send query with decompiled code
    Note over Handler,LLM: Async operation
    LLM-->>Callback: Return LLM response
    Callback->>IDA: Process response (add comment/rename/save file)
    Callback->>IDA: Refresh view
```

### Explain Function Handler

The `ExplainHandler` class queries the LLM to explain what a function does and suggests a better name for it. The response is added as a function comment in IDA.

Sources: [gepetto/ida/handlers.py:63-86](), [gepetto/ida/handlers.py:15-41]()

### Rename Variables Handler

The `RenameHandler` class requests better variable names from the LLM and applies them in the decompiler view. It specifically requests JSON output from the model to facilitate parsing.

Sources: [gepetto/ida/handlers.py:131-155](), [gepetto/ida/handlers.py:91-126]()

### Code Generation Handlers

The `GenerateCCodeHandler` and `GeneratePythonCodeHandler` classes generate executable code based on the decompiled function. The generated code is saved to a file.

Sources: [gepetto/ida/handlers.py:184-263]()

### Model Switching

The `SwapModelHandler` class handles model switching. It attempts to instantiate the selected model and updates the configuration if successful.

Sources: [gepetto/ida/handlers.py:160-181]()

## IDA API Integration

Gepetto integrates with several key IDA Pro APIs to interact with decompiled code and enhance the user experience.

### Decompiler Integration

Gepetto interacts with the HexRays decompiler to:

1. Retrieve decompiled code for the selected function
2. Modify variable names
3. Add function comments
4. Refresh the decompiler view

A table of key IDA API functions used by Gepetto:

| API Function | Purpose | Used In |
|--------------|---------|---------|
| `ida_hexrays.decompile()` | Retrieve decompiled code | Action handlers |
| `ida_hexrays.get_widget_vdui()` | Get decompiler view interface | Action handlers |
| `idc.get_func_cmt()` | Get function comment | Comment callback |
| `idc.set_func_cmt()` | Set function comment | Comment callback |
| `ida_hexrays.rename_lvar()` | Rename variable | Rename callback |
| `idaapi.get_func_name()` | Get function name | Code generation callbacks |

Sources: [gepetto/ida/handlers.py:1-11]()

### User Interface Integration

Gepetto integrates with IDA's UI through:

1. Action registration and menu attachment
2. Context menu hooks
3. CLI integration
4. Decompiler view refreshing

This integration ensures that Gepetto's features are easily accessible and that results are properly displayed within IDA's interface.

```mermaid
graph TD
    subgraph "IDA Pro Components"
        IDA_API["IDA API"]
        Decompiler["HexRays Decompiler"]
        UI["IDA UI"]
    end
    
    subgraph "Gepetto Components"
        Plugin["GepettoPlugin"]
        UI_Hooks["ContextMenuHooks"]
        Handlers["Action Handlers"]
        CLI["CLI Interface"]
        LLM["Language Model"]
    end
    
    Plugin --> UI_Hooks
    Plugin --> Handlers
    Plugin --> CLI
    
    UI_Hooks --> UI
    Handlers --> IDA_API
    Handlers --> Decompiler
    CLI --> IDA_API
    
    Handlers --> LLM
    CLI --> LLM
```

The integration flow shows how Gepetto's components interact with IDA Pro's systems to enhance the reverse engineering workflow.

Sources: [gepetto/ida/ui.py:180-188](), [gepetto/ida/handlers.py:15-41](), [gepetto/ida/handlers.py:91-126]()

## Error Handling

Gepetto includes error handling to manage various failure scenarios:

1. Missing decompiler - plugin is skipped during initialization
2. No configured models - plugin is skipped during initialization 
3. Model switching failures - displays error message and keeps current model
4. LLM API errors - displayed in IDA's output window

For more detailed information about error handling, see [Error Handling and Debugging](#7.2).

Sources: [gepetto/ida/ui.py:39-46](), [gepetto/ida/handlers.py:171-175]()

## Summary

Gepetto's integration with IDA Pro provides a seamless user experience by leveraging IDA's UI components and API to enhance the reverse engineering workflow. The plugin uses the HexRays decompiler to extract function code, sends it to language models for analysis, and displays the results back in IDA's interface.

By understanding this integration, users can better utilize Gepetto's features, and developers can extend the plugin to support additional capabilities or LLM providers.

---

# Page: UI Components

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gepetto/ida/ui.py](gepetto/ida/ui.py)
- [gepetto/models/kluster.py](gepetto/models/kluster.py)

</details>



This document explains the user interface elements that the Gepetto plugin adds to IDA Pro. It covers the menu structure, context menus, hotkeys, and command-line interface provided by the plugin. For information about how these UI elements trigger actions, see [Action Handlers](#6.2).

## Overview of UI Components

Gepetto extends IDA Pro's interface with several components to provide easy access to LLM-powered reverse engineering assistance:

```mermaid
graph TD
    subgraph "Gepetto UI Components"
        MainMenu["Main Menu Items"]
        ContextMenu["Context Menu Items"]
        Hotkeys["Keyboard Shortcuts"]
        CLI["Command Line Interface"]
    end
    
    subgraph "IDA Pro Environment"
        IDAEdit["IDA Edit Menu"]
        IDAPseudocode["IDA Pseudocode View"]
        IDAInputBar["IDA Input Bar"]
        IDAKeyboard["Keyboard Input"]
    end
    
    IDAEdit --> MainMenu
    IDAPseudocode --> ContextMenu
    IDAKeyboard --> Hotkeys
    IDAInputBar --> CLI
    
    MainMenu --> |"Triggers"| Actions["Feature Actions"]
    ContextMenu --> |"Triggers"| Actions
    Hotkeys --> |"Triggers"| Actions
    CLI --> |"Direct LLM Query"| ModelQuery["LLM Query System"]
    
    class Actions,ModelQuery highlight
```

Sources: [gepetto/ida/ui.py:1-189]()

## Menu Structure

Gepetto adds a dedicated submenu to IDA Pro's Edit menu and context menu entries to the Pseudocode view:

```mermaid
graph TD
    subgraph "IDA Pro Menus"
        EditMenu["Edit Menu"]
        PseudocodeContext["Pseudocode Context Menu"]
    end
    
    EditMenu --> GepettoMenu["Gepetto Submenu"]
    PseudocodeContext --> GepettoContextItems["Gepetto Context Items"]
    
    GepettoMenu --> ExplainFunction["Explain function"]
    GepettoMenu --> RenameVars["Rename variables"]
    GepettoMenu --> GenCCode["Generate C Code"]
    GepettoMenu --> GenPyCode["Generate Python Code"]
    GepettoMenu --> ModelSelect["Select model"]
    
    ModelSelect --> ModelProviders["Model Providers Submenus"]
    ModelProviders --> Models["Available Models"]
    
    GepettoContextItems --> ContextExplain["Explain function"]
    GepettoContextItems --> ContextRename["Rename variables"]
    GepettoContextItems --> ContextGenC["Generate C Code"]
    GepettoContextItems --> ContextGenPy["Generate Python Code"]
    
    class ExplainFunction,RenameVars,GenCCode,GenPyCode highlight
```

Sources: [gepetto/ida/ui.py:47-96](), [gepetto/ida/ui.py:180-187]()

### Main Menu Items

Gepetto registers the following items in the IDA Pro Edit menu:

| Menu Item | Action | Description | Hotkey |
|-----------|--------|-------------|--------|
| Edit > Gepetto > Explain function | Explain selected function | Uses the LLM to explain what the function does | Ctrl+Alt+G |
| Edit > Gepetto > Rename variables | Rename variables | Suggests better variable names | Ctrl+Alt+R |
| Edit > Gepetto > Generate C Code | Generate C code | Creates executable C version of the function | Ctrl+Alt+C |
| Edit > Gepetto > Generate Python Code | Generate Python code | Creates Python version of the function | Ctrl+Alt+P |
| Edit > Gepetto > Select model > [Provider] > [Model] | Switch model | Changes the active LLM model | None |

Sources: [gepetto/ida/ui.py:47-96](), [gepetto/ida/ui.py:147-162]()

### Context Menu Integration

The same actions are added to the context menu when right-clicking in IDA Pro's Pseudocode view, making them easily accessible during analysis:

```mermaid
sequenceDiagram
    participant User as "User"
    participant PseudoView as "Pseudocode View"
    participant ContextMenu as "Context Menu"
    participant GepettoAction as "Gepetto Action"
    
    User->>PseudoView: Right-click in pseudocode
    PseudoView->>ContextMenu: Show context menu
    ContextMenu->>User: Display Gepetto options
    User->>ContextMenu: Select Gepetto action
    ContextMenu->>GepettoAction: Invoke action
    GepettoAction->>User: Process and display results
```

Sources: [gepetto/ida/ui.py:180-187]()

## Model Selection Menu

Gepetto dynamically generates a submenu for model selection based on available LLM providers. This menu allows users to quickly switch between different models:

```mermaid
graph TD
    subgraph "Edit > Gepetto > Select model"
        ProviderMenus["Provider Menus"]
    end
    
    ProviderMenus --> OpenAI["OpenAI"]
    ProviderMenus --> Azure["Azure OpenAI"]
    ProviderMenus --> Ollama["Ollama"]
    ProviderMenus --> Groq["Groq"]
    ProviderMenus --> Kluster["Kluster.ai"]
    ProviderMenus --> Together["Together"]
    ProviderMenus --> NovitaAI["Novita AI"]
    ProviderMenus --> LMStudio["LM Studio"]
    
    OpenAI --> OpenAIModels["gpt-3.5-turbo-0125<br>gpt-4-turbo<br>gpt-4o"]
    Azure --> AzureModels["gpt-35-turbo<br>gpt-4-turbo"]
    Ollama --> OllamaModels["Local Ollama models"]
    Groq --> GroqModels["llama-3.1-70b-versatile<br>mixtral-8x7b-32768"]
    Kluster --> KlusterModels["deepseek-ai/DeepSeek-R1<br>meta-llama/Llama-4-models"]
    
    class ProviderMenus highlight
```

Sources: [gepetto/ida/ui.py:147-162](), [gepetto/models/kluster.py:9-21](), [README.md:28-65]()

The menu is dynamically generated by the `generate_model_select_menu()` method, which:
1. Lists all available model providers
2. For each provider, lists all supported models
3. Creates a menu item for each model that triggers the `SwapModelHandler`

When a user selects a model, the active model is switched, and a check mark appears next to the currently selected model.

## Keyboard Shortcuts

Gepetto registers the following hotkeys for quick access to its main features:

| Hotkey | Action | Description |
|--------|--------|-------------|
| Ctrl+Alt+G | Explain function | Explains the currently selected function |
| Ctrl+Alt+R | Rename variables | Suggests better names for variables |
| Ctrl+Alt+C | Generate C Code | Creates executable C code from the function |
| Ctrl+Alt+P | Generate Python Code | Creates Python code from the function |

Sources: [gepetto/ida/ui.py:48-89](), [README.md:87-97]()

## Command Line Interface

Gepetto provides a command-line interface that allows users to directly interact with the LLM from within IDA Pro:

```mermaid
sequenceDiagram
    participant User as "User"
    participant IDAInput as "IDA Input Bar"
    participant CLI as "Gepetto CLI"
    participant LLM as "Language Model"
    
    User->>IDAInput: Select "Gepetto" in dropdown
    User->>IDAInput: Type question/prompt
    IDAInput->>CLI: Forward input
    CLI->>LLM: Submit query
    LLM->>CLI: Return response
    CLI->>User: Display response in output window
```

Sources: [README.md:81-85](), [gepetto/ida/ui.py:105]()

To use the CLI:
1. Select "Gepetto" in the IDA Pro input bar dropdown
2. Type your question or prompt
3. Press Enter to send the query to the LLM
4. View the response in the output window

The CLI provides a direct way to ask questions about the code being analyzed without having to leave IDA Pro.

## Implementation Details

### Plugin Initialization

The UI components are initialized in the `init()` method of the `GepettoPlugin` class. This method:

1. Checks if the decompiler is available
2. Checks if at least one model has been properly loaded
3. Registers actions for function explanation, variable renaming, and code generation
4. Attaches these actions to the Edit menu
5. Generates the model selection menu
6. Registers the context menu hooks
7. Registers the CLI interface

Sources: [gepetto/ida/ui.py:39-107]()

### Context Menu Hooks

The `ContextMenuHooks` class extends IDA Pro's `UI_Hooks` to add the Gepetto actions to the context menu of the Pseudocode view:

```mermaid
classDiagram
    class UI_Hooks {
        +finish_populating_widget_popup(form, popup)
    }
    
    class ContextMenuHooks {
        +finish_populating_widget_popup(form, popup)
    }
    
    UI_Hooks <|-- ContextMenuHooks
    
    note for ContextMenuHooks "Adds Gepetto actions to\nthe pseudocode context menu"
```

Sources: [gepetto/ida/ui.py:180-187]()

When the user right-clicks in the Pseudocode view, the `finish_populating_widget_popup` method is called, which attaches the Gepetto actions to the popup menu.

### Model Selection Implementation

The model selection menu is dynamically generated by the `generate_model_select_menu()` method, which:

1. Removes any existing model menu items
2. For each model provider and model:
   - Creates a unique action name
   - Binds the action to the `SwapModelHandler` with the model name
   - Adds a check mark next to the currently selected model

This operation runs in a separate thread to avoid hanging the UI, as building the list of available models can be time-consuming, especially when using Ollama.

Sources: [gepetto/ida/ui.py:147-162]()

---

# Page: Action Handlers

# Action Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gepetto/ida/handlers.py](gepetto/ida/handlers.py)
- [gepetto/ida/ui.py](gepetto/ida/ui.py)

</details>



## Purpose and Overview

This document describes the Action Handler system in Gepetto, which is responsible for processing user actions in IDA Pro and executing the corresponding LLM-powered operations. Action handlers are the bridge between the user interface and the underlying language model functionality, translating user requests into queries for the LLM and then processing the responses.

For information about the UI components that trigger these handlers, see [UI Components](#6.1).

## Action Handler Architecture

Action handlers in Gepetto inherit from IDA Pro's `idaapi.action_handler_t` class and follow a consistent pattern. Each handler implements the `activate` method (called when the user triggers the action) and the `update` method (which controls when the action is available).

```mermaid
classDiagram
    class "idaapi.action_handler_t" {
        +activate(ctx)*
        +update(ctx)*
    }
    
    class "ExplainHandler" {
        +activate(ctx)
        +update(ctx)
    }
    
    class "RenameHandler" {
        +activate(ctx)
        +update(ctx)
    }
    
    class "SwapModelHandler" {
        -new_model
        -plugin
        +activate(ctx)
        +update(ctx)
    }
    
    class "GenerateCCodeHandler" {
        +activate(ctx)
        +update(ctx)
        -_save_c_code(view, response)
    }
    
    class "GeneratePythonCodeHandler" {
        +activate(ctx)
        +update(ctx)
        -_save_python_code(view, response)
    }
    
    "idaapi.action_handler_t" <|-- "ExplainHandler"
    "idaapi.action_handler_t" <|-- "RenameHandler"
    "idaapi.action_handler_t" <|-- "SwapModelHandler"
    "idaapi.action_handler_t" <|-- "GenerateCCodeHandler"
    "idaapi.action_handler_t" <|-- "GeneratePythonCodeHandler"
```

Sources: [gepetto/ida/handlers.py:63-263]()

## Action Handler Lifecycle

When a user triggers an action in IDA Pro (via menu, context menu, or hotkey), the following sequence of events occurs:

```mermaid
sequenceDiagram
    participant User
    participant IDAProUI as "IDA Pro UI"
    participant Handler as "Gepetto Action Handler"
    participant LLM as "Language Model"
    participant Callback as "Callback Function"
    participant IDAProAPI as "IDA Pro API"
    
    User->>IDAProUI: Trigger action (menu/hotkey)
    IDAProUI->>Handler: call activate(ctx)
    Handler->>Handler: Extract decompiler output
    Handler->>LLM: query_model_async(prompt, callback)
    LLM-->>Handler: Begin processing (async)
    Handler-->>IDAProUI: Return control to UI
    
    LLM->>Callback: Invoke with response
    Callback->>IDAProAPI: Apply changes to IDA
    Callback->>IDAProUI: Refresh view
    IDAProUI-->>User: Show updated results
```

Sources: [gepetto/ida/handlers.py:63-263](), [gepetto/ida/ui.py:47-91]()

## Core Action Handlers

Gepetto implements several action handlers to provide different functionalities:

### ExplainHandler

The `ExplainHandler` queries the language model to explain what a decompiled function does and suggest a better name for it. The response is then added as a function comment in IDA Pro.

Key operations:
1. Gets the decompiled function at the current cursor position
2. Sends a prompt to the language model asking for an explanation
3. Sets up a callback to handle the response (using `comment_callback`)

Sources: [gepetto/ida/handlers.py:63-87]()

### RenameHandler

The `RenameHandler` requests the language model to suggest better variable names for a decompiled function. The model returns a JSON object mapping original names to suggested names, which are then applied to the function.

Key operations:
1. Gets the decompiled function at the current cursor position
2. Sends a prompt to the language model requesting better variable names
3. Sets up a callback to process the JSON response and rename variables (using `rename_callback`)

Sources: [gepetto/ida/handlers.py:131-156]()

### SwapModelHandler

The `SwapModelHandler` changes the currently active language model to a different one selected by the user. This handler is created dynamically for each available model.

Key operations:
1. Attempts to instantiate the selected model
2. Updates the configuration to use the new model
3. Regenerates the model selection menu to reflect the current choice

Sources: [gepetto/ida/handlers.py:160-182]()

### GenerateCCodeHandler

The `GenerateCCodeHandler` requests the language model to generate executable C code based on a decompiled function. The generated code is saved to a file.

Key operations:
1. Gets the decompiled function at the current cursor position
2. Sends a prompt to the language model requesting executable C code
3. Saves the generated code to a file named after the binary and function

Sources: [gepetto/ida/handlers.py:184-223]()

### GeneratePythonCodeHandler

The `GeneratePythonCodeHandler` requests the language model to generate equivalent Python code for a decompiled C function. The generated code is saved to a file.

Key operations:
1. Gets the decompiled function at the current cursor position
2. Sends a prompt to the language model requesting Python code
3. Saves the generated code to a file named after the binary and function

Sources: [gepetto/ida/handlers.py:225-263]()

## Callback Functions

Action handlers use callback functions to process responses from the language model and apply the results to IDA Pro:

### comment_callback

The `comment_callback` adds the language model's response as a comment for a function in IDA Pro. It preserves any existing non-Gepetto comments.

Key operations:
1. Formats the response with proper text wrapping
2. Gets the existing function comment
3. Removes any previous Gepetto-generated comment
4. Adds a new formatted comment with the model's response
5. Refreshes the view to display the updated comment

Sources: [gepetto/ida/handlers.py:15-41]()

### rename_callback

The `rename_callback` processes a JSON response containing variable name suggestions and applies them to the decompiled function.

Key operations:
1. Parses the JSON object containing old and new variable names
2. Gets the function address
3. Renames each variable using the IDA API
4. Updates any references to the variables in the function comment
5. Refreshes the view to show the new variable names

Sources: [gepetto/ida/handlers.py:91-126]()

### conversation_callback

The `conversation_callback` is used by the CLI interface to display the model's response in IDA's output window and maintain conversation history.

Key operations:
1. Adds the model's response to the conversation history
2. Prints the response to IDA's output window

Sources: [gepetto/ida/handlers.py:45-59]()

## User Action Flow

The following diagram shows how a user action flows through the Gepetto system:

```mermaid
flowchart TD
    subgraph "User Interface"
        A["Menu Item"]
        B["Context Menu"]
        C["Hotkey"]
    end
    
    subgraph "Action Handling"
        D["GepettoPlugin.init()"]
        E["idaapi.register_action()"]
        F["Handler.activate()"]
    end
    
    subgraph "Model Interaction"
        G["gepetto.config.model.query_model_async()"]
        H["LLM Processing"]
    end
    
    subgraph "Result Processing"
        I["Callback Function"]
        J["IDA Pro API Calls"]
        K["UI Update"]
    end
    
    A --> F
    B --> F
    C --> F
    
    D --> E
    E --> A
    E --> B
    E --> C
    
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
```

Sources: [gepetto/ida/ui.py:38-107](), [gepetto/ida/handlers.py:63-263]()

## Handler Registration and Integration

Handlers are registered with IDA Pro during plugin initialization in the `GepettoPlugin.init()` method. This involves:

1. Creating an `action_desc_t` object that describes the action
2. Registering the action with IDA Pro using `idaapi.register_action()`
3. Attaching the action to the appropriate menu path
4. Setting up hotkeys for quick access

The key parts of this process are:

```
explain_action = idaapi.action_desc_t(self.explain_action_name,
                                     _('Explain function'),
                                     ExplainHandler(),
                                     "Ctrl+Alt+G",
                                     _('Use {model} to explain the currently selected function').format(
                                         model=str(gepetto.config.model)),
                                     452)
idaapi.register_action(explain_action)
```

And to attach it to a menu:

```
idaapi.attach_action_to_menu(self.explain_menu_path, self.explain_action_name, idaapi.SETMENU_APP)
```

For context menus, the handlers are attached in the `ContextMenuHooks` class:

```
idaapi.attach_action_to_popup(form, popup, GepettoPlugin.explain_action_name, "Gepetto/")
```

Sources: [gepetto/ida/ui.py:47-107](), [gepetto/ida/ui.py:180-187]()

## Action Handler Parameter Table

The following table summarizes the parameters used by each action handler:

| Handler | Required Input | LLM Prompt | Output/Effect |
|---------|---------------|------------|---------------|
| ExplainHandler | Decompiled function | Explain function and suggest better name | Function comment |
| RenameHandler | Decompiled function | Suggest better variable names (JSON) | Renamed variables |
| SwapModelHandler | New model name | N/A | Changed active model |
| GenerateCCodeHandler | Decompiled function | Generate executable C code | Saved .c file |
| GeneratePythonCodeHandler | Decompiled function | Generate equivalent Python code | Saved .py file |

Sources: [gepetto/ida/handlers.py:63-263]()

## Summary

Action handlers in Gepetto provide the crucial link between the UI components and the language model functionality. They follow a consistent pattern of:

1. Extracting relevant information from IDA Pro (typically decompiled function code)
2. Formulating a prompt for the language model
3. Sending an asynchronous query to the model
4. Setting up a callback to process the response
5. Applying the results to the IDA Pro environment

This architecture provides a clean separation of concerns and allows for easy extension of Gepetto's functionality.

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [gepetto.py](gepetto.py)
- [gepetto/models/base.py](gepetto/models/base.py)
- [gepetto/models/kluster.py](gepetto/models/kluster.py)
- [readme/comparison.png](readme/comparison.png)
- [readme/usage.png](readme/usage.png)

</details>



This document provides technical information for developers who want to extend or customize the Gepetto plugin for IDA Pro. It focuses on explaining the internal architecture, development workflow, and how to implement new features, particularly adding support for new LLM providers. For user-oriented documentation, see [Features and Usage](#4).

## Architecture Overview

Gepetto follows a modular architecture designed to make it extensible while maintaining separation of concerns between different components.

### Component Hierarchy

```mermaid
classDiagram
    class PLUGIN_ENTRY {
        <<Entry Point>>
        +gepetto.py
        +Returns GepettoPlugin instance
    }
    
    class Config {
        +load_config()
        +get_config(section, key, default)
        +set_config(section, key, value)
    }
    
    class GepettoPlugin {
        +init()
        +run()
        +register_actions()
        +create_model_menu()
        +register_context_menu()
        +register_cli_handler()
    }
    
    class LanguageModel {
        <<abstract>>
        +query_model_async(query, cb, stream, options)
        +get_menu_name()
        +supported_models()
        +is_configured_properly()
    }
    
    class GPT {
        +query_model()
        +query_model_async()
    }
    
    class ModelManager {
        +register_model(model_class)
        +get_available_models()
        +get_model_instance(model_name)
    }
    
    class ActionHandler {
        +explain_function()
        +rename_variables()
        +generate_c_code()
        +generate_python_code()
    }
    
    PLUGIN_ENTRY --> Config : loads
    PLUGIN_ENTRY --> GepettoPlugin : creates
    GepettoPlugin --> ModelManager : uses
    GepettoPlugin --> ActionHandler : registers
    ModelManager --> LanguageModel : manages
    LanguageModel <|-- GPT : extends
    GPT <|-- "Model Implementations" : extends
    
    class "Model Implementations" {
        AzureOpenAI
        Ollama
        Groq
        Kluster
        Together
        LMStudio
        etc.
    }
```

Sources: [gepetto.py:1-10](), [gepetto/config.py](), [gepetto/models/base.py:1-28](), [gepetto/ida/ui.py]()

The plugin starts at `gepetto.py`, which serves as the entry point. It loads configuration from `config.ini`, initializes the appropriate LLM models, and creates an instance of `GepettoPlugin` that integrates with IDA Pro's interface.

## Plugin Initialization Flow

Understanding the initialization sequence helps developers comprehend how the different components are loaded and connected.

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant Entry as "PLUGIN_ENTRY()"
    participant Config as "gepetto.config"
    participant Plugin as "GepettoPlugin"
    participant ModelMgr as "ModelManager"
    
    IDA->>Entry: Load plugin
    Entry->>Config: load_config()
    Config->>Config: Parse config.ini
    Config->>Config: Setup translations
    Entry->>Plugin: Create instance
    Plugin->>Plugin: init()
    Plugin->>Plugin: Check for decompiler
    Plugin->>ModelMgr: Get available models
    ModelMgr->>ModelMgr: Load model implementations
    ModelMgr-->>Plugin: Return model list
    Plugin->>Plugin: Register actions
    Plugin->>Plugin: Create model menu
    Plugin->>Plugin: Register context menu
    Plugin->>Plugin: Register CLI handler
    Plugin-->>Entry: Return initialized plugin
    Entry-->>IDA: Return plugin
```

Sources: [gepetto.py:1-10](), [gepetto/ida/ui.py]()

## Model System Architecture

The Model System is the primary extension point for developers. It provides a common interface for integrating different LLM providers.

### Language Model Class Hierarchy

```mermaid
classDiagram
    class LanguageModel {
        <<abstract>>
        +query_model_async(query, cb, stream, options)
        +get_menu_name()*
        +supported_models()*
        +is_configured_properly()*
    }
    
    class GPT {
        -model: string
        -client: openai.OpenAI
        +query_model(query, cb, stream, options)
        +query_model_async(query, cb, stream, options)
    }
    
    LanguageModel <|-- GPT : extends
    LanguageModel <|-- LMStudio : extends
    LanguageModel <|-- Ollama : extends
    
    GPT <|-- AzureOpenAI : extends
    GPT <|-- Groq : extends
    GPT <|-- Kluster : extends
    GPT <|-- Together : extends
    GPT <|-- NovitaAI : extends
    GPT <|-- OpenRouter : extends
    GPT <|-- DeepSeek : extends
    GPT <|-- SiliconFlow : extends
    GPT <|-- OpenAICompatible : extends
    GPT <|-- Aliyun : extends
```

Sources: [gepetto/models/base.py:1-28](), [gepetto/models/kluster.py:1-67]()

The `LanguageModel` abstract class defines the interface that all model implementations must implement. The `GPT` class provides a common implementation for OpenAI-compatible APIs, which many LLM providers follow. Most new providers can simply extend the `GPT` class.

### Model Interface Requirements

All model implementations must implement these methods:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `query_model_async(query, cb, stream, additional_model_options)` | Send query to model and process response | None |
| `supported_models()` | List models supported by this provider | list[str] |
| `get_menu_name()` | Display name for this provider | str |
| `is_configured_properly()` | Check if configuration is valid | bool |

Sources: [gepetto/models/base.py:1-28]()

## Adding New Model Providers

The most common way to extend Gepetto is by adding support for new LLM providers. Follow these steps:

### Implementation Process

```mermaid
flowchart TD
    A["Create Python file in gepetto/models/"] --> B["Extend LanguageModel or GPT class"]
    B --> C["Implement required methods"]
    C --> D["Register model with ModelManager"]
    D --> E["Configure in config.ini"]
    
    subgraph "Required Methods"
    M1["query_model_async()"] 
    M2["supported_models()"]
    M3["get_menu_name()"]
    M4["is_configured_properly()"]
    end
    
    C --- M1
    C --- M2
    C --- M3
    C --- M4
```

Sources: [gepetto/models/kluster.py:1-67]()

### Implementation Example

Here's a simplified example based on the Kluster implementation:

1. Create a new Python file in the `gepetto/models` directory (e.g., `your_provider.py`)
2. Implement a class that extends `LanguageModel` or `GPT` (for OpenAI-compatible APIs)
3. Implement the required methods
4. Register the model with the model manager

The Kluster implementation shows how to implement an OpenAI-compatible provider:

```python
# Key parts of the implementation
class YourProvider(GPT):
    @staticmethod
    def get_menu_name() -> str:
        return "Your Provider Name"

    @staticmethod
    def supported_models():
        # Get models from config or return defaults
        config_models = gepetto.config.get_config("YourProvider", "MODELS")
        if config_models:
            try:
                return json.loads(config_models)
            except json.JSONDecodeError:
                return [model.strip() for model in config_models.split(",")]
        return ["default-model-1", "default-model-2"]

    @staticmethod
    def is_configured_properly() -> bool:
        return bool(gepetto.config.get_config("YourProvider", "API_KEY"))

    def __init__(self, model):
        self.model = model
        api_key = gepetto.config.get_config("YourProvider", "API_KEY")
        if not api_key:
            raise ValueError(
                _("Please edit the configuration file to insert your {api_provider} API key!")
                .format(api_provider=YourProvider.get_menu_name()))

        base_url = gepetto.config.get_config("YourProvider", "BASE_URL", 
                                           default="https://api.yourprovider.com/v1")
        proxy = gepetto.config.get_config("Gepetto", "PROXY")

        # Initialize client with appropriate configuration
        self.client = openai.OpenAI(
            api_key=api_key,
            base_url=base_url,
            http_client=_httpx.Client(proxy=proxy) if proxy else None)

# Register the model with the model manager
gepetto.models.model_manager.register_model(YourProvider)
```

Sources: [gepetto/models/kluster.py:1-67]()

### Configuration Requirements

For a new model provider, update the `config.ini` file to include the necessary settings:

```ini
[YourProvider]
API_KEY = your_api_key_here
BASE_URL = https://api.yourprovider.com/v1
MODELS = ["model1", "model2"]  # Optional, can also be comma-separated
```

Users will need to add their API keys to this section to use your provider.

### Non-OpenAI Compatible Providers

If your provider doesn't follow the OpenAI API structure, you'll need to extend `LanguageModel` directly and implement the `query_model_async` method. The Ollama and LMStudio implementations provide examples of this approach.

## Error Handling and Debugging

Proper error handling ensures a good user experience even when things go wrong. Here are the common patterns for error handling in Gepetto:

### Configuration Errors

Check if required configuration is present and raise meaningful errors:

```python
if not api_key:
    raise ValueError(
        _("Please edit the configuration file to insert your {api_provider} API key!")
        .format(api_provider=YourProvider.get_menu_name()))
```

### API Errors

Handle API exceptions and provide clear feedback:

```python
try:
    response = self.client.chat.completions.create(...)
except Exception as e:
    error_message = f"Error querying {self.get_menu_name()}: {str(e)}"
    cb(error_message, stream=False)
```

### Debugging Tips

1. **IDA Pro Output**: Use `ida_kernwin.msg()` to log messages to IDA's output window
2. **Test Configuration**: Verify configuration loading by printing values
3. **Isolate Components**: Test your model implementation separately before integrating with IDA
4. **Check JSON Parsing**: Common errors occur when parsing JSON responses from LLMs

## Development Best Practices

Follow these best practices when contributing to Gepetto:

1. **Consistency**: Follow the existing code patterns and style
2. **Error Handling**: Always handle errors gracefully with clear messages
3. **Localization**: Use the `_()` function for user-facing strings to enable translation
4. **Modularity**: Keep implementations contained to their respective concerns
5. **Documentation**: Add comments explaining complex logic

## Localization Support

Gepetto supports multiple languages through the `gettext` library.

### Marking Strings for Translation

When adding user-facing text, wrap strings in the `_()` function:

```python
error_message = _("An error occurred")
```

For strings with placeholders, use Python's `format()` method:

```python
error_message = _("Error connecting to {provider}").format(provider=provider_name)
```

Translations are stored in `.po` files in the `gepetto/locales` directory.

Sources: [README.md:107-119]()

## Contributing New Features

Beyond adding new model providers, you can contribute to Gepetto in other ways:

1. **Improve Prompts**: Enhance the prompts used for function explanation, variable renaming, etc.
2. **Add New Actions**: Create new actions that leverage LLMs for different reverse engineering tasks
3. **Enhance UI**: Improve the user interface components
4. **Optimize Performance**: Make query handling more efficient

## Conclusion

This developer guide provides the essential information needed to extend and customize Gepetto. By understanding the plugin architecture and following the provided examples, you can contribute new features and integrations to enhance Gepetto's capabilities for reverse engineering with LLMs.

---

# Page: Adding New Model Providers

# Adding New Model Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gepetto/ida/cli.py](gepetto/ida/cli.py)
- [gepetto/models/base.py](gepetto/models/base.py)
- [gepetto/models/kluster.py](gepetto/models/kluster.py)
- [gepetto/models/local_ollama.py](gepetto/models/local_ollama.py)
- [gepetto/models/openai.py](gepetto/models/openai.py)

</details>



## Purpose and Scope

This document explains how to add support for new Language Model (LLM) providers to the Gepetto plugin. It covers the architecture of the model system, implementation requirements, and step-by-step instructions for integrating new LLM services. For information about using existing model providers, see [Model Integrations](#5).

## Model System Architecture

Gepetto is designed with a modular architecture that makes it relatively straightforward to add support for new LLM providers. The system is built around a common interface that all model providers must implement.

### The Model Provider Hierarchy

```mermaid
classDiagram
    class "LanguageModel" {
        <<abstract>>
        +query_model_async(query, cb, stream, additional_model_options)* void
        +supported_models()* list
        +get_menu_name()* string
        +is_configured_properly()* bool
        +__eq__(other) bool
        +__hash__() int
    }
    
    class "GPT" {
        +model string
        +client OpenAI
        +query_model(query, cb, stream, additional_model_options) void
        +query_model_async(query, cb, stream, additional_model_options) void
    }
    
    class "DirectImplementations" {
        +Ollama
        +LMStudio
    }
    
    class "GPTDerivedImplementations" {
        +AzureOpenAI
        +Groq
        +Kluster
        +OpenRouter
        +Together
        +Other Providers...
    }
    
    LanguageModel <|-- GPT
    LanguageModel <|-- DirectImplementations
    GPT <|-- GPTDerivedImplementations
```

Sources: [gepetto/models/base.py:1-27](), [gepetto/models/openai.py:20-117](), [gepetto/models/local_ollama.py:18-80]()

### Integration Flow

```mermaid
flowchart TD
    A["Create New Model Class"] --> B["Implement Abstract Methods"]
    B --> C["Initialize Model Client"]
    C --> D["Implement Query Logic"]
    D --> E["Register Model Provider"]
    E --> F["Update Config Documentation"]
```

Sources: [gepetto/models/base.py:1-27](), [gepetto/models/openai.py:20-117](), [gepetto/models/kluster.py:23-67]()

## Implementation Requirements

### The LanguageModel Base Class

All model providers must implement the `LanguageModel` abstract base class defined in `gepetto/models/base.py`. This class defines the interface that Gepetto uses to interact with different LLM providers.

The following abstract methods must be implemented:

```mermaid
classDiagram
    class "LanguageModel" {
        <<abstract>>
        +query_model_async(query, cb, stream, additional_model_options)* void
        +supported_models()* list~str~
        +get_menu_name()* str
        +is_configured_properly()* bool
    }
```

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `query_model_async` | Sends a query to the model asynchronously and calls a callback with the response | `None` |
| `supported_models` | Returns a list of model names supported by this provider | `list[str]` |
| `get_menu_name` | Returns the display name for the model provider in the UI | `str` |
| `is_configured_properly` | Checks if the required configuration is available | `bool` |

Sources: [gepetto/models/base.py:1-27]()

## Step-by-Step Implementation Guide

### Step 1: Create a New Model Provider Class

Create a new Python file in the `gepetto/models/` directory for your provider (e.g., `gepetto/models/my_provider.py`). 

There are two approaches to implementing a new provider:

1. **Direct implementation** - Inherit directly from `LanguageModel` (recommended for providers with unique APIs)
2. **GPT-derived implementation** - Inherit from the `GPT` class (recommended for providers with OpenAI-compatible APIs)

#### Option 1: Direct Implementation Example

For providers with unique APIs, directly implement the `LanguageModel` abstract class:

```mermaid
flowchart TD
    A["LanguageModel"] -->|inherits| B["MyProvider"]
    B -->|implements| C["query_model_async()"]
    B -->|implements| D["supported_models()"]
    B -->|implements| E["get_menu_name()"]
    B -->|implements| F["is_configured_properly()"]
    B -->|implements| G["query_model()"]
```

Sources: [gepetto/models/local_ollama.py:18-80]()

#### Option 2: GPT-derived Implementation Example

For providers with OpenAI-compatible APIs, inherit from the `GPT` class:

```mermaid
flowchart TD
    A["LanguageModel"] -->|inherits| B["GPT"]
    B -->|inherits| C["MyOpenAICompatibleProvider"]
    C -->|implements| D["get_menu_name()"]
    C -->|implements| E["supported_models()"]
    C -->|implements| F["is_configured_properly()"]
    C -->|overrides constructor| G["__init__()"]
```

Sources: [gepetto/models/kluster.py:23-67]()

### Step 2: Implement Required Methods

#### The `get_menu_name` Method

This static method returns the name to display in the Gepetto UI menu:

```python
@staticmethod
def get_menu_name() -> str:
    return "My Provider Name"
```

#### The `supported_models` Method

This static method returns a list of model names supported by your provider:

```python
@staticmethod
def supported_models():
    # Option 1: Static list
    return ["model-name-1", "model-name-2"]
    
    # Option 2: Dynamic list from configuration
    config_models = gepetto.config.get_config("MyProvider", "MODELS")
    if config_models:
        return [model.strip() for model in config_models.split(",")]
    
    # Option 3: Fetch models from API
    try:
        return [m["name"] for m in my_api_client.list_models()]
    except Exception:
        return []
```

#### The `is_configured_properly` Method

This static method checks if the provider is properly configured:

```python
@staticmethod
def is_configured_properly() -> bool:
    # Check if API key exists
    return bool(gepetto.config.get_config("MyProvider", "API_KEY"))
    
    # Or check if service is available
    try:
        # Try to connect to a service
        return True
    except Exception:
        return False
```

Sources: [gepetto/models/openai.py:20-32](), [gepetto/models/local_ollama.py:20-37](), [gepetto/models/kluster.py:24-44]()

### Step 3: Implement Model Querying

#### The `__init__` Method

Initialize your model client in the constructor:

```python
def __init__(self, model):
    self.model = model
    api_key = gepetto.config.get_config("MyProvider", "API_KEY")
    if not api_key:
        raise ValueError(_("Please edit the configuration file to insert your {api_provider} API key!")
                          .format(api_provider="My Provider"))
    
    # Initialize your API client
    self.client = MyProviderClient(api_key=api_key)
```

#### The `query_model_async` Method

This method launches a separate thread to query the model:

```python
def query_model_async(self, query, cb, stream=False, additional_model_options=None):
    if additional_model_options is None:
        additional_model_options = {}
    t = threading.Thread(target=self.query_model, args=[query, cb, stream, additional_model_options])
    t.start()
```

#### The `query_model` Method

This method handles the actual API calls to the LLM provider:

```python
def query_model(self, query, cb, stream=False, additional_model_options=None):
    try:
        if type(query) is str:
            # Convert string query to message format
            messages = [{"role": "user", "content": query}]
        else:
            # Use existing message format
            messages = query
            
        # Call your provider's API
        response = self.client.generate(
            model=self.model,
            messages=messages,
            stream=stream,
            # Add any other parameters needed
        )
        
        # Handle the response
        if not stream:
            # For non-streaming responses
            ida_kernwin.execute_sync(functools.partial(cb, response=response.text), 
                                    ida_kernwin.MFF_WRITE)
        else:
            # For streaming responses
            for chunk in response:
                cb(chunk.text, finished=chunk.is_finished)
    except Exception as e:
        print(f"Error querying model: {str(e)}")
```

Sources: [gepetto/models/openai.py:34-116](), [gepetto/models/local_ollama.py:42-78]()

### Step 4: Register the Model Provider

At the end of your model provider file, register the model with the model manager:

```python
import gepetto.models.model_manager
gepetto.models.model_manager.register_model(MyProvider)
```

Sources: [gepetto/models/openai.py:117](), [gepetto/models/local_ollama.py:80](), [gepetto/models/kluster.py:67]()

## Configuration Requirements

### Add Configuration Options

Users will need to configure your model provider in the `gepetto/config.ini` file. Document the required configuration parameters:

```ini
[MyProvider]
API_KEY = your_api_key_here
BASE_URL = https://api.myprovider.com/v1
MODELS = model1, model2, model3
```

### Accessing Configuration Values

In your provider implementation, use the `gepetto.config` module to retrieve configuration values:

```python
# Get required configuration with no default
api_key = gepetto.config.get_config("MyProvider", "API_KEY")

# Get configuration with a default value
base_url = gepetto.config.get_config("MyProvider", "BASE_URL", 
                                    default="https://api.myprovider.com/v1")

# Get global proxy configuration (applies to all providers)
proxy = gepetto.config.get_config("Gepetto", "PROXY")
```

Sources: [gepetto/models/openai.py:37-42](), [gepetto/models/kluster.py:53-61]()

## Implementation Examples

### Example 1: OpenAI-Compatible Provider

For providers that have an OpenAI-compatible API (same request/response format), inheriting from `GPT` simplifies implementation:

The Kluster.ai implementation demonstrates this approach:

```mermaid
flowchart TD
    A["LanguageModel"] -->|inherits| B["GPT"]
    B -->|inherits| C["Kluster"]
    C -->|implements| D["get_menu_name()"]
    C -->|implements| E["supported_models()"]
    C -->|implements| F["is_configured_properly()"]
    C -->|overrides| G["__init__()"]
    G -->|sets| H["self.client = openai.OpenAI(...)"]
```

Sources: [gepetto/models/kluster.py:23-67]()

### Example 2: Custom API Provider

For providers with unique APIs, directly implementing `LanguageModel` gives you full control:

The Ollama implementation demonstrates this approach:

```mermaid
flowchart TD
    A["LanguageModel"] -->|inherits| B["Ollama"]
    B -->|implements| C["get_menu_name()"]
    B -->|implements| D["supported_models()"]
    B -->|implements| E["is_configured_properly()"]
    B -->|implements| F["__init__()"]
    B -->|implements| G["query_model_async()"]
    B -->|implements| H["query_model()"]
    F -->|creates| I["ollama.Client"]
    H -->|uses| J["client.chat()"]
```

Sources: [gepetto/models/local_ollama.py:18-80]()

## Testing Your Implementation

After implementing your model provider:

1. Add your provider's configuration to `gepetto/config.ini`
2. Restart IDA Pro with the Gepetto plugin
3. Your provider should appear in the "Edit > Gepetto" menu
4. Verify that your models are displayed correctly
5. Test basic functionality using the CLI interface

```mermaid
flowchart TD
    A["Add Configuration"] --> B["Restart IDA Pro"]
    B --> C["Check Edit > Gepetto Menu"]
    C --> D["Test CLI Interface"]
    D --> E["Test Function Analysis"]
```

Sources: [gepetto/ida/cli.py:16-46](), [README.md:78-86]()

## Troubleshooting

Common issues when implementing new model providers:

1. **Provider Not Appearing in Menu**: Check your `is_configured_properly()` method - it must return `True` for the provider to appear.

2. **Models Not Displayed**: Verify your `supported_models()` method is returning a non-empty list.

3. **Authentication Errors**: Confirm API keys and other credentials are correctly loaded from the configuration.

4. **Streaming Issues**: Ensure your streaming implementation correctly calls the callback function with each chunk and the `finished` flag.

5. **Response Format**: Make sure your provider returns responses in the format expected by Gepetto's callback functions.

For detailed error handling examples, refer to the [Error Handling and Debugging](#7.2) section.

---

# Page: Error Handling and Debugging

# Error Handling and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gepetto/config.py](gepetto/config.py)
- [gepetto/ida/handlers.py](gepetto/ida/handlers.py)
- [gepetto/models/openai.py](gepetto/models/openai.py)

</details>



This document details the error handling architecture and debugging mechanisms within the Gepetto plugin. It covers how errors are caught and processed when interacting with language models, configuration issues, and provides guidance on troubleshooting common problems that may arise during development or usage of the plugin.

## Error Handling Architecture

Gepetto implements a multi-layered approach to error handling, focusing on three main areas:

1. Language model interaction errors
2. Configuration errors
3. IDA Pro integration errors

### Language Model Error Handling

The core error handling for language model interactions occurs in the model classes, with the most comprehensive implementation visible in the GPT base class.

```mermaid
flowchart TD
    A["User Action"] --> B["Model Query"]
    B --> C{"Query Successful?"}
    C -->|Yes| D["Process Response"]
    C -->|No| E["Error Handling"]
    
    E --> F["Context Length Error"]
    E --> G["API Error"]
    E --> H["General Exception"]
    
    F --> I["Display User-Friendly Message"]
    G --> I
    H --> I
    
    I --> J["Continue Plugin Operation"]
```

The main error handling pattern is implemented in the `query_model` method of the GPT class. This method handles three types of exceptions:

1. **Bad Request Errors**: Typically caused by exceeding context length limits.
2. **OpenAI-Specific Errors**: Authentication issues, rate limits, etc.
3. **General Exceptions**: Network errors, JSON parsing errors, etc.

Sources: [gepetto/models/openai.py:92-102]()

### Configuration Error Handling

Configuration errors are handled primarily in the `config.py` file, which manages loading and accessing configuration parameters.

```mermaid
flowchart TD
    A["load_config()"] --> B["Read config.ini"]
    B --> C["Set up translations"]
    C --> D["Load requested model"]
    
    D --> E{"Model loaded successfully?"}
    E -->|Yes| F["Return model"]
    E -->|No| G["Attempt fallback model"]
    
    G --> H{"Fallback available?"}
    H -->|Yes| I["Load fallback model"]
    H -->|No| J["Print error message"]
    
    I --> F
    J --> K["Return None"]
```

The configuration system provides several layers of fallback:

1. First tries to use the model specified in the config file
2. If that fails, attempts to load any available model
3. If no models are available, provides a clear error message

Sources: [gepetto/config.py:11-43](), [gepetto/config.py:45-66]()

## Common Error Types and Handling

### Model API Errors

The most frequent errors occur during model API interactions:

| Error Type | Cause | Handling Strategy |
|------------|-------|-------------------|
| BadRequestError | Exceeding context length | Check for specific error message and inform user that function is too large |
| OpenAIError | Authentication, rate limits, service issues | Display specific error message with model name and error details |
| General Exception | Network issues, parsing errors | Show generic error message with details |

Gepetto handles these errors by catching exceptions and providing user-friendly error messages, while ensuring the plugin continues to function.

Example of error handling for context length issues:

```python
try:
    # API call code
except openai.BadRequestError as e:
    # Context length exceeded. Determine the max number of tokens we can ask for and retry.
    m = re.search(r'maximum context length is \d+ tokens, however you requested \d+ tokens', str(e))
    if m:
        print(_("Unfortunately, this function is too big to be analyzed with the model's current API limits."))
    else:
        print(_("General exception encountered while running the query: {error}").format(error=str(e)))
```

Sources: [gepetto/models/openai.py:92-98]()

### Configuration Errors

Configuration errors are typically related to missing API keys, incorrect model selection, or improper configuration format:

```mermaid
flowchart TD
    A["get_config() called"] --> B{"Section exists?"}
    B -->|Yes| C{"Option exists?"}
    B -->|No| D["Log warning"]
    
    C -->|Yes| E["Return config value"]
    C -->|No| F{"Environment var specified?"}
    
    F -->|Yes| G{"Env var exists?"}
    F -->|No| D
    
    G -->|Yes| H["Return env var value"]
    G -->|No| D
    
    D --> I["Return default value"]
```

The `get_config` function implements a cascade of fallbacks:
1. First checks the configuration file
2. Then checks environment variables
3. Finally returns a default value
4. Logs a warning if neither the config file nor environment variables contain the requested option

Sources: [gepetto/config.py:45-66]()

## Debugging Strategies

### Console Output

Gepetto provides comprehensive console output to facilitate debugging:

1. **Request Status Messages**: Indicate when requests are sent to the model
   ```
   Request to gpt-4-turbo sent...
   ```

2. **Completion Messages**: Show when operations complete and provide timing information
   ```
   gpt-4-turbo query finished in 3.45 seconds!
   ```

3. **Error Messages**: Detailed information about what went wrong
   ```
   Warning: Gepetto's configuration doesn't contain option API_KEY in section OpenAI!
   ```

4. **Operation Results**: Information about the outcome of operations
   ```
   gpt-4-turbo generated code saved to project_function1.py
   ```

Sources: [gepetto/ida/handlers.py:41](), [gepetto/ida/handlers.py:81](), [gepetto/ida/handlers.py:219](), [gepetto/ida/handlers.py:259]()

### Tracing Request and Response Flow

To debug issues with model interactions, you can trace the request and response flow:

```mermaid
sequenceDiagram
    participant U as "User"
    participant H as "Action Handler"
    participant M as "Model"
    participant C as "Callback"
    
    U->>H: Activate action
    H->>M: query_model_async()
    Note over H,M: Prints "Request to model sent..."
    
    M->>M: query_model() in separate thread
    
    alt Successful Response
        M->>C: Call callback with response
        C->>U: Display results
        Note over C,U: Prints completion message
    else Error Occurs
        M->>U: Print error message
        Note over M,U: Provides details about the error
    end
```

This flow allows you to identify where issues occur:
1. If no "Request sent" message appears, the action handler isn't being triggered
2. If the request is sent but no response or error appears, there may be an issue with the model connection
3. If an error message appears, it will give specific details about what went wrong

Sources: [gepetto/models/openai.py:56-102](), [gepetto/models/openai.py:106-115]()

## Troubleshooting Common Issues

### API Key Issues

The most common configuration issue is missing or invalid API keys:

1. **Symptoms**: 
   - Error messages about authentication
   - Model not appearing in the selection menu

2. **Resolution**:
   - Check that your API key is correctly set in `config.ini`
   - Alternatively, set the appropriate environment variable (e.g., `OPENAI_API_KEY`)
   - Verify the API key is valid by testing it directly with the provider

Sources: [gepetto/models/openai.py:36-40]()

### Context Length Limitations

When analyzing large functions, you may hit model context length limits:

1. **Symptoms**:
   - Error message: "Unfortunately, this function is too big to be analyzed with the model's current API limits"

2. **Resolution**:
   - Switch to a model with larger context window (e.g., GPT-4 Turbo instead of GPT-3.5)
   - Break down the analysis by focusing on smaller parts of the function
   - Use a local model with a larger context window

Sources: [gepetto/models/openai.py:92-98]()

### Model Selection Issues

If you can't select or switch to a particular model:

1. **Symptoms**:
   - Model doesn't appear in the selection menu
   - Error when trying to switch models

2. **Resolution**:
   - Check if the model provider is properly configured in `config.ini`
   - Verify that the model's `is_configured_properly()` method returns `True`
   - Look for error messages when the plugin loads

Sources: [gepetto/ida/handlers.py:160-182](), [gepetto/models/openai.py:29-32]()

## Extending Error Handling

When adding new model providers or features to Gepetto, you should follow these error handling practices:

1. **Catch specific exceptions first**: Handle known error cases with specific messages
2. **Use the translation function**: Wrap user-facing messages with `_()` for localization
3. **Provide context in error messages**: Include the model name and specific error details
4. **Ensure plugin stability**: Catch all exceptions to prevent plugin crashes

Example template for adding error handling to a new model provider:

```python
def query_model(self, query, cb, stream=False, additional_model_options=None):
    try:
        # Model-specific API calls
        # ...
    except SpecificModelError as e:
        # Handle specific known errors
        print(_("{model} encountered a specific error: {error}").format(
            model=self.model, error=str(e)))
    except Exception as e:
        # Catch-all for unexpected errors
        print(_("General exception encountered while running the query: {error}").format(
            error=str(e)))
```

Sources: [gepetto/models/openai.py:56-102]()

## Debugging Development Changes

When developing new features for Gepetto, use these debugging techniques:

1. **Print statements**: Add temporary print statements to trace execution flow
2. **Timing information**: Use `time.time()` to measure performance bottlenecks
3. **IDA Pro's output window**: Use print statements to log information to IDA's console
4. **Inspect state**: Print variable values at key points to understand data flow
5. **Graceful error handling**: Catch exceptions and print informative messages

Sources: [gepetto/ida/handlers.py:15-41]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gepetto/config.py](gepetto/config.py)
- [gepetto/locales/gepetto.pot](gepetto/locales/gepetto.pot)
- [gepetto/locales/zh_CN/LC_MESSAGES/gepetto.po](gepetto/locales/zh_CN/LC_MESSAGES/gepetto.po)
- [gepetto/models/kluster.py](gepetto/models/kluster.py)

</details>



This page documents the internationalization (i18n) system implemented in Gepetto, explaining how the plugin supports multiple languages, the translation mechanism, available languages, and how to add new translations.

## Overview

Gepetto uses Python's `gettext` module to provide localization support. The system allows users to switch between different languages for the plugin's user interface by changing a configuration setting. Translatable strings in the codebase are marked with a special function, and translation files provide the corresponding text in different languages.

Sources: [gepetto/config.py:21-27](), [README.md:105-119]()

## System Architecture

The internationalization system consists of several components working together:

```mermaid
graph TD
    subgraph "Configuration"
        configINI["config.ini"]
        configPY["config.py"]
    end
    
    subgraph "Localization Files"
        POT["gepetto.pot<br/>(Template File)"]
        PO_EN["en_US/LC_MESSAGES/gepetto.po"]
        PO_ZH["zh_CN/LC_MESSAGES/gepetto.po"]
        PO_OTHER["other locales..."]
    end
    
    subgraph "Runtime Components"
        GETTEXT["gettext Module"]
        TRANSLATE["Translation Function (_)"]
        UI["Translated UI Elements"]
    end
    
    configINI -->|"LANGUAGE setting"| configPY
    configPY -->|"Initializes with locale"| GETTEXT
    POT -.->|"Base for translations"| PO_EN
    POT -.->|"Base for translations"| PO_ZH
    POT -.->|"Base for translations"| PO_OTHER
    GETTEXT -->|"Loads appropriate .po file"| TRANSLATE
    PO_EN -->|"Provides translations"| GETTEXT
    PO_ZH -->|"Provides translations"| GETTEXT
    PO_OTHER -->|"Provides translations"| GETTEXT
    TRANSLATE -->|"Translates strings"| UI
```

Sources: [gepetto/config.py:11-42](), [gepetto/locales/gepetto.pot:1-128]()

## Translation Process Flow

The following diagram illustrates how strings are translated at runtime:

```mermaid
sequenceDiagram
    participant Config as "config.py"
    participant Gettext as "gettext Module"
    participant POFile as ".po File for Selected Locale"
    participant App as "Application Code"
    participant UI as "User Interface"
    
    Config->>Gettext: "Initialize with language from config.ini"
    Gettext->>POFile: "Load translations"
    POFile-->>Gettext: "Return translation mapping"
    Gettext-->>Config: "Install _() function in namespace"
    App->>Gettext: "_('Some string to translate')"
    Gettext->>POFile: "Look up translation"
    POFile-->>Gettext: "Return translated string"
    Gettext-->>App: "Translated string"
    App->>UI: "Display translated text"
```

Sources: [gepetto/config.py:21-27]()

## Configuration

To change Gepetto's language, users need to edit the `config.ini` file and specify the desired locale in the `LANGUAGE` setting under the `[Gepetto]` section:

```ini
[Gepetto]
LANGUAGE = "fr_FR"
```

The locale specified must match one of the folder names in the `gepetto/locales` directory.

Sources: [README.md:105-113]()

## Available Languages

The following languages are currently supported by Gepetto:

| Locale | Language |
|--------|----------|
| en_US  | English (default) |
| zh_CN  | Chinese (Simplified) |
| fr_FR  | French |
| es_ES  | Spanish |
| tr_TR  | Turkish |

The default language is English, which is used as a fallback if the specified language is not available or if a particular string doesn't have a translation in the selected language.

Sources: [gepetto/config.py:21-27](), [README.md:128]()

## Translation Files Structure

Gepetto's translation files follow the standard `gettext` convention:

```mermaid
graph TD
    subgraph "locales/"
        POT["gepetto.pot<br/>(Translation Template)"]
        
        subgraph "en_US/"
            subgraph "LC_MESSAGES/"
                EN_PO["gepetto.po<br/>(English)"]
            end
        end
        
        subgraph "zh_CN/"
            subgraph "LC_MESSAGES1[LC_MESSAGES]"
                ZH_PO["gepetto.po<br/>(Simplified Chinese)"]
            end
        end
        
        subgraph "other_locale/"
            subgraph "LC_MESSAGES2[LC_MESSAGES]"
                OTHER_PO["gepetto.po<br/>(Other Language)"]
            end
        end
    end
    
    POT -.->|"Base for translation"| EN_PO
    POT -.->|"Base for translation"| ZH_PO
    POT -.->|"Base for translation"| OTHER_PO
```

- **gepetto.pot**: The template file containing all original strings that need translation
- **{locale}/LC_MESSAGES/gepetto.po**: Translation files for specific languages, containing the original strings and their translations

Sources: [gepetto/locales/gepetto.pot:1-128](), [gepetto/locales/zh_CN/LC_MESSAGES/gepetto.po:1-152]()

## Implementation Details

### Translation Setup

During Gepetto's initialization, the `load_config()` function in `config.py` sets up the translation system:

1. The language setting is read from the configuration file
2. The `gettext.translation()` function is called with the language code
3. The translation object is installed in the gepetto namespace, making the `_()` function available
4. Throughout the code, strings that need translation are wrapped in the `_()` function

Sources: [gepetto/config.py:21-27]()

### Translation Function Usage

The `_()` function (translated function) is used throughout the codebase to mark strings for translation:

```python
print(_("Attempting to load the first available model..."))
```

When this code runs, the string inside `_()` is replaced with its translation in the selected language.

Sources: [gepetto/config.py:36](), [gepetto/models/kluster.py:55-57]()

## Contributing New Translations

To add a new language to Gepetto:

1. Create a new folder under `gepetto/locales/` with the appropriate locale name (e.g., `de_DE` for German)
2. Create an `LC_MESSAGES` subfolder
3. Copy the template file `gepetto.pot` and rename it to `gepetto.po`
4. Translate all the strings in the new `.po` file (edit the lines that start with `msgstr`)
5. Submit a pull request with the new translation file

The `.po` file follows this format for each translatable string:

```
msgid "Original string"
msgstr "Translated string"
```

Sources: [README.md:114-119]()

## Best Practices for Developers

When developing new features for Gepetto:

1. Always use the `_()` function for user-facing strings
2. Keep strings in the code in English (as the source language)
3. Avoid string concatenation as it complicates translation
4. Use string formatting with parameters instead
5. Update the `gepetto.pot` template when adding new strings
6. Test translations with different languages before submitting changes

Sources: [gepetto/config.py:62-65](), [gepetto/models/kluster.py:55-57]()