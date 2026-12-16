<!-- source: DeepWiki mcp.deepwiki.com · repo github/copilot.vim · page 3 Core Functionality · fetched 2026-11-19 -->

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

