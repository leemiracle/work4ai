<!-- source: DeepWiki mcp.deepwiki.com · repo github/copilot.vim · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/auto-close-pr.yml](.github/workflows/auto-close-pr.yml)
- [LICENSE.md](LICENSE.md)
- [README.md](README.md)
- [doc/copilot.txt](doc/copilot.txt)

</details>



`copilot.vim` is a Vim/Neovim plugin for GitHub Copilot. The repository is organized into two tightly coupled major components that communicate over the Language Server Protocol (LSP):

| Component | Language | Directory |
|-----------|----------|-----------|
| **Vim/Neovim Plugin** | VimL + Lua | `plugin/`, `autoload/`, `lua/` |
| **Bundled Language Server** | Node.js | `copilot/dist/` (`@github/copilot-language-server`) |

The plugin layer hooks into editor events, renders inline suggestions as ghost text, and manages user interaction. The bundled language server handles LSP communication, prompt construction, and requests to the GitHub Copilot API.

For installation and setup, see page 1.1. For day-to-day usage, see page 1.2.

## Purpose and Features

GitHub Copilot provides contextual code suggestions as you type. The `copilot.vim` plugin exposes these capabilities in Vim and Neovim:

- Inline suggestions rendered as ghost text (via extmarks on Neovim, textprop on Vim)
- Navigation between multiple alternative suggestions (`<M-]>` / `<M-[>`)
- A panel interface (`:Copilot panel`) for viewing up to 10 completions at once
- Per-filetype and per-buffer enable/disable controls
- Support for dozens of programming languages via tree-sitter parsers in the language server

Sources: [README.md:1-11](), [doc/copilot.txt:1-9]()

## System Architecture

The plugin follows a modular architecture that separates editor integration, core functionality, and backend communication.

### File-Level Component Map

```mermaid
graph TD
    USER["User / Editor"]

    subgraph vim_plugin ["Vim/Neovim Plugin (VimL + Lua)"]
        PLUG["plugin/copilot.vim"]
        CORE["autoload/copilot.vim"]
        CLIENT["autoload/copilot/client.vim"]
        LUA["lua/_copilot.lua"]
        PANEL["autoload/copilot/panel.vim"]
        HANDLERS["autoload/copilot/handlers.vim"]
        LOGGER["autoload/copilot/logger.vim"]
        VERSION["autoload/copilot/version.vim"]
    end

    subgraph lang_server ["Bundled Language Server (Node.js)"]
        LS_ENTRY["language-server.js"]
        LS_MAIN["main.js"]
    end

    GH_BACKEND["GitHub Copilot API"]

    USER -->|"keystrokes"| PLUG
    PLUG -->|"copilot#Init()"| CORE
    CORE -->|"manages"| CLIENT
    CORE -->|"opens"| PANEL
    CORE -->|"reads"| VERSION
    CORE -->|"writes"| LOGGER
    CLIENT -->|"Neovim: vim.lsp"| LUA
    CLIENT -->|"registers"| HANDLERS
    LUA -->|"spawns + JSON-RPC"| LS_ENTRY
    LS_ENTRY -->|"delegates"| LS_MAIN
    LS_MAIN -->|"HTTPS"| GH_BACKEND
```

Key file responsibilities:

| File | Responsibility |
|------|---------------|
| `plugin/copilot.vim` | Entry point: commands, keymaps, autocmds |
| `autoload/copilot.vim` | Core logic: ghost text rendering, suggestion scheduling, user commands |
| `autoload/copilot/client.vim` | LSP client lifecycle: initialize handshake, buffer sync, request/notify |
| `lua/_copilot.lua` | Neovim-specific: wraps `vim.lsp.start_client()` to spawn and communicate with the language server |
| `autoload/copilot/panel.vim` | Completions panel: streaming results, accept-from-panel |
| `autoload/copilot/handlers.vim` | LSP notification handlers: `window/logMessage`, `window/showMessageRequest`, `window/showDocument` |
| `autoload/copilot/logger.vim` | In-memory log history, `copilot:///log` display buffer, telemetry |
| `autoload/copilot/version.vim` | Exposes `copilot#version#String()` |
| `language-server.js` | Node.js entry point: version check and native binary fallback |
| `main.js` | LSP protocol handler, request routing, GitHub Copilot API communication |

Sources: [plugin/copilot.vim](), [autoload/copilot.vim](), [autoload/copilot/client.vim](), [lua/_copilot.lua](), [autoload/copilot/handlers.vim](), [autoload/copilot/logger.vim](), [autoload/copilot/version.vim]()

## Event-Driven Architecture

The plugin uses an event-driven architecture to respond to editor events and provide suggestions at appropriate times.

### Event Dispatch via s:Event()

All autocmds in `plugin/copilot.vim` funnel through a central `s:Event()` dispatcher, which calls into handler functions in `autoload/copilot.vim`.

