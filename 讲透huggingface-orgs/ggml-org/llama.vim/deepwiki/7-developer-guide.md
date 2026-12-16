<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.vim · page 7 Developer Guide · fetched 2026-11-18 -->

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

