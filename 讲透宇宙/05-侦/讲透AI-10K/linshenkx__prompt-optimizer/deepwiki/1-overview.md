<!-- source: DeepWiki mcp.deepwiki.com · repo linshenkx/prompt-optimizer · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/user/README.md](docs/user/README.md)
- [docs/user/context-mode.md](docs/user/context-mode.md)
- [docs/user/context-mode_en.md](docs/user/context-mode_en.md)
- [docs/user/deployment/cloudflare-pages.md](docs/user/deployment/cloudflare-pages.md)
- [docs/user/deployment/cloudflare-pages_en.md](docs/user/deployment/cloudflare-pages_en.md)
- [docs/user/deployment/vercel.md](docs/user/deployment/vercel.md)
- [docs/user/deployment/vercel_en.md](docs/user/deployment/vercel_en.md)
- [mkdocs/docs/en/deployment/web.md](mkdocs/docs/en/deployment/web.md)
- [mkdocs/docs/zh/deployment/web.md](mkdocs/docs/zh/deployment/web.md)
- [package.json](package.json)
- [packages/desktop/package.json](packages/desktop/package.json)
- [packages/extension/public/html-preview.html](packages/extension/public/html-preview.html)
- [packages/extension/public/manifest.json](packages/extension/public/manifest.json)
- [packages/extension/src/main.ts](packages/extension/src/main.ts)
- [packages/ui/src/stores/session/sessionPersistence.ts](packages/ui/src/stores/session/sessionPersistence.ts)
- [packages/ui/tests/unit/components/HtmlPreview.spec.ts](packages/ui/tests/unit/components/HtmlPreview.spec.ts)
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
- [vercel.json](vercel.json)
- [wrangler.jsonc](wrangler.jsonc)

</details>



This document introduces the Prompt Optimizer repository, explaining its purpose as an AI prompt optimization tool, its architecture philosophy centered on pure client-side processing, and its high-level system organization as a `pnpm` monorepo supporting multiple deployment platforms [README.md:23-56]().

