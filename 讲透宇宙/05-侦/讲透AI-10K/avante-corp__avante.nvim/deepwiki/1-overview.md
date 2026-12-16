<!-- source: DeepWiki mcp.deepwiki.com · repo avante-corp/avante.nvim · page 1 Overview · fetched 2026-11-19 -->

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

