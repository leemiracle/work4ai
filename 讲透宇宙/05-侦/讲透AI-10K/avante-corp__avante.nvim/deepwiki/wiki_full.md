# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/avante.txt](doc/avante.txt)
- [lua/avante/api.lua](lua/avante/api.lua)
- [lua/avante/commands.lua](lua/avante/commands.lua)
- [lua/avante/config.lua](lua/avante/config.lua)
- [lua/avante/init.lua](lua/avante/init.lua)
- [plugin/avante.lua](plugin/avante.lua)

</details>



## Purpose and Scope

**avante.nvim** is a Neovim plugin designed to emulate the behavior of the Cursor AI IDE directly inside Neovim [README.md:15-15, lua/avante/init.lua:5-7]. It provides AI-driven code assistance, interactive chat panels, autonomous code editing via tool use, and the ability to apply AI recommendations directly to source files with minimal friction [lua/avante/init.lua:5-18].

This page serves as a high-level architectural entry point to the `avante.nvim` codebase. It details the core subsystems—bridging natural language user requests to concrete code entities, outlining the runtime architecture, and linking to detailed child pages.

Sources: `README.md:15-15`, `lua/avante/init.lua:5-18`

---

## High-Level Architecture

The avante.nvim system spans multiple execution layers, mapping natural language specifications and developer interactions onto core Lua runtime modules, high-performance Rust native libraries, and an out-of-process Python Retrieval-Augmented Generation (RAG) service.

