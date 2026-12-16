<!-- source: DeepWiki mcp.deepwiki.com · repo rowboatlabs/rowboat · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/x-tests.yml](.github/workflows/x-tests.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [apps/x/DEV_SANDBOX.md](apps/x/DEV_SANDBOX.md)
- [apps/x/apps/main/src/node-guard.ts](apps/x/apps/main/src/node-guard.ts)
- [apps/x/apps/server/src/config.ts](apps/x/apps/server/src/config.ts)
- [apps/x/demo.gif](apps/x/demo.gif)
- [apps/x/package.json](apps/x/package.json)
- [apps/x/packages/core/src/apps/constants.ts](apps/x/packages/core/src/apps/constants.ts)
- [apps/x/packages/shared/package.json](apps/x/packages/shared/package.json)
- [apps/x/scripts/dev-sandbox.mjs](apps/x/scripts/dev-sandbox.mjs)
- [assets/readme-dark/apps.png](assets/readme-dark/apps.png)
- [assets/readme-dark/background-agents.png](assets/readme-dark/background-agents.png)
- [assets/readme-dark/brain.png](assets/readme-dark/brain.png)
- [assets/readme-dark/browser.png](assets/readme-dark/browser.png)
- [assets/readme-dark/code-mode.png](assets/readme-dark/code-mode.png)
- [assets/readme-dark/email.png](assets/readme-dark/email.png)
- [assets/readme-dark/hero-video.png](assets/readme-dark/hero-video.png)
- [assets/readme-dark/integrations.png](assets/readme-dark/integrations.png)

</details>



Rowboat is an open-source AI coworker that indexes your work into a living knowledge graph and provides built-in surfaces to act on it. The repository primarily focuses on a **local-first desktop AI coworker** implemented as an Electron application, along with a server for collaborative spaces and a mobile companion.

The core philosophy is **local-first**: your data lives on your machine as plain Markdown files in an Obsidian-compatible vault, giving you complete control and transparency [README.md:173-178]().

## Purpose and Scope

Rowboat is a desktop AI coworker with a memory of your work and built-in surfaces to act on it [README.md:8](). It indexes your work into a living knowledge graph [README.md:37](). The project consists of several key components:

*   **Desktop Application (Rowboat X)**: This is the main Electron-based desktop application (`apps/x`) that provides the user interface and core functionality. It includes features like a knowledge graph ("Brain"), an email client, a built-in browser, meeting notes, and "Code Mode" for AI-driven coding [README.md:58-113]().
*   **Harbor Spaces Server**: A backend server (`apps/harbor`) designed to manage collaborative "Spaces" and facilitate real-time interaction.
*   **Headless Server Package**: A standalone server package (`apps/server`) that provides core Rowboat functionalities, potentially for integration into other systems or for running agents in a headless environment.
*   **Mobile Companion**: A mobile application (not explicitly detailed in the provided files but mentioned in the prompt) that complements the desktop experience.

The system emphasizes a local Markdown knowledge graph philosophy, where all information is stored locally in an editable and inspectable format [README.md:173-178]().

## System Architecture

### High-Level Architecture

```mermaid
graph TD
    subgraph DesktopApp["Desktop Application (Rowboat X)"]
        ElectronMain["Electron Main Process<br/>apps/main"]
        ElectronRenderer["React Renderer<br/>apps/renderer"]
        ElectronPreload["Preload Script<br/>apps/preload"]
        XCore["@x/core Package<br/>packages/core"]
        XShared["@x/shared Package<br/>packages/shared"]
        XClient["@x/client Package<br/>packages/client"]
        
        ElectronMain -->|"IPC"| ElectronRenderer
        ElectronMain --> ElectronPreload
        ElectronMain --> XCore
        ElectronRenderer --> ElectronPreload
        XCore --> XShared
        XCore --> XClient
    end
    
    subgraph BackendServices["Backend Services"]
        HarborServer["Harbor Spaces Server<br/>apps/harbor"]
        StandaloneServer["Rowboat Server Package<br/>apps/server"]
    end
    
    subgraph LocalStorage["Local Filesystem"]
        WorkDir["~/.rowboat/<br/>Workspace Directory"]
        ConfigDir["~/.rowboat/config/<br/>Configuration Files"]
    end
    
    subgraph External["External Integrations"]
        LLMProviders["LLM Providers<br/>(Ollama, LM Studio, APIs)"]
        GoogleAPIs["Google APIs<br/>(Gmail, Calendar)"]
        ExternalTools["External Tools<br/>(Composio, MCP)"]
    end
    
    ElectronMain <--> StandaloneServer
    ElectronMain <--> HarborServer
    XCore <--> WorkDir
    XCore <--> ConfigDir
    XCore <--> LLMProviders
    XCore <--> GoogleAPIs
    XCore <--> ExternalTools
    StandaloneServer <--> WorkDir
    StandaloneServer <--> ConfigDir
    HarborServer <--> WorkDir
```
Sources: [apps/x/package.json:7-17](), [apps/x/scripts/dev-sandbox.mjs:36-37](), [apps/x/apps/server/src/config.ts:15-16](), [apps/x/packages/core/src/apps/constants.ts:7](), [README.md:143-168]()

### Code Entity to System Component Mapping

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A[("Desktop Application")]
        B[("Harbor Spaces Server")]
        C[("Headless Server Package")]
        D[("Local Markdown Knowledge Graph")]
        E[("Workspace Directory")]
        F[("Configuration Files")]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        G["apps/x (Electron App)"]
        H["apps/harbor (Harbor Server)"]
        I["apps/server (Standalone Server)"]
        J["packages/core (Core Logic)"]
        K["packages/shared (Shared Utilities)"]
        L["packages/client (Client-side Logic)"]
        M["~/.rowboat (WorkDir)"]
        N["~/.rowboat/config (ConfigDir)"]
        O["apps/x/scripts/dev-sandbox.mjs (Dev Sandbox)"]
    end

    A --> G
    B --> H
    C --> I
    D --> J
    E --> M
    F --> N

    G --> J
    G --> K
    G --> L
    G --> M
    G --> N
    G --> O
    I --> M
    I --> N
    H --> M
```
Sources: [apps/x/package.json:2-16](), [apps/x/scripts/dev-sandbox.mjs:36-37](), [apps/x/apps/server/src/config.ts:15-16](), [apps/x/packages/core/src/apps/constants.ts:7]()

## Core Concepts

Rowboat is built around several core concepts that enable its functionality as an AI coworker. These include a "Brain" or knowledge graph, the workspace directory, turns and sessions for agent interactions, and various components like agents, skills, and tools. The system also supports collaborative "Spaces," a "Code Mode" for AI-assisted development, and "Mini Apps" for extending functionality. A fundamental principle is the local-first approach, ensuring user data control and privacy.

For details, see [Core Concepts](#1.2).

## Getting Started

To begin using Rowboat, users can install the desktop application. Developers can leverage a development sandbox script for isolated instances. The onboarding process guides users through model setup, account connections, and an introduction to "Code Mode." Configuration files located in `~/.rowboat/config` allow for customization of various aspects of the application.

For details, see [Getting Started](#1.3).

Sources: [README.md:137-168](), [apps/x/scripts/dev-sandbox.mjs:1-151]()

---

