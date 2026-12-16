# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE.md](LICENSE.md)
- [README.md](README.md)
- [package.json](package.json)
- [spaceship.zsh](spaceship.zsh)

</details>



Spaceship Prompt is a minimalistic, powerful, and highly customizable prompt for Zsh shells. It is designed to display relevant contextual information about your environment and provide a visually appealing command-line experience without unnecessary complications. This document provides a high-level overview of Spaceship Prompt's architecture, core concepts, and primary features. For detailed information about specific components, please refer to their respective sections in this wiki.

## What is Spaceship Prompt?

Spaceship Prompt is a Zsh prompt theme that transforms your terminal prompt to display information about:

- System status (user, host, directory)
- Version control systems (Git, Mercurial)
- Runtime environments (Node.js, Python, Ruby, etc.)
- Package versions
- Container and cloud information
- Battery level, execution time, and more

It accomplishes this through a modular, section-based architecture with a focus on performance through asynchronous rendering.

Sources: [spaceship.zsh:1-11](), [README.md:63-65]()

## Key Features

Spaceship Prompt offers several distinctive features that separate it from other prompt solutions:

- **Modular Design**: Information is displayed in sections that can be independently configured, enabled, disabled, or reordered.
- **Asynchronous Processing**: Prevents slow operations (like Git status checks in large repositories) from blocking your terminal.
- **Extensive Customization**: Almost every visual aspect and behavior can be configured through environment variables.
- **Cross-Platform Compatibility**: Works consistently across different operating systems and terminal environments.
- **Smart Context Detection**: Only shows relevant information based on your current directory and environment.
- **Internationalization**: Documentation available in multiple languages.

Sources: [README.md:75-88](), [CHANGELOG.md:437-470]()

## System Architecture

Spaceship Prompt is built around a core architecture that emphasizes modularity, extensibility, and performance.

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
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
```

The system is organized around the main `spaceship.zsh` file, which coordinates all the components. The core architecture includes:

1. **Core Engine**: Manages the prompt lifecycle and coordinates all components
2. **Section System**: Handles the modular display components
3. **Configuration System**: Loads and applies user settings
4. **Rendering Engine**: Displays the prompt with async capabilities
5. **Hook System**: Integrates with Zsh lifecycle events
6. **Utility Functions**: Provides helper functions for sections

Sources: [spaceship.zsh:126-145](), [spaceship.zsh:40-103]()

## Section System

Sections are the fundamental building blocks of Spaceship Prompt. Each section is responsible for displaying specific information and is implemented as a separate module.

```mermaid
flowchart LR
    A["SPACESHIP_PROMPT_ORDER"] --> B["Section Loading"]
    B --> C["Section Cache"]
    
    subgraph "Section Execution"
        D["Section Function"] --> E{"Enabled?"}
        E -->|"Yes"| F{"Relevant?"}
        F -->|"Yes"| G["Get Data"]
        G --> H["Format Output"]
        H --> I["Return to Prompt"]
        E -->|"No"| J["Return Empty"]
        F -->|"No"| J
    end
    
    C --> D
    I --> K["Rendered Prompt"]
    J --> K
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
```

The `SPACESHIP_PROMPT_ORDER` array defines which sections appear and in what order. By default, Spaceship includes over 30 built-in sections covering various aspects of development environments.

Each section follows a similar execution pattern:
1. Check if the section is enabled
2. Check if it's relevant to the current context
3. Gather and format data
4. Return the formatted output to the prompt renderer

Sources: [spaceship.zsh:41-103](), [spaceship.zsh:212-214]()

## Asynchronous Processing

One of Spaceship's key features is its ability to render sections asynchronously, preventing slow operations from blocking the prompt.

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
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
```

When async is enabled (default), sections that could potentially slow down the prompt (like Git status in large repositories) are processed in background workers. The results are cached and used to update the prompt without blocking the terminal.

This approach significantly improves responsiveness in environments where certain operations can be slow.

Sources: [spaceship.zsh:112](), [CHANGELOG.md:441-442]()

## Configuration System

Spaceship provides extensive customization options through environment variables. Configuration happens at multiple levels:

1. **Default Configuration**: Bundled with Spaceship
2. **User Configuration**: Can be defined in `.zshrc` or dedicated configuration files

```mermaid
flowchart TD
    A["User Installation"] --> B["Load spaceship.zsh"]
    B --> C["Load Default Configuration"]
    C --> D{"User Config Exists?"}
    D -->|"Yes"| E["Load User Configuration"]
    D -->|"No"| F["Use Defaults"]
    
    E --> G["Initialize Prompt"]
    F --> G
    G --> H["Register Zsh Hooks"]
    H --> I["Render Prompt"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
```

The most common configuration options include:

- `SPACESHIP_PROMPT_ORDER`: Controls which sections appear and in what order
- `SPACESHIP_PROMPT_ASYNC`: Enables/disables asynchronous rendering
- `SPACESHIP_PROMPT_ADD_NEWLINE`: Controls whether to add a newline before prompt
- Section-specific options like `SPACESHIP_GIT_SHOW`, `SPACESHIP_NODE_SHOW`, etc.

Sources: [spaceship.zsh:36-120](), [CHANGELOG.md:448-449]()

## Installation Methods

Spaceship can be installed through various methods to accommodate different workflows and preferences:

| Method | Description |
|--------|-------------|
| Homebrew | Simple installation via `brew install spaceship` |
| Plugin Managers | Via Oh-My-Zsh, Prezto, Antigen, Zinit, etc. |
| npm | Global installation with `npm install -g spaceship-prompt` |
| Manual | Clone the repository and source it in your `.zshrc` |

Each installation method ultimately leads to sourcing the `spaceship.zsh` file, which initializes the prompt.

Sources: [README.md:104-277]()

## Built-in Sections

Spaceship includes a wide range of built-in sections covering various aspects of development environments. These sections are organized into categories:

1. **User Interface Sections**: user, host, dir, etc.
2. **Version Control Sections**: git, hg, etc.
3. **Programming Language Sections**: node, python, ruby, go, php, rust, etc.
4. **Cloud and Container Sections**: docker, kubernetes, aws, azure, etc.

The default prompt order includes the most commonly used sections, but this can be fully customized according to your preferences.

```mermaid
flowchart LR
    subgraph "Core Sections"
        A["User/Host"] --> B["Directory"]
        B --> C["Git Status"]
        C --> D["Language Runtime"]
        D --> E["Package Info"]
        E --> F["Container/Cloud"] 
        F --> G["Execution Stats"]
    end
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [spaceship.zsh:41-103]()

## Extension System

Spaceship allows for extending its functionality through:

1. **Custom Sections**: Create new sections to display additional information
2. **Section Registry**: External repository of community-contributed sections
3. **Configuration Overrides**: Customize existing sections' behavior and appearance

This extensibility allows you to tailor Spaceship to your specific needs and workflow.

Sources: [CHANGELOG.md:457-458]()

## Conclusion

Spaceship Prompt offers a powerful, flexible, and performance-focused solution for enhancing your command-line experience. Its modular architecture, asynchronous capabilities, and extensive customization options make it suitable for a wide range of users, from beginners to advanced developers.

For more detailed information about specific components or customization options, refer to the respective sections in this wiki.

---

# Page: Core Architecture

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

# Page: Prompt Rendering System

# Prompt Rendering System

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



## Overview

The Prompt Rendering System is the core component of Spaceship Prompt responsible for transforming configuration and section data into the formatted prompt displayed in your terminal. This system manages the entire lifecycle of prompt rendering, from initializing sections to composing and displaying the final prompt.

This document describes how the prompt is rendered, the section processing flow, and the caching mechanism. For information about asynchronous processing, see [Asynchronous Processing](#2.2). For details on creating and managing sections, see [Section API](#2.3).

Sources: [spaceship.zsh:174-214](), [lib/core.zsh:1-174]()

## Core Components and Architecture

The Prompt Rendering System consists of several interconnected components that work together to generate the prompt.

```mermaid
flowchart TD
    A["spaceship::populate"] --> B["spaceship::prompt"]
    A --> C["spaceship::rprompt"]
    A --> D["spaceship::ps2"]
    
    B --> E["spaceship::core::compose_order"]
    C --> E
    
    E --> F["spaceship::section::render"]
    F --> G["spaceship::cache::get"]
    
    H["prompt_spaceship_precmd"] --> I["spaceship::core::start"]
    I --> J["spaceship::cache::clear"]
    I --> K["spaceship::core::refresh_section"]
    
    K --> L{{"Is async?"}}
    L -->|"Yes"| M["spaceship::worker::run"]
    L -->|"No"| N["spaceship::cache::set"]
    
    O["spaceship::core::async_callback"] --> P["spaceship::cache::set"]
    P --> Q["spaceship::core::render"]
    Q --> A
```

Sources: [lib/prompts.zsh:1-69](), [lib/core.zsh:1-174](), [lib/section.zsh:1-112](), [lib/cache.zsh:1-33]()

### Initialization and Setup

The prompt initialization begins in the `prompt_spaceship_setup` function, which configures the necessary Zsh options and hooks to make the prompt work correctly.

```mermaid
flowchart TD
    A["prompt_spaceship_setup"] -->|"Loads autoloads"| B["autoload -Uz vcs_info, etc."]
    A -->|"Sets prompt options"| C["prompt_opts=(cr percent sp subst)"]
    A -->|"Loads modules"| D["zmodload zsh/datetime, etc."]
    A -->|"Registers hooks"| E["add-zsh-hook"]
    E --> F["prompt_spaceship_preexec"]
    E --> G["prompt_spaceship_precmd"]
    E --> H["prompt_spaceship_chpwd"]
    A -->|"Loads sections"| I["spaceship::core::load_sections"]
```

Sources: [spaceship.zsh:177-214]()

## Section Management and Processing

Sections are the building blocks of the Spaceship Prompt. Each section is responsible for displaying specific information (like git status, current directory, etc.) and is processed and rendered according to the order defined in `SPACESHIP_PROMPT_ORDER` and `SPACESHIP_RPROMPT_ORDER`.

### Section Structure

Each section in Spaceship Prompt follows a common structure that allows for consistent rendering and formatting.

```mermaid
flowchart LR
    A["Section Function"] --> B{{"Enabled?"}}
    B -->|"Yes"| C{{"Relevant?"}}
    B -->|"No"| D["Return Empty"]
    C -->|"Yes"| E["Get Data"]
    C -->|"No"| D
    E --> F["Format with Colors/Symbols"]
    F --> G["Create Section Tuple"]
    G --> H["Return to Renderer"]
    
    subgraph "Section Tuple Format"
        I["( color prefix suffix symbol content )"]
    end
```

Sections are formatted using the `spaceship::section` function, which packs section data into a tuple format. This tuple is later unpacked and rendered by the `spaceship::section::render` function.

Sources: [lib/section.zsh:1-112]()

### Section Caching

To optimize performance, Spaceship Prompt caches the output of each section. This prevents unnecessary recalculation of section data that hasn't changed.

```mermaid
flowchart TD
    A["spaceship::core::refresh_section"] --> B{{"Is section async?"}}
    B -->|"Yes"| C["Run async in worker"]
    B -->|"No"| D["Execute synchronously"]
    D --> E["spaceship::cache::set"]
    
    F["spaceship::core::async_callback"] --> G["Update cache with async result"]
    G --> H["Trigger re-render if needed"]
    
    I["spaceship::core::compose_order"] --> J["spaceship::section::render"]
    J --> K["spaceship::cache::get"]
```

Sources: [lib/cache.zsh:1-33](), [lib/core.zsh:108-139]()

## Rendering Process

The prompt rendering process is triggered by Zsh hooks and follows a specific sequence of operations to generate the final prompt.

### Render Lifecycle

```mermaid
sequenceDiagram
    participant Z as "Zsh"
    participant H as "Hooks"
    participant C as "Core Engine"
    participant S as "Sections"
    participant R as "Renderer"
    
    Z->>H: Execute command
    H->>H: prompt_spaceship_preexec
    Z->>H: Command completes
    H->>H: prompt_spaceship_precmd
    H->>C: spaceship::core::start
    C->>C: Clear cache
    loop For each section
        C->>S: Refresh section
        S-->>C: Return section data
        C->>C: Store in cache
    end
    C->>R: spaceship::core::render
    R->>R: spaceship::populate
    R->>Z: Update PROMPT, RPROMPT, PS2
    Z->>Z: Display prompt
```

Sources: [lib/hooks.zsh:1-69](), [lib/core.zsh:40-48](), [lib/core.zsh:162-173]()

### Prompt Construction

Spaceship Prompt constructs three different prompt variables:

1. **PROMPT** (primary/left prompt): Constructed by `spaceship::prompt`
2. **RPROMPT** (right prompt): Constructed by `spaceship::rprompt`
3. **PS2** (continuation prompt): Constructed by `spaceship::ps2`

These are all assembled from the section data according to the configured order.

```mermaid
flowchart TD
    A["spaceship::populate"] --> B["Set PROMPT=$(spaceship::prompt)"]
    A --> C["Set RPROMPT=$(spaceship::rprompt)"]
    A --> D["Set PS2=$(spaceship::ps2)"]
    
    B --> E["spaceship::core::compose_order SPACESHIP_PROMPT_ORDER"]
    C --> F["spaceship::core::compose_order SPACESHIP_RPROMPT_ORDER"]
    D --> G["Format PS2"]
    
    E --> H["Render each section in order"]
    F --> H
```

Sources: [lib/prompts.zsh:1-69]()

## Hooks and Trigger Points

The Prompt Rendering System uses Zsh hooks to trigger rendering at appropriate times:

1. **precmd**: Runs before each prompt display (after a command completes)
2. **preexec**: Runs before each command execution
3. **chpwd**: Runs when the current working directory changes

These hooks are essential for keeping the prompt updated with the current state.

```mermaid
flowchart TD
    A["Zsh hook system"] --> B["prompt_spaceship_precmd"]
    A --> C["prompt_spaceship_preexec"]
    A --> D["prompt_spaceship_chpwd"]
    
    B -->|"Before prompt"| E["Capture exit code"]
    B --> F["Stop exec_time"]
    B --> G["Reset async worker"]
    B --> H["Start core rendering"]
    B --> I["Populate prompts"]
    
    C -->|"Before command"| J["Flush async jobs"]
    C --> K["Start exec_time"]
    
    D -->|"After cd"| L["Update worker directory"]
    D --> M["Restart exec_time"]
```

Sources: [lib/hooks.zsh:1-69](), [spaceship.zsh:201-203]()

## Integration Points

The Prompt Rendering System integrates with several other components of Spaceship Prompt:

1. **Configuration System**: Uses configuration values to determine what and how to render
2. **Section System**: Processes and formats section data
3. **Asynchronous Processing**: Manages asynchronous section rendering
4. **Caching System**: Stores section output to optimize performance

These integration points allow for a highly modular and customizable prompt system.

## Customization Options

Users can customize the Prompt Rendering System through several configuration options:

| Option | Description | Default |
|--------|-------------|---------|
| `SPACESHIP_PROMPT_ADD_NEWLINE` | Add a newline before the prompt | `true` |
| `SPACESHIP_PROMPT_SEPARATE_LINE` | Make the prompt span across two lines | `true` |
| `SPACESHIP_PROMPT_FIRST_PREFIX_SHOW` | Show prefix before first section | `false` |
| `SPACESHIP_RPROMPT_FIRST_PREFIX_SHOW` | Show prefix before first section in right prompt | `false` |
| `SPACESHIP_PROMPT_PREFIXES_SHOW` | Show prefixes before sections | `true` |
| `SPACESHIP_PROMPT_SUFFIXES_SHOW` | Show suffixes after sections | `true` |
| `SPACESHIP_PROMPT_DEFAULT_PREFIX` | Default prefix for sections | `"via "` |
| `SPACESHIP_PROMPT_DEFAULT_SUFFIX` | Default suffix for sections | `" "` |

Sources: [spaceship.zsh:111-120]()

## Performance Considerations

To optimize performance, the Prompt Rendering System employs several strategies:

1. **Caching**: Section output is cached to avoid recalculation
2. **Asynchronous Processing**: Slow operations are processed in the background
3. **Precompilation**: Zsh files are precompiled to speed up loading
4. **Conditional Rendering**: Sections are only rendered when relevant

These optimizations ensure that the prompt remains responsive even with many enabled sections.

Sources: [lib/utils.zsh:33-44](), [lib/worker.zsh:1-70]()

## Debugging and Troubleshooting

When troubleshooting rendering issues, consider the following:

1. Check if the section is included in `SPACESHIP_PROMPT_ORDER` or `SPACESHIP_RPROMPT_ORDER`
2. Verify that the section function exists and returns valid data
3. Look for any error messages related to asynchronous workers
4. Ensure that the section data is properly formatted as a section tuple

If a section is not found, the system will automatically remove it from the prompt order and display a warning message.

Sources: [lib/core.zsh:143-150]()

---

# Page: Asynchronous Processing

# Asynchronous Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deps.yaml](.github/workflows/deps.yaml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/validate.yaml](.github/workflows/validate.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [LICENSE.md](LICENSE.md)
- [async.zsh](async.zsh)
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



This page documents the asynchronous processing system in Spaceship Prompt, which allows prompt sections to be rendered in the background without blocking the shell. This key performance feature prevents slow operations (like Git status checks in large repos) from causing delays in the appearance of the prompt.

For information about creating custom sections that can use this async functionality, see [Section API](#2.3).

## Overview

Spaceship Prompt implements an asynchronous rendering system that allows potentially slow operations to be processed in the background while displaying a responsive prompt to the user. When enabled, this system creates a separate worker process to handle time-consuming tasks, stores the results in a cache, and then updates the prompt when the information is available.

```mermaid
flowchart TD
    A["User Enters Command"] --> B["Command Finishes"]
    B --> C["Prompt Rendering Begins"]
    C --> D{"Is Async Enabled?"}
    D -->|"Yes"| E["Start Async Worker Process"]
    D -->|"No"| F["Synchronous Rendering"]
    
    E --> G["Load Synchronous Sections"]
    E --> H["Queue Async Sections"]
    H --> I["Process in Background"]
    I --> J["Store Results in Cache"]
    J --> K["Trigger Prompt Redraw"]
    
    G --> L["Display Initial Prompt"]
    K --> M["Update Prompt with Async Results"]
    F --> N["Complete Prompt Rendering"]
    
    L --> O["User Can Enter Next Command"]
    M --> O
    N --> O
```

Sources: [spaceship.zsh:112-115](), [lib/utils.zsh:64-91](), [lib/worker.zsh:1-69]()

## Configuration

Asynchronous processing is enabled by default but can be disabled globally or for specific sections. The system uses the following configuration variables:

| Configuration Variable | Default | Description |
|------------------------|---------|-------------|
| `SPACESHIP_PROMPT_ASYNC` | `true` | Global switch for async prompt rendering |
| `SPACESHIP_SECTION_ASYNC` | varies | Enable/disable async for a specific section (replace SECTION with section name, e.g., `SPACESHIP_GIT_ASYNC`) |

To disable asynchronous processing entirely:

```zsh
SPACESHIP_PROMPT_ASYNC=false
```

To disable async for a specific section (example with git):

```zsh
SPACESHIP_GIT_ASYNC=false
```

Sources: [spaceship.zsh:112](), [lib/utils.zsh:84-90]()

## Architecture

The asynchronous processing system consists of several components working together:

```mermaid
flowchart TB
    A["spaceship::core::load_sections"] --> B["spaceship::is_section_async"]
    B --> C["spaceship::worker::load"]
    
    D["spaceship::worker::init"] --> E["async_start_worker"]
    E --> F["async_register_callback"]
    
    G["spaceship::core::start"] --> H["spaceship::core::refresh_section"]
    H -->|"Async Section"| I["spaceship::worker::run"]
    H -->|"Sync Section"| J["Direct Execution"]
    
    I --> K["Async Worker Process"]
    K --> L["spaceship::core::async_callback"]
    L --> M["spaceship::cache::set"]
    L --> N["spaceship::core::render"]
    
    J --> M
    M --> O["spaceship::section::render"]
```

Sources: [lib/core.zsh:1-174](), [lib/worker.zsh:1-69](), [lib/cache.zsh:1-32]()

### Core Components

1. **Worker Management**: The `worker.zsh` module provides a wrapper around the `zsh-async` library, managing asynchronous job execution.

2. **Job Processing**: Asynchronous jobs are queued and processed in a background worker, which executes section rendering code.

3. **Callback System**: When an async job is completed, a callback function is triggered to update the prompt.

4. **Caching**: Results from asynchronous operations are stored in a cache to avoid redundant processing.

5. **Prompt Redrawing**: The prompt is redrawn when new asynchronous data becomes available.

Sources: [lib/worker.zsh:1-69](), [lib/core.zsh:49-108](), [lib/cache.zsh:1-32]()

## Implementation Details

### Worker Initialization

The asynchronous worker is initialized during prompt setup and reinitialized when necessary, such as when changing directories or after command execution.

```mermaid
flowchart TD
    A["prompt_spaceship_setup"] --> B["Zsh Hooks Registration"]
    B --> C["prompt_spaceship_precmd"]
    C --> D["spaceship::worker::init"]
    D --> E["async_stop_worker"]
    E --> F["async_start_worker"]
    F --> G["async_worker_eval"]
    G --> H["async_register_callback"]
```

Sources: [spaceship.zsh:177-206](), [lib/hooks.zsh:32-51](), [lib/worker.zsh:35-47]()

### Section Processing Logic

When determining whether a section should be processed asynchronously:

1. The system first checks if the section is in the list of sections that must always be synchronous (user, dir, host, etc.).
2. It then verifies if global async rendering is enabled (`SPACESHIP_PROMPT_ASYNC=true`).
3. Finally, it looks for a section-specific configuration (`SPACESHIP_SECTION_ASYNC=true`).

```mermaid
flowchart TD
    A["spaceship::is_section_async"] --> B{"Is Section\nin Sync List?"}
    B -->|"Yes"| C["Return False\n(Process Synchronously)"]
    B -->|"No"| D{"Is Global Async\nEnabled?"}
    D -->|"No"| C
    D -->|"Yes"| E{"Is Section-specific\nAsync Enabled?"}
    E -->|"No"| C
    E -->|"Yes"| F["Return True\n(Process Asynchronously)"]
```

Sources: [lib/utils.zsh:64-91]()

### Async Callback Handling

When an asynchronous job completes, the callback system:

1. Updates the job counter to track completed jobs
2. Processes the job output
3. Updates the section cache with the new content
4. Triggers a prompt redraw if needed

Sources: [lib/core.zsh:49-108](), [lib/worker.zsh:30-33]()

### Caching Mechanism

The caching system uses an associative array to store section rendering results:

```mermaid
flowchart LR
    A["Async Job Completion"] --> B["spaceship::cache::set"]
    B --> C["Store in SPACESHIP_CACHE"]
    D["Prompt Rendering"] --> E["spaceship::cache::get"]
    E --> F["Retrieve from SPACESHIP_CACHE"]
    F --> G["spaceship::section::render"]
