<!-- source: DeepWiki mcp.deepwiki.com · repo spaceship-prompt/spaceship-prompt · page 6 Command Line Interface · fetched 2026-11-19 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [docs/api/utils.md](docs/api/utils.md)
- [docs/blog/2022-spaceship-v4.md](docs/blog/2022-spaceship-v4.md)
- [lib/cli.zsh](lib/cli.zsh)

</details>



This page documents the Command Line Interface (CLI) for Spaceship Prompt, which allows users to interact with and configure the prompt directly from their terminal. The `spaceship` command provides a set of subcommands for managing your prompt, accessing configuration, reporting bugs, and more.

For information about installing and configuring Spaceship in general, see [Installation and Configuration](#3).

## Overview

Spaceship provides a command-line interface to manage your prompt configuration, add or remove sections, and perform other maintenance tasks. It was introduced in Spaceship v4.0 to make common tasks easier.

```mermaid
flowchart TD
    A["spaceship command"] --> B["Command Parsing"]
    B --> C{"Command Type"}
    
    C -->|"bug-report"| D["Generate Bug Report"]
    C -->|"edit"| E["Edit Configuration"]
    C -->|"add"| F["Add Section to Prompt"]
    C -->|"remove"| G["Remove Section from Prompt"]
    C -->|"print"| H["Print Current Prompt"]
    C -->|"version"| I["Display Version"]
    C -->|"help"| J["Show Help Message"]
    
    D --> K["Open GitHub Issue Form"]
    E --> L["Open $EDITOR with Config File"]
    F --> M["Modify Section Order"]
    G --> N["Modify Section Order"]
    H --> O["Render and Display Prompt"]
```

Sources: [lib/cli.zsh:29-42](), [lib/cli.zsh:242-272]()

## Command Structure

The `spaceship` CLI follows a consistent command structure:

```
spaceship <command> [options]
```

Commands are processed by mapping to internal functions with the naming pattern `_spaceship::cli::<command>`. The main `spaceship()` function handles argument parsing and command delegation.

```mermaid
flowchart LR
    A["spaceship() Function"] --> B["Process Global Options"]
    B --> C{"Command Exists?"}
    C -->|"Yes"| D["Call _spaceship::cli::command"]
    C -->|"No"| E["Display Help"]
    
    subgraph "Command Functions"
        F["_spaceship::cli::bug-report"]
        G["_spaceship::cli::edit"]
        H["_spaceship::cli::add"]
        I["_spaceship::cli::remove"]
        J["_spaceship::cli::print"]
        K["_spaceship::cli::version"]
        L["_spaceship::cli::help"]
    end
    
    D --> F
    D --> G
    D --> H
    D --> I
    D --> J
    D --> K
    D --> L
```

Sources: [lib/cli.zsh:242-272]()

## Available Commands

### bug-report

Generates a GitHub issue with information about your environment:

```
spaceship bug-report
```

This command collects information about your system, Zsh version, terminal emulator, and installed frameworks. It then opens a GitHub issue template with this information pre-filled, making it easier to report bugs.

Sources: [lib/cli.zsh:56-158](), [.github/ISSUE_TEMPLATE/bug_report.yml:1-93]()

### edit

Opens your Spaceship configuration file in your default editor:

```
spaceship edit
```

This command uses the `$EDITOR` environment variable to open your Spaceship configuration file (`$SPACESHIP_CONFIG`). If the configuration file doesn't exist, it will display an error message.

Sources: [lib/cli.zsh:48-54]()

### add

Adds a section or multiple sections to the prompt at a specific position:

```
spaceship add [options] <section...>
```

Options:
- `-A, --after <section>`: Add the section(s) after the specified section
- `-B, --before <section>`: Add the section(s) before the specified section (defaults to "line_sep")
- `-O, --order <type>`: Specify which order to modify (prompt, rprompt) (defaults to "prompt")

Example:
```
# Add git section before the prompt character
spaceship add git --before char

# Add multiple sections after the directory section
spaceship add git node --after dir

# Add directory to the right prompt
spaceship add dir --order rprompt
```

Sources: [lib/cli.zsh:160-195](), [docs/blog/2022-spaceship-v4.md:116-127]()

### remove

Removes one or more sections from the prompt:

```
spaceship remove [options] <section...>
```

Options:
- `-O, --order <type>`: Specify which order to modify (prompt, rprompt) (defaults to "prompt")

Example:
```
# Remove git section from the prompt
spaceship remove git

# Remove multiple sections
spaceship remove git node

# Remove directory from the right prompt
spaceship remove dir --order rprompt
```

Sources: [lib/cli.zsh:197-212](), [docs/blog/2022-spaceship-v4.md:116-127]()

### print

Prints the current prompt value in a raw format:

```
spaceship print [options]
```

Options:
- `-P, --prompt <type>`: Specify which prompt to print (prompt, rprompt, ps2) (defaults to "prompt")

Example:
```
# Print the main prompt
spaceship print

# Print the right prompt
spaceship print --prompt rprompt

# Print the PS2 (continuation prompt)
spaceship print --prompt ps2
```

Sources: [lib/cli.zsh:214-236]()

### version

Prints the Spaceship version:

```
spaceship version
```

This command simply displays the content of the `$SPACESHIP_VERSION` environment variable.

Sources: [lib/cli.zsh:44-46]()

### help

Displays help information about available commands:

```
spaceship help
```

Outputs a help message listing all available commands and their brief descriptions.

Sources: [lib/cli.zsh:29-42]()

## Command Completion

Spaceship includes Zsh completion for its CLI commands. The completion system is defined by the `_spaceship()` function, which provides context-aware suggestions for commands and their options.

```mermaid
flowchart TD
    A["_spaceship() Function"] --> B{"Current Word Position"}
    
    B -->|"Position 2 (Command)"| C["List Available Commands"]
    B -->|"Position > 2 (Options)"| D{"Which Command?"}
    
    D -->|"add"| E["Suggest Sections and Options"]
    D -->|"remove"| F["Suggest Sections and Options"]
    D -->|"print"| G["Suggest Print Options"]
    
    E --> H["--order, -O"]
    E --> I["--after, -A"]
    E --> J["--before, -B"]
    
    F --> K["--order, -O"]
    
    G --> L["--prompt, -P"]
```

The completion system lists available sections dynamically by finding all functions that match the pattern `spaceship_*`.

Sources: [lib/cli.zsh:278-338]()

## Usage in Configuration Files

A key advantage of the Spaceship CLI is that you can use it within your configuration files to permanently modify your prompt. Commands added to your `.spaceshiprc.zsh` or `.config/spaceship.zsh` file will be executed when the prompt is loaded.

Example configuration file:

```zsh
# Remove sections
spaceship remove git docker node

# Add git section before the prompt character
spaceship add git --before char

# Add node section after the directory
spaceship add node --after dir

# Move directory to the right prompt
spaceship add dir --order rprompt
```

This allows for a more imperative configuration style as an alternative to setting environment variables.

Sources: [docs/blog/2022-spaceship-v4.md:116-127]()

## Utility Functions

The CLI uses several utility functions internally to handle its operations:

| Function | Purpose |
|----------|---------|
| `_spaceship::cli::print::key_value` | Formats and prints key-value pairs |
| `_spaceship::cli::urlencore` | URL-encodes strings for bug reports |
| `spaceship::exists` | Checks if a command exists |
| `spaceship::upsearch` | Searches for files in parent directories |

These utilities support the various CLI commands and ensure consistent behavior across different environments.

Sources: [lib/cli.zsh:7-23](), [docs/api/utils.md:1-203]()

## Integration with Prompt System

The CLI commands like `add` and `remove` integrate with the prompt system by modifying the section order arrays:

```mermaid
flowchart LR
    A["spaceship add"] --> B["Modify Section Order Array"]
    A --> C["Reorder SPACESHIP_PROMPT_ORDER"]
    A --> D["Reorder SPACESHIP_RPROMPT_ORDER"]
    
    E["spaceship remove"] --> B
    E --> C
    E --> D
    
    B --> F["Prompt Rendering"]
    C --> F
    D --> F
    
    F --> G["Prompt Display"]
```

Changes made with the CLI commands are applied to the current session by modifying the appropriate environment variables (`SPACESHIP_PROMPT_ORDER`, `SPACESHIP_RPROMPT_ORDER`). For permanent changes, these commands should be added to your configuration file.

Sources: [lib/cli.zsh:160-212]()

## Debugging with CLI

The CLI provides several utilities that are helpful for debugging:

1. `spaceship print` can be used to see how the prompt is rendered without actually changing your prompt
2. `spaceship bug-report` collects diagnostic information and prepares a GitHub issue
3. `spaceship version` shows which version you're running

These commands make it easier to identify and report issues with your prompt configuration.

Sources: [lib/cli.zsh:44-158](), [.github/ISSUE_TEMPLATE/bug_report.yml:1-93]()

---

