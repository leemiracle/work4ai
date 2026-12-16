<!-- source: DeepWiki mcp.deepwiki.com · repo avante-corp/avante.nvim · page 9 Glossary · fetched 2026-11-19 -->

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