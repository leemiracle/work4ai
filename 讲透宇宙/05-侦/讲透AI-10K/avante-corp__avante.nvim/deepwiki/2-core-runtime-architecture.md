<!-- source: DeepWiki mcp.deepwiki.com · repo avante-corp/avante.nvim · page 2 Core Runtime Architecture · fetched 2026-11-19 -->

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