```

Sources: [lib/cache.zsh:1-32](), [lib/core.zsh:152-161]()

## Async Indicator Section

Spaceship includes a special `async` section that indicates when asynchronous jobs are running. This section can be included in the prompt to inform users that some sections are still being processed.

The `async` section provides visual feedback about background processing, appearing when asynchronous jobs are in progress and disappearing when all jobs are completed.

Sources: [spaceship.zsh:95](), [lib/core.zsh:84-92]()

## Performance Considerations

### Priority Management

The async worker automatically reduces its process priority to minimize impact on system performance:

```zsh
spaceship::worker::renice() {
  if command -v renice >/dev/null; then
    command renice +15 -p $$  # Lower CPU priority
  fi

  if command -v ionice >/dev/null; then
    command ionice -c 3 -p $$  # Lower I/O priority
  fi
}
```

This ensures that background processing doesn't interfere with foreground tasks.

Sources: [lib/worker.zsh:19-28]()

### Synchronous Fallbacks

Certain essential sections are always rendered synchronously to ensure prompt stability and responsiveness:

1. User information (`user`)
2. Current directory (`dir`) 
3. Hostname (`host`)
4. Execution time (`exec_time`)
5. Async indicator (`async`)
6. Line separator (`line_sep`)
7. Background jobs (`jobs`)
8. Exit code (`exit_code`)
9. Prompt character (`char`)

These sections are critical for basic prompt functionality and are excluded from asynchronous processing.

Sources: [lib/utils.zsh:67-77]()

## Error Handling

The async system includes error handling to recover from worker crashes:

1. The callback function checks for error codes that indicate worker crashes
2. If a worker has crashed, it attempts to reinitialize the worker
3. It then restarts all async jobs

When environment changes occur (like directory changes), the system automatically:
1. Flushes pending jobs
2. Updates the worker environment
3. Restarts relevant async operations

Sources: [lib/core.zsh:60-70](), [lib/hooks.zsh:62-68]()

## Example Usage Flow

Here's a typical flow of how asynchronous processing works in practice:

1. User enters a command and presses Enter
2. Command executes and completes
3. Prompt rendering begins with `prompt_spaceship_precmd`
4. Async worker is initialized with `spaceship::worker::init`
5. Sync sections are rendered immediately
6. Async sections are queued with `spaceship::worker::run`
7. Initial prompt is displayed with only sync sections
8. Async sections are processed in the background
9. As each async section completes, the prompt is updated
10. User can continue typing while the remaining sections render

This approach ensures that even when some operations (like Git status in large repositories) take significant time, the user can continue working without delay.

Sources: [lib/hooks.zsh:32-51](), [lib/core.zsh:38-48](), [lib/worker.zsh:62-69]()

---

# Page: Section API

# Section API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/homebrew.yml](.github/workflows/homebrew.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE.md](LICENSE.md)
- [docs/advanced/creating-section.md](docs/advanced/creating-section.md)
- [docs/api/section.md](docs/api/section.md)
- [docs/registry.md](docs/registry.md)
- [package.json](package.json)
- [sections/dir.zsh](sections/dir.zsh)
- [sections/exec_time.zsh](sections/exec_time.zsh)
- [sections/sudo.zsh](sections/sudo.zsh)
- [spaceship.zsh](spaceship.zsh)

</details>



The Section API is the core interface for creating, customizing, and managing sections in Spaceship Prompt. Sections are the modular components that display information in the prompt, such as current directory, git status, runtime versions, and more. This page documents the API for creating and using sections, including the section tuple format and rendering process.

For information about creating custom sections, see [Creating Custom Sections](#5).

## Section Concept

Sections are the building blocks of Spaceship Prompt's display. Each section is responsible for showing specific information when relevant. The prompt is composed of multiple sections arranged in an order defined by the user.

```mermaid
flowchart LR
    A["Configuration
    SPACESHIP_PROMPT_ORDER"]
    --> B["Section Loading"]
    B --> C["Section Cache"]
    
    subgraph "Section Execution Flow"
        D["Section Function"] --> E{"Enabled?"}
        E -->|"Yes"| F{"Relevant?"}
        F -->|"Yes"| G["Execute & Get Data"]
        G --> H["Format with Colors/Symbols"]
        H --> I["Return Section Tuple"]
        E -->|"No"| J["Return Empty"]
        F -->|"No"| J
    end
    
    I --> K["Rendered Prompt"]
```

Sources: [spaceship.zsh:41-103](), [sections/dir.zsh:24-74](), [sections/sudo.zsh:23-41]()

## Section Structure

Each section in Spaceship follows a consistent structure with standard configuration options and a section function.

### Standard Configuration Options

Every section typically defines the following configuration variables:

| Variable | Purpose | Example |
|----------|---------|---------|
| `SPACESHIP_<SECTION>_SHOW` | Whether to show the section | `SPACESHIP_DIR_SHOW=true` |
| `SPACESHIP_<SECTION>_PREFIX` | Text to display before the section | `SPACESHIP_DIR_PREFIX="in "` |
| `SPACESHIP_<SECTION>_SUFFIX` | Text to display after the section | `SPACESHIP_DIR_SUFFIX=" "` |
| `SPACESHIP_<SECTION>_SYMBOL` | Symbol to display before content | `SPACESHIP_SUDO_SYMBOL="↯"` |
| `SPACESHIP_<SECTION>_COLOR` | Color for the section content | `SPACESHIP_DIR_COLOR="cyan"` |
| `SPACESHIP_<SECTION>_ASYNC` | Whether to render the section asynchronously | `SPACESHIP_GIT_ASYNC=true` |

Sources: [sections/dir.zsh:10-18](), [sections/sudo.zsh:12-16](), [sections/exec_time.zsh:10-15]()

### Section Function

The section function is where the logic of what to display is implemented. These functions follow a common pattern:

```mermaid
flowchart TD
    A["spaceship_<section>()"] --> B{"SHOW is true?"}
    B -->|"No"| C["Return empty"]
    B -->|"Yes"| D{"Command exists?"}
    D -->|"No"| C
    D -->|"Yes"| E{"Relevant in context?"}
    E -->|"No"| C
    E -->|"Yes"| F["Get section data"]
    F --> G["Format section data"]
    G --> H["Call spaceship::section"]
    H --> I["Return formatted section"]
```

Sources: [sections/dir.zsh:24-74](), [sections/sudo.zsh:23-41]()

## Section API Functions

The Section API provides several key functions for defining and rendering sections.

### `spaceship::section`

The primary function for defining a section. It takes section parameters and content and transforms them into a data tuple for later rendering.

```
spaceship::section [--color color] [--prefix prefix] [--suffix suffix] [--symbol symbol] <content>
```

Parameters:
- `--color`: Color for displaying the content
- `--prefix`: Text to display before the content
- `--suffix`: Text to display after the content
- `--symbol`: Symbol to display before the content
- `<content>`: The actual content of the section

Sources: [docs/api/section.md:7-29]()

### `spaceship::section::v4`

This is an alias of `spaceship::section` with the same signature, designed for compatibility with version 4 of Spaceship Prompt.

```
spaceship::section::v4 [--color color] [--prefix prefix] [--suffix suffix] [--symbol symbol] <content>
```

Sources: [docs/api/section.md:32-49]()

### `spaceship::section::v3`

A compatibility function that mimics the Spaceship v3 section syntax for backward compatibility.

```
spaceship::section::v3 <color> [prefix] <content> [suffix]
```

Sources: [docs/api/section.md:52-82]()

### `spaceship::section::render`

Renders a section from a data tuple previously created with `spaceship::section`.

```
spaceship::section::render <data>
```

Sources: [docs/api/section.md:85-106]()

## Section Data Tuple Format

When a section is created using `spaceship::section`, the data is packed into a tuple format that allows for efficient storage and rendering.

```mermaid
classDiagram
    class "Section Tuple" {
        prefix: string
        content: string
        suffix: string
        color: string
        symbol: string
    }
    
    note for "Section Tuple" "Example: dir section tuple might contain:
    - prefix: 'in '
    - content: '~/projects/spaceship'
    - suffix: ' '
    - color: 'cyan'
    - symbol: ''"
```

This tuple format is processed during rendering to apply the appropriate formatting and coloring based on user configuration.

Sources: [docs/api/section.md:7-29](), [docs/api/section.md:85-106]()

## Section Processing Flow

When the prompt is rendered, each section goes through a specific processing flow:

```mermaid
flowchart TD
    A["SPACESHIP_PROMPT_ORDER"] --> B["Load Each Section"]
    B --> C{"Section Enabled?"}
    C -->|"No"| D["Skip Section"]
    C -->|"Yes"| E{"Async Enabled?"}
    
    E -->|"No"| F["Synchronous Processing"]
    E -->|"Yes"| G["Queue for Async Processing"]
    
    F --> H["Execute Section Logic"]
    G --> I["Execute in Background Worker"]
    
    H --> J["Create Section Tuple"]
    I --> K["Store Result in Cache"]
    
    J --> L["Render Section"]
    K --> M["Trigger Prompt Redraw"]
    M --> L
    
    L --> N["Combine with Other Sections"]
    N --> O["Final Prompt"]
```

Sources: [spaceship.zsh:171-214](), [docs/api/section.md:85-106]()

## Creating a Section

To create a section, you need to:

1. Define configuration variables with default values
2. Create a section function that follows the naming convention `spaceship_<section_name>`
3. Implement the section logic to determine when and what to display
4. Use `spaceship::section` to format and return the section data

Here's a template for creating a section:

```zsh
# Configuration
SPACESHIP_EXAMPLE_SHOW="${SPACESHIP_EXAMPLE_SHOW=true}"
SPACESHIP_EXAMPLE_PREFIX="${SPACESHIP_EXAMPLE_PREFIX="with "}"
SPACESHIP_EXAMPLE_SUFFIX="${SPACESHIP_EXAMPLE_SUFFIX="$SPACESHIP_PROMPT_DEFAULT_SUFFIX"}"
SPACESHIP_EXAMPLE_SYMBOL="${SPACESHIP_EXAMPLE_SYMBOL="🔍 "}"
SPACESHIP_EXAMPLE_COLOR="${SPACESHIP_EXAMPLE_COLOR="blue"}"

# Section
spaceship_example() {
  # Return if the section is disabled
  [[ $SPACESHIP_EXAMPLE_SHOW == false ]] && return
  
  # Check for required commands
  spaceship::exists example_command || return
  
  # Check if relevant to current context
  local is_example_context="$(spaceship::upsearch example.conf)"
  [[ -z "$is_example_context" ]] && return
  
  # Get data for the section
  local example_status="$(example_command --get-status)"
  
  # Return if no meaningful data
  [[ -z "$example_status" ]] && return
  
  # Display the section
  spaceship::section::v4 \
    --color "$SPACESHIP_EXAMPLE_COLOR" \
    --prefix "$SPACESHIP_EXAMPLE_PREFIX" \
    --suffix "$SPACESHIP_EXAMPLE_SUFFIX" \
    --symbol "$SPACESHIP_EXAMPLE_SYMBOL" \
    "$example_status"
}
```

Sources: [docs/advanced/creating-section.md:59-125](), [sections/dir.zsh:24-74](), [sections/sudo.zsh:23-41]()

## Section Order and Registration

Sections are displayed in the order specified in the `SPACESHIP_PROMPT_ORDER` array. To add a custom section to the prompt, you need to:

1. Create the section function as described above
2. Add the section name to the `SPACESHIP_PROMPT_ORDER` array in your configuration

```zsh
# Default order
SPACESHIP_PROMPT_ORDER=(
  time           # Time stamps section
  user           # Username section
  dir            # Current directory section
  host           # Hostname section
  git            # Git section
  # ... other sections
  line_sep       # Line break
  char           # Prompt character
)

# Adding a custom section
SPACESHIP_PROMPT_ORDER=(
  time
  user
  dir
  host
  git
  example        # Your custom section
  # ... other sections
  line_sep
  char
)
```

Sources: [spaceship.zsh:41-103]()

## Asynchronous Sections

For sections that might take time to execute (like querying git status or external APIs), Spaceship provides asynchronous processing to avoid blocking the prompt.

```mermaid
flowchart LR
    A["Section Function"] --> B{"Async Enabled?"}
    B -->|"No"| C["Execute Synchronously"]
    B -->|"Yes"| D["Queue Async Task"]
    
    D --> E["Background Worker"]
    E --> F["Process Task"]
    F --> G["Store Result"]
    G --> H["Update Prompt"]
    
    C --> I["Return Immediately"]
```

To make a section asynchronous:

1. Add an `ASYNC` configuration variable:
   ```zsh
   SPACESHIP_EXAMPLE_ASYNC="${SPACESHIP_EXAMPLE_ASYNC=true}"
   ```

2. Use the async capability in the section function:
   ```zsh
   # Use is_async utility to check if section should render asynchronously
   if spaceship::is_async && [[ $SPACESHIP_EXAMPLE_ASYNC == true ]]; then
     # This code runs asynchronously
     # ...
   else
     # This code runs synchronously
     # ...
   fi
   ```

Sources: [docs/api/section.md:85-106](), [sections/exec_time.zsh:10-15]()

## Extending with Custom Sections

Spaceship Prompt allows for easy extension with custom sections that can be shared with others. You can create external sections and add them to the registry.

The recommended approach is to:

1. Create a separate repository for your section following the conventions above
2. Share it with the community by adding it to the Spaceship registry

See [Creating Custom Sections](#5) for a detailed guide on creating and sharing custom sections.

Sources: [docs/advanced/creating-section.md:1-127](), [docs/registry.md:1-19]()

## Best Practices for Section Development

When developing sections for Spaceship Prompt, follow these best practices:

1. **Keep it minimal**: Only show information that is valuable and changes frequently enough to be worth including in the prompt
2. **Be contextual**: Only display sections when they're relevant to the current directory or environment
3. **Stay efficient**: Use asynchronous processing for heavy operations
4. **Follow naming conventions**: Use consistent naming for options: `SPACESHIP_<SECTION>_<OPTION>`
5. **Provide sensible defaults**: Make sections work out of the box without configuration
6. **Allow customization**: Make color, symbol, prefix, and suffix configurable

Sources: [docs/advanced/creating-section.md:7-46](), [CONTRIBUTING.md:8-14]()

---

# Page: Installation and Configuration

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

# Page: Installation Methods

# Installation Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [Makefile](Makefile)
- [README.md](README.md)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/index.md](docs/index.md)
- [scripts/install](scripts/install)
- [scripts/tests](scripts/tests)
- [scripts/uninstall](scripts/uninstall)

</details>



This page provides a comprehensive guide to the various methods for installing Spaceship Prompt on your system. It covers all official installation approaches, from package managers to plugin managers to manual installation, helping you choose the most appropriate method for your environment.

For information about configuring Spaceship after installation, see [Configuration Options](#3.2).

## Requirements

Before proceeding with any installation method, ensure your system meets these prerequisites:

- [Zsh](http://www.zsh.org/) version 5.2 or newer
- A [Powerline Font](https://github.com/powerline/fonts) or [Nerd Font](https://www.nerdfonts.com/) installed and configured in your terminal

You can verify these requirements with the following commands:

```zsh
# Check Zsh version
echo $ZSH_VERSION  # Should be 5.2 or higher

# Test if Powerline fonts are working
echo -e "\xee\x82\xa0"  # Should display an icon, not gibberish
```

Sources: [docs/getting-started.md:8-16](), [README.md:94-102]()

## Installation Method Selection

Spaceship Prompt offers multiple installation methods to accommodate different user preferences and environments. The following diagram helps you decide which method is appropriate for your setup:

```mermaid
flowchart TD
    A["Select Installation Method"] --> B{"Using a package manager?"}
    B -->|"Yes"| C{"Which one?"}
    B -->|"No"| D{"Using a Zsh plugin manager?"}
    
    C -->|"Homebrew"| E["Homebrew Installation"]
    C -->|"npm"| F["npm Installation"]
    C -->|"Arch/AUR"| G["AUR Installation"]
    
    D -->|"Yes"| H{"Which one?"}
    D -->|"No"| I["Manual Installation"]
    
    H -->|"Oh-My-Zsh"| J["Oh-My-Zsh Installation"]
    H -->|"prezto"| K["prezto Installation"]
    H -->|"zim"| L["zim Installation"]
    H -->|"antigen"| M["antigen Installation"]
    H -->|"antibody"| N["antibody Installation"]
    H -->|"zinit"| O["zinit Installation"]
    H -->|"zgen"| P["zgen Installation"]
    H -->|"zplug"| Q["zplug Installation"]
    H -->|"sheldon"| R["sheldon Installation"]
```

Sources: [README.md:106-256](), [docs/getting-started.md:20-184]()

## Installation Flow

Regardless of the installation method you choose, all paths eventually lead to sourcing the `spaceship.zsh` file. The following diagram illustrates the general installation and initialization process:

```mermaid
flowchart LR
    A["Installation Method"] --> B["Source spaceship.zsh"]
    B --> C["Load Default Configuration"]
    C --> D{"User Config Exists?"}
    D -->|"Yes"| E["Load User Configuration"]
    D -->|"No"| F["Use Defaults"]
    E --> G["Initialize Prompt"]
    F --> G
    G --> H["Register Zsh Hooks"]
    H --> I["Render Prompt"]
```

Sources: [README.md:104-256]()

## Package Manager Installation

### Homebrew

Homebrew provides a straightforward way to install Spaceship Prompt on macOS and Linux systems that have Homebrew installed.

1. Install Spaceship:
   ```zsh
   brew install spaceship
   ```

2. Add the initialization to your `.zshrc`:
   ```zsh
   echo "source $(brew --prefix)/opt/spaceship/spaceship.zsh" >>! ~/.zshrc
   ```

Sources: [README.md:110-120](), [docs/getting-started.md:45-62]()

### npm

If you prefer using Node.js package managers:

1. Install Spaceship globally:
   ```zsh
   npm install -g spaceship-prompt
   ```

2. The installation process will prompt you to add the necessary initialization code to your `.zshrc` file.

Sources: [README.md:141-148](), [docs/getting-started.md:82-92]()

### Arch Linux (AUR)

For Arch Linux users, Spaceship is available in the AUR:

1. Install using an AUR helper like `yay`:
   ```zsh
   yay -S spaceship-prompt
   ```

2. Alternatively, install manually from AUR:
   ```zsh
   git clone https://aur.archlinux.org/spaceship-prompt.git
   cd spaceship-prompt
   makepkg -si
   ```

Sources: [README.md:238-255](), [docs/getting-started.md:169-184]()

## Plugin Manager Installation

### Oh-My-Zsh

If you're using Oh-My-Zsh, you can install Spaceship as a theme:

1. Clone the repository:
   ```zsh
   git clone https://github.com/spaceship-prompt/spaceship-prompt.git "$ZSH_CUSTOM/themes/spaceship-prompt" --depth=1
   ```

2. Create a symbolic link to the theme file:
   ```zsh
   ln -s "$ZSH_CUSTOM/themes/spaceship-prompt/spaceship.zsh-theme" "$ZSH_CUSTOM/themes/spaceship.zsh-theme"
   ```

3. Set `ZSH_THEME="spaceship"` in your `.zshrc` file.

Sources: [README.md:124-137](), [docs/getting-started.md:66-78]()

### Other Plugin Managers

The following table summarizes installation commands for various Zsh plugin managers:

| Plugin Manager | Installation Command |
|----------------|----------------------|
| prezto | Enable `contrib-prompt` module and set `zstyle ':prezto:module:prompt' theme 'spaceship'` |
| zim | Add `zmodule spaceship-prompt/spaceship-prompt --name spaceship --no-submodules` to `.zimrc` |
| antigen | Add `antigen theme spaceship-prompt/spaceship-prompt` to `.zshrc` |
| antibody | Add `antibody bundle spaceship-prompt/spaceship-prompt` to `.zshrc` |
| zinit | Add `zinit light spaceship-prompt/spaceship-prompt` to `.zshrc` |
| zgen | Add `zgen load spaceship-prompt/spaceship-prompt spaceship` to `.zshrc` |
| zplug | Add `zplug "spaceship-prompt/spaceship-prompt", use:spaceship.zsh, from:github, as:theme` to `.zshrc` |
| sheldon | Add to `plugins.toml` or run `sheldon add spaceship --github spaceship-prompt/spaceship-prompt` |

Sources: [README.md:153-235](), [docs/getting-started.md:94-166]()

## Manual Installation

If you prefer not to use a package or plugin manager, you can install Spaceship manually:

1. Clone the repository:
   ```zsh
   mkdir -p "$HOME/.zsh"
   git clone --depth=1 https://github.com/spaceship-prompt/spaceship-prompt.git "$HOME/.zsh/spaceship"
   ```

2. Add the following to your `.zshrc`:
   ```zsh
   source "$HOME/.zsh/spaceship/spaceship.zsh"
   ```

Sources: [README.md:258-276](), [docs/getting-started.md:24-41](), [scripts/install:1-14]()

## The Integration Landscape

The following diagram illustrates how Spaceship integrates with different components of the Zsh ecosystem:

```mermaid
flowchart TD
    A["Spaceship Prompt"] --> B["spaceship.zsh"]
    
    subgraph "Package Managers"
        C["Homebrew"]
        D["npm"]
        E["AUR"]
    end
    
    subgraph "Plugin Managers"
        F["Oh-My-Zsh"]
        G["prezto"]
        H["zim"]
        I["antigen"]
        J["zinit/others"]
    end
    
    C --> B
    D --> B
    E --> B
    F --> B
    G --> B
    H --> B
    I --> B
    J --> B
    
    B --> K["Zsh"]
    K --> L["Terminal"]
```

Sources: [README.md:104-256](), [docs/getting-started.md:20-184]()

## Verification

After installation, you should see the Spaceship prompt when you open a new terminal session or source your `.zshrc` file:

```zsh
source ~/.zshrc
```

If the prompt doesn't appear correctly, check:

1. That your terminal is using the correct font
2. That Zsh is properly configured
3. That there are no errors in your `.zshrc` file
4. That the installation commands completed successfully

## Uninstallation

To uninstall Spaceship, you need to:

1. Remove the source line from your `.zshrc` file
2. If installed via a package manager, use the corresponding removal command
3. If installed manually or via a plugin manager, remove the cloned directory

The specific uninstallation command will depend on your installation method.

Sources: [scripts/uninstall:1-11](), [Makefile:24-26]()

## Troubleshooting

If you encounter issues during installation, consider:

- Checking your Zsh version
- Verifying your terminal's font configuration
- Examining any error messages
- Consulting the [Discord community](https://discord.gg/NTQWz8Dyt9) or [GitHub issues](https://github.com/spaceship-prompt/spaceship-prompt/issues)

For specific plugin manager issues, refer to their respective documentation for troubleshooting steps.

Sources: [README.md:311-317](), [docs/getting-started.md:201-207]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE.md](LICENSE.md)
- [docs/config/prompt.md](docs/config/prompt.md)
- [docs/registry/internal.json](docs/registry/internal.json)
- [docs/sections/uv.md](docs/sections/uv.md)
- [mkdocs.yml](mkdocs.yml)
- [package.json](package.json)
- [requirements.txt](requirements.txt)
- [sections/dir.zsh](sections/dir.zsh)
- [sections/exec_time.zsh](sections/exec_time.zsh)
- [sections/sudo.zsh](sections/sudo.zsh)
- [spaceship.zsh](spaceship.zsh)

</details>



This page documents all configuration options available in Spaceship Prompt. It covers how to customize the appearance and behavior of the prompt, including global settings and section-specific options. For information about loading custom sections, see [Loading Custom Sections](#3.3).

## Configuration Overview

Spaceship Prompt is highly customizable through environment variables. These variables follow a consistent naming pattern and can be set in your `.zshrc` file before sourcing Spaceship.

```mermaid
flowchart TD
    A["User Configuration
    (.zshrc)"] --> B["Default Configuration
    (spaceship.zsh)"]
    B --> C["Prompt Rendering"]
    C --> D["Sections Loading"]
    D --> E["Section Rendering"]
    
    F["Environment Variables
    SPACESHIP_*"] --> A
    F --> B
```

Sources: [spaceship.zsh:37-120]()

## Configuration Structure

Spaceship configuration variables follow this pattern:

```
SPACESHIP_<SECTION>_<OPTION>
```

For example:
- `SPACESHIP_PROMPT_ADD_NEWLINE` - Global option for adding newlines
- `SPACESHIP_DIR_COLOR` - Section-specific option for directory color

```mermaid
flowchart LR
    A["SPACESHIP_"] --> B["SECTION_"]
    A --> D["PROMPT_"]
    B --> C["OPTION"]
    D --> E["OPTION"]
    
    subgraph "Global Options"
        D --> E
    end
    
    subgraph "Section Options"
        B --> C
    end
```

Sources: [spaceship.zsh:112-120](), [sections/dir.zsh:10-18](), [sections/sudo.zsh:12-16]()

## Global Prompt Options

These options control the overall behavior and appearance of the prompt.

| Variable | Default | Description |
|----------|---------|-------------|
| `SPACESHIP_PROMPT_ASYNC` | `true` | Render prompt asynchronously |
| `SPACESHIP_PROMPT_ADD_NEWLINE` | `true` | Add newline before prompt |
| `SPACESHIP_PROMPT_SEPARATE_LINE` | `true` | Make prompt span across two lines |
| `SPACESHIP_PROMPT_FIRST_PREFIX_SHOW` | `false` | Show prefix for first section |
| `SPACESHIP_RPROMPT_FIRST_PREFIX_SHOW` | `false` | Show prefix for first section in right prompt |
| `SPACESHIP_PROMPT_PREFIXES_SHOW` | `true` | Show prefixes for all sections |
| `SPACESHIP_PROMPT_SUFFIXES_SHOW` | `true` | Show suffixes for all sections |
| `SPACESHIP_PROMPT_DEFAULT_PREFIX` | `via·` | Default prefix for sections |
| `SPACESHIP_PROMPT_DEFAULT_SUFFIX` | ` ` (space) | Default suffix for sections |

Sources: [spaceship.zsh:112-120](), [docs/config/prompt.md:125-166]()

### Prompt Appearance Control

```mermaid
flowchart LR
    A["Spaceship Prompt"] --> B["First Line"]
    A --> C["Second Line"]
    
    B --> D["Prefix"] --> E["Section 1"] --> F["Suffix"]
    F --> G["Prefix"] --> H["Section 2"] --> I["Suffix"]
    I --> J["..."]
    
    C --> K["Prefix"] --> L["Prompt Character"] --> M["Suffix"]
    
    classDef config stroke-dasharray: 5 5
    class D,F,G,I,K,M config
```

Sources: [docs/config/prompt.md:11-19](), [spaceship.zsh:112-120]()

## Section Order Configuration

The `SPACESHIP_PROMPT_ORDER` and `SPACESHIP_RPROMPT_ORDER` variables control which sections appear in the prompt and in what order.

### Main Prompt Order

```zsh
SPACESHIP_PROMPT_ORDER=(
  time           # Time stamps section
  user           # Username section
  dir            # Current directory section
  host           # Hostname section
  git            # Git section (git_branch + git_status)
  # ... other sections
  line_sep       # Line break
  char           # Prompt character
)
```

### Right Prompt Order

```zsh
SPACESHIP_RPROMPT_ORDER=(
  # Empty by default
)
```

You can modify these arrays to customize which sections appear and their order. You can also use the CLI commands to manage sections:

```zsh
# Remove a section
spaceship remove git

# Add a section
spaceship add git
```

Sources: [spaceship.zsh:41-103](), [spaceship.zsh:105-109](), [docs/config/prompt.md:34-115]()

## Section Configuration Pattern

Each section follows a consistent configuration pattern with these common options:

```mermaid
flowchart LR
    A["Section"] --> B["SHOW (boolean)"]
    A --> C["PREFIX (string)"]
    A --> D["SUFFIX (string)"]
    A --> E["SYMBOL (string)"]
    A --> F["COLOR (string)"]
    A --> G["Section-specific options"]
```

Sources: [sections/dir.zsh:10-18](), [sections/sudo.zsh:12-16](), [sections/exec_time.zsh:10-15]()

### Standard Section Options

For each section, the following options are typically available:

| Option | Purpose | Example |
|--------|---------|---------|
| `SPACESHIP_<SECTION>_SHOW` | Enable/disable the section | `SPACESHIP_GIT_SHOW=true` |
| `SPACESHIP_<SECTION>_PREFIX` | Text appearing before the section | `SPACESHIP_DIR_PREFIX="in "` |
| `SPACESHIP_<SECTION>_SUFFIX` | Text appearing after the section | `SPACESHIP_DIR_SUFFIX=" "` |
| `SPACESHIP_<SECTION>_SYMBOL` | Symbol representing the section | `SPACESHIP_NODE_SYMBOL="⬢ "` |
| `SPACESHIP_<SECTION>_COLOR` | Color for the section | `SPACESHIP_DIR_COLOR="cyan"` |
| `SPACESHIP_<SECTION>_ASYNC` | Render section asynchronously | `SPACESHIP_GIT_ASYNC=true` |

Sources: [sections/dir.zsh:10-18](), [sections/sudo.zsh:12-16](), [sections/uv.md:16-24]()

## Asynchronous Rendering

Spaceship can render sections asynchronously to improve performance. This is controlled by:

- `SPACESHIP_PROMPT_ASYNC` - Global setting for async rendering
- `SPACESHIP_<SECTION>_ASYNC` - Section-specific async setting

When sections are rendered asynchronously, the prompt appears immediately while time-consuming operations (like Git status) run in the background. The [`async` section](../sections/async.md) is shown as a placeholder until asynchronous sections complete.

```mermaid
sequenceDiagram
    participant User
    participant Prompt
    participant SyncSections
    participant AsyncWorker
    participant AsyncSections
    
    User->>Prompt: Press Enter
    Prompt->>SyncSections: Render immediately
    Prompt->>AsyncWorker: Queue async sections
    Prompt->>User: Display prompt with sync sections
    AsyncWorker->>AsyncSections: Process in background
    AsyncSections->>Prompt: Return results
    Prompt->>User: Update prompt with async results
```

Sources: [spaceship.zsh:112](), [docs/config/prompt.md:142-150]()

## Built-in Section Configuration

Below are examples of configuration options for some key built-in sections. Each section has its own set of options tailored to its functionality.

### Directory Section

```zsh
SPACESHIP_DIR_SHOW=true           # Show directory section
SPACESHIP_DIR_PREFIX="in "        # Prefix before directory section
SPACESHIP_DIR_SUFFIX=" "          # Suffix after directory section
SPACESHIP_DIR_TRUNC=3             # Number of directories to show
SPACESHIP_DIR_TRUNC_REPO=true     # Show only the root directory of a Git repo
SPACESHIP_DIR_COLOR="cyan"        # Color of the directory section
SPACESHIP_DIR_LOCK_SYMBOL=" "    # Symbol displayed when directory is not writable
SPACESHIP_DIR_LOCK_COLOR="red"    # Color of the lock symbol
```

Sources: [sections/dir.zsh:10-18]()

### Execution Time Section

```zsh
SPACESHIP_EXEC_TIME_SHOW=true     # Show execution time section
SPACESHIP_EXEC_TIME_PREFIX="took " # Prefix before execution time
SPACESHIP_EXEC_TIME_SUFFIX=" "     # Suffix after execution time
SPACESHIP_EXEC_TIME_COLOR="yellow" # Color of execution time section
SPACESHIP_EXEC_TIME_ELAPSED=2      # Minimum execution time to display (seconds)
SPACESHIP_EXEC_TIME_PRECISION=1    # Number of decimal places to show
```

Sources: [sections/exec_time.zsh:10-15]()

### Sudo Section

```zsh
SPACESHIP_SUDO_SHOW=false         # Hide sudo section by default
SPACESHIP_SUDO_PREFIX=""          # No prefix for sudo section
SPACESHIP_SUDO_SUFFIX=" "         # Suffix after sudo section
SPACESHIP_SUDO_SYMBOL="↯"         # Symbol for sudo section
SPACESHIP_SUDO_COLOR="yellow"     # Color of sudo section
```

Sources: [sections/sudo.zsh:12-16]()

## Section Anatomy

This diagram illustrates how a typical section is structured and how configuration options affect its appearance:

```mermaid
flowchart LR
    A["SPACESHIP_SECTION_PREFIX"] --> B["SPACESHIP_SECTION_SYMBOL"]
    B --> C["Content (determined by section logic)"]
    C --> D["SPACESHIP_SECTION_SUFFIX"]
    
    style A text-align:left
    style B text-align:left
    style C text-align:left
    style D text-align:left
    
    subgraph "Example: Node.js section"
        E["via "] --> F["⬢ "]
        F --> G["v16.14.0"]
        G --> H[" "]
    end
```

Sources: [docs/config/prompt.md:11-19]()

## Setting Configuration Options

To configure Spaceship, set the desired variables in your `.zshrc` file before sourcing Spaceship:

```zsh
# Configure Spaceship
SPACESHIP_PROMPT_ADD_NEWLINE=false
SPACESHIP_PROMPT_SEPARATE_LINE=false
SPACESHIP_DIR_TRUNC=2
SPACESHIP_GIT_SYMBOL=""

# Load Spaceship
source "/path/to/spaceship.zsh"
```

Alternatively, you can create a dedicated configuration file in either:
- `~/.spaceshiprc.zsh`
- `~/.config/spaceship.zsh`

Sources: [docs/config/prompt.md:4-9]()

## Customizing Colors

Spaceship sections can be colored using:

- Basic terminal colors: `black`, `red`, `green`, `yellow`, `blue`, `magenta`, `cyan`, `white`
- Color codes: numbers from `0` to `255` (requires 256-color terminal support)

Example:
```zsh
# Set directory section to bright magenta
SPACESHIP_DIR_COLOR="magenta"

# Set Git section to color code 39 (a shade of blue)
SPACESHIP_GIT_COLOR="39"
```

Sources: [docs/config/prompt.md:30-32]()

## Section Types and Rendering

Spaceship sections are either synchronous or asynchronous:

```mermaid
flowchart TD
    A["Spaceship Section"] --> B["Synchronous"]
    A --> C["Asynchronous (SPACESHIP_SECTION_ASYNC=true)"]
    
    B --> D["Rendered immediately"]
    C --> E["Rendered in background"]
    E --> F["Updates prompt when complete"]
    
    subgraph "Sync Section Flow"
        G["Check SPACESHIP_SECTION_SHOW"] --> H["Check relevance"]
        H --> I["Get section data"]
        I --> J["Format with colors"]
        J --> K["Return to prompt"]
    end
```

Sources: [docs/config/prompt.md:142-150]()

## Configuration Location

Spaceship looks for configuration in these locations (in order of precedence):

1. Environment variables set in `.zshrc`
2. `~/.spaceshiprc.zsh`
3. `~/.config/spaceship.zsh`
4. Default values in `spaceship.zsh`

This allows for flexible configuration management based on your preferences.

Sources: [spaceship.zsh:37-120]()

---

# Page: Built-in Sections

# Built-in Sections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE.md](LICENSE.md)
- [package.json](package.json)
- [sections/aws.zsh](sections/aws.zsh)
- [sections/battery.zsh](sections/battery.zsh)
- [sections/conda.zsh](sections/conda.zsh)
- [spaceship.zsh](spaceship.zsh)

</details>



Spaceship Prompt comes with a comprehensive set of built-in sections that display information about your environment, tools, and current status. These modular components are the core building blocks of your prompt, providing valuable context while you work. This page documents all the standard sections included with Spaceship Prompt, their configuration options, and how they work together.

For information about creating your own custom sections, see [Creating Custom Sections](#5).

## Section Architecture

Each section in Spaceship is an independent module that checks specific conditions, gathers relevant data, and formats it for display in your prompt. Sections are processed according to the order defined in your configuration.

```mermaid
flowchart TD
    A["SPACESHIP_PROMPT_ORDER"] --> B["Section Loading"]
    B --> C["Section Cache"]
    
    subgraph "Section Execution Flow"
        K["Section Function"] --> L{"Enabled?"}
        L -->|Yes| M{"Relevant?"}
        M -->|Yes| N["Execute & Get Data"]
        N --> O["Format with Colors/Symbols"]
        O --> P["Return to Prompt"]
        L -->|No| Q["Return Empty"]
        M -->|No| Q
    end
    
    subgraph "Core Sections"
        D["User"] --> J{"spaceship::section"}
        E["Directory"] --> J
        F["Git"] --> J
        G["Node.js"] --> J
        H["Docker"] --> J
        I["...Others"] --> J
    end
    
    J --> R["Rendered Prompt"]
    P --> J
```

Sources: [spaceship.zsh:40-103](), [sections/battery.zsh:30-109]()

### Section Signature

Each built-in section follows a common structure:

1. **Configuration variables** - Default settings with a prefix matching the section name
2. **Section function** - Core logic that determines when and how to display the section
3. **Output formatting** - Using the `spaceship::section` function to render the output

```mermaid
classDiagram
    class "Section Module" {
        SPACESHIP_SECTION_SHOW
        SPACESHIP_SECTION_ASYNC
        SPACESHIP_SECTION_PREFIX
        SPACESHIP_SECTION_SUFFIX
        SPACESHIP_SECTION_SYMBOL
        SPACESHIP_SECTION_COLOR
        spaceship_section() function
    }
    
    note for "Section Module" "Each section follows the same standard pattern\nAllowing for consistent configuration and behavior"
```

Sources: [sections/battery.zsh:1-42](), [sections/aws.zsh:1-38](), [sections/conda.zsh:1-42]()

## Default Section Order

Spaceship includes a default set of sections in a specific order. This order can be customized by defining your own `SPACESHIP_PROMPT_ORDER` array. Here's the default order as defined in the core configuration:

| Position | Section | Description |
|----------|---------|-------------|
| 1 | time | Timestamp display |
| 2 | user | Current username |
| 3 | dir | Current directory |
| 4 | host | Hostname information |
| 5 | git | Git branch, status, and commit |
| ... | ... | ... |
| 51 | char | Prompt character |

The complete list includes over 50 potential sections (see [spaceship.zsh:42-102]() for the full order).

Sources: [spaceship.zsh:41-103]()

## Section Categories

Built-in sections can be grouped into several logical categories:

### User Interface Sections

These sections display basic information about your terminal session:

| Section | Description |
|---------|-------------|
| time | Shows current timestamp |
| user | Displays username |
| dir | Shows current directory |
| host | Shows hostname |
| line_sep | Adds a line break in the prompt |
| char | The prompt character |
| jobs | Background jobs indicator |
| exit_code | Displays exit code of last command |
| exec_time | Shows execution time of last command |
| sudo | Indicates sudo credentials |

Sources: [spaceship.zsh:43-46](), [spaceship.zsh:95-101]()

### Version Control Sections

Sections related to version control systems:

| Section | Description |
|---------|-------------|
| git | Git information (branch, status, commit) |
| hg | Mercurial information |

Sources: [spaceship.zsh:47-48]()

### Programming Language Sections

These sections display version information for programming language environments:

| Section | Description |
|---------|-------------|
| node | Node.js version |
| bun | Bun version |
| deno | Deno version |
| ruby | Ruby version |
| python | Python version |
| red | Red language version |
| elm | Elm version |
| elixir | Elixir version |
| swift | Swift version |
| golang | Go version |
| perl | Perl version |
| php | PHP version |
| rust | Rust version |
| haskell | Haskell version |
| scala | Scala version |
| kotlin | Kotlin version |
| java | Java version |
| lua | Lua version |
| dart | Dart version |
| julia | Julia version |
| crystal | Crystal version |
| dotnet | .NET version |
| ocaml | OCaml version |
| vlang | V language version |
| zig | Zig version |
| purescript | PureScript version |
| erlang | Erlang version |
| gleam | Gleam version |

Sources: [spaceship.zsh:50-72](), [spaceship.zsh:80-86]()

### Cloud and Container Sections

These sections provide information about cloud platforms and containerization:

| Section | Description |
|---------|-------------|
| docker | Docker status |
| docker_compose | Docker Compose status |
| aws | AWS profile |
| gcloud | Google Cloud Platform configuration |
| azure | Azure information |
| kubectl | Kubernetes context |
| terraform | Terraform workspace |
| pulumi | Pulumi stack |
| ibmcloud | IBM Cloud CLI |

Sources: [spaceship.zsh:72-77](), [spaceship.zsh:87-91]()

### Environment Sections

Sections related to development environments:

| Section | Description |
|---------|-------------|
| venv | Python virtualenv |
| conda | Conda environment |
| uv | UV Python environment |
| package | Package version from package.json and similar files |
| xcode | Xcode version |
| nix_shell | Nix Shell information |
| gnu_screen | GNU Screen session |

Sources: [spaceship.zsh:77-80](), [spaceship.zsh:49](), [spaceship.zsh:58](), [spaceship.zsh:92-93]()

## Common Configuration Options

All sections support a set of common configuration options:

| Option | Description | Default |
|--------|-------------|---------|
| SPACESHIP_SECTION_SHOW | Whether to display the section | true |
| SPACESHIP_SECTION_ASYNC | Whether to render the section asynchronously | varies by section |
| SPACESHIP_SECTION_PREFIX | Text displayed before the section | "via " |
| SPACESHIP_SECTION_SUFFIX | Text displayed after the section | " " |
| SPACESHIP_SECTION_SYMBOL | Symbol displayed at the beginning of the section | varies by section |
| SPACESHIP_SECTION_COLOR | Color of the section | varies by section |

*(Replace "SECTION" with the uppercase section name, e.g., "BATTERY", "AWS", etc.)*

Sources: [sections/battery.zsh:8-25](), [sections/aws.zsh:9-16](), [sections/conda.zsh:9-17]()

## Section Execution Logic

When Spaceship renders the prompt, each section follows this flow:

1. Check if the section is enabled (`SPACESHIP_SECTION_SHOW`)
2. Check if the corresponding tool/language/feature is available
3. Gather relevant data if conditions are met
4. Format the output with the configured color, prefix, suffix, and symbol
5. Return the formatted section to be included in the prompt

```mermaid
flowchart LR
    A["Section Function"] --> B{"SHOW == true?"}
    B -->|No| C["Return nothing"]
    B -->|Yes| D{"Tool/Context\nAvailable?"}
    D -->|No| C
    D -->|Yes| E["Gather Data"]
    E --> F["Format with\nspaceship::section"]
    F --> G["Return Formatted\nOutput"]
```

Sources: [sections/battery.zsh:36-108](), [sections/aws.zsh:23-38](), [sections/conda.zsh:24-42]()

## Asynchronous Rendering

Many sections support asynchronous rendering to keep your prompt responsive even when gathering data might be slow (like Git status in large repositories). Sections that support this have a `SPACESHIP_SECTION_ASYNC` option.

```mermaid
sequenceDiagram
    participant Prompt as "Prompt Rendering"
    participant Section as "Section Function"
    participant Async as "Async Worker"
    participant Cache as "Section Cache"
    
    Prompt->>Section: Call section
    alt SECTION_ASYNC == true
        Section->>Async: Delegate to async worker
        Async->>Cache: Store result
        Section-->>Prompt: Return initial/cached value
        Async-->>Prompt: Trigger redraw when complete
    else SECTION_ASYNC == false
        Section->>Prompt: Return synchronous value
    end
```

Sources: [spaceship.zsh:112](), [sections/battery.zsh:19](), [sections/aws.zsh:12](), [sections/conda.zsh:12]()

## Using Sections Effectively

Here are some tips for using built-in sections effectively:

1. **Customize the order**: Rearrange sections in `SPACESHIP_PROMPT_ORDER` to prioritize what's important to you
2. **Toggle sections**: Disable sections you don't need by setting `SPACESHIP_SECTION_SHOW=false`
3. **Adjust async behavior**: For slow sections, ensure `SPACESHIP_SECTION_ASYNC=true` to maintain prompt responsiveness
4. **Customize appearance**: Each section has its own color, symbol, prefix, and suffix that can be customized

## Recent Additions

Based on the changelog, some recently added sections include:

- Gleam (v4.17.0)
- Red (v4.15.0)
- Git commit (v4.16.0)
- Lua (v4.5.0)
- Dart (v4.6.0)
- Crystal (v4.5.0)
- Deno (v4.5.0)

Sources: [CHANGELOG.md:14-23](), [CHANGELOG.md:49-50](), [CHANGELOG.md:269-270](), [CHANGELOG.md:292-293]()

## Example Section Implementation

To understand how sections work internally, here's a simplified view of the battery section implementation:

1. Configuration variables define appearance and behavior:
```
SPACESHIP_BATTERY_SHOW="true"
SPACESHIP_BATTERY_ASYNC="true"
SPACESHIP_BATTERY_SYMBOL_CHARGING="⇡"
```

2. The section function checks conditions and formats output:
```
spaceship_battery() {
  [[ $SPACESHIP_BATTERY_SHOW == false ]] && return
  
  # Check battery status
  # Format output
  
  spaceship::section \
    --color "$battery_color" \
    --prefix "$SPACESHIP_BATTERY_PREFIX" \
    --suffix "$SPACESHIP_BATTERY_SUFFIX" \
    --symbol "$battery_symbol" \
    "$battery_percent%%"
}
```

Sources: [sections/battery.zsh:18-108]()

By understanding the built-in sections and their configuration options, you can create a highly customized and informative prompt that provides the information you need at a glance.

---

# Page: User Interface Sections

# User Interface Sections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sections/dir.zsh](sections/dir.zsh)
- [sections/exec_time.zsh](sections/exec_time.zsh)
- [sections/host.zsh](sections/host.zsh)
- [sections/node.zsh](sections/node.zsh)
- [sections/ruby.zsh](sections/ruby.zsh)
- [sections/sudo.zsh](sections/sudo.zsh)
- [sections/swift.zsh](sections/swift.zsh)
- [sections/user.zsh](sections/user.zsh)
- [sections/venv.zsh](sections/venv.zsh)
- [sections/xcode.zsh](sections/xcode.zsh)

</details>



This document covers the built-in sections in Spaceship Prompt that provide information about the user interface environment, including user, host, directory, execution time and sudo indicators. These sections form the core informational elements of your prompt that help you understand your system context while working in the terminal.

For information about programming language indicators, see [Programming Language Sections](#4.3). For version control indicators, see [Version Control Sections](#4.2).

## Overview of UI Sections

User Interface sections in Spaceship Prompt provide contextual information about your current terminal session, helping you to understand:

- Who you are and where you're logged in
- Which directory you're working in
- How long commands take to execute
- Whether you have elevated permissions

```mermaid
flowchart LR
    A["SPACESHIP_PROMPT_ORDER Array"] --> B["User Interface Sections"]
    B --> C["spaceship_user()"]
    B --> D["spaceship_host()"]
    B --> E["spaceship_dir()"]
    B --> F["spaceship_exec_time()"]
    B --> G["spaceship_sudo()"]
    
    C --> H["Terminal Prompt Display"]
    D --> H
    E --> H
    F --> H
    G --> H
```

Sources: [sections/user.zsh](), [sections/host.zsh](), [sections/dir.zsh](), [sections/exec_time.zsh](), [sections/sudo.zsh]()

## Common Section Architecture

Each UI section follows a consistent architecture pattern:

```mermaid
flowchart TD
    A["Section Entry Function<br>spaceship_sectionname()"] --> B{"SPACESHIP_SECTIONNAME_SHOW<br>enabled?"}
    B -->|"false"| C["Return (skip section)"]
    B -->|"true"| D{"Section-specific<br>relevance check"}
    D -->|"Not relevant"| C
    D -->|"Relevant"| E["Gather section data"]
    E --> F["Format with prefix/suffix/symbol"]
    F --> G["Call spaceship::section<br>to generate output"]
```

Sources: [sections/user.zsh:28-50](), [sections/host.zsh:21-46](), [sections/dir.zsh:24-74](), [sections/exec_time.zsh:21-31](), [sections/sudo.zsh:23-41]()

## User Section

The User section displays the current username in the prompt, with special formatting for the root user.

### Configuration Options

| Variable | Default | Description |
|----------|---------|-------------|
| `SPACESHIP_USER_SHOW` | `true` | Show section (`true`, `false`, `always`, or `needed`) |
| `SPACESHIP_USER_PREFIX` | `with ` | Section prefix |
| `SPACESHIP_USER_SUFFIX` | `$SPACESHIP_PROMPT_DEFAULT_SUFFIX` | Section suffix |
| `SPACESHIP_USER_COLOR` | `yellow` | Section color for regular users |
| `SPACESHIP_USER_COLOR_ROOT` | `red` | Section color for root user |

The `SPACESHIP_USER_SHOW` setting has four possible values that control when the section appears:

| Value | Show on local | Show on remote (SSH) |
|-------|---------------|----------------------|
| `false` | Never | Never |
| `always` | Always | Always |
| `true` | If needed* | Always |
| `needed` | If needed* | If needed* |

*"If needed" means when the username is different from the login name, when running as root, or within an SSH connection.

### Behavior

The User section will display:
- Always if `SPACESHIP_USER_SHOW` is set to `always`
- In an SSH connection if `SPACESHIP_USER_SHOW` is `true`
- If the login name doesn't match the current user
- If running as root (with special coloring)

Sources: [sections/user.zsh]()

## Host Section

The Host section displays the machine's hostname, with different coloring when connected via SSH.

### Configuration Options

| Variable | Default | Description |
|----------|---------|-------------|
| `SPACESHIP_HOST_SHOW` | `true` | Show section (`true`, `false`, or `always`) |
| `SPACESHIP_HOST_SHOW_FULL` | `false` | Show full or shortened hostname |
| `SPACESHIP_HOST_PREFIX` | `at ` | Section prefix |
| `SPACESHIP_HOST_SUFFIX` | `$SPACESHIP_PROMPT_DEFAULT_SUFFIX` | Section suffix |
| `SPACESHIP_HOST_COLOR` | `blue` | Section color for local machine |
| `SPACESHIP_HOST_COLOR_SSH` | `green` | Section color for SSH connection |

### Behavior

The Host section will display:
- Always if `SPACESHIP_HOST_SHOW` is set to `always`
- In an SSH connection if `SPACESHIP_HOST_SHOW` is `true`
- The full hostname if `SPACESHIP_HOST_SHOW_FULL` is `true`, otherwise the shortened hostname
- Uses special coloring when connected via SSH

Sources: [sections/host.zsh]()

## Directory Section

The Directory section displays the current working directory, with truncation options and special handling for Git repositories.

### Configuration Options

| Variable | Default | Description |
|----------|---------|-------------|
| `SPACESHIP_DIR_SHOW` | `true` | Show section |
| `SPACESHIP_DIR_PREFIX` | `in ` | Section prefix |
| `SPACESHIP_DIR_SUFFIX` | `$SPACESHIP_PROMPT_DEFAULT_SUFFIX` | Section suffix |
| `SPACESHIP_DIR_TRUNC` | `3` | Number of directory levels to show |
| `SPACESHIP_DIR_TRUNC_PREFIX` | `` | Prefix before truncated directory path |
| `SPACESHIP_DIR_TRUNC_REPO` | `true` | Treat Git repository root as a single directory |
| `SPACESHIP_DIR_COLOR` | `cyan` | Section color |
| `SPACESHIP_DIR_LOCK_SYMBOL` | ` ` | Symbol displayed when directory is not writable |
| `SPACESHIP_DIR_LOCK_COLOR` | `red` | Color for the lock symbol |

### Behavior

The Directory section:
- Displays the current working directory, truncated to `SPACESHIP_DIR_TRUNC` levels deep
- For Git repositories, shows the repository name followed by the path within the repository when `SPACESHIP_DIR_TRUNC_REPO` is `true`
- Displays a lock symbol when the current directory is not writable
- Uses Zsh's path expansion to handle truncation efficiently

```mermaid
flowchart TD
    A["spaceship_dir()"] --> B{"SPACESHIP_DIR_SHOW = true?"}
    B -->|"No"| C["Return (skip section)"]
    B -->|"Yes"| D{"Is this a Git repo AND<br>SPACESHIP_DIR_TRUNC_REPO = true?"}
    D -->|"Yes"| E["Get Git repo root"]
    D -->|"No"| F["Use standard path truncation"]
    E --> G["Format as reponame + internal path"]
    F --> H["Format as truncated path"]
    G --> I{"Is directory writable?"}
    H --> I
    I -->|"No"| J["Add lock symbol"]
    I -->|"Yes"| K["Use standard suffix"]
    J --> L["Call spaceship::section"]
    K --> L
```

Sources: [sections/dir.zsh]()

## Execution Time Section

The Execution Time section displays how long the previous command took to execute, only showing when the execution time exceeds a specified threshold.

### Configuration Options

| Variable | Default | Description |
|----------|---------|-------------|
| `SPACESHIP_EXEC_TIME_SHOW` | `true` | Show section |
| `SPACESHIP_EXEC_TIME_PREFIX` | `took ` | Section prefix |
| `SPACESHIP_EXEC_TIME_SUFFIX` | `$SPACESHIP_PROMPT_DEFAULT_SUFFIX` | Section suffix |
| `SPACESHIP_EXEC_TIME_COLOR` | `yellow` | Section color |
| `SPACESHIP_EXEC_TIME_ELAPSED` | `2` | Minimum execution time to display (seconds) |
| `SPACESHIP_EXEC_TIME_PRECISION` | `1` | Number of decimal places to show |

### Behavior

The Execution Time section:
- Tracks the duration of the last executed command
- Only displays if the command execution exceeded `SPACESHIP_EXEC_TIME_ELAPSED` seconds
- Formats the time with the specified precision level
- Uses `spaceship::displaytime` utility to format the duration in a human-readable way

Sources: [sections/exec_time.zsh]()

## Sudo Section

The Sudo section displays an indicator when passwordless sudo is available in the current session.

### Configuration Options

| Variable | Default | Description |
|----------|---------|-------------|
| `SPACESHIP_SUDO_SHOW` | `false` | Show section |
| `SPACESHIP_SUDO_PREFIX` | `` | Section prefix |
| `SPACESHIP_SUDO_SUFFIX` | `$SPACESHIP_PROMPT_DEFAULT_SUFFIX` | Section suffix |
| `SPACESHIP_SUDO_SYMBOL` | `↯` | Symbol displayed for sudo |
| `SPACESHIP_SUDO_COLOR` | `yellow` | Section color |

### Behavior

The Sudo section:
- Only displays when `SPACESHIP_SUDO_SHOW` is enabled
- Checks if the `sudo` command exists
- Tests whether passwordless sudo is available (`sudo -n true`)
- Displays the sudo symbol when passwordless sudo is available

Sources: [sections/sudo.zsh]()

## Integration with the Prompt

The UI sections integrate seamlessly into the prompt based on the order defined in the `SPACESHIP_PROMPT_ORDER` array. Typically, UI sections are displayed before programming language and tool-specific sections, providing foundational context.

```mermaid
flowchart LR
    subgraph "SPACESHIP_PROMPT_ORDER"
        direction LR
        A["user"] --> B["host"] --> C["dir"] --> D["...other sections..."] --> E["exec_time"] --> F["sudo"]
    end
    
    subgraph "Rendered Prompt Example"
        direction LR
        G["username with hostname in ~/projects took 5s ↯"]
    end
    
    A -.- G
```

Sections are rendered only when relevant to the current context, making the prompt both informative and efficient. The consistent prefix/suffix pattern creates visual separation between different pieces of information, enhancing readability.

Sources: [sections/user.zsh](), [sections/host.zsh](), [sections/dir.zsh](), [sections/exec_time.zsh](), [sections/sudo.zsh]()

## Custom Configuration Example

Here's an example of customizing the UI sections to create a personalized prompt experience:

```zsh
# Show full hostname
SPACESHIP_HOST_SHOW_FULL=true

# Customize directory display
SPACESHIP_DIR_TRUNC=2
SPACESHIP_DIR_TRUNC_PREFIX="…/"

# Show password-less sudo indicator
SPACESHIP_SUDO_SHOW=true
SPACESHIP_SUDO_SYMBOL="⚡"

# Adjust execution time display
SPACESHIP_EXEC_TIME_ELAPSED=1
SPACESHIP_EXEC_TIME_PRECISION=2
```

These customizations would:
1. Display the full hostname instead of the shortened version
2. Show only 2 directory levels with a prefix indicating truncation
3. Enable and customize the sudo indicator
4. Show execution time for commands that take more than 1 second, with 2 decimal places of precision

Sources: [sections/user.zsh](), [sections/host.zsh](), [sections/dir.zsh](), [sections/exec_time.zsh](), [sections/sudo.zsh]()

---

# Page: Version Control Sections

# Version Control Sections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sections/git.md](docs/sections/git.md)
- [docs/sections/hg.md](docs/sections/hg.md)
- [docs/sections/package.md](docs/sections/package.md)
- [lib/extract.zsh](lib/extract.zsh)
- [sections/git.zsh](sections/git.zsh)
- [sections/git_commit.zsh](sections/git_commit.zsh)
- [sections/hg.zsh](sections/hg.zsh)
- [sections/line_sep.zsh](sections/line_sep.zsh)
- [sections/package.zsh](sections/package.zsh)
- [tests/package_maven.test.zsh](tests/package_maven.test.zsh)

</details>



This document details the version control sections in Spaceship Prompt, which provide visual information about Git and Mercurial repositories in the terminal prompt. These sections display repository status, branch names, commit hashes, and other version control indicators to help developers track their work context.

For information about package version display, see [Built-in Sections](#4).

## Overview

Spaceship Prompt includes built-in support for multiple version control systems (VCS), with Git and Mercurial being the primary ones. These sections appear in your prompt when you're inside a directory that's part of a version control repository, showing contextual information about the current state.

```mermaid
flowchart TD
    A["Terminal Prompt"]
    B["Version Control Sections"]
    C["Git"]
    D["Mercurial (Hg)"]
    
    A --> B
    B --> C
    B --> D
    
    C --> C1["git_branch"]
    C --> C2["git_status"]
    C --> C3["git_commit"]
    
    D --> D1["hg_branch"]
    D --> D2["hg_status"]
```

Sources: [sections/git.zsh:1-57](), [sections/hg.zsh:1-54]()

## Git Section

The Git section provides information about Git repositories. It consists of three main subsections that can be configured independently:

### Architecture

```mermaid
flowchart LR
    A["spaceship_git()"] --> B{{"SPACESHIP_GIT_SHOW"}}
    B -->|"true"| C["Refresh Subsections"]
    C --> D["git_branch"]
    C --> E["git_status"]
    C --> F["git_commit"]
    D --> G["Cache Branch"]
    G --> H["Compose Output"]
    H --> I["Render Section"]
    B -->|"false"| J["Return (no output)"]
```

Sources: [sections/git.zsh:35-57]()

### Components

1. **git_branch**: Displays the current branch name or commit hash if in detached HEAD state
2. **git_status**: Shows indicators for repository status (untracked, modified, etc.)
3. **git_commit**: Optionally displays the current commit hash (disabled by default)

### Configuration Options

| Variable | Default | Description |
|----------|---------|-------------|
| `SPACESHIP_GIT_SHOW` | `true` | Whether to show the Git section |
| `SPACESHIP_GIT_ASYNC` | `true` | Process Git data asynchronously |
| `SPACESHIP_GIT_PREFIX` | `on ` | Text displayed before the section |
| `SPACESHIP_GIT_SUFFIX` | `$SPACESHIP_PROMPT_DEFAULT_SUFFIX` | Text displayed after the section |
| `SPACESHIP_GIT_SYMBOL` | ` ` | Symbol displayed before the section |
| `SPACESHIP_GIT_ORDER` | `(git_branch git_status git_commit)` | Order of Git subsections |

Sources: [sections/git.zsh:5-17](), [docs/sections/git.md:1-70]()

### Git Branch

Displays the current Git branch name. It's enabled by default and shows immediately after the Git symbol.

```
Configuration options:
SPACESHIP_GIT_BRANCH_SHOW=true
SPACESHIP_GIT_BRANCH_ASYNC=false
SPACESHIP_GIT_BRANCH_PREFIX=$SPACESHIP_GIT_SYMBOL
SPACESHIP_GIT_BRANCH_SUFFIX=" "
SPACESHIP_GIT_BRANCH_COLOR="magenta"
```

Sources: [docs/sections/git.md:18-31]()

### Git Status

Shows indicators when your repository has uncommitted changes. Different symbols represent different states:

| Symbol | Meaning |
|--------|---------|
| `?` | Untracked changes |
| `+` | Added files |
| `!` | Modified files |
| `»` | Renamed files |
| `✘` | Deleted files |
| `$` | Stashed changes |
| `=` | Unmerged changes |
| `⇡` | Ahead of remote branch |
| `⇣` | Behind remote branch |
| `⇕` | Diverged from remote branch |

Sources: [docs/sections/git.md:32-55]()

### Git Commit

Shows the current commit hash. Disabled by default but can be enabled via configuration.

```
Configuration options:
SPACESHIP_GIT_COMMIT_SHOW=false
SPACESHIP_GIT_COMMIT_ASYNC=true
SPACESHIP_GIT_COMMIT_PREFIX=" "
SPACESHIP_GIT_COMMIT_SUFFIX=""
SPACESHIP_GIT_COMMIT_SYMBOL="#"
SPACESHIP_GIT_COMMIT_COLOR="yellow"
```

Sources: [sections/git_commit.zsh:1-36](), [docs/sections/git.md:56-69]()

## Mercurial Section

The Mercurial section provides similar functionality to the Git section but for Mercurial repositories.

### Architecture

```mermaid
flowchart LR
    A["spaceship_hg()"] --> B{{"SPACESHIP_HG_SHOW"}}
    B -->|"true"| C["Refresh Subsections"]
    C --> D["hg_branch"]
    C --> E["hg_status"]
    D --> F["Cache Branch"]
    F --> G["Compose Output"]
    G --> H["Render Section"]
    B -->|"false"| I["Return (no output)"]
```

Sources: [sections/hg.zsh:32-54]()

### Components

1. **hg_branch**: Shows the current Mercurial bookmark (or branch if no bookmark exists)
2. **hg_status**: Displays indicators for repository status (untracked, modified, etc.)

### Configuration Options

| Variable | Default | Description |
|----------|---------|-------------|
| `SPACESHIP_HG_SHOW` | `true` | Whether to show the Mercurial section |
| `SPACESHIP_HG_ASYNC` | `true` | Process Mercurial data asynchronously |
| `SPACESHIP_HG_PREFIX` | `on ` | Text displayed before the section |
| `SPACESHIP_HG_SUFFIX` | `$SPACESHIP_PROMPT_DEFAULT_SUFFIX` | Text displayed after the section |
| `SPACESHIP_HG_SYMBOL` | `☿ ` | Symbol displayed before the section |
| `SPACESHIP_HG_ORDER` | `(hg_branch hg_status)` | Order of Mercurial subsections |

Sources: [sections/hg.zsh:5-17](), [docs/sections/hg.md:1-17]()

### Mercurial Branch

Shows the current bookmark or branch in a Mercurial repository.

```
Configuration options:
SPACESHIP_HG_BRANCH_SHOW=true
SPACESHIP_HG_BRANCH_ASYNC=true
SPACESHIP_HG_BRANCH_PREFIX=$SPACESHIP_HG_SYMBOL
SPACESHIP_HG_BRANCH_SUFFIX=$SPACESHIP_PROMPT_DEFAULT_SUFFIX
SPACESHIP_HG_BRANCH_COLOR="magenta"
```

Sources: [docs/sections/hg.md:18-31]()

### Mercurial Status

Displays status indicators for changes in a Mercurial repository:

| Symbol | Meaning |
|--------|---------|
| `?` | Untracked changes |
| `+` | Added changes |
| `!` | Modified files |
| `✘` | Deleted files |

Sources: [docs/sections/hg.md:32-49]()

## Implementation Details

### Asynchronous Processing

Version control operations, especially in large repositories, can be slow. Spaceship Prompt addresses this by providing asynchronous processing for both Git and Mercurial sections.

```mermaid
flowchart TD
    A["Prompt Rendering"]
    B{{"SPACESHIP_GIT_ASYNC\nSPACESHIP_HG_ASYNC"}}
    C["Synchronous Processing"]
    D["Asynchronous Worker"]
    E["Cache Results"]
    F["Trigger Prompt Redraw"]
    
    A --> B
    B -->|"false"| C
    C --> G["Complete Prompt"]
    B -->|"true"| D
    D --> E
    E --> F
    F --> A
```

Sources: [sections/git.zsh:10](), [sections/hg.zsh:10]()

### Section Execution Flow

All version control sections follow a similar pattern:

1. Check if the section should be displayed (`SPACESHIP_X_SHOW`)
2. Verify that we're in the appropriate repository type
3. Get repository information (branch, status, etc.)
4. Format the information with configured colors and symbols
5. Return the formatted string to be included in the prompt

Each subsection is rendered independently, then composed in the order specified in the configuration.

### Caching Mechanism

To improve performance, Spaceship Prompt caches VCS information. This is particularly important for asynchronous rendering, where data is processed in the background and stored in a cache for later retrieval.

```
// Example: Git branch caching
local git_branch="$(spaceship::cache::get git_branch)"
```

Sources: [sections/git.zsh:47](), [sections/hg.zsh:44]()

## Customization

### Example Configurations

#### Minimalist Git Display
```zsh
# Show only branch name with no status indicators
SPACESHIP_GIT_STATUS_SHOW=false
SPACESHIP_GIT_COMMIT_SHOW=false
```

#### Full VCS Information
```zsh
# Show all available information, including commit hash
SPACESHIP_GIT_COMMIT_SHOW=true
```

#### Performance-Focused Setup
```zsh
# Ensure all VCS operations run asynchronously
SPACESHIP_GIT_ASYNC=true
SPACESHIP_GIT_BRANCH_ASYNC=true
SPACESHIP_GIT_STATUS_ASYNC=true
SPACESHIP_GIT_COMMIT_ASYNC=true
SPACESHIP_HG_ASYNC=true
```

## Integration with Other Sections

Version control sections are part of the broader Spaceship Prompt architecture and can be positioned relative to other sections in the prompt by modifying the `SPACESHIP_PROMPT_ORDER` array.

```mermaid
flowchart LR
    A["SPACESHIP_PROMPT_ORDER Array"]
    B["Section Loading"]
    C["dir"]
    D["git"]
    E["hg"]
    F["package"]
    G["node"]
    H["Rendered Prompt"]
    
    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
    B --> G
    C --> H
    D --> H
    E --> H
    F --> H
    G --> H
```

Sources: [sections/git.zsh:38-49](), [sections/hg.zsh:35-46]()

The version control sections are key components of Spaceship Prompt, providing valuable context in the terminal without slowing down the shell experience through careful implementation of asynchronous processing and caching mechanisms.

---

# Page: Programming Language Sections

# Programming Language Sections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sections/julia.md](docs/sections/julia.md)
- [sections/ansible.zsh](sections/ansible.zsh)
- [sections/dotnet.zsh](sections/dotnet.zsh)
- [sections/elixir.zsh](sections/elixir.zsh)
- [sections/golang.zsh](sections/golang.zsh)
- [sections/haskell.zsh](sections/haskell.zsh)
- [sections/host.zsh](sections/host.zsh)
- [sections/julia.zsh](sections/julia.zsh)
- [sections/node.zsh](sections/node.zsh)
- [sections/php.zsh](sections/php.zsh)
- [sections/ruby.zsh](sections/ruby.zsh)
- [sections/rust.zsh](sections/rust.zsh)
- [sections/swift.zsh](sections/swift.zsh)
- [sections/user.zsh](sections/user.zsh)
- [sections/venv.zsh](sections/venv.zsh)
- [sections/xcode.zsh](sections/xcode.zsh)

</details>



This page documents the programming language sections in Spaceship Prompt. These sections display the current version of various programming languages in your terminal prompt when you're working in a directory containing files associated with those languages. For information about creating custom sections, see [Creating Custom Sections](#5).

## Overview

Programming language sections are specialized prompt segments that detect and display version information for various programming environments. Each section follows a consistent pattern of detection, retrieval, and display, while accommodating the unique characteristics of different language ecosystems.

```mermaid
flowchart TD
    A["SPACESHIP_PROMPT_ORDER"] --> B["Language Section Loading"]
    B --> C["Language Detection"]
    C --> D{"Language Files Present?"}
    D -->|"Yes"| E["Version Manager Check"]
    E --> F{"Version Available?"}
    F -->|"Yes"| G["Format Version"]
    G --> H["Render Section"]
    D -->|"No"| I["Skip Section"]
    F -->|"No"| I

    subgraph "Common Section Logic"
        C
        D
        E
        F
        G
    end
```

Sources: [sections/node.zsh:23-55](), [sections/ruby.zsh:23-56](), [sections/golang.zsh:23-43]()

## Common Structure

Each language section follows a similar structure, consisting of configuration variables and a section function.

### Configuration Variables

All language sections share a common set of configuration variables:

| Variable | Purpose | Example |
|----------|---------|---------|
| `SPACESHIP_X_SHOW` | Enable/disable the section | `SPACESHIP_RUBY_SHOW=true` |
| `SPACESHIP_X_ASYNC` | Process section asynchronously | `SPACESHIP_RUBY_ASYNC=true` |
| `SPACESHIP_X_PREFIX` | Text displayed before the section | `SPACESHIP_RUBY_PREFIX="$SPACESHIP_PROMPT_DEFAULT_PREFIX"` |
| `SPACESHIP_X_SUFFIX` | Text displayed after the section | `SPACESHIP_RUBY_SUFFIX="$SPACESHIP_PROMPT_DEFAULT_SUFFIX"` |
| `SPACESHIP_X_SYMBOL` | Symbol representing the language | `SPACESHIP_RUBY_SYMBOL="💎 "` |
| `SPACESHIP_X_COLOR` | Color for the section | `SPACESHIP_RUBY_COLOR="red"` |

Additional variables may exist for specific languages, such as:
- `SPACESHIP_X_DEFAULT_VERSION` - Prevents display when version matches default
- `SPACESHIP_X_VERBOSE_VERSION` - Controls version format detail

Sources: [sections/ruby.zsh:11-16](), [sections/node.zsh:11-17](), [sections/golang.zsh:11-17]()

### Section Function Implementation

Every language section implements a function with a consistent pattern:

```mermaid
flowchart TD
    A["spaceship_language() function"] --> B{"SHOW flag enabled?"}
    B -->|"No"| C["Return (exit)"]
    B -->|"Yes"| D["Check for language files"]
    D --> E{"Language files present?"}
    E -->|"No"| C
    E -->|"Yes"| F["Check for language executable"]
    F --> G{"Executable exists?"}
    G -->|"No"| C
    G -->|"Yes"| H["Get version from appropriate source"]
    H --> I["Format version if needed"]
    I --> J{"Should display version?"}
    J -->|"No"| C
    J -->|"Yes"| K["Call spaceship::section"]
    K --> L["Return formatted section"]

    classDef decision fill:#fff,stroke:#000;
    class B,E,G,J decision;
```

Sources: [sections/ruby.zsh:23-56](), [sections/node.zsh:23-55](), [sections/golang.zsh:23-43]()

## Language Detection Patterns

Each section implements a detection method to determine if it should be displayed:

| Language | Detection Method |
|----------|------------------|
| Ruby | Looks for `Gemfile`, `Rakefile`, or `.rb` files |
| Go | Looks for `go.mod`, `Godeps`, `glide.yaml`, `Gopkg.toml`, `Gopkg.lock`, `.go` files, or if current directory is within `$GOPATH` |
| Node.js | Looks for `package.json`, `.nvmrc`, `.node-version`, `node_modules`, `.js`, `.cjs`, or `.mjs` files |
| Rust | Looks for `Cargo.toml` or `.rs` files |
| PHP | Looks for `composer.json` or `.php` files |
| Julia | Looks for `Project.toml`, `JuliaProject.toml`, `Manifest.toml`, or `.jl` files |
| Elixir | Looks for `mix.exs`, `.ex`, or `.exs` files |
| Haskell | Looks for `stack.yaml`, `.hs` files, or `.cabal` files |
| .NET | Looks for `project.json`, `global.json`, `paket.dependencies`, `.csproj`, `.fsproj`, `.xproj`, or `.sln` files |
| Python (venv) | Checks for `$VIRTUAL_ENV` environment variable |

Sources: [sections/ruby.zsh:27-28](), [sections/golang.zsh:27-28](), [sections/node.zsh:28-29](), [sections/rust.zsh:28-29](), [sections/php.zsh:27-28](), [sections/julia.zsh:27-28](), [sections/elixir.zsh:28](), [sections/haskell.zsh:27-28](), [sections/dotnet.zsh:28-29](), [sections/venv.zsh:29]()

## Version Manager Support

Many language sections support multiple version managers:

```mermaid
flowchart TD
    A["Version Detection Logic"] --> B{"Version Manager Checks"}
    
    B --> C["Ruby"]
    C --> C1["rvm-prompt"]
    C --> C2["chruby"]
    C --> C3["rbenv"]
    C --> C4["asdf"]
    
    B --> D["Node.js"]
    D --> D1["fnm"]
    D --> D2["nvm"]
    D --> D3["nodenv"]
    D --> D4["node binary"]
    
    B --> E["Elixir"]
    E --> E1["kiex"]
    E --> E2["exenv"]
    E --> E3["asdf"]
    E --> E4["elixir binary"]
    
    B --> F["Haskell"]
    F --> F1["cabal + ghc"]
    F --> F2["stack + ghc"]
    
    B --> G["Other Languages"]
    G --> G1["Language-specific tools"]
    G --> G2["Direct binary calls"]
```

Sources: [sections/ruby.zsh:32-42](), [sections/node.zsh:33-40](), [sections/elixir.zsh:32-42](), [sections/haskell.zsh:33-36]()

## Individual Language Sections

### Ruby Section

The Ruby section displays the current Ruby version when in a Ruby project directory.

Key features:
- Detects Ruby projects via `Gemfile`, `Rakefile`, or `.rb` files
- Supports rvm, chruby, rbenv, and asdf version managers
- Adds 'v' prefix to numeric versions for consistency

Sources: [sections/ruby.zsh]()

### Go Section

The Go section displays the current Go version when in a Go project directory.

Key features:
- Detects Go projects via `go.mod`, `Godeps`, and other Go-specific files
- Handles both release tags like "go1.11.4" and development versions
- Formats development versions specially

Sources: [sections/golang.zsh]()

### Node.js Section

The Node.js section displays the current Node.js version when in a JavaScript/Node project.

Key features:
- Detects Node.js projects via `package.json`, `.nvmrc`, or JavaScript files
- Supports fnm, nvm, nodenv version managers, and falls back to node binary
- Skips display for system or default versions

Sources: [sections/node.zsh]()

### Rust Section

The Rust section displays the current Rust version when in a Rust project directory.

Key features:
- Detects Rust projects via `Cargo.toml` or `.rs` files
- Optional verbose mode to show full version including channel information
- Uses the 🦀 symbol to represent Rust

Sources: [sections/rust.zsh]()

### PHP Section

The PHP section displays the current PHP version when in a PHP project directory.

Key features:
- Detects PHP projects via `composer.json` or `.php` files
- Extracts version number from `php -v` output
- Adds 'v' prefix to the version number

Sources: [sections/php.zsh]()

### Elixir Section

The Elixir section displays the current Elixir version when in an Elixir project directory.

Key features:
- Detects Elixir projects via `mix.exs`, `.ex`, or `.exs` files
- Supports kiex, exenv, and asdf version managers
- Adds 'v' prefix to numeric versions for consistency

Sources: [sections/elixir.zsh]()

### Julia Section

The Julia section displays the current Julia version when in a Julia project directory.

Key features:
- Detects Julia projects via `Project.toml`, `JuliaProject.toml`, `Manifest.toml`, or `.jl` files
- Extracts version number using regex from `julia --version` output
- Uses the ஃ symbol to represent Julia

Sources: [sections/julia.zsh]()

### Haskell Section

The Haskell section displays the current Haskell version when in a Haskell project directory.

Key features:
- Detects Haskell projects via `stack.yaml`, `.hs`, or `.cabal` files
- Supports both cabal and stack toolchains
- Uses the λ symbol to represent Haskell

Sources: [sections/haskell.zsh]()

### .NET Section

The .NET section displays the current .NET SDK version when in a .NET project directory.

Key features:
- Detects .NET projects via various project files and solutions
- Handles SDK pinning via global.json
- Returns gracefully if the required SDK version isn't installed

Sources: [sections/dotnet.zsh]()

### Python Virtual Environment Section

The Python virtual environment section displays the current virtualenv name.

Key features:
- Detects active virtual environments via the `$VIRTUAL_ENV` environment variable
- Handles generic virtual environment names by showing parent directory
- Shows the actual environment name for custom-named environments

Sources: [sections/venv.zsh]()

## Implementation Detail

Each language section uses the `spaceship::section` function to format and output its information with consistent styling. This function handles the application of colors, prefixes, suffixes, and symbols.

The typical call pattern is:

```
spaceship::section \
  --color "$SPACESHIP_X_COLOR" \
  --prefix "$SPACESHIP_X_PREFIX" \
  --suffix "$SPACESHIP_X_SUFFIX" \
  --symbol "$SPACESHIP_X_SYMBOL" \
  "$version_information"
```

Most language sections also support asynchronous processing through the `SPACESHIP_X_ASYNC` configuration option, which prevents slow version detection from blocking the prompt rendering.

Sources: [sections/ruby.zsh:50-55](), [sections/golang.zsh:37-42](), [sections/node.zsh:49-54](), [sections/rust.zsh:40-45]()

## Customization

All programming language sections can be:

1. Disabled entirely via `SPACESHIP_X_SHOW=false`
2. Customized with different symbols via `SPACESHIP_X_SYMBOL`
3. Recolored via `SPACESHIP_X_COLOR`
4. Reordered in the prompt by modifying `SPACESHIP_PROMPT_ORDER`

Some sections offer additional customization options specific to the language's ecosystem or version display format.

For example, Rust offers a verbose version display option:
```
SPACESHIP_RUST_VERBOSE_VERSION=true
```

Similarly, Node.js allows setting a default version that won't be displayed:
```
SPACESHIP_NODE_DEFAULT_VERSION="14.17.0"
```

Sources: [sections/ruby.zsh:11-16](), [sections/rust.zsh:17](), [sections/node.zsh:16]()

---

# Page: Cloud and Container Sections

# Cloud and Container Sections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sections/docker_compose.md](docs/sections/docker_compose.md)
- [docs/sections/java.md](docs/sections/java.md)
- [docs/sections/kubectl.md](docs/sections/kubectl.md)
- [sections/docker.zsh](sections/docker.zsh)
- [sections/docker_compose.zsh](sections/docker_compose.zsh)
- [sections/docker_context.zsh](sections/docker_context.zsh)
- [sections/gcloud.zsh](sections/gcloud.zsh)
- [sections/ibmcloud.zsh](sections/ibmcloud.zsh)
- [sections/java.zsh](sections/java.zsh)
- [sections/kubectl.zsh](sections/kubectl.zsh)
- [sections/kubectl_context.zsh](sections/kubectl_context.zsh)
- [sections/kubectl_version.zsh](sections/kubectl_version.zsh)
- [tests/docker_compose.test.zsh](tests/docker_compose.test.zsh)
- [tests/stubs/docker-compose](tests/stubs/docker-compose)

</details>



This document describes the sections in Spaceship Prompt that display information about cloud services and containerization technologies. These sections help developers track which cloud environments they're working with and provide visibility into container runtime states.

## Overview

Spaceship Prompt includes several built-in sections for displaying information about cloud providers and container technologies:

1. Docker - Shows Docker version and context
2. Docker Compose - Displays status of Docker Compose containers
3. Kubernetes (kubectl) - Shows Kubernetes version and current context
4. Google Cloud (gcloud) - Displays active Google Cloud configuration
5. IBM Cloud - Shows current IBM Cloud account

These sections follow the standard Spaceship section architecture but are specialized for detecting and displaying cloud and container-specific information.

```mermaid
flowchart TD
    A["spaceship_prompt"]
    A --> B["Cloud & Container Sections"]
    
    subgraph "Container Sections"
        C["spaceship_docker"]
        D["spaceship_docker_compose"]
        E["spaceship_kubectl"]
    end
    
    subgraph "Cloud Provider Sections"
        F["spaceship_gcloud"]
        G["spaceship_ibmcloud"]
    end
    
    B --> C
    B --> D
    B --> E
    B --> F
    B --> G
    
    C --> H["docker_context (subsection)"]
    E --> I["kubectl_version (subsection)"]
    E --> J["kubectl_context (subsection)"]
```

Sources: [sections/docker.zsh](). [sections/docker_compose.zsh](). [sections/kubectl.zsh](). [sections/gcloud.zsh](). [sections/ibmcloud.zsh]().

## Common Section Pattern

All cloud and container sections in Spaceship follow a common pattern:

```mermaid
flowchart TD
    A["Section Function Entry Point"]
    B{"SHOW enabled?"}
    C{"Binary exists?"}
    D{"Relevant context?"}
    E["Fetch Information"]
    F["Format Output"]
    G["Render Section"]
    H["Return Empty"]
    
    A --> B
    B -->|"Yes"| C
    B -->|"No"| H
    C -->|"Yes"| D
    C -->|"No"| H
    D -->|"Yes"| E
    D -->|"No"| H
    E --> F
    F --> G
```

Sources: [sections/docker.zsh:30-70](). [sections/docker_compose.zsh:34-69](). [sections/kubectl.zsh:30-50](). [sections/gcloud.zsh:23-61](). [sections/ibmcloud.zsh:25-43]().

## Docker Sections

### Docker Version and Context

The Docker section (`spaceship_docker`) displays the Docker daemon version and, optionally, the Docker context if you're connected to a remote Docker host.

#### Detection and Display Logic

The Docker section is shown when:
- Docker binary is available
- AND (a Dockerfile exists OR docker-compose.y*ml file exists OR running inside a Docker container OR a Docker context is set)

It retrieves the Docker server version and displays it with a whale symbol.

```
Configuration Options:
- SPACESHIP_DOCKER_SHOW: true/false to enable/disable (default: true)
- SPACESHIP_DOCKER_ASYNC: true/false to run asynchronously (default: true)
- SPACESHIP_DOCKER_PREFIX: Prefix before section (default: "on ")
- SPACESHIP_DOCKER_SUFFIX: Suffix after section (default: $SPACESHIP_PROMPT_DEFAULT_SUFFIX)
- SPACESHIP_DOCKER_SYMBOL: Symbol displayed (default: "🐳 ")
- SPACESHIP_DOCKER_COLOR: Section color (default: "cyan")
- SPACESHIP_DOCKER_VERBOSE: Show full version (default: false)
```

Sources: [sections/docker.zsh:11-17](). [sections/docker.zsh:30-70]().

### Docker Context Subsection

The Docker Context subsection shows information about remote Docker contexts. It checks three different ways Docker can connect to remote hosts:

1. Docker Machine (`DOCKER_MACHINE_NAME`)
2. Docker Host environment variable (`DOCKER_HOST`)
3. Docker Context (newer method, since Docker 19.03)

```
Configuration Options:
- SPACESHIP_DOCKER_CONTEXT_SHOW: true/false to enable/disable (default: true)
- SPACESHIP_DOCKER_CONTEXT_PREFIX: Prefix before section (default: " (")
- SPACESHIP_DOCKER_CONTEXT_SUFFIX: Suffix after section (default: ")")
```

Sources: [sections/docker_context.zsh:10-14](). [sections/docker_context.zsh:19-48]().

### Docker Compose

The Docker Compose section shows the status of containers defined in Docker Compose files using colored indicators for each container, displaying the first letter of each container name.

#### Detection and Display Logic

The section is shown when:
- docker-compose command is available
- AND a docker-compose.yml/yaml or compose.yml/yaml file exists in the current directory or parent directories

```
Configuration Options:
- SPACESHIP_DOCKER_COMPOSE_SHOW: true/false to enable/disable (default: true)
- SPACESHIP_DOCKER_COMPOSE_ASYNC: true/false to run asynchronously (default: true)
- SPACESHIP_DOCKER_COMPOSE_PREFIX: Prefix before section (default: "runs ")
- SPACESHIP_DOCKER_COMPOSE_SUFFIX: Suffix after section (default: $SPACESHIP_PROMPT_DEFAULT_SUFFIX)
- SPACESHIP_DOCKER_COMPOSE_SYMBOL: Symbol displayed (default: "🐙 ")
- SPACESHIP_DOCKER_COMPOSE_COLOR: Section color (default: "cyan")
- SPACESHIP_DOCKER_COMPOSE_COLOR_UP: Color for running containers (default: "green")
- SPACESHIP_DOCKER_COMPOSE_COLOR_DOWN: Color for stopped containers (default: "red")
- SPACESHIP_DOCKER_COMPOSE_COLOR_PAUSED: Color for paused containers (default: "yellow")
```

Sources: [sections/docker_compose.zsh:11-19](). [sections/docker_compose.zsh:34-69]().

## Kubernetes Sections

The Kubernetes section combines information from two subsections:
- kubectl_version: Shows the Kubernetes server version
- kubectl_context: Shows the current Kubernetes context and namespace

```mermaid
flowchart TD
    A["spaceship_kubectl"]
    B["spaceship_kubectl_version"]
    C["spaceship_kubectl_context"]
    D["kubectl config current-context"]
    E["kubectl version"]
    F["kubectl config view"]
    
    A --> B
    A --> C
    B --> E
    C --> D
    C --> F
```

Sources: [sections/kubectl.zsh:30-50](). [sections/kubectl_version.zsh:22-42](). [sections/kubectl_context.zsh:25-60]().

### Kubernetes Version

The Kubernetes Version subsection displays the server version of the connected Kubernetes cluster. It verifies that:
- kubectl binary exists
- A context is loaded (to avoid hanging)
- Connection to the Kubernetes cluster is working

```
Configuration Options:
- SPACESHIP_KUBECTL_VERSION_SHOW: true/false to enable/disable (default: true)
- SPACESHIP_KUBECTL_VERSION_ASYNC: true/false to run asynchronously (default: true)
- SPACESHIP_KUBECTL_VERSION_PREFIX: Prefix before section (default: "")
- SPACESHIP_KUBECTL_VERSION_SUFFIX: Suffix after section (default: $SPACESHIP_PROMPT_DEFAULT_SUFFIX)
- SPACESHIP_KUBECTL_VERSION_COLOR: Section color (default: "cyan")
```

Sources: [sections/kubectl_version.zsh:12-16](). [sections/kubectl_version.zsh:22-42]().

### Kubernetes Context

The Kubernetes Context subsection displays information about the current Kubernetes context (cluster) and namespace if it's not the default namespace.

```
Configuration Options:
- SPACESHIP_KUBECTL_CONTEXT_SHOW: true/false to enable/disable (default: true)
- SPACESHIP_KUBECTL_CONTEXT_ASYNC: true/false to run asynchronously (default: true)
- SPACESHIP_KUBECTL_CONTEXT_PREFIX: Prefix before section (default: "")
- SPACESHIP_KUBECTL_CONTEXT_SUFFIX: Suffix after section (default: $SPACESHIP_PROMPT_DEFAULT_SUFFIX)
- SPACESHIP_KUBECTL_CONTEXT_COLOR: Section color (default: "cyan")
- SPACESHIP_KUBECTL_CONTEXT_SHOW_NAMESPACE: Show namespace (default: true)
- SPACESHIP_KUBECTL_CONTEXT_COLOR_GROUPS: Array of color-pattern pairs for custom coloring
```

Sources: [sections/kubectl_context.zsh:12-18](). [sections/kubectl_context.zsh:25-60]().

## Cloud Provider Sections

### Google Cloud Platform

The Google Cloud (gcloud) section displays the active Google Cloud configuration and project.

#### Detection and Display Logic

The section is shown when:
- gcloud CLI is installed
- An active config exists in the gcloud configuration directory

```
Configuration Options:
- SPACESHIP_GCLOUD_SHOW: true/false to enable/disable (default: true)
- SPACESHIP_GCLOUD_ASYNC: true/false to run asynchronously (default: true)
- SPACESHIP_GCLOUD_PREFIX: Prefix before section (default: "using ")
- SPACESHIP_GCLOUD_SUFFIX: Suffix after section (default: $SPACESHIP_PROMPT_DEFAULT_SUFFIX)
- SPACESHIP_GCLOUD_SYMBOL: Symbol displayed (default: "☁️ ")
- SPACESHIP_GCLOUD_COLOR: Section color (default: "26")
```

Sources: [sections/gcloud.zsh:11-16](). [sections/gcloud.zsh:23-61]().

### IBM Cloud

The IBM Cloud section displays the current IBM Cloud account information.

#### Detection and Display Logic

The section is shown when:
- ibmcloud CLI is installed
- An account is targeted in the current CLI session

```
Configuration Options:
- SPACESHIP_IBMCLOUD_SHOW: true/false to enable/disable (default: true)
- SPACESHIP_IBMCLOUD_ASYNC: true/false to run asynchronously (default: true)
- SPACESHIP_IBMCLOUD_PREFIX: Prefix before section (default: "using ")
- SPACESHIP_IBMCLOUD_SUFFIX: Suffix after section (default: $SPACESHIP_PROMPT_DEFAULT_SUFFIX)
- SPACESHIP_IBMCLOUD_SYMBOL: Symbol displayed (default: "👔 ")
- SPACESHIP_IBMCLOUD_COLOR: Section color (default: "039")
```

Sources: [sections/ibmcloud.zsh:14-19](). [sections/ibmcloud.zsh:25-43]().

## Section Detection Flow

Each cloud and container section follows a specific detection flow to determine when it should be displayed:

```mermaid
flowchart TD
    A["Section Start"]
    B{"SHOW config\nenabled?"}
    C{"CLI tool\nexists?"}
    
    subgraph "Container-specific Detection"
        D1["Docker: Check for Dockerfile, .dockerenv,\ndocker-compose.yml, or Docker context"]
        D2["Docker Compose: Check for\ndocker-compose.yml or compose.yml"]
        D3["Kubernetes: Check for valid context\nand server connection"]
    end
    
    subgraph "Cloud-specific Detection"
        E1["GCloud: Check for active\nconfig file"]
        E2["IBM Cloud: Check for\ntargeted account"]
    end
    
    F["Retrieve Configuration\nand Status Information"]
    G["Format and Display Section"]
    H["Exit (Don't Show Section)"]
    
    A --> B
    B -->|"No"| H
    B -->|"Yes"| C
    C -->|"No"| H
    
    C -->|"Yes (Docker)"| D1
    C -->|"Yes (Docker Compose)"| D2
    C -->|"Yes (Kubernetes)"| D3
    C -->|"Yes (GCloud)"| E1
    C -->|"Yes (IBM Cloud)"| E2
    
    D1 -->|"Found"| F
    D2 -->|"Found"| F
    D3 -->|"Valid"| F
    E1 -->|"Found"| F
    E2 -->|"Found"| F
    
    D1 -->|"Not Found"| H
    D2 -->|"Not Found"| H
    D3 -->|"Invalid"| H
    E1 -->|"Not Found"| H
    E2 -->|"Not Found"| H
    
    F --> G
```

Sources: [sections/docker.zsh:30-70](). [sections/docker_compose.zsh:34-69](). [sections/kubectl.zsh:30-50](). [sections/gcloud.zsh:23-61](). [sections/ibmcloud.zsh:25-43]().

## Asynchronous Processing

All cloud and container sections support asynchronous processing to prevent slow commands (like Docker or Kubernetes API calls) from blocking the prompt. This is controlled by the `SPACESHIP_X_ASYNC` configuration variables, which are set to `true` by default for all these sections.

For more information about asynchronous processing, see [Asynchronous Processing](#2.2).

## Configuration Example

Here's an example of customizing multiple cloud and container sections:

```zsh
# Docker configuration
SPACESHIP_DOCKER_SHOW=true
SPACESHIP_DOCKER_PREFIX="docker:"
SPACESHIP_DOCKER_SYMBOL="🐋 "
SPACESHIP_DOCKER_COLOR="blue"

# Kubernetes configuration
SPACESHIP_KUBECTL_SHOW=true
SPACESHIP_KUBECTL_SYMBOL="⎈ "
SPACESHIP_KUBECTL_CONTEXT_SHOW_NAMESPACE=true
SPACESHIP_KUBECTL_CONTEXT_COLOR_GROUPS=(
  # Red for production contexts
  "red" "prod"
  # Yellow for staging contexts
  "yellow" "staging"
  # Green for development contexts
  "green" "dev"
)

# Google Cloud configuration
SPACESHIP_GCLOUD_SHOW=true
SPACESHIP_GCLOUD_PREFIX="gcloud:"
SPACESHIP_GCLOUD_SYMBOL="☁️ "
```

## Summary

Cloud and container sections in Spaceship Prompt provide valuable contextual information for developers working with containerization technologies and cloud platforms. These sections help users quickly identify:

- Which Docker version they're using and if they're connected to a remote Docker host
- The status of Docker Compose containers in the current project
- Which Kubernetes cluster and namespace they're currently targeting
- Which Google Cloud or IBM Cloud account and project they're working with

Each section follows the standard Spaceship architecture and can be customized or disabled according to user preferences.

---

# Page: Creating Custom Sections

# Creating Custom Sections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/homebrew.yml](.github/workflows/homebrew.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE.md](LICENSE.md)
- [docs/advanced/creating-section.md](docs/advanced/creating-section.md)
- [docs/api/section.md](docs/api/section.md)
- [docs/registry.md](docs/registry.md)
- [package.json](package.json)
- [sections/dir.zsh](sections/dir.zsh)
- [sections/exec_time.zsh](sections/exec_time.zsh)
- [sections/sudo.zsh](sections/sudo.zsh)
- [spaceship.zsh](spaceship.zsh)

</details>



This page explains how to create custom sections for Spaceship Prompt. Custom sections allow you to extend Spaceship's functionality by displaying additional information in your terminal prompt that isn't covered by the built-in sections. For information about using existing sections, see the [Built-in Sections](#4) documentation.

## What are Sections?

Sections are modular components that display specific information in your prompt. Each section is responsible for gathering and formatting a particular piece of information, like the current directory, git status, or programming language version.

```mermaid
flowchart LR
    A["User's Terminal"] --> B["Spaceship Prompt"]
    B --> C["Section Loading"]
    C --> D["Section Execution"]
    D --> E["Prompt Rendering"]
    
    subgraph "Section Components"
        F["Configuration Variables"] --> G["Section Function"]
        G --> H["Content Gathering"]
        H --> I["Formatting"]
    end
    
    D --- F
```

Sources: [spaceship.zsh:41-103](), [lib/section.zsh]()

## Section Architecture

Each section in Spaceship follows a consistent architecture pattern that makes them modular and configurable.

```mermaid
flowchart TD
    A["spaceship_sectionname()"] --> B{"SHOW option\nenabled?"}
    B -->|"Yes"| C{"Dependencies\navailable?"}
    B -->|"No"| Z["Return empty"]
    C -->|"Yes"| D{"Context\nrelevant?"}
    C -->|"No"| Z
    D -->|"Yes"| E["Gather data"]
    D -->|"No"| Z
    E --> F["Format with colors/symbols"]
    F --> G["Return formatted section"]
    G --> H["spaceship::section"]
    
    subgraph "Configuration"
        I["SPACESHIP_SECTIONNAME_SHOW"]
        J["SPACESHIP_SECTIONNAME_PREFIX"]
        K["SPACESHIP_SECTIONNAME_SUFFIX"]
        L["SPACESHIP_SECTIONNAME_SYMBOL"]
        M["SPACESHIP_SECTIONNAME_COLOR"]
        N["SPACESHIP_SECTIONNAME_ASYNC"]
    end
    
    H --> O["Final Rendered Section"]
```

Sources: [docs/advanced/creating-section.md:57-125](), [sections/sudo.zsh](), [sections/dir.zsh]()

## Creating Your Own Section

### Section Structure

A typical section consists of:

1. **Documentation header**: Comments describing what the section shows
2. **Configuration variables**: Default options that can be customized
3. **Section function**: The main function containing the section's logic

### Step-by-Step Guide

#### 1. Name your section

Choose a descriptive name for your section. The function name should be prefixed with `spaceship_` (e.g., `spaceship_myframework`).

#### 2. Define configuration options

Configuration variables follow a naming convention:

```
SPACESHIP_SECTIONNAME_OPTION
```

Essential configuration options include:

| Option | Description | Example |
|--------|-------------|---------|
| SHOW | Whether to show the section | `SPACESHIP_MYFRAMEWORK_SHOW="${SPACESHIP_MYFRAMEWORK_SHOW=true}"` |
| ASYNC | Whether to render asynchronously | `SPACESHIP_MYFRAMEWORK_ASYNC="${SPACESHIP_MYFRAMEWORK_ASYNC=true}"` |
| PREFIX | Text to display before the section | `SPACESHIP_MYFRAMEWORK_PREFIX="${SPACESHIP_MYFRAMEWORK_PREFIX="$SPACESHIP_PROMPT_DEFAULT_PREFIX"}"` |
| SUFFIX | Text to display after the section | `SPACESHIP_MYFRAMEWORK_SUFFIX="${SPACESHIP_MYFRAMEWORK_SUFFIX="$SPACESHIP_PROMPT_DEFAULT_SUFFIX"}"` |
| SYMBOL | Icon or character to represent the section | `SPACESHIP_MYFRAMEWORK_SYMBOL="${SPACESHIP_MYFRAMEWORK_SYMBOL="🔧 "}"` |
| COLOR | Color for the section content | `SPACESHIP_MYFRAMEWORK_COLOR="${SPACESHIP_MYFRAMEWORK_COLOR="blue"}"` |

Sources: [docs/advanced/creating-section.md:67-86](), [sections/sudo.zsh:10-16]()

#### 3. Create the section function

The basic structure of a section function:

```zsh
spaceship_myframework() {
  # 1. Check if the section should be shown
  [[ $SPACESHIP_MYFRAMEWORK_SHOW == false ]] && return

  # 2. Check if required tools are available
  spaceship::exists myframework || return

  # 3. Check if context is relevant (in directory with specific files)
  [[ -f myframework.config ]] || return

  # 4. Get version or status information
  local myframework_version="$(myframework --version)"

  # 5. Format and return section using spaceship::section
  spaceship::section::v4 \
    --color "$SPACESHIP_MYFRAMEWORK_COLOR" \
    --prefix "$SPACESHIP_MYFRAMEWORK_PREFIX" \
    --suffix "$SPACESHIP_MYFRAMEWORK_SUFFIX" \
    --symbol "$SPACESHIP_MYFRAMEWORK_SYMBOL" \
    "$myframework_version"
}
```

Sources: [docs/advanced/creating-section.md:92-124](), [sections/exec_time.zsh]()

### Checking Context Relevance

A section should only appear when relevant. Common ways to check context:

1. **Command availability**: Use `spaceship::exists tool_name` to check if a required command is installed
2. **File existence**: Check for configuration or project files
3. **Environment variables**: Look for environment variables set by the tool

#### Searching Up Directory Tree

To find relevant files up the directory tree, use the `spaceship::upsearch` utility:

```zsh
local myframework_project="$(spaceship::upsearch myframework.config)"
[[ -n "$myframework_project" ]] || return
```

Sources: [docs/advanced/creating-section.md:104-109]()

## Synchronous vs Asynchronous Sections

Sections can be rendered synchronously or asynchronously:

- **Synchronous**: Simple and fast operations (checking environment variables, file existence)
- **Asynchronous**: Slower operations (API calls, large git repositories, remote status checks)

To make a section asynchronous, add an `ASYNC` configuration option:

```zsh
SPACESHIP_MYFRAMEWORK_ASYNC="${SPACESHIP_MYFRAMEWORK_ASYNC=true}"
```

When a section is marked as async and global async is enabled (`SPACESHIP_PROMPT_ASYNC=true`), Spaceship will render it in the background without blocking the prompt.

```mermaid
flowchart LR
    A["Section Function"] --> B{"ASYNC\nenabled?"}
    B -->|"Yes"| C["Queue for\nBackground Processing"]
    B -->|"No"| D["Process\nSynchronously"]
    C --> E["Worker\nProcess"]
    E --> F["Cache\nResult"]
    F --> G["Trigger\nPrompt Redraw"]
    D --> H["Return\nResult"]
    
    subgraph "Async Processing"
        C
        E
        F
        G
    end
```

Sources: [spaceship.zsh:112](), [docs/advanced/creating-section.md:25-29]()

## Section API

Spaceship provides a specific API for creating sections:

### `spaceship::section::v4`

The recommended way to create a section is to use the `spaceship::section::v4` function:

```zsh
spaceship::section::v4 \
  --color "$SPACESHIP_SECTION_COLOR" \
  --prefix "$SPACESHIP_SECTION_PREFIX" \
  --suffix "$SPACESHIP_SECTION_SUFFIX" \
  --symbol "$SPACESHIP_SECTION_SYMBOL" \
  "$content"
```

This function takes section parameters (color, prefix, suffix, symbol) and content and transforms them into a data tuple that Spaceship can render.

Sources: [docs/api/section.md:32-49]()

## Best Practices for Custom Sections

When creating custom sections, follow these guidelines:

1. **Keep it minimal**: Show only what's necessary and valuable
2. **Make it fast**: Optimize for performance, especially for frequently changing data
3. **Context awareness**: Show the section only when relevant
4. **Follow naming conventions**: Maintain consistency with existing sections
5. **Be configurable**: Allow users to customize the appearance and behavior

Sources: [docs/advanced/creating-section.md:7-29](), [CONTRIBUTING.md:7-16]()

## Testing Your Section

You can test your section using the Spaceship testing framework:

1. Add your section to a file
2. Source it in your `.zshrc`
3. Add your section to `SPACESHIP_PROMPT_ORDER` or `SPACESHIP_RPROMPT_ORDER` arrays
4. Restart your shell or reload your configuration

For more formal testing, Spaceship uses `shunit2` for testing sections:

```zsh
make tests
```

Sources: [CONTRIBUTING.md:56-62]()

## Sharing Your Section

Once you've created a custom section, you can share it with the community:

1. Create a repository for your section (you can use the [section template](https://github.com/spaceship-prompt/spaceship-section))
2. Add documentation explaining what your section displays and how to configure it
3. Share it in the Spaceship Prompt [Discussions forum](https://github.com/spaceship-prompt/spaceship-prompt/discussions)
4. Add your section to the [Sections Registry](https://github.com/spaceship-prompt/spaceship-prompt/blob/master/docs/registry/external.json)

Sources: [docs/advanced/creating-section.md:129-136](), [docs/registry.md]()

## Example Custom Section

Here's a complete example of a custom section that displays the status of a fictional tool called "foobar":

```zsh
# foobar.zsh

#
# Foobar
#
# Foobar is a supa-dupa cool tool for making your development easier.
# Link: https://www.foobar.xyz

# ------------------------------------------------------------------------------
# Configuration
# ------------------------------------------------------------------------------

SPACESHIP_FOOBAR_SHOW="${SPACESHIP_FOOBAR_SHOW=true}"
SPACESHIP_FOOBAR_ASYNC="${SPACESHIP_FOOBAR_ASYNC=true}"
SPACESHIP_FOOBAR_PREFIX="${SPACESHIP_FOOBAR_PREFIX="$SPACESHIP_PROMPT_DEFAULT_PREFIX"}"
SPACESHIP_FOOBAR_SUFFIX="${SPACESHIP_FOOBAR_SUFFIX="$SPACESHIP_PROMPT_DEFAULT_SUFFIX"}"
SPACESHIP_FOOBAR_SYMBOL="${SPACESHIP_FOOBAR_SYMBOL="🍷 "}"
SPACESHIP_FOOBAR_COLOR="${SPACESHIP_FOOBAR_COLOR="white"}"

# ------------------------------------------------------------------------------
# Section
# ------------------------------------------------------------------------------

# Show foobar status
spaceship_foobar() {
  # If SPACESHIP_FOOBAR_SHOW is false, don't show foobar section
  [[ $SPACESHIP_FOOBAR_SHOW == false ]] && return

  # Check if foobar command is available for execution
  spaceship::exists foobar || return

  # Show foobar section only when there are foobar-specific files in current working directory
  local is_foobar_context="$(spaceship::upsearch foobar.conf)"
  [[ -n "$is_foobar_context" || -n *.foo(#qN^/) || -n *.bar(#qN^/) ]] || return

  local foobar_version="$(foobar --version)"

  # Display foobar section
  spaceship::section::v4 \
    --color "$SPACESHIP_FOOBAR_COLOR" \
    --prefix "$SPACESHIP_FOOBAR_PREFIX" \
    --suffix "$SPACESHIP_FOOBAR_SUFFIX" \
    --symbol "$SPACESHIP_FOOBAR_SYMBOL" \
    "$foobar_version"
}
```

Sources: [docs/advanced/creating-section.md:67-124]()

## Conclusion

Creating custom sections for Spaceship Prompt allows you to extend its functionality and display information that matters to your specific workflow. By following the patterns and conventions outlined in this guide, you can create sections that integrate seamlessly with the existing Spaceship ecosystem.

Remember to keep your sections minimal, fast, and relevant to maintain the overall performance and aesthetics of Spaceship Prompt.

---

# Page: Command Line Interface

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

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/homebrew.yml](.github/workflows/homebrew.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/advanced/creating-section.md](docs/advanced/creating-section.md)
- [docs/api/section.md](docs/api/section.md)
- [docs/registry.md](docs/registry.md)

</details>



This page explains how to contribute to the Spaceship Prompt project, covering the development workflow, contribution process, guidelines, and best practices. For specific information about the testing framework, see [Testing Framework](#7.1), and for details about the CI/CD process, see [CI/CD Pipeline](#7.2).

## Philosophy

Spaceship Prompt follows a well-defined philosophy that guides all development decisions:

| Principle | Description |
|-----------|-------------|
| **Show only what's needed** | The prompt should not be overloaded, showing only what the user needs at the moment |
| **Work out of the box** | Should work immediately after installation without additional configuration |
| **Be configurable** | While working without configuration, provide an easy-to-use interface for customization |
| **Maintain performance** | Changes should be made with performance in mind to keep the prompt fast and responsive |

Sources: [CONTRIBUTING.md:7-14]()

## Architecture Overview

The project begins in `spaceship.zsh`, which sources files from the `lib` folder, registers Zsh hooks, and initiates section loading. Sections are the modular components that display information in the prompt.

### Contribution and Architecture Flow

```mermaid
flowchart TD
    A["spaceship.zsh"] --> B["lib/"]
    A --> C["sections/"]
    
    B --> D["spaceship::prompt"]
    B --> E["spaceship::section"]
    B --> F["spaceship::async"]
    
    C --> G["git.zsh"]
    C --> H["node.zsh"]
    C --> I["...other sections"]
    
    J["Contributors"] --> K["1. Fork & Clone"]
    K --> L["2. Update Submodules"]
    L --> M["3. Make Changes"]
    M --> N["4. Test (make tests)"]
    N --> O["5. Submit PR"]
    
    M --> P["Section Development"]
    M --> Q["Core Enhancements"]
    M --> R["Documentation"]
    
    P --> C
    Q --> B
    R --> S["docs/"]
```

Sources: [CONTRIBUTING.md:16-20](), [CONTRIBUTING.md:44-54]()

## Development Setup

To set up a development environment for Spaceship Prompt, follow these steps:

1. **Fork** the repository on GitHub
2. **Clone** your fork: `git clone https://github.com/YOUR-USERNAME/spaceship-prompt.git`
3. **Update submodules**: `git submodule update --init --recursive`
4. **Make changes** (create a new branch for your changes)
5. **Test** your changes: `make tests`
6. **Add and commit** your changes
7. **Push** to your remote fork
8. **Open a pull request** targeting the `master` branch

Sources: [CONTRIBUTING.md:44-54]()

### Development Workflow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Local as "Local Repository"
    participant Remote as "Fork on GitHub"
    participant Upstream as "spaceship-prompt Repo"
    participant CI as "GitHub Actions"
    
    Dev->>Upstream: Fork repository
    Dev->>Local: git clone
    Dev->>Local: git submodule update
    Dev->>Local: Create branch
    Dev->>Local: Make changes
    Dev->>Local: Run make tests
    Dev->>Local: git add & commit
    Dev->>Remote: git push
    Dev->>Upstream: Create Pull Request
    Upstream->>CI: Trigger Actions
    CI->>Upstream: Report test results
    Upstream->>Dev: Review feedback
    Upstream->>Upstream: Merge PR
```

Sources: [CONTRIBUTING.md:44-54](), [.github/PULL_REQUEST_TEMPLATE.md:1-13]()

## Section Development

Sections are the core components of Spaceship Prompt. Each section is responsible for displaying specific information in the prompt, such as git status, current directory, or programming language version.

### Section Checklist

When creating a new section, follow this checklist:

- [ ] Add a section to `sections` folder
- [ ] Include the section in prompt order options in `spaceship.zsh` file
- [ ] Add tests for the section in `tests` folder
- [ ] Add documentation in `docs/sections` folder
  - [ ] Include a reference in `mkdocs.yml` file
  - [ ] Include a reference in `config/prompt.md` file
- [ ] Add the section to the registry in `docs/registry/internal.json`

Sources: [CONTRIBUTING.md:22-42]()

### Section Development Process

```mermaid
flowchart TD
    A["Create section file"] --> B["Define SPACESHIP_* options"]
    B --> C["Implement spaceship_* function"]
    C --> D["Test section functionality"]
    D --> E["Add documentation"]
    E --> F["Add to registry"]
    
    G["Section Structure"] --> H["Configuration Variables"]
    G --> I["spaceship_sectionname() Function"]
    I --> J["Check if section should show"]
    J --> K["Get section data"]
    K --> L["Format with spaceship::section"]
```

Sources: [docs/advanced/creating-section.md:68-125](), [CONTRIBUTING.md:32-42]()

### Section Structure Example

A typical section follows this structure:

```zsh
# Configuration variables
SPACESHIP_SECTION_SHOW="${SPACESHIP_SECTION_SHOW=true}"
SPACESHIP_SECTION_PREFIX="${SPACESHIP_SECTION_PREFIX="$SPACESHIP_PROMPT_DEFAULT_PREFIX"}"
SPACESHIP_SECTION_SUFFIX="${SPACESHIP_SECTION_SUFFIX="$SPACESHIP_PROMPT_DEFAULT_SUFFIX"}"
SPACESHIP_SECTION_SYMBOL="${SPACESHIP_SECTION_SYMBOL="🚀 "}"
SPACESHIP_SECTION_COLOR="${SPACESHIP_SECTION_COLOR="blue"}"

# Section function
spaceship_section() {
  # Return if section shouldn't be shown
  [[ $SPACESHIP_SECTION_SHOW == false ]] && return
  
  # Check if command exists
  spaceship::exists command_name || return
  
  # Check for relevant files or context
  [[ -f package.json || -d node_modules ]] || return
  
  # Get data
  local section_data="$(command_to_get_data)"
  
  # Display section using spaceship::section API
  spaceship::section::v4 \
    --color "$SPACESHIP_SECTION_COLOR" \
    --prefix "$SPACESHIP_SECTION_PREFIX" \
    --suffix "$SPACESHIP_SECTION_SUFFIX" \
    --symbol "$SPACESHIP_SECTION_SYMBOL" \
    "$section_data"
}
```

Sources: [docs/advanced/creating-section.md:68-125](), [docs/api/section.md:1-107]()

## Section Design Guidelines

When creating a section, follow these guidelines:

1. **Don't clutter the prompt**:
   - Good: `🚀 v1.2.3`
   - Bad: `🚀 spaceship#c3BhY2VzaGlw`

2. **Show only valuable information**:
   - Include information that changes frequently and is contextually relevant
   - Avoid showing settled project versions or framework details

3. **Ensure performance**:
   - Use async rendering for heavy operations
   - Keep lightweight checks synchronous

4. **Follow naming conventions**:
   - Use pattern: `SPACESHIP_SECTION_<OPTION>[_PROPERTY]`
   - Keep unique parts at the end: `SPACESHIP_GIT_STATUS_COLOR_BEHIND` (good)
   - Not: `SPACESHIP_GIT_STATUS_BEHIND_COLOR` (bad)

Sources: [docs/advanced/creating-section.md:9-45]()

## Testing

Spaceship uses `shunit2` for testing. Each section should have corresponding tests in the `tests` folder.

### Running Tests

To run all tests:

```zsh
make tests
```

Sources: [CONTRIBUTING.md:56-62]()

### Testing Structure

```mermaid
flowchart TD
    A["Section Code (sections/xyz.zsh)"] --> B["Test File (tests/xyz.test.zsh)"]
    B --> C["setUp() and tearDown()"]
    C --> D["test_* Functions"]
    D --> E["shunit2 Assertions"]
    
    F["make tests"] --> G["Run All Tests"]
    G --> H["Report Results"]
    
    I["Example Test Structure"] --> J["test_section_exists()"]
    I --> K["test_section_format()"]
    I --> L["test_section_options()"]
```

Sources: [CONTRIBUTING.md:56-62]()

## Documentation

The documentation website is built using mkdocs-material. Contributing to documentation is an important part of the project.

### Setting Up Documentation Environment

```zsh
# Install website dependencies
pip3 install -r requirements.txt

# Start a documentation server
make docs
```

Sources: [CONTRIBUTING.md:64-76]()

### Documentation Structure

```mermaid
flowchart TD
    A["docs/"] --> B["mkdocs.yml"]
    A --> C["sections/"]
    A --> D["advanced/"]
    A --> E["api/"]
    A --> F["registry/"]
    
    G["Doc Contribution Flow"] --> H["Write Markdown"]
    H --> I["Update mkdocs.yml"]
    I --> J["Test locally with make docs"]
    J --> K["Submit in PR"]
```

Sources: [CONTRIBUTING.md:64-76](), [docs/registry.md:1-19]()

### Translations

Translations are managed through Crowdin. Do not edit translation files manually. To contribute to translations, visit the Spaceship Crowdin page:

[https://translate.spaceship-prompt.sh/](https://translate.spaceship-prompt.sh/)

Sources: [CONTRIBUTING.md:78-82]()

## Registry System

Spaceship maintains a registry of sections to make it easy for users to discover both built-in and custom sections.

```mermaid
flowchart TD
    A["Registry System"] --> B["internal.json"]
    A --> C["external.json"]
    
    D["New Section"] --> E["Add to Registry"]
    E -->|"Built-in"| B
    E -->|"Custom"| C
    
    F["docs/registry/internal.json"] --> G["Built-in Sections"]
    H["docs/registry/external.json"] --> I["Custom Sections"]
```

Sources: [docs/registry.md:1-19](), [CONTRIBUTING.md:40](), [docs/advanced/creating-section.md:129-137]()

## Release Process

Spaceship follows semantic versioning using conventional commits and semantic-release for automated versioning.

### Release Workflow

```mermaid
flowchart TD
    A["Merge to master"] --> B["semantic-release"]
    B --> C["Analyze Commits"]
    C --> D["Determine Version"]
    D --> E["Generate Changelog"]
    E --> F["Create GitHub Release"]
    F --> G["Trigger Homebrew Update"]
    
    H["Conventional Commits"] --> I["feat: New feature (MINOR)"]
    H --> J["fix: Bug fix (PATCH)"]
    H --> K["BREAKING CHANGE: Major change (MAJOR)"]
```

Sources: [CONTRIBUTING.md:88-89](), [.github/workflows/homebrew.yml:1-22]()

## For Maintainers

Notes for maintainers of Spaceship Prompt:

- Version, changelog and release notes are generated automatically based on commit history
- The repository uses semantic versioning with conventional commits
- Issues and PRs must be replied to within 24 hours (at least acknowledge receipt)
- Every issue and PR should have a label
- Issues containing questions should be moved to discussions

Sources: [CONTRIBUTING.md:84-93]()

## Sharing Custom Sections

Once you've created a custom section, you can share it with the community:

1. Open a discussion topic in the GitHub repository
2. Add your section to the registry by contributing to `docs/registry/external.json`

Sources: [docs/advanced/creating-section.md:129-137]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [Makefile](Makefile)
- [scripts/install](scripts/install)
- [scripts/tests](scripts/tests)
- [scripts/uninstall](scripts/uninstall)
- [tests/cache.test.zsh](tests/cache.test.zsh)
- [tests/char.test.zsh](tests/char.test.zsh)
- [tests/dir.test.zsh](tests/dir.test.zsh)
- [tests/elm.test.zsh](tests/elm.test.zsh)
- [tests/hooks.test.zsh](tests/hooks.test.zsh)
- [tests/host.test.zsh](tests/host.test.zsh)
- [tests/section.test.zsh](tests/section.test.zsh)
- [tests/user.test.zsh](tests/user.test.zsh)
- [tests/utils.test.zsh](tests/utils.test.zsh)

</details>



The spaceship-prompt project uses a comprehensive testing framework to ensure reliability and correctness of the prompt rendering system. This document describes the testing architecture, explains how tests are organized, and provides guidance on writing and running tests. For information about the continuous integration and deployment process, see [CI/CD Pipeline](#7.2).

## Overview of the Testing Framework

Spaceship Prompt uses shunit2, a testing framework for shell scripts, combined with custom testing utilities specifically designed for testing a Zsh prompt. The testing framework enables automated verification of section rendering, utility functions, and other core components of the prompt system.

```mermaid
flowchart TD
    A["Test Runner (scripts/tests)"] --> B["Test Files (*.test.zsh)"]
    B --> C["shunit2 Framework"]
    B --> D["Spaceship Testkit"]
    D --> E["Prompt Rendering"]
    
    F["Test Hooks"] --> G["oneTimeSetUp()"]
    F --> H["setUp()"]
    F --> I["tearDown()"]
    F --> J["oneTimeTearDown()"]
    
    K["Assertion Functions"] --> L["assertEquals()"]
    K --> M["assertTrue()"]
    K --> N["assertFalse()"]
    
    B --> F
    B --> K
    C --> F
    C --> K
```

Sources: [tests/char.test.zsh:8-45](), [tests/section.test.zsh:8-25](), [scripts/tests:1-75]()

## Testing Infrastructure

### shunit2 Framework

At the core of the testing infrastructure is shunit2, a unit test framework for Bash scripts inspired by JUnit. All test files source shunit2 at the end to execute the tests.

### Test Runner

The `scripts/tests` script is a custom test runner that:
1. Finds all `.test.zsh` files in the repository
2. Checks if they are executable
3. Runs each test file
4. Collects and reports test results

```mermaid
flowchart LR
    A["Makefile: 'make tests'"] --> B["scripts/tests"]
    B --> C["find *.test.zsh"]
    C --> D["Execute each test"]
    D --> E["Report results"]
    
    D --> F["test1.test.zsh"]
    D --> G["test2.test.zsh"]
    D --> H["..."]
    
    F --> I["shunit2"]
    G --> I
    H --> I
```

Sources: [scripts/tests:28-72](), [Makefile:16-18]()

### Spaceship Testkit

The testing framework includes a custom testkit accessible via the `spaceship::testkit::render_prompt` function. This function allows tests to render a prompt with specific configurations and verify the output.

## Test Organization

Tests are organized by component, with each file focusing on testing a specific part of the prompt system:

1. **Section Tests**: Test files for each prompt section (user, host, dir, etc.)
2. **Core Component Tests**: Tests for core utilities and mechanisms (section, utils, cache, hooks)

Test files follow a consistent naming convention: `[component].test.zsh`

| Test File | Purpose |
|-----------|---------|
| char.test.zsh | Tests the prompt character section |
| dir.test.zsh | Tests the directory section rendering |
| user.test.zsh | Tests the username section rendering |
| section.test.zsh | Tests the section rendering mechanism |
| utils.test.zsh | Tests utility functions |
| cache.test.zsh | Tests cache functionality |
| hooks.test.zsh | Tests prompt hooks |

Sources: [tests/char.test.zsh:1-97](), [tests/dir.test.zsh:1-150](), [tests/section.test.zsh:1-110](), [tests/utils.test.zsh:1-171]()

## Test Structure

Each test file follows a similar structure:

```mermaid
flowchart TD
    A["Test File"] --> B["shunit2 Configuration"]
    A --> C["Hook Functions"]
    A --> D["Test Cases"]
    A --> E["shunit2 Source"]
    
    C --> C1["oneTimeSetUp()"]
    C --> C2["setUp()"]
    C --> C3["tearDown()"]
    C --> C4["oneTimeTearDown()"]
    
    D --> D1["test_component()"]
    D --> D2["test_component_feature()"]
    D --> D3["..."]
```

1. **shunit2 Configuration**: Sets up the environment for shunit2
2. **Hook Functions**:
   - `oneTimeSetUp()`: Runs once before all tests in the file
   - `setUp()`: Runs before each test case
   - `tearDown()`: Runs after each test case
   - `oneTimeTearDown()`: Runs once after all tests
3. **Test Cases**: Individual test functions, each testing a specific aspect
4. **shunit2 Source**: Sources the shunit2 framework to execute tests

Sources: [tests/char.test.zsh:8-45](), [tests/dir.test.zsh:8-43](), [tests/user.test.zsh:8-45]()

## Test Case Patterns

The test cases follow certain patterns:

### Section Rendering Tests

Tests for prompt sections typically:

1. Configure the section settings
2. Render the prompt
3. Assert that the rendered output matches the expected format

```
test_char() {
  SPACESHIP_CHAR_COLOR_SUCCESS=blue
  SPACESHIP_CHAR_SYMBOL_SUCCESS="S "

  local expected="%{%B%F{$SPACESHIP_CHAR_COLOR_SUCCESS}%}$SPACESHIP_CHAR_SYMBOL_SUCCESS%{%b%f%}"
  local actual="$(spaceship::testkit::render_prompt)"

  assertEquals "render char" "$expected" "$actual"
}
```

Sources: [tests/char.test.zsh:51-59](), [tests/dir.test.zsh:49-56](), [tests/user.test.zsh:47-57]()

### Configuration Tests

Many tests verify the behavior with different configuration settings:

```
test_user_show() {
  local expected="%{%B%}with %{%b%}%{%B%F{yellow}%}%n%{%b%f%}%{%B%} %{%b%}"

  SPACESHIP_USER_SHOW=true
  SSH_CONNECTION=''
  assertEquals "SHOW=true, SSH=false" "" "$(spaceship::testkit::render_prompt)"
  SSH_CONNECTION='ssh'
  assertEquals "SHOW=true, SSH=true" "$expected" "$(spaceship::testkit::render_prompt)"
  
  # Additional test cases for different configurations...
}
```

Sources: [tests/user.test.zsh:59-86](), [tests/host.test.zsh:55-105]()

### Utility Function Tests

Tests for utility functions directly test the function output:

```
test_exists() {
  mock() {}

  assertTrue  "command should exist"     '$(spaceship::exists cd)'
  assertFalse "command should not exist" '$(spaceship::exists d41d8cd)'
  assertTrue  "function should exist"    '$(spaceship::exists mock)'
}
```

Sources: [tests/utils.test.zsh:21-27](), [tests/cache.test.zsh:21-47]()

## Running Tests

Tests can be run using the Make target or directly using the test runner script:

```bash
# Run all tests
make tests

# Run individual test file
zsh tests/char.test.zsh
```

The test runner provides colorful output to indicate passing and failing tests.

Sources: [Makefile:16-18](), [scripts/tests:52-72]()

## Writing New Tests

To create a new test file for a component:

1. Create a file named `component.test.zsh` in the `tests` directory
2. Add the standard shunit2 boilerplate and hooks
3. Set up the necessary environment and configurations in the hooks
4. Write test cases for the component features
5. Source shunit2 at the end of the file

```mermaid
flowchart TD
    A["Create test file"] --> B["Add shunit2 boilerplate"]
    B --> C["Define hook functions"]
    C --> D["Write test cases"]
    D --> E["Source shunit2"]
    
    C --> C1["oneTimeSetUp()"]
    C --> C2["setUp()"]
    C --> C3["tearDown()"]
    C --> C4["oneTimeTearDown()"]
    
    D --> D1["test_feature1()"]
    D --> D2["test_feature2()"]
    D --> D3["test_feature3()"]
    
    D1 --> F["Configure environment"]
    D1 --> G["Render prompt"]
    D1 --> H["Assert results"]
```

Sources: [tests/char.test.zsh:1-97](), [tests/elm.test.zsh:1-141]()

## Testing Environment

The testing framework sets up a controlled environment for testing:

1. `TERM` is set to "xterm-256color"
2. Prompt order is configured to include only the sections being tested
3. Default section configurations are set in `setUp()`
4. Configuration variables are unset in `tearDown()` to prevent test interference

### Testing Repository Objects

For tests that involve Git repositories and similar environment setup:

```
test_dir_trunc_git() {
  local REPO="$SHUNIT_TMPDIR/dir/trunc_git/dir1/dir2/dir3"
  mkdir -p $REPO/dir4/dir5

  cd $REPO
  command git config init.defaultBranch >/dev/null
  command git init >/dev/null

  cd $REPO/dir4/dir5

  local expected="%{%B%}in %{%b%}%{%B%F{cyan}%}dir3/dir4/dir5%{%b%f%}%{%B%} %{%b%}"
  local actual="$(spaceship::testkit::render_prompt)"

  assertEquals "render truncated dir in git repos" "$expected" "$actual"
}
```

Sources: [tests/dir.test.zsh:96-110](), [tests/utils.test.zsh:37-49]()

## Conclusion

The testing framework in Spaceship Prompt provides a robust system for verifying the functionality of all components. It helps maintain reliability by ensuring that changes don't break existing functionality and that new features work as expected.

By following the established patterns and using the testing utilities, contributors can easily add tests for new features and modifications to the codebase.

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deps.yaml](.github/workflows/deps.yaml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/homebrew.yml](.github/workflows/homebrew.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/validate.yaml](.github/workflows/validate.yaml)
- [.gitignore](.gitignore)
- [.releaserc.json](.releaserc.json)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [async.zsh](async.zsh)
- [docs/advanced/creating-section.md](docs/advanced/creating-section.md)
- [docs/api/section.md](docs/api/section.md)
- [docs/assets/favicon.ico](docs/assets/favicon.ico)
- [docs/registry.md](docs/registry.md)

</details>



This document details the Continuous Integration and Continuous Deployment (CI/CD) pipeline used by Spaceship Prompt. The pipeline automates testing, validation, releasing, and distribution processes. For information about developing and contributing to Spaceship, see [Development and Contribution](#7).

## Overview

The Spaceship Prompt CI/CD pipeline runs entirely on GitHub Actions and automates several key processes:

1. Code validation via automated testing
2. Semantic versioning and release management
3. Distribution through package managers (npm, Homebrew)
4. Docker image building and publishing
5. Documentation building and deployment
6. Dependency updates

These processes ensure that code quality is maintained, new features are delivered consistently, and users always have access to the latest stable version of Spaceship Prompt.

Sources: [.github/workflows/validate.yaml](), [.github/workflows/release.yml](), [CONTRIBUTING.md:85-93]()

## Pipeline Architecture

The following diagram illustrates the overall architecture of the CI/CD pipeline:

```mermaid
flowchart TB
    subgraph "Triggers"
        push["Code Push\n(master/release branches)"]
        pr["Pull Request"]
        schedule["Scheduled Runs\n(Weekly)"]
        manual["Manual Trigger"]
    end

    subgraph "CI Processes"
        validate["validate\nRun Tests"]
        docs["docs\nBuild Documentation"]
    end

    subgraph "CD Processes"
        release["release\nSemantic Versioning"]
        docker["docker\nBuild Container"]
        homebrew["homebrew\nUpdate Formula"]
        npm["npm\nPublish Package"]
    end

    push --> validate
    push --> docs
    pr --> validate
    pr --> docs
    schedule --> release
    manual --> release

    release --> docker
    release --> homebrew
    release --> npm

    classDef process fill:#f5f5f5,stroke:#333,stroke-width:1px;
    classDef trigger fill:#f5f5f5,stroke:#333,stroke-width:1px;
    
    class validate,docs,release,docker,homebrew,npm process;
    class push,pr,schedule,manual trigger;
```

Sources: [.github/workflows/release.yml](), [.github/workflows/validate.yaml](), [.github/workflows/docker.yml](), [.github/workflows/homebrew.yml](), [.github/workflows/docs.yml]()

## Validation Workflow

The validation workflow runs automated tests to ensure code quality and functionality. It executes on both Ubuntu and macOS to ensure cross-platform compatibility.

```mermaid
flowchart TB
    subgraph "validate.yaml"
        trigger["Push to master/release\nor Pull Request"]
        
        subgraph "tests Job"
            checkout["Checkout Repository"]
            installZsh["Install Zsh\n(Linux only)"]
            printVersion["Print Zsh Version"]
            runTests["Run Tests\n(make tests)"]
        end
        
        subgraph "check Job"
            allsGreen["Check if all jobs succeeded"]
        end
        
        trigger --> checkout
        checkout --> installZsh
        installZsh --> printVersion
        printVersion --> runTests
        runTests --> allsGreen
    end
```

The validation workflow is defined in the `validate.yaml` file and contains the following key components:

1. **Triggers**: Pushes to `master`, release branches (`+([0-9])?(.{+([0-9]),x}).x`), `next`, and `beta` branches, as well as all pull requests.
2. **Strategy Matrix**: Tests run on both Ubuntu and macOS.
3. **Test Procedure**:
   - Checkout the repository with submodules
   - Install Zsh (on Linux)
   - Print Zsh version
   - Run tests with `make tests`
4. **Branch Protection**: The `check` job acts as a gate for branch protection rules.

Sources: [.github/workflows/validate.yaml]()

## Release Process

The release process is central to the CI/CD pipeline and follows semantic versioning principles based on conventional commits.

```mermaid
flowchart TB
    subgraph "release.yml"
        trigger["Weekly Schedule\nor Manual Trigger"]
        
        subgraph "release Job"
            checkout["Checkout Repository"]
            semanticRelease["Run semantic-release"]
            
            subgraph "semantic-release Plugins"
                analyzer["commit-analyzer\nDetermine Version"]
                notes["release-notes-generator\nGenerate Notes"]
                changelog["changelog\nUpdate CHANGELOG.md"]
                npm["npm\nPublish to npm"]
                github["github\nCreate GitHub Release"]
                license["license\nUpdate License Year"]
                replace["replace\nUpdate Version in Files"]
                git["git\nCommit Updated Files"]
            end
        end
        
        trigger --> checkout
        checkout --> semanticRelease
        semanticRelease --> analyzer
        analyzer --> notes
        notes --> changelog
        changelog --> npm
        npm --> github
        github --> license
        license --> replace
        replace --> git
    end
```

The release process:

1. **Triggers**: Runs every Wednesday at 12:00 UTC or can be manually triggered.
2. **Repository Check**: Only runs on the main `spaceship-prompt` repository.
3. **Semantic Release**: Uses `semantic-release` with several plugins:
   - `semantic-release-replace-plugin`: Updates version in `spaceship.zsh`
   - `@semantic-release/changelog`: Updates the CHANGELOG.md
   - `@semantic-release/git`: Commits the updated files
   - `semantic-release-license`: Updates license year if needed

The versioning follows [semantic versioning](https://semver.org/) rules based on [conventional commits](https://www.conventionalcommits.org/):

- `fix:` commits trigger PATCH releases (e.g., 1.0.0 → 1.0.1)
- `feat:` commits trigger MINOR releases (e.g., 1.0.0 → 1.1.0)
- `BREAKING CHANGE:` in commit body triggers MAJOR releases (e.g., 1.0.0 → 2.0.0)

Sources: [.github/workflows/release.yml](), [.releaserc.json](), [CONTRIBUTING.md:85-93]()

## Distribution Pipelines

After a release is published, several distribution processes are triggered:

### Docker Image Build

```mermaid
flowchart TB
    subgraph "docker.yml"
        releasePublished["Release Published"]
        
        subgraph "build Job"
            checkout["Checkout Repository\nwith Submodules"]
            login["Login to GitHub\nContainer Registry"]
            metadata["Extract Docker\nMetadata"]
            buildPush["Build and Push\nDocker Image"]
        end
        
        releasePublished --> checkout
        checkout --> login
        login --> metadata
        metadata --> buildPush
    end
```

The Docker workflow builds and publishes a Docker image to GitHub Container Registry (ghcr.io) when a new release is published.

Key steps:
1. Checkout the repository with submodules
2. Login to GitHub Container Registry
3. Extract metadata for Docker image (tags, labels)
4. Build and push the Docker image

Sources: [.github/workflows/docker.yml](), [Dockerfile]()

### Homebrew Formula Update

```mermaid
flowchart TB
    subgraph "homebrew.yml"
        releasePublished["Release Published"]
        
        subgraph "main Job"
            bumpFormula["Bump Homebrew Formula\nspaceship"]
        end
        
        releasePublished --> bumpFormula
    end
```

The Homebrew workflow updates the Homebrew formula when a new release is published, making it available for installation via Homebrew.

Sources: [.github/workflows/homebrew.yml]()

## Documentation Pipeline

The documentation pipeline builds and deploys the Spaceship Prompt documentation site and handles PR previews.

```mermaid
flowchart TB
    subgraph "docs.yml"
        pushMaster["Push to master"]
        prOpen["PR Opened/Reopened/Synchronized"]
        prClosed["PR Closed"]
        
        subgraph "deploy Job"
            checkoutDeploy["Checkout Repository"]
            setupPython["Setup Python"]
            installDeps["Install Dependencies"]
            buildSite["Build Site with MkDocs"]
            deployPages["Deploy to GitHub Pages"]
        end
        
        subgraph "pr-preview Job"
            checkoutPreview["Checkout Repository"]
            setupPythonPreview["Setup Python"]
            installDepsPreview["Install Dependencies"]
            buildSitePreview["Build Site with MkDocs"]
            deployPreview["Deploy PR Preview"]
        end
        
        subgraph "remove-pr-preview Job"
            removePRPreview["Remove PR Preview"]
        end
        
        pushMaster --> checkoutDeploy
        checkoutDeploy --> setupPython
        setupPython --> installDeps
        installDeps --> buildSite
        buildSite --> deployPages
        
        prOpen --> checkoutPreview
        checkoutPreview --> setupPythonPreview
        setupPythonPreview --> installDepsPreview
        installDepsPreview --> buildSitePreview
        buildSitePreview --> deployPreview
        
        prClosed --> removePRPreview
    end
```

The documentation workflow:

1. **Main Deployment**: When changes are pushed to the `master` branch, the documentation is built and deployed to GitHub Pages.
2. **PR Previews**: For pull requests that modify documentation, a preview environment is created to allow reviewing changes.
3. **Cleanup**: When a PR is closed, its preview environment is removed.

Sources: [.github/workflows/docs.yml]()

## Dependency Updates

The dependencies workflow automatically checks for updates to external dependencies and creates pull requests when updates are needed.

```mermaid
flowchart TB
    subgraph "deps.yaml"
        schedule["Weekly Schedule\n(Monday at 10:00 UTC)"]
        
        subgraph "zsh-async Job"
            checkout["Checkout Repository"]
            checkReleases["Check zsh-async Releases"]
            compareVersions{{"Is New Version Available?"}}
            updateZshAsync["Update zsh-async"]
            createPR["Create Pull Request"]
            doNothing["Do Nothing"]
        end
        
        schedule --> checkout
        checkout --> checkReleases
        checkReleases --> compareVersions
        compareVersions -->|Yes| updateZshAsync
        compareVersions -->|No| doNothing
        updateZshAsync --> createPR
    end
```

The dependencies workflow:

1. **Scheduling**: Runs every Monday at 10:00 UTC.
2. **Dependency Check**: Checks if a new version of `zsh-async` is available.
3. **Update Process**: If a new version is available, downloads it and updates the local copy.
4. **Pull Request**: Creates a pull request with the updates for review.

Sources: [.github/workflows/deps.yaml]()

## Configuration Files

Several key files configure the CI/CD pipeline:

### Semantic Release Configuration

The `.releaserc.json` file configures the semantic-release process with the following plugins:

- `@semantic-release/commit-analyzer`: Analyzes commits to determine version
- `@semantic-release/release-notes-generator`: Generates release notes
- `@semantic-release/npm`: Publishes to npm
- `@semantic-release/github`: Creates GitHub releases
- `@semantic-release/changelog`: Updates CHANGELOG.md
- `semantic-release-license`: Updates LICENSE.md year if needed
- `semantic-release-replace-plugin`: Updates version in `spaceship.zsh`
- `@semantic-release/git`: Commits updated files

This configuration ensures that version numbers are automatically determined and consistently applied throughout the codebase.

Sources: [.releaserc.json]()

## Workflow Between Components

The following diagram shows the interaction between different components of the CI/CD pipeline:

```mermaid
sequenceDiagram
    actor Developer
    participant GitHub
    participant Validation as validate workflow
    participant Release as release workflow
    participant Distribution as docker/homebrew/npm
    participant Docs as docs workflow
    
    Developer->>GitHub: Push code or Create PR
    GitHub->>Validation: Trigger validation
    Validation->>GitHub: Report status
    
    alt Weekly Schedule or Manual Trigger
        GitHub->>Release: Trigger release
        Release->>GitHub: Create release
        GitHub->>Distribution: Trigger distribution
        Distribution->>GitHub: Publish artifacts
    end
    
    alt Push to master or PR with docs changes
        GitHub->>Docs: Trigger docs build
        Docs->>GitHub: Deploy docs
    end
```

This sequence diagram shows how different components of the pipeline interact based on different triggers. The validation workflow runs for all code changes, while releases are typically scheduled weekly. Documentation builds are triggered by changes to documentation files.

Sources: [.github/workflows/release.yml](), [.github/workflows/validate.yaml](), [.github/workflows/docker.yml](), [.github/workflows/homebrew.yml](), [.github/workflows/docs.yml]()

## Best Practices for Contributors

Contributors should be aware of the following practices to effectively work with the CI/CD pipeline:

1. **Use Conventional Commits**: Follow the [conventional commits](https://www.conventionalcommits.org/) format to ensure proper versioning:
   ```
   feat: add new feature
   fix: correct bug
   docs: update documentation
   style: formatting changes
   refactor: code restructuring without feature changes
   test: add or update tests
   chore: maintenance tasks
   ```

2. **Wait for CI Validation**: Before merging a PR, wait for the validation workflow to complete successfully.

3. **Documentation**: When adding new features, update the documentation accordingly to ensure it remains current.

4. **Testing**: Ensure that tests are included for new features or bug fixes.

Sources: [CONTRIBUTING.md:85-93]()

## Conclusion

The CI/CD pipeline in Spaceship Prompt provides a robust system for automating the development workflow, from validation to deployment. By leveraging GitHub Actions, semantic versioning, and automated distribution channels, the project maintains high quality standards while enabling rapid iteration and release.

The modular design of the pipeline allows for easy maintenance and extension, making it possible to add new distribution channels or validation steps as needed.

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [crowdin.yml](crowdin.yml)
- [docs/assets/styles/announce.css](docs/assets/styles/announce.css)
- [docs/assets/styles/companies.css](docs/assets/styles/companies.css)
- [docs/assets/styles/hero.css](docs/assets/styles/hero.css)
- [docs/assets/styles/themes.css](docs/assets/styles/themes.css)
- [docs/config/prompt.md](docs/config/prompt.md)
- [docs/overrides/index.html](docs/overrides/index.html)
- [docs/overrides/main.html](docs/overrides/main.html)
- [docs/registry/internal.json](docs/registry/internal.json)
- [docs/sections/index.md](docs/sections/index.md)
- [docs/sections/uv.md](docs/sections/uv.md)
- [mkdocs.yml](mkdocs.yml)
- [requirements.txt](requirements.txt)

</details>



The Spaceship Prompt documentation system provides comprehensive documentation for users and contributors. This page details how the documentation is structured, built, and translated, focusing on the technical aspects of the documentation infrastructure rather than the content itself.

## Overview

Spaceship Prompt uses [MkDocs](https://www.mkdocs.org/) with the Material theme to generate its documentation website. The system supports multiple languages, has a consistent section format, and provides various navigation features to help users find the information they need.

Sources: [mkdocs.yml:1-129](), [requirements.txt:1-4]()

## Documentation Architecture

```mermaid
flowchart TB
    subgraph "Documentation Source"
        A["Markdown Files"]
        B["Navigation Structure"]
        C["Configuration"]
        D["Assets"]
        E["Overrides"]
    end

    subgraph "Build System"
        F["MkDocs"]
        G["Plugins"]
        H["Theme"]
    end

    subgraph "Output"
        I["Static HTML Site"]
        J["Multi-language Versions"]
        K["Search Index"]
    end

    A --> F
    B --> F
    C --> F
    D --> F
    E --> F
    
    F --> G
    F --> H
    
    G --> I
    H --> I
    
    I --> J
    I --> K
```

Sources: [mkdocs.yml:1-13](), [requirements.txt:1-4]()

The documentation system is centered around MkDocs, a static site generator specifically designed for documentation websites. The core components include:

1. **MkDocs Core**: Processes Markdown files and generates HTML
2. **Material Theme**: Provides the visual styling and components
3. **Configuration**: Defined in `mkdocs.yml`
4. **Content**: Written in Markdown files organized in the `docs/` directory
5. **Custom Overrides**: Templates in `docs/overrides/` to extend the theme

### Key Technologies

| Component | Purpose | File |
|-----------|---------|------|
| MkDocs | Static site generator | `requirements.txt` |
| Material Theme | Modern UI theme | `mkdocs.yml:11-40` |
| mkdocs-static-i18n | Internationalization support | `requirements.txt` |
| mkdocs-redirects | URL redirection | `requirements.txt` |
| Crowdin | Translation management | `crowdin.yml` |

Sources: [mkdocs.yml:11-40](), [requirements.txt:1-4](), [crowdin.yml:1-13]()

## Content Organization

The documentation content follows a hierarchical structure defined in the `nav` section of `mkdocs.yml`:

```mermaid
flowchart TD
    A["Home"] --> B["Getting Started"]
    A --> C["Configuration"]
    A --> D["Built-in Sections"]
    A --> E["Advanced"]
    A --> F["Registry"]
    A --> G["FAQ"]
    A --> H["Blog"]
    A --> I["Contribute"]
    
    C --> C1["Introduction"]
    C --> C2["Prompt Configuration"]
    C --> C3["Loading Custom Sections"]
    
    D --> D1["User Section"]
    D --> D2["Directory Section"]
    D --> D3["Git Section"]
    D --> D4["...Other Sections"]
    
    E --> E1["Creating Custom Sections"]
    E --> E2["Per-directory Configuration"]
    E --> E3["API"]
    
    E3 --> E3A["Environment"]
    E3 --> E3B["Sections"]
    E3 --> E3C["General Utilities"]
    E3 --> E3D["Testing Kit"]
```

Sources: [mkdocs.yml:41-127]()

Each section of documentation corresponds to a specific aspect of the Spaceship Prompt system. The sections are organized into a hierarchy that reflects the structure of the prompt system and user workflow.

### Section Documentation Format

Each built-in section of Spaceship Prompt has its own documentation page following a consistent format:

1. **Title** - The name of the section
2. **Description** - A brief explanation of what the section displays
3. **Configuration Options** - A table of environment variables that control the section's behavior

Example from the UV section:

```
# uv-managed virtualenv (uv)

!!! important "This section is rendered asynchronously by default"

!!! info
    [**uv**](https://docs.astral.sh/uv/) is a workflow tool, written in Rust.

The `uv` section displays the version of the Python inside the `.venv` environment created by `uv` at the root of the project.

...

## Options

| Variable              |              Default               | Meaning                             |
| :-------------------- | :--------------------------------: | ----------------------------------- |
| `SPACESHIP_UV_SHOW`   |               `true`               | Show section                        |
| `SPACESHIP_UV_ASYNC`  |               `true`               | Render section asynchronously       |
...
```

Sources: [docs/sections/uv.md:1-25](), [docs/config/prompt.md:1-32]()

## Internationalization System

Spaceship Prompt's documentation is translated into multiple languages using a combination of MkDocs plugins and Crowdin for translation management.

```mermaid
flowchart LR
    subgraph "English Source"
        A["Markdown Files"]
    end
    
    subgraph "Translation Process"
        B["Crowdin"]
        C["Pull Request"]
    end
    
    subgraph "Build Process"
        D["mkdocs-static-i18n"]
        E["Language Folders"]
    end
    
    subgraph "Output"
        F["Multi-language Site"]
        G["Language Selector"]
    end
    
    A --> B
    B --> C
    C --> E
    
    E --> D
    D --> F
    F --> G
```

Sources: [mkdocs.yml:189-231](), [crowdin.yml:1-13]()

The internationalization system includes:

1. **Supported Languages**:
   - English (default)
   - German
   - French
   - Ukrainian
   - Chinese

2. **Translation Workflow**:
   - Source files are uploaded to Crowdin
   - Translators contribute translations
   - Completed translations are pulled via PRs
   - Files are organized in language-specific folders (`docs/de/`, `docs/fr/`, etc.)

3. **Build Configuration**:
   - The `mkdocs-static-i18n` plugin processes the files
   - Language-specific navigation is generated
   - A language selector is displayed in the UI

### Crowdin Configuration

Crowdin is configured to:
- Pull request title: "docs(i18n): New Crowdin updates"
- Add labels: "docs", "translations"
- Commit message format: "docs(i18n): New translations for %original_file_name% (%language%)"
- Source files: `/docs/**/*.md` (excluding already translated files and blog posts)
- Translation pattern: `/docs/%two_letters_code%/**/%original_file_name%`

Sources: [crowdin.yml:1-13]()

## Theme and Styling

The documentation uses the Material theme for MkDocs with custom styling and overrides.

```mermaid
flowchart TD
    A["mkdocs-material Theme"] --> B["Custom Overrides"]
    A --> C["Custom Styles"]
    
    B --> B1["main.html"]
    B --> B2["index.html"]
    
    C --> C1["themes.css"]
    C --> C2["hero.css"]
    C --> C3["companies.css"]
    C --> C4["announce.css"]
    C --> C5["embed.css"]
    C --> C6["registry.css"]
    
    B1 --> D["Page Layout"]
    B2 --> E["Homepage"]
    
    C1 --> F["Color Schemes"]
    C2 --> G["Hero Section"]
    C3 --> H["Companies Section"]
    C4 --> I["Announcement Bar"]
```

Sources: [mkdocs.yml:11-40](), [mkdocs.yml:164-170](), [docs/overrides/main.html:1-61](), [docs/overrides/index.html:1-63](), [docs/assets/styles/themes.css:1-30](), [docs/assets/styles/hero.css:1-96](), [docs/assets/styles/companies.css:1-49](), [docs/assets/styles/announce.css:1-25]()

### Theme Customizations

1. **Colors and Palette**:
   - Primary color: Dark purple (#221c3e)
   - Accent color: Red (#c34435)
   - Both light and dark modes supported

2. **Navigation Features**:
   - Section navigation
   - Tabbed navigation
   - Table of contents integration
   - Search highlighting

3. **Custom Components**:
   - Hero section on homepage
   - Companies showcase
   - Announcement bar (currently showing support for Ukraine)
   - Section registry with search

Sources: [mkdocs.yml:11-40](), [docs/assets/styles/themes.css:1-30]()

## Registry System

The documentation includes a registry of all available sections, both built-in and external.

```mermaid
flowchart LR
    A["internal.json"] --> B["Registry System"]
    C["External Registry"] --> B
    
    B --> D["Search Functionality"]
    B --> E["Section Listing"]
    
    D --> F["Immediate Filtering"]
    E --> G["Section Categorization"]
    
    F --> H["User Interface"]
    G --> H
```

Sources: [docs/registry/internal.json:1-389](), [docs/sections/index.md:1-14](), [mkdocs.yml:174]()

The registry system consists of:

1. **Internal Registry**: JSON file listing all built-in sections
2. **Section Metadata**:
   - Name
   - URL
   - Description
   - Internal flag

3. **Search Interface**: JavaScript-powered search functionality that filters sections as you type
4. **Section Listings**: Categorized displays of available sections

Sources: [docs/registry/internal.json:1-389](), [docs/sections/index.md:1-14]()

## Build and Deployment Process

```mermaid
flowchart TD
    A["Source Files"] --> B["MkDocs Build"]
    B --> C["Static HTML Site"]
    C --> D["Netlify Deployment"]
    
    E["Markdown Extensions"] --> B
    F["Plugins"] --> B
    G["Theme Configuration"] --> B
    
    B --> H["Multi-language Versions"]
    B --> I["Search Index"]
    B --> J["Redirects"]
```

Sources: [mkdocs.yml:129-188](), [docs/overrides/main.html:35-40]()

The build process involves:

1. **MkDocs Build**: Converting Markdown to HTML
2. **Markdown Extensions**:
   - Code highlighting with PyMdown Extensions
   - Table support
   - Admonitions (notes, warnings)
   - Tabbed content

3. **Plugins**:
   - Search (with multi-language support)
   - Redirects for URL migrations
   - Internationalization

4. **Deployment**: The site is deployed to Netlify as mentioned in the footer

Sources: [mkdocs.yml:129-188](), [mkdocs.yml:176-188]()

## Analytics and Tracking

The documentation uses two analytics solutions:

1. **Google Analytics**: Configured in `mkdocs.yml`
2. **Self-hosted Umami**: Added via custom override in `main.html`

This provides insights into documentation usage while respecting user privacy.

Sources: [mkdocs.yml:152-155](), [docs/overrides/main.html:50-60]()

## Contributing to Documentation

The documentation system is designed to be contributor-friendly:

1. **Markdown Format**: All content is written in Markdown
2. **Consistent Structure**: Section documentation follows a standardized format
3. **Translation System**: Crowdin makes contributing translations accessible
4. **GitHub Integration**: Pull requests for documentation changes follow the same process as code changes

The project welcomes contributions to documentation improvements, translations, and section additions.

Sources: [crowdin.yml:1-13](), [.github/FUNDING.yml:1-10]()

## Summary

The Spaceship Prompt documentation system is a comprehensive solution built on modern documentation tools. It provides multilingual support, consistent section documentation, and an intuitive navigation structure to help users understand and configure the prompt.

The system balances technical depth with accessibility, making it useful for both new users and advanced contributors. The use of MkDocs with the Material theme creates a responsive, searchable, and visually appealing documentation site.

---

# Page: Extensions and Registry

# Extensions and Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/homebrew.yml](.github/workflows/homebrew.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/advanced/creating-section.md](docs/advanced/creating-section.md)
- [docs/api/section.md](docs/api/section.md)
- [docs/registry.md](docs/registry.md)
- [docs/registry/external.json](docs/registry/external.json)
- [docs/registry/schema.json](docs/registry/schema.json)
- [docs/sections/azure.md](docs/sections/azure.md)
- [sections/azure.zsh](sections/azure.zsh)
- [tests/azure.test.zsh](tests/azure.test.zsh)

</details>



This page documents the extension system for Spaceship Prompt and the registry mechanism that catalogs both built-in and community-contributed sections. For information about creating individual custom sections, see [Creating Custom Sections](#5).

## Extension System Overview

Spaceship Prompt is built on a modular architecture where functionality is organized into "sections" - individual components that display specific information in your prompt. While Spaceship comes with many built-in sections, its true power lies in extensibility.

```mermaid
flowchart TD
    subgraph "Spaceship Core"
        A["spaceship.zsh"] --> B["Rendering Engine"]
        A --> C["Configuration System"]
        A --> D["Section Manager"]
    end
    
    subgraph "Section Types"
        E["Built-in Sections"] -.-> D
        F["External Sections"] -.-> D
    end
    
    subgraph "Registry System"
        G["Internal Registry"]
        H["External Registry"]
    end
    
    E --> G
    F --> H
    
    I["User Terminal"] --> A
    J["Section Output"] --> I
    
    D --> J
```

The extension system allows you to:

1. Use community-created sections
2. Create custom sections for your specific needs 
3. Share your sections with the community

Sources: [CONTRIBUTING.md:27-42](), [docs/advanced/creating-section.md:1-137]()

## Registry System Architecture

The Registry is a catalog of all available sections for Spaceship Prompt, divided into built-in (internal) sections and community-contributed (external) sections.

```mermaid
flowchart LR
    subgraph "Registry System"
        A["Registry Schema\n(schema.json)"] --> B["Validation"]
        
        subgraph "Section Catalogs"
            C["Internal Registry\n(Built-in Sections)"]
            D["External Registry\n(Community Sections)"]
        end
        
        B --> C
        B --> D
    end
    
    subgraph "Web Interface"
        E["Registry Page\n(docs/registry.md)"] --> F["Search & Browse"]
    end
    
    C --> E
    D --> E
    
    G["User"] --> F
    H["Contributors"] --> I["PR to External Registry"]
    I --> D
```

The registry system consists of:

1. **Schema Definition**: JSON schema that defines the structure of registry entries
2. **Internal Registry**: Catalog of built-in sections
3. **External Registry**: Catalog of community-contributed sections
4. **Web Interface**: Search interface for browsing available sections

Sources: [docs/registry/schema.json:1-30](), [docs/registry/external.json:1-75](), [docs/registry.md:1-19]()

## External Sections Registry

The external registry maintains a list of community-contributed sections available for installation. Each entry contains metadata about the section:

| Field | Description |
|-------|-------------|
| `name` | Section identifier (e.g., "ip", "flutter") |
| `url` | GitHub repository URL |
| `description` | Brief explanation of the section's purpose |

Currently, the external registry includes sections for:

- Development technologies (Flutter, React, Vue, Ember)
- Build tools (Maven, Gradle)
- System information (IP address, network namespace)
- Cloud services (Confluent Cloud)
- And more

Sources: [docs/registry/external.json:1-75]()

## Creating and Registering Custom Sections

### Section Development Guidelines

When creating a custom section, follow these guidelines to maintain Spaceship's philosophy:

1. **Show only necessary information** - Keep sections minimal and relevant
2. **Focus on speed** - Use async rendering for heavy operations
3. **Follow naming conventions** - Use `SPACESHIP_SECTION_<OPTION>[_PROPERTY]` pattern
4. **Provide configuration options** - Make sections customizable

### Section Structure Example

A typical section follows this structure:

```zsh
# Configuration variables
SPACESHIP_MYSECTION_SHOW="${SPACESHIP_MYSECTION_SHOW=true}"
SPACESHIP_MYSECTION_ASYNC="${SPACESHIP_MYSECTION_ASYNC=true}"
SPACESHIP_MYSECTION_PREFIX="${SPACESHIP_MYSECTION_PREFIX="$SPACESHIP_PROMPT_DEFAULT_PREFIX"}"
SPACESHIP_MYSECTION_SUFFIX="${SPACESHIP_MYSECTION_SUFFIX="$SPACESHIP_PROMPT_DEFAULT_SUFFIX"}"
SPACESHIP_MYSECTION_SYMBOL="${SPACESHIP_MYSECTION_SYMBOL="🚀 "}"
SPACESHIP_MYSECTION_COLOR="${SPACESHIP_MYSECTION_COLOR="blue"}"

# Section function
spaceship_mysection() {
  # Show section only when conditions are met
  [[ $SPACESHIP_MYSECTION_SHOW == false ]] && return
  
  # Check if required tools exist
  spaceship::exists required_tool || return
  
  # Check context relevance (files, env vars, etc)
  # ...
  
  # Get and process data
  local section_data="value"
  
  # Display section using the section API
  spaceship::section::v4 \
    --color "$SPACESHIP_MYSECTION_COLOR" \
    --prefix "$SPACESHIP_MYSECTION_PREFIX" \
    --suffix "$SPACESHIP_MYSECTION_SUFFIX" \
    --symbol "$SPACESHIP_MYSECTION_SYMBOL" \
    "$section_data"
}
```

The section function is built using the [`spaceship::section::v4`]() API, which takes parameters for formatting and the content to display.

Sources: [docs/advanced/creating-section.md:59-125](), [docs/api/section.md:32-49](), [sections/azure.zsh:1-42]()

### Using the Section Template

The simplest way to create a new section is to use the official section template repository:

1. Use the [spaceship-section](https://github.com/spaceship-prompt/spaceship-section) template
2. Implement your section logic following the guidelines
3. Test your section thoroughly

For a real-world example, see the Azure section implementation:

Sources: [sections/azure.zsh:1-42](), [tests/azure.test.zsh:1-62](), [docs/sections/azure.md:1-19]()

### Adding to the Registry

Once your section is ready, you can add it to the external registry:

1. Create a GitHub repository for your section
2. Add an entry to the `docs/registry/external.json` file via pull request
3. The entry must follow the schema defined in `docs/registry/schema.json`

Example registry entry:
```json
{
  "name": "mysection",
  "url": "https://github.com/username/spaceship-mysection",
  "description": "A section for Spaceship prompt to show useful information."
}
```

Sources: [docs/registry/external.json:3-73](), [docs/registry/schema.json:8-28](), [CONTRIBUTING.md:40]()

## Installing and Using External Sections

External sections can be installed using various methods, depending on your Zsh plugin manager:

```mermaid
flowchart LR
    subgraph "Installation Methods"
        A["Git Clone"] 
        B["Plugin Manager"]
        C["npm"]
    end
    
    D["External Section Repository"] --> A
    D --> B
    D --> C
    
    A --> E["source section.zsh"]
    B --> F["Load Plugin"]
    C --> G["Global Installation"]
    
    E --> H["Section Available"]
    F --> H
    G --> H
    
    H --> I["Add to SPACESHIP_PROMPT_ORDER"]
```

To use an installed external section:

1. Install the section using your preferred method
2. Add the section to your `SPACESHIP_PROMPT_ORDER` in your `.zshrc` file
3. Configure section options as needed

Sources: [docs/advanced/creating-section.md:131-137]()

## Contributing to the Registry

The Spaceship community encourages contributions to the external registry. To add your section:

1. Ensure your section follows the guidelines in the [Creating Custom Sections](#5) page
2. Make your repository public on GitHub
3. Submit a pull request with your entry to `docs/registry/external.json`
4. Optionally, share your section in the [Spaceship discussions forum](https://github.com/spaceship-prompt/spaceship-prompt/discussions)

The maintainers will review your submission and merge it if it meets the quality standards.

Sources: [CONTRIBUTING.md:22-42](), [docs/advanced/creating-section.md:131-137](), [docs/registry.md:7]()

## Registry Search Interface

Spaceship provides a web interface for browsing and searching both internal and external sections. This interface is available on the [Spaceship documentation website](https://spaceship-prompt.sh/registry/).

The search interface allows you to:

1. Search sections by name, description, or type
2. Find installation instructions for each section
3. Discover new functionality for your prompt

Sources: [docs/registry.md:1-19]()