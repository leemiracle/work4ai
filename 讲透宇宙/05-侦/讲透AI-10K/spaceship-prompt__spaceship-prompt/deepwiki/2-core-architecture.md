<!-- source: DeepWiki mcp.deepwiki.com · repo spaceship-prompt/spaceship-prompt · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE.md](LICENSE.md)
- [lib/cache.zsh](lib/cache.zsh)
- [lib/config.zsh](lib/config.zsh)
- [lib/core.zsh](lib/core.zsh)
- [lib/hooks.zsh](lib/hooks.zsh)
- [lib/prompts.zsh](lib/prompts.zsh)
- [lib/section.zsh](lib/section.zsh)
- [lib/testkit.zsh](lib/testkit.zsh)
- [lib/utils.zsh](lib/utils.zsh)
- [lib/worker.zsh](lib/worker.zsh)
- [package.json](package.json)
- [spaceship.zsh](spaceship.zsh)

</details>



This document describes the high-level architecture of Spaceship Prompt, detailing its main components and how they interact to create a modular, customizable, and responsive command line prompt. For information about installing and configuring Spaceship Prompt, see [Installation and Configuration](#3).

Spaceship's architecture is designed to be modular, extensible, and performance-focused with asynchronous processing as a core feature. This page documents the foundational components that make up the Spaceship Prompt system.

## High-Level Overview

The Spaceship Prompt architecture consists of several key components that work together to create a flexible and powerful prompt system.

```mermaid
flowchart TD
    A["spaceship.zsh"] --> B["Core Engine"]
    A --> C["Configuration"]
    
    B --> D["Section System"]
    B --> E["Utility Functions"]
    B --> F["Rendering Engine"]
    B --> G["Hook System"]
    
    F --> H["Asynchronous Processing"]
    
    D --> I["Built-in Sections"]
    D --> J["Custom Sections"]
    
    C --> K["Default Configuration"]
    C --> L["User Configuration"]
    
    classDef default fill:white,stroke:black,stroke-width:1px
```

The system revolves around the main `spaceship.zsh` file, which serves as the entry point and coordinator for the core engine components. The most critical subsystems are:

1. **Section System**: Manages both built-in and custom sections
2. **Rendering Engine**: Handles prompt rendering with async processing capabilities
3. **Configuration System**: Manages default and user-specific settings
4. **Hook System**: Manages prompt lifecycle through ZSH hooks

Sources: [spaceship.zsh:1-223](), [lib/core.zsh:1-174](), [lib/section.zsh:1-112](), [lib/hooks.zsh:1-68]()

## Core Components

### Configuration System

Configuration in Spaceship Prompt is handled through environment variables with sensible defaults provided by the system.

```mermaid
flowchart TD
    A["User loads spaceship.zsh"] --> B["Load Default Configuration"]
    B --> C{"User Config Exists?"}
    C -->|"Yes"| D["Load User Configuration"]
    C -->|"No"| E["Use Defaults"]
    D --> F["Initialize Prompt"]
    E --> F
    
    classDef default fill:white,stroke:black,stroke-width:1px
```

Key configuration aspects:

1. **Section Order**: The `SPACESHIP_PROMPT_ORDER` and `SPACESHIP_RPROMPT_ORDER` arrays define which sections appear and in what order
2. **Section Customization**: Each section can be customized through environment variables
3. **Global Options**: Control overall prompt behavior like adding newlines or enabling async rendering

Configuration files are searched in these locations:
- `$HOME/.spaceshiprc`
- `$HOME/.spaceshiprc.zsh`
- `$HOME/.config/spaceship.zsh`
- `$HOME/.config/spaceship/spaceship.zsh`
- `/etc/xdg/spaceship.zsh`

Sources: [spaceship.zsh:37-120](), [lib/config.zsh:1-35]()

### Section System

Sections are the modular components that display information in the prompt. Each section is responsible for a specific piece of information, like current directory, git status, or Node.js version.

```mermaid
flowchart TD
    A["SPACESHIP_PROMPT_ORDER"] --> B["Section Loading"]
    B --> C["Section Cache"]
    
    subgraph "Section Execution Flow"
        D["Section Function"] --> E{"Enabled?"}
        E -->|"Yes"| F{"Relevant Context?"}
        F -->|"Yes"| G["Execute & Get Data"]
        G --> H["Format with Color/Symbol"]
        H --> I["Return to Prompt"]
        E -->|"No"| J["Return Empty"]
        F -->|"No"| J
    end
    
    I --> K["Rendered Prompt"]
    
    classDef default fill:white,stroke:black,stroke-width:1px
```

Each section follows a common pattern:
1. Check if the section is enabled
2. Check if the section is relevant to the current context
3. Gather and format data
4. Return the formatted output to the prompt renderer

Section data is packed into a standardized tuple format using the `spaceship::section` function, which includes:
- Color
- Prefix
- Suffix
- Symbol
- Content

Sources: [lib/section.zsh:1-112](), [lib/core.zsh:8-150]()

### Rendering Engine

The rendering engine is responsible for composing and displaying the prompt from individual sections.

```mermaid
flowchart TD
    A["Prompt Request"] --> B["spaceship::prompt"]
    C["Right Prompt Request"] --> D["spaceship::rprompt"]
    
    B --> E["spaceship::core::compose_order"]
    D --> E
    
    E --> F["For Each Section"]
    F --> G["spaceship::section::render"]
    G --> H["Rendered Output"]
    
    H --> I["Display Prompt"]
    
    classDef default fill:white,stroke:black,stroke-width:1px
```

Key rendering components:
1. **`spaceship::prompt`**: Composes the primary (left) prompt
2. **`spaceship::rprompt`**: Composes the optional (right) prompt
3. **`spaceship::ps2`**: Composes the continuation prompt
4. **`spaceship::core::compose_order`**: Iterates through section array and renders each section
5. **`spaceship::section::render`**: Formats and renders a section tuple into a prompt string

Sources: [lib/prompts.zsh:1-69](), [lib/core.zsh:152-174]()

### Hook System

Spaceship uses ZSH hooks to manage the prompt lifecycle.

```mermaid
flowchart TD
    A["User Input"] --> B["Command Execution"]
    B --> C["prompt_spaceship_precmd"]
    C --> D["spaceship::core::start"]
    D --> E["spaceship::populate"]
    E --> F["prompt_spaceship_preexec"]
    F --> G["Next Command"]
    
    classDef default fill:white,stroke:black,stroke-width:1px
```

The main hooks are:
1. **`prompt_spaceship_setup`**: Runs once when the user opens a terminal
2. **`prompt_spaceship_precmd`**: Runs before each prompt display
3. **`prompt_spaceship_preexec`**: Runs right before command execution
4. **`prompt_spaceship_chpwd`**: Runs after changing the working directory

These hooks manage tasks like:
- Capturing command execution time
- Initializing async workers
- Building section cache
- Triggering prompt rendering

Sources: [spaceship.zsh:177-202](), [lib/hooks.zsh:1-68]()

## Asynchronous Processing System

A key feature of Spaceship Prompt is its ability to render sections asynchronously, preventing slow operations from blocking the prompt.

```mermaid
flowchart TD
    A["Prompt Rendering"] --> B{"Async Enabled?"}
    B -->|"Yes"| C["Start Async Worker"]
    B -->|"No"| D["Synchronous Rendering"]
    
    C --> E["Queue Async Sections"]
    E --> F["Process in Background"]
    F --> G["Store Results in Cache"]
    G --> H["Trigger Prompt Redraw"]
    
    D --> I["Complete Prompt"]
    H --> A
    
    classDef default fill:white,stroke:black,stroke-width:1px
```

Key components:
1. **Worker Management**: Functions for initializing, monitoring, and communicating with async workers
2. **Job Tracking**: System to track which async jobs are running
3. **Callback System**: Mechanism to update the prompt when async jobs complete
4. **Caching**: Store async results for efficient retrieval

Certain sections (like user, directory, and command char) are always rendered synchronously for responsiveness.

Sources: [lib/worker.zsh:1-69](), [lib/utils.zsh:62-98](), [lib/core.zsh:52-109]()

## Section Data Flow

The following diagram illustrates how section data flows through the system from initialization to rendering:

```mermaid
sequenceDiagram
    participant User
    participant Prompt as "prompt_spaceship_precmd"
    participant Core as "spaceship::core"
    participant Section as "spaceship_section"
    participant Cache as "spaceship::cache"
    participant Worker as "spaceship::worker"
    participant Renderer as "spaceship::prompt"
    
    User->>Prompt: Enter terminal
    Prompt->>Core: spaceship::core::start
    
    loop For each section
        Core->>Core: spaceship::core::refresh_section
        alt Is Async
            Core->>Worker: spaceship::worker::run
            Worker-->>Section: Execute section
            Section-->>Worker: Return section data
            Worker-->>Cache: Store result
            Worker-->>Core: Trigger callback
        else Is Sync
            Core->>Section: Execute section
            Section-->>Core: Return section data
            Core->>Cache: Store result
        end
    end
    
    Prompt->>Renderer: spaceship::populate
    Renderer->>Core: spaceship::core::compose_order
    Core->>Cache: Get section data
    Cache-->>Core: Return cached data
    Core->>Renderer: Render sections
    Renderer-->>User: Display prompt
    
    classDef default fill:white,stroke:black,stroke-width:1px
```

Sources: [lib/core.zsh:38-48](), [lib/hooks.zsh:32-51](), [lib/prompts.zsh:9-28](), [lib/cache.zsh:1-32]()

## Section API

Sections in Spaceship are modular components that follow a standard format. Each section is a function with a specific naming convention:

```
spaceship_sectionname() {
  # 1. Check if section should be shown
  # 2. Check if tools/context exists
  # 3. Gather and format data
  # 4. Return section data
}
```

Spaceship provides a utility function called `spaceship::section` that standardizes the creation of section data:

```
spaceship::section \
  --color "color" \
  --prefix "prefix" \
  --suffix "suffix" \
  --symbol "symbol" \
  "content"
```

This creates a standardized data tuple that can be rendered consistently by the prompt system.

Sources: [lib/section.zsh:8-37]()

## Utility Functions

Spaceship provides a rich set of utility functions to simplify section development:

| Function | Purpose |
|----------|---------|
| `spaceship::exists` | Check if a command exists in PATH |
| `spaceship::defined` | Check if a function is defined |
| `spaceship::includes` | Check if an array includes an item |
| `spaceship::is_git` | Check if current directory is in a Git repository |
| `spaceship::is_hg` | Check if current directory is in a Mercurial repository |
| `spaceship::upsearch` | Search up the directory tree for files or directories |
| `spaceship::displaytime` | Format time duration in human-readable format |
| `spaceship::is_section_async` | Check if a section should be rendered asynchronously |

These utilities provide a consistent API for section developers and ensure best practices.

Sources: [lib/utils.zsh:1-197]()

## Precompilation System

Spaceship improves performance by precompiling ZSH files to bytecode (ZWC format). This is done using the `spaceship::precompile` function, which optimizes load time for frequently accessed files.

```mermaid
flowchart TD
    A["spaceship.zsh loaded"] --> B["Load library files"]
    B --> C["For each lib file"]
    C --> D{"ZWC exists and\nis up to date?"}
    D -->|"No"| E["Compile to ZWC"]
    D -->|"Yes"| F["Skip compilation"]
    E --> G["Next file"]
    F --> G
    
    classDef default fill:white,stroke:black,stroke-width:1px
```

The precompilation process:
1. Checks if a .zwc file exists for a given source file
2. Checks if the .zwc file is newer than the source file
3. Compiles the source file to .zwc if needed

Sources: [spaceship.zsh:142-148](), [lib/utils.zsh:34-44]()

## Extensibility

Spaceship is designed to be easily extensible through:

1. **Custom Sections**: Users can create their own sections following the section API
2. **Configuration**: Extensive customization options via environment variables
3. **Order Manipulation**: Easy to add, remove, or reorder sections in the prompt
4. **Section Registry**: External section registry for community-contributed sections

For more information on creating custom sections, see [Creating Custom Sections](#5).

Sources: [spaceship.zsh:41-102]()

---

