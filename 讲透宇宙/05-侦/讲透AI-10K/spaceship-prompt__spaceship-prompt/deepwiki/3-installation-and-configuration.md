<!-- source: DeepWiki mcp.deepwiki.com · repo spaceship-prompt/spaceship-prompt · page 3 Installation and Configuration · fetched 2026-11-19 -->

# Installation and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/index.md](docs/index.md)

</details>



This page provides comprehensive information about installing and configuring Spaceship Prompt. It covers all the necessary requirements, various installation methods, and the configuration options available to customize your prompt according to your preferences. For more detailed information on creating custom sections or advanced usage, see [Creating Custom Sections](#5).

## Requirements

Before installing Spaceship Prompt, ensure you have the following prerequisites:

1. **Zsh** (v5.2 or newer) must be installed. Verify your Zsh version with:
   ```zsh
   echo $ZSH_VERSION # Should be 5.2 or higher
   ```

2. **Powerline Font** or **Nerd Font** must be installed and used in your terminal. [Fira Code](https://github.com/tonsky/FiraCode) is recommended. To check if your terminal supports Powerline fonts:
   ```zsh
   echo -e "\xee\x82\xa0" # Should display 
   ```

Sources: [README.md:92-102](), [docs/getting-started.md:5-16]()

## Installation Process Overview

The installation of Spaceship Prompt follows a general flow regardless of the chosen method. Understanding this flow helps troubleshoot potential issues.

### Installation Flow Diagram

```mermaid
flowchart TD
    A["User Installation"] --> B{"Installation Method"}
    B --> C["Homebrew"]
    B --> D["Manual/Git"]
    B --> E["Plugin Manager"]
    B --> F["npm"]
    
    C --> G["Source in .zshrc"]
    D --> G
    E --> H["Set as Theme"]
    F --> G
    
    G --> I["Load spaceship.zsh"]
    H --> I
    
    I --> J["Load Default Configuration"]
    J --> K{"User Config Exists?"}
    K -->|"Yes"| L["Load User Configuration"]
    K -->|"No"| M["Use Defaults"]
    
    L --> N["Initialize Prompt"]
    M --> N
    
    N --> O["Register Zsh Hooks"]
    O --> P["Render Prompt"]
```

Sources: [README.md:104-277](), [docs/getting-started.md:18-184]()

## Installation Methods

Spaceship can be installed through various methods. Choose the one that best fits your workflow.

### Homebrew Installation

For macOS and Linux users with Homebrew:

```zsh
brew install spaceship
```

Then add to your `.zshrc`:

```zsh
echo "source $(brew --prefix)/opt/spaceship/spaceship.zsh" >>! ~/.zshrc
```

Sources: [README.md:108-121](), [docs/getting-started.md:43-62]()

### Oh-My-Zsh Installation

For users of the Oh-My-Zsh framework:

```zsh
git clone https://github.com/spaceship-prompt/spaceship-prompt.git "$ZSH_CUSTOM/themes/spaceship-prompt" --depth=1
ln -s "$ZSH_CUSTOM/themes/spaceship-prompt/spaceship.zsh-theme" "$ZSH_CUSTOM/themes/spaceship.zsh-theme"
```

Then set `ZSH_THEME="spaceship"` in your `.zshrc`.

Sources: [README.md:124-138](), [docs/getting-started.md:64-78]()

### npm Installation

For users familiar with Node.js:

```zsh
npm install -g spaceship-prompt
```

This command will download Spaceship and prompt you to add it to your `.zshrc`.

Sources: [README.md:140-150](), [docs/getting-started.md:80-92]()

### Other Installation Methods

Spaceship supports numerous other installation methods, including:

| Method | Installation Command |
|--------|----------------------|
| prezto | Enable `contrib-prompt` module and set `zstyle ':prezto:module:prompt' theme 'spaceship'` |
| zim | Add `zmodule spaceship-prompt/spaceship-prompt --name spaceship --no-submodules` to `.zimrc` |
| antigen | Add `antigen theme spaceship-prompt/spaceship-prompt` to `.zshrc` |
| antibody | Add `antibody bundle spaceship-prompt/spaceship-prompt` to `.zshrc` |
| zinit | Add `zinit light spaceship-prompt/spaceship-prompt` to `.zshrc` |
| zgen | Add `zgen load spaceship-prompt/spaceship-prompt spaceship` to `.zshrc` |
| zplug | Add `zplug "spaceship-prompt/spaceship-prompt", use:spaceship.zsh, from:github, as:theme` to `.zshrc` |
| sheldon | Add to `plugins.toml` or run `sheldon add spaceship --github spaceship-prompt/spaceship-prompt` |

Sources: [README.md:151-235](), [docs/getting-started.md:93-166]()

### Arch Linux Installation

For Arch Linux users, install from AUR:

```zsh
yay -S spaceship-prompt
```

or manually:

```zsh
git clone https://aur.archlinux.org/spaceship-prompt.git
cd spaceship-prompt
makepkg -si
```

Sources: [README.md:238-255](), [docs/getting-started.md:168-184]()

### Manual Installation

If the above methods don't suit your needs:

```zsh
mkdir -p "$HOME/.zsh"
git clone --depth=1 https://github.com/spaceship-prompt/spaceship-prompt.git "$HOME/.zsh/spaceship"
```

Add this to your `.zshrc`:

```zsh
source "$HOME/.zsh/spaceship/spaceship.zsh"
```

Sources: [README.md:257-277](), [docs/getting-started.md:22-41]()

## Configuration System Architecture

After installation, understanding how the configuration system works is crucial for customizing your prompt.

### Configuration System Diagram

```mermaid
flowchart LR
    A["spaceship.zsh"] --> B["Default Configuration"]
    B --> C["User Configuration"]
    C --> D["Initialized Prompt"]
    
    subgraph "Configuration Sources"
      E["Environment Variables"]
      F["~/.zshrc"]
      G["~/.spaceshiprc.zsh"]
      H["Directory-specific .spaceshiprc.zsh"]
    end
    
    E --> C
    F --> C
    G --> C
    H --> C
    
    subgraph "Configuration Types"
      I["Order of Sections"]
      J["Section Options"]
      K["Appearance Options"]
      L["Async Options"]
    end
    
    C --> I
    C --> J
    C --> K
    C --> L
```

Sources: [README.md:279-284]()

## Configuration Options

Spaceship works well out of the box but provides extensive customization options.

### Prompt Order Configuration

You can customize which sections appear in your prompt and in what order by setting the `SPACESHIP_PROMPT_ORDER` and `SPACESHIP_RPROMPT_ORDER` variables in your configuration file.

Example:

```zsh
# Define order for prompt sections
SPACESHIP_PROMPT_ORDER=(
  user          # Username section
  dir           # Current directory section
  host          # Hostname section
  git           # Git section
  node          # Node.js section
  golang        # Go section
  rust          # Rust section
  docker        # Docker section
  venv          # virtualenv section
  exec_time     # Execution time
  line_sep      # Line break
  battery       # Battery level and status
  jobs          # Background jobs indicator
  exit_code     # Exit code section
  char          # Prompt character
)

# Define order for right prompt sections
SPACESHIP_RPROMPT_ORDER=(
  time          # Time stamps section
)
```

Sources: [README.md:279-284]()

### Section Configuration

Each section in Spaceship can be customized individually. Here's a table of common section configuration options:

| Option Type | Example | Description |
|-------------|---------|-------------|
| Prefix | `SPACESHIP_GIT_PREFIX="on "` | Text/symbol displayed before section |
| Suffix | `SPACESHIP_GIT_SUFFIX=" "` | Text/symbol displayed after section |
| Symbol | `SPACESHIP_GIT_SYMBOL="🚀 "` | Symbol displayed before value |
| Color | `SPACESHIP_GIT_COLOR="blue"` | Color of the section |
| Enabled/Disabled | `SPACESHIP_GIT_SHOW=true` | Whether to show/hide the section |
| Conditional Display | `SPACESHIP_GIT_SHOW=true` | Whether to show the section based on condition |

Sources: [README.md:279-284]()

## Global Appearance Configuration

Beyond section-specific settings, Spaceship provides global appearance configurations:

```zsh
# Overall prompt settings
SPACESHIP_PROMPT_ADD_NEWLINE=true      # Add newline before prompt
SPACESHIP_PROMPT_SEPARATE_LINE=true    # Separate prompt into two lines
SPACESHIP_PROMPT_FIRST_PREFIX_SHOW=false # Show prefix before first section
SPACESHIP_PROMPT_PREFIXES_SHOW=true    # Show prefixes before sections
SPACESHIP_PROMPT_SUFFIXES_SHOW=true    # Show suffixes after sections
SPACESHIP_PROMPT_DEFAULT_PREFIX="via "  # Default prefix for sections
SPACESHIP_PROMPT_DEFAULT_SUFFIX=" "    # Default suffix for sections
```

Sources: [README.md:279-284]()

## Asynchronous Rendering Configuration

One of Spaceship's key features is asynchronous rendering, which prevents slow operations from blocking your prompt:

```zsh
# Async settings
SPACESHIP_ASYNC_SYMBOL="⏳"           # Symbol to show during async refresh
SPACESHIP_ASYNC_SHOW=true             # Enable/disable async rendering
```

Sources: [README.md:279-284]()

## Configuration File Hierarchy

Spaceship loads configuration from multiple sources in the following order (later sources override earlier ones):

1. Default configuration in the Spaceship codebase
2. Global user configuration in `~/.zshrc`
3. Dedicated configuration file `~/.spaceshiprc.zsh`
4. Directory-specific `.spaceshiprc.zsh` files (for project-specific configurations)

This hierarchy allows for flexible configuration at different levels of specificity.

Sources: [README.md:279-284]()

## Troubleshooting Installation and Configuration

If you encounter issues during installation or configuration:

1. Verify you meet all requirements
2. Check for error messages in your terminal
3. Ensure your installation method was completed correctly
4. Verify your configuration syntax

If problems persist, consult the community through:
- [GitHub Issues](https://github.com/spaceship-prompt/spaceship-prompt/issues)
- [Discord Community](https://discord.gg/NTQWz8Dyt9)
- [GitHub Discussions](https://github.com/spaceship-prompt/spaceship-prompt/discussions/)

Sources: [README.md:311-318](), [docs/getting-started.md:201-207]()

## Next Steps

After successfully installing and configuring Spaceship Prompt, you might want to:

1. Explore [Built-in Sections](#4) to understand all available sections
2. Learn about [Creating Custom Sections](#5) to extend functionality
3. Discover the [Command Line Interface](#6) for managing your prompt

Sources: [README.md:283-284](), [docs/getting-started.md:191-193]()

---

