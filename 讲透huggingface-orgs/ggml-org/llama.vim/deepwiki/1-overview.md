<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.vim · page 1 Overview · fetched 2026-11-18 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autoload/llama.vim](autoload/llama.vim)
- [doc/llama.txt](doc/llama.txt)

</details>



## Purpose and Scope

This page provides a high-level introduction to the llama.vim plugin architecture, its operational modes, and key subsystems. llama.vim is a lightweight Vim/Neovim plugin that provides LLM-powered code completion and editing capabilities through integration with a llama.cpp server.

For detailed installation instructions and server setup, see [Installation and Setup](#2). For in-depth technical documentation on specific subsystems, see [Core Components](#3). For configuration and usage patterns, see [User Guide](#4).

---

## What is llama.vim?

llama.vim is a local LLM-assisted text completion plugin for Vim and Neovim that provides two primary capabilities:

1. **Automatic Fill-in-Middle (FIM) completions** - Context-aware code suggestions that appear as you type
2. **Instruction-based editing** - Natural language commands to modify selected code

The plugin operates as a **client** that communicates with an external **llama.cpp server** via HTTP, keeping the plugin itself lightweight while delegating compute-intensive LLM inference to the server.

**Key Characteristics:**

| Aspect | Description |
|--------|-------------|
| **Architecture** | Client-server with HTTP communication |
| **Supported Editors** | Vim 9.1+ and Neovim |
| **Dependencies** | `curl` command, llama.cpp server |
| **Model Requirements** | FIM-compatible models (e.g., Qwen2.5-Coder) |
| **Context Management** | Ring buffer system with up to 16 chunks |
| **Performance** | LRU cache + server-side cache reuse |
| **Configuration** | Single dictionary `g:llama_config` |

Sources: [autoload/llama.vim:1-96](), [README.md:1-30](), [doc/llama.txt:1-15]()

---

## System Architecture

The following diagram shows how llama.vim fits into the broader editing ecosystem:

```mermaid
graph TB
    subgraph "Editor Process"
        VimNvim["Vim/Neovim<br/>Editor Instance"]
        
        subgraph "llama.vim Plugin"
            PluginEntry["plugin/llama.vim<br/>Entry Point"]
            CoreModule["autoload/llama.vim<br/>Core Logic"]
            DebugModule["autoload/llama_debug.vim<br/>Debug System"]
        end
    end
    
    subgraph "External Process"
        LlamaCppServer["llama.cpp server<br/>llama-server binary"]
        LoadedModel["LLM Model<br/>.gguf file"]
    end
    
    subgraph "Network Communication"
        FIMEndpoint["/infill<br/>HTTP POST"]
        InstEndpoint["/v1/chat/completions<br/>HTTP POST"]
    end
    
    VimNvim -->|"loads at startup"| PluginEntry
    PluginEntry -->|"calls llama#init()"| CoreModule
    CoreModule -->|"logging"| DebugModule
    
    CoreModule -->|"curl async job"| FIMEndpoint
    CoreModule -->|"curl async job"| InstEndpoint
    
    FIMEndpoint --> LlamaCppServer
    InstEndpoint --> LlamaCppServer
    
    LlamaCppServer -->|"inference"| LoadedModel
    
    LlamaCppServer -.->|"JSON response"| CoreModule
```

**Architecture Overview:**

The system uses a **separation of concerns** pattern:
- **Plugin Layer** (VimL/Lua): Handles UI, events, configuration, and HTTP request construction
- **Server Layer** (llama.cpp): Handles model loading, inference, and prompt caching
- **Communication** (HTTP/JSON): Asynchronous curl-based requests with streaming support

Sources: [autoload/llama.vim:259-310](), [autoload/llama.vim:554-585](), [doc/llama.txt:65-98]()

---

## Two Operational Modes

### FIM (Fill-in-Middle) Completion Mode

```mermaid
graph LR
    Trigger["CursorMovedI event<br/>or manual keymap"]
    Extract["s:fim_ctx_local()<br/>Extract n_prefix/n_suffix lines"]
    Cache["s:cache_get()<br/>LRU lookup"]
    Request["llama#fim()<br/>POST to endpoint_fim"]
    Render["s:fim_render()<br/>Display virtual text"]
    Accept["llama#fim_accept()<br/>Insert text"]
    
    Trigger --> Extract
    Extract --> Cache
    Cache -->|"cache hit"| Render
    Cache -->|"cache miss"| Request
    Request --> Render
    Render --> Accept
```

**FIM Mode Characteristics:**

- **Trigger**: Automatic on cursor movement (if `auto_fim` enabled) or manual via `keymap_fim_trigger`
- **Context Extraction**: `n_prefix` lines before cursor + `n_suffix` lines after cursor
- **Cache Strategy**: Multi-hash generation for scroll tolerance (see [autoload/llama.vim:738-750]())
- **Display**: Virtual text (Neovim extmarks or Vim text properties)
- **Acceptance**: Three granularities - full, line, or word

Sources: [autoload/llama.vim:688-878](), [autoload/llama.vim:1007-1233](), [README.md:7-9]()

### Instruction-Based Editing Mode

```mermaid
graph TB
    Select["User selects text<br/>Visual mode"]
    Command[":LlamaInstruct<br/>or keymap_inst_trigger"]
    Prompt["input('Instruction: ')<br/>Get user instruction"]
    Build["llama#inst_build()<br/>Create messages array"]
    Send["llama#inst_send()<br/>POST to endpoint_inst<br/>stream: true"]
    Stream["s:inst_on_response()<br/>Update virtual text"]
    Ready["Status: ready<br/>Show result preview"]
    
    Select --> Command
    Command --> Prompt
    Prompt --> Build
    Build --> Send
    Send --> Stream
    Stream --> Ready
    
    Ready -->|"keymap_inst_accept"| AcceptAction["llama#inst_accept()<br/>Replace selected text"]
    Ready -->|"keymap_inst_rerun"| RerunAction["llama#inst_rerun()<br/>Regenerate response"]
    Ready -->|"keymap_inst_continue"| ContinueAction["llama#inst_continue()<br/>Multi-turn conversation"]
    Ready -->|"keymap_inst_cancel"| CancelAction["llama#inst_cancel()<br/>Discard result"]
```

**Instruction Mode Characteristics:**

- **Trigger**: Explicit - user selects text and invokes command
- **Context**: PREFIX + SELECTION + SUFFIX + ring buffer chunks
- **Streaming**: Server streams tokens, plugin updates display in real-time
- **Multi-turn**: Supports conversation via `inst_prev` messages array
- **State Machine**: States tracked in `s:inst_reqs` dictionary by request ID

Sources: [autoload/llama.vim:1319-1789](), [README.md:11-15](), [doc/llama.txt:23-28]()

---

## Core Subsystems and Their Relationships

```mermaid
graph TB
    subgraph "Configuration Layer"
        DefaultConfig["s:default_config<br/>Lines 65-96"]
        UserConfig["g:llama_config<br/>User overrides"]
        MergedConfig["Runtime Config<br/>Line 125: extendnew()"]
    end
    
    subgraph "Event Handling Layer"
        Autocmds["llama#setup_autocmds()<br/>Lines 312-337"]
        CursorMovedI["CursorMovedI event"]
        TextYankPost["TextYankPost event"]
        BufEvents["BufEnter/BufLeave/<br/>BufWritePost events"]
    end
    
    subgraph "FIM Subsystem"
        FimMain["llama#fim()<br/>Lines 688-878"]
        FimCtxLocal["s:fim_ctx_local()<br/>Lines 594-666"]
        FimRender["s:fim_render()<br/>Lines 1007-1233"]
        FimAccept["llama#fim_accept()<br/>Lines 1238-1282"]
        FimCache["s:cache_get/insert()<br/>Lines 135-165"]
    end
    
    subgraph "Instruction Subsystem"
        InstMain["llama#inst()<br/>Lines 1356-1451"]
        InstBuild["llama#inst_build()<br/>Lines 1319-1354"]
        InstSend["llama#inst_send()<br/>Lines 1453-1505"]
        InstUpdate["s:inst_update()<br/>Lines 1526-1592"]
        InstReqs["s:inst_reqs dict<br/>Request state storage"]
    end
    
    subgraph "Context Management"
        RingChunks["s:ring_chunks array<br/>Line 273"]
        RingQueued["s:ring_queued array<br/>Line 274"]
        PickChunk["s:pick_chunk()<br/>Lines 416-496"]
        RingUpdate["s:ring_update()<br/>Lines 514-585"]
        RingGetExtra["s:ring_get_extra()<br/>Lines 498-510"]
    end
    
    subgraph "HTTP Communication"
        JobStartNvim["jobstart()<br/>Neovim async"]
        JobStartVim["job_start()<br/>Vim async"]
        CurlCommand["curl --silent<br/>--no-buffer"]
    end
    
    DefaultConfig --> MergedConfig
    UserConfig --> MergedConfig
    
    Autocmds --> CursorMovedI
    Autocmds --> TextYankPost
    Autocmds --> BufEvents
    
    CursorMovedI -->|"auto_fim enabled"| FimMain
    TextYankPost --> PickChunk
    BufEvents --> PickChunk
    
    FimMain --> FimCtxLocal
    FimMain --> FimCache
    FimCache -->|"miss"| CurlCommand
    CurlCommand --> FimRender
    FimRender --> FimAccept
    
    InstMain --> InstBuild
    InstBuild --> InstSend
    InstSend --> CurlCommand
    CurlCommand --> InstUpdate
    InstUpdate --> InstReqs
    
    PickChunk --> RingQueued
    RingQueued --> RingUpdate
    RingUpdate --> RingChunks
    RingChunks --> RingGetExtra
    
    RingGetExtra --> FimMain
    RingGetExtra --> InstBuild
    
    FimMain --> JobStartNvim
    FimMain --> JobStartVim
    InstSend --> JobStartNvim
    InstSend --> JobStartVim
    RingUpdate --> JobStartNvim
    RingUpdate --> JobStartVim
```

**Subsystem Responsibilities:**

| Subsystem | Primary Functions | Key Variables |
|-----------|-------------------|---------------|
| **Configuration** | Merge defaults with user settings | `g:llama_config` |
| **Event Handling** | Register autocmds for triggers | `llama` augroup |
| **FIM** | Extract context, request, render, accept | `s:fim_data`, `s:current_job_fim` |
| **Instruction** | Build messages, stream responses | `s:inst_reqs`, `s:inst_req_id` |
| **Context Management** | Collect chunks, manage ring buffer | `s:ring_chunks`, `s:ring_queued` |
| **Caching** | Store/retrieve completions | `g:cache_data`, `g:cache_lru_order` |
| **HTTP** | Async curl jobs | Platform-specific job functions |

Sources: [autoload/llama.vim:65-126](), [autoload/llama.vim:312-380](), [autoload/llama.vim:271-287]()

---

## Context Management System

One of llama.vim's key innovations is its **ring buffer context system** that provides rich context to the LLM without overwhelming the server.

```mermaid
graph TB
    subgraph "Context Sources"
        YankEvent["TextYankPost<br/>Line 328"]
        BufEnterEvent["BufEnter<br/>Line 331"]
        BufLeaveEvent["BufLeave<br/>Line 332"]
        BufWriteEvent["BufWritePost<br/>Line 335"]
        FimEvent["FIM request<br/>Lines 765-877"]
    end
    
    subgraph "Collection Pipeline"
        PickChunk["s:pick_chunk(text, no_mod, do_evict)<br/>Lines 416-496"]
        ChunkSim["s:chunk_sim(c0, c1)<br/>Jaccard similarity<br/>Lines 384-409"]
        Queue["s:ring_queued array<br/>max 16 chunks<br/>Line 489"]
    end
    
    subgraph "Ring Buffer Storage"
        RingChunks["s:ring_chunks array<br/>max ring_n_chunks<br/>FIFO eviction<br/>Lines 527-531"]
        ChunkData["Each chunk:<br/>{data, str, time, filename}"]
    end
    
    subgraph "Background Processing"
        Timer["s:ring_update()<br/>every ring_update_ms<br/>Lines 514-585"]
        WarmRequest["POST with n_predict=0<br/>cache_prompt: true<br/>Lines 539-584"]
    end
    
    subgraph "Server Cache"
        LlamaCppCache["llama.cpp server<br/>--cache-reuse<br/>KV cache warmed"]
    end
    
    YankEvent --> PickChunk
    BufEnterEvent --> PickChunk
    BufLeaveEvent --> PickChunk
    BufWriteEvent --> PickChunk
    FimEvent --> PickChunk
    
    PickChunk --> ChunkSim
    ChunkSim -->|"similarity > 0.9"| Discard[Discard duplicate]
    ChunkSim -->|"unique"| Queue
    
    Queue -->|"normal mode"| Timer
    Timer --> RingChunks
    Timer --> WarmRequest
    WarmRequest --> LlamaCppCache
    
    RingChunks --> GetExtra["s:ring_get_extra()<br/>Lines 498-510"]
    
    GetExtra -->|"input_extra field"| FimRequest["FIM requests"]
    GetExtra -->|"CONTEXT in prompt"| InstRequest["Instruction requests"]
```

**Ring Buffer Flow:**

1. **Collection**: Events trigger `s:pick_chunk()` to sample 64-line chunks from various sources
2. **Deduplication**: Jaccard similarity check prevents redundant chunks (threshold: 0.9)
3. **Queueing**: Up to 16 chunks queue in `s:ring_queued` array
4. **Processing**: Timer (`ring_update_ms`) moves chunks from queue to ring buffer
5. **Cache Warming**: Background requests with `n_predict=0` warm server cache
6. **Consumption**: Both FIM and Instruction modes retrieve chunks via `s:ring_get_extra()`

**Configuration Parameters:**

- `ring_n_chunks`: Maximum chunks in buffer (default: 16)
- `ring_chunk_size`: Lines per chunk (default: 64)
- `ring_scope`: Line range for post-FIM chunk gathering (default: 1024)
- `ring_update_ms`: Background processing interval (default: 1000ms)

Sources: [autoload/llama.vim:35-51](), [autoload/llama.vim:416-585](), [autoload/llama.vim:763-877]()

---

## Request-Response Flow

### FIM Request Flow

```mermaid
sequenceDiagram
    participant User
    participant Vim as "Vim/Neovim"
    participant Plugin as "autoload/llama.vim"
    participant Cache as "g:cache_data"
    participant Curl as "curl job"
    participant Server as "llama-server"
    
    User->>Vim: Type in Insert mode
    Vim->>Plugin: CursorMovedI event
    Plugin->>Plugin: llama#fim(-1, -1, true, [], true)
    Plugin->>Plugin: s:fim_ctx_local() - extract context
    Plugin->>Plugin: sha256() - generate hashes
    Plugin->>Cache: s:cache_get(hash)
    
    alt Cache Hit
        Cache-->>Plugin: Cached response
        Plugin->>Vim: s:fim_render() - display virtual text
    else Cache Miss
        Plugin->>Curl: jobstart(curl_command)
        Plugin->>Curl: chansend(request_json)
        Curl->>Server: POST /infill
        Server-->>Curl: JSON response
        Curl-->>Plugin: s:fim_on_response()
        Plugin->>Cache: s:cache_insert(hash, response)
        Plugin->>Vim: s:fim_render() - display virtual text
    end
    
    User->>Vim: Press Tab
    Vim->>Plugin: llama#fim_accept('full')
    Plugin->>Vim: setline() + append()
    Plugin->>Plugin: llama#fim_hide()
```

### Instruction Request Flow

```mermaid
sequenceDiagram
    participant User
    participant Vim as "Vim/Neovim"
    participant Plugin as "autoload/llama.vim"
    participant State as "s:inst_reqs"
    participant Curl as "curl job"
    participant Server as "llama-server"
    
    User->>Vim: Select text in Visual mode
    User->>Vim: Execute :LlamaInstruct
    Vim->>Plugin: llama#inst(line1, line2)
    Plugin->>Plugin: llama#inst_build() - create messages
    Plugin->>Curl: jobstart() with n_predict=0
    Note over Plugin,Server: Warm-up request
    Plugin->>Vim: input('Instruction: ')
    User->>Vim: Enter instruction text
    Vim->>Plugin: Return instruction string
    Plugin->>State: Create req_id, store state
    Plugin->>Vim: nvim_buf_set_extmark() - highlight selection
    Plugin->>Plugin: s:inst_update(id, 'proc')
    Plugin->>Plugin: llama#inst_send(req_id, messages)
    Plugin->>Curl: jobstart() with stream=true
    Plugin->>Curl: chansend(request_json)
    Curl->>Server: POST /v1/chat/completions
    
    loop Streaming tokens
        Server-->>Curl: data: {"choices":[{"delta":{"content":"..."}}]}
        Curl-->>Plugin: s:inst_on_response()
        Plugin->>State: Update req.result
        Plugin->>Plugin: s:inst_update(id, 'gen')
        Plugin->>Vim: Update virtual text display
    end
    
    Server-->>Curl: Stream complete
    Curl-->>Plugin: s:inst_on_exit()
    Plugin->>Plugin: s:inst_update(id, 'ready')
    Plugin->>State: Add assistant message to inst_prev
    
    User->>Vim: Press Tab (accept)
    Vim->>Plugin: llama#inst_accept()
    Plugin->>Vim: deletebufline() + append()
    Plugin->>State: Remove request
```

Sources: [autoload/llama.vim:688-927](), [autoload/llama.vim:1453-1672]()

---

## Plugin Initialization and Lifecycle

```mermaid
stateDiagram-v2
    [*] --> VimStartup
    
    VimStartup --> PluginSourced: Vim sources plugin/llama.vim
    PluginSourced --> InitCalled: llama#setup() registers commands
    InitCalled --> CheckDeps: llama#init() checks dependencies
    
    CheckDeps --> InitFailed: curl not found
    InitFailed --> [*]
    
    CheckDeps --> SetupVars: curl exists
    SetupVars --> SetupGhostText: Initialize s:fim_data, s:ring_chunks, etc
    SetupGhostText --> CheckStartup: Detect nvim vs vim capabilities
    
    CheckStartup --> PluginEnabled: enable_at_startup = true
    CheckStartup --> PluginDisabled: enable_at_startup = false
    
    state PluginEnabled {
        [*] --> SetupKeymaps
        SetupKeymaps --> SetupAutocmds: llama#setup_autocmds()
        SetupAutocmds --> StartTimer: ring_n_chunks > 0
        StartTimer --> Idle: s:ring_update() timer active
        
        Idle --> FIMActive: CursorMovedI (auto_fim=true)
        Idle --> InstActive: :LlamaInstruct command
        FIMActive --> Idle
        InstActive --> Idle
    end
    
    PluginEnabled --> PluginDisabled: :LlamaDisable
    PluginDisabled --> PluginEnabled: :LlamaEnable
```

**Initialization Sequence:**

1. **Entry Point** ([plugin/llama.vim]()): Sources autoload script
2. **Setup** ([autoload/llama.vim:248-257]()): Registers `:Llama*` commands
3. **Init** ([autoload/llama.vim:259-310]()): 
   - Checks for `curl` binary
   - Initializes state variables (`s:fim_data`, `s:ring_chunks`, etc.)
   - Detects editor capabilities (`s:ghost_text_nvim`, `s:ghost_text_vim`)
   - Conditionally enables plugin based on `enable_at_startup`
4. **Enable** ([autoload/llama.vim:339-380]()): 
   - Registers keymaps
   - Sets up autocmds via `llama#setup_autocmds()`
   - Starts ring buffer update timer

**Key State Variables:**

| Variable | Purpose | Initialized At |
|----------|---------|----------------|
| `s:llama_enabled` | Plugin enable/disable state | Line 127 |
| `s:fim_data` | Current FIM suggestion state | Line 271 |
| `s:fim_hint_shown` | Whether FIM hint is displayed | Line 277 |
| `s:ring_chunks` | Ring buffer storage | Line 273 |
| `s:ring_queued` | Pending chunks queue | Line 274 |
| `s:inst_reqs` | Active instruction requests | Line 286 |
| `s:current_job_fim` | Current FIM job handle | Line 284 |
| `g:cache_data` | LRU cache dictionary | Line 132 |
| `g:cache_lru_order` | LRU access order array | Line 133 |

Sources: [plugin/llama.vim](), [autoload/llama.vim:259-310](), [autoload/llama.vim:339-380]()

---

## Performance Optimizations

llama.vim employs multiple strategies to achieve low-latency completions:

### Multi-Layer Caching

```mermaid
graph TB
    Request["FIM Request"]
    
    subgraph "Client-Side Cache"
        Hash1["Primary hash<br/>full prefix+suffix"]
        Hash2["Hash -1 line"]
        Hash3["Hash -2 lines"]
        Hash4["Hash -3 lines"]
        ClientCache["g:cache_data<br/>LRU eviction<br/>max_cache_keys=250"]
    end
    
    subgraph "Server-Side Cache"
        ServerKV["llama.cpp KV cache<br/>--cache-reuse enabled<br/>Cached prompt tokens"]
    end
    
    Request --> Hash1
    Hash1 --> ClientCache
    ClientCache -->|"hit"| InstantReturn["Instant return<br/>No server request"]
    ClientCache -->|"miss"| Hash2
    Hash2 --> ClientCache
    Hash2 -->|"all miss"| Hash3
    Hash3 --> ClientCache
    Hash3 -->|"all miss"| Hash4
    Hash4 --> ClientCache
    Hash4 -->|"all miss"| ServerRequest["Server request"]
    
    ServerRequest --> ServerKV
    ServerKV -->|"tokens_cached"| FastInference["Fast inference<br/>~200ms typical"]
    
    FastInference --> StoreCache["s:cache_insert()<br/>Store in client cache"]
```

**Caching Strategy:**

1. **Client LRU Cache** ([autoload/llama.vim:135-165]()):
   - Stores raw JSON responses keyed by context hash
   - Multiple hashes per request for scroll tolerance ([autoload/llama.vim:738-750]())
   - Automatic eviction when `max_cache_keys` exceeded
   
2. **Server KV Cache**:
   - llama.cpp server reuses prompt tokens via `--cache-reuse`
   - Ring buffer chunks pre-warmed with `n_predict=0` requests ([autoload/llama.vim:539-584]())
   - Dramatically reduces prompt processing time for subsequent requests

### Background Ring Buffer Updates

- **Timer-based** ([autoload/llama.vim:515]()): Processes queue every `ring_update_ms` (default: 1000ms)
- **Normal Mode Only** ([autoload/llama.vim:518]()): Doesn't interrupt typing
- **Pre-warming** ([autoload/llama.vim:539-584]()): Sends chunks to server with `n_predict=0` to warm cache

### Adaptive Request Throttling

- **Job Deduplication** ([autoload/llama.vim:701-709]()): Cancels pending requests, schedules retry
- **Quick Initial Response** ([autoload/llama.vim:729-732]()): First FIM uses 250ms timeout, subsequent speculative
- **Scroll Tolerance** ([autoload/llama.vim:738-750]()): Multiple hash variants avoid cache misses during scrolling

Sources: [autoload/llama.vim:135-165](), [autoload/llama.vim:514-585](), [autoload/llama.vim:701-732]()

---

## Configuration System

The plugin uses a **dictionary-based configuration** with defaults overridable by the user:

```mermaid
graph LR
    subgraph "Default Configuration"
        DefaultDict["s:default_config<br/>Lines 65-96<br/>All parameters with defaults"]
    end
    
    subgraph "User Configuration"
        UserVimrc[".vimrc or init.lua<br/>g:llama_config = {...}"]
        LazyNvim["lazy.nvim<br/>init function"]
    end
    
    subgraph "Merged Configuration"
        GlobalConfig["g:llama_config<br/>Line 125<br/>extendnew(default, user, 'force')"]
    end
    
    DefaultDict --> GlobalConfig
    UserVimrc --> GlobalConfig
    LazyNvim --> GlobalConfig
    
    GlobalConfig --> FIM["FIM subsystem<br/>g:llama_config.n_prefix"]
    GlobalConfig --> Inst["Instruction subsystem<br/>g:llama_config.endpoint_inst"]
    GlobalConfig --> Ring["Ring buffer<br/>g:llama_config.ring_n_chunks"]
    GlobalConfig --> Keys["Keymaps<br/>g:llama_config.keymap_*"]
```

**Configuration Categories:**

| Category | Key Parameters | Default Values |
|----------|----------------|----------------|
| **Server Endpoints** | `endpoint_fim`, `endpoint_inst`, `api_key` | `http://127.0.0.1:8012/infill`, `http://127.0.0.1:8012/v1/chat/completions`, empty |
| **Model Parameters** | `n_predict`, `n_prefix`, `n_suffix`, `t_max_predict_ms` | 128, 256, 64, 1000 |
| **Behavior** | `auto_fim`, `show_info`, `max_line_suffix`, `enable_at_startup` | true, 2, 8, true |
| **Ring Buffer** | `ring_n_chunks`, `ring_chunk_size`, `ring_scope`, `ring_update_ms` | 16, 64, 1024, 1000 |
| **Keymaps** | `keymap_fim_*`, `keymap_inst_*`, `keymap_debug_toggle` | `<leader>ll*` patterns |
| **Cache** | `max_cache_keys` | 250 |

For complete configuration reference, see [Configuration Options](#4.2).

Sources: [autoload/llama.vim:65-126](), [doc/llama.txt:100-238]()

---

## Summary

llama.vim is a **well-architected, performance-focused** plugin that demonstrates several design principles:

1. **Separation of Concerns**: Plugin handles UI/events, server handles inference
2. **Asynchronous Everything**: curl jobs, timer-based updates, streaming responses
3. **Smart Context Management**: Ring buffer + similarity detection + background warming
4. **Multi-layer Caching**: Client-side LRU + server-side KV cache
5. **Dual-mode Operation**: Fast FIM for coding flow, powerful Instruction for refactoring
6. **Highly Configurable**: Single dictionary controls all behavior
7. **Cross-platform**: Neovim and Vim 9.1+ with capability detection

The plugin's core file ([autoload/llama.vim]()) contains approximately 1800 lines implementing all major subsystems, while maintaining clean separation between FIM, Instruction, and Context Management concerns.

**Key Innovation**: The ring buffer system with background cache warming enables the plugin to provide rich context (up to 16 chunks × 64 lines = 1024 lines of extra context) to the LLM while maintaining sub-second response times on consumer hardware.

Sources: [autoload/llama.vim:1-1810](), [README.md:19-192]()

---