For detailed information about specific subsystems, see:
- [Monorepo Structure and Packages](#1.1) — Document the `pnpm` monorepo organization, explain each package's role, and detail dependency relationships.
- [Multi-Platform Architecture](#1.2) — Explain how a single codebase supports web, desktop (Electron), Chrome extension, and MCP server deployments.
- [Application Modes and Workspaces](#1.3) — Introduce the three function modes (Basic, Pro/Context, Image) and their respective sub-modes.
- [Development Workflow and Build System](#1.4) — Cover development commands, build pipeline architecture, and documentation infrastructure.

## System Purpose and Capabilities

Prompt Optimizer is a powerful AI prompt optimization tool designed to help users write better AI prompts and improve the quality of AI outputs [README.md:23-25](). The system supports optimization of both system prompts (for defining AI behavior) and user prompts (for specific queries), with advanced features including multi-turn conversation testing, variable management, and image generation [README.md:45-58]().

The system operates on a **pure client-side architecture**: all data processing occurs in the user's browser or desktop application, with API requests sent directly to AI service providers (OpenAI, Gemini, DeepSeek, Grok, Zhipu AI, SiliconFlow, MiniMax, etc.) without intermediate servers [README.md:50-55](). User data is stored locally using IndexedDB (web/extension) or the file system (desktop), ensuring privacy and security.

Sources: [README.md:23-55]()

## Architecture Philosophy

### Pure Client-Side Processing

The core architectural principle is **no backend server for business logic**. The application executes entirely in the client environment, connecting natural language inputs directly to code-level orchestration services and external provider endpoints.

Title: Client Processing Architecture (`PromptOptimizerApp`, `PromptService`, `DexieStorageProvider`)
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserInput["UserInputPrompt"]
        AIResponse["OptimizedAIOutput"]
    end
    subgraph "CodeEntitySpace"
        App["PromptOptimizerApp"]
        Service["PromptService"]
        Storage["DexieStorageProvider"]
    end
    UserInput --> App
    App --> Service
    Service --> Storage
    Service -. "HTTPS" .-> AIResponse
```
Sources: [README.md:50-55]()

**Security and Performance Characteristics:**
- **No data transmission to intermediate servers**: User prompts and API keys never touch application infrastructure [README.md:55-55]().
- **Direct provider communication**: API requests flow directly from client to AI providers [README.md:55-55]().
- **Desktop advantage**: Electron applications bypass browser security restrictions (CORS) entirely, allowing direct connection to local or restricted APIs [README.zh-CN.md:128-130]().

Sources: [README.md:55-55](), [README.zh-CN.md:128-130]()

### Multi-Platform Architecture

A single codebase supports four distinct deployment targets through a shared-library strategy, bridging user-facing deployment surfaces to the underlying workspace packages and main execution entry points. For details, see [Multi-Platform Architecture](#1.2).

Title: Multi-Platform Deployment Targets (`main.js`, `manifest.json`, `index.ts`)
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        WebUser["WebUser"]
        ExtUser["ExtensionUser"]
        DesktopUser["DesktopUser"]
        McpUser["McpClient"]
    end
    subgraph "CodeEntitySpace"
        CoreLib["@prompt-optimizer/core"]
        UIComp["@prompt-optimizer/ui"]
        DesktopMain["packages/desktop/main.js"]
        ExtManifest["packages/extension/public/manifest.json"]
        McpServer["packages/mcp-server/src/index.ts"]
    end
    WebUser --> UIComp
    ExtUser --> ExtManifest
    DesktopUser --> DesktopMain
    McpUser --> McpServer
    DesktopMain --> CoreLib
    McpServer --> CoreLib
    UIComp --> CoreLib
```
Sources: [README.md:25-26](), [packages/extension/public/manifest.json:1-40]()

| Platform | Entry Point | Storage Backend | CORS Status | Auto-Update |
|----------|-------------|-----------------|-------------|-------------|
| Web | `packages/web` [package.json:16-16]() | `DexieStorageProvider` | Restricted | N/A |
| Extension | `packages/extension` [package.json:17-17]() | `DexieStorageProvider` | Partially bypassed | N/A |
| Desktop | `packages/desktop` [packages/desktop/package.json:5-5]() | `FileStorageProvider` | No restrictions | GitHub Releases |
| MCP Server | `packages/mcp-server` [package.json:67-70]() | `MemoryStorageProvider` | N/A (server-side) | N/A |

Sources: [package.json:16-70](), [packages/desktop/package.json:5-5]()

## Monorepo Structure and Packages

The repository uses `pnpm` workspaces to manage a monorepo structure where packages have clearly delineated responsibilities and strict build order hierarchies [package.json:11-24](). For details, see [Monorepo Structure and Packages](#1.1).

Title: Code Entity Dependency Map (`@prompt-optimizer/core`, `@prompt-optimizer/ui`, `@prompt-optimizer/web`)
```mermaid
graph TB
    subgraph "BaseLibraries"
        Core["@prompt-optimizer/core"]
        UI["@prompt-optimizer/ui"]
    end
    
    subgraph "PlatformImplementations"
        Web["@prompt-optimizer/web"]
        Extension["@prompt-optimizer/extension"]
        Desktop["@prompt-optimizer/desktop"]
        McpServer["@prompt-optimizer/mcp-server"]
    end
    
    UI --> Core
    Web --> UI
    Extension --> UI
    Desktop --> Core
    McpServer --> Core
```
Sources: [package.json:11-24](), [packages/desktop/package.json:28-28]()

- **`@prompt-optimizer/core`**: Implements domain services, prompt optimization algorithms, model managers, adapters, and persistence engines [package.json:13-13]().
- **`@prompt-optimizer/ui`**: Provides Vue 3 components, composables, workspaces, and application shell logic [package.json:14-14]().
- **`@prompt-optimizer/web` & `@prompt-optimizer/extension`**: Render the web application and browser extension shells [package.json:16-17]().
- **`@prompt-optimizer/desktop`**: Bundles the Electron desktop application with native storage adapters and update mechanisms [packages/desktop/package.json:1-34]().
- **`@prompt-optimizer/mcp-server`**: Implements the Model Context Protocol server exposing optimization tools over HTTP/Express [package.json:67-70]().

Sources: [package.json:11-70](), [packages/desktop/package.json:1-34]()

## Application Modes and Workspaces

The system organizes prompt engineering tasks into three major function modes, each containing specialized workspaces [README.md:45-58](). For details, see [Application Modes and Workspaces](#1.3).

1. **Basic Mode**: Simple prompt refinement [README.md:48-48]()
   - `BasicSystemWorkspace`: Optimizes system-level prompts.
   - `BasicUserWorkspace`: Optimizes user-level queries.
2. **Pro/Context Mode**: Advanced multi-variable and multi-turn testing [README.md:54-54]()
   - `ContextSystemWorkspace`: Manages conversation chains and multi-turn evaluation.
   - `ContextUserWorkspace`: Handles matrix-based variable testing and replacements.
3. **Image Mode**: Visual prompt engineering [README.md:51-51]()
   - `Text-to-Image (T2I)`: Generates and optimizes image prompts.
   - `Image-to-Image (I2I)`: Modifies and transforms reference images.
   - `Multi-Image`: Combines multiple inputs to constrain generation.

Sources: [README.md:45-65]()

## Development Workflow and Build System

Development and compilation are managed through root `pnpm` scripts [package.json:11-82](). The build pipeline relies on `tsup` for core libraries and `vite` for front-end packages, ensuring correct build sequencing [package.json:12-24](). For details, see [Development Workflow and Build System](#1.4).

Sources: [package.json:11-82]()

---

