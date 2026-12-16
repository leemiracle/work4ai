<!-- source: DeepWiki mcp.deepwiki.com · repo WhiteTowerAI/ohmygame · page 8 Plugin Platform · fetched 2026-11-12 -->

# Plugin Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/plugins.md
- src/daemon/plugin-services.ts
- src/renderer/locales/en.ts
- src/renderer/locales/zh-CN.ts
- src/renderer/plugin-store.tsx
- src/renderer/plugins.tsx
- src/shared/plugins.ts
- test/plugin-catalog-api.test.ts
- test/plugin-catalog-view.test.tsx
- test/plugin-library-ui.test.tsx

</details>



The OhMyGame plugin platform provides an extensible architecture that allows developers and AI agents to expand the capabilities of the desktop application. Plugins can introduce new project types, agent skills, model providers, MCP servers, custom UI panels, and tools [docs/plugins.md:3-4](). Every plugin operates under a explicit permission model (grants) and can be enabled globally across matching projects or overridden per project [docs/plugins.md:5-9](). 

The architecture coordinates package resolution, isolation via node child processes, marketplace synchronization, and bundled engine integrations.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Plugin Store UI"] --> B["Browse & Install Plugins"]
        C["Plugin Builder AI"] --> D["Create & Package Plugins"]
    end

    subgraph "Code Entity Space"
        E["PluginServices" / "src/daemon/plugin-services.ts"] --> F["ExtensionHosts" / "src/daemon/extension-hosts.ts"]
        E --> G["PluginIndex" / "src/daemon/plugin-index.ts"]
        E --> H["NativePlugins" / "src/daemon/native-plugins.ts"]
    end

    A --> E
    D --> E

    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
```
Sources: [docs/plugins.md:3-12](), [src/daemon/plugin-services.ts:48-56]()

---

## 8.1. PluginServices & Manifests

The core plugin lifecycle and metadata indexing are managed within the daemon process [docs/plugins.md:53-56](). Each plugin package defines its structure, permissions, and contributions via a manifest located at `.ohmygame-plugin/plugin.json` [docs/plugins.md:3-4](). `PluginServices` and associated modules handle manifest validation, dependency resolution, capability grants, and project configuration bindings [src/daemon/plugin-services.ts:48-55]().

For details, view [PluginServices & Manifests](#8.1).

Sources: [docs/plugins.md:53-70](), [src/daemon/plugin-services.ts:48-56]()

---

## 8.2. Extension Hosts & Native Plugins

To ensure application stability and security, native plugin code and extension execution are isolated from the main daemon process [docs/plugins.md:94-96](). Each project spawns dedicated child process extension hosts that manage native activation contexts, project-specific write locks, file system hooks, and Model Context Protocol (MCP) server integration [docs/plugins.md:96-107]().

For details, view [Extension Hosts & Native Plugins](#8.2).

Sources: [docs/plugins.md:91-105]()

---

## 8.3. Plugin Store, Sources & Market

The platform provides a decentralized distribution model through local directories, GitHub repositories, npm registries, and a signed central plugin marketplace index [docs/plugins.md:10-12](). The renderer workspace offers tabs for installed plugins, discovery feeds, and personal authoring collections, backed by daemon inspection and installation endpoints [docs/plugins.md:16-36]().

For details, view [Plugin Store, Sources & Market](#8.3).

Sources: [docs/plugins.md:14-37](), [test/plugin-catalog-api.test.ts:16-24]()

---

## 8.4. Plugin Authoring: Builder, CLI & UI Kit

Plugin authors can bootstrap and package new extensions using the interactive AI Plugin Builder UI, command-line interface packages (`@ohmygame/plugin-cli`), and web component UI kits (`@ohmygame/plugin-ui`) [docs/plugins.md:10-11](). These authoring utilities streamline schema creation, asset packing, icon generation, and frame protocol communication.

For details, view [Plugin Authoring: Builder, CLI & UI Kit](#8.4).

Sources: [docs/plugins.md:10-11](), [src/renderer/plugins.tsx:2-7]()

---

## 8.5. Bundled Engine Plugins & Skills

The codebase ships with a robust collection of built-in engine integrations, templates, and domain-specific skills housed in the `plugins/` directory [docs/plugins.md:85-89](). These cover major game engines and creative suites (such as Godot, Unity, Unreal, Cocos, Blender, Aseprite, Tiled, and Three.js) along with localized skill markdown conventions [docs/plugins.md:85-89]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        I["Game Engine Integration"] --> J["Web Game Studio"]
        I --> K["External Engines (Unity, Unreal, Godot)"]
    end

    subgraph "Code Entity Space"
        L["bundledOff / BUNDLED_PLUGINS_OFF" / "src/daemon/plugin-services.ts"] --> M["PluginServices.ready()" / "src/daemon/plugin-services.ts"]
        M --> N["PluginIndex" / "src/daemon/plugin-index.ts"]
    end

    J --> L
    K --> L

    style L fill:none,stroke:#000,stroke-width:2px
    style M fill:none,stroke:#000,stroke-width:2px
    style N fill:none,stroke:#000,stroke-width:2px
```
Sources: [docs/plugins.md:85-90](), [src/daemon/plugin-services.ts:119-144]()

For details, view [Bundled Engine Plugins & Skills](#8.5).

Sources: [docs/plugins.md:85-90](), [src/daemon/plugin-services.ts:119-144]()

---

