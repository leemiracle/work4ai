<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.vim · page 6 Advanced Topics · fetched 2026-11-18 -->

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

