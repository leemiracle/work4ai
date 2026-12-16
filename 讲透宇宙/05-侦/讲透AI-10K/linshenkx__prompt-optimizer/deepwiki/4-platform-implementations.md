<!-- source: DeepWiki mcp.deepwiki.com · repo linshenkx/prompt-optimizer · page 4 Platform Implementations · fetched 2026-11-19 -->

# Platform Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [package.json](package.json)
- [packages/desktop/package.json](packages/desktop/package.json)
- [packages/extension/public/html-preview.html](packages/extension/public/html-preview.html)
- [packages/extension/public/manifest.json](packages/extension/public/manifest.json)
- [packages/extension/src/App.vue](packages/extension/src/App.vue)
- [packages/extension/src/main.ts](packages/extension/src/main.ts)
- [packages/ui/src/components/OptimizationModeSelector.vue](packages/ui/src/components/OptimizationModeSelector.vue)
- [packages/ui/src/components/PromptPanel.vue](packages/ui/src/components/PromptPanel.vue)
- [packages/ui/src/composables/mode/useProSubMode.ts](packages/ui/src/composables/mode/useProSubMode.ts)
- [packages/ui/src/index.ts](packages/ui/src/index.ts)
- [packages/ui/src/stores/session/sessionPersistence.ts](packages/ui/src/stores/session/sessionPersistence.ts)
- [packages/ui/tests/unit/components/HtmlPreview.spec.ts](packages/ui/tests/unit/components/HtmlPreview.spec.ts)
- [packages/web/src/App.vue](packages/web/src/App.vue)
- [playwright.extension.config.ts](playwright.extension.config.ts)
- [releases/v2.10.1.en.md](releases/v2.10.1.en.md)
- [releases/v2.10.1.zh-CN.md](releases/v2.10.1.zh-CN.md)
- [releases/v2.11.10.en.md](releases/v2.11.10.en.md)
- [releases/v2.11.10.zh-CN.md](releases/v2.11.10.zh-CN.md)
- [releases/v2.12.0.en.md](releases/v2.12.0.en.md)
- [releases/v2.12.0.zh-CN.md](releases/v2.12.0.zh-CN.md)
- [releases/v2.13.0.en.md](releases/v2.13.0.en.md)
- [releases/v2.13.0.zh-CN.md](releases/v2.13.0.zh-CN.md)
- [scripts/package-scripts.test.mjs](scripts/package-scripts.test.mjs)

</details>



This page introduces the four deployment targets supported by the Prompt Optimizer repository: the **Web Application**, **Browser Extension**, **Desktop Application (Electron)**, and **MCP Server Integration** [packages/web/src/App.vue:10-15](), [packages/extension/src/App.vue:10-14](), [packages/desktop/package.json:1-34](), [package.json:67-70](). Each platform leverages the shared `@prompt-optimizer/core` and `@prompt-optimizer/ui` packages while introducing platform-specific execution environments, storage mechanisms, and communication bridges [packages/core/package.json:1-48](), [packages/ui/package.json:1-81]().

As a parent page, this document provides a high-level architectural overview of each target. For deep technical specifications, configuration details, and implementation workflows, refer to the child pages linked throughout.

---

## 1. Multi-Platform Architecture Overview

The repository utilizes a pnpm monorepo structure where business logic and user interfaces are decoupled from platform shells [packages/core/package.json:1-48](), [packages/ui/package.json:1-81](). The web and extension targets act as thin UI wrappers around `PromptOptimizerApp`, whereas the desktop target employs an Electron main-renderer architecture with IPC bridges, and the MCP server runs as a headless backend process [packages/web/src/App.vue:13-24](), [packages/extension/src/App.vue:13-24]().

Title: "Multi-Platform Architecture Bridges"
```mermaid
graph TD
    subgraph "Natural Language Space and Deployment Targets"
        WebTarget["Web Deployment Target"]
        ExtTarget["Extension Deployment Target"]
        DesktopTarget["Desktop Deployment Target"]
        McpTarget["MCP Server Deployment Target"]
    end

    subgraph "Code Entity Space"
        WebEntry["packages/web/src/App.vue"]
        ExtEntry["packages/extension/src/App.vue"]
        DesktopMain["packages/desktop/main.js"]
        DesktopPreload["packages/desktop/preload.js"]
        AppComp["PromptOptimizerApp (@prompt-optimizer/ui)"]
        CorePkg["@prompt-optimizer/core"]
        UIPkg["@prompt-optimizer/ui"]
        McpServer["packages/mcp-server/src/index.ts"]
    end

    WebTarget --> WebEntry
    WebEntry -- "Renders" --> AppComp
    ExtTarget --> ExtEntry
    ExtEntry -- "Renders" --> AppComp
    DesktopTarget --> DesktopMain
    DesktopMain -- "Spawns Renderer" --> DesktopPreload
    DesktopPreload -- "IPC Bridge" --> AppComp
    AppComp -- "Uses Services" --> CorePkg
    McpTarget --> McpServer
    McpServer -- "Uses Services" --> CorePkg
    UIPkg -- "Provides Components" --> AppComp
```

Sources: [packages/web/src/App.vue:13-24](), [packages/extension/src/App.vue:13-24](), [packages/core/package.json:1-48](), [packages/ui/package.json:1-81]()

