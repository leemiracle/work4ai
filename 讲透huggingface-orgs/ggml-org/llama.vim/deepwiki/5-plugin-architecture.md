<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.vim · page 5 Plugin Architecture · fetched 2026-11-18 -->

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoload/llama.vim](autoload/llama.vim)
- [plugin/llama.vim](plugin/llama.vim)

</details>



This document provides technical documentation of llama.vim's internal architecture, subsystem design patterns, and code organization. It is intended for developers and advanced users who need to understand the plugin's implementation details.

For practical usage information, see [User Guide](#4). For details on specific initialization steps, see [Initialization Process](#5.1). For event handling mechanisms, see [Event Handling](#5.2). For rendering implementation, see [UI Rendering](#5.3). For debug infrastructure, see [Debug System](#5.4).

---

## File Organization

The plugin follows Vim's standard autoload pattern for lazy loading and namespace management.

| File Path | Lines | Purpose |
|-----------|-------|---------|
| `plugin/llama.vim` | 2 | Entry point; triggers initialization on Vim startup |
| `autoload/llama.vim` | 1810 | Core plugin logic; loaded on first function call |
| `autoload/llama_debug.vim` | - | Debug subsystem; isolated from main plugin |

**Loading Mechanism:**

```mermaid
graph TB
    VimStart["Vim/Neovim Startup"]
    PluginLoad["plugin/llama.vim<br/>Sourced immediately"]
    InitCall["call llama#init()"]
    AutoloadTrigger["Vim autoload mechanism<br/>triggered by # in name"]
    CoreLoad["autoload/llama.vim<br/>Loaded on demand"]
    SetupExec["llama#init() executes<br/>Plugin initialization"]
    
    VimStart --> PluginLoad
    PluginLoad --> InitCall
    InitCall --> AutoloadTrigger
    AutoloadTrigger --> CoreLoad
    CoreLoad --> SetupExec
```

The entry point at [plugin/llama.vim:1]() contains only a single call to `llama#init()`. The `#` character in the function name triggers Vim's autoload mechanism, causing [autoload/llama.vim]() to be sourced. This lazy-loading pattern ensures the plugin doesn't slow down Vim startup.

**Sources:** [plugin/llama.vim:1](), [autoload/llama.vim:259-310]()

---

## Layered Architecture

The plugin implements a four-layer architecture separating concerns between initialization, processing, support services, and external interfaces.

```mermaid
graph TB
    subgraph Layer1["Entry Layer"]
        PluginFile["plugin/llama.vim"]
        LlamaInit["llama#init()"]
    end
    
    subgraph Layer2["Core Processing Layer<br/>autoload/llama.vim"]
        subgraph FIM["FIM Subsystem"]
            FimMain["llama#fim()"]
            FimCtxLocal["s:fim_ctx_local()"]
            FimRender["s:fim_render()"]
            FimOnResponse["s:fim_on_response()"]
            FimAccept["llama#fim_accept()"]
            FimHide["llama#fim_hide()"]
        end
        
        subgraph Inst["Instruction Subsystem"]
            InstMain["llama#inst()"]
            InstBuild["llama#inst_build()"]
            InstSend["llama#inst_send()"]
            InstOnResponse["s:inst_on_response()"]
            InstAccept["llama#inst_accept()"]
            InstCancel["llama#inst_cancel()"]
        end
        
        subgraph Shared["Shared Infrastructure"]
            RingUpdate["s:ring_update()"]
            PickChunk["s:pick_chunk()"]
            RingGetExtra["s:ring_get_extra()"]
            CacheGet["s:cache_get()"]
            CacheInsert["s:cache_insert()"]
            ChunkSim["s:chunk_sim()"]
        end
    end
    
    subgraph Layer3["Support Layer"]
        DebugLog["llama#debug_log()"]
        DebugModule["autoload/llama_debug.vim"]
    end
    
    subgraph Layer4["External Interface Layer"]
        VimAutocmd["Vim Autocmds<br/>CursorMovedI, TextYankPost, etc."]
        VimJobs["Job API<br/>jobstart/job_start"]
        VimDisplay["Display API<br/>nvim_buf_set_extmark/prop_add"]
        CurlHTTP["curl HTTP client"]
    end
    
    PluginFile --> LlamaInit
    LlamaInit --> FimMain
    LlamaInit --> InstMain
    LlamaInit --> RingUpdate
    
    FimMain --> FimCtxLocal
    FimMain --> CacheGet
    FimMain --> PickChunk
    FimCtxLocal --> RingGetExtra
    FimOnResponse --> CacheInsert
    FimOnResponse --> FimRender
    FimRender --> VimDisplay
    
    InstMain --> InstBuild
    InstBuild --> RingGetExtra
    InstSend --> VimJobs
    
    RingUpdate --> PickChunk
    PickChunk --> ChunkSim
    
    FimMain -.->|logging| DebugLog
    InstMain -.->|logging| DebugLog
    DebugLog --> DebugModule
    
    VimAutocmd -.->|triggers| FimMain
    VimJobs --> CurlHTTP
```

**Layer Responsibilities:**

1. **Entry Layer**: Minimal bootstrap code. [plugin/llama.vim:1]() calls `llama#init()` which delegates to Layer 2.

2. **Core Processing Layer**: Contains all business logic split into three components:
   - **FIM Subsystem**: Handles Fill-in-Middle completions with functions like `llama#fim()`, `s:fim_ctx_local()`, `s:fim_render()`
   - **Instruction Subsystem**: Manages natural language editing with `llama#inst()`, `llama#inst_build()`, `llama#inst_send()`
   - **Shared Infrastructure**: Ring buffer (`s:ring_update()`, `s:pick_chunk()`) and cache (`s:cache_get()`, `s:cache_insert()`) used by both subsystems

3. **Support Layer**: Debug system operates independently via `llama#debug_log()` wrapper function and separate `autoload/llama_debug.vim` module

4. **External Interface Layer**: Abstracts Vim/Neovim differences and external communication through job APIs, display APIs, and HTTP via curl

**Sources:** [autoload/llama.vim:259-310](), [autoload/llama.vim:339-380](), [autoload/llama.vim:688-878](), [autoload/llama.vim:1319-1789]()

---

## Core Subsystems: Function Mapping

The two primary operational modes map to distinct sets of functions within the core processing layer.

**FIM Completion Flow:**

```mermaid
graph LR
    Trigger["CursorMovedI event<br/>or manual trigger"]
    FimInline["llama#fim_inline()"]
    FimMain["llama#fim(pos_x, pos_y,<br/>is_auto, prev, use_cache)"]
    CtxLocal["s:fim_ctx_local(pos_x,<br/>pos_y, prev)"]
    CacheGet["s:cache_get(hash)"]
    HttpReq["curl POST to<br/>endpoint_fim"]
    FimOnResp["s:fim_on_response(hashes,<br/>job_id, data, event)"]
    CacheInsert["s:cache_insert(key, value)"]
    FimTryHint["s:fim_try_hint(pos_x, pos_y)"]
    FimRender["s:fim_render(pos_x,<br/>pos_y, data)"]
    Accept["llama#fim_accept(accept_type)"]
    Hide["llama#fim_hide()"]
    
    Trigger --> FimInline
    FimInline --> FimMain
    FimMain --> CtxLocal
    FimMain --> CacheGet
    CacheGet -->|miss| HttpReq
    HttpReq --> FimOnResp
    FimOnResp --> CacheInsert
    FimOnResp --> FimTryHint
    FimTryHint --> FimRender
    FimRender --> Accept
    Accept --> Hide
```

**Instruction Editing Flow:**

```mermaid
graph LR
    Trigger[":LlamaInstruct command"]
    InstMain["llama#inst(l0, l1)"]
    InstBuild["llama#inst_build(l0, l1,<br/>inst, inst_prev)"]
    InstSend["llama#inst_send(req_id,<br/>messages)"]
    InstUpdate["s:inst_update(id, status)"]
    InstOnResp["s:inst_on_response(id,<br/>job_id, data, event)"]
    InstOnExit["s:inst_on_exit(id,<br/>job_id, exit_code, event)"]
    InstAccept["llama#inst_accept()"]
    InstCallback["s:inst_callback(bufnr,<br/>l0, l1, result)"]
    InstRemove["s:inst_remove(id)"]
    
    Trigger --> InstMain
    InstMain --> InstBuild
    InstMain --> InstSend
    InstSend --> InstUpdate
    InstUpdate -->|streaming| InstOnResp
    InstOnResp --> InstUpdate
    InstOnExit --> InstAccept
    InstAccept --> InstCallback
    InstCallback --> InstRemove
```

**Key Function Signatures:**

| Function | Parameters | Purpose |
|----------|------------|---------|
| `llama#fim(pos_x, pos_y, is_auto, prev, use_cache)` | Position, auto flag, previous completion, cache flag | Main FIM entry point |
| `s:fim_ctx_local(pos_x, pos_y, prev)` | Position, previous completion | Extract local context prefix/middle/suffix |
| `s:fim_render(pos_x, pos_y, data)` | Position, response data | Display virtual text suggestion |
| `llama#inst_build(l0, l1, inst, inst_prev)` | Line range, instruction, previous messages | Build chat completion request |
| `llama#inst_send(req_id, messages)` | Request ID, message array | Send streaming HTTP request |
| `s:inst_on_response(id, job_id, data, event)` | Request ID, job ID, response data | Process streaming chunks |

**Sources:** [autoload/llama.vim:688-878](), [autoload/llama.vim:1319-1789](), [autoload/llama.vim:594-666](), [autoload/llama.vim:1007-1233]()

---

## State Management

The plugin maintains state through script-local and global variables with clear ownership boundaries.

**State Variable Architecture:**

```mermaid
graph TB
    subgraph Global["Global Scope (g:)"]
        LlamaConfig["g:llama_config<br/>Configuration dictionary"]
        CacheData["g:cache_data<br/>LRU cache storage"]
        CacheLRU["g:cache_lru_order<br/>LRU access order"]
    end
    
    subgraph ScriptLocal["Script-Local Scope (s:)"]
        subgraph PluginState["Plugin State"]
            Enabled["s:llama_enabled<br/>v:true/v:false"]
            DefaultConfig["s:default_config<br/>Default values"]
        end
        
        subgraph FIMState["FIM State"]
            FimData["s:fim_data<br/>{pos_x, pos_y, line_cur,<br/>can_accept, content}"]
            FimHintShown["s:fim_hint_shown<br/>v:true/v:false"]
            CurrentJobFim["s:current_job_fim<br/>Job handle or v:null"]
            TimerFim["s:timer_fim<br/>Timer ID or -1"]
            TLastMove["s:t_last_move<br/>reltime() result"]
        end
        
        subgraph RingState["Ring Buffer State"]
            RingChunks["s:ring_chunks[]<br/>{data, str, time, filename}"]
            RingQueued["s:ring_queued[]<br/>Chunks awaiting processing"]
            RingNEvict["s:ring_n_evict<br/>Eviction counter"]
        end
        
        subgraph InstState["Instruction State"]
            InstReqs["s:inst_reqs{}<br/>req_id → request state"]
            InstReqId["s:inst_req_id<br/>Next request ID"]
        end
        
        subgraph DisplayState["Display State"]
            GhostTextNvim["s:ghost_text_nvim<br/>Neovim capability flag"]
            GhostTextVim["s:ghost_text_vim<br/>Vim capability flag"]
            HlgroupHint["s:hlgroup_hint<br/>'llama_hl_fim_hint'"]
            HlgroupInfo["s:hlgroup_info<br/>'llama_hl_fim_info'"]
        end
    end
    
    LlamaConfig -.->|read by| FIMState
    LlamaConfig -.->|read by| RingState
    LlamaConfig -.->|read by| InstState
    
    DefaultConfig -->|merged into| LlamaConfig
    
    FimData -->|used by| FimHintShown
    RingChunks -->|fed by| RingQueued
    InstReqs -->|indexed by| InstReqId
```

**State Lifecycle:**

1. **Initialization** ([autoload/llama.vim:259-310]()):
   - `s:default_config` merged with user's `g:llama_config`
   - State variables initialized with default values
   - Capability flags (`s:ghost_text_nvim`, `s:ghost_text_vim`) detected

2. **Runtime Updates**:
   - **FIM State**: Updated on every cursor movement and completion
   - **Ring Buffer**: Continuously updated by `s:ring_update()` timer
   - **Cache**: Updated on every FIM response via `s:cache_insert()`
   - **Instruction State**: Per-request state tracked in `s:inst_reqs` dictionary

3. **State Reset**:
   - `llama#disable()` clears autocmds and unmaps keys
   - `llama#fim_hide()` resets `s:fim_hint_shown` and display state
   - `s:inst_remove()` deletes request from `s:inst_reqs`

**Sources:** [autoload/llama.vim:127-133](), [autoload/llama.vim:271-290](), [autoload/llama.vim:1417-1429]()

---

## Configuration Architecture

Configuration merging follows a three-tier precedence system with backward compatibility support.

**Configuration Flow:**

```mermaid
graph TB
    UserVimrc["User .vimrc or init.lua"]
    UserDict["User-defined<br/>g:llama_config<br/>(partial)"]
    DeprecatedKeys["Deprecated key<br/>renaming logic"]
    DefaultDict["s:default_config<br/>(complete defaults)"]
    MergedConfig["g:llama_config<br/>(final merged)"]
    RuntimeAccess["Runtime access by<br/>subsystems"]
    
    UserVimrc -->|sets partial| UserDict
    UserDict --> DeprecatedKeys
    DeprecatedKeys -->|rename old keys| UserDict
    DefaultDict -->|extendnew()| MergedConfig
    UserDict -->|extendnew()| MergedConfig
    MergedConfig --> RuntimeAccess
    
    subgraph Categories["Configuration Categories"]
        Endpoints["endpoint_fim<br/>endpoint_inst"]
        ModelParams["n_predict, n_prefix,<br/>n_suffix, stop_strings"]
        Behavior["auto_fim, show_info,<br/>max_line_suffix"]
        RingParams["ring_n_chunks,<br/>ring_chunk_size,<br/>ring_update_ms"]
        Keymaps["keymap_fim_trigger,<br/>keymap_inst_accept, etc."]
    end
    
    RuntimeAccess --> Categories
```

**Configuration Implementation Details:**

At [autoload/llama.vim:65-96](), `s:default_config` defines all configuration keys with sensible defaults:

```
endpoint_fim: 'http://127.0.0.1:8012/infill'
n_predict: 128
ring_n_chunks: 16
keymap_fim_trigger: "<leader>llf"
```

At [autoload/llama.vim:101-123](), deprecated keys are renamed with warnings:

```
'endpoint' → 'endpoint_fim'
'model' → 'model_fim'
'keymap_trigger' → 'keymap_fim_trigger'
```

At [autoload/llama.vim:125](), `extendnew()` merges user config over defaults with `'force'` mode, ensuring user values always take precedence.

**Configuration Access Patterns:**

All subsystems read from the final merged `g:llama_config`:

| Configuration Key | Accessed By | Purpose |
|-------------------|-------------|---------|
| `endpoint_fim` | `llama#fim()` | FIM server URL |
| `endpoint_inst` | `llama#inst_send()` | Instruction server URL |
| `n_prefix` | `s:fim_ctx_local()` | Context window size |
| `ring_n_chunks` | `s:ring_update()` | Ring buffer capacity |
| `keymap_fim_trigger` | `llama#enable()` | Key mapping setup |
| `auto_fim` | `llama#setup_autocmds()` | Auto-completion toggle |

**Sources:** [autoload/llama.vim:65-126](), [autoload/llama.vim:312-337]()

---

## Shared Infrastructure

The ring buffer and cache systems provide context management and performance optimization for both FIM and instruction modes.

**Ring Buffer Implementation:**

```mermaid
graph TB
    subgraph Sources["Collection Sources"]
        YankEvent["TextYankPost<br/>autocmd"]
        BufEnter["BufEnter<br/>autocmd"]
        BufLeave["BufLeave<br/>autocmd"]
        BufWrite["BufWritePost<br/>autocmd"]
        FimLocal["llama#fim()<br/>local context"]
    end
    
    subgraph Processing["Processing Pipeline"]
        PickChunk["s:pick_chunk(text,<br/>no_mod, do_evict)"]
        ChunkSim["s:chunk_sim(c0, c1)<br/>Jaccard similarity"]
        RingQueued["s:ring_queued[]<br/>Max 16 chunks"]
    end
    
    subgraph Storage["Ring Buffer Storage"]
        RingChunks["s:ring_chunks[]<br/>Capacity: ring_n_chunks"]
        FIFO["FIFO eviction<br/>remove(0)"]
    end
    
    subgraph BackgroundProc["Background Processing"]
        RingUpdate["s:ring_update()<br/>Timer: ring_update_ms"]
        WarmRequest["POST with n_predict=0<br/>cache_prompt=true"]
    end
    
    subgraph Consumption["Consumption"]
        RingGetExtra["s:ring_get_extra()"]
        FimRequest["llama#fim()<br/>input_extra"]
        InstRequest["llama#inst_build()<br/>CONTEXT"]
    end
    
    YankEvent --> PickChunk
    BufEnter --> PickChunk
    BufLeave --> PickChunk
    BufWrite --> PickChunk
    FimLocal --> PickChunk
    
    PickChunk --> ChunkSim
    ChunkSim -->|similarity > 0.9| Discard["Discard"]
    ChunkSim -->|unique| RingQueued
    
    RingQueued --> RingUpdate
    RingUpdate -->|move first| RingChunks
    RingUpdate --> WarmRequest
    
    RingChunks -->|at capacity| FIFO
    
    RingChunks --> RingGetExtra
    RingGetExtra --> FimRequest
    RingGetExtra --> InstRequest
```

**Cache Implementation:**

At [autoload/llama.vim:129-165](), the LRU cache uses two data structures:

- `g:cache_data{}`: Dictionary mapping hash keys to raw JSON responses
- `g:cache_lru_order[]`: Array maintaining access order for eviction

**Cache Operations:**

| Function | Implementation | Complexity |
|----------|----------------|------------|
| `s:cache_insert(key, value)` | Add to dict, update LRU, evict if full | O(n) for eviction check |
| `s:cache_get(key)` | Dict lookup, move key to end of LRU | O(n) for filter operation |
| Eviction | Remove first key from `g:cache_lru_order` | O(1) for removal |

**Multi-Hash Generation:**

At [autoload/llama.vim:738-750](), FIM generates multiple hashes for scroll tolerance:

```
hash[0] = sha256(prefix + middle + 'Î' + suffix)
hash[1] = sha256(prefix_trim[1] + middle + 'Î' + suffix)
hash[2] = sha256(prefix_trim[2] + middle + 'Î' + suffix)
hash[3] = sha256(prefix_trim[3] + middle + 'Î' + suffix)
```

This allows cache hits when the user scrolls down slightly from where the original completion was generated.

**Sources:** [autoload/llama.vim:129-165](), [autoload/llama.vim:416-496](), [autoload/llama.vim:498-510](), [autoload/llama.vim:514-585](), [autoload/llama.vim:738-750]()

---

## Vim/Neovim Compatibility Layer

The plugin abstracts differences between Vim and Neovim through capability detection and conditional execution.

**Capability Detection:**

```mermaid
graph TB
    InitStart["llama#init()"]
    CheckNvim["exists('*nvim_buf_get_mark')"]
    CheckVim["has('textprop')"]
    SetNvimFlag["s:ghost_text_nvim = v:true"]
    SetVimFlag["s:ghost_text_vim = v:true"]
    SetupPropTypes["prop_type_add() for<br/>hint and info"]
    
    InitStart --> CheckNvim
    CheckNvim -->|true| SetNvimFlag
    CheckNvim -->|false| CheckVim
    CheckVim -->|true| SetVimFlag
    SetVimFlag --> SetupPropTypes
```

At [autoload/llama.vim:289-305](), capabilities are detected once during initialization and stored in script-local flags.

**API Abstraction Points:**

| Operation | Neovim API | Vim API | Abstraction Pattern |
|-----------|-----------|---------|---------------------|
| **Display virtual text** | `nvim_buf_set_extmark()` | `prop_add()` | Conditional blocks with `if s:ghost_text_nvim` |
| **Clear virtual text** | `nvim_buf_clear_namespace()` | `prop_remove()` | Same conditional pattern |
| **Async jobs** | `jobstart()` | `job_start()` | Different function calls with similar callbacks |
| **Send data to job** | `chansend()` + `chanclose()` | `ch_sendraw()` + `ch_close_in()` | Different channel APIs |

**Virtual Text Rendering Example:**

At [autoload/llama.vim:1178-1211](), `s:fim_render()` uses branching:

```
if s:ghost_text_nvim
    call nvim_buf_set_extmark(bufnr, id_vt_fim, pos_y - 1, pos_x, {...})
elseif s:ghost_text_vim
    call prop_add(pos_y, pos_x + 1, {'type': s:hlgroup_hint, ...})
endif
```

**Job API Example:**

At [autoload/llama.vim:842-859](), FIM request handling differs:

```
if s:ghost_text_nvim
    let s:current_job_fim = jobstart(curl_command, {
        \ 'on_stdout': function('s:fim_on_response'),
        \ 'stdout_buffered': v:true
        \ })
    call chansend(s:current_job_fim, request_json)
    call chanclose(s:current_job_fim, 'stdin')
elseif s:ghost_text_vim
    let s:current_job_fim = job_start(curl_command, {
        \ 'out_cb': function('s:fim_on_response')
        \ })
    let channel = job_getchannel(s:current_job_fim)
    call ch_sendraw(channel, request_json)
    call ch_close_in(channel)
endif
```

The callback functions handle response data format differences internally at [autoload/llama.vim:881-886]():

```
if s:ghost_text_nvim
    let l:raw = join(a:data, "\n")  " Neovim sends array
elseif s:ghost_text_vim
    let l:raw = a:data              " Vim sends string
endif
```

**Sources:** [autoload/llama.vim:289-305](), [autoload/llama.vim:1145-1211](), [autoload/llama.vim:842-859](), [autoload/llama.vim:881-918]()

---

## Inter-Subsystem Communication

Subsystems communicate through function calls, shared state variables, and event-driven autocmds.

**Communication Patterns:**

```mermaid
graph TB
    subgraph AutocmdLayer["Event Layer"]
        CursorMoved["CursorMovedI<br/>autocmd"]
        TextYank["TextYankPost<br/>autocmd"]
        BufEvents["BufEnter/Leave/Write<br/>autocmds"]
    end
    
    subgraph FIMSub["FIM Subsystem"]
        FimMain["llama#fim()"]
        FimRender["s:fim_render()"]
    end
    
    subgraph InstSub["Instruction Subsystem"]
        InstMain["llama#inst()"]
        InstBuild["llama#inst_build()"]
    end
    
    subgraph SharedInfra["Shared Infrastructure"]
        RingUpdate["s:ring_update()"]
        PickChunk["s:pick_chunk()"]
        RingGetExtra["s:ring_get_extra()"]
        CacheGet["s:cache_get()"]
        CacheInsert["s:cache_insert()"]
    end
    
    subgraph StateVars["Shared State"]
        RingChunks["s:ring_chunks[]"]
        CacheData["g:cache_data{}"]
        LlamaConfig["g:llama_config"]
    end
    
    CursorMoved -->|triggers| FimMain
    TextYank -->|triggers| PickChunk
    BufEvents -->|triggers| PickChunk
    
    FimMain -->|calls| CacheGet
    FimMain -->|calls| RingGetExtra
    FimRender -->|calls| CacheInsert
    
    InstBuild -->|calls| RingGetExtra
    
    RingUpdate -->|calls| PickChunk
    PickChunk -->|modifies| RingChunks
    RingGetExtra -->|reads| RingChunks
    
    CacheGet -->|reads| CacheData
    CacheInsert -->|modifies| CacheData
    
    FimMain -->|reads| LlamaConfig
    InstMain -->|reads| LlamaConfig
    RingUpdate -->|reads| LlamaConfig
```

**Communication Mechanisms:**

1. **Direct Function Calls**: Subsystems call shared infrastructure functions (`s:cache_get()`, `s:ring_get_extra()`)

2. **Shared State Access**: All subsystems read `g:llama_config`; FIM and Ring Buffer share `s:ring_chunks`

3. **Event-Driven**: Autocmds trigger subsystem entry points ([autoload/llama.vim:312-336]())

4. **Callback Registration**: Async jobs register callbacks that update state and trigger rendering

**Independence Guarantees:**

- FIM and Instruction subsystems do not directly call each other
- Debug system accessed only through wrapper functions at [autoload/llama.vim:1795-1809]()
- Ring buffer updates independently on timer, not blocking either subsystem
- Cache is write-through; no synchronization needed

**Sources:** [autoload/llama.vim:312-336](), [autoload/llama.vim:688-878](), [autoload/llama.vim:1319-1789](), [autoload/llama.vim:1795-1809]()

---

## Summary

The llama.vim architecture demonstrates clean separation of concerns through:

- **Layered Design**: Entry → Core Processing → Support → External Interfaces
- **Subsystem Isolation**: FIM and Instruction operate independently, sharing only infrastructure
- **State Encapsulation**: Script-local variables prevent namespace pollution; globals limited to config and cache
- **Configuration Flexibility**: Three-tier merging with backward compatibility
- **Cross-Platform Abstraction**: Single codebase supporting both Vim and Neovim through runtime detection

The 1810-line [autoload/llama.vim]() file contains all core logic, with clear function naming conventions (`llama#` for public, `s:` for private) and subsystem boundaries enforced through function prefixes (`fim_`, `inst_`, `ring_`, `cache_`).

---

