<!-- source: DeepWiki mcp.deepwiki.com · repo simonw/llm · page 4 Plugin System · fetched 2026-11-19 -->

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

