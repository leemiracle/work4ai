<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.vim · page 2 Installation and Setup · fetched 2026-11-18 -->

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

