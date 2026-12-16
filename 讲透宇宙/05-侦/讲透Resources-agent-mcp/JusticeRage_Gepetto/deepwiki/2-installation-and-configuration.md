<!-- source: DeepWiki mcp.deepwiki.com · repo JusticeRage/Gepetto · page 2 Installation and Configuration · fetched 2026-11-16 -->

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

