<!-- source: DeepWiki mcp.deepwiki.com · repo musistudio/claude-code-router · page 13 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/build.mjs](build/build.mjs)
- [build/dev.mjs](build/dev.mjs)
- [build/esbuild.config.mjs](build/esbuild.config.mjs)
- [tsconfig.json](tsconfig.json)
- [tsconfig.node.json](tsconfig.node.json)

</details>



This page serves as a high-level contributor guide for the Claude Code Router (CCR) monorepo. It covers the Electron-based build system, testing infrastructure, TypeScript configuration, automated release pipeline, and the documentation site.

## Overview

CCR Desktop is a TypeScript project that leverages Electron to provide a local gateway and control plane for AI agents. The project uses `esbuild` for high-performance bundling of the main process, renderer (React), CLI, and specialized MCP (Model Context Protocol) services. Data persistence is handled via `better-sqlite3`.

**Key Development Commands:**
*   **Install dependencies**: `npm install` (requires Node 22+)
*   **Development Mode**: `npm run dev` (executes `build/dev.mjs` for watch mode and hot-restarting) [build/dev.mjs:70-81]()
*   **Production Build**: `npm run build` (executes `build/build.mjs` to generate the distribution directory) [build/build.mjs:1-24]()

**Sources:** [build/dev.mjs:70-81](), [build/build.mjs:1-24]()

## Code-to-System Mapping

These diagrams bridge the natural language concepts of the system to specific code entities within the repository.

```mermaid
---
title: "Process Architecture and Entry Points"
---
graph TB
    subgraph "Main Process [packages/electron/src/]"
        main["main.ts"]
        preload["preload.ts"]
    end
    
    subgraph "Renderer Process [packages/ui/src/]"
        home["pages/home/index.html"]
        tray["pages/tray/index.html"]
        browser["pages/browser/index.html"]
    end
    
    subgraph "Service Layer [packages/core/src/]"
        gateway["gateway/service.ts:GatewayService"]
        router["gateway/claude-code-router-plugin.ts:ClaudeCodeRouterPlugin"]
        mcp["mcp/fusion-vision-mcp.ts"]
    end
    
    main --> gateway
    gateway --> router
    main --> preload
    preload --> home
    gateway --> mcp
```

```mermaid
---
title: "Build System Orchestration"
---
graph LR
    subgraph "Build Scripts [build/]"
        esbuildConfig["esbuild.config.mjs"]
        devMjs["dev.mjs"]
        buildMjs["build.mjs"]
    end
    
    subgraph "Input Paths"
        srcMain["packages/electron/src/main.ts"]
        srcRenderer["packages/ui/src/pages/home/index.html"]
        srcStyles["packages/ui/src/styles/globals.css"]
    end
    
    subgraph "Output [dist/]"
        distMain["packages/electron/dist/main/main.js"]
        distRenderer["packages/ui/dist/renderer/pages/home/index.html"]
        distCss["packages/ui/dist/renderer/assets/main.css"]
    end
    
    esbuildConfig --> srcMain
    esbuildConfig --> srcRenderer
    esbuildConfig --> srcStyles
    srcMain --> distMain
    srcRenderer --> distRenderer
    srcStyles --> distCss
```

**Sources:** [build/esbuild.config.mjs:11-68](), [build/dev.mjs:7-34](), [packages/core/src/gateway/claude-code-router-plugin.ts:39-49]()

## Build System

The build pipeline is powered by `esbuild`, producing optimized bundles for different Electron execution contexts across the monorepo [build/esbuild.config.mjs:1-50](). TypeScript project references and path aliases are managed via root configuration files like `tsconfig.json` and `tsconfig.node.json` [tsconfig.json:1-33](), [tsconfig.node.json:1-15]().

For details on bundling rules, development watch mode (`build/dev.mjs`), Tailwind integration, and packaging via `electron-builder`, see [Build System](#13.1).

**Sources:** [build/esbuild.config.mjs:1-50](), [tsconfig.json:1-33](), [tsconfig.node.json:1-15](), [build/dev.mjs:1-81]()

## Testing

The project uses a custom test runner that executes test suites within an Electron or Node environment, validating core logic, MCP tool calls, CLI commands, and UI components.

For details on the test layout, runners, and end-to-end Playwright specs, see [Testing](#13.2).

**Sources:** [tsconfig.json:26-31]()

## Release Pipeline

The release workflow is automated via GitHub Actions and `electron-builder`, handling multi-arch packaging, native module rebuilding (`electron-rebuild` for `better-sqlite3`), macOS notarization, and update metadata verification.

For details, see [Release Pipeline](#13.3).

**Sources:** [build/esbuild.config.mjs:87-92]()

## Documentation Site, CDN and Blog

The documentation is built using Astro, providing English and Chinese content, configuration pages, a component library for provider import buttons, and a blog directory.

For details, see [Documentation Site, CDN and Blog](#13.4).

**Sources:** [build/esbuild.config.mjs:1-20]()

---

