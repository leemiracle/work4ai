<!-- source: DeepWiki mcp.deepwiki.com · repo chatboxai/chatbox · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/FAQ-CN.md](doc/FAQ-CN.md)
- [doc/FAQ.md](doc/FAQ.md)
- [doc/README-CN.md](doc/README-CN.md)
- [doc/statics/android.png](doc/statics/android.png)
- [doc/statics/app_store.webp](doc/statics/app_store.webp)
- [doc/statics/demo.png](doc/statics/demo.png)
- [doc/statics/demo2.png](doc/statics/demo2.png)
- [doc/statics/demo3.gif](doc/statics/demo3.gif)
- [doc/statics/demo_desktop_1.jpg](doc/statics/demo_desktop_1.jpg)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [release/app/package.json](release/app/package.json)
- [src/renderer/i18n/changelogs/changelog_en.ts](src/renderer/i18n/changelogs/changelog_en.ts)
- [src/renderer/i18n/changelogs/changelog_zh_Hans.ts](src/renderer/i18n/changelogs/changelog_zh_Hans.ts)
- [src/renderer/i18n/changelogs/changelog_zh_Hant.ts](src/renderer/i18n/changelogs/changelog_zh_Hant.ts)
- [team-sharing/README-CN.md](team-sharing/README-CN.md)
- [team-sharing/README.md](team-sharing/README.md)

</details>