---

## 2. Web Application (`packages/web`)

The web application (`@prompt-optimizer/web`) serves as the primary browser-based deployment target [packages/web/package.json:1-28](). It uses a Vite-based configuration to mount a minimal application shell containing `PromptOptimizerApp` [packages/web/src/App.vue:13-17]().

- **Hosting & Static Delivery**: Designed for static hosting environments such as Vercel and Docker containers, relying entirely on client-side state and browser storage [Dockerfile:25-26]().
- **PWA Support**: Includes progressive web app controls and service worker updates via `PwaControls` [packages/web/src/App.vue:16]().

For details, see [Web Application](#4.1).

Sources: [packages/web/src/App.vue:1-36](), [packages/web/package.json:1-28](), [Dockerfile:25-26]()

---

## 3. Browser Extension (`packages/extension`)

The browser extension (`@prompt-optimizer/extension`) packages the core prompt optimization workflows into an extension popup suitable for Chrome and Edge [packages/extension/package.json:1-27](). The `App.vue` component acts as a lightweight wrapper rendering `PromptOptimizerApp` [packages/extension/src/App.vue:1-14]().

- **Manifest Configuration**: Implements Manifest Version 3 with dedicated background service workers and content security policies [packages/extension/public/manifest.json:1-40]().
- **UI Shell**: Reuses the exact same `PromptOptimizerApp` component entry point as the web application [packages/extension/src/App.vue:13-14](), ensuring complete feature parity inside browser popup windows.

For details, see [Browser Extension](#4.2).

Sources: [packages/extension/src/App.vue:1-14](), [packages/extension/package.json:1-27](), [packages/extension/public/manifest.json:1-40]()

---

## 4. Desktop Application (Electron) (`packages/desktop`)

The desktop application (`@prompt-optimizer/desktop`) provides a native desktop wrapper using Electron, enabling direct file system access, bypass of web CORS restrictions, and robust background operations [packages/desktop/package.json:1-34]().

- **Main Process Initialization**: Core services are initialized in the main process and exposed securely via preload bridges using `contextBridge` [packages/desktop/package.json:42-51]().
- **IPC Routing & Proxies**: Frontend components interact with backend services through IPC handlers and remote storage configurations [packages/desktop/package.json:46]().
- **Native Capabilities**: Includes automatic updates via `electron-updater`, remote backup IPC handlers, and file system storage via `FileStorageProvider` [packages/desktop/package.json:30-31]().

For details, see [Desktop Application (Electron)](#4.3).

Sources: [packages/desktop/package.json:1-106]()

---

## 5. MCP Server Integration (`packages/mcp-server`)

The Model Context Protocol (MCP) server (`@prompt-optimizer/mcp-server`) exposes prompt optimization tools programmatically to AI clients like Claude Desktop over HTTP/Express [package.json:67-70]().

- **Available Tools**: Exposes core workflows including `optimize-user-prompt`, `optimize-system-prompt`, and `iterate-prompt` [package.json:67-70]().
- **Infrastructure**: Features a dedicated `/healthz` endpoint for container orchestration probes and is optimized for deployment via Docker containers running `node` [CHANGELOG.md:46](), [package.json:67-70]().
- **Core Service Integration**: The server directly utilizes the `@prompt-optimizer/core` package to perform prompt optimization logic [packages/desktop/package.json:28]().

For details, see [MCP Server Integration](#4.4).

Sources: [package.json:67-70](), [CHANGELOG.md:46]()

---

## 6. Build and Packaging Pipeline

The monorepo enforces strict dependency compilation order across all platform targets. Core and UI packages must be built before platform-specific frontend bundles or Electron installers are generated [package.json:11-21](), [packages/core/package.json:1-48](), [packages/ui/package.json:1-81]().

Title: "Monorepo Build and Compilation Pipeline"
```mermaid
graph TD
    subgraph "Source Workspace Entities"
        CorePkg["@prompt-optimizer/core Source"]
        UIPkg["@prompt-optimizer/ui Source"]
        WebPkg["packages/web Source"]
        ExtPkg["packages/extension Source"]
        DesktopPkg["packages/desktop Source"]
        McpServerPkg["packages/mcp-server Source"]
    end

    subgraph "Build Pipeline Commands and Artifacts"
        CoreBuild["tsup build (@prompt-optimizer/core)"]
        UIBuild["vite build (@prompt-optimizer/ui)"]
        WebBuild["vite build (packages/web)"]
        ExtBuild["vite build (packages/extension)"]
        DesktopBuild["electron-builder (packages/desktop)"]
        McpServerBuild["tsup build (packages/mcp-server)"]
    end

    CorePkg --> CoreBuild
    UIPkg --> UIBuild
    WebPkg --> WebBuild
    ExtPkg --> ExtBuild
    DesktopPkg --> DesktopBuild
    McpServerPkg --> McpServerBuild

    CoreBuild --> UIBuild
    UIBuild --> WebBuild
    UIBuild --> ExtBuild
    UIBuild --> DesktopBuild
    CoreBuild --> McpServerBuild
```

Sources: [package.json:11-21](), [packages/core/package.json:1-48](), [packages/ui/package.json:1-81]()

---