```mermaid
graph TD
    subgraph vim_autocmds ["Vim Autocmds (plugin/copilot.vim)"]
        FileType["FileType"]
        BufEnter["BufEnter"]
        InsertEnter["InsertEnter"]
        InsertLeave["InsertLeavePre"]
        CursorMovedI["CursorMovedI"]
        CompleteChanged["CompleteChanged"]
    end

    DISPATCHER["s:Event()"]

    subgraph core_handlers ["autoload/copilot.vim"]
        OnFileType["copilot#OnFileType()"]
        OnBufEnter["copilot#OnBufEnter()"]
        OnInsertEnter["copilot#OnInsertEnter()"]
        OnInsertLeave["copilot#OnInsertLeavePre()"]
        OnCursorMovedI["copilot#OnCursorMovedI()"]
        OnCompleteChanged["copilot#OnCompleteChanged()"]
    end

    subgraph result_actions ["Resulting Actions"]
        Attach["Buffer Attach"]
        Schedule["copilot#Schedule()"]
        Clear["Clear Ghost Text"]
        Request["copilot#Complete()"]
    end

    FileType --> DISPATCHER
    BufEnter --> DISPATCHER
    InsertEnter --> DISPATCHER
    InsertLeave --> DISPATCHER
    CursorMovedI --> DISPATCHER
    CompleteChanged --> DISPATCHER

    DISPATCHER --> OnFileType --> Attach
    DISPATCHER --> OnBufEnter --> Attach
    DISPATCHER --> OnInsertEnter --> Schedule
    DISPATCHER --> OnInsertLeave --> Clear
    DISPATCHER --> OnCursorMovedI --> Schedule
    Schedule --> Request
```

Key event handlers:
- `copilot#OnFileType()` and `copilot#OnBufEnter()` — attach the plugin to new buffers
- `copilot#OnCursorMovedI()` — calls `copilot#Schedule()`, which fires `copilot#Complete()` after `g:copilot_idle_delay` ms
- `copilot#OnInsertLeavePre()` — clears ghost text when leaving insert mode

Sources: [plugin/copilot.vim](), [autoload/copilot.vim]()

## User Workflow

The interaction between the user, plugin, and language server follows a consistent pattern.

### Suggestion Request and Acceptance Flow

```mermaid
sequenceDiagram
    participant User
    participant Buffer as "Editor Buffer"
    participant Copilot as "copilot.vim"
    participant Client as "copilot/client.vim"
    participant LS as "Language Server"
    
    User->>Buffer: Type code/comments
    Buffer->>Copilot: Trigger copilot#OnCursorMovedI()
    Copilot->>Client: Request suggestions via client#Request()
    Client->>LS: Send getCompletions request
    LS->>Client: Return completion suggestions
    Client->>Copilot: Process suggestions
    Copilot->>Buffer: Display ghost text
    User->>Buffer: Press Tab to accept
    Buffer->>Copilot: Invoke copilot#Accept()
    Copilot->>Buffer: Insert suggestion
    Copilot->>Client: Notify acceptance
    Client->>LS: Send notifyAccepted notification
```

The typical workflow:

1. User writes code in the editor
2. Plugin detects changes and requests suggestions from the language server
3. Suggestions appear as ghost text (grayed-out text after the cursor)
4. User can:
   - Accept a suggestion with `Tab`
   - Navigate to alternative suggestions with `Alt+]` and `Alt+[`
   - View multiple suggestions in a panel with `:Copilot panel`
   - Dismiss suggestions with `Ctrl+]`

Sources: [doc/copilot.txt:7-9](), [doc/copilot.txt:112-175]()

## Editor Integration

The plugin uses different RPC mechanisms depending on the editor:

| Editor | Transport | Key File |
|--------|-----------|----------|
| **Vim** | `job_start()` + custom JSON-RPC | `autoload/copilot/client.vim` |
| **Neovim** | `vim.lsp.start_client()` | `lua/_copilot.lua` |

On Neovim, `lua/_copilot.lua` wraps Neovim's built-in LSP client to spawn and communicate with the language server process. On Vim, `autoload/copilot/client.vim` manages the process directly using Vim's job API and handles JSON-RPC framing itself.

Sources: [autoload/copilot/client.vim](), [lua/_copilot.lua]()

## Configuration Options

The plugin provides several configuration options to customize its behavior:

| Option | Description | Default |
|--------|-------------|---------|
| `g:copilot_filetypes` | Dictionary mapping file types to enabled status | Most enabled |
| `b:copilot_enabled` | Enable/disable for current buffer | Based on filetype |
| `g:copilot_node_command` | Custom Node.js path | System Node |
| `g:copilot_proxy` | Proxy configuration | Environment variables |
| `g:copilot_proxy_strict_ssl` | SSL verification for proxy | Enabled |
| `g:copilot_workspace_folders` | Workspace folders for improved suggestions | None |

Sources: [doc/copilot.txt:44-110]()

For more detailed information about available commands and keybindings, see [Commands and Keybindings](#1.3).

---

