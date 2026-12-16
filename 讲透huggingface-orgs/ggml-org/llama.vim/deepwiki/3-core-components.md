<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.vim · page 3 Core Components · fetched 2026-11-18 -->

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

