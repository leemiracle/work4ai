<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai · page 14 clai2 Terminal Coding Agent · fetched 2026-11-25 -->

# clai2 Terminal Coding Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/harness/clai2.md](docs/harness/clai2.md)
- [src/pydantic_clai2/AGENTS.md](src/pydantic_clai2/AGENTS.md)
- [src/pydantic_clai2/FILE_MAP.md](src/pydantic_clai2/FILE_MAP.md)
- [src/pydantic_clai2/PLUGINS.md](src/pydantic_clai2/PLUGINS.md)
- [src/pydantic_clai2/README.md](src/pydantic_clai2/README.md)
- [src/pydantic_clai2/docs/reference.md](src/pydantic_clai2/docs/reference.md)
- [src/pydantic_clai2/pydantic_clai2/cli/headless.py](src/pydantic_clai2/pydantic_clai2/cli/headless.py)
- [src/pydantic_clai2/pydantic_clai2/commands.py](src/pydantic_clai2/pydantic_clai2/commands.py)
- [src/pydantic_clai2/pydantic_clai2/config/__init__.py](src/pydantic_clai2/pydantic_clai2/config/__init__.py)
- [src/pydantic_clai2/pydantic_clai2/config/features.py](src/pydantic_clai2/pydantic_clai2/config/features.py)
- [src/pydantic_clai2/pydantic_clai2/config/project_settings.py](src/pydantic_clai2/pydantic_clai2/config/project_settings.py)
- [src/pydantic_clai2/pydantic_clai2/config/settings_store.py](src/pydantic_clai2/pydantic_clai2/config/settings_store.py)
- [src/pydantic_clai2/pydantic_clai2/customization.md](src/pydantic_clai2/pydantic_clai2/customization.md)
- [src/pydantic_clai2/pydantic_clai2/plugins/__init__.py](src/pydantic_clai2/pydantic_clai2/plugins/__init__.py)
- [src/pydantic_clai2/pydantic_clai2/plugins/loader.py](src/pydantic_clai2/pydantic_clai2/plugins/loader.py)
- [src/pydantic_clai2/pydantic_clai2/runtime/session_runtime.py](src/pydantic_clai2/pydantic_clai2/runtime/session_runtime.py)
- [src/pydantic_clai2/pydantic_clai2/runtime/sessions.py](src/pydantic_clai2/pydantic_clai2/runtime/sessions.py)
- [src/pydantic_clai2/pyproject.toml](src/pydantic_clai2/pyproject.toml)
- [tests/clai2/test_command_edges.py](tests/clai2/test_command_edges.py)
- [tests/clai2/test_plugin_git.py](tests/clai2/test_plugin_git.py)
- [tests/clai2/test_plugin_requirements.py](tests/clai2/test_plugin_requirements.py)
- [tests/clai2/test_project_settings.py](tests/clai2/test_project_settings.py)
- [tests/clai2/test_set_menu.py](tests/clai2/test_set_menu.py)
- [tests/clai2/test_settings_compatibility.py](tests/clai2/test_settings_compatibility.py)

</details>



The `pydantic-clai2` package implements an interactive terminal coding agent built on top of Pydantic AI and `pydantic_ai_harness` [src/pydantic_clai2/README.md:1-9](). It reads code, edits files, executes shell commands, and streams execution steps through an extensible architecture. This page provides a high-level overview of the package structure, architecture layers, entrypoints, and child pages.

Sources: [src/pydantic_clai2/README.md:1-15]()

## Architecture Layers

The `clai2` ecosystem is divided into three distinct operational layers, separating core agent execution from reusable capabilities and terminal presentation [src/pydantic_clai2/AGENTS.md:13-23]().

Title: "clai2 Operational Layers Architecture"
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Prompt["User Coding Prompt"]
        NL_Command["Slash Command Input"]
    end

    subgraph "Code Entity Space"
        Core["pydantic_ai\nAgent Loop & Hooks\n(Agent, AbstractAgent)"]
        Harness["pydantic_ai_harness\nComposable Capabilities\n(Coder, Shell, FileSystem)"]
        Shell["pydantic_clai2\nPrompt Loop, UI & Commands\n(app.py, Commands, PluginHost)"]
    end

    NL_Prompt --> Shell
    NL_Command --> Shell
    Shell --> Core
    Core --> Harness
