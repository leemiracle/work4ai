<!-- source: DeepWiki mcp.deepwiki.com · repo HBAI-Ltd/Toonflow-app · page 7 Plugin System · fetched 2026-11-12 -->

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/release.yml
- apps/desktop/scripts/release.ts
- apps/web/src/components/settings/panels/pluginMarket/index.vue
- docs/development.md

</details>



Toonflow is designed with extensibility at its core, allowing users and developers to expand its capabilities through a robust plugin system. This system encompasses various plugin types: Nodes, Tools, Skills, Providers, and File Extensions. Each type serves a distinct purpose, enabling customization of the canvas, agent behaviors, media generation, and file handling [docs/development.md:7-17]().

This page provides a high-level overview of the plugin ecosystem, their formats, installation mechanisms, and management interfaces. For detailed technical documentation on each plugin type, refer to their respective child pages:
- [Node Scaffold & Built-in Nodes](#7.1)
- [Tool Scaffold & Built-in Tools](#7.2)
- [File Extensions (ext)](#7.3)
- [Plugin Market & Installation](#7.4)

Sources:
* [docs/development.md:7-17]()

## Plugin Types Overview

Toonflow's plugin system allows for deep customization and extension across different parts of the application. The primary plugin types are:

*   **Nodes**: Extend the infinite canvas with interactive components, input/output ports, and node operations via `packages/nodeScaffold` [docs/development.md:13]().
*   **Tools**: Enhance the AI Agent's capabilities by providing access to workspace operations, search, media generation, and interactive UIs via `packages/toolScaffold` [docs/development.md:14]().
*   **Skills**: Define creative workflows, methods, and operational conventions for the AI Agent using Markdown-based `SKILL.md` files under `packages/skills` [docs/development.md:15]().
*   **Providers**: Adapt Toonflow to various external model platforms by defining model lists, request parameters, and media return formats via `packages/providers/src/` [docs/development.md:16]().
*   **File Extensions (ext)**: Register handlers for specific file types, enabling custom rendering and interaction via `packages/extScaffold`.

These plugins can be discovered and managed through the `pluginMarket` component [apps/web/src/components/settings/panels/pluginMarket/index.vue:2-8]().

Sources:
* [docs/development.md:7-17]()
* [apps/web/src/components/settings/panels/pluginMarket/index.vue:2-8]()

### Plugin Ecosystem Diagram

```mermaid
graph TD
    A["ToonflowApp"] --> B["PluginSystem"]

    subgraph "CodeEntitySpace"
        N["packages/nodeScaffold"]
        T["packages/toolScaffold"]
        S["packages/skills"]
        P["packages/providers"]
        E["packages/extScaffold"]
    end

    B --> N
    B --> T
    B --> S
    B --> P
    B --> E

    N --> C["InfiniteCanvas"]
    T --> AG["AgentRuntime"]
    S --> AG
    P --> MG["MediaGeneration"]
    P --> LM["LanguageModels"]
    E --> FS["FileServices"]
```
Sources:
* [docs/development.md:11-16]()

## Node Scaffold & Built-in Nodes

Nodes are fundamental components that extend the Toonflow canvas. They provide interactive elements with defined inputs, outputs, and operations. The `packages/nodeScaffold` package offers a runtime and utilities for developing custom nodes, including `useNode`, `runtime`, `nodeTools`, `promptInput`, `mediaHistory`, `nodeError`, and `nodeFfmpeg`. Toonflow includes a set of built-in nodes for various media types (image, video, audio, text), generation tasks, and 3D direction (`director3dNode`).

For a comprehensive guide on node development and a detailed look at the built-in nodes, refer to [Node Scaffold & Built-in Nodes](#7.1).

Sources:
* [docs/development.md:13]()

## Tool Scaffold & Built-in Tools

Tools empower the AI Agent by providing specific functionalities and interactions with the Toonflow environment. The `packages/toolScaffold` package provides the necessary runtime for tool development. Built-in tools cover a wide range of capabilities, such as `askUser`, `canvas`, `ffmpeg`, `mediaGeneration`, `skillOperator`, `webFetch`, `webSearch`, and `workspace`. These tools are built into `.tool.js` files and registered server-side.

For an in-depth explanation of tool development, the `toolScaffold` runtime, and built-in tools, see [Tool Scaffold & Built-in Tools](#7.2).

Sources:
* [docs/development.md:14]()

## File Extensions (ext)

File extensions, managed by `packages/extScaffold`, allow Toonflow to handle various file types beyond its core capabilities. These extensions define how specific file types are rendered, interacted with, and processed within the application. Examples include `canvasNode`, `image`, `md`, `media`, and `txt`. Extensions are packaged as `ext-*.umd.js` files, and their handlers are registered through dedicated `/api/ext` routes on the server.

To learn more about creating custom file extensions, their format, and how they integrate, visit [File Extensions (ext)](#7.3).

Sources:
* [docs/development.md:38-42]()

## Plugin Market & Installation

Toonflow provides the `pluginMarket` UI [apps/web/src/components/settings/panels/pluginMarket/index.vue:2-8]() for discovering, installing, and managing plugins via the remote catalog or local sources. Users can install plugins through:
*   **Deep links**: `toonflow://install` protocol [docs/development.md:27-33]().
*   **Local file drops**: Handled via file inputs [apps/web/src/components/settings/panels/pluginMarket/index.vue:18-20]().
*   **API endpoints**: Server-side routes handle installation, uninstallation, enabling/disabling, and exporting.

Upon installation, plugins are placed in specific data directories: `data/nodes/`, `data/tools/`, `data/skills/<name>/`, and `data/providers/` [docs/development.md:36-40](). First-run plugin initialization is handled via utilities such as `apps/server/src/utils/plugins/initialize.ts` and `apps/desktop/installer/initializeInstall.ts`.

### Plugin Installation & Routing Diagram

```mermaid
graph TD
    A["UserAction"] --> B["PluginMarketUI"]

    subgraph "CodeEntitySpace"
        B1["toonflow://install"]
        B2["pluginFileInput"]
        
        C["/api/plugins/install"]
        
        D1["data/nodes/"]
        D2["data/tools/"]
        D3["data/skills/"]
        D4["data/providers/"]
    end

    B --> B1
    B --> B2
    B1 --> C
    B2 --> C
    
    C --> D1
    C --> D2
    C --> D3
    C --> D4
```
Sources:
* [docs/development.md:27-42]()
* [apps/web/src/components/settings/panels/pluginMarket/index.vue:18-20]()
* [apps/server/src/utils/plugins/initialize.ts:4-10]()
* [apps/desktop/installer/initializeInstall.ts:32-34]()

For a detailed guide on using the plugin market and installation mechanisms, refer to [Plugin Market & Installation](#7.4).

Sources:
* [docs/development.md:9]()
* [apps/web/src/components/settings/panels/pluginMarket/index.vue:2-8]()
* [docs/development.md:27-42]()
* [apps/web/src/components/settings/panels/pluginMarket/index.vue:18-20]()
* [apps/server/src/utils/plugins/initialize.ts:4-10]()
* [apps/desktop/installer/initializeInstall.ts:32-34]()

---

