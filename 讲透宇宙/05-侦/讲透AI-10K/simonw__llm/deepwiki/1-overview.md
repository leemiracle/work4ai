<!-- source: DeepWiki mcp.deepwiki.com · repo simonw/llm · page 1 Overview · fetched 2026-11-19 -->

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