### System Architecture Diagram

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        UserPrompt["User Prompt / Zen Mode Input"]
        WorkspaceInstructions["Project Instructions (avante.md)"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        PluginEntry["plugin/avante.lua"]
        CoreInit["lua/avante/init.lua:Avante"]
        PublicAPI["lua/avante/api.lua:ask() / zen_mode()"]
        ConfigEngine["lua/avante/config.lua"]
        ProviderSubsystem["lua/avante/providers/init.lua"]
        RagClient["lua/avante/rag_service.lua"]
        RustNative["avante_lib FFI / Rust Crates"]
    end

    UserPrompt --> PluginEntry
    PluginEntry --> CoreInit
    CoreInit --> PublicAPI
    PublicAPI --> ConfigEngine
    PublicAPI --> ProviderSubsystem
    WorkspaceInstructions --> RustNative
    RagClient --> RustNative
```
*Sources: `plugin/avante.lua:77-113`, `lua/avante/init.lua:79-93`, `lua/avante/api.lua:128-197`, `lua/avante/config.lua:1-74`*

### Core Components

1. **Neovim Lua Plugin Core (`lua/avante/`)**: Handles user command routing (`plugin/avante.lua`), tab-local state tracking (`lua/avante/init.lua`), configuration resolution (`lua/avante/config.lua`), and public API entry points (`lua/avante/api.lua`).
2. **Provider & ACP Abstraction (`lua/avante/providers/`)**: Manages model execution backends (OpenAI, Claude, Copilot, Ollama, etc.) and Agent Client Protocol (ACP) client lifecycles.
3. **Rust Native Libraries (`avante-templates`, `avante-tokenizers`, `avante-repo-map`, `avante-html2md`)**: Performance-critical text manipulation, tree-sitter workspace mapping, and prompt rendering loaded via FFI through `avante_lib`.
4. **Python RAG Service (`py/rag-service/`)**: An optional out-of-process FastAPI and ChromaDB application communicating with Neovim to supply context retrieval.

Sources: `plugin/avante.lua:1-183`, `lua/avante/init.lua:1-138`, `lua/avante/api.lua:1-198`, `lua/avante/config.lua:1-208`

---

## Key Concepts and Request Lifecycle

The plugin operates around stateful tab containers (`Avante.sidebars`), selection buffers (`Avante.selections`), and asynchronous streaming pipelines. 

### Request Flow Diagram

```mermaid
graph TD
    subgraph Natural_Language_Input ["Natural Language Input"]
        CmdExecution[":AvanteAsk / :AvanteChat"]
    end

    subgraph Control_Flow ["Control Flow & State"]
        ApiModule["lua/avante/api.lua:ask()"]
        SidebarManager["lua/avante/init.lua:get()"]
    end

    subgraph Execution_Backend ["Execution & Dispatch"]
        ProviderResolve["lua/avante/providers/init.lua"]
        ToolExecutor["lua/avante/tools/base/init.lua"]
    end

    CmdExecution --> ApiModule
    ApiModule --> SidebarManager
    SidebarManager --> ProviderResolve
    ProviderResolve --> ToolExecutor
```
*Sources: `lua/avante/api.lua:142-197`, `lua/avante/init.lua:79-93`, `lua/avante/commands.lua:154-173`*

- **Agentic vs. Legacy Mode**: In agentic mode, the LLM is given access to system tools (bash execution, file editing, grep search) via a dispatch framework (`lua/avante/tools/`) [lua/avante/init.lua:14-14].
- **Fast Apply**: A specialized lightweight model configuration designed to rapidly apply code diffs directly to target buffers (`lua/avante/config.lua:107-122`).
- **Zen Mode**: A full-view layout mimicking terminal-based coding agent CLIs while maintaining full integration with Neovim buffer manipulation and plugins (`lua/avante/api.lua:128-139`, `lua/avante/init.lua:53-58`).

Sources: `lua/avante/init.lua:14-58`, `lua/avante/api.lua:128-139`, `lua/avante/config.lua:107-122`

---

## Child Pages & Navigation

For deeper technical details, consult the following child pages:

- [Getting Started & Installation](#1.1) — Installation procedures, mandatory/optional dependencies (`plenary.nvim`, `nui.nvim`, `mega.cmdparse`), building native libraries via Cargo, health checks, and FAQs [lua/init.lua:28-42].
- [Configuration Reference](#1.2) — Detailed breakdown of `config.lua` defaults, `vim.g.avante` option overrides, provider and `acp_provider` definition tables, deprecations, and persisted model states [lua/avante/config.lua:1-158].
- [Commands, Keymaps and Public API](#1.3) — User command registrations in `plugin/avante.lua`, `:Avante` subcommands (including RAG and ACP controls), default keybindings, and programmatic `avante.api` functions [plugin/avante.lua:77-183, lua/avante/api.lua:1-198].

Sources: `lua/avante/init.lua:28-42`, `lua/avante/config.lua:1-158`, `plugin/avante.lua:77-183`, `lua/avante/api.lua:1-198`

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.luarc.json](.luarc.json)
- [README.md](README.md)
- [lua/avante/config.lua](lua/avante/config.lua)
- [lua/avante/faq.lua](lua/avante/faq.lua)
- [lua/avante/health.lua](lua/avante/health.lua)
- [luarc.json.template](luarc.json.template)
- [scripts/lua-typecheck.sh](scripts/lua-typecheck.sh)
- [scripts/setup-deps.sh](scripts/setup-deps.sh)

</details>



## Purpose and Scope

This document details the bootstrap process, dependency requirements, native library compilation, environment health diagnostics, and common troubleshooting configurations for `avante.nvim`. It is targeted at developers and advanced users setting up the AI-driven coding assistant ecosystem within Neovim.

---

## 1. Prerequisites and System Requirements

To run `avante.nvim` successfully, your environment must satisfy core toolchain and plugin requirements.

* **Neovim Version**: Neovim `v0.12+` is strictly required [README.md:7()].
* **Required Plugins**:
  * `plenary.nvim` (`nvim-lua/plenary.nvim`) [lua/avante/health.lua:11-14]()
  * `nui.nvim` (`MunifTanjim/nui.nvim`) [lua/avante/health.lua:15-18]()
* **Optional Integrations**:
  * Icon providers: `nvim-web-devicons` or `mini.icons` [lua/avante/health.lua:30-34]()
  * Input providers: `snacks.nvim` or `dressing.nvim` [lua/avante/health.lua:38-53]()
  * Copilot backend: `copilot.lua` or `copilot.vim` [lua/avante/health.lua:59-65]()
  * TreeSitter: Essential parsers such as `markdown` [lua/avante/health.lua:76-78]()

```mermaid
graph TD
  A["Neovim v0.12+ runtime"] --> B["Plugin Manager lazy.nvim"]
  B --> C["plenary.nvim"]
  B --> D["nui.nvim"]
  B --> E["Optional: snacks.nvim / copilot.lua"]
  C --> F["lua/avante/health.lua"]
  D --> F
  E --> F
```
*Sources: [README.md:7-13](), [lua/avante/health.lua:6-69]()*

---

## 2. Installation via Package Managers

The standard installation method uses `lazy.nvim`. The setup routine initializes plugin dependencies, configures global options via `vim.g.avante`, and triggers the build target to compile native elements.

```lua
{
  "yetone/avante.nvim",
  event = "VeryLazy",
  lazy = false,
  version = false,
  opts = {
    -- add any opts here
  },
  build = "make",
  dependencies = {
    "nvim-lua/plenary.nvim",
    "MunifTanjim/nui.nvim",
    -- Optional dependencies:
    "nvim-treesitter/nvim-treesitter",
    "stevearc/dressing.nvim",
    "folke/snacks.nvim",
    "nvim-tree/nvim-web-devicons",
  },
}
```

```mermaid
graph TD
  UserConfig["User init.lua config"] -->|vim.g.avante| ConfigModule["lua/avante/config.lua"]
  LazyManager["lazy.nvim bootstrap"] -->|build = make| NativeBuild["Build Native Libraries"]
  LazyManager -->|dependencies| Plenary["plenary.nvim"]
  LazyManager -->|dependencies| Nui["nui.nvim"]
```
*Sources: [lua/avante/config.lua:1-74](), [.github/ISSUE_TEMPLATE/bug_report.yml:49-67]()*

---

## 3. Building Native Components

`avante.nvim` includes native components and optional RAG service support. Building from source invokes the repository's build pipelines.

* **Unix / Linux / macOS**: Run `make` or `make BUILD_FROM_SOURCE=true` [.github/ISSUE_TEMPLATE/bug_report.yml:59-60()].
* **Windows**: Execute the PowerShell build script:
  ```powershell
  powershell -ExecutionPolicy Bypass -File Build.ps1 -BuildFromSource false
  ```
  [.github/ISSUE_TEMPLATE/bug_report.yml:61()]

*Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:49-67]()*

---

## 4. Health Checks and Diagnostics

The plugin exposes a health check module via `require("avante.health").check()`. This routine verifies required plugins, icon support, input UI providers, Copilot integration, and TreeSitter configuration.

```lua
-- Run health check inside Neovim
:checkhealth avante
```

The underlying health check execution sequence is defined in `lua/avante/health.lua`:

* **`M.check()`**: Evaluates required modules (`plenary` and `nui.popup`), icons, input providers (`dressing`, `snacks`, or `native`), and optional AI backends like Copilot [lua/avante/health.lua:6-69]().
* **`M.check_treesitter()`**: Validates that essential parsers (such as `markdown`) and the `vim.treesitter.highlighter` are properly loaded [lua/avante/health.lua:72-106]().

```mermaid
graph TD
  HealthCmd[":checkhealth avante"] --> MCheck["lua/avante/health.lua: M.check()"]
  MCheck --> CheckPlugins["Verify plenary.nvim & nui.nvim"]
  MCheck --> CheckInput["Verify Input Provider (snacks / dressing / native)"]
  MCheck --> CheckCopilot["Verify copilot.lua if configured"]
  MCheck --> CheckTS["lua/avante/health.lua: M.check_treesitter()"]
  CheckTS --> CheckMarkdown["Verify Markdown Parser & Highlighter"]
```
*Sources: [lua/avante/health.lua:1-108]()*

---

## 5. Frequently Asked Questions (FAQ) & Troubleshooting

Common operational challenges and configuration overrides are handled via `lua/avante/faq.lua`.

### Disabling Agentic Mode
By default, Avante operates in `agentic` mode using AI tools to automatically generate and apply file edits. To fall back to legacy planning mode, update your configuration:

```lua
vim.g.avante = {
  mode = "legacy",
}
```
You can also keep agentic mode active while blacklisting specific tools [lua/avante/faq.lua:6-26]():

```lua
vim.g.avante = {
  mode = "agentic",
  disabled_tools = { "bash", "python" },
}
```
*Sources: [lua/avante/faq.lua:1-26]()*

### Missing Default Keymaps
If default keymaps fail to bind, it is typically because they conflict with existing user or plugin mappings. Avante never overrides active mappings automatically [lua/avante/faq.lua:27-30](). You must configure them explicitly or clear conflicting mappings.

### Markdown Rendering Integration
To render Avante chat buffers correctly using markdown plugins like `render-markdown.nvim`, ensure you add `"Avante"` to the supported filetypes [lua/avante/faq.lua:32-44]():

```lua
{
  "MeanderingProgrammer/render-markdown.nvim",
  opts = {
    file_types = { "markdown", "Avante" },
  },
  ft = { "markdown", "Avante" },
}
```
*Sources: [lua/avante/faq.lua:27-46]()*

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lua/avante/config.lua](lua/avante/config.lua)
- [tests/config_spec.lua](tests/config_spec.lua)

</details>



## Purpose and Scope
This page details the configuration architecture of `avante.nvim`, defined primarily in `lua/avante/config.lua` [lua/avante/config.lua:1](). It covers default settings, integration with `vim.g.avante`, explicit `setup()` overrides, provider configurations (including custom LLM backends and Agent Client Protocol [ACP] providers), deprecation handling, and the persistence of last-used models.

---

## 1. Configuration Resolution and Priority

The configuration system merges options from three distinct sources in a specific precedence order:
1. **Explicit `setup()` arguments** passed by the user in Neovim initialization files.
2. **Global variable options** defined in `vim.g.avante`.
3. **Internal defaults** specified in `lua/avante/config.lua`.

Additionally, if no provider is explicitly configured, avante queries the persisted state via `Config.get_last_used_model()` to restore the previously active provider and model combination [tests/config_spec.lua:50-63]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Configuration Sources"]
        A["Explicit setup args"] --> C["Config Resolution Engine"]
        B["Global vim.g.avante"] --> C
        D["Default config.lua Values"] --> C
        E["Persisted Model State"] --> C
    end
    subgraph CodeEntitySpace["Code Implementation"]
        C --> F["Config.setup(opts)"]
        F --> G["vim.tbl_deep_extend()"]
        G --> H["Config.get_last_used_model()"]
        H --> I["Resolved Config State"]
    end
```
*Sources: [lua/avante/config.lua:1](), [tests/config_spec.lua:1-85]()*

---

## 2. Core Configuration Structures (`lua/avante/config.lua`)

The configuration table exposes several major sub-tables controlling core behavior, window layouts, integrations, and tool permissions.

### Behavior Options (`behaviour`)
The `behaviour` sub-table controls automation flags, diff generation strategies, and token counting:
- `auto_suggestions`: Enables experimental inline code suggestions (`boolean`, default `false`).
- `auto_set_keymaps`: Automatically installs default keymaps when no conflicts exist (`boolean`, default `true`).
- `minimize_diff`: Removes unchanged lines when applying code blocks (`boolean`, default `true`).
- `enable_token_counting`: Tracks token consumption from API responses (`boolean`, default `true`).
- `auto_approve_tool_permissions`: Controls automatic execution rights for agent tools (`boolean | string[]`).

### Windows and UI Integration
- `windows`: Controls sidebar positioning (`position = "right"`), width, and text wrapping [lua/avante/config.lua:68-72]().
- `input`: Configures `vim.ui.input` wrappers, supporting providers like `"native"`, `"dressing"`, or `"snacks"` [lua/avante/config.lua:167-171]().
- `selector`: Configures file or model selector integrations (`native`, `fzf_lua`, `mini_pick`, `snacks`, or `telescope`) [lua/avante/config.lua:93-104]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["User Preferences"]
        J["Window Layout & Sidebar Position"]
        K["Input & Selector Providers"]
        L["Behavior & Token Tracking"]
    end
    subgraph CodeEntitySpace["Code Entity Mapping"]
        J --> M["Config.windows"]
        K --> N["Config.input & Config.selector"]
        L --> O["Config.behaviour"]
        M --> P["lua/avante/config.lua"]
        N --> P
        O --> P
    end
```
*Sources: [lua/avante/config.lua:1](), [lua/avante/config.lua:68-104]() *

---

## 3. Provider and ACP Provider Tables

### Standard Providers (`providers`)
Avante supports multi-backend LLM resolution via the `providers` configuration table. Each provider entry defines endpoints, timeout thresholds, models, and custom request bodies:

```lua
vim.g.avante = {
  provider = "claude",
  providers = {
    claude = {
      endpoint = "https://api.anthropic.com",
      model = "claude-sonnet-4-20250514",
      timeout = 30000,
      extra_request_body = {
        temperature = 0.75,
        max_tokens = 20480,
      },
    },
  },
}
```
*Sources: [lua/avante/config.lua:40-54]()*

### Agent Client Protocol (ACP) Providers (`acp_providers`)
ACP allows integration with external command-line agent daemons (such as Gemini CLI or custom codex wrappers) using JSON-RPC communication over standard streams:

```lua
vim.g.avante = {
  acp_providers = {
    ["gemini-cli"] = {
      command = "gemini",
      args = { "--experimental-acp" },
      env = {
        NODE_NO_WARNINGS = "1",
        GEMINI_API_KEY = os.getenv("GEMINI_API_KEY"),
      },
    },
  },
}
```
*Sources: [lua/avante/config.lua:133-151]()*

---

## 4. Deprecations and Persisted Model State

Avante tracks user interactions to remember the last utilized provider and model combination. When no explicit provider override is set via `vim.g.avante` or `setup()`, `Config.get_last_used_model()` is invoked to restore the active state [tests/config_spec.lua:50-63]().

Legacy options and deprecated fields are sanitized during initialization to prevent runtime errors, with warnings logged via `vim.notify` or internal logging facilities when schema migrations are required.

*Sources: [lua/avante/config.lua:1](), [tests/config_spec.lua:50-84]()*

---

# Page: Commands, Keymaps and Public API

# Commands, Keymaps and Public API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/avante.txt](doc/avante.txt)
- [lua/avante/api.lua](lua/avante/api.lua)
- [lua/avante/commands.lua](lua/avante/commands.lua)
- [lua/avante/init.lua](lua/avante/init.lua)
- [plugin/avante.lua](plugin/avante.lua)

</details>



## Purpose and Scope
This page details the user-facing commands, subsystem subparsers, keymap bindings, and public API functions exposed by `avante.nvim`. It bridges the user interface interactions (`plugin/avante.lua`, `lua/avante/commands.lua`) to the underlying runtime operations and configuration management (`lua/avante/api.lua`, `lua/avante/init.lua`).

Sources: `plugin/avante.lua:1-183` [plugin/avante.lua](), `lua/avante/commands.lua:1-111` [lua/avante/commands.lua](), `lua/avante/api.lua:1-198` [lua/avante/api.lua](), `lua/avante/init.lua:140-159` [lua/avante/init.lua]()

---

## User Commands and Subcommands (`plugin/avante.lua`)
Avante registers several global Neovim user commands via `vim.api.nvim_create_user_command` in `plugin/avante.lua`. These commands handle argument parsing using `Utils.parse_args()` and delegate directly to `avante.api` or internal modules.

```
+-------------------------------------------------------+
|                Natural Language Space                 |
|  ":AvanteAsk", ":AvanteChat", ":AvanteSwitchProvider" |
+---------------------------+---------------------------+
                            |
                            v
+-------------------------------------------------------+
|                  Code Entity Space                    |
|  - plugin/avante.lua: nvim_create_user_command        |
|  - lua/avante/commands.lua: M.setup() via cmdparse    |
|  - lua/avante/api.lua: M.ask(), M.switch_provider()   |
+-------------------------------------------------------+
```
*Diagram 1: Command Resolution Flow from User Input to Code Entities*

Sources: `plugin/avante.lua:77-183` [plugin/avante.lua](), `lua/avante/commands.lua:154-173` [lua/avante/commands.lua]()

### Core Commands Reference
- `:AvanteAsk [question] [position=left|right|top|bottom] [ask=true|false]` [lua/avante/commands.lua:33-37]() — Invokes `require("avante.api").ask()` with parsed arguments and visual selection context [plugin/avante.lua:77-97]().
- `:AvanteChat [args]` [lua/avante/commands.lua:40-41]() — Opens a chat session with `ask = false` [plugin/avante.lua:98-107]().
- `:AvanteChatNew [args]` [lua/avante/commands.lua:43-45]() — Creates a new chat session by setting `new_chat = true` [plugin/avante.lua:108-113]().
- `:AvanteToggle` [lua/avante/commands.lua:95-97]() — Toggles the sidebar visibility via `require("avante").toggle()` [plugin/avante.lua:114-117]().
- `:AvanteBuild [source=true|false]` [lua/avante/commands.lua:55-57]() — Compiles native Rust dependencies using `require("avante.api").build()` [plugin/avante.lua:118-128]().
- `:AvanteEdit` [lua/avante/commands.lua:59-61]() — Edits selected block or line range via `require("avante.api").edit()` [plugin/avante.lua:129-133]().
- `:AvanteRefresh` [lua/avante/commands.lua:67-69]() — Refreshes windows via `require("avante.api").refresh()` [plugin/avante.lua:134-137]().
- `:AvanteFocus` [lua/avante/commands.lua:63-65]() — Switches focus windows via `require("avante.api").focus()` [plugin/avante.lua:138-141]().

Sources: `plugin/avante.lua:77-141` [plugin/avante.lua](), `lua/avante/commands.lua:33-111` [lua/avante/commands.lua]()

---

## Complex Subcommands and Parsers (`lua/avante/commands.lua`)
Advanced subsystems like RAG management and provider switching use `mega.cmdparse` parameter parsing to construct subcommand trees.

```
+-------------------------------------------------------+
|                Natural Language Space                 |
|             ":Avante rag start / stop"                |
+---------------------------+---------------------------+
                            |
                            v
+-------------------------------------------------------+
|                  Code Entity Space                    |
|  - lua/avante/commands.lua: M.setup()                 |
|  - mega.cmdparse: ParameterParser                     |
|  - lua/avante/rag_service.lua: run_rag_service()      |
+-------------------------------------------------------+
```
*Diagram 2: Subcommand Parsing Architecture for RAG Operations*

Sources: `lua/avante/commands.lua:115-173` [lua/avante/commands.lua]()

### Subcommand Reference
- `:Avante rag start` [lua/avante/commands.lua:8-9]() — Starts the RAG service and indexes the project (`require("avante.rag_service").run_rag_service()`) [lua/avante/commands.lua:162-170]().
- `:Avante rag stop` [lua/avante/commands.lua:10-11]() — Stops the running RAG service instance.
- `:Avante rag status` [lua/avante/commands.lua:12-13]() — Reports health status of the RAG backend.
- `:Avante rag query [text...]` [lua/avante/commands.lua:14-20]() — Queries the project via `require("avante.rag_service").retrieve()` and renders results in a markdown scratch split [lua/avante/commands.lua:115-152]().
- `:AvanteSwitchProvider [--save] [--acp {true|false}] [filter]` [lua/avante/commands.lua:75-80]() — Interactive provider selection menu via `require("avante.ui.selector")` [plugin/avante.lua:142-183]().

Sources: `lua/avante/commands.lua:8-27` [lua/avante/commands.lua](), `plugin/avante.lua:142-183` [plugin/avante.lua]()

---

## Public API (`lua/avante.api`)
The `avante.api` module exposes programmatic entry points for plugin extension and custom bindings.

| Function Signature | Description | Key Parameters |
| :--- | :--- | :--- |
| `M.switch_selector_provider(target_provider)` [lua/avante/api.lua:19-25]() | Overrides configuration for the selector UI provider. | `target_provider: avante.SelectorProvider` |
| `M.switch_input_provider(target_provider)` [lua/avante/api.lua:27-34]() | Overrides configuration for the input prompt provider. | `target_provider: avante.InputProvider` |
| `M.switch_provider(provider_name, save_choice)` [lua/avante/api.lua:36-44]() | Refreshes active provider context and optionally persists selection. | `provider_name`, `save_choice?: boolean` |
| `M.build(opts)` [lua/avante/api.lua:61-112]() | Triggers compilation of Rust FFI components via `cargo` or download scripts. | `opts?: {source: boolean}` |
| `M.ask(opts)` [lua/avante/api.lua:142-197]() | Core request dispatcher handling sidebar visibility, visual selection, and prompts. | `opts?: AskOptions` |
| `M.zen_mode(opts)` / `M.full_view_ask(opts)` [lua/avante/api.lua:128-139]() | Opens full-view sidebar mode emulating terminal coding agent harnesses. | `opts?: AskOptions` |

Sources: `lua/avante/api.lua:19-197` [lua/avante/api.lua]()

---

## Keymaps and Plugs (`lua/avante/init.lua`)
Default `<Plug>` mappings are registered in `H.keymaps()` under `lua/avante/init.lua`, enabling users to map operations across normal and visual modes.

- `<Plug>(AvanteAsk)` [lua/avante/init.lua:146]() — Invokes `require("avante.api").ask()` [lua/avante/init.lua:146]().
- `<Plug>(AvanteAskNew)` [lua/avante/init.lua:147-152]() — Invokes `require("avante.api").ask({ new_chat = true })` [lua/avante/init.lua:149-150]().
- `<Plug>(AvanteChat)` [lua/avante/init.lua:153-158]() — Invokes `require("avante.api").ask({ ask = false })` [lua/avante/init.lua:156]().
- `<Plug>(AvanteZenMode)` [lua/avante/init.lua:159]() — Invokes `require("avante.api").zen_mode()` [lua/avante/init.lua:159]().

Sources: `lua/avante/init.lua:140-159` [lua/avante/init.lua]()

---

# Page: Core Runtime Architecture

# Core Runtime Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lua/avante/api.lua](lua/avante/api.lua)
- [lua/avante/init.lua](lua/avante/init.lua)
- [lua/avante/llm.lua](lua/avante/llm.lua)

</details>



## Purpose and Scope
This document provides an overview of the core runtime architecture of `avante.nvim`. It outlines the plugin bootstrap sequence, tab-local state isolation, and the end-to-end request lifecycle from user input to LLM response handling. 

For detailed technical specifications, consult the child pages:
- [LLM Engine and Streaming Pipeline](#2.1)
- [Prompt Templates and Context Assembly](#2.2)
- [Chat History and Persistence](#2.3)
- [Type System and Shared Contracts](#2.4)

---

## 1. Plugin Bootstrap and Initialization

The plugin bootstrap sequence initializes global state tables, registers user commands, binds default keymaps, and sets up cleanup hooks for external processes such as Agent Client Protocol (ACP) clients. Entry points are defined across `lua/avante/init.lua` and `lua/avante/api.lua`.

```mermaid
graph TD
    sub:Bootstrap["Plugin Bootstrap & Setup"]
    sub:Bootstrap --> InitState["Initialize Tables<br/>lua/avante/init.lua:79-93"]
    InitState --> RegisterCmds["Register User Commands<br/>plugin/avante.lua"]
    InitState --> BindKeymaps["Bind Keymaps<br/>lua/avante/init.lua:144-159"]
    InitState --> SetupACP["Setup ACP Cleanup Hooks<br/>lua/avante/init.lua:113-138"]
```
*Sources: [lua/avante/init.lua:79-159](), [lua/avante/api.lua:1-198]()*

---

## 2. Tab-Local State Management

`avante.nvim` isolates UI elements and active contexts per Neovim tab page. The global module table `Avante` (`lua/avante/init.lua`) maintains maps keyed by tab or handles active session references via `M.current`.

```mermaid
graph TD
    sub:State["Tab-Local State Containers"]
    sub:State --> Sidebars["M.sidebars<br/>lua/avante/init.lua:82"]
    sub:State --> Selections["M.selections<br/>lua/avante/init.lua:85"]
    sub:State --> Suggestions["M.suggestions<br/>lua/avante/init.lua:87"]
    sub:State --> Current["M.current<br/>lua/avante/init.lua:89"]
```
*Sources: [lua/avante/init.lua:79-93]()*

---

## 3. The Request Lifecycle

When a user triggers an action (such as `:AvanteAsk` or `:AvanteChat`), the request flows from public API wrappers through prompt assembly, provider resolution, and execution within the LLM streaming pipeline or agent loop.

```mermaid
graph TD
    UserAction["User Action / Command<br/>lua/avante/api.lua:142"] --> APIAsk["M.ask()<br/>lua/avante/api.lua:142-197"]
    APIAsk --> OpenSidebar["Open Sidebar Container<br/>lua/avante/init.lua"]
    OpenSidebar --> LLMExec["LLM Execution / Agent Loop<br/>lua/avante/llm.lua:186"]
    LLMExec --> CurlRequest["Curl / Provider Stream<br/>lua/avante/utils/curl.lua"]
```
*Sources: [lua/avante/api.lua:142-197](), [lua/avante/llm.lua:186-187]()*

---

## 4. Child Architecture Modules

Detailed architecture documentation for the core subsystems is maintained in the following child sections:

- **2.1 LLM Engine and Streaming Pipeline**: Covers `avante.llm` streaming, `agent_loop`, `curl` wrappers, prompt generation, memory compaction, dual boost, and cancellation handling. For details, see [LLM Engine and Streaming Pipeline](#2.1).
- **2.2 Prompt Templates and Context Assembly**: Explains `avanterules` Jinja templates, rendering via the `avante-templates` crate, context/diagnostics/memory partials, repo maps, and @-mentions. For details, see [Prompt Templates and Context Assembly](#2.2).
- **2.3 Chat History and Persistence**: Details the history module (`message`, `render`, `helpers`, `acp_replay`), `path.lua` storage layout, and history selectors. For details, see [Chat History and Persistence](#2.3).
- **2.4 Type System and Shared Contracts**: Documents `types.lua` LuaCATS definitions, including provider functors, message schemas, tools, and stream options. For details, see [Type System and Shared Contracts](#2.4).

---

# Page: LLM Engine and Streaming Pipeline

# LLM Engine and Streaming Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.busted](.busted)
- [lua/avante/llm.lua](lua/avante/llm.lua)
- [lua/avante/utils/tokens.lua](lua/avante/utils/tokens.lua)
- [scripts/run-luatest.sh](scripts/run-luatest.sh)
- [tests/llm_spec.lua](tests/llm_spec.lua)
- [tests/providers/claude_spec.lua](tests/providers/claude_spec.lua)
- [tests/providers/watsonx_code_assistant_spec.lua](tests/providers/watsonx_code_assistant_spec.lua)
- [tests/utils/file_spec.lua](tests/utils/file_spec.lua)

</details>



The purpose of this page is to document the technical implementation of `avante.nvim`'s LLM engine and streaming pipeline, centered around `lua/avante/llm.lua`. This subsystem manages transport via asynchronous HTTP requests (`avante.utils.curl`), coordinates autonomous tool execution through agent loops (`M.agent_loop`), constructs prompt payloads (`M.generate_prompts`), compresses conversation history (`M.summarize_memory`), and handles user interruption and request cancellation.

---

## 1. Core Architecture and Module Overview

The LLM engine acts as the central orchestrator between the user interface, provider abstractions (`avante.providers`), and tool dispatchers (`avante.llm_tools`). 

```mermaid
graph TD
    UI["Sidebar / Inline UI"] -->|User Prompt| LLM["lua/avante/llm.lua"]
    LLM -->|M.generate_prompts| Prompts["Prompt Assembly"]
    LLM -->|M.curl| Curl["lua/avante/utils/curl.lua"]
    LLM -->|M.agent_loop| Agent["Agentic Dispatch Loop"]
    Agent -->|Process Tool Use| Tools["lua/avante/llm_tools/init.lua"]
    LLM -->|M.summarize_memory| Memory["History Compaction"]
```
*Diagram 1: High-level mapping from natural language request processing to underlying Lua code entities.*

Sources: `[lua/avante/llm.lua:1-187]()`, `[tests/llm_spec.lua:1-208]()`

---

## 2. Streaming Pipeline and Transport (`M.curl`)

Communication with backend LLM providers is handled asynchronously through `avante.utils.curl`, wrapped by `M.curl` in `lua/avante/llm.lua` and specialized provider modules. 

The streaming pipeline processes incoming server-sent events (SSE) chunk-by-chunk:
1. **Request Initialization**: `M.curl` builds provider-specific headers, request bodies, and arguments via `provider:parse_curl_args()`.
2. **Chunk Reception**: The `handler_opts.on_chunk` callback receives raw or parsed text fragments from the underlying curl job.
3. **Think Content Filtering**: For models supporting reasoning or internal monologues, utility functions like `Utils.trim_think_content()` filter or format intermediate output [lua/avante/llm.lua:89-89]().
4. **Completion Handling**: `handler_opts.on_stop` processes terminal states (`complete`, `tool_use`, or `error`), triggering UI updates or subsequent tool dispatch loops.

Sources: `[lua/avante/llm.lua:71-101](), [lua/avante/llm.lua:121-171]()`

---

## 3. Agent Loop and Tool Execution (`M.agent_loop`)

When executing autonomous workflows or handling complex user instructions, `M.agent_loop` manages the multi-turn conversation cycle between the LLM and local execution tools.

```mermaid
graph TD
    Start["M.agent_loop"] --> Request["Dispatch LLM Request via M.curl"]
    Request --> Stream["Receive Stream Chunks & Messages"]
    Stream --> Check{"Stop Reason?"}
    Check -->|tool_use| Process["History.get_pending_tools & LLMTools.process_tool_use"]
    Process --> Append["Append Tool Results to History"]
    Append --> Request
    Check -->|complete| Complete["Invoke on_complete Callback"]
    Check -->|error| Error["Handle Error & Abort"]
```
*Diagram 2: Control flow for autonomous multi-turn tool execution within `M.agent_loop`.*

### Key Behaviors
- **Message Accumulation**: `handler_opts.on_messages_add` normalizes incoming messages, assigns UUIDs via `Utils.uuid()`, and deduplicates history entries [lua/avante/llm.lua:131-148]().
- **Pending Tool Resolution**: Upon encountering a `tool_use` stop reason, the loop inspects pending tools via `History.get_pending_tools()`, executing authorized tools and passing results back into the context [lua/avante/llm.lua:154-165]().

Sources: `[lua/avante/llm.lua:106-187]()`

---

## 4. Prompt Generation and System Instructions (`M.generate_prompts`)

Before dispatching payloads to providers, `M.generate_prompts` compiles project rules, instruction files (such as `avante.md`), repository context, and active tool definitions.

- **Instruction File Loading**: Reads local workspace instructions and injects them safely without duplicating existing prompt nodes [tests/llm_spec.lua:105-171]().
- **Tool Serialization**: Formats active `AvanteLLMTool` lists into provider-compliant tool schemas, stripping empty definitions to prevent malformed API requests [tests/llm_spec.lua:120-156]().

Sources: `[tests/llm_spec.lua:5-208]()`

---

## 5. Memory Compaction (`M.summarize_memory`)

To prevent context window exhaustion during long coding sessions, `M.summarize_memory` condenses historical chat messages into a structured summary object (`avante.ChatMemory`) [lua/avante/llm.lua:33-102]().

1. **Extraction**: Identifies the latest active timestamp and message UUID from non-dummy history items [lua/avante/llm.lua:40-49]().
2. **Text Serialization**: Maps historical messages into plain text via `HistoryRender.message_to_text()` [lua/avante/llm.lua:54-58]().
3. **Summarization Prompt**: Dispatches a compaction prompt to the designated memory summary provider (`Providers.get_memory_summary_provider()`) [lua/avante/llm.lua:70-70]().
4. **State Persistence**: Returns a structured table containing the trimmed summary content, last summarized timestamp, and last message UUID [lua/avante/llm.lua:90-94]().

Sources: `[lua/avante/llm.lua:33-102]()`

---

## 6. Cancellation Handling (`M.CANCEL_PATTERN`)

Active LLM streams and agent loops can be aborted immediately by the user. 
- **Escape Pattern**: `M.CANCEL_PATTERN` is set to `"AvanteLLMEscape"`, mapped to user-defined keymaps or Neovim autocommands [lua/avante/llm.lua:24-24]().
- **Job Termination**: When triggered, active curl processes and asynchronous Vim timers are terminated, safely invoking stop handlers with cancellation error states.

Sources: `[lua/avante/llm.lua:24-28]()`

---

# Page: Prompt Templates and Context Assembly

# Prompt Templates and Context Assembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lua/avante/path.lua](lua/avante/path.lua)
- [lua/avante/repo_map.lua](lua/avante/repo_map.lua)
- [lua/avante/templates/_context.avanterules](lua/avante/templates/_context.avanterules)
- [lua/avante/templates/_memory.avanterules](lua/avante/templates/_memory.avanterules)
- [lua/avante/templates/_tools-guidelines.avanterules](lua/avante/templates/_tools-guidelines.avanterules)
- [lua/avante/templates/agentic.avanterules](lua/avante/templates/agentic.avanterules)
- [lua/avante/templates/base.avanterules](lua/avante/templates/base.avanterules)
- [lua/avante/tokenizers.lua](lua/avante/tokenizers.lua)
- [lua/avante/utils/prompts.lua](lua/avante/utils/prompts.lua)
- [tests/llm_tools_spec.lua](tests/llm_tools_spec.lua)

</details>



## Purpose and Scope

This page details the implementation of prompt generation, template rendering, and context assembly in `avante.nvim`. It covers how `avanterules` Jinja-based templates are loaded and rendered via the `avante-templates` Rust crate, how context partials (selected files, code, memory, diagnostics) are injected, and how codebase structure is summarized using the `avante-repo-map` module and Tree-sitter.

---

## 1. The `avanterules` Template Engine and Rendering Pipeline

Avante utilizes Jinja-compatible template files with the `.avanterules` extension to construct system prompts, task guidelines, and agent instructions [lua/avante/utils/prompts.lua:39-47](). These templates are parsed and rendered via the native `avante-templates` Rust library integrated through Lua FFI.

The base prompt structure is established in `base.avanterules`, which defines core behavioral rules, environment configurations, and extension blocks [lua/avante/templates/base.avanterules:1-21](). Agent-specific flows extend the base template using `agentic.avanterules`, which injects file editing instructions (`write_to_file` versus `str_replace`), objective definitions, and workflow constraints [lua/avante/templates/agentic.avanterules:1-121]().

```mermaid
graph TD
    A["UserRequest"] --> B["PromptAssemblySystem"]
    B --> C["lua/avante/utils/prompts.lua"]
    C --> D["avante_templates (Rust Crate)"]
    D --> E["lua/avante/templates/base.avanterules"]
    D --> F["lua/avante/templates/agentic.avanterules"]
    E --> G["RenderedSystemPrompt"]
    F --> G

    subgraph "NaturalLanguageSpace"
      A
      G
    end

    subgraph "CodeEntitySpace"
      B
      C
      D
      E
      F
    end
```
*Sources: [lua/avante/utils/prompts.lua:39-47](), [lua/avante/templates/base.avanterules:1-21](), [lua/avante/templates/agentic.avanterules:1-121]()*

---

## 2. Context Partials and Variable Injection

To construct contextual prompts, Avante injects partial templates into the main prompt stream. These partials reside in `lua/avante/templates/` and handle specific categories of prompt metadata:

*   **Selected Context (`_context.avanterules`)**: Injects user-selected files, selected code blocks, and recently viewed files wrapped in XML tags (`<selected_files>`, `<selected_code>`, `<recently_viewed_files>`) [lua/avante/templates/_context.avanterules:1-23]().
*   **Memory (`_memory.avanterules`)**: Injects persistent session or project memory blocks enclosed in `<memory>` tags [lua/avante/templates/_memory.avanterules:1-5]().
*   **Tool Guidelines (`_tools-guidelines.avanterules`)**: Provides instructions on tool usage, search priorities, and ReAct format constraints [lua/avante/templates/_tools-guidelines.avanterules:1-53]().

```mermaid
graph TD
    A["ContextData"] --> B["_context.avanterules"]
    C["MemoryState"] --> D["_memory.avanterules"]
    E["ToolDefinitions"] --> F["_tools-guidelines.avanterules"]
    B --> G["PromptAssembler"]
    D --> G
    F --> G
    G --> H["FinalPromptPayload"]

    subgraph "NaturalLanguageSpace"
      A
      C
      E
      H
    end

    subgraph "CodeEntitySpace"
      B
      D
      F
      G
    end
```
*Sources: [lua/avante/templates/_context.avanterules:1-23](), [lua/avante/templates/_memory.avanterules:1-5](), [lua/avante/templates/_tools-guidelines.avanterules:1-53]()*

---

## 3. Codebase Summarization via Repo Map

Avante builds a structural summary of the codebase (the "repo map") using Tree-sitter definitions extracted via the native `avante_repo_map` Rust library [lua/avante/repo_map.lua:1-34](). 

The `RepoMap` module scans project directories, maps file extensions to language identifiers via `RepoMap.get_ts_lang()`, and invokes `repo_map_lib.stringify_definitions()` to parse symbol signatures [lua/avante/repo_map.lua:38-68](). Changes are tracked asynchronously via filesystem events (`vim.uv.new_fs_event`) and buffer events (`BufReadPost`, `BufNewFile`) to update the cached map [lua/avante/repo_map.lua:130-181]().

```mermaid
graph TD
    A["FileChanges"] --> B["vim.uv.new_fs_event"]
    B --> C["lua/avante/repo_map.lua"]
    C --> D["avante_repo_map:stringify_definitions"]
    D --> E["TreeSitterSymbols"]
    E --> F["RepoMapCache"]

    subgraph "NaturalLanguageSpace"
      A
      E
    end

    subgraph "CodeEntitySpace"
      B
      C
      D
      F
    end
```
*Sources: [lua/avante/repo_map.lua:1-181]()*, [lua/avante/tokenizers.lua:49-71]().

---

# Page: Chat History and Persistence

# Chat History and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lua/avante/history/helpers.lua](lua/avante/history/helpers.lua)
- [lua/avante/history/init.lua](lua/avante/history/init.lua)
- [lua/avante/history/message.lua](lua/avante/history/message.lua)
- [lua/avante/history/render.lua](lua/avante/history/render.lua)
- [lua/avante/history_selector.lua](lua/avante/history_selector.lua)
- [lua/avante/path.lua](lua/avante/path.lua)
- [lua/avante/ui/selector/init.lua](lua/avante/ui/selector/init.lua)
- [lua/avante/ui/selector/providers/native.lua](lua/avante/ui/selector/providers/native.lua)
- [lua/avante/ui/selector/providers/telescope.lua](lua/avante/ui/selector/providers/telescope.lua)
- [lua/avante/utils/prompts.lua](lua/avante/utils/prompts.lua)

</details>



## Purpose and Scope
This page documents the chat history and persistence module of `avante.nvim`. It covers how past conversations, messages, tool invocations, and file edits are represented, normalized, rendered, and stored on disk. It also details the storage layout handled by `lua/avante/path.lua` [lua/avante/path.lua:1-188]() and the interactive history selection interface provided by `lua/avante/history_selector.lua` [lua/avante/history_selector.lua:1-78]().

---

## 1. History Module Architecture
The history subsystem is structured around modular components located in `lua/avante/history/`:
- **`init.lua`**: Main coordination entry point, listing history items [lua/avante/history/init.lua:12-36](), collecting tool data, and handling tool conversion [lua/avante/history/init.lua:54-100]().
- **`message.lua`**: Defines the `avante.HistoryMessage` class for constructing standard and synthetic messages (`new_synthetic`, `new_assistant_synthetic`, `new_user_synthetic`) [lua/avante/history/message.lua:3-63]().
- **`helpers.lua`**: Pure helper utilities to extract text data, tool uses, tool results, and check message types (`is_thinking_message`, `is_tool_result_message`, etc.) [lua/avante/history/helpers.lua:1-104]().
- **`render.lua`**: Converts message elements, thinking blocks, and diff patches into `avante.ui.Line` structures suitable for sidebar rendering and previews [lua/avante/history/render.lua:1-193]().

### Natural Language Space to Code Entity Space

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["User Chat Session"] --> B["Saved Conversation File"]
        B --> C["Interactive History Selector UI"]
    end

    subgraph "CodeEntitySpace"
        D["lua/avante/path.lua::History"] -->|Disk Read/Write| E["lua/avante/history/init.lua"]
        E -->|Message Normalization| F["lua/avante/history/message.lua::Message"]
        E -->|Tool Info Extraction| G["lua/avante/history/helpers.lua"]
        C -->|Presents List & Preview| H["lua/avante/history_selector.lua::M.open"]
        H -->|Uses Selector Engine| I["lua/avante/ui/selector/init.lua::Selector"]
    end

    B -.->|Decoded by| D
    E -.->|Rendered via| J["lua/avante/history/render.lua"]
```
*Sources: [lua/avante/path.lua:30-188](), [lua/avante/history/init.lua:1-100](), [lua/avante/history/message.lua:1-63](), [lua/avante/history/helpers.lua:1-104](), [lua/avante/history_selector.lua:1-76](), [lua/avante/ui/selector/init.lua:1-68]() *

---

## 2. Storage Layout (`path.lua`)
Conversations are persisted as JSON files within a structured storage layout managed by `lua/avante/path.lua`. 

### Directory Structure & Data Flow
```mermaid
graph TD
    subgraph "Filesystem Storage Layout"
        Root["Config.history.storage_path"] --> ProjectDir["projects/<project_dirname>/"]
        ProjectDir --> Metadata["metadata.json\n(contains project_root & latest_filename)"]
        ProjectDir --> HistoryFolder["history/"]
        HistoryFolder --> File1["0.json"]
        HistoryFolder --> File2["1.json"]
        HistoryFolder --> FileN["N.json"]
    end

    subgraph "Code Entities"
        P1["lua/avante/path.lua::generate_project_dirname_in_storage"] -->|Sanitizes Root Path| ProjectDir
        P2["lua/avante/path.lua::History.get_history_dir"] -->|Ensures Dirs & Metadata| HistoryFolder
        P3["lua/avante/path.lua::History.save"] -->|Encodes ChatHistory| FileN
    end
```
*Sources: [lua/avante/path.lua:17-51](), [lua/avante/path.lua:183-188]()*

### Key Functions in `path.lua`
- `generate_project_dirname_in_storage(bufnr)`: Computes the project root via `Utils.root.get()`, replaces path separators `/` with double underscores `__`, and sanitizes non-alphanumeric characters into single underscores [lua/avante/path.lua:17-26]().
- `History.get_history_dir(bufnr)`: Returns the plenary `Path` object pointing to the project's history folder, auto-creating it along with a `metadata.json` file if absent [lua/avante/path.lua:36-51]().
- `History.list(bufnr)`: Scans all `.json` files in the history directory (excluding `metadata.json`), decodes them, and sorts them with the active or most recent conversation first [lua/avante/path.lua:53-80]().
- `History.load(bufnr, filename)`: Loads a specific conversation file or defaults to the latest history file [lua/avante/path.lua:177-181]().
- `History.save(bufnr, history)`: Encodes a `ChatHistory` Lua table into JSON and writes it to disk [lua/avante/path.lua:183-188]().

---

## 3. Message Representation and Helpers
`lua/avante/history/message.lua` defines the core wrapper for chat entries (`avante.HistoryMessage`), keeping track of metadata such as `uuid`, `turn_id`, `state`, `timestamp`, and visibility flags [lua/avante/history/message.lua:3-38]().

`lua/avante/history/helpers.lua` offers inspection utilities to query message payloads safely:
- `M.get_text_data(message)`: Retrieves plain text content from string or table message formats [lua/avante/history/helpers.lua:8-21]().
- `M.get_tool_use_data(message)` / `M.get_tool_result_data(message)`: Extracts tool invocation and execution outcome structures [lua/avante/history/helpers.lua:23-51]().
- `M.is_thinking_message(message)`: Determines whether a message container holds reasoning or thinking traces [lua/avante/history/helpers.lua:91-94]().

---

## 4. History Selector UI
The history selector component (`lua/avante/history_selector.lua`) leverages the generic UI selector subsystem (`lua/avante/ui/selector/init.lua`) to present past chat sessions for resumption, previewing, or deletion [lua/avante/history_selector.lua:1-76]().

### Selection and Preview Workflow
```mermaid
graph TD
    A[":AvanteHistory or API Call"] -->|Calls| B["lua/avante/history_selector.lua::M.open"]
    B -->|Lists JSONs| C["lua/avante/path.lua::History.list"]
    C -->|Maps Items| D["lua/avante/ui/selector/init.lua::Selector:new"]
    D -->|Renders via Provider| E["lua/avante/ui/selector/providers/native.lua"]
    
    E -->|Triggers Preview| F["lua/avante/history_selector.lua::get_preview_content"]
    F -->|Renders Markdown| G["lua/avante/sidebar.lua::render_history_content"]
    
    E -->|Triggers Deletion| H["lua/avante/path.lua::History.delete"]
```
*Sources: [lua/avante/history_selector.lua:25-76](), [lua/avante/ui/selector/init.lua:57-66](), [lua/avante/ui/selector/providers/native.lua:1-58]()*

---

## Sources
- [lua/avante/path.lua]()
- [lua/avante/utils/prompts.lua]()
- [lua/avante/history/render.lua]()
- [lua/avante/history/init.lua]()
- [lua/avante/history_selector.lua]()
- [lua/avante/ui/selector/providers/native.lua]()
- [lua/avante/history/message.lua]()
- [lua/avante/history/helpers.lua]()
- [lua/avante/ui/selector/init.lua]()
- [lua/avante/ui/selector/providers/telescope.lua]()

---

# Page: Type System and Shared Contracts

# Type System and Shared Contracts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lua/avante/providers/bedrock.lua](lua/avante/providers/bedrock.lua)
- [lua/avante/types.lua](lua/avante/types.lua)

</details>



The purpose and scope of this page are to document the type system, LuaCATS annotations, and shared runtime contracts defined across `avante.nvim`. Specifically, it covers the core schema definitions in `lua/avante/types.lua` and provider functor contracts like those in `lua/avante/providers/bedrock.lua`, detailing how messages, tool usage, history states, and streaming options are modeled to ensure type safety and consistent cross-module communication.

---

## 1. Core Message Structures and Content Items

The foundation of LLM interaction within `avante.nvim` relies on robustly typed message schemas. The core message type is `AvanteLLMMessage`, which dictates the role (`"user"` or `"assistant"`), content payload, and phase (`"commentary"` or `"final_answer"`) [lua/avante/types.lua:86-90]().

Message content can be a plain string or an array of `AvanteLLMMessageContentItem` variants [lua/avante/types.lua:82-84](). These content items support multiple modalities and agentic states:
- **Text & Images**: Standard text blocks (with optional cache control headers) and base64-encoded image sources [lua/avante/types.lua:82]().
- **Tool Use & Results**: Structured tool invocations (`tool_use`) containing tool names, unique IDs, and arbitrary inputs, alongside corresponding `tool_result` items tracking errors or user declinations [lua/avante/types.lua:82]().
- **Thinking Blocks**: Reasoning blocks (`thinking`) equipped with cryptographic signatures or redacted payload states (`redacted_thinking`) [lua/avante/types.lua:82]().

```mermaid
graph TD
    sub5["AvanteLLMMessage"] --> role["role: 'user' | 'assistant'"]
    sub5 --> phase["phase?: 'commentary' | 'final_answer'"]
    sub5 --> content["content: AvanteLLMMessageContent"]
    
    content --> item1["TextItem: type='text'"]
    content --> item2["ImageItem: type='image'"]
    content --> item3["ToolUseItem: type='tool_use'"]
    content --> item4["ToolResultItem: type='tool_result'"]
    content --> item5["ThinkingItem: type='thinking'"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Mapping natural language message abstractions to `AvanteLLMMessage` and `AvanteLLMMessageContentItem` code entities.*

Sources: [lua/avante/types.lua:82-90]()

---

## 2. History, State, and Tool Contracts

Persistent chat sessions and operational tracking are defined through strict schema contracts. An entry in the conversation ledger is defined as `avante.HistoryMessage`, binding an `AvanteLLMMessage` with metadata such as timestamps, message states, unique UUIDs, provider/model identifiers, selected file paths, and tool usage logs [lua/avante/types.lua:97-123]().

Additionally, agentic execution relies on specialized data contracts:
- **Todos (`avante.TODO`)**: Tracks task queues during autonomous runs via an `id`, `content`, priority level (`"low"`, `"medium"`, `"high"`), and execution status (`"todo"`, `"doing"`, `"done"`, `"cancelled"`) [lua/avante/types.lua:91-96]().
- **Tool Results (`AvanteLLMToolResult`)**: Encapsulates the output of a executed tool via `tool_name`, `tool_use_id`, `content`, `is_error`, and `is_user_declined` flags [lua/avante/types.lua:124-130]().

```mermaid
graph TD
    History["avante.HistoryMessage"] --> Msg["message: AvanteLLMMessage"]
    History --> State["state: avante.HistoryMessageState"]
    History --> Meta["metadata: provider, model, mode, selected_code"]
    History --> ToolLogs["tool_use_logs: string[] / lines"]
    
    Todo["avante.TODO"] --> TodoFields["id, content, status, priority"]
    Result["AvanteLLMToolResult"] --> ResultFields["tool_name, tool_use_id, content, is_error"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: History and execution state contracts represented by `avante.HistoryMessage`, `avante.TODO`, and `AvanteLLMToolResult`.*

Sources: [lua/avante/types.lua:91-130]()

---

## 3. Provider Functors and Configuration Contracts

Providers implement a functor pattern (combining module functions with metatable indexing) to expose standardized interfaces for parsing configurations, generating curl arguments, and transforming tools. For example, `AvanteBedrockProviderFunctor` delegates dynamic model routing via `load_model_handler()` [lua/avante/providers/bedrock.lua:34-50]().

Key methods required across provider contracts include:
- `M:parse_curl_args(prompt_opts)`: Converts `AvantePromptOptions` into curl command specifications [lua/avante/providers/bedrock.lua:183-187]().
- `M:parse_messages(prompt_opts)`: Normalizes unified messages into provider-specific payloads.
- `M:parse_response(...)`: Handles chunked streams or complete responses from backend APIs [lua/avante/providers/bedrock.lua:124-127]().

```mermaid
graph TD
    BedrockFunctor["AvanteBedrockProviderFunctor"] --> Setup["M.setup()"]
    BedrockFunctor --> IsEnv["M.is_env_set()"]
    BedrockFunctor --> ParseCurl["M.parse_curl_args(prompt_opts)"]
    BedrockFunctor --> ParseStream["M.parse_stream_data(ctx, data, opts)"]
    
    BedrockFunctor --> LoadModel["M.load_model_handler()"]
    LoadModel --> ModelMod["avante.providers.bedrock.*"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 3: Provider functor contract execution flow centered on `AvanteBedrockProviderFunctor`.*

Sources: [lua/avante/providers/bedrock.lua:34-187]()

---

## 4. Stream Options and Handler Options

To manage asynchronous streaming loops, progress notifications, and token telemetry, `avante.nvim` uses `AvanteHandlerOptions` and `AvantePromptOptions` [lua/avante/types.lua:74-80, 131-136]().

- **`AvanteHandlerOptions`**: Defines callbacks triggered during execution lifecycle events:
  - `on_start`: Invoked when generation commences [lua/avante/types.lua:75]().
  - `on_chunk`: Receives incremental text fragments during streaming [lua/avante/types.lua:76]().
  - `on_stop`: Called upon completion, error, or cancellation [lua/avante/types.lua:77]().
  - `update_tokens_usage`: Tracks prompt and completion token consumption [lua/avante/types.lua:80]().
- **`AvantePromptOptions`**: Bundles the highest priority `system_prompt`, `messages`, `image_paths`, available `tools`, and `pending_compaction_history_messages` into a single payload passed to providers [lua/avante/types.lua:131-136]().

Sources: [lua/avante/types.lua:74-80, 131-136]()

---

# Page: Providers

# Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lua/avante/providers/bedrock.lua](lua/avante/providers/bedrock.lua)
- [lua/avante/providers/init.lua](lua/avante/providers/init.lua)
- [lua/avante/types.lua](lua/avante/types.lua)

</details>



This page provides a high-level overview of the provider abstraction layer in `avante.nvim`, which standardizes communication across diverse LLM backends, cloud APIs, local runtimes, and protocol clients. Avante abstracts model-specific payload generation, streaming responses, and credential management behind uniform interfaces [lua/avante/types.lua:74-117](), [lua/avante/providers/init.lua:27-39]().

```mermaid
---
title: "Provider Resolution Architecture"
---
graph TD
    User["User Selection"] --> Init["lua/avante/providers/init.lua"]
    Init --> MetaTable["__index Metatable Hook"]
    MetaTable --> LoadMod["pcall require avante.providers.k"]
    LoadMod --> Config["Utils.deep_extend_with_metatable"]
```
Sources: [lua/avante/providers/init.lua:165-190]()

---

## Provider Abstraction and Resolution

The core runtime interacts with providers through dynamic metatable resolution in `lua/avante/providers/init.lua`. When a provider is accessed, the metatable dynamically loads its configuration, inherits base settings if specified via `__inherited_from`, and wraps environment variable resolution [lua/avante/providers/init.lua:165-207](). Environment variables and API keys are automatically prompted or parsed using scoped prefixes [lua/avante/providers/init.lua:50-156]().

```mermaid
---
title: "Bedrock Provider Dispatch Flow"
---
graph TD
    Request["API Request"] --> Bedrock["lua/avante/providers/bedrock.lua"]
    Bedrock --> LoadHandler["M.load_model_handler()"]
    LoadHandler --> DetectType["detect_model_type()"]
    DetectType --> ModelMod["avante.providers.bedrock.*"]
```
Sources: [lua/avante/providers/bedrock.lua:87-95]()

---

## Child Pages & Detailed Topics

- **[Provider Framework](#3.1)** — Covers `providers/init.lua` resolution mechanics, environment variable handlers, API key prompts, model listing, and dynamic model/provider selectors.
- **[OpenAI and Claude Providers](#3.2)** — Details `parse_curl_args` and `parse_response` implementations, Response API formats, prompt caching configurations, and Claude OAuth/PKCE flows.
- **[Cloud and Local Providers](#3.3)** — Explores implementations and unique quirks for Copilot, Gemini, Vertex, Azure, Cohere, Ollama, Bedrock (`lua/avante/providers/bedrock.lua`), and WatsonX [lua/avante/providers/init.lua:27-39]().
- **[Agent Client Protocol (ACP)](#3.4)** — Examines the `acp_client` JSON-RPC library, session lifecycle management, error recovery, ACP selectors, and execution replay.

Sources: [lua/avante/providers/init.lua:27-39](), [lua/avante/providers/bedrock.lua:1-187]()

---

# Page: Provider Framework

# Provider Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lua/avante/acp_config_selector.lua](lua/avante/acp_config_selector.lua)
- [lua/avante/model_selector.lua](lua/avante/model_selector.lua)
- [lua/avante/providers/init.lua](lua/avante/providers/init.lua)
- [lua/avante/utils/environment.lua](lua/avante/utils/environment.lua)
- [tests/providers/init_spec.lua](tests/providers/init_spec.lua)

</details>



## Purpose and Scope
The Provider Framework defines the abstraction layer for interacting with various Large Language Model (LLM) backends within `avante.nvim`. It manages dynamic module resolution, environment variable and API key acquisition (including support for command-based key retrieval), model listing with caching, and user-facing model/provider selection interfaces. 

---

## 1. Provider Resolution and Metatable Loading
The provider system relies on a lazy-loading metatable defined in `lua/avante/providers/init.lua`. When a provider is accessed via `Providers[k]`, the `__index` metamethod checks the configuration, handles provider inheritance (`__inherited_from`), loads the corresponding module (e.g., `avante.providers.openai`), and ensures necessary fallback functions like `parse_api_key` and `is_env_set` are injected.

```mermaid
graph TD
  A["User Accesses Provider"] --> B["lua/avante/providers/init.lua: M.__index"]
  B --> C{"Config.providers[k] exists?"}
  C -- No --> D["Error: Failed to find provider"]
  C -- Yes --> E{"Has __inherited_from?"}
  E -- Yes --> F["Load base module & merge config"]
  E -- No --> G["Load avante.providers.k"]
  F --> H["Inject parse_api_key & is_env_set"]
  G --> H
  H --> I["Return Provider Config Table"]
```
*Sources: [lua/avante/providers/init.lua:165-207]()*

---

## 2. Environment Variable and API Key Management
API keys and authentication tokens are managed by the `EnvironmentHandler` (`E`) table in `lua/avante/providers/init.lua` alongside `lua/avante/utils/environment.lua`. 

### Key Resolution Flow
1. **Scoped Keys**: Checks for prefixed variables like `AVANTE_<KEY_NAME>`.
2. **Global Keys**: Falls back to the raw environment variable name.
3. **Command Execution**: If the key configuration uses the `cmd:` prefix (or a table), Avante executes a shell command to retrieve the token dynamically.
4. **Interactive Prompt**: If the key is missing and not configured via command, `E.setup()` mounts an input UI to prompt the user.

```mermaid
graph TD
  A["E.parse_envvar(Opts)"] --> B{"Scoped key AVANTE_... exists?"}
  B -- Yes --> C["Return scoped value & set vim.g.avante_login"]
  B -- No --> D{"Global key_name exists?"}
  D -- Yes --> E["Return global value"]
  D -- No --> F{"cmd: prefix or table?"}
  F -- Yes --> G["Utils.environment.parse()"]
  G --> H["Execute shell command & cache result"]
  F -- No --> I["Return nil & trigger setup UI if needed"]
```
*Sources: [lua/avante/providers/init.lua:41-77](), [lua/avante/utils/environment.lua:14-58]()*

---

## 3. Model Listing and Caching
Model enumeration is coordinated via `lua/avante/model_selector.lua`. Providers can define `list_models` as either a static list or a dynamic function. Results are cached per endpoint using `list_models_cached_result` to prevent redundant network calls during session lifecycles.

| Property / Field | Type | Description |
| :--- | :--- | :--- |
| `list_models` | `table \| function` | Static array of models or a function returning available models. |
| `model` | `string` | Fallback single model identifier. |
| `model_names` | `table` | Additional static model identifiers to include. |
| `hide_in_model_selector` | `boolean` | Flag to omit a provider from the global model picker. |

*Sources: [lua/avante/model_selector.lua:20-82]()*

---

## 4. Model and Provider Selectors
User-facing selection components allow switching models and provider parameters dynamically without restarting Neovim.

### Model Selector (`avante.model_selector`)
* `M.open(all, timeout)`: Gathers models from active providers where environment variables are satisfied.
* Updates configuration via `Config.override()` and invokes `Config.save_last_model()` to persist user preferences.
* Triggers sidebar header re-rendering when model changes.

### ACP Config Selector (`avante.acp_config_selector`)
* Manages Agent Client Protocol (ACP) configurations (such as model and mode categories).
* Communicates asynchronously with the active `acp_client` session to execute `set_mode`, `set_model`, or `set_config_option`.

```mermaid
graph TD
  A["User Invokes Model Selector"] --> B["lua/avante/model_selector.lua: M.open()"]
  B --> C["Iterate Config.providers"]
  C --> D["create_model_entries()"]
  D --> E["Present Selector UI (avante.ui.selector)"]
  E --> F["User Selects Model"]
  F --> G["on_select callback"]
  G --> H["Config.override() & Config.save_last_model()"]
  H --> I["Refresh Sidebar & Redraw Header"]
```
*Sources: [lua/avante/model_selector.lua:87-183](), [lua/avante/acp_config_selector.lua:9-141]()*

---

# Page: OpenAI and Claude Providers

# OpenAI and Claude Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lua/avante/auth/pkce.lua](lua/avante/auth/pkce.lua)
- [lua/avante/providers/claude.lua](lua/avante/providers/claude.lua)
- [lua/avante/providers/openai.lua](lua/avante/providers/openai.lua)
- [tests/data/claude_token_error_response.json](tests/data/claude_token_error_response.json)
- [tests/data/claude_token_response.json](tests/data/claude_token_response.json)

</details>



## Purpose and Scope

This page details the implementation of the OpenAI and Claude (Anthropic) providers in `avante.nvim`. It covers the core provider structures, parameter sanitization, tool schema transformation, the OpenAI Response API handling, prompt caching, and the Claude OAuth/PKCE authentication lifecycle.

---

## 1. OpenAI Provider Architecture and Parameter Handling

The OpenAI provider (`lua/avante/providers/openai.lua`) defines an `AvanteProviderFunctor` table (`M`) responsible for request formatting, model discovery, and parameter validation [lua/avante/providers/openai.lua:1-11]().

### Tool Transformation and Model Listing

- **`M:transform_tool(tool)`**: Converts internal `AvanteLLMTool` definitions into OpenAI-compatible tool function declarations [lua/avante/providers/openai.lua:22-43](). It computes input schema properties and required fields via `Utils.llm_tool_param_fields_to_json_schema`, ensuring `additionalProperties = false` is enforced [lua/avante/providers/openai.lua:25-32]().
- **`M:list_models(timeout)`**: Queries the `/models` endpoint of OpenAI or OpenAI-compatible backends (such as OpenRouter or Mistral) [lua/avante/providers/openai.lua:53-121](). It caches responses in `self._model_list_cache` and maps raw model data into standardized table structures containing `id`, `name`, `display_name`, and `version` [lua/avante/providers/openai.lua:63,104-120]().

### Reasoning Models and Parameter Sanitization

The function `M.set_allowed_params(provider_conf, request_body)` ensures that requests comply with model-specific constraints, particularly for OpenAI's reasoning models (e.g., `o1`, `o3`, or GPT-5 variants) [lua/avante/providers/openai.lua:139-193]().

- **Reasoning Detection**: `M.is_reasoning_model(model)` matches models starting with `o\d+` or `gpt-[56]` (excluding chat-suffixed variations) [lua/avante/providers/openai.lua:139-145]().
- **Parameter Pruning**: When reasoning is enabled, sampling controls (`temperature`, `top_p`, `top_logprobs`, `logprobs`) are stripped from the request body [lua/avante/providers/openai.lua:157-160](). Conversely, reasoning fields (`reasoning_effort`, `reasoning`) are removed when targeting non-reasoning models [lua/avante/providers/openai.lua:161-165]().
- **Response API Integration**: If `use_response_api` is enabled, `reasoning_effort` is restructured into a nested `reasoning` object, and unsupported parameters like `frequency_penalty`, `presence_penalty`, `logit_bias`, `logprobs`, and `n` are pruned [lua/avante/providers/openai.lua:171-192]().

```mermaid
graph TD
    A["Incoming Request Body"] --> B["lua/avante/providers/openai.lua: M.set_allowed_params()"]
    B --> C["lua/avante/providers/openai.lua: M.is_reasoning_model()"]
    C -->|Reasoning Enabled| D["Strip temperature, top_p, logprobs"]
    C -->|Reasoning Disabled| E["Strip reasoning_effort, reasoning"]
    B --> F{"use_response_api true?"}
    F -->|Yes| G["Map reasoning_effort to reasoning object and strip n, logit_bias, penalties"]
    F -->|No| H["Retain standard parameters"]
```

Sources: `lua/avante/providers/openai.lua:1-193`

---

## 2. Claude Provider Authentication and OAuth/PKCE

The Claude provider (`lua/avante/providers/claude.lua`) supports two authentication modes via `auth_type`: standard API keys (`"api"`) and OAuth via Claude CLI emulation (`"max"`) [lua/avante/providers/claude.lua:4,34-35]().

### OAuth and PKCE Flow

When `auth_type = "max"`, `avante.nvim` manages an OAuth PKCE authentication flow [lua/avante/providers/claude.lua:174](). 
- **`lua/avante/auth/pkce.lua`**: Generates cryptographic verifiers and challenges [lua/avante/auth/pkce.lua:1-102]().
  - **`M.generate_verifier()`**: Generates 32 random bytes (256 bits) using Neovim's `vim.uv.random` (falling back to `/dev/urandom` on Unix or PowerShell `RandomNumberGenerator` on Windows) and encodes them using URL-safe base64 [lua/avante/auth/pkce.lua:46-95]().
  - **`M.generate_challenge(verifier)`**: Applies SHA-256 hashing to the verifier and base64url-encodes the resulting digest [lua/avante/auth/pkce.lua:97-100]().

### Token Lifecycle, Storage, and Concurrency Control

- **Token Persistence**: Tokens are stored locally at `stdpath("data") .. "/avante/claude-auth.json"` [lua/avante/providers/claude.lua:45]().
- **Lockfile Management**: To prevent race conditions across multiple Neovim instances, `try_acquire_claude_timer_lock()` uses a lockfile (`claude-timer.lock`) paired with PID liveness checks (`vim.uv.kill(pid, 0)`) [lua/avante/providers/claude.lua:46,82-116]().
- **File Watcher**: `M.setup_claude_file_watcher()` monitors `claude-auth.json` via `vim.uv.new_fs_event()`, updating `M.state.claude_token` in memory whenever external processes refresh the token [lua/avante/providers/claude.lua:135-152]().

```mermaid
graph TD
    A["Plugin Startup: lua/avante/providers/claude.lua: M.setup()"] --> B{"auth_type == 'max'?"}
    B -->|Yes| C["lua/avante/auth/pkce.lua: M.generate_verifier()"]
    C --> D["lua/avante/auth/pkce.lua: M.generate_challenge()"]
    D --> E["Load Token File: ~/.local/share/nvim/avante/claude-auth.json"]
    E --> F["Acquire Lock: try_acquire_claude_timer_lock()"]
    F -->|Success| G["Initialize Timer & File Watcher"]
    F -->|Failure| H["Delegate refresh to active owner instance"]
```

Sources: `lua/avante/providers/claude.lua:1-227`, `lua/avante/auth/pkce.lua:1-102`

---

## 3. Advanced Features: Prompt Caching

The Claude provider explicitly declares support for prompt caching via `M.support_prompt_caching = true`, optimizing long-context multi-turn conversations by instructing Anthropic's API to cache static system prompts and repository contexts [lua/avante/providers/claude.lua:58]().

Sources: `lua/avante/providers/claude.lua:58`

---

# Page: Cloud and Local Providers

# Cloud and Local Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lua/avante/providers/azure.lua](lua/avante/providers/azure.lua)
- [lua/avante/providers/bedrock.lua](lua/avante/providers/bedrock.lua)
- [lua/avante/providers/bedrock/claude.lua](lua/avante/providers/bedrock/claude.lua)
- [lua/avante/providers/cohere.lua](lua/avante/providers/cohere.lua)
- [lua/avante/providers/copilot.lua](lua/avante/providers/copilot.lua)
- [lua/avante/providers/gemini.lua](lua/avante/providers/gemini.lua)
- [lua/avante/providers/ollama.lua](lua/avante/providers/ollama.lua)
- [lua/avante/providers/vertex.lua](lua/avante/providers/vertex.lua)
- [lua/avante/providers/vertex_claude.lua](lua/avante/providers/vertex_claude.lua)
- [lua/avante/providers/watsonx_code_assistant.lua](lua/avante/providers/watsonx_code_assistant.lua)
- [lua/avante/types.lua](lua/avante/types.lua)

</details>



## Purpose and Scope

This page covers the technical implementation details, authentication flows, data transformations, payload construction, and unique behavioral quirks of the various cloud and local LLM backends supported by `avante.nvim`. It details how individual provider functors adapt generic `AvantePromptOptions` and `AvanteLLMMessage` structures into vendor-specific API contracts (e.g., GitHub Copilot, Google Gemini and Vertex AI, AWS Bedrock, Azure OpenAI, Cohere, local Ollama instances, and IBM WatsonX Code Assistant).

---

## 1. Provider-Specific Implementations and Data Flow

### GitHub Copilot (`copilot.lua`)
The GitHub Copilot provider bridges local Neovim authentication configuration with GitHub's internal token exchange and chat completion pipelines [lua/avante/providers/copilot.lua:1-27]().
- **Authentication**: Reads OAuth tokens stored by `copilot.lua` or `copilot.vim` from XDG configuration directories (`hosts.json` or `apps.json`) [lua/avante/providers/copilot.lua:101-157](). It then manages a background token refresh timer [lua/avante/providers/copilot.lua:80-94]() with process-safe lockfile management (`copilot-timer.lock`) [lua/avante/providers/copilot.lua:41-78]() to fetch ephemeral GitHub Copilot API tokens via `/copilot_internal/v2/token` [lua/avante/providers/copilot.lua:159-174]().
- **Endpoints**: Automatically resolves standard GitHub endpoints, GitHub Enterprise Cloud (`.ghe.com`), or self-hosted GitHub Enterprise Server (GHES) deployment URLs [lua/avante/providers/copilot.lua:159-174]().

Sources: `[lua/avante/providers/copilot.lua:1-209]()`

### Google Gemini and Vertex AI (`gemini.lua`, `vertex.lua`, `vertex_claude.lua`)
Google's Gemini and Vertex AI adapters translate standard agent messages into Gemini's `contents` and `systemInstruction` format [lua/avante/providers/gemini.lua:36-174]().
- **Message Parsing (`parse_messages`)**: Flattens roles (`user` and `model`), handles inline base64 image parts, converts tool calls into `functionCall` objects, and handles `functionResponse` blocks [lua/avante/providers/gemini.lua:36-144](). When using ReAct prompts, it maps tool uses and results to XML equivalents [lua/avante/providers/gemini.lua:79-141]().
- **Vertex AI Execution**: Executes `gcloud auth application-default print-access-token` via command execution to obtain bearer tokens dynamically [lua/avante/providers/vertex.lua:8-46]() and structures request URLs using `LOCATION` and `PROJECT_ID` parameter substitutions [lua/avante/providers/vertex.lua:48-73](). `vertex_claude.lua` additionally bridges Anthropic Claude models running inside Vertex AI via `:streamRawPredict` [lua/avante/providers/vertex_claude.lua:23-78]().

Sources: `[lua/avante/providers/gemini.lua:1-189](), [lua/avante/providers/vertex.lua:1-75](), [lua/avante/providers/vertex_claude.lua:1-80]()`

### AWS Bedrock (`bedrock.lua`, `bedrock/claude.lua`)
AWS Bedrock manages requests through either AWS signature v4 (`--aws-sigv4` via curl) or standard bearer tokens (`AWS_BEARER_TOKEN_BEDROCK`) [lua/avante/providers/bedrock.lua:1-71]().
- **Model Detection**: Dynamically inspects model identifiers or Inference Profile ARNs to delegate payload generation to appropriate model handlers (e.g., `avante.providers.bedrock.claude`) [lua/avante/providers/bedrock.lua:73-95]().
- **Payload Building**: `build_bedrock_payload` constructs Anthropic-compatible Bedrock payloads with `anthropic_version = "bedrock-2023-05-31"`, mapping system prompts, tools, and message arrays [lua/avante/providers/bedrock/claude.lua:31-56](). It also strips unsupported temperature fields for reasoning models [lua/avante/providers/bedrock/claude.lua:53-54]().
- **Stream Parsing**: Decodes base64-encoded `bytes` payloads returned inside Bedrock event streams [lua/avante/providers/bedrock.lua:149-169]().

Sources: `[lua/avante/providers/bedrock.lua:1-187](), [lua/avante/providers/bedrock/claude.lua:1-58]()`

### Azure OpenAI (`azure.lua`)
Inherits foundational behavior from the OpenAI provider module (`avante.providers.openai`) [lua/avante/providers/azure.lua:13-21]().
- **Endpoint Structure**: Constructs target URLs adhering to Azure's deployment structure: `/openai/deployments/{deployment}/chat/completions?api-version={api_version}` [lua/avante/providers/azure.lua:57-65]().
- **Authentication Header**: Supports both legacy `api-key` headers and Azure Entra ID OAuth bearer tokens (`Authorization: Bearer <key>`) depending on `provider_conf.entra` [lua/avante/providers/azure.lua:33-44]().

Sources: `[lua/avante/providers/azure.lua:1-77]()`

### Cohere (`cohere.lua`)
Integrates Cohere's Command models using `CO_API_KEY` [lua/avante/providers/cohere.lua:40-43]().
- **Stream Processing**: Parses specialized streaming events such as `message-start`, `content-delta`, and `message-end` to extract text deltas and track completion states [lua/avante/providers/cohere.lua:62-77]().
- **Tokenization**: Automatically sets up Cohere-specific tokenizers during provider initialization [lua/avante/providers/cohere.lua:115-119]().

Sources: `[lua/avante/providers/cohere.lua:1-121]()`

### Local Ollama (`ollama.lua`)
Designed for local model execution without requiring API keys [lua/avante/providers/ollama.lua:33]().
- **Environment Check**: Disabled by default; requires users to assign `check_endpoint_alive` to `is_env_set()` [lua/avante/providers/ollama.lua:2-44]().
- **Message Parsing**: Formats developer/system roles depending on whether reasoning models (e.g., `qwq:32b`) are targeted [lua/avante/providers/ollama.lua:47-58]() and structures image payloads using base64 data URIs [lua/avante/providers/ollama.lua:131-146]().

Sources: `[lua/avante/providers/ollama.lua:1-197]()`

### IBM WatsonX Code Assistant (`watsonx_code_assistant.lua`)
Integrates IBM WatsonX Code Assistant using `WCA_API_KEY` [lua/avante/providers/watsonx_code_assistant.lua:14-17]().
- **Streaming & Parsing**: Operates in non-streaming mode (`is_disable_stream` returns `true`) [lua/avante/providers/watsonx_code_assistant.lua:26](). It cleans internal formatting tags (e.g., `<file>`, `<memory>`, `<write_todos>`) from responses before passing them to the UI pipeline [lua/avante/providers/watsonx_code_assistant.lua:51-90]().
- **Method Commands**: Provides command wrappers (`method_command`) for tasks like documentation generation, unit testing, and code explanation [lua/avante/providers/watsonx_code_assistant.lua:133-177]().

Sources: `[lua/avante/providers/watsonx_code_assistant.lua:1-177]()`

---

## 2. Architecture Diagrams

### Diagram: Provider Selection and Payload Routing
The following diagram illustrates how user requests flow from public API commands through the provider resolution registry down to cloud and local provider payload builders.

```mermaid
graph TD
    UserCmd["Avante Ask / API Request"] --> ProviderInit["AvanteProvidersResolve lua/avante/providers/init.lua"]
    ProviderInit --> SelectProvider{"Select Provider"}
    
    SelectProvider -->|copilot| CopilotMod["CopilotProvider lua/avante/providers/copilot.lua"]
    SelectProvider -->|gemini| GeminiMod["GeminiProvider lua/avante/providers/gemini.lua"]
    SelectProvider -->|vertex| VertexMod["VertexProvider lua/avante/providers/vertex.lua"]
    SelectProvider -->|bedrock| BedrockMod["BedrockProvider lua/avante/providers/bedrock.lua"]
    SelectProvider -->|azure| AzureMod["AzureProvider lua/avante/providers/azure.lua"]
    SelectProvider -->|ollama| OllamaMod["OllamaProvider lua/avante/providers/ollama.lua"]
    SelectProvider -->|watsonx| WcaMod["WatsonXProvider lua/avante/providers/watsonx_code_assistant.lua"]

    CopilotMod --> CurlArgs["AvanteCurlOutput ParseCurlArgs"]
    GeminiMod --> CurlArgs
    VertexMod --> CurlArgs
    BedrockMod --> BedrockPayload["BedrockClaudeHandler lua/avante/providers/bedrock/claude.lua"]
    AzureMod --> CurlArgs
    OllamaMod --> CurlArgs
    WcaMod --> CurlArgs

    BedrockPayload --> CurlArgs
    CurlArgs --> HttpClient["AvanteCurlExec lua/avante/utils/curl.lua"]

    subgraph "Code Entity Space"
      ProviderInit
      CopilotMod
      GeminiMod
      VertexMod
      BedrockMod
      BedrockPayload
      AzureMod
      OllamaMod
      WcaMod
      HttpClient
    end
```
Sources: `[lua/avante/providers/copilot.lua:1-209](), [lua/avante/providers/gemini.lua:1-189](), [lua/avante/providers/vertex.lua:1-75](), [lua/avante/providers/bedrock.lua:1-187](), [lua/avante/providers/bedrock/claude.lua:1-58](), [lua/avante/providers/azure.lua:1-77](), [lua/avante/providers/ollama.lua:1-197](), [lua/avante/providers/watsonx_code_assistant.lua:1-177]()`

### Diagram: Authentication and Credential Subsystem
This diagram outlines how different cloud providers acquire, store, and validate authentication keys and bearer tokens.

```mermaid
graph TD
    AuthCheck["Check Provider Environment"] --> IsCopilot{"Provider: Copilot?"}
    
    IsCopilot -->|Yes| ReadXDG["Read hosts.json apps.json lua/avante/providers/copilot.lua"]
    ReadXDG --> FetchGithubToken["Exchange OAuth for GitHub Token lua/avante/providers/copilot.lua"]
    
    IsCopilot -->|No| IsVertex{"Provider: Vertex / Vertex Claude?"}
    IsVertex -->|Yes| ExecGcloud["Execute gcloud auth print-access-token lua/avante/providers/vertex.lua"]
    
    IsVertex -->|No| IsBedrock{"Provider: Bedrock?"}
    IsBedrock -->|Yes| CheckBedrockKey["Check BEDROCK_KEYS or AWS_BEARER_TOKEN_BEDROCK lua/avante/providers/bedrock.lua"]
    CheckBedrockKey --> SigV4Check{"Has Bearer Token?"}
    SigV4Check -->|No| CheckCurlSig["Verify Curl AWS SigV4 Support lua/avante/providers/bedrock.lua"]
    
    IsBedrock -->|No| StandardEnv["Parse Standard API Key ENVVAR lua/avante/providers/init.lua"]

    subgraph "Authentication Entities"
      ReadXDG
      FetchGithubToken
      ExecGcloud
      CheckBedrockKey
      CheckCurlSig
      StandardEnv
    end
```
Sources: `[lua/avante/providers/copilot.lua:101-209](), [lua/avante/providers/vertex.lua:41-46](), [lua/avante/providers/bedrock.lua:37-71]()`

---

## 3. Quirks and Implementation Details

- **AWS Bedrock Signature v4 Requirement**: AWS Bedrock integration via IAM credentials depends on curl supporting AWS signature v4 (`--aws-sigv4`). If curl version 8.10.0 or newer is not present and no bearer token is supplied, `Avante Bedrock` aborts initialization with an error [lua/avante/providers/bedrock.lua:61-68]().
- **Copilot Background Lockfiles**: To prevent multiple Neovim instances from spamming GitHub's token exchange endpoint simultaneously, `copilot.lua` utilizes an atomic timer lock (`copilot-timer.lock`) verified against active process IDs via `vim.uv.kill` [lua/avante/providers/copilot.lua:41-78]().
- **WatsonX Response Sanitization**: IBM WatsonX Code Assistant returns internal XML tags (`<file>`, `<memory>`, `<write_todos>`, `<attempt_completion>`) inside completions which are actively stripped by `parse_response_without_stream` prior to rendering in the UI [lua/avante/providers/watsonx_code_assistant.lua:64-75]().

---

# Page: Agent Client Protocol (ACP)

# Agent Client Protocol (ACP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lua/avante/acp_session_selector.lua](lua/avante/acp_session_selector.lua)
- [lua/avante/history/acp_replay.lua](lua/avante/history/acp_replay.lua)
- [lua/avante/libs/acp_client.lua](lua/avante/libs/acp_client.lua)
- [lua/avante/llm.lua](lua/avante/llm.lua)
- [tests/acp_session_selector_spec.lua](tests/acp_session_selector_spec.lua)
- [tests/libs/acp_client_sessions_spec.lua](tests/libs/acp_client_sessions_spec.lua)
- [tests/libs/acp_client_spec.lua](tests/libs/acp_client_spec.lua)
- [tests/llm_acp_load_spec.lua](tests/llm_acp_load_spec.lua)

</details>



The Agent Client Protocol (ACP) module in `avante.nvim` provides a standardized JSON-RPC communication layer enabling seamless integration with AI agents that follow the Agent Client Protocol specification (such as Gemini CLI, Claude Code, Goose, Codex, and Kimi CLI). Unlike traditional REST/SSE API providers, ACP agents execute locally over a transport (such as stdio) with direct access to file system operations, tool calls, and persistent session management.

Sources: `lua/avante/libs/acp_client.lua:1-36`(), `lua/avante/llm.lua:1-20`()

---

## 1. `acp_client` JSON-RPC Library and Transport

The core protocol client is implemented in `lua/avante/libs/acp_client.lua`. It manages the lifecycle of the external agent process, JSON-RPC request serialization/deserialization, and dispatching incoming requests or notifications from the agent (such as file reads/writes, session updates, and tool calls).

### Key Classes and Capabilities
- `ACPClient`: The main client class handling connection states (`"disconnected"`, `"connected"`, `"ready"`, `"error"`), message sequencing via request IDs, and protocol method dispatch.
- **Capabilities & Handlers**: Configures agent capabilities (`avante.acp.AgentCapabilities`) and client capabilities (`avante.acp.ClientCapabilities`), along with local execution handlers (`handlers` table) for filesystem operations like `on_read_file` and `on_write_file`.

```mermaid
graph TD
    subgraph "Natural Language Space: Client & Transport"
        A["ACP Agent Process"]
        B["JSON-RPC Transport Layer"]
    end
    subgraph "Code Entity Space: acp_client.lua"
        C["ACPClient:new"]
        D["ACPClient:_setup_transport"]
        E["ACPClient:_handle_message"]
        F["ACPClient:_handle_read_text_file"]
    end
    A -->|"stdio/JSON"| B
    B -->|"Raw JSON-RPC Message"| E
    C --> D
    E --> F
    F -->|"success_callback / _send_error"| B
```

Sources: `lua/avante/libs/acp_client.lua:1-194`(), `tests/libs/acp_client_spec.lua:1-151`()

---

## 2. Session Lifecycle, Initialization, and Recovery

ACP sessions maintain conversational and tool context across interactions. The lifecycle involves establishing a session via `session/new`, loading or resuming an existing session via `session/load`, and streaming updates through `session/update`.

### Session Management Functions
- `create_session(cwd, mcp_servers, callback, additional_directories)`: Sends a `session/new` request to initialize a new tracking session with the given working directory and Model Context Protocol (MCP) servers.
- `load_session(session_id, cwd, mcp_servers, callback, opts)`: Sends a `session/load` request to recover an existing session, replaying historical updates via `opts.on_replay`.

```mermaid
graph TD
    subgraph "Natural Language Space: Session Lifecycle"
        S1["Create New Session"]
        S2["Load/Resume Session"]
    end
    subgraph "Code Entity Space: llm.lua & acp_client.lua"
        C1["ACPClient:create_session"]
        C2["ACPClient:load_session"]
        C3["llm._load_acp_session_and_continue"]
    end
    S1 --> C1
    S2 --> C2
    C3 --> C2
```

Sources: `tests/libs/acp_client_sessions_spec.lua:88-197`(), `tests/llm_acp_load_spec.lua:6-128`()

---

## 3. ACP Session Selectors and Management

Session selectors (`lua/avante/acp_session_selector.lua`) provide user interfaces to list, filter, and resume previous ACP sessions associated with the current workspace.

### Key Functions
- `M.parse_timestamp(iso)`: Parses ISO 8601 timestamps (with or without explicit UTC offsets) into epoch seconds.
- `M.format_updated_at(iso)`: Formats ISO timestamps into local `YYYY-MM-DD HH:MM` strings for UI presentation.
- `M.resume(bufnr, session)`: Switches the active sidebar state, links the target session ID (`acp_session_id`) to the current history buffer, and triggers a reconnect/replay sequence.
- `M.open()`: Resolves the current ACP provider configuration and opens a selector menu for session selection.

Sources: `lua/avante/acp_session_selector.lua:1-175`(), `tests/acp_session_selector_spec.lua:1-171`()

---

## 4. Session Replay and Message Mapping (`acp_replay`)

When an ACP session is loaded or resumed, the agent replays past events via `session/update` notifications. The `lua/avante/history/acp_replay.lua` module converts these raw session update events into structured `avante.HistoryMessage` entities.

### Replay Processing Rules
- `M.is_conversation_update(update)`: Filters relevant conversation updates (such as `user_message_chunk`, `agent_message_chunk`, `agent_thought_chunk`, `tool_call`, and `tool_call_update`) from administrative updates like plans or mode changes.
- `M.unwrap_avante_prompt(text)`: Unwraps wrapper tags (`<previous_user_message>`) injected by avante during continuation prompts, recovering the original user submission.
- `M.to_messages(updates)`: Aggregates chunk updates and tool calls into a sequential array of chat history messages.

```mermaid
graph TD
    subgraph "Natural Language Space: Session Replay Pipeline"
        R1["Raw ACP Session Updates"]
        R2["Conversation Filter"]
        R3["Prompt Unwrapping"]
        R4["History Messages Array"]
    end
    subgraph "Code Entity Space: acp_replay.lua"
        E1["acp_replay.to_messages"]
        E2["acp_replay.is_conversation_update"]
        E3["acp_replay.unwrap_avante_prompt"]
    end
    R1 --> E1
    E1 --> E2
    E1 --> E3
    E3 --> R4
```

Sources: `lua/avante/history/acp_replay.lua:1-170`(), `tests/llm_acp_load_spec.lua:30-76`()

---

# Page: LLM Tools (Agentic Editing)

# LLM Tools (Agentic Editing)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lua/avante/llm_tools/attempt_completion.lua](lua/avante/llm_tools/attempt_completion.lua)
- [lua/avante/llm_tools/bash.lua](lua/avante/llm_tools/bash.lua)
- [lua/avante/llm_tools/dispatch_agent.lua](lua/avante/llm_tools/dispatch_agent.lua)
- [lua/avante/llm_tools/init.lua](lua/avante/llm_tools/init.lua)
- [lua/avante/llm_tools/view.lua](lua/avante/llm_tools/view.lua)

</details>



The purpose of this section is to provide a high-level overview of the tool execution framework used by `avante.nvim` to facilitate autonomous file edits, shell execution, code search, and web retrieval in agentic mode. When enabled, the LLM can invoke structured tools defined in Lua to interact directly with the workspace, run tests, navigate files, and modify code.

For detailed technical implementations, see the child pages:
- [Tool Framework and Dispatch](#4.1)
- [File Editing Tools](#4.2)
- [Search, Navigation and Web Tools](#4.3)

---

## 4.1. Tool Framework and Dispatch Architecture

The tool execution system is anchored by a base definition framework and a dynamic dispatcher that routes incoming tool calls from the LLM model to specific Lua functions. Tools are registered centrally in `lua/avante/llm_tools/init.lua`, where built-in primitives and user-defined custom tools are aggregated. Security guardrails, permission checks, and execution logging are enforced prior to invoking any tool handler.

Specialized tools like `dispatch_agent` (`lua/avante/llm_tools/dispatch_agent.lua`) allow the primary model to delegate sub-tasks to a constrained child agent equipped with read-only search capabilities. Similarly, shell execution is governed by `bash` (`lua/avante/llm_tools/bash.lua`), which maintains persistent shell sessions while filtering out restricted or dangerous commands (such as `curl`, `wget`, or interactive scripts).

```mermaid
graph TD
    sub5[""Natural Language Prompt / LLM Request""] -->|"Calls Tool"| sub6[""Tool Dispatcher (lua/avante/llm_tools/init.lua)""]
    sub6 -->|"Routes to"| sub7[""Shell Execution (lua/avante/llm_tools/bash.lua)""]
    sub6 -->|"Routes to"| sub8[""Sub-Agent Dispatch (lua/avante/llm_tools/dispatch_agent.lua)""]
    sub6 -->|"Routes to"| sub9[""Completion Handler (lua/avante/llm_tools/attempt_completion.lua)""]

    sub7 -.->|"Executes via vim.system"| CodeSpace1[""Code Entity: M.func in bash.lua""]
    sub8 -.->|"Spawns read-only loop"| CodeSpace2[""Code Entity: M.on_render in dispatch_agent.lua""]
    sub9 -.->|"Finalizes task status"| CodeSpace3[""Code Entity: M.func in attempt_completion.lua""]
```

For comprehensive details on base tool structures, permission management, and state tracking, see [Tool Framework and Dispatch](#4.1).

**Sources:**
- `lua/avante/llm_tools/init.lua:1-115`
- `lua/avante/llm_tools/dispatch_agent.lua:9-82`
- `lua/avante/llm_tools/bash.lua:9-32`
- `lua/avante/llm_tools/attempt_completion.lua:8-22`

---

## 4.2. File Editing and Modification Tools

File modifications in agentic mode are handled via precise string-replacement and block-editing tools. Rather than rewriting entire files blindly, the engine utilizes granular operations such as `str_replace`, `create`, `insert`, and `undo_edit`. These tools validate file existence, verify path permissions, and perform incremental diff computations to prevent accidental code corruption.

When edits are dispatched through `M.str_replace_editor` (`lua/avante/llm_tools/init.lua`), changes are vetted against project-level ignore rules and buffered for user confirmation or automatic conflict resolution. 

```mermaid
graph TD
    NL_Edit[""LLM Edit Request (Replace/Insert/Create)""] --> Dispatcher[""Editor Dispatcher (lua/avante/llm_tools/init.lua:110-146)""]
    Dispatcher -->|"Command: str_replace"| StrReplace[""String Replace Engine (lua/avante/llm_tools/str_replace.lua)""]
    Dispatcher -->|"Command: create"| Create[""File Creation Utility (lua/avante/llm_tools/create.lua)""]
    Dispatcher -->|"Command: undo_edit"| Undo[""History Reversion (lua/avante/llm_tools/undo_edit.lua)""]
    
    StrReplace -.-> CodeFile[""Code Entity: M.func()""]
    Create -.-> CodeFileCreate[""Code Entity: M.func()""]
```

For deep dives into string replacement algorithms, file creation workflows, and undo buffers, see [File Editing Tools](#4.2).

**Sources:**
- `lua/avante/llm_tools/init.lua:110-146`

---

## 4.3. Search, Navigation and Web Retrieval Tools

To explore the codebase and gather external context, `avante.nvim` exposes high-performance navigation and search primitives. Tools like `view` (`lua/avante/llm_tools/view.lua`) read file contents within specified line ranges with built-in truncation limits, while pattern matching is delegated to specialized workspace finders.

Additionally, web search and content conversion tools (`web_search_tavily`, `html2md`) bridge local repository contexts with external documentation or online resources when needed.

```mermaid
graph TD
    NL_Search[""Code Navigation & Retrieval Request""] --> ViewTool[""File Reader (lua/avante/llm_tools/view.lua)""]
    NL_Search --> SearchTools[""Search & Glob Utilities (grep.lua, glob.lua, ls.lua)""]
    NL_Search --> WebTools[""Web Search & Extraction (web_search.lua)""]

    ViewTool -.-> CodeView[""Code Entity: M.func in view.lua""]
    SearchTools -.-> CodeSearch[""Code Entity: M.func in grep.lua""]
```

For details regarding regex searching, file globbing, directory listing, and HTML-to-Markdown conversion, see [Search, Navigation and Web Tools](#4.3).

**Sources:**
- `lua/avante/llm_tools/view.lua:9-32`
- `lua/avante/llm_tools/dispatch_agent.lua:74-82`

---

# Page: Tool Framework and Dispatch

# Tool Framework and Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lua/avante/llm_tools/attempt_completion.lua](lua/avante/llm_tools/attempt_completion.lua)
- [lua/avante/llm_tools/bash.lua](lua/avante/llm_tools/bash.lua)
- [lua/avante/llm_tools/context.lua](lua/avante/llm_tools/context.lua)
- [lua/avante/llm_tools/create.lua](lua/avante/llm_tools/create.lua)
- [lua/avante/llm_tools/dispatch_agent.lua](lua/avante/llm_tools/dispatch_agent.lua)
- [lua/avante/llm_tools/helpers.lua](lua/avante/llm_tools/helpers.lua)
- [lua/avante/llm_tools/init.lua](lua/avante/llm_tools/init.lua)
- [lua/avante/llm_tools/insert.lua](lua/avante/llm_tools/insert.lua)
- [lua/avante/llm_tools/read_todos.lua](lua/avante/llm_tools/read_todos.lua)
- [lua/avante/llm_tools/think.lua](lua/avante/llm_tools/think.lua)
- [lua/avante/llm_tools/undo_edit.lua](lua/avante/llm_tools/undo_edit.lua)
- [lua/avante/llm_tools/view.lua](lua/avante/llm_tools/view.lua)
- [lua/avante/llm_tools/write_todos.lua](lua/avante/llm_tools/write_todos.lua)

</details>



## Purpose and Scope
This page details the implementation of the LLM tool framework and dispatch system in `avante.nvim`. The tool framework enables agentic editing mode, allowing language models to inspect files, execute shell commands, manage context, track tasks via TODOs, think through complex problems, and delegate sub-tasks using specialized dispatch agents.

---

## 1. Tool Base Architecture and Registration
Tools are modular Lua tables that extend a common base class (`Base`) and define metadata (`name`, `description`, `param`, `returns`) alongside execution routines (`func`) and optional rendering hooks (`on_render`). 

The primary entry point `lua/avante/llm_tools/init.lua` exposes built-in tools such as `read_file_toplevel_symbols`, `str_replace_editor`, `read_global_file`, and `write_global_file`. It also provides extension points for users to define custom tools via `vim.g.avante.custom_tools`.

```lua
-- Example structure of a tool registration in lua/avante/llm_tools/init.lua
function M.read_file_toplevel_symbols(input, opts)
  local on_log = opts.on_log
  local RepoMap = require("avante.repo_map")
  local abs_path = Helpers.get_abs_path(input.path)
  if not Helpers.has_permission_to_access(abs_path) then return "", "No permission to access path: " .. abs_path end
  ...
end
```
*[lua/avante/llm_tools/init.lua:89-108]()

Sources: `lua/avante/llm_tools/init.lua:1-172`

---

## 2. Helpers, Security, and Permission Subsystem
The helper module (`lua/avante/llm_tools/helpers.lua`) governs workspace security, file existence, permission enforcement, and user confirmation loops before tool execution.

### Path Resolution and Ignore Checks
`M.get_abs_path(rel_path)` translates relative paths to absolute paths within the project root `Utils.get_project_root()` [lua/avante/llm_tools/helpers.lua:17-22](). 

`M.is_ignored(abs_path)` checks git status using `git check-ignore` via `vim.system`, falling back to standard `.gitignore` parsing if git is unavailable [lua/avante/llm_tools/helpers.lua:131-143]().

`M.has_permission_to_access(abs_path)` verifies that the target path resides within either the project root or the Neovim standard configuration directory (`vim.fn.stdpath("config")`), respecting `allow_access_to_git_ignored_files` behavior settings [lua/avante/llm_tools/helpers.lua:148-158]().

### Confirmation and Approval Workflow
Tool actions that mutate state (e.g., `create`, `insert`, `write_global_file`) invoke `M.confirm(message, callback, confirm_opts, session_ctx, tool_name)` [lua/avante/llm_tools/helpers.lua:55-112](). This function checks:
1. `session_ctx.always_yes` flag for session-wide auto-approval.
2. `Config.behaviour.auto_approve_tool_permissions` global setting (boolean or array of tool names) [lua/avante/llm_tools/helpers.lua:62-75]().
3. Inline button UI or floating window confirmation (`avante.ui.confirm`) [lua/avante/llm_tools/helpers.lua:77-111]().

```mermaid
graph TD
    A["LLM Tool Request"] --> B["Helpers.has_permission_to_access(abs_path)"]
    B -->|Denied| C["Return Permission Error"]
    B -->|Allowed| D["Helpers.confirm(...)"]
    D --> E{"Auto-Approved?"}
    E -->|Yes| F["Execute Tool func()"]
    E -->|No| G["Prompt User UI Confirm"]
    G -->|Accepted| F
    G -->|Declined| H["Abort & Return Error"]

    subG["lua/avante/llm_tools/helpers.lua"]
    subF["lua/avante/llm_tools/init.lua"]
```
Sources: `lua/avante/llm_tools/helpers.lua:1-213`

---

## 3. Dispatch Agent (`dispatch_agent.lua`)
The `dispatch_agent` tool (`lua/avante/llm_tools/dispatch_agent.lua`) launches an isolated sub-agent equipped with a restricted subset of read-only and search tools: `ls`, `grep`, `glob`, `view`, and `attempt_completion` [lua/avante/llm_tools/dispatch_agent.lua:74-82]().

Key design characteristics:
- **Stateless Execution**: Each agent invocation is stateless and does not retain multi-turn dialogue outside its final return report [lua/avante/llm_tools/dispatch_agent.lua:38]().
- **Restricted Access**: Sub-agents cannot modify files or execute arbitrary shell commands (`bash`, `write`, `str_replace` are omitted) [lua/avante/llm_tools/dispatch_agent.lua:40]().
- **Activity Rendering**: `M.on_render` inspects sub-messages and tool uses to summarize recursive tool calls (`ls`, `grep`, `glob`, `view`) inside the sidebar UI [lua/avante/llm_tools/dispatch_agent.lua:88-135]().

Sources: `lua/avante/llm_tools/dispatch_agent.lua:1-278`

---

## 4. Execution and Utility Tools

### Bash Tool (`bash.lua`)
The `bash` tool (`lua/avante/llm_tools/bash.lua`) grants shell execution capabilities inside a persistent shell session.
- **Banned Commands**: To mitigate security risks and prompt injection attacks, commands such as `curl`, `wget`, `nc`, `telnet`, `lynx`, and browser binaries are strictly blocked by `banned_commands` [lua/avante/llm_tools/bash.lua:13-31]().
- **Git Commit Workflow**: Guides the model through strict sequencing for creating git commits (checking status, diff, log, analyzing changes within `<commit_analysis>` tags, and using HEREDOC syntax) [lua/avante/llm_tools/bash.lua:80-128]().

### Think Tool (`think.lua`)
The `think` tool (`lua/avante/llm_tools/think.lua`) enables the model to log internal reasoning steps before executing complex multi-step tasks. It supports streaming output and renders thoughts inside the UI prefixed with an icon (`🤔 Thinking` / `Thoughts`) [lua/avante/llm_tools/think.lua:9-82]().

### Context and Task Management (`context.lua`, `read_todos.lua`, `write_todos.lua`)
- **Context Tools**: `lua/avante/llm_tools/context.lua` provides `add_file_to_context` and `remove_file_from_context` functions that directly interface with the sidebar's file selector state [lua/avante/llm_tools/context.lua:1-39]().
- **TODO Tools**: `read_todos.lua` and `write_todos.lua` allow agents to inspect and update task tracking lists stored in `sidebar.chat_history.todos` [lua/avante/llm_tools/read_todos.lua:1-40]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL1["User requests file edit or search"]
        NL2["Model decides to delegate search"]
        NL3["Model executes shell command"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        NL1 --> T1["read_global_file() / str_replace_editor()"]
        NL2 --> T2["dispatch_agent.lua"]
        NL3 --> T3["bash.lua"]
        
        T1 --> H["helpers.lua"]
        T2 --> H
        T3 --> H
        
        H --> P["has_permission_to_access()"]
        H --> C["confirm()"]
    end
```
Sources: 
- `lua/avante/llm_tools/bash.lua:1-268`
- `lua/avante/llm_tools/think.lua:1-82`
- `lua/avante/llm_tools/context.lua:1-39`
- `lua/avante/llm_tools/read_todos.lua:1-40`

---

# Page: File Editing Tools

# File Editing Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lua/avante/llm_tools/edit_file.lua](lua/avante/llm_tools/edit_file.lua)
- [lua/avante/llm_tools/replace_in_file.lua](lua/avante/llm_tools/replace_in_file.lua)
- [lua/avante/llm_tools/str_replace.lua](lua/avante/llm_tools/str_replace.lua)
- [lua/avante/llm_tools/write_to_file.lua](lua/avante/llm_tools/write_to_file.lua)
- [lua/avante/utils/curl.lua](lua/avante/utils/curl.lua)
- [lua/avante/utils/diff2search_replace.lua](lua/avante/utils/diff2search_replace.lua)
- [tests/providers/bedrock_spec.lua](tests/providers/bedrock_spec.lua)

</details>



## Purpose and Scope

The `avante.nvim` file editing tools subsystem provides the core mechanisms by which autonomous LLM agents modify codebase files. Depending on the configured mode and capabilities (such as standard agentic editing versus Fast Apply), avante dispatches specific tools like `replace_in_file`, `str_replace`, `write_to_file`, or `edit_file`. This page details the implementation, payload structures, streaming controls, diff parsers, and external provider integrations underlying these editing operations.

Sources: 
- `lua/avante/llm_tools/replace_in_file.lua`
- `lua/avante/llm_tools/str_replace.lua`
- `lua/avante/llm_tools/edit_file.lua`
- `lua/avante/llm_tools/write_to_file.lua`

---

## 1. Tool Framework and Editing Mode Selection

Avante toggles available file editing tools based on user configuration. When `config.mode == "agentic"` is enabled, the system chooses between standard Search/Replace mechanisms and the Fast Apply engine (`enable_fastapply`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["UserPromptOrAgentGoal"] --> B["SelectEditingStrategy"]
    end
    subgraph "CodeEntitySpace"
    B --> C["replace_in_file.enabled()"]
    B --> D["edit_file.enabled()"]
    C --> E["lua/avante/llm_tools/str_replace.lua"]
    C --> F["lua/avante/llm_tools/write_to_file.lua"]
    D --> G["lua/avante/llm_tools/edit_file.lua"]
    end
```

Sources:
- `lua/avante/llm_tools/str_replace.lua:11-13`
- `lua/avante/llm_tools/edit_file.lua:11-13`

---

## 2. `replace_in_file` Implementation

`replace_in_file` is the primary workhorse tool for executing targeted modifications within existing files via SEARCH/REPLACE blocks.

### Key Parameters and Mechanics
- **`path`**: Target file path within the project scope.
- **`the_diff`**: Named distinctively instead of `diff` to prevent LLM streaming from generating parameters in alphabetical order (which would otherwise place `diff` before `path`, breaking streaming view rendering).

The core execution flow handles line-by-line block parsing, timestamp validation, and incremental updates during streaming:

```lua
-- lua/avante/llm_tools/replace_in_file.lua
function M.func(input, opts)
  -- Validates paths, permissions, and streaming diff intervals
  local diff = Utils.fix_diff(input.the_diff)
  -- Parses SEARCH, =======, and REPLACE lines into rough_diff_blocks
end
```

- **Streaming Throttling**: Limits updates to prevent excessive processing when diff chunks arrive rapidly [lua/avante/llm_tools/replace_in_file.lua:121-135]().
- **Diff Fixer**: Employs `Utils.fix_diff()` to normalize malformed SEARCH/REPLACE headers before parsing block structures [lua/avante/llm_tools/replace_in_file.lua:137]().

Sources:
- `lua/avante/llm_tools/replace_in_file.lua:23-167`

---

## 3. Precise String Editing: `str_replace` and `write_to_file`

### `str_replace`
`str_replace` provides a simpler API for replacing an exact string (`old_str`) with a new string (`new_str`) [lua/avante/llm_tools/str_replace.lua:25-33](). It internally converts the request into a SEARCH/REPLACE block format and delegates execution to `replace_in_file`:

```lua
local diff = "------- SEARCH\n" .. input.old_str .. "\n=======\n" .. input.new_str
if not opts.streaming then diff = diff .. "\n+++++++ REPLACE" end
local new_input = { path = input.path, the_diff = diff }
return replace_in_file.func(new_input, opts)
```

Sources:
- `lua/avante/llm_tools/str_replace.lua:58-76`

### `write_to_file`
`write_to_file` overwrites an entire file or creates it if it does not exist [lua/avante/llm_tools/write_to_file.lua:11](). It reads the existing file contents from disk or buffer, calculates the full-file string replacement via `str_replace`, and applies it:

```lua
local old_lines = Utils.read_file_from_buf_or_disk(abs_path)
local old_content = table.concat(old_lines or {}, "\n")
local str_replace = require("avante.llm_tools.str_replace")
return str_replace.func({ path = input.path, old_str = old_content, new_str = input.the_content }, opts)
```

Sources:
- `lua/avante/llm_tools/write_to_file.lua:63-84`

---

## 4. Fast Apply Engine: `edit_file`

When `enable_fastapply` is active, avante dispatches `edit_file`. This tool leverages a specialized model (typically via the `morph` provider) to interpret sketch-based edits using `// ... existing code ...` placeholder comments.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["ProposeSketchEdit"] --> B["ConstructPromptPayload"]
    end
    subgraph "CodeEntitySpace"
    B --> C["lua/avante/llm_tools/edit_file.lua"]
    C --> D["Providers['morph']"]
    D --> E["lua/avante/utils/curl.lua"]
    E --> F["ExecuteChatCompletions"]
    end
```

Sources:
- `lua/avante/llm_tools/edit_file.lua:63-127`
- `lua/avante/utils/curl.lua:115-116`

### Payload Construction & Request Lifecycle
1. **Context Reading**: Reads the target file content from the buffer or disk [lua/avante/llm_tools/edit_file.lua:72-80]().
2. **Prompt Assembly**: Wraps instructions, original code, and update blocks into XML tags (`<instructions>`, `<code>`, `<update>`) [lua/avante/llm_tools/edit_file.lua:91-102]().
3. **Secure HTTP Transmission**: Writes request bodies and authorization headers to private temporary files (`mode 0600`) before invoking `curl` asynchronously, avoiding credential exposure in process lists [lua/avante/llm_tools/edit_file.lua:105-136]() & [lua/avante/utils/curl.lua:18-38]().

Sources:
- `lua/avante/llm_tools/edit_file.lua:55-147`

---

## 5. Diff Fixing and Utilities

To support robust parsing of uneven LLM-generated diff output, avante includes specialized parsing helpers that convert standard unified diff hunks (`@@ ... @@`) into the internal `------- SEARCH` format.

- **`diff2search_replace`**: Scans diff texts for unified diff hunk markers, extracts deletion (`-`) and addition (`+`) lines, and reformats them into structured blocks [lua/avante/utils/diff2search_replace.lua:11-54]().

Sources:
- `lua/avante/utils/diff2search_replace.lua:1-57`

---

# Page: Search, Navigation and Web Tools

# Search, Navigation and Web Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/rust.yaml](.github/workflows/rust.yaml)
- [README_zh.md](README_zh.md)
- [crates/avante-html2md/Cargo.toml](crates/avante-html2md/Cargo.toml)
- [lua/avante/html2md.lua](lua/avante/html2md.lua)
- [lua/avante/llm_tools/base.lua](lua/avante/llm_tools/base.lua)
- [lua/avante/llm_tools/delete_tool_use_messages.lua](lua/avante/llm_tools/delete_tool_use_messages.lua)
- [lua/avante/llm_tools/get_diagnostics.lua](lua/avante/llm_tools/get_diagnostics.lua)
- [lua/avante/llm_tools/glob.lua](lua/avante/llm_tools/glob.lua)
- [lua/avante/llm_tools/grep.lua](lua/avante/llm_tools/grep.lua)
- [lua/avante/llm_tools/ls.lua](lua/avante/llm_tools/ls.lua)
- [lua/avante/llm_tools/web_search.lua](lua/avante/llm_tools/web_search.lua)
- [lua/avante/utils/lsp.lua](lua/avante/utils/lsp.lua)
- [tests/llm_tools/web_search_spec.lua](tests/llm_tools/web_search_spec.lua)

</details>



## Purpose and Scope
This section covers the technical implementation of search, navigation, diagnostics, and web intelligence tools exposed to the LLM agent within `avante.nvim`. These tools allow the autonomous agent to query project file structures, perform text and pattern matching across codebases, inspect active Language Server Protocol (LSP) diagnostics, search external web engines, and convert retrieved HTML pages into clean Markdown.

Sources: 
- `lua/avante/llm_tools/grep.lua:1-158`
- `lua/avante/llm_tools/glob.lua:1-75`
- `lua/avante/llm_tools/ls.lua:1-68`
- `lua/avante/llm_tools/get_diagnostics.lua:1-56`
- `lua/avante/llm_tools/web_search.lua:1-207`
- `lua/avante/html2md.lua:1-34`

---

## 1. Directory and Pattern Discovery (`ls` and `glob`)

The navigation subsystem provides file and directory scanning capabilities constrained by project boundaries and access permissions.

- **`ls` Tool (`lua/avante/llm_tools/ls.lua`)**: Accepts a relative `path` and an optional `max_depth`. It resolves the absolute path using `Helpers.get_abs_path`, validates access rights via `Helpers.has_permission_to_access`, and uses `Utils.scan_directory` to gather file and directory entries, returning a JSON-encoded array of uniform paths.
- **`glob` Tool (`lua/avante/llm_tools/glob.lua`)**: Evaluates glob patterns (e.g., `**/*.js`) via `vim.fn.glob`. It enforces a 10KB size limit on accumulated matches to prevent context window explosion, returning a JSON payload containing the matched files and an `is_truncated` flag.

```mermaid
graph TD
    sub5["NaturalLanguageSpace: List directory or match glob pattern"]
    sub5 -->|ls tool call| nodeLs["ls.func (lua/avante/llm_tools/ls.lua:49-67)"]
    sub5 -->|glob tool call| nodeGlob["glob.func (lua/avante/llm_tools/glob.lua:48-73)"]
    
    nodeLs --> nodeScan["Utils.scan_directory (lua/avante/llm_tools/ls.lua:55-59)"]
    nodeGlob --> nodeVimGlob["vim.fn.glob (lua/avante/llm_tools/glob.lua:55)"]
    
    nodeScan --> nodeResult["JSON Encoded Path List"]
    nodeVimGlob --> nodeResult
```
*Diagram 1: Navigation Tools Mapping from Natural Language Requests to Code Entities*

Sources: 
- `lua/avante/llm_tools/ls.lua:1-68`
- `lua/avante/llm_tools/glob.lua:1-75`

---

## 2. Text Search and Diagnostics (`grep` and `get_diagnostics`)

Text search and diagnostic retrieval expose deep introspection into project content and current editor compiler states.

- **`grep` Tool (`lua/avante/llm_tools/grep.lua`)**: Detects available search binaries on the host system in order of preference: `rg` (ripgrep), `ag` (the_silver_searcher), `ack`, or standard `grep`. It constructs command arguments taking into account `case_sensitive`, `include_pattern`, and `exclude_pattern`, executes via `vim.system`, and outputs matching file paths.
- **`get_diagnostics` Tool (`lua/avante/llm_tools/get_diagnostics.lua`)**: Queries file diagnostics via `Utils.lsp.get_diagnostics_from_filepath`, extracting error, warning, info, and hint severities with line number ranges (`[lua/avante/utils/lsp.lua:152-186]()`).

```mermaid
graph TD
    sub6["NaturalLanguageSpace: Search text or fetch diagnostics"]
    sub6 -->|grep tool call| nodeGrep["grep.func (lua/avante/llm_tools/grep.lua:72-156)"]
    sub6 -->|diagnostics tool call| nodeDiag["get_diagnostics.func (lua/avante/llm_tools/get_diagnostics.lua:43-54)"]
    
    nodeGrep --> nodeBinCheck["Binary Detection (rg, ag, ack, grep)"]
    nodeBinCheck --> nodeSysExec["vim.system (lua/avante/llm_tools/grep.lua:152)"]
    
    nodeDiag --> nodeLspGet["Utils.lsp.get_diagnostics_from_filepath (lua/avante/utils/lsp.lua:182-186)"]
    
    nodeSysExec --> nodeOutput1["JSON File List"]
    nodeLspGet --> nodeOutput2["JSON Diagnostic Array"]
```
*Diagram 2: Search and Diagnostics Execution Flow*

Sources: 
- `lua/avante/llm_tools/grep.lua:1-158`
- `lua/avante/llm_tools/get_diagnostics.lua:1-56`
- `lua/avante/utils/lsp.lua:152-186`

---

## 3. Web Search and HTML-to-Markdown Extraction (`web_search` and `html2md`)

External research capabilities are provided through multiple web search engine integrations and a Rust-backed HTML-to-Markdown converter.

### Web Search Providers (`lua/avante/llm_tools/web_search.lua`)
The module supports multiple backend services configured via environment variables:
- **Tavily**: `TAVILY_API_KEY`
- **SerpApi**: `SERPAPI_API_KEY`
- **SearchAPI**: `SEARCHAPI_API_KEY`
- **Google**: `GOOGLE_SEARCH_API_KEY` and `GOOGLE_SEARCH_ENGINE_ID`
- **Kagi**: `KAGI_API_KEY`
- **Brave Search**: `BRAVE_API_KEY`
- **Firecrawl**: `FIRECRAWL_API_KEY`
- **Serply**: `SERPLY_API_KEY`
- **SearXNG**: `SEARXNG_API_URL`

Requests are dispatched asynchronously using `vim.net.request` wrapped with `vim.schedule_wrap` to handle network callbacks safely on the main Neovim event loop.

Sources: 
- `lua/avante/llm_tools/web_search.lua:1-207`
- `tests/llm_tools/web_search_spec.lua:1-40`

### HTML-to-Markdown Integration (`lua/avante/html2md.lua`)
Web pages and raw HTML strings are converted into Markdown using the compiled Rust dynamic library `avante_html2md` (`crates/avante-html2md/Cargo.toml`), which interfaces with the `htmd` and `html2md` Rust crates via `mlua`.

- `M._init_html2md_lib()`: Safely loads `avante_html2md` via `pcall(require, "avante_html2md")`.
- `M.fetch_md(url)`: Invokes the native `fetch_md` binding to retrieve and convert remote web content into Markdown format.

Sources: 
- `lua/avante/html2md.lua:1-34`
- `crates/avante-html2md/Cargo.toml:1-28`

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lua/avante/sidebar.lua](lua/avante/sidebar.lua)

</details>



This section covers the user interface architecture of `avante.nvim`, providing an overview of the sidebar layout, interactive UI components, inline editing and ghost text suggestions, diff conflict resolution flows, and file/completion selectors. 

As a PARENT page, this document outlines the high-level design and relationships between UI sub-systems. For deep technical implementation details, refer to the child pages:
- [Sidebar](#5.1) — Container layout, rendering pipeline, keymaps, code block application, todos, state spinner.
- [UI Components and Selector/Input Providers](#5.2) — `ui/line`, confirm, button groups, `prompt_input`, selector & input provider adapters (native, snacks, telescope, fzf, mini.pick), ftplugins.
- [Inline Editing, Suggestions and Diff Conflicts](#5.3) — `selection.lua`, `suggestion.lua`, `diff.lua` conflict resolution, highlights.
- [File Selector and Completion Sources](#5.4) — `FileSelector` context management, `cmp_avante` commands/mentions/shortcuts, slash commands, clipboard/image paste.

---

## Sidebar

The `Sidebar` serves as the primary interactive control center for `avante.nvim`. Implemented as a vertical arrangement of distinct `nui.nvim` split windows, it manages multiple specialized buffers (`AvanteInput`, `AvanteResult`, `AvanteSelectedCode`, etc.) [lua/avante/sidebar.lua:1-114](). 

The sidebar lifecycle is managed by the `Sidebar` class, which handles window splits, buffer state synchronizations, keymap bindings, token counts, and animations like the state spinner during LLM generation. Users can apply code changes directly from the sidebar, navigate between history prompts, and manage selected context files [lua/avante/sidebar.lua:116-150]().

```mermaid
graph TD
    UserReq["User Input Request"] --> SidebarClass["avante.Sidebar"]
    SidebarClass --> ResultSplit["NuiSplit: AvanteResult"]
    SidebarClass --> SelectedCodeSplit["NuiSplit: AvanteSelectedCode"]
    SidebarClass --> SelectedFilesSplit["NuiSplit: AvanteSelectedFiles"]
    SidebarClass --> TodosSplit["NuiSplit: AvanteTodos"]
    SidebarClass --> InputSplit["NuiSplit: AvanteInput"]

    sub-sidebar["Sidebar Layout Architecture"]
    style SidebarClass fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [lua/avante/sidebar.lua:1-150]()*

For details, see [Sidebar](#5.1).

---

## UI Components and Selector/Input Providers

`avante.nvim` features a modular UI component library (`avante.ui`) that builds custom line renderers (`ui/line`), confirmation dialogs, button groups, and prompt input boxes [lua/avante/sidebar.lua:88](). 

To maintain flexibility across different Neovim environments, the plugin implements a selector and input provider abstraction layer. This layer dynamically delegates file selections and user prompts to native Neovim UI or popular third-party pickers such as `telescope.nvim`, `snacks.nvim`, `fzf-lua`, and `mini.pick`.

```mermaid
graph LR
    API["Avante API / UI Request"] --> SelectorLayer["avante.file_selector"]
    SelectorLayer --> Native["Native UI Adapter"]
    SelectorLayer --> Snacks["Snacks Picker Adapter"]
    SelectorLayer --> Telescope["Telescope Adapter"]
    SelectorLayer --> Fzf["Fzf-lua Adapter"]
    SelectorLayer --> Mini["Mini.pick Adapter"]
```
*Sources: [lua/avante/file_selector.lua:1-50]()*

For details, see [UI Components and Selector/Input Providers](#5.2).

---

## Inline Editing, Suggestions and Diff Conflicts

Inline workflows empower users to modify code directly in their buffers without jumping to the sidebar. The suggestion engine (`suggestion.lua`) renders ghost-text predictions and inline diffs, while `selection.lua` captures visual selections to seed prompts [lua/avante/sidebar.lua:30-45]().

When AI changes are applied to files, `diff.lua` manages conflict resolution blocks. Users can navigate conflicts with standard keymaps (`]x`, `[x`) and resolve them using actions like choosing ours (`co`), theirs (`ct`), or both (`cb`) [lua/avante/sidebar.lua:52-62]().

```mermaid
graph TD
    Selection["avante.selection"] --> PromptGen["Prompt Context"]
    PromptGen --> LLMStream["LLM Stream Engine"]
    LLMStream --> Suggestion["avante.suggestion (Ghost Text)"]
    LLMStream --> DiffResolve["avante.diff (Conflict Resolution)"]
    DiffResolve --> Buffer["Neovim Buffer Edit"]
```
*Sources: [lua/avante/sidebar.lua:30-62]()*

For details, see [Inline Editing, Suggestions and Diff Conflicts](#5.3).

---

## File Selector and Completion Sources

Context gathering is crucial for agentic code generation. The `FileSelector` manages context files, clipboard images, and active buffers [lua/avante/sidebar.lua:85](). 

Completion sources (`cmp_avante`) integrate with Neovim completion frameworks to provide context-aware triggers, such as `@` mentions for files/symbols, `/` slash commands, and custom shortcuts directly inside the prompt input box.

```mermaid
graph TD
    InputBuffer["AvanteInput Buffer"] --> CmpAvante["cmp_avante Completion Source"]
    CmpAvante --> Mentions["@ Mention Resolver"]
    CmpAvante --> SlashCmd["/ Slash Commands"]
    CmpAvante --> Shortcuts["Custom Shortcuts"]
    FileSelector["avante.file_selector"] --> ContextFiles["Selected Context Files"]
```
*Sources: [lua/avante/file_selector.lua:1-60]()*

For details, see [File Selector and Completion Sources](#5.4).

---

# Page: Sidebar

# Sidebar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contrib/avante](contrib/avante)
- [lua/avante/sidebar.lua](lua/avante/sidebar.lua)
- [tests/sidebar_initial_question_spec.lua](tests/sidebar_initial_question_spec.lua)
- [tests/sidebar_keymaps_spec.lua](tests/sidebar_keymaps_spec.lua)
- [tests/sidebar_logo_spec.lua](tests/sidebar_logo_spec.lua)

</details>



## Purpose and Scope

The sidebar acts as the primary user interface orchestration layer for `avante.nvim`. Implemented in `lua/avante/sidebar.lua`, it manages a vertical stack of specialized Neovim split windows (containers) backed by `nui.split`. It coordinates the chat history, file context selection, streaming LLM outputs, code block applications, tool executions, and interactive state spinners.

Sources: `[lua/avante/sidebar.lua:1-150]()`, `[tests/sidebar_keymaps_spec.lua:1-27]()`

---

## Container Layout and Architecture

The sidebar is structured as a vertical column of sub-windows managed under a tab-local or global state. The layout follows a deterministic ordering defined by `SIDEBAR_CONTAINERS`, spanning from the top of the sidebar view down to the interactive prompt input.

```mermaid
graph TD
    UserSpace["User Interface Layout"] --> CodeEntitySpace["Code Entity Mapping"]
    
    subgraph NaturalLanguageSpace
    A["Result Display Window"]
    B["Selected Code Context"]
    C["Selected Files Context"]
    D["Todos / Agent Progress"]
    E["Prompt Input Window"]
    end

    subgraph CodeEntitySpace
    S["Sidebar (lua/avante/sidebar.lua)"]
    SC["SIDEBAR_CONTAINERS table"]
    NS["NuiSplit (nui.split)"]
    end

    A -->|"Top Container"| SC
    B -->|"Code Context"| SC
    C -->|"File Selector Context"| SC
    D -->|"Agent Todos"| SC
    E -->|"Bottom Prompt Input"| SC
    
    SC -->|"Initialized via"| NS
    NS -->|"Managed by"| S
```

The `SIDEBAR_CONTAINERS` array dictates the precise vertical stacking sequence:

```lua
local SIDEBAR_CONTAINERS = {
  "result",
  "selected_code",
  "selected_files",
  "todos",
  "input",
}
```

Each container is encapsulated inside the `Sidebar` class fields, maintaining references to its respective buffer number, window ID, and `NuiSplit` instance. The sidebar structure also tracks state variables such as `code`, `file_selector`, `chat_history`, `current_state`, and `acp_client`.

Sources: `[lua/avante/sidebar.lua:106-149]()`

---

## Rendering Pipeline and State Management

The rendering pipeline orchestrates updates to the result buffer, manages highlighting namespaces, and drives asynchronous UI elements like status spinners during LLM generation. 

```mermaid
graph TD
    subgraph NaturalLanguageSpace
    NL_Sub["Prompt Submission"]
    NL_Stream["LLM Token Stream"]
    NL_Spinner["State Spinner Animation"]
    end

    subgraph CodeEntitySpace
    CE_Submit["Sidebar:handle_submit()"]
    CE_Llm["Llm:stream() / agent_loop()"]
    CE_Update["Sidebar:update_content()"]
    CE_Timer["state_timer / extmarks"]
    end

    NL_Sub --> CE_Submit
    CE_Submit --> CE_Llm
    CE_Llm --> CE_Update
    CE_Update -->|"Renders Buffers"| CE_Timer
    CE_Spinner --> CE_Timer
```

Key rendering namespaces control extmarks, highlights, and interactive bindings within the sidebar buffers:
* `CODEBLOCK_KEYBINDING_NAMESPACE` (`AVANTE_CODEBLOCK_KEYBINDING`): Manages code block application keymaps.
* `TOOL_MESSAGE_KEYBINDING_NAMESPACE` (`AVANTE_TOOL_MESSAGE_KEYBINDING`): Binds actions to tool execution outputs.
* `USER_REQUEST_BLOCK_KEYBINDING_NAMESPACE` (`AVANTE_USER_REQUEST_BLOCK_KEYBINDING`): Handles user prompt editing and re-tries.
* `STATE_NAMESPACE` (`AVANTE_STATE`): Manages the animated state spinner and thinking indicators.

The sidebar supports initial question bootstrapping (such as launching via CLI wrappers like `contrib/avante`) which pre-populate prompts and manage deferred Zen mode layouts.

Sources: `[lua/avante/sidebar.lua:91-103]()`, `[contrib/avante:1-51]`, `[tests/sidebar_initial_question_spec.lua:1-69]()`, `[tests/sidebar_logo_spec.lua:1-25]()`

---

## Keymaps and User Interactions

The sidebar defines extensive default keymaps when `behaviour.auto_set_keymaps` is enabled. These are categorized into sidebar navigation, suggestion manipulation, file selection, and conflict resolution.

### Sidebar Keymaps
* `A`: Apply all code blocks.
* `a`: Apply code block at cursor.
* `r`: Retry user request.
* `e`: Edit user request.
* `<Tab>` / `<S-Tab>`: Switch focus between sidebar windows.
* `i`: Focus the input prompt container from any sidebar window.
* `d`: Remove selected file.
* `@`: Add file to context.
* `q`: Close sidebar.
* `<leader>aa`: Show sidebar.
* `<leader>at`: Toggle sidebar visibility.
* `<leader>ar`: Refresh sidebar.
* `<leader>af`: Switch sidebar focus.

### Suggestion and Chat Keymaps
* `<leader>a?`: Select active LLM model.
* `<leader>an`: Start a new chat ask.
* `<leader>ae`: Edit selected code blocks.
* `<leader>aS`: Stop the current AI request stream.
* `<leader>ah`: Select between saved chat histories.

Sources: `[lua/avante/sidebar.lua:5-70]`, `[tests/sidebar_keymaps_spec.lua:22-27]()`

---

## Code Block Application, Todos, and State Features

The sidebar integrates code block application utilities allowing users to inject AI-generated modifications directly into source buffers. The result container handles markdown rendering, tool use tracking (`tool_message_positions`), and asynchronous updates via `Sidebar:update_content()`.

Todos and task lists generated during agentic loops (`todos` container) provide real-time visibility into multi-step reasoning steps. State spinners update asynchronously using Neovim timers, displaying visual progress during token generation.

Sources: `[lua/avante/sidebar.lua:121-146]`, `[tests/sidebar_initial_question_spec.lua:32-36]()`

---

# Page: UI Components and Selector/Input Providers

# UI Components and Selector/Input Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ftplugin/AvanteInput.lua](ftplugin/AvanteInput.lua)
- [ftplugin/AvantePromptInput.lua](ftplugin/AvantePromptInput.lua)
- [lua/avante/history_selector.lua](lua/avante/history_selector.lua)
- [lua/avante/ui/button_group_line.lua](lua/avante/ui/button_group_line.lua)
- [lua/avante/ui/confirm.lua](lua/avante/ui/confirm.lua)
- [lua/avante/ui/input/providers/native.lua](lua/avante/ui/input/providers/native.lua)
- [lua/avante/ui/line.lua](lua/avante/ui/line.lua)
- [lua/avante/ui/prompt_input.lua](lua/avante/ui/prompt_input.lua)
- [lua/avante/ui/selector/init.lua](lua/avante/ui/selector/init.lua)
- [lua/avante/ui/selector/providers/fzf_lua.lua](lua/avante/ui/selector/providers/fzf_lua.lua)
- [lua/avante/ui/selector/providers/mini_pick.lua](lua/avante/ui/selector/providers/mini_pick.lua)
- [lua/avante/ui/selector/providers/native.lua](lua/avante/ui/selector/providers/native.lua)
- [lua/avante/ui/selector/providers/telescope.lua](lua/avante/ui/selector/providers/telescope.lua)
- [tests/ui/input_spec.lua](tests/ui/input_spec.lua)

</details>



## Purpose and Scope

This page documents the user interface (UI) components, layout primitives, and pluggable selector/input provider adapters implemented in `avante.nvim`. These modules handle popup dialogs, confirmation workflows, prompt inputs, flexible text line formatting, and unify disparate third-party UI pickers (such as Telescope, Fzf-lua, and Snacks) with native Neovim `vim.ui` interfaces. It also covers filetype plugins (`ftplugins`) that manage buffer-local behaviors, keymaps, and autocommands for interactive UI buffers.

---

## UI Primitives and Layout Components

Avante implements custom lightweight UI primitives using Neovim floating windows and `nui.nvim` components. These include structured text lines (`Line`), interactive prompt inputs with spinners (`PromptInput`), and rich confirmation popups (`Confirm`).

### The Line Primitives (`lua/avante/ui/line.lua`)

The `Line` class handles structured text formatting where a single line consists of multiple sections with individual text content and highlight groups or dynamic highlight functions [lua/avante/ui/line.lua:1-31]().

*   `Line:new(sections)`: Initializes a line with an array of section tables `{"text", highlight}` [lua/avante/ui/line.lua:8-13]().
*   `Line:set_highlights(ns_id, bufnr, line, offset)`: Applies highlights across sections in a target buffer using a given namespace (`ns_id`) [lua/avante/ui/line.lua:19-31](). Dynamic highlight functions are evaluated during application [lua/avante/ui/line.lua:25]().
*   `Line:get_section_pos(section_index, offset)`: Calculates the 1-based column start and end boundaries for a given section index, used for hit-testing or cursor placement [lua/avante/ui/line.lua:33-49]().
*   `__tostring()`: Concatenates all section text segments into a plain string representation [lua/avante/ui/line.lua:51-58]().

```lua
-- Example: Constructing a button line using avante.ui.line
local Line = require("avante.ui.line")
local buttons_line = Line:new({
  { "  [Y]es ", "AvanteButton" },
  { "   " },
  { "  [N]o ", "AvanteButton" },
})
```

Sources:
- `lua/avante/ui/line.lua:1-69`

### Prompt Input Component (`lua/avante/ui/prompt_input.lua`)

`PromptInput` provides a floating input box with support for asynchronous spinners, default values, shortcut hints, and custom submit/cancel callbacks [lua/avante/ui/prompt_input.lua:6-53]().

*   `PromptInput:new(opts)`: Instantiates a prompt input container with options (`start_insert`, `submit_callback`, `cancel_callback`, `close_on_submit`, `win_opts`, `default_value`) [lua/avante/ui/prompt_input.lua:25-53]().
*   `PromptInput:open()`: Creates a scratch buffer, marks it as a sidebar buffer using `Utils.mark_as_sidebar_buffer()`, opens a floating window, populates initial text if present, initializes shortcut hint child windows, and triggers insert mode [lua/avante/ui/prompt_input.lua:55-92]().
*   `PromptInput:start_spinner()` / `PromptInput:stop_spinner()`: Manages an active `vim.uv` timer that cycles through spinner characters (e.g., `Config.windows.spinner.editing`) and updates the floating hint overlay [lua/avante/ui/prompt_input.lua:180-212]().

Sources:
- `lua/avante/ui/prompt_input.lua:1-280`

### Confirmation Dialogs (`lua/avante/ui/confirm.lua`)

The `Confirm` class (`lua/avante/ui/confirm.lua`) manages permission requests, tool execution consents, and action confirmations. It builds on `nui.popup` and `avante.ui.line` to display message prompts alongside selectable option buttons (`[Y]es`, `[A]ll yes`, `[N]o`) [lua/avante/ui/confirm.lua:1-145]().

*   `Confirm:new(message, callback, opts)`: Creates a confirmation dialog state linked to a container window ID [lua/avante/ui/confirm.lua:28-41]().
*   `Confirm:open()`: Renders the message content, builds the button line and keybinding hints line, calculates dialog height/width, positions the popup centered relative to the parent window, and attaches keyboard mappings to switch focus or invoke reject prompts [lua/avante/ui/confirm.lua:43-208]().
*   If the user selects "No", `Confirm` can conditionally open a `PromptInput` sub-window to capture a reject reason unless `skip_reject_prompt` is enabled [lua/avante/ui/confirm.lua:180-201]().

Sources:
- `lua/avante/ui/confirm.lua:1-390`

```mermaid
title "Confirmation Dialog and Reject Prompt Data Flow"

[Confirm:new] --> [Confirm:open]
[Confirm:open] --> [NuiPopup]
[NuiPopup] --> [UserAction{Choice}]
[UserAction{Choice}] -->|Yes/All| [CallbackYes]
[UserAction{Choice}] -->|No with Reason| [PromptInput:new]
[PromptInput:new] --> [PromptInput:open]
[PromptInput:open] --> [UserSubmitReason]
[UserSubmitReason] --> [CallbackNoWithReason]
```
Sources:
- `lua/avante/ui/confirm.lua:28-201`
- `lua/avante/ui/prompt_input.lua:55-121`

---

## Selector and Input Provider Adapters

Avante decouples item selection and user input prompting through a provider abstraction layer. This allows users to seamlessly switch between native Neovim UI prompts and third-party fuzzy finders.

### Selector Framework (`lua/avante/ui/selector/init.lua`)

The `Selector` class standardizes lists of items, pagination, item deletion callbacks, and rich preview contents across different picker backends [lua/avante/ui/selector/init.lua:7-55]().

*   `Selector:new(opts)`: Normalizes item titles, filters newlines, and stores callbacks (`on_select`, `get_preview_content`, `on_delete_item`, `on_open`) [lua/avante/ui/selector/init.lua:33-55]().
*   `Selector:open()`: Resolves the provider. If `provider` is a Lua function, it is executed directly; otherwise, it dynamically requires `avante.ui.selector.providers.{provider}` and invokes its `show(selector)` method [lua/avante/ui/selector/init.lua:57-67]().

Sources:
- `lua/avante/ui/selector/init.lua:1-68`

### Selector Provider Implementations

Avante ships with native and third-party selector adapters:

1.  **Native (`lua/avante/ui/selector/providers/native.lua`)**: Uses `vim.ui.select` and `vim.ui.input` to present items and handle optional item deletion workflows [lua/avante/ui/selector/providers/native.lua:1-58]().
2.  **Telescope (`lua/avante/ui/selector/providers/telescope.lua`)**: Integrates with `telescope.nvim`, establishing custom finders, buffer previewers with dynamic filetype detection, and custom key mappings (e.g., `<c-del>` for item deletion and picker refresh) [lua/avante/ui/selector/providers/telescope.lua:1-133]().
3.  **Fzf-lua (`lua/avante/ui/selector/providers/fzf_lua.lua`)**: Integrates with `fzf-lua`, using `fzf_live` for dynamic filtering, custom preview callbacks, multi-selection support (`--multi`), and `ctrl-delete` actions for item deletion [lua/avante/ui/selector/providers/fzf_lua.lua:1-74]().
4.  **Mini.pick**: Adapter supporting `mini.pick` as a selection backend.

```mermaid
title "Selector Provider Resolution and Dispatch"

[Selector:open] --> [CheckProviderType]
[CheckProviderType] -->|Function| [InvokeCustomFunctor]
[CheckProviderType] -->|String Name| [RequireAdapterModule]
[RequireAdapterModule] -->|native| [vim.ui.select]
[RequireAdapterModule] -->|telescope| [telescope.pickers.new]
[RequireAdapterModule] -->|fzf_lua| [fzf_lua.fzf_live]
[RequireAdapterModule] -->|mini.pick| [MiniPick.start]
```
Sources:
- `lua/avante/ui/selector/init.lua:57-67`
- `lua/avante/ui/selector/providers/native.lua:4-58`
- `lua/avante/ui/selector/providers/telescope.lua:25-133`
- `lua/avante/ui/selector/providers/fzf_lua.lua:18-72`

### History Selector Integration (`lua/avante/history_selector.lua`)

The history selector demonstrates how `Selector` is consumed in practice. It loads saved chat histories via `Path.history.list()`, converts them into selector items with timestamps and message counts, and supplies preview rendering callbacks using `Sidebar.render_history_content()` [lua/avante/history_selector.lua:11-75]().

Sources:
- `lua/avante/history_selector.lua:1-78`

### Input Provider Implementations

The input provider module handles freeform string collection [lua/avante/ui/input/providers/native.lua:1-24]().

*   **Native (`lua/avante/ui/input/providers/native.lua`)**: Delegates to `vim.ui.input()`, issuing warnings if concealed input (such as for API keys or passwords) is requested since native `vim.ui.input` does not support character concealment [lua/avante/ui/input/providers/native.lua:5-22]().

Sources:
- `lua/avante/ui/input/providers/native.lua:1-25`

---

## Filetype Plugins and Integration (`ftplugins`)

Filetype plugins (`ftplugin/`) configure buffer-local options, keymaps, and autocommands when Avante UI windows are active.

### Prompt Input Filetype Plugin (`ftplugin/AvantePromptInput.lua`)

Configures local window settings for prompt input buffers:
*   Disables line wrapping (`vim.opt_local.wrap = false`) [ftplugin/AvantePromptInput.lua:1]()
*   Sets window transparency (`winblend = 5`) [ftplugin/AvantePromptInput.lua:2]()
*   Configures window highlights (`FloatBorder:AvantePromptInputBorder,Normal:AvantePromptInput`) [ftplugin/AvantePromptInput.lua:3]()
*   Enables cursor line highlighting and modifiability [ftplugin/AvantePromptInput.lua:4-5]()

Sources:
- `ftplugin/AvantePromptInput.lua:1-6`

### Sidebar Input Filetype Plugin (`ftplugin/AvanteInput.lua`)

Configures autocommands for sidebar input buffers (`AvanteInput`):
*   Sets up completion triggers on `InsertEnter` [ftplugin/AvanteInput.lua:9-15]()
*   Debounces input hint rendering on `TextChanged`, `TextChangedI`, and `VimResized` events [ftplugin/AvanteInput.lua:17-27]()
*   Manages automatic insert mode entering and leaving behavior on `BufEnter` and `BufLeave` [ftplugin/AvanteInput.lua:41-56]()
*   Updates submission keybinding hints when insert/normal mode changes [ftplugin/AvanteInput.lua:59-63]()

Sources:
- `ftplugin/AvanteInput.lua:1-76`

---

## Sources

- `lua/avante/ui/line.lua`
- `lua/avante/ui/prompt_input.lua`
- `lua/avante/ui/confirm.lua`
- `lua/avante/ui/selector/init.lua`
- `lua/avante/ui/selector/providers/native.lua`
- `lua/avante/ui/selector/providers/telescope.lua`
- `lua/avante/ui/selector/providers/fzf_lua.lua`
- `lua/avante/ui/input/providers/native.lua`
- `lua/avante/history_selector.lua`
- `ftplugin/AvantePromptInput.lua`
- `ftplugin/AvanteInput.lua`

---

# Page: Inline Editing, Suggestions and Diff Conflicts

# Inline Editing, Suggestions and Diff Conflicts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lua/avante/diff.lua](lua/avante/diff.lua)
- [lua/avante/highlights.lua](lua/avante/highlights.lua)
- [lua/avante/range.lua](lua/avante/range.lua)
- [lua/avante/selection.lua](lua/avante/selection.lua)
- [lua/avante/selection_result.lua](lua/avante/selection_result.lua)
- [lua/avante/suggestion.lua](lua/avante/suggestion.lua)
- [lua/avante/templates/editing.avanterules](lua/avante/templates/editing.avanterules)
- [lua/avante/templates/suggesting.avanterules](lua/avante/templates/suggesting.avanterules)

</details>



### Purpose and Scope
This page details the implementation of inline code editing (`lua/avante/selection.lua`, `lua/avante/selection_result.lua`, `lua/avante/range.lua`), asynchronous inline auto-suggestions (`lua/avante/suggestion.lua`, `lua/avante/templates/suggesting.avanterules`, `lua/avante/templates/editing.avanterules`), git diff conflict resolution (`lua/avante/diff.lua`), and visual theme highlights (`lua/avante/highlights.lua`).

Sources: `lua/avante/selection.lua`, `lua/avante/selection_result.lua`, `lua/avante/range.lua`, `lua/avante/suggestion.lua`, `lua/avante/diff.lua`, `lua/avante/highlights.lua`

---

## 1. Inline Selection and Editing

The inline editing framework allows users to select text in a buffer, invoke an inline prompt input, and stream modifications directly back into the document buffer in real-time.

### Core Data Structures
- **`avante.Selection`**: Defined in `lua/avante/selection.lua:17-30`, representing tab-local inline selection state, including window handles, cursor positions, extmarks, and active prompt input components.
- **`avante.Range`**: Defined in `lua/avante/range.lua:1-35`, tracking start and finish line/column positions with boundary containment checks via `Range:contains()` [lua/avante/range.lua:25-32].
- **`avante.SelectionResult`**: Defined in `lua/avante/selection_result.lua:1-23`, encapsulating file paths, file types, raw content string payloads, and boundary ranges.

### Key Lifecycle Operations
- **Initialization**: `Selection:new(id)` instantiates a tab-specific selection manager attached to an autocommand group `avante_selection_<id>` [lua/avante/selection.lua:35-47].
- **Hints and Shortcuts**: `Selection:show_shortcuts_hints_popup()` computes virtual text line locations via `Selection:get_virt_text_line()` and renders inline keymap hints (e.g., ask and edit shortcuts) using buffer extmarks in `NAMESPACE` [lua/avante/selection.lua:49-89].
- **Submission and Chunk Processing**: `Selection:submit_input(input)` [lua/avante/selection.lua:117-181] reads buffer content, triggers the LLM generation cycle, intercepts response chunks via `on_chunk()`, filters `<code>` block tags, computes dynamic indentation against `Utils.get_indentation()`, and updates the buffer using `api.nvim_buf_set_lines()`.

```mermaid
graph TD
    UserVisualSelection["User Visual Selection"] -->|triggers| SelectionNew["Selection:new(id)"]
    SelectionNew -->|sets up| ShowShortcuts["Selection:show_shortcuts_hints_popup()"]
    ShowShortcuts -->|captures input via| PromptInput["PromptInput Instance"]
    PromptInput -->|submits payload via| SubmitInput["Selection:submit_input(input)"]
    SubmitInput -->|streams chunks via| OnChunk["on_chunk(chunk)"]
    OnChunk -->|updates buffer via| NvimSetLines["api.nvim_buf_set_lines()"]
```
Sources: `lua/avante/selection.lua`, `lua/avante/selection_result.lua`, `lua/avante/range.lua`

---

## 2. Inline Auto-Suggestions

The auto-suggestions subsystem monitors code context asynchronously and proposes structural modifications at the cursor position.

### Implementation Details
- **`avante.Suggestion`**: Defined in `lua/avante/suggestion.lua:26-35`, managing timers, throttle flags, and gitignore rule patterns (`ignore_patterns`, `negate_patterns`) parsed via `Utils.parse_gitignore()` [lua/avante/suggestion.lua:41-48].
- **Suggestion Extraction Pipeline**:
  1. `Suggestion:suggest()` [lua/avante/suggestion.lua:158-202] builds prompt messages referencing context templates.
  2. `build_suggestion_list(full_response, bufnr)` [lua/avante/suggestion.lua:127-156] strips thinking tags (`Utils.trim_think_content`), cleans markdown fences, extracts JSON arrays via pattern matching, and decodes them with `vim.json.decode()`.
  3. `build_suggestion_set(raw_suggestions, current_content)` [lua/avante/suggestion.lua:85-121] normalizes row bounds and trims line numbers via `Utils.trim_line_numbers()`.
  4. `validate_suggestion_item(item)` [lua/avante/suggestion.lua:69-79] ensures strict schema compliance for start and end rows.
- **Templates**: Leverages `lua/avante/templates/suggesting.avanterules` and `lua/avante/templates/editing.avanterules` to instruct the LLM on JSON response structuring and replacement rules.

```mermaid
graph TD
    SuggestionTrigger["Trigger Suggestion"] -->|calls| SuggestionSuggest["Suggestion:suggest()"]
    SuggestionSuggest -->|parses gitignore via| UtilsParseGitignore["Utils.parse_gitignore()"]
    SuggestionSuggest -->|queries LLM via| SuggestingRules["suggesting.avanterules"]
    SuggestingRules -->|yields raw response parsed by| BuildSuggestionList["build_suggestion_list()"]
    BuildSuggestionList -->|sanitizes markdown via| UtilsTrimThink["Utils.trim_think_content()"]
    BuildSuggestionList -->|decodes JSON via| VimJsonDecode["vim.json.decode()"]
    VimJsonDecode -->|passes raw items to| BuildSuggestionSet["build_suggestion_set()"]
    BuildSuggestionSet -->|validates via| ValidateSuggestionItem["validate_suggestion_item()"]
```
Sources: `lua/avante/suggestion.lua`, `lua/avante/templates/suggesting.avanterules`, `lua/avante/templates/editing.avanterules`

---

## 3. Diff Conflict Resolution

`lua/avante/diff.lua` provides robust mechanisms for detecting, parsing, and resolving Git merge conflicts and inline conflict markers.

### Types and Constants
- **`ConflictSide`**: Union alias representing resolution directions (`ours`, `theirs`, `all_theirs`, `both`, `cursor`, `base`, `none`) [lua/avante/diff.lua:26].
- **Data Structures**: `RangeMark`, `PositionMarks`, `Range`, `ConflictPosition`, and `ConflictBufferCache` define the geometric extents of conflict regions (`<<<<<<<`, `=======`, `>>>>>>>`) [lua/avante/diff.lua:32-57].

### Buffer Management and Highlights
- **Visited Buffers**: Managed via `create_visited_buffers()` [lua/avante/diff.lua:96-102] and updated via `update_visited_buffers()` [lua/avante/diff.lua:114-122].
- **Conflict Drawing**:
  - `hl_range(bufnr, hl, range_start, range_end)` [lua/avante/diff.lua:135-144] sets background highlight extmarks across conflict ranges.
  - `draw_section_label(bufnr, hl_group, label, lnum)` [lua/avante/diff.lua:157-165] overlays virtual text section labels (e.g., `(Current changes)`, `(Incoming changes)`).
  - `highlight_conflicts(bufnr, positions, lines)` [lua/avante/diff.lua:173-185] coordinates clearing and re-drawing of conflict markers across modified buffers.

Sources: `lua/avante/diff.lua`

---

## 4. Highlights and Visual Theme Integration

`lua/avante/highlights.lua` centralizes color definitions and highlight group mapping for UI components, conflict markers, state spinners, and logo gradients.

### Highlight Definitions
- **UI Elements**: Configures styles for titles, subtitles, suggestion comments, inline hints (`AvanteInlineHint`), prompt inputs, and sidebar separators [lua/avante/highlights.lua:6-38].
- **State Spinners**: Defines color schemes for generation states (`AvanteStateSpinnerGenerating`), tool calls, failures, and thinking states [lua/avante/highlights.lua:41-51].
- **Conflict Highlights**: `Highlights.conflict` sets specific background colors and bold attributes for `CURRENT`, `CURRENT_LABEL`, `INCOMING`, and `INCOMING_LABEL` [lua/avante/highlights.lua:69-74].

### Setup Functions
- **`M.setup()`**: Iterates through defined highlight tables, checks existing user configurations, and invokes `api.nvim_set_hl()` to establish fallback values when `auto_set_highlight_group` is enabled [lua/avante/highlights.lua:86-120].
- **`M.setup_conflict_highlights()`**: Resolves custom user highlight mappings from `Config.highlights.diff` and applies conflict-specific styling [lua/avante/highlights.lua:122-139].

Sources: `lua/avante/highlights.lua`

---

# Page: File Selector and Completion Sources

# File Selector and Completion Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lua/avante/clipboard.lua](lua/avante/clipboard.lua)
- [lua/avante/file_selector.lua](lua/avante/file_selector.lua)
- [lua/avante/slashcommands.lua](lua/avante/slashcommands.lua)
- [lua/avante/ui/selector/providers/snacks.lua](lua/avante/ui/selector/providers/snacks.lua)
- [lua/avante/utils/init.lua](lua/avante/utils/init.lua)
- [lua/cmp_avante/commands.lua](lua/cmp_avante/commands.lua)
- [lua/cmp_avante/mentions.lua](lua/cmp_avante/mentions.lua)
- [lua/cmp_avante/shortcuts.lua](lua/cmp_avante/shortcuts.lua)

</details>



## Purpose and Scope
This document details the technical implementation of context management, completion sources, slash commands, and image paste handling in `avante.nvim`. It covers the `FileSelector` engine, the `cmp_avante` completion plugins for `nvim-cmp` (and compatible engines like `blink.cmp`), built-in slash commands, and the clipboard image processing pipeline.

Sources: `[lua/avante/file_selector.lua:1-20]`, `[lua/cmp_avante/mentions.lua:1-15]`, `[lua/avante/clipboard.lua:1-15]`, `[lua/avante/slashcommands.lua:1-20]()`

---

## 1. File Selector and Context Management

The `FileSelector` module manages user-selected files and directories injected into the LLM context. It abstracts picker UI providers (such as `snacks.nvim`, `telescope.nvim`, `fzf-lua`, `mini.pick`, or a native selector) and maintains an internal state of absolute paths.

### Key Classes and Methods
* `FileSelector:new(id)`: Instantiates a new file selector instance with isolated state [lua/avante/file_selector.lua:70-78]().
* `FileSelector:process_directory(absolute_path)`: Scans a directory recursively via `Utils.scan_directory` and registers non-duplicate absolute paths [lua/avante/file_selector.lua:19-28]().
* `FileSelector:handle_path_selection(selected_paths)`: Receives absolute paths from picker providers and delegates to directory processing or direct insertion [lua/avante/file_selector.lua:32-51]().
* `FileSelector:add_current_buffer()`: Grabs the current buffer's absolute path and toggles its presence in `selected_filepaths` [lua/avante/file_selector.lua:101-117]().
* `FileSelector:get_filepaths()`: Renders relative paths for the active project root or delegates to custom `provider_opts.get_filepaths` functions [lua/avante/file_selector.lua:156-193]().

```mermaid
graph TD
    UserAction["User triggers file selector"] -->|Calls| FileSelectorOpen["FileSelector:open()"]
    FileSelectorOpen --> ShowUI["FileSelector:show_selector_ui()"]
    ShowUI --> Provider["Selector Provider (e.g. Snacks/Telescope/Native)"]
    Provider -->|Returns selected paths| PathHandler["FileSelector:handle_path_selection()"]
    PathHandler --> CheckDir{"Is Directory?"}
    CheckDir -->|Yes| ScanDir["FileSelector:process_directory()"]
    CheckDir -->|No| InsertPath["Table Insert absolute path"]
    ScanDir --> EmitUpdate["FileSelector:emit('update')"]
    InsertPath --> EmitUpdate
```
Sources: `[lua/avante/file_selector.lua:7-206]`, `[lua/avante/ui/selector/providers/snacks.lua:1-89]()`

---

## 2. Completion Sources (`cmp_avante`)

`cmp_avante` provides completion sources implementing the `cmp.Source` interface. These are scoped to buffers with `filetype == "AvanteInput"` or `"AvantePromptInput"`.

### Source Modules

| Source Module | Trigger Character | Role & Implementation File |
| :--- | :--- | :--- |
| `CommandsSource` | `/` | Completes and executes slash commands [lua/cmp_avante/commands.lua:1-85]() |
| `MentionsSource` | `@` | Completes context mentions (`@codebase`, `@file`, etc.) [lua/cmp_avante/mentions.lua:1-125]() |
| `ShortcutsSource` | `#` | Expands configured prompt template shortcuts [lua/cmp_avante/shortcuts.lua:1-60]() |

### Execution Flow

```mermaid
graph TD
    UserTyping["User types trigger character (@, #, /)"] --> CmpEngine["cmp.Source completion engine"]
    CmpEngine --> CheckAvailable{Is AvanteInput Buffer?}
    CheckAvailable -->|Yes| RouteSource{"Trigger Character?"}
    
    RouteSource -->|@| Mentions["MentionsSource:complete()"]
    RouteSource -->|#| Shortcuts["ShortcutsSource:complete()"]
    RouteSource -->|/| Commands["CommandsSource:complete()"]
    
    Mentions --> ReturnMentions["Returns @codebase, @file, @diagnostics"]
    Shortcuts --> ReturnShortcuts["Returns prompt shortcuts"]
    Commands --> ReturnCommands["Returns Utils.get_commands()"]
    
    ReturnMentions --> UserSelect["User selects completion item"]
    ReturnShortcuts --> UserSelect
    ReturnCommands --> UserSelect
    
    UserSelect --> ExecSource{"Execute Action"}
    ExecSource -->|MentionsSource| ExecMention["MentionsSource:execute() -> calls callback & strips label"]
    ExecSource -->|CommandsSource| ExecCommand["CommandsSource:execute() -> invokes command callback"]
    ExecSource -->|ShortcutsSource| ExecShortcut["ShortcutsSource:execute() -> handled in sidebar submit"]
```
Sources: `[lua/cmp_avante/commands.lua:1-85]`, `[lua/cmp_avante/mentions.lua:1-125]`, `[lua/cmp_avante/shortcuts.lua:1-60]()`

---

## 3. Slash Commands

Built-in slash commands are defined in `lua/avante/slashcommands.lua` and mapped to execution callbacks that interact with the active sidebar instance or input buffer.

### Built-in Slash Commands Reference
* `/help`: Displays available help text in the sidebar container [lua/avante/slashcommands.lua:26-30, 81-84]().
* `/init`: Initializes an `AGENTS.md` file based on project context [lua/avante/slashcommands.lua:31-35, 88]().
* `/clear`: Clears chat history via `sidebar:clear_history()` [lua/avante/slashcommands.lua:36-40, 85]().
* `/new`: Starts a new chat session via `sidebar:new_chat()` [lua/avante/slashcommands.lua:41-45, 86]().
* `/compact`: Compacts history messages to save token usage [lua/avante/slashcommands.lua:46-50, 87]().
* `/model`: Invokes `api.select_model()` or `api.select_acp_model()` [lua/avante/slashcommands.lua:51-55, 96-105]().
* `/lines <start>-<end> <question>`: Queries specific line ranges [lua/avante/slashcommands.lua:56-61, 89-91]().
* `/commit`: Generates a commit message prompt [lua/avante/slashcommands.lua:62-66, 92-95]().

Sources: `[lua/avante/slashcommands.lua:1-123]()`

---

## 4. Clipboard and Image Paste

The clipboard module (`lua/avante/clipboard.lua`) integrates with `img-clip.nvim` to handle pasting images into the `AvanteInput` buffer.

### Key Functions
* `M.setup()`: Ensures the pasted images directory (`Config.history.storage_path/pasted_images`) exists and loads `img-clip` if `support_paste_image()` returns `true` [lua/avante/clipboard.lua:27-33]().
* `M.paste_image(line)`: Configures and invokes `ImgClip.paste_image()` targeting `AvanteInput` filetypes with absolute paths on Windows/WSL [lua/avante/clipboard.lua:36-53]().
* `M.get_base64_content(filepath)`: Converts a local image file path into a base64 encoded string using system utilities (`cat` / `base64` on Unix, PowerShell `[Convert]::ToBase64String` on Windows) [lua/avante/clipboard.lua:55-71]().

Sources: `[lua/avante/clipboard.lua:1-73]()`

---

# Page: Utilities and Libraries

# Utilities and Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lua/avante/file_selector.lua](lua/avante/file_selector.lua)
- [lua/avante/ui/selector/providers/snacks.lua](lua/avante/ui/selector/providers/snacks.lua)
- [lua/avante/utils/init.lua](lua/avante/utils/init.lua)

</details>



## Purpose and Scope

This page provides a high-level overview of the `avante.utils` namespace and core helper libraries utilized across `avante.nvim`. These modules handle foundational tasks such as synchronous and asynchronous shell command execution, operating system detection, workspace root discovery, file system scanning, token counting, logging, and multi-format parsing (JSON, streaming JSON, XML, and ReAct formats).

As a parent page, this section summarizes the helper systems and links to detailed child pages. For low-level specifications, see [Core Utils](#6.1) and [Parsers](#6.2).

Sources: `lua/avante/utils/init.lua`

---

## Architecture Overview

The utility and library layer serves as a shared foundation for the plugin's runtime, provider communication, agentic tool execution, and user interface components. The core entry point `lua/avante/utils/init.lua` implements a lazy-loading proxy metatable that loads sub-modules on demand when accessed via the `avante.utils` table [lua/avante/utils/init.lua:12-31]().

```mermaid
Title: "Utility Subsystem Code Entity Mapping"
graph TD
  UserReq["Natural Language Space: Utility Request"] --> UtilsCore["avante.utils (lua/avante/utils/init.lua)"]
  UtilsCore --> Shell["M.shell_run / M.shell_run_async (lua/avante/utils/init.lua:123-136)"]
  UtilsCore --> SysInfo["M.get_system_info (lua/avante/utils/init.lua:68-92)"]
  UtilsCore --> RootMod["avante.utils.root (lua/avante/utils/init.lua:14)"]
  UtilsCore --> TokenMod["avante.utils.tokens (lua/avante/utils/init.lua:13)"]
  UtilsCore --> FileMod["avante.utils.file (lua/avante/utils/init.lua:15)"]
```
Sources: `lua/avante/utils/init.lua`

---

## 6.1 Core Utils

The core utilities module encompasses operating system detection, shell invocation wrappers, buffer and file scanning operations, fuzzy matching helpers, path manipulation, logging facilities, cURL transport wrappers, prompt loggers, and token estimation. 

Functions like `M.shell_run` and `M.shell_run_async` handle environment-aware command execution (supporting PowerShell on Windows and `sh -c` on POSIX systems) [lua/avante/utils/init.lua:96-188](). Project file scanning and path normalization are heavily integrated with modules like `FileSelector` (`lua/avante/file_selector.lua:21-59`).

For detailed breakdowns of buffers, root detection, logging, cURL wrappers, and token counters, see [Core Utils](#6.1).

Sources: `lua/avante/utils/init.lua`, `lua/avante/file_selector.lua`

---

## 6.2 Parsers

`avante.nvim` interacts with multiple Large Language Model APIs that return structured data, raw text, or streaming tool call arguments. The parser libraries handle robust decoding of standard JSON, incremental token-by-token streaming JSON chunks, XML tags, and ReAct (Reasoning and Acting) agent feedback structures.

```mermaid
Title: "Parser Subsystem Code Entity Mapping"
graph TD
  LLMStream["Natural Language Space: Raw LLM Output Stream"] --> ParserLayer["Parser Libraries"]
  ParserLayer --> JsonParser["jsonparser (lua/avante/utils/jsonparser.lua)"]
  ParserLayer --> StreamParser["streaming_json_parser (lua/avante/utils/streaming_json_parser.lua)"]
  ParserLayer --> XmlParser["xmlparser (lua/avante/utils/xmlparser.lua)"]
  ParserLayer --> ReActParser["ReAct Parsers (lua/avante/agents/react.lua)"]
```
Sources: `lua/avante/utils/init.lua`

For detailed specifications on JSON recovery, streaming parse algorithms, XML extraction, and ReAct parser mechanics, see [Parsers](#6.2).

---

# Page: Core Utils

# Core Utils

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lua/avante/file_selector.lua](lua/avante/file_selector.lua)
- [lua/avante/ui/selector/providers/snacks.lua](lua/avante/ui/selector/providers/snacks.lua)
- [lua/avante/utils/file.lua](lua/avante/utils/file.lua)
- [lua/avante/utils/init.lua](lua/avante/utils/init.lua)
- [lua/avante/utils/log.lua](lua/avante/utils/log.lua)
- [lua/avante/utils/path.lua](lua/avante/utils/path.lua)
- [lua/avante/utils/promptLogger.lua](lua/avante/utils/promptLogger.lua)
- [lua/avante/utils/root.lua](lua/avante/utils/root.lua)
- [tests/utils/init_spec.lua](tests/utils/init_spec.lua)

</details>



## Purpose and Scope
The `avante.utils` subsystem provides foundational helper modules and utility functions for `avante.nvim`. It encompasses cross-platform shell command execution (`lua/avante/utils/init.lua`), path normalization and inspection (`lua/avante/utils/path.lua`), sophisticated project root resolution (`lua/avante/utils/root.lua`), LRU-cached file reading and icon detection (`lua/avante/utils/file.lua`), structured stream logging (`lua/avante/utils/log.lua`), and interactive persistent prompt logging (`lua/avante/utils/promptLogger.lua`).

---

## 1. Core Initialization and Lazy Submodule Resolution (`utils/init.lua`)

The main entry point `lua/avante/utils/init.lua` utilizes a dynamic metatable `__index` implementation to lazily load internal submodules (such as `tokens`, `root`, `file`, `path`, `environment`, `lsp`, and `promptLogger`) or fall back to `lazy.core.util` if available [lua/avante/utils/init.lua:22-31]().

### Key Functions
- `M.has(plugin)`: Checks whether a plugin is installed via `lazy.core.config` or standard `pcall(require, plugin)` [lua/avante/utils/init.lua:36-42]().
- `M.get_system_info()`: Gathers operating system uname data, current shell, language environment, project root, and git repository status to inject into system prompt contexts [lua/avante/utils/init.lua:68-92]().
- `M.shell_run(input_cmd, shell_cmd)`: Executes synchronous shell commands via `vim.system` [lua/avante/utils/init.lua:123-129]().
- `M.shell_run_async(input_cmd, shell_cmd, on_complete, cwd, timeout)`: Executes asynchronous shell tasks using `vim.fn.jobstart` with optional timeout protection and cleanup timers [lua/avante/utils/init.lua:136-188]().

```mermaid
title "Shell Execution and Command Routing"
graph TD
    A["UserCall"] --> B["M.shell_run / M.shell_run_async"]
    B --> C["get_cmd_for_shell"]
    C --> D{"Shell Type?"}
    D -->|"PowerShell / pwsh"| E["powershell.exe -Command"]
    D -->|"Unix (sh/bash)"| F["sh -c"]
    E --> G["vim.system / vim.fn.jobstart"]
    F --> G
    G --> H["Completion / Exit Handler"]
```
Sources: `lua/avante/utils/init.lua`

---

## 2. Path, Root and File Management

### Path Manipulation (`lua/avante/utils/path.lua`)
The `path` utility handles path formatting, absolute/relative transformations, and separator handling across operating systems:
- `M.is_absolute(filepath)`: Validates whether a path is absolute based on Windows drive letters or Unix forward slashes [lua/avante/utils/path.lua:18-21]().
- `M.normalize(filepath)`: Cleans up redundant slashes and handles percent-encoded path segments [lua/avante/utils/path.lua:62-69]().
- `M.relative(from, to, prefer_slash)`: Computes the relative path between two paths [lua/avante/utils/path.lua:75-106]().

### Project Root Detection (`lua/avante/utils/root.lua`)
`lua/avante/utils/root.lua` implements extensible root detection mimicking LazyVim's root resolver:
- `M.spec`: Evaluates project root indicators via an ordered specification list covering LSP workspace folders, version control directories (`.git`, `.svn`), package manifests (`Cargo.toml`, `package.json`, `go.mod`), build systems (`Makefile`, `CMakeLists.txt`), and configuration files [lua/avante/utils/root.lua:20-76]().
- `M.detectors.lsp(buf)`: Inspects active LSP client workspace folders and root directories for a given buffer [lua/avante/utils/root.lua:83-99]().
- `M.get(opts)`: Returns the resolved project root, obeying user overrides or falling back to `vim.uv.cwd()` [lua/avante/utils/root.lua:195-203]().

### File Operations (`lua/avante/utils/file.lua`)
- `M.read_content(filepath)`: Reads file contents with an LRU cache of size 60, automatically invalidated on `BufWritePost` autocmd events [lua/avante/utils/file.lua:10-35]().
- `M.get_file_icon(filepath)`: Integrates with `MiniIcons` or `nvim-web-devicons` to retrieve filetype icons and highlights [lua/avante/utils/file.lua:49-70]().

```mermaid
title "Natural Language Space to Code Entity Space: Project Root Discovery"
graph TD
    A["User request requiring codebase context"] --> B["avante.utils.root.get"]
    B --> C["avante.utils.root.detect"]
    C --> D["avante.utils.root.detectors.lsp"]
    C --> E["avante.utils.root.detectors.pattern"]
    D --> F["LSP Workspace Folders / client.root_dir"]
    E --> G["Version Control & Package Manifests .git, Cargo.toml, package.json"]
    F --> H["Resolved Absolute Root Path"]
    G --> H
```
Sources: `lua/avante/utils/path.lua`, `lua/avante/utils/root.lua`, `lua/avante/utils/file.lua`

---

## 3. Logging and Prompt History Subsystems

### Structured Logging (`lua/avante/utils/log.lua`)
Provides leveled logging (`trace`, `debug`, `info`, `warn`, `error`) writing directly to `stdpath("log")/avante.log`:
- `log.open_logfile()`: Opens the log file in write-plus mode (`w+`) once, checking if the file size exceeds `1e9` bytes (1 GB) and issuing warnings if bloated [lua/avante/utils/log.lua:36-58]().
- Level filtering is controlled via `vim.g.avante.log_level` [lua/avante/utils/log.lua:109]().

### Prompt History Logger (`lua/avante/utils/promptLogger.lua`)
Tracks, persists, and queries prompt inputs interactively:
- `M.init()`: Loads historical prompts from `avante_prompts.log` under the configured log directory, parsing JSON lines and establishing highlight groups (`AvantePromptInputHL`) [lua/avante/utils/promptLogger.lua:13-39]().
- `M.log_prompt(request)`: Appends new prompt entries, trims entries exceeding `max_entries`, and serializes records back to disk [lua/avante/utils/promptLogger.lua:41-90]().
- `M.on_log_retrieve(delta)`: Enables cycling through historical prompt logs with search query filtering [lua/avante/utils/promptLogger.lua:124-138]().

```mermaid
title "Natural Language Space to Code Entity Space: Prompt Logging & History Pipeline"
graph TD
    A["User enters prompt in input box"] --> B["avante.utils.promptLogger.log_prompt"]
    B --> C["JSON serialization of prompt entry"]
    C --> D["avante_prompts.log file write"]
    E["User requests history navigation"] --> F["avante.utils.promptLogger.on_log_retrieve"]
    F --> G["update_current_input & filter matching"]
    G --> H["nvim_buf_set_lines & highlight update"]
```
Sources: `lua/avante/utils/log.lua`, `lua/avante/utils/promptLogger.lua`

---

# Page: Parsers

# Parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lua/avante/libs/ReAct_parser.lua](lua/avante/libs/ReAct_parser.lua)
- [lua/avante/libs/ReAct_parser2.lua](lua/avante/libs/ReAct_parser2.lua)
- [lua/avante/libs/jsonparser.lua](lua/avante/libs/jsonparser.lua)
- [lua/avante/libs/xmlparser.lua](lua/avante/libs/xmlparser.lua)
- [lua/avante/utils/streaming_json_parser.lua](lua/avante/utils/streaming_json_parser.lua)
- [tests/libs/jsonparser_spec.lua](tests/libs/jsonparser_spec.lua)
- [tests/utils/streaming_json_parser_spec.lua](tests/utils/streaming_json_parser_spec.lua)

</details>



## Purpose and Scope
This section details the parsing infrastructure utilized within `avante.nvim` to process raw, incremental, and streaming LLM outputs. Because language models emit unstructured text interleaved with structured tool invocations, JSON objects, and XML blocks—often split across network chunk boundaries—avante.nvim implements specialized streaming and block parsers in Lua. This page documents `jsonparser.lua`, `streaming_json_parser.lua`, `xmlparser.lua`, and the ReAct tool-use parsers (`ReAct_parser.lua` and `ReAct_parser2.lua`).

---

## 1. JSON Parsers (`jsonparser.lua` & `streaming_json_parser.lua`)

avante.nvim implements two distinct JSON parsing approaches: a comprehensive streaming state-machine parser in `lua/avante/libs/jsonparser.lua` and a lightweight incremental streaming parser in `lua/avante/utils/streaming_json_parser.lua`.

### Core Architecture and State Machine
The core JSON parser (`jsonparser.lua`) exposes a `StreamParser` class capable of tracking object nesting, array indices, string delimiters, escape sequences, and Unicode surrogate pairs (`\uXXXX\uXXXX`) [lua/avante/libs/jsonparser.lua:1-162](). 

- **`StreamParser.new()`**: Initializes parser state including buffers, stacks, result lists, and error flags [lua/avante/libs/jsonparser.lua:24-44]().
- **`StreamParser:addData(data)`**: Ingests incoming chunks and advances the parse buffer [lua/avante/libs/jsonparser.lua:146-151]().
- **`unescapeJsonString(str)`**: Decodes JSON control sequences (`\n`, `\t`, `\"`) as well as single and surrogate pair Unicode entities into valid UTF-8 strings [lua/avante/libs/jsonparser.lua:90-162]().

The utility streaming parser (`lua/avante/utils/streaming_json_parser.lua`) provides a simpler interface optimized for incomplete streaming JSON objects (`StreamingJSONParser:new()`, `StreamingJSONParser:parse(chunk)`), returning partial state tables so the UI can render in-progress tool arguments or fields before the stream completes [lua/avante/utils/streaming_json_parser.lua:5-69]().

```mermaid
graph TD
    A["LLMChunkStream"] --> B["StreamingJSONParser:parse"]
    B --> C{"Inside String?"}
    C -->|Yes| D["Accumulate stringBuffer & unescape"]
    C -->|No| E{"Token Type?"}
    E -->|{ or [| F["Push Stack & Update parentKeys"]
    E -->| } or ]| G["Pop Stack & Finalize Object/Array"]
    E -->|Literal/Number| H["Parse Literal/Number"]
    F --> I["Return Partial Result + complete=false"]
    G --> I
```
*Diagram: JSON Streaming Parser Flow*

Sources: [lua/avante/libs/jsonparser.lua:1-247](), [lua/avante/utils/streaming_json_parser.lua:1-211](), [tests/libs/jsonparser_spec.lua:1-179]()

---

## 2. XML Parser (`xmlparser.lua`)

The XML parser (`lua/avante/libs/xmlparser.lua`) is engineered to parse XML-formatted tool calls and model thoughts, specifically handling nested `<tool_use>` blocks and decoding XML entities during streaming [lua/avante/libs/xmlparser.lua:1-60]().

### Key Functions and Validation
- **`StreamParser.new()`**: Sets up state tracking for `inside_tool_use`, `tool_use_depth`, and a `tool_use_stack` [lua/avante/libs/xmlparser.lua:8-26]().
- **`decodeEntities(str)`**: Translates standard entities (`&lt;`, `&gt;`, `&amp;`, `&quot;`, `&apos;`) and numeric/hexadecimal character references (`&#123;`, `&#x1A;`) [lua/avante/libs/xmlparser.lua:75-100]().
- **`isValidXmlTag(tag, xmlContent, tagStart)`**: Filters out false positives (such as mathematical `<` or `>` comparisons or prose references like "provided in the tag") by inspecting neighboring context [lua/avante/libs/xmlparser.lua:102-143]().

Sources: [lua/avante/libs/xmlparser.lua:1-233]()

---

## 3. ReAct Parsers (`ReAct_parser.lua` & `ReAct_parser2.lua`)

ReAct (Reasoning and Acting) parsers translate model outputs containing tool calls into structured Lua tables representing either text segments or tool invocations (`TextContent` and `ToolUseContent`) [lua/avante/libs/ReAct_parser.lua:156-186](), [lua/avante/libs/ReAct_parser2.lua:3-13]().

### Parser Variants
1. **`ReAct_parser.lua` (Tag-Parameter Style)**: Parses custom parameter tags inside tool blocks, e.g., `<param_name>value</param_name>`. It uses helper functions `parse_parameter` and `parse_tool_use` to extract inputs even when streams are truncated (`partial = true`) [lua/avante/libs/ReAct_parser.lua:5-154]().
2. **`ReAct_parser2.lua` (JSON Payload Style)**: Parses tool uses where the payload inside `<tool_use>` is a JSON string (e.g., `<tool_use>{"name": "write", "input": {...}}</tool_use>`) [lua/avante/libs/ReAct_parser2.lua:29-29](). It leverages `vim.json.decode` and falls back to `JsonParser.parse` for incomplete JSON streams [lua/avante/libs/ReAct_parser2.lua:210-230]().

```mermaid
graph TD
    A["RawLLMTextOutput"] --> B["ReActParser2:M.parse"]
    B --> C{"Contains <tool_use>?"}
    C -->|No| D["Return TextContent (partial=false)"]
    C -->|Yes| E["Extract JSON Payload between tags"]
    E --> F{"Is JSON Complete?"}
    F -->|Yes| G["Return ToolUseContent (partial=false)"]
    F -->|No| H["Fallback to JsonParser / Partial Extraction"]
    H --> I["Return ToolUseContent (partial=true)"]
```
*Diagram: ReAct Parser Data Flow*

Sources: [lua/avante/libs/ReAct_parser.lua:1-244](), [lua/avante/libs/ReAct_parser2.lua:1-246]()

---

# Page: Native Components and RAG Service

# Native Components and RAG Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [Makefile](Makefile)
- [crates/avante-templates/src/lib.rs](crates/avante-templates/src/lib.rs)
- [crates/avante-tokenizers/Cargo.toml](crates/avante-tokenizers/Cargo.toml)
- [crates/avante-tokenizers/src/lib.rs](crates/avante-tokenizers/src/lib.rs)
- [lua/avante/rag_service.lua](lua/avante/rag_service.lua)

</details>



## Purpose and Scope

The `avante.nvim` plugin extends pure Lua execution with performance-critical native Rust libraries and an out-of-process Python backend. These native components handle tasks that would be slow or memory-intensive in interpreted Lua, such as prompt template rendering, BPE tokenization, repository mapping via Tree-sitter queries, HTML-to-Markdown conversion, and project-wide context embedding through Retrieval-Augmented Generation (RAG). 

This page provides a high-level overview of how these out-of-process and compiled modules integrate into the plugin architecture. For deep technical implementations, refer to the child pages:
- [Rust Crates](#7.1)
- [Python RAG Service](#7.2)
- [RAG Client Integration](#7.3)

---

## 7.1 Rust Crates

Avante incorporates several compiled Rust crates packaged as dynamic libraries (`.so` or `.dylib`) that load directly into Neovim via Lua's Foreign Function Interface (FFI) using `mlua`. These libraries handle performance-sensitive data transformations, such as rendering Jinja templates, executing BPE tokenization for context window budgeting, parsing repository structures with Tree-sitter queries, and converting web content.

For details on the individual crates and Lua FFI loading mechanisms, see [Rust Crates](#7.1).

### Rust Components Overview

```mermaid
graph TD
  sub5 ["Natural Language Space: Rust FFI Runtime"]
  sub5 --> A[avante_templates]
  sub5 --> B[avante_tokenizers]
  sub5 --> C[avante_repo_map]
  sub5 --> D[avante_html2md]

  sub6 ["Code Entity Space: Rust Crates & mlua Modules"]
  A --> E["crates/avante-templates/src/lib.rs: avante_templates"]
  B --> F["crates/avante-tokenizers/src/lib.rs: avante_tokenizers"]
  C --> G["crates/avante-repo-map/src/lib.rs: avante_repo_map"]
  D --> H["crates/avante-html2md/src/lib.rs: avante_html2md"]

  style A stroke:#000,stroke-width:2px
  style B stroke:#000,stroke-width:2px
  style C stroke:#000,stroke-width:2px
  style D stroke:#000,stroke-width:2px
  style E stroke:#000,stroke-width:2px
  style F stroke:#000,stroke-width:2px
  style G stroke:#000,stroke-width:2px
  style H stroke:#000,stroke-width:2px
```

Sources: [Makefile:34-42](), [Cargo.toml:11-15](), [crates/avante-templates/src/lib.rs:157-180](), [crates/avante-tokenizers/src/lib.rs:118-137]()

---

## 7.2 Python RAG Service

The RAG service is an out-of-process Python application located in `py/rag-service/` that provides vector search and semantic context retrieval over local project codebases. Built on FastAPI and ChromaDB, the service runs as a background daemon, periodically indexing project files so that relevant symbols and snippets can be injected into LLM prompts.

For details on the FastAPI endpoints, ChromaDB storage, embedding providers, and indexing histories, see [Python RAG Service](#7.2).

Sources: [lua/avante/rag_service.lua:1-70](), [Makefile:155-157]()

---

## 7.3 RAG Client Integration

Neovim interacts with the RAG service through `lua/avante/rag_service.lua`. This client module manages the lifecycle of the background service daemon—supporting both Docker containers and native Python executables—translates file paths into URI schemas, handles health-check polling, and exposes retrieval query functions to the prompt assembly pipeline.

For details on service startup routines, runner configurations, and retrieval APIs, see [RAG Client Integration](#7.3).

### RAG Service Integration Flow

```mermaid
graph TD
  sub3 ["Natural Language Space: RAG Lifecycle & Client"]
  sub3 --> I["Service Lifecycle Management"]
  sub3 --> J["Runner Selection & Polling"]
  sub3 --> K["Retrieval API Querying"]

  sub4 ["Code Entity Space: Lua Client & Python Server"]
  I --> L["lua/avante/rag_service.lua: M.run_rag_service()"]
  J --> M["lua/avante/rag_service.lua: M.get_rag_service_runner()"]
  K --> N["lua/avante/rag_service.lua: M.add_resource()"]

  style I stroke:#000,stroke-width:2px
  style J stroke:#000,stroke-width:2px
  style K stroke:#000,stroke-width:2px
  style L stroke:#000,stroke-width:2px
  style M stroke:#000,stroke-width:2px
  style N stroke:#000,stroke-width:2px
```

Sources: [lua/avante/rag_service.lua:84-112](), [lua/avante/rag_service.lua:149-150](), [lua/avante/rag_service.lua:97-102]()

---

# Page: Rust Crates

# Rust Crates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/rust.yaml](.github/workflows/rust.yaml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/avante-html2md/Cargo.toml](crates/avante-html2md/Cargo.toml)
- [crates/avante-repo-map/Cargo.toml](crates/avante-repo-map/Cargo.toml)
- [crates/avante-repo-map/queries/tree-sitter-c-defs.scm](crates/avante-repo-map/queries/tree-sitter-c-defs.scm)
- [crates/avante-repo-map/queries/tree-sitter-cpp-defs.scm](crates/avante-repo-map/queries/tree-sitter-cpp-defs.scm)
- [crates/avante-repo-map/queries/tree-sitter-go-defs.scm](crates/avante-repo-map/queries/tree-sitter-go-defs.scm)
- [crates/avante-repo-map/queries/tree-sitter-javascript-defs.scm](crates/avante-repo-map/queries/tree-sitter-javascript-defs.scm)
- [crates/avante-repo-map/queries/tree-sitter-lua-defs.scm](crates/avante-repo-map/queries/tree-sitter-lua-defs.scm)
- [crates/avante-repo-map/queries/tree-sitter-ruby-defs.scm](crates/avante-repo-map/queries/tree-sitter-ruby-defs.scm)
- [crates/avante-repo-map/queries/tree-sitter-scala-defs.scm](crates/avante-repo-map/queries/tree-sitter-scala-defs.scm)
- [crates/avante-repo-map/queries/tree-sitter-zig-defs.scm](crates/avante-repo-map/queries/tree-sitter-zig-defs.scm)
- [crates/avante-repo-map/src/lib.rs](crates/avante-repo-map/src/lib.rs)
- [crates/avante-templates/Cargo.toml](crates/avante-templates/Cargo.toml)
- [crates/avante-templates/src/lib.rs](crates/avante-templates/src/lib.rs)
- [crates/avante-tokenizers/Cargo.toml](crates/avante-tokenizers/Cargo.toml)
- [crates/avante-tokenizers/src/lib.rs](crates/avante-tokenizers/src/lib.rs)
- [lua/avante/html2md.lua](lua/avante/html2md.lua)

</details>



This page documents the Rust subsystem of `avante.nvim`. Avante delegates performance-critical, memory-intensive, or complex parsing tasks (such as template rendering, tokenization, tree-sitter symbol extraction, and HTML-to-Markdown conversion) to native Rust crates compiled as dynamic libraries (`cdylib`) and loaded into Neovim via Lua FFI using `mlua` [Cargo.toml:25](), [Cargo.lock:1-257]().

---

## 1. Workspace Architecture and Native Compilation

The Avante Rust workspace comprises a root `Cargo.toml` managing workspace members and shared dependencies, targeting Rust Edition 2024 and utilizing `mlua` for Lua-Rust bindings [Cargo.toml:1-34](). 

```mermaid
graph TD
    subgraph "Lua Runtime Space"
    A["avante.nvim Lua Code"] -->|pcall require| B["avante_templates"]
    A -->|pcall require| C["avante_tokenizers"]
    A -->|pcall require| D["avante_repo-map"]
    A -->|pcall require| E["avante_html2md"]
    end

    subgraph "Native CDylib Space"
    B -->|mlua::lua_module| F["crates/avante-templates"]
    C -->|mlua::lua_module| G["crates/avante-tokenizers"]
    D -->|mlua::lua_module| H["crates/avante-repo-map"]
    E -->|mlua::lua_module| I["crates/avante-html2md"]
    end

    style A fill:none,stroke:none
    style F fill:none,stroke:none
    style G fill:none,stroke:none
    style H fill:none,stroke:none
    style I fill:none,stroke:none
```
*Diagram: Bridging Natural Language/Lua Plugin Space to Native Rust CDylib Entities.*

Sources: [Cargo.toml:1-34](), [crates/avante-templates/src/lib.rs:157-180]()

---

## 2. `avante-templates`: MiniJinja Template Engine

The `avante-templates` crate wraps `minijinja` to render prompt templates used by the LLM pipeline. It maintains a thread-safe environment using `std::sync::Mutex` and supports dual loaders: a cache directory loader and a project-local directory loader [crates/avante-templates/src/lib.rs:1-155]().

### Key Structures and Functions
- `State`: Holds an optional `minijinja::Environment` guarded by a `Mutex` [crates/avante-templates/src/lib.rs:7-26]().
- `TemplateContext`: A serde-compatible struct mirroring the context data passed from Lua, including selected files, code segments, diagnostics, and project contexts [crates/avante-templates/src/lib.rs:43-58]().
- `contained_loader`: Enforces security by verifying that template paths do not escape their designated root directories or use absolute paths [crates/avante-templates/src/lib.rs:102-138]().
- `initialize`: Sets up the combined cache and project environment loaders [crates/avante-templates/src/lib.rs:140-155]().
- `render`: Renders a named template with the provided `TemplateContext` [crates/avante-templates/src/lib.rs:63-100]().
- `#[mlua::lua_module] avante_templates`: Exports `initialize` and `render` functions to Lua [crates/avante-templates/src/lib.rs:157-180]().

Sources: [crates/avante-templates/src/lib.rs:1-180]()

---

## 3. `avante-tokenizers`: Multi-Backend Tokenization Service

The `avante-tokenizers` crate provides token counting and text encoding via two distinct backends: `tiktoken-rs` (for OpenAI models like `gpt-4o`) and HuggingFace's `tokenizers` crate with HuggingFace Hub support (`hf-hub`) [crates/avante-tokenizers/src/lib.rs:1-85]().

```mermaid
graph TD
    subgraph "Natural Language Space"
    NL["Lua Encoder Call"] -->|avante_tokenizers.encode| FFI["encode() function"]
    end

    subgraph "Code Entity Space"
    FFI --> ST["State Mutex"]
    ST -->|Model = gpt-4o| TT["Tiktoken Struct"]
    ST -->|Model = HuggingFace/URL| HF["HuggingFaceTokenizer Struct"]
    TT -->|bpe_for_model| T1["tiktoken-rs CoreBPE"]
    HF -->|Tokenizer::from_file| T2["tokenizers Tokenizer"]
    end

    style NL fill:none,stroke:none
    style FFI fill:none,stroke:none
    style ST fill:none,stroke:none
    style TT fill:none,stroke:none
    style HF fill:none,stroke:none
    style T1 fill:none,stroke:none
    style T2 fill:none,stroke:none
```
*Diagram: Tokenizer Selection and Execution Flow across Backends.*

### Key Components
- `Tiktoken`: Wraps `tiktoken-rs::CoreBPE` for fast BPE tokenization [crates/avante-tokenizers/src/lib.rs:9-25]().
- `HuggingFaceTokenizer`: Downloads and caches tokenizer definitions from HuggingFace Hub or arbitrary public URLs [crates/avante-tokenizers/src/lib.rs:27-80]().
- `from_pretrained`: Dynamically instantiates either `Tiktoken` or `HuggingFaceTokenizer` based on the model identifier [crates/avante-tokenizers/src/lib.rs:110-116]().
- `encode`: Returns token IDs, total token count, and character count [crates/avante-tokenizers/src/lib.rs:99-108]().

Sources: [crates/avante-tokenizers/src/lib.rs:1-196]()

---

## 4. `avante-repo-map`: Tree-Sitter Based Code Structure Mapping

The `avante-repo-map` crate parses source code across 16+ programming languages using `tree-sitter` and language-specific definition queries (`.scm` files) to extract classes, functions, enums, variables, and methods [crates/avante-repo-map/src/lib.rs:1-122](), [crates/avante-repo-map/Cargo.toml:14-36]().

### Supported Languages and Queries
Languages supported include Rust, Python, PHP, Java, JavaScript, TypeScript, Go, C, C++, Lua, Ruby, Zig, Scala, Swift, Elixir, and C# [crates/avante-repo-map/src/lib.rs:55-75](). Queries such as `C_QUERY` and `RUBY_QUERY` are embedded at compile time using `include_str!` [crates/avante-repo-map/src/lib.rs:77-92](), [crates/avante-repo-map/queries/tree-sitter-c-defs.scm:1-14](), [crates/avante-repo-map/queries/tree-sitter-ruby-defs.scm:1-26]().

Sources: [crates/avante-repo-map/src/lib.rs:1-122](), [crates/avante-repo-map/queries/tree-sitter-c-defs.scm:1-14](), [crates/avante-repo-map/queries/tree-sitter-ruby-defs.scm:1-26]()

---

## 5. `avante-html2md`: HTML-to-Markdown Conversion FFI

The `avante-html2md` crate provides web page fetching and HTML-to-Markdown conversion using `htmd` and a specialized git dependency on `html2md` [crates/avante-html2md/Cargo.toml:11-17]().

It is consumed on the Lua side via `lua/avante/html2md.lua`, which safely loads the dynamic library via `pcall(require, "avante_html2md")` and exposes `fetch_md(url)` [lua/avante/html2md.lua:1-34]().

Sources: [crates/avante-html2md/Cargo.toml:1-27](), [lua/avante/html2md.lua:1-34]()

---

## 6. Lua FFI Loading Architecture

All four native Rust crates compile into dynamic libraries (`.so`, `.dylib`, or `.dll` depending on the platform) placed in the plugin's runtime path. Lua modules load them dynamically with fallback handling so that the plugin can still function (with degraded performance or missing native capabilities) if compilation fails.

Sources: [lua/avante/html2md.lua:1-34](), [Cargo.toml:1-34]()

---

# Page: Python RAG Service

# Python RAG Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yaml](.github/workflows/pre-commit.yaml)
- [py/rag-service/Dockerfile](py/rag-service/Dockerfile)
- [py/rag-service/README.md](py/rag-service/README.md)
- [py/rag-service/gitconfig](py/rag-service/gitconfig)
- [py/rag-service/src/libs/db.py](py/rag-service/src/libs/db.py)
- [py/rag-service/src/main.py](py/rag-service/src/main.py)
- [py/rag-service/src/models/indexing_history.py](py/rag-service/src/models/indexing_history.py)
- [py/rag-service/src/providers/dashscope.py](py/rag-service/src/providers/dashscope.py)
- [py/rag-service/src/providers/factory.py](py/rag-service/src/providers/factory.py)
- [py/rag-service/src/providers/ollama.py](py/rag-service/src/providers/ollama.py)
- [py/rag-service/src/providers/openai.py](py/rag-service/src/providers/openai.py)
- [py/rag-service/src/providers/openai_like.py](py/rag-service/src/providers/openai_like.py)
- [py/rag-service/src/providers/openrouter.py](py/rag-service/src/providers/openrouter.py)
- [py/rag-service/src/service.py](py/rag-service/src/service.py)
- [py/rag-service/tests/test_cli.py](py/rag-service/tests/test_cli.py)
- [py/rag-service/tests/test_indexing_status.py](py/rag-service/tests/test_indexing_status.py)
- [py/rag-service/tests/test_retrieve.py](py/rag-service/tests/test_retrieve.py)
- [ruff.toml](ruff.toml)

</details>



## Purpose and Scope

The Python RAG service (`py/rag-service`) is an out-of-process FastAPI application that provides document indexing, vector embeddings, and semantic retrieval capabilities for `avante.nvim`. It integrates LlamaIndex, ChromaDB, and SQLite to manage local and remote codebases, tracking file changes via `watchdog` and exposing HTTP endpoints consumed by the Neovim plugin.

Sources: `py/rag-service/src/main.py:1-137` [py/rag-service/src/main.py:1-137](), `py/rag-service/src/service.py:1-62` [py/rag-service/src/service.py:1-62]()

---

## CLI Bootstrap and Configuration

The service entry point (`src/main.py`) handles command-line argument parsing before importing any heavy third-party dependencies such as PyTorch or LlamaIndex. This ensures quick startup times and lets CLI validation fail early without tracebacks [py/rag-service/tests/test_cli.py:28-40]().

`parse_cli_settings()` defines configuration options corresponding to environment variables and CLI flags:
- `--data-dir` / `DATA_DIR`: Controls the storage root (defaulting to `$XDG_STATE_HOME/avante-rag` or `~/.local/state/avante-rag`) [py/rag-service/src/main.py:20-28]().
- `--port`: Network port to listen on (default: `20250`) [py/rag-service/src/main.py:30-34]().
- `--embed-provider`, `--embed-endpoint`, `--embed-model`, `--embed-api-key`: Configures the embedding backend [py/rag-service/src/main.py:49-68]().
- `--llm-provider`, `--llm-endpoint`, `--llm-model`, `--llm-api-key`: Configures the language model backend [py/rag-service/src/main.py:75-93]().

```mermaid
graph TD
    A["CLIExecution"] --> B["parse_cli_settings"]
    B --> C{"serve?"}
    C -- "True" --> D["uvicorn.run"]
    C -- "False" --> E["initialize_app"]
    D --> F["create_app"]
    F --> E
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Application Bootstrap and Startup Flow*

Sources: `py/rag-service/src/main.py:14-137` [py/rag-service/src/main.py:14-137](), `py/rag-service/tests/test_cli.py:1-44` [py/rag-service/tests/test_cli.py:1-43]()

---

## Service Lifecycle, Watchers, and Database

The FastAPI application lifecycle is managed in `src/service.py` via the `lifespan` async context manager [py/rag-service/src/service.py:185-186](). When multiple workers spin up, `try_acquire_leadership()` attempts to acquire an exclusive file lock on `leader.lock` using `fcntl.flock` [py/rag-service/src/service.py:163-182](). Only the elected leader initializes active resources, starts file system watchers (`watchdog.observers.Observer`), and schedules background indexing tasks [py/rag-service/src/service.py:190-236]().

```mermaid
graph TD
    A["lifespan"] --> B["try_acquire_leadership"]
    B --> C{"Is Leader?"}
    C -- "Yes" --> D["resource_service.get_all_resources"]
    D --> E["FileSystemHandler"]
    D --> F["Observer.schedule"]
    D --> G["index_local_resource_async"]
    C -- "No" --> H["Skip Background Workers"]
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Leader Election and Resource Synchronization Lifecycle*

The SQLite database (`libs/db.py`) maintains two core tables: `indexing_history` and `resources` [py/rag-service/src/libs/db.py:9-37](). `init_db()` executes schema setup with indexes on URIs, content hashes, and document IDs [py/rag-service/src/libs/db.py:57-63]().

Sources: `py/rag-service/src/service.py:163-236` [py/rag-service/src/service.py:163-236](), `py/rag-service/src/libs/db.py:1-64` [py/rag-service/src/libs/db.py:1-63]()

---

## Model Providers

Model providers are initialized dynamically through factory modules. For example, `providers/openai_like.py` provides uniform wrappers (`initialize_embed_model` and `initialize_llm_model`) utilizing LlamaIndex's `OpenAILikeEmbedding` and `OpenAILike` classes [py/rag-service/src/providers/openai_like.py:11-70](). 

Supported providers across the service include OpenAI, DashScope, Ollama, OpenRouter, and general OpenAI-compatible endpoints [py/rag-service/src/main.py:17]().

Sources: `py/rag-service/src/providers/openai_like.py:1-70` [py/rag-service/src/providers/openai_like.py:1-70](), `py/rag-service/README.md:39-49` [py/rag-service/README.md:39-49]()

---

## Data Models and History

Indexing records are structured using Pydantic models in `src/models/indexing_history.py` [py/rag-service/src/models/indexing_history.py:1-19](). 

The `IndexingHistory` class defines fields for tracking document state:
- `id`: Primary key identifier [py/rag-service/src/models/indexing_history.py:12]()
- `uri`: Location of the indexed file [py/rag-service/src/models/indexing_history.py:13]()
- `content_hash`: MD5 hash for change detection [py/rag-service/src/models/indexing_history.py:14]()
- `status`: Current state (`indexing`, `completed`, `failed`) [py/rag-service/src/models/indexing_history.py:15]()
- `timestamp`: Record timestamp [py/rag-service/src/models/indexing_history.py:16]()
- `error_message`: Optional failure details [py/rag-service/src/models/indexing_history.py:17]()
- `document_id`: Associated vector store document ID [py/rag-service/src/models/indexing_history.py:18]()
- `metadata`: Additional JSON payload dictionary [py/rag-service/src/models/indexing_history.py:19]()

Sources: `py/rag-service/src/models/indexing_history.py:1-20` [py/rag-service/src/models/indexing_history.py:1-19]()

---

## Containerization and Deployment

The service is containerized via a multi-stage-friendly `Dockerfile` based on `python:3.14-slim-bookworm` [py/rag-service/Dockerfile:1-24](). It installs `uv` for fast dependency resolution and synchronization (`uv sync --system --frozen`), sets standard environment variables like `PYTHONPATH=/app/src`, and runs the service via the `rag-service` console script entry point [py/rag-service/Dockerfile:7-24]().

Sources: `py/rag-service/Dockerfile:1-25` [py/rag-service/Dockerfile:1-24]()

---

## Test Suite

The test suite in `py/rag-service/tests/` verifies API correctness, route serialization, and error translation without requiring live model provider connections:
- `test_cli.py`: Exercises argument parsing and CLI flags with site packages disabled (`-S`) [py/rag-service/tests/test_cli.py:11-40]().
- `test_retrieve.py`: Mocks query engines to test provider timeouts, ensuring LlamaIndex timeouts map correctly to HTTP 504 Gateway Timeout responses [py/rag-service/tests/test_retrieve.py:12-32]().
- `test_indexing_status.py`: Validates FastAPI response serialization for empty and populated indexing histories [py/rag-service/tests/test_indexing_status.py:12-40]().

Sources: `py/rag-service/tests/test_cli.py:1-44` [py/rag-service/tests/test_cli.py:1-43](), `py/rag-service/tests/test_retrieve.py:1-36` [py/rag-service/tests/test_retrieve.py:1-35](), `py/rag-service/tests/test_indexing_status.py:1-45` [py/rag-service/tests/test_indexing_status.py:1-44]()

---

# Page: RAG Client Integration

# RAG Client Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [lua/avante/rag_service.lua](lua/avante/rag_service.lua)
- [tests/nlua_helper.lua](tests/nlua_helper.lua)
- [tests/rag_service_port_spec.lua](tests/rag_service_port_spec.lua)
- [tests/rag_service_spec.lua](tests/rag_service_spec.lua)

</details>



## Purpose and Scope

The Retrieval-Augmented Generation (RAG) client integration module (`lua/avante/rag_service.lua`) manages the lifecycle, communication, and URI mapping for the out-of-process Python ChromaDB-based RAG server (`avante-rag-service`). This service runs in the background, scans project files, generates embeddings via configured LLM/embedding providers, and exposes retrieval endpoints to inject relevant project context into AI prompts [lua/avante/rag_service.lua:1-7]().

Sources: `lua/avante/rag_service.lua:1-7`

---

## Lifecycle Management & Initialization

The RAG service lifecycle is managed asynchronously within `lua/avante/rag_service.lua`. When enabled, Avante initializes the service on startup or project load, monitors its readiness via health checks, and registers the current project workspace.

### Service Initialization Flow

```mermaid
graph TD
    Start[""avante.rag_service.run_rag_service""] --> Schedule[""vim.schedule""]
    Schedule --> Launch[""M.launch_rag_service""]
    Launch --> Poll[""M.is_ready""]
    Poll -->|"Not Ready"| Wait[""vim.defer_fn add_resource_with_delay""]
    Wait --> Poll
    Poll -->|"Ready (HTTP 200)"| Index[""vim.defer_fn M.add_resource""]
    Index --> GetRoot[""Utils.get_project_root""]
    GetRoot --> FormatURI[""file:// URI Construction""]
    FormatURI --> SendAPI[""POST /api/v1/resources""]

    classDef default stroke:#000,fill:#fff;
```
Sources: `lua/avante/rag_service.lua:84-112`, `tests/rag_service_spec.lua:68-84`

The main lifecycle entry point is `M.run_rag_service()`, which schedules the launch procedure, polls `M.is_ready()` with exponential or deferred retry delays up to 15 minutes, and then calls `M.add_resource()` using a `file://` URI of the workspace root [lua/avante/rag_service.lua:84-112](). Health checks verify readiness by sending an HTTP request to the `/api/health` endpoint with a strict timeout limit [tests/rag_service_spec.lua:153-174]().

Sources: `lua/avante/rag_service.lua:84-112`, `tests/rag_service_spec.lua:68-84`, `tests/rag_service_spec.lua:153-174`

---

## Service Runners (Docker vs Native vs Custom)

Avante supports multiple runner backends for executing the RAG microservice. The runner type is determined by `M.get_rag_service_runner()`, defaulting to `"docker"` if unspecified [lua/avante/rag_service.lua:149]().

| Runner Type | Configuration Value | Behavior & Requirements |
| :--- | :--- | :--- |
| **Docker** | `"docker"` | Runs container image `quay.io/yetoneful/avante-rag-service` via Docker CLI. Mounts project paths and passes model configuration via container arguments [Makefile:27-28, lua/avante/rag_service.lua:16-31](). |
| **Native** | `"native"` | Expects the `avante-rag-service` binary to be present directly in the system `PATH` [lua/avante/rag_service.lua:37](). |
| **Custom Function** | `function(config)` | Accepts a user-defined Lua callback function that receives the merged `rag_service` table to launch the binary manually [lua/avante/rag_service.lua:39-54](). |

Model options, API keys, and environment variables are resolved via `model_options()`, ensuring required API keys are present in the environment before launching the service [lua/avante/rag_service.lua:154-162]().

Sources: `Makefile:27-28`, `lua/avante/rag_service.lua:16-54`, `lua/avante/rag_service.lua:149-162`

---

## URI Translation Mechanisms

Because the RAG service may execute inside a container (such as Docker) where file paths differ from the host operating system, `lua/avante/rag_service.lua` implements URI translation functions to safely map file paths between host environments and container volumes.

### URI Translation Architecture

```mermaid
graph TD
    HostURI[""Host URI: file:///home/user/project/file.txt""] --> ToContainer[""M.to_container_uri""]
    ToContainer --> ContainerURI[""Container URI: file:///host/project/file.txt""]
    ContainerURI --> ToLocal[""M.to_local_uri""]
    ToLocal --> HostURI

    classDef default stroke:#000,fill:#fff;
```
Sources: `lua/avante/rag_service.lua`, `tests/rag_service_spec.lua:86-100`

- `M.to_container_uri(uri)`: Translates a local host file URI into the corresponding container mount point (defaulting to `/host/...`) [tests/rag_service_spec.lua:86-94]().
- `M.to_local_uri(uri)`: Reverses the container URI back to the host filesystem URI format for Neovim buffer consumption [tests/rag_service_spec.lua:95-99]().

Sources: `lua/avante/rag_service.lua`, `tests/rag_service_spec.lua:86-100`

---

## Retrieval and Resource API

The client communicates with the RAG service via HTTP endpoints using `plenary.curl`. Helper functions query configuration details, validate ports, and execute retrievals.

### Key API Functions

- `M.get_rag_service_url()`: Retrieves `vim.g.avante.rag_service.url`, stripping trailing slashes and falling back to `http://localhost:20250` [lua/avante/rag_service.lua:114-120]().
- `M.get_rag_service_port()`: Parses the URL authority string, validates port boundaries (`1` to `65535`), and returns the numeric port (or standard `80`/`443` defaults based on scheme) [lua/avante/rag_service.lua:122-141]().
- `M.retrieve(uri, query, callback)`: Queries the RAG retrieval endpoint with the project resource URI and user prompt, handling transport and HTTP status errors gracefully [tests/rag_service_spec.lua:38-66]().

Sources: `lua/avante/rag_service.lua:114-141`, `tests/rag_service_spec.lua:38-66`, `tests/rag_service_spec.lua:102-180`

---

# Page: Build, CI and Contributing

# Build, CI and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [lua/avante/rag_service.lua](lua/avante/rag_service.lua)
- [release-please-config.json](release-please-config.json)

</details>



## Purpose and Scope

This page provides a high-level overview of the build tooling, CI/CD pipelines, automated testing, linting infrastructure, and contribution workflows used in `avante.nvim`. Development relies on a combination of GNU Make targets, Cargo workspaces for Rust native modules, Python environments for the RAG service, and GitHub Actions for continuous integration.

For granular technical documentation, see the respective child pages:
- [Build System and Packaging](#8.1)
- [CI Workflows and Release Process](#8.2)
- [Testing and Linting](#8.3)

Sources: [`Makefile` [Makefile:1-177]()], [`CONTRIBUTING.md` [CONTRIBUTING.md:1-102]()]

---

## 8.1 Build System and Packaging

The build system compiles native Rust FFI libraries (such as tokenizers, templates, repo-map parsers, and HTML-to-Markdown converters) and packages them alongside the Lua runtime. Core entry points include the root `Makefile`, platform-specific build scripts, and Nix configurations.

For complete details on Makefile targets, cross-compilation, Nix flakes, and LuaRocks specifications, see [Build System and Packaging](#8.1).

```mermaid
graph TD
    "Makefile" -->|"make all / targets"| "CargoBuild"
    subgraph Code Entity Space
        "CargoBuild"["cargo build --release -p avante-*"] -->|"Copies library"| "LuaRuntime"["lua/avante_*.so"]
        "NixFlake"["flake.nix / ragService"] -->|"Builds service"| "RagExecutable"["avante-rag-service"]
    end
```

Sources: [`Makefile` [Makefile:30-75]()], [`CONTRIBUTING.md` [CONTRIBUTING.md:7-18]()]

---

## 8.2 CI Workflows and Release Process

Continuous integration workflows on GitHub Actions ensure code quality by executing automated test suites, lint checks, Nix builds, and pre-commit hooks across multiple operating systems. Releases are automated using Release Please, which tracks conventional commits to bump versions across the Lua package, Rust crates, and manifest files.

For details on workflow definitions, action pinning via `ratchet`, and release automation, see [CI Workflows and Release Process](#8.2).

```mermaid
graph TD
    "ConventionalCommits" -->|"Merge to main"| "ReleasePlease"
    subgraph Code Entity Space
        "ReleasePlease"["release-please-config.json"] -->|"Updates version"| "VersionFile"["lua/avante/version.lua"]
        "ReleasePlease" -->|"Updates workspace"| "CargoToml"["Cargo.toml"]
        "GitHubActions" -->|"Triggers workflows"| "CIJobs"["rust.yaml / tests"]
    end
```

Sources: [`CONTRIBUTING.md` [CONTRIBUTING.md:89-102]()], [`release-please-config.json` [release-please-config.json:1-27]()]

---

## 8.3 Testing and Linting

Testing utilizes the `busted`/`nlua` test harness located in the `tests/` directory. Code style, formatting, and type safety are maintained through tools like `luacheck`, `stylua`, `cargo clippy`, `cargo fmt`, and Python typecheck scripts. Developers can run the complete verification suite locally using standard Makefile commands.

For details on test spec organization, linter configurations, and execution commands, see [Testing and Linting](#8.3).

```mermaid
graph TD
    "DeveloperCommand" -->|"make lint"| "LintSuite"
    subgraph Code Entity Space
        "LintSuite"["luacheck & stylua & clippy"] -->|"Validates"| "LuaAndRustFiles"["lua/ and src/"]
        "TestHarness"["make luatest"] -->|"Executes"| "BustedSpecs"["tests/"]
    end
```

Sources: [`Makefile` [Makefile:109-154]()], [`CONTRIBUTING.md` [CONTRIBUTING.md:77-88]()]

---

# Page: Build System and Packaging

# Build System and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [.github/workflows/luarocks.yml](.github/workflows/luarocks.yml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.luarc.json](.luarc.json)
- [Build.ps1](Build.ps1)
- [autoload/avante.vim](autoload/avante.vim)
- [avante.nvim-scm-1.rockspec](avante.nvim-scm-1.rockspec)
- [build.sh](build.sh)
- [crates/avante-repo-map/queries/tree-sitter-c-sharp-defs.scm](crates/avante-repo-map/queries/tree-sitter-c-sharp-defs.scm)
- [crates/avante-tokenizers/README.md](crates/avante-tokenizers/README.md)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [lua/avante_lib.lua](lua/avante_lib.lua)
- [luarc.json.template](luarc.json.template)
- [py/rag-service/pyproject.toml](py/rag-service/pyproject.toml)
- [py/rag-service/uv.lock](py/rag-service/uv.lock)
- [scripts/lua-typecheck.sh](scripts/lua-typecheck.sh)
- [scripts/setup-deps.sh](scripts/setup-deps.sh)

</details>



## Purpose and Scope
This page documents the build system, packaging scripts, and dependency management infrastructure of `avante.nvim`. It covers cross-platform native library compilation and distribution via `build.sh` and `Build.ps1`, reproducible builds using Nix (`flake.nix`), Lua package management via LuaRocks (`avante.nvim-scm-1.rockspec`), and automated workspace setup via `scripts/setup-deps.sh`.

---

## Native Library Build and Distribution Scripts

`avante.nvim` relies on several high-performance Rust crates (`avante-tokenizers`, `avante-templates`, `avante-repo-map`, `avante-html2md`) compiled into dynamic shared libraries (`.so`, `.dylib`, or `.dll`) loaded via Lua FFI. The build system handles this through platform-specific scripts: `build.sh` for Unix-like systems and `Build.ps1` for Windows.

### Build and Download Flow
When the plugin is loaded or when `:AvanteBuild` is invoked via `autoload/avante.vim` [autoload/avante.vim:1-4](), the system checks for existing prebuilt binaries matching the current operating system, CPU architecture, and Lua runtime (`luajit` or `lua54`). If the local build tag (`lua/.tag`) is out of date or missing, prebuilt binaries are fetched from GitHub Releases, or compiled locally using Cargo if requested.

```mermaid
graph TD
    Start["User/Plugin Boot"] --> CheckPlatform["Determine Platform & Arch uname/env"]
    CheckPlatform --> CheckTag["Read lua/.tag"]
    CheckTag --> Match{"Latest Tag == Built Tag?"}
    Match -->|Yes| UpToDate["Skip Download/Build"]
    Match -->|No| FetchOrBuild{"BuildFromSource?"}
    FetchOrBuild -->|No| Download["Download Asset from GitHub Releases"]
    FetchOrBuild -->|Yes| CargoBuild["cargo build --release --features=..."]
    Download --> Extract["Extract into lua/"]
    CargoBuild --> CopyLibs["Copy dynamic libs into lua/"]
    Extract --> SaveTag["Save Tag to lua/.tag"]
    CopyLibs --> SaveTag

    sub5["Sources"]
    style sub5 fill:none,stroke:none
    classDef src fill:none,stroke:none
    class Start,CheckPlatform,CheckTag,Match,UpToDate,FetchOrBuild,Download,CargoBuild,Extract,CopyLibs,SaveTag src
```
*Sources: [build.sh:23-106](), [Build.ps1:21-177](), [autoload/avante.vim:1-4]()*

- **Unix Build Script (`build.sh`)**: Detects `Linux` or `Darwin` systems [build.sh:23-33](), maps architectures (`x86_64`, `aarch64`) [build.sh:46-60](), queries remote Git tags [build.sh:72-78](), and pulls release archives using `curl` and `tar` [build.sh:97-102]().
- **Windows Build Script (`Build.ps1`)**: Powershell script that checks for GitHub CLI authentication [Build.ps1:43-50](), downloads assets via `gh release download` or REST API [Build.ps1:73-91](), and compiles via Cargo if `-BuildFromSource true` is specified [Build.ps1:21-37]().

Sources: [build.sh:1-106](), [Build.ps1:1-182](), [autoload/avante.vim:1-4]()

---

## Nix Packaging and Development Flake

The repository includes a comprehensive `flake.nix` that provides reproducible packages, development shells, and container environments using Nix and `uv2nix` for the Python RAG service.

### Flake Architecture

```mermaid
graph TD
    NixPkgs["nixpkgs (nixos-unstable)"] --> FlakeRoot["flake.nix outputs"]
    FlakeRoot --> RustPkgs["rustPlatform.buildRustPackage for Rust Crates"]
    FlakeRoot --> RagPython["uv2nix workspace.loadWorkspace py/rag-service"]
    FlakeRoot --> VimPlugin["vimUtils.buildVimPlugin avante.nvim"]

    RustPkgs --> Libs["avante-html2md, avante-repo-map, avante-templates, avante-tokenizers"]
    RagPython --> RagEnv["rag-service Python VirtualEnv FastAPI"]
    VimPlugin --> PluginFiles["lua/, plugin/, ftplugin/, doc/"]

    sub6["Sources"]
    style sub6 fill:none,stroke:none
    classDef src fill:none,stroke:none
    class NixPkgs,FlakeRoot,RustPkgs,RagPython,VimPlugin,Libs,RagEnv,PluginFiles src
```
*Sources: [flake.nix:9-194]()*, [flake.lock:1-99]()*

- **Crates Packaging**: Iterates over `rustLibraryNames` (`avante-html2md`, `avante-repo-map`, `avante-templates`, `avante-tokenizers`) and builds them via `rustPlatform.buildRustPackage` [flake.nix:47-138]().
- **Python RAG Service**: Uses `uv2nix` to load `py/rag-service/pyproject.toml`, resolving dependencies with Python 3.14 and generating a standalone virtual environment wrapper (`rag-service-env`) [flake.nix:56-159]().
- **Vim Plugin Packaging**: Wraps the Lua source files and registers required optional dependencies like `mega.cmdparse` and `mega.logging` [flake.nix:162-190]().

Sources: [flake.nix:1-194](), [flake.lock:1-99]()

---

## LuaRocks Packaging and Rockspec

Distribution via LuaRocks is managed through `avante.nvim-scm-1.rockspec` and GitHub Actions workflows.

### Rockspec Configuration
The rockspec defines package metadata, build type (`builtin`), and runtime dependencies [avante.nvim-scm-1.rockspec:10-43]():

| Dependency Type | Packages |
|----------------|----------|
| **Runtime Dependencies** | `lua == 5.1`, `luarocks >= 3.11.1`, `plenary.nvim`, `nui.nvim`, `mega.cmdparse` [avante.nvim-scm-1.rockspec:12-18]() |
| **Test Dependencies** | `busted` [avante.nvim-scm-1.rockspec:20]() |
| **Copy Directories** | `autoload`, `doc`, `ftplugin`, `plugin` [avante.nvim-scm-1.rockspec:42]() |

### Release Automation
Releases are automatically synchronized to LuaRocks using the `luarocks-tag-release` GitHub Action whenever a new git tag or release is pushed [./github/workflows/luarocks.yml:1-29]().

Sources: [avante.nvim-scm-1.rockspec:1-52](), [.github/workflows/luarocks.yml:1-28]()

---

## Environment Setup and Development Tooling

To streamline local testing, type checking, and language server configuration, `scripts/setup-deps.sh` automates the installation of test environments and development tooling.

```mermaid
graph TD
    SetupScript["scripts/setup-deps.sh"] --> CheckDeps["Verify luarocks & jq"]
    SetupScript --> InstallRockspec["luarocks make --only-deps avante.nvim-scm-1.rockspec"]
    SetupScript --> InstallOptional["Install Optional Deps: snacks, telescope, nvim-cmp, fzf-lua, copilot, lazy"]
    SetupScript --> InstallLuals["Download LuaLS v3.18.2 for platform"]
    SetupScript --> InstallNvim["Download Neovim Runtime v0.12.0"]
    SetupScript --> GenLuarc["Generate .luarc.json via luarc.json.template"]

    sub7["Sources"]
    style sub7 fill:none,stroke:none
    classDef src fill:none,stroke:none
    class SetupScript,CheckDeps,InstallRockspec,InstallOptional,InstallLuals,InstallNvim,GenLuarc src
```
*Sources: [scripts/setup-deps.sh:38-183]()*

- **Dependency Tree Construction**: Installs all rockspec and optional type-checking dependencies into `./target/tests/deps` using `luarocks` [scripts/setup-deps.sh:38-51]().
- **LuaLS Provisioning**: Automatically downloads and unpacks the correct precompiled binary of `lua-language-server` (`v3.18.2`) for the host platform [scripts/setup-deps.sh:53-115]().
- **Neovim Runtime**: Fetches official Neovim releases from GitHub API to extract runtime syntax and API definitions for type checking [scripts/setup-deps.sh:117-171]().
- **Config Generation**: Merges template paths with installed dependency locations to produce `.luarc.json` [scripts/setup-deps.sh:173-183](), [.luarc.json:1-21]().

Sources: [scripts/setup-deps.sh:1-230](), [.luarc.json:1-21](), [luarc.json.template:1-1]()

---

# Page: CI Workflows and Release Process

# CI Workflows and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/build/action.yaml](.github/actions/build/action.yaml)
- [.github/labeler.yml](.github/labeler.yml)
- [.github/workflows/labeler.yaml](.github/workflows/labeler.yaml)
- [.github/workflows/nix-build.yaml](.github/workflows/nix-build.yaml)
- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [.github/workflows/vimdoc.yaml](.github/workflows/vimdoc.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [contrib/init.lua](contrib/init.lua)
- [lua/avante/version.lua](lua/avante/version.lua)
- [py/rag-service/src/services/indexing_history.py](py/rag-service/src/services/indexing_history.py)
- [scripts/build-in-container.sh](scripts/build-in-container.sh)

</details>



## Purpose and Scope

This page documents the continuous integration (CI) pipelines, automated validation checks, build procedures, code quality enforcement tools, and version release processes for `avante.nvim`. It covers GitHub Actions workflows, reusable composite build actions, Nix flake integration, documentation validation, pre-commit hooks, and the `release-please` versioning lifecycle.

---

## 1. CI Workflows and Test Pipelines

The primary continuous integration pipeline is defined in `.github/workflows/tests.yaml` [.github/workflows/tests.yaml:1-72](). It triggers on pushes and pull requests to the `main` branch when Lua files, GitHub workflows, or build scripts change [.github/workflows/tests.yaml:3-18](). 

The workflow consists of two main parallel jobs:
1. `run_tests`: Executes unit tests, luamake/busted tests, and Lua typechecking across Ubuntu and macOS runners [.github/workflows/tests.yaml:21-53]().
2. `build-libraries`: Compiles the native Rust components (`avante-tokenizers`, `avante-templates`, `avante-repo-map`, `avante-html2md`) across Linux, macOS, and Windows matrix configurations [.github/workflows/tests.yaml:54-72]().

The build process is encapsulated in a reusable composite action located at `.github/actions/build/action.yaml` [.github/actions/build/action.yaml:1-108](). This composite action handles platform identification, Rust toolchain setup via `dtolnay/rust-toolchain`, dependency caching via `Swatinem/rust-cache`, and Nix environment initialization [.github/actions/build/action.yaml:25-54]().

```mermaid
graph TD
    A["GitHub Event: Push / PR"] --> B["tests.yaml Workflow"]
    B --> C["run_tests Job"]
    B --> D["build-libraries Job"]
    
    subgraph "run_tests"
        C --> C1["Install Nix & setup-deps"]
        C1 --> C2["Execute make luatest"]
        C2 --> C3["Execute make lua-typecheck"]
    end

    subgraph "build-libraries"
        D --> D1[".github/actions/build/action.yaml"]
        D1 --> D2["Identify Platform (linux/darwin/windows)"]
        D2 --> D3["Setup Rust Toolchain & Swatinem/rust-cache"]
        D3 --> D4["Run AvanteBuild via Neovim"]
        D4 --> D5["Archive .so / .dll Binaries"]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
    class A,B,C,D,C1,C2,C3,D1,D2,D3,D4,D5 default;
```
*Sources: [.github/workflows/tests.yaml:1-72](), [.github/actions/build/action.yaml:1-108]()*

---

## 2. Specialized CI Pipelines

In addition to core unit tests and binary builds, specialized workflows run on every pull request and push to maintain repository health, documentation parity, and issue organization.

### Nix Builds and Cachix Integration
Defined in [.github/workflows/nix-build.yaml:1-60](), the `nix-build` workflow ensures that all Nix flake outputs (packages and development shells) compile successfully on Linux [,.github/workflows/nix-build.yaml:14-29](). It integrates with Cachix via `cachix/cachix-action` to cache build closures and speed up subsequent evaluations [.github/workflows/nix-build.yaml:41-46]().

### Vimdoc Generation Checks
The `Vimdoc` workflow (`.github/workflows/vimdoc.yaml`) ensures that Neovim help documentation is automatically synchronized with docstrings in Lua source files [.github/workflows/vimdoc.yaml:1-40](). 
- It initializes the Nix environment and runs `make docgen` [.github/workflows/vimdoc.yaml:31-32]().
- It checks `git diff` against `doc/avante.txt` [.github/workflows/vimdoc.yaml:34-40](). If modifications are missing, it fails the build with an error instructing the developer to run `make docgen` [.github/workflows/vimdoc.yaml:36-39]().

### Automated PR Labeler
Pull requests are automatically categorized using GitHub Actions labeler (`.github/workflows/labeler.yaml`) driven by `.github/labeler.yml` [.github/labeler.yml:1-45](). File path changes in provider modules automatically assign corresponding labels, such as `provider: openai`, `provider: claude`, or `provider: bedrock` [.github/labeler.yml:5-42]().

```mermaid
graph TD
    PR["Pull Request Event"] --> L["labeler.yaml Workflow"]
    L --> LA["actions/labeler@v6"]
    LA --> LB[".github/labeler.yml Rules"]
    LB --> LC["Apply Provider Labels e.g., 'provider: openai'"]

    Doc["Lua Source / Makefile / doc/avante.txt Edit"] --> V["vimdoc.yaml Workflow"]
    V --> V1["nix develop .#ci --command make docgen"]
    V1 --> V2["Check git diff doc/avante.txt"]
    V2 -->|Modified| V3["Fail: Documentation Out of Date"]
    V2 -->|Clean| V4["Pass"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
    class PR,L,LA,LB,LC,Doc,V,V1,V2,V3,V4 default;
```
*Sources: [.github/workflows/vimdoc.yaml:1-40](), [.github/workflows/labeler.yaml:1-18](), [.github/labeler.yml:1-46]*

---

## 3. Pre-commit Quality Gates

Local development and pre-commit hooks are governed by `.pre-commit-config.yaml` [.pre-commit-config.yaml:1-46](). This configuration enforces rigorous formatting, linting, and type safety standards across Lua, Python, Rust, and YAML files.

| Tool | Hook ID / Source | Target Files | Description |
| :--- | :--- | :--- | :--- |
| **Pre-commit Hooks** | `check-yaml`, `end-of-file-fixer`, `trailing-whitespace` [.pre-commit-config.yaml:7-9]() | General | Basic syntax and whitespace hygiene |
| **StyLua** | `stylua-system` [.pre-commit-config.yaml:17]() | `\.lua$` [.pre-commit-config.yaml:18]() | Enforces Lua formatting guidelines |
| **Luacheck** | `luacheck` [.pre-commit-config.yaml:22]() | Lua files [.pre-commit-config.yaml:19-22]() | Static analysis and global variable checks |
| **Rustfmt & Cargo Check** | `fmt`, `cargo-check` [.pre-commit-config.yaml:26-28]() | `\.rs$` [.pre-commit-config.yaml:27,30]() | Formats Rust code and runs cargo check with `luajit` feature [.pre-commit-config.yaml:29]() |
| **Ruff** | `ruff`, `ruff-format` [.pre-commit-config.yaml:35,39]() | Python files (`py/rag-service`) | Lints and formats Python RAG service code |
| **Pyright** | `pyright` [.pre-commit-config.yaml:43]() | Python files | Static type checking for Python RAG service |

*Sources: [.pre-commit-config.yaml:1-47]*

---

## 4. Release Process and Versioning

`avante.nvim` uses **Release Please** for automated version management and changelog generation. 

### Version Sources and Manifests
Version numbers are centralized and tracked across release metadata files:
- Version constant: `lua/avante/version.lua` (tagged with `# x-release-please-version`) [lua/avante/version.lua:1]()
- Release manifest: `.release-please-manifest.json` [.release-please-manifest.json:1-3]()
- Changelog: `CHANGELOG.md` [CHANGELOG.md:1-63]()

```mermaid
graph TD
    RP["release-please PR / Merge"] --> VLua["lua/avante/version.lua"]
    RP --> RPM[" .release-please-manifest.json"]
    RP --> CL["CHANGELOG.md"]
    
    VLua --> Tag["Git Tag vX.Y.Z"]
    RPM --> Tag
    CL --> Tag
    Tag --> GHRelease["GitHub Release & Asset Upload"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
    class RP,VLua,RPM,CL,Tag,GHRelease default;
```
*Sources: [lua/avante/version.lua:1](), [.release-please-manifest.json:1-3](), [CHANGELOG.md:1-10]*

When changes merge into `main`, release-please updates the version in `lua/avante/version.lua` [lua/avante/version.lua:1]() and `.release-please-manifest.json` [.release-please-manifest.json:1-3](), updates `CHANGELOG.md` [CHANGELOG.md:1-10](), and creates a GitHub release containing the compiled native libraries (.so and .dll archives).

*Sources: [lua/avante/version.lua:1](), [.release-please-manifest.json:1-3](), [CHANGELOG.md:1-64]*

---

# Page: Testing and Linting

# Testing and Linting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.busted](.busted)
- [.editorconfig](.editorconfig)
- [.luacheckrc](.luacheckrc)
- [LICENSE](LICENSE)
- [lua/avante/utils/platform.lua](lua/avante/utils/platform.lua)
- [lua/avante/utils/test.lua](lua/avante/utils/test.lua)
- [pyrightconfig.json](pyrightconfig.json)
- [scripts/run-luatest.sh](scripts/run-luatest.sh)
- [stylua.toml](stylua.toml)
- [tests/data/bedrock_response_stream.bin](tests/data/bedrock_response_stream.bin)
- [tests/data/bedrock_response_stream_with_exception.bin](tests/data/bedrock_response_stream_with_exception.bin)
- [tests/llm_spec.lua](tests/llm_spec.lua)
- [tests/providers/claude_spec.lua](tests/providers/claude_spec.lua)
- [tests/providers/watsonx_code_assistant_spec.lua](tests/providers/watsonx_code_assistant_spec.lua)
- [tests/template_paths_spec.lua](tests/template_paths_spec.lua)
- [tests/utils/file_spec.lua](tests/utils/file_spec.lua)

</details>



## Purpose and Scope
This page details the testing infrastructure, specification organization, static analysis, formatting, and type-checking configurations used across the `avante.nvim` codebase. It covers the `busted` and `nlua` test harness, test runner scripts, unit test patterns (including mocking and path containment checks), Lua code styling and linting rules via `stylua` and `luacheck`, and Python static analysis configurations via `pyright`.

---

## 1. Test Harness and Execution Architecture (`busted`/`nlua`)

The test suite relies on `busted` as the primary BDD-style testing framework executed within a headless Neovim environment using `nlua`. The test harness is orchestrated by the `scripts/run-luatest.sh` shell script.

The execution flow initializes isolated XDG environment variables (`XDG_CONFIG_HOME`, `XDG_DATA_HOME`, `XDG_STATE_HOME`, `XDG_CACHE_HOME`) to prevent pollution of the host Neovim state during test runs [scripts/run-luatest.sh:31-43](). Before executing specifications, `check_tools` verifies the presence of required system dependencies including `ripgrep` (`rg`), `silversearcher-ag` (`ag`), `nlua`, and `busted` [scripts/run-luatest.sh:11-28]().

```mermaid
graph TD
    A["MainEntrypoint" --> B[check_tools]]
    B --> C["VerifyRipgrep (rg)"]
    B --> D["VerifyAg (ag)"]
    B --> E["VerifyNlua (nlua)"]
    B --> F["VerifyBusted (busted)"]
    B --> G["RunTests"]
    G --> H["SetupXDGDirectories"]
    H --> I["ExecuteBustedRunner"]
    
    subD1["scripts/run-luatest.sh"]
    style subD1 fill:none,stroke:none
```

### Test Execution Pipeline
1. **Tool Verification**: Ensures all runtime binaries are accessible in the execution `PATH` [scripts/run-luatest.sh:11-28]().
2. **Environment Isolation**: Creates temporary config, data, state, and cache directories under `target/tests/nvim` [scripts/run-luatest.sh:4-32]().
3. **Spec Discovery**: Scans target test roots (defaulting to `tests/`) and runs `busted` [scripts/run-luatest.sh:30-43]().

Sources: [scripts/run-luatest.sh:1-50]()

---

## 2. Specification Organization and Test Suites

Specifications are located within the `tests/` directory and are mapped directly to functional modules of the plugin. Common test helper routines are provided under `lua/avante/utils/test.lua` to read fixtures and handle state setup [lua/avante/utils/test.lua:1-15]().

### Key Specification Files
- **LLM Prompt Generation**: `tests/llm_spec.lua` exercises prompt construction, instruction file inclusion, and tool mapping [tests/llm_spec.lua:1-208]().
- **Template Security & Containment**: `tests/template_paths_spec.lua` validates prompt template inclusion containment, rejecting path traversal attempts and symlinks outside the project boundary [tests/template_paths_spec.lua:1-64]().
- **File Utilities**: `tests/utils/file_spec.lua` tests file reading behavior, caching mechanisms, existence checks, and integration with `nvim-web-devicons` or `mini.icons` [tests/utils/file_spec.lua:1-146]().
- **Provider Implementations**: `tests/providers/claude_spec.lua` and `tests/providers/watsonx_code_assistant_spec.lua` validate provider configuration, PKCE flows, token storage, and message parsing [tests/providers/claude_spec.lua:1-191](), [tests/providers/watsonx_code_assistant_spec.lua:1-67]().

```mermaid
graph TD
    NL_LLM["LLM Prompt Generation Suite"] --> CE_LLM[tests/llm_spec.lua]
    NL_Template["Template Path Containment Suite"] --> CE_Template[tests/template_paths_spec.lua]
    NL_FileUtil["File Utility & Caching Suite"] --> CE_File[tests/utils/file_spec.lua]
    NL_Claude["Claude Provider PKCE/Token Suite"] --> CE_Claude[tests/providers/claude_spec.lua]
    NL_WatsonX["WatsonX Message Parser Suite"] --> CE_WatsonX[tests/providers/watsonx_code_assistant_spec.lua]
    NL_TestHelper["Test Helper Module"] --> CE_Helper[lua/avante/utils/test.lua]

    subD2["Specification Organization Map"]
    style subD2 fill:none,stroke:none
```

Sources: [tests/llm_spec.lua:1-208](), [tests/template_paths_spec.lua:1-64](), [tests/utils/file_spec.lua:1-146](), [tests/providers/claude_spec.lua:1-191](), [tests/providers/watsonx_code_assistant_spec.lua:1-67](), [lua/avante/utils/test.lua:1-15]()

---

## 3. Static Analysis and Formatting Toolchain (`luacheck`, `stylua`)

### Lua Linting (`.luacheckrc`)
Static analysis for Lua source files is configured via `.luacheckrc`. The linter enables local caching (`cache = true`) and defines a set of global read objects injected by the Neovim runtime and companion plugins (`vim`, `Snacks`) [.luacheckrc:1-20]().

Specific warning codes are ignored to align with Neovim plugin idioms:
- `'211'`: Unused local variable
- `'212'`: Unused argument (allowing standard callback signatures like `_arg_name`) [.luacheckrc:5-14]()
- `'411'`, `'412'`: Redefining local variables or arguments [.luacheckrc:9-10]()
- `'422'`, `'431'`: Shadowing arguments and variables [.luacheckrc:11-12]()
- `'122'`: Indirectly setting a readonly global [.luacheckrc:13-13]()
- `'631'`: Line length limits (handled by `stylua`) [.luacheckrc:7-7]()

### Code Formatting (`stylua.toml`)
Code formatting is enforced using `stylua` with settings tailored for Lua 5.2 syntax compatibility, 2-space indentation, and a maximum column width of 119 characters [stylua.toml:1-7](). Double quotes are preferred for string literals (`quote_style = "AutoPreferDouble"`), and simple statements collapse automatically [stylua.toml:6-7]().

Sources: [.luacheckrc:1-20](), [stylua.toml:1-7]()

---

## 4. Python Type Checking and Linting (`pyright`, `ruff`)

The RAG service and out-of-process Python components are verified using `pyright` in strict mode.

### Type Checking Configuration (`pyrightconfig.json`)
The `pyrightconfig.json` file configures static analysis for Python 3.13 [pyrightconfig.json:1-28](). Key parameters include:
- **Scope**: Includes root directories while excluding test caches, virtual environments, node modules, build artifacts, and the `target` directory [pyrightconfig.json:2-12]().
- **Constants**: Defines a global debug constant `DEBUG: true` [pyrightconfig.json:13-15]().
- **Virtual Environment**: Points to the local virtual environment located at `.venv` [pyrightconfig.json:16-17]().
- **Strictness**: `typeCheckingMode` is set to `strict`, with explicit overrides relaxing checks for unknown member/parameter/variable types, missing type stubs, private usage, and untyped function decorators to accommodate dynamic dependencies [pyrightconfig.json:19-27]().

Sources: [pyrightconfig.json:1-28]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/avante.txt](doc/avante.txt)
- [lua/avante/commands.lua](lua/avante/commands.lua)
- [lua/avante/config.lua](lua/avante/config.lua)
- [lua/avante/providers/bedrock.lua](lua/avante/providers/bedrock.lua)
- [lua/avante/types.lua](lua/avante/types.lua)
- [plugin/avante.lua](plugin/avante.lua)

</details>



## Purpose and Scope

This page provides precise technical definitions, architectural context, and code pointers for core terms, abstractions, and features specific to `avante.nvim`. It bridges high-level user concepts (Natural Language Space) with their underlying implementation components (Code Entity Space).

---

## Core Architectural and Runtime Terms

### Agent Client Protocol (ACP)
A JSON-RPC-based protocol and integration layer allowing `avante.nvim` to communicate with external coding agent CLIs (such as `gemini`, `codex-acp`, `claude-code`, or `kimi`). ACP abstracts session management, tool execution, and message replays, enabling external agent runtimes to drive the Neovim editing experience.
- Configuration table: [lua/avante/config.lua:133-151]()
- User commands: [doc/avante.txt:103-110]()

Sources: [lua/avante/config.lua:133-151](), [doc/avante.txt:103-110]()

### Agentic vs Legacy Mode
- **Agentic Mode**: Operates with autonomous tool-use capabilities (`lua/avante/config.lua:42`), allowing the LLM to inspect files, execute shell commands via `avante.tools.bash`, perform searches, and iteratively resolve tasks.
- **Legacy Mode**: A direct request-response chat or code generation mode without autonomous tool execution loops.

Sources: [lua/avante/config.lua:42](), [README.md:14-16]()

### Dual Boost
An advanced prompt and generation pipeline option that coordinates multiple inference passes or context augmentations to improve response quality and reasoning depth.

Sources: [lua/avante/config.lua:45-53]()

### Fast Apply
A specialized code-application mechanism optimized for speed, leveraging smaller or dedicated patch models (such as Morph) to ingest LLM-generated diffs and apply them directly to source buffers with minimal overhead.
- Configuration: [lua/avante/config.lua:107-122]()
- Behavior flag: [lua/avante/config.lua:114]()

Sources: [lua/avante/config.lua:107-122]()

### Memory Compaction
An automated history-management routine that summarizes or prunes older chat turns when token counts approach model limits, passing truncated messages via `pending_compaction_history_messages` in prompt options.
- Type definition: [lua/avante/types.lua:117](), [lua/avante/types.lua:136]()

Sources: [lua/avante/types.lua:117-136]()

### Mentions
Inline file, symbol, or buffer references invoked via completion sources (e.g., `@file`, `@code`) that inject specific contextual scopes into user prompts.
- Integration: [doc/avante.txt:35]()

Sources: [doc/avante.txt:35]()

### Provider Functor
A modular Lua table abstraction implementing standardized request parsing, payload building, message transformation, and stream handling (`parse_curl_args`, `parse_response`, `transform_tool`) for each supported LLM backend.
- Bedrock implementation example: [lua/avante/providers/bedrock.lua:34-36]()
- Type contracts: [lua/avante/types.lua:74-80]()

Sources: [lua/avante/providers/bedrock.lua:34-36](), [lua/avante/types.lua:74-80]()

### RAG Service
An optional, out-of-process Python FastAPI and ChromaDB microservice that indexes project files and provides semantic retrieval (`retrieve()`) to ground LLM queries in codebase context.
- Management commands: [doc/avante.txt:36](), [lua/avante/commands.lua:8-20]()
- Client lifecycle: [lua/avante/rag_service.lua:1-150]() *(implied)*

Sources: [doc/avante.txt:36](), [lua/avante/commands.lua:8-20]()

### Repo Map
A compact structural representation of the repository generated using Tree-sitter queries via the `avante-repo-map` Rust crate, providing the LLM with an overview of symbols, classes, and function signatures.
- Command: [lua/avante/commands.lua:90-93]()

Sources: [lua/avante/commands.lua:90-93]()

### Selector Providers
Unified UI abstraction adapters that route picker operations (such as model selection or file picking) to native Neovim UI or external fuzzy finders (`native`, `telescope`, `fzf_lua`, `snacks`, `mini_pick`).
- Configuration options: [lua/avante/config.lua:93-104]()
- Selector implementation: [plugin/avante.lua:175-181]()

Sources: [lua/avante/config.lua:93-104](), [plugin/avante.lua:175-181]()

### Shortcuts
Predefined key combinations or quick-action triggers designed to streamline repetitive interactions within sidebar and inline workflows.

Sources: [doc/avante.txt:34]()

### Sidebar Containers
The primary layout window (`lua/avante/sidebar.lua`) hosting the interactive chat session, message history rendering pipeline, tool logs, state spinners, and code block application triggers.
- Documentation: [doc/avante.txt:33]()

Sources: [doc/avante.txt:33]()

### Slash Commands
Commands prefixed with `/` entered directly into the chat input buffer to perform control actions (e.g., clearing history, switching states, or managing sessions).
- Documentation: [doc/avante.txt:34]()

Sources: [doc/avante.txt:34]()

### Tool Use
The capability of an LLM agent to autonomously request, inspect, and execute discrete capabilities—such as file reading/writing, shell execution (`avante.tools.bash`), search, and diagnostics retrieval—during an agentic loop.
- Configuration: [lua/avante/config.lua:206]()
- Types: [lua/avante/types.lua:124-130]()

Sources: [lua/avante/config.lua:206](), [lua/avante/types.lua:124-130]()

### Zen Mode
A specialized execution environment that launches `avante.nvim` via an external wrapper script (`./contrib/avante`) to present a standalone TUI Coding Agent CLI interface backed entirely by Neovim's editing engine and plugin ecosystem.
- Description: [doc/avante.txt:84-88]()
- Script path: [README.md:66]()

Sources: [README.md:66](), [doc/avante.txt:84-88]()

---

## System-to-Code Mapping Diagrams

### Diagram 1: Execution, Providers, and Protocol Mapping
Bridging high-level runtime concepts to their respective Lua modules and configuration tables.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Agent_Client_Protocol"]
        B["Provider_Functor"]
        C["Fast_Apply"]
        D["Zen_Mode"]
    end

    subgraph "Code_Entity_Space"
        E["Config.acp_providers lua/avante/config.lua"]
        F["AvanteBedrockProviderFunctor lua/avante/providers/bedrock.lua"]
        G["Config.behaviour.enable_fastapply lua/avante/config.lua"]
        H["contrib/avante script"]
    end

    A ==> E
    B ==> F
    C ==> G
    D ==> H

    classDef default stroke:#000,fill:#fff;
```

Sources: [lua/avante/config.lua:107-151](), [lua/avante/providers/bedrock.lua:34-36](), [README.md:66]()

### Diagram 2: Context, Retrieval, and UI Abstraction Mapping
Bridging retrieval mechanisms and interface components to their implementing functions and modules.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        I["RAG_Service"]
        J["Repo_Map"]
        K["Selector_Providers"]
        L["Sidebar_Containers"]
    end

    subgraph "Code_Entity_Space"
        M["rag_service.retrieve lua/avante/rag_service.lua"]
        N["AvanteShowRepoMap lua/avante/commands.lua"]
        O["Config.selector.provider lua/avante/config.lua"]
        P["AvanteToggle lua/avante/commands.lua"]
    end

    I ==> M
    J ==> N
    K ==> O
    L ==> P

    classDef default stroke:#000,fill:#fff;
```

Sources: [lua/avante/config.lua:93-104](), [lua/avante/commands.lua:8-20](), [lua/avante/commands.lua:90-97]()