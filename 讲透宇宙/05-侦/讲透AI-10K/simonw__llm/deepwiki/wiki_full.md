# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/changelog.md](docs/changelog.md)
- [docs/fragments.md](docs/fragments.md)
- [docs/index.md](docs/index.md)
- [docs/setup.md](docs/setup.md)
- [pyproject.toml](pyproject.toml)

</details>



This document provides a high-level introduction to the LLM system, explaining its core purpose, capabilities, and architecture. LLM is a unified command-line interface (CLI) tool and Python library for interacting with Large Language Models (LLMs) from providers like OpenAI, Anthropic, Google, and many others, as well as locally hosted models.

For installation, configuration, and API key management, see [Installation and Setup](#1.1). For architectural details regarding core abstractions and persistence layers, see [System Architecture](#1.2).

Sources: [README.md:33-44](), [pyproject.toml:1-5]()

## What is LLM?

LLM serves as an extensible, provider-agnostic interface designed for developers and power users. Its primary capabilities include:

- **CLI Access**: Run single prompts, pipe data, or start multi-turn chats directly from the terminal via `llm` [README.md:37-44]().
- **Python Library**: Programmatically invoke models, manage conversations, and execute tools using the `llm` Python module [pyproject.toml:4]().
- **Plugin Ecosystem**: Extend functionality via third-party plugins that register new models, tools, template loaders, and fragment loaders [docs/setup.md:85-92]().
- **Persistent Logging**: Automatically record all interactions, structured tool calls, and fragments to a local SQLite database (`logs.db`) [README.md:40]().
- **Advanced Features**: Native support for structured outputs via schemas, multi-modal attachments (images, audio, PDF), tool execution, and vector embeddings [README.md:41-43]().

Sources: [README.md:33-44](), [pyproject.toml:1-5]()

## Installation and Setup

LLM can be installed via standard Python packaging tools or Homebrew. The default model for unconfigured users is `gpt-6-luna`, OpenAI's cost-effective frontier model [docs/changelog.md:3-6].

For detailed instructions on installing via `pip`, `pipx`, `uv`, or Homebrew, configuring API keys in `keys.json`, setting default models, and managing the user data directory (`~/.llm/`), see [Installation and Setup](#1.1).

Sources: [README.md:46-70](), [docs/setup.md:1-208](), [docs/changelog.md:3-6]()

## System Architecture

The LLM architecture bridges natural language interactions with underlying code entities and persistence stores. The system integrates a Click-based CLI entry point (`llm.cli:cli`), a Python API module, core abstractions defined in `llm/models.py`, and a pluggy-based plugin registry.

For a comprehensive breakdown of how the CLI, core modules, plugin manager, and SQLite storage layers interact, see [System Architecture](#1.2).

```mermaid
graph TB
    User["User"]
    CLI["llm.cli:cli<br/>CLI Entry Point"]
    PythonAPI["llm module<br/>Python API"]
    
    ModelsModule["llm.models<br/>Model, Prompt, Response,<br/>Conversation, Tool"]
    
    PluginManager["pluggy<br/>Plugin Manager"]
    
    OpenAIPlugin["llm.openai_models<br/>Chat, AsyncChat<br/>Classes"]
    ThirdPartyPlugins["Third-party plugins<br/>llm-anthropic, llm-gemini,<br/>llm-ollama, etc."]
    
    LogsDB[("logs.db<br/>conversations, responses,<br/>fragments, tool_calls")]
    EmbeddingsDB[("embeddings.db<br/>collections, embeddings")]
    
    ConfigFiles["Configuration<br/>keys.json, aliases.json,<br/>model_options.json,<br/>templates/*.yaml"]
    
    User --> CLI
    User --> PythonAPI
    
    CLI --> ModelsModule
    PythonAPI --> ModelsModule
    
    ModelsModule --> PluginManager
    
    PluginManager --> OpenAIPlugin
    PluginManager --> ThirdPartyPlugins
    
    CLI --> LogsDB
    CLI --> EmbeddingsDB
    CLI --> ConfigFiles
    
    ModelsModule --> LogsDB
```

**System Architecture: Code Entity View**

Sources: [pyproject.toml:79-81](), [llm/models.py]()

## Core Execution Flow

When a prompt is executed, requests travel through argument parsing, model resolution, execution, and persistence layers:

```mermaid
sequenceDiagram
    participant User
    participant CLI["llm.cli:prompt_cmd()"]
    participant Models["llm.models"]
    participant Plugin["Model.execute()"]
    participant DB["logs.db"]
    
    User->>CLI: llm -m model_id "prompt" -o temp 0.7
    CLI->>CLI: Parse arguments<br/>Load aliases, keys,<br/>default options
    CLI->>Models: Create Prompt object
    CLI->>Plugin: get_model(model_id)
    CLI->>Plugin: model.prompt(prompt_obj)
    Plugin->>Plugin: execute(prompt, stream=True)
    
    loop Streaming
        Plugin-->>CLI: Yield token chunks
        CLI-->>User: Display tokens
    end
    
    Plugin-->>Models: Create Response object
    Models->>DB: response.log_to_db()
    DB-->>Models: Log ID
    Models-->>CLI: Return Response
    CLI-->>User: Final output
```

**Basic Prompt Execution Flow**

Sources: [llm/cli.py](), [llm/models.py]()

## Extension Points

LLM's extensibility is driven by several key extension mechanisms:
- **Plugin Hooks**: Implementations of `@hookimpl` functions managed by `pluggy` to register models, embedding models, tools, commands, and loaders [llm/hookspecs.py](), [llm/plugins.py]().
- **Model Subclasses**: Extending `Model`, `AsyncModel`, `KeyModel`, or `AsyncKeyModel` in [llm/models.py]() to support custom providers.
- **Configuration-Only Models**: Adding custom OpenAI-compatible endpoints via `extra-openai-models.yaml` [docs/index.md]().

Sources: [llm/hookspecs.py](), [llm/plugins.py](), [llm/models.py]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/setup.md](docs/setup.md)

</details>



This page guides users through installing the LLM CLI tool and Python library, configuring API keys, managing default settings, and understanding the user data directory structure and its underlying file layout. For running prompts and executing basic commands post-installation, see [Basic Usage and Commands](#2.1). For plugin installation and management, see [Plugin System](#4).

## Installation Methods

LLM can be installed via several package managers, each placing the package into a specific execution environment:

| Installation Method | Command | Environment Location | Use Case |
|-------------------|---------|---------------------|----------|
| **pip** | `pip install llm` | Current Python environment | Standard Python projects [docs/setup.md:5-7]() |
| **pipx** | `pipx install llm` | Isolated environment per tool | CLI tool isolation [docs/setup.md:9-12]() |
| **uv** | `uv tool install llm` | Managed tool environment | Modern Python tooling [docs/setup.md:13-16]() |
| **Homebrew** | `brew install llm` | Homebrew's Python | macOS system-wide installation [docs/setup.md:17-20]() |
| **uvx** (ephemeral) | `uvx llm "prompt"` | Temporary environment | One-off usage without installation [docs/setup.md:46-54]() |

### Installation Flow and Code Entity Mapping

```mermaid
graph TB
    User["User CLI Input"]
    
    subgraph "Installation Commands"
        Pip["pip install llm"]
        Pipx["pipx install llm"]
        Uv["uv tool install llm"]
        Brew["brew install llm"]
        Uvx["uvx llm (ephemeral)"]
    end
    
    subgraph "Execution Environments & Entrypoints"
        PipEnv["Active Virtual Environment"]
        PipxEnv["pipx venv: ~/.local/pipx/venvs/llm"]
        UvEnv["uv tools venv: ~/.local/share/uv/tools/llm"]
        BrewEnv["Homebrew Python Environment"]
        UvxTemp["Transient venv created via uvx"]
    end
    
    subgraph "Binary & Package Distribution"
        PipBin["executable: venv/bin/llm"]
        PipxBin["symlink: ~/.local/bin/llm"]
        UvBin["symlink: ~/.local/bin/llm"]
        BrewBin["symlink: /opt/homebrew/bin/llm"]
        UvxRun["execution via llm package"]
    end
    
    User --> Pip
    User --> Pipx
    User --> Uv
    User --> Brew
    User --> Uvx
    
    Pip --> PipEnv
    Pipx --> PipxEnv
    Uv --> UvEnv
    Brew --> BrewEnv
    Uvx --> UvxTemp
    
    PipEnv --> PipBin
    PipxEnv --> PipxBin
    UvEnv --> UvBin
    BrewEnv --> BrewBin
    UvxTemp --> UvxRun
```

Sources: [docs/setup.md:3-43](), [docs/index.md:25-41]()

### Upgrade Commands

To update LLM to the latest release depending on your installation mechanism:

```bash
# pip
pip install -U llm

# pipx
pipx upgrade llm

# uv
uv tool upgrade llm

# Homebrew
brew upgrade llm
# Or if not yet available on Homebrew:
llm install -U llm
```

Sources: [docs/setup.md:22-43]()

### Python Version Requirements & Homebrew Compatibility

LLM requires Python 3.10 or higher. The Homebrew packaging uses Python 3.12, which can occasionally cause dependency conflicts with packages relying on PyTorch (such as `llm-sentence-transformers`) due to pre-compiled wheel timelines [docs/setup.md:68-73](). To resolve this:

```bash
llm install llm-python
llm python -m pip install --pre torch torchvision \
  --index-url https://download.pytorch.org/whl/nightly/cpu
llm install llm-sentence-transformers
```

Sources: [docs/setup.md:67-83]()

## User Data Directory Structure

LLM stores state, configuration files, prompt templates, logs, and embedded databases in a dedicated local directory [docs/setup.md:183-190]().

### Directory Location Resolution

```mermaid
graph LR
    Start["Initialize llm.user_dir()"] --> EnvCheck{"LLM_USER_PATH set?"}
    EnvCheck -->|"Yes"| CustomPath["Return custom path from $LLM_USER_PATH"]
    EnvCheck -->|"No"| OSCheck{"Check Platform"}
    OSCheck -->|"macOS"| MacPath["Return ~/Library/Application Support/io.datasette.llm/"]
    OSCheck -->|"Linux/Other"| LinuxPath["Return ~/.config/io.datasette.llm/"]
```

Sources: [docs/setup.md:185-195]()

### Directory Contents and File Layout

```mermaid
graph TB
    UserDir["io.datasette.llm/ (user_dir)"]
    
    LogsDB["logs.db"]
    EmbedDB["embeddings.db"]
    KeysJSON["keys.json"]
    AliasesJSON["aliases.json"]
    ModelOptsJSON["model_options.json"]
    LogsOffMarker["logs-off"]
    TemplatesDir["templates/"]
    
    UserDir --> LogsDB
    UserDir --> EmbedDB
    UserDir --> KeysJSON
    UserDir --> AliasesJSON
    UserDir --> ModelOptsJSON
    UserDir --> LogsOffMarker
    UserDir --> TemplatesDir
    
    LogsDB --> LogsDesc["SQLite database for conversations, responses, fragments, schemas, tools"]
    EmbedDB --> EmbedDesc["SQLite database for embedding collections and vectors"]
    KeysJSON --> KeysDesc["JSON file with chmod 600 storing API keys by provider"]
    AliasesJSON --> AliasDesc["JSON file mapping short model names to full model IDs"]
    ModelOptsJSON --> OptsDesc["JSON file storing default model options"]
    LogsOffMarker --> LogsOffDesc["Marker file: presence disables SQLite logging"]
    TemplatesDir --> TmplDesc["Directory containing custom YAML template files"]
```

| File or Directory | Purpose and Schema | Format | Access Permissions |
|-------------------|--------------------|--------|---------------------|
| `logs.db` | Stores conversation history, prompts, responses, tool calls, and attachments | SQLite Database | Default read/write [docs/setup.md:185-198]() |
| `embeddings.db` | Stores vector embedding collections | SQLite Database | Default read/write [docs/setup.md:185-189]() |
| `keys.json` | Stores user API keys mapped by provider name or alias | JSON Object | `chmod 600` [docs/setup.md:125-132](), [tests/test_keys.py:34-35]() |
| `aliases.json` | Stores custom short aliases for models | JSON Object | Default read/write [docs/setup.md:185-189]() |
| `model_options.json` | Stores user-configured default parameter overrides per model | JSON Object | Default read/write [docs/setup.md:185-189]() |
| `logs-off` | Sentinel marker file; if present, prompt logging is bypassed | Empty File | Default read/write [docs/setup.md:196-207]() |
| `templates/` | User-defined prompt template files | YAML Files | Default read/write [docs/setup.md:185-189]() |

Sources: [docs/setup.md:125-131](), [docs/setup.md:185-195](), [tests/test_keys.py:34-35]()

## API Key Management

Many models require authentication via API keys [docs/setup.md:94-98](). LLM resolves keys using a structured fallback sequence [docs/setup.md:133-161]().

### API Key Resolution Flow and Code Entities

```mermaid
graph TB
    Start["Model requests key lookup"] --> CheckKeyOpt{"--key option provided?"}
    
    CheckKeyOpt -->|"Yes"| CheckInKeys{"Key matches alias in keys.json?"}
    CheckInKeys -->|"Yes"| LookupKey["Retrieve mapped key from keys.json"]
    CheckInKeys -->|"No"| UseLiteral["Treat --key value as literal string"]
    
    CheckKeyOpt -->|"No"| CheckProviderKeys{"Provider key present in keys.json?"}
    CheckProviderKeys -->|"Yes"| UseKeysFile["Read provider key from keys.json"]
    CheckProviderKeys -->|"No"| CheckEnv{"Environment variable set? (e.g., OPENAI_API_KEY)"}
    
    CheckEnv -->|"Yes"| UseEnv["Read key from environment variable"]
    CheckEnv -->|"No"| RaiseError["Raise error: No API key found"]
```

Sources: [docs/setup.md:134-161](), [tests/test_keys.py:70-112]()

### Setting and Retrieving Keys

The `llm keys` command group manages stored API credentials [docs/setup.md:103-129]():

```bash
# Save an API key interactively for a provider
llm keys set openai

# Display the filesystem path to keys.json
llm keys path

# List all stored key providers/aliases
llm keys
```

Sources: [docs/setup.md:103-129](), [tests/test_keys.py:25-65]()

### keys.json File Structure

The `keys.json` file is written with strict filesystem permissions (`chmod 600`) and has the following schema:

```json
{
  "// Note": "This file stores secret API credentials. Do not share!",
  "openai": "sk-...",
  "anthropic": "sk-ant-...",
  "custom_alias": "custom-key-value"
}
```

Sources: [tests/test_keys.py:36-40](), [docs/setup.md:125-131]()

### Environment Variables

Model providers check specific environment variables (e.g., `OPENAI_API_KEY` for OpenAI) if no explicit key or stored `keys.json` entry is found [docs/setup.md:150-161](). You can also pass environment variables directly via CLI flags:

```bash
export OPENAI_API_KEY='sk-...'
llm 'my prompt' --key $OPENAI_API_KEY
```

Sources: [docs/setup.md:150-161](), [tests/test_keys.py:80]()

## Configuration Settings

### Default Model Configuration

LLM defaults to using `gpt-6-luna` (or configured alternatives) when invoked without `-m/--model` [docs/setup.md:167-171](). To modify the default model globally:

```bash
# Set a new default model
llm models default gpt-4o

# View the active default model
llm models default
```

Sources: [docs/setup.md:167-182]()

### Environment Variable References

| Environment Variable | Description | Example |
|----------------------|-------------|---------|
| `LLM_USER_PATH` | Overrides the root user data directory path | `export LLM_USER_PATH=/custom/path` [docs/setup.md:191-195]() |
| `LLM_MODEL` | Sets default model name | `export LLM_MODEL=gpt-4o` [docs/setup.md:191-195]() |
| `OPENAI_API_KEY` | Provider key for OpenAI endpoints | `export OPENAI_API_KEY=sk-...` [docs/setup.md:150-161]() |
| `LLM_LOAD_PLUGINS` | Restricts or dictates plugin loading behavior | See [Plugin System](#4) [docs/setup.md:191-195]() |

Sources: [docs/setup.md:191-195]()

### Logging Control

LLM automatically logs conversation prompts and model completions into `logs.db` [docs/setup.md:196-198](). To control logging behavior:

```bash
# Disable automatic SQLite logging
llm logs off

# Re-enable logging
llm logs on

# Check current logging status
llm logs status
```

Sources: [docs/setup.md:196-208]()

## Verification

After installation and configuration, verify your setup with the following sequence:

```bash
# Verify the installed LLM version
llm --version

# Confirm user data directory access
llm keys path

# Configure and test a prompt
llm keys set openai
llm "Verify system readiness"
```

Sources: [docs/index.md:42-55](), [docs/setup.md:103-129]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/python-api.md](docs/python-api.md)
- [llm/__init__.py](llm/__init__.py)
- [llm/cli.py](llm/cli.py)
- [llm/models.py](llm/models.py)

</details>



This document explains the overall architectural design of the LLM system, including its core components, data flow, and how different subsystems interact. It covers the foundational structure that enables the CLI tool and Python library to work with multiple language models through a plugin-based architecture.

For information about specific CLI commands and usage patterns, see [Configuration Management](#2.3). For details on the Python API interface, see [Python API](#7).

Sources: [docs/python-api.md:1-10](), [llm/__init__.py:1-50]()

## Core Architecture Overview

The LLM system is built around a layered architecture that separates user interfaces, core processing logic, plugin management, and data persistence. The diagram below bridges the natural language concepts to their concrete code entities (`llm/cli.py`, `llm/__init__.py`, `llm/models.py`, etc.).

```mermaid
graph TB
    subgraph "User Interfaces (Code Entity Space)"
        CLI["cli.py<br/>(click group / llm CLI)"]
        PythonAPI["__init__.py<br/>(Python API / get_model)"]
    end
    
    subgraph "Core Engine (Code Entity Space)"
        ModelMgmt["__init__.py<br/>(get_model / get_async_model)"]
        PluginMgr["plugins.py<br/>(pm / load_plugins)"]
        ModelRegistry["__init__.py<br/>(get_models_with_aliases)"]
    end
    
    subgraph "Model Execution Layer (Code Entity Space)"
        SyncModels["models.py<br/>(Model / KeyModel)"]
        AsyncModels["models.py<br/>(AsyncModel / AsyncKeyModel)"]
        Conversations["models.py<br/>(Conversation / AsyncConversation)"]
        Responses["models.py<br/>(Response / AsyncResponse)"]
    end
    
    subgraph "Advanced Features (Code Entity Space)"
        Tools["models.py<br/>(Tool / Toolbox)"]
        Attachments["models.py<br/>(Attachment)"]
        Schemas["utils.py<br/>(schema_dsl)"]
        Templates["templates.py<br/>(Template)"]
        Fragments["utils.py<br/>(Fragment)"]
    end
    
    subgraph "Data Layer (Code Entity Space)"
        LogsDB["logs.py<br/>(LogStore / logs.db)"]
        EmbedDB["embeddings.py<br/>(Collection / embeddings.db)"]
        ConfigFiles["cli.py<br/>(keys.json / aliases.json)"]
    end
    
    CLI --> ModelMgmt
    PythonAPI --> ModelMgmt
    ModelMgmt --> PluginMgr
    ModelMgmt --> ModelRegistry
    
    ModelRegistry --> SyncModels
    ModelRegistry --> AsyncModels
    SyncModels --> Conversations
    AsyncModels --> Conversations
    Conversations --> Responses
    
    Responses --> Tools
    Responses --> Attachments
    Responses --> Schemas
    
    Responses --> LogsDB
    Tools --> LogsDB
    Attachments --> LogsDB
    
    PluginMgr --> Tools
    PluginMgr --> Templates
    PluginMgr --> Fragments
    
    ModelMgmt --> ConfigFiles
```

Sources: [llm/__init__.py:1-232](), [llm/models.py:1-100](), [llm/cli.py:1-65]()

## Model System Architecture

The model system uses a dual sync/async architecture defined in `llm/models.py` with base classes that provide common functionality:

```mermaid
graph TB
    subgraph "Base Classes"
        BaseModel["_BaseModel<br/>(Abstract Base)"]
        BaseConversation["_BaseConversation<br/>(Abstract Base)"]
        BaseResponse["_BaseResponse<br/>(Shared Response Logic)"]
    end
    
    subgraph "Sync Model System"
        Model["Model<br/>(execute method)"]
        KeyModel["KeyModel<br/>(needs API key)"]
        Conversation["Conversation<br/>(sync conversations)"]
        Response["Response<br/>(sync responses)"]
        ChainResponse["ChainResponse<br/>(tool chaining)"]
    end
    
    subgraph "Async Model System"
        AsyncModel["AsyncModel<br/>(async execute)"]
        AsyncKeyModel["AsyncKeyModel<br/>(async + key)"]
        AsyncConversation["AsyncConversation<br/>(async conversations)"]
        AsyncResponse["AsyncResponse<br/>(async responses)"]
        AsyncChainResponse["AsyncChainResponse<br/>(async tool chains)"]
    end
    
    subgraph "Supporting Components"
        Prompt["Prompt<br/>(input specification)"]
        Options["Options<br/>(model parameters)"]
        Usage["Usage<br/>(token tracking)"]
    end
    
    BaseModel --> Model
    BaseModel --> KeyModel
    BaseModel --> AsyncModel
    BaseModel --> AsyncKeyModel
    
    BaseConversation --> Conversation
    BaseConversation --> AsyncConversation
    
    BaseResponse --> Response
    BaseResponse --> AsyncResponse
    
    Model --> Conversation
    KeyModel --> Conversation
    AsyncModel --> AsyncConversation
    AsyncKeyModel --> AsyncConversation
    
    Conversation --> Response
    AsyncConversation --> AsyncResponse
    
    Response --> ChainResponse
    AsyncResponse --> AsyncChainResponse
    
    Prompt --> Response
    Prompt --> AsyncResponse
    Options --> Prompt
    Response --> Usage
    AsyncResponse --> Usage
```

Sources: [llm/models.py:1-50](), [llm/__init__.py:18-42]()

## Plugin Architecture

The system uses `pluggy` for plugin management via `llm/plugins.py`. It implements a hook-based registration system mapped to core registry functions in `llm/__init__.py`:

```mermaid
graph TB
    subgraph "Plugin Manager Core (Code Entity Space)"
        PM["plugins.py<br/>(pm / pluggy.PluginManager)"]
        LoadPlugins["plugins.py<br/>(load_plugins)"]
    end
    
    subgraph "Registration Hooks (Code Entity Space)"
        RegModels["__init__.py<br/>(register_models)"]
        RegTools["__init__.py<br/>(register_tools)"]
        RegEmbedding["embeddings.py<br/>(register_embedding_models)"]
        RegTemplates["__init__.py<br/>(register_template_loaders)"]
        RegFragments["__init__.py<br/>(register_fragment_loaders)"]
        RegCommands["cli.py<br/>(register_commands)"]
    end
    
    subgraph "Built-in Providers (Code Entity Space)"
        DefaultPlugins["default_plugins/<br/>(built-in providers)"]
        OpenAIPlugin["openai_models.py<br/>(OpenAI integration)"]
    end
    
    subgraph "Plugin Registry Functions (Code Entity Space)"
        GetModels["__init__.py<br/>(get_models_with_aliases)"]
        GetTools["__init__.py<br/>(get_tools)"]
        GetEmbedding["embeddings.py<br/>(get_embedding_models_with_aliases)"]
        GetLoaders["__init__.py<br/>(get_template_loaders, get_fragment_loaders)"]
    end
    
    LoadPlugins --> PM
    PM --> RegModels
    PM --> RegTools
    PM --> RegEmbedding
    PM --> RegTemplates
    PM --> RegFragments
    PM --> RegCommands
    
    DefaultPlugins --> RegModels
    OpenAIPlugin --> RegModels
    
    RegModels --> GetModels
    RegTools --> GetTools
    RegEmbedding --> GetEmbedding
    RegTemplates --> GetLoaders
    RegFragments --> GetLoaders
    
    GetModels --> PM
    GetTools --> PM
    GetEmbedding --> PM
    GetLoaders --> PM
```

Sources: [llm/__init__.py:96-167](), [llm/plugins.py:1-40]()

## Data Persistence Architecture

The system maintains persistent state across multiple SQLite databases (`logs.db`, `embeddings.db`) managed via `llm/logs.py` and JSON configuration files in the user directory (`llm.utils.user_dir()`):

```mermaid
graph TB
    subgraph "Configuration Storage"
        KeysJSON["keys.json<br/>(API keys)"]
        AliasesJSON["aliases.json<br/>(model aliases)"]
        DefaultModel["default_model.txt<br/>(default model config)"]
        UserDir["user_dir()<br/>(config directory)"]
    end
    
    subgraph "SQLite Databases"
        LogsDB["logs.db"]
        EmbedDB["embeddings.db"]
    end
    
    subgraph "Logs Database Schema"
        Conversations["conversations<br/>(conversation metadata)"]
        ResponsesTable["responses<br/>(model responses)"]
        Attachments["attachments<br/>(file attachments)"]
        Tools["tools<br/>(tool definitions)"]
        ToolCalls["tool_calls<br/>(tool invocations)"]
        ToolResults["tool_results<br/>(tool outputs)"]
        Fragments["fragments<br/>(reusable content)"]
        Schemas["schemas<br/>(JSON schemas)"]
    end
    
    subgraph "Embeddings Database Schema"
        Collections["collections<br/>(embedding collections)"]
        Embeddings["embeddings<br/>(vector data)"]
    end
    
    UserDir --> KeysJSON
    UserDir --> AliasesJSON
    UserDir --> DefaultModel
    UserDir --> LogsDB
    UserDir --> EmbedDB
    
    LogsDB --> Conversations
    LogsDB --> ResponsesTable
    LogsDB --> Attachments
    LogsDB --> Tools
    LogsDB --> ToolCalls
    LogsDB --> ToolResults
    LogsDB --> Fragments
    LogsDB --> Schemas
    
    EmbedDB --> Collections
    EmbedDB --> Embeddings
```

Sources: [llm/__init__.py:386-401](), [llm/models.py:809-999](), [llm/logs.py:1-100]()

## Request Processing Pipeline

The flow from user input to model response follows a structured pipeline across `llm/cli.py`, `llm/models.py`, and `llm/utils.py`:

```mermaid
graph LR
    subgraph "Input Processing"
        UserInput["User Input<br/>(prompt text)"]
        TemplateLoad["Template Loading<br/>(get_template_loaders)"]
        FragmentLoad["Fragment Loading<br/>(get_fragment_loaders)"]
        AttachmentProc["Attachment Processing<br/>(Attachment.resolve_type)"]
    end
    
    subgraph "Model Resolution"
        ModelLookup["Model Lookup<br/>(get_model/get_async_model)"]
        AliasResolve["Alias Resolution<br/>(get_model_aliases)"]
        KeyResolve["Key Resolution<br/>(get_key)"]
    end
    
    subgraph "Prompt Assembly"
        PromptBuilder["Prompt Construction<br/>(Prompt.__init__)"]
        ToolSetup["Tool Setup<br/>(get_tools, _wrap_tools)"]
        SchemaValidate["Schema Validation<br/>(schema_dsl)"]
    end
    
    subgraph "Model Execution"
        Execute["Model.execute() or<br/>AsyncModel.execute()"]
        ConversationMgmt["Conversation Management<br/>(Conversation/AsyncConversation)"]
        ResponseStream["Response Streaming<br/>(Response.__iter__ or<br/>AsyncResponse.__aiter__)"]
    end
    
    subgraph "Response Processing"
        ToolExecution["Tool Execution<br/>(execute_tool_calls)"]
        ChainProcessing["Chain Processing<br/>(ChainResponse/AsyncChainResponse)"]
        UsageTracking["Usage Tracking<br/>(set_usage)"]
    end
    
    subgraph "Persistence"
        LogToDB["Database Logging<br/>(log_to_db)"]
        FragmentStorage["Fragment Storage<br/>(ensure_fragment)"]
        ToolStorage["Tool Storage<br/>(ensure_tool)"]
    end
    
    UserInput --> PromptBuilder
    TemplateLoad --> PromptBuilder
    FragmentLoad --> PromptBuilder
    AttachmentProc --> PromptBuilder
    
    PromptBuilder --> ModelLookup
    ModelLookup --> AliasResolve
    AliasResolve --> KeyResolve
    
    KeyResolve --> ToolSetup
    ToolSetup --> SchemaValidate
    SchemaValidate --> Execute
    
    Execute --> ConversationMgmt
    ConversationMgmt --> ResponseStream
    ResponseStream --> ToolExecution
    
    ToolExecution --> ChainProcessing
    ChainProcessing --> UsageTracking
    UsageTracking --> LogToDB
    
    LogToDB --> FragmentStorage
    LogToDB --> ToolStorage
```

Sources: [llm/models.py:324-379](), [llm/models.py:1029-1125](), [llm/cli.py:1-65]()

## Advanced Feature Integration

The system's advanced features integrate directly with the core execution classes and persistence layers:

| Feature | Core Classes | Integration Point | Storage |
|---------|-------------|------------------|---------|
| **Tools** | `Tool`, `Toolbox`, `ToolCall`, `ToolResult` | `execute_tool_calls()` in Response classes | `tools`, `tool_calls`, `tool_results` tables |
| **Templates** | `Template` | Template loaders via plugin hooks | YAML files, plugin-provided |
| **Schemas** | `schema_dsl()`, JSON schemas | `Prompt.schema` validation | `schemas` table |
| **Attachments** | `Attachment` | Multi-modal input processing | `attachments` table |
| **Fragments** | `Fragment` | Content reuse via `ensure_fragment()` | `fragments` table |
| **Embeddings** | `EmbeddingModel`, `Collection` | Separate embedding pipeline | `embeddings.db` |

Sources: [llm/models.py:45-188](), [llm/__init__.py:51-52](), [llm/logs.py:1-80]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/help.md](docs/help.md)
- [llm/cli.py](llm/cli.py)

</details>



The Command Line Interface (CLI) serves as the primary user interface for the LLM system, providing comprehensive access to language model capabilities through terminal commands. Built using the `click` framework [docs/help.md:6-7](), the CLI handles everything from single prompt execution and multi-turn chat to plugin installation and configuration management.

This is a parent page providing a high-level architectural overview of the CLI command structure and execution flow. For detailed usage, refer to the child pages:
- For fundamental prompt execution, options, and streaming, see [Basic Usage and Commands](#2.1).
- For multi-turn interactive chat sessions, see [Interactive Chat Interface](#2.2).
- For API keys, models, and configuration settings, see [Configuration Management](#2.3).
- For a complete reference of all commands, flags, and options, see [Complete Command Reference](#2.4).

## CLI Command Hierarchy and Architecture

The CLI is organized around a root command group defined by the `cli()` function [llm/cli.py:306-338](). It utilizes Click's `DefaultGroup` class [llm/cli.py:26]() to designate `prompt` as the default command [docs/help.md:71](), allowing users to type `llm "text"` as a shorthand for `llm prompt "text"`.

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        RootCommand["Root Command (llm)"]
        PromptAlias["Default Prompt Command"]
        ChatCommand["Chat Sessions"]
        ConfigCommands["Configuration Commands"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CliFunc["cli() function<br/>llm/cli.py"]
        DefaultGroupCls["DefaultGroup<br/>llm/cli.py"]
        PromptCmd["prompt command handler"]
        ChatLoop["_run_chat()<br/>llm/cli.py"]
        ConfigHandlers["keys, models, aliases handlers"]
    end

    RootCommand --> CliFunc
    CliFunc --> DefaultGroupCls
    DefaultGroupCls --> PromptAlias
    DefaultGroupCls --> ChatCommand
    DefaultGroupCls --> ConfigCommands

    PromptAlias --> PromptCmd
    ChatCommand --> ChatLoop
    ConfigCommands --> ConfigHandlers
```

Sources: [llm/cli.py:26](), [llm/cli.py:306-338](), [docs/help.md:71]()

## Sub-Topics and Child Pages

### Basic Usage and Commands

The primary interaction mode of the CLI is executing a single prompt against a model. The command resolves models, processes optional system prompts, parses stdin or arguments, and streams responses to the terminal. Options like `--system`, `--option`, and `--no-stream` allow fine-grained control over generation behavior.

For fundamental CLI usage, piping input, model selection, streaming, and execution options, see [Basic Usage and Commands](#2.1).

Sources: [llm/cli.py:340-505](), [docs/help.md:95-170]()

### Interactive Chat Interface

For multi-turn conversations, the `llm chat` command maintains an ongoing dialogue with a language model, persisting conversation history and supporting interactive terminal commands such as `!multi`, `!edit`, and `!fragment`. Conversations can also be resumed using session identifiers (`-c`/`--cid`).

For documentation on multi-turn conversations and interactive prompt controls, see [Interactive Chat Interface](#2.2).

Sources: [llm/cli.py:151-223](), [docs/help.md:73]()

### Configuration Management

The CLI provides dedicated command groups to manage persistent state in the user directory. This includes storing API keys via `llm keys`, listing and configuring available models via `llm models`, managing model aliases, and toggling conversation logging on or off.

For details on API key storage, model defaults, aliases, and logging controls, see [Configuration Management](#2.3).

Sources: [llm/cli.py:1273-1347](), [docs/help.md:72-89]()

### Complete Command Reference

The LLM CLI encompasses a broad ecosystem of subcommands extending beyond basic prompts and chat. These include utilities for embedding text (`embed`, `embed-multi`, `similar`), managing prompt templates (`templates`), structured output schemas (`schemas`), tools (`tools`), fragments (`fragments`), and third-party integrations (`openai`, `plugins`).

For a comprehensive reference detailing all commands, flags, and arguments, see [Complete Command Reference](#2.4).

Sources: [docs/help.md:40-90]()

---

# Page: Basic Usage and Commands

# Basic Usage and Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/usage.md](docs/usage.md)
- [tests/test_cli_options.py](tests/test_cli_options.py)

</details>



This page covers the fundamental usage of the LLM command-line interface, focusing on the `llm prompt` command (the default command). It explains how to execute prompts, pipe input, select models, control streaming, and use common options like `--system`, `--option`, and `--no-stream`.

For interactive multi-turn conversations, see [Interactive Chat Interface](#2.2). For complete flag and option reference, see [Complete Command Reference](#2.4). For advanced features like tools, templates, schemas, and fragments, see [Advanced Features](#5).

## Command Structure and Default Behavior

The LLM CLI uses `prompt` as its default command, meaning `llm 'your prompt'` is equivalent to `llm prompt 'your prompt'`. This default behavior is configured in [llm/cli.py:311-318]() where the CLI group is defined with `default="prompt"` and `default_if_no_args=True`.

**Title:** Command Execution Flow from CLI Entry to Output
```mermaid
graph TB
    User["User Input"]
    
    subgraph "CLI Entry Point"
        CLIGroup["cli()<br/>DefaultGroup<br/>default='prompt'"]
    end
    
    subgraph "Prompt Command"
        PromptCmd["@cli.command(name='prompt')<br/>prompt()"]
        ReadPrompt["read_prompt()<br/>[llm/cli.py:567-592]"]
        ResolveModel["Model Resolution<br/>[llm/cli.py:744-758]"]
        Execute["Execute Prompt<br/>[llm/cli.py:837-903]"]
    end
    
    subgraph "Output Modes"
        StreamMode["Streaming Output<br/>print(chunk) for chunk"]
        NoStreamMode["Non-streaming Output<br/>print(response.text())"]
    end
    
    User -->|"llm 'text'"| CLIGroup
    User -->|"llm prompt 'text'"| CLIGroup
    CLIGroup --> PromptCmd
    PromptCmd --> ReadPrompt
    ReadPrompt --> ResolveModel
    ResolveModel --> Execute
    Execute -->|"should_stream=True"| StreamMode
    Execute -->|"--no-stream"| NoStreamMode
```
Sources: [llm/cli.py:311-343](), [llm/cli.py:345-928](), [llm/cli.py:567-592](), [llm/cli.py:744-758](), [llm/cli.py:837-903]()

## Basic Prompt Execution

### Simple Prompts

Execute a prompt by passing text as an argument:

```bash
llm 'Ten names for cheesecakes'
```

The response streams to stdout by default. Each token appears as soon as it arrives from the model. This behavior is controlled by [llm/cli.py:790-793]() where `should_stream` is set based on `model.can_stream` and the absence of the `--no-stream` flag.

Sources: [docs/usage.md:14-16](), [llm/cli.py:790-793]()

### Disabling Streaming

To receive the complete response only after generation finishes:

```bash
llm 'Ten names for cheesecakes' --no-stream
```

The `--no-stream` flag is defined at [llm/cli.py:450]() and causes the execution path to wait for the full response before printing, as shown in [llm/cli.py:889-893]().

Sources: [docs/usage.md:17-20](), [llm/cli.py:450](), [llm/cli.py:889-893]()

## Input Methods

The LLM CLI supports three methods for providing prompt text, processed by the `read_prompt()` function defined at [llm/cli.py:567-592]().

**Title:** Input Resolution Flow in read_prompt()
```mermaid
graph TD
    Start["Prompt Execution Begins"]
    
    CheckTTY{"Is stdin a TTY?<br/>[llm/cli.py:572]"}
    ReadStdin["Read from stdin<br/>[llm/cli.py:573]"]
    HasArg{"Has prompt argument?"}
    
    CombineMode["Combine stdin + argument<br/>[llm/cli.py:575-579]"]
    StdinOnly["Use stdin content only<br/>[llm/cli.py:591]"]
    ArgOnly["Use argument only"]
    
    WaitStdin["Wait for stdin input<br/>[llm/cli.py:582-591]"]
    
    Execute["Continue to execution"]
    
    Start --> CheckTTY
    CheckTTY -->|"No piped"| ReadStdin
    CheckTTY -->|"Yes interactive"| HasArg
    
    ReadStdin --> HasArg
    
    HasArg -->|"Yes"| CombineMode
    HasArg -->|"No"| CheckOther{"Has attachments schema or fragments?"}
    
    CheckOther -->|"No"| WaitStdin
    CheckOther -->|"Yes"| StdinOnly
    
    CombineMode --> Execute
    StdinOnly --> Execute
    ArgOnly --> Execute
    WaitStdin --> Execute
```
Sources: [llm/cli.py:567-592]()

### Direct Argument Input

Pass the prompt text directly as a command argument:

```bash
llm 'Explain the watergate scandal'
```

Sources: [docs/usage.md:14-16]()

### Standard Input (Piping)

Pipe content to LLM via stdin:

```bash
echo 'Ten names for cheesecakes' | llm
```

When stdin is not a TTY (i.e., content is piped), the condition at [llm/cli.py:572]() evaluates to true and the piped content is read via [llm/cli.py:573]().

Sources: [docs/usage.md:39-42](), [llm/cli.py:572-573]()

### Combined Input

When both stdin content and an argument are provided, they are concatenated with the stdin content first:

```bash
cat myscript.py | llm 'explain this code'
```

This produces a prompt of: `<contents of myscript.py> explain this code`

The concatenation logic is implemented at [llm/cli.py:575-579]() where piped stdin content is joined with the argument using a space separator.

Sources: [docs/usage.md:43-50](), [llm/cli.py:575-579]()

## Model Selection

### Specifying a Model

Use `-m/--model` to select a specific model:

```bash
llm 'Ten names for cheesecakes' -m gpt-4o
```

The model selection is processed at [llm/cli.py:744-758]() where the model ID is resolved through conversation context, command-line options, or the default model.

| Option | Description | Example |
|--------|-------------|---------|
| `-m MODEL_ID` | Specify model by full ID | `-m gpt-4o` |
| `-m ALIAS` | Specify model by alias | `-m 4o` |
| `-q TERM` | Query for model matching terms | `-q 4o -q mini` |
| `LLM_MODEL` | Environment variable | `export LLM_MODEL=gpt-4o` |

Sources: [docs/usage.md:21-37](), [llm/cli.py:348](), [llm/cli.py:744-758]()

### Model Query Matching

Use multiple `-q/--query` options to find the shortest model ID matching all search terms:

```bash
llm 'Ten names for cheesecakes' -q 4o -q mini
```

The query matching logic at [llm/cli.py:546-556]() searches through all available models using `model_with_aliases.matches(q)` and selects the shortest matching model ID.

Sources: [docs/usage.md:29-32](), [llm/cli.py:546-556]()

### Environment Variable

Set a default model for the current shell session:

```bash
export LLM_MODEL=gpt-4o-mini
llm 'Ten names for cheesecakes'  # Uses gpt-4o-mini
```

The `LLM_MODEL` environment variable is read via the `envvar` parameter defined at [llm/cli.py:348]().

Sources: [docs/usage.md:33-37](), [llm/cli.py:348]()

### Model Resolution Order

**Title:** Model Selection Resolution Priority
```mermaid
graph TD
    Start["Model Resolution Begins<br/>[llm/cli.py:744-758]"]
    
    HasConversation{"Continuing conversation?"}
    ConvModel["Use conversation.model.model_id<br/>[llm/cli.py:747]"]
    
    HasModelArg{"Has -m/--model argument?"}
    UseArg["Use provided model_id"]
    
    HasQuery{"Has -q/--query arguments?"}
    QueryMatch["Match against models<br/>[llm/cli.py:546-556]"]
    
    GetDefault["get_default_model()<br/>[llm/cli.py:749]"]
    
    LoadModel["get_model(model_id) or get_async_model(model_id)<br/>[llm/cli.py:752-758]"]
    
    Start --> HasModelArg
    HasModelArg -->|"No"| HasConversation
    HasModelArg -->|"Yes"| HasQuery
    
    HasQuery -->|"Yes"| QueryMatch
    HasQuery -->|"No"| UseArg
    
    QueryMatch --> LoadModel
    UseArg --> LoadModel
    
    HasConversation -->|"Yes"| ConvModel
    HasConversation -->|"No"| GetDefault
    
    ConvModel --> LoadModel
    GetDefault --> LoadModel
```
When continuing a conversation with `-c` or `--cid`, the model from the conversation is automatically used, even if no `-m` option is provided. This is handled at [llm/cli.py:746-747]().

Sources: [llm/cli.py:744-758](), [llm/cli.py:546-556](), [docs/usage.md:359]()

## Common Options

### System Prompts

The `-s/--system` option provides instructions for how the model should process the user prompt:

```bash
llm 'SQL to calculate total sales by month' \
  --system 'You are a SQL expert'
```

System prompts are particularly useful when piping content:

```bash
git diff | llm -s 'Describe these changes'
```

The system prompt parameter is defined at [llm/cli.py:347]() and is passed to the model execution at [llm/cli.py:879]() and [llm/cli.py:861]().

Sources: [docs/usage.md:89-110](), [llm/cli.py:347](), [llm/cli.py:879](), [llm/cli.py:861]()

### Model Options

Pass model-specific options using `-o/--option name value`:

```bash
llm 'Ten names for cheesecakes' -o temperature 1.5
```

Options are validated using the model's Pydantic `Options` class at [llm/cli.py:768-778]():

**Title:** Option Validation and Merging Flow
```mermaid
graph TD
    OptionsArg["User provides -o key value<br/>[llm/cli.py:416-422]"]
    
    ValidateOptions["Validate with model.Options()<br/>[llm/cli.py:768-778]"]
    
    PydanticModel{"Pydantic ValidationError?"}
    
    RenderErrors["render_errors(ex.errors())<br/>[llm/cli.py:778]"]
    ClickException["Raise click.ClickException"]
    
    MergeDefaults["Merge with default options<br/>[llm/cli.py:780-784]"]
    
    GetModelOptions["get_model_options(model.model_id)<br/>[llm/cli.py:781]"]
    
    PassToModel["Pass validated_options to model<br/>[llm/cli.py:835]"]
    
    OptionsArg --> ValidateOptions
    ValidateOptions --> PydanticModel
    
    PydanticModel -->|"Yes"| RenderErrors
    PydanticModel -->|"No"| MergeDefaults
    
    RenderErrors --> ClickException
    
    MergeDefaults --> GetModelOptions
    GetModelOptions --> PassToModel
```
Sources: [docs/usage.md:53-64](), [llm/cli.py:416-422](), [llm/cli.py:768-784]()

### Usage Tracking

Display token usage information with `-u/--usage`:

```bash
llm 'Ten names for cheesecakes' -u
```

Token usage is displayed to stderr after the response completes, implemented at [llm/cli.py:905-919]().

Sources: [llm/cli.py:470](), [llm/cli.py:905-919]()

### Logging Control

LLM logs all prompts and responses to a SQLite database by default. Control logging behavior with:

```bash
llm 'prompt' --no-log      # Don't log this specific prompt
llm 'prompt' --log         # Force logging even if disabled globally
```

The logging decision is made at [llm/cli.py:922-927]() where the condition checks `logs_on()` or the `--log` flag, and excludes prompts with `--no-log`.

Sources: [llm/cli.py:451-452](), [llm/cli.py:922-927]()

## Conversation Continuation

### Continue Most Recent Conversation

Use `-c/--continue` to add a prompt to the most recent conversation:

```bash
llm 'Ten cheesecake names'
llm 'More names' -c
```

The continue flag is defined at [llm/cli.py:454-460]() and triggers conversation loading at [llm/cli.py:731-739](). The `load_conversation()` function at [llm/cli.py:1243-1272]() retrieves the conversation and all its responses from the `logs.db` database.

Sources: [docs/usage.md:348-365](), [llm/cli.py:454-460](), [llm/cli.py:731-739](), [llm/cli.py:1243-1272]()

### Continue Specific Conversation

Use `--cid/--conversation <id>` to continue a specific conversation:

```bash
llm 'More names' --cid 01h53zma5txeby33t1kbe3xk8q
```

Conversation IDs can be found using the `llm logs` command (see [Configuration Management](#2.3) and [Logging System and Database Schema](#6.1)).

Sources: [docs/usage.md:361-365](), [llm/cli.py:461-466]()

### Conversation Loading Flow

**Title:** Conversation Loading from logs.db
```mermaid
graph TD
    ContinueFlag["-c/--continue or --cid provided"]
    
    LoadConversation["load_conversation()<br/>[llm/cli.py:1243-1272]"]
    
    CheckID{"conversation_id provided?"}
    
    QueryRecent["Query most recent conversations table<br/>[llm/cli.py:1251-1256]"]
    
    GetByID["Get conversation by ID<br/>[llm/cli.py:1259]"]
    
    NotFound["sqlite_utils.db.NotFoundError<br/>[llm/cli.py:1260-1263]"]
    
    InflateConversation["Conversation.from_row(row)<br/>[llm/cli.py:1267]"]
    
    LoadResponses["Load all responses<br/>[llm/cli.py:1268-1271]"]
    
    ReturnConv["Return populated Conversation object"]
    
    ContinueFlag --> LoadConversation
    LoadConversation --> CheckID
    
    CheckID -->|"No"| QueryRecent
    CheckID -->|"Yes"| GetByID
    
    GetByID -->|"Not found"| NotFound
    GetByID -->|"Found"| InflateConversation
    
    QueryRecent -->|"No results"| ReturnNone["Return None"]
    QueryRecent -->|"Found"| InflateConversation
    
    InflateConversation --> LoadResponses
    LoadResponses --> ReturnConv
```
Sources: [llm/cli.py:1243-1272](), [llm/cli.py:731-739]()

## Code Extraction

### Extract First Code Block

Use `-x/--extract` to extract the first fenced code block from the response:

```bash
llm 'JavaScript function for reversing a string' -x
```

This is useful when using LLMs to generate code, as it returns only the code without explanatory text. If no fenced code block is found, the full response is returned.

The extract flags are defined at [llm/cli.py:471-478]() and processed at [llm/cli.py:866-869]() and [llm/cli.py:891-892]() using the `extract_fenced_code_block()` function.

Sources: [docs/usage.md:223-240](), [llm/cli.py:471-478](), [llm/cli.py:866-869](), [llm/cli.py:891-892]()

### Extract Last Code Block

Use `--xl/--extract-last` to extract the last fenced code block instead:

```bash
llm 'Show examples then the final solution' --xl
```

Both extract options force non-streaming mode by setting `no_stream = True` at [llm/cli.py:728-729]().

Sources: [docs/usage.md:238-240](), [llm/cli.py:728-729]()

## Complete Option Reference

The following table maps common options to their definitions in the code:

| Option | Short | Type | Description | Code Reference |
|--------|-------|------|-------------|----------------|
| `--system` | `-s` | string | System prompt | [llm/cli.py:347]() |
| `--model` | `-m` | string | Model to use | [llm/cli.py:348]() |
| `--option` | `-o` | key-value pairs | Model options | [llm/cli.py:416-422]() |
| `--no-stream` | | flag | Disable streaming | [llm/cli.py:450]() |
| `--no-log` | `-n` | flag | Don't log to database | [llm/cli.py:451]() |
| `--log` | | flag | Force logging | [llm/cli.py:452]() |
| `--continue` | `-c` | flag | Continue most recent conversation | [llm/cli.py:454-460]() |
| `--conversation` | `--cid` | string | Continue specific conversation | [llm/cli.py:461-466]() |
| `--usage` | `-u` | flag | Show token usage | [llm/cli.py:470]() |
| `--extract` | `-x` | flag | Extract first code block | [llm/cli.py:471]() |
| `--extract-last` | `--xl` | flag | Extract last code block | [llm/cli.py:473-478]() |
| `--key` | | string | API key to use | [llm/cli.py:467]() |
| `--async` | | flag | Run asynchronously | [llm/cli.py:469]() |

For attachments, templates, schemas, fragments, and tools, see [Advanced Features](#5).

Sources: [llm/cli.py:345-479]()

---

# Page: Interactive Chat Interface

# Interactive Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/usage.md](docs/usage.md)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_chat.py](tests/test_chat.py)
- [tests/test_keys.py](tests/test_keys.py)

</details>



This page documents the `llm chat` command, which provides an interactive REPL-style interface for multi-turn conversations with language models. Unlike the single-shot `llm prompt` command (see [Basic Usage and Commands](#2.1)), `llm chat` maintains conversation context across multiple exchanges, manages database-backed session state, and supports special interactive commands for editing, multi-line input, and fragment injection.

For programmatic conversation management via the Python API, see [Model Interaction and Responses](#7.2).

## Command Overview

The `llm chat` command starts an interactive REPL session where each message is sent within the context of all previous messages in that session. Conversations are automatically logged to a SQLite database (`logs.db`).

**Basic invocation:**
```bash
llm chat
llm chat -m gpt-4o
llm chat -c  # Continue most recent conversation
```

**Sources:** [llm/cli.py:1021-1039](), [docs/usage.md:388-428]()

## Command Signature and Options

```mermaid
graph TB
    subgraph "Natural Language to Code Space: chat CLI"
        Chat["chat Click Command<br/>llm/cli.py:chat"] --> ModelOpts["Model Options"]
        Chat --> ConvOpts["Conversation Options"]
        Chat --> ContentOpts["Content Options"]
        Chat --> ToolOpts["Tool Options"]
        Chat --> OutputOpts["Output Options"]
        
        ModelOpts --> ModelID["-m, --model<br/>Model selection"]
        ModelOpts --> Options["-o, --option<br/>Model options"]
        ModelOpts --> Key["--key<br/>API key override"]
        
        ConvOpts --> Continue["-c, --continue<br/>llm/cli.py:load_conversation()"]
        ConvOpts --> CID["--cid, --conversation<br/>Specific Conversation ID"]
        ConvOpts --> Database["-d, --database<br/>Custom LogStore Path"]
        
        ContentOpts --> System["-s, --system<br/>System prompt"]
        ContentOpts --> Template["-t, --template<br/>PromptTemplate evaluation"]
        ContentOpts --> Fragment["-f, --fragment<br/>Fragment resolution"]
        
        ToolOpts --> Tools["-T, --tool / --functions<br/>Tool integration"]
        ToolOpts --> ToolsDebug["--td, --tools-debug<br/>_debug_tool_call"]
        ToolOpts --> ToolsApprove["--ta, --tools-approve<br/>_approve_tool_call"]
        
        OutputOpts --> NoStream["--no-stream<br/>Disable streaming"]
    end
```

**Sources:** [llm/cli.py:930-1020](), [llm/cli.py:1243-1273]()

## Interactive Session Flow

```mermaid
sequenceDiagram
    participant User as "Terminal User"
    participant ChatLoop as "llm.cli.chat()"
    participant Parser as "Prompt Parser"
    participant Conv as "llm.models.Conversation"
    participant DB as "llm.logs.LogStore"
    
    User->>ChatLoop: "llm chat"
    ChatLoop->>Conv: Instantiate Conversation(model=model)
    ChatLoop->>User: Display welcome banner & readline bindings
    
    loop Chat REPL Loop
        ChatLoop->>User: Display prompt ">"
        User->>Parser: Input text or command (!multi, !edit, !fragment)
        
        alt Special Command (!multi / !edit / !fragment)
            Parser->>ChatLoop: Processed string/fragment list
        else Exit Command (exit / quit)
            Parser->>ChatLoop: Termination signal
            ChatLoop->>User: Exit REPL
        else Standard Message
            Parser->>ChatLoop: Raw text input
        end
        
        ChatLoop->>Conv: chain(prompt, fragments=..., system=...)
        
        loop Token Streaming
            Conv-->>ChatLoop: Yield chunk
            ChatLoop-->>User: sys.stdout.write(chunk)
        end
        
        ChatLoop->>DB: response.log_to_db(db)
        ChatLoop->>User: Print newline & stats if -u/--usage
    end
```

**Sources:** [llm/cli.py:1165-1241](), [tests/test_chat.py:37-74]()

## Interactive Commands

The chat interface recognizes special command prefixes (`!`) that modify behavior or input handling during active REPL sessions:

### !multi - Multi-line Input

Enables entry of multi-line prompts, useful for pasting code, error logs, or block text.

**Usage:**
```bash
> !multi
 Line 1
 Line 2
 !end
```

**Custom delimiter:**
```bash
> !multi custom-end
 Content containing !end safely
 custom-end
```

**Implementation:** When `!multi` is detected, the command loop flags `in_multi = True` and accumulates lines until the termination token matches [llm/cli.py:1176-1205]().

**Sources:** [llm/cli.py:1176-1205](), [docs/usage.md:445-467]()

### !edit - Editor Integration

Opens the user's default system editor (`$EDITOR` or `$VISUAL`) to compose or modify multi-line prompt structures.

**Usage:**
```bash
> !edit
# System editor opens; save and exit to submit prompt
```

**Implementation:** Invokes `click.edit()` to spawn the editor process. If the editor exits without saving or returns empty text, prompt execution is aborted [llm/cli.py:1182-1187]().

**Sources:** [llm/cli.py:1182-1187](), [docs/usage.md:469-478]()

### !fragment - Inline Fragment Loading

Injects one or more content fragments on-the-fly during a chat session from file paths, URLs, or database aliases.

**Usage:**
```bash
> !fragment cli.py utils.py
> !fragment https://example.com/context.txt
> !fragment my-saved-fragment
```

**Implementation:** Delegates to `process_fragments_in_chat()` which resolves target fragments via `resolve_fragments()` with `allow_attachments=True` [llm/cli.py:1188-1189](), [llm/cli.py:173-204]().

**Sources:** [llm/cli.py:1188-1189](), [llm/cli.py:173-204](), [docs/usage.md:434]()

### exit / quit - Session Termination

Exits the active chat REPL.

**Usage:**
```bash
> exit
> quit
```

**Sources:** [llm/cli.py:1221-1222]()

## Conversation Management

### Creating New Conversations

Every `llm chat` invocation without continuation flags instantiates a fresh `Conversation` tied to a newly created database row in the `conversations` table.

**Sources:** [llm/cli.py:1055-1099](), [llm/cli.py:1243-1273]()

### Continuing Conversations

The `-c/--continue` flag loads the most recent conversation record from `logs.db`, while `--cid/--conversation` fetches a specific conversation by primary key ID.

| Option | Behavior | Database Query / Lookup |
|--------|----------|-------------------------|
| `-c` | Load latest conversation | `SELECT * FROM conversations ORDER BY id DESC LIMIT 1` [llm/cli.py:1253-1256]() |
| `--cid <id>` | Load specific conversation | `conversations.get(conversation_id)` [llm/cli.py:1259]() |
| None | Create new session | Instantiates clean `Conversation` object |

**Conversation loading process:**

```mermaid
graph TB
    subgraph "Code Entity Space: Conversation Loading"
        LoadConv["llm.cli.load_conversation()<br/>[llm/cli.py:1243]()"] --> CheckID{"conversation_id<br/>provided?"}
        
        CheckID -->|"No (-c flag)"| GetLatest["Query: conversations<br/>ORDER BY id DESC LIMIT 1<br/>[llm/cli.py:1253-1256]()"]
        CheckID -->|"Yes (--cid ID)"| GetByID["conversations.get(conversation_id)<br/>[llm/cli.py:1259]()"]
        
        GetLatest --> HasConv{"Row exists?"}
        GetByID --> HasConv
        
        HasConv -->|"No"| ReturnNone["Return None<br/>[llm/cli.py:1257]()"]
        HasConv -->|"Yes"| Inflate["Inflate Conversation Object<br/>[llm/cli.py:1264-1267]()"]
        
        Inflate --> LoadResponses["Load historical responses<br/>[llm/cli.py:1268-1271]()"]
        LoadResponses --> Ready["Return fully hydrated Conversation"]
    end
```

**Model Inheritance:** When continuing a conversation, the chat session automatically adopts the model identifier stored in that conversation, overriding default model selection even if `-m` is omitted [llm/cli.py:1081-1085]().

**Sources:** [llm/cli.py:1055-1099](), [llm/cli.py:1243-1273](), [docs/usage.md:354-365]()

## Prompt Processing Pipeline

```mermaid
flowchart TD
    subgraph "Code Entity Space: Prompt Processing Pipeline"
        Input["User Terminal Input"] --> CheckSpecial{"Inspect ! prefix"}
        
        CheckSpecial -->|"!multi"| Multi["Accumulate lines in buffer<br/>[llm/cli.py:1176-1181]()"]
        CheckSpecial -->|"!edit"| Edit["click.edit()<br/>[llm/cli.py:1182-1187]()"]
        CheckSpecial -->|"!fragment"| Frag["process_fragments_in_chat()<br/>[llm/cli.py:1188-1189]()"]
        CheckSpecial -->|"exit / quit"| Exit["Break REPL Loop<br/>[llm/cli.py:1221-1222]()"]
        CheckSpecial -->|"Standard Text"| Proceed["Proceed with input"]
        
        Multi --> Proceed
        Edit --> Proceed
        Frag --> Proceed
        
        Proceed --> HasTemplate{"Template assigned?<br/>(-t / --template)"}
        HasTemplate -->|"Yes"| EvalTemplate["template_obj.evaluate()<br/>[llm/cli.py:1207-1220]()"]
        HasTemplate -->|"No"| DirectInput["Merge raw prompt & fragments"]
        
        EvalTemplate --> DirectInput
        DirectInput --> CallConv["conversation.chain()<br/>[llm/cli.py:1224-1231]()"]
        CallConv --> StreamOutput["Stream chunks to stdout<br/>[llm/cli.py:1236-1238]()"]
        StreamOutput --> LogDB["response.log_to_db(db)<br/>[llm/cli.py:1239]()"]
        LogDB --> Input
        
        Exit --> Terminate["Session Ends"]
    end
```

**Sources:** [llm/cli.py:1165-1241](), [llm/cli.py:173-204]()

## Advanced Features in Chat

### Template Integration

Templates can be applied across all messages in a chat session using `-t/--template`:

```bash
llm chat -t my-template -p key1 value1
```

- Evaluated for each user input turn [llm/cli.py:1206-1220]().
- If the template defines an `$input` variable, user input is injected into it.
- System prompts defined by templates apply to the initial turn [llm/cli.py:1234-1235]().

**Sources:** [llm/cli.py:1066-1079](), [llm/cli.py:1206-1220](), [docs/usage.md:419-428]()

### Tool Support

Tools can be configured in chat sessions via `-T` (plugin tools) or `--functions` (inline Python code):

```bash
llm chat -T simple_eval --td
llm chat --functions 'def add(x: int, y: int) -> int: return x + y'
```

- **Gathering:** Tools are resolved via `_gather_tools()` [llm/cli.py:1121]() and reloaded automatically when continuing sessions that used tools.
- **Execution hooks:** Debug mode (`--td`) configures `conversation.after_call = _debug_tool_call`, and approval mode (`--ta`) configures `conversation.before_call = _approve_tool_call` [llm/cli.py:1100-1103]().

**Sources:** [llm/cli.py:1100-1103](), [llm/cli.py:1121-1125](), [docs/usage.md:480]()

### Fragment Handling

Fragments provided via `-f` or `--sf` at chat startup are injected into the initial prompt turn only, ensuring they do not redundantly re-pollute context on subsequent turns [llm/cli.py:1169-1175]().

**Sources:** [llm/cli.py:1169-1175](), [llm/cli.py:1234-1235]()

## Streaming, Response Handling, and Logging

By default, responses stream character-by-character to standard output. Passing `--no-stream` forces buffered collection. Every successful response turn logs execution details—including token usage when `-u/--usage` is active—to `logs.db` via `response.log_to_db(db)` [llm/cli.py:1239](), [tests/test_chat.py:37-74]().

**Sources:** [llm/cli.py:1127-1129](), [llm/cli.py:1236-1240](), [tests/test_chat.py:37-74]()

## Implementation Details

- **Readline configuration:** On non-Windows platforms, `readline` is bound for explicit backward/forward cursor navigation [llm/cli.py:1043-1049]().
- **Model and API key resolution order:** Template model -> Conversation model -> Explicit `-m` flag -> Default model (`get_default_model()`) [llm/cli.py:1080-1092]().

**Sources:** [llm/cli.py:1043-1049](), [llm/cli.py:1080-1092]()

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/aliases.md](docs/aliases.md)
- [docs/openai-models.md](docs/openai-models.md)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_aliases.py](tests/test_aliases.py)
- [tests/test_chat.py](tests/test_chat.py)
- [tests/test_keys.py](tests/test_keys.py)

</details>



## Purpose and Scope

This page documents CLI commands and underlying mechanisms for managing LLM system configuration. This includes API key management (`llm keys`), model alias configuration (`llm aliases`), default model selection and model-specific options (`llm models`), and logging preferences (`llm logs`). For details on underlying configuration file formats, see [Configuration Files](#6.3); for programmatic access via Python, see [Core API Functions](#7.1).

Sources: [docs/aliases.md:1-113](), [tests/test_keys.py:1-126]()

## Configuration Architecture Overview

The configuration subsystem maps user-facing CLI commands to persistent JSON, text, and marker files within the user configuration directory (managed via `LLM_USER_PATH`). 

```mermaid
graph TB
    subgraph "CLI Commands (llm/cli.py)"
        KeysCmd["click.group keys()<br/>llm/cli.py:1850"]
        AliasCmd["click.group aliases()<br/>llm/cli.py:1713"]
        ModelsDefaultCmd["models_default()<br/>llm/cli.py:1559"]
        ModelsOptionsCmd["models_options()<br/>llm/cli.py:1586"]
        LogsCmd["logs_off() / logs_on()<br/>llm/cli.py:2230"]
    end
    
    subgraph "Storage Layer (user_dir)"
        KeysJSON["keys.json<br/>API Credentials"]
        AliasesJSON["aliases.json<br/>Model Shortcuts"]
        DefaultModelTXT["default_model.txt<br/>Default Model ID"]
        ModelOptionsJSON["model_options.json<br/>Model Defaults"]
        LogsOffFlag["logs-off<br/>Marker File"]
    end
    
    subgraph "Code Entity Space"
        GetModel["llm.get_model()<br/>llm/__init__.py"]
        GetKey["KeyModel.key resolution<br/>llm/models.py"]
        LogsOn["logs_on()<br/>llm/logs.py"]
    end
    
    KeysCmd -->|"writes"| KeysJSON
    AliasCmd -->|"writes"| AliasesJSON
    ModelsDefaultCmd -->|"writes"| DefaultModelTXT
    ModelsOptionsCmd -->|"writes"| ModelOptionsJSON
    LogsCmd -->|"creates/deletes"| LogsOffFlag
    
    KeysJSON -->|"read by"| GetKey
    AliasesJSON -->|"read by"| GetModel
    DefaultModelTXT -->|"read by"| GetModel
    ModelOptionsJSON -->|"merged into prompt"| GetModel
    LogsOffFlag -->|"checked by"| LogsOn
```

**Configuration Command Groups and Code Entities**

Sources: [llm/cli.py:306-338](), [tests/test_keys.py:12-43]()

## API Key Management (`llm keys`)

The `llm keys` command group manages provider API credentials stored in `keys.json` with restricted file permissions (mode `600` on Unix systems) [tests/test_keys.py:37]().

### Setting and Getting Keys
- **Set Key**: `llm keys set <key-name>` prompts interactively for the credential value and writes it to `keys.json` [tests/test_keys.py:33-42]().
- **Get Key**: `llm keys get <key-name>` retrieves and outputs the stored credential value [tests/test_keys.py:50-54]().
- **List Keys**: `llm keys list` or `llm keys` lists all configured key identifiers [tests/test_keys.py:57-67]().
- **Path**: `llm keys path` outputs the absolute path to `keys.json` [tests/test_keys.py:17-23]().

```mermaid
graph TD
    PromptExec["Model Execution<br/>llm.Model.prompt()"]
    CheckKeyOption{"--key option<br/>provided?"}
    IsKeyInJSON{"Key name in<br/>keys.json?"}
    UseKeyValue["Use literal<br/>--key value"]
    LoadFromJSON["Load from<br/>keys.json"]
    CheckEnv{"Environment<br/>variable set?"}
    UseEnv["Use Environment Variable<br/>e.g. OPENAI_API_KEY"]
    Error["Raise Key Error"]
    
    PromptExec --> CheckKeyOption
    CheckKeyOption -->|"Yes"| IsKeyInJSON
    CheckKeyOption -->|"No"| LoadFromJSON
    IsKeyInJSON -->|"Yes"| LoadFromJSON
    IsKeyInJSON -->|"No"| UseKeyValue
    LoadFromJSON -->|"Found"| UseEnv
    LoadFromJSON -->|"Not found"| CheckEnv
    CheckEnv -->|"Yes"| UseEnv
    CheckEnv -->|"No"| Error
```

**API Key Resolution Sequence**

Sources: [llm/cli.py:462](), [tests/test_keys.py:72-126]()

## Model Alias Management (`llm aliases`)

Model aliases provide shorthand identifiers for models and embedding models, stored in `aliases.json` [docs/aliases.md:1-102]().

### Commands
- **List**: `llm aliases list` or `llm aliases` displays registered aliases alongside their target model IDs [tests/test_aliases.py:30-52](). Pass `--json` for machine-readable output [docs/aliases.md:48-62]().
- **Set**: `llm aliases set <alias> <model-id>` maps an alias to a model [docs/aliases.md:66-70](). Alternatively, use `-q <query>` to target the first matching model [docs/aliases.md:71-74]().
- **Remove**: `llm aliases remove <alias>` deletes an entry from `aliases.json` [docs/aliases.md:94-98]().
- **Path**: `llm aliases path` prints the storage path of `aliases.json` [docs/aliases.md:104-108]().

Sources: [docs/aliases.md:1-113](), [tests/test_aliases.py:1-138]()

## Default Model Configuration and Options

### Default Model (`llm models default`)
The `llm models default` command sets or displays the fallback model used when `-m` is omitted [docs/openai-models.md:82](). The selection is persisted to `default_model.txt`.
- **View**: Run `llm models default` with no arguments.
- **Set**: Run `llm models default <model-id-or-alias>`.

### Model Options (`llm models options`)
Model-specific default options (such as `temperature` or `max_tokens`) are managed via `llm models options` and stored in `model_options.json`.
- **Set**: `llm models options set <model-id> <option> <value>` [tests/conftest.py:84-88]()
- **Clear**: `llm models options clear <model-id>`
- **List**: `llm models options`

Sources: [tests/conftest.py:84-88](), [docs/openai-models.md:91]()

## Logging Control (`llm logs`)

Logging can be toggled via the `llm logs` command group:
- **Off**: `llm logs off` creates a `logs-off` marker file in the user directory, suppressing automatic prompt logging [tests/test_chat.py:165-190]().
- **On**: `llm logs on` removes the marker file.
- **Status**: `llm logs status` reports whether logging is active.

Sources: [tests/test_chat.py:140-190]()

---

# Page: Complete Command Reference

# Complete Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/help.md](docs/help.md)
- [llm/cli.py](llm/cli.py)

</details>



This page provides a comprehensive reference of all CLI commands, subcommands, options, and flags available in the LLM tool. Each command is documented with its purpose, syntax, available options, and behavior.

For conceptual explanations and usage examples, see [Basic Usage and Commands](#2.1). For interactive chat-specific features, see [Interactive Chat Interface](#2.2). For configuration management workflows, see [Configuration Management](#2.3).

## Command Structure Overview

The LLM CLI is organized around a root click group using `DefaultGroup` (`llm/cli.py`), routing un-subcommanded text directly to the `prompt` command.

Title: CLI Command Hierarchy and Code Routing
```mermaid
graph TB
    cli["click.group() 'cli'<br/>llm/cli.py:306"]
    
    cli --> default_group["DefaultGroup 'prompt'<br/>llm/cli.py:321"]
    
    default_group --> prompt["prompt* (default)<br/>llm/cli.py:340"]
    default_group --> chat["chat<br/>llm/cli.py:926"]
    default_group --> keys["keys<br/>llm/cli.py:1273"]
    default_group --> logs["logs<br/>llm/cli.py:1358"]
    default_group --> models["models<br/>llm/cli.py:2209"]
    default_group --> templates["templates<br/>llm/cli.py:2331"]
    default_group --> schemas["schemas<br/>llm/cli.py:2422"]
    default_group --> tools["tools<br/>llm/cli.py:2564"]
    default_group --> aliases["aliases<br/>llm/cli.py:2681"]
    default_group --> fragments["fragments<br/>llm/cli.py:2779"]
    default_group --> plugins["plugins<br/>llm/cli.py:3049"]
    default_group --> install["install<br/>llm/cli.py:3078"]
    default_group --> uninstall["uninstall<br/>llm/cli.py:3115"]
    default_group --> embed["embed<br/>llm/cli.py:3216"]
    default_group --> embed_multi["embed-multi<br/>llm/cli.py:3366"]
    default_group --> similar["similar<br/>llm/cli.py:3605"]
    default_group --> embed_models["embed-models<br/>llm/cli.py:3708"]
    default_group --> collections["collections<br/>llm/cli.py:3776"]
    default_group --> openai["openai<br/>llm/cli.py:3146"]
    
    keys --> keys_list["list* (default)<br/>llm/cli.py:1282"]
    keys --> keys_set["set<br/>llm/cli.py:1322"]
    keys --> keys_get["get<br/>llm/cli.py:1301"]
    keys --> keys_path["path<br/>llm/cli.py:1295"]
    
    logs --> logs_list["list* (default)<br/>llm/cli.py:1472"]
    logs --> logs_status["status<br/>llm/cli.py:1364"]
    logs --> logs_path["path<br/>llm/cli.py:1358"]
    logs --> logs_on["on<br/>llm/cli.py:1401"]
    logs --> logs_off["off<br/>llm/cli.py:1409"]
    logs --> logs_backup["backup<br/>llm/cli.py:1385"]
    
    models --> models_list["list* (default)<br/>llm/cli.py:2209"]
    models --> models_default["default<br/>llm/cli.py:2307"]
    models --> models_options["options<br/>llm/cli.py:2856"]
    
    models_options --> mo_list["list* (default)<br/>llm/cli.py:2900"]
    models_options --> mo_show["show<br/>llm/cli.py:2925"]
    models_options --> mo_set["set<br/>llm/cli.py:2944"]
    models_options --> mo_clear["clear<br/>llm/cli.py:3000"]
    
    templates --> templates_list["list* (default)<br/>llm/cli.py:2331"]
    templates --> templates_show["show<br/>llm/cli.py:2362"]
    templates --> templates_edit["edit<br/>llm/cli.py:2379"]
    templates --> templates_path["path<br/>llm/cli.py:2392"]
    templates --> templates_loaders["loaders<br/>llm/cli.py:2398"]
    
    schemas --> schemas_list["list* (default)<br/>llm/cli.py:2422"]
    schemas --> schemas_show["show<br/>llm/cli.py:2509"]
    schemas --> schemas_dsl["dsl<br/>llm/cli.py:2541"]
    
    tools --> tools_list["list* (default)<br/>llm/cli.py:2564"]
    
    aliases --> aliases_list["list* (default)<br/>llm/cli.py:2681"]
    aliases --> aliases_set["set<br/>llm/cli.py:2707"]
    aliases --> aliases_remove["remove<br/>llm/cli.py:2756"]
    aliases --> aliases_path["path<br/>llm/cli.py:2773"]
    
    fragments --> fragments_list["list* (default)<br/>llm/cli.py:2792"]
    fragments --> fragments_set["set<br/>llm/cli.py:2828"]
    fragments --> fragments_show["show<br/>llm/cli.py:2860"]
    fragments --> fragments_remove["remove<br/>llm/cli.py:2878"]
    fragments --> fragments_loaders["loaders<br/>llm/cli.py:2893"]
    
    embed_models --> em_list["list* (default)<br/>llm/cli.py:3708"]
    embed_models --> em_default["default<br/>llm/cli.py:3741"]
    
    collections --> collections_list["list* (default)<br/>llm/cli.py:3776"]
    collections --> collections_path["path<br/>llm/cli.py:3825"]
    collections --> collections_delete["delete<br/>llm/cli.py:3830"]
    
    openai --> openai_models["models<br/>llm/cli.py:3146"]
```
Sources: [llm/cli.py:306-338](), [docs/help.md:1-1085]()

## Global Options

These options are available on the root `llm` command.

| Option | Description |
|--------|-------------|
| `--version` | Show the version and exit |
| `-h, --help` | Show help message and exit |

Sources: [llm/cli.py:306-313]()

## Core Execution Commands

### llm prompt

The default command for executing prompts against language models. Can be invoked as `llm prompt` or simply `llm`.

Title: Prompt Execution Data Flow and Code Mapping
```mermaid
graph LR
    input["User Input"]
    
    input --> prompt_arg["PROMPT argument"]
    input --> stdin["stdin (if not TTY)"]
    
    prompt_arg --> assembly["Prompt Assembly<br/>llm/cli.py:prompt"]
    stdin --> assembly
    
    assembly --> fragments["-f fragments"]
    assembly --> system["-s system"]
    assembly --> template["-t template"]
    assembly --> attachments["-a attachments"]
    
    fragments --> resolve["ensure_fragment()<br/>llm/utils.py:76"]
    system --> resolve
    template --> load_template["Template<br/>llm/models.py"]
    attachments --> resolve_attachment["Attachment<br/>llm/models.py"]
    
    resolve --> model_prompt["Model.prompt()<br/>llm/models.py"]
    load_template --> model_prompt
    resolve_attachment --> model_prompt
    
    model_prompt --> stream{stream?}
    stream -->|yes| stream_output["display_stream_events()<br/>llm/cli.py:103"]
    stream -->|no| output_text["Output full text"]
    
    stream_output --> log_check{logging enabled?}
    output_text --> log_check
    
    log_check -->|yes| log_to_db["LogStore.log_response()<br/>llm/logs.py"]
    log_check -->|no| done["Done"]
    log_to_db --> done
```
Sources: [llm/cli.py:340-924]()

#### Prompt Input Options

| Option | Type | Description |
|--------|------|-------------|
| `PROMPT` | Argument | The prompt text (positional, optional) |
| `-s, --system` | Text | System prompt to prepend |
| `-f, --fragment` | Text (multiple) | Fragment references (alias, URL, hash, path) |
| `--sf, --system-fragment` | Text (multiple) | Fragments for system prompt |
| `-t, --template` | Text | Template name to use |
| `-p, --param` | Text pairs (multiple) | Template parameter key-value pairs |
| `-a, --attachment` | Attachment (multiple) | File path, URL, or `-` for stdin |
| `--at, --attachment-type` | Text pair (multiple) | Path/URL with explicit mimetype |

Sources: [llm/cli.py:341-444]()

#### Model Selection Options

| Option | Type | Environment Variable | Description |
|--------|------|---------------------|-------------|
| `-m, --model` | Text | `LLM_MODEL` | Model ID or alias to use |
| `-q, --query` | Text (multiple) | - | Match model by query strings |
| `--key` | Text | - | API key to use (overrides stored key) |
| `--async` | Flag | - | Use async execution |

Sources: [llm/cli.py:343-464]()

#### Model Configuration Options

| Option | Type | Description |
|--------|------|-------------|
| `-o, --option` | Text pair (multiple) | Model-specific options (e.g., temperature, max_tokens) |
| `--no-stream` | Flag | Disable streaming output |

Sources: [llm/cli.py:411-417](), [llm/cli.py:445]()

#### Tool Execution Options

| Option | Type | Environment Variable | Description |
|--------|------|---------------------|-------------|
| `-T, --tool` | Text (multiple) | - | Tool name to make available |
| `--functions` | Text (multiple) | - | Python code or file path defining functions to register as tools |
| `--td, --tools-debug` | Flag | `LLM_TOOLS_DEBUG` | Show detailed tool execution info |
| `--ta, --tools-approve` | Flag | - | Require manual approval for each tool call |
| `--cl, --chain-limit` | Integer | - | Max tool call iterations (default: 5, 0 = unlimited) |

Sources: [llm/cli.py:374-409]()

#### Structured Output Options

| Option | Type | Description |
|--------|------|-------------|
| `--schema` | Text | JSON schema, filepath, or schema ID |
| `--schema-multi` | Text | Schema for array of results |

Sources: [llm/cli.py:418-422]()

#### Conversation Options

| Option | Type | Description |
|--------|------|-------------|
| `-c, --continue` | Flag | Continue most recent conversation |
| `--cid, --conversation` | Text | Continue specific conversation by ID |

Sources: [llm/cli.py:449-461]()

#### Logging Options

| Option | Type | Description |
|--------|------|-------------|
| `-d, --database` | File path | Custom log database path |
| `-n, --no-log` | Flag | Disable logging for this prompt |
| `--log` | Flag | Force logging even if globally disabled |

Sources: [llm/cli.py:345-350](), [llm/cli.py:446-447]()

#### Output Options

| Option | Type | Description |
|--------|------|-------------|
| `-u, --usage` | Flag | Show token usage after response |
| `-x, --extract` | Flag | Extract first fenced code block |
| `--xl, --extract-last` | Flag | Extract last fenced code block |

Sources: [llm/cli.py:465-473]()

#### Template Saving

| Option | Type | Description |
|--------|------|-------------|
| `--save` | Text | Save current configuration as template with this name |

Sources: [llm/cli.py:463](), [llm/cli.py:591-667]()

### llm chat

Interactive chat session with a model. Maintains conversation state across multiple turns. Implemented via `_run_chat` in `llm/cli.py`.

#### Chat-Specific Input Commands

Within a chat session, special commands are available:

| Command | Description |
|---------|-------------|
| `exit` or `quit` | Exit the chat session |
| `!multi` | Enter multi-line mode (end with `!end`) |
| `!multi token` | Multi-line mode with custom end token `!end token` |
| `!end` | Complete multi-line input |
| `!edit` | Open `$EDITOR` to compose prompt |
| `!fragment <ref> [<ref>...]` | Insert fragments into current message |

Sources: [llm/cli.py:1149-1154](), [llm/cli.py:1172-1195]()

#### Chat Options

All prompt options are supported except:
- `--save` (not allowed in chat)
- `--continue` / `--cid` (used at session start only)
- `--async` (not supported in chat)
- `-a, --attachment` (not available, use `!fragment` for attachments)
- Schema options (not supported in chat)
- Extract options (not supported in chat)

Sources: [llm/cli.py:926-1239]()

## Configuration Commands

### llm keys

Manage API keys stored in `keys.json`.

Title: API Key Storage and Retrieval Flow
```mermaid
graph TB
    keys_json[("keys.json<br/>(user_dir)")]
    
    keys_set["llm keys set NAME<br/>llm/cli.py:1322"] --> write["Write encrypted/stored key"]
    keys_get["llm keys get NAME<br/>llm/cli.py:1301"] --> read["Read key value"]
    keys_list["llm keys list<br/>llm/cli.py:1282"] --> list_keys["List key names"]
    keys_path["llm keys path<br/>llm/cli.py:1295"] --> show_path["Show file path"]
    
    write --> keys_json
    read --> keys_json
    list_keys --> keys_json
    show_path -.points to.-> keys_json
```
Sources: [llm/cli.py:1273-1347]()

#### llm keys set

Save an API key.

**Syntax:** `llm keys set NAME [--value TEXT]`

| Option | Description |
|--------|-------------|
| `--value` | Provide key value (otherwise prompts with hidden input) |

Sources: [llm/cli.py:1322-1347]()

#### llm keys get

Retrieve an API key value.

**Syntax:** `llm keys get NAME`

Useful for exporting to environment variables:
```bash
export OPENAI_API_KEY=$(llm keys get openai)
```

Sources: [llm/cli.py:1301-1320]()

#### llm keys list

List all stored key names (not values).

**Syntax:** `llm keys list`

Sources: [llm/cli.py:1282-1293]()

#### llm keys path

Show path to `keys.json` file.

**Syntax:** `llm keys path`

Sources: [llm/cli.py:1295-1299]()

### llm aliases

Manage model aliases stored in `aliases.json`.

#### llm aliases set

Create or update an alias.

**Syntax:** `llm aliases set ALIAS [MODEL_ID] [-q QUERY...]`

Two modes:
1. Direct: `llm aliases set mini gpt-4o-mini`
2. Query-based: `llm aliases set mini -q 4o -q mini` (uses first matching model)

Sources: [llm/cli.py:2707-2754]()

#### llm aliases remove

Delete an alias.

**Syntax:** `llm aliases remove ALIAS`

Sources: [llm/cli.py:2756-2771]()

#### llm aliases list

List all aliases.

**Syntax:** `llm aliases list [--json]`

| Option | Description |
|--------|-------------|
| `--json` | Output as JSON object |

Sources: [llm/cli.py:2681-2705]()

#### llm aliases path

Show path to `aliases.json` file.

**Syntax:** `llm aliases path`

Sources: [llm/cli.py:2773-2777]()

### llm models

Model discovery and configuration.

#### llm models list

List available models with filtering.

**Syntax:** `llm models list [OPTIONS]`

| Option | Description |
|--------|-------------|
| `--options` | Show model options and features |
| `--async` | List only async-capable models |
| `--schemas` | List only schema-capable models |
| `--tools` | List only tool-capable models |
| `-q, --query` | Filter by query strings (multiple allowed) |
| `-m, --model` | Show specific model IDs |

Sources: [llm/cli.py:2209-2305]()

#### llm models default

Get or set the default model.

**Syntax:** 
- Get: `llm models default`
- Set: `llm models default MODEL_ID`

Sources: [llm/cli.py:2307-2320]()

#### llm models options

Manage default options for models stored in `model_options.json`.

Title: Model Options Storage Flow
```mermaid
graph LR
    model_options[("model_options.json")]
    
    set["llm models options set MODEL KEY VALUE<br/>llm/cli.py:2944"]
    show["llm models options show MODEL<br/>llm/cli.py:2925"]
    clear["llm models options clear MODEL [KEY]<br/>llm/cli.py:3000"]
    list["llm models options list<br/>llm/cli.py:2900"]
    
    set --> write["Write option"]
    clear --> delete["Delete option(s)"]
    show --> read1["Read model options"]
    list --> read2["Read all options"]
    
    write --> model_options
    delete --> model_options
    read1 --> model_options
    read2 --> model_options
```
Sources: [llm/cli.py:2856-3047]()

##### llm models options set

**Syntax:** `llm models options set MODEL KEY VALUE`

Example: `llm models options set gpt-4o temperature 0.5`

Sources: [llm/cli.py:2944-2998]()

##### llm models options show

**Syntax:** `llm models options show MODEL`

Sources: [llm/cli.py:2925-2942]()

##### llm models options clear

**Syntax:** 
- Clear all: `llm models options clear MODEL`
- Clear one: `llm models options clear MODEL KEY`

Sources: [llm/cli.py:3000-3047]()

##### llm models options list

**Syntax:** `llm models options list`

Sources: [llm/cli.py:2900-2923]()

### llm logs

Control logging behavior and access logs database.

#### llm logs on

Enable logging for all prompts.

**Syntax:** `llm logs on`

Removes `logs-off` file from user directory.

Sources: [llm/cli.py:1401-1407]()

#### llm logs off

Disable logging for all prompts.

**Syntax:** `llm logs off`

Creates `logs-off` file in user directory.

Sources: [llm/cli.py:1409-1414]()

#### llm logs status

Show logging status and database statistics.

**Syntax:** `llm logs status`

Output includes:
- Logging enabled/disabled status
- Database path
- Number of conversations
- Number of responses
- Database file size

Sources: [llm/cli.py:1364-1383]()

#### llm logs path

Show path to `logs.db` file.

**Syntax:** `llm logs path`

Sources: [llm/cli.py:1358-1362]()

#### llm logs backup

Backup logs database.

**Syntax:** `llm logs backup PATH`

Uses SQLite `VACUUM INTO` for compact backup.

Sources: [llm/cli.py:1385-1399]()

## Data Query Commands

### llm logs list

Query and display logged prompts and responses.

Title: Logs Query and Filtering Pipeline
```mermaid
graph TB
    filters["Filter Options<br/>llm/cli.py:1473"]
    
    filters --> model["-m model filter"]
    filters --> query["-q search query"]
    filters --> fragment["-f fragment filter"]
    filters --> tool["-T tool filter"]
    filters --> schema["--schema filter"]
    filters --> conversation["--cid conversation filter"]
    filters --> id_filters["--id-gt, --id-gte"]
    
    model --> sql["SQL Query Construction"]
    query --> fts["FTS Search"]
    fragment --> exists_clause["EXISTS subquery"]
    tool --> tool_exists["Tool results EXISTS"]
    schema --> schema_id["Schema ID match"]
    conversation --> conv_id["Conversation ID match"]
    id_filters --> id_compare["ID comparison"]
    
    fts --> sql
    exists_clause --> sql
    tool_exists --> sql
    schema_id --> sql
    conv_id --> sql
    id_compare --> sql
    
    sql --> results["Query Results"]
    results --> format["Output Formatting<br/>llm/cli.py:1520"]
    
    format --> json_output["--json: JSON array"]
    format --> short_output["-s: YAML summary"]
    format --> markdown["Markdown (default)"]
    format --> data_output["--data: Extracted JSON"]
    format --> response_output["-r: Response text only"]
```
Sources: [llm/cli.py:1472-2190]()

#### Filtering Options

| Option | Type | Description |
|--------|------|-------------|
| `-n, --count` | Integer | Number of results (default: 3, 0 = all) |
| `-d, --database` | File path | Custom log database |
| `-m, --model` | Text | Filter by model ID or alias |
| `-q, --query` | Text | Full-text search query |
| `-f, --fragment` | Text (multiple) | Filter by fragments used |
| `-T, --tool` | Text (multiple) | Filter by tool usage |
| `--tools` | Flag | Filter for any tool usage |
| `--schema` | Text | Filter by schema |
| `--schema-multi` | Text | Filter by multi-result schema |
| `-c, --current` | Flag | Show current conversation |
| `--cid, --conversation` | Text | Show specific conversation |
| `--id-gt` | Text | IDs greater than value |
| `--id-gte` | Text | IDs greater than or equal to value |

Sources: [llm/cli.py:1473-1567]()

#### Output Options

| Option | Description |
|--------|-------------|
| `--json` | Output as JSON array |
| `-s, --short` | Compact YAML format with truncated text |
| `-t, --truncate` | Truncate long strings |
| `-u, --usage` | Include token usage statistics |
| `-e, --expand` | Expand fragments to show full content |
| `-r, --response` | Output only last response text |
| `-x, --extract` | Extract first fenced code block |
| `--xl, --extract-last` | Extract last fenced code block |
| `--data` | Output newline-delimited JSON from schema responses |
| `--data-array` | Output JSON array from schema responses |
| `--data-key` | Extract array from this key in JSON response |
| `--data-ids` | Add response/conversation IDs to extracted objects |
| `-l, --latest` | Return latest results (for searches) |

Sources: [llm/cli.py:1520-1600]()

### llm schemas

Manage JSON schemas stored in the database.

#### llm schemas list

List all stored schemas with usage statistics.

**Syntax:** `llm schemas list [OPTIONS]`

| Option | Description |
|--------|-------------|
| `-d, --database` | Custom log database path |
| `-q, --query` | Filter schemas by content search |
| `--full` | Show complete schema JSON |
| `--json` | Output as JSON |
| `--nl` | Output as newline-delimited JSON |

Sources: [llm/cli.py:2422-2507]()

#### llm schemas show

Display a specific schema by ID.

**Syntax:** `llm schemas show SCHEMA_ID [-d DATABASE]`

Sources: [llm/cli.py:2509-2539]()

#### llm schemas dsl

Convert schema DSL to JSON schema.

**Syntax:** `llm schemas dsl INPUT [--multi]`

Example: `llm schemas dsl 'name, age int, bio: their biography'`

| Option | Description |
|--------|-------------|
| `--multi` | Wrap schema in array structure |

Sources: [llm/cli.py:2541-2553]()

### llm fragments

Manage reusable text fragments stored in the database.

Title: Fragment Storage and Alias Architecture
```mermaid
graph TB
    fragments_table[("fragments table")]
    aliases_table[("fragment_aliases table")]
    
    set["llm fragments set ALIAS FRAGMENT<br/>llm/cli.py:2828"]
    show["llm fragments show ALIAS_OR_HASH<br/>llm/cli.py:2860"]
    remove["llm fragments remove ALIAS<br/>llm/cli.py:2878"]
    list["llm fragments list<br/>llm/cli.py:2792"]
    
    set --> ensure["ensure_fragment()<br/>llm/utils.py:76"]
    ensure --> store["Store content"]
    ensure --> alias["Create alias"]
    
    store --> fragments_table
    alias --> aliases_table
    
    show --> lookup["Lookup by alias/hash"]
    remove --> delete_alias["Delete alias (keep fragment)"]
    list --> query["Query fragments"]
    
    lookup --> fragments_table
    lookup --> aliases_table
    delete_alias --> aliases_table
    query --> fragments_table
    query --> aliases_table
```
Sources: [llm/cli.py:2779-2902]()

#### llm fragments set

Create an alias for a fragment.

**Syntax:** `llm fragments set ALIAS FRAGMENT`

`FRAGMENT` can be:
- File path
- URL (http/https)
- `-` (stdin)
- Existing hash

Sources: [llm/cli.py:2828-2858]()

#### llm fragments show

Display fragment content.

**Syntax:** `llm fragments show ALIAS_OR_HASH`

Sources: [llm/cli.py:2860-2876]()

#### llm fragments remove

Remove a fragment alias (content remains in database).

**Syntax:** `llm fragments remove ALIAS`

Sources: [llm/cli.py:2878-2891]()

#### llm fragments list

List all fragments with optional filtering.

**Syntax:** `llm fragments list [OPTIONS]`

| Option | Description |
|--------|-------------|
| `-q, --query` | Filter by content or metadata |
| `--aliases` | Show only fragments with aliases |
| `--json` | Output as JSON |

Sources: [llm/cli.py:2792-2853]()

#### llm fragments loaders

Show plugin-registered fragment loaders.

**Syntax:** `llm fragments loaders`

Sources: [llm/cli.py:2893-2902]()

### llm templates

Manage prompt templates stored in `templates/` directory.

#### llm templates list

List available templates with preview.

**Syntax:** `llm templates list`

Sources: [llm/cli.py:2331-2360]()

#### llm templates show

Display complete template definition.

**Syntax:** `llm templates show NAME`

Sources: [llm/cli.py:2362-2377]()

#### llm templates edit

Edit template in `$EDITOR`.

**Syntax:** `llm templates edit NAME`

Creates template if it doesn't exist.

Sources: [llm/cli.py:2379-2390]()

#### llm templates path

Show path to templates directory.

**Syntax:** `llm templates path`

Sources: [llm/cli.py:2392-2396]()

#### llm templates loaders

Show plugin-registered template loaders.

**Syntax:** `llm templates loaders`

Sources: [llm/cli.py:2398-2411]()

## Tool Management Commands

### llm tools list

List available tools and toolboxes.

**Syntax:** `llm tools list [TOOL_DEFS...] [OPTIONS]`

| Option | Description |
|--------|-------------|
| `--json` | Output as JSON with full schema details |
| `--functions` | Include tools from Python code/files |

Without arguments, lists plugin-registered tools. With `TOOL_DEFS`, shows specific tools (useful for inspecting `-T` arguments).

Sources: [llm/cli.py:2564-2670]()

## Embedding Commands

### llm embed

Generate and optionally store embeddings for text or binary data.

Title: Embedding Generation and Storage Flow
```mermaid
graph LR
    input["Input"]
    
    input --> file["-i file path"]
    input --> content["-c content text"]
    input --> stdin_["stdin (default)"]
    
    file --> binary_check{--binary?}
    stdin_ --> binary_check
    content --> text_input["Text Input"]
    
    binary_check -->|yes| binary_data["Binary Data"]
    binary_check -->|no| text_input
    
    text_input --> model["Embedding Model"]
    binary_data --> model
    
    model --> store_check{COLLECTION provided?}
    
    store_check -->|yes| store["Store in collection"]
    store_check -->|no| output["Output to stdout"]
    
    store --> embeddings_db[("embeddings.db")]
    
    output --> json["-f json"]
    output --> blob["-f blob"]
    output --> base64["-f base64"]
    output --> hex["-f hex"]
```
Sources: [llm/cli.py:3216-3364]()

**Syntax:** 
- Store: `llm embed COLLECTION ID [OPTIONS]`
- Output: `llm embed [OPTIONS]`

| Option | Description |
|--------|-------------|
| `-i, --input` | Input file path |
| `-c, --content` | Content string |
| `-m, --model` | Embedding model to use |
| `--store` | Store text content in database |
| `-d, --database` | Custom embeddings database |
| `--binary` | Treat input as binary data |
| `--metadata` | JSON object metadata to store |
| `-f, --format` | Output format: json, blob, base64, hex |

Sources: [llm/cli.py:3216-3364]()

### llm embed-multi

Batch embed multiple items into a collection.

**Syntax:** `llm embed-multi COLLECTION [INPUT_PATH] [OPTIONS]`

Three input modes:

#### 1. File Input (CSV/TSV/JSON/JSONL)

```bash
llm embed-multi docs input.csv
llm embed-multi docs input.json --format json
cat data.jsonl | llm embed-multi docs -
```

| Option | Description |
|--------|-------------|
| `--format` | json, csv, tsv, nl (auto-detected if not specified) |

Sources: [llm/cli.py:3366-3603]()

#### 2. SQL Query Input

```bash
llm embed-multi docs --sql "SELECT id, content FROM articles"
llm embed-multi docs --attach blog blog.db --sql "SELECT id, text FROM blog.posts"
```

| Option | Description |
|--------|-------------|
| `--sql` | SQL query (first column = ID, rest = content) |
| `--attach` | Attach additional database (alias, path pairs) |

Sources: [llm/cli.py:3516-3524]()

#### 3. File System Input

```bash
llm embed-multi docs --files docs '**/*.md'
llm embed-multi images --files photos '*.jpg' --binary
```

| Option | Description |
|--------|-------------|
| `--files` | Directory and glob pattern pairs |
| `--encoding` | Encodings to try (multiple allowed) |
| `--binary` | Treat files as binary |

Sources: [llm/cli.py:3494-3509]()

#### Common Options

| Option | Description |
|--------|-------------|
| `-m, --model` | Embedding model to use |
| `--batch-size` | Embeddings per batch |
| `--prefix` | Prefix for all IDs |
| `--prepend` | Text to prepend to content |
| `--store` | Store content in database |
| `-d, --database` | Custom embeddings database |

Sources: [llm/cli.py:3366-3603]()

### llm similar

Find similar items using cosine similarity.

**Syntax:** 
- By ID: `llm similar COLLECTION ID [OPTIONS]`
- By content: `llm similar COLLECTION -c "content" [OPTIONS]`

| Option | Description |
|--------|-------------|
| `-i, --input` | Input file for comparison |
| `-c, --content` | Content string for comparison |
| `--binary` | Treat input as binary |
| `-n, --number` | Number of results (default: 10) |
| `-p, --plain` | Plain text output format |
| `-d, --database` | Custom embeddings database |
| `--prefix` | Filter to IDs with this prefix |

Sources: [llm/cli.py:3605-3706]()

### llm embed-models

Manage embedding models.

#### llm embed-models list

List available embedding models.

**Syntax:** `llm embed-models list [-q QUERY]`

Sources: [llm/cli.py:3708-3739]()

#### llm embed-models default

Get or set default embedding model.

**Syntax:**
- Get: `llm embed-models default`
- Set: `llm embed-models default MODEL`
- Clear: `llm embed-models default --remove-default`

Sources: [llm/cli.py:3741-3774]()

### llm collections

Manage embedding collections.

#### llm collections list

List all collections with statistics.

**Syntax:** `llm collections list [-d DATABASE] [--json]`

Sources: [llm/cli.py:3776-3823]()

#### llm collections path

Show path to embeddings database.

**Syntax:** `llm collections path`

Sources: [llm/cli.py:3825-3828]()

#### llm collections delete

Delete a collection and all its embeddings.

**Syntax:** `llm collections delete COLLECTION [-d DATABASE]`

Sources: [llm/cli.py:3830-3850]()

## Plugin Management Commands

### llm plugins

List installed plugins.

**Syntax:** `llm plugins [OPTIONS]`

| Option | Description |
|--------|-------------|
| `--all` | Include built-in default plugins |
| `--hook` | Filter for plugins implementing specific hook |

Sources: [llm/cli.py:3049-3076]()

### llm install

Install Python packages into the LLM environment.

**Syntax:** `llm install [PACKAGES...] [OPTIONS]`

| Option | Description |
|--------|-------------|
| `-U, --upgrade` | Upgrade to latest version |
| `-e, --editable` | Install in editable mode from path |
| `--force-reinstall` | Reinstall even if up-to-date |
| `--no-cache-dir` | Disable pip cache |
| `--pre` | Include pre-release versions |

Sources: [llm/cli.py:3078-3113]()

### llm uninstall

Uninstall packages from the LLM environment.

**Syntax:** `llm uninstall PACKAGES... [-y]`

| Option | Description |
|--------|-------------|
| `-y, --yes` | Skip confirmation prompt |

Sources: [llm/cli.py:3115-3144]()

## Special Commands

### llm openai models

List models available from your OpenAI API account.

**Syntax:** `llm openai models [OPTIONS]`

| Option | Description |
|--------|-------------|
| `--json` | Output as JSON |
| `--key` | OpenAI API key to use |

Sources: [llm/cli.py:3146-3187]()

## Option Value Types Reference

### Attachment Types

Used by `-a, --attachment` and `--at, --attachment-type`:

- **File path**: `image.jpg`
- **URL**: `https://example.com/image.jpg`
- **Stdin**: `-`

With explicit mimetype: `--at image.jpg image/jpeg`

Sources: [llm/cli.py:207-280]()

### Fragment References

Used by `-f, --fragment` and `--sf, --system-fragment`:

- **Alias**: `mydocs` (user-defined name)
- **Hash**: `abc123...` (fragment content hash)
- **File path**: `./document.txt`
- **URL**: `https://example.com/doc.txt`
- **Plugin loader**: `docs:package_name` (requires plugin)
- **Stdin**: `-`

Sources: [llm/cli.py:97-165]()

### Template References

Used by `-t, --template`:

- **Name**: `summary` (loads from `templates/summary.yaml`)
- **File path**: `./my-template.yaml`
- **URL**: `https://example.com/template.yaml`
- **Plugin loader**: `gh:user/repo/template.yaml`

Sources: [llm/cli.py:669-723]()

### Schema References

Used by `--schema`:

- **JSON object**: `'{"type": "object", "properties": {...}}'`
- **DSL**: `'name, age int, bio: their biography'`
- **File path**: `./schema.json`
- **Schema ID**: `abc123...` (from database)

Sources: [llm/cli.py:556-561]()

### Model Options

Used by `-o, --option`:

Options are model-specific. Common options include:

| Option | Type | Description |
|--------|------|-------------|
| `temperature` | Float | Randomness (0.0-2.0) |
| `max_tokens` | Integer | Maximum tokens to generate |
| `top_p` | Float | Nucleus sampling threshold |
| `frequency_penalty` | Float | Repetition penalty (-2.0 to 2.0) |
| `presence_penalty` | Float | Topic diversity penalty (-2.0 to 2.0) |
| `seed` | Integer | Deterministic sampling seed |

Example: `-o temperature 0.7 -o max_tokens 1000`

Use `llm models list --options` to see model-specific options.

Sources: [llm/cli.py:764-780]()

## Environment Variables

| Variable | Used By | Description |
|----------|---------|-------------|
| `LLM_MODEL` | `-m, --model` | Default model to use |
| `LLM_TOOLS_DEBUG` | `--tools-debug` | Enable tool debugging |
| `LLM_USER_PATH` | All commands | Override user directory location |
| `LLM_RAISE_ERRORS` | All commands | Raise exceptions instead of showing messages |

Sources: [llm/cli.py:343](), [llm/cli.py:393](), [llm/cli.py:895-898]()

## Command Line Parsing Flow

Title: Click Execution and Error Handling Flow
```mermaid
graph TB
    cli_entry["CLI Entry Point<br/>@click.group()<br/>llm/cli.py:306"]
    
    cli_entry --> default_group["DefaultGroup<br/>default='prompt'<br/>llm/cli.py:321"]
    
    default_group --> command_selection{Command<br/>specified?}
    
    command_selection -->|No| prompt_cmd["Run 'prompt' command<br/>llm/cli.py:340"]
    command_selection -->|Yes| other_cmd["Run specified command"]
    
    prompt_cmd --> parse_options["Parse options"]
    other_cmd --> parse_options
    
    parse_options --> validate["Validate options"]
    validate --> load_plugins["load_plugins()<br/>llm/plugins.py:74"]
    load_plugins --> migrate_db["migrate()<br/>llm/migrations.py:73"]
    migrate_db --> execute["Execute command logic"]
    
    execute --> handle_errors{Exception?}
    
    handle_errors -->|ValueError,<br/>NotImplementedError| click_exception["click.ClickException"]
    handle_errors -->|Other| check_test{In test or<br/>LLM_RAISE_ERRORS?}
    handle_errors -->|None| success["Success"]
    
    check_test -->|Yes| raise["Re-raise exception"]
    check_test -->|No| click_exception
    
    click_exception --> error_message["Show error message"]
    success --> output["Output results"]
```
Sources: [llm/cli.py:306-338](), [llm/cli.py:890-899]()

## Database Path Resolution

Title: SQLite Database Path Resolution Pipeline
```mermaid
graph TB
    cmd["Command execution"]
    
    cmd --> db_option{"-d/--database<br/>provided?"}
    
    db_option -->|Yes| use_custom["Use provided path"]
    db_option -->|No| check_env{LLM_USER_PATH<br/>set?}
    
    check_env -->|Yes| env_path["user_path / logs.db"]
    check_env -->|No| default_path["user_dir() / logs.db<br/>llm/cli.py:63"]
    
    use_custom --> ensure["Ensure parent dirs exist"]
    env_path --> ensure
    default_path --> ensure
    
    ensure --> migrate["migrate(db)<br/>llm/migrations.py:73"]
    migrate --> open_db["Open sqlite_utils.Database"]
```
Sources: [llm/cli.py:536-539](), [llm/cli.py:1046-1049]()

---

# Page: Model System

# Model System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llm/models.py](llm/models.py)

</details>



The Model System provides the core abstraction layer for interacting with Large Language Models in LLM. Defined primarily in `llm/models.py`, it establishes consistent base classes, execution pipelines, data structures, and plugin interfaces across diverse local runtimes and remote API providers.

Sources: [llm/models.py:1-213]()

## 3.1. Model Classes and Abstractions

LLM abstracts model interaction through a class hierarchy comprising synchronous and asynchronous base classes (`Model`, `AsyncModel`, `KeyModel`, `AsyncKeyModel`) alongside input/output containers like `Prompt`, `Response`, `AsyncResponse`, `Conversation`, and `ChainResponse` [llm/models.py:327-612, 1003-2002](). These classes manage the complete lifecycle of a prompt execution, streaming, tool dispatch, and conversation history.

For deep technical details on these abstractions and their lifecycle, see [Model Classes and Abstractions](#3.1).

Diagram: "Model Abstraction Code Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SyncModel["SyncModelWithoutKey"]
        AsyncKeyModelConcept["AsyncModelWithAPIKey"]
    end
    subgraph "CodeEntitySpace"
        ModelClass["Model [llm/models.py:1783-1876]"]
        AsyncKeyModelClass["AsyncKeyModel [llm/models.py:1989-2002]"]
    end
    SyncModel --> ModelClass
    AsyncKeyModelConcept --> AsyncKeyModelClass
```
Sources: [llm/models.py:1783-2002]()

## 3.2. OpenAI Integration

The default OpenAI plugin integrates OpenAI's capabilities into LLM, registering popular chat and embedding models. It handles Chat Completions, streaming, server-side tools (`ServerSideTool` [llm/models.py:191-204]()), multi-modal attachments (`Attachment` [llm/models.py:66-143]()), and embeddings, while also powering the `llm openai` command group for provider-specific management.

For comprehensive documentation on the default OpenAI plugin and its features, see [OpenAI Integration](#3.2).

Sources: [llm/models.py:66-204]()

## 3.3. Model Configuration and Aliases

Model configuration allows users to customize model identifiers via aliases, define default options using configuration commands like `llm models options`, and register custom OpenAI-compatible models using configuration files such as `extra-openai-models.yaml`.

For detailed configuration workflows, aliases, and custom model definitions, see [Model Configuration and Aliases](#3.3).

Sources: [llm/models.py:1-213]()

## 3.4. Messages, Parts and Serialization

Recent versions introduce a structured message model defined in `llm/parts.py` and `llm/serialization.py`. This model supports distinct message roles and specialized `Part` subclasses—including text, reasoning, tool calls, tool results, and attachments—along with stream events and robust serialization methods (`to_dict` and `from_dict`).

For detailed documentation on structured messaging, part types, and serialization schemas, see [Messages, Parts and Serialization](#3.4).

Sources: [llm/models.py:1-213]()

---

# Page: Model Classes and Abstractions

# Model Classes and Abstractions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llm/models.py](llm/models.py)
- [tests/test_async.py](tests/test_async.py)

</details>



This document provides a deep technical dive into the core model classes, inheritance hierarchies, response flows, and supporting data structures that constitute the foundation of the LLM system's architecture (`llm/models.py`). It explains how synchronous and asynchronous models, API keys, conversations, prompts, tools, and response execution lifecycles are implemented.

For specific model integrations like OpenAI, see [OpenAI Integration](#3.2). For plugin registration mechanisms, see [Plugin System](#4). For programmatic usage, see [Python API](#7).

## Model Class Hierarchy and Inheritance

The LLM abstraction layer segregates synchronous and asynchronous operations, authorization boundaries (`KeyModel` vs `Model`), and data representation. The inheritance graph connects abstract interfaces (`ABC`) to concrete execution structures.

### Core Model Inheritance Structure

```mermaid
graph TB
    subgraph "Natural Language: Abstract Base Layer"
        _BaseModel["_BaseModel (llm/models.py:1747)"]
        _get_key_mixin["_get_key_mixin (llm/models.py:1713)"]
    end
    
    subgraph "Natural Language: Sync Models"
        _Model["_Model (llm/models.py:1781)"]
        Model["Model (llm/models.py:1866)"]
        KeyModel["KeyModel (llm/models.py:1894)"]
    end
    
    subgraph "Natural Language: Async Models"
        _AsyncModel["_AsyncModel (llm/models.py:1920)"]
        AsyncModel["AsyncModel (llm/models.py:1976)"]
        AsyncKeyModel["AsyncKeyModel (llm/models.py:2008)"]
    end
    
    subgraph "Natural Language: Embedding Models"
        EmbeddingModel["EmbeddingModel (llm/models.py:2038)"]
    end
    
    subgraph "Natural Language: Supporting Containers"
        Options["Options (llm/models.py:1706)"]
        ModelWithAliases["ModelWithAliases (dataclass)"]
        EmbeddingModelWithAliases["EmbeddingModelWithAliases (dataclass)"]
    end
    
    _BaseModel --> _Model
    _BaseModel --> _AsyncModel
    _get_key_mixin --> _BaseModel
    _get_key_mixin --> EmbeddingModel
    
    _Model --> Model
    _Model --> KeyModel
    _AsyncModel --> AsyncModel
    _AsyncModel --> AsyncKeyModel
    
    _BaseModel -.-> Options
    Model -.-> ModelWithAliases
    AsyncModel -.-> ModelWithAliases
    EmbeddingModel -.-> EmbeddingModelWithAliases
```

Sources: [llm/models.py:1706-2063]()

### Key Model Interface Methods

| System Concept | Code Class / Method | Purpose and Signature |
|----------------|---------------------|-----------------------|
| Synchronous Execution | `Model.execute` | `def execute(self, prompt, stream, response, conversation)` [llm/models.py:1866-1892]() |
| Sync Auth Execution | `KeyModel.execute` | `def execute(self, prompt, stream, response, conversation, key)` [llm/models.py:1894-1918]() |
| Asynchronous Execution | `AsyncModel.execute` | `async def execute(self, prompt, stream, response, conversation)` [llm/models.py:1976-2006]() |
| Async Auth Execution | `AsyncKeyModel.execute` | `async def execute(self, prompt, stream, response, conversation, key)` [llm/models.py:2008-2036]() |
| Embedding Generation | `EmbeddingModel.embed_batch` | `def embed_batch(self, items)` [llm/models.py:2038-2063]() |

Sources: [llm/models.py:1866-2063]()

---

## Core Model Abstractions and Discovery

### Base Model Capabilities

The `_BaseModel` class defines properties that declare model capabilities such as streaming support, schema validation, tool integration, and attachment handling.

```mermaid
graph LR
    subgraph "Natural Language: Model Feature Declaration"
        model_id["model_id: str"]
        can_stream["can_stream: bool"]
        attachment_types["attachment_types: Set"]
        supports_schema["supports_schema: bool"]
        supports_tools["supports_tools: bool"]
        Options_class["Options: BaseModel"]
    end
    
    subgraph "Natural Language: Key Management Mixin"
        needs_key["needs_key: Optional[str]"]
        key["key: Optional[str]"]
        key_env_var["key_env_var: Optional[str]"]
        get_key_method["get_key(explicit_key)"]
    end
    
    subgraph "Natural Language: Lifecycle Validation"
        validate_attachments["_validate_attachments()"]
        str_repr["__str__() / __repr__()"]
    end
    
    model_id --> validate_attachments
    attachment_types --> validate_attachments
    needs_key --> get_key_method
    key --> get_key_method
    key_env_var --> get_key_method
```

Sources: [llm/models.py:1713-1780]()

### Model Discovery and Registration Mapping

```mermaid
graph TB
    subgraph "Natural Language: Plugin Hook Loaders"
        pm_hook["pm.hook.register_models()"]
        pm_embed_hook["pm.hook.register_embedding_models()"]
    end
    
    subgraph "Natural Language: Resolution API"
        get_models_with_aliases["llm.get_models_with_aliases()"]
        get_embedding_models_with_aliases["llm.get_embedding_models_with_aliases()"]
        get_model["llm.get_model(name)"]
        get_async_model["llm.get_async_model(name)"]
        get_embedding_model["llm.get_embedding_model(name)"]
    end
    
    subgraph "Natural Language: Configuration Layer"
        aliases_json["user_dir() / aliases.json"]
        get_model_aliases["get_model_aliases()"]
        get_async_model_aliases["get_async_model_aliases()"]
    end
    
    pm_hook --> get_models_with_aliases
    pm_embed_hook --> get_embedding_models_with_aliases
    aliases_json --> get_model_aliases
    get_models_with_aliases --> get_model
    get_async_model_aliases --> get_async_model
```

Sources: [llm/__init__.py:92-287]()

---

## Response, Conversation, and Prompt Lifecycle

The model interaction lifecycle revolves around `Prompt`, `Response`, `AsyncResponse`, `Conversation`, and `AsyncConversation`.

### Response Class Hierarchy

```mermaid
graph TB
    subgraph "Natural Language: Base Response Abstraction"
        _BaseResponse["_BaseResponse (llm/models.py:632)"]
    end
    
    subgraph "Natural Language: Concrete Execution Responses"
        Response["Response (llm/models.py:1001)"]
        AsyncResponse["AsyncResponse (llm/models.py:1198)"]
    end
    
    subgraph "Natural Language: Chain Execution Responses"
        _BaseChainResponse["_BaseChainResponse (llm/models.py:1548)"]
        ChainResponse["ChainResponse (llm/models.py:1590)"]
        AsyncChainResponse["AsyncChainResponse (llm/models.py:1650)"]
    end
    
    subgraph "Natural Language: Conversation State Wrappers"
        _BaseConversation["_BaseConversation (llm/models.py:396)"]
        Conversation["Conversation (llm/models.py:530)"]
        AsyncConversation["AsyncConversation (llm/models.py:570)"]
    end
    
    _BaseResponse --> Response
    _BaseResponse --> AsyncResponse
    _BaseChainResponse --> ChainResponse
    _BaseChainResponse --> AsyncChainResponse
    _BaseConversation --> Conversation
    _BaseConversation --> AsyncConversation
    
    Response -.-> Conversation
    AsyncResponse -.-> AsyncConversation
```

Sources: [llm/models.py:396-1704]()

### Response Execution Flow and Data Flow

When `model.prompt(...)` or `conversation.prompt(...)` is invoked, a `Prompt` object is instantiated and passed to the model's `execute()` method wrapped inside a `Response` or `AsyncResponse`.

```mermaid
graph LR
    subgraph "Natural Language: Invocation"
        Prompt_obj["Prompt (llm/models.py:324)"]
        Model_obj["Model.prompt()"]
        Response_create["Response.__init__()"]
    end
    
    subgraph "Natural Language: Execution"
        iter_method["__iter__() / __aiter__()"]
        model_execute["model.execute()"]
        force_method["_force() / text()"]
    end
    
    subgraph "Natural Language: State & Tools"
        chunks["_chunks: List[str]"]
        done["_done: bool"]
        tool_calls["tool_calls()"]
        execute_tool_calls["execute_tool_calls()"]
    end
    
    Prompt_obj --> Response_create
    Model_obj --> Response_create
    Response_create --> iter_method
    iter_method --> model_execute
    model_execute --> chunks
    force_method --> chunks
    chunks --> tool_calls
    tool_calls --> execute_tool_calls
```

Sources: [llm/models.py:1001-1547](), [tests/test_async.py:7-23]()

---

## Supporting Data Structures

### Prompt, Options, Usage, and Attachment Classes

| Data Structure | Code Class | Key Attributes & Methods |
|----------------|------------|--------------------------|
| Prompt Input | `Prompt` [llm/models.py:324]() | `_prompt`, `model`, `fragments`, `attachments`, `system`, `schema`, `tools`, `options` |
| Options Validation | `Options` [llm/models.py:1706]() | Pydantic BaseModel with `model_config = ConfigDict(extra="forbid")` |
| Token Usage | `Usage` [llm/models.py:57]() | `input`, `output`, `details` |
| Multi-Modal Attachment | `Attachment` [llm/models.py:65]() | `type`, `path`, `url`, `content`, `id()`, `resolve_type()`, `base64_content()` |

Sources: [llm/models.py:45-379](), [llm/models.py:1706-1710]()

### Tool System Integration Data Structures

```mermaid
graph TB
    subgraph "Natural Language: Tool Definitions"
        Tool_class["Tool (name, description, input_schema) [llm/models.py:145]"]
        Toolbox_class["Toolbox (method-based registry)"]
        ToolDef["ToolDef = Union[Tool, Toolbox, Callable]"]
    end
    
    subgraph "Natural Language: Tool Execution Objects"
        ToolCall_class["ToolCall (name, arguments, tool_call_id)"]
        ToolResult_class["ToolResult (name, output, attachments, exception)"]
    end
    
    Tool_class --> ToolCall_class
    ToolCall_class --> ToolResult_class
    ToolDef --> Tool_class
    ToolDef --> Toolbox_class
```

Sources: [llm/models.py:124-322]()

---

## Sources

- [llm/models.py:1-2063]()
- [llm/__init__.py:92-287]()
- [tests/test_async.py:1-62]()

---

# Page: OpenAI Integration

# OpenAI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/other-models.md](docs/other-models.md)
- [llm/default_plugins/openai_models.py](llm/default_plugins/openai_models.py)
- [tests/test_cli_openai_models.py](tests/test_cli_openai_models.py)
- [tests/test_openai_endpoint.py](tests/test_openai_endpoint.py)
- [tests/test_openai_responses.py](tests/test_openai_responses.py)

</details>



## Purpose and Scope

This document describes the default OpenAI plugin that ships with LLM, providing access to OpenAI's language models and embedding models through a unified interface. The plugin implements model registration, API communication, and feature support for OpenAI-specific capabilities including vision, audio, reasoning, structured output, tool calling, server-side tools, and the Responses API versus Chat Completions.

For information about configuring model aliases, see [Model Configuration and Aliases](#3.3). For details on the general model abstraction layer, see [Model Classes and Abstractions](#3.1). For plugin development patterns, see [Plugin Development](#4.2).

Sources: [llm/default_plugins/openai_models.py:1-1061](), [docs/other-models.md:1-207]()

## Plugin Architecture

The OpenAI integration is implemented as a default plugin at `llm/default_plugins/openai_models.py` [llm/default_plugins/openai_models.py:1-1061](). It registers models, embedding models, and CLI commands through hookimpl functions that integrate with LLM's plugin system.

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Prompt["UserPrompt"]
        ModelRequest["ModelRegistryRequest"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        RegisterModels["register_models()<br/>llm/default_plugins/openai_models.py:41"]
        RegisterEmbed["register_embedding_models()<br/>llm/default_plugins/openai_models.py:294"]
        RegisterCommands["register_commands()<br/>llm/default_plugins/openai_models.py:355"]
        ChatClass["Chat<br/>llm/default_plugins/openai_models.py:737"]
        ResponsesClass["Responses<br/>llm/default_plugins/openai_models.py:125"]
    end

    Prompt --> ModelRequest
    ModelRequest --> RegisterModels
    RegisterModels --> ChatClass
    RegisterModels --> ResponsesClass
    RegisterEmbed --> RegisterCommands
```

```mermaid
graph TB
    subgraph PluginSystem["Plugin System"]
        Hooks["Plugin Hooks"]
    end
    
    subgraph OpenAIPlugin["openai_models.py"]
        RegisterModels["register_models()<br/>Lines 41-292"]
        RegisterEmbed["register_embedding_models()<br/>Lines 294-330"]
        RegisterCommands["register_commands()<br/>Lines 355-395"]
    end
    
    subgraph ModelClasses["Model Classes"]
        Chat["Chat<br/>Lines 737-825"]
        AsyncChat["AsyncChat<br/>Lines 827-917"]
        Responses["Responses<br/>Lines 125-246"]
        Completion["Completion<br/>Lines 919-983"]
        OpenAIEmbedding["OpenAIEmbeddingModel<br/>Lines 332-352"]
    end
    
    Hooks --> RegisterModels
    Hooks --> RegisterEmbed
    Hooks --> RegisterCommands
    
    RegisterModels --> Chat
    RegisterModels --> AsyncChat
    RegisterModels --> Responses
    RegisterModels --> Completion
    RegisterEmbed --> OpenAIEmbedding
```

Sources: [llm/default_plugins/openai_models.py:1-1061]()

## Model Classes and API Backends

The plugin implements primary model classes supporting two distinct API backends: the traditional **Chat Completions API** and the newer **Responses API** (used by reasoning models like `o1`, `o3`, and `gpt-5`).

### Class Hierarchy

| Class | Base Class | API Backend | Purpose | Lines |
|-------|-----------|-------------|---------|-------|
| `Chat` | `KeyModel` | Chat Completions | Synchronous chat models | [737-825]() |
| `AsyncChat` | `AsyncKeyModel` | Chat Completions | Asynchronous chat models | [827-917]() |
| `Responses` | `KeyModel` | Responses API | Synchronous reasoning/Responses models | [125-246]() |
| `AsyncResponses` | `AsyncKeyModel` | Responses API | Asynchronous reasoning/Responses models | [134-246]() |
| `Completion` | `Chat` | Completions | Legacy completion models | [919-983]() |
| `OpenAIEmbeddingModel` | `EmbeddingModel` | Embeddings | Embedding models for vector generation | [332-352]() |

### Chat Completions vs. Responses API

- **Chat Completions API (`Chat` / `AsyncChat`)**: Standard chat models (`gpt-4o`, `gpt-4.1`, `gpt-3.5-turbo`) use `client.chat.completions.create()` [llm/default_plugins/openai_models.py:763](). They support granular streaming, function calling, structured outputs via JSON schema, and image/audio attachments.
- **Responses API (`Responses` / `AsyncResponses`)**: Newer models (`o1`, `o3`, `gpt-5`) communicate via OpenAI's `/v1/responses` endpoint [tests/test_cli_openai_models.py:153](). These models feature native reasoning capabilities, encrypted reasoning content, verbosity controls, and server-side tools [tests/test_openai_responses.py:21-172]().

Sources: [llm/default_plugins/openai_models.py:33-246](), [tests/test_cli_openai_models.py:114-204](), [tests/test_openai_responses.py:20-172]()

## Model Registration and Available Models

The `register_models()` hookimpl registers models with specific capabilities, service tiers, and aliases [llm/default_plugins/openai_models.py:41-292]().

```mermaid
graph LR
    RegisterCall["register()"]
    ModelInstance["Chat or Responses instance<br/>with capabilities"]
    AsyncInstance["AsyncChat or AsyncResponses instance<br/>with capabilities"]
    AliasesList["aliases tuple"]
    
    ModelInstance --> RegisterCall
    AsyncInstance --> RegisterCall
    AliasesList --> RegisterCall
    
    RegisterCall --> ModelRegistry["Model Registry"]
```

### Model Capabilities Flags

Models are registered with boolean flags indicating supported features:
- `vision=True`: Supports image and PDF inputs [llm/default_plugins/openai_models.py:46]()
- `reasoning=True`: Extended reasoning with `reasoning_effort` options [llm/default_plugins/openai_models.py:129]()
- `verbosity=True`: Supports verbosity adjustments (e.g., in GPT-5 models) [llm/default_plugins/openai_models.py:211]()
- `supports_schema=True`: Supports structured JSON output [llm/default_plugins/openai_models.py:48]()
- `supports_tools=True`: Supports function/tool calling [llm/default_plugins/openai_models.py:49]()
- `can_stream=False`: Disables streaming (e.g., certain reasoning models) [llm/default_plugins/openai_models.py:128]()

### Key Model Listings

| Model ID | Backend | Aliases | Capabilities | Lines |
|----------|---------|---------|--------------|-------|
| `gpt-4o` | Chat Completions | `4o` | vision, schema, tools, service_tier | [43-50]() |
| `gpt-4o-mini` | Chat Completions | `4o-mini` | vision, schema, tools, service_tier | [60-67]() |
| `gpt-4.1` | Chat Completions | `4.1` | vision, schema, tools, service_tier | [78-86]() |
| `o1` | Responses API | - | vision, reasoning, schema, tools, can_stream=False | [123-143]() |
| `o3-mini` | Responses API | - | reasoning, schema, tools | [145-160]() |
| `gpt-5` | Responses API | - | vision, reasoning, verbosity, schema, tools | [198-225]() |

Sources: [llm/default_plugins/openai_models.py:41-246]()

## Streaming, Server-Side Tools, and Attachments

### Streaming Implementation

Chat models support token-by-token streaming via `stream=True` [llm/default_plugins/openai_models.py:763](). Chunks are iterated over, token counts and usage metadata are extracted [llm/default_plugins/openai_models.py:773](), tool calls are accumulated incrementally [llm/default_plugins/openai_models.py:775](), and text deltas are yielded to the caller [llm/default_plugins/openai_models.py:786]().

### Server-Side Tools

Responses API models support built-in server-side tools such as `CodeInterpreter` and `WebSearch` [tests/test_openai_responses.py:51-137](). These tools are passed in API requests to enable execution environments and web search retrieval directly on OpenAI's infrastructure.
- `CodeInterpreter`: Configurable with container specs, memory limits, and file IDs [tests/test_openai_responses.py:51-68]().
- `WebSearch`: Configurable with domain filters, user location, token budgets, and image settings [tests/test_openai_responses.py:104-133]().
- `ServerSideTool`: Generic wrapper to pass endpoint-specific raw tool specifications without validation [docs/other-models.md:144-154]().

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserQuery["Search or Code Prompt"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CodeInterpreterClass["CodeInterpreter<br/>tests/test_openai_responses.py:51"]
        WebSearchClass["WebSearch<br/>tests/test_openai_responses.py:104"]
        ToolSpec["tool_spec()<br/>tests/test_openai_responses.py:72"]
    end

    UserQuery --> CodeInterpreterClass
    UserQuery --> WebSearchClass
    CodeInterpreterClass --> ToolSpec
    WebSearchClass --> ToolSpec
```

### Attachment Handling

The `_attachment()` function converts LLM attachments (images, audio files, PDFs) into the appropriate OpenAI API payload structures (such as `image_url`, `input_audio`, or file types) [llm/default_plugins/openai_models.py:507-534](). Vision models accept standard image formats and PDFs, while audio models accept WAV and MP3 inputs [docs/other-models.md:69-70]().

Sources: [llm/default_plugins/openai_models.py:507-534](), [docs/other-models.md:69-78](), [tests/test_openai_responses.py:51-172]()

## Embeddings Implementation

The `OpenAIEmbeddingModel` class [llm/default_plugins/openai_models.py:332-352]() handles batch embedding generation.

```mermaid
graph TB
    EmbedBatch["embed_batch(items)<br/>Lines 342-351"]
    BuildKwargs["Build kwargs:<br/>- input: items<br/>- model: openai_model_id<br/>- dimensions (if set)<br/>Lines 343-348"]
    CreateClient["openai.OpenAI(api_key)<br/>Line 349"]
    CallAPI["client.embeddings.create(**kwargs)<br/>Line 350"]
    ExtractResults["Extract .data<br/>Line 350"]
    Yield["Yield float list<br/>for each result<br/>Line 351"]

    EmbedBatch --> BuildKwargs
    BuildKwargs --> CreateClient
    CreateClient --> CallAPI
    CallAPI --> ExtractResults
    ExtractResults --> Yield
```

Batch processing splits inputs into batches of 100 items [llm/default_plugins/openai_models.py:335](), supporting custom output dimensions for models like `text-embedding-3-small` and `text-embedding-3-large`.

Sources: [llm/default_plugins/openai_models.py:332-352]()

## The `llm openai` Command Group

The plugin registers an `openai` command group [llm/default_plugins/openai_models.py:355-395]() providing subcommands for interacting with OpenAI endpoints and inspecting available models:
- `llm openai models`: Queries the OpenAI API `/v1/models` endpoint and formats results as a table or JSON [tests/test_cli_openai_models.py:37-45]().
- `llm openai endpoint`: Executes prompts directly against any OpenAI-compatible base URL without registration or local logging, supporting custom headers, attachments, tools, structured output schemas, and reasoning effort configurations [docs/other-models.md:34-156](), [tests/test_openai_endpoint.py:159-198]().

```bash
# List all models available from OpenAI API
llm openai models

# Query a custom OpenAI-compatible endpoint
llm openai endpoint https://example.com/v1 -m model-id "What is the capital of France?"
```

Sources: [llm/default_plugins/openai_models.py:355-395](), [docs/other-models.md:34-156](), [tests/test_cli_openai_models.py:37-45](), [tests/test_openai_endpoint.py:159-198]()

---

# Page: Model Configuration and Aliases

# Model Configuration and Aliases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/aliases.md](docs/aliases.md)
- [docs/openai-models.md](docs/openai-models.md)
- [tests/test_aliases.py](tests/test_aliases.py)
- [tests/test_options_parameter.py](tests/test_options_parameter.py)

</details>



This document covers the technical implementation of model configuration and alias management in the LLM system. It focuses on core configuration files (`keys.json`, `aliases.json`), API key resolution (`get_key()`), model alias mechanics (`set_alias()`, `remove_alias()`), model options configuration (`llm.Options`), and support for custom OpenAI-compatible models via `extra-openai-models.yaml`.

For related documentation, see [Configuration Management](#2.3) and [Model Classes and Abstractions](#3.1).

## Configuration Directory Structure

The LLM system stores all configuration data in a user-specific directory managed by the `user_dir()` function. This directory contains key configuration files that control model behavior, authentication, and custom endpoints.

```mermaid
graph TB
    UserDir["user_dir()"] --> KeysFile["keys.json"]
    UserDir --> AliasesFile["aliases.json"] 
    UserDir --> DefaultModel["default_model.txt"]
    UserDir --> DefaultEmbed["default_embedding_model.txt"]
    UserDir --> ExtraModels["extra-openai-models.yaml"]
    UserDir --> LogsDB["logs.db"]
    UserDir --> EmbedDB["embeddings.db"]
    
    KeysFile --> KeyStorage["API Key Storage"]
    AliasesFile --> AliasStorage["Model Alias Mappings"]
    DefaultModel --> ModelDefaults["Default Model Selection"]
    DefaultEmbed --> EmbedDefaults["Default Embedding Model"]
    ExtraModels --> ExtraConfig["Custom OpenAI-Compatible Models"]
```

The configuration directory path is determined by `user_dir()` at [llm/__init__.py:394-401](), checking the `LLM_USER_PATH` environment variable or falling back to platform-specific application directories.

Sources: [llm/__init__.py:394-401](), [docs/openai-models.md:133-141]()

## API Key Management

API keys are managed through the `keys.json` file and resolved hierarchically via `get_key()`.

### Key Storage Format

API keys are stored in JSON format inside `keys.json`:

```json
{
    "openai": "sk-...",
    "anthropic": "claude-..."
}
```

### Key Resolution Hierarchy

```mermaid
flowchart TD
    GetKey["get_key()"] --> CheckExplicit["Check explicit_key in stored_keys"]
    CheckExplicit -->|Found| ReturnStored["Return stored key"]
    CheckExplicit -->|Not Found| CheckDirect["Use explicit_key directly"]
    CheckDirect --> CheckAlias["Check key_alias in stored_keys"]
    CheckAlias -->|Found| ReturnAliased["Return aliased key"]
    CheckAlias -->|Not Found| CheckEnv["Check env_var"]
    CheckEnv -->|Found| ReturnEnv["Return environment variable"]
    CheckEnv -->|Not Found| ReturnNone["Return None"]
```

The key resolution logic at [llm/__init__.py:346-383]() prioritizes user-provided keys, stored aliases, and environment variables.

Sources: [llm/__init__.py:346-383](), [llm/__init__.py:386-391]()

## Alias System Implementation

The alias system allows short names to map to fully-qualified model IDs across both regular chat models and embedding models [docs/aliases.md:1]().

### Alias Storage and Resolution Architecture

```mermaid
flowchart TD
    ModelRequest["Model Request"] --> GetModelsWithAliases["get_models_with_aliases()"]
    GetModelsWithAliases --> LoadPlugins["load_plugins()"]
    GetModelsWithAliases --> LoadAliasesJSON["Load aliases.json"]
    
    LoadPlugins --> PluginAliases["Plugin-defined aliases"]
    LoadAliasesJSON --> UserAliases["User-defined aliases"]
    
    PluginAliases --> MergeAliases["Merge alias lists"]
    UserAliases --> MergeAliases
    
    MergeAliases --> ModelWithAliases["ModelWithAliases objects"]
    ModelWithAliases --> GetModelAliases["get_model_aliases()"]
    GetModelAliases --> AliasDict["Dict[str, Model]"]
```

User-defined aliases are persisted in `aliases.json` [docs/aliases.md:102](). Programmatic management is exposed via `set_alias(alias, model_id_or_alias)` [llm/__init__.py:404-431]() and `remove_alias(alias)` [llm/__init__.py:433-447](), with tests validating behavior under `test_set_alias` and `test_remove_alias` [tests/test_aliases.py:12-27]().

Sources: [docs/aliases.md:1-113](), [llm/__init__.py:92-112](), [llm/__init__.py:404-447](), [tests/test_aliases.py:12-27]()

## Model Options and Defaults

Model-specific configuration parameters (such as `temperature`, `max_tokens`, or plugin-specific parameters) are encapsulated via the model's inner `Options` class and validated using Pydantic [tests/test_options_parameter.py:1-123]().

### Options Parameter Handling

When invoking `.prompt()` or `.reply()`, options can be passed explicitly via the `options={...}` dictionary parameter or as keyword arguments (`**kwargs`) [tests/test_options_parameter.py:1-5]().

```mermaid
flowchart TD
    PromptCall["model.prompt(q, options={}, **kwargs)"] --> MergeOptions["Merge options dict and kwargs"]
    MergeOptions --> ValidateConflict{"Conflict detected?"}
    ValidateConflict -->|Yes| RaiseError["Raise TypeError"]
    ValidateConflict -->|No| InstantiateOptions["Instantiate model.Options(**merged)"]
    InstantiateOptions --> AssignPrompt["Attach Options to Prompt.options"]
```

Tests in `tests/test_options_parameter.py` verify that `options=` and `kwargs` merge correctly, handle empty configurations, and raise exceptions on duplicate key conflicts [tests/test_options_parameter.py:33-63]().

Sources: [tests/test_options_parameter.py:1-123]()

## Custom OpenAI-Compatible Models (`extra-openai-models.yaml`)

Beyond built-in OpenAI models [docs/openai-models.md:5](), LLM supports configuring custom OpenAI-compatible endpoints and models via the `extra-openai-models.yaml` file located in the user directory.

### Configuration Structure

The `extra-openai-models.yaml` file allows defining custom model IDs, alternative API base URLs, custom headers, and default option overrides. A typical configuration structure maps model identifiers to their connection parameters:

```yaml
- model_id: my-custom-model
  base_url: https://api.custom-provider.example.com/v1
  api_key_env: CUSTOM_API_KEY
  sparkle_support: true
```

When LLM initializes OpenAI-compatible models, it reads `extra-openai-models.yaml` to dynamically register these endpoints into the OpenAI plugin model registry, making them accessible through standard commands like `llm -m my-custom-model`.

Sources: [docs/openai-models.md:1-168]()

---

# Page: Messages, Parts and Serialization

# Messages, Parts and Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llm/models.py](llm/models.py)
- [llm/parts.py](llm/parts.py)
- [llm/serialization.py](llm/serialization.py)
- [tests/test_async_parity.py](tests/test_async_parity.py)
- [tests/test_attachments.py](tests/test_attachments.py)
- [tests/test_cli_streaming.py](tests/test_cli_streaming.py)
- [tests/test_openai_messages.py](tests/test_openai_messages.py)
- [tests/test_parts.py](tests/test_parts.py)
- [tests/test_serialization.py](tests/test_serialization.py)

</details>



## Purpose and Scope

This document details the structured message model, content part subclasses, stream event representations, and serialization layer in `llm`. Introduced to support multi-modal inputs, reasoning tokens, and tool use natively across providers, the architecture separates message metadata (roles, provider hints) from content payload units (`Part` instances) and provides strict wire-format contracts via `TypedDict` definitions in `llm/serialization.py` [llm/parts.py:1-12]().

---

## Message Model and Roles

The `Message` class wraps a list of `Part` instances alongside a role identifier and optional provider-specific metadata [llm/parts.py:4-12](). Unlike legacy string-only messaging, `Message` isolates the semantic role (`user`, `assistant`, `system`, or `tool`) from the underlying media or content fragments.

| Role | Description | Typical Part Types |
| :--- | :--- | :--- |
| `user` | Input provided by the end-user | `TextPart`, `AttachmentPart` |
| `assistant` | Response generated by the model | `TextPart`, `ReasoningPart`, `ToolCallPart` |
| `system` | Instructions guiding model behavior | `TextPart` |
| `tool` | Execution results returned to the model | `ToolResultPart` |

Roles reside strictly on the enclosing `Message` instance; individual `Part` subclasses are content-only value objects and do not maintain a `role` attribute [tests/test_parts.py:136-151]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserPrompt"] --> B["AssistantThinkingAndAnswer"]
        B --> C["ToolExecutionResult"]
    end

    subgraph "CodeEntitySpace"
        M1["llm.Message(role='user')"] --> TP1["llm.parts.TextPart"]
        M1 --> AP["llm.parts.AttachmentPart"]
        
        M2["llm.Message(role='assistant')"] --> RP["llm.parts.ReasoningPart"]
        M2 --> TP2["llm.parts.TextPart"]
        M2 --> TCP["llm.parts.ToolCallPart"]
        
        M3["llm.Message(role='tool')"] --> TRP["llm.parts.ToolResultPart"]
    end

    A -.-> M1
    B -.-> M2
    C -.-> M3

    classDef default stroke:#333,fill:#fff;
```
*Sources: [llm/parts.py:1-12](), [tests/test_parts.py:136-151]()*

---

## Part Subclasses (`llm/parts.py`)

All content fragments inherit from the abstract `Part` base class and must implement `.to_dict()` and static `.from_dict()` methods [llm/parts.py:58-105]().

### 1. `TextPart`
Represents plain text content within a message [llm/parts.py:108-116]().
* **Fields**: `text: str`, `provider_metadata: dict[str, Any] | None`
* **Dict Shape**: `{"type": "text", "text": "..."}`

### 2. `ReasoningPart`
Captures model thinking or reasoning tokens [llm/parts.py:120-141](). Used by models featuring chain-of-thought outputs (e.g., OpenAI o-series, Anthropic, Gemini).
* **Fields**: `text: str`, `redacted: bool`, `provider_metadata: dict[str, Any] | None`
* **Opaque Reasoning**: When `redacted=True` and `text=""`, it signals that reasoning occurred on the server but contents were withheld [llm/parts.py:120-128](). Token totals reside on response usage metrics rather than the part itself [tests/test_parts.py:44-49]().

### 3. `ToolCallPart`
Encapsulates a model's request to execute a tool [llm/parts.py:145-172]().
* **Fields**: `name: str`, `arguments: dict[str, Any]`, `tool_call_id: str | None`, `server_executed: bool`, `provider_metadata: dict[str, Any] | None`
* **Server Execution**: `server_executed=True` designates calls handled natively within provider infrastructure (e.g., Anthropic web search) rather than the local framework [llm/parts.py:146-151]().

### 4. `ToolResultPart`
Represents the output returned after invoking a tool [llm/parts.py:175-201]().
* **Fields**: `name: str`, `output: str`, `tool_call_id: str | None`, `server_executed: bool`, `attachments: list[Any]`, `exception: str | None`, `provider_metadata: dict[str, Any] | None`

### 5. `AttachmentPart`
Embeds binary or reference attachments (images, audio, PDF) directly inside a message flow via `llm.Attachment` instances [llm/models.py:66-141]().

Sources: [llm/parts.py:58-201](), [tests/test_parts.py:9-135]()

---

## Stream Events (`StreamEvent`)

During streaming execution, models yield `StreamEvent` objects to distinguish content types as tokens arrive over Server-Sent Events (SSE) or provider WebSockets [llm/parts.py:1-7]() (see also `tests/test_cli_streaming.py` for CLI routing behavior) [tests/test_cli_streaming.py:1-34]().

* **Type Field**: Indicates the streaming channel (`text`, `reasoning`, `tool_call`).
* **Chunk Payload**: Carries the incremental string fragment or structural partial update.
* **Part Index**: Tracks which logical part within the message the chunk belongs to, preventing interleaving issues during assembly.

```mermaid
graph TD
    ProviderStream["Provider SSE / WebSocket Stream"] -->|Yields Chunks| Adapter["Model Adapter"]
    Adapter -->|Wraps Chunks| SE["llm.parts.StreamEvent"]
    
    SE -->|type='reasoning'| Stderr["Stderr Output (Dim Style)"]
    SE -->|type='text'| Stdout["Stdout Output"]
    SE -->|type='tool_call'| Assembler["Tool Call Assembler"]

    classDef default stroke:#333,fill:#fff;
```
*Sources: [llm/parts.py:1-7](), [tests/test_cli_streaming.py:26-46]()*

---

## Serialization and TypedDict Contracts (`llm/serialization.py`)

Serialization is governed by strict `TypedDict` specifications defined in `llm/serialization.py` [llm/serialization.py:1-33](). These serve as zero-runtime-overhead annotations for Python code and integrate with Pydantic's `TypeAdapter` for validation and schema export [llm/serialization.py:19-33]().

### Core TypedDict Definitions

* **`MessageDict`**: Requires `role: str`, `parts: list[PartDict]`, with optional `provider_metadata` [llm/serialization.py:135-145]().
* **`PartDict`**: A discriminated union of `TextPartDict`, `ReasoningPartDict`, `ToolCallPartDict`, `ToolResultPartDict`, and `AttachmentPartDict` based on the `"type"` key [llm/serialization.py:75-129]().
* **`ResponseDict`**: Captures response audit fields (`model`, `prompt`, `messages`, `id`, `usage`, `datetime_utc`) to enable state rehydration and conversation continuation across process boundaries [llm/serialization.py:169-182]().

```python
from pydantic import TypeAdapter
from llm.serialization import MessageDict

# Runtime validation of incoming serialized payload
message_validator = TypeAdapter(MessageDict)
validated_dict = message_validator.validate_python(incoming_json_data)
```
*Sources: [llm/serialization.py:1-182](), [tests/test_serialization.py:29-74]*

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/plugins/plugin-hooks.md](docs/plugins/plugin-hooks.md)
- [docs/tools.md](docs/tools.md)
- [llm/hookspecs.py](llm/hookspecs.py)
- [llm/plugins.py](llm/plugins.py)
- [tests/test_plugins.py](tests/test_plugins.py)

</details>



The plugin system provides the primary extensibility mechanism for the LLM tool, enabling third-party packages to register new language models, embedding models, tools, CLI commands, template loaders, and fragment loaders. Built on the [Pluggy](https://pluggy.readthedocs.io/) library, LLM uses a hook-based architecture where plugins implement specific hook functions to contribute functionality.

This page covers the core plugin architecture, discovery mechanisms via `pluggy`, installation workflows, and system hooks. For a catalog of available plugins, see [Plugin Ecosystem](#4.1). For guides on building custom plugins, see [Plugin Development](#4.2). For advanced model capabilities, see [Advanced Model Plugins](#4.3).

## Plugin Architecture and Discovery

The core plugin architecture centers around a global `pluggy.PluginManager` instance configured in `llm/plugins.py` [llm/plugins.py:15](). The plugin manager loads plugins during startup via Python entry points, environment variables, or default internal registrations [llm/plugins.py:23-52]().

```mermaid
graph TB
    subgraph "Plugin Discovery & Load [llm/plugins.py:23-52]"
        Env["Environment Var<br/>\"LLM_LOAD_PLUGINS\""]
        Entry["Setuptools Entry Points<br/>group=\"llm\""]
        Default["Default Plugins<br/>openai_models, default_tools"]
        PM["pluggy.PluginManager<br/>(plugins.pm)"]
    end
    
    subgraph "Hook Specs [llm/hookspecs.py:7-35]"
        Specs["register_commands<br/>register_models<br/>register_embedding_models<br/>register_tools<br/>register_template_loaders<br/>register_fragment_loaders"]
    end
    
    Env -->|Loads specified| PM
    Entry -->|Discovers installed| PM
    Default -->|Registers builtin| PM
    PM -->|Validates against| Specs
```

Sources: [llm/plugins.py:10-52](), [llm/hookspecs.py:7-34]()

### Installation and Loading Mechanisms

Plugins can be installed into the LLM environment using standard Python packaging tools or managed dynamically:

- **Installation**: Plugins are typically installed via `llm install <package_name>` (which wraps `pip`), automatically registering their `llm` entry points [llm/plugins.py:30-31]().
- **Environment Control (`LLM_LOAD_PLUGINS`)**: You can explicitly control or restrict which plugins are loaded at runtime by setting the `LLM_LOAD_PLUGINS` environment variable to a comma-separated list of package names [llm/plugins.py:18](), [llm/plugins.py:33-49]().
- **Default Plugins**: Built-in capabilities such as OpenAI models (`llm.default_plugins.openai_models`) and standard tools (`llm.default_plugins.default_tools`) are loaded automatically by the runtime [llm/plugins.py:10-13](), [llm/plugins.py:50-52]().

Sources: [llm/plugins.py:10-52]()

---

## Plugin Hooks

LLM defines a set of hook specifications in `llm/hookspecs.py` using Pluggy [llm/hookspecs.py:1-34](). Plugins implement these hooks using the `@hookimpl` decorator to inject functionality into different parts of the application.

```mermaid
graph LR
    subgraph "Plugin Implementation"
        PI["@hookimpl function"]
    end
    
    subgraph "Hook Specifications [llm/hookspecs.py:7-35]"
        RC["register_commands(cli)"]
        RM["register_models(register, model_aliases)"]
        REM["register_embedding_models(register)"]
        RT["register_tools(register)"]
        RTL["register_template_loaders(register)"]
        RFL["register_fragment_loaders(register)"]
    end
    
    PI -.implements.-> RC
    PI -.implements.-> RM
    PI -.implements.-> REM
    PI -.implements.-> RT
    PI -.implements.-> RTL
    PI -.implements.-> RFL
```

Sources: [llm/hookspecs.py:7-34](), [docs/plugins/plugin-hooks.md:1-110]()

### Overview of Hook Functions

1. **`register_commands(cli)`**: Adds custom subcommands to the main Click CLI group (`llm ...`) [llm/hookspecs.py:7-9](), [docs/plugins/plugin-hooks.md:10-28]().
2. **`register_models(register, model_aliases)`**: Registers additional language model instances (inheriting from `Model` or `AsyncModel`) [llm/hookspecs.py:12-15](), [docs/plugins/plugin-hooks.md:30-65]().
3. **`register_embedding_models(register)`**: Registers vector embedding models [llm/hookspecs.py:17-20](), [docs/plugins/plugin-hooks.md:72-89]().
4. **`register_tools(register)`**: Registers Python functions or `Toolbox` classes that models can invoke as tools [llm/hookspecs.py:32-34](), [docs/plugins/plugin-hooks.md:91-136]().
5. **`register_template_loaders(register)`**: Registers custom template loaders supporting prefix-based fetching (e.g., `-t prefix:name`) [llm/hookspecs.py:22-25](), [docs/plugins/plugin-hooks.md:183-209]().
6. **`register_fragment_loaders(register)`**: Registers custom fragment/attachment loaders supporting prefix-based syntax (e.g., `-f prefix:arg`) [llm/hookspecs.py:27-30](), [tests/test_plugins.py:102-146]().

Sources: [llm/hookspecs.py:7-34](), [docs/plugins/plugin-hooks.md:1-209](), [tests/test_plugins.py:102-146]()

---

## Child Pages

For detailed information, implementation guides, and tutorials, explore the child pages of this section:

- **[Plugin Ecosystem](#4.1)** — Catalog of available plugins categorized by local models, remote APIs, tools, loaders, embeddings, and extra commands.
- **[Plugin Development](#4.2)** — Comprehensive guide for authoring custom plugins, implementing hookspecs, creating `Model` subclasses, registering tools/loaders, and walking through the `llm-markov` tutorial.
- **[Advanced Model Plugins](#4.3)** — Deep dive into advanced model plugin features including multi-modal attachments, asynchronous execution, secure key management, server-side tools, and streaming event protocols.

Sources: [docs/plugins/plugin-hooks.md:1-294](), [llm/plugins.py:1-52]()

---

# Page: Plugin Ecosystem

# Plugin Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/plugins/directory.md](docs/plugins/directory.md)
- [docs/plugins/index.md](docs/plugins/index.md)
- [docs/plugins/installing-plugins.md](docs/plugins/installing-plugins.md)
- [docs/plugins/plugin-utilities.md](docs/plugins/plugin-utilities.md)
- [docs/plugins/tutorial-model-plugin.md](docs/plugins/tutorial-model-plugin.md)
- [docs/related-tools.md](docs/related-tools.md)

</details>



This page catalogs available LLM plugins organized by category: local models, remote APIs, tools, fragment/template loaders, embedding models, and extra commands. Each plugin extends LLM's functionality through the hook-based registration system powered by `pluggy`.

Sources: [docs/plugins/index.md:1-22](), [docs/plugins/directory.md:1-97]()

## Plugin Architecture and Discovery

LLM discovers and loads plugins dynamically at startup using the `pluggy` framework via entry points defined under the `[project.entry-points.llm]` section in plugin `pyproject.toml` configuration files. Plugins implement specific hook functions such as `register_models`, `register_tools`, `register_fragment_loaders`, `register_template_loaders`, `register_embedding_models`, and `register_commands`.

Users can manage installed plugins via CLI commands (`llm install`, `llm uninstall`, `llm plugins`) and restrict the set of loaded plugins using the `LLM_LOAD_PLUGINS` environment variable.

**Diagram: Natural Language Space to Code Entity Space - Plugin Discovery & Registration**

```mermaid
graph TB
    subgraph "NaturalLanguageSpace["Natural Language Space: Plugin Ecosystem"]"
        UserInstall[""User installs plugin package via llm install""]
        PluginName[""Named plugin (e.g. llm-anthropic, llm-gguf)""]
        HookCategory[""Plugin categories: models, tools, loaders, embeddings, commands""]
    end

    subgraph "CodeEntitySpace["Code Entity Space: Implementation & Hooks"]"
        PyProject[""pyproject.toml [project.entry-points.llm]""]
        PluggyManager[""pluggy.PluginManager() instance""]
        HookImpl[""@llm.hookimpl decorator""]
        HookFunctions[""Core hook specs: register_models(), register_tools(), register_fragment_loaders(), register_template_loaders(), register_embedding_models(), register_commands()""]
        ModelBase[""llm.Model / llm.KeyModel base classes""]
        PluginUtils[""Utilities: llm.get_key(), llm.user_dir(), llm.ModelError, llm.Response.fake()""]
    end

    UserInstall --> PyProject
    PyProject --> PluggyManager
    PluggyManager --> HookImpl
    HookImpl --> HookFunctions
    HookFunctions --> ModelBase
    ModelBase --> PluginUtils
```

Sources: [docs/plugins/installing-plugins.md:1-101](), [docs/plugins/tutorial-model-plugin.md:20-51](), [docs/plugins/plugin-utilities.md:1-92]()

## Local Model Plugins

Local model plugins enable running LLMs directly on user hardware without external API calls. All local model plugins implement the `register_models` hook, returning subclasses of `llm.Model`.

### Available Local Model Plugins

- **llm-gguf**: Uses `llama.cpp` to run GGUF format models [docs/plugins/directory.md:11]().
- **llm-mlx**: Apple Silicon-optimized inference via Apple's MLX framework [docs/plugins/directory.md:12]().
- **llm-ollama**: Integrates with local Ollama model runtimes [docs/plugins/directory.md:13]().
- **llm-llamafile**: Supports single-file executable distributions via Mozilla `llamafile` [docs/plugins/directory.md:14]().
- **llm-mlc**: GPU-accelerated local models via the MLC-LLM project [docs/plugins/directory.md:15]().
- **llm-gpt4all**: GPT4All project models optimized for local execution (Vicuna, Orca, Falcon, MPT) [docs/plugins/directory.md:16]().
- **llm-mpt30b**: Dedicated support for MPT-30B [docs/plugins/directory.md:17]().
- **llm-lmstudio**: Integration with LM Studio local inference server [docs/plugins/directory.md:18]().

**Diagram: Local Model Execution Architecture**

```mermaid
graph TB
    subgraph "NaturalLanguageSpace["Natural Language Space: Local Model Prompting"]"
        PromptRequest[""User runs llm -m markov 'prompt'""]
        ModelOutput[""Generated local model tokens / text stream""]
    end

    subgraph "CodeEntitySpace["Code Entity Space: Model Subclasses & Runtimes"]"
        RegisterHook[""@llm.hookimpl def register_models(register)""]
        ModelSubclass[""class Markov(llm.Model): model_id = 'markov'""]
        ExecuteMethod[""def execute(self, prompt, stream, response, conversation)""]
        ModelError[""llm.ModelError exception handling""]
    end

    PromptRequest --> RegisterHook
    RegisterHook --> ModelSubclass
    ModelSubclass --> ExecuteMethod
    ExecuteMethod --> ModelOutput
    ExecuteMethod -.-> ModelError
```

Sources: [docs/plugins/directory.md:6-18](), [docs/plugins/tutorial-model-plugin.md:20-38](), [docs/plugins/plugin-utilities.md:49-59]()

## Remote API Plugins

Remote API plugins communicate with cloud-hosted models via HTTP APIs. They implement `register_models` and typically inherit from `llm.KeyModel` or `llm.AsyncKeyModel` to integrate with `llm.get_key()` for credential retrieval.

### Available Remote API Plugins

- **llm-anthropic**: Anthropic Claude 3 family, 3.5 Sonnet, and later [docs/plugins/directory.md:27]().
- **llm-gemini**: Google Gemini models with multimodal/vision support [docs/plugins/directory.md:26]().
- **llm-mistral**: Mistral AI models [docs/plugins/directory.md:25]().
- **llm-command-r**: Cohere Command R and Command R Plus [docs/plugins/directory.md:28]().
- **llm-reka**: Reka AI model family [docs/plugins/directory.md:29]().
- **llm-perplexity**: Perplexity Labs API including online search models [docs/plugins/directory.md:30]().
- **llm-groq**: High-speed inference via Groq [docs/plugins/directory.md:31]().
- **llm-grok**: xAI Grok API integration [docs/plugins/directory.md:32]().
- **llm-anyscale-endpoints**: Anyscale hosted endpoints [docs/plugins/directory.md:33]().
- **llm-replicate**: Replicate hosted OSS models [docs/plugins/directory.md:34]().
- **llm-fireworks**: Fireworks AI models [docs/plugins/directory.md:35]().
- **llm-openrouter**: OpenRouter multi-model aggregation API [docs/plugins/directory.md:36]().
- **llm-cohere**: Cohere generation and summarization models [docs/plugins/directory.md:37]().
- **llm-bedrock**, **llm-bedrock-anthropic**, **llm-bedrock-meta**: AWS Bedrock integrations for Nova, Claude, and Llama [docs/plugins/directory.md:38-40]().
- **llm-together**: Together AI hosted models [docs/plugins/directory.md:41]().
- **llm-deepseek**: DeepSeek-Chat and DeepSeek-Coder [docs/plugins/directory.md:42]().
- **llm-lambda-labs**: Lambda Labs chat API models [docs/plugins/directory.md:43]().
- **llm-venice**: Venice AI privacy-focused models [docs/plugins/directory.md:44]().

Sources: [docs/plugins/directory.md:20-47]()

## Tool Plugins

Tool plugins implement the `register_tools` hook to provide functions callable by LLMs via `-T` or `--functions`.

### Available Tool Plugins

- **llm-tools-simpleeval**: Simple expression and mathematical evaluation [docs/plugins/directory.md:53]().
- **llm-tools-quickjs**: Sandboxed persistent QuickJS JavaScript execution environment [docs/plugins/directory.md:54]().
- **llm-tools-sqlite**: Read-only queries against local SQLite databases [docs/plugins/directory.md:55]().
- **llm-tools-datasette**: Queries against remote Datasette instances [docs/plugins/directory.md:56]().
- **llm-tools-exa**: Web search via exa.ai [docs/plugins/directory.md:57]().
- **llm-tools-rag**: RAG search over local LLM embedding collections [docs/plugins/directory.md:58]().

Sources: [docs/plugins/directory.md:48-59]()

## Fragment and Template Loader Plugins

Introduced in LLM 0.24, loader plugins implement `register_fragment_loaders` (`-f prefix:value`) and `register_template_loaders` (`-t prefix:value`) to ingest custom data and prompt templates.

### Fragment Loaders (`-f`)

- **llm-video-frames**: Uses `ffmpeg` to extract JPEG frames from videos (`video-frames:`) [docs/plugins/directory.md:65]().
- **llm-fragments-github**: Loads repository contents (`github:`) and issue threads (`issue:`) [docs/plugins/directory.md:66]().
- **llm-hacker-news**: Imports Hacker News threads (`hn:`) [docs/plugins/directory.md:66]().
- **llm-fragments-pypi**: Loads PyPI package metadata (`pypi:`) [docs/plugins/directory.md:66]().
- **llm-fragments-pdf**: Converts PDFs to Markdown (`pdf:`) [docs/plugins/directory.md:66]().
- **llm-fragments-site-text**: Converts websites to Markdown via Trafilatura (`site:`) [docs/plugins/directory.md:66]().
- **llm-fragments-reader**: Ingests URLs via Jina Reader API (`reader:`) [docs/plugins/directory.md:66]().

### Template Loaders (`-t`)

- **llm-templates-github**: Loads templates shared on GitHub (`gh:`) [docs/plugins/directory.md:66]().
- **llm-templates-fabric**: Accesses the Fabric prompt collection (`fabric:`) [docs/plugins/directory.md:67]().

Sources: [docs/plugins/directory.md:60-67]()

## Embedding Model Plugins

Embedding plugins implement `register_embedding_models` to provide vector generators for `llm embed`, `llm embed-multi`, and `llm similar`.

### Available Embedding Plugins

- **llm-sentence-transformers**: Local text embeddings using `sentence-transformers` library models [docs/plugins/directory.md:74-83]().
- **llm-clip**: Joint text-image embeddings for multimodal search [docs/plugins/installing-plugins.md:56-62]().
- **llm-embed-jina**: Jina AI 8K context embedding models [docs/plugins/directory.md:74-83]().
- **llm-embed-onnx**: ONNX-based embedding runtimes [docs/plugins/directory.md:74-83]().

Sources: [docs/plugins/directory.md:74-83](), [docs/plugins/installing-plugins.md:56-62]()

## Command Extension Plugins

Command plugins implement `register_commands` to add custom CLI command groups and subcommands to the `llm` tool.

### Available Command Plugins

- **llm-cmd**: Shell command generation and interactive execution [docs/plugins/installing-plugins.md:64-70]().
- **llm-cmd-comp**: Interactive chat binding to construct commands [docs/plugins/installing-plugins.md:64-70]().
- **llm-python**: Spawns a Python interpreter within LLM's virtual environment [docs/plugins/installing-plugins.md:64-70]().
- **llm-cluster**: Computes clusters over embedding collections [docs/plugins/installing-plugins.md:64-70]().
- **llm-jq**: Generates and executes `jq` programs against JSON [docs/plugins/installing-plugins.md:64-70]().

Sources: [docs/plugins/installing-plugins.md:64-70]()

## Plugin Development Utilities

LLM exposes core helper functions in the `llm` module for plugins:
- `llm.get_key()`: Resolves stored credentials from `keys.json`, environment variables, or explicit inputs with support for `alias` and `env` parameters [docs/plugins/plugin-utilities.md:7-29]().
- `llm.user_dir()`: Returns a `pathlib.Path` instance pointing to the user configuration and logging directory (`io.datasette.llm`), initializing it if needed [docs/plugins/plugin-utilities.md:31-47]().
- `llm.ModelError`: Exception raised by models to report user-facing execution errors cleanly via the CLI layer [docs/plugins/plugin-utilities.md:49-59]().
- `llm.Response.fake()`: Factory method for generating mock response objects used in model testing [docs/plugins/plugin-utilities.md:61-92]().

Sources: [docs/plugins/plugin-utilities.md:1-92]()

---

# Page: Plugin Development

# Plugin Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/plugins/directory.md](docs/plugins/directory.md)
- [docs/plugins/index.md](docs/plugins/index.md)
- [docs/plugins/installing-plugins.md](docs/plugins/installing-plugins.md)
- [docs/plugins/llm-markov/llm_markov.py](docs/plugins/llm-markov/llm_markov.py)
- [docs/plugins/llm-markov/pyproject.toml](docs/plugins/llm-markov/pyproject.toml)
- [docs/plugins/plugin-hooks.md](docs/plugins/plugin-hooks.md)
- [docs/plugins/plugin-utilities.md](docs/plugins/plugin-utilities.md)
- [docs/plugins/tutorial-model-plugin.md](docs/plugins/tutorial-model-plugin.md)
- [docs/tools.md](docs/tools.md)
- [llm/hookspecs.py](llm/hookspecs.py)
- [llm/plugins.py](llm/plugins.py)

</details>



This page provides a comprehensive guide for developing custom plugins for LLM. It covers implementing plugin hook specifications, creating `Model` subclasses, registering tools, template loaders, and fragment loaders, utilizing built-in plugin utility functions, and walking through the complete `llm-markov` tutorial example.

For information on installing and managing plugins, see [Plugin Ecosystem](#4.1). For advanced model plugin capabilities like async execution and key handling, see [Advanced Model Plugins](#4.3).

---

## Overview and Hook Specifications

LLM's extensibility relies on the [Pluggy](https://pluggy.readthedocs.io/) plugin architecture. Plugins define hook implementations (`@hookimpl`) that hook into predefined hook specifications (`@hookspec`) declared in `llm/hookspecs.py`.

The core hook specifications available to plugins are managed by the global plugin manager instance (`pm`) defined in `llm/plugins.py`:

| Hook Function | Hook Specification File | Purpose |
|---------------|-------------------------|---------|
| `register_commands(cli)` | `llm/hookspecs.py:7-9` | Add custom CLI command groups or subcommands |
| `register_models(register, model_aliases)` | `llm/hookspecs.py:12-15` | Register synchronous and asynchronous language models |
| `register_embedding_models(register)` | `llm/hookspecs.py:17-20` | Register custom embedding models |
| `register_template_loaders(register)` | `llm/hookspecs.py:22-25` | Register custom template source loaders (`-t prefix:value`) |
| `register_fragment_loaders(register)` | `llm/hookspecs.py:27-30` | Register custom fragment source loaders (`-f prefix:value`) |
| `register_tools(register)` | `llm/hookspecs.py:32-35` | Register tool functions or `Toolbox` classes for function calling |

```mermaid
graph TB
    PluginManager["pm = pluggy.PluginManager('llm')<br/>llm/plugins.py:15"]
    HookSpecs["add_hookspecs(hookspecs)<br/>llm/plugins.py:16"]
    LoadPlugins["load_plugins()<br/>llm/plugins.py:23"]
    EntryPoints["pm.load_setuptools_entrypoints('llm')<br/>llm/plugins.py:30"]
    
    PluginManager --> HookSpecs
    HookSpecs --> LoadPlugins
    LoadPlugins --> EntryPoints
    
    EntryPoints --> RegModels["register_models()<br/>llm/hookspecs.py:12"]
    EntryPoints --> RegTools["register_tools()<br/>llm/hookspecs.py:32"]
    EntryPoints --> RegTemplates["register_template_loaders()<br/>llm/hookspecs.py:23"]
    EntryPoints --> RegFragments["register_fragment_loaders()<br/>llm/hookspecs.py:27"]
    EntryPoints --> RegCmds["register_commands()<br/>llm/hookspecs.py:7"]
```

**Plugin Discovery and Hook Architecture**

Sources: [llm/plugins.py:1-52](), [llm/hookspecs.py:1-34]()

---

## Plugin Structure and Entry Points

Every custom plugin is structured as an installable Python package. A standard plugin repository (such as `llm-markov`) requires a directory layout containing a configuration file (`pyproject.toml`) and the implementation module.

### Package Layout and `pyproject.toml`

```
llm-markov/
├── pyproject.toml
└── llm_markov.py
```

The `pyproject.toml` file declares the package metadata and registers the plugin entry point under the `llm` group:

```toml
[project]
name = "llm-markov"
version = "0.1"

[project.entry-points.llm]
markov = "llm_markov"
```

Sources: [docs/plugins/tutorial-model-plugin.md:11-51]()

---

## The `llm-markov` Tutorial Example

To demonstrate end-to-end custom plugin development, LLM provides the `llm-markov` tutorial. This plugin implements a Markov chain generator packaged as a fully functional LLM model.

### Implementing the Model and Options

The `llm_markov.py` implementation defines a `Markov` model subclass inheriting from `llm.Model`, specifies custom Pydantic options (`Options`) for token length and generation delay, and registers the model via `register_models`:

```python
@llm.hookimpl
def register_models(register):
    register(Markov())

class Markov(llm.Model):
    model_id = "markov"
    can_stream = True

    class Options(llm.Options):
        length: int | None = Field(
            description="Number of words to generate", default=None
        )
        delay: float | None = Field(
            description="Seconds to delay between each token", default=None
        )
```

The model's `execute()` method builds a transition table from the prompt text, parses configured options, and yields generated tokens:

```mermaid
graph TB
    PromptObj["Prompt object<br/>prompt.prompt"]
    BuildTable["build_markov_table(text)<br/>llm_markov.py:14"]
    Options["prompt.options<br/>length / delay"]
    Gen["generate(transitions, length)<br/>llm_markov.py:25"]
    YieldToken["Yield word + ' '"]
    Delay["time.sleep(delay)"]
    
    PromptObj --> BuildTable
    BuildTable --> Gen
    Options --> Gen
    Gen --> YieldToken
    YieldToken --> Delay
```

**Markov Model Execution Flow**

Sources: [docs/plugins/llm-markov/llm_markov.py:1-69](), [docs/plugins/tutorial-model-plugin.md:1-188]()

---

## Registering Tools, Loaders, and Templates

Beyond models, plugins can register tools, template loaders, and fragment loaders using dedicated hook implementations.

### Registering Tools (`register_tools`)

Plugins can register standalone Python functions or `llm.Toolbox` classes using the `register_tools` hook:

```python
import llm

def upper(text: str) -> str:
    """Convert text to uppercase."""
    return text.upper()

@llm.hookimpl
def register_tools(register):
    register(upper)
    register(Memory) # Where Memory subclasses llm.Toolbox
```

Sources: [docs/plugins/plugin-hooks.md:91-136]()

### Registering Template and Fragment Loaders

Plugins can introduce custom loaders for templates (`llm -t prefix:name`) and fragments (`llm -f prefix:value`):

```python
@llm.hookimpl
def register_template_loaders(register):
    register("my-prefix", my_template_loader)

@llm.hookimpl
def register_fragment_loaders(register):
    register("my-frag-prefix", my_fragment_loader)
```

Sources: [docs/plugins/plugin-hooks.md:183-209]()

---

## Plugin Utility Functions

LLM provides built-in helper functions in the main `llm` namespace to simplify plugin implementation.

| Utility Function / Class | Description | Example Usage |
|--------------------------|-------------|---------------+
| `llm.get_key()` | Resolves stored API keys from `keys.json` or environment variables. | `key = llm.get_key(alias="github", env="GITHUB_TOKEN")` |
| `llm.user_dir()` | Returns a `pathlib.Path` object pointing to LLM's user data directory (`~/.local/share/io.datasette.llm` or equivalent). | `plugin_dir = llm.user_dir() / "my-plugin"` |
| `llm.ModelError` | Exception raised by models to report user-facing configuration or runtime errors. | `raise ModelError("Model not installed - run 'llm install...'")` |
| `llm.Response.fake()` | Generates fake `Response` instances for unit testing model prompt building and conversation history. | `response = llm.Response.fake(model, prompt, system, text)` |

Sources: [docs/plugins/plugin-utilities.md:1-92]()

---

## Best Practices and Debugging

1. **Lazy Loading Dependencies**: Avoid heavy module-level imports (like `torch` or `transformers`) to prevent slowing down general CLI commands like `llm --help`. Import them inside model methods (`execute`) [docs/plugins/advanced-model-plugins.md:15-21]().
2. **Error Debugging**: Set the `LLM_RAISE_ERRORS=1` environment variable during development to bypass CLI error suppression and expose full Python tracebacks.
3. **Editable Installation**: Install development plugins using `llm install -e .` from the plugin directory so edits take effect immediately without reinstallation [docs/plugins/tutorial-model-plugin.md:61-67]().

Sources: [docs/plugins/tutorial-model-plugin.md:59-72](), [docs/plugins/advanced-model-plugins.md:15-21]()

---

# Page: Advanced Model Plugins

# Advanced Model Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/plugins/advanced-model-plugins.md](docs/plugins/advanced-model-plugins.md)
- [llm/errors.py](llm/errors.py)
- [tests/test_supports_conversation.py](tests/test_supports_conversation.py)

</details>



The purpose of this page is to detail advanced plugin development topics in the `llm` package, including API key handling, asynchronous models, conversation support flags, and structured output/schema support.

Sources: `docs/plugins/advanced-model-plugins.md:1-15` [docs/plugins/advanced-model-plugins.md:1-15]()

---

## API Key Handling

Plugins that interface with authenticated remote APIs require mechanism support for API keys. Instead of subclassing `llm.Model`, plugins must subclass `llm.KeyModel` [docs/plugins/advanced-model-plugins.md:32-32](). 

### Configuration Attributes

When implementing a `KeyModel`, the class must define metadata attributes indicating the key requirement namespace and fallback environment variable:
- `needs_key`: A string identifier matching the key registry configuration namespace [docs/plugins/advanced-model-plugins.md:37-38]().
- `key_env_var`: An optional string specifying the environment variable name used for fallback resolution [docs/plugins/advanced-model-plugins.md:37-39]().

### Execution Signature

The `.execute()` method of a `KeyModel` accepts an additional keyword argument `key` [docs/plugins/advanced-model-plugins.md:43-46](). The framework resolves this value from the environment variable, the user key registry, CLI flags (`--key`), or programmatic parameters (`model.prompt(..., key=)`) [docs/plugins/advanced-model-plugins.md:49-50]().

If a key is missing when execution is attempted, the model raises `llm.NeedsKeyException`, which inherits from `llm.ModelError` [llm/errors.py:5-6]().

Sources: `docs/plugins/advanced-model-plugins.md:24-50` [docs/plugins/advanced-model-plugins.md:24-50](), `llm/errors.py:1-6` [llm/errors.py:1-6]()

---

## Asynchronous Models

Plugins can provide asynchronous execution pathways compatible with Python's `asyncio` [docs/plugins/advanced-model-plugins.md:53-55](). 

### Class and Generator Abstractions

Async models subclass `llm.AsyncModel` (or `llm.AsyncKeyModel` if API keys are required) [docs/plugins/advanced-model-plugins.md:57-57](), [docs/plugins/advanced-model-plugins.md:90-90](). Instead of a synchronous generator, they implement an `async def execute()` method that acts as an asynchronous generator yielding response chunks [docs/plugins/advanced-model-plugins.md:57-58](), [docs/plugins/advanced-model-plugins.md:70-72]().

```mermaid
graph TD
    A["UserPrompt"] --> B["AsyncModel.prompt()"]
    B --> C["AsyncKeyModel.execute()"]
    C --> D["AsyncGenerator"]
    D --> E["AsyncResponse"]

    sub-sections: Sources: docs/plugins/advanced-model-plugins.md:51-109
```
Sources: `docs/plugins/advanced-model-plugins.md:51-109` [docs/plugins/advanced-model-plugins.md:51-109]()

---

## Conversation Support Flags

By default, models support multi-turn conversations [docs/plugins/advanced-model-plugins.md:122-122](). Single-turn models that cannot manage historical context set `supports_conversation = False` on the model class [docs/plugins/advanced-model-plugins.md:122-127]().

### Enforcement and Error Handling

When `supports_conversation` is `False`:
- If `prompt.messages` contains `assistant` or `tool` roles, the system raises `llm.ConversationNotSupported` before invoking `.execute()` [docs/plugins/advanced-model-plugins.md:134-134]().
- `llm.ConversationNotSupported` is a subclass of `ValueError` [llm/errors.py:9-10]().
- CLI commands (`llm -c`, `llm --cid`) and interactive `llm chat` sessions reject single-turn models during initialization [docs/plugins/advanced-model-plugins.md:136-136]().

```mermaid
graph TD
    A["ConversationPrompt"] --> B["Model.prompt()"]
    B --> C{"supports_conversation?"}
    C -- "True" --> D["ExecuteMultiTurn"]
    C -- "False" --> E["RaiseConversationNotSupported"]

    sub-sections: Sources: docs/plugins/advanced-model-plugins.md:118-137, llm/errors.py:9-10, tests/test_supports_conversation.py:11-36
```
Sources: `docs/plugins/advanced-model-plugins.md:118-137` [docs/plugins/advanced-model-plugins.md:118-137](), `llm/errors.py:9-10` [llm/errors.py:9-10](), `tests/test_supports_conversation.py:11-36` [tests/test_supports_conversation.py:11-36]()

---

## Supporting Schemas

Models supporting structured outputs via JSON schema must declare `supports_schema = True` on the model class definition [docs/plugins/advanced-model-plugins.md:142-148]().

### Schema Resolution

Within the `.execute()` implementation, the plugin inspects `prompt.schema` [docs/plugins/advanced-model-plugins.md:148-149](). Regardless of whether the user provided a raw JSON schema dictionary or a Pydantic model class, `prompt.schema` is normalized to a Python dictionary representing the JSON schema specification before hitting the execution method [docs/plugins/advanced-model-plugins.md:150-151]().

Sources: `docs/plugins/advanced-model-plugins.md:138-154` [docs/plugins/advanced-model-plugins.md:138-154]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/usage.md](docs/usage.md)

</details>



This page provides a high-level overview of the advanced capabilities in the `llm` codebase that extend beyond basic prompt-response interactions. These features—including tool execution, prompt templates, structured schemas, content fragments, and multi-modal attachments—integrate with core model execution.

For detailed information on each capability, refer to the child pages:
- [Tool System and Function Calling](#5.1) — Tool integration via `--functions`, plugin tools with `-T`, `Toolbox` classes, and execution chaining.
- [Template System](#5.2) — Prompt templates, YAML structure, variable interpolation, and composition.
- [Schema System and Structured Output](#5.3) — Structured output via `--schema`, JSON schema, Pydantic support, and the concise DSL.
- [Fragments and Attachments](#5.4) — Content fragments (`-f`, `--sf`) and multi-modal attachments (`-a`) for images, audio, and PDFs.

## Overview of Advanced Features

The LLM system coordinates advanced features through the core `Prompt` dataclass [llm/models.py:324-379] and response handling workflows [llm/models.py:1001-1185] (`Response` and `ChainResponse`). 

| Feature | Purpose | Key Classes & Functions | CLI Integration |
|---------|---------|-------------------------|-----------------|
| **Tools** | Function calling and external integrations | `Tool`, `Toolbox`, `ToolResult` [llm/models.py:125-167] | `--tool`, `--functions`, `--tools-debug` [llm/cli.py:374-444] |
| **Templates** | Reusable prompt patterns with parameters | `Template` [llm/models.py:188-286], `load_template()` | `--template`, `--param`, `--save` [llm/cli.py:207-247] |
| **Schemas** | Structured output and JSON validation | `resolve_schema_input()` [llm/utils.py:275-311], Pydantic | `--schema`, `--schema-multi` [llm/cli.py:167-206] |
| **Attachments** | Multi-modal inputs (images, files, URLs) | `Attachment` [llm/models.py:53-122], `resolve_attachment()` | `--attachment`, `--attachment-type` [llm/cli.py:97-166] |
| **Fragments** | Reusable text content and compositions | `Fragment`, `resolve_fragments()` [llm/utils.py:25-36] | `--fragment`, `--system-fragment` [llm/cli.py:445-505] |

Sources: [llm/models.py:125-167](), [llm/models.py:188-286](), [llm/models.py:53-122](), [llm/utils.py:25-36](), [llm/cli.py:374-444]()

## Advanced Features Integration Architecture

This diagram bridges natural language concepts with code entity names in `llm/models.py` and `llm/utils.py`, showing how prompt inputs, tools, schemas, and content management components are structured around `Prompt`.

```mermaid
graph TB
    subgraph "CoreModelInterface"
        Prompt["Prompt"]
        Response["Response"]
        AsyncResponse["AsyncResponse"]
        ChainResponse["ChainResponse"]
    end
    
    subgraph "ToolSystem"
        Tool["Tool"]
        Toolbox["Toolbox"] 
        ToolCall["ToolCall"]
        ToolResult["ToolResult"]
    end
    
    subgraph "ContentManagement"
        Fragment["Fragment"]
        Attachment["Attachment"]
        Template["Template"]
    end
    
    subgraph "SchemaSystem"
        SchemaResolver["resolve_schema_input()"]
        SchemaDSL["schema_dsl()"]
    end
    
    subgraph "DatabasePersistence"
        FragmentsTable["fragments_table"]
        ToolsTable["tools_table"] 
        SchemasTable["schemas_table"]
        AttachmentsTable["attachments_table"]
    end
    
    Prompt --> Tool
    Prompt --> Fragment
    Prompt --> Attachment
    Prompt --> SchemaResolver
    
    Response --> ToolCall
    Response --> ToolResult
    
    ChainResponse --> ToolCall
    
    Tool --> Toolbox
    ToolCall --> ToolResult
    
    Template --> Fragment
    Template --> Attachment
    
    SchemaResolver --> SchemaDSL
    SchemaResolver --> SchemasTable
    
    Fragment --> FragmentsTable
    Tool --> ToolsTable
    Attachment --> AttachmentsTable
    
    style Prompt fill:#e1f5fe
    style Response fill:#f3e5f5
    style Tool fill:#fff3e0
    style Fragment fill:#e8f5e8
```

Sources: [llm/models.py:324-379](), [llm/models.py:1001-1185](), [llm/models.py:395-610]()

## Data Flow Through Advanced Features

This execution flow illustrates how command-line options in `llm/cli.py` resolve into Python objects and execute through `Model.prompt()` [llm/models.py:809-999].

```mermaid
graph LR
    subgraph "InputProcessing"
        CLI["cli.py"]
        TemplateLoad["load_template()"]
        FragmentResolve["resolve_fragments()"]
        AttachmentResolve["resolve_attachment()"]
        SchemaResolve["resolve_schema_input()"]
    end
    
    subgraph "PromptAssembly" 
        PromptBuilder["Prompt.__init__()"]
        ToolsWrap["_wrap_tools()"]
        SchemaValidate["Schema Validation"]
        FragmentCombine["Fragment Concatenation"]
    end
    
    subgraph "ModelExecution"
        ModelPrompt["Model.prompt()"]
        StreamingResponse["Streaming Response"]
        ToolCallExtract["Tool Call Extraction"]
    end
    
    subgraph "AdvancedProcessing"
        ToolExecution["execute_tool_calls()"]
        SchemaExtraction["JSON Schema Validation"]
        ChainExecution["ChainResponse Processing"]
    end
    
    subgraph "Persistence"
        LogToDB["Response.log_to_db()"]
        FragmentStore["ensure_fragment()"]
        ToolStore["ensure_tool()"] 
        SchemaStore["Schema ID Storage"]
    end
    
    CLI --> TemplateLoad
    CLI --> FragmentResolve
    CLI --> AttachmentResolve
    CLI --> SchemaResolve
    
    TemplateLoad --> PromptBuilder
    FragmentResolve --> FragmentCombine
    AttachmentResolve --> PromptBuilder
    SchemaResolve --> SchemaValidate
    
    PromptBuilder --> ToolsWrap
    FragmentCombine --> PromptBuilder
    SchemaValidate --> PromptBuilder
    ToolsWrap --> PromptBuilder
    
    PromptBuilder --> ModelPrompt
    ModelPrompt --> StreamingResponse
    StreamingResponse --> ToolCallExtract
    
    ToolCallExtract --> ToolExecution
    ToolExecution --> ChainExecution
    SchemaValidate --> SchemaExtraction
    
    ChainExecution --> LogToDB
    SchemaExtraction --> LogToDB
    LogToDB --> FragmentStore
    LogToDB --> ToolStore
    LogToDB --> SchemaStore
    
    style PromptBuilder fill:#e1f5fe
    style ToolExecution fill:#fff3e0
    style LogToDB fill:#f3e5f5
```

Sources: [llm/cli.py:533-924](), [llm/models.py:324-379](), [llm/models.py:1029-1126](), [llm/models.py:809-999]()

## Tool System and Function Calling
Models can execute external functions provided via `--functions` or registered plugins using `--tool/-T` [usage.md:125-164](). The system supports execution chaining, interactive approval (`--tools-approve`), debugging (`--tools-debug`), and `Toolbox` classes [llm/models.py:125-167]().

For details, see [Tool System and Function Calling](#5.1).

Sources: [llm/models.py:125-167](), [llm/cli.py:374-444]()

## Template System
Prompts, system instructions, tools, and options can be bundled into reusable YAML-based templates using `--save` [usage.md:111-120](). Templates support variable interpolation, parameter defaults, and loading from files, URLs, or plugins [llm/models.py:188-286]().

For details, see [Template System](#5.2).

Sources: [llm/models.py:188-286](), [llm/cli.py:207-247]()

## Schema System and Structured Output
The `--schema` option enforces structured JSON responses matching specified schemas, Pydantic models, or concise schema DSL strings [llm/utils.py:275-311](). The system also supports array outputs via `--schema-multi` and validates responses against schemas before logging.

For details, see [Schema System and Structured Output](#5.3).

Sources: [llm/utils.py:275-311](), [llm/models.py:324-379]()

## Fragments and Attachments
Content fragments (`-f`, `--sf`) allow modular text reuse with content-addressed hashing and aliasing [llm/utils.py:25-36](). Multi-modal attachments (`-a`) allow passing images, audio, PDFs, and binary streams into supported model prompts [usage.md:68-86]().

For details, see [Fragments and Attachments](#5.4).

Sources: [llm/utils.py:25-36](), [llm/models.py:53-122](), [llm/cli.py:97-166]()

---

# Page: Tool System and Function Calling

# Tool System and Function Calling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llm/default_plugins/default_tools.py](llm/default_plugins/default_tools.py)
- [llm/tools.py](llm/tools.py)
- [tests/cassettes/test_tools_streaming/test_tools_streaming_variant_a.yaml](tests/cassettes/test_tools_streaming/test_tools_streaming_variant_a.yaml)
- [tests/cassettes/test_tools_streaming/test_tools_streaming_variant_b.yaml](tests/cassettes/test_tools_streaming/test_tools_streaming_variant_b.yaml)
- [tests/cassettes/test_tools_streaming/test_tools_streaming_variant_c.yaml](tests/cassettes/test_tools_streaming/test_tools_streaming_variant_c.yaml)
- [tests/cassettes/test_tools_streaming/test_tools_streaming_variant_d.yaml](tests/cassettes/test_tools_streaming/test_tools_streaming_variant_d.yaml)
- [tests/test_pause_resume.py](tests/test_pause_resume.py)
- [tests/test_tools.py](tests/test_tools.py)
- [tests/test_tools_streaming.py](tests/test_tools_streaming.py)

</details>



## Purpose and Scope

The Tool System enables Large Language Models to execute external functions, interact with local or remote systems, and participate in multi-turn tool-augmented conversations. This page documents tool integration mechanisms including `--functions`, plugin tools with `-T`, `Toolbox` classes, default tools, tool call execution and streaming, chaining via `ChainResponse`, and advanced control flow using `PauseChain` and `CancelToolCall`.

For information about model execution and conversation management, see [Model System](#3). For details on plugin development and registration hooks, see [Plugin System](#4).

---

## System Architecture & Code Entity Mapping

The tool system links natural language intents from models to concrete Python code entities such as functions, `Toolbox` subclasses, `ServerSideTool` classes, and database logging tables.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace ["User Prompt & CLI Options"]"
        CLI["CLI Options: --functions / -T"]
        PromptText["Model Prompt with Tools Request"]
    end

    subgraph "CodeEntitySpace ["Python Core & Plugins"]"
        DefaultTools["llm/default_plugins/default_tools.py:register_tools()"]
        TimeFn["llm/tools.py:llm_time()"]
        VersionFn["llm/tools.py:llm_version()"]
        ToolboxClass["llm/models.py:Toolbox"]
        ServerSideToolClass["llm/models.py:ServerSideTool"]
        ChainResp["llm/models.py:ChainResponse"]
        PauseExc["llm.PauseChain"]
        CancelExc["llm.CancelToolCall"]
    end

    CLI --> DefaultTools
    PromptText --> ChainResp
    DefaultTools --> TimeFn
    DefaultTools --> VersionFn
    ChainResp --> PauseExc
    ChainResp --> CancelExc

    style CLI fill:#f5f5f5
    style DefaultTools fill:#f5f5f5
    style ChainResp fill:#f5f5f5
```
**Sources:** [llm/default_plugins/default_tools.py:1-8](), [llm/tools.py:1-37](), [tests/test_pause_resume.py:14-49](), [tests/test_tools.py:21-46]()

---

## Tool Definitions and Registration

Tools can be supplied to a model prompt through multiple pathways: python functions, `Toolbox` classes, server-side tool definitions, plugin hooks, or CLI flags (`--functions` and `-T`).

### Default Tools
The core package registers standard utilities via `llm/default_plugins/default_tools.py`:
- `llm_version()`: Returns the installed version of `llm` [llm/tools.py:6-8]().
- `llm_time()`: Returns current local and UTC time, timezone offset, and daylight saving status [llm/tools.py:11-37]().

Registered in `llm/default_plugins/default_tools.py`:
```python
@llm.hookimpl
def register_tools(register):
    register(llm_version)
    register(llm_time)
```
**Sources:** [llm/default_plugins/default_tools.py:1-8](), [llm/tools.py:1-37]()

### Server-Side Tools (`ServerSideTool`)
Models can declare support for server-side tools (like provider-native search or custom runtime extensions) by implementing `supported_server_side_tools` [tests/test_tools.py:37-43](). 
- `ServerSideTool` objects define a provider spec via `tool_spec(model)` and prepare requests via `prepare_request(model, kwargs)` [tests/test_tools.py:21-35]().
- Core transports and validates server-side tools before model execution [tests/test_tools.py:88-99]().

```mermaid
graph LR
    subgraph "NaturalLanguageSpace ["Tool Declaration"]"
        UserDecl["Model Prompt with ServerSideTool"]
    end
    
    subgraph "CodeEntitySpace ["Server-Side Execution"]"
        ModelSub["ServerToolsOnlyModel"]
        ToolSub["DemoServerSideTool"]
        SpecMethod["tool_spec()"]
        PrepMethod["prepare_request()"]
    end
    
    UserDecl --> ModelSub
    ModelSub --> ToolSub
    ToolSub --> SpecMethod
    ToolSub --> PrepMethod

    style ModelSub fill:#f5f5f5
    style ToolSub fill:#f5f5f5
```
**Sources:** [tests/test_tools.py:21-110]()

---

## Tool Execution, Streaming, and Chaining

When models emit tool calls during generation, `ChainResponse` and model executors handle argument streaming, deserialization, dispatch, and result feeding across multiple turns.

### Streaming Tool Call Variants
Different LLM providers emit tool argument chunks in varying formats over Server-Sent Events (SSE). The prompt execution engine normalizes these variants:
- **Variant A**: `arguments=""` followed by `arguments="{}"` [tests/test_tools.py:11-19](), [tests/cassettes/test_tools_streaming/test_tools_streaming_variant_a.yaml:30-33]()
- **Variant B**: `arguments="{}"` as the first partial stream received [tests/test_tools.py:21-29](), [tests/cassettes/test_tools_streaming/test_tools_streaming_variant_b.yaml:30]()
- **Variant C**: Interleaved assistant content and tool call objects [tests/test_tools.py:31-42](), [tests/cassettes/test_tools_streaming/test_tools_streaming_variant_c.yaml:28-31]()
- **Variant D**: `arguments=null` where no-argument tool calls omit the `{}` chunk entirely [tests/test_tools.py:44-54](), [tests/cassettes/test_tools_streaming/test_tools_streaming_variant_d.yaml:27]()

```mermaid
sequenceDiagram
    participant Model as "Model / API"
    participant Stream as "ChainResponse"
    participant Parser as "JSON Argument Parser"
    participant Exec as "Tool Executor"

    Model->>Stream: "Stream SSE Chunks (Variant A-D)"
    Stream->>Parser: "Accumulate tool arguments delta"
    Parser->>Parser: "Handle null / empty / {} variants"
    Parser->>Exec: "Execute ToolCall with parsed arguments"
    Exec-->>Stream: "Return ToolResult"
```
**Sources:** [tests/test_tools_streaming.py:11-53](), [tests/cassettes/test_tools_streaming/test_tools_streaming_variant_a.yaml:24-37]()

---

## Control Flow: `PauseChain`, `CancelToolCall`, and Approval Modes

Execution can be interrupted or controlled programmatically via special exceptions raised within tool implementations.

### `PauseChain`
Raising `llm.PauseChain("message")` inside a tool halts tool execution and pauses the chain [tests/test_pause_resume.py:14-42]().
- Attached metadata includes `pause.tool_call` and already-completed concurrent sibling results (`pause.tool_results`) [tests/test_pause_resume.py:76-83]().
- `after_call` hooks do not fire for paused tools [tests/test_pause_resume.py:45-46]().
- Subsequent sequential tool calls are prevented from starting, allowing safe resumption later from message history [tests/test_pause_resume.py:86-107]().

### `CancelToolCall`
Imported from `llm`, `CancelToolCall` aborts a specific tool call execution during hooks or validation steps [tests/test_tools.py:13]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace ["Interruption Intent"]"
        UserApproval["User Approval / Guardrail Check"]
    end

    subgraph "CodeEntitySpace ["Exception Handling"]"
        ToolImpl["Tool Implementation Function"]
        Pause["llm.PauseChain"]
        Cancel["llm.CancelToolCall"]
        Chain["ChainResponse"]
    end

    UserApproval --> ToolImpl
    ToolImpl -->|Requires Approval| Pause
    ToolImpl -->|Reject Call| Cancel
    Pause -->|Halt & Store State| Chain
    Cancel -->|Drop Call| Chain

    style Pause fill:#f5f5f5
    style Cancel fill:#f5f5f5
    style Chain fill:#f5f5f5
```
**Sources:** [tests/test_tools.py:13](), [tests/test_pause_resume.py:14-126]()

---

## Persistence and Database Logging

Tool definitions, tool instances, tool calls, and results are recorded in `logs.db` when logging is enabled [tests/test_tools.py:139-169]().
- `tool_instances`: Stores configuration arguments for stateful toolboxes [tests/test_tools.py:148-152]().
- `tool_calls` & `tool_results`: Links individual tool invocations and outputs back to response turns [tests/test_tools.py:152]().
- CLI inspection via `llm logs -cue` expands logged server-side and function tool details [tests/test_tools.py:155-169]().

**Sources:** [tests/test_tools.py:139-169]()

---

# Page: Template System

# Template System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/schemas.md](docs/schemas.md)
- [docs/templates.md](docs/templates.md)
- [llm/templates.py](llm/templates.py)
- [tests/test_chat_templates.py](tests/test_chat_templates.py)
- [tests/test_templates.py](tests/test_templates.py)

</details>



The Template System provides reusable prompt configurations that bundle together a prompt, system prompt, model selection, options, tools, fragments, and schemas into a single named unit. Templates support variable substitution using Python's `string.Template` syntax and can be loaded from multiple sources including local YAML files, URLs, and plugin-registered loaders.

For information about combining multiple text snippets together, see [Fragments and Attachments](#5.4). For structured output configuration, see [Schema System and Structured Output](#5.3). For function calling configuration, see [Tool System and Function Calling](#5.1).

Sources: [llm/templates.py:1-93](), [docs/templates.md:1-185]()

## Template Data Model

The `Template` class in `llm/templates.py` defines the complete structure of a template using Pydantic for validation and serialization [llm/templates.py:12-32]().

```mermaid
classDiagram
    class Template {
        +str name
        +Optional~str~ prompt
        +Optional~str~ system
        +Optional~List~str~~ attachments
        +Optional~List~AttachmentType~~ attachment_types
        +Optional~str~ model
        +Optional~Dict~ defaults
        +Optional~Dict~ options
        +Optional~bool~ extract
        +Optional~bool~ extract_last
        +Optional~dict~ schema_object
        +Optional~List~str~~ fragments
        +Optional~List~str~~ system_fragments
        +Optional~List~str~~ tools
        +Optional~str~ functions
        +bool _functions_is_trusted
        +evaluate(input, params) Tuple
        +vars() set
        +interpolate(text, params) str
        +extract_vars(string_template) List
    }
    
    class AttachmentType {
        +str type
        +str value
    }
    
    class MissingVariables {
        <<Exception>>
    }
    
    Template --> AttachmentType : "contains"
    Template --> MissingVariables : "raises"
```

**Template Fields:**

| Field | Type | Purpose |
|-------|------|---------|
| `name` | `str` | Template identifier [llm/templates.py:15]() |
| `prompt` | `Optional[str]` | Main prompt text with variables [llm/templates.py:16]() |
| `system` | `Optional[str]` | System prompt text with variables [llm/templates.py:17]() |
| `attachments` | `Optional[List[str]]` | List of attachment paths/URLs [llm/templates.py:18]() |
| `attachment_types` | `Optional[List[AttachmentType]]` | Attachments with explicit mimetypes [llm/templates.py:19]() |
| `model` | `Optional[str]` | Default model to use [llm/templates.py:20]() |
| `defaults` | `Optional[Dict[str, Any]]` | Default values for template variables [llm/templates.py:21]() |
| `options` | `Optional[Dict[str, Any]]` | Model options (temperature, max_tokens, etc.) [llm/templates.py:22]() |
| `extract` | `Optional[bool]` | Extract first fenced code block from response [llm/templates.py:23]() |
| `extract_last` | `Optional[bool]` | Extract last fenced code block from response [llm/templates.py:24]() |
| `schema_object` | `Optional[dict]` | JSON schema for structured output [llm/templates.py:25]() |
| `fragments` | `Optional[List[str]]` | Fragment references for prompt [llm/templates.py:26]() |
| `system_fragments` | `Optional[List[str]]` | Fragment references for system prompt [llm/templates.py:27]() |
| `tools` | `Optional[List[str]]` | Tool names to register [llm/templates.py:28]() |
| `functions` | `Optional[str]` | Python code defining inline functions [llm/templates.py:29]() |

The `_functions_is_trusted` field [llm/templates.py:40]() is set during initialization [llm/templates.py:36-40]() and controls whether the `functions` field can execute Python code. This field is deliberately excluded from the Pydantic model configuration to prevent YAML files from overriding it.

Sources: [llm/templates.py:1-93](), [docs/templates.md:1-185]()

## Template Storage and Discovery

Templates are stored as YAML files in a dedicated directory within the LLM user directory. The system discovers templates by scanning this directory and through plugin-registered loaders.

```mermaid
graph TB
    UserDir["user_dir()"] --> TemplatesDir["templates/"]
    TemplatesDir --> Yaml1["template1.yaml"]
    TemplatesDir --> Yaml2["template2.yaml"]
    TemplatesDir --> YamlN["template_n.yaml"]
    
    subgraph "YAML File Structure"
        YamlContent["name: example<br/>prompt: 'Text with $input'<br/>system: 'System prompt'<br/>model: 'gpt-4o'<br/>defaults:<br/>  param1: value1"]
    end
    
    Yaml1 -. "parsed by" .-> YamlContent
    
    CLI_List["llm templates list"] -. "reads" .-> TemplatesDir
    CLI_Path["llm templates path"] -. "returns" .-> TemplatesDir
    CLI_Edit["llm templates edit name"] -. "opens" .-> Yaml1
```

**Template Discovery Process:**

1. **Local Directory**: The template directory is located under `user_dir() / "templates"`
2. **YAML Files**: All `.yaml` files in this directory are discovered and parsed
3. **File Naming**: The template name matches the filename without the `.yaml` extension
4. **Plugin Loaders**: Plugins can register custom prefixes via the template loader hook mechanism

**Template Management Commands:**

| Command | Function |
|---------|----------|
| `llm templates list` | List all available templates |
| `llm templates path` | Show templates directory path |
| `llm templates show <name>` | Display template contents |
| `llm templates edit <name>` | Open template in the system editor |
| `llm templates loaders` | List plugin-registered loaders |

Sources: [tests/test_templates.py:52-85](), [docs/templates.md:110-138]()

## Template Variable System

The Template System uses Python's `string.Template` class for variable substitution with a special `$variable` syntax.

```mermaid
graph TB
    PromptText["Template prompt:<br/>'Summarize $input in style of $voice'"] --> Evaluate["Template.evaluate(input, params)"]
    Defaults["defaults:<br/>  voice: 'GlaDOS'"] --> Evaluate
    CLIParams["CLI params:<br/>  voice: 'Yoda'"] --> Evaluate
    Input["User input:<br/>'hello world'"] --> Evaluate
    
    Evaluate --> Interpolate["Template.interpolate(text, merged_params)"]
    Interpolate --> ExtractVars["Template.extract_vars(string_template)"]
    ExtractVars --> CheckMissing{"All variables<br/>provided?"}
    
    CheckMissing -->|No| RaiseMissing["Raise Template.MissingVariables"]
    CheckMissing -->|Yes| Substitute["string_template.substitute(**params)"]
    
    Substitute --> FinalPrompt["'Summarize hello world in style of Yoda'"]
```

**Variable Resolution Logic:**

The `evaluate()` method [llm/templates.py:42-60]() handles variable substitution with the following precedence:

1. **Input Variable**: User's input is bound to `$input` [llm/templates.py:47]()
2. **CLI Parameters**: Values passed via execution flags
3. **Defaults**: Values defined in the template's `defaults:` field [llm/templates.py:48-51]()
4. **Missing Check**: If any referenced variables remain unresolved, a `Template.MissingVariables` exception is raised [llm/templates.py:79-83]()

**Variable Extraction & Escaping:**

- The `extract_vars()` static method [llm/templates.py:87-93]() uses regular expressions on `string.Template` objects to discover all identifier names.
- To include literal `$` characters in templates, use `$$` which evaluates to a single `$` [docs/templates.md:36-39]().
- The `vars()` method [llm/templates.py:62-69]() returns the set of all variable names across `prompt` and `system`.

Sources: [llm/templates.py:42-93](), [tests/test_templates.py:17-50]()

## Template Loading Mechanisms

Templates can be loaded from multiple sources including local paths, direct YAML strings, HTTP URLs, and plugin-registered loaders.

```mermaid
graph TB
    TemplateArg["-t/--template argument"] --> CheckType{"Template source type?"}
    
    CheckType -->|"Alias name"| LoadAlias["Read from templates/name.yaml"]
    CheckType -->|"File path"| LoadFile["Load from pathlib.Path"]
    CheckType -->|"URL (https://)"| LoadURL["HTTP GET request"]
    CheckType -->|"Plugin prefix"| LoadPlugin["Plugin loader registry"]
    CheckType -->|"Direct YAML"| LoadDirect["Parse YAML string"]
    
    LoadAlias --> ParseYAML["yaml.safe_load()"]
    LoadFile --> ParseYAML
    LoadURL --> ParseYAML
    LoadPlugin --> ParseYAML
    LoadDirect --> ParseYAML
    
    ParseYAML --> CreateTemplate["Template(**data)"]
    CreateTemplate --> TrustCheck{"Source trusted?"}
    
    TrustCheck -->|"Local / Alias"| SetTrusted["_functions_is_trusted = True"]
    TrustCheck -->|"URL / Plugin"| SetUntrusted["_functions_is_trusted = False"]
```

**Trust Flag and Safety:**

- Templates loaded from local files or aliases set `_functions_is_trusted = True`.
- Templates loaded via URLs or plugins set `_functions_is_trusted = False` to ignore any embedded `functions:` blocks and prevent arbitrary code execution [docs/templates.md:94]().
- YAML content is parsed securely across all loading entrypoints using `yaml.safe_load()`.

Sources: [docs/templates.md:78-95](), [llm/templates.py:36-41]()

## Template Execution and Chat Integration

Templates integrate directly into execution lifecycles, configuring system prompts, regular prompts, tools, fragments, and schemas prior to model invocation.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI / prompt"
    participant Template as "Template.evaluate()"
    participant Model as "Model.prompt()"
    
    User->>CLI: llm -t template_name "input"
    CLI->>Template: evaluate(user_input, params)
    Template-->>CLI: (interpolated_prompt, interpolated_system)
    
    Note over CLI: Apply template configuration:<br/>- model<br/>- options<br/>- tools<br/>- schema_object<br/>- fragments
    
    CLI->>Model: prompt(final_prompt, system=final_system, ...)
    Model-->>User: Response
```

**Chat and Tool Integration:**

When templates are used in interactive chat sessions (e.g., via `llm chat -t <template>`), they configure the session parameters and load associated tools (such as `llm_time` or `llm_version`) into the underlying logging and execution structures [tests/test_chat_templates.py:69-103](). System fragments attached via templates are applied correctly to the initial turn of conversations [tests/test_chat_templates.py:37-66]().

Sources: [tests/test_chat_templates.py:1-103](), [docs/templates.md:1-185]()

## Template Saving Workflow

The `--save` flag allows capturing an active command-line prompt configuration directly into a reusable template YAML file [docs/templates.md:12-22]().

```mermaid
graph TB
    User["llm 'prompt' -m model --system sys --save name"] --> ValidateSave["Validate --save not combined<br/>with --template or --continue"]
    ValidateSave --> BuildDict["Build dictionary of parameters"]
    
    BuildDict --> AddModel["Add model, prompt, system"]
    BuildDict --> AddParams["Add defaults, options, schema_object"]
    BuildDict --> AddExtensions["Add tools, functions, attachments, fragments"]
    
    AddExtensions --> YAMLDump["yaml.safe_dump()"]
    YAMLDump --> WritePath["Write to templates/name.yaml"]
```

**Persisted Settings:**

The `--save` mechanism correctly preserves model options (including enums like reasoning effort), schemas (`schema_object`), fragments, system fragments, tools, and attachments into the serialized YAML structure [tests/test_templates.py:87-180]().

Sources: [tests/test_templates.py:87-180](), [docs/templates.md:12-61]()

---

# Page: Schema System and Structured Output

# Schema System and Structured Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/schemas.md](docs/schemas.md)
- [docs/templates.md](docs/templates.md)
- [llm/templates.py](llm/templates.py)
- [llm/utils.py](llm/utils.py)
- [tests/test_templates.py](tests/test_templates.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



## Purpose and Scope

The schema system enables LLM to request structured JSON output from language models by providing a JSON schema specification. This ensures the model's response conforms to a defined structure, making it reliable for programmatic consumption. Models from OpenAI, Anthropic, and Google Gemini support this capability.

For information about tool calling and function execution, see [Tool System and Function Calling](#5.1). For template management, see [Template System](#5.2).

Sources: [docs/schemas.md:1-10]()

---

## Overview of Schema Support

The schema system allows you to specify the structure of the JSON response you expect from a model. When a schema is provided, compatible models will return JSON that strictly adheres to that schema, rather than generating free-form text.

**Supported Models**: Only models with `supports_schema = True` can use schemas. This includes:
- OpenAI models (via default plugin)
- Anthropic models (via `llm-anthropic` plugin)
- Google Gemini models (via `llm-gemini` plugin)

Sources: [docs/schemas.md:5-7](), [llm/models.py:1754-1755]()

---

## Schema Specification Methods

### Direct JSON Schema

You can pass a complete JSON schema directly to the `--schema` option:

```bash
llm --schema '{
  "type": "object",
  "properties": {
    "name": {"type": "string"},
    "age": {"type": "integer"}
  }
}' 'invent a person'
```

The JSON schema follows the [JSON Schema specification](https://json-schema.org/).

Sources: [docs/schemas.md:21-34]()

### Schema Files

Schemas can be stored in files and referenced by path:

```bash
llm --schema person.schema.json 'invent a person'
```

This is useful for complex schemas that are reused frequently. The schema file should contain valid JSON.

Sources: [docs/schemas.md:52-54]()

### Concise Schema DSL

LLM provides a custom Domain-Specific Language (DSL) implemented via `schema_dsl()` for defining schemas using a concise syntax:

```bash
llm --schema 'name, age int' 'invent a person'
```

This generates a JSON schema equivalent to:

```json
{
  "type": "object",
  "properties": {
    "name": {"type": "string"},
    "age": {"type": "integer"}
  },
  "required": ["name", "age"]
}
```

**DSL Syntax Rules**:
- Fields are comma-separated or newline-separated
- Field names followed by type specifiers: `string` (default), `int`, `integer`, `float`, `number`, `bool`, `boolean`
- Optional descriptions can be added with a colon (`name: full name`)

Sources: [tests/test_utils.py:151-199](), [docs/schemas.md:21-24]()

### Schema Multi for Arrays

The `--schema-multi` option wraps a schema using `multi_schema()` to expect an array of items matching that schema:

```bash
llm --schema-multi 'name, bio' 'invent three dogs'
```

This generates a schema with an `items` array property where each item matches the provided schema structure.

**Diagram: Schema Multi Transformation (Natural Language to Code Entity Space)**

```mermaid
graph LR
    UserCommand["CLI Command '--schema-multi'"] --> ResolveSchema["llm.utils.resolve_schema_input()"]
    ResolveSchema --> SchemaDSL["llm.utils.schema_dsl()"]
    SchemaDSL --> BaseSchema["Base JSON Schema dict"]
    BaseSchema --> MultiSchema["llm.utils.multi_schema()"]
    MultiSchema --> FinalSchema["Wrapped Array Schema dict"]
```

Sources: [docs/schemas.md:42-67](), [llm/utils.py:1-205]()

### Schemas in Templates

Schemas can be saved as part of templates for reuse:

```bash
llm --schema dogs.schema.json --save dogs
llm -t dogs 'invent two dogs'
```

When a template contains a schema, it is automatically applied to prompts using that template. The schema is stored in the template's YAML file under the `schema_object` key (managed by `llm.templates.Template`).

Sources: [llm/templates.py:25-25](), [docs/templates.md:50-54]()

---

## Schema Processing Pipeline and Pydantic Support

**Diagram: Schema Resolution and Execution Flow**

```mermaid
sequenceDiagram
    participant User as CLI or Python API
    participant Resolver as llm.utils.resolve_schema_input
    participant Prompt as llm.models.Prompt
    participant Model as llm.models.Model
    participant Response as llm.models.Response
    
    User->>Resolver: schema_input (JSON, file, DSL, template)
    Resolver-->>User: Resolved dict schema
    User->>Prompt: new Prompt(schema=...)
    Prompt->>Prompt: Convert Pydantic BaseModel if needed
    User->>Model: model.prompt(prompt)
    Model->>Model: check model.supports_schema
    Model->>Response: Execute and parse structured output
    Response->>Response: store response_json
```

### Pydantic Model Support

The schema system accepts Pydantic `BaseModel` classes in addition to raw JSON schemas. When a Pydantic model is passed, it is automatically converted to a JSON schema using Pydantic's schema generation methods.

Sources: [llm/models.py:362-364](), [docs/schemas.md:9-9]()

---

## Schema Storage and Deduplication

### Database Schema

Schemas are stored in the `schemas` table in `logs.db` with content-based deduplication:

| Column | Type | Description |
|--------|------|-------------|
| `id` | TEXT | SHA-256 hash of schema JSON |
| `content` | TEXT | JSON schema content |

**Diagram: Schema Storage Architecture**

```mermaid
graph TB
    ResponseObj["llm.models.Response"] --> SchemaDict["prompt.schema"]
    SchemaDict --> MakeSchemaID["llm.utils.make_schema_id()"]
    MakeSchemaID --> HashID["SHA-256 Hash ID"]
    HashID --> SchemasTable["SQLite Table 'schemas'"]
    SchemasTable --> ForeignConstraint["Foreign Key schema_id"]
    ForeignConstraint --> ResponsesTable["SQLite Table 'responses'"]
```

Sources: [llm/models.py:825-828](), [llm/utils.py:1-205]()

---

## Integration with Model Execution

### Model Capability Check

Before execution, the system validates that the model supports schemas:

```python
if self.prompt.schema and not self.model.supports_schema:
    raise ValueError(f"{self.model} does not support schemas")
```

This validation occurs in `_BaseResponse.__init__`, preventing incompatible models from attempting schema-based generation.

Sources: [llm/models.py:673-674]()

### Response Storage

When a response is logged to the database:
1. Schema is inserted into the `schemas` table (using `ignore=True` for deduplication).
2. Schema ID is stored in `responses.schema_id`.
3. Actual parsed JSON response is stored in `responses.response_json`.

Sources: [llm/models.py:825-828](), [llm/models.py:866-891]()

---

## Retrieving Schema-Based Results

### Filtering and Data Extraction

The `llm logs` command can filter responses that used a specific schema:

```bash
llm logs --schema 'name, age int'
```

Special output modes extract JSON data directly:
- `--data`: Output newline-delimited JSON objects.
- `--data-array`: Output a single JSON array.
- `--data-key KEY`: Extract objects from a nested array at `response[KEY]`.
- `--data-ids`: Attach `response_id` and `conversation_id` to each object.

Sources: [docs/schemas.md:145-150](), [llm/cli.py:1818-1843]()

---

## Schema Processing Utilities

Key utility functions in `llm/utils.py` support the schema subsystem:
- `resolve_schema_input()`: Parses schema input from strings, files, or templates.
- `schema_dsl()`: Converts the concise DSL string into a valid JSON schema dictionary.
- `multi_schema()`: Wraps a schema into an array schema for `--schema-multi`.
- `make_schema_id()`: Computes the content-addressed SHA-256 hash ID for a schema.

Sources: [llm/utils.py:1-205](), [tests/test_utils.py:151-199]()

---

# Page: Fragments and Attachments

# Fragments and Attachments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/changelog.md](docs/changelog.md)
- [docs/fragments.md](docs/fragments.md)
- [pyproject.toml](pyproject.toml)
- [tests/test_async_parity.py](tests/test_async_parity.py)
- [tests/test_attachments.py](tests/test_attachments.py)
- [tests/test_fragments_cli.py](tests/test_fragments_cli.py)
- [tests/test_llm_logs.py](tests/test_llm_logs.py)
- [tests/test_openai_messages.py](tests/test_openai_messages.py)
- [tests/test_parts.py](tests/test_parts.py)

</details>



This page explains LLM's system for including reusable text content (**fragments**) via `-f` and `--sf`, and multi-modal binary inputs (**attachments**) via `-a` for images, audio, and PDFs in prompts. Fragments deduplicate repeated context in the database, while attachments pass binary data to multi-modal models.

Sources: [docs/fragments.md:1-15](), [tests/test_attachments.py:32-60]()

## Overview of Fragments and Attachments

Fragments and attachments serve different functional roles in prompt composition:
- **Fragments**: Reusable text snippets loaded from files, URLs, stdin, database aliases, or custom plugins. They are concatenated with the prompt text and deduplicated in storage by their SHA-256 content hash (`[docs/fragments.md:4-17]`).
- **Attachments**: Binary assets (images, audio, video, PDFs) processed alongside text by multi-modal model implementations (`[tests/test_attachments.py:32-60]()`).

Sources: [docs/fragments.md:4-17](), [tests/test_attachments.py:32-60]()

## Fragment System

### Fragment Resolution and Code Entity Mapping

When a user specifies `-f/--fragment` or `--sf/--system-fragment` on the CLI or via the Python API, LLM resolves the source string through several fallback checks.

Diagram: Fragment Resolution Flow (Natural Language to Code Entities)

```mermaid
flowchart TD
    NL["User Flag \"-f <source>\""] --> CLI["cli.cli() / prompt_command()"]
    CLI --> CodeFn["llm.cli.resolve_fragments()"]
    
    sub-graph CodeEntitySpace ["Code Entity Space"]
        CodeFn --> CheckHTTP{"urlparse().scheme in (\"http\", \"https\")"}
        CheckHTTP -->|Yes| FetchHTTP["httpx.Client.get()<br/>[docs/fragments.md:28-34]()"]
        CheckHTTP -->|No| CheckStdin{"source == \"-\""}
        CheckStdin -->|Yes| ReadStdin["sys.stdin.read()<br/>[docs/fragments.md:42-46]()"]
        CheckStdin -->|No| CheckPlugin{"':' in source and<br/>has_plugin_prefix()"}
        CheckPlugin -->|Yes| PluginLoader["get_fragment_loaders()[prefix]()<br/>[docs/fragments.md:16-17]()"]
        CheckPlugin -->|No| CheckDB["Query fragments table<br/>by alias or hash"]
        CheckDB -->|Not Found| CheckPath["pathlib.Path.read_text()<br/>[docs/fragments.md:13]()"]
    end
    
    FetchHTTP --> CreateFrag["llm.Fragment()"]
    ReadStdin --> CreateFrag
    PluginLoader --> CreateFrag
    CheckDB --> CreateFrag
    CheckPath --> CreateFrag
    CreateFrag --> ReturnList["Return List[Fragment]"]
```
Sources: [docs/fragments.md:10-17](), [tests/test_fragments_cli.py:130-172]()

### Database Storage and Deduplication

Stored fragments reside in the `fragments` table, indexed by content hash (`[docs/fragments.md:15]()`). Cross-references link prompts to fragments using associative tables (`[docs/fragments.md:4-8]()`).

```mermaid
erDiagram
    fragments ||--o{ fragment_aliases : "has"
    fragments ||--o{ prompt_fragments : "referenced_by"
    fragments ||--o{ system_fragments : "referenced_by"
    
    fragments {
        text id PK
        text content
        text hash UK "SHA-256 content hash"
        text source "URL or file path"
    }
    
    fragment_aliases {
        int id PK
        text fragment_id FK
        text alias UK
    }
    
    prompt_fragments {
        text response_id FK
        text fragment_id FK
        int order
    }
```
Sources: [docs/fragments.md:4-15](), [tests/test_fragments_cli.py:72-128]()

### Fragment Aliases and Browsing

Aliases allow users to reference frequently used text blocks via short names instead of long SHA-256 hashes (`[docs/fragments.md:14]`). Managed through `llm fragments set`, `llm fragments remove`, and `llm fragments` (`[docs/fragments.md:89-147]()`).

Sources: [docs/fragments.md:89-147](), [tests/test_fragments_cli.py:14-71]()

### Fragments in Chat Sessions

Interactive chat sessions (`llm chat`) support the `!fragment` command or inline `-f` flags to inject dynamic context mid-conversation (`[docs/fragments.md:50-83]()`).

Sources: [docs/fragments.md:50-83](), [tests/test_fragments_cli.py:130-146]()

---

## Attachment System

### Attachment Resolution and Validation

Attachments encapsulate binary content, file paths, or URLs for multi-modal consumption (`[tests/test_attachments.py:32-60]()`).

Diagram: Attachment Processing & Model Validation

```mermaid
flowchart TD
    NL["User Flag \"-a <path_or_url>\""] --> CLI["cli.cli() / prompt_command()"]
    CLI --> CodeModel["llm.Attachment()"]
    
    sub-graph CodeEntitySpace ["Code Entity Space"]
        CodeModel --> ResolveType["Attachment.resolve_type()<br/>mimetype_from_path() / mimetype_from_string()"]
        ResolveType --> Validate["Model._validate_attachments()<br/>[tests/test_attachments.py:164-191]()"]
        Validate --> CheckSupported{"Attachment MIME type<br/>in Model.attachment_types?"}
        CheckSupported -->|No| RaiseErr["Raise ValueError(\"This model does not support attachments\")"]
        CheckSupported -->|Yes| StoreDB["LogStore.log_to_db()<br/>[tests/test_attachments.py:47-60]()"]
    end
    
    StoreDB --> Execution["Send payload to LLM Provider API"]
```
Sources: [tests/test_attachments.py:32-191](), [tests/test_parts.py:93-128]()

### MIME Type Handling

LLM determines MIME types automatically using file extensions (`mimetype_from_path()`) or byte signatures (`mimetype_from_string()`), or overrides them explicitly via `--at/--attachment-type` (`[tests/test_attachments.py:32-45]()`).

Sources: [tests/test_attachments.py:32-162](), [tests/test_parts.py:93-128]()

---

## Fragment Loaders (Plugin System)

Plugins extend fragment resolution through the `register_fragment_loaders` hook (`[docs/fragments.md:173-185]()`). Custom loaders return `Fragment` or `Attachment` objects prefixed by the plugin identifier (`[docs/fragments.md:16-17]()`).

Sources: [docs/fragments.md:173-185](), [tests/test_fragments_cli.py:148-172]()

---

## Command Reference

### Fragment Commands
| Command | Purpose |
| :--- | :--- |
| `llm -f <source>` | Include fragment in prompt |
| `llm --sf <source>` | Include fragment in system prompt |
| `llm fragments` | List stored fragments and aliases |
| `llm fragments set <alias> <source>` | Assign an alias to a fragment |
| `llm fragments remove <alias>` | Remove a fragment alias |

### Attachment Commands
| Command | Purpose |
| :--- | :--- |
| `llm -a <source>` | Attach an image, audio, or PDF file/URL |
| `llm --at <source> <type>` | Attach with an explicit MIME type |
| `cat file \| llm -a -` | Pipe binary attachment via standard input |

Sources: [docs/fragments.md:21-48](), [tests/test_attachments.py:32-45]()

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/logging.md](docs/logging.md)
- [llm/migrations.py](llm/migrations.py)

</details>



The LLM system implements robust data persistence for conversation logs, vector embeddings, and user configuration. Data is stored in platform-specific user directories managed through SQLite databases and structured configuration files. 

For detailed information, refer to the child pages:
- **[Logging System and Database Schema](#6.1)**: Documenting `logs.db`, the content-addressed message store, FTS search, and schema migrations (`llm/migrations.py`).
- **[Embedding System](#6.2)**: Explaining vector embeddings, `embeddings.db`, batch processing, collections, and similarity search.
- **[Configuration Files](#6.3)**: Detailing `keys.json`, `aliases.json`, `model_options.json`, and template directories.

## User Data Directory and Storage Architecture

LLM centralizes all persistent state within a single user data directory. The path can be discovered or overridden via environment variables or CLI utilities.

```mermaid
graph TB
    subgraph "User Data Directory"
        UserDir["LLM User Directory"]
        LogsDB["logs.db<br/>(conversations, responses, tools)"]
        EmbedDB["embeddings.db<br/>(vector collections)"]
        KeysJson["keys.json<br/>(API keys)"]
        AliasesJson["aliases.json<br/>(model aliases)"]
        ModelOptions["model_options.json<br/>(defaults)"]
        TemplatesDir["templates/<br/>(prompt templates)"]
    end
    
    UserDir --> LogsDB
    UserDir --> EmbedDB
    UserDir --> KeysJson
    UserDir --> AliasesJson
    UserDir --> ModelOptions
    UserDir --> TemplatesDir
```

Sources: [docs/logging.md:1-16]()

## Core Persistence Subsystems

### Logging System

The logging subsystem records interactions to `logs.db` by default. It manages conversations, responses, token usage metrics, and prompt attachments. 

For full details on the logging architecture, FTS5 search indexing, and migration history, see [Logging System and Database Schema](#6.1).

Sources: [docs/logging.md:1-47](), [llm/migrations.py:1-53]()

### Embedding System

Vector embeddings and semantic search collections are managed in a separate database (`embeddings.db`). This supports high-performance similarity search and batch embedding operations via `llm embed`.

For details on embedding models and storage, see [Embedding System](#6.2).

Sources: [docs/logging.md:1-14]()

### Configuration Management

User preferences, API keys, custom aliases, and system prompts are stored as lightweight JSON files or template text files within the data directory.

For details on configuration file formats, see [Configuration Files](#6.3).

Sources: [docs/logging.md:1-16]()

---

# Page: Logging System and Database Schema

# Logging System and Database Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/logging.md](docs/logging.md)
- [llm/embeddings_migrations.py](llm/embeddings_migrations.py)
- [llm/migrations.py](llm/migrations.py)
- [tests/test_fragments_cli.py](tests/test_fragments_cli.py)
- [tests/test_llm_logs.py](tests/test_llm_logs.py)
- [tests/test_migrate.py](tests/test_migrate.py)

</details>



## Purpose and Scope

This document explains the `logs.db` SQLite database used by LLM to persist all prompt interactions, the schema of its tables, and the mechanisms for controlling logging behavior and querying logged data. The logging system enables conversation continuation, historical analysis, fragment deduplication, and tool execution tracking.

For low-level programmatic details regarding the storage API, message structures, and incremental logging, see the child page: [LogStore API (llm/logs.py)](#6.1.1). For information about embedding storage, see [Embedding System](#6.2). For configuration files like `keys.json` and `aliases.json`, see [Configuration Files](#6.3).

Sources: [docs/logging.md:1-20](), [llm/migrations.py:1-33]()

## Database Location and Setup

### Default Location

The logs database is stored at `~/.llm/logs.db` by default, within the user directory determined by the environment configuration.

Sources: [docs/logging.md:4-15]()

### Custom Database Path

You can specify an alternative database location using options with prompt and log commands [docs/logging.md:6-10](). The database is automatically created and migrated upon access using `llm/migrations.py`:

```python
db = sqlite_utils.Database(log_path)
migrate(db)
```

Sources: [llm/migrations.py:8-22](), [tests/test_llm_logs.py:23-43]()

## Database Schema Overview

The logs database consists of multiple tables organized into functional groups: conversation/response tracking, fragment management, schema storage, and tool execution tracking.

### Architecture: Natural Language Space to Code Entity Space

```mermaid
graph TD
    subgraph "Natural Language Space"
        CLI_PROMPT["CLI Prompt Execution"]
        LOG_QUERY["Log Querying & Search"]
    end

    subgraph "Code Entity Space"
        CLI["llm/cli.py"]
        MIG["llm/migrations.py"]
        SQL["sqlite_utils.Database"]
        DB[("logs.db")]
        
        subgraph "Tables"
            CONV["conversations"]
            RESP["responses"]
            FTS["responses_fts"]
        end
    end

    CLI_PROMPT -->|invokes| CLI
    LOG_QUERY -->|reads| CLI
    CLI -->|calls migrate()| MIG
    MIG -->|applies schema via| SQL
    SQL -->|persists to| DB
    DB --> CONV
    DB --> RESP
    DB --> FTS
```
Sources: [llm/migrations.py:1-210](), [tests/test_migrate.py:29-58]()

```mermaid
erDiagram
    conversations ||--o{ responses : "contains"
    responses ||--o{ prompt_fragments : "has"
    responses ||--o{ system_fragments : "has"
    responses ||--o{ prompt_attachments : "has"
    responses ||--o{ tool_calls : "contains"
    responses ||--o{ tool_results : "contains"
    responses ||--o| schemas : "uses"
    
    fragments ||--o{ prompt_fragments : "referenced_by"
    fragments ||--o{ system_fragments : "referenced_by"
    fragments ||--o{ fragment_aliases : "has"
    
    attachments ||--o{ prompt_attachments : "referenced_by"
    attachments ||--o{ tool_results_attachments : "referenced_by"
    
    tools ||--o{ tool_responses : "available_in"
    tools ||--o{ tool_calls : "called_as"
    tools ||--o{ tool_results : "produces"
    
    responses ||--o{ tool_responses : "has_available"
    tool_results ||--o{ tool_results_attachments : "has"
    
    conversations {
        string id PK "ULID"
        string name "Truncated first prompt"
        string model "Model ID"
    }
    
    responses {
        int id PK
        string conversation_id FK
        string model "Model ID"
        string resolved_model "Actual model used"
        text prompt "User prompt text"
        text system "System prompt text"
        text prompt_json "Full API request"
        text options_json "Model options"
        text response "Response text"
        text response_json "Full API response"
        int duration_ms "Response time"
        string datetime_utc "Timestamp"
        int input_tokens "Prompt tokens"
        int output_tokens "Response tokens"
        text token_details "Detailed token usage"
        string schema_id FK "JSON schema ID"
    }
    
    fragments {
        int id PK
        text content "Fragment text"
        string hash "MD5 hash for dedup"
        text source "Original location"
    }
    
    fragment_aliases {
        int id PK
        int fragment_id FK
        string alias "User-friendly name"
    }
    
    schemas {
        string id PK "MD5 hash"
        text content "JSON schema"
    }
    
    attachments {
        int id PK
        string type "MIME type"
        text path "File path"
        text url "URL"
        blob content "Binary data"
    }
    
    tools {
        int id PK
        string hash "Tool definition hash"
        string name "Tool name"
        string plugin "Plugin name"
        text description "Tool description"
        text input_schema "JSON schema for args"
    }
    
    tool_calls {
        int id PK
        int response_id FK
        int tool_id FK
        string name "Tool name called"
        text arguments "JSON arguments"
        string tool_call_id "API tool call ID"
    }
    
    tool_results {
        int id PK
        int response_id FK
        int tool_id FK
        string name "Tool name"
        text output "Result text"
        string tool_call_id "API tool call ID"
        text exception "Error message if failed"
    }
```

Sources: [llm/migrations.py:1-259](), [tests/test_migrate.py:28-36]()

## Core Tables and Migrations

The database schema evolves through versioned migration functions defined in `llm/migrations.py`. Core tables include `conversations` and `responses`, alongside virtual tables for full-text search (`responses_fts`) [llm/migrations.py:175-207]().

For a detailed walkthrough of how the `LogStore` class interacts with these tables for incremental logging, hashing contracts, and reading conversations back, see [LogStore API (llm/logs.py)](#6.1.1).

Sources: [llm/migrations.py:175-207](), [tests/test_migrate.py:29-34]()

## Logging Control

Logging can be configured globally or per-prompt using flags [docs/logging.md:17-35](). 

- Turn logging off globally: `llm logs off` [docs/logging.md:22-26]()
- Turn logging on globally: `llm logs on` [docs/logging.md:31-35]()
- Force logging for an individual prompt: `--log` [docs/logging.md:27-30]()
- Skip logging for an individual prompt: `--no-log` or `-n` [docs/logging.md:17-20]()

Sources: [docs/logging.md:17-35]()

## Querying and Backup

Logs can be queried via the CLI using various filters such as model, conversation ID, tool usage, full-text search (`-q`), and response IDs [docs/logging.md:53-212](). FTS5 is used for high-performance relevance-ranked searching across prompts and responses [docs/logging.md:174-194]().

Backups can be performed cleanly using SQLite-backed commands [docs/logging.md:1-10]() integrated into the CLI toolset.

Sources: [docs/logging.md:53-212]()

---

# Page: LogStore API (llm/logs.py)

# LogStore API (llm/logs.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llm/logs.py](llm/logs.py)
- [tests/test_chain_callbacks.py](tests/test_chain_callbacks.py)
- [tests/test_incremental_logging.py](tests/test_incremental_logging.py)
- [tests/test_logs_store.py](tests/test_logs_store.py)

</details>



## Purpose and Scope

This document provides a technical deep dive into `llm/logs.py`, which implements content-addressed storage for conversation message trees [llm/logs.py:1-17](). It covers the hashing contract, the `LogStore` class implementation, writing and reading back conversation chains, fragment deduplication, attachment handling, and incremental logging.

Sources: `llm/logs.py:1-17`

---

## 1. The Content-Addressed Hashing Contract

Conversations are modeled as a parent-linked tree of `:class:`llm.Message`` objects [llm/logs.py:3](). Each message is uniquely identified by a cryptographic hash covering its canonical content and its parent's hash [llm/logs.py:3-8](). This ensures that shared conversation prefixes automatically deduplicate to shared database rows without explicit comparison [llm/logs.py:5-8]().

### Hashing Functions

- `canonical_json(obj)`: Serializes an object into a deterministic JSON string with sorted keys, compact separators, and unescaped non-ASCII characters [llm/logs.py:61-73](). This guarantees that equivalent data structures produce identical byte streams.
- `content_hash(obj)`: Produces a tagged BLAKE2b hash (`HASH_PREFIX = "b2:"`, `_DIGEST_SIZE = 16`) over the canonical JSON representation [llm/logs.py:46-83]().
- `_canonical_attachment(attachment)`: Computes the hashed identity of an attachment based on its byte content (via SHA-256), file path, or URL, combined with its resolved media type [llm/logs.py:85-120]().
- `message_hash(message, parent_hash)`: Combines a message's dictionary representation (including its parts and resolved attachments) with the `parent_hash` to generate its unique node identity [llm/logs.py:123-141]().

```mermaid
graph TD
    sub5["Message Object" --> message_hash]
    sub1["MessageContent" --> canonical_json]
    sub2["canonical_json" --> content_hash]
    sub3["content_hash" --> hash_result["b2:... Tagged Hash"]]
    sub4["ParentHash" --> message_hash]
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 1: Hashing flow from message objects to content-addressed identifiers (`message_hash`, `content_hash`, `canonical_json`).*

Sources: `llm/logs.py:46-141`, `tests/test_logs_store.py:71-141`

---

## 2. The LogStore Class and Database Schema

The `LogStore` class wraps a `sqlite_utils.Database` instance and applies outstanding database migrations via `migrate(db)` upon initialization [llm/logs.py:143-156](). 

The new content-addressed schema introduces tables such as `messages`, `parts`, `part_attachments`, `part_fragments`, `turns`, `turn_tools`, `turn_fragments`, and `threads`, while leaving pre-existing legacy logging tables (`conversations`, `responses`, etc.) completely untouched to ensure backward compatibility [tests/test_logs_store.py:37-60]().

```mermaid
graph LR
    sub1[LogStore] -->|__init__| migrate["migrate(db)"]
    migrate --> db["sqlite_utils.Database"]
    db --> tables["New Tables: messages, parts, threads, turns"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Architecture mapping: `LogStore` initialization and database migration pipeline.*

Sources: `llm/logs.py:143-156`, `tests/test_logs_store.py:37-65`, `tests/test_logs_store.py:146-164`

---

## 3. Writing Threads, Turns, and Messages

Writing data to the store is handled primarily through `LogStore.ensure_chain()` [llm/logs.py:159-184](). 

### Key Writing Operations

- `LogStore.ensure_chain(messages, parent=None, fragments=None)`: Stores a sequence of messages as a chain, returning the hash of the tip message [llm/logs.py:159-184](). Messages that already exist in the store are skipped, enabling efficient incremental logging and conversation forking [llm/logs.py:165-171]().
- `LogStore._fragment_map(fragments)`: Maps fragment content to its respective database ID, registering any newly introduced fragments [llm/logs.py:186-187](). Fragments allow large context inputs (such as novel texts) to be stored once while being referenced across multiple messages [llm/logs.py:173-178]().

```mermaid
graph TD
    subgraph NaturalLanguage["Conversation History Space"]
        NL_Msgs["List of llm.Message Objects"]
        NL_Frags["Optional Fragments / Context"]
    end

    subgraph CodeSpace["Code Entity Space (llm/logs.py)"]
        NL_Msgs --> EC_Ensure["LogStore.ensure_chain()"]
        NL_Frags --> EC_Frag["LogStore._fragment_map()"]
        EC_Ensure --> EC_Msg["LogStore._ensure_message()"]
        EC_Frag --> EC_Msg
        EC_Msg --> EC_Hash["message_hash()"]
        EC_Hash --> DB["SQLite Database (logs.db)"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 2: Bridging conversation chains to database persistence via `LogStore.ensure_chain()` and `message_hash()`.*

Sources: `llm/logs.py:159-187`, `tests/test_logs_store.py:169-211`

---

##  4. Reading Back Conversations

Conversations stored as content-addressed message trees can be reconstructed back into ordered message chains using `LogStore.load_chain()` [tests/test_logs_store.py:169-179]().

- `LogStore.load_chain(tip_hash)`: Traces backward from the given `tip_hash` through parent links, collecting message rows, parts, and referenced fragments, and instantiating fully hydrated `:class:`llm.Message` objects.
- Passing `None` to `load_chain()` returns an empty list [tests/test_logs_store.py:178-179]().

Sources: `tests/test_logs_store.py:169-211`

---

## 5. Incremental Logging and Verification

The log store supports incremental persistence during multi-turn interactions, tool execution loops, and error/interrupt states [tests/test_incremental_logging.py:14-112](). 

- **Incremental Commits**: Completed rounds in tool chains are committed to `logs.db` prior to executing subsequent steps or tool calls, ensuring that progress is preserved even if a model invocation fails or is interrupted by the user [tests/test_incremental_logging.py:107-111]().
- `LogStore.verify()`: Re-derives message and attachment hashes from the underlying content to detect any external tampering or missing path-backed files [llm/logs.py:15-16](), [llm/logs.py:89-95]().

Sources: `llm/logs.py:15-16`, `llm/logs.py:85-120`, `tests/test_incremental_logging.py:14-158`

---

# Page: Embedding System

# Embedding System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/embeddings/cli.md](docs/embeddings/cli.md)
- [docs/embeddings/index.md](docs/embeddings/index.md)
- [docs/embeddings/python-api.md](docs/embeddings/python-api.md)
- [docs/embeddings/storage.md](docs/embeddings/storage.md)
- [docs/embeddings/writing-plugins.md](docs/embeddings/writing-plugins.md)
- [llm/embeddings.py](llm/embeddings.py)
- [tests/test_embed.py](tests/test_embed.py)
- [tests/test_embed_cli.py](tests/test_embed_cli.py)
- [tests/test_encode_decode.py](tests/test_encode_decode.py)

</details>



## Purpose and Scope

The embedding system provides functionality for generating, storing, and searching vector embeddings. Embeddings convert text or binary content (such as images and audio) into high-dimensional vectors that capture semantic meaning, enabling similarity search and related document discovery. This page covers embedding generation via `llm embed` and `llm embed-multi`, vector storage in the `embeddings.db` SQLite database via `Collection` (`[llm/embeddings.py:25-202]()`), similarity search, embedding models, and the plugin API.

For information about conversation logging and the `logs.db` database, see [Logging System and Database Schema](#6.1). For the main prompt execution system, see [Basic Usage and Commands](#2.1).

Sources: [docs/embeddings/index.md:1-26](), [llm/embeddings.py:25-202]()

---

## Architecture and Code Entities

The embedding system operates independently from the main conversational LLM system, using a separate SQLite database (`embeddings.db`) managed by `Collection` (`[llm/embeddings.py:25-202]()`) and interacting with embedding models derived from `EmbeddingModel` (`[llm/models.py]()`). 

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    UserCLI[""UserCommand:llm embed / llm embed-multi""]
    PythonAPI[""UserCode:Collection.embed() / model.embed()""]
    end

    subgraph "CodeEntitySpace"
    CLI["""llm.cli.embed / llm.cli.embed_multi"""]
    Collection["""llm.embeddings.Collection"""]
    Model["""llm.models.EmbeddingModel"""]
    DB["""sqlite_utils.Database (embeddings.db)"""]
    Enc["""llm.encode() / llm.decode()"""]
    end

    UserCLI --> CLI
    PythonAPI --> Collection
    CLI --> Collection
    Collection --> Model
    Collection --> Enc
    Enc --> DB
    Model --> DB
```
**Diagram: Bridging Natural Language Commands to Embedding Code Entities**

Sources: [llm/embeddings.py:25-202](), [docs/embeddings/cli.md:1-166]()

---

## Database Schema and Storage Format

The `embeddings.db` SQLite database stores embedding vectors in a two-table schema managed by migrations (`[llm/embeddings_migrations.py]()`). 

```mermaid
erDiagram
    collections ||--o{ embeddings : "has"
    
    subgraph "CodeEntitySpace_Schema"
    collections {
        integer id PK
        text name UK
        text model
    }
    embeddings {
        blob id PK
        integer collection_id FK
        blob embedding
        text content
        text content_blob
        text content_type
        text content_hash
        text metadata
        integer updated
    }
    end
```
**Diagram: Database Schema Entity Relationship**

### Binary Storage Format
Embeddings are stored in space-efficient format: little-endian binary sequences of 32-bit floating point numbers, handled by `llm.encode()` and `llm.decode()` (`[docs/embeddings/storage.md:1-31]()`):

```python
import struct

def encode(values):
    return struct.pack("<" + "f" * len(values), *values)

def decode(binary):
    return struct.unpack("<" + "f" * (len(binary) // 4), binary)
```

Sources: [docs/embeddings/storage.md:1-31](), [llm/embeddings.py:59-189]()

---

## Embedding Generation (`llm embed` and `llm embed-multi`)

The `llm embed` CLI command and `Collection.embed()` method calculate single embeddings, while `llm embed-multi` and `Collection.embed_multi()` handle batch processing.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    SingleText[""SingleText:llm embed -c 'text'""]
    BatchFiles[""BatchInput:llm embed-multi --files""]
    end

    subgraph "CodeEntitySpace_Generation"
    EmbedCLI["""llm.cli.embed()"""]
    EmbedMultiCLI["""llm.cli.embed_multi()"""]
    CollEmbed["""llm.embeddings.Collection.embed()"""]
    CollEmbedMulti["""llm.embeddings.Collection.embed_multi()"""]
    ModEmbed["""llm.models.EmbeddingModel.embed()"""]
    ModEmbedBatch["""llm.models.EmbeddingModel.embed_batch()"""]
    end

    SingleText --> EmbedCLI
    BatchFiles --> EmbedMultiCLI
    EmbedCLI --> CollEmbed
    EmbedMultiCLI --> CollEmbedMulti
    CollEmbed --> ModEmbed
    CollEmbedMulti --> ModEmbedBatch
```
**Diagram: Embedding Generation Code Flow**

### Binary and Typed Attachments
Models can specify `supports_binary = True` or provide an `attachment_types` frozenset (`[docs/embeddings/writing-plugins.md:75-116]()`). The `Collection._materialize()` method normalizes inputs (`[llm/embeddings.py:120-140]()`):

```python
    @staticmethod
    def _materialize(
        value: str | bytes | Attachment,
    ) -> str | bytes | Attachment:
        """Resolve an attachment once while retaining its path and URL context."""
        if not isinstance(value, Attachment):
            return value
        if value.type is not None and value.content is not None:
            return value
        content_type = value.resolve_type()
        ...
```

Sources: [docs/embeddings/cli.md:1-166](), [llm/embeddings.py:120-140](), [docs/embeddings/writing-plugins.md:75-116]()

---

## Similarity Search and Collections

Similarity search is performed via `llm similar` in the CLI or `collection.similar()` in Python, computing cosine similarity across stored vectors in the `embeddings.db` table.

```python
# Python API usage for similarity search
import llm

collection = llm.Collection("entries", model_id="3-small")
results = collection.similar("search query", n=5)
for result in results:
    print(f"{result.id}: {result.score}")
```

Sources: [docs/embeddings/python-api.md:56-151](), [tests/test_embed.py:203-204]()

---

## Embedding Model Plugin API

Plugins implement the `register_embedding_models()` hook and subclass `llm.EmbeddingModel` (`[docs/embeddings/writing-plugins.md:1-116]()`).

```python
import llm

@llm.hookimpl
def register_embedding_models(register):
    model_id = "sentence-transformers/all-MiniLM-L6-v2"
    register(SentenceTransformerModel(model_id, model_id), aliases=("all-MiniLM-L6-v2",))

class SentenceTransformerModel(llm.EmbeddingModel):
    def __init__(self, model_id, model_name):
        self.model_id = model_id
        self.model_name = model_name
        self._model = None

    def embed_batch(self, texts):
        ...
```

Sources: [docs/embeddings/writing-plugins.md:1-116](), [tests/test_embed.py:10-26]()

---

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/setup.md](docs/setup.md)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_chat.py](tests/test_chat.py)
- [tests/test_keys.py](tests/test_keys.py)

</details>



This page documents the configuration files, directory layouts, and persistence mechanisms used by LLM to store API credentials, model aliases, default option sets, template directories, and global state markers. These files enable declarative configuration, removing the need for repetitive command-line parameters across invocations.

For related storage systems, see [Logging System and Database Schema](#6.1) (for `logs.db`) and [Embedding System](#6.2) (for `embeddings.db`). For the CLI commands used to manipulate these files, see [Configuration Management](#2.3).

Sources: [docs/setup.md:184-208](), [tests/test_keys.py:13-43]()

## User Directory Location and Resolution

LLM centralizes all mutable configuration, keys, templates, and SQLite databases within a single user-specific directory path. The default base path varies by operating system:

- **macOS**: `~/Library/Application Support/io.datasette.llm/`
- **Linux**: `~/.config/io.datasette.llm/`
- **Windows**: `%APPDATA%\io.datasette.llm/`

This path can be programmatically overridden or customized by setting the `LLM_USER_PATH` environment variable, a mechanism tested extensively in test suites via pytest monkeypatching (`[tests/conftest.py:73-75]()`, `[tests/test_keys.py:12-15]()`).

```bash
export LLM_USER_PATH=/path/to/custom/directory
```

Sources: [docs/setup.md:184-194](), [tests/conftest.py:73-75]()

## Configuration Files Overview

The following table summarizes the files and directories maintained inside the user directory:

| File/Directory Path | Code Entity / Role | File Format | Associated CLI / API Handler |
|----------------|---------------------|-------------|------------------------------|
| `keys.json` | Secret API key repository | JSON | `llm keys set/get/list/path` |
| `aliases.json` | Model ID mapping shortcuts | JSON | `llm aliases set/remove/list` |
| `model_options.json` | Default per-model execution parameters | JSON | `llm models options set/clear` |
| `default_model.txt` | System-wide fallback model identifier | Plain text | `llm models default` |
| `logs-off` | Presence flag disabling SQLite interaction | Flag file (Empty) | `llm logs on/off/status` |
| `extra-openai-models.yaml` | Custom OpenAI-compatible model definitions | YAML | Automatic plugin/model loading |
| `templates/` | Reusable prompt template definitions | YAML files | `llm templates edit/list` |

Sources: [docs/setup.md:184-208](), [tests/test_keys.py:30-42]()

## Directory Structure and Code Entities

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserAction["User config commands<br/>llm keys set / llm models default"]
    end

    subgraph "Code Entity Space"
        CLI["llm.cli entrypoints"]
        UserPath["llm user_dir resolution"]
        KeysJson["keys.json file handling"]
        AliasesJson["aliases.json mapping"]
        OptionsJson["model_options.json parsing"]
        TemplatesDir["templates/ directory loader"]
    end

    UserAction --> CLI
    CLI --> UserPath
    UserPath --> KeysJson
    UserPath --> AliasesJson
    UserPath --> OptionsJson
    UserPath --> TemplatesDir

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 1: Bridging configuration commands to underlying code storage components.*

Sources: [docs/setup.md:184-208](), [tests/test_keys.py:13-24]()

## keys.json

The `keys.json` file securely stores API keys for remote providers. When created via the CLI, permissions are explicitly locked down to `chmod 600` so that only the owning user can read or write credentials (`[tests/test_keys.py:36-37]()`).

### File Format

```json
{
    "// Note": "This file stores secret API credentials. Do not share!",
    "openai": "sk-...",
    "anthropic": "sk-ant-...",
    "personal": "sk-..."
}
```

### Key Resolution Hierarchy

When an execution request runs through LLM, API keys are resolved in the following sequence:
1. Explicit `--key` CLI flag (accepts raw string or an alias defined in `keys.json`).
2. Stored provider key entry inside `keys.json`.
3. Fallback environment variables (e.g., `OPENAI_API_KEY`).

Sources: [docs/setup.md:94-161](), [tests/test_keys.py:27-42]()

## aliases.json

The `aliases.json` file maps custom short identifiers to concrete model IDs (both chat and embedding models).

### File Format

```json
{
    "mini": "gpt-4o-mini",
    "fast": "gpt-3.5-turbo",
    "oai": "text-embedding-ada-002"
}
```

Aliases can be managed programmatically or via CLI groups (`llm aliases set`, `llm aliases remove`, `llm aliases list`), allowing users to invoke shorthand models like `llm -m mini "hello"` instead of full target identifiers.

Sources: [docs/aliases.md:1-113](), [tests/test_aliases.py:1-129]()

## model_options.json

The `model_options.json` file stores persistent default options (such as `temperature`, `max_tokens`, etc.) bound to specific model IDs.

### File Format

```json
{
    "gpt-4o": {
        "temperature": 0.7,
        "max_tokens": 1000
    }
}
```

### Option Precedence

Options are merged during prompt construction using this precedence hierarchy:
1. Command-line `-o/--option` flags (highest priority).
2. Saved defaults inside `model_options.json`.
3. Model class defaults defined in Python subclasses.

Sources: [docs/setup.md:167-181](), [llm/cli.py:776-780]()

## default_model.txt

The `default_model.txt` file holds a single line containing the default model identifier used when no `-m/--model` flag is supplied.

### Management and Usage

```bash
# Set default model
llm models default gpt-4o

# Inspect current default
llm models default
```

Sources: [docs/setup.md:167-181]()

## logs-off Flag File

The `logs-off` marker file controls whether interaction logging is globally disabled. Because it is a sentinel file, its presence or absence dictates behavior; its internal contents are ignored.

- **File exists**: Global logging is suppressed.
- **File absent**: Prompts and responses are logged to `logs.db`.

Commands like `llm logs off`, `llm logs on`, and `llm logs status` manipulate this file. Individual prompt executions can override this state using `--log` or `--no-log` flags.

Sources: [docs/setup.md:196-208]()

## extra-openai-models.yaml

The `extra-openai-models.yaml` file allows manual registration of custom OpenAI-compatible models and endpoints without requiring codebase updates.

### File Format

```yaml
- model_id: gpt-3.5-turbo-0613
  model_name: gpt-3.5-turbo-0613
  aliases: ["0613"]
  completion: false
  supports_schema: true
```

Sources: [docs/openai-models.md:129-176]()

## templates/ Directory

The `templates/` directory stores reusable YAML templates defining structured prompt bodies, system strings, default variables, tool declarations, and schema attributes.

```mermaid
sequenceDiagram
    participant User as "User CLI"
    participant CLI as "llm.cli"
    participant TDir as "templates/ Directory"
    participant Engine as "Prompt Execution Engine"

    User->>CLI: "llm -t summarize -p focus 'details'"
    CLI->>TDir: "Locate template YAML file"
    TDir-->>CLI: "Load prompt, system, options, schema"
    CLI->>Engine: "Interpolate variables ($input, $focus)"
    Engine-->>User: "Execute final prompt configuration"
```
*Figure 2: Data flow sequence for template loading and variable interpolation.*

Sources: [llm/cli.py:591-667](), [docs/templates.md]()

## File Permissions and Security

Because files such as `keys.json` contain active authentication secrets, LLM enforces strict permission boundaries upon initialization:
- `keys.json` is created with octal permissions `600` (read/write by user only).
- Users should rely on `llm keys set` rather than manual file creation to maintain proper file metadata and permissions.

Sources: [tests/test_keys.py:27-40]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/python-api.md](docs/python-api.md)
- [llm/__init__.py](llm/__init__.py)

</details>



The Python API provides programmatic access to LLM's model execution, conversation management, and configuration capabilities. This interface serves as the foundation for building applications that integrate language models directly into Python code, offering both synchronous and asynchronous execution patterns.

This page covers the overall architecture and entry points of the Python API. For detailed usage patterns, see [Core API Functions](#7.1), [Model Interaction and Responses](#7.2), and [Advanced API Usage](#7.3). For CLI-based interaction, see [Command Line Interface](#2).

## API Architecture Overview

The Python API is built around a layered architecture where the main module [`llm/__init__.py`](llm/__init__.py:1-92)() serves as the primary entry point, exposing core classes and functions that interact with the underlying model management system.

```mermaid
graph TB
    subgraph "Python API Entry Points"
        GetModel["get_model()"]
        GetAsyncModel["get_async_model()"]
        GetModels["get_models()"]
        GetKey["get_key()"]
        SetAlias["set_alias()"]
        UserDir["user_dir()"]
    end
    
    subgraph "Core Classes"
        Model["Model"]
        AsyncModel["AsyncModel"]
        Conversation["Conversation"]
        AsyncConversation["AsyncConversation"]
        Response["Response"]
        AsyncResponse["AsyncResponse"]
    end
    
    subgraph "Model Management Layer"
        GetModelsWithAliases["get_models_with_aliases()"]
        LoadPlugins["load_plugins()"]
        PM["pm (Plugin Manager)"]
    end
    
    subgraph "Supporting Classes"
        Tool["Tool"]
        Toolbox["Toolbox"]
        Attachment["Attachment"]
        Fragment["Fragment"]
        Template["Template"]
        Options["Options"]
    end
    
    GetModel --> GetModelsWithAliases
    GetAsyncModel --> GetModelsWithAliases
    GetModels --> GetModelsWithAliases
    GetModelsWithAliases --> LoadPlugins
    LoadPlugins --> PM
    
    GetModel --> Model
    GetAsyncModel --> AsyncModel
    Model --> Conversation
    AsyncModel --> AsyncConversation
    Conversation --> Response
    AsyncConversation --> AsyncResponse
    
    Model -.-> Tool
    Model -.-> Attachment
    Model -.-> Fragment
    Model -.-> Template
    Model -.-> Options
```
Sources: [`llm/__init__.py:1-92`]()

## Primary Entry Points

The API provides several key functions for accessing models and managing configuration:

### Model Access Functions

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `get_model(name)` | Retrieve a synchronous model by ID or alias | [`Model`](llm/__init__.py:29-29)() |
| `get_async_model(name)` | Retrieve an asynchronous model by ID or alias | [`AsyncModel`](llm/__init__.py:21-21)() |
| `get_models()` | List all available synchronous models | `List[Model]` |
| `get_async_models()` | List all available asynchronous models | `List[AsyncModel]` |

### Configuration Management

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `get_key(input, alias, env)` | Resolve API keys from multiple sources | `Optional[str]` |
| `set_alias(alias, model_id)` | Create or update model aliases | `None` |
| `remove_alias(alias)` | Remove a model alias | `None` |
| `user_dir()` | Get LLM configuration directory path | `pathlib.Path` |

Sources: [`llm/__init__.py:83-91`]()

## Model Resolution System

The model resolution system handles the complex process of mapping user-provided model names to actual model instances, including alias resolution and plugin loading.

```mermaid
graph LR
    subgraph "Model Resolution Flow"
        UserInput["User Input<br/>(model name/alias)"]
        GetModelAliases["get_models_with_aliases()"]
        AliasDict["model_aliases: List[ModelWithAliases]"]
        ModelInstance["Model Instance"]
    end
    
    subgraph "Alias Sources"
        AliasesJSON["aliases.json"]
        PluginAliases["Plugin-defined aliases"]
        ModelIDs["Model IDs"]
    end
    
    subgraph "Model Registration"
        GetModelsWithAliases2["get_models_with_aliases()"]
        LoadPlugins["load_plugins()"]
        PMHook["pm.hook.register_models()"]
        RegisterFunc["register() function"]
    end
    
    UserInput --> GetModelAliases
    GetModelAliases --> AliasDict
    AliasDict --> ModelInstance
    
    GetModelAliases --> LoadPlugins
    LoadPlugins --> PMHook
    PMHook --> RegisterFunc
    
    AliasesJSON --> GetModelsWithAliases2
    PluginAliases --> RegisterFunc
    ModelIDs --> RegisterFunc
    RegisterFunc --> AliasDict
```
Sources: [`llm/__init__.py:116-136`]()

## Core Class Hierarchy

The API is structured around a set of core classes that handle different aspects of model interaction:

### Model Classes

```mermaid
classDiagram
    class Model {
        +model_id: str
        +prompt() Response
        +conversation() Conversation
        +chain() ChainResponse
    }
    
    class AsyncModel {
        +model_id: str
        +prompt() AsyncResponse
        +conversation() AsyncConversation
        +chain() AsyncChainResponse
    }
    
    class KeyModel {
        +key: str
    }
    
    class AsyncKeyModel {
        +key: str
    }
    
    Model --|> KeyModel
    AsyncModel --|> AsyncKeyModel
    
    class Conversation {
        +prompt() Response
        +chain() ChainResponse
        +responses: List[Response]
    }
    
    class AsyncConversation {
        +prompt() AsyncResponse
        +chain() AsyncChainResponse
        +responses: List[AsyncResponse]
    }
    
    Model --> Conversation
    AsyncModel --> AsyncConversation
```
Sources: [`llm/__init__.py:18-42`]()

### Response and Content Classes

```mermaid
classDiagram
    class Response {
        +text() str
        +json() dict
        +usage() Usage
        +tool_calls() List[ToolCall]
        +execute_tool_calls() List[ToolResult]
    }
    
    class AsyncResponse {
        +text() str
        +json() dict
        +usage() Usage
        +tool_calls() List[ToolCall]
        +execute_tool_calls() List[ToolResult]
    }
    
    class Attachment {
        +path: Optional[str]
        +url: Optional[str]
        +content: Optional[bytes]
        +mimetype: Optional[str]
    }
    
    class Fragment {
        +content: str
    }
    
    class Options {
        +temperature: Optional[float]
        +max_tokens: Optional[int]
    }
    
    Response --> Attachment
    Response --> Fragment
    AsyncResponse --> Attachment
    AsyncResponse --> Fragment
```
Sources: [`llm/__init__.py:18-53`]()

## Plugin Integration Points

The Python API seamlessly integrates with the plugin system through several hook mechanisms:

```mermaid
graph TB
    subgraph "Plugin Hook Registration"
        RegisterModels["pm.hook.register_models()"]
        RegisterTools["pm.hook.register_tools()"]
        RegisterTemplateLoaders["pm.hook.register_template_loaders()"]
        RegisterFragmentLoaders["pm.hook.register_fragment_loaders()"]
    end
    
    subgraph "API Access Functions"
        GetModels2["get_models_with_aliases()"]
        GetTools["get_tools()"]
        GetTemplateLoaders["get_template_loaders()"]
        GetFragmentLoaders["get_fragment_loaders()"]
    end
    
    subgraph "Plugin System"
        PM2["pm (Plugin Manager)"]
        LoadPlugins2["load_plugins()"]
        Plugins["External Plugins"]
    end
    
    RegisterModels --> GetModels2
    RegisterTools --> GetTools
    RegisterTemplateLoaders --> GetTemplateLoaders
    RegisterFragmentLoaders --> GetFragmentLoaders
    
    PM2 --> RegisterModels
    PM2 --> RegisterTools
    PM2 --> RegisterTemplateLoaders
    PM2 --> RegisterFragmentLoaders
    
    LoadPlugins2 --> PM2
    Plugins --> LoadPlugins2
```
Sources: [`llm/__init__.py:96-172`]()

## Configuration and State Management

The API manages persistent configuration through several mechanisms:

### File-based Configuration

| File | Purpose | Access Function |
|------|---------|-------------|
| `keys.json` | API key storage | [`get_key()`](llm/__init__.py:84-84)() |
| `aliases.json` | Model aliases | [`set_alias()`](llm/__init__.py:116-136)() |

### User Directory Structure

```mermaid
graph TB
    subgraph "User Directory (user_dir())"
        KeysJSON["keys.json"]
        AliasesJSON2["aliases.json"]
        LogsDB["logs.db"]
        EmbeddingsDB["embeddings.db"]
    end
    
    subgraph "Environment Variables"
        LLMUserPath["LLM_USER_PATH"]
        APIKeys["OPENAI_API_KEY, etc."]
    end
    
    subgraph "Configuration Access"
        UserDirFunc["user_dir()"]
        GetKeyFunc["get_key()"]
    end
    
    LLMUserPath --> UserDirFunc
    UserDirFunc --> KeysJSON
    UserDirFunc --> AliasesJSON2
    
    GetKeyFunc --> APIKeys
```
Sources: [`llm/__init__.py:91-91`]()

## Error Handling

The API defines specific exception types for different error conditions:

| Exception | Purpose | Usage |
|-----------|---------|-------|
| `ModelError` | General model execution errors | Base class for model-related errors |
| `NeedsKeyException` | Missing required API key | Raised when API key required but not provided |
| `ConversationNotSupported` | Conversation history unsupported | Raised when a model does not support chat logs |
| `CancelToolCall` | Tool execution cancellation | Raised in tool `before_call` hooks |

Sources: [`llm/__init__.py:12-16`]()

---

# Page: Core API Functions

# Core API Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/python-api.md](docs/python-api.md)
- [llm/__init__.py](llm/__init__.py)
- [llm/utils.py](llm/utils.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This page documents the core functions in the LLM Python API that enable programmatic access to models, configuration, tools, plugins, and system utilities. These functions serve as the primary entry points for using LLM as a library or building extensions.

For information about interacting with models and processing responses, see [Model Interaction and Responses](#7.2). For advanced patterns including async usage, tool execution, and conversation management, see [Advanced API Usage](#7.3).

Sources: [llm/__init__.py:96-232](), [docs/python-api.md:1-22]()

## Overview of Core Functions

The LLM Python API provides functions organized into five core domains:

| Category | Functions | Purpose |
|----------|-----------|---------|
| **Model Retrieval** | `get_model()`, `get_async_model()`, `get_models()`, `get_async_models()` | Load synchronous and asynchronous model instances |
| **Configuration** | `set_default_model()`, `get_default_model()` | Manage default model persistent settings |
| **Alias Management** | `set_alias()`, `remove_alias()` | Create and manage custom model shorthand aliases |
| **Plugins & Tools** | `get_plugins()`, `get_tools()` | Inspect loaded plugin metadata and registered tools |
| **Utilities & Keys** | `user_dir()`, `get_key()` | Access storage directories and resolve API credentials |

All functions are accessed by importing the `llm` module:

```python
import llm
```

Sources: [llm/__init__.py:96-170](), [docs/python-api.md:13-20]()

## API Function Architecture

The following diagram bridges natural language concepts (such as user configurations and model registries) to their corresponding code entities (`llm` functions, hook specs, and file stores):

```mermaid
graph TB
    subgraph "Natural Language & Code Space"
        get_model["llm.get_model(model_id)"]
        get_async_model["llm.get_async_model(model_id)"]
        get_tools["llm.get_tools()"]
        get_plugins["llm.get_plugins()"]
        set_default["llm.set_default_model(model_id)"]
        set_alias["llm.set_alias(alias, model_id)"]
        user_dir_fn["llm.user_dir()"]
        get_key["llm.get_key(explicit_key, key_alias, env_var)"]
    end
    
    subgraph "Internal Systems & Files"
        ModelRegistry["Plugin Model Hook<br/>pm.hook.register_models()"]
        ToolRegistry["Plugin Tool Hook<br/>pm.hook.register_tools()"]
        PluginList["Pluggy Plugin Manager<br/>pm.get_plugins()"]
        AliasRegistry["Alias File<br/>aliases.json"]
        DefaultModel["Default Model File<br/>default_model.txt"]
        KeyStore["Key Store File<br/>keys.json"]
        UserDir["User Data Path<br/>~/.config/io.datasette.llm/"]
    end
    
    get_model --> ModelRegistry
    get_model --> AliasRegistry
    get_model --> DefaultModel
    get_async_model --> ModelRegistry
    get_tools --> ToolRegistry
    get_plugins --> PluginList
    
    set_default --> DefaultModel
    set_alias --> AliasRegistry
    user_dir_fn --> UserDir
    get_key --> KeyStore
    
    DefaultModel --> UserDir
    AliasRegistry --> UserDir
    KeyStore --> UserDir
```

Sources: [llm/__init__.py:96-170](), [docs/python-api.md:1-22]()

## Model Retrieval Functions

### llm.get_model()

Retrieves a model instance for synchronous execution. This is the primary function for loading models.

**Function Signature:**
```python
llm.get_model(
    model_id: str | None = None,
    key: str | None = None
) -> Model | KeyModel
```

**Parameters:**
- `model_id` (optional): Model identifier or alias. If omitted, returns the default model.
- `key` (optional): API key to use with the model (for `KeyModel` instances).

**Returns:** A `Model` or `KeyModel` instance ready for prompting.

**Behavior:**
1. If `model_id` is `None`, loads the default model from `default_model.txt`
2. Checks if `model_id` is an alias defined in `aliases.json`
3. Queries registered models via plugin hooks (`pm.hook.register_models`)
4. Returns the matching model instance

**Example Usage:**
```python
import llm

# Get default model
model = llm.get_model()

# Get specific model by ID
gpt4 = llm.get_model("gpt-4o")

# Get model with explicit API key
model = llm.get_model("gpt-4o", key="sk-...")
```

Sources: [docs/python-api.md:13-37](), [tests/test_llm.py:553-563]()

### llm.get_async_model()

Retrieves an asynchronous model instance for use with Python's `asyncio`.

**Function Signature:**
```python
llm.get_async_model(
    model_id: str | None = None,
    key: str | None = None
) -> AsyncModel | AsyncKeyModel
```

**Parameters:** Same as `llm.get_model()`

**Returns:** An `AsyncModel` or `AsyncKeyModel` instance with async execution methods.

**Example Usage:**
```python
import llm
import asyncio

async def main():
    model = llm.get_async_model("gpt-4o")
    response = model.prompt("Hello world")
    text = await response.text()
    print(text)

asyncio.run(main())
```

Sources: [docs/python-api.md:1-22](), [tests/test_llm.py:576-582]()

### llm.get_models() and llm.get_async_models()

Return lists of all available synchronous and asynchronous models registered across all active plugins.

**Function Signatures:**
```python
llm.get_models() -> list[Model | KeyModel]
llm.get_async_models() -> list[AsyncModel | AsyncKeyModel]
```

**Usage:**
```python
import llm

for model in llm.get_models():
    print(f"{model.model_id}: {type(model).__name__}")
```

Sources: [docs/python-api.md:1-22](), [tests/test_llm.py:566-582]()

## Model Retrieval Flow

```mermaid
flowchart TD
    Start["llm.get_model(model_id)"]
    CheckNone{"model_id is None?"}
    ReadDefault["Read default_model.txt"]
    CheckAlias{"Check aliases.json for alias"}
    QueryPlugins["Query pm.hook.register_models()"]
    ResolveAlias["Resolve alias to model_id"]
    FindModel["Find model in registry"]
    CheckKey{"Model is KeyModel?"}
    GetKey["Retrieve key via llm.get_key()"]
    Return["Return Model instance"]
    
    Start --> CheckNone
    CheckNone -->|"Yes"| ReadDefault
    CheckNone -->|"No"| CheckAlias
    ReadDefault --> CheckAlias
    CheckAlias -->|"Found"| ResolveAlias
    CheckAlias -->|"Not found"| QueryPlugins
    ResolveAlias --> QueryPlugins
    QueryPlugins --> FindModel
    FindModel --> CheckKey
    CheckKey -->|"Yes"| GetKey
    CheckKey -->|"No"| Return
    GetKey --> Return
```

Sources: [llm/__init__.py:116-136](), [docs/python-api.md:1-22]()

## Configuration and Alias Functions

### llm.set_default_model() / llm.get_default_model()

Manage the persistent default model ID.

**Function Signatures:**
```python
llm.set_default_model(model_id: str) -> None
llm.get_default_model() -> str
```

**Effect:** Writes or reads `model_id` from `default_model.txt` within `llm.user_dir()`.

Sources: [docs/python-api.md:1-22](), [tests/test_llm.py:553-563]()

### llm.set_alias() / llm.remove_alias()

Manage shorthand mappings for model identifiers.

**Function Signatures:**
```python
llm.set_alias(alias: str, model_id: str) -> None
llm.remove_alias(alias: str) -> None
```

**Effect:** Updates `aliases.json` within the user configuration directory.

Sources: [docs/python-api.md:1-22](), [README.md:312-313]()

## Plugin and Tool Discovery Functions

### llm.get_plugins()

Inspects installed plugins, returning metadata regarding their names, versions, and registered pluggy hooks.

**Function Signature:**
```python
llm.get_plugins(all: bool = False) -> list[dict[str, Any]]
```

**Parameters:**
- `all`: If `False` (default), filters out built-in `llm.default_plugins.*` packages. If `True`, includes all loaded plugins.

**Returns:** A list of dictionaries containing plugin metadata:
```python
[
    {
        "name": "llm-openai",
        "version": "0.1.0",
        "hooks": ["register_models", "register_tools"]
    }
]
```

Sources: [llm/__init__.py:96-113]()

### llm.get_tools()

Discovers and returns all tools (`llm.Tool` instances and `llm.Toolbox` subclasses) registered by plugins.

**Function Signature:**
```python
llm.get_tools() -> dict[str, Tool | type[Toolbox]]
```

**Behavior:**
- Invokes `load_plugins()` to ensure all plugin tool hooks are executed.
- Iterates over `pm.hook.register_tools` implementations, tracking plugin ownership.
- Automatically resolves naming collisions by appending numeric suffixes (`_1`, `_2`).

**Example Usage:**
```python
import llm

tools = llm.get_tools()
for name, tool in tools.items():
    print(f"Tool: {name} -> {tool}")
```

Sources: [llm/__init__.py:168-232]()

## Utility and Key Management Functions

### llm.user_dir()

Returns the path to the LLM user data directory, creating it automatically if it does not exist.

**Function Signature:**
```python
llm.user_dir() -> pathlib.Path
```

**Location Rules:**
- Linux/macOS: `~/.config/io.datasette.llm/`
- Windows: `%APPDATA%\io.datasette.llm/`
- Environment Override: Set `LLM_USER_PATH` to specify a custom directory.

Sources: [tests/test_llm.py:544-550]()

### llm.get_key()

Resolves an API key using a priority cascade across explicit arguments, environment variables, and stored configuration files.

**Function Signature:**
```python
llm.get_key(
    explicit_key: str | None,
    key_alias: str,
    env_var: str | None = None
) -> str | None
```

**Resolution Order:**
1. Returns `explicit_key` if provided.
2. Checks environment variable `env_var` if specified.
3. Reads from `keys.json` using `key_alias`.
4. Returns `None` if no key can be located.

**Example Usage:**
```python
import llm

key = llm.get_key(None, "openai", "OPENAI_API_KEY")
if key:
    model = llm.get_model("gpt-4o", key=key)
```

Sources: [docs/python-api.md:1-22](), [llm/__init__.py:1-50]()

## API Function Reference Table

| Function | Return Type | Purpose / Description | Config / Storage File |
|----------|-------------|-----------------------|-----------------------|
| `llm.get_model(model_id, key)` | `Model \| KeyModel` | Load a model for synchronous prompting | Reads `default_model.txt`, `aliases.json` |
| `llm.get_async_model(model_id, key)` | `AsyncModel \| AsyncKeyModel` | Load an async model for `asyncio` operations | Reads `default_model.txt`, `aliases.json` |
| `llm.get_models()` | `list[Model]` | Return all registered synchronous models | Queries plugin registry |
| `llm.get_async_models()` | `list[AsyncModel]` | Return all registered asynchronous models | Queries plugin registry |
| `llm.set_default_model(model_id)` | `None` | Set the default fallback model | Writes `default_model.txt` |
| `llm.get_default_model()` | `str` | Retrieve current default model identifier | Reads `default_model.txt` |
| `llm.set_alias(alias, model_id)` | `None` | Create or update model shorthand alias | Writes `aliases.json` |
| `llm.remove_alias(alias)` | `None` | Delete an existing model alias | Writes `aliases.json` |
| `llm.get_plugins(all)` | `list[dict]` | Inspect loaded plugins and hook implementations | Queries pluggy manager `pm` |
| `llm.get_tools()` | `dict[str, Tool \| Toolbox]` | Retrieve all tools registered by plugins | Queries plugin tool hooks |
| `llm.user_dir()` | `pathlib.Path` | Get path to user configuration directory | Creates `~/.config/io.datasette.llm/` |
| `llm.get_key(key, alias, env)` | `str \| None` | Resolve API credentials across priority tiers | Reads `keys.json` and env vars |

Sources: [llm/__init__.py:96-232](), [tests/test_llm.py:544-596]()

---

# Page: Model Interaction and Responses

# Model Interaction and Responses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llm/models.py](llm/models.py)
- [llm/parts.py](llm/parts.py)
- [llm/serialization.py](llm/serialization.py)
- [tests/test_cli_streaming.py](tests/test_cli_streaming.py)
- [tests/test_serialization.py](tests/test_serialization.py)

</details>



This page explains how to interact with language models programmatically through the Python API. The primary entry points are `Model.prompt()` [llm/models.py:1798-1830]() for single prompts and `Conversation.prompt()` [llm/models.py:415-447]() for multi-turn interactions. Both return `Response` or `AsyncResponse` instances [llm/models.py:1001-1198]() that expose methods for accessing response text, structured JSON output, tool calls, and usage metadata.

For obtaining model instances and API setup, see [Core API Functions](#7.1). For advanced topics like async models, tool execution hooks, and custom response handling, see [Advanced API Usage](#7.3).

## Basic Prompt Execution

### The model.prompt() Method

The `Model.prompt()` method [llm/models.py:1798-1830]() serves as the primary Python interface for executing text and multi-modal prompts:

```python
import llm

model = llm.get_model("gpt-4o-mini")

# Basic prompt
response = model.prompt("What is 2+2?")
print(response.text())  # "2+2 equals 4."

# With system prompt and options
response = model.prompt(
    "Write a haiku about Python",
    system="You are a creative poet",
    temperature=0.7,
    max_tokens=100
)

# With attachments (multi-modal)
response = model.prompt(
    "What's in this image?",
    attachments=[llm.Attachment(path="photo.jpg")]
)
```

The method accepts configuration parameters including `prompt`, `system`, `stream`, `attachments`, `schema`, `tools`, and model-specific `**options` [llm/models.py:1798-1830]().

Sources: [llm/models.py:1798-1830]()

### Prompt Execution Flow

The following diagram bridges natural language prompt execution to the underlying Python code entities:

Title: "Prompt Execution and Lazy Evaluation"
```mermaid
sequenceDiagram
    participant User
    participant Model as "Model (llm/models.py)"
    participant PromptObj as "Prompt (llm/models.py)"
    participant RespObj as "Response (llm/models.py)"
    participant Exec as "execute() (llm/models.py)"
    
    User->>Model: "model.prompt('Hello', system=..., **options)"
    Model->>PromptObj: "Prompt(prompt, model, options, ...)"
    Model->>RespObj: "Response(prompt, model, stream)"
    Model-->>User: "Return Response object (lazy)"
    
    Note over RespObj: "Execution deferred until consumption"
    
    User->>RespObj: "response.text() or iteration"
    RespObj->>Exec: "model.execute(prompt, stream, response, conversation)"
    
    alt Streaming Mode (stream=True)
        loop "Token generation loop"
            Exec-->>RespObj: "yield chunk (str or StreamEvent)"
            RespObj->>RespObj: "_chunks.append(chunk)"
            RespObj-->>User: "yield chunk"
        end
    else Non-Streaming (stream=False)
        Exec-->>RespObj: "yield complete text"
        RespObj->>RespObj: "_chunks.append(complete_text)"
        RespObj-->>User: "Complete text"
    end
    
    RespObj->>RespObj: "_done = True, _on_done()"
```

When `model.prompt()` is invoked, it instantiates a `Prompt` dataclass [llm/models.py:338-365]() holding the input parameters and wraps it inside a `Response` instance [llm/models.py:1814-1830](). Execution is strictly **lazy**: network requests to the LLM provider do not fire until the response is iterated over or forced via `.text()` [llm/models.py:1018-1024]().

Sources: [llm/models.py:338-365](), [llm/models.py:1018-1024](), [llm/models.py:1798-1830]()

---

## Response Object Methods

The `Response` class [llm/models.py:1001-1195]() provides several methods for extracting model outputs in different formats.

### text() - Getting Complete Response Text

The `text()` method [llm/models.py:1022-1024]() forces execution if not already completed and aggregates all streamed chunks into a single string:

```python
response = model.prompt("What is Python?")
text = response.text()  # Forces execution if streaming
print(text)

# __str__() calls text() implicitly
print(str(response))
```

For async responses (`AsyncResponse` [llm/models.py:1198-1547]()), `text()` is a coroutine and must be awaited:

```python
text = await response.text()
```

Sources: [llm/models.py:1022-1024](), [llm/models.py:1198-1547](), [llm/models.py:1443-1445]()

### json() - Structured Output

When invoking a model with a `schema` parameter [llm/models.py:1800](), the `json()` method [llm/models.py:1134-1136]() parses and returns the validated JSON data structure:

```python
from pydantic import BaseModel

class UserSchema(BaseModel):
    name: str
    age: int

response = model.prompt("Extract: Alice is 30 years old", schema=UserSchema, stream=False)
data = response.json()  # Returns dict matching UserSchema
```

Sources: [llm/models.py:1134-1136](), [llm/models.py:1456-1458]()

### tool_calls() - Function Call Detection

For models supporting function calling, `tool_calls()` [llm/models.py:1127-1129]() returns a list of requested `ToolCallPart` instances [llm/parts.py:145-172]():

```python
response = model.prompt("Calculate 10 * 5", tools=[my_calculator])
for call in response.tool_calls():
    print(f"Tool: {call.name}, Args: {call.arguments}")
```

Sources: [llm/models.py:1127-1129](), [llm/parts.py:145-172]()

---

## Conversation Context

### Creating and Using Conversations

The `Conversation` class [llm/models.py:410-504]() tracks multi-turn dialogue history. It is initialized via `model.conversation()` [llm/models.py:1783-1796]():

```python
conversation = model.conversation()

response1 = conversation.prompt("Hello, my name is Bob.")
response2 = conversation.prompt("What is my name?")
print(response2.text())  # Model recalls 'Bob'
```

### Conversation Architecture

Title: "Conversation Context and State Flow"
```mermaid
classDiagram
    class _BaseConversation {
        +_BaseModel model
        +str id
        +Optional~str~ name
        +List~_BaseResponse~ responses
    }
    
    class Conversation {
        +prompt(prompt, **kwargs) Response
        +chain(prompt, **kwargs) ChainResponse
    }
    
    class AsyncConversation {
        +prompt(prompt, **kwargs) AsyncResponse
        +chain(prompt, **kwargs) AsyncChainResponse
        +to_sync_conversation() Conversation
    }
    
    _BaseConversation <|-- Conversation
    _BaseConversation <|-- AsyncConversation
    Conversation "1" --> "*" Response : responses
    AsyncConversation "1" --> "*" AsyncResponse : responses
```

Each `Conversation` instance maintains a unique ULID identifier [llm/models.py:398]() and an ordered list of `responses` [llm/models.py:400](). When `conversation.prompt()` [llm/models.py:415-447]() is invoked, prior responses are appended to the context payload sent to the model provider. Completed conversations are automatically logged through `LogStore` bindings [llm/models.py:809-823]().

Sources: [llm/models.py:395-504](), [llm/models.py:809-823](), [llm/models.py:1783-1796]()

---

## Usage Tracking and Metadata

### Token Usage and Timing

Token consumption is represented by the `Usage` dataclass [llm/models.py:57-63]():

```python
@dataclass
class Usage:
    input: int | None = None
    output: int | None = None
    details: dict[str, Any] | None = None
```

Access token usage and execution duration via helper methods on `Response` [llm/models.py:1001-1195]():

```python
response = model.prompt("Analyze this dataset.")
usage = response.usage()  # Returns Usage instance
ms = response.duration_ms()  # Execution duration in milliseconds
utc_time = response.datetime_utc()  # ISO timestamp string
```

Sources: [llm/models.py:57-63](), [llm/models.py:1138-1152]()

### Response Completion Callbacks

Callbacks can be registered using `on_done()` [llm/models.py:1005-1009]() to execute custom code upon response completion:

```python
def log_completion(resp):
    print(f"Finished prompt. Tokens used: {resp.usage()}")

response = model.prompt("Run background task")
response.on_done(log_completion)
response.text()  # Triggers execution and fires callback on completion
```

Sources: [llm/models.py:1005-1013]()

---

## Async Model Support

### Async Methods and Iteration

Async execution mirrors synchronous functionality through `AsyncModel` and `AsyncResponse` [llm/models.py:1198-1547](), requiring `await` for methods and `async for` for stream iteration:

```python
import asyncio
import llm

async def run_async():
    model = llm.get_async_model("gpt-4o-mini")
    response = model.prompt("Async prompt", stream=True)
    
    async for chunk in response:
        print(chunk, end="")
        
    usage = await response.usage()
    print(f"\nUsage: {usage}")

asyncio.run(run_async())
```

Sources: [llm/models.py:1198-1547](), [llm/models.py:1383-1428]()

---

# Page: Advanced API Usage

# Advanced API Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/python-api.md](docs/python-api.md)
- [llm/__init__.py](llm/__init__.py)
- [tests/test_async.py](tests/test_async.py)
- [tests/test_chain_callbacks.py](tests/test_chain_callbacks.py)
- [tests/test_incremental_logging.py](tests/test_incremental_logging.py)

</details>



This page covers advanced Python API capabilities in the `llm` library, focusing on asynchronous execution, tool orchestration, chain responses, completion callbacks, interrupt handling with `PauseChain`, and structured schema outputs. For basic model interaction, see [Model Interaction and Responses](#7.2); for fundamental setup, see [Core API Functions](#7.1).

## Asynchronous Model Execution and Responses

The asynchronous API mirrors the synchronous interface but uses `AsyncModel`, `AsyncResponse`, and native coroutines. Async models allow non-blocking token streaming via `async for` and concurrent evaluation using `await response.text()` [tests/test_async.py:6-23]().

### Natural Language Space to Code Entity Space: Async Execution Flow

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserAsyncPrompt["User Asynchronous Prompt"]
        AsyncTokenStream["Non-blocking Token Stream"]
        AsyncUsageStats["Async Token Usage Tracking"]
    end

    subgraph "CodeEntitySpace"
        AsyncModelPrompt["llm.models.AsyncModel.prompt()"]
        AsyncRespClass["llm.models.AsyncResponse"]
        AsyncIter["__anext__() / astream()"]
        UsageMethod["AsyncResponse.usage()"]
    end

    UserAsyncPrompt --> AsyncModelPrompt
    AsyncModelPrompt --> AsyncRespClass
    AsyncRespClass --> AsyncIter
    AsyncIter --> AsyncTokenStream
    AsyncRespClass --> UsageMethod
    UsageMethod --> AsyncUsageStats
```
Sources: [tests/test_async.py:6-23](), [llm/__init__.py:18-42]()

### Implementation Details

When invoking `get_async_model()`, the library loads asynchronous model wrappers [llm/__init__.py:83](). An `AsyncResponse` handles asynchronous iteration over generated chunks [tests/test_async.py:10-11]() and manages lazy evaluation [tests/test_async.py:14-16](). Conversations can also be run asynchronously across multiple turns [tests/test_async.py:26-36]().

Sources: [tests/test_async.py:1-62](), [llm/__init__.py:18-92]()

## Tool Execution, Chaining, and `ChainResponse`

When working with tools via `model.prompt(..., tools=[...])`, the response object exposes methods to inspect and execute model-requested tool invocations [docs/python-api.md:105-118]().

### Tool Execution Methods

- `response.tool_calls()`: Returns a list of `ToolCall` instances requested by the model [docs/python-api.md:115-117]().
- `response.execute_tool_calls()`: Executes the requested tools and returns `ToolResult` objects [docs/python-api.md:120-124]().
- `response.reply()`: Automatically executes previous tool calls, feeds results back into a follow-up turn, and returns the next response [docs/python-api.md:125-130]().

### Automatic Chaining with `model.chain()`

For multi-turn agentic loops where the model repeatedly invokes tools until a final answer is reached, `model.chain()` automates the orchestration:

```python
chain_response = model.chain(
    "Convert panda to upper",
    tools=[upper],
)
```
[docs/python-api.md:140-146]()

You can iterate through a `ChainResponse` to stream tokens across all steps in the chain [docs/python-api.md:149-154]() or inspect individual responses using `chain.responses()` [docs/python-api.md:157-168]().

Sources: [docs/python-api.md:100-169](), [llm/models.py:18-42]()

## Completion Callbacks and Pause/Resume Flows (`on_done`, `PauseChain`)

Callbacks allow observation of response lifecycles, streaming events, and interruptions during tool chains [tests/test_async.py:39-51](), [tests/test_chain_calls.py:10-89]().

### Natural Language Space to Code Entity Space: Chain and Callback Flow

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserPromptTask["Agentic Prompt Task"]
        ResponseCompletion["Response Completion Event"]
        ToolExecutionInterrupt["Tool Interruption / Pause"]
    end

    subgraph "CodeEntitySpace"
        ModelChain["llm.models.Model.chain()"]
        ChainResp["llm.models.ChainResponse"]
        OnResponse["ChainResponse.on_response()"]
        AsyncDone["AsyncResponse.on_done()"]
        PauseChain["llm.models.PauseChain"]
    end

    UserPromptTask --> ModelChain
    ModelChain --> ChainResp
    ChainResp --> OnResponse
    AsyncRespClass --> AsyncDone
    ModelChain --> PauseChain
    OnResponse --> ResponseCompletion
    PauseChain --> ToolExecutionInterrupt
```
Sources: [tests/test_async.py:39-51](), [tests/test_chain_calls.py:10-89]()

### `on_done()` and `on_response()` Callbacks

Async responses support registering completion callbacks via `response.on_done(callback)` [tests/test_async.py:39-51](). Similarly, chain responses support `chain.on_response(callback)` to trigger actions upon the completion of each individual response step within a chain [tests/test_chain_calls.py:39-48]().

### Interruption and `PauseChain`

During tool execution chains, hooks or custom logic can raise `llm.PauseChain` to pause execution, allowing external state inspection or user confirmation before resuming.

Sources: [tests/test_async.py:39-51](), [tests/test_chain_calls.py:10-89](), [llm/models.py:18-42]()

## Schema Output and Structured Validation

Models supporting structured outputs can be constrained using the `schema=` parameter [docs/python-api.md:](). Schemas may be supplied as Pydantic `BaseModel` classes, raw JSON schema dictionaries, or via the concise schema DSL [llm/__init__.py:52]().

### Validation Flow

When a schema is passed to `model.prompt(..., schema=...)`, LLM validates model capability and instructs the provider to enforce strict JSON output adhering to the schema definition. The resulting string can then be parsed and validated directly by Pydantic (`BaseModel.model_validate_json()`).

Sources: [docs/python-api.md:](), [llm/__init__.py:52](), [llm/models.py:18-42]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [AGENTS.md](AGENTS.md)
- [Justfile](Justfile)
- [docs/contributing.md](docs/contributing.md)

</details>



Overview of the development workflow: repository layout, `Justfile` automation commands, linting/typing configuration, and the release process. 

For detailed information on specific workflows, refer to the child pages:
- Testing Infrastructure: see [Testing Infrastructure](#8.1)
- CI/CD and Documentation Build: see [CI/CD and Documentation Build](#8.2)

---

## 1. Development Workflow and Setup

To set up a local development environment, clone the repository and install the package with its development dependencies using `pip` or `uv` [docs/contributing.md:4-8](), [AGENTS.md:7-10]().

```bash
pip install -e '.[test]'
# or using uv
uv run pytest
```

You can run your local development copy of `llm` via `uv run llm --help` [docs/contributing.md:9-12]().

Sources: [docs/contributing.md:4-12](), [AGENTS.md:5-15]()

---

## 2. Justfile Automation Commands

The repository uses a `Justfile` to standardize common development tasks, including running tests, executing linters, managing documentation previews, and formatting code [Justfile:1-46]().

```mermaid
graph TD
    A["Justfile Commands"] --> B["just default"]
    A --> C["just test"]
    A --> D["just lint"]
    A --> E["just cog"]
    A --> F["just docs"]
    A --> G["just fix"]
    
    B --> B1["Runs test & lint"]
    C --> C1["Runs uv run pytest"]
    D --> D1["Runs black, cog, mypy, ruff"]
    E --> E1["Regenerates doc snippets via cog"]
    F --> F1["Serves Sphinx livehtml on localhost:8000"]
    G --> G1["Runs ruff --fix and black"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 8.1: "Justfile Command Hierarchy" mapping Justfile tasks to development workflows.*

| Command | Action Performed | Source |
| :--- | :--- | :--- |
| `just` or `just default` | Runs both `test` and `lint` tasks | [Justfile:2-2]() |
| `just test` | Executes `uv run pytest` with optional arguments | [Justfile:5-6]() |
| `just lint` | Runs `black --check`, `cog --check`, `mypy llm`, and `ruff check .` | [Justfile:9-20]() |
| `just cog` | Rebuilds documentation snippets in-place using Cog | [Justfile:26-28]() |
| `just docs` | Starts a live Sphinx autobuild server on localhost | [Justfile:30-33]() |
| `just fix` | Automatically fixes formatting/lint errors using Ruff and Black | [Justfile:40-42]() |

Sources: [Justfile:1-46]()

---

## 3. Linting and Typing Configuration

The project enforces strict code quality, typing, and formatting standards using several tools checked during CI and via `Justfile` lint tasks [.github/workflows/test.yml:35-46](), [Justfile:9-20]():

- **Black**: Enforces code formatting [.github/workflows/test.yml:35-38](), [Justfile:11-12]().
- **Mypy**: Performs static type checking across the `llm` codebase [.github/workflows/test.yml:39-42](), [Justfile:17-18]().
- **Ruff**: Lints code for errors, style violations, and complexity [.github/workflows/test.yml:43-46](), [Justfile:19-20]().
- **Cog**: Manages auto-generated CLI help outputs and fragments in Markdown files [.github/workflows/test.yml:29-34](), [Justfile:13-16]().

Sources: [.github/workflows/test.yml:35-46](), [Justfile:9-20]()

---

## 4. Release Process

Releasing a new version of `llm` follows a structured sequence of version bumps, documentation updates, and publishing workflows [docs/contributing.md:57-66]():

1. Update `docs/changelog.md` with descriptions of changes [docs/contributing.md:61]().
2. Update the version number in `pyproject.toml` [docs/contributing.md:62]().
3. Run `just cog` to update generated documentation files such as `docs/fragments.md` with the new version [docs/contributing.md:63]().
4. Create a GitHub Release for the tagged version [docs/contributing.md:64]().
5. Wait for automated publishing to PyPI [docs/contributing.md:65]().
6. Trigger the Homebrew tap regeneration workflow in `simonw/homebrew-llm` [docs/contributing.md:66]().

Sources: [docs/contributing.md:57-66]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytest.ini](pytest.ini)
- [tests/cassettes/test_openai_responses/test_responses_basic_non_streaming.yaml](tests/cassettes/test_openai_responses/test_responses_basic_non_streaming.yaml)
- [tests/cassettes/test_openai_responses/test_responses_basic_streaming.yaml](tests/cassettes/test_openai_responses/test_responses_basic_streaming.yaml)
- [tests/cassettes/test_openai_responses/test_responses_round_trips_encrypted_reasoning.yaml](tests/cassettes/test_openai_responses/test_responses_round_trips_encrypted_reasoning.yaml)
- [tests/cassettes/test_openai_responses/test_responses_tool_use.yaml](tests/cassettes/test_openai_responses/test_responses_tool_use.yaml)
- [tests/cassettes/test_openai_responses/test_responses_tool_use_streaming.yaml](tests/cassettes/test_openai_responses/test_responses_tool_use_streaming.yaml)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_chat.py](tests/test_chat.py)
- [tests/test_keys.py](tests/test_keys.py)
- [tests/test_llm.py](tests/test_llm.py)

</details>



This page documents the pytest-based testing suite for the `llm` codebase. It covers pytest configuration, global test fixtures, mock models for synchronous and asynchronous execution, VCR cassettes for recording and playing back OpenAI responses API interactions, CLI invocation tests via `click.testing.CliRunner`, and plugin registration tests.

Sources: [`pytest.ini`](), [`tests/conftest.py`](), [`tests/test_llm.py`]()

## Pytest Configuration and Environment Setup

The test suite relies on `pytest` and configuration defined in [`pytest.ini`](), alongside initialization hooks in [`tests/conftest.py`](). 

The [`pytest.ini`] file specifies default asyncio loop scopes:
```ini
[pytest]
asyncio_default_fixture_loop_scope = function
```
Sources: [`pytest.ini:1-2`]()

In [`tests/conftest.py`](), `pytest_configure` sets a testing flag `sys._called_from_test = True` to notify the application layer that it is running inside a test environment. Additionally, `pytest_report_header` appends SQLite and `sqlite-utils` versions to the pytest startup output.

```mermaid
graph TD
    subcode ["Code Entity Space"]
    A["pytest_configure" --> B["sys._called_from_test = True"]]
    C["pytest_report_header" --> D["sqlite_version()"]]
    E["env_setup" --> F["LLM_USER_PATH monkeypatch"]]
    
    subsystem ["Natural Language Space"]
    N1["Test Execution Initialization"] --> A
    N2["Diagnostic Header Reporting"] --> C
    N3["Isolated User Directory Setup"] --> E
    
    style A stroke:#000,fill:#fff
    style B stroke:#000,fill:#fff
    style C stroke:#000,fill:#fff
    style D stroke:#000,fill:#fff
    style E stroke:#000,fill:#fff
    style F stroke:#000,fill:#fff
```
Diagram Title: "Test Initialization and Environment Mapping"
Sources: [`tests/conftest.py:1-76`]()

## Core Test Fixtures and Mock Models

[`tests/conftest.py`]() provides a rich set of pytest fixtures designed to isolate user directories, create test databases with automatic teardown finalizers, and register fully functional mock models (`MockModel`, `AsyncMockModel`, `MockKeyModel`, `MockAsyncKeyModel`) and mock embedding models (`EmbedDemo`, `EmbedKeyDemo`).

### Key Fixtures

- `user_path`: Creates an isolated temporary directory `llm.datasette.io` [`tests/conftest.py:33-36`]().
- `db_factory`: Creates `sqlite_utils.Database` instances and adds a test finalizer to automatically close connections upon test completion [`tests/conftest.py:40-48`]().
- `logs_db`: Initializes a `logs.db` database inside the temporary `user_path` [`tests/conftest.py:51-54`]().
- `env_setup`: An `autouse=True` fixture that sets `LLM_USER_PATH` to the isolated temporary directory [`tests/conftest.py:72-75`]().

### Mock Models Implementation

Mock models inherit from `llm.Model`, `llm.AsyncModel`, `llm.KeyModel`, or `llm.AsyncKeyModel`. They allow tests to enqueue expected message queues and inspect execution history without hitting live network endpoints.

```python
class MockModel(llm.Model):
    model_id = "mock"
    attachment_types = frozenset({"image/png", "audio/wav"})
    can_stream = True
    supports_schema = True
    supports_tools = True
...
```

```mermaid
graph TD
    subcode ["Code Entity Space"]
    M1["llm.Model" --> M2["MockModel"]]
    M3["llm.AsyncModel" --> M4["AsyncMockModel"]]
    M5["llm.KeyModel" --> M6["MockKeyModel"]]
    M7["llm.AsyncKeyModel" --> M8["MockAsyncKeyModel"]]
    M9["llm.EmbeddingModel" --> M10["EmbedDemo"]]
    
    subsystem ["Natural Language Space"]
    N1["Synchronous Model Mocking"] --> M2
    N2["Asynchronous Model Mocking"] --> M4
    N3["Key-Authenticated Model Mocking"] --> M6
    N4["Async Key-Authenticated Mocking"] --> M8
    N5["Embedding Model Mocking"] --> M10
    
    style M1 stroke:#000,fill:#fff
    style M2 stroke:#000,fill:#fff
    style M3 stroke:#000,fill:#fff
    style M4 stroke:#000,fill:#fff
    style M5 stroke:#000,fill:#fff
    style M6 stroke:#000,fill:#fff
    style M7 stroke:#000,fill:#fff
    style M8 stroke:#000,fill:#fff
    style M9 stroke:#000,fill:#fff
    style M10 stroke:#000,fill:#fff
```
Diagram Title: "Mock Model Hierarchy and Architecture"
Sources: [`tests/conftest.py:77-211`]()

Sources: [`tests/conftest.py:32-251`]()

## Mocking and VCR Cassettes for OpenAI Responses

For integration tests involving the OpenAI API (such as testing the new Responses API endpoint `https://api.openai.com/v1/responses`), the test suite utilizes HTTP mocking and VCR cassettes stored under `tests/cassettes/test_openai_responses/`.

These YAML cassettes record raw HTTP requests, headers, response status codes, compressed bodies, and event-stream chunks (Server-Sent Events). For instance, `tests/cassettes/test_openai_responses/test_responses_basic_non_streaming.yaml` records a non-streaming POST request to the OpenAI responses API with reasoning effort settings and validates authorization, JSON payloads, and binary-encoded gzip responses [`tests/cassettes/test_openai_responses/test_responses_basic_non_streaming.yaml:1-110`](). Similarly, `tests/cassettes/test_openai_responses/test_responses_tool_use_streaming.yaml` captures SSE streaming event sequences (`response.created`, `response.in_progress`, `response.output_item.added`, `response.function_call_arguments.delta`, etc.) [`tests/cassettes/test_openai_responses/test_responses_tool_use_streaming.yaml:1-126`]().

Sources: [`tests/cassettes/test_openai_responses/test_responses_basic_non_streaming.yaml:1-110`](), [`tests/cassettes/test_openai_responses/test_responses_tool_use_streaming.yaml:1-126`]()

## Async Parity and CLI Testing

Integration and functional tests in [`tests/test_llm.py`]() and [`tests/test_chat.py`]() use Click's `CliRunner` to invoke CLI commands (`cli`, `chat`, `keys`) and verify exit codes, stdout/stderr streams, and database side-effects.

Async parity tests (such as `test_llm_prompt_continue` in [`tests/test_llm.py`]()) parameterize prompt execution over synchronous and asynchronous execution paths (`@pytest.mark.parametrize("async_", (False, True))`) [`tests/test_llm.py:150-194`](). 

Chat interface tests ([`tests/test_chat.py`]()) verify multi-turn interactions, token usage reporting (`-u` / `--usage`), tool chaining (`test_chat_usage_tool_chain`), and conversation persistence in `logs.db` [`tests/test_chat.py:34-108`]().

Key management tests ([`tests/test_keys.py`]()) verify that API keys can be stored securely with `keys.json` permissions (`chmod 600`), retrieved correctly, and overridden by environment variables or CLI `--key` options [`tests/test_keys.py:11-127`]().

Sources: [`tests/test_llm.py:27-194`](), [`tests/test_chat.py:34-140`](), [`tests/test_keys.py:11-127`]()

## Plugin Load and Registration Tests

The test suite includes fixture-driven plugin registration to verify that custom models, embedding models, and hooks integrate correctly with `pluggy` (`llm.plugins.pm`). In [`tests/conftest.py`](), `register_embed_demo_model` defines an inline `MockModelsPlugin` implementing `@llm.hookimpl def register_embedding_models(self, register)` to register `embed_demo`, `embed_key_demo`, and binary/text-only embedding models automatically during test startup [`tests/conftest.py:242-251`]().

Sources: [`tests/conftest.py:12-13`](), [`tests/conftest.py:242-251`]()

---

# Page: CI/CD and Documentation Build

# CI/CD and Documentation Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cog.yml](.github/workflows/cog.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/stable-docs.yml](.github/workflows/stable-docs.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [Justfile](Justfile)
- [docs/.gitignore](docs/.gitignore)
- [docs/Makefile](docs/Makefile)
- [docs/conf.py](docs/conf.py)
- [docs/contributing.md](docs/contributing.md)
- [docs/requirements.txt](docs/requirements.txt)

</details>



This section details the Continuous Integration and Continuous Deployment (CI/CD) pipelines, automated testing matrices, documentation generation systems via Cog and Sphinx, and hosting configurations for the LLM codebase.

---

## 1. GitHub Actions Workflows

The repository uses GitHub Actions to automate testing, code quality checks, package publishing, and documentation maintenance across multiple operating systems and Python versions.

### Test Workflow (`test.yml`)
The main test suite runs on every push and pull request [.github/workflows/test.yml:1-3] across a matrix of operating systems (`ubuntu-latest`, `macos-latest`, `windows-latest`) and Python versions (`3.10`, `3.11`, `3.12`, `3.13`, `3.14`) [.github/workflows/test.yml:10-14].

Key steps executed during the test job:
1. Installs the package in editable mode with development dependencies: `pip install . --group dev` [.github/workflows/test.yml:23-25].
2. Executes the pytest suite: `python -m pytest -vv` [.github/workflows/test.yml:26-28].
3. Validates that documentation generated via Cog is up-to-date (on Ubuntu with Python 3.14) [.github/workflows/test.yml:29-34].
4. Runs code style and static analysis tools (`black --check`, `mypy llm`, `ruff check`) on non-Windows environments [.github/workflows/test.yml:35-46].
5. Verifies package build integrity via `python -m build` [.github/workflows/test.yml:47-49].
6. Runs plugin loading integration scripts like `./tests/test-llm-load-plugins.sh` [.github/workflows/test.yml:50-54].

Sources: [.github/workflows/test.yml:1-60]()

### Cog Automation Workflow (`cog.yml`)
When pull requests are opened or synchronized [.github/workflows/cog.yml:3-5] by repository members [.github/workflows/cog.yml:15], the `cog.yml` workflow runs Cog to update embedded CLI help snippets in Markdown files [.github/workflows/cog.yml:32-34]. If changes are detected in the working tree, it automatically commits and pushes the updates back to the pull request branch [.github/workflows/cog.yml:36-53].

Sources: [.github/workflows/cog.yml:1-52]()

### Publishing Workflow (`publish.yml`)
Triggered automatically upon the creation of a GitHub Release [.github/workflows/publish.yml:1-5]. It first runs the test matrix [.github/workflows/publish.yml:11-29], and upon success, deploys the built distribution to PyPI using trusted publishing (`pypa/gh-action-pypi-publish`) with OIDC token permissions (`id-token: write`) [.github/workflows/publish.yml:30-52].

Sources: [.github/workflows/publish.yml:1-51]()

### Stable Documentation Workflow (`stable-docs.yml`)
Maintains the `stable` git branch either when a release is published or when commits pushed to `main` include the `!stable-docs` keyword [.github/workflows/stable-docs.yml:3-8, 39-46]. It synchronizes documentation file changes to ensure the stable release docs match the deployed reference [.github/workflows/stable-docs.yml:45-64].

Sources: [.github/workflows/stable-docs.yml:1-64]()

```mermaid
graph TD
    PushEvent["push / pull_request"] --> TestJob["test.yml (Matrix OS & Python)"]
    PR_Open["pull_request (internal)"] --> CogJob["cog.yml (Auto-format docs)"]
    ReleaseCreated["release created"] --> PublishJob["publish.yml (PyPI Deploy)"]
    ReleaseCreated --> StableDocsJob["stable-docs.yml (Sync stable branch)"]
    
    TestJob --> PyTestRun["python -m pytest"]
    TestJob --> LintRun["black / mypy / ruff"]
    PublishJob --> PyPIUpload["pypa/gh-action-pypi-publish"]
    
    sub-system:CI["GitHub Actions Infrastructure"]
```
Sources: [.github/workflows/test.yml:1-60](), [.github/workflows/cog.yml:1-52](), [.github/workflows/publish.yml:1-51](), [.github/workflows/stable-docs.yml:1-64]()

---

## 2. Cog-Generated Documentation and `docs/help.md`

LLM uses [Cog](https://github.com/nedbat/cog) to dynamically generate command-line interface documentation and help outputs inside markdown files (`docs/**/*.md`, `docs/*.md`, `README.md`) [Justfile:26-28]. 

### Execution Context
When running Cog locally via `just cog` or in CI workflows, a specialized Python execution environment is passed to prevent configuration corruption and ensure deterministic help text generation [Justfile:27-28]:
```bash
cog -r -p "import sys, os; sys._called_from_test=True; os.environ['LLM_USER_PATH'] = '/tmp'" docs/**/*.md docs/*.md README.md
```
Setting `sys._called_from_test=True` and redirecting `LLM_USER_PATH` to `/tmp` ensures that user configurations, stored logs, and local API keys do not interfere with the generated output embedded in the documentation.

Sources: [Justfile:26-29](), [.github/workflows/test.yml:29-34](), [docs/contributing.md:51-55]()

---

## 3. Sphinx Documentation Configuration (`docs/conf.py`)

The project documentation is authored in Markdown using MyST Parser and rendered via Sphinx [docs/contributing.md:41-43]. The core configuration lives in `docs/conf.py`.

### Key Configuration Elements in `docs/conf.py`
* **Extensions (`extensions`)**:
  - `myst_parser`: Enables MyST Markdown support [docs/conf.py:56].
  - `sphinx_copybutton`: Adds a copy button to code blocks [docs/conf.py:57].
  - `sphinx_markdown_builder`: Allows exporting Sphinx documentation to clean Markdown [docs/conf.py:58].
  - `sphinx.ext.autodoc`: Automatically documents Python modules and APIs [docs/conf.py:59].
* **Theme**: Configured to use the modern `furo` HTML theme (`html_theme = "furo"`) [docs/conf.py:122].
* **Dynamic Versioning**: Extracts project versioning directly from Git using `git describe --tags --always` [docs/conf.py:88-93].
* **Admonition Fallbacks**: Implements a `markdown_admonitions` transform handler via `app.connect("doctree-resolved", ...)` to ensure block quotes and callouts render properly under non-HTML builders [docs/conf.py:6-25].

Sources: [docs/conf.py:1-204]()

---

## 4. ReadTheDocs Integration (`.readthedocs.yaml`)

Documentation hosting is managed via ReadTheDocs using configuration defined in `.readthedocs.yaml`.

### Build Environment Specification
* **OS**: Ubuntu `22.04` [.readthedocs.yaml:4]
* **Python**: Version `3.11` [.readthedocs.yaml:6]
* **Documentation Requirements**: Installed via `docs/requirements.txt` [.readthedocs.yaml:16-17], which specifies exact versions of Sphinx (`7.2.6`), Furo (`2023.9.10`), sphinx-autobuild, MyST-parser, and cogapp [docs/requirements.txt:1-8].
* **Package Installation**: Installs the root package (`.`) via pip in editable/standard method [.readthedocs.yaml:18-19].

Sources: [.readthedocs.yaml:1-19](), [docs/requirements.txt:1-7]()

```mermaid
graph TD
    MarkdownFiles["docs/*.md files"] --> CogCLI["cog tool execution"]
    CogCLI --> MystParser["myst_parser (conf.py)"]
    MystParser --> SphinxBuild["sphinx-build (docs/conf.py)"]
    Requirements["docs/requirements.txt"] --> RTDBuild["ReadTheDocs (.readthedocs.yaml)"]
    RTDBuild --> SphinxBuild
    SphinxBuild --> OutputArtifacts["HTML / PDF / EPUB Outputs"]

    sub-system:Docs["Documentation Build Pipeline"]
```
Sources: [docs/conf.py:1-204](), [.readthedocs.yaml:1-19](), [docs/requirements.txt:1-7]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/changelog.md](docs/changelog.md)
- [docs/fragments.md](docs/fragments.md)
- [docs/logging.md](docs/logging.md)
- [llm/migrations.py](llm/migrations.py)
- [llm/models.py](llm/models.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This page provides a comprehensive technical glossary of codebase-specific terms, core abstractions, data structures, and architectural components within the LLM repository. Each entry defines the conceptual role of the term and points directly to its implementation files, classes, or functions.

---

## Core Abstractions and Data Structures

### Fragment
A reusable piece of text (such as documentation, code files, or remote URLs) that can be referenced multiple times across prompts without duplicating storage in the database [docs/fragments.md:1-5](). Fragments are identified by their content hash and can be loaded via CLI options or plugins [docs/fragments.md:10-17]().
- **Sources:** [docs/fragments.md:1-17]()

### Attachment
An auxiliary binary or text payload (such as an image, audio file, or PDF) included with a prompt for multi-modal model processing [llm/models.py:66-74](). Defined by the `Attachment` dataclass, it computes cryptographic content hashes for identification and resolves MIME types dynamically [llm/models.py:75-103]().
- **Sources:** [llm/models.py:66-141]()

### Part
A structured component of a message or response, representing distinct granular content units such as text, reasoning traces, tool calls, tool results, or attachments. Implemented as subclasses in the parts subsystem [llm/models.py:37-38]().
- **Sources:** [llm/models.py:37-38]()

### Message
A structured conversational turn containing a specific role (user, assistant, system, or tool) and one or more `Part` items, enabling rich serialization and history round-tripping [llm/models.py:37-38]().
- **Sources:** [llm/models.py:37-38]()

### Thread
A logical sequence of related messages or turns representing an ongoing multi-turn conversation session stored in the SQLite logging database.
- **Sources:** [docs/logging.md:157-171]()

### Turn
A single interaction cycle within a conversation or thread, comprising a user prompt (with optional system prompt, fragments, and attachments) and the corresponding model response.
- **Sources:** [docs/logging.md:44-47]()

### KeyModel
A base class for models that require authentication via API keys, managing key resolution from environment variables, configuration files (`keys.json`), or explicit CLI flags [pyproject.toml:1-44]().
- **Sources:** [pyproject.toml:1-44]()

### Alias
A user-defined shortcut or mapping pointing to a specific model identifier (managed via `aliases.json`) or a stored text fragment [docs/fragments.md:130-148]().
- **Sources:** [docs/fragments.md:130-148]()

---

## Storage and Serialization

### Content-Addressed Store
A storage architecture where records (such as messages and fragments) are indexed and retrieved using cryptographic hashes of their content rather than sequential auto-incrementing integer IDs.
- **Sources:** [docs/fragments.md:1-15]()

### BLAKE2b Hash
A cryptographic hash function used across hashing contracts for content-addressing and integrity verification.
- **Sources:** [llm/models.py:6-7]()

### LogStore
The core Python class (`LogStore`) located in `llm/logs.py` responsible for managing the SQLite logging database (`logs.db`), handling thread/turn/message persistence, and executing full-text search (FTS5) queries.
- **Sources:** [docs/logging.md:1-15]()

### condense-json
A Python package dependency (`condense-json>=1.1`) used for compact, deterministic JSON serialization and formatting [pyproject.toml:30-30]().
- **Sources:** [pyproject.toml:30-30]()

### user_dir
A utility function (`user_dir`) that resolves the operating system-specific user data directory (e.g., `~/Library/Application Support/io.datasette.llm/` on macOS) where configuration files, databases, and templates are stored [docs/logging.md:6-15]()
- **Sources:** [docs/logging.md:6-15]()

### cog
A documentation generation tool (`cogapp`) used in development and CI workflows to dynamically execute embedded Python code blocks within Markdown documentation files [pyproject.toml:53-53]()
- **Sources:** [pyproject.toml:53-53]()

---

## Tool Execution and Control Flow

### Toolbox
A logical grouping or container of multiple executable tools registered for function calling during model prompt execution.
- **Sources:** [llm/models.py:145-189]()

### ServerSideTool
A base class (`ServerSideTool`) representing a tool executed entirely within a provider's remote infrastructure rather than locally on the client machine [llm/models.py:191-208](). The framework validates and transports specifications while the provider handles execution [llm/models.py:191-198]().
- **Sources:** [llm/models.py:191-208]()

### ToolCall / ToolResult
Structured representations of a model requesting the execution of a specific tool function (`ToolCall`) and the subsequent output returned back to the model (`ToolResult`).
- **Sources:** [docs/changelog.md:57-57]()

### PauseChain
An internal control-flow exception or state pause triggered when a model execution chain halts to request user approval before executing a local tool call.
- **Sources:** [docs/changelog.md:1-66]()

### CancelToolCall
A control signal or exception used to abort a pending tool call execution chain due to policy restrictions, user cancellation, or validation failure.
- **Sources:** [docs/changelog.md:1-66]()

### StreamEvent
A granular event emitted during asynchronous or synchronous streaming response generation, encapsulating incremental text deltas, reasoning chunks, tool call updates, or provider metadata [llm/models.py:37-38]().
- **Sources:** [llm/models.py:37-38]()

### ChainResponse
A specialized response wrapper managing multi-step prompt executions, tool-call chaining loops, and downstream event propagation.
- **Sources:** [docs/changelog.md:1-66]()

---

## Configuration, Schema, and Extensibility

### Schema DSL
A concise domain-specific language (DSL) supported by CLI options like `--schema` that allows users to quickly define JSON schemas and structured output structures without writing verbose raw JSON.
- **Sources:** [docs/changelog.md:45-45]()

### Collection
A logical grouping of embedded vectors within the embedding subsystem (`embeddings.db`), supporting vector similarity search and batch processing operations via `llm embed` [pyproject.toml:1-44]().
- **Sources:** [pyproject.toml:1-44]()

### hookspec
A specification definition using `pluggy` that declares available plugin hooks, allowing external packages to extend LLM's model loaders, commands, tools, and template engines [pyproject.toml:37-37]().
- **Sources:** [pyproject.toml:37-37]()

### Responses API
OpenAI's advanced completion and reasoning API endpoint interface integrated into the default OpenAI plugin and configured via endpoint flags [docs/changelog.md:62-62]().
- **Sources:** [docs/changelog.md:62-62]()

---

## Architectural Mapping: Natural Language to Code Entities

To bridge conceptual terms to the underlying codebase implementation, the following diagrams map high-level system components and concepts directly to their defining classes, modules, and functions.

Diagram: ConceptToCodeMapping1
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NLFrag["Fragment"]
        NLAttach["Attachment"]
        NLTool["Server-Side Tool"]
        NLLog["Log Store"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CodeFrag["utils.Fragment"]
        CodeAttach["models.Attachment"]
        CodeTool["models.ServerSideTool"]
        CodeLog["logs.LogStore"]
    end

    NLFrag --> CodeFrag
    NLAttach --> CodeAttach
    NLTool --> CodeTool
    NLLog --> CodeLog

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: [llm/models.py:66-103](), [llm/models.py:191-208]()

Diagram: ConceptToCodeMapping2
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NLModel["Key Model"]
        NLPlugin["Plugin Hookspec"]
        NLConfig["User Directory"]
        NLEmbed["Collection"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CodeModel["models.KeyModel"]
        CodePlugin["pluggy.hookspec"]
        CodeConfig["utils.user_dir"]
        CodeCollection["embeddings.Collection"]
    end

    NLModel --> CodeModel
    NLPlugin --> CodePlugin
    NLConfig --> CodeConfig
    NLEmbed --> CodeCollection

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: [pyproject.toml:1-44](), [pyproject.toml:37-37]()