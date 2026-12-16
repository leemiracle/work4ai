# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autoload/llama.vim](autoload/llama.vim)
- [doc/llama.txt](doc/llama.txt)

</details>



This page provides detailed instructions for installing llama.vim, setting up the required llama.cpp server with appropriate models, and configuring the plugin for optimal use in Vim/Neovim. For information about using the plugin after installation, see [User Guide](#4).

## System Requirements

Before installing llama.vim, ensure your system meets these prerequisites:

- Neovim or Vim 9.1+
- curl command-line tool
- A running llama.cpp server instance
- FIM-compatible language model

```mermaid
flowchart TD
    subgraph "Prerequisites"
        vim["Vim 9.1+ or Neovim"]
        curl["curl command-line tool"]
        server["llama.cpp server"]
        model["FIM-compatible model"]
    end
    
    subgraph "Installation Flow"
        plugin["Install llama.vim plugin"]
        llama_cpp["Install llama.cpp"]
        download["Download LLM model"]
        run_server["Run llama.cpp server"]
        config["Configure g:llama_config"]
        enable["Enable plugin with :LlamaEnable"]
    end
    
    vim --> plugin
    curl --> plugin
    llama_cpp --> run_server
    model --> run_server
    download --> run_server
    plugin --> config
    config --> enable
    run_server --> enable
```

Sources: [doc/llama.txt:6-13]()

## Plugin Installation

llama.vim can be installed using various plugin managers:

### Using vim-plug

Add the following to your `.vimrc` or `init.vim`:

```vim
Plug 'ggml-org/llama.vim'
```

Then run `:PlugInstall` in Vim.

### Using Vundle

Clone the repository:

```bash
cd ~/.vim/bundle
git clone https://github.com/ggml-org/llama.vim
```

Then add to your `.vimrc`:

```vim
Plugin 'llama.vim'
```

### Using lazy.nvim

Add to your Neovim configuration:

```lua
{
    'ggml-org/llama.vim',
}
```

Sources: [README.md:25-50]()

## llama.cpp Server Setup

llama.vim requires a running llama.cpp server to generate completions. Here's how to set it up:

### Installation

#### Mac OS

```bash
brew install llama.cpp
```

#### Other Operating Systems

Either build from source or download the latest binaries from the [llama.cpp releases page](https://github.com/ggml-org/llama.cpp/releases).

### Model Selection

llama.vim requires FIM (Fill-In-the-Middle) compatible models. The plugin has been tested and optimized for these models:

- Qwen2.5-Coder models (recommended)
- Other FIM-compatible models from the [Hugging Face collection](https://huggingface.co/collections/ggml-org/llamavim-6720fece33898ac10544ecf9)

```mermaid
flowchart TB
    subgraph "llama.cpp Server Configuration"
        server_start["llama-server command"]
        model["FIM-compatible LLM model"]
        batch["--batch-size parameter"]
        ubatch["--ubatch-size parameter"]
        ctx["--ctx-size parameter"]
        cache["--cache-reuse parameter"]
        gpu["GPU memory considerations"]
    end
    
    model --> server_start
    batch --> server_start
    ubatch --> server_start
    ctx --> server_start
    cache --> server_start
    gpu --> model
    
    subgraph "llama.vim Plugin"
        config["g:llama_config"]
        endpoint["endpoint: points to server URL"]
    end
    
    server_start --> endpoint
    endpoint --> config
```

Sources: [README.md:93-133](), [doc/llama.txt:43-76]()

### Starting the Server

The recommended server settings depend on your available VRAM:

For systems with more than 16GB VRAM:
```bash
llama-server --fim-qwen-7b-default
```

For systems with less than 16GB VRAM:
```bash
llama-server --fim-qwen-3b-default
```

For systems with less than 8GB VRAM:
```bash
llama-server --fim-qwen-1.5b-default
```

For more control, you can use a manual configuration:

```bash
llama-server \
    -m {model.gguf} --port 8012 -ngl 99 -fa -dt 0.1 \
    --ubatch-size 512 --batch-size 1024 \
    --ctx-size 0 --cache-reuse 256
```

Key server parameters:

| Parameter | Value Range | Description |
|-----------|-------------|-------------|
| `--batch-size` | [512, model max context] | Controls how much of the local context will be used. Lower values result in faster processing. |
| `--ubatch-size` | [64, 2048] | Chunks the batch into smaller chunks for faster processing. Use llama-bench to profile for optimal size. |
| `--ctx-size` | [1024, model max context] | The maximum amount of context the server will use. Use 0 for model's max context size. |
| `--cache-reuse` | [> n_predict, 1024] | Enables context reuse on the server side, greatly improves performance with large contexts. Recommended: 256 |

Sources: [README.md:107-128](), [doc/llama.txt:44-76]()

## Plugin Configuration

llama.vim is highly configurable through the `g:llama_config` variable, which can be set in your `.vimrc`, `init.vim`, or through plugin manager initialization.

### Basic Configuration

Here's the default configuration:

```vim
let g:llama_config = {
    \ 'endpoint':           'http://127.0.0.1:8012/infill',
    \ 'api_key':            '',
    \ 'n_prefix':           256,
    \ 'n_suffix':           64,
    \ 'n_predict':          128,
    \ 't_max_prompt_ms':    500,
    \ 't_max_predict_ms':   500,
    \ 'show_info':          2,
    \ 'auto_fim':           v:true,
    \ 'max_line_suffix':    8,
    \ 'max_cache_keys':     250,
    \ 'ring_n_chunks':      16,
    \ 'ring_chunk_size':    64,
    \ 'ring_scope':         1024,
    \ 'ring_update_ms':     1000,
    \ 'keymap_trigger':     "<C-F>",
    \ 'keymap_accept_full': "<Tab>",
    \ 'keymap_accept_line': "<S-Tab>",
    \ 'keymap_accept_word': "<C-B>",
    \ }
```

Key configuration parameters:

| Parameter | Description |
|-----------|-------------|
| `endpoint` | llama.cpp server endpoint URL |
| `api_key` | Optional API key for server authentication |
| `n_prefix` | Number of lines before cursor to include in context |
| `n_suffix` | Number of lines after cursor to include in context |
| `n_predict` | Maximum number of tokens to predict |
| `t_max_prompt_ms` | Maximum time allowed for prompt processing |
| `t_max_predict_ms` | Maximum time allowed for prediction generation |
| `show_info` | Show extra info (0-disabled, 1-statusline, 2-inline) |
| `auto_fim` | Automatically trigger completion on cursor movement |
| `max_line_suffix` | Don't auto-trigger if this many characters after cursor |
| `max_cache_keys` | Maximum number of cached completions to keep |

Sources: [doc/llama.txt:79-136]()

### Ring Buffer Configuration

The ring buffer system collects additional context from your editing session to improve completions:

| Parameter | Description |
|-----------|-------------|
| `ring_n_chunks` | Maximum number of chunks for extra context (0 to disable) |
| `ring_chunk_size` | Maximum size of chunks in number of lines |
| `ring_scope` | Range around cursor for gathering chunks (in lines) |
| `ring_update_ms` | How often to process queued chunks in normal mode |

```mermaid
flowchart LR
    subgraph "llama.vim Configuration System"
        config["g:llama_config"]
        
        subgraph "Server Connection"
            endpoint["endpoint"]
            api_key["api_key"]
        end
        
        subgraph "Context Management"
            n_prefix["n_prefix"]
            n_suffix["n_suffix"]
            n_predict["n_predict"]
        end
        
        subgraph "Ring Buffer System"
            ring_n_chunks["ring_n_chunks"]
            ring_chunk_size["ring_chunk_size"]
            ring_scope["ring_scope"]
            ring_update_ms["ring_update_ms"]
        end
        
        subgraph "User Experience"
            auto_fim["auto_fim"]
            max_line_suffix["max_line_suffix"]
            show_info["show_info"]
            t_max_prompt_ms["t_max_prompt_ms"]
            t_max_predict_ms["t_max_predict_ms"]
        end
        
        subgraph "Keymappings"
            keymap_trigger["keymap_trigger"]
            keymap_accept_full["keymap_accept_full"]
            keymap_accept_line["keymap_accept_line"]
            keymap_accept_word["keymap_accept_word"]
        end
    end
    
    config --> endpoint
    config --> api_key
    config --> n_prefix
    config --> n_suffix
    config --> n_predict
    config --> ring_n_chunks
    config --> ring_chunk_size
    config --> ring_scope
    config --> ring_update_ms
    config --> auto_fim
    config --> max_line_suffix
    config --> show_info
    config --> t_max_prompt_ms
    config --> t_max_predict_ms
    config --> keymap_trigger
    config --> keymap_accept_full
    config --> keymap_accept_line
    config --> keymap_accept_word
```

Sources: [doc/llama.txt:138-151]()

### Keymapping Configuration

Default keymaps:

| Keymap | Default | Description |
|--------|---------|-------------|
| `keymap_trigger` | `<C-F>` | Trigger completion manually |
| `keymap_accept_full` | `<Tab>` | Accept the entire suggestion |
| `keymap_accept_line` | `<S-Tab>` | Accept only the first line |
| `keymap_accept_word` | `<C-B>` | Accept only the first word |

Sources: [doc/llama.txt:153-161](), [README.md:13-16]()

### Configuration Examples

1. Disable the inline info (vimscript):
```vim
" Put before llama.vim loads
let g:llama_config = { 'show_info': 0 }
```

2. Setting a config option directly:
```vim
let g:llama_config.show_info = v:false
```

3. Disable auto FIM completion with lazy.nvim:
```lua
{
    'ggml-org/llama.vim',
    init = function()
        vim.g.llama_config = {
            n_prefix = 1024,
            n_suffix= 1024,
            auto_fim = false,
            keymap_accept_full = "<C-S>",
        }
    end,
}
```

4. Customize highlight colors:

```vim
" Vimscript
highlight llama_hl_hint guifg=#f8732e ctermfg=209
highlight llama_hl_info guifg=#50fa7b ctermfg=119
```

```lua
-- Lua
vim.api.nvim_set_hl(0, "llama_hl_hint", {fg = "#f8732e", ctermfg=209})
vim.api.nvim_set_hl(0, "llama_hl_info", {fg = "#50fa7b", ctermfg=119})
```

Sources: [doc/llama.txt:163-204](), [README.md:52-91]()

## Plugin Commands

llama.vim provides the following commands to control its operation:

| Command | Description | Equivalent Function |
|---------|-------------|---------------------|
| `:LlamaDisable` | Disable autocommands and keymaps | `llama#disable()` |
| `:LlamaEnable` | Enable autocommands and keymaps | `llama#enable()` |
| `:LlamaToggle` | Toggle plugin functionality | `llama#toggle()` |

Sources: [doc/llama.txt:25-40]()

## Verification and Testing

After installation, you can verify that the plugin is working correctly by:

1. Starting the llama.cpp server with a FIM-compatible model
2. Opening Vim/Neovim and entering Insert mode
3. Moving the cursor or pressing `<C-F>` to trigger a completion
4. If a suggestion appears as orange text, the plugin is working correctly

If you encounter issues, check:
- The llama.cpp server is running and accessible at the configured endpoint
- Your model is FIM-compatible
- The plugin is enabled (`:LlamaEnable`)
- Your Vim/Neovim version is compatible (9.1+ for Vim)

For more detailed information on using llama.vim after installation, see the [User Guide](#4).

Sources: [doc/llama.txt:207-211](), [README.md:135-149]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autoload/llama.vim](autoload/llama.vim)

</details>



## Purpose and Scope

This document provides an architectural overview of the main subsystems within llama.vim and explains how they work together to deliver LLM-powered code completion and editing. Each subsystem is introduced at a high level, with links to detailed pages for deep dives.

For installation and configuration, see [Installation and Setup](#2). For detailed implementation of individual subsystems, see:
- [FIM Completion System](#3.1) - Fill-in-middle completions
- [Instruction-Based Editing](#3.2) - Natural language code editing
- [Context Management](#3.3) - Ring buffer system
- [Caching System](#3.4) - LRU cache implementation
- [Server Communication](#3.5) - HTTP/async job handling

## System Architecture Overview

llama.vim implements a **dual-mode** architecture where all processing logic resides in a single core file: [autoload/llama.vim](). The plugin communicates with an external llama.cpp server for LLM inference while managing context, caching, and UI rendering locally within Vim/Neovim.

### High-Level Component Diagram

```mermaid
graph TB
    subgraph "User Actions"
        CursorMove["CursorMovedI Event"]
        InstTrigger["Visual Selection + :LlamaInstruct"]
    end
    
    subgraph "Core Subsystems (autoload/llama.vim)"
        FIM["FIM Subsystem<br/>llama#fim()<br/>s:fim_ctx_local()<br/>s:fim_render()"]
        Inst["Instruction Subsystem<br/>llama#inst()<br/>llama#inst_build()<br/>llama#inst_send()"]
        
        subgraph "Shared Infrastructure"
            Ring["Ring Buffer<br/>s:ring_chunks<br/>s:pick_chunk()<br/>s:ring_update()"]
            Cache["LRU Cache<br/>g:cache_data<br/>s:cache_get()<br/>s:cache_insert()"]
        end
        
        HTTP["HTTP Communication<br/>curl + jobstart/job_start<br/>async callbacks"]
    end
    
    subgraph "External Server"
        FIMEndpoint["/infill<br/>g:llama_config.endpoint_fim"]
        InstEndpoint["/v1/chat/completions<br/>g:llama_config.endpoint_inst"]
    end
    
    CursorMove --> FIM
    InstTrigger --> Inst
    
    FIM --> Ring
    FIM --> Cache
    FIM --> HTTP
    
    Inst --> Ring
    Inst --> HTTP
    
    HTTP --> FIMEndpoint
    HTTP --> InstEndpoint
    
    Cache -.->|"cache hit:<br/>skip server request"| FIM
```

**Sources:** [autoload/llama.vim:1-1810]()

### Component Interaction Table

| Component | Primary Functions | Interfaces With | Data Storage |
|-----------|------------------|-----------------|--------------|
| **FIM Subsystem** | `llama#fim()`, `s:fim_ctx_local()`, `s:fim_render()`, `llama#fim_accept()` | Ring Buffer, Cache, HTTP, Virtual Text API | `s:fim_data`, `s:fim_hint_shown` |
| **Instruction Subsystem** | `llama#inst()`, `llama#inst_build()`, `llama#inst_send()`, `llama#inst_accept()` | Ring Buffer, HTTP, Extmark API | `s:inst_reqs`, `s:inst_req_id` |
| **Ring Buffer** | `s:pick_chunk()`, `s:ring_update()`, `s:ring_get_extra()`, `s:chunk_sim()` | FIM, Instruction, HTTP (background warming) | `s:ring_chunks`, `s:ring_queued` |
| **LRU Cache** | `s:cache_get()`, `s:cache_insert()` | FIM only | `g:cache_data`, `g:cache_lru_order` |
| **HTTP Communication** | curl execution via `jobstart()`/`job_start()`, async callbacks | FIM, Instruction, llama.cpp server | Job handles: `s:current_job_fim`, per-request jobs |

**Sources:** [autoload/llama.vim:271-287](), [autoload/llama.vim:498-510]()

## Core Subsystems

### FIM Completion System

The **Fill-in-Middle (FIM)** subsystem provides automatic code completions as the user types. It is the primary mode for fast, inline suggestions.

#### Key Components

- **Context Extraction**: `s:fim_ctx_local()` at [autoload/llama.vim:594-666]() extracts prefix and suffix lines around the cursor position
- **Cache Lookup**: `s:cache_get()` at [autoload/llama.vim:155-165]() checks for previously computed completions
- **Server Request**: `llama#fim()` at [autoload/llama.vim:688-878]() constructs and sends HTTP POST requests
- **Virtual Text Rendering**: `s:fim_render()` at [autoload/llama.vim:1007-1233]() displays suggestions as ghost text
- **Acceptance**: `llama#fim_accept()` at [autoload/llama.vim:1238-1282]() inserts accepted text

#### Data Flow

```mermaid
sequenceDiagram
    participant User
    participant Vim as "Vim Event System"
    participant FIM as "llama#fim()"
    participant Ctx as "s:fim_ctx_local()"
    participant Cache as "s:cache_get()"
    participant Ring as "s:ring_get_extra()"
    participant HTTP as "curl + jobstart"
    participant Server as "llama.cpp /infill"
    participant Render as "s:fim_render()"
    
    User->>Vim: Types character (CursorMovedI)
    Vim->>FIM: Trigger FIM completion
    FIM->>Ctx: Extract local context
    Ctx-->>FIM: prefix, middle, suffix
    FIM->>Cache: Check hash: sha256(prefix+middle+suffix)
    
    alt Cache Hit
        Cache-->>FIM: Cached response
        FIM->>Render: Display immediately
    else Cache Miss
        FIM->>Ring: Get extra context chunks
        Ring-->>FIM: s:ring_chunks array
        FIM->>HTTP: POST request with context
        HTTP->>Server: /infill endpoint
        Server-->>HTTP: Completion JSON
        HTTP->>FIM: s:fim_on_response()
        FIM->>Cache: s:cache_insert(hash, response)
        FIM->>Render: Display virtual text
    end
    
    Render->>User: Show ghost text suggestion
    User->>FIM: Press Tab
    FIM->>User: llama#fim_accept('full')
```

**Sources:** [autoload/llama.vim:688-878](), [autoload/llama.vim:594-666](), [autoload/llama.vim:1007-1233]()

#### Configuration Parameters

The FIM system reads from `g:llama_config`:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `endpoint_fim` | `http://127.0.0.1:8012/infill` | Server endpoint for FIM requests |
| `n_prefix` | `256` | Lines of prefix context |
| `n_suffix` | `64` | Lines of suffix context |
| `n_predict` | `128` | Max tokens to generate |
| `auto_fim` | `v:true` | Auto-trigger on cursor movement |
| `max_line_suffix` | `8` | Max characters after cursor for auto-trigger |

**Sources:** [autoload/llama.vim:65-96]()

For detailed FIM internals, see [FIM Completion System](#3.1).

### Instruction-Based Editing System

The **Instruction** subsystem enables natural language-driven code transformations. Users select code, provide an instruction, and receive a modified version.

#### Key Components

- **Message Building**: `llama#inst_build()` at [autoload/llama.vim:1319-1354]() constructs chat-style messages with system prompt and context
- **Streaming Execution**: `llama#inst_send()` at [autoload/llama.vim:1453-1505]() sends requests with `stream: v:true`
- **Response Handling**: `s:inst_on_response()` at [autoload/llama.vim:1594-1654]() processes streamed tokens
- **Status Display**: `s:inst_update()` at [autoload/llama.vim:1526-1592]() renders virtual lines showing generation progress
- **Multi-turn Conversation**: `llama#inst_continue()` at [autoload/llama.vim:1762-1789]() appends assistant responses for continued refinement

#### State Machine

```mermaid
stateDiagram-v2
    [*] --> Idle
    
    Idle --> Selection: User selects text
    Selection --> PromptInput: :LlamaInstruct or keymap
    PromptInput --> Processing: User enters instruction
    
    Processing --> Generating: First token received<br/>s:inst_on_response()
    Generating --> Ready: Stream complete<br/>s:inst_on_exit()
    
    state "Status Display via s:inst_update()" as StatusDisplay {
        Processing --> StatusVirt1["Virtual text: 'Processing ...'<br/>status='proc'"]
        Generating --> StatusVirt2["Virtual text: 'Generating: N tokens'<br/>status='gen'"]
        Ready --> StatusVirt3["Virtual text: Shows full result<br/>status='ready'"]
    }
    
    Ready --> Accept: Tab - llama#inst_accept()
    Ready --> Cancel: Esc - llama#inst_cancel()
    Ready --> Rerun: leader+llr - llama#inst_rerun()
    Ready --> Continue: leader+llc - llama#inst_continue()
    
    Accept --> [*]: Replace selection
    Cancel --> [*]: Discard result
    Rerun --> Processing: Regenerate with same instruction
    Continue --> PromptInput: Add to conversation history
    
    note right of StatusDisplay
        Request state stored in s:inst_reqs
        keyed by s:inst_req_id
    end note
```

**Sources:** [autoload/llama.vim:1356-1451](), [autoload/llama.vim:1526-1592](), [autoload/llama.vim:1711-1789]()

#### Request State Management

Each instruction request creates an entry in `s:inst_reqs` dictionary:

```
s:inst_reqs[req_id] = {
    'id': req_id,                  // Unique request identifier
    'bufnr': bufnr,                // Buffer number
    'range': [l0, l1],             // Line range of selection
    'status': 'proc'|'gen'|'ready', // Current state
    'result': '',                  // Accumulated response text
    'inst': instruction_text,      // User's instruction
    'inst_prev': messages_array,   // Conversation history
    'job': job_handle,             // Async job handle
    'n_gen': 0,                    // Token count
    'extmark': mark_id,            // Highlight extmark
    'extmark_virt': virt_mark_id   // Virtual text extmark
}
```

**Sources:** [autoload/llama.vim:1417-1431]()

For detailed instruction mode internals, see [Instruction-Based Editing](#3.2).

### Ring Buffer (Context Management)

The **Ring Buffer** system accumulates code chunks from various sources to provide rich context to the LLM without overwhelming the prompt.

#### Architecture

```mermaid
graph LR
    subgraph "Collection Sources"
        Yank["TextYankPost<br/>s:pick_chunk()"]
        BufEnter["BufEnter<br/>s:pick_chunk()"]
        BufLeave["BufLeave<br/>s:pick_chunk()"]
        BufWrite["BufWritePost<br/>s:pick_chunk()"]
        FIMPick["After FIM request<br/>s:pick_chunk()"]
    end
    
    subgraph "Processing Pipeline"
        Pick["s:pick_chunk()<br/>Random sampling<br/>Max ring_chunk_size lines"]
        Sim["s:chunk_sim()<br/>Jaccard similarity<br/>Threshold: 0.9"]
        Queue["s:ring_queued<br/>Max 16 entries<br/>FIFO overflow"]
    end
    
    subgraph "Storage"
        Ring["s:ring_chunks<br/>Max ring_n_chunks (default: 16)<br/>FIFO eviction"]
    end
    
    subgraph "Background Warming"
        Update["s:ring_update()<br/>Timer: ring_update_ms (1000ms)<br/>Normal mode only"]
        BGPost["HTTP POST n_predict=0<br/>Warm server cache"]
    end
    
    subgraph "Consumption"
        GetExtra["s:ring_get_extra()<br/>Format for server"]
        FIMReq["llama#fim() request"]
        InstReq["llama#inst() request"]
    end
    
    Yank --> Pick
    BufEnter --> Pick
    BufLeave --> Pick
    BufWrite --> Pick
    FIMPick --> Pick
    
    Pick --> Sim
    Sim -->|"Unique (< 0.9)"| Queue
    Sim -->|"Duplicate (>= 0.9)"| Discard[("Discard")]
    
    Queue -->|"Normal mode tick"| Update
    Update --> Ring
    Ring --> BGPost
    
    Ring --> GetExtra
    GetExtra --> FIMReq
    GetExtra --> InstReq
```

**Sources:** [autoload/llama.vim:416-496](), [autoload/llama.vim:514-585]()

#### Key Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `s:pick_chunk()` | [autoload/llama.vim:416-496]() | Extracts random chunk of `ring_chunk_size` lines, filters duplicates via `s:chunk_sim()` |
| `s:chunk_sim()` | [autoload/llama.vim:384-409]() | Computes Jaccard similarity between chunks (0.0 = different, 1.0 = identical) |
| `s:ring_update()` | [autoload/llama.vim:514-585]() | Timer callback that moves chunks from `s:ring_queued` to `s:ring_chunks`, sends background warming request |
| `s:ring_get_extra()` | [autoload/llama.vim:498-510]() | Formats `s:ring_chunks` for inclusion in server requests |

**Sources:** [autoload/llama.vim:384-585]()

#### Configuration

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `ring_n_chunks` | `16` | Max chunks in ring buffer (0 disables ring buffer) |
| `ring_chunk_size` | `64` | Max lines per chunk |
| `ring_scope` | `1024` | Line range around cursor for chunk gathering after FIM |
| `ring_update_ms` | `1000` | Timer interval for processing queued chunks |

**Sources:** [autoload/llama.vim:81-84]()

For detailed ring buffer mechanics, see [Context Management](#3.3).

### LRU Cache System

The **LRU Cache** stores server responses keyed by context hash, enabling instant suggestions without server roundtrips.

#### Implementation

```mermaid
graph TB
    subgraph "Cache Structure"
        Data["g:cache_data<br/>{hash: response_json}<br/>Dictionary"]
        LRU["g:cache_lru_order<br/>[hash1, hash2, ...]<br/>Ordered list"]
    end
    
    subgraph "Operations"
        Get["s:cache_get(key)<br/>Returns: v:null or response"]
        Insert["s:cache_insert(key, value)<br/>Evicts LRU if full"]
    end
    
    subgraph "Hash Generation"
        Context["prefix + middle + 'Î' + suffix"]
        SHA["sha256() VimL builtin"]
        MultiHash["Generate 4 hashes<br/>Original + 3 prefix-trimmed<br/>For scroll tolerance"]
    end
    
    Get --> Data
    Get --> LRU
    LRU -->|"Move to end (most recent)"| LRU
    
    Insert --> Data
    Insert --> LRU
    
    Data -.->|"Size check"| MaxKeys["g:llama_config.max_cache_keys<br/>Default: 250"]
    MaxKeys -.->|"If full"| Evict["Remove g:cache_lru_order[0]"]
    
    Context --> SHA
    SHA --> MultiHash
    MultiHash --> Get
    MultiHash --> Insert
```

**Sources:** [autoload/llama.vim:129-165](), [autoload/llama.vim:738-759]()

#### Multi-Hash Strategy

To handle minor cursor movements (scrolling up/down), FIM generates multiple hashes per request:

1. **Primary hash**: `sha256(prefix + middle + 'Î' + suffix)`
2. **Trimmed hashes** (up to 3): Remove first line from prefix incrementally

This allows cache hits even when the user has scrolled slightly, as long as the core context matches.

**Sources:** [autoload/llama.vim:738-759]()

#### Cache Lookup with Lookahead

The function `s:fim_try_hint()` at [autoload/llama.vim:940-1004]() implements a sophisticated cache lookup:

1. Check exact hash match
2. If miss, scan backwards up to 128 characters looking for a cached completion
3. Verify that typed characters match the beginning of the cached result
4. Trim the matching prefix from the cached result and display the remainder

This enables **speculative caching** where a single server response can satisfy multiple cursor positions.

**Sources:** [autoload/llama.vim:963-994]()

For detailed cache internals, see [Caching System](#3.4).

### Server Communication Layer

The **HTTP Communication** layer manages async requests to the llama.cpp server endpoints.

#### Dual Endpoint Architecture

```mermaid
graph TB
    subgraph "Plugin (autoload/llama.vim)"
        FIMCall["llama#fim()<br/>Line 688"]
        InstCall["llama#inst_send()<br/>Line 1453"]
    end
    
    subgraph "HTTP Request Construction"
        FIMReq["FIM Request JSON<br/>input_prefix, input_suffix<br/>input_extra, n_predict<br/>samplers, cache_prompt"]
        InstReq["Instruction Request JSON<br/>messages array<br/>stream: v:true<br/>cache_prompt"]
        
        CurlCmd["curl command array<br/>--silent --no-buffer<br/>--request POST<br/>--data '@-'"]
    end
    
    subgraph "Async Execution"
        NvimJob["Neovim: jobstart()<br/>chansend(json)<br/>chanclose(stdin)"]
        VimJob["Vim: job_start()<br/>ch_sendraw(json)<br/>ch_close_in()"]
    end
    
    subgraph "Callbacks"
        FIMResp["s:fim_on_response()<br/>Parse JSON<br/>Update cache<br/>Call s:fim_render()"]
        InstResp["s:inst_on_response()<br/>Parse streaming JSON<br/>Accumulate result<br/>Update display"]
        
        FIMExit["s:fim_on_exit()<br/>Clear s:current_job_fim"]
        InstExit["s:inst_on_exit()<br/>Set status='ready'<br/>Add to inst_prev"]
    end
    
    subgraph "llama.cpp Server"
        FIMEnd["g:llama_config.endpoint_fim<br/>Default: :8012/infill<br/>Non-streaming"]
        InstEnd["g:llama_config.endpoint_inst<br/>Default: :8012/v1/chat/completions<br/>Streaming"]
    end
    
    FIMCall --> FIMReq
    InstCall --> InstReq
    
    FIMReq --> CurlCmd
    InstReq --> CurlCmd
    
    CurlCmd --> NvimJob
    CurlCmd --> VimJob
    
    NvimJob --> FIMEnd
    NvimJob --> InstEnd
    VimJob --> FIMEnd
    VimJob --> InstEnd
    
    FIMEnd --> FIMResp
    InstEnd --> InstResp
    
    FIMResp --> FIMExit
    InstResp --> InstExit
```

**Sources:** [autoload/llama.vim:814-859](), [autoload/llama.vim:1465-1505]()

#### Job Management

- **FIM**: Single active job tracked in `s:current_job_fim` at [autoload/llama.vim:285](). New requests cancel previous job.
- **Instruction**: Multiple concurrent requests supported. Each tracked in `s:inst_reqs` dictionary keyed by `s:inst_req_id`.

**Sources:** [autoload/llama.vim:285](), [autoload/llama.vim:286-287]()

#### API Key Support

Both endpoints support optional authentication via `g:llama_config.api_key`:

```vim
" Added to curl command if configured
--header "Authorization: Bearer {api_key}"
```

**Sources:** [autoload/llama.vim:569-571](), [autoload/llama.vim:828-830](), [autoload/llama.vim:1479-1481]()

For detailed HTTP/async implementation, see [Server Communication](#3.5).

## Integration and Data Flow

### Complete FIM Request Lifecycle

```mermaid
sequenceDiagram
    participant U as "User"
    participant V as "Vim Autocmd"
    participant F as "llama#fim()"
    participant C as "s:cache_get()"
    participant R as "s:ring_get_extra()"
    participant H as "HTTP (curl)"
    participant S as "llama.cpp Server"
    participant D as "s:fim_render()"
    participant I as "s:cache_insert()"
    
    U->>V: Types 'c' (CursorMovedI)
    V->>F: auto_fim enabled
    
    F->>F: s:fim_ctx_local() extract context
    F->>C: Check sha256(prefix+middle+suffix)
    
    alt Cache Hit
        C-->>F: Return cached JSON
        F->>D: Display immediately
        D-->>U: Virtual text shown
    else Cache Miss
        F->>R: Get s:ring_chunks
        R-->>F: Array of chunk objects
        F->>F: Build request JSON
        F->>H: jobstart() with s:fim_on_response
        H->>S: POST /infill with context
        S-->>H: JSON response
        H->>F: s:fim_on_response(hashes, data)
        F->>I: Store in cache with all hashes
        F->>D: s:fim_render(pos_x, pos_y, data)
        D-->>U: Virtual text shown
        
        Note over F,D: Speculative request
        F->>F: llama#fim() with prev=content
        F->>C: Check cache for extended completion
        C-->>F: Likely cache hit from multi-hash
    end
    
    U->>F: Press Tab
    F->>F: llama#fim_accept('full')
    F->>V: setline() and append()
    F->>D: llama#fim_hide()
```

**Sources:** [autoload/llama.vim:688-878](), [autoload/llama.vim:881-918](), [autoload/llama.vim:1007-1233]()

### Complete Instruction Request Lifecycle

```mermaid
sequenceDiagram
    participant U as "User"
    participant I as "llama#inst()"
    participant B as "llama#inst_build()"
    participant S as "llama#inst_send()"
    participant H as "HTTP Stream"
    participant Srv as "llama.cpp Server"
    participant Up as "s:inst_update()"
    participant R as "s:inst_on_response()"
    
    U->>I: Visual select + :LlamaInstruct
    I->>B: Build empty instruction (warming)
    B-->>I: messages = [system_message]
    I->>H: POST n_predict=0 (warm cache)
    I->>U: input('Instruction: ')
    U-->>I: "add error handling"
    
    I->>I: Create req in s:inst_reqs[id]
    I->>Up: status='proc'
    Up->>U: Virtual lines: "Processing ..."
    
    I->>B: Build with instruction
    B-->>I: messages with system + user
    I->>S: llama#inst_send(req_id, messages)
    S->>H: jobstart() stream=true
    H->>Srv: POST /v1/chat/completions
    
    loop Streaming Tokens
        Srv-->>R: data: {delta: {content: "try"}}
        R->>R: Parse JSON, accumulate
        R->>Up: status='gen', n_gen++
        Up->>U: Virtual lines: "Generating: N tokens"
    end
    
    Srv-->>R: Connection close
    R->>R: s:inst_on_exit()
    R->>Up: status='ready'
    Up->>U: Virtual lines: Show full result
    
    alt Accept
        U->>I: Press Tab
        I->>I: llama#inst_accept()
        I->>I: s:inst_callback() - replace text
        I->>I: s:inst_remove() - cleanup
    else Continue
        U->>I: Press leader+llc
        I->>U: input('Next instruction: ')
        U-->>I: "also add logging"
        I->>B: Build with inst_prev + new instruction
        I->>S: llama#inst_send() with conversation
    end
```

**Sources:** [autoload/llama.vim:1356-1451](), [autoload/llama.vim:1453-1505](), [autoload/llama.vim:1594-1654](), [autoload/llama.vim:1656-1672]()

## Summary

The llama.vim plugin achieves high-performance local completions through four tightly integrated subsystems:

1. **FIM Subsystem**: Fast, cache-first completions with speculative execution
2. **Instruction Subsystem**: Multi-turn conversational editing with streaming display
3. **Ring Buffer**: Smart context accumulation with similarity-based deduplication
4. **LRU Cache**: Multi-hash caching strategy for scroll tolerance

All subsystems are implemented in [autoload/llama.vim]() and communicate with llama.cpp server endpoints for inference, while maintaining context and caching state locally for optimal performance.

**Sources:** [autoload/llama.vim:1-1810](), [README.md:1-196]()

---

# Page: FIM Completion System

# FIM Completion System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoload/llama.vim](autoload/llama.vim)
- [doc/llama.txt](doc/llama.txt)

</details>



## Purpose and Scope

The FIM (Fill-in-Middle) Completion System provides automatic code completion suggestions by sending the code context around the cursor to a language model server. This page documents the core FIM workflow: how context is extracted, cached, sent to the server asynchronously, and rendered as virtual text for user acceptance.

For instruction-based editing with natural language commands, see [Instruction-Based Editing](#3.2). For details on the ring buffer that provides additional context, see [Context Management](#3.3). For the LRU cache implementation, see [Caching System](#3.4).

## System Overview

The FIM system operates in a continuous cycle: when the cursor moves in insert mode, context is extracted, a cache lookup is performed, and if no cached result exists, an HTTP request is sent to the llama.cpp server. Responses are rendered as virtual text that the user can accept with configurable keybindings.

```mermaid
graph TD
    subgraph "Trigger Sources"
        AutoTrigger["CursorMovedI autocmd<br/>(auto_fim = true)"]
        ManualTrigger["keymap_fim_trigger<br/>(default: &lt;leader&gt;llf)"]
    end
    
    subgraph "Entry Points"
        FimInline["llama#fim_inline()<br/>line 669"]
        FimMain["llama#fim()<br/>line 688"]
    end
    
    subgraph "Context Extraction"
        CtxLocal["s:fim_ctx_local()<br/>line 594"]
        GetPrefix["Extract n_prefix lines<br/>before cursor"]
        GetSuffix["Extract n_suffix lines<br/>after cursor"]
    end
    
    subgraph "Cache Layer"
        HashGen["Generate SHA256 hashes<br/>line 740-750"]
        CacheGet["s:cache_get()<br/>line 155"]
        CacheHit{{"Cache Hit?"}}
        TryHint["s:fim_try_hint()<br/>line 940"]
    end
    
    subgraph "Server Communication"
        BuildRequest["Build JSON request<br/>line 783-812"]
        RingExtra["s:ring_get_extra()<br/>line 498"]
        CurlJob["curl POST to endpoint_fim<br/>line 814-859"]
        OnResponse["s:fim_on_response()<br/>line 881"]
        CacheInsert["s:cache_insert()<br/>line 135"]
    end
    
    subgraph "Rendering"
        FimRender["s:fim_render()<br/>line 1007"]
        VirtualText["nvim_buf_set_extmark()<br/>or prop_add()"]
        SetupMaps["Setup accept keymaps<br/>line 1214-1222"]
    end
    
    subgraph "User Actions"
        Accept["llama#fim_accept()<br/>line 1238"]
        Hide["llama#fim_hide()<br/>line 1284"]
    end
    
    AutoTrigger --> FimMain
    ManualTrigger --> FimInline
    FimInline --> FimMain
    
    FimMain --> CtxLocal
    CtxLocal --> GetPrefix
    CtxLocal --> GetSuffix
    
    CtxLocal --> HashGen
    HashGen --> CacheGet
    CacheGet --> CacheHit
    CacheHit -->|"Yes"| TryHint
    CacheHit -->|"No"| BuildRequest
    
    BuildRequest --> RingExtra
    BuildRequest --> CurlJob
    CurlJob --> OnResponse
    OnResponse --> CacheInsert
    OnResponse --> TryHint
    
    TryHint --> FimRender
    FimRender --> VirtualText
    FimRender --> SetupMaps
    
    VirtualText --> Accept
    VirtualText --> Hide
```

**Sources:** [autoload/llama.vim:587-1313]()

## Triggering Mechanisms

FIM completion can be triggered automatically or manually through two distinct code paths that converge at `llama#fim()`.

### Automatic Triggering

When `g:llama_config.auto_fim` is enabled (default: `v:true`), FIM is triggered on every `CursorMovedI` event. The autocmd is registered in `llama#setup_autocmds()`:

```
autocmd CursorMovedI * call llama#fim(-1, -1, v:true, [], v:true)
```

**Conditions that prevent auto-triggering:**
- More than `max_line_suffix` characters exist to the right of the cursor (default: 8)
- A FIM request is already in progress (`s:current_job_fim != v:null`)
- Vim completion popup is visible (`pumvisible()`)

### Manual Triggering

Users can manually request completion using the `keymap_fim_trigger` binding (default: `<leader>llf`). This calls `llama#fim_inline()`, which uses Vim's `inoremap <expr>` to return an empty string while triggering the FIM logic as a side effect.

**Behavior difference:** Manual triggering bypasses the `max_line_suffix` check and will hide existing suggestions if one is already shown.

**Sources:** [autoload/llama.vim:669-684](), [autoload/llama.vim:312-337](), [autoload/llama.vim:724-726]()

## Context Extraction

The `s:fim_ctx_local()` function extracts the code context around the cursor position, which is sent to the LLM as the FIM prompt.

### Context Components

```mermaid
graph LR
    subgraph "Buffer Content"
        direction TB
        BeforePrefix["Lines 1 to<br/>(pos_y - n_prefix - 1)"]
        Prefix["PREFIX<br/>n_prefix lines<br/>before cursor"]
        CurrentLine["CURRENT LINE<br/>split at cursor"]
        Suffix["SUFFIX<br/>n_suffix lines<br/>after cursor"]
        AfterSuffix["Lines (pos_y + n_suffix + 1)<br/>to end of file"]
    end
    
    subgraph "Extracted Context"
        PrefixOut["prefix:<br/>Prefix lines + line_cur_prefix"]
        MiddleOut["middle:<br/>line_cur_prefix<br/>(cursor position)"]
        SuffixOut["suffix:<br/>line_cur_suffix + Suffix lines"]
    end
    
    Prefix --> PrefixOut
    CurrentLine --> PrefixOut
    CurrentLine --> MiddleOut
    CurrentLine --> SuffixOut
    Suffix --> SuffixOut
```

### Context Structure

| Field | Description | Configuration |
|-------|-------------|---------------|
| `prefix` | Lines before cursor + current line up to cursor | `n_prefix` (default: 256 lines) |
| `middle` | Characters on current line before cursor | N/A |
| `suffix` | Characters after cursor + subsequent lines | `n_suffix` (default: 64 lines) |
| `indent` | Leading whitespace count of current line | Computed from `line_cur_prefix` |

### Special Cases

**Whitespace-only lines:** If the current line contains only whitespace, `line_cur_prefix` and `line_cur_suffix` are both set to empty strings, and `indent` is set to 0. This allows the LLM to generate the entire line content.

**Speculative requests:** When `a:prev` parameter is non-empty, context is extracted as if the previous completion was already inserted. This enables speculative generation of the next completion while the user reviews the current one.

**Sources:** [autoload/llama.vim:594-666]()

## Hash-Based Caching

The FIM system generates multiple SHA256 hashes for each cursor position to enable cache lookups even when the user has scrolled slightly from the original generation position.

### Multi-Hash Generation

```mermaid
graph TD
    subgraph "Hash Generation"
        FullCtx["prefix + middle + 'Î' + suffix"]
        Hash0["hash[0] = SHA256(full context)"]
        
        Trim1["Remove first line from prefix"]
        Hash1["hash[1] = SHA256(trimmed context)"]
        
        Trim2["Remove second line from prefix"]
        Hash2["hash[2] = SHA256(trimmed context)"]
        
        Trim3["Remove third line from prefix"]
        Hash3["hash[3] = SHA256(trimmed context)"]
    end
    
    subgraph "Cache Lookup"
        CheckCache["Check each hash in order"]
        CacheData["g:cache_data dictionary"]
        CacheLRU["g:cache_lru_order list"]
    end
    
    FullCtx --> Hash0
    Hash0 --> Trim1
    Trim1 --> Hash1
    Hash1 --> Trim2
    Trim2 --> Hash2
    Hash2 --> Trim3
    Trim3 --> Hash3
    
    Hash0 --> CheckCache
    Hash1 --> CheckCache
    Hash2 --> CheckCache
    Hash3 --> CheckCache
    
    CheckCache --> CacheData
    CheckCache --> CacheLRU
```

The multi-hash approach allows cache hits when the user has scrolled down 1-3 lines from where a completion was originally generated. The separator `'Î'` ensures that prefix and suffix boundaries are preserved.

### Retrospective Cache Lookup

When no exact cache hit exists, `s:fim_try_hint()` performs a retrospective search by checking the previous 128 characters to see if a cached completion exists at position `(x-i, y)`. If found, it verifies that the typed characters match the first `i` characters of the cached completion and adjusts the result accordingly.

**Sources:** [autoload/llama.vim:738-758](), [autoload/llama.vim:960-994]()

## Server Request Process

### Request Construction

The FIM request is built as a JSON payload conforming to the llama.cpp `/infill` endpoint specification:

```mermaid
graph TD
    subgraph "Request Fields"
        InputPrefix["input_prefix:<br/>local prefix context"]
        InputSuffix["input_suffix:<br/>local suffix context"]
        InputExtra["input_extra:<br/>ring buffer chunks"]
        Prompt["prompt:<br/>middle (cursor position)"]
        NPred["n_predict:<br/>max tokens to generate"]
        Samplers["samplers:<br/>[top_k, top_p, infill]"]
        Cache["cache_prompt: true<br/>t_max_predict_ms"]
    end
    
    subgraph "Ring Buffer Integration"
        RingGet["s:ring_get_extra()"]
        ChunkSim["Filter similar chunks<br/>similarity &gt; 0.5"]
        RingChunks["s:ring_chunks array"]
    end
    
    subgraph "Request Tuning"
        FirstReq{{"First Request?"}}
        Timeout250["t_max_predict_ms = 250ms"]
        TimeoutFull["t_max_predict_ms = 1000ms"]
    end
    
    RingGet --> RingChunks
    RingChunks --> ChunkSim
    ChunkSim --> InputExtra
    
    InputPrefix --> JSONPayload["JSON Request Payload"]
    InputSuffix --> JSONPayload
    InputExtra --> JSONPayload
    Prompt --> JSONPayload
    NPred --> JSONPayload
    Samplers --> JSONPayload
    Cache --> JSONPayload
    
    FirstReq -->|"Yes"| Timeout250
    FirstReq -->|"No"| TimeoutFull
    Timeout250 --> JSONPayload
    TimeoutFull --> JSONPayload
```

**Key Request Parameters:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `id_slot` | `0` | Server slot identifier |
| `n_predict` | `g:llama_config.n_predict` (default: 128) | Maximum tokens to generate |
| `top_k` | `40` | Top-K sampling parameter |
| `top_p` | `0.90` | Top-P (nucleus) sampling parameter |
| `n_indent` | Computed indent level | Hint for indentation-aware generation |
| `cache_prompt` | `v:true` | Enable server-side KV cache reuse |
| `t_max_predict_ms` | 250ms (first) / 1000ms (speculative) | Time limit for generation |
| `response_fields` | List of timing fields | Metadata to return for performance display |

### Asynchronous Execution

Requests are sent asynchronously using Vim's job system. The implementation differs between Neovim and Vim 9.1+:

**Neovim:**
```
jobstart(curl_command, {
    'on_stdout': s:fim_on_response,
    'on_exit': s:fim_on_exit,
    'stdout_buffered': v:true
})
```

**Vim 9.1+:**
```
job_start(curl_command, {
    'out_cb': s:fim_on_response,
    'exit_cb': s:fim_on_exit
})
```

The `s:current_job_fim` variable tracks the active job. If a new FIM request is triggered while one is in progress, the existing job is stopped and a debounced timer schedules the new request after 100ms.

**Sources:** [autoload/llama.vim:783-878](), [autoload/llama.vim:700-709]()

## Response Processing

### Response Callback

The `s:fim_on_response()` function processes the JSON response from the server:

```mermaid
graph TD
    subgraph "Response Validation"
        RawData["Raw JSON string"]
        FastCheck["Fast validation:<br/>starts with '{' and<br/>contains '\"content\":'"]
        JSONDecode["json_decode(raw)"]
        ValidJSON{{"Valid JSON?"}}
    end
    
    subgraph "Cache Update"
        StoreAll["Store in cache with<br/>all generated hashes"]
        UpdateLRU["Update LRU order"]
    end
    
    subgraph "Display Logic"
        CheckShown{{"Hint already<br/>shown?"}}
        CanAccept{{"can_accept<br/>flag true?"}}
        TryHint["s:fim_try_hint()"]
    end
    
    RawData --> FastCheck
    FastCheck --> JSONDecode
    JSONDecode --> ValidJSON
    ValidJSON -->|"Yes"| StoreAll
    ValidJSON -->|"No"| Discard["Discard response"]
    
    StoreAll --> UpdateLRU
    UpdateLRU --> CheckShown
    
    CheckShown -->|"No"| TryHint
    CheckShown -->|"Yes"| CanAccept
    CanAccept -->|"No"| TryHint
    CanAccept -->|"Yes"| Skip["Skip rendering<br/>(already displayed)"]
```

**Fast validation optimization:** Before attempting JSON decode, the response is checked with regex patterns `^\s*{` and `\v"content"\s*:"` to quickly reject invalid responses without the overhead of full JSON parsing.

**Speculative FIM:** After rendering a non-speculative completion, `s:fim_try_hint()` automatically triggers a speculative FIM request with `s:fim_data['content']` as the `prev` parameter. This pre-generates the next suggestion in case the user accepts the current one.

**Sources:** [autoload/llama.vim:881-918](), [autoload/llama.vim:893-896](), [autoload/llama.vim:1000-1003]()

## Virtual Text Rendering

The `s:fim_render()` function displays the completion suggestion as virtual text (ghost text) using either Neovim's extmarks or Vim's text properties.

### Rendering Pipeline

```mermaid
graph TD
    subgraph "Content Processing"
        JSONContent["response.content"]
        SplitLines["Split by newline"]
        TrimTrailing["Remove trailing empty lines"]
        DedupeLogic["Deduplication filters"]
    end
    
    subgraph "Deduplication Checks"
        CheckEmpty["If only whitespace:<br/>can_accept = false"]
        CheckSuffix["If repeats line_cur_suffix:<br/>truncate to empty"]
        CheckNextLine["If repeats next non-empty line:<br/>truncate"]
        CheckMiddleRepeat["If middle lines repeat buffer:<br/>truncate"]
    end
    
    subgraph "Display Rendering"
        NvimPath["Neovim:<br/>nvim_buf_set_extmark()"]
        VimPath["Vim 9.1+:<br/>prop_add()"]
        
        FirstLine["First line:<br/>overlay at cursor"]
        RestLines["Remaining lines:<br/>virt_lines / text_align below"]
        
        InfoDisplay["Performance info:<br/>inline or statusline"]
    end
    
    subgraph "Accept Setup"
        MapFull["Map keymap_fim_accept_full:<br/>llama#fim_accept('full')"]
        MapLine["Map keymap_fim_accept_line:<br/>llama#fim_accept('line')"]
        MapWord["Map keymap_fim_accept_word:<br/>llama#fim_accept('word')"]
    end
    
    JSONContent --> SplitLines
    SplitLines --> TrimTrailing
    TrimTrailing --> DedupeLogic
    
    DedupeLogic --> CheckEmpty
    DedupeLogic --> CheckSuffix
    DedupeLogic --> CheckNextLine
    DedupeLogic --> CheckMiddleRepeat
    
    CheckEmpty --> NvimPath
    CheckSuffix --> NvimPath
    CheckNextLine --> NvimPath
    CheckMiddleRepeat --> NvimPath
    
    NvimPath --> FirstLine
    VimPath --> FirstLine
    FirstLine --> RestLines
    RestLines --> InfoDisplay
    
    InfoDisplay --> MapFull
    MapFull --> MapLine
    MapLine --> MapWord
```

### Deduplication Logic

The rendering function implements several heuristics to avoid showing redundant suggestions:

| Check | Condition | Action |
|-------|-----------|--------|
| Empty suggestion | `content == [""]` | Set `can_accept = v:false` |
| Repeats suffix | `content[0] == line_cur_suffix` | Truncate to empty |
| Repeats next line | First line matches next non-empty buffer line | Truncate |
| Repeats middle chunk | Multi-line suggestion repeats subsequent buffer lines | Truncate |
| Only whitespace | Final content contains only whitespace | Set `can_accept = v:false` |

These checks prevent the LLM from regenerating code that already exists in the buffer, which commonly occurs when the ring buffer contains context from the current file.

### Virtual Text Implementation

**Neovim (extmarks):**
```
nvim_buf_set_extmark(bufnr, namespace, line, col, {
    'virt_text': [[content[0], 'llama_hl_fim_hint']],
    'virt_text_pos': 'overlay'
})
nvim_buf_set_extmark(bufnr, namespace, line, 0, {
    'virt_lines': [[content[1:], 'llama_hl_fim_hint']]
})
```

**Vim 9.1+ (text properties):**
```
prop_add(line, col + 1, {
    'type': 'llama_hl_fim_hint',
    'text': content[0],
    'text_align': 'below'
})
```

**Sources:** [autoload/llama.vim:1007-1233](), [autoload/llama.vim:1088-1124](), [autoload/llama.vim:1178-1211]()

## Performance Information Display

When `g:llama_config.show_info` is enabled, timing information is displayed alongside the suggestion.

### Information Fields

The info message is constructed from the response metadata:

```
Format: c: {cached} r: {ring}/{max} e: {evict} q: {queued}/16 C: {cache}/{max} | p: {prompt} | g: {predict}
```

| Field | Meaning |
|-------|---------|
| `c` | Number of tokens cached by server |
| `r` | Ring buffer chunks used / max configured |
| `e` | Number of chunks evicted due to similarity |
| `q` | Queued chunks awaiting background processing |
| `C` | Cache entries stored / max cache keys |
| `p` | Prompt processing: token count (time, tokens/sec) |
| `g` | Generation: token count (time, tokens/sec) |

### Display Modes

| Mode | `show_info` | Behavior |
|------|-------------|----------|
| Disabled | `0` | No info displayed |
| Statusline | `1` | Set `&statusline` to info message |
| Inline | `2` | Append to virtual text with `llama_hl_fim_info` highlight |

**Truncation warning:** If `truncated` field is true in the response, a warning message indicates the server context is full and suggests increasing server context size or reducing `ring_n_chunks`.

**Sources:** [autoload/llama.vim:1149-1175]()

## Acceptance Workflows

The `llama#fim_accept()` function provides three granular levels of acceptance, controlled by the `accept_type` parameter.

### Acceptance Types

```mermaid
graph TD
    subgraph "Accept Full"
        FullAction["Insert entire suggestion"]
        FullFirstLine["Set current line:<br/>prefix + content[0]"]
        FullRestLines["Append content[1:]<br/>below current line"]
        FullCursor["Move cursor to end<br/>of last line"]
    end
    
    subgraph "Accept Line"
        LineAction["Insert first line only"]
        LineFirstLine["Set current line:<br/>prefix + content[0]"]
        LineCursor["Move cursor to end<br/>of first line"]
        LineEnter["If multi-line suggestion:<br/>feedkeys CR"]
    end
    
    subgraph "Accept Word"
        WordAction["Insert first word only"]
        WordExtract["Extract first word:<br/>matchstr(content[0], '^\\s*\\S+')"]
        WordInsert["Insert word + suffix"]
        WordCursor["Move cursor to end<br/>of word"]
    end
    
    subgraph "Cleanup"
        Hide["llama#fim_hide()"]
        ClearVirtText["Clear virtual text"]
        UnmapKeys["Remove accept keymaps"]
    end
    
    FullAction --> FullFirstLine
    FullFirstLine --> FullRestLines
    FullRestLines --> FullCursor
    FullCursor --> Hide
    
    LineAction --> LineFirstLine
    LineFirstLine --> LineCursor
    LineCursor --> LineEnter
    LineEnter --> Hide
    
    WordAction --> WordExtract
    WordExtract --> WordInsert
    WordInsert --> WordCursor
    WordCursor --> Hide
    
    Hide --> ClearVirtText
    ClearVirtText --> UnmapKeys
```

### Acceptance Behavior

| Type | Default Keymap | Behavior |
|------|----------------|----------|
| `'full'` | `<Tab>` | Inserts all lines, moves cursor to end of suggestion |
| `'line'` | `<S-Tab>` | Inserts first line, moves cursor to end of first line, simulates Enter if multi-line |
| `'word'` | `<leader>ll]` | Extracts first word (including leading whitespace), moves cursor to end of word |

**Word extraction:** The pattern `^\s*\S+` matches optional leading whitespace followed by the first sequence of non-whitespace characters. This ensures indentation is preserved when accepting word-by-word.

**Buffer modification:** Acceptance uses `setline()` for the current line and `append()` for additional lines. The original suffix of the current line is preserved in all modes.

**Sources:** [autoload/llama.vim:1238-1282]()

## State Management

### FIM State Variables

The plugin maintains several module-level variables to track FIM state:

```mermaid
graph TD
    subgraph "Global State"
        Enabled["s:llama_enabled<br/>Plugin enabled flag"]
        CurrentJob["s:current_job_fim<br/>Active async job handle"]
        TimerFim["s:timer_fim<br/>Debounce timer ID"]
        LastMove["s:t_last_move<br/>Last cursor movement time"]
    end
    
    subgraph "Display State"
        HintShown["s:fim_hint_shown<br/>Virtual text visible flag"]
        FimData["s:fim_data<br/>Current suggestion data"]
        IndentLast["s:indent_last<br/>Last accepted indent level"]
    end
    
    subgraph "FIM Data Dictionary"
        PosX["pos_x: cursor column"]
        PosY["pos_y: cursor line"]
        LineCur["line_cur: current line text"]
        CanAccept["can_accept: acceptability flag"]
        Content["content: suggestion lines"]
    end
    
    Enabled -.->|"Controls"| CurrentJob
    CurrentJob -.->|"Tracks"| TimerFim
    
    HintShown -.->|"Guards"| FimData
    FimData --> PosX
    FimData --> PosY
    FimData --> LineCur
    FimData --> CanAccept
    FimData --> Content
```

### State Transitions

| State | Condition | Next State |
|-------|-----------|------------|
| Idle | Cursor moves in insert mode | Request sent |
| Request pending | Response received | Hint shown |
| Hint shown | Accept keymap pressed | Idle |
| Hint shown | Cursor moves | Idle (hint hidden) |
| Hint shown | Manual trigger | Idle (hint hidden) |
| Request pending | New request triggered | Request pending (debounced) |

**Debouncing:** When a FIM request is in progress and a new one is triggered, the new request is delayed by 100ms using `timer_start()`. This prevents request flooding during rapid cursor movement.

**Hide triggers:** Virtual text is automatically hidden on:
- `InsertLeavePre` - exiting insert mode
- `CompleteChanged` - Vim's native completion popup changes
- `CursorMoved` / `CursorMovedI` - cursor movement (via `s:on_move()`)

**Sources:** [autoload/llama.vim:271-287](), [autoload/llama.vim:700-709](), [autoload/llama.vim:312-326]()

## Integration with Ring Buffer

FIM requests include ring buffer chunks as extra context to improve suggestion quality. The integration involves two key mechanisms:

### Chunk Filtering

Before including ring chunks in the FIM request, similar chunks are evicted to prevent the LLM from repeating existing code:

```mermaid
graph TD
    GetText["Extract context around cursor<br/>(ring_chunk_size/2 lines)"]
    CreateChunk["Create chunk from text"]
    
    subgraph "Similarity Check"
        IterateRing["For each chunk in s:ring_chunks"]
        CheckSim["s:chunk_sim(chunk, current)"]
        SimThreshold{{"Similarity &gt; 0.5?"}}
        Evict["Remove chunk<br/>s:ring_n_evict++"]
    end
    
    GetExtra["s:ring_get_extra()"]
    BuildRequest["Add to input_extra field"]
    
    GetText --> CreateChunk
    CreateChunk --> IterateRing
    IterateRing --> CheckSim
    CheckSim --> SimThreshold
    SimThreshold -->|"Yes"| Evict
    SimThreshold -->|"No"| Next["Next chunk"]
    
    Evict --> GetExtra
    Next --> GetExtra
    GetExtra --> BuildRequest
```

**Similarity computation:** Uses Jaccard similarity on word tokens: `2 * common_words / (tokens0 + tokens1)`. Threshold of 0.5 means half the words must be shared to trigger eviction.

### Background Chunk Collection

When the cursor moves significantly (more than 32 lines from last pick), FIM automatically collects additional context:

**Prefix chunk:** Lines from `pos_y - ring_scope` to `pos_y - n_prefix`  
**Suffix chunk:** Lines from `pos_y + n_suffix` to `pos_y + n_suffix + ring_chunk_size`

These chunks are queued via `s:pick_chunk()` and processed by the background `s:ring_update()` timer, which pre-warms the server cache.

**Sources:** [autoload/llama.vim:765-879](), [autoload/llama.vim:384-409](), [autoload/llama.vim:862-877]()

## Configuration Reference

### FIM-Specific Settings

| Setting | Default | Description |
|---------|---------|-------------|
| `endpoint_fim` | `http://127.0.0.1:8012/infill` | llama.cpp server FIM endpoint |
| `model_fim` | `''` (empty) | Optional model name for multi-model servers |
| `n_prefix` | `256` | Lines to include before cursor |
| `n_suffix` | `64` | Lines to include after cursor |
| `n_predict` | `128` | Maximum tokens to generate |
| `t_max_predict_ms` | `1000` | Timeout for prediction phase |
| `auto_fim` | `v:true` | Auto-trigger on cursor movement |
| `max_line_suffix` | `8` | Auto-trigger threshold (chars to right) |
| `show_info` | `2` | Info display mode (0=off, 1=statusline, 2=inline) |

### FIM Keymaps

| Setting | Default | Function |
|---------|---------|----------|
| `keymap_fim_trigger` | `<leader>llf` | Manual FIM trigger |
| `keymap_fim_accept_full` | `<Tab>` | Accept entire suggestion |
| `keymap_fim_accept_line` | `<S-Tab>` | Accept first line |
| `keymap_fim_accept_word` | `<leader>ll]` | Accept first word |

**Empty string disables:** Setting any keymap to `''` disables that binding.

**Sources:** [autoload/llama.vim:16-96]()

---

# Page: Instruction-Based Editing

# Instruction-Based Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autoload/llama.vim](autoload/llama.vim)
- [doc/llama.txt](doc/llama.txt)

</details>



## Purpose and Scope

This page provides a technical explanation of the instruction-based editing subsystem in llama.vim. Instruction mode enables users to modify selected text using natural language commands, with support for streaming responses, multi-turn conversations, and iterative refinement through actions like accept, rerun, and continue.

For automatic code completion, see [FIM Completion System](#3.1). For context management that feeds both systems, see [Context Management](#3.3). For server communication details, see [Server Communication](#3.5).

## Overview

Instruction-based editing provides an explicit, user-driven workflow for applying LLM-powered transformations to selected text. Unlike FIM completion which operates automatically, instruction mode requires the user to:

1. Select a range of text (visual mode)
2. Invoke the instruction command (`:LlamaInstruct` or `<leader>lli`)
3. Provide a natural language instruction
4. Review the streaming result displayed as virtual text
5. Take action: accept, cancel, rerun, or continue with another instruction

The system maintains conversational context, enabling multi-turn refinement where each instruction builds upon previous results.

**Sources:** [autoload/llama.vim:1315-1789](), [README.md:11-16]()

## System Architecture

```mermaid
graph TB
    subgraph "User Interaction Layer"
        UserSelect["User selects text<br/>Visual mode"]
        UserTrigger["Trigger: :LlamaInstruct<br/>or keymap_inst_trigger"]
        UserPrompt["Input dialog:<br/>input('Instruction: ')"]
        UserActions["User Actions:<br/>accept/cancel/rerun/continue"]
    end
    
    subgraph "Core Functions"
        LlamaInst["llama#inst(l0, l1)<br/>Entry point<br/>lines 1356-1451"]
        InstBuild["llama#inst_build()<br/>Message builder<br/>lines 1319-1354"]
        InstSend["llama#inst_send()<br/>HTTP sender<br/>lines 1453-1505"]
        InstUpdate["s:inst_update()<br/>Visual display<br/>lines 1526-1592"]
    end
    
    subgraph "Action Handlers"
        InstAccept["llama#inst_accept()<br/>lines 1711-1727"]
        InstCancel["llama#inst_cancel()<br/>lines 1729-1738"]
        InstRerun["llama#inst_rerun()<br/>lines 1740-1760"]
        InstContinue["llama#inst_continue()<br/>lines 1762-1789"]
    end
    
    subgraph "Request State Management"
        InstReqs["s:inst_reqs{}<br/>Active requests"]
        ReqState["Request State:<br/>id, bufnr, range, status<br/>result, inst, inst_prev<br/>job, n_gen, extmark"]
    end
    
    subgraph "Async Processing"
        OnResponse["s:inst_on_response()<br/>Stream handler<br/>lines 1594-1654"]
        OnExit["s:inst_on_exit()<br/>Completion handler<br/>lines 1656-1672"]
        Callback["s:inst_callback()<br/>Apply to buffer<br/>lines 1693-1709"]
    end
    
    subgraph "Server & Context"
        RingBuffer["s:ring_get_extra()<br/>Context chunks"]
        Endpoint["endpoint_inst<br/>/v1/chat/completions"]
        StreamResp["Streaming JSON<br/>SSE format"]
    end
    
    UserSelect --> UserTrigger
    UserTrigger --> LlamaInst
    LlamaInst --> UserPrompt
    UserPrompt --> InstBuild
    InstBuild --> RingBuffer
    InstBuild --> InstSend
    
    InstSend --> Endpoint
    Endpoint --> StreamResp
    StreamResp --> OnResponse
    OnResponse --> InstUpdate
    OnResponse --> ReqState
    OnExit --> ReqState
    
    LlamaInst --> ReqState
    ReqState --> InstReqs
    
    InstUpdate --> UserActions
    UserActions --> InstAccept
    UserActions --> InstCancel
    UserActions --> InstRerun
    UserActions --> InstContinue
    
    InstAccept --> Callback
    InstRerun --> InstSend
    InstContinue --> InstBuild
    InstContinue --> InstSend
```

**Sources:** [autoload/llama.vim:1315-1789]()

## Request State Machine

The instruction system tracks each request through a state machine with three primary states:

```mermaid
stateDiagram-v2
    [*] --> Idle
    
    Idle --> SelectText: "User selects range"
    SelectText --> PromptUser: "Trigger :LlamaInstruct"
    PromptUser --> Processing: "User enters instruction"
    
    state Processing {
        [*] --> WarmupSent: "Send n_predict=0 warmup"
        WarmupSent --> StreamReq: "Send streaming request"
        StreamReq --> proc: "status = 'proc'"
    }
    
    Processing --> Generating: "First token received"
    
    state Generating {
        [*] --> gen: "status = 'gen'"
        gen --> gen: "Accumulate tokens<br/>Update n_gen counter"
    }
    
    Generating --> Ready: "Stream complete"
    
    state Ready {
        [*] --> ready: "status = 'ready'"
        ready --> ShowResult: "Display full result"
    }
    
    Ready --> Applied: "Tab: llama#inst_accept()"
    Ready --> Idle: "Esc: llama#inst_cancel()"
    Ready --> Processing: "leader+llr: llama#inst_rerun()"
    Ready --> PromptUser: "leader+llc: llama#inst_continue()"
    
    Applied --> Idle
    
    note right of Processing
        Virtual text shows:
        - Endpoint
        - Model
        - Instruction
        - "Processing ..."
    end note
    
    note right of Generating
        Virtual text shows:
        - Token count
        - Preview text
        - "Generating: N tokens"
    end note
    
    note right of Ready
        Virtual text shows:
        - Full result
        - Awaiting user action
    end note
```

**Sources:** [autoload/llama.vim:1421-1429](), [autoload/llama.vim:1526-1592]()

## Request Data Structure

Each active instruction request is stored in the `s:inst_reqs` dictionary with a unique ID:

| Field | Type | Purpose |
|-------|------|---------|
| `id` | Number | Unique request identifier, incrementing counter |
| `bufnr` | Number | Buffer number where request originated |
| `range` | List `[l0, l1]` | Line range of selected text |
| `status` | String | Current state: `'proc'`, `'gen'`, or `'ready'` |
| `result` | String | Accumulated response content |
| `inst` | String | Current instruction text |
| `inst_prev` | List | Message history for multi-turn conversations |
| `job` | Job | Async job handle for stream processing |
| `n_gen` | Number | Count of tokens generated |
| `extmark` | Number | Extmark ID for highlighting selected range |
| `extmark_virt` | Number | Extmark ID for virtual text display |

**Sources:** [autoload/llama.vim:1417-1429]()

## Message Building and Context

The `llama#inst_build()` function constructs the message payload sent to the LLM server. It follows the OpenAI-compatible chat completions format with a system message and user messages.

```mermaid
graph TB
    subgraph "Context Extraction"
        GetPrefix["getline(l0 - n_prefix, l0 - 1)<br/>Lines before selection"]
        GetSelection["getline(l0, l1)<br/>Selected text"]
        GetSuffix["getline(l1 + 1, l1 + n_suffix)<br/>Lines after selection"]
        GetExtra["s:ring_get_extra()<br/>Ring buffer chunks"]
    end
    
    subgraph "System Message Construction"
        SysPrompt["System Prompt:<br/>'You are a text-editing assistant...'"]
        Payload["JSON Payload:<br/>{CONTEXT, PREFIX, SELECTION, SUFFIX}"]
        SysMsg["System Message:<br/>{role: 'system', content: ...}"]
    end
    
    subgraph "User Message Construction"
        UserInst["User Instruction:<br/>'INSTRUCTION: ' + inst"]
        UserMsg["User Message:<br/>{role: 'user', content: ...}"]
    end
    
    subgraph "Message Array"
        Messages["messages = [<br/>  system_message,<br/>  ...inst_prev,<br/>  user_message<br/>]"]
    end
    
    GetPrefix --> Payload
    GetSelection --> Payload
    GetSuffix --> Payload
    GetExtra --> Payload
    
    SysPrompt --> SysMsg
    Payload --> SysMsg
    
    UserInst --> UserMsg
    
    SysMsg --> Messages
    UserMsg --> Messages
```

### System Prompt Structure

The system prompt at [autoload/llama.vim:1327-1333]() instructs the LLM:

```
You are a text-editing assistant. Respond ONLY with the result of applying 
INSTRUCTION to SELECTION given the CONTEXT. Maintain the existing text 
indentation. Do not add extra code blocks. Respond only with the modified 
block. If the INSTRUCTION is a question, answer it directly. Do not output 
any extra separators. Consider the local context before (PREFIX) and after 
(SUFFIX) the SELECTION.
```

The context payload includes:
- **CONTEXT**: Concatenated ring buffer chunks providing broader file context
- **PREFIX**: `n_prefix` lines before the selection
- **SELECTION**: The selected text to be edited
- **SUFFIX**: `n_suffix` lines after the selection

### Multi-Turn Conversation Support

For continuation requests, `llama#inst_build()` accepts an `inst_prev` parameter containing the previous message history. This enables conversational refinement where each instruction builds on prior results.

**Sources:** [autoload/llama.vim:1319-1354]()

## Entry Point and Warmup

The `llama#inst()` function serves as the entry point when the user triggers instruction mode:

```mermaid
sequenceDiagram
    participant U as User
    participant I as llama#inst()
    participant W as Warmup Request
    participant S as Server
    participant P as input() Prompt
    participant R as Request State
    
    U->>I: :LlamaInstruct on range [l0, l1]
    
    Note over I,W: Send warmup with n_predict=0
    I->>W: Build messages with empty instruction
    W->>S: POST /v1/chat/completions<br/>cache_prompt=true, n_predict=0
    
    Note over S: Server processes context<br/>warms cache, returns immediately
    
    Note over I,P: Warmup runs async while user types
    I->>P: input('Instruction: ')
    P-->>U: Display input dialog
    U-->>P: Enter instruction text
    
    alt User cancels (empty input)
        P-->>I: return empty
        I-->>U: Exit function
    else User provides instruction
        P-->>I: return instruction
        
        I->>R: Create request state<br/>req_id, bufnr, range, status='proc'
        I->>R: Store in s:inst_reqs[req_id]
        
        Note over I: Highlight selected range<br/>with llama_hl_inst_src
        
        I->>R: Build inst_prev messages
        I->>I: Call llama#inst_send(req_id, inst_prev)
    end
```

The warmup request at [autoload/llama.vim:1361-1402]() uses `n_predict: 0` to prime the server's KV cache with the context while the user types their instruction. This dramatically reduces latency when the actual generation request is sent.

**Sources:** [autoload/llama.vim:1356-1451]()

## Streaming Request and Response Handling

### Request Configuration

The `llama#inst_send()` function at [autoload/llama.vim:1453-1505]() sends streaming requests to the server with these parameters:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `messages` | Array | Full conversation history |
| `min_p` | 0.1 | Minimum probability threshold |
| `temperature` | 0.1 | Low temperature for focused output |
| `samplers` | `["min_p", "temperature"]` | Sampling strategy |
| `stream` | `true` | Enable streaming responses |
| `cache_prompt` | `true` | Reuse cached context |

### Streaming Response Format

The server returns Server-Sent Events (SSE) with `data:` prefixed JSON lines. The response handler at [autoload/llama.vim:1594-1654]() processes each chunk:

```mermaid
graph TB
    subgraph "Raw Stream Data"
        RawLines["Raw lines from stdout/out_cb"]
        SSEParse["Strip 'data: ' prefix"]
    end
    
    subgraph "JSON Processing"
        JSONDecode["json_decode(line)"]
        GetChoices["response.choices[0]"]
    end
    
    subgraph "Content Extraction"
        CheckDelta{"Has 'delta' key?<br/>(stream=true)"}
        CheckMessage{"Has 'message' key?<br/>(stream=false)"}
        ExtractDelta["delta.content"]
        ExtractMessage["message.content"]
    end
    
    subgraph "State Update"
        AccumResult["req.result += content"]
        IncrGen["req.n_gen++"]
        UpdateStatus["s:inst_update(req_id, 'gen')"]
    end
    
    RawLines --> SSEParse
    SSEParse --> JSONDecode
    JSONDecode --> GetChoices
    GetChoices --> CheckDelta
    CheckDelta -->|Yes| ExtractDelta
    CheckDelta -->|No| CheckMessage
    CheckMessage -->|Yes| ExtractMessage
    
    ExtractDelta --> AccumResult
    ExtractMessage --> AccumResult
    AccumResult --> IncrGen
    IncrGen --> UpdateStatus
```

The handler accumulates content incrementally and updates the visual display after each chunk, providing real-time feedback to the user.

**Sources:** [autoload/llama.vim:1453-1505](), [autoload/llama.vim:1594-1654]()

## Visual Feedback System

The `s:inst_update()` function at [autoload/llama.vim:1526-1592]() manages virtual text display that shows the request status and result:

### Status Display Variants

#### Processing State (`'proc'`)
```
=====================================
Endpoint:    http://127.0.0.1:8012/v1/chat/completions
Model:       gpt-oss-120b
Instruction: Refactor this function to use async/await
Processing ...
=====================================
```

#### Generating State (`'gen'`)
```
=====================================
Endpoint:    http://127.0.0.1:8012/v1/chat/completions
Model:       gpt-oss-120b
Instruction: Refactor this function to use async/await
Generating:    42 tokens | async function processData() {
=====================================
```

#### Ready State (`'ready'`)
```
=====================================
async function processData() {
  const result = await fetchData();
  return await transformData(result);
}
=====================================
```

### Implementation Details

The display uses Neovim's extmark API with `virt_lines` to show non-intrusive virtual text below the selected range. Highlight groups provide color-coded status:

- **`llama_hl_inst_virt_proc`**: Green, during initial processing
- **`llama_hl_inst_virt_gen`**: Green, while generating tokens
- **`llama_hl_inst_virt_ready`**: Orange, when awaiting user action

The selected source text is highlighted with **`llama_hl_inst_src`** (dark brown background) to clearly indicate the target range.

### Position Tracking

The function `llama#inst_update_pos()` at [autoload/llama.vim:1507-1524]() queries the extmark position before each update, handling cases where the buffer has been edited and line numbers have shifted.

**Sources:** [autoload/llama.vim:1526-1592](), [autoload/llama.vim:8-14]()

## User Actions

Once a request reaches the `'ready'` state, users can take four actions:

### Accept (`llama#inst_accept()`)

```mermaid
graph LR
    Check["Check cursor line<br/>in request range"]
    Delete["deletebufline(bufnr, l0, l1)<br/>Remove original text"]
    Insert["append(l0 - 1, result_lines)<br/>Insert new text"]
    Remove["s:inst_remove(req_id)<br/>Clean up state"]
    
    Check --> Delete
    Delete --> Insert
    Insert --> Remove
```

Accepts the generated result by:
1. Deleting the original selected lines
2. Inserting the result lines at that position
3. Removing the request from `s:inst_reqs` and clearing extmarks

Default keymap: `<Tab>` (configurable via `keymap_inst_accept`)

**Sources:** [autoload/llama.vim:1711-1727](), [autoload/llama.vim:1693-1709]()

### Cancel (`llama#inst_cancel()`)

Discards the result and removes all visual feedback. Checks if the cursor is within the request range, then calls `s:inst_remove()` to stop the job and delete extmarks.

Default keymap: `<Esc>` (configurable via `keymap_inst_cancel`)

**Sources:** [autoload/llama.vim:1729-1738]()

### Rerun (`llama#inst_rerun()`)

```mermaid
sequenceDiagram
    participant U as User
    participant R as llama#inst_rerun()
    participant S as Request State
    participant IS as llama#inst_send()
    
    U->>R: Trigger rerun on ready request
    R->>S: Reset req.result = ''
    R->>S: Set req.status = 'proc'
    R->>S: Reset req.n_gen = 0
    R->>S: Remove last message from inst_prev
    
    Note over S: Assistant's previous response removed<br/>User instruction remains
    
    R->>IS: Call llama#inst_send(req_id, inst_prev)
    IS->>U: New generation begins
```

Reruns the same instruction with fresh generation. This is useful when:
- The first result was unsatisfactory
- The LLM hallucinated or made an error
- User wants a different variation

Default keymap: `<leader>llr` (configurable via `keymap_inst_rerun`)

**Sources:** [autoload/llama.vim:1740-1760]()

### Continue (`llama#inst_continue()`)

```mermaid
sequenceDiagram
    participant U as User
    participant C as llama#inst_continue()
    participant P as input() Prompt
    participant B as llama#inst_build()
    participant S as llama#inst_send()
    
    U->>C: Trigger continue on ready request
    C->>P: input('Next instruction: ')
    P-->>U: Display input dialog
    U-->>P: Enter follow-up instruction
    
    alt User cancels (empty)
        P-->>C: return
    else User provides instruction
        C->>C: Reset req.result = ''
        C->>C: Set req.status = 'proc'
        C->>C: Update req.inst
        C->>C: Reset req.n_gen = 0
        
        Note over C,B: Keep inst_prev with assistant response
        C->>B: Build new messages:<br/>inst_prev + new user message
        B-->>C: Return extended messages
        
        C->>S: llama#inst_send(req_id, messages)
        S-->>U: New generation begins
    end
```

Enables multi-turn conversation by:
1. Preserving the full message history including the assistant's previous response
2. Appending a new user instruction
3. Sending the extended conversation to the server

This allows iterative refinement like:
- First instruction: "Add error handling"
- Continue: "Now add logging"
- Continue: "Make it more concise"

Default keymap: `<leader>llc` (configurable via `keymap_inst_continue`)

**Sources:** [autoload/llama.vim:1762-1789]()

## Multi-Turn Conversation Flow

```mermaid
graph TB
    subgraph "Turn 1: Initial Instruction"
        T1_Select["Select text"]
        T1_Inst["Instruction: 'Add comments'"]
        T1_Msg["messages = [<br/>  {system},<br/>  {user: 'Add comments'}<br/>]"]
        T1_Result["Result: Commented code"]
    end
    
    subgraph "Turn 2: Continue"
        T2_Continue["Action: Continue"]
        T2_Inst["Instruction: 'Make them more detailed'"]
        T2_Msg["messages = [<br/>  {system},<br/>  {user: 'Add comments'},<br/>  {assistant: commented_code},<br/>  {user: 'Make them more detailed'}<br/>]"]
        T2_Result["Result: Detailed comments"]
    end
    
    subgraph "Turn 3: Continue"
        T3_Continue["Action: Continue"]
        T3_Inst["Instruction: 'Add docstrings too'"]
        T3_Msg["messages = [<br/>  {system},<br/>  {user: 'Add comments'},<br/>  {assistant: commented_code},<br/>  {user: 'Make them more detailed'},<br/>  {assistant: detailed_comments},<br/>  {user: 'Add docstrings too'}<br/>]"]
        T3_Result["Result: Comments + docstrings"]
    end
    
    T1_Select --> T1_Inst
    T1_Inst --> T1_Msg
    T1_Msg --> T1_Result
    
    T1_Result --> T2_Continue
    T2_Continue --> T2_Inst
    T2_Inst --> T2_Msg
    T2_Msg --> T2_Result
    
    T2_Result --> T3_Continue
    T3_Continue --> T3_Inst
    T3_Inst --> T3_Msg
    T3_Msg --> T3_Result
```

Each turn builds upon the previous assistant response, maintaining full conversational context. The `inst_prev` field stores this growing message array.

**Sources:** [autoload/llama.vim:1319-1354](), [autoload/llama.vim:1670-1672](), [autoload/llama.vim:1782]()

## Configuration Parameters

Instruction mode respects the following configuration options from `g:llama_config`:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `endpoint_inst` | `'http://127.0.0.1:8012/v1/chat/completions'` | Server endpoint for instruction requests |
| `model_inst` | `''` | Model name to use (optional, for multi-model servers) |
| `api_key` | `''` | API key for authenticated servers |
| `n_prefix` | `256` | Lines of context before selection |
| `n_suffix` | `64` | Lines of context after selection |
| `ring_n_chunks` | `16` | Number of ring buffer chunks to include |
| `keymap_inst_trigger` | `'<leader>lli'` | Keymap to invoke instruction mode |
| `keymap_inst_rerun` | `'<leader>llr'` | Keymap to rerun instruction |
| `keymap_inst_continue` | `'<leader>llc'` | Keymap to continue conversation |
| `keymap_inst_accept` | `'<Tab>'` | Keymap to accept result |
| `keymap_inst_cancel` | `'<Esc>'` | Keymap to cancel |

**Example Configuration:**

```vim
let g:llama_config = {
    \ 'endpoint_inst': 'http://192.168.1.100:8080/v1/chat/completions',
    \ 'model_inst': 'deepseek-coder-33b',
    \ 'n_prefix': 512,
    \ 'n_suffix': 128,
    \ }
```

**Sources:** [autoload/llama.vim:65-96](), [autoload/llama.vim:352-366]()

## Integration with Ring Buffer

Instruction mode leverages the ring buffer system (see [Context Management](#3.3)) to provide rich context beyond the immediate selection:

```mermaid
graph LR
    subgraph "Local Context"
        Prefix["n_prefix lines<br/>before selection"]
        Selection["Selected text<br/>[l0, l1]"]
        Suffix["n_suffix lines<br/>after selection"]
    end
    
    subgraph "Ring Buffer Context"
        Ring["s:ring_get_extra()"]
        Chunks["16 chunks × 64 lines<br/>from yanks, navigation, saves"]
    end
    
    subgraph "Message Payload"
        JSON["JSON: {<br/>  CONTEXT: ring_chunks,<br/>  PREFIX: prefix,<br/>  SELECTION: selection,<br/>  SUFFIX: suffix<br/>}"]
    end
    
    Prefix --> JSON
    Selection --> JSON
    Suffix --> JSON
    Ring --> Chunks
    Chunks --> JSON
```

This provides the LLM with broad awareness of the codebase structure, imported modules, related functions, and recently edited code, dramatically improving the quality of suggestions.

**Sources:** [autoload/llama.vim:1330-1331](), [autoload/llama.vim:498-510]()

## Error Handling

### Job Exit Codes

The `s:inst_on_exit()` function at [autoload/llama.vim:1656-1672]() handles job completion:

```mermaid
graph TD
    Exit["Job exit"]
    CheckCode{"exit_code == 0?"}
    Success["Status = 'ready'"]
    AddMsg["Add assistant message<br/>to inst_prev"]
    Error["Display error message"]
    Remove["s:inst_remove(req_id)"]
    
    Exit --> CheckCode
    CheckCode -->|Yes| Success
    CheckCode -->|No| Error
    Success --> AddMsg
    Error --> Remove
```

Non-zero exit codes result in an error message and cleanup. Successful completion transitions to `'ready'` state and appends the assistant's response to the conversation history.

### Parse Errors

The response handler at [autoload/llama.vim:1615-1638]() wraps JSON parsing in a try-catch block. Parse errors are logged to the debug pane but don't crash the request—the handler simply skips malformed chunks and continues processing subsequent ones.

**Sources:** [autoload/llama.vim:1656-1672](), [autoload/llama.vim:1635-1638]()

## Commands and Keymaps

### Commands

- **`:LlamaInstruct`**: Triggers instruction mode on the current visual selection (or line range if called with `:1,10LlamaInstruct`)

### Default Keymaps

Configured at [autoload/llama.vim:352-366]():

- **Visual mode `<leader>lli`**: Trigger instruction mode
- **Normal mode `<leader>llr`**: Rerun current instruction  
- **Normal mode `<leader>llc`**: Continue with new instruction
- **Normal mode `<Tab>`**: Accept result and apply to buffer
- **Normal mode `<Esc>`**: Cancel and discard result

All keymaps are fully customizable via `g:llama_config`.

**Sources:** [autoload/llama.vim:352-366](), [doc/llama.txt:23-27]()

## Highlight Groups

Instruction mode defines four highlight groups at [autoload/llama.vim:8-14]():

| Group | Default Color | Purpose |
|-------|---------------|---------|
| `llama_hl_inst_src` | `guibg=#554433` (dark brown) | Highlights selected source text |
| `llama_hl_inst_virt_proc` | `guifg=#77ff2f` (green) | Virtual text during processing |
| `llama_hl_inst_virt_gen` | `guifg=#77ff2f` (green) | Virtual text while generating |
| `llama_hl_inst_virt_ready` | `guifg=#ff772f` (orange) | Virtual text when ready |

Users can customize these in their Vim configuration:

```vim
highlight llama_hl_inst_src guibg=#3a3a3a
highlight llama_hl_inst_virt_ready guifg=#00ff00
```

**Sources:** [autoload/llama.vim:8-14]()

---

# Page: Context Management

# Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autoload/llama.vim](autoload/llama.vim)
- [doc/llama.txt](doc/llama.txt)

</details>



## Purpose and Scope

The Context Management system implements a ring buffer that intelligently gathers and maintains code snippets (chunks) from across your editing session. These chunks provide additional context to the LLM, enabling it to generate more relevant completions and edits by understanding code from other files, recently yanked text, and previously edited sections.

For information about how this context is used in completions, see [FIM Completion System](#3.1). For instruction-based editing, see [Instruction-Based Editing](#3.2). For caching of server responses, see [Caching System](#3.4).

---

## Overview

The context management system maintains a FIFO ring buffer (`s:ring_chunks`) with a configurable capacity (default: 16 chunks). Chunks are collected from multiple sources throughout the editing session, deduplicated using similarity detection, queued for processing, and then sent to the llama.cpp server in background requests to warm its cache. This enables fast, context-aware completions without blocking the editor.

Sources: [autoload/llama.vim:273-276](), [autoload/llama.vim:43-50]()

---

## System Architecture

```mermaid
graph TB
    subgraph sources["Chunk Sources"]
        yank["TextYankPost<br/>Yanked text"]
        bufenter["BufEnter<br/>Buffer navigation"]
        bufleave["BufLeave<br/>Buffer exit"]
        bufsave["BufWritePost<br/>File saves"]
    end
    
    subgraph collection["Collection Layer"]
        pick["s:pick_chunk()<br/>Random sampling<br/>64 lines default"]
        sim["s:chunk_sim()<br/>Jaccard similarity<br/>threshold: 0.9"]
    end
    
    subgraph storage["Storage Layer"]
        queue["s:ring_queued<br/>Queue (max 16)"]
        ring["s:ring_chunks<br/>Ring Buffer (max 16)"]
        evict["FIFO Eviction<br/>s:ring_n_evict counter"]
    end
    
    subgraph background["Background Processing"]
        timer["s:ring_update()<br/>Timer: 1000ms<br/>Normal mode only"]
        warmup["Background POST<br/>n_predict=0<br/>cache_prompt=true"]
        servercache["llama.cpp<br/>Server Cache"]
    end
    
    subgraph consumption["Consumption"]
        getextra["s:ring_get_extra()<br/>Retrieve chunks"]
        fim["FIM Request<br/>input_extra field"]
        inst["Instruction Request<br/>CONTEXT field"]
    end
    
    yank --> pick
    bufenter --> pick
    bufleave --> pick
    bufsave --> pick
    
    pick --> sim
    sim -->|"unique (sim < 0.9)"| queue
    sim -->|"duplicate (sim >= 0.9)"| discard["Discard"]
    
    queue --> timer
    timer -->|"move to ring"| ring
    ring -->|"when full"| evict
    
    ring --> warmup
    warmup --> servercache
    
    ring --> getextra
    getextra --> fim
    getextra --> inst
    
    servercache -.->|"cache hits"| fim
    servercache -.->|"cache hits"| inst
```

**System Architecture: Ring Buffer Context Management**

The diagram shows how chunks flow from various editor events through collection, deduplication, storage, and eventually to both FIM and Instruction modes. The background processing loop continuously warms the server cache with chunks, reducing latency for subsequent requests.

Sources: [autoload/llama.vim:327-336](), [autoload/llama.vim:514-585](), [autoload/llama.vim:498-510]()

---

## Chunk Collection Process

### Collection Sources

The system collects chunks from four primary sources via Vim autocommands:

| Event | Trigger | Lines Collected | Purpose |
|-------|---------|-----------------|---------|
| `TextYankPost` | User yanks text | Yanked lines | Code actively being copied |
| `BufEnter` | Entering a buffer | ±32 lines around cursor | Context from visited files |
| `BufLeave` | Leaving a buffer | ±32 lines around cursor | Context from previously edited files |
| `BufWritePost` | Saving a file | ±32 lines around cursor | Recently modified code |

Sources: [autoload/llama.vim:328-335]()

### Chunk Selection: `s:pick_chunk`

```mermaid
graph TB
    start["s:pick_chunk(text, no_mod, do_evict)"]
    
    check1{"Buffer modified<br/>or unlisted?"}
    check2{"ring_n_chunks <= 0?"}
    check3{"len(text) < 3?"}
    
    sample["Random sampling<br/>l0 = rand(0, len-size/2)<br/>l1 = l0 + size/2"]
    
    check4{"Chunk already<br/>in ring_chunks?"}
    check5{"Chunk already<br/>in ring_queued?"}
    
    simcheck["Check similarity<br/>against queued/ring"]
    
    check6{"sim > 0.9 and<br/>do_evict=true?"}
    
    evictloop["Evict similar chunks<br/>s:ring_n_evict++"]
    
    queuecheck{"len(ring_queued) == 16?"}
    queuepop["Remove ring_queued[0]"]
    
    add["Add to ring_queued<br/>{data, str, time, filename}"]
    
    exit["Return"]
    
    start --> check1
    check1 -->|"yes and no_mod"| exit
    check1 -->|"no"| check2
    check2 -->|"yes"| exit
    check2 -->|"no"| check3
    check3 -->|"yes"| exit
    check3 -->|"no"| sample
    
    sample --> check4
    check4 -->|"yes"| exit
    check4 -->|"no"| check5
    check5 -->|"yes"| exit
    check5 -->|"no"| simcheck
    
    simcheck --> check6
    check6 -->|"yes"| evictloop
    check6 -->|"no and sim>0.9"| exit
    
    evictloop --> queuecheck
    check6 -->|"no and sim<=0.9"| queuecheck
    
    queuecheck -->|"yes"| queuepop
    queuecheck -->|"no"| add
    queuepop --> add
    add --> exit
```

**Chunk Collection Flow in `s:pick_chunk`**

The function implements several safeguards: it skips modified/unlisted buffers when `no_mod` is true, enforces minimum chunk size, prevents duplicates, and evicts similar chunks based on the `do_evict` flag.

Sources: [autoload/llama.vim:416-496]()

### Random Sampling Strategy

When the provided text exceeds `ring_chunk_size` (default: 64 lines), the system uses random sampling to extract a subset:

```
l0 = rand(0, max(0, len(text) - ring_chunk_size/2))
l1 = min(l0 + ring_chunk_size/2, len(text))
chunk = text[l0:l1]
```

This randomization ensures diverse context rather than always capturing the same region.

Sources: [autoload/llama.vim:435-438]()

---

## Similarity Detection

### Jaccard-Based Similarity: `s:chunk_sim`

To prevent redundant context, the system computes similarity between chunks using a Jaccard-like coefficient based on shared tokens:

```
sim = 2 * |common_tokens| / (|tokens0| + |tokens1|)
```

Where:
- Tokens are extracted by splitting on non-word characters: `split(join(chunk, "\n"), '\W\+')`
- A token is "common" if it appears in both chunks
- Similarity ranges from 0 (no overlap) to 1 (identical)

Sources: [autoload/llama.vim:384-409]()

### Deduplication Thresholds

| Context | Threshold | Action | Location |
|---------|-----------|--------|----------|
| Queue/Ring during `pick_chunk` | > 0.9 | Evict if `do_evict=true`, else skip | [autoload/llama.vim:466-486]() |
| Ring during FIM request | > 0.5 | Remove similar chunks to current context | [autoload/llama.vim:774-779]() |

The higher threshold (0.9) for general collection ensures only near-duplicates are removed, while the lower threshold (0.5) during FIM prevents the current editing context from appearing in the extra context.

Sources: [autoload/llama.vim:466-486](), [autoload/llama.vim:774-779]()

---

## Ring Buffer Management

### Data Structures

```mermaid
graph LR
    subgraph globals["Global State"]
        ring_chunks["s:ring_chunks<br/>Array of chunk objects<br/>max: ring_n_chunks (16)"]
        ring_queued["s:ring_queued<br/>Array of pending chunks<br/>max: 16"]
        ring_n_evict["s:ring_n_evict<br/>Counter: evicted chunks"]
    end
    
    subgraph chunk_obj["Chunk Object Structure"]
        data["data: array of lines"]
        str["str: joined string with newlines"]
        time["time: reltime() timestamp"]
        filename["filename: source file path"]
    end
    
    ring_chunks -.->|"contains"| chunk_obj
    ring_queued -.->|"contains"| chunk_obj
```

**Ring Buffer Data Structures**

Each chunk object contains the raw lines, a pre-joined string representation, a timestamp from `reltime()`, and the source filename for debugging.

Sources: [autoload/llama.vim:273-275](), [autoload/llama.vim:493]()

### FIFO Eviction

When the ring buffer reaches capacity (`ring_n_chunks`), the oldest chunk is removed:

```vim
if len(s:ring_chunks) == g:llama_config.ring_n_chunks
    call remove(s:ring_chunks, 0)
endif
```

This FIFO (First In, First Out) strategy ensures that recent context is prioritized.

Sources: [autoload/llama.vim:527-529]()

---

## Background Cache Warming

### Update Timer: `s:ring_update`

```mermaid
sequenceDiagram
    participant Timer as Timer<br/>(every ring_update_ms)
    participant Update as s:ring_update()
    participant Queue as s:ring_queued
    participant Ring as s:ring_chunks
    participant Server as llama.cpp Server
    participant Cache as Server Cache

    Timer->>Update: Fire (1000ms)
    
    alt Mode != 'n' or cursor moved recently
        Update->>Timer: Skip, reschedule
    end
    
    alt Queue empty
        Update->>Timer: Skip, reschedule
    end
    
    Update->>Queue: remove(0)
    Update->>Ring: add(chunk)
    
    alt Ring full
        Update->>Ring: remove(0) - FIFO
    end
    
    Update->>Update: Build request<br/>n_predict=0<br/>input_extra=all chunks
    Update->>Server: POST /infill
    Server->>Cache: Store KV cache
    
    Update->>Timer: Reschedule
```

**Background Update Cycle**

The timer-driven update function processes one queued chunk per cycle, moves it to the ring buffer, and sends a background request to warm the server cache. The request uses `n_predict=0` to cache the context without generating tokens.

Sources: [autoload/llama.vim:514-585]()

### Cache Warming Request Structure

The background request includes all chunks in `s:ring_chunks` as `input_extra`:

```vim
let l:request = {
    \ 'id_slot':          0,
    \ 'input_prefix':     "",
    \ 'input_suffix':     "",
    \ 'input_extra':      l:extra,
    \ 'prompt':           "",
    \ 'n_predict':        0,
    \ 'cache_prompt':     v:true,
    \ 't_max_prompt_ms':  1,
    \ 't_max_predict_ms': 1,
    \ }
```

Key parameters:
- **`n_predict: 0`**: No token generation, only prompt processing
- **`cache_prompt: v:true`**: Instructs server to cache the KV data
- **`input_extra`**: Array of chunk objects with `text`, `time`, `filename`

When a subsequent FIM or Instruction request arrives with overlapping context, the server can reuse cached KV data, dramatically reducing latency.

Sources: [autoload/llama.vim:539-553](), [autoload/llama.vim:498-510]()

---

## Context Retrieval and Usage

### Retrieving Chunks: `s:ring_get_extra`

```vim
function! s:ring_get_extra()
    let l:extra = []
    for l:chunk in s:ring_chunks
        call add(l:extra, {
            \ 'text':     l:chunk.str,
            \ 'time':     l:chunk.time,
            \ 'filename': l:chunk.filename
            \ })
    endfor
    return l:extra
endfunction
```

This function converts the internal chunk format into the format expected by llama.cpp server requests.

Sources: [autoload/llama.vim:498-510]()

### Integration with FIM Completion

During a FIM request, chunks are included in the `input_extra` field:

```mermaid
graph TB
    fim["llama#fim()"]
    ctx["s:fim_ctx_local()<br/>Extract prefix/suffix"]
    evict["Evict similar chunks<br/>sim > 0.5"]
    extra["s:ring_get_extra()<br/>Get all chunks"]
    request["Build request<br/>input_prefix<br/>input_suffix<br/>input_extra"]
    server["POST /infill"]
    
    fim --> ctx
    ctx --> evict
    evict --> extra
    extra --> request
    request --> server
```

**FIM Context Assembly**

Before retrieving chunks, the system evicts any that are too similar to the current editing context (similarity > 0.5) to prevent the model from simply repeating existing code.

Sources: [autoload/llama.vim:688-878](), [autoload/llama.vim:774-781]()

### Integration with Instruction Mode

For instruction-based editing, chunks are included in the system prompt as `CONTEXT`:

```vim
let l:extra = s:ring_get_extra()
let l:payload = {
    \ 'CONTEXT': join(l:extra, "\n"),
    \ 'PREFIX': join(l:prefix, "\n"),
    \ 'SELECTION': join(l:selection, "\n"),
    \ 'SUFFIX': join(l:suffix, "\n")
    \ }
let l:system_prompt .= "\n" . json_encode(l:payload) . "\n"
```

The chunks provide broader context beyond the immediate prefix/suffix, enabling the model to understand project-wide patterns and conventions.

Sources: [autoload/llama.vim:1330-1333]()

---

## Configuration

### Ring Buffer Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `ring_n_chunks` | 16 | Maximum chunks in ring buffer (0 to disable) |
| `ring_chunk_size` | 64 | Maximum lines per chunk |
| `ring_scope` | 1024 | Range around cursor for gathering chunks during FIM |
| `ring_update_ms` | 1000 | Timer interval (milliseconds) for processing queue |

Sources: [autoload/llama.vim:81-84]()

### Context Size Considerations

The total context consumed by the ring buffer is approximately:

```
total_lines ≈ ring_n_chunks × ring_chunk_size
total_tokens ≈ total_lines × ~0.5  (rough estimate)
```

For example, with defaults (16 chunks × 64 lines):
- ~1024 lines of extra context
- ~512 tokens (varies by language)

If using a large ring buffer (e.g., 64 chunks × 64 lines = 4096 lines), ensure your llama.cpp server has sufficient `--ctx-size` to accommodate both the local context (`n_prefix` + `n_suffix`) and the ring buffer.

Sources: [autoload/llama.vim:43-50](), [doc/llama.txt:183-196]()

### Tuning for Hardware Constraints

| Hardware | Recommended `ring_n_chunks` | Rationale |
|----------|----------------------------|-----------|
| Low VRAM (<8GB) | 0-4 | Minimize context size |
| Mid VRAM (8-16GB) | 8-16 | Balanced context |
| High VRAM (>16GB) | 16-64 | Rich project-wide context |

Disable entirely with `let g:llama_config.ring_n_chunks = 0`.

Sources: [doc/llama.txt:183-196]()

---

## Performance Characteristics

### Update Timing Constraints

The `s:ring_update()` timer only processes chunks when:
1. Editor is in normal mode (`mode() ==# 'n'`)
2. Cursor hasn't moved for 3 seconds (`reltimefloat(reltime(s:t_last_move)) >= 3.0`)

This prevents background processing from interfering with active editing.

Sources: [autoload/llama.vim:518-520]()

### Cache Hit Benefits

With proper cache warming, subsequent FIM requests can achieve significant speedup:
- **Without cache**: Full prompt processing (e.g., 1000+ tokens @ 200 t/s = 5+ seconds)
- **With cache**: Incremental processing of changed tokens only (e.g., 50 tokens = 250ms)

The performance information displayed inline shows:
```
c: 1024  # tokens cached from previous requests
```

A high cached token count indicates effective cache reuse.

Sources: [autoload/llama.vim:1160-1167]()

---

## Diagnostic Information

### Debug Output

When the debug pane is enabled ([Debug System](#5.4)), chunk operations are logged:

```
chunk_sim: 0.75
[chunk1 content]
====================
[chunk2 content]
```

Sources: [autoload/llama.vim:406]()

### Performance Info Display

The inline info (when `show_info = 2`) displays ring buffer statistics:

```
c: 1024, r: 16/16, e: 3, q: 2/16, C: 150/250
```

Where:
- **c**: Cached tokens on server
- **r**: Ring chunks used / max (`len(s:ring_chunks)` / `ring_n_chunks`)
- **e**: Total evicted chunks (`s:ring_n_evict`)
- **q**: Queued chunks / max (`len(s:ring_queued)` / 16)
- **C**: Cache entries / max (`len(g:cache_data)` / `max_cache_keys`)

Sources: [autoload/llama.vim:1161-1167]()

---

## Implementation Details

### Asynchronous Job Execution

Background cache warming uses Vim's async job API to avoid blocking:

**Neovim**:
```vim
let jobid = jobstart(l:curl_command, {})
call chansend(jobid, l:request_json)
call chanclose(jobid, 'stdin')
```

**Vim 9.1+**:
```vim
let jobid = job_start(l:curl_command, {})
let channel = job_getchannel(jobid)
call ch_sendraw(channel, l:request_json)
call ch_close_in(channel)
```

No callbacks are registered since the response is not needed—the goal is purely to populate the server cache.

Sources: [autoload/llama.vim:575-584]()

### Chunk Eviction During FIM

To prevent the model from simply repeating the current context, chunks with similarity > 0.5 to the current editing region are temporarily removed before the FIM request:

```vim
for i in range(len(s:ring_chunks) - 1, 0, -1)
    if s:chunk_sim(s:ring_chunks[i].data, l:chunk) > 0.5
        call remove(s:ring_chunks, i)
        let s:ring_n_evict += 1
    endif
endfor
```

These chunks may be re-added later from the queue as editing continues.

Sources: [autoload/llama.vim:774-779]()

---

## Summary

The Context Management system provides intelligent, automatic context gathering that significantly improves completion quality without manual intervention. By maintaining a ring buffer of relevant code chunks, performing similarity-based deduplication, and proactively warming the server cache, the system enables fast, context-aware completions even in large codebases with limited hardware.

Key advantages:
- **Automatic**: No user action required—chunks are gathered from normal editing activities
- **Efficient**: Background processing with cache warming minimizes latency
- **Smart**: Similarity detection prevents redundant context
- **Configurable**: Tunable for different hardware constraints

For details on how cached responses are managed client-side, see [Caching System](#3.4). For server-side cache reuse configuration, see [Server Communication](#3.5).

---

# Page: Caching System

# Caching System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoload/llama.vim](autoload/llama.vim)
- [doc/llama.txt](doc/llama.txt)

</details>



## Purpose and Scope

The caching system in llama.vim provides a client-side LRU (Least Recently Used) cache that stores completion responses to avoid redundant server requests. The cache implements scroll-tolerance through multi-hash generation and includes a backward lookback strategy to reuse cached completions even when the cursor position has changed slightly. This system works in conjunction with the server-side cache (via `cache_prompt` parameter) to dramatically improve response times.

For information about context management and background cache warming via the ring buffer, see [Context Management](#3.3). For details about server communication and the `cache_prompt` parameter, see [Server Communication](#3.5).

## Cache Architecture

The caching system consists of two global data structures that work together to implement LRU eviction:

| Data Structure | Type | Purpose |
|---|---|---|
| `g:cache_data` | Dictionary | Maps hash keys to cached response JSON strings |
| `g:cache_lru_order` | List | Tracks access order for LRU eviction policy |

The maximum cache size is controlled by `g:llama_config.max_cache_keys`, which defaults to 250 entries. When the cache is full, the least recently used entry is evicted to make room for new completions.

### Cache Data Structures

```mermaid
graph LR
    subgraph "Global Cache Storage"
        CacheData["g:cache_data<br/>{hash: response_json}"]
        LRUOrder["g:cache_lru_order<br/>[hash1, hash2, ..., hashN]"]
    end
    
    subgraph "Configuration"
        MaxKeys["g:llama_config.max_cache_keys<br/>(default: 250)"]
    end
    
    subgraph "Cache Operations"
        Insert["s:cache_insert(key, value)"]
        Get["s:cache_get(key)"]
        Evict["LRU Eviction<br/>(when full)"]
    end
    
    MaxKeys -->|"limits size"| CacheData
    Insert -->|"adds entry"| CacheData
    Insert -->|"updates order"| LRUOrder
    Insert -->|"triggers when full"| Evict
    Get -->|"retrieves from"| CacheData
    Get -->|"updates order"| LRUOrder
    Evict -->|"removes LRU"| CacheData
    Evict -->|"removes from"| LRUOrder
```

**Sources:** [autoload/llama.vim:129-165]()

### LRU Implementation

The cache implements a strict LRU eviction policy through two coordinated functions:

**Cache Insertion (`s:cache_insert`)**:
1. Checks if cache is at capacity (`max_cache_keys - 1`)
2. If full, removes the least recently used entry (first in `g:cache_lru_order`)
3. Adds the new entry to `g:cache_data`
4. Updates `g:cache_lru_order` by removing any existing occurrence of the key and appending it to the end

**Cache Retrieval (`s:cache_get`)**:
1. Returns `v:null` if key not found
2. If found, updates LRU order by moving the key to the end of `g:cache_lru_order`
3. Returns the cached value

This ensures that the most recently accessed entries remain in the cache while older, unused entries are evicted first.

**Sources:** [autoload/llama.vim:135-165]()

## Multi-Hash Generation for Scroll Tolerance

The caching system generates multiple hash keys for each completion context to enable cache reuse when the user has scrolled down slightly from the original completion location. This "scroll tolerance" feature significantly increases cache hit rates.

### Hash Generation Algorithm

```mermaid
graph TD
    Context["Context: prefix + middle + suffix"]
    
    Hash0["Hash 0<br/>sha256(prefix + middle + 'Î' + suffix)"]
    
    Trim1["Trim first line from prefix"]
    Hash1["Hash 1<br/>sha256(prefix_trim1 + middle + 'Î' + suffix)"]
    
    Trim2["Trim another line from prefix"]
    Hash2["Hash 2<br/>sha256(prefix_trim2 + middle + 'Î' + suffix)"]
    
    Trim3["Trim another line from prefix"]
    Hash3["Hash 3<br/>sha256(prefix_trim3 + middle + 'Î' + suffix)"]
    
    Hashes["Array of hashes: [hash0, hash1, hash2, hash3]"]
    
    Context --> Hash0
    Hash0 --> Trim1
    Trim1 --> Hash1
    Hash1 --> Trim2
    Trim2 --> Hash2
    Hash2 --> Trim3
    Trim3 --> Hash3
    
    Hash0 --> Hashes
    Hash1 --> Hashes
    Hash2 --> Hashes
    Hash3 --> Hashes
```

The algorithm generates up to 4 hashes per context:

1. **Hash 0**: Full context (prefix + middle + 'Î' + suffix)
2. **Hash 1-3**: Context with 1-3 prefix lines removed via `substitute(l:prefix_trim, '^[^\n]*\n', '', '')`

The special character 'Î' serves as a delimiter between the middle (cursor position) and suffix portions of the context.

### Scroll Tolerance in Practice

When a user scrolls down 1-3 lines, the new cursor position will generate a primary hash that doesn't match any cached entry. However, one of the trimmed prefix hashes from the original location will match the new primary hash, allowing the cached completion to be reused.

Example scenario:
- Original completion at line 100 generates hashes for contexts at lines 100, 101, 102, 103
- User scrolls down to line 102
- New context at line 102 matches the trimmed hash that was generated from line 100
- Cached completion is reused

**Sources:** [autoload/llama.vim:738-750]()

## Cache Operations Flow

The cache operates in a check-before-request pattern, where every FIM completion attempt first checks the cache before initiating a server request.

### FIM Completion with Cache Flow

```mermaid
flowchart TD
    Start["llama#fim() called"]
    Extract["s:fim_ctx_local()<br/>Extract context"]
    GenHashes["Generate 4 hashes<br/>(primary + 3 trimmed)"]
    
    CheckCache{"Check cache<br/>s:cache_get()<br/>for each hash"}
    CacheHit["Cache hit found"]
    CacheMiss["All cache misses"]
    
    SendRequest["Send HTTP POST<br/>to /infill endpoint"]
    OnResponse["s:fim_on_response()<br/>Response received"]
    InsertCache["s:cache_insert()<br/>Store in all 4 hashes"]
    
    Render["s:fim_render()<br/>Display suggestion"]
    
    Start --> Extract
    Extract --> GenHashes
    GenHashes --> CheckCache
    CheckCache -->|"Hit"| CacheHit
    CheckCache -->|"Miss"| CacheMiss
    CacheHit --> Render
    CacheMiss --> SendRequest
    SendRequest --> OnResponse
    OnResponse --> InsertCache
    InsertCache --> Render
```

### Cache Lookup Logic

The cache lookup in `llama#fim()` follows this sequence:

1. **Generate hashes**: Create 4 hashes (primary + 3 trimmed) for the current context
2. **Check cache**: Iterate through all hashes with `s:cache_get()`
3. **Early return on hit**: If any hash matches, return immediately without sending a request
4. **Proceed on miss**: If all hashes miss, continue to server request

The implementation uses the `use_cache` parameter to control whether cache checking is enabled, which is set to `v:true` for automatic completions and user-triggered completions after the first speculative request.

**Sources:** [autoload/llama.vim:688-878](), specifically [autoload/llama.vim:753-759]()

### Cache Insertion After Server Response

When a response is received from the server, the callback `s:fim_on_response()` stores the response in the cache under **all** generated hashes:

```
for l:hash in a:hashes
    call s:cache_insert(l:hash, l:raw)
endfor
```

This multi-hash insertion is what enables scroll tolerance: a single server response is cached under multiple keys, allowing it to be retrieved from slightly different cursor positions.

**Sources:** [autoload/llama.vim:880-918](), specifically [autoload/llama.vim:903-906]()

## Backward Lookback Strategy

Beyond the multi-hash scroll tolerance, the caching system implements an aggressive backward lookback strategy that searches up to 128 characters behind the current cursor position for cached completions.

### Lookback Algorithm

```mermaid
flowchart TD
    Start["s:fim_try_hint()<br/>Render attempt"]
    PrimaryCheck{"Primary hash<br/>in cache?"}
    
    PrimaryHit["Use primary cached result"]
    
    Lookback["Loop i = 0 to 127"]
    RemoveChars["Remove i+1 chars<br/>from prefix+middle"]
    GenHash["Generate hash for<br/>modified context"]
    CheckHash{"Hash in cache?"}
    
    ValidateMatch{"Removed chars match<br/>cached content[0:i]?"}
    TrimContent["Trim cached content<br/>content[i+1:]"]
    UpdateBest{"len(content) > best?"}
    
    NoMatch["Continue loop"]
    RenderResult["Render best cached result"]
    
    Start --> PrimaryCheck
    PrimaryCheck -->|"Hit"| PrimaryHit
    PrimaryCheck -->|"Miss"| Lookback
    
    Lookback --> RemoveChars
    RemoveChars --> GenHash
    GenHash --> CheckHash
    CheckHash -->|"Miss"| NoMatch
    CheckHash -->|"Hit"| ValidateMatch
    ValidateMatch -->|"No match"| NoMatch
    ValidateMatch -->|"Match"| TrimContent
    TrimContent --> UpdateBest
    UpdateBest -->|"Better"| NoMatch
    UpdateBest -->|"Worse"| NoMatch
    NoMatch --> Lookback
    
    Lookback -->|"Loop complete"| RenderResult
    PrimaryHit --> RenderResult
```

### Lookback Implementation Details

The backward lookback in `s:fim_try_hint()` performs the following steps:

1. **Character removal**: For each position `i` from 0 to 127, remove the last `i+1` characters from the combined prefix+middle string
2. **Hash generation**: Generate a hash for the modified context (without the removed characters)
3. **Cache lookup**: Check if this hash exists in the cache
4. **Validation**: If found, verify that the removed characters match the beginning of the cached content
5. **Content adjustment**: Trim the matching prefix from the cached content
6. **Best selection**: Keep the longest valid cached content found during the lookback

This strategy allows the cache to be used even when the user has typed several characters after the point where a completion was originally generated and cached.

**Example**: If a completion was cached when the user had typed "func", and they've now typed "function", the lookback will find the cached "func" completion and trim the matching "tion" prefix from the cached result.

**Sources:** [autoload/llama.vim:963-994]()

## Integration with Server-Side Caching

The client-side cache works in tandem with llama.cpp server's cache-reuse feature to create a two-tier caching system.

### Two-Tier Cache Architecture

```mermaid
graph TB
    subgraph "Client (llama.vim)"
        ClientCache["Client LRU Cache<br/>g:cache_data<br/>max_cache_keys: 250"]
        CheckClient{"Client cache hit?"}
    end
    
    subgraph "Network"
        HTTP["HTTP POST<br/>with cache_prompt: true"]
    end
    
    subgraph "Server (llama.cpp)"
        ServerCache["Server KV Cache<br/>--cache-reuse 256"]
        CheckServer{"KV cache hit?"}
        LLM["LLM Inference"]
    end
    
    Request["FIM Request"] --> CheckClient
    CheckClient -->|"Hit"| ClientResponse["Immediate response<br/>(0 ms)"]
    CheckClient -->|"Miss"| HTTP
    HTTP --> CheckServer
    CheckServer -->|"Hit"| FastInference["Fast inference<br/>(prompt cached)"]
    CheckServer -->|"Miss"| LLM
    LLM --> ServerResponse["Server Response"]
    FastInference --> ServerResponse
    ServerResponse --> ClientCache
    ServerResponse --> Response["Response to user"]
```

### Cache Parameters in Requests

All FIM and background ring buffer requests include `cache_prompt: v:true` in the request payload, which instructs the llama.cpp server to cache the prompt's KV (key-value) states:

**FIM Request** [autoload/llama.vim:783-812]():
```
let l:request = {
    \ 'cache_prompt': v:true,
    \ ...
}
```

**Ring Buffer Background Request** [autoload/llama.vim:539-553]():
```
let l:request = {
    \ 'cache_prompt': v:true,
    \ 'n_predict': 0,
    \ ...
}
```

The ring buffer sends background requests with `n_predict: 0`, which processes the context without generating tokens. This "warms" the server cache so that subsequent FIM requests with similar context can skip prompt processing entirely.

**Sources:** [autoload/llama.vim:783-812](), [autoload/llama.vim:539-553]()

### Background Cache Warming

The ring buffer system (detailed in [Context Management](#3.3)) continuously queues code chunks and processes them in the background via `s:ring_update()`. These background requests serve dual purposes:

1. **Add chunks to ring buffer**: Build up extra context for future completions
2. **Warm server cache**: Pre-cache the KV states so subsequent requests are faster

This proactive cache warming strategy, combined with the client-side cache, creates a highly responsive completion system where many requests are served instantly from the client cache, and cache misses benefit from partially cached prompts on the server.

**Sources:** [autoload/llama.vim:514-585]()

## Performance Benefits

The caching system provides multiple performance optimizations:

### Response Time Comparison

| Scenario | Response Time | Notes |
|---|---|---|
| **Client cache hit** | ~0 ms | Instant response, no network or inference |
| **Server cache hit** | ~50-200 ms | Network latency + fast partial inference |
| **Full cache miss** | ~500-2000+ ms | Network + full prompt processing + inference |

### Cache Hit Rate Optimizations

The caching system employs several strategies to maximize hit rates:

1. **Multi-hash storage**: Each response stored under 4 keys (primary + 3 trimmed)
2. **Scroll tolerance**: Reuses cached completions when scrolling 1-3 lines
3. **Backward lookback**: Finds cached completions up to 128 characters behind cursor
4. **LRU eviction**: Keeps recently used completions in cache

### Real-World Cache Statistics

When `show_info: 2` is enabled, the inline info display shows cache statistics:

```
c: 245, r: 16/16, e: 12, q: 4/16, C: 180/250
```

Where:
- `c: 245` - Tokens cached on server
- `C: 180/250` - Client cache entries (180 used, 250 max)

A healthy cache typically maintains 100-200 entries and provides instant responses for repeated or nearby cursor positions.

**Sources:** [autoload/llama.vim:1160-1168]()

### Configuration for Cache Performance

Users can tune cache behavior through configuration:

```vim
let g:llama_config = {
    \ 'max_cache_keys': 250,      " Increase for more cache entries
    \ 'ring_n_chunks': 16,         " More chunks = better server cache reuse
    \ 'n_prefix': 256,             " Larger context = fewer unique hashes
    \ 'n_suffix': 64,
    \ }
```

**Trade-offs**:
- **Larger `max_cache_keys`**: More memory usage, but higher hit rate
- **More `ring_n_chunks`**: Better server cache reuse, but higher memory/bandwidth
- **Larger `n_prefix/n_suffix`**: More context for LLM, but more unique cache keys (lower hit rate)

**Sources:** [autoload/llama.vim:65-96]()

---

# Page: Server Communication

# Server Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autoload/llama.vim](autoload/llama.vim)
- [doc/llama.txt](doc/llama.txt)

</details>



## Purpose and Scope

This page details how llama.vim communicates with the llama.cpp server over HTTP. It covers the async job system, request/response formats for both FIM and instruction modes, streaming implementations, and authentication mechanisms. For information about how responses are cached and reused, see [Caching System](#3.4). For details on how context is gathered and sent to the server, see [Context Management](#3.3).

---

## Communication Architecture

llama.vim operates as a client to an external llama.cpp server, using HTTP POST requests for all LLM inference. Communication is entirely asynchronous to avoid blocking the editor UI.

### Key Components

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `endpoint_fim` | FIM completion requests | Default: `http://127.0.0.1:8012/infill` |
| `endpoint_inst` | Instruction-based editing | Default: `http://127.0.0.1:8012/v1/chat/completions` |
| `api_key` | Optional authentication | Default: empty (no auth) |
| `model_fim` | Model selection for FIM | Optional field in requests |
| `model_inst` | Model selection for instructions | Optional field in requests |

### System Overview

```mermaid
graph TB
    subgraph "Vim/Neovim Editor"
        FIMTrigger["FIM Trigger<br/>(llama#fim)"]
        InstTrigger["Instruction Trigger<br/>(llama#inst)"]
        JobManager["Async Job Manager"]
        ResponseHandler["Response Handler"]
    end
    
    subgraph "HTTP Layer"
        CurlFIM["curl command<br/>--data @-"]
        CurlInst["curl command<br/>--no-buffer"]
    end
    
    subgraph "llama.cpp Server"
        InfillEndpoint["/infill<br/>FIM endpoint"]
        ChatEndpoint["/v1/chat/completions<br/>Instruction endpoint"]
        ServerCache["Server Cache<br/>--cache-reuse"]
    end
    
    FIMTrigger -->|"Build JSON request"| JobManager
    InstTrigger -->|"Build JSON request"| JobManager
    
    JobManager -->|"jobstart/job_start"| CurlFIM
    JobManager -->|"jobstart/job_start"| CurlInst
    
    CurlFIM -->|"POST JSON"| InfillEndpoint
    CurlInst -->|"POST JSON<br/>stream=true"| ChatEndpoint
    
    InfillEndpoint -->|"JSON response"| ResponseHandler
    ChatEndpoint -->|"SSE stream"| ResponseHandler
    
    InfillEndpoint -.->|"cache lookup"| ServerCache
    ChatEndpoint -.->|"cache lookup"| ServerCache
    
    ResponseHandler -->|"s:fim_on_response"| FIMTrigger
    ResponseHandler -->|"s:inst_on_response"| InstTrigger
```

**Sources:** [autoload/llama.vim:65-96](), [autoload/llama.vim:539-585](), [autoload/llama.vim:783-831](), [autoload/llama.vim:1364-1405]()

---

## FIM Completion Communication

Fill-in-Middle completion uses synchronous (non-streaming) HTTP requests to the `/infill` endpoint.

### FIM Request Flow

```mermaid
sequenceDiagram
    participant User as "User (Insert Mode)"
    participant FIM as "llama#fim"
    participant Job as "Job System"
    participant Curl as "curl Process"
    participant Server as "llama.cpp /infill"
    participant Cache as "Local Cache"
    
    User->>FIM: Cursor moves
    FIM->>FIM: s:fim_ctx_local()<br/>Extract prefix/suffix
    FIM->>FIM: Compute hash(es)
    FIM->>Cache: s:cache_get(hash)
    
    alt Cache Hit
        Cache-->>FIM: Cached response
        FIM->>FIM: s:fim_render()
    else Cache Miss
        FIM->>Job: Build curl command
        Job->>Curl: jobstart() or job_start()
        Job->>Curl: chansend/ch_sendraw<br/>JSON payload
        Curl->>Server: POST /infill
        Server-->>Curl: JSON response
        Curl-->>Job: stdout data
        Job->>FIM: s:fim_on_response()
        FIM->>Cache: s:cache_insert()
        FIM->>FIM: s:fim_render()
    end
```

**Sources:** [autoload/llama.vim:686-878](), [autoload/llama.vim:880-918]()

### FIM Request Format

The FIM request payload is constructed in `llama#fim()` and sent as JSON:

```json
{
    "id_slot": 0,
    "input_prefix": "<prefix text>",
    "input_suffix": "<suffix text>",
    "input_extra": [
        {
            "text": "<chunk from ring buffer>",
            "time": "<reltime>",
            "filename": "<source file>"
        }
    ],
    "prompt": "<middle text>",
    "n_predict": 128,
    "stop": [],
    "n_indent": 4,
    "top_k": 40,
    "top_p": 0.90,
    "samplers": ["top_k", "top_p", "infill"],
    "stream": false,
    "cache_prompt": true,
    "t_max_prompt_ms": 500,
    "t_max_predict_ms": 1000,
    "response_fields": ["content", "timings/prompt_n", "..."]
}
```

**Key Fields:**
- `input_prefix`: Lines before cursor (up to `n_prefix` lines)
- `input_suffix`: Lines after cursor (up to `n_suffix` lines)
- `input_extra`: Ring buffer chunks for additional context
- `prompt`: Current line prefix (middle section)
- `cache_prompt`: Enables server-side cache reuse
- `t_max_predict_ms`: Hard timeout for generation

**Sources:** [autoload/llama.vim:783-812](), [autoload/llama.vim:717-781]()

### FIM Response Format

The server returns a synchronous JSON response:

```json
{
    "content": "<generated completion>",
    "timings": {
        "prompt_n": 1500,
        "prompt_ms": 245.3,
        "prompt_per_token_ms": 0.163,
        "prompt_per_second": 6115.7,
        "predicted_n": 24,
        "predicted_ms": 458.2,
        "predicted_per_token_ms": 19.09,
        "predicted_per_second": 52.38
    },
    "tokens_cached": 15186,
    "truncated": false
}
```

The response is processed by `s:fim_on_response()` which validates JSON, caches the result, and triggers rendering.

**Sources:** [autoload/llama.vim:880-918](), [autoload/llama.vim:1007-1057]()

---

## Instruction Mode Communication

Instruction-based editing uses streaming HTTP requests to the `/v1/chat/completions` endpoint, compatible with the OpenAI Chat API format.

### Instruction Request Flow

```mermaid
sequenceDiagram
    participant User as "User (Visual Mode)"
    participant Inst as "llama#inst"
    participant Job as "Job System"
    participant Curl as "curl Process"
    participant Server as "/v1/chat/completions"
    participant UI as "Virtual Text UI"
    
    User->>Inst: :LlamaInstruct
    Inst->>Inst: llama#inst_build()<br/>Create message array
    Inst->>Job: Warmup request (n_predict=0)
    Job->>Server: POST (cache-only)
    
    User->>Inst: Enter instruction
    Inst->>Inst: Build final messages
    Inst->>UI: Show "proc" status
    Inst->>Job: jobstart/job_start
    Job->>Curl: chansend/ch_sendraw<br/>JSON payload
    Curl->>Server: POST stream=true
    
    loop Streaming Response
        Server-->>Curl: data: {"choices":[{"delta":{"content":"..."}}]}
        Curl-->>Job: stdout line
        Job->>Inst: s:inst_on_response()
        Inst->>UI: Update "gen" status + preview
    end
    
    Server-->>Curl: data: [DONE]
    Curl-->>Job: Exit
    Job->>Inst: s:inst_on_exit()
    Inst->>UI: Show "ready" status + full result
```

**Sources:** [autoload/llama.vim:1356-1451](), [autoload/llama.vim:1452-1505]()

### Instruction Request Format

The instruction request uses the OpenAI Chat API format:

```json
{
    "messages": [
        {
            "role": "system",
            "content": "You are a text-editing assistant...\n{\"CONTEXT\":\"...\",\"PREFIX\":\"...\",\"SELECTION\":\"...\",\"SUFFIX\":\"...\"}"
        },
        {
            "role": "user",
            "content": "INSTRUCTION: <user's instruction>"
        }
    ],
    "min_p": 0.1,
    "temperature": 0.1,
    "samplers": ["min_p", "temperature"],
    "stream": true,
    "cache_prompt": true
}
```

The system message embeds context as a JSON payload containing:
- `CONTEXT`: Chunks from ring buffer
- `PREFIX`: Lines before selection
- `SELECTION`: User-selected text
- `SUFFIX`: Lines after selection

**Sources:** [autoload/llama.vim:1319-1354](), [autoload/llama.vim:1456-1463]()

### Instruction Response Format (Streaming)

The server returns Server-Sent Events (SSE) format:

```
data: {"choices":[{"delta":{"content":"first"}}]}

data: {"choices":[{"delta":{"content":" token"}}]}

data: {"choices":[{"delta":{"content":" stream"}}]}

data: [DONE]
```

Each line prefixed with `data:` contains a JSON object. The handler parses these incrementally:

**Sources:** [autoload/llama.vim:1594-1654]()

---

## Async Job Management

llama.vim supports both Neovim and classic Vim with different async APIs.

### Job System Comparison

| Feature | Neovim | Vim 9.1+ |
|---------|--------|----------|
| Job creation | `jobstart(cmd, callbacks)` | `job_start(cmd, callbacks)` |
| Send data | `chansend(jobid, data)` | `ch_sendraw(channel, data)` |
| Close stdin | `chanclose(jobid, 'stdin')` | `ch_close_in(channel)` |
| Stop job | `jobstop(jobid)` | `job_stop(jobid)` |
| Callback style | `on_stdout`, `on_exit` | `out_cb`, `exit_cb` |
| Buffering | `stdout_buffered: true/false` | Automatic |

### Neovim Job Implementation

```mermaid
graph TB
    subgraph "Neovim API"
        Start["jobstart(curl_cmd, callbacks)"]
        Send["chansend(jobid, json)"]
        Close["chanclose(jobid, 'stdin')"]
        Stop["jobstop(jobid)"]
    end
    
    subgraph "Callbacks"
        OnStdout["on_stdout: function(job, data, event)"]
        OnExit["on_exit: function(job, code, event)"]
    end
    
    subgraph "FIM Flow"
        FIMJob["s:current_job_fim"]
        FIMResponse["s:fim_on_response(hashes, job, data)"]
        FIMExit["s:fim_on_exit(job, code)"]
    end
    
    subgraph "Instruction Flow"
        InstJob["req.job (per-request)"]
        InstResponse["s:inst_on_response(id, job, data)"]
        InstExit["s:inst_on_exit(id, job, code)"]
    end
    
    Start --> Send
    Send --> Close
    
    OnStdout --> FIMResponse
    OnStdout --> InstResponse
    
    OnExit --> FIMExit
    OnExit --> InstExit
    
    FIMJob -.->|"tracks"| Start
    InstJob -.->|"tracks"| Start
```

**Sources:** [autoload/llama.vim:842-849](), [autoload/llama.vim:1487-1494]()

### Vim Job Implementation

```mermaid
graph TB
    subgraph "Vim API"
        Start["job_start(curl_cmd, callbacks)"]
        GetChan["job_getchannel(jobid)"]
        Send["ch_sendraw(channel, json)"]
        Close["ch_close_in(channel)"]
        Stop["job_stop(jobid)"]
    end
    
    subgraph "Callbacks"
        OutCb["out_cb: function(channel, data)"]
        ExitCb["exit_cb: function(job, code)"]
    end
    
    subgraph "FIM Flow"
        FIMJob["s:current_job_fim"]
        FIMResponse["s:fim_on_response(hashes, job, data)"]
        FIMExit["s:fim_on_exit(job, code)"]
    end
    
    subgraph "Instruction Flow"
        InstJob["req.job (per-request)"]
        InstResponse["s:inst_on_response(id, job, data)"]
        InstExit["s:inst_on_exit(id, job, code)"]
    end
    
    Start --> GetChan
    GetChan --> Send
    Send --> Close
    
    OutCb --> FIMResponse
    OutCb --> InstResponse
    
    ExitCb --> FIMExit
    ExitCb --> InstExit
```

**Sources:** [autoload/llama.vim:850-859](), [autoload/llama.vim:1495-1504]()

### Curl Command Construction

Both FIM and instruction modes use similar curl command structures:

```bash
curl \
  --silent \
  --no-buffer \
  --request POST \
  --url <endpoint> \
  --header "Content-Type: application/json" \
  --header "Authorization: Bearer <api_key>" \  # if configured
  --data @-  # Read JSON from stdin
```

The `--data @-` flag tells curl to read the POST body from stdin, which is fed via `chansend()` or `ch_sendraw()`.

**Sources:** [autoload/llama.vim:555-563](), [autoload/llama.vim:814-822](), [autoload/llama.vim:1465-1473]()

---

## Background Ring Buffer Updates

The ring buffer system sends background requests to warm the server cache.

### Background Request Flow

```mermaid
graph LR
    subgraph "Timer Trigger"
        Timer["s:ring_update()<br/>every 1000ms"]
    end
    
    subgraph "Ring Buffer"
        Queue["s:ring_queued"]
        Chunks["s:ring_chunks"]
    end
    
    subgraph "Background Request"
        BuildReq["Build request<br/>n_predict=0"]
        NoCallback["No callbacks<br/>(fire and forget)"]
        Job["jobstart/job_start"]
    end
    
    subgraph "Server"
        Cache["Server Cache<br/>warmed"]
    end
    
    Timer --> Queue
    Queue -->|"move first to"| Chunks
    Chunks --> BuildReq
    BuildReq --> NoCallback
    NoCallback --> Job
    Job -->|"POST /infill"| Cache
```

Background requests use `n_predict: 0` to only process the prompt without generating tokens, warming the server's KV cache for future requests.

**Sources:** [autoload/llama.vim:512-585]()

### Background Request Details

| Field | Value | Purpose |
|-------|-------|---------|
| `n_predict` | 0 | No token generation |
| `temperature` | 0.0 | No sampling needed |
| `samplers` | `[]` | Empty sampler list |
| `t_max_prompt_ms` | 1 | Minimal timeout |
| `t_max_predict_ms` | 1 | Minimal timeout |
| `cache_prompt` | `true` | Store in server cache |
| `response_fields` | `[""]` | No fields needed |

The plugin doesn't process responses from these background jobs—they're "fire and forget" operations solely for cache warming.

**Sources:** [autoload/llama.vim:539-553]()

---

## Authentication

Optional API key authentication is supported via the `Authorization` header.

### Authentication Configuration

If `g:llama_config.api_key` is set, the header is added to all requests:

```vim
if exists("g:llama_config.api_key") && len("g:llama_config.api_key") > 0
    call extend(l:curl_command, ['--header', 'Authorization: Bearer ' .. g:llama_config.api_key])
endif
```

This follows the standard Bearer token pattern used by many HTTP APIs.

**Sources:** [autoload/llama.vim:569-571](), [autoload/llama.vim:828-830](), [autoload/llama.vim:1479-1481]()

---

## Model Selection

Both endpoints support optional model selection when the server has multiple models loaded.

### Model Configuration

| Config Key | Used For | Header Field |
|------------|----------|--------------|
| `model_fim` | FIM completions | `request['model']` |
| `model_inst` | Instructions | `request.model` |

The model field is only included in the JSON payload if configured:

```vim
if exists("g:llama_config.model_fim") && len("g:llama_config.model_fim") > 0
    let l:request['model'] = g:llama_config.model_fim
end
```

**Sources:** [autoload/llama.vim:565-567](), [autoload/llama.vim:824-826](), [autoload/llama.vim:1382-1384](), [autoload/llama.vim:1475-1477]()

---

## Error Handling

### Job Exit Code Handling

Both FIM and instruction modes check exit codes in their exit callbacks:

```vim
function! s:fim_on_exit(job_id, exit_code, event = v:null)
    if a:exit_code != 0
        echom "FIM job failed with exit code: " . a:exit_code
    endif
    let s:current_job_fim = v:null
endfunction
```

Non-zero exit codes are logged but don't crash the plugin. The job tracking variable is cleared to allow new requests.

**Sources:** [autoload/llama.vim:920-926](), [autoload/llama.vim:1656-1672]()

### JSON Parsing Safety

Response handlers validate JSON before decoding:

```vim
" Fast pre-check before full decode
if l:raw !~# '^\s*{' || l:raw !~# '\v"content"\s*:"'
    return
endif
try
    let l:response = json_decode(l:raw)
catch
    return
endtry
```

This prevents crashes from malformed responses or network errors.

**Sources:** [autoload/llama.vim:893-901](), [autoload/llama.vim:1615-1638]()

### Streaming Parse Errors

Instruction mode logs parse errors but continues processing:

```vim
catch
    " non-json
    call llama#debug_log('inst_on_response parse error', l:line)
endtry
```

This handles incomplete stream chunks gracefully.

**Sources:** [autoload/llama.vim:1635-1638]()

---

## Job Lifecycle Management

### FIM Job Tracking

Only one FIM job runs at a time, tracked by `s:current_job_fim`:

```vim
" Avoid repeated requests too fast
if s:current_job_fim != v:null
    if s:timer_fim != -1
        call timer_stop(s:timer_fim)
        let s:timer_fim = -1
    endif
    let s:timer_fim = timer_start(100, {-> llama#fim(...)})
    return
endif
```

New FIM requests while a job is running are debounced with a 100ms timer.

**Sources:** [autoload/llama.vim:700-709](), [autoload/llama.vim:832-838]()

### Instruction Job Tracking

Each instruction request has its own job stored in the request state:

```vim
let l:req = {
    \ 'id': l:req_id,
    \ 'bufnr': l:bufnr,
    \ 'range': [l:l0, l:l1],
    \ 'status': 'proc',
    \ 'result': '',
    \ 'job': v:null,
    \ ...
    \ }
```

Multiple instruction requests can be active simultaneously, each tracked in `s:inst_reqs` dictionary.

**Sources:** [autoload/llama.vim:1417-1431](), [autoload/llama.vim:1485]()

---

## Response Processing Pipeline

### FIM Response Pipeline

```mermaid
graph TB
    Receive["s:fim_on_response()"]
    Validate["Validate JSON format"]
    Decode["json_decode()"]
    Cache["s:cache_insert(hash, raw)"]
    Check["Check if should display"]
    Render["s:fim_render(pos, data)"]
    Speculative["Launch speculative FIM"]
    
    Receive --> Validate
    Validate -->|"invalid"| Discard["return"]
    Validate -->|"valid"| Decode
    Decode -->|"error"| Discard
    Decode -->|"success"| Cache
    Cache --> Check
    Check -->|"hint not shown"| Render
    Check -->|"hint shown"| Skip["Skip (cached for later)"]
    Render --> Speculative
```

**Sources:** [autoload/llama.vim:880-918]()

### Instruction Response Pipeline

```mermaid
graph TB
    Receive["s:inst_on_response()"]
    Parse["Parse SSE lines"]
    Extract["Extract delta.content"]
    Append["Append to req.result"]
    Update["s:inst_update(id, 'gen')"]
    Display["Update virtual text"]
    
    Receive --> Parse
    Parse -->|"each line"| Extract
    Extract -->|"has content"| Append
    Append --> Update
    Update --> Display
    
    OnExit["s:inst_on_exit()"]
    Final["s:inst_update(id, 'ready')"]
    AddMsg["Add assistant message"]
    
    OnExit --> Final
    Final --> AddMsg
```

**Sources:** [autoload/llama.vim:1594-1654](), [autoload/llama.vim:1656-1672]()

---

## Summary

llama.vim's server communication is built on:

1. **Dual endpoints**: `/infill` for FIM, `/v1/chat/completions` for instructions
2. **Async architecture**: All requests are non-blocking via Vim/Neovim job APIs
3. **Streaming support**: Instruction mode handles SSE for real-time feedback
4. **Cache optimization**: Background requests warm the server cache proactively
5. **Robust error handling**: Validates JSON, handles network failures gracefully
6. **Debouncing**: Prevents request storms during rapid editing
7. **Multi-request support**: Instructions can run concurrently, FIM is singleton

The communication layer is designed to maximize responsiveness while efficiently leveraging the llama.cpp server's caching capabilities for low-latency completions even with large contexts.

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/llama.txt](doc/llama.txt)

</details>



This guide provides comprehensive instructions for using and customizing llama.vim, a plugin for Vim/Neovim that offers local LLM-assisted text completion. You'll learn how to use completion features, configure the plugin, and adopt effective workflows. For installation instructions, see [Installation and Setup](#2); for technical details about internal components, see [Core Components](#3).

## Basic Usage

llama.vim provides AI-powered completions directly in your editor. Understanding how to trigger, accept, and control these suggestions is essential for productive use.

### Triggering Completions

There are two ways to get completion suggestions:

1. **Automatic Triggering**: By default, the plugin suggests completions automatically as you move your cursor in Insert mode.
2. **Manual Triggering**: Press `Ctrl+F` (or your custom trigger key) to manually request a completion.

```mermaid
flowchart LR
    subgraph "User Actions"
        moveCursor["Move cursor in Insert mode"]
        pressCtrlF["Press Ctrl+F manually"]
    end
    
    subgraph "Plugin Response"
        autoTrigger["Auto completion\n(if auto_fim enabled)"]
        manualTrigger["Manual completion\ntriggered"]
        completion["Show completion\nas virtual text"]
    end
    
    moveCursor -->|"if auto_fim = true"| autoTrigger
    pressCtrlF --> manualTrigger
    autoTrigger --> completion
    manualTrigger --> completion
```

Sources: [README.md:13-14](), [doc/llama.txt:29-40](), [doc/llama.txt:129-133]()

### Accepting Suggestions

When a suggestion appears (in orange text by default), you have several options to accept it:

- **Tab**: Accept the entire suggestion
- **Shift+Tab**: Accept only the first line of the suggestion
- **Ctrl+B**: Accept only the first word of the suggestion

If you don't want to accept the suggestion, you can continue typing and the plugin will generate a new suggestion based on your new input.

```mermaid
sequenceDiagram
    participant User
    participant Vim as "Vim/Neovim"
    participant llama as "llama.vim"
    
    User->>Vim: Move cursor or press Ctrl+F
    Vim->>llama: Trigger completion request
    llama->>Vim: Display suggestion as virtual text
    
    alt Accept entire suggestion
        User->>Vim: Press Tab
        Vim->>llama: Call llama#fim_accept('full')
        llama->>Vim: Insert entire suggestion
    else Accept first line
        User->>Vim: Press Shift+Tab
        Vim->>llama: Call llama#fim_accept('line')
        llama->>Vim: Insert first line of suggestion
    else Accept first word
        User->>Vim: Press Ctrl+B
        Vim->>llama: Call llama#fim_accept('word')
        llama->>Vim: Insert first word of suggestion
    else Continue typing
        User->>Vim: Type more text
        Vim->>llama: Trigger new completion
        llama->>Vim: Display new suggestion
    end
```

Sources: [README.md:15-17](), [doc/llama.txt:19-22]()

### Enabling and Disabling

You can control whether llama.vim is active using these commands:

- `:LlamaEnable` - Enable the plugin
- `:LlamaDisable` - Disable the plugin
- `:LlamaToggle` - Toggle between enabled and disabled states

Sources: [doc/llama.txt:27-40]()

## Configuration

llama.vim is highly configurable to suit different workflows and preferences. Configuration is managed through the `g:llama_config` variable.

### Core Configuration Options

Here's an overview of the main configuration settings:

```mermaid
classDiagram
    class "g:llama_config" {
        +Connection Settings
        +Context Settings
        +Completion Settings
        +UI Settings
        +Ring Buffer Settings
        +Keymapping Settings
    }
    
    class "Connection Settings" {
        +endpoint: string
        +api_key: string
    }
    
    class "Context Settings" {
        +n_prefix: number
        +n_suffix: number
    }
    
    class "Completion Settings" {
        +n_predict: number
        +t_max_prompt_ms: number
        +t_max_predict_ms: number
        +auto_fim: boolean
        +max_line_suffix: number
        +max_cache_keys: number
    }
    
    class "UI Settings" {
        +show_info: number
    }
    
    class "Ring Buffer Settings" {
        +ring_n_chunks: number
        +ring_chunk_size: number
        +ring_scope: number
        +ring_update_ms: number
    }
    
    class "Keymapping Settings" {
        +keymap_trigger: string
        +keymap_accept_full: string
        +keymap_accept_line: string
        +keymap_accept_word: string
    }
    
    "g:llama_config" --> "Connection Settings"
    "g:llama_config" --> "Context Settings"
    "g:llama_config" --> "Completion Settings"
    "g:llama_config" --> "UI Settings"
    "g:llama_config" --> "Ring Buffer Settings"
    "g:llama_config" --> "Keymapping Settings"
```

Sources: [doc/llama.txt:79-161]()

The most commonly adjusted settings include:

| Setting | Default | Description |
|---------|---------|-------------|
| `endpoint` | `'http://127.0.0.1:8012/infill'` | llama.cpp server endpoint |
| `auto_fim` | `v:true` | Enable automatic completion on cursor movement |
| `n_prefix` | `256` | Number of lines before cursor to include as context |
| `n_suffix` | `64` | Number of lines after cursor to include as context |
| `n_predict` | `128` | Maximum tokens to predict |
| `show_info` | `2` | Show performance info (0=off, 1=statusline, 2=inline) |
| `max_line_suffix` | `8` | Don't auto-trigger if cursor is too far from line end |

Sources: [doc/llama.txt:86-107](), [doc/llama.txt:109-135]()

### Customizing Keymaps

You can redefine the default keymaps by setting the following options:

| Keymap Setting | Default | Function |
|----------------|---------|----------|
| `keymap_trigger` | `<C-F>` | Manually trigger completion |
| `keymap_accept_full` | `<Tab>` | Accept entire suggestion |
| `keymap_accept_line` | `<S-Tab>` | Accept first line of suggestion |
| `keymap_accept_word` | `<C-B>` | Accept first word of suggestion |

Example of custom keymap configuration:

```vim
let g:llama_config = {
    \ 'keymap_trigger': '<C-Space>',
    \ 'keymap_accept_full': '<C-S>',
    \ 'keymap_accept_line': '<C-L>',
    \ 'keymap_accept_word': '<C-W>'
    \ }
```

Sources: [doc/llama.txt:154-161](), [doc/llama.txt:175-188]()

### Customizing Appearance

You can customize how suggestions and information are displayed by modifying the highlight groups:

```vim
" Change suggestion text color (orange)
highlight llama_hl_hint guifg=#f8732e ctermfg=209

" Change information text color (green)
highlight llama_hl_info guifg=#50fa7b ctermfg=119
```

For Neovim users using Lua:

```lua
vim.api.nvim_set_hl(0, "llama_hl_hint", {fg = "#f8732e", ctermfg=209})
vim.api.nvim_set_hl(0, "llama_hl_info", {fg = "#50fa7b", ctermfg=119})
```

Sources: [doc/llama.txt:189-204]()

## Context Management

llama.vim provides completions based on your code context. Understanding how it manages context can help you get better results.

### How Context is Gathered

The plugin uses two types of context:

1. **Local Context**: Text immediately surrounding your cursor (controlled by `n_prefix` and `n_suffix`)
2. **Ring Buffer Context**: Additional chunks of text from your editing session

```mermaid
flowchart TB
    subgraph "Context Management"
        direction TB
        
        subgraph "Local Context"
            prefix["Prefix\n(n_prefix lines before cursor)"]
            suffix["Suffix\n(n_suffix lines after cursor)"]
        end
        
        subgraph "Ring Buffer"
            direction TB
            chunks["Stored Chunks\n(ring_n_chunks)"]
            yankedText["Yanked Text"]
            visitedBuffers["Visited Buffers"]
            editedText["Edited Text"]
        end
        
        cursor["Cursor Position"] --> prefix
        cursor --> suffix
        
        yankedText -->|"Added to"| chunks
        visitedBuffers -->|"Added to"| chunks
        editedText -->|"Added to"| chunks
        
        prefix -->|"Primary context"| llm["llama.cpp\nModel Context"]
        suffix -->|"Primary context"| llm
        chunks -->|"Additional context"| llm
        
        llm -->|"Generate"| completion["Completion\nSuggestion"]
    end
```

Sources: [doc/llama.txt:138-151](), [README.md:18-20]()

### Ring Buffer Settings

The ring buffer collects context from your editing session to improve completions:

| Setting | Description |
|---------|-------------|
| `ring_n_chunks` | Maximum number of context chunks to store (0 to disable) |
| `ring_chunk_size` | Maximum size of each chunk in lines |
| `ring_scope` | Range around cursor position for gathering chunks |
| `ring_update_ms` | How often to process queued chunks in normal mode |

For optimal performance with large codebases, adjust these settings based on your model's context size and your hardware capabilities. The default settings work well for most scenarios, but you may want to increase `ring_n_chunks` for larger context if your hardware can handle it.

Sources: [doc/llama.txt:138-151]()

## Understanding Performance Information

When `show_info` is enabled (set to 1 or 2), llama.vim displays information about the completion process:

```
[ctx: 15186/32768 | r: 30/64/1/0 | p: 260 | g: 24 | 1245 ms]
```

This means:
- Current context is 15,186 tokens out of maximum 32,768
- Ring buffer has 30 chunks out of maximum 64
- 1 chunk has been evicted and 0 chunks are in queue
- Prompt tokens: 260
- Generated tokens: 24
- Response time: 1,245 ms

This information can help you understand the plugin's performance and adjust settings accordingly.

Sources: [README.md:142-143]()

## Advanced Usage Tips

### Optimizing for Different Hardware

Depending on your computer's capabilities, you may want to adjust:

1. **Server Performance**: Configure llama.cpp server with appropriate batch settings
   ```bash
   # For higher-end hardware
   llama-server --fim-qwen-7b-default
   
   # For mid-range hardware
   llama-server --fim-qwen-3b-default
   
   # For lower-end hardware
   llama-server --fim-qwen-1.5b-default
   ```

2. **Context Size**: Adjust `n_prefix`, `n_suffix`, and ring buffer settings based on your needs and hardware capabilities

3. **Cache Settings**: Increase `max_cache_keys` if you have more memory available

Sources: [README.md:108-127](), [doc/llama.txt:44-76]()

### Workflow Recommendations

1. **Code Completion**: For coding tasks, allow the plugin to automatically suggest completions as you type
2. **Documentation Writing**: Use manual triggers when writing documentation
3. **Context Awareness**: When working on a complex project, visit relevant files briefly to add them to the ring buffer context
4. **Performance Tuning**: If completions become slow, reduce context sizes or use a smaller model

## Troubleshooting

### Common Issues

1. **Completions not appearing**:
   - Ensure llama.cpp server is running
   - Check that endpoint is correctly configured
   - Verify plugin is enabled (use `:LlamaEnable`)

2. **Slow completions**:
   - Reduce context size settings
   - Use a smaller model
   - Adjust server batch settings

3. **Irrelevant completions**:
   - Visit relevant files to add context to ring buffer
   - Increase `n_prefix` to provide more local context

4. **Keybinding conflicts**:
   - Customize keymaps to avoid conflicts with other plugins

Sources: [doc/llama.txt:44-76](), [README.md:108-127]()

---

# Page: Key Mappings

# Key Mappings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autoload/llama.vim](autoload/llama.vim)
- [doc/llama.txt](doc/llama.txt)

</details>



This page documents the keyboard shortcuts available in llama.vim and how to customize them. For information about other configuration settings, see [Configuration Options](#4.2).

## Default Key Mappings

llama.vim provides key mappings for three major functional areas: FIM completion, instruction-based editing, and debugging. All keymaps are configurable via `g:llama_config`.

### Complete Keymap Reference

| Key Mapping | Mode | Function | Description |
|-------------|------|----------|-------------|
| **FIM Completion** | | | |
| `<leader>llf` | Insert | Trigger FIM | Manually trigger a completion suggestion |
| `<Tab>` | Insert | Accept Full | Accept the entire suggestion |
| `<S-Tab>` | Insert | Accept Line | Accept only the first line of the suggestion |
| `<leader>ll]` | Insert | Accept Word | Accept only the first word of the suggestion |
| **Instruction-Based Editing** | | | |
| `<leader>lli` | Visual | Trigger Instruction | Start instruction-based editing on selected text |
| `<leader>llr` | Normal | Rerun | Rerun the last instruction |
| `<leader>llc` | Normal | Continue | Continue with a new instruction in the conversation |
| `<Tab>` | Normal | Accept | Accept the generated instruction result |
| `<Esc>` | Normal | Cancel | Cancel the instruction request |
| **Debug** | | | |
| `<leader>lld` | Normal | Toggle Debug Pane | Show/hide the debug pane |

**Note on modes:**
- FIM trigger is active only in Insert mode
- FIM accept mappings are buffer-local and only available when a suggestion is displayed
- Instruction trigger is active in Visual mode (requires text selection)
- Instruction actions (rerun/continue/accept/cancel) are active when cursor is within an active instruction edit range
- Debug toggle is globally available in Normal mode

Sources: [autoload/llama.vim:85-95](), [autoload/llama.vim:345-366](), [doc/llama.txt:17-29]()

## FIM Completion Keymaps

Fill-in-Middle (FIM) completion keymaps operate in Insert mode and provide code completion suggestions as you type.

### FIM Keymap Details

| Configuration Key | Default Value | Function |
|------------------|---------------|----------|
| `keymap_fim_trigger` | `<leader>llf` | Manually trigger FIM completion |
| `keymap_fim_accept_full` | `<Tab>` | Accept entire suggestion |
| `keymap_fim_accept_line` | `<S-Tab>` | Accept first line only |
| `keymap_fim_accept_word` | `<leader>ll]` | Accept first word only |

### FIM Interaction Flow

```mermaid
flowchart TD
    UserInsert["User in Insert Mode"]
    UserInsert -->|"Presses keymap_fim_trigger (<leader>llf)"| TriggerAction["llama#fim_inline()"]
    TriggerAction -->|"Calls"| FIM["llama#fim()"]
    FIM -->|"HTTP POST"| Server["llama.cpp /infill"]
    Server -->|"JSON response"| Render["s:fim_render()"]
    Render -->|"nvim_buf_set_extmark / prop_add"| Suggestion["Virtual Text Display"]
    
    UserInsert -->|"Presses <Tab>"| AcceptFull["llama#fim_accept('full')"]
    UserInsert -->|"Presses <S-Tab>"| AcceptLine["llama#fim_accept('line')"]
    UserInsert -->|"Presses <leader>ll]"| AcceptWord["llama#fim_accept('word')"]
    
    AcceptFull -->|"setline() + append()"| Buffer["Buffer Modification"]
    AcceptLine -->|"setline()"| Buffer
    AcceptWord -->|"setline()"| Buffer
    
    Buffer --> Hide["llama#fim_hide()"]
    Hide -->|"nvim_buf_clear_namespace / prop_remove"| Clear["Clear Virtual Text"]
```

The FIM trigger is set up as an expression mapping in Insert mode. Accept mappings are created dynamically as buffer-local mappings when a suggestion is rendered, and removed when the suggestion is hidden.

Sources: [autoload/llama.vim:669-684](), [autoload/llama.vim:688-878](), [autoload/llama.vim:1007-1233](), [autoload/llama.vim:1238-1282](), [autoload/llama.vim:1284-1308]()

## Instruction-Based Editing Keymaps

Instruction mode keymaps allow natural language editing commands on selected text. The workflow requires selecting text in Visual mode, then using keymaps to control the editing process.

### Instruction Keymap Details

| Configuration Key | Default Value | Mode | Function |
|------------------|---------------|------|----------|
| `keymap_inst_trigger` | `<leader>lli` | Visual | Trigger instruction on selected text |
| `keymap_inst_rerun` | `<leader>llr` | Normal | Rerun the current instruction |
| `keymap_inst_continue` | `<leader>llc` | Normal | Continue conversation with new instruction |
| `keymap_inst_accept` | `<Tab>` | Normal | Accept and apply the result |
| `keymap_inst_cancel` | `<Esc>` | Normal | Cancel and discard the result |

### Instruction Interaction Flow

```mermaid
flowchart TD
    UserVisual["User Selects Text (Visual Mode)"]
    UserVisual -->|"Presses <leader>lli"| InstTrigger[":LlamaInstruct -> llama#inst()"]
    InstTrigger -->|"input('Instruction: ')"| Prompt["User Enters Instruction"]
    Prompt -->|"llama#inst_build()"| Messages["Build Chat Messages"]
    Messages -->|"llama#inst_send()"| Request["HTTP POST to /v1/chat/completions"]
    Request -->|"stream: true"| Server["llama.cpp server"]
    Server -->|"s:inst_on_response()"| Stream["Streaming Tokens"]
    Stream -->|"s:inst_update('gen')"| VirtText["Virtual Text Status Display"]
    Server -->|"s:inst_on_exit()"| Ready["s:inst_update('ready')"]
    
    Ready -->|"User presses <Tab>"| Accept["llama#inst_accept()"]
    Ready -->|"User presses <Esc>"| Cancel["llama#inst_cancel()"]
    Ready -->|"User presses <leader>llr"| Rerun["llama#inst_rerun()"]
    Ready -->|"User presses <leader>llc"| Continue["llama#inst_continue()"]
    
    Accept -->|"s:inst_callback()"| Apply["deletebufline() + append()"]
    Apply --> Remove["s:inst_remove()"]
    Cancel --> Remove
    
    Rerun -->|"Remove last message"| Messages
    Continue -->|"Append to messages"| Prompt
```

Instruction keymaps are mode-specific: trigger requires Visual mode, while action keymaps (rerun/continue/accept/cancel) work in Normal mode when the cursor is within an active instruction edit range.

Sources: [autoload/llama.vim:352-366](), [autoload/llama.vim:1319-1451](), [autoload/llama.vim:1453-1505](), [autoload/llama.vim:1594-1654](), [autoload/llama.vim:1711-1789]()

## Debug Keymaps

The debug system provides a toggle-able pane for viewing plugin activity logs.

### Debug Keymap Details

| Configuration Key | Default Value | Mode | Function |
|------------------|---------------|------|----------|
| `keymap_debug_toggle` | `<leader>lld` | Normal | Toggle debug pane visibility |

The debug pane displays log messages from both FIM and instruction operations, helping troubleshoot server communication issues and understand plugin behavior.

Sources: [autoload/llama.vim:94](), [autoload/llama.vim:348-350](), [autoload/llama_debug.vim:1-150]()

## Keymap Registration and Execution Flow

```mermaid
flowchart TB
    subgraph UserSpace["User Actions"]
        FIMTrigger["<leader>llf in Insert"]
        FIMAccept["<Tab>/<S-Tab>/<leader>ll] in Insert"]
        InstTrigger["<leader>lli in Visual"]
        InstActions["<leader>llr/<leader>llc/<Tab>/<Esc> in Normal"]
        DebugToggle["<leader>lld in Normal"]
    end

    subgraph ConfigSpace["g:llama_config Dictionary"]
        keymap_fim_trigger["keymap_fim_trigger"]
        keymap_fim_accept_full["keymap_fim_accept_full"]
        keymap_fim_accept_line["keymap_fim_accept_line"]
        keymap_fim_accept_word["keymap_fim_accept_word"]
        keymap_inst_trigger["keymap_inst_trigger"]
        keymap_inst_rerun["keymap_inst_rerun"]
        keymap_inst_continue["keymap_inst_continue"]
        keymap_inst_accept["keymap_inst_accept"]
        keymap_inst_cancel["keymap_inst_cancel"]
        keymap_debug_toggle["keymap_debug_toggle"]
    end

    subgraph CodeFunctions["Plugin Functions"]
        llama_fim_inline["llama#fim_inline()"]
        llama_fim["llama#fim()"]
        llama_fim_accept["llama#fim_accept(type)"]
        llama_inst["llama#inst()"]
        llama_inst_rerun["llama#inst_rerun()"]
        llama_inst_continue["llama#inst_continue()"]
        llama_inst_accept["llama#inst_accept()"]
        llama_inst_cancel["llama#inst_cancel()"]
        llama_debug_toggle["llama#debug_toggle()"]
    end

    FIMTrigger --> keymap_fim_trigger --> llama_fim_inline --> llama_fim
    FIMAccept --> keymap_fim_accept_full --> llama_fim_accept
    FIMAccept --> keymap_fim_accept_line --> llama_fim_accept
    FIMAccept --> keymap_fim_accept_word --> llama_fim_accept
    
    InstTrigger --> keymap_inst_trigger --> llama_inst
    InstActions --> keymap_inst_rerun --> llama_inst_rerun
    InstActions --> keymap_inst_continue --> llama_inst_continue
    InstActions --> keymap_inst_accept --> llama_inst_accept
    InstActions --> keymap_inst_cancel --> llama_inst_cancel
    
    DebugToggle --> keymap_debug_toggle --> llama_debug_toggle
```

This diagram shows how user keypresses flow through configuration parameters to specific plugin functions. All keymaps are customizable by modifying the corresponding `g:llama_config` entries.

Sources: [autoload/llama.vim:85-95](), [autoload/llama.vim:345-366](), [autoload/llama.vim:669-684](), [autoload/llama.vim:1238-1282](), [autoload/llama.vim:1356-1789]()

## Keymap Registration Lifecycle

```mermaid
sequenceDiagram
    participant PluginLoad as "plugin/llama.vim"
    participant Init as "llama#init()"
    participant Enable as "llama#enable()"
    participant InsertEnter as "InsertEnter autocmd"
    participant Render as "s:fim_render()"
    participant Hide as "llama#fim_hide()"
    participant User
    
    Note over PluginLoad: Plugin sourced at Vim startup
    PluginLoad->>Init: Call llama#init()
    Init->>Init: Setup commands (LlamaEnable, etc.)
    
    alt enable_at_startup == v:true
        Init->>Enable: Call llama#enable()
    end
    
    Enable->>Enable: Register autocmd InsertEnter
    Note over Enable: Setup global keymaps:<br/>- inst trigger (vnoremap)<br/>- inst actions (nnoremap)<br/>- debug toggle (nnoremap)
    
    User->>User: Enter Insert mode
    InsertEnter->>InsertEnter: Trigger autocmd
    InsertEnter->>Enable: Setup FIM trigger
    Note over Enable: inoremap <expr> keymap_fim_trigger
    
    User->>User: Trigger FIM (keymap_fim_trigger)
    User->>Render: FIM response received
    Render->>Render: Create buffer-local accept mappings
    Note over Render: inoremap <buffer> keymap_fim_accept_*
    
    User->>User: Accept or hide suggestion
    User->>Hide: Accept/move cursor
    Hide->>Hide: Remove buffer-local accept mappings
    Note over Hide: iunmap <buffer> keymap_fim_accept_*
```

**Key Points:**
- FIM trigger mapping is created on InsertEnter (per-buffer, per-session)
- FIM accept mappings are created only when suggestion is visible (buffer-local, temporary)
- Instruction and debug mappings are created once at `llama#enable()` (global, persistent)
- All mappings can be disabled/re-enabled via `:LlamaDisable`/`:LlamaEnable`

Sources: [autoload/llama.vim:259-310](), [autoload/llama.vim:339-380](), [autoload/llama.vim:1007-1233](), [autoload/llama.vim:1284-1308]()

## Customizing Key Mappings

All keymaps are configurable via `g:llama_config`. Set these values in your `.vimrc` or `init.lua` before the plugin loads.

### Example: Customizing FIM Keymaps (VimScript)

```vim
" Customize FIM keymaps
let g:llama_config = {
    \ 'keymap_fim_trigger': '<C-Space>',
    \ 'keymap_fim_accept_full': '<C-Y>',
    \ 'keymap_fim_accept_line': '<C-L>',
    \ 'keymap_fim_accept_word': '<C-W>'
    \ }
```

### Example: Customizing Instruction Keymaps (VimScript)

```vim
" Customize instruction keymaps
let g:llama_config.keymap_inst_trigger = '<leader>ai'
let g:llama_config.keymap_inst_rerun = '<leader>ar'
let g:llama_config.keymap_inst_continue = '<leader>ac'
let g:llama_config.keymap_inst_accept = '<CR>'
let g:llama_config.keymap_inst_cancel = '<C-c>'
```

### Example: Complete Keymap Configuration (Lua with lazy.nvim)

```lua
{
    'ggml-org/llama.vim',
    init = function()
        vim.g.llama_config = {
            -- FIM keymaps
            keymap_fim_trigger = '<C-Space>',
            keymap_fim_accept_full = '<C-y>',
            keymap_fim_accept_line = '<C-l>',
            keymap_fim_accept_word = '<C-w>',
            
            -- Instruction keymaps
            keymap_inst_trigger = '<leader>ai',
            keymap_inst_rerun = '<leader>ar',
            keymap_inst_continue = '<leader>ac',
            keymap_inst_accept = '<CR>',
            keymap_inst_cancel = '<C-c>',
            
            -- Debug keymap
            keymap_debug_toggle = '<leader>ad',
        }
    end,
}
```

### Disabling Specific Keymaps

Set a keymap to an empty string to disable it:

```vim
" Disable automatic FIM trigger
let g:llama_config = { 'keymap_fim_trigger': '' }

" Disable debug toggle
let g:llama_config.keymap_debug_toggle = ''
```

Sources: [autoload/llama.vim:85-95](), [README.md:90-107](), [doc/llama.txt:198-210]()

## Configuration Reference

Complete list of keymap configuration parameters in `g:llama_config`:

| Parameter | Default | Type | Description |
|-----------|---------|------|-------------|
| `keymap_fim_trigger` | `<leader>llf` | string | Trigger FIM completion manually |
| `keymap_fim_accept_full` | `<Tab>` | string | Accept entire FIM suggestion |
| `keymap_fim_accept_line` | `<S-Tab>` | string | Accept first line of suggestion |
| `keymap_fim_accept_word` | `<leader>ll]` | string | Accept first word of suggestion |
| `keymap_inst_trigger` | `<leader>lli` | string | Trigger instruction mode (visual) |
| `keymap_inst_rerun` | `<leader>llr` | string | Rerun current instruction |
| `keymap_inst_continue` | `<leader>llc` | string | Continue instruction conversation |
| `keymap_inst_accept` | `<Tab>` | string | Accept instruction result |
| `keymap_inst_cancel` | `<Esc>` | string | Cancel instruction request |
| `keymap_debug_toggle` | `<leader>lld` | string | Toggle debug pane visibility |

**Note:** Set any parameter to an empty string (`''`) to disable that keymap.

Sources: [autoload/llama.vim:85-95](), [autoload/llama.vim:52-64](), [doc/llama.txt:127-137]()

## Technical Implementation

llama.vim uses different mapping strategies for different keymap types:

### FIM Trigger Mapping (Insert Mode, Expression)

Created on `InsertEnter` via autocmd:

```vim
autocmd InsertEnter * inoremap <buffer> <expr> <silent> 
    \ [keymap_fim_trigger] llama#fim_inline(v:false, v:false)
```

The expression mapping allows the function to return an empty string, enabling the keypress to not insert text while still triggering completion logic.

Location: [autoload/llama.vim:345-347]()

### FIM Accept Mappings (Insert Mode, Buffer-Local, Temporary)

Created dynamically in `s:fim_render()` when suggestion is displayed:

```vim
exe 'inoremap <buffer> ' . g:llama_config.keymap_fim_accept_full 
    \ . ' <C-O>:call llama#fim_accept(''full'')<CR>'
exe 'inoremap <buffer> ' . g:llama_config.keymap_fim_accept_line 
    \ . ' <C-O>:call llama#fim_accept(''line'')<CR>'
exe 'inoremap <buffer> ' . g:llama_config.keymap_fim_accept_word 
    \ . ' <C-O>:call llama#fim_accept(''word'')<CR>'
```

Removed in `llama#fim_hide()`:

```vim
exe 'silent! iunmap <buffer> ' . g:llama_config.keymap_fim_accept_full
exe 'silent! iunmap <buffer> ' . g:llama_config.keymap_fim_accept_line
exe 'silent! iunmap <buffer> ' . g:llama_config.keymap_fim_accept_word
```

Location: [autoload/llama.vim:1214-1222](), [autoload/llama.vim:1299-1307]()

### Instruction Mappings (Visual/Normal Mode, Global, Persistent)

Created once in `llama#enable()`:

```vim
" Visual mode trigger
exe "vnoremap <silent> " .. g:llama_config.keymap_inst_trigger  
    \ .. " :LlamaInstruct<CR>"

" Normal mode actions
exe "nnoremap <silent> " .. g:llama_config.keymap_inst_rerun    
    \ .. " :call llama#inst_rerun()<CR>"
exe "nnoremap <silent> " .. g:llama_config.keymap_inst_continue 
    \ .. " :call llama#inst_continue()<CR>"
exe "nnoremap <silent> " .. g:llama_config.keymap_inst_accept   
    \ .. " :call llama#inst_accept()<CR>"
exe "nnoremap <silent> " .. g:llama_config.keymap_inst_cancel   
    \ .. " :call llama#inst_cancel()<CR>"
```

Location: [autoload/llama.vim:352-366]()

### Debug Toggle Mapping (Normal Mode, Global, Persistent)

```vim
exe "nnoremap <silent> " .. g:llama_config.keymap_debug_toggle 
    \ .. " :call llama#debug_toggle()<CR>"
```

Location: [autoload/llama.vim:348-350]()

**Implementation Notes:**
- FIM accept mappings are buffer-local and temporary (only exist while suggestion is visible)
- FIM trigger is per-buffer but persistent within Insert mode session
- Instruction and debug mappings are global and persistent until `:LlamaDisable`
- All mappings use `<silent>` to avoid command echoing
- Accept mappings use `<C-O>` prefix to temporarily exit Insert mode for the command

Sources: [autoload/llama.vim:345-366](), [autoload/llama.vim:1214-1222](), [autoload/llama.vim:1299-1307]()

## Disabling and Toggling Key Mappings

llama.vim provides commands to disable or toggle the plugin functionality, which also affects the key mappings:

| Command | Function | Description |
|---------|----------|-------------|
| `:LlamaEnable` | `llama#init()` | Enable the plugin and its key mappings |
| `:LlamaDisable` | `llama#disable()` | Disable the plugin and remove its key mappings |
| `:LlamaToggle` | `llama#toggle()` | Toggle between enabled and disabled states |

The `llama#disable()` function removes all autocommands in the `llama` group and unmaps the trigger key mapping, effectively disabling all key mappings.

Sources: [autoload/llama.vim:105-118](), [autoload/llama.vim:120-124](), [doc/llama.txt:27-40]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autoload/llama.vim](autoload/llama.vim)
- [doc/llama.txt](doc/llama.txt)

</details>



This page provides a comprehensive reference for all configuration parameters available in `llama.vim` through the `g:llama_config` dictionary. These parameters control server endpoints, model behavior, user interface, caching, context management, and keybindings.

For information about the commands that use these configurations, see [Vim Commands](#4.3). For details about the initialization process that loads these configurations, see [Initialization Process](#5.1).

---

## Configuration Mechanism

All configuration in `llama.vim` is controlled through a single global dictionary variable `g:llama_config`. The plugin defines default values and merges them with user-provided overrides.

**Configuration Flow:**

```mermaid
graph LR
    DefaultConfig["s:default_config<br/>[autoload/llama.vim:65-96]"]
    UserConfig["User-defined<br/>g:llama_config"]
    DeprecatedKeys["Deprecated Key Renames<br/>[autoload/llama.vim:101-123]"]
    MergedConfig["Merged Runtime Config<br/>g:llama_config<br/>[autoload/llama.vim:125]"]
    
    DefaultConfig --> MergedConfig
    UserConfig --> DeprecatedKeys
    DeprecatedKeys --> MergedConfig
    
    MergedConfig --> FIMSystem["FIM Subsystem"]
    MergedConfig --> InstSystem["Instruction Subsystem"]
    MergedConfig --> RingBuffer["Ring Buffer"]
    MergedConfig --> CacheSystem["Cache System"]
    MergedConfig --> UIRendering["UI Rendering"]
```

**Sources:** [autoload/llama.vim:65-126]()

The configuration is set before the plugin loads. Users can define `g:llama_config` in their `.vimrc` or `init.lua`:

**VimScript:**
```vim
" Set entire config dictionary
let g:llama_config = {
    \ 'endpoint_fim': 'http://localhost:8080/infill',
    \ 'auto_fim': v:false
    \ }

" Or modify individual keys
let g:llama_config.show_info = 1
```

**Lua (lazy.nvim):**
```lua
{
    'ggml-org/llama.vim',
    init = function()
        vim.g.llama_config = {
            endpoint_fim = 'http://localhost:8080/infill',
            auto_fim = false
        }
    end,
}
```

**Sources:** [README.md:60-110](), [doc/llama.txt:100-254]()

---

## Configuration Categories

### Server Endpoints

These parameters specify the URLs of the `llama.cpp` server endpoints for different operation modes.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `endpoint_fim` | string | `'http://127.0.0.1:8012/infill'` | Server endpoint for FIM (Fill-in-Middle) completions |
| `endpoint_inst` | string | `'http://127.0.0.1:8012/v1/chat/completions'` | Server endpoint for instruction-based editing |
| `api_key` | string | `''` | Optional API key for server authentication (sent as Bearer token) |
| `model_fim` | string | `''` | Optional model name for FIM requests (useful when server hosts multiple models) |
| `model_inst` | string | `''` | Optional model name for instruction requests |

**Sources:** [autoload/llama.vim:18-22](), [autoload/llama.vim:66-70]()

**Configuration Usage in Code:**

```mermaid
graph TB
    Config["g:llama_config"]
    
    subgraph "FIM Request Building"
        FIMFunc["llama#fim()<br/>[autoload/llama.vim:688-878]"]
        FIMCurl["curl command<br/>[autoload/llama.vim:814-822]"]
        FIMEndpoint["endpoint_fim<br/>[autoload/llama.vim:819]"]
        FIMModel["model_fim<br/>[autoload/llama.vim:824-826]"]
        FIMApiKey["api_key<br/>[autoload/llama.vim:828-830]"]
    end
    
    subgraph "Instruction Request Building"
        InstFunc["llama#inst_send()<br/>[autoload/llama.vim:1453-1505]"]
        InstCurl["curl command<br/>[autoload/llama.vim:1465-1473]"]
        InstEndpoint["endpoint_inst<br/>[autoload/llama.vim:1470]"]
        InstModel["model_inst<br/>[autoload/llama.vim:1475-1477]"]
        InstApiKey["api_key<br/>[autoload/llama.vim:1479-1481]"]
    end
    
    subgraph "Ring Update Background"
        RingFunc["s:ring_update()<br/>[autoload/llama.vim:514-585]"]
        RingCurl["curl command<br/>[autoload/llama.vim:555-563]"]
        RingEndpoint["endpoint_fim<br/>[autoload/llama.vim:560]"]
        RingModel["model_fim<br/>[autoload/llama.vim:565-567]"]
        RingApiKey["api_key<br/>[autoload/llama.vim:569-571]"]
    end
    
    Config --> FIMEndpoint
    Config --> FIMModel
    Config --> FIMApiKey
    Config --> InstEndpoint
    Config --> InstModel
    Config --> InstApiKey
    Config --> RingEndpoint
    Config --> RingModel
    Config --> RingApiKey
    
    FIMEndpoint --> FIMCurl
    FIMModel --> FIMCurl
    FIMApiKey --> FIMCurl
    FIMCurl --> FIMFunc
    
    InstEndpoint --> InstCurl
    InstModel --> InstCurl
    InstApiKey --> InstCurl
    InstCurl --> InstFunc
    
    RingEndpoint --> RingCurl
    RingModel --> RingCurl
    RingApiKey --> RingCurl
    RingCurl --> RingFunc
```

**Sources:** [autoload/llama.vim:688-878](), [autoload/llama.vim:1453-1505](), [autoload/llama.vim:514-585]()

---

### Model Parameters

These parameters control the behavior of the language model during inference.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `n_prefix` | integer | `256` | Number of lines before cursor to include in local context prefix |
| `n_suffix` | integer | `64` | Number of lines after cursor to include in local context suffix |
| `n_predict` | integer | `128` | Maximum number of tokens to generate in a completion |
| `stop_strings` | list | `[]` | List of strings that immediately terminate generation when encountered |
| `t_max_prompt_ms` | integer | `500` | Maximum time (milliseconds) allocated for prompt processing (not yet fully implemented) |
| `t_max_predict_ms` | integer | `1000` | Maximum time (milliseconds) allocated for token prediction |

**Sources:** [autoload/llama.vim:23-28](), [autoload/llama.vim:71-76]()

**Parameter Usage:**

```mermaid
graph TB
    Config["g:llama_config"]
    
    subgraph "FIM Context Extraction"
        FIMCtx["s:fim_ctx_local()<br/>[autoload/llama.vim:594-666]"]
        Prefix["n_prefix<br/>[autoload/llama.vim:603,626]"]
        Suffix["n_suffix<br/>[autoload/llama.vim:604,635]"]
        PrefixLines["getline(pos_y - n_prefix, pos_y - 1)"]
        SuffixLines["getline(pos_y + 1, pos_y + n_suffix)"]
    end
    
    subgraph "FIM Request Parameters"
        FIMReq["Request JSON<br/>[autoload/llama.vim:783-812]"]
        NPredict["n_predict<br/>[autoload/llama.vim:789]"]
        Stop["stop_strings<br/>[autoload/llama.vim:790]"]
        TMaxPrompt["t_max_prompt_ms<br/>[autoload/llama.vim:797]"]
        TMaxPredict["t_max_predict_ms<br/>[autoload/llama.vim:798]"]
    end
    
    subgraph "Instruction Context"
        InstBuild["llama#inst_build()<br/>[autoload/llama.vim:1319-1354]"]
        InstPrefix["n_prefix<br/>[autoload/llama.vim:1320]"]
        InstSuffix["n_suffix<br/>[autoload/llama.vim:1322]"]
    end
    
    Config --> Prefix
    Config --> Suffix
    Config --> NPredict
    Config --> Stop
    Config --> TMaxPrompt
    Config --> TMaxPredict
    Config --> InstPrefix
    Config --> InstSuffix
    
    Prefix --> PrefixLines
    Suffix --> SuffixLines
    PrefixLines --> FIMCtx
    SuffixLines --> FIMCtx
    
    NPredict --> FIMReq
    Stop --> FIMReq
    TMaxPrompt --> FIMReq
    TMaxPredict --> FIMReq
    
    InstPrefix --> InstBuild
    InstSuffix --> InstBuild
```

**Sources:** [autoload/llama.vim:594-666](), [autoload/llama.vim:783-812](), [autoload/llama.vim:1319-1354]()

**Example:** Force single-line completions:
```vim
let g:llama_config.stop_strings = ["\n"]
```

**Example:** Increase context window:
```vim
let g:llama_config.n_prefix = 512
let g:llama_config.n_suffix = 128
```

---

### Behavior Settings

These parameters control the plugin's operational behavior and user interface.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `auto_fim` | boolean | `v:true` | Automatically trigger FIM completion on cursor movement in Insert mode |
| `show_info` | integer | `2` | Display performance information: `0` = disabled, `1` = statusline, `2` = inline virtual text |
| `max_line_suffix` | integer | `8` | Suppress auto-trigger if more than this many characters exist to the right of cursor |
| `max_cache_keys` | integer | `250` | Maximum number of completion responses to cache (LRU eviction) |
| `enable_at_startup` | boolean | `v:true` | Enable plugin functionality when Vim/Neovim starts |

**Sources:** [autoload/llama.vim:29-33](), [autoload/llama.vim:77-80](), [autoload/llama.vim:95]()

**Behavior Control Flow:**

```mermaid
graph TB
    Config["g:llama_config"]
    
    subgraph "Startup"
        Init["llama#init()<br/>[autoload/llama.vim:259-310]"]
        EnableCheck["enable_at_startup<br/>[autoload/llama.vim:307-309]"]
        Enable["llama#enable()<br/>[autoload/llama.vim:339-380]"]
    end
    
    subgraph "Auto-Trigger Logic"
        AutoCmds["llama#setup_autocmds()<br/>[autoload/llama.vim:312-337]"]
        AutoFimCheck["auto_fim check<br/>[autoload/llama.vim:320-325]"]
        CursorMoveI["CursorMovedI autocmd"]
        FIMCall["llama#fim()<br/>[autoload/llama.vim:324]"]
        LineSuffixCheck["max_line_suffix check<br/>[autoload/llama.vim:724-726]"]
    end
    
    subgraph "Cache Management"
        CacheInsert["s:cache_insert()<br/>[autoload/llama.vim:135-152]"]
        MaxKeysCheck["max_cache_keys<br/>[autoload/llama.vim:137]"]
        LRUEvict["LRU eviction<br/>[autoload/llama.vim:139-143]"]
    end
    
    subgraph "Info Display"
        Render["s:fim_render()<br/>[autoload/llama.vim:1007-1233]"]
        ShowInfoCheck["show_info check<br/>[autoload/llama.vim:1152]"]
        StatusLine["statusline update<br/>[autoload/llama.vim:1172]"]
        InlineVirt["inline virtual text<br/>[autoload/llama.vim:1179-1186]"]
    end
    
    Config --> EnableCheck
    EnableCheck --> Enable
    Enable --> AutoCmds
    
    Config --> AutoFimCheck
    AutoFimCheck --> CursorMoveI
    CursorMoveI --> FIMCall
    
    Config --> LineSuffixCheck
    LineSuffixCheck --> FIMCall
    
    Config --> MaxKeysCheck
    MaxKeysCheck --> LRUEvict
    LRUEvict --> CacheInsert
    
    Config --> ShowInfoCheck
    ShowInfoCheck --> StatusLine
    ShowInfoCheck --> InlineVirt
```

**Sources:** [autoload/llama.vim:259-310](), [autoload/llama.vim:312-337](), [autoload/llama.vim:135-152](), [autoload/llama.vim:1007-1233]()

**Example:** Disable auto-completion, only use manual trigger:
```vim
let g:llama_config.auto_fim = v:false
```

**Example:** Reduce cache size for memory-constrained systems:
```vim
let g:llama_config.max_cache_keys = 100
```

---

### Ring Buffer Configuration

The ring buffer accumulates code chunks from various sources to provide additional context to the LLM. These parameters control its size and behavior.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `ring_n_chunks` | integer | `16` | Maximum number of chunks to maintain in the ring buffer (0 to disable) |
| `ring_chunk_size` | integer | `64` | Maximum size of each chunk in lines |
| `ring_scope` | integer | `1024` | Range around cursor (in lines) to gather chunks after FIM completion |
| `ring_update_ms` | integer | `1000` | Interval (milliseconds) between processing queued chunks in normal mode |

**Sources:** [autoload/llama.vim:43-50](), [autoload/llama.vim:81-84]()

**Ring Buffer Sizing Guide:**

| `ring_n_chunks` | `ring_chunk_size` | Approx. Context | Use Case |
|-----------------|-------------------|-----------------|----------|
| 16 | 64 | ~8k tokens | Default, balanced |
| 32 | 64 | ~16k tokens | Medium projects |
| 64 | 64 | ~32k tokens | Large codebases, requires ~32k context |
| 0 | - | Disabled | Minimal memory, only local context |

**Ring Buffer System Architecture:**

```mermaid
graph TB
    Config["g:llama_config"]
    
    subgraph "Chunk Collection"
        PickChunk["s:pick_chunk()<br/>[autoload/llama.vim:416-496]"]
        ChunkSize["ring_chunk_size<br/>[autoload/llama.vim:432,435-438]"]
        Queued["s:ring_queued<br/>[autoload/llama.vim:274]"]
        QueueMax["Max 16 queued<br/>[autoload/llama.vim:489-491]"]
    end
    
    subgraph "Ring Buffer Storage"
        RingChunks["s:ring_chunks<br/>[autoload/llama.vim:273]"]
        MaxChunks["ring_n_chunks<br/>[autoload/llama.vim:423-425]"]
        FIFOEvict["FIFO eviction<br/>[autoload/llama.vim:527-529]"]
    end
    
    subgraph "Background Processing"
        RingUpdate["s:ring_update()<br/>[autoload/llama.vim:514-585]"]
        UpdateInterval["ring_update_ms<br/>[autoload/llama.vim:515]"]
        Timer["timer_start()<br/>[autoload/llama.vim:515]"]
    end
    
    subgraph "Scope-Based Collection"
        FIMAutoCollect["Auto-collection in llama#fim<br/>[autoload/llama.vim:867-877]"]
        Scope["ring_scope<br/>[autoload/llama.vim:871,874]"]
        ScopePrefix["getline(pos_y - ring_scope, pos_y - n_prefix)"]
        ScopeSuffix["getline(pos_y + n_suffix, pos_y + ring_chunk_size)"]
    end
    
    Config --> ChunkSize
    Config --> MaxChunks
    Config --> UpdateInterval
    Config --> Scope
    
    ChunkSize --> PickChunk
    PickChunk --> Queued
    Queued --> QueueMax
    
    MaxChunks --> FIFOEvict
    FIFOEvict --> RingChunks
    
    UpdateInterval --> Timer
    Timer --> RingUpdate
    RingUpdate --> RingChunks
    
    Scope --> ScopePrefix
    Scope --> ScopeSuffix
    ScopePrefix --> PickChunk
    ScopeSuffix --> PickChunk
```

**Sources:** [autoload/llama.vim:416-496](), [autoload/llama.vim:514-585](), [autoload/llama.vim:867-877]()

**Example:** Disable ring buffer for minimal memory usage:
```vim
let g:llama_config.ring_n_chunks = 0
```

**Example:** Aggressive context collection for large codebases:
```vim
let g:llama_config.ring_n_chunks = 32
let g:llama_config.ring_chunk_size = 128
let g:llama_config.ring_scope = 2048
```

---

### Keymap Configuration

All keybindings are fully customizable. Set to empty string `''` to disable a specific keymap.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `keymap_fim_trigger` | string | `"<leader>llf"` | Manually trigger FIM completion |
| `keymap_fim_accept_full` | string | `"<Tab>"` | Accept entire completion suggestion |
| `keymap_fim_accept_line` | string | `"<S-Tab>"` | Accept only first line of suggestion |
| `keymap_fim_accept_word` | string | `"<leader>ll]"` | Accept only first word of suggestion |
| `keymap_inst_trigger` | string | `"<leader>lli"` | Trigger instruction-based editing (visual mode) |
| `keymap_inst_rerun` | string | `"<leader>llr"` | Rerun last instruction |
| `keymap_inst_continue` | string | `"<leader>llc"` | Continue multi-turn instruction conversation |
| `keymap_inst_accept` | string | `"<Tab>"` | Accept instruction result |
| `keymap_inst_cancel` | string | `"<Esc>"` | Cancel/dismiss instruction result |
| `keymap_debug_toggle` | string | `"<leader>lld"` | Toggle debug pane visibility |

**Sources:** [autoload/llama.vim:52-63](), [autoload/llama.vim:85-94]()

**Keymap Registration Flow:**

```mermaid
graph TB
    Config["g:llama_config"]
    
    subgraph "Enable Phase"
        Enable["llama#enable()<br/>[autoload/llama.vim:339-380]"]
        FIMTrigger["keymap_fim_trigger<br/>[autoload/llama.vim:345-347]"]
        InstTrigger["keymap_inst_trigger<br/>[autoload/llama.vim:352-354]"]
        InstRerun["keymap_inst_rerun<br/>[autoload/llama.vim:355-357]"]
        InstContinue["keymap_inst_continue<br/>[autoload/llama.vim:358-360]"]
        InstAccept["keymap_inst_accept<br/>[autoload/llama.vim:361-363]"]
        InstCancel["keymap_inst_cancel<br/>[autoload/llama.vim:364-366]"]
        DebugToggle["keymap_debug_toggle<br/>[autoload/llama.vim:348-350]"]
    end
    
    subgraph "Render Phase - Accept Keys"
        Render["s:fim_render()<br/>[autoload/llama.vim:1007-1233]"]
        AcceptFull["keymap_fim_accept_full<br/>[autoload/llama.vim:1214-1216]"]
        AcceptLine["keymap_fim_accept_line<br/>[autoload/llama.vim:1217-1219]"]
        AcceptWord["keymap_fim_accept_word<br/>[autoload/llama.vim:1220-1222]"]
    end
    
    subgraph "Disable Phase - Cleanup"
        Disable["llama#disable()<br/>[autoload/llama.vim:187-228]"]
        UnmapFIM["Unmap FIM keys<br/>[autoload/llama.vim:193-204]"]
        UnmapInst["Unmap Inst keys<br/>[autoload/llama.vim:209-223]"]
        UnmapDebug["Unmap Debug key<br/>[autoload/llama.vim:206-208]"]
    end
    
    Config --> FIMTrigger
    Config --> InstTrigger
    Config --> InstRerun
    Config --> InstContinue
    Config --> InstAccept
    Config --> InstCancel
    Config --> DebugToggle
    Config --> AcceptFull
    Config --> AcceptLine
    Config --> AcceptWord
    
    FIMTrigger --> Enable
    InstTrigger --> Enable
    InstRerun --> Enable
    InstContinue --> Enable
    InstAccept --> Enable
    InstCancel --> Enable
    DebugToggle --> Enable
    
    AcceptFull --> Render
    AcceptLine --> Render
    AcceptWord --> Render
    
    Enable --> Disable
    Disable --> UnmapFIM
    Disable --> UnmapInst
    Disable --> UnmapDebug
```

**Sources:** [autoload/llama.vim:339-380](), [autoload/llama.vim:1007-1233](), [autoload/llama.vim:187-228]()

**Example:** Use Ctrl-Space for accepting completions:
```vim
let g:llama_config.keymap_fim_accept_full = "<C-Space>"
```

**Example:** Disable instruction mode entirely:
```vim
let g:llama_config.keymap_inst_trigger = ''
let g:llama_config.keymap_inst_rerun = ''
let g:llama_config.keymap_inst_continue = ''
let g:llama_config.keymap_inst_accept = ''
let g:llama_config.keymap_inst_cancel = ''
```

---

### Visual Customization

`llama.vim` provides highlight groups for customizing the appearance of suggestions and information text.

**Highlight Groups:**

| Highlight Group | Purpose | Default |
|-----------------|---------|---------|
| `llama_hl_fim_hint` | FIM completion suggestion text | `guifg=#ff772f ctermfg=202` |
| `llama_hl_fim_info` | Performance information text | `guifg=#77ff2f ctermfg=119` |
| `llama_hl_inst_src` | Highlighted selection in instruction mode | `guibg=#554433 ctermbg=236` |
| `llama_hl_inst_virt_proc` | Processing status virtual text | `guifg=#77ff2f ctermfg=119` |
| `llama_hl_inst_virt_gen` | Generating status virtual text | `guifg=#77ff2f ctermfg=119` |
| `llama_hl_inst_virt_ready` | Ready status virtual text | `guifg=#ff772f ctermfg=202` |

**Sources:** [autoload/llama.vim:2-14]()

**Highlight Group Registration:**

```mermaid
graph TB
    subgraph "FIM Highlights"
        FIMHintDef["highlight default llama_hl_fim_hint<br/>[autoload/llama.vim:5]"]
        FIMInfoDef["highlight default llama_hl_fim_info<br/>[autoload/llama.vim:6]"]
        
        InitCheck["llama#init()<br/>[autoload/llama.vim:259-310]"]
        PropType["prop_type_add()<br/>Vim only<br/>[autoload/llama.vim:299-304]"]
        
        RenderUsage["s:fim_render()<br/>[autoload/llama.vim:1007-1233]"]
        NvimExtmark["nvim_buf_set_extmark()<br/>[autoload/llama.vim:1179-1186]"]
        VimPropAdd["prop_add()<br/>[autoload/llama.vim:1191-1210]"]
    end
    
    subgraph "Instruction Highlights"
        InstSrcDef["highlight default llama_hl_inst_src<br/>[autoload/llama.vim:9]"]
        InstProcDef["highlight default llama_hl_inst_virt_proc<br/>[autoload/llama.vim:12]"]
        InstGenDef["highlight default llama_hl_inst_virt_gen<br/>[autoload/llama.vim:13]"]
        InstReadyDef["highlight default llama_hl_inst_virt_ready<br/>[autoload/llama.vim:14]"]
        
        InstUsage["s:inst_update()<br/>[autoload/llama.vim:1526-1592]"]
        InstExtmark["nvim_buf_set_extmark()<br/>[autoload/llama.vim:1436-1440]"]
        InstVirt["virt_lines with hl_group<br/>[autoload/llama.vim:1556-1587]"]
    end
    
    FIMHintDef --> InitCheck
    FIMInfoDef --> InitCheck
    InitCheck --> PropType
    
    PropType --> RenderUsage
    RenderUsage --> NvimExtmark
    RenderUsage --> VimPropAdd
    
    InstSrcDef --> InstUsage
    InstProcDef --> InstUsage
    InstGenDef --> InstUsage
    InstReadyDef --> InstUsage
    
    InstUsage --> InstExtmark
    InstUsage --> InstVirt
```

**Sources:** [autoload/llama.vim:2-14](), [autoload/llama.vim:259-310](), [autoload/llama.vim:1007-1233](), [autoload/llama.vim:1526-1592]()

**Example:** Customize colors in VimScript:
```vim
highlight llama_hl_fim_hint guifg=#f8732e ctermfg=209
highlight llama_hl_fim_info guifg=#50fa7b ctermfg=119
```

**Example:** Customize colors in Lua:
```lua
vim.api.nvim_set_hl(0, "llama_hl_fim_hint", {fg = "#f8732e", ctermfg=209})
vim.api.nvim_set_hl(0, "llama_hl_fim_info", {fg = "#50fa7b", ctermfg=119})
```

**Sources:** [doc/llama.txt:255-270]()

---

## Complete Configuration Reference

**Default Configuration Dictionary:**

The complete default configuration is defined in [autoload/llama.vim:65-96]():

```vim
let s:default_config = {
    \ 'endpoint_fim':           'http://127.0.0.1:8012/infill',
    \ 'endpoint_inst':          'http://127.0.0.1:8012/v1/chat/completions',
    \ 'model_fim':              '',
    \ 'model_inst':             '',
    \ 'api_key':                '',
    \ 'n_prefix':               256,
    \ 'n_suffix':               64,
    \ 'n_predict':              128,
    \ 'stop_strings':           [],
    \ 't_max_prompt_ms':        500,
    \ 't_max_predict_ms':       1000,
    \ 'show_info':              2,
    \ 'auto_fim':               v:true,
    \ 'max_line_suffix':        8,
    \ 'max_cache_keys':         250,
    \ 'ring_n_chunks':          16,
    \ 'ring_chunk_size':        64,
    \ 'ring_scope':             1024,
    \ 'ring_update_ms':         1000,
    \ 'keymap_fim_trigger':     "<leader>llf",
    \ 'keymap_fim_accept_full': "<Tab>",
    \ 'keymap_fim_accept_line': "<S-Tab>",
    \ 'keymap_fim_accept_word': "<leader>ll]",
    \ 'keymap_inst_trigger':    "<leader>lli",
    \ 'keymap_inst_rerun':      "<leader>llr",
    \ 'keymap_inst_continue':   "<leader>llc",
    \ 'keymap_inst_accept':     "<Tab>",
    \ 'keymap_inst_cancel':     "<Esc>",
    \ 'keymap_debug_toggle':    "<leader>lld",
    \ 'enable_at_startup':      v:true,
    \ }
```

**Configuration Merging Process:**

```mermaid
graph LR
    UserVimRC[".vimrc or init.lua<br/>User sets g:llama_config"]
    GetConfig["get(g:, 'llama_config', s:default_config)<br/>[autoload/llama.vim:98]"]
    RenameLoop["Deprecation Rename Loop<br/>[autoload/llama.vim:111-123]"]
    ExtendNew["extendnew(s:default_config, llama_config, 'force')<br/>[autoload/llama.vim:125]"]
    GlobalConfig["Final g:llama_config<br/>Runtime configuration"]
    
    UserVimRC --> GetConfig
    GetConfig --> RenameLoop
    RenameLoop --> ExtendNew
    ExtendNew --> GlobalConfig
    
    GlobalConfig --> AllSubsystems["All Subsystems"]
```

**Sources:** [autoload/llama.vim:98-126]()

---

## Deprecated Configuration Keys

For backwards compatibility, the plugin automatically renames deprecated keys with a warning message:

| Deprecated Key | Current Key | Version Changed |
|----------------|-------------|-----------------|
| `endpoint` | `endpoint_fim` | Pre-2024 |
| `model` | `model_fim` | Pre-2024 |
| `keymap_trigger` | `keymap_fim_trigger` | Pre-2024 |
| `keymap_accept_full` | `keymap_fim_accept_full` | Pre-2024 |
| `keymap_accept_line` | `keymap_fim_accept_line` | Pre-2024 |
| `keymap_accept_word` | `keymap_fim_accept_word` | Pre-2024 |
| `keymap_debug` | `keymap_debug_toggle` | Pre-2024 |

**Sources:** [autoload/llama.vim:101-123]()

When a deprecated key is detected, a warning is displayed:
```
llama.vim: {old_key} is deprecated, use {new_key} instead
```

The plugin automatically performs the rename and removes the old key from the configuration dictionary.

---

## Configuration Examples by Use Case

### Minimal Configuration (Low Memory)

```vim
let g:llama_config = {
    \ 'endpoint_fim': 'http://127.0.0.1:8012/infill',
    \ 'ring_n_chunks': 0,
    \ 'max_cache_keys': 50,
    \ 'n_predict': 64,
    \ 'show_info': 0
    \ }
```

### High-Performance Configuration (Powerful Machine)

```vim
let g:llama_config = {
    \ 'endpoint_fim': 'http://127.0.0.1:8012/infill',
    \ 'n_prefix': 512,
    \ 'n_suffix': 256,
    \ 'n_predict': 256,
    \ 'ring_n_chunks': 64,
    \ 'ring_chunk_size': 128,
    \ 'max_cache_keys': 500
    \ }
```

### Manual-Only Mode (No Auto-Completion)

```vim
let g:llama_config = {
    \ 'auto_fim': v:false,
    \ 'show_info': 1,
    \ 'keymap_fim_trigger': '<C-Space>'
    \ }
```

### Remote Server Configuration

```vim
let g:llama_config = {
    \ 'endpoint_fim': 'https://my-server.com:8443/infill',
    \ 'endpoint_inst': 'https://my-server.com:8443/v1/chat/completions',
    \ 'api_key': 'my-secret-key',
    \ 'model_fim': 'qwen2.5-coder-7b',
    \ 'model_inst': 'qwen2.5-coder-32b'
    \ }
```

### Large Codebase Configuration

```vim
let g:llama_config = {
    \ 'ring_n_chunks': 32,
    \ 'ring_chunk_size': 128,
    \ 'ring_scope': 2048,
    \ 'n_prefix': 512,
    \ 'n_suffix': 128,
    \ 'max_cache_keys': 500
    \ }
```

**Sources:** [README.md:60-110](), [doc/llama.txt:214-254]()

---

# Page: Vim Commands

# Vim Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoload/llama.vim](autoload/llama.vim)
- [autoload/llama_debug.vim](autoload/llama_debug.vim)
- [doc/llama.txt](doc/llama.txt)

</details>



## Purpose and Scope

This page documents all Ex commands (`:Llama*` commands) provided by llama.vim that can be executed in Vim's command mode. These commands control plugin state, trigger specific functionality, and manage debugging tools.

For keybinding configuration and default mappings, see [Key Mappings](#4.1). For underlying function implementations, see [API Reference](#8).

---

## Command Overview

llama.vim provides seven Ex commands organized into three categories:

| Command | Category | Function Called | Description |
|---------|----------|-----------------|-------------|
| `:LlamaEnable` | Plugin Control | `llama#enable()` | Enable plugin functionality |
| `:LlamaDisable` | Plugin Control | `llama#disable()` | Disable plugin functionality |
| `:LlamaToggle` | Plugin Control | `llama#toggle()` | Toggle enable/disable state |
| `:LlamaToggleAutoFim` | Plugin Control | `llama#toggle_auto_fim()` | Toggle automatic FIM triggering |
| `:LlamaInstruct` | Instruction Mode | `llama#inst()` | Trigger instruction-based editing |
| `:LlamaDebugToggle` | Debug | `llama_debug#toggle()` | Toggle debug pane visibility |
| `:LlamaDebugClear` | Debug | `llama_debug#clear()` | Clear debug log buffer |

**Sources:** [autoload/llama.vim:248-257](), [autoload/llama_debug.vim:134-139](), [doc/llama.txt:31-63]()

---

## Plugin Control Commands

### :LlamaEnable

```vim
:LlamaEnable
```

**Purpose:** Activates the llama.vim plugin for the current Vim/Neovim session.

**Behavior:**
- Registers all autocmds in the `llama` augroup for FIM triggers and context gathering
- Sets up keymaps for FIM accept actions and instruction mode triggers
- Initializes ring buffer background updates (if `ring_n_chunks > 0`)
- Sets internal state variable `s:llama_enabled = v:true`

**Implementation:** Calls [autoload/llama.vim:339-380]() `llama#enable()` function.

**Effect on State:**

```mermaid
stateDiagram-v2
    [*] --> Disabled
    Disabled --> Enabled: :LlamaEnable
    Enabled --> Disabled: :LlamaDisable
    
    state Enabled {
        [*] --> AutoFimOn
        AutoFimOn --> AutoFimOff: :LlamaToggleAutoFim
        AutoFimOff --> AutoFimOn: :LlamaToggleAutoFim
    }
```

**Sources:** [autoload/llama.vim:339-380](), [doc/llama.txt:38-41]()

---

### :LlamaDisable

```vim
:LlamaDisable
```

**Purpose:** Deactivates the llama.vim plugin for the current Vim/Neovim session.

**Behavior:**
- Hides any visible FIM completion hints via `llama#fim_hide()`
- Removes all autocmds from the `llama` augroup
- Unmaps all configured keybindings (FIM, instruction, debug)
- Sets internal state variable `s:llama_enabled = v:false`

**Implementation:** Calls [autoload/llama.vim:187-228]() `llama#disable()` function.

**Note:** The unmap operations at [autoload/llama.vim:193-223]() may not work properly in all cases (see comment at line 192).

**Sources:** [autoload/llama.vim:187-228](), [doc/llama.txt:33-36]()

---

### :LlamaToggle

```vim
:LlamaToggle
```

**Purpose:** Toggles the plugin between enabled and disabled states.

**Behavior:**
- If currently enabled, calls `:LlamaDisable`
- If currently disabled, calls `:LlamaEnable`

**Implementation:** Calls [autoload/llama.vim:230-236]() `llama#toggle()` function which checks `s:llama_enabled` state variable.

**Sources:** [autoload/llama.vim:230-236](), [doc/llama.txt:43-46]()

---

### :LlamaToggleAutoFim

```vim
:LlamaToggleAutoFim
```

**Purpose:** Toggles automatic FIM completion triggering without disabling the entire plugin.

**Behavior:**
- Inverts the `g:llama_config.auto_fim` configuration value
- Calls `llama#setup_autocmds()` to update autocmd registration based on new state
- When enabled, FIM triggers on `CursorMovedI` events
- When disabled, FIM only triggers via manual keymap

**Implementation:** Calls [autoload/llama.vim:238-246]() `llama#toggle_auto_fim()` function.

**Autocmd Registration Logic:**

```mermaid
graph TB
    Toggle["llama#toggle_auto_fim()"]
    Invert["Invert g:llama_config.auto_fim"]
    Setup["llama#setup_autocmds()"]
    Check{"auto_fim == true?"}
    Register["Register CursorMovedI autocmds"]
    Skip["Skip automatic triggers"]
    
    Toggle --> Invert
    Invert --> Setup
    Setup --> Check
    Check -->|yes| Register
    Check -->|no| Skip
    
    Register --> AutoFIM["CursorMovedI triggers llama#fim()"]
    Skip --> ManualOnly["Only manual keymap triggers FIM"]
```

**Sources:** [autoload/llama.vim:238-246](), [autoload/llama.vim:312-337](), [doc/llama.txt:48-51]()

---

## Instruction Mode Commands

### :LlamaInstruct

```vim
:[range]LlamaInstruct
```

**Purpose:** Initiates instruction-based editing on selected text using natural language commands.

**Range Support:** This command accepts a visual selection range. When invoked:
- Without visual selection: operates on entire buffer (`%` range)
- With visual selection: operates on selected lines

**Command Definition:** [autoload/llama.vim:254]() defines this as `command! -range=% LlamaInstruct call llama#inst(<line1>, <line2>)`

**Execution Flow:**

```mermaid
graph TB
    Cmd[":LlamaInstruct"]
    WarmUp["Send warm-up request<br/>n_predict=0, cache_prompt=true"]
    Prompt["input('Instruction: ')"]
    CheckEmpty{"instruction<br/>empty?"}
    Return["return (cancel)"]
    CreateReq["Create inst request state<br/>s:inst_reqs[req_id]"]
    Highlight["Highlight selected text<br/>llama_hl_inst_src"]
    VirtText["Display virtual text<br/>status: 'proc'"]
    BuildMsg["llama#inst_build()"]
    Send["llama#inst_send()"]
    Stream["Stream response<br/>update status: 'gen' -> 'ready'"]
    
    Cmd --> WarmUp
    WarmUp --> Prompt
    Prompt --> CheckEmpty
    CheckEmpty -->|yes| Return
    CheckEmpty -->|no| CreateReq
    CreateReq --> Highlight
    Highlight --> VirtText
    VirtText --> BuildMsg
    BuildMsg --> Send
    Send --> Stream
```

**Request State Object:** Each instruction request creates an entry in `s:inst_reqs` dictionary [autoload/llama.vim:1417-1429]():

| Field | Type | Purpose |
|-------|------|---------|
| `id` | Number | Unique request identifier |
| `bufnr` | Number | Target buffer number |
| `range` | List | `[line_start, line_end]` |
| `status` | String | `'proc'` \| `'gen'` \| `'ready'` |
| `result` | String | Accumulated LLM response |
| `inst` | String | User instruction text |
| `inst_prev` | List | Message history for continuation |
| `job` | Job | Async job handle |
| `n_gen` | Number | Token generation counter |
| `extmark` | Number | Highlight extmark ID |
| `extmark_virt` | Number | Virtual text extmark ID |

**Status Progression:**

```mermaid
stateDiagram-v2
    [*] --> proc: :LlamaInstruct
    proc --> gen: first token received
    gen --> ready: stream complete
    ready --> proc: leader+llr (rerun)
    ready --> proc: leader+llc (continue)
    ready --> [*]: Tab (accept)
    ready --> [*]: Esc (cancel)
    proc --> [*]: Esc (cancel)
    gen --> [*]: Esc (cancel)
```

**Message Building:** [autoload/llama.vim:1319-1354]() `llama#inst_build()` constructs the request:
1. Extracts `PREFIX` (lines before selection)
2. Extracts `SELECTION` (selected lines)
3. Extracts `SUFFIX` (lines after selection)
4. Gathers `CONTEXT` from ring buffer via `s:ring_get_extra()`
5. Builds system message with JSON payload
6. Appends user instruction message

**Sources:** [autoload/llama.vim:254](), [autoload/llama.vim:1356-1451](), [autoload/llama.vim:1319-1354](), [doc/llama.txt:53-54]()

---

## Debug Commands

### :LlamaDebugToggle

```vim
:LlamaDebugToggle
```

**Purpose:** Opens or closes the debug pane buffer displaying plugin activity logs.

**Behavior:**
- If debug pane visible: closes the window
- If debug pane hidden/non-existent: opens in bottom split
- Debug buffer name: `[llama.vim-debug]`

**Implementation:** Calls [autoload/llama_debug.vim:106-123]() `llama_debug#toggle()` function.

**Buffer Properties:**
- `buftype=nofile` - scratch buffer, not associated with file
- `bufhidden=hide` - buffer hidden when window closed
- `noswapfile` - no swap file created
- `nomodifiable` - read-only
- `foldmethod=marker` with `{{{` `}}}` markers
- `foldlevel=0` - all folds closed by default
- `foldcolumn=2` - shows fold indicators

**Log Display Format:**

```
HH:MM:SS | message | detail_line_0 {{{
detail_line_1
detail_line_2
...
}}}
HH:MM:SS | message
```

Logs are displayed newest-first (top of buffer).

**Buffer Lifecycle:**

```mermaid
graph TB
    Toggle["llama_debug#toggle()"]
    Check{"bufwinnr(bufnr)<br/>!= -1?"}
    Close["Close window"]
    CheckBuf{"bufexists(bufnr)?"}
    OpenExist["botright sbuffer bufnr"]
    Create["s:ensure_buf()<br/>create new buffer"]
    Flush["s:flush_sched()"]
    
    Toggle --> Check
    Check -->|visible| Close
    Check -->|hidden| CheckBuf
    CheckBuf -->|yes| OpenExist
    CheckBuf -->|no| Create
    OpenExist --> Flush
    Create --> Flush
```

**Sources:** [autoload/llama_debug.vim:106-123](), [autoload/llama_debug.vim:12-34](), [doc/llama.txt:60-62]()

---

### :LlamaDebugClear

```vim
:LlamaDebugClear
```

**Purpose:** Clears all accumulated log entries from the debug pane.

**Behavior:**
- Resets `s:debug.log` to empty list
- If debug buffer exists, deletes all lines
- Does not close debug pane window if open

**Implementation:** Calls [autoload/llama_debug.vim:125-132]() `llama_debug#clear()` function.

**Sources:** [autoload/llama_debug.vim:125-132](), [doc/llama.txt:56-58]()

---

## Command Registration

All commands are registered during plugin initialization:

```mermaid
graph TB
    Init["llama#init()"]
    Setup["llama#setup()"]
    DebugSetup["llama#debug_setup()"]
    
    RegMain["Register main commands:<br/>LlamaEnable<br/>LlamaDisable<br/>LlamaToggle<br/>LlamaToggleAutoFim<br/>LlamaInstruct"]
    
    RegDebug["Register debug commands:<br/>LlamaDebugToggle<br/>LlamaDebugClear"]
    
    Init --> Setup
    Setup --> RegMain
    Setup --> DebugSetup
    DebugSetup --> RegDebug
    
    CheckStartup{"g:llama_config<br/>.enable_at_startup?"}
    Enable["llama#enable()"]
    
    Init --> CheckStartup
    CheckStartup -->|true| Enable
```

**Registration Locations:**
- Main commands: [autoload/llama.vim:248-257]() in `llama#setup()`
- Debug commands: [autoload/llama_debug.vim:137-138]() in `llama_debug#setup()`
- Called from: [autoload/llama.vim:259-309]() in `llama#init()`

**Sources:** [autoload/llama.vim:248-257](), [autoload/llama_debug.vim:134-139](), [autoload/llama.vim:259-309]()

---

## Command Usage Examples

### Example 1: Toggle Plugin On/Off

```vim
" Disable during large refactoring to avoid distractions
:LlamaDisable

" Re-enable when ready for AI assistance
:LlamaEnable

" Quick toggle
:LlamaToggle
```

### Example 2: Selective Auto-FIM Control

```vim
" Disable auto-completion but keep manual triggers
:LlamaToggleAutoFim

" Now FIM only triggers via keymap_fim_trigger (default: <leader>llf)
" Use manual trigger when typing specific code sections

" Re-enable auto-completion
:LlamaToggleAutoFim
```

### Example 3: Instruction Mode Workflow

```vim
" 1. Visually select code block
" 2. Enter command mode with selection active
:'<,'>LlamaInstruct

" 3. Type instruction when prompted:
"    Instruction: Add error handling with try-catch

" 4. Watch status updates in virtual text:
"    Processing ... -> Generating: 45 tokens -> Ready

" 5. Use action keymaps:
"    <Tab>       - Accept changes
"    <leader>llr - Rerun with same instruction
"    <leader>llc - Continue with new instruction
"    <Esc>       - Cancel
```

### Example 4: Debug Workflow

```vim
" Open debug pane to monitor plugin activity
:LlamaDebugToggle

" Reproduce issue while watching logs
" ... trigger FIM or instruction mode ...

" Clear logs before next test
:LlamaDebugClear

" Close debug pane
:LlamaDebugToggle
```

**Sources:** [doc/llama.txt:17-28](), usage patterns inferred from command implementations

---

## Command-to-Function Mapping

The following diagram shows how Ex commands map to internal functions and what state they affect:

```mermaid
graph LR
    subgraph "Ex Commands"
        CE[":LlamaEnable"]
        CD[":LlamaDisable"]
        CT[":LlamaToggle"]
        CAF[":LlamaToggleAutoFim"]
        CI[":LlamaInstruct"]
        CDT[":LlamaDebugToggle"]
        CDC[":LlamaDebugClear"]
    end
    
    subgraph "Function Layer"
        FE["llama#enable()"]
        FD["llama#disable()"]
        FT["llama#toggle()"]
        FAF["llama#toggle_auto_fim()"]
        FI["llama#inst()"]
        FDT["llama_debug#toggle()"]
        FDC["llama_debug#clear()"]
    end
    
    subgraph "State Variables"
        SE["s:llama_enabled"]
        SAF["g:llama_config.auto_fim"]
        SIR["s:inst_reqs{}"]
        SDL["s:debug.log[]"]
        SDB["s:debug.bufnr"]
    end
    
    CE --> FE
    CD --> FD
    CT --> FT
    CAF --> FAF
    CI --> FI
    CDT --> FDT
    CDC --> FDC
    
    FE --> SE
    FD --> SE
    FT --> SE
    FAF --> SAF
    FI --> SIR
    FDT --> SDB
    FDC --> SDL
```

**Sources:** [autoload/llama.vim:248-257](), [autoload/llama_debug.vim:134-139]()

---

## Related Pages

- [Key Mappings](#4.1) - Default keybindings and customization
- [Configuration Options](#4.2) - All `g:llama_config` parameters
- [Initialization Process](#5.1) - Plugin loading sequence
- [Event Handling](#5.2) - Autocmd registration details
- [API Reference](#8) - Complete function signatures

---

# Page: Plugin Architecture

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

# Page: Initialization Process

# Initialization Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoload/llama.vim](autoload/llama.vim)
- [plugin/llama.vim](plugin/llama.vim)

</details>



This page documents the initialization process of the llama.vim plugin - how it bootstraps itself, sets up necessary components, and prepares the editor environment for AI-assisted completions. For details on how the plugin responds to editor events after initialization, see [Event Handling](#5.2).

## Overview

The llama.vim initialization process sets up all the necessary components for the plugin to function properly. When Vim/Neovim loads the plugin, a chain of function calls establishes the plugin's commands, variables, highlight groups, autocommands, and timers. The initialization ensures that the plugin integrates properly with the editor and can communicate with the external llama.cpp server.

```mermaid
flowchart TD
    subgraph "Vim Plugin Loading"
        pluginFile["plugin/llama.vim"]
    end
    
    subgraph "Core Initialization"
        init["llama#init()"]
        prereq["Check Prerequisites"]
        commands["Setup Commands"]
        vars["Initialize Variables"]
        ghost["Detect Ghost Text Support"]
        highlight["Define Highlight Groups"]
        autocmds["Register Autocommands"]
        buffer["Start Ring Buffer Timer"]
    end
    
    pluginFile --> init
    init --> prereq
    prereq --> commands
    commands --> vars
    vars --> ghost
    ghost --> highlight
    highlight --> autocmds
    autocmds --> buffer
```

**Diagram: Initialization Flow**

Sources: [plugin/llama.vim:1-2](), [autoload/llama.vim:126-201]()

## Entry Point

The initialization process begins when Vim loads the llama.vim plugin:

1. Vim loads `plugin/llama.vim`
2. `plugin/llama.vim` calls the function `llama#init()`
3. `llama#init()` performs the complete initialization sequence

This simple entry point allows the plugin to be loaded efficiently through Vim's autoload mechanism, which only loads the full implementation when the plugin is actually used.

Sources: [plugin/llama.vim:1-2](), [autoload/llama.vim:126-201]()

## Prerequisite Check

Before proceeding with initialization, the plugin checks if the required external command `curl` is available:

```mermaid
flowchart TD
    init["llama#init()"] --> check["Check for curl availability"]
    check -->|"curl exists"| continue["Continue initialization"]
    check -->|"curl not found"| error["Display error message and exit"]
    
    style check fill:white,stroke:black
    style error fill:white,stroke:black
    style continue fill:white,stroke:black
```

**Diagram: Prerequisite Check**

If `curl` is not available, the plugin displays a warning message and stops the initialization process, as curl is required for HTTP communication with the llama.cpp server.

Sources: [autoload/llama.vim:127-132]()

## Command Setup

After checking prerequisites, the plugin sets up Vim commands for controlling the plugin:

| Command | Function | Purpose |
|---------|----------|---------|
| `LlamaEnable` | `llama#init()` | Enables or re-enables the plugin |
| `LlamaDisable` | `llama#disable()` | Disables the plugin by removing autocommands and mappings |
| `LlamaToggle` | `llama#toggle()` | Toggles between enabled and disabled states |

The command setup is handled by the `llama#setup_commands()` function, which defines these commands to allow users to control the plugin's operation.

Sources: [autoload/llama.vim:120-124](), [autoload/llama.vim:134]()

## Variable Initialization

The plugin initializes several internal state variables to track its operation:

```mermaid
classDiagram
    class StateVariables {
        s:fim_data : {}
        s:ring_chunks : []
        s:ring_queued : []
        s:ring_n_evict : 0
        s:hint_shown : v:false
        s:pos_y_pick : -9999
        s:indent_last : -1
        s:timer_fim : -1
        s:t_last_move : reltime()
        s:current_job : v:null
        s:ghost_text_nvim : boolean
        s:ghost_text_vim : boolean
    }
```

**Diagram: Internal State Variables**

These variables track:
- FIM (Fill-In-the-Middle) data and state
- Ring buffer chunks for context management
- UI state for ghost text display
- Cursor position and movement tracking
- Job management for server communication

Sources: [autoload/llama.vim:136-152]()

## Ghost Text Implementation Detection

The plugin detects which ghost text implementation to use based on editor capabilities:

```mermaid
flowchart TD
    detect["Detect Ghost Text Support"] --> nvim{"Using\nNeovim?"}
    nvim -->|"Yes"| checkExtmark{"Has\nextmark\nsupport?"}
    nvim -->|"No"| checkTextprop{"Has\ntextprop\nsupport?"}
    
    checkExtmark -->|"Yes"| useNvim["Use Neovim ghost text\nimplementation\n(s:ghost_text_nvim = true)"]
    checkTextprop -->|"Yes"| useVim["Use Vim ghost text\nimplementation\n(s:ghost_text_vim = true)"]
    
    checkExtmark -->|"No"| noSupport["No ghost text support"]
    checkTextprop -->|"No"| noSupport
```

**Diagram: Ghost Text Implementation Detection**

- For Neovim: Uses the `nvim_buf_get_mark` function (extmarks)
- For Vim: Uses the `textprop` feature (text properties)

This allows the plugin to display ghost text (completion suggestions) appropriately regardless of which editor is being used.

Sources: [autoload/llama.vim:151-167]()

## Highlight Groups Setup

For Vim's text property-based ghost text, the plugin sets up highlight groups:

1. `llama_hl_hint`: Used for displaying completion suggestions
2. `llama_hl_info`: Used for displaying information about the completion

The plugin ensures that these text property types exist and are associated with the corresponding highlight groups so that the virtual text will be properly styled.

Sources: [autoload/llama.vim:158-166]()

## Autocommands Registration

The plugin sets up various autocommands to respond to editor events:

```mermaid
flowchart TD
    subgraph "Autocommands Group (llama)"
        input["Input Handling"]
        movement["Cursor Movement"]
        completion["Completion System"]
        context["Context Gathering"]
    end
    
    input --> insEnter["InsertEnter:\nMap trigger key"]
    input --> insLeave["InsertLeavePre:\nHide suggestions"]
    
    movement --> cursorMoved["CursorMoved:\nHandle cursor movement"]
    movement --> cursorMovedI["CursorMovedI:\nHandle cursor movement\nin insert mode"]
    
    completion --> completeChanged["CompleteChanged:\nHide suggestions"]
    completion --> completeDone["CompleteDone:\nHandle completion"]
    
    context --> textYank["TextYankPost:\nGather context from yanked text"]
    context --> bufEnter["BufEnter:\nGather context from buffer"]
    context --> bufLeave["BufLeave:\nGather context from buffer"]
    context --> bufWrite["BufWritePost:\nGather context after saving"]
    
    autoFim{"Auto FIM\nenabled?"}
    autoFim -->|"Yes"| cursorMovedIFim["CursorMovedI:\nTrigger auto-completion"]
    
    movement --> autoFim
```

**Diagram: Autocommands Registration**

These autocommands enable the plugin to:
1. Set up key mappings when entering insert mode
2. Hide suggestions when leaving insert mode
3. Handle cursor movement to update suggestions
4. Interact properly with Vim's built-in completion system
5. Gather context from various user actions
6. Optionally trigger auto-completion when moving in insert mode

Sources: [autoload/llama.vim:169-193]()

## Ring Buffer Timer Setup

If the ring buffer feature is enabled (`g:llama_config.ring_n_chunks > 0`), the plugin starts a timer to periodically update the ring buffer:

```mermaid
sequenceDiagram
    participant init as "llama#init()"
    participant update as "s:ring_update()"
    participant timer as "Timer System"
    participant chunks as "Ring Buffer Chunks"
    
    init->>update: Call if ring_n_chunks > 0
    update->>timer: Start timer (ring_update_ms)
    timer-->>update: Timer callback
    update->>update: Process queued chunks
    update->>chunks: Update ring buffer
    update->>timer: Schedule next update
```

**Diagram: Ring Buffer Timer Initialization**

The ring buffer timer:
1. Runs every `ring_update_ms` milliseconds (default: 1000ms)
2. Processes queued chunks and adds them to the ring buffer
3. Prepares context for fast completions

This system provides additional context to the language model beyond what's immediately visible around the cursor, improving completion quality.

Sources: [autoload/llama.vim:197-200](), [autoload/llama.vim:313-385]()

## Complete Initialization Flow

The following sequence diagram shows the complete initialization process from plugin loading to ready state:

```mermaid
sequenceDiagram
    participant Vim
    participant PluginFile as "plugin/llama.vim"
    participant Init as "llama#init()"
    participant Commands as "llama#setup_commands()"
    participant RingBuffer as "s:ring_update()"
    
    Vim->>PluginFile: Load plugin
    PluginFile->>Init: Call llama#init()
    
    Init->>Init: Check for curl
    Init->>Commands: Call llama#setup_commands()
    Commands-->>Init: Commands registered
    
    Init->>Init: Initialize state variables
    Init->>Init: Detect ghost text implementation
    Init->>Init: Setup highlight groups
    
    Init->>Init: Create autocommands group
    Init->>Init: Register autocommands
    Init->>Init: Hide any existing suggestions
    
    Init->>RingBuffer: Start ring buffer timer
    RingBuffer-->>Init: Timer started
    
    Init-->>PluginFile: Initialization complete
    PluginFile-->>Vim: Plugin ready
```

**Diagram: Complete Initialization Sequence**

Sources: [plugin/llama.vim:1-2](), [autoload/llama.vim:126-201]()

## Initialization Configuration

The initialization process uses configuration values from `g:llama_config`, which is initialized with default values if not already set by the user:

```
let s:default_config = {
    \ 'endpoint':           'http://127.0.0.1:8012/infill',
    \ 'api_key':            '',
    \ 'n_prefix':           256,
    \ 'n_suffix':           64,
    \ 'n_predict':          128,
    \ 't_max_prompt_ms':    500,
    \ 't_max_predict_ms':   1000,
    \ 'show_info':          2,
    \ 'auto_fim':           v:true,
    \ 'max_line_suffix':    8,
    \ 'max_cache_keys':     250,
    \ 'ring_n_chunks':      16,
    \ 'ring_chunk_size':    64,
    \ 'ring_scope':         1024,
    \ 'ring_update_ms':     1000,
    \ 'keymap_trigger':     "<C-F>",
    \ 'keymap_accept_full': "<Tab>",
    \ 'keymap_accept_line': "<S-Tab>",
    \ 'keymap_accept_word': "<C-B>",
    \ }
```

The configuration determines key aspects of initialization, such as:
- Whether to enable automatic completions (`auto_fim`)
- Number of ring buffer chunks to maintain (`ring_n_chunks`)
- How often to update the ring buffer (`ring_update_ms`)
- Key mappings for triggering and accepting completions

Sources: [autoload/llama.vim:44-67]()

## Summary

The initialization process of llama.vim is a well-structured sequence that:

1. Loads the plugin through Vim's plugin mechanism
2. Verifies prerequisites
3. Sets up commands, variables, and highlight groups
4. Registers autocommands for editor events
5. Initializes the ring buffer timer

This comprehensive initialization ensures that the plugin is fully integrated with the editor environment and ready to provide AI-assisted completions. After initialization is complete, the plugin is ready to respond to user actions and editor events to provide context-aware code suggestions.

---

# Page: Event Handling

# Event Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoload/llama.vim](autoload/llama.vim)

</details>



## Purpose and Scope

This document provides a technical overview of the event handling system in llama.vim. It explains how the plugin responds to various editor events to provide seamless code completions and maintain context awareness. This includes event registration, event types, and how these events drive the plugin's core functionality.

For information about how suggestions are rendered in the editor, see [UI Rendering](#5.3).

## Event Handling Overview

llama.vim uses Vim/Neovim's event system to deliver a responsive user experience. The plugin registers handlers for various editor events, which trigger actions like generating completions, collecting context, and updating the UI.

```mermaid
flowchart TD
    subgraph "Editor Events"
        cursor["Cursor Movement"]
        insert["Insert Mode Changes"]
        buffer["Buffer Changes"]
        yank["Yank Operations"]
        save["File Save"]
        completion["Completion Events"]
    end

    subgraph "Event Handlers"
        on_move["s:on_move()"]
        fim["llama#fim()"]
        fim_hide["llama#fim_hide()"]
        pick_chunk["s:pick_chunk()"]
    end

    subgraph "Core Functions"
        fim_try_hint["s:fim_try_hint()"]
        fim_render["s:fim_render()"]
        ring_update["s:ring_update()"]
    end

    cursor --> on_move
    on_move --> fim_hide
    on_move --> fim_try_hint
    
    insert --> fim_hide
    insert --> fim
    
    buffer --> pick_chunk
    yank --> pick_chunk
    save --> pick_chunk
    
    completion --> fim_hide
    completion --> on_move
    
    fim_try_hint --> fim_render
    pick_chunk --> ring_update
    
    ring_update --> "Context Management"
```

Sources: [autoload/llama.vim:169-193](), [autoload/llama.vim:706-716]()

## Event Registration

During initialization, llama.vim sets up event handlers using Vim's autocommand system. These autocommands are grouped in the `llama` augroup to ensure proper cleanup when the plugin is disabled.

```mermaid
sequenceDiagram
    participant User
    participant Vim as "Vim/Neovim"
    participant Plugin as "llama.vim"
    participant Handlers as "Event Handlers"
    
    User->>Vim: Start editor
    Vim->>Plugin: Source plugin files
    Plugin->>Plugin: llama#init()
    Plugin->>Vim: Create 'llama' augroup
    
    Plugin->>Handlers: Register InsertEnter handler
    Plugin->>Handlers: Register InsertLeavePre handler
    Plugin->>Handlers: Register CursorMoved handler
    Plugin->>Handlers: Register CursorMovedI handler
    Plugin->>Handlers: Register CompleteChanged handler
    Plugin->>Handlers: Register CompleteDone handler
    Plugin->>Handlers: Register TextYankPost handler
    Plugin->>Handlers: Register BufEnter handler
    Plugin->>Handlers: Register BufLeave handler
    Plugin->>Handlers: Register BufWritePost handler
    
    Plugin->>Plugin: Start ring buffer timer
    
    Note over User,Handlers: Event handlers are now ready to process editor events
```

Sources: [autoload/llama.vim:169-193](), [autoload/llama.vim:126-201]()

## Event Types and Handlers

llama.vim responds to multiple types of editor events, each serving a specific purpose in the plugin's functionality.

| Event Type | Handler | Purpose |
|------------|---------|---------|
| InsertEnter | Keymap setup | Sets up the completion trigger keymap |
| InsertLeavePre | `llama#fim_hide()` | Hides any active suggestions when leaving insert mode |
| CursorMoved | `s:on_move()` | Handles cursor movement in normal mode |
| CursorMovedI | `s:on_move()`, `llama#fim()` | Handles cursor movement in insert mode and triggers auto completions |
| CompleteChanged | `llama#fim_hide()` | Hides suggestions when another completion is active |
| CompleteDone | `s:on_move()` | Handles completion events |
| TextYankPost | `s:pick_chunk()` | Collects code chunks from yanked text |
| BufEnter | `s:pick_chunk()` | Collects code chunks when entering a buffer |
| BufLeave | `s:pick_chunk()` | Collects code chunks when leaving a buffer |
| BufWritePost | `s:pick_chunk()` | Collects code chunks after saving a file |

Sources: [autoload/llama.vim:169-193]()

## Cursor Movement Handling

Cursor movement is a primary trigger for code completions in llama.vim. The plugin tracks cursor movement and uses it to determine when to suggest completions.

```mermaid
flowchart TD
    cursor["Cursor Moves"] --> event["CursorMoved/CursorMovedI Event"]
    event --> on_move["s:on_move()"]
    
    on_move --> t_last_move["Update s:t_last_move"]
    on_move --> fim_hide["llama#fim_hide()"]
    on_move --> get_pos["Get cursor position"]
    on_move --> fim_try_hint["s:fim_try_hint()"]
    
    fim_try_hint -- "cache hit" --> render["s:fim_render()"]
    
    subgraph "Auto-completion flow"
        auto_fim{"Is auto_fim enabled?"}
        auto_mode{"Is in insert mode?"}
        auto_ctx{"Context check"}
        
        event -- "if in insert mode" --> auto_fim
        auto_fim -- "yes" --> auto_mode
        auto_mode -- "yes" --> auto_ctx
        auto_ctx -- "passes checks" --> llama_fim["llama#fim()"]
        llama_fim --> request["Send completion request"]
    end
```

Sources: [autoload/llama.vim:706-716](), [autoload/llama.vim:174-175](), [autoload/llama.vim:180-182]()

The `s:on_move()` function serves as the central handler for cursor movement events:

1. Updates the `s:t_last_move` timestamp to track when the cursor last moved
2. Hides any existing suggestions
3. Gets the current cursor position
4. Attempts to find a suitable suggestion from the cache using `s:fim_try_hint()`

Sources: [autoload/llama.vim:706-716]()

## Context Collection Events

llama.vim collects code context through various editor events to provide better completion suggestions. This context is managed through a ring buffer system.

```mermaid
flowchart TD
    subgraph "Context Collection Events"
        yank["TextYankPost"]
        buf_enter["BufEnter"]
        buf_leave["BufLeave"]
        save["BufWritePost"]
    end
    
    subgraph "Context Processing"
        pick_chunk["s:pick_chunk()"]
        ring_queued["s:ring_queued[]"]
        ring_update["s:ring_update()"]
        ring_chunks["s:ring_chunks[]"]
    end
    
    yank --> pick_chunk
    buf_enter --> pick_chunk
    buf_leave --> pick_chunk
    save --> pick_chunk
    
    pick_chunk --> check_similar{"Check similarity"}
    check_similar -- "unique chunk" --> ring_queued
    
    timer["Timer (ring_update_ms)"] --> ring_update
    ring_queued --> ring_update
    ring_update --> ring_chunks
    
    ring_chunks --> fim["llama#fim()"]
    fim --> "Completion Request"
```

Sources: [autoload/llama.vim:185-192](), [autoload/llama.vim:224-309](), [autoload/llama.vim:313-385]()

### Context Collection Flow

1. Events like TextYankPost, BufEnter, BufLeave, and BufWritePost trigger `s:pick_chunk()`
2. `s:pick_chunk()` selects text around the relevant position and checks if it's similar to existing chunks
3. Unique chunks are added to `s:ring_queued`
4. A timer periodically calls `s:ring_update()` to process queued chunks
5. Processed chunks are moved from `s:ring_queued` to `s:ring_chunks`
6. `s:ring_chunks` provides extra context for completion requests in `llama#fim()`

Sources: [autoload/llama.vim:224-309](), [autoload/llama.vim:313-385]()

## Completion Trigger Events

Completions can be triggered in several ways, each using different event paths.

```mermaid
flowchart TD
    subgraph "Completion Triggers"
        auto{"Auto-completion"}
        manual{"Manual trigger"}
        explicit{"Explicit call"}
    end
    
    auto -- "CursorMovedI event" --> check_auto_fim{"auto_fim enabled?"}
    check_auto_fim -- "yes" --> check_suffix{"suffix length check"}
    check_suffix -- "passes" --> llama_fim_auto["llama#fim()"]
    
    manual -- "User presses keymap_trigger" --> llama_fim_inline["llama#fim_inline()"]
    llama_fim_inline --> llama_fim_manual["llama#fim()"]
    
    explicit -- "API call" --> llama_fim_explicit["llama#fim()"]
    
    llama_fim_auto --> ctx_local["Get local context"]
    llama_fim_manual --> ctx_local
    llama_fim_explicit --> ctx_local
    
    ctx_local --> check_cache{"Check cache"}
    check_cache -- "cache miss" --> request["Send HTTP request"]
    check_cache -- "cache hit" --> render["s:fim_render()"]
    
    request --> response["Response handler"]
    response --> render
```

Sources: [autoload/llama.vim:180-182](), [autoload/llama.vim:171](), [autoload/llama.vim:465-475](), [autoload/llama.vim:479-670]()

### Automatic Completions

If `auto_fim` is enabled, the plugin automatically triggers completions when the cursor moves in insert mode.

The auto-completion system:
1. Is triggered by the CursorMovedI event
2. Checks if `auto_fim` is enabled
3. Calls `llama#fim()` with the current position
4. Only suggests completions if the text after the cursor is not too long (controlled by `max_line_suffix`)

Sources: [autoload/llama.vim:180-182](), [autoload/llama.vim:515-517]()

### Manual Completions

Users can manually trigger completions using a keymap (default: `<C-F>`).

The manual trigger system:
1. Is set up during InsertEnter event
2. Maps the `keymap_trigger` to call `llama#fim_inline()`
3. `llama#fim_inline()` then calls `llama#fim()` to generate a completion

Sources: [autoload/llama.vim:171](), [autoload/llama.vim:465-475]()

## Suggestion Management Events

Once a suggestion is displayed, llama.vim sets up events to manage its lifecycle.

```mermaid
flowchart TD
    suggestion["Suggestion displayed"] --> setup_keymaps["Set up accept keymaps"]
    
    subgraph "Accept Events"
        accept_full["keymap_accept_full (Tab)"]
        accept_line["keymap_accept_line (S-Tab)"]
        accept_word["keymap_accept_word (C-B)"]
    end
    
    subgraph "Termination Events"
        cursor_move["Cursor movement"]
        insert_leave["Leave insert mode"]
        completion["Other completion"]
    end
    
    setup_keymaps --> accept_full
    setup_keymaps --> accept_line
    setup_keymaps --> accept_word
    
    accept_full --> llama_accept["llama#fim_accept()"]
    accept_line --> llama_accept
    accept_word --> llama_accept
    
    llama_accept --> insert_text["Insert accepted text"]
    llama_accept --> hide["llama#fim_hide()"]
    
    cursor_move --> s_on_move["s:on_move()"]
    s_on_move --> hide
    
    insert_leave --> hide
    completion --> hide
```

Sources: [autoload/llama.vim:994-996](), [autoload/llama.vim:1012-1056](), [autoload/llama.vim:1058-1076]()

### Suggestion Acceptance

When a suggestion is displayed:
1. Keymaps for accepting the suggestion are set up
2. The user can press:
   - `keymap_accept_full` (default: `<Tab>`) to accept the entire suggestion
   - `keymap_accept_line` (default: `<S-Tab>`) to accept only the first line
   - `keymap_accept_word` (default: `<C-B>`) to accept only the first word
3. `llama#fim_accept()` handles inserting the accepted text and hiding the suggestion

Sources: [autoload/llama.vim:994-996](), [autoload/llama.vim:1012-1056]()

### Suggestion Termination

Suggestions are automatically hidden when:
1. The cursor moves (`CursorMoved`/`CursorMovedI` events)
2. The user leaves insert mode (`InsertLeavePre` event)
3. Another completion starts (`CompleteChanged` event)

The `llama#fim_hide()` function:
1. Clears the virtual text showing the suggestion
2. Removes the accept keymaps
3. Marks the suggestion as hidden

Sources: [autoload/llama.vim:173](), [autoload/llama.vim:174-175](), [autoload/llama.vim:177](), [autoload/llama.vim:1058-1076]()

## Timer-Based Events

llama.vim uses a timer system to process queued code chunks in the background, providing a rich context for completions without blocking the editor.

```mermaid
flowchart TD
    init["llama#init()"] --> start_timer["Start ring buffer timer"]
    start_timer --> timer["Timer (ring_update_ms)"]
    
    timer -- "Every ring_update_ms" --> ring_update["s:ring_update()"]
    ring_update --> check_mode{"In normal mode OR\ncursor idle > 3s?"}
    
    check_mode -- "yes" --> check_queue{"Queued chunks?"}
    check_queue -- "yes" --> process_chunk["Process first queued chunk"]
    
    process_chunk --> add_to_ring["Add to s:ring_chunks"]
    add_to_ring --> prepare_context["Prepare extra context"]
    prepare_context --> send_request["Send background request"]
    
    ring_update --> schedule_next["Schedule next update"]
    schedule_next --> timer
```

Sources: [autoload/llama.vim:197-200](), [autoload/llama.vim:313-385]()

The timer-based event system:
1. Is started during initialization
2. Runs every `ring_update_ms` milliseconds (default: 1000)
3. Processes chunks only in normal mode or when the cursor hasn't moved for a while
4. Moves chunks from `s:ring_queued` to `s:ring_chunks`
5. Sends a background request to the server to prepare the context
6. Schedules the next update

Sources: [autoload/llama.vim:313-385]()

## Event Handling During Plugin Lifecycle

Events are also central to the plugin's lifecycle management.

```mermaid
flowchart TD
    start["Editor starts"] --> plugin_load["plugin/llama.vim loads"]
    plugin_load --> init["llama#init()"]
    
    init --> register_events["Register event handlers"]
    register_events --> start_timer["Start ring buffer timer"]
    
    subgraph "Plugin Controls"
        enable["LlamaEnable command"]
        disable["LlamaDisable command"]
        toggle["LlamaToggle command"]
    end
    
    enable --> init
    disable --> cleanup["llama#disable()"]
    toggle --> check_enabled{"Is enabled?"}
    
    check_enabled -- "yes" --> cleanup
    check_enabled -- "no" --> init
    
    cleanup --> clear_autocmds["Clear autocommands"]
    cleanup --> remove_mappings["Remove mappings"]
    cleanup --> hide_suggestions["Hide suggestions"]
```

Sources: [autoload/llama.vim:105-124](), [autoload/llama.vim:126-201]()

### Plugin Lifecycle Events

1. **Initialization**: `llama#init()` sets up event handlers and starts the ring buffer timer
2. **Disabling**: `llama#disable()` clears autocommands, hides suggestions, and removes mappings
3. **Toggling**: `llama#toggle()` switches between enabled and disabled states

Sources: [autoload/llama.vim:105-124](), [autoload/llama.vim:126-201]()

## Summary

llama.vim's event handling system is central to its functionality, creating a responsive and context-aware completion experience. The plugin:

1. Registers handlers for various editor events
2. Uses cursor movement events to trigger completions
3. Collects context from buffer, yank, and save events
4. Processes context asynchronously using timers
5. Manages suggestion lifecycle through events
6. Provides mechanisms for accepting or dismissing suggestions

This event-driven architecture allows the plugin to provide intelligent code completions while maintaining a smooth editing experience.

---

# Page: UI Rendering

# UI Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autoload/llama.vim](autoload/llama.vim)
- [doc/llama.txt](doc/llama.txt)

</details>



This page documents how llama.vim renders visual feedback to the user, including FIM completion suggestions, instruction mode status displays, and performance information. The plugin supports both Neovim's extmark API and Vim 9.1+'s text property system through a unified abstraction layer.

For information about how user events trigger rendering updates, see [Event Handling](#5.2). For details on the data structures being rendered, see [FIM Completion System](#3.1) and [Instruction-Based Editing](#3.2).

---

## Overview

llama.vim provides visual feedback through two primary mechanisms:

1. **Ghost text suggestions** - Inline preview of FIM completions displayed as virtual text
2. **Status overlays** - Multi-line virtual text showing instruction processing state and results

The rendering system must support two different editor APIs with distinct capabilities:
- **Neovim**: Uses the `nvim_buf_set_extmark()` API with extmarks and namespaces
- **Vim 9.1+**: Uses the `prop_add()` API with text properties and property types

Sources: [autoload/llama.vim:289-305]()

---

## Rendering API Detection

The plugin detects available rendering capabilities during initialization and sets flags that control which code paths are used throughout the rendering logic.

```mermaid
graph TB
    Init["llama#init()"]
    CheckNvim{"exists('*nvim_buf_get_mark')"}
    CheckVim{"has('textprop')"}
    SetNvim["s:ghost_text_nvim = v:true"]
    SetVim["s:ghost_text_vim = v:true<br/>Check version >= 901"]
    PropSetup["Setup text property types:<br/>llama_hl_fim_hint<br/>llama_hl_fim_info"]
    Ready["Rendering system ready"]
    
    Init --> CheckNvim
    CheckNvim -->|Yes| SetNvim
    CheckNvim -->|No| CheckVim
    CheckVim -->|Yes| SetVim
    SetVim --> PropSetup
    SetNvim --> Ready
    PropSetup --> Ready
```

**Detection Logic:**
- `s:ghost_text_nvim` is set to `v:true` if `nvim_buf_get_mark()` exists
- `s:ghost_text_vim` is set to `v:true` if `has('textprop')` returns true
- For Vim, version must be 901 or greater (displays warning otherwise)
- Text property types are registered during initialization for Vim

Sources: [autoload/llama.vim:289-305]()

---

## Highlight Groups

The plugin defines six highlight groups that control the appearance of rendered text. These groups can be customized by users in their configuration.

| Highlight Group | Purpose | Default Color (GUI) | Default Color (Term) |
|----------------|---------|---------------------|---------------------|
| `llama_hl_fim_hint` | FIM completion suggestion text | `#ff772f` | `202` (orange) |
| `llama_hl_fim_info` | FIM performance information | `#77ff2f` | `119` (green) |
| `llama_hl_inst_src` | Selected text in instruction mode | `#554433` (background) | `236` |
| `llama_hl_inst_virt_proc` | Instruction processing status | `#77ff2f` | `119` (green) |
| `llama_hl_inst_virt_gen` | Instruction generating status | `#77ff2f` | `119` (green) |
| `llama_hl_inst_virt_ready` | Instruction ready status | `#ff772f` | `202` (orange) |

**Highlight Group Definition:**
```vim
highlight default llama_hl_fim_hint guifg=#ff772f ctermfg=202
highlight default llama_hl_fim_info guifg=#77ff2f ctermfg=119
highlight default llama_hl_inst_src guibg=#554433 ctermbg=236
highlight default llama_hl_inst_virt_proc  guifg=#77ff2f ctermfg=119
highlight default llama_hl_inst_virt_gen   guifg=#77ff2f ctermfg=119
highlight default llama_hl_inst_virt_ready guifg=#ff772f ctermfg=202
```

Users can override these after the plugin loads to customize colors for their theme.

Sources: [autoload/llama.vim:1-14]()

---

## FIM Completion Rendering

The FIM rendering system displays completion suggestions as ghost text overlaid on the buffer. The rendering logic handles multi-line suggestions, performance info display, and proper positioning.

### Rendering Flow

```mermaid
flowchart TD
    Start["s:fim_render(pos_x, pos_y, data)"]
    CheckPum{"pumvisible()"}
    ParseData["Parse JSON response<br/>Extract content array"]
    TrimContent["Remove trailing newlines<br/>Extract timing info"]
    CheckEmpty{"len(content) == 0"}
    SetEmpty["content = ['']<br/>can_accept = v:false"]
    CheckWhitespace["Check if line is all whitespace"]
    TrimWhitespace["Trim leading whitespace<br/>from first line"]
    RepeatCheck["Check for repeated text:<br/>- Suffix repetition<br/>- Next line repetition"]
    BuildInfo["Build info string if show_info > 0:<br/>Format: c: X, r: X/X, e: X, q: X/16..."]
    CheckNvim{"s:ghost_text_nvim?"}
    RenderNvim["nvim_buf_set_extmark():<br/>- First line with virt_text<br/>- Multi-line with virt_lines"]
    RenderVim["prop_add():<br/>- Inline text for first line<br/>- Below alignment for other lines"]
    SetupKeymaps["Setup accept keymaps<br/>(Tab, S-Tab, word)"]
    UpdateState["s:fim_hint_shown = v:true<br/>Store in s:fim_data"]
    Return["Return"]
    
    Start --> CheckPum
    CheckPum -->|Yes| Return
    CheckPum -->|No| ParseData
    ParseData --> TrimContent
    TrimContent --> CheckEmpty
    CheckEmpty -->|Yes| SetEmpty
    CheckEmpty -->|No| CheckWhitespace
    SetEmpty --> BuildInfo
    CheckWhitespace --> TrimWhitespace
    TrimWhitespace --> RepeatCheck
    RepeatCheck --> BuildInfo
    BuildInfo --> CheckNvim
    CheckNvim -->|Yes| RenderNvim
    CheckNvim -->|No| RenderVim
    RenderNvim --> SetupKeymaps
    RenderVim --> SetupKeymaps
    SetupKeymaps --> UpdateState
    UpdateState --> Return
```

Sources: [autoload/llama.vim:1006-1233]()

### Neovim Rendering (Extmarks)

Neovim uses the extmark API with a dedicated namespace `vt_fim`:

```vim
let l:id_vt_fim = nvim_create_namespace('vt_fim')

" First line: overlay ghost text at cursor position
call nvim_buf_set_extmark(l:bufnr, l:id_vt_fim, l:pos_y - 1, l:pos_x, {
    \ 'virt_text': [[l:content[0], 'llama_hl_fim_hint'], [l:info, 'llama_hl_fim_info']],
    \ 'virt_text_pos': l:content == [""] ? 'eol' : 'overlay'
    \ })

" Additional lines: display as virtual lines below
call nvim_buf_set_extmark(l:bufnr, l:id_vt_fim, l:pos_y - 1, 0, {
    \ 'virt_lines': map(l:content[1:], {idx, val -> [[val, 'llama_hl_fim_hint']]})
    \ })
```

**Key Features:**
- `virt_text_pos: 'overlay'` - Text appears at cursor position, overlaying existing content
- `virt_text_pos: 'eol'` - For empty suggestions, appears at end of line
- `virt_lines` - Additional lines appear below the current line
- Namespace isolation - All extmarks in `vt_fim` namespace can be cleared at once

Sources: [autoload/llama.vim:1178-1186]()

### Vim Rendering (Text Properties)

Vim 9.1+ uses text properties with pre-registered property types:

```vim
" First line: inline text property
let l:full_suffix = l:content[0]
if !empty(l:full_suffix)
    let l:new_suffix = l:full_suffix[0:-len(l:line_cur[l:pos_x:])-1]
    call prop_add(l:pos_y, l:pos_x + 1, {
        \ 'type': s:hlgroup_hint,
        \ 'text': l:new_suffix
        \ })
endif

" Additional lines: below-aligned properties
for line in l:content[1:]
    call prop_add(l:pos_y, 0, {
        \ 'type': s:hlgroup_hint,
        \ 'text': line,
        \ 'text_padding_left': s:get_indent(line),
        \ 'text_align': 'below'
        \ })
endfor

" Info text
call prop_add(l:pos_y, 0, {
    \ 'type': s:hlgroup_info,
    \ 'text': l:info,
    \ 'text_wrap': 'truncate'
    \ })
```

**Key Features:**
- Text properties must be attached to a line number and column
- `text_align: 'below'` - Property appears on line below attachment point
- `text_padding_left` - Preserves indentation for multi-line suggestions
- `text_wrap: 'truncate'` - Prevents info text from wrapping

Sources: [autoload/llama.vim:1187-1210]()

---

## Performance Info Display

When `g:llama_config.show_info` is greater than 0, the plugin displays detailed performance metrics either inline or in the statusline.

### Info String Format

```
c: 15186, r: 30/64, e: 1, q: 0/16, C: 125/250 | p: 260 (1245.23 ms, 208.51 t/s) | g: 24 (89.45 ms, 268.32 t/s)
```

**Field Breakdown:**

| Field | Meaning | Source |
|-------|---------|--------|
| `c` | Tokens currently cached on server | `response.tokens_cached` |
| `r` | Ring chunks in use / max chunks | `len(s:ring_chunks) / g:llama_config.ring_n_chunks` |
| `e` | Chunks evicted this session | `s:ring_n_evict` |
| `q` | Chunks queued / max queue size | `len(s:ring_queued) / 16` |
| `C` | Cache entries / max cache | `len(g:cache_data) / g:llama_config.max_cache_keys` |
| `p` | Prompt tokens processed (time, speed) | `response.timings/prompt_*` |
| `g` | Tokens generated (time, speed) | `response.timings/predicted_*` |

### Context Full Warning

When the server context is full (`response.truncated == v:true`), a warning message replaces the normal info:

```
WARNING: the context is full: 32768, increase the server context size or reduce g:llama_config.ring_n_chunks
```

Sources: [autoload/llama.vim:1149-1175]()

---

## Instruction Mode Rendering

Instruction mode uses virtual text overlays to display the processing state, instruction details, and generated results. The display updates as the state transitions from `proc` → `gen` → `ready`.

### State-Specific Rendering

```mermaid
stateDiagram-v2
    [*] --> proc
    proc --> gen: First token received
    gen --> gen: Streaming tokens
    gen --> ready: Stream complete
    ready --> proc: Rerun (remove last message)
    ready --> proc: Continue (add new instruction)
    ready --> [*]: Accept or Cancel
    
    note right of proc
        Display:
        - Endpoint
        - Model
        - Instruction
        - "Processing ..."
    end note
    
    note right of gen
        Display:
        - Endpoint
        - Model
        - Instruction
        - "Generating: N tokens | preview"
    end note
    
    note right of ready
        Display:
        - Full result
        - Multi-line formatted
    end note
```

Sources: [autoload/llama.vim:1526-1592]()

### Processing State (`proc`)

```vim
let l:virt_lines = [
    \ [[l:sep, l:hl]],
    \ [[printf('Endpoint:    %s', g:llama_config.endpoint_inst), l:hl]],
    \ [[printf('Model:       %s', g:llama_config.model_inst),    l:hl]],
    \ [[printf('Instruction: %s', l:inst_trunc),                 l:hl]],
    \ [[printf('Processing ...'),                                l:hl]]
    \ ]
```

Displays configuration and indicates waiting for server response. Highlight group: `llama_hl_inst_virt_proc`

### Generating State (`gen`)

```vim
let l:preview = substitute(l:req.result, '.*\n\s*', '', '')
if len(l:req.result) == 0
    let l:preview = '[thinking]'
endif

let l:virt_lines = [
    \ [[l:sep, l:hl]],
    \ [[printf('Endpoint:    %s', g:llama_config.endpoint_inst),        l:hl]],
    \ [[printf('Model:       %s', g:llama_config.model_inst),           l:hl]],
    \ [[printf('Instruction: %s', l:inst_trunc),                        l:hl]],
    \ [[printf('Generating:  %4d tokens | %s', l:req.n_gen, l:preview), l:hl]],
    \ ]
```

Shows live token count and preview of the last generated content. Highlight group: `llama_hl_inst_virt_gen`

### Ready State (`ready`)

```vim
let l:result_lines = split(l:req.result, "\n")

let l:virt_lines = [[[l:sep, l:hl]]] + map(l:result_lines, {idx, val -> [[val, l:hl]]})
```

Displays the complete generated result as multi-line virtual text. Highlight group: `llama_hl_inst_virt_ready`

Sources: [autoload/llama.vim:1549-1587]()

### Source Text Highlighting

While an instruction is being processed, the selected source text is highlighted using a background color:

**Neovim:**
```vim
let l:ns = nvim_create_namespace('vt_inst')
let l:req.extmark = nvim_buf_set_extmark(l:bufnr, l:ns, l:l0 - 1, 0, {
    \ 'end_row': l:l1 - 1,
    \ 'end_col': len(getline(l:l1)),
    \ 'hl_group': 'llama_hl_inst_src'
    \ })
```

This creates a range extmark that highlights the entire selection with the `llama_hl_inst_src` background color. The extmark tracks the text even as edits are made, and its position can be queried with `nvim_buf_get_extmark_by_id()`.

Sources: [autoload/llama.vim:1434-1443](), [autoload/llama.vim:1507-1524]()

---

## Virtual Text Lifecycle

### Showing Virtual Text

```mermaid
sequenceDiagram
    participant User
    participant Event as "Event Handler"
    participant Render as "Render Function"
    participant API as "Nvim/Vim API"
    participant State as "Global State"
    
    User->>Event: Type/Move cursor
    Event->>Render: s:fim_render() or s:inst_update()
    Render->>Render: Parse content
    Render->>Render: Check if pumvisible()
    Render->>API: nvim_buf_set_extmark()<br/>or prop_add()
    API-->>Render: Extmark/Property ID
    Render->>Render: Setup accept keymaps
    Render->>State: Set s:fim_hint_shown = v:true<br/>Store data in s:fim_data or s:inst_reqs
    State-->>User: Virtual text visible
```

### Hiding Virtual Text

```mermaid
sequenceDiagram
    participant User
    participant Event as "Event Handler"
    participant Hide as "llama#fim_hide()"
    participant API as "Nvim/Vim API"
    participant State as "Global State"
    
    User->>Event: Move cursor/Leave insert mode
    Event->>Hide: llama#fim_hide()
    Hide->>State: Set s:fim_hint_shown = v:false
    Hide->>API: nvim_buf_clear_namespace()<br/>or prop_remove()
    API-->>Hide: Cleared
    Hide->>Hide: Remove accept keymaps
    Hide-->>User: Virtual text hidden
```

Sources: [autoload/llama.vim:1284-1308]()

### Cleanup Implementation

**Neovim - Namespace Clearing:**
```vim
function! llama#fim_hide()
    let s:fim_hint_shown = v:false
    
    let l:bufnr = bufnr('%')
    
    if s:ghost_text_nvim
        let l:id_vt_fim = nvim_create_namespace('vt_fim')
        call nvim_buf_clear_namespace(l:bufnr, l:id_vt_fim, 0, -1)
    " ...
endfunction
```

All extmarks in the `vt_fim` namespace are removed with a single call. Line range `[0, -1]` means entire buffer.

**Vim - Property Type Removal:**
```vim
    elseif s:ghost_text_vim
        call prop_remove({'type': s:hlgroup_hint, 'all': v:true})
        call prop_remove({'type': s:hlgroup_info, 'all': v:true})
    endif
```

Text properties must be removed by type. The `'all': v:true` flag removes all properties of that type from the current buffer.

Sources: [autoload/llama.vim:1284-1296]()

---

## API Comparison

| Feature | Neovim (Extmarks) | Vim (Text Properties) |
|---------|-------------------|----------------------|
| **Namespace isolation** | Yes - `nvim_create_namespace()` | No - properties grouped by type |
| **Bulk clearing** | `nvim_buf_clear_namespace()` | `prop_remove({'all': v:true})` |
| **Position tracking** | Automatic - `nvim_buf_get_extmark_by_id()` | Manual - properties don't move |
| **Multi-line support** | Native - `virt_lines` parameter | Workaround - multiple `text_align: 'below'` |
| **Overlay positioning** | `virt_text_pos: 'overlay'` | Text appears after position |
| **Indentation control** | Automatic in `virt_lines` | Manual - `text_padding_left` |
| **Highlight application** | Per-segment in tuple arrays | Per-property via `type` |
| **Performance** | Fast - single API call per namespace | Slower - one call per property |

Sources: [autoload/llama.vim:1178-1210]()

---

## Content Filtering and Trimming

Before rendering, the FIM system applies several filters to avoid displaying redundant or unhelpful suggestions:

### Whitespace Handling

```vim
" Special handling for lines full of whitespaces - start from the beginning
if match(l:line_cur, '^\s*$') >= 0
    let l:indent = 0
    let l:line_cur_prefix = ""
    let l:line_cur_suffix = ""
endif

" Later: trim matching whitespace from suggestion
if match(l:line_cur, '^\s*$') >= 0
    let l:lead = min([strlen(matchstr(l:content[0], '^\s*')), strlen(l:line_cur)])
    let l:line_cur   = strpart(l:content[0], 0, l:lead)
    let l:content[0] = strpart(l:content[0], l:lead)
endif
```

Sources: [autoload/llama.vim:607-615](), [autoload/llama.vim:1070-1075]()

### Repetition Detection

```vim
" Truncate if suggestion repeats the suffix
if len(l:content) == 1 && l:content[0] == l:line_cur_suffix
    let l:content = [""]
endif

" Truncate if suggestion repeats the next line
if (l:line_cur_prefix . l:content[0]) == getline(l:cmp_y)
    if len(l:content) == 1
        let l:content = [""]
    endif
    " ... additional checks for multi-line repetition
endif
```

This prevents the model from regenerating text that already exists in the buffer, which can happen when the ring buffer context includes the current location.

Sources: [autoload/llama.vim:1098-1124]()

### Empty Suggestion Handling

```vim
" If only whitespaces - do not accept
if join(l:content, "\n") =~? '^\s*$'
    let l:can_accept = v:false
endif
```

Suggestions containing only whitespace are marked as non-acceptable, preventing the user from inserting meaningless content.

Sources: [autoload/llama.vim:1138-1140]()

---

## Keymap Management

The rendering system dynamically creates and removes buffer-local keymaps for accepting suggestions. This allows the same keys to have different behaviors depending on whether a suggestion is displayed.

### Keymap Setup

```vim
" Setup accept shortcuts
if g:llama_config.keymap_fim_accept_full != ''
    exe 'inoremap <buffer> ' . g:llama_config.keymap_fim_accept_full . ' <C-O>:call llama#fim_accept(''full'')<CR>'
endif
if g:llama_config.keymap_fim_accept_line != ''
    exe 'inoremap <buffer> ' . g:llama_config.keymap_fim_accept_line . ' <C-O>:call llama#fim_accept(''line'')<CR>'
endif
if g:llama_config.keymap_fim_accept_word != ''
    exe 'inoremap <buffer> ' . g:llama_config.keymap_fim_accept_word . ' <C-O>:call llama#fim_accept(''word'')<CR>'
endif
```

These mappings are created **after** the virtual text is displayed, ensuring they're only active when a suggestion is visible.

### Keymap Removal

```vim
" Remove the mappings
if g:llama_config.keymap_fim_accept_full != ''
    exe 'silent! iunmap <buffer> ' . g:llama_config.keymap_fim_accept_full
endif
if g:llama_config.keymap_fim_accept_line != ''
    exe 'silent! iunmap <buffer> ' . g:llama_config.keymap_fim_accept_line
endif
if g:llama_config.keymap_fim_accept_word != ''
    exe 'silent! iunmap <buffer> ' . g:llama_config.keymap_fim_accept_word
endif
```

Mappings are removed when hiding the virtual text, restoring the keys' normal behavior (e.g., Tab for indentation).

Sources: [autoload/llama.vim:1213-1222](), [autoload/llama.vim:1298-1307]()

---

## Summary

The UI rendering system in llama.vim demonstrates careful abstraction over two different editor APIs while maintaining feature parity. Key architectural decisions include:

1. **Feature detection** - Runtime checks determine which API to use
2. **Namespace/type isolation** - Virtual text is grouped for efficient cleanup
3. **State management** - Global variables track rendering state and enable conditional display
4. **Content filtering** - Multiple checks prevent redundant or unhelpful suggestions
5. **Dynamic keymaps** - Context-sensitive key bindings that appear/disappear with suggestions
6. **Performance optimization** - Bulk operations (namespace clearing) preferred over iterative approaches

The rendering code is concentrated in a few key functions: `s:fim_render()`, `llama#fim_hide()`, and `s:inst_update()`, making it straightforward to maintain and extend.

Sources: [autoload/llama.vim:1-1808]()

---

# Page: Debug System

# Debug System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoload/llama.vim](autoload/llama.vim)
- [autoload/llama_debug.vim](autoload/llama_debug.vim)

</details>



This document describes the debug system implementation in llama.vim, which provides observability into plugin operations through a dedicated logging and display infrastructure. For information about the overall plugin architecture, see [Plugin Architecture](#5). For details on event handling that triggers debug logging, see [Event Handling](#5.2).

---

## Purpose and Scope

The debug system (`autoload/llama_debug.vim`) provides real-time diagnostic logging for llama.vim operations. It implements a scratch buffer-based logging interface with deferred flushing, fold markers for collapsible entries, and commands for visibility control. The system is used throughout the plugin to log FIM requests, instruction operations, and general state changes.

---

## Architecture Overview

The debug system consists of a single stateful module that manages an in-memory log buffer and a Vim scratch buffer for display.

```mermaid
graph TB
    subgraph "Plugin Core (autoload/llama.vim)"
        FIM["llama#fim()"]
        Inst["llama#inst()"]
        Enable["llama#enable()"]
        Disable["llama#disable()"]
        
        DebugWrappers["Debug Wrapper Functions"]
        LogWrapper["llama#debug_log()"]
        ToggleWrapper["llama#debug_toggle()"]
        ClearWrapper["llama#debug_clear()"]
        SetupWrapper["llama#debug_setup()"]
    end
    
    subgraph "Debug System (autoload/llama_debug.vim)"
        State["s:debug dictionary"]
        
        LogFunc["llama_debug#log(msg, details)"]
        ToggleFunc["llama_debug#toggle()"]
        ClearFunc["llama_debug#clear()"]
        SetupFunc["llama_debug#setup()"]
        
        EnsureBuf["s:ensure_buf()"]
        FlushSched["s:flush_sched()"]
        Flush["s:flush()"]
        
        State --> LogFunc
        State --> ToggleFunc
        State --> ClearFunc
        State --> Flush
    end
    
    subgraph "Vim/Neovim"
        ScratchBuf["Scratch Buffer [llama.vim-debug]"]
        Timer["Timer System"]
        Commands["Commands: LlamaDebugClear, LlamaDebugToggle"]
    end
    
    FIM -->|"log events"| LogWrapper
    Inst -->|"log events"| LogWrapper
    Enable -->|"log 'plugin enabled'"| LogWrapper
    Disable -->|"log 'plugin disabled'"| LogWrapper
    
    LogWrapper --> LogFunc
    ToggleWrapper --> ToggleFunc
    ClearWrapper --> ClearFunc
    SetupWrapper --> SetupFunc
    
    LogFunc --> FlushSched
    FlushSched -->|"50ms delay"| Timer
    Timer --> Flush
    
    ToggleFunc --> EnsureBuf
    EnsureBuf --> ScratchBuf
    Flush -->|"write log"| ScratchBuf
    
    SetupFunc --> Commands
```

**Sources:** [autoload/llama_debug.vim:1-140](), [autoload/llama.vim:1795-1809]()

---

## Core Data Structures

### Debug State Dictionary

The debug system maintains all state in a single script-local dictionary:

```mermaid
graph LR
    subgraph "s:debug Dictionary"
        bufnr["bufnr: -1<br/>(buffer number)"]
        log["log: []<br/>(array of block arrays)"]
        max_lines["max_lines: 1024<br/>(retention limit)"]
        flush["flush: -1<br/>(timer ID)"]
        dirty["dirty: 1<br/>(needs flush flag)"]
    end
    
    bufnr -.->|"references"| DebugBuffer["[llama.vim-debug] buffer"]
    log -.->|"stores"| LogBlocks["[block1, block2, ...]"]
    flush -.->|"timer ID from"| TimerStart["timer_start()"]
```

| Field | Type | Purpose |
|-------|------|---------|
| `bufnr` | Number | Buffer number of the debug pane, or -1 if not created |
| `log` | List | Array of log blocks, newest first |
| `max_lines` | Number | Maximum number of log blocks to retain (1024) |
| `flush` | Number | Timer ID for pending flush, or -1 if none scheduled |
| `dirty` | Number | Flag indicating log has changed since last flush (0 or 1) |

**Sources:** [autoload/llama_debug.vim:3-9]()

### Log Block Structure

Each log entry is stored as a "block" - a list of strings. Blocks with details include fold markers:

```
Without details:
  ["HH:MM:SS | message"]

With details:
  ["HH:MM:SS | message | first_detail_line {{{",
   "detail_line_2",
   "detail_line_3",
   "}}}"]
```

**Sources:** [autoload/llama_debug.vim:73-93]()

---

## Buffer Lifecycle Management

The debug buffer is created on-demand and configured as a scratch buffer with special properties.

```mermaid
stateDiagram-v2
    [*] --> Nonexistent: s:debug.bufnr = -1
    
    Nonexistent --> Creating: llama_debug#toggle() or s:ensure_buf()
    Creating --> Exists: buffer created
    
    Exists --> Visible: execute 'botright sbuffer'
    Visible --> Hidden: window closed
    Hidden --> Visible: toggle again
    
    Exists --> Nonexistent: buffer deleted
    
    note right of Creating
        botright new
        setlocal buftype=nofile
        setlocal bufhidden=hide
        setlocal noswapfile
        setlocal nomodifiable
        file [llama.vim-debug]
    end note
```

### Buffer Creation (`s:ensure_buf`)

The buffer is created with specific settings optimized for log display:

| Setting | Value | Reason |
|---------|-------|--------|
| `buftype` | `nofile` | No backing file |
| `bufhidden` | `hide` | Persist when hidden |
| `noswapfile` | - | No swap needed |
| `nomodifiable` | - | Read-only by default |
| `foldmethod` | `marker` | Enable fold markers |
| `foldmarker` | `{{{,}}}` | Define fold delimiters |
| `foldlevel` | `0` | Start with folds closed |
| `foldcolumn` | `2` | Show fold indicators |

**Sources:** [autoload/llama_debug.vim:12-34]()

---

## Logging System

### Logging Function (`llama_debug#log`)

The primary interface for logging accepts a message string and optional details:

```
llama_debug#log(msg, ...)
  ├─ Normalize details to list of strings
  ├─ Create timestamp
  ├─ Build block with fold markers (if details provided)
  ├─ Insert block at position 0 (newest first)
  ├─ Trim log if exceeds max_lines
  ├─ Mark dirty = 1
  └─ Schedule flush
```

**Function signature:**
- `msg` (string): Primary log message
- `a:1` (optional): Details - can be string, list, or any value

**Sources:** [autoload/llama_debug.vim:73-104]()

### Log Entry Format

Entries follow a consistent timestamp format:

```
HH:MM:SS | message
HH:MM:SS | message | first_line {{{
  detail_line_1
  detail_line_2
  ...
}}}
```

**Sources:** [autoload/llama_debug.vim:80-93]()

### Integration Points in Core Plugin

The main plugin calls debug logging at key lifecycle points:

| Location | Event | Message |
|----------|-------|---------|
| [autoload/llama.vim:260]() | Initialization | `"llama.vim initializing ..."` |
| [autoload/llama.vim:227]() | Disable | `"plugin disabled"` |
| [autoload/llama.vim:379]() | Enable | `"plugin enabled"` |
| [autoload/llama.vim:911]() | FIM response | `"fim_on_response"` with content |
| [autoload/llama.vim:1409]() | Instruction start | `"inst_send \| <instruction>"` |
| [autoload/llama.vim:1454]() | Instruction request | `"inst_send"` with messages |
| [autoload/llama.vim:1637]() | Parse error | `"inst_on_response parse error"` with line |
| [autoload/llama.vim:1746]() | Rerun | `"inst_rerun"` |
| [autoload/llama.vim:1773]() | Continue | `"inst_continue \| <instruction>"` |

**Sources:** [autoload/llama.vim:227](), [autoload/llama.vim:260](), [autoload/llama.vim:379](), [autoload/llama.vim:911](), [autoload/llama.vim:1409](), [autoload/llama.vim:1454](), [autoload/llama.vim:1637](), [autoload/llama.vim:1746](), [autoload/llama.vim:1773]()

---

## Deferred Flush Mechanism

The debug system uses deferred flushing to avoid excessive buffer updates during high-frequency logging.

```mermaid
sequenceDiagram
    participant Plugin as Plugin Code
    participant Log as llama_debug#log()
    participant Sched as s:flush_sched()
    participant Timer as Vim Timer
    participant Flush as s:flush()
    participant Buffer as Debug Buffer
    
    Plugin->>Log: log("message")
    Log->>Log: Insert at log[0]
    Log->>Log: Set dirty = 1
    Log->>Sched: Schedule flush
    
    alt Timer not pending
        Sched->>Timer: timer_start(50ms)
        Note over Sched,Timer: s:debug.flush = timer_id
    else Timer already pending
        Sched-->>Log: No-op
    end
    
    Note over Timer: Wait 50ms
    
    Timer->>Flush: Callback
    Flush->>Flush: Set flush = -1
    Flush->>Flush: Check dirty flag
    
    alt dirty == 1
        Flush->>Flush: Set dirty = 0
        Flush->>Buffer: deletebufline(1, '$')
        Flush->>Buffer: setbufline(1, flat_log)
    else dirty == 0
        Flush-->>Timer: Skip
    end
```

### Flush Scheduling (`s:flush_sched`)

Ensures only one timer is active at a time:

```vimscript
if s:debug.flush != -1
    return  " Timer already scheduled
endif
let s:debug.flush = timer_start(50, {-> s:flush()}, {'repeat': 0})
```

**Sources:** [autoload/llama_debug.vim:37-43]()

### Flush Implementation (`s:flush`)

Flattens the nested log structure and writes to buffer:

1. Clear timer ID: `s:debug.flush = -1`
2. Check dirty flag, exit early if `dirty == 0`
3. Set `dirty = 0`
4. Make buffer modifiable
5. Delete all existing lines
6. Flatten `s:debug.log` (array of blocks → single array)
7. Write flattened log with `setbufline()`
8. Restore non-modifiable state

**Sources:** [autoload/llama_debug.vim:46-70]()

---

## Fold Marker System

The debug pane uses Vim's marker-based folding to create collapsible log entries for detailed messages.

### Fold Configuration

```vimscript
setlocal foldmethod=marker
setlocal foldmarker={{{,}}}
setlocal foldlevel=0      " Start with all folds closed
setlocal foldenable
setlocal foldcolumn=2     " Show fold indicator column
```

**Sources:** [autoload/llama_debug.vim:25-29]()

### Fold Structure Example

```
12:34:56 | fim_on_response {{{
{
  "content": "def example():\n    pass",
  "timings": {...}
}
}}}
```

When displayed:
- Closed fold: `+-- 3 lines: 12:34:56 | fim_on_response ---`
- Open fold: Shows all detail lines

**Sources:** [autoload/llama_debug.vim:84-90]()

---

## User Interface

### Commands

The debug system registers two user commands:

| Command | Function | Description |
|---------|----------|-------------|
| `:LlamaDebugToggle` | `llama_debug#toggle()` | Show/hide debug pane |
| `:LlamaDebugClear` | `llama_debug#clear()` | Clear all log entries |

**Sources:** [autoload/llama_debug.vim:134-139]()

### Toggle Function (`llama_debug#toggle`)

Opens or closes the debug pane window:

```mermaid
graph TD
    Start["llama_debug#toggle()"]
    
    CheckVisible{"Buffer visible?<br/>(bufwinnr != -1)"}
    CheckExists{"Buffer exists?<br/>(bufexists)"}
    
    CloseWindow["Close window:<br/>execute bufwinnr . 'close'"]
    OpenExisting["Open existing:<br/>execute 'botright sbuffer'"]
    CreateNew["Create new buffer:<br/>s:ensure_buf()"]
    ScheduleFlush["s:flush_sched()"]
    
    End["End"]
    
    Start --> CheckVisible
    CheckVisible -->|Yes| CloseWindow
    CloseWindow --> End
    
    CheckVisible -->|No| CheckExists
    CheckExists -->|Yes| OpenExisting
    CheckExists -->|No| CreateNew
    
    OpenExisting --> ScheduleFlush
    CreateNew --> ScheduleFlush
    ScheduleFlush --> End
```

**Sources:** [autoload/llama_debug.vim:106-123]()

### Clear Function (`llama_debug#clear`)

Resets the log state:

```vimscript
let s:debug.log = []
if s:debug.bufnr > 0 && bufexists(s:debug.bufnr)
    call setbufvar    (s:debug.bufnr, '&modifiable', 1)
    call deletebufline(s:debug.bufnr, 1, '$')
    call setbufvar    (s:debug.bufnr, '&modifiable', 0)
endif
```

**Sources:** [autoload/llama_debug.vim:125-132]()

### Keymapping

Default keymap is configured via `g:llama_config.keymap_debug_toggle`:

```vimscript
" Default: <leader>lld
if g:llama_config.keymap_debug_toggle != ''
    exe "nnoremap <silent> " .. g:llama_config.keymap_debug_toggle .. " :call llama#debug_toggle()<CR>"
endif
```

**Sources:** [autoload/llama.vim:348-350](), [autoload/llama.vim:94]()

---

## Wrapper Functions in Core Plugin

The main plugin provides convenience wrappers that delegate to the debug module:

```mermaid
graph LR
    subgraph "autoload/llama.vim"
        W1["llama#debug_log(msg, ...)"]
        W2["llama#debug_toggle()"]
        W3["llama#debug_clear()"]
        W4["llama#debug_setup()"]
    end
    
    subgraph "autoload/llama_debug.vim"
        F1["llama_debug#log()"]
        F2["llama_debug#toggle()"]
        F3["llama_debug#clear()"]
        F4["llama_debug#setup()"]
    end
    
    W1 -->|"call('llama_debug#log', ...)"| F1
    W2 -->|"return"| F2
    W3 -->|"return"| F3
    W4 -->|"return"| F4
```

### Wrapper Implementations

```vimscript
function! llama#debug_log(msg, ...) abort
    return call('llama_debug#log', [a:msg] + a:000)
endfunction

function! llama#debug_toggle() abort
    return llama_debug#toggle()
endfunction

function! llama#debug_clear() abort
    return llama_debug#clear()
endfunction

function! llama#debug_setup() abort
    return llama_debug#setup()
endfunction
```

**Sources:** [autoload/llama.vim:1795-1809]()

---

## Initialization Sequence

The debug system is initialized during plugin startup:

```mermaid
sequenceDiagram
    participant Entry as plugin/llama.vim
    participant Init as llama#init()
    participant Setup as llama#setup()
    participant DebugSetup as llama#debug_setup()
    participant DebugModule as llama_debug#setup()
    
    Entry->>Init: Called on startup
    Init->>Setup: llama#setup()
    Setup->>DebugSetup: llama#debug_setup()
    DebugSetup->>DebugModule: llama_debug#setup()
    DebugModule->>DebugModule: llama_debug#clear()
    DebugModule->>DebugModule: Define :LlamaDebugClear
    DebugModule->>DebugModule: Define :LlamaDebugToggle
```

**Sources:** [autoload/llama.vim:248-257](), [autoload/llama.vim:259-310](), [autoload/llama_debug.vim:134-139]()

---

## Performance Characteristics

### Memory Management

- **Log retention:** Maximum 1024 blocks retained
- **Overflow handling:** Oldest blocks removed when limit exceeded
- **Buffer persistence:** Scratch buffer survives window close

### Write Optimization

- **Deferred writes:** 50ms coalescing window reduces buffer churn
- **Dirty flag:** Skips writes if no changes since last flush
- **Timer coalescing:** Multiple rapid logs trigger single flush

### Time Complexity

| Operation | Complexity | Notes |
|-----------|------------|-------|
| `llama_debug#log()` | O(1) | Insert at position 0 |
| `s:flush()` | O(n) | Flatten n blocks |
| `llama_debug#toggle()` | O(1) | Window/buffer management |
| `llama_debug#clear()` | O(1) | Empty list assignment |

**Sources:** [autoload/llama_debug.vim:37-104]()

---

## Usage Examples

### Basic Logging

```vimscript
" Simple message
call llama#debug_log('plugin enabled')

" With details
call llama#debug_log('fim_on_response', json_response_content)

" With list
call llama#debug_log('context chunks', ['chunk1', 'chunk2'])
```

### Toggle Debug Pane

```vimscript
" Via command
:LlamaDebugToggle

" Via keymap (default: <leader>lld)
<leader>lld
```

### Clear Logs

```vimscript
:LlamaDebugClear
```

**Sources:** [autoload/llama.vim:1795-1809](), [autoload/llama_debug.vim:106-139]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autoload/llama.vim](autoload/llama.vim)
- [doc/llama.txt](doc/llama.txt)

</details>



This page covers performance optimization techniques and troubleshooting guidance for llama.vim. For basic usage, see [User Guide](#4). For installation, see [Installation and Setup](#2).

## Performance Optimization

### Context Window Configuration

The context window determines how much code around the cursor is sent to the model. Tuning these parameters balances completion quality against inference speed.

**Context Window Parameters via `g:llama_config`**

| Parameter | Default | Range | Impact |
|-----------|---------|-------|--------|
| `n_prefix` | 256 | 64-2048 | Lines before cursor included in request |
| `n_suffix` | 64 | 16-512 | Lines after cursor included in request |
| `n_predict` | 128 | 32-512 | Maximum tokens to generate |
| `t_max_predict_ms` | 1000 | 100-5000 | Maximum generation time in milliseconds |

#### Context Window Tuning Diagram

```mermaid
graph TB
    subgraph s:fim_ctx_local
        cursor["Cursor Position"]
        prefix["getline(pos_y - n_prefix, pos_y - 1)"]
        suffix["getline(pos_y + 1, pos_y + n_suffix)"]
        cursor --> prefix
        cursor --> suffix
    end
    
    subgraph llama#fim
        local["Local Context"] --> request["HTTP Request"]
        extra["s:ring_get_extra()"] --> request
        request --> endpoint["g:llama_config.endpoint_fim"]
    end
    
    prefix --> local
    suffix --> local
    
    subgraph "Optimization Strategy"
        low["Low VRAM<br/>n_prefix=128<br/>n_suffix=32"]
        med["Medium VRAM<br/>n_prefix=256<br/>n_suffix=64"]
        high["High VRAM<br/>n_prefix=512<br/>n_suffix=128"]
    end
```

**Tuning Guidelines:**

1. **Low-resource systems**: Set `n_prefix=128`, `n_suffix=32`, `ring_n_chunks=8`
2. **Medium systems**: Use defaults (`n_prefix=256`, `n_suffix=64`, `ring_n_chunks=16`)
3. **High-end systems**: Set `n_prefix=512`, `n_suffix=128`, `ring_n_chunks=32`

Sources: [autoload/llama.vim:23-28](), [autoload/llama.vim:594-666]()

### Ring Buffer Optimization

The ring buffer system (`s:ring_chunks`, `s:ring_queued`) maintains additional context from recently edited or viewed code.

**Ring Buffer Configuration**

| Parameter | Default | Description | Memory Impact |
|-----------|---------|-------------|---------------|
| `ring_n_chunks` | 16 | Maximum chunks in `s:ring_chunks` | ~16k tokens per chunk |
| `ring_chunk_size` | 64 | Lines per chunk | Directly affects chunk size |
| `ring_scope` | 1024 | Line range for chunk gathering | Search radius |
| `ring_update_ms` | 1000 | Background processing interval | CPU usage |

#### Ring Buffer Flow Diagram

```mermaid
flowchart LR
    subgraph "Event Sources"
        TextYankPost
        BufEnter
        BufLeave
        BufWritePost
    end
    
    subgraph "Collection"
        TextYankPost --> s:pick_chunk
        BufEnter --> s:pick_chunk
        BufLeave --> s:pick_chunk
        BufWritePost --> s:pick_chunk
        s:pick_chunk --> s:ring_queued
    end
    
    subgraph "Processing"
        timer["Timer<br/>(ring_update_ms)"] --> s:ring_update
        s:ring_update --> s:ring_queued
        s:ring_queued --> s:ring_chunks
    end
    
    subgraph "Deduplication"
        s:chunk_sim["s:chunk_sim()"] -->|">0.9"| evict["Evict Similar"]
        s:pick_chunk --> s:chunk_sim
    end
    
    subgraph "Usage"
        s:ring_chunks --> s:ring_get_extra
        s:ring_get_extra --> fim_request["llama#fim() request"]
    end
```

**Optimization Strategies:**

1. **Disable ring buffer**: Set `ring_n_chunks=0` to reduce memory usage
2. **Reduce chunk collection**: Increase `ring_update_ms` to 2000-3000ms for slower systems
3. **Context size calculation**: Total context ≈ `(n_prefix + n_suffix) + (ring_n_chunks * ring_chunk_size)`

Sources: [autoload/llama.vim:43-50](), [autoload/llama.vim:416-496](), [autoload/llama.vim:514-585]()

### Cache Configuration

The LRU cache (`g:cache_data`, `g:cache_lru_order`) stores completion responses keyed by SHA256 hash of context.

**Cache System Variables**

| Variable | Type | Purpose |
|----------|------|---------|
| `g:cache_data` | Dictionary | Stores hash → completion mappings |
| `g:cache_lru_order` | List | Tracks access order for eviction |
| `max_cache_keys` | Integer (250) | Maximum cache entries |

#### Cache Lookup Flow Diagram

```mermaid
flowchart TD
    llama#fim --> compute_hash["sha256(prefix + middle + suffix)"]
    compute_hash --> s:cache_get
    
    s:cache_get -->|"hit"| update_lru["Update g:cache_lru_order"]
    s:cache_get -->|"miss"| try_nearby["Try nearby context"]
    
    try_nearby --> trim_prefix["Trim prefix characters"]
    trim_prefix --> compute_hash2["Generate hash variants"]
    compute_hash2 --> check_variants
    
    check_variants -->|"found"| adapt["Adapt cached response"]
    check_variants -->|"not found"| server["Send to server"]
    
    server --> s:cache_insert
    s:cache_insert -->|"if full"| evict["Remove g:cache_lru_order[0]"]
    s:cache_insert --> store["Store in g:cache_data"]
    
    update_lru --> render["s:fim_render()"]
    adapt --> render
    store --> render
```

**Cache Tuning:**

1. **Increase cache size**: Set `max_cache_keys=500` for larger projects
2. **Disable caching**: Set `max_cache_keys=0` to disable (not recommended)
3. **Cache hit monitoring**: Check `show_info=2` to view cache statistics (`C: current/max`)

Sources: [autoload/llama.vim:32](), [autoload/llama.vim:132-165](), [autoload/llama.vim:738-758]()

### Server Configuration

Server-side parameters significantly impact performance. The llama.cpp server must be configured for optimal cache reuse.

**Critical Server Parameters**

| Parameter | Recommended | Purpose |
|-----------|-------------|---------|
| `--ctx-size` | 0 (model max) | Context window size |
| `--batch-size` | 512-1024 | Prompt processing batch |
| `--ubatch-size` | 128-512 | Physical batch size |
| `--cache-reuse` | 256 | Cache prompt reuse threshold |
| `-ngl` | 99 | GPU layers (offload all) |
| `-fa` | Enable | Flash attention |

**Model Selection by VRAM**

```mermaid
graph LR
    subgraph "VRAM Tiers"
        tier1[">64GB VRAM"]
        tier2[">16GB VRAM"]
        tier3["8-16GB VRAM"]
        tier4["<8GB VRAM"]
    end
    
    subgraph "Recommended Models"
        tier1 --> qwen30b["--fim-qwen-30b-default<br/>Qwen2.5-Coder-30B"]
        tier2 --> qwen7b["--fim-qwen-7b-default<br/>Qwen2.5-Coder-7B"]
        tier3 --> qwen3b["--fim-qwen-3b-default<br/>Qwen2.5-Coder-3B"]
        tier4 --> qwen1.5b["--fim-qwen-1.5b-default<br/>Qwen2.5-Coder-1.5B"]
    end
    
    subgraph "Plugin Configuration"
        qwen30b --> endpoint["g:llama_config.endpoint_fim"]
        qwen7b --> endpoint
        qwen3b --> endpoint
        qwen1.5b --> endpoint
    end
```

**Server Command Examples:**

```bash
# High-end system (>16GB VRAM)
llama-server --fim-qwen-7b-default

# Custom configuration
llama-server -m qwen2.5-coder-7b.gguf --port 8012 -ngl 99 -fa \
  --batch-size 1024 --ubatch-size 512 \
  --ctx-size 0 --cache-reuse 256
```

Sources: [README.md:134-158](), [doc/llama.txt:66-98]()

### Performance Monitoring

The plugin provides real-time performance metrics via `g:llama_config.show_info`.

**Performance Info Display**

Set `show_info=2` for inline display or `show_info=1` for statusline. Metrics displayed by `s:fim_render()`:

| Metric | Format | Meaning |
|--------|--------|---------|
| `c` | Integer | Cached tokens in server |
| `r` | `X/Y` | Ring chunks (current/max) |
| `e` | Integer | Evicted chunks this session |
| `q` | `X/16` | Queued chunks pending processing |
| `C` | `X/Y` | Cache entries (current/max) |
| `p` | `N (T ms, S t/s)` | Prompt tokens, time, speed |
| `g` | `N (T ms, S t/s)` | Generated tokens, time, speed |

Example output: `c: 15186, r: 16/16, e: 3, q: 0/16, C: 42/250 | p: 260 (1245.00 ms, 208.43 t/s) | g: 24 (142.50 ms, 168.42 t/s)`

Sources: [autoload/llama.vim:29](), [autoload/llama.vim:1149-1175]()

## Troubleshooting

### Common Issues and Solutions

Here are solutions for common issues encountered with llama.vim:

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| No completions appearing | Server not running | Check server status and endpoint configuration |
| | Plugin disabled | Use `:LlamaEnable` to re-enable |
| | Cache interference | Reduce `max_cache_keys` or restart Vim |
| Slow initial completions | Large context size | Reduce `n_prefix` and `n_suffix` values |
| | Cold model | First completion often takes longer; subsequent ones will be faster |
| Irrelevant completions | Context pollution | Try adjusting similarity thresholds or clear ring buffer |
| Plugin conflicts | Overlapping keymaps | Customize keymaps in `g:llama_config` |
| | Completion popup conflicts | Disable other completion plugins when using llama.vim |

Sources: [autoload/llama.vim:105-118](autoload/llama.vim:105-118), [autoload/llama.vim:479-501](autoload/llama.vim:479-501)

### Diagnostic Information

The plugin provides detailed performance statistics that can help diagnose issues:

1. **Information Display**: Set `show_info` to `1` (statusline) or `2` (inline)
2. **Available metrics**:
   - `c`: Number of cached tokens
   - `r`: Number of chunks in the ring buffer / maximum
   - `e`: Number of evicted chunks
   - `q`: Number of queued chunks / maximum (16)
   - `C`: Current cache size / maximum
   - `p`: Prompt tokens (with processing time and tokens/second)
   - `g`: Generated tokens (with processing time and tokens/second)

If you see a warning about "context is full," your ring buffer may be too large for the model's context window. Reduce `ring_n_chunks` or increase the server's context size.

Sources: [autoload/llama.vim:928-954](autoload/llama.vim:928-954)

## Advanced Usage Patterns

### Combining with Version Control

For optimal experience in large codebases, consider these patterns:

1. **Branch-specific context building**: Switch branches and open key files to build context
2. **Pre-cache common operations**: Open frequently edited files to fill the ring buffer before making changes
3. **Context reset strategy**: Use `:LlamaDisable` followed by `:LlamaEnable` to clear accumulated context when switching between unrelated tasks

### Multi-file Workflows

llama.vim automatically builds context from files you interact with, but you can optimize multi-file workflows:

1. **Manual context gathering**: Open important files and let the plugin gather context on `BufEnter`
2. **Strategic file navigation**: Visit related files before making changes to build relevant context
3. **Context persistence across files**: The ring buffer maintains context even as you switch between files

Sources: [autoload/llama.vim:185-192](autoload/llama.vim:185-192)

## Extending llama.vim

While llama.vim is designed to be lightweight, you can extend it in several ways:

1. **Custom keybindings**: Map plugin functions to your preferred keys
2. **Integration with other plugins**: Use Vim's autocommand system to coordinate with other tools
3. **Filter functions**: Implement custom filters for suggestions by modifying the source

Potential extension points:

1. **Cache eviction policy**: Replace the random eviction with LRU or another strategy
2. **Chunk similarity function**: Customize how chunk similarity is calculated
3. **Context gathering triggers**: Add custom events that should trigger context gathering

Sources: [autoload/llama.vim:76-77](autoload/llama.vim:76-77), [autoload/llama.vim:204-222](autoload/llama.vim:204-222)

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autoload/llama.vim](autoload/llama.vim)
- [doc/llama.txt](doc/llama.txt)

</details>



## Purpose and Scope

This page provides technical guidance for optimizing llama.vim performance through configuration tuning and server parameter adjustment. The focus is on maximizing responsiveness and throughput while minimizing resource consumption across different hardware configurations.

For information about the underlying architecture of the ring buffer and caching systems, see [Context Management](#3.3) and [Caching System](#3.4). For troubleshooting performance issues, see [Troubleshooting](#6.2).

---

## Performance Architecture Overview

```mermaid
graph TB
    subgraph "Client-Side Performance Levers"
        RingCfg["g:llama_config<br/>ring_n_chunks: 16<br/>ring_chunk_size: 64<br/>ring_scope: 1024<br/>ring_update_ms: 1000"]
        
        CacheCfg["g:llama_config<br/>max_cache_keys: 250"]
        
        CtxCfg["g:llama_config<br/>n_prefix: 256<br/>n_suffix: 64<br/>n_predict: 128<br/>t_max_predict_ms: 1000"]
        
        AutoCfg["g:llama_config<br/>auto_fim: true<br/>max_line_suffix: 8"]
    end
    
    subgraph "Runtime State"
        RingState["s:ring_chunks[]<br/>s:ring_queued[]<br/>s:ring_n_evict"]
        
        CacheState["g:cache_data{}<br/>g:cache_lru_order[]"]
        
        JobState["s:current_job_fim<br/>s:timer_fim"]
    end
    
    subgraph "Server-Side Performance Levers"
        ServerFlags["llama-server flags<br/>--cache-reuse 256<br/>--batch-size 1024<br/>--ubatch-size 512<br/>--ctx-size 0"]
        
        ServerCache["Server KV Cache<br/>Prompt Cache Slots"]
    end
    
    subgraph "Performance Metrics"
        Timings["Response Timings<br/>prompt_n, prompt_ms<br/>predicted_n, predicted_ms<br/>tokens_cached"]
        
        Display["Performance Display<br/>s:fim_render<br/>show_info: 0/1/2"]
    end
    
    RingCfg --> RingState
    CacheCfg --> CacheState
    CtxCfg --> JobState
    AutoCfg --> JobState
    
    RingState -->|"s:ring_get_extra"| ServerCache
    CacheState -->|"s:cache_get/insert"| JobState
    
    JobState -->|"HTTP POST"| ServerFlags
    ServerFlags --> ServerCache
    
    ServerCache -->|"response"| Timings
    Timings --> Display
    
    style RingCfg fill:#ffe6e6
    style CacheCfg fill:#ffe6e6
    style CtxCfg fill:#ffe6e6
    style ServerFlags fill:#e6f3ff
```

**Performance Optimization Flow Diagram**

This diagram maps configuration parameters to runtime components and shows how client-side and server-side optimizations interact. The red-tinted boxes represent tunable configuration, blue boxes represent server-side parameters, and white boxes represent runtime state and metrics.

Sources: [autoload/llama.vim:65-96](), [autoload/llama.vim:132-165](), [autoload/llama.vim:273-275](), [doc/llama.txt:75-98]()

---

## Client-Side Optimizations

### Ring Buffer Configuration

The ring buffer system accumulates code context from multiple sources and pre-warms the server cache. Proper tuning significantly impacts both latency and context quality.

| Parameter | Default | Purpose | Optimization Strategy |
|-----------|---------|---------|----------------------|
| `ring_n_chunks` | 16 | Maximum chunks in ring buffer | Low VRAM: 4-8<br/>Medium VRAM: 16-32<br/>High VRAM: 32-64 |
| `ring_chunk_size` | 64 | Lines per chunk | Small files: 32<br/>Large codebases: 64-128 |
| `ring_scope` | 1024 | Context gathering range | Fast hardware: 2048<br/>Slow hardware: 512 |
| `ring_update_ms` | 1000 | Background update interval | SSD: 500<br/>HDD: 2000 |

**Context Size Calculation:**

Total ring buffer context ≈ `ring_n_chunks * ring_chunk_size * avg_line_length`

For example:
- `ring_n_chunks=16`, `ring_chunk_size=64` ≈ 1024 lines ≈ 40-80KB
- `ring_n_chunks=64`, `ring_chunk_size=64` ≈ 4096 lines ≈ 160-320KB

**Critical Relationship:**

```
ring_n_chunks * ring_chunk_size * 4 (chars/line avg) < server --ctx-size
```

If ring buffer exceeds server context size, the server will truncate context and display a warning in the inline info.

**Ring Buffer State Inspection:**

```mermaid
graph LR
    PickEvents["Event Sources<br/>TextYankPost<br/>BufEnter/Leave<br/>BufWritePost"]
    
    PickChunk["s:pick_chunk<br/>Random sampling<br/>Similarity check"]
    
    Queued["s:ring_queued[]<br/>Max 16 pending<br/>FIFO staging"]
    
    RingBuffer["s:ring_chunks[]<br/>Active context<br/>Max ring_n_chunks"]
    
    RingUpdate["s:ring_update<br/>Timer: ring_update_ms<br/>Background POST n_predict=0"]
    
    ServerCache["Server KV Cache<br/>Pre-warmed slots"]
    
    PickEvents --> PickChunk
    PickChunk -->|"Similarity < 0.9"| Queued
    PickChunk -->|"Similarity > 0.9"| Discard["Discard<br/>s:ring_n_evict++"]
    Queued -->|"Normal mode"| RingUpdate
    RingUpdate --> RingBuffer
    RingBuffer --> ServerCache
    
    style Queued fill:#fff3cd
    style RingBuffer fill:#d4edda
```

**Ring Buffer Processing Pipeline**

This diagram shows how chunks flow from event sources through the staging queue into the active ring buffer, with similarity-based deduplication preventing redundant context.

Sources: [autoload/llama.vim:411-496](), [autoload/llama.vim:514-585](), [autoload/llama.vim:382-409]()

**Optimization Examples:**

1. **Low-end hardware (8GB VRAM, slow storage):**
```vim
let g:llama_config.ring_n_chunks = 4
let g:llama_config.ring_chunk_size = 32
let g:llama_config.ring_scope = 512
let g:llama_config.ring_update_ms = 2000
```

2. **High-end hardware (24GB+ VRAM, NVMe):**
```vim
let g:llama_config.ring_n_chunks = 64
let g:llama_config.ring_chunk_size = 128
let g:llama_config.ring_scope = 2048
let g:llama_config.ring_update_ms = 500
```

3. **Disable ring buffer (testing/debugging):**
```vim
let g:llama_config.ring_n_chunks = 0
```

Sources: [autoload/llama.vim:81-84](), [autoload/llama.vim:273-275](), [autoload/llama.vim:514-585]()

### Cache Configuration

The client-side LRU cache stores server responses to avoid redundant requests. The cache uses multiple hash keys per response to tolerate cursor movement (scroll tolerance).

| Parameter | Default | Memory Impact | Recommendation |
|-----------|---------|---------------|----------------|
| `max_cache_keys` | 250 | ~5-50MB | Low RAM: 100<br/>High RAM: 500-1000 |

**Cache Hit Rate Optimization:**

The cache generates 4 hash keys per completion to maximize hit rate when scrolling:

```
hash[0] = sha256(full_prefix + middle + "Î" + suffix)
hash[1] = sha256(prefix[1:] + middle + "Î" + suffix)  // 1 line removed
hash[2] = sha256(prefix[2:] + middle + "Î" + suffix)  // 2 lines removed
hash[3] = sha256(prefix[3:] + middle + "Î" + suffix)  // 3 lines removed
```

This means scrolling up to 3 lines still results in a cache hit, dramatically improving responsiveness when reviewing code.

**Cache Architecture:**

```mermaid
graph TB
    Request["FIM Request<br/>pos_x, pos_y<br/>prefix, middle, suffix"]
    
    HashGen["Multi-Hash Generation<br/>l:hashes[0..3]<br/>Scroll tolerance"]
    
    CacheLookup["s:cache_get<br/>LRU order update"]
    
    CacheHit["Cache Hit<br/>Return cached response<br/>Skip server request"]
    
    ServerReq["Server Request<br/>curl POST /infill"]
    
    CacheInsert["s:cache_insert<br/>Store with all hashes<br/>LRU eviction if full"]
    
    Render["s:fim_render<br/>Display completion"]
    
    Request --> HashGen
    HashGen --> CacheLookup
    CacheLookup -->|"Hit"| CacheHit
    CacheLookup -->|"Miss"| ServerReq
    CacheHit --> Render
    ServerReq --> CacheInsert
    CacheInsert --> Render
    
    subgraph "Cache State"
        CacheData["g:cache_data{}<br/>key -> response"]
        CacheLRU["g:cache_lru_order[]<br/>MRU at end"]
    end
    
    CacheLookup -.-> CacheData
    CacheLookup -.-> CacheLRU
    CacheInsert -.-> CacheData
    CacheInsert -.-> CacheLRU
    
    style CacheHit fill:#d4edda
    style ServerReq fill:#fff3cd
```

**Cache Lookup and Storage Flow**

This diagram illustrates the multi-hash cache lookup strategy and LRU eviction policy.

Sources: [autoload/llama.vim:738-759](), [autoload/llama.vim:135-165](), [autoload/llama.vim:752-758]()

**Cache Monitoring:**

The inline performance info (when `show_info=2`) displays cache statistics:

```
   | c: 15186, r: 30/64, e: 1, q: 0/16, C: 143/250 | ...
                                       ^^^^^^^^
                                       cache_used / max_cache_keys
```

Where:
- First number: Current cache size
- Second number: `max_cache_keys` setting

**Optimization Strategy:**

1. Monitor cache utilization in inline info
2. If cache is frequently full (C: close to max), increase `max_cache_keys`
3. If cache is rarely used (C: very low), decrease to save memory
4. Clear cache manually by restarting Vim or calling `let g:cache_data = {}`

Sources: [autoload/llama.vim:132-165](), [autoload/llama.vim:1160-1167]()

### Context Window Tuning

Context window parameters directly control latency and completion quality. Larger windows provide better context but increase processing time.

| Parameter | Default | Purpose | Latency Impact |
|-----------|---------|---------|----------------|
| `n_prefix` | 256 | Lines before cursor | Linear: ~1-2ms per 10 lines |
| `n_suffix` | 64 | Lines after cursor | Linear: ~1-2ms per 10 lines |
| `n_predict` | 128 | Max output tokens | Linear: ~5-15ms per token |
| `t_max_predict_ms` | 1000 | Generation timeout | Hard limit on wait time |

**Context Window Sizing:**

```mermaid
graph TB
    subgraph "File Context"
        FileBefore["Lines 1 to cursor-n_prefix-1<br/>Not sent"]
        Prefix["cursor-n_prefix to cursor-1<br/>n_prefix lines<br/>Sent as input_prefix"]
        Cursor["Cursor Position<br/>Current line partial"]
        Suffix["cursor+1 to cursor+n_suffix<br/>n_suffix lines<br/>Sent as input_suffix"]
        FileAfter["cursor+n_suffix+1 to EOF<br/>Not sent"]
    end
    
    subgraph "Request Context"
        ReqPrefix["input_prefix<br/>n_prefix lines"]
        ReqMiddle["prompt<br/>Current line up to cursor"]
        ReqSuffix["input_suffix<br/>n_suffix lines"]
        ReqExtra["input_extra[]<br/>ring_n_chunks chunks<br/>ring_chunk_size lines each"]
    end
    
    Prefix --> ReqPrefix
    Cursor --> ReqMiddle
    Suffix --> ReqSuffix
    
    RingBuffer["s:ring_chunks[]"] --> ReqExtra
    
    style Prefix fill:#ffe6e6
    style Suffix fill:#e6f3ff
    style ReqExtra fill:#fff3cd
```

**Context Window Assembly**

This diagram shows how local context (prefix/suffix) and ring buffer context (extra) are assembled into the FIM request.

Sources: [autoload/llama.vim:594-666](), [autoload/llama.vim:783-812]()

**Performance Trade-offs:**

```
Total Prompt Tokens ≈ n_prefix + n_suffix + (ring_n_chunks * ring_chunk_size)
Prompt Processing Time ≈ Total Prompt Tokens / prompt_per_second
Generation Time ≈ n_predict / predicted_per_second
Total Latency ≈ Prompt Processing Time + Generation Time
```

**Recommended Configurations:**

1. **Low latency (< 200ms):**
```vim
let g:llama_config.n_prefix = 64
let g:llama_config.n_suffix = 16
let g:llama_config.n_predict = 32
let g:llama_config.t_max_predict_ms = 200
let g:llama_config.ring_n_chunks = 4
```

2. **Balanced (default):**
```vim
let g:llama_config.n_prefix = 256
let g:llama_config.n_suffix = 64
let g:llama_config.n_predict = 128
let g:llama_config.t_max_predict_ms = 1000
let g:llama_config.ring_n_chunks = 16
```

3. **High quality (> 1000ms acceptable):**
```vim
let g:llama_config.n_prefix = 512
let g:llama_config.n_suffix = 256
let g:llama_config.n_predict = 256
let g:llama_config.t_max_predict_ms = 2000
let g:llama_config.ring_n_chunks = 32
```

Sources: [autoload/llama.vim:71-76](), [autoload/llama.vim:688-878]()

### Request Throttling

Automatic request throttling prevents overwhelming the server with rapid consecutive requests.

**Throttling Mechanisms:**

1. **Single in-flight request enforcement:**
   - [autoload/llama.vim:701-709]() checks if `s:current_job_fim != v:null`
   - If job exists, schedules retry after 100ms via `s:timer_fim`
   - Prevents request queue buildup

2. **Auto-trigger suppression:**
   - [autoload/llama.vim:724-726]() checks `max_line_suffix`
   - Skips auto-trigger if cursor has > `max_line_suffix` characters to right
   - Prevents interruptions when typing in middle of line

3. **Two-phase prediction:**
   - [autoload/llama.vim:729-732]() uses reduced timeout (250ms) for initial request
   - [autoload/llama.vim:1000-1002]() triggers speculative request with full timeout
   - Shows fast initial completion, then upgrades if user waits

**Throttling Configuration:**

```vim
" Increase suffix threshold to allow more mid-line completions
let g:llama_config.max_line_suffix = 16

" Disable auto-trigger entirely for manual control
let g:llama_config.auto_fim = v:false
```

Sources: [autoload/llama.vim:79](), [autoload/llama.vim:701-709](), [autoload/llama.vim:724-732]()

---

## Server-Side Optimizations

### Cache Reuse

The `--cache-reuse` server parameter enables dramatic performance improvements by reusing cached prompt evaluations.

**How Cache Reuse Works:**

```mermaid
graph LR
    subgraph "Request Sequence"
        Req1["Request 1<br/>ring context + prefix + suffix<br/>Full prompt evaluation"]
        Req2["Request 2<br/>ring context + prefix' + suffix'<br/>Partial prompt evaluation"]
        Req3["Request 3<br/>ring context + prefix'' + suffix''<br/>Partial prompt evaluation"]
    end
    
    subgraph "Server KV Cache"
        KV1["KV Slot: Ring Context<br/>Cached and reused"]
        KV2["KV Slot: Local Context 1<br/>Evicted if changed"]
        KV3["KV Slot: Local Context 2<br/>Cached"]
        KV4["KV Slot: Local Context 3<br/>Cached"]
    end
    
    Req1 -->|"Populate"| KV1
    Req1 -->|"Populate"| KV2
    
    Req2 -->|"Reuse"| KV1
    Req2 -->|"Populate"| KV3
    
    Req3 -->|"Reuse"| KV1
    Req3 -->|"Reuse"| KV3
    Req3 -->|"Populate"| KV4
    
    style KV1 fill:#d4edda
```

**Server KV Cache Reuse Pattern**

The ring buffer context remains stable across requests, allowing the server to cache and reuse its evaluation. Local context changes between requests but benefits from partial reuse.

**Configuration Requirements:**

```bash
# Recommended: cache-reuse should be larger than n_predict
llama-server --cache-reuse 256
```

Where:
- Value must be **strictly greater** than `g:llama_config.n_predict` (default: 128)
- Typical values: 256, 512, 1024
- Higher values = more aggressive caching
- 0 = disabled (not recommended)

**Performance Impact:**

Without cache reuse:
```
Prompt: 15,000 tokens @ 2,000 t/s = 7,500ms
Generation: 128 tokens @ 50 t/s = 2,560ms
Total: ~10,000ms per request
```

With cache reuse:
```
Prompt (cached): 500 tokens @ 2,000 t/s = 250ms  (14,500 tokens cached!)
Generation: 128 tokens @ 50 t/s = 2,560ms
Total: ~2,800ms per request
```

This is why the inline info shows `tokens_cached` - it indicates how many prompt tokens were served from cache:

```
   | c: 15186, ... | p: 500 (250 ms, 2000 t/s) | g: 128 (2560 ms, 50 t/s)
       ^^^^^^         ^^^
       tokens_cached  tokens_evaluated
```

Sources: [doc/llama.txt:92-98](), [autoload/llama.vim:549](), [autoload/llama.vim:796]()

### Batch Processing

The `--batch-size` and `--ubatch-size` parameters control how the server processes prompts.

**Batch Size Configuration:**

| Parameter | Range | Purpose | Impact |
|-----------|-------|---------|--------|
| `--batch-size` | 512-8192 | Logical batch size | Controls context usage |
| `--ubatch-size` | 64-2048 | Physical batch size | Controls memory/speed |
| `--ctx-size` | 0-max | Maximum context | Controls capacity |

**Batch Size Selection:**

```mermaid
graph TD
    TotalCtx["Total Context Size<br/>n_prefix + n_suffix +<br/>ring_n_chunks * ring_chunk_size"]
    
    Decision1{"Total Context<br/>< 2048?"}
    Decision2{"Total Context<br/>< 8192?"}
    
    Batch512["--batch-size 512<br/>Fastest, limited context"]
    Batch2048["--batch-size 2048<br/>Balanced"]
    Batch8192["--batch-size 8192<br/>Maximum context"]
    
    TotalCtx --> Decision1
    Decision1 -->|"Yes"| Batch512
    Decision1 -->|"No"| Decision2
    Decision2 -->|"Yes"| Batch2048
    Decision2 -->|"No"| Batch8192
```

**Batch Size Selection Decision Tree**

**Ubatch Size Selection:**

Use `llama-bench` to profile your hardware:

```bash
# Test different ubatch sizes
llama-bench -m model.gguf -p 512 -n 128 -ub 64
llama-bench -m model.gguf -p 512 -n 128 -ub 128
llama-bench -m model.gguf -p 512 -n 128 -ub 256
llama-bench -m model.gguf -p 512 -n 128 -ub 512
```

Select the ubatch size with highest prompt processing speed (pp t/s).

**Recommended Configurations:**

1. **Low VRAM (< 8GB):**
```bash
llama-server --batch-size 512 --ubatch-size 128 --ctx-size 8192 --cache-reuse 256
```

2. **Medium VRAM (8-16GB):**
```bash
llama-server --batch-size 1024 --ubatch-size 256 --ctx-size 16384 --cache-reuse 256
```

3. **High VRAM (> 16GB):**
```bash
llama-server --batch-size 2048 --ubatch-size 512 --ctx-size 32768 --cache-reuse 512
```

4. **Maximum performance (> 24GB):**
```bash
llama-server --batch-size 8192 --ubatch-size 1024 --ctx-size 0 --cache-reuse 1024
```

Sources: [doc/llama.txt:75-85](), [README.md:134-159]()

### Context Size

The `--ctx-size` parameter sets the maximum context window the server can handle.

**Context Size Guidelines:**

```
Required Context Size = n_prefix + n_suffix + (ring_n_chunks * ring_chunk_size) + n_predict + margin
```

Where `margin` is typically 256-512 tokens for overhead.

**Optimization Table:**

| Hardware | Model | ctx-size | Configuration |
|----------|-------|----------|---------------|
| 8GB VRAM | 1.5B Q8 | 8192 | Minimal ring buffer |
| 12GB VRAM | 3B Q8 | 16384 | Small ring buffer |
| 16GB VRAM | 7B Q8 | 16384-32768 | Medium ring buffer |
| 24GB+ VRAM | 7B+ Q8 | 0 (model max) | Large ring buffer |

**Special Value:**

```bash
--ctx-size 0  # Use model's maximum context (recommended for high VRAM)
```

**Context Overflow Handling:**

When context exceeds `--ctx-size`, the server truncates and sets `truncated=true` in response. The plugin detects this at [autoload/llama.vim:1042]() and displays a warning:

```
   | WARNING: the context is full: 15186, increase the server context size or reduce g:llama_config.ring_n_chunks
```

**Recovery Strategy:**

1. Increase server `--ctx-size`
2. Reduce `ring_n_chunks`
3. Reduce `ring_chunk_size`
4. Reduce `n_prefix` or `n_suffix`

Sources: [doc/llama.txt:86-91](), [autoload/llama.vim:1155-1159]()

---

## Hardware-Specific Recommendations

### Configuration Matrix

```mermaid
graph TB
    subgraph "Low-End (8GB VRAM)"
        L_Model["Model: Qwen 1.5B Q8"]
        L_Server["Server:<br/>--ctx-size 8192<br/>--batch-size 512<br/>--ubatch-size 128<br/>--cache-reuse 256"]
        L_Client["Client:<br/>ring_n_chunks: 4<br/>ring_chunk_size: 32<br/>n_prefix: 128<br/>n_suffix: 32<br/>n_predict: 64<br/>max_cache_keys: 100"]
    end
    
    subgraph "Mid-Range (16GB VRAM)"
        M_Model["Model: Qwen 3B or 7B Q8"]
        M_Server["Server:<br/>--ctx-size 16384<br/>--batch-size 1024<br/>--ubatch-size 256<br/>--cache-reuse 256"]
        M_Client["Client:<br/>ring_n_chunks: 16<br/>ring_chunk_size: 64<br/>n_prefix: 256<br/>n_suffix: 64<br/>n_predict: 128<br/>max_cache_keys: 250"]
    end
    
    subgraph "High-End (24GB+ VRAM)"
        H_Model["Model: Qwen 7B+ Q8"]
        H_Server["Server:<br/>--ctx-size 0<br/>--batch-size 2048<br/>--ubatch-size 512<br/>--cache-reuse 512"]
        H_Client["Client:<br/>ring_n_chunks: 64<br/>ring_chunk_size: 128<br/>n_prefix: 512<br/>n_suffix: 256<br/>n_predict: 256<br/>max_cache_keys: 500"]
    end
    
    L_Model --> L_Server
    L_Server --> L_Client
    
    M_Model --> M_Server
    M_Server --> M_Client
    
    H_Model --> H_Server
    H_Server --> H_Client
```

**Hardware-Specific Configuration Matrix**

### Storage Speed Optimization

**SSD/NVMe:**
```vim
let g:llama_config.ring_update_ms = 500  " Fast updates
```

**HDD:**
```vim
let g:llama_config.ring_update_ms = 2000  " Reduce I/O pressure
```

### Network Latency

For remote llama.cpp servers:

```vim
" Increase timeout for network latency
let g:llama_config.t_max_predict_ms = 2000

" Reduce request frequency
let g:llama_config.auto_fim = v:false  " Manual trigger only

" Increase cache to reduce network requests
let g:llama_config.max_cache_keys = 500
```

Sources: [autoload/llama.vim:65-96](), [README.md:134-159](), [doc/llama.txt:107-139]()

---

## Performance Monitoring

### Reading Performance Metrics

The inline info (`show_info=2`) displays real-time performance data:

```
   | c: 15186, r: 30/64, e: 1, q: 0/16, C: 143/250 | p: 260 (1245 ms, 208 t/s) | g: 24 (115 ms, 208 t/s)
```

**Metrics Breakdown:**

| Symbol | Meaning | Source Code |
|--------|---------|-------------|
| `c:` | Tokens cached by server | `tokens_cached` |
| `r:` | Ring chunks used/max | `len(s:ring_chunks) / ring_n_chunks` |
| `e:` | Chunks evicted | `s:ring_n_evict` |
| `q:` | Chunks queued | `len(s:ring_queued)` |
| `C:` | Cache entries used/max | `len(g:cache_data) / max_cache_keys` |
| `p:` | Prompt tokens (time, speed) | `prompt_n, prompt_ms, prompt_per_second` |
| `g:` | Generated tokens (time, speed) | `predicted_n, predicted_ms, predicted_per_second` |

**Performance Indicators:**

```mermaid
graph TD
    Check1{"c: close to<br/>p: tokens?"}
    Check2{"r: equal to<br/>ring_n_chunks?"}
    Check3{"q: often > 0?"}
    Check4{"C: near<br/>max_cache_keys?"}
    Check5{"p: time > 500ms?"}
    Check6{"g: speed < 30 t/s?"}
    
    Good1["✓ Good cache reuse"]
    Bad1["✗ Poor cache reuse<br/>Check --cache-reuse"]
    
    Good2["✓ Ring buffer full<br/>Maximum context"]
    Bad2["✗ Ring buffer underutilized"]
    
    Good3["✓ Active chunk collection"]
    Bad3["✗ Slow ring updates<br/>Reduce ring_update_ms"]
    
    Good4["✓ Cache working well"]
    Bad4["✗ Cache thrashing<br/>Increase max_cache_keys"]
    
    Good5["✓ Fast prompt processing"]
    Bad5["✗ Slow prompt<br/>Reduce context or<br/>increase --batch-size"]
    
    Good6["✓ Good generation speed"]
    Bad6["✗ Slow generation<br/>Hardware bottleneck"]
    
    Check1 -->|"Yes"| Good1
    Check1 -->|"No"| Bad1
    Check2 -->|"Yes"| Good2
    Check2 -->|"No"| Bad2
    Check3 -->|"Yes"| Good3
    Check3 -->|"No"| Bad3
    Check4 -->|"< 80%"| Good4
    Check4 -->|"> 90%"| Bad4
    Check5 -->|"< 500ms"| Good5
    Check5 -->|"> 500ms"| Bad5
    Check6 -->|"> 30 t/s"| Good6
    Check6 -->|"< 30 t/s"| Bad6
```

**Performance Diagnostic Decision Tree**

Sources: [autoload/llama.vim:1160-1168](), [autoload/llama.vim:1045-1054]()

### Debug Pane Usage

Enable debug logging to diagnose performance issues:

```vim
" Toggle debug pane
<leader>lld

" Or via command
:LlamaDebugToggle
```

The debug pane shows:
- FIM request/response content
- Instruction mode lifecycle
- Cache hits/misses
- Ring buffer updates

Sources: [autoload/llama.vim:1795-1804]()

---

## Optimization Strategies by Use Case

### Use Case 1: Fast Single-Line Completions

**Goal:** < 200ms latency for single-line completions

**Configuration:**
```vim
let g:llama_config = {
    \ 'n_prefix': 64,
    \ 'n_suffix': 16,
    \ 'n_predict': 32,
    \ 't_max_predict_ms': 200,
    \ 'ring_n_chunks': 0,
    \ 'max_line_suffix': 0,
    \ 'stop_strings': ["\n"],
    \ }
```

**Server:**
```bash
llama-server --fim-qwen-3b-default --batch-size 512 --ubatch-size 256 --cache-reuse 256
```

Sources: [autoload/llama.vim:65-96]()

### Use Case 2: High-Quality Multi-Line Completions

**Goal:** Best quality, latency < 2000ms acceptable

**Configuration:**
```vim
let g:llama_config = {
    \ 'n_prefix': 512,
    \ 'n_suffix': 256,
    \ 'n_predict': 256,
    \ 't_max_predict_ms': 2000,
    \ 'ring_n_chunks': 64,
    \ 'ring_chunk_size': 128,
    \ 'max_cache_keys': 500,
    \ }
```

**Server:**
```bash
llama-server --fim-qwen-7b-default --batch-size 4096 --ubatch-size 512 --ctx-size 0 --cache-reuse 1024
```

Sources: [autoload/llama.vim:65-96](), [README.md:142-146]()

### Use Case 3: Large Codebase Navigation

**Goal:** Maximize context from multiple files

**Configuration:**
```vim
let g:llama_config = {
    \ 'ring_n_chunks': 64,
    \ 'ring_chunk_size': 64,
    \ 'ring_scope': 2048,
    \ 'ring_update_ms': 500,
    \ 'n_prefix': 256,
    \ 'n_suffix': 128,
    \ }
```

**Server:**
```bash
llama-server --fim-qwen-7b-default --batch-size 2048 --ctx-size 65536 --cache-reuse 512
```

**Why this works:**
- Large ring buffer captures context from many files
- Wide ring scope gathers distant context
- Fast update interval keeps context fresh
- Server has large context window for complete history

Sources: [autoload/llama.vim:81-84](), [autoload/llama.vim:328-336]()

### Use Case 4: Limited Hardware

**Goal:** Usable performance on 8GB VRAM laptop

**Configuration:**
```vim
let g:llama_config = {
    \ 'n_prefix': 128,
    \ 'n_suffix': 32,
    \ 'n_predict': 64,
    \ 't_max_predict_ms': 1000,
    \ 'ring_n_chunks': 4,
    \ 'ring_chunk_size': 32,
    \ 'max_cache_keys': 100,
    \ 'auto_fim': v:false,  " Manual trigger only
    \ }
```

**Server:**
```bash
llama-server --fim-qwen-1.5b-default --batch-size 512 --ubatch-size 128 --ctx-size 8192 --cache-reuse 256
```

Sources: [README.md:154-158](), [autoload/llama.vim:65-96]()

---

## Performance Tuning Workflow

**Iterative Optimization Process:**

```mermaid
graph TD
    Start["Baseline<br/>Default config"]
    
    Measure["Monitor inline info<br/>for 10-20 completions"]
    
    Analyze["Identify bottleneck:<br/>- Prompt time?<br/>- Generation time?<br/>- Cache hit rate?<br/>- Context truncation?"]
    
    Tune1["Tune Client<br/>n_prefix/suffix<br/>ring buffer<br/>cache size"]
    
    Tune2["Tune Server<br/>batch-size<br/>cache-reuse<br/>ctx-size"]
    
    Test["Test changes<br/>Compare metrics"]
    
    Decision{"Performance<br/>acceptable?"}
    
    Done["Done"]
    
    Start --> Measure
    Measure --> Analyze
    Analyze --> Tune1
    Analyze --> Tune2
    Tune1 --> Test
    Tune2 --> Test
    Test --> Decision
    Decision -->|"No"| Measure
    Decision -->|"Yes"| Done
```

**Performance Tuning Workflow**

**Key Metrics to Track:**

1. **Latency:** Time from cursor move to suggestion display
2. **Cache Hit Rate:** `C:` should grow steadily, not constantly at max
3. **Context Utilization:** `c:` should be high relative to `p:`
4. **Ring Buffer Health:** `r:` should grow to max, `q:` should be low

Sources: [autoload/llama.vim:1160-1168]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autoload/llama.vim](autoload/llama.vim)
- [autoload/llama_debug.vim](autoload/llama_debug.vim)
- [doc/llama.txt](doc/llama.txt)

</details>



This page provides solutions to common issues you might encounter when using the llama.vim plugin. It covers connection problems, configuration issues, performance optimization, and other challenges to help you get the most out of your local LLM-assisted text completion experience.

For information about optimizing llama.vim's performance, see [Performance Optimization](#6.1).

## Table of Common Issues

| Issue | Possible Causes | Quick Solution |
|-------|----------------|----------------|
| No completions appearing | Server not running, incorrect endpoint, model issues | Check server status, verify endpoint configuration |
| Slow completions | Insufficient hardware resources, suboptimal settings | Adjust model size, modify context settings |
| Plugin not loading | Installation issues, missing dependencies | Verify installation, check prerequisites |
| Incorrect or irrelevant completions | Model compatibility issues, insufficient context | Use FIM-compatible model, adjust context settings |
| High memory usage | Large model, excessive context settings | Use smaller model, reduce context parameters |
| Keybinding conflicts | Conflicts with other plugins or mappings | Reconfigure keymaps in g:llama_config |

## 1. Server Connection Issues

The most common issue with llama.vim is failure to connect to the llama.cpp server. Here's how to diagnose and fix these problems:

### Troubleshooting Server Connectivity

```mermaid
flowchart TD
    start["Start Troubleshooting"]
    check_server["Check Server Status"]
    start --> check_server
    
    check_server -->|"Not running"| start_server["Start llama.cpp server"]
    check_server -->|"Running"| check_endpoint["Check endpoint configuration"]
    
    check_endpoint -->|"Incorrect"| fix_endpoint["Update g:llama_config.endpoint"]
    check_endpoint -->|"Correct"| test_curl["Test with curl command"]
    
    test_curl -->|"Success"| check_plugin["Check plugin configuration"]
    test_curl -->|"Failure"| check_firewall["Check firewall/permissions"]
    
    check_firewall --> resolve_firewall["Allow connections"]
    resolve_firewall --> test_curl
    
    check_plugin --> verify_commands["Verify plugin commands work"]
    verify_commands -->|"Working"| check_model["Check model compatibility"]
    verify_commands -->|"Not working"| reinstall["Reinstall or update plugin"]
```

### How to Check Server Status

1. Verify the server is running:
   ```bash
   ps aux | grep llama-server
   ```

2. Test direct connection using curl:
   ```bash
   curl -X POST http://127.0.0.1:8012/completion -d '{"prompt": "Hello"}'
   ```

3. Verify endpoint configuration in your `.vimrc` or `init.vim`:
   ```vim
   let g:llama_config.endpoint = 'http://127.0.0.1:8012/infill'
   ```

Sources: [README.md:94-96](), [doc/llama.txt:87-89]()

## 2. Model Compatibility Issues

llama.vim requires FIM-compatible models to function properly.

### Signs of Model Incompatibility

- Completions don't appear even when server is working
- Irrelevant or nonsensical completions
- Error messages about "incomplete" or "invalid" responses

### Recommended FIM-Compatible Models

```mermaid
flowchart TB
    subgraph "FIM-Compatible Models"
        qwen7b["Qwen2.5-Coder 7B"]
        qwen3b["Qwen2.5-Coder 3B"]
        qwen15b["Qwen2.5-Coder 1.5B"]
    end
    
    subgraph "VRAM Requirements"
        vram16gb[">16GB VRAM"]
        vram8gb["8-16GB VRAM"]
        vram4gb["<8GB VRAM"]
    end
    
    vram16gb --> qwen7b
    vram8gb --> qwen3b
    vram4gb --> qwen15b
    
    subgraph "Server Commands"
        cmd7b["llama-server --fim-qwen-7b-default"]
        cmd3b["llama-server --fim-qwen-3b-default"]
        cmd15b["llama-server --fim-qwen-1.5b-default"]
    end
    
    qwen7b --> cmd7b
    qwen3b --> cmd3b
    qwen15b --> cmd15b
```

To resolve model compatibility issues:
1. Ensure you're using a FIM-compatible model from the [recommended collection](https://huggingface.co/collections/ggml-org/llamavim-6720fece33898ac10544ecf9)
2. Use the appropriate server command for your hardware
3. Verify your model is properly loaded by checking the server output

Sources: [README.md:111-127](), [README.md:132-133]()

## 3. Configuration Issues

Many issues stem from incorrect plugin configuration.

### Common Configuration Problems and Fixes

| Configuration Issue | Symptom | Fix |
|---------------------|---------|-----|
| Incorrect endpoint | No completions | Set `g:llama_config.endpoint` to match server address |
| Invalid token limits | Truncated completions | Adjust `n_predict`, `n_prefix`, `n_suffix` values |
| Disabled auto-completion | Manual trigger only | Set `auto_fim` to `v:true` |
| Excessive context | Slow performance | Reduce `n_prefix`, `n_suffix`, `ring_n_chunks` |
| Keymap conflicts | Shortcuts don't work | Change keymap settings to avoid conflicts |

### Diagnostic Steps for Configuration Issues

```mermaid
flowchart TD
    start["Configuration Issue Detected"]
    check_settings["Check Current Settings"]
    
    start --> check_settings
    
    check_settings --> verify_endpoint["Verify endpoint setting"]
    check_settings --> verify_auto["Check auto_fim setting"]
    check_settings --> verify_context["Check context settings"]
    check_settings --> verify_keymaps["Verify keymaps"]
    
    verify_endpoint -->|"Issue"| fix_endpoint["Update endpoint"]
    verify_auto -->|"Issue"| fix_auto["Enable auto_fim if needed"]
    verify_context -->|"Issue"| fix_context["Adjust context parameters"]
    verify_keymaps -->|"Issue"| fix_keymaps["Reconfigure keymaps"]
    
    fix_endpoint --> test["Test functionality"]
    fix_auto --> test
    fix_context --> test
    fix_keymaps --> test
    
    test -->|"Problem persists"| reset["Reset to defaults"]
    test -->|"Fixed"| end["Problem Resolved"]
    
    reset --> test
```

To reset to default configuration:
```vim
unlet g:llama_config
runtime plugin/llama.vim
```

Sources: [doc/llama.txt:84-107](), [doc/llama.txt:163-175]()

## 4. Performance Issues

Performance problems are common, especially on lower-end hardware.

### Common Performance Issues and Solutions

| Issue | Symptoms | Solutions |
|-------|----------|-----------|
| Slow completions | High latency, interface lag | Use smaller model, reduce context size |
| High memory usage | System slowdowns, swap usage | Reduce `ctx-size`, use smaller model |
| High CPU/GPU utilization | System overheating, fan noise | Lower `batch-size`, `ubatch-size` |
| Long prompt processing | Delayed completion start | Reduce `n_prefix`, `n_suffix` |
| Inconsistent performance | Varying completion times | Adjust `t_max_prompt_ms`, `t_max_predict_ms` |

### Performance Optimization Steps

```mermaid
flowchart TD
    start["Performance Issue"]
    identify["Identify Bottleneck"]
    
    start --> identify
    
    identify -->|"VRAM Limited"| vram_fix["Use smaller model/Reduce quantization"]
    identify -->|"CPU Limited"| cpu_fix["Reduce batch sizes/context"]
    identify -->|"Response Time"| time_fix["Adjust time parameters"]
    
    vram_fix --> model_choice["Choose appropriate model size:
    - <8GB: Qwen 1.5B
    - 8-16GB: Qwen 3B
    - >16GB: Qwen 7B"]
    
    cpu_fix --> batch_settings["Adjust server parameters:
    - Reduce --batch-size
    - Reduce --ubatch-size
    - Enable --cache-reuse"]
    
    time_fix --> time_settings["Modify plugin settings:
    - Adjust t_max_prompt_ms
    - Adjust t_max_predict_ms"]
    
    model_choice --> test["Test and measure"]
    batch_settings --> test
    time_settings --> test
    
    test -->|"Improved"| done["Issue Resolved"]
    test -->|"Not improved"| identify
```

For server-side performance optimization, consider these llama-server command parameters:
- `--batch-size`: Controls context processing batch size (512-model max)
- `--ubatch-size`: Controls micro-batch size (64-2048)
- `--ctx-size`: Maximum context size (0 for model default)
- `--cache-reuse`: Enables context reuse (set to 256 for best results)

For plugin-side performance optimization, consider:
- Reducing `n_prefix` and `n_suffix` values
- Lowering `ring_n_chunks` and `ring_chunk_size`
- Increasing `t_max_predict_ms` if needed

Sources: [doc/llama.txt:54-76](), [doc/llama.txt:120-126]()

## 5. Memory and VRAM Limitations

Memory constraints are a common issue when using large language models.

### Memory/VRAM Usage Profile

```mermaid
graph TD
    subgraph "Memory Usage Components"
        model["Model Weight Storage"]
        kv_cache["KV Cache"]
        context["Context Processing"]
        system["System Overhead"]
    end
    
    subgraph "Configuration Parameters"
        model_size["Model Size"]
        ctx_size["--ctx-size"]
        batch["--batch-size"]
        cache_reuse["--cache-reuse"]
        n_prefix["n_prefix"]
        n_suffix["n_suffix"]
        ring["ring_n_chunks/ring_chunk_size"]
    end
    
    model_size --> model
    ctx_size --> kv_cache
    batch --> context
    n_prefix --> context
    n_suffix --> context
    ring --> context
    cache_reuse --> kv_cache
```

### Memory Optimization Recommendations

For devices with limited memory:

1. Use a smaller model (Qwen 1.5B for <8GB VRAM)
2. Reduce `--ctx-size` parameter when starting server
3. Lower `n_prefix` and `n_suffix` in plugin configuration
4. Reduce `ring_n_chunks` and `ring_chunk_size`
5. Consider using 4-bit quantized models (`Q4_K_M` or `Q4_0`)

To estimate if you'll run out of memory:
- Model size: Base size of the loaded model
- KV Cache: Approximately `2 * ctx_size * model_hidden_size` (in bytes)
- Context: Additional temporary memory for processing

Sources: [README.md:110-127](), [doc/llama.txt:68-70]()

## 6. Integration Issues

Problems with Vim/Neovim integration are another common source of issues.

### Plugin Initialization Troubleshooting

```mermaid
flowchart TD
    start["Plugin Integration Issue"]
    check_ver["Check Vim/Neovim Version"]
    
    start --> check_ver
    
    check_ver -->|"Incompatible"| ver_fix["Update to Vim 9.1+ or Neovim"]
    check_ver -->|"Compatible"| check_install["Verify Installation"]
    
    check_install -->|"Incorrect"| reinstall["Reinstall plugin"]
    check_install -->|"Correct"| check_deps["Check Dependencies"]
    
    check_deps -->|"Missing"| install_deps["Install curl"]
    check_deps -->|"Present"| check_conf["Check plugin loaded"]
    
    check_conf -->|"Not loaded"| fix_load["Fix plugin loading"]
    check_conf -->|"Loaded"| check_cmd["Test :LlamaToggle command"]
    
    check_cmd -->|"Works"| check_server["Check server connection"]
    check_cmd -->|"Fails"| check_path["Check plugin path"]
    
    check_path --> reinstall
    
    check_server -->|"Works"| fixed["Issue Resolved"]
    check_server -->|"Fails"| server_issue["Server Connection Issue"]
```

To verify proper integration:

1. Check version compatibility:
   - Vim 9.1+ or Neovim required

2. Verify plugin is loaded:
   ```vim
   :scriptnames | grep llama
   ```

3. Test plugin commands:
   ```vim
   :LlamaToggle
   :LlamaEnable
   ```

4. Check for error messages:
   ```vim
   :messages
   ```

Sources: [doc/llama.txt:8-13](), [README.md:25-50]()

## 7. Error Messages and Debugging

Understanding error messages can help diagnose issues quickly.

### Common Error Messages and Solutions

| Error Message | Likely Cause | Solution |
|---------------|--------------|----------|
| `Failed to connect to server` | Server not running or wrong endpoint | Start server or check endpoint configuration |
| `curl: (7) Failed to connect` | Connection error | Verify server is running and accessible |
| `No response from server` | Server timeout or crash | Check server logs, restart server |
| `Invalid response format` | Model compatibility issue | Use FIM-compatible model |
| `Error loading plugin` | Installation issue | Reinstall plugin |
| `keymap_trigger already mapped` | Keymap conflict | Change keymap configuration |

### Basic Debugging Process

For persistent issues, follow these debugging steps:

1. Check server logs (usually in terminal where server is running)
2. Test server with curl directly:
   ```bash
   curl -X POST http://127.0.0.1:8012/infill -d '{"prefix":"test","suffix":"test"}'
   ```
3. Enable more verbose plugin information:
   ```vim
   let g:llama_config.show_info = 2
   ```
4. Test with minimal Vim/Neovim configuration:
   ```bash
   vim -u NONE -N +":set rtp+=~/.vim/bundle/llama.vim" +":runtime plugin/llama.vim"
   ```

Sources: [README.md:93-96](), [doc/llama.txt:126-128]()

## 8. Common Workflow Fixes

```mermaid
flowchart TD
    start["Start Troubleshooting Workflow"]
    server_check["Is llama.cpp Server Running?"]
    
    start --> server_check
    
    server_check -->|"No"| start_server["Start server with appropriate FIM model"]
    server_check -->|"Yes"| plugin_check["Is plugin loaded?"]
    
    start_server --> plugin_check
    
    plugin_check -->|"No"| fix_plugin["Install/Fix plugin loading"]
    plugin_check -->|"Yes"| feature_check["Are completions appearing?"]
    
    fix_plugin --> feature_check
    
    feature_check -->|"No"| conn_check["Check server connection"]
    feature_check -->|"Yes but slow"| perf_check["Optimize performance settings"]
    feature_check -->|"Yes but irrelevant"| model_check["Check model compatibility"]
    
    conn_check --> endpoint_fix["Verify endpoint configuration"]
    perf_check --> perf_fix["Adjust server and plugin parameters"]
    model_check --> model_fix["Use recommended FIM model"]
    
    endpoint_fix --> test["Test with manual trigger"]
    perf_fix --> test
    model_fix --> test
    
    test -->|"Problem persists"| start
    test -->|"Fixed"| done["Problem Resolved"]
```

This flowchart outlines a systematic approach to diagnosing and fixing issues with llama.vim.

Sources: [README.md:25-127](), [doc/llama.txt:1-212]()

## Summary

Most issues with llama.vim fall into one of these categories:
1. Server connection problems
2. Model compatibility issues
3. Configuration mismatches
4. Performance limitations
5. Integration challenges

By systematically checking each component, you can identify and resolve most issues. If you encounter persistent problems not covered in this guide, consider:

1. Checking the [GitHub repository](https://github.com/ggml-org/llama.vim) for recent issues
2. Updating both llama.vim and llama.cpp to the latest versions
3. Testing with recommended models and default configurations
4. Filing a detailed bug report with steps to reproduce

Sources: [README.md:155-161](), [doc/llama.txt:206-210]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [autoload/llama.vim](autoload/llama.vim)
- [plugin/llama.vim](plugin/llama.vim)

</details>



This document provides technical guidance for developers who want to contribute to llama.vim. It covers codebase organization, coding conventions, feature development patterns, and contribution workflows.

For architectural details, see [Plugin Architecture](#5). For user-facing configuration reference, see [Configuration Options](#4.2). For public API documentation, see [API Reference](#8).

---

## Codebase Organization

### Repository Structure

```mermaid
graph TD
    root["Repository Root"]
    
    root --> plugin["plugin/"]
    root --> autoload["autoload/"]
    root --> doc["doc/"]
    root --> license["LICENSE"]
    root --> readme["README.md"]
    
    plugin --> plugin_llama["llama.vim<br/>Entry point"]
    
    autoload --> autoload_llama["llama.vim<br/>Core logic"]
    autoload --> autoload_debug["llama_debug.vim<br/>Debug system"]
    
    doc --> doc_llama["llama.txt<br/>Vim help docs"]
    doc --> doc_tags["tags<br/>Help index"]
    
    style autoload_llama fill:#f9f9f9
    style plugin_llama fill:#f9f9f9
```

**Sources:** [plugin/llama.vim:1-2](), [autoload/llama.vim:1-1809](), [LICENSE:1-22]()

### File Responsibilities

| File | Purpose | Key Responsibilities |
|------|---------|---------------------|
| `plugin/llama.vim` | Bootstrap | Calls `llama#init()` when plugin loads |
| `autoload/llama.vim` | Core implementation | FIM, instruction mode, ring buffer, cache, server communication |
| `autoload/llama_debug.vim` | Debug subsystem | Log buffer management, debug pane lifecycle |
| `doc/llama.txt` | User documentation | Help text accessible via `:help llama` |
| `doc/tags` | Help indexing | Tag file for Vim help navigation |

The plugin follows Vim's autoload pattern: `plugin/llama.vim` loads immediately, while `autoload/llama.vim` loads on-demand when functions in the `llama#` namespace are called.

**Sources:** [plugin/llama.vim:1-2](), [autoload/llama.vim:259-310]()

---

## Core Subsystems and Entry Points

```mermaid
graph TB
    subgraph "Entry Points"
        init["llama#init()<br/>line 259"]
        setup["llama#setup()<br/>line 248"]
        enable["llama#enable()<br/>line 339"]
        disable["llama#disable()<br/>line 187"]
    end
    
    subgraph "FIM Subsystem"
        fim["llama#fim()<br/>line 688"]
        fim_inline["llama#fim_inline()<br/>line 669"]
        fim_ctx["s:fim_ctx_local()<br/>line 594"]
        fim_render["s:fim_render()<br/>line 1007"]
        fim_accept["llama#fim_accept()<br/>line 1238"]
        fim_hide["llama#fim_hide()<br/>line 1284"]
        fim_on_response["s:fim_on_response()<br/>line 881"]
    end
    
    subgraph "Instruction Subsystem"
        inst["llama#inst()<br/>line 1356"]
        inst_build["llama#inst_build()<br/>line 1319"]
        inst_send["llama#inst_send()<br/>line 1453"]
        inst_accept["llama#inst_accept()<br/>line 1711"]
        inst_cancel["llama#inst_cancel()<br/>line 1729"]
        inst_rerun["llama#inst_rerun()<br/>line 1740"]
        inst_continue["llama#inst_continue()<br/>line 1762"]
        inst_on_response["s:inst_on_response()<br/>line 1594"]
    end
    
    subgraph "Ring Buffer & Cache"
        pick_chunk["s:pick_chunk()<br/>line 416"]
        ring_update["s:ring_update()<br/>line 514"]
        ring_get_extra["s:ring_get_extra()<br/>line 498"]
        cache_get["s:cache_get()<br/>line 155"]
        cache_insert["s:cache_insert()<br/>line 135"]
    end
    
    subgraph "Debug Functions"
        debug_log["llama#debug_log()<br/>line 1795"]
        debug_toggle["llama#debug_toggle()<br/>line 1799"]
    end
    
    init --> setup
    setup --> enable
    enable --> fim
    enable --> inst
    
    fim --> fim_ctx
    fim --> cache_get
    fim --> fim_render
    fim_render --> fim_accept
    
    inst --> inst_build
    inst --> inst_send
    inst_send --> inst_on_response
    
    pick_chunk --> ring_update
    ring_update --> ring_get_extra
    ring_get_extra --> fim
    ring_get_extra --> inst_build
    
    fim --> cache_insert
    cache_get --> fim
```

This diagram maps function names to their line numbers in `autoload/llama.vim`. Use these as jump points when navigating the codebase.

**Sources:** [autoload/llama.vim:259-310](), [autoload/llama.vim:688-878](), [autoload/llama.vim:1356-1789]()

---

## VimL Coding Conventions

### Function Naming and Scoping

The codebase uses strict scoping conventions:

| Prefix | Scope | Example | Usage |
|--------|-------|---------|-------|
| `llama#` | Public autoload | `llama#fim()` | User-callable, exposed API |
| `s:` | Script-local private | `s:fim_ctx_local()` | Internal implementation |
| None | Global | `g:llama_config` | Cross-script variables |

**Example from codebase:**

```vim
" Public API - can be called from anywhere
function! llama#fim(pos_x, pos_y, is_auto, prev, use_cache) abort
    " ...
endfunction

" Private helper - only within this script
function! s:fim_ctx_local(pos_x, pos_y, prev)
    " ...
endfunction

" Global configuration
let g:llama_config = extendnew(s:default_config, llama_config, 'force')
```

**Sources:** [autoload/llama.vim:688-878](), [autoload/llama.vim:594-666](), [autoload/llama.vim:125-126]()

### Variable Scoping Best Practices

```mermaid
graph LR
    subgraph "Scope Hierarchy"
        g["g:variable<br/>Global scope<br/>Cross-file sharing"]
        s["s:variable<br/>Script scope<br/>File-private state"]
        l["l:variable<br/>Local scope<br/>Function-private"]
        a["a:parameter<br/>Argument scope<br/>Function parameters"]
    end
    
    g --> |"Used for"| g_use["Configuration<br/>g:llama_config<br/>g:cache_data"]
    s --> |"Used for"| s_use["Plugin state<br/>s:llama_enabled<br/>s:ring_chunks"]
    l --> |"Used for"| l_use["Temporary values<br/>l:prefix<br/>l:response"]
    a --> |"Used for"| a_use["Function inputs<br/>a:pos_x<br/>a:inst"]
```

**Important:** Always declare local variables with `let l:` prefix to avoid polluting outer scopes. The codebase consistently uses explicit scoping.

**Sources:** [autoload/llama.vim:127-133](), [autoload/llama.vim:271-287]()

### Async Job Handling Pattern

llama.vim must support both Neovim and classic Vim, which have different async APIs. The codebase abstracts this:

```vim
" Feature detection at init
let s:ghost_text_nvim = exists('*nvim_buf_get_mark')
let s:ghost_text_vim = has('textprop')

" Branching execution pattern
if s:ghost_text_nvim
    " Neovim job API
    let jobid = jobstart(l:curl_command, {
        \ 'on_stdout': function('s:fim_on_response', [l:hashes]),
        \ 'on_exit':   function('s:fim_on_exit'),
        \ 'stdout_buffered': v:true
        \ })
    call chansend(jobid, l:request_json)
    call chanclose(jobid, 'stdin')
elseif s:ghost_text_vim
    " Vim job API
    let jobid = job_start(l:curl_command, {
        \ 'out_cb':  function('s:fim_on_response', [l:hashes]),
        \ 'exit_cb': function('s:fim_on_exit')
        \ })
    let channel = job_getchannel(jobid)
    call ch_sendraw(channel, l:request_json)
    call ch_close_in(channel)
endif
```

**Pattern to follow when adding async operations:**

1. Detect capabilities at initialization: `exists('*nvim_func')` or `has('feature')`
2. Store in script-scoped boolean: `s:supports_feature`
3. Branch at execution time with `if/elseif`
4. Keep API surface identical across branches

**Sources:** [autoload/llama.vim:289-305](), [autoload/llama.vim:842-859](), [autoload/llama.vim:1487-1504]()

### Configuration Merging Pattern

Configuration follows a three-layer merge:

```mermaid
graph LR
    defaults["s:default_config<br/>line 65-96<br/>Built-in defaults"]
    user_input["User g:llama_config<br/>From .vimrc"]
    deprecated["Deprecated key renames<br/>line 101-123"]
    
    final["Final g:llama_config<br/>line 125"]
    
    defaults --> merge["extendnew()<br/>'force' mode"]
    user_input --> deprecated
    deprecated --> merge
    merge --> final
```

When adding new configuration parameters:

1. Add default value to `s:default_config` dictionary [autoload/llama.vim:65-96]()
2. Document in header comments [autoload/llama.vim:16-64]()
3. If renaming an old parameter, add entry to `s:renames` [autoload/llama.vim:101-123]()
4. Access via `g:llama_config.parameter_name` in code

**Example of adding a new parameter:**

```vim
" In s:default_config
let s:default_config = {
    \ 'my_new_feature_enabled': v:true,
    \ 'my_new_timeout_ms': 5000,
    \ }

" Access in code
if g:llama_config.my_new_feature_enabled
    " ...
endif
```

**Sources:** [autoload/llama.vim:65-126]()

---

## Adding New Features

### Extending FIM Completion

**Scenario:** Add a new sampling parameter to FIM requests.

**Steps:**

1. **Add configuration parameter** in `s:default_config`:
   ```vim
   let s:default_config = {
       \ 'fim_temperature': 0.7,
       \ }
   ```

2. **Include in request payload** [autoload/llama.vim:783-812]():
   ```vim
   let l:request = {
       \ 'temperature': g:llama_config.fim_temperature,
       \ }
   ```

3. **Test with different values** in your `.vimrc`:
   ```vim
   let g:llama_config = {
       \ 'fim_temperature': 0.9,
       \ }
   ```

**Key files to modify:**
- Configuration: [autoload/llama.vim:65-96]()
- Request building: [autoload/llama.vim:783-812]()

**Sources:** [autoload/llama.vim:65-96](), [autoload/llama.vim:783-812]()

### Adding New Instruction Actions

**Scenario:** Add a "refine" action that modifies the current instruction result.

**Implementation pattern:**

```mermaid
graph TB
    user["User invokes action<br/>:LlamaInstRefine or keymap"]
    find_req["Loop through s:inst_reqs<br/>Find active request at cursor"]
    check_status["Check req.status == 'ready'"]
    prompt["Prompt for refinement"]
    modify_messages["Modify req.inst_prev messages"]
    reset_state["Reset req.result and req.n_gen"]
    send["Call llama#inst_send()"]
    
    user --> find_req
    find_req --> check_status
    check_status --> |"If ready"| prompt
    prompt --> modify_messages
    modify_messages --> reset_state
    reset_state --> send
    check_status --> |"If not ready"| abort["Do nothing or fallback"]
```

**Code template:**

```vim
function! llama#inst_refine()
    let l:lnum = line('.')
    for l:req in values(s:inst_reqs)
        call llama#inst_update_pos(l:req)
        
        if l:req.status == 'ready' && l:lnum >= l:req.range[0] && l:lnum <= l:req.range[1]
            let l:refinement = input('Refine with: ')
            if empty(l:refinement)
                return
            endif
            
            " Add refinement as a new user message
            call add(l:req.inst_prev, {'role': 'user', 'content': 'Refine: ' . l:refinement})
            
            let l:req.result = ''
            let l:req.status = 'proc'
            let l:req.n_gen = 0
            
            call s:inst_update(l:req.id, 'proc')
            call llama#inst_send(l:req.id, l:req.inst_prev)
            return
        endif
    endfor
endfunction
```

**Register command and keymap:**

```vim
" In llama#setup()
command! LlamaInstRefine call llama#inst_refine()

" In llama#enable()
if g:llama_config.keymap_inst_refine != ''
    exe "nnoremap <silent> " .. g:llama_config.keymap_inst_refine .. " :call llama#inst_refine()<CR>"
endif
```

**Reference existing actions:** [autoload/llama.vim:1711-1789]()

**Sources:** [autoload/llama.vim:1711-1789](), [autoload/llama.vim:1762-1789]()

### Adding Cache Strategies

The current cache uses SHA-256 hashes of context. To add a new cache strategy:

**Current implementation:** [autoload/llama.vim:738-759]()

```vim
" Multi-hash generation for scroll tolerance
let l:hashes = []
call add(l:hashes, sha256(l:prefix . l:middle . 'Î' . l:suffix))

let l:prefix_trim = l:prefix
for i in range(3)
    let l:prefix_trim = substitute(l:prefix_trim, '^[^\n]*\n', '', '')
    if empty(l:prefix_trim)
        break
    endif
    call add(l:hashes, sha256(l:prefix_trim . l:middle . 'Î' . l:suffix))
endfor
```

**To add semantic similarity caching:**

1. Create helper function for similarity computation:
   ```vim
   function! s:compute_semantic_hash(prefix, middle, suffix)
       " Extract key tokens
       let l:tokens = split(a:prefix . a:middle . a:suffix, '\W\+')
       " Sort and join
       return sha256(join(sort(l:tokens), '|'))
   endfunction
   ```

2. Generate additional hash:
   ```vim
   call add(l:hashes, s:compute_semantic_hash(l:prefix, l:middle, l:suffix))
   ```

3. Test cache hit rates with debug logging

**Sources:** [autoload/llama.vim:738-759](), [autoload/llama.vim:155-165]()

---

## Ring Buffer Customization

The ring buffer system is modular. To add a new chunk collection trigger:

**Existing triggers:** [autoload/llama.vim:327-336]()

```vim
" Gather chunks upon yanking
autocmd TextYankPost * if v:event.operator ==# 'y' | call s:pick_chunk(v:event.regcontents, v:false, v:true) | endif

" Gather chunks upon entering/leaving a buffer
autocmd BufEnter * call timer_start(100, {-> s:pick_chunk(getline(...), v:true, v:true)})

" Gather chunk upon saving the file
autocmd BufWritePost * call s:pick_chunk(getline(...), v:true, v:true)
```

**To add a new trigger (e.g., on search):**

```vim
" In llama#setup_autocmds()
autocmd CmdlineLeave /,\? call s:pick_chunk_from_search()

function! s:pick_chunk_from_search()
    let l:pattern = @/
    let l:matches = []
    " Search buffer for pattern matches
    " Collect surrounding context
    " Call s:pick_chunk(l:context, v:true, v:true)
endfunction
```

**Sources:** [autoload/llama.vim:312-337](), [autoload/llama.vim:416-496]()

---

## Testing and Debugging

### Debug System Usage

Enable debug logging to inspect plugin behavior:

```vim
" Toggle debug pane
<leader>lld

" Or programmatically
:call llama#debug_toggle()

" Clear debug logs
:LlamaDebugClear
```

**Key debug functions:**

| Function | Purpose |
|----------|---------|
| `llama#debug_log(msg, detail)` | Log message with optional detail |
| `llama#debug_toggle()` | Show/hide debug pane |
| `llama#debug_clear()` | Clear log buffer |

**Adding debug statements in your code:**

```vim
call llama#debug_log('Feature X triggered', 'Detail: ' . l:some_variable)
```

Debug logs are flushed asynchronously to avoid blocking the main thread. See [autoload/llama_debug.vim]() for implementation.

**Sources:** [autoload/llama.vim:1795-1809]()

### Manual Testing Checklist

When adding features, test these scenarios:

**FIM Mode:**
- [ ] Trigger on cursor movement (auto_fim enabled)
- [ ] Manual trigger with keymap
- [ ] Accept full suggestion
- [ ] Accept line suggestion
- [ ] Accept word suggestion
- [ ] Hide suggestion on cursor move
- [ ] Cache hit on repeated context
- [ ] Cache miss and server request

**Instruction Mode:**
- [ ] Select text and trigger instruction
- [ ] View processing state
- [ ] View generating state with token count
- [ ] Accept result with Tab
- [ ] Cancel with Esc
- [ ] Rerun instruction
- [ ] Continue conversation

**Edge Cases:**
- [ ] Empty buffer
- [ ] Very large file (>10000 lines)
- [ ] Binary file (should not trigger)
- [ ] Readonly buffer
- [ ] Split windows with different buffers
- [ ] Server timeout / connection error

### Testing Configuration Changes

Test configuration override behavior:

```vim
" Test default behavior
unlet! g:llama_config
call llama#init()

" Test custom configuration
let g:llama_config = {'n_predict': 256}
call llama#init()

" Verify merge
echo g:llama_config.n_predict  " Should be 256
echo g:llama_config.n_prefix   " Should be 256 (default)
```

**Sources:** [autoload/llama.vim:65-126]()

---

## Cross-Version Compatibility

### Feature Detection Pattern

```vim
" Detect Neovim
let s:is_nvim = has('nvim')

" Detect specific features
let s:has_float = exists('*nvim_open_win')
let s:has_textprop = has('textprop')

" Check Vim version
if version < 901
    echom 'Warning: requires Vim 9.01+'
endif
```

### Compatibility Matrix

| Feature | Neovim | Vim 9.0+ | Vim 8.2 |
|---------|--------|----------|---------|
| Async jobs | `jobstart()` | `job_start()` | `job_start()` |
| Virtual text | `nvim_buf_set_extmark()` | `prop_add()` | Not supported |
| JSON | `json_encode()` | `json_encode()` | `json_encode()` |
| Channels | `chansend()` | `ch_sendraw()` | `ch_sendraw()` |

**When adding features requiring new APIs:**

1. Check feature availability with `has()` or `exists()`
2. Provide fallback or graceful degradation
3. Document minimum version in README
4. Add warning message if version too old

**Example:**

```vim
if !has('textprop') && !exists('*nvim_buf_set_extmark')
    echohl WarningMsg
    echo 'llama.vim: Virtual text not supported in this Vim version'
    echohl None
    return
endif
```

**Sources:** [autoload/llama.vim:289-305](), [autoload/llama.vim:292-296]()

---

## Contribution Workflow

### Before Starting Development

1. **Check existing issues** on GitHub for similar features/bugs
2. **Open discussion issue** for major features to align on approach
3. **Fork repository** and create feature branch
4. **Set up test environment:**
   ```bash
   # Clone your fork
   git clone https://github.com/your-username/llama.vim
   
   # Install in Vim
   # For Vim:
   mkdir -p ~/.vim/pack/plugins/start
   ln -s /path/to/llama.vim ~/.vim/pack/plugins/start/
   
   # For Neovim:
   mkdir -p ~/.local/share/nvim/site/pack/plugins/start
   ln -s /path/to/llama.vim ~/.local/share/nvim/site/pack/plugins/start/
   ```

### Code Style Guidelines

**Indentation:**
- Use 4 spaces (not tabs)
- Set in file header: `" vim: ts=4 sts=4 expandtab`

**Comments:**
- Use `"` for comments
- Document complex algorithms
- Add section headers with `" =====================================`

**Naming:**
- Functions: `snake_case`
- Variables: `snake_case` with scope prefix
- Constants: `UPPER_CASE` (rare in VimL)

**Example from codebase:** [autoload/llama.vim:1-11]()

```vim
" vim: ts=4 sts=4 expandtab
" colors (adjust to your liking)

" fim colors
highlight default llama_hl_fim_hint guifg=#ff772f ctermfg=202
```

### Commit Messages

Follow conventional commits format:

```
feat: add temperature control for FIM requests

- Add fim_temperature config parameter
- Include in request payload
- Update documentation

Closes #123
```

**Prefixes:**
- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation only
- `refactor:` Code restructuring
- `perf:` Performance improvement
- `test:` Adding tests
- `chore:` Maintenance tasks

### Pull Request Process

1. **Update documentation** if adding configuration or commands
2. **Test on both Vim and Neovim** if changing core functionality
3. **Add debug logging** for new code paths
4. **Keep PR focused** - one feature/fix per PR
5. **Describe testing** - what scenarios you tested

**PR template:**

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Documentation update

## Testing
- [ ] Tested on Neovim 0.9+
- [ ] Tested on Vim 9.0+
- [ ] Manual testing scenarios: ...

## Checklist
- [ ] Code follows style guidelines
- [ ] Added debug logging for new code
- [ ] Documentation updated
- [ ] Commit messages follow format
```

---

## Common Development Patterns

### Pattern: Adding a New Endpoint

To add support for a new llama.cpp endpoint:

```vim
" 1. Add to default config
let s:default_config = {
    \ 'endpoint_my_feature': 'http://127.0.0.1:8012/my-feature',
    \ }

" 2. Build request
let l:request = {'param': 'value'}

let l:curl_command = [
    \ "curl",
    \ "--silent",
    \ "--request", "POST",
    \ "--url", g:llama_config.endpoint_my_feature,
    \ "--header", "Content-Type: application/json",
    \ "--data", "@-",
    \ ]

" 3. Send async
if s:ghost_text_nvim
    let jobid = jobstart(l:curl_command, {
        \ 'on_stdout': function('s:my_feature_callback'),
        \ 'stdout_buffered': v:true
        \ })
    call chansend(jobid, json_encode(l:request))
    call chanclose(jobid, 'stdin')
elseif s:ghost_text_vim
    " Vim version...
endif

" 4. Handle response
function! s:my_feature_callback(job_id, data, event)
    let l:response = json_decode(join(a:data, "\n"))
    " Process response...
endfunction
```

**Sources:** [autoload/llama.vim:783-859]()

### Pattern: State Management

For features requiring persistent state across invocations:

```vim
" Script-scoped state dictionary
let s:my_feature_state = {
    \ 'active': v:false,
    \ 'data': {},
    \ 'last_update': 0,
    \ }

function! llama#my_feature_enable()
    let s:my_feature_state.active = v:true
    let s:my_feature_state.last_update = localtime()
endfunction

function! llama#my_feature_disable()
    let s:my_feature_state.active = v:false
    let s:my_feature_state.data = {}
endfunction
```

**Reference:** See `s:inst_reqs` dictionary for instruction state management [autoload/llama.vim:286-287]()

**Sources:** [autoload/llama.vim:271-287](), [autoload/llama.vim:1417-1431]()

---

## Architecture Decision Records

### Why VimL Instead of Lua?

While Neovim has excellent Lua support, the plugin uses VimL to maintain compatibility with classic Vim. This allows a single codebase to serve both editors.

**Trade-offs:**
- ✅ Single codebase for Vim and Neovim
- ✅ No external dependencies
- ❌ VimL is less ergonomic than Lua
- ❌ Slightly more verbose for async operations

### Why Client-Side Caching?

The LRU cache [autoload/llama.vim:135-165]() stores server responses locally rather than relying solely on llama.cpp's KV cache.

**Rationale:**
- Faster response for repeated contexts (no network roundtrip)
- Scroll tolerance via multi-hash strategy
- Reduces server load
- Enables offline review of cached suggestions

### Why Ring Buffer for Context?

The ring buffer [autoload/llama.vim:273-274]() collects context asynchronously rather than on-demand.

**Rationale:**
- Background processing doesn't block user typing
- Pre-warms server cache via `n_predict=0` requests
- Similarity filtering prevents redundant context
- FIFO eviction keeps context fresh

**Sources:** [autoload/llama.vim:514-585]()

---

## Advanced Topics

### Custom Chunk Selection Strategies

Override `s:pick_chunk()` behavior by wrapping it:

```vim
" Save original function
let s:original_pick_chunk = function('s:pick_chunk')

" Override with custom logic
function! s:pick_chunk(text, no_mod, do_evict)
    " Custom preprocessing
    let l:filtered_text = filter(copy(a:text), 'v:val !~# "^\\s*#"')
    
    " Call original
    return s:original_pick_chunk(l:filtered_text, a:no_mod, a:do_evict)
endfunction
```

### Extending Similarity Detection

Modify `s:chunk_sim()` [autoload/llama.vim:384-409]() for domain-specific similarity:

```vim
function! s:chunk_sim_custom(c0, c1)
    " Use Levenshtein distance instead of Jaccard
    let l:dist = levenshtein(join(a:c0, "\n"), join(a:c1, "\n"))
    return 1.0 - (float2nr(l:dist) / max([len(a:c0), len(a:c1)]))
endfunction
```

### Profiling Plugin Performance

```vim
" Enable profiling
:profile start profile.log
:profile func llama#*
:profile func s:*

" Use plugin normally
" ...

" Stop profiling
:profile stop

" Analyze profile.log for bottlenecks
```

**Sources:** [autoload/llama.vim:384-409]()

---

## Getting Help

- **GitHub Issues:** Bug reports and feature requests
- **GitHub Discussions:** Architecture questions and design decisions
- **Code Review:** Tag maintainers in PRs for feedback
- **Debug Logs:** Include debug pane output when reporting issues

---

## License

This project is MIT licensed. See [LICENSE]() for details.

**Sources:** [LICENSE:1-22]()

---

# Page: API Reference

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