<!-- source: DeepWiki mcp.deepwiki.com · repo github/copilot.vim · page 2 Architecture Overview · fetched 2026-11-19 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoload/copilot.vim](autoload/copilot.vim)
- [autoload/copilot/client.vim](autoload/copilot/client.vim)
- [copilot-language-server/dist/main.js](copilot-language-server/dist/main.js)
- [copilot-language-server/package.json](copilot-language-server/package.json)
- [lua/_copilot.lua](lua/_copilot.lua)

</details>



This page describes the high-level structure of the `copilot.vim` repository: how it is organized, what its two major runtime components are, and how they communicate. For detailed behavior of individual components, see [Core Components](#2.1), [LSP Communication](#2.3), and [User Interface Components](#2.4). For end-user configuration, see [Configuration Options](#5.1).

---

## Repository Structure

The repository consists of two independent but tightly coupled systems:

| System | Language | Location |
|---|---|---|
| Vim/Neovim Plugin | VimL + Lua | `plugin/`, `autoload/`, `lua/` |
| Copilot Language Server | Node.js (bundled) | `copilot-language-server/` |

These two systems communicate exclusively over the **Language Server Protocol (LSP)** using standard input/output (stdio). The plugin spawns the language server as a subprocess and acts as the LSP client; the language server acts as the LSP server and communicates with the GitHub Copilot API over HTTPS.

---

## Top-Level System Topology

**Diagram: Runtime components and their communication channels**

```mermaid
graph TD
    USER["User / Editor"]

    subgraph plugin ["Vim/Neovim Plugin (VimL + Lua)"]
        PLUG["plugin/copilot.vim"]
        CORE["autoload/copilot.vim"]
        CLIENT["autoload/copilot/client.vim"]
        LUA["lua/_copilot.lua"]
        PANEL["autoload/copilot/panel.vim"]
        HANDLERS["autoload/copilot/handlers.vim"]
        LOGGER["autoload/copilot/logger.vim"]
    end

    subgraph server ["@github/copilot-language-server (Node.js)"]
        LS_ENTRY["dist/language-server.js"]
        LS_MAIN["dist/main.js"]
        LS_WORKERS["dist/diffWorker.js\ndist/tfidfWorker.js"]
        LS_WASM["dist/tree-sitter-*.wasm"]
    end

    GH["GitHub Copilot API (HTTPS)"]

    USER -->|"keystrokes"| PLUG
    PLUG -->|"copilot#Init()"| CORE
    CORE -->|"copilot#client#New()"| CLIENT
    CLIENT -->|"Neovim: lsp_start_client()"| LUA
    CLIENT -->|"Vim: job_start() + --stdio"| LS_ENTRY
    LUA -->|"vim.lsp.start / vim.lsp.start_client"| LS_ENTRY
    LS_ENTRY -->|"delegates"| LS_MAIN
    LS_MAIN -->|"spawns"| LS_WORKERS
    LS_MAIN -->|"loads"| LS_WASM
    LS_MAIN -->|"POST /completions"| GH
    CLIENT -->|"registers"| HANDLERS
    CLIENT -->|"writes"| LOGGER
    CORE -->|"opens"| PANEL
```

Sources: [autoload/copilot/client.vim:684-798](), [lua/_copilot.lua:12-53](), [copilot-language-server/package.json:1-48]()

---

## Plugin Layer

The plugin layer is written in VimL with a thin Lua shim for Neovim. It is responsible for all editor integration: reacting to keystrokes, rendering ghost text, and managing the LSP client lifecycle.

### File Responsibilities

| File | Primary Responsibility |
|---|---|
| `plugin/copilot.vim` | Entry point: defines the `:Copilot` command, sets keymaps, and registers autocmds via `s:Event()` |
| `autoload/copilot.vim` | Core logic: scheduling suggestions (`copilot#Schedule`), rendering ghost text (`s:UpdatePreview`), accepting completions (`copilot#Accept`) |
| `autoload/copilot/client.vim` | LSP client: spawns the server process, manages the initialize handshake, sends requests/notifications, handles responses |
| `lua/_copilot.lua` | Neovim LSP bridge: wraps `vim.lsp.start_client` and routes Neovim LSP callbacks back into VimL |
| `autoload/copilot/panel.vim` | Completions panel: streams partial results from `textDocument/copilotPanelCompletion` into a dedicated buffer |
| `autoload/copilot/handlers.vim` | LSP notification handlers: `window/logMessage`, `window/showMessageRequest`, `window/showDocument` |
| `autoload/copilot/logger.vim` | Logging: debug/info/warn/error levels, in-memory history, `copilot:///log` buffer |
| `autoload/copilot/version.vim` | Provides `copilot#version#String()` used in LSP `editorPluginInfo` |

Sources: [autoload/copilot.vim:1-50](), [autoload/copilot/client.vim:1-20](), [lua/_copilot.lua:1-10]()

---

## Language Server Layer

The language server is a pre-built Node.js package (`@github/copilot-language-server`) bundled at `copilot-language-server/`. The plugin does not build or modify it; it is included as a compiled artifact.

### Bundled Files

| File | Role |
|---|---|
| `dist/language-server.js` | Process entrypoint; checks Node.js version and delegates to `dist/main.js` or a native binary |
| `dist/main.js` | LSP protocol handler; routes all requests and manages the GitHub API connection |
| `dist/diffWorker.js` | Worker thread for diff computation (Myers algorithm) |
| `dist/tfidfWorker.js` | Worker thread for TF-IDF context scoring |
| `dist/tree-sitter-*.wasm` | Tree-sitter syntax parsers for Go, JavaScript, Python, and other supported languages |
| `dist/crypt32*.node` | Windows-only native module for cryptographic operations |
| `dist/bin/**/*` | Platform-specific native binaries (fallback when Node.js version is too old) |

Sources: [copilot-language-server/package.json:15-33]()

---

## Vim vs. Neovim Code Paths

The client layer (`autoload/copilot/client.vim`) branches at runtime based on whether the editor is Neovim or Vim. This affects how the server process is spawned, how buffers are attached, and how requests are dispatched.

**Diagram: Vim vs. Neovim execution paths in copilot#client#New()**

```mermaid
graph TD
    NEW["copilot#client#New()"]

    NEW -->|"has('nvim')"| NVIM_PATH["Neovim path"]
    NEW -->|"else"| VIM_PATH["Vim path"]

    NVIM_PATH --> NVIM_START["v:lua.require'_copilot'.lsp_start_client()"]
    NVIM_START --> NVIM_LSP["vim.lsp.start_client / vim.lsp.start"]
    NVIM_LSP --> SERVER["dist/language-server.js\n(subprocess via Neovim LSP)"]

    NVIM_PATH --> NVIM_REQ["s:NvimRequest()\n-> s:NvimDoRequest()\n-> lsp_request()"]
    NVIM_PATH --> NVIM_NOTIFY["s:NvimNotify()\n-> rpc_notify()"]
    NVIM_PATH --> NVIM_ATTACH["s:NvimAttach()\n-> vim.lsp.buf_attach_client()"]

    VIM_PATH --> VIM_JOB["job_start(command, {in_mode: 'lsp', out_mode: 'lsp'})"]
    VIM_JOB --> SERVER2["dist/language-server.js\n(subprocess via Vim job)"]
    VIM_JOB --> VIM_INIT["instance.Request('initialize', opts)\n-> s:InitializeResult()"]

    VIM_PATH --> VIM_REQ["s:VimRequest()\n-> s:SendRequest()\n-> ch_sendexpr()"]
    VIM_PATH --> VIM_NOTIFY["s:VimNotify()\n-> s:Send()"]
    VIM_PATH --> VIM_ATTACH["s:VimAttach()\n-> textDocument/didOpen\n-> textDocument/didChange"]
```

Sources: [autoload/copilot/client.vim:746-798](), [autoload/copilot/client.vim:439-488](), [lua/_copilot.lua:12-53]()

---

## LSP Communication Model

All communication between the plugin and the language server uses LSP over stdio. The plugin acts as the client; the language server acts as the server.

### Key LSP Methods Used

| Direction | Method | Triggered by |
|---|---|---|
| Client → Server | `initialize` | `copilot#client#New()` (Vim path) |
| Client → Server | `textDocument/inlineCompletion` | `copilot#Complete()` |
| Client → Server | `textDocument/didOpen` | `s:VimAttach()` / `s:NvimAttach()` |
| Client → Server | `textDocument/didChange` | buffer content change |
| Client → Server | `textDocument/didFocus` | `copilot#OnBufEnter()` |
| Client → Server | `textDocument/copilotPanelCompletion` | `copilot#panel#Open()` |
| Client → Server | `workspace/didChangeConfiguration` | configuration changes |
| Client → Server | `textDocument/didPartiallyAcceptCompletion` | `copilot#Accept()` |
| Client → Server | `signIn` / `signOut` / `checkStatus` | `:Copilot setup` / `:Copilot signout` |
| Server → Client | `window/logMessage` | handled by `copilot#handlers#window_logMessage` |
| Server → Client | `window/showMessageRequest` | handled by `copilot#handlers#window_showMessageRequest` |
| Server → Client | `window/showDocument` | handled by `showDocument` in `lua/_copilot.lua` |
| Server → Client | `didChangeStatus` | handled by `s:StatusNotification()` |
| Server → Client | `$/progress` | handled by `s:Progress()` |

Sources: [autoload/copilot.vim:155-187](), [autoload/copilot/client.vim:667-677](), [autoload/copilot/client.vim:239-264]()

---

## Request Lifecycle

**Diagram: Inline completion request from keystroke to ghost text**

```mermaid
sequenceDiagram
    participant "CursorMovedI" as "Vim autocmd"
    participant "copilot#OnCursorMovedI" as "autoload/copilot.vim"
    participant "copilot#Schedule" as "copilot#Schedule()"
    participant "s:Trigger" as "s:Trigger() timer"
    participant "copilot#Complete" as "copilot#Complete()"
    participant "client.Request" as "client.Request()"
    participant "lsp_request" as "lua/_copilot.lua\nlsp_request()"
    participant "dist/main.js" as "dist/main.js"
    participant "GitHub API" as "GitHub API"

    "Vim autocmd"->>"copilot#OnCursorMovedI": CursorMovedI fires
    "copilot#OnCursorMovedI"->>"copilot#Schedule": copilot#Schedule()
    "copilot#Schedule"->>"s:Trigger": timer_start(g:copilot_idle_delay)
    "s:Trigger"->>"copilot#Complete": copilot#Suggest() -> copilot#Complete()
    "copilot#Complete"->>"client.Request": Request("textDocument/inlineCompletion", params)
    "client.Request"->>"lsp_request": s:NvimDoRequest() -> lsp_request()
    "lsp_request"->>"dist/main.js": vim.lsp client:request()
    "dist/main.js"->>"GitHub API": POST /completions
    "GitHub API"-->>"dist/main.js": completion candidates
    "dist/main.js"-->>"lsp_request": LSP response
    "lsp_request"-->>"client.Request": copilot#client#LspResponse()
    "client.Request"-->>"copilot#Complete": s:HandleTriggerResult()
    "copilot#Complete"-->>"copilot#OnCursorMovedI": s:UpdatePreview() renders ghost text
```

Sources: [autoload/copilot.vim:391-420](), [autoload/copilot.vim:155-187](), [autoload/copilot/client.vim:451-473](), [lua/_copilot.lua:55-72]()

---

## Initialization Sequence

When the editor starts, the plugin follows this initialization sequence:

1. `plugin/copilot.vim` registers a `VimEnter` autocmd that calls `copilot#Init()`.
2. `copilot#Init()` defers a call to `s:Start()` via `copilot#util#Defer`.
3. `s:Start()` calls `copilot#client#New()`, which constructs the client instance dictionary and spawns the language server subprocess.
4. On **Neovim**: `lsp_start_client()` in `lua/_copilot.lua` is called; Neovim's LSP subsystem manages the subprocess and the `initialize` handshake; the `on_init` callback invokes `copilot#client#LspInit()`.
5. On **Vim**: `job_start()` is called directly; the plugin sends the `initialize` request manually and the response calls `s:InitializeResult()` → `s:PostInit()`.
6. `s:FlushAfterInitialized()` drains the `after_initialized` queue, allowing any deferred requests (such as buffer `didOpen` notifications) to proceed.

Sources: [autoload/copilot.vim:26-39](), [autoload/copilot/client.vim:608-619](), [autoload/copilot/client.vim:376-383](), [lua/_copilot.lua:42-52]()

---

## Language Server Package Layout

The `copilot-language-server/` directory contains the `@github/copilot-language-server` npm package at a pinned version (e.g., `1.408.0`). The plugin resolves the entry point at `copilot-language-server/dist/language-server.js` by constructing a path relative to the VimL file's location via `s:root` in `autoload/copilot/client.vim`.

The package also ships optional platform-specific native binaries as separate npm packages (e.g., `@github/copilot-language-server-darwin-arm64`), used as a fallback when the available Node.js version is too old to run `dist/main.js` directly.

```
copilot-language-server/
├── package.json                     ← package metadata, version pin
└── dist/
    ├── language-server.js           ← subprocess entrypoint
    ├── main.js                      ← LSP handler (large compiled bundle)
    ├── diffWorker.js                ← worker: diff computation
    ├── tfidfWorker.js               ← worker: TF-IDF scoring
    ├── tree-sitter-*.wasm           ← syntax parsers per language
    ├── crypt32*.node                ← Windows native crypto
    ├── bin/                         ← platform native binaries (fallback)
    └── *.tiktoken                   ← tokenizer data files
```

Sources: [copilot-language-server/package.json:1-48](), [autoload/copilot/client.vim:9-9](), [autoload/copilot/client.vim:514-514]()

---

## Component Dependency Summary

**Diagram: Static dependency graph between plugin files**

```mermaid
graph TD
    PLUG["plugin/copilot.vim\n(entry: copilot#Init, autocmds, keymaps)"]

    CORE["autoload/copilot.vim\ncopilot#Init\ncopilot#Schedule\ncopilot#Complete\ncopilot#Accept\ns:UpdatePreview"]

    CLIENT["autoload/copilot/client.vim\ncopilot#client#New\ns:VimRequest / s:NvimRequest\ns:VimAttach / s:NvimAttach\ncopilot#client#LspResponse"]

    LUA["lua/_copilot.lua\nlsp_start_client\nlsp_request\nrpc_notify\ndid_change_configuration"]

    PANEL["autoload/copilot/panel.vim\ncopilot#panel#Open"]

    HANDLERS["autoload/copilot/handlers.vim\nwindow_logMessage\nwindow_showMessageRequest\nwindow_showDocument"]

    LOGGER["autoload/copilot/logger.vim\ncopilot#logger#Debug\ncopilot#logger#Error\ncopilot#logger#Exception"]

    VERSION["autoload/copilot/version.vim\ncopilot#version#String"]

    PLUG -->|"copilot#Init()"| CORE
    CORE -->|"copilot#client#New()"| CLIENT
    CORE -->|"copilot#panel#Open()"| PANEL
    CORE -->|"copilot#logger#*"| LOGGER
    CORE -->|"copilot#version#*"| VERSION
    CLIENT -->|"v:lua.require'_copilot'"| LUA
    CLIENT -->|"s:notifications table"| HANDLERS
    CLIENT -->|"copilot#logger#*"| LOGGER
    PANEL -->|"copilot#Request()"| CORE
    HANDLERS -->|"copilot#logger#Raw()"| LOGGER
```

Sources: [autoload/copilot.vim:26-50](), [autoload/copilot/client.vim:667-677](), [autoload/copilot/client.vim:746-766](), [lua/_copilot.lua:1-104]()

---