```
Sources: [src/pydantic_clai2/AGENTS.md:13-23]()

- **Pydantic AI Core**: Manages the agent execution loop, hooks, events, and toolsets without awareness of the terminal environment [src/pydantic_clai2/AGENTS.md:17-17]().
- **`pydantic_ai_harness`**: Provides reusable non-terminal capabilities such as `Coder`, `Shell`, and file system access [src/pydantic_clai2/AGENTS.md:18-18]().
- **`pydantic_clai2`**: Implements the terminal prompt loop, rendering, slash commands, and plugin loading via `app.py` and commands [src/pydantic_clai2/AGENTS.md:19-19]().

Sources: [src/pydantic_clai2/AGENTS.md:13-23]()

## CLI Entrypoints and Initialization

The package exposes the `clai2` and `pydantic-clai2` command-line entrypoints, which map to the `main` function in `pydantic_clai2.__main__` [src/pydantic_clai2/pyproject.toml:97-100](). Startup parses arguments without immediately loading the full agent or provider models [src/pydantic_clai2/PLUGINS.md:17-21](). Interactive startup defers model menus until requested, while enabled plugins load prior to the first prompt [src/pydantic_clai2/PLUGINS.md:17-24]().

Title: "clai2 Natural Language to CLI Initialization Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Input["CLI Argument Input\n(clai2 --worktree my-task)"]
    end

    subgraph "Code Entity Space"
        CLI["clai2 Entrypoint\n(pydantic_clai2.__main__:main)"]
        Args["Argument Parsing\n(clai2 --help)"]
        Env["Load Nearest .env\n(python-dotenv)"]
        Loader["PluginLoader\n(Load Enabled Plugins)"]
        PromptLoop["Interactive Session Loop\n(open_stock_agent)"]
    end

    NL_Input --> CLI
    CLI --> Args
    Args --> Env
    Env --> Loader
    Loader --> PromptLoop
```
Sources: [src/pydantic_clai2/pyproject.toml:97-100](), [src/pydantic_clai2/PLUGINS.md:17-24]()

Sources: [src/pydantic_clai2/pyproject.toml:97-100](), [src/pydantic_clai2/PLUGINS.md:17-24]()

---

## Plugin System and Commands

`pydantic-clai2` features a declarative plugin architecture where subclasses of `Plugin` or bare capability objects contribute tools, instructions, commands, renderers, and lifecycle hooks through `PluginHost` [src/pydantic_clai2/PLUGINS.md:3-9](), [src/pydantic_clai2/AGENTS.md:27-42](). 

For details on `Plugin`, `PluginHost`, `PluginLoader`, declarative contributions, drop-in and project plugins, and the built-in plugin set, see [Plugin System and Commands](#14.1).

Sources: [src/pydantic_clai2/PLUGINS.md:1-15](), [src/pydantic_clai2/AGENTS.md:27-42]()

## Terminal UI and Rendering

The terminal interface utilizes `prompt_toolkit` and `termflow-md` to manage live prompt rendering, transcripts, menus, and status lines [src/pydantic_clai2/pyproject.toml:60-64](). It supports prompt history persistence, inline code execution styling, tool output rendering, and keyboard interrupts.

For details on the live prompt, prompt surface, menus, status line, tool output rendering, interrupts, and shell passthrough, see [Terminal UI and Rendering](#14.2).

Sources: [src/pydantic_clai2/pyproject.toml:60-64]()

## Sessions, Tasks, and Worktrees

Conversations and runtime execution states are managed via SQLite-backed session stores and task catalogs [src/pydantic_clai2/FILE_MAP.md:17-29](). Support for Git worktrees enables isolated checkouts for background tasks or speculative edits [src/pydantic_clai2/FILE_MAP.md:27-28]().

For details on the runtime session lifecycle, task catalog, session browser/resume, project identity, git worktrees, and speculative execution, see [Sessions, Tasks, and Worktrees](#14.3).

Sources: [src/pydantic_clai2/FILE_MAP.md:17-29]()

## Configuration, Auth, and Model Selection

Settings, API keys, and credential stores are managed through SQLite storage (`config.db`) and OS keychains with encryption support via `cryptography` [src/pydantic_clai2/pyproject.toml:69-71](). Model selection handles multiple providers, OAuth/PKCE sign-ins, and layered configurations [src/pydantic_clai2/PLUGINS.md:73-86]().

For details on the SQLite settings store, credential management, API keys, OAuth/PKCE, OpenRouter/GitHub Copilot authentication, and model settings layering, see [Configuration, Auth, and Model Selection](#14.4).

Sources: [src/pydantic_clai2/pyproject.toml:69-71](), [src/pydantic_clai2/PLUGINS.md:73-86]()

## clai2 Web UI

The built-in web plugin exposes a FastAPI and Starlette-based server backend communicating with a React and Vite frontend interface (`web-ui`) [src/pydantic_clai2/pyproject.toml:60-61](). This allows remote access and browser-based chat interactions.

For details on the web built-in plugin, its protocol, React/Vite web-ui sources, and remote access, see [clai2 Web UI](#14.5).

Sources: [src/pydantic_clai2/pyproject.toml:60-61]()

## Telemetry, Self-Update, and Distribution

Telemetry plugins integrate Logfire and OpenTelemetry for observability and run tracking [src/pydantic_clai2/pyproject.toml:74-76](). Self-update commands manage package upgrades across stable and bleeding-edge channels.

For details on Logfire/PostHog telemetry plugins, settings compatibility, CLI entrypoints, self-update, and release channels, see [Telemetry, Self-Update, and Distribution](#14.6).

Sources: [src/pydantic_clai2/pyproject.toml:74-76]()

---

