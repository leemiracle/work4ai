<!-- source: DeepWiki mcp.deepwiki.com · repo simonw/llm · page 7 Python API · fetched 2026-11-19 -->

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

