<!-- source: DeepWiki mcp.deepwiki.com · repo spaceship-prompt/spaceship-prompt · page 1 Overview · fetched 2026-11-19 -->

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

