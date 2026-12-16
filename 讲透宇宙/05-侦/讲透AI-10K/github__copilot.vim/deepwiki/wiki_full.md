# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/copilot.txt](doc/copilot.txt)
- [plugin/copilot.vim](plugin/copilot.vim)

</details>



This page guides you through the process of installing the GitHub Copilot Vim plugin and completing the initial setup, including authentication. For information about using GitHub Copilot after installation, see page 1.2.

## Prerequisites

Before installing GitHub Copilot for Vim, ensure you have:

1. An active GitHub Copilot subscription
2. A compatible Vim or Neovim version
3. Node.js installed

### GitHub Copilot Subscription

To access GitHub Copilot, you need an active subscription. You can sign up for GitHub Copilot Free or request access from your enterprise administrator.

### Editor Requirements

GitHub Copilot requires one of the following editors:

| Editor | Minimum Version |
|--------|-----------------|
| Vim    | 9.0.0185 or newer |
| Neovim | Latest release recommended |

The plugin guards against old Vim versions at [plugin/copilot.vim:10-12]() with the check `v:version < 800 || !exists('##InsertLeavePre')`. If this condition is true the plugin exits early and no functionality is loaded. The README recommends 9.0.0185 as the practical minimum for Vim.

### Node.js Requirement

Node.js is required because the bundled Copilot Language Server (`language-server.js`) is a Node.js process. On Debian/Ubuntu-based systems, install both `nodejs` and `npm` packages. If the `node` binary in your PATH is an unsupported version, you can override it with `g:copilot_node_command`.

Sources: [README.md:14-21](), [plugin/copilot.vim:10-12](), [doc/copilot.txt:92-98]()

## Installation Workflow

**Overall installation flow**

```mermaid
flowchart TD
    PRE["Prerequisites Check\n(Node.js + Vim/Neovim version)"]
    INSTALL["Install plugin/copilot.vim\n(plugin manager or git clone)"]
    VIMINIT["VimEnter autocmd fires\ncopilot#Init() called"]
    SETUP[":Copilot setup\ncopilot#Command() dispatches"]
    AUTH["Browser / device auth\nvia GitHub"]
    READY["Ready: inline suggestions active"]

    PRE --> INSTALL
    INSTALL --> VIMINIT
    VIMINIT --> SETUP
    SETUP --> AUTH
    AUTH --> READY
```

Sources: [README.md:19-49](), [plugin/copilot.vim:64]()

## Installation Methods

There are two main ways to install the GitHub Copilot plugin:

### Using a Plugin Manager

You can install GitHub Copilot using any Vim plugin manager. Examples:

- **vim-plug**: `Plug 'github/copilot.vim'`
- **lazy.nvim**: `{ 'github/copilot.vim' }`
- **packer.nvim**: `use 'github/copilot.vim'`

### Manual Installation (git clone)

Use Vim's native package loading by cloning into the appropriate directory:

| Editor | OS | Target directory |
|--------|-----|-----------------|
| Vim | Linux/macOS | `~/.vim/pack/github/start/copilot.vim` |
| Neovim | Linux/macOS | `~/.config/nvim/pack/github/start/copilot.vim` |
| Vim | Windows (PowerShell) | `$HOME/vimfiles/pack/github/start/copilot.vim` |
| Neovim | Windows (PowerShell) | `$HOME/AppData/Local/nvim/pack/github/start/copilot.vim` |

Use `--depth=1` to keep the clone shallow. The plugin auto-generates help tags on startup if `doc/tags` is out of date, as shown in [plugin/copilot.vim:111-114]().

Sources: [README.md:25-47](), [plugin/copilot.vim:111-114]()

## Authentication and Setup

After installing the plugin, run `:Copilot setup` to authenticate. This is the only required post-install step.

### Authentication Process

**`:Copilot setup` dispatch path**

```mermaid
sequenceDiagram
    participant U as "User"
    participant CMD as ":Copilot command\n(plugin/copilot.vim:8)"
    participant CORE as "copilot#Command()\n(autoload/copilot.vim)"
    participant CLIENT as "autoload/copilot/client.vim"
    participant LS as "language-server.js"
    participant GH as "GitHub Auth API"

    U->>CMD: :Copilot setup
    CMD->>CORE: copilot#Command(... 'setup')
    CORE->>CLIENT: start LSP client
    CLIENT->>LS: spawn Node.js process
    LS->>GH: device-flow auth request
    GH-->>U: display device code + URL
    U->>GH: enter code in browser
    GH-->>LS: return OAuth token
    LS-->>CLIENT: signIn response
    CLIENT-->>U: success message
```

### Authentication Steps

1. Start Vim/Neovim.
2. Run `:Copilot setup`.
3. Follow the device-flow prompts (a URL and code will be displayed).
4. Log in to GitHub in your browser and enter the device code.
5. Return to the editor — the plugin will confirm authentication automatically.

The `:Copilot` command is declared at [plugin/copilot.vim:8]() and delegates all subcommands including `setup` to `copilot#Command()`.

Sources: [README.md:49-50](), [plugin/copilot.vim:8](), [doc/copilot.txt:3-9](), [doc/copilot.txt:19-20]()

## Plugin Initialization

When the editor starts, the `VimEnter` autocmd in `plugin/copilot.vim` triggers all initialization automatically — no user action is needed beyond installing the plugin.

**Startup sequence inside `plugin/copilot.vim`**

```mermaid
flowchart TD
    LOADED["g:loaded_copilot guard\n(plugin/copilot.vim:1-4)"]
    VERSIONCHECK["version check\nv:version < 800\n(plugin/copilot.vim:10-12)"]
    AUGROUP["github_copilot augroup\nautocmds registered\n(plugin/copilot.vim:53-69)"]
    COLORSCHEME["s:ColorScheme()\nCopilotSuggestion highlight\n(plugin/copilot.vim:14-21)"]
    MAPTAB["s:MapTab()\nTab key mapping\n(plugin/copilot.vim:23-43)"]
    PLUGMAPS["Plug maps registered\ne.g. copilot-dismiss, copilot-next\n(plugin/copilot.vim:73-109)"]
    VIMINIT["VimEnter:\ns:MapTab() + copilot#Init()\n(plugin/copilot.vim:64)"]
    HELPTAGS["helptags doc/\n(plugin/copilot.vim:111-114)"]

    LOADED --> VERSIONCHECK
    VERSIONCHECK -->|"passes"| AUGROUP
    AUGROUP --> COLORSCHEME
    AUGROUP --> MAPTAB
    AUGROUP --> PLUGMAPS
    AUGROUP --> VIMINIT
    LOADED --> HELPTAGS
```

The `s:Event()` function at [plugin/copilot.vim:45-51]() is the central dispatcher: all autocmds call `s:Event('TypeName')`, which resolves to `copilot#OnTypeName()` in `autoload/copilot.vim`.

Sources: [plugin/copilot.vim:1-115](), [plugin/copilot.vim:14-22](), [plugin/copilot.vim:23-43](), [plugin/copilot.vim:45-51](), [plugin/copilot.vim:53-69](), [plugin/copilot.vim:64]()

## Configuration Options

The following variables can be set in your `vimrc` (or `init.lua` / `init.vim`) before the plugin loads. A complete reference is in page 5.1.

| Variable | Scope | Description |
|----------|-------|-------------|
| `g:copilot_version` | global | Version constraint passed to `npx` for the language server. Set to `v:false` to use the bundled static version. |
| `g:copilot_filetypes` | global | Dict mapping filetype → `v:true`/`v:false`. Use `'*': v:false` to disable all. |
| `b:copilot_enabled` | buffer | Override per-buffer; `v:true` forces on, `v:false` forces off. |
| `g:copilot_node_command` | global | Path to a specific `node` binary when the PATH version is unsupported. |
| `g:copilot_proxy` | global | Proxy URL (falls back to `$HTTPS_PROXY` if unset). |
| `g:copilot_proxy_strict_ssl` | global | Set to `v:false` to disable SSL cert verification for corporate proxies. |
| `g:copilot_workspace_folders` | global | List of project root paths to help Copilot improve suggestion quality. |
| `g:copilot_enterprise_uri` | global | GitHub Enterprise instance URI, e.g. `'https://DOMAIN.ghe.com'`. |
| `g:copilot_no_tab_map` | global | Set to `v:true` to prevent the plugin from mapping `<Tab>`. |
| `g:copilot_no_maps` | global | Set to `v:true` to disable all default insert-mode key mappings. |

The `g:copilot_no_tab_map` check is at [plugin/copilot.vim:24-25]() inside `s:MapTab()`. The `g:copilot_no_maps` check is at [plugin/copilot.vim:73]() guarding all `<Plug>` map registrations.

Sources: [doc/copilot.txt:51-138](), [plugin/copilot.vim:24-25](), [plugin/copilot.vim:73]()

## Verifying Installation

After completing `:Copilot setup`:

1. Run `:Copilot status` — this reports whether Copilot is operational for the current buffer and surfaces any errors.
2. Open any supported file type and start typing — inline suggestions appear after a short idle delay.
3. Press `<Tab>` to accept a suggestion (default binding set by `s:MapTab()` in [plugin/copilot.vim:23-43]()).

If suggestions do not appear, consult page 5.3 for diagnostic steps using `:Copilot status` and the `copilot:///log` buffer.

Sources: [doc/copilot.txt:3-9](), [doc/copilot.txt:25-27](), [plugin/copilot.vim:23-43]()

## Troubleshooting Common Issues

### Node.js Issues

- Confirm `node` is in your PATH and meets the minimum version requirement.
- To use a specific binary: set `g:copilot_node_command` to the full path (e.g., `"~/.nodenv/versions/18.18.0/bin/node"`).

### Authentication Issues

- Run `:Copilot signout` to clear stored credentials, then `:Copilot setup` to re-authenticate.

### Proxy Configuration

- Set `g:copilot_proxy = 'http://your.proxy:port'` to specify a proxy. If unset, the plugin falls back to environment variables like `$HTTPS_PROXY`.
- For corporate proxies with self-signed certificates: set `g:copilot_proxy_strict_ssl = v:false`.

For more detailed diagnostic steps, see page 5.3.

Sources: [doc/copilot.txt:92-126](), [README.md:59-63]()

## Plugin Structure

GitHub Copilot's plugin initialization and component structure:

```mermaid
flowchart TD
    A["plugin/copilot.vim"]
    B["autoload/copilot.vim"]
    C["autoload/copilot/client.vim"]
    D["language-server.js"]
    
    A -->|"Initializes"| B
    B -->|"Manages"| C
    C -->|"Communicates with"| D
    
    subgraph "Vim Plugin"
        A
        B
        C
    end
    
    subgraph "Node.js Component"
        D
    end
```

The plugin is structured with a main entry point in `plugin/copilot.vim` that initializes the core functionality in `autoload/copilot.vim`. The core component then manages the client in `autoload/copilot/client.vim`, which communicates with the language server through Node.js.

Sources: [plugin/copilot.vim:1-115]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autoload/copilot.vim](autoload/copilot.vim)
- [doc/copilot.txt](doc/copilot.txt)

</details>



This document covers the essential operations for using GitHub Copilot within Vim and Neovim. It explains how to interact with code suggestions, including accepting, navigating, and dismissing them. For installation instructions, see [Installation and Setup](#1.1), and for a complete reference of available commands and shortcuts, see [Commands and Keybindings](#1.3).

## Receiving Suggestions

After setting up GitHub Copilot, it automatically provides inline code suggestions as you type in supported file types. These suggestions appear as ghost text (grayed-out text) directly in your editor.

**Inline suggestion trigger flow**

```mermaid
sequenceDiagram
    participant User
    participant autocmds as "plugin/copilot.vim autocmds"
    participant OnCursorMovedI as "copilot#OnCursorMovedI()"
    participant Schedule as "copilot#Schedule()"
    participant Trigger as "s:Trigger()"
    participant Suggest as "copilot#Suggest()"
    participant Complete as "copilot#Complete()"
    participant HandleResult as "s:HandleTriggerResult()"
    participant UpdatePreview as "s:UpdatePreview()"

    User->>autocmds: "types in insert mode"
    autocmds->>OnCursorMovedI: "CursorMovedI event"
    OnCursorMovedI->>Schedule: "delegates"
    Note over Schedule: "sets timer via g:_copilot_timer (default g:copilot_idle_delay = 45ms)"
    Schedule->>Trigger: "timer fires: s:Trigger(bufnr, timer)"
    Trigger->>Suggest: "copilot#Suggest()"
    Suggest->>Complete: "copilot#Complete(s:HandleTriggerResult, s:HandleTriggerError)"
    Complete->>Complete: "sends textDocument/inlineCompletion to LSP"
    Complete->>HandleResult: "result callback"
    HandleResult->>UpdatePreview: "s:UpdatePreview()"
    UpdatePreview->>User: "ghost text rendered (extmark on Neovim, textprop on Vim)"
```

Sources: [autoload/copilot.vim:403-421](), [autoload/copilot.vim:155-187](), [autoload/copilot.vim:374-380](), [autoload/copilot.vim:306-372](), [autoload/copilot.vim:462-467]()

## Accepting Suggestions

When a suggestion appears, you can accept it using one of these key combinations:

| Key Combination | Action | Function |
|-----------------|--------|----------|
| `<Tab>` | Accept entire suggestion | `copilot#Accept()` |
| `<M-Right>` (Alt+Right) | Accept one word | `copilot#AcceptWord()` |
| `<M-C-Right>` (Alt+Ctrl+Right) | Accept one line | `copilot#AcceptLine()` |

**Acceptance key → function mapping**

```mermaid
flowchart LR
    UserInput["user keypress"] --> KeyCheck{"key"}
    KeyCheck -->|"Tab"| Accept["copilot#Accept()"]
    KeyCheck -->|"Alt+Right / Plug(copilot-accept-word)"| AcceptWord["copilot#AcceptWord()"]
    KeyCheck -->|"Alt+Ctrl+Right / Plug(copilot-accept-line)"| AcceptLine["copilot#AcceptLine()"]

    Accept --> GetSuggestion["copilot#GetDisplayedSuggestion()"]
    AcceptWord --> GetSuggestion
    AcceptLine --> GetSuggestion

    GetSuggestion --> InsertText["s:suggestion_text set, inserted via TextQueuedForInsertion()"]
    InsertText --> Notify["Notify: textDocument/didPartiallyAcceptCompletion"]
    Notify --> ClearPreview["s:ClearPreview()"]
```

Sources: [autoload/copilot.vim:483-537](), [doc/copilot.txt:140-179]()

## Navigating Multiple Suggestions

Copilot often generates multiple suggestions for a given context. You can navigate between these using:

| Key Combination | Action | Function |
|-----------------|--------|----------|
| `<M-]>` (Alt+]) | Next suggestion | `copilot#Next()` |
| `<M-[>` (Alt+[) | Previous suggestion | `copilot#Previous()` |

When cycling through suggestions, a small indicator shows your position (e.g., "1/3" for the first of three suggestions).

**Cycling through suggestions**

```mermaid
flowchart TD
    Start["current suggestion displayed"] --> NextKey["Alt+] / Plug(copilot-next)"]
    Start --> PrevKey["Alt+[ / Plug(copilot-previous)"]

    NextKey --> Next["copilot#Next()"]
    PrevKey --> Previous["copilot#Previous()"]

    Next --> GetCycling["s:GetSuggestionsCycling(s:Advance +1)"]
    Previous --> GetCycling2["s:GetSuggestionsCycling(s:Advance -1)"]

    GetCycling --> HasCycling{"b:_copilot.cycling exists?"}
    GetCycling2 --> HasCycling

    HasCycling -->|"no"| NewRequest["copilot#Request('textDocument/inlineCompletion')\nstored in b:_copilot.cycling"]
    NewRequest --> CyclingCallback["s:GetSuggestionsCyclingCallback()\nmerges new items into b:_copilot.suggestions"]
    HasCycling -->|"yes"| Advance["s:Advance(count, b:_copilot)"]
    CyclingCallback --> Advance

    Advance --> UpdateChoice["b:_copilot.choice index updated"]
    UpdateChoice --> UpdatePreview["s:UpdatePreview()"]
    UpdatePreview --> Annot["annotation shown: (N/total)"]
```

Sources: [autoload/copilot.vim:278-284](), [autoload/copilot.vim:230-276](), [autoload/copilot.vim:306-372]()

## Dismissing Suggestions

If you don't want to accept a suggestion, you can dismiss it using:

| Key Combination | Action | Function |
|-----------------|--------|----------|
| `<C-]>` (Ctrl+]) | Dismiss suggestion | `copilot#Dismiss()` |

You can also simply continue typing, and Copilot will automatically adjust or dismiss the current suggestion.

Sources: [autoload/copilot.vim:107-111](), [doc/copilot.txt:151-153]()

## Requesting Suggestions Manually

While Copilot provides suggestions automatically as you type, you can also explicitly request a suggestion:

| Key Combination | Action | Function |
|-----------------|--------|----------|
| `<M-\>` (Alt+\\) | Request suggestion | `copilot#Suggest()` |

This is useful if automatic suggestions are disabled or you want to force an immediate suggestion.

Sources: [autoload/copilot.vim:388-398](), [doc/copilot.txt:163-165]()

## Using the Suggestion Panel

For more options at once, use the Copilot panel:

1. Type `:Copilot panel` to open the suggestion panel
2. The panel will display up to 10 alternative completions
3. Navigate between completions using `[[` and `]]`
4. Press `<CR>` (Enter) to accept a completion

**Panel command flow**

```mermaid
flowchart LR
    Cmd["':Copilot panel'"] --> Verify["s:VerifySetup()"]
    Verify -->|"ok"| Open["copilot#panel#Open()"]
    Open --> Window["panel window opens"]
    Window --> Nav["navigate: [[ and ]]"]
    Nav --> Accept["press Enter: accept into original buffer"]
```

Sources: [doc/copilot.txt:37-40](), [autoload/copilot.vim:770-774]()

## Ghost Text Display System

Copilot uses different methods to display ghost text depending on your editor:

**`s:UpdatePreview()` render path by editor**

```mermaid
flowchart TD
    Entry["s:UpdatePreview() called"] --> AdjText["s:SuggestionTextWithAdjustments()"]
    AdjText --> Empty{"text empty or\ns:has_ghost_text false?"}
    Empty -->|"yes"| Clear["s:ClearPreview()"]
    Empty -->|"no"| ClearFirst["s:ClearPreview() then re-render"]

    ClearFirst --> NvimCheck{"s:has_nvim_ghost_text\n(nvim-0.8)"}
    NvimCheck -->|"yes"| Extmark["nvim_buf_set_extmark()\nvirt_text + virt_lines"]
    NvimCheck -->|"no"| VimCheck{"s:has_vim_ghost_text\n(patch-9.0.0185 + textprop)"}
    VimCheck -->|"yes"| PropAdd["prop_add() with s:hlgroup\n'CopilotSuggestion'"]
    VimCheck -->|"no"| NoRender["no ghost text rendered"]

    Extmark --> DidShow["copilot#Notify('textDocument/didShowCompletion')"]
    PropAdd --> DidShow
```

Sources: [autoload/copilot.vim:3-16](), [autoload/copilot.vim:297-372]()

## Troubleshooting Basic Usage

If suggestions aren't appearing as expected:

1. Check Copilot's status with `:Copilot status`
2. Ensure your file type is supported (see `g:copilot_filetypes` setting)
3. Try manually triggering a suggestion with `<M-\>` (Alt+\\)
4. Check if there are error messages with `:Copilot log`

If Copilot seems unresponsive, restart it with `:Copilot restart`.

Sources: [autoload/copilot.vim:600-617](), [autoload/copilot.vim:732-736]()

## Completion Menu Interaction

By default, Copilot hides its suggestions when Vim's completion menu is visible:

```mermaid
flowchart LR
    Event["OnCompleteChanged event"] --> Check{"pumvisible()?"}
    Check -->|"Yes"| HideCheck{"g:copilot_hide_during_completion?"}
    Check -->|"No"| Schedule["copilot#Schedule()"]
    
    HideCheck -->|"Yes (default)"| Clear["copilot#Clear()"]
    HideCheck -->|"No"| Schedule
```

Sources: [autoload/copilot.vim:189-191](), [autoload/copilot.vim:454-459]()

---

# Page: Commands and Keybindings

# Commands and Keybindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoload/copilot.vim](autoload/copilot.vim)
- [doc/copilot.txt](doc/copilot.txt)
- [plugin/copilot.vim](plugin/copilot.vim)

</details>



This page is a complete reference for the `:Copilot` command and all insert-mode key mappings provided by the plugin. It covers what each command does, which function implements it, and how to remap or override the default keys.

For day-to-day usage context (how suggestions appear and are accepted), see [Basic Usage](#1.2). For configuration variables that control behavior (filetypes, node path, proxy, etc.), see [Configuration Options](#5.1). For customizing or disabling these mappings, see [Advanced Customization](#5.2).

---

## The `:Copilot` Command

The `:Copilot` command is defined once in [plugin/copilot.vim:8]() and dispatches all subcommands through `copilot#Command()` in [autoload/copilot.vim:825-859](). Tab-completion for subcommands is provided by `copilot#CommandComplete()` at [autoload/copilot.vim:815-823]().

Subcommand handlers are stored in the `s:commands` dictionary in [autoload/copilot.vim:562]() and beyond. The command name is translated from hyphen to underscore before lookup, so `:Copilot sign-out` and `:Copilot signout` both resolve to `s:commands.signout`.

When invoked with no subcommand, `:Copilot` auto-selects a subcommand based on server state:

**Auto-dispatch logic (`:Copilot` with no argument)**

```mermaid
flowchart TD
    A["bare :Copilot"]
    B{"s:Running()?"}
    C["cmd = 'restart'"]
    D{"checkStatus\nOK or MaybeOK?"}
    E["cmd = 'status'"]
    F["cmd = 'setup'"]
    G["cmd = 'log'\n(on exception)"]

    A --> B
    B -- "no" --> C
    B -- "yes" --> D
    D -- "yes" --> E
    D -- "no" --> F
    D -- "exception" --> G
```

Sources: [autoload/copilot.vim:831-848]()

---

### Subcommand Reference

| Subcommand | Aliases | Handler function | Description |
|---|---|---|---|
| `setup` | `auth`, `signin` | `s:commands.setup` | Authenticate with GitHub. Opens browser for device flow. |
| `signout` | — | `s:commands.signout` | Signs out by calling `signOut` on the LSP client. |
| `status` | — | `s:commands.status` | Prints enabled/disabled state and any warnings. |
| `enable` | — | `s:commands.enable` | Sets `g:copilot_enabled = 1`. |
| `disable` | — | `s:commands.disable` | Sets `g:copilot_enabled = 0`. |
| `panel` | — | `s:commands.panel` | Opens the completions panel via `copilot#panel#Open()`. |
| `model` | — | `s:commands.model` | Interactive model selector for completions. |
| `version` | — | `s:commands.version` | Prints plugin, editor, language server, and Node.js versions. |
| `upgrade` | — | `s:commands.upgrade` | Sets `g:copilot_version = 'latest'`, restarts the server. |
| `restart` | — | `s:commands.restart` | Stops and restarts the language server. |
| `log` | — | `s:commands.log` | Opens the `copilot:///log` buffer in a split. |
| `help` | — | `s:commands.help` | Opens Vim help for a copilot topic. |

Sources: [autoload/copilot.vim:562-813](), [doc/copilot.txt:11-50]()

---

### Subcommand Detail

#### `setup` / `auth` / `signin`

Defined at [autoload/copilot.vim:631-684](). Calls `signIn` via `copilot#Call`, receives a device code, copies it to clipboard, then either opens the browser automatically or prints the URI depending on whether `!` (bang) is given. Waits for confirmation from the server.

#### `signout`

Defined at [autoload/copilot.vim:626-629](). Calls `signOut` with no parameters. Does not restart the server.

#### `status`

Defined at [autoload/copilot.vim:606-624](). Calls `s:EnabledStatusMessage()` ([autoload/copilot.vim:564-589]()) which checks:
- Ghost text capability of the editor
- `g:copilot_enabled`
- Buffer type restrictions
- `b:copilot_enabled` / `b:copilot_disabled`
- `g:copilot_filetypes` and built-in defaults

#### `enable` / `disable`

Defined at [autoload/copilot.vim:762-768](). Simple assignment of `g:copilot_enabled`. These are global — they do not affect `b:copilot_enabled`.

#### `panel`

Defined at [autoload/copilot.vim:770-774](). Delegates to `copilot#panel#Open()`. See [Panel Interface](#3.3) for how the panel works internally.

#### `model`

Defined at [autoload/copilot.vim:780-809](). Calls the `copilot/models` LSP method, filters for `completion`-scoped models, and presents an `inputlist()` selector if more than one model is available. Sets `g:copilot_settings.selectedCompletionModel` and calls `client.DidChangeConfiguration()`.

#### `version`

Defined at [autoload/copilot.vim:693-727](). Prints:
1. `copilot.vim` plugin version via `copilot#client#EditorPluginInfo().version`
2. Editor name and version via `copilot#client#EditorInfo()`
3. Language server name and version via `s:client.serverInfo`
4. Node.js version from `s:client.node_version` or the `getVersion` RPC

#### `upgrade`

Defined at [autoload/copilot.vim:749-760](). Temporarily sets `g:copilot_version = 'latest'`, stops and restarts the server, then registers `s:AfterUpgrade` ([autoload/copilot.vim:735-747]()) as a post-initialization callback to report success or revert the version setting on failure.

#### `restart`

Defined at [autoload/copilot.vim:729-733](). Calls `s:Stop()` then `s:Start()` directly.

#### `log`

Defined at [autoload/copilot.vim:811-813](). Returns a command string that opens `copilot:///log` in a split. The `BufReadCmd` autocommand for that URI is set up in [plugin/copilot.vim:68-69]().

---

## Insert-Mode Keybindings

All default insert-mode maps are created in [plugin/copilot.vim:73-109]() and are skipped if `g:copilot_no_maps` is set. The `<Tab>` map has its own guard via `g:copilot_no_tab_map`.

### Mapping to Function Relationship

**Diagram: Insert-mode key → `<Plug>` target → implementation function**

```mermaid
graph LR
    Tab["&lt;Tab&gt;"]
    CCtrl][ "&lt;C-]&gt;"]
    MAlt][ "&lt;M-]&gt;"]
    MAlt[[ "&lt;M-[&gt;"]
    MAltBsl["&lt;M-\\&gt;"]
    MAltRight["&lt;M-Right&gt;"]
    MAltCRight["&lt;M-C-Right&gt;"]

    PlugDismiss["&lt;Plug&gt;(copilot-dismiss)"]
    PlugNext["&lt;Plug&gt;(copilot-next)"]
    PlugPrev["&lt;Plug&gt;(copilot-previous)"]
    PlugSuggest["&lt;Plug&gt;(copilot-suggest)"]
    PlugWord["&lt;Plug&gt;(copilot-accept-word)"]
    PlugLine["&lt;Plug&gt;(copilot-accept-line)"]

    Accept["copilot#Accept()"]
    Dismiss["copilot#Dismiss()"]
    Next["copilot#Next()"]
    Previous["copilot#Previous()"]
    Suggest["copilot#Suggest()"]
    AcceptWord["copilot#AcceptWord()"]
    AcceptLine["copilot#AcceptLine()"]

    Tab -->|"expr map"| Accept
    CCtrl] -->|"expr map"| Dismiss
    MAlt] --> PlugNext --> Next
    MAlt[ --> PlugPrev --> Previous
    MAltBsl --> PlugSuggest --> Suggest
    MAltRight --> PlugWord --> AcceptWord
    MAltCRight --> PlugLine --> AcceptLine
    PlugDismiss --> Dismiss
```

Sources: [plugin/copilot.vim:73-109](), [autoload/copilot.vim:278-284](), [autoload/copilot.vim:391-401](), [autoload/copilot.vim:483-529](), [autoload/copilot.vim:531-537]()

---

### Default Key Reference

| Key | `<Plug>` target | Function called | Effect |
|---|---|---|---|
| `<Tab>` | _(direct expr map)_ | `copilot#Accept()` | Accept full suggestion, or fallback |
| `<C-]>` | `<Plug>(copilot-dismiss)` | `copilot#Dismiss()` | Clear current suggestion |
| `<M-]>` | `<Plug>(copilot-next)` | `copilot#Next()` | Cycle to next suggestion |
| `<M-[>` | `<Plug>(copilot-previous)` | `copilot#Previous()` | Cycle to previous suggestion |
| `<M-\>` | `<Plug>(copilot-suggest)` | `copilot#Suggest()` | Explicitly request a suggestion |
| `<M-Right>` | `<Plug>(copilot-accept-word)` | `copilot#AcceptWord()` | Accept next word of suggestion |
| `<M-C-Right>` | `<Plug>(copilot-accept-line)` | `copilot#AcceptLine()` | Accept next line of suggestion |

Sources: [plugin/copilot.vim:73-109](), [doc/copilot.txt:140-203]()

> **Note:** `<M->` (Meta/Alt) maps depend on terminal support and may not work in all environments. The `<Plug>` targets are the reliable alternative.

---

### The `<Tab>` Map

The `<Tab>` mapping is set up by `s:MapTab()` in [plugin/copilot.vim:23-43](). The logic is:

1. If `g:copilot_no_tab_map` or `g:copilot_no_maps` is set, skip entirely.
2. If no existing `<Tab>` insert map exists, create a simple `copilot#Accept()` expr map.
3. If an existing `<Tab>` map exists (and it doesn't already mention `copilot`), wrap it: the existing map becomes the fallback argument to `copilot#Accept()`.

This means `:Copilot` accepts a suggestion if one is displayed, otherwise forwards the keypress to whatever `<Tab>` was mapped to before. The fallback when no other `<Tab>` map exists is controlled by `g:copilot_tab_fallback` (defaults to `<C-N>` when `pumvisible()`, otherwise a literal tab).

Sources: [plugin/copilot.vim:23-43](), [autoload/copilot.vim:515]()

---

### Acceptance Functions

All three acceptance functions are `<expr>` maps — they return a string of key sequences that Vim inserts rather than executing directly.

#### `copilot#Accept([fallback [, pattern]])`

Defined at [autoload/copilot.vim:483-529](). 

- With no arguments: accepts the full suggestion, or uses `g:copilot_tab_fallback`.
- With one argument: uses that argument as the fallback when no suggestion is shown.
- With two arguments: the second argument is a Vim pattern; only the matching prefix of the suggestion is accepted (used internally by `AcceptWord` and `AcceptLine`).

Example — map `<C-J>` to accept with `<CR>` as fallback:
```
imap <silent><script><expr> <C-J> copilot#Accept("\<CR>")
let g:copilot_no_tab_map = v:true
```

#### `copilot#AcceptWord([fallback])`

Defined at [autoload/copilot.vim:531-533](). Calls `copilot#Accept(fallback, '\%(\k\@!.\)*\k*')` — accepts up to and including the next word boundary.

#### `copilot#AcceptLine([fallback])`

Defined at [autoload/copilot.vim:535-537](). Calls `copilot#Accept(fallback, "[^\n]\\+")` — accepts through the end of the current line of the suggestion.

Sources: [autoload/copilot.vim:483-537](), [doc/copilot.txt:147-178]()

---

### `<Plug>` Targets Summary

The `<Plug>` targets are the stable, remappable interface. Use these when replacing the default Meta keys:

| `<Plug>` target | Underlying function |
|---|---|
| `<Plug>(copilot-dismiss)` | `copilot#Dismiss()` |
| `<Plug>(copilot-next)` | `copilot#Next()` |
| `<Plug>(copilot-previous)` | `copilot#Previous()` |
| `<Plug>(copilot-suggest)` | `copilot#Suggest()` |
| `<Plug>(copilot-accept-word)` | `copilot#AcceptWord()` |
| `<Plug>(copilot-accept-line)` | `copilot#AcceptLine()` |

Example — remap accept-word to `<C-L>`:
```
imap <C-L> <Plug>(copilot-accept-word)
```

Sources: [plugin/copilot.vim:73-109](), [doc/copilot.txt:166-203]()

---

## Disabling Maps

| Variable | Effect |
|---|---|
| `g:copilot_no_tab_map` | Skips `<Tab>` mapping only ([plugin/copilot.vim:24]()) |
| `g:copilot_no_maps` | Skips all default maps including `<Plug>` targets ([plugin/copilot.vim:73]()) |

Both must be set before the plugin loads (i.e., in `vimrc` / `init.vim` before `VimEnter`).

Sources: [plugin/copilot.vim:23-109](), [doc/copilot.txt:147-178]()

---

# Page: Architecture Overview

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

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoload/copilot.vim](autoload/copilot.vim)
- [autoload/copilot/client.vim](autoload/copilot/client.vim)
- [autoload/copilot/version.vim](autoload/copilot/version.vim)
- [plugin/copilot.vim](plugin/copilot.vim)

</details>



This page describes the core internal components of the Copilot Vim plugin, their responsibilities, and their interactions. These components form the foundation of the plugin architecture and provide essential functionality for code suggestions, editor integration, and server communication.

For information about how the plugin integrates with Vim and Neovim editors, see [Editor Integration](#2.2). For details on the language server communication, see [LSP Communication](#2.3).

## Core Component Architecture

The Copilot Vim plugin is structured around several key components that work together to provide AI-assisted coding functionality.

**File-to-Role Map:**

| File | Role |
|------|------|
| `plugin/copilot.vim` | Entry point: `:Copilot` command, keymaps, autocmds, `s:Event()` dispatcher |
| `autoload/copilot.vim` | Main controller: ghost text, suggestion scheduling, user commands |
| `autoload/copilot/client.vim` | LSP client lifecycle, buffer attach, request/response routing |
| `lua/_copilot.lua` | Neovim-only LSP bridge wrapping `vim.lsp` APIs |
| `autoload/copilot/panel.vim` | Completions panel UI and streaming results |
| `autoload/copilot/handlers.vim` | LSP notification handlers (`window/*`) |
| `autoload/copilot/logger.vim` | Levelled logging, in-memory history, `copilot:///log` buffer |
| `autoload/copilot/version.vim` | Single function `copilot#version#String()` returning the plugin version |

**Component Dependency Diagram:**

```mermaid
graph TD
    Plugin["plugin/copilot.vim\n(Entry Point)"]

    subgraph "Core Layer"
        C["autoload/copilot.vim\n(copilot#Init, copilot#Schedule,\ncopilot#Accept, copilot#Command)"]
    end

    subgraph "Client Layer"
        Client["autoload/copilot/client.vim\n(copilot#client#New,\nclient.Request / Notify / Attach)"]
        Lua["lua/_copilot.lua\n(lsp_start_client, lsp_request,\nrpc_notify — Neovim only)"]
    end

    subgraph "Support Layer"
        Panel["autoload/copilot/panel.vim\n(copilot#panel#Open,\nstreaming results, accept)"]
        Handlers["autoload/copilot/handlers.vim\n(window/logMessage,\nwindow/showMessageRequest,\nwindow/showDocument)"]
        Logger["autoload/copilot/logger.vim\n(copilot#logger#Debug/Info/Warn/Error)"]
        Version["autoload/copilot/version.vim\n(copilot#version#String)"]
    end

    Plugin -->|"copilot#Init() on VimEnter"| C
    Plugin -->|"s:Event() dispatches autocmds"| C
    C -->|"copilot#client#New()"| Client
    C -->|"copilot#panel#Open()"| Panel
    C -->|"copilot#logger#*"| Logger
    C -->|"copilot#version#String()"| Version
    Client -->|"Neovim: lsp_start_client()"| Lua
    Client -->|"registers handlers"| Handlers
    Client -->|"copilot#logger#*"| Logger
    Panel -->|"copilot#Request()"| C
    Handlers -->|"copilot#logger#Raw()"| Logger
```

Sources: [plugin/copilot.vim:1-8](), [autoload/copilot.vim:26-51](), [autoload/copilot.vim:75-88](), [autoload/copilot/client.vim:1-19](), [autoload/copilot/client.vim:667-678]()

The component layers are:

1. **Entry Point (`plugin/copilot.vim`)**: Defines the `:Copilot` command, registers all autocmds via `s:Event()`, and sets up insert-mode keymaps
2. **Main Controller (`autoload/copilot.vim`)**: Central hub; coordinates suggestion scheduling, ghost text rendering, user commands, and plugin lifecycle
3. **LSP Client (`autoload/copilot/client.vim`)**: Manages the language server process, the LSP initialize handshake, buffer attachment, and request/response tracking
4. **Neovim LSP Bridge (`lua/_copilot.lua`)**: On Neovim, wraps `vim.lsp.start_client` and routes requests through the native LSP client; not used on Vim
5. **Completions Panel (`autoload/copilot/panel.vim`)**: Manages the multi-suggestion panel buffer and streaming result rendering
6. **LSP Notification Handlers (`autoload/copilot/handlers.vim`)**: Handles inbound `window/*` notifications from the language server
7. **Logging System (`autoload/copilot/logger.vim`)**: Provides levelled logging and the `copilot:///log` buffer
8. **Version Info (`autoload/copilot/version.vim`)**: Contains `copilot#version#String()`, which returns the plugin version string

## Main Controller: copilot.vim

The main controller serves as the central hub of the Copilot plugin. It orchestrates all plugin activities and provides the primary interface for other parts of the system.

**Key Responsibilities:**

1. Plugin initialization and lifecycle management
2. Handling editor events (file type changes, buffer events, cursor movements)
3. Managing the suggestion display and interaction
4. Providing command interface for users

**Main Controller Function Map:**

```mermaid
graph TD
    subgraph "Lifecycle"
        Init["copilot#Init()"]
        Start["s:Start()"]
        Stop["s:Stop()"]
        ClientFn["copilot#Client()"]
        Running["s:Running()"]
    end

    subgraph "Suggestion Pipeline"
        Schedule["copilot#Schedule()"]
        Trigger["s:Trigger()"]
        Suggest["copilot#Suggest()"]
        Complete["copilot#Complete()"]
        HandleResult["s:HandleTriggerResult()"]
        UpdatePreview["s:UpdatePreview()"]
        Clear["copilot#Clear()"]
    end

    subgraph "Acceptance and Cycling"
        Accept["copilot#Accept()"]
        AcceptWord["copilot#AcceptWord()"]
        AcceptLine["copilot#AcceptLine()"]
        Next["copilot#Next()"]
        Previous["copilot#Previous()"]
        GetCycling["s:GetSuggestionsCycling()"]
        Advance["s:Advance()"]
    end

    subgraph "Event Handlers"
        OnFileType["copilot#OnFileType()"]
        OnBufEnter["copilot#OnBufEnter()"]
        OnInsertEnter["copilot#OnInsertEnter()"]
        OnInsertLeavePre["copilot#OnInsertLeavePre()"]
        OnCursorMovedI["copilot#OnCursorMovedI()"]
    end

    Init --> Start --> ClientFn
    Running --> ClientFn
    Stop --> ClientFn

    OnCursorMovedI --> Schedule
    OnInsertEnter --> Schedule
    OnFileType -->|"s:Attach()"| ClientFn
    OnBufEnter -->|"s:Focus()"| ClientFn
    OnInsertLeavePre --> Clear

    Schedule -->|"timer via s:Trigger()"| Trigger --> Suggest --> Complete
    Complete -->|"callback"| HandleResult --> UpdatePreview
    Clear --> UpdatePreview

    AcceptWord --> Accept
    AcceptLine --> Accept

    Next --> GetCycling
    Previous --> GetCycling
    GetCycling --> Advance --> UpdatePreview
```

Sources: [autoload/copilot.vim:26-59](), [autoload/copilot.vim:155-187](), [autoload/copilot.vim:230-283](), [autoload/copilot.vim:391-421](), [autoload/copilot.vim:431-467](), [autoload/copilot.vim:483-537]()

### Initialization Process

The plugin initialization starts with `copilot#Init()`, which eventually calls `s:Start()` to create a client instance:

```mermaid
sequenceDiagram
    participant V as "Vim/Neovim"
    participant M as "autoload/copilot.vim"
    participant C as "autoload/copilot/client.vim"
    participant LS as "Language Server"

    V->>M: VimEnter autocmd
    M->>M: copilot#Init()
    M->>M: s:Start()
    M->>C: copilot#client#New()
    C->>LS: Spawn process (job_start or vim.lsp)
    C->>LS: initialize (LSP handshake)
    LS-->>C: initialize result + serverInfo
    C->>C: s:PostInit() / s:FlushAfterInitialized()
    C-->>M: instance (s:client)
```

Sources: [autoload/copilot.vim:26-39](), [autoload/copilot/client.vim:684-799](), [autoload/copilot/client.vim:608-626]()

### Suggestion System

The suggestion system is a core part of the plugin that handles requesting, displaying, and accepting suggestions from the Copilot language server.

```mermaid
flowchart TD
    subgraph "Suggestion System"
        Schedule["copilot#Schedule()"] -->|"Timer"| Suggest["copilot#Suggest()"]
        Suggest --> Complete["copilot#Complete()"]
        Complete -->|"LSP Request"| Server["Language Server"]
        Server -->|"Response"| HandleResult["s:HandleTriggerResult()"]
        HandleResult --> UpdatePreview["s:UpdatePreview()"]
        
        EditorEvents["Editor Events<br>(cursor movement, typing)"] --> Schedule
        Accept["copilot#Accept()"] -->|"Accept suggestion"| InsertText["Insert text to buffer"]
    end
```

Sources: [autoload/copilot.vim:152-187](), [autoload/copilot.vim:386-418](), [autoload/copilot.vim:479-527]()

## LSP Client: copilot/client.vim

The client component manages communication with the GitHub Copilot language server using the Language Server Protocol (LSP).

**Key Responsibilities:**

1. Creating and managing the language server process
2. Sending requests and notifications to the server
3. Handling responses and notifications from the server
4. Supporting both Vim and Neovim with different implementation strategies

**Client Architecture:**

```mermaid
graph TD
    subgraph "copilot#client#New()"
        Instance["instance dict\n(requests, workspaceFolders,\nprogress, after_initialized)"]
    end

    subgraph "Vim Path"
        VimReq["s:VimRequest()"]
        VimNotify["s:VimNotify()"]
        VimAttach["s:VimAttach()"]
        VimClose["s:VimClose()"]
        JobStart["job_start()"]
    end

    subgraph "Neovim Path"
        NvimReq["s:NvimRequest()"]
        NvimNotify["s:NvimNotify()"]
        NvimAttach["s:NvimAttach()"]
        NvimClose["s:NvimClose()"]
        LuaBridge["lua/_copilot.lua\nlsp_start_client / lsp_request\nrpc_notify"]
    end

    Instance -->|"Vim: instance.Request"| VimReq --> JobStart
    Instance -->|"Vim: instance.Notify"| VimNotify --> JobStart
    Instance -->|"Vim: instance.Attach"| VimAttach --> JobStart
    Instance -->|"Vim: instance.Close"| VimClose --> JobStart

    Instance -->|"Neovim: instance.Request"| NvimReq --> LuaBridge
    Instance -->|"Neovim: instance.Notify"| NvimNotify --> LuaBridge
    Instance -->|"Neovim: instance.Attach"| NvimAttach --> LuaBridge
    Instance -->|"Neovim: instance.Close"| NvimClose --> LuaBridge

    JobStart --> LS["Language Server Process"]
    LuaBridge --> LS
```

Sources: [autoload/copilot/client.vim:684-799](), [autoload/copilot/client.vim:239-269](), [autoload/copilot/client.vim:439-489](), [autoload/copilot/client.vim:271-279](), [autoload/copilot/client.vim:451-457]()

### Client Communication Patterns

The client supports different patterns for communication:

1. **Request-Response**: Used for operations that need a response, like requesting completions
2. **Notifications**: Used for one-way communication, like informing the server of text changes
3. **Cancellation**: Used to cancel pending requests

```mermaid
sequenceDiagram
    participant M as "copilot.vim"
    participant C as "Client"
    participant LS as "Language Server"

    Note over M,LS: Request-Response Pattern
    M->>C: copilot#Request(method, params)
    C->>LS: LSP Request
    LS-->>C: LSP Response
    C-->>M: Return result/callback

    Note over M,LS: Notification Pattern
    M->>C: copilot#Notify(method, params)
    C->>LS: LSP Notification
    
    Note over M,LS: Cancellation Pattern
    M->>C: copilot#client#Cancel(request)
    C->>LS: $/cancelRequest
```

Sources: [autoload/copilot.vim:75-88](), [autoload/copilot/client.vim:281-304](), [autoload/copilot/client.vim:801-828]()

## UI Panel: copilot/panel.vim

The panel component provides a UI for displaying multiple suggestions and allowing the user to select one.

**Key Responsibilities:**

1. Creating and rendering a panel buffer with suggestions
2. Handling user interactions with the panel
3. Accepting a selected suggestion and inserting it into the buffer

**Panel Component Flow:**

```mermaid
flowchart TD
    Open["copilot#panel#Open()"] -->|"Creates panel"| Request["Request suggestions"]
    Request -->|"Gets results"| Render["s:Render()"]
    Render -->|"Shows in buffer"| Panel["Panel Buffer"]
    Panel -->|"User selects"| Accept["copilot#panel#Accept()"]
    Accept -->|"Insert text"| Buffer["Original Buffer"]
```

Sources: [autoload/copilot/panel.vim:9-48](), [autoload/copilot/panel.vim:66-108](), [autoload/copilot/panel.vim:143-166]()

## Logging System: copilot/logger.vim

The logger component provides a centralized logging system for the plugin.

**Key Responsibilities:**

1. Logging messages at different levels (Debug, Info, Warn, Error)
2. Maintaining a log history
3. Displaying logs in a dedicated buffer

**Logging Levels and Functions:**

| Level | Function | Description |
|-------|----------|-------------|
| Debug | `copilot#logger#Debug()` | Debug-level messages (only when debug is enabled) |
| Info  | `copilot#logger#Info()`  | Informational messages |
| Warn  | `copilot#logger#Warn()`  | Warning messages |
| Error | `copilot#logger#Error()` | Error messages |
| Bare  | `copilot#logger#Bare()`  | Raw messages without level prefix |

Sources: [autoload/copilot/logger.vim:15-63]()

## Event System and Interaction Flow

The Copilot plugin uses an event-driven architecture to respond to editor events and trigger suggestions.

**Event Flow Diagram:**

```mermaid
sequenceDiagram
    participant Editor as "Vim/Neovim"
    participant Plugin as "copilot.vim"
    participant Client as "copilot/client.vim"
    participant Server as "Language Server"
    participant Panel as "copilot/panel.vim"

    Editor->>Plugin: Editor event (cursor moved)
    Plugin->>Plugin: copilot#Schedule()
    Note over Plugin: Starts timer
    Plugin->>Plugin: copilot#Suggest()
    Plugin->>Plugin: copilot#Complete()
    Plugin->>Client: Request("textDocument/inlineCompletion")
    Client->>Server: LSP Request
    Server-->>Client: Suggestions
    Client-->>Plugin: Handle result
    Plugin->>Plugin: s:UpdatePreview()
    Plugin->>Editor: Display ghost text

    Editor->>Plugin: Tab key pressed
    Plugin->>Plugin: copilot#Accept()
    Plugin->>Editor: Insert suggestion
    Plugin->>Client: Notify acceptance
    Client->>Server: Notify suggestion accepted

    Editor->>Plugin: :Copilot panel command
    Plugin->>Plugin: copilot#Command() routes to s:commands.panel
    Plugin->>Panel: copilot#panel#Open()
    Panel->>Client: Request("textDocument/copilotPanelCompletion")
    Client->>Server: LSP Request
    Server-->>Client: Multiple suggestions (streaming)
    Client-->>Panel: Progress callbacks render partial results
    Panel->>Editor: Display panel buffer
    Editor->>Panel: User accepts entry
    Panel->>Editor: Insert selected text into original buffer
```

Sources: [autoload/copilot.vim:386-418](), [autoload/copilot.vim:479-527](), [autoload/copilot/panel.vim:143-166]()

## Integration with Plugin Commands

The main controller provides a command interface for users through the `:Copilot` command, which supports various subcommands:

```mermaid
graph TD
    Copilot[":Copilot command\ncopilot#Command()"]
    Status["status\ns:commands.status"]
    Setup["setup / auth / signin\ns:commands.setup"]
    Signout["signout\ns:commands.signout"]
    Enable["enable\ns:commands.enable"]
    Disable["disable\ns:commands.disable"]
    Panel["panel\ns:commands.panel"]
    Version["version\ns:commands.version"]
    Upgrade["upgrade\ns:commands.upgrade"]
    Model["model\ns:commands.model"]
    Log["log\ns:commands.log"]
    Restart["restart\ns:commands.restart"]
    Help["help\ns:commands.help"]

    Copilot --> Status
    Copilot --> Setup
    Copilot --> Signout
    Copilot --> Enable
    Copilot --> Disable
    Copilot --> Panel
    Copilot --> Version
    Copilot --> Upgrade
    Copilot --> Model
    Copilot --> Log
    Copilot --> Restart
    Copilot --> Help
```

Sources: [autoload/copilot.vim:562-858](), [autoload/copilot.vim:825-858]()

## Summary

The core components of the GitHub Copilot Vim plugin work together to provide AI-assisted coding functionality:

1. The **Main Controller** (`copilot.vim`) coordinates all plugin activities and responds to editor events
2. The **LSP Client** (`copilot/client.vim`) handles communication with the GitHub Copilot language server
3. The **UI Panel** (`copilot/panel.vim`) provides a UI for displaying and selecting from multiple suggestions
4. The **Logging System** (`copilot/logger.vim`) provides logging functionality throughout the plugin

These components form a modular and extensible architecture that supports both Vim and Neovim editors and provides a seamless experience for users.

---

# Page: Editor Integration

# Editor Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoload/copilot/handlers.vim](autoload/copilot/handlers.vim)
- [copilot-language-server/LICENSE](copilot-language-server/LICENSE)
- [copilot-language-server/dist/crypt32-arm64.node](copilot-language-server/dist/crypt32-arm64.node)
- [copilot-language-server/dist/crypt32.node](copilot-language-server/dist/crypt32.node)
- [lua/_copilot.lua](lua/_copilot.lua)
- [plugin/copilot.vim](plugin/copilot.vim)

</details>



This page covers how `copilot.vim` hooks into the Vim and Neovim event systems: the autocommand registrations in `plugin/copilot.vim`, the `s:Event()` dispatcher pattern, keybinding setup, the Lua LSP bridge in `lua/_copilot.lua`, and the LSP notification handlers in `autoload/copilot/handlers.vim`.

For the full round-trip communication path between the plugin and the language server process, see [LSP Communication](#2.3). For the lifecycle of the LSP client itself, see [Client Management](#3.2). For how events trigger suggestion logic specifically, see [Event Handling](#3.4).

---

## Autocommand Registration

All autocommands are defined in a single `augroup github_copilot` block in [plugin/copilot.vim:53-69](). This ensures they can be cleanly cleared and re-declared on reload.

Every autocmd (except `VimEnter` and `BufReadCmd`) routes through the `s:Event()` dispatcher rather than calling plugin functions directly.

**Autocmd → Handler Mapping**

| Vim Event | Condition | Handler |
|---|---|---|
| `FileType` | `*` | `copilot#OnFileType()` |
| `InsertLeavePre` | `*` | `copilot#OnInsertLeavePre()` |
| `BufLeave` | mode matches `^[iR]` | `copilot#OnInsertLeavePre()` |
| `InsertEnter` | `*` | `copilot#OnInsertEnter()` |
| `BufEnter` | mode matches `^[iR]` | `copilot#OnInsertEnter()` |
| `BufEnter` | `*` | `copilot#OnBufEnter()` |
| `CursorMovedI` | `*` | `copilot#OnCursorMovedI()` |
| `CompleteChanged` | `*` | `copilot#OnCompleteChanged()` |
| `BufUnload` | `*` | `copilot#OnBufUnload()` |
| `VimLeavePre` | `*` | `copilot#OnVimLeavePre()` |
| `VimEnter` | `*` | `s:MapTab()` then `copilot#Init()` |
| `ColorScheme`, `VimEnter` | `*` | `s:ColorScheme()` |
| `BufReadCmd copilot:///log` | — | `copilot#logger#BufReadCmd()` |
| `BufReadCmd copilot://*` | — | sets buffer options inline |

> Note that `BufLeave` and `BufEnter` each check the current mode to compensate for edge cases where `InsertLeavePre` and `InsertEnter` do not fire (e.g., when switching windows while in insert mode). See [plugin/copilot.vim:57-59]().

Sources: [plugin/copilot.vim:53-69]()

---

## The `s:Event()` Dispatcher

[plugin/copilot.vim:45-51]() defines the central dispatcher:

```vim
function! s:Event(type) abort
  try
    call call('copilot#On' . a:type, [])
  catch
    call copilot#logger#Exception('autocmd.' . a:type)
  endtry
endfunction
```

The dispatcher constructs the target function name by concatenating `copilot#On` with the event type string (e.g., `'CursorMovedI'` → `copilot#OnCursorMovedI`). Any exception thrown by the handler is caught here and forwarded to the logger with a telemetry tag, so a single broken event handler cannot crash the entire plugin.

**Dispatcher Flow Diagram**

```mermaid
flowchart TD
    autocmd["Vim Autocmd\n(e.g. CursorMovedI)"]
    sEvent["s:Event(type)\nplugin/copilot.vim:45"]
    dispatch["call('copilot#On' . type, [])"]
    handler["copilot#On{Type}()\nautoload/copilot.vim"]
    catch["copilot#logger#Exception()\nautoload/copilot/logger.vim"]

    autocmd -->|"calls"| sEvent
    sEvent --> dispatch
    dispatch -->|"success"| handler
    dispatch -->|"catch"| catch
```

Sources: [plugin/copilot.vim:45-51]()

---

## Keybinding Setup

Keybindings are established in two phases.

### Tab Key Mapping

`s:MapTab()` ([plugin/copilot.vim:23-43]()) is called both immediately (for Vim sessions that start in normal mode) and again on `VimEnter` (to see any competing `<Tab>` maps registered by other plugins):

1. If `g:copilot_no_tab_map` or `g:copilot_no_maps` is set, do nothing.
2. If no `<Tab>` insert-mode map exists, install `copilot#Accept()` directly.
3. If another plugin's `<Tab>` map exists and does not mention `copilot`, wrap it as a fallback argument to `copilot#Accept(fallback)`.

### `<Plug>` Targets

Unless `g:copilot_no_maps` is set, the following `<Plug>` targets and default insert-mode keys are registered at script load time [plugin/copilot.vim:73-109]():

| `<Plug>` Target | Default Key | Action |
|---|---|---|
| `(copilot-dismiss)` | `<C-]>` | `copilot#Dismiss()` |
| `(copilot-next)` | `<M-]>` | `copilot#Next()` |
| `(copilot-previous)` | `<M-[>` | `copilot#Previous()` |
| `(copilot-suggest)` | `<M-\>` | `copilot#Suggest()` |
| `(copilot-accept-word)` | `<M-Right>` | `copilot#AcceptWord()` |
| `(copilot-accept-line)` | `<M-C-Right>` | `copilot#AcceptLine()` |

The Meta-key mappings use a temporary `encoding=cp949` trick on non-Neovim Vim with `utf-8` encoding to avoid collisions between 8-bit meta bytes and multi-byte UTF-8 characters [plugin/copilot.vim:83-108]().

### Highlight Groups

`s:ColorScheme()` ([plugin/copilot.vim:14-21]()) defines two highlight groups that style the UI:

| Group | Purpose |
|---|---|
| `CopilotSuggestion` | Ghost text color (gray) |
| `CopilotAnnotation` | Cycle counter annotation, linked to `MoreMsg` |

Sources: [plugin/copilot.vim:14-21](), [plugin/copilot.vim:23-43](), [plugin/copilot.vim:73-109]()

---

## Lua LSP Bridge (`lua/_copilot.lua`)

On Neovim, the plugin cannot use `job_start()` with a raw RPC channel; instead, it delegates all LSP lifecycle operations to `lua/_copilot.lua`, which wraps the `vim.lsp` API. VimL calls these functions via `vim.call()` / `luaeval()`.

The module exports five public functions:

| Function | Purpose |
|---|---|
| `copilot.lsp_start_client` | Start the language server process and register handlers |
| `copilot.lsp_request` | Send a request and route the response back to VimL |
| `copilot.rpc_request` | Send a raw RPC request bypassing the LSP layer |
| `copilot.rpc_notify` | Send a one-way notification |
| `copilot.did_change_configuration` | Push updated settings to a running client |

### `lsp_start_client`

[lua/_copilot.lua:12-53]() is the most complex entry point. It:

1. Builds a `handlers` table by wrapping each name in `handler_names` to call `copilot#client#LspHandle` in VimL.
2. Installs a special override for `window/showDocument` that falls back to the built-in Neovim handler when appropriate.
3. Checks `vim.fn.has('nvim-0.11.2')` to choose between `vim.lsp.start` (0.11.2+) and `vim.lsp.start_client` (older).
4. Passes `on_init` and `on_exit` callbacks that call back into `copilot#client#LspInit` and `copilot#client#LspExit` respectively.

### `lsp_request`

[lua/_copilot.lua:55-73]() looks up the client by `client_id`, dispatches the request using either the `client:request()` method form (Neovim ≥ 0.11) or the `client.request()` form, and routes the response through `copilot#client#LspResponse` in VimL.

### `did_change_configuration`

[lua/_copilot.lua:95-102]() updates `client.settings` in-place and sends a `workspace/didChangeConfiguration` notification to the running server.

**Lua Bridge Architecture Diagram**

```mermaid
flowchart TD
    subgraph viml ["VimL (autoload/copilot/client.vim)"]
        New["copilot#client#New()"]
        Req["copilot#client#Request()"]
        LspHandle["copilot#client#LspHandle()"]
        LspResponse["copilot#client#LspResponse()"]
        LspInit["copilot#client#LspInit()"]
        LspExit["copilot#client#LspExit()"]
    end

    subgraph lua ["Lua (lua/_copilot.lua)"]
        lsp_start_client["copilot.lsp_start_client()"]
        lsp_request["copilot.lsp_request()"]
        rpc_notify["copilot.rpc_notify()"]
        did_change["copilot.did_change_configuration()"]
        on_init_cb["on_init callback"]
        on_exit_cb["on_exit callback"]
        handler_cb["handler closure\n(per method)"]
    end

    subgraph nvim_lsp ["vim.lsp API"]
        start["vim.lsp.start / start_client"]
        client_req["client:request()"]
        rpc_notify_api["client.rpc.notify()"]
    end

    New -->|"lua call"| lsp_start_client
    lsp_start_client --> start
    start -->|"on_init"| on_init_cb
    on_init_cb -->|"vim.call"| LspInit
    start -->|"on_exit"| on_exit_cb
    on_exit_cb -->|"vim.call"| LspExit

    Req -->|"lua call"| lsp_request
    lsp_request --> client_req
    client_req -->|"response"| handler_cb
    handler_cb -->|"vim.call"| LspResponse

    LspHandle -->|"dispatched from\nhandler closure"| handler_cb

    rpc_notify --> rpc_notify_api
```

Sources: [lua/_copilot.lua:1-104]()

---

## LSP Notification Handlers (`autoload/copilot/handlers.vim`)

When the language server sends a `window/*` notification, the Lua bridge's handler closure calls `copilot#client#LspHandle`, which dispatches to the appropriate function in `autoload/copilot/handlers.vim`.

Three handlers are implemented:

### `copilot#handlers#window_logMessage`

[autoload/copilot/handlers.vim:1-3]()

Forwards the notification's `type` and `message` fields directly to `copilot#logger#Raw()`. This is how server-side log output appears in the `copilot:///log` buffer.

### `copilot#handlers#window_showMessageRequest`

[autoload/copilot/handlers.vim:5-9]()

Presents an `inputlist()` prompt to the user displaying the server's message and action choices. Returns the selected action dict, or `v:null` if the user cancels.

### `copilot#handlers#window_showDocument`

[autoload/copilot/handlers.vim:15-31]()

Handles requests to open a URI. For external URIs (e.g., auth URLs), it invokes the configured browser via `copilot#Browser()` and `copilot#job#Stream()`. It blocks for up to 1 second polling for the browser process exit code before returning `{success: true/false}`.

The `window/showDocument` handler in the Lua bridge ([lua/_copilot.lua:3-10]()) has a special routing rule: if the result is marked `external` **and** `g:copilot_browser` is set, it bypasses Neovim's built-in handler and calls the VimL implementation directly.

**Notification Handler Dispatch Diagram**

```mermaid
flowchart TD
    ls["Language Server\n(language-server.js)"]
    lua_handler["handler closure\nlua/_copilot.lua:16-25"]
    showDoc_override["showDocument override\nlua/_copilot.lua:3-10"]
    LspHandle["copilot#client#LspHandle()\nautoload/copilot/client.vim"]

    window_log["copilot#handlers#window_logMessage()\nautoload/copilot/handlers.vim:1"]
    window_msg["copilot#handlers#window_showMessageRequest()\nautoload/copilot/handlers.vim:5"]
    window_doc["copilot#handlers#window_showDocument()\nautoload/copilot/handlers.vim:15"]

    logger["copilot#logger#Raw()\nautoload/copilot/logger.vim"]
    inputlist["inputlist() prompt"]
    browser["copilot#job#Stream()\n+ browser binary"]
    nvim_fallback["vim.lsp.handlers\n(built-in Neovim)"]

    ls -->|"window/logMessage"| lua_handler
    ls -->|"window/showMessageRequest"| lua_handler
    ls -->|"window/showDocument"| showDoc_override

    showDoc_override -->|"external=true and\ncopilot_browser set"| window_doc
    showDoc_override -->|"otherwise"| nvim_fallback

    lua_handler -->|"vim.call LspHandle"| LspHandle
    LspHandle -->|"method dispatch"| window_log
    LspHandle -->|"method dispatch"| window_msg

    window_log --> logger
    window_msg --> inputlist
    window_doc --> browser
```

Sources: [autoload/copilot/handlers.vim:1-31](), [lua/_copilot.lua:3-10](), [lua/_copilot.lua:15-25]()

---

## Startup Sequence

The following summarizes the complete initialization sequence from Vim startup through a live LSP connection:

```mermaid
sequenceDiagram
    participant vim as "Vim/Neovim"
    participant plug as "plugin/copilot.vim"
    participant core as "autoload/copilot.vim"
    participant client as "autoload/copilot/client.vim"
    participant lua as "lua/_copilot.lua"
    participant ls as "language-server.js"

    vim->>plug: "source plugin/copilot.vim"
    plug->>plug: "s:ColorScheme()"
    plug->>plug: "s:MapTab() — register <Tab>"
    plug->>plug: "register <Plug> targets"
    plug->>plug: "register augroup github_copilot"
    vim->>plug: "VimEnter fires"
    plug->>plug: "s:MapTab() — recheck <Tab>"
    plug->>core: "copilot#Init()"
    core->>client: "copilot#client#New()"
    client->>lua: "copilot.lsp_start_client(...)"
    lua->>ls: "vim.lsp.start / start_client"
    ls-->>lua: "on_init callback"
    lua-->>client: "copilot#client#LspInit()"
    Note over client,core: "Plugin ready for completions"
```

Sources: [plugin/copilot.vim:63-65](), [lua/_copilot.lua:43-50]()

---

# Page: LSP Communication

# LSP Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoload/copilot/client.vim](autoload/copilot/client.vim)
- [copilot-language-server/dist/main.js](copilot-language-server/dist/main.js)
- [lua/_copilot.lua](lua/_copilot.lua)

</details>



This page details the full round-trip communication path between the Vim/Neovim plugin and the bundled Copilot language server. For information about the UI surfaces that consume completions, see page 2.4. For details about the client lifecycle (creation, initialization, shutdown), see page 3.2.

## Overview

The plugin communicates with the Copilot language server over LSP. Because Vim and Neovim expose different APIs for spawning and talking to external processes, the implementation forks at the client layer:

- **Vim**: uses `job_start` with `in_mode/out_mode: 'lsp'` (framed JSON-RPC). Reads and writes are handled by VimL callbacks in `autoload/copilot/client.vim`.
- **Neovim**: delegates to `lua/_copilot.lua`, which wraps `vim.lsp.start_client` / `vim.lsp.start`. All LSP I/O goes through Neovim's built-in LSP subsystem; results are bridged back to VimL via `vim.call`.

**Component and function map:**

```mermaid
graph TD
    subgraph "autoload/copilot/client.vim"
        ClientNew["copilot#client#New()"]
        VimRequest["s:VimRequest()"]
        VimNotify["s:VimNotify()"]
        VimAttach["s:VimAttach()"]
        NvimRequest["s:NvimRequest() / s:NvimDoRequest()"]
        NvimNotify["s:NvimNotify() / s:NvimDoNotify()"]
        NvimAttach["s:NvimAttach()"]
        LspResponse["copilot#client#LspResponse()"]
        LspHandle["copilot#client#LspHandle()"]
        LspInit["copilot#client#LspInit()"]
        LspExit["copilot#client#LspExit()"]
        OnMessage["s:OnMessage()"]
        OnResponse["s:OnResponse()"]
    end

    subgraph "lua/_copilot.lua"
        LspStartClient["copilot.lsp_start_client()"]
        LspRequest["copilot.lsp_request()"]
        RpcNotify["copilot.rpc_notify()"]
        DidChangeCfg["copilot.did_change_configuration()"]
    end

    subgraph "Language Server Process"
        LS["language-server.js / main.js"]
    end

    ClientNew -->|"has('nvim')"| LspStartClient
    ClientNew -->|"!has('nvim') job_start"| LS

    NvimRequest --> LspRequest
    NvimNotify --> RpcNotify
    LspRequest -->|"vim.lsp client:request()"| LS
    RpcNotify -->|"client.rpc.notify()"| LS
    VimRequest -->|"ch_sendexpr()"| LS
    VimNotify -->|"ch_sendexpr()"| LS

    LS -->|"response callback"| LspResponse
    LS -->|"notification handler"| LspHandle
    LS -->|"on_init"| LspInit
    LS -->|"on_exit"| LspExit

    LspResponse --> OnResponse
    LspHandle --> OnMessage
```

Sources: [autoload/copilot/client.vim:684-799](), [lua/_copilot.lua:1-104]()

## Client Architecture

`copilot#client#New()` is the single factory that creates a client instance. It detects the editor with `has('nvim')` and populates the instance with the appropriate set of method implementations. Both paths expose the same logical interface (`Request`, `Notify`, `Attach`, `Close`, `DidChangeConfiguration`) but have entirely different internals.

**Method dispatch table:**

| Instance method | Vim implementation | Neovim implementation |
|---|---|---|
| `Request` | `s:VimRequest()` | `s:NvimRequest()` / `s:NvimDoRequest()` |
| `Notify` | `s:VimNotify()` | `s:NvimNotify()` / `s:NvimDoNotify()` |
| `Attach` | `s:VimAttach()` | `s:NvimAttach()` |
| `IsAttached` | `s:VimIsAttached()` | `s:NvimIsAttached()` |
| `Close` | `s:VimClose()` | `s:NvimClose()` |
| `DidChangeConfiguration` | `s:VimDidChangeConfiguration()` | `s:NvimDidChangeConfiguration()` |

Sources: [autoload/copilot/client.vim:684-799]()

### Vim Implementation

`job_start` is called with `in_mode: 'lsp'` and `out_mode: 'lsp'`, which makes Vim handle LSP message framing automatically. Outbound messages use `ch_sendexpr` via `s:Send()`. Inbound messages arrive in `out_cb`, which defers to `s:OnMessage()`. The `initialize` handshake is done explicitly in VimL.

**Vim initialization sequence:**

```mermaid
sequenceDiagram
    participant client as "client.vim copilot#client#New()"
    participant send as "s:Send() / ch_sendexpr()"
    participant LS as "language-server.js"

    client->>LS: "job_start(node + argv + ['--stdio'])"
    client->>send: "Request('initialize', opts)"
    send->>LS: "LSP initialize"
    LS-->>client: "s:OnMessage() → s:InitializeResult()"
    client->>send: "Send({method:'initialized', params:{}})"
    client->>send: "Notify('workspace/didChangeConfiguration', {settings})"
```

Sources: [autoload/copilot/client.vim:29-43](), [autoload/copilot/client.vim:80-97](), [autoload/copilot/client.vim:608-626](), [autoload/copilot/client.vim:767-796]()

### Neovim Implementation

On Neovim, `copilot#client#New()` calls `v:lua.require'_copilot'.lsp_start_client(...)` and delegates all LSP I/O to `lua/_copilot.lua`. The Lua module wraps `vim.lsp.start_client` (or `vim.lsp.start` on Neovim ≥ 0.11.2) and registers `on_init` and `on_exit` callbacks that call back into VimL.

**Neovim initialization sequence:**

```mermaid
sequenceDiagram
    participant client as "client.vim copilot#client#New()"
    participant lua as "lua/_copilot.lua lsp_start_client()"
    participant nvim as "vim.lsp (Neovim built-in)"
    participant LS as "language-server.js"

    client->>lua: "lsp_start_client(cmd, name, handler_names, opts, settings)"
    lua->>nvim: "vim.lsp.start_client({cmd, handlers, on_init, on_exit, ...})"
    nvim->>LS: "spawns process, sends initialize"
    LS-->>nvim: "initialize response"
    nvim-->>lua: "on_init(client, initialize_result)"
    lua-->>client: "vim.call('copilot#client#LspInit', client.id, initialize_result)"
    client->>client: "s:PostInit() → s:FlushAfterInitialized()"
```

Sources: [autoload/copilot/client.vim:417-422](), [autoload/copilot/client.vim:439-473](), [autoload/copilot/client.vim:746-766](), [lua/_copilot.lua:12-53]()

## Request-Response Cycle

### Outbound Requests

Every outbound request goes through `s:SetUpRequest()`, which constructs a request object holding `resolve` and `reject` callback lists, a `status` field (`'running'` → `'success'` / `'error'`), and a `progress` token list. Callers attach callbacks before the response arrives or poll via `request.Wait()` / `request.Await()`.

**Vim path:**

```mermaid
flowchart LR
    VimRequest["s:VimRequest()"] --> SetUp["s:SetUpRequest()"]
    SetUp --> AfterInit["s:AfterInitialized(s:SendRequest, request)"]
    AfterInit --> Send["s:Send() ch_sendexpr()"]
    Send --> LS["Language Server"]
    LS --> OnMessage["s:OnMessage() (out_cb)"]
    OnMessage --> OnResponse["s:OnResponse()"]
    OnResponse -->|"result"| Resolve["resolve callbacks (timer_start)"]
    OnResponse -->|"error"| Reject["s:RejectRequest()"]
```

**Neovim path:**

```mermaid
flowchart LR
    NvimRequest["s:NvimRequest()"] --> SetUp["s:SetUpRequest()"]
    SetUp --> AfterInit["s:AfterInitialized(s:NvimDoRequest, request, bufnr)"]
    AfterInit --> LuaReq["v:lua lsp_request(client_id, method, params, bufnr)"]
    LuaReq --> NvimLSP["vim.lsp client:request()"]
    NvimLSP --> LS["Language Server"]
    LS --> Callback["Lua handler callback"]
    Callback --> LspResponse["vim.call('copilot#client#LspResponse', ...)"]
    LspResponse --> OnResponse2["s:OnResponse()"]
    OnResponse2 -->|"result"| Resolve2["resolve callbacks (timer_start)"]
    OnResponse2 -->|"error"| Reject2["s:RejectRequest()"]
```

Sources: [autoload/copilot/client.vim:49-70](), [autoload/copilot/client.vim:133-164](), [autoload/copilot/client.vim:197-205](), [autoload/copilot/client.vim:271-279](), [autoload/copilot/client.vim:341-368](), [autoload/copilot/client.vim:432-437](), [autoload/copilot/client.vim:451-473](), [lua/_copilot.lua:55-73]()

### Server-Initiated Messages (Notifications and Requests)

When the language server sends a notification or an inbound request, it is routed differently from responses:

- **Vim**: `s:OnMessage()` is called directly from `out_cb`. If `body.method` is present it dispatches to `s:DispatchMessage()`, else routes to `s:OnResponse()`.
- **Neovim**: `lsp_start_client` registers a Lua handler per method. Each handler calls `vim.call('copilot#client#LspHandle', id, {method, params})`, which dispatches to `s:OnMessage()` in VimL.

`s:OnMessage()` looks up the method in `instance.methods` (the combined map of `s:notifications` and, on Vim only, `s:vim_handlers`) and calls the registered handler.

Sources: [autoload/copilot/client.vim:306-338](), [autoload/copilot/client.vim:491-496](), [lua/_copilot.lua:12-26]()

### LSP Message Structure

| Type | Fields |
|---|---|
| Request (outbound) | `{id, method, params}` |
| Response (success) | `{id, result}` |
| Response (error) | `{id, error: {code, message}}` |
| Notification | `{method, params}` (no `id`) |

The filter `s:valid_request_key` (`'^%(id|method|params)$'`) is applied before sending to strip internal tracking fields from the wire format.

Sources: [autoload/copilot/client.vim:196-205](), [autoload/copilot/client.vim:324-338]()

## Buffer Synchronization

Before any request with a `textDocument` parameter is sent, `s:PreprocessParams()` calls `instance.Attach(bufnr)` to ensure the buffer is open on the server side. The sync behavior differs per editor:

**Vim** (`s:VimAttach()`): tracks open buffers in `instance.open_buffers`. On each attach it sends the appropriate LSP notification:

```mermaid
sequenceDiagram
    participant vimattach as "s:VimAttach(bufnr)"
    participant notify as "instance.Notify()"
    participant LS as "Language Server"

    vimattach->>notify: "textDocument/didOpen {uri, languageId, version, text}"
    Note over vimattach: "buffer not yet in open_buffers"
    vimattach->>notify: "textDocument/didClose {uri} (if uri or languageId changed)"
    vimattach->>notify: "textDocument/didChange {uri, version, contentChanges}"
    Note over vimattach: "buffer already open"
    vimattach->>notify: "textDocument/didClose {uri} (on BufUnload via s:CloseBuffer)"
    notify->>LS: "framed JSON-RPC"
```

**Neovim** (`s:NvimAttach()`): delegates to `vim.lsp.buf_attach_client(bufnr, client_id)`. Neovim's LSP subsystem handles `didOpen`/`didChange`/`didClose` automatically. The function returns `{uri, version}` from `vim.uri_from_bufnr` and `vim.lsp.util.buf_versions`.

The `uri` field in outbound params is built by `s:UriFromBufnr()` → `s:UriFromPath()`, which percent-encodes the path and prepends `file://` (or `file:///` on Windows).

Sources: [autoload/copilot/client.vim:171-190](), [autoload/copilot/client.vim:192-194](), [autoload/copilot/client.vim:220-237](), [autoload/copilot/client.vim:239-265](), [autoload/copilot/client.vim:439-445](), [autoload/copilot/client.vim:830-848]()

## Language Server Initialization

`s:Command()` resolves the server binary path and Node.js command. It checks `g:copilot_command`, `g:copilot_version` / `g:copilot_npx`, and falls back to the bundled `copilot-language-server/dist/language-server.js`. A missing or non-executable Node.js results in an immediate `startup_error` with no server process spawned.

**`initialize` request parameters assembled in `copilot#client#New()`:**

| Parameter | Source |
|---|---|
| `initializationOptions.editorInfo` | `copilot#client#EditorInfo()` — `{name, version}` |
| `initializationOptions.editorPluginInfo` | `copilot#client#EditorPluginInfo()` — `{name:'copilot.vim', version}` |
| `initializationOptions.copilotIntegrationId` | `g:copilot_integration_id` (optional) |
| `workspaceFolders` | `g:copilot_workspace_folders` glob-expanded to `{uri, name}` list |
| `capabilities` | `s:vim_capabilities` (Vim only — Neovim declares its own) |
| `processId` | `getpid()` (Vim only) |

After `initialize` succeeds, `s:PostInit()` stores `serverInfo` on the instance and calls `s:FlushAfterInitialized()`, which flushes any requests that were queued while waiting for initialization.

A subsequent `workspace/didChangeConfiguration` notification is sent immediately with the settings from `copilot#client#Settings()` (proxy, SSL, GitHub Enterprise URI).

Sources: [autoload/copilot/client.vim:498-568](), [autoload/copilot/client.vim:574-606](), [autoload/copilot/client.vim:608-626](), [autoload/copilot/client.vim:684-799]()

## Request and Notification Types

**Plugin → Server (requests and notifications):**

| Method | Type | Sent by |
|---|---|---|
| `initialize` | Request | `copilot#client#New()` (Vim path) |
| `initialized` | Notification | `s:InitializeResult()` (Vim path) |
| `shutdown` + `exit` | Request + Notification | `s:VimClose()` |
| `workspace/didChangeConfiguration` | Notification | `s:VimDidChangeConfiguration()`, `s:NvimDidChangeConfiguration()` |
| `workspace/didChangeWorkspaceFolders` | Notification | `s:RegisterWorkspaceFolderForBuffer()` |
| `textDocument/didOpen` | Notification | `s:VimAttach()` |
| `textDocument/didChange` | Notification | `s:VimAttach()` |
| `textDocument/didClose` | Notification | `s:VimAttach()`, `s:CloseBuffer()` |
| `$/cancelRequest` | Notification | `s:Cancel()` |
| `getCompletionsCycling` | Request | `autoload/copilot.vim` via `instance.Request()` |
| `textDocument/copilotPanelCompletion` | Request | `autoload/copilot/panel.vim` via `copilot#Request()` |

**Server → Plugin (handled notifications and requests):**

| Method | Handler | Purpose |
|---|---|---|
| `$/progress` | `s:Progress()` | Routes to per-token progress callbacks |
| `featureFlagsNotification` | `s:Nop()` | Acknowledged, no action |
| `didChangeStatus` | `s:StatusNotification()` | Stores `instance.status` |
| `window/logMessage` | `copilot#handlers#window_logMessage` | Forwards to logger |
| `window/showMessageRequest` | `copilot#handlers#window_showMessageRequest` | Shows message dialog (Vim only) |
| `window/showDocument` | `showDocument` (Lua) / `copilot#handlers#window_showDocument` | Opens browser or document |

Sources: [autoload/copilot/client.vim:281-295](), [autoload/copilot/client.vim:639-678](), [autoload/copilot/client.vim:767-796](), [lua/_copilot.lua:3-10]()

## Error Handling

`s:RejectRequest()` is the central error dispatcher. It transitions the request to `'error'` status, fires `reject` callbacks asynchronously via `timer_start`, and logs the error unless the code is one of the two "silent" codes.

**Defined error sentinels:**

| Symbol | Code | Message | Logged? |
|---|---|---|---|
| `s:error_canceled` | `-32800` | `Canceled` | No |
| `s:error_exit` | `-32097` | `Process exited` | No |
| `s:error_connection_inactive` | `-32096` | `Connection inactive` | No |
| Write failure | `-32099` | `Write failed` | Yes |
| `initialize` error | `-32000` | server message | Yes (startup_error) |

**Process exit flow (`s:OnExit` / `copilot#client#LspExit`):**

```mermaid
flowchart TD
    Exit["s:OnExit(instance, code)"] --> RemoveJob["remove job / client_id from instance"]
    RemoveJob --> CheckCode{"exit code\n18–99?"}
    CheckCode -->|"yes"| NodeTooOld["set startup_error: Node.js too old"]
    CheckCode -->|"no"| SetMsg["set startup_error if not yet initialized"]
    NodeTooOld --> RejectAll["s:RejectRequest() all pending requests (s:error_exit)"]
    SetMsg --> RejectAll
    RejectAll --> Flush["s:FlushAfterInitialized()"]
    Flush --> RemoveInstance["deferred: remove from s:instances"]
```

Sources: [autoload/copilot/client.vim:5-7](), [autoload/copilot/client.vim:49-70](), [autoload/copilot/client.vim:385-415](), [autoload/copilot/client.vim:424-430]()

## 8. Cross-Editor Support

One of the notable aspects of the Copilot Vim plugin's architecture is its ability to support both Vim and Neovim through abstraction:

```mermaid
flowchart LR
    subgraph "Editor Detection"
        ClientNew["copilot#client#New()"]
        HasNvim["has('nvim')"]
    end
    
    subgraph "Implementation Selection"
        VimImpl["Vim Implementation"]
        NeovimImpl["Neovim Implementation"]
    end
    
    ClientNew --> HasNvim
    HasNvim -- "true" --> NeovimImpl
    HasNvim -- "false" --> VimImpl
    
    VimImpl --> JobInterface["job_start Interface"]
    NeovimImpl --> LSPInterface["Neovim LSP Interface"]
```

The main client factory function `copilot#client#New()` determines the editor type and assigns the appropriate implementation functions to the client instance.

Sources: [autoload/copilot/client.vim:630-720]()

## 9. Notification Handling

The plugin registers handlers for various LSP notifications:

| Notification | Handler | Purpose |
|--------------|---------|---------|
| `$/progress` | `s:Progress` | Handle progress updates |
| `didChangeStatus` | `s:StatusNotification` | Update client status |
| `window/logMessage` | `copilot#handlers#window_logMessage` | Show log messages |
| `window/showDocument` | `copilot#handlers#window_showDocument` | Show documents (e.g., auth page) |

Sources: [autoload/copilot/client.vim:597-628](), [lua/_copilot.lua:3-10]()

## Summary

The GitHub Copilot Vim plugin's LSP communication layer provides a robust and flexible system for interacting with the Copilot language server. It abstracts away the differences between Vim and Neovim, providing a consistent interface for the rest of the plugin while taking advantage of each editor's specific capabilities for optimal performance.

Sources: [autoload/copilot/client.vim:1-770](), [lua/_copilot.lua:1-90](), [dist/language-server.js:1-24]()

---

# Page: User Interface Components

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoload/copilot.vim](autoload/copilot.vim)
- [autoload/copilot/panel.vim](autoload/copilot/panel.vim)
- [syntax/copilotpanel.vim](syntax/copilotpanel.vim)

</details>



This page documents the two UI surfaces the Copilot plugin provides: **ghost text** inline suggestions rendered directly in the buffer, and the **completions panel** displaying multiple suggestions in a dedicated buffer. For the suggestion scheduling and acceptance logic, see page 3.1. For client communication details, see page 2.3.

## Ghost Text Display

Ghost text is the primary UI component. Suggestions appear inline at the cursor position in a muted color and can be accepted, dismissed, or cycled.

**Ghost Text Rendering: Code Entity Map**

```mermaid
flowchart TD
    subgraph "autoload/copilot.vim"
        sched["copilot#Schedule()"]
        update["s:UpdatePreview()"]
        clear["s:ClearPreview()"]
        adj["s:SuggestionTextWithAdjustments()"]
        hlgroup["s:hlgroup = 'CopilotSuggestion'"]
        annothlgroup["s:annot_hlgroup = 'CopilotAnnotation'"]

        subgraph "Neovim path (s:has_nvim_ghost_text)"
            ns["copilot#NvimNs() → nvim_create_namespace"]
            extmark["nvim_buf_set_extmark(virt_text, virt_lines, hl_mode='combine')"]
        end

        subgraph "Vim path (s:has_vim_ghost_text)"
            proptype["prop_type_add(s:hlgroup) / prop_type_add(s:annot_hlgroup)"]
            propadd["prop_add(lnum, col, {type, text, text_align})"]
        end
    end

    sched --> update
    update --> adj
    adj --> update
    update --> extmark
    update --> propadd
    update --> hlgroup
    update --> annothlgroup
    clear --> extmark
    clear --> propadd
    proptype -.->|"registered at startup"| propadd
    ns -.->|"namespace id=1"| extmark
```

Sources: [autoload/copilot.vim:3-16](), [autoload/copilot.vim:297-371](), [autoload/copilot.vim:90-92]()

### Capability Detection

At script load time, `autoload/copilot.vim` sets three script-local flags:

| Variable | Condition | Meaning |
|---|---|---|
| `s:has_nvim_ghost_text` | `has('nvim-0.8')` | Neovim 0.8+ extmark API available |
| `s:has_vim_ghost_text` | `has('patch-9.0.0185') && has('textprop')` | Vim 9.0.0185+ with text properties |
| `s:has_ghost_text` | either of the above | Any ghost text support present |

If neither flag is set, `copilot#Schedule()` calls `copilot#Clear()` immediately and no rendering is attempted.

Sources: [autoload/copilot.vim:3-6](), [autoload/copilot.vim:412-421]()

### Implementation Details

**Neovim path** (`s:has_nvim_ghost_text`): `s:UpdatePreview()` calls `nvim_buf_set_extmark` on the namespace returned by `copilot#NvimNs()`. It uses a fixed extmark id of `1`. The first suggestion line is placed with `virt_text_pos = 'overlay'`; subsequent lines use `virt_lines`. The `hl_mode` is set to `'combine'`. Clearing calls `nvim_buf_del_extmark` on the same namespace and id.

**Vim path** (`s:has_vim_ghost_text`): Text property types `CopilotSuggestion` and `CopilotAnnotation` are registered at startup via `prop_type_add`. `s:UpdatePreview()` calls `prop_add` for inline text and uses `text_align: 'below'` for continuation lines. Clearing calls `prop_remove` with `all: v:true` for each type.

Both paths share the same two highlight group names:

| Highlight Group | Role |
|---|---|
| `CopilotSuggestion` (`s:hlgroup`) | Suggested text content |
| `CopilotAnnotation` (`s:annot_hlgroup`) | Cycle position indicator, e.g. `(2/5)` or `(1/…)` |

The annotation shows `(1/…)` while an additional cycling request is in flight (`b:_copilot.cycling_callbacks` exists), and `(N/M)` once all cycling results are received.

Sources: [autoload/copilot.vim:8-16](), [autoload/copilot.vim:297-371]()

### Ghost Text Rendering Sequence

**Sequence: keystroke → ghost text display**

```mermaid
sequenceDiagram
    participant U as "User"
    participant E as "Vim/Neovim"
    participant core as "autoload/copilot.vim"
    participant disp as "s:UpdatePreview()"

    U->>E: "types in insert mode (CursorMovedI)"
    E->>core: "copilot#OnCursorMovedI()"
    core->>core: "copilot#Schedule() — starts timer (g:copilot_idle_delay ms)"
    core->>core: "s:Trigger() — copilot#Suggest()"
    core->>core: "copilot#Complete() — sends LSP request, registers s:HandleTriggerResult"
    core->>disp: "s:HandleTriggerResult() → s:UpdatePreview()"
    disp->>E: "nvim_buf_set_extmark / prop_add"
    U->>core: "presses Tab → copilot#Accept()"
    core->>disp: "s:ClearPreview()"
    core->>E: "inserts suggestion text via s:suggestion_text"
```

Sources: [autoload/copilot.vim:374-401](), [autoload/copilot.vim:403-421](), [autoload/copilot.vim:483-529]()

## Completions Panel

The completions panel opens a dedicated buffer displaying multiple suggestions at once. It is opened via `:Copilot panel` which calls `copilot#panel#Open()`.

**Panel Component Map**

```mermaid
flowchart TD
    subgraph "autoload/copilot/panel.vim"
        open["copilot#panel#Open(opts)"]
        init["s:Initialize(state)"]
        render["s:Render(state)"]
        partial["s:PartialResult(state, value)"]
        workdone["s:WorkDone(state, value)"]
        accept["copilot#panel#Accept(at)"]
        bufread["s:BufReadCmd() — autocmd BufReadCmd copilot:///panel/*"]
    end

    subgraph "syntax/copilotpanel.vim"
        synheader["syn region copilotpanelHeader"]
        synitem["syn region copilotpanelItem (matchgroup=copilotpanelSeparator)"]
        syninc["syn include @copilotpanelLanguageTop"]
    end

    subgraph "Panel Buffer (copilot:///panel/N)"
        header["Status header line"]
        sep["s:separator (72 × U+2500)"]
        body["Suggestion text (insertText)"]
    end

    open -->|"split copilot:///panel/N"| bufread
    open --> init
    open --> render
    open -->|"LSP: textDocument/copilotPanelCompletion"| partial
    partial --> render
    workdone --> render
    render --> header
    render --> sep
    render --> body
    init -->|"nmap <CR>"| accept
    init -->|"nmap [[ / ]]"| render
    synheader -.->|"hi link PreProc"| header
    synitem -.->|"hi link Comment (separator)"| sep
    syninc -.->|"embedded language syntax"| body
```

Sources: [autoload/copilot/panel.vim:1-173](), [syntax/copilotpanel.vim:1-19]()

### Panel Buffer and Lifecycle

When `copilot#panel#Open()` is called, it:

1. Increments `s:panel_id` and forms the buffer name `copilot:///panel/{id}`.
2. Sends a `textDocument/copilotPanelCompletion` LSP request with `partialResultToken` pointing to `s:PartialResult` and `workDoneToken` pointing to `s:WorkDone`.
3. Opens the buffer in a split, triggering the `BufReadCmd` autocmd which calls `s:BufReadCmd()`.
4. Sets the buffer filetype to `copilotpanel.{sourceft}` (e.g. `copilotpanel.python`), or `copilotpanel` if the source filetype is empty or causes an error.

Partial results stream in via `s:PartialResult`, which appends items to `state.items` and calls `s:Render` after each batch. `s:WorkDone` updates the progress percentage and also triggers a re-render.

Sources: [autoload/copilot/panel.vim:112-133](), [autoload/copilot/panel.vim:145-168](), [autoload/copilot/panel.vim:50-64]()

### Panel Layout

`s:Render()` populates the panel buffer with:

1. A status line: `"Synthesizing N completions"` (in progress) or `"Synthesized N completions"` (complete), or an error message.
2. An instruction line if there are results: `"Press <CR> on a completion to accept"`.
3. For each item: a separator line (`s:separator` = 72 × `─`) followed by the full suggestion text. The first line is prefixed with the source line content up to the completion start character.

The separator used is `repeat('─', 72)` (U+2500 BOX DRAWINGS LIGHT HORIZONTAL). Navigation mappings `[[` and `]]` use `search('^─\{9,}\n.', ...)` to jump between separators.

Sources: [autoload/copilot/panel.vim:7](), [autoload/copilot/panel.vim:9-48](), [autoload/copilot/panel.vim:119-121]()

### Panel Navigation and Interaction

| Key | Mapping | Action |
|---|---|---|
| `<CR>` | `copilot#panel#Accept()` | Accept completion under cursor; inserts into original buffer, closes panel |
| `[[` | `search('^─\{9,}\n.', 'bWe')` | Jump to previous completion |
| `]]` | `search('^─\{9,}\n.', 'We')` | Jump to next completion |

`copilot#panel#Accept()` counts `s:separator` lines above the cursor to determine which item in `state.items` was selected, performs the buffer edit in the original buffer, calls `copilot#Request('workspace/executeCommand', item.command)`, closes the panel with `bwipeout`, and returns focus to the source window.

Sources: [autoload/copilot/panel.vim:66-110](), [autoload/copilot/panel.vim:119-121]()

### Panel Syntax Highlighting

The file `syntax/copilotpanel.vim` is loaded automatically when the panel buffer's filetype is set to `copilotpanel` or `copilotpanel.{lang}`.

| Syntax Item | Type | Linked Highlight |
|---|---|---|
| `copilotpanelHeader` | region from `\%^` to `^─\@=` | `PreProc` |
| `copilotpanelSeparator` | matchgroup of `copilotpanelItem` | `Comment` |
| `copilotpanelItem` | region from separator to next separator or EOF | inherits `@copilotpanelLanguageTop` |

When the filetype is `copilotpanel.{lang}` (e.g. `copilotpanel.python`), `syntax/copilotpanel.vim` runs `syn include @copilotpanelLanguageTop syntax/{lang}.vim` so that completion bodies are syntax-highlighted in the source language.

Sources: [syntax/copilotpanel.vim:1-19](), [autoload/copilot/panel.vim:113-114]()

## Status and Error Messages

The `s:Echo()` function adapts message display based on the editor:
- **Neovim with `&cmdheight == 0`**: calls `vim.notify(msg, v:null, {title: 'GitHub Copilot'})`.
- **All other cases**: uses the standard `echo` command.

`s:commands.status()` reports the enabled state, any client errors or warnings, and calls `s:EnabledStatusMessage()` which maps the return value of `s:BufferDisabled()` to a human-readable reason string. For the full list of `:Copilot` subcommands, see page 1.3.

Sources: [autoload/copilot.vim:18-24](), [autoload/copilot.vim:564-624]()

## Keybindings and User Interaction

Default insert-mode mappings set up by `plugin/copilot.vim`:

| Key | `<Plug>` target | Function |
|---|---|---|
| `<Tab>` | `(copilot-accept)` | `copilot#Accept()` |
| `<C-]>` | `(copilot-dismiss)` | `copilot#Dismiss()` |
| `<M-]>` | `(copilot-next)` | `copilot#Next()` |
| `<M-[>` | `(copilot-previous)` | `copilot#Previous()` |
| `<M-\>` | `(copilot-suggest)` | `copilot#Suggest()` |
| `<M-Right>` | `(copilot-accept-word)` | `copilot#AcceptWord()` |
| `<M-C-Right>` | `(copilot-accept-line)` | `copilot#AcceptLine()` |

**Tab Key Handling**: Setting `g:copilot_no_tab_map` suppresses the `<Tab>` mapping entirely. When no suggestion is displayed, `copilot#Accept()` falls back to `g:copilot_tab_fallback` (default: `<C-N>` if `pumvisible()`, else `\t`). For details on customizing these bindings, see page 5.2.

**Partial acceptance**: `copilot#AcceptWord()` calls `copilot#Accept('', '\%(\k\@!.\)*\k*')` and `copilot#AcceptLine()` calls `copilot#Accept("\r", "[^\n]\\+")`, both using the regex-pattern variant of `copilot#Accept()`.

Sources: [autoload/copilot.vim:483-537]()

## Data Flow: From Suggestion to Display

**Full round-trip: suggestion request → ghost text → acceptance**

```mermaid
sequenceDiagram
    participant U as "User"
    participant core as "autoload/copilot.vim"
    participant client as "autoload/copilot/client.vim"
    participant lsp as "Copilot Language Server"

    U->>core: "CursorMovedI → copilot#OnCursorMovedI()"
    core->>core: "copilot#Schedule() — timer (g:copilot_idle_delay)"
    core->>core: "s:Trigger() → copilot#Suggest()"
    core->>core: "copilot#Complete() — stores request in b:_copilot.first"
    core->>client: "client.Request('textDocument/inlineCompletion', params)"
    client->>lsp: "LSP request"
    lsp-->>client: "LSP response {items: [...]}"
    client->>core: "s:HandleTriggerResult(state, result)"
    core->>core: "state.suggestions = result.items; state.choice = 0"
    core->>core: "s:UpdatePreview() → nvim_buf_set_extmark / prop_add"
    U->>core: "Tab → copilot#Accept()"
    core->>core: "s:ClearPreview()"
    core->>core: "s:suggestion_text = text; TextQueuedForInsertion()"
    core->>client: "Notify('textDocument/didPartiallyAcceptCompletion')"
    U->>core: "M-] → copilot#Next() → s:GetSuggestionsCycling()"
    core->>core: "s:Advance(1, context) → s:UpdatePreview()"
```

Sources: [autoload/copilot.vim:155-187](), [autoload/copilot.vim:259-284](), [autoload/copilot.vim:374-401](), [autoload/copilot.vim:483-529]()

## UI Configuration Options

The plugin provides several configuration options that affect the UI behavior:

| Option | Purpose | Default |
|--------|---------|---------|
| `g:copilot_enabled` | Global enable/disable | `1` (enabled) |
| `g:copilot_filetypes` | Control which filetypes show suggestions | Varies by filetype |
| `g:copilot_hide_during_completion` | Hide suggestions during completion menu | `1` (enabled) |
| `g:copilot_idle_delay` | Delay before showing suggestions (ms) | `45` |
| `g:copilot_no_tab_map` | Disable Tab key mapping | Not set |
| `g:copilot_no_maps` | Disable all keymaps | Not set |
| `g:copilot_tab_fallback` | Fallback function for Tab key | Default Tab behavior |

Users can configure these options in their Vim configuration files to customize the behavior of the UI components.

Sources: [autoload/copilot.vim:121-149](), [autoload/copilot.vim:189-191](), [autoload/copilot.vim:415-416](), [plugin/copilot.vim:24-25]()

---

# Page: Core Functionality

# Core Functionality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoload/copilot.vim](autoload/copilot.vim)
- [autoload/copilot/client.vim](autoload/copilot/client.vim)

</details>



This page introduces the five primary functional systems of the copilot.vim plugin and serves as an index to their detailed documentation in sections 3.1–3.5. For the broader architectural context—how the VimL plugin layer and the bundled Node.js language server are organized and communicate—see [Architecture Overview](#2). For user-facing configuration variables, see [Configuration and Customization](#5).

The plugin's runtime logic is concentrated in two VimL files:

| File | Role |
|------|------|
| `autoload/copilot.vim` | Suggestion scheduling, ghost text rendering, user commands, autocmd event handlers |
| `autoload/copilot/client.vim` | LSP client lifecycle, request/response routing, buffer document synchronization |

Three supporting files provide auxiliary capabilities: `autoload/copilot/panel.vim` (completion panel UI), `autoload/copilot/handlers.vim` (LSP notification dispatch), and `autoload/copilot/logger.vim` (structured logging).

---

## Functional Systems

| Subsystem | Section | Primary File | Key Public Functions |
|-----------|---------|-------------|---------------------|
| Suggestion System | [§3.1](#3.1) | `autoload/copilot.vim` | `copilot#Schedule()`, `copilot#Complete()`, `copilot#Accept()`, `copilot#AcceptWord()`, `copilot#AcceptLine()`, `copilot#Next()`, `copilot#Previous()`, `copilot#Dismiss()` |
| Client Management | [§3.2](#3.2) | `autoload/copilot/client.vim` | `copilot#client#New()`, `copilot#client#Cancel()`, `copilot#client#Result()`, `copilot#client#LspResponse()` |
| Panel Interface | [§3.3](#3.3) | `autoload/copilot/panel.vim` | `copilot#panel#Open()` |
| Event Handling | [§3.4](#3.4) | `plugin/copilot.vim` | `copilot#OnCursorMovedI()`, `copilot#OnInsertEnter()`, `copilot#OnInsertLeavePre()`, `copilot#OnFileType()`, `copilot#OnBufEnter()`, `copilot#OnCompleteChanged()` |
| Logging | [§3.5](#3.5) | `autoload/copilot/logger.vim` | `copilot#logger#Debug()`, `copilot#logger#Info()`, `copilot#logger#Warn()`, `copilot#logger#Error()`, `copilot#logger#Exception()` |

Sources: [autoload/copilot.vim:1-860](), [autoload/copilot/client.vim:1-849]()

---

## Functional System Map

The following diagram maps each functional system to its primary code entities and shows the major call-flow relationships between them.

**Diagram: Functional Systems, Code Entities, and Cross-System Calls**

```mermaid
graph TD
    subgraph EventLayer ["Event Handling — plugin/copilot.vim"]
        onCursor["copilot#OnCursorMovedI()"]
        onInsert["copilot#OnInsertEnter()"]
        onLeave["copilot#OnInsertLeavePre()"]
        onFileType["copilot#OnFileType()"]
        onBufEnter["copilot#OnBufEnter()"]
        onCompleteChanged["copilot#OnCompleteChanged()"]
    end

    subgraph SuggestLayer ["Suggestion System — autoload/copilot.vim"]
        schedule["copilot#Schedule()"]
        suggestFn["copilot#Suggest()"]
        completeFn["copilot#Complete()"]
        updatePreview["s:UpdatePreview()"]
        acceptFn["copilot#Accept()"]
        nextprev["copilot#Next() / copilot#Previous()"]
        clearFn["copilot#Clear()"]
        bstate["b:_copilot state dict"]
    end

    subgraph ClientLayer ["Client Management — autoload/copilot/client.vim"]
        clientNew["copilot#client#New()"]
        requestFn["instance.Request()"]
        attachFn["instance.Attach()"]
        notifyFn["instance.Notify()"]
        sinstances["s:instances registry"]
    end

    subgraph PanelLayer ["Panel Interface — autoload/copilot/panel.vim"]
        panelOpen["copilot#panel#Open()"]
        cmdPanel["s:commands.panel()"]
    end

    subgraph LogLayer ["Logging — autoload/copilot/logger.vim"]
        logFns["copilot#logger#Debug / Info / Warn / Error / Exception()"]
    end

    onCursor --> schedule
    onInsert --> schedule
    onCompleteChanged --> schedule
    onLeave --> clearFn
    onFileType --> attachFn
    onBufEnter --> notifyFn

    schedule --> suggestFn
    suggestFn --> completeFn
    completeFn --> requestFn
    completeFn --> updatePreview
    acceptFn --> updatePreview
    nextprev --> updatePreview
    clearFn --> updatePreview
    updatePreview --> bstate

    requestFn --> clientNew
    attachFn --> clientNew
    clientNew --> sinstances

    cmdPanel --> panelOpen

    logFns -.-> schedule
    logFns -.-> completeFn
    logFns -.-> clientNew
```

Sources: [autoload/copilot.vim:391-421](), [autoload/copilot.vim:155-187](), [autoload/copilot.vim:306-372](), [autoload/copilot/client.vim:684-799]()

---

## Central Data Structures

### `b:_copilot` — Buffer-Local Suggestion State

The suggestion system tracks per-buffer state in the `b:_copilot` dictionary. It is created by `copilot#Complete()` and is read and written by most other functions in the suggestion lifecycle.

| Key | Set by | Purpose |
|-----|--------|---------|
| `target` | `copilot#Complete()` | `[bufnr, changedtick, line, col]` — uniquely identifies the buffer position of this request; used to avoid duplicate requests |
| `params` | `copilot#Complete()` | Full LSP parameter dict for `textDocument/inlineCompletion` |
| `first` | `copilot#Complete()` | Request handle for the initial auto-triggered completion |
| `suggestions` | `s:HandleTriggerResult()` | List of completion items received from the language server |
| `choice` | `s:HandleTriggerResult()`, `s:Advance()` | Index into `suggestions` of the currently displayed item |
| `cycling` | `s:GetSuggestionsCycling()` | Request handle for the secondary invoked-trigger request |
| `cycling_callbacks` | `s:GetSuggestionsCycling()` | Callbacks waiting for the cycling request to resolve |
| `error` | `s:HandleTriggerError()` | Error response dict if the request failed |

Sources: [autoload/copilot.vim:155-187](), [autoload/copilot.vim:230-276](), [autoload/copilot.vim:374-389]()

### `s:instances` — Active Client Registry

`autoload/copilot/client.vim` maintains `s:instances`, a dictionary keyed by client ID, that maps each active language server connection to its instance dictionary. The functions `copilot#client#LspResponse()`, `copilot#client#LspInit()`, and `copilot#client#LspExit()` use this registry to route Neovim LSP callbacks back to the correct instance.

Sources: [autoload/copilot/client.vim:11-13](), [autoload/copilot/client.vim:417-437]()

---

## Inline Suggestion Lifecycle

The following sequence traces the exact function calls involved from a keypress to a rendered ghost text suggestion and its acceptance.

**Diagram: copilot#Schedule → copilot#Complete → s:UpdatePreview → copilot#Accept**

```mermaid
sequenceDiagram
    participant autocmds as "Vim Autocmds (plugin/copilot.vim)"
    participant core as "autoload/copilot.vim"
    participant client as "autoload/copilot/client.vim"
    participant lsp as "Language Server"
    participant user as "User"

    autocmds->>core: copilot#OnCursorMovedI()
    core->>core: copilot#Schedule() — timer_start(g:copilot_idle_delay)
    Note over core: s:Trigger() fires after idle delay; mode check ensures insert mode
    core->>core: copilot#Suggest()
    core->>core: copilot#Complete(s:HandleTriggerResult, s:HandleTriggerError)
    Note over core: request stored in b:_copilot.first; params include position + triggerKind
    core->>client: instance.Request("textDocument/inlineCompletion", params)
    client->>lsp: LSP request over stdio or via vim.lsp
    lsp-->>client: result with items list
    client-->>core: s:HandleTriggerResult(state, result)
    Note over core: items stored in b:_copilot.suggestions; b:_copilot.choice = 0
    core->>core: s:UpdatePreview()
    Note over core: Neovim: nvim_buf_set_extmark() / Vim: prop_add()
    core-->>user: ghost text appears with CopilotSuggestion highlight

    user->>core: copilot#Accept() — triggered by Tab keymap
    core->>core: s:ClearPreview(); sets s:suggestion_text
    core->>client: instance.Notify("textDocument/didPartiallyAcceptCompletion")
    core-->>user: suggestion text inserted via CTRL-R expression register
```

Sources: [autoload/copilot.vim:403-421](), [autoload/copilot.vim:155-187](), [autoload/copilot.vim:306-372](), [autoload/copilot.vim:483-529](), [autoload/copilot.vim:374-380]()

---

## User Command Dispatch

The `:Copilot` ex command is handled by `copilot#Command()`, which resolves the subcommand name, looks it up in the `s:commands` dictionary, and calls the matched handler.

| Subcommand | Handler in `s:commands` | Effect |
|-----------|------------------------|--------|
| `setup` / `auth` / `signin` | `s:commands.setup()` | GitHub OAuth device flow via `signIn` LSP call |
| `signout` | `s:commands.signout()` | Calls `signOut` on the language server |
| `status` | `s:commands.status()` | Reports enabled/disabled state and server health |
| `enable` | `s:commands.enable()` | Sets `g:copilot_enabled = 1` |
| `disable` | `s:commands.disable()` | Sets `g:copilot_enabled = 0` |
| `panel` | `s:commands.panel()` | Opens completion panel via `copilot#panel#Open()` |
| `model` | `s:commands.model()` | Requests `copilot/models`; sets `g:copilot_settings.selectedCompletionModel` |
| `version` | `s:commands.version()` | Prints plugin, editor, language server, and Node.js versions |
| `restart` | `s:commands.restart()` | Calls `s:Stop()` then `s:Start()` |
| `upgrade` | `s:commands.upgrade()` | Sets `g:copilot_version = 'latest'`, restarts the server |
| `log` | `s:commands.log()` | Opens `copilot:///log` in a split |
| `help` | `s:commands.help()` | Opens Vim help for the given Copilot topic |

When `:Copilot` is run with no subcommand, `copilot#Command()` automatically selects `restart`, `setup`, or `status` based on the current server state and auth status.

Sources: [autoload/copilot.vim:562-859]()

---

## Subsystem Summaries

### Suggestion System — [§3.1](#3.1)

Implements the full inline completion lifecycle. `copilot#Schedule()` debounces requests with a timer (default 45 ms, configurable via `g:copilot_idle_delay`). `copilot#Complete()` fires the `textDocument/inlineCompletion` LSP request and stores the handle in `b:_copilot.first`. `s:UpdatePreview()` renders ghost text using `nvim_buf_set_extmark()` (Neovim, highlight group `CopilotSuggestion`) or `prop_add()` (Vim, text property type `CopilotSuggestion`). Acceptance is handled by `copilot#Accept()` (full), `copilot#AcceptWord()` (one word), and `copilot#AcceptLine()` (one line). Cycling through alternatives uses `copilot#Next()` and `copilot#Previous()`, which lazily issue a second `textDocument/inlineCompletion` request with `triggerKind = s:inline_invoked`.

### Client Management — [§3.2](#3.2)

`copilot#client#New()` constructs the LSP client instance dict, selecting between the Vim job-based path (`job_start`, `s:VimRequest`, `s:VimAttach`) and the Neovim path (`vim.lsp` via `lua/_copilot.lua`, `s:NvimRequest`, `s:NvimAttach`) at runtime. The instance manages the LSP `initialize` handshake, buffer document sync (`textDocument/didOpen`, `didChange`, `didClose`), progress token callbacks, request cancellation via `$/cancelRequest`, and clean shutdown. All active instances are tracked in `s:instances`.

### Panel Interface — [§3.3](#3.3)

`copilot#panel#Open()` opens a dedicated buffer that displays multiple completion candidates streamed from the language server via the `textDocument/copilotPanelCompletion` method. Partial results are shown as they arrive. The user can accept a selected completion back into the originating buffer.

### Event Handling — [§3.4](#3.4)

`plugin/copilot.vim` registers Vim autocommands that invoke the `copilot#On*()` family of functions. Key events: `CursorMovedI` calls `copilot#OnCursorMovedI()` → `copilot#Schedule()`; `InsertEnter` calls `copilot#OnInsertEnter()` → `copilot#Schedule()`; `InsertLeavePre` calls `copilot#OnInsertLeavePre()` → `copilot#Clear()`; `FileType` calls `copilot#OnFileType()` to attach eligible buffers to the client; `BufEnter` calls `copilot#OnBufEnter()` → `textDocument/didFocus`; `CompleteChanged` calls `copilot#OnCompleteChanged()`, which hides the suggestion or reschedules based on `g:copilot_hide_during_completion`.

### Logging — [§3.5](#3.5)

`autoload/copilot/logger.vim` provides four severity levels (`Debug`, `Info`, `Warn`, `Error`) and an `Exception` helper that captures `v:exception` and `v:throwpoint`. Log entries accumulate in a ring buffer (size controlled by `g:copilot_log_history`) and are accessible via the virtual `copilot:///log` buffer opened with `:Copilot log`. Setting `g:copilot_debug` enables verbose output. Exceptions are also forwarded as telemetry notifications to the language server.

---

# Page: Suggestion System

# Suggestion System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoload/copilot.vim](autoload/copilot.vim)
- [autoload/copilot/client.vim](autoload/copilot/client.vim)
- [lua/_copilot.lua](lua/_copilot.lua)

</details>



## Purpose and Scope

This page explains how the inline suggestion pipeline works end-to-end: how editor events trigger requests, how requests are scheduled and sent to the language server, how suggestions are stored and rendered as ghost text, and how the user accepts, dismisses, or cycles through suggestions.

For language server internals see page 4. For LSP client lifecycle details see page 3.2. For event dispatching see page 3.4.

## Overview

The suggestion system is a core component of GitHub Copilot for Vim, providing real-time AI-powered code completions as users type. The system uses LSP (Language Server Protocol) to communicate with the Copilot language server which generates the actual suggestions.

```mermaid
flowchart TB
    subgraph "User Interface"
        Edit["User Edits Document"]
        GhostText["Ghost Text Display"]
        Accept["Accept Suggestion"]
    end
    
    subgraph "Core Suggestion System"
        EventHandler["Editor Event Handlers"]
        SuggestionScheduler["Suggestion Scheduler"]
        Request["LSP Request Handler"]
        Process["Suggestion Processor"]
        Display["Display Manager"]
    end
    
    subgraph "Language Server"
        LSP["Copilot Language Server"]
    end
    
    Edit --> EventHandler
    EventHandler --> SuggestionScheduler
    SuggestionScheduler --> Request
    Request --> LSP
    LSP --> Process
    Process --> Display
    Display --> GhostText
    GhostText --> Accept
    Accept --> Edit
```

Sources: [autoload/copilot.vim:391-421](), [autoload/copilot.vim:155-187]()

## Suggestion Request Flow

### Event Triggers

The suggestion system is event-driven, responding to Vim autocmd events dispatched through `autoload/copilot.vim`.

**Event handler to scheduling function mapping:**

| Vim Event | Handler Function | Action |
|---|---|---|
| `InsertEnter` | `copilot#OnInsertEnter()` | Calls `copilot#Schedule()` |
| `CursorMovedI` | `copilot#OnCursorMovedI()` | Calls `copilot#Schedule()` |
| `CompleteChanged` | `copilot#OnCompleteChanged()` | Calls `copilot#Schedule()` or `copilot#Clear()` depending on `g:copilot_hide_during_completion` |
| `InsertLeavePre` | `copilot#OnInsertLeavePre()` | Calls `copilot#Clear()` and `s:ClearPreview()` |

Sources: [autoload/copilot.vim:448-467]()

**Event triggers → scheduling → request pipeline (code entity view):**

```mermaid
flowchart LR
    subgraph "Editor Events"
        IE["InsertEnter"]
        CMI["CursorMovedI"]
        CC["CompleteChanged"]
    end

    subgraph "autoload/copilot.vim"
        OnIE["copilot#OnInsertEnter()"]
        OnCMI["copilot#OnCursorMovedI()"]
        OnCC["copilot#OnCompleteChanged()"]
        Schedule["copilot#Schedule()"]
        Trigger["s:Trigger()"]
        Suggest["copilot#Suggest()"]
        Complete["copilot#Complete()"]
        g_timer["g:_copilot_timer"]
    end

    IE --> OnIE --> Schedule
    CMI --> OnCMI --> Schedule
    CC --> OnCC --> Schedule
    Schedule -- "timer_start(delay)" --> g_timer
    g_timer -- "fires after g:copilot_idle_delay ms" --> Trigger
    Trigger --> Suggest --> Complete
```

Sources: [autoload/copilot.vim:448-467](), [autoload/copilot.vim:403-421](), [autoload/copilot.vim:391-401]()

### Suggestion Scheduling

`copilot#Schedule()` [autoload/copilot.vim:412-421]() debounces suggestion requests using a timer stored in `g:_copilot_timer`. Each call cancels any existing timer and starts a new one with a delay of `g:copilot_idle_delay` milliseconds (default: 45).

`s:Trigger()` [autoload/copilot.vim:403-410]() is the timer callback. It validates that the buffer, timer ID, and mode (`'i'`) have not changed since the timer was started before calling `copilot#Suggest()`.

### Request Formation

`copilot#Complete()` [autoload/copilot.vim:155-187]() deduplicates requests by checking the current `[bufnr, changedtick, line, col]` target against `b:_copilot.target`. If the target is unchanged, the existing request is reused. Otherwise, it cancels prior requests and sends a new `textDocument/inlineCompletion` LSP request.

The LSP request parameters built in `copilot#Complete()`:

| Parameter | Value |
|---|---|
| `textDocument.uri` | `bufnr('')` (resolved to URI by `s:PreprocessParams`) |
| `position` | `copilot#util#AppendPosition()` |
| `formattingOptions.insertSpaces` | `&expandtab` |
| `formattingOptions.tabSize` | `shiftwidth()` |
| `context.triggerKind` | `s:inline_automatic` (2) for automatic, `s:inline_invoked` (1) for cycling |

Sources: [autoload/copilot.vim:155-187](), [autoload/copilot.vim:152-153]()

## Suggestion Storage and Processing

### Data Structures

Per-buffer suggestion state is stored in `b:_copilot`, a dict set by `copilot#Complete()` [autoload/copilot.vim:172-177]() and consumed throughout the suggestion pipeline.

**`b:_copilot` dict fields:**

| Field | Type | Description |
|---|---|---|
| `target` | `[bufnr, changedtick, line, col]` | Identifies the buffer position for which this request was made |
| `params` | dict | The raw LSP request params sent to the server |
| `first` | request object | The initial `textDocument/inlineCompletion` request |
| `cycling` | request object | A follow-up request sent when cycling (uses `triggerKind = s:inline_invoked`) |
| `cycling_callbacks` | list | Callbacks queued while the cycling request is in-flight |
| `suggestions` | list | Suggestion items received from the server |
| `choice` | number | Index of the currently displayed suggestion in `suggestions` |

`g:_copilot_last` is updated to point to the current `b:_copilot` on each new request, useful for debugging [autoload/copilot.vim:176]().

Sources: [autoload/copilot.vim:155-187](), [autoload/copilot.vim:242-257]()

### Processing Results

`s:HandleTriggerResult()` [autoload/copilot.vim:374-380]() is registered as the success callback for the `first` request. It populates `b:_copilot.suggestions` with items from the response (accepting either a bare list or a dict with an `items` key), sets `choice` to 0, then calls `s:UpdatePreview()`.

`s:HandleTriggerError()` [autoload/copilot.vim:382-389]() handles failures by setting `suggestions` to an empty list and recording the error, then also calls `s:UpdatePreview()`.

```mermaid
flowchart TB
    LSP["textDocument/inlineCompletion response"]
    HandleResult["s:HandleTriggerResult(state, result)"]
    HandleError["s:HandleTriggerError(state, result)"]
    UpdateState["b:_copilot.suggestions = items\nb:_copilot.choice = 0"]
    UpdatePreview["s:UpdatePreview()"]

    LSP -- "success" --> HandleResult --> UpdateState --> UpdatePreview
    LSP -- "error" --> HandleError --> UpdatePreview
```

Sources: [autoload/copilot.vim:374-389]()

## Ghost Text Display

### Display System

`s:UpdatePreview()` [autoload/copilot.vim:306-372]() is the central rendering function. It calls `s:SuggestionTextWithAdjustments()` to retrieve the current suggestion text, then renders it using editor-specific APIs.

**Ghost text rendering pipeline:**

```mermaid
flowchart TB
    UpdatePreview["s:UpdatePreview()"]
    GetText["s:SuggestionTextWithAdjustments()"]
    ClearPreview["s:ClearPreview()"]
    Annot["compute annotation string\ne.g. (1/…) or (2/4)"]

    subgraph "Neovim path (s:has_nvim_ghost_text)"
        NsId["copilot#NvimNs() namespace"]
        Extmark["nvim_buf_set_extmark()\nvirt_text / virt_lines"]
    end

    subgraph "Vim path (s:has_vim_ghost_text)"
        PropType["prop_type_add(CopilotSuggestion)\nprop_type_add(CopilotAnnotation)"]
        PropAdd["prop_add() with text="]
    end

    Notify["copilot#Notify('textDocument/didShowCompletion', {item})"]

    UpdatePreview --> GetText
    GetText -- "empty or no ghost text support" --> ClearPreview
    GetText -- "has text" --> Annot
    Annot --> Extmark
    Annot --> PropAdd
    UpdatePreview --> Notify
```

Ghost text availability is determined at startup [autoload/copilot.vim:3-6]():
- `s:has_nvim_ghost_text`: Neovim ≥ 0.8
- `s:has_vim_ghost_text`: Vim ≥ 9.0.0185 with `+textprop`

Two highlight groups are used: `CopilotSuggestion` for suggestion text and `CopilotAnnotation` for the count indicator.

After rendering, `s:UpdatePreview()` sends a `textDocument/didShowCompletion` notification to the language server with the displayed item [autoload/copilot.vim:368]().

Sources: [autoload/copilot.vim:3-16](), [autoload/copilot.vim:297-372]()

### Ghost Text Adjustments

`s:SuggestionTextWithAdjustments()` [autoload/copilot.vim:193-227]() retrieves the currently selected suggestion from `b:_copilot.suggestions[b:_copilot.choice]` and computes display values:

- **Guards**: returns empty result if not in insert/replace mode, if `pumvisible()` and `s:HideDuringCompletion()`, or if `b:_copilot.suggestions` does not exist.
- **`choice.range`**: the suggestion's replacement range; `range.start` must match the current line.
- **Indentation adjustment (`outdent`)**: if the current line is all-whitespace, the leading whitespace of the suggestion is trimmed to align with what the user has typed.
- **Delete range**: characters between the cursor and `choice.range.end.character` that will be overwritten on acceptance.
- **Return value**: `[text, outdentSize, delete_chars, choice_item]`

`copilot#GetDisplayedSuggestion()` [autoload/copilot.vim:286-295]() wraps this and returns a dict with keys `text`, `outdentSize`, `deleteSize`, `deleteChars`, and `item`.

Sources: [autoload/copilot.vim:193-227](), [autoload/copilot.vim:286-295]()

### Annotation Indicator

When cycling is active, `s:UpdatePreview()` appends an annotation string alongside the ghost text [autoload/copilot.vim:317-323]():

| State | Annotation |
|---|---|
| Cycling request in-flight (`cycling_callbacks` exists) | `(1/…)` |
| Cycling complete | `(n/m)` where n = `choice+1`, m = total suggestions |
| No cycling initiated | *(empty)* |

Sources: [autoload/copilot.vim:317-323]()

## Cycling Between Suggestions

`copilot#Next()` [autoload/copilot.vim:278-280]() and `copilot#Previous()` [autoload/copilot.vim:282-284]() both delegate to `s:GetSuggestionsCycling()` with a partial function: `s:Advance(+1, ...)` or `s:Advance(-1, ...)`.

**Cycling state machine in `s:GetSuggestionsCycling()`** [autoload/copilot.vim:259-276]():

| State | Action |
|---|---|
| `cycling_callbacks` exists (request in-flight) | Append the callback to `cycling_callbacks`; it will fire when the request completes |
| `cycling` exists (request already done) | Invoke the callback immediately |
| `suggestions` exists but no cycling yet | Issue a new `textDocument/inlineCompletion` request with `triggerKind = s:inline_invoked`, store callbacks in `cycling_callbacks` |

`s:GetSuggestionsCyclingCallback()` [autoload/copilot.vim:242-257]() merges the new suggestions into `b:_copilot.suggestions`, deduplicating by `insertText`, then fires all queued `cycling_callbacks`.

`s:Advance()` [autoload/copilot.vim:230-240]() increments or decrements `b:_copilot.choice` modulo the total number of suggestions, then calls `s:UpdatePreview()`.

```mermaid
sequenceDiagram
    participant User
    participant copilot_Next as "copilot#Next()"
    participant GetSuggestionsCycling as "s:GetSuggestionsCycling()"
    participant LSP as "textDocument/inlineCompletion"
    participant GetSuggestionsCyclingCallback as "s:GetSuggestionsCyclingCallback()"
    participant Advance as "s:Advance(+1)"
    participant UpdatePreview as "s:UpdatePreview()"

    User->>copilot_Next: keypress
    copilot_Next->>GetSuggestionsCycling: callback = s:Advance(+1)
    alt "no cycling request yet"
        GetSuggestionsCycling->>LSP: "textDocument/inlineCompletion (triggerKind=1)"
        LSP-->>GetSuggestionsCyclingCallback: result
        GetSuggestionsCyclingCallback->>Advance: invoke callback
    else "request already done"
        GetSuggestionsCycling->>Advance: invoke immediately
    end
    Advance->>UpdatePreview: choice += 1 mod len(suggestions)
```

Sources: [autoload/copilot.vim:230-284]()

## Suggestion Acceptance

### Full Acceptance

`copilot#Accept()` [autoload/copilot.vim:483-529]() is the primary acceptance function, typically bound to `<Tab>`.

**Acceptance flow (code entity view):**

```mermaid
flowchart TB
    TabKey["&lt;Tab&gt; keypress"]
    Accept["copilot#Accept()"]
    GetDisplayed["copilot#GetDisplayedSuggestion()"]
    HasText{"s.text non-empty?"}
    UnletState["unlet! b:_copilot"]
    ClearPreview["s:ClearPreview()"]
    HasCommand{"full accept AND\ns.item.command exists?"}
    ExecCmd["copilot#Request('workspace/executeCommand', item.command)"]
    NotifyPartial["copilot#Notify('textDocument/didPartiallyAcceptCompletion', ...)"]
    QueueText["s:suggestion_text = text"]
    InsertViaExpr["return key sequence using &lt;C-R&gt;&lt;C-R&gt;= or &lt;C-R&gt;&lt;C-O&gt;=\ncopilot#TextQueuedForInsertion()"]
    Fallback["return g:copilot_tab_fallback\nor a:1 callback"]

    TabKey --> Accept --> GetDisplayed --> HasText
    HasText -- "yes" --> UnletState --> ClearPreview --> HasCommand
    HasCommand -- "yes (full accept with command)" --> ExecCmd
    HasCommand -- "no (partial or no command)" --> NotifyPartial
    ExecCmd --> QueueText
    NotifyPartial --> QueueText --> InsertViaExpr
    HasText -- "no" --> Fallback
```

The actual text insertion uses a `<C-R><C-R>=` (or `<C-R><C-O>=` for multiline) expression that calls `copilot#TextQueuedForInsertion()` [autoload/copilot.vim:475-481](), which returns and removes `s:suggestion_text`. The returned key sequence also handles `outdentSize` (leading `<Left><Del>` pairs) and deleted characters [autoload/copilot.vim:511-513]().

If there is no active suggestion, `copilot#Accept()` returns `g:copilot_tab_fallback` (default: `<C-N>` if `pumvisible()`, else `<Tab>`), or calls `a:1` if it is a function.

Sources: [autoload/copilot.vim:483-529](), [autoload/copilot.vim:475-481]()

### Partial Acceptance

Two convenience wrappers restrict what portion of the suggestion is inserted:

| Function | Pattern | Effect |
|---|---|---|
| `copilot#AcceptWord()` | `\%(\k\@!.\)*\k*` | Accepts up to the end of the next word |
| `copilot#AcceptLine()` | `[^\n]\+` | Accepts up to the end of the current line |

Both call `copilot#Accept(fallback, pattern)` [autoload/copilot.vim:531-537](). When a pattern is supplied, `copilot#Accept()` matches the pattern against `s.text` and sends `textDocument/didPartiallyAcceptCompletion` with the accepted UTF-16 length.

Sources: [autoload/copilot.vim:531-537]()

### Dismiss

`copilot#Dismiss()` [autoload/copilot.vim:107-111]() clears all pending requests and the ghost text display without inserting anything. It calls `copilot#Clear()` [autoload/copilot.vim:94-105](), which:
1. Stops the pending `g:_copilot_timer`
2. Cancels the `b:_copilot.first` and `b:_copilot.cycling` requests via `copilot#client#Cancel()`
3. Clears `b:_copilot`
4. Calls `s:UpdatePreview()` (which will render nothing)

Sources: [autoload/copilot.vim:94-111]()

## Complete Suggestion Lifecycle

**End-to-end sequence with code-level function names:**

```mermaid
sequenceDiagram
    participant User
    participant autocmds as "Vim Autocmds"
    participant core as "autoload/copilot.vim"
    participant client as "autoload/copilot/client.vim"
    participant lsp as "Copilot Language Server"

    User->>autocmds: "types character (CursorMovedI)"
    autocmds->>core: "copilot#OnCursorMovedI()"
    core->>core: "copilot#Schedule() — cancel old g:_copilot_timer, start new"
    Note over core: "fires after g:copilot_idle_delay ms"
    core->>core: "s:Trigger() — validate bufnr, timer, mode"
    core->>core: "copilot#Suggest()"
    core->>core: "copilot#Complete() — build params, check b:_copilot.target"
    core->>client: "copilot#Request('textDocument/inlineCompletion', params)"
    client->>lsp: "LSP request"
    lsp-->>client: "LSP response"
    client->>core: "s:HandleTriggerResult(b:_copilot, result)"
    core->>core: "b:_copilot.suggestions = items"
    core->>core: "s:UpdatePreview() — render ghost text"
    core->>client: "copilot#Notify('textDocument/didShowCompletion', {item})"
    core-->>User: "ghost text visible"

    User->>core: "presses &lt;Tab&gt; → copilot#Accept()"
    core->>core: "s:ClearPreview()"
    core->>client: "copilot#Notify('textDocument/didPartiallyAcceptCompletion', ...)"
    core-->>User: "suggestion text inserted via &lt;C-R&gt;&lt;C-R&gt;= expression"

    User->>core: "presses Next → copilot#Next()"
    core->>core: "s:GetSuggestionsCycling(s:Advance(+1))"
    core->>client: "copilot#Request('textDocument/inlineCompletion', {triggerKind=1})"
    client->>lsp: "LSP request"
    lsp-->>core: "s:GetSuggestionsCyclingCallback — merge suggestions"
    core->>core: "s:Advance(+1) → s:UpdatePreview()"
```

Sources: [autoload/copilot.vim:391-421](), [autoload/copilot.vim:155-187](), [autoload/copilot.vim:374-389](), [autoload/copilot.vim:306-372](), [autoload/copilot.vim:483-529](), [autoload/copilot.vim:230-284]()

## Configuration

Configuration variables that affect the suggestion system:

| Variable | Default | Description |
|---|---|---|
| `g:copilot_idle_delay` | `45` | Milliseconds to wait after a cursor event before requesting a suggestion |
| `g:copilot_tab_fallback` | `pumvisible() ? "\<C-N>" : "\t"` | Key(s) returned by `copilot#Accept()` when no suggestion is displayed |
| `g:copilot_hide_during_completion` | `1` | When `1`, `copilot#OnCompleteChanged()` calls `copilot#Clear()` instead of rescheduling while the PUM is visible |
| `g:copilot_filetypes` | (see defaults) | Dict mapping filetype names to `0`/`1`; controls whether suggestions are active per filetype |
| `b:copilot_enabled` | *(unset)* | Buffer-local override: `0` disables, `1` enables regardless of filetype config |
| `b:copilot_disabled` | *(unset)* | Buffer-local override: non-empty disables |

`s:filetype_defaults` [autoload/copilot.vim:113-119]() defines the built-in disabled filetypes (`gitcommit`, `gitrebase`, `hgcommit`, `svn`, `cvs`, `.`).

Sources: [autoload/copilot.vim:113-144](), [autoload/copilot.vim:412-421](), [autoload/copilot.vim:189-191](), [autoload/copilot.vim:515]()

## Summary

The GitHub Copilot suggestion system in the Vim plugin uses a carefully orchestrated event-driven approach to provide real-time code suggestions:

1. Editor events trigger the suggestion system
2. Requests are scheduled with a short delay to avoid excessive requests
3. LSP requests are sent to the Copilot language server
4. Suggestions are processed and stored in buffer-local state
5. Ghost text is displayed using editor-specific implementations
6. Users can cycle through multiple suggestions
7. Accepted suggestions are inserted into the buffer with appropriate adjustments

This architecture balances responsiveness with efficiency, providing a seamless AI-assisted coding experience within Vim and Neovim.

---

# Page: Client Management

# Client Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoload/copilot/client.vim](autoload/copilot/client.vim)
- [autoload/copilot/version.vim](autoload/copilot/version.vim)
- [lua/_copilot.lua](lua/_copilot.lua)

</details>



`autoload/copilot/client.vim` implements the LSP client lifecycle for the Copilot plugin. It handles client instance creation, the LSP initialize handshake, buffer attachment and document synchronization, configuration updates, and shutdown. The Vim and Neovim paths share a common interface but use different underlying transport mechanisms.

For how the client communicates with the language server via LSP, see page 2.3. For how suggestions are requested and rendered, see page 3.1.

## Client Architecture Overview

`copilot#client#New()` creates a single client instance (a VimL dictionary) stored in `s:instances`. The instance fields and methods differ between the Vim and Neovim paths, but expose the same interface to callers.

**Instance state after `copilot#client#New()`:**

| Field | Type | Description |
|---|---|---|
| `id` | number | Process ID (Vim) or LSP client ID (Neovim) |
| `requests` | dict | In-flight requests keyed by request ID |
| `progress` | dict | Progress token callbacks keyed by token |
| `workspaceFolders` | dict | Registered workspace folder URIs |
| `open_buffers` | dict | Vim only: open buffer metadata keyed by `bufnr` |
| `status` | dict | Last `didChangeStatus` notification payload |
| `after_initialized` | list | Callbacks queued until initialization completes |
| `startup_error` | string | Set if initialization fails |
| `serverInfo` | dict | Set after successful LSP `initialize` response |

**Polymorphic methods by editor:**

**Title: Instance method dispatch by editor**
```mermaid
graph TD
    subgraph "Shared Interface (copilot#client#New)"
        Close["Close()"]
        Notify["Notify(method, params)"]
        Request["Request(method, params, ...)"]
        Attach["Attach(bufnr)"]
        IsAttached["IsAttached(bufnr)"]
        DidChangeConfiguration["DidChangeConfiguration()"]
    end

    subgraph "Vim (job_start)"
        VimClose["s:VimClose()"]
        VimNotify["s:VimNotify()"]
        VimRequest["s:VimRequest()"]
        VimAttach["s:VimAttach()"]
        VimIsAttached["s:VimIsAttached()"]
        VimDidChange["s:VimDidChangeConfiguration()"]
    end

    subgraph "Neovim (vim.lsp)"
        NvimClose["s:NvimClose()"]
        NvimNotify["s:NvimNotify()"]
        NvimRequest["s:NvimRequest()"]
        NvimAttach["s:NvimAttach()"]
        NvimIsAttached["s:NvimIsAttached()"]
        NvimDidChange["s:NvimDidChangeConfiguration()"]
    end

    Close -->|"Vim"| VimClose
    Close -->|"Neovim"| NvimClose
    Notify -->|"Vim"| VimNotify
    Notify -->|"Neovim"| NvimNotify
    Request -->|"Vim"| VimRequest
    Request -->|"Neovim"| NvimRequest
    Attach -->|"Vim"| VimAttach
    Attach -->|"Neovim"| NvimAttach
    IsAttached -->|"Vim"| VimIsAttached
    IsAttached -->|"Neovim"| NvimIsAttached
    DidChangeConfiguration -->|"Vim"| VimDidChange
    DidChangeConfiguration -->|"Neovim"| NvimDidChange
```

Sources: [autoload/copilot/client.vim:684-799]()

## Client Creation and Initialization

`copilot#client#New()` is the sole entry point for creating a client. The calling side (in `autoload/copilot.vim`) stores the returned instance and uses it for all subsequent operations.

### Command Resolution (`s:Command`)

Before starting the server, `s:Command()` resolves the Node.js executable and script path. The resolution order is:

1. `g:copilot_command` — explicit command override
2. `g:copilot_version` / `g:copilot_npx` — fetch via `npx` from npm registry
3. Bundled script at `copilot-language-server/dist/language-server.js`

If Node.js is not found in `PATH` (or `g:copilot_node_command` points to a missing binary), `s:Command()` returns an error string and `copilot#client#New()` returns an instance with `startup_error` set immediately.

Sources: [autoload/copilot/client.vim:516-568]()

### Initialization Handshake

**Title: LSP initialization sequence**
```mermaid
sequenceDiagram
    participant core as "autoload/copilot.vim"
    participant clientvim as "copilot#client#New()"
    participant lua as "lua/_copilot.lua"
    participant ls as "language-server.js"

    core->>clientvim: "copilot#client#New()"
    clientvim->>clientvim: "s:Command() — resolve node + script"
    alt "Vim"
        clientvim->>ls: "job_start(command, {in_mode:lsp, out_mode:lsp})"
        clientvim->>ls: "Request('initialize', opts)"
        ls-->>clientvim: "initialize response"
        clientvim->>clientvim: "s:InitializeResult() → s:PostInit()"
    else "Neovim"
        clientvim->>lua: "lsp_start_client(command, name, handler_names, opts, settings)"
        lua->>ls: "vim.lsp.start_client / vim.lsp.start"
        ls-->>lua: "on_init callback"
        lua->>clientvim: "copilot#client#LspInit(id, initialize_result)"
        clientvim->>clientvim: "s:PostInit()"
    end
    clientvim->>clientvim: "s:FlushAfterInitialized() — drain after_initialized queue"
    clientvim-->>core: "instance"
```

`s:PostInit()` stores `serverInfo` from the response and calls `s:FlushAfterInitialized()`, which switches `AfterInitialized` from the queuing variant (`s:AfterInitialized`) to the immediate-execute variant (`s:AlreadyInitialized`) and drains any queued callbacks.

For Vim, `workspace/didChangeConfiguration` is sent immediately after the `initialize` request. For Neovim, settings are passed directly into `vim.lsp.start_client` / `vim.lsp.start` and `did_change_configuration` is called for subsequent updates.

Sources: [autoload/copilot/client.vim:608-619](), [autoload/copilot/client.vim:376-383](), [autoload/copilot/client.vim:746-797](), [lua/_copilot.lua:12-53]()

### Initialization Options

`copilot#client#New()` passes the following to the language server's `initialize` request:

| Field | Source |
|---|---|
| `editorInfo` | `copilot#client#EditorInfo()` — editor name and version |
| `editorPluginInfo` | `copilot#client#EditorPluginInfo()` — `"copilot.vim"` + version from `copilot#version#String()` |
| `copilotIntegrationId` | `g:copilot_integration_id` (optional) |
| `workspaceFolders` | Resolved from `g:copilot_workspace_folders` |

Sources: [autoload/copilot/client.vim:574-587](), [autoload/copilot/client.vim:714-737](), [autoload/copilot/version.vim:1-3]()

## Request/Response Handling

### Request Object (`s:SetUpRequest`)

`s:SetUpRequest()` creates a request dictionary with:

| Field | Description |
|---|---|
| `id` | Request ID (`s:id` counter for Vim; LSP-assigned for Neovim) |
| `method` | LSP method name |
| `params` | Request parameters |
| `status` | `"running"` → `"success"` or `"error"` |
| `resolve` | List of success callbacks |
| `reject` | List of error callbacks |
| `progress` | List of progress token IDs registered for this request |
| `waiting` | Dict of pending timer IDs (for deferred callback dispatch) |
| `Client()` | Returns the owning client instance from `s:instances` |
| `Wait()` | Spin-waits until `status != "running"` |
| `Await()` | Like `Wait()` but returns result or throws on error |
| `Cancel()` | Sends `$/cancelRequest` and rejects the request |

Sources: [autoload/copilot/client.vim:133-164]()

### Request Lifecycle

**Title: Request lifecycle through s:SetUpRequest and s:OnResponse**
```mermaid
flowchart TD
    A["client.Request(method, params, resolve, reject)"]
    B["s:SetUpRequest() — build request dict"]
    C["AfterInitialized() — queue or immediately call s:SendRequest / s:NvimDoRequest"]
    D["s:SendRequest() / s:NvimDoRequest()"]
    E["s:OnResponse(instance, response)"]
    F["resolve callbacks via timer_start(0, s:Callback)"]
    G["s:RejectRequest(request, error)"]
    H["reject callbacks via timer_start(0, s:Callback)"]

    A --> B --> C --> D
    D -->|"Vim: out_cb fires"| E
    D -->|"Neovim: copilot#client#LspResponse()"| E
    E -->|"has result"| F
    E -->|"has error"| G
    G --> H
```

Responses on the Neovim path flow from `lua/_copilot.lua`'s `lsp_request` handler back through `copilot#client#LspResponse()`, which calls `s:OnResponse()`. On Vim, the `out_cb` of `job_start` fires `s:OnMessage()`, which dispatches to `s:OnResponse()` for responses or `s:DispatchMessage()` for server-initiated requests/notifications.

Sources: [autoload/copilot/client.vim:271-279](), [autoload/copilot/client.vim:341-368](), [autoload/copilot/client.vim:432-437](), [lua/_copilot.lua:55-73]()

### Error Codes

| Constant | Code | Meaning |
|---|---|---|
| `s:error_canceled` | `-32800` | Request was cancelled via `$/cancelRequest` |
| `s:error_exit` | `-32097` | Language server process exited |
| `s:error_connection_inactive` | `-32096` | No active job/client when request was sent |

Sources: [autoload/copilot/client.vim:5-7]()

### Progress Tokens

`s:PreprocessParams()` scans request params for keys ending in `Token` whose values are VimL `Funcref`s. It assigns each a numeric token ID in `s:progress_token_id`, registers the callback in `instance.progress`, and replaces the Funcref with the numeric ID before sending. Incoming `$/progress` notifications invoke `s:Progress()`, which looks up and calls the stored callback.

Sources: [autoload/copilot/client.vim:220-237](), [autoload/copilot/client.vim:661-665]()

## Buffer Attachment and Document Sync

`s:PreprocessParams()` also handles `textDocument.uri` fields: if the URI is a buffer number, it calls `instance.Attach(bufnr)` to perform document synchronization before the request is sent.

### Vim: `s:VimAttach`

`s:VimAttach()` implements the LSP document sync protocol directly:

1. Build a doc object: `{uri, version (changedtick), languageId (filetype)}`
2. If the buffer is tracked but its URI or `languageId` changed → send `textDocument/didClose`, remove from `open_buffers`
3. If not tracked → send `textDocument/didOpen` with full buffer text via `s:BufferText()`
4. If tracked and unchanged metadata → send `textDocument/didChange` with full text

Buffer text is built by `s:BufferText()` as `join(getbufline(bufnr, 1, '$'), "\n") . "\n"`.

On buffer unload, the `BufUnload` autocmd in `augroup copilot_close` calls `s:CloseBuffer()`, which sends `textDocument/didClose` and removes the entry from `open_buffers`.

Sources: [autoload/copilot/client.vim:239-265](), [autoload/copilot/client.vim:192-194](), [autoload/copilot/client.vim:830-848]()

### Neovim: `s:NvimAttach`

`s:NvimAttach()` delegates to Neovim's built-in LSP infrastructure via `vim.lsp.buf_attach_client`. Document sync (open/change/close notifications) is handled automatically by Neovim's LSP client. The function returns `{uri, version}` from `vim.uri_from_bufnr` and `vim.lsp.util.buf_versions`.

Sources: [autoload/copilot/client.vim:439-445]()

### Workspace Folder Registration

`s:RegisterWorkspaceFolderForBuffer()` reads `b:workspace_folder` for the buffer, converts it to a URI, and — if not already registered — sends `workspace/didChangeWorkspaceFolders` with an `added` entry. The URI is also stored in `instance.workspaceFolders` to avoid re-registering.

Sources: [autoload/copilot/client.vim:207-218]()

## Editor-Specific Implementations

### Vim Implementation

The Vim path starts the server with `job_start()` using `in_mode: lsp` / `out_mode: lsp`, which handles LSP framing (Content-Length headers) automatically. Three callbacks drive the client state machine:

| Callback | Fires when | Action |
|---|---|---|
| `out_cb` | Message received | `copilot#util#Defer(s:OnMessage, instance, data)` |
| `err_cb` | Stderr line | `s:OnErr()` — logged only if pre-init |
| `exit_cb` | Process exits | `copilot#util#Defer(s:OnExit, instance, code)` |

The `initialize` request and `initialized` notification are sent directly by `copilot#client#New()` on the Vim path after `job_start`. Request IDs come from the module-level `s:id` counter. Outbound messages go through `s:Send()` which calls `ch_sendexpr()`.

Sources: [autoload/copilot/client.vim:767-795](), [autoload/copilot/client.vim:80-97]()

### Neovim Implementation

On the Neovim path, `copilot#client#New()` calls `lsp_start_client()` in `lua/_copilot.lua`, which wraps `vim.lsp.start_client` (Neovim < 0.11.2) or `vim.lsp.start` (≥ 0.11.2).

**Title: Neovim LSP client startup and callback wiring**
```mermaid
flowchart TD
    NewFn["copilot#client#New()"]
    LuaBridge["lsp_start_client() in lua/_copilot.lua"]
    VimLSP["vim.lsp.start_client / vim.lsp.start"]
    OnInit["on_init → copilot#client#LspInit(id, result)"]
    OnExit["on_exit → copilot#client#LspExit(id, code, signal)"]
    Handlers["per-method handlers → copilot#client#LspHandle(id, {method, params})"]

    NewFn -->|"v:lua.require'_copilot'.lsp_start_client(...)"| LuaBridge
    LuaBridge --> VimLSP
    VimLSP -->|"initialize response"| OnInit
    VimLSP -->|"process exits"| OnExit
    VimLSP -->|"server notification"| Handlers
```

The Lua bridge registers a custom handler for each method name in `handler_names` (the keys of `instance.methods`). When a notification arrives, the handler calls `copilot#client#LspHandle(id, {method, params})`, which calls `s:OnMessage()`. The `window/showDocument` handler is always overridden to support `g:copilot_browser`.

For Neovim requests, `s:NvimRequest()` calls `s:NvimDoRequest()`, which invokes `lsp_request()` in `lua/_copilot.lua`. The Lua handler calls `copilot#client#LspResponse(client_id, {id, error, result})`, routing the response back to `s:OnResponse()`.

Sources: [autoload/copilot/client.vim:750-766](), [lua/_copilot.lua:12-53](), [lua/_copilot.lua:55-73](), [autoload/copilot/client.vim:491-496](), [autoload/copilot/client.vim:432-437]()

### Registered Notification Handlers

`s:notifications` registers handlers for server-sent notifications on both Vim and Neovim:

| Method | Handler | Effect |
|---|---|---|
| `$/progress` | `s:Progress` | Invokes progress token callback from `instance.progress` |
| `featureFlagsNotification` | `s:Nop` | Silently ignored |
| `didChangeStatus` | `s:StatusNotification` | Stores params into `instance.status` |
| `window/logMessage` | `copilot#handlers#window_logMessage` | Forwards to logger |

On the Vim path only, `s:vim_handlers` adds:

| Method | Handler |
|---|---|
| `window/showMessageRequest` | `copilot#handlers#window_showMessageRequest` |
| `window/showDocument` | `copilot#handlers#window_showDocument` |

On the Neovim path, these are registered as custom LSP handlers in `lua/_copilot.lua` and routed through `copilot#client#LspHandle`.

Sources: [autoload/copilot/client.vim:667-677](), [lua/_copilot.lua:3-26]()

## Synchronous vs Asynchronous Calls

The client exposes two calling modes:

- **Asynchronous** (`Request(method, params, resolve, reject)`): Returns a request dict immediately. Callbacks fire via `timer_start(0, ...)` after the event loop yields.
- **Synchronous** (`Call(method, params)` with no callbacks, or `request.Await()`): Spin-waits with `sleep 1m` until `status != "running"`, then returns the result or throws.

`copilot#client#Result(request, callback)` and `copilot#client#Error(request, callback)` can attach additional callbacks to an already-created request, even after it has resolved.

Sources: [autoload/copilot/client.vim:281-287](), [autoload/copilot/client.vim:104-120](), [autoload/copilot/client.vim:814-828]()

## Client Lifecycle

**Title: Client lifecycle states and transitions**
```mermaid
stateDiagram-v2
    [*] --> "Creating": "copilot#client#New()"
    "Creating" --> "WaitingInit": "Server process started"
    "WaitingInit" --> "Running": "s:PostInit() / copilot#client#LspInit()"
    "Running" --> "Shutdown": "Close() called"
    "Shutdown" --> [*]: "s:OnExit / copilot#client#LspExit"

    "Creating" --> "Error": "s:Command() returns error"
    "WaitingInit" --> "Error": "s:InitializeError() or process exits early"
    "Running" --> "Error": "Process crashes (s:OnExit / LspExit)"
    "Error" --> [*]
```

### Shutdown

**Vim (`s:VimClose`)**: Sends `shutdown` request, registers `exit` notification as callback, sets a 2-second kill timer via `job_stop(job, 'kill')`.

**Neovim (`s:NvimClose`)**: Calls `vim.lsp.stop_client(client_id)`.

Both paths set `instance.kill = v:true` before initiating shutdown so that `s:OnExit` knows the exit was intentional and suppresses the warning message.

### Process Exit Handling (`s:OnExit` / `copilot#client#LspExit`)

`s:OnExit()` runs when the server process terminates:

1. Sets `instance.exit_status`
2. Removes `job` or `client_id` from the instance
3. Generates a human-readable message; if exit code is in range `[18, 100)`, the message indicates the Node.js version is too old
4. Sets `instance.startup_error` if `serverInfo` was never received
5. Rejects all in-flight requests with `s:error_exit`
6. Calls `s:FlushAfterInitialized()` to unblock any queued callbacks
7. Defers removal of `instance` from `s:instances`
8. Displays a warning via `s:Warn()` unless the exit was intentional (`instance.kill`)

Sources: [autoload/copilot/client.vim:385-415](), [autoload/copilot/client.vim:475-481](), [autoload/copilot/client.vim:29-43](), [autoload/copilot/client.vim:424-430]()

### Startup Error Detection (`s:StartupError`)

`s:StartupError()` is a spin-wait method on the instance dict that blocks until either `serverInfo` is populated (success) or `startup_error` is set (failure). It is used by `:Copilot status` to report initialization problems to the user.

Sources: [autoload/copilot/client.vim:628-637]()

## Public API Surface

The following functions in `autoload/copilot/client.vim` are called from outside the module:

| Function | Caller | Purpose |
|---|---|---|
| `copilot#client#New()` | `autoload/copilot.vim` | Create a client instance |
| `copilot#client#LspInit(id, result)` | `lua/_copilot.lua` on_init | Deliver initialize result (Neovim) |
| `copilot#client#LspExit(id, code, signal)` | `lua/_copilot.lua` on_exit | Handle process exit (Neovim) |
| `copilot#client#LspResponse(id, opts)` | `lua/_copilot.lua` lsp_request handler | Deliver LSP response (Neovim) |
| `copilot#client#LspHandle(id, request)` | `lua/_copilot.lua` per-method handlers | Dispatch server notification (Neovim) |
| `copilot#client#Cancel(request)` | `autoload/copilot.vim` | Cancel an in-flight request |
| `copilot#client#Result(request, cb)` | `autoload/copilot.vim` | Attach a resolve callback |
| `copilot#client#Error(request, cb)` | `autoload/copilot.vim` | Attach a reject callback |
| `copilot#client#Settings()` | `autoload/copilot.vim`, init | Build settings dict for server |
| `copilot#client#EditorInfo()` | `copilot#client#New()` | Editor name + version |
| `copilot#client#EditorPluginInfo()` | `copilot#client#New()` | Plugin name + version |

Sources: [autoload/copilot/client.vim:417-437](), [autoload/copilot/client.vim:491-496](), [autoload/copilot/client.vim:801-828](), [autoload/copilot/client.vim:574-606]()

## Error Handling and Recovery

The client includes several mechanisms for error handling and recovery:

1. **Startup Error Detection**: Captures errors during language server startup
2. **Request Error Handling**: Rejects requests with appropriate error information
3. **Process Exit Handling**: Detects when the language server exits and cleans up resources
4. **Reconnection Logic**: The core module can restart the client if it detects issues

The error handling system ensures that failures in client operations don't crash the plugin and provides useful feedback to users.

Sources: [autoload/copilot/client.vim:584-593](), [autoload/copilot/client.vim:50-70]()

## Client Settings Management

The client passes various settings to the language server during initialization and configuration:

1. **HTTP Settings**: Proxy configuration
2. **Authentication**: GitHub Enterprise settings
3. **Editor Information**: Details about the Vim/Neovim environment
4. **Workspace Configuration**: Workspace folder settings

These settings are collected from Vim global variables and passed to the server during initialization.

Sources: [autoload/copilot/client.vim:527-559]()

---

The Client Management system is the backbone of the GitHub Copilot Vim plugin, providing a robust communication layer between the editor and the AI suggestion service. Through careful handling of editor differences and efficient request/response management, it enables seamless integration of AI-powered code suggestions into the Vim editing workflow.

---

# Page: Panel Interface

# Panel Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoload/copilot.vim](autoload/copilot.vim)
- [autoload/copilot/panel.vim](autoload/copilot/panel.vim)
- [syntax/copilotpanel.vim](syntax/copilotpanel.vim)

</details>



This page covers the completions panel: how it is opened, how streaming results are received and rendered, how users accept a completion back into the source buffer, and how syntax highlighting is applied to panel content. For inline ghost text suggestions, see [Suggestion System](#3.1). For the underlying LSP request/response machinery, see [LSP Communication](#2.3).

---

## Purpose

The panel is an alternative to inline ghost text. Instead of showing a single suggestion overlaid on the cursor, it opens a split window buffer displaying multiple synthesized completions at once. Each completion is separated by a horizontal rule and displayed with the source language syntax highlighted. Pressing `<CR>` on any completion inserts it back into the original buffer.

---

## Opening the Panel

The entry point is `copilot#panel#Open` in [autoload/copilot/panel.vim:145-168]().

It is called by the `:Copilot panel` command, routed through `s:commands.panel` in [autoload/copilot.vim:770-774]().

**Sequence of operations in `copilot#panel#Open`:**

1. Increments the module-level counter `s:panel_id` to generate a unique URI.
2. Snapshots the current editor state into a `state` dict (see [State Object](#state-object) below).
3. If the editor was in insert mode, captures the cursor position via `copilot#util#AppendPosition()` and calls `stopinsert`.
4. Sends a `textDocument/copilotPanelCompletion` LSP request via `copilot#Request`, attaching callbacks for partial results, work-done progress, final result, and error.
5. Splits a new window for the panel buffer URI using `:split`.
6. Stores the `state` dict in `b:copilot_panel` in the new buffer.
7. Calls `s:Initialize` and `s:Render` to set up the buffer immediately.

**Title: Panel Open Sequence**

```mermaid
sequenceDiagram
    participant user as "User"
    participant core as "autoload/copilot.vim"
    participant panel as "autoload/copilot/panel.vim"
    participant client as "autoload/copilot/client.vim"
    participant lsp as "Copilot Language Server"

    user->>core: ":Copilot panel"
    core->>panel: "copilot#panel#Open(opts)"
    panel->>panel: "s:panel_id += 1"
    panel->>panel: "build state dict"
    panel->>core: "copilot#Request('textDocument/copilotPanelCompletion', params, ...)"
    core->>client: "client.Request(...)"
    client->>lsp: "LSP request"
    panel->>panel: ":split copilot:///panel/{id}"
    panel->>panel: "s:Initialize(state)"
    panel->>panel: "s:Render(state)"
    lsp-->>panel: "s:PartialResult (stream)"
    lsp-->>panel: "s:WorkDone (progress)"
    lsp-->>panel: "s:Result (final)"
```

Sources: [autoload/copilot/panel.vim:145-168](), [autoload/copilot.vim:770-774]()

---

## State Object

All panel data is tracked in a single `state` dict that is passed through every callback. It is stored in `b:copilot_panel` on the panel buffer.

| Field | Type | Description |
|---|---|---|
| `items` | `list` | Accumulated completion items received so far |
| `panel` | `string` | Panel buffer URI, e.g. `copilot:///panel/3` |
| `bufnr` | `number` | Buffer number of the original source buffer |
| `filetype` | `string` | Filetype of the source buffer at open time |
| `tabstop` | `number` | `&tabstop` of the source buffer at open time |
| `was_insert` | `bool` | Whether the editor was in insert mode when opened |
| `position` | `dict` | `{line, character}` cursor position at open time |
| `line` | `string` | Full text of the source line at `position.line` |
| `percentage` | `number` | Work-done percentage; `100` when complete |
| `message` | `string` | Progress message from the server |
| `error` | `dict` | Error object if the request fails |

Sources: [autoload/copilot/panel.vim:147-165]()

---

## Panel Buffer URI and BufReadCmd

Panel buffers use a virtual URI scheme: `copilot:///panel/{id}`.

An `augroup` at [autoload/copilot/panel.vim:170-173]() registers a `BufReadCmd` autocmd that fires whenever Vim reads a buffer matching `copilot:///panel/*`. The handler `s:BufReadCmd` [autoload/copilot/panel.vim:124-133]():

- Sets `bufhidden=wipe`, `buftype=nofile`, `nobuflisted`, `nomodifiable`.
- Reads `b:copilot_panel` to retrieve the state dict.
- Calls `s:Initialize` and `s:Render`.

This means that if a panel buffer is re-opened (e.g. after a `:e`), it restores correctly from the stored state.

Sources: [autoload/copilot/panel.vim:124-133](), [autoload/copilot/panel.vim:170-173]()

---

## Streaming Partial Results

The server streams completions progressively. Three callbacks handle incoming data:

**Title: Streaming Callback Chain**

```mermaid
graph TD
    lsp["Copilot Language Server"]
    partial["s:PartialResult(state, value)"]
    workdone["s:WorkDone(state, value)"]
    result["s:Result(state, result)"]
    error["s:Error(state, error)"]
    render["s:Render(state)"]
    extend["extend(state.items, items)"]

    lsp -->|"partialResultToken callback"| partial
    lsp -->|"workDoneToken callback"| workdone
    lsp -->|"final result callback"| result
    lsp -->|"error callback"| error

    partial --> extend
    extend --> render
    workdone -->|"updates state.percentage / state.message"| render
    result -->|"state.percentage = 100, then"| partial
    error -->|"state.error = error"| render
```

| Callback | File location | Action |
|---|---|---|
| `s:PartialResult` | [autoload/copilot/panel.vim:50-54]() | Extends `state.items` with new items, calls `s:Render` |
| `s:WorkDone` | [autoload/copilot/panel.vim:56-64]() | Updates `state.percentage` and `state.message`, calls `s:Render` |
| `s:Result` | [autoload/copilot/panel.vim:135-138]() | Sets `state.percentage = 100`, delegates to `s:PartialResult` |
| `s:Error` | [autoload/copilot/panel.vim:140-143]() | Stores `state.error`, calls `s:Render` |

The `params` dict passed to `copilot#Request` uses the keys `partialResultToken` and `workDoneToken` to supply these callbacks directly [autoload/copilot/panel.vim:156-161]().

Sources: [autoload/copilot/panel.vim:50-64](), [autoload/copilot/panel.vim:135-143](), [autoload/copilot/panel.vim:156-161]()

---

## Rendering

`s:Render` [autoload/copilot/panel.vim:9-48]() writes all visible content into the panel buffer. It is called after every streaming update.

**Rendering logic:**

1. Looks up the panel buffer by its URI name via `bufnr('^' . state.panel . '$')`. Returns early if the buffer is not loaded.
2. Builds a header line array:
   - If `state.error` is set: `Error: {message}`.
   - If `state.percentage == 100`: `Synthesized N completions`.
   - Otherwise: `Synthesizing {X/Y} completions` (extracts progress numbers from `state.message`).
3. If there are items, appends the instruction line: `Press <CR> on a completion to accept`.
4. For each item in `state.items`:
   - Splits `item.insertText` on line endings.
   - Prepends the source line prefix (up to `item.range.start.character`) to the first line.
   - Appends a `s:separator` line (72 em-dashes: `────…`) followed by the completion lines.
5. Temporarily sets `&modifiable = 1`, calls `setbufline` to overwrite the buffer, then restores `&modifiable = 0`.
6. Calls `clearmatches()` and adds a `CopilotSuggestion` match highlight via `matchadd` to highlight the first line of each completion after its separator.

The separator string `s:separator` is defined at [autoload/copilot/panel.vim:7]() as `repeat('─', 72)`.

Sources: [autoload/copilot/panel.vim:7-48]()

---

## Accepting a Completion

`copilot#panel#Accept` [autoload/copilot/panel.vim:66-110]() is mapped to `<CR>` in the panel buffer.

**Accept logic:**

1. Reads `b:copilot_panel` from the panel buffer to get the state.
2. Validates that `state.items` is non-empty and that the source buffer (`state.bufnr`) is still loaded.
3. Determines which item the cursor is on by counting `s:separator` lines from line 1 to the current line. The `index`-th separator (1-based) corresponds to `state.items[index - 1]`.
4. Validates that the source buffer line at `item.range.start.line` still matches `state.line` (guards against the buffer being modified after the panel was opened).
5. Constructs the replacement lines:
   - Splits `item.insertText` on line endings.
   - Prepends the original prefix (bytes before `item.range.start.character`) to `lines[0]`.
   - Appends the original suffix (bytes after `item.range.end.character`) to `lines[-1]`.
6. Deletes the original range in the source buffer via `deletebufline`.
7. Inserts the replacement via `appendbufline`.
8. Sends `copilot#Request('workspace/executeCommand', item.command)` to notify the server.
9. Wipes the panel buffer with `:bwipeout`.
10. Focuses the source buffer window, moves the cursor to the end of the inserted range, and restores insert mode if `state.was_insert` is true.

**Title: Accept Completion Flow**

```mermaid
flowchart TD
    cr["User presses CR"]
    readstate["read b:copilot_panel"]
    countsep["count s:separator lines to determine item index"]
    validate["validate state.bufnr loaded and line unchanged"]
    build["build replacement lines from item.insertText"]
    delete["deletebufline(state.bufnr, ...)"]
    append["appendbufline(state.bufnr, ...)"]
    notify["copilot#Request('workspace/executeCommand', item.command)"]
    wipe["bwipeout panel buffer"]
    focus["focus source window, reposition cursor"]

    cr --> readstate --> countsep --> validate --> build --> delete --> append --> notify --> wipe --> focus
```

Sources: [autoload/copilot/panel.vim:66-110]()

---

## Panel Initialization and Keybindings

`s:Initialize` [autoload/copilot/panel.vim:112-122]() is called once when the panel buffer is set up. It:

- Sets `&l:filetype` to `copilotpanel.{source_filetype}` (e.g. `copilotpanel.python`), or just `copilotpanel` if the source filetype is empty or causes an error.
- Sets `&l:tabstop` to match the source buffer.
- Registers three buffer-local normal-mode mappings:

| Key | Action |
|---|---|
| `<CR>` | `copilot#panel#Accept()` — accept the completion under the cursor |
| `[[` | `search('^─\{9,}\n.', 'bWe')` — jump to the previous completion |
| `]]` | `search('^─\{9,}\n.', 'We')` — jump to the next completion |

Sources: [autoload/copilot/panel.vim:112-122]()

---

## Syntax Highlighting

The file `syntax/copilotpanel.vim` [syntax/copilotpanel.vim:1-19]() provides the syntax definition for panel buffers.

**Structure:**

- The filetype is `copilotpanel` or `copilotpanel.{subtype}` (e.g. `copilotpanel.python`).
- If a subtype exists and is not itself `copilot`-prefixed, the syntax file attempts to `syn include` the corresponding language syntax into the `@copilotpanelLanguageTop` cluster. This gives code completions their native language highlighting.

| Syntax group | Definition | Linked highlight |
|---|---|---|
| `copilotpanelHeader` | Region from `%^` (start of file) to just before the first separator | `PreProc` |
| `copilotpanelSeparator` | The `───…` separator line (matchgroup of `copilotpanelItem`) | `Comment` |
| `copilotpanelItem` | Region between separators; `contains=@copilotpanelLanguageTop` | _(uses embedded language highlighting)_ |

The `copilotpanelHeader` region covers the status/instruction lines at the top. Everything below the first separator is treated as completion code and highlighted using the included language syntax.

**Title: Panel Buffer Structure and Syntax Regions**

```mermaid
graph TD
    buf["Panel buffer: copilot:///panel/N"]
    header["copilotpanelHeader region\n(PreProc highlight)\nStatus line + instruction line"]
    sep1["copilotpanelSeparator\n(Comment highlight)\n────────────────────────────"]
    item1["copilotpanelItem region\n(@copilotpanelLanguageTop)\ncompletion text 1"]
    sep2["copilotpanelSeparator\n────────────────────────────"]
    item2["copilotpanelItem region\ncompletion text 2"]
    dots["..."]

    buf --> header
    header --> sep1
    sep1 --> item1
    item1 --> sep2
    sep2 --> item2
    item2 --> dots
```

Sources: [syntax/copilotpanel.vim:1-19](), [autoload/copilot/panel.vim:112-115]()

---

## Component Map

**Title: Panel Component Relationships**

```mermaid
graph TD
    cmd["s:commands.panel (autoload/copilot.vim:770)"]
    open["copilot#panel#Open (panel.vim:145)"]
    state["state dict (b:copilot_panel)"]
    req["copilot#Request 'textDocument/copilotPanelCompletion'"]
    partial["s:PartialResult (panel.vim:50)"]
    workdone["s:WorkDone (panel.vim:56)"]
    result["s:Result (panel.vim:135)"]
    error["s:Error (panel.vim:140)"]
    render["s:Render (panel.vim:9)"]
    init["s:Initialize (panel.vim:112)"]
    accept["copilot#panel#Accept (panel.vim:66)"]
    brc["s:BufReadCmd (panel.vim:124)"]
    syn["syntax/copilotpanel.vim"]

    cmd --> open
    open --> state
    open --> req
    open --> init
    open --> render
    req -->|"partialResultToken"| partial
    req -->|"workDoneToken"| workdone
    req -->|"final callback"| result
    req -->|"error callback"| error
    partial --> render
    workdone --> render
    result --> partial
    error --> render
    brc --> init
    brc --> render
    init -->|"sets filetype copilotpanel.*"| syn
    accept -->|"CR keymap"| accept
    init -->|"maps CR"| accept
```

Sources: [autoload/copilot/panel.vim:1-173](), [autoload/copilot.vim:770-774](), [syntax/copilotpanel.vim:1-19]()

---

# Page: Event Handling

# Event Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoload/copilot.vim](autoload/copilot.vim)
- [plugin/copilot.vim](plugin/copilot.vim)

</details>



This page documents the autocmd-based event system that connects Vim/Neovim editor events to Copilot's core logic. It covers the `github_copilot` autocmd group defined in `plugin/copilot.vim`, the `s:Event()` dispatcher, and each `copilot#On*` handler function in `autoload/copilot.vim`.

For information about how LSP notifications (e.g., `window/showMessageRequest`) are handled, see [Response Handling](#4.3). For details about how suggestions are scheduled and rendered after an event fires, see [Suggestion System](#3.1).

---

## Overview

The plugin intercepts a fixed set of Vim autocmds and routes them through a single dispatcher function, `s:Event()`. Each event maps to a `copilot#On<EventName>()` function in `autoload/copilot.vim`. This indirection ensures that any uncaught exception in a handler is logged rather than surfaced as a raw Vim error.

**Dispatcher — `plugin/copilot.vim`:**

```
function! s:Event(type) abort
  try
    call call('copilot#On' . a:type, [])
  catch
    call copilot#logger#Exception('autocmd.' . a:type)
  endtry
endfunction
```

[plugin/copilot.vim:45-51]()

All autocmds (except initialization and color scheme setup) go through `s:Event()`. If a handler raises an exception, it is forwarded to `copilot#logger#Exception()` with a tag of the form `autocmd.<EventName>`.

Sources: [plugin/copilot.vim:45-51](), [autoload/copilot.vim:1-10]()

---

## The `github_copilot` Autocmd Group

All autocmds are declared in the `github_copilot` augroup. The group is defined in [plugin/copilot.vim:53-69]().

**Event Registration Table**

| Vim Event | Pattern | Condition | Handler Called |
|---|---|---|---|
| `FileType` | `*` | — | `copilot#OnFileType()` |
| `InsertLeavePre` | `*` | — | `copilot#OnInsertLeavePre()` |
| `BufLeave` | `*` | `mode() =~# '^[iR]'` | `copilot#OnInsertLeavePre()` |
| `InsertEnter` | `*` | — | `copilot#OnInsertEnter()` |
| `BufEnter` | `*` | `mode() =~# '^[iR]'` | `copilot#OnInsertEnter()` |
| `BufEnter` | `*` | — | `copilot#OnBufEnter()` |
| `CursorMovedI` | `*` | — | `copilot#OnCursorMovedI()` |
| `CompleteChanged` | `*` | — | `copilot#OnCompleteChanged()` |
| `BufUnload` | `*` | — | `copilot#OnBufUnload()` *(stub)* |
| `VimLeavePre` | `*` | — | `copilot#OnVimLeavePre()` *(stub)* |
| `ColorScheme`, `VimEnter` | `*` | — | `s:ColorScheme()` *(local)* |
| `VimEnter` | `*` | — | `s:MapTab()`, `copilot#Init()` |
| `BufReadCmd` | `copilot://*` | — | Sets `nofile`/`nomodifiable` buffer options |
| `BufReadCmd` | `copilot:///log` | — | `copilot#logger#BufReadCmd()` |

Sources: [plugin/copilot.vim:53-69]()

---

## Dispatch Flow Diagram

**Diagram: Vim Event → Dispatcher → Handler**

```mermaid
flowchart TD
    VimEditor["Vim/Neovim Editor"]

    subgraph autocmds ["github_copilot augroup (plugin/copilot.vim)"]
        FT["FileType *"]
        ILP["InsertLeavePre *"]
        BL["BufLeave * (insert mode)"]
        IE["InsertEnter *"]
        BE_I["BufEnter * (insert mode)"]
        BE["BufEnter *"]
        CMI["CursorMovedI *"]
        CC["CompleteChanged *"]
        BU["BufUnload *"]
        VLP["VimLeavePre *"]
        VE["VimEnter *"]
        CS["ColorScheme / VimEnter *"]
        BRC_LOG["BufReadCmd copilot:///log"]
        BRC["BufReadCmd copilot://*"]
    end

    sEvent["s:Event(type)\nplugin/copilot.vim:45"]

    subgraph handlers ["autoload/copilot.vim"]
        OnFileType["copilot#OnFileType()"]
        OnILP["copilot#OnInsertLeavePre()"]
        OnIE["copilot#OnInsertEnter()"]
        OnBufEnter["copilot#OnBufEnter()"]
        OnCMI["copilot#OnCursorMovedI()"]
        OnCC["copilot#OnCompleteChanged()"]
        OnBU["copilot#OnBufUnload() [stub]"]
        OnVLP["copilot#OnVimLeavePre() [stub]"]
    end

    Init["copilot#Init()"]
    MapTab["s:MapTab()"]
    ColorScheme["s:ColorScheme()"]
    BufReadLog["copilot#logger#BufReadCmd()"]
    BufOpts["setlocal nofile / nomodifiable"]
    Logger["copilot#logger#Exception()"]

    VimEditor --> FT & ILP & BL & IE & BE_I & BE & CMI & CC & BU & VLP & VE & CS & BRC_LOG & BRC

    FT & ILP & BL & IE & BE_I & BE & CMI & CC & BU & VLP -->|"s:Event('...')"| sEvent
    sEvent -->|"try / call"| OnFileType & OnILP & OnIE & OnBufEnter & OnCMI & OnCC & OnBU & OnVLP
    sEvent -->|"catch"| Logger

    VE --> MapTab & Init
    CS --> ColorScheme
    BRC_LOG --> BufReadLog
    BRC --> BufOpts
```

Sources: [plugin/copilot.vim:45-69]()

---

## Handler Function Reference

Each `copilot#On*` function is defined in `autoload/copilot.vim`. Below is a detailed breakdown of what each one does.

### `copilot#OnFileType()`

[autoload/copilot.vim:431-435]()

Fires on `FileType`. If the buffer is enabled (filetype not blocked, buffer is modifiable and listed), it defers a call to `s:Attach(bufnr(''))`, which calls `copilot#Client().Attach()` to register the buffer with the LSP client and send an initial `textDocument/didOpen` notification.

### `copilot#OnInsertLeavePre()`

[autoload/copilot.vim:448-451]()

Fires on `InsertLeavePre`, and also on `BufLeave` when the editor is in insert or replace mode. Calls `copilot#Clear()` to cancel any pending requests and stop the idle timer, then calls `s:ClearPreview()` to remove the ghost text extmark or text property.

> **Note:** The `BufLeave` autocmd is guarded by `mode() =~# '^[iR]'`. This handles the case where a buffer switch happens while the user is in insert mode, which would otherwise leave a ghost text artifact behind.

[plugin/copilot.vim:57]()

### `copilot#OnInsertEnter()`

[autoload/copilot.vim:453-455]()

Fires on `InsertEnter`. Also fires on `BufEnter` when already in insert mode (e.g., after switching back to an insert-mode buffer). Calls `copilot#Schedule()`, which sets the idle timer to trigger a suggestion after `g:copilot_idle_delay` ms.

### `copilot#OnBufEnter()`

[autoload/copilot.vim:443-446]()

Fires on `BufEnter` (unconditionally). Defers a call to `s:Focus(bufnr(''))`. If the client is running and the buffer is already attached, `s:Focus()` sends a `textDocument/didFocus` LSP notification to the language server.

### `copilot#OnCursorMovedI()`

[autoload/copilot.vim:465-467]()

Fires on `CursorMovedI`. This is the primary trigger for inline suggestions while the user is typing. It delegates directly to `copilot#Schedule()`.

### `copilot#OnCompleteChanged()`

[autoload/copilot.vim:457-463]()

Fires on `CompleteChanged` (i.e., when Vim's built-in completion menu updates). Behavior depends on `g:copilot_hide_during_completion`:

- If `1` (default): calls `copilot#Clear()` to hide the ghost text while the popup menu is visible.
- If `0`: calls `copilot#Schedule()` to show suggestions even alongside the completion menu.

### `copilot#OnBufUnload()` and `copilot#OnVimLeavePre()`

[autoload/copilot.vim:469-473]()

Both are currently empty stubs. They exist as extension points — the autocmds fire and are dispatched through `s:Event()`, but no action is taken. The LSP client handles its own cleanup separately.

---

## Initialization Events (Outside `s:Event()`)

Two `VimEnter` autocmds run outside the `s:Event()` dispatcher because they are structural, not reactive:

**`s:MapTab()`** — [plugin/copilot.vim:23-43]()

Sets up the `<Tab>` insert-mode mapping to call `copilot#Accept()`. It inspects the existing `<Tab>` map and wraps any pre-existing mapping as a fallback argument. Skipped if `g:copilot_no_tab_map` or `g:copilot_no_maps` is set.

**`copilot#Init()`** — [autoload/copilot.vim:26-28]()

Defers execution of `s:Start()` via `copilot#util#Defer()`. `s:Start()` calls `copilot#client#New()` to create and connect the LSP client. The deferred execution ensures the editor is fully initialized before the language server is spawned.

**`s:ColorScheme()`** — [plugin/copilot.vim:14-21]()

Defines the `CopilotSuggestion` and `CopilotAnnotation` highlight groups. Runs at `VimEnter` and again on `ColorScheme` to re-apply the definitions after a theme change clears them.

Sources: [plugin/copilot.vim:63-65](), [autoload/copilot.vim:26-28]()

---

## Special `BufReadCmd` Handlers

Two `BufReadCmd` autocmds handle the `copilot://` URI scheme:

| Pattern | Effect |
|---|---|
| `copilot://*` | Sets `buftype=nofile`, `bufhidden=wipe`, `nobuflisted`, `nomodifiable` on any `copilot://` buffer |
| `copilot:///log` | Calls `copilot#logger#BufReadCmd()` and sets `filetype=copilotlog` |

[plugin/copilot.vim:67-68]()

These allow `:split copilot:///log` to open the in-memory log as a read-only Vim buffer without touching the filesystem. See [Logging](#3.5) for details on what the log buffer contains.

---

## Event Timing and the Idle Timer

`copilot#Schedule()` is the shared mechanism called by `OnInsertEnter`, `OnCursorMovedI`, and (optionally) `OnCompleteChanged`. It does not send an LSP request immediately. Instead:

1. It calls `s:UpdatePreview()` to refresh any already-cached suggestion.
2. It cancels any existing `g:_copilot_timer`.
3. It starts a new `timer_start()` with the delay from `g:copilot_idle_delay` (default `45` ms), passing `s:Trigger()` as the callback.

[autoload/copilot.vim:412-421]()

`s:Trigger()` validates that the buffer, timer, and mode are all still current before calling `copilot#Suggest()`. This prevents stale requests from firing if the user moves out of insert mode or switches buffers during the delay window.

**Diagram: CursorMovedI → Ghost Text**

```mermaid
sequenceDiagram
    participant Editor as "Vim Editor"
    participant augroup as "github_copilot augroup"
    participant sEvent as "s:Event() [plugin/copilot.vim:45]"
    participant OnCMI as "copilot#OnCursorMovedI() [autoload/copilot.vim:465]"
    participant Schedule as "copilot#Schedule() [autoload/copilot.vim:412]"
    participant Timer as "g:_copilot_timer (timer_start)"
    participant sTrigger as "s:Trigger() [autoload/copilot.vim:403]"
    participant Suggest as "copilot#Suggest() [autoload/copilot.vim:391]"

    Editor->>augroup: "CursorMovedI fires"
    augroup->>sEvent: "s:Event('CursorMovedI')"
    sEvent->>OnCMI: "call copilot#OnCursorMovedI()"
    OnCMI->>Schedule: "copilot#Schedule()"
    Schedule->>Schedule: "s:UpdatePreview() — refresh cached ghost text"
    Schedule->>Timer: "timer_stop(old) + timer_start(delay, s:Trigger)"
    Note over Timer: "waits g:copilot_idle_delay ms (default 45)"
    Timer->>sTrigger: "timer fires"
    sTrigger->>sTrigger: "validate bufnr, timer, mode=='i'"
    sTrigger->>Suggest: "copilot#Suggest()"
    Suggest->>Suggest: "copilot#Complete(OnResult, OnError)"
    Note over Suggest: "LSP request sent → ghost text rendered on response"
```

Sources: [autoload/copilot.vim:391-421](), [autoload/copilot.vim:465-467]()

---

## Error Handling

`s:Event()` wraps every handler call in a `try/catch` block. If a handler raises an exception:

- The exception is passed to `copilot#logger#Exception('autocmd.' . a:type)`.
- No error is shown to the user directly.
- Execution continues normally.

[plugin/copilot.vim:45-51]()

This means a bug in any single handler (e.g., `copilot#OnCursorMovedI`) cannot crash the editor session. The failure is silently recorded in the Copilot log buffer (`copilot:///log`). See [Logging](#3.5) for how to inspect these exceptions.

---

# Page: Logging

# Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoload/copilot.vim](autoload/copilot.vim)
- [autoload/copilot/client.vim](autoload/copilot/client.vim)
- [autoload/copilot/logger.vim](autoload/copilot/logger.vim)

</details>



This page documents the `copilot#logger` module (`autoload/copilot/logger.vim`): its log levels, in-memory storage, the `copilot:///log` display buffer, the `g:copilot_log_history` and `g:copilot_debug` configuration variables, and how exceptions are forwarded as telemetry. For information on reading logs as a user, see [Troubleshooting](#5.3). For information on configuration options including debug flags, see [Configuration Options](#5.1).

---

## Overview

The logger is a lightweight VimL module that accumulates log entries into an in-memory list (`s:logs`) and optionally reflects them into a live `copilot:///log` scratch buffer. It is called by both the core plugin (`autoload/copilot.vim`) and the client layer (`autoload/copilot/client.vim`) to record lifecycle events, errors, and debug traces.

Sources: [autoload/copilot/logger.vim:1-94]()

---

## Log Levels

There are five named levels plus one raw "bare" level. Each is represented as an integer index into `s:level_prefixes`:

| Level | Integer | Prefix String | Function |
|-------|---------|---------------|----------|
| Bare  | 0       | `''`          | `copilot#logger#Bare()` |
| Error | 1       | `[ERROR] `    | `copilot#logger#Error()` |
| Warn  | 2       | `[WARN] `     | `copilot#logger#Warn()` |
| Info  | 3       | `[INFO] `     | `copilot#logger#Info()` |
| Debug | 4       | `[DEBUG] `    | `copilot#logger#Debug()` |

The `Bare` level (index 0) is used for raw lines received on stderr from the language server process before initialization completes. See `s:OnErr` in `autoload/copilot/client.vim` which calls `copilot#logger#Bare` with the prefix `<-! `.

`Debug` messages are silently discarded unless `g:copilot_debug` is set to a non-empty value. All other levels are always recorded.

Sources: [autoload/copilot/logger.vim:15-63]()

---

## Core Data Flow

**Title: logger module data flow**

```mermaid
flowchart TD
    callers["Callers\n(copilot.vim, client.vim)"]

    subgraph logger ["autoload/copilot/logger.vim"]
        Debug["copilot#logger#Debug()"]
        Info["copilot#logger#Info()"]
        Warn["copilot#logger#Warn()"]
        Error["copilot#logger#Error()"]
        Bare["copilot#logger#Bare()"]
        Exception["copilot#logger#Exception()"]
        Raw["copilot#logger#Raw(level, message)"]
        slogs["s:logs\n(in-memory list)"]
        BufReadCmd["copilot#logger#BufReadCmd()"]
    end

    logbuf["copilot:///log\n(scratch buffer)"]
    telemetry["Language Server\ntelemetry/exception"]

    callers --> Debug
    callers --> Info
    callers --> Warn
    callers --> Error
    callers --> Bare
    callers --> Exception

    Debug -->|"if g:copilot_debug"| Raw
    Info --> Raw
    Warn --> Raw
    Error --> Raw
    Bare --> Raw
    Exception --> Error
    Exception -->|"client.Request()"| telemetry

    Raw --> slogs
    slogs -->|"live update"| logbuf
    BufReadCmd -->|"BufReadCmd autocmd"| logbuf
```

Sources: [autoload/copilot/logger.vim:1-94]()

---

## `copilot#logger#Raw` — the Core Sink

All named-level functions ultimately call `copilot#logger#Raw(level, message)` ([autoload/copilot/logger.vim:17-40]()). Its behavior:

1. **Timestamp prepended.** Each entry's first line is prefixed with `strftime('[%Y-%m-%d %H:%M:%S] ')` followed by the level prefix from `s:level_prefixes`.
2. **Multi-line support.** `message` may be a `v:t_list` or a newline-delimited string. Each element becomes a separate line in `s:logs`.
3. **Lazy evaluation.** List elements that are `v:t_func` (Funcref) are called at write time, allowing deferred string construction.
4. **Overflow trimming.** After appending, if `len(s:logs)` exceeds `g:copilot_log_history` (default `10000`), the oldest entries are removed from the front of the list.
5. **Live buffer update.** If the `copilot:///log` buffer is currently loaded, its contents are replaced with the full `s:logs` list and the cursor in any open window is moved to the last line.

Sources: [autoload/copilot/logger.vim:17-40]()

---

## In-Memory History

Log lines are stored in the script-local list `s:logs` ([autoload/copilot/logger.vim:1]()), which persists for the entire Vim session. The maximum number of retained lines is controlled by:

```
g:copilot_log_history   (default: 10000)
```

When the limit is exceeded, entries are trimmed from the head of the list (oldest-first). The current number of stored lines is not directly queryable from outside the module; the `copilot:///log` buffer always reflects the full current `s:logs` list.

Sources: [autoload/copilot/logger.vim:1](), [autoload/copilot/logger.vim:23-25]()

---

## The `copilot:///log` Display Buffer

The `copilot:///log` URI is a virtual buffer backed by the in-memory log history. Two mechanisms keep it populated:

| Mechanism | When it fires | Function |
|-----------|--------------|----------|
| `BufReadCmd` autocmd | When the buffer is first opened or re-read | `copilot#logger#BufReadCmd()` |
| Live push in `Raw` | Every time a new log entry is written while the buffer is loaded | Inline code in `copilot#logger#Raw` |

`copilot#logger#BufReadCmd` ([autoload/copilot/logger.vim:3-13]()) sets the buffer to `modifiable`, replaces its content with `s:logs`, then sets `buftype=nofile bufhidden=wipe nobuflisted nomodified nomodifiable`. The buffer is therefore read-only to the user but writable by the logger at any time.

The buffer can be opened with `:Copilot log`, which expands to `split +$ copilot:///log` ([autoload/copilot.vim:811-813]()).

Sources: [autoload/copilot/logger.vim:3-40](), [autoload/copilot.vim:811-813]()

---

## Debug Logging

`copilot#logger#Debug` ([autoload/copilot/logger.vim:42-47]()) checks `g:copilot_debug` before forwarding to `copilot#logger#Raw`. If the variable is empty or unset, the call is a no-op and incurs minimal overhead.

To enable debug logging, set in your `vimrc` or at runtime:

```vim
let g:copilot_debug = 1
```

With debug logging enabled, the plugin emits detailed traces including:
- The full command used to spawn the language server (`Spawning ...` in `copilot#client#New`)
- Process shutdown lifecycle events (`Process shutdown initiated`, `Process forcefully terminated`)
- Unexpected LSP request and notification names

Sources: [autoload/copilot/logger.vim:42-47](), [autoload/copilot/client.vim:38-43](), [autoload/copilot/client.vim:335-338]()

---

## Exception Logging and Telemetry

`copilot#logger#Exception` ([autoload/copilot/logger.vim:65-94]()) is called from `catch` blocks throughout the plugin. It serves two purposes:

1. **Local logging.** Calls `copilot#logger#Error` with the exception message and throw point.
2. **Remote telemetry.** If a running LSP client exists (via `copilot#RunningClient()`), it sends a `telemetry/exception` request to the language server with a structured payload.

The telemetry payload includes:
- `transaction` — an optional label (e.g. `'lsp.request.<method>'`)
- `platform` — always `'other'`
- `exception_detail` — an array with one entry containing:
  - `type` — the VimL exception type code (e.g. `E486`)
  - `value` — the exception message
  - `stacktrace` — a list of `{function, lineno}` dicts parsed from `v:throwpoint`

**Stack frame sanitization.** The throw point parser in `copilot#logger#Exception` applies several privacy-preserving transformations before sending frames to telemetry:
- `<SNR>\d\+_` prefixes in function names are replaced with `<SID>`
- Autocmd patterns for specific files are replaced with `[redacted]`
- Unrecognized frame formats become `[redacted]`

**Title: copilot#logger#Exception call graph**

```mermaid
flowchart LR
    catchblock["catch block\n(various callers)"]
    Exception["copilot#logger#Exception(transaction?)"]
    ErrorFn["copilot#logger#Error()\n'Exception: msg @ throwpoint'"]
    RunningClient["copilot#RunningClient()"]
    TelemetryReq["client.Request(\n'telemetry/exception',\n{transaction, platform,\nexception_detail}\n)"]
    slogs["s:logs"]
    LS["Language Server"]

    catchblock --> Exception
    Exception --> ErrorFn
    ErrorFn --> slogs
    Exception --> RunningClient
    RunningClient -->|"client exists"| TelemetryReq
    TelemetryReq --> LS
```

Sources: [autoload/copilot/logger.vim:65-94]()

---

## Call Sites in the Plugin

The table below maps the places in the plugin that directly call logger functions, indicating the level and context:

| Caller | Level | Message / Condition |
|--------|-------|---------------------|
| `autoload/copilot.vim` `s:SuggestionTextWithAdjustments` | Exception | Any error in suggestion rendering |
| `autoload/copilot.vim` `s:UpdatePreview` | Exception | Any error updating ghost text |
| `autoload/copilot.vim` `copilot#Suggest` | Exception | Any error in the suggest path |
| `autoload/copilot.vim` `s:Attach` | Exception | Any error attaching a buffer |
| `autoload/copilot.vim` `copilot#Command` | Exception | Any error in command dispatch |
| `autoload/copilot.vim` (startup) | Warn | Deprecated Neovim 0.8 warning |
| `autoload/copilot/client.vim` `s:RejectRequest` | Error or Debug | Request method error (Error if no reject cb, Debug otherwise) |
| `autoload/copilot/client.vim` `s:OnMessage` | Debug | Unexpected request or notification method |
| `autoload/copilot/client.vim` `s:OnErr` | Bare | Stderr output before server initialized |
| `autoload/copilot/client.vim` `s:OnExit` | Info or Warn | Process exit with status code |
| `autoload/copilot/client.vim` `s:Send` | Warn | Failed write, process termination |
| `autoload/copilot/client.vim` `copilot#client#New` | Error | Command resolution failure |
| `autoload/copilot/client.vim` `copilot#client#New` | Debug | Spawning command line |
| `autoload/copilot/client.vim` `s:VimClose` | Warn / Debug | Process shutdown messages |
| `autoload/copilot/client.vim` `s:CloseBuffer` | Exception | Any error closing a buffer |
| `autoload/copilot/handlers.vim` | Raw | `window/logMessage` passthrough |

Sources: [autoload/copilot.vim:65-66](), [autoload/copilot.vim:224](), [autoload/copilot.vim:369-370](), [autoload/copilot.vim:397-398](), [autoload/copilot.vim:427](), [autoload/copilot.vim:844](), [autoload/copilot/client.vim:36-43](), [autoload/copilot/client.vim:62-69](), [autoload/copilot/client.vim:313](), [autoload/copilot/client.vim:335-338](), [autoload/copilot/client.vim:370-373](), [autoload/copilot/client.vim:407-414](), [autoload/copilot/client.vim:706-708](), [autoload/copilot/client.vim:738](), [autoload/copilot/client.vim:838-840]()

---

## Configuration Reference

| Variable | Type | Default | Effect |
|----------|------|---------|--------|
| `g:copilot_log_history` | Number | `10000` | Maximum number of log lines retained in `s:logs`. Older entries are trimmed when exceeded. |
| `g:copilot_debug` | Any | `''` (unset) | When non-empty, enables `copilot#logger#Debug()` output. Set to `1` to activate. |

Sources: [autoload/copilot/logger.vim:23](), [autoload/copilot/logger.vim:43-44]()

---

# Page: Language Server

# Language Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [copilot-language-server/dist/main.js](copilot-language-server/dist/main.js)
- [copilot-language-server/dist/main.js.map](copilot-language-server/dist/main.js.map)
- [copilot-language-server/package.json](copilot-language-server/package.json)

</details>



This page describes the bundled `@github/copilot-language-server` Node.js package: its role in the overall system, its package layout, the entry points the Vim plugin uses to launch it, and a map of its major internal subsystems. For how the server initializes and performs the LSP handshake, see [Server Initialization](#4.1). For how it processes completion requests, see [Request Processing](#4.2). For how responses are routed back to the plugin, see [Response Handling](#4.3). For the bundled runtime dependencies (WASM parsers, native binaries, workers), see [External Dependencies](#4.4).

---

## Role

The language server is the computational backend of Copilot. The Vim/Neovim plugin (described in [Architecture Overview](#2)) is a thin LSP client; all AI logic, prompt assembly, tokenization, context scoring, and communication with the GitHub Copilot API backend lives inside this server process.

The server communicates with the plugin exclusively over the Language Server Protocol (LSP), using JSON-RPC over stdio. It exposes Copilot-specific LSP methods such as `getCompletionsCycling` and `textDocument/copilotPanelCompletion` in addition to the standard LSP surface.

---

## Package Identity

The server ships as a self-contained npm package named `@github/copilot-language-server`. The package metadata is defined in [copilot-language-server/package.json:1-48]().

| Field | Value |
|---|---|
| Package name | `@github/copilot-language-server` |
| Version (as shipped) | `1.408.0` |
| Main module | `dist/main.js` |
| CLI binary | `dist/language-server.js` (via `bin.copilot-language-server`) |
| Type definitions | `dist/api/types.d.ts` |

---

## Package File Layout

All distributed files live under the `dist/` directory. The `files` array in [copilot-language-server/package.json:18-33]() enumerates what is included.

**Distributed file structure:**

| Path pattern | Purpose |
|---|---|
| `dist/language-server.js` | CLI entry point; performs Node.js version check |
| `dist/main.js` | Core LSP server bundle |
| `dist/diffWorker.js` | Worker thread: diff computation |
| `dist/tfidfWorker.js` | Worker thread: TF-IDF context scoring |
| `dist/tree-sitter-*.wasm` | Tree-sitter grammars for supported languages |
| `dist/compiled/*/*/*.node` | Platform-specific native addon binaries |
| `dist/crypt32*.node` | Windows cryptography native module |
| `dist/bin/**/*` | Fallback native binary executables |
| `dist/resources` | Miscellaneous resource files |
| `dist/*.tiktoken` | Tiktoken BPE vocabulary files |
| `dist/assets/agents/*.agent.md` | Agent prompt definitions |
| `dist/assets/prompts.contributions.json` | Prompt contribution declarations |
| `dist/api/types.d.ts` | Public TypeScript API types |

Sources: [copilot-language-server/package.json:18-33]()

---

## Platform Variants

The package declares optional platform-specific sub-packages. These contain pre-built native binaries for environments where a managed Node.js runtime is unavailable.

| Optional dependency | Platform |
|---|---|
| `@github/copilot-language-server-win32-x64` | Windows x64 |
| `@github/copilot-language-server-linux-x64` | Linux x64 |
| `@github/copilot-language-server-linux-arm64` | Linux ARM64 |
| `@github/copilot-language-server-darwin-x64` | macOS x64 |
| `@github/copilot-language-server-darwin-arm64` | macOS ARM64 (Apple Silicon) |

All optional dependencies are pinned to the same version as the main package (`1.408.0`). See [Platform-Specific Notes](#5.4) for details on when the native binary fallback is used.

Sources: [copilot-language-server/package.json:39-45]()

---

## Entry Point Diagram

**Entry points and module delegation**

```mermaid
graph TD
    PLUG["autoload/copilot/client.vim\ncopilot#client#New()"]
    LUA["lua/_copilot.lua\nvim.lsp.start_client()"]
    LS_ENTRY["dist/language-server.js\n(CLI entry, bin target)"]
    LS_MAIN["dist/main.js\n(main module, LSP handler)"]

    PLUG -->|"Vim: job_start"| LS_ENTRY
    LUA -->|"Neovim: vim.lsp"| LS_ENTRY
    LS_ENTRY -->|"require / delegates"| LS_MAIN
```

Sources: [copilot-language-server/package.json:15-17](), [copilot-language-server/package.json:34-35]()

---

## Internal Subsystems

The source map for `dist/main.js` — [copilot-language-server/dist/main.js.map:1-10]() — lists over 600 original source files that were bundled into `main.js`. These reveal the major subsystems.

**Subsystem map (from source origins)**

```mermaid
graph TD
    MAIN["dist/main.js\nTop-level bundle"]

    subgraph lsp_layer ["LSP Layer"]
        JSONRPC["vscode-jsonrpc\nJSON-RPC transport"]
        LSP_PROTO["vscode-languageserver-protocol\nProtocol types"]
        LSP_SERVER["vscode-languageserver\nServer framework"]
        LSP_TEXTDOC["vscode-languageserver-textdocument\nDocument sync"]
    end

    subgraph completion_layer ["Completion Layer"]
        TIKTOKEN["@microsoft/tiktokenizer\nBPE tokenization"]
        PROMPT_TSX["@vscode/prompt-tsx\nPrompt assembly"]
        CHAT_LIB["@vscode/chat-lib\nInline edit / context"]
        TREESITTER["web-tree-sitter\nSyntax parsing"]
    end

    subgraph infra_layer ["Infrastructure"]
        APPINSIGHTS["applicationinsights\nTelemetry"]
        SQLITE["sqlite3\nLocal caching"]
        JWT["jsonwebtoken\nCopilot token auth"]
        PROXY["https-proxy-agent\nProxy support"]
        MACCA["mac-ca\nmacOS cert store"]
        WINCA["windows-ca-certs\nWindows cert store"]
    end

    subgraph workers ["Worker Threads"]
        DIFF["dist/diffWorker.js\nMyers diff"]
        TFIDF["dist/tfidfWorker.js\nTF-IDF scoring"]
    end

    MAIN --> lsp_layer
    MAIN --> completion_layer
    MAIN --> infra_layer
    MAIN --> workers
```

Sources: [copilot-language-server/dist/main.js.map:1-10]()

---

## LSP Protocol Surface

The server implements the standard LSP initialize/shutdown lifecycle plus Copilot-specific request methods. The `vscode-languageserver` framework (sourced from `node_modules/vscode-languageserver/lib/node/main.js`) handles connection setup and capability negotiation.

Key LSP methods exposed by the server:

| Method | Direction | Purpose |
|---|---|---|
| `initialize` | Client → Server | Capability exchange, workspace setup |
| `initialized` | Client → Server | Handshake completion notification |
| `getCompletionsCycling` | Client → Server | Fetch inline completion candidates |
| `textDocument/copilotPanelCompletion` | Client → Server | Fetch panel completions |
| `notifyShown` | Client → Server | Notify acceptance/dismissal of suggestion |
| `textDocument/didPartiallyAcceptCompletion` | Client → Server | Partial accept telemetry |
| `window/logMessage` | Server → Client | Log output to plugin logger |
| `window/showMessageRequest` | Server → Client | Display message to user |
| `window/showDocument` | Server → Client | Open a URI in the editor |

For how the plugin dispatches `window/*` notifications, see [Response Handling](#4.3). For how `initialize` is sequenced, see [Server Initialization](#4.1).

---

## Background Workers

Two worker thread scripts run computations off the main event loop:

**`dist/diffWorker.js`** — Implements diff computation used to detect what changed between document versions. Uses the Myers diff algorithm and a dynamic-programming variant. Called when the server needs to compute edit distances for completion filtering or partial accept tracking.

**`dist/tfidfWorker.js`** — Implements TF-IDF (Term Frequency–Inverse Document Frequency) scoring. Used to rank context snippets (e.g. related files or symbols) for inclusion in completion prompts. Running this in a worker avoids blocking LSP response processing on the main thread.

Both workers are listed as top-level distributed files alongside `main.js` in [copilot-language-server/package.json:21-22]().

---

## Key Third-Party Dependencies

The following table summarizes the most significant third-party packages bundled into `main.js`, as identified by the source map:

| Package | Role |
|---|---|
| `vscode-jsonrpc` | JSON-RPC 2.0 transport over stdio |
| `vscode-languageserver` | LSP server scaffolding, connection management |
| `vscode-languageserver-protocol` | LSP message type definitions |
| `vscode-languageserver-textdocument` | Incremental document sync |
| `@microsoft/tiktokenizer` | BPE tokenization (token counting for prompt budgets) |
| `@vscode/prompt-tsx` | Declarative prompt tree construction |
| `@vscode/chat-lib` | Inline edit data types, workspace observation |
| `web-tree-sitter` | WASM-based syntax parsing |
| `sqlite3` | Local persistent cache (e.g. for context or telemetry) |
| `jsonwebtoken` | Parsing and validating Copilot auth tokens (JWTs) |
| `applicationinsights` | Azure Application Insights telemetry |
| `https-proxy-agent` / `http-proxy-agent` | HTTP/HTTPS proxy tunneling |
| `mac-ca` | Reading macOS system certificate store |
| `windows-ca-certs` | Reading Windows system certificate store |
| `semver` | Version comparison (used in Node.js version checks) |
| `kerberos` | Optional Kerberos authentication support |

Sources: [copilot-language-server/dist/main.js.map:1-10]()

---

## Relationship to the Plugin

The diagram below maps the plugin-side code entities that interact with the language server to the server-side entry points they target.

**Plugin-to-server code entity map**

```mermaid
graph LR
    subgraph plugin ["Vim/Neovim Plugin"]
        CLIENT["autoload/copilot/client.vim\ns:Request / s:Notify / s:Call"]
        LUA["lua/_copilot.lua\nlsp_request / lsp_notify\nrpc_request"]
        HANDLERS["autoload/copilot/handlers.vim\ns:HandleLogMessage\ns:HandleShowMessageRequest\ns:HandleShowDocument"]
    end

    subgraph server ["Language Server (dist/)"]
        ENTRY["language-server.js"]
        MAIN["main.js\n(LSP connection handler)"]
        DIFF_W["diffWorker.js"]
        TFIDF_W["tfidfWorker.js"]
    end

    CLIENT -->|"getCompletionsCycling\ntextDocument/copilotPanelCompletion"| MAIN
    LUA -->|"vim.lsp transport (stdio)"| ENTRY
    ENTRY --> MAIN
    MAIN -->|"window/logMessage\nwindow/showMessageRequest\nwindow/showDocument"| HANDLERS
    MAIN -->|"worker_threads spawn"| DIFF_W
    MAIN -->|"worker_threads spawn"| TFIDF_W
```

Sources: [copilot-language-server/package.json:15-17](), [copilot-language-server/package.json:34-35]()

---

# Page: Server Initialization

# Server Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoload/copilot/client.vim](autoload/copilot/client.vim)
- [copilot-language-server/dist/assets/prompts.contributions.json](copilot-language-server/dist/assets/prompts.contributions.json)
- [copilot-language-server/dist/language-server.js](copilot-language-server/dist/language-server.js)
- [copilot-language-server/dist/main.js](copilot-language-server/dist/main.js)
- [copilot-language-server/dist/tfidfWorker.js](copilot-language-server/dist/tfidfWorker.js)
- [copilot-language-server/dist/tfidfWorker.js.map](copilot-language-server/dist/tfidfWorker.js.map)
- [copilot-language-server/package.json](copilot-language-server/package.json)

</details>



This page documents how the Copilot language server is started and how the LSP `initialize` handshake is completed. It covers: the Node.js entry point logic, how the Vim plugin resolves and spawns the server process, and how both sides confirm a live connection. For how responses are routed back after the server is running, see [Response Handling](#4.3). For the internal subsystems of `main.js` (completion requests, TF-IDF, workers), see [Request Processing](#4.2).

---

## Language Server Entrypoint

The language server's public entry point is [copilot-language-server/dist/language-server.js](), a small bootstrap script whose sole responsibility is to verify the Node.js runtime version and delegate to the real implementation.

### Node.js Version Check

**Figure 1: language-server.js startup decision**

```mermaid
flowchart TD
    A["language-server.js\nmain()"] --> B{"node major >= 22?"}
    B -- "yes" --> C["require('./main').main()"]
    B -- "no" --> D{"--node-ipc in argv?"}
    D -- "no" --> E["spawnSync platform native binary\n(node_modules/@github/copilot-language-server-PLATFORM-ARCH)"]
    E --> F{"result.status is number?"}
    F -- "yes" --> G["process.exit(result.status)"]
    F -- "no (binary not found)" --> H["try sibling directory path"]
    H --> I{"result.status is number?"}
    I -- "yes" --> G
    I -- "no" --> J["stderr: Node.js 22.0 required"]
    J --> K["process.exit(22)"]
    D -- "yes" --> J
```

Sources: [copilot-language-server/dist/language-server.js:1-35]()

The minimum version constants are defined at the top of the file:

```
const minMajor = 22;
const minMinor = 0;
```

If the running Node.js is too old and no native binary is found, the process exits with code `minMajor` (currently `22`). This exit code is not arbitrary — it is an intentional signal to the plugin side that Node.js 22.x is the minimum required version, as documented in a comment in the file.

### Native Binary Fallback

When Node.js < 22, the script looks for a pre-compiled native binary:

| Lookup path | Description |
|---|---|
| `../node_modules/@github/copilot-language-server-${process.platform}-${process.arch}/copilot-language-server[.exe]` | First attempt: binary from optional npm dependency |
| `../../copilot-language-server-${process.platform}-${process.arch}/copilot-language-server[.exe]` | Second attempt: sibling directory (alternate install layout) |

These optional platform packages are declared in `copilot-language-server/package.json` under `optionalDependencies`:

```json
"@github/copilot-language-server-win32-x64": "1.408.0",
"@github/copilot-language-server-linux-x64": "1.408.0",
"@github/copilot-language-server-linux-arm64": "1.408.0",
"@github/copilot-language-server-darwin-x64": "1.408.0",
"@github/copilot-language-server-darwin-arm64": "1.408.0"
```

Sources: [copilot-language-server/dist/language-server.js:13-26](), [copilot-language-server/package.json:39-45]()

---

## Plugin Side: Spawning the Server

The plugin creates and manages the server process through `copilot#client#New()` in `autoload/copilot/client.vim`. This function constructs the launch command, spawns the process, and initiates the LSP `initialize` handshake.

### Command Resolution: `s:Command()`

Before spawning anything, the plugin resolves which executable to use. `s:Command()` returns a `[node, argv, error]` triple.

**Figure 2: s:Command() resolution logic and related config variables**

```mermaid
flowchart TD
    A["s:Command()"] --> B{"Vim/Neovim\nversion too old?"}
    B -- "yes" --> ERR1["return error string"]
    B -- "no" --> C{"g:copilot_command set?"}
    C -- "yes" --> SCRIPT["script = expand(g:copilot_command)"]
    C -- "no" --> D{"g:copilot_version or\ng:copilot_npx set?"}
    D -- "yes (npx mode)" --> NPX["build npx argv\nfrom g:copilot_npx_command + version"]
    NPX --> NPXCHECK{"npx executable found?"}
    NPXCHECK -- "no" --> BUNDLED
    NPXCHECK -- "yes" --> SCRIPT
    D -- "no" --> BUNDLED["script = s:root /\ncopilot-language-server/dist/language-server.js"]
    SCRIPT --> EXECHECK{"script[0] is binary\n(not .js/.ts)?"}
    EXECHECK -- "yes" --> RETBIN["return [[], script, '']"]
    EXECHECK -- "no" --> READABLE{"script file readable?"}
    READABLE -- "no" --> ERR2["return error: Could not find ..."]
    READABLE -- "yes" --> NODE["node = g:copilot_node_command\nor 'node'"]
    NODE --> NODECHECK{"node executable found?"}
    NODECHECK -- "no" --> ERR3["return error: Node.js not found"]
    NODECHECK -- "yes" --> RET["return [node, script, '']"]
```

Sources: [autoload/copilot/client.vim:506-568]()

The bundled script path is assembled from the plugin root directory detected at load time:

```vim
let s:root = expand('<sfile>:h:h:h')
let s:script_name = 'copilot-language-server/dist/language-server.js'
```

The final launch command is assembled as: `node + argv + ['--stdio']`.

Sources: [autoload/copilot/client.vim:9](), [autoload/copilot/client.vim:514](), [autoload/copilot/client.vim:713]()

---

### Vim vs. Neovim Spawn Paths

`copilot#client#New()` has separate code paths for Vim and Neovim.

**Figure 3: copilot#client#New() — Vim vs. Neovim process startup paths**

```mermaid
flowchart LR
    NEW["copilot#client#New()"] --> CMD["s:Command()\nresolve node + argv"]
    CMD --> FAIL{"command_error\nnot empty?"}
    FAIL -- "yes" --> EARLYRET["set startup_error\nFlushAfterInitialized\nreturn instance"]
    FAIL -- "no" --> OPTS["build opts:\ninitializationOptions,\nworkspaceFolders,\nsettings"]
    OPTS --> NVIM{"has('nvim')?"}

    NVIM -- "yes (Neovim)" --> LUASTART["v:lua.require'_copilot'\n.lsp_start_client(command,\nname, methods, opts, settings)"]
    LUASTART --> NVIMID{"id is null?"}
    NVIMID -- "yes" --> NVIMERR["startup_error =\n'Neovim failed to start LSP client'"]
    NVIMID -- "no" --> NVIMREG["instance.client_id = id\ninstance.id = id\ns:instances[id] = instance"]

    NVIM -- "no (Vim)" --> VIMJOB["job_start(command,\nin_mode:'lsp', out_mode:'lsp',\nout_cb, err_cb, exit_cb)"]
    VIMJOB --> VIMREQ["instance.Request('initialize', opts,\ns:InitializeResult, s:InitializeError)"]
    VIMREQ --> VIMFLUSH["remove first after_initialized entry\n(sends initialize request immediately)"]
    VIMFLUSH --> VIMNOTIFY["Notify('workspace/didChangeConfiguration',\n{settings})"]
    VIMNOTIFY --> VIMREG["s:instances[instance.id] = instance"]
```

Sources: [autoload/copilot/client.vim:684-799]()

Key differences between the two paths:

| Aspect | Vim | Neovim |
|---|---|---|
| Process API | `job_start()` with `in_mode:'lsp'` | `vim.lsp.start_client()` via `lua/_copilot.lua` |
| `initialize` request | Sent explicitly in VimL via `instance.Request('initialize', ...)` | Sent by Neovim's LSP client automatically |
| Init callback | `s:InitializeResult` / `s:InitializeError` VimL functions | `copilot#client#LspInit(id, result)` called from Lua |
| Instance key | `job_info(job).process` (OS PID) | Neovim LSP client ID |

Sources: [autoload/copilot/client.vim:746-798]()

---

## LSP Initialize Handshake

### initializationOptions

The `opts` dict sent in the `initialize` request carries editor identity and workspace information:

```vim
opts.initializationOptions = {
  'editorInfo': copilot#client#EditorInfo(),
  'editorPluginInfo': copilot#client#EditorPluginInfo(),
}
```

| Key | Function | Example value |
|---|---|---|
| `editorInfo.name` | `copilot#client#EditorInfo()` | `"Neovim"` or `"Vim"` |
| `editorInfo.version` | `copilot#client#EditorInfo()` | `"0.10.0"` / `"9.1.0000"` |
| `editorPluginInfo.name` | `copilot#client#EditorPluginInfo()` | `"copilot.vim"` |
| `editorPluginInfo.version` | `copilot#client#EditorPluginInfo()` | current plugin version string |
| `copilotIntegrationId` | set if `g:copilot_integration_id` is a string | optional |

Sources: [autoload/copilot/client.vim:574-587](), [autoload/copilot/client.vim:714-720]()

### Vim-path: initialize Response Handlers

For Vim, two callback functions handle the `initialize` response:

**`s:InitializeResult(result, instance)`** [autoload/copilot/client.vim:616-619]():
1. Sends the `initialized` notification (required by LSP spec to complete the handshake).
2. Calls `s:PostInit(result, instance)`.

**`s:InitializeError(error, instance)`** [autoload/copilot/client.vim:621-626]():
- Records `startup_error` on the instance.
- Calls `instance.Close()`.

**`s:PostInit(result, instance)`** [autoload/copilot/client.vim:608-614]():
- Stores `result.serverInfo` on the instance (marks the server as successfully initialized).
- Stores `result.serverInfo.nodeVersion` if present.
- Calls `s:FlushAfterInitialized(instance)`.

### Neovim-path: LspInit callback

For Neovim, when the Neovim LSP client completes the `initialize` handshake, Lua calls back into VimL:

```vim
function! copilot#client#LspInit(id, initialize_result) abort
  if !has_key(s:instances, a:id)
    return
  endif
  call s:PostInit(a:initialize_result, s:instances[a:id])
endfunction
```

This arrives via the `on_init` callback registered in `lua/_copilot.lua`.

Sources: [autoload/copilot/client.vim:417-422]()

---

## Post-Initialization: Flushing the Queue

Before the server is initialized, all calls to `instance.Request()` and `instance.Notify()` are queued in `instance.after_initialized`. The queueing mechanism uses `s:AfterInitialized`:

```vim
function! s:AfterInitialized(fn, ...) dict abort
  call add(self.after_initialized, function(a:fn, [self] + a:000))
endfunction
```

Once `s:PostInit` calls `s:FlushAfterInitialized`, the `AfterInitialized` method is replaced with `s:AlreadyInitialized` (which defers immediately), and all queued callbacks are flushed via `copilot#util#Defer`.

**Figure 4: AfterInitialized queue lifecycle**

```mermaid
sequenceDiagram
    participant client as "copilot#client#New()"
    participant instance as "instance dict"
    participant queue as "after_initialized []"
    participant postinit as "s:PostInit()"
    participant flush as "s:FlushAfterInitialized()"

    client->>instance: "AfterInitialized = s:AfterInitialized (queuing)"
    Note over queue: "Request/Notify calls before init\nadd lambdas to after_initialized"
    client->>instance: "Request('initialize', ...)"
    Note over instance: "server process spawned"
    instance-->>postinit: "initialize response received"
    postinit->>flush: "s:FlushAfterInitialized(instance)"
    flush->>instance: "AfterInitialized = s:AlreadyInitialized (immediate)"
    flush->>queue: "Defer each queued Fn"
    Note over queue: "queue drained; future calls run immediately"
```

Sources: [autoload/copilot/client.vim:72-78](), [autoload/copilot/client.vim:376-383]()

---

## Settings Notification

Immediately after spawning (Vim path), the plugin sends `workspace/didChangeConfiguration` with the current settings:

```vim
call instance.Notify('workspace/didChangeConfiguration', {'settings': settings})
```

`copilot#client#Settings()` assembles the settings dict from global variables:

| Settings key | Source variable |
|---|---|
| `http.proxy` | `g:copilot_proxy` |
| `http.proxyStrictSSL` | `g:copilot_proxy_strict_ssl` |
| `github-enterprise.uri` | `g:copilot_enterprise_uri` |
| `github.copilot` | `g:copilot_settings` (dict) |
| Arbitrary top-level keys | `g:copilot_lsp_settings` (dict) |

Sources: [autoload/copilot/client.vim:589-606](), [autoload/copilot/client.vim:795]()

---

## Startup Error Detection

The plugin tracks startup errors via `instance.startup_error` and `instance.serverInfo`:

- **Success**: `s:PostInit` sets `instance.serverInfo` (a dict from the `initialize` result).
- **Failure**: `s:InitializeError` or `s:OnExit` sets `instance.startup_error`.

`s:StartupError()` blocks until one of the two is set:

```vim
function! s:StartupError() dict abort
  while (has_key(self, 'job') || has_key(self, 'client_id'))
        \ && !has_key(self, 'startup_error')
        \ && !has_key(self, 'serverInfo')
    sleep 10m
  endwhile
  ...
endfunction
```

### Exit Code Interpretation

`s:OnExit` [autoload/copilot/client.vim:385-415]() maps the server's exit code to a human-readable message:

| Exit code range | Meaning | Message |
|---|---|---|
| 0 | Clean shutdown | "Process exited with status 0" (Info level) |
| 18–99 | Node.js too old | "Node.js too old. Upgrade to X.x or newer" |
| Other non-zero | Unexpected crash | "Process exited with status N" (Warn level) |

The range 18–99 maps to required Node.js major versions. Exit code 22 (the current minimum) means "Node.js 22.x is required." This convention is explicitly designed in `language-server.js` as an affordance for the plugin, which may not have easy access to the server's stderr.

Sources: [autoload/copilot/client.vim:385-415](), [copilot-language-server/dist/language-server.js:28-33]()

---

## Full Initialization Sequence

**Figure 5: End-to-end initialization sequence (Vim path)**

```mermaid
sequenceDiagram
    participant core as "autoload/copilot.vim"
    participant client as "copilot#client#New()"
    participant s_Command as "s:Command()"
    participant job as "language-server.js (process)"
    participant main as "main.js"

    core->>client: "copilot#client#New()"
    client->>s_Command: "resolve [node, argv, error]"
    s_Command-->>client: "[['node'], ['...language-server.js'], '']"
    client->>job: "job_start(node + argv + ['--stdio'])"
    job->>job: "check Node.js >= 22"
    job->>main: "require('./main').main()"
    main-->>client: "(LSP connection established via stdio)"
    client->>main: "Request('initialize', {initializationOptions, capabilities, processId, workspaceFolders})"
    main-->>client: "initialize result {serverInfo, capabilities}"
    client->>client: "s:InitializeResult(result, instance)"
    client->>main: "Notify('initialized', {})"
    client->>client: "s:PostInit: store serverInfo, FlushAfterInitialized"
    client->>main: "Notify('workspace/didChangeConfiguration', {settings})"
    Note over client: "instance.AfterInitialized = s:AlreadyInitialized\nQueued requests now sent"
```

Sources: [autoload/copilot/client.vim:684-799](), [autoload/copilot/client.vim:608-619](), [copilot-language-server/dist/language-server.js:1-35]()

---

## Instance State Summary

After successful initialization, the `instance` dict (stored in `s:instances[instance.id]`) has the following key fields set:

| Field | Set by | Value |
|---|---|---|
| `id` | `copilot#client#New()` | OS PID (Vim) or Neovim client ID |
| `job` | `copilot#client#New()` (Vim) | Vim job handle |
| `client_id` | `copilot#client#New()` (Neovim) | Neovim LSP client ID |
| `serverInfo` | `s:PostInit()` | dict from `initialize` result |
| `node_version` | `s:PostInit()` | Node.js version string from server |
| `status` | `s:StatusNotification` | `{status, message}` from `didChangeStatus` |
| `workspaceFolders` | `copilot#client#New()` | dict of registered workspace folder URIs |
| `AfterInitialized` | Initially `s:AfterInitialized`, then `s:AlreadyInitialized` after init | function ref |

Sources: [autoload/copilot/client.vim:684-702](), [autoload/copilot/client.vim:608-614]()

---

# Page: Request Processing

# Request Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [copilot-language-server/dist/assets/prompts.contributions.json](copilot-language-server/dist/assets/prompts.contributions.json)
- [copilot-language-server/dist/language-server.js](copilot-language-server/dist/language-server.js)
- [copilot-language-server/dist/main.js](copilot-language-server/dist/main.js)
- [copilot-language-server/dist/main.js.map](copilot-language-server/dist/main.js.map)
- [copilot-language-server/dist/tfidfWorker.js](copilot-language-server/dist/tfidfWorker.js)
- [copilot-language-server/dist/tfidfWorker.js.map](copilot-language-server/dist/tfidfWorker.js.map)

</details>



This page describes the internal subsystems of the Copilot Language Server that handle a completion request from receipt to backend response. It covers prompt assembly, tokenization, TF-IDF workspace context scoring, and the HTTP interaction with the GitHub Copilot AI backend.

For how the language server starts up and the LSP handshake is performed, see [Server Initialization](#4.1). For how the response is routed back into the Vim plugin after the server finishes processing, see [Response Handling](#4.3). For the background worker processes and WASM parsers that support request processing, see [External Dependencies](#4.4).

---

## Overview

When the Vim plugin sends a `getCompletionsCycling` (or `textDocument/copilotPanelCompletion`) request over LSP, the language server's `main.js` bundle handles the full processing pipeline before calling out to the GitHub Copilot API. The pipeline consists of five major stages:

| Stage | Responsibility | Key Source Path |
|---|---|---|
| **Request routing** | Dispatch LSP method to handler | `main.js` (compiled) |
| **Context assembly** | Gather surrounding code, related files | `@vscode/chat-lib` inline edits layer |
| **Prompt construction** | Assemble FIM prompt using token budget | `prompt/src/`, `@vscode/prompt-tsx` |
| **TF-IDF scoring** | Rank workspace chunks for relevance | `lib/src/workspaceChunkSearch/tfidf/` |
| **Backend call** | POST to GitHub Copilot API via HTTPS | `https-proxy-agent`, `http-proxy-agent` |

Sources: [copilot-language-server/dist/main.js.map:1-4]()

---

## Request Routing Inside main.js

`main.js` is the compiled entrypoint that runs after the Node.js version check in `language-server.js`. It establishes an LSP connection and registers handlers for each supported LSP method. The source map reveals the original subsystems that feed into this handler table.

**Completion-related LSP methods handled:**

| LSP Method | Description |
|---|---|
| `getCompletionsCycling` | Inline ghost-text completions (cycling) |
| `textDocument/copilotPanelCompletion` | Panel-mode batch completions |
| `textDocument/inlineCompletion` | Standard LSP inline completion protocol |
| `textDocument/didOpen` / `didChange` | Document sync (triggers context update) |

The routing layer is built on top of `vscode-languageserver` (present in the source map as `node_modules/vscode-languageserver/lib/common/server.js`), which provides the connection object and request dispatcher.

**Title: LSP Request Entry and Dispatch in main.js**

```mermaid
flowchart TD
    A["vim plugin\n(autoload/copilot/client.vim)"] -->|"LSP over stdio/IPC"| B["vscode-languageserver\nconnection.onRequest()"]
    B --> C{"method?"}
    C -->|"getCompletionsCycling"| D["InlineCompletionManager\n(lib/src/...)"]
    C -->|"copilotPanelCompletion"| E["PanelCompletionManager\n(lib/src/...)"]
    C -->|"didOpen / didChange"| F["TextDocuments\n(vscode-languageserver-textdocument)"]
    F --> D
    F --> E
```

Sources: [copilot-language-server/dist/main.js.map:1-4](), [copilot-language-server/dist/language-server.js:1-35]()

---

## Prompt Construction and Tokenization

Before calling the AI backend, the server assembles a prompt that fits within the model's token budget. This involves two cooperating subsystems: the prompt renderer and the tokenizer.

### Fill-in-the-Middle (FIM) Format

The server uses Fill-in-the-Middle prompt structure. The tokenizer defines these special boundary tokens (visible in `tfidfWorker.js`, which shares the tokenizer package):

| Token Variable | Token String | Purpose |
|---|---|---|
| `gs` | `<\|fim_prefix\|>` | Start of prefix (code before cursor) |
| `bs` | `<\|fim_suffix\|>` | Start of suffix (code after cursor) |
| `_s` | `<\|fim_middle\|>` | Signals where the model should fill in |
| `zt` | `<\|endoftext\|>` | End-of-sequence token |

The prompt is therefore structured as:

```
<|fim_prefix|>{code before cursor}<|fim_suffix|>{code after cursor}<|fim_middle|>
```

Sources: [copilot-language-server/dist/tfidfWorker.js:1-5](), [copilot-language-server/dist/tfidfWorker.js.map:1-4]()

### prompt-tsx Renderer

Prompt assembly uses `@vscode/prompt-tsx` (present in the main.js source map), a JSX-like declarative system for composing prompt content. Key classes from its source map entries:

| File | Role |
|---|---|
| `promptRenderer.js` | Renders prompt element trees into strings |
| `materialized.js` | Represents a resolved prompt with token counts |
| `promptElement.js` | Base class for prompt content blocks |
| `promptElements.js` | Built-in element types (code, text, file) |
| `tokenizer/tokenizer.js` | Token-aware budget allocation |

Sources: [copilot-language-server/dist/main.js.map:1-4]()

### TikTokenizer

The tokenizer is `@microsoft/tiktokenizer`, bundled inside both `main.js` and `tfidfWorker.js`. It implements Byte-Pair Encoding (BPE) tokenization.

**Title: TikTokenizer Internal Structure (from @microsoft/tiktokenizer)**

```mermaid
classDiagram
    class TikTokenizer {
        +encode(text, allowedSpecial) int[]
        +encodeTrimSuffix(text, maxTokens, allowedSpecial) TokenResult
        +encodeTrimPrefix(text, maxTokens, allowedSpecial) TokenResult
        +decode(tokenIds) string
        -cache: LRUCache
        -encoder: BinaryMap
        -regex: RegExp
    }
    class BinaryMap {
        +get(bytes, start, end) int
        +set(bytes, value)
        -nested: Map
        -final: Map
    }
    class LRUCache {
        +get(key) value
        +set(key, value)
        -nodes: Map
        -size: int
    }
    TikTokenizer --> BinaryMap : "uses for BPE lookup"
    TikTokenizer --> LRUCache : "caches encoded strings"
```

**Model-to-encoding mapping** (defined in `MODEL_TO_ENCODING`):

| Model | Encoding |
|---|---|
| `gpt-4o` | `o200k_base` |
| `gpt-4` | `cl100k_base` |
| `gpt-3.5-turbo` | `cl100k_base` |
| `text-davinci-002/003` | `p50k_base` |
| `davinci`, `curie`, `babbage`, `ada` | `r50k_base` |

The `encodeTrimSuffix` and `encodeTrimPrefix` methods are the key API for prompt budget enforcement: they truncate to a token limit while preserving either the beginning or end of the content respectively.

Sources: [copilot-language-server/dist/tfidfWorker.js:1-5](), [copilot-language-server/dist/tfidfWorker.js.map:1-4]()

---

## TF-IDF Context Scoring

The language server runs a TF-IDF (Term Frequency–Inverse Document Frequency) subsystem to score and select relevant workspace file chunks for inclusion in the prompt. This subsystem runs in a dedicated worker thread (`tfidfWorker.js`).

### Architecture

**Title: TF-IDF Subsystem Components and Data Flow**

```mermaid
flowchart TD
    MAIN["main.js\nInlineCompletionManager"] -->|"postMessage (tfidfMessaging)"| PROXY["WorkerProxy\n(workerProxy.ts)"]
    PROXY -->|"worker_threads"| WORKER["tfidfWorkerMain.ts\n(tfidfWorker.js)"]
    WORKER --> TF["TfidfWorker\n(tfidfWorker.ts)"]
    TF --> CHUNK["NaiveChunkingService\n(naiveChunkingService.ts)"]
    CHUNK --> CHUNKER["NaiveChunker\n(naiveChunker.ts)"]
    CHUNKER -->|"chunk text"| SPLIT["termSplitter.ts\n(term extraction)"]
    TF --> PERSIST["PersistentTfIdf\n(persistentTfIdf.ts)"]
    PERSIST -->|"sqlite3"| DB[("SQLite DB")]
    TF --> HEAP["SimpleHeap\n(simpleHeap.ts)\ntop-k results"]
    HEAP --> PROXY
    PROXY --> MAIN
```

### Component Roles

| Component | Source File | Responsibility |
|---|---|---|
| `WorkerProxy` | `lib/src/workspaceChunkSearch/tfidf/worker/workerProxy.ts` | Wraps worker thread, provides async RPC interface |
| `tfidfWorkerMain` | `lib/src/workspaceChunkSearch/tfidf/worker/tfidfWorkerMain.ts` | Worker thread entry; receives messages, calls `TfidfWorker` |
| `TfidfWorker` | `lib/src/workspaceChunkSearch/tfidf/worker/tfidfWorker.ts` | Core TF-IDF query and index update logic |
| `NaiveChunkingService` | `lib/src/workspaceChunkSearch/tfidf/chunking/naiveChunkingService.ts` | Coordinates chunking of workspace documents |
| `NaiveChunker` | `lib/src/workspaceChunkSearch/tfidf/chunking/naiveChunker.ts` | Splits documents into fixed-size overlapping chunks |
| `PersistentTfIdf` | `lib/src/workspaceChunkSearch/tfidf/persistentTfIdf.ts` | Stores TF-IDF index in SQLite for persistence across sessions |
| `SimpleHeap` | `lib/src/workspaceChunkSearch/tfidf/utils/simpleHeap.ts` | Maintains top-k scored results during query |
| `termSplitter` | `lib/src/workspaceChunkSearch/tfidf/utils/termSplitter.ts` | Extracts searchable terms from source code text |
| message types | `lib/src/workspaceChunkSearch/tfidf/worker/tfidfMessaging.ts` | Defines the typed message protocol between main and worker |

### Message Protocol

Communication between `main.js` and the `tfidfWorker.js` thread is defined by `tfidfMessaging.ts`. The protocol follows a request/response pattern over `worker_threads` `postMessage`, mediated by `WorkerProxy`. Operations include:
- **Index update**: triggered when documents open or change (`didOpen`, `didChange`)
- **Query**: issued before prompt assembly; returns a ranked list of chunk results with scores
- **Delete**: removes a document's chunks when it is closed

### Tokenization in the Worker

The TF-IDF worker bundles the same `TikTokenizer` to measure chunk sizes in tokens (not raw bytes). This ensures chunk boundaries align with the model's token budget constraints. The `prompt/src/tokenization/` files provide the bridge between the generic tokenizer and the chunking system.

Sources: [copilot-language-server/dist/tfidfWorker.js.map:1-4](), [copilot-language-server/dist/tfidfWorker.js:1-5]()

---

## Tree-Sitter Syntax Parsing

The source map for `main.js` includes `web-tree-sitter/tree-sitter.js` and multiple `tree-sitter-*.wasm` parser files. Tree-sitter is used during context assembly to perform syntax-aware operations:

- Identifying the syntactic scope of the cursor position (function, class, block)
- Extracting structurally meaningful code segments for the prompt prefix/suffix
- Enabling language-aware chunking in the TF-IDF subsystem

Tree-sitter runs synchronously on the main thread (not in the worker), using WebAssembly parsers loaded at startup. See [External Dependencies](#4.4) for the full list of supported language parsers.

Sources: [copilot-language-server/dist/main.js.map:1-4]()

---

## GitHub Copilot AI Backend Interaction

After the prompt is assembled and trimmed to fit the token budget, the server POSTs it to the GitHub Copilot API endpoint. This is the only network call in the pipeline.

### HTTP Transport

The server uses Node.js's built-in `https` module, with proxy support provided by `https-proxy-agent` and `http-proxy-agent`. Proxy configuration comes from the `HTTPS_PROXY` / `HTTP_PROXY` environment variables or the LSP workspace configuration passed during initialization.

```
Assembled Prompt
      │
      ▼
https-proxy-agent / http-proxy-agent
      │
      ▼
GitHub Copilot API (POST /completions)
```

### Authentication

The source map includes `jsonwebtoken`, indicating the server manages OAuth tokens (the Copilot GitHub token) and may decode or verify JWT claims to check token expiry before making requests. Token refresh is handled internally without re-prompting the user.

### Streaming Responses

For panel completions (`textDocument/copilotPanelCompletion`), the API response is streamed. The server forwards partial results back to the Vim plugin as LSP progress notifications, which the plugin's `autoload/copilot/panel.vim` handler renders incrementally.

**Title: Full Request Processing Pipeline with Code Entities**

```mermaid
sequenceDiagram
    participant VimClient as "autoload/copilot/client.vim"
    participant LuaBridge as "lua/_copilot.lua"
    participant LSP as "main.js (vscode-languageserver)"
    participant TfIdf as "tfidfWorker.js (TfidfWorker)"
    participant Prompt as "promptRenderer.js (@vscode/prompt-tsx)"
    participant Tok as "TikTokenizer (@microsoft/tiktokenizer)"
    participant API as "GitHub Copilot API"

    VimClient->>LuaBridge: "lsp_request(client_id, getCompletionsCycling, params)"
    LuaBridge->>LSP: "LSP stdio/IPC"
    LSP->>TfIdf: "WorkerProxy.postMessage (tfidfMessaging)"
    TfIdf-->>LSP: "ranked chunks (SimpleHeap results)"
    LSP->>Prompt: "render prompt elements"
    Prompt->>Tok: "encodeTrimSuffix / encodeTrimPrefix"
    Tok-->>Prompt: "token-budget-fit text"
    Prompt-->>LSP: "assembled FIM prompt string"
    LSP->>API: "POST /completions (HTTPS)"
    API-->>LSP: "completion candidates (streaming)"
    LSP-->>LuaBridge: "LSP response / progress"
    LuaBridge->>VimClient: "copilot#client#LspResponse(id, result)"
```

Sources: [copilot-language-server/dist/main.js.map:1-4](), [copilot-language-server/dist/tfidfWorker.js.map:1-4]()

---

## SQLite Persistence

The `sqlite3` package appears in the `main.js` source map as a dependency of `PersistentTfIdf`. The TF-IDF index (term frequencies, document frequencies, chunk metadata) is stored in a SQLite database so that it survives language server restarts. On startup, the server rehydrates its index from disk rather than re-indexing the entire workspace from scratch.

Sources: [copilot-language-server/dist/main.js.map:1-4]()

---

## Worker Thread Management

The `microjob` package (visible in `main.js`'s source map at `node_modules/microjob/dist/worker-pool.js` and `worker-pool.js`) provides a thread-pool abstraction on top of Node.js `worker_threads`. The diff computation worker (`diffWorker.js`) is also managed through this layer.

| Worker | File | Purpose |
|---|---|---|
| TF-IDF worker | `tfidfWorker.js` | Workspace chunk indexing and scoring |
| Diff worker | `diffWorker.js` | Myers diff / DP diff for completion post-processing |

Both workers are spawned by `main.js` at startup and communicate exclusively via `postMessage`, with message types defined in their respective messaging modules.

Sources: [copilot-language-server/dist/main.js.map:1-4]()

---

# Page: Response Handling

# Response Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoload/copilot/client.vim](autoload/copilot/client.vim)
- [autoload/copilot/handlers.vim](autoload/copilot/handlers.vim)
- [copilot-language-server/LICENSE](copilot-language-server/LICENSE)
- [copilot-language-server/dist/crypt32-arm64.node](copilot-language-server/dist/crypt32-arm64.node)
- [copilot-language-server/dist/crypt32.node](copilot-language-server/dist/crypt32.node)
- [lua/_copilot.lua](lua/_copilot.lua)

</details>



This page documents how LSP responses from the Copilot language server are routed back into the Vim/Neovim plugin. It covers the Lua bridge callbacks, the `copilot#client#LspResponse` dispatch path, and the `window/*` notification handlers. For how the plugin constructs and sends requests, see page 2.3. For how completion results are rendered as ghost text, see page 3.1.

## Overview

When the Copilot language server produces a result — whether a response to a request or a server-initiated notification — control must flow back into VimL. This involves two distinct paths:

1. **Request responses** — server replies to requests made by the plugin (e.g., `getCompletionsCycling`). On Neovim, the Lua bridge intercepts these via `lsp_request` callbacks and calls `copilot#client#LspResponse`. On Vim, responses arrive via the job's `out_cb` and are dispatched through `s:OnMessage`.

2. **Server-initiated notifications** — messages sent by the server without a preceding request (e.g., `window/logMessage`, `didChangeStatus`). These are registered as handlers in `lsp_start_client` on Neovim, or merged into `instance.methods` on Vim, and ultimately routed through `copilot#client#LspHandle` → `s:OnMessage` → `s:DispatchMessage`.

Sources: [autoload/copilot/client.vim:324-368](), [lua/_copilot.lua:12-73]()

## Response Processing Architecture

**Full response routing pipeline**

```mermaid
flowchart TD
    LS["Copilot Language Server"]

    subgraph nvim_path ["Neovim path (lua/_copilot.lua)"]
        LR["lsp_request()\nregisters per-request handler"]
        LH["lsp_start_client()\nregisters notification handlers"]
        LspR["copilot#client#LspResponse(id, opts)"]
        LspH["copilot#client#LspHandle(id, request)"]
        LspInit["copilot#client#LspInit(id, result)"]
        LspExit["copilot#client#LspExit(id, code, signal)"]
    end

    subgraph vim_path ["Vim path (autoload/copilot/client.vim)"]
        OutCB["out_cb job callback"]
    end

    subgraph dispatch ["VimL dispatch (autoload/copilot/client.vim)"]
        OnMsg["s:OnMessage(instance, body)"]
        OnResp["s:OnResponse(instance, response)"]
        DispMsg["s:DispatchMessage(instance, method, handler, id, params)"]
        PostInit["s:PostInit(result, instance)"]
        OnExit["s:OnExit(instance, code)"]
    end

    subgraph handlers ["Registered handlers"]
        Notifs["s:notifications dict"]
        VimH["s:vim_handlers dict"]
    end

    LS -->|"LSP JSON-RPC"| LR
    LS -->|"LSP JSON-RPC"| LH
    LS -->|"LSP JSON-RPC"| OutCB
    LR -->|"vim.call"| LspR
    LH -->|"vim.call"| LspH
    LspR --> OnResp
    LspH --> OnMsg
    OutCB --> OnMsg
    OnMsg -->|"no 'method' key"| OnResp
    OnMsg -->|"has 'method' key"| DispMsg
    DispMsg --> Notifs
    DispMsg --> VimH
    LspInit --> PostInit
    LspExit --> OnExit
```

Sources: [lua/_copilot.lua:12-73](), [autoload/copilot/client.vim:306-430]()

## Lua Bridge Callbacks

The Lua file `lua/_copilot.lua` acts as the bridge between Neovim's `vim.lsp` API and the VimL client layer. It exposes three entry points that feed data back into VimL:

| Lua function | VimL function called | Trigger |
|---|---|---|
| `lsp_request` handler | `copilot#client#LspResponse` | Server replies to a request |
| `lsp_start_client` per-method handlers | `copilot#client#LspHandle` | Server sends a notification |
| `on_init` callback | `copilot#client#LspInit` | LSP initialize handshake completes |
| `on_exit` callback | `copilot#client#LspExit` | Server process exits |

### `lsp_request` and `copilot#client#LspResponse`

When `copilot.lsp_request` sends a request, it registers an anonymous Lua handler closure. When the server replies, this closure packages the result as `{ id, error, result }` and calls `copilot#client#LspResponse`.

[lua/_copilot.lua:55-73]()

`copilot#client#LspResponse` looks up the instance by `client_id` and forwards the options object to `s:OnResponse`.

[autoload/copilot/client.vim:432-437]()

### Notification handlers in `lsp_start_client`

For each method name in `handler_names` (derived from `keys(instance.methods)`), `lsp_start_client` registers a Lua handler that calls `copilot#client#LspHandle`. This is how server-initiated notifications such as `window/logMessage` or `didChangeStatus` reach VimL on Neovim.

[lua/_copilot.lua:12-26]()

The `window/showDocument` method gets special treatment: it is registered directly as `showDocument` (a local Lua function) which first checks for a Neovim fallback handler and whether a `copilot_browser` is configured, then either calls the VimL handler or the built-in Neovim handler.

[lua/_copilot.lua:3-10]()

### `copilot#client#LspHandle`

This public VimL function is called by the Lua notification handlers. It looks up the instance by ID and calls `s:OnMessage`.

[autoload/copilot/client.vim:491-496]()

### Lifecycle callbacks: `LspInit` and `LspExit`

`copilot#client#LspInit` is called from the Neovim `on_init` callback with the `initialize` result. It calls `s:PostInit`, which stores `serverInfo` and flushes the `after_initialized` queue so buffered requests can be sent.

[autoload/copilot/client.vim:417-422](), [autoload/copilot/client.vim:608-614]()

`copilot#client#LspExit` is called from the Neovim `on_exit` callback (scheduled via `vim.schedule`). It removes the instance and calls `s:OnExit`, which rejects all pending requests and logs the exit status.

[autoload/copilot/client.vim:424-430](), [lua/_copilot.lua:46-50]()

## Core Response Dispatch

### `s:OnMessage` — message routing

`s:OnMessage` is the shared entry point for all incoming messages on the Vim job path. It inspects the message body:

- If the body has no `method` key, it is a response to a prior request and is forwarded to `s:OnResponse`.
- If the body has a `method` key, it is a server-initiated notification or request. The method is looked up in `instance.methods` and dispatched via `s:DispatchMessage`. If the method is unknown and has an ID, a JSON-RPC error is returned. Unknown notifications (no ID) are logged at debug level.

[autoload/copilot/client.vim:324-339]()

### `s:OnResponse` — request-response correlation

`s:OnResponse` processes replies to prior requests. Each pending request is stored in `instance.requests` keyed by its LSP request ID.

**Success path:** The request is removed from `instance.requests`, `resolve` callbacks are moved out, `request.status` is set to `'success'`, and each callback is queued with `timer_start(0, ...)`. The timer ensures callbacks run outside the current call stack.

**Error path:** Delegates to `s:RejectRequest`.

[autoload/copilot/client.vim:341-368]()

**Request-response correlation sequence (Neovim path)**

```mermaid
sequenceDiagram
    participant core as "autoload/copilot.vim"
    participant client as "autoload/copilot/client.vim"
    participant lua as "lua/_copilot.lua"
    participant ls as "Language Server"

    core->>client: "instance.Request('getCompletionsCycling', params)"
    client->>client: "s:NvimRequest() → s:SetUpRequest()\nstores request in instance.requests[id]"
    client->>lua: "v:lua.require'_copilot'.lsp_request(client_id, method, params, bufnr)"
    lua->>ls: "client:request() — JSON-RPC over stdio"
    ls-->>lua: "LSP response {id, result}"
    lua-->>client: "vim.call('copilot#client#LspResponse', client_id, {id, result})"
    client->>client: "s:OnResponse() — removes request from instance.requests"
    client->>client: "timer_start(0, s:Callback) — queues resolve callbacks"
    client-->>core: "callback fires with result"
```

Sources: [autoload/copilot/client.vim:341-368](), [autoload/copilot/client.vim:451-473](), [lua/_copilot.lua:55-73]()

### `s:DispatchMessage` — notification and RPC request handling

For server-initiated messages, `s:DispatchMessage` calls the registered handler function with `(params, instance)`. If the message has a request ID (i.e., it requires a reply), the return value is sent back to the server. Exceptions are caught and returned as error responses with code `-32000`.

[autoload/copilot/client.vim:306-322]()

### `s:RejectRequest`

When a request fails (server error, cancellation, or connection loss), `s:RejectRequest`:

1. Sets `request.status` to `'error'` and stores the error
2. Queues all `reject` callbacks via `timer_start`
3. Suppresses log output for expected error codes (`-32800` canceled, `-32096` connection inactive); logs unexpected errors at Error or Debug level depending on whether any reject handlers were registered

[autoload/copilot/client.vim:49-70]()

Known error constants:

| Constant | Code | Message |
|---|---|---|
| `s:error_canceled` | `-32800` | `Canceled` |
| `s:error_exit` | `-32097` | `Process exited` |
| `s:error_connection_inactive` | `-32096` | `Connection inactive` |

Sources: [autoload/copilot/client.vim:5-7]()

## Notification Handlers

**Handler registration**

```mermaid
flowchart LR
    subgraph s_notifications ["s:notifications (both Vim + Neovim)"]
        progress["'$/progress'\n→ s:Progress"]
        featureFlags["'featureFlagsNotification'\n→ s:Nop"]
        status["'didChangeStatus'\n→ s:StatusNotification"]
        logMsg["'window/logMessage'\n→ copilot#handlers#window_logMessage"]
    end

    subgraph s_vim_handlers ["s:vim_handlers (Vim only)"]
        showMsgReq["'window/showMessageRequest'\n→ copilot#handlers#window_showMessageRequest"]
        showDoc["'window/showDocument'\n→ copilot#handlers#window_showDocument"]
    end

    subgraph lua_handlers ["lua/_copilot.lua (Neovim only)"]
        luaShowDoc["showDocument local fn\n→ copilot#handlers#window_showDocument\nor vim.lsp built-in fallback"]
        luaGeneric["per-method handlers\n→ copilot#client#LspHandle"]
    end

    DispMsg["s:DispatchMessage"] --> s_notifications
    DispMsg --> s_vim_handlers
    LuaNotif["lsp_start_client handlers"] --> lua_handlers
```

Sources: [autoload/copilot/client.vim:667-677](), [lua/_copilot.lua:3-26]()

### Registered handlers summary

| Notification method | Handler | Registered in | Purpose |
|---|---|---|---|
| `$/progress` | `s:Progress` | `s:notifications` | Delivers streaming partial results to per-token callbacks |
| `featureFlagsNotification` | `s:Nop` | `s:notifications` | Acknowledged, ignored |
| `didChangeStatus` | `s:StatusNotification` | `s:notifications` | Updates `instance.status` |
| `window/logMessage` | `copilot#handlers#window_logMessage` | `s:notifications` | Writes server log messages to the Copilot logger |
| `window/showMessageRequest` | `copilot#handlers#window_showMessageRequest` | `s:vim_handlers` (Vim), Lua handler (Neovim) | Shows a dialog with action choices |
| `window/showDocument` | `copilot#handlers#window_showDocument` | `s:vim_handlers` (Vim), Lua `showDocument` (Neovim) | Opens a URI in the configured browser |

### `window/logMessage`

`copilot#handlers#window_logMessage` reads `params.type` (an LSP `MessageType` integer) and `params.message`, then calls `copilot#logger#Raw` to write the message to the Copilot log buffer.

[autoload/copilot/handlers.vim:1-3]()

### `window/showMessageRequest`

`copilot#handlers#window_showMessageRequest` renders a Vim `inputlist()` dialog with the server's message and action titles. It returns the selected action dict (or `v:null` if the user cancels). Because it returns a value, `s:DispatchMessage` sends this return value back to the server as a JSON-RPC reply.

[autoload/copilot/handlers.vim:5-9]()

### `window/showDocument`

`copilot#handlers#window_showDocument` handles URIs that should be opened externally. It uses `copilot#Browser()` to find the configured browser command and spawns it via `copilot#job#Stream`. It polls for up to 1 second for the process exit code, then returns `{'success': true/false}`.

On Neovim, `lua/_copilot.lua` wraps this: if a Neovim built-in `window/showDocument` handler exists and the URI is not external (or no `copilot_browser` is set), it delegates to the built-in; otherwise it calls the VimL handler directly.

[autoload/copilot/handlers.vim:15-31](), [lua/_copilot.lua:3-10]()

### `$/progress`

`s:Progress` looks up `params.token` in `instance.progress` — a dict populated by `s:PreprocessParams` when a request includes a `*Token` parameter (e.g., `partialResultToken`). If a callback is registered for that token, it is called with `params.value`. This is how panel streaming partial completions are delivered.

[autoload/copilot/client.vim:661-665](), [autoload/copilot/client.vim:226-237]()

## Error Response Handling

`s:RejectRequest` is called both from `s:OnResponse` (when the server sends an error reply) and from internal paths such as `s:Cancel`, `s:OnExit`, and `s:NvimDoRequest` (connection failures).

**`s:RejectRequest` flow**

```mermaid
flowchart TD
    RejectReq["s:RejectRequest(request, error)"]
    CheckStatus["request.status == 'running'?"]
    Noop["return (already settled)"]
    SetError["set request.status = 'error'\ndeepcopy error into request.error"]
    QueueCbs["timer_start(0, s:Callback) for each reject handler"]
    CheckCode["error.code in [-32800, -32096]?"]
    Silent["return silently"]
    HasReject["len(reject) > 0?"]
    LogDebug["copilot#logger#Debug(msg)"]
    LogError["copilot#logger#Error(msg)"]

    RejectReq --> CheckStatus
    CheckStatus -->|"no"| Noop
    CheckStatus -->|"yes"| SetError
    SetError --> QueueCbs
    SetError --> CheckCode
    CheckCode -->|"yes (canceled/inactive)"| Silent
    CheckCode -->|"no"| HasReject
    HasReject -->|"yes"| LogDebug
    HasReject -->|"no"| LogError
```

Sources: [autoload/copilot/client.vim:49-70]()

## Status Response Handling

The language server periodically sends status updates, which the plugin handles through the `s:StatusNotification` function. This allows the plugin to:

1. Track the server's current state
2. Display status messages to the user
3. Adjust behavior based on server availability

The status information can be accessed through commands like `:Copilot status`.

Sources: [autoload/copilot/client.vim:595-597](autoload/copilot/client.vim:595-597), [autoload/copilot.vim:600-617](autoload/copilot.vim:600-617)

## Conclusion

The response handling system in Copilot.vim is a sophisticated component that:

1. Processes asynchronous responses from the language server
2. Matches responses to their originating requests
3. Updates the editor UI with suggestions and status information
4. Manages error states and notifications

This system allows for the seamless integration of Copilot's AI-assisted coding capabilities into the Vim/Neovim editing experience.

---

# Page: External Dependencies

# External Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoload/copilot/handlers.vim](autoload/copilot/handlers.vim)
- [copilot-language-server/LICENSE](copilot-language-server/LICENSE)
- [copilot-language-server/dist/assets/prompts.contributions.json](copilot-language-server/dist/assets/prompts.contributions.json)
- [copilot-language-server/dist/crypt32-arm64.node](copilot-language-server/dist/crypt32-arm64.node)
- [copilot-language-server/dist/crypt32.node](copilot-language-server/dist/crypt32.node)
- [copilot-language-server/dist/diffWorker.js](copilot-language-server/dist/diffWorker.js)
- [copilot-language-server/dist/diffWorker.js.map](copilot-language-server/dist/diffWorker.js.map)
- [copilot-language-server/dist/language-server.js](copilot-language-server/dist/language-server.js)
- [copilot-language-server/dist/tfidfWorker.js](copilot-language-server/dist/tfidfWorker.js)
- [copilot-language-server/dist/tfidfWorker.js.map](copilot-language-server/dist/tfidfWorker.js.map)
- [copilot-language-server/dist/tree-sitter-c-sharp.wasm](copilot-language-server/dist/tree-sitter-c-sharp.wasm)
- [copilot-language-server/dist/tree-sitter-cpp.wasm](copilot-language-server/dist/tree-sitter-cpp.wasm)
- [copilot-language-server/dist/tree-sitter-go.wasm](copilot-language-server/dist/tree-sitter-go.wasm)
- [copilot-language-server/dist/tree-sitter-java.wasm](copilot-language-server/dist/tree-sitter-java.wasm)
- [copilot-language-server/dist/tree-sitter-javascript.wasm](copilot-language-server/dist/tree-sitter-javascript.wasm)
- [copilot-language-server/dist/tree-sitter-php.wasm](copilot-language-server/dist/tree-sitter-php.wasm)
- [copilot-language-server/dist/tree-sitter-python.wasm](copilot-language-server/dist/tree-sitter-python.wasm)
- [copilot-language-server/dist/tree-sitter-ruby.wasm](copilot-language-server/dist/tree-sitter-ruby.wasm)
- [copilot-language-server/dist/tree-sitter-tsx.wasm](copilot-language-server/dist/tree-sitter-tsx.wasm)

</details>



This page documents the bundled runtime dependencies packaged inside the Copilot language server (`copilot-language-server/dist/`): the two background worker threads, the tree-sitter WASM parser suite, and the platform-specific native binaries. For an overview of how the language server starts up and connects to the plugin, see [4.1](#4.1). For how requests are processed using these subsystems, see [4.2](#4.2).

---

## Overview

The language server is a single Node.js bundle that ships all its dependencies inline. The runtime dependency surface divides into four categories:

| Category | Files | Purpose |
|---|---|---|
| Background workers | `diffWorker.js`, `tfidfWorker.js` | Offloaded CPU-intensive computation via `worker_threads` |
| Syntax parsers | `tree-sitter-*.wasm` | Language-aware code tokenization and chunking |
| Native binaries | `crypt32.node`, `copilot-language-server-{platform}-{arch}` | Platform-specific crypto and fallback runtime |
| Compiled npm packages | `@microsoft/tiktokenizer`, `@vscode/chat-lib` | Tokenization and VS Code editor utilities, bundled into workers |

**Dependency layout diagram:**

```mermaid
graph TD
    LS_ENTRY["language-server.js\n(entry point)"]
    LS_MAIN["main.js\n(LSP handler)"]
    
    subgraph workers["Worker Threads (worker_threads)"]
        DIFF["diffWorker.js"]
        TFIDF["tfidfWorker.js"]
    end
    
    subgraph wasm["WASM Parsers (tree-sitter)"]
        TS_JS["tree-sitter-javascript.wasm"]
        TS_PY["tree-sitter-python.wasm"]
        TS_GO["tree-sitter-go.wasm"]
        TS_JAVA["tree-sitter-java.wasm"]
        TS_CPP["tree-sitter-cpp.wasm"]
        TS_RUBY["tree-sitter-ruby.wasm"]
        TS_PHP["tree-sitter-php.wasm"]
        TS_TSX["tree-sitter-tsx.wasm"]
    end
    
    subgraph native["Native Binaries"]
        CRYPT32["crypt32.node\n(Windows only)"]
        FALLBACK["copilot-language-server-platform-arch\n(Node version fallback)"]
    end
    
    LS_ENTRY -->|"delegates to"| LS_MAIN
    LS_ENTRY -->|"spawnSync fallback"| FALLBACK
    LS_MAIN -->|"new Worker()"| DIFF
    LS_MAIN -->|"new Worker()"| TFIDF
    LS_MAIN -->|"loads at runtime"| wasm
    LS_MAIN -->|"require() on win32"| CRYPT32
```

Sources: [copilot-language-server/dist/language-server.js:1-35](), [copilot-language-server/dist/tfidfWorker.js.map:1-4](), [copilot-language-server/dist/diffWorker.js.map:1-4]()

---

## Background Worker Threads

Both workers are self-contained bundles loaded via Node.js `worker_threads`. They do not import from `main.js` and communicate with it only through message passing.

### diffWorker.js

`diffWorker.js` implements line-level and character-level diff computation, used by the Next Edit Suggestions feature.

**Exported API (via `worker_threads` message protocol):**

| Export | Description |
|---|---|
| `computeDiff` | Async diff computation |
| `computeDiffSync` | Synchronous diff computation |

**Internal source modules (from source map):**

```mermaid
graph TD
    DW_MAIN["diffWorkerMain.ts\n(entry)"]
    DW_WORKER["diffWorker.ts\n(message handler)"]
    DLC["defaultLinesDiffComputer.ts"]
    
    subgraph algorithms["Diff Algorithms"]
        MYERS["myersDiffAlgorithm.ts"]
        DP["dynamicProgrammingDiffing.ts"]
    end
    
    subgraph support["Support Modules"]
        LINES_SLICE["linesSliceCharSequence.ts"]
        LINE_SEQ["lineSequence.ts"]
        MOVED["computeMovedLines.ts"]
        HEURISTICS["heuristicSequenceOptimizations.ts"]
        RANGE_MAP["rangeMapping.ts"]
    end
    
    DW_MAIN --> DW_WORKER
    DW_WORKER --> DLC
    DLC --> algorithms
    DLC --> support
```

The diff algorithms originate from `lib/src/nextEditSuggestions/vscode-copilot/src/util/vs/editor/common/diff/`. The `myersDiffAlgorithm.ts` and `dynamicProgrammingDiffing.ts` modules implement the two diff strategies selected based on input size.

Sources: [copilot-language-server/dist/diffWorker.js.map:1-4](), [copilot-language-server/dist/diffWorker.js:1-6]()

---

### tfidfWorker.js

`tfidfWorker.js` implements workspace chunk search using TF-IDF scoring. It maintains a persistent index of workspace files and responds to search queries for context retrieval.

**Internal source modules (from source map):**

```mermaid
graph TD
    TW_MAIN["tfidfWorkerMain.ts\n(entry)"]
    TW_WORKER["tfidfWorker.ts\n(message handler)"]
    PERSIST["persistentTfIdf.ts\n(index state)"]
    CHUNK_SVC["naiveChunkingService.ts"]
    CHUNKER["naiveChunker.ts"]
    TERM_SPLIT["termSplitter.ts"]
    HEAP["simpleHeap.ts\n(top-k results)"]
    MESSAGING["tfidfMessaging.ts\n(protocol types)"]
    PROXY["workerProxy.ts"]
    
    subgraph tokenizer_pkg["@microsoft/tiktokenizer (bundled)"]
        TIKTOKEN["TikTokenizer"]
        BPE["bytePairEncode"]
        BINARY_MAP["BinaryMap"]
        LRU["LRUCache"]
    end
    
    subgraph tokenizer_src["prompt/src/tokenization/"]
        TOK_INDEX["index.ts"]
        TOK_IMPL["tokenizer.ts"]
    end
    
    TW_MAIN --> TW_WORKER
    TW_WORKER --> PERSIST
    TW_WORKER --> MESSAGING
    TW_WORKER --> PROXY
    PERSIST --> CHUNK_SVC
    CHUNK_SVC --> CHUNKER
    PERSIST --> TERM_SPLIT
    PERSIST --> HEAP
    CHUNKER --> TOK_INDEX
    TOK_INDEX --> TOK_IMPL
    TOK_IMPL --> TIKTOKEN
    TIKTOKEN --> BPE
    TIKTOKEN --> BINARY_MAP
    TIKTOKEN --> LRU
```

Sources: [copilot-language-server/dist/tfidfWorker.js.map:1-4](), [copilot-language-server/dist/tfidfWorker.js:1-3]()

#### TikTokenizer and BPE Encoding

The `@microsoft/tiktokenizer` package is compiled into `tfidfWorker.js`. It provides Byte Pair Encoding (BPE) tokenization for counting tokens when chunking files.

The `createByEncoderName` function [copilot-language-server/dist/tfidfWorker.js:1-3]() supports the following encoder vocabularies:

| Encoder | Token vocab size | Used by models |
|---|---|---|
| `o200k_base` | 200,000 | `gpt-4o` |
| `cl100k_base` | 100,000 | `gpt-4`, `gpt-3.5-turbo`, `text-embedding-ada-002` |
| `p50k_base` | 50,000 | `code-davinci-002`, `text-davinci-002/003` |
| `r50k_base` | 50,000 | `davinci`, `curie`, `babbage`, `ada` |
| `gpt2` | — | `gpt2` |

> **Note:** BPE vocabulary files (e.g. `cl100k_base.tiktoken`) are **not bundled**. They are downloaded on first use from `https://openaipublic.blob.core.windows.net/encodings/` and cached in a local `model/` directory relative to the language server package root. This is the only network dependency that does not go through the GitHub Copilot API.

Sources: [copilot-language-server/dist/tfidfWorker.js:1-3]()

---

## Tree-sitter WASM Parsers

The language server ships a set of compiled WebAssembly modules, each implementing a tree-sitter grammar for one programming language. These are loaded at runtime by `main.js` to parse source code into syntax trees, enabling language-aware context extraction.

Each WASM module exports a single symbol named `tree_sitter_{language}` which is the entry point for the grammar.

| File | Export symbol | Language |
|---|---|---|
| `tree-sitter-javascript.wasm` | `tree_sitter_javascript` | JavaScript |
| `tree-sitter-tsx.wasm` | `tree_sitter_tsx` | TypeScript / TSX |
| `tree-sitter-python.wasm` | `tree_sitter_python` | Python |
| `tree-sitter-go.wasm` | `tree_sitter_go` | Go |
| `tree-sitter-java.wasm` | `tree_sitter_java` | Java |
| `tree-sitter-cpp.wasm` | `tree_sitter_cpp` | C / C++ |
| `tree-sitter-ruby.wasm` | `tree_sitter_ruby` | Ruby |
| `tree-sitter-php.wasm` | `tree_sitter_php` | PHP |

Each `.wasm` file begins with the standard WebAssembly magic bytes and uses the `dylink.0` dynamic linking section. The modules import memory utilities (`memcpy`, `memset`, `calloc`, `free`, etc.) and character classification functions (`iswspace`, `iswalpha`, etc.) from the `env` namespace, which are provided by the WASM runtime host.

**WASM module interface diagram:**

```mermaid
graph LR
    MAIN["main.js\n(WASM host)"]
    
    subgraph env_imports["env imports (host-provided)"]
        MEM["calloc / malloc / free\nmemcpy / memset / memmove"]
        STR["iswspace / iswalpha\niswupper / iswlower"]
        STACK["__stack_pointer\n__memory_base\n__table_base"]
    end
    
    subgraph wasm_exports["WASM exports"]
        CTOR["__wasm_call_ctors\n__wasm_apply_data_relocs"]
        GRAM_JS["tree_sitter_javascript"]
        GRAM_PY["tree_sitter_python"]
        GRAM_GO["tree_sitter_go"]
        GRAM_JAVA["tree_sitter_java"]
        GRAM_CPP["tree_sitter_cpp"]
        GRAM_RUBY["tree_sitter_ruby"]
        GRAM_PHP["tree_sitter_php"]
        GRAM_TSX["tree_sitter_tsx"]
    end
    
    MAIN -->|"instantiates with"| env_imports
    MAIN -->|"calls"| CTOR
    MAIN -->|"uses grammar"| GRAM_JS
    MAIN -->|"uses grammar"| GRAM_PY
    MAIN -->|"uses grammar"| GRAM_GO
    MAIN -->|"uses grammar"| GRAM_JAVA
    MAIN -->|"uses grammar"| GRAM_CPP
    MAIN -->|"uses grammar"| GRAM_RUBY
    MAIN -->|"uses grammar"| GRAM_PHP
    MAIN -->|"uses grammar"| GRAM_TSX
```

Sources: [copilot-language-server/dist/tree-sitter-javascript.wasm:1-4](), [copilot-language-server/dist/tree-sitter-go.wasm:1-3](), [copilot-language-server/dist/tree-sitter-python.wasm:1-3](), [copilot-language-server/dist/tree-sitter-java.wasm:1-3](), [copilot-language-server/dist/tree-sitter-cpp.wasm:1-3](), [copilot-language-server/dist/tree-sitter-ruby.wasm:1-3](), [copilot-language-server/dist/tree-sitter-tsx.wasm:1-3](), [copilot-language-server/dist/tree-sitter-php.wasm:1-3]()

---

## Platform-Specific Native Binaries

### Node.js Version Fallback Binary

When the host Node.js version is below the minimum requirement (major version 22, checked in `language-server.js`), the entry point falls back to a pre-compiled native binary. The binary is resolved using the pattern:

```
copilot-language-server-{process.platform}-{process.arch}/copilot-language-server[.exe]
```

Two lookup paths are tried in order [copilot-language-server/dist/language-server.js:16-26]():

1. `{package_root}/node_modules/@github/copilot-language-server-{platform}-{arch}/copilot-language-server`
2. `{package_root}/../copilot-language-server-{platform}-{arch}/copilot-language-server`

If neither binary is found and the `--node-ipc` flag is present (Neovim uses node-ipc), the server exits with error code `minMajor` (currently `22`) to signal the required Node.js version.

**Platform/arch matrix for native binary packages:**

| Platform | Architecture | Binary package name |
|---|---|---|
| `linux` | `x64` | `copilot-language-server-linux-x64` |
| `linux` | `arm64` | `copilot-language-server-linux-arm64` |
| `darwin` | `x64` | `copilot-language-server-darwin-x64` |
| `darwin` | `arm64` | `copilot-language-server-darwin-arm64` |
| `win32` | `x64` | `copilot-language-server-win32-x64` |
| `win32` | `arm64` | `copilot-language-server-win32-arm64` |

Sources: [copilot-language-server/dist/language-server.js:1-35]()

### crypt32.node (Windows)

On Windows, `main.js` loads `crypt32.node`, a native Node.js add-on that binds to the Windows `crypt32.dll` system library. This is used for certificate store access and cryptographic operations (e.g., system proxy certificate validation). It is only required and loaded on `process.platform === 'win32'`.

For configuration options related to SSL and proxy settings, see [5.1](#5.1). For platform-specific notes including Windows behavior, see [5.4](#5.4).

Sources: [copilot-language-server/dist/language-server.js:1-35]()

---

## Bundled npm Packages

The worker bundles compile several npm packages directly into their output. These are not dynamically `require`-d at runtime — they are included in the bundled JavaScript.

| Package | Used in | Key exports |
|---|---|---|
| `@microsoft/tiktokenizer` | `tfidfWorker.js` | `TikTokenizer`, `bytePairEncode`, `BinaryMap`, `createByEncoderName`, `createTokenizer` |
| `@vscode/chat-lib` | `tfidfWorker.js` | Array/Map utilities, cancellation, events, URI handling, editor position/range types |

The `@vscode/chat-lib` utility layer supplies the VS Code-derived helper modules (arrays, maps, lifecycle, events) that are shared across the workspace chunk search subsystem. These are the same modules found in VS Code's `base/common/` layer and are imported under `@vscode/chat-lib/src/_internal/util/vs/base/common/`.

Sources: [copilot-language-server/dist/tfidfWorker.js.map:1-4]()

---

# Page: Configuration and Customization

# Configuration and Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoload/copilot.vim](autoload/copilot.vim)
- [doc/copilot.txt](doc/copilot.txt)

</details>



This section covers all configuration variables, key mapping customization, troubleshooting tools, and platform-specific requirements for copilot.vim. The material is organized as follows:

- **[Configuration Options (5.1)](#5.1)** — Full reference for every `g:` and `b:` variable
- **[Advanced Customization (5.2)](#5.2)** — Rebinding keys, per-filetype and per-buffer control, `copilot#Accept()` fallbacks
- **[Troubleshooting (5.3)](#5.3)** — `:Copilot status`, the log buffer, `g:copilot_debug`
- **[Platform-Specific Notes (5.4)](#5.4)** — Windows, proxy, SSL, Node.js version requirements

For the architecture of how these variables are consumed at runtime, see [Core Components (2.1)](#2.1) and [Client Management (3.2)](#3.2).

---

## Configuration Variables at a Glance

### Global Variables (`g:`)

| Variable | Type | Default | Where Consumed |
|---|---|---|---|
| `g:copilot_enabled` | Number | `1` | `copilot#Enabled()` |
| `g:copilot_filetypes` | Dict | `{}` | `s:BufferDisabled()` |
| `g:copilot_node_command` | String | auto-detected | `copilot#client#New()` |
| `g:copilot_idle_delay` | Number | `45` (ms) | `copilot#Schedule()` |
| `g:copilot_tab_fallback` | String | `"\<C-N>"` or `"\t"` | `copilot#Accept()` |
| `g:copilot_no_tab_map` | Bool | unset | `plugin/copilot.vim` |
| `g:copilot_hide_during_completion` | Number | `1` | `s:HideDuringCompletion()` |
| `g:copilot_proxy` | String | unset | `copilot#client#New()` |
| `g:copilot_proxy_strict_ssl` | Bool | `v:true` | `copilot#client#New()` |
| `g:copilot_workspace_folders` | List | `[]` | `copilot#client#New()` |
| `g:copilot_version` | String/Bool | bundled pin | `copilot#client#New()` |
| `g:copilot_enterprise_uri` | String | unset | `copilot#client#New()` |
| `g:copilot_settings` | Dict | `{}` | `client.DidChangeConfiguration()` |
| `g:copilot_browser` | List | platform default | `copilot#Browser()` |
| `g:copilot_debug` | Bool | unset | `autoload/copilot/logger.vim` |
| `g:copilot_log_history` | Number | varies | `autoload/copilot/logger.vim` |

### Buffer-Local Variables (`b:`)

| Variable | Type | Purpose |
|---|---|---|
| `b:copilot_enabled` | Bool | Override filetype rules for this buffer (force-enable or force-disable) |
| `b:copilot_disabled` | Bool | Disable Copilot for this buffer |
| `b:workspace_folder` | String | Workspace root for this buffer; auto-registered with the client |

Sources: [autoload/copilot.vim:121-150](), [autoload/copilot.vim:189-191](), [autoload/copilot.vim:412-421](), [autoload/copilot.vim:483-529](), [autoload/copilot.vim:539-560](), [doc/copilot.txt:51-139]()

---

## Variable-to-Code Entity Map

The diagram below maps each configuration variable to the specific function or subsystem that reads it.

**Diagram: Configuration Variable Bindings**

```mermaid
graph LR
    subgraph gvars ["Global Variables (g:)"]
        GCE["g:copilot_enabled"]
        GCF["g:copilot_filetypes"]
        GCID["g:copilot_idle_delay"]
        GCTF["g:copilot_tab_fallback"]
        GNTM["g:copilot_no_tab_map"]
        GCS["g:copilot_settings"]
        GCNC["g:copilot_node_command"]
        GCV["g:copilot_version"]
        GCP["g:copilot_proxy"]
        GCPS["g:copilot_proxy_strict_ssl"]
        GCWF["g:copilot_workspace_folders"]
        GCEU["g:copilot_enterprise_uri"]
        GCHDC["g:copilot_hide_during_completion"]
        GCB["g:copilot_browser"]
    end

    subgraph bvars ["Buffer Variables (b:)"]
        BCE["b:copilot_enabled"]
        BCD["b:copilot_disabled"]
        BWF["b:workspace_folder"]
    end

    subgraph corevm ["autoload/copilot.vim"]
        FE["copilot#Enabled()"]
        FBD["s:BufferDisabled()"]
        FSC["copilot#Schedule()"]
        FHDC["s:HideDuringCompletion()"]
        FA["copilot#Accept()"]
        FBR["copilot#Browser()"]
    end

    subgraph clientvm ["autoload/copilot/client.vim"]
        FCN["copilot#client#New()"]
        FDCC["DidChangeConfiguration()"]
    end

    subgraph pluginvm ["plugin/copilot.vim"]
        PTAB["Tab imap"]
    end

    GCE --> FE
    GCF --> FBD
    BCE --> FBD
    BCD --> FBD
    GCID --> FSC
    GCHDC --> FHDC
    GCTF --> FA
    GCB --> FBR
    GNTM --> PTAB
    GCS --> FDCC
    GCNC --> FCN
    GCV --> FCN
    GCP --> FCN
    GCPS --> FCN
    GCWF --> FCN
    GCEU --> FCN
    BWF --> FCN
```

Sources: [autoload/copilot.vim:121-150](), [autoload/copilot.vim:412-421](), [autoload/copilot.vim:483-529](), [doc/copilot.txt:51-139]()

---

## Enable/Disable Decision Logic

Whether Copilot shows suggestions for a given buffer is determined by two cooperating functions: `copilot#Enabled()` [autoload/copilot.vim:147-150]() checks the global flag and delegates to `s:BufferDisabled()` [autoload/copilot.vim:121-145](), which walks through a priority chain.

**Diagram: s:BufferDisabled() Priority Chain**

```mermaid
flowchart TD
    Start["copilot#Enabled() called"] --> G{"g:copilot_enabled == 0?"}
    G -->|"yes"| DisGlobal["Disabled globally\n(copilot#Enabled returns 0)"]
    G -->|"no"| BD["s:BufferDisabled()"]
    BD --> BufType{"&buftype in\nhelp/prompt/quickfix/terminal?"}
    BufType -->|"yes"| R5["return 5"]
    BufType -->|"no"| BCopDis{"b:copilot_disabled set\nand non-empty?"}
    BCopDis -->|"yes"| R3["return 3"]
    BCopDis -->|"no"| BCopEn{"b:copilot_enabled set?"}
    BCopEn -->|"empty (v:false)"| R4["return 4"]
    BCopEn -->|"non-empty (v:true)"| R0A["return 0 (enabled)"]
    BCopEn -->|"not set"| GFT{"g:copilot_filetypes\nhas matching entry?"}
    GFT -->|"entry = v:false"| R1["return 1"]
    GFT -->|"entry = v:true"| R0B["return 0 (enabled)"]
    GFT -->|"check wildcard key"| Wild{"g:copilot_filetypes['*']\nset to v:false?"}
    Wild -->|"yes"| R1W["return 1"]
    Wild -->|"no"| Def{"filetype in\ns:filetype_defaults\nwith value 0?"}
    Def -->|"yes"| R2["return 2 (internal default)"]
    Def -->|"no"| R0C["return 0 (enabled)"]
```

The integer return codes feed directly into the `:Copilot status` message, making them useful for diagnosing exactly which rule is suppressing suggestions. See [5.3 Troubleshooting](#5.3) for how to read status output.

### Built-in Disabled Filetypes

`s:filetype_defaults` [autoload/copilot.vim:113-119]() holds the filetypes that are off by default:

| Filetype | Default State |
|---|---|
| `gitcommit` | disabled |
| `gitrebase` | disabled |
| `hgcommit` | disabled |
| `svn` | disabled |
| `cvs` | disabled |
| `.` (no filetype set) | disabled |

These can be individually re-enabled via `g:copilot_filetypes`:

```vim
let g:copilot_filetypes = { 'gitcommit': v:true }
```

Sources: [autoload/copilot.vim:113-119](), [autoload/copilot.vim:121-150](), [doc/copilot.txt:69-86]()

---

## Default Key Mappings

| Default Key | `<Plug>` Target | VimL Function | Action |
|---|---|---|---|
| `<Tab>` | — | `copilot#Accept()` | Accept full suggestion; falls back to `g:copilot_tab_fallback` |
| `<C-]>` | `(copilot-dismiss)` | `copilot#Dismiss()` | Dismiss current suggestion |
| `<M-]>` | `(copilot-next)` | `copilot#Next()` | Cycle to next suggestion |
| `<M-[>` | `(copilot-previous)` | `copilot#Previous()` | Cycle to previous suggestion |
| `<M-\>` | `(copilot-suggest)` | `copilot#Suggest()` | Request suggestion explicitly |
| `<M-Right>` | `(copilot-accept-word)` | `copilot#AcceptWord()` | Accept next word |
| `<M-C-Right>` | `(copilot-accept-line)` | `copilot#AcceptLine()` | Accept next line |

To replace `<Tab>` with a custom key, set `g:copilot_no_tab_map = v:true` and define your own `<expr>` mapping that calls `copilot#Accept()`. The first argument to `copilot#Accept()` is the fallback key sent when no suggestion is displayed [autoload/copilot.vim:515-528]().

See [5.2 Advanced Customization](#5.2) for complete examples and guidance on `<Plug>` targets.

Sources: [doc/copilot.txt:140-204](), [autoload/copilot.vim:483-537]()

---

## Subsection Guide

| Section | What It Covers |
|---|---|
| [5.1 Configuration Options](#5.1) | Every `g:` and `b:` variable with full semantics, types, and examples |
| [5.2 Advanced Customization](#5.2) | Custom keybindings, `g:copilot_no_tab_map`, partial-accept patterns, per-buffer control |
| [5.3 Troubleshooting](#5.3) | `:Copilot status` output, `copilot:///log` buffer, `g:copilot_debug`, common startup errors |
| [5.4 Platform-Specific Notes](#5.4) | Windows `crypt32.node`, ARM64 variants, proxy/SSL configuration, Node.js minimums |

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoload/copilot.vim](autoload/copilot.vim)
- [autoload/copilot/client.vim](autoload/copilot/client.vim)
- [doc/copilot.txt](doc/copilot.txt)

</details>



This page is a complete reference for every `g:` global and `b:` buffer-local variable that the GitHub Copilot plugin reads. Options cover enabling/disabling, filetype filtering, key mapping, idle timing, proxy/SSL, workspace context, and language server version selection.

For advanced customization (custom keybindings, per-buffer overrides), see page 5.2. For diagnosing configuration problems, see page 5.3.

## Configuration Hierarchy

The function `s:BufferDisabled()` in `autoload/copilot.vim` evaluates a fixed priority chain to determine whether Copilot is active for a given buffer. `copilot#Enabled()` combines this with `g:copilot_enabled`.

**`s:BufferDisabled()` / `copilot#Enabled()` evaluation order**

```mermaid
flowchart TD
    GE["g:copilot_enabled == 1?"] -->|"No"| DIS["Disabled (globally)"]
    GE -->|"Yes"| BT["&buftype in help/prompt/quickfix/terminal?"]
    BT -->|"Yes (code=5)"| DIS
    BT -->|"No"| BCD["b:copilot_disabled exists and non-empty?"]
    BCD -->|"Yes (code=3)"| DIS
    BCD -->|"No"| BCE["b:copilot_enabled exists?"]
    BCE -->|"empty (code=4)"| DIS
    BCE -->|"non-empty"| ENA["Enabled"]
    BCE -->|"not set"| FT["g:copilot_filetypes dict lookup"]
    FT -->|"exact &l:filetype key"| FTV["truthy?"]
    FTV -->|"Yes"| ENA
    FTV -->|"No (code=1)"| DIS
    FT -->|"short filetype key"| FTV
    FT -->|"'*' key"| FTV
    FT -->|"no match"| SD["s:filetype_defaults lookup"]
    SD -->|"key == 0 (code=2)"| DIS
    SD -->|"not in defaults"| ENA
```

Sources: [autoload/copilot.vim:113-150]()

## Enabling and Disabling

These options control whether Copilot is active globally or for specific file types and buffers.

### `g:copilot_enabled`

Globally enables or disables Copilot inline suggestions. Read by `copilot#Enabled()`. The `:Copilot enable` and `:Copilot disable` commands set this to `1` or `0`.

| Value | Effect |
|-------|--------|
| `1` (default) | Enabled globally |
| `0` | Disabled globally |

Sources: [autoload/copilot.vim:147-150](), [autoload/copilot.vim:762-768]()

### `g:copilot_filetypes`

A `v:t_dict` mapping filetype strings to boolean-like values. Read inside `s:BufferDisabled()`. The special key `'*'` acts as a wildcard default.

```vim
" Opt out of a specific filetype
let g:copilot_filetypes = {'xml': v:false}

" Disable all, then re-enable one
let g:copilot_filetypes = {'*': v:false, 'python': v:true}
```

Filetypes disabled by `s:filetype_defaults` regardless of this setting: `gitcommit`, `gitrebase`, `hgcommit`, `svn`, `cvs`, and `.` (empty filetype).

Sources: [autoload/copilot.vim:113-144]()

### `b:copilot_enabled`

Buffer-local override. Setting to a non-empty value forces Copilot on for that buffer, overriding `g:copilot_filetypes`. Setting to an empty value (e.g., `v:false`) forces it off (return code 4).

### `b:copilot_disabled`

Buffer-local disable flag. If set and non-empty, disables Copilot for that buffer (return code 3). Takes precedence over `b:copilot_enabled`.

Sources: [autoload/copilot.vim:125-130]()

## Key Mapping Options

**Key mapping control flow in `plugin/copilot.vim`**

```mermaid
flowchart TD
    NOTABS["g:copilot_no_tab_map set?"] -->|"No"| TABMAP["imap Tab -> copilot#Accept()"]
    NOTABS -->|"Yes"| SKIP["Tab not mapped"]
    NOMAPS["g:copilot_no_maps set?"] -->|"Yes"| NOALL["No default insert maps"]
    NOMAPS -->|"No"| DEFMAPS["Default insert maps installed"]
    DEFMAPS --> MAP1["M-] -> copilot#Next()"]
    DEFMAPS --> MAP2["M-[ -> copilot#Previous()"]
    DEFMAPS --> MAP3["M-\\ -> copilot#Suggest()"]
    DEFMAPS --> MAP4["M-Right -> copilot#AcceptWord()"]
    DEFMAPS --> MAP5["M-C-Right -> copilot#AcceptLine()"]
    DEFMAPS --> MAP6["C-] -> copilot#Dismiss()"]
    TABMAP --> FB["No suggestion? Use g:copilot_tab_fallback"]
    FB -->|"unset"| FBDEF["pumvisible() ? CTRL-N : Tab"]
```

Sources: [plugin/copilot.vim](), [autoload/copilot.vim:514-528]()

### `g:copilot_no_tab_map`

When set to a truthy value, the plugin does not map `<Tab>` to `copilot#Accept()`. Use this when assigning a different key to accept suggestions.

```vim
imap <silent><script><expr> <C-J> copilot#Accept("\<CR>")
let g:copilot_no_tab_map = v:true
```

Sources: [plugin/copilot.vim](), [doc/copilot.txt:151-164]()

### `g:copilot_no_maps`

When set to a truthy value, suppresses installation of **all** default insert-mode mappings, including `<Tab>`, `<M-]>`, `<M-[>`, `<M-\>`, `<M-Right>`, `<M-C-Right>`, and `<C-]>`.

### `g:copilot_tab_fallback`

The key sequence returned by `copilot#Accept()` when no suggestion is displayed. Defaults to `pumvisible() ? "\<C-N>" : "\t"`. Can be a string or a funcref.

Sources: [autoload/copilot.vim:514-528]()

## Language Server and Startup Options

These options control how the language server process is located and launched. They are consumed primarily in `s:Command()` and `copilot#client#New()` in `autoload/copilot/client.vim`.

**Language server command resolution in `s:Command()`**

```mermaid
flowchart TD
    CC["g:copilot_command set?"] -->|"Yes"| CUSTOM["Use g:copilot_command as argv"]
    CC -->|"No"| VER["g:copilot_version / g:copilot_npx set?"]
    VER -->|"non-false"| NPXPATH["Build npx command via g:copilot_npx_command"]
    NPXPATH --> NPXEXE["npx executable found?"]
    NPXEXE -->|"Yes"| NPXRUN["Run via npx with version constraint"]
    NPXEXE -->|"No"| BUNDLED["Fall back to bundled language-server.js"]
    VER -->|"false / not set"| BUNDLED
    BUNDLED --> NODE["Resolve g:copilot_node_command (default: 'node')"]
    NODE -->|"not executable"| ERR["startup_error: Node.js not found"]
    NODE -->|"executable"| RUN["Spawn: node + script + --stdio"]
    CUSTOM --> RUN
    NPXRUN --> RUN
```

Sources: [autoload/copilot/client.vim:506-568]()

### `g:copilot_node_command`

Path or command name for the Node.js binary. Defaults to `'node'`. Accepts a string or a list (for passing additional flags).

```vim
let g:copilot_node_command = "~/.nodenv/versions/20.0.0/bin/node"
```

If the resolved binary is not executable, `s:Command()` returns a startup error and the client enters a `startup_error` state.

Sources: [autoload/copilot/client.vim:559-567]()

### `g:copilot_version`

A version constraint string passed to `npx` when fetching the language server. Also accepted as `g:copilot_npx` (legacy alias). The `:Copilot upgrade` command temporarily sets this to `'latest'`.

| Value | Effect |
|-------|--------|
| `'^1.400.0'` (default-like) | Fetches compatible minor update via npx |
| `'latest'` | Always fetches newest release |
| `v:false` | Disables npx; uses the bundled `language-server.js` |

```vim
let g:copilot_version = 'latest'
let g:copilot_version = v:false   " use embedded server only
```

Sources: [autoload/copilot/client.vim:521-548](), [autoload/copilot.vim:738-747](), [doc/copilot.txt:53-68]()

### `g:copilot_command`

Overrides the entire language server command. Accepts a string (shell command) or a list of arguments. When set, skips the Node.js + script path resolution entirely.

Sources: [autoload/copilot/client.vim:506-512]()

### `g:copilot_npx_command`

Command used as the `npx` executable. Defaults to `['npx']`. Set to a list if the `npx` binary is not on `PATH` or you need a custom wrapper.

Sources: [autoload/copilot/client.vim:546-549]()

### `g:copilot_integration_id`

A string that, when set, is sent as `copilotIntegrationId` in the LSP `initialize` request's `initializationOptions`. Used to identify third-party integrations to the GitHub Copilot backend.

Sources: [autoload/copilot/client.vim:718-720]()

### `g:copilot_no_startup_warnings`

When set to a truthy value, suppresses the `echomsg` warning emitted by `s:Warn()` on non-fatal startup errors (e.g., process exit with a non-zero code).

Sources: [autoload/copilot/client.vim:20-27]()

## Network and Proxy Options

These options are assembled by `copilot#client#Settings()` and sent to the language server via `workspace/didChangeConfiguration`.

**`copilot#client#Settings()` output structure**

```mermaid
flowchart LR
    FN["copilot#client#Settings()"] --> HTTP["settings.http"]
    FN --> ENT["settings['github-enterprise']"]
    FN --> GH["settings.github.copilot"]
    FN --> LSP["settings (merged)"]
    HTTP --> PR["proxy <- g:copilot_proxy"]
    HTTP --> SSL["proxyStrictSSL <- g:copilot_proxy_strict_ssl"]
    ENT --> URI["uri <- g:copilot_enterprise_uri"]
    GH --> SET["g:copilot_settings (dict)"]
    LSP --> LSPS["g:copilot_lsp_settings (dict, merged last)"]
```

Sources: [autoload/copilot/client.vim:589-606]()

### `g:copilot_proxy`

Proxy server URL. If the value lacks a scheme (e.g., `'localhost:3128'`), `'http://'` is prepended automatically. When unset, the language server inherits proxy settings from environment variables such as `$HTTPS_PROXY`.

```vim
let g:copilot_proxy = 'http://localhost:3128'
```

Sources: [autoload/copilot/client.vim:591-597](), [doc/copilot.txt:107-114]()

### `g:copilot_proxy_strict_ssl`

Controls SSL certificate verification for proxy connections. Set to `v:false` to disable verification when a corporate proxy uses a self-signed certificate. Alternatively, set `$NODE_TLS_REJECT_UNAUTHORIZED=0` in the environment.

```vim
let g:copilot_proxy_strict_ssl = v:false
```

Sources: [autoload/copilot/client.vim:593](), [doc/copilot.txt:115-127]()

### `g:copilot_enterprise_uri`

URI of a GitHub Enterprise Server instance. Also accepted as `g:copilot_auth_provider_url` (legacy alias). Sent as `settings['github-enterprise'].uri`.

```vim
let g:copilot_enterprise_uri = 'https://github.mycompany.com'
```

Sources: [autoload/copilot/client.vim:594](), [doc/copilot.txt:100-106]()

## Workspace Options

### `g:copilot_workspace_folders`

A list of workspace root paths (strings) or folder dicts (`{uri, name}`). Passed as `workspaceFolders` in the LSP `initialize` request. Glob patterns are expanded. Paths matching `**`, `/`, or empty strings are skipped.

```vim
let g:copilot_workspace_folders = ["~/Projects/myproject"]
```

Sources: [autoload/copilot/client.vim:723-737](), [doc/copilot.txt:128-139]()

### `b:workspace_folder`

Buffer-local string. When a buffer is attached via `s:RegisterWorkspaceFolderForBuffer()`, its `b:workspace_folder` value is sent to the language server as a new workspace folder via `workspace/didChangeWorkspaceFolders` if not already registered.

Sources: [autoload/copilot/client.vim:207-218]()

## Settings Overrides

### `g:copilot_settings`

A `v:t_dict` placed at `settings.github.copilot` in the configuration payload. Used by `:Copilot model` to set `selectedCompletionModel`. Any key accepted by the language server's `github.copilot` settings block can be set here.

```vim
let g:copilot_settings = {'selectedCompletionModel': 'gpt-4o'}
```

After modifying this at runtime, call `client.DidChangeConfiguration()` to push the change.

Sources: [autoload/copilot/client.vim:599-601](), [autoload/copilot.vim:801-808]()

### `g:copilot_lsp_settings`

A `v:t_dict` merged into the top level of the settings object sent via `workspace/didChangeConfiguration`. Allows overriding any language server setting key, including those not otherwise exposed by the plugin.

```vim
let g:copilot_lsp_settings = {'someLanguageServerKey': 'value'}
```

Sources: [autoload/copilot/client.vim:602-604]()

## Behavior and Display Options

**Suggestion scheduling flow through `copilot#Schedule()`**

```mermaid
sequenceDiagram
    participant AC as "autocmd (CursorMovedI)"
    participant SCH as "copilot#Schedule()"
    participant TMR as "timer (g:_copilot_timer)"
    participant SUG as "copilot#Suggest()"
    participant UPD as "s:UpdatePreview()"

    AC->>SCH: fires
    SCH->>SCH: "check copilot#Enabled()"
    SCH->>TMR: "timer_start(g:copilot_idle_delay, s:Trigger)"
    TMR-->>SUG: "fires after delay ms"
    SUG->>UPD: "render ghost text"
    note over UPD: "s:HideDuringCompletion() checks g:copilot_hide_during_completion"
```

Sources: [autoload/copilot.vim:403-420](), [autoload/copilot.vim:189-191](), [autoload/copilot.vim:306-371]()

### `g:copilot_idle_delay`

Milliseconds `copilot#Schedule()` waits after a cursor-move or insert event before calling `copilot#Suggest()`. Lower values feel more responsive but increase request frequency. Default: `45`.

```vim
let g:copilot_idle_delay = 75
```

Sources: [autoload/copilot.vim:418-420]()

### `g:copilot_hide_during_completion`

When truthy (default: `1`), `s:HideDuringCompletion()` returns true and ghost text is hidden while `pumvisible()` is true. Set to `0` to show Copilot suggestions alongside the completion menu.

Sources: [autoload/copilot.vim:189-191](), [autoload/copilot.vim:457-463]()

### `g:copilot_browser`

A list specifying the browser command used during device-flow authentication (`:Copilot setup`). Read by `copilot#Browser()`. Falls back to `g:open_command`, then platform defaults (`rundll32`, `open`, `wslview`, `xdg-open`).

```vim
let g:copilot_browser = ['/usr/bin/firefox', '--new-tab']
```

Sources: [autoload/copilot.vim:539-559]()

## Syntax Highlighting

The plugin defines two highlight groups used by `s:UpdatePreview()`:

| Highlight Group | Purpose |
|-----------------|---------|
| `CopilotSuggestion` | Ghost text for the inline suggestion body |
| `CopilotAnnotation` | Cycle counter annotation, e.g. `(2/5)` |

Both are registered as `prop_type` on Vim (textprop) and as extmark highlight groups on Neovim.

```vim
autocmd ColorScheme * highlight CopilotSuggestion guifg=#555555 ctermfg=8
```

Sources: [autoload/copilot.vim:8-16](), [autoload/copilot.vim:325-366]()

## Configuration Validation

Run `:Copilot status` to invoke `s:EnabledStatusMessage()`, which reports the reason Copilot is disabled (if any) by checking the return code of `s:BufferDisabled()`.

| Reason string | Condition |
|---------------|-----------|
| `Disabled globally by :Copilot disable` | `g:copilot_enabled == 0` |
| `Disabled for current buffer by buftype=…` | `&buftype` matches special list (code 5) |
| `Disabled for current buffer by b:copilot_enabled` | `b:copilot_enabled` empty (code 4) |
| `Disabled for current buffer by b:copilot_disabled` | `b:copilot_disabled` non-empty (code 3) |
| `Disabled for filetype=… by internal default` | filetype in `s:filetype_defaults` (code 2) |
| `Disabled for filetype=… by g:copilot_filetypes` | `g:copilot_filetypes` lookup (code 1) |

Sources: [autoload/copilot.vim:564-589](), [autoload/copilot.vim:121-145]()

## Configuration Table Summary

Here's a summary of all configuration options available in GitHub Copilot for Vim:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `g:copilot_enabled` | Boolean | `1` | Globally enable or disable Copilot |
| `g:copilot_filetypes` | Dictionary | Most enabled | Map filetypes to enabled status |
| `b:copilot_enabled` | Boolean | - | Buffer-specific override to enable |
| `b:copilot_disabled` | Boolean | - | Buffer-specific setting to disable |
| `g:copilot_no_tab_map` | Boolean | - | Disable Tab mapping for accepting suggestions |
| `g:copilot_no_maps` | Boolean | - | Disable all default key mappings |
| `g:copilot_tab_fallback` | String/Expr | `pumvisible() ? "\<C-N>" : "\t"` | Fallback when no suggestion is available |
| `g:copilot_node_command` | String | - | Custom Node.js executable path |
| `g:copilot_proxy` | String | - | Proxy server configuration |
| `g:copilot_proxy_strict_ssl` | Boolean | `v:true` | Enable/disable SSL verification for proxies |
| `g:copilot_workspace_folders` | List | - | Workspace folders for improving suggestions |
| `g:copilot_hide_during_completion` | Boolean | `1` | Hide suggestions during completion menu |
| `g:copilot_idle_delay` | Number | `45` | Delay in ms before triggering suggestions |

Sources: [autoload/copilot.vim](), [plugin/copilot.vim](), [doc/copilot.txt]()

---

# Page: Advanced Customization

# Advanced Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoload/copilot.vim](autoload/copilot.vim)
- [doc/copilot.txt](doc/copilot.txt)
- [plugin/copilot.vim](plugin/copilot.vim)

</details>



This page covers advanced customization options for the GitHub Copilot Vim plugin. It focuses on configuration variables, behavior modifications, visual customization, and integration with other tools. For basic configuration options, see [Configuration Options](#5.1), and for troubleshooting configuration issues, see [Troubleshooting](#5.3).

## Configuration Variables Hierarchy

The Copilot Vim plugin provides multiple levels of configuration to control its behavior. Understanding this hierarchy is essential for proper customization.

```mermaid
flowchart TD
    subgraph "Configuration Hierarchy"
        A["Global Variables"]
        B["Buffer-specific Variables"]
        C["Filetype Defaults"]
        D["LSP Settings"]
        E["Visual Settings"]
        
        A -->|"Overrides"| C
        B -->|"Overrides"| A
        A -->|"Configures"| D
        A -->|"Configures"| E
    end
    
    subgraph "Global Variables"
        G1["g:copilot_enabled"]
        G2["g:copilot_filetypes"]
        G3["g:copilot_node_command"]
        G4["g:copilot_idle_delay"]
        G5["g:copilot_tab_fallback"]
    end
    
    subgraph "Buffer Variables"
        B1["b:copilot_enabled"]
        B2["b:copilot_disabled"]
        B3["b:workspace_folder"]
    end
```

Sources: [autoload/copilot.vim:120-144]()

## Global Configuration Variables

The following global variables can be set in your `vimrc` or `init.vim` file to customize Copilot's behavior:

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `g:copilot_enabled` | boolean | `1` | Master switch to enable/disable Copilot globally |
| `g:copilot_filetypes` | dict | `{}` | Control which filetypes Copilot is enabled for |
| `g:copilot_idle_delay` | number | `45` | Milliseconds to wait before triggering suggestions |
| `g:copilot_tab_fallback` | string/function | `pumvisible() ? "\<C-N>" : "\t"` | What to do when Tab is pressed but no suggestion is available |
| `g:copilot_hide_during_completion` | boolean | `1` | Whether to hide suggestions during completion menu display |
| `g:copilot_node_command` | string/list | `'node'` | Path to Node.js executable |
| `g:copilot_proxy` | string | | HTTP proxy to use for connections |
| `g:copilot_proxy_strict_ssl` | boolean | | Whether to enforce strict SSL for proxy connections |
| `g:copilot_browser` | list | | Command to use when opening a browser |
| `g:copilot_settings` | dict | `{}` | Advanced GitHub Copilot service settings |
| `g:copilot_lsp_settings` | dict | `{}` | LSP settings for the language server |

Sources: [autoload/copilot.vim:113-119](), [autoload/copilot.vim:145-148](), [autoload/copilot.vim:190](), [autoload/copilot.vim:415-420](), [autoload/copilot/client.vim:543-559]()

## Buffer-Specific Configuration

Copilot can be enabled or disabled on a per-buffer basis using buffer-local variables:

```mermaid
flowchart LR
    A["Buffer Opened"]
    B["Check b:copilot_disabled"]
    C["Check b:copilot_enabled"]
    D["Check g:copilot_filetypes"]
    E["Check filetype defaults"]
    F["Copilot Enabled"]
    G["Copilot Disabled"]
    
    A --> B
    B -->|"exists and non-empty"| G
    B -->|"not set or empty"| C
    C -->|"exists and non-empty"| F
    C -->|"not set or empty"| D
    D -->|"has entry for filetype"| D1["Value true?"]
    D -->|"no entry for filetype"| E
    D1 -->|"Yes"| F
    D1 -->|"No"| G
    E -->|"filetype enabled by default"| F
    E -->|"filetype disabled by default"| G
```

To enable or disable Copilot for a specific buffer, you can set:
```vim
" In a buffer-specific autocommand or ftplugin file
let b:copilot_enabled = 1  " Force enable
" or
let b:copilot_disabled = 1 " Force disable
```

You can also set workspace folders for specific buffers:
```vim
let b:workspace_folder = '/path/to/folder'
```

Sources: [autoload/copilot.vim:121-144](), [autoload/copilot/client.vim:204-214]()

## Filetype-Specific Customization

Copilot is disabled by default for certain filetypes. You can override this behavior using the `g:copilot_filetypes` dictionary:

```vim
" Enable for all filetypes
let g:copilot_filetypes = {'*': v:true}

" Disable for specific filetypes
let g:copilot_filetypes = {
    \ 'markdown': v:false,
    \ 'yaml': v:false,
    \ 'help': v:false
    \ }

" Enable only for specific filetypes
let g:copilot_filetypes = {
    \ '*': v:false,
    \ 'python': v:true,
    \ 'javascript': v:true
    \ }
```

Filetypes disabled by default:
- `gitcommit`, `gitrebase`, `hgcommit`, `svn`, `cvs`

Sources: [autoload/copilot.vim:113-119](), [autoload/copilot.vim:131-144]()

## Visual Customization

### Highlight Groups

Copilot uses two highlight groups that you can customize to change the appearance of suggestions:

| Highlight Group | Purpose |
|-----------------|---------|
| `CopilotSuggestion` | Used for the inline suggestion text |
| `CopilotAnnotation` | Used for annotations like `(1/3)` indicating suggestion count |

Example customization:

```vim
" Light gray suggestions
highlight CopilotSuggestion guifg=#808080 ctermfg=244

" Subtle annotation
highlight CopilotAnnotation guifg=#606060 ctermfg=240
```

Sources: [autoload/copilot.vim:8-16](), [autoload/copilot.vim:294-302](), [autoload/copilot.vim:321-364]()

## Advanced Behavior Customization

### Customizing Response Timing

You can adjust how quickly Copilot responds with suggestions by modifying the `g:copilot_idle_delay` variable. Lower values make suggestions appear more quickly but might increase CPU usage:

```vim
" More responsive (default is 45ms)
let g:copilot_idle_delay = 25

" Less responsive but potentially less CPU intensive
let g:copilot_idle_delay = 100
```

Sources: [autoload/copilot.vim:400-418]()

### Tab Key Behavior Customization

When you press Tab and there's no suggestion available, Copilot falls back to a default behavior. You can customize this:

```vim
" Use your own Tab mapping when no suggestion is available
let g:copilot_tab_fallback = "\<Tab>"

" Use Tab to navigate completion menu when visible, otherwise insert a tab
let g:copilot_tab_fallback = pumvisible() ? "\<C-n>" : "\<Tab>"

" Use a function to determine fallback behavior
function! MyTabFallback()
    " Your custom logic here
    return "\<Tab>"
endfunction
let g:copilot_tab_fallback = function('MyTabFallback')
```

Sources: [autoload/copilot.vim:505-519]()

## Advanced Network Configuration

### Proxy Settings

For users behind corporate firewalls or who need to use proxies, Copilot provides proxy configuration:

```vim
" Set HTTP proxy
let g:copilot_proxy = "proxy.example.com:8080"

" Disable SSL verification for proxy (use with caution)
let g:copilot_proxy_strict_ssl = v:false
```

Sources: [autoload/copilot/client.vim:543-557]()

### Custom Browser Integration

For authentication flows, Copilot needs to open a browser. You can customize which browser to use:

```vim
" Use a specific browser
let g:copilot_browser = ['firefox']

" Use a custom browser command
let g:copilot_browser = ['/path/to/custom/browser', '--incognito']
```

Sources: [autoload/copilot.vim:534-553]()

## LSP Integration and Advanced Settings

Copilot communicates with its language server using the Language Server Protocol (LSP). This communication can be customized using `g:copilot_lsp_settings`:

```mermaid
flowchart TD
    A["Vim Plugin Interface"]
    B["LSP Client Layer"]
    C["Node.js Process"]
    D["GitHub Copilot Language Server"]
    
    A -->|"send requests"| B
    B -->|"g:copilot_lsp_settings"| C
    C --> D
    D -->|"suggestions"| C
    C --> B
    B --> A
```

You can provide custom LSP settings:

```vim
" Example of advanced LSP settings
let g:copilot_lsp_settings = {
    \ 'inlayHints': { 'enable': v:true },
    \ 'trace': { 'server': 'verbose' }
    \ }
```

### Custom Node.js Path

If you need to use a specific Node.js version:

```vim
" Use a specific Node.js executable
let g:copilot_node_command = '/usr/local/bin/node16'

" Use a version manager like nvm
let g:copilot_node_command = '$HOME/.nvm/versions/node/v16.14.0/bin/node'
```

Sources: [autoload/copilot/client.vim:490-521](), [autoload/copilot/client.vim:542-559]()

## Workspace Configuration

Copilot can be configured to use specific workspace folders, which helps with context-aware suggestions:

```vim
" Set global workspace folders
let g:copilot_workspace_folders = [
    \ '/path/to/project1',
    \ '/path/to/project2'
    \ ]
```

You can also set workspace folders on a per-buffer basis:

```vim
" In an autocommand or project-specific script
autocmd BufRead,BufNewFile /path/to/project/* let b:workspace_folder = '/path/to/project'
```

Sources: [autoload/copilot/client.vim:204-214](), [autoload/copilot/client.vim:664-681]()

## Interaction with Other Plugins

### Completion Plugin Integration

Copilot can be configured to hide its suggestions during completion menu display. This behavior can be customized:

```vim
" Always show Copilot suggestions, even when completion menu is visible
let g:copilot_hide_during_completion = 0
```

This is useful when using completion plugins like coc.nvim, YouCompleteMe, or Vim's built-in completion.

Sources: [autoload/copilot.vim:189-191](), [autoload/copilot.vim:454-459]()

## Advanced Event Customization

Copilot uses several events to trigger suggestion requests. This diagram shows the event flow:

```mermaid
sequenceDiagram
    participant User
    participant Editor as "Vim/Neovim"
    participant Event as "Event Handlers"
    participant Copilot as "Copilot System"
    participant LSP as "Language Server"
    
    User->>Editor: Edit text
    Editor->>Event: "InsertEnter"
    Event->>Copilot: "copilot#OnInsertEnter()"
    Copilot->>Copilot: "copilot#Schedule()"
    Editor->>Event: "CursorMovedI"
    Event->>Copilot: "copilot#OnCursorMovedI()"
    Copilot->>Copilot: "copilot#Schedule()"
    Copilot->>Copilot: "timer_start(g:copilot_idle_delay)"
    Copilot->>Copilot: "copilot#Suggest()"
    Copilot->>LSP: "Request suggestions"
    LSP->>Copilot: "Suggestion response"
    Copilot->>Editor: "Display ghost text"
```

You can create more advanced customizations by hooking into these events in your own autocommands or mappings.

Sources: [autoload/copilot.vim:450-464]()

## Example Customization Scenarios

### Scenario: Project-Specific Configuration

```vim
" In a project-specific .vimrc or .exrc
let b:workspace_folder = getcwd()
let b:copilot_enabled = 1
let g:copilot_filetypes = {'javascript': v:true, 'typescript': v:true}
let g:copilot_idle_delay = 30
```

### Scenario: Minimal UI

```vim
" Less intrusive UI
highlight CopilotSuggestion guifg=#555555 ctermfg=240
let g:copilot_idle_delay = 100  " More delay to reduce frequency
```

### Scenario: Advanced Developer Setup

```vim
" Custom keybindings and aggressive suggestions
let g:copilot_idle_delay = 25
let g:copilot_hide_during_completion = 0
let g:copilot_filetypes = {'*': v:true}  " Enable everywhere
let g:copilot_node_command = '/usr/local/bin/node16'  " Specific Node version
```

## Interactive Customization via Commands

Copilot provides several commands that can be used for runtime customization:

| Command | Description |
|---------|-------------|
| `:Copilot enable` | Enable Copilot globally |
| `:Copilot disable` | Disable Copilot globally |
| `:Copilot status` | Show current status |
| `:Copilot panel` | Open suggestions panel |
| `:Copilot restart` | Restart the language server |
| `:Copilot version` | Show version information |

You can create custom commands that build on these to implement advanced workflows:

```vim
" Example: Toggle Copilot with <Leader>c
nnoremap <Leader>c :call ToggleCopilot()<CR>
function! ToggleCopilot()
    if get(g:, 'copilot_enabled', 0)
        Copilot disable
        echo "Copilot disabled"
    else
        Copilot enable
        echo "Copilot enabled"
    endif
endfunction
```

Sources: [autoload/copilot.vim:738-750]()

## Summary

This page covered advanced customization options for the GitHub Copilot Vim plugin, including:

1. Global and buffer-specific configuration variables
2. Filetype-specific customization
3. Visual customization with highlight groups
4. Advanced behavior customization
5. Network and LSP configuration
6. Workspace folder configuration
7. Integration with other plugins
8. Event-based customization
9. Example scenarios for different use cases

By combining these customization options, you can tailor Copilot to fit your specific workflow and preferences.

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoload/copilot.vim](autoload/copilot.vim)
- [autoload/copilot/logger.vim](autoload/copilot/logger.vim)
- [copilot-language-server/dist/assets/prompts.contributions.json](copilot-language-server/dist/assets/prompts.contributions.json)
- [copilot-language-server/dist/language-server.js](copilot-language-server/dist/language-server.js)
- [copilot-language-server/dist/tfidfWorker.js](copilot-language-server/dist/tfidfWorker.js)
- [copilot-language-server/dist/tfidfWorker.js.map](copilot-language-server/dist/tfidfWorker.js.map)
- [doc/copilot.txt](doc/copilot.txt)

</details>



This page covers how to diagnose and resolve problems with `copilot.vim` — why suggestions are not appearing, why the language server fails to start, how to read log output, and how to interpret status messages. For information about configuration variables that control behavior (e.g., `g:copilot_node_command`, `g:copilot_proxy`), see [Configuration Options](#5.1). For platform-specific issues such as ARM64 binaries or Windows native modules, see [Platform-Specific Notes](#5.4).

---

## First Steps

Run `:Copilot status` from any buffer. This is the primary diagnostic command and covers the most common failure modes in a single call.

Run `:Copilot version` to capture exact version information when filing a bug report or checking Node.js compatibility.

---

## How `:Copilot status` Works

The diagram below maps the `:Copilot status` command to the exact code path it executes.

**Diagnostic Decision Flow**

```mermaid
flowchart TD
    CMD["\":Copilot status\""]
    SCMD["s:commands.status()"]
    VERIFY["s:VerifySetup()"]
    STARTUP{"StartupError()\nnon-empty?"}
    ERR_STARTUP["Print startup error\ne.g. Node.js not found"]
    STATUS_ERR{"s:client.status.kind\n== 'Error'?"}
    ERR_API["Print Error: ...\ne.g. auth failure"]
    STATUS_WARN{"s:client.status.kind\n== 'Warning'?"}
    WARN_MSG["Print Warning: ..."]
    ENABLED["s:EnabledStatusMessage()"]
    DISABLED{"non-empty\nresult?"}
    DISABLED_MSG["Print disabled reason"]
    READY["Print 'Copilot: Ready'"]

    CMD --> SCMD
    SCMD --> VERIFY
    VERIFY --> STARTUP
    STARTUP -->|"yes"| ERR_STARTUP
    STARTUP -->|"no"| STATUS_ERR
    STATUS_ERR -->|"yes"| ERR_API
    STATUS_ERR -->|"no"| STATUS_WARN
    STATUS_WARN -->|"yes"| WARN_MSG
    STATUS_WARN -->|"no"| ENABLED
    ENABLED --> DISABLED
    DISABLED -->|"yes"| DISABLED_MSG
    DISABLED -->|"no"| READY
```

Sources: [autoload/copilot.vim:591-624]()

---

## Status Messages Reference

### Startup Errors

`s:VerifySetup()` calls `copilot#Client().StartupError()`. If a startup error exists, no further checks run. Startup errors typically indicate the language server process could not be created at all.

| Symptom | Likely Cause |
|---|---|
| `"Node.js not found"` | `node` binary not in `PATH`; set `g:copilot_node_command` |
| `"Node.js X.Y required"` | Installed Node.js version is below the minimum (see §Node.js Compatibility) |
| `"Not running"` output from `:Copilot version` | Server exited immediately after launch |

### Enabled/Disabled Status Messages

`s:EnabledStatusMessage()` in `autoload/copilot.vim` reports why suggestions are suppressed. It delegates buffer-level checks to `s:BufferDisabled()`.

| Return value of `s:BufferDisabled()` | Message shown | Fix |
|---|---|---|
| —  (`!s:has_ghost_text`) | `"Neovim 0.6 required…"` or `"Vim 9.0.0185 required…"` | Upgrade editor |
| — (`!copilot_enabled`) | `"Disabled globally by :Copilot disable"` | Run `:Copilot enable` |
| `5` | `"Disabled for current buffer by buftype=<value>"` | Cannot enable in help/quickfix/terminal buffers |
| `4` | `"Disabled for current buffer by b:copilot_enabled"` | Unset `b:copilot_enabled` |
| `3` | `"Disabled for current buffer by b:copilot_disabled"` | Unset `b:copilot_disabled` |
| `2` | `"Disabled for filetype=<ft> by internal default"` | Filetype is in `s:filetype_defaults` (e.g. `gitcommit`, `svn`) |
| `1` | `"Disabled for filetype=<ft> by g:copilot_filetypes"` | Update `g:copilot_filetypes` |
| `0` | *(falls through to Ready)* | No issue |

Sources: [autoload/copilot.vim:113-119](), [autoload/copilot.vim:121-145](), [autoload/copilot.vim:564-589]()

---

## Reading the Log

### Opening the Log Buffer

```
:Copilot log
```

This runs `s:commands.log()`, which evaluates to a split command opening the special buffer `copilot:///log`. The buffer is read-only and populated by the logger module.

Equivalently, type `:split +$ copilot:///log` manually.

### Log System Architecture

**Log Module Data Flow**

```mermaid
graph TD
    subgraph source ["Call Sites (autoload/copilot.vim, client.vim, handlers.vim)"]
        EXC["copilot#logger#Exception()"]
        ERR["copilot#logger#Error(...)"]
        WARN["copilot#logger#Warn(...)"]
        INFO["copilot#logger#Info(...)"]
        DBG["copilot#logger#Debug(...)"]
    end

    subgraph logger ["autoload/copilot/logger.vim"]
        RAW["copilot#logger#Raw(level, msg)"]
        SLOGS["s:logs  (in-memory list)"]
    end

    GDEBUG["g:copilot_debug"]
    GHISTORY["g:copilot_log_history\n(default 10000 lines)"]
    LOGBUF["copilot:///log  buffer\n(BufReadCmd handler)"]
    TELEMETRY["telemetry/exception\nLSP request (if server running)"]

    EXC --> ERR
    EXC --> TELEMETRY
    ERR --> RAW
    WARN --> RAW
    INFO --> RAW
    DBG -->|"only if g:copilot_debug is set"| RAW
    RAW --> SLOGS
    SLOGS -->|"trimmed to"| GHISTORY
    SLOGS -->|"written to"| LOGBUF
    GDEBUG -->|"gates"| DBG
```

Sources: [autoload/copilot/logger.vim:1-94]()

### Log Levels

Each log entry is prefixed with a timestamp and level tag.

| Function | Level tag | When used |
|---|---|---|
| `copilot#logger#Error` | `[ERROR]` | Fatal/unexpected failures |
| `copilot#logger#Warn` | `[WARN]` | Recoverable issues, deprecation notices |
| `copilot#logger#Info` | `[INFO]` | Normal operational events |
| `copilot#logger#Debug` | `[DEBUG]` | Verbose request/response tracing |
| `copilot#logger#Bare` | *(none)* | Raw output, no prefix |

Sources: [autoload/copilot/logger.vim:15]()

### Enabling Debug Logging

By default, `copilot#logger#Debug` is a no-op. Set `g:copilot_debug` to any truthy value to enable verbose output:

```vim
let g:copilot_debug = 1
```

With this set, LSP request and response payloads, buffer attachment events, and server lifecycle messages are written to the log. This significantly increases log volume; the log is capped at `g:copilot_log_history` lines (default `10000`).

Sources: [autoload/copilot/logger.vim:42-46]()

---

## Node.js Compatibility

The bundled language server entry point (`copilot-language-server/dist/language-server.js`) performs a version check at startup before loading `main.js`.

**Language Server Startup Decision**

```mermaid
flowchart TD
    ENTRY["language-server.js  main()"]
    CHECK{"process.versions.node\n>= minMajor (22) ?"}
    LOAD["require('./main').main()"]
    IPC{"argv includes\n'--node-ipc'?"}
    NATIVE["Spawn platform-specific\nnative binary\n(copilot-language-server-<platform>-<arch>)"]
    ERRLOG["console.error: Node.js 22.0 required\nprocess.exit(22)"]

    ENTRY --> CHECK
    CHECK -->|"yes"| LOAD
    CHECK -->|"no"| IPC
    IPC -->|"no"| NATIVE
    IPC -->|"yes"| ERRLOG
```

Sources: [copilot-language-server/dist/language-server.js:1-35]()

The exit code on failure is `minMajor + (minMinor ? 2 : 0)`, currently `22`. The code comment explains this is an intentional affordance: since Neovim buries stderr in a log file, the exit code alone communicates the required major version to the plugin.

### Checking Node.js Version

Run `:Copilot version` to display the Node.js version in use:

- If the server is running, the version is fetched from the `getVersion` request or `s:client.node_version`.
- If the server is not running, only `s:client.node_version` (if captured before failure) is shown.

To override which `node` binary is used:

```vim
let g:copilot_node_command = "/path/to/node"
```

Sources: [autoload/copilot.vim:693-727](), [doc/copilot.txt:92-99]()

---

## Restarting the Language Server

Use `:Copilot restart` to stop and restart the language server process without restarting the editor. This is the primary fix for a server that has become unresponsive:

```
:Copilot restart
```

Internally this calls `s:Stop()` (which invokes `client.Close()` and removes `s:client`) followed by `s:Start()` which calls `copilot#client#New()`.

Sources: [autoload/copilot.vim:41-46](), [autoload/copilot.vim:729-733]()

---

## Upgrading the Language Server

If the server is outdated, run:

```
:Copilot upgrade
```

This temporarily sets `g:copilot_version = 'latest'`, restarts, and waits for `AfterInitialized` to verify success. If the upgrade fails, it restores the previous version constraint and logs an error.

Sources: [autoload/copilot.vim:749-760]()

---

## Authentication Issues

If `:Copilot status` prints an error or warning from `s:client.status`, it is typically an authentication or entitlement problem from the GitHub Copilot API. Re-run the setup flow:

```
:Copilot setup
```

To sign out first: `:Copilot signout`

Copilot Enterprise users must set `g:copilot_enterprise_uri` to their instance URL before running setup. See [Configuration Options](#5.1).

---

## Proxy and SSL Issues

If the language server can start but cannot reach the GitHub API, check:

1. **Proxy**: Set `g:copilot_proxy` or ensure `$HTTPS_PROXY` is set in the environment where Vim runs.
2. **SSL certificate verification**: Corporate MITM proxies may present certificates that fail validation. Disable strict SSL checking with:

```vim
let g:copilot_proxy_strict_ssl = v:false
```

Alternatively, set the environment variable `NODE_TLS_REJECT_UNAUTHORIZED=0` before launching the editor. Note: disabling SSL verification reduces security.

Sources: [doc/copilot.txt:107-126]()

---

## Suggestions Not Appearing in Specific Buffers

If `:Copilot status` reports `"Copilot: Ready"` but no suggestions appear, check:

| Condition | Diagnosis |
|---|---|
| `buftype` is set | Check `:set buftype?`; help/quickfix/terminal buffers are always excluded |
| Filetype is excluded | Check `g:copilot_filetypes`; some filetypes (`gitcommit`, `svn`, etc.) are off by default |
| `b:copilot_enabled = 0` or `b:copilot_disabled = 1` | Check buffer-local variables |
| Popup menu is visible | Suggestions are hidden while `pumvisible()` returns true (controlled by `g:copilot_hide_during_completion`) |
| Ghost text not supported | `s:has_ghost_text` requires Neovim ≥ 0.8 or Vim ≥ 9.0.0185 with `textprop` |
| `g:copilot_enabled = 0` | Run `:Copilot enable` |

Sources: [autoload/copilot.vim:3-6](), [autoload/copilot.vim:121-150](), [autoload/copilot.vim:189-191]()

---

## Diagnostic Checklist

```mermaid
flowchart TD
    S1["1. :Copilot status"]
    S2{"Output?"}
    S3["2. :Copilot version\n(check Node.js version)"]
    S4{"Node.js >= 22?"}
    S5["Set g:copilot_node_command\nor install Node.js 22+"]
    S6["3. :Copilot log\n(read copilot:///log)"]
    S7["4. Set g:copilot_debug=1\nreproduce issue\ncheck log again"]
    S8["5. :Copilot restart"]
    S9{"Still broken?"}
    S10["Check proxy / SSL settings\nCheck authentication"]

    S1 --> S2
    S2 -->|"startup error"| S3
    S3 --> S4
    S4 -->|"no"| S5
    S4 -->|"yes"| S6
    S2 -->|"disabled reason"| S6
    S2 -->|"Ready but no suggestions"| S6
    S6 --> S7
    S7 --> S8
    S8 --> S9
    S9 -->|"yes"| S10
    S9 -->|"no"| END["Resolved"]
```

Sources: [autoload/copilot.vim:591-624](), [autoload/copilot.vim:693-733](), [autoload/copilot/logger.vim:1-94]()

---

# Page: Platform-Specific Notes

# Platform-Specific Notes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoload/copilot/handlers.vim](autoload/copilot/handlers.vim)
- [copilot-language-server/LICENSE](copilot-language-server/LICENSE)
- [copilot-language-server/dist/assets/prompts.contributions.json](copilot-language-server/dist/assets/prompts.contributions.json)
- [copilot-language-server/dist/crypt32-arm64.node](copilot-language-server/dist/crypt32-arm64.node)
- [copilot-language-server/dist/crypt32.node](copilot-language-server/dist/crypt32.node)
- [copilot-language-server/dist/language-server.js](copilot-language-server/dist/language-server.js)
- [copilot-language-server/dist/tfidfWorker.js](copilot-language-server/dist/tfidfWorker.js)
- [copilot-language-server/dist/tfidfWorker.js.map](copilot-language-server/dist/tfidfWorker.js.map)
- [copilot-language-server/package.json](copilot-language-server/package.json)
- [doc/copilot.txt](doc/copilot.txt)

</details>



This document covers platform-specific behavior and requirements for the GitHub Copilot Vim plugin: Node.js version requirements, the native binary fallback mechanism, platform-specific native modules (`crypt32.node`), ARM64 variants, proxy configuration, and SSL certificate options. For general installation instructions, see page 1.1.

## Supported Platforms

The language server ships platform-specific optional npm packages and pre-compiled native binaries. The supported platforms are derived from the `optionalDependencies` declared in the language server's package manifest.

| OS      | Architecture | npm optional package                               | Vim | Neovim |
|---------|--------------|----------------------------------------------------|-----|--------|
| Windows | x86_64       | `@github/copilot-language-server-win32-x64`        | ✓   | ✓      |
| macOS   | x86_64       | `@github/copilot-language-server-darwin-x64`       | ✓   | ✓      |
| macOS   | ARM64        | `@github/copilot-language-server-darwin-arm64`     | ✓   | ✓      |
| Linux   | x86_64       | `@github/copilot-language-server-linux-x64`        | ✓   | ✓      |
| Linux   | ARM64        | `@github/copilot-language-server-linux-arm64`      | ✓   | ✓      |

Sources: [copilot-language-server/package.json:39-45]()

## Node.js Version Requirement and Native Binary Fallback

The language server entry point `language-server.js` enforces a minimum Node.js version of **22.0**. This is the most significant platform-level requirement. The fallback mechanism is what makes ARM64 and older-Node environments work.

**Language Server Startup Decision: `language-server.js` dispatch logic**

```mermaid
flowchart TD
    A["language-server.js: main()"] --> B{"Node.js >= 22.0?"}
    B -- "yes" --> C["require('./main').main()"]
    B -- "no" --> D{"argv includes '--node-ipc'?"}
    D -- "yes" --> E["print error and exit(22)"]
    D -- "no" --> F["resolve bin path:\ncopilot-language-server-PLATFORM-ARCH"]
    F --> G["spawnSync from node_modules/@github/bin"]
    G --> H{"status is a number?"}
    H -- "yes" --> I["process.exit(status)"]
    H -- "no" --> J["spawnSync from parent dir"]
    J --> K["process.exit(status) or exit(22)"]
```

Sources: [copilot-language-server/dist/language-server.js:1-35]()

The binary path is constructed as:

```
copilot-language-server-${process.platform}-${process.arch}/copilot-language-server[.exe on win32]
```

This means on Windows the binary is `copilot-language-server.exe`; on all other platforms it has no extension. The exit code `22` (equal to `minMajor`) is a deliberate affordance for editors like Neovim that bury stderr in log files — an exit code of 22 signals "Node.js 22.0 is required."

**Platform Native Binary Resolution**

```mermaid
flowchart LR
    LS["language-server.js"] --> PD{"process.platform\nprocess.arch"}
    PD --> W["win32-x64\ncopilot-language-server.exe"]
    PD --> DX["darwin-x64\ncopilot-language-server"]
    PD --> DA["darwin-arm64\ncopilot-language-server"]
    PD --> LX["linux-x64\ncopilot-language-server"]
    PD --> LA["linux-arm64\ncopilot-language-server"]
    W --> NM1["@github/copilot-language-server-win32-x64"]
    DX --> NM2["@github/copilot-language-server-darwin-x64"]
    DA --> NM3["@github/copilot-language-server-darwin-arm64"]
    LX --> NM4["@github/copilot-language-server-linux-x64"]
    LA --> NM5["@github/copilot-language-server-linux-arm64"]
```

Sources: [copilot-language-server/dist/language-server.js:1-35](), [copilot-language-server/package.json:39-45]()

### Specifying a Custom Node.js Binary

If the system Node.js is below version 22 and no native binary is available, or if you want to use a specific version, set `g:copilot_node_command`:

```vim
let g:copilot_node_command = "~/.nodenv/versions/22.0.0/bin/node"
```

Sources: [doc/copilot.txt:92-99]()

## Windows: `crypt32.node` Native Module

On Windows, the language server ships `crypt32.node`, a native Node.js addon that wraps the Windows `crypt32` system library. This is used for Windows-native cryptographic operations (certificate handling, secure storage) required for HTTPS communication with the GitHub Copilot API.

The file is distributed directly in `dist/` alongside the bundled JavaScript:

| File | Platform | Purpose |
|------|----------|---------|
| `dist/crypt32.node` | Windows only | Windows Crypt32 API bindings for TLS/cert handling |
| `dist/compiled/*/*/*.node` | Per-platform | Other compiled native addons |

This module is loaded automatically by `main.js` when running on Windows. No user configuration is required for it.

Sources: [copilot-language-server/package.json:27-27](), [copilot-language-server/dist/crypt32.node:1-1]()

## ARM64 Support

ARM64 (Apple Silicon M1/M2/M3, Linux ARM64) is fully supported via dedicated native binary packages:

- **macOS ARM64**: `@github/copilot-language-server-darwin-arm64`
- **Linux ARM64**: `@github/copilot-language-server-linux-arm64`

When Node.js ≥ 22 is available on ARM64, the JavaScript bundle (`main.js`) runs directly and there is no architecture-specific fallback path needed. The native binary packages are only invoked when Node.js < 22.

On Apple Silicon Macs using Rosetta 2, ensure the Vim or Neovim process is running as native ARM64 so that the correct native module is selected. Running an x86_64 Vim under Rosetta will cause `process.arch` to report `x64`, selecting the `darwin-x64` binary instead.

Sources: [copilot-language-server/package.json:39-45](), [copilot-language-server/dist/language-server.js:15-26]()

## Editor-Specific Implementation Differences

The plugin uses different mechanisms to spawn and communicate with the language server process depending on the editor. This affects how the language server process is launched and how LSP messages are exchanged.

**Vim vs. Neovim: LSP Client Path**

```mermaid
flowchart TD
    CM["autoload/copilot/client.vim\ncopilot#client#New()"] --> HN{"has('nvim')?"}
    HN -- "yes (Neovim)" --> LUA["lua/_copilot.lua\nvim.lsp.start_client()"]
    HN -- "no (Vim)" --> JOB["job_start() RPC\nstdio channel"]
    LUA --> LS["language-server.js"]
    JOB --> LS
```

| Aspect | Vim | Neovim |
|--------|-----|--------|
| LSP transport | `job_start()` over stdio | `vim.lsp.start_client()` via `lua/_copilot.lua` |
| LSP request API | internal RPC | `vim.lsp` built-in |
| Ghost text rendering | `textprop` API | `nvim_buf_set_extmark` |

Sources: [autoload/copilot/handlers.vim:1-31]()

## Proxy Configuration

The language server honors standard HTTP proxy environment variables and also accepts an explicit override via Vim configuration.

### `g:copilot_proxy`

Set an explicit proxy URL. If unset, the language server reads `$HTTPS_PROXY` and other standard proxy environment variables.

```vim
let g:copilot_proxy = 'http://localhost:3128'
```

### `g:copilot_proxy_strict_ssl` and SSL Certificate Verification

Corporate proxies that perform TLS inspection (man-in-the-middle) will cause SSL verification failures. Two options are available:

**Option 1 — Vim setting:**
```vim
let g:copilot_proxy_strict_ssl = v:false
```

**Option 2 — Node.js environment variable:**
```sh
export NODE_TLS_REJECT_UNAUTHORIZED=0
```

Both suppress certificate verification for the language server's outbound HTTPS connections. Option 2 applies to the entire Node.js process and is broader in scope.

Sources: [doc/copilot.txt:107-127]()

## Platform-Specific Configuration Summary

| Option | Purpose | Platform notes |
|--------|---------|----------------|
| `g:copilot_node_command` | Override Node.js binary path | Required if system Node < 22 and no native binary installed |
| `g:copilot_proxy` | Explicit HTTP proxy URL | Falls back to `$HTTPS_PROXY` if unset |
| `g:copilot_proxy_strict_ssl` | Disable SSL cert verification | Set `v:false` for corporate TLS-inspection proxies |
| `$NODE_TLS_REJECT_UNAUTHORIZED` | Node.js-level SSL bypass | Alternative to `g:copilot_proxy_strict_ssl`; affects whole process |
| `g:copilot_version` | Language server version | Set to `v:false` to use bundled static version, bypassing npx |

Sources: [doc/copilot.txt:51-127]()

## Troubleshooting Platform-Specific Issues

### Windows

- If authentication fails, check Windows credential manager for stored GitHub credentials
- Path issues can occur with non-ASCII characters in paths; use simple paths when possible
- Windows Defender or other security software may block plugin functionality

### macOS

- On Apple Silicon Macs, ensure you're using the correct version of Vim/Neovim (native ARM or x86_64)
- Firewall settings may need adjustment to allow the plugin to connect to GitHub

### Linux

- Check system logs if authentication fails
- Some distributions may require manual installation of dependencies

## The Plugin Loader System

The plugin uses a sophisticated loading system that accommodates platform-specific differences:

```mermaid
flowchart TD
    subgraph "Plugin Loading System"
        Init["plugin/copilot.vim (Entry Point)"]
        Core["autoload/copilot.vim"]
        Client["autoload/copilot/client.vim"]
        
        Init --> Core
        Core --> Client
        
        subgraph "Platform Detection"
            OS["Operating System Detection"]
            Arch["Architecture Detection"]
            Editor["Editor Type Detection"]
        end
        
        Client --> OS
        OS --> Arch
        OS --> Editor
        
        subgraph "Platform-Specific Components"
            WinBinaries["Windows Binaries"]
            MacBinaries["macOS Binaries"]
            LinuxBinaries["Linux Binaries"]
            VimSpecific["Vim-Specific Code"]
            NeovimSpecific["Neovim-Specific Code"]
        end
        
        Arch --> WinBinaries
        Arch --> MacBinaries
        Arch --> LinuxBinaries
        Editor --> VimSpecific
        Editor --> NeovimSpecific
    end
```

Sources: dist/compiled/win32/x64/kerberos.node, dist/compiled/darwin/arm64/kerberos.node

## Platform-Specific Configuration Options

Some configuration options in the GitHub Copilot Vim plugin behave differently depending on the platform or editor. Here are the key differences:

| Configuration Option | Vim Behavior | Neovim Behavior | Platform Notes |
|----------------------|--------------|----------------|----------------|
| `g:copilot_node_command` | Path to Node.js executable | Same | Set to specific Node.js version if needed |
| `g:copilot_proxy` | HTTP proxy for requests | Same | Format may differ by platform |
| `g:copilot_proxy_strict_ssl` | SSL verification toggle | Same | Important for corporate environments |
| `g:copilot_log_file` | Log file location | Same | Path format differs by platform |

For detailed information on all configuration options, see [Configuration Options](#5.1).

## Summary

GitHub Copilot for Vim is designed to work across multiple platforms, with platform-specific modules handling the unique requirements of each environment. The plugin automatically detects the operating system and architecture, loading the appropriate dependencies as needed.

While the core functionality remains consistent across platforms, users should be aware of the platform-specific considerations outlined in this document to ensure optimal performance and troubleshoot any issues that may arise.