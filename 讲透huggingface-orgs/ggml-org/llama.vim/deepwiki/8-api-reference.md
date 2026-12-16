<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.vim · page 8 API Reference · fetched 2026-11-18 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoload/llama.vim](autoload/llama.vim)
- [autoload/llama_debug.vim](autoload/llama_debug.vim)
- [doc/llama.txt](doc/llama.txt)

</details>



This page provides a complete reference for all public functions exposed by llama.vim. These functions are organized into functional categories and include detailed parameter descriptions, return values, and usage examples.

For practical usage patterns and workflows, see [User Guide](#4). For internal architecture details, see [Plugin Architecture](#5). For configuration options that control function behavior, see [Configuration Options](#4.2).

---

## Overview of Public API Namespaces

llama.vim exposes two primary function namespaces:

| Namespace | Purpose | Scope |
|-----------|---------|-------|
| `llama#*` | Core plugin functionality for FIM and instruction-based editing | Primary user-facing API |
| `llama_debug#*` | Debug logging and diagnostic utilities | Development and troubleshooting |

All public functions follow VimL autoload conventions and can be called via `:call function_name(args)` or mapped to keybindings.

**Sources:** [autoload/llama.vim:1-1808](), [autoload/llama_debug.vim:1-140]()

---

## Function Call Hierarchy

```mermaid
graph TB
    User["User Actions"]
    
    subgraph "Plugin Lifecycle"
        Init["llama#init()"]
        Setup["llama#setup()"]
        Enable["llama#enable()"]
        Disable["llama#disable()"]
        Toggle["llama#toggle()"]
        SetupAuto["llama#setup_autocmds()"]
        ToggleAutoFim["llama#toggle_auto_fim()"]
    end
    
    subgraph "FIM API"
        FimInline["llama#fim_inline()"]
        Fim["llama#fim()"]
        FimAccept["llama#fim_accept()"]
        FimHide["llama#fim_hide()"]
        FimShown["llama#is_fim_hint_shown()"]
    end
    
    subgraph "Instruction API"
        Inst["llama#inst()"]
        InstBuild["llama#inst_build()"]
        InstSend["llama#inst_send()"]
        InstAccept["llama#inst_accept()"]
        InstCancel["llama#inst_cancel()"]
        InstRerun["llama#inst_rerun()"]
        InstContinue["llama#inst_continue()"]
        InstUpdatePos["llama#inst_update_pos()"]
    end
    
    subgraph "Debug API"
        DebugLog["llama#debug_log()"]
        DebugToggle["llama#debug_toggle()"]
        DebugClear["llama#debug_clear()"]
        
        DebugLogImpl["llama_debug#log()"]
        DebugToggleImpl["llama_debug#toggle()"]
        DebugClearImpl["llama_debug#clear()"]
        DebugSetup["llama_debug#setup()"]
    end
    
    User --> Init
    Init --> Setup
    Init --> Enable
    
    Enable --> SetupAuto
    Enable --> ToggleAutoFim
    
    User --> Toggle
    Toggle --> Enable
    Toggle --> Disable
    
    User --> FimInline
    FimInline --> Fim
    Fim --> FimAccept
    Fim --> FimHide
    
    User --> Inst
    Inst --> InstBuild
    Inst --> InstSend
    InstSend --> InstAccept
    InstSend --> InstCancel
    InstSend --> InstRerun
    InstRerun --> InstSend
    InstContinue --> InstBuild
    InstContinue --> InstSend
    
    DebugLog --> DebugLogImpl
    DebugToggle --> DebugToggleImpl
    DebugClear --> DebugClearImpl
    
    Setup --> DebugSetup
```

**Sources:** [autoload/llama.vim:248-380](), [autoload/llama.vim:669-1313](), [autoload/llama.vim:1319-1789](), [autoload/llama_debug.vim:73-139]()

---

## Plugin Lifecycle Functions

These functions control the plugin's operational state and initialization.

### `llama#init()`

**Purpose:** Initializes the plugin subsystems, validates dependencies, and sets up internal state.

**Signature:**
```vim
function! llama#init()
```

**Parameters:** None

**Returns:** `void`

**Behavior:**
- Checks for `curl` availability (required dependency)
- Calls `llama#setup()` to register commands
- Initializes internal data structures (`s:fim_data`, `s:ring_chunks`, `s:ring_queued`, `s:inst_reqs`)
- Detects Vim/Neovim capabilities for virtual text rendering
- Registers text property types for classic Vim
- Calls `llama#enable()` if `g:llama_config.enable_at_startup` is `v:true`

**Usage:**
```vim
" Typically called automatically from plugin/llama.vim
call llama#init()
```

**Sources:** [autoload/llama.vim:259-310]()

---

### `llama#setup()`

**Purpose:** Registers user-facing commands and initializes the debug subsystem.

**Signature:**
```vim
function! llama#setup()
```

**Parameters:** None

**Returns:** `void`

**Commands Registered:**
- `:LlamaEnable` - Calls `llama#enable()`
- `:LlamaDisable` - Calls `llama#disable()`
- `:LlamaToggle` - Calls `llama#toggle()`
- `:LlamaToggleAutoFim` - Calls `llama#toggle_auto_fim()`
- `:LlamaInstruct` - Calls `llama#inst()` with visual range

**Usage:**
```vim
" Called internally by llama#init()
call llama#setup()
```

**Sources:** [autoload/llama.vim:248-257]()

---

### `llama#enable()`

**Purpose:** Activates llama.vim functionality by setting up keymaps, autocmds, and background processes.

**Signature:**
```vim
function! llama#enable()
```

**Parameters:** None

**Returns:** `void`

**Behavior:**
- Returns early if already enabled (`s:llama_enabled == v:true`)
- Sets up buffer-local insert mode keymaps for FIM triggers and accept actions
- Sets up normal/visual mode keymaps for instruction editing
- Calls `llama#setup_autocmds()` to register event listeners
- Starts ring buffer background update timer if `g:llama_config.ring_n_chunks > 0`
- Sets `s:llama_enabled = v:true`

**Usage:**
```vim
:LlamaEnable
" or
call llama#enable()
```

**Sources:** [autoload/llama.vim:339-380]()

---

### `llama#disable()`

**Purpose:** Deactivates llama.vim functionality by removing keymaps and autocmds.

**Signature:**
```vim
function! llama#disable()
```

**Parameters:** None

**Returns:** `void`

**Behavior:**
- Calls `llama#fim_hide()` to clear any visible suggestions
- Removes all `llama` autocommand group entries
- Attempts to unmap all configured keybindings
- Sets `s:llama_enabled = v:false`

**Usage:**
```vim
:LlamaDisable
" or
call llama#disable()
```

**Sources:** [autoload/llama.vim:187-228]()

---

### `llama#toggle()`

**Purpose:** Toggles plugin state between enabled and disabled.

**Signature:**
```vim
function! llama#toggle()
```

**Parameters:** None

**Returns:** `void`

**Usage:**
```vim
:LlamaToggle
" or
call llama#toggle()
```

**Sources:** [autoload/llama.vim:230-236]()

---

### `llama#toggle_auto_fim()`

**Purpose:** Toggles automatic FIM completion on cursor movement without disabling the plugin.

**Signature:**
```vim
function! llama#toggle_auto_fim()
```

**Parameters:** None

**Returns:** `void`

**Behavior:**
- Returns early if plugin is disabled
- Toggles `g:llama_config.auto_fim` boolean
- Calls `llama#setup_autocmds()` to re-register autocmds with new setting

**Usage:**
```vim
:LlamaToggleAutoFim
" or
call llama#toggle_auto_fim()
```

**Sources:** [autoload/llama.vim:238-246]()

---

### `llama#setup_autocmds()`

**Purpose:** Registers or re-registers all autocmds for FIM triggers and ring buffer management.

**Signature:**
```vim
function! llama#setup_autocmds()
```

**Parameters:** None

**Returns:** `void`

**Autocmds Registered:**

| Event | Pattern | Action |
|-------|---------|--------|
| `InsertLeavePre` | `*` | `llama#fim_hide()` |
| `CompleteChanged` | `*` | `llama#fim_hide()` |
| `CompleteDone` | `*` | `s:on_move()` |
| `CursorMoved` | `*` | `s:on_move()` (if `auto_fim`) |
| `CursorMovedI` | `*` | `s:on_move()` and `llama#fim()` (if `auto_fim`) |
| `TextYankPost` | `*` | `s:pick_chunk()` on yank |
| `BufEnter` | `*` | `s:pick_chunk()` from buffer context |
| `BufLeave` | `*` | `s:pick_chunk()` from buffer context |
| `BufWritePost` | `*` | `s:pick_chunk()` after save |

**Sources:** [autoload/llama.vim:312-337]()

---

## FIM Completion Functions

These functions implement Fill-in-Middle code completion functionality.

### `llama#fim(pos_x, pos_y, is_auto, prev, use_cache)`

**Purpose:** The main FIM entry point that extracts context, checks cache, and sends async server request.

**Signature:**
```vim
function! llama#fim(pos_x, pos_y, is_auto, prev, use_cache) abort
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `pos_x` | `Number` | Cursor column position (0-indexed). Use `-1` for current position. |
| `pos_y` | `Number` | Cursor line position. Use `-1` for current line. |
| `is_auto` | `Boolean` | `v:true` if triggered automatically, `v:false` if manual. |
| `prev` | `List` | Previous completion lines for speculative requests. Use `[]` for initial request. |
| `use_cache` | `Boolean` | `v:true` to check cache before server request. |

**Returns:** `void`

**Behavior:**
1. Resolves cursor position if `-1` passed
2. Debounces if another job is active (schedules retry with 100ms timer)
3. Extracts local context via `s:fim_ctx_local()`
4. Returns early if `max_line_suffix` exceeded (auto-trigger only)
5. Computes multiple context hashes for cache tolerance
6. Checks cache if `use_cache == v:true`
7. Removes similar chunks from ring buffer
8. Constructs JSON request with context, ring chunks, and parameters
9. Launches async `curl` job with callbacks
10. Optionally picks additional chunks if cursor moved significantly

**Usage:**
```vim
" Manual trigger at current position
call llama#fim(-1, -1, v:false, [], v:true)

" Auto-trigger with cache check
call llama#fim(-1, -1, v:true, [], v:true)

" Speculative request with previous completion
call llama#fim(col('.') - 1, line('.'), v:true, ['previous line'], v:true)
```

**Sources:** [autoload/llama.vim:686-878]()

---

### `llama#fim_inline(is_auto, use_cache)`

**Purpose:** Wrapper for `llama#fim()` that returns empty string for use in `inoremap <expr>` mappings.

**Signature:**
```vim
function! llama#fim_inline(is_auto, use_cache) abort
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `is_auto` | `Boolean` | `v:true` if auto-triggered, `v:false` if manual. |
| `use_cache` | `Boolean` | `v:true` to enable cache lookup. |

**Returns:** `String` - Always returns empty string `''`

**Usage:**
```vim
" In keymap setup
inoremap <expr> <C-F> llama#fim_inline(v:false, v:false)
```

**Sources:** [autoload/llama.vim:669-684]()

---

### `llama#fim_accept(accept_type)`

**Purpose:** Accepts the currently displayed FIM suggestion with specified granularity.

**Signature:**
```vim
function! llama#fim_accept(accept_type)
```

**Parameters:**

| Parameter | Type | Valid Values | Description |
|-----------|------|--------------|-------------|
| `accept_type` | `String` | `'full'`, `'line'`, `'word'` | Granularity of acceptance |

**Returns:** `void`

**Behavior by Type:**

- **`'full'`**: Inserts entire suggestion (all lines), moves cursor to end
- **`'line'`**: Inserts only first line, moves cursor to end of line (simulates `<CR>` if multi-line)
- **`'word'`**: Inserts first word only, moves cursor after word

**Usage:**
```vim
" Accept full suggestion
call llama#fim_accept('full')

" Accept first line only
call llama#fim_accept('line')

" Accept first word
call llama#fim_accept('word')
```

**Sources:** [autoload/llama.vim:1238-1282]()

---

### `llama#fim_hide()`

**Purpose:** Hides the current FIM suggestion and clears virtual text.

**Signature:**
```vim
function! llama#fim_hide()
```

**Parameters:** None

**Returns:** `void`

**Behavior:**
- Sets `s:fim_hint_shown = v:false`
- Clears virtual text via `nvim_buf_clear_namespace()` or `prop_remove()`
- Removes buffer-local accept keymaps

**Usage:**
```vim
" Hide current suggestion
call llama#fim_hide()
```

**Sources:** [autoload/llama.vim:1284-1308]()

---

### `llama#is_fim_hint_shown()`

**Purpose:** Query function to check if FIM suggestion is currently visible.

**Signature:**
```vim
function! llama#is_fim_hint_shown()
```

**Parameters:** None

**Returns:** `Boolean` - `v:true` if suggestion visible, `v:false` otherwise

**Usage:**
```vim
" Check suggestion state
if llama#is_fim_hint_shown()
    " Suggestion is visible
endif
```

**Sources:** [autoload/llama.vim:1311-1313]()

---

## FIM Function Flow

```mermaid
graph TB
    UserTrigger["User Triggers FIM<br/>(keymap or auto)"]
    
    FimInline["llama#fim_inline()"]
    Fim["llama#fim()"]
    
    CheckEnabled{"Plugin<br/>Enabled?"}
    CheckJob{"Job<br/>Active?"}
    Debounce["Schedule retry<br/>(100ms timer)"]
    
    ExtractCtx["Extract local context<br/>s:fim_ctx_local()"]
    CheckSuffix{"Line suffix<br/>< max?"}
    
    GenHashes["Generate context<br/>hashes (0-3 variants)"]
    CheckCache{"Cache<br/>hit?"}
    
    RemoveSim["Remove similar chunks<br/>from ring buffer"]
    BuildReq["Build JSON request<br/>with ring context"]
    
    LaunchJob["Launch async curl job<br/>jobstart/job_start"]
    
    PickChunks["Optional: pick chunks<br/>if cursor moved >32 lines"]
    
    OnResponse["s:fim_on_response()"]
    InsertCache["Insert all hashes<br/>into cache"]
    
    TryHint["s:fim_try_hint()"]
    CheckMode{"Insert<br/>mode?"}
    LookupCache["Lookup cache<br/>(with tolerance)"]
    
    Render["s:fim_render()"]
    ShowVirt["Display virtual text<br/>extmark/textprop"]
    SetupKeys["Setup accept keymaps"]
    
    Speculative["Launch speculative<br/>llama#fim() with prev"]
    
    UserAccept["User presses accept key"]
    FimAccept["llama#fim_accept()"]
    InsertText["Insert text at cursor"]
    MoveCursor["Move cursor"]
    FimHide["llama#fim_hide()"]
    
    UserTrigger --> FimInline
    FimInline --> CheckEnabled
    CheckEnabled -->|No| Return[Return '']
    CheckEnabled -->|Yes| Fim
    
    Fim --> CheckJob
    CheckJob -->|Yes| Debounce
    CheckJob -->|No| ExtractCtx
    
    ExtractCtx --> CheckSuffix
    CheckSuffix -->|No, auto| Return
    CheckSuffix -->|Yes| GenHashes
    
    GenHashes --> CheckCache
    CheckCache -->|Hit| Return
    CheckCache -->|Miss| RemoveSim
    
    RemoveSim --> BuildReq
    BuildReq --> LaunchJob
    LaunchJob --> PickChunks
    
    LaunchJob -.->|async callback| OnResponse
    OnResponse --> InsertCache
    OnResponse --> TryHint
    
    TryHint --> CheckMode
    CheckMode -->|No| Return
    CheckMode -->|Yes| LookupCache
    
    LookupCache --> Render
    Render --> ShowVirt
    ShowVirt --> SetupKeys
    SetupKeys --> Speculative
    
    UserAccept --> FimAccept
    FimAccept --> InsertText
    InsertText --> MoveCursor
    MoveCursor --> FimHide
```

**Sources:** [autoload/llama.vim:669-1313]()

---

## Instruction-Based Editing Functions

These functions implement natural language instruction-driven code editing.

### `llama#inst(l0, l1)`

**Purpose:** Initiates instruction-based editing workflow on a text range.

**Signature:**
```vim
function! llama#inst(l0, l1)
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `l0` | `Number` | Starting line number (1-indexed) |
| `l1` | `Number` | Ending line number (1-indexed) |

**Returns:** `void`

**Behavior:**
1. Builds initial messages with `llama#inst_build(l0, l1, '')`
2. Sends warm-up request with `n_predict=0` to cache context
3. Prompts user with `input('Instruction: ')`
4. Returns early if instruction is empty
5. Creates request state dictionary with unique ID
6. Highlights selected text range (Neovim only)
7. Displays processing status with `s:inst_update()`
8. Calls `llama#inst_send()` to start streaming request

**Usage:**
```vim
" From visual mode via :LlamaInstruct
:'<,'>LlamaInstruct

" Direct call
call llama#inst(10, 20)
```

**Sources:** [autoload/llama.vim:1356-1451]()

---

### `llama#inst_build(l0, l1, inst, inst_prev)`

**Purpose:** Constructs chat messages array for instruction requests.

**Signature:**
```vim
function! llama#inst_build(l0, l1, inst, inst_prev = [])
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `l0` | `Number` | Starting line number |
| `l1` | `Number` | Ending line number |
| `inst` | `String` | User instruction text |
| `inst_prev` | `List` (optional) | Previous message history for continuation |

**Returns:** `List` - Array of message dictionaries with `role` and `content` keys

**Message Structure:**
```vim
[
  {
    'role': 'system',
    'content': 'System prompt with context JSON'
  },
  {
    'role': 'user',
    'content': 'INSTRUCTION: <inst>'
  }
]
```

**Context Payload:**
- `CONTEXT`: Ring buffer chunks (from `s:ring_get_extra()`)
- `PREFIX`: Lines before selection
- `SELECTION`: Selected text lines
- `SUFFIX`: Lines after selection

**Usage:**
```vim
" Build initial messages
let messages = llama#inst_build(10, 20, 'Add error handling')

" Continue conversation
let messages = llama#inst_build(10, 20, 'Make it more robust', prev_messages)
```

**Sources:** [autoload/llama.vim:1319-1354]()

---

### `llama#inst_send(req_id, messages)`

**Purpose:** Sends streaming instruction request to llama.cpp server.

**Signature:**
```vim
function! llama#inst_send(req_id, messages)
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `req_id` | `Number` | Unique request identifier |
| `messages` | `List` | Chat messages array from `llama#inst_build()` |

**Returns:** `void`

**Request Parameters:**
- `stream`: `v:true` (enables Server-Sent Events)
- `cache_prompt`: `v:true` (enables context reuse)
- `min_p`: `0.1`
- `temperature`: `0.1`
- `samplers`: `["min_p", "temperature"]`

**Usage:**
```vim
" Send instruction request
call llama#inst_send(0, messages)
```

**Sources:** [autoload/llama.vim:1453-1505]()

---

### `llama#inst_update_pos(req)`

**Purpose:** Updates request line range after buffer modifications via extmark tracking.

**Signature:**
```vim
function! llama#inst_update_pos(req)
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `req` | `Dict` | Request state dictionary with `bufnr`, `range`, `extmark` keys |

**Returns:** `void` (modifies `req.range` in-place)

**Usage:**
```vim
" Update line positions (Neovim only)
call llama#inst_update_pos(l:req)
```

**Sources:** [autoload/llama.vim:1507-1524]()

---

### `llama#inst_accept()`

**Purpose:** Accepts the ready instruction result and replaces the original selection.

**Signature:**
```vim
function! llama#inst_accept()
```

**Parameters:** None

**Returns:** `void`

**Behavior:**
1. Gets current cursor line
2. Iterates through all active requests (`s:inst_reqs`)
3. Finds request where cursor is within range and status is `'ready'`
4. Updates position via `llama#inst_update_pos()`
5. Replaces original lines with result via `s:inst_callback()`
6. Removes request state and clears highlighting

**Usage:**
```vim
" Accept current instruction result
call llama#inst_accept()

" Or press configured keymap (default: <Tab>)
```

**Sources:** [autoload/llama.vim:1711-1727]()

---

### `llama#inst_cancel()`

**Purpose:** Cancels the active instruction request at cursor position.

**Signature:**
```vim
function! llama#inst_cancel()
```

**Parameters:** None

**Returns:** `void`

**Behavior:**
- Finds request where cursor is within range
- Calls `s:inst_remove()` to clean up state and stop job
- Does nothing if cursor not in any request range

**Usage:**
```vim
" Cancel instruction
call llama#inst_cancel()

" Or press configured keymap (default: <Esc>)
```

**Sources:** [autoload/llama.vim:1729-1738]()

---

### `llama#inst_rerun()`

**Purpose:** Re-runs the last instruction with the same prompt.

**Signature:**
```vim
function! llama#inst_rerun()
```

**Parameters:** None

**Returns:** `void`

**Behavior:**
1. Finds ready request at cursor position
2. Removes last assistant message from conversation history
3. Resets result, status, and token count
4. Updates UI to show processing state
5. Re-sends request with `llama#inst_send()`

**Usage:**
```vim
" Rerun last instruction
call llama#inst_rerun()

" Or press configured keymap (default: <leader>llr)
```

**Sources:** [autoload/llama.vim:1740-1760]()

---

### `llama#inst_continue()`

**Purpose:** Continues the conversation with a new instruction while maintaining context.

**Signature:**
```vim
function! llama#inst_continue()
```

**Parameters:** None

**Returns:** `void`

**Behavior:**
1. Finds ready request at cursor position
2. Prompts user with `input('Next instruction: ')`
3. Returns early if instruction is empty
4. Appends user message to existing conversation
5. Resets result and status
6. Sends continued conversation with `llama#inst_send()`

**Usage:**
```vim
" Continue with new instruction
call llama#inst_continue()

" Or press configured keymap (default: <leader>llc)
```

**Sources:** [autoload/llama.vim:1762-1789]()

---

## Instruction Function State Machine

```mermaid
stateDiagram-v2
    [*] --> SelectText
    
    SelectText --> PromptUser: :LlamaInstruct or<br/>llama#inst()
    
    PromptUser --> WarmUpCache: Send n_predict=0<br/>background request
    WarmUpCache --> GetInput: Display input() prompt
    
    GetInput --> Processing: User enters instruction<br/>llama#inst_build()
    GetInput --> [*]: User cancels (empty)
    
    Processing --> Generating: llama#inst_send()<br/>streaming job starts
    
    state Generating {
        [*] --> RecvTokens
        RecvTokens --> RecvTokens: s:inst_on_response()<br/>accumulate content
        RecvTokens --> [*]: Job exits<br/>s:inst_on_exit()
    }
    
    Generating --> Ready: Stream complete<br/>status = 'ready'
    
    state Ready {
        [*] --> AwaitAction
        
        AwaitAction --> Accept: <Tab><br/>llama#inst_accept()
        AwaitAction --> Cancel: <Esc><br/>llama#inst_cancel()
        AwaitAction --> Rerun: <leader>llr<br/>llama#inst_rerun()
        AwaitAction --> Continue: <leader>llc<br/>llama#inst_continue()
        
        Rerun --> Processing: Remove last message<br/>resend
        Continue --> PromptUser: Add to conversation<br/>get next instruction
    }
    
    Accept --> ReplaceText: s:inst_callback()<br/>delete + append lines
    ReplaceText --> Cleanup: s:inst_remove()
    Cleanup --> [*]
    
    Cancel --> Cleanup
```

**Sources:** [autoload/llama.vim:1319-1789]()

---

## Debug Functions

These functions provide logging and diagnostic capabilities.

### `llama#debug_log(msg, ...)`

**Purpose:** Logs a message to the debug pane (delegates to `llama_debug#log()`).

**Signature:**
```vim
function! llama#debug_log(msg, ...) abort
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `msg` | `String` | Primary log message |
| `...` | `Any` (optional) | Additional details (list, string, or any type) |

**Returns:** `void`

**Usage:**
```vim
" Simple log
call llama#debug_log('FIM request started')

" Log with details
call llama#debug_log('Response received', response_data)

" Log with list of lines
call llama#debug_log('Context', ['line 1', 'line 2', 'line 3'])
```

**Sources:** [autoload/llama.vim:1795-1797]()

---

### `llama#debug_toggle()`

**Purpose:** Toggles visibility of the debug pane (delegates to `llama_debug#toggle()`).

**Signature:**
```vim
function! llama#debug_toggle() abort
```

**Parameters:** None

**Returns:** `void`

**Usage:**
```vim
" Toggle debug pane
call llama#debug_toggle()

" Or use command
:LlamaDebugToggle

" Or press configured keymap (default: <leader>lld)
```

**Sources:** [autoload/llama.vim:1799-1801]()

---

### `llama#debug_clear()`

**Purpose:** Clears all debug log entries (delegates to `llama_debug#clear()`).

**Signature:**
```vim
function! llama#debug_clear() abort
```

**Parameters:** None

**Returns:** `void`

**Usage:**
```vim
" Clear debug logs
call llama#debug_clear()

" Or use command
:LlamaDebugClear
```

**Sources:** [autoload/llama.vim:1803-1805]()

---

### `llama_debug#log(msg, ...)`

**Purpose:** Implementation of debug logging with timestamped fold markers.

**Signature:**
```vim
function! llama_debug#log(msg, ...) abort
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `msg` | `String` | Primary message |
| `...` | `Any` (optional) | Details (converted to list if not already) |

**Returns:** `void`

**Log Format:**
```
HH:MM:SS | message | detail_line_1 {{{
detail_line_2
detail_line_3
}}}
```

**Behavior:**
- Adds timestamp in `HH:MM:SS` format
- Creates foldable blocks with `{{{` and `}}}` markers
- Inserts newest logs at top (reverse chronological)
- Enforces `max_lines` limit (default: 1024)
- Schedules deferred flush with 50ms timer

**Sources:** [autoload/llama_debug.vim:73-104]()

---

### `llama_debug#toggle()`

**Purpose:** Toggles debug pane window visibility.

**Signature:**
```vim
function! llama_debug#toggle() abort
```

**Parameters:** None

**Returns:** `void`

**Behavior:**
- If pane visible: closes window via `bufwinnr()`
- If pane hidden: opens bottom split with `botright sbuffer`
- Creates new scratch buffer if none exists
- Schedules flush to update contents

**Sources:** [autoload/llama_debug.vim:106-123]()

---

### `llama_debug#clear()`

**Purpose:** Clears all log entries from memory and buffer.

**Signature:**
```vim
function! llama_debug#clear() abort
```

**Parameters:** None

**Returns:** `void`

**Sources:** [autoload/llama_debug.vim:125-132]()

---

### `llama_debug#setup()`

**Purpose:** Initializes debug subsystem and registers commands.

**Signature:**
```vim
function! llama_debug#setup() abort
```

**Parameters:** None

**Returns:** `void`

**Commands Registered:**
- `:LlamaDebugClear` - Calls `llama_debug#clear()`
- `:LlamaDebugToggle` - Calls `llama_debug#toggle()`

**Sources:** [autoload/llama_debug.vim:134-139]()

---

## Debug Pane Architecture

```mermaid
graph TB
    subgraph "Logging Interface"
        UserLog["llama#debug_log()"]
        ImplLog["llama_debug#log()"]
    end
    
    subgraph "Debug State (s:debug)"
        Bufnr["bufnr: -1"]
        LogList["log: []"]
        MaxLines["max_lines: 1024"]
        FlushTimer["flush: -1"]
        DirtyFlag["dirty: 1"]
    end
    
    subgraph "Buffer Management"
        EnsureBuf["s:ensure_buf()"]
        CreateBuf["Create scratch buffer<br/>[llama.vim-debug]"]
        SetOpts["setlocal buftype=nofile<br/>nomodifiable<br/>foldmethod=marker"]
    end
    
    subgraph "Deferred Flush"
        FlushSched["s:flush_sched()"]
        CheckTimer{"Timer<br/>pending?"}
        StartTimer["timer_start(50ms)"]
        FlushImpl["s:flush()"]
        FlattenLog["Flatten log blocks"]
        WriteBuffer["setbufline()"]
    end
    
    subgraph "Display"
        Toggle["llama_debug#toggle()"]
        CheckVisible{"Pane<br/>visible?"}
        CloseWin["Close window"]
        OpenSplit["botright sbuffer"]
    end
    
    UserLog --> ImplLog
    
    ImplLog --> AddTS["Add timestamp"]
    AddTS --> FormatFold["Format with {{{ }}}"]
    FormatFold --> InsertTop["Insert at log[0]"]
    InsertTop --> TrimOld["Trim if > max_lines"]
    TrimOld --> SetDirty["dirty = 1"]
    SetDirty --> FlushSched
    
    FlushSched --> CheckTimer
    CheckTimer -->|No| StartTimer
    CheckTimer -->|Yes| Return[Return]
    StartTimer --> FlushImpl
    
    FlushImpl --> FlattenLog
    FlattenLog --> WriteBuffer
    
    Toggle --> CheckVisible
    CheckVisible -->|Yes| CloseWin
    CheckVisible -->|No| OpenSplit
    OpenSplit --> EnsureBuf
    EnsureBuf --> CreateBuf
    CreateBuf --> SetOpts
```

**Sources:** [autoload/llama_debug.vim:1-140]()

---

## Common Usage Patterns

### Pattern 1: Manual FIM Trigger in Insert Mode

```vim
" Setup in init.vim or init.lua
let g:llama_config = {
    \ 'keymap_fim_trigger': '<C-Space>',
    \ 'auto_fim': v:false
    \ }

" While editing:
" 1. Press <C-Space> in insert mode
" 2. Wait for suggestion to appear
" 3. Press <Tab> to accept full suggestion
" 4. Or press <S-Tab> to accept first line only
```

### Pattern 2: Instruction-Based Refactoring

```vim
" 1. Select function in visual mode
" 2. Press <leader>lli (or :LlamaInstruct)
" 3. Type: "Add error handling for nil inputs"
" 4. Wait for generation (status shows: proc → gen → ready)
" 5. Press <Tab> to accept
" 6. Or press <leader>llc to continue: "Also add logging"
```

### Pattern 3: Debug Workflow Inspection

```vim
" Enable debug pane
:LlamaDebugToggle

" Trigger FIM request
" (observe request/response in debug pane)

" View detailed fold
zc  " close fold
zo  " open fold

" Clear logs
:LlamaDebugClear
```

### Pattern 4: Programmatic FIM from Custom Keymap

```vim
" Custom keymap that always bypasses cache
nnoremap <silent> <leader>F :call llama#fim(-1, -1, v:false, [], v:false)<CR>

" Custom keymap for word-by-word acceptance
inoremap <expr> <C-W> llama#is_fim_hint_shown() 
    \ ? "\<C-O>:call llama#fim_accept('word')\<CR>" 
    \ : "\<C-W>"
```

---

## Function Quick Reference Table

| Function | Purpose | Parameters | Returns |
|----------|---------|------------|---------|
| `llama#init()` | Initialize plugin | None | `void` |
| `llama#setup()` | Register commands | None | `void` |
| `llama#enable()` | Activate plugin | None | `void` |
| `llama#disable()` | Deactivate plugin | None | `void` |
| `llama#toggle()` | Toggle plugin state | None | `void` |
| `llama#toggle_auto_fim()` | Toggle auto FIM | None | `void` |
| `llama#fim()` | Trigger FIM completion | `pos_x, pos_y, is_auto, prev, use_cache` | `void` |
| `llama#fim_inline()` | FIM for expr mapping | `is_auto, use_cache` | `String` |
| `llama#fim_accept()` | Accept suggestion | `accept_type` ('full'/'line'/'word') | `void` |
| `llama#fim_hide()` | Hide suggestion | None | `void` |
| `llama#is_fim_hint_shown()` | Check if visible | None | `Boolean` |
| `llama#inst()` | Start instruction | `l0, l1` | `void` |
| `llama#inst_build()` | Build messages | `l0, l1, inst, inst_prev` | `List` |
| `llama#inst_send()` | Send request | `req_id, messages` | `void` |
| `llama#inst_accept()` | Accept result | None | `void` |
| `llama#inst_cancel()` | Cancel request | None | `void` |
| `llama#inst_rerun()` | Rerun instruction | None | `void` |
| `llama#inst_continue()` | Continue conversation | None | `void` |
| `llama#debug_log()` | Log message | `msg, ...` | `void` |
| `llama#debug_toggle()` | Toggle debug pane | None | `void` |
| `llama#debug_clear()` | Clear logs | None | `void` |

**Sources:** [autoload/llama.vim:1-1808](), [autoload/llama_debug.vim:1-140]()

---

## Internal vs Public Functions

```mermaid
graph LR
    subgraph "Public API (llama#)"
        PubInit["llama#init"]
        PubFim["llama#fim"]
        PubInst["llama#inst"]
        PubDebug["llama#debug_*"]
    end
    
    subgraph "Private Helpers (s:)"
        FimCtx["s:fim_ctx_local"]
        FimRender["s:fim_render"]
        FimOnResp["s:fim_on_response"]
        
        InstUpdate["s:inst_update"]
        InstOnResp["s:inst_on_response"]
        InstCallback["s:inst_callback"]
        
        RingUpdate["s:ring_update"]
        RingGetExtra["s:ring_get_extra"]
        PickChunk["s:pick_chunk"]
        
        CacheGet["s:cache_get"]
        CacheInsert["s:cache_insert"]
        
        ChunkSim["s:chunk_sim"]
        GetIndent["s:get_indent"]
        Rand["s:rand"]
    end
    
    subgraph "Debug Implementation (llama_debug#)"
        DebugLog["llama_debug#log"]
        DebugFlush["s:flush"]
        DebugEnsure["s:ensure_buf"]
    end
    
    PubInit --> RingUpdate
    PubInit --> DebugLog
    
    PubFim --> FimCtx
    PubFim --> CacheGet
    PubFim --> PickChunk
    FimOnResp --> FimRender
    FimOnResp --> CacheInsert
    
    PubInst --> InstUpdate
    PubInst --> InstCallback
    InstOnResp --> InstUpdate
    
    RingUpdate --> RingGetExtra
    RingUpdate --> PickChunk
    PickChunk --> ChunkSim
    
    PubDebug --> DebugLog
    DebugLog --> DebugFlush
    DebugFlush --> DebugEnsure
```

**Notes:**
- All `s:` prefixed functions are script-local (private)
- Only `llama#` and `llama_debug#` functions are part of the public API
- Private functions should not be called directly by users or other plugins
- Internal functions may change without notice in future versions

**Sources:** [autoload/llama.vim:1-1808](), [autoload/llama_debug.vim:1-140]()