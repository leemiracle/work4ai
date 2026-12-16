# Page: Overview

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

# Page: Features and Capabilities

# Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [release/app/package.json](release/app/package.json)
- [src/renderer/i18n/changelogs/changelog_en.ts](src/renderer/i18n/changelogs/changelog_en.ts)
- [src/renderer/i18n/changelogs/changelog_zh_Hans.ts](src/renderer/i18n/changelogs/changelog_zh_Hans.ts)
- [src/renderer/i18n/changelogs/changelog_zh_Hant.ts](src/renderer/i18n/changelogs/changelog_zh_Hant.ts)
- [src/renderer/i18n/locales/ar/translation.json](src/renderer/i18n/locales/ar/translation.json)
- [src/renderer/i18n/locales/de/translation.json](src/renderer/i18n/locales/de/translation.json)
- [src/renderer/i18n/locales/en/translation.json](src/renderer/i18n/locales/en/translation.json)
- [src/renderer/i18n/locales/es/translation.json](src/renderer/i18n/locales/es/translation.json)
- [src/renderer/i18n/locales/fr/translation.json](src/renderer/i18n/locales/fr/translation.json)
- [src/renderer/i18n/locales/it-IT/translation.json](src/renderer/i18n/locales/it-IT/translation.json)
- [src/renderer/i18n/locales/ja/translation.json](src/renderer/i18n/locales/ja/translation.json)
- [src/renderer/i18n/locales/ko/translation.json](src/renderer/i18n/locales/ko/translation.json)
- [src/renderer/i18n/locales/nb-NO/translation.json](src/renderer/i18n/locales/nb-NO/translation.json)
- [src/renderer/i18n/locales/pt-PT/translation.json](src/renderer/i18n/locales/pt-PT/translation.json)
- [src/renderer/i18n/locales/ru/translation.json](src/renderer/i18n/locales/ru/translation.json)
- [src/renderer/i18n/locales/sv/translation.json](src/renderer/i18n/locales/sv/translation.json)
- [src/renderer/i18n/locales/zh-Hans/translation.json](src/renderer/i18n/locales/zh-Hans/translation.json)
- [src/renderer/i18n/locales/zh-Hant/translation.json](src/renderer/i18n/locales/zh-Hant/translation.json)

</details>



This document provides a comprehensive overview of Chatbox's features and capabilities as a unified AI chat client. It covers the core functionality, supported AI providers, platform availability, and advanced features that distinguish Chatbox from other AI chat applications.

For architectural details about how these features are implemented, see [Architecture Overview](#1.2). For platform-specific installation and requirements, see [Supported Platforms](#1.3).

## Core Functionality

Chatbox serves as a unified desktop and mobile client for multiple AI language models and services. The application provides a consistent interface across different AI providers while maintaining local data storage and privacy.

### Multi-Provider AI Integration

Chatbox integrates with numerous AI service providers through a unified abstraction layer. Version 1.20.0 introduced a unified model list that automatically fetches the latest model information from all providers [src/renderer/i18n/changelogs/changelog_en.ts:21-21]().

#### Feature Integration Architecture

```mermaid
graph TB
    subgraph "Renderer UI Space"
        SL["SessionList Component"]
        SI["SessionItem Component"] 
        ML["MessageList Component"]
        IB["InputBox Component"]
    end
    
    subgraph "AI Provider Space (SDK)"
        OAPI["OpenAI Provider"]
        CAPI["Claude Provider"] 
        GAPI["Gemini Provider"]
        OLLA["Ollama Provider"]
        CBAI["ChatboxAI Service"]
        AZURE["Azure OpenAI Provider"]
        BEDROCK["AWS Bedrock Provider"]
    end
    
    subgraph "Capability Space"
        VISION["Vision (Multimodal)"]
        FILES["File Parsing"] 
        WEB["Web Search (Tool)"]
        GEN["Image Generation"]
        MCP["MCP Integration"]
    end
    
    SL --> SI
    SI --> ML
    ML --> IB
    
    IB --> OAPI 
    IB --> CAPI
    IB --> GAPI
    IB --> OLLA
    IB --> CBAI
    IB --> AZURE
    IB --> BEDROCK
    
    OAPI --> VISION
    CAPI --> FILES
    GAPI --> WEB
    CBAI --> GEN
    OLLA --> MCP
```
**Sources:** [src/renderer/i18n/changelogs/changelog_en.ts:4-6](), [src/renderer/i18n/changelogs/changelog_en.ts:21-23](), [src/renderer/i18n/changelogs/changelog_en.ts:214-214]()

#### Supported AI Providers
The system supports 30+ mainstream models [src/renderer/i18n/locales/en/translation.json:12-12]().

| Provider | Key Capabilities | Notable Models/Features |
|----------|----------|---------|
| **OpenAI** | Chat, Vision, Image Gen | GPT-4o, o1, o3-mini, Responses API [src/renderer/i18n/changelogs/changelog_en.ts:77-77](), [src/renderer/i18n/changelogs/changelog_en.ts:146-146]() |
| **Anthropic** | Chat, Vision, OAuth | Claude 3.5 Sonnet, OAuth login support [src/renderer/i18n/changelogs/changelog_en.ts:26-26]() |
| **Google Gemini** | Multimodal, Thinking | Gemini 2.0 Flash, Thinking mode config [src/renderer/i18n/changelogs/changelog_en.ts:13-13](), [src/renderer/i18n/changelogs/changelog_en.ts:296-296]() |
| **DeepSeek** | Reasoning, Tools | DeepSeek-V3, deepseek-reasoner tool calling [src/renderer/i18n/changelogs/changelog_en.ts:65-65]() |
| **Local (Ollama)** | Privacy, Offline | Llama 3, Vision support for Ollama [src/renderer/i18n/changelogs/changelog_en.ts:301-301]() |
| **AWS Bedrock** | Enterprise AI | Added in v1.20.1 [src/renderer/i18n/changelogs/changelog_en.ts:4-4]() |
| **ChatboxAI** | Built-in Tools | Optimized search & Nano Banana 2 image gen [src/renderer/i18n/changelogs/changelog_en.ts:35-35](), [src/renderer/i18n/changelogs/changelog_en.ts:52-52]() |

**Sources:** [src/renderer/i18n/changelogs/changelog_en.ts:2-26](), [src/renderer/i18n/locales/en/translation.json:12-16]()

### Session and Message Management

The application organizes conversations through a hierarchical session system. Recent updates introduced "Chat Bubble Mode" for a more natural conversation experience [src/renderer/i18n/changelogs/changelog_en.ts:20-20]().

#### Data Entity Mapping

```mermaid
graph LR
    subgraph "Jotai State Space"
        S_ATOM["atoms.sortedSessionsListAtom"]
        M_ATOM["atoms.messagesAtom"]
    end
    
    subgraph "Logic & Actions"
        SA["sessionActions"] 
        MA["messageActions"]
    end
    
    subgraph "Storage Space (libsql)"
        DB_S["Table: sessions"]
        DB_M["Table: messages"]
    end
    
    S_ATOM --> SA
    M_ATOM --> MA
    SA --> DB_S
    MA --> DB_M
```
**Sources:** [src/renderer/i18n/changelogs/changelog_en.ts:97-97](), [release/app/package.json:19-19]()

## Multi-Platform Architecture

Chatbox provides a consistent experience across desktop, mobile, and web environments [src/renderer/i18n/locales/en/translation.json:12-12]().

| Platform | Technology | Features |
|----------|------------|--------------|
| **Windows** | Electron | Desktop integration, MCP support [src/renderer/i18n/changelogs/changelog_en.ts:214-214]() |
| **macOS** | Electron | Command key shortcuts, native title bar handling [src/renderer/i18n/changelogs/changelog_en.ts:14-14](), [src/renderer/i18n/changelogs/changelog_en.ts:251-251]() |
| **Linux** | Electron | AppImage/Debian support |
| **Android** | Capacitor | Large file export, stable image gen [src/renderer/i18n/changelogs/changelog_en.ts:15-15](), [src/renderer/i18n/changelogs/changelog_en.ts:31-31]() |
| **iOS** | Capacitor | Sidebar gesture support [src/renderer/i18n/changelogs/changelog_en.ts:149-149]() |

**Sources:** [src/renderer/i18n/changelogs/changelog_en.ts:14-15](), [src/renderer/i18n/changelogs/changelog_en.ts:214-214]()

## Advanced Chat Features

### Context and Token Management
Chatbox includes sophisticated logic to handle large conversations:
- **Automatic Context Compression**: Compresses context via summarization to reduce token usage [src/renderer/i18n/changelogs/changelog_en.ts:124-124]().
- **Token Estimation**: Displays estimated input tokens in the input box [src/renderer/i18n/changelogs/changelog_en.ts:123-123]().
- **Unlimited Context**: Supports "unlimited" max context messages by default [src/renderer/i18n/changelogs/changelog_en.ts:40-40]().

### Content Rendering and Processing
- **Code Highlighting**: Powered by **Shiki**, supporting extensive themes and languages [src/renderer/i18n/changelogs/changelog_en.ts:24-24]().
- **Mermaid Diagrams**: Supports rendering of complex charts, including Venn diagrams [src/renderer/i18n/changelogs/changelog_en.ts:8-8]().
- **Artifacts**: Preview generated web content (HTML/JS) in full-screen sandboxes [src/renderer/i18n/changelogs/changelog_en.ts:109-109](), [src/renderer/i18n/changelogs/changelog_en.ts:147-147]().
- **File Parsing**: Local parsing of documents with backend fallback support [src/renderer/i18n/changelogs/changelog_en.ts:53-53]().

**Sources:** [src/renderer/i18n/changelogs/changelog_en.ts:7-40](), [src/renderer/i18n/changelogs/changelog_en.ts:123-124]()

## Tool Use and Extensibility

### Web Search and Browsing
Models can access real-time information via web search.
- **Providers**: Supports Tavily (with `parse_link` for full body content), BoCha, and Querit.ai [src/renderer/i18n/changelogs/changelog_en.ts:5-6]().
- **Visualization**: Redesigned reasoning and search display for clearer visualization of AI intent [src/renderer/i18n/changelogs/changelog_en.ts:22-22]().

### MCP (Model Context Protocol)
Chatbox acts as an MCP client, enabling:
- **Custom Servers**: Integration of external toolsets and data sources [src/renderer/i18n/changelogs/changelog_en.ts:214-214]().
- **Deep Link Import**: One-click configuration of MCP servers via deep links [src/renderer/i18n/changelogs/changelog_en.ts:179-179]().

### AI Copilots System
A library of pre-configured AI assistants for common tasks, reducing the need for manual prompt engineering [src/renderer/i18n/changelogs/changelog_en.ts:23-23]().

**Sources:** [src/renderer/i18n/changelogs/changelog_en.ts:5-23](), [src/renderer/i18n/changelogs/changelog_en.ts:179-179]()

## Performance and Privacy

### Local-First Data
All chat history, configurations, and knowledge base embeddings are stored locally using `libsql` (SQLite), ensuring user privacy [src/renderer/i18n/locales/en/translation.json:12-12](), [release/app/package.json:19-19]().

### Real-time Interaction
- **Streaming**: Supports real-time streaming of responses [src/renderer/i18n/changelogs/changelog_en.ts:153-153]().
- **Thinking Visualization**: Reasoning models display internal "thinking" steps with timers [src/renderer/i18n/changelogs/changelog_en.ts:162-162](), [src/renderer/i18n/changelogs/changelog_en.ts:306-306]().

**Sources:** [src/renderer/i18n/changelogs/changelog_en.ts:153-162](), [release/app/package.json:19-19]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.erb/scripts/patch-libsql.cjs](.erb/scripts/patch-libsql.cjs)
- [README.md](README.md)
- [assets/installer.nsh](assets/installer.nsh)
- [electron-builder.yml](electron-builder.yml)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src/main/knowledge-base/index.ts](src/main/knowledge-base/index.ts)
- [src/main/main.ts](src/main/main.ts)
- [src/renderer/hooks/useShortcut.tsx](src/renderer/hooks/useShortcut.tsx)
- [src/renderer/platform/desktop_platform.ts](src/renderer/platform/desktop_platform.ts)
- [src/renderer/platform/interfaces.ts](src/renderer/platform/interfaces.ts)
- [src/renderer/platform/storages.ts](src/renderer/platform/storages.ts)
- [src/renderer/platform/web_platform.ts](src/renderer/platform/web_platform.ts)
- [src/shared/electron-types.ts](src/shared/electron-types.ts)
- [src/shared/utils/index.ts](src/shared/utils/index.ts)
- [team-sharing/README-CN.md](team-sharing/README-CN.md)
- [team-sharing/README.md](team-sharing/README.md)

</details>



Chatbox is an open-source multi-platform AI chat client built on Electron with React. The application deploys to desktop (Windows, macOS, Linux), web browsers, and mobile devices (iOS/Android via Capacitor) from a single TypeScript/React codebase.

The architecture implements three core patterns:

1.  **Two-Process Model**: Electron's main process ([src/main/main.ts:1-12]()) handles system integration and IPC, while the renderer process ([src/renderer/]()) runs the React application.
2.  **Platform Abstraction**: Adapter interfaces enable platform-agnostic business logic with platform-specific implementations for storage, networking, and system APIs ([src/renderer/platform/desktop_platform.ts:21-32]()).
3.  **Modular Subsystems**: Independent feature modules (AI integration, MCP servers, Knowledge Base, Web Browsing) integrate through well-defined interfaces.

**Sources**: [README.md:6-10](), [package.json:1-11](), [src/main/main.ts:1-12]()

## Multi-Platform Deployment Strategy

Chatbox targets five major platforms from a unified codebase using Electron (desktop), Capacitor (mobile), and static web builds.

### Deployment Architecture

```mermaid
graph TB
    subgraph "Source"
        Repo["GitHub Repository<br/>chatboxai/chatbox"]
    end
    
    subgraph "Build System"
        BuildCore["Electron Build<br/>electron-vite build"]
        BuildWeb["Web Build<br/>CHATBOX_BUILD_PLATFORM=web"]
        BuildMobile["Mobile Build<br/>Capacitor sync"]
    end
    
    subgraph "Desktop Targets"
        Windows["Windows<br/>Setup.exe"]
        macOS["macOS<br/>.dmg (Intel/Apple Silicon)"]
        Linux["Linux<br/>AppImage / .deb"]
    end
    
    subgraph "Mobile Targets"
        iOS["iOS<br/>App Store"]
        Android["Android<br/>Google Play / .APK"]
    end
    
    subgraph "Web Target"
        WebApp["Web Application<br/>chatboxai.app"]
    end
    
    Repo --> BuildCore
    Repo --> BuildWeb
    Repo --> BuildMobile
    
    BuildCore --> Windows
    BuildCore --> macOS
    BuildCore --> Linux
    
    BuildWeb --> WebApp
    
    BuildMobile --> iOS
    BuildMobile --> Android
```

### Build Scripts and Platform Targeting

| Target | Build Command | Output | Environment Variables |
| :--- | :--- | :--- | :--- |
| Desktop Development | `npm run dev` | Electron app | `NODE_ENV=development` |
| Desktop Production | `npm run package` | `.exe`, `.dmg`, `.AppImage` | `NODE_ENV=production` |
| Web Production | `npm run build:web` | Static files | `CHATBOX_BUILD_PLATFORM=web` |
| iOS | `npm run mobile:sync:ios` | iOS project | `CHATBOX_BUILD_PLATFORM=ios` |
| Android | `npm run mobile:sync:android` | Android project | `CHATBOX_BUILD_PLATFORM=android` |

**Sources**: [package.json:14-58](), [README.md:12-70](), [electron-builder.yml:20-71]()

## Core Electron Application Architecture

The desktop application follows Electron's two-process model. The **Main Process** manages the application lifecycle, system menus, and native integrations, while the **Renderer Process** hosts the UI.

### Process Architecture

```mermaid
graph TB
    subgraph "Main Process (Node.js)"
        mainTs["main.ts<br/>App Lifecycle"]
        ipcHandlers["ipcMain Handlers<br/>store-node.ts"]
        kbInit["knowledge-base/index.ts<br/>initializeDatabase()"]
        mcpIpc["mcp/ipc-stdio-transport<br/>MCP Bridge"]
    end
    
    subgraph "Preload Bridge"
        preload["preload.ts<br/>contextBridge"]
        electronAPI["window.electronAPI<br/>invoke()"]
    end
    
    subgraph "Renderer Process (Chromium)"
        reactApp["React Application<br/>DesktopPlatform class"]
        jotai["Jotai State<br/>atoms.ts"]
        useShortcut["useShortcut.tsx<br/>keyboardShortcut()"]
    end
    
    subgraph "Storage Layer"
        electronStore["electron-store<br/>JSON Config"]
        libsql["libsql/SQLite<br/>Messages & KB"]
        indexedDB["IndexedDB<br/>Image/Blob Cache"]
    end
    
    mainTs --> ipcHandlers
    mainTs --> kbInit
    ipcHandlers --> electronStore
    kbInit --> libsql
    
    ipcHandlers --> preload
    preload --> electronAPI
    electronAPI --> reactApp
    
    reactApp --> useShortcut
    reactApp --> indexedDB
```

### Main Process Responsibilities

*   **Application Lifecycle**: Managed in `main.ts`, including window creation ([src/main/main.ts:242-250]()) and protocol registration for `chatbox://` ([src/main/main.ts:61-71]()).
*   **System Integration**: Handles the system tray ([src/main/main.ts:157-186]()) and global shortcuts via `globalShortcut` ([src/main/main.ts:134-149]()).
*   **Storage Access**: Exposes native storage via IPC handlers in `store-node.ts`, allowing the renderer to persist configuration to the file system ([src/main/main.ts:29-37]()).
*   **Knowledge Base**: Initializes the background worker loop and SQLite/vector database during bootstrap ([src/main/main.ts:40-45](), [src/main/knowledge-base/index.ts:11-45]()).

### Platform Abstraction (DesktopPlatform vs WebPlatform)

The renderer interacts with system features through classes implementing the `Platform` interface ([src/renderer/platform/interfaces.ts:18-103]()).

*   **DesktopPlatform**: Wraps Electron IPC calls into async methods. It routes specific keys like `configs` and `settings` to the Main process for file persistence ([src/renderer/platform/desktop_platform.ts:112-117]()).
*   **WebPlatform**: Implements the same interface using web-native APIs like `window.matchMedia` for themes ([src/renderer/platform/web_platform.ts:36-44]()) and `localforage` for storage ([src/renderer/platform/web_platform.ts:95-106]()).
*   **Shortcut Handling**: Desktop-specific shortcuts (like `quickToggle`) are registered in the Main process ([src/main/main.ts:142-145]()), while application-level shortcuts (like `Cmd+N` for new threads) are handled in the renderer via `useShortcut` ([src/renderer/hooks/useShortcut.tsx:36-105]()).

**Sources**: [src/main/main.ts:1-300](), [src/renderer/platform/desktop_platform.ts:21-131](), [src/renderer/platform/web_platform.ts:15-212](), [src/renderer/hooks/useShortcut.tsx:13-107]()

## Key Subsystems

### AI Provider & Message Processing
The core chat functionality relies on provider abstractions. The application supports a wide range of providers including OpenAI, Claude, Gemini, and local models via Ollama ([README.md:153-161]()).

### Knowledge Base (RAG)
The Knowledge Base system is initialized in the main process. It includes:
*   **Database**: SQLite-based storage via `libsql` initialized by `initializeDatabase()` ([src/main/knowledge-base/index.ts:21]()).
*   **Worker Loop**: A background process started via `startWorkerLoop()` for chunking and embedding documents ([src/main/knowledge-base/index.ts:25]()).
*   **IPC Handlers**: Communication bridge registered via `registerKnowledgeBaseHandlers()` for the renderer to search and manage documents ([src/main/knowledge-base/index.ts:17]()).

### Storage & Cleanup
Chatbox maintains a "Local First" approach. 
*   **Persistence**: Uses `electron-store` for desktop settings ([src/renderer/platform/desktop_platform.ts:113]()) and `IndexedDB` for larger blobs via `localforage` ([src/renderer/platform/desktop_platform.ts:115]()).
*   **Blob Storage**: Binary data like images and attachments are stored as blobs, managed via `getStoreBlob` and `setStoreBlob` ([src/renderer/platform/interfaces.ts:49-52]()).

**Sources**: [src/main/knowledge-base/index.ts:1-64](), [src/renderer/platform/desktop_platform.ts:112-131](), [src/renderer/platform/interfaces.ts:8-103]()

## Team Sharing Architecture

Chatbox supports a team sharing proxy (Docker-based) that allows multiple clients to share a single API key without exposing it to end-users.

| Component | Role |
| :--- | :--- |
| **Docker Image** | `bensdocker/chatbox-team` contains the proxy logic ([team-sharing/README.md:31]()). |
| **Caddy** | Acts as the reverse proxy for HTTP/HTTPS termination ([team-sharing/README.md:29]()). |
| **Environment** | `KEY` variable holds the OpenAI/Provider API key ([team-sharing/README.md:30]()). |
| **Client Config** | Users set the `API Host` to the proxy URL and leave `API Key` blank ([team-sharing/README.md:75]()). |

**Sources**: [team-sharing/README.md:1-80](), [team-sharing/README-CN.md:1-82]()

---

# Page: Supported Platforms

# Supported Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.erb/configs/webpack.config.renderer.dev.dll.ts](.erb/configs/webpack.config.renderer.dev.dll.ts)
- [README.md](README.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src/main/adapters/index.ts](src/main/adapters/index.ts)
- [src/renderer/adapters/index.ts](src/renderer/adapters/index.ts)
- [src/renderer/hooks/useShortcut.tsx](src/renderer/hooks/useShortcut.tsx)
- [src/renderer/native/stream-http.ts](src/renderer/native/stream-http.ts)
- [src/renderer/platform/desktop_platform.ts](src/renderer/platform/desktop_platform.ts)
- [src/renderer/platform/interfaces.ts](src/renderer/platform/interfaces.ts)
- [src/renderer/platform/storages.ts](src/renderer/platform/storages.ts)
- [src/renderer/platform/web_platform.ts](src/renderer/platform/web_platform.ts)
- [src/renderer/utils/mobile-request.ts](src/renderer/utils/mobile-request.ts)
- [src/renderer/utils/request.ts](src/renderer/utils/request.ts)
- [src/shared/electron-types.ts](src/shared/electron-types.ts)
- [src/shared/models/utils/fetch-proxy.ts](src/shared/models/utils/fetch-proxy.ts)
- [src/shared/types/adapters.ts](src/shared/types/adapters.ts)
- [src/shared/utils/index.ts](src/shared/utils/index.ts)
- [team-sharing/README-CN.md](team-sharing/README-CN.md)
- [team-sharing/README.md](team-sharing/README.md)

</details>



This document details the platforms supported by Chatbox, including system requirements, platform-specific features, limitations, and the underlying technical architecture for each deployment target.

For information about the build system and packaging process, see [Build System and Packaging](#3.2). For cross-platform architecture abstractions, see [Cross-Platform Abstractions](#3.6).

---

## Overview

Chatbox is a multi-platform application built from a single codebase, supporting six distinct deployment targets across three platform categories:

| Platform Category | Targets | Distribution Method | Core Technology |
|------------------|---------|---------------------|-----------------|
| **Desktop** | Windows, macOS (Intel/Apple Silicon), Linux | Direct download installers | Electron |
| **Mobile** | iOS, Android | App Store, Google Play, APK | Capacitor |
| **Web** | Browser-based | Web application (app.chatboxai.app) | Static site |

All platforms share the same React-based UI and core application logic, but differ in system integration capabilities and feature availability through the `Platform` interface abstraction [src/renderer/platform/interfaces.ts:18-103]().

Sources: [README.md:12-72](), [package.json:1-30](), [src/renderer/platform/interfaces.ts:18-103]()

---

## Platform Architecture Overview

The following diagram illustrates how the shared renderer logic interacts with platform-specific implementations.

### Platform Abstraction and Entity Mapping

```mermaid
graph TB
    subgraph "Shared Renderer - src/renderer/"
        "useShortcut.tsx"["useShortcut.tsx<br/>Keyboard Events"]
        "atoms.ts"["atoms.ts<br/>Jotai State"]
    end
    
    subgraph "Platform Interface - src/renderer/platform/interfaces.ts"
        "Platform"["Interface Platform<br/>type: 'web' | 'desktop' | 'mobile'"]
    end
    
    subgraph "Implementations"
        "DesktopPlatform"["DesktopPlatform.ts<br/>Electron IPC Bridge"]
        "WebPlatform"["WebPlatform.ts<br/>Browser APIs"]
        "MobileSQLiteStorage"["MobileSQLiteStorage<br/>Capacitor SQLite"]
    end
    
    subgraph "Native Layer"
        "ElectronIPC"["Electron IPC<br/>@shared/electron-types"]
        "CapacitorSQLite"["@capacitor-community/sqlite"]
        "LocalStorage"["Window.localStorage"]
    end
    
    "useShortcut.tsx" --> "Platform"
    "Platform" <|-- "DesktopPlatform"
    "Platform" <|-- "WebPlatform"
    "DesktopPlatform" --> "ElectronIPC"
    "WebPlatform" --> "LocalStorage"
    "MobileSQLiteStorage" --> "CapacitorSQLite"
```

**Platform Build Process**

The build system uses environment variables to control platform-specific compilation via `electron-vite`:

| Build Target | Environment Variable | Script | Output |
|-------------|---------------------|---------|--------|
| Desktop | `NODE_ENV=production` | `pnpm run build` | Electron app bundle |
| Web | `CHATBOX_BUILD_PLATFORM=web` | `pnpm run build:web` | Static HTML/JS/CSS |
| iOS | `CHATBOX_BUILD_PLATFORM=ios` | `pnpm run mobile:sync:ios` | Xcode project |
| Android | `CHATBOX_BUILD_PLATFORM=android` | `pnpm run mobile:sync:android` | Android Studio project |

Sources: [package.json:12-18](), [package.json:53-57](), [src/renderer/platform/desktop_platform.ts:21-32](), [src/renderer/platform/web_platform.ts:15-18]()

---

## Desktop Platforms

### System Requirements

| Platform | Minimum Version | Architecture | Installer Format |
|----------|----------------|--------------|------------------|
| **Windows** | Windows 10 | x64 | Setup.exe |
| **macOS** | macOS 11 (Big Sur) | Intel / Apple Silicon | .dmg |
| **Linux** | Ubuntu 20.04+ | x64 | AppImage |

**Node.js Runtime Requirements**
- Node.js: >=20.0.0 <23.0.0
- pnpm: >=10.17.0

Sources: [package.json:5-8](), [README.md:81-88]()

### Desktop Architecture

The desktop version utilizes Electron's multi-process architecture. The `DesktopPlatform` class acts as a proxy for the Main process via IPC [src/renderer/platform/desktop_platform.ts:21-32]().

```mermaid
graph LR
    subgraph "Renderer Process"
        "DesktopPlatform"["DesktopPlatform<br/>src/renderer/platform/desktop_platform.ts"]
        "DesktopFileStorage"["DesktopFileStorage<br/>src/renderer/platform/storages.ts"]
    end
    
    subgraph "Main Process - src/main/"
        "MainEntry"["main.js<br/>App Lifecycle"]
        "ModelDeps"["createModelDependencies<br/>src/main/adapters/index.ts"]
    end
    
    subgraph "System"
        "NodeFS"["fs.promises<br/>File System"]
        "OS"["os.tmpdir()<br/>Temp Storage"]
    end
    
    "DesktopPlatform" -- "IPC Invoke" --> "MainEntry"
    "DesktopFileStorage" -- "IPC Invoke" --> "MainEntry"
    "MainEntry" --> "ModelDeps"
    "ModelDeps" --> "NodeFS"
    "ModelDeps" --> "OS"
```

**Desktop-Exclusive Features**

1. **Native Storage**: Uses `DesktopFileStorage` which communicates with the main process to persist configurations in the user's local file system [src/renderer/platform/storages.ts:7-39]().
2. **Local Model Support**: Integration with Ollama and LM Studio [README.md:159]().
3. **Advanced File Parsing**: Includes methods like `parseFileWithMineru` exclusive to desktop environments [src/renderer/platform/interfaces.ts:73-76]().
4. **Window Controls**: Direct control over window state (minimize, maximize, close) via IPC [src/renderer/platform/desktop_platform.ts:203-212]().

Sources: [src/renderer/platform/desktop_platform.ts:112-117](), [src/renderer/platform/storages.ts:7-39](), [src/main/adapters/index.ts:21-41]()

---

## Mobile Platforms

### System Requirements

| Platform | Distribution | Core Technology |
|----------|--------------|-----------------|
| **iOS** | App Store | Capacitor + Swift |
| **Android** | Google Play / APK | Capacitor + Kotlin/Java |

Sources: [README.md:58-69](), [package.json:88-100]()

### Mobile Architecture

Mobile platforms rely on Capacitor plugins to bridge the web-based UI with native device capabilities.

**Storage Implementation**:
Mobile uses `MobileSQLiteStorage` which leverages `@capacitor-community/sqlite` for persistent data management [src/renderer/platform/storages.ts:237-245]().

**Build Commands**:
- Sync iOS: `npx cap sync ios` [package.json:54]()
- Sync Android: `npx cap sync android` [package.json:55]()

Sources: [package.json:53-57](), [src/renderer/platform/storages.ts:95-125]()

---

## Web Platform

### Architecture and Limitations

The `WebPlatform` implementation inherits from `IndexedDBStorage` [src/renderer/platform/web_platform.ts:15](). It uses browser-native APIs like `matchMedia` for theme detection [src/renderer/platform/web_platform.ts:37]().

**Web Build Command**
```bash
pnpm run build:web
```

**Limitations**
- **No Local Models**: Methods like `getKnowledgeBaseController` are not implemented for Web [src/renderer/platform/web_platform.ts:178-180]().
- **Storage**: Uses `localforage` for Blob storage [src/renderer/platform/web_platform.ts:95-106]().
- **Tracking**: Implements Google Analytics (`gtag`) specifically for the web target [src/renderer/platform/web_platform.ts:108-127]().

Sources: [package.json:18](), [src/renderer/platform/web_platform.ts:15-180]()

---

## Team Sharing Server

Chatbox supports a **Team Sharing** mode using a Docker-based proxy server. This allows teams to share a single OpenAI API key without exposing the key to individual clients.

**Technical Implementation**
- **Technology**: Docker + Caddy [team-sharing/README.md:28-32]().
- **Data Flow**: Client -> Team Sharing Server (Caddy) -> OpenAI API.
- **Security**: Supports HTTPS via automated Caddy certificates [team-sharing/README.md:53-58]().

**Deployment Command**
```shell
docker run -p 80:80 -p 443:443 \
-v ./caddy_config:/config -v ./caddy_data:/data \
-e HOST=<YOUR_DOMAIN> \
-e KEY=<YOUR_OPENAI_KEY> \
bensdocker/chatbox-team
```

Sources: [team-sharing/README.md:1-75](), [team-sharing/README-CN.md:1-77]()

---

## Platform Feature Matrix

| Feature | Desktop | Mobile | Web |
|---------|---------|--------|-----|
| OpenAI / Claude / Gemini | ✅ | ✅ | ✅ |
| Ollama (Local Models) | ✅ | ❌ | ❌ |
| Image Generation (DALL-E) | ✅ | ✅ | ✅ |
| Team Sharing Support | ✅ | ✅ | ✅ |
| MCP Integration | ✅ | ❌ | ❌ |
| Native SQLite Storage | ✅ | ✅ | ❌ (IndexedDB) |
| Keyboard Shortcuts | ✅ (Full) | ❌ | ⚠️ (Limited) |

Sources: [README.md:150-186](), [src/renderer/platform/desktop_platform.ts:34-36](), [src/renderer/platform/web_platform.ts:178-180](), [src/renderer/hooks/useShortcut.tsx:36-105]()

---

# Page: Version History and Changelog

# Version History and Changelog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [release/app/package.json](release/app/package.json)
- [src/renderer/i18n/changelogs/changelog_en.ts](src/renderer/i18n/changelogs/changelog_en.ts)
- [src/renderer/i18n/changelogs/changelog_zh_Hans.ts](src/renderer/i18n/changelogs/changelog_zh_Hans.ts)
- [src/renderer/i18n/changelogs/changelog_zh_Hant.ts](src/renderer/i18n/changelogs/changelog_zh_Hant.ts)

</details>



## Purpose and Scope

This document provides a comprehensive overview of Chatbox's version history, changelog structure, and major releases from the initial foundation to the current **v1.20.1** release. It explains how version information is managed in the codebase, where multi-language changelogs are stored, and highlights significant feature additions, architectural shifts, and breaking changes across the product lifecycle.

For information about the build system and packaging process that creates versioned releases, see [Build System and Packaging](3.2). For details about data storage migration across versions, see [Data Storage and Migration](3.4).

---

## Versioning Scheme and Package Configuration

Chatbox follows semantic versioning with a three-part version number format: `MAJOR.MINOR.PATCH`. The version is centrally managed in the package configuration files and reflected across the application UI and update systems.

### Version Number Location and Data Flow

```mermaid
graph TB
    subgraph "Package_Configuration"
        MainPkg["release/app/package.json<br/>version: '1.20.1'"]
    end
    
    subgraph "Changelog_Source_Files"
        ChangelogEN["src/renderer/i18n/changelogs/<br/>changelog_en.ts"]
        ChangelogZH["src/renderer/i18n/changelogs/<br/>changelog_zh_Hans.ts"]
        ChangelogZHT["src/renderer/i18n/changelogs/<br/>changelog_zh_Hant.ts"]
    end
    
    subgraph "Application_Logic"
        AboutDialog["About Dialog Component<br/>Displays package.json version"]
        UpdateManager["Update Manager Logic<br/>Compares Local vs Remote"]
        I18nSystem["i18n Translation System<br/>Loads correct changelog string"]
    end
    
    MainPkg --> ["AboutDialog"]
    MainPkg --> ["UpdateManager"]
    
    ChangelogEN --> ["I18nSystem"]
    ChangelogZH --> ["I18nSystem"]
    ChangelogZHT --> ["I18nSystem"]
    
    I18nSystem --> ["AboutDialog"]
```

**Version Management:**
- **MAJOR** version: Significant architectural changes or major feature overhauls.
- **MINOR** version: New features, AI provider additions, or major UI redesigns (e.g., v1.20.0 Modernization).
- **PATCH** version: Bug fixes, minor UI tweaks, or model list updates (e.g., v1.20.1).

Sources: [release/app/package.json:1-5](), [src/renderer/i18n/changelogs/changelog_en.ts:1-20]()

---

## Changelog Structure and Implementation

Changelogs are maintained as TypeScript constant strings exported from language-specific modules. This allows the application to render the history in the user's preferred language without external network requests.

### Changelog File Organization

| File Path | Language | Key Reference |
|-----------|----------|---------------|
| `src/renderer/i18n/changelogs/changelog_en.ts` | English | `changelog` constant |
| `src/renderer/i18n/changelogs/changelog_zh_Hans.ts` | Simplified Chinese | `changelog` constant |
| `src/renderer/i18n/changelogs/changelog_zh_Hant.ts` | Traditional Chinese | `changelog` constant |

### Implementation Detail
The `changelog` string uses Markdown syntax. When the application initializes the "About" or "What's New" views, it imports the string corresponding to the active locale and parses it into React components.

Sources: [src/renderer/i18n/changelogs/changelog_en.ts:1-2](), [src/renderer/i18n/changelogs/changelog_zh_Hans.ts:1-2]()

---

## Major Version Milestones (v1.17.x - v1.20.1)

### Recent Evolution Timeline

```mermaid
timeline
    title Chatbox Recent Major Releases
    section Optimization & Storage
        v1.17.x (2025.10)
            : Storage Performance Optimization
            : Claude-style API support
            : Recover Conversation List tool
    section Intelligence & Reliability
        v1.18.x (2025.11 - 2026.01)
            : Email Login & License Binding
            : DeepSeek Reasoner Tool Use
            : Model Icons in Selector
            : Automatic 5xx API Retries
    section Context & SDK
        v1.19.x (2026.02)
            : AI SDK v5 to v6 Upgrade
            : Context Management (Compression/Detection)
            : Conversational Onboarding
    section Modern UI & Search
        v1.20.0 (2026.03)
            : Chat Bubble Mode
            : Unified Model List (Auto-fetch)
            : Redesigned Thinking/Search UI
            : New Copilot System
        v1.20.1 (2026.04)
            : AWS Bedrock Support
            : BoCha & Querit.ai Search
            : Mermaid Venn Diagram Support
            : Verification Code Login
```

Sources: [src/renderer/i18n/changelogs/changelog_en.ts:2-45](), [src/renderer/i18n/changelogs/changelog_zh_Hans.ts:2-45]()

---

## Notable Feature Additions by Version

### v1.20.1: Provider & Search Expansion (2026.04)
- **AWS Bedrock:** Added support for AWS Bedrock as a model provider [src/renderer/i18n/changelogs/changelog_en.ts:4]().
- **Enhanced Search:** Added BoCha and Querit.ai search providers, and a `parse_link` tool for Tavily to improve web search richness [src/renderer/i18n/changelogs/changelog_en.ts:5-6]().
- **Mermaid Upgrade:** Upgraded Mermaid to support Venn diagrams [src/renderer/i18n/changelogs/changelog_en.ts:8]().
- **Login:** Added verification code login support [src/renderer/i18n/changelogs/changelog_en.ts:3]().

### v1.20.0: The Modernization Update (2026.03)
- **Chat Bubble Mode:** A new visual layout option for messages [src/renderer/i18n/changelogs/changelog_en.ts:20]().
- **Unified Model List:** Transitioned from static lists to an automated system that fetches the latest model info from all providers [src/renderer/i18n/changelogs/changelog_en.ts:21]().
- **Shiki Integration:** Replaced previous syntax highlighters with `Shiki` for better theme support and language accuracy [src/renderer/i18n/changelogs/changelog_en.ts:24]().
- **Copilot System:** Introduced pre-configured AI assistants for specific workflows [src/renderer/i18n/changelogs/changelog_en.ts:23]().

### v1.19.0: Context & SDK Upgrade (2026.02)
- **Context Management:** Added automatic context compression and token usage percentage displays [src/renderer/i18n/changelogs/changelog_en.ts:39]().
- **SDK v6:** Upgraded the underlying AI SDK from v5 to v6 [src/renderer/i18n/changelogs/changelog_en.ts:41]().
- **Onboarding:** A new conversational setup guide [src/renderer/i18n/changelogs/changelog_en.ts:44]().

Sources: [src/renderer/i18n/changelogs/changelog_en.ts:2-45]()

---

## Breaking Changes and Migration Notes

### Critical Data Format Updates (v1.16.1)
Version **1.16.1** introduced a significant data format update. Conversation data generated in v1.16.1 and later is not backward compatible with older versions.

```mermaid
graph LR
    subgraph "Data_Compatibility"
        OldVer["Versions < v1.16.1"]
        NewVer["Versions >= v1.16.1"]
        DataMigration["Automatic Schema Update"]
    end
    
    OldVer -- "Upgrade" --> DataMigration
    DataMigration --> NewVer
    NewVer -- "Incompatible" --> OldVer
```

### Key Migration Events
- **v1.20.0 UI Decoupling:** Font size settings were changed to only affect chat messages rather than the entire UI to maintain layout integrity [src/renderer/i18n/changelogs/changelog_en.ts:29]().
- **v1.20.1 OAuth Removal:** Removed deprecated Gemini OAuth support in favor of more stable authentication methods [src/renderer/i18n/changelogs/changelog_en.ts:17]().
- **v1.19.0 Context Defaults:** Default maximum context messages changed to "unlimited" [src/renderer/i18n/changelogs/changelog_en.ts:40]().

Sources: [src/renderer/i18n/changelogs/changelog_en.ts:17](), [src/renderer/i18n/changelogs/changelog_en.ts:29](), [src/renderer/i18n/changelogs/changelog_en.ts:40]()

---

## Platform-Specific Changelog Highlights

### Mobile (Android/iOS)
- **Android Stability:** Fixed image generation stability in v1.20.0 and large file export auto-renaming in v1.20.1 [src/renderer/i18n/changelogs/changelog_en.ts:31](), [src/renderer/i18n/changelogs/changelog_en.ts:15]().
- **iOS Features:** Added support for sliding out the sidebar in v1.15.4 [src/renderer/i18n/changelogs/changelog_zh_Hant:8]().
- **UI Optimizations:** Improved sidebar layouts for small screens and fixed keyboard pop-up spacing issues [src/renderer/i18n/changelogs/changelog_en.ts:28](), [src/renderer/i18n/changelogs/changelog_zh_Hans:328]().

### Desktop (Windows/macOS/Linux)
- **macOS Specifics:** Fixed empty bottom margin issues when the input box is focused [src/renderer/i18n/changelogs/changelog_en.ts:14](). Switched from Ctrl to Command for shortcuts in v1.12.3 [src/renderer/i18n/changelogs/changelog_zh_Hans:251]().
- **File Handling:** Resolved issues where desktop drag-and-drop file parsing would fail [src/renderer/i18n/changelogs/changelog_en.ts:36]().

Sources: [src/renderer/i18n/changelogs/changelog_en.ts:14-15](), [src/renderer/i18n/changelogs/changelog_en.ts:28-31](), [src/renderer/i18n/changelogs/changelog_zh_Hant:8]()

---

## Update and Notification System

Chatbox uses a built-in update checker that leverages the `package.json` version and release metadata.

```mermaid
graph TB
    subgraph "Update_Logic"
        LocalVer["Local Version<br/>(package.json)"]
        RemoteVer["Remote Version<br/>(Update Check)"]
        Compare["semver.gt(remote, local)"]
    end
    
    subgraph "Update_UI"
        Notify["Update Notification<br/>Settings Badge"]
        ChangelogView["Changelog Modal<br/>Markdown Renderer"]
    end
    
    LocalVer --> ["Compare"]
    RemoteVer --> ["Compare"]
    Compare -- "Update Available" --> ["Notify"]
    Notify --> ["ChangelogView"]
```

**Beta Channel:** Users can opt-in to a beta update channel in settings to receive early versions (introduced in v1.10.7) [src/renderer/i18n/changelogs/changelog_zh_Hans:319]().

Sources: [release/app/package.json:4](), [src/renderer/i18n/changelogs/changelog_zh_Hans:319]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src/renderer/analytics/jk-events.ts](src/renderer/analytics/jk-events.ts)
- [src/renderer/analytics/jk.ts](src/renderer/analytics/jk.ts)
- [src/renderer/components/Disclaimer.tsx](src/renderer/components/Disclaimer.tsx)
- [src/renderer/components/session/TaskSessionList.tsx](src/renderer/components/session/TaskSessionList.tsx)
- [src/renderer/hooks/useBlob.ts](src/renderer/hooks/useBlob.ts)
- [src/renderer/hooks/useOAuthProviders.ts](src/renderer/hooks/useOAuthProviders.ts)
- [src/renderer/hooks/useSaveBlob.ts](src/renderer/hooks/useSaveBlob.ts)
- [src/renderer/routes/guide/index.tsx](src/renderer/routes/guide/index.tsx)
- [src/renderer/routes/task/$taskId.tsx](src/renderer/routes/task/$taskId.tsx)
- [src/renderer/stores/onboardingStore.ts](src/renderer/stores/onboardingStore.ts)
- [team-sharing/README-CN.md](team-sharing/README-CN.md)
- [team-sharing/README.md](team-sharing/README.md)

</details>



This guide walks you through installing Chatbox, configuring your first AI provider, and creating your first conversation. Chatbox is a cross-platform desktop and mobile application that provides a unified interface for multiple AI model providers including OpenAI, Claude, Gemini, and local models.

By the end of this guide, you will have Chatbox installed and configured to start chatting with AI models. For detailed architecture information, see [Application Architecture](#3). For advanced provider configuration, see [AI Model Integration](#4).

## Installation

Chatbox is available for Windows, macOS, Linux, iOS, Android, and as a web application. Choose the installation method that matches your platform.

### Desktop Installation

**Download Locations**

| Platform | Download URL | Package Format |
|----------|--------------|----------------|
| Windows | https://chatboxai.app/?c=download-windows | `Setup.exe` installer |
| macOS (Intel) | https://chatboxai.app/?c=download-mac-intel | `.dmg` disk image |
| macOS (Apple Silicon) | https://chatboxai.app/?c=download-mac-aarch | `.dmg` disk image |
| Linux | https://chatboxai.app/?c=download-linux | `AppImage` executable |

**Minimum System Requirements**

| Platform | Minimum Version | Architecture |
|----------|----------------|--------------|
| Windows | Windows 10 | x64 |
| macOS | macOS 11 (Big Sur) | Intel/Apple Silicon |
| Linux | Ubuntu 20.04+ | x64 |

Sources: [README.md:12-56](), [README.md:81-88]()

### Mobile Installation

**iOS:**
- Install from the App Store: https://apps.apple.com/app/chatbox-ai/id6471368056
- Requires iOS 13.0 or later

**Android:**
- Install from Google Play: https://play.google.com/store/apps/details?id=xyz.chatboxapp.chatbox
- Or download APK directly: https://chatboxai.app/install?download=android_apk

Sources: [README.md:58-70]()

For detailed installation steps and platform-specific troubleshooting, see [Installation](#2.1).

## First Launch Experience

When you first launch Chatbox, the application initializes its local storage and presents you with an empty session list. The application follows a "Local First" principle, ensuring your data remains on your device [README.md:169-170]().

### Startup Process

**Application Bootstrap Sequence**

```mermaid
graph TD
    AppStart["Application Start"]
    MainProcess["Main Process Initialization<br/>package.json:main"]
    StorageInit["Storage Initialization<br/>libsql SQLite Database"]
    SettingsLoad["Load Settings<br/>platform.getStoreValue"]
    WindowCreate["Create Browser Window<br/>electron-vite build"]
    RendererInit["Renderer Process<br/>React Application Mount"]
    StateInit["Onboarding State<br/>onboardingStore.ts"]
    RouterInit["TanStack Router<br/>src/renderer/routes"]
    UIRender["UI Render<br/>Sidebar + Message List"]
    
    AppStart --> MainProcess
    MainProcess --> StorageInit
    MainProcess --> SettingsLoad
    SettingsLoad --> WindowCreate
    WindowCreate --> RendererInit
    RendererInit --> StateInit
    StateInit --> RouterInit
    RouterInit --> UIRender
```

Sources: [package.json:11-14](), [src/renderer/stores/onboardingStore.ts:11-28](), [README.md:169-170]()

## Configuring Your First AI Provider

Before you can start chatting, you need to configure at least one AI provider. Chatbox supports a wide range of providers including OpenAI, Claude, Gemini, and local providers like Ollama [README.md:152-160]().

### Provider Configuration

```mermaid
graph TB
    SettingsUI["Settings Dialog"]
    ProviderSelect["Select Provider<br/>ModelProvider Architecture"]
    
    subgraph "Cloud Providers"
        OpenAI["OpenAI<br/>@ai-sdk/openai"]
        Claude["Claude<br/>@ai-sdk/anthropic"]
        Gemini["Gemini<br/>@ai-sdk/google"]
    end
    
    subgraph "Local Providers"
        Ollama["Ollama<br/>Local API Integration"]
        LMStudio["LM Studio<br/>Local API Integration"]
    end
    
    subgraph "Required Configuration"
        APIKey["API Key<br/>(Cloud only)"]
        APIHost["API Host Override<br/>team-sharing/README.md"]
        ModelSelection["Model Selection"]
    end
    
    SettingsUI --> ProviderSelect
    ProviderSelect --> OpenAI
    ProviderSelect --> Claude
    ProviderSelect --> Gemini
    ProviderSelect --> Ollama
    ProviderSelect --> LMStudio
    
    OpenAI --> APIKey
    Claude --> APIKey
    Gemini --> APIKey
    
    Ollama --> APIHost
    LMStudio --> APIHost
    
    APIKey --> ModelSelection
    APIHost --> ModelSelection
```

**Configuration Storage:**
Settings are persisted to a local database using `libsql` [pnpm-lock.yaml:25-27](). For team environments, Chatbox supports **Team Sharing**, allowing members to share an OpenAI API account via a Docker-based proxy without exposing the API KEY [team-sharing/README.md:5-7]().

Sources: [README.md:153-160](), [team-sharing/README.md:5-7](), [package.json:72-82](), [pnpm-lock.yaml:25-27]()

For a full guide on setting up different providers, see [Basic Configuration](#2.2).

## Creating Your First Conversation

Once you have configured an AI provider, you can create your first conversation session.

### Session Creation Flow

```mermaid
graph LR
    NewSession["Click New Chat Button"]
    SessionCreated["New Session Created<br/>UUID generated"]
    DefaultSettings["Session Settings Applied"]
    MessageInput["Input Box Ready<br/>src/renderer/hooks/useSaveBlob.ts"]
    SendMessage["Press Enter or<br/>Click Send Button"]
    AIResponse["AI Response Streams<br/>Streaming Reply Feature"]
    
    NewSession --> SessionCreated
    SessionCreated --> DefaultSettings
    DefaultSettings --> MessageInput
    MessageInput --> SendMessage
    SendMessage --> AIResponse
```

**Interaction Tips:**
- **Sending**: Press `[Enter]` to send a message [README.md:79]().
- **Streaming**: Responses are provided progressively via the Streaming Reply feature [README.md:181-182]().
- **Privacy**: Your data is stored locally using `storage.setBlob` [src/renderer/hooks/useSaveBlob.ts:7-9]().

Sources: [README.md:181-182](), [src/renderer/hooks/useSaveBlob.ts:4-16]()

For a detailed walkthrough of the interface and message features, see [First Steps Tutorial](#2.3).

## Understanding the Interface

Chatbox provides an ergonomic UI built with Mantine and Material UI [package.json:117-123]():
- **Markdown & LaTeX**: Rich text and mathematical formula rendering [README.md:185]().
- **Code Highlighting**: Syntax highlighting for various programming languages [README.md:185]().
- **Dark Theme**: Night mode for reduced eye strain [README.md:175-176]().
- **Image Generation**: Native support for DALL-E-3 [README.md:162-163]().
- **Disclaimer**: AI-generated content may be inaccurate; verification is advised [src/renderer/components/Disclaimer.tsx:8-10]().

Sources: [README.md:162-186](), [package.json:117-123](), [src/renderer/components/Disclaimer.tsx:8-10]()

## Next Steps

- **[Installation](#2.1)** — Detailed setup for all platforms.
- **[Basic Configuration](#2.2)** — How to manage API keys and model settings.
- **[First Steps Tutorial](#2.3)** — Learn about attachments, context management, and branching threads.
- **[FAQ](#2.4)** — Common questions and troubleshooting for new users.

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.erb/scripts/check-native-dep.cjs](.erb/scripts/check-native-dep.cjs)
- [.erb/scripts/check-native-dep.js](.erb/scripts/check-native-dep.js)
- [.erb/scripts/electron-rebuild.cjs](.erb/scripts/electron-rebuild.cjs)
- [.erb/scripts/link-modules.cjs](.erb/scripts/link-modules.cjs)
- [.erb/scripts/patch-libsql.cjs](.erb/scripts/patch-libsql.cjs)
- [.erb/scripts/postinstall.cjs](.erb/scripts/postinstall.cjs)
- [.npmrc](.npmrc)
- [README.md](README.md)
- [assets/installer.nsh](assets/installer.nsh)
- [electron-builder.yml](electron-builder.yml)
- [package.json](package.json)
- [patches/libsql@0.5.22.patch](patches/libsql@0.5.22.patch)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [src/main/knowledge-base/index.ts](src/main/knowledge-base/index.ts)
- [src/main/main.ts](src/main/main.ts)
- [team-sharing/README-CN.md](team-sharing/README-CN.md)
- [team-sharing/README.md](team-sharing/README.md)

</details>



This document provides comprehensive technical instructions for installing Chatbox across all supported platforms. It covers system requirements, distribution formats, and platform-specific installation logic.

## Overview

Chatbox is a cross-platform application built using a unified codebase that targets Desktop (Electron), Mobile (Capacitor), and Web (Vite). The installation process varies by platform but results in a "Local First" environment where data is stored on the user's device [README.md:169-170]().

### Distribution Architecture

The following diagram maps the high-level distribution flow to the build configurations defined in `electron-builder.yml` and the package scripts.

**Build & Distribution Flow**

```mermaid
graph TD
    subgraph "Build_System"
        EV["electron-vite<br/>package.json: build"]
        EB["electron-builder<br/>electron-builder.yml"]
    end

    subgraph "Desktop_Artifacts"
        Win["Windows Setup.exe<br/>NSIS Installer"]
        Mac["macOS .dmg<br/>Universal/Intel/ARM"]
        Lin["Linux AppImage<br/>x64/ARM64"]
    end

    subgraph "Mobile_&_Web"
        APK["Android .apk<br/>Capacitor"]
        IPA["iOS App Store<br/>Capacitor"]
        Web["Static Web Assets<br/>release/app/dist/renderer"]
    end

    EV -->|"Compiles Main/Renderer"| EB
    EB -->|"Targets: nsis"| Win
    EB -->|"Targets: dmg"| Mac
    EB -->|"Targets: AppImage/deb"| Lin
    EV -->|"CHATBOX_BUILD_PLATFORM=web"| Web
    EV -->|"CHATBOX_BUILD_PLATFORM=android/ios"| APK
    EV -->|"CHATBOX_BUILD_PLATFORM=android/ios"| IPA
```

Sources: [package.json:14-22](), [electron-builder.yml:43-71](), [README.md:12-56]()

---

## System Requirements

### Desktop Minimum Specifications
Chatbox Desktop is built on Electron and requires the following [README.md:81-88]():

| Platform | Minimum Version | Architecture |
|----------|----------------|--------------|
| **Windows** | Windows 10 | x64 / arm64 [electron-builder.yml:47-48]() |
| **macOS** | macOS 11 (Big Sur) | Intel / Apple Silicon [electron-builder.yml:25-27]() |
| **Linux** | Ubuntu 20.04+ | x64 / arm64 [electron-builder.yml:63-69]() |

### Mobile & Web Specifications
| Platform | Requirements |
|----------|--------------|
| **iOS** | iOS 13.0+ (iPhone/iPad) [README.md:60-62]() |
| **Android** | Android 7.0+ (API 24) [README.md:63-69]() |
| **Web** | Modern Browser (Node >=20 for build) [package.json:6]() |

---

## Desktop Installation Details

### Windows Installation
The Windows version uses the **NSIS (Nullsoft Scriptable Install System)**. 

*   **Format**: `Chatbox-{version}-Setup.exe` [electron-builder.yml:50]().
*   **Behavior**: Supports per-user installation and allows changing the installation directory [electron-builder.yml:56-57]().
*   **App User Model ID**: On launch, the main process sets `app.setAppUserModelId(app.name)` to ensure correct notification behavior on Windows [src/main/main.ts:48-50]().

### macOS Installation
*   **Architectures**: Separate builds for `x64` (Intel) and `arm64` (Apple Silicon) [electron-builder.yml:25-27]().
*   **Security**: Uses a hardened runtime with specific entitlements for networking and hardware access [electron-builder.yml:29-31]().
*   **Protocol**: Registers the `chatbox://` (or `chatbox-dev://` in debug) URL scheme for deep linking [src/main/main.ts:61-71]().

### Linux Installation
*   **Formats**: Distributed primarily as an **AppImage** for universal compatibility, and **.deb** for Debian-based systems [electron-builder.yml:62-69]().
*   **Execution**: AppImage files must be marked as executable (`chmod +x`) before running [README.md:52]().

---

## Platform Initialization Logic

When the application is installed and launched, the Electron `main` process initializes the core subsystems.

**Initialization Data Flow**

```mermaid
graph TD
    subgraph "Main_Process_src/main/main.ts"
        KB["knowledgeBaseInitPromise"]
        Store["store-node.ts"]
        Tray["createTray()"]
    end

    subgraph "Knowledge_Base_src/main/knowledge-base/index.ts"
        InitDB["initializeDatabase()"]
        Handlers["registerKnowledgeBaseHandlers()"]
        Worker["startWorkerLoop()"]
    end

    KB -->|"Calls"| InitDB
    KB -->|"Calls"| Handlers
    KB -->|"Calls"| Worker
    Store -->|"Reads Config"| KB
```

### Data Persistence
Upon installation, the application sets up several storage layers:
1.  **File-based Store**: Configs and settings are stored via `electron-store` in the main process [src/main/main.ts:36-37]().
2.  **libSQL/SQLite**: The Knowledge Base system initializes a local SQLite database for vector search and document management [src/main/knowledge-base/index.ts:3-21]().
3.  **Native Module Patching**: During the build/package phase, native modules like `libsql` are specifically patched to ensure compatibility across architectures (especially Windows ARM64) [.erb/scripts/patch-libsql.cjs:10-14]().

Sources: [src/main/main.ts:40-44](), [src/main/knowledge-base/index.ts:11-29](), [.erb/scripts/patch-libsql.cjs:1-15]()

---

## Mobile Installation

### Android
*   **Google Play**: Standard installation via the Play Store [README.md:63-65]().
*   **Direct APK**: Available for users who cannot access the Play Store. Requires enabling "Install from Unknown Sources" in Android settings [README.md:66-69]().

### iOS
*   **App Store**: Official distribution via the Apple App Store [README.md:60-62]().

---

## Web Version (No Installation)
The web version is a static build that utilizes browser-native APIs.
*   **Build**: Generated via `pnpm run build:web` [package.json:18]().
*   **Deployment**: Can be served as a static site from the `release/app/dist/renderer` directory [package.json:39]().

---

## Team Sharing (Self-Hosted Server)
Chatbox supports a "Team Sharing" mode which requires a server-side installation using Docker.

1.  **Requirements**: A server with Docker installed and access to `openai.com` [team-sharing/README.md:9-11]().
2.  **Deployment**: Run the `bensdocker/chatbox-team` image [team-sharing/README.md:31]().
3.  **Configuration**: Users point their `API Host` to the shared server address in Chatbox settings [team-sharing/README.md:75]().

---

## Post-Installation: First Launch
On the first launch after installation, the application performs several bootstrap actions:

1.  **Deep Link Registration**: Registers the application as the default handler for `chatbox://` protocols [src/main/main.ts:68]().
2.  **Knowledge Base Setup**: Initializes the background worker loop for file processing and vector DB [src/main/knowledge-base/index.ts:25]().
3.  **Tray Icon**: Creates the system tray menu (macOS/Windows) for quick access [src/main/main.ts:157-186]().
4.  **Auto-Launcher**: Configures whether the app should start automatically on system boot [src/main/main.ts:22]().

**Verification Checklist:**
*   [ ] App launches without "Unsigned Developer" errors (macOS/Windows).
*   [ ] Knowledge Base system initializes (Check logs for `[KB] system initialized successfully`) [src/main/knowledge-base/index.ts:29]().
*   [ ] System tray icon appears (Desktop only) [src/main/main.ts:195]().

Sources: [src/main/main.ts:61-71](), [src/main/main.ts:157-186](), [src/main/knowledge-base/index.ts:29]()

---

# Page: Basic Configuration

# Basic Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/renderer/components/settings/provider/importProviderState.ts](src/renderer/components/settings/provider/importProviderState.ts)
- [src/renderer/hooks/useProviders.ts](src/renderer/hooks/useProviders.ts)
- [src/renderer/modals/Settings.tsx](src/renderer/modals/Settings.tsx)
- [src/renderer/packages/web-search/bocha.test.ts](src/renderer/packages/web-search/bocha.test.ts)
- [src/renderer/packages/web-search/bocha.ts](src/renderer/packages/web-search/bocha.ts)
- [src/renderer/packages/web-search/index.ts](src/renderer/packages/web-search/index.ts)
- [src/renderer/routes/settings/chatbox-ai.tsx](src/renderer/routes/settings/chatbox-ai.tsx)
- [src/renderer/routes/settings/general.tsx](src/renderer/routes/settings/general.tsx)
- [src/renderer/routes/settings/index.tsx](src/renderer/routes/settings/index.tsx)
- [src/renderer/routes/settings/provider/$providerId.tsx](src/renderer/routes/settings/provider/$providerId.tsx)
- [src/renderer/routes/settings/provider/chatbox-ai/index.tsx](src/renderer/routes/settings/provider/chatbox-ai/index.tsx)
- [src/renderer/routes/settings/provider/index.tsx](src/renderer/routes/settings/provider/index.tsx)
- [src/renderer/routes/settings/provider/route.tsx](src/renderer/routes/settings/provider/route.tsx)
- [src/renderer/routes/settings/web-search.tsx](src/renderer/routes/settings/web-search.tsx)
- [src/renderer/stores/authInfoStore.ts](src/renderer/stores/authInfoStore.ts)
- [src/renderer/stores/settingActions.ts](src/renderer/stores/settingActions.ts)
- [src/shared/defaults.ts](src/shared/defaults.ts)
- [src/shared/providers/definitions/bedrock.ts](src/shared/providers/definitions/bedrock.ts)
- [src/shared/providers/definitions/models/bedrock.ts](src/shared/providers/definitions/models/bedrock.ts)
- [src/shared/types/settings.ts](src/shared/types/settings.ts)

</details>



This guide covers the essential setup steps to get Chatbox running with your preferred AI models. It includes AI provider selection, API key configuration, and basic application settings needed for first-time users.

For advanced configuration options, see [Advanced Features](#7). For detailed information about AI model integrations, see [AI Model Integration](#4).

## Configuration System Overview

Chatbox uses a hierarchical settings system with three levels: application defaults, global user settings, and per-session overrides. Configuration flows from defaults through user preferences to session-specific overrides.

### Configuration Data Flow

```mermaid
graph TD
    "defaults:settings()" ["src/shared/defaults.ts: settings()"] --> "settingsStore" ["src/renderer/stores/settingsStore.ts: settingsStore"]
    "registry:SystemProviders" ["src/shared/providers/registry.ts: SystemProviders"] --> "providerDefaults" ["ProviderBaseInfo.defaultSettings"]
    
    "settingsStore" --> "GlobalSettings" ["Global Settings (Settings interface)"]
    "providerDefaults" --> "settingsStore"
    
    "GlobalSettings" --> "SessionSettings" ["SessionSettings (src/shared/types/settings.ts)"]
    "SessionSettings" --> "MergedConfig" ["Merged Configuration (src/adapters/index.ts)"]
    
    "MergedConfig" --> "ModelInstance" ["AbstractAISDKModel Instance"]
    "ModelInstance" --> "ActiveSession" ["Active Chat Session"]
    
    "Storage" ["src/renderer/storage/index.ts"] --> "settingsStore"
    "settingsStore" --> "Storage"
```

Sources: [src/shared/defaults.ts:4-150](), [src/shared/defaults.ts:179-179](), [src/shared/types/settings.ts:144-152](), [src/renderer/stores/settingsStore.ts:1-50]()

### Settings Hierarchy

The configuration system operates at three levels:

| Level | Scope | Implementation | Access Method | Priority |
|-------|-------|----------------|---------------|----------|
| Default | Application-wide | `src/shared/defaults.ts` | `settings()` function | Lowest |
| Global | User preferences | `Settings` interface | `useSettingsStore` hook | Medium |
| Session | Per-conversation | `SessionSettings` interface | `session.settings` | Highest |

When a session requires a setting value, the system checks the session-specific setting first, falls back to global settings, and finally uses the default value if neither is set.

Sources: [src/shared/defaults.ts:4-150](), [src/shared/types/settings.ts:144-152](), [src/renderer/stores/settingsStore.ts:62-62]()

## Initial Setup Flow

When users first launch Chatbox, the application checks if a valid configuration exists. If not, it prompts the user to configure a provider.

### Setup Requirement Logic

The function `needEditSetting()` determines if the user needs to be directed to the configuration screen based on the following criteria:
1. No active Chatbox AI license key is present.
2. No API keys are configured for standard providers (OpenAI, Claude, etc.).
3. No AWS credentials (access/secret keys) are set for Bedrock.
4. No local models are configured for Ollama or LM Studio.

Sources: [src/renderer/stores/settingActions.ts:6-42]()

### Provider Configuration Interface

The main configuration interface is the `SettingsModal`, which uses a sub-router to navigate between different configuration categories.

```mermaid
graph TD
    "SettingsModal" ["src/renderer/modals/Settings.tsx: SettingsModal"] --> "RouterProvider" ["TanStack RouterProvider"]
    "RouterProvider" --> "GeneralRoute" ["/settings/general"]
    "RouterProvider" --> "ProviderRoute" ["/settings/provider/$providerId"]
    "RouterProvider" --> "WebSearchRoute" ["/settings/web-search"]
    
    "ProviderRoute" --> "useProviderSettings" ["src/renderer/stores/settingsStore.ts: useProviderSettings"]
    "useProviderSettings" --> "ProviderSettingsUI" ["src/renderer/routes/settings/provider/$providerId.tsx"]
```

Sources: [src/renderer/modals/Settings.tsx:38-106](), [src/renderer/routes/settings/provider/$providerId.tsx:155-190]()

## AI Provider Configuration

Chatbox supports a wide range of AI providers. Each provider has specific configuration requirements stored in the `providers` map within the global `Settings` object.

### Provider Configuration Summary

| Provider | ID (`ModelProviderEnum`) | Key Fields | Default Host |
|----------|------------|--------------------------|--------------|
| **Chatbox AI** | `chatbox-ai` | `licenseKey` | Built-in |
| **OpenAI** | `openai` | `apiKey`, `apiHost`, `apiPath` | `https://api.openai.com` |
| **Claude** | `claude` | `apiKey`, `apiHost` | `https://api.anthropic.com` |
| **Gemini** | `gemini` | `apiKey`, `apiHost` | `https://generativelanguage.googleapis.com` |
| **Ollama** | `ollama` | `apiHost` (No Key) | `http://127.0.0.1:11434` |
| **LM Studio** | `lmstudio` | `apiHost` (No Key) | `http://127.0.0.1:1234/v1` |
| **AWS Bedrock**| `bedrock` | `accessKey`, `secretKey`, `region` | `us-east-1` |

Sources: [src/shared/defaults.ts:4-68](), [src/shared/types/settings.ts:55-79](), [src/shared/providers/definitions/bedrock.ts:5-14]()

### Authentication Modes

Providers can be configured using two primary authentication modes:
- **API Key**: Standard method using a static key provided by the service.
- **OAuth**: Supported for providers like OpenAI, Claude, and Qwen Portal. Chatbox handles the OAuth flow (callback, code-paste, or device-code) and stores the resulting `accessToken` and `refreshToken` in `ProviderSettings.oauth`.

Sources: [src/shared/types/settings.ts:48-66](), [src/renderer/routes/settings/provider/$providerId.tsx:170-222]()

## Essential Settings Configuration

### General Application Settings
Managed in the `/settings/general` route, these affect the overall behavior and appearance of the application.

| Setting | Default | Description |
|---------|---------|-------------|
| `language` | `en` | UI localization |
| `theme` | `System` | Light, Dark, or System follow |
| `fontSize` | `14` | Text size in chat and UI |
| `proxy` | Empty | SOCKS5/HTTP network proxy for all requests |
| `autoLaunch` | `false` | Start application on system boot (Desktop only) |

Sources: [src/shared/defaults.ts:81-83](), [src/renderer/routes/settings/general.tsx:49-118](), [src/renderer/routes/settings/general.tsx:140-151]()

### Web Search Configuration
Chatbox supports several web search providers for grounding AI responses. Configuration is managed via the `extension.webSearch` settings.

- **Providers**: `build-in` (Chatbox AI), `bing` (Free), `tavily`, `bocha`, `querit`.
- **API Keys**: Required for Tavily, BoCha, and Querit.
- **Capabilities**: Some providers support `Web Search` only, while others (like Chatbox AI and Tavily) also support `Read Webpage` (parse_link).

Sources: [src/renderer/routes/settings/web-search.tsx:100-148](), [src/renderer/packages/web-search/index.ts:17-78]()

### Document Parsing
Configuration for how files are processed for the Knowledge Base.
- **Types**: `none`, `local` (Desktop default), `chatbox-ai` (Cloud parsing), `mineru`.
- **Default**: `local` parsing is used on desktop platforms for privacy and speed.

Sources: [src/shared/types/settings.ts:10-32](), [src/shared/defaults.ts:139-139]()

## Data Management

### Import and Export
Users can manage their configuration and chat history through the General Settings:
- **Export Data**: Saves all settings and message history to a JSON file.
- **Import Data**: Restores application state from a previously exported file.
- **Data Recovery**: A built-in mechanism to recover session lists if the local database becomes inconsistent.

Sources: [src/renderer/routes/settings/general.tsx:162-162](), [src/renderer/routes/settings/general.tsx:229-247]()

---

# Page: First Steps Tutorial

# First Steps Tutorial

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/renderer/Sidebar.tsx](src/renderer/Sidebar.tsx)
- [src/renderer/analytics/jk-events.ts](src/renderer/analytics/jk-events.ts)
- [src/renderer/analytics/jk.ts](src/renderer/analytics/jk.ts)
- [src/renderer/components/Disclaimer.tsx](src/renderer/components/Disclaimer.tsx)
- [src/renderer/components/common/MessageLayoutPreview.tsx](src/renderer/components/common/MessageLayoutPreview.tsx)
- [src/renderer/components/session/TaskSessionList.tsx](src/renderer/components/session/TaskSessionList.tsx)
- [src/renderer/components/settings/provider/ProviderList.tsx](src/renderer/components/settings/provider/ProviderList.tsx)
- [src/renderer/hooks/useBlob.ts](src/renderer/hooks/useBlob.ts)
- [src/renderer/hooks/useOAuthProviders.ts](src/renderer/hooks/useOAuthProviders.ts)
- [src/renderer/hooks/useSaveBlob.ts](src/renderer/hooks/useSaveBlob.ts)
- [src/renderer/modals/SessionSettings.tsx](src/renderer/modals/SessionSettings.tsx)
- [src/renderer/routes/about.tsx](src/renderer/routes/about.tsx)
- [src/renderer/routes/guide/index.tsx](src/renderer/routes/guide/index.tsx)
- [src/renderer/routes/index.tsx](src/renderer/routes/index.tsx)
- [src/renderer/routes/session/$sessionId.tsx](src/renderer/routes/session/$sessionId.tsx)
- [src/renderer/routes/settings/chat.tsx](src/renderer/routes/settings/chat.tsx)
- [src/renderer/routes/settings/route.tsx](src/renderer/routes/settings/route.tsx)
- [src/renderer/routes/task/$taskId.tsx](src/renderer/routes/task/$taskId.tsx)
- [src/renderer/stores/onboardingStore.ts](src/renderer/stores/onboardingStore.ts)
- [src/renderer/utils/feature-flags.ts](src/renderer/utils/feature-flags.ts)

</details>



This tutorial walks through using Chatbox for the first time after installation and basic configuration. You will learn how to navigate the interface, create your first conversation, send messages, and manage your chat sessions.

---

## Opening Chatbox for the First Time

When you first launch Chatbox, the application initializes the environment and presents the home screen. The application automatically loads your previous state using **Jotai** atoms and **Zustand** stores:

- **Sidebar visibility**: Managed via the `useUIStore` hook [src/renderer/Sidebar.tsx:41-45]().
- **Last active session**: Resolved through the router state and `useSession` hook [src/renderer/routes/session/$sessionId.tsx:27-29]().
- **Default model settings**: Retrieved from `lastUsedModelStore` and synchronized when a session is loaded [src/renderer/routes/session/$sessionId.tsx:30-31](), [src/renderer/routes/session/$sessionId.tsx:52-67]().

---

## Understanding the Main Interface

The Chatbox interface is a multi-pane layout designed for efficient conversation management, utilizing a responsive design that adapts to screen size [src/renderer/Sidebar.tsx:51]().

### Main Interface Components

```mermaid
graph TB
    subgraph MainWindow["Main Window (App Layout)"]
        subgraph SidebarContainer["Sidebar (src/renderer/Sidebar.tsx)"]
            Logo["Logo & Brand"]
            NewChatBtn["'New Chat' Button"]
            SessionList["SessionList (src/renderer/components/session/SessionList.tsx)"]
            NavMenu["Nav: Settings, About"]
        end
        
        subgraph MainContent["Main Content Area"]
            IndexPage["Index (src/renderer/routes/index.tsx)"]
            SessionPage["Session (src/renderer/routes/session/$sessionId.tsx)"]
            Header["Header (src/renderer/layout/Header.tsx)"]
            MessageList["MessageList (src/renderer/components/chat/MessageList.tsx)"]
            InputBox["InputBox (src/renderer/components/InputBox/InputBox.tsx)"]
        end
    end
    
    NewChatBtn -->|Trigger| NavigateHome["Navigate to '/' (src/renderer/Sidebar.tsx:59)"]
    SessionList -->|Select Session| NavigateSession["Navigate to '/session/$sessionId'"]
    InputBox -->|onSubmit| SubmitAction["submitNewUserMessage (src/renderer/stores/sessionActions.ts)"]
    SubmitAction --> MessageList
```

**Sources:** [src/renderer/Sidebar.tsx:36-180](), [src/renderer/routes/index.tsx:46-64](), [src/renderer/routes/session/$sessionId.tsx:169-192]()

### Component Breakdown

| Component | Location | Technical Role |
|-----------|----------|----------------|
| `Sidebar` | Left panel | Manages navigation, resizing, and session switching [src/renderer/Sidebar.tsx:121-145](). |
| `MessageList` | Center area | Renders the message history for the current session [src/renderer/routes/session/$sessionId.tsx:174](). |
| `InputBox` | Bottom | Handles message composition, model selection, and thread control [src/renderer/routes/session/$sessionId.tsx:178-191](). |
| `Header` | Top | Displays session metadata and context [src/renderer/routes/session/$sessionId.tsx:171](). |

---

## Creating Your First Conversation

### Starting from the Home Screen
When you are on the root route (`/`), Chatbox initializes a temporary session state.

1. **Initialization**: The `Index` component prepares a session with `id: 'new'` using `initEmptyChatSession()` [src/renderer/routes/index.tsx:61-64]().
2. **Copilot Selection**: Selecting a Copilot updates the session's metadata, including `copilotId`, `assistantAvatarKey`, and system prompt [src/renderer/routes/index.tsx:88-116]().
3. **Submission**: Upon clicking send in the `InputBox`, `handleSubmit` is triggered [src/renderer/routes/index.tsx:154-155]().
4. **Persistence**: The system calls `createSessionStore` to generate a permanent record in the local database [src/renderer/routes/index.tsx:156-165]().
5. **Navigation**: The router redirects the UI to the newly created session route `/session/$sessionId` [src/renderer/routes/index.tsx:180-185]().

**Sources:** [src/renderer/routes/index.tsx:61-185](), [src/renderer/stores/chatStore.ts]()

---

## Sending Your First Message

The `InputBox` is the primary interface for user interaction, supporting text and model selection.

### Message Submission Logic

```mermaid
graph LR
    subgraph UI["UI Interaction"]
        UserIn["User Input"]
        SendClick["Click Send"]
    end

    subgraph Logic["InputBox.tsx / Session Route"]
        BuildMsg["Construct Message Object"]
        Submit["submitNewUserMessage() (src/renderer/stores/sessionActions.ts)"]
    end

    subgraph Store["State Persistence"]
        ChatStore["updateSessionStore()"]
        LastModel["update lastUsedModelStore"]
    end

    UserIn --> SendClick
    SendClick --> BuildMsg
    BuildMsg --> Submit
    Submit --> ChatStore
    Submit --> LastModel
```

**Sources:** [src/renderer/routes/session/$sessionId.tsx:106-136](), [src/renderer/stores/sessionActions.ts]()

### Input Capabilities
- **Model Selection**: Choose the provider and model via `onSelectModel`, which updates the current session settings [src/renderer/routes/session/$sessionId.tsx:69-83]().
- **Session Settings**: Access specific parameters (temperature, max context) via `NiceModal.show('session-settings')` [src/renderer/routes/session/$sessionId.tsx:138-147]().
- **Thread Management**: Start a new thread or rollback via `onStartNewThread` and `onRollbackThread` [src/renderer/routes/session/$sessionId.tsx:85-104]().

---

## Working with Messages

Once a message is sent, it is rendered in the `MessageList`.

### Message Interaction
- **Scrolling**: The interface automatically scrolls to the bottom on session load [src/renderer/routes/session/$sessionId.tsx:45-49]().
- **Stop Generating**: If a response is in progress, the `onStopGenerating` callback invokes the message's `cancel()` function and updates the state [src/renderer/routes/session/$sessionId.tsx:148-157]().
- **Thread History**: A `ThreadHistoryDrawer` allows navigation through previous conversation branches [src/renderer/routes/session/$sessionId.tsx:192]().

**Sources:** [src/renderer/routes/session/$sessionId.tsx:148-192](), [src/renderer/components/chat/MessageList.tsx]()

---

## Managing Conversations

The Sidebar's `SessionList` provides the management interface for all active conversations.

### Session Actions
- **Switching**: Clicking a session item in the `Sidebar` triggers a route change.
- **Model Persistence**: When a session is active, its specific `provider` and `modelId` are saved to the `lastUsedModelStore` to be used as defaults for future sessions [src/renderer/routes/session/$sessionId.tsx:52-67]().
- **Error Handling**: If a session ID in the URL is invalid, the UI displays a "Conversation not found" error with a recovery path to the homepage [src/renderer/routes/session/$sessionId.tsx:195-202]().
- **Resizing**: The sidebar width can be adjusted by dragging, with values persisted via `setSidebarWidth` [src/renderer/Sidebar.tsx:85-118]().

**Sources:** [src/renderer/Sidebar.tsx:85-118](), [src/renderer/routes/session/$sessionId.tsx:195-202]()

---

## Next Steps

After mastering the basics, explore the following technical areas:
- **Global Settings**: Configure avatars and default prompts in the Chat Settings page [src/renderer/routes/settings/chat.tsx:30-165]().
- **Provider Management**: Add new AI providers through the Provider Settings interface [src/renderer/components/settings/provider/ProviderList.tsx:122-135]().
- **About & Updates**: Check the current version and update status in the About page [src/renderer/routes/about.tsx:53-71]().

**Sources:** [src/renderer/routes/settings/chat.tsx:30-165](), [src/renderer/components/settings/provider/ProviderList.tsx:122-135](), [src/renderer/routes/about.tsx:53-71]()

---

# Page: FAQ

# FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/FAQ-CN.md](doc/FAQ-CN.md)
- [doc/FAQ.md](doc/FAQ.md)
- [doc/README-CN.md](doc/README-CN.md)
- [doc/statics/android.png](doc/statics/android.png)
- [doc/statics/app_store.webp](doc/statics/app_store.webp)
- [doc/statics/demo.png](doc/statics/demo.png)
- [doc/statics/demo2.png](doc/statics/demo2.png)
- [doc/statics/demo3.gif](doc/statics/demo3.gif)
- [doc/statics/demo_desktop_1.jpg](doc/statics/demo_desktop_1.jpg)
- [src/renderer/components/chat/MessageErrTips.tsx](src/renderer/components/chat/MessageErrTips.tsx)
- [src/shared/models/errors.ts](src/shared/models/errors.ts)

</details>



This page addresses common technical questions and troubleshooting scenarios for Chatbox users and developers. It covers connectivity, provider integration, and platform-specific capabilities.

## General Questions

### What platforms does Chatbox support?

Chatbox is a cross-platform application supporting Desktop (Electron), Mobile (Capacitor), and Web. Feature availability varies by platform due to architectural constraints.

| Platform | Distribution | Architecture | Key Limitations |
|----------|-------------|--------------|-----------------|
| **Windows** | Setup.exe | Electron (x64) | None |
| **macOS** | .dmg / Intel & Apple Silicon | Electron | None |
| **Linux** | AppImage | Electron (x64) | Requires AppImage support |
| **iOS** | App Store | Capacitor | No Local Models, No MCP, No Web Search |
| **Android** | Google Play / APK | Capacitor | No Local Models, No MCP, No Web Search |
| **Web** | chatboxai.app | Browser | No Local Models, No MCP, No Web Search |

Sources: [doc/README-CN.md:12-70](), [doc/README-CN.md:153-161]()

### Where is my data stored?

Chatbox follows a "Local First" philosophy. All conversation history, settings, and API keys are stored on the user's device.

*   **Desktop (Electron):** Data is stored in the standard application data directory (e.g., `%APPDATA%\Chatbox` on Windows). It uses `libsql` (SQLite) for structured data.
*   **Mobile (Capacitor):** Uses native SQLite storage via Capacitor plugins.
*   **Web:** Uses IndexedDB via the browser's storage engine.

Sources: [doc/README-CN.md:113-114](), [doc/README-CN.md:156-157]()

## Connection and Network Issues

### Troubleshooting "Failed to fetch" Errors

The `Failed to fetch` error (Error Code 1001) occurs when the renderer process cannot reach the configured AI Provider endpoint.

**Common Technical Causes:**
1.  **CORS/Network Restrictions:** The browser or Electron environment is blocked from accessing the `API HOST`.
2.  **Incorrect API Host:** The `API Host` field in settings does not match the provider's expected endpoint (e.g., missing `https://` or incorrect path). By default, Chatbox uses `https://api.openai.com` [doc/FAQ.md:15]().
3.  **Proxy Interference:** System-level proxies may intercept requests incorrectly.

**Internal Request Flow:**
```mermaid
graph TD
    subgraph "Renderer_Process"
        UI["MessageErrTips.tsx"] --> Stream["AISDKModel.streamText()"]
        Stream --> Provider["AbstractAISDKModel Implementation"]
    end
    
    subgraph "Network_Layer"
        Provider --> Fetch["fetch()_API"]
    end
    
    subgraph "External_Service"
        Fetch -- "POST /v1/chat/completions" --> API["AI_Provider_Endpoint"]
    end
    
    API -- "Network Error / Timeout" --> Fetch
    Fetch -- "Throws TypeError" --> UI
    UI -- "Displays Code 1001" --> User["User_Interface"]
```
Sources: [doc/FAQ.md:9-15](), [doc/FAQ-CN.md:9-15](), [src/renderer/components/chat/MessageErrTips.tsx:138-152]()

## API and Provider Issues

### Quota and Billing Errors (Error 1002)

If a request returns `insufficient_quota`, it is an upstream error from the AI provider (e.g., OpenAI). This typically means the API key's billing credits are exhausted or the free trial has expired [doc/FAQ.md:24-27]().

**Chatbox AI Service Specific Errors:**
The application defines specific error classes for the internal Chatbox AI service:
*   `token_quota_exhausted`: Monthly quota reached [src/shared/models/errors.ts:61-66]().
*   `license_upgrade_required`: Current license tier (e.g., Lite) does not support the selected model [src/shared/models/errors.ts:68-73]().
*   `expired_license`: Subscription has ended [src/shared/models/errors.ts:75-79]().

Sources: [doc/FAQ.md:17-29](), [src/shared/models/errors.ts:58-98]()

### Model Not Found / GPT-4 Access (Error 1003)

Error `model_not_found` occurs when the API key used does not have permission to access the requested model (e.g., attempting to use `gpt-4` with a Tier 0 OpenAI account) [doc/FAQ.md:38-41]().

Sources: [doc/FAQ.md:31-42](), [doc/FAQ-CN.md:31-42]()

## Local Model Integration

### Connecting to Ollama or LM Studio

Chatbox supports local LLMs via providers like **Ollama**. This is primarily a **Desktop** feature because it requires the application to bypass browser sandbox restrictions to connect to `localhost`.

**Local Model Architecture:**
```mermaid
graph LR
    subgraph "Chatbox_Desktop"
        direction TB
        Settings["ModelProviderEnum.OLLAMA"]
        Client["Chatbox_Renderer"]
    end

    subgraph "Local_Process"
        Ollama["Ollama_Server (Port 11434)"]
        LMStudio["LM_Studio_Server"]
    end

    Client -- "HTTP/JSON" --> Ollama
    Client -- "OpenAI_Compatible_API" --> LMStudio
    Settings -- "Set_API_HOST" --> Client
```

Sources: [doc/README-CN.md:126](), [src/shared/types/provider.ts:6]() (referenced via `ModelProviderEnum`)

## Error Handling Implementation

### HTTP Status Code Mapping

Chatbox maps standard HTTP status codes to user-friendly messages in the UI.

| Code | Internal I18n Key / Description |
| :--- | :--- |
| **401** | Unauthorized: Invalid API key or expired credentials [src/renderer/components/chat/MessageErrTips.tsx:40](). |
| **403** | Forbidden: Permission denied for the resource [src/renderer/components/chat/MessageErrTips.tsx:41](). |
| **429** | Too Many Requests: Rate limit exceeded [src/renderer/components/chat/MessageErrTips.tsx:43](). |
| **502/504** | Gateway Issues: Temporary upstream server problems [src/renderer/components/chat/MessageErrTips.tsx:45-47](). |

### Context Length Errors

The function `isContextLengthError` detects if the prompt is too long for the model's context window by scanning error strings for keywords like `context_length_exceeded`, `prompt is too long`, or `token limit` [src/renderer/components/chat/MessageErrTips.tsx:87-99]().

Sources: [src/renderer/components/chat/MessageErrTips.tsx:39-48](), [src/renderer/components/chat/MessageErrTips.tsx:87-99]()

## Feature Support Matrix

| Feature | Desktop | Mobile | Web | Implementation Note |
| :--- | :---: | :---: | :---: | :--- |
| **Image Generation** | ✓ | ✓ | ✓ | Uses DALL-E 3 [doc/README-CN.md:129-130]() |
| **Local Models** | ✓ | ✗ | ✗ | Requires localhost access [doc/README-CN.md:126]() |
| **Streaming** | ✓ | ✓ | ✓ | Real-time response processing [doc/README-CN.md:144-145]() |
| **File Handling** | ✓ | ✓ | ✓ | Supported types: txt, pdf, docx, etc. [src/shared/models/errors.ts:107-112]() |
| **OCR** | ✓ | ✓ | ✓ | Handled via `OCRError` class [src/shared/models/errors.ts:42-51]() |

Sources: [doc/README-CN.md:111-175](), [src/shared/models/errors.ts:107-112]()

---

# Page: Application Architecture

# Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.erb/scripts/patch-libsql.cjs](.erb/scripts/patch-libsql.cjs)
- [README.md](README.md)
- [assets/installer.nsh](assets/installer.nsh)
- [electron-builder.yml](electron-builder.yml)
- [electron.vite.config.ts](electron.vite.config.ts)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src/main/knowledge-base/index.ts](src/main/knowledge-base/index.ts)
- [src/main/main.ts](src/main/main.ts)
- [src/renderer/components/common/CompressionModal.tsx](src/renderer/components/common/CompressionModal.tsx)
- [src/renderer/index.html](src/renderer/index.html)
- [src/renderer/routes/settings/provider/chatbox-ai/-components/useLicenseActivation.ts](src/renderer/routes/settings/provider/chatbox-ai/-components/useLicenseActivation.ts)
- [src/renderer/stores/premiumActions.ts](src/renderer/stores/premiumActions.ts)
- [team-sharing/README-CN.md](team-sharing/README-CN.md)
- [team-sharing/README.md](team-sharing/README.md)

</details>



This page provides a comprehensive overview of Chatbox's technical architecture, including its process model, module organization, technology stack, and build system. It establishes the foundational concepts needed to understand the detailed subsystems documented in subsequent sections.

For specific architectural subsystems, see:
- Electron process structure and IPC: [Electron Application Structure](#3.1)
- Build and packaging details: [Build System and Packaging](#3.2)
- State management implementation: [State Management with Jotai](#3.3)
- Data persistence: [Data Storage and Migration](#3.4)
- Navigation system: [Routing and Navigation](#3.5)
- Platform adaptations: [Cross-Platform Abstractions](#3.6)

## Technology Stack

Chatbox is built on a modern web technology stack that enables cross-platform deployment while maintaining a native application experience.

| Layer | Technologies | Purpose |
|-------|-------------|---------|
| **Desktop Runtime** | Electron | Native desktop application framework providing system integration |
| **Mobile Runtime** | Capacitor 7.x | Cross-platform mobile app framework wrapping web code |
| **Web Runtime** | Static HTML/JS | Browser-based deployment without installation |
| **UI Framework** | React 18.x | Component-based user interface |
| **Build System** | Vite (electron-vite) | Fast bundling, type safety, and compilation |
| **State Management** | Jotai 2.x / Zustand | Atomic and store-based state management |
| **Routing** | TanStack Router 1.x | Type-safe routing with file-based conventions |
| **Styling** | Mantine 7.x, Material-UI 5.x | Component libraries and utility-first CSS |
| **Storage** | libsql (SQLite), electron-store | Structured data and configuration persistence |
| **AI Integration** | Vercel AI SDK, custom abstractions | Unified interface for multiple AI providers |

**Sources:** [package.json:1-163](), [electron.vite.config.ts:1-220]()

## Application Structure Overview

Chatbox follows a modular architecture organized by functional domains. The codebase separates concerns between the main process (Node.js environment), renderer process (browser environment), and shared code.

```mermaid
graph TB
    subgraph "Repository Root"
        PackageJSON["package.json<br/>Project configuration"]
        ViteConfig["electron.vite.config.ts<br/>Build pipeline config"]
        Assets["assets/<br/>Application icons & resources"]
    end
    
    subgraph "Source Code - src/"
        Main["src/main/<br/>Electron Main Process<br/>Node.js APIs"]
        Renderer["src/renderer/<br/>React Application<br/>Browser APIs"]
        Shared["src/shared/<br/>Type definitions<br/>Common utilities"]
        Preload["src/preload/<br/>IPC Bridge"]
    end
    
    subgraph "Build Configurations"
        BuilderConfig["electron-builder.yml<br/>Packaging config"]
        Capacitor["ios/, android/<br/>Mobile platform projects"]
    end
    
    subgraph "Output Artifacts"
        OutMain["release/app/dist/main/<br/>Compiled main process"]
        OutRenderer["release/app/dist/renderer/<br/>Compiled renderer"]
        Release["release/build/<br/>Packaged applications"]
    end
    
    PackageJSON --> Main
    PackageJSON --> Renderer
    Main --> OutMain
    Renderer --> OutRenderer
    OutMain --> Release
    OutRenderer --> Release
    OutRenderer --> Capacitor
    
    Main -.IPC.-> Renderer
```

**Directory Structure:**

| Directory | Purpose |
|-----------|---------|
| `src/main/` | Electron main process: system integration, IPC handlers, native APIs |
| `src/renderer/` | React application: UI components, state management, routing |
| `src/shared/` | Common type definitions and utilities shared between processes |
| `src/preload/` | Preload scripts for secure IPC communication |
| `assets/` | Application icons, images, and static resources |
| `release/` | Build output directory for packaged applications and installers |
| `team-sharing/` | Docker-based proxy server for team API key sharing |

**Sources:** [package.json:11-61](), [electron.vite.config.ts:139-209](), [electron-builder.yml:73-76](), [team-sharing/README.md:1-32]()

## Process Architecture

Chatbox uses Electron's multi-process architecture, which provides security and stability through process isolation.

```mermaid
graph TB
    subgraph "Main Process - Node.js Runtime"
        MainEntry["main.ts<br/>Application Lifecycle"]
        IPCHandlers["IPC Handlers<br/>ipcMain.handle()"]
        WindowMgmt["Window Management<br/>BrowserWindow"]
        SystemAPIs["System Integration<br/>Menu, Tray, Shortcuts"]
        StoreNode["store-node.ts<br/>Native Storage Access"]
        KBIndex["knowledge-base/index.ts<br/>RAG Initialization"]
        MCPIpc["mcp/ipc-stdio-transport.ts<br/>MCP Process Management"]
    end
    
    subgraph "Preload Bridge - Isolated Context"
        Preload["index.ts<br/>contextBridge.exposeInMainWorld"]
    end
    
    subgraph "Renderer Process - Chromium"
        ReactApp["React Application"]
        PlatformAdapter["platform/index.ts<br/>Platform Abstraction"]
        Stores["Jotai Atoms / Zustand<br/>State management"]
        Router["TanStack Router"]
    end
    
    MainEntry --> WindowMgmt
    MainEntry --> SystemAPIs
    MainEntry --> KBIndex
    WindowMgmt --> Preload
    
    IPCHandlers <-->|"contextBridge"| Preload
    StoreNode <--> IPCHandlers
    MCPIpc <--> IPCHandlers
    
    Preload <-->|"IPC invoke/on"| PlatformAdapter
    PlatformAdapter --> ReactApp
    ReactApp --> Stores
    ReactApp --> Router
```

### Main Process Responsibilities

The main process runs in Node.js and has full access to system APIs. It is responsible for:

- **Application Lifecycle:** Window creation, app-level event handling, and protocol registration (e.g., `chatbox://`) [src/main/main.ts:61-71, 242-243]().
- **System Integration:** Native menus, system tray icons [src/main/main.ts:157-186](), and global keyboard shortcuts like `quickToggle` [src/main/main.ts:134-149]().
- **Storage Operations:** Direct access to the local file system and secure configuration via `store-node.ts` [src/main/main.ts:29-37]().
- **Knowledge Base:** Initializing the RAG (Retrieval-Augmented Generation) system, database, and background workers [src/main/knowledge-base/index.ts:11-45]().
- **MCP Integration:** Managing communication with Model Context Protocol servers via stdio transport [src/main/main.ts:26-26]().

### Renderer Process Responsibilities

The renderer process runs in Chromium and is sandboxed. It handles:

- **User Interface:** React component tree, including the chat interface, settings, and model configurations.
- **State Management:** Using Jotai atoms for reactive UI state and Zustand for global stores like `settingsStore` [src/renderer/stores/settingsStore.ts]().
- **Routing:** Type-safe navigation using TanStack Router with file-based routing [electron.vite.config.ts:205-210]().
- **Platform Abstraction:** Using a platform adapter pattern to bridge the gap between the web app and Electron's main process or mobile APIs [src/renderer/platform/index.ts]().

**Sources:** [src/main/main.ts:1-243](), [src/main/knowledge-base/index.ts:1-64](), [electron.vite.config.ts:104-216]()

## IPC Communication Pattern

Inter-Process Communication (IPC) follows a request-response pattern. The main process exposes functionality that the renderer invokes via the preload bridge.

| Handler / Utility | Purpose | Source |
|-------------------|---------|--------|
| `getSettings` | Retrieve global application settings from `electron-store` | [src/main/main.ts:32-32]() |
| `setStoreBlob` | Save binary data (images, attachments) to local storage | [src/main/main.ts:35-35]() |
| `mcpIpc` | Transport layer for Model Context Protocol communication | [src/main/main.ts:26-26]() |
| `globalShortcut` | Register system-wide hotkeys for showing/hiding the app | [src/main/main.ts:142-145]() |

**Sources:** [src/main/main.ts:26-37, 134-153]()

## Data Management and Storage

Chatbox employs a tiered storage strategy to handle configuration, conversation history, and large binary blobs.

| Tier | Technology | Purpose | Implementation |
|------|------------|---------|----------------|
| **Metadata/Settings** | `electron-store` | Global app settings, API keys, license info | [src/main/main.ts:36-37]() |
| **Conversations** | `libsql` (SQLite) | Message history, threads, and RAG vector data | [src/main/knowledge-base/index.ts:21-22]() |
| **Blobs/Files** | File System / `getStoreBlob` | Images, PDFs, and other file attachments | [src/main/main.ts:33-35]() |
| **UI State** | Jotai Atoms | Runtime state, transient UI toggles | [src/renderer/stores/atoms.ts]() |

**Sources:** [src/main/main.ts:29-37](), [src/main/knowledge-base/index.ts:21-22](), [electron-builder.yml:4-6]()

## Build Targets and Platform Variants

Chatbox compiles to multiple platform targets from a single codebase using `electron-vite` and environment variables.

```mermaid
graph LR
    Source["Source Code<br/>src/"]
    
    subgraph "Build Configurations"
        ViteMain["Vite Main<br/>target: node"]
        ViteRenderer["Vite Renderer<br/>target: es2020"]
    end
    
    subgraph "Desktop Builds"
        ElectronWin["Windows<br/>Setup.exe (nsis)"]
        ElectronMac["macOS<br/>.dmg / .app"]
        ElectronLinux["Linux<br/>AppImage / .deb"]
    end
    
    subgraph "Mobile & Web"
        iOS["iOS<br/>Capacitor"]
        Android["Android<br/>Capacitor"]
        WebApp["Web Version<br/>Static SPA"]
    end
    
    Source --> ViteMain
    Source --> ViteRenderer
    
    ViteMain --> ElectronWin
    ViteMain --> ElectronMac
    ViteMain --> ElectronLinux
    
    ViteRenderer -->|"CHATBOX_BUILD_PLATFORM=ios"| iOS
    ViteRenderer -->|"CHATBOX_BUILD_PLATFORM=android"| Android
    ViteRenderer -->|"CHATBOX_BUILD_PLATFORM=web"| WebApp
```

### Platform-Specific Logic
The build system uses environment variables like `CHATBOX_BUILD_PLATFORM` and `CHATBOX_BUILD_TARGET` to inject platform-specific code and configurations [electron.vite.config.ts:106-108, 164-165](). For instance, desktop builds include specific viewport settings to avoid Chromium's Virtual Keyboard API issues on macOS [electron.vite.config.ts:65-75]().

**Sources:** [package.json:12-61](), [electron.vite.config.ts:65-109](), [electron-builder.yml:20-72]()

## Key Architectural Patterns

### Atomic and Store-based State
State is managed using a combination of Jotai for atomic UI state and Zustand for complex stores like `settingsStore`. This allows components to reactively subscribe to specific configuration changes, such as license validation status [src/renderer/stores/premiumActions.ts:11-21]().

### License and Premium Integration
Chatbox includes a license validation system (`activate`, `deactivate`, `validateLicense`) that enables premium features like built-in MCP servers and Chatbox AI cloud services [src/renderer/stores/premiumActions.ts:19-190]().

### Team Sharing Proxy
For enterprise or team environments, Chatbox supports a Docker-based proxy server (`chatbox-team`) that allows sharing a single OpenAI API key across multiple users without exposing the key to the client [team-sharing/README.md:1-32]().

**Sources:** [src/renderer/stores/premiumActions.ts:19-190](), [team-sharing/README.md:22-32]()

---

# Page: Electron Application Structure

# Electron Application Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.erb/configs/webpack.config.renderer.dev.dll.ts](.erb/configs/webpack.config.renderer.dev.dll.ts)
- [.erb/scripts/patch-libsql.cjs](.erb/scripts/patch-libsql.cjs)
- [assets/installer.nsh](assets/installer.nsh)
- [electron-builder.yml](electron-builder.yml)
- [src/main/adapters/index.ts](src/main/adapters/index.ts)
- [src/main/knowledge-base/index.ts](src/main/knowledge-base/index.ts)
- [src/main/main.ts](src/main/main.ts)
- [src/renderer/adapters/index.ts](src/renderer/adapters/index.ts)
- [src/renderer/hooks/useShortcut.tsx](src/renderer/hooks/useShortcut.tsx)
- [src/renderer/native/stream-http.ts](src/renderer/native/stream-http.ts)
- [src/renderer/platform/desktop_platform.ts](src/renderer/platform/desktop_platform.ts)
- [src/renderer/platform/interfaces.ts](src/renderer/platform/interfaces.ts)
- [src/renderer/platform/storages.ts](src/renderer/platform/storages.ts)
- [src/renderer/platform/web_platform.ts](src/renderer/platform/web_platform.ts)
- [src/renderer/utils/mobile-request.ts](src/renderer/utils/mobile-request.ts)
- [src/renderer/utils/request.ts](src/renderer/utils/request.ts)
- [src/shared/electron-types.ts](src/shared/electron-types.ts)
- [src/shared/models/utils/fetch-proxy.ts](src/shared/models/utils/fetch-proxy.ts)
- [src/shared/types/adapters.ts](src/shared/types/adapters.ts)
- [src/shared/utils/index.ts](src/shared/utils/index.ts)

</details>



This document provides a comprehensive technical overview of Chatbox's Electron application architecture, covering the main process, renderer process, preload bridge, and IPC communication patterns. Chatbox uses Electron to provide a native desktop experience while leveraging a React-based frontend.

## Process Architecture Overview

Chatbox follows the standard Electron multi-process architecture. The **Main Process** handles system-level operations (file system, window management, native menus), while the **Renderer Process** runs the React UI. A **Preload Script** acts as a secure bridge between them.

### High-Level Architecture Diagram

```mermaid
graph TB
    subgraph "Electron Application"
        MainProcess["Main Process<br/>(src/main/main.ts)"]
        RendererProcess["Renderer Process<br/>(src/renderer/index.tsx)"]
        PreloadScript["Preload Script<br/>(src/main/preload.ts)"]
        
        subgraph "Main Process Modules"
            WindowMgmt["Window Management<br/>(window_state.ts)"]
            IPCHandlers["IPC Handlers"]
            SystemTray["System Tray"]
            KnowledgeBase["Knowledge Base<br/>(src/main/knowledge-base/index.ts)"]
            StoreNode["Store Node<br/>(src/main/store-node.ts)"]
            MCPTransport["MCP Transport<br/>(mcp/ipc-stdio-transport.ts)"]
        end
        
        subgraph "Renderer Process (Code Entity Space)"
            DesktopPlatform["DesktopPlatform Class<br/>(renderer/platform/desktop_platform.ts)"]
            ReactApp["React UI Components"]
            JotaiState["Jotai Atoms"]
            TanStackRouter["TanStack Router"]
        end
    end
    
    MainProcess <-->|"IPC (Invoke/Handle)"| PreloadScript
    PreloadScript <-->|"Context Bridge"| RendererProcess
    
    RendererProcess --> DesktopPlatform
    DesktopPlatform -->|"calls window.electronAPI"| PreloadScript
```

Sources: [src/main/main.ts:1-12](), [src/renderer/platform/desktop_platform.ts:21-32](), [src/shared/electron-types.ts:1-10]()

## Main Process

The main process is the entry point of the application. It is responsible for lifecycle management, window creation, and native system integration.

### Core Initialization
The application initializes several key subsystems during bootstrap, including the Knowledge Base and global shortcuts.

- **Knowledge Base**: Initialized via `knowledgeBaseInitPromise` which calls `getInitPromise()` from the KB module [src/main/main.ts:40-44](). This sets up the SQLite database, vector store, and background file processing workers [src/main/knowledge-base/index.ts:11-28]().
- **Window Creation**: The `createWindow` function configures the `BrowserWindow` with `webPreferences`, including the path to the preload script [src/main/main.ts:242-245]().
- **Protocol Registration**: Registers `chatbox://` (or `chatbox-dev://` in development) to handle deep links [src/main/main.ts:61-71]().

### Native Integration Modules
- **System Tray**: Created via `createTray()`, providing a context menu for showing/hiding the app or exiting [src/main/main.ts:157-186]().
- **Global Shortcuts**: Manages the "Quick Toggle" shortcut. It normalizes renderer-format shortcuts (e.g., `mod+j`) to Electron `Accelerator` format (e.g., `CommandOrControl+j`) [src/main/main.ts:85-149]().
- **Store Node**: Provides a persistent key-value store and blob storage (files/images) on the local disk [src/main/main.ts:29-37]().

Sources: [src/main/main.ts:40-71](), [src/main/main.ts:157-186](), [src/main/knowledge-base/index.ts:11-28]()

## Preload Bridge

The preload script is the only place where the renderer process can access Electron's `ipcRenderer`. It uses `contextBridge` to expose a limited, secure API to the global `window` object, defined by the `ElectronIPC` interface.

### Exposed API Surface
The bridge exposes `window.electronAPI`, which includes:
- **`invoke`**: A generic wrapper for `ipcRenderer.invoke` to call main-process handlers [src/shared/electron-types.ts:2-2]().
- **Event Listeners**: Methods like `onSystemThemeChange`, `onWindowShow`, and `onNavigate` allow the main process to push events to the renderer [src/shared/electron-types.ts:3-9]().

Sources: [src/shared/electron-types.ts:1-10](), [src/renderer/platform/desktop_platform.ts:29-32]()

## Renderer Process & IPC Patterns

The renderer process uses the `DesktopPlatform` class to abstract Electron-specific logic. This allows the rest of the React application to interact with native features through a common `Platform` interface.

### DesktopPlatform Implementation
The `DesktopPlatform` class holds a reference to the `ipc` object provided by the preload bridge and maps UI requests to IPC calls [src/renderer/platform/desktop_platform.ts:21-32]().

### IPC Communication Flow Diagram

```mermaid
sequenceDiagram
    participant UI as "React UI / Jotai Store"
    participant DP as "DesktopPlatform (desktop_platform.ts)"
    participant PL as "Preload Bridge (window.electronAPI)"
    participant MN as "Main Process (ipcMain)"

    UI->>DP: getSettings()
    DP->>PL: ipc.invoke('getSettings')
    PL->>MN: ipcMain.handle('getSettings')
    MN-->>PL: return Settings Object
    PL-->>DP: return Promise<Settings>
    DP-->>UI: return Settings
```

### Common Communication Patterns
1. **Data Persistence**: The renderer distinguishes between UI state (stored in `IndexedDB` via `localforage`) and core application data like `configs` and `settings`. Core data is synchronized with the Main process to be stored in the file system [src/renderer/platform/desktop_platform.ts:103-117]().
2. **Shortcuts**: The renderer handles local keyboard shortcuts via `useShortcut` [src/renderer/hooks/useShortcut.tsx:13-36](). Global shortcuts are registered in the Main process but can be configured from the UI via `ensureShortcutConfig` [src/renderer/platform/desktop_platform.ts:82-84]().
3. **Storage Blobs**: Large data like images or file contents are handled via `getStoreBlob` and `setStoreBlob` IPC calls to avoid blocking the main configuration store [src/renderer/platform/desktop_platform.ts:164-175]().

Sources: [src/renderer/platform/desktop_platform.ts:103-117](), [src/renderer/platform/desktop_platform.ts:164-175](), [src/renderer/hooks/useShortcut.tsx:13-36]()

## Build & Packaging Integration

The Electron application structure is finalized during the build process defined in `electron-builder.yml`.

| Feature | Implementation |
| :--- | :--- |
| **ASAR Packing** | Enabled, but unpacks native modules like `libsql` and `.node`/`.dll` files for compatibility [electron-builder.yml:3-6](). |
| **Extra Resources** | Assets and binaries in the `./assets/**` folder are bundled as `extraResources` [electron-builder.yml:78-79](). |
| **Platform Targets** | Supports `dmg` for macOS (arm64/x64), `nsis` for Windows, and `AppImage`/`deb` for Linux [electron-builder.yml:20-71](). |
| **Native Patching** | A post-pack script `patch-libsql.cjs` is used to ensure the `libsql` (SQLite) native modules work correctly across different architectures [electron-builder.yml:15](), [.erb/scripts/patch-libsql.cjs:1-105](). |

Sources: [electron-builder.yml:1-87](), [.erb/scripts/patch-libsql.cjs:1-128]()

---

# Page: Build System and Packaging

# Build System and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.erb/configs/webpack.config.renderer.dev.ts](.erb/configs/webpack.config.renderer.dev.ts)
- [.erb/configs/webpack.config.renderer.prod.ts](.erb/configs/webpack.config.renderer.prod.ts)
- [.erb/scripts/check-native-dep.cjs](.erb/scripts/check-native-dep.cjs)
- [.erb/scripts/check-native-dep.js](.erb/scripts/check-native-dep.js)
- [.erb/scripts/electron-rebuild.cjs](.erb/scripts/electron-rebuild.cjs)
- [.erb/scripts/link-modules.cjs](.erb/scripts/link-modules.cjs)
- [.erb/scripts/postinstall.cjs](.erb/scripts/postinstall.cjs)
- [.npmrc](.npmrc)
- [electron.vite.config.ts](electron.vite.config.ts)
- [patches/libsql@0.5.22.patch](patches/libsql@0.5.22.patch)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [src/renderer/components/InputBox/TokenCountMenu.tsx](src/renderer/components/InputBox/TokenCountMenu.tsx)
- [src/renderer/components/common/CompressionModal.tsx](src/renderer/components/common/CompressionModal.tsx)
- [src/renderer/hooks/useNeedRoomForWinControls.ts](src/renderer/hooks/useNeedRoomForWinControls.ts)
- [src/renderer/index.ejs](src/renderer/index.ejs)
- [src/renderer/index.html](src/renderer/index.html)
- [src/renderer/routes/settings/provider/chatbox-ai/-components/useLicenseActivation.ts](src/renderer/routes/settings/provider/chatbox-ai/-components/useLicenseActivation.ts)
- [src/renderer/stores/premiumActions.ts](src/renderer/stores/premiumActions.ts)

</details>



## Purpose and Scope

This document defines the build pipeline and packaging infrastructure for Chatbox. It details the configuration of `electron-vite` for desktop builds, the legacy Webpack setup for specific production renderer builds, and the multi-platform strategy covering Desktop (Electron), Web, and Mobile (Capacitor). It also explains the specialized handling of native dependencies and environment-based build injections.

## Build System Overview

Chatbox primarily utilizes `electron-vite` to orchestrate the build processes for the Main, Preload, and Renderer processes. The system is designed to support multiple targets from a single codebase by using environment variables to toggle platform-specific features and optimizations.

### Key Technologies and Requirements

| Technology | Role | Configuration File |
|------------|------|--------------------|
| **pnpm** | Package Manager (Hoisted linker) | `.npmrc` |
| **electron-vite** | Unified Build Tool for Electron | `electron.vite.config.ts` |
| **Vite** | Module Bundling (Modern) | `electron.vite.config.ts` |
| **Webpack** | Module Bundling (Legacy/Renderer Prod) | `.erb/configs/webpack.config.renderer.prod.ts` |
| **electron-builder** | Desktop Packaging | `package.json` |
| **TanStack Router** | File-based Routing Plugin | `electron.vite.config.ts` |

The project enforces a flat `node_modules` structure via `node-linker=hoisted` in `.npmrc` to ensure Electron compatibility with native modules [/.npmrc:1-2]().

**Sources:** [/.npmrc:1-2](), [/electron.vite.config.ts:1-8](), [/.erb/configs/webpack.config.renderer.prod.ts:5-18]()

## Build Pipeline Architecture

The build system handles three distinct processes for Electron, while also providing paths for Web and Mobile.

### Process Coordination Diagram

```mermaid
graph TD
    subgraph "Source Layer"
        SRC_MAIN["src/main/main.ts"]
        SRC_PRE["src/preload/index.ts"]
        SRC_REND["src/renderer/index.tsx"]
        SRC_SHR["src/shared/*"]
    end

    subgraph "Build Engine: electron-vite"
        VITE_MAIN["Main Process (Rollup)"]
        VITE_PRE["Preload (Rollup)"]
        VITE_REND["Renderer (Vite/React)"]
    end

    subgraph "Output Artifacts"
        DIST_MAIN["release/app/dist/main/main.js"]
        DIST_PRE["release/app/dist/preload/index.js"]
        DIST_REND["release/app/dist/renderer/index.html"]
    end

    SRC_MAIN --> VITE_MAIN
    SRC_PRE --> VITE_PRE
    SRC_REND --> VITE_REND
    SRC_SHR --> VITE_MAIN
    SRC_SHR --> VITE_REND

    VITE_MAIN --> DIST_MAIN
    VITE_PRE --> DIST_PRE
    VITE_REND --> DIST_REND

    subgraph "Packaging"
        EB["electron-builder"]
        CAP["Capacitor CLI"]
        DIST_MAIN & DIST_PRE & DIST_REND --> EB
        DIST_REND --> CAP
    end
```

**Sources:** [/electron.vite.config.ts:104-111](), [/electron.vite.config.ts:139-143](), [/electron.vite.config.ts:173-185]()

## Vite and Webpack Configurations

Chatbox maintains two build configurations for the renderer to support different environments and legacy requirements.

### Modern Config: `electron.vite.config.ts`
This configuration manages the development environment and modern production builds. It includes several custom plugins for HTML manipulation:
- **`injectBaseTag`**: Ensures `<base href="/">` is present for SPA routing in web builds [/electron.vite.config.ts:13-26]().
- **`injectViewportContent`**: Adjusts the `viewport` meta tag. Desktop builds omit `height=device-height` to prevent Chromium's Virtual Keyboard API issues on macOS [/electron.vite.config.ts:65-75]().
- **`dvhToVh`**: A CSS transformer that converts `dvh` units to `vh` for broader compatibility [/electron.vite.config.ts:81-94]().

### Production Config: `webpack.config.renderer.prod.ts`
For specific production renderer builds, Chatbox uses a Webpack-based pipeline that includes:
- **`TanStackRouterWebpack`**: For route generation [/erb/configs/webpack.config.renderer.prod.ts:137-142]().
- **`SentryWebpackPlugin`**: For uploading source maps to Sentry [/erb/configs/webpack.config.renderer.prod.ts:192-201]().
- **CSS Modules**: Enabled for `.module.s?(c|a)ss` files [/erb/configs/webpack.config.renderer.prod.ts:50-66]().

**Sources:** [/electron.vite.config.ts:104-213](), [/.erb/configs/webpack.config.renderer.prod.ts:31-203]()

## Native Dependency Management

Native dependencies (C++ addons like SQLite) require special handling because they cannot be bundled by standard web bundlers and must be compiled for the target Electron version.

### Validation Logic
The build system includes a check script, `.erb/scripts/check-native-dep.js`, which prevents native modules from being installed in the root `package.json`.
1. It scans `node_modules` for `.node` files or `binding.gyp` [/.erb/scripts/check-native-dep.js:87-97]().
2. It excludes known safe packages like `@libsql/client` or `officeparser` [/.erb/scripts/check-native-dep.js:73-81]().
3. If a native dependency is found in the root, it forces the developer to move it to `./release/app/package.json` [/.erb/scripts/check-native-dep.js:126-143]().

### Native Dependency Flow

```mermaid
graph LR
    subgraph "Development"
        ROOT_DEP["Root package.json"]
        REL_DEP["release/app/package.json"]
    end

    subgraph "Validation: check-native-dep.js"
        SCAN["findNodeFiles()"]
        BIND["binding.gyp check"]
    end

    subgraph "Compilation"
        REBUILD["electron-rebuild"]
    end

    ROOT_DEP -- "Invalid for Native" --> SCAN
    REL_DEP -- "Correct for Native" --> BIND
    BIND --> REBUILD
    REBUILD --> "Native Artifacts (.node)"
```

**Sources:** [/.erb/scripts/check-native-dep.js:7-27](), [/.erb/scripts/check-native-dep.js:87-100](), [/.erb/scripts/check-native-dep.js:126-143]()

## Platform-Specific Injections

The build system uses `DefinePlugin` (Webpack) and `define` (Vite) to inject compile-time constants that the application uses to adapt its behavior.

| Variable | Usage | Source |
|----------|-------|--------|
| `CHATBOX_BUILD_PLATFORM` | Distinguishes between `web`, `ios`, `android`, and desktop | [/electron.vite.config.ts:106]() |
| `CHATBOX_BUILD_TARGET` | Identifies `mobile_app` for Capacitor specific logic | [/electron.vite.config.ts:107]() |
| `process.type` | Set to `"browser"` (Main) or `"renderer"` | [/electron.vite.config.ts:162](), [/.erb/configs/webpack.config.renderer.prod.ts:170]() |
| `window.chatbox_release_date` | Injected into HTML for version display in web builds | [/electron.vite.config.ts:31-45]() |

**Sources:** [/electron.vite.config.ts:161-171](), [/.erb/configs/webpack.config.renderer.prod.ts:169-171]()

## Packaging and Distribution

### Desktop Packaging
Desktop apps are packaged using `electron-builder`. The build pipeline ensures that:
1. Production assets are minified using `TerserPlugin` and `CssMinimizerPlugin` [/.erb/configs/webpack.config.renderer.prod.ts:117-120]().
2. Sentry releases are synchronized using the version from `release/app/package.json` [/.erb/configs/webpack.config.renderer.prod.ts:22-29]().

### Web Deployment
For web builds, the system switches templates from `index.ejs` to `index.web.ejs` [/.erb/configs/webpack.config.renderer.prod.ts:157](). It also replaces the Plausible analytics domain from `app.chatboxai.app` to `web.chatboxai.app` via the `replacePlausibleDomain` plugin [/electron.vite.config.ts:50-57]().

**Sources:** [/.erb/configs/webpack.config.renderer.prod.ts:153-167](), [/electron.vite.config.ts:50-57](), [/electron.vite.config.ts:105-109]()

---

# Page: State Management with Jotai

# State Management with Jotai

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/store-node.ts](src/main/store-node.ts)
- [src/renderer/hooks/useScreenChange.ts](src/renderer/hooks/useScreenChange.ts)
- [src/renderer/packages/codeblock_state_recorder.ts](src/renderer/packages/codeblock_state_recorder.ts)
- [src/renderer/routes/__root.tsx](src/renderer/routes/__root.tsx)
- [src/renderer/storage/BaseStorage.ts](src/renderer/storage/BaseStorage.ts)
- [src/renderer/stores/atoms/settingsAtoms.ts](src/renderer/stores/atoms/settingsAtoms.ts)
- [src/renderer/stores/atoms/throttleWriteSessionAtom.ts](src/renderer/stores/atoms/throttleWriteSessionAtom.ts)
- [src/renderer/stores/atoms/uiAtoms.ts](src/renderer/stores/atoms/uiAtoms.ts)
- [src/renderer/stores/lastUsedModelStore.ts](src/renderer/stores/lastUsedModelStore.ts)
- [src/renderer/stores/safeStorage.ts](src/renderer/stores/safeStorage.ts)
- [src/renderer/stores/settingsStore.ts](src/renderer/stores/settingsStore.ts)
- [src/renderer/stores/uiStore.ts](src/renderer/stores/uiStore.ts)

</details>



This document explains the state management architecture of Chatbox, focusing on the use of Jotai for reactive atomic state, combined with specialized stores for persistence and complex UI logic.

## Core State Management Architecture

Chatbox primarily uses **Jotai** for reactive, atomic state management in the renderer process. This is complemented by **Zustand** for specific global stores (like UI and last-used models) and **TanStack Query** for asynchronous data synchronization and caching of persistent session data.

### State Entity Mapping

The following diagram bridges the natural language concepts of the application state to the specific code entities that manage them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Settings["Application Settings"]
        Sessions["Chat Conversations"]
        UIState["Volatile UI State"]
        LastModel["Last Used Model"]
    end

    subgraph "Code Entity Space (Jotai & Stores)"
        settingsAtom["settingsAtom<br/>(src/renderer/stores/atoms/settingsAtoms.ts)"]
        throttleWrite["throttleWriteSessionAtom<br/>(src/renderer/stores/atoms/throttleWriteSessionAtom.ts)"]
        uiStore["uiStore (Zustand)<br/>(src/renderer/stores/uiStore.ts)"]
        lastUsedModelStore["lastUsedModelStore (Zustand)<br/>(src/renderer/stores/lastUsedModelStore.ts)"]
    end

    Settings --> settingsAtom
    Sessions --> throttleWrite
    UIState --> uiStore
    LastModel --> lastUsedModelStore

    subgraph "Persistence Layer"
        BaseStorage["BaseStorage (Platform Adapter)"]
        LocalStorage["localStorage / safeStorage"]
    end

    settingsAtom -.-> BaseStorage
    throttleWrite -.-> BaseStorage
    uiStore -.-> LocalStorage
    lastUsedModelStore -.-> LocalStorage
```
Sources: [src/renderer/stores/atoms/settingsAtoms.ts:33-64](), [src/renderer/stores/atoms/throttleWriteSessionAtom.ts:74-91](), [src/renderer/stores/uiStore.ts:12-48](), [src/renderer/stores/lastUsedModelStore.ts:16-49]()

## Settings Management

Settings are managed via `settingsAtom`, which uses `atomWithStorage` to persist configuration directly to the underlying storage layer [src/renderer/stores/atoms/settingsAtoms.ts:17-32]().

### Granular Settings Access
Chatbox utilizes `jotai-optics` to create focused atoms for specific settings, preventing unnecessary re-renders of components that only need a subset of the configuration:
*   **UI Preferences**: `languageAtom`, `themeAtom`, `fontSizeAtom` [src/renderer/stores/atoms/settingsAtoms.ts:66-76]().
*   **Feature Toggles**: `showWordCountAtom`, `enableMarkdownRenderingAtom`, `autoGenerateTitleAtom` [src/renderer/stores/atoms/settingsAtoms.ts:67-84]().
*   **Platform Integration**: When `settingsAtom` is updated, it triggers side effects via `platform` abstractions, such as re-registering shortcuts, updating proxy configurations, or managing auto-launch [src/renderer/stores/atoms/settingsAtoms.ts:51-61]().

Sources: [src/renderer/stores/atoms/settingsAtoms.ts:43-87]()

## Session and Message State

Individual chat sessions are managed through a specialized Jotai implementation that balances UI responsiveness with persistence performance.

### Throttled Persistence Pattern
To handle high-frequency updates (such as during AI streaming), Chatbox implements a `WriteQueue` that batches session updates before writing to disk [src/renderer/stores/atoms/throttleWriteSessionAtom.ts:23-32]().

```mermaid
sequenceDiagram
    participant UI as React Component
    participant Atom as throttleWriteSessionAtom
    participant Queue as WriteQueue
    participant Cache as sessionAtomCache
    participant Storage as BaseStorage

    UI->>Atom: set(updatedSession)
    Atom->>Queue: push(sessionId, update)
    Atom->>Cache: set(update)
    Note right of Cache: UI updates immediately
    
    loop Every 2000ms
        Queue->>Storage: getItem(sessionId)
        Queue->>Queue: Apply batched updates
        Queue->>Storage: setItemNow(sessionId, final)
    end
```
Sources: [src/renderer/stores/atoms/throttleWriteSessionAtom.ts:23-66](), [src/renderer/stores/atoms/throttleWriteSessionAtom.ts:74-91]()

### Key Session Logic
*   **`createSessionAtom`**: Dynamically generates or retrieves an atom for a specific session ID, initializing it from storage on first access [src/renderer/stores/atoms/throttleWriteSessionAtom.ts:74-91]().
*   **`cleanupSessionAtomCache`**: Prevents memory leaks by removing atom references when a session is deleted [src/renderer/stores/atoms/throttleWriteSessionAtom.ts:97-100]().

## Volatile UI State (`uiStore`)

Non-persistent or frequently changing UI state is managed by a Zustand-based `uiStore` [src/renderer/stores/uiStore.ts:12-48]().

### UI State Responsibilities
*   **Toasts**: Managing the lifecycle of temporary notification messages using UUIDs [src/renderer/stores/uiStore.ts:50-62]().
*   **Layout**: Controlling sidebar visibility and custom width [src/renderer/stores/uiStore.ts:68-71](). Responsive behavior is handled via `useScreenChange` which syncs screen size to this store [src/renderer/hooks/useScreenChange.ts:6-12]().
*   **Scroll Management**: Holding `RefObject` references for the `Virtuoso` message list and tracking if the user is at the top or bottom of the conversation [src/renderer/stores/uiStore.ts:97-111]().
*   **Web Browsing Toggle**: Managing the state of web browsing per session, including a `currentWebBrowsingDisplay` cache to optimize keyboard shortcut responsiveness [src/renderer/stores/uiStore.ts:134-167]().

Sources: [src/renderer/stores/uiStore.ts:12-188](), [src/renderer/hooks/useScreenChange.ts:1-12]()

## Persistence Mechanism

Chatbox uses a `BaseStorage` class that abstracts platform-specific storage engines (Electron-store for desktop, localStorage for web/mobile) [src/renderer/storage/BaseStorage.ts:6-11]().

### Data Safety and Backups
On Desktop (Electron), the application implements a robust backup system in the main process:
*   **Auto-Backup**: Every 10 minutes, the `config.json` is backed up to the user data directory [src/main/store-node.ts:44-46]().
*   **Validation**: Before backup or on startup, the system parses the JSON to ensure validity. If corrupt, it attempts to restore from the most recent valid backup [src/main/store-node.ts:16-30]().
*   **Retention**: Keeps a rolling history of up to 50 backups, with logic to keep latest-per-hour for recent changes and latest-per-day for older history [src/main/store-node.ts:146-189]().

Sources: [src/renderer/storage/BaseStorage.ts:13-59](), [src/main/store-node.ts:10-103]()

---

# Page: Data Storage and Migration

# Data Storage and Migration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/storage.md](docs/storage.md)
- [src/main/file-parser.ts](src/main/file-parser.ts)
- [src/main/store-node.ts](src/main/store-node.ts)
- [src/main/util.ts](src/main/util.ts)
- [src/renderer/hooks/useVersion.ts](src/renderer/hooks/useVersion.ts)
- [src/renderer/index.tsx](src/renderer/index.tsx)
- [src/renderer/lib/utils.ts](src/renderer/lib/utils.ts)
- [src/renderer/packages/initial_data.ts](src/renderer/packages/initial_data.ts)
- [src/renderer/storage/BaseStorage.ts](src/renderer/storage/BaseStorage.ts)
- [src/renderer/storage/StoreStorage.test.ts](src/renderer/storage/StoreStorage.test.ts)
- [src/renderer/storage/StoreStorage.ts](src/renderer/storage/StoreStorage.ts)
- [src/renderer/stores/atoms/configAtoms.ts](src/renderer/stores/atoms/configAtoms.ts)
- [src/renderer/stores/atoms/utilAtoms.ts](src/renderer/stores/atoms/utilAtoms.ts)
- [src/renderer/stores/migration.test.ts](src/renderer/stores/migration.test.ts)
- [src/renderer/stores/migration.ts](src/renderer/stores/migration.ts)
- [src/renderer/stores/settingsStore.ts](src/renderer/stores/settingsStore.ts)

</details>



This page documents the Chatbox data storage architecture, the persistence layer, and the versioned migration system used to manage data structure evolution across application updates.

## Storage Architecture

Chatbox implements a unified storage interface that abstracts platform-specific persistence mechanisms. While the application logic interacts with a high-level API, the underlying data is stored using different technologies depending on the platform (Desktop, Mobile, or Web).

### Core Storage Components

The storage system is built around a singleton `storage` object that provides asynchronous access to key-value pairs and binary blobs. The `StoreStorage` class extends `BaseStorage` to provide debounced writes for performance optimization.

```mermaid
graph TB
    subgraph "Renderer Application Layer"
        "settingsStore.ts" -- "persist" --> "StoreStorage"
        "migration.ts" -- "migrate" --> "StoreStorage"
        "atoms" -- "atomWithStorage" --> "StoreStorage"
    end

    subgraph "Storage Interface [StoreStorage.ts]"
        "StoreStorage" -- "setItem(key, value)" --> "debounceQueue"
        "debounceQueue" -- "setItemNow()" --> "BaseStorage"
        "StoreStorage" -- "getItem(key)" --> "BaseStorage"
    end

    subgraph "Platform Abstraction [BaseStorage.ts]"
        "BaseStorage" -- "platform.getStoreValue()" --> "PlatformAdapter"
        "BaseStorage" -- "platform.setStoreValue()" --> "PlatformAdapter"
        "BaseStorage" -- "platform.setStoreBlob()" --> "PlatformAdapter"
    end

    subgraph "Native Persistence [Main Process / Web]"
        "Desktop (Electron)" -- "IPC" --> "store-node.ts (electron-store)"
        "Mobile (Capacitor)" -- "SQLite Plugin" --> "SQLite DB"
        "Web" -- "localforage" --> "IndexedDB"
    end
```
Sources: [src/renderer/storage/StoreStorage.ts:37-61](), [src/renderer/storage/BaseStorage.ts:6-35](), [src/renderer/storage/BaseStorage.ts:17-35](), [src/renderer/storage/BaseStorage.ts:37-59](), [src/main/store-node.ts:39-42]()

### Storage Key Management
The system uses the `StorageKey` enum for global configuration and `StorageKeyGenerator` for dynamic entity-based keys.

| Key / Generator | Purpose | Data Type |
|:---|:---|:---|
| `StorageKey.Settings` | Global app configuration | `Settings` object |
| `StorageKey.Configs` | Device-specific metadata (UUID) | `Config` object |
| `StorageKey.ConfigVersion` | Current data schema version | `number` |
| `StorageKey.ChatSessionsList` | List of active session IDs | `string[]` |
| `session(id)` | Individual conversation history | `Session` object |
| `file(sid, mid)` | Attachment metadata | `string` |
| `fileUniqKey(file)` | Deduplication key for files | `string` |

Sources: [src/renderer/storage/StoreStorage.ts:6-17](), [src/renderer/storage/StoreStorage.ts:19-35](), [src/renderer/storage/StoreStorage.test.ts:26-35]()

## Migration System

Chatbox employs a sequential migration system to ensure data consistency as the application evolves. The migration process is the first task executed during application startup in `index.tsx`.

### Migration Orchestration
The migration logic is defined in `migration.ts`. It compares the stored `configVersion` with the hardcoded `CurrentVersion` (currently 14) and executes a series of transformation functions.

```mermaid
sequenceDiagram
    participant I as index.tsx::initializeApp
    participant M as migration.ts::migrate
    participant S as StoreStorage

    I->>M: migrate()
    M->>M: migrateStorage() (Cross-backend)
    M->>S: getItem(StorageKey.ConfigVersion, 0)
    S-->>M: configVersion (e.g., 12)
    
    M->>M: migrateOnData(dataStore)
    Note over M: Target Version = 14
    
    loop version 12 to 14
        M->>M: migrate_12_to_13(dataStore)
        M->>S: setItem(ConfigVersion, 13)
        M->>M: migrate_13_to_14(dataStore)
        M->>S: setItem(ConfigVersion, 14)
    end
    
    M-->>I: migrate done
    I->>I: initSettingsStore()
```
Sources: [src/renderer/index.tsx:57-67](), [src/renderer/stores/migration.ts:40-51](), [src/renderer/stores/migration.ts:60](), [src/renderer/stores/migration.ts:179-215]()

### Storage Backend Evolution
Chatbox has transitioned through multiple storage backends. The `migrateStorage` function handles moving data between these backends (e.g., from `localStorage` to `SQLite` or `IndexedDB`).

*   **Desktop:** Historically uses a single `config.json` via `electron-store`. Since v1.16.1, sessions moved to IndexedDB while configs/settings remain in the IPC file. [src/renderer/stores/migration.test.ts:21-27](), [src/main/store-node.ts:12-42]()
*   **Mobile:** Evolved from `localStorage` → `SQLite` → `IndexedDB` → `SQLite` (v1.17.0). [src/renderer/stores/migration.test.ts:32]()
*   **Data Recovery:** On Desktop, `store-node.ts` maintains automated backups of `config.json` and will restore from the latest valid backup if the primary file is corrupted. [src/main/store-node.ts:16-30](), [src/main/store-node.ts:45-66]()

Sources: [src/renderer/stores/migration.ts:62-104](), [src/renderer/stores/migration.ts:120-177](), [src/renderer/stores/migration.test.ts:5-40](), [src/main/store-node.ts:85-104]()

## Settings Persistence

Application settings are managed by `settingsStore.ts` using **Zustand** with `persist` and `immer` middleware.

### The Persistence Flow
1.  **Hydration:** `initSettingsStore` is called during startup. It rehydrates the store from `storage`. [src/renderer/stores/settingsStore.ts:113-131]()
2.  **Schema Validation:** Persisted data is validated against `SettingsSchema` (Zod) during both retrieval and storage. [src/renderer/stores/settingsStore.ts:37-43](), [src/renderer/stores/settingsStore.ts:66-72]()
3.  **Internal Migration:** The `persist` middleware includes a `migrate` function (version 2) that handles settings-specific transformations, such as fixing typos in shortcut keys or setting platform-specific default document parsers. [src/renderer/stores/settingsStore.ts:73-105]()
4.  **Reactive Side Effects:** Subscriptions on the store ensure that changes to proxy, auto-launch, or shortcuts are immediately propagated to the platform layer. [src/renderer/stores/settingsStore.ts:133-146]()

Sources: [src/renderer/stores/settingsStore.ts:33-110](), [src/renderer/stores/settingsStore.ts:133-146](), [src/renderer/index.tsx:137-139]()

## File and Blob Storage

Chatbox handles binary data and file parsing through a bifurcated system.

### Blob Management
Binary Large Objects (Blobs) are stored separately from key-value data.
*   **Renderer:** Uses `storage.setBlob(key, value)` which maps to platform-specific blob storage. [src/renderer/storage/BaseStorage.ts:88-104]()
*   **Desktop Main:** Stores blobs in a `chatbox-blobs` directory within the user data folder, sanitizing filenames for security. [src/main/store-node.ts:221-224]()

### File Parsing
The `file-parser.ts` module in the main process handles complex document extraction:
*   **Office/EPUB:** Uses `officeparser` and a custom concurrent EPUB parser to extract text. [src/main/file-parser.ts:69-89]()
*   **Encoding Detection:** Uses `chardet` on a 4KB sample to detect file encoding (e.g., UTF-8, GBK) before full read. [src/main/file-parser.ts:91-105]()
*   **KaTeX/Markdown:** Initial data for example sessions includes pre-migrated messages with LaTeX and Markdown content. [src/renderer/packages/initial_data.ts:4-56]()

Sources: [src/main/file-parser.ts:69-111](), [src/main/file-parser.ts:113-184](), [src/renderer/storage/BaseStorage.ts:88-104](), [src/renderer/packages/initial_data.ts:4-56]()

---

# Page: Routing and Navigation

# Routing and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/renderer/Sidebar.tsx](src/renderer/Sidebar.tsx)
- [src/renderer/components/common/MessageLayoutPreview.tsx](src/renderer/components/common/MessageLayoutPreview.tsx)
- [src/renderer/components/settings/provider/ProviderList.tsx](src/renderer/components/settings/provider/ProviderList.tsx)
- [src/renderer/hooks/useScreenChange.ts](src/renderer/hooks/useScreenChange.ts)
- [src/renderer/modals/SessionSettings.tsx](src/renderer/modals/SessionSettings.tsx)
- [src/renderer/routes/__root.tsx](src/renderer/routes/__root.tsx)
- [src/renderer/routes/about.tsx](src/renderer/routes/about.tsx)
- [src/renderer/routes/index.tsx](src/renderer/routes/index.tsx)
- [src/renderer/routes/session/$sessionId.tsx](src/renderer/routes/session/$sessionId.tsx)
- [src/renderer/routes/settings/chat.tsx](src/renderer/routes/settings/chat.tsx)
- [src/renderer/routes/settings/route.tsx](src/renderer/routes/settings/route.tsx)
- [src/renderer/stores/atoms/uiAtoms.ts](src/renderer/stores/atoms/uiAtoms.ts)
- [src/renderer/stores/lastUsedModelStore.ts](src/renderer/stores/lastUsedModelStore.ts)
- [src/renderer/stores/safeStorage.ts](src/renderer/stores/safeStorage.ts)
- [src/renderer/stores/uiStore.ts](src/renderer/stores/uiStore.ts)
- [src/renderer/utils/feature-flags.ts](src/renderer/utils/feature-flags.ts)

</details>



This document describes the routing and navigation system in Chatbox, which uses TanStack Router for client-side routing across all application pages. It covers route structure, navigation methods, parameter handling, and integration with the sidebar and session management.

For information about state management during navigation, see [State Management with Jotai](3.3). For session-specific navigation patterns, see [Session Lifecycle and Data Structure](6.1).

## Overview and Router Setup

Chatbox uses **TanStack Router** as its routing library, providing type-safe routing with file-based route definitions. The router is configured at the application root and manages navigation between different views: the home screen, session pages, settings, and informational pages.

The root route component [src/renderer/routes/__root.tsx:132-209]() initializes several application-wide hooks and wraps all child routes:

- **Theme Provider**: Material-UI and Mantine theme providers based on user preferences [src/renderer/routes/__root.tsx:38-42]().
- **NiceModal Provider**: Modal management for dialogs like settings and session configurations [src/renderer/routes/__root.tsx:13]().
- **Query Client Provider**: React Query for data fetching, used for tasks like retrieving images from storage [src/renderer/routes/__root.tsx:84-93]().

The root route also handles initialization logic including onboarding checks and platform-specific navigation listeners [src/renderer/routes/__root.tsx:143-182]().

### Route File Structure

```mermaid
graph TB
    Root["__root.tsx<br/>(Root Layout)"]
    Index["index.tsx<br/>(/ - Home/New Session)"]
    Session["session/$sessionId.tsx<br/>(/session/:id - Chat View)"]
    About["about.tsx<br/>(/about)"]
    SettingsRoute["settings/route.tsx<br/>(/settings - Layout)"]
    SettingsChat["settings/chat.tsx<br/>(/settings/chat)"]
    
    Root --> Index
    Root --> Session
    Root --> About
    Root --> SettingsRoute
    SettingsRoute --> SettingsChat
```

**Sources**: [src/renderer/routes/__root.tsx:44](), [src/renderer/routes/index.tsx:35](), [src/renderer/routes/session/$sessionId.tsx:21](), [src/renderer/routes/about.tsx:40](), [src/renderer/routes/settings/route.tsx:94](), [src/renderer/routes/settings/chat.tsx:21]()

## Route Definitions and Components

### Root Route (__root.tsx)

The root route serves as the layout wrapper for all pages. It manages:

- **Sidebar visibility**: Conditionally renders the `Sidebar` component [src/renderer/routes/__root.tsx:56]().
- **Background Overlays**: Renders a `BackgroundImageOverlay` that dynamically updates based on the current session's settings or global preferences [src/renderer/routes/__root.tsx:68-130]().
- **Initialization**: Executes `initSettingsStore` and `initOnboardingStore` to hydrate state before rendering [src/renderer/routes/__root.tsx:150]().
- **Onboarding Redirection**: Automatically navigates to `/guide` if onboarding is not completed [src/renderer/routes/__root.tsx:181]().

**Sources**: [src/renderer/routes/__root.tsx:132-209]()

### Index Route (/)

The index route [src/renderer/routes/index.tsx:35-44]() displays the new session/home page. It uses `zodValidator` to handle search parameters for `copilotId`, `copilot` (JSON string), and `settings` [src/renderer/routes/index.tsx:37-43]().

When a message is submitted via the `InputBox` on the index page, the `handleSubmit` function:
1. Creates a new session store using `createSessionStore` [src/renderer/routes/index.tsx:156-165]().
2. Navigates the user to the newly created session via `switchCurrentSession` [src/renderer/routes/index.tsx:183]().

**Sources**: [src/renderer/routes/index.tsx:46-184]()

### Session Route (/session/$sessionId)

The session route [src/renderer/routes/session/$sessionId.tsx:21-23]() is a dynamic route that displays an active conversation. The route parameter `$sessionId` is extracted using `Route.useParams()` [src/renderer/routes/session/$sessionId.tsx:27]().

The route renders:
- **Header**: Session title and controls [src/renderer/routes/session/$sessionId.tsx:171]().
- **MessageList**: Virtualized message display [src/renderer/routes/session/$sessionId.tsx:174]().
- **InputBox**: Message input with model selection and session settings access [src/renderer/routes/session/$sessionId.tsx:178-190]().

**Sources**: [src/renderer/routes/session/$sessionId.tsx:25-203]()

### Settings Routes (/settings/*)

Settings are organized under a layout route [src/renderer/routes/settings/route.tsx:94](). It provides a sidebar for settings categories [src/renderer/routes/settings/route.tsx:29-92](). On small screens, it displays a list that navigates to sub-pages; on desktop, it uses a master-detail view with an `Outlet` [src/renderer/routes/settings/route.tsx:137-146]().

**Sources**: [src/renderer/routes/settings/route.tsx:98-126](), [src/renderer/routes/settings/chat.tsx:25-32]()

## Navigation Methods

### Programmatic Navigation

The application uses the `useNavigate` hook for programmatic transitions.

1. **Sidebar Navigation**: The `Sidebar` component uses `navigate` to create new sessions or tasks [src/renderer/Sidebar.tsx:59-83]().
2. **Navigate to Home**: Used when a session is not found [src/renderer/routes/session/$sessionId.tsx:41-43]().
3. **Switching Sessions**: The `switchCurrentSession` action (imported in [src/renderer/routes/index.tsx:29]()) updates the global state and triggers a route change to `/session/$sessionId`.
4. **Settings Navigation**: The `navigateToSettings` utility [src/renderer/routes/__root.tsx:47]() is used to open specific settings pages.

### Router State and Search Parameters

The application tracks location state via `useRouterState` and `useLocation`.

- **Search Param Handling**: The `Index` component watches `routerState.location.search` to detect if a user is trying to start a session with a specific copilot [src/renderer/routes/index.tsx:118-152]().
- **Path Matching**: The `BackgroundImageOverlay` checks `location.pathname` to decide whether to render the session-specific background or the global one [src/renderer/routes/__root.tsx:74-76]().

**Sources**: [src/renderer/routes/index.tsx:118-152](), [src/renderer/routes/__root.tsx:69-76](), [src/renderer/routes/session/$sessionId.tsx:27-42](), [src/renderer/Sidebar.tsx:59-83]()

## Navigation and Data Space Bridge

The following diagrams bridge the UI navigation concepts to the underlying code entities.

### Entity Mapping: Navigation Actions

```mermaid
graph LR
    subgraph "Natural Language Space"
        Switch["Switch to Session"]
        OpenSet["Open Settings"]
        NewChat["Start New Chat"]
        NewTask["Create New Task"]
    end

    subgraph "Code Entity Space"
        switchCurrentSession["switchCurrentSession()"]
        navigateToSettings["navigateToSettings()"]
        createSessionStore["createSessionStore()"]
        handleCreateNewTask["handleCreateNewTask()"]
    end

    Switch --> switchCurrentSession
    OpenSet --> navigateToSettings
    NewChat --> createSessionStore
    NewTask --> handleCreateNewTask
```

**Sources**: [src/renderer/stores/sessionActions.ts:29](), [src/renderer/modals/Settings.tsx:47](), [src/renderer/stores/chatStore.ts:28](), [src/renderer/Sidebar.tsx:76-83]()

### Entity Mapping: Route Parameters

```mermaid
graph TD
    subgraph "URL Structure"
        URL_S["/session/:sessionId"]
        URL_I["/?copilotId=xyz"]
        URL_P["/settings/provider/:providerId"]
    end

    subgraph "Code Parameters"
        ParamS["Route.useParams()"]
        ParamI["Route.useSearch()"]
        ParamP["useRouterState().location.pathname"]
    end

    subgraph "Logic Usage"
        FetchS["useSession(sessionId)"]
        InitI["setSession({ copilotId })"]
        MatchP["providerId parsing"]
    end

    URL_S --> ParamS --> FetchS
    URL_I --> ParamI --> InitI
    URL_P --> ParamP --> MatchP
```

**Sources**: [src/renderer/routes/session/$sessionId.tsx:27](), [src/renderer/routes/index.tsx:120](), [src/renderer/components/settings/provider/ProviderList.tsx:43-47]()

## Modals as Navigation Overlays

Chatbox uses `NiceModal` to handle complex configuration interfaces that behave like sub-routes but remain as overlays.

- **Session Settings**: Triggered via `NiceModal.show('session-settings', { session })` [src/renderer/routes/session/$sessionId.tsx:142-144]().
- **Modal Logic**: The `SessionSettingsModal` manages its own internal `editingData` state and applies changes back to the session store upon "Save" [src/renderer/modals/SessionSettings.tsx:53-149]().
- **Adaptive UI**: Modals use the `AdaptiveModal` component to provide responsive layouts across desktop and mobile [src/renderer/modals/SessionSettings.tsx:156-169]().

**Sources**: [src/renderer/modals/SessionSettings.tsx:47-169](), [src/renderer/routes/session/$sessionId.tsx:138-146]()

## Navigation Architecture Summary

| Component / Function | File | Role |
|:---|:---|:---|
| `router` | `src/renderer/router.ts` | The TanStack Router instance [src/renderer/routes/index.tsx:26](). |
| `Sidebar` | `src/renderer/Sidebar.tsx` | Main navigation drawer for sessions, tasks, and settings [src/renderer/Sidebar.tsx:36](). |
| `switchCurrentSession` | `src/renderer/stores/sessionActions.ts` | Central function for navigating between chat sessions [src/renderer/routes/index.tsx:29](). |
| `Route` (Index) | `src/renderer/routes/index.tsx` | Handles landing logic and initial session setup [src/renderer/routes/index.tsx:35](). |
| `uiStore` | `src/renderer/stores/uiStore.ts` | Manages sidebar visibility and navigation-related UI state [src/renderer/stores/uiStore.ts:12](). |

**Sources**: [src/renderer/Sidebar.tsx:36](), [src/renderer/routes/index.tsx:35](), [src/renderer/stores/uiStore.ts:12-48]()

---

# Page: Cross-Platform Abstractions

# Cross-Platform Abstractions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.erb/configs/webpack.config.renderer.dev.dll.ts](.erb/configs/webpack.config.renderer.dev.dll.ts)
- [src/main/adapters/index.ts](src/main/adapters/index.ts)
- [src/renderer/adapters/index.ts](src/renderer/adapters/index.ts)
- [src/renderer/hooks/useShortcut.tsx](src/renderer/hooks/useShortcut.tsx)
- [src/renderer/native/stream-http.ts](src/renderer/native/stream-http.ts)
- [src/renderer/platform/desktop_platform.ts](src/renderer/platform/desktop_platform.ts)
- [src/renderer/platform/index.ts](src/renderer/platform/index.ts)
- [src/renderer/platform/interfaces.ts](src/renderer/platform/interfaces.ts)
- [src/renderer/platform/storages.ts](src/renderer/platform/storages.ts)
- [src/renderer/platform/test_platform.ts](src/renderer/platform/test_platform.ts)
- [src/renderer/platform/web_platform.ts](src/renderer/platform/web_platform.ts)
- [src/renderer/utils/mobile-request.ts](src/renderer/utils/mobile-request.ts)
- [src/renderer/utils/request.ts](src/renderer/utils/request.ts)
- [src/shared/electron-types.ts](src/shared/electron-types.ts)
- [src/shared/models/utils/fetch-proxy.ts](src/shared/models/utils/fetch-proxy.ts)
- [src/shared/types/adapters.ts](src/shared/types/adapters.ts)
- [src/shared/utils/index.ts](src/shared/utils/index.ts)
- [test/cases/file-conversation/sample-large.txt](test/cases/file-conversation/sample-large.txt)
- [test/cases/file-conversation/sample.json](test/cases/file-conversation/sample.json)
- [test/cases/file-conversation/sample.md](test/cases/file-conversation/sample.md)
- [test/cases/file-conversation/sample.ts](test/cases/file-conversation/sample.ts)

</details>



## Purpose and Scope

This page documents the architecture used by Chatbox to maintain a single codebase across Desktop (Electron), Mobile (Capacitor), and Web platforms. It details the **Platform Adapter Pattern**, the abstraction of system-level features (storage, networking, window management), and the conditional logic used to handle platform-specific constraints like CORS or native streaming.

---

## Platform Support Matrix

Chatbox abstracts features across three primary runtime environments, each with distinct capabilities:

| Feature | Desktop (Electron) | Mobile (Capacitor) | Web (Browser) |
| :--- | :--- | :--- | :--- |
| **Runtime** | Node.js + Chromium [src/main/adapters/index.ts:11-16]() | Native WebView [src/renderer/platform/storages.ts:237-240]() | Browser [src/renderer/platform/web_platform.ts:15-16]() |
| **Storage** | File System + IndexedDB [src/renderer/platform/desktop_platform.ts:19-22]() | SQLite [src/renderer/platform/storages.ts:237-245]() | IndexedDB [src/renderer/platform/web_platform.ts:10-15]() |
| **Networking** | Direct / Node-fetch [src/main/adapters/index.ts:43-58]() | Capacitor HTTP [src/renderer/utils/request.ts:65-67]() | Fetch + CORS Proxy [src/renderer/utils/request.ts:58-62]() |
| **Local Models** | Supported (Ollama/LM Studio) | Not Supported | Not Supported |
| **File Parsing** | Local (Node.js/MinerU) [src/renderer/platform/interfaces.ts:70-80]() | Remote Only | Remote Only [src/renderer/platform/web_platform.ts:152-160]() |

**Sources:** [src/renderer/platform/interfaces.ts:6](), [src/main/adapters/index.ts:11-16](), [src/renderer/platform/desktop_platform.ts:21-22](), [src/renderer/platform/web_platform.ts:15-16]()

---

## The Platform Adapter Pattern

The application interacts with platform-specific features through a unified `Platform` interface. This interface abstracts away the underlying implementation details of the operating system or browser.

### Core Interface Hierarchy

The `Platform` interface extends `Storage`, ensuring that every platform implementation provides basic data persistence and system-level hooks.

```mermaid
classDiagram
    class Storage {
        <<interface>>
        +getStorageType() String
        +setStoreValue(key, value)
        +getStoreValue(key)
        +getAllStoreValues()
    }
    class Platform {
        <<interface>>
        +type: PlatformType
        +getVersion()
        +getLocale()
        +openLink(url)
        +ensureShortcutConfig(config)
        +parseFileLocally(file)
    }
    class DesktopPlatform {
        +type: "desktop"
        +ipc: ElectronIPC
    }
    class WebPlatform {
        +type: "web"
        +exporter: WebExporter
    }
    class TestPlatform {
        +type: "web"
        +storage: InMemoryStorage
    }

    Platform --|> Storage
    DesktopPlatform ..|> Platform
    WebPlatform ..|> Platform
    TestPlatform ..|> Platform
```

**Sources:** [src/renderer/platform/interfaces.ts:8-103](), [src/renderer/platform/desktop_platform.ts:21-22](), [src/renderer/platform/web_platform.ts:15-16](), [src/renderer/platform/test_platform.ts:113-115]()

---

## Data Storage Abstraction

Chatbox uses a delegated storage model. The `Platform` implementation determines whether data resides in local browser storage, a native database, or the host file system.

### Storage Implementations by Platform

| Class | Platform | Implementation Detail |
| :--- | :--- | :--- |
| `DesktopPlatform` | Desktop | Hybrid: Configs/Settings go to file via IPC [src/renderer/platform/desktop_platform.ts:112-113](); other data uses `localforage` (IndexedDB) [src/renderer/platform/desktop_platform.ts:115-116](). |
| `MobileSQLiteStorage` | Mobile | Uses `@capacitor-community/sqlite` to manage a `key_value` table in `chatbox.db`. [src/renderer/platform/storages.ts:109-120]() |
| `WebPlatform` | Web | Inherits `IndexedDBStorage`, using `localforage` for all key-value pairs. [src/renderer/platform/web_platform.ts:15-16]() |
| `InMemoryStorage` | Test | Uses a JavaScript `Map` for volatile storage during integration tests. [src/renderer/platform/test_platform.ts:20-30]() |

### Storage Data Flow

The following diagram traces a storage operation from the UI to the physical persistence layer.

```mermaid
sequenceDiagram
    participant UI as "Renderer UI"
    participant P as "platform (DesktopPlatform)"
    participant IPC as "Electron IPC"
    participant MAIN as "Main Process (store-node)"
    participant DB as "config.json"

    UI->>P: setStoreValue("configs", data)
    Note over P: check needStoreInFile("configs")
    P->>IPC: invoke('setStoreValue', 'configs', json)
    IPC->>MAIN: handle 'setStoreValue'
    MAIN->>DB: fs.writeFile / electron-store
```

**Sources:** [src/renderer/platform/desktop_platform.ts:103-117](), [src/renderer/platform/storages.ts:14-22](), [src/renderer/platform/test_platform.ts:27-30]()

---

## Networking and API Abstractions

Networking requirements differ significantly across platforms due to CORS (Web), native optimizations (Mobile), and Node.js capabilities (Desktop).

### Model Dependencies and Request Adapters

The AI model integration layer relies on `ModelDependencies` to perform network requests. These dependencies are injected based on the environment.

```typescript
// src/shared/types/adapters.ts
export interface RequestAdapter {
  fetchWithOptions(url: string, init?: RequestInit): Promise<Response>
  apiRequest(options: ApiRequestOptions): Promise<Response>
}
```

- **Desktop (Main Process)**: Uses a specialized `afetch` instance with platform headers. [src/main/adapters/index.ts:18-20]()
- **Mobile**: Routes through `handleMobileRequest` to bypass CORS using native capabilities. [src/renderer/utils/request.ts:65-67]()
- **Web**: Routes requests through `https://cors-proxy.chatboxai.app` if `useProxy` is enabled. [src/renderer/utils/request.ts:58-62]()

**Sources:** [src/shared/types/adapters.ts:18-25](), [src/main/adapters/index.ts:42-59](), [src/renderer/utils/request.ts:53-78]()

---

## System Events and Hooks

Platform adapters abstract system-level lifecycle events and hardware-specific configurations.

### Window and Theme Management

Adapters provide hooks for the renderer to react to system changes without knowing the platform-specific APIs.

| Method | Desktop Implementation | Web Implementation |
| :--- | :--- | :--- |
| `onSystemThemeChange` | Listens to IPC from `nativeTheme` [src/renderer/platform/desktop_platform.ts:50-52]() | Listens to `window.matchMedia` [src/renderer/platform/web_platform.ts:39-44]() |
| `onWindowFocused` | Listens to Electron `onWindowFocused` IPC [src/renderer/platform/desktop_platform.ts:56-58]() | No-op (returns empty canceler) [src/renderer/platform/web_platform.ts:48-50]() |
| `relaunch` | Calls `relaunch` via IPC [src/renderer/platform/desktop_platform.ts:88-90]() | Calls `location.reload()` [src/renderer/platform/web_platform.ts:74-76]() |

### Keyboard Shortcuts

The `useShortcut` hook uses `platform.onWindowFocused` and `platform.onWindowShow` to trigger UI focus behaviors (like auto-focusing the message input) when the app becomes active.

```typescript
// src/renderer/hooks/useShortcut.tsx
const cancelOnFocus = platform.onWindowFocused(focusMessageInput)
const cancelOnShow = platform.onWindowShow(focusMessageInput)
```

**Sources:** [src/renderer/hooks/useShortcut.tsx:26-27](), [src/renderer/platform/desktop_platform.ts:53-58](), [src/renderer/platform/web_platform.ts:45-50]()

---

## Platform-Specific Defaults and Utilities

- **Device Naming**: Desktop returns the device name via IPC [src/renderer/platform/desktop_platform.ts:68-73](), while Web returns the browser name (e.g., "Chrome") [src/renderer/platform/web_platform.ts:57-60]().
- **Instance Name**: Combines OS and device/browser info, e.g., `Device / Windows` vs `Windows / Chrome` [src/renderer/platform/desktop_platform.ts:74-77](), [src/renderer/platform/web_platform.ts:61-63]().
- **File Parsing**: Desktop supports local parsing via `parseFileLocally` and `parseFileWithMineru` [src/renderer/platform/interfaces.ts:70-76](), whereas Web is limited to local text file parsing [src/renderer/platform/web_platform.ts:152-160]().

**Sources:** [src/renderer/platform/desktop_platform.ts:68-77](), [src/renderer/platform/web_platform.ts:57-63](), [src/renderer/platform/interfaces.ts:70-76]()

---

# Page: AI Model Integration

# AI Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/renderer/components/icons/ProviderIcon.tsx](src/renderer/components/icons/ProviderIcon.tsx)
- [src/renderer/stores/chatStore.ts](src/renderer/stores/chatStore.ts)
- [src/renderer/stores/session/stream-chunk-processor.test.ts](src/renderer/stores/session/stream-chunk-processor.test.ts)
- [src/renderer/stores/session/stream-chunk-processor.ts](src/renderer/stores/session/stream-chunk-processor.ts)
- [src/shared/models/abstract-ai-sdk.ts](src/shared/models/abstract-ai-sdk.ts)
- [src/shared/models/index.ts](src/shared/models/index.ts)
- [src/shared/models/types.ts](src/shared/models/types.ts)
- [src/shared/providers/index.ts](src/shared/providers/index.ts)
- [src/shared/types/provider.ts](src/shared/types/provider.ts)

</details>



## Purpose and Scope

This document describes how Chatbox integrates with AI model providers to deliver chat completions, image generation, and related capabilities. It covers the provider abstraction layer, supported providers, capability detection, request/response processing, and tool integration mechanisms.

For information about the Knowledge Base RAG system, see [Knowledge Base System](#7.1). For MCP server integration details, see [MCP Server Integration](#7.2). For session and message data structures, see [Session and Message Management](#6).

---

## Supported AI Providers

Chatbox supports a wide array of AI providers through a unified abstraction and registry system. Each provider is defined with specific capabilities, default models, and configuration requirements.

### Provider List

The system defines providers in the provider registry, which are imported into the main provider index:

| Provider ID | Provider Name | Default API Host | Key Capabilities |
|------------|---------------|-----------------|------------------|
| `chatbox-ai` | Chatbox AI | Built-in service | vision, tool_use, reasoning |
| `openai` | OpenAI | api.openai.com | vision, tool_use, reasoning |
| `claude` | Claude | api.anthropic.com | vision, tool_use, reasoning |
| `gemini` | Gemini | googleapis.com | vision, reasoning |
| `ollama` | Ollama | 127.0.0.1:11434 | Local models |
| `lm-studio` | LM Studio | 127.0.0.1:1234 | Local models |
| `deepseek` | DeepSeek | api.deepseek.com | tool_use, reasoning |
| `siliconflow` | SiliconFlow | api.siliconflow.cn | tool_use, reasoning, vision |
| `azure` | Azure OpenAI | Custom endpoint | Custom deployments |
| `xai` | xAI | api.x.ai | vision, tool_use, reasoning |
| `groq` | Groq | api.groq.com | tool_use |
| `custom` | Custom Providers | User-defined | OpenAI-compatible |

The `aiProviderNameHash` maps `ModelProviderEnum` values to human-readable names used in the UI.

Sources: [src/shared/providers/index.ts:8-30](), [src/shared/models/index.ts:7-27](), [src/shared/types/provider.ts:4-30]()

---

## Provider Implementation System

Chatbox uses a registry-based architecture to manage AI providers. This decouples the UI from specific model implementations.

### AbstractAISDKModel Architecture

The core of the integration is the `AbstractAISDKModel` (implementing `ModelInterface`), which abstracts away the differences between various AI SDKs (OpenAI, Anthropic, Google, etc.) by wrapping the Vercel AI SDK.

```mermaid
classDiagram
    class ModelInterface {
        <<interface>>
        +name: string
        +modelId: string
        +chat(messages, options) Promise~StreamTextResult~
        +chatStream(messages, options) AsyncGenerator
        +paint(params) Promise~string[]~
        +isSupportVision() boolean
        +isSupportToolUse() boolean
    }

    class AbstractAISDKModel {
        <<abstract>>
        +options: ProviderModelInfo
        +chat(messages, options)
        +chatStream(messages, options)
        #getChatModel(options)* LanguageModelV3
        #getProvider(options)* Provider
    }

    class OpenAIModel {
        #getChatModel()
    }

    class ClaudeModel {
        #getChatModel()
    }

    ModelInterface <|.. AbstractAISDKModel
    AbstractAISDKModel <|-- OpenAIModel
    AbstractAISDKModel <|-- ClaudeModel
```

**Class Hierarchy: Provider Abstraction**

The `getModel` function acts as a factory, resolving the correct implementation from the `ProviderDefinition` registered in the system via `getProviderDefinition`.

Sources: [src/shared/models/abstract-ai-sdk.ts:81-112](), [src/shared/models/types.ts:12-30](), [src/shared/providers/index.ts:128-191]()

For details, see [Provider Implementation System](#4.2).

---

## Model Configuration and Settings

### Settings Hierarchy

Model configuration is managed through a combination of global application settings and session-specific overrides. The `getProviderSettings` and `getModelConfig` functions resolve the effective configuration.

```mermaid
graph TD
    subgraph "Settings Resolution"
        Global["Global Settings (Settings)"]
        Session["Session Settings (SessionSettings)"]
        Registry["Provider Registry (ProviderDefinition)"]
    end

    Global --> Merged["Effective ProviderSettings"]
    Session --> Merged
    Registry --> Merged

    Merged --> Instantiation["getModel() -> AbstractAISDKModel"]
    
    subgraph "Code Entities"
        SettingsStore["settingsStore"]
        ChatStore["chatStore"]
        GetModel["getModel (providers/index.ts)"]
    end
    
    SettingsStore -.-> Global
    ChatStore -.-> Session
    GetModel -.-> Merged
```

**Configuration Flow: Parameter Resolution**

Key parameters like `temperature`, `maxOutputTokens`, and `apiHost` are normalized. The `AbstractAISDKModel` uses `getCallSettings` to extract these for the AI SDK.

Sources: [src/shared/providers/index.ts:64-119](), [src/shared/models/abstract-ai-sdk.ts:67-73](), [src/renderer/stores/chatStore.ts:131-158]()

For details, see [Model Configuration and Settings](#4.3).

---

## Streaming and Response Processing

Chatbox prioritizes real-time feedback through streaming. Responses are processed by the `stream-chunk-processor.ts`, which transforms AI SDK `TextStreamPart` chunks into application-level `MessageContentParts`.

### ContentParts Structure
A single message can contain multiple parts, managed in `StreamProcessorState`:
- `text`: Standard LLM output (`text-delta`).
- `reasoning`: Thinking process (`reasoning-delta`), with `startTime` and `duration` tracking.
- `tool-call`: Metadata for function execution.
- `image`: Generated or returned visual content.

The `processStreamChunk` function handles the state machine for these transitions.

Sources: [src/renderer/stores/session/stream-chunk-processor.ts:16-152](), [src/shared/models/abstract-ai-sdk.ts:165-227](), [src/shared/models/types.ts:75-76]()

For details, see [Streaming and Response Processing](#4.4).

---

## API Communication and Error Handling

Communication is handled via the AI SDKs, but `AbstractAISDKModel` adds a layer for:
1. **Retry Logic**: A `retryable5xx` middleware handles 500-series errors with exponential backoff (up to 5 attempts).
2. **Error Normalization**: Converting raw `APICallError` or `ApiError` into `ChatboxAIAPIError`.
3. **Status Tracking**: Emitting `ModelStatus` events (e.g., `retrying`) during the request lifecycle.

Sources: [src/shared/models/abstract-ai-sdk.ts:41-64](), [src/shared/models/abstract-ai-sdk.ts:133-163](), [src/shared/models/abstract-ai-sdk.ts:181-225]()

For details, see [API Communication and Error Handling](#4.5).

---

## Local Model Integration

Chatbox provides first-class support for local LLM runners like **Ollama** and **LM Studio**. These are registered as standard providers but default to local loopback addresses.

The system supports these via the same `AbstractAISDKModel` pattern, allowing local models to benefit from the same streaming and tool-use infrastructure as cloud models.

Sources: [src/shared/types/provider.ts:18-24](), [src/shared/models/index.ts:57-65]()

For details, see [Local Model Integration](#4.6).

---

## Tool Use and Function Calling

Tool use is integrated into the `chatStream` pipeline. If a model's `ProviderModelInfo` includes the `tool_use` capability, Chatbox can attach a `ToolSet` to the request.

The integration supports:
- **Native Tool Use**: Leverages the model's built-in function calling capabilities via `streamText`.
- **Execution Loop**: The `processStreamChunk` handles `tool-call` and `tool-result` parts to update the UI state as tools are invoked and return data.

Sources: [src/shared/models/abstract-ai-sdk.ts:86-88](), [src/renderer/stores/session/stream-chunk-processor.ts:76-116](), [src/shared/models/types.ts:40-48]()

For details, see [Tool Use and Function Calling](#4.7).

---

# Page: Overview and Supported Providers

# Overview and Supported Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/renderer/components/ImageModelSelect.tsx](src/renderer/components/ImageModelSelect.tsx)
- [src/renderer/components/icons/ProviderIcon.tsx](src/renderer/components/icons/ProviderIcon.tsx)
- [src/renderer/routes/image-creator/-components/constants.ts](src/renderer/routes/image-creator/-components/constants.ts)
- [src/shared/models/index.ts](src/shared/models/index.ts)
- [src/shared/providers/definitions/chatglm.ts](src/shared/providers/definitions/chatglm.ts)
- [src/shared/providers/definitions/claude.ts](src/shared/providers/definitions/claude.ts)
- [src/shared/providers/definitions/deepseek.ts](src/shared/providers/definitions/deepseek.ts)
- [src/shared/providers/definitions/gemini.ts](src/shared/providers/definitions/gemini.ts)
- [src/shared/providers/definitions/groq.ts](src/shared/providers/definitions/groq.ts)
- [src/shared/providers/definitions/mistral-ai.ts](src/shared/providers/definitions/mistral-ai.ts)
- [src/shared/providers/definitions/models/claude.ts](src/shared/providers/definitions/models/claude.ts)
- [src/shared/providers/definitions/models/custom-gemini.ts](src/shared/providers/definitions/models/custom-gemini.ts)
- [src/shared/providers/definitions/models/gemini.ts](src/shared/providers/definitions/models/gemini.ts)
- [src/shared/providers/definitions/models/openai-responses.test.ts](src/shared/providers/definitions/models/openai-responses.test.ts)
- [src/shared/providers/definitions/models/openai-responses.ts](src/shared/providers/definitions/models/openai-responses.ts)
- [src/shared/providers/definitions/openai-responses.ts](src/shared/providers/definitions/openai-responses.ts)
- [src/shared/providers/definitions/openai.ts](src/shared/providers/definitions/openai.ts)
- [src/shared/providers/index.ts](src/shared/providers/index.ts)
- [src/shared/types/provider.ts](src/shared/types/provider.ts)

</details>



## Purpose and Scope

This document provides a comprehensive reference for all AI model providers supported by Chatbox, their capabilities, default configurations, and how they integrate into the application architecture. It details the transition from high-level provider definitions to specific code implementations used for API communication and UI rendering.

## Provider Architecture Overview

Chatbox uses a unified provider architecture that abstracts differences between AI model providers while exposing their unique capabilities. The system identifies providers using the `ModelProviderEnum` [src/shared/types/provider.ts:4-30]() and routes logic through a centralized registry and model factory.

### Provider Data Flow and Entity Mapping

The following diagram bridges the gap between the high-level "Provider" concept and the specific code entities that manage them.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserChoice["User selects 'Claude' in Settings"]
    end

    subgraph "Code Entity Space: Provider Registry"
        ModelProviderEnum["ModelProviderEnum.Claude<br/>src/shared/types/provider.ts:10"]
        defineProvider["defineProvider()<br/>src/shared/providers/registry.ts"]
        claudeProvider["claudeProvider Definition<br/>src/shared/providers/definitions/claude.ts:6"]
    end

    subgraph "Code Entity Space: Model Factory"
        getModel["getModel()<br/>src/shared/providers/index.ts:128"]
        getProviderSettings["getProviderSettings()<br/>src/shared/providers/index.ts:64"]
        CreateModelConfig["CreateModelConfig Interface<br/>src/shared/providers/types.ts"]
    end

    subgraph "Code Entity Space: Implementation"
        ClaudeClass["class Claude<br/>src/shared/providers/definitions/models/claude.ts"]
        AbstractAISDKModel["AbstractAISDKModel<br/>src/shared/models/abstract-ai-sdk.ts"]
    end

    UserChoice --> ModelProviderEnum
    ModelProviderEnum --> getModel
    getModel --> getProviderSettings
    getModel --> claudeProvider
    claudeProvider -- "calls createModel" --> ClaudeClass
    ClaudeClass -- "extends" --> AbstractAISDKModel
```

**Sources:** [src/shared/providers/index.ts:128-191](), [src/shared/providers/definitions/claude.ts:6-87](), [src/shared/types/provider.ts:4-30]()

## Supported Providers

Chatbox supports a wide range of cloud and local AI providers. These are managed via the `ModelProviderEnum` [src/shared/types/provider.ts:4-30]().

| Provider ID | Display Name | Implementation Class | Default API Host |
|------------|--------------|---------------------|------------------|
| `chatbox-ai` | Chatbox AI | `ChatboxAI` | Built-in |
| `openai` | OpenAI API | `OpenAI` | `https://api.openai.com` |
| `openai-responses` | OpenAI Responses API | `OpenAIResponses` | `https://api.openai.com` |
| `claude` | Claude API | `Claude` | `https://api.anthropic.com/v1` |
| `gemini` | Google Gemini API | `Gemini` | `https://generativelanguage.googleapis.com` |
| `ollama` | Ollama API | `OpenAI` (Compatible) | `http://127.0.0.1:11434` |
| `lm-studio` | LM Studio API | `OpenAI` (Compatible) | `http://127.0.0.1:1234` |
| `azure` | Azure OpenAI API | `OpenAI` | Custom Endpoint |
| `deepseek` | DeepSeek API | `OpenAI` (Compatible) | `https://api.deepseek.com` |

**Sources:** [src/shared/models/index.ts:7-27](), [src/shared/providers/definitions/openai.ts:27](), [src/shared/providers/definitions/claude.ts:16](), [src/shared/providers/definitions/gemini.ts:21](), [src/shared/providers/definitions/openai-responses.ts:18]()

## Provider Capabilities and Models

Each provider defines a set of default models and associated capabilities such as `vision`, `tool_use`, and `reasoning`.

### OpenAI and OpenAI (Responses)
The OpenAI provider supports standard chat completions, while the `OpenAI (Responses)` provider targets the newer Responses API.
- **Standard Models:** `gpt-4o`, `gpt-4o-mini`, `o3-mini`, `o4-mini` [src/shared/providers/definitions/openai.ts:13-76]().
- **Responses API Models:** `gpt-5.4`, `gpt-5-mini`, `o3-pro` [src/shared/providers/definitions/openai-responses.ts:21-40]().
- **OAuth Support:** When OAuth is active, the provider defaults to the Responses API with `forceStatelessResponses: true` [src/shared/providers/definitions/openai.ts:88-107]().

### Claude (Anthropic)
The Claude implementation handles specific requirements like the `anthropic-beta` header for OAuth access [src/shared/providers/definitions/claude.ts:59-63]().
- **Key Models:** `claude-opus-4-6`, `claude-sonnet-4-6`, `claude-haiku-4-5` [src/shared/providers/definitions/claude.ts:18-49]().

### Gemini (Google)
Gemini models are integrated via the `@ai-sdk/google` provider [src/shared/providers/definitions/models/gemini.ts:1]().
- **Key Models:** `gemini-3.1-pro-preview`, `gemini-2.5-flash`, `gemini-2.5-pro` [src/shared/providers/definitions/gemini.ts:23-54]().
- **System Message Constraints:** Specific models like `gemini-2.0-flash-thinking-exp` return `false` for `isSupportSystemMessage()` [src/shared/providers/definitions/models/gemini.ts:37-44]().

## Image Generation Support

Chatbox includes a specialized `ImageModelSelect` component and model logic for generating images using AI.

```mermaid
graph LR
    subgraph "UI: Image Selection"
        IMS["ImageModelSelect.tsx<br/>src/renderer/components/ImageModelSelect.tsx"]
        CONST["Image Constants<br/>src/renderer/routes/image-creator/-components/constants.ts"]
    end

    subgraph "Provider Logic"
        GeminiPaint["Gemini.paint()<br/>src/shared/providers/definitions/models/gemini.ts:104"]
        OpenAIPaint["OpenAI.paint()"]
    end

    subgraph "Model Definitions"
        G_IMG["gemini-2.5-flash-image"]
        O_IMG["gpt-image-1.5"]
    end

    IMS -- "references" --> G_IMG
    IMS -- "references" --> O_IMG
    G_IMG -- "executes via" --> GeminiPaint
    O_IMG -- "executes via" --> OpenAIPaint
    G_IMG -- "lookup ratios" --> CONST
```

- **Gemini Image Generation:** Uses `responseModalities: ['TEXT', 'IMAGE']` to generate images via the chat interface [src/shared/providers/definitions/models/gemini.ts:97-101]().
- **Aspect Ratios:** Gemini supports extensive options including `16:9`, `9:16`, and `21:9`, while GPT models default to standard ratios [src/renderer/routes/image-creator/-components/constants.ts:32-58]().

**Sources:** [src/renderer/components/ImageModelSelect.tsx:12-26](), [src/shared/providers/definitions/models/gemini.ts:93-148](), [src/renderer/routes/image-creator/-components/constants.ts:5-59]()

## Provider Implementation System

### getModel Factory
The `getModel` function is the primary entry point for obtaining a model instance. It performs the following steps:
1. Validates the provider ID [src/shared/providers/index.ts:137]().
2. Retrieves the provider definition from the registry [src/shared/providers/index.ts:142]().
3. Resolves the effective API key and host [src/shared/providers/index.ts:146-150]().
4. Calls the `createModel` factory method defined in the provider's registration [src/shared/providers/index.ts:163]().

### Custom Providers
If a provider is not built-in, Chatbox checks if it is a user-defined custom provider and uses `createCustomProviderModel` to instantiate it based on a base type (e.g., OpenAI-compatible or Gemini-compatible) [src/shared/providers/index.ts:170-187]().

**Sources:** [src/shared/providers/index.ts:128-191](), [src/shared/providers/registry.ts](), [src/shared/providers/utils.ts]()

---

# Page: Provider Implementation System

# Provider Implementation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/renderer/components/settings/provider/importProviderState.ts](src/renderer/components/settings/provider/importProviderState.ts)
- [src/renderer/hooks/useProviders.ts](src/renderer/hooks/useProviders.ts)
- [src/renderer/routes/settings/general.tsx](src/renderer/routes/settings/general.tsx)
- [src/renderer/routes/settings/provider/$providerId.tsx](src/renderer/routes/settings/provider/$providerId.tsx)
- [src/renderer/stores/chatStore.ts](src/renderer/stores/chatStore.ts)
- [src/renderer/stores/session/stream-chunk-processor.test.ts](src/renderer/stores/session/stream-chunk-processor.test.ts)
- [src/renderer/stores/session/stream-chunk-processor.ts](src/renderer/stores/session/stream-chunk-processor.ts)
- [src/renderer/stores/settingActions.ts](src/renderer/stores/settingActions.ts)
- [src/shared/models/abstract-ai-sdk.ts](src/shared/models/abstract-ai-sdk.ts)
- [src/shared/models/openai-compatible.ts](src/shared/models/openai-compatible.ts)
- [src/shared/models/types.ts](src/shared/models/types.ts)
- [src/shared/providers/definitions/bedrock.ts](src/shared/providers/definitions/bedrock.ts)
- [src/shared/providers/definitions/models/bedrock.ts](src/shared/providers/definitions/models/bedrock.ts)

</details>



This document covers the technical implementation of AI provider integration within Chatbox, focusing on the `AbstractAISDKModel` architecture, the provider abstraction layer, and the data flow for model interactions. The system provides a unified interface for integrating multiple AI service providers while allowing for provider-specific optimizations and features.

## Architecture Overview

The provider implementation system is built around a layered architecture that abstracts AI provider differences behind a common interface. The system uses the `AbstractAISDKModel` base class and the Vercel AI SDK to provide a unified interface for all AI providers.

### Provider Implementation Diagram
This diagram bridges the conceptual "Provider" space to the actual code entities.

```mermaid
graph TB
    subgraph "Natural Language Space (UI/User)"
        UserMsg["User Message"]
        SelectedModel["Selected Model (e.g. GPT-4o)"]
        StreamingUI["Streaming Response UI"]
    end
    
    subgraph "Code Entity Space (Implementation)"
        ModelInterface["ModelInterface (Interface)<br/>src/shared/models/types.ts"]
        AbstractAISDKModel["AbstractAISDKModel (Base Class)<br/>src/shared/models/abstract-ai-sdk.ts"]
        OpenAICompatible["OpenAICompatible (Class)<br/>src/shared/models/openai-compatible.ts"]
        Bedrock["Bedrock (Class)<br/>src/shared/providers/definitions/models/bedrock.ts"]
        StreamProcessor["processStreamChunk (Function)<br/>src/renderer/stores/session/stream-chunk-processor.ts"]
    end
    
    UserMsg --> ModelInterface
    SelectedModel --> OpenAICompatible
    SelectedModel --> Bedrock
    OpenAICompatible -- extends --> AbstractAISDKModel
    Bedrock -- extends --> AbstractAISDKModel
    AbstractAISDKModel -- implements --> ModelInterface
    AbstractAISDKModel -- yields --> StreamProcessor
    StreamProcessor --> StreamingUI
```
**Sources:** [src/shared/models/types.ts:12-30](), [src/shared/models/abstract-ai-sdk.ts:81-105](), [src/shared/models/openai-compatible.ts:21-29](), [src/shared/providers/definitions/models/bedrock.ts:18-26](), [src/renderer/stores/session/stream-chunk-processor.ts:40-44]()

## Core Implementation: AbstractAISDKModel

The `AbstractAISDKModel` class is the central abstraction point. It implements the `ModelInterface` and provides shared logic for streaming, retries, and capability detection.

### Key Responsibilities
1.  **Capability Detection**: Provides methods like `isSupportVision`, `isSupportToolUse`, and `isSupportReasoning` by checking the model's capability metadata [src/shared/models/abstract-ai-sdk.ts:86-94]().
2.  **Retry Logic**: Implements a `retryable5xx` mechanism that automatically retries failed requests (up to 5 attempts) when encountering 5xx status codes [src/shared/models/abstract-ai-sdk.ts:41-45](), [src/shared/models/abstract-ai-sdk.ts:181-194]().
3.  **Streaming Lifecycle**: Manages the `chatStream` generator, which wraps the Vercel AI SDK's `streamText` function and converts internal SDK parts into `ModelStreamPart` types [src/shared/models/abstract-ai-sdk.ts:165-227]().

### Model Interface Contract
All providers must satisfy the `ModelInterface`:

| Method | Description |
| :--- | :--- |
| `chat` | Executes a non-streaming chat completion [src/shared/models/types.ts:18](). |
| `chatStream` | Returns an `AsyncGenerator` for real-time response parts [src/shared/models/types.ts:19](). |
| `paint` | Interface for image generation (e.g., DALL-E) [src/shared/models/types.ts:20-30](). |
| `isSupportVision` | Boolean check for multimodal image support [src/shared/models/types.ts:15](). |

**Sources:** [src/shared/models/abstract-ai-sdk.ts:81-133](), [src/shared/models/types.ts:12-30]()

## Data Flow: From Request to UI

When a user sends a message, the system instantiates a model and processes the stream.

### Request Flow Diagram

```mermaid
sequenceDiagram
    participant CS as chatStore.ts
    participant AM as AbstractAISDKModel
    participant SDK as AI SDK (streamText)
    participant SCP as stream-chunk-processor.ts

    CS->>AM: chatStream(messages, options)
    AM->>SDK: streamText({ model, messages, ... })
    loop For each chunk
        SDK-->>AM: TextStreamPart
        AM-->>CS: yield ModelStreamPart
        CS->>SCP: processStreamChunk(chunk, state, callbacks)
        SCP-->>CS: Updated StreamProcessorState
    end
    CS->>CS: updateSessionWithMessages()
```
**Sources:** [src/renderer/stores/chatStore.ts:162-174](), [src/shared/models/abstract-ai-sdk.ts:165-227](), [src/renderer/stores/session/stream-chunk-processor.ts:40-44]()

### Stream Chunk Processing
The `processStreamChunk` function is responsible for transforming raw model outputs into structured message parts. It handles several specific chunk types:

*   **text-delta**: Appends text to the current `MessageTextPart` [src/renderer/stores/session/stream-chunk-processor.ts:49-58]().
*   **reasoning-delta**: Handles "thinking" content for models like DeepSeek R1, tracking `startTime` and `duration` [src/renderer/stores/session/stream-chunk-processor.ts:60-75]().
*   **tool-call / tool-result**: Manages the lifecycle of function calls, transitioning parts from `call` to `result` or `error` [src/renderer/stores/session/stream-chunk-processor.ts:76-116]().
*   **file**: Handles incoming files (like generated images) by invoking the `onFileReceived` callback to persist them to storage [src/renderer/stores/session/stream-chunk-processor.ts:117-126]().

**Sources:** [src/renderer/stores/session/stream-chunk-processor.ts:40-152]()

## Provider Implementation Examples

### OpenAI Compatible
Many providers (DeepSeek, Groq, Ollama) use the `OpenAICompatible` class, which extends `AbstractAISDKModel`.

*   **Provider Creation**: Uses `@ai-sdk/openai-compatible` to create a language model instance [src/shared/models/openai-compatible.ts:54-59]().
*   **Middleware**: Automatically wraps the model with `extractReasoningMiddleware` to parse `<think>` tags into structured reasoning parts [src/shared/models/openai-compatible.ts:64-67]().
*   **Model Discovery**: Implements `listModels` to fetch available models from the provider's `/models` endpoint [src/shared/models/openai-compatible.ts:70-82]().

### AWS Bedrock
The Bedrock implementation demonstrates how Chatbox handles cloud-specific authentication.

*   **Credential Handling**: Manages `accessKey`, `secretKey`, and optional `sessionToken` [src/shared/providers/definitions/models/bedrock.ts:8-16]().
*   **Region Support**: Defaults to `us-east-1` but allows user configuration [src/shared/providers/definitions/bedrock.ts:14](), [src/shared/providers/definitions/models/bedrock.ts:35]().
*   **Model Mapping**: Maps specific AWS model IDs (e.g., `us.anthropic.claude-sonnet-4-5-20250929-v1:0`) to capabilities like `vision` and `tool_use` [src/shared/providers/definitions/bedrock.ts:17-48]().

**Sources:** [src/shared/models/openai-compatible.ts:1-83](), [src/shared/providers/definitions/models/bedrock.ts:1-59](), [src/shared/providers/definitions/bedrock.ts:5-68]()

## Error Handling and Retries

The system distinguishes between API-level errors and network-level failures.

1.  **API Errors**: The `chat` method catches `ChatboxAIAPIError` and standard `ApiError`. It specifically checks for "model not support image" errors to provide helpful UI feedback [src/shared/models/abstract-ai-sdk.ts:134-152]().
2.  **Automatic Retries**: The `chatStream` method uses `createRetryable` from `ai-retry`. If a 5xx error occurs, the system logs the attempt and pushes a `retrying` status to the UI via the `statusQueue` [src/shared/models/abstract-ai-sdk.ts:181-225]().
3.  **Observability**: Exceptions are captured via `dependencies.sentry` with attached metadata such as `provider_name`, `messages`, and `options` [src/shared/models/abstract-ai-sdk.ts:155-161]().

**Sources:** [src/shared/models/abstract-ai-sdk.ts:47-64](), [src/shared/models/abstract-ai-sdk.ts:134-163](), [src/shared/models/abstract-ai-sdk.ts:181-225]()

---

# Page: Model Configuration and Settings

# Model Configuration and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/renderer/components/ModelList.tsx](src/renderer/components/ModelList.tsx)
- [src/renderer/components/ModelSelector/DesktopModelSelector.tsx](src/renderer/components/ModelSelector/DesktopModelSelector.tsx)
- [src/renderer/components/ModelSelector/MobileModelSelector.tsx](src/renderer/components/ModelSelector/MobileModelSelector.tsx)
- [src/renderer/components/ModelSelector/ProviderHeader.tsx](src/renderer/components/ModelSelector/ProviderHeader.tsx)
- [src/renderer/components/ModelSelector/shared.tsx](src/renderer/components/ModelSelector/shared.tsx)
- [src/renderer/components/icons/ModelIcon.tsx](src/renderer/components/icons/ModelIcon.tsx)
- [src/renderer/components/settings/provider/importProviderState.ts](src/renderer/components/settings/provider/importProviderState.ts)
- [src/renderer/hooks/useChatboxAIModels.ts](src/renderer/hooks/useChatboxAIModels.ts)
- [src/renderer/hooks/useProviders.ts](src/renderer/hooks/useProviders.ts)
- [src/renderer/packages/model-setting-utils/base-config.ts](src/renderer/packages/model-setting-utils/base-config.ts)
- [src/renderer/packages/model-setting-utils/interface.ts](src/renderer/packages/model-setting-utils/interface.ts)
- [src/renderer/packages/web-search/bocha.test.ts](src/renderer/packages/web-search/bocha.test.ts)
- [src/renderer/packages/web-search/bocha.ts](src/renderer/packages/web-search/bocha.ts)
- [src/renderer/packages/web-search/index.ts](src/renderer/packages/web-search/index.ts)
- [src/renderer/routes/settings/default-models.tsx](src/renderer/routes/settings/default-models.tsx)
- [src/renderer/routes/settings/general.tsx](src/renderer/routes/settings/general.tsx)
- [src/renderer/routes/settings/provider/$providerId.tsx](src/renderer/routes/settings/provider/$providerId.tsx)
- [src/renderer/routes/settings/web-search.tsx](src/renderer/routes/settings/web-search.tsx)
- [src/renderer/stores/settingActions.ts](src/renderer/stores/settingActions.ts)
- [src/renderer/utils/modelLogo.tsx](src/renderer/utils/modelLogo.tsx)
- [src/shared/defaults.ts](src/shared/defaults.ts)
- [src/shared/providers/definitions/bedrock.ts](src/shared/providers/definitions/bedrock.ts)
- [src/shared/providers/definitions/models/bedrock.ts](src/shared/providers/definitions/models/bedrock.ts)
- [src/shared/types/settings.ts](src/shared/types/settings.ts)

</details>



This document describes the model configuration and settings system in Chatbox, covering both global default settings and session-specific overrides. It explains the structure of model parameters, provider-specific configurations, and how settings are applied at runtime.

For information about the provider implementation architecture and model abstraction, see [Provider Implementation System (4.2)](). For details on how API requests are constructed and sent, see [API Communication and Error Handling (4.5)]().

---

## Settings Architecture

Chatbox maintains a two-tier settings system: **global settings** that apply to all new sessions by default, and **session-specific settings** that override globals for individual conversations.

### Settings Type Hierarchy

```mermaid
graph TB
    Settings["Settings Store<br/>(Global Defaults)"]
    SessionSettings["SessionSettings<br/>(Per-Session Overrides)"]
    Session["Session Entity<br/>(libsql / SQLite)"]
    
    Settings -->|"provides defaults for"| SessionSettings
    SessionSettings -->|"stored in"| Session
    
    Settings -.->|"contains"| GlobalParams["Global Parameters:<br/>- defaultPrompt<br/>- theme<br/>- fontSize<br/>- proxy"]
    
    SessionSettings -.->|"contains"| SessionParams["Session Parameters:<br/>- provider<br/>- modelId<br/>- temperature<br/>- maxTokens<br/>- providerOptions"]
    
    Session -.->|"contains"| Messages["messages: Message[]"]
```

**Sources:** [src/shared/types/settings.ts:136-152](), [src/shared/defaults.ts:4-150]()

### Global vs Session Settings

| Aspect | Global Settings | Session Settings |
|--------|----------------|------------------|
| **Scope** | Apply to all new sessions | Apply to one specific session |
| **Storage** | Persisted via `settingsStore` (Jotai/Storage) | Stored within each `Session` object in DB |
| **Modification UI** | `/settings/general` & `/settings/provider/$providerId` | Session settings modal / Sidebar |
| **Inheritance** | N/A | Inherits from `GlobalSessionSettingsSchema` |
| **Key Properties** | `language`, `theme`, `proxy`, `licenseKey` | `provider`, `modelId`, `temperature`, `providerOptions` |

**Sources:** [src/renderer/routes/settings/provider/$providerId.tsx:155-162](), [src/shared/types/settings.ts:136-151](), [src/renderer/stores/settingsStore.ts:1-50]()

---

## Core Model Parameters

All AI model interactions are governed by a set of core parameters that control generation behavior. These are defined in `SessionSettingsSchema` and `GlobalSessionSettingsSchema`.

### Generation Controls

The following parameters are standard across most providers:

- **Temperature**: Controls randomness. (Default: `0.7` in [src/shared/defaults.ts:26]())
- **Top P**: Nucleus sampling parameter. (Default: `1` in [src/shared/defaults.ts:27]())
- **Max Tokens**: Limits the length of the model's response. ([src/shared/types/settings.ts:140]())
- **Stream**: Boolean toggle for streaming responses. (Default: `true` in [src/shared/types/settings.ts:141]())

### Context Management

```mermaid
graph TB
    Input["maxContextMessageCount: number"]
    
    Input --> Effect["Controls Context Window"]
    Effect --> HistoryMessages["Number of previous messages<br/>sent to AI for context"]
    
    Input --> DefaultChat["chatSessionSettings: MAX_SAFE_INTEGER"]
    Input --> DefaultGlobal["Global Default: 20"]
```

- **maxContextMessageCount**: Controls how many historical messages are included in the conversation context sent to the AI.
- **Chat Session Default**: `Number.MAX_SAFE_INTEGER` ([src/shared/defaults.ts:164]())
- **Global Default**: `20` ([src/shared/defaults.ts:30]())

**Sources:** [src/shared/defaults.ts:30,164](), [src/shared/types/settings.ts:137]()

---

## Provider-Specific Settings

Different model providers require unique configurations, such as specialized reasoning parameters or thinking budgets.

### Provider Options (Reasoning & Thinking)

Chatbox supports advanced parameters for modern reasoning models (e.g., Claude 3.7, OpenAI o1/o3, Gemini 2.0 Flash Thinking).

| Provider | Parameter | Type/Options | File Reference |
|----------|-----------|--------------|----------------|
| **Claude** | `thinking` | `enabled`/`disabled`, `budgetTokens` | [src/shared/types/settings.ts:110-115]() |
| **OpenAI** | `reasoningEffort` | `low`, `medium`, `high` | [src/shared/types/settings.ts:117-119]() |
| **Google** | `thinkingConfig` | `thinkingBudget`, `includeThoughts` | [src/shared/types/settings.ts:121-127]() |

### Connection Configuration

Providers are configured via the `ProviderSettingsSchema` which includes:
- **API Credentials**: `apiKey`, `accessKey`, `secretKey`, `region` (for AWS Bedrock).
- **Endpoints**: `apiHost`, `apiPath`, and specialized `endpoint` for Azure.
- **Auth Mode**: Toggle between `apikey` and `oauth`.

**Sources:** [src/shared/types/settings.ts:55-79](), [src/shared/providers/definitions/bedrock.ts:5-64]()

---

## Extension and Tool Settings

Beyond core chat, Chatbox configures auxiliary services for web search and document processing.

### Web Search Configuration

Users can select from multiple search providers in the settings UI.

```mermaid
graph LR
    WS_UI["Web Search Settings UI"] --> ProviderSelect["provider: 'build-in' | 'bing' | 'tavily' | 'bocha' | 'querit'"]
    ProviderSelect --> Auth["API Keys (tavilyApiKey, bochaApiKey, etc.)"]
    WS_UI --> Capability["Tool Support: Web Search / Read Webpage"]
```

- **Chatbox AI (Built-in)**: Requires a valid `licenseKey`. ([src/renderer/packages/web-search/index.ts:27-34]())
- **Tavily/Bocha/Querit**: Requires individual API keys provided by the user. ([src/renderer/packages/web-search/index.ts:41-72]())

**Sources:** [src/renderer/routes/settings/web-search.tsx:100-124](), [src/renderer/packages/web-search/index.ts:17-78]()

### Document Parser Settings

Controls how files (PDFs, Docx, etc.) are processed before being sent to the model.
- **Types**: `none`, `local` (Desktop default), `chatbox-ai` (Cloud parsing), `mineru`.
- **Logic**: Platform-aware defaults are applied in `settingsStore.ts`.

**Sources:** [src/shared/types/settings.ts:17-32](), [src/shared/defaults.ts:136-140]()

---

## Model Registry and Discovery

Chatbox uses a registry system to discover available models for each provider.

### Dynamic Model Loading

1. **System Providers**: Hardcoded defaults for each provider (e.g., `bedrockProvider` defines default Claude/Nova models). ([src/shared/providers/definitions/bedrock.ts:15-48]())
2. **Chatbox AI Manifest**: Models are fetched remotely based on the user's license and language. ([src/renderer/hooks/useChatboxAIModels.ts:12-42]())
3. **Local/Custom Providers**: Models are discovered via local API calls (Ollama/LM Studio) or manual entry. ([src/renderer/hooks/useProviders.ts:39-41]())

### Model Filtering and Favorites

- **Excluded Models**: Users can hide specific models from the UI via `excludedModels`. ([src/shared/types/settings.ts:60]())
- **Favorited Models**: Users can star specific models to keep them at the top of selectors. ([src/renderer/hooks/useProviders.ts:57-88]())

**Sources:** [src/renderer/hooks/useProviders.ts:10-112](), [src/renderer/hooks/useChatboxAIModels.ts:59-62]()

---

## Metadata Injection

The system injects runtime metadata into conversations to improve model performance and context awareness.

### System Prompt Injection

The `injectModelSystemPrompt` utility (referenced in message processing) adds contextual headers to the system prompt:
- **Model Identifier**: Tells the model which version it is (e.g., `gpt-4o`).
- **Current Date**: Provides temporal context for time-sensitive queries.
- **Additional Info**: User-defined custom instructions or metadata.

**Sources:** [src/shared/defaults.ts:86-158](), [src/shared/types/settings.ts:149]()

---

# Page: Streaming and Response Processing

# Streaming and Response Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/renderer/packages/context-management/compaction.ts](src/renderer/packages/context-management/compaction.ts)
- [src/renderer/packages/context-management/context-builder.ts](src/renderer/packages/context-management/context-builder.ts)
- [src/renderer/packages/context-management/index.ts](src/renderer/packages/context-management/index.ts)
- [src/renderer/packages/model-calls/stream-text.ts](src/renderer/packages/model-calls/stream-text.ts)
- [src/renderer/packages/model-calls/toolsets/file.ts](src/renderer/packages/model-calls/toolsets/file.ts)
- [src/renderer/packages/model-calls/toolsets/knowledge-base.ts](src/renderer/packages/model-calls/toolsets/knowledge-base.ts)
- [src/renderer/packages/token.test.ts](src/renderer/packages/token.test.ts)
- [src/renderer/packages/token.tsx](src/renderer/packages/token.tsx)
- [src/renderer/stores/chatStore.ts](src/renderer/stores/chatStore.ts)
- [src/renderer/stores/session/generation.ts](src/renderer/stores/session/generation.ts)
- [src/renderer/stores/session/stream-chunk-processor.test.ts](src/renderer/stores/session/stream-chunk-processor.test.ts)
- [src/renderer/stores/session/stream-chunk-processor.ts](src/renderer/stores/session/stream-chunk-processor.ts)
- [src/renderer/stores/sessionActions.ts](src/renderer/stores/sessionActions.ts)
- [src/shared/models/abstract-ai-sdk.ts](src/shared/models/abstract-ai-sdk.ts)
- [src/shared/models/types.ts](src/shared/models/types.ts)
- [src/shared/types.ts](src/shared/types.ts)

</details>



This document explains how Chatbox processes AI model responses in real-time, including streaming text generation, reasoning content timing, tool execution, and UI updates. This covers the complete pipeline from receiving response chunks from AI providers through the abstraction layer to rendering in the user interface.

For information about how different AI providers are configured and instantiated, see **4.2. Provider Implementation System**. For details about tool definitions and execution logic, see **4.7. Tool Use and Function Calling**.

---

## Overview

Chatbox implements a sophisticated streaming response system that processes AI model outputs incrementally as they arrive. The system supports multiple content types (text, reasoning, tool calls, images) and handles both streaming and non-streaming modes. All responses flow through a unified abstraction layer that normalizes provider-specific formats into a consistent `MessageContentParts` structure.

The streaming architecture consists of three main layers:
1.  **Provider Layer**: `AbstractAISDKModel` using Vercel AI SDK's streaming primitives [[src/shared/models/abstract-ai-sdk.ts:81-106]]().
2.  **Orchestration Layer**: `streamText()` function coordinating tools, context, and preprocessing [[src/renderer/packages/model-calls/stream-text.ts:125-137]]().
3.  **UI Layer**: React components with throttled updates and real-time state management [[src/renderer/stores/session/generation.ts:110-144]]().

Sources: [[src/shared/models/abstract-ai-sdk.ts]](), [[src/renderer/packages/model-calls/stream-text.ts]](), [[src/renderer/stores/session/generation.ts]]()

---

## Streaming Architecture

### Core Components

```mermaid
graph TB
    subgraph "UI_Layer"
        SessionActions["session/generation.ts:generate()"]
        ModifyMessage["messages.ts:modifyMessage()"]
        ChatStore["chatStore.ts:updateSessionWithMessages()"]
    end
    
    subgraph "Orchestration_Layer"
        StreamText["stream-text.ts:streamText()"]
        OnResultChange["OnResultChange callback"]
        ThrottledUpdate["throttledModifyMessage<br/>(100ms throttle)"]
    end
    
    subgraph "Abstraction_Layer"
        AbstractModel["AbstractAISDKModel"]
        ChatStream["chatStream() generator"]
        StreamProcessor["stream-chunk-processor.ts"]
    end
    
    subgraph "Provider_Layer"
        AISDKStreamText["ai:streamText()"]
        FullStream["fullStream iterator"]
    end
    
    SessionActions --> StreamText
    StreamText --> ChatStream
    ChatStream --> AISDKStreamText
    AISDKStreamText --> FullStream
    FullStream --> StreamProcessor
    StreamProcessor --> OnResultChange
    OnResultChange --> ThrottledUpdate
    ThrottledUpdate --> ModifyMessage
    ModifyMessage --> ChatStore
```

**Diagram: Streaming Response Flow Through System Layers**

Sources: [[src/renderer/stores/session/generation.ts:110-144]](), [[src/renderer/packages/model-calls/stream-text.ts:125-137]](), [[src/shared/models/abstract-ai-sdk.ts:165-168]](), [[src/renderer/stores/session/stream-chunk-processor.ts:40-44]]()

### Streaming vs Non-Streaming Modes

The system operates in two modes based on `settings.stream` configuration:

*   **Streaming Mode** (`stream !== false`):
    *   Uses `chatStream()` which wraps the AI SDK `streamText` function [[src/shared/models/abstract-ai-sdk.ts:227-233]]().
    *   Processes chunks incrementally through `processStreamChunk()` [[src/renderer/stores/session/stream-chunk-processor.ts:40-44]]().
    *   Updates UI in real-time with throttling [[src/renderer/stores/session/generation.ts:190-205]]().
*   **Non-Streaming Mode** (`stream === false`):
    *   Uses `simulateStreamingMiddleware()` to provide a stream-like interface for non-streaming models [[src/shared/models/abstract-ai-sdk.ts:172-177]]().
    *   Final result is delivered via the same `OnResultChange` callback mechanism [[src/renderer/stores/session/generation.ts:190-205]]().

Sources: [[src/shared/models/abstract-ai-sdk.ts:165-177]](), [[src/renderer/stores/session/generation.ts:176-205]](), [[src/renderer/stores/session/stream-chunk-processor.ts:40-44]]()

---

## Content Parts System

### MessageContentParts Structure

All message content is represented as an array of typed parts, allowing heterogeneous content (text, reasoning, tools) in a single message.

| Part Type | Interface | Purpose |
| :--- | :--- | :--- |
| `text` | `MessageTextPart` | Regular text content [[src/renderer/stores/session/stream-chunk-processor.ts:7-7]](). |
| `reasoning` | `MessageReasoningPart` | Thinking/reasoning content with timing [[src/renderer/stores/session/stream-chunk-processor.ts:6-6]](). |
| `image` | `MessageImagePart` | Images with storage keys [[src/renderer/stores/session/stream-chunk-processor.ts:119-122]](). |
| `tool-call` | `MessageToolCallPart` | Tool invocations with args and results [[src/renderer/stores/session/stream-chunk-processor.ts:8-8]](). |

Sources: [[src/renderer/stores/session/stream-chunk-processor.ts:1-22]]()

### MessageReasoningPart Timing

The `MessageReasoningPart` includes special timing fields for tracking thinking duration:

*   **StartTime**: Captured when the first `reasoning-delta` chunk arrives [[src/renderer/stores/session/stream-chunk-processor.ts:69-69]]().
*   **Duration**: Calculated and finalized via `finalizeReasoningDuration` when the model transitions from reasoning to another content type (like `text-delta` or `tool-call`) [[src/renderer/stores/session/stream-chunk-processor.ts:34-38]]().

Sources: [[src/renderer/stores/session/stream-chunk-processor.ts:34-38]](), [[src/renderer/stores/session/stream-chunk-processor.ts:60-75]]()

---

## Stream Processing Pipeline

### Stream Chunk Types

The `processStreamChunk` function handles various chunk types from the AI SDK and updates the internal state.

```mermaid
graph LR
    Chunk["ModelStreamPart"]
    
    subgraph "Processors"
        TextDelta["text-delta"]
        ReasoningDelta["reasoning-delta"]
        ToolCall["tool-call"]
        ToolResult["tool-result"]
        File["file"]
        Finish["finish"]
    end
    
    State["StreamProcessorState"]
    
    Chunk --> TextDelta
    Chunk --> ReasoningDelta
    Chunk --> ToolCall
    Chunk --> ToolResult
    Chunk --> File
    Chunk --> Finish
    
    TextDelta --> State
    ReasoningDelta --> State
    ToolCall --> State
    ToolResult --> State
    File --> State
    Finish --> State
```

**Diagram: Stream Chunk Processing Paths**

Sources: [[src/renderer/stores/session/stream-chunk-processor.ts:40-152]]()

### Chunk Processing Details

*   **Text Delta**: Finalizes any active reasoning duration and appends text to the `currentTextPart` [[src/renderer/stores/session/stream-chunk-processor.ts:49-58]]().
*   **Reasoning Delta**: Appends text to `currentReasoningPart` and sets the `startTime` if it's the first reasoning chunk [[src/renderer/stores/session/stream-chunk-processor.ts:60-74]]().
*   **Tool Call**: Finalizes reasoning duration and adds a new `tool-call` part with `state: 'call'` [[src/renderer/stores/session/stream-chunk-processor.ts:76-89]]().
*   **Tool Result**: Finds the corresponding `tool-call` by ID and updates its state to `'result'` with the returned data [[src/renderer/stores/session/stream-chunk-processor.ts:91-99]]().
*   **File**: Handles incoming binary data (like images), stores them via `onFileReceived` callback, and appends an `image` part [[src/renderer/stores/session/stream-chunk-processor.ts:117-126]]().

Sources: [[src/renderer/stores/session/stream-chunk-processor.ts:40-152]]()

---

## Real-time UI Updates

### Throttling Strategy

Updates are throttled within `session/generation.ts` to prevent excessive re-renders during rapid streaming. The system uses a `persistInterval` (default 2000ms) for background persistence while providing faster UI updates via `OnResultChangeWithCancel` [[src/renderer/stores/session/generation.ts:182-190]]().

```typescript
const persistInterval = 2000
let lastPersistTimestamp = Date.now()

const modifyMessageCache: OnResultChangeWithCancel = async (updated) => {
  // Update local targetMsg reference
  targetMsg = {
    ...targetMsg,
    ...pickBy(updated, identity),
    // ...
  }
  
  // Persist to storage only at intervals to save I/O
  if (Date.now() - lastPersistTimestamp > persistInterval) {
    await modifyMessage(sessionId, targetMsg)
    lastPersistTimestamp = Date.now()
  }
}
```

Sources: [[src/renderer/stores/session/generation.ts:180-205]]()

---

## Tool Call Processing

### Tool Execution in Streaming

The `streamText` orchestration function manages tool sets including MCP tools, web search, and knowledge base tools [[src/renderer/packages/model-calls/stream-text.ts:158-176]]().

1.  **Tool Injection**: Instructions for tools (e.g., `websearchToolSet.description`) are added to the system prompt [[src/renderer/packages/model-calls/stream-text.ts:178-184]]().
2.  **Execution**: When the model emits a `tool-call`, the `processStreamChunk` logic updates the UI state [[src/renderer/stores/session/stream-chunk-processor.ts:76-89]]().
3.  **Result Feedback**: Once the tool execution completes, the result is fed back into the model context for the next generation step [[src/renderer/packages/model-calls/stream-text.ts:43-90]]().

Sources: [[src/renderer/packages/model-calls/stream-text.ts:43-90]](), [[src/renderer/packages/model-calls/stream-text.ts:158-184]](), [[src/renderer/stores/session/stream-chunk-processor.ts:76-99]]()

### Prompt Engineering Fallback

For models that do not natively support tool use, Chatbox employs prompt engineering fallbacks for web search and knowledge base queries [[src/renderer/packages/model-calls/stream-text.ts:152-155]]().

*   **Knowledge Base**: Uses `knowledgeBaseSearchByPromptEngineering` or `combinedSearchByPromptEngineering` to retrieve context before the main model call [[src/renderer/packages/model-calls/stream-text.ts:30-35]]().
*   **Web Search**: Uses `searchByPromptEngineering` to perform a search and inject results into the message history [[src/renderer/packages/model-calls/stream-text.ts:34-34]]().

Sources: [[src/renderer/packages/model-calls/stream-text.ts:30-35]](), [[src/renderer/packages/model-calls/stream-text.ts:152-155]]()

---

## Error Handling and Cancellation

### Cancellation Mechanism

Streaming can be cancelled using an `AbortController`. The `streamText` function accepts a signal and provides a `cancel` callback to the UI [[src/renderer/packages/model-calls/stream-text.ts:141-145]]().

```typescript
const controller = new AbortController()
const cancel = () => controller.abort()
if (signal) {
  signal.addEventListener('abort', cancel, { once: true })
}
// ...
params.onResultChangeWithCancel({ cancel })
```

Sources: [[src/renderer/packages/model-calls/stream-text.ts:141-145]](), [[src/renderer/packages/model-calls/stream-text.ts:194-194]]()

### Error Capture

Errors during the streaming process (API errors, network issues, or OCR failures) are caught in the generation loop and persisted to the message object to be displayed as error tips [[src/renderer/stores/session/generation.ts:241-260]](). Retries for 5xx errors are handled at the provider layer via `createRetryable` [[src/shared/models/abstract-ai-sdk.ts:196-225]]().

Sources: [[src/renderer/stores/session/generation.ts:241-260]](), [[src/shared/models/abstract-ai-sdk.ts:196-225]]()

---

# Page: API Communication and Error Handling

# API Communication and Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ERROR_HANDLING.md](ERROR_HANDLING.md)
- [docs/testing.md](docs/testing.md)
- [src/renderer/components/ErrorTestPannel.tsx](src/renderer/components/ErrorTestPannel.tsx)
- [src/renderer/components/chat/MessageErrTips.tsx](src/renderer/components/chat/MessageErrTips.tsx)
- [src/renderer/packages/model-setting-utils/index.ts](src/renderer/packages/model-setting-utils/index.ts)
- [src/renderer/packages/remote.ts](src/renderer/packages/remote.ts)
- [src/renderer/routes/image-creator/-components/ReferenceImagesPreview.tsx](src/renderer/routes/image-creator/-components/ReferenceImagesPreview.tsx)
- [src/renderer/routes/image-creator/index.tsx](src/renderer/routes/image-creator/index.tsx)
- [src/renderer/setup/global_error_handler.ts](src/renderer/setup/global_error_handler.ts)
- [src/renderer/stores/imageGenerationActions.ts](src/renderer/stores/imageGenerationActions.ts)
- [src/renderer/utils/error-testing.ts](src/renderer/utils/error-testing.ts)
- [src/renderer/utils/message.test.ts](src/renderer/utils/message.test.ts)
- [src/renderer/utils/provider-config.test.ts](src/renderer/utils/provider-config.test.ts)
- [src/renderer/utils/provider-config.ts](src/renderer/utils/provider-config.ts)
- [src/shared/models/errors.ts](src/shared/models/errors.ts)
- [src/shared/models/index.test.ts](src/shared/models/index.test.ts)
- [src/shared/request/request.ts](src/shared/request/request.ts)
- [src/shared/utils/llm_utils.test.ts](src/shared/utils/llm_utils.test.ts)
- [src/shared/utils/llm_utils.ts](src/shared/utils/llm_utils.ts)

</details>



This document describes the network layer, proxy support, error handling mechanisms, and remote API integration patterns used throughout Chatbox. It details how the application manages requests across multiple platforms, handles service discovery for the Chatbox AI API, and implements a multi-layered error catching strategy.

## Network Communication Architecture

Chatbox implements a multi-layered network architecture with platform-specific adapters, retry mechanisms, proxy support, and comprehensive error handling. The system supports desktop, mobile, and web platforms with unified interfaces for remote AI APIs and local model services.

**Platform Adapter Architecture**

```mermaid
flowchart TD
    subgraph "Application Layer"
        UI["UI Components"]
        SessionActions["Session Actions"]
        ModelInterface["Model Interface"]
        UI --> SessionActions
        SessionActions --> ModelInterface
    end
    
    subgraph "Platform Abstraction"
        ModelDependencies["ModelDependencies"]
        RequestAdapter["RequestAdapter"]
        StorageAdapter["StorageAdapter"]
        ModelInterface --> ModelDependencies
        ModelDependencies --> RequestAdapter
        ModelDependencies --> StorageAdapter
    end
    
    subgraph "Platform Implementations"
        MainAdapters["Main Process Adapters\n(createModelDependencies)"]
        RendererAdapters["Renderer Process Adapters\n(createModelDependencies)"]
        RequestAdapter --> MainAdapters
        RequestAdapter --> RendererAdapters
        StorageAdapter --> MainAdapters
        StorageAdapter --> RendererAdapters
    end
    
    subgraph "Network Layer"
        createAfetch["createAfetch"]
        createAuthenticatedAfetch["createAuthenticatedAfetch"]
        ofetch["ofetch"]
        MainAdapters --> createAfetch
        RendererAdapters --> createAuthenticatedAfetch
        createAuthenticatedAfetch --> ofetch
    end
    
    subgraph "Remote Services"
        ChatboxAPI["getChatboxAPIOrigin()"]
        ExternalAPIs["External AI APIs"]
        LocalServices["Local Model Services"]
        
        createAfetch --> ChatboxAPI
        ofetch --> ExternalAPIs
        ofetch --> LocalServices
    end
```

Sources: [src/renderer/packages/remote.ts:25-88](), [src/shared/request/request.ts:66-132](), [src/shared/request/request.ts:172-233]()

## Core Network Functions

### The `afetch` and `authenticatedAfetch` System

Chatbox uses a specialized fetch wrapper called `afetch` (and its authenticated variant) to handle cross-platform headers, retries, and error parsing.

**Core Request Capabilities**

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `createAfetch` | Basic platform-aware requests | Injects `CHATBOX-PLATFORM`, `CHATBOX-OS`, etc. handles retries and `ApiError` mapping. |
| `createAuthenticatedAfetch` | Token-managed requests | Automatically injects `x-chatbox-access-token` and handles `401` by triggering token refresh. |
| `uploadFile` | Direct file uploads | Uses `XMLHttpRequest` for compatibility with storage providers like COS to ensure binary integrity. |

Sources: [src/shared/request/request.ts:66-132](), [src/shared/request/request.ts:134-158](), [src/shared/request/request.ts:172-233]()

### Host Normalization

To ensure compatibility with various AI providers (OpenAI, Claude, Gemini, Azure), Chatbox includes a normalization layer that sanitizes user-provided API hosts and paths.

| Provider | Normalization Logic |
|----------|---------------------|
| **OpenAI** | Ensures `/v1` suffix if missing; maps `api.openai.com` to standard endpoints. |
| **Claude** | Appends `/v1` and sets path to `/messages`. |
| **Gemini** | Appends `/v1beta` and sets path to `/models/[model]`. |
| **Azure** | Constructs the endpoint as `https://{resource}.openai.azure.com/openai`. |

Sources: [src/shared/utils/llm_utils.ts:3-121]()

## Remote API Integration

### Chatbox AI Service Integration

The Chatbox AI service uses a dynamic API origin system. The origin is determined based on environment variables or a pool of available service endpoints.

```mermaid
flowchart TD
    subgraph "Origin Discovery"
        getAPIOrigin["getAPIOrigin()"]
        getChatboxAPIOrigin["chatboxaiAPI.getChatboxAPIOrigin()"]
        USE_LOCAL_API{"USE_LOCAL_API?"}
        USE_BETA_API{"USE_BETA_API?"}
    end

    getAPIOrigin --> USE_LOCAL_API
    USE_LOCAL_API -- "Yes" --> Local["http://localhost:8002"]
    USE_LOCAL_API -- "No" --> USE_BETA_API
    USE_BETA_API -- "Yes" --> Beta["https://api-beta.chatboxai.app"]
    USE_BETA_API -- "No" --> getChatboxAPIOrigin
```

Sources: [src/renderer/packages/remote.ts:93-101](), [src/shared/request/chatboxai_pool.ts:5-10]()

### Image Generation Flow

Image generation uses an asynchronous polling pattern for the Chatbox AI provider.

1.  **Submission**: The client calls `submitImageGeneration` via `createAndGenerate`.
2.  **Polling**: The client enters a loop using `pollTaskUntilComplete`.
3.  **Progression**: Partial results are updated in the UI as images finish generating.
4.  **Completion**: The status transitions to `done` or `error` based on the final task result.

Sources: [src/renderer/stores/imageGenerationActions.ts:53-189](), [src/renderer/packages/remote.ts:560-610]()

## Error Handling System

### Error Classification

Chatbox uses a hierarchy of error classes to distinguish between different failure modes.

| Class | Code Range | Description |
|-------|------------|-------------|
| `BaseError` | 1 | Root error class. |
| `ApiError` | 10001 | HTTP errors (non-2xx responses). Stores `responseBody`. |
| `NetworkError` | 10002 | Connection failures, DNS issues, or timeouts. |
| `ChatboxAIAPIError` | 20000+ | Specific business logic errors from Chatbox AI (e.g., `token_quota_exhausted`, `expired_license`). |

Sources: [src/shared/models/errors.ts:1-178]()

### UI Error Presentation

The `MessageErrTips` component is responsible for translating technical errors into user-actionable feedback.

**Error Resolution Logic**

```mermaid
flowchart TD
    Error["Error Received"] --> DetectType{"Error Type?"}
    
    DetectType -->|HTML Content| Gateway["Display: 'Server returned an error page'"]
    DetectType -->|HTTP 429| RateLimit["Display: 'Too Many Requests'"]
    DetectType -->|Context Length| Context["Suggest: 'Clear context' or 'Switch model'"]
    DetectType -->|Chatbox AI Code| Business["Display i18n key from ChatboxAIAPIError"]
    
    Gateway --> UI["Render MessageErrTips"]
    RateLimit --> UI
    Context --> UI
    Business --> UI
```

Sources: [src/renderer/components/chat/MessageErrTips.tsx:39-99](), [src/renderer/components/chat/MessageErrTips.tsx:138-152]()

### Retry Logic

The `afetch` implementation includes a configurable retry mechanism (defaulting to 0 unless specified). It will attempt the request `retry + 1` times with a 500ms delay between attempts, provided the error is not an `AbortError`.

Sources: [src/shared/request/request.ts:76-125]()

### Error Identification in Code

The codebase uses specific string patterns to identify common AI provider errors, such as context length issues.

```typescript
// Example from MessageErrTips.tsx
if (text.includes('context_length_exceeded')) return true
if (text.includes('prompt is too long')) return true
```

Sources: [src/renderer/components/chat/MessageErrTips.tsx:87-99]()

---

# Page: Local Model Integration

# Local Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/renderer/components/settings/provider/importProviderState.ts](src/renderer/components/settings/provider/importProviderState.ts)
- [src/renderer/hooks/useProviders.ts](src/renderer/hooks/useProviders.ts)
- [src/renderer/routes/settings/general.tsx](src/renderer/routes/settings/general.tsx)
- [src/renderer/routes/settings/provider/$providerId.tsx](src/renderer/routes/settings/provider/$providerId.tsx)
- [src/renderer/stores/settingActions.ts](src/renderer/stores/settingActions.ts)
- [src/shared/providers/definitions/bedrock.ts](src/shared/providers/definitions/bedrock.ts)
- [src/shared/providers/definitions/chatglm.ts](src/shared/providers/definitions/chatglm.ts)
- [src/shared/providers/definitions/claude.ts](src/shared/providers/definitions/claude.ts)
- [src/shared/providers/definitions/deepseek.ts](src/shared/providers/definitions/deepseek.ts)
- [src/shared/providers/definitions/groq.ts](src/shared/providers/definitions/groq.ts)
- [src/shared/providers/definitions/mistral-ai.ts](src/shared/providers/definitions/mistral-ai.ts)
- [src/shared/providers/definitions/models/bedrock.ts](src/shared/providers/definitions/models/bedrock.ts)
- [src/shared/providers/definitions/models/claude.ts](src/shared/providers/definitions/models/claude.ts)

</details>



## Purpose and Scope

This document covers the integration of local AI model providers—specifically **Ollama** and **LM Studio**—within the Chatbox ecosystem. Local model integration allows users to run AI models directly on their own hardware, ensuring privacy and removing the need for cloud-based API subscriptions. These integrations leverage the OpenAI-compatible API standard to provide a seamless experience similar to cloud providers.

For information about cloud-based AI providers, see [Overview and Supported Providers](4.1). For the underlying provider abstraction system, see [Provider Implementation System](4.2).

## Overview

Chatbox supports local model providers by treating them as specialized instances of the OpenAI-compatible protocol. The default configurations and identification for these providers are defined in the system defaults and shared types.

| Provider | Default Host | API Type | Provider Enum |
|----------|--------------|----------|---------------------------|
| **Ollama** | `http://127.0.0.1:11434` | OpenAI-compatible | `ModelProviderEnum.Ollama` |
| **LM Studio** | `http://127.0.0.1:1234/v1` | OpenAI-compatible | `ModelProviderEnum.LMStudio` |

Sources: [src/renderer/routes/settings/provider/$providerId.tsx:86-87](), [src/renderer/stores/settingActions.ts:32-33](), [src/renderer/hooks/useProviders.ts:39-39]()

## Implementation Architecture

Local models are managed through the provider settings UI and stored in the application state. Unlike static cloud providers, local providers often require a manual or semi-automated model list update since the available models depend on the user's local environment.

### Code Entity Space Mapping

The following diagram maps the logical flow of local model configuration and management to specific code entities and stores.

```mermaid
graph TD
    subgraph "Renderer UI (Mantine)"
        PS["ProviderSettings Component<br/>src/renderer/routes/settings/provider/$providerId.tsx"]
        ML["ModelList Component<br/>src/renderer/components/ModelList"]
    end

    subgraph "State Management (Jotai/Zustand)"
        SS["settingsStore<br/>src/renderer/stores/settingsStore.ts"]
        UP["useProviders Hook<br/>src/renderer/hooks/useProviders.ts"]
    end

    subgraph "Logic & Abstraction"
        MSET["getModelSettingUtil<br/>src/packages/model-setting-utils"]
        MREG["model-registry<br/>src/packages/model-registry"]
    end

    PS --> SS
    PS --> MSET
    UP --> SS
    UP --> MREG
    ML --> UP
```

Sources: [src/renderer/routes/settings/provider/$providerId.tsx:155-166](), [src/renderer/hooks/useProviders.ts:10-20](), [src/renderer/stores/settingActions.ts:29-40]()

## Model Discovery and Management

Unlike cloud providers with fixed model lists, local providers require dynamic management because the available models depend on what the user has downloaded (e.g., via `ollama pull`).

### Provider Initialization Logic
The `useProviders` hook determines if a local provider is "active" based on whether it has models configured in the settings. For Ollama and LM Studio, the system checks if the `providerSettings.models` array contains entries before including them in the active providers list.

```mermaid
sequenceDiagram
    participant UI as ProviderSettings UI
    participant Store as useSettingsStore
    participant Hook as useProviders
    participant Registry as model-registry

    UI->>Store: setProviderSettings(models: [...])
    Store-->>Hook: settings.providers update
    Hook->>Registry: enrichModelsFromRegistry(baseModels, providerId)
    Registry-->>Hook: ProviderModelInfo[]
    Hook-->>UI: Re-render with active local provider
```

**Key Implementation Details:**
*   **Activation Check**: Local providers are considered configured if `providerSettings?.models?.length` is greater than zero [src/renderer/hooks/useProviders.ts:39-41]().
*   **Model Enrichment**: Models defined for local providers are passed through `enrichModelsFromRegistry` to ensure they have the latest capability metadata (vision, tool use, etc.) from the Chatbox central registry [src/renderer/hooks/useProviders.ts:47-47]().
*   **Settings Validation**: The `needEditSetting` utility function checks if Ollama or LM Studio have at least one model configured to determine if the user needs to be prompted for initial setup [src/renderer/stores/settingActions.ts:29-39]().

Sources: [src/renderer/hooks/useProviders.ts:32-48](), [src/renderer/stores/settingActions.ts:28-40]()

## Configuration and Persistence

Local model configurations are stored within the global settings object under the `providers` key, indexed by the provider ID.

### Data Structure for Local Providers
When importing or saving settings for a local provider, the system uses the `buildImportedProviderSettingsUpdate` logic to ensure consistency.

| Field | Description | Source |
|-------|-------------|--------|
| `apiHost` | The local URL (e.g., `http://localhost:11434`) | [src/renderer/components/settings/provider/importProviderState.ts:27-27]() |
| `apiKey` | Usually empty for local, but supported for proxied setups | [src/renderer/components/settings/provider/importProviderState.ts:29-29]() |
| `models` | Array of `ProviderModelInfo` objects representing local models | [src/renderer/components/settings/provider/importProviderState.ts:57-57]() |
| `type` | Typically `ModelProviderType.OpenAI` for compatibility | [src/renderer/components/settings/provider/importProviderState.ts:31-34]() |

### Custom Local Providers
Users can also create "Custom Providers" that behave like Ollama or LM Studio. These are stored in `settings.customProviders` and use the same `ModelProviderType.OpenAI` or `ModelProviderType.Claude` logic depending on the local server's API implementation [src/renderer/components/settings/provider/importProviderState.ts:73-80]().

Sources: [src/renderer/components/settings/provider/importProviderState.ts:14-58](), [src/renderer/hooks/useProviders.ts:18-20]()

## Integration with Shared Services

Local models benefit from the same shared services as cloud models:

1.  **Network Proxy**: Even for local connections, Chatbox can respect the global proxy settings if configured in the General Settings UI [src/renderer/routes/settings/general.tsx:142-152]().
2.  **Model Testing**: The `testModelCapabilities` utility is used in the provider settings UI to verify that the local server is reachable and the selected model is responding correctly [src/renderer/routes/settings/provider/$providerId.tsx:64-64]().
3.  **Favorite Models**: Users can "favorite" specific local models, which are then tracked in `settings.favoritedModels` across sessions [src/renderer/hooks/useProviders.ts:75-88]().

Sources: [src/renderer/routes/settings/general.tsx:140-153](), [src/renderer/hooks/useProviders.ts:57-73](), [src/renderer/routes/settings/provider/$providerId.tsx:60-64]()

---

# Page: Tool Use and Function Calling

# Tool Use and Function Calling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/product/tools-and-integrations.md](docs/product/tools-and-integrations.md)
- [docs/technical/tools-and-integrations.md](docs/technical/tools-and-integrations.md)
- [src/renderer/components/common/ChatboxAIErrorMessage.tsx](src/renderer/components/common/ChatboxAIErrorMessage.tsx)
- [src/renderer/components/message-parts/ToolCallPartUI.tsx](src/renderer/components/message-parts/ToolCallPartUI.tsx)
- [src/renderer/packages/model-calls/stream-text.ts](src/renderer/packages/model-calls/stream-text.ts)
- [src/renderer/packages/model-calls/tools.ts](src/renderer/packages/model-calls/tools.ts)
- [src/renderer/packages/model-calls/toolsets/file.ts](src/renderer/packages/model-calls/toolsets/file.ts)
- [src/renderer/packages/model-calls/toolsets/knowledge-base.ts](src/renderer/packages/model-calls/toolsets/knowledge-base.ts)
- [src/renderer/packages/model-calls/toolsets/web-search.test.ts](src/renderer/packages/model-calls/toolsets/web-search.test.ts)
- [src/renderer/packages/model-calls/toolsets/web-search.ts](src/renderer/packages/model-calls/toolsets/web-search.ts)
- [src/renderer/packages/web-search/base.ts](src/renderer/packages/web-search/base.ts)
- [src/renderer/packages/web-search/chatbox-search.ts](src/renderer/packages/web-search/chatbox-search.ts)
- [src/renderer/packages/web-search/tavily.ts](src/renderer/packages/web-search/tavily.ts)
- [src/renderer/stores/session/generation.ts](src/renderer/stores/session/generation.ts)
- [src/renderer/stores/sessionActions.ts](src/renderer/stores/sessionActions.ts)
- [src/shared/types.ts](src/shared/types.ts)
- [src/shared/types/session.ts](src/shared/types/session.ts)

</details>



## Purpose and Scope

This document describes how Chatbox implements tool use and function calling capabilities. The system supports both native tool calling (when AI models provide it) and prompt engineering fallbacks (when they don't), enabling features like web search, knowledge base queries, file reading, and MCP server integration regardless of the underlying model's capabilities.

## Architecture Overview

The tool calling system is designed around a dual-mode approach that adapts to model capabilities. It utilizes the Vercel AI SDK patterns while providing specialized logic for document analysis and web browsing.

### Capability Detection and Adaptation

```mermaid
graph TB
    subgraph "Model Capability Detection"
        [AbstractAISDKModel] --> [isSupportToolUse]
    end
    
    subgraph "Execution Path Selection"
        [isSupportToolUse] --> CheckCapability{"Model Supports\nTool Use?"}
        CheckCapability -->|Yes| NativePath["Native Tool Calling\n(AI SDK tools parameter)"]
        CheckCapability -->|No| FallbackPath["Prompt Engineering\n(JSON schema prompts)"]
    end
    
    subgraph "Execution Flow"
        NativePath --> [streamText]
        FallbackPath --> [combinedSearchByPromptEngineering]
        [streamText] --> [ToolExecution]
        [combinedSearchByPromptEngineering] --> [ToolExecution]
    end
    
    subgraph "Result Integration"
        [ToolExecution] --> [OnResultChange]
        [OnResultChange] --> [modifyMessage]
    end
```

**Capability Detection Flow:**
- `isSupportToolUse` checks if the model supports tool calling generally or for specific scopes like `'web-browsing'`, `'knowledge-base'`, or `'read-file'` [src/shared/types/session.ts:138-138]().
- Execution path is selected at runtime in `streamText` based on model support for specific toolsets [src/renderer/packages/model-calls/stream-text.ts:153-156]().

Sources: [src/renderer/packages/model-calls/stream-text.ts:125-156](), [src/shared/types/session.ts:138-138]()

### Tool Call Message Representation

Tool calls and their results are represented as structured content parts within the `Message` object [src/shared/types/session.ts:189-216]().

| Field | Type | Description |
|-------|------|-------------|
| `type` | `'tool-call'` | Identifies this as a tool call content part [src/shared/types/session.ts:112-112]() |
| `state` | `'call' \| 'result' \| 'error'` | Current state of the tool execution [src/shared/types/session.ts:113-113]() |
| `toolCallId` | `string` | Unique identifier for this tool call [src/shared/types/session.ts:114-114]() |
| `toolName` | `string` | Name of the tool (e.g., `'web_search'`, `'read_file'`) [src/shared/types/session.ts:115-115]() |
| `args` | `unknown` | Arguments passed to the tool [src/shared/types/session.ts:116-116]() |
| `result` | `unknown` | Tool execution result [src/shared/types/session.ts:117-117]() |

Sources: [src/shared/types/session.ts:111-118](), [src/shared/types/session.ts:120-126]()

## Native Tool Use Flow

When a model supports native tool calling, Chatbox defines tools using the AI SDK `tool` function and passes them to the model during the chat completion request.

### Tool Set Assembly

Tools are conditionally assembled based on session settings and model capabilities [src/renderer/packages/model-calls/stream-text.ts:158-176]().

```mermaid
graph LR
    subgraph "Tool Sources"
        [websearchToolSet]
        [fileToolSet]
        [knowledge-base-toolset]
        [mcpController]
    end
    
    subgraph "streamText Logic"
        [websearchToolSet] --> assemble["Assemble ToolSet"]
        [fileToolSet] --> assemble
        [knowledge-base-toolset] --> assemble
        [mcpController] --> assemble
    end
    
    subgraph "AI SDK Execution"
        assemble --> [model.chat]
        [model.chat] --> [fullStream]
    end
```

- **File Tools**: Includes `read_file` and `search_file_content` for large attachments [src/renderer/packages/model-calls/toolsets/file.ts:163-169]().
- **Web Search**: Includes `web_search` and `parse_link` [src/renderer/packages/model-calls/toolsets/web-search.ts:99-105]().
- **Knowledge Base**: Includes `query_knowledge_base`, `read_file_chunks`, `get_files_meta`, and `list_files` [src/renderer/packages/model-calls/toolsets/knowledge-base.ts:113-123]().

Sources: [src/renderer/packages/model-calls/stream-text.ts:158-176](), [src/renderer/packages/model-calls/toolsets/file.ts:163-169](), [src/renderer/packages/model-calls/toolsets/web-search.ts:99-105](), [src/renderer/packages/model-calls/toolsets/knowledge-base.ts:113-123]()

### Implementation Example: File Toolset

The `read_file` tool allows models to access content of large uploaded files that were truncated in the initial prompt [src/renderer/packages/model-calls/toolsets/file.ts:32-34]().

```typescript
const readFileTool = tool({
  description: 'Reads the content of a file uploaded by the user.',
  inputSchema: z.object({
    fileKey: z.string().describe('The identifier of the file...'),
    lineOffset: z.number().int().min(0).optional(),
    maxLines: z.number().int().min(1).max(MAX_LINES).optional(),
  }),
  execute: async (input) => {
    const fileContent = await platform.getStoreBlob(input.fileKey)
    // ... processing and returning numbered lines
  },
})
```

Sources: [src/renderer/packages/model-calls/toolsets/file.ts:52-93]()

## Prompt Engineering Fallback

For models without native tool support, Chatbox uses "Search Actions" via system prompts and JSON extraction [src/renderer/packages/model-calls/tools.ts:12-39]().

### The Fallback Execution Loop

1. **Prompt Injection**: A specialized system prompt is injected asking the model to respond with a JSON object if it needs to search [src/renderer/packages/model-calls/tools.ts:109-120]().
2. **JSON Extraction**: `extractSearchActionFromResult` uses regex to find and parse JSON from the text response [src/renderer/packages/model-calls/tools.ts:16-39]().
3. **Manual Execution**: If a `search` action is found, Chatbox executes the search via `webSearchExecutor` or `knowledgeBaseController` [src/renderer/packages/model-calls/tools.ts:128-136]().
4. **Context Reconstruction**: Results are formatted into a new prompt using `constructMessagesWithSearchResults` or `constructMessagesWithKnowledgeBaseResults` [src/renderer/packages/model-calls/tools.ts:142-221]().

Sources: [src/renderer/packages/model-calls/tools.ts:16-67](), [src/renderer/packages/model-calls/tools.ts:102-140](), [src/renderer/packages/model-calls/tools.ts:142-221]()

## Execution Flow in Session

The `generate` function in `session/generation.ts` orchestrates the tool calling process [src/renderer/stores/session/generation.ts:110-114]().

### Data Flow Diagram

```mermaid
sequenceDiagram
    participant S as "src/renderer/stores/session/generation.ts"
    participant M as "src/renderer/packages/model-calls/stream-text.ts"
    participant T as "src/renderer/packages/model-calls/tools.ts"
    participant P as "platform (Search/KB)"

    S->>M: streamText(model, messages, webBrowsing, kb)
    M->>M: Detect Capabilities
    alt Native Support
        M->>M: Assemble ToolSet
        M->>M: model.chat(tools)
    else Prompt Engineering
        M->>T: combinedSearchByPromptEngineering()
        T->>P: Execute Search
        T-->>M: Return searchResults
        M->>T: constructMessagesWithResults()
        M->>M: model.chat(newContext)
    end
    M-->>S: Return contentParts
    S->>S: modifyMessage(targetMsg)
```

Sources: [src/renderer/stores/session/generation.ts:171-200](), [src/renderer/packages/model-calls/stream-text.ts:43-90](), [src/renderer/packages/model-calls/tools.ts:102-140]()

## Tool-Specific Logic

### Web Search and Parsing
- **web_search**: Uses `webSearchExecutor` to query search engines [src/renderer/packages/model-calls/toolsets/web-search.ts:26-26]().
- **parse_link**: Uses `remote.parseUserLinkPro` (built-in) or third-party providers like `TavilySearch` to extract readable content from a specific URL [src/renderer/packages/model-calls/toolsets/web-search.ts:60-83](). Built-in parsing requires a license key [src/renderer/packages/model-calls/toolsets/web-search.test.ts:53-57]().

### Knowledge Base
- **query_knowledge_base**: Performs semantic search using the `knowledgeBaseController` [src/renderer/packages/model-calls/toolsets/knowledge-base.ts:19-21]().
- **read_file_chunks**: Allows the model to read specific document chunks after identifying them via search [src/renderer/packages/model-calls/toolsets/knowledge-base.ts:58-60]().

### Image OCR
If a model does not support native vision, Chatbox can perform OCR before sending the message [src/renderer/packages/model-calls/stream-text.ts:92-120](). It uses either a user-configured OCR model or the built-in `chatbox-ocr-1` [src/renderer/packages/model-calls/stream-text.ts:106-115]().

Sources: [src/renderer/packages/model-calls/toolsets/web-search.ts:19-97](), [src/renderer/packages/model-calls/toolsets/knowledge-base.ts:5-62](), [src/renderer/packages/model-calls/stream-text.ts:92-120]()

## UI Representation

Tool calls are rendered using the `ToolCallPartUI` component, which handles different states (loading, success, error) and provides tool-specific visualizations like search result cards [src/renderer/components/message-parts/ToolCallPartUI.tsx:97-158]().

- **Icons**: Tools are mapped to specific icons (e.g., `web_search` to `IconWorld`, `query_knowledge_base` to `IconDatabase`) [src/renderer/components/message-parts/ToolCallPartUI.tsx:77-93]().
- **Error Handling**: Detailed error messages are extracted and displayed if a tool call fails, using `ChatboxAIErrorMessage` for known error codes [src/renderer/components/message-parts/ToolCallPartUI.tsx:42-60]().

Sources: [src/renderer/components/message-parts/ToolCallPartUI.tsx:34-93](), [src/renderer/components/message-parts/ToolCallPartUI.tsx:97-158]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/renderer/Sidebar.tsx](src/renderer/Sidebar.tsx)
- [src/renderer/components/common/MessageLayoutPreview.tsx](src/renderer/components/common/MessageLayoutPreview.tsx)
- [src/renderer/components/settings/provider/ProviderList.tsx](src/renderer/components/settings/provider/ProviderList.tsx)
- [src/renderer/modals/SessionSettings.tsx](src/renderer/modals/SessionSettings.tsx)
- [src/renderer/routes/about.tsx](src/renderer/routes/about.tsx)
- [src/renderer/routes/index.tsx](src/renderer/routes/index.tsx)
- [src/renderer/routes/session/$sessionId.tsx](src/renderer/routes/session/$sessionId.tsx)
- [src/renderer/routes/settings/chat.tsx](src/renderer/routes/settings/chat.tsx)
- [src/renderer/routes/settings/route.tsx](src/renderer/routes/settings/route.tsx)
- [src/renderer/utils/feature-flags.ts](src/renderer/utils/feature-flags.ts)

</details>



This document provides a high-level overview of Chatbox's user interface architecture, component system, and design patterns. It covers the React-based UI architecture, the layout system, and how the interface adapts across different platforms.

For detailed information about specific UI components like `Sidebar`, `MessageList`, and `InputBox`, see [Core Interface Components](#5.1). For configuration panels and settings dialogs, see [Settings and Configuration UI](#5.2). For the theme system and design tokens, see [Theme System](#5.3). For multi-language support and localization, see [Internationalization (i18n)](#5.4). For keyboard navigation and accessibility, see [Keyboard Shortcuts and Navigation](#5.5). For markdown and media rendering, see [Message Rendering and Display](#5.6).

## UI Architecture Overview

Chatbox uses a React-based renderer process, combining **Material-UI (MUI)** and **Mantine** component libraries. The application utilizes **TanStack Router** for navigation and **NiceModal** for imperative modal management.

### UI Architecture Diagram

```mermaid
graph TB
    subgraph "Root Layout & Providers"
        MantineProvider["MantineProvider"]
        MUIThemeProvider["MUI ThemeProvider"]
        NiceModalProvider["NiceModal.Provider"]
        Router["TanStack Router (Outlet)"]
    end
    
    subgraph "Main Application Shell"
        AppShell["Flex Container (h-full)"]
        Sidebar["Sidebar.tsx (SwipeableDrawer)"]
        MainContent["Main Content Area (flex-col)"]
    end
    
    subgraph "Primary Routes"
        IndexRoute["/ (Index.tsx)"]
        SessionRoute["/session/$sessionId ($sessionId.tsx)"]
        SettingsRoute["/settings (route.tsx)"]
        AboutRoute["/about (about.tsx)"]
    end
    
    subgraph "Key UI Entities"
        SessionList["SessionList.tsx"]
        MessageList["MessageList.tsx"]
        InputBox["InputBox.tsx"]
        SessionSettings["SessionSettings.tsx (Modal)"]
    end
    
    NiceModalProvider --> AppShell
    AppShell --> Sidebar
    AppShell --> MainContent
    MainContent --> Router
    
    Router --> IndexRoute
    Router --> SessionRoute
    Router --> SettingsRoute
    Router --> AboutRoute
    
    Sidebar --> SessionList
    SessionRoute --> MessageList
    SessionRoute --> InputBox
    SessionRoute --> SessionSettings
```

Sources: [src/renderer/Sidebar.tsx:121-145](), [src/renderer/routes/index.tsx:35-44](), [src/renderer/routes/session/$sessionId.tsx:170-193](), [src/renderer/routes/settings/route.tsx:105-125]()

## Component Hierarchy and Layout Structure

The UI is organized into a sidebar for navigation and a main content area that dynamically switches based on the active route.

### Sidebar and Navigation
The `Sidebar` component [src/renderer/Sidebar.tsx:36]() uses a `SwipeableDrawer` from MUI to manage navigation. It features a responsive width [src/renderer/Sidebar.tsx:49]() and supports a "Chat" vs "Task" mode toggle via `SegmentedControl` [src/renderer/Sidebar.tsx:183-186]().

*   **Session Management**: Displays conversation history via `SessionList` [src/renderer/Sidebar.tsx:20]().
*   **Action Triggers**: Provides buttons for creating new chat sessions [src/renderer/Sidebar.tsx:59](), image creation sessions [src/renderer/Sidebar.tsx:68](), and tasks [src/renderer/Sidebar.tsx:76]().

### Chat Interface
The core chat experience is handled in the session route [src/renderer/routes/session/$sessionId.tsx:25](). It orchestrates the `Header`, `MessageList`, and `InputBox` components.

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Message Display** | `MessageList` | Renders the conversation history for a specific session [src/renderer/routes/session/$sessionId.tsx:174](). |
| **Input Area** | `InputBox` | Handles user text input, file attachments, and model selection [src/renderer/routes/session/$sessionId.tsx:178-190](). |
| **Configuration** | `SessionSettings` | A modal for adjusting session-specific parameters like system prompts and temperature [src/renderer/modals/SessionSettings.tsx:53](). |

## Settings and Configuration Layout

The settings interface [src/renderer/routes/settings/route.tsx:98]() uses a split-view layout. On desktop, it shows a vertical navigation bar on the left and content on the right. On mobile, it transitions to a full-screen drill-down list.

```mermaid
graph LR
    subgraph "Settings Navigation (ITEMS)"
        ChatboxAI["Chatbox AI"]
        Provider["Model Provider"]
        Models["Default Models"]
        Shortcuts["Keyboard Shortcuts"]
        General["General Settings"]
    end

    subgraph "Settings Components"
        ProviderList["ProviderList.tsx"]
        ChatSettings["/settings/chat (RouteComponent)"]
    end

    ChatboxAI --> ChatSettings
    Provider --> ProviderList
```

Sources: [src/renderer/routes/settings/route.tsx:29-92](), [src/renderer/components/settings/provider/ProviderList.tsx:38](), [src/renderer/routes/settings/chat.tsx:25]()

## Responsive Design and Platform Adaptations

Chatbox dynamically adjusts its interface based on screen size and target platform:

*   **Screen Adaptation**: The `useIsSmallScreen` hook [src/renderer/hooks/useScreenChange.ts]() is used extensively to switch between persistent sidebars and temporary drawers [src/renderer/Sidebar.tsx:123]().
*   **Platform Specifics**: 
    *   **macOS/Windows**: Reserved space for window controls is handled by `useNeedRoomForWinControls` [src/renderer/Sidebar.tsx:153]().
    *   **iOS**: Swipe-to-open functionality is enabled specifically for iOS [src/renderer/Sidebar.tsx:144]().
    *   **Mobile**: Certain desktop-only features like keyboard shortcuts are hidden [src/renderer/routes/settings/route.tsx:78-86]().
*   **RTL Support**: The UI layout is flipped for Arabic (`ar`) language support, affecting drawer anchors and text direction [src/renderer/Sidebar.tsx:122-142]().

## User Interaction Patterns

*   **Imperative Modals**: Using `@ebay/nice-modal-react`, complex UIs like `SessionSettingsModal` [src/renderer/modals/SessionSettings.tsx:53]() can be invoked from business logic without prop-drilling.
*   **Message Layouts**: Users can choose between "Classic" (left-aligned) and "Bubble" message layouts [src/renderer/components/common/MessageLayoutPreview.tsx:15-22]().
*   **Real-time Updates**: The UI reflects generation states (e.g., `generating` flag) to show/hide stop buttons and scroll to bottom automatically [src/renderer/routes/session/$sessionId.tsx:187-189]().

Sources: [src/renderer/routes/session/$sessionId.tsx:148-157](), [src/renderer/modals/SessionSettings.tsx:156-169](), [src/renderer/components/common/MessageLayoutPreview.tsx:24-52]()

---

# Page: Core Interface Components

# Core Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [biome.json](biome.json)
- [src/renderer/Sidebar.tsx](src/renderer/Sidebar.tsx)
- [src/renderer/components/InputBox/InputBox.tsx](src/renderer/components/InputBox/InputBox.tsx)
- [src/renderer/components/chat/CompactionStatus.tsx](src/renderer/components/chat/CompactionStatus.tsx)
- [src/renderer/components/chat/MessageList.tsx](src/renderer/components/chat/MessageList.tsx)
- [src/renderer/components/chat/SummaryMessage.tsx](src/renderer/components/chat/SummaryMessage.tsx)
- [src/renderer/components/common/AdaptiveModal.tsx](src/renderer/components/common/AdaptiveModal.tsx)
- [src/renderer/components/common/ConfirmDeleteButton.tsx](src/renderer/components/common/ConfirmDeleteButton.tsx)
- [src/renderer/components/common/TextFieldReset.tsx](src/renderer/components/common/TextFieldReset.tsx)
- [src/renderer/components/session/SessionItem.tsx](src/renderer/components/session/SessionItem.tsx)
- [src/renderer/components/session/SessionList.tsx](src/renderer/components/session/SessionList.tsx)
- [src/renderer/components/session/ThreadHistoryDrawer.tsx](src/renderer/components/session/ThreadHistoryDrawer.tsx)
- [src/renderer/components/settings/provider/ProviderList.tsx](src/renderer/components/settings/provider/ProviderList.tsx)
- [src/renderer/modals/MessageEdit.tsx](src/renderer/modals/MessageEdit.tsx)
- [src/renderer/routes/about.tsx](src/renderer/routes/about.tsx)
- [src/renderer/routes/settings/route.tsx](src/renderer/routes/settings/route.tsx)
- [src/renderer/utils/feature-flags.ts](src/renderer/utils/feature-flags.ts)

</details>



This page documents the primary user interface components that form the visual and interactive foundation of Chatbox. These components include the sidebar, input box, message list, and settings navigation.

## Overview

The Chatbox UI is built using a component-based architecture leveraging **Mantine** and **Material-UI** for visual elements, **Jotai** for state management, and **TanStack Router** for navigation. The core interface is designed to be responsive, adapting between desktop and mobile layouts.

### Overall Layout Architecture

The application structure is defined by a persistent sidebar and a main content area managed by TanStack Router's `Outlet`.

Title: Main Layout and Component Hierarchy
```mermaid
graph TB
    subgraph "Main Layout (renderer/routes/__root.tsx)"
        Sidebar["Sidebar.tsx"]
        MainContent["Outlet (Route Content)"]
    end

    subgraph "Core Components"
        Sidebar --> SessionList["components/session/SessionList.tsx"]
        Sidebar --> TaskSessionList["components/session/TaskSessionList.tsx"]
        MainContent --> MessageList["components/chat/MessageList.tsx"]
        MainContent --> InputBox["components/InputBox/InputBox.tsx"]
    end

    subgraph "State Management"
        UIStore["useUIStore (stores/uiStore)"]
        SettingsStore["settingsStore (stores/settingsStore)"]
        Atoms["Jotai Atoms (stores/atoms)"]
    end

    Sidebar -.->|"reads/writes"| UIStore
    InputBox -.->|"reads/writes"| UIStore
    InputBox -.->|"reads"| SettingsStore
    InputBox -.->|"uses"| Atoms
    MessageList -.->|"reads"| Atoms
```

**Sources:** [src/renderer/Sidebar.tsx:36-46](), [src/renderer/components/InputBox/InputBox.tsx:73-78](), [src/renderer/components/chat/MessageList.tsx:35-47]()

## Sidebar Component

The `Sidebar` serves as the primary navigation hub, containing session lists and access to global settings. It uses a `SwipeableDrawer` from Material-UI for responsive behavior.

### Responsive Behavior
The sidebar adapts based on screen size using the `useIsSmallScreen` hook:
*   **Desktop:** `variant="persistent"`. The sidebar can be toggled but stays in the layout flow [src/renderer/Sidebar.tsx:123-124]().
*   **Mobile:** `variant="temporary"`. The sidebar acts as an overlay drawer with a width of `75vw` [src/renderer/Sidebar.tsx:123-136]().

### Key Features
*   **Resizing:** On desktop, users can drag the right edge to adjust `sidebarWidth` (constrained between 200px and 500px), which is persisted in `uiStore` [src/renderer/Sidebar.tsx:103-105]().
*   **Mode Switching:** If `taskMode` is enabled via `featureFlags`, a `SegmentedControl` allows switching between 'chat' and 'task' lists [src/renderer/Sidebar.tsx:182-186]().
*   **Session Management:** Contains `SessionList` for standard chats and `TaskSessionList` for autonomous agent tasks [src/renderer/Sidebar.tsx:20-21]().

**Sources:** [src/renderer/Sidebar.tsx:36-152](), [src/renderer/utils/feature-flags.ts:3-8]()

## InputBox Component

The `InputBox` is the most complex UI component, handling text input, file attachments, model selection, and AI tool toggles.

### Input Lifecycle and State
The component uses `useMessageInput` for draft management, ensuring that unsent messages are preserved across session switches [src/renderer/components/InputBox/InputBox.tsx:199](). It also manages "pre-constructed" message parts (like images or files) using a Jotai atom family scoped by session ID [src/renderer/components/InputBox/InputBox.tsx:202-204]().

Title: Input Submission Flow
```mermaid
graph LR
    Input["User Typing (Textarea)"] --> Draft["useMessageInput (Auto-save)"]
    Attachments["Files/Images"] --> PreState["atoms.inputBoxPreConstructedMessageFamily"]
    
    Draft & PreState --> Submit["onSubmit (InputBoxPayload)"]
    
    subgraph "InputBoxPayload (src/renderer/components/InputBox/InputBox.tsx)"
        constructedMessage["Message (Role: user)"]
        needGenerating["boolean (Trigger AI)"]
        onUserMessageReady["callback"]
    end
```

### Features and Capabilities
| Feature | Implementation | Source |
| :--- | :--- | :--- |
| **Attachments** | Supports `ImageMiniCard`, `FileMiniCard`, and `LinkMiniCard` | [src/renderer/components/InputBox/InputBox.tsx:100]() |
| **Web Browsing** | Toggle for search capability, stored in `sessionWebBrowsingMap` | [src/renderer/components/InputBox/InputBox.tsx:174-197]() |
| **Model Selection** | `ModelSelector` component for switching providers/models | [src/renderer/components/InputBox/InputBox.tsx:98]() |
| **Token Counting** | Real-time context token estimation via `useContextTokens` | [src/renderer/components/InputBox/InputBox.tsx:62]() |
| **MCP Integration** | `MCPMenu` for managing Model Context Protocol tools | [src/renderer/components/InputBox/InputBox.tsx:99]() |
| **Compaction** | Displays `CompactionStatus` when conversation summarizing is active | [src/renderer/components/InputBox/InputBox.tsx:92]() |

**Sources:** [src/renderer/components/InputBox/InputBox.tsx:114-206](), [src/renderer/components/chat/CompactionStatus.tsx:43-146]()

## MessageList Component

The `MessageList` handles the rendering of the conversation history. It utilizes `react-virtuoso` for high-performance rendering of long chat histories [src/renderer/components/chat/MessageList.tsx:31]().

### Message Organization
*   **Grouping:** It groups the latest user message and assistant response into a single `MessageRenderItem` of type 'group' for better visual coherence [src/renderer/components/chat/MessageList.tsx:125-170]().
*   **Summaries:** Intersperses `SummaryMessage` components when conversation compaction has occurred, allowing users to expand and view summarized context [src/renderer/components/chat/SummaryMessage.tsx:22-141]().
*   **Editing:** Messages can be edited via the `MessageEdit` modal, which supports role switching and content part modification [src/renderer/modals/MessageEdit.tsx:11-31]().

**Sources:** [src/renderer/components/chat/MessageList.tsx:103-172](), [src/renderer/components/chat/SummaryMessage.tsx:22-53]()

## Settings Interface

The settings UI is structured as a nested routing system under `/settings`.

### Settings Navigation
The `SettingsRoot` component organizes configuration into categories using an `ITEMS` array [src/renderer/routes/settings/route.tsx:29-92]().

*   **Chatbox AI:** Specialized view for Chatbox's native service [src/renderer/routes/settings/route.tsx:31-34]().
*   **Model Providers:** Managed via `ProviderList`, allowing users to add, import, or configure third-party APIs like OpenAI, Claude, or local models [src/renderer/components/settings/provider/ProviderList.tsx:38-138]().
*   **General Settings:** Covers UI preferences, language, and global app behavior [src/renderer/routes/settings/route.tsx:88-91]().

### Provider Management Flow
The `ProviderList` allows for dynamic management of AI backends:
1.  **Selection:** Uses TanStack Router params (`$providerId`) to display the configuration for a specific provider [src/renderer/components/settings/provider/ProviderList.tsx:65-66]().
2.  **Import:** Supports "Import from clipboard" on desktop platforms [src/renderer/components/settings/provider/ProviderList.tsx:126-134]().
3.  **Visual Feedback:** An `Indicator` component shows which providers are currently active/configured [src/renderer/components/settings/provider/ProviderList.tsx:102-109]().

**Sources:** [src/renderer/routes/settings/route.tsx:128-193](), [src/renderer/components/settings/provider/ProviderList.tsx:38-138]()

---

# Page: Settings and Configuration UI

# Settings and Configuration UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/renderer/components/common/MessageLayoutPreview.tsx](src/renderer/components/common/MessageLayoutPreview.tsx)
- [src/renderer/components/settings/provider/AddProviderModal.tsx](src/renderer/components/settings/provider/AddProviderModal.tsx)
- [src/renderer/components/settings/provider/ImportProviderModal.tsx](src/renderer/components/settings/provider/ImportProviderModal.tsx)
- [src/renderer/modals/AttachLink.tsx](src/renderer/modals/AttachLink.tsx)
- [src/renderer/modals/ClearSessionList.tsx](src/renderer/modals/ClearSessionList.tsx)
- [src/renderer/modals/ExportChat.tsx](src/renderer/modals/ExportChat.tsx)
- [src/renderer/modals/ModelEdit.tsx](src/renderer/modals/ModelEdit.tsx)
- [src/renderer/modals/SessionSettings.tsx](src/renderer/modals/SessionSettings.tsx)
- [src/renderer/modals/Settings.tsx](src/renderer/modals/Settings.tsx)
- [src/renderer/modals/ThreadNameEdit.tsx](src/renderer/modals/ThreadNameEdit.tsx)
- [src/renderer/modals/Welcome.tsx](src/renderer/modals/Welcome.tsx)
- [src/renderer/routes/index.tsx](src/renderer/routes/index.tsx)
- [src/renderer/routes/session/$sessionId.tsx](src/renderer/routes/session/$sessionId.tsx)
- [src/renderer/routes/settings/chat.tsx](src/renderer/routes/settings/chat.tsx)
- [src/renderer/routes/settings/chatbox-ai.tsx](src/renderer/routes/settings/chatbox-ai.tsx)
- [src/renderer/routes/settings/index.tsx](src/renderer/routes/settings/index.tsx)
- [src/renderer/routes/settings/provider/chatbox-ai/index.tsx](src/renderer/routes/settings/provider/chatbox-ai/index.tsx)
- [src/renderer/routes/settings/provider/index.tsx](src/renderer/routes/settings/provider/index.tsx)
- [src/renderer/routes/settings/provider/route.tsx](src/renderer/routes/settings/provider/route.tsx)
- [src/renderer/stores/authInfoStore.ts](src/renderer/stores/authInfoStore.ts)

</details>



## Purpose and Scope

The Settings and Configuration UI provides user-facing interfaces for configuring Chatbox at global, session, and model levels. This includes session-specific configuration through the `SessionSettingsModal`, global settings through TanStack Router-driven routes (e.g., `/settings/chat`, `/settings/general`), and specialized interfaces for Model Context Protocol (MCP) and provider-specific parameters.

## Configuration System Architecture

The configuration system is built on a multi-layered architecture where UI components interact with stores for state management, which are then persisted to storage via platform-specific adapters.

### High-Level Configuration Components

The diagram below maps the UI entry points to the underlying state management entities.

**Natural Language to Code Entity Space: Configuration Entry Points**

```mermaid
graph TD
    subgraph "Modal Dialogs (NiceModal)"
        SessionSettingsModal["SessionSettingsModal"]
        ModelEdit["ModelEdit"]
        ExportChat["ExportChat"]
        ThreadNameEdit["ThreadNameEdit"]
    end
    
    subgraph "Settings Routes (TanStack Router)"
        GeneralSettings["/settings/general"]
        ChatSettings["/settings/chat"]
        MCPSettings["/settings/mcp"]
        ProviderSettings["/settings/provider/$providerId"]
        ChatboxAISettings["/settings/chatbox-ai"]
    end
    
    subgraph "State & Storage Entities"
        useSettingsStore["useSettingsStore (Jotai/Zustand)"]
        useChatStore["useChatStore (Sessions)"]
        storage["storage (libsql/SQLite/StoreStorage)"]
    end
    
    SessionSettingsModal --> useChatStore
    ModelEdit --> useSettingsStore
    GeneralSettings --> useSettingsStore
    ChatSettings --> useSettingsStore
    ChatboxAISettings --> useSettingsStore
    
    useSettingsStore --> storage
    useChatStore --> storage
```

Sources:
- [src/renderer/modals/Settings.tsx:128-205]()
- [src/renderer/modals/SessionSettings.tsx:47-143]()
- [src/renderer/routes/settings/chat.tsx:27]()
- [src/renderer/routes/settings/provider/route.tsx:15]()

## Session-Specific Configuration

### SessionSettingsModal Component

The `SessionSettingsModal` is used to configure individual conversations. It allows overriding global defaults for specific sessions, including model selection, system prompts, and visual identifiers like assistant avatars.

#### Session Configuration Logic
When a user saves changes in the modal, the `applySessionChanges` function updates the session object, specifically handling the system prompt by searching for or creating a message with the `system` role [src/renderer/modals/SessionSettings.tsx:110-126]().

| Feature | Implementation | File Reference |
| :--- | :--- | :--- |
| **Assistant Avatar** | `AssistantAvatar` component with `FileButton` for uploads | [src/renderer/modals/SessionSettings.tsx:172-210]() |
| **System Prompt** | `Textarea` mapped to a `system` role message | [src/renderer/modals/SessionSettings.tsx:71-79]() |
| **Context Limit** | `MaxContextMessageCountSlider` component | [src/renderer/modals/SessionSettings.tsx:38]() |
| **Model Params** | `SliderWithInput` for Temperature and Top P | [src/renderer/modals/SessionSettings.tsx:39]() |
| **Auto-Save** | `updateSession` call in `onSave` | [src/renderer/modals/SessionSettings.tsx:133-141]() |

Sources:
- [src/renderer/modals/SessionSettings.tsx:53-150]()
- [src/renderer/modals/SessionSettings.tsx:172-210]()

## Global Settings Routes

The global settings interface is implemented as a set of nested routes under `/settings`, managed by a `modalRouter` [src/renderer/modals/Settings.tsx:101]().

### General Settings (`/settings/general`)
This route handles core application behavior and data management. It allows users to configure the application's appearance and system-level behaviors.

*   **Display Settings**: Language selection, Theme (System, Light, Dark), and Font Size adjustments.
*   **Network Proxy**: Configuration for SOCKS5/HTTP proxies to route LLM requests.
*   **Desktop Specifics**: Auto-launch and automatic update toggles for the Electron environment.

### Chat Settings (`/settings/chat`)
Manages global defaults for all new conversations [src/renderer/routes/settings/chat.tsx:25-31]().

*   **Global Avatars**: Sets the `userAvatarKey` and `defaultAssistantAvatarKey` in the `useSettingsStore`. These are stored as blobs via `storage.setBlob` [src/renderer/routes/settings/chat.tsx:43-122]().
*   **Default Parameters**:
    *   **Default Prompt**: The initial system instruction for new chats, resettable to `getDefaultPrompt()` [src/renderer/routes/settings/chat.tsx:131-157]().
    *   **Inference Params**: Global defaults for Temperature, Top P, and Max Tokens [src/renderer/routes/settings/chat.tsx:168-200]().
*   **Message Layout**: Choice between `Classic` (left-aligned) and `Bubble` styles via `MessageLayoutSelector` [src/renderer/routes/settings/chat.tsx:203-207]().

Sources:
- [src/renderer/routes/settings/chat.tsx:1-210]()
- [src/renderer/components/common/MessageLayoutPreview.tsx:24-52]()

## Specialized Configuration Interfaces

### Model Editing (`ModelEdit` Modal)
Used for adding or modifying specific model configurations within a provider, including capability detection.

**Code Entity Space: Model Testing Flow**

```mermaid
sequenceDiagram
    participant U as User (UI)
    participant ME as ModelEdit (NiceModal)
    participant MT as model-tester.ts (testModelCapabilities)
    participant PA as platform.ts (getConfig)
    participant AD as adapters (createModelDependencies)
    
    U->>ME: Input Model ID
    U->>ME: Click "Test Model"
    ME->>PA: platform.getConfig()
    ME->>AD: createModelDependencies()
    ME->>MT: testModelCapabilities(modelId, providerId, settings, ...)
    MT-->>ME: onStateChange(ModelTestState)
    Note over ME: Auto-enable 'vision' or 'tool_use' if success
    ME->>U: Display test results
```

Sources:
- [src/renderer/modals/ModelEdit.tsx:45-69]()
- [src/renderer/modals/ModelEdit.tsx:140-185]()

### Provider Configuration (`/settings/provider`)
The provider settings interface allows managing both system-defined and custom LLM providers [src/renderer/routes/settings/provider/route.tsx:30-53]().

*   **Provider List**: Displays available providers, filtering out certain system providers based on license status or platform [src/renderer/routes/settings/provider/route.tsx:39-53]().
*   **Import/Export**: Supports importing provider configurations via deep links (base64 encoded JSON) or clipboard [src/renderer/routes/settings/provider/route.tsx:88-120]().
*   **Custom Providers**: Users can add their own providers via `AddProviderModal` [src/renderer/routes/settings/provider/route.tsx:143]().

Sources:
- [src/renderer/routes/settings/provider/route.tsx:1-153]()

## Data Flow and Persistence

Settings are managed via `useSettingsStore`, which provides the `setSettings` action to update the global state.

1.  **UI Interaction**: User modifies a setting (e.g., changes `temperature`).
2.  **State Update**: `setSettings({ temperature: v })` is called [src/renderer/routes/settings/chat.tsx:185]().
3.  **Persistence**: The store hook triggers a write to the underlying storage (SQLite/libsql) or platform-specific `StoreStorage` [src/renderer/routes/settings/chat.tsx:61-62]().
4.  **Reactivity**: Components observing the `useSettingsStore` re-render immediately.

### Export and Thread Management
*   **ExportChat**: Allows exporting session history to Markdown, TXT, or HTML formats using `exportSessionChat` [src/renderer/modals/ExportChat.tsx:12-30]().
*   **ThreadNameEdit**: Facilitates renaming specific threads within a session by calling `editThread` [src/renderer/modals/ThreadNameEdit.tsx:33-37]().

Sources:
- [src/renderer/modals/ExportChat.tsx:10-30]()
- [src/renderer/modals/ThreadNameEdit.tsx:9-37]()
- [src/renderer/routes/settings/chat.tsx:16-27]()

## Summary of Configuration Modals

| Modal Class | Purpose | Source |
| :--- | :--- | :--- |
| `SessionSettingsModal` | Per-session model, prompt, and avatar overrides | [src/renderer/modals/SessionSettings.tsx:53]() |
| `ModelEdit` | Custom model ID, type, and capability definition | [src/renderer/modals/ModelEdit.tsx:13]() |
| `ThreadNameEdit` | Renaming specific threads in a session | [src/renderer/modals/ThreadNameEdit.tsx:11]() |
| `ExportChat` | Exporting conversations to HTML/Markdown/TXT | [src/renderer/modals/ExportChat.tsx:12]() |
| `SettingsModal` | Main container for the routed settings UI | [src/renderer/modals/Settings.tsx:38]() |
| `Welcome` | Initial setup guide for selecting a provider | [src/renderer/modals/Welcome.tsx:8]() |

Sources:
- [src/renderer/modals/SessionSettings.tsx:53]()
- [src/renderer/modals/ModelEdit.tsx:13]()
- [src/renderer/modals/ThreadNameEdit.tsx:11]()
- [src/renderer/modals/ExportChat.tsx:12]()
- [src/renderer/modals/Settings.tsx:38]()
- [src/renderer/modals/Welcome.tsx:8]()

---

# Page: Theme System

# Theme System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/renderer/components/common/ScalableIcon.tsx](src/renderer/components/common/ScalableIcon.tsx)
- [src/renderer/components/layout/Header.tsx](src/renderer/components/layout/Header.tsx)
- [src/renderer/components/layout/Page.tsx](src/renderer/components/layout/Page.tsx)
- [src/renderer/components/settings/mcp/ServerRegistrySpotlight.tsx](src/renderer/components/settings/mcp/ServerRegistrySpotlight.tsx)
- [src/renderer/hooks/useAppTheme.ts](src/renderer/hooks/useAppTheme.ts)
- [src/renderer/routes/copilots/-components/CopilotDetailModal.tsx](src/renderer/routes/copilots/-components/CopilotDetailModal.tsx)
- [src/renderer/routes/image-creator/-components/EmptyState.tsx](src/renderer/routes/image-creator/-components/EmptyState.tsx)
- [src/renderer/static/globals.css](src/renderer/static/globals.css)
- [src/renderer/static/index.css](src/renderer/static/index.css)

</details>



## Purpose and Scope

The Theme System manages the visual appearance of the Chatbox application, controlling light/dark mode and providing a consistent design language across all UI components. The system integrates two UI frameworks (**Material-UI** and **Mantine**) with custom color tokens and supports automatic theme detection based on system preferences. It also leverages Tailwind CSS and a global CSS variable system for unified styling.

**Sources:** [src/renderer/static/globals.css:1-149](), [src/renderer/hooks/useAppTheme.ts:9-23]()

---

## Architecture Overview

The theme system consists of multiple layers working together to provide a cohesive experience across platforms. It synchronizes React state with DOM attributes and platform-native settings.

### Theme Resolution and Propagation
The following diagram maps the relationship between the natural language concept of "Theming" and the specific code entities responsible for its execution.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserPref["User Theme Preference"]
        SysDetect["System Dark Mode Detection"]
        Visuals["Visual Components"]
    end

    subgraph "Code Entity Space"
        settingsStore["settingsStore<br/>(state.theme)"]
        uiStore["uiStore<br/>(state.realTheme)"]
        useAppTheme["useAppTheme.ts<br/>(Hook)"]
        switchTheme["switchTheme()<br/>(Function)"]
        platform["platform.ts<br/>(Adapter)"]
        globalsCSS["globals.css<br/>(CSS Variables)"]
    end

    UserPref -.-> settingsStore
    settingsStore --> useAppTheme
    useAppTheme --> switchTheme
    switchTheme --> uiStore
    
    SysDetect -.-> platform
    platform -- "shouldUseDarkColors()" --> switchTheme
    
    uiStore -- "realTheme" --> globalsCSS
    globalsCSS -.-> Visuals
```

**Sources:** [src/renderer/hooks/useAppTheme.ts:9-51](), [src/renderer/static/globals.css:89-149](), [src/renderer/components/layout/Page.tsx:18-29]()

---

## Global CSS Variable System

Chatbox implements a robust CSS variable system in `globals.css` that serves as the single source of truth for colors, spacing, and border radii. These variables are consumed by Tailwind, Mantine, and custom components.

### Color Tokens and Semantic Aliases
The system defines base tokens (e.g., `--chatbox-tint-brand`) and semantic aliases (e.g., `--chatbox-background-primary`) that swap values based on the `data-mantine-color-scheme` attribute.

| Variable | Light Mode | Dark Mode |
|----------|------------|-----------|
| `--chatbox-background-primary` | `#ffffff` | `#242424` |
| `--chatbox-tint-primary` | `#212529` | `#ffffff` |
| `--chatbox-border-primary` | `#dee2e6` | `#495057` |
| `--chatbox-background-brand-primary` | `#228be6` | `#1971c2` |

### Design Tokens
- **Radius**: Defined from `none` (0rem) to `xxl` (2rem) [src/renderer/static/globals.css:7-13]().
- **Spacing**: Defined from `none` (0rem) to `xxl` (2rem) [src/renderer/static/globals.css:16-24]().

**Sources:** [src/renderer/static/globals.css:5-149]()

---

## UI Framework Integration

Chatbox uses a hybrid approach, integrating both Mantine and Material-UI (MUI) while keeping them synchronized.

### Mantine Integration
Mantine's color scheme is synchronized with the global CSS variables using the `:root[data-mantine-color-scheme]` selector. This allows Mantine components to use Chatbox-specific branding [src/renderer/static/globals.css:151-176]().

### Material-UI (MUI) Integration
The `useAppTheme` hook generates a Material-UI theme object via `getThemeDesign`. Because MUI cannot easily consume CSS variables for all properties, specific hex codes are injected for dark mode backgrounds [src/renderer/hooks/useAppTheme.ts:60-72]().

- **Dynamic Font Size**: MUI typography is scaled based on the user's `fontSize` setting [src/renderer/hooks/useAppTheme.ts:92]().
- **RTL Support**: For Arabic (`ar`), the theme direction is set to `rtl` and the font family is switched to `Cairo` [src/renderer/hooks/useAppTheme.ts:87-94]().

**Sources:** [src/renderer/hooks/useAppTheme.ts:53-105](), [src/renderer/static/globals.css:151-176]()

---

## Theme State and Switching Logic

Theme state is managed via `settingsStore` for persistence and `uiStore` for the "real" (resolved) theme.

### The switchTheme Function
The `switchTheme` function is the central entry point for theme changes [src/renderer/hooks/useAppTheme.ts:9-23]().

1. **Resolution**: If the theme is set to `Theme.System`, it calls `platform.shouldUseDarkColors()` to determine the current OS preference [src/renderer/hooks/useAppTheme.ts:12]().
2. **UI Update**: Updates `uiStore` with the `realTheme` ('light' or 'dark') [src/renderer/hooks/useAppTheme.ts:16]().
3. **Persistence**: Saves the choice to `localStorage` as `initial-theme` [src/renderer/hooks/useAppTheme.ts:19]().
4. **Native Sync**: On desktop, calls `platform.switchTheme` to update the Electron window chrome (title bars, etc.) [src/renderer/hooks/useAppTheme.ts:21]().

### Code Entity Mapping: State to DOM

```mermaid
graph LR
    subgraph "State Management"
        SStore["settingsStore.theme"]
        UIStore["uiStore.realTheme"]
    end

    subgraph "DOM Synchronization"
        HTMLAttr["html[data-theme]"]
        MantineAttr["html[data-mantine-color-scheme]"]
        TWClass["document.documentElement.classList ('dark')"]
    end

    SStore -- "Triggers switchTheme" --> UIStore
    UIStore -- "useLayoutEffect" --> HTMLAttr
    UIStore -- "useLayoutEffect" --> MantineAttr
    UIStore -- "useLayoutEffect" --> TWClass
```

**Sources:** [src/renderer/hooks/useAppTheme.ts:9-51](), [src/renderer/static/index.css:40-92]()

---

## Dark/Light Mode Implementation Details

### Attribute Injection
The `useAppTheme` hook uses `useLayoutEffect` to apply theme attributes to the DOM before the browser performs a paint:
- `data-theme` is set on the `<html>` tag [src/renderer/hooks/useAppTheme.ts:44]().
- The `dark` class is toggled on `document.documentElement` for Tailwind CSS support [src/renderer/hooks/useAppTheme.ts:46-50]().

### Custom Scrollbars
Scrollbars are themed globally in `index.css` using `::-webkit-scrollbar` selectors scoped to the theme attributes [src/renderer/static/index.css:48-133]().
- **Dark Mode**: Uses a transparent background with a `#b1b1b1` thumb [src/renderer/static/index.css:67-70]().
- **Light Mode**: Uses a transparent background with a `#c6c6c6` thumb [src/renderer/static/index.css:119-122]().

**Sources:** [src/renderer/hooks/useAppTheme.ts:42-51](), [src/renderer/static/index.css:40-142]()

---

## Layout and Responsive Theming

The theme system accounts for mobile safe areas and different platform UI requirements.

### Platform Safe Areas
CSS safe area variables ensure the UI does not overlap with hardware features like camera notches:
- Uses standard `env(safe-area-inset-*)` [src/renderer/static/index.css:149-152]().
- Provides fallback custom variables like `--mobile-safe-area-inset-top` [src/renderer/static/index.css:153-156]().

### Component Styling Patterns
Components utilize semantic CSS variables for theme-aware styling:
- **Copilot Detail**: Uses `border-chatbox-border-primary` for avatars and `bg-chatbox-background-brand-secondary` for tags [src/renderer/routes/copilots/-components/CopilotDetailModal.tsx:132-165]().
- **Empty States**: Uses `var(--chatbox-background-secondary)` for placeholder backgrounds [src/renderer/routes/image-creator/-components/EmptyState.tsx:23-40]().
- **Icons**: The `ScalableIcon` component uses `theme.scale` from Mantine to ensure icons scale appropriately with the UI [src/renderer/components/common/ScalableIcon.tsx:10-14]().

**Sources:** [src/renderer/static/index.css:144-197](), [src/renderer/routes/copilots/-components/CopilotDetailModal.tsx:132-165](), [src/renderer/components/common/ScalableIcon.tsx:10-14]()

---

# Page: Internationalization (i18n)

# Internationalization (i18n)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [script/translate.mjs](script/translate.mjs)
- [src/renderer/i18n/auth-error-overrides.ts](src/renderer/i18n/auth-error-overrides.ts)
- [src/renderer/i18n/index.ts](src/renderer/i18n/index.ts)
- [src/renderer/i18n/locales.ts](src/renderer/i18n/locales.ts)
- [src/renderer/i18n/locales/ar/translation.json](src/renderer/i18n/locales/ar/translation.json)
- [src/renderer/i18n/locales/de/translation.json](src/renderer/i18n/locales/de/translation.json)
- [src/renderer/i18n/locales/en/translation.json](src/renderer/i18n/locales/en/translation.json)
- [src/renderer/i18n/locales/es/translation.json](src/renderer/i18n/locales/es/translation.json)
- [src/renderer/i18n/locales/fr/translation.json](src/renderer/i18n/locales/fr/translation.json)
- [src/renderer/i18n/locales/it-IT/translation.json](src/renderer/i18n/locales/it-IT/translation.json)
- [src/renderer/i18n/locales/ja/translation.json](src/renderer/i18n/locales/ja/translation.json)
- [src/renderer/i18n/locales/ko/translation.json](src/renderer/i18n/locales/ko/translation.json)
- [src/renderer/i18n/locales/nb-NO/translation.json](src/renderer/i18n/locales/nb-NO/translation.json)
- [src/renderer/i18n/locales/pt-PT/translation.json](src/renderer/i18n/locales/pt-PT/translation.json)
- [src/renderer/i18n/locales/ru/translation.json](src/renderer/i18n/locales/ru/translation.json)
- [src/renderer/i18n/locales/sv/translation.json](src/renderer/i18n/locales/sv/translation.json)
- [src/renderer/i18n/locales/zh-Hans/translation.json](src/renderer/i18n/locales/zh-Hans/translation.json)
- [src/renderer/i18n/locales/zh-Hant/translation.json](src/renderer/i18n/locales/zh-Hant/translation.json)
- [src/renderer/i18n/parser.ts](src/renderer/i18n/parser.ts)
- [src/renderer/routes/settings/provider/chatbox-ai/-components/loginErrorMessage.ts](src/renderer/routes/settings/provider/chatbox-ai/-components/loginErrorMessage.ts)
- [src/renderer/routes/settings/provider/chatbox-ai/-components/useLogin.ts](src/renderer/routes/settings/provider/chatbox-ai/-components/useLogin.ts)

</details>



This page documents the internationalization (i18n) system in Chatbox, which enables the application to support multiple languages. It covers the architecture, implementation details, supported languages, and provides guidance for developers working with the i18n system or adding new translations.

## Architecture Overview

Chatbox uses `i18next` combined with `react-i18next` for internationalization. The system consists of several key components that work together to provide multilingual support throughout the application.

### i18n System Architecture

**Diagram: Core i18n System Components**

```mermaid
graph TB
    i18nInit["i18n.use(initReactI18next).init()"] --> i18nInstance["i18next instance"]
    i18nInstance --> resources["resources object"]
    i18nInstance --> fallbackLng["fallbackLng: 'en'"]
    i18nInstance --> interpolation["interpolation config"]
    
    resources --> enResource["en: { translation: {...} }"]
    resources --> zhHansResource["zh-Hans: { translation: {...} }"]
    resources --> zhHantResource["zh-Hant: { translation: {...} }"]
    resources --> jaResource["ja: { translation: {...} }"]
    resources --> koResource["ko: { translation: {...} }"]
    resources --> ruResource["ru: { translation: {...} }"]
    resources --> deResource["de: { translation: {...} }"]
    resources --> frResource["fr: { translation: {...} }"]
    resources --> esResource["es: { translation: {...} }"]
    resources --> ptPTResource["pt-PT: { translation: {...} }"]
    resources --> itITResource["it-IT: { translation: {...} }"]
    resources --> svResource["sv: { translation: {...} }"]
    resources --> arResource["ar: { translation: {...} }"]
    resources --> nbNOResource["nb-NO: { translation: {...} }"]
    
    i18nInstance --> useTranslation["useTranslation() hook"]
    useTranslation --> tFunction["t() function"]
    useTranslation --> i18nObject["i18n object"]
    
    tFunction --> translatedText["Translated UI Text"]
```

Sources: [src/renderer/i18n/index.ts:1-131](), [src/renderer/i18n/parser.ts:1-42]()

### Translation File Structure

**Diagram: Translation JSON File Organization**

```mermaid
graph TD
    localesDir["src/renderer/i18n/locales/"] --> enDir["en/"]
    localesDir --> zhHansDir["zh-Hans/"]
    localesDir --> zhHantDir["zh-Hant/"]
    localesDir --> jaDir["ja/"]
    localesDir --> koDir["ko/"]
    localesDir --> ruDir["ru/"]
    localesDir --> deDir["de/"]
    localesDir --> frDir["fr/"]
    localesDir --> esDir["es/"]
    localesDir --> ptPTDir["pt-PT/"]
    localesDir --> nbNODir["nb-NO/"]
    
    enDir --> enTranslation["translation.json"]
    zhHansDir --> zhHansTranslation["translation.json"]
    zhHantDir --> zhHantTranslation["translation.json"]
    jaDir --> jaTranslation["translation.json"]
    koDir --> koTranslation["translation.json"]
    ruDir --> ruTranslation["translation.json"]
    deDir --> deTranslation["translation.json"]
    frDir --> frTranslation["translation.json"]
    esDir --> esTranslation["translation.json"]
    ptPTDir --> ptPTTranslation["translation.json"]
```

Each translation file contains a flat JSON object where keys are consistent across all languages and values are localized strings. Example keys include: `"Settings"`, `"About"`, `"API Key"`, and `"Knowledge Base"`.

Sources: [src/renderer/i18n/locales/en/translation.json:1-100](), [src/renderer/i18n/locales/zh-Hans/translation.json:1-100](), [src/renderer/i18n/locales/ja/translation.json:1-100]()

## Supported Languages

Chatbox currently supports the following languages:

| Language Code | Display Name | Translation File |
|--------------|--------------|------------------|
| en | English | `en/translation.json` |
| zh-Hans | 简体中文 (Simplified Chinese) | `zh-Hans/translation.json` |
| zh-Hant | 繁體中文 (Traditional Chinese) | `zh-Hant/translation.json` |
| ja | 日本語 (Japanese) | `ja/translation.json` |
| ko | 한국어 (Korean) | `ko/translation.json` |
| ru | Русский (Russian) | `ru/translation.json` |
| de | Deutsch (German) | `de/translation.json` |
| fr | Français (French) | `fr/translation.json` |
| es | Español (Spanish) | `es/translation.json` |
| pt-PT | Português (Portuguese) | `pt-PT/translation.json` |
| it-IT | Italiano (Italian) | `it-IT/translation.json` |
| sv | Svenska (Swedish) | `sv/translation.json` |
| ar | العربية (Arabic) | `ar/translation.json` |
| nb-NO | Norsk bokmål (Norwegian) | `nb-NO/translation.json` |

Sources: [src/renderer/i18n/locales/en/translation.json](), [src/renderer/i18n/locales/zh-Hans/translation.json](), [src/renderer/i18n/locales/ja/translation.json](), [src/renderer/i18n/locales/ko/translation.json](), [src/renderer/i18n/locales/ru/translation.json](), [src/renderer/i18n/locales/de/translation.json](), [src/renderer/i18n/locales/fr/translation.json](), [src/renderer/i18n/locales/es/translation.json](), [src/renderer/i18n/locales/pt-PT/translation.json](), [src/renderer/i18n/locales/ar/translation.json](), [src/renderer/i18n/locales/nb-NO/translation.json]()

## Implementation Details

### i18next Configuration

The i18n system is initialized through the `i18n` instance exported from `src/renderer/i18n/index.ts`. The configuration process:

1.  Imports translation JSON files from each language directory.
2.  Calls `i18n.use(initReactI18next)` to integrate with React.
3.  Calls `i18n.init()` with configuration options.
4.  Sets `fallbackLng` to `'en'` for missing translations. [src/renderer/i18n/index.ts:119]()
5.  Configures `interpolation` with `escapeValue: false` to allow HTML/React components in translations. [src/renderer/i18n/index.ts:123]()

**Diagram: i18n Initialization Flow**

```mermaid
flowchart TD
    importTranslations["Import translation.json files"] --> importEn["import en from './locales/en/translation.json'"]
    importTranslations --> importZhHans["import zhHans from './locales/zh-Hans/translation.json'"]
    importTranslations --> importOthers["import ja, ko, ru, de, fr, es, pt-PT, it-IT, sv, ar, nb-NO"]
    
    importEn --> buildResources["Build resources object"]
    importZhHans --> buildResources
    importOthers --> buildResources
    
    buildResources --> resources["resources: { en: {translation: en}, 'zh-Hans': {translation: zhHans}, ... }"]
    
    resources --> i18nUse["i18n.use(initReactI18next)"]
    i18nUse --> i18nInit["i18n.init({ resources, fallbackLng, interpolation })"]
    i18nInit --> exportI18n["export default i18n"]
```

Sources: [src/renderer/i18n/index.ts:1-131]()

### Locale Parsing

The `parseLocale` function handles converting system locale strings to the standardized language codes used in Chatbox. It maps various input formats (like `zh_CN` or `zh-CN`) to internal identifiers.

```mermaid
flowchart TD
    systemLocale["System Locale String"] --> parseLocale["parseLocale Function"]
    parseLocale --> zhCheck{"Chinese Locale?"}
    zhCheck -->|Yes| zhTypeCheck{"Simplified or Traditional?"}
    zhTypeCheck -->|Simplified| zhHans["Return 'zh-Hans'"]
    zhTypeCheck -->|Traditional| zhHant["Return 'zh-Hant'"]
    zhCheck -->|No| jaCheck{"Japanese?"}
    jaCheck -->|Yes| ja["Return 'ja'"]
    jaCheck -->|No| defaultCheck["Other Supported?"]
    defaultCheck -->|Yes| match["Return Matched Code"]
    defaultCheck -->|No| en["Return 'en' (default)"]
```

Sources: [src/renderer/i18n/parser.ts:3-42]()

### Translation Key Resolution

When a component calls `t('key')`, the system resolves the value based on the current active language. If the key is missing in the current language, it falls back to English.

**Example Translation Keys Across Languages:**

| Key | English (en) | Chinese (zh-Hans) | Japanese (ja) |
|-----|-------------|-------------------|---------------|
| `"About"` | "About" | "关于" | "情報" |
| `"Settings"` | "Settings" | "设置" | "設定" |
| `"API Key"` | "API Key" | "API 密钥" | "APIキー" |

Sources: [src/renderer/i18n/locales/en/translation.json:20-54](), [src/renderer/i18n/locales/zh-Hans/translation.json:25-50](), [src/renderer/i18n/locales/ja/translation.json:25-50]()

## Special Features

### Authentication Error Overrides

Chatbox provides custom error message mapping for authentication-related issues (e.g., Chatbox AI login errors). This ensures that technical API errors are presented in a user-friendly, localized format.

Sources: [src/renderer/i18n/auth-error-overrides.ts:1-20](), [src/renderer/routes/settings/provider/chatbox-ai/-components/loginErrorMessage.ts:1-15]()

### Changelog Localization

Chatbox includes a specialized `changelog()` function that returns localized content for release notes. It checks the current `i18n.language` and returns specific Chinese or English versions of the changelog.

Sources: [src/renderer/i18n/index.ts:133-145]()

### Dynamic Interpolation

The system supports dynamic variables within translation strings using double curly braces `{{variable}}`. This is used for counts, file names, and dynamic status messages.

*   Example: `"{{count}} MCP servers imported"` resolves to `"{{count}} 个 MCP 服务器已导入"` in Simplified Chinese. [src/renderer/i18n/locales/zh-Hans/translation.json:10]()

Sources: [src/renderer/i18n/locales/en/translation.json:12](), [src/renderer/i18n/locales/zh-Hans/translation.json:10]()

## Using i18n in Development

### In React Components

To use translations in React components, use the `useTranslation` hook:

```typescript
import { useTranslation } from 'react-i18next';

function MyComponent() {
  const { t } = useTranslation();
  return <div>{t('About')}</div>;
}
```

### Adding Support for a New Language

1.  **Create translation file**: Create `src/renderer/i18n/locales/[language-code]/translation.json`.
2.  **Translate keys**: Copy `en/translation.json` and translate the values.
3.  **Register locale**: Import the new JSON file in `src/renderer/i18n/index.ts` and add it to the `resources` object. [src/renderer/i18n/index.ts:112]()
4.  **Update Parser**: Update `src/renderer/i18n/parser.ts` to recognize the new locale string from the system. [src/renderer/i18n/parser.ts:3]()

### Translation Script

The project includes a `script/translate.mjs` utility to assist with managing translations across the multiple supported JSON files, likely using AI-assisted translation for initial drafts.

Sources: [script/translate.mjs:1-50]()

---

# Page: Keyboard Shortcuts and Navigation

# Keyboard Shortcuts and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/renderer/hooks/useShortcut.tsx](src/renderer/hooks/useShortcut.tsx)
- [src/renderer/packages/web-search/bocha.test.ts](src/renderer/packages/web-search/bocha.test.ts)
- [src/renderer/packages/web-search/bocha.ts](src/renderer/packages/web-search/bocha.ts)
- [src/renderer/packages/web-search/index.ts](src/renderer/packages/web-search/index.ts)
- [src/renderer/platform/desktop_platform.ts](src/renderer/platform/desktop_platform.ts)
- [src/renderer/platform/interfaces.ts](src/renderer/platform/interfaces.ts)
- [src/renderer/platform/storages.ts](src/renderer/platform/storages.ts)
- [src/renderer/platform/web_platform.ts](src/renderer/platform/web_platform.ts)
- [src/renderer/routes/settings/web-search.tsx](src/renderer/routes/settings/web-search.tsx)
- [src/shared/defaults.ts](src/shared/defaults.ts)
- [src/shared/electron-types.ts](src/shared/electron-types.ts)
- [src/shared/types/settings.ts](src/shared/types/settings.ts)
- [src/shared/utils/index.ts](src/shared/utils/index.ts)

</details>



This document covers the keyboard shortcuts, navigation patterns, and user interface navigation systems within the Chatbox application. It details how the application handles global and local shortcuts, platform-specific key bindings, and the implementation of efficient navigation between sessions and threads.

## Navigation Architecture Overview

The Chatbox application implements a navigation system built on TanStack Router with a centralized shortcut handling hook. The system supports both mouse and keyboard interactions across all major interface components.

Title: Navigation and Shortcut Data Flow
```mermaid
graph TB
    subgraph "Input Layer"
        KB_Event["KeyboardEvent"]
        Platform_Events["platform.onWindowFocused / onWindowShow"]
    end

    subgraph "Logic Layer [src/renderer/hooks/useShortcut.tsx]"
        ShortcutHook["useShortcut() hook"]
        KB_Logic["keyboardShortcut(e) function"]
        DOM_Utils["dom.focusMessageInput()"]
    end

    subgraph "State & Actions [Code Entity Space]"
        SessionActions["sessionActions.ts<br/>startNewThread()<br/>switchToNext()<br/>switchToIndex()"]
        UI_Store["uiStore.ts<br/>toggleSessionWebBrowsing()<br/>openSearchDialog"]
        Router["router.navigate()"]
        Settings_Nav["navigateToSettings()"]
    end

    KB_Event --> ShortcutHook
    ShortcutHook --> KB_Logic
    Platform_Events --> ShortcutHook
    
    KB_Logic --> DOM_Utils
    KB_Logic --> SessionActions
    KB_Logic --> UI_Store
    KB_Logic --> Router
    KB_Logic --> Settings_Nav
```

**Sources:** [src/renderer/hooks/useShortcut.tsx:13-106](), [src/renderer/stores/sessionActions.ts:9-90](), [src/renderer/stores/uiStore.ts:5-98]()

## Keyboard Shortcuts System

The application implements a centralized keyboard shortcut system primarily through the `useShortcut` hook. This hook listens for global `keydown` events and maps them to application actions.

### Implementation Details
- **Hook Lifecycle**: The `useShortcut` hook attaches a listener to the `window` object on mount and removes it on unmount [src/renderer/hooks/useShortcut.tsx:28-33]().
- **Focus Management**: It automatically focuses the message input when the window gains focus or is shown via `platform.onWindowFocused` and `platform.onWindowShow`, provided the device is not a small screen [src/renderer/hooks/useShortcut.tsx:20-27]().
- **Modifier Handling**: The system normalizes `Ctrl` and `Cmd` keys based on the operating system using `getOS()` from the navigator package [src/renderer/hooks/useShortcut.tsx:38-43]().

### Default Shortcut Configuration
Default shortcuts are defined in the shared configuration layer and can be customized by the user.

| Action | Default Key | Code Reference |
|--------|-------------|----------------|
| Quick Toggle Window | `Alt + \`` | [src/shared/defaults.ts:108]() |
| Focus Input Box | `mod + i` | [src/shared/defaults.ts:109]() |
| Toggle Web Browsing | `mod + e` | [src/shared/defaults.ts:110]() |
| New Chat | `mod + n` | [src/shared/defaults.ts:111]() |
| New Picture Chat | `mod + shift + n` | [src/shared/defaults.ts:112]() |
| Next Session | `mod + tab` | [src/shared/defaults.ts:113]() |
| Previous Session | `mod + shift + tab` | [src/shared/defaults.ts:114]() |
| Refresh Context (New Thread) | `mod + r` | [src/shared/defaults.ts:116]() |
| Open Search | `mod + k` | [src/shared/defaults.ts:117]() |
| Send Message | `Enter` | [src/shared/defaults.ts:118]() |
| Send (No Response) | `Ctrl + Enter` | [src/shared/defaults.ts:119]() |
| Navigate to Settings | `mod + ,` | [src/renderer/hooks/useShortcut.tsx:100]() |

*Note: `mod` refers to `Command` on macOS and `Control` on other platforms.*

**Sources:** [src/shared/defaults.ts:107-123](), [src/renderer/hooks/useShortcut.tsx:44-105]()

## Global Shortcut Registration

For desktop platforms (Electron), shortcuts like the "Quick Toggle" need to work even when the application is not focused.

Title: Global Shortcut Registration Flow
```mermaid
graph LR
    subgraph "Renderer Process [src/renderer/platform/desktop_platform.ts]"
        DesktopPlatform["DesktopPlatform.ensureShortcutConfig"]
    end

    subgraph "Main Process / Bridge [src/shared/electron-types.ts]"
        ElectronIPC["ElectronIPC.invoke('ensureShortcutConfig')"]
    end

    DesktopPlatform -- "JSON.stringify(config)" --> ElectronIPC
```

- **Persistence**: Shortcut settings are defined in the `Settings` interface and stored via the platform-specific storage implementation [src/shared/defaults.ts:107-123](), [src/renderer/platform/desktop_platform.ts:95-97]().
- **Syncing**: The `DesktopPlatform` class provides the `ensureShortcutConfig` method which invokes the main process to register global hotkeys at the OS level [src/renderer/platform/desktop_platform.ts:82-84]().

**Sources:** [src/renderer/platform/desktop_platform.ts:82-84](), [src/renderer/platform/interfaces.ts:38](), [src/shared/defaults.ts:107-123]()

## Session and Thread Navigation

Navigation between conversations is handled by specialized action functions that manipulate the application state and router.

### Session Switching
- **Index-based Switching**: `Ctrl/Cmd + [1-9]` triggers `switchToIndex(i - 1)`, allowing rapid jumps between the first nine sessions in the sidebar [src/renderer/hooks/useShortcut.tsx:86-90]().
- **Sequential Switching**: `Ctrl/Cmd + Tab` triggers `switchToNext()`, while `Ctrl/Cmd + Shift + Tab` triggers `switchToNext(true)` for reverse navigation [src/renderer/hooks/useShortcut.tsx:80-85]().

### Thread Management
- **Context Refresh**: `Ctrl/Cmd + R` calls `startNewThread(sid)`. This archives the current message history into a thread and clears the active context for a fresh start within the same session [src/renderer/hooks/useShortcut.tsx:71-78]().

**Sources:** [src/renderer/hooks/useShortcut.tsx:71-90](), [src/renderer/stores/sessionActions.ts:9]()

## Search and Discovery Navigation

The search interface provides a modal-based navigation pattern to find sessions or messages.

- **Trigger**: Activated via `Ctrl/Cmd + K` [src/renderer/hooks/useShortcut.tsx:92]().
- **Implementation**: It toggles the `openSearchDialog` state in the `uiStore` via `uiStore.setState` [src/renderer/hooks/useShortcut.tsx:93-99]().
- **Navigation**: Once a result is selected, the application typically uses the router to navigate to the specific session path or uses `currentSessionIdAtom` to update the view [src/renderer/hooks/useShortcut.tsx:8]().

**Sources:** [src/renderer/hooks/useShortcut.tsx:92-99](), [src/shared/defaults.ts:117]()

## Platform-Specific Behavior

Navigation and shortcuts adapt based on the environment (Web vs. Desktop vs. Mobile).

- **Web Platform**: Global shortcuts are not registered as they are restricted by browser sandboxing. The `ensureShortcutConfig` in `WebPlatform` is a no-op [src/renderer/platform/web_platform.ts:68-70]().
- **Desktop (Electron)**: Supports full keyboard intercepting and global hotkeys through the main process bridge. It uses `DesktopPlatform` to communicate with Electron's main process via IPC [src/renderer/platform/desktop_platform.ts:29-31]().
- **Storage Strategy**: `DesktopPlatform` uses a hybrid approach, storing key configuration like `settings` via IPC while using `localforage` for other data [src/renderer/platform/desktop_platform.ts:112-116](). `WebPlatform` uses `IndexedDBStorage` [src/renderer/platform/web_platform.ts:15]().

**Sources:** [src/renderer/platform/web_platform.ts:15-70](), [src/renderer/platform/desktop_platform.ts:21-117](), [src/renderer/platform/storages.ts:7-39]()

---

# Page: Message Rendering and Display

# Message Rendering and Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/renderer/components/ImageStyleSelect.tsx](src/renderer/components/ImageStyleSelect.tsx)
- [src/renderer/components/Markdown.tsx](src/renderer/components/Markdown.tsx)
- [src/renderer/components/chat/Message.tsx](src/renderer/components/chat/Message.tsx)
- [src/renderer/components/message-parts/ToolCallPartUI.tsx](src/renderer/components/message-parts/ToolCallPartUI.tsx)
- [src/renderer/lib/format-chat.tsx](src/renderer/lib/format-chat.tsx)
- [src/renderer/packages/latex.test.ts](src/renderer/packages/latex.test.ts)
- [src/renderer/packages/latex.ts](src/renderer/packages/latex.ts)
- [src/renderer/packages/model-calls/toolsets/web-search.ts](src/renderer/packages/model-calls/toolsets/web-search.ts)
- [src/renderer/packages/web-search/base.ts](src/renderer/packages/web-search/base.ts)
- [src/renderer/packages/web-search/bing-news.ts](src/renderer/packages/web-search/bing-news.ts)
- [src/renderer/packages/web-search/bing.ts](src/renderer/packages/web-search/bing.ts)
- [src/renderer/packages/web-search/chatbox-search.ts](src/renderer/packages/web-search/chatbox-search.ts)
- [src/renderer/packages/web-search/tavily.ts](src/renderer/packages/web-search/tavily.ts)
- [src/renderer/pages/SettingDialog/AdvancedSettingTab.tsx](src/renderer/pages/SettingDialog/AdvancedSettingTab.tsx)
- [src/renderer/static/Block.css](src/renderer/static/Block.css)

</details>



This document describes the system for rendering and displaying chat messages in the Chatbox UI, including markdown formatting, code blocks, mathematical equations, diagrams, interactive artifacts, and specialized content types like reasoning and tool calls.

---

## Overview

The message rendering system transforms structured message data (`Message` objects with `MessageContentParts`) into visual UI elements. It supports multiple content types including:

- **Rich text**: Markdown, LaTeX mathematical equations.
- **Code**: Syntax-highlighted code blocks with auto-collapse and language-specific icons.
- **Diagrams**: Mermaid diagram rendering and SVG previews.
- **Interactive content**: HTML/CSS/JS artifacts with live preview.
- **AI-specific**: Reasoning traces (thinking process) and tool calls (web search, file operations).
- **Media**: Image galleries and file attachments.

The rendering pipeline is highly configurable, allowing users to enable/disable specific features through the application settings [src/renderer/components/chat/Message.tsx:85-100]().

---

## Message Data Structure

### ContentParts Array
Messages use a structured `contentParts` array. Each part is typed, allowing the UI to select the appropriate renderer.

| ContentPart Type | Purpose | Data Fields |
|-----------------|---------|-------------|
| `text` | Plain text or Markdown content | `text: string` [src/renderer/lib/format-chat.tsx:164-167]() |
| `reasoning` | AI thinking process | `text: string`, `signature?` [src/shared/types.ts:52-60]() |
| `tool-call` | External tool execution | `toolName`, `args`, `result`, `state` [src/renderer/lib/format-chat.tsx:24-31]() |
| `image` | Visual content | `storageKey`, `ocrResult?` [src/renderer/lib/format-chat.tsx:168-171]() |

**Sources:** [src/renderer/lib/format-chat.tsx:7-43](), [src/shared/types.ts:5-6]()

---

## Message Component Architecture

### Component Hierarchy
The rendering logic flows from the message list down to specific part renderers. The `Markdown` component serves as the primary engine for text-based content.

Title: Message Rendering Component Hierarchy
```mermaid
graph TD
    ML["MessageList"] --> M["_Message (src/renderer/components/chat/Message.tsx)"]
    M --> MD["Markdown (src/renderer/components/Markdown.tsx)"]
    M --> TC["ToolCallPartUI (src/renderer/components/message-parts/ToolCallPartUI.tsx)"]
    M --> ART["MessageArtifact (src/renderer/components/Artifact.tsx)"]
    M --> MAG["MessageAttachmentGrid (src/renderer/components/chat/MessageAttachmentGrid.tsx)"]
    
    MD --> CR["CodeRenderer"]
    CR --> BC["BlockCode"]
    CR --> MER["MessageMermaid (src/renderer/components/Mermaid.tsx)"]
    CR --> SVG["SVGPreview"]
    
    TC --> RT["ReasoningContentUI"]
    TC --> WS["WebSearchGroupUI"]
```

**Sources:** [src/renderer/components/chat/Message.tsx:48-55](), [src/renderer/components/Markdown.tsx:121-133]()

### The Message Component
The `_Message` component ([src/renderer/components/chat/Message.tsx:70]()) is the primary container for a single chat turn. It manages:
- **Avatars**: Renders `UserAvatar`, `AssistantAvatar`, or `SystemAvatar` based on the message role [src/renderer/components/chat/Message.tsx:49]().
- **Metadata Tips**: Displays model names, token usage, word counts, and latency based on settings like `showModelName` and `showTokenUsed` [src/renderer/components/chat/Message.tsx:187-210]().
- **Action Menu**: Provides Copy, Edit, Delete, and Regenerate actions via `ActionMenu` [src/renderer/components/chat/Message.tsx:47]().
- **Layouts**: Supports standard and `bubble` message layouts [src/renderer/components/chat/Message.tsx:102]().

---

## Content Rendering Pipeline

### Markdown and LaTeX
The `Markdown` component ([src/renderer/components/Markdown.tsx:82]()) uses `react-markdown` with several plugins:
- **remark-gfm**: GitHub Flavored Markdown (tables, task lists) [src/renderer/components/Markdown.tsx:19]().
- **remark-math** & **rehype-katex**: Support for LaTeX equations [src/renderer/components/Markdown.tsx:17-20]().
- **remark-breaks**: Respects soft line breaks [src/renderer/components/Markdown.tsx:18]().
- **remarkAddCodeIndex**: A custom plugin to track code block indices for streaming highlights [src/renderer/components/Markdown.tsx:70-80]().

**Sources:** [src/renderer/components/Markdown.tsx:107-113](), [src/renderer/static/Block.css:30-79]()

### Code Block Rendering
Code blocks are handled by `CodeRenderer` and `BlockCode`.
- **Syntax Highlighting**: Uses `react-syntax-highlighter` with `Prism` (oneDark/oneLight themes) [src/renderer/components/Markdown.tsx:15-16]().
- **Auto-Collapse**: Blocks exceeding `CODE_BLOCK_COLLAPSE_LINE_THRESHOLD` (7 lines) can be collapsed to save space [src/renderer/components/Markdown.tsx:68]().
- **Language Icons**: Displays specific icons for languages like Python (`IconBrandPython`), JS (`IconBrandJavascript`), Rust (`IconBrandRust`), and others [src/renderer/components/Markdown.tsx:27-57]().

**Sources:** [src/renderer/components/Markdown.tsx:155-195]()

### Mermaid and SVG Previews
If a code block's language is identified as `mermaid`, it is rendered as an interactive diagram via `MessageMermaid` [src/renderer/components/Markdown.tsx:171-173](). Additionally, blocks containing raw `<svg>` code (in `xml`, `html`, or `text` blocks) trigger an `SVGPreview` [src/renderer/components/Markdown.tsx:186-191]().

---

## Reasoning and Tool Call Display

### Reasoning Content (Thinking)
The `ReasoningContentUI` displays the model's internal thought process, often referred to as "Thinking" [src/renderer/components/message-parts/ToolCallPartUI.tsx:52]().
- **Live Timer**: Uses the `useThinkingTimer` hook to show real-time duration during streaming [src/renderer/components/message-parts/ToolCallPartUI.tsx:28]().
- **Collapsible**: Users can expand or collapse the thinking block to save vertical space.

### Tool Call UI
The `ToolCallPartUI.tsx` defines how external tool executions are visualized.
- **Pill Headers**: Status-colored pills (blue for `call`, green for success, red for `error`) [src/renderer/components/message-parts/ToolCallPartUI.tsx:104-115]().
- **Web Search**: `WebSearchGroupUI` groups multiple search queries and displays results as clickable `SearchResultCard` components with snippets [src/renderer/components/message-parts/ToolCallPartUI.tsx:197-212]().
- **Tool Icons**: Specific icons are mapped to tool names (e.g., `web_search` uses `IconWorld`, `query_knowledge_base` uses `IconDatabase`) [src/renderer/components/message-parts/ToolCallPartUI.tsx:77-91]().

Title: Tool Call Execution and Rendering Flow
```mermaid
graph LR
    subgraph ToolExecution["Tool Execution Space"]
        WS["webSearchTool (src/renderer/packages/model-calls/toolsets/web-search.ts)"]
        TS["TavilySearch (src/renderer/packages/web-search/tavily.ts)"]
        CS["ChatboxSearch (src/renderer/packages/web-search/chatbox-search.ts)"]
    end
    
    subgraph UIRendering["UI Rendering Space"]
        TCP["ToolCallPill (src/renderer/components/message-parts/ToolCallPartUI.tsx)"]
        SRC["SearchResultCard"]
    end
    
    WS --> TS
    WS --> CS
    TS -- "SearchResult" --> TCP
    CS -- "SearchResult" --> TCP
    TCP --> SRC
```

**Sources:** [src/renderer/components/message-parts/ToolCallPartUI.tsx:77-158](), [src/renderer/packages/model-calls/toolsets/web-search.ts:19-28]()

---

## Artifacts: Interactive Previews
Chatbox detects "renderable" code (HTML, CSS, JS) to create **Artifacts**.
- **Detection**: `isContainRenderableCode` checks if the message contains code blocks that can be rendered as a standalone web page [src/renderer/components/Artifact.tsx]().
- **MessageArtifact**: This component provides a "Preview" tab next to the "Code" tab, rendering the content in a sandboxed environment [src/renderer/components/chat/Message.tsx:48]().

---

## Data Flow for Export
When exporting chats (Markdown, HTML, or TXT), the system uses a specialized formatting pipeline to convert complex UI components into static formats.
- **Markdown Export**: Converts `tool-call` parts into indented markdown blocks via `renderToolCallMarkdown` [src/renderer/lib/format-chat.tsx:86-97]().
- **HTML Export**: Wraps tool calls in styled `div` containers with `bg-slate-50` and `border-slate-200` via `renderToolCallHtml` [src/renderer/lib/format-chat.tsx:112-127]().
- **Text Processing**: Uses `getMessageText` to extract clean text from multi-part messages [src/renderer/lib/format-chat.tsx:8]().

**Sources:** [src/renderer/lib/format-chat.tsx:129-198](), [src/renderer/lib/format-chat.tsx:8-43]()

---

# Page: Session and Message Management

# Session and Message Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/renderer/packages/model-calls/stream-text.ts](src/renderer/packages/model-calls/stream-text.ts)
- [src/renderer/packages/model-calls/toolsets/file.ts](src/renderer/packages/model-calls/toolsets/file.ts)
- [src/renderer/packages/model-calls/toolsets/knowledge-base.ts](src/renderer/packages/model-calls/toolsets/knowledge-base.ts)
- [src/renderer/stores/chatStore.ts](src/renderer/stores/chatStore.ts)
- [src/renderer/stores/session/generation.ts](src/renderer/stores/session/generation.ts)
- [src/renderer/stores/session/stream-chunk-processor.test.ts](src/renderer/stores/session/stream-chunk-processor.test.ts)
- [src/renderer/stores/session/stream-chunk-processor.ts](src/renderer/stores/session/stream-chunk-processor.ts)
- [src/renderer/stores/sessionActions.ts](src/renderer/stores/sessionActions.ts)
- [src/shared/models/abstract-ai-sdk.ts](src/shared/models/abstract-ai-sdk.ts)
- [src/shared/models/types.ts](src/shared/models/types.ts)
- [src/shared/types.ts](src/shared/types.ts)

</details>



This document provides a high-level overview of how Chatbox manages conversations, messages, and threads. It describes the core data structures and the orchestration of session lifecycles, message processing, and context handling.

For deep technical details on specific subsystems, refer to the child pages linked in each section.

## 6.1 Session Lifecycle and Data Structure
A `Session` is the primary container for a conversation. It holds metadata, configuration, and the history of messages and threads. The system supports different session types, primarily `chat` and `picture` (image generation) [src/shared/types.ts:24-29]().

*   **Structure**: Sessions include unique IDs, specialized `SessionSettings`, and a collection of `SessionThread` objects for history [src/shared/types/session.ts:51-78]().
*   **Creation**: New sessions are initialized via `createSession` with platform-aware defaults and settings inherited from the last used model [src/renderer/stores/chatStore.ts:131-141]().
*   **Persistence**: Sessions are managed via `chatStore.ts` and persisted to local storage using `StorageKeyGenerator.session(id)` [src/renderer/stores/chatStore.ts:91-105]().

For details, see [Session Lifecycle and Data Structure](#6.1).

## 6.2 Message Processing and Content Handling
Messages are the building blocks of a session. Chatbox uses a sophisticated `ContentPart` architecture to handle multimodal data and tool interactions within a single message [src/shared/types.ts:31-38]().

*   **ContentParts**: Messages are composed of an array of parts, including `text`, `image`, `tool-call`, and `reasoning` [src/shared/types/session.ts:85-136]().
*   **Pipeline**: When a message is generated, it passes through `streamText`, which handles OCR for images [src/renderer/packages/model-calls/stream-text.ts:92-120](), system prompt injection [src/renderer/packages/model-calls/stream-text.ts:178-184](), and toolset instructions for Knowledge Base or Web Search [src/renderer/packages/model-calls/stream-text.ts:158-176]().
*   **Streaming**: The `processStreamChunk` function handles real-time updates for text and reasoning deltas, tool results, and file chunks [src/renderer/stores/session/stream-chunk-processor.ts:40-152]().

For details, see [Message Processing and Content Handling](#6.2).

## 6.3 Threading and Conversation Management
Chatbox supports complex conversation structures beyond a simple linear list.

*   **Threads**: A session can contain multiple `SessionThread` objects. Operations like `refreshContextAndCreateNewThread` move current messages into history to start fresh [src/renderer/stores/sessionActions.ts:44-54]().
*   **Branching (Forks)**: Users can create forks from any message in history via `createNewFork`, allowing exploration of different response paths [src/renderer/stores/session/forks.ts:37-50]().
*   **Management**: The `sessionActions.ts` module centralizes CRUD operations for switching, renaming, and reordering threads [src/renderer/stores/sessionActions.ts:1-54]().

For details, see [Threading and Conversation Management](#6.3).

## 6.4 Input Handling and Draft Management
The input area is responsible for managing the state of the "next" message and user interactions.

*   **Drafts**: Unsent messages are managed through the `InputBox` and draft state logic.
*   **Attachments**: The system handles file and image uploads, which are later processed into `MessageFile` or `MessageImagePart` structures [src/renderer/packages/model-calls/toolsets/file.ts:52-93]().
*   **Submission**: The `submitNewUserMessage` action triggers the transition from input to the generation pipeline [src/renderer/stores/sessionActions.ts:28-35]().

For details, see [Input Handling and Draft Management](#6.4).

## 6.5 Context Management
Context management ensures that the AI model receives relevant information while staying within token limits.

*   **Context Building**: `genMessageContext` and `buildContextForAI` assemble messages, including system prompts and historical context [src/renderer/stores/session/generation.ts:184-189]().
*   **Compaction**: Conversations can be "compacted" using `CompactionPoint` objects to summarize history [src/shared/types/session.ts:140-148]().
*   **Token Estimation**: `estimateTokensFromMessages` is used to track usage before and during generation [src/renderer/stores/session/generation.ts:29-30]().

For details, see [Context Management](#6.5).

### System Overview Diagram
The following diagram illustrates the relationship between Sessions, Threads, and Messages within the codebase.

```mermaid
graph TD
    subgraph "Session Management (chatStore.ts)"
        A["Session (Type)"] -- "contains" --> B["SessionThread[]"]
        A -- "contains" --> C["Message[] (Current Context)"]
        A -- "settings" --> D["SessionSettings"]
    end

    subgraph "Message Generation (generation.ts / stream-text.ts)"
        E["submitNewUserMessage"] --> F["generate()"]
        F --> G["streamText()"]
        G -- "updates via processStreamChunk" --> C
    end

    subgraph "Thread Operations (threads.ts)"
        H["refreshContextAndCreateNewThread"] -- "moves C to" --> B
        B -- "switchThread" -- "restores to" --> C
    end

    subgraph "Storage Layer (StoreStorage.ts)"
        A -- "persisted via setItemNow" --> I["StorageKeyGenerator.session"]
    end
```
**Sources:** [src/shared/types/session.ts:51-78](), [src/renderer/stores/chatStore.ts:131-158](), [src/renderer/stores/session/generation.ts:110-146](), [src/renderer/stores/session/stream-chunk-processor.ts:40-152]()

### Data Entity Mapping
Mapping between Natural Language concepts and Code Entities.

| Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| Conversation | `Session` | [src/shared/types/session.ts:51-78]() |
| Message Branch | `ForkData` | [src/shared/types/session.ts:176-186]() |
| Message Part | `MessageContentPart` | [src/shared/types/session.ts:85-136]() |
| AI Settings | `SessionSettings` | [src/shared/types/session.ts:153-162]() |
| Summary Point | `CompactionPoint` | [src/shared/types/session.ts:140-148]() |
| Stream Processor | `processStreamChunk` | [src/renderer/stores/session/stream-chunk-processor.ts:40-44]() |

**Sources:** [src/shared/types.ts:1-232](), [src/shared/types/session.ts:1-200](), [src/renderer/stores/session/stream-chunk-processor.ts:1-152]()

---

# Page: Session Lifecycle and Data Structure

# Session Lifecycle and Data Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/renderer/packages/model-calls/tools.ts](src/renderer/packages/model-calls/tools.ts)
- [src/renderer/setup/init_data.ts](src/renderer/setup/init_data.ts)
- [src/renderer/setup/storage_clear.ts](src/renderer/setup/storage_clear.ts)
- [src/renderer/stores/session/crud.ts](src/renderer/stores/session/crud.ts)
- [src/renderer/stores/session/threads.ts](src/renderer/stores/session/threads.ts)
- [src/renderer/stores/sessionHelpers.ts](src/renderer/stores/sessionHelpers.ts)
- [src/renderer/utils/session-utils.ts](src/renderer/utils/session-utils.ts)
- [src/shared/types.test.ts](src/shared/types.test.ts)
- [src/shared/types/session.ts](src/shared/types/session.ts)

</details>



This page documents the core data structure and lifecycle of sessions in Chatbox, including session creation, configuration, active state management, and persistence. A session represents a conversation thread with an AI model, containing messages, settings, and associated metadata.

---

## Session Data Structure

The `Session` interface is the central data structure representing a conversation. It is defined in `src/shared/types/session.ts` and extended by various utilities.

### Core Session Interface

| Field | Type | Description |
|-------|------|-------------|
| `id` | `string` | Unique identifier (UUID) for the session. |
| `type` | `SessionType?` | Session type: `'chat'`, `'picture'`, or `undefined` (legacy chat). [src/shared/types.ts:24-29]() |
| `name` | `string` | Display name of the session. |
| `messages` | `Message[]` | Array of messages in the current thread. |
| `settings` | `SessionSettings?` | Session-specific model and parameter overrides. |
| `threads` | `SessionThread[]?` | Historical conversation threads (archived contexts). [src/shared/types/session.ts:8-9]() |
| `threadName` | `string?` | Name of the current active thread. [src/renderer/stores/session/crud.ts:47]() |
| `messageForksHash`| `Record<string, ForkData>?`| Data for message branching/forking. [src/renderer/utils/session-utils.ts:18-25]() |
| `compactionPoints` | `CompactionPoint[]?` | Points where context has been summarized/compacted. [src/renderer/stores/session/crud.ts:63-81]() |

### SessionSettings Structure

Session-level settings override global defaults. Default values are defined in `src/shared/defaults.ts`.

| Field | Type | Description |
|-------|------|-------------|
| `provider` | `ModelProviderEnum` | AI provider (e.g., `ChatboxAI`, `OpenAI`). [src/shared/defaults.ts:164]() |
| `modelId` | `string` | Specific model identifier (e.g., `chatboxai-4`). [src/shared/defaults.ts:165]() |
| `maxContextMessageCount`| `number` | Max messages included in context. [src/shared/defaults.ts:166]() |
| `temperature` | `number?` | Model temperature override. [src/renderer/utils/session-utils.ts:10]() |
| `dalleStyle` | `string?` | Style for image generation (e.g., `vivid`). [src/shared/defaults.ts:175]() |
| `imageGenerateNum` | `number?` | Number of images to generate per request. [src/shared/defaults.ts:174]() |

**Sources:** [src/shared/types.ts:24-29](), [src/shared/defaults.ts:162-177](), [src/renderer/utils/session-utils.ts:5-27](), [src/shared/types/session.ts:1-120]()

---

## Session Lifecycle Overview

The session lifecycle is managed through specialized store actions and CRUD utilities that orchestrate state changes across Jotai atoms and the persistence layer.

### Technical Data Flow

```mermaid
graph TB
    subgraph "Creation & Initialization"
        CreateEmpty["createEmpty()<br/>session/crud.ts"]
        InitPreset["initPresetSessions()<br/>setup/init_data.ts"]
        NewSession["New Session Object<br/>uuidv4()"]
    end
    
    subgraph "Active State (Jotai & Stores)"
        Atoms["atoms.ts<br/>(currentSessionIdAtom)"]
        ChatStore["chatStore.ts<br/>(Data Access Layer)"]
    end
    
    subgraph "Context & Threads"
        SwitchThread["switchThread()<br/>session/threads.ts"]
        Compress["compressAndCreateThread()<br/>session/threads.ts"]
    end
    
    subgraph "Persistence"
        Storage["Storage Layer<br/>(libsql/SQLite/storage.ts)"]
        Migrate["migrateSession()<br/>session-utils.ts"]
        ClearTask["tickStorageTask()<br/>setup/storage_clear.ts"]
    end
    
    CreateEmpty --> NewSession
    InitPreset --> Storage
    NewSession --> ChatStore
    ChatStore --> Atoms
    Atoms --> SwitchThread
    SwitchThread --> ChatStore
    Compress --> ChatStore
    ChatStore -- "Persistence" --> Storage
    Storage -- "Load" --> Migrate
    Migrate --> ChatStore
    Storage -- "GC" --> ClearTask
```

**Diagram: Session Lifecycle and Code Entities**

**Sources:** [src/renderer/stores/session/crud.ts:15-37](), [src/renderer/setup/init_data.ts:26-40](), [src/renderer/stores/session/threads.ts:61-87](), [src/renderer/setup/storage_clear.ts:19-93]()

---

## Session Creation and Initialization

### Initial Data Setup
Upon first launch, the application populates the session list with presets via `initPresetSessions`. This process detects the system locale and injects default conversation templates. [src/renderer/setup/init_data.ts:26-40]()

### Creation Utilities
Sessions are created using `createEmpty(type)`, which delegates to `initEmptyChatSession` or `initEmptyPictureSession`. [src/renderer/stores/session/crud.ts:24-37]() These utilities initialize the session with default model settings defined in `shared/defaults.ts`.

### Migration Logic
When loading a session from storage, `migrateSession` ensures data consistency across version updates:
*   **Settings Normalization:** Ensures `temperature` is `undefined` if not explicitly set to allow global settings to take precedence. [src/renderer/utils/session-utils.ts:9-11]()
*   **Recursive Migration:** Iteratively calls `migrateMessage` for all messages in the primary list, archived `threads`, and `messageForksHash`. [src/renderer/utils/session-utils.ts:13-25]()

---

## Threading and Context Management

### Thread Operations
Sessions support a complex threading model where the active message list can be swapped with archived threads.
*   **Switching:** `switchThread` cancels ongoing generations, moves the current messages into the `threads` array with a new ID, and replaces the active context with the target thread's messages. [src/renderer/stores/session/threads.ts:61-87]()
*   **Context Refresh:** `refreshContextAndCreateNewThread` archives the current context and starts a fresh conversation, preserving only the system prompt. [src/renderer/stores/session/threads.ts:93-118]()
*   **Compression:** `compressAndCreateThread` allows summarizing a long conversation. It archives the full history and starts a new thread where the summary is injected as a starting `user` message. [src/renderer/stores/session/threads.ts:156-208]()

### Duplication and Branching
The `copySession` utility (and its public wrapper `copyAndSwitchSession`) allows for deep cloning of sessions. [src/renderer/stores/session/crud.ts:42-93]() This process:
1.  Generates new UUIDs for all messages using `copyMessagesWithMapping`. [src/shared/types.test.ts:8-16]()
2.  Maps `compactionPoints` to the new message IDs to maintain summary boundaries. [src/renderer/stores/session/crud.ts:67-81]()
3.  Resets `messageForksHash` to start a clean branch. [src/renderer/stores/session/crud.ts:88]()

---

## Persistence and Storage Maintenance

### Storage Interaction
The application uses a `chatStore` abstraction that interacts with `StorageKeyGenerator.session(id)` to persist session objects. [src/renderer/setup/init_data.ts:32]()

### Storage Garbage Collection
To prevent storage bloat (especially in web environments), a background task `tickStorageTask` runs periodically. [src/renderer/setup/storage_clear.ts:13-17]() It performs a mark-and-sweep style cleanup:
1.  Identifies all blob keys with prefixes like `picture:`, `file:`, or `parseFile-`. [src/renderer/setup/storage_clear.ts:21-22]()
2.  Iterates through all sessions and their messages to "mark" used storage keys. [src/renderer/setup/storage_clear.ts:29-60]()
3.  Deletes any blobs that are no longer referenced in any session or global settings. [src/renderer/setup/storage_clear.ts:87-92]()

```mermaid
sequenceDiagram
    participant C as "crud.ts / threads.ts"
    participant CS as "chatStore.ts"
    participant S as "storage.ts"
    participant SC as "storage_clear.ts"

    Note over C, S: Session Persistence
    C->>CS: updateSessionWithMessages(id, data)
    CS->>S: setItem(sessionKey, sessionObj)
    
    Note over SC, S: Maintenance (Web Only)
    SC->>S: getBlobKeys()
    SC->>CS: listSessionsMeta()
    loop For each Session
        SC->>S: getItem(sessionKey)
        SC->>SC: Mark storageKeys in messages
    end
    SC->>S: delBlob(unmarkedKeys)
```

**Diagram: Persistence and Maintenance Sequence**

**Sources:** [src/renderer/stores/session/crud.ts:106-114](), [src/renderer/setup/storage_clear.ts:19-93](), [src/renderer/stores/chatStore.ts:1-20]()

---

# Page: Message Processing and Content Handling

# Message Processing and Content Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/storage.md](docs/storage.md)
- [src/main/file-parser.ts](src/main/file-parser.ts)
- [src/main/util.ts](src/main/util.ts)
- [src/renderer/index.tsx](src/renderer/index.tsx)
- [src/renderer/lib/utils.ts](src/renderer/lib/utils.ts)
- [src/renderer/stores/atoms/utilAtoms.ts](src/renderer/stores/atoms/utilAtoms.ts)
- [src/renderer/stores/chatStore.ts](src/renderer/stores/chatStore.ts)
- [src/renderer/stores/migration.test.ts](src/renderer/stores/migration.test.ts)
- [src/renderer/stores/migration.ts](src/renderer/stores/migration.ts)
- [src/renderer/stores/session/stream-chunk-processor.test.ts](src/renderer/stores/session/stream-chunk-processor.test.ts)
- [src/renderer/stores/session/stream-chunk-processor.ts](src/renderer/stores/session/stream-chunk-processor.ts)
- [src/renderer/utils/message.ts](src/renderer/utils/message.ts)
- [src/shared/models/abstract-ai-sdk.ts](src/shared/models/abstract-ai-sdk.ts)
- [src/shared/models/types.ts](src/shared/models/types.ts)
- [src/shared/utils/message.ts](src/shared/utils/message.ts)

</details>



This document describes the core message data structures, content handling system, and message processing pipeline in Chatbox. It covers how messages are created, how their content is organized into typed parts, how messages flow through the AI generation pipeline, and how they are migrated across versions.

## Message Data Structure

Messages in Chatbox follow a structured format defined in the `Message` type, which represents a single unit of conversation between the user, assistant, system, or tool.

### Core Message Interface

The `Message` type includes metadata and the content itself. Key properties include:

| Property | Type | Description |
|----------|------|-------------|
| `id` | `string` | Unique identifier (usually a UUID) [src/renderer/stores/chatStore.ts:136]() |
| `role` | `string` | One of: 'user', 'assistant', 'system', 'tool' [src/shared/utils/message.ts:32]() |
| `contentParts` | `MessageContentParts` | Array of typed content segments [src/renderer/stores/session/stream-chunk-processor.ts:17]() |
| `usage` | `MessageUsage?` | Token usage details (prompt, completion) [src/renderer/stores/session/stream-chunk-processor.ts:20]() |
| `finishReason` | `string?` | Why generation stopped (e.g., 'stop', 'length') [src/renderer/stores/session/stream-chunk-processor.ts:21]() |

Sources: [src/shared/models/types.ts:50-57](), [src/renderer/stores/session/stream-chunk-processor.ts:16-22]()

### Content Parts System

The `contentParts` array allows for multimodal and structured data within a single message. The system uses a discriminated union based on the `type` field.

| Type | Structure | Purpose |
|------|-----------|---------|
| `text` | `{ type: 'text', text: string }` | Main text content [src/renderer/stores/session/stream-chunk-processor.ts:7]() |
| `image` | `{ type: 'image', storageKey: string }` | Images stored in local blob storage [src/renderer/stores/session/stream-chunk-processor.ts:121]() |
| `reasoning` | `{ type: 'reasoning', text, startTime?, duration? }` | Chain-of-thought "thinking" blocks [src/renderer/stores/session/stream-chunk-processor.ts:6]() |
| `tool-call` | `{ type: 'tool-call', state, toolCallId, toolName, args, result? }` | Tool invocation and results [src/renderer/stores/session/stream-chunk-processor.ts:8]() |

Sources: [src/renderer/stores/session/stream-chunk-processor.ts:4-9]()

### Content Architecture Diagram

```mermaid
graph TD
    subgraph "Code Entity Space"
        Message["Message (src/shared/types)"]
        CP["MessageContentParts (src/shared/types)"]
        
        Message --> CP
        CP --> T["MessageTextPart"]
        CP --> R["MessageReasoningPart"]
        CP --> TC["MessageToolCallPart"]
        CP --> I["MessageImagePart"]
    end

    subgraph "Natural Language Space"
        UserMsg["User Message"]
        BotMsg["AI Assistant Response"]
        Thinking["Thinking Process"]
        ToolUse["Function Execution"]
    end

    UserMsg -.-> Message
    BotMsg -.-> Message
    Thinking -.-> R
    ToolUse -.-> TC
```

Sources: [src/renderer/stores/session/stream-chunk-processor.ts:1-15](), [src/shared/utils/message.ts:5-24]()

## Message Processing Pipeline

### Stream Chunk Processing
When receiving a streaming response from an LLM, the `processStreamChunk` function incrementally updates the message state.

1.  **Text Delta**: Appends text to the current `MessageTextPart` or creates a new one [src/renderer/stores/session/stream-chunk-processor.ts:49-58]().
2.  **Reasoning Delta**: Appends text to a `MessageReasoningPart`. It tracks `startTime` and calculates `duration` once finished [src/renderer/stores/session/stream-chunk-processor.ts:60-75]().
3.  **Tool Call/Result**: Transitions through `call`, `result`, or `error` states. It matches results to calls using `toolCallId` [src/renderer/stores/session/stream-chunk-processor.ts:76-116]().
4.  **File Handling**: When a file chunk (like an image) is received, it triggers the `onFileReceived` callback to persist the blob and adds an `image` part [src/renderer/stores/session/stream-chunk-processor.ts:117-126]().

Sources: [src/renderer/stores/session/stream-chunk-processor.ts:40-152]()

### Message Sequencing for LLMs
Before sending messages to an API, `sequenceMessages` organizes them to ensure provider compatibility:
- **System Consolidation**: Merges all system messages into a single prefix message [src/shared/utils/message.ts:135-147]().
- **Role Alternation**: Merges consecutive messages of the same role (e.g., User + User becomes one User message) [src/shared/utils/message.ts:159-163]().
- **Assistant Quoting**: If an assistant message appears before the first user message, it is converted into a markdown quote block within the user message [src/shared/utils/message.ts:165-180]().

Sources: [src/shared/utils/message.ts:134-197]()

### Data Flow Diagram

```mermaid
sequenceDiagram
    participant P as AI Provider (AbstractAISDKModel)
    participant S as StreamProcessor (processStreamChunk)
    participant C as ChatStore (updateSessionWithMessages)
    participant ST as Storage (StoreStorage)

    P->>S: ModelStreamPart (text-delta, tool-call, etc.)
    S->>S: Update StreamProcessorState
    S->>C: Updated Message Object
    C->>ST: setItemNow (StorageKeyGenerator.session)
    Note over C,ST: Persisted to SQLite/IndexedDB
```

Sources: [src/shared/models/abstract-ai-sdk.ts:165-227](), [src/renderer/stores/session/stream-chunk-processor.ts:40-44](), [src/renderer/stores/chatStore.ts:162-173]()

## Message Migration and Evolution

The codebase maintains a migration system to handle schema changes and legacy data formats.

### Storage Migration
The application executes a migration sequence on startup (`migrate` function in `src/renderer/stores/migration.ts`). This handles moving data between different storage backends (e.g., from legacy LocalStorage to SQLite) and updating the `configVersion` [src/renderer/stores/migration.ts:40-60]().

- **Version 12 to 13**: Desktop sessions moved to IndexedDB while settings stayed in IPC file storage [src/renderer/stores/migration.test.ts:25-27]().
- **Version 13 to 14**: Mobile platforms migrated back to SQLite for performance [src/renderer/stores/migration.test.ts:32]().

Sources: [src/renderer/stores/migration.ts:208-213](), [src/renderer/stores/migration.test.ts:4-40]()

### Message Format Migration
The `migrateMessage` utility converts legacy single-string content into the modern `contentParts` structure:
- **Legacy Content**: `message.content` becomes a `text` part [src/shared/utils/message.ts:46]().
- **Legacy Pictures**: `message.pictures` are converted to `image` parts with `storageKey` [src/shared/utils/message.ts:43-46]().
- **Legacy Web Search**: The old `webBrowsing` field is converted into a `tool-call` part with `toolName: 'web_search'` [src/shared/utils/message.ts:49-71]().

Sources: [src/shared/utils/message.ts:27-74]()

## Utility Functions

| Function | Purpose |
|----------|---------|
| `getMessageText` | Concatenates all `text` and `reasoning` parts into a single string for display or token counting [src/shared/utils/message.ts:5-24](). |
| `isEmptyMessage` | Returns true if the message has no text, reasoning, files, or links [src/shared/utils/message.ts:80-82](). |
| `countMessageWords` | Calculates word count using the `countWord` package [src/shared/utils/message.ts:84-86](). |
| `fixMessageRoleSequence` | Ensures strict user-assistant alternation by merging or inserting dummy messages [src/shared/utils/message.ts:96-125](). |

Sources: [src/shared/utils/message.ts:5-125]()

---

# Page: Threading and Conversation Management

# Threading and Conversation Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/renderer/components/chat/CompactionStatus.tsx](src/renderer/components/chat/CompactionStatus.tsx)
- [src/renderer/components/common/AdaptiveModal.tsx](src/renderer/components/common/AdaptiveModal.tsx)
- [src/renderer/components/common/ConfirmDeleteButton.tsx](src/renderer/components/common/ConfirmDeleteButton.tsx)
- [src/renderer/components/common/TextFieldReset.tsx](src/renderer/components/common/TextFieldReset.tsx)
- [src/renderer/components/session/SessionItem.tsx](src/renderer/components/session/SessionItem.tsx)
- [src/renderer/components/session/SessionList.tsx](src/renderer/components/session/SessionList.tsx)
- [src/renderer/components/session/ThreadHistoryDrawer.tsx](src/renderer/components/session/ThreadHistoryDrawer.tsx)
- [src/renderer/packages/model-calls/stream-text.ts](src/renderer/packages/model-calls/stream-text.ts)
- [src/renderer/packages/model-calls/toolsets/file.ts](src/renderer/packages/model-calls/toolsets/file.ts)
- [src/renderer/packages/model-calls/toolsets/knowledge-base.ts](src/renderer/packages/model-calls/toolsets/knowledge-base.ts)
- [src/renderer/stores/session/crud.ts](src/renderer/stores/session/crud.ts)
- [src/renderer/stores/session/generation.ts](src/renderer/stores/session/generation.ts)
- [src/renderer/stores/session/threads.ts](src/renderer/stores/session/threads.ts)
- [src/renderer/stores/sessionActions.ts](src/renderer/stores/sessionActions.ts)
- [src/shared/types.test.ts](src/shared/types.test.ts)
- [src/shared/types.ts](src/shared/types.ts)

</details>



Threading and Conversation Management in Chatbox provides advanced conversation organization through hierarchical threads within sessions, message branching (forking), and context isolation. This system enables users to maintain multiple conversation paths, archive historical context, and manage complex AI interactions within a single session structure.

## Threading System Architecture

### Core Data Structures

The threading system is built upon the `Session` interface, which acts as a container for both the active conversation (`messages`) and archived branches (`threads`).

**Core Threading Data Models**

```mermaid
classDiagram
    class Session {
        +string id
        +string name
        +Message[] messages
        +SessionThread[] threads
        +string threadName
        +Record~string_MessageForkData~ messageForksHash
        +CompactionPoint[] compactionPoints
    }
    
    class SessionThread {
        +string id
        +string name
        +Message[] messages
        +number createdAt
        +CompactionPoint[] compactionPoints
    }
    
    class MessageForkData {
        +number position
        +ForkList[] lists
        +number createdAt
    }
    
    class ForkList {
        +string id
        +Message[] messages
    }
    
    Session "1" *-- "0..*" SessionThread : threads
    Session "1" *-- "0..*" MessageForkData : messageForksHash
    SessionThread "1" *-- "0..*" Message : messages
    MessageForkData "1" *-- "1..*" ForkList : lists
```

**Key Threading Properties**

| Property | Type | Description |
|----------|------|-------------|
| `messages` | `Message[]` | The primary message sequence currently visible in the chat UI. |
| `threads` | `SessionThread[]` | An array of archived conversation states. |
| `threadName` | `string` | The display name of the current active thread context. |
| `messageForksHash` | `Record<string, MessageForkData>` | Maps a parent message ID to its alternative conversation branches. |
| `compactionPoints` | `CompactionPoint[]` | Markers for context compression/summarization within the thread. |

Sources: [src/shared/types.ts:7-10](), [src/shared/types.ts:230-230]()

## Thread Management Operations

### Thread Lifecycle and Context Switching

Thread management is handled primarily through `session/threads.ts`, which coordinates updates between the UI state and the underlying storage.

**Thread State Transitions**

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        UserAction["User clicks 'New Thread'"]
        UserSwitch["User selects History Item"]
    end

    subgraph "Code Entity Space: src/renderer/stores/session/threads.ts"
        refreshContextAndCreateNewThread["refreshContextAndCreateNewThread(sessionId)"]
        switchThread["switchThread(sessionId, threadId)"]
        updateSessionWithMessages["chatStore.updateSessionWithMessages()"]
    end

    UserAction --> refreshContextAndCreateNewThread
    UserSwitch --> switchThread
    
    refreshContextAndCreateNewThread -->|"1. Archive current messages to SessionThread"| updateSessionWithMessages
    refreshContextAndCreateNewThread -->|"2. Reset session.messages to System Prompt"| updateSessionWithMessages
    
    switchThread -->|"1. Move session.messages to threads[]"| updateSessionWithMessages
    switchThread -->|"2. Move target thread.messages to session.messages"| updateSessionWithMessages
```

**Core Threading Functions**

| Function | Location | Description |
|----------|----------|-------------|
| `refreshContextAndCreateNewThread` | [src/renderer/stores/session/threads.ts:93-118]() | Archives current chat into `threads` and resets the active context. |
| `switchThread` | [src/renderer/stores/session/threads.ts:61-87]() | Swaps the active `messages` with a selected `SessionThread`. |
| `removeThread` | [src/renderer/stores/session/threads.ts:42-54]() | Deletes a historical thread from the session. |
| `editThread` | [src/renderer/stores/session/threads.ts:16-35]() | Renames or modifies metadata for a specific thread. |
| `compressAndCreateThread` | [src/renderer/stores/session/threads.ts:156-208]() | Archives current messages and starts a new thread with a summary. |

Sources: [src/renderer/stores/sessionActions.ts:43-54](), [src/renderer/stores/session/threads.ts:1-208]()

## Message Branching and Forking

Message forking allows users to create alternative conversation paths. If an AI response is unsatisfactory, a user can fork the conversation at that point to generate an alternative response without losing the original one.

### Forking Logic Flow

When a fork is created, the system manages the `messageForksHash`.

```mermaid
flowchart LR
    subgraph "Message Sequence"
        M1["Message 1 (User)"]
        M2["Message 2 (AI)"]
        M3["Message 3 (User)"]
    end

    subgraph "Fork System"
        direction TB
        ForkHash["messageForksHash['M2']"]
        List1["Branch A: [M3, M4...]"]
        List2["Branch B: [M3-alt, M4-alt...]"]
    end

    M2 --> ForkHash
    ForkHash --> List1
    ForkHash --> List2
```

**Forking Operations**

| Function | Location | Description |
|----------|----------|-------------|
| `createNewFork` | [src/renderer/stores/sessionActions.ts:16-16]() | Re-exported action to initialize a new fork. |
| `generateMoreInNewFork` | [src/renderer/stores/sessionActions.ts:22-22]() | Creates a fork and immediately triggers AI generation for the new branch. |
| `regenerateInNewFork` | [src/renderer/stores/sessionActions.ts:26-26]() | Re-runs the last AI response as a new fork branch. |

Sources: [src/renderer/stores/sessionActions.ts:15-16](), [src/renderer/stores/sessionActions.ts:18-27]()

## Thread Context and AI Generation

When generating a response, the system must determine the correct "thread context" (the sequence of messages leading up to the current point) to send to the AI model.

### Context Construction

The function `genMessageContext` is responsible for assembling the message history, including handling attachments and tool instructions.

**Context Assembly Data Flow**

```mermaid
flowchart TD
    subgraph "Code Entities"
        genContext["genMessageContext()"]
        buildAI["buildContextForAI()"]
        streamText["streamText()"]
        toolsets["Toolsets (File/KB)"]
    end

    genContext -->|"Apply Compaction/Summarization"| buildAI
    buildAI -->|"Formatted ModelMessage[]"| streamText
    streamText -->|"Inject Tool Instructions"| toolsets
```

**Implementation Details**
- **Context Search**: `generate` searches both the active `session.messages` and all `session.threads` to find the correct history for a specific message ID [src/renderer/stores/session/generation.ts:152-168]().
- **Compaction**: The system respects `compactionPoints` during context construction [src/renderer/stores/session/generation.ts:184-189]().
- **Tool Integration**: For large files, the system uses `read_file` and `search_file_content` tools to manage context window limits [src/renderer/packages/model-calls/toolsets/file.ts:29-50]().
- **Knowledge Base**: Semantic search results are constructed into messages via `constructMessagesWithKnowledgeBaseResults` [src/renderer/packages/model-calls/stream-text.ts:72-75]().

Sources: [src/renderer/stores/session/generation.ts:110-201](), [src/renderer/packages/model-calls/stream-text.ts:43-90]()

## Conversation Organization and Export

### Session Promotion
Threads can be promoted to independent sessions using `moveThreadToConversations`. This involves:
1. Copying the thread messages into a new `Session` object via `copySession` [src/renderer/stores/session/crud.ts:42-93]().
2. Mapping old message IDs to new ones to preserve integrity [src/renderer/stores/session/crud.ts:56-60]().
3. Deleting the original thread from the source session [src/renderer/stores/session/threads.ts:210-230]().

### Exporting Conversations
Users can export chat history. The `exportSessionChat` action allows for exporting either the `current_thread` or `all_threads` within a session in Markdown, TXT, or HTML formats [src/shared/types.ts:20-22]().

Sources: [src/renderer/stores/sessionActions.ts:14-14](), [src/renderer/stores/session/crud.ts:98-101]()

## Summary of Key Entities

| Entity | File Path | Role |
|--------|-----------|------|
| `Session` | [src/shared/types/session.ts]() | Primary data structure for conversations. |
| `SessionThread` | [src/shared/types/session.ts]() | Data structure for archived conversation branches. |
| `generate` | [src/renderer/stores/session/generation.ts:110-114]() | Orchestrates the AI response cycle for a message. |
| `copyMessagesWithMapping` | [src/shared/types.ts:129-140]() | Utility to duplicate messages while generating new unique IDs. |
| `copyThreads` | [src/shared/types.ts:142-180]() | Deep copies thread arrays and maps compaction point IDs. |

Sources: [src/renderer/stores/sessionActions.ts:1-54](), [src/shared/types.ts:1-232]()

---

# Page: Input Handling and Draft Management

# Input Handling and Draft Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/renderer/components/InputBox/InputBox.tsx](src/renderer/components/InputBox/InputBox.tsx)
- [src/renderer/hooks/useMessageInput.ts](src/renderer/hooks/useMessageInput.ts)
- [src/shared/file-extensions.ts](src/shared/file-extensions.ts)

</details>



## Purpose and Scope

This document describes how Chatbox handles user input in the message composition area, including real-time draft persistence, attachment management, and message submission workflows. This covers the period from when a user begins typing until the message is handed off to the session management layer for processing.

For information about how messages are processed after submission, see [6.2 Message Processing and Content Handling](). For details on how conversation context is built from messages, see [6.5 Context Management]().

---

## InputBox Component Architecture

The `InputBox` component serves as the primary user interface for message composition. It provides a unified input experience across both new sessions and existing conversations.

### Component Structure

```mermaid
graph TB
    InputBox["InputBox Component<br/>(InputBox.tsx)"]
    
    subgraph "State Management"
        messageInput["messageInput<br/>(useMessageInput hook)"]
        pictureKeys["pictureKeys: string[]"]
        attachments["attachments: File[]"]
        links["links: {url: string}[]"]
        webBrowsingMode["webBrowsingMode (Memoized)"]
    end
    
    subgraph "UI Elements"
        Textarea["Mantine Textarea<br/>(auto-sizing)"]
        AttachButtons["Attachment Buttons<br/>(Image/File/Link)"]
        ModelSelector["Model Selector"]
        SubmitButton["Submit/Stop Button"]
        FeatureToggles["Feature Toggles<br/>(Web Browsing, KB, MCP)"]
    end
    
    subgraph "Event Handlers"
        onMessageInput["onMessageInput()"]
        onKeyDown["onKeyDown()"]
        onPaste["onPaste()"]
        handleSubmit["handleSubmit()"]
    end
    
    InputBox --> messageInput
    InputBox --> pictureKeys
    InputBox --> attachments
    InputBox --> links
    
    Textarea --> onMessageInput
    Textarea --> onKeyDown
    Textarea --> onPaste
    
    SubmitButton --> handleSubmit
    
    messageInput --> Textarea
```

**Sources:** [src/renderer/components/InputBox/InputBox.tsx:141-1152]()

### Props and Callbacks

The `InputBox` component accepts these key props:

| Prop | Type | Purpose |
|------|------|---------|
| `sessionId` | `string?` | Current session ID (or 'new' for homepage) |
| `sessionType` | `SessionType` | 'chat' or 'picture' |
| `model` | `{provider, modelId}?` | Currently selected model |
| `generating` | `boolean` | Whether AI is generating response |
| `onSubmit` | `(payload) => Promise<void>` | Called when user submits message |
| `onSelectModel` | `(provider, model) => void` | Called when model is changed |
| `onStopGenerating` | `() => boolean` | Called to stop generation |
| `onStartNewThread` | `() => boolean` | Called to refresh context |
| `onRollbackThread` | `() => boolean` | Called to undo context refresh |

**Sources:** [src/renderer/components/InputBox/InputBox.tsx:124-139]()

### Input Box Payload Structure

When the user submits input, it's packaged into an `InputBoxPayload`:

```typescript
export type InputBoxPayload = {
  constructedMessage: Message
  needGenerating?: boolean
  onUserMessageReady?: () => void
}
```

**Sources:** [src/renderer/components/InputBox/InputBox.tsx:114-118]()

---

## Draft Auto-Save System

Chatbox implements automatic draft persistence to prevent data loss. User input is continuously saved to `localStorage` as they type.

### Draft Persistence Flow

```mermaid
sequenceDiagram
    participant User
    participant InputBox
    participant useMessageInput
    participant localStorage
    participant sessionActions

    User->>InputBox: Types message
    InputBox->>useMessageInput: setMessageInput(text)
    useMessageInput->>useMessageInput: storeDraft(text)
    Note over useMessageInput: Debounced 300ms
    useMessageInput->>localStorage: setItem(draftKey, text)
    
    User->>InputBox: Switches session
    InputBox->>useMessageInput: Mount with new sessionId
    useMessageInput->>localStorage: getItem(draftKey)
    localStorage-->>useMessageInput: Draft text
    useMessageInput-->>InputBox: Restore draft
    
    User->>InputBox: Submits message
    InputBox->>sessionActions: submitNewUserMessage()
    InputBox->>useMessageInput: clearDraft()
    useMessageInput->>localStorage: removeItem(draftKey)
```

**Sources:** [src/renderer/hooks/useMessageInput.ts:1-83]()

### useMessageInput Hook Implementation

The `useMessageInput` hook manages draft state with these key functions:

| Function | Purpose |
|----------|---------|
| `messageInput` | Current draft text (reactive state) |
| `setMessageInput` | Update draft and trigger auto-save |
| `clearDraft` | Clear draft from memory and storage |
| `storeDraft` | Manually store draft (called by setMessageInput) |
| `restoreDraft` | Load draft from storage on mount |

**Storage Key Pattern:**
- New session: `'new-chat'` [src/renderer/hooks/useMessageInput.ts:19-19]()
- Existing session: `'draft-{currentSessionId}'` [src/renderer/hooks/useMessageInput.ts:19-19]()

**Debounce Timing:** 300ms delay between typing and storage write to minimize I/O operations [src/renderer/hooks/useMessageInput.ts:31-33]().

**Sources:** [src/renderer/hooks/useMessageInput.ts:8-82]()

---

## Attachment Management

Chatbox supports three types of attachments: images, files, and links. Each type has distinct handling logic managed within the `InputBox` component.

### Attachment State Management

```mermaid
graph LR
    subgraph "Input State (preprocessState.ts)"
        pictureKeys["pictureKeys<br/>string[]<br/>(storage references)"]
        attachments["attachments<br/>File[]<br/>(pending upload)"]
        links["links<br/>{url: string}[]<br/>(pending parse)"]
    end
    
    subgraph "UI Display (Attachments.tsx)"
        ImageMiniCard["ImageMiniCard"]
        FileMiniCard["FileMiniCard"]
        LinkMiniCard["LinkMiniCard"]
    end
    
    subgraph "Storage"
        BlobStorage["IndexedDB Storage"]
    end
    
    pictureKeys --> ImageMiniCard
    attachments --> FileMiniCard
    links --> LinkMiniCard
    
    pictureKeys --> BlobStorage
```

**Sources:** [src/renderer/components/InputBox/InputBox.tsx:100-111](), [src/renderer/components/InputBox/InputBox.tsx:202-211]()

### File Type Support

The application uses a centralized utility to determine supported file extensions for attachments.

| Category | Extensions |
|----------|------------|
| Office | `.pdf`, `.docx`, `.pptx`, `.xlsx`, `.odt`, `.odp`, `.ods`, `.numbers` |
| Text/Code | `.txt`, `.md`, `.json`, `.js`, `.ts`, `.py`, `.c`, `.cpp`, `.html`, etc. |
| eBook | `.epub` |

**Sources:** [src/shared/file-extensions.ts:1-120](), [src/shared/file-extensions.ts:143-150]()

### Image Attachment Flow

Images are pre-processed and stored before message submission:

```mermaid
sequenceDiagram
    participant User
    participant InputBox
    participant picUtils
    participant storage
    
    User->>InputBox: Selects/Pastes image
    InputBox->>picUtils: getImageBase64AndResize(file)
    picUtils-->>InputBox: base64 data
    InputBox->>InputBox: Generate storage key
    Note over InputBox: StorageKeyGenerator.picture('input-box')
    InputBox->>storage: setBlob(key, base64)
    storage-->>InputBox: Success
    InputBox->>InputBox: Add key to pictureKeys[]
    Note over InputBox: Max 8 images
```

**Storage Key Generator:** Uses `StorageKeyGenerator.picture('input-box')` to create unique keys for input box images [src/renderer/components/InputBox/InputBox.tsx:497-497]().

**Image Limit:** Maximum 8 images can be attached at once [src/renderer/components/InputBox/InputBox.tsx:505-505]().

**Sources:** [src/renderer/components/InputBox/InputBox.tsx:481-515]()

### File and Link Processing

Files and links are handled via specialized pre-processing states to track their readiness:

- **Files:** Managed using `storeFilePromise` and `markFileProcessing` to handle asynchronous file reads [src/renderer/components/InputBox/preprocessState.ts:40-49]().
- **Links:** Managed using `storeLinkPromise` and `markLinkProcessing` [src/renderer/components/InputBox/preprocessState.ts:51-60]().

**Sources:** [src/renderer/components/InputBox/preprocessState.ts:1-111]()

---

## Message Submission Flow

When the user submits input, the `InputBox` constructs a `Message` object and passes it to the `onSubmit` callback.

### Submission Logic

```mermaid
graph TB
    Start["handleSubmit() called"]
    
    subgraph "Phase 1: Validation"
        CheckDisabled["Check disableSubmit"]
        CheckGenerating["Check generating"]
        CheckModel["Check model selected"]
    end
    
    subgraph "Phase 2: Message Construction"
        CreateMsg["createMessage('user', input)"]
        AddFiles["Attach files/links/images"]
        ClearDraft["clearDraft()"]
    end
    
    subgraph "Phase 3: Callback"
        CallOnSubmit["Call onSubmit(payload)"]
        SessionStore["chatStore.updateSession()"]
    end
    
    Start --> CheckDisabled
    CheckDisabled -->|Valid| CheckModel
    CheckModel -->|Valid| CreateMsg
    CreateMsg --> AddFiles
    AddFiles --> ClearDraft
    ClearDraft --> CallOnSubmit
```

**Sources:** [src/renderer/components/InputBox/InputBox.tsx:539-603]()

### Routing and Session Creation

The submission behavior varies depending on whether the input is in a new session or an existing one:

1.  **Homepage (`/`):** The `Index` component's `handleSubmit` creates a new session using `createSessionStore` before submitting the message [src/renderer/routes/index.tsx:153-181]().
2.  **Session Route (`/session/$sessionId`):** The `RouteComponent` calls `submitNewUserMessage` directly with the current session ID [src/renderer/routes/session/$sessionId.tsx:128-132]().

**Sources:** [src/renderer/routes/index.tsx:152-181](), [src/renderer/routes/session/$sessionId.tsx:105-135]()

---

## Input History Navigation

Chatbox provides up/down arrow navigation to recall previous inputs.

### History Implementation

- **Hook:** `useInputBoxHistory` manages the stack of previous inputs [src/renderer/hooks/useInputBoxHistory.ts:1-100]().
- **Trigger:** Handled in `onKeyDown` within `InputBox`. It checks if the input is empty or fully selected before navigating history [src/renderer/components/InputBox/InputBox.tsx:448-469]().
- **Auto-Selection:** When a history item is recalled, the text is automatically selected for easy editing [src/renderer/components/InputBox/InputBox.tsx:455-455]().

**Sources:** [src/renderer/components/InputBox/InputBox.tsx:448-469](), [src/renderer/hooks/useInputBoxHistory.ts:1-100]()

---

## Keyboard Shortcuts

The input box supports configurable keyboard shortcuts for message submission, defined in `SettingsStore`.

### Shortcut Detection

The `InputBox` builds a `isPressedHash` to check the current keyboard event against user settings:

```typescript
const isPressedHash: Record<ShortcutSendValue, boolean> = {
  '': false,
  'Enter': event.keyCode === 13 && !event.shiftKey && !event.ctrlKey && !event.altKey && !event.metaKey,
  'CommandOrControl+Enter': event.keyCode === 13 && (event.ctrlKey || event.metaKey) && !event.shiftKey,
  'Ctrl+Enter': event.keyCode === 13 && event.ctrlKey && !event.shiftKey,
  'Command+Enter': event.keyCode === 13 && event.metaKey,
  'Shift+Enter': event.keyCode === 13 && event.shiftKey,
  'Ctrl+Shift+Enter': event.keyCode === 13 && event.ctrlKey && event.shiftKey,
}
```

**Sources:** [src/renderer/components/InputBox/InputBox.tsx:411-419]()

---

## Quote and Context Injection

Users can inject quoted text from existing messages into the input area.

- **Mechanism:** The `InputBox` exposes a `setQuote` method via `useImperativeHandle` [src/renderer/components/InputBox/InputBox.tsx:392-398]().
- **Trigger:** When a user clicks "Quote" on a message, the content is appended to the current `messageInput` state [src/renderer/components/InputBox/InputBox.tsx:393-397]().

**Sources:** [src/renderer/components/InputBox/InputBox.tsx:391-398]()

---

# Page: Context Management

# Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/renderer/packages/context-management/compaction.ts](src/renderer/packages/context-management/compaction.ts)
- [src/renderer/packages/context-management/context-builder.ts](src/renderer/packages/context-management/context-builder.ts)
- [src/renderer/packages/context-management/context-tokens.hook.test.ts](src/renderer/packages/context-management/context-tokens.hook.test.ts)
- [src/renderer/packages/context-management/context-tokens.integration.test.ts](src/renderer/packages/context-management/context-tokens.integration.test.ts)
- [src/renderer/packages/context-management/context-tokens.ts](src/renderer/packages/context-management/context-tokens.ts)
- [src/renderer/packages/context-management/context-tokens.unit.test.ts](src/renderer/packages/context-management/context-tokens.unit.test.ts)
- [src/renderer/packages/context-management/index.ts](src/renderer/packages/context-management/index.ts)
- [src/renderer/packages/prompts.ts](src/renderer/packages/prompts.ts)
- [src/renderer/packages/token-estimation/analyzer.ts](src/renderer/packages/token-estimation/analyzer.ts)
- [src/renderer/packages/token-estimation/computation-queue.ts](src/renderer/packages/token-estimation/computation-queue.ts)
- [src/renderer/packages/token-estimation/hooks/useTokenEstimation.ts](src/renderer/packages/token-estimation/hooks/useTokenEstimation.ts)
- [src/renderer/packages/token.test.ts](src/renderer/packages/token.test.ts)
- [src/renderer/packages/token.tsx](src/renderer/packages/token.tsx)
- [src/shared/context/builder.test.ts](src/shared/context/builder.test.ts)
- [src/shared/context/builder.ts](src/shared/context/builder.ts)

</details>



## Purpose and Scope

This document explains how Chatbox manages conversation context when sending messages to AI models. Context management determines which historical messages, attachments, and metadata are included in each API request, balancing comprehension depth with token limits, response efficiency, and model context window constraints.

For information about message storage and persistence, see [Data Storage and Migration](3.4). For thread and conversation organization, see [Threading and Conversation Management](6.3).

## Overview

Context management in Chatbox controls which messages from the conversation history are sent to the AI model with each request. Since AI models have finite token limits (context windows) and costs scale with context size, Chatbox provides configurable context windows and an automated compaction system to intelligently select relevant messages while respecting constraints.

The context management system involves:
1. **Context Building**: Selecting messages based on `maxContextMessageCount` settings and applying compaction boundaries [src/shared/context/builder.ts:11-41]().
2. **Token Estimation**: Real-time calculation of token usage using a background computation queue [src/renderer/packages/token-estimation/hooks/useTokenEstimation.ts:16-97]().
3. **Compaction**: Automatically summarizing older parts of the conversation when the context window is nearly full [src/renderer/packages/context-management/compaction.ts:54-122]().
4. **Attachment Injection**: Handling large files via inline content or preview modes [src/shared/context/builder.ts:166-202]().

Sources: [src/renderer/packages/context-management/index.ts:1-39](), [src/renderer/packages/token-estimation/analyzer.ts:1-49](), [src/shared/context/builder.ts:11-41]()

## Context Building Architecture

The context building process transforms the session's message history into a format suitable for AI model consumption. This logic is shared between the renderer and shared packages to ensure consistency.

### Context Construction Flow

```mermaid
graph TB
    subgraph "Entry Points"
        Session["buildContextForSession()
        context-builder.ts"]
        Thread["buildContextForThread()
        context-builder.ts"]
    end

    subgraph "Core Logic (buildContext)"
        FilterGen["Filter out 'generating' messages"]
        ApplyCompaction["applyCompaction()
        Find latest boundary & summary"]
        CleanTools["cleanToolCalls()
        Remove old tool-call parts"]
        ApplyLimit["applyMessageLimit()
        Respect maxContextMessageCount"]
        Inject["injectAttachments()
        Resolve file/link content"]
    end

    Session --> FilterGen
    Thread --> FilterGen
    FilterGen --> ApplyCompaction
    ApplyCompaction --> CleanTools
    CleanTools --> ApplyLimit
    ApplyLimit --> Inject
```

**Key Implementation Details:**
- **Tool Call Cleanup**: To save tokens, older assistant messages have their `tool-call` content parts removed, keeping only the final text response, controlled by `keepToolCallRounds` [src/shared/context/builder.ts:87-100]().
- **Message Limit**: `applyMessageLimit` ensures the last user message (the current prompt) is always preserved, even if `maxContextMessageCount` is 0 [src/shared/context/builder.ts:150-164]().
- **System Prompt Preservation**: If a system message exists, it is pinned to the start of the context regardless of compaction or limits [src/shared/context/builder.ts:70-73]().

Sources: [src/shared/context/builder.ts:11-41](), [src/shared/context/builder.ts:87-100](), [src/renderer/packages/context-management/context-builder.ts:19-56]()

## Context Selection and Compaction

### Auto-Compaction System
When a conversation grows too long, Chatbox triggers "Compaction". This process uses an AI model to generate a summary of the current context and inserts it as a special `isSummary` message.

1. **Detection**: `needsCompaction` checks if the estimated tokens exceed a threshold (default 80%) of the model's context window [src/renderer/packages/context-management/compaction.ts:104-122]().
2. **Summarization**: `generateSummaryWithStream` creates a concise summary of the messages to be compacted [src/renderer/packages/context-management/summary-generator.ts:37-37]().
3. **Boundary Management**: A `CompactionPoint` is created, marking the `boundaryMessageId`. Messages before this point are excluded, and the `summaryMessageId` is prepended to the remaining context [src/shared/context/builder.ts:48-75]().

Sources: [src/renderer/packages/context-management/compaction.ts:54-122](), [src/renderer/packages/context-management/compaction-detector.ts:9-15](), [src/shared/context/builder.ts:43-76]()

## Token Estimation System

Chatbox implements a sophisticated token estimation system that operates asynchronously to avoid blocking the UI thread.

```mermaid
graph TD
    UI["InputBox / MessageList"]
    Hook["useTokenEstimation()
    token-estimation/hooks"]
    Analyzer["analyzeTokenRequirements()
    token-estimation/analyzer.ts"]
    Queue["ComputationQueue
    token-estimation/computation-queue.ts"]
    Tokenizer["estimateTokens()
    token-estimation/tokenizer.ts"]

    UI --> Hook
    Hook --> Analyzer
    Analyzer -->|Uncached Tasks| Queue
    Queue -->|Background Task| Tokenizer
    Tokenizer -->|Update Store| UI
```

**Key Entities:**
- **`analyzeTokenRequirements`**: Determines which messages need new calculations based on cache validity. It prioritizes the current input message over historical context [src/renderer/packages/token-estimation/analyzer.ts:88-150]().
- **`ComputationQueue`**: Manages background tasks with priority-based scheduling (lower number = higher priority) [src/renderer/packages/token-estimation/computation-queue.ts:40-69]().
- **Cache Validation**: `isMessageTextCacheValid` checks if the cached token count matches the current message `updatedAt` timestamp to prevent stale estimates [src/renderer/packages/token-estimation/analyzer.ts:183-183]().

Sources: [src/renderer/packages/token-estimation/hooks/useTokenEstimation.ts:16-97](), [src/renderer/packages/token-estimation/analyzer.ts:88-150](), [src/renderer/packages/token-estimation/computation-queue.ts:1-10]()

## Attachment and Tool Management

Context management also handles how large external data (files, web pages) is presented to the model.

### File Attachment Strategies
Depending on the file size and model capabilities, Chatbox uses two methods during `injectAttachments`:

1. **Inline Injection**: For small files (≤ `MAX_INLINE_FILE_LINES`), the full content is wrapped in markers [src/shared/context/builder.ts:4-5]().
2. **Preview Mode**: If `modelSupportToolUseForFile` is enabled and the file is large, only a preview (first 100 lines) is sent to save tokens [src/renderer/packages/token.tsx:188-190]().

### Token Calculation for Attachments
Token counts for attachments are cached in `tokenCountMap` using specific keys like `default` or `deepseek` [src/renderer/packages/token.tsx:20-25](). The estimation includes wrapper overhead (file name, size metadata) [src/renderer/packages/token.tsx:213-227]().

Sources: [src/shared/context/builder.ts:166-202](), [src/renderer/packages/token.tsx:178-230](), [src/renderer/packages/token-estimation/analyzer.ts:105-114]()

## Context Configuration

The context window is governed by hierarchical settings:

| Setting | Level | Description |
| :--- | :--- | :--- |
| `maxContextMessageCount` | Session/Global | Maximum number of historical messages to include [src/shared/context/builder.ts:150-164](). |
| `autoCompaction` | Session/Global | Toggle for automatic context summarization [src/renderer/packages/context-management/compaction.ts:43-48](). |
| `compactionThreshold` | Global | Percentage of context window used before triggering compaction [src/renderer/packages/context-management/compaction.ts:117-118](). |
| `contextWindow` | Model Definition | The hard limit defined by the AI provider for a specific model [src/renderer/packages/context-management/compaction.ts:19-28](). |

Sources: [src/renderer/packages/context-management/compaction.ts:19-48](), [src/shared/context/builder.ts:150-164]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/renderer/i18n/locales/de/translation.json](src/renderer/i18n/locales/de/translation.json)
- [src/renderer/i18n/locales/en/translation.json](src/renderer/i18n/locales/en/translation.json)
- [src/renderer/i18n/locales/fr/translation.json](src/renderer/i18n/locales/fr/translation.json)
- [src/renderer/i18n/locales/ja/translation.json](src/renderer/i18n/locales/ja/translation.json)
- [src/renderer/i18n/locales/ko/translation.json](src/renderer/i18n/locales/ko/translation.json)
- [src/renderer/i18n/locales/ru/translation.json](src/renderer/i18n/locales/ru/translation.json)
- [src/renderer/i18n/locales/zh-Hans/translation.json](src/renderer/i18n/locales/zh-Hans/translation.json)
- [src/renderer/i18n/locales/zh-Hant/translation.json](src/renderer/i18n/locales/zh-Hant/translation.json)

</details>



Chatbox provides advanced capabilities that extend core chat functionality, including document-based knowledge retrieval (RAG), external tool integration via MCP, web search, file processing, custom AI personas, team sharing, and image generation. These features transform Chatbox from a simple chat interface into a comprehensive AI productivity platform.

For basic chat functionality, see [Session and Message Management](#6). For AI provider configuration, see [AI Model Integration](#4).

## Knowledge Base System

The Knowledge Base feature implements Retrieval-Augmented Generation (RAG), allowing AI models to answer questions based on your documents. Documents are processed into chunks, embedded into vectors, and semantically searched during conversations.

### Knowledge Base Architecture

```mermaid
graph TB
    subgraph "Document Ingestion"
        UPLOAD["File Upload<br/>PDF, DOC, TXT, Code"]
        PARSE["Document Parsing<br/>extractText()"]
        CHUNK["Text Chunking<br/>split by token limit"]
    end
    
    subgraph "Vector Storage"
        EMBED["Embedding Generation<br/>text-embedding models"]
        VECTORDB["Vector Database<br/>libsql storage"]
        METADATA["File Metadata<br/>KnowledgeBaseFile"]
    end
    
    subgraph "Query Processing"
        USER_QUERY["User Message"]
        SEMANTIC_SEARCH["Semantic Search<br/>vector similarity"]
        RERANK["Reranking<br/>rerank models"]
        RESULTS["KnowledgeBaseSearchResult[]"]
    end
    
    subgraph "Context Injection"
        CONTEXT_BUILD["constructMessagesWithKnowledgeBaseResults()"]
        PROMPT_ENHANCEMENT["Add relevant chunks to context"]
        MODEL_CALL["AI Model Generation"]
    end
    
    UPLOAD --> PARSE
    PARSE --> CHUNK
    CHUNK --> EMBED
    EMBED --> VECTORDB
    VECTORDB --> METADATA
    
    USER_QUERY --> SEMANTIC_SEARCH
    SEMANTIC_SEARCH --> VECTORDB
    VECTORDB --> RERANK
    RERANK --> RESULTS
    
    RESULTS --> CONTEXT_BUILD
    CONTEXT_BUILD --> PROMPT_ENHANCEMENT
    PROMPT_ENHANCEMENT --> MODEL_CALL
```

Sources: [src/renderer/i18n/locales/en/translation.json:12-12](), [src/renderer/i18n/locales/en/translation.json:111-115]()

### Knowledge Base Data Structures

| Entity | Description |
|--------|-------------|
| `KnowledgeBase` | Knowledge base configuration including `embeddingModel` and `rerankModel`. |
| `KnowledgeBaseFile` | Tracked document metadata including `filename`, `filepath`, and `status`. |
| `KnowledgeBaseSearchResult` | Search result containing `text` and relevance `score`. |

Sources: [src/renderer/i18n/locales/en/translation.json:111-125]()

### Model Configuration

Knowledge bases require specialized model types for processing:

1. **Embedding Model**: Converts text to vectors for semantic search.
2. **Rerank Model**: Re-scores search results for better relevance.
3. **Vision Model**: Processes images and PDF layouts in documents via OCR.

Default models are automatically configured for Chatbox AI users. Custom providers must specify compatible models in their settings.

Sources: [src/renderer/i18n/locales/en/translation.json:93-94](), [src/renderer/i18n/locales/en/translation.json:344-346]()

For details, see [Knowledge Base System](#7.1).

## MCP Server Integration

Chatbox implements the Model Context Protocol (MCP), enabling AI models to access external tools and data sources through standardized interfaces. MCP servers can be local command-line tools (stdio transport) or remote HTTP/SSE services.

### MCP Architecture

```mermaid
graph TB
    subgraph "Chatbox Client"
        MCP_UI["MCP Settings UI"]
        MCP_STATUS["useMCPServerStatus"]
        MCP_CTRL["mcpController"]
    end
    
    subgraph "Server Management"
        BUILTIN_MCP["BUILTIN_MCP_SERVERS"]
        CUSTOM_MCP["Custom Server Configs"]
        MCP_INST["MCPServer Instances"]
    end
    
    subgraph "Transport Layer"
        STDIO_TRANS["stdio transport<br/>(Local Binary)"]
        HTTP_TRANS["http transport<br/>(Remote URL)"]
    end
    
    MCP_UI --> MCP_STATUS
    MCP_STATUS --> MCP_CTRL
    MCP_CTRL --> MCP_INST
    MCP_INST --> STDIO_TRANS
    MCP_INST --> HTTP_TRANS
```

Sources: [src/renderer/i18n/locales/en/translation.json:10-10](), [src/renderer/i18n/locales/en/translation.json:38-46]()

For details, see [MCP Server Integration](#7.2).

## Web Search and Browsing

Chatbox provides real-time internet access for AI models through integrated web search capabilities. The system supports multiple search providers and automatically determines when to search based on user queries or explicit tool calls.

### Search Flow Architecture

```mermaid
graph TB
    subgraph "User Interaction"
        MSG_INPUT["User Message"]
        BROWSE_SET["webBrowsing Setting"]
    end
    
    subgraph "Search Logic"
        TOOL_CHECK["isSupportToolUse()"]
        SEARCH_TOOL["websearchToolSet"]
        PROMPT_FALLBACK["searchByPromptEngineering()"]
    end
    
    subgraph "Execution"
        SEARCH_PROV["Web Search Provider"]
        TAVILY_API["Tavily"]
        BING_API["Bing"]
        GOOGLE_API["Google"]
    end
    
    MSG_INPUT --> BROWSE_SET
    BROWSE_SET --> TOOL_CHECK
    TOOL_CHECK -->|"Native"| SEARCH_TOOL
    TOOL_CHECK -->|"Fallback"| PROMPT_FALLBACK
    
    SEARCH_TOOL --> SEARCH_PROV
    PROMPT_FALLBACK --> SEARCH_PROV
    SEARCH_PROV --> TAVILY_API
    SEARCH_PROV --> BING_API
    SEARCH_PROV --> GOOGLE_API
```

Sources: [src/renderer/i18n/locales/en/translation.json:813-817](), [src/renderer/i18n/locales/en/translation.json:843-845]()

For details, see [Web Search and Browsing](#7.3).

## File and Media Handling

Chatbox supports attaching files and links to messages. Files are processed into text and injected into message context for models without native file support. Large files are handled via specialized tools like `read_file` and `search_file_content`.

### File Processing Strategy

| File Type | Handling Method |
|-----------|-----------------|
| Text/Code | Inline injection or `readFileTool` for large files. |
| Images | Native Vision or `imageOCR` processing. |
| PDFs | Text extraction or Vision-based parsing. |

Sources: [src/renderer/i18n/locales/en/translation.json:5-9](), [src/renderer/i18n/locales/en/translation.json:49-51]()

For details, see [File and Media Handling](#7.4).

## AI Copilots System

The Copilots feature allows users to create, configure, and use custom AI personas. These personas can have specialized system prompts, model configurations, and skills (tools).

For details, see [AI Copilots System](#7.5).

## Team Collaboration and Sharing

Chatbox provides team sharing capabilities that allow organizations to share AI resources without exposing API keys to individual team members via a specialized proxy server or license management system.

For details, see [Team Collaboration and Sharing](#7.6).

## Image Generation

Chatbox integrates with image generation models like DALL-E-3 to provide image generation workflows directly within the chat interface, supporting reference images and prompt-based generation.

### Image Generation Flow

```mermaid
graph LR
    P_INPUT["User Prompt"]
    S_TYPE["SessionType: 'picture'"]
    GEN_ACTION["generateImage()"]
    UI_LOAD["createLoadingPictures()"]
    
    P_INPUT --> S_TYPE
    S_TYPE --> GEN_ACTION
    GEN_ACTION --> UI_LOAD
```

Sources: [src/renderer/i18n/locales/en/translation.json:20-24](), [src/renderer/i18n/locales/en/translation.json:312-315]()

For details, see [Image Generation](#7.7).

---

# Page: Knowledge Base System

# Knowledge Base System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/dependency-reorg.md](docs/dependency-reorg.md)
- [src/main/knowledge-base/db.ts](src/main/knowledge-base/db.ts)
- [src/main/knowledge-base/file-loaders.ts](src/main/knowledge-base/file-loaders.ts)
- [src/main/knowledge-base/ipc-handlers.ts](src/main/knowledge-base/ipc-handlers.ts)
- [src/main/knowledge-base/model-providers.ts](src/main/knowledge-base/model-providers.ts)
- [src/main/knowledge-base/parsers/chatbox-parser.ts](src/main/knowledge-base/parsers/chatbox-parser.ts)
- [src/main/knowledge-base/parsers/index.ts](src/main/knowledge-base/parsers/index.ts)
- [src/main/knowledge-base/parsers/local-parser.ts](src/main/knowledge-base/parsers/local-parser.ts)
- [src/main/knowledge-base/parsers/mineru-parser.ts](src/main/knowledge-base/parsers/mineru-parser.ts)
- [src/main/knowledge-base/parsers/types.ts](src/main/knowledge-base/parsers/types.ts)
- [src/renderer/components/knowledge-base/KnowledgeBase.tsx](src/renderer/components/knowledge-base/KnowledgeBase.tsx)
- [src/renderer/components/knowledge-base/KnowledgeBaseDocuments.tsx](src/renderer/components/knowledge-base/KnowledgeBaseDocuments.tsx)
- [src/renderer/components/knowledge-base/KnowledgeBaseMenu.tsx](src/renderer/components/knowledge-base/KnowledgeBaseMenu.tsx)
- [src/renderer/components/knowledge-base/RemoteRetryModal.tsx](src/renderer/components/knowledge-base/RemoteRetryModal.tsx)
- [src/renderer/components/settings/DocumentParserSettings.tsx](src/renderer/components/settings/DocumentParserSettings.tsx)
- [src/renderer/packages/model-calls/message-utils.ts](src/renderer/packages/model-calls/message-utils.ts)
- [src/renderer/platform/knowledge-base/desktop-controller.ts](src/renderer/platform/knowledge-base/desktop-controller.ts)
- [src/renderer/platform/knowledge-base/interface.ts](src/renderer/platform/knowledge-base/interface.ts)
- [src/shared/utils/knowledge-base-model-parser.ts](src/shared/utils/knowledge-base-model-parser.ts)
- [test/integration/model-provider/tool-use-history.test.ts](test/integration/model-provider/tool-use-history.test.ts)

</details>



## Purpose and Scope

The Knowledge Base system implements Retrieval-Augmented Generation (RAG) to enhance AI conversations with contextual information from user-uploaded documents. This system bridges the gap between static AI models and private, dynamic user data by converting documents into a searchable vector format stored locally in a SQLite/LibSQL database. 

The scope includes the complete document processing pipeline: document upload, multi-strategy parsing, chunking, embedding generation, storage, and semantic search integration within chat sessions.

## Architecture Overview

The Knowledge Base system follows a multi-process architecture. The **Renderer Process** handles the UI and file selection, while the **Main Process** manages the database, vector store, document parsing, and embedding generation.

### RAG Pipeline and Code Entity Mapping

The following diagram maps the logical RAG stages to the specific classes and functions in the codebase.

```mermaid
graph TB
    subgraph "Frontend (Renderer Process)"
        UI["KnowledgeBaseDocuments.tsx"]
        Controller["DesktopKnowledgeBaseController"]
        Hooks["useKnowledgeBaseFiles"]
    end

    subgraph "Bridge (IPC)"
        IPC["ipc-handlers.ts"]
    end

    subgraph "Backend (Main Process)"
        Loader["file-loaders.ts<br/>processFileWithMastra"]
        Router["parsers/index.ts<br/>parseFileWithRouter"]
        
        subgraph "Parsers"
            Local["local-parser.ts"]
            Mineru["MineruParser"]
            CB["chatbox-parser.ts"]
        end
        
        Embed["model-providers.ts<br/>getEmbeddingProvider"]
        DB["db.ts<br/>LibSQLVector"]
    end

    UI --> Hooks
    Hooks --> Controller
    Controller -- "ipc.invoke('kb:file:upload')" --> IPC
    IPC --> Loader
    Loader --> Router
    Router --> Local
    Router --> Mineru
    Router --> CB
    Loader --> Embed
    Loader --> DB
```
Sources: [src/renderer/components/knowledge-base/KnowledgeBaseDocuments.tsx:68-74](), [src/renderer/platform/knowledge-base/desktop-controller.ts:6-42](), [src/main/knowledge-base/ipc-handlers.ts:15-18](), [src/main/knowledge-base/file-loaders.ts:69-74](), [src/main/knowledge-base/parsers/index.ts:1-10]()

## Data Storage and Schema

The system uses a dedicated SQLite database (`chatbox_kb.db`) managed via `@libsql/client` and `LibSQLVector`.

### Database Entity Relationship

```mermaid
erDiagram
    KNOWLEDGE_BASE ||--o{ KB_FILE : contains
    KNOWLEDGE_BASE {
        integer id PK
        text name
        text embedding_model
        text rerank_model
        text vision_model
        text document_parser
        text provider_mode "chatbox-ai|custom"
    }
    KB_FILE {
        integer id PK
        integer kb_id FK
        text filename
        text filepath
        text status "pending|processing|done|failed|paused"
        integer chunk_count
        integer total_chunks
        text parser_type "local|chatbox-ai|mineru"
        integer use_remote_parsing "boolean"
    }
    KB_FILE ||--o{ VECTOR_INDEX : "indexed in"
    VECTOR_INDEX {
        integer chunk_id
        vector embedding
        text content
    }
```
Sources: [src/main/knowledge-base/db.ts:12-53](), [src/main/knowledge-base/db.ts:79-98]()

## Document Processing Pipeline

### 1. Document Upload and Validation
Users upload files via `KnowledgeBaseDocuments.tsx`. The system performs MIME type correction for Windows compatibility (e.g., mapping `.md` to `text/markdown`) to ensure the correct parser is selected.
Sources: [src/renderer/components/knowledge-base/KnowledgeBaseDocuments.tsx:119-165]()

### 2. Document Parsing
The system uses a `parseFileWithRouter` logic to select the best parser based on `DocumentParserConfig`:
*   **Local Parser:** Standard extraction for PDF, DOCX, TXT. [src/main/knowledge-base/parsers/local-parser.ts:1-10]()
*   **MinerU Parser:** A cloud-based high-precision parser for complex layouts. It uses a polling mechanism (`pollBatchResult`) with a default interval of 10 seconds. [src/main/knowledge-base/parsers/mineru-parser.ts:78-128]()
*   **Chatbox AI Parser:** Cloud-optimized parsing for various formats, consuming compute points. [src/renderer/components/settings/DocumentParserSettings.tsx:25-26]()

### 3. Chunking and Embedding
The `processFileWithMastra` function orchestrates the transformation of raw text into searchable vectors:
*   **Chunking:** Uses the `MDocument` class from `@mastra/rag` with a `recursive` strategy, a size of 512 tokens, and 50 tokens of overlap. [src/main/knowledge-base/file-loaders.ts:102-106]()
*   **Batching:** Embeddings are generated in batches of 50 to optimize API performance. [src/main/knowledge-base/file-loaders.ts:153-162]()
*   **Resumption:** The system tracks `chunk_count` in the `kb_file` table to allow resuming interrupted processing batches. [src/main/knowledge-base/file-loaders.ts:83-89]()

### 4. Vector Storage
Vectors are stored in `LibSQLVector`. An index is automatically created for each knowledge base (named `kb_{id}`) with the dimension matching the embedding model's output (e.g., 1536 for OpenAI `text-embedding-3-small`).
Sources: [src/main/knowledge-base/file-loaders.ts:151-160]()

## Semantic Search and Retrieval

When a session has an active Knowledge Base, the following flow occurs:

1.  **Query Embedding:** The user's input is converted into a vector using the model returned by `getEmbeddingProvider`. [src/main/knowledge-base/model-providers.ts:53-105]()
2.  **Vector Search:** `searchKnowledgeBase` performs a similarity search against the LibSQL index using `vectorStore.query`. [src/main/knowledge-base/file-loaders.ts:6-9]()
3.  **Reranking (Optional):** If a `rerank_model` is configured, results are re-scored using `getRerankProvider` (e.g., via Cohere or Chatbox AI). [src/main/knowledge-base/model-providers.ts:185-190]()
4.  **Context Injection:** The top-scoring text chunks are injected into the message context. This is handled during the conversion of messages for the model. [src/renderer/packages/model-calls/message-utils.ts:161-198]()

## Configuration and Provider Modes

Knowledge bases can operate in two primary modes defined in `KnowledgeBaseProviderMode`:
*   **Chatbox AI Mode:** Optimized defaults using Chatbox AI's embedding and parsing services. [src/renderer/components/knowledge-base/KnowledgeBase.tsx:110-120]()
*   **Custom Mode:** Allows users to manually select embedding models (e.g., OpenAI, Ollama) and rerankers. [src/renderer/components/knowledge-base/KnowledgeBase.tsx:127-135]()

| Configuration Field | Description | Source |
| :--- | :--- | :--- |
| `embedding_model` | Format `providerId:modelId` used for vector generation. | [src/shared/utils/knowledge-base-model-parser.ts:5-17]() |
| `document_parser` | JSON config defining if parsing is `local`, `mineru`, or `chatbox-ai`. | [src/main/knowledge-base/ipc-handlers.ts:78-86]() |
| `rerank_model` | Optional model to improve retrieval precision. | [src/main/knowledge-base/model-providers.ts:185-190]() |

## Key Components and Functions

### Backend (Main Process)
*   `initializeDatabase`: Sets up SQLite and LibSQL vector store, ensuring the `kb_file` and `knowledge_base` tables exist. [src/main/knowledge-base/db.ts:114-136]()
*   `processFileWithMastra`: The core loop for parsing, chunking, and embedding. [src/main/knowledge-base/file-loaders.ts:69-74]()
*   `MineruParser`: Implements the `DocumentParser` interface for high-precision cloud parsing via the MinerU API. [src/main/knowledge-base/parsers/mineru-parser.ts:78-81]()

### Frontend (Renderer Process)
*   `KnowledgeBaseDocuments`: React component for managing the file list, upload status, and polling for updates. [src/renderer/components/knowledge-base/KnowledgeBaseDocuments.tsx:53]()
*   `KnowledgeBasePage`: Management UI for creating and editing KBs, including model selection. [src/renderer/components/knowledge-base/KnowledgeBase.tsx:86]()
*   `KnowledgeBaseMenu`: Dropdown in the chat interface to switch between KBs or access settings. [src/renderer/components/knowledge-base/KnowledgeBaseMenu.tsx:18]()

Sources:
*   `src/main/knowledge-base/db.ts`
*   `src/main/knowledge-base/file-loaders.ts`
*   `src/main/knowledge-base/ipc-handlers.ts`
*   `src/main/knowledge-base/model-providers.ts`
*   `src/renderer/components/knowledge-base/KnowledgeBaseDocuments.tsx`
*   `src/renderer/platform/knowledge-base/desktop-controller.ts`
*   `src/renderer/components/settings/DocumentParserSettings.tsx`

---

# Page: MCP Server Integration

# MCP Server Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/deeplinks.ts](src/main/deeplinks.ts)
- [src/main/menu.ts](src/main/menu.ts)
- [src/renderer/components/knowledge-base/ChunksPreviewModal.tsx](src/renderer/components/knowledge-base/ChunksPreviewModal.tsx)
- [src/renderer/components/mcp/MCPMenu.tsx](src/renderer/components/mcp/MCPMenu.tsx)
- [src/renderer/components/settings/mcp/BuiltinServersSection.tsx](src/renderer/components/settings/mcp/BuiltinServersSection.tsx)
- [src/renderer/components/settings/mcp/ConfigModal.tsx](src/renderer/components/settings/mcp/ConfigModal.tsx)
- [src/renderer/components/settings/mcp/CustomServersSection.tsx](src/renderer/components/settings/mcp/CustomServersSection.tsx)
- [src/renderer/components/settings/mcp/utils.ts](src/renderer/components/settings/mcp/utils.ts)
- [src/renderer/hooks/mcp.ts](src/renderer/hooks/mcp.ts)
- [src/renderer/modals/ArtifactPreview.tsx](src/renderer/modals/ArtifactPreview.tsx)
- [src/renderer/packages/mcp/controller.ts](src/renderer/packages/mcp/controller.ts)
- [src/renderer/routes/settings/mcp.tsx](src/renderer/routes/settings/mcp.tsx)
- [src/renderer/utils/base64.ts](src/renderer/utils/base64.ts)
- [src/renderer/utils/track.ts](src/renderer/utils/track.ts)

</details>



This document covers the Model Context Protocol (MCP) server integration system in Chatbox, which enables connecting external servers to provide tools and capabilities to AI models. The MCP system allows AI models to access external resources, databases, APIs, and other services through standardized tool interfaces.

For information about AI model provider integration, see [AI Model Integration](). For UI components and settings management, see [User Interface]().

## System Architecture

The MCP integration system is built on a layered architecture that manages server lifecycles, configurations, and communication protocols.

### MCP Integration Overview

```mermaid
graph TB
    subgraph "User Interface Layer"
        CustomServersSection["CustomServersSection"]
        ConfigModal["ConfigModal"]
        ServerCard["ServerCard"]
        ServerRegistrySpotlight["ServerRegistrySpotlight"]
        MCPMenu["MCPMenu"]
    end
    
    subgraph "React Hooks Layer"
        useMCPServerStatus["useMCPServerStatus"]
        useToggleMCPServer["useToggleMCPServer"]
    end
    
    subgraph "MCP Controller Layer"
        mcpController["mcpController"]
        MCPServer["MCPServer"]
        MCPServerConfig["MCPServerConfig"]
    end
    
    subgraph "Transport Layer"
        IPCStdioTransport["IPCStdioTransport"]
        StreamableHTTPClientTransport["StreamableHTTPClientTransport"]
    end
    
    subgraph "External MCP Servers"
        BuiltinServers["Built-in MCP Servers"]
        CustomServers["Custom MCP Servers"]
    end
    
    CustomServersSection --> useMCPServerStatus
    CustomServersSection --> useToggleMCPServer
    ConfigModal --> MCPServer
    MCPMenu --> useMCPServerStatus
    
    useMCPServerStatus --> mcpController
    useToggleMCPServer --> mcpController
    
    mcpController --> MCPServer
    MCPServer --> IPCStdioTransport
    MCPServer --> StreamableHTTPClientTransport
    
    IPCStdioTransport --> CustomServers
    StreamableHTTPClientTransport --> CustomServers
```

Sources: [src/renderer/packages/mcp/controller.ts:1-114](), [src/renderer/hooks/mcp.ts:1-65](), [src/renderer/components/settings/mcp/ConfigModal.tsx:1-212](), [src/renderer/components/settings/mcp/CustomServersSection.tsx:1-187](), [src/renderer/components/mcp/MCPMenu.tsx:43-115]()

### Server Configuration Data Flow

```mermaid
graph LR
    subgraph "Configuration Sources"
        BuiltinConfig["getBuiltinServerConfig"]
        UserConfig["settings.mcp.servers"]
        RegistryConfig["MCPRegistryEntry"]
        DeepLink["searchParams.install"]
    end
    
    subgraph "Form Processing"
        ConfigForm["ConfigForm"]
        FormValues["MCPServerConfigFormValues"]
        ConfigUtils["getConfigFromFormValues"]
        JsonUtils["parseServerFromJson"]
    end
    
    subgraph "Server Management"
        MCPServerConfig["MCPServerConfig"]
        mcpController["mcpController.bootstrap"]
        MCPServer["MCPServer instance"]
    end
    
    subgraph "Runtime State"
        MCPServerStatus["MCPServerStatus"]
        ToolSet["ToolSet"]
    end
    
    BuiltinConfig --> MCPServerConfig
    UserConfig --> MCPServerConfig
    RegistryConfig --> FormValues
    DeepLink --> JsonUtils
    JsonUtils --> MCPServerConfig
    
    FormValues --> ConfigUtils
    ConfigUtils --> MCPServerConfig
    ConfigForm --> FormValues
    
    MCPServerConfig --> mcpController
    mcpController --> MCPServer
    
    MCPServer --> MCPServerStatus
    MCPServer --> ToolSet
```

Sources: [src/renderer/packages/mcp/controller.ts:117-218](), [src/renderer/routes/settings/mcp.tsx:28-44](), [src/renderer/components/settings/mcp/utils.ts:41-64](), [src/renderer/hooks/mcp.ts:3-33]()

## Server Configuration and Management

### MCPServerConfig Structure

The `MCPServerConfig` interface defines the configuration structure for MCP servers. Configurations are persisted in the `settingsStore` [src/renderer/stores/settingsStore.ts]().

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Unique identifier (UUID) generated via `uuid()` [src/renderer/components/settings/mcp/utils.ts:111]() |
| `name` | string | Display name for the server |
| `enabled` | boolean | Whether the server is active [src/renderer/packages/mcp/controller.ts:123]() |
| `transport` | object | Transport configuration (stdio or http) [src/renderer/packages/mcp/controller.ts:13]() |

### Transport Types

The `mcpController` supports two transport mechanisms via the `createClient` function [src/renderer/packages/mcp/controller.ts:12-62]():

#### stdio Transport
- **Type**: `stdio`
- **Implementation**: Uses `IPCStdioTransport` which communicates with the main process via Electron IPC [src/renderer/packages/mcp/controller.ts:14]().
- **Configuration**: Includes `command`, `args`, and `env` (environment variables) [src/renderer/components/settings/mcp/utils.ts:45-50]().
- **Validation**: Uses `shell-quote` to parse command strings into executable and arguments [src/renderer/components/settings/mcp/utils.ts:44]().

#### HTTP/SSE Transport  
- **Type**: `http`
- **Implementation**: Uses `StreamableHTTPClientTransport` from the MCP SDK [src/renderer/packages/mcp/controller.ts:36]().
- **Fallback**: Falls back to standard `sse` transport if streamable HTTP initialization fails [src/renderer/packages/mcp/controller.ts:50-54]().
- **Configuration**: Includes `url` and optional `headers` [src/renderer/components/settings/mcp/utils.ts:52-56]().

Sources: [src/renderer/packages/mcp/controller.ts:12-62](), [src/renderer/components/settings/mcp/utils.ts:41-64]()

### Server Lifecycle Management

The `mcpController` manages a singleton map of `MCPServer` instances [src/renderer/packages/mcp/controller.ts:118]().

1. **Bootstrap**: During app initialization, `mcpController.bootstrap` starts all servers marked as `enabled` in the configuration [src/renderer/packages/mcp/controller.ts:121-127]().
2. **Start**: `MCPServer.start()` transitions state from `idle` to `starting`, then `running` once the client is created and tools are fetched via `client.tools()` [src/renderer/packages/mcp/controller.ts:82-96]().
3. **Update**: `mcpController.updateServer` compares transport configurations. If changed, it stops the old instance and starts a new one; otherwise, it just updates the config reference [src/renderer/packages/mcp/controller.ts:154-170]().
4. **Stop**: `MCPServer.stop()` closes the client connection and clears tool definitions [src/renderer/packages/mcp/controller.ts:98-106]().

Sources: [src/renderer/packages/mcp/controller.ts:64-114](), [src/renderer/packages/mcp/controller.ts:117-170]()

## Tool Execution and Normalization

When tools are requested by the AI model, `mcpController.getAvailableTools()` aggregates tools from all running servers [src/renderer/packages/mcp/controller.ts:197-217]().

### Tool Name Normalization
To avoid name collisions between different MCP servers, tool names are normalized using the pattern: `mcp__[server_name]__[tool_name]`. The server name is lowercased and spaces are replaced with underscores [src/renderer/packages/mcp/controller.ts:222-228]().

### Error Handling
The `execute` wrapper for each tool catches runtime errors and returns the error object as a result rather than throwing. This prevents the LLM generation pipeline from being interrupted by a single tool failure [src/renderer/packages/mcp/controller.ts:205-211]().

Sources: [src/renderer/packages/mcp/controller.ts:197-228]()

## User Interface and Integration

### Deep Link Installation
Chatbox supports a deep link protocol `chatbox://mcp/install?server=` for installing MCP servers.
- **Main Process**: `handleDeepLink` parses the link and sends a `navigate-to` message to the renderer [src/main/deeplinks.ts:11-14]().
- **Renderer Process**: The `/settings/mcp` route detects the `install` search parameter, decodes the Base64 configuration, and opens the installation modal [src/renderer/routes/settings/mcp.tsx:29-44]().

### Connection Testing
The `ConfigModal` includes a `testConnection` function that creates a temporary `MCPServer` instance. It attempts to start the server and fetch its tools to verify configuration validity before allowing the user to save [src/renderer/components/settings/mcp/ConfigModal.tsx:80-113]().

### MCP Status and Menu
The `MCPMenu` component provides a quick-access interface for toggling servers and viewing their status [src/renderer/components/mcp/MCPMenu.tsx:43-115]().
- **Status Tracking**: `useMCPServerStatus` hook subscribes to status updates (idle, starting, running, error) from the `mcpController` [src/renderer/hooks/mcp.ts:9-15]().
- **Toggling**: `useToggleMCPServer` handles the logic for starting/stopping both custom and built-in servers [src/renderer/hooks/mcp.ts:17-65]().

Sources: [src/main/deeplinks.ts:4-14](), [src/renderer/routes/settings/mcp.tsx:17-44](), [src/renderer/components/settings/mcp/ConfigModal.tsx:80-113](), [src/renderer/components/mcp/MCPMenu.tsx:43-115](), [src/renderer/hooks/mcp.ts:9-65]()

---

# Page: Web Search and Browsing

# Web Search and Browsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/renderer/components/message-parts/ToolCallPartUI.tsx](src/renderer/components/message-parts/ToolCallPartUI.tsx)
- [src/renderer/packages/model-calls/toolsets/web-search.ts](src/renderer/packages/model-calls/toolsets/web-search.ts)
- [src/renderer/packages/web-search/base.ts](src/renderer/packages/web-search/base.ts)
- [src/renderer/packages/web-search/bocha.test.ts](src/renderer/packages/web-search/bocha.test.ts)
- [src/renderer/packages/web-search/bocha.ts](src/renderer/packages/web-search/bocha.ts)
- [src/renderer/packages/web-search/chatbox-search.ts](src/renderer/packages/web-search/chatbox-search.ts)
- [src/renderer/packages/web-search/index.ts](src/renderer/packages/web-search/index.ts)
- [src/renderer/packages/web-search/parse-link-consistency.test.ts](src/renderer/packages/web-search/parse-link-consistency.test.ts)
- [src/renderer/packages/web-search/querit.ts](src/renderer/packages/web-search/querit.ts)
- [src/renderer/packages/web-search/tavily.ts](src/renderer/packages/web-search/tavily.ts)
- [src/renderer/routes/settings/web-search.tsx](src/renderer/routes/settings/web-search.tsx)
- [src/shared/defaults.ts](src/shared/defaults.ts)
- [src/shared/types/settings.ts](src/shared/types/settings.ts)

</details>



This document covers Chatbox's web search and browsing capabilities, including multiple search provider integrations, link parsing functionality, and the UI components that render search results. These features enable AI models to access real-time web information and process web content during conversations.

For AI model integration details, see [AI Model Integration](4). For file and media handling, see [File and Media Handling](7.4).

## Overview

Chatbox provides comprehensive web search and browsing capabilities through three main components:

- **Web Search Providers**: Multiple search engines including Chatbox Search (Pro), Bing (Free), Tavily, Bocha, and Querit [src/renderer/packages/web-search/index.ts:25-75]().
- **Tool Execution**: Integration with the AI model's tool-calling capabilities to trigger searches and webpage parsing dynamically [src/renderer/packages/model-calls/toolsets/web-search.ts:19-105]().
- **Result Processing and UI**: Specialized rendering of search results and tool execution states within the chat interface [src/renderer/components/message-parts/ToolCallPartUI.tsx:160-260]().

## Web Search Providers

### Provider Architecture

The system uses a strategy pattern where different search implementations inherit from a base `WebSearch` abstract class [src/renderer/packages/web-search/base.ts:12-47](). The `getSearchProviders` function determines which implementation to instantiate based on the `extension.webSearch.provider` setting [src/renderer/packages/web-search/index.ts:17-78]().

| Provider | Implementation Class | Requirements | Key Features |
| :--- | :--- | :--- | :--- |
| **Chatbox AI** | `ChatboxSearch` | License Key | Pro features, remote API [src/renderer/packages/web-search/chatbox-search.ts:5-39]() |
| **Bing Search** | `BingSearch` | None | Free public search [src/renderer/packages/web-search/bing.ts:12-16]() |
| **Tavily** | `TavilySearch` | API Key | AI-optimized search, `parse_link` support [src/renderer/packages/web-search/tavily.ts:6-84]() |
| **Bocha** | `BochaSearch` | API Key | Optimized for Chinese context [src/renderer/packages/web-search/bocha.ts:25-99]() |
| **Querit** | `QueritSearch` | API Key | Time-range filtering [src/renderer/packages/web-search/querit.ts:13-69]() |

### Data Flow: Search Execution

The `webSearchExecutor` is the primary entry point for executing searches. It utilizes `@epic-web/cachified` to prevent redundant API calls for the same query within a 5-minute window [src/renderer/packages/web-search/index.ts:125-136]().

```mermaid
sequenceDiagram
    participant AI as "Model Tool Call"
    participant Exec as "webSearchExecutor"
    participant Cache as "Cache (Map)"
    participant Providers as "WebSearch Subclasses"
    participant Remote as "External Search APIs"

    AI->>Exec: "execute({ query })"
    Exec->>Cache: "cachified(key)"
    alt Cache Miss
        Exec->>Providers: "_searchRelatedResults(query)"
        loop Each Provider
            Providers->>Remote: "search(query)"
            Remote-->>Providers: "raw response"
        end
        Providers-->>Exec: "SearchResultItem[] (Max 10)"
        Exec->>Cache: "store results (TTL 5m)"
    end
    Exec-->>AI: "{ query, searchResults }"
```
Sources: [src/renderer/packages/web-search/index.ts:80-136](), [src/renderer/packages/web-search/base.ts:12-47]()

## Webpage Browsing (Link Parsing)

Chatbox supports extracting readable content from specific URLs through the `parse_link` tool [src/renderer/packages/model-calls/toolsets/web-search.ts:32-97]().

### Parsing Logic
1. **Chatbox AI Path**: If the provider is set to `build-in`, it uses the `remote.parseUserLinkPro` API. The content is retrieved from a storage blob via `platform.getStoreBlob` [src/renderer/packages/model-calls/toolsets/web-search.ts:52-75]().
2. **Third-Party Path**: Providers like `TavilySearch` implement the `parseLink` method directly using their own extraction endpoints [src/renderer/packages/web-search/tavily.ts:48-84]().
3. **Constraints**: The tool enforces a maximum character limit (default 12,000, max 50,000) to manage context window usage [src/renderer/packages/model-calls/toolsets/web-search.ts:30-47]().

## UI and Result Rendering

Search results and tool execution states are rendered using the `ToolCallPartUI` component [src/renderer/components/message-parts/ToolCallPartUI.tsx:3-23]().

### Component Mapping

```mermaid
graph TD
    subgraph "Code Entity Space"
        M["Message (src/shared/types)"]
        TCUI["ToolCallPartUI (Renderer)"]
        WSG["WebSearchGroupUI"]
        SRC["SearchResultCard"]
        TCP["ToolCallPill"]
    end

    subgraph "Natural Language Space"
        Search["'Searching the web...'"]
        Results["'Web Search Results'"]
        Link["'Clickable URL Card'"]
        Error["'Tool call failed'"]
    end

    M -- "part.type === 'tool_call'" --> TCUI
    TCUI -- "part.toolName === 'web_search'" --> WSG
    WSG -- "Renders Header" --> TCP
    WSG -- "Renders List" --> SRC
    
    TCP -- "Shows" --> Search
    SRC -- "Shows" --> Link
    WSG -- "State: 'result'" --> Results
    TCUI -- "State: 'error'" --> Error
```
Sources: [src/renderer/components/message-parts/ToolCallPartUI.tsx:97-260](), [src/shared/types/index.ts]()

### UI Features
- **Dynamic Icons**: The `toolIconMap` associates `web_search` with `IconWorld` and `parse_link` with `IconExternalLink` [src/renderer/components/message-parts/ToolCallPartUI.tsx:77-93]().
- **Interactive States**: The `ToolCallPill` component displays an `IconLoader` with a spin animation during the `call` state and an `IconCheck` or `IconCircleXFilled` upon completion [src/renderer/components/message-parts/ToolCallPartUI.tsx:103-158]().
- **Safety**: URLs are sanitized via `getSafeExternalHref` before being passed to `window.open` [src/renderer/components/message-parts/ToolCallPartUI.tsx:177-195]().

## Configuration

Settings for web search are located in the `extension.webSearch` block of the global configuration [src/shared/defaults.ts:124-129]().

### Settings Interface
The `RouteComponent` in `src/renderer/routes/settings/web-search.tsx` provides the configuration UI:
- **Provider Selection**: An `AdaptiveSelect` to switch between search engines [src/renderer/routes/settings/web-search.tsx:100-124]().
- **Capability Matrix**: A visual checklist showing whether the selected provider supports "Web Search" and "Read Webpage" (`parse_link`) [src/renderer/routes/settings/web-search.tsx:125-148]().
- **Connectivity Tests**: Individual "Check" buttons for Tavily, Bocha, and Querit that trigger live API requests to validate keys [src/renderer/routes/settings/web-search.tsx:28-94]().

### Default Values
```typescript
extension: {
  webSearch: {
    provider: 'build-in',
    tavilyApiKey: '',
    bochaApiKey: '',
  },
}
```
Sources: [src/shared/defaults.ts:124-129](), [src/renderer/routes/settings/web-search.tsx:16-124]()

---

# Page: File and Media Handling

# File and Media Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/renderer/packages/model-calls/stream-text.ts](src/renderer/packages/model-calls/stream-text.ts)
- [src/renderer/packages/model-calls/toolsets/file.ts](src/renderer/packages/model-calls/toolsets/file.ts)
- [src/renderer/packages/model-calls/toolsets/knowledge-base.ts](src/renderer/packages/model-calls/toolsets/knowledge-base.ts)
- [src/renderer/packages/remote.ts](src/renderer/packages/remote.ts)
- [src/renderer/routes/image-creator/-components/ReferenceImagesPreview.tsx](src/renderer/routes/image-creator/-components/ReferenceImagesPreview.tsx)
- [src/renderer/routes/image-creator/index.tsx](src/renderer/routes/image-creator/index.tsx)
- [src/renderer/stores/imageGenerationActions.ts](src/renderer/stores/imageGenerationActions.ts)
- [src/renderer/stores/session/generation.ts](src/renderer/stores/session/generation.ts)
- [src/renderer/stores/sessionActions.ts](src/renderer/stores/sessionActions.ts)
- [src/shared/file-extensions.ts](src/shared/file-extensions.ts)
- [src/shared/request/request.ts](src/shared/request/request.ts)
- [src/shared/types.ts](src/shared/types.ts)

</details>



This document covers Chatbox's comprehensive file and media handling system, including file uploads, attachments, image processing, OCR, and document management for knowledge bases. This system enables users to attach various types of content to conversations and manage documents within knowledge bases.

## Overview and Architecture

Chatbox implements a comprehensive file and media handling system that spans from user input through processing to storage and display. The system supports:

- **Message Attachments**: Files and images attached to conversation messages.
- **Link Attachments**: Web page parsing and content extraction.
- **Image Processing**: Base64 conversion, resizing, and OCR for non-vision models.
- **Image Generation**: DALL-E and Chatbox AI image creation workflows.
- **Knowledge Base Documents**: Persistent document storage and chunking for RAG.

### High-Level File Handling Architecture

```mermaid
graph TB
    subgraph UserInput["User Input Layer"]
        InputBox["InputBox Component"]
        ImageCreator["ImageCreator Page"]
        DragDrop["useDropzone Handler"]
    end
    
    subgraph Processing["Processing Layer"]
        ImageProc["picUtils.getImageBase64AndResize()"]
        OCR["imageOCR()"]
        StreamText["streamText()"]
        RemoteAPI["remote.uploadFile()"]
    end
    
    subgraph Storage["Storage Layer"]
        StorageKeyGen["StorageKeyGenerator"]
        BlobStorage["storage.setBlob / getBlob()"]
        SQL["libsql/SQLite (KnowledgeBaseFile)"]
    end
    
    subgraph Integration["Session Integration"]
        SubmitMessage["sessionActions.submitNewUserMessage()"]
        ModelCall["model.chat()"]
        KB_Tools["Knowledge Base Toolset"]
    end
    
    InputBox --> ImageProc
    ImageCreator --> RemoteAPI
    
    ImageProc --> StorageKeyGen
    RemoteAPI --> StorageKeyGen
    
    StorageKeyGen --> BlobStorage
    BlobStorage --> SubmitMessage
    
    SubmitMessage --> StreamText
    StreamText --> OCR
    OCR --> ModelCall
    StreamText --> KB_Tools
```

Sources: [src/renderer/packages/model-calls/stream-text.ts:125-137](), [src/renderer/stores/sessionActions.ts:28-35](), [src/shared/types.ts:196-210](), [src/renderer/packages/remote.ts:8-15]()

## Image Handling and OCR Processing

Images in messages receive special processing based on model capabilities.

### OCR Processing Pipeline

When a user uploads an image, it is stored in the blob storage. If the selected model does not support native vision capabilities, Chatbox performs OCR (Optical Character Recognition) to extract text before sending the prompt to the LLM.

```mermaid
graph TD
    subgraph CodeEntities["Code Entity Space"]
        streamText["streamText()"]
        ocrMessages["ocrMessages()"]
        imageOCR["imageOCR()"]
        settingsStore["settingsStore.getState()"]
        ChatboxAIAPIError["ChatboxAIAPIError.fromCodeName()"]
    end

    streamText --> ocrMessages
    ocrMessages --> settingsCheck{"Check ocrModel/licenseKey"}
    settingsCheck -->|None| ChatboxAIAPIError
    settingsCheck -->|Configured| imageOCR
    imageOCR -->|Extract Text| MessageUpdate["Update Message ContentParts"]
```

OCR configuration:
- **OCR Model**: Configurable via `settings.ocrModel`. If missing, the system checks for a `licenseKey` [src/renderer/packages/model-calls/stream-text.ts:93-95]().
- **Fallback**: Defaults to the Chatbox AI built-in model `chatbox-ocr-1` if a license key is present but no specific OCR model is selected [src/renderer/packages/model-calls/stream-text.ts:112-115]().
- **Execution**: The `imageOCR` function is called within the `streamText` pipeline to preprocess messages before the primary model call [src/renderer/packages/model-calls/stream-text.ts:116-120]().

Sources: [src/renderer/packages/model-calls/stream-text.ts:92-120]()

## Supported File Formats

Chatbox categorizes supported files to determine how they should be handled (e.g., inline text vs. tool-based reading).

| Category | Extensions |
| --- | --- |
| **Office** | `.pdf`, `.docx`, `.pptx`, `.xlsx`, `.odt`, `.odp`, `.ods` |
| **Legacy Office** | `.doc`, `.xls`, `.ppt` |
| **Text/Code** | `.txt`, `.md`, `.json`, `.yaml`, `.csv`, `.py`, `.js`, `.ts`, `.cpp`, `.rs`, etc. |
| **E-Books** | `.epub` |

Sources: [src/shared/file-extensions.ts:1-106]()

### Unsupported Types
The system explicitly identifies unsupported patterns (e.g., `.exe`, `.mp3`, `.zip`) to provide user feedback via `getUnsupportedFileType` [src/shared/file-extensions.ts:123-166]().

## AI Toolsets for Large Files

For files exceeding the inline limit defined by `MAX_INLINE_FILE_LINES`, Chatbox provides models with specialized tools to read and search content dynamically.

### File Toolset
The `file.ts` toolset allows models to interact with large attachments:
- **`read_file`**: Reads content with line numbers. It supports `lineOffset` and `maxLines` (default 200) to paginate through large files [src/renderer/packages/model-calls/toolsets/file.ts:52-70]().
- **`search_file_content`**: Performs pattern matching within a file, returning matching lines with optional context (`beforeContextLines`/`afterContextLines`) [src/renderer/packages/model-calls/toolsets/file.ts:95-120]().

Sources: [src/renderer/packages/model-calls/toolsets/file.ts:29-50](), [src/renderer/packages/model-calls/toolsets/file.ts:163-169]()

### Knowledge Base Toolset
When a session uses a Knowledge Base, the model is injected with a specific toolset:
- **`query_knowledge_base`**: Executes a semantic search via the `knowledgeBaseController` [src/renderer/packages/model-calls/toolsets/knowledge-base.ts:5-23]().
- **`read_file_chunks`**: Retrieves specific text chunks by `fileId` and `chunkIndex` [src/renderer/packages/model-calls/toolsets/knowledge-base.ts:41-62]().
- **`get_files_meta`**: Returns metadata like filename and total chunk count for specific file IDs [src/renderer/packages/model-calls/toolsets/knowledge-base.ts:25-39]().

Sources: [src/renderer/packages/model-calls/toolsets/knowledge-base.ts:113-123]()

## Image Generation and Media Creation

The `ImageCreator` route and `imageGenerationActions` handle the creation of new media.

### Generation Workflow
1. **Request**: User provides a prompt and optional `referenceImages` [src/renderer/stores/imageGenerationActions.ts:39-47]().
2. **Reference Processing**: Reference images are converted from storage keys to base64 data URLs using `dependencies.storage.getImage` [src/renderer/stores/imageGenerationActions.ts:104-117]().
3. **Submission**: The task is submitted via `submitImageGeneration` to the remote API [src/renderer/stores/imageGenerationActions.ts:127-138]().
4. **Polling**: The system polls for completion using `pollTaskUntilComplete`, updating the UI state as images become available [src/renderer/stores/imageGenerationActions.ts:150-164]().

Sources: [src/renderer/stores/imageGenerationActions.ts:53-86](), [src/renderer/routes/image-creator/index.tsx:27-48]()

## Data Structures

### Knowledge Base Files
Stored in the database with the following schema:
- `kb_id`: ID of the parent knowledge base.
- `file_path`: Path to the physical file or storage key.
- `chunk_count`: Number of semantic chunks generated.
- `status`: Current processing state (e.g., 'done', 'error').

Sources: [src/shared/types.ts:196-210]()

### Message Content Parts
Files and images are represented within a message as `ContentParts`:
- `text`: Plain text content.
- `image-url`: Direct link or base64.
- `tool-call`: Results from file or knowledge base tool executions.

Sources: [src/shared/types.ts:31-38](), [src/renderer/packages/model-calls/stream-text.ts:62-70]()

---

# Page: AI Copilots System

# AI Copilots System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/renderer/components/settings/mcp/ServerRegistrySpotlight.tsx](src/renderer/components/settings/mcp/ServerRegistrySpotlight.tsx)
- [src/renderer/hooks/useCopilots.ts](src/renderer/hooks/useCopilots.ts)
- [src/renderer/routes/copilots/-components/CopilotDetailModal.tsx](src/renderer/routes/copilots/-components/CopilotDetailModal.tsx)
- [src/renderer/routes/copilots/-components/CopilotItem.tsx](src/renderer/routes/copilots/-components/CopilotItem.tsx)
- [src/renderer/routes/copilots/-components/ExpandableSearch.tsx](src/renderer/routes/copilots/-components/ExpandableSearch.tsx)
- [src/renderer/routes/copilots/my.tsx](src/renderer/routes/copilots/my.tsx)
- [src/renderer/routes/copilots/search.tsx](src/renderer/routes/copilots/search.tsx)
- [src/renderer/static/globals.css](src/renderer/static/globals.css)

</details>



## Purpose and Scope

The AI Copilots system enables users to create, manage, and use custom AI personas with predefined prompts and settings. A copilot is a reusable AI persona configuration consisting of a name, avatar, and system prompt that is applied when starting new conversations to provide specific behavior or expertise.

This document covers the copilot data model, storage mechanisms, management interface, and integration with the session system.

---

## System Architecture Overview

The Copilots system bridges local user-defined personas with a remote registry of featured personas.

Title: Copilot System Architecture
```mermaid
graph TB
    subgraph "User Interface Layer"
        CopilotsSearch["CopilotSearch Component<br/>/copilots/search.tsx"]
        MyCopilotsUI["MyCopilots Component<br/>/copilots/my.tsx"]
        CopilotDetailModal["CopilotDetailModal"]
        CopilotItem["CopilotItem Component"]
        ExpandableSearch["ExpandableSearch"]
    end
    
    subgraph "State Management & Hooks"
        useMyCopilots["useMyCopilots Hook<br/>(Jotai + Storage)"]
        useRemoteCopilots["useRemoteCopilotsByCursor<br/>(React Query)"]
        useRemoteTags["useRemoteCopilotTags"]
    end
    
    subgraph "Data Layer"
        LocalStorage["Local Storage<br/>StorageKey.MyCopilots"]
        RemoteAPI["remote.listCopilotsByCursor<br/>Remote Service"]
        RemoteTagsAPI["remote.listCopilotTags"]
    end
    
    subgraph "Navigation & Session"
        Navigate["useNavigate()"]
        IndexRoute["Index Route (/)"]
    end
    
    CopilotsSearch --> useMyCopilots
    CopilotsSearch --> useRemoteCopilots
    ExpandableSearch --> CopilotsSearch
    
    CopilotItem --> CopilotDetailModal
    CopilotItem --> useMyCopilots
    
    useMyCopilots --> LocalStorage
    useRemoteCopilots --> RemoteAPI
    useRemoteTags --> RemoteTagsAPI
    
    CopilotItem -- "handleUse" --> Navigate
    Navigate -- "search params" --> IndexRoute
```

**Purpose**: This diagram shows the high-level architecture of the Copilots system, illustrating the separation between local state management (Jotai), remote data fetching (React Query), and the navigation flow into active sessions.

**Sources**: [src/renderer/hooks/useCopilots.ts:10-100](), [src/renderer/routes/copilots/-components/CopilotItem.tsx:28-34](), [src/renderer/routes/copilots/search.tsx:21-47]()

---

## Data Model

### CopilotDetail Type

The `CopilotDetail` type (imported from `@shared/types`) defines the structure of a copilot configuration.

| Field | Type | Description |
|-------|------|-------------|
| `id` | `string` | Unique identifier (UUID) |
| `name` | `string` | Display name of the copilot |
| `prompt` | `string` | System prompt/instructions injected as a 'system' role message |
| `description` | `string` | Short description shown in search results |
| `avatar` | `ImageSource` | Discriminated union of `storage-key` or `url` types [src/renderer/routes/copilots/-components/CopilotDetailModal.tsx:3-3]() |
| `picUrl` | `string` | Legacy field for avatar URL [src/renderer/routes/copilots/-components/CopilotItem.tsx:26-26]() |
| `starred` | `boolean` | Whether the copilot is pinned to the top of the user's list |
| `tags` | `string[]` | Categorization tags for filtering [src/renderer/routes/copilots/-components/CopilotItem.tsx:193-194]() |
| `createdAt` | `number` | Timestamp of creation [src/renderer/hooks/useCopilots.ts:38-38]() |

**Sources**: [src/renderer/hooks/useCopilots.ts:1-1](), [src/renderer/routes/copilots/-components/CopilotItem.tsx:26-26]()

---

## Copilot Storage and Management

### Local Copilots Management

The `useMyCopilots()` hook manages user-created and saved copilots using `atomWithStorage` for persistence to `StorageKey.MyCopilots`.

- **`addOrUpdate(target: CopilotDetail)`**: Handles both creation and updates. If the ID exists, it merges changes and updates `updatedAt`. If not, it prepends the new copilot with `createdAt` [src/renderer/hooks/useCopilots.ts:20-44]().
- **`remove(id: string)`**: Filters out the copilot by ID from the local atom [src/renderer/hooks/useCopilots.ts:46-51]().
- **Sorting**: The hook automatically sorts copilots so that `starred` items appear first [src/renderer/hooks/useCopilots.ts:16-18]().

### Remote Copilots

Remote copilots are fetched from the Chatbox service using `useRemoteCopilotsByCursor`. This implementation supports:
- **Infinite Querying**: Uses `useInfiniteQuery` with `pageParam` and `getNextPageParam` to handle cursor-based pagination [src/renderer/hooks/useCopilots.ts:82-89]().
- **Filtering**: Supports searching by term and filtering by specific tags [src/renderer/hooks/useCopilots.ts:72-80]().
- **Localization**: Queries are sensitive to the user's current language setting via `useLanguage()` [src/renderer/hooks/useCopilots.ts:79-84]().

**Sources**: [src/renderer/hooks/useCopilots.ts:10-100](), [src/storage/index.ts]()

---

## Copilot Operations

Title: Copilot CRUD and Interaction Flow
```mermaid
sequenceDiagram
    participant User
    participant CopilotItem
    participant NiceModal
    participant useMyCopilots
    participant RemoteAPI
    
    User->>CopilotItem: Click "Edit" in ActionMenu
    CopilotItem->>NiceModal: show('copilot-settings', {copilot, mode: 'edit'})
    User->>NiceModal: Update Prompt/Name
    User->>NiceModal: Click Save
    NiceModal->>useMyCopilots: addOrUpdate(updatedCopilot)
    useMyCopilots-->>User: UI Updates via Jotai Atom
    
    User->>CopilotItem: Click "Use"
    CopilotItem->>RemoteAPI: recordCopilotUsage({id, action: 'use_copilot'})
    CopilotItem->>User: navigate({to: '/', search: {copilot: JSON}})
```

**Purpose**: This sequence diagram shows the flow for updating a local copilot and the redirection logic when a user selects a copilot to start a session.

**Sources**: [src/renderer/routes/copilots/-components/CopilotItem.tsx:28-34](), [src/renderer/routes/copilots/-components/CopilotItem.tsx:111-121](), [src/renderer/hooks/useCopilots.ts:20-44]()

---

## UI Components

### CopilotItem Component

The `CopilotItem` is the primary display unit for copilots. It handles:
- **Rendering**: Displays the avatar (using `ImageInStorage` for local assets), name (with search term highlighting), and description [src/renderer/routes/copilots/-components/CopilotItem.tsx:61-100]().
- **Actions**: Provides a context menu for local copilots to Edit, Star/Unstar, or Delete [src/renderer/routes/copilots/-components/CopilotItem.tsx:104-159]().
- **Navigation**: Clicking "Use" (`handleUse`) serializes the copilot detail into the URL search parameters to initialize the session state on the home page [src/renderer/routes/copilots/-components/CopilotItem.tsx:28-34]().

### CopilotDetailModal Component

A comprehensive view of a copilot, used for both local and remote personas.
- **Screenshot Gallery**: Uses `react-photoswipe-gallery` to display screenshots associated with the copilot [src/renderer/routes/copilots/-components/CopilotDetailModal.tsx:8-8]().
- **Blob Handling**: Uses `useFetchBlob` to retrieve image data for screenshots stored via `storage-key` [src/renderer/routes/copilots/-components/CopilotDetailModal.tsx:57-69]().
- **Metadata**: Displays creation/publication dates and categorized tags [src/renderer/routes/copilots/-components/CopilotDetailModal.tsx:156-177]().

### ExpandableSearch Component

Used in the copilots directory to filter personas. It features:
- **Focus Management**: Automatically focuses the input when expanded via `useEffect` and `inputRef` [src/renderer/routes/copilots/-components/ExpandableSearch.tsx:19-23]().
- **Responsive Width**: Adjusts width based on `isSmallScreen` hook [src/renderer/routes/copilots/-components/ExpandableSearch.tsx:66-66]().
- **Interaction**: Supports clearing and searching via keyboard (Enter) or icon click [src/renderer/routes/copilots/-components/ExpandableSearch.tsx:29-50]().

**Sources**: [src/renderer/routes/copilots/-components/CopilotItem.tsx:21-200](), [src/renderer/routes/copilots/-components/CopilotDetailModal.tsx:90-210](), [src/renderer/routes/copilots/-components/ExpandableSearch.tsx:12-122]()

---

## Search and Filtering Logic

The search functionality is split between local filtering and remote querying in `CopilotSearch`:

1.  **Local Filtering**: Filters `myCopilots` by checking if the `normalizedTerm` exists in the name, prompt, or description [src/renderer/routes/copilots/search.tsx:29-36]().
2.  **Remote Querying**: Passes the `normalizedTerm` to the `useRemoteCopilotsByCursor` hook to fetch matching personas from the server [src/renderer/routes/copilots/search.tsx:44-47]().
3.  **Display**: Results are organized into "My Created & Added Copilots" and "Chatbox Featured" sections [src/renderer/routes/copilots/search.tsx:51-66]().

**Sources**: [src/renderer/routes/copilots/search.tsx:21-110]()

---

## Key Files Reference

| File | Purpose |
|------|---------|
| [src/renderer/hooks/useCopilots.ts]() | Core logic for local CRUD (Jotai) and remote infinite fetching (React Query) |
| [src/renderer/routes/copilots/search.tsx]() | Main search route; aggregates local and remote results |
| [src/renderer/routes/copilots/my.tsx]() | View for user-owned and starred copilots |
| [src/renderer/routes/copilots/-components/CopilotItem.tsx]() | Card component for displaying and interacting with a copilot |
| [src/renderer/routes/copilots/-components/CopilotDetailModal.tsx]() | Modal for viewing detailed copilot info, prompts, and screenshots |
| [src/renderer/routes/copilots/-components/ExpandableSearch.tsx]() | Reusable animated search input for the copilot directory |

---

# Page: Team Collaboration and Sharing

# Team Collaboration and Sharing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [team-sharing/Caddyfile](team-sharing/Caddyfile)
- [team-sharing/Dockerfile](team-sharing/Dockerfile)
- [team-sharing/README-CN.md](team-sharing/README-CN.md)
- [team-sharing/README.md](team-sharing/README.md)
- [team-sharing/demo_http.png](team-sharing/demo_http.png)
- [team-sharing/demo_https.png](team-sharing/demo_https.png)
- [team-sharing/main.sh](team-sharing/main.sh)

</details>



## Purpose and Scope

This document describes the Chatbox Team Sharing feature, which enables multiple team members to share a single OpenAI API key without exposing the key to individual users. The system uses a proxy server deployed via Docker that securely manages API credentials while allowing team-wide access to AI model providers.

For information about general AI provider configuration, see 4.3 Model Configuration and Settings. For details on the client-side settings interface, see 5.2 Settings and Configuration UI.

## Overview

The Team Sharing system provides a centralized proxy server that:
- Stores the organization's OpenAI API key securely on a server [team-sharing/README.md:5]().
- Accepts requests from team members' Chatbox clients without requiring them to have the API key locally [team-sharing/README.md:75]().
- Forwards requests to the OpenAI API with the stored key injected into the request headers [team-sharing/Caddyfile:4]().
- Returns responses (including streaming) back to the clients [team-sharing/README.md:75]().
- Supports both HTTP and HTTPS (recommended) deployment modes with automatic SSL management via Caddy [team-sharing/README.md:43-47]().

This architecture prevents API key exposure to individual team members while enabling shared resource usage across the organization [team-sharing/README.md:5-7]().

**Sources:** [team-sharing/README.md:1-7](), [README.md:153-161]()

## System Architecture

The following diagram illustrates how the Team Sharing proxy server fits into the Chatbox ecosystem, bridging the local client configuration to the remote provider.

### Architecture Overview
```mermaid
graph TB
    subgraph "Team_Members_Client_Space"
        Client1["Chatbox Client 1"]
        Client2["Chatbox Client 2"]
    end
    
    subgraph "Team_Sharing_Server_Entity_Space"
        DockerContainer["bensdocker/chatbox-team<br/>Docker Container"]
        Caddyfile["/etc/caddy/Caddyfile<br/>Configuration"]
        MainSh["/usr/src/www/main.sh<br/>Entrypoint Script"]
        CaddySrv["Caddy 2.4.6<br/>Reverse Proxy Engine"]
    end
    
    subgraph "External_API_Space"
        OpenAI["api.openai.com"]
    end
    
    Client1 -->|"API Host: http/https URL"| CaddySrv
    Client2 -->|"API Host: http/https URL"| CaddySrv
    
    MainSh -->|"sed replacement"| Caddyfile
    Caddyfile -->|"Configures"| CaddySrv
    
    CaddySrv -->|"Injects Authorization: Bearer KEY"| OpenAI
    OpenAI -->> CaddySrv
    CaddySrv -->> Client1
```

**Sources:** [team-sharing/Dockerfile:1-8](), [team-sharing/Caddyfile:1-6](), [team-sharing/main.sh:1-15](), [team-sharing/README.md:5-7]()

## Implementation Details

The sharing server is built on top of the Caddy web server, chosen for its automatic HTTPS capabilities and simple reverse proxy configuration [team-sharing/Dockerfile:1]().

### Proxy Configuration (Caddyfile)
The core logic resides in the `Caddyfile`, which defines how requests are handled:
- It defines a `<HOST>` block for the incoming domain or IP [team-sharing/Caddyfile:1]().
- It uses `reverse_proxy` to target `https://api.openai.com` [team-sharing/Caddyfile:2]().
- It forces the upstream `Host` header to match the provider's hostport [team-sharing/Caddyfile:3]().
- It injects the `Authorization` header using a `<KEY>` placeholder [team-sharing/Caddyfile:4]().

### Entrypoint Script (main.sh)
The `main.sh` script acts as the bridge between Docker environment variables and the Caddy configuration:
- It defaults the `HOST` to `:80` if the `$HOST` environment variable is empty [team-sharing/main.sh:3-6]().
- It uses `sed` to replace the `<HOST>` and `<KEY>` placeholders in the `Caddyfile` with actual values from environment variables [team-sharing/main.sh:8-12]().
- It starts the Caddy process using the modified configuration with the `caddyfile` adapter [team-sharing/main.sh:15]().

**Sources:** [team-sharing/Caddyfile:1-6](), [team-sharing/main.sh:1-15](), [team-sharing/Dockerfile:1-9]()

## Request Flow and Data Transformation

The following diagram shows how a client request is transformed into an authorized provider request.

### Logic to Code Entity Mapping
```mermaid
sequenceDiagram
    participant Client as "Chatbox Client (Settings: API Host)"
    participant Caddy as "Caddy Server (main.sh / Caddyfile)"
    participant OpenAI as "api.openai.com"
    
    Note over Client: User leaves API Key empty
    Client->>Caddy: POST /v1/chat/completions
    Note over Caddy: Match HOST in Caddyfile:1
    Note over Caddy: Inject Header (Caddyfile:4)
    Caddy->>OpenAI: POST /v1/chat/completions (Auth: Bearer <KEY>)
    OpenAI-->>Caddy: HTTP 200 (Stream)
    Caddy-->>Client: Proxy Stream to User
```

**Sources:** [team-sharing/Caddyfile:1-6](), [team-sharing/main.sh:1-15](), [team-sharing/README.md:75-76]()

## Deployment

### Prerequisites
- A cloud server (AWS, GCP, Digital Ocean, etc.) [team-sharing/README.md:11]().
- Server network must be able to access `openai.com` [team-sharing/README.md:11]().
- Docker installed on the host machine [team-sharing/README.md:13-20]().

### Deployment Modes

| Mode | Command Snippet | Use Case |
| :--- | :--- | :--- |
| **HTTP** | `docker run -e KEY=sk-xxx ...` | Internal testing or VPN-protected environments [team-sharing/README.md:28-32](). |
| **HTTPS** | `docker run -e HOST=proxy.domain.com -e KEY=sk-xxx ...` | **Recommended.** Public internet use with encrypted traffic [team-sharing/README.md:53-58](). |

The deployment utilizes volumes for Caddy configuration and data persistence: `-v ./caddy_config:/config -v ./caddy_data:/data` [team-sharing/README.md:29]().

**Sources:** [team-sharing/README.md:22-68]()

## Client Configuration

To use the shared server, team members must configure their Chatbox client as follows:

1. **API Host**: Set this to your proxy address (e.g., `https://proxy.chatbox.run` or `http://<IP>:80`) [team-sharing/README.md:72-75]().
2. **API Key**: **Leave this field empty.** The proxy server will automatically inject the key via the `Authorization` header [team-sharing/README.md:75-77](), [team-sharing/Caddyfile:4]().

**Sources:** [team-sharing/README.md:70-80](), [team-sharing/demo_http.png:1](), [team-sharing/demo_https.png:1]()

## Security and Privacy

### Encryption
When using the HTTPS deployment mode (`HOST` variable set), Caddy automatically handles SSL certificate acquisition and renewal. This ensures that conversation data is encrypted in transit between the team member's client and the proxy server [team-sharing/README.md:45-47]().

### Credential Safety
- **No Client-Side Storage**: The API key is never sent to or stored on the team members' devices.
- **Environment Isolation**: The key is passed to the Docker container as an environment variable (`-e KEY=...`), keeping it out of the application code and version control [team-sharing/main.sh:11]().
- **Header Injection**: The key is injected server-side by Caddy before the request is forwarded to OpenAI [team-sharing/Caddyfile:4]().

**Sources:** [team-sharing/README.md:5-7](), [team-sharing/README.md:45-47](), [team-sharing/main.sh:11-12](), [team-sharing/Caddyfile:4]()

---

# Page: Image Generation

# Image Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/renderer/components/ImageModelSelect.tsx](src/renderer/components/ImageModelSelect.tsx)
- [src/renderer/packages/remote.ts](src/renderer/packages/remote.ts)
- [src/renderer/routes/image-creator/-components/ReferenceImagesPreview.tsx](src/renderer/routes/image-creator/-components/ReferenceImagesPreview.tsx)
- [src/renderer/routes/image-creator/-components/constants.ts](src/renderer/routes/image-creator/-components/constants.ts)
- [src/renderer/routes/image-creator/index.tsx](src/renderer/routes/image-creator/index.tsx)
- [src/renderer/stores/imageGenerationActions.test.ts](src/renderer/stores/imageGenerationActions.test.ts)
- [src/renderer/stores/imageGenerationActions.ts](src/renderer/stores/imageGenerationActions.ts)
- [src/shared/providers/definitions/gemini.ts](src/shared/providers/definitions/gemini.ts)
- [src/shared/providers/definitions/models/custom-gemini.ts](src/shared/providers/definitions/models/custom-gemini.ts)
- [src/shared/providers/definitions/models/gemini.ts](src/shared/providers/definitions/models/gemini.ts)
- [src/shared/request/request.ts](src/shared/request/request.ts)

</details>



This document describes the image generation capabilities within Chatbox, including the dedicated Image Creator interface, the underlying generation workflows for different providers, and the technical implementation of image tasks.

---

## Overview

Chatbox supports AI-powered image generation through a specialized interface called the **Image Creator**. Unlike standard chat sessions, the Image Creator is optimized for prompt engineering, reference image management, and aspect ratio control. It supports multiple backends including OpenAI (DALL-E-3), Google Gemini, and the built-in Chatbox AI service.

**Key Technical Capabilities:**
- **Asynchronous Generation**: Support for long-running tasks via polling (Chatbox AI).
- **Direct Generation**: Synchronous generation for providers like OpenAI and Gemini.
- **Reference Images**: Support for "Image-to-Image" workflows using up to 14 reference images.
- **Flexible Ratios**: Model-specific aspect ratio options (e.g., 1:1, 16:9, 21:9).
- **History Management**: Persistent storage of generation parameters and results.

Sources: [src/renderer/routes/image-creator/index.tsx:36-45](), [src/renderer/routes/image-creator/-components/constants.ts:1-20]()

---

## Supported Providers and Models

The application filters available models to ensure only those with image generation capabilities are presented in the Image Creator UI.

### Provider Support Matrix

| Provider | Implementation Class | Supported Models | Aspect Ratios |
|----------|----------------------|------------------|---------------|
| **Chatbox AI** | Remote API Service | DALL-E-3, Gemini-based models | auto, 1:1, 3:2, 2:3, etc. |
| **OpenAI** | `OpenAI` | `gpt-image-1`, `gpt-image-1.5` | auto, 1:1, 3:2, 2:3 |
| **Gemini** | `Gemini` / `CustomGemini` | `gemini-2.5-flash-image`, `gemini-3.1-flash-image` | Wide range (up to 21:9) |

**Model Selection Logic:**
The `ImageModelSelect` component filters the global provider list using whitelists like `CHATBOXAI_IMAGE_MODEL_IDS` and `GEMINI_IMAGE_MODEL_IDS` to populate the selection dropdown. It maps model IDs to human-readable names using `IMAGE_MODEL_FALLBACK_NAMES`.

Sources: [src/renderer/components/ImageModelSelect.tsx:12-42](), [src/renderer/routes/image-creator/-components/constants.ts:38-59]()

---

## Image Generation Workflows

Chatbox employs two distinct data flows for generating images: **Async Path** (for Chatbox AI) and **Direct Path** (for standard providers).

### 1. Async Path (Chatbox AI)
Used when the provider is `ModelProviderEnum.ChatboxAI`. It involves submitting a task and polling for completion via the `remote.ts` package.

**Diagram: Async Generation Flow**
```mermaid
sequenceDiagram
    participant UI as "ImageCreatorPage [src/renderer/routes/image-creator/index.tsx]"
    participant Actions as "imageGenerationActions [src/renderer/stores/imageGenerationActions.ts]"
    participant Remote as "remote.ts [src/renderer/packages/remote.ts]"
    participant API as "Chatbox AI API [https://api.chatboxai.app]"

    UI->>Actions: "createAndGenerate(params)"
    Actions->>Remote: "submitImageGeneration(params, licenseKey)"
    Remote->>API: "POST /api/image/submit"
    API-->>Remote: "{ task_id, status: 'pending' }"
    
    loop "Polling"
        Actions->>Remote: "pollTaskUntilComplete(task_id)"
        Remote->>API: "GET /api/image/poll/{task_id}"
        API-->>Remote: "{ items: [{status: 'completed', image_url: '...'}] }"
        Remote-->>Actions: "onPoll(response)"
        Actions->>UI: "updateRecord (Progressive UI update)"
    end
    
    Actions->>UI: "Final status: 'done'"
```
Sources: [src/renderer/stores/imageGenerationActions.ts:88-164](), [src/renderer/packages/remote.ts:250-280]()

### 2. Direct Path (OpenAI / Gemini)
Used for providers where the image is returned directly in the chat/paint completion response.

**Implementation in Gemini:**
The `Gemini` and `CustomGemini` classes implement a `paint` method that uses the AI SDK to generate images. It sets `responseModalities: ['TEXT', 'IMAGE']` in the provider options and iterates through `result.files` to extract base64 image data.

Sources: [src/shared/providers/definitions/models/gemini.ts:100-150](), [src/shared/providers/definitions/models/custom-gemini.ts:106-150]()

---

## Data Structures and Storage

Image generation data is managed via the `imageGenerationStore` and persisted in the local database.

### The ImageGeneration Record
The `ImageGeneration` type (defined in `@shared/types`) tracks the lifecycle of a single request:
- `id`: Unique identifier for the generation task.
- `prompt`: The text description used.
- `status`: `pending`, `generating`, `done`, or `error`.
- `generatedImages`: Array of resulting image URLs or base64 strings.
- `referenceImages`: Array of storage keys or URLs for input images.
- `aspectRatio`: The requested dimensions.

### Reference Image Handling
Reference images are stored locally. Before being sent to the API, they are retrieved from storage via `dependencies.storage.getImage(keyOrUrl)` and converted to base64 data URLs.

**Diagram: Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        P["User Prompt"]
        Ref["Visual Reference"]
    end

    subgraph "Code Entity Space"
        IGS["imageGenerationStore [src/renderer/stores/imageGenerationStore.ts]"]
        REC["ImageGeneration Record [src/shared/types/index.ts]"]
        ACT["imageGenerationActions.ts [src/renderer/stores/imageGenerationActions.ts]"]
        STORE["StoreStorage.getImage(key) [src/renderer/storage/StoreStorage.ts]"]
    end

    P --> ACT
    Ref --> ACT
    ACT --> REC
    REC --> IGS
    ACT -.->|Fetch Base64| STORE
```
Sources: [src/renderer/stores/imageGenerationActions.ts:53-86](), [src/renderer/stores/imageGenerationActions.ts:107-117](), [src/renderer/stores/imageGenerationActions.test.ts:105-129]()

---

## UI Components

### Image Creator Page
The main route `src/renderer/routes/image-creator/index.tsx` orchestrates the generation UI using Mantine components and TanStack Router.

- **InputToolbar**: Contains `ImageModelSelect`, ratio selection, and the upload trigger.
- **ReferenceImagesPreview**: Manages the list of images used as visual prompts. It enforces `MAX_REFERENCE_IMAGES = 14`.
- **GeneratedImagesGallery**: Displays the results of the current and historical generations.
- **HistoryPanel**: Allows users to browse previous generation tasks stored in `imageGenerationStore`.

Sources: [src/renderer/routes/image-creator/index.tsx:90-177](), [src/renderer/routes/image-creator/-components/ReferenceImagesPreview.tsx:13-41](), [src/renderer/routes/image-creator/-components/constants.ts:1-3]()

### Model and Ratio Selection
The UI dynamically adjusts options based on the selected model via `getRatioOptionsForModel(modelId)`.

| Model Family | Ratio Options |
|--------------|---------------|
| **GPT** | auto, 1:1, 3:2, 2:3 |
| **Gemini** | auto, 1:1, 3:2, 2:3, 4:3, 3:4, 4:5, 5:4, 16:9, 9:16, 21:9 |

Sources: [src/renderer/routes/image-creator/-components/constants.ts:32-59]()

---

## Error Handling and Cancellation

- **AbortController**: Every generation task (especially polling) is associated with a `currentAbortController`. If a user cancels the generation, `currentAbortController.abort()` is called.
- **Status Updates**: The UI uses the `status` field in the `ImageGeneration` record to show `LoadingShimmer` or `ImageGenerationErrorTips`.
- **Retry Logic**: The `retryGeneration` action in `imageGenerationActions.ts` allows re-submitting a failed task using the same parameters.
- **License Requirement**: Generation via Chatbox AI requires a valid license key, retrieved from `settingsStore`.

Sources: [src/renderer/stores/imageGenerationActions.ts:25-32](), [src/renderer/stores/imageGenerationActions.ts:192-205](), [src/renderer/stores/imageGenerationActions.ts:27-33]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.erb/scripts/check-native-dep.cjs](.erb/scripts/check-native-dep.cjs)
- [.erb/scripts/check-native-dep.js](.erb/scripts/check-native-dep.js)
- [.erb/scripts/electron-rebuild.cjs](.erb/scripts/electron-rebuild.cjs)
- [.erb/scripts/link-modules.cjs](.erb/scripts/link-modules.cjs)
- [.erb/scripts/postinstall.cjs](.erb/scripts/postinstall.cjs)
- [.npmrc](.npmrc)
- [README.md](README.md)
- [package.json](package.json)
- [patches/libsql@0.5.22.patch](patches/libsql@0.5.22.patch)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [team-sharing/README-CN.md](team-sharing/README-CN.md)
- [team-sharing/README.md](team-sharing/README.md)

</details>



This document provides a comprehensive guide for developers who want to contribute to or extend Chatbox. It covers setting up the development environment, understanding the project structure, build processes, and development workflows.

For platform-specific architecture details, see [Cross-Platform Abstractions](#3.6). For information about implementing new AI providers, see [Provider Implementation System](#4.2). For translation contributions, see [Internationalization for Developers](#8.5).

---

## Prerequisites and System Requirements

Chatbox requires specific Node.js and pnpm versions to build and run correctly. The project uses `pnpm` as the primary package manager.

| Requirement | Version Range | Notes |
|-------------|---------------|-------|
| Node.js | `>=20.0.0 <23.0.0` | Enforced by `engine-strict` [package.json:6-8]() |
| pnpm | `>=10.17.0` | Enforced by `engine-strict` [package.json:7-8]() |
| Git | Latest stable | For version control |

The project uses `engine-strict=true` [.npmrc:10]() to enforce these version requirements. Using versions outside this range will cause installation failures.

**Platform-specific requirements:**
- **Desktop development**: Windows 10+, macOS 11+, or Ubuntu 20.04+ [README.md:83-88]()
- **Web development**: Standard web browser for testing
- **Mobile development**: 
  - iOS: macOS with Xcode installed
  - Android: Android Studio with SDK tools

Sources: [README.md:83-88](), [package.json:5-8](), [.npmrc:10]()

---

## Quick Start for Contributors

### Initial Setup

```bash
# 1. Clone the repository
git clone https://github.com/chatboxai/chatbox.git
cd chatbox

# 2. Install dependencies
pnpm install

# 3. Start development server
pnpm run dev
```

The development server will start with:
- Main process: Electron with hot reload via `electron-vite` [package.json:35]()
- Renderer process: Vite dev server
- Preload script: Auto-rebuilding on changes

**First-time setup notes:**
- The `postinstall` script runs automatically after `pnpm install` [.erb/scripts/postinstall.cjs:1-28]()
- It checks native dependencies to ensure they are correctly placed in `./release/app` [.erb/scripts/check-native-dep.cjs:137-141]()
- This process ensures compatibility with Electron's architecture.

Sources: [package.json:31-35](), [.erb/scripts/postinstall.cjs:1-28](), [.erb/scripts/check-native-dep.cjs:137-141]()

---

## Development Workflow Diagram

### From Command Line to Running App
This diagram maps developer commands to the underlying scripts and tools that execute the build and run logic.

```mermaid
graph TB
    subgraph "Developer Commands"
        DevCmd["pnpm run dev"]
        BuildCmd["pnpm run build"]
        PackCmd["pnpm run package"]
        TestCmd["pnpm run test"]
    end

    subgraph "Execution Logic (package.json)"
        ViteDev["electron-vite dev"]
        ViteBuild["electron-vite build"]
        Builder["electron-builder build"]
        Vitest["vitest run"]
    end

    subgraph "System Entities"
        MainProc["out/main/main.js"]
        Renderer["out/renderer/"]
        AppRelease["release/app/"]
    end

    DevCmd --> ViteDev
    ViteDev --> MainProc
    ViteDev --> Renderer

    BuildCmd --> ViteBuild
    ViteBuild --> MainProc
    ViteBuild --> Renderer

    PackCmd --> Builder
    Builder --> AppRelease

    TestCmd --> Vitest
```
Sources: [package.json:11-40]()

---

## Project Structure Overview

### High-Level Directory Organization

```
chatbox/
├── src/
│   ├── main/              # Electron main process (Node.js)
│   ├── renderer/          # React application (Vite/Browser)
│   └── shared/            # Shared types and utilities
├── .erb/                  # Electron React Boilerplate scripts
│   └── scripts/           # Native dependency & postinstall scripts
├── ios/                   # iOS/Capacitor mobile app
├── android/               # Android/Capacitor mobile app
├── team-sharing/          # Team sharing server (Docker/Caddy)
├── release/               # Build output directory
│   └── app/               # Native dependencies & packaged app root
└── out/                   # Compiled files from electron-vite
```

### Source Code Organization

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `src/main/` | Electron main process | Entry point: `main.ts` [package.json:11]() |
| `src/renderer/` | React renderer process | Components, pages, stores |
| `src/shared/` | Cross-process code | Type definitions, constants |
| `release/app/` | Production app root | Packaged app structure [pnpm-workspace.yaml:3]() |
| `team-sharing/` | Team proxy server | Docker/Caddy setup [team-sharing/README.md:28-32]() |

Sources: [package.json:11](), [pnpm-workspace.yaml:1-3](), [team-sharing/README.md:28-32]()

---

## Build System Architecture

The build system uses `electron-vite` for fast compilation and `electron-builder` for packaging.

```mermaid
graph TB
    subgraph "Source Space"
        S_Main["src/main/"]
        S_Ren["src/renderer/"]
        S_Pre["src/preload/"]
    end

    subgraph "Build Engine (electron-vite)"
        B_Main["build:main"]
        B_Ren["build:renderer"]
        B_Pre["build:preload"]
    end

    subgraph "Output Space (out/)"
        O_Main["out/main/main.js"]
        O_Ren["out/renderer/index.html"]
        O_Pre["out/preload/index.js"]
    end

    subgraph "Packaging (electron-builder)"
        P_Win["--win"]
        P_Mac["--mac"]
        P_Lin["--linux"]
    end

    S_Main --> B_Main --> O_Main
    S_Ren --> B_Ren --> O_Ren
    S_Pre --> B_Pre --> O_Pre

    O_Main --> P_Win
    O_Ren --> P_Win
    O_Pre --> P_Win
    
    O_Main --> P_Mac
    O_Ren --> P_Mac
    
    O_Main --> P_Lin
    O_Ren --> P_Lin
```

### Build Environment Variables

| Variable | Purpose | Example |
|----------|---------|---------|
| `CHATBOX_BUILD_PLATFORM` | Target platform | `web`, `ios`, `android` [package.json:18, 54]() |
| `CHATBOX_BUILD_TARGET` | Build target type | `mobile_app` [package.json:54]() |
| `DEV_WEB_ONLY` | Web-only dev mode | `true` [package.json:33]() |
| `USE_LOCAL_API` | Use local API proxy | `true` [package.json:32]() |
| `MAIN_ARGS` | Main process arguments | `--inspect=5858` [package.json:34]() |

Sources: [package.json:18-54]()

---

## Platform-Specific Development

### Web-Only Development

To develop only the web version without Electron:

```bash
pnpm run dev:web
```

This sets `DEV_WEB_ONLY=true` and `CHATBOX_BUILD_PLATFORM=web` [package.json:33](). Useful for faster iteration on UI components.

To serve the built web application:

```bash
pnpm run build:web
pnpm run serve:web  # Serves from ./release/app/dist/renderer
```

Sources: [package.json:33-39]()

### Mobile Development Workflow

Mobile development uses Capacitor to wrap the web application:

```bash
# iOS development
pnpm run mobile:ios         # Syncs and opens Xcode

# Android development
pnpm run mobile:android     # Syncs and opens Android Studio
```

**Mobile sync process:**
1. Sets environment: `CHATBOX_BUILD_TARGET=mobile_app CHATBOX_BUILD_PLATFORM=ios|android` [package.json:54-55]()
2. Builds via `electron-vite build`
3. Runs `npx cap sync` to update native projects.

Sources: [package.json:53-58]()

---

## Dependency Management & Native Modules

Chatbox handles native dependencies (like SQLite/libsql) specifically for Electron compatibility.

### Native Module Rules
- Native dependencies must be installed in `./release/app/package.json` rather than the root [.erb/scripts/check-native-dep.cjs:137-141]().
- Rebuilding native modules is handled by `electron-rebuild` in the `release/app` directory [package.json:30]().
- A patch is applied to `libsql` to handle missing native targets gracefully [patches/libsql@0.5.22.patch:10-20]().

### Scripts for Native Deps
- `pnpm run rebuild`: Triggers `electron-rebuild` for modules in `release/app` [package.json:30]().
- `postinstall`: Runs a native dependency check to prevent Webpack/Vite bundling issues with `.node` files [.erb/scripts/postinstall.cjs:17-25]().

Sources: [.erb/scripts/check-native-dep.cjs:137-141](), [patches/libsql@0.5.22.patch:10-20](), [package.json:30](), [.erb/scripts/postinstall.cjs:17-25]()

---

## Code Quality and Validation

| Command | Tool | Purpose |
|---------|------|---------|
| `pnpm run lint` | Biome | Fast linting [package.json:47]() |
| `pnpm run format` | Biome | Code formatting [package.json:50]() |
| `pnpm run check` | TSC | Type checking without emit [package.json:49]() |
| `pnpm run test` | Vitest | Unit and integration tests [package.json:40]() |

The project uses **Biome** for linting and formatting, providing a significantly faster workflow than traditional ESLint/Prettier setups.

Sources: [package.json:47-52]()

---

## Contribution Workflow

1. **Fork and clone** the repository.
2. **Set up environment**: `pnpm install`.
3. **Make changes** and test locally: `pnpm run dev`.
4. **Run quality checks**:
   ```bash
   pnpm run lint:fix  # Fix lint errors
   pnpm run format    # Format code
   pnpm run check     # Verify types
   pnpm run test      # Run tests
   ```
5. **Commit changes** and open a Pull Request.

### Sync with Upstream
The project regularly syncs code between the Pro and Community editions [README.md:10](). Contributors should keep their forks updated with the `main` branch of `chatboxai/chatbox`.

Sources: [README.md:10](), [package.json:40-50]()

---

## Child Pages Reference

For detailed guides on specific development topics, refer to:
- [Development Environment Setup](#8.1) - Detailed environment configuration.
- [Building from Source](#8.2) - In-depth build instructions.
- [Project Structure and Conventions](#8.3) - Codebase organization.
- [Adding New AI Providers](#8.4) - Extending AI model support.
- [Internationalization for Developers](#8.5) - Adding translations using `pnpm run translate` [package.json:60]().
- [Testing and Debugging](#8.6) - Using Vitest and debug modes [package.json:34, 40]().
- [Contributing Guidelines](#8.7) - Community standards and PR process.

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.erb/scripts/check-native-dep.cjs](.erb/scripts/check-native-dep.cjs)
- [.erb/scripts/check-native-dep.js](.erb/scripts/check-native-dep.js)
- [.erb/scripts/electron-rebuild.cjs](.erb/scripts/electron-rebuild.cjs)
- [.erb/scripts/link-modules.cjs](.erb/scripts/link-modules.cjs)
- [.erb/scripts/postinstall.cjs](.erb/scripts/postinstall.cjs)
- [.npmrc](.npmrc)
- [README.md](README.md)
- [electron.vite.config.ts](electron.vite.config.ts)
- [package.json](package.json)
- [patches/libsql@0.5.22.patch](patches/libsql@0.5.22.patch)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [src/renderer/components/common/CompressionModal.tsx](src/renderer/components/common/CompressionModal.tsx)
- [src/renderer/index.html](src/renderer/index.html)
- [src/renderer/routes/settings/provider/chatbox-ai/-components/useLicenseActivation.ts](src/renderer/routes/settings/provider/chatbox-ai/-components/useLicenseActivation.ts)
- [src/renderer/stores/premiumActions.ts](src/renderer/stores/premiumActions.ts)
- [team-sharing/README-CN.md](team-sharing/README-CN.md)
- [team-sharing/README.md](team-sharing/README.md)

</details>



This document covers the initial setup required to develop Chatbox locally, including system requirements, repository cloning, dependency installation, and environment configuration. For information on building and packaging the application for distribution, see **8.2 Building from Source**. For details on codebase organization and coding standards, see **8.3 Project Structure and Conventions**.

## System Requirements

### Node.js and pnpm

The project enforces strict version requirements to ensure compatibility with Electron, build tools, and all dependencies. Chatbox uses **pnpm** as the primary package manager.

**Required Versions:**

| Tool | Required Version | Notes |
|------|------------------|-------|
| Node.js | v20.x - v22.x (>=20.0.0 <23.0.0) | Defined in [package.json:5-6]() |
| pnpm | >=10.17.0 | Defined in [package.json:7-8]() |

**Version Enforcement:**

The project uses [.npmrc:10]() with `engine-strict=true` to enforce these requirements. Installation will fail with incompatible versions. Additionally, the project uses `node-linker=hoisted` to ensure Electron compatibility with a flat `node_modules` structure [[.npmrc:2]()].

**Checking Your Versions:**

```bash
node --version   # Should be v20.x or v22.x
pnpm --version   # Should be 10.17.0 or higher
```

### Operating System Support

Development and runtime are supported on all major platforms:

- **Windows**: Windows 10 or later (x64) [[README.md:85]()]
- **macOS**: macOS 11 (Big Sur) or later (Intel and Apple Silicon) [[README.md:86]()]
- **Linux**: Ubuntu 20.04+ or AppImage supported distros (x64) [[README.md:87]()]

**Sources:** [package.json:5-8](), [.npmrc:1-11](), [README.md:81-88]()

## Repository Setup

### Cloning the Repository

Clone the repository from GitHub:

```bash
git clone https://github.com/chatboxai/chatbox.git
cd chatbox
```

The repository URL is defined in [package.json:62-65]().

### Repository Structure

Chatbox uses a workspace-based structure defined in [pnpm-workspace.yaml:1-3]().

```
chatbox/
├── src/
│   ├── main/              # Electron main process code
│   ├── renderer/          # React renderer process code  
│   └── preload/           # Electron preload scripts
├── release/
│   └── app/               # Packaged app resources and native deps
├── team-sharing/          # Team sharing server (Docker-based)
├── scripts/               # Utility scripts (e.g., model snapshot generation)
├── .erb/
│   └── scripts/           # Build and post-install utility scripts
├── package.json           # Root project configuration
└── pnpm-workspace.yaml    # Workspace definition
```

**Sources:** [pnpm-workspace.yaml:1-3](), [package.json:62-65](), [team-sharing/README.md:1-5]()

## Dependency Installation

### Installing Dependencies

After cloning, install all dependencies using pnpm:

```bash
pnpm install
```

**Installation Process:**

The [package.json:20]() `postinstall` script triggers `.erb/scripts/postinstall.cjs`, which performs critical setup tasks:

1. **Native Dependency Check**: Runs `.erb/scripts/check-native-dep.js` to ensure native modules (like SQLite/libsql) are correctly placed in `release/app` rather than the root to avoid bundling issues [[.erb/scripts/check-native-dep.js:72-81]()].
2. **pnpm Compatibility**: Intentionally manages native dependency locations to prevent Webpack/Vite bundling conflicts with native `.node` files [[.erb/scripts/check-native-dep.js:129-142]()].

### Dependency Ecosystem

The following diagram bridges high-level system components to their specific code entities and libraries.

**Natural Language to Code Entity Map**

```mermaid
graph TD
    subgraph "UI & Rendering (Renderer Process)"
        Mantine["@mantine/core"]
        MUI["@mui/material"]
        Router["@tanstack/react-router"]
        State["Jotai (Atoms)"]
    end
    
    subgraph "AI Integration (SDKs)"
        OpenAI["@ai-sdk/openai"]
        Claude["@ai-sdk/anthropic"]
        Gemini["@ai-sdk/google"]
        MCP["@ai-sdk/mcp"]
    end
    
    subgraph "Data & Persistence"
        SQLite["@libsql/client (Native)"]
        Storage["@capacitor/filesystem"]
        Store["electron-store"]
    end

    subgraph "Build & Runtime"
        Vite["electron-vite"]
        Builder["electron-builder"]
        Rebuild["@electron/rebuild"]
    end

    Mantine --> Renderer["src/renderer/"]
    MUI --> Renderer
    Router --> Renderer["src/renderer/routes/"]
    OpenAI --> AISDK["package.json devDependencies"]
    Claude --> AISDK
    SQLite --> DB["release/app/node_modules/"]
    Vite --> Build["electron.vite.config.ts"]
```

**Sources:** [package.json:71-134](), [.erb/scripts/check-native-dep.js:73-81](), [electron.vite.config.ts:104-109](), [pnpm-lock.yaml:25-42]()

## Development Workflow

### Starting the Development Environment

The development workflow is powered by `electron-vite` [[package.json:35]()].

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Script as pnpm dev
    participant Vite as electron-vite
    participant Main as Main Process (src/main/main.ts)
    participant Rend as Renderer Process (Port 5173)

    Dev->>Script: Run "pnpm dev"
    Script->>Vite: Launch dev server
    Vite->>Main: Compile & Watch Main/Preload
    Vite->>Rend: Start HMR Dev Server (src/renderer/index.html)
    Main->>Rend: Load local URL
    Note over Main,Rend: IPC Bridge established via Preload (src/preload/index.ts)
```

**Common Commands:**

| Command | Script | Purpose |
|---------|--------|---------|
| `pnpm dev` | `electron-vite dev` | Start full Electron dev environment [[package.json:31,35]()] |
| `pnpm dev:web` | `CHATBOX_BUILD_PLATFORM=web` | Run as a web app in the browser [[package.json:33]()] |
| `pnpm dev:debug` | `--inspect=5858` | Start with Node debugger attached [[package.json:34]()] |
| `pnpm check` | `tsc --noEmit` | Run TypeScript type checking [[package.json:49]()] |
| `pnpm lint` | `biome lint .` | Run Biome linter [[package.json:47]()] |
| `pnpm test` | `vitest run` | Execute unit and integration tests [[package.json:40-44]()] |

### Handling Native Dependencies

Chatbox uses native modules like `libsql` (SQLite). These require special handling:

1. **Location**: Native dependencies must be installed in `release/app/package.json` to be correctly packaged by `electron-builder` [[.erb/scripts/check-native-dep.js:130-138]()].
2. **Rebuilding**: If you change Node.js versions, run `pnpm rebuild` to trigger `electron-rebuild` for the modules in `release/app` [[package.json:30]()].
3. **Externalization**: The `electron-vite` configuration automatically externalizes dependencies found in `package.json` for the main process to ensure native modules are loaded at runtime rather than bundled [[electron.vite.config.ts:121, 147]()].

**Sources:** [package.json:30-38](), [.erb/scripts/check-native-dep.js:129-142](), [electron.vite.config.ts:139-152]()

## Environment Variables & Configuration

### Build Targets
The build system uses environment variables to toggle platform-specific features and optimizations in `electron.vite.config.ts`:
- `CHATBOX_BUILD_PLATFORM`: Can be `web`, `ios`, `android`, or `win/mac/linux` [[electron.vite.config.ts:106-108]()].
- `CHATBOX_BUILD_TARGET`: Used for `mobile_app` builds [[electron.vite.config.ts:107]()].
- `USE_LOCAL_API`: Toggles local API endpoints for development [[package.json:32](), [electron.vite.config.ts:167]()].

### Team Sharing Server
For developers working on team features, a Docker-based proxy server is available in `team-sharing/`.
- **Environment**: Requires `KEY` (OpenAI API Key) and optionally `HOST` (for HTTPS) [[team-sharing/README.md:28-32, 53-58]()].

**Sources:** [package.json:18, 54-55](), [electron.vite.config.ts:104-109](), [team-sharing/README.md:28-58]()

## Common Setup Troubleshooting

### Native Module "Module Not Found"
If native dependencies like `@libsql/client` fail to load, ensure they are correctly installed in the `release/app` directory. The project excludes these from standard root bundling to prevent issues [[.erb/scripts/check-native-dep.js:73-81]()].

### pnpm Engine Errors
If you see `The engine "pnpm" is incompatible`, ensure you are using the version specified in `package.json` (>=10.17.0). This is strictly enforced by `engine-strict=true` in [.npmrc:10]().

### Port Conflicts
The renderer typically runs on port 5173 (Vite default). If this port is occupied, the main process might fail to connect to the renderer during development. Ensure port 5173 is available before running `pnpm dev`.

**Sources:** [package.json:5-8](), [.npmrc:10](), [.erb/scripts/check-native-dep.js:129-142]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.erb/configs/webpack.config.renderer.dev.ts](.erb/configs/webpack.config.renderer.dev.ts)
- [.erb/configs/webpack.config.renderer.prod.ts](.erb/configs/webpack.config.renderer.prod.ts)
- [.erb/scripts/patch-libsql.cjs](.erb/scripts/patch-libsql.cjs)
- [assets/installer.nsh](assets/installer.nsh)
- [electron-builder.yml](electron-builder.yml)
- [electron.vite.config.ts](electron.vite.config.ts)
- [src/main/knowledge-base/index.ts](src/main/knowledge-base/index.ts)
- [src/main/main.ts](src/main/main.ts)
- [src/renderer/components/InputBox/TokenCountMenu.tsx](src/renderer/components/InputBox/TokenCountMenu.tsx)
- [src/renderer/components/common/CompressionModal.tsx](src/renderer/components/common/CompressionModal.tsx)
- [src/renderer/hooks/useNeedRoomForWinControls.ts](src/renderer/hooks/useNeedRoomForWinControls.ts)
- [src/renderer/index.html](src/renderer/index.html)
- [src/renderer/routes/settings/provider/chatbox-ai/-components/useLicenseActivation.ts](src/renderer/routes/settings/provider/chatbox-ai/-components/useLicenseActivation.ts)
- [src/renderer/stores/premiumActions.ts](src/renderer/stores/premiumActions.ts)

</details>



This page documents the build process for Chatbox, covering development builds, production builds, and platform-specific packaging for desktop, web, and mobile applications. The build system is primarily powered by `electron-vite` for desktop and `capacitor` for mobile platforms, with a legacy Webpack configuration maintained for specific production renderer optimizations.

---

## Build System Overview

Chatbox uses a multi-stage build system that compiles TypeScript code, bundles assets, and packages applications for multiple platforms. The architecture is designed to handle the Electron main process, preload scripts, and a React-based renderer process across different environments.

**Build System Architecture**

```mermaid
graph TB
    subgraph "Source Code"
        MainTS["src/main/main.ts<br/>Main Process"]
        RendererTS["src/renderer/<br/>Renderer Process"]
        PreloadTS["src/preload/index.ts<br/>Preload Script"]
    end
    
    subgraph "Build Pipeline"
        ViteConfig["electron.vite.config.ts"]
        WebpackConfig["webpack.config.renderer.prod.ts"]
        MainBuild["Vite Main Bundle"]
        RendererBuild["Vite/Webpack Renderer Bundle"]
        PreloadBuild["Vite Preload Bundle"]
    end
    
    subgraph "Build Outputs"
        MainDist["release/app/dist/main/"]
        RendererDist["release/app/dist/renderer/"]
        PreloadDist["release/app/dist/preload/"]
    end
    
    subgraph "Packaging & Distribution"
        ElectronBuilder["electron-builder<br/>Desktop Packaging"]
        Capacitor["@capacitor/cli<br/>Mobile Sync"]
        S3["S3/R2 Storage<br/>Auto-updates"]
    end
    
    MainTS --> ViteConfig
    RendererTS --> ViteConfig
    RendererTS --> WebpackConfig
    PreloadTS --> ViteConfig
    
    ViteConfig --> MainBuild
    ViteConfig --> PreloadBuild
    WebpackConfig --> RendererBuild
    
    MainBuild --> MainDist
    RendererBuild --> RendererDist
    PreloadBuild --> PreloadDist
    
    MainDist --> ElectronBuilder
    RendererDist --> ElectronBuilder
    RendererDist --> Capacitor
    
    ElectronBuilder --> S3
```

Sources: [electron.vite.config.ts:104-210](), [.erb/configs/webpack.config.renderer.prod.ts:31-47](), [electron-builder.yml:73-77]()

---

## Build Configuration Reference

### Core Configuration Files
The build behavior is defined across several key files:
*   **`electron.vite.config.ts`**: The primary configuration for the Electron environment, managing the main process, preload scripts, and development renderer [electron.vite.config.ts:104-196]().
*   **`.erb/configs/webpack.config.renderer.prod.ts`**: Used for production-grade renderer bundling, including advanced CSS processing and asset optimization [.erb/configs/webpack.config.renderer.prod.ts:31-203]().
*   **`electron-builder.yml`**: Configures the final packaging into installers (.exe, .dmg, .AppImage) [electron-builder.yml:1-87]().

### Environment Variables
The build system utilizes several environment variables to branch logic:

| Variable | Description | Source |
|----------|-------------|--------|
| `CHATBOX_BUILD_PLATFORM` | Targets `web`, `ios`, `android`, or desktop | [electron.vite.config.ts:106]() |
| `CHATBOX_BUILD_TARGET` | Set to `mobile_app` for Capacitor builds | [electron.vite.config.ts:107]() |
| `SENTRY_AUTH_TOKEN` | Enables Sentry sourcemap upload | [electron.vite.config.ts:122]() |
| `UPDATE_CHANNEL` | Determines the release channel for auto-updates | [electron-builder.yml:86]() |

Sources: [electron.vite.config.ts:105-108](), [electron-builder.yml:81-87]()

---

## Production Build Pipeline

Production builds focus on optimization, minification, and stripping development-only code.

### 1. Main Process Optimization
The main process is bundled using Vite with the following characteristics:
*   **Entry**: `src/main/main.ts` [electron.vite.config.ts:142]().
*   **Output**: `release/app/dist/main` [electron.vite.config.ts:140]().
*   **Minification**: Enabled to reduce binary size [electron.vite.config.ts:145]().
*   **Externalization**: Dependencies listed in `package.json` are marked as external to be loaded from `node_modules` at runtime [electron.vite.config.ts:147]().

### 2. Renderer Process (Vite/Webpack)
Chatbox supports both Vite and Webpack for the renderer, depending on the environment.
*   **Routing**: `TanStackRouterVite` (or Webpack equivalent) generates the route tree from `src/renderer/routes` [electron.vite.config.ts:205-210](), [.erb/configs/webpack.config.renderer.prod.ts:137-142]().
*   **CSS Units**: A custom transformation replaces `dvh` (dynamic viewport height) with `vh` for compatibility across different Electron/Browser versions [electron.vite.config.ts:81-94](), [.erb/configs/webpack.config.renderer.prod.ts:69-75]().
*   **Asset Management**: Production builds organize assets into specific subdirectories (e.g., `assets/js/`, `assets/fonts/`) [.erb/configs/webpack.config.renderer.prod.ts:43-94]().

### 3. Preload Script
The preload script acts as the bridge between the main and renderer processes:
*   **Entry**: `src/preload/index.ts` [electron.vite.config.ts:184]().
*   **Output**: `release/app/dist/preload` [electron.vite.config.ts:182]().

Sources: [electron.vite.config.ts:139-196](), [.erb/configs/webpack.config.renderer.prod.ts:40-115]()

---

## Desktop Packaging

Packaging is handled by `electron-builder`, which takes the compiled assets and creates platform-specific installers.

### Platform-Specific Configuration
*   **macOS**: Includes `hardenedRuntime` and entitlements for Gatekeeper compatibility [electron-builder.yml:20-32]().
*   **Windows**: Configured for NSIS installers with a custom signing script `custom_win_sign.js` [electron-builder.yml:43-51]().
*   **Linux**: Generates AppImage and .deb packages [electron-builder.yml:60-71]().

### Native Dependencies (libsql)
Chatbox uses `libsql` for local storage. Due to its native nature, a post-packaging script `.erb/scripts/patch-libsql.cjs` is used to ensure the correct native modules are loaded across different architectures (x64, ARM64) [electron-builder.yml:15](), [.erb/scripts/patch-libsql.cjs:105-127]().

### Windows Prerequisites
The Windows installer (`assets/installer.nsh`) includes logic to detect and prompt for the installation of the Microsoft Visual C++ Redistributable, which is required for native modules like `libsql` [assets/installer.nsh:3-40]().

Sources: [electron-builder.yml:1-87](), [.erb/scripts/patch-libsql.cjs:1-128](), [assets/installer.nsh:1-43]()

---

## Web and Mobile Targets

### Web Build
The web build targets standard browser environments with specific injections:
*   **Base Tag**: Injects `<base href="/">` for SPA routing [electron.vite.config.ts:13-26]().
*   **Release Metadata**: Injects the build date into `window.chatbox_release_date` [electron.vite.config.ts:31-45]().
*   **Analytics**: Swaps the Plausible data-domain from `app.chatboxai.app` to `web.chatboxai.app` [electron.vite.config.ts:50-57]().

### Mobile Target
For mobile (iOS/Android via Capacitor), the build process adjusts the viewport meta tags to include `viewport-fit=cover` and `height=device-height`, ensuring the UI correctly handles "notches" and the virtual keyboard [electron.vite.config.ts:65-75]().

Sources: [electron.vite.config.ts:13-75]()

---

# Page: Project Structure and Conventions

# Project Structure and Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src/renderer/dev/devToolsConfig.ts](src/renderer/dev/devToolsConfig.ts)
- [src/renderer/routes/dev/index.tsx](src/renderer/routes/dev/index.tsx)
- [src/renderer/routes/dev/route.tsx](src/renderer/routes/dev/route.tsx)
- [src/renderer/routes/dev/storage.tsx](src/renderer/routes/dev/storage.tsx)
- [src/renderer/setup/mcp_bootstrap.ts](src/renderer/setup/mcp_bootstrap.ts)
- [src/renderer/setup/sentry_init.ts](src/renderer/setup/sentry_init.ts)
- [src/renderer/stores/updateQueue.test.ts](src/renderer/stores/updateQueue.test.ts)
- [src/renderer/stores/updateQueue.ts](src/renderer/stores/updateQueue.ts)
- [src/renderer/variables.ts](src/renderer/variables.ts)
- [team-sharing/README-CN.md](team-sharing/README-CN.md)
- [team-sharing/README.md](team-sharing/README.md)

</details>



This document describes the organization of the Chatbox codebase, including directory structure, naming conventions, file organization patterns, and architectural patterns used throughout the project.

## Overview

Chatbox is an open-source LLM desktop client built with Electron, React, and TypeScript. It follows a structured organization that separates code by platform (Electron main process, renderer process, mobile, web), feature areas, and reusability. The project uses a multi-platform architecture supported by Capacitor for mobile (iOS/Android) and standard web builds.

**Sources:** [package.json:1-10](), [README.md:6-10]()

## Root Directory Structure

```mermaid
graph TB
    Root["Root Directory"]
    
    Root --> src["src/<br/>Application source code"]
    Root --> erb[".erb/<br/>Electron React Boilerplate<br/>build configs"]
    Root --> teamsharing["team-sharing/<br/>Dockerized proxy for teams"]
    Root --> ios["ios/<br/>iOS Capacitor project"]
    Root --> android["android/<br/>Android Capacitor project"]
    Root --> scripts["scripts/<br/>Build & maintenance scripts"]
    
    src --> main["main/<br/>Electron Main Process"]
    src --> renderer["renderer/<br/>React Renderer Process"]
    src --> shared["shared/<br/>Shared types and utilities"]
    
    erb --> configs["configs/<br/>webpack configurations"]
    erb --> erb_scripts["scripts/<br/>ERB build scripts"]
```

**Key Directories:**

| Directory | Purpose | Included in Git |
|-----------|---------|-----------------|
| `src/main/` | Electron main process code (Node.js) | ✓ |
| `src/renderer/` | React application (browser context) | ✓ |
| `src/shared/` | Type definitions and utilities shared between processes | ✓ |
| `ios/` | iOS Capacitor project (mobile build) | ✓ |
| `android/` | Android Capacitor project (mobile build) | ✓ |
| `team-sharing/` | Docker-based team sharing server (Caddy + Proxy) | ✓ |

**Sources:** [package.json:11-30](), [team-sharing/README.md:1-5]()

## Renderer Process Organization

The renderer process is a React application that handles the UI and user interaction. It uses TanStack Router for navigation and a combination of Jotai and custom state management patterns.

### Directory Structure

```mermaid
graph TB
    renderer["src/renderer/"]
    
    renderer --> routes["routes/<br/>TanStack Router pages"]
    renderer --> components["components/<br/>React components"]
    renderer --> stores["stores/<br/>State management & Persistence"]
    renderer --> packages["packages/<br/>Internal logic modules (MCP, AI)"]
    renderer --> platform_dir["platform/<br/>Platform-specific abstractions"]
    renderer --> setup["setup/<br/>Initialization logic"]
    
    routes --> dev_routes["dev/<br/>Internal development tools"]
    setup --> sentry["sentry_init.ts<br/>Error tracking"]
    setup --> mcp["mcp_bootstrap.ts<br/>MCP server init"]
```

**Key Subsystems:**
- **Routes:** Uses TanStack Router for file-based routing. The `/dev` route provides internal tools for storage exploration and component previews [src/renderer/routes/dev/index.tsx:10-35]().
- **Setup:** Bootstrapping logic is separated into specialized files like `mcp_bootstrap.ts`, which initializes the Model Context Protocol controller with both builtin and user-defined servers [src/renderer/setup/mcp_bootstrap.ts:25-33]().
- **State Management:** Uses an `UpdateQueue` pattern to handle atomic state updates and avoid race conditions during data persistence [src/renderer/stores/updateQueue.ts:9-17]().

**Sources:** [src/renderer/routes/dev/route.tsx:7-10](), [src/renderer/setup/mcp_bootstrap.ts:1-5](), [src/renderer/stores/updateQueue.ts:1-17]()

## Architectural Conventions

### 1. Platform Abstraction
The application abstracts platform-specific features through a unified `platform` object. This allows the same renderer code to run on Desktop (Electron), Mobile (Capacitor), and Web. The `CHATBOX_BUILD_PLATFORM` variable determines the runtime behavior [src/renderer/variables.ts:4-9]().

### 2. Atomic Updates & Persistence
To prevent data corruption during concurrent writes, the codebase uses an `UpdateQueue` class. It ensures that state updaters are processed sequentially and that changes are persisted successfully before the memory state is finalized [src/renderer/stores/updateQueue.ts:44-73]().

### 3. Environment Configuration
Variables are injected at build time via `webpack.EnvironmentPlugin`. These control feature flags, API endpoints (local vs beta), and build targets [src/renderer/variables.ts:1-21]().

**Sources:** [src/renderer/variables.ts:1-21](), [src/renderer/stores/updateQueue.ts:9-29]()

## Naming and Code Conventions

### File Naming
- **Components:** PascalCase (e.g., `DevHeader.tsx`).
- **Routes:** TanStack Router convention (e.g., `src/renderer/routes/dev/storage.tsx`).
- **Scripts:** kebab-case (e.g., `generate-model-snapshot.ts`).

### Code Entities
- **Constants:** UPPER_SNAKE_CASE (e.g., `FORCE_ENABLE_DEV_PAGES`, `NODE_ENV`) [src/renderer/variables.ts:21](), [src/renderer/dev/devToolsConfig.ts]().
- **Controllers:** camelCase (e.g., `mcpController`) [src/renderer/setup/mcp_bootstrap.ts:2]().

## System Flow: Internal Dev Tools

The following diagram bridges the development environment to the internal tools used for debugging and inspection.

```mermaid
graph TD
    DevUI["DevLayout"] -- "Check" --> Flag["FORCE_ENABLE_DEV_PAGES"]
    DevUI -- "Renders" --> Header["DevHeader"]
    DevUI -- "Outlet" --> Pages["Dev Tools Pages"]
    
    Pages -- "Inspect" --> Storage["Storage Explorer"]
    Pages -- "Test" --> Context["Context Generator"]
    Pages -- "Preview" --> Models["ModelSelector Preview"]

    subgraph "Code Entities"
        Layout_File["src/renderer/routes/dev/route.tsx"]
        Index_File["src/renderer/routes/dev/index.tsx"]
        Config_File["src/renderer/dev/devToolsConfig.ts"]
    end

    DevUI --- Layout_File
    Pages --- Index_File
    Flag --- Config_File
```

**Sources:** [src/renderer/routes/dev/route.tsx:11-46](), [src/renderer/routes/dev/index.tsx:10-35]()

## System Flow: State Persistence

The flow of updating state while ensuring atomic persistence.

```mermaid
graph LR
    Call["queue.set(updater)"] -- "push" --> Q["UpdateQueue.q"]
    Q -- "microtask" --> Flush["flush()"]
    Flush -- "execute" --> Updater["updater(state)"]
    Updater -- "callback" --> OnChange["onChange(newState)"]
    OnChange -- "Success" --> Settle["Resolve Promise"]
    OnChange -- "Failure" --> Rollback["Rollback state & Reject"]

    subgraph "Code Entities"
        UQ_Class["src/renderer/stores/updateQueue.ts"]
        UQ_Test["src/renderer/stores/updateQueue.test.ts"]
    end

    Call --- UQ_Class
    Flush --- UQ_Class
    UQ_Test --- UQ_Class
```

**Sources:** [src/renderer/stores/updateQueue.ts:19-84](), [src/renderer/stores/updateQueue.test.ts:6-74]()

## Team Sharing Subsystem
Located in `team-sharing/`, this is a standalone Docker environment that uses Caddy to proxy requests to AI providers. It allows teams to share a single API key securely by setting the `API Host` in the client without distributing the actual key [team-sharing/README.md:5-32]().

**Sources:** [team-sharing/README.md:1-80]()

---

# Page: Adding New AI Providers

# Adding New AI Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/technical/ai-providers.md](docs/technical/ai-providers.md)
- [scripts/generate-model-snapshot.ts](scripts/generate-model-snapshot.ts)
- [src/renderer/components/icons/ProviderIcon.tsx](src/renderer/components/icons/ProviderIcon.tsx)
- [src/renderer/components/settings/provider/importProviderState.test.ts](src/renderer/components/settings/provider/importProviderState.test.ts)
- [src/renderer/components/settings/provider/importProviderState.ts](src/renderer/components/settings/provider/importProviderState.ts)
- [src/renderer/hooks/useOAuth.ts](src/renderer/hooks/useOAuth.ts)
- [src/renderer/hooks/useProviders.ts](src/renderer/hooks/useProviders.ts)
- [src/renderer/routes/settings/general.tsx](src/renderer/routes/settings/general.tsx)
- [src/renderer/routes/settings/provider/$providerId.tsx](src/renderer/routes/settings/provider/$providerId.tsx)
- [src/renderer/stores/settingActions.ts](src/renderer/stores/settingActions.ts)
- [src/shared/models/index.ts](src/shared/models/index.ts)
- [src/shared/providers/definitions/bedrock.ts](src/shared/providers/definitions/bedrock.ts)
- [src/shared/providers/definitions/models/bedrock.ts](src/shared/providers/definitions/models/bedrock.ts)
- [src/shared/providers/index.ts](src/shared/providers/index.ts)
- [src/shared/types/provider.ts](src/shared/types/provider.ts)

</details>



## Purpose and Scope

This document provides a technical guide for implementing support for new AI model providers within the Chatbox codebase. It details the provider abstraction architecture, the registration process for built-in and custom providers, and the implementation requirements for provider-specific classes.

---

## Provider Architecture Overview

Chatbox employs a multi-layered abstraction system to support diverse AI protocols (OpenAI, Anthropic, Google, AWS Bedrock, etc.) while maintaining a consistent internal interface.

### Provider Abstraction Layers

The following diagram illustrates the flow from application logic down to the specific AI SDK implementations.

**Natural Language to Code Entity Mapping**

```mermaid
graph TB
    subgraph "Application Layer (Renderer Process)"
        ChatStore["chatStore.ts<br/>useProviders()"]
        SettingsStore["settingsStore.ts<br/>useProviderSettings()"]
    end
    
    subgraph "Abstraction Layer (Shared/Providers)"
        GetModel["providers/index.ts<br/>getModel()"]
        ProviderRegistry["registry.ts<br/>getProviderDefinition()"]
    end
    
    subgraph "Provider Implementations (Shared/Providers/Definitions)"
        BedrockDef["bedrock.ts<br/>defineProvider()"]
        BedrockClass["models/bedrock.ts<br/>class Bedrock"]
        AbstractAISDK["AbstractAISDKModel<br/>Base Implementation"]
    end
    
    subgraph "AI SDK Integration"
        AISdkBedrock["@ai-sdk/amazon-bedrock"]
        AISdkCore["vercel/ai-sdk-core"]
    end
    
    ChatStore --> GetModel
    GetModel --> ProviderRegistry
    ProviderRegistry --> BedrockDef
    BedrockDef --> BedrockClass
    BedrockClass --"extends"--> AbstractAISDK
    BedrockClass --> AISdkBedrock
    AbstractAISDK --> AISdkCore
```

**Sources:** [src/shared/providers/index.ts:128-164](), [src/shared/providers/registry.ts:31-38](), [src/shared/providers/definitions/bedrock.ts:5-68](), [src/shared/providers/definitions/models/bedrock.ts:18-59](), [src/renderer/hooks/useProviders.ts:10-55]()

### Core Components and Registry

| Component | Purpose | Location |
|-----------|---------|----------|
| `ModelProviderEnum` | Unique identifiers for every supported provider | [src/shared/types/provider.ts:4-30]() |
| `AbstractAISDKModel` | Base class for providers using the Vercel AI SDK | [src/shared/providers/definitions/models/bedrock.ts:18-18]() |
| `defineProvider` | Registry function to declare provider metadata and factory | [src/shared/providers/registry.ts:33-33]() |
| `aiProviderNameHash` | Mapping of provider IDs to localized display names | [src/shared/models/index.ts:7-27]() |
| `getModel` | Central factory function to instantiate model objects | [src/shared/providers/index.ts:128-191]() |

**Sources:** [src/shared/types/provider.ts:4-30](), [src/shared/models/index.ts:7-27](), [src/shared/providers/index.ts:128-191]()

---

## Step-by-Step Implementation

### 1. Register the Provider ID

Add the new provider to the `ModelProviderEnum` in `src/shared/types/provider.ts`.

```typescript
export enum ModelProviderEnum {
  // ... existing
  YourProvider = 'your-provider',
}
```

**Sources:** [src/shared/types/provider.ts:4-30]()

### 2. Define Provider Metadata

Create a definition file in `src/shared/providers/definitions/`. This file uses `defineProvider` to set default configurations and the model factory.

**Example: Bedrock Provider Definition**
```typescript
export const bedrockProvider = defineProvider({
  id: ModelProviderEnum.Bedrock,
  name: 'AWS Bedrock',
  type: ModelProviderType.Claude,
  urls: {
    website: 'https://aws.amazon.com/bedrock/',
    docs: '...',
  },
  defaultSettings: {
    region: 'us-east-1',
    models: [
      {
        modelId: 'us.anthropic.claude-sonnet-4-5-20250929-v1:0',
        nickname: 'Claude Sonnet 4.5 (US)',
        capabilities: ['vision', 'tool_use', 'reasoning'],
      },
    ],
  },
  createModel: (config) => {
    return new Bedrock(config.options, config.dependencies)
  },
})
```

**Sources:** [src/shared/providers/definitions/bedrock.ts:5-68]()

### 3. Implement the Provider Class

If the provider requires custom logic (like AWS authentication or specific region handling), create a class extending `AbstractAISDKModel`.

**Key Implementation Methods:**

| Method | Role | Reference |
|--------|------|-----------|
| `getProvider()` | Configures the AI SDK provider instance (auth, region) | [src/shared/providers/definitions/models/bedrock.ts:28-45]() |
| `getChatModel()` | Selects the specific language model ID | [src/shared/providers/definitions/models/bedrock.ts:47-50]() |
| `getCallSettings()` | Maps Chatbox parameters (temp, topP) to provider specs | [src/shared/providers/definitions/models/bedrock.ts:52-58]() |

**Sources:** [src/shared/providers/definitions/models/bedrock.ts:18-59]()

### 4. Host and Path Normalization

When adding a provider that supports custom endpoints (like OpenAI-compatible APIs), use the normalization utilities in the settings UI to ensure consistency.

| Function | Purpose |
|----------|---------|
| `normalizeClaudeHost` | Standardizes Claude API endpoints |
| `normalizeGeminiHost` | Standardizes Google Gemini API endpoints |
| `normalizeOpenAIApiHostAndPath` | Standardizes OpenAI-compatible endpoints |

**Sources:** [src/renderer/routes/settings/provider/$providerId.tsx:125-148]()

---

## UI Integration

### Provider Selection and Icons

To make the provider visible in the settings and model selectors:

1. **Menu List**: Add the provider to `AIModelProviderMenuOptionList` in `src/shared/models/index.ts`.
2. **Display Names**: Update `aiProviderNameHash` with the provider's label.
3. **Icons**: Implement the provider's SVG path in the `ProviderIcon` component.

**Sources:** [src/shared/models/index.ts:29-121](), [src/renderer/components/icons/ProviderIcon.tsx:14-46]()

### Settings UI Logic

The settings page dynamically renders fields based on the provider ID. For example, some providers require specific host normalization or OAuth support.

**Provider Settings Flow**

```mermaid
graph TD
    subgraph "Settings UI ($providerId.tsx)"
        RouteComp["RouteComponent"]
        ProvSettings["ProviderSettings Component"]
        OAuthHook["useOAuth() Hook"]
    end

    subgraph "Data Management"
        Store["settingsStore.ts<br/>useProviderSettings()"]
        Registry["providers/registry.ts<br/>getProviderDefinition()"]
    end

    RouteComp --> ProvSettings
    ProvSettings --> Store
    ProvSettings --> Registry
    ProvSettings --> OAuthHook
```

**Sources:** [src/renderer/routes/settings/provider/$providerId.tsx:150-188](), [src/renderer/hooks/useOAuth.ts:13-30]()

---

## Capability Verification

Ensure the provider correctly reports its capabilities in its model definition. These capabilities dictate which UI features are enabled for the user.

| Capability | UI Impact | Code Reference |
|------------|-----------|----------------|
| `vision` | Enables image attachments and OCR | [src/shared/providers/definitions/bedrock.ts:20-20]() |
| `tool_use` | Enables function calling (Web Search, etc.) | [src/shared/providers/definitions/bedrock.ts:20-20]() |
| `reasoning` | Displays "thinking" state for models like Claude/o1 | [src/shared/providers/definitions/bedrock.ts:20-20]() |

**Sources:** [src/shared/providers/definitions/bedrock.ts:15-48](), [src/renderer/hooks/useProviders.ts:21-55]()

---

# Page: Internationalization for Developers

# Internationalization for Developers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [script/translate.mjs](script/translate.mjs)
- [src/renderer/i18n/locales/ar/translation.json](src/renderer/i18n/locales/ar/translation.json)
- [src/renderer/i18n/locales/de/translation.json](src/renderer/i18n/locales/de/translation.json)
- [src/renderer/i18n/locales/en/translation.json](src/renderer/i18n/locales/en/translation.json)
- [src/renderer/i18n/locales/es/translation.json](src/renderer/i18n/locales/es/translation.json)
- [src/renderer/i18n/locales/fr/translation.json](src/renderer/i18n/locales/fr/translation.json)
- [src/renderer/i18n/locales/it-IT/translation.json](src/renderer/i18n/locales/it-IT/translation.json)
- [src/renderer/i18n/locales/ja/translation.json](src/renderer/i18n/locales/ja/translation.json)
- [src/renderer/i18n/locales/ko/translation.json](src/renderer/i18n/locales/ko/translation.json)
- [src/renderer/i18n/locales/nb-NO/translation.json](src/renderer/i18n/locales/nb-NO/translation.json)
- [src/renderer/i18n/locales/pt-PT/translation.json](src/renderer/i18n/locales/pt-PT/translation.json)
- [src/renderer/i18n/locales/ru/translation.json](src/renderer/i18n/locales/ru/translation.json)
- [src/renderer/i18n/locales/sv/translation.json](src/renderer/i18n/locales/sv/translation.json)
- [src/renderer/i18n/locales/zh-Hans/translation.json](src/renderer/i18n/locales/zh-Hans/translation.json)
- [src/renderer/i18n/locales/zh-Hant/translation.json](src/renderer/i18n/locales/zh-Hant/translation.json)

</details>



## Purpose and Scope

This document provides technical guidance for developers working with Chatbox's internationalization (i18n) system. It covers the translation file architecture, key naming conventions, interpolation patterns, and workflows for adding or modifying translations. Chatbox is designed to be a global application, supporting over 13 languages including Right-to-Left (RTL) scripts.

---

## Translation Architecture Overview

Chatbox uses a JSON-based translation system organized by language code. All translation files are stored within the `src/renderer/i18n/locales/` directory. Each language has its own subdirectory containing a `translation.json` file.

```mermaid
graph TB
    I18nRoot["src/renderer/i18n/locales/"]
    
    EnglishDir["en/"]
    ChineseSimplifiedDir["zh-Hans/"]
    JapaneseDir["ja/"]
    ChineseTraditionalDir["zh-Hant/"]
    SpanishDir["es/"]
    FrenchDir["fr/"]
    KoreanDir["ko/"]
    RussianDir["ru/"]
    GermanDir["de/"]
    PortugueseDir["pt-PT/"]
    ItalianDir["it-IT/"]
    SwedishDir["sv/"]
    ArabicDir["ar/"]
    NorwegianDir["nb-NO/"]
    
    EnglishFile["translation.json"]
    ChineseSimplifiedFile["translation.json"]
    JapaneseFile["translation.json"]
    OtherFiles["translation.json (x11)"]
    
    I18nRoot --> EnglishDir
    I18nRoot --> ChineseSimplifiedDir
    I18nRoot --> JapaneseDir
    I18nRoot --> ChineseTraditionalDir
    I18nRoot --> SpanishDir
    I18nRoot --> FrenchDir
    I18nRoot --> KoreanDir
    I18nRoot --> RussianDir
    I18nRoot --> GermanDir
    I18nRoot --> PortugueseDir
    I18nRoot --> ItalianDir
    I18nRoot --> SwedishDir
    I18nRoot --> ArabicDir
    I18nRoot --> NorwegianDir
    
    EnglishDir --> EnglishFile
    ChineseSimplifiedDir --> ChineseSimplifiedFile
    JapaneseDir --> JapaneseFile
    ChineseTraditionalDir --> OtherFiles
    SpanishDir --> OtherFiles
    FrenchDir --> OtherFiles
    KoreanDir --> OtherFiles
    RussianDir --> OtherFiles
    GermanDir --> OtherFiles
    PortugueseDir --> OtherFiles
    ItalianDir --> OtherFiles
    SwedishDir --> OtherFiles
    ArabicDir --> OtherFiles
    NorwegianDir --> OtherFiles
```

**Translation File Architecture**

Sources: [src/renderer/i18n/locales/en/translation.json:1-10](), [src/renderer/i18n/locales/zh-Hans/translation.json:1-10](), [src/renderer/i18n/locales/ja/translation.json:1-10]()

---

## Supported Languages

Chatbox currently supports the following locales. The English (`en`) locale serves as the source of truth for all keys.

| Language | Language Code | File Path | RTL |
|----------|---------------|-----------|-----|
| English | `en` | `src/renderer/i18n/locales/en/translation.json` | No |
| Simplified Chinese | `zh-Hans` | `src/renderer/i18n/locales/zh-Hans/translation.json` | No |
| Traditional Chinese | `zh-Hant` | `src/renderer/i18n/locales/zh-Hant/translation.json` | No |
| Japanese | `ja` | `src/renderer/i18n/locales/ja/translation.json` | No |
| Spanish | `es` | `src/renderer/i18n/locales/es/translation.json` | No |
| French | `fr` | `src/renderer/i18n/locales/fr/translation.json` | No |
| Korean | `ko` | `src/renderer/i18n/locales/ko/translation.json` | No |
| Russian | `ru` | `src/renderer/i18n/locales/ru/translation.json` | No |
| German | `de` | `src/renderer/i18n/locales/de/translation.json` | No |
| Portuguese (Portugal) | `pt-PT` | `src/renderer/i18n/locales/pt-PT/translation.json` | No |
| Italian | `it-IT` | `src/renderer/i18n/locales/it-IT/translation.json` | No |
| Swedish | `sv` | `src/renderer/i18n/locales/sv/translation.json` | No |
| Arabic | `ar` | `src/renderer/i18n/locales/ar/translation.json` | **Yes** |
| Norwegian Bokmål | `nb-NO` | `src/renderer/i18n/locales/nb-NO/translation.json` | No |

Sources: [src/renderer/i18n/locales/en/translation.json:1](), [src/renderer/i18n/locales/ar/translation.json:1](), [src/renderer/i18n/locales/nb-NO/translation.json:1]()

---

## Translation File Structure

All translation files follow a flat JSON structure where keys map directly to translated strings. 

### Basic Key-Value Structure
In many cases, the English string itself is used as the key.

```json
{
  "About": "About",
  "Settings": "Settings",
  "Delete": "Delete"
}
```

### Key Naming Conventions

| Pattern | Example Keys | Usage |
|---------|--------------|-------|
| **Simple words** | `"About"`, `"Add"`, `"Save"` | UI labels, button text |
| **Lowercase actions** | `"copy"`, `"delete"`, `"save"` | Context menu actions |
| **Kebab-case** | `"about-introduction"`, `"about-slogan"` | Longer text blocks or descriptions |
| **Sentence case** | `"Create a New Conversation"` | Dialog titles, placeholders |
| **Variable placeholders** | `"{{count}} results"` | Dynamic content |

Sources: [src/renderer/i18n/locales/en/translation.json:20-25](), [src/renderer/i18n/locales/en/translation.json:21-22](), [src/renderer/i18n/locales/zh-Hans/translation.json:25-28]()

---

## Variable Interpolation Patterns

Chatbox uses double curly braces `{{}}` for dynamic content within translations.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserMsg["'3 files found'"]
        ErrorMsg["'Failed to fetch models'"]
    end

    subgraph "Code Entity Space"
        TranslationKey["translation.json Key"]
        I18nFunc["t() function"]
        InterpVar["Interpolation Variable"]
    end

    TranslationKey -- "maps to" --> UserMsg
    I18nFunc -- "calls" --> TranslationKey
    InterpVar -- "populates" --> UserMsg
```

**Bridge: Language to Code Entities**

### Simple Variable Interpolation
Used for inserting single dynamic values like model names or provider IDs.

```json
{
  "Current model {{modelName}} does not support image input": "Current model {{modelName}} does not support image input",
  "ai provider no implemented paint tips": "The current AI model provider({{aiProvider}}) does not support painting capabilities..."
}
```

Sources: [src/renderer/i18n/locales/en/translation.json:41](), [src/renderer/i18n/locales/en/translation.json:122]()

### Count-Based Interpolation (Pluralization)
The `{{count}}` variable is automatically handled by the i18n engine to manage plural forms.

```json
{
  "{{count}} file(s) failed to parse": "{{count}} file(s) failed to parse",
  "{{count}} MCP servers imported": "{{count}} MCP servers imported"
}
```

Sources: [src/renderer/i18n/locales/en/translation.json:5-10]()

---

## React Component Interpolation

A powerful feature of the Chatbox i18n system is the ability to embed React components (like links or buttons) directly into translated strings using tags.

```mermaid
graph TB
    subgraph "Code Entity Space"
        TransComp["Trans Component"]
        NumberedTags["<0></0> Tags"]
        NamedTags["<buttonOpenSettings></buttonOpenSettings>"]
    end

    subgraph "UI Component Space"
        SettingsBtn["Settings Dialog Button"]
        FAQLink["FAQ External Link"]
    end

    NumberedTags -- "wraps" --> FAQLink
    NamedTags -- "triggers" --> SettingsBtn
    TransComp -- "renders" --> NumberedTags
```

**Bridge: Component Tags to UI Entities**

### Numbered Component Tags
The `<0>`, `<1>` tags correspond to components passed as children to the translation component.

```json
{
  "ai provider no implemented paint tips": "...If needed, please <0>go to settings</0> and switch the AI model provider."
}
```

Sources: [src/renderer/i18n/locales/en/translation.json:41]()

### Named Component Tags
Used for semantic clarity when multiple interactive elements exist in one string.

```json
{
  "Vision capability is not enabled... Please enable it or set a default OCR model in <OpenSettingButton>Settings</OpenSettingButton>": "..."
}
```

Common named tags include:
- `<OpenSettingButton>`: Opens the main settings modal.
- `<LinkToLicensePricing>`: Navigates to the license purchase page.
- `<buttonOpenSettings>`: Alternative tag for settings access.

Sources: [src/renderer/i18n/locales/en/translation.json:132](), [src/renderer/i18n/locales/en/translation.json:487]()

---

## Special Formatting

### Multi-line Strings
Use `\n` for explicit line breaks. This is common in the "Boxy" onboarding assistant messages.

```json
{
  "## 👋 Hey! I'm Boxy...\n\nChatbox is an **all-in-one AI chat client**...": "..."
}
```

Sources: [src/renderer/i18n/locales/en/translation.json:12-16](), [src/renderer/i18n/locales/zh-Hans/translation.json:13-16]()

### Markdown Support
Translations frequently include Markdown syntax (e.g., `**bold**`, `[links](url)`, `### headers`) which are rendered by the message processing subsystem.

Sources: [src/renderer/i18n/locales/en/translation.json:12](), [src/renderer/i18n/locales/en/translation.json:230]()

---

## Right-to-Left (RTL) Support

The Arabic (`ar`) locale requires Right-to-Left layout. The application logic detects the active locale and flips the UI direction accordingly.

**Arabic Translation Example:**
```json
{
  "About": "حول",
  "Settings": "إعدادات",
  "Delete": "حذف"
}
```

Sources: [src/renderer/i18n/locales/ar/translation.json:1-25]()

---

## Developer Workflow: Adding New Translations

### 1. Identify the String
Locate the hardcoded string in the React components (usually in `src/renderer/`).

### 2. Update English Source
Add the key and the English value to [src/renderer/i18n/locales/en/translation.json]().

### 3. Propagate to Other Locales
Add the same key to all other `translation.json` files. If a translation is not yet available, use the English version as a placeholder.

### 4. Automated Translation (Optional)
The codebase includes a utility script `script/translate.mjs` which can be used to automate the translation process using LLMs, though manual verification is always required.

Sources: [script/translate.mjs:1-50](), [src/renderer/i18n/locales/en/translation.json:1-100]()

---

## Maintenance and Quality

### Alphabetical Order
Keys should generally be kept in alphabetical order within the JSON files to prevent merge conflicts and simplify searching.

### Variable Consistency
Ensure that variable names (e.g., `{{count}}`, `{{modelName}}`) are identical across all language files. Changing a variable name in one file while leaving it in another will break the interpolation for that language.

Sources: [src/renderer/i18n/locales/en/translation.json:4-9](), [src/renderer/i18n/locales/zh-Hans/translation.json:5-10]()

---

# Page: Testing and Debugging

# Testing and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ERROR_HANDLING.md](ERROR_HANDLING.md)
- [docs/testing.md](docs/testing.md)
- [src/renderer/components/ErrorTestPannel.tsx](src/renderer/components/ErrorTestPannel.tsx)
- [src/renderer/packages/model-setting-utils/index.ts](src/renderer/packages/model-setting-utils/index.ts)
- [src/renderer/platform/index.ts](src/renderer/platform/index.ts)
- [src/renderer/platform/test_platform.ts](src/renderer/platform/test_platform.ts)
- [src/renderer/setup/global_error_handler.ts](src/renderer/setup/global_error_handler.ts)
- [src/renderer/utils/error-testing.ts](src/renderer/utils/error-testing.ts)
- [src/renderer/utils/message.test.ts](src/renderer/utils/message.test.ts)
- [src/renderer/utils/provider-config.test.ts](src/renderer/utils/provider-config.test.ts)
- [src/renderer/utils/provider-config.ts](src/renderer/utils/provider-config.ts)
- [src/shared/models/index.test.ts](src/shared/models/index.test.ts)
- [src/shared/utils/llm_utils.test.ts](src/shared/utils/llm_utils.test.ts)
- [src/shared/utils/llm_utils.ts](src/shared/utils/llm_utils.ts)
- [test/cases/file-conversation/sample-large.txt](test/cases/file-conversation/sample-large.txt)
- [test/cases/file-conversation/sample.json](test/cases/file-conversation/sample.json)
- [test/cases/file-conversation/sample.md](test/cases/file-conversation/sample.md)
- [test/cases/file-conversation/sample.ts](test/cases/file-conversation/sample.ts)
- [test/cases/file-conversation/sample.txt](test/cases/file-conversation/sample.txt)
- [test/integration/file-conversation/file-conversation.test.ts](test/integration/file-conversation/file-conversation.test.ts)
- [test/integration/file-conversation/test-harness.ts](test/integration/file-conversation/test-harness.ts)
- [test/integration/mocks/model-dependencies.ts](test/integration/mocks/model-dependencies.ts)
- [test/integration/mocks/sentry.ts](test/integration/mocks/sentry.ts)
- [test/integration/model-provider/model-provider.test.ts](test/integration/model-provider/model-provider.test.ts)
- [vitest.config.ts](vitest.config.ts)

</details>



This document provides comprehensive guidance on testing and debugging the Chatbox application. It covers testing strategies, integration test harnesses, debugging tools for multi-process environments, and specialized workflows for AI model verification.

---

## Overview

Chatbox is a multi-platform application with a complex architecture involving Electron (Main/Renderer), Capacitor (Mobile), and a shared core. Testing must account for:

- **Logic Layer**: AI SDK abstractions, message sequencing, and utility functions.
- **Persistence Layer**: `libsql`/SQLite storage and in-memory test mocks.
- **Integration Layer**: Real-world communication with AI providers (OpenAI, Claude, etc.) and tool execution (File reading, MCP).

---

## Testing Infrastructure

Chatbox has transitioned its primary testing framework to **Vitest** for faster execution and better integration with the Vite-based build pipeline.

### Test Configuration
The Vitest configuration defines the environment and inclusion patterns for the test suite.

| Feature | Configuration | Source |
|---------|---------------|--------|
| **Environment** | `node` | [vitest.config.ts:8]() |
| **Globals** | Enabled | [vitest.config.ts:7]() |
| **Timeout** | 10,000ms (Standard), 120,000ms (Integration) | [vitest.config.ts:16](), [test/integration/file-conversation/file-conversation.test.ts:24]() |
| **Path Aliases** | `@` -> `src/renderer`, `src` -> `src`, `@shared` -> `src/shared` | [vitest.config.ts:23-27]() |

**Sources:** [vitest.config.ts:1-29]()

### Running Tests
Developers can execute different tiers of tests:
- **Unit Tests**: `npm run test` (Runs `vitest`)
- **Integration Tests (File Conversation)**: `npm run test:file-conversation` [test/integration/file-conversation/file-conversation.test.ts:8]()
- **Provider Tests**: `npm run test:model-provider` [test/integration/model-provider/model-provider.test.ts:9]()

---

## Unit Testing

Unit tests focus on pure functions and state logic. Key areas include message processing and provider configuration parsing.

### Message Logic Testing
The system ensures messages are correctly sequenced and roles are fixed before being sent to LLMs.
- **Sequence Logic**: `sequenceMessages` is tested to handle system message merging, role transitions, and converting lone assistant/system messages into user messages for API compatibility [src/renderer/utils/message.test.ts:5-185]().
- **Role Correction**: `fixMessageRoleSequence` ensures valid alternating patterns by merging consecutive messages of the same role [src/shared/utils/llm_utils.test.ts:139-155]().

### Provider Configuration Validation
Chatbox uses `zod` for strict schema validation of AI provider settings via `ProviderConfigSchema`.
- **Custom Providers**: Validates that custom IDs do not conflict with built-in ones using `assertCustomProviderIdIsAvailable` [src/renderer/utils/provider-config.ts:51-55]().
- **Parsing**: `parseProviderFromJson` converts JSON strings into internal `ProviderInfo` or `ProviderSettings` objects [src/renderer/utils/provider-config.ts:118-131]().
- **Type Mapping**: Tests verify that JSON types like `anthropic` or `openai-responses` map correctly to internal `ModelProviderType` enums [src/renderer/utils/provider-config.test.ts:118-154]().

**Sources:** [src/renderer/utils/message.test.ts:1-185](), [src/renderer/utils/provider-config.ts:1-153](), [src/shared/utils/llm_utils.test.ts:1-155](), [src/renderer/utils/provider-config.test.ts:1-155]()

---

## Integration Testing

Integration tests verify the "Natural Language to Code" flow, specifically how models interact with the application's tools and storage.

### The Test Platform Abstraction
To run tests without side effects, Chatbox implements `TestPlatform`, a mock of the native platform interface.

**Diagram: Platform Abstraction Mapping**
```mermaid
classDiagram
    class Platform {
        <<interface>>
        +getStoreValue(key: string)
        +setStoreValue(key: string, value: any)
        +getStoreBlob(key: string)
    }
    class TestPlatform {
        -InMemoryStorage storage
        -Map blobs
        +loadFile(key: string, content: string)
        +getExport(filename: string)
    }
    class InMemoryStorage {
        -Map store
        +getStoreValue(key: string)
        +setStoreValue(key: string, value: any)
    }
    Platform <|-- "src/renderer/platform/test_platform.ts" TestPlatform
    TestPlatform *-- "src/renderer/platform/test_platform.ts" InMemoryStorage
```

- **In-Memory Storage**: `InMemoryStorage` uses a simple `Map` to simulate persistent settings, ensuring tests are isolated from the local filesystem [src/renderer/platform/test_platform.ts:20-61]().
- **Blob Simulation**: `TestPlatform` stores file contents for RAG and tool-use tests in a local `blobs` map [src/renderer/platform/test_platform.ts:118-175]().

**Sources:** [src/renderer/platform/test_platform.ts:1-278]()

### File Conversation Test Harness
This suite tests the AI's ability to use tools like `read_file` and `search_file_content`.

**Diagram: File Tool Execution Flow**
```mermaid
sequenceDiagram
    participant Runner as "test/integration/file-conversation/test-harness.ts" FileConversationTestRunner
    participant Context as "test/integration/file-conversation/test-harness.ts" FileConversationTestContext
    participant Model as "src/shared/models/abstract-ai-sdk.ts" AbstractAISDKModel
    participant Storage as "src/renderer/platform/test_platform.ts" TestPlatform

    Runner->>Context: loadFiles(TestFile[])
    Context->>Storage: setStoreBlob(key, content)
    Runner->>Model: chat(messages)
    Note over Model: AI decides to use tool
    Model->>Storage: getStoreBlob(storageKey)
    Storage-->>Model: content string
    Model-->>Runner: TestResult (success/fail)
```

- **Context Creation**: `FileConversationTestContext` provides a mocked environment including `TestPlatform` and `MockSentryAdapter` [test/integration/file-conversation/test-harness.ts:108-164]().
- **Message Processing**: `genMessageContext` is used within the runner to prepare messages, including handling `ATTACHMENT_FILE` markers if the model supports tool use [test/integration/file-conversation/test-harness.ts:249-258]().
- **Test Cases**: Scenarios include Plain Text Q&A, TypeScript Analysis, JSON Extraction, and Large File Handling with pagination [test/integration/file-conversation/file-conversation.test.ts:116-181]().

**Sources:** [test/integration/file-conversation/test-harness.ts:1-263](), [test/integration/file-conversation/file-conversation.test.ts:1-181]()

---

## Debugging Workflows

### AI Model Provider Debugging
When integrating new providers or debugging response issues, developers use the `model-provider.test.ts` suite.

- **Environment Variables**: API keys are loaded via `TEST_{PROVIDER}_API_KEY` mapping, e.g., `TEST_OPENAI_API_KEY` [test/integration/model-provider/model-provider.test.ts:28-30]().
- **Verification**: `runProviderTest` checks if a specific `modelId` can generate text and correctly identifies `finishReason` as `stop` [test/integration/model-provider/model-provider.test.ts:98-115]().
- **URL Normalization**: Utilities like `normalizeOpenAIApiHostAndPath` are tested to ensure proxy URLs and custom paths are handled correctly [src/shared/utils/llm_utils.test.ts:6-114]().

### UI Error Testing
For debugging the renderer process, internal tools are available:
- **Error Panels**: Components like `ErrorTestPannel` can be used to trigger specific failure states for testing global error boundaries [src/renderer/components/ErrorTestPannel.tsx]().
- **Logging**: `TestPlatform` redirects logs to the console using `appLog(level, message)` [src/renderer/platform/test_platform.ts:270-272]().

**Sources:** [src/renderer/platform/test_platform.ts:270-272](), [test/integration/model-provider/model-provider.test.ts:1-151](), [src/shared/utils/llm_utils.test.ts:1-155](), [vitest.config.ts:19]()

---

## Development Tooling Summary

| Tool | Purpose | Configuration/Command |
|------|---------|---------|
| **Vitest** | Unit & Integration Testing | `vitest.config.ts` / `npm run test` |
| **ESLint** | Static Analysis | `npm run lint` |
| **Prettier** | Code Formatting | `npm run prettier` |
| **TypeScript** | Type Checking | `npm run check` |

**Sources:** [vitest.config.ts:1-29](), [test/integration/file-conversation/file-conversation.test.ts:8]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintignore](.eslintignore)
- [.eslintrc.js](.eslintrc.js)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/custom.md](.github/ISSUE_TEMPLATE/custom.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [LICENSE](LICENSE)

</details>



This document provides guidelines for contributing code, documentation, translations, and other improvements to the Chatbox project. It covers the submission process, code standards, review workflow, and community expectations for contributors.

For information about setting up your development environment, see [8.1 Development Environment Setup](). For building the application from source, see [8.2 Building from Source](). For project structure and architectural patterns, see [8.3 Project Structure and Conventions]().

## Purpose and Scope

This page documents the process and standards for contributing to the Chatbox Community Edition repository. It includes guidelines for:

- Submitting issues and feature requests
- Creating and submitting pull requests
- Following code standards and conventions
- Understanding licensing and the Contributor Agreement

## Types of Contributions

Chatbox welcomes various forms of contribution, each following different workflows and requirements.

### Contribution Types Matrix

| Contribution Type | Template | Requires Testing | Review Process |
|------------------|----------|------------------|----------------|
| Bug Reports | `bug_report.md` | No | Triage |
| Feature Requests | `feature_request.md` | No | Discussion |
| Code Changes | `PULL_REQUEST_TEMPLATE.md` | Yes | Full Review |
| Custom Issues | `custom.md` | No | Triage |

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:1-7](), [.github/ISSUE_TEMPLATE/feature_request.md:1-7](), [.github/ISSUE_TEMPLATE/custom.md:1-7](), [.github/PULL_REQUEST_TEMPLATE.md:1-25]()

## Contribution Workflow

The following diagram illustrates the complete contribution workflow from issue identification to code merging.

### Workflow: Issue to Pull Request

```mermaid
graph TB
    subgraph "1. Issue Identification"
        [Start] --> [Search_Existing_Issues]
        [Search_Existing_Issues] -- "Not Found" --> [Choose_Template]
        [Choose_Template] -- "Bug" --> BugT["bug_report.md"]
        [Choose_Template] -- "Feature" --> FeatT["feature_request.md"]
        [Choose_Template] -- "Other" --> CustT["custom.md"]
    end
    
    subgraph "2. Development"
        BugT --> [Fork_Repo]
        FeatT --> [Fork_Repo]
        [Fork_Repo] --> [Create_Branch]
        [Create_Branch] --> [npm_install]
        [npm_install] --> [Code_Changes]
        [Code_Changes] --> [Lint_Check]
    end
    
    subgraph "3. Submission"
        [Lint_Check] --> PRT["PULL_REQUEST_TEMPLATE.md"]
        PRT --> [Sign_Contributor_Agreement]
        [Sign_Contributor_Agreement] --> [Maintainer_Review]
        [Maintainer_Review] -- "Approved" --> [Merge_to_Main]
    end
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:9-25](), [.github/ISSUE_TEMPLATE/feature_request.md:9-16](), [.github/PULL_REQUEST_TEMPLATE.md:1-25]()

## Code Style Standards

The project enforces code quality through ESLint and TypeScript to ensure consistency across the multi-platform codebase.

### ESLint Configuration
The project uses `eslint-config-erb` (Electron React Boilerplate) as a base configuration with specific TypeScript rules enabled in `.eslintrc.js` [[.eslintrc.js:1-2]]().

Key rules defined in `.eslintrc.js`:
- `@typescript-eslint/no-shadow`: Set to `error` to prevent variable shadowing [[.eslintrc.js:13-13]]().
- `@typescript-eslint/no-unused-vars`: Set to `error` to ensure clean code [[.eslintrc.js:15-15]]().
- `import/no-extraneous-dependencies`: Temporarily disabled for IDE compatibility [[.eslintrc.js:6-6]]().

The parser is configured to use `./tsconfig.json` and supports ECMAScript 2020 [[.eslintrc.js:17-23]]().

### Ignored Patterns
Certain directories are excluded from linting via `.eslintignore`, including build artifacts and dependency folders:
- `node_modules` [[.eslintignore:19-19]]()
- `release/app/dist` and `release/build` [[.eslintignore:24-25]]()
- `.erb/dll` [[.eslintignore:26-26]]()
- Auto-generated CSS definition files (`*.css.d.ts`, `*.scss.d.ts`) [[.eslintignore:30-32]]()

Sources: [.eslintrc.js:1-37](), [.eslintignore:1-36]()

## Pull Request Process

### PR Submission Requirements
When opening a Pull Request, contributors must fill out the provided template which includes:
1. **Description**: Detailed explanation of changes and their purpose [[.github/PULL_REQUEST_TEMPLATE.md:1-4]]().
2. **Screenshots**: Optional visual evidence for UI changes [[.github/PULL_REQUEST_TEMPLATE.md:9-11]]().
3. **Contributor Agreement**: Mandatory confirmation of terms [[.github/PULL_REQUEST_TEMPLATE.md:13-25]]().

### Contributor Agreement
By submitting a PR, you agree to the following specific terms:
- I agree to contribute all code submitted in this PR to the open-source community edition licensed under **GPLv3** and the proprietary official edition without compensation [[.github/PULL_REQUEST_TEMPLATE.md:17-17]]().
- I grant the official edition development team the rights to freely use, modify, and distribute this code, including for commercial purposes [[.github/PULL_REQUEST_TEMPLATE.md:18-18]]().
- I confirm that this code is my original work, or I have obtained appropriate authorization [[.github/PULL_REQUEST_TEMPLATE.md:19-19]]().

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-25]()

## License and Copyright

Chatbox Community Edition is distributed under the **GNU General Public License v3.0**. 

### Key GPLv3 Provisions
- **Freedom to Share**: You have the freedom to distribute copies of free software [[LICENSE:23-24]]().
- **Source Code Access**: Recipients of the software must be able to obtain the source code [[LICENSE:34-37]]().
- **No Warranty**: The software is provided "as is" without warranty [[LICENSE:44-45]]().
- **Copyleft**: If you modify the program and distribute it, the modified version must also be licensed under GPLv3 [[LICENSE:31-32]]().

### Licensing Logic
The relationship between the code and its legal status is mapped below:

```mermaid
graph LR
    subgraph "Code Entity Space"
        CODE["Source Code (.ts, .tsx)"]
        PR["PULL_REQUEST_TEMPLATE.md"]
        LIC["LICENSE"]
    end

    subgraph "Legal/Natural Space"
        GPL["GPLv3 Open Source"]
        PROP["Proprietary Official Edition"]
        CA["Contributor Agreement"]
    end

    CODE -- "Governed by" --> LIC
    LIC -- "Implements" --> GPL
    PR -- "Contains" --> CA
    CA -- "Grants rights to" --> PROP
    CA -- "Releases under" --> GPL
```

Sources: [LICENSE:1-75](), [.github/PULL_REQUEST_TEMPLATE.md:13-21]()

## Issue Reporting Guidelines

### Bug Reports
Use the `[BUG]` title prefix [[.github/ISSUE_TEMPLATE/bug_report.md:4-4]](). Reports should include:
- **Steps to Reproduce**: Detailed numbered list [[.github/ISSUE_TEMPLATE/bug_report.md:12-19]]().
- **Expected vs. Actual Results**: Clear descriptions of behavior [[.github/ISSUE_TEMPLATE/bug_report.md:20-24]]().
- **Environment details**: Operating System and Application Version [[.github/ISSUE_TEMPLATE/bug_report.md:29-33]]().

### Feature Requests
Use the `[Feature]` title prefix [[.github/ISSUE_TEMPLATE/feature_request.md:4-4]](). Requests should include:
- **Problem Description**: Why the current software is frustrating [[.github/ISSUE_TEMPLATE/feature_request.md:9-11]]().
- **Proposed Solution**: Clear description of the desired function [[.github/ISSUE_TEMPLATE/feature_request.md:12-14]]().

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:1-66](), [.github/ISSUE_TEMPLATE/feature_request.md:1-28]()

## Summary of Contribution Standards

| Category | Standard / Requirement | Code Pointer |
|----------|------------------------|--------------|
| **License** | GPLv3 | [LICENSE:1-2]() |
| **Linter** | ESLint with TypeScript | [.eslintrc.js:3-3]() |
| **Agreement** | Mandatory PR Checkbox | [.github/PULL_REQUEST_TEMPLATE.md:24-25]() |
| **Templates** | GitHub Issue/PR Templates | [.github/ISSUE_TEMPLATE/]() |

Sources: [LICENSE:1-2](), [.eslintrc.js:3-3](), [.github/PULL_REQUEST_TEMPLATE.md:24-25]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src/renderer/components/icons/ProviderIcon.tsx](src/renderer/components/icons/ProviderIcon.tsx)
- [src/renderer/i18n/locales/de/translation.json](src/renderer/i18n/locales/de/translation.json)
- [src/renderer/i18n/locales/en/translation.json](src/renderer/i18n/locales/en/translation.json)
- [src/renderer/i18n/locales/fr/translation.json](src/renderer/i18n/locales/fr/translation.json)
- [src/renderer/i18n/locales/ja/translation.json](src/renderer/i18n/locales/ja/translation.json)
- [src/renderer/i18n/locales/ko/translation.json](src/renderer/i18n/locales/ko/translation.json)
- [src/renderer/i18n/locales/ru/translation.json](src/renderer/i18n/locales/ru/translation.json)
- [src/renderer/i18n/locales/zh-Hans/translation.json](src/renderer/i18n/locales/zh-Hans/translation.json)
- [src/renderer/i18n/locales/zh-Hant/translation.json](src/renderer/i18n/locales/zh-Hant/translation.json)
- [src/renderer/packages/context-management/compaction.ts](src/renderer/packages/context-management/compaction.ts)
- [src/renderer/packages/context-management/context-builder.ts](src/renderer/packages/context-management/context-builder.ts)
- [src/renderer/packages/context-management/index.ts](src/renderer/packages/context-management/index.ts)
- [src/renderer/packages/mcp/controller.ts](src/renderer/packages/mcp/controller.ts)
- [src/renderer/packages/model-calls/stream-text.ts](src/renderer/packages/model-calls/stream-text.ts)
- [src/renderer/packages/model-calls/toolsets/file.ts](src/renderer/packages/model-calls/toolsets/file.ts)
- [src/renderer/packages/model-calls/toolsets/knowledge-base.ts](src/renderer/packages/model-calls/toolsets/knowledge-base.ts)
- [src/renderer/packages/token.test.ts](src/renderer/packages/token.test.ts)
- [src/renderer/packages/token.tsx](src/renderer/packages/token.tsx)
- [src/renderer/stores/chatStore.ts](src/renderer/stores/chatStore.ts)
- [src/renderer/stores/session/generation.ts](src/renderer/stores/session/generation.ts)
- [src/renderer/stores/session/stream-chunk-processor.test.ts](src/renderer/stores/session/stream-chunk-processor.test.ts)
- [src/renderer/stores/session/stream-chunk-processor.ts](src/renderer/stores/session/stream-chunk-processor.ts)
- [src/renderer/stores/sessionActions.ts](src/renderer/stores/sessionActions.ts)
- [src/shared/models/abstract-ai-sdk.ts](src/shared/models/abstract-ai-sdk.ts)
- [src/shared/models/index.ts](src/shared/models/index.ts)
- [src/shared/models/types.ts](src/shared/models/types.ts)
- [src/shared/providers/index.ts](src/shared/providers/index.ts)
- [src/shared/types.ts](src/shared/types.ts)
- [src/shared/types/provider.ts](src/shared/types/provider.ts)
- [team-sharing/README-CN.md](team-sharing/README-CN.md)
- [team-sharing/README.md](team-sharing/README.md)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used within the Chatbox application. It serves as a reference for onboarding engineers to understand the internal nomenclature and how these concepts map to specific code entities.

## Core Domain Concepts

### Session
A **Session** is the top-level container for a conversation or a specific task (like image generation). It holds configuration settings (model, provider) and a collection of message threads.
*   **Implementation**: Sessions are categorized by types such as `chat` or `picture` [src/shared/types.ts:24-29]().
*   **Data Structure**: Defined in the session types, including metadata like `id`, `name`, and `settings` [src/shared/types/session.ts:1-50]().
*   **Code Pointers**: 
    *   `src/renderer/stores/session/crud.ts` (CRUD operations) [src/renderer/stores/sessionActions.ts:2-12]()
    *   `src/renderer/stores/sessionActions.ts` (Public API for sessions) [src/renderer/stores/sessionActions.ts:1-55]()

### Thread
A **Thread** represents a single linear branch of conversation within a Session. Chatbox supports "forking" conversations, where a single session can contain multiple threads branching from different points in the history.
*   **Implementation**: Threads contain a list of `messages` and `compactionPoints` [src/shared/types.ts:146-177]().
*   **Code Pointers**:
    *   `src/renderer/stores/session/threads.ts` [src/renderer/stores/sessionActions.ts:43-54]()
    *   `src/renderer/stores/session/forks.ts` [src/renderer/stores/sessionActions.ts:15-16]()

### Provider
A **Provider** is an external AI service (e.g., OpenAI, Anthropic, Ollama) or the internal "Chatbox AI" service. Each provider has a unique implementation for handling API requests and streaming.
*   **Implementation**: Abstracted via `AbstractAISDKModel` which uses the Vercel AI SDK patterns [src/shared/models/abstract-ai-sdk.ts:1-50]().
*   **Code Pointers**:
    *   `src/shared/providers/index.ts` (Provider registry)
    *   `src/renderer/packages/model-calls/` (Provider-specific logic)

### Copilot
A **Copilot** is a pre-configured AI persona with a specific system prompt, model settings, and avatar. Users can "Add to My Copilots" to quickly start specialized conversations.
*   **Implementation**: Managed via the `CopilotDetail` interface [src/shared/types.ts:84-100]().
*   **Code Pointers**:
    *   `src/shared/types.ts` (CopilotDetail definition)
    *   `src/renderer/i18n/locales/en/translation.json` (UI strings for Copilots) [src/renderer/i18n/locales/en/translation.json:45-45]()

---

## Technical Terms & Jargon

### Artifacts
**Artifacts** are special UI components rendered within the chat interface for non-textual AI outputs, such as code snippets, Mermaid diagrams, or LaTeX equations.
*   **Code Pointers**:
    *   `src/renderer/i18n/locales/zh-Hans/translation.json` (References to artifacts rendering) [src/renderer/i18n/locales/zh-Hans/translation.json:100-110]()

### MCP (Model Context Protocol)
The **Model Context Protocol** is an open standard that allows AI models to interact with local or remote tools and data sources. Chatbox acts as an MCP Host.
*   **Code Pointers**:
    *   `src/renderer/packages/mcp/controller.ts` (MCP logic)
    *   `package.json:77-77` (`@ai-sdk/mcp` dependency)

### Context Compaction
A process where the conversation history is summarized or truncated to fit within the model's token limits while preserving essential information.
*   **Implementation**: Uses `compactionPoints` within a thread to track where history was summarized [src/shared/types.ts:154-177]().
*   **Code Pointers**:
    *   `src/renderer/packages/context-management/compaction.ts`
    *   `src/renderer/stores/session/threads.ts` (`compressAndCreateThread`) [src/renderer/stores/sessionActions.ts:45-45]()

### Knowledge Base (RAG)
The **Knowledge Base** system implements Retrieval-Augmented Generation. It allows users to upload documents which are then parsed, embedded, and searched to provide context to the AI.
*   **Implementation**: Involves `KnowledgeBase`, `KnowledgeBaseFile`, and `KnowledgeBaseSearchResult` types [src/shared/types.ts:185-220]().
*   **Code Pointers**:
    *   `src/renderer/packages/model-calls/toolsets/knowledge-base.ts`
    *   `src/shared/types.ts` (RAG type definitions)

---

## Mapping: Natural Language to Code Entity

### Diagram: Conversation Data Hierarchy
This diagram bridges the user's concept of a "Chat" to the underlying code entities.

```mermaid
graph TD
    subgraph "User Concept Space"
        UserChat["A Chat Session"]
        UserBranch["A Branch/Fork"]
        UserMsg["A Message"]
    end

    subgraph "Code Entity Space (src/shared/types.ts)"
        Session["Session Object"]
        Thread["SessionThread"]
        Message["Message Object"]
        ContentPart["ContentPart"]
    end

    UserChat -.-> Session
    Session --> Thread
    UserBranch -.-> Thread
    Thread --> Message
    UserMsg -.-> Message
    Message --> ContentPart
```
**Sources:** [src/shared/types.ts:1-10](), [src/shared/types.ts:142-180](), [src/renderer/stores/sessionActions.ts:1-55]()

### Diagram: AI Interaction Flow
This diagram maps the process of "Sending a Message" to the internal classes and functions responsible for the execution.

```mermaid
graph LR
    subgraph "UI Space"
        Input["InputBox Component"]
        Submit["submitNewUserMessage"]
    end

    subgraph "Logic Space"
        Gen["generate (session/generation.ts)"]
        Stream["streamText (model-calls/stream-text.ts)"]
        SDK["AbstractAISDKModel"]
    end

    subgraph "External"
        API["AI Provider API"]
    end

    Input -- "User Clicks Send" --> Submit
    Submit -- "Triggers (session/messages.ts)" --> Gen
    Gen -- "Calls (session/generation.ts)" --> Stream
    Stream -- "Uses (model-calls/stream-text.ts)" --> SDK
    SDK -- "HTTP Request (abstract-ai-sdk.ts)" --> API
```
**Sources:** [src/renderer/stores/sessionActions.ts:17-35](), [src/renderer/packages/model-calls/stream-text.ts:1-10](), [src/shared/models/abstract-ai-sdk.ts:1-30]()

---

## Configuration & Settings Glossary

| Term | Code Key / Type | Description |
| :--- | :--- | :--- |
| **API Provider** | `ModelProviderEnum` | Enum representing supported AI backends (OpenAI, Claude, etc.) [src/shared/types/provider.ts:1-20](). |
| **Message Role** | `MessageRoleEnum` | Defines if a message is from `user`, `assistant`, or `system` [src/shared/types.ts:31-38](). |
| **Token Count** | `TokenCountMap` | A mapping of model IDs to their respective token usage in a message [src/shared/types.ts:9-16](). |
| **Knowledge Provider** | `KnowledgeBaseProviderMode` | Toggle between `chatbox-ai` (cloud) and `custom` (local/own) RAG backends [src/shared/types.ts:183-191](). |
| **Export Format** | `ExportChatFormat` | Supported export types: `Markdown`, `TXT`, `HTML` [src/shared/types.ts:22-23](). |

**Sources:** [src/shared/types.ts:1-232](), [src/shared/types/session.ts:1-50]()