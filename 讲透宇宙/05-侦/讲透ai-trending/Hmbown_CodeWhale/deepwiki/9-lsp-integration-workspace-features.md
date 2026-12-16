<!-- source: DeepWiki mcp.deepwiki.com · repo Hmbown/CodeWhale · page 9 LSP Integration & Workspace Features · fetched 2026-11-19 -->

# LSP Integration & Workspace Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/lsp/client.rs](crates/tui/src/lsp/client.rs)
- [crates/tui/src/lsp/diagnostics.rs](crates/tui/src/lsp/diagnostics.rs)
- [crates/tui/src/lsp/mod.rs](crates/tui/src/lsp/mod.rs)
- [crates/tui/src/lsp/registry.rs](crates/tui/src/lsp/registry.rs)

</details>



CodeWhale bridges the gap between a chat-based assistant and a professional IDE by integrating Language Server Protocol (LSP) diagnostics and a repo-aware workspace management system. This ensures the assistant is aware of real-time compiler errors and can efficiently navigate large codebases through high-signal context extraction.

### Architecture Overview

The integration operates across two primary axes: **Diagnostic Feedback** (LSP) and **Context Management** (Working Set). When the assistant edits a file, the system automatically triggers LSP checks and injects any resulting errors back into the conversation. Simultaneously, the workspace system tracks "frecency" (frequency + recency) of file access to provide high-signal context for completions and pickers.

### Diagnostic & Workspace Flow
The following diagram illustrates how user actions and tool executions interact with the workspace and LSP subsystems to provide a closed-loop feedback cycle.

**Workspace & LSP Feedback Loop**
```mermaid
graph TD
    subgraph "Natural Language Space (TUI)"
        User["User Input (@mention)"]
        Composer["ComposerWidget"]
    end

    subgraph "Code Entity Space (Core/Engine)"
        Engine["Engine::handle_deepseek_turn"]
        LspHooks["lsp_hooks::run_post_edit_lsp_hook"]
        LspManager["LspManager"]
        Workspace["Workspace (struct)"]
        WorkingSet["WorkingSet (struct)"]
    end

    User -->|Autocomplete| Workspace
    Workspace -->|Frecency Rank| Composer
    Composer -->|Tool Call| Engine
    Engine -->|edit_file / apply_patch| LspHooks
    LspHooks -->|diagnostics_for| LspManager
    LspManager -->|Synthetic Message| Engine
    Engine -->|Feedback| User
```
Sources: [crates/tui/src/lsp/mod.rs:127-143](), [crates/tui/src/lsp/mod.rs:17-25](), [crates/tui/src/lsp/mod.rs:1-8]()

---

## LSP Diagnostics Integration

CodeWhale integrates with standard Language Servers (e.g., `rust-analyzer`, `pyright`, `gopls`, `clangd`, `typescript-language-server`, `jdtls`, `vue-language-server`, `intelephense`) via JSON-RPC over stdio [crates/tui/src/lsp/registry.rs:98-112](). This integration is primarily used for **Post-Edit Validation**.

*   **LspManager:** Manages the lifecycle of language-specific `LspTransport` instances [crates/tui/src/lsp/mod.rs:127-143](). It spawns servers lazily and handles the `initialize` handshake [crates/tui/src/lsp/client.rs:149-168]().
*   **Post-Edit Diagnostics:** After tools like `edit_file`, `write_file`, or `apply_patch` modify a file, the engine asks the `LspManager` for diagnostics [crates/tui/src/lsp/mod.rs:3-8](). The manager sends `didOpen`/`didChange` notifications and waits up to a bounded timeout (default 5000ms) for `publishDiagnostics` [crates/tui/src/lsp/mod.rs:97-98](), [crates/tui/src/lsp/client.rs:52-57]().
*   **Synthetic Feedback:** If the edit introduced a regression, diagnostics are rendered into a `DiagnosticBlock` [crates/tui/src/lsp/diagnostics.rs:91-108]() and injected as a synthetic user message. Messages are trimmed to a single line to keep the context compact [crates/tui/src/lsp/diagnostics.rs:69-72]().
*   **Language Support:** The system uses `detect_language` to map file extensions (e.g., `.rs`, `.py`, `.ts`, `.vue`, `.php`) to their respective `Language` enum variants [crates/tui/src/lsp/registry.rs:74-92](). Users can also define `CustomLspDef` entries in their config for languages not in the built-in registry [crates/tui/src/lsp/mod.rs:57-66]().

For details on supported servers and the transport layer, see **[LSP Diagnostics Integration (#9.1)]**.

Sources: [crates/tui/src/lsp/mod.rs:1-34](), [crates/tui/src/lsp/registry.rs:15-27](), [crates/tui/src/lsp/client.rs:47-62](), [crates/tui/src/lsp/registry.rs:74-92]()

---

## Working Set & Project Context

The workspace system manages how CodeWhale perceives the filesystem and enforces project-level rules. Rather than dumping the entire repo into the LLM context, CodeWhale uses a "high-signal" approach.

### Project Context & Repo Law
CodeWhale loads project-specific instructions and configuration from the workspace hierarchy to steer agent behavior.
*   **Instruction Files:** The system searches for `AGENTS.md`, `.codewhale/instructions.md`, and compatibility fallbacks like `CLAUDE.md` in priority order. It also auto-discovers rule files in `.codewhale/rules/`.
*   **Repo Law:** `.codewhale/constitution.json` defines protected invariants, authority tiers, and verification policies. This includes requirements like "Stable Rust only" and "Never claim verification you did not perform".
*   **Context Caching:** To maintain performance, the `ProjectContextCache` avoids rereading unchanged context files using SHA-256 fingerprints.

### Mention Expansion & Memory
*   **Mention Expansion:** When a user submits a message with `@path` references, the system appends the file contents to the message before it reaches the LLM.
*   **User Memory:** The legacy `<user_memory>` block (from `~/.codewhale/memory.md`) provides persistent personal notes across sessions.
*   **Moraine Migration:** The legacy memory system is deprecated in favor of **Moraine MCP**, which uses a pull-based recall model (`search_sessions`, `file_attention`) instead of a push-based injection model.

**Entity Mapping: Context & Law Enforcement**
```mermaid
graph TD
    subgraph "Workspace Files"
        AgentsMD["AGENTS.md"]
        ConstitutionJSON[".codewhale/constitution.json"]
        RulesDir[".codewhale/rules/"]
    end

    subgraph "Context Management"
        ProjectContext_S[("ProjectContext (struct)")]
        Cache_M["ProjectContextCache"]
        PromptSourceMap_S["PromptSourceMap (struct)"]
    end

    subgraph "Code Entities"
        load_project_context_f["load_project_context_with_parents()"]
        build_context_report_f["build_context_report(app)"]
        compute_cache_key_f["compute_cache_key(workspace, home)"]
    end

    AgentsMD -->|Loaded by| load_project_context_f
    RulesDir -->|Loaded by| load_project_context_f
    load_project_context_f -->|Populates| ProjectContext_S
    ConstitutionJSON -->|Provides Rules| ProjectContext_S
    ProjectContext_S -->|Cached via| compute_cache_key_f
    compute_cache_key_f -->|Used by| Cache_M
    ProjectContext_S -->|Reported in| build_context_report_f
    build_context_report_f -->|Produces| PromptSourceMap_S
```
Sources: [crates/tui/src/lsp/mod.rs:1-34](), [crates/tui/src/lsp/registry.rs:15-27]()

For details on project bootstrapping and the mention system, see **[Working Set & Project Context (#9.2)]**.

---