This document provides a high-level introduction to the Chatbox codebase, explaining its purpose as an open-source AI desktop client, its multi-platform architecture, and core technical components. For detailed information about specific features, see [Features and Capabilities](#1.1). For platform-specific implementation details, see [Supported Platforms](#1.3). For architectural deep-dives, see [Application Architecture](#3).

## What is Chatbox?

Chatbox is an open-source desktop client for multiple Large Language Model (LLM) providers, distributed under the GPLv3 license. It provides a unified interface for interacting with AI models from OpenAI, Anthropic Claude, Google Gemini, and other providers across Windows, macOS, Linux, iOS, Android, and web platforms.

The application is implemented as an Electron-based desktop app with additional builds for mobile (via Capacitor) and web browsers. The codebase is maintained at `https://github.com/chatboxai/chatbox` with the product identifier `xyz.chatboxapp.ce` (Community Edition).

**Key Characteristics:**
- **Privacy-First:** All conversation data stored locally using `libsql`/SQLite.
- **Multi-Provider:** Supports 10+ AI providers through a unified abstraction layer.
- **Cross-Platform:** Single codebase targets desktop (Windows, Mac, Linux), mobile (iOS, Android), and web.
- **Extensible:** Plugin architecture via Model Context Protocol (MCP) servers.
- **Open Source:** GPLv3 licensed with active community contributions.

Sources: [README.md:6-11](), [README.md:101-110](), [package.json:2-10](), [doc/README-CN.md:84-85]()

## Core Value Propositions

| Capability | Description | Implementation |
|------------|-------------|----------------|
| **Local Data Ownership** | User data remains on the device; ensures privacy and prevents data loss. | `libsql` storage via IPC in Electron main process. |
| **No-Deployment Installation** | Downloadable packages for all platforms. | `electron-builder` (desktop), Capacitor (mobile). |
| **Universal AI Access** | Single interface for multiple LLM providers. | `AbstractAISDKModel` provider abstraction layer. |
| **Advanced RAG System** | Document-based context augmentation (Knowledge Base). | Knowledge Base subsystem with embedding support. |
| **Tool Integration** | External service connections via MCP. | MCP SDK integration with builtin and custom servers. |
| **Team Collaboration** | Shared API key infrastructure. | Docker-based proxy server (`bensdocker/chatbox-team`). |

Sources: [README.md:150-186](), [team-sharing/README.md:22-41](), [src/renderer/i18n/changelogs/changelog_en.ts:185-186]()

## System Architecture at a Glance

### Multi-Platform Deployment Model

```mermaid
graph TB
    ["SourceRepo<br/>chatboxai/chatbox<br/>GPLv3 License"] --> ["ElectronBuild<br/>Node.js v20-v22<br/>pnpm package manager"]
    ["SourceRepo<br/>chatboxai/chatbox<br/>GPLv3 License"] --> ["WebBuild<br/>Static Site"]
    ["SourceRepo<br/>chatboxai/chatbox<br/>GPLv3 License"] --> ["CapacitorBuild<br/>Mobile Apps"]
    
    subgraph "Desktop Platforms"
        ["WinApp<br/>Setup.exe<br/>electron-builder"]
        ["MacApp<br/>.dmg / .zip<br/>electron-builder"]
        ["LinuxApp<br/>AppImage<br/>electron-builder"]
    end
    
    subgraph "Mobile Platforms"
        ["IOSApp<br/>App Store<br/>@capacitor/ios"]
        ["AndroidApp<br/>Google Play/APK<br/>@capacitor/android"]
    end
    
    subgraph "Web Platform"
        ["WebApp<br/>chatboxai.app<br/>Browser-based"]
    end
    
    ["ElectronBuild<br/>Node.js v20-v22<br/>pnpm package manager"] --> ["WinApp<br/>Setup.exe<br/>electron-builder"]
    ["ElectronBuild<br/>Node.js v20-v22<br/>pnpm package manager"] --> ["MacApp<br/>.dmg / .zip<br/>electron-builder"]
    ["ElectronBuild<br/>Node.js v20-v22<br/>pnpm package manager"] --> ["LinuxApp<br/>AppImage<br/>electron-builder"]
    
    ["WebBuild<br/>Static Site"] --> ["WebApp<br/>chatboxai.app<br/>Browser-based"]
    
    ["CapacitorBuild<br/>Mobile Apps"] --> ["IOSApp<br/>App Store<br/>@capacitor/ios"]
    ["CapacitorBuild<br/>Mobile Apps"] --> ["AndroidApp<br/>Google Play/APK<br/>@capacitor/android"]
```

**Deployment Architecture**

The codebase uses a single source tree to target multiple runtime environments. The build process is managed via `electron-vite` for desktop and web, while mobile platforms utilize Capacitor. Build scripts in ` package.json` define specific targets for `web`, `ios`, and `android`.

Sources: [package.json:12-61](), [README.md:12-71]()

### Core Technology Stack

```mermaid
graph TB
    subgraph "Frontend Framework"
        ["React_18.2<br/>UI Component Model"]
        ["TypeScript_5.x<br/>Type Safety"]
    end
    
    subgraph "State Management"
        ["Jotai<br/>Atomic State"]
    end
    
    subgraph "Routing"
        ["TanStackRouter<br/>@tanstack/react-router"]
    end
    
    subgraph "Desktop Runtime"
        ["Electron_Main<br/>src/main/main.js"]
        ["Electron_Preload<br/>src/main/preload.ts"]
        ["Electron_Renderer<br/>src/renderer/"]
    end
    
    subgraph "Storage Layer"
        ["LibSQL_Client<br/>@libsql/client"]
        ["Capacitor_SQLite<br/>@capacitor-community/sqlite"]
    end
    
    subgraph "AI Integration"
        ["AI_SDK_Core<br/>@ai-sdk/provider"]
        ["Provider_SDKs<br/>@ai-sdk/openai<br/>@ai-sdk/anthropic"]
    end
    
    ["React_18.2<br/>UI Component Model"] --> ["Jotai<br/>Atomic State"]
    ["React_18.2<br/>UI Component Model"] --> ["TanStackRouter<br/>@tanstack/react-router"]
    
    ["Electron_Main<br/>src/main/main.js"] --> ["Electron_Preload<br/>!preload bridge"]
    ["Electron_Preload<br/>!preload bridge"] --> ["Electron_Renderer<br/>src/renderer/"]
    ["Electron_Renderer<br/>src/renderer/"] --> ["React_18.2<br/>UI Component Model"]
    
    ["Electron_Main<br/>src/main/main.js"] --> ["LibSQL_Client<br/>@libsql/client"]
    
    ["Electron_Renderer<br/>src/renderer/"] --> ["AI_SDK_Core<br/>@ai-sdk/provider"]
    ["AI_SDK_Core<br/>@ai-sdk/provider"] --> ["Provider_SDKs<br/>@ai-sdk/openai<br/>@ai-sdk/anthropic"]
```

**Technology Stack Overview**

The application uses React with TypeScript for the frontend. State management is handled via Jotai atoms, providing fine-grained reactive updates. Routing uses TanStack Router. The desktop version runs on Electron, while mobile versions use Capacitor. Data persistence is primarily handled via `libsql` on desktop and SQLite on mobile.

Sources: [package.json:71-135](), [release/app/package.json:11-21](), [pnpm-lock.yaml:25-42]()

### Component Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        ["main.js<br/>Electron Main"]
        ["index.html<br/>React Entry"]
    end
    
    subgraph "IPC Layer"
        ["preload.js<br/>Context Bridge"]
    end
    
    subgraph "UI Layer"
        ["Mantine_Core<br/>@mantine/core"]
        ["MUI_Icons<br/>@mui/icons-material"]
        ["Shiki_Highlighter<br/>Syntax Highlighting"]
    end
    
    subgraph "Feature Modules"
        ["Knowledge_Base<br/>RAG System"]
        ["MCP_Integration<br/>@modelcontextprotocol/sdk"]
        ["Copilot_System<br/>AI Personas"]
    end
    
    subgraph "AI Core"
        ["Model_Providers<br/>OpenAI, Claude, etc."]
        ["Tool_Calling<br/>Function Execution"]
    end
    
    ["main.js<br/>Electron Main"] --> ["preload.js<br/>Context Bridge"]
    ["preload.js<br/>Context Bridge"] --> ["index.html<br/>React Entry"]
    ["index.html<br/>React Entry"] --> ["Mantine_Core<br/>@mantine/core"]
    ["index.html<br/>React Entry"] --> ["Feature_Modules"]
    ["Feature_Modules"] --> ["AI_Core"]
```

**Component Organization**

The application follows a layered architecture:
1. **Entry Layer**: Electron main process manages the window and system-level APIs.
2. **IPC Layer**: Bridges the main and renderer processes via `preload.js`.
3. **UI Layer**: Built using Mantine and Material UI components. Code highlighting is powered by Shiki as of v1.20.0.
4. **Feature Modules**: Includes specialized systems like the Knowledge Base (RAG), MCP integration, and the Copilot system.
5. **AI Core**: Manages the lifecycle of AI requests, tool calling, and provider-specific logic.

Sources: [package.json:115-121](), [src/renderer/i18n/changelogs/changelog_en.ts:2-24](), [package.json:11-17]()

## Key Subsystems

### AI Provider Integration

The application abstracts multiple AI providers through a unified interface, supporting:
- **OpenAI**: GPT-4o, o1, o3, and DALL-E-3.
- **Anthropic**: Claude 3.5 series.
- **Google**: Gemini 1.5/2.0 series (Flash and Pro).
- **Local Models**: Integration with Ollama, LM Studio, and local ChatGLM.
- **Others**: DeepSeek (including R R1), SiliconFlow, Mistral, Perplexity, xAI, and AWS Bedrock.

Sources: [README.md:153-164](), [src/renderer/i18n/changelogs/changelog_en.ts:2-5](), [src/renderer/i18n/changelogs/changelog_en.ts:231-241]()

### Feature Subsystems

The application includes several advanced feature modules:

**Knowledge Base System**
- Supports local file parsing for PDF, DOC, PPT, and XLSX.
- Integrates embedding-based retrieval to provide context to any model.

**MCP Server Integration**
- Supports the Model Context Protocol (MCP) to connect AI models with external tools and data sources.

**Web Browsing & Search**
- Built-in web search capability (supporting providers like BoCha, Querit.ai, and Tavily).
- Redesigned display for thinking processes and search results as of v1.20.0.

**Copilot System**
- Pre-configured AI assistants designed for common tasks, facilitating a faster start for users.

Sources: [src/renderer/i18n/changelogs/changelog_en.ts:2-6](), [src/renderer/i18n/changelogs/changelog_en.ts:223-224](), [src/renderer/i18n/changelogs/changelog_en.ts:213-216]()

## Team Sharing Infrastructure

Chatbox includes a Docker-based proxy server for team API key sharing, allowing organizations to share resources without exposing sensitive keys to individual members.

Sources: [team-sharing/README.md:1-7](), [team-sharing/README.md:22-32]()

## Build System Overview

The application uses `pnpm` for package management and `electron-vite` for building and development.

```bash
# Install dependencies
pnpm install

# Start development environment
pnpm run dev

# Build for desktop (current platform)
pnpm run build

# Package for desktop
pnpm run package
```

Sources: [package.json:5-17](), [package.json:35]()

## System Requirements

| Platform | Minimum Version | Architecture |
|----------|----------------|--------------|
| Windows | Windows 10 | x64 |
| macOS | macOS 11 (Big Sur) | Intel / Apple Silicon |
| Linux | Ubuntu 20.04+ | x64 |
| Node.js | v20.0.0 - v22.x | - |

Sources: [README.md:83-88](), [package.json:5-8]()

---

