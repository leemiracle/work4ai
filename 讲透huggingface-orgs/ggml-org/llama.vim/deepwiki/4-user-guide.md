<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.vim · page 4 User Guide · fetched 2026-11-18 -->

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

