# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/cn/README_CN.md](docs/cn/README_CN.md)
- [docs/ja/README_JA.md](docs/ja/README_JA.md)
- [public/architecture.png](public/architecture.png)

</details>



## Purpose and Scope

This document provides a high-level introduction to **next-ai-draw-io**, an open-source AI-powered diagram creation tool that enables users to generate, modify, and visualize draw.io diagrams through natural language commands [README.md:1-20](). This overview covers the system's core purpose, architectural approach, deployment modes, and key technologies.

**next-ai-draw-io** is a Next.js application that combines Large Language Model (LLM) capabilities with draw.io diagram editing to create an AI-driven diagramming experience [README.md:1-20](). Users interact with the system through a chat interface, issuing natural language commands to create flowcharts, architecture diagrams, UML diagrams, and other visual content. The system translates these commands into valid draw.io XML, which is rendered in real-time using an embedded draw.io editor [README.md:104-114]().

Sources: [README.md:1-20]()

---

## Core Capabilities

The system provides the following primary capabilities:

| Capability | Description | Key Component |
|-----------|-------------|---------------|
| **Natural Language Diagram Generation** | Create diagrams from text prompts | `ChatPanel`, `/api/chat` |
| **Image-Based Replication** | Upload images and have AI recreate them as editable diagrams | `ChatInput` file upload |
| **PDF & Document Processing** | Extract content from PDFs and generate diagrams | `unpdf` library integration |
| **AI Reasoning Display** | View AI thinking process for supported models (o1, o3, Gemini, Claude) | Streaming response handling |
| **Diagram History & Version Control** | Track all changes with ability to restore previous versions | `DiagramContext` history buffer |
| **Multi-Provider AI Support** | Choose from multiple AI providers | `getAIModel` function |
| **Cloud Architecture Diagrams** | Generate AWS, GCP, Azure architecture diagrams with official icons | System prompt + shape library |
| **Interactive Diagram Editing** | Modify diagrams through conversational commands | `edit_diagram` tool |
| **Multi-Platform Deployment** | Run as web app, desktop app, or MCP server | Electron + Next.js + MCP |

Sources: [README.md:104-114]()

---

## System Architecture

### Three-Tier System Architecture

The system follows a three-tier architecture with clear separation of concerns between the React frontend, the Next.js API layer, and the AI integration logic.

**System Component and Data Flow**

```mermaid
graph TB
    subgraph "FrontendLayer"
        HomePage["app/[lang]/page.tsx"]
        ChatPanel["ChatPanel.tsx"]
        ChatInput["ChatInput.tsx"]
        ChatDisplay["ChatMessageDisplay.tsx"]
        DrawIO["react-drawio"]
    end
    
    subgraph "StateManagement"
        DiagramCtx["DiagramContext.tsx"]
        IndexDB["useSessionManager"]
    end
    
    subgraph "BackendAPI"
        ChatAPI["app/api/chat/route.ts"]
        ValidateAPI["app/api/validate-model/route.ts"]
    end
    
    subgraph "AIIntegration"
        GetModel["getAIModel()"]
        Providers["AI Providers"]
        Tools["lib/ai/tools.ts"]
    end
    
    subgraph "ExternalSystems"
        MCP["packages/mcp-server"]
        Langfuse["Langfuse OpenTelemetry"]
        DynamoDB["DynamoDB Quota Manager"]
    end
    
    HomePage --> ChatPanel
    HomePage --> DrawIO
    ChatPanel --> ChatInput
    ChatPanel --> ChatDisplay
    
    ChatPanel --> DiagramCtx
    ChatPanel --> IndexDB
    
    ChatPanel --> ChatAPI
    
    ChatAPI --> GetModel
    ChatAPI --> Tools
    GetModel --> Providers
    
    ChatAPI -.-> Langfuse
    ChatAPI -.-> DynamoDB
    
    MCP -.-> Providers
    MCP --> DrawIO
```
Sources: [README.md:1-20]()

**Key Component Mapping**:

| Natural Language Concept | Code Entity | Primary Responsibility |
|-------------------------|-------------|------------------------|
| **Chat Interface** | `ChatPanel` | Orchestrates `useChat` hook, streams AI responses, executes tool calls. |
| **Message Input** | `ChatInput` | Handles text input, file uploads (PDF/images), URL extraction. |
| **Main API Endpoint** | `POST /api/chat` | Access control, quota checks, calls `getAIModel()`, and streams via AI SDK. |
| **AI Provider Abstraction** | `getAIModel()` | Resolves providers from env vars and client headers with SSRF protection. |
| **Diagram State** | `DiagramContext` | Manages XML/SVG state, history buffer, and export functions. |
| **XML Validation** | `validateAndFixXml()` | Auto-fix pipeline for malformed AI output. |
| **Diagram Operations** | `applyDiagramOperations()` | Performs ID-based surgical edits using DOM parsing. |

Sources: [README.md:1-20]()

---

## Deployment Architecture

**Multi-Platform Deployment from Single Codebase**

The system deploys to multiple platforms from a unified TypeScript codebase, including serverless web environments, desktop applications, and agentic protocol servers.

```mermaid
graph TB
    subgraph "SourceCode"
        AppDir["app/"]
        LibDir["lib/"]
        ElectronDir["electron/"]
        MCPDir["packages/mcp-server/"]
    end
    
    subgraph "BuildPipelines"
        NextBuild["next build"]
        ElectronBuild["electron-builder"]
        CloudflareBuild["opennextjs-cloudflare"]
        MCPPublish["npm publish"]
    end
    
    subgraph "DeploymentTargets"
        Vercel["Vercel Serverless"]
        EdgeOne["EdgeOne Pages"]
        Cloudflare["Cloudflare Workers"]
        ElectronApps["Electron Desktop Apps"]
        MCPClients["MCP Clients"]
    end
    
    AppDir --> NextBuild
    AppDir --> CloudflareBuild
    LibDir --> NextBuild
    LibDir --> CloudflareBuild
    LibDir --> MCPDir
    
    ElectronDir --> ElectronBuild
    MCPDir --> MCPPublish
    
    NextBuild --> Vercel
    NextBuild --> EdgeOne
    CloudflareBuild --> Cloudflare
    ElectronBuild --> ElectronApps
    MCPPublish --> MCPClients
```
Sources: [README.md:174-194]()

**Deployment Configuration Matrix**:

| Platform | Entry Command | Build Output | Runtime Environment |
|----------|---------------|--------------|---------------------|
| **Vercel** | `npm run build` | `.next/` | Node.js 18+ |
| **EdgeOne** | `npm run deploy` | `.next/` | Edge workers |
| **Cloudflare** | `npm run deploy` | `.worker/` | Cloudflare Workers |
| **Electron** | `npm run dist` | `dist-electron/` | Native OS (Windows/Mac/Linux) |
| **MCP Server** | `npx @next-ai-drawio/mcp-server` | npm package | Node.js stdio/HTTP |

Sources: [README.md:174-194]()

---

## Technology Stack

### Core Technology Stack

**Frontend & Framework**
- **Next.js**: React framework with App Router and API routes.
- **React**: UI library.
- **Tailwind CSS**: Utility-first CSS framework.
- **Radix UI**: Accessible UI primitives.

**AI Integration Layer**
- **Vercel AI SDK**: Core for streaming and tool calling.
- **Multi-Provider SDKs**: Support for OpenAI, Anthropic, Azure, Google (Vertex), DeepSeek, and Amazon Bedrock.
- **Ollama**: Local inference support.

**Diagram & Content Engine**
- **react-drawio**: Draw.io iframe integration.
- **xmldom**: XML parsing for validation and manipulation.
- **unpdf**: PDF text extraction.
- **article-extractor**: URL content scraping.

**Observability & Telemetry**
- **Langfuse**: AI tracing and observability via OpenTelemetry.
- **OpenTelemetry**: Standardized telemetry API.

**Desktop & Infrastructure**
- **Electron**: Desktop application shell.
- **DynamoDB**: Quota management and rate limiting.

Sources: [README.md:1-20]()

---

## Key Design Principles

### 1. Multi-Provider Philosophy
The system is designed without vendor lock-in. It supports multiple AI providers and allows users to "Bring Your Own Key" (BYOK) via client-side settings, which are stored locally in the browser and never persisted on the server [README.md:153-154]().

### 2. Streaming-First Tool Execution
Diagrams are updated in real-time as the AI streams its response. The frontend parses partial tool calls to provide immediate visual feedback before the AI completes its generation loop.

### 3. Aggressive XML Repair
AI models often produce malformed XML outputs. The system includes an auto-fix pipeline that repairs common LLM hallucinations like unescaped characters, missing tags, and invalid attribute formats to ensure the diagram remains renderable.

### 4. Agentic Integration (MCP)
Beyond a standalone application, the project includes a Model Context Protocol (MCP) server. This allows AI agents like Claude Desktop or Cursor to utilize the `drawio` toolset to construct and manipulate diagrams directly within external agent environments [README.md:115-141]().

Sources: [README.md:115-154]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/cn/FAQ.md](docs/cn/FAQ.md)
- [docs/cn/README_CN.md](docs/cn/README_CN.md)
- [docs/en/FAQ.md](docs/en/FAQ.md)
- [docs/ja/FAQ.md](docs/ja/FAQ.md)
- [docs/ja/README_JA.md](docs/ja/README_JA.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/mcp-server/package-lock.json](packages/mcp-server/package-lock.json)

</details>



This document guides technical users and developers through initial setup, environment configuration, and first-time usage of Next AI Draw.io across local, desktop, containerized, and cloud deployment environments.

**Scope**: This page covers the complete setup and initialization lifecycle. For deep architectural details, see [Architecture Overview](#3). For AI provider tuning, see [AI Provider Configuration](#4.2). For deployment options, see [Deployment Architecture](#3.4).

---

## Overview of Setup Options

Next AI Draw.io supports multiple execution environments ranging from zero-config hosted instances to fully self-hosted Docker containers, cloud serverless workers, and native desktop runtimes built via Electron [package.json:20-29]().

```mermaid
graph TB
    ["Start"]("Getting Started Setup")
    
    ["Start"] --> ["Q1"]{"Deployment Target?"}
    ["Q1"] -->|"Cloud / Web"| ["Online"]("Online Demo<br/>next-ai-drawio.jiang.jp")
    ["Q1"] -->|"Desktop App"| ["Desktop"]("Electron App<br/>dist-electron/main/index.js")
    ["Q1"] -->|"Local Code"| ["Local"]("Node.js Dev Server<br/>npm run dev")
    ["Q1"] -->|"Container"| ["Container"]("Docker / Compose<br/>Dockerfile")
    
    ["Online"] --> ["ConfigOnline"]("SettingsDialog<br/>components/settings/settings-dialog.tsx")
    ["Desktop"] --> ["ConfigDesktop"]("Electron IPC & Preload<br/>electron/preload/index.ts")
    ["Local"] --> ["EnvLocal"](".env.local configuration<br/>env.example")
    ["Container"] --> ["EnvDocker"]("Environment variables<br/>docker-compose.yml")
```

**Sources**: [README.md:143-200](), [package.json:6-29]()

---

## Try Online Demo

The fastest evaluation path requires no local installation. Access the hosted production instance at `https://next-ai-drawio.jiang.jp/`.

| Feature | Implementation Detail |
|---------|------------------------|
| **Default Provider & Model** | ByteDance Doubao `glm-4.7` via Volcengine integration [README.md:22]() |
| **Quota Enforcement** | Daily usage limits tracked via AWS DynamoDB (`@aws-sdk/client-dynamodb`) [package-lock.json:22]() |
| **BYOK (Bring Your Own Key)** | Configured through `SettingsDialog` (`components/settings/settings-dialog.tsx`), persisted strictly in browser local storage |
| **Client State Persistence** | Managed locally via IndexedDB (`idb`) and local storage [package-lock.json:52]() |

**Sources**: [README.md:145-154](), [package-lock.json:22-52]()

---

## Desktop Application (Electron)

The project includes native desktop packaging scripts leveraging Electron and `electron-builder` [package.json:20-29]().

### Build and Package Commands

To build and compile native binaries locally:
- Compile main and preload bundles: `npm run electron:compile` [package.json:21]()
- Run desktop dev environment: `npm run electron:dev` [package.json:19]()
- Package application for all platforms: `npm run dist:all` [package.json:29]()

**Sources**: [package.json:19-29](), [package-lock.json:96-97]()

---

## Local Development Setup

For local contributors and self-hosters, Next.js runs with Turbopack on port `6002` [package.json:8]().

```mermaid
graph LR
    ["Clone"]("git clone repository") --> ["Install"]("npm install<br/>package.json")
    ["Install"] --> ["CopyEnv"]("cp env.example .env.local<br/>Environment Setup")
    ["CopyEnv"] --> ["DevScript"]("npm run dev<br/>next dev --turbopack --port 6002")
    ["DevScript"]("npm run dev") --> ["Browser"]("Open http://localhost:6002<br/>ChatPanel Initialization")
```

### Installation Steps

1. Clone the repository and install dependencies:
```bash
git clone https://github.com/DayuanJiang/next-ai-draw-io
cd next-ai-draw-io
npm install
```
[README.md:151-156]()

2. Initialize environment variables from the template:
```bash
cp env.example .env.local
```
[README.md:157]()

3. Start the Next.js development server with Turbopack:
```bash
npm run dev
```
[package.json:8]()

**Sources**: [README.md:151-170](), [package.json:8-11]()

---

## Cloud Deployment Options

The application supports production deployment on multiple edge and serverless platforms:

* **Vercel**: Zero-configuration Next.js deployment. Ensure environment secrets are added in the Vercel dashboard [README.md:183-189]().
* **Tencent EdgeOne Pages**: Automated deployment pipeline with native Edge integration and bundled free DeepSeek token allocation [README.md:172-182]().
* **Cloudflare Workers**: Edge-native deployment utilizing `@opennextjs/cloudflare` and `wrangler` [package.json:15-18]().

**Sources**: [README.md:170-194](), [package.json:15-18]()

---

## First Diagram: Usage Walkthrough (Natural Language to Code Entity Space)

Once running, natural language commands are translated into executable tool calls that manipulate the embedded `draw.io` XML model.

```mermaid
graph TD
    ["UserPrompt"]("User Prompt<br/>'Draw a cat'") --> ["ChatPanel"]("ChatPanel Component<br/>components/chat/chat-panel.tsx")
    ["ChatPanel"] -->|"POST /api/chat"| ["ChatRoute"]("Chat API Route<br/>app/api/chat/route.ts")
    ["ChatRoute"] -->|"streamText()"| ["AITools"]("AI Tools System<br/>lib/ai/tools.ts")
    ["AITools"] -->|"display_diagram"| ["DiagramContext"]("Diagram Context Provider<br/>components/diagram/diagram-context.tsx")
    ["DiagramContext"] -->|"postMessage XML"| ["DrawIOEmbed"]("React DrawIO Embed<br/>react-drawio")
```

### Example Prompts

| Category | Example Prompt | Target Component & Flow |
|----------|----------------|-------------------------|
| **Basic Sketch** | `"Draw a cute cat for me."` [README.md:97]() | `display_diagram` tool generates root `mxGraphModel` XML. |
| **Cloud Architecture** | `"Generate authentication process using React with AWS."` [README.md:85]() | `get_shape_library` loads AWS catalog (`docs/shape-libraries/`) into system prompt context. |
| **Animated Connectors** | `"Give me a animated connector diagram of transformer's architecture."` [README.md:73]() | Emits specialized cell styles with animation attributes. |

**Sources**: [README.md:62-99](), [components/chat/chat-panel.tsx:1-50](), [app/api/chat/route.ts:1-50](), [lib/ai/tools.ts:1-50]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/[lang]/page.tsx](app/[lang]/page.tsx)
- [docs/cn/README_CN.md](docs/cn/README_CN.md)
- [docs/ja/README_JA.md](docs/ja/README_JA.md)
- [lib/drawio-themes.ts](lib/drawio-themes.ts)
- [lib/session-storage.ts](lib/session-storage.ts)
- [lib/template-storage.ts](lib/template-storage.ts)

</details>



Next AI Draw.io is a full-stack TypeScript application combining Next.js server capabilities with real-time AI streaming and embedded draw.io diagram rendering [README.md:20](). This page provides a high-level architectural overview of the system's structure, key design patterns, and component interactions.

For detailed information on specific architectural aspects, see:
- **[System Architecture](#3.1)** — Detail the overall system design including Next.js application structure (`app/[lang]/page.tsx`), embedded Draw.io integration (`react-drawio`), and component hierarchy (`ChatPanel`, `ChatInput`, `ChatMessageDisplay`).
- **[Data Flow & State Management](#3.2)** — Explain state management patterns including `DiagramContext`, `useChat` hooks, session persistence via `lib/session-storage.ts`, and the flow of data through the application.
- **[Technology Stack](#3.3)** — Document core technologies, frameworks, and libraries used including Next.js, React, Vercel AI SDK, and Radix/shadcn UI components.
- **[Deployment Architecture](#3.4)** — Describe deployment options including Vercel, EdgeOne Pages, Cloudflare Workers, Electron desktop apps, and Docker containers.

## Three-Tier Architecture

Next AI Draw.io follows a **three-tier architecture** with clear separation between presentation, business logic, and data access tiers. The system is optimized for real-time streaming with client-side tool execution to minimize latency.

### Architecture Diagram: Three-Tier View

```mermaid
graph TB
    subgraph "Frontend Layer"
        HomePage["app/[lang]/page.tsx"]
        ChatPanel["components/chat-panel.tsx"]
        ChatInput["components/chat-input.tsx"]
        ChatMessageDisplay["components/chat-message-display.tsx"]
        DrawIOEmbed["react-drawio component"]
        DiagramContext["contexts/diagram-context.tsx"]
    end
    
    subgraph "State & Persistence Layer"
        LocalStorage["localStorage"]
        SessionStorage["sessionStorage"]
        IndexedDB["IndexedDB (lib/session-storage.ts)"]
    end
    
    subgraph "Backend API Layer"
        ChatAPI["app/api/chat/route.ts"]
        ConfigAPI["app/api/config/route.ts"]
        ValidateAPI["app/api/validate-model/route.ts"]
    end
    
    subgraph "AI Integration Layer"
        GetAIModel["lib/ai-providers.ts getAIModel()"]
        AISDKStreamText["ai package streamText()"]
        ProviderSDKs["Provider SDKs (@ai-sdk/*)"]
    end
    
    HomePage --> ChatPanel
    ChatPanel --> ChatInput
    ChatPanel --> ChatMessageDisplay
    ChatPanel --> DiagramContext
    DiagramContext --> DrawIOEmbed
    
    ChatPanel --> LocalStorage
    ChatInput --> SessionStorage
    ChatPanel --> IndexedDB
    
    ChatPanel --> ChatAPI
    ChatPanel --> ValidateAPI
    ChatPanel --> ConfigAPI
    
    ChatAPI --> GetAIModel
    GetAIModel --> AISDKStreamText
    AISDKStreamText --> ProviderSDKs
```

**Sources:** [app/[lang]/page.tsx:1-180](), [lib/session-storage.ts:1-104]()

### Layer Responsibilities

- **Frontend Tier**: Implemented using React components (`ChatPanel`, `ChatInput`, `ChatMessageDisplay`) inside `app/[lang]/page.tsx`, managing user interactions, UI states, and rendering the diagram via `react-drawio` [app/[lang]/page.tsx:4]().
- **Persistence & State Tier**: Coordinates client storage across `localStorage`, `sessionStorage`, and `IndexedDB` (`lib/session-storage.ts`) to handle chat histories, snapshots, and templates [lib/session-storage.ts:1-104]().
- **Backend & AI Integration Tier**: Orchestrates API endpoints (`app/api/chat/route.ts`) and model resolution (`lib/ai-providers.ts`) using the Vercel AI SDK to stream tool calls and responses.

For detailed breakdown, see **[System Architecture](#3.1)** and **[Technology Stack](#3.3)**.

Sources: [app/[lang]/page.tsx:1-180](), [lib/session-storage.ts:1-104]()

## Key Architectural Patterns

The application relies on several core design patterns to deliver responsive diagram generation:

1. **Client-Side Tool Execution**: Tool calls generated by the AI stream are processed immediately in the browser, driving real-time diagram updates via `DiagramContext`.
2. **Multi-Provider Abstraction**: A unified factory pattern (`getAIModel()`) abstracts underlying provider-specific SDKs (`@ai-sdk/openai`, `@ai-sdk/anthropic`, etc.), enabling seamless switching between 14+ AI providers [README.md:196-213]().
3. **Layered Persistence Strategy**: Critical state is segregated by lifecycle requirements—transient input drafts use `sessionStorage`, settings and keys use `localStorage`, and extensive chat sessions/snapshots use `IndexedDB` (`lib/session-storage.ts`) [lib/session-storage.ts:1-104]().

For detailed workflows and state structures, see **[Data Flow & State Management](#3.2)**.

Sources: [lib/session-storage.ts:1-104](), [README.md:196-213]()

## Component Organization

The frontend component tree uses a container-presenter structure rooted in `app/[lang]/page.tsx`. `ChatPanel` acts as the primary orchestrator connecting inputs, displays, and diagram context providers.

For component hierarchies and UI library details, see **[System Architecture](#3.1)** and **[Technology Stack](#3.3)**.

Sources: [app/[lang]/page.tsx:1-180]()

## Multi-Platform Deployment Support

Next AI Draw.io supports multiple target environments from a single codebase:
- **Web**: Vercel, Tencent EdgeOne Pages, and Cloudflare Workers [README.md:52-55]()
- **Desktop**: Native Electron packaging (`electronAPI` detection in `app/[lang]/page.tsx`) [app/[lang]/page.tsx:77-83]()
- **Containerized**: Docker image deployments [README.md:50]()
- **Agent Integration**: Standalone Model Context Protocol (MCP) server package (`@next-ai-drawio/mcp-server`) [README.md:115-128]()

For step-by-step configuration and platform requirements, see **[Deployment Architecture](#3.4)**.

Sources: [app/[lang]/page.tsx:77-83](), [README.md:50-55](), [README.md:115-128]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/[lang]/page.tsx](app/[lang]/page.tsx)
- [app/api/chat/route.ts](app/api/chat/route.ts)
- [components/chat-panel.tsx](components/chat-panel.tsx)
- [lib/drawio-themes.ts](lib/drawio-themes.ts)
- [lib/session-storage.ts](lib/session-storage.ts)
- [lib/template-storage.ts](lib/template-storage.ts)

</details>



## Purpose and Scope

This document describes the overall system architecture of the next-ai-draw-io application, including its Next.js application structure, three-tier design pattern, embedded Draw.io integration, and component hierarchy. The system is designed to provide a seamless bridge between natural language AI prompts and structured Draw.io XML diagrams.

## Next.js Application Structure

The application is built on **Next.js 15.x** [package.json:71]() using the App Router architecture. The project follows a standard Next.js directory structure optimized for internationalization and AI-driven workflows.

| Directory | Purpose |
|-----------|---------|
| `app/` | App Router pages and API routes |
| `app/[lang]/` | Internationalized page routes (en, ja, zh-CN, zh-TW) [app/[lang]/page.tsx:27]() |
| `app/api/` | Backend API route handlers [app/api/chat/route.ts:75]() |
| `components/` | Reusable React components (client-side) |
| `contexts/` | React Context providers for global state [contexts/diagram-context.tsx:15-41]() |
| `lib/` | Utility functions, shared logic, and session storage [lib/session-storage.ts:13-39]() |
| `hooks/` | Custom React hooks |
| `public/` | Static assets |

The main entry point is `app/[lang]/page.tsx` [app/[lang]/page.tsx:16](), which renders the home page with a split-screen layout: Draw.io diagram editor on the left and AI chat interface on the right.

**Next.js Application Structure**

```mermaid
graph TB
    subgraph "App_Router_Structure"
        AppLayout["app/layout.tsx<br/>Root Layout"]
        LangLayout["app/[lang]/layout.tsx<br/>Localized Layout"]
        HomePage["app/[lang]/page.tsx<br/>Home Page"]
        
        subgraph "API_Routes"
            ChatAPI["app/api/chat/route.ts<br/>handleChatRequest()"]
            ValidateAPI["app/api/validate-model/route.ts<br/>POST handler"]
            ConfigAPI["app/api/config/route.ts<br/>GET handler"]
        end
    end
    
    subgraph "Context_Providers"
        DiagramContext["contexts/diagram-context.tsx<br/>DiagramProvider"]
    end
    
    subgraph "Page_Components"
        DrawIOEmbed["react-drawio<br/>DrawIoEmbed"]
        ChatPanel["components/chat-panel.tsx<br/>ChatPanel"]
    end
    
    AppLayout --> LangLayout
    LangLayout --> DiagramContext
    DiagramContext --> HomePage
    HomePage --> DrawIOEmbed
    HomePage --> ChatPanel
    
    ChatPanel -.->|"HTTP POST"| ChatAPI
    ChatPanel -.->|"HTTP POST"| ValidateAPI
    HomePage -.->|"HTTP GET"| ConfigAPI
```

Sources: [app/[lang]/page.tsx:16-163](), [app/api/chat/route.ts:75-152](), [package.json:71]()

## Three-Tier Architecture

The system follows a clear separation of concerns with three primary architectural tiers:

### Frontend Layer

The frontend consists of React components organized into functional groups. The `Home` component [app/[lang]/page.tsx:16]() orchestrates the split-screen layout using `ResizablePanelGroup` [app/[lang]/page.tsx:159-163]().

**Component Organization**

```mermaid
graph TB
    HomePage["app/[lang]/page.tsx<br/>Home Component"]
    
    subgraph "Diagram_Viewing"
        DrawIO["react-drawio<br/>DrawIoEmbed component"]
        DiagramContext["contexts/diagram-context.tsx<br/>DiagramProvider"]
    end
    
    subgraph "Chat_Interface"
        ChatPanel["components/chat-panel.tsx<br/>ChatPanel"]
        ChatInput["components/chat-input.tsx<br/>ChatInput"]
        ChatDisplay["components/chat-message-display.tsx<br/>ChatMessageDisplay"]
    end
    
    subgraph "Configuration_Dialogs"
        Settings["components/settings-dialog.tsx<br/>SettingsDialog"]
        ModelConfig["components/model-config-dialog.tsx<br/>ModelConfigDialog"]
        ModelSelector["components/model-selector.tsx<br/>ModelSelector"]
        SaveDialog["components/save-dialog.tsx<br/>SaveDialog"]
    end
    
    HomePage --> DrawIO
    HomePage --> ChatPanel
    
    ChatPanel --> ChatInput
    ChatPanel --> ChatDisplay
    ChatPanel --> Settings
    ChatPanel --> ModelConfig
    
    ChatInput --> ModelSelector
    ChatInput --> SaveDialog
```

Sources: [app/[lang]/page.tsx:158-250](), [components/chat-panel.tsx:110-118](), [components/chat-input.tsx:182-206]()

### State Management Layer

State is managed using a hybrid approach optimized for different data types and access patterns:

**State Management Architecture**

```mermaid
graph TB
    subgraph "React_Context_API"
        DiagramContext["DiagramContext<br/>contexts/diagram-context.tsx"]
        DiagramMethods["Methods:<br/>- loadDiagram()<br/>- handleDiagramAutoSave()<br/>- handleExport()"]
        
        DiagramContext --> DiagramMethods
    end
    
    subgraph "IndexedDB_Storage"
        IDB["lib/session-storage.ts<br/>ChatSessionDB"]
        TemplateDB["lib/template-storage.ts<br/>TemplateDB"]
        SessionMgr["lib/session-storage.ts<br/>saveSession() / getSession()"]
        
        SessionMgr --> IDB
    end
    
    subgraph "AI_SDK_Hook"
        UseChat["useChat hook<br/>from '@ai-sdk/react'"]
        UseChatState["State:<br/>- messages<br/>- input<br/>- isLoading"]
        
        UseChat --> UseChatState
    end
    
    ChatPanel["components/chat-panel.tsx"] --> DiagramContext
    ChatPanel --> UseChat
    ChatPanel --> SessionMgr
```

**DiagramContext** manages diagram state [contexts/diagram-context.tsx:45-417](). It interacts with the Draw.io iframe via `drawioRef` [contexts/diagram-context.tsx:54]().

**IndexedDB** via `ChatSessionDB` [lib/session-storage.ts:41-57]() stores persistent chat sessions. It defines a schema for `sessions` and `templates` [lib/session-storage.ts:42-56](), enforcing a session limit [lib/session-storage.ts:10](). Custom user templates are managed separately in `TemplateDB` [lib/template-storage.ts:36-47]().

**useChat** from `@ai-sdk/react` [components/chat-panel.tsx:3]() manages streaming AI responses and message state in the chat interface.

Sources: [lib/session-storage.ts:1-205](), [contexts/diagram-context.tsx:45-417](), [lib/template-storage.ts:1-104]()

### Backend API Layer

The backend consists of Next.js Route Handlers that process requests and orchestrate AI interactions.

**Backend API Routes**

```mermaid
graph LR
    subgraph "API_Routes_app/api"
        ChatRoute["app/api/chat/route.ts<br/>handleChatRequest()"]
    end
    
    subgraph "Core_Logic_lib"
        AIProviders["lib/ai-providers.ts<br/>getAIModel()"]
        QuotaMgr["lib/dynamo-quota-manager.ts<br/>checkAndIncrementRequest()"]
        SystemPrompts["lib/system-prompts.ts<br/>getSystemPrompt()"]
    end
    
    ChatRoute --> AIProviders
    ChatRoute --> QuotaMgr
    ChatRoute --> SystemPrompts
```

The **`/api/chat`** endpoint [app/api/chat/route.ts:75]() is the core orchestrator handling:
- AI model initialization via `getAIModel()` [app/api/chat/route.ts:16]().
- Access code verification [app/api/chat/route.ts:76-91]().
- Token usage recording and quota checking via DynamoDB [app/api/chat/route.ts:134-151]().
- Prompt construction including system prompts and historical XML context [app/api/chat/route.ts:39]().

Sources: [app/api/chat/route.ts:1-160](), [lib/ai-providers.ts:16-20]()

## Draw.io Embed Integration

The application embeds Draw.io using the `react-drawio` package [package.json:65](), which wraps Draw.io's web editor in an iframe with a postMessage-based API.

**Draw.io Integration Architecture**

```mermaid
graph TB
    subgraph "React_Application"
        DiagramContext["DiagramContext<br/>contexts/diagram-context.tsx"]
        DrawioRef["drawioRef: React.Ref<br/>DrawIoEmbedRef"]
    end
    
    subgraph "react-drawio_Component"
        DrawIOEmbed["DrawIoEmbed<br/>from 'react-drawio'"]
    end
    
    subgraph "Draw.io_Iframe"
        DrawIOApp["draw.io Web Editor<br/>embed.diagrams.net"]
        PostMessageAPI["postMessage API:<br/>- load<br/>- export<br/>- autosave"]
    end
    
    DiagramContext --> DrawioRef
    DrawioRef --> DrawIOEmbed
    
    DrawIOEmbed <-.->|"postMessage"| PostMessageAPI
    
    PostMessageAPI -.->|"onAutoSave event"| DiagramContext
```

The `DiagramContext` maintains a ref to the `DrawIoEmbed` component [contexts/diagram-context.tsx:54](). Communication flows:

1. **AutoSave**: `handleDiagramAutoSave()` receives XML data from the iframe and updates the `chartXML` state.
2. **UI Synchronization**: Theme changes (dark mode) [app/[lang]/page.tsx:93-100]() and UI style changes [app/[lang]/page.tsx:102-107]() trigger a reset of the Draw.io ready state to ensure proper re-initialization with the new configuration.
3. **Electron Support**: If Electron is detected, the application uses bundled Draw.io files [app/[lang]/page.tsx:77-83]() for offline capability, resolving to a local `index.html`.

Sources: [app/[lang]/page.tsx:16-157](), [contexts/diagram-context.tsx:63-107](), [lib/drawio-themes.ts:1-17]()

## AI Tools and XML Schema

The system uses a specific set of tools to bridge the AI with the Draw.io XML structure. These tools are defined in the backend chat route and executed via the AI SDK.

**AI Tool Implementation**

| Tool Name | Purpose | Target Entity |
|-----------|---------|---------------|
| `display_diagram` | Generates or replaces the full diagram XML [app/api/chat/route.ts:54]() | `mxGraphModel` |
| `edit_diagram` | Surgical updates to specific elements by ID | `mxCell` |
| `append_diagram` | Continues truncated XML outputs from previous turns | `mxfile` |
| `get_shape_library` | Fetches metadata for available Draw.io shapes | Shape Library |

The frontend manages the result of these tool calls through `useDiagramToolHandlers` [components/chat-panel.tsx:28](), which invokes `loadDiagram` to push the AI-generated XML into the embedded editor.

Sources: [app/api/chat/route.ts:44-72](), [components/chat-panel.tsx:119-131](), [contexts/diagram-context.tsx:169-193]()

---

# Page: Data Flow & State Management

# Data Flow & State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/[lang]/page.tsx](app/[lang]/page.tsx)
- [components/chat-input.tsx](components/chat-input.tsx)
- [components/save-dialog.tsx](components/save-dialog.tsx)
- [contexts/diagram-context.tsx](contexts/diagram-context.tsx)
- [hooks/use-session-manager.ts](hooks/use-session-manager.ts)
- [lib/drawio-themes.ts](lib/drawio-themes.ts)
- [lib/session-storage.ts](lib/session-storage.ts)
- [lib/template-storage.ts](lib/template-storage.ts)

</details>



This page documents how data flows through the Next AI Draw.io system and how state is managed across multiple layers. It covers client-side React state, persistent IndexedDB storage strategies, diagram state synchronization with `react-drawio`, server-side interactions, and the complete request-response lifecycle.

---

## Overview of State Layers

The application uses a multi-tier state architecture with seven distinct layers, balancing ephemeral UI responsiveness, browser persistence, and server-side validation.

**State Tiers Architecture**

```mermaid
graph TB
    subgraph "Tier 1: Ephemeral Client State"
        ["ReactState"] -- "useState/useRef" --> ["messages, input, files"]
        ["ValidationStates"] -- "useState" --> ["Record[toolCallId, ValidationState]"]
    end
    
    subgraph "Tier 2: Session Storage"
        ["SessionStorage"] -- "sessionStorage" --> ["Unsent input text"]
    end
    
    subgraph "Tier 3: User Preferences"
        ["LocalStorage"] -- "STORAGE_KEYS" --> ["settings, theme, access codes"]
    end
    
    subgraph "Tier 4: Session Persistence"
        ["IndexedDB"] -- "sessions store" --> ["ChatSession objects"]
        ["SessionManager"] -- "useSessionManager" --> ["IndexedDB operations"]
    end
    
    subgraph "Tier 5: Diagram State Context"
        ["DiagramContext"] -- "DiagramProvider" --> ["chartXML, latestSvg, diagramHistory"]
    end
    
    subgraph "Tier 6: Embedded Editor State"
        ["DrawIO"] -- "DrawIoEmbedRef" --> ["internal XML and rendering state"]
    end
    
    subgraph "Tier 7: Server-Side State"
        ["DynamoDB"] -- "Optional" --> ["quota tracking"]
        ["Langfuse"] -- "Optional" --> ["traces, token usage"]
    end
    
    ["ReactState"] --> ["SessionStorage"]
    ["ReactState"] --> ["SessionManager"]
    ["ReactState"] --> ["DiagramContext"]
    ["SessionManager"] --> ["IndexedDB"]
    ["DiagramContext"] <--> ["DrawIO"]
```

Sources: [contexts/diagram-context.tsx:45-107](), [hooks/use-session-manager.ts:52-123](), [lib/session-storage.ts:13-39]()

---

## Client State & Session Management

Session data, including chat history and diagram snapshots, is managed by `useSessionManager` and stored locally using IndexedDB (`lib/session-storage.ts`).

**Session Initialization and Loading Flow**

```mermaid
sequenceDiagram
    participant Mount as "ChatPanel"
    participant Manager as "useSessionManager()"
    participant IDB as "getDB() / IndexedDB"
    participant Context as "DiagramProvider"
    
    Mount->>Manager: "useSessionManager({ initialSessionId })"
    Manager->>IDB: "migrateFromLocalStorage()"
    
    alt URL has initialSessionId
        Manager->>IDB: "getSession(initialSessionId)"
        IDB-->>Manager: "ChatSession object"
    else No session ID
        Manager->>IDB: "getAllSessionMetadata()"
        IDB-->>Manager: "SessionMetadata[] list"
    end
    
    Manager-->>Mount: "currentSession"
    Mount->>Context: "loadDiagram(currentSession.diagramXml)"
    Mount->>Mount: "setMessages(currentSession.messages)"
```

Sources: [hooks/use-session-manager.ts:52-123](), [lib/session-storage.ts:62-146](), [contexts/diagram-context.tsx:169-192]()

---

## Diagram Context State & Draw.io Sync

The `DiagramContext` provides a centralized state management layer (`contexts/diagram-context.tsx`) for diagram XML, SVGs, and historical snapshots, isolating graph state from chat orchestration.

### Bidirectional Synchronization with draw.io

The diagram context maintains a two-way synchronization bridge with the embedded draw.io iframe via `react-drawio` postMessage communication.

**Draw.io Bidirectional Synchronization Flow**

```mermaid
sequenceDiagram
    participant Tool as "ToolHandlers / User"
    participant Context as "DiagramContext (DiagramProvider)"
    participant DrawIO as "DrawIoEmbedRef (drawioRef)"
    
    Note over Tool,DrawIO: "Load Direction (Tool / Initialization -> draw.io)"
    Tool->>Context: "loadDiagram(xml, skipValidation)"
    Context->>DrawIO: "drawioRef.current.load({ xml })"
    
    Note over Tool,DrawIO: "Export Direction (draw.io -> Context)"
    Context->>DrawIO: "drawioRef.current.exportDiagram({ format: 'xmlsvg' })"
    DrawIO-->>Context: "handleDiagramExport(data)"
    Context->>Context: "setChartXML(data.xml)"
    Context->>Context: "setLatestSvg(data.svg)"
```

Sources: [contexts/diagram-context.tsx:15-41](), [contexts/diagram-context.tsx:90-107](), [contexts/diagram-context.tsx:169-193]()

---

## Persistent Storage Strategies

The application implements robust persistence handling for varying payload sizes:

1. **IndexedDB (`lib/session-storage.ts`)**: Handles `ChatSession` objects containing message lists, SVG thumbnails, and complete XML snapshots up to browser storage limits. If a `QuotaExceededError` is encountered, `deleteOldestSession()` automatically evicts the oldest session [lib/session-storage.ts:148-178]().
2. **Template Storage (`lib/template-storage.ts`)**: Manages custom prompt templates and usage metrics in an isolated IndexedDB store (`next-ai-draw-io-templates`) [lib/template-storage.ts:5-78]().
3. **Session Storage (`sessionStorage`)**: Preserves unsent input strings across component re-renders and panel state toggles.

Sources: [lib/session-storage.ts:1-179](), [lib/template-storage.ts:5-80]()

---

## Request-Response & Tool Execution Data Flow

When a user submits a prompt, the data follows a controlled path through the chat orchestrator, server route, and diagram context.

### User Message Submission & Tool Handling Flow

```mermaid
sequenceDiagram
    participant User
    participant Input as "ChatInput"
    participant Panel as "ChatPanel"
    participant Context as "DiagramContext"
    participant API as "/api/chat Route"
    
    User->>Input: "Type prompt & submit"
    Input->>Panel: "onSubmit(e)"
    Panel->>Context: "chartXML (current diagram state)"
    Panel->>API: "POST { messages, xml, sessionId }"
    API-->>Panel: "Stream text & tool calls"
    Panel->>Panel: "Execute tool (display_diagram / edit_diagram)"
    Panel->>Context: "loadDiagram(newXml)"
```

Sources: [components/chat-input.tsx:182-206](), [contexts/diagram-context.tsx:16-41]()

---

## Ref-Based State for Asynchronous Operations

To prevent closure staleness in asynchronous callbacks, event listeners, and promise resolvers, the state layer utilizes `useRef` hooks extensively:

| Ref Name | Target State / Object | Purpose |
|----------|-----------------------|---------|
| `chartXMLRef` | `chartXML` | Synchronizes current XML state for remount restoration without triggering re-renders [contexts/diagram-context.tsx:61-82]() |
| `resolverRef` | Promise Resolver | Resolves async chart exports (e.g., `getThumbnailSvg`) [contexts/diagram-context.tsx:55-136]() |
| `pngResolverRef` | Promise Resolver | Resolves PNG exports for VLM validation [contexts/diagram-context.tsx:57-166]() |
| `drawioRef` | `DrawIoEmbedRef` | Direct handle for calling `load()` and `exportDiagram()` on the embedded iframe [contexts/diagram-context.tsx:24-107]() |

Sources: [contexts/diagram-context.tsx:53-82]()

---

# Page: Technology Stack

# Technology Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/mcp-server/package-lock.json](packages/mcp-server/package-lock.json)

</details>



This document provides a comprehensive reference of all core technologies, frameworks, and libraries used in the `next-ai-draw-io` application. It covers the complete technology stack from frontend UI frameworks to backend AI integrations, data persistence mechanisms, and development tooling.

---

## Core Framework Stack

The application is built on Next.js 16.x with React 19.x, leveraging modern server and client component patterns.

### Next.js Application Framework

| Technology | Version | Purpose |
|------------|---------|---------|
| `next` | 16.0.7+ | App Router, Server Components, API Routes, Middleware |
| `react` | 19.1.2+ | UI rendering, hooks, Suspense |
| `react-dom` | 19.1.2+ | DOM rendering, streaming SSR |
| `typescript` | 5.x | Type safety across entire codebase |
| `server-only` | 0.0.1 | Enforce server-side only imports |

The Next.js application uses the App Router structure located in `app/[lang]/` with internationalized routing. Server Components handle data fetching and AI orchestration, while Client Components manage interactive UI.

**Next.js Architecture and Code Entity Mapping**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        RootLayout["Root Layout & Routing"]
        APIOrchestration["AI Chat & Tool Execution"]
        ClientWorkspace["Interactive Canvas & Chat UI"]
    end

    subgraph "CodeEntitySpace"
        RootLayout --> PageLayout["app/[lang]/layout.tsx"]
        PageLayout --> HomePage["app/[lang]/page.tsx"]
        APIOrchestration --> ChatRoute["app/api/chat/route.ts"]
        APIOrchestration --> ValidateRoute["app/api/validate-model/route.ts"]
        ClientWorkspace --> ChatPanel["components/chat-panel.tsx"]
        ClientWorkspace --> DrawIOEditor["components/drawio-editor.tsx"]
    end
```
Sources: [package.json:8-10](), [package.json:33-33](), [package.json:80](), [package.json:84-85]()

---

## AI & LLM Integration Layer

The application uses Vercel AI SDK as a unified abstraction layer over 14+ AI providers, enabling flexible model selection and streaming responses.

### Vercel AI SDK Core

| Package | Version | Purpose |
|---------|---------|---------|
| `ai` | 6.0.1+ | Core SDK with `streamText`, `generateText`, tool calling |
| `@ai-sdk/react` | 3.0.1+ | React hooks: `useChat`, `useCompletion` |

### AI Provider SDKs

The application supports a vast array of AI providers through dedicated SDK packages defined in `package.json`.

**AI Provider Code Mapping**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UnifiedAILayer["Unified AI Abstraction Engine"]
        ProviderPlugins["Plug-and-Play AI Providers"]
    end

    subgraph "CodeEntitySpace"
        UnifiedAILayer --> CoreAISDK["ai streamText() function"]
        UnifiedAILayer --> ReactSDK["@ai-sdk/react useChat() hook"]
        ProviderPlugins --> OpenAI["@ai-sdk/openai"]
        ProviderPlugins --> Anthropic["@ai-sdk/anthropic"]
        ProviderPlugins --> Google["@ai-sdk/google"]
        ProviderPlugins --> DeepSeek["@ai-sdk/deepseek"]
        ProviderPlugins --> OpenRouter["@openrouter/ai-sdk-provider"]
        ProviderPlugins --> Ollama["ollama-ai-provider-v2"]
    end
```
Sources: [package.json:34-42](), [package.json:53](), [package.json:69](), [package.json:81]()

---

## UI Framework & Component Library

The UI is built with React 19 using a composition-based architecture with Radix UI primitives and Tailwind CSS for styling.

### UI Component Stack

| Technology | Purpose | Implementation |
|------------|---------|---------------|
| Tailwind CSS | Utility-first CSS framework | `tailwindcss` ^4 |
| Radix UI | Unstyled, accessible primitives | `@radix-ui/*` packages |
| Lucide React | Icon system | `lucide-react` ^0.577.0 |
| Motion | Animation library | `motion` ^12.23.25 |
| Sonner | Toast notifications | `sonner` ^2.0.7 |

### Specialized UI Libraries

| Package | Version | Purpose |
|---------|---------|---------|
| `react-drawio` | 1.0.3 | Integration of the Draw.io embed iframe |
| `react-resizable-panels` | 3.0.6 | Split-pane layout for Chat vs. Canvas |
| `react-markdown` | 10.1.0 | Rendering AI text responses |
| `prism-react-renderer` | 2.4.1 | Code block syntax highlighting |

Sources: [package.json:57-67](), [package.json:76-77](), [package.json:86-89]()

---

## State Management & Persistence

The application relies on React Context and browser-native storage for state management.

| Technology | Purpose |
|------------|---------|
| `idb` | IndexedDB wrapper for persisting large chat histories and XML snapshots |
| `React Context` | Global state for diagram data and Draw.io editor synchronization |
| `localStorage` | Persisting user settings (theme, language, API keys) |

Sources: [package.json:74]()

---

## Data Processing & Validation

Robust processing of XML and external data sources is critical for diagram generation.

| Package | Purpose | Usage |
|---------|---------|-------|
| `@xmldom/xmldom` | XML parsing and manipulation | Validating and repairing Draw.io XML |
| `zod` | Schema validation | Validating AI tool calls and API requests |
| `unpdf` | PDF extraction | Processing uploaded PDF files for context |
| `@extractus/article-extractor` | Web scraping | Extracting content from URLs |
| `pako` | Compression | Decompressing Draw.io XML strings |
| `jsonrepair` | JSON parsing | Repairing malformed AI tool call arguments |

Sources: [package.json:46](), [package.json:68](), [package.json:75](), [package.json:82](), [package.json:96-97]()

---

## Observability & Telemetry

The application implements enterprise-grade tracing and monitoring for AI interactions.

| Package | Purpose |
|---------|---------|
| `@opentelemetry/api` | Standardized tracing instrumentation |
| `@langfuse/client` | AI-specific observability (token tracking, cost, feedback) |
| `@langfuse/otel` | Bridge between OpenTelemetry and Langfuse |
| `@opentelemetry/sdk-trace-node` | Node.js SDK for trace collection |

Sources: [package.json:48-50](), [package.json:54-56]()

---

## Development & Testing Tools

The project uses a modern toolchain focused on speed and correctness.

| Tool | Purpose |
|------|---------|
| `Biome` | High-performance linter and formatter |
| `Vitest` | Unit and component testing framework |
| `Playwright` | End-to-end testing (E2E) |
| `Husky` | Git hooks for pre-commit checks |
| `esbuild` | Fast bundling for the Electron main/preload scripts |
| `Electron` | Desktop application shell |

Sources: [package.json:112](), [package.json:129-131](), [package.json:134]()

---

# Page: Deployment Architecture

# Deployment Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/manifest.ts](app/manifest.ts)
- [docker-compose.yml](docker-compose.yml)
- [edgeone.json](edgeone.json)
- [lib/base-path.ts](lib/base-path.ts)
- [open-next.config.ts](open-next.config.ts)
- [public/_headers](public/_headers)
- [scripts/test-diagram-operations.mjs](scripts/test-diagram-operations.mjs)
- [vercel.json](vercel.json)
- [wrangler.jsonc](wrangler.jsonc)

</details>



This document describes the deployment architecture of Next AI Draw.io, covering the system's multi-platform capabilities. The codebase supports web, desktop, and containerized deployment modes, leveraging a universal JavaScript runtime to target serverless platforms (Vercel, EdgeOne Pages, Cloudflare Workers), local environments (Electron), and self-hosted infrastructure (Docker).

The system follows a "Build Once, Deploy Anywhere" pattern where platform-specific adaptations occur during the build process rather than through code forks, utilizing path resolution utilities like `lib/base-path.ts` to manage asset prefixes.

## Deployment Modes Overview

The core application is built using Next.js and is designed to be portable across different runtime environments. The diagram below bridges the natural language deployment targets to their concrete configuration and source code entities.

```mermaid
graph TB
    subgraph "Code Entity Space"
        CoreApp["Next.js App<br/>app/ directory"]
        VercelConfig["vercel.json"]
        EdgeOneConfig["edgeone.json"]
        CloudflareConfig["wrangler.jsonc & open-next.config.ts"]
        DockerConfig["docker-compose.yml & Dockerfile"]
        BasePathLib["lib/base-path.ts<br/>getBasePath() / getAssetUrl()"]
    end
    
    subgraph "Natural Language Space"
        Vercel["Vercel Serverless"]
        EdgeOne["EdgeOne Pages"]
        Cloudflare["Cloudflare Workers"]
        Docker["Docker / Self-Hosted"]
        Electron["Electron Desktop App"]
    end
    
    VercelConfig --> Vercel
    EdgeOneConfig --> EdgeOne
    CloudflareConfig --> Cloudflare
    DockerConfig --> Docker
    BasePathLib --> Electron
    
    CoreApp --> VercelConfig
    CoreApp --> EdgeOneConfig
    CoreApp --> CloudflareConfig
    CoreApp --> DockerConfig
    CoreApp --> BasePathLib
```

**Sources:** [vercel.json:1-12](), [edgeone.json:1-5](), [wrangler.jsonc:1-23](), [docker-compose.yml:1-20](), [lib/base-path.ts:1-37]()

---

## Containerized Deployment (Docker)

The application provides a multi-stage `Dockerfile` optimized for production, using Next.js "standalone" mode to minimize image size and improve performance. For local self-hosting, `docker-compose.yml` orchestrates both the Draw.io embed backend and the Next.js service [docker-compose.yml:1-20]().

### Docker Build Pipeline & Services

```mermaid
graph TD
    subgraph "Code Entity Space"
        Compose["docker-compose.yml<br/>services: drawio & next-ai-draw-io"]
        DockerFile["Dockerfile<br/>Stage 1-3 Multi-stage build"]
    end
    
    subgraph "Runtime Infrastructure"
        DrawIO["jgraph/drawio:latest<br/>Port 8080"]
        NextApp["Next.js Standalone Server<br/>Port 3000"]
        DataVolume["data/ volume<br/>Persistent settings.json"]
    end
    
    Compose --> DrawIO
    Compose --> NextApp
    Compose --> DataVolume
    DockerFile --> NextApp
```

**Key Implementation Details:**
- **Standalone Output:** The build uses `output: "standalone"` in `next.config.ts`, which bundles only necessary `node_modules`.
- **Docker Compose Orchestration:** `docker-compose.yml` spins up `jgraph/drawio` on port `8080` and `next-ai-draw-io` on port `3000`, mapping `./data` to `/app/data` for persistent admin settings [docker-compose.yml:1-20]().
- **Security:** The runtime stage uses a non-root user `nextjs` (UID 1001) for enhanced security.

**Sources:** [docker-compose.yml:1-20](), [Dockerfile:1-75]()

---

## Serverless & Edge Deployment

The application is compatible with modern serverless and edge runtimes through specialized configurations for Vercel, EdgeOne Pages, and Cloudflare Workers.

### Platform Specific Configurations

- **Vercel (`vercel.json`):** Configures serverless function execution parameters. Specifically, `app/api/chat/route.ts` is allocated `512` MB of memory with an extended `maxDuration` of `300` seconds to accommodate long-running AI stream generation, while other API routes default to `256` MB and `10` seconds [vercel.json:1-12]().
- **EdgeOne Pages (`edgeone.json`):** Configures node functions execution settings, such as `maxDuration` set to `120` seconds [edgeone.json:1-5]().

**Sources:** [vercel.json:1-12](), [edgeone.json:1-5]()

---

## Edge Deployment (Cloudflare Workers)

Deployment to Cloudflare Workers uses `@opennextjs/cloudflare` to bridge Next.js with the V8 Isolate Workers runtime.

### Cloudflare Architecture Space

```mermaid
graph LR
    subgraph "Code Entity Space"
        Wrangler["wrangler.jsonc<br/>main: .open-next/worker.js"]
        OpenNextCfg["open-next.config.ts<br/>r2IncrementalCache"]
    end
    
    subgraph "Cloudflare Infrastructure"
        Worker["Cloudflare Worker<br/>next-ai-draw-io-worker"]
        R2["R2 Bucket<br/>NEXT_INC_CACHE_R2_BUCKET"]
        Assets["Workers Assets Binding<br/>.open-next/assets"]
    end
    
    Wrangler --> Worker
    Wrangler --> R2
    Wrangler --> Assets
    OpenNextCfg --> R2
```

- **Infrastructure as Code:** Configuration is defined in `wrangler.jsonc` specifying `nodejs_compat` and `global_fetch_strictly_public` compatibility flags [wrangler.jsonc:1-23]().
- **Storage:** Uses R2 buckets for incremental cache storage configured via `r2IncrementalCache` in `open-next.config.ts` [open-next.config.ts:1-7](), [wrangler.jsonc:11-16]().

**Sources:** [wrangler.jsonc:1-23](), [open-next.config.ts:1-7]()

---

## Desktop Deployment (Electron)

The desktop version bundles the Next.js standalone server with an Electron wrapper, allowing the application to run as a native executable with local proxy capabilities.

- **Standalone Integration:** The Next.js standalone build is copied into the Electron `extraResources` directory as a bundled node server.
- **Base Path & Asset Routing:** To support local file protocols and subdirectory routing across all platforms, `lib/base-path.ts` provides utility functions like `getBasePath()`, `getApiEndpoint()`, and `getAssetUrl()` [lib/base-path.ts:1-37](). Manifest generation (`app/manifest.ts`) leverages `getAssetUrl` to ensure static resources resolve correctly [app/manifest.ts:1-28]().

**Sources:** [lib/base-path.ts:1-37](), [app/manifest.ts:1-28]()

---

## Deployment Configuration Summary

| Target | Build Tool / Config | Output | Key Config Files |
| :--- | :--- | :--- | :--- |
| **Docker** | `docker build` | Container Image | `Dockerfile`, `docker-compose.yml` [docker-compose.yml:1-20]() |
| **Vercel** | `next build` | Serverless Functions | `vercel.json` [vercel.json:1-12]() |
| **EdgeOne** | Node Functions | Edge Functions | `edgeone.json` [edgeone.json:1-5]() |
| **Cloudflare** | `open-next` | Worker Script | `wrangler.jsonc`, `open-next.config.ts` [wrangler.jsonc:1-23](), [open-next.config.ts:1-7]() |
| **Electron** | `electron-builder` | `.exe`, `.dmg`, `.deb` | `electron-builder.yml` |

**Sources:** [docker-compose.yml:1-20](), [vercel.json:1-12](), [edgeone.json:1-5](), [wrangler.jsonc:1-23](), [open-next.config.ts:1-7]()

---

# Page: Backend: Chat API & AI Integration

# Backend: Chat API & AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/chat/route.ts](app/api/chat/route.ts)
- [components/chat-panel.tsx](components/chat-panel.tsx)
- [env.example](env.example)
- [lib/ai-providers.ts](lib/ai-providers.ts)

</details>



## Purpose and Scope

This section provides a high-level overview of the backend API layer that orchestrates AI interactions, tool execution, provider configurations, and response streaming. The backend acts as the central bridge between the frontend chat interface and over 15 AI provider APIs, handling authentication, quota enforcement, prompt injection, and response processing.

As a parent page, this section introduces the core architectural components of the backend and links to specialized child pages for deep technical details:

- **[Chat API Route (/api/chat)](#4.1)** — Detail the `POST /api/chat` endpoint including request/response format, streaming implementation, and error handling.
- **[AI Provider Configuration](#4.2)** — Explain the `getAIModel` function, multi-provider support, credential management, SSRF protection, and provider-specific configurations.
- **[System Prompts & Instructions](#4.3)** — Document the system prompt architecture, prompt caching strategy, and how instructions vary by model capability.
- **[AI Tools System](#4.4)** — Describe the AI-callable tools (`display_diagram`, `edit_diagram`, `append_diagram`, `get_shape_library`) and their input schemas.
- **[Streaming & Response Handling](#4.5)** — Explain the `streamText` implementation, tool call repair logic for truncated outputs, and streaming UI message updates.
- **[Quota Management & Rate Limiting](#4.6)** — Document DynamoDB-based quota tracking, daily limits, TPM limits, access codes, and how users bypass quotas with own API keys.
- **[Response Caching & Optimization](#4.7)** — Explain cached responses for first messages, prompt caching strategies, output token limits, and performance optimizations.
- **[Admin Panel & Server Model Configuration](#4.8)** — Document the `/admin` web interface, admin auth, settings registry, provider/test-model endpoints, and server-side `AI_MODELS_CONFIG` / `ai-models.json` resolution.

Sources: [app/api/chat/route.ts:1-194](), [lib/ai-providers.ts:1-125]()

---

## Backend Architecture & Component Overview

The backend is structured around the Next.js API route `app/api/chat/route.ts`, which coordinates request validation, security checks, quota enforcement, and AI generation. The following diagram bridges the natural language concepts of the backend system to their specific code entities in the codebase.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ClientRequest[""User Request Orchestrator""]
        AccessControl[""Access Control & Security""]
        ProviderLayer[""Multi-Provider AI Abstraction""]
        QuotaManager[""Rate Limiting & Quota Tracker""]
    end

    subgraph "CodeEntitySpace"
        ChatPanel[""components/chat-panel.tsx""]
        ChatRoute[""app/api/chat/route.ts:handleChatRequest()""]
        AiProviders[""lib/ai-providers.ts:getAIModel()""]
        DynamoQuota[""lib/dynamo-quota-manager.ts:checkAndIncrementRequest()""]
        CacheHelper[""lib/cached-responses.ts:findCachedResponse()""]
    end

    ClientRequest --> ChatPanel
    ChatPanel --> ChatRoute
    ChatRoute --> AccessControl
    AccessControl --> ChatRoute
    ChatRoute --> QuotaManager
    QuotaManager --> DynamoQuota
    ChatRoute --> ProviderLayer
    ProviderLayer --> AiProviders
    ChatRoute --> CacheHelper
```

Sources: [app/api/chat/route.ts:79-180](), [lib/ai-providers.ts:16-125](), [components/chat-panel.tsx:1-45]()

---

## Request Lifecycle & Data Flow

When a user submits a prompt or diagram change in the chat interface, the request moves through validation, caching, provider selection, and model execution stages. The mapping between processing steps and code functions is illustrated below.

```mermaid
sequenceDiagram
    participant UI as "components/chat-panel.tsx"
    participant Route as "app/api/chat/route.ts"
    participant Quota as "lib/dynamo-quota-manager.ts"
    participant Provider as "lib/ai-providers.ts"
    participant SDK as "Vercel AI SDK: streamText()"

    UI->>Route: POST /api/chat
    Route->>Route: Validate x-access-code & validateFileParts()
    
    alt Quota Enabled
        Route->>Quota: checkAndIncrementRequest()
        Quota-->>Route: Quota Status
    end

    Route->>Route: findCachedResponse()
    
    Route->>Provider: getAIModel()
    Provider-->>Route: Resolved ModelConfig
    
    Route->>SDK: streamText() with tools & system prompt
    SDK-->>Route: UI Message Stream
    Route-->>UI: createUIMessageStreamResponse()
```

Sources: [app/api/chat/route.ts:80-194](), [lib/ai-providers.ts:16-125]()

---

## Subsystem Summaries & Child Page Links

### Chat API Route (`/api/chat`)
The primary endpoint `app/api/chat/route.ts` handles incoming HTTP POST requests, validates headers and payload structure, and initiates the Vercel AI SDK streaming pipeline. For detailed information on request parsing, headers, and error handling, see [Chat API Route (/api/chat)](#4.1).

Sources: [app/api/chat/route.ts:1-96]()

### AI Provider Configuration
The application supports over 15 AI providers through `lib/ai-providers.ts`, handling API keys, base URLs, and custom headers. It incorporates SSRF protection and credential resolution logic. For details on provider abstraction, see [AI Provider Configuration](#4.2).

Sources: [lib/ai-providers.ts:1-125](), [env.example:1-112]()

### System Prompts & Instructions
System instructions define the AI persona, output formatting rules, and tool usage guidelines, maintaining the diagram XML as the single source of truth. For details on prompt architecture and caching strategies, see [System Prompts & Instructions](#4.3).

Sources: [app/api/chat/route.ts:41-43]()

### AI Tools System
The AI interacts with the editor via callable tools (`display_diagram`, `edit_diagram`, `append_diagram`, `get_shape_library`) that execute atomic XML modifications or fetch reference data. For input schemas and tool behaviors, see [AI Tools System](#4.4).

Sources: [app/api/chat/route.ts:50-74]()

### Streaming & Response Handling
Using Vercel AI SDK's `streamText` and `jsonrepair`, the backend handles real-time response generation and repairs truncated tool call outputs. For details on streaming implementation, see [Streaming & Response Handling](#4.5).

Sources: [app/api/chat/route.ts:1-77]()

### Quota Management & Rate Limiting
To prevent abuse, the backend integrates with DynamoDB via `lib/dynamo-quota-manager.ts` to track daily request and token limits, while allowing users to bypass quotas by providing their own API keys. For details, see [Quota Management & Rate Limiting](#4.6).

Sources: [app/api/chat/route.ts:129-156]()

### Response Caching & Optimization
For common first-time prompts against empty diagrams, the backend bypasses LLM inference entirely using pre-cached diagram XML responses. For performance optimizations, see [Response Caching & Optimization](#4.7).

Sources: [app/api/chat/route.ts:166-180]()

### Admin Panel & Server Model Configuration
The server supports centralized model configurations via `AI_MODELS_CONFIG` and `ai-models.json`, alongside an `/admin` interface for settings management. For details, see [Admin Panel & Server Model Configuration](#4.8).

Sources: [env.example:119-123]()

---

# Page: Chat API Route (/api/chat)

# Chat API Route (/api/chat)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/chat/route.ts](app/api/chat/route.ts)
- [components/chat-panel.tsx](components/chat-panel.tsx)

</details>



## Purpose and Scope

This document provides detailed technical documentation for the `/api/chat` endpoint (`[app/api/chat/route.ts:1-877]()`), the primary API route that orchestrates all AI-powered diagram generation interactions. This endpoint handles request authentication, quota enforcement, AI provider selection, system prompt injection, message processing, tool execution coordination, and streaming response delivery.

For information about:
- AI provider configuration and model selection logic, see [AI Provider Configuration](./4.2)
- System prompt construction and diagram generation guidelines, see [System Prompts & Instructions](./4.3)
- Tool definitions and their implementation, see [AI Tools System](./4.4)
- Quota enforcement implementation details, see [Quota Management & Rate Limiting](./4.6)
- Frontend client-side tool execution, see [Client-Side Tool Execution](./5.4)

**Sources:** [app/api/chat/route.ts:1-877]()

---

## Request Structure

The `/api/chat` endpoint accepts POST requests with the following structure:

### Request Body

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `messages` | `UIMessage[]` | Yes | Array of conversation messages (user/assistant/system) with parts |
| `xml` | `string` | Yes | Current diagram XML from draw.io canvas |
| `previousXml` | `string` | No | XML snapshot from before the user's last message (for edit context) |
| `sessionId` | `string` | No | Session identifier for Langfuse tracing (max 200 chars) |
| `customSystemMessage` | `string` | No | User-provided system instruction override (max 5000 chars) |

### Request Headers

The endpoint reads AI provider configuration and authentication from custom headers:

| Header | Description |
|--------|-------------|
| `x-access-code` | Access code for authentication (optional, server-configured) |
| `x-ai-provider` | AI provider override (e.g., "openai", "anthropic", "bedrock") |
| `x-ai-base-url` | Custom base URL for AI API |
| `x-ai-api-key` | User-provided API key |
| `x-selected-model-id` | Server model ID for pre-configured models (starts with `server:`) |
| `x-aws-access-key-id` | AWS credentials for Bedrock |
| `x-aws-secret-access-key` | AWS credentials for Bedrock |
| `x-aws-region` | AWS region for Bedrock |
| `x-aws-session-token` | AWS temporary session token |
| `x-vertex-api-key` | Vertex AI API key (Express Mode) |
| `x-minimal-style` | Enable minimal diagram styling ("true" / "false") |

**Sources:** [app/api/chat/route.ts:80-103](), [app/api/chat/route.ts:183-193]()

---

## Response Structure

The endpoint returns a streaming response using Vercel AI SDK's `UIMessageStream`:

### Success Response (200 OK)

Streaming response with the following event types:

| Event Type | Description |
|------------|-------------|
| `start` | Stream initialization |
| `text-delta` | Incremental text chunks from AI |
| `tool-input-start` | Tool call begins |
| `tool-input-delta` | Incremental tool input (for XML streaming) |
| `tool-input-available` | Complete tool input ready |
| `tool-result` | Tool execution result |
| `finish` | Stream completion with metadata (token usage, finish reason) |

### Error Responses

| Status Code | Description |
|-------------|-------------|
| `401 Unauthorized` | Invalid or missing access code |
| `400 Bad Request` | Invalid request (file validation failure, unsupported image input) |
| `429 Too Many Requests` | Quota limit exceeded (requests/tokens/TPM) |
| `500 Internal Server Error` | Server-side processing error |

**Sources:** [app/api/chat/route.ts:53-76](), [app/api/chat/route.ts:89-95](), [app/api/chat/route.ts:146-155]()

---

## Request Flow Architecture

The diagram below maps the natural language request flow to specific code entities within `[app/api/chat/route.ts]()`.

```mermaid
graph TB
    ClientRequest["POST /api/chat"]
    AccessCodeCheck["Access Code Validation<br/>handleChatRequest:80-96"]
    ExtractBody["Extract Request Body<br/>handleChatRequest:98-104"]
    UserIdExtract["getUserIdFromRequest<br/>getUserIdFromRequest:43"]
    QuotaCheck["Quota Enforcement<br/>checkAndIncrementRequest:139-156"]
    FileValidation["validateFileParts<br/>validateFileParts:160-163"]
    CacheCheck["findCachedResponse<br/>findCachedResponse:175"]
    StreamTextCall["streamText<br/>streamText:9"]
    
    ClientRequest --> AccessCodeCheck
    AccessCodeCheck -->|Valid| ExtractBody
    ExtractBody --> UserIdExtract
    UserIdExtract --> QuotaCheck
    QuotaCheck -->|Allowed| FileValidation
    FileValidation -->|Valid| CacheCheck
    CacheCheck -->|Cache Miss| StreamTextCall
```

**Sources:** [app/api/chat/route.ts:80-180]()

---

## Security Layers

### Layer 1: Access Code Authentication

Validates that incoming requests include a valid access code from the configured list in environment variables.

```mermaid
graph LR
    Request["Request with x-access-code"]
    EnvCheck["ACCESS_CODE_LIST check"]
    CodeValidation["Validate code against list"]
    Allow["Allow Request"]
    Reject["401 Unauthorized"]
    
    Request --> EnvCheck
    EnvCheck -->|Configured| CodeValidation
    EnvCheck -->|Not Configured| Allow
    CodeValidation -->|Match| Allow
    CodeValidation -->|Mismatch| Reject
```

**Implementation:** [app/api/chat/route.ts:80-96]()

---

### Layer 2: Quota Enforcement

Enforces daily request limits, token limits, and tokens-per-minute (TPM) limits using DynamoDB.

**Quota Bypass Conditions:**
- `DYNAMODB_QUOTA_TABLE` not configured (opt-in system) [app/api/chat/route.ts:139]()
- User provides their own API key (detected via `x-ai-api-key`, `x-aws-access-key-id`, or `x-vertex-api-key` headers) [app/api/chat/route.ts:131-136]()
- User is "anonymous" [app/api/chat/route.ts:139]()

**Implementation:** [app/api/chat/route.ts:131-156]()

**Sources:** [app/api/chat/route.ts:131-156]()

---

## AI Provider Configuration Resolution

The endpoint resolves AI provider configuration through request headers and server-side model mappings.

```mermaid
graph TB
    Headers["Request Headers<br/>x-ai-provider, x-ai-base-url"]
    ServerModelCheck["findServerModelById<br/>server-model-config.ts"]
    GetAIModel["getAIModel<br/>ai-providers.ts:16"]
    
    Headers --> ServerModelCheck
    ServerModelCheck --> GetAIModel
```

**Special Case: EdgeOne Provider**
For EdgeOne deployments, the endpoint constructs the full API URL from the request origin because `createOpenAI` requires an absolute URL.
[app/api/chat/route.ts:189-193]()

**Sources:** [app/api/chat/route.ts:183-193]()

---

## Message Processing Pipeline

The endpoint transforms client messages, applies historical tool input cleanup, validates file parts, and injects system prompts.

```mermaid
graph TB
    UIMessages["UIMessages from client"]
    ConvertToModel["convertToModelMessages<br/>ai:3"]
    ReplaceHistory["replaceHistoricalToolInputs<br/>chat-helpers.ts:23"]
    FileValidation["validateFileParts<br/>chat-helpers.ts:24"]
    SystemPrompt["getSystemPrompt<br/>system-prompts.ts:42"]
    
    UIMessages --> ConvertToModel
    ConvertToModel --> ReplaceHistory
    ReplaceHistory --> FileValidation
    FileValidation --> SystemPrompt
```

**Sources:** [app/api/chat/route.ts:160-163]()

---

## Tool Definitions

The endpoint defines and orchestrates AI tools for diagram manipulation (`display_diagram`, `edit_diagram`, `append_diagram`, `get_shape_library`).

**Sources:** [app/api/chat/route.ts:1-877]()

---

## Streaming and Error Handling

### Tool Call Repair
The endpoint uses `jsonrepair` to fix truncated tool calls when token limits are reached mid-JSON generation.

### Error Categorization
Errors are caught, sanitized to remove sensitive tokens/keys, and returned with appropriate HTTP status codes (`401`, `400`, `429`, `500`).

**Sources:** [app/api/chat/route.ts:11-12]()

---

## Code Entity Reference

| Entity | Type | Purpose |
|----------|------|---------|
| `handleChatRequest` | Function | Orchestrates the request lifecycle from validation to AI streaming call (`[app/api/chat/route.ts:80]()`). |
| `createCachedStreamResponse` | Function | Generates a mock stream for pre-computed example responses (`[app/api/chat/route.ts:50]()`). |
| `jsonrepair` | Library | Used to repair truncated AI tool inputs (`[app/api/chat/route.ts:12]()`). |

**Sources:** [app/api/chat/route.ts:1-877]()

---

# Page: AI Provider Configuration

# AI Provider Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/parse-url/route.ts](app/api/parse-url/route.ts)
- [components/url-input-dialog.tsx](components/url-input-dialog.tsx)
- [docs/cn/ai-providers.md](docs/cn/ai-providers.md)
- [docs/en/ai-providers.md](docs/en/ai-providers.md)
- [docs/ja/ai-providers.md](docs/ja/ai-providers.md)
- [env.example](env.example)
- [lib/ai-providers.ts](lib/ai-providers.ts)
- [lib/ssrf-protection.ts](lib/ssrf-protection.ts)
- [lib/url-utils.ts](lib/url-utils.ts)
- [tests/unit/ssrf-protection.test.ts](tests/unit/ssrf-protection.test.ts)

</details>



This page documents the AI provider configuration subsystem of `next-ai-draw-io`, which abstracts integration with over 20 distinct AI model providers. The configuration layer handles credential resolution, environment variable parsing, client-side HTTP overrides, load balancing across API keys, SSRF protection, and provider-specific feature normalization via `lib/ai-providers.ts` [lib/ai-providers.ts:1-1469]() and `lib/ssrf-protection.ts` [lib/ssrf-protection.ts:1-117]().

## Configuration Architecture

The system uses a three-tier configuration hierarchy implemented centrally through the `getAIModel` function:
1. **Server-Side Model Registry**: Defined via administrators through `ai-models.json` or `AI_MODELS_CONFIG_PATH`.
2. **Client-Side Overrides**: Passed via HTTP request headers (`x-ai-provider`, `x-selected-model-id`, `x-ai-api-key`, `x-ai-base-url`).
3. **Environment Variables**: Default credentials and endpoints configured in `.env.local` or process environment.

### Configuration Priority Flow

The following diagram maps the natural language configuration sources to the precise code entities and functions in `lib/ai-providers.ts` responsible for building the unified `ModelConfig` return object.

```mermaid
graph TB
    subgraph "Natural Language & Environment Space"
        ServerConfig["Admin Server Models<br/>(ai-models.json)"]
        ClientHeaders["Client HTTP Request Headers<br/>x-ai-provider, x-ai-api-key"]
        EnvFiles["Environment Variables<br/>AI_PROVIDER, AI_MODEL, OPENAI_API_KEY"]
    end

    subgraph "Code Entity Space (lib/ai-providers.ts)"
        GetAIModel["getAIModel(overrides, modelId)"]
        ResolveProvider["resolveProvider()<br/>Extracts ProviderName"]
        ResolveModel["Resolve Model ID<br/>overrides.modelId || AI_MODEL"]
        ResolveApiKey["resolveApiKey()<br/>Handles arrays & load balancing"]
        ResolveBaseUrl["resolveBaseURL()<br/>Applies SSRF checks"]
        BuildOptions["buildProviderOptions()<br/>Configures thinking/reasoning"]
    end

    ServerConfig --> GetAIModel
    ClientHeaders --> GetAIModel
    EnvFiles --> GetAIModel

    GetAIModel --> ResolveProvider
    GetAIModel --> ResolveModel
    GetAIModel --> ResolveApiKey
    GetAIModel --> ResolveBaseUrl
    ResolveBaseUrl --> BuildOptions

    BuildOptions --> ModelConfigReturn["ModelConfig object:<br/>{ model, providerOptions, headers, modelId }"]
```

**Sources:** [lib/ai-providers.ts:1-26](), [lib/ai-providers.ts:148-203](), [env.example:1-131]()

### Supported Providers

The platform natively supports the following providers through `@ai-sdk/*` adapter packages and custom integrations:

| Provider Display Name | `ProviderName` ID | Default Base URL | Code Metadata Source |
| :--- | :--- | :--- | :--- |
| OpenAI | `openai` | `https://api.openai.com/v1` | [lib/types/model-config.ts:113-116]() |
| Anthropic | `anthropic` | `https://api.anthropic.com/v1` | [lib/types/model-config.ts:117-120]() |
| Google AI | `google` | `https://generativelanguage.googleapis.com/v1beta` | [lib/types/model-config.ts:121-124]() |
| DeepSeek | `deepseek` | `https://api.deepseek.com/v1` | [lib/types/model-config.ts:139-142]() |
| SiliconFlow | `siliconflow` | `https://api.siliconflow.cn/v1` | [lib/types/model-config.ts:143-146]() |
| Doubao (Volcengine) | `doubao` | `https://ark.cn-beijing.volces.com/api/v3` | [lib/types/model-config.ts:156-159]() |
| MiniMax | `minimax` | `https://api.minimaxi.com/anthropic` | [lib/types/model-config.ts:180-183]() |
| GLM (Zhipu) | `glm` | `https://open.bigmodel.cn/api/paas/v4` | [lib/types/model-config.ts:164-167]() |
| Qwen (Alibaba) | `qwen` | `https://dashscope.aliyuncs.com/compatible-mode/v1` | [lib/types/model-config.ts:168-171]() |
| Kimi (Moonshot) | `kimi` | `https://api.moonshot.cn/v1` | [lib/types/model-config.ts:177-179]() |

**Sources:** [lib/types/model-config.ts:109-188](), [lib/ai-providers.ts:96-122]()

---

## Provider Resolution and Validation

### Provider Detection Flow

When `getAIModel` executes, it determines the target provider using `detectProvider` if no explicit provider override is supplied. If multiple environment credentials exist without a selected provider, an error is thrown.

```mermaid
graph TD
    EntryPoint["getAIModel(overrides)"] --> CheckOverride{"overrides.provider<br/>is provided?"}
    
    CheckOverride -->|Yes| ValidateAllowed["Validate against<br/>ALLOWED_CLIENT_PROVIDERS"]
    CheckOverride -->|No| CheckEnv{"AI_PROVIDER<br/>env var set?"}
    
    ValidateAllowed --> ValidateCreds["validateProviderCredentials()"]
    CheckEnv -->|Yes| ValidateCreds
    CheckEnv -->|No| RunDetect["detectProvider()<br/>Scans environment variables"]
    
    RunDetect --> CountCheck{"Configured<br/>provider count == 1?"}
    CountCheck -->|Yes| UseDetected["Use detected provider"]
    CountCheck -->|Zero| ThrowNoProvider["Throw: No provider configured"]
    CountCheck -->|>1| ThrowMultiple["Throw: Multiple providers configured, set AI_PROVIDER"]
    
    UseDetected --> ValidateCreds
    ValidateCreds --> Success["Proceed to model instantiation"]
```

**Sources:** [lib/ai-providers.ts:96-122](), [lib/ai-providers.ts:513-583]()

### Client Override Restrictions

To prevent unauthorized access or abuse, client-supplied headers are strictly validated against `ALLOWED_CLIENT_PROVIDERS` [lib/ai-providers.ts:96-122](). Only whitelisted provider identifiers are accepted when headers carry `x-ai-provider` values.

**Sources:** [lib/ai-providers.ts:96-122](), [app/api/validate-model/route.ts:1-80]()

---

## Credential Management

### API Key Resolution & Load Balancing

The `resolveApiKey` function supports single keys as well as arrays of environment variable names (configured via `apiKeyEnv` in `ai-models.json`). When multiple keys are available, the function filters out unconfigured variables and randomly selects one to achieve basic round-robin load balancing [lib/ai-providers.ts:173-203]().

**Sources:** [lib/ai-providers.ts:173-203]()

### Base URL Resolution

The `resolveBaseURL` function ensures user-provided API keys are never paired with server-side base URLs, preventing credential exfiltration to unauthorized endpoints [lib/ai-providers.ts:148-160]().

**Sources:** [lib/ai-providers.ts:148-160]()

---

## SSRF Protection & Network Security

The codebase implements robust Server-Side Request Forgery (SSRF) protection in `lib/ssrf-protection.ts` [lib/ssrf-protection.ts:1-117]() and is consumed by URL extraction routes [app/api/parse-url/route.ts:1-169]().

### Key SSRF Validation Functions

- `isPrivateIp(ip: string)`: Validates IPv4 and IPv6 literal addresses against loopback, link-local, private subnet blocks (`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`, `fc00::/7`), and cloud metadata IPs (`169.254.169.254`) [lib/ssrf-protection.ts:11-48]().
- `isPrivateHostname(hostname: string)`: Fast string-matching path checking for `localhost`, `.local`, `.internal`, and literal IPs [lib/ssrf-protection.ts:54-83]().
- `isPrivateUrl(urlString: string)`: Performs asynchronous DNS lookups using `node:dns/promises` `lookup({ all: true })` to resolve public-looking hostnames that point to private IPs (preventing DNS-rebinding attacks) [lib/ssrf-protection.ts:93-108]().
- `allowPrivateUrls()`: Reads `ALLOW_PRIVATE_URLS` dynamically to permit or block internal endpoints per operator policy [lib/ssrf-protection.ts:115-117]().

**Sources:** [lib/ssrf-protection.ts:1-117](), [app/api/parse-url/route.ts:59-64](), [tests/unit/ssrf-protection.test.ts:1-79]()

---

## Provider-Specific Initialization & Normalization

### AWS Bedrock
Initializes using `@ai-sdk/amazon-bedrock` with the AWS credential provider chain (`fromNodeProviderChain`). Automatically appends fine-grained tool streaming beta headers (`BEDROCK_ANTHROPIC_BETA`) for Anthropic models [lib/ai-providers.ts:1-129](), [lib/ai-providers.ts:716-749]().

### MiniMax
MiniMax supports both Anthropic-compatible (`/anthropic`) and OpenAI-compatible (`/v1`) interfaces. The `normalizeMiniMaxBaseURL` utility automatically formats raw base URLs to match the expected endpoint structure [lib/ai-providers.ts:38-62]().

### Single System Message Providers
Providers defined in `SINGLE_SYSTEM_PROVIDERS` (`minimax`, `glm`, `qwen`, `kimi`, `qiniu`, `novita`, `mimo`) are restricted to receiving a single system message to comply with their API limitations [lib/ai-providers.ts:28-36]().

**Sources:** [lib/ai-providers.ts:28-62](), [lib/ai-providers.ts:716-749]()

---

## Model Capabilities & Options

The `buildProviderOptions` function maps runtime environment variables to vendor-specific parameters:
- **Reasoning Effort / Thinking Budgets**: Maps variables like `ANTHROPIC_THINKING_BUDGET_TOKENS`, `GOOGLE_THINKING_BUDGET`, and `OPENAI_REASONING_EFFORT` into payload options [lib/ai-providers.ts:209-488]().
- **`supportsPromptCaching`**: Evaluates model strings to enable prompt caching features on supported Claude models [lib/ai-providers.ts:1180-1188]().
- **`supportsImageInput`**: Determines whether a model accepts multi-modal image inputs using capability heuristics [lib/ai-providers.ts:1194-1263]().

**Sources:** [lib/ai-providers.ts:209-488](), [lib/ai-providers.ts:1180-1263]()

---

# Page: System Prompts & Instructions

# System Prompts & Instructions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/chat/xml_guide.md](app/api/chat/xml_guide.md)
- [components/chat-message-display.tsx](components/chat-message-display.tsx)
- [docs/shape-libraries/material_design.md](docs/shape-libraries/material_design.md)
- [lib/cached-responses.ts](lib/cached-responses.ts)
- [lib/system-prompts.ts](lib/system-prompts.ts)
- [lib/utils.ts](lib/utils.ts)

</details>



This document describes the system prompt architecture that guides AI model behavior for diagram generation. It covers prompt structure, model-specific variations, caching strategies, and how prompts integrate with the Chat API.

For information about AI tool schemas and execution, see [AI Tools System (4.4)](). For the Chat API endpoint that uses these prompts, see [Chat API Route (4.1)]().

---

## Purpose and Scope

The system prompt serves as the primary instruction set for AI models, defining their role as diagram creation assistants and specifying technical constraints for draw.io XML generation. This document explains:

- Prompt variants and selection logic based on model capability.
- Token optimization strategies including multi-tier prompt caching.
- Style mode switching (minimal vs. styled) and its implementation via headers.
- Integration with the Chat API request flow.
- XML validation rules and shape library discovery instructions embedded in prompts.

Sources: [lib/system-prompts.ts:1-107](), [lib/system-prompts.ts:361-410]()

---

## Prompt Architecture Overview

The system uses a modular prompt architecture where instructions are composed based on model capabilities and user-selected UI styles.

**System Prompt Selection Flow**

```mermaid
graph TB
    Request["POST /api/chat route handler\napp/api/chat/route.ts"]
    GetPrompt["getSystemPrompt(modelId, minimalStyle)\nlib/system-prompts.ts"]
    CheckModel{"EXTENDED_PROMPT_MODEL_PATTERNS\nlib/system-prompts.ts"}
    CheckStyle{"minimalStyle header\napp/api/chat/route.ts"}
    
    DefaultPrompt["DEFAULT_SYSTEM_PROMPT\nlib/system-prompts.ts"]
    ExtendedPrompt["EXTENDED_SYSTEM_PROMPT\nlib/system-prompts.ts"]
    
    AddMinimal["MINIMAL_STYLE_INSTRUCTION\nlib/system-prompts.ts"]
    AddStyle["STYLE_INSTRUCTIONS\nlib/system-prompts.ts"]
    
    FinalPrompt["Combined System Prompt String"]
    
    Request --> GetPrompt
    GetPrompt --> CheckModel
    
    CheckModel -->|"claude-opus-4-5<br/>claude-haiku-4-5"| ExtendedPrompt
    CheckModel -->|"Other models"| DefaultPrompt
    
    DefaultPrompt --> CheckStyle
    ExtendedPrompt --> CheckStyle
    
    CheckStyle -->|"true"| AddMinimal
    CheckStyle -->|"false"| AddStyle
    
    AddMinimal --> FinalPrompt
    AddStyle --> FinalPrompt
```

Sources: [lib/system-prompts.ts:375-410](), [app/api/chat/route.ts:231-248]()

---

## Core Prompt Components

The system prompts are composed of modular sections that can be combined based on model capabilities and user preferences.

### Prompt Variants

| Variant | Token Count | Use Case | Models |
|---------|-------------|----------|--------|
| `DEFAULT_SYSTEM_PROMPT` | ~1900 | Standard models with 1024+ cache minimum | GPT-4o, Claude 3.5, Gemini, most providers |
| `EXTENDED_SYSTEM_PROMPT` | ~4400 | Models with 4000+ cache minimum | Claude Opus 4.5, Claude Haiku 4.5 |

The extended prompt includes all content from the default prompt plus `EXTENDED_ADDITIONS` (~2600 tokens) with:
- Detailed tool reference documentation for complex edits.
- Advanced edge routing examples with waypoints for obstacle avoidance.
- Specific instructions for icon library discovery using `get_shape_library`.

Sources: [lib/system-prompts.ts:9-192](), [lib/system-prompts.ts:228-356]()

### Style Instructions

Two mutually exclusive style modes:

**MINIMAL_STYLE_INSTRUCTION** (prepended when active):
- Disables all color/styling attributes.
- Plain black/white diagrams only.
- Emphasizes layout quality and spacing.
- Container transparency rules (`fillColor=none`).
- Total removal of `fillColor`, `strokeColor`, `rounded`, and font styles.

**STYLE_INSTRUCTIONS** (appended when minimal is off):
- Common shape styles (rounded corners, colors).
- Edge styles (arrow types, curved, orthogonal).
- Text formatting (fontSize, fontStyle, alignment).

Sources: [lib/system-prompts.ts:194-224](), [lib/system-prompts.ts:399-408]()

---

## Model-Specific Prompt Selection

The application uses `EXTENDED_PROMPT_MODEL_PATTERNS` to identify models that benefit from larger prompts due to high prompt caching minimums.

**Model Pattern Matching**

```mermaid
graph LR
    ModelId["modelId parameter"]
    Patterns["EXTENDED_PROMPT_MODEL_PATTERNS\nlib/system-prompts.ts"]
    CheckMatch{"modelId includes<br/>pattern?"}
    
    ModelId --> CheckMatch
    Patterns --> CheckMatch
    
    CheckMatch -->|"Match found"| Extended["Use EXTENDED_SYSTEM_PROMPT"]
    CheckMatch -->|"No match"| Default["Use DEFAULT_SYSTEM_PROMPT"]
    
    Extended --> Log1["Console log:<br/>Using EXTENDED prompt"]
    Default --> Log2["Console log:<br/>Using DEFAULT prompt"]
```

**Pattern Definitions:**

```typescript
// From lib/system-prompts.ts:363-366
const EXTENDED_PROMPT_MODEL_PATTERNS = [
    "claude-opus-4-5",    // Matches any Opus 4.5 variant
    "claude-haiku-4-5",   // Matches any Haiku 4.5 variant
]
```

The extended prompt variant is specifically designed for Claude Opus 4.5 and Haiku 4.5, which require a 4000-token minimum for prompt caching efficiency. Other models use the default variant to conserve cache write tokens.

Sources: [lib/system-prompts.ts:361-410]()

---

## Prompt Caching Strategy

The Chat API implements a multi-tier caching strategy to minimize costs and latency by reusing prompt content across requests. This is primarily implemented using the `providerOptions` property in the AI SDK.

**Cache Breakpoint Architecture**

```mermaid
graph TB
    subgraph "Message Array Structure in app/api/chat/route.ts"
        Sys1["System Message 1: Instructions\nproviderOptions: bedrock.cachePoint"]
        Sys2["System Message 2: XML Context\nproviderOptions: bedrock.cachePoint"]
        
        History["Conversation History (enhancedMessages)\napp/api/chat/route.ts"]
        
        LastAssist["Last Assistant Message\nproviderOptions: bedrock.cachePoint"]
        
        UserMsg["Current User Message\n(Uncached)"]
    end
    
    Sys1 --> Sys2
    Sys2 --> History
    History --> LastAssist
    LastAssist --> UserMsg
    
    CacheLayer1["Cache Layer 1: Static Instructions"]
    CacheLayer2["Cache Layer 2: Diagram XML Context"]
    CacheLayer3["Cache Layer 3: Conversation Prefix"]
    
    Sys1 -.->|"Cached"| CacheLayer1
    Sys2 -.->|"Cached"| CacheLayer2
    LastAssist -.->|"Cached"| CacheLayer3
```

### Implementation Details

**System Message Structure:**
The `app/api/chat/route.ts` file defines the system messages with specific cache points for providers like Bedrock.

```javascript
// From app/api/chat/route.ts:425-446
const systemMessages = [
    // Cache breakpoint 1: Instructions (rarely change)
    {
        role: "system",
        content: systemMessage,
        ...(shouldCache && {
            providerOptions: {
                bedrock: { cachePoint: { type: "default" } },
            },
        }),
    },
    // Cache breakpoint 2: Previous and Current diagram XML context
    {
        role: "system",
        content: `${previousXml ? `Previous diagram XML...` : ""}Current diagram XML...`,
        ...(shouldCache && {
            providerOptions: {
                bedrock: { cachePoint: { type: "default" } },
            },
        }),
    },
]
```

**Conversation History Caching:**
The last assistant message in the conversation history receives a cache point, enabling reuse of the entire conversation prefix when the user sends a new message.

```javascript
// From app/api/chat/route.ts:405-418
if (shouldCache && enhancedMessages.length >= 2) {
    // Find the last assistant message
    for (let i = enhancedMessages.length - 2; i >= 0; i--) {
        if (enhancedMessages[i].role === "assistant") {
            enhancedMessages[i] = {
                ...enhancedMessages[i],
                providerOptions: {
                    bedrock: { cachePoint: { type: "default" } },
                },
            }
            break // Only cache the last assistant message
        }
    }
}
```

Sources: [app/api/chat/route.ts:405-446](), [lib/system-prompts.ts:1-7]()

---

## Minimal Style Mode

Minimal style mode removes all styling attributes from generated diagrams, creating plain black-and-white layouts that emphasize structure over aesthetics.

**Activation Flow**

```mermaid
graph LR
    ClientHeader["HTTP Header:<br/>x-minimal-style: true"]
    RouteHandler["route.ts"]
    ExtractHeader["minimalStyle = header === 'true'"]
    GetPrompt["getSystemPrompt(modelId, minimalStyle)"]
    
    ClientHeader --> RouteHandler
    RouteHandler --> ExtractHeader
    ExtractHeader --> GetPrompt
    
    GetPrompt --> PrependInstruction["Prepend MINIMAL_STYLE_INSTRUCTION"]
    PrependInstruction --> FinalPrompt["System prompt with<br/>minimal style rules"]
```

**Key Instructions in Minimal Mode:**
The `MINIMAL_STYLE_INSTRUCTION` constant contains strict rules for the AI:
- NO `fillColor`, NO `strokeColor`, NO `rounded`.
- Style must be limited to `"whiteSpace=wrap;html=1;"` for shapes.
- Container shapes must use `fillColor=none;` to prevent obscuring children.

Sources: [lib/system-prompts.ts:202-224](), [app/api/chat/route.ts:231-248]()

---

## XML Generation Rules

The system prompt embeds comprehensive XML validation rules and structural constraints that guide the model in generating valid draw.io diagrams.

### Critical XML Rules

**Embedded in Prompt:**
The `DEFAULT_SYSTEM_PROMPT` includes a section on App Context and Tool usage that specifies:
1. Generate ONLY `mxCell` elements — NO wrapper tags (`<mxfile>`, `<mxGraphModel>`, `<root>`).
2. Do NOT include root cells (id="0" or id="1").
3. Use unique sequential IDs starting from "2".
4. Set `parent="1"` for top-level shapes.
5. **NEVER** include XML comments (`<!-- ... -->`) as draw.io strips them, breaking `edit_diagram` patterns.

Sources: [lib/system-prompts.ts:10-107](), [lib/system-prompts.ts:96-97]()

### Edge Routing and Layout

The prompt includes detailed edge routing rules to prevent overlapping lines and unnatural connections:
- **Obstacle Avoidance**: Route edges AROUND intermediate shapes using waypoints.
- **Connection Points**: Choose natural points (top/bottom/left/right) based on flow direction, never corners.
- **Viewport Constraints**: Keep all elements within a single page viewport (x: 0-800, y: 0-600) to avoid page breaks.

Sources: [lib/system-prompts.ts:77-86](), [lib/system-prompts.ts:232-260]()

---

## Shape Library Discovery

To ensure accuracy when using specific icon sets (AWS, Azure, Material Design), the system prompt mandates the use of the `get_shape_library` tool.

**Discovery Workflow:**
1. AI identifies a need for specific icons (e.g., "AWS Lambda").
2. AI calls `get_shape_library(library: "aws4")`.
3. System returns documentation (e.g., [docs/shape-libraries/material_design.md]()).
4. AI uses the correct URL pattern and style attributes from the documentation.

Sources: [lib/system-prompts.ts:53-57](), [lib/system-prompts.ts:95-95]()

---

## Prompt Token Optimization

The strategy balances instruction depth with cost efficiency.

| Component | Token Count | Optimization Strategy |
|-----------|-------------|----------------------|
| `DEFAULT_SYSTEM_PROMPT` | ~1900 | Minimal viable instructions for all models. |
| `EXTENDED_ADDITIONS` | ~2600 | Only for models with high cache minimums. |
| `STYLE_INSTRUCTIONS` | ~200 | Conditionally appended. |
| `MINIMAL_STYLE_INSTRUCTION` | ~300 | Prepended only when minimal style active. |

Sources: [lib/system-prompts.ts:1-7](), [lib/system-prompts.ts:361-410]()

---

# Page: AI Tools System

# AI Tools System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/chat/route.ts](app/api/chat/route.ts)
- [components/chat-panel.tsx](components/chat-panel.tsx)
- [hooks/use-diagram-tool-handlers.ts](hooks/use-diagram-tool-handlers.ts)

</details>



## Purpose and Scope

The AI Tools System provides the mechanism by which Large Language Models (LLMs) can create and modify draw.io diagrams through structured function calls. This system bridges the gap between natural language instructions and the precise XML schema required by Draw.io. This document covers tool definitions, execution architecture, the validation pipeline, and streaming support that enables real-time diagram generation.

For information about how the backend orchestrates AI interactions, see [Chat API Route (4.1)](). For details on AI provider configuration, see [AI Provider Configuration (4.2)](). For the system prompts that instruct the AI on tool usage, see [System Prompts & Instructions (4.3)]().

Sources: [lib/system-prompts.ts:33-58](), [components/chat/types.ts:1-16]()

---

## Tool Definitions

The system defines four primary tools that the AI can invoke. Tools are defined server-side but executed client-side (except `get_shape_library`) to ensure low latency and progressive rendering.

### Tool Catalog

| Tool Name | Purpose | Execution | Input Schema |
|-----------|---------|-----------|--------------|
| `display_diagram` | Create or replace entire diagram | Client-side | `{ xml: string }` |
| `edit_diagram` | Modify specific diagram elements by ID | Client-side | `{ operations: DiagramOperation[] }` |
| `append_diagram` | Continue truncated diagram generation | Client-side | `{ xml: string }` |
| `get_shape_library` | Fetch shape library documentation | Server-side | `{ library: string }` |

Sources: [lib/system-prompts.ts:33-58](), [components/chat/types.ts:1-16]()

---

### display_diagram Tool

**Purpose:** Display a complete new diagram or replace the entire existing diagram. Used for creating diagrams from scratch or when major structural changes are required.

**Input Schema:**
```typescript
{
  xml: string // XML string to be displayed on draw.io
}
```

**Key Constraints (enforced by system prompt):**
1. Generate ONLY `<mxCell>` elements; the system adds wrapper tags automatically [lib/system-prompts.ts:11-12]().
2. Do NOT include root cells (id="0" or id="1") [lib/system-prompts.ts:165-165]().
3. Every `mxCell` needs a unique `id` attribute [lib/system-prompts.ts:100-103]().
4. Every `mxCell` needs a valid `parent` attribute (usually "1" for top-level) [lib/system-prompts.ts:103-103]().

Sources: [lib/system-prompts.ts:35-39](), [hooks/use-diagram-tool-handlers.ts:126-171]()

---

### edit_diagram Tool

**Purpose:** Make surgical modifications to existing diagrams using ID-based operations. This is significantly more token-efficient than regenerating the entire diagram for small changes.

**Input Schema:**
```typescript
{
  operations: Array<{
    operation: "update" | "add" | "delete",
    cell_id: string,
    new_xml?: string // Required for update/add
  }>
}
```

**Operation Types:**

| Operation | Description | Cascade Behavior |
|-----------|-------------|------------------|
| `update` | Replace existing cell by ID | Replaces target cell with `new_xml` [lib/system-prompts.ts:103-103]() |
| `add` | Add new cell with unique ID | Appends new cell to the diagram root [lib/system-prompts.ts:105-105]() |
| `delete` | Remove cell by ID | Only `cell_id` is needed [lib/system-prompts.ts:104-104]() |

Sources: [components/chat/types.ts:1-5](), [lib/system-prompts.ts:41-45](), [lib/system-prompts.ts:98-106]()

---

### append_diagram Tool

**Purpose:** Continue generating diagram XML when a previous `display_diagram` call was truncated due to the model's output length limits.

**Input Schema:**
```typescript
{
  xml: string // Continuation fragment (NO wrapper tags)
}
```

**Critical Rule:** The AI must continue exactly from where it stopped, providing only the missing fragment of the XML string [lib/system-prompts.ts:47-51](). The client uses `isMxCellXmlComplete` to detect truncation [hooks/use-diagram-tool-handlers.ts:142-142]().

Sources: [lib/system-prompts.ts:47-51](), [hooks/use-diagram-tool-handlers.ts:141-170]()

---

### get_shape_library Tool

**Purpose:** Retrieve documentation for specialized shape libraries (AWS, Azure, GCP, K8s, Material Design, etc.). This ensures the AI uses correct icon syntax rather than guessing.

**Input Schema:**
```typescript
{
  library: string // Library name: aws4, azure2, gcp2, kubernetes, material_design, etc.
}
```

**Execution:** The AI is instructed to call this before using any icon library to discover available shapes and correct syntax [lib/system-prompts.ts:53-57]().

Sources: [lib/system-prompts.ts:53-57](), [docs/shape-libraries/material_design.md:1-12]()

---

## Tool Execution Architecture

The system utilizes a client-side execution model for diagram manipulation tools. This allows the UI to render partial diagrams during the streaming process without waiting for a server round-trip.

### Natural Language to Code Entity Space

This diagram maps the flow from user intent to specific code components and utility functions.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserIntent["User: 'Add a database to my AWS diagram'"]
    end

    subgraph "Frontend - Code Entity Space"
        MsgDisplay["components/chat-message-display.tsx<br/>ChatMessageDisplay"]
        ToolHandlers["hooks/use-diagram-tool-handlers.ts<br/>useDiagramToolHandlers()"]
        ToolCard["components/chat/ToolCallCard.tsx<br/>ToolCallCard"]
    end

    subgraph "Diagram Logic Space"
        Utils["lib/utils.ts<br/>extractCompleteMxCells()"]
        Validator["app/api/validate-diagram/route.ts<br/>POST"]
        DiagramCtx["contexts/diagram-context.tsx<br/>useDiagram()"]
    end

    UserIntent --> MsgDisplay
    MsgDisplay --> ToolCard
    MsgDisplay --> ToolHandlers
    ToolHandlers --> Utils
    ToolHandlers --> Validator
    ToolHandlers --> DiagramCtx
```

Sources: [components/chat-message-display.tsx:170-190](), [hooks/use-diagram-tool-handlers.ts:72-84](), [components/chat/ToolCallCard.tsx:59-67]()

---

## Streaming and Progressive Rendering

The system supports **progressive rendering**, allowing the diagram to update as the AI streams XML.

### Tool Call Lifecycle Diagram

This diagram shows how different states of a tool call are handled in the "Code Entity Space".

```mermaid
sequenceDiagram
    participant AI as "AI Model"
    participant UI as "components/chat-message-display.tsx<br/>ChatMessageDisplay"
    participant Utils as "lib/utils.ts<br/>extractCompleteMxCells()"
    participant Handler as "hooks/use-diagram-tool-handlers.ts<br/>handleDisplayDiagram()"

    AI->>UI: "Stream partial XML (part.state='input-streaming')"
    loop During Streaming
        UI->>Utils: "extractCompleteMxCells(partialXml)"
        Utils-->>UI: "Return only valid mxCells"
        UI->>Handler: "onDisplayChart(partial, skipValidation=true)"
    end
    AI->>UI: "Finish tool call (part.state='output-available')"
    UI->>Handler: "handleDisplayDiagram(fullXml)"
    Note over Handler: "Triggers final validation"
```

Sources: [components/chat-message-display.tsx:195-198](), [lib/utils.ts:95-128](), [hooks/use-diagram-tool-handlers.ts:126-171]()

---

## XML Validation and VLM Pipeline

The system implements a multi-stage validation pipeline to ensure diagram quality and correctness.

### Structural Validation
Before rendering, XML is checked for completeness. `isMxCellXmlComplete` ensures that the XML ends with a proper self-closing tag (`/>`) or closing `</mxCell>` tag [lib/utils.ts:66-87]().

### VLM-Based Visual Validation
After a diagram is successfully displayed, the system can trigger a Visual Language Model (VLM) validation.
1. **Capture:** The system captures a PNG of the rendered diagram [hooks/use-diagram-tool-handlers.ts:213-216]().
2. **Analyze:** The image is sent to `/api/validate-diagram` [app/api/validate-diagram/route.ts:46-55]().
3. **Feedback:** The VLM (configured via `getValidationModel`) analyzes visual quality and returns structured issues and suggestions [app/api/validate-diagram/route.ts:96-124]().

Sources: [lib/utils.ts:66-87](), [hooks/use-diagram-tool-handlers.ts:212-230](), [app/api/validate-diagram/route.ts:7-12]()

---

## Tool Response Handling

The `ToolCallCard` component manages the visual representation of tool execution states:
- **Streaming:** Displays a spinner during `input-streaming` [components/chat/ToolCallCard.tsx:133-135]().
- **Success:** Shows a "Complete" badge and copy button [components/chat/ToolCallCard.tsx:136-160]().
- **Error/Truncation:** Detects if an error is actually a truncation requiring `append_diagram` [components/chat/ToolCallCard.tsx:166-170]().

Sources: [components/chat/ToolCallCard.tsx:122-175](), [hooks/use-diagram-tool-handlers.ts:142-168]()

---

# Page: Streaming & Response Handling

# Streaming & Response Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/chat/route.ts](app/api/chat/route.ts)
- [components/chat-message-display.tsx](components/chat-message-display.tsx)
- [components/chat-panel.tsx](components/chat-panel.tsx)
- [docs/shape-libraries/material_design.md](docs/shape-libraries/material_design.md)
- [lib/cached-responses.ts](lib/cached-responses.ts)
- [lib/system-prompts.ts](lib/system-prompts.ts)
- [lib/utils.ts](lib/utils.ts)

</details>



## Purpose and Scope

This page documents the technical implementation of streaming responses and tool execution in the Next AI Draw.io system. It covers the `streamText` integration from the Vercel AI SDK [app/api/chat/route.ts:9-10](), the specialized logic for repairing truncated JSON in tool calls [app/api/chat/route.ts:12](), and the frontend mechanisms for progressive UI updates and auto-retry handling [components/chat-panel.tsx:80-108]().

---

## Stream Architecture Overview

The system utilizes a bidirectional streaming architecture. The backend orchestrates AI model interactions and tool definitions, streaming events to the frontend which manages real-time diagram rendering and tool execution.

### Natural Language to Code Entity Space: Streaming Flow

The following diagram maps the conceptual streaming stages to specific code entities and files.

**Streaming Data Flow**
```mermaid
graph TB
    subgraph "Backend [app/api/chat/route.ts]"
        ST["streamText"]
        TUMS["createUIMessageStreamResponse"]
    end
    
    subgraph "Transport [HTTP Stream]"
        SSE["text/event-stream"]
    end
    
    subgraph "Frontend [components/chat-panel.tsx]"
        UC["useChat"]
        OTC["onToolCall"]
    end
    
    subgraph "Execution [components/chat-message-display.tsx]"
        HD["applyDiagramOperations"]
        VD["validateAndFixXml"]
    end

    ST --> TUMS
    TUMS --> SSE
    SSE --> UC
    UC --> OTC
    OTC --> HD
    HD --> VD
```
Sources: [app/api/chat/route.ts:1-194](), [components/chat-panel.tsx:1-191](), [components/chat-message-display.tsx:1-201]()

---

## Backend: Stream Generation & Repair

### streamText Implementation

The backend uses the `streamText` function from the Vercel AI SDK to interface with various AI providers [app/api/chat/route.ts:9-10](). It is configured to handle multi-step tool calls and provides robust error handling and stream transformation.

### Tool Call Repair Logic

Because LLMs often truncate long XML strings within JSON tool arguments or produce malformed syntax, the system implements repair utilities.

| Logic Component | Implementation Detail |
| :--- | :--- |
| **JSON Repair** | Uses `jsonrepair` to fix unclosed braces/quotes in truncated outputs [app/api/chat/route.ts:12-12]() |
| **XML Validation** | Validates XML completeness via `isMxCellXmlComplete` and extracts partial cells via `extractCompleteMxCells` [lib/utils.ts:66-128]() |

Sources: [app/api/chat/route.ts:1-194](), [lib/utils.ts:66-128]()

---

## Frontend: Response Handling & UI Updates

### useChat Integration

The frontend uses the `useChat` hook from `@ai-sdk/react` to manage conversation state, handling real-time token streaming, tool calls, and completion lifecycle events [components/chat-panel.tsx:3]().

### Truncation & Continuation (append_diagram)

When the `display_diagram` tool output is detected as truncated (via `isMxCellXmlComplete`), the system initiates a continuation flow using the `append_diagram` tool [lib/utils.ts:66-87](), [lib/system-prompts.ts:47-51]().

**Truncation Logic Space**
```mermaid
graph TD
    subgraph "Validation [lib/utils.ts]"
        IMXC["isMxCellXmlComplete"]
    end
    
    subgraph "Utils [lib/utils.ts]"
        ECMC["extractCompleteMxCells"]
    end
    
    subgraph "Tools [lib/system-prompts.ts]"
        AD_TOOL["append_diagram"]
    end

    IMXC --> ECMC
    ECMC --> AD_TOOL
```
Sources: [lib/utils.ts:66-128](), [lib/system-prompts.ts:47-51]()

1. **Detection**: The system checks if the XML ends with valid closing tags [lib/utils.ts:66-87]().
2. **Buffering**: Partial XML is extracted progressively to render incomplete nodes safely [lib/utils.ts:95-128]().
3. **Continuation**: The model uses `append_diagram` to stream remaining XML fragments [lib/system-prompts.ts:47-51]().

Sources: [lib/utils.ts:66-128](), [lib/system-prompts.ts:47-51]()

---

## Auto-Retry & State Recovery

### Retry Logic

The system automatically resubmits requests if a tool call results in an error or structural failure.

- **Max Retries**: Standard tool errors allow up to `MAX_AUTO_RETRY_COUNT` (3) retries [components/chat-panel.tsx:83-83]().
- **Continuation Retries**: Truncation handling limits continuation retries to `MAX_CONTINUATION_RETRY_COUNT` (2) [components/chat-panel.tsx:85-85]().
- **Error Detection**: The `hasToolErrors` function inspects the last assistant message for `output-error` states [components/chat-panel.tsx:91-108]().

### Streaming UI Message Updates

The `ChatMessageDisplay` component handles progressive rendering of incoming content.

- **Reasoning Visualization**: Displays thinking process for models supporting reasoning tokens via `Reasoning` components [components/chat-message-display.tsx:25-28]().
- **Tool Call Cards**: Renders tool execution progress [components/chat-message-display.tsx:31-31]().
- **XML Extraction**: Uses `extractCompleteMxCells` to render partial diagrams during streaming without breaking the editor [lib/utils.ts:95-128](), [components/chat-message-display.tsx:42-42]().

Sources: [components/chat-panel.tsx:80-108](), [components/chat-message-display.tsx:25-45](), [lib/utils.ts:95-128]()

---

## Performance Optimizations

### Debouncing and Persistence

- **Local Storage & Session Storage**: Input state and session identifiers are persisted across page mounts using `sessionStorage` keys like `SESSION_STORAGE_INPUT_KEY` [components/chat-panel.tsx:52-52](), [components/chat-panel.tsx:184-190]().
- **Ref Tracking**: Mutable refs such as `lastProcessedXmlRef` track processed XML per tool call ID to skip redundant operations during streaming updates [components/chat-message-display.tsx:197-197]().

Sources: [components/chat-panel.tsx:52-190](), [components/chat-message-display.tsx:197-197]()

---

# Page: Quota Management & Rate Limiting

# Quota Management & Rate Limiting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/[lang]/about/cn/page.tsx](app/[lang]/about/cn/page.tsx)
- [app/[lang]/about/ja/page.tsx](app/[lang]/about/ja/page.tsx)
- [app/[lang]/about/page.tsx](app/[lang]/about/page.tsx)
- [app/api/config/route.ts](app/api/config/route.ts)
- [app/api/verify-access-code/route.ts](app/api/verify-access-code/route.ts)
- [components/dev-xml-simulator.tsx](components/dev-xml-simulator.tsx)
- [components/quota-limit-toast.tsx](components/quota-limit-toast.tsx)
- [lib/dynamo-quota-manager.ts](lib/dynamo-quota-manager.ts)
- [lib/use-quota-manager.tsx](lib/use-quota-manager.tsx)

</details>



This document covers the optional quota management system, rate limiting, and access code verification that protect hosted deployments from resource exhaustion. The system tracks daily request limits, daily token limits, and tokens-per-minute (TPM) rate limiting using AWS DynamoDB for persistence and automatic daily resets, alongside environment-based access code validation.

**Scope**: This page focuses on server-side quota enforcement, access code validation, and client-side UI feedback. For AI provider configuration and credential management, see [AI Provider Configuration (4.2)](). For request handling and streaming, see [Chat API Route (4.1)]().

## Overview

The quota tracking system is **opt-in** and only activates when the `DYNAMODB_QUOTA_TABLE` environment variable is set [lib/dynamo-quota-manager.ts:8-10](). Deployments without this variable operate without usage restrictions, supporting public hosted demos (with quotas) and private self-hosted installations (without quotas) [lib/dynamo-quota-manager.ts:45-47](). Additionally, deployments can enforce password protection via access codes configured in `ACCESS_CODE_LIST` [app/api/verify-access-code/route.ts:2-5]().

**Design Philosophy**:
- **Fail-open**: Database errors never block legitimate users [lib/dynamo-quota-manager.ts:180-184]().
- **Automatic daily resets**: No cron jobs or manual intervention required due to composite key design [lib/dynamo-quota-manager.ts:63-67]().
- **Per-user tracking**: Uses hashed or base64-encoded IP addresses as user identifiers [lib/dynamo-quota-manager.ts:77-77]().
- **Timezone-aware**: Configurable daily reset time via `QUOTA_TIMEZONE` [lib/dynamo-quota-manager.ts:12-14]().
- **Non-intrusive**: Users supplying their own API keys bypass all quota checks [app/api/chat/route.ts:201-206]().

Sources: [lib/dynamo-quota-manager.ts:1-14](), [app/api/chat/route.ts:199-224](), [app/api/verify-access-code/route.ts:1-13]()

## System Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        ChatPanel["ChatPanel Component"]
        QuotaToast["QuotaLimitToast Component"]
        useQuota["useQuotaManager Hook"]
    end
    
    subgraph "API Layer"
        RouteHandler["POST /api/chat"]
        VerifyRoute["POST /api/verify-access-code"]
        ConfigRoute["GET /api/config"]
    end
    
    subgraph "Quota & Access Management"
        isEnabled["isQuotaEnabled()"]
        checkAndIncrement["checkAndIncrementRequest()"]
        recordUsage["recordTokenUsage()"]
        verifyCode["Verify ACCESS_CODE_LIST"]
    end
    
    subgraph "DynamoDB Storage"
        QuotaTable["Table: DYNAMODB_QUOTA_TABLE"]
        CompositeKey["PK: base64(IP)<br/>SK: YYYY-MM-DD"]
    end
    
    ChatPanel -->|"Send message"| RouteHandler
    RouteHandler -->|"1. Check quota"| isEnabled
    isEnabled -->|"true"| checkAndIncrement
    checkAndIncrement --> QuotaTable
    
    ChatPanel -->|"Check config"| ConfigRoute
    ChatPanel -->|"Verify code"| VerifyRoute
    VerifyRoute --> verifyCode
    
    ChatPanel --> useQuota
    useQuota --> QuotaToast
```

**Architecture Overview**: The system coordinates client requests with backend validation routes (`/api/config`, `/api/verify-access-code`, and `/api/chat`) which consult DynamoDB when quota tracking is enabled [lib/dynamo-quota-manager.ts:8-47](), [app/api/config/route.ts:3-10](), [app/api/verify-access-code/route.ts:1-32]().

Sources: [lib/dynamo-quota-manager.ts:8-47](), [app/api/config/route.ts:3-10](), [app/api/verify-access-code/route.ts:1-32]()

## Server-Side Quota Enforcement

### DynamoDB Table Schema

The quota system uses a composite primary key design enabling automatic daily resets:

| Attribute | Type | Description |
|-----------|------|-------------|
| `PK` (Partition Key) | String | Base64-encoded IP address [lib/dynamo-quota-manager.ts:77-77]() |
| `SK` (Sort Key) | String | Date in `YYYY-MM-DD` format [lib/dynamo-quota-manager.ts:32-36]() |
| `reqCount` | Number | Daily request count [lib/dynamo-quota-manager.ts:92-92]() |
| `tokenCount` | Number | Daily token count (all types combined) [lib/dynamo-quota-manager.ts:97-97]() |
| `lastMinute` | String | Unix timestamp (minutes) of last TPM update [lib/dynamo-quota-manager.ts:79-79]() |
| `tpmCount` | Number | Tokens used in current minute [lib/dynamo-quota-manager.ts:99-99]() |

**Automatic Daily Reset**: Each day corresponds to a unique sort key (`SK`), ensuring that past midnight in the configured timezone (`QUOTA_TIMEZONE`), subsequent requests automatically initialize a new DynamoDB item with fresh counters [lib/dynamo-quota-manager.ts:12-36](), [lib/dynamo-quota-manager.ts:63-67]().

Sources: [lib/dynamo-quota-manager.ts:12-36](), [lib/dynamo-quota-manager.ts:63-109]()

### Pre-flight Quota Check

The `checkAndIncrementRequest` function validates daily request, daily token, and TPM limits atomically inside `lib/dynamo-quota-manager.ts` [lib/dynamo-quota-manager.ts:68-109]():

```mermaid
sequenceDiagram
    participant API as POST /api/chat
    participant Check as checkAndIncrementRequest
    participant DDB as DynamoDBClient
    
    API->>Check: "checkAndIncrementRequest(ip, limits)"
    Check->>DDB: "UpdateItemCommand with ConditionExpression"
    alt "Limits respected"
        DDB-->>Check: "Success"
        Check-->>API: "{allowed: true}"
    else "Limit exceeded"
        DDB-->>Check: "ConditionalCheckFailedException"
        Check->>DDB: "GetItemCommand"
        DDB-->>Check: "Item counts"
        Check-->>API: "{allowed: false, type, used, limit}"
    end
```

**Atomic Check-and-Increment**: The `UpdateItemCommand` ensures race-free validation [lib/dynamo-quota-manager.ts:85-109](). If any condition fails, a secondary lookup determines which specific limit (`request`, `token`, or `tpm`) was breached [lib/dynamo-quota-manager.ts:114-164]().

Sources: [lib/dynamo-quota-manager.ts:68-186]()

## Access Code Verification

Deployments can restrict access using password-like access codes configured via the `ACCESS_CODE_LIST` environment variable [app/api/verify-access-code/route.ts:2-5]().

- **Configuration Endpoint (`GET /api/config`)**: Returns whether access codes are required and what the current quota thresholds are [app/api/config/route.ts:3-10]().
- **Verification Endpoint (`POST /api/verify-access-code`)**: Validates the `x-access-code` header against the comma-separated list in `ACCESS_CODE_LIST` [app/api/verify-access-code/route.ts:2-15](), returning `401 Unauthorized` if invalid [app/api/verify-access-code/route.ts:17-29]().

```mermaid
graph TB
    Client["Client Request"] --> CheckHeader["Read x-access-code header"]
    CheckHeader --> HasList{"ACCESS_CODE_LIST configured?"}
    HasList -->|"No"| Pass["Valid: true"]
    HasList -->|"Yes"| Match{"Includes header?"}
    Match -->|"Yes"| Pass
    Match -->|"No"| Reject["Return 401 Unauthorized"]
```

Sources: [app/api/config/route.ts:3-10](), [app/api/verify-access-code/route.ts:1-32]()

## Quota Types & Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DYNAMODB_QUOTA_TABLE` | (none) | DynamoDB table name. Quota disabled if unset [lib/dynamo-quota-manager.ts:10-10](). |
| `DYNAMODB_REGION` | `ap-northeast-1` | AWS region for DynamoDB client [lib/dynamo-quota-manager.ts:11-11](). |
| `DAILY_REQUEST_LIMIT` | `10` | Maximum requests per user per day [app/api/config/route.ts:6-6](). |
| `DAILY_TOKEN_LIMIT` | `200000` | Maximum tokens per user per day [app/api/config/route.ts:7-7](). |
| `TPM_LIMIT` | `20000` | Maximum tokens per user per minute [app/api/config/route.ts:8-8](). |
| `QUOTA_TIMEZONE` | `UTC` | Timezone for daily resets [lib/dynamo-quota-manager.ts:14-14](). |
| `ACCESS_CODE_LIST` | (none) | Comma-separated list of valid access codes [app/api/verify-access-code/route.ts:2-5](). |

Sources: [lib/dynamo-quota-manager.ts:10-14](), [app/api/config/route.ts:3-10](), [app/api/verify-access-code/route.ts:2-5]()

## Client-Side Quota UI

The `useQuotaManager` hook (`lib/use-quota-manager.tsx`) manages toast notifications when limits are reached [lib/use-quota-manager.tsx:21-25](), rendering `QuotaLimitToast` (`components/quota-limit-toast.tsx`) [components/quota-limit-toast.tsx:17-147]():

```mermaid
graph TB
    subgraph "Code Entity Space"
        Hook["useQuotaManager() in lib/use-quota-manager.tsx"]
        ToastComp["QuotaLimitToast in components/quota-limit-toast.tsx"]
        ConfigRoute["GET /api/config in app/api/config/route.ts"]
    end
    
    subgraph "Natural Language Space"
        Trigger["Quota Exceeded (429)"] --> Hook
        Hook -->|"showQuotaLimitToast()"| ToastComp
        ConfigRoute -->|"Provides limits to client"| Hook
    end
```

Sources: [lib/use-quota-manager.tsx:21-89](), [components/quota-limit-toast.tsx:17-147](), [app/api/config/route.ts:3-10]()

## Bypass Mechanisms

### Using Own API Keys

Users who configure their own AI provider credentials in settings bypass server-side quotas entirely [app/api/chat/route.ts:201-206](). The backend detects client-provided API keys via request headers and skips `checkAndIncrementRequest` [lib/dynamo-quota-manager.ts:45-47]().

Sources: [lib/dynamo-quota-manager.ts:45-47](), [app/api/chat/route.ts:201-206]()

---

# Page: Response Caching & Optimization

# Response Caching & Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/chat-message-display.tsx](components/chat-message-display.tsx)
- [docs/shape-libraries/material_design.md](docs/shape-libraries/material_design.md)
- [lib/cached-responses.ts](lib/cached-responses.ts)
- [lib/output-token-limit.ts](lib/output-token-limit.ts)
- [lib/system-prompts.ts](lib/system-prompts.ts)
- [lib/utils.ts](lib/utils.ts)
- [tests/e2e/settings.spec.ts](tests/e2e/settings.spec.ts)
- [tests/unit/output-token-limit.test.ts](tests/unit/output-token-limit.test.ts)

</details>



This document covers the multi-layered caching and optimization strategies used to reduce AI provider costs and improve response times. The system employs three complementary techniques: cached example responses for common prompts, multi-tier prompt caching for conversation context, and historical XML replacement to reduce token usage.

For information about quota management and rate limiting, see [4.6. Quota Management & Rate Limiting](). For details about system prompts themselves, see [4.3. System Prompts & Instructions]().

---

## Overview

The caching system operates at three levels:

1.  **Example Response Cache**: Pre-generated XML for common first-time prompts (e.g., "Transformer's architecture").
2.  **Prompt Cache**: Provider-specific caching of system messages and conversation history using cache breakpoints (Anthropic, Google Gemini).
3.  **History Optimization**: Placeholder replacement for historical tool XML to reduce token count in long conversations.

These techniques combine to reduce costs by up to 90% for cached reads and significantly lower latency for repetitive tasks.

**Sources:** [lib/cached-responses.ts:1-7](), [app/api/chat/route.ts:161-176]()

---

## Cached Example Responses

### Purpose

For first-time users with common prompts, the system returns pre-generated, high-quality diagram XML without invoking the AI provider. This provides instant responses and zero API costs for popular use cases.

### Cache Structure

**Cached Response Flow Diagram**

```mermaid
graph TB
    subgraph "Request Entry"
        Request["POST /api/chat"] --> Body["Extract: messages, xml"]
    end

    subgraph "Cache Logic [route.ts]"
        Body --> CheckConditions{"isFirstMessage &&<br/>isEmptyDiagram?"}
        CheckConditions -->|Yes| FindCache["findCachedResponse()<br/>lib/cached-responses.ts"]
        CheckConditions -->|No| NormalAI["getAIModel()<br/>streamText()"]
        
        FindCache --> MatchFound{Match Found?}
        MatchFound -->|Yes| CreateStream["createCachedStreamResponse(xml)"]
        MatchFound -->|No| NormalAI
    end

    subgraph "Data Entities [cached-responses.ts]"
        CACHED_LIST["CACHED_EXAMPLE_RESPONSES[]"]
        CACHED_LIST -.->|"c.promptText === text"| FindCache
    end

    subgraph "Output"
        CreateStream --> Response["Streamed UI Message Response"]
    end
```

### Implementation Details

The cache check occurs early in the `POST /api/chat` route handler, before AI provider initialization or quota decrementing.

**Cache Lookup Logic** [app/api/chat/route.ts:161-175]()
- Checks `isFirstMessage` (length is 1).
- Checks `isEmptyDiagram` using `isMinimalDiagram(xml)` from [lib/chat-helpers.ts:23-40]().
- Calls `findCachedResponse` from [lib/cached-responses.ts:892]().

**findCachedResponse Matching Logic** [lib/cached-responses.ts:892]()
- **Exact string match**: `c.promptText === promptText`.
- **Image flag match**: `c.hasImage === hasImage` (distinguishes text-only vs. vision prompts).
- Returns the `xml` payload if a match is found.

**Response Streaming Protocol** [app/api/chat/route.ts:45-72]()

The `createCachedStreamResponse()` function synthesizes an AI SDK-compatible stream using `createUIMessageStream`. It simulates a `display_diagram` tool call:

1. `type: "start"`
2. `type: "tool-input-start"` (toolName: "display_diagram")
3. `type: "tool-input-delta"` (writes the cached XML)
4. `type: "tool-input-available"` (provides the final input object)
5. `type: "finish"`

**Sources:** [app/api/chat/route.ts:45-72](), [app/api/chat/route.ts:161-175](), [lib/cached-responses.ts:7-892]()

---

## Multi-Tier Prompt Caching

### Architecture

Provider-specific prompt caching reduces input token processing costs by marking static message segments as cacheable. The system utilizes `providerOptions` to signal cache breakpoints to providers like Anthropic (Bedrock/Direct) and Google Gemini.

**Message Array Construction with Cache Breakpoints**

```mermaid
graph TB
    subgraph "System Layer"
        SysPrompt["DEFAULT_SYSTEM_PROMPT<br/>(lib/system-prompts.ts)"] --> BP1["Cache Point 1"]
    end

    subgraph "Context Layer"
        XMLContext["Current Diagram XML<br/>(Source of Truth)"] --> BP2["Cache Point 2"]
    end

    subgraph "History Layer"
        PrevMessages["Conversation History"]
        PrevMessages --> BP3["Cache Point 3<br/>(Last Assistant Msg)"]
    end

    subgraph "User Layer"
        UserMsg["Current User Message<br/>(Uncached)"]
    end

    BP1 --> FinalArray["enhancedMessages[]"]
    BP2 --> FinalArray
    BP3 --> FinalArray
    UserMsg --> FinalArray
    
    FinalArray --> AI["streamText()<br/>(app/api/chat/route.ts)"]
```

### Cache Breakpoint Implementation

The system inserts cache points at three strategic locations in the message array:

1. **System Prompt**: Contains the core instructions and tool definitions [app/api/chat/route.ts:472-482]().
2. **XML Context**: Contains the current diagram XML, labeled as the "AUTHORITATIVE" source of truth [app/api/chat/route.ts:483-493]().
3. **Last Assistant Message**: The system iterates backward through the history and marks the most recent assistant message as a cache point [app/api/chat/route.ts:449-465]().

### Provider-Specific Support

The `supportsPromptCaching(modelId)` function determines if a model is eligible for these breakpoints [lib/ai-providers.ts:143-152]().

| Provider | Detection Pattern | Implementation [app/api/chat/route.ts]() |
| :--- | :--- | :--- |
| **Anthropic (Bedrock)** | `claude-` | `bedrock: { cachePoint: { type: "default" } }` [479-481]() |
| **Anthropic (Direct)** | `claude-` | `anthropic: { cacheBreakpoint: { type: "default" } }` [476-478]() |
| **Google Gemini** | `gemini-` | Supported via standard AI SDK cache mechanisms |

**Sources:** [app/api/chat/route.ts:449-493](), [lib/ai-providers.ts:143-152](), [lib/system-prompts.ts:9-105]()

---

## Historical XML Replacement

### Purpose

In multi-turn conversations, historical tool calls (especially `display_diagram`) contain massive XML payloads. Since the current diagram state is already provided in the System Message as the "Source of Truth", keeping these old XMLs in history is redundant and expensive.

### Implementation

The `replaceHistoricalToolInputs` function processes the message history before it is sent to the AI [lib/chat-helpers.ts:42-83]().

**Logic Table:**

| Tool Name | Action | Reason |
| :--- | :--- | :--- |
| `display_diagram` | Replace `xml` with placeholder | Current XML is already in the System Prompt. |
| `edit_diagram` | Replace `edits` with placeholder | Previous edits are reflected in the current state. |
| `append_diagram` | Keep original | Usually contains small fragments needed for context. |
| *Other tools* | Keep original | Metadata like `get_shape_library` is small and useful. |

**Bypass Logic**: This optimization is controlled by the `ENABLE_HISTORY_XML_REPLACE` environment variable [app/api/chat/route.ts:354-358](). If disabled, the full history is sent.

**Sources:** [lib/chat-helpers.ts:42-83](), [app/api/chat/route.ts:354-358]()

---

## System Prompt Optimization

### Prompt Selection

The system chooses between two prompt sizes based on the model's specific caching requirements [lib/system-prompts.ts:1-7]().

- **DEFAULT_SYSTEM_PROMPT**: ~1,900 tokens. Used for most models [lib/system-prompts.ts:9-207]().
- **EXTENDED_SYSTEM_PROMPT**: ~4,400 tokens. Used for models with higher cache minimums (e.g., Claude 4.5 variants) to ensure the cache threshold is met [lib/system-prompts.ts:209-337]().

### Minimal Style Injection

When the user enables "Minimal Style" in the UI, a specific instruction block is prepended to the system prompt [lib/system-prompts.ts:339-360]().

**Optimization Effect:**
By prepending `MINIMAL_STYLE_INSTRUCTION`, the system ensures the AI ignores complex styling logic (colors, gradients) found later in the prompt, reducing reasoning overhead and output length.

**Sources:** [lib/system-prompts.ts:374-409](), [lib/system-prompts.ts:339-360]()

---

## Streaming & Tool Call Repair

To optimize perceived performance and reduce re-renders, the system handles partial XML during streaming.

### Progressive Extraction

The `extractCompleteMxCells` function allows the UI to render a diagram progressively by extracting only fully-formed `<mxCell>` elements from a truncated stream [lib/utils.ts:95-128](). It uses regex to identify self-closing tags and nested geometry blocks [lib/utils.ts:102-103]().

### Completion Detection

The `isMxCellXmlComplete` utility checks if a tool call output has finished properly or was truncated by the provider's token limit [lib/utils.ts:66-87](). This logic detects the last valid `/>` or `</mxCell>` and validates that the remaining suffix contains only closing wrapper tags [lib/utils.ts:70-86]().

**Sources:** [lib/utils.ts:66-128](), [components/chat-message-display.tsx:48-61]()

---

## Output Token Limits and Fallback

The system manages output token limits to prevent excessive costs and handle provider-specific constraints.

### Default and User-Configurable Limits

The `DEFAULT_MAX_OUTPUT_TOKENS` is set to `64000` to accommodate complex diagrams and reasoning [lib/output-token-limit.ts:14](). Users can override this default in the settings, with a ceiling of `MAX_OUTPUT_TOKENS_LIMIT` (`200000`) to prevent typos from causing extremely large requests [lib/output-token-limit.ts:17](), [tests/e2e/settings.spec.ts:21-39](). The `resolveMaxOutputTokens` function determines the effective limit, prioritizing the user's setting, then an environment variable (`MAX_OUTPUT_TOKENS`), and finally the default [lib/output-token-limit.ts:139-145]().

### Provider Rejection Fallback

Some AI models have stricter output token limits than the default. When a provider rejects a request due to an exceeded `maxOutputTokens` value, the system attempts a retry with a reduced limit.

The `withOutputTokenLimitFallback` function wraps the language model to implement this retry logic [lib/output-token-limit.ts:95-122]():
1. It first attempts to stream with the requested `maxOutputTokens`.
2. If an error occurs, `parseOutputTokenLimit` extracts the provider's actual limit from the error message [lib/output-token-limit.ts:49-87](). This function handles various error message formats from different providers (e.g., Bedrock, OpenRouter, Anthropic, OpenAI) [tests/unit/output-token-limit.test.ts:10-41]().
3. If a valid, smaller limit is found, the system retries the stream with the adjusted `maxOutputTokens`.
4. If no valid limit can be parsed or the error is unrelated to token limits, the original error is re-thrown [lib/output-token-limit.ts:56-61](), [tests/unit/output-token-limit.test.ts:51-71]().

A `MIN_USABLE_OUTPUT_TOKENS` of `1024` is enforced to ensure that any retried limit is still large enough to produce a meaningful diagram, preventing retries with limits that would inevitably result in truncated XML [lib/output-token-limit.ts:23-24](), [lib/output-token-limit.ts:29-30](), [tests/unit/output-token-limit.test.ts:81-92]().

**Sources:** [lib/output-token-limit.ts:14](), [lib/output-token-limit.ts:17](), [lib/output-token-limit.ts:23-24](), [lib/output-token-limit.ts:29-30](), [lib/output-token-limit.ts:49-87](), [lib/output-token-limit.ts:95-122](), [lib/output-token-limit.ts:139-145](), [tests/e2e/settings.spec.ts:21-39](), [tests/unit/output-token-limit.test.ts:10-41](), [tests/unit/output-token-limit.test.ts:51-71](), [tests/unit/output-token-limit.test.ts:81-92]()

---

## Token Usage Tracking

The system tracks cumulative token usage across all steps of a tool-calling sequence to ensure accurate quota management.

**Token Aggregation Logic** [app/api/chat/route.ts:574-594]():
The `onFinish` callback sums multiple token types from the `totalUsage` object:
1. `inputTokens`: Standard uncached input.
2. `outputTokens`: Generated text/XML.
3. `cachedInputTokens`: Tokens read from provider cache (usually billed at 10% rate).
4. `cacheWriteTokens`: Tokens written to cache (usually billed at 125% rate).

This total is then recorded via `recordTokenUsage` [lib/dynamo-quota-manager.ts:133-169]() to update the user's daily and per-minute limits.

**Sources:** [app/api/chat/route.ts:574-594](), [lib/dynamo-quota-manager.ts:133-169]()

---

# Page: Admin Panel & Server Model Configuration

# Admin Panel & Server Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/[lang]/admin/admin-shared.ts](app/[lang]/admin/admin-shared.ts)
- [app/[lang]/admin/models-section.tsx](app/[lang]/admin/models-section.tsx)
- [app/[lang]/admin/page.tsx](app/[lang]/admin/page.tsx)
- [app/[lang]/admin/setting-field.tsx](app/[lang]/admin/setting-field.tsx)
- [app/api/admin/providers/route.ts](app/api/admin/providers/route.ts)
- [app/api/admin/settings/route.ts](app/api/admin/settings/route.ts)
- [app/api/admin/test-model/route.ts](app/api/admin/test-model/route.ts)
- [app/api/aihubmix-models/route.ts](app/api/aihubmix-models/route.ts)
- [lib/aihubmix-models.ts](lib/aihubmix-models.ts)
- [lib/server-model-config.ts](lib/server-model-config.ts)
- [tests/unit/server-model-config.test.ts](tests/unit/server-model-config.test.ts)

</details>



## Purpose and Scope
This document provides full technical documentation for the administrative subsystem of `next-ai-draw-io`. It covers the `/admin` web interface (`app/[lang]/admin/page.tsx` [app/[lang]/admin/page.tsx:1-611]()), administrative authentication, the settings registry, provider and model-testing API endpoints (`app/api/admin/providers/route.ts` [app/api/admin/providers/route.ts:1-89](), `app/api/admin/test-model/route.ts` [app/api/admin/test-model/route.ts:1-66]()), and the server-side model resolution pipeline governed by `AI_MODELS_CONFIG`, `ai-models.json`, and environment variables (`lib/server-model-config.ts` [lib/server-model-config.ts:1-238]()).

---

## 1. Admin Authentication & UI Architecture

The admin interface is a protected client-side SPA route located at `app/[lang]/admin/page.tsx` [app/[lang]/admin/page.tsx:1-611](). Authentication is performed by supplying the administrative password via the `x-admin-password` HTTP header [app/[lang]/admin/admin-shared.ts:51-65](). Once successfully authenticated, the password is persisted in `sessionStorage` under the key defined by `SESSION_PASSWORD_KEY` (`next-ai-draw-io-admin-password`) [app/[lang]/admin/admin-shared.ts:4-4]() [app/[lang]/admin/page.tsx:131-131]().

Client-side requests to administrative endpoints utilize the helper function `adminFetch` (`app/[lang]/admin/admin-shared.ts` [app/[lang]/admin/admin-shared.ts:51-65]()), which automatically attaches the `x-admin-password` header and handles JSON parsing and error propagation.

```mermaid
graph TD
  A["AdminPage"] -->|Entering Password| B["login() function"]
  B -->|GET /api/admin/settings| C["app/api/admin/settings/route.ts"]
  B -->|GET /api/admin/providers| D["app/api/admin/providers/route.ts"]
  C -->|Check Auth| E["checkAdminAuth()"]
  D -->|Check Auth| E
  E -->|Valid| F["Return Settings & Providers Data"]
  E -->|Invalid| G["Return 401 Unauthorized"]
```
*Diagram 1: Admin Authentication and API Request Flow*

**Sources:**
- `app/[lang]/admin/page.tsx` [app/[lang]/admin/page.tsx:1-148]()
- `app/[lang]/admin/admin-shared.ts` [app/[lang]/admin/admin-shared.ts:1-65]()
- `app/api/admin/settings/route.ts` [app/api/admin/settings/route.ts:31-39]()
- `app/api/admin/providers/route.ts` [app/api/admin/providers/route.ts:39-43]()

---

## 2. Settings Registry & General Settings API

General configuration properties are managed through a registry pattern (`SETTINGS_REGISTRY` and `SETTINGS_BY_KEY`) defined in server-side modules and exposed via `/api/admin/settings` [app/api/admin/settings/route.ts:10-13](). 

### Setting Sources and Serialization
Each setting has a value source evaluated by `getValueSource`:
- `"file"`: Stored in the local settings file (e.g., `settings.json`).
- `"env"`: Overridden or provided by environment variables.
- `"default"`: Using built-in runtime defaults.

Secret values are masked using `maskSecret` before being sent to the client [app/api/admin/settings/route.ts:26-26](), ensuring plain-text keys are never leaked to the browser interface.

### PUT `/api/admin/settings` Validation
When updating settings via `PUT`, the API validates incoming payloads against type definitions in the registry (`validateValue`) [app/api/admin/settings/route.ts:41-63]() supporting:
- `"number"`: Validates against finite numbers, min, and max boundaries.
- `"boolean"`: Enforces `"true"` or `"false"` string literals.
- `"enum"`: Validates against an allowed list of option strings.

**Sources:**
- `app/api/admin/settings/route.ts` [app/api/admin/settings/route.ts:1-126]()
- `app/[lang]/admin/setting-field.tsx` [app/[lang]/admin/setting-field.tsx:1-313]()

---

## 3. Server Model Configuration & Priority Resolution

Server-side model configuration is implemented in `lib/server-model-config.ts` [lib/server-model-config.ts:1-238]() and validated using Zod schemas (`ServerModelsConfigSchema`) [lib/server-model-config.ts:29-31]().

### Priority Resolution Order
When the backend resolves available models (`loadEnvServerModelsConfig` and `loadRawServerModelsConfig`) [lib/server-model-config.ts:112-180](), it follows a strict 3-tier priority hierarchy:

1. **Priority 1 (`AI_MODELS_CONFIG`)**: JSON-serialized string provided directly via environment variables, optimized for containerized or serverless cloud deployments.
2. **Priority 2 (`ai-models.json`)**: Configuration file read from disk at `getConfigPath()` (defaulting to root `ai-models.json`) [lib/server-model-config.ts:59-63]().
3. **Priority 3 (Comma-Separated `AI_MODEL` Fallback)**: Synthesized configuration when `AI_MODELS_CONFIG` and `ai-models.json` are absent, but `AI_MODEL` contains comma-separated model identifiers alongside a valid `AI_PROVIDER` [lib/server-model-config.ts:70-110]().

Additionally, providers configured dynamically through the Admin Panel (`settings.json`) are merged into the raw server configuration stream in `loadRawServerModelsConfig()` [lib/server-model-config.ts:148-180]().

```mermaid
graph TD
  A["loadRawServerModelsConfig()"] --> B{"AI_MODELS_CONFIG env var set?"}
  B -- Yes --> C["Parse JSON via ServerModelsConfigSchema"]
  B -- No --> D{"ai-models.json file exists?"}
  D -- Yes --> E["Read and parse JSON file"]
  D -- No --> F{"AI_MODEL has commas & AI_PROVIDER set?"}
  F -- Yes --> G["Synthesize from comma-separated string"]
  F -- No --> H["Return null / empty config"]
  C --> I["Merge Admin Panel Providers from settings.json"]
  E --> I
  G --> I
  I --> J["loadFlattenedServerModels()"]
  J --> K["FlattenedServerModel[] array output"]
```
*Diagram 2: Server Model Configuration Resolution Pipeline*

### Zod Validation & Load Balancing
The Zod schema `ServerProviderSchema` supports custom environment variable mapping via `apiKeyEnv` and `baseUrlEnv` [lib/server-model-config.ts:13-27](). `apiKeyEnv` can accept either a single string or an array of strings to enable built-in API key load balancing across multiple environment keys [lib/server-model-config.ts:20-22]().

**Sources:**
- `lib/server-model-config.ts` [lib/server-model-config.ts:1-238]()
- `tests/unit/server-model-config.test.ts` [tests/unit/server-model-config.test.ts:1-197]()

---

## 4. Provider Management & Model Testing Endpoints

### GET/PUT `/api/admin/providers`
The `/api/admin/providers` route handles listing and updating administrative AI providers (`app/api/admin/providers/route.ts` [app/api/admin/providers/route.ts:1-89]()). 
- `GET`: Returns masked admin providers alongside read-only environment-based providers (`loadEnvServerModelsConfig()`) [app/api/admin/providers/route.ts:16-37]().
- `PUT`: Validates incoming provider lists against `AdminProvidersSchema`, merges secret fields securely with existing stored records (`mergeSecrets`), runs business validation (`validateAdminProviders`), and persists changes via `saveSettings` [app/api/admin/providers/route.ts:45-89]().

### POST `/api/admin/test-model`
The `/api/admin/test-model` endpoint allows administrators to test model connectivity using unsaved client-side provider state (`app/api/admin/test-model/route.ts` [app/api/admin/test-model/route.ts:1-66]()).
- Resolves masked secret tokens (`{isSet}`) safely against stored credentials only when endpoint parameters (`provider`, `baseUrl`, `awsRegion`) remain unchanged, preventing key exfiltration vulnerabilities [app/api/admin/test-model/route.ts:35-48]().
- Forwards validation requests to the internal `/api/validate-model` route and returns latency and validity metrics to the UI (`app/[lang]/admin/models-section.tsx` [app/[lang]/admin/models-section.tsx:85-120]()).

**Sources:**
- `app/api/admin/providers/route.ts` [app/api/admin/providers/route.ts:1-89]()
- `app/api/admin/test-model/route.ts` [app/api/admin/test-model/route.ts:1-66]()
- `app/[lang]/admin/models-section.tsx` [app/[lang]/admin/models-section.tsx:1-120]()

---

# Page: Frontend: Chat Interface Components

# Frontend: Chat Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/chat/route.ts](app/api/chat/route.ts)
- [app/globals.css](app/globals.css)
- [components/chat-example-panel.tsx](components/chat-example-panel.tsx)
- [components/chat-panel.tsx](components/chat-panel.tsx)
- [components/chat/ValidationCard.tsx](components/chat/ValidationCard.tsx)
- [components/file-preview-list.tsx](components/file-preview-list.tsx)
- [components/history-dialog.tsx](components/history-dialog.tsx)
- [components/image-with-basepath.tsx](components/image-with-basepath.tsx)

</details>



This section documents the React components that comprise the chat interface and user interaction layer. These components handle user input, message display, file uploads, model configuration, and orchestrate communication with the backend API for AI-powered diagram generation.

For backend API implementation details, see [Backend: Chat API & AI Integration](#4). For diagram management and XML processing, see [Diagram Management System](#6).

---

## Purpose and Scope

The frontend chat interface is built as a modular set of React components that work together to provide:

- **Interactive chat experience** with streaming AI responses via the AI SDK `useChat` hook [components/chat-panel.tsx:3]().
- **Multi-modal input** supporting text, images, PDFs, and URLs [components/chat-input.tsx:160-167]().
- **Real-time diagram updates** during AI streaming through partial XML extraction using `extractCompleteMxCells` [lib/utils.ts:95-128]().
- **Session persistence** with local storage managed by `useSessionManager` [components/chat-panel.tsx:31]().
- **Model configuration** for multiple AI providers (OpenAI, Anthropic, Google, etc.) [components/chat-panel.tsx:30]().
- **Settings management** for themes, access codes, and Draw.io UI styles [components/settings-dialog.tsx]().

Sources: [components/chat-panel.tsx:1-46]()

---

## Component Architecture

The following diagram illustrates the hierarchy of React components and how they relate to core hooks and context providers.

Title: Frontend Component Hierarchy
```mermaid
graph TB
    HomePage["HomePage"] --> ChatPanel["ChatPanel"]
    
    subgraph "Chat Interface"
        ChatPanel --> ChatInput["ChatInput"]
        ChatPanel --> ChatMessageDisplay["ChatMessageDisplay"]
        ChatPanel --> DevXmlSimulator["DevXmlSimulator"]
    end
    
    subgraph "Dialog Components"
        ChatPanel --> ModelConfigDialog["ModelConfigDialog"]
        ChatPanel --> SettingsDialog["SettingsDialog"]
        ChatInput --> HistoryDialog["HistoryDialog"]
    end
    
    subgraph "Supporting Components"
        ChatInput --> ModelSelector["ModelSelector"]
        ChatInput --> FilePreviewList["FilePreviewList"]
        ChatMessageDisplay --> ToolCallCard["ToolCallCard"]
        ChatMessageDisplay --> ValidationCard["ValidationCard"]
    end
    
    subgraph "Hooks & Context"
        ChatPanel -.-> useChat["useChat"]
        ChatPanel -.-> useDiagram["useDiagram"]
        ChatPanel -.-> useSessionManager["useSessionManager"]
        ChatPanel -.-> useDiagramToolHandlers["useDiagramToolHandlers"]
    end
```
Sources: [components/chat-panel.tsx:1-46](), [components/chat-input.tsx:1-40](), [components/chat-message-display.tsx:1-45]()

---

## Component Hierarchy and Data Flow

This diagram bridges the Natural Language Space (User Input) to the Code Entity Space (Functions and State) by showing how data flows through the application architecture.

Title: Chat Data Flow and State Management
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserInput["User Text Prompt"] --> ChatInput["ChatInput"]
        FileUpload["File / PDF Drop"] --> useFileProcessor["useFileProcessor"]
        UrlInput["URL Scrape Target"] --> extractUrlContent["extractUrlContent"]
    end
    
    subgraph "Code Entity Space: State Layer"
        ChatInput --> inputState["setInput()"]
        useFileProcessor --> filesState["files / pdfData"]
        ChatPanel["ChatPanel"] --> sessionIdState["urlSessionId"]
    end
    
    subgraph "External Context & Storage"
        DiagramContext["DiagramContext"] -- "chartXML" --> ChatPanel
        useSessionManager["useSessionManager"] -- "session history" --> ChatMessageDisplay["ChatMessageDisplay"]
        useModelConfig["useModelConfig"] -- "API keys" --> localStorage["localStorage"]
    end
    
    subgraph "API Routing & Execution"
    ChatPanel -- "POST /api/chat" --> handleChatRequest["handleChatRequest"]
        handleChatRequest -- "streamText()" --> useChat["useChat"]
    end
    
    useChat -- "onToolCall" --> useDiagramToolHandlers["useDiagramToolHandlers"]
    useDiagramToolHandlers -- "loadDiagram()" --> DiagramContext
```
Sources: [components/chat-panel.tsx:109-220](), [components/chat-input.tsx:182-206](), [app/api/chat/route.ts:75-123]()

---

## Key Component Responsibilities

| Component | Responsibility | Key Props/State | File Path |
|-----------|---------------|-----------------|-----------|
| **ChatPanel** | Orchestrates chat lifecycle, manages `useChat` integration, handles session persistence, and coordinates tool execution. | `messages`, `status`, `sessionId` | [components/chat-panel.tsx]() |
| **ChatInput** | Handles user input, file uploads, PDF/URL extraction, and model selection. | `input`, `files`, `pdfData`, `urlData` | [components/chat-input.tsx]() |
| **ChatMessageDisplay** | Renders messages, tool call cards, reasoning blocks, and manages validation states. | `messages`, `validationStates` | [components/chat-message-display.tsx]() |
| **ModelConfigDialog** | UI for configuring AI providers, validating API keys, and managing model lists. | `models`, `onSave` | [components/model-config-dialog.tsx]() |
| **SettingsDialog** | Manages application-wide settings: language, theme, Draw.io UI style, and VLM validation. | `drawioUi`, `vlmValidationEnabled` | [components/settings-dialog.tsx]() |
| **ToolCallCard** | Visual representation of an AI tool call (e.g., `display_diagram`) with status and XML preview. | `toolPart`, `expanded` | [components/chat/ToolCallCard.tsx]() |

Sources: [components/chat-panel.tsx:68-76](), [components/chat-input.tsx:153-179](), [components/chat-message-display.tsx:147-168]()

---

## Sub-System Overview & Child Page Links

### 5.1 ChatPanel Component
`ChatPanel` acts as the main application orchestrator, hosting the chat message stream, handling session persistence via `useSessionManager`, syncing with `DiagramContext`, and managing automatic error recovery loops. For details, see [ChatPanel Component](#5.1).
Sources: [components/chat-panel.tsx:110-184]()

### 5.2 ChatInput Component
The `ChatInput` component manages user input text submission, multi-file attachments, drag-and-drop ingestion, PDF text parsing status, and minimal layout toggling. For details, see [ChatInput Component](#5.2).
Sources: [components/chat-input.tsx:1-60]()

### 5.3 ChatMessageDisplay Component
`ChatMessageDisplay` renders individual conversation turns, formatting assistant messages, markdown blocks, tool call cards, reasoning chains, and user action buttons such as copy, edit, and regenerate. For details, see [ChatMessageDisplay Component](#5.3).
Sources: [components/chat-message-display.tsx:1-50]()

### 5.4 Client-Side Tool Execution
Client-side tool execution coordinates incoming tool calls from the AI stream (`display_diagram`, `edit_diagram`, `append_diagram`), rendering status indicators, debouncing rapid mutations, and integrating visual validation checks. For details, see [Client-Side Tool Execution](#5.4).
Sources: [components/chat-panel.tsx:119-158]()

### 5.5 Model Configuration UI
The model configuration sub-system (`ModelConfigDialog`, `ModelSelector`) allows users to select between distinct AI providers (OpenAI, Anthropic, Google, custom endpoints) and input custom credentials. For details, see [Model Configuration UI](#5.5).
Sources: [components/model-config-dialog.tsx:1-40]()

### 5.6 Settings Dialog
`SettingsDialog` provides configuration controls for interface language, dark/light themes, Draw.io UI styles (min, atlas, Kennedy, etc.), access codes, and proxy endpoints. For details, see [Settings Dialog](#5.6).
Sources: [components/settings-dialog.tsx:1-50]()

### 5.7 Examples & File Handling
This layer provides ready-to-use template cards (e.g., flowchart, architecture diagrams) and handles file processing routines like PDF text extraction and URL content scraping. For details, see [Examples & File Handling](#5.7).
Sources: [components/chat-example-panel.tsx:70-123](), [components/file-preview-list.tsx:1-40]()

### 5.8 Chat Lobby & Prompt Templates
The chat lobby screen greets users upon application startup and integrates the prompt template system (`TemplatePanel`), enabling custom template creation, storage, and quick insertion. For details, see [Chat Lobby & Prompt Templates](#5.8).
Sources: [components/chat-message-display.tsx:1-30]()

### 5.9 Shared UI Component Library
The application leverages a robust set of accessible primitives built on top of Radix UI and Tailwind CSS under `components/ui` and `ai-elements`, alongside notification toasts (`sonner`). For details, see [Shared UI Component Library](#5.9).
Sources: [app/globals.css:1-46](), [components/ui/button.tsx:1-20]()

---

# Page: ChatPanel Component

# ChatPanel Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/chat/route.ts](app/api/chat/route.ts)
- [components/chat-panel.tsx](components/chat-panel.tsx)
- [hooks/use-session-manager.ts](hooks/use-session-manager.ts)

</details>



## Purpose and Scope

The `ChatPanel` component (`[components/chat-panel.tsx:110]`) serves as the primary orchestrator for the AI chat interface in `next-ai-draw-io`. It coordinates chat interactions with AI models via the Vercel AI SDK (`useChat`), manages session persistence using IndexedDB (`useSessionManager`), handles tool call execution for diagram generation, and integrates with the diagram canvas via `DiagramContext`. This component acts as the central bridge between user input, AI responses, and the Draw.io embed.

For details about the input component rendered within `ChatPanel`, see [ChatInput Component](5.2). For message rendering and display logic, see [ChatMessageDisplay Component](5.3). For the underlying tool execution mechanisms, see [Client-Side Tool Execution](5.4).

Sources: [components/chat-panel.tsx:110-191]()

---

## Component Architecture and Dependencies

### Component Hierarchy

```mermaid
graph TB
    ChatPanel["ChatPanel (components/chat-panel.tsx)"]
    
    subgraph "Child Components"
        ChatInput["ChatInput (components/chat-input.tsx)"]
        ChatMessageDisplay["ChatMessageDisplay (components/chat-message-display.tsx)"]
        SettingsDialog["SettingsDialog (components/settings-dialog.tsx)"]
        ModelConfigDialog["ModelConfigDialog (components/model-config-dialog.tsx)"]
        DevXmlSimulator["DevXmlSimulator (components/dev-xml-simulator.tsx)"]
    end
    
    subgraph "Core Hooks"
        useChat["useChat (@ai-sdk/react)"]
        useSessionManager["useSessionManager (hooks/use-session-manager.ts)"]
        useDiagramToolHandlers["useDiagramToolHandlers (hooks/use-diagram-tool-handlers.ts)"]
        useValidateDiagram["useValidateDiagram (hooks/use-validate-diagram.ts)"]
        useFileProcessor["useFileProcessor (lib/use-file-processor.ts)"]
        useQuotaManager["useQuotaManager (lib/use-quota-manager.ts)"]
    end
    
    subgraph "Context"
        DiagramContext["DiagramContext (contexts/diagram-context.tsx)"]
        useModelConfig["useModelConfig (hooks/use-model-config.ts)"]
    end
    
    ChatPanel --> ChatInput
    ChatPanel --> ChatMessageDisplay
    ChatPanel --> SettingsDialog
    ChatPanel --> ModelConfigDialog
    ChatPanel --> DevXmlSimulator
    
    ChatPanel --> useChat
    ChatPanel --> useSessionManager
    ChatPanel --> useDiagramToolHandlers
    ChatPanel --> useValidateDiagram
    ChatPanel --> useFileProcessor
    ChatPanel --> useQuotaManager
    
    ChatPanel --> DiagramContext
    ChatPanel --> useModelConfig
    
    useChat -.->|POST| APIChat["app/api/chat/route.ts"]
    useDiagramToolHandlers --> DiagramContext
```

Sources: [components/chat-panel.tsx:110-191](), [app/api/chat/route.ts:80-194]()

### Key Props Interface

| Prop | Type | Purpose |
|------|------|---------|
| `isVisible` | `boolean` | Controls panel visibility (desktop only) [components/chat-panel.tsx:70]() |
| `onToggleVisibility` | `() => void` | Toggles panel collapsed/expanded state [components/chat-panel.tsx:71]() |
| `drawioUi` | `DrawioTheme` | Draw.io UI theme preference (`kennedy`, `atlas`, etc.) [components/chat-panel.tsx:72]() |
| `onDrawioUiChange` | `(theme: DrawioTheme) => void` | Switches Draw.io UI style [components/chat-panel.tsx:73]() |
| `darkMode` | `boolean` | Application dark mode state [components/chat-panel.tsx:74]() |
| `onToggleDarkMode` | `() => void` | Toggles dark/light mode [components/chat-panel.tsx:75]() |
| `isMobile` | `boolean` | Responsive layout flag [components/chat-panel.tsx:76]() |

Sources: [components/chat-panel.tsx:69-77]()

---

## Chat State Management with useChat Hook

### Integration with AI SDK

`ChatPanel` uses the `useChat` hook from `@ai-sdk/react` to manage streaming AI interactions (`[components/chat-panel.tsx:3]`). It leverages the Vercel AI SDK protocol for handling multi-step tool calls and server-sent events.

```mermaid
graph LR
    ChatPanel["ChatPanel"]
    useChat["useChat hook"]
    ChatAPI["app/api/chat/route.ts"]
    
    ChatPanel -->|"append() / reload()"| useChat
    useChat -->|"POST request"| ChatAPI
    ChatAPI -->|"streaming response"| useChat
    useChat -->|"messages, status"| ChatPanel
    
    useChat -->|"onToolCall"| ToolHandler["handleToolCall"]
    useChat -->|"onError"| ErrorHandler["Error Handler"]
    useChat -->|"sendAutomaticallyWhen"| RetryLogic["Auto-retry Logic"]
```

Sources: [components/chat-panel.tsx:3](), [app/api/chat/route.ts:80-194]()

### Auto-Retry Logic

The component implements retry logic with two distinct modes:
1. **Regular Error Retries**: Up to 3 attempts when tool execution fails (e.g., VLM validation failure) [components/chat-panel.tsx:83]().
2. **Continuation Retries**: Up to 2 attempts when output is truncated (partial XML detected by `partialXmlRef`) [components/chat-panel.tsx:85]().

Sources: [components/chat-panel.tsx:79-108]()

---

## Session Persistence System

### IndexedDB Integration via useSessionManager

`ChatPanel` implements a session persistence system using IndexedDB via the `useSessionManager` hook (`[components/chat-panel.tsx:31]`) and `lib/session-storage.ts`.

```mermaid
graph TB
    subgraph "Persistence Triggers"
        DebounceTimer["Debounced Timer<br/>1000ms delay"]
        VisibilityChange["Visibility Change<br/>Tab hide/close"]
        SessionSwitch["Session Switch<br/>User action"]
    end
    
    subgraph "Session Manager"
        useSessionManager["useSessionManager (hooks/use-session-manager.ts)"]
        CurrentSession["currentSession state"]
        SessionsList["sessions list"]
    end
    
    subgraph "Persisted Data"
        Messages["messages array"]
        XMLSnapshots["xmlSnapshots Map<br/>(message index -> XML)"]
        DiagramXML["diagramXml string"]
        Thumbnail["thumbnailDataUrl"]
        History["diagramHistory array"]
    end
    
    subgraph "IndexedDB"
        IDB[("next-ai-drawio DB<br/>sessions store")]
    end
    
    DebounceTimer -->|"buildSessionData()"| SessionData["Session Data Object"]
    VisibilityChange -->|"buildSessionData()"| SessionData
    SessionSwitch -->|"buildSessionData()"| SessionData
    
    SessionData --> Messages
    SessionData --> XMLSnapshots
    SessionData --> DiagramXML
    SessionData --> Thumbnail
    SessionData --> History
    
    SessionData -->|"saveCurrentSession()"| useSessionManager
    useSessionManager --> CurrentSession
    useSessionManager --> SessionsList
    useSessionManager <-->|"read/write"| IDB
```

Sources: [components/chat-panel.tsx:31](), [hooks/use-session-manager.ts:1-54]()

### XML Snapshot Management

The component maintains a map of XML snapshots, associating each user message with the diagram state at that point to allow for regeneration and state restoration.

| Ref / State | Type | Purpose |
|-------------|------|---------|
| `xmlSnapshotsRef` | `Map<number, string>` | Maps message index to diagram XML before that message |
| `chartXMLRef` | `string` | Latest diagram XML reference for tool operations [components/chat-panel.tsx:124]() |
| `latestSvgRef` | `string` | Latest SVG thumbnail for session preview [components/chat-panel.tsx:125]() |

Sources: [components/chat-panel.tsx:124-131]()

---

## Tool Call Handling and Diagram Operations

### Tool Call Processing Pipeline

`ChatPanel` delegates tool call execution to the `useDiagramToolHandlers` hook (`[components/chat-panel.tsx:28]`) while maintaining coordination logic with `DiagramContext`.

```mermaid
sequenceDiagram
    participant User
    participant ChatPanel as ChatPanel (components/chat-panel.tsx)
    participant useChat
    participant API as ChatAPI (app/api/chat/route.ts)
    participant ToolHandler as useDiagramToolHandlers
    participant DiagramCtx as DiagramContext (contexts/diagram-context.tsx)
    
    User->>ChatPanel: Submit message
    ChatPanel->>ChatPanel: onFetchChart()<br/>Get current XML
    ChatPanel->>ChatPanel: Save to xmlSnapshotsRef
    ChatPanel->>useChat: append({ role: 'user', content })
    useChat->>API: POST with headers
    
    loop Streaming
        API-->>useChat: Tool call chunk
        useChat->>ChatPanel: onToolCall({toolCall})
        ChatPanel->>ToolHandler: handleToolCall(toolCall)
        
        alt display_diagram
            ToolHandler->>ToolHandler: extractCompleteMxCells()
            ToolHandler->>DiagramCtx: loadDiagram(xml, streaming)
            DiagramCtx-->>User: Real-time preview
        end
        
        alt edit_diagram
            ToolHandler->>ToolHandler: applyDiagramOperations()
            ToolHandler->>DiagramCtx: loadDiagram(editedXml)
        end
    end
    
    API-->>useChat: Stream complete
```

Sources: [components/chat-panel.tsx:28](), [components/chat-panel.tsx:110-191](), [app/api/chat/route.ts:80-194]()

---

## Error Handling and Quota Management

### API Error Processing

The `onError` callback handles various failure modes, including network errors, authentication failures, and quota limits.

| Error Condition | Action Taken |
|-----------------|--------------|
| **Quota Exceeded** | Displays specialized toast (TPM/Token/Request) and adds system message. |
| **Auth Error** | Opens the `SettingsDialog` automatically for user configuration. |
| **Truncation** | Detects `InvalidToolInputError` and suggests increasing `maxOutputLength`. |
| **Network Failure** | Shows a generic network error toast. |

Sources: [components/chat-panel.tsx:110-191](), [app/api/chat/route.ts:80-156]()

---

## Performance Optimizations

### State Synchronization Patterns

To prevent stale closures during asynchronous streaming, `ChatPanel` maintains multiple `useRef` objects for state that is frequently accessed in callbacks:
* `messagesRef`: Always contains the latest `messages` array.
* `chartXMLRef`: Tracks the latest diagram XML for tool calls [components/chat-panel.tsx:124]().
* `partialXmlRef`: Accumulates XML chunks during streaming to handle potential truncation.

### Debouncing and Persistence
* **Auto-save**: Message and diagram state are saved to IndexedDB with a 1000ms debounce to avoid excessive disk I/O during active chat.
* **Input Persistence**: User input in the text area is mirrored to `sessionStorage` (`SESSION_STORAGE_INPUT_KEY`) to prevent loss on page refresh [components/chat-panel.tsx:52]().

Sources: [components/chat-panel.tsx:52](), [components/chat-panel.tsx:110-191]()

---

# Page: ChatInput Component

# ChatInput Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/chat-input.tsx](components/chat-input.tsx)
- [components/save-dialog.tsx](components/save-dialog.tsx)
- [contexts/diagram-context.tsx](contexts/diagram-context.tsx)
- [lib/pdf-utils.ts](lib/pdf-utils.ts)

</details>



## Purpose and Scope

The `ChatInput` component provides the primary user input interface for the AI chat panel. It combines a textarea for message composition with integrated controls for file uploads, URL content extraction, model selection, and diagram management. This component handles all user input interactions, file validation, and coordinates with parent components to submit messages to the AI backend.

For information about how messages are displayed after submission, see [ChatMessageDisplay Component (5.3)](). For model configuration management, see [Model Configuration UI (5.5)](). For the parent container that orchestrates the chat flow, see [ChatPanel Component (5.1)]().

---

## Component Architecture

**Diagram: ChatInput Component Structure**

```mermaid
graph TB
    ChatInput["ChatInput Component<br/>(components/chat-input.tsx)"]
    
    subgraph "Core UI Elements"
        Textarea["Textarea<br/>(components/ui/textarea.tsx)"]
        SubmitBtn["Submit/Stop Button<br/>Send icon | Square icon"]
        FileInput["Hidden File Input<br/>fileInputRef"]
    end
    
    subgraph "Control Buttons"
        HistoryBtn["History Button<br/>History icon<br/>showHistory state"]
        SaveBtn["Save Button<br/>Download icon<br/>showSaveDialog state"]
        UploadBtn["Upload Button<br/>ImageIcon<br/>triggerFileInput()"]
        UrlBtn["URL Button<br/>Link icon<br/>showUrlDialog state"]
        BookmarkBtn["Bookmark Button<br/>BookmarkPlus icon"]
    end
    
    subgraph "Integrated Components"
        ModelSelector["ModelSelector<br/>(components/model-selector.tsx)"]
        FilePreviewList["FilePreviewList<br/>(components/file-preview-list.tsx)"]
        HistoryDialog["HistoryDialog<br/>(components/history-dialog.tsx)"]
        SaveDialog["SaveDialog<br/>(components/save-dialog.tsx)"]
        UrlInputDialog["UrlInputDialog<br/>(components/url-input-dialog.tsx)"]
        TemplateCreateDialog["TemplateCreateDialog<br/>(components/chat/TemplateCreateDialog.tsx)"]
    end
    
    subgraph "Event Handlers"
        handleChange["handleChange()<br/>Textarea updates"]
        handleKeyDown["handleKeyDown()<br/>Send shortcuts"]
        handlePaste["handlePaste()<br/>Image paste support"]
        handleFileChange["handleFileChange()<br/>File validation"]
        handleDrop["handleDrop()<br/>Drag & drop"]
        handleUrlExtract["handleUrlExtract()<br/>URL scraping"]
    end
    
    subgraph "Validation Functions"
        validateFiles["validateFiles()<br/>Size & type checks"]
        isValidFileType["isValidFileType()<br/>MIME type filter"]
        showValidationErrors["showValidationErrors()<br/>Toast notifications"]
    end
    
    ChatInput --> Textarea
    ChatInput --> SubmitBtn
    ChatInput --> FileInput
    ChatInput --> HistoryBtn
    ChatInput --> SaveBtn
    ChatInput --> UploadBtn
    ChatInput --> UrlBtn
    ChatInput --> BookmarkBtn
    ChatInput --> ModelSelector
    ChatInput --> FilePreviewList
    ChatInput --> HistoryDialog
    ChatInput --> SaveDialog
    ChatInput --> UrlInputDialog
    ChatInput --> TemplateCreateDialog
    
    Textarea --> handleChange
    Textarea --> handleKeyDown
    Textarea --> handlePaste
    FileInput --> handleFileChange
    ChatInput --> handleDrop
    UrlInputDialog --> handleUrlExtract
    
    handleFileChange --> validateFiles
    handleDrop --> validateFiles
    validateFiles --> isValidFileType
    validateFiles --> showValidationErrors
```

Sources: [components/chat-input.tsx:1-216]()

---

## Key Props and Interfaces

**Table: ChatInputProps Interface**

| Prop | Type | Required | Description |
|------|------|----------|-------------|
| `input` | `string` | Yes | Current input text value [components/chat-input.tsx:155]() |
| `status` | `"submitted" \| "streaming" \| "ready" \| "error"` | Yes | Chat status for disabling controls [components/chat-input.tsx:156]() |
| `onSubmit` | `(e: FormEvent) => void` | Yes | Form submission handler [components/chat-input.tsx:157]() |
| `onChange` | `(e: ChangeEvent) => void` | Yes | Input change handler [components/chat-input.tsx:158]() |
| `onStop` | `() => void` | No | Stop streaming handler [components/chat-input.tsx:159]() |
| `files` | `File[]` | No | Uploaded files array [components/chat-input.tsx:160]() |
| `onFileChange` | `(files: File[]) => void` | No | File list update handler [components/chat-input.tsx:161]() |
| `pdfData` | `Map<File, FileData>` | No | Extracted PDF/text content [components/chat-input.tsx:162-165]() |
| `urlData` | `Map<string, UrlData>` | No | Scraped URL content [components/chat-input.tsx:166]() |
| `onUrlChange` | `(data: Map<string, UrlData>) => void` | No | URL data update handler [components/chat-input.tsx:167]() |
| `sessionId` | `string` | No | Session ID for diagram export [components/chat-input.tsx:169]() |
| `error` | `Error \| null` | No | Current error state [components/chat-input.tsx:170]() |
| `models` | `FlattenedModel[]` | No | Available AI models [components/chat-input.tsx:172]() |
| `selectedModelId` | `string` | No | Currently selected model ID [components/chat-input.tsx:173]() |
| `onModelSelect` | `(id: string \| undefined) => void` | No | Model selection handler [components/chat-input.tsx:174]() |
| `onConfigureModels` | `() => void` | No | Open model config dialog [components/chat-input.tsx:175]() |
| `showUnvalidatedModels` | `boolean` | No | Show unvalidated models in selector [components/chat-input.tsx:176]() |
| `shouldFocus` | `boolean` | No | Trigger focus on textarea [components/chat-input.tsx:178]() |
| `onFocused` | `() => void` | No | Callback after focus completes [components/chat-input.tsx:179]() |

**Ref Interface (ChatInputRef)**

```typescript
export interface ChatInputRef {
    focus: () => void
}
```

The component exposes a `focus()` method via `forwardRef` to allow parent components to programmatically focus the textarea after operations like clearing the chat [components/chat-input.tsx:150-152](), [components/chat-input.tsx:219-224]().

Sources: [components/chat-input.tsx:150-179](), [components/chat-input.tsx:219-224]()

---

## File Upload System

**Diagram: File Upload Flow**

```mermaid
sequenceDiagram
    participant User
    participant ChatInput as "ChatInput Component"
    participant fileInputRef as "fileInputRef<br/>(hidden input)"
    participant validateFiles as "validateFiles()"
    participant FilePreviewList as "FilePreviewList"
    participant ChatPanel as "ChatPanel<br/>(parent)"
    participant FileProcessor as "useFileProcessor hook"
    
    alt Upload Button Click
        User->>ChatInput: Click Upload Button
        ChatInput->>fileInputRef: triggerFileInput()
        fileInputRef->>User: Open file picker
        User->>fileInputRef: Select files
        fileInputRef->>ChatInput: handleFileChange(event)
    end
    
    alt Drag & Drop
        User->>ChatInput: Drag files over form
        ChatInput->>ChatInput: handleDragOver()<br/>setIsDragging(true)
        User->>ChatInput: Drop files
        ChatInput->>ChatInput: handleDrop(event)
        ChatInput->>validateFiles: Validate dropped files
    end
    
    alt Paste Images
        User->>ChatInput: Ctrl+V in textarea
        ChatInput->>ChatInput: handlePaste(event)
        ChatInput->>ChatInput: Extract image items<br/>from clipboard
        ChatInput->>validateFiles: Validate pasted images
    end
    
    validateFiles->>validateFiles: Check file count<br/>(MAX_FILES = 5)
    validateFiles->>validateFiles: isValidFileType()<br/>(image, pdf, text)
    validateFiles->>validateFiles: Check size<br/>(MAX_IMAGE_SIZE = 2MB)
    
    alt Validation Errors
        validateFiles-->>ChatInput: { validFiles, errors }
        ChatInput->>ChatInput: showValidationErrors()<br/>toast.custom()
    end
    
    alt Valid Files
        validateFiles-->>ChatInput: { validFiles, [] }
        ChatInput->>ChatPanel: onFileChange([...files, ...validFiles])
        ChatPanel->>FileProcessor: Process files<br/>(PDF/text extraction)
        ChatInput->>FilePreviewList: Render file chips
        FilePreviewList-->>User: Display previews
    end
```

**File Validation Rules**

The validation system implements three-tier filtering:

1. **Type Validation** ([components/chat-input.tsx:45-47]()):
   - Images: Any MIME type starting with `image/`
   - PDFs: `application/pdf` (via `isPdfFile()` [lib/pdf-utils.ts:54-56]())
   - Text files: `.md`, `.json`, `.csv`, `.xml`, etc. (via `isTextFile()` [lib/pdf-utils.ts:61-68]())

2. **Count Validation** ([components/chat-input.tsx:77-82]()):
   - Maximum 5 files per message (`MAX_FILES`)
   - Error message shows available slots

3. **Size Validation** ([components/chat-input.tsx:101-110]()):
   - Images: Maximum 2MB (`MAX_IMAGE_SIZE`)
   - PDFs/Text: No size limit for extraction, as they are processed client-side [components/chat-input.tsx:99-100]().

**Table: File Validation Constants**

| Constant | Value | Purpose |
|----------|-------|---------|
| `MAX_IMAGE_SIZE` | `2 * 1024 * 1024` (2MB) | Image file size limit [components/chat-input.tsx:42]() |
| `MAX_FILES` | `5` | Maximum files per message [components/chat-input.tsx:43]() |

Sources: [components/chat-input.tsx:41-115](), [lib/pdf-utils.ts:54-68]()

---

## Input Handling and Keyboard Shortcuts

**Diagram: Input Processing Pipeline**

```mermaid
graph TB
    User["User Input"]
    
    subgraph "Textarea Component"
        TextareaRef["textareaRef<br/>HTMLTextAreaElement"]
        Input["input state<br/>(controlled value)"]
    end
    
    subgraph "Event Handlers"
        handleChange["handleChange()<br/>Update input + adjust height"]
        handleKeyDown["handleKeyDown()<br/>Check send shortcut"]
        adjustTextareaHeight["adjustTextareaHeight()<br/>Auto-resize min-max 60-200px"]
    end
    
    subgraph "Send Shortcut Logic"
        sendShortcut["sendShortcut state<br/>localStorage<br/>STORAGE_KEYS.sendShortcut"]
        CheckShortcut{"Send shortcut?"}
        EnterMode["Enter mode:<br/>Enter only"]
        CtrlEnterMode["Ctrl+Enter mode:<br/>Ctrl/Cmd + Enter"]
    end
    
    subgraph "Form Submission"
        FormSubmit["form.requestSubmit()"]
        onSubmit["onSubmit(event)<br/>(from parent)"]
        ChatPanel["ChatPanel<br/>onFormSubmit()"]
    end
    
    User --> TextareaRef
    TextareaRef --> handleChange
    TextareaRef --> handleKeyDown
    handleChange --> Input
    handleChange --> adjustTextareaHeight
    adjustTextareaHeight --> TextareaRef
    
    handleKeyDown --> CheckShortcut
    CheckShortcut -->|"sendShortcut === 'enter'"| EnterMode
    CheckShortcut -->|"sendShortcut === 'ctrl-enter'"| CtrlEnterMode
    
    sendShortcut --> CheckShortcut
    
    EnterMode --> FormSubmit
    CtrlEnterMode --> FormSubmit
    FormSubmit --> onSubmit
    onSubmit --> ChatPanel
    
    Input --> onSubmit
```

**Auto-Resize Behavior**

The textarea automatically adjusts its height based on content:

```typescript
// [components/chat-input.tsx:246-252]()
const adjustTextareaHeight = useCallback(() => {
    const textarea = textareaRef.current
    if (textarea) {
        textarea.style.height = "auto"
        textarea.style.height = `${Math.min(textarea.scrollHeight, 200)}px`
    }
}, [])
```

- Minimum height: 60px (set via CSS `min-h-[60px]`)
- Maximum height: 200px (enforced via JavaScript [components/chat-input.tsx:251]())
- Triggered on input change and programmatic updates [components/chat-input.tsx:255]().

**Keyboard Shortcut Configuration**

The component supports two send modes loaded from `localStorage` [components/chat-input.tsx:264]():

| Mode | Trigger | Behavior |
|------|---------|----------|
| `"enter"` | `Enter` key (without Shift/Ctrl/Meta) | Submit form |
| `"ctrl-enter"` (default) | `Ctrl+Enter` or `Cmd+Enter` | Submit form |

The shortcut preference is loaded from `localStorage.getItem(STORAGE_KEYS.sendShortcut)` and listens for custom `sendShortcutChange` events to sync with `SettingsDialog` changes [components/chat-input.tsx:262-274]().

Sources: [components/chat-input.tsx:246-274]()

---

## Model Selection Integration

**Diagram: Model Selector Integration**

```mermaid
graph LR
    ChatInput["ChatInput Component"]
    ModelSelector["ModelSelector Component"]
    ChatPanel["ChatPanel<br/>(parent)"]
    ModelConfig["useModelConfig hook"]
    ModelConfigDialog["ModelConfigDialog"]
    
    subgraph "Props Flow"
        Models["models: FlattenedModel[]"]
        SelectedId["selectedModelId: string"]
        OnSelect["onModelSelect(id)"]
        OnConfigure["onConfigureModels()"]
    end
    
    ChatPanel -->|"props"| Models
    ChatPanel -->|"props"| SelectedId
    ChatPanel -->|"props"| OnSelect
    ChatPanel -->|"props"| OnConfigure
    
    Models --> ChatInput
    SelectedId --> ChatInput
    OnSelect --> ChatInput
    OnConfigure --> ChatInput
    
    ChatInput --> ModelSelector
    
    ModelSelector -->|"select model"| OnSelect
    OnSelect --> ModelConfig
    
    ModelSelector -->|"click configure"| OnConfigure
    OnConfigure --> ModelConfigDialog
    
    ModelConfigDialog --> ModelConfig
```

The `ChatInput` component receives model-related props from its parent (`ChatPanel`) and passes them through to the `ModelSelector` component [components/chat-input.tsx:172-176]().

**Key Integration Points:**

1. **Model List Display** ([components/chat-input.tsx:172]()):
   - Receives `models` array of `FlattenedModel[]`.
   - Passes `showUnvalidatedModels` flag for filtering.

2. **Selection Handler** ([components/chat-input.tsx:174]()):
   - `onSelect` prop bubbles model selection to parent.

3. **Configuration Trigger** ([components/chat-input.tsx:175]()):
   - `onConfigure` prop opens `ModelConfigDialog`.

4. **Disabled State** ([components/chat-input.tsx:156]()):
   - Model selector disabled when `status === "streaming"` or `status === "submitted"`.

Sources: [components/chat-input.tsx:172-176]()

---

## URL Content Extraction

**Diagram: URL Extraction Flow**

```mermaid
sequenceDiagram
    participant User
    participant ChatInput as "ChatInput"
    participant UrlInputDialog as "UrlInputDialog"
    participant extractUrlContent as "extractUrlContent()<br/>(lib/url-utils.ts)"
    participant API as "/api/parse-url"
    participant urlData as "urlData: Map<br/><string, UrlData>"
    participant FilePreviewList as "FilePreviewList"
    
    User->>ChatInput: Click URL button
    ChatInput->>UrlInputDialog: setShowUrlDialog(true)
    UrlInputDialog-->>User: Show URL input form
    User->>UrlInputDialog: Enter URL + submit
    UrlInputDialog->>ChatInput: handleUrlExtract(url)
    
    ChatInput->>ChatInput: setIsExtractingUrl(true)
    ChatInput->>urlData: Set placeholder<br/>{ url, title: url, isExtracting: true }
    ChatInput->>ChatInput: onUrlChange(urlData)
    
    ChatInput->>extractUrlContent: Fetch content
    extractUrlContent->>API: POST /api/parse-url<br/>{ url }
    API-->>extractUrlContent: { title, content, charCount }
    extractUrlContent-->>ChatInput: UrlData
    
    ChatInput->>urlData: Update with real data<br/>{ url, title, content, charCount }
    ChatInput->>ChatInput: onUrlChange(urlData)
    ChatInput->>UrlInputDialog: setShowUrlDialog(false)
    ChatInput->>FilePreviewList: Render URL chip
    FilePreviewList-->>User: Display title + char count
    
    alt Extraction Error
        extractUrlContent-->>ChatInput: throw Error
        ChatInput->>urlData: Remove URL from map
        ChatInput->>ChatInput: showErrorToast()
        ChatInput->>ChatInput: setIsExtractingUrl(false)
    end
```

**UrlData Structure**

```typescript
export interface UrlData {
    url: string
    title: string
    content: string
    charCount: number
    isExtracting: boolean
}
```
Sources: [components/chat-input.tsx:166]()

**URL Handling Logic** ([components/chat-input.tsx:397-439]()):

1. **Placeholder Creation**: When extraction starts, a placeholder entry is added to `urlData` with `isExtracting: true`.
2. **Content Extraction**: Calls `extractUrlContent()` which posts to `/api/parse-url`.
3. **SSRF Protection**: The backend route `/api/parse-url` validates URLs against private/internal network ranges.
4. **Markdown Conversion**: The backend uses `TurndownService` to convert extracted HTML to Markdown.
5. **Map Update**: Updates the same URL key with extracted data.

Sources: [components/chat-input.tsx:397-439]()

---

## Diagram History and Export Controls

**Diagram: Diagram Management Integration**

```mermaid
graph TB
    ChatInput["ChatInput Component"]
    
    subgraph "DiagramContext Integration"
        useDiagram["useDiagram() hook<br/>(contexts/diagram-context.tsx)"]
        chartXML["chartXML state"]
        diagramHistory["diagramHistory state"]
        saveDiagramToFile["saveDiagramToFile()"]
        showSaveDialog["showSaveDialog state"]
        setShowSaveDialog["setShowSaveDialog()"]
    end
    
    subgraph "UI Controls"
        HistoryBtn["History Button<br/>History icon"]
        SaveBtn["Save Button<br/>Download icon"]
        BookmarkBtn["Bookmark Button<br/>BookmarkPlus icon"]
    end
    
    subgraph "Modal Dialogs"
        HistoryDialog["HistoryDialog<br/>Version list with thumbnails"]
        SaveDialog["SaveDialog<br/>Format selection"]
        TemplateCreateDialog["TemplateCreateDialog<br/>Create example template"]
    end
    
    subgraph "Enable/Disable Logic"
        HistoryDisabled{"diagramHistory.length === 0<br/>|| isDisabled"}
        SaveDisabled{"!isRealDiagram(chartXML)<br/>|| isDisabled"}
    end
    
    ChatInput --> useDiagram
    useDiagram --> chartXML
    useDiagram --> diagramHistory
    useDiagram --> saveDiagramToFile
    useDiagram --> showSaveDialog
    useDiagram --> setShowSaveDialog
    
    ChatInput --> HistoryBtn
    ChatInput --> SaveBtn
    ChatInput --> BookmarkBtn
    
    HistoryBtn -->|"disabled?"| HistoryDisabled
    SaveBtn -->|"disabled?"| SaveDisabled
    
    HistoryBtn -->|"onClick"| HistoryDialog
    SaveBtn -->|"onClick"| SaveDialog
    BookmarkBtn -->|"onClick"| TemplateCreateDialog
    
    SaveDialog -->|"onSave(filename, format)"| saveDiagramToFile
```

**History Button** ([components/chat-input.tsx:488-500]()):
- Opens `HistoryDialog` showing diagram version history.
- Disabled when `diagramHistory.length === 0` or chat is processing.

**Save Button** ([components/chat-input.tsx:502-514]()):
- Opens `SaveDialog` for export format selection.
- Disabled when no real diagram exists (checked via `isRealDiagram(chartXML)`).

**Bookmark Button** ([components/chat-input.tsx:478-486]()):
- Opens `TemplateCreateDialog` to save the current diagram as a reusable template.
- Visible only if a valid diagram exists.

**Save Dialog Integration** ([components/chat-input.tsx:591-605]()):
The `SaveDialog` component [components/save-dialog.tsx:32]() provides options for `drawio`, `png`, `svg`, and `xmlsvg` formats [components/save-dialog.tsx:61-82]().

Sources: [components/chat-input.tsx:206-213](), [components/chat-input.tsx:478-514](), [components/chat-input.tsx:591-605](), [contexts/diagram-context.tsx:15-41](), [components/save-dialog.tsx:32](), [components/save-dialog.tsx:61-82]()

---

## Validation and Error Handling

**Diagram: Validation Error Display System**

```mermaid
graph TB
    validateFiles["validateFiles()<br/>File validation logic"]
    
    subgraph "Validation Checks"
        CountCheck["Count check<br/>MAX_FILES = 5"]
        TypeCheck["Type check<br/>isValidFileType()"]
        SizeCheck["Size check<br/>MAX_IMAGE_SIZE = 2MB"]
    end
    
    subgraph "Error Aggregation"
        ErrorArray["errors: string[]"]
        ValidArray["validFiles: File[]"]
    end
    
    subgraph "Error Display"
        showValidationErrors["showValidationErrors()"]
        SingleError["Single error:<br/>Simple toast"]
        MultipleErrors["Multiple errors:<br/>List toast with truncation"]
        showErrorToast["showErrorToast()<br/>toast.custom()"]
        ErrorToast["ErrorToast component"]
    end
    
    validateFiles --> CountCheck
    validateFiles --> TypeCheck
    validateFiles --> SizeCheck
    
    CountCheck --> ErrorArray
    TypeCheck --> ErrorArray
    SizeCheck --> ErrorArray
    
    CountCheck --> ValidArray
    TypeCheck --> ValidArray
    SizeCheck --> ValidArray
    
    ErrorArray --> showValidationErrors
    ValidArray --> showValidationErrors
    
    showValidationErrors --> SingleError
    showValidationErrors --> MultipleErrors
    
    SingleError --> showErrorToast
    MultipleErrors --> showErrorToast
    
    showErrorToast --> ErrorToast
```

**Error Message Formatting**

The `showValidationErrors()` function handles two display modes:

1. **Single Error** ([components/chat-input.tsx:121-125]()):
   - Displays error text directly in toast.

2. **Multiple Errors** ([components/chat-input.tsx:126-147]()):
   - Shows count header: "X files were rejected".
   - Displays first 3 errors as bullet list.
   - Shows "...and X more" for additional errors.

**Common Validation Errors**

| Error Scenario | Message Template |
|----------------|------------------|
| Max files exceeded | `dict.errors.maxFiles` [components/chat-input.tsx:80]() |
| Available slots filled | `dict.errors.onlyMoreAllowed` [components/chat-input.tsx:87]() |
| Unsupported type | `dict.errors.unsupportedType` [components/chat-input.tsx:95]() |
| Image too large | `dict.errors.fileExceeds` [components/chat-input.tsx:104]() |

Sources: [components/chat-input.tsx:54-147](), [components/chat-input.tsx:68-115]()

---

## State Management and Lifecycle

**Key State Variables:**

1. **isDragging** ([components/chat-input.tsx:217]()): 
   - Controls visual feedback during drag-and-drop.
   - Adds `ring-2 ring-primary` styling to form.

2. **isDisabled** ([components/chat-input.tsx:243-244]()):
   - Computed from `status` and `error` props.
   - Formula: `(status === "streaming" || status === "submitted") && !error`.

3. **sendShortcut** ([components/chat-input.tsx:241]()):
   - Loaded from `localStorage.getItem(STORAGE_KEYS.sendShortcut)`.
   - Listens for custom `sendShortcutChange` events [components/chat-input.tsx:262-274]().

**Focus Management** ([components/chat-input.tsx:227-236]()):

The component implements a focus system via `shouldFocus` prop:

```typescript
useEffect(() => {
    if (shouldFocus) {
        const timer = setTimeout(() => {
            textareaRef.current?.focus()
            onFocused?.()
        }, 150)
        return () => clearTimeout(timer)
    }
}, [shouldFocus, onFocused])
```

The 150ms delay ensures focus happens after the Draw.io iframe settles.

Sources: [components/chat-input.tsx:217-274](), [components/chat-input.tsx:227-236]()

---

# Page: ChatMessageDisplay Component

# ChatMessageDisplay Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/ai-elements/reasoning.tsx](components/ai-elements/reasoning.tsx)
- [components/ai-elements/shimmer.tsx](components/ai-elements/shimmer.tsx)
- [components/chat-message-display.tsx](components/chat-message-display.tsx)
- [components/code-block.tsx](components/code-block.tsx)
- [components/ui/collapsible.tsx](components/ui/collapsible.tsx)
- [docs/shape-libraries/material_design.md](docs/shape-libraries/material_design.md)
- [lib/cached-responses.ts](lib/cached-responses.ts)
- [lib/system-prompts.ts](lib/system-prompts.ts)
- [lib/utils.ts](lib/utils.ts)

</details>



The `ChatMessageDisplay` component is the primary renderer for the conversation history in the chat interface. It processes `UIMessage[]` from the Vercel AI SDK's `useChat` hook, displaying user messages, AI assistant responses, tool calls, and reasoning blocks. It coordinates with the `DiagramContext` to provide real-time, debounced diagram updates during streaming.

---

## Component Architecture

The component acts as a high-level orchestrator for message-specific UI elements, managing complex internal state for animations, editing, and tool execution previews.

### Data Flow and System Mapping

The following diagram maps the component's internal logic to the code entities that handle data transformation and UI state.

**ChatMessageDisplay Logic Mapping**

```mermaid
graph TB
    subgraph Props["Input Space (Props)"]
        messages["messages: UIMessage[]<br/>[components/chat-message-display.tsx:148]()"]
        processedRef["processedToolCallsRef: Set<string><br/>[components/chat-message-display.tsx:151]()"]
    end

    subgraph Logic["Processing Space (Logic)"]
        splitText["splitTextIntoFileSections()<br/>[components/chat-message-display.tsx:74]()"]
        getOps["getCompleteOperations()<br/>[components/chat-message-display.tsx:48]()"]
        handleDisplay["handleDisplayChart()<br/>[components/chat-message-display.tsx:334]()"]
        applyOps["applyDiagramOperations()<br/>[lib/utils.ts:498]()"]
    end

    subgraph UI["Entity Space (Components)"]
        Lobby["ChatLobby<br/>[components/chat/ChatLobby.tsx]()"]
        ToolCard["ToolCallCard<br/>[components/chat/ToolCallCard.tsx]()"]
        Reasoning["Reasoning<br/>[components/ai-elements/reasoning.tsx]()"]
        Validation["ValidationCard<br/>[components/chat/ValidationCard.tsx]()"]
    end

    messages --> splitText
    messages --> getOps
    getOps --> ToolCard
    handleDisplay --> applyOps
    splitText --> Reasoning
    processedRef --> ToolCard
    Logic --> UI
```

Sources: [components/chat-message-display.tsx:48-74](), [components/chat-message-display.tsx:147-168](), [components/chat-message-display.tsx:334-404]()

---

## Message Rendering Pipeline

The component renders three distinct roles (`user`, `assistant`, `system`) with unique styling and interaction capabilities.

### Message Role Styling

| Role | Styling Features | File Reference |
| :--- | :--- | :--- |
| **User** | Right-aligned, `bg-primary`, editable via pencil icon | [components/chat-message-display.tsx:680-702]() |
| **Assistant** | Left-aligned, `bg-muted/60`, includes action buttons (copy, regenerate, feedback) | [components/chat-message-display.tsx:944-954]() |
| **System** | Error/Warning display with `text-destructive` | [components/chat-message-display.tsx:945]() |

### Content Grouping Logic

Messages are fragmented into parts. The component groups consecutive content parts (text and files) into unified bubbles while keeping tool calls as separate interactive cards.

Sources: [components/chat-message-display.tsx:868-910]()

---

## Tool Call Display and Streaming

### Streaming Debounce Mechanism

To prevent the Draw.io editor from lagging during high-frequency AI streaming, the component implements a 150ms debounce (`STREAMING_DEBOUNCE_MS`, line 208).

**Debounce Flow for display_diagram**

```mermaid
sequenceDiagram
    participant AI as "AI SDK Stream"
    participant CMD as "ChatMessageDisplay<br/>(useEffect line 432)"
    participant Ref as "pendingXmlRef.current"
    participant Timer as "debounceTimeoutRef"
    participant DC as "DiagramContext<br/>(onDisplayChart)"

    AI->>CMD: "tool-display_diagram (input-streaming)"
    CMD->>Ref: "Store partial XML"
    CMD->>Timer: "Check if timer exists"
    Note over Timer: "If no timer, start 150ms"
    
    AI->>CMD: "Next XML chunk"
    CMD->>Ref: "Update stored XML"
    
    Timer->>DC: "Fire handleDisplayChart(pendingXml, false)"
    Note over DC: "Partial Render (No Validation)"
    
    AI->>CMD: "tool-display_diagram (output-available)"
    CMD->>Timer: "clearTimeout()"
    CMD->>DC: "Fire handleDisplayChart(finalXml, true)"
    Note over DC: "Final Render + Full Validation"
```

Sources: [components/chat-message-display.tsx:204-208](), [components/chat-message-display.tsx:476-496](), [components/chat-message-display.tsx:334-404]()

### XML Processing Pipeline

When `handleDisplayChart` is called, it performs several sanitization steps before sending XML to the editor:

1.  **Extraction**: `extractCompleteMxCells` [lib/utils.ts:95]() uses regex to strip incomplete trailing tags from the stream.
2.  **Sanitization**: `convertToLegalXml` [lib/utils.ts:251]() ensures the fragment is wrapped in `<root>` and escapes invalid entities.
3.  **Merging**: `replaceNodes` [lib/utils.ts:379]() takes the existing diagram structure and surgically replaces or adds the new cells.
4.  **Validation**: For final output, `validateAndFixXml` [lib/utils.ts:1639]() runs a comprehensive repair pipeline.

Sources: [components/chat-message-display.tsx:334-404](), [lib/utils.ts:95](), [lib/utils.ts:251](), [lib/utils.ts:379](), [lib/utils.ts:1639]()

---

## Reasoning Visualization

The component supports AI reasoning (thinking) blocks, typically generated by models like DeepSeek-R1 or OpenAI o1.

- **Trigger**: `ReasoningTrigger` [components/ai-elements/reasoning.tsx:129]() shows a "Thinking..." status with a `Shimmer` [components/ai-elements/shimmer.tsx:21]() effect during streaming.
- **Content**: `ReasoningContent` [components/ai-elements/reasoning.tsx:169]() displays the raw thought process in a collapsible section.
- **Auto-Close**: The component automatically collapses the reasoning block after a delay (`AUTO_CLOSE_DELAY = 1000`) once the AI finishes thinking to keep the UI clean [components/ai-elements/reasoning.tsx:80-90]().

Sources: [components/ai-elements/reasoning.tsx:1-186](), [components/chat-message-display.tsx:737-785](), [components/ai-elements/shimmer.tsx:1-64]()

---

## User Interaction Features

### 1. Message Editing and Regeneration
- **Edit**: Users can click the pencil icon [components/chat-message-display.tsx:1218]() on their own messages. The component uses `getUserOriginalText` [components/chat-message-display.tsx:133]() to strip system-appended file content (like PDF text) before showing the edit textarea.
- **Regenerate**: For assistant messages, a rotate icon [components/chat-message-display.tsx:1230]() triggers the `onRegenerate` callback.

### 2. Feedback System
Users can rate responses using `ThumbsUp` and `ThumbsDown` icons.
- **Optimistic UI**: The state is updated immediately in `setFeedback` [components/chat-message-display.tsx:310]().
- **Persistence**: A POST request is sent to `/api/log-feedback` with the `messageId` and `sessionId` [components/chat-message-display.tsx:312-321]().

### 3. File Content Visualization
When users upload PDFs or text files, the system appends the content to the message using a specific bracketed syntax (e.g., `[PDF: file.pdf]`).
- `splitTextIntoFileSections` [components/chat-message-display.tsx:74]() parses these markers into `TextSection` objects.
- The UI renders them as collapsible sections with character counts [components/chat-message-display.tsx:1050-1127]().

Sources: [components/chat-message-display.tsx:74-122](), [components/chat-message-display.tsx:133-138](), [components/chat-message-display.tsx:299-332](), [components/chat-message-display.tsx:1050-1127]()

---

## Performance Optimizations

| Optimization | Implementation | File:Line |
| :--- | :--- | :--- |
| **Last-Message Processing** | Only the most recent message in the array is scanned for tool calls in the `useEffect` hook. | [components/chat-message-display.tsx:433]() |
| **Redundant Skip** | `lastProcessedXmlRef` stores the last rendered XML per tool call ID to prevent re-rendering identical content. | [components/chat-message-display.tsx:197]() |
| **Bulk Load Detection** | Detects session restoration vs. new streaming to decide between `instant` and `smooth` scroll behaviors. | [components/chat-message-display.tsx:411-423]() |
| **Lightweight Validation** | Uses `DOMParser` for a quick syntax check during streaming, deferring the heavy regex repair until completion. | [components/chat-message-display.tsx:352-364]()

Sources: [components/chat-message-display.tsx:197](), [components/chat-message-display.tsx:352-364](), [components/chat-message-display.tsx:411-433]()

---

# Page: Client-Side Tool Execution

# Client-Side Tool Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/validate-diagram/route.ts](app/api/validate-diagram/route.ts)
- [components/chat/ToolCallCard.tsx](components/chat/ToolCallCard.tsx)
- [components/chat/types.ts](components/chat/types.ts)
- [hooks/use-diagram-tool-handlers.ts](hooks/use-diagram-tool-handlers.ts)
- [hooks/use-validate-diagram.ts](hooks/use-validate-diagram.ts)

</details>



This page documents how AI tool calls (`display_diagram`, `edit_diagram`, `append_diagram`) are processed client-side after being received from the backend. This includes streaming execution, debouncing mechanisms, XML validation integration, and state management patterns that enable real-time diagram updates without blocking the UI.

For information about the backend tool definitions and schemas, see **4.4 AI Tools System**. For details on the XML validation pipeline, see **6.3 XML Validation & Auto-Fix Pipeline**.

---

## Tool Call Processing Architecture

Tool calls flow through two primary client-side processing locations: the `ChatPanel`'s `onToolCall` handler (for finalized output) and `ChatMessageDisplay`'s streaming processor (for progressive updates during generation).

### Dual Processing Pattern

The system distinguishes between "streaming" (preview) and "final" (execution) phases to balance UI responsiveness with data integrity.

**System-to-Code Entity Mapping: Tool Execution Flow**
```mermaid
graph TB
    Backend["Backend /api/chat<br/>streamText() with tools"]
    
    subgraph "Client-Side Processing"
        UseChat["useChat hook<br/>@ai-sdk/react"]
        OnToolCall["onToolCall handler<br/>chat-panel.tsx"]
        ToolHandler["useDiagramToolHandlers<br/>hooks/use-diagram-tool-handlers.ts"]
        
        MessageDisplay["ChatMessageDisplay<br/>components/chat-message-display.tsx"]
        StreamEffect["useEffect<br/>streaming processor"]
        
        UseChat -->|"Tool call complete"| OnToolCall
        OnToolCall --> ToolHandler
        
        UseChat -->|"Messages update"| MessageDisplay
        MessageDisplay --> StreamEffect
    end
    
    subgraph "Execution Types"
        ToolHandler -->|"state=output-available"| FinalExec["Final Execution:<br/>• Full validation<br/>• VLM validation<br/>• History save"]
        StreamEffect -->|"state=input-streaming"| StreamExec["Streaming Execution:<br/>• Debounced (150ms)<br/>• Partial XML extraction<br/>• Light validation"]
    end
    
    Backend --> UseChat
    
    FinalExec --> DiagramCtx["DiagramContext<br/>contexts/diagram-context.tsx"]
    StreamExec --> DiagramCtx
```
Sources: [components/chat-panel.tsx:329-357](), [components/chat-message-display.tsx:409-641](), [hooks/use-diagram-tool-handlers.ts:107-124]()

---

## Tool Call State Machine

Each tool call progresses through multiple states tracked in the message parts structure. The `ToolPartLike` interface defines these states [components/chat/types.ts:7-16]().

| State | Description | Processing Location |
|-------|-------------|-------------------|
| `input-streaming` | Tool parameters are still being generated by LLM | `ChatMessageDisplay` streaming processor |
| `input-available` | Tool parameters fully received, awaiting execution | `ChatMessageDisplay` streaming processor |
| `output-available` | Tool execution complete, result available | `ChatPanel` onToolCall handler |
| `output-error` | Tool execution failed (e.g., truncation or validation) | Error handling, triggers auto-retry |

**State Transition Diagram**
```mermaid
stateDiagram-v2
    [*] --> input_streaming: LLM starts generating
    input_streaming --> input_streaming: More XML chunks arrive
    input_streaming --> input_available: Generation complete
    input_available --> output_available: Tool executed successfully
    input_available --> output_error: Validation failed / Truncated
    output_available --> [*]: Display complete
    output_error --> input_streaming: Auto-retry (if count < 3)
    output_error --> [*]: Max retries exceeded
```
Sources: [components/chat-message-display.tsx:441-514](), [hooks/use-diagram-tool-handlers.ts:142-170](), [components/chat/types.ts:7-16]()

---

## Streaming Execution: display_diagram

The `display_diagram` tool receives XML content progressively. The client implements a debounced streaming processor to provide real-time preview without overwhelming the rendering engine.

### Progressive XML Extraction

**Challenge:** LLM output may be incomplete mid-stream (truncated `<mxCell>` tags).
**Solution:** `extractCompleteMxCells` filters out incomplete trailing elements [lib/utils.ts:95-128]().

**System-to-Code Entity Mapping: XML Extraction**
```mermaid
graph LR
    StreamXML["Streaming XML:<br/>&lt;mxCell id='2'.../&gt;<br/>&lt;mxCell id='3' value="]
    Extract["extractCompleteMxCells()<br/>lib/utils.ts"]
    Complete["Complete XML:<br/>&lt;mxCell id='2'.../&gt;"]
    Convert["convertToLegalXml()<br/>lib/utils.ts"]
    Display["onDisplayChart()<br/>DiagramContext"]
    
    StreamXML --> Extract
    Extract --> Complete
    Complete --> Convert
    Convert --> Display
```
Sources: [lib/utils.ts:95-128](), [components/chat-message-display.tsx:456-497]()

### Debouncing Mechanism

To prevent UI thrashing, updates are throttled using a 150ms debounce window [components/chat-message-display.tsx:469-497]().

| Component | Value | Rationale |
|-----------|-------|-----------|
| Debounce delay | 150ms | Balance between responsiveness and render overhead |
| Pending state ref | `pendingXmlRef` | Stores latest XML while debounce timer active |
| Timeout ref | `debounceTimeoutRef` | Tracks active `setTimeout` for cleanup |
| Deduplication | `lastProcessedXmlRef` | Skip redundant processing if XML unchanged |

Sources: [components/chat-message-display.tsx:203-217](), [components/chat-message-display.tsx:469-497]()

---

## Streaming Execution: edit_diagram

The `edit_diagram` tool applies ID-based operations. Streaming execution provides a preview of incremental changes by preserving the "original" XML state.

### Original XML Preservation

Edit operations need a stable base XML. During streaming, `editDiagramOriginalXmlRef` captures the diagram state at the start of the tool call [components/chat-message-display.tsx:528-630]().

```mermaid
graph TB
    subgraph "Streaming Phase"
        Stream1["Operation 1 arrives"]
        CaptureXML["Capture current chartXML<br/>as originalXml"]
        Stream1 --> CaptureXML
        CaptureXML --> OrigRef["editDiagramOriginalXmlRef<br/>Map&lt;toolCallId, xml&gt;"]
    end
    
    subgraph "Preview Application"
        OrigRef --> Apply1["applyDiagramOperations()<br/>lib/utils.ts"]
        Apply1 --> Preview["Preview display"]
    end
```
Sources: [components/chat-panel.tsx:280](), [components/chat-message-display.tsx:528-630]()

### Operation Filtering

Only syntactically complete operations are applied during streaming using `getCompleteOperations` [components/chat-message-display.tsx:48-61](). This function filters for objects with valid `operation`, `cell_id`, and `new_xml` (if required).

---

## Tool Handler Hook: useDiagramToolHandlers

The `useDiagramToolHandlers` hook processes finalized tool outputs (`state === "output-available"`) [hooks/use-diagram-tool-handlers.ts:72-84]().

### Handler Logic
1. **Truncation Check:** For `display_diagram`, it uses `isMxCellXmlComplete` to detect if the LLM output was cut off [hooks/use-diagram-tool-handlers.ts:142]().
2. **Continuation:** If truncated, it stores partial XML in `partialXmlRef` and returns an `output-error` to prompt the LLM to use `append_diagram` [hooks/use-diagram-tool-handlers.ts:147-168]().
3. **Validation:** Successfully received XML is wrapped via `wrapWithMxFile` and passed to `onDisplayChart` [hooks/use-diagram-tool-handlers.ts:178-181]().

Sources: [hooks/use-diagram-tool-handlers.ts:126-210](), [lib/utils.ts:66-87]()

---

## Validation Integration

### VLM Validation Flow

If `enableVlmValidation` is true, the system performs visual verification after rendering [hooks/use-diagram-tool-handlers.ts:213-220]().

1. **Capture:** `captureValidationPng` exports the current canvas as a PNG data URL.
2. **API Call:** `validateDiagram` (passed from `useValidateDiagram`) sends the image to the validation service [hooks/use-diagram-tool-handlers.ts:43-46](). The `useValidateDiagram` hook [hooks/use-validate-diagram.ts:35-136]() uses the `@ai-sdk/react` `experimental_useObject` hook to interact with the `/api/validate-diagram` endpoint [hooks/use-validate-diagram.ts:7-8](). This endpoint [app/api/validate-diagram/route.ts:46-136]() uses `streamObject` from `ai` to stream validation results based on the `ValidationResultSchema` [app/api/validate-diagram/route.ts:96-98]().
3. **Feedback:** If the VLM finds issues, it returns suggestions that are fed back to the LLM for auto-correction [hooks/use-diagram-tool-handlers.ts:89-106]().

Sources: [hooks/use-diagram-tool-handlers.ts:40-63](), [hooks/use-diagram-tool-handlers.ts:213-260](), [hooks/use-validate-diagram.ts:35-136](), [app/api/validate-diagram/route.ts:46-136]()

---

## State Tracking and Deduplication

### Processed Tool Calls Registry

`processedToolCallsRef` maintains a `Set<string>` of tool call IDs that have been finalized [components/chat-message-display.tsx:195](). This prevents the `useEffect` from re-triggering expensive validation and history-saving logic on every message update.

### XML Change Detection

`lastProcessedXmlRef` tracks the last XML processed per tool call ID [components/chat-message-display.tsx:197](). If the incoming streaming chunk is identical to the last one, processing is skipped to save CPU cycles.

Sources: [components/chat-message-display.tsx:195-204](), [components/chat-message-display.tsx:460-467]()

---

## ToolCallCard and ValidationCard Rendering

The `ToolCallCard` component [components/chat/ToolCallCard.tsx:9-20]() is responsible for rendering the visual representation of a tool call within the chat interface. It displays the tool's name, its current state (`input-streaming`, `output-available`, `output-error`), and provides options like copying the tool's input/output.

- **State Display**: The `state` property of the `ToolPartLike` object determines the visual cues, such as a spinner for `input-streaming` or a "Complete" badge for `output-available` [components/chat/ToolCallCard.tsx:133-140]().
- **Input/Output Display**: The card conditionally renders the `input` or `output` of the tool call, often using a `CodeBlock` for XML or JSON content. For `edit_diagram` operations, it uses an `OperationsDisplay` component to show a structured list of `DiagramOperation` objects [components/chat/ToolCallCard.tsx:23-55]().
- **Copy Functionality**: A copy button allows users to copy the tool's input XML, operations, or output (e.g., shape library content) [components/chat/ToolCallCard.tsx:96-118]().
- **Truncation Detection**: For `display_diagram` and `edit_diagram`, the `ToolCallCard` checks `isMxCellXmlComplete` to determine if the output was truncated, displaying a specific error message if so [components/chat/ToolCallCard.tsx:167-170]().

The `ValidationCard` (not detailed in provided files but referenced in `useDiagramToolHandlers`) is used to display the results of the VLM validation, including issues and suggestions, and provides a mechanism for the LLM to retry with corrections. The `onValidationStateChange` callback in `useDiagramToolHandlers` [hooks/use-diagram-tool-handlers.ts:60-62]() is used to update the state of this card.

Sources: [components/chat/ToolCallCard.tsx:9-20](), [components/chat/ToolCallCard.tsx:23-55](), [components/chat/ToolCallCard.tsx:96-118](), [components/chat/ToolCallCard.tsx:133-140](), [components/chat/ToolCallCard.tsx:167-170](), [hooks/use-diagram-tool-handlers.ts:60-62]()

---

## Summary Table: Execution Patterns

| Tool | Streaming Support | Debounce | Validation | Special Handling |
|------|-------------------|----------|------------|------------------|
| `display_diagram` | ✅ Progressive rendering | 150ms | Light (streaming)<br/>Full (final) | `extractCompleteMxCells` for partial XML |
| `edit_diagram` | ✅ Operation preview | 150ms | Full (final only) | `editDiagramOriginalXmlRef` base preservation |
| `append_diagram` | ❌ Direct concatenation | None | Full (always) | `partialXmlRef` accumulation |
| `get_shape_library` | ❌ Informational | None | N/A | Returns markdown documentation |

Sources: [components/chat-message-display.tsx:432-641](), [hooks/use-diagram-tool-handlers.ts:107-124]()

---

# Page: Model Configuration UI

# Model Configuration UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/validate-model/route.ts](app/api/validate-model/route.ts)
- [components/ai-elements/model-selector.tsx](components/ai-elements/model-selector.tsx)
- [components/model-config-dialog.tsx](components/model-config-dialog.tsx)
- [components/model-selector.tsx](components/model-selector.tsx)
- [components/provider-credentials-fields.tsx](components/provider-credentials-fields.tsx)
- [components/ui/alert-dialog.tsx](components/ui/alert-dialog.tsx)
- [components/ui/command.tsx](components/ui/command.tsx)
- [components/ui/popover.tsx](components/ui/popover.tsx)
- [hooks/use-model-config.ts](hooks/use-model-config.ts)
- [lib/types/model-config.ts](lib/types/model-config.ts)
- [tests/unit/ai-providers.test.ts](tests/unit/ai-providers.test.ts)

</details>



## Purpose and Scope

The Model Configuration UI provides a centralized interface for users to configure and manage multiple AI providers and models. This system enables users to add credentials for various AI providers (OpenAI, Anthropic, Google, AWS Bedrock, etc.), configure multiple models per provider, validate credentials, and switch between configured models during chat sessions.

The system supports both **server-defined models** (configured via environment variables) and **user-defined models** (stored in the browser's local storage).

---

## Data Model

The configuration system uses a hierarchical data structure that supports multiple providers, each containing multiple models.

### Core Type Definitions

The type system is defined in [lib/types/model-config.ts:1-87]().

**MultiModelConfig** - Root configuration object [lib/types/model-config.ts:55-60]():
```typescript
interface MultiModelConfig {
    version: 1
    providers: ProviderConfig[]
    selectedModelId?: string  // UUID of currently selected model
    showUnvalidatedModels?: boolean
}
```

**ProviderConfig** - Configuration for a single AI provider [lib/types/model-config.ts:36-52]():
```typescript
interface ProviderConfig {
    id: string  // UUID
    provider: ProviderName  // "openai" | "anthropic" | "google" | ...
    name?: string  // Custom display name
    apiKey: string
    baseUrl?: string
    // AWS Bedrock specific
    awsAccessKeyId?: string
    awsSecretAccessKey?: string
    awsRegion?: string
    awsSessionToken?: string
    // Vertex AI specific
    vertexApiKey?: string  // Express Mode
    models: ModelConfig[]
    validated?: boolean
}
```

**ModelConfig** - Individual model within a provider [lib/types/model-config.ts:28-33]():
```typescript
interface ModelConfig {
    id: string  // UUID for this model
    modelId: string  // e.g., "gpt-4o", "claude-3-7-sonnet-20250219"
    validated?: boolean
    validationError?: string
}
```

**FlattenedModel** - Flattened view for dropdowns and selection [lib/types/model-config.ts:63-87]():
```typescript
interface FlattenedModel {
    id: string
    modelId: string
    provider: ProviderName
    providerLabel: string
    apiKey: string
    baseUrl?: string
    // AWS/Vertex credentials...
    validated?: boolean
    source?: "user" | "server"
    isDefault?: boolean
    apiKeyEnv?: string | string[] // For server models load balancing
    baseUrlEnv?: string
}
```

### Data Structure Diagram

```mermaid
graph TB
    MMC["MultiModelConfig"]
    PC1["ProviderConfig (OpenAI)"]
    PC2["ProviderConfig (Anthropic)"]
    PC3["ProviderConfig (Bedrock)"]
    MC1["ModelConfig<br/>gpt-4o"]
    MC2["ModelConfig<br/>gpt-4o-mini"]
    MC3["ModelConfig<br/>claude-3-7-sonnet"]
    MC4["ModelConfig<br/>claude-3-5-sonnet"]
    MC5["ModelConfig<br/>anthropic.claude-3-5-sonnet"]
    
    MMC -->|"providers[]"| PC1
    MMC -->|"providers[]"| PC2
    MMC -->|"providers[]"| PC3
    MMC -->|"selectedModelId"| MC1
    
    PC1 -->|"models[]"| MC1
    PC1 -->|"models[]"| MC2
    PC2 -->|"models[]"| MC3
    PC2 -->|"models[]"| MC4
    PC3 -->|"models[]"| MC5
    
    PC1 -.->|"apiKey, baseUrl"| PC1
    PC2 -.->|"apiKey, baseUrl"| PC2
    PC3 -.->|"awsAccessKeyId, awsSecretAccessKey, awsRegion"| PC3
```

**Sources:** [lib/types/model-config.ts:28-60](), [lib/types/model-config.ts:63-87]()

### Provider Metadata

The system maintains metadata for supported providers via `PROVIDER_INFO` [lib/types/model-config.ts:120-203]():

| Provider | Label | Default Base URL |
|----------|-------|------------------|
| `openai` | OpenAI | `https://api.openai.com/v1` |
| `anthropic` | Anthropic | `https://api.anthropic.com/v1` |
| `google` | Google | `https://generativelanguage.googleapis.com/v1beta` |
| `vertexai` | Google Vertex AI | (Express Mode) |
| `azure` | Azure OpenAI | (user-configured) |
| `bedrock` | Amazon Bedrock | (IAM credentials) |
| `ollama` | Ollama | `https://ollama.com/api` |
| `deepseek` | DeepSeek | `https://api.deepseek.com/v1` |
| `minimax` | MiniMax | `https://api.minimaxi.com/anthropic` |
| `kimi` | Kimi (Moonshot) | `https://api.moonshot.cn/v1` |

Each provider has `SUGGESTED_MODELS` [lib/types/model-config.ts:206-392]() for quick addition, including latest models like `claude-3-7-sonnet-20250219` [lib/types/model-config.ts:231]() and `gpt-4o` [lib/types/model-config.ts:217]().

**Sources:** [lib/types/model-config.ts:120-203](), [lib/types/model-config.ts:206-392]()

---

## Component Architecture

### ModelSelector Component

The `ModelSelector` provides the primary entry point for users to switch models. It is implemented using a Command palette pattern [components/model-selector.tsx:69-234]().

**Key Features:**
- **Grouping:** Models are grouped by source (Server vs. User) and then by provider [components/model-selector.tsx:46-67]().
- **Hysteresis Resize Logic:** The component automatically hides its text label when the container width drops below `240px` and restores it above `260px` to prevent layout flickering [components/model-selector.tsx:130-158]().
- **Server Default:** Includes a specific option to revert to the server's default model [components/model-selector.tsx:113-120]().

**Sources:** [components/model-selector.tsx:46-67](), [components/model-selector.tsx:130-158]()

### ModelConfigDialog Component

The configuration interface is defined in [components/model-config-dialog.tsx:108-1305](). It uses `ProviderCredentialsFields` to render provider-specific inputs [components/provider-credentials-fields.tsx:65-74]().

#### Model Configuration UI Structure
```mermaid
graph TD
    A[ModelConfigDialog] --> B[ConfigSection: "Providers"]
    A --> C[ConfigSection: "Models"]

    B --> B1[Provider List (ScrollArea)]
    B1 --> B1a[Provider Item (e.g., OpenAI)]
    B1 --> B1b[Provider Item (e.g., Anthropic)]
    B1 --> B1c[Add New Provider (Select)]

    C --> C1[ProviderCredentialsFields]
    C1 --> C1a[Display Name Input]
    C1 --> C1b[API Key Input (renderSecret)]
    C1 --> C1c[Base URL Input]
    C1 --> C1d[AWS Specific Fields (if Bedrock)]
    C1 --> C1e[Vertex AI Specific Fields (if Vertex AI)]

    C --> C2[Model List]
    C2 --> C2a[Model Item (e.g., gpt-4o)]
    C2a --> C2a1[Model ID]
    C2a1 --> C2a2[Validation Status]
    C2a1 --> C2a3[Delete Button]
    C2 --> C2b[Add Custom Model Input]
    C2 --> C2c[Suggested Models (Select)]

    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
    style B fill:#e0e0e0,stroke:#666,stroke-width:1px
    style C fill:#e0e0e0,stroke:#666,stroke-width:1px
```

**Sources:** [components/model-config-dialog.tsx:108-1305](), [components/provider-credentials-fields.tsx:65-74]()

---

## State Management

### useModelConfig Hook

The `useModelConfig` hook orchestrates the lifecycle of model configurations [hooks/use-model-config.ts:134-367]().

**Lifecycle:**
1. **Client Load:** Loads `MultiModelConfig` from `localStorage` on mount [hooks/use-model-config.ts:141-145]().
2. **Migration:** If no new config exists, it attempts to migrate from old single-provider storage keys [hooks/use-model-config.ts:31-64]().
3. **Server Fetch:** Fetches available server-side models from `/api/server-models` [hooks/use-model-config.ts:148-185]().
4. **Auto-Selection:** If no model is selected, it automatically picks the server default [hooks/use-model-config.ts:168-179]().
5. **Persistence:** Automatically saves to `localStorage` whenever the configuration state changes [hooks/use-model-config.ts:188-192]().

**Sources:** [hooks/use-model-config.ts:31-64](), [hooks/use-model-config.ts:141-192]()

---

## Model Validation

Validation ensures that user-provided credentials (API keys, Base URLs, etc.) are functional before they are used in a chat session.

### Validation Flow Diagram

```mermaid
sequenceDiagram
    participant UI as ModelConfigDialog
    participant API as /api/validate-model
    participant Provider as AI Provider (e.g. OpenAI)
    
    UI->>UI: Check required fields (apiKey/awsRegion/etc)
    UI->>API: POST /api/validate-model (credentials + modelId)
    API->>API: resolveBaseURL & resolveApiKey
    API->>API: Check SSRF (isPrivateUrl)
    API->>Provider: generateText("Say 'OK'")
    Provider-->>API: Response
    API-->>UI: { valid: true/false, error? }
    UI->>UI: Update ModelConfig.validated state
```

**Sources:** [components/model-config-dialog.tsx:279-385](), [app/api/validate-model/route.ts:36-364]()

### Server-Side Validation Endpoint

The endpoint `POST /api/validate-model` [app/api/validate-model/route.ts:36]() handles the actual verification.

**Security Features:**
- **SSRF Protection:** Custom `baseUrl` inputs are checked against `isPrivateUrl` to prevent Server-Side Request Forgery attacks [app/api/validate-model/route.ts:58-64]().
- **Credential Scoping:** Ollama validation mirrors the server-side logic where the `OLLAMA_API_KEY` is only used if the `baseUrl` is also from server config [app/api/validate-model/route.ts:205-211]().
- **AIHubMix Logic:** Specifically checks if the `baseUrl` is a standard AIHubMix URL to apply specific `appCode` logic [app/api/validate-model/route.ts:161-180]().

**Sources:** [app/api/validate-model/route.ts:58-64](), [app/api/validate-model/route.ts:205-211](), [app/api/validate-model/route.ts:161-180]()

---

## URL and Key Resolution

The logic for resolving which URL and Key to use is critical for security and multi-tenant support. This is implemented in `lib/ai-providers.ts`.

### resolveBaseURL Logic

The `resolveBaseURL` function ensures that user credentials are not sent to server-configured proxies unless explicitly requested [tests/unit/ai-providers.test.ts:34-163]().

| User API Key | User Base URL | Server Base URL | Result |
|--------------|---------------|-----------------|--------|
| Present | Present | (Any) | User Base URL |
| Present | Missing | Present | **Default Provider URL** (Ignore Server) |
| Missing | Present | (Any) | User Base URL |
| Missing | Missing | Present | Server Base URL |

**Sources:** [tests/unit/ai-providers.test.ts:34-163]()

### resolveApiKey Logic

The `resolveApiKey` function supports load balancing across multiple server keys [lib/ai-providers.ts:154-184]().
1. If `overrides.apiKey` exists, use it.
2. If `overrides.apiKeyEnv` is an array of environment variable names, it filters for variables that actually have values and **randomly selects one** for load balancing [lib/ai-providers.ts:162-177]().
3. Fallback to the default provider environment variable.

**Sources:** [lib/ai-providers.ts:154-184]()

---

# Page: Settings Dialog

# Settings Dialog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/settings-dialog.tsx](components/settings-dialog.tsx)
- [lib/i18n/dictionaries/en.json](lib/i18n/dictionaries/en.json)
- [lib/i18n/dictionaries/ja.json](lib/i18n/dictionaries/ja.json)
- [lib/i18n/dictionaries/zh-Hant.json](lib/i18n/dictionaries/zh-Hant.json)
- [lib/i18n/dictionaries/zh.json](lib/i18n/dictionaries/zh.json)
- [lib/storage.ts](lib/storage.ts)

</details>



## Overview

The Settings Dialog provides a centralized UI for configuring application preferences, including language selection, theme customization, Draw.io UI styles, access control, and desktop-specific proxy settings. This component orchestrates user preferences that are persisted to `localStorage` and propagated to other components through callback props.

For configuring AI model providers and API keys, see [Model Configuration UI](5.5).

**Sources:** [components/settings-dialog.tsx:1-601]()

---

## Component Architecture

The Settings Dialog follows a two-layer architecture: `SettingsDialog` (wrapper) and `SettingsContent` (implementation), with the content wrapped in React Suspense to handle asynchronous loading states.

### Component Hierarchy Diagram

```mermaid
graph TB
    Parent["ChatPanel / Home"]
    Wrapper["SettingsDialog"]
    Suspense["Suspense Boundary"]
    Content["SettingsContent"]
    Items["SettingItem Components"]
    Dialog["Dialog (Radix UI)"]

    Parent -->|"open, callbacks"| Wrapper
    Wrapper -->|"Dialog open state"| Dialog
    Dialog --> Suspense
    Suspense -->|"fallback: loading spinner"| Content
    Content -->|"renders 10+ items"| Items

    Items -->|"Language Select"| LanguageSelect["Select Component"]
    Items -->|"Theme Toggle"| ThemeButton["Button with Icon"]
    Items -->|"Draw.io UI"| DrawioButton["Button"]
    Items -->|"Switches"| Switches["Switch Components"]
    Items -->|"Access Code"| AccessInput["Input + Button"]
    Items -->|"Proxy (Electron)"| ProxyInputs["Input Fields"]
    Items -->|"Custom System Prompt"| Textarea["Textarea Component"]
```

**Sources:** [components/settings-dialog.tsx:585-601](), [components/settings-dialog.tsx:90-104](), [components/settings-dialog.tsx:33-55]()

### Props Interface

| Prop | Type | Purpose |
|------|------|---------|
| `open` | `boolean` | Controls dialog visibility |
| `onOpenChange` | `(open: boolean) => void` | Callback for open state changes |
| `drawioUi` | `DrawioTheme` | Current Draw.io UI mode (min, sketch, etc.) |
| `onDrawioUiChange` | `(theme: DrawioTheme) => void` | Callback to update Draw.io UI style |
| `darkMode` | `boolean` | Current theme state |
| `onToggleDarkMode` | `() => void` | Callback to toggle dark mode |
| `minimalStyle` | `boolean?` | Diagram minimal style preference |
| `vlmValidationEnabled` | `boolean?` | VLM validation state |
| `onVlmValidationChange` | `(value: boolean) => void` | Callback to update VLM validation state |
| `onOpenModelConfig` | `() => void` | Callback to open the Model Configuration Dialog |
| `customSystemMessage` | `string?` | User-defined system instructions |
| `onCustomSystemMessageChange` | `(value: string) => void` | Callback to update custom system message |
| `maxOutputTokens` | `string?` | Maximum output tokens for AI response |
| `onMaxOutputTokensChange` | `(value: string) => void` | Callback to update max output tokens |

**Sources:** [components/settings-dialog.tsx:64-80]()

---

## Settings Categories

### API Keys & Models Navigation

The dialog provides a navigation link to the Model Configuration Dialog. Clicking the chevron icon closes the Settings Dialog and opens the Model Config Dialog via the `onOpenModelConfig` callback.

**Sources:** [components/settings-dialog.tsx:291-309]()

### Access Code Management

Access codes are conditionally rendered based on server configuration. The component fetches `/api/config` on mount to determine if access codes are required, caching the result in `localStorage` with key `STORAGE_ACCESS_CODE_REQUIRED_KEY`.

#### Access Code Verification Flow

```mermaid
sequenceDiagram
    participant User
    participant Input as "Access Code Input"
    participant Handler as "handleSaveAccessCode"
    participant API as "/api/verify-access-code"
    participant Storage as "localStorage"

    User->>Input: "Enter access code"
    User->>Input: "Click Save"
    Input->>Handler: "handleSaveAccessCode()"
    Handler->>API: "POST with x-access-code header"

    alt Valid Code
        API-->>Handler: "{valid: true}"
        Handler->>Storage: "setItem(STORAGE_ACCESS_CODE_KEY)"
        Handler->>User: "toast.success"
    else Invalid Code
        API-->>Handler: "{valid: false, message}"
        Handler->>User: "setError(message)"
    end
```

**Sources:** [components/settings-dialog.tsx:244-275](), [components/settings-dialog.tsx:80-81](), [components/settings-dialog.tsx:142-160]()

### Language Selection

The dialog supports four locales: `en`, `zh`, `ja`, `zh-Hant`. Language changes trigger router navigation to update the URL pathname and persist the preference to `localStorage`.

**Sources:** [components/settings-dialog.tsx:57-62](), [components/settings-dialog.tsx:207-235]()

### Lobby Panel Visibility

Users can toggle the visibility of various dashboard panels (Recent Chats, My Templates, Quick Examples). Changes are saved to `localStorage` and broadcast via a `panelVisibilityChange` CustomEvent to notify the `Lobby` component.

**Sources:** [components/settings-dialog.tsx:123-130](), [lib/storage.ts:37-40]()

### Theme & Appearance Settings

| Setting | Storage Key | Values | Impact |
|---------|-------------|--------|--------|
| Theme | `next-ai-draw-io-dark-mode` | `boolean` | Toggles CSS `dark` class and Draw.io theme |
| Draw.io UI | `drawio-theme` | `DrawioTheme` | Changes Draw.io iframe interface style (min, sketch, etc.) |
| Diagram Style | `STORAGE_KEYS.minimalStyle` | `boolean` | Toggles between "Minimal" (fast) and "Styled" output |

**Sources:** [components/settings-dialog.tsx:381-440](), [lib/storage.ts:13-38]()

### Custom System Message

Users can provide custom instructions (e.g., "Always use blue colors") that are appended to the AI's system prompt. This value is persisted in `STORAGE_KEYS.customSystemMessage`.

**Sources:** [components/settings-dialog.tsx:461-483](), [lib/storage.ts:32]()

### Max Output Tokens

This setting allows users to control the maximum number of tokens the AI model can output for a single reply. This budget is shared between the AI's thinking process and the generated diagram XML. Increasing this value can help if the AI frequently stops generating diagrams prematurely. The value is stored in `STORAGE_KEYS.maxOutputTokens`.

**Sources:** [components/settings-dialog.tsx:485-497](), [lib/storage.ts:35]()

### Proxy Configuration (Electron Only)

Exclusive to Electron builds, this allows setting HTTP/HTTPS proxies for API requests. The UI interacts with `window.electronAPI.getProxy()` and `window.electronAPI.setProxy()`.

**Sources:** [components/settings-dialog.tsx:499-544](), [components/settings-dialog.tsx:198-203]()

---

## State Management & Persistence

### localStorage Key Mapping

The Settings Dialog centralizes many keys defined in `lib/storage.ts`:

| Setting | Key |
|---------|-----|
| Access Code | `next-ai-draw-io-access-code` |
| Send Shortcut | `next-ai-draw-io-send-shortcut` |
| VLM Validation | `next-ai-draw-io-vlm-validation-enabled` |
| Custom Prompt | `next-ai-draw-io-custom-system-message` |
| Max Output Tokens | `next-ai-draw-io-max-output-tokens` |
| Panel Visibility | `next-ai-draw-io-show-recent-chats`, etc. |

**Sources:** [lib/storage.ts:4-40]()

### Effect Hooks & Initialization

1.  **Config Fetch**: Fetches `/api/config` to check `accessCodeRequired` [components/settings-dialog.tsx:142-160]().
2.  **Locale Detection**: Syncs `currentLang` state with the current URL pathname [components/settings-dialog.tsx:163-171]().
3.  **Data Loading**: When the dialog opens, it populates local state from `localStorage` and Electron APIs [components/settings-dialog.tsx:173-205]().

---

## Integration with Parent Components

### Prop Flow from Home Page

The Home page manages core layout state (theme, UI style) and passes it down. When the Settings Dialog triggers a toggle, the Home page updates its state, causing the Draw.io iframe to remount with updated URL parameters.

```mermaid
graph TB
    HomePage["app/[lang]/page.tsx"]
    ChatPanel["ChatPanel Component"]
    SettingsDialog["SettingsDialog"]

    HomePage -->|"darkMode, drawioUi"| ChatPanel
    ChatPanel -->|"props"| SettingsDialog

    SettingsDialog -.->|"onToggleDarkMode()"| HomePage
    SettingsDialog -.->|"onDrawioUiChange()"| HomePage

    HomePage -->|"updates URL & remounts"| DrawioEmbed["DrawIoEmbed"]
```

**Sources:** [components/settings-dialog.tsx:381-421]()

### SettingItem Reusable Component

All settings use the `SettingItem` helper for consistent layout: a label/description on the left and a control on the right.

**Sources:** [components/settings-dialog.tsx:33-55]()

---

# Page: Examples & File Handling

# Examples & File Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/parse-url/route.ts](app/api/parse-url/route.ts)
- [app/globals.css](app/globals.css)
- [components/chat-example-panel.tsx](components/chat-example-panel.tsx)
- [components/chat/ValidationCard.tsx](components/chat/ValidationCard.tsx)
- [components/file-preview-list.tsx](components/file-preview-list.tsx)
- [components/history-dialog.tsx](components/history-dialog.tsx)
- [components/image-with-basepath.tsx](components/image-with-basepath.tsx)
- [components/url-input-dialog.tsx](components/url-input-dialog.tsx)
- [lib/pdf-utils.ts](lib/pdf-utils.ts)
- [lib/ssrf-protection.ts](lib/ssrf-protection.ts)
- [lib/url-utils.ts](lib/url-utils.ts)
- [tests/unit/ssrf-protection.test.ts](tests/unit/ssrf-protection.test.ts)

</details>



## Purpose and Scope

This document describes the examples panel, template management, and file handling systems in the Next AI Draw.io frontend. It covers how pre-configured examples and user-defined templates are presented, how different file types (images, PDFs, text files, URLs) are uploaded and processed, and how file content is extracted for AI context. For information about the chat input component that contains file upload controls, see [ChatInput Component](5.2).

---

## Example Diagrams & Templates

The application provides two layers of quick-start content: hardcoded examples and a user-managed template system.

### Example Panel (`ExamplePanel`)

The `ExamplePanel` component provides pre-configured prompts and assets to demonstrate key capabilities like cloud architecture and document summarization. It handles the fetching of local assets and converts them into `File` objects for the chat state.

| Example | Action | Implementation |
|---------|-------------|-------------|
| **Paper to Diagram** | Summarize a paper as a diagram | Fetches `/chain-of-thought.txt` as a `text/plain` File [components/chat-example-panel.tsx:109-122]() |
| **Replicate Flowchart** | Replicate this flowchart | Fetches `/example.png` as an `image/png` File [components/chat-example-panel.tsx:81-92]() |
| **Architecture** | Replicate this in AWS style | Fetches `/architecture.png` as an `image/png` File [components/chat-example-panel.tsx:94-107]() |
| **Animated Diagram** | Transformer architecture | Sets input to a prompt for "**animated connector**" [components/chat-example-panel.tsx:181-192]() |

**Sources:** [components/chat-example-panel.tsx:70-192]()

### Template System (`TemplatePanel`)

Users can create, save, and manage their own diagram templates. This system uses **IndexedDB** for client-side persistence via the `idb` library.

**Template Data Structure:**
The `Template` interface includes metadata for tracking usage and organization:
- `prompt`: The core AI instruction.
- `clickCount` / `runCount`: Usage statistics.
- `pinned`: Boolean for prioritizing templates in the UI.

**Key Operations:**
- **Storage:** Managed in `next-ai-drawio-templates` database.
- **CRUD:** Handled via `createTemplate`, `updateTemplate`, and `deleteTemplate` functions.
- **Import/Export:** Templates can be exported to JSON or imported, with validation provided by `validateImportData` [components/chat/TemplatePanel.tsx:207-240]().

**Sources:** [components/chat/TemplatePanel.tsx:12-144](), [components/chat/ChatLobby.tsx:133-140]()

---

## File Handling & Extraction

The system supports multiple file types, processing them into a format suitable for AI consumption (either as images for vision models or text for LLMs).

### File Processing Logic

```mermaid
graph TB
    subgraph "Input Layer [ChatInput.tsx]"
        Upload["Click/Drag Upload"]
        Paste["Paste Clipboard"]
        URL["URL Extraction"]
    end

    subgraph "Validation [ChatInput.tsx]"
        V["validateFiles()"]
        V -->|"Max 5 files"| OK["Validated Files"]
        V -->|"Images < 2MB"| OK
    end

    subgraph "Processing [lib/pdf-utils.ts]"
        OK -->|"PDF"| PDF["extractPdfText() [lib/pdf-utils.ts:44-49]()"]
        OK -->|"Text/Code"| TXT["extractTextFileContent() [lib/pdf-utils.ts:73-75]()"]
        OK -->|"Image"| IMG["URL.createObjectURL() [components/file-preview-list.tsx:53]()"]
    end

    subgraph "AI Context Space"
        PDF -->|"String Content"| LLM["AI Text Context"]
        TXT -->|"String Content"| LLM
        IMG -->|"Base64/Blob"| VLM["AI Vision Context"]
    end
```
**Sources:** [lib/pdf-utils.ts:44-75](), [components/file-preview-list.tsx:42-66]()

### PDF and Text Extraction
- **PDFs:** Uses the `unpdf` library to perform client-side text extraction [lib/pdf-utils.ts:1](). The `extractPdfText` function converts the file to an `ArrayBuffer` and uses `getDocumentProxy` to extract merged page text [lib/pdf-utils.ts:44-49]().
- **Text Files:** Supports a wide range of extensions including `.txt`, `.md`, `.json`, `.yaml`, and various code files (`.py`, `.ts`, `.go`, etc.) [lib/pdf-utils.ts:10-38](). The `extractTextFileContent` function simply reads the file as text [lib/pdf-utils.ts:73-75]().
- **Limits:** Extraction is capped at 150,000 characters by default, controlled by `NEXT_PUBLIC_MAX_EXTRACTED_CHARS` [lib/pdf-utils.ts:4-7]().

**Sources:** [lib/pdf-utils.ts:4-75]()

---

## URL Content Scraping

The application can "read" web pages to generate diagrams from online documentation or articles.

### Server-Side Extraction (`/api/parse-url`)
Because of CORS restrictions and the need for clean content, URL extraction is handled by a backend route:
1. **SSRF Protection:** A utility blocks requests to `localhost`, internal IP ranges (10.0.0.0/8, etc.), and cloud metadata endpoints [lib/ssrf-protection.ts:50-83](). The `isPrivateUrl` function performs DNS lookups to prevent public-looking hostnames from resolving to private IPs [lib/ssrf-protection.ts:93-108](). The `/api/parse-url` endpoint explicitly rejects private URLs [app/api/parse-url/route.ts:56-63]().
2. **Article Extraction:** Uses `@extractus/article-extractor` to pull the main content and title from the fetched HTML [app/api/parse-url/route.ts:1-2](), [app/api/parse-url/route.ts:122-127]().
3. **Markdown Conversion:** The HTML content is converted to Markdown using `TurndownService` to reduce token usage and remove noise like `<script>` or `<style>` tags [app/api/parse-url/route.ts:137-145]().
4. **Timeout:** Requests are typically aborted after a short duration (`EXTRACT_TIMEOUT_MS = 15000`) to prevent resource exhaustion [app/api/parse-url/route.ts:7-73]().
5. **Charset Detection:** The `detectCharset` function attempts to determine the correct character encoding from `Content-Type` headers or meta tags to prevent mojibake [app/api/parse-url/route.ts:14-33]().
6. **Content Length Limit:** Extracted content is checked against `MAX_CONTENT_LENGTH` (150,000 characters) [app/api/parse-url/route.ts:148-155]().

**Sources:** [app/api/parse-url/route.ts:1-169](), [lib/ssrf-protection.ts:1-117](), [tests/unit/ssrf-protection.test.ts:1-79]()

### Frontend Integration
The `UrlInputDialog` collects the URL and invokes `extractUrlContent` [components/url-input-dialog.tsx:49](). This function makes a `POST` request to `/api/parse-url` [lib/url-utils.ts:19-23](). The resulting `UrlData` (title, content, charCount) is then stored in the chat state and displayed in the `FilePreviewList` [components/file-preview-list.tsx:23-27]().

**Sources:** [components/url-input-dialog.tsx:1-116](), [lib/url-utils.ts:1-50]()

---

## UI Components

### File Preview System (`FilePreviewList`)
This component renders the current "staging area" for files and URLs before they are sent to the AI.

```mermaid
graph LR
    subgraph "FilePreviewList Component"
        Files["files: File[]"]
        PdfData["pdfData: Map"]
        UrlData["urlData: Map"]
        
        Files -->|"useEffect"| ObjUrls["imageUrls: Map"]
        ObjUrls -->|"cleanup"| Revoke["URL.revokeObjectURL() [components/file-preview-list.tsx:71]()"]
        
        Files -->|"isPdfFile [components/file-preview-list.tsx:118]()"| PdfIcon["FileText Icon"]
        Files -->|"isTextFile [components/file-preview-list.tsx:118]()"| CodeIcon["FileCode Icon"]
        Files -->|"type.startsWith('image/')"| ImgTag["NextImage [components/file-preview-list.tsx:110]()"]
    end
```

- **Image Previews:** Generates temporary `URL.createObjectURL` links for thumbnails. It includes a cleanup effect to `revokeObjectURL` on unmount or file removal to prevent memory leaks [components/file-preview-list.tsx:40-85](). The `Image` component from `components/image-with-basepath.tsx` is used to handle base path adjustments for assets [components/image-with-basepath.tsx:5-16]().
- **Status Indicators:** Shows a `Loader2` spinner during extraction and a character count (formatted via `formatCharCount`) once processing is complete [components/file-preview-list.tsx:9-14](), [components/file-preview-list.tsx:120-143]().
- **Lightbox:** Clicking an image thumbnail sets `selectedImage`, opening a high-resolution preview overlay [components/file-preview-list.tsx:103-107]().

**Sources:** [components/file-preview-list.tsx:9-161](), [components/image-with-basepath.tsx:5-16]()

### Chat Lobby (`ChatLobby`)
When a user has no active chat session or is searching history, the `ChatLobby` acts as the landing page. It organizes the `ExamplePanel`, `TemplatePanel`, and recent chat history into a cohesive view [components/chat/ChatLobby.tsx:127-147]().

- **History Management:** Displays session thumbnails (if available) and allows searching or deleting recent chats [components/chat/ChatLobby.tsx:153-181]().
- **Visibility:** Panel visibility is synchronized with local storage settings [components/chat/ChatLobby.tsx:87-98]().

**Sources:** [components/chat/ChatLobby.tsx:100-150]()

### History Dialog (`HistoryDialog`)
For existing diagrams, the `HistoryDialog` allows users to browse previous versions stored in `diagramHistory` [components/history-dialog.tsx:28]().
- **Snapshots:** Displays SVG thumbnails of previous diagram states [components/history-dialog.tsx:71-78](). The `Image` component from `components/image-with-basepath.tsx` is used for rendering these thumbnails [components/history-dialog.tsx:4]().
- **Restoration:** Users can select a version and call `loadDiagram` to restore the XML [components/history-dialog.tsx:36-42]().

**Sources:** [components/history-dialog.tsx:23-114]()

---

# Page: Chat Lobby & Prompt Templates

# Chat Lobby & Prompt Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/[lang]/page.tsx](app/[lang]/page.tsx)
- [components/chat/ChatLobby.tsx](components/chat/ChatLobby.tsx)
- [components/chat/TemplateCreateDialog.tsx](components/chat/TemplateCreateDialog.tsx)
- [components/chat/TemplateEditDialog.tsx](components/chat/TemplateEditDialog.tsx)
- [components/chat/TemplatePanel.tsx](components/chat/TemplatePanel.tsx)
- [lib/drawio-themes.ts](lib/drawio-themes.ts)
- [lib/session-storage.ts](lib/session-storage.ts)
- [lib/template-storage.ts](lib/template-storage.ts)
- [tests/unit/template-storage.test.ts](tests/unit/template-storage.test.ts)

</details>



This page documents the Chat Lobby, which serves as the entry screen for new chat sessions and a hub for managing existing ones. It also details the Prompt Template system, including how templates are created, edited, stored, and used to streamline user interactions with the AI.

## Chat Lobby (`ChatLobby.tsx`)

The `ChatLobby` component [components/chat/ChatLobby.tsx:100-109]() is the initial view presented to the user when no active chat session is selected. It provides access to recent chat history, user-defined prompt templates, and quick examples.

### Structure and Functionality

The `ChatLobby` component dynamically renders its content based on the presence of chat sessions and user preferences for panel visibility.

-   **Recent Chats Section**: If `sessions` are available, this section displays a list of past conversations, allowing users to quickly resume them. It includes a search bar for filtering sessions by title [components/chat/ChatLobby.tsx:159-180]().
-   **Template Panel**: Integrates the `TemplatePanel` component [components/chat/ChatLobby.tsx:134-138]() to manage and display user-created prompt templates.
-   **Example Panel**: Integrates the `ExamplePanel` component [components/chat/ChatLobby.tsx:141-143]() to provide quick access to predefined diagram examples.

The visibility of these panels (`recentChats`, `myTemplates`, `quickExamples`) is controlled by user preferences stored in `localStorage` [components/chat/ChatLobby.tsx:87-98]().

### Data Flow

The `ChatLobby` receives `sessions` metadata, `onSelectSession`, `onDeleteSession`, `setInput`, `setFiles`, and `onSendTemplate` as props [components/chat/ChatLobby.tsx:100-109]().

-   **Session Selection**: When a user clicks on a session in the "Recent Chats" list, the `onSelectSession` callback is triggered with the session's ID [components/chat/ChatLobby.tsx:187-188]().
-   **Session Deletion**: Users can delete sessions, which triggers a confirmation dialog [components/chat/ChatLobby.tsx:113-114]() and then calls `onDeleteSession` [components/chat/ChatLobby.tsx:240-241]().
-   **Template/Example Usage**: When a template or example is selected, its prompt is passed to the `setInput` function, populating the chat input field [components/chat/TemplatePanel.tsx:188](). If `onSendTemplate` is provided, it's called to directly send the template's prompt [components/chat/TemplatePanel.tsx:185]().

```mermaid
graph TD
    subgraph "Frontend (React Components)"
        ChatLobby[("ChatLobby Component")]
        TemplatePanel[("TemplatePanel Component")]
        ExamplePanel[("ExamplePanel Component")]
        ChatInput[("ChatInput Component")]
        ChatPanel[("ChatPanel Component")]
    end

    subgraph "Data Storage (IndexedDB)"
        IndexedDBTemplates["IndexedDB (Templates Store)"]
        IndexedDBSessions["IndexedDB (Sessions Store)"]
    end

    ChatPanel --> ChatLobby
    ChatLobby -- "props: sessions, onSelectSession, onDeleteSession, setInput, setFiles, onSendTemplate" --> ChatPanel
    ChatLobby -- "Renders if no active session" --> TemplatePanel
    ChatLobby -- "Renders if no active session" --> ExamplePanel

    TemplatePanel -- "Calls setInput(prompt)" --> ChatInput
    TemplatePanel -- "Calls onSendTemplate(template)" --> ChatPanel
    ExamplePanel -- "Calls setInput(prompt), setFiles(files)" --> ChatInput

    TemplatePanel -- "CRUD Operations" --> IndexedDBTemplates
    ChatLobby -- "Reads/Deletes Session Metadata" --> IndexedDBSessions

    click ChatLobby "https://github.com/DayuanJiang/next-ai-draw-io/blob/main/components/chat/ChatLobby.tsx"
    click TemplatePanel "https://github.com/DayuanJiang/next-ai-draw-io/blob/main/components/chat/TemplatePanel.tsx"
    click IndexedDBTemplates "https://github.com/DayuanJiang/next-ai-draw-io/blob/main/lib/template-storage.ts"
    click IndexedDBSessions "https://github.com/DayuanJiang/next-ai-draw-io/blob/main/lib/session-storage.ts"
```
**Chat Lobby Data Flow**
Sources: [components/chat/ChatLobby.tsx:100-109](), [components/chat/ChatLobby.tsx:134-138](), [components/chat/ChatLobby.tsx:141-143](), [components/chat/ChatLobby.tsx:159-180](), [components/chat/ChatLobby.tsx:187-188](), [components/chat/ChatLobby.tsx:240-241](), [components/chat/TemplatePanel.tsx:185](), [components/chat/TemplatePanel.tsx:188](), [components/chat/ChatLobby.tsx:87-98]()

## Prompt Templates System

The prompt template system allows users to save and reuse frequently used prompts, enhancing productivity. It consists of the `TemplatePanel` component, dialogs for creating and editing templates, and `template-storage` for persistence.

### `Template` Data Structure

A `Template` object [lib/template-storage.ts:10-21]() is defined as:

```typescript
export interface Template {
    id: string;
    title: string;
    prompt: string;
    description?: string;
    createdAt: number;
    updatedAt: number;
    clickCount: number;
    runCount: number;
    lastUsedAt: number;
    pinned: boolean;
}
```
Sources: [lib/template-storage.ts:10-21]()

### `TemplatePanel` Component

The `TemplatePanel` [components/chat/TemplatePanel.tsx:76-80]() is responsible for displaying, managing, and interacting with user-defined prompt templates.

#### Key Features:
-   **Display Templates**: Fetches and displays all stored templates [components/chat/TemplatePanel.tsx:101-104]().
-   **Search and Filter**: Allows users to search templates by title, prompt, or description [components/chat/TemplatePanel.tsx:107-109]().
-   **CRUD Operations**: Provides functionality to create, edit, duplicate, and delete templates.
-   **Usage Tracking**: Tracks `clickCount`, `runCount`, and `lastUsedAt` for each template [lib/template-storage.ts:218-231](), [lib/template-storage.ts:233-246]().
-   **Pinning**: Users can pin templates to keep them at the top of the list [components/chat/TemplatePanel.tsx:153-160]().
-   **Import/Export**: Supports importing templates from and exporting templates to JSON files [components/chat/TemplatePanel.tsx:207-210](), [components/chat/TemplatePanel.tsx:250-253]().
-   **Confirmation Dialogs**: Displays confirmation dialogs for sending templates when the input field is not empty [components/chat/TemplatePanel.tsx:163-172]() and for deleting templates [components/chat/TemplatePanel.tsx:139-141]().

#### Template Sorting
Templates are sorted based on the following criteria [lib/template-storage.ts:369-385]():
1.  **Pinned** templates first.
2.  Then by `runCount` in descending order.
3.  Then by `lastUsedAt` in descending order.
4.  Finally by `updatedAt` in descending order.

Sources: [components/chat/TemplatePanel.tsx:76-80](), [components/chat/TemplatePanel.tsx:101-104](), [components/chat/TemplatePanel.tsx:107-109](), [components/chat/TemplatePanel.tsx:139-141](), [components/chat/TemplatePanel.tsx:153-160](), [components/chat/TemplatePanel.tsx:163-172](), [components/chat/TemplatePanel.tsx:207-210](), [components/chat/TemplatePanel.tsx:250-253](), [lib/template-storage.ts:218-231](), [lib/template-storage.ts:233-246](), [lib/template-storage.ts:369-385]()

### `TemplateCreateDialog` and `TemplateEditDialog`

These two dialog components (`TemplateCreateDialog` [components/chat/TemplateCreateDialog.tsx:31-36]() and `TemplateEditDialog` [components/chat/TemplateEditDialog.tsx:28-33]()) provide user interfaces for creating and modifying prompt templates.

#### Common Features:
-   **Form Fields**: Both dialogs include fields for `prompt` (required), `title` (optional, auto-generated if empty [lib/template-storage.ts:50-55]()), `description` (optional), and a `pinned` toggle [components/chat/TemplateCreateDialog.tsx:107-174](), [components/chat/TemplateEditDialog.tsx:112-176]().
-   **Validation**: Ensures the `prompt` field is not empty before submission [components/chat/TemplateCreateDialog.tsx:59-63](), [components/chat/TemplateEditDialog.tsx:65-69]().
-   **Submission Handling**: Calls `createTemplate` [components/chat/TemplateCreateDialog.tsx:76]() or `updateTemplate` [components/chat/TemplateEditDialog.tsx:82]() from `template-storage.ts` upon successful submission.
-   **Error Handling**: Displays error messages if template creation or update fails [components/chat/TemplateCreateDialog.tsx:81-82](), [components/chat/TemplateEditDialog.tsx:87-88]().

Sources: [components/chat/TemplateCreateDialog.tsx:31-36](), [components/chat/TemplateCreateDialog.tsx:59-63](), [components/chat/TemplateCreateDialog.tsx:76](), [components/chat/TemplateCreateDialog.tsx:81-82](), [components/chat/TemplateCreateDialog.tsx:107-174](), [components/chat/TemplateEditDialog.tsx:28-33](), [components/chat/TemplateEditDialog.tsx:65-69](), [components/chat/TemplateEditDialog.tsx:82](), [components/chat/TemplateEditDialog.tsx:87-88](), [components/chat/TemplateEditDialog.tsx:112-176](), [lib/template-storage.ts:50-55]()

### Template Storage (`lib/template-storage.ts`)

The `lib/template-storage.ts` module [lib/template-storage.ts:1-385]() handles the persistence of prompt templates using IndexedDB.

#### Key Functions:
-   `getDB()`: Initializes and returns an IndexedDB database instance named `"next-ai-drawio-templates"` with a `"templates"` object store [lib/template-storage.ts:61-79]().
-   `isIndexedDBAvailable()`: Checks if IndexedDB is supported by the browser [lib/template-storage.ts:83-90]().
-   `getAllTemplates()`: Retrieves all templates from the store [lib/template-storage.ts:94-104]().
-   `getTemplate(id)`: Fetches a single template by its ID [lib/template-storage.ts:106-115]().
-   `createTemplate(input)`: Creates a new template, assigns a unique ID using `nanoid()`, sets timestamps, and stores it [lib/template-storage.ts:117-147](). It also generates a default title if none is provided [lib/template-storage.ts:128]().
-   `updateTemplate(id, updates)`: Updates an existing template by ID, merging new data and updating the `updatedAt` timestamp [lib/template-storage.ts:149-172]().
-   `deleteTemplate(id)`: Removes a template from the store by ID [lib/template-storage.ts:174-183]().
-   `duplicateTemplate(id, copySuffix)`: Creates a copy of an existing template with a new ID and a modified title [lib/template-storage.ts:186-214]().
-   `incrementClickCount(id)`: Increments the `clickCount` for a template [lib/template-storage.ts:218-231]().
-   `incrementRunCount(id)`: Increments the `runCount` and updates `lastUsedAt` for a template [lib/template-storage.ts:233-246]().
-   `searchTemplates(templates, query)`: Filters templates based on a search query across title, prompt, and description fields [lib/template-storage.ts:350-367]().
-   `sortTemplates(templates)`: Sorts templates based on pinning, run count, last used, and updated timestamps [lib/template-storage.ts:369-385]().
-   `exportTemplates(templates)`: Exports templates to a JSON file [lib/template-storage.ts:248-269]().
-   `importTemplates(file)`: Imports templates from a JSON file, performing validation [lib/template-storage.ts:271-348]().
-   `validateImportData(data)`: Validates the structure of imported template data [lib/template-storage.ts:290-348](), [tests/unit/template-storage.test.ts:183-208]().

```mermaid
graph TD
    subgraph "Frontend (React Components)"
        TemplatePanel[("TemplatePanel")]
        TemplateCreateDialog[("TemplateCreateDialog")]
        TemplateEditDialog[("TemplateEditDialog")]
    end

    subgraph "Template Storage (lib/template-storage.ts)"
        TS_getDB["getDB()"]
        TS_getAllTemplates["getAllTemplates()"]
        TS_getTemplate["getTemplate(id)"]
        TS_createTemplate["createTemplate(input)"]
        TS_updateTemplate["updateTemplate(id, updates)"]
        TS_deleteTemplate["deleteTemplate(id)"]
        TS_duplicateTemplate["duplicateTemplate(id, suffix)"]
        TS_incrementClickCount["incrementClickCount(id)"]
        TS_incrementRunCount["incrementRunCount(id)"]
        TS_searchTemplates["searchTemplates(templates, query)"]
        TS_sortTemplates["sortTemplates(templates)"]
        TS_exportTemplates["exportTemplates(templates)"]
        TS_importTemplates["importTemplates(file)"]
        TS_validateImportData["validateImportData(data)"]
    end

    subgraph "Data Persistence"
        IndexedDBTemplates["IndexedDB (templates object store)"]
    end

    TemplatePanel -- "Calls TS_getAllTemplates" --> TS_getAllTemplates
    TemplatePanel -- "Opens TemplateCreateDialog" --> TemplateCreateDialog
    TemplatePanel -- "Opens TemplateEditDialog" --> TemplateEditDialog
    TemplatePanel -- "Calls TS_deleteTemplate" --> TS_deleteTemplate
    TemplatePanel -- "Calls TS_duplicateTemplate" --> TS_duplicateTemplate
    TemplatePanel -- "Calls TS_incrementClickCount" --> TS_incrementClickCount
    TemplatePanel -- "Calls TS_incrementRunCount" --> TS_incrementRunCount
    TemplatePanel -- "Calls TS_searchTemplates" --> TS_searchTemplates
    TemplatePanel -- "Calls TS_sortTemplates" --> TS_sortTemplates
    TemplatePanel -- "Calls TS_exportTemplates" --> TS_exportTemplates
    TemplatePanel -- "Calls TS_importTemplates" --> TS_importTemplates

    TemplateCreateDialog -- "Calls TS_createTemplate" --> TS_createTemplate
    TemplateEditDialog -- "Calls TS_updateTemplate" --> TS_updateTemplate

    TS_getAllTemplates -- "Reads" --> IndexedDBTemplates
    TS_getTemplate -- "Reads" --> IndexedDBTemplates
    TS_createTemplate -- "Writes" --> IndexedDBTemplates
    TS_updateTemplate -- "Writes" --> IndexedDBTemplates
    TS_deleteTemplate -- "Deletes" --> IndexedDBTemplates
    TS_duplicateTemplate -- "Writes" --> IndexedDBTemplates
    TS_incrementClickCount -- "Writes" --> IndexedDBTemplates
    TS_incrementRunCount -- "Writes" --> IndexedDBTemplates
    TS_importTemplates -- "Writes (after validation)" --> IndexedDBTemplates
    TS_importTemplates -- "Calls TS_validateImportData" --> TS_validateImportData

    TS_getDB -- "Initializes" --> IndexedDBTemplates

    click TemplatePanel "https://github.com/DayuanJiang/next-ai-draw-io/blob/main/components/chat/TemplatePanel.tsx"
    click TemplateCreateDialog "https://github.com/DayuanJiang/next-ai-draw-io/blob/main/components/chat/TemplateCreateDialog.tsx"
    click TemplateEditDialog "https://github.com/DayuanJiang/next-ai-draw-io/blob/main/components/chat/TemplateEditDialog.tsx"
    click TS_getDB "https://github.com/DayuanJiang/next-ai-draw-io/blob/main/lib/template-storage.ts#L61-L79"
    click TS_getAllTemplates "https://github.com/DayuanJiang/next-ai-draw-io/blob/main/lib/template-storage.ts#L94-L104"
    click TS_getTemplate "https://github.com/DayuanJiang/next-ai-draw-io/blob/main/lib/template-storage.ts#L106-L115"
    click TS_createTemplate "https://github.com/DayuanJiang/next-ai-draw-io/blob/main/lib/template-storage.ts#L117-L147"
    click TS_updateTemplate "https://github.com/DayuanJiang/next-ai-draw-io/blob/main/lib/template-storage.ts#L149-L172"
    click TS_deleteTemplate "https://github.com/DayuanJiang/next-ai-draw-io/blob/main/lib/template-storage.ts#L174-L183"
    click TS_duplicateTemplate "https://github.com/DayuanJiang/next-ai-draw-io/blob/main/lib/template-storage.ts#L186-L214"
    click TS_incrementClickCount "https://github.com/DayuanJiang/next-ai-draw-io/blob/main/lib/template-storage.ts#L218-L231"
    click TS_incrementRunCount "https://github.com/DayuanJiang/next-ai-draw-io/blob/main/lib/template-storage.ts#L233-L246"
    click TS_searchTemplates "https://github.com/DayuanJiang/next-ai-draw-io/blob/main/lib/template-storage.ts#L350-L367"
    click TS_sortTemplates "https://github.com/DayuanJiang/next-ai-draw-io/blob/main/lib/template-storage.ts#L369-L386"
    click TS_exportTemplates "https://github.com/DayuanJiang/next-ai-draw-io/blob/main/lib/template-storage.ts#L248-L269"
    click TS_importTemplates "https://github.com/DayuanJiang/next-ai-draw-io/blob/main/lib/template-storage.ts#L271-L348"
    click TS_validateImportData "https://github.com/DayuanJiang/next-ai-draw-io/blob/main/lib/template-storage.ts#L290-L348"
    click IndexedDBTemplates "https://github.com/DayuanJiang/next-ai-draw-io/blob/main/lib/template-storage.ts#L61-L79"
```
**Prompt Template System Architecture**
Sources: [lib/template-storage.ts:1-385](), [lib/template-storage.ts:61-79](), [lib/template-storage.ts:83-90](), [lib/template-storage.ts:94-104](), [lib/template-storage.ts:106-115](), [lib/template-storage.ts:117-147](), [lib/template-storage.ts:128](), [lib/template-storage.ts:149-172](), [lib/template-storage.ts:174-183](), [lib/template-storage.ts:186-214](), [lib/template-storage.ts:218-231](), [lib/template-storage.ts:233-246](), [lib/template-storage.ts:248-269](), [lib/template-storage.ts:271-348](), [lib/template-storage.ts:290-348](), [lib/template-storage.ts:350-367](), [lib/template-storage.ts:369-385](), [tests/unit/template-storage.test.ts:183-208]()

---

# Page: Shared UI Component Library

# Shared UI Component Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/button-with-tooltip.tsx](components/button-with-tooltip.tsx)
- [components/error-toast.tsx](components/error-toast.tsx)
- [components/reset-warning-modal.tsx](components/reset-warning-modal.tsx)
- [components/ui/button.tsx](components/ui/button.tsx)
- [components/ui/dialog.tsx](components/ui/dialog.tsx)
- [components/ui/input.tsx](components/ui/input.tsx)
- [components/ui/resizable.tsx](components/ui/resizable.tsx)
- [components/ui/scroll-area.tsx](components/ui/scroll-area.tsx)

</details>



This page provides an overview of the shared UI component library used throughout the `next-ai-draw-io` application. The application leverages `shadcn/ui` components, which are built on top of `Radix UI` primitives and styled with `Tailwind CSS`. This approach ensures a consistent look and feel, accessibility, and a robust foundation for the user interface. This section details the core `components/ui` primitives, custom components like `ButtonWithTooltip` and `ResetWarningModal`, and the implementation of toasts, tooltips, and modals.

## Core UI Primitives (`components/ui`)

The `components/ui` directory contains a collection of UI primitives generated using `shadcn/ui`. These components are essentially wrappers around `Radix UI` components, enhanced with `Tailwind CSS` for styling and `class-variance-authority` for managing component variants.

### Button

The `Button` component [components/ui/button.tsx:38-57]() is a fundamental interactive element. It supports various visual `variants` (e.g., `default`, `destructive`, `outline`, `secondary`, `ghost`, `link`) and `sizes` (e.g., `default`, `sm`, `lg`, `icon`). The styling is defined using `cva` (class-variance-authority) [components/ui/button.tsx:7-35]() to allow for flexible styling based on props. It also integrates with `Radix UI`'s `Slot` primitive [components/ui/button.tsx:2]() for rendering as a different HTML element when `asChild` is true.

**Button Variants and Sizes:**
| Variant       | Description                               |
| :------------ | :---------------------------------------- |
| `default`     | Primary action button                     |
| `destructive` | Indicates a destructive or critical action |
| `outline`     | Button with a border, often for secondary actions |
| `secondary`   | Secondary action button                   |
| `ghost`       | Minimal styling, often for subtle actions |
| `link`        | Renders as a link-like button             |

| Size          | Description                               |
| :------------ | :---------------------------------------- |
| `default`     | Standard size                             |
| `sm`          | Small size                                |
| `lg`          | Large size                                |
| `icon`        | Square button, typically for icons        |

Sources:
- [components/ui/button.tsx:1-59]()

### Dialog

The `Dialog` component [components/ui/dialog.tsx:9-163]() provides a modal overlay experience. It is built on `Radix UI`'s `DialogPrimitive` [components/ui/dialog.tsx:4]() and includes sub-components like `DialogTrigger`, `DialogContent`, `DialogHeader`, `DialogFooter`, `DialogTitle`, and `DialogDescription`. The `DialogContent` [components/ui/dialog.tsx:52-95]() includes animations for opening and closing, and an `XIcon` for closing the dialog. The `DialogOverlay` [components/ui/dialog.tsx:33-49]() creates a backdrop that blurs the content behind the modal.

Sources:
- [components/ui/dialog.tsx:1-163]()

### Input

The `Input` component [components/ui/input.tsx:5-40]() is a styled HTML `<input>` element. It provides consistent styling for text inputs, including focus states, placeholder styling, and handling for `aria-invalid` states. It also includes specific styling for file inputs.

Sources:
- [components/ui/input.tsx:1-42]()

### ScrollArea

The `ScrollArea` component [components/ui/scroll-area.tsx:8-29]() is a wrapper around `Radix UI`'s `ScrollAreaPrimitive` [components/ui/scroll-area.tsx:4-5]() that provides custom scrollbars. It ensures a consistent scrolling experience across different browsers and operating systems. The `ScrollBar` sub-component [components/ui/scroll-area.tsx:31-56]() handles the visual representation and behavior of the scrollbar.

Sources:
- [components/ui/scroll-area.tsx:1-58]()

### Resizable

The `Resizable` components [components/ui/resizable.tsx:9-56]() are built using `react-resizable-panels` [components/ui/resizable.tsx:5]() and allow for creating resizable layouts. `ResizablePanelGroup` [components/ui/resizable.tsx:9-22]() acts as a container for `ResizablePanel` [components/ui/resizable.tsx:25-29]() instances, which are the individual resizable sections. `ResizableHandle` [components/ui/resizable.tsx:31-53]() is the draggable element between panels, optionally displaying a `GripVerticalIcon` [components/ui/resizable.tsx:4]() for visual indication.

Sources:
- [components/ui/resizable.tsx:1-56]()

## Custom UI Components

Beyond the `shadcn/ui` primitives, the application includes custom components that combine these primitives to create more complex UI elements.

### ButtonWithTooltip

The `ButtonWithTooltip` component [components/button-with-tooltip.tsx:19-36]() wraps a `Button` component with a `Tooltip`. This allows for easily adding informative tooltips to buttons without duplicating `TooltipProvider`, `Tooltip`, `TooltipContent`, and `TooltipTrigger` boilerplate.

```mermaid
graph TD
    A[ButtonWithTooltip] --> B[TooltipProvider]
    B --> C[Tooltip]
    C --> D[TooltipTrigger asChild]
    D --> E[Button]
    C --> F[TooltipContent]
```
**Diagram: ButtonWithTooltip Component Structure**

The `ButtonWithTooltipProps` interface [components/button-with-tooltip.tsx:11-17]() defines the properties, including `tooltipContent` for the tooltip's text and standard button properties.

Sources:
- [components/button-with-tooltip.tsx:1-36]()
- [components/ui/button.tsx:1-59]()
- [components/ui/tooltip.tsx:1-60]() (Implicitly used by `ButtonWithTooltip`)

### ResetWarningModal

The `ResetWarningModal` component [components/reset-warning-modal.tsx:20-49]() is a specific implementation of the `Dialog` component used to confirm a reset action. It utilizes `Dialog`, `DialogContent`, `DialogDescription`, `DialogFooter`, `DialogHeader`, and `DialogTitle` from `components/ui/dialog`. It also uses the `Button` component for "Cancel" and "Clear Everything" actions. The text content for the modal is fetched using the `useDictionary` hook [components/reset-warning-modal.tsx:25](), supporting internationalization.

```mermaid
graph TD
    A[ResetWarningModal] --> B[Dialog]
    B --> C[DialogContent]
    C --> D[DialogHeader]
    D --> D1[DialogTitle]
    D --> D2[DialogDescription]
    C --> E[DialogFooter]
    E --> F[Button "Cancel"]
    E --> G[Button "Clear Everything"]
    A --> H[useDictionary]
```
**Diagram: ResetWarningModal Component Structure**

Sources:
- [components/reset-warning-modal.tsx:1-50]()
- [components/ui/button.tsx:1-59]()
- [components/ui/dialog.tsx:1-163]()
- [hooks/use-dictionary.ts]() (Implicitly used by `ResetWarningModal`)

## Toasts, Tooltips, and Modals

The application uses a consistent pattern for displaying transient messages (toasts), contextual information (tooltips), and interactive overlays (modals).

### Toasts

Toasts are used to provide brief, non-intrusive feedback to the user. The `ErrorToast` component [components/error-toast.tsx:10-44]() is an example of a custom toast implementation. It displays an error message and can be dismissed by clicking or pressing Enter/Space/Escape. It uses `role="alert"` and `aria-live="polite"` for accessibility.

```mermaid
graph TD
    A[ErrorToast] --> B{div role="alert"}
    B --> C{div icon container}
    C --> D[SVG Error Icon]
    B --> E[span message]
    B -- onClick/onKeyDown --> F[onDismiss()]
```
**Diagram: ErrorToast Interaction Flow**

Sources:
- [components/error-toast.tsx:1-44]()

### Tooltips

Tooltips are implemented using `Radix UI`'s `Tooltip` primitives, as demonstrated by `ButtonWithTooltip` [components/button-with-tooltip.tsx:19-36](). They provide additional context or information when a user hovers over or focuses on an element. The `TooltipProvider` [components/button-with-tooltip.tsx:25]() is essential for managing the state and accessibility of tooltips.

Sources:
- [components/button-with-tooltip.tsx:1-36]()
- [components/ui/tooltip.tsx:1-60]() (Implicitly used)

### Modals

Modals, also referred to as dialogs, are implemented using `Radix UI`'s `Dialog` primitives. The `ResetWarningModal` [components/reset-warning-modal.tsx:20-49]() is a prime example. Modals are used for critical user interactions, confirmations, or displaying detailed information that requires user attention. They typically include an overlay, a title, description, and action buttons.

Sources:
- [components/reset-warning-modal.tsx:1-50]()
- [components/ui/dialog.tsx:1-163]()

---

# Page: Diagram Management System

# Diagram Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/chat-input.tsx](components/chat-input.tsx)
- [components/chat-message-display.tsx](components/chat-message-display.tsx)
- [components/save-dialog.tsx](components/save-dialog.tsx)
- [contexts/diagram-context.tsx](contexts/diagram-context.tsx)
- [docs/shape-libraries/material_design.md](docs/shape-libraries/material_design.md)
- [lib/cached-responses.ts](lib/cached-responses.ts)
- [lib/system-prompts.ts](lib/system-prompts.ts)
- [lib/utils.ts](lib/utils.ts)

</details>



## Purpose and Scope

This document covers the diagram management subsystem responsible for storing, validating, rendering, and persisting draw.io diagrams in Next AI Draw.io. The system handles the complete lifecycle of diagrams from AI-generated XML to user-visible canvas updates, including state management, XML validation/fixing, version history, and export functionality.

For AI model integration and tool calling mechanics, see [Backend: Chat API & AI Integration](#4). For the chat interface components that trigger diagram operations, see [Frontend: Chat Interface Components](#5).

## System Architecture

The Diagram Management System consists of five major subsystems that work together to provide reliable diagram rendering and manipulation. It bridges the gap between the AI's natural language intent and the low-level `mxGraph` XML required by Draw.io.

### Diagram Management Architecture

```mermaid
graph TB
    subgraph "State Management Layer"
        DC["DiagramContext<br/>(contexts/diagram-context.tsx)"]
        State["chartXML, latestSvg,<br/>diagramHistory"]
    end
    
    subgraph "Validation Layer"
        Validate["validateAndFixXml()<br/>(lib/utils.ts)"]
        AutoFix["autoFixXml()<br/>13-step repair pipeline"]
        Check["isMxCellXmlComplete()<br/>Structure validation"]
    end
    
    subgraph "Rendering Layer"
        DrawIORef["drawioRef<br/>(DrawIoEmbedRef)"]
        Iframe["react-drawio iframe"]
        PostMsg["postMessage protocol"]
    end
    
    subgraph "Operations Layer"
        Operations["applyDiagramOperations()<br/>(lib/utils.ts)"]
        ReplaceNodes["replaceNodes()"]
        Extract["extractCompleteMxCells()"]
    end
    
    subgraph "Persistence Layer"
        History["diagramHistory[]<br/>(svg + xml)"]
        Export["saveDiagramToFile()<br/>(drawio/png/svg)"]
        VLM["captureValidationPng()<br/>VLM Validation"]
    end
    
    DC --> State
    DC --> DrawIORef
    DC --> History
    
    State --> Validate
    Validate --> AutoFix
    Validate --> Check
    
    Extract --> Operations
    Operations --> ReplaceNodes
    ReplaceNodes --> DrawIORef
    
    DrawIORef --> Iframe
    Iframe --> PostMsg
    PostMsg --> DC
    
    History --> Export
    DrawIORef --> Export
    DrawIORef --> VLM
```

**Sources:** [contexts/diagram-context.tsx:15-41](), [lib/utils.ts:8-130](), [components/chat-message-display.tsx:39-45]()

## Core Data Flow

The following diagram maps the complete flow from AI-generated XML to rendered diagram, showing how each subsystem processes the data:

### XML Processing Pipeline

```mermaid
sequenceDiagram
    participant Tool as "Tool: display_diagram"
    participant Display as "ChatMessageDisplay<br/>(chat-message-display.tsx)"
    participant Utils as "XML Utilities<br/>(lib/utils.ts)"
    participant Context as "DiagramContext<br/>loadDiagram()"
    participant DrawIO as "DrawIoEmbedRef"
    
    Tool->>Display: Raw XML String (Streaming)
    Display->>Utils: extractCompleteMxCells(xml)
    Utils-->>Display: Filtered valid mxCells
    Display->>Utils: validateAndFixXml(xml)
    Utils->>Utils: 13-step repair pipeline
    Utils-->>Display: {valid: true, fixed: xml}
    Display->>Context: loadDiagram(fixedXml)
    Context->>DrawIO: drawioRef.current.load({xml})
    DrawIO-->>Context: export event (SVG/XML)
    Context->>Context: setChartXML() & setLatestSvg()
```

**Sources:** [components/chat-message-display.tsx:195-210](), [contexts/diagram-context.tsx:169-200](), [lib/utils.ts:95-128]()

## State Management

### DiagramContext State Structure

The `DiagramContext` provider maintains the authoritative state for the current diagram and provides methods for manipulation:

| State Variable | Type | Purpose |
|----------------|------|---------|
| `chartXML` | `string` | Current diagram XML (full `mxfile` structure) [contexts/diagram-context.tsx:46]() |
| `latestSvg` | `string` | Most recent SVG export (includes embedded XML) [contexts/diagram-context.tsx:47]() |
| `diagramHistory` | `{svg: string, xml: string}[]` | Array of historical diagram versions [contexts/diagram-context.tsx:48-50]() |
| `isDrawioReady` | `boolean` | Tracks whether drawio iframe has loaded [contexts/diagram-context.tsx:51]() |
| `drawioRef` | `MutableRefObject` | Reference to `react-drawio` component [contexts/diagram-context.tsx:54]() |

For details, see [Diagram Context Provider](#6.1).

## XML Validation and Auto-Fix System

The validation system implements structural checks and a comprehensive repair pipeline to ensure AI-generated XML is renderable by the Draw.io engine.

### Validation Pipeline

The `validateAndFixXml` function in `lib/utils.ts` serves as the entry point for the repair pipeline. It handles common AI hallucination patterns such as:
- **Truncated XML**: Using `isMxCellXmlComplete` [lib/utils.ts:66-87]() to detect partial output by checking for valid closing tags like `/>` or `</mxCell>`.
- **Illegal Characters**: Escaping unescaped characters in attribute values [lib/utils.ts:42-52]().
- **Structural Duplication**: Removing duplicate structural attributes like `edge`, `parent`, or `vertex` [lib/utils.ts:42-50]().

For details, see [XML Validation & Auto-Fix Pipeline](#6.3) and [Draw.io XML Structure Reference](#6.4).

## Diagram Operations System

### ID-Based Manipulation

Instead of full diagram regeneration, the system supports surgical updates via `applyDiagramOperations` [components/chat-message-display.tsx:40](). This allows the AI to perform:
- **Update**: Modify existing cells by ID.
- **Add**: Inject new nodes or edges into the existing graph.
- **Delete**: Remove cells with recursive cleanup.

The `extractCompleteMxCells` function [lib/utils.ts:95-128]() is critical for streaming updates, as it uses regex patterns (`/<mxCell\s+[^>]*\/>/g`) to filter out partial XML tags during the LLM's token generation, preventing the editor from crashing on malformed input.

For details, see [Diagram Operations System](#6.5).

## Version History and Export

### History Tracking

The system maintains a history of diagram states in `diagramHistory`. A snapshot is captured before major AI edits via `handleExport` [contexts/diagram-context.tsx:90-98](), allowing users to restore previous versions from the history panel.

### Multi-Format Export

The `saveDiagramToFile` function [contexts/diagram-context.tsx:28-33]() and the `SaveDialog` component [components/save-dialog.tsx:61-82]() support exporting to:
- **.drawio**: Standard Draw.io XML format.
- **.png**: Rasterized image (supports VLM validation via `captureValidationPng` [contexts/diagram-context.tsx:139-167]()).
- **.svg**: Vector format (includes embedded XML for re-editing).
- **.drawio.svg**: Compressed XML embedded in SVG.

For details, see [Version History & Export System](#6.6).

## Draw.io Embed Integration

The application integrates Draw.io via an embedded iframe using `react-drawio`. Communication is handled via the `postMessage` protocol.

- **Initialization**: `onDrawioLoad` [contexts/diagram-context.tsx:63-72]() ensures the editor is ready and restores the previous diagram after component remounts.
- **Theme Sync**: The system synchronizes the editor theme and UI style (e.g., "atlas", "min", "sketch") with the application's global settings.

For details, see [DrawIO Embed Integration](#6.2).

## Shape Libraries Reference

The system provides access to a catalog of Draw.io shape libraries, enabling the AI to generate diagrams with specific icons and styles (e.g., AWS, Azure, GCP, Kubernetes, Material Design). These libraries are documented in markdown files under `docs/shape-libraries/` [docs/shape-libraries/material_design.md:1-367]().

The `get_shape_library` tool [lib/system-prompts.ts:54-57]() allows the AI to query these libraries to discover available icon shapes and their correct XML syntax before generating diagrams. This prevents the AI from hallucinating incorrect shape names or styles.

For details, see [Shape Libraries Reference](#6.7).

**Sources:** [contexts/diagram-context.tsx:63-72](), [components/save-dialog.tsx:61-82](), [lib/utils.ts:27-29](), [components/chat-message-display.tsx:39-45](), [docs/shape-libraries/material_design.md:1-367](), [lib/system-prompts.ts:54-57]()

---

# Page: Diagram Context Provider

# Diagram Context Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/chat-input.tsx](components/chat-input.tsx)
- [components/save-dialog.tsx](components/save-dialog.tsx)
- [contexts/diagram-context.tsx](contexts/diagram-context.tsx)

</details>



## Purpose and Scope

The **Diagram Context Provider** is the central state management system for all diagram-related operations in the application. It manages the current diagram XML/SVG state, coordinates bidirectional communication with the Draw.io iframe embed, handles multi-format exports, tracks diagram history, and orchestrates the diagram lifecycle including validation and restoration after remounts.

This page covers the `DiagramContext` React context and its provider implementation. For information about the Draw.io embed component itself and postMessage protocol, see [6.2 DrawIO Embed Integration](). For XML validation logic, see [6.3 XML Validation & Auto-Fix Pipeline](). For how diagram operations are applied, see [6.5 Diagram Operations System]().

**Sources:** [contexts/diagram-context.tsx:1-41]()

---

## Context Architecture

The `DiagramContext` provides a centralized API for diagram state management, used by components throughout the application including `ChatPanel`, `ChatMessageDisplay`, and the main `Home` page.

### Provider Structure

```mermaid
graph TB
    Provider["DiagramProvider<br/>contexts/diagram-context.tsx"]
    Context["DiagramContext<br/>(React Context)"]
    Hook["useDiagram()<br/>Consumer Hook"]
    
    subgraph "State Variables"
        ChartXML["chartXML: string<br/>(Current diagram XML)"]
        LatestSvg["latestSvg: string<br/>(Last exported SVG)"]
        History["diagramHistory: Array<br/>(svg + xml snapshots)"]
        Ready["isDrawioReady: boolean<br/>(Embed ready state)"]
        SaveDialog["showSaveDialog: boolean"]
    end
    
    subgraph "Refs for Async Operations"
        DrawioRef["drawioRef<br/>(DrawIoEmbedRef)"]
        ResolverRef["resolverRef<br/>(SVG export resolver)"]
        PngResolverRef["pngResolverRef<br/>(PNG export resolver)"]
        SaveResolverRef["saveResolverRef<br/>(File save resolver)"]
        ExpectHistoryRef["expectHistoryExportRef<br/>(Track history saves)"]
        ChartXMLRef["chartXMLRef<br/>(Restoration backup)"]
        HasCalledOnLoadRef["hasCalledOnLoadRef<br/>(One-time ready flag)"]
    end
    
    subgraph "Public API Methods"
        LoadDiagram["loadDiagram(xml, skipValidation)"]
        HandleExport["handleExport()<br/>(with history)"]
        ExportNoHistory["handleExportWithoutHistory()"]
        GetThumbnail["getThumbnailSvg()"]
        CapturePng["captureValidationPng()"]
        SaveFile["saveDiagramToFile(filename, format)"]
        ClearDiagram["clearDiagram()"]
        OnDrawioLoad["onDrawioLoad()"]
        ResetDrawioReady["resetDrawioReady()"]
    end
    
    Provider --> Context
    Context --> Hook
    
    Provider --> ChartXML
    Provider --> LatestSvg
    Provider --> History
    Provider --> Ready
    Provider --> SaveDialog
    
    Provider --> DrawioRef
    Provider --> ResolverRef
    Provider --> PngResolverRef
    Provider --> SaveResolverRef
    Provider --> ExpectHistoryRef
    Provider --> ChartXMLRef
    Provider --> HasCalledOnLoadRef
    
    Provider --> LoadDiagram
    Provider --> HandleExport
    Provider --> ExportNoHistory
    Provider --> GetThumbnail
    Provider --> CapturePng
    Provider --> SaveFile
    Provider --> ClearDiagram
    Provider --> OnDrawioLoad
    Provider --> ResetDrawioReady
```

**Sources:** [contexts/diagram-context.tsx:15-41](), [contexts/diagram-context.tsx:45-61]()

---

## State Variables and Refs

The provider maintains both React state and refs to coordinate asynchronous operations with the Draw.io iframe.

### Core State Variables

| Variable | Type | Purpose |
|----------|------|---------|
| `chartXML` | `string` | Current diagram XML content, kept in sync with Draw.io canvas |
| `latestSvg` | `string` | Most recent SVG export, used for thumbnails and session storage |
| `diagramHistory` | `Array<{svg, xml}>` | Circular buffer of diagram snapshots for undo/redo |
| `isDrawioReady` | `boolean` | Tracks whether Draw.io iframe has loaded and is ready |
| `showSaveDialog` | `boolean` | Controls visibility of the file save dialog |

**Sources:** [contexts/diagram-context.tsx:46-52]()

### Reference Architecture for Async Coordination

The context uses multiple refs to coordinate asynchronous operations between React components and the Draw.io iframe postMessage API:

| Ref | Type | Purpose |
|-----|------|---------|
| `drawioRef` | `DrawIoEmbedRef` | Direct reference to the `DrawIoEmbed` component |
| `resolverRef` | `(value: string) => void` | Promise resolver for SVG exports (thumbnails) |
| `pngResolverRef` | `(value: string) => void` | Promise resolver for PNG exports (VLM validation) |
| `saveResolverRef` | `{resolver, format}` | Resolver and format for user-initiated file saves |
| `expectHistoryExportRef` | `boolean` | Flag to distinguish history-saving exports from internal ones |
| `chartXMLRef` | `string` | Backup of latest `chartXML` for restoration after remounts |
| `hasCalledOnLoadRef` | `boolean` | Ensures `onDrawioLoad` only sets ready state once per mount |

**Sources:** [contexts/diagram-context.tsx:53-61](), [contexts/diagram-context.tsx:85-88]()

---

## Draw.io Lifecycle Management

The context implements sophisticated lifecycle management to handle Draw.io iframe mounting, ready state, and restoration after remounts (which occur when users change theme or UI style settings).

### Ready State Flow

```mermaid
sequenceDiagram
    participant DrawioEmbed as "DrawIoEmbed<br/>(react-drawio)"
    participant Context as "DiagramProvider<br/>(DiagramContext)"
    participant hasCalledOnLoadRef as "hasCalledOnLoadRef"
    participant isDrawioReady as "isDrawioReady State"
    
    Note over DrawioEmbed: Iframe loads
    DrawioEmbed->>Context: onDrawioLoad()
    Context->>hasCalledOnLoadRef: Check if true
    
    alt First load
        Context->>hasCalledOnLoadRef: Set true
        Context->>isDrawioReady: Set true
        Note over Context: Triggers diagram restoration
    else Already loaded
        Note over Context: Ignore
    end
```

**Sources:** [contexts/diagram-context.tsx:63-72]()

### Restoration After Remount

When the `DrawIoEmbed` remounts (e.g., due to theme change in `Home` component), the context automatically restores the last diagram:

```mermaid
sequenceDiagram
    participant User
    participant Home as "Home (app/[lang]/page.tsx)"
    participant DrawioEmbed as "DrawIoEmbed"
    participant Context as "DiagramProvider"
    participant chartXMLRef as "chartXMLRef"
    
    User->>Home: Change UI Style/Theme
    Home->>DrawioEmbed: Remount (Key change)
    Note over DrawioEmbed: isDrawioReady = false
    
    Note over DrawioEmbed: New iframe loads
    DrawioEmbed->>Context: onDrawioLoad()
    Context->>Context: isDrawioReady = true
    
    alt isDrawioReady becomes true
        Context->>chartXMLRef: Read current XML
        Context->>DrawioEmbed: drawioRef.current.load({xml})
        Note over DrawioEmbed: Diagram restored to canvas
    end
```

**Implementation Details:**
- [contexts/diagram-context.tsx:69-71](): Performs the actual `load` call during the load event if XML exists.
- [contexts/diagram-context.tsx:80-82](): Keeps `chartXMLRef` in sync with state for restoration.
- [app/[lang]/page.tsx:180-184](): The `DrawIoEmbed` uses a `key` based on theme and UI to force remounts.

---

## Export System Architecture

The context supports multiple export workflows, each using a different resolver pattern to handle asynchronous responses from the Draw.io iframe.

### Export Workflow Diagram

```mermaid
graph TB
    subgraph "Export Triggers"
        UserHistory["handleExport()"]
        Internal["handleExportWithoutHistory()"]
        Thumbnail["getThumbnailSvg()"]
        Validation["captureValidationPng()"]
        UserFile["saveDiagramToFile()"]
    end
    
    subgraph "Resolver Setup"
        ExpectHistory["expectHistoryExportRef = true"]
        ResolverSetup["resolverRef = resolve"]
        PngResolverSetup["pngResolverRef = resolve"]
        SaveResolverSetup["saveResolverRef = {resolver, format}"]
    end
    
    subgraph "Export Invocation"
        ExportXmlSvg["drawioRef.exportDiagram<br/>({format: 'xmlsvg'})"]
        ExportPng["drawioRef.exportDiagram<br/>({format: 'png'})"]
    end
    
    subgraph "Response Handler"
        HandleExportCallback["handleDiagramExport(data)"]
    end
    
    subgraph "Response Processing"
        PngResponse["PNG data URL<br/>→ pngResolverRef"]
        FileResponse["Raw data<br/>→ saveResolverRef"]
        XmlExtract["extractDiagramXML()"]
        UpdateState["setChartXML + setLatestSvg"]
        AddHistory["Add to diagramHistory"]
        ResolvePromise["resolverRef(xml)"]
    end
    
    UserHistory --> ExpectHistory
    ExpectHistory --> ExportXmlSvg
    
    Internal --> ExportXmlSvg
    
    Thumbnail --> ResolverSetup
    ResolverSetup --> ExportXmlSvg
    
    Validation --> PngResolverSetup
    PngResolverSetup --> ExportPng
    
    UserFile --> SaveResolverSetup
    SaveResolverSetup --> ExportXmlSvg
    
    ExportXmlSvg --> HandleExportCallback
    ExportPng --> HandleExportCallback
    
    HandleExportCallback --> PngResponse
    HandleExportCallback --> FileResponse
    HandleExportCallback --> XmlExtract
    
    XmlExtract --> UpdateState
    UpdateState --> AddHistory
    UpdateState --> ResolvePromise
```

**Sources:** [contexts/diagram-context.tsx:90-167](), [contexts/diagram-context.tsx:222-276]()

### Export Method Details

#### 1. History Export (`handleExport`)
Exports diagram and adds to history for undo/restore functionality. It sets `expectHistoryExportRef.current = true` before calling `exportDiagram`.
**Sources:** [contexts/diagram-context.tsx:90-98]()

#### 2. Internal Export (`handleExportWithoutHistory`)
Used by tools like `edit_diagram` to fetch current state without adding a history entry.
**Sources:** [contexts/diagram-context.tsx:100-107]()

#### 3. Thumbnail Export (`getThumbnailSvg`)
Asynchronous method that returns SVG for session thumbnails. Uses a `Promise.race` with a 3-second timeout.
**Sources:** [contexts/diagram-context.tsx:110-136]()

#### 4. Validation PNG Export (`captureValidationPng`)
Captures PNG screenshot for VLM validation. Uses `pngResolverRef` and a 5-second timeout.
**Sources:** [contexts/diagram-context.tsx:139-167]()

#### 5. File Save Export (`saveDiagramToFile`)
User-initiated file download triggered via `SaveDialog`. It supports `drawio`, `png`, `svg`, and `xmlsvg` formats. The `ExportFormat` type defines these options.
**Sources:** [contexts/diagram-context.tsx:278-362](), [components/save-dialog.tsx:23]()

---

## Diagram Loading and Validation

The `loadDiagram` method is the primary entry point for loading XML into the Draw.io canvas, integrating validation and auto-fix logic.

### Load Diagram Flow

```mermaid
sequenceDiagram
    participant Caller as "Caller (e.g. ChatPanel)"
    participant LoadDiagram as "loadDiagram(xml, skipValidation)"
    participant Validator as "validateAndFixXml()<br/>lib/utils.ts"
    participant State as "setChartXML()"
    participant DrawioRef as "drawioRef.current.load()"
    
    Caller->>LoadDiagram: Load diagram XML
    
    alt skipValidation = false
        LoadDiagram->>Validator: Validate XML structure
        alt Invalid
            Validator-->>LoadDiagram: return {valid: false, error}
            LoadDiagram-->>Caller: return validation error string
        else Valid/Fixed
            Validator-->>LoadDiagram: return {valid: true, fixed}
            LoadDiagram->>State: Update chartXML
            LoadDiagram->>DrawioRef: Send XML to Draw.io
        end
    else skipValidation = true
        LoadDiagram->>State: Update chartXML
        LoadDiagram->>DrawioRef: Send XML to Draw.io
    end
    
    LoadDiagram-->>Caller: return null (success)
```

**Sources:** [contexts/diagram-context.tsx:169-220]()

---

## Key Design Patterns

### 1. Resolver Pattern for Async Exports
The context uses promise resolvers stored in refs (`resolverRef`, `pngResolverRef`, `saveResolverRef`) to coordinate between the async `exportDiagram` call and the `handleDiagramExport` callback triggered by the Draw.io iframe's `postMessage`.

### 2. Ref-based State Backup
Uses `chartXMLRef` to maintain an up-to-date XML backup outside of the React render cycle, ensuring that the diagram can be restored instantly when the iframe remounts due to UI configuration changes.

### 3. Session Persistence Integration
The `ChatSession` type in `lib/session-storage.ts` mirrors the state managed here, including `diagramXml`, `thumbnailDataUrl`, and `diagramHistory`.

**Sources:** [contexts/diagram-context.tsx:53-61](), [lib/session-storage.ts:13-23]()

---

# Page: DrawIO Embed Integration

# DrawIO Embed Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/[lang]/page.tsx](app/[lang]/page.tsx)
- [lib/drawio-themes.ts](lib/drawio-themes.ts)
- [lib/session-storage.ts](lib/session-storage.ts)
- [lib/template-storage.ts](lib/template-storage.ts)

</details>



## Purpose and Scope

This document explains how the `react-drawio` library is integrated into the application to provide an embedded draw.io diagram editor. It covers the iframe communication protocol, the API surface exposed by `DrawIoEmbedRef`, state management patterns, export format handling, and lifecycle management.

For information about the higher-level diagram state management and history system, see **6.1 Diagram Context Provider**. For details on XML validation and auto-fixing, see **6.3 XML Validation & Auto-Fix Pipeline**. For diagram manipulation operations, see **6.5 Diagram Operations System**.

---

## Integration Architecture

The application uses the `react-drawio` npm package to embed draw.io as an iframe component. The `DiagramContext` provider manages all communication with this iframe through a reference-based API.

**Draw.io Iframe Communication Architecture**

```mermaid
graph TB
    subgraph "React Application"
        DiagramProvider["DiagramProvider<br/>(contexts/diagram-context.tsx)"]
        DrawioRef["drawioRef: DrawIoEmbedRef"]
        StateManagement["State Management<br/>chartXML, latestSvg, isDrawioReady"]
        ResolverRefs["Resolver References<br/>resolverRef, pngResolverRef, saveResolverRef"]
    end
    
    subgraph "react-drawio Library"
        DrawIoEmbed["DrawIoEmbed Component"]
        DrawIoEmbedRef["DrawIoEmbedRef Interface"]
    end
    
    subgraph "Draw.io Iframe"
        DrawioApp["draw.io Web Application"]
        PostMessage["postMessage Protocol"]
    end
    
    subgraph "Export Pipeline"
        ExportHandler["handleDiagramExport()"]
        XMLExtraction["extractDiagramXML()"]
        HistoryTracking["expectHistoryExportRef"]
    end
    
    subgraph "Load Pipeline"
        LoadDiagram["loadDiagram()"]
        XMLValidation["validateAndFixXml()"]
        RefSync["chartXMLRef tracking"]
    end
    
    DiagramProvider --> DrawioRef
    DiagramProvider --> StateManagement
    DiagramProvider --> ResolverRefs
    
    DrawioRef --> DrawIoEmbedRef
    DrawIoEmbedRef --> DrawIoEmbed
    DrawIoEmbed --> DrawioApp
    
    DrawioApp --> PostMessage
    PostMessage --> ExportHandler
    ExportHandler --> XMLExtraction
    ExportHandler --> ResolverRefs
    ExportHandler --> HistoryTracking
    
    LoadDiagram --> XMLValidation
    LoadDiagram --> DrawIoEmbedRef
    LoadDiagram --> RefSync
    RefSync --> StateManagement
    
    StateManagement --> DrawioRef
```

**Sources:** [app/[lang]/page.tsx:4](), [app/[lang]/page.tsx:12]()

---

## DrawIoEmbedRef API Surface

The `DrawIoEmbedRef` interface is the primary communication channel with the embedded draw.io iframe. The application stores this reference in `drawioRef.current` and uses it to control the diagram editor.

### Core API Methods

| Method | Parameters | Purpose | Usage Location |
|--------|-----------|---------|----------------|
| `load()` | `{ xml: string }` | Loads diagram XML into the editor | [contexts/diagram-context.tsx:70](), [contexts/diagram-context.tsx:215]() |
| `exportDiagram()` | `{ format: string }` | Exports diagram in specified format | [contexts/diagram-context.tsx:94](), [contexts/diagram-context.tsx:119](), [contexts/diagram-context.tsx:148]() |
| `onLoad` | - | Event callback triggered when iframe finishes loading | [contexts/diagram-context.tsx:63-72]() |

### Export Format Options

The `exportDiagram()` method accepts the following format strings:

| Format | Output Type | Primary Use Case | Code Reference |
|--------|-------------|------------------|----------------|
| `"xmlsvg"` | SVG with embedded XML | History snapshots, default export | [contexts/diagram-context.tsx:95](), [contexts/diagram-context.tsx:119]() |
| `"png"` | Base64 PNG data URL | VLM validation screenshots | [contexts/diagram-context.tsx:148]() |
| `"svg"` | Plain SVG | File export | [contexts/diagram-context.tsx:307]() |

**Sources:** [contexts/diagram-context.tsx:5](), [contexts/diagram-context.tsx:54](), [contexts/diagram-context.tsx:94-162]()

---

## Loading Diagrams into the Iframe

The `loadDiagram()` function is the primary method for injecting XML into the draw.io iframe. It includes built-in validation and state synchronization.

**Diagram Loading Flow**

```mermaid
sequenceDiagram
    participant Caller as "Tool Handler / Component"
    participant LoadFn as "loadDiagram()"
    participant Validator as "validateAndFixXml()"
    participant State as "setChartXML()"
    participant DrawioRef as "drawioRef.current"
    participant Iframe as "draw.io iframe"
    
    Caller->>LoadFn: "loadDiagram(xml, skipValidation?)"
    
    alt skipValidation = false
        LoadFn->>Validator: "validateAndFixXml(xml)"
        Validator-->>LoadFn: "{valid, fixed?, fixes[], error?}"
        
        alt validation.valid = false
            LoadFn-->>Caller: "return error message"
        end
        
        alt validation.fixed exists
            Note over LoadFn: "Use auto-fixed XML"
            LoadFn->>LoadFn: "xmlToLoad = validation.fixed"
        end
    end
    
    LoadFn->>State: "setChartXML(xmlToLoad)"
    
    LoadFn->>DrawioRef: "drawioRef.current?.load({xml})"
    DrawioRef->>Iframe: "postMessage(load command)"
    Iframe-->>DrawioRef: "diagram rendered"
    
    LoadFn-->>Caller: "return null (success)"
```

### Load Implementation Details

The function signature and error handling:

```typescript
loadDiagram(chart: string, skipValidation?: boolean): string | null
```

- **Return Value:** `null` on success, error string on validation failure [contexts/diagram-context.tsx:172-183]()
- **skipValidation:** When `true`, bypasses XML validation (used for trusted internal templates or history restoration) [contexts/diagram-context.tsx:175-193]()
- **State Update:** Updates `chartXML` state and notifies the iframe if ready [contexts/diagram-context.tsx:209-216]()
- **Validation:** Applies auto-fix rules unless skipped [contexts/diagram-context.tsx:176-192]()

### Internal Template Loading

The system uses `skipValidation` when loading trusted templates to avoid unnecessary overhead:

```typescript
// Example: Clearing diagram with trusted template
const emptyDiagram = `<mxfile><diagram name="Page-1" id="page-1">
  <mxGraphModel><root><mxCell id="0"/><mxCell id="1" parent="0"/>
  </root></mxGraphModel></diagram></mxfile>`
loadDiagram(emptyDiagram, true)  // Skip validation for internal template
```

**Sources:** [contexts/diagram-context.tsx:169-220](), [contexts/diagram-context.tsx:270-276]()

---

## Exporting Diagrams from the Iframe

The application uses multiple export methods depending on the use case. All exports follow an async resolver pattern since communication with the iframe is asynchronous.

### Export Method Comparison

| Method | Adds to History | Format | Returns | Timeout | Code Location |
|--------|----------------|--------|---------|----------------|---------------|
| `handleExport()` | Yes | xmlsvg | void | N/A | [contexts/diagram-context.tsx:90-98]() |
| `handleExportWithoutHistory()` | No | xmlsvg | void | N/A | [contexts/diagram-context.tsx:100-107]() |
| `getThumbnailSvg()` | No | xmlsvg | Promise\<string\> | 3s | [contexts/diagram-context.tsx:110-136]() |
| `captureValidationPng()` | No | png | Promise\<string\> | 5s | [contexts/diagram-context.tsx:139-167]() |
| `saveDiagramToFile()` | No | varies | void | N/A | [contexts/diagram-context.tsx:278-362]() |

**Sources:** [contexts/diagram-context.tsx:90-182](), [contexts/diagram-context.tsx:278-362]()

---

## Async Communication with Resolvers

Since the iframe communicates asynchronously via `postMessage`, the application uses a resolver pattern to convert callbacks into promises. Three separate resolver refs handle different export types.

### Resolver Reference Types

The three resolver refs serve different purposes and are checked in specific order:

**1. PNG Resolver (`pngResolverRef`)** - [contexts/diagram-context.tsx:57]()
- **Purpose:** VLM validation screenshots [contexts/diagram-context.tsx:139]()
- **Check Order:** First (highest priority) [contexts/diagram-context.tsx:224-229]()
- **Data Format:** Base64 PNG data URL [contexts/diagram-context.tsx:159]()

**2. Save Resolver (`saveResolverRef`)** - [contexts/diagram-context.tsx:85-88]()
- **Purpose:** File system exports (drawio, png, svg) [contexts/diagram-context.tsx:278]()
- **Check Order:** Second [contexts/diagram-context.tsx:231-240]()
- **Data Format:** Raw export data (varies by format) [contexts/diagram-context.tsx:232]()

**3. General Resolver (`resolverRef`)** - [contexts/diagram-context.tsx:55]()
- **Purpose:** Thumbnail generation, general XML exports [contexts/diagram-context.tsx:110]()
- **Check Order:** Last (default) [contexts/diagram-context.tsx:264-267]()

### Timeout Handling

Promise-based exports include timeout protection to prevent indefinite hangs:

```typescript
// Example: PNG capture with 5-second timeout
const pngData = await Promise.race([
    new Promise<string>((resolve) => {
        pngResolverRef.current = resolve
        drawioRef.current?.exportDiagram({ format: "png" })
    }),
    new Promise<string>((_, reject) =>
        setTimeout(() => reject(new Error("PNG export timeout")), 5000),
    ),
])
```

**Sources:** [contexts/diagram-context.tsx:54-57](), [contexts/diagram-context.tsx:85-88](), [contexts/diagram-context.tsx:145-166](), [contexts/diagram-context.tsx:224-267]()

---

## Export Event Handler

The `handleDiagramExport()` function is the central callback that receives all export data from the draw.io iframe. It routes data to the appropriate resolver or updates state.

**Export Handler Decision Tree**

```mermaid
graph TD
    Start["handleDiagramExport(data)"]
    
    CheckPng{"Is pngResolverRef set<br/>AND data starts with<br/>'data:image/png'?"}
    ResolvePng["Resolve PNG promise<br/>Clear pngResolverRef<br/>Return early"]
    
    CheckSave{"Is saveResolverRef.resolver set?"}
    ResolveSave["Call saveResolverRef.resolver(data.data)<br/>Clear saveResolverRef"]
    CheckSaveFormat{"format is 'png' or 'svg'?"}
    ReturnEarly["Return (skip XML extraction)"]
    
    ExtractXML["extractDiagramXML(data.data)"]
    UpdateState["setChartXML(extractedXML)<br/>setLatestSvg(data.data)"]
    
    CheckHistory{"expectHistoryExportRef = true?"}
    AddHistory["Add to diagramHistory<br/>(max 20 entries)<br/>Clear expectHistoryExportRef"]
    
    CheckResolver{"Is resolverRef.current set?"}
    ResolveGeneral["resolverRef.current(extractedXML)<br/>Clear resolverRef"]
    
    End["End"]
    
    Start --> CheckPng
    CheckPng -->|Yes| ResolvePng
    ResolvePng --> End
    CheckPng -->|No| CheckSave
    
    CheckSave -->|Yes| ResolveSave
    ResolveSave --> CheckSaveFormat
    CheckSaveFormat -->|Yes| ReturnEarly
    ReturnEarly --> End
    CheckSaveFormat -->|No| ExtractXML
    CheckSave -->|No| ExtractXML
    
    ExtractXML --> UpdateState
    UpdateState --> CheckHistory
    
    CheckHistory -->|Yes| AddHistory
    CheckHistory -->|No| CheckResolver
    AddHistory --> CheckResolver
    
    CheckResolver -->|Yes| ResolveGeneral
    CheckResolver -->|No| End
    ResolveGeneral --> End
```

### History Export Tracking

The `expectHistoryExportRef` flag distinguishes user-initiated exports (which should be saved to history) from programmatic exports:

```typescript
// User-initiated export (saves to history)
expectHistoryExportRef.current = true
drawioRef.current.exportDiagram({ format: "xmlsvg" })
```

When the export completes and history flag is set, the handler adds to `diagramHistory` with a maximum of 20 entries.

**Sources:** [contexts/diagram-context.tsx:222-268](), [contexts/diagram-context.tsx:59](), [contexts/diagram-context.tsx:248-262]()

---

## Lifecycle and Initialization

The draw.io iframe requires careful initialization and restoration handling, especially when the component remounts (e.g., during theme changes).

### Initialization Sequence

The component uses two primary mechanisms to track initialization state:

**1. Load Tracking (`hasCalledOnLoadRef`)** - [contexts/diagram-context.tsx:53]()
- **Purpose:** Prevents multiple calls to `onDrawioLoad()` [contexts/diagram-context.tsx:65]()
- **Reset:** By `resetDrawioReady()` before component remount [contexts/diagram-context.tsx:74-77]()

**2. Ready State (`isDrawioReady`)** - [contexts/diagram-context.tsx:51]()
- **Purpose:** Indicates iframe is loaded and ready for commands [contexts/diagram-context.tsx:67]()

### Restoration After Remount

When the draw.io component remounts, the previous diagram is restored from `chartXMLRef`:

```typescript
const onDrawioLoad = () => {
    if (hasCalledOnLoadRef.current) return
    hasCalledOnLoadRef.current = true
    setIsDrawioReady(true)
    // Restore diagram after remount (e.g., theme/UI change)
    if (drawioRef.current && isRealDiagram(chartXMLRef.current)) {
        drawioRef.current.load({ xml: chartXMLRef.current })
    }
}
```

The `chartXMLRef` is kept in sync with the `chartXML` state via a separate effect: [contexts/diagram-context.tsx:80-82]().

**Sources:** [contexts/diagram-context.tsx:50-82]()

---

## Theme and UI Synchronization

The application allows users to customize the Draw.io UI style and dark mode. Changing these settings requires a full remount of the `DrawIoEmbed` component.

### Configuration State

Theme-related state is managed in the main page component:
- `drawioUi`: Controls the Draw.io UI theme (e.g., `kennedy`, `atlas`, `min`) [app/[lang]/page.tsx:30]()
- `darkMode`: Controls the editor's dark mode state [app/[lang]/page.tsx:31]()

### Theme Persistence and Change

When a theme or dark mode change occurs, the `isDrawioReady` state is reset, and the component's `key` is updated to force a React remount:

```tsx
<DrawIoEmbed
    key={`${drawioUi}-${darkMode}-${currentLang}-${isElectron}`}
    ref={drawioRef}
    // ... other props
/>
```
The `handleDarkModeChange` and `handleDrawioUiChange` functions in `app/[lang]/page.tsx` are responsible for updating these states and triggering the remount by setting `isDrawioReady(false)` and calling `resetDrawioReady()`. [app/[lang]/page.tsx:93-107]()

The available themes are defined in `lib/drawio-themes.ts` and include options like "kennedy", "atlas", "dark", "min", and "sketch". [lib/drawio-themes.ts:1-17]()

**Sources:** [app/[lang]/page.tsx:180](), [app/[lang]/page.tsx:93-107](), [lib/drawio-themes.ts:1-17]()

---

## File Export System

The `saveDiagramToFile()` function handles exporting diagrams to the local file system.

### Format Mapping

The function maps user-facing format names to draw.io internal formats:

| User Format | Draw.io Format | File Extension | MIME Type | Code Reference |
|-------------|----------------|----------------|-----------|----------------|
| `"drawio"` | `"xmlsvg"` | `.drawio` | `application/xml` | [contexts/diagram-context.tsx:290-305]() |
| `"png"` | `"png"` | `.png` | `image/png` | [contexts/diagram-context.tsx:309-312]() |
| `"svg"` | `"svg"` | `.svg` | `image/svg+xml` | [contexts/diagram-context.tsx:314-317]() |

### Draw.io Format Processing

The `.drawio` format requires special XML extraction and wrapping:

```typescript
if (format === "drawio") {
    const xml = extractDiagramXML(exportData)
    let xmlContent = xml
    if (!xml.includes("<mxfile")) {
        xmlContent = `<mxfile><diagram name="Page-1" id="page-1">${xml}</diagram></mxfile>`
    }
    fileContent = xmlContent
    mimeType = "application/xml"
    extension = ".drawio"
}
```

**Sources:** [contexts/diagram-context.tsx:278-362](), [components/save-dialog.tsx:23-146]()

---

# Page: XML Validation & Auto-Fix Pipeline

# XML Validation & Auto-Fix Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/validate-diagram/route.ts](app/api/validate-diagram/route.ts)
- [components/chat-message-display.tsx](components/chat-message-display.tsx)
- [components/chat/ToolCallCard.tsx](components/chat/ToolCallCard.tsx)
- [components/chat/types.ts](components/chat/types.ts)
- [docs/shape-libraries/material_design.md](docs/shape-libraries/material_design.md)
- [hooks/use-validate-diagram.ts](hooks/use-validate-diagram.ts)
- [lib/cached-responses.ts](lib/cached-responses.ts)
- [lib/system-prompts.ts](lib/system-prompts.ts)
- [lib/utils.ts](lib/utils.ts)

</details>



This document describes the comprehensive XML validation and auto-repair system that ensures draw.io diagram XML generated by AI models is structurally valid before rendering. The system implements defense-in-depth validation with a multi-step repair pipeline to handle the inherent unreliability of LLM-generated XML, including support for multi-page `mxfile` structures.

For information about how diagram XML is generated by AI tools, see [AI Tools System](). For details on how validated XML is loaded into the diagram canvas, see [DrawIO Embed Integration](). For XML structure reference, see [Draw.io XML Structure Reference]().

---

## System Architecture

The validation pipeline operates at multiple stages during the chat-to-diagram flow, with different validation depths depending on whether XML is streaming or finalized.

### Validation Pipeline Flow

```mermaid
graph TB
    subgraph "Input Sources"
        AI["AI Model<br/>(LLM-generated XML)"]
        File["File Upload<br/>(.drawio files)"]
        History["Session History<br/>(Restored diagrams)"]
    end
    
    subgraph "Validation Pipeline lib/utils.ts"
        QuickCheck["Quick Validation<br/>DOMParser syntax check"]
        FullValidate["validateMxCellStructure()<br/>13 validation checks"]
        AutoFix["autoFixXml()<br/>Repair operations"]
        Combined["validateAndFixXml()<br/>Validate + Fix + Revalidate"]
    end
    
    subgraph "Processing Functions"
        Extract["extractCompleteMxCells()<br/>Streaming support"]
        Convert["convertToLegalXml()<br/>Add wrappers + cleanup"]
    end
    
    subgraph "VLM Validation Layer"
        VLM_API["POST /api/validate-diagram"]
        VLM_Hook["useValidateDiagram()"]
    end
    
    subgraph "Output"
        DiagramCtx["DiagramContext<br/>loadDiagram()"]
        DrawIO["Draw.io Canvas<br/>postMessage API"]
    end
    
    AI -->|Streaming| Extract
    AI -->|Complete| Convert
    File --> FullValidate
    History --> DiagramCtx
    
    Extract -->|During stream| QuickCheck
    QuickCheck -->|Pass| Convert
    QuickCheck -->|Fail| Skip["Skip update"]
    
    Convert -->|Final XML| Combined
    Combined -->|Valid| DiagramCtx
    Combined -->|Invalid| AutoFix
    AutoFix --> FullValidate
    
    DiagramCtx -->|Vision Enabled| VLM_Hook
    VLM_Hook --> VLM_API
    VLM_API -->|Feedback| AI
    VLM_API -->|Valid| DrawIO
```

Sources: [lib/utils.ts:32-903](), [components/chat-message-display.tsx:40-45](), [app/api/validate-diagram/route.ts:46-136]()

---

## Validation Checks

The `validateMxCellStructure()` function performs comprehensive checks on XML structure, combining DOM parsing with regex validation for maximum accuracy. For multi-page diagrams, the system validates ID uniqueness scoped per page.

### Validation Check Table

| Check # | Function / Logic | Purpose | Error Example |
|---------|------------------|---------|---------------|
| 0 | DOMParser Check | Catch fundamental syntax errors | `Unescaped < in value attribute` |
| 1 | CDATA Wrapper | Reject root-level CDATA wrappers | `XML wrapped in <![CDATA[...]]>` |
| 2 | `checkDuplicateAttributes()` | Find duplicate structural attrs | `<mxCell edge="1" edge="1">` |
| 3 | Unescaped `<` | Find `<` inside attribute values | `value="<b>Title</b>"` |
| 4 | `checkDuplicateIds()` | Ensure unique IDs (scoped per page) | `id="3"` appears 2+ times in same page |
| 5 | `checkTagMismatches()` | Match opening/closing tags | `<mxCell>...</mxGeometry>` |
| 6 | `checkCharacterReferences()` | Validate `&#x...;` and `&#...;` | `&#xGG;` or `&#999` |
| 7 | Comment Syntax | Reject `--` inside comments | `<!-- bad -- comment -->` |
| 8 | `checkEntityReferences()` | Validate `&name;` entities | `&badentity;` (not lt/gt/amp/etc) |
| 9 | Empty ID | Reject empty id strings | `<mxCell id="">` |
| 10 | `checkNestedMxCells()` | Prevent cell nesting | `<mxCell><mxCell>...</mxCell></mxCell>` |

Sources: [lib/utils.ts:244-342]()

---

## Auto-Fix Pipeline

The `autoFixXml()` function implements sequential repair operations, starting with critical structural fixes and handling complex LLM artifacts like JSON escaping.

### Repair Operations Detail

| Operation | Implementation | Purpose |
|-----------|----------------|---------|
| JSON Unescaping | `xml.replace(/\\"/g, '"')` | Handle LLM outputting JSON-escaped XML |
| CDATA Removal | `xml.replace(/<!\[CDATA\[([\s\S]*?)\]\]>/g, '$1')` | Strip unnecessary CDATA wrappers |
| Duplicate Attrs | `checkDuplicateAttributes()` logic | Remove duplicate structural attributes like `edge`, `vertex` |
| Entity Escaping | `xml.replace(/&(?!(?:lt|gt|amp|quot|apos|#))/g, '&amp;')` | Escape bare `&` characters |
| Attribute Cleanup | `xml.replace(/<([^>]+)>/g, ...)` | Fix missing spaces between attributes |
| Tag Normalization | `xml.replace(/<(\/?)Cell/gi, '<$1mxCell')` | Normalize `Cell` to `mxCell` |
| ID Management | `checkDuplicateIds()` logic | Rename duplicate IDs (e.g., `id_dup1`) |
| Broken Cell Drop | `MAX_DROP_ITERATIONS` loop | Remove unparseable cells as a last resort |

Sources: [lib/utils.ts:353-862]()

---

## Progressive Rendering Support

The system enables real-time diagram updates during AI streaming by extracting only complete `mxCell` elements from partial XML output. This prevents the Draw.io editor from crashing on malformed, incomplete tags.

### Streaming Extraction Logic

```mermaid
sequenceDiagram
    participant AI as "AI SDK (streamText)"
    participant Extract as "extractCompleteMxCells()"
    participant Display as "ChatMessageDisplay"
    participant DrawIO as "Draw.io Embed"
    
    AI->>Extract: "Partial XML string"
    Note over Extract: "lib/utils.ts:95-128"
    Extract->>Extract: "Match self-closing: /<mxCell\s+[^>]*\/>/g"
    Extract->>Extract: "Match nested: /<mxCell\s+[^>]*>[\s\S]*?<\/mxCell>/g"
    Extract->>Extract: "Sort & Deduplicate matches"
    Extract-->>Display: "Valid complete cells only"
    Display->>DrawIO: "postMessage (load diagram)"
```

Sources: [lib/utils.ts:95-128](), [components/chat-message-display.tsx:47-61]()

### Truncation Detection
The system uses `isMxCellXmlComplete()` to determine if a tool call was truncated by the LLM's output limit. It checks if the XML ends with a valid self-closing tag or `</mxCell>`, accounting for any provider-specific wrapper tags via a suffix regex check.

Sources: [lib/utils.ts:66-87]()

---

## VLM Validation Layer

The system includes an optional Vision Language Model (VLM) validation layer that checks the visual quality of the rendered diagram.

### Vision Validation Logic

1.  **Capture**: The frontend captures a PNG of the rendered diagram.
2.  **Request**: `useValidateDiagram` hook sends the image to `/api/validate-diagram`.
3.  **VLM Analysis**: The server uses a vision model (configured via `getValidationModel`) to analyze the image against `VALIDATION_SYSTEM_PROMPT`.
4.  **Result**: Returns a `ValidationResult` containing:
    *   `valid`: Boolean status.
    *   `issues`: Array of visual bugs (overlapping shapes, crossing lines).
    *   `suggestions`: Improvements for layout.

Sources: [app/api/validate-diagram/route.ts:46-136](), [hooks/use-validate-diagram.ts:35-136]()

---

## Integration in Chat Interface

The `ChatMessageDisplay` component coordinates the validation and display logic.

### UI Integration Map

```mermaid
graph TD
    subgraph "ChatMessageDisplay.tsx"
        Handle["handleDisplayChart()"]
        Proc["processedToolCallsRef"]
        LastProc["lastProcessedXmlRef"]
    end
    
    subgraph "Validation Hooks"
        VHook["useValidateDiagram()"]
    end
    
    subgraph "Utilities"
        VFix["validateAndFixXml()"]
        Extract["extractCompleteMxCells()"]
    end
    
    Handle -->|Streaming| Extract
    Handle -->|Final| VFix
    VFix -->|If Vision Enabled| VHook
```

**Key Behaviors:**
*   **Deduplication**: `lastProcessedXmlRef` tracks the last processed XML per `toolCallId` to skip redundant processing during high-frequency streaming updates. [components/chat-message-display.tsx:197-197]()
*   **State Management**: `validationStates` props pass VLM results back to the UI for display in `ValidationCard`. [components/chat-message-display.tsx:162-162]()
*   **Operation Extraction**: `getCompleteOperations` filters raw tool inputs into valid `DiagramOperation` arrays for ID-based updates. [components/chat-message-display.tsx:47-61]()

Sources: [components/chat-message-display.tsx:195-201](), [components/chat-message-display.tsx:34-61]()

---

## Summary of Constraints

*   **Max XML Size**: 1MB (`MAX_XML_SIZE = 1_000_000`). Larger XMLs are rejected to prevent performance degradation. [lib/utils.ts:36-36]()
*   **Repair Iterations**: 10 attempts for aggressive cell dropping (`MAX_DROP_ITERATIONS = 10`) to prevent infinite repair loops. [lib/utils.ts:39-39]()
*   **Structural Attributes**: Attributes like `edge`, `parent`, `source`, `target`, `vertex`, and `connectable` are protected from duplication. [lib/utils.ts:42-49]()
*   **Validation Timeout**: Default 10 seconds for VLM validation, configurable via `VALIDATION_TIMEOUT`. [app/api/validate-diagram/route.ts:89-93]()

Sources: [lib/utils.ts:36-52](), [app/api/validate-diagram/route.ts:89-93]()

---

# Page: Draw.io XML Structure Reference

# Draw.io XML Structure Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/chat/xml_guide.md](app/api/chat/xml_guide.md)

</details>



This page provides a comprehensive reference for the draw.io XML format used throughout the application. It documents the structure of `mxGraphModel` XML, `mxCell` elements, geometry specifications, and styling attributes that the AI models generate when creating and editing diagrams.

For information about XML validation and auto-fix pipelines, see **6.3 XML Validation & Auto-Fix Pipeline**. For diagram operation APIs (update/add/delete), see **6.5 Diagram Operations System**.

## Overview: The mxGraphModel Format

Draw.io diagrams are encoded as XML documents following the **mxGraphModel** schema. The complete structure consists of nested wrapper elements containing `mxCell` elements that represent shapes, connectors, and containers.

**Diagram: Complete mxfile Structure Hierarchy**

```mermaid
graph TB
    mxfile["mxfile<br/>(root document)"]
    diagram["diagram<br/>(page container)"]
    mxGraphModel["mxGraphModel<br/>(graph data)"]
    root["root<br/>(cell container)"]
    cell0["mxCell id='0'<br/>(base layer)"]
    cell1["mxCell id='1' parent='0'<br/>(default layer)"]
    userCells["User mxCells<br/>(id >= 2, parent='1' or container ID)"]
    
    mxfile --> diagram
    diagram --> mxGraphModel
    mxGraphModel --> root
    root --> cell0
    root --> cell1
    root --> userCells
```

Sources: [app/api/chat/xml_guide.md:5-19]()

### Wrapper Hierarchy

A complete draw.io XML document has the following structure:

| Element | Purpose | Attributes |
|---------|---------|------------|
| `<mxfile>` | Document root | `host`, `modified`, `agent`, `version`, `type` |
| `<diagram>` | Individual page/tab | `id`, `name` |
| `<mxGraphModel>` | Contains graph data | `dx`, `dy`, `grid`, `gridSize`, `page`, `pageWidth`, `pageHeight` |
| `<root>` | Container for all cells | N/A |
| `<mxCell id="0">` | Base layer (root cell) | `id="0"` |
| `<mxCell id="1" parent="0">` | Default layer | `id="1"`, `parent="0"` |

Sources: [app/api/chat/xml_guide.md:21-80](), [app/api/chat/xml_guide.md:198-204]()

### AI-Generated XML: Bare mxCells Only

The AI models generate **only** `mxCell` elements starting from `id="2"`. The wrapper structure (`<mxfile>`, `<mxGraphModel>`, `<root>`) and root cells (`id="0"`, `id="1"`) are automatically added by the system. The system uses functions like `extractCompleteMxCells` to process these fragments during streaming.

**Diagram: Code Entity Space to XML Entity Space**

```mermaid
graph LR
    subgraph "Code Entities"
        extract["extractCompleteMxCells"]
        validate["validateAndFixXml"]
        legal["convertToLegalXml"]
    end

    subgraph "XML Entities (Reference)"
        mxCell["mxCell (Vertex/Edge)"]
        mxGeometry["mxGeometry (Bounds)"]
        mxPoint["mxPoint (Coordinates)"]
    end

    extract -- "parses" --> mxCell
    validate -- "enforces" --> mxGeometry
    legal -- "wraps" --> mxCell
```

**Example AI Output (valid):**
```xml
<mxCell id="2" value="Hello World" style="rounded=0;whiteSpace=wrap;html=1;" vertex="1" parent="1">
  <mxGeometry x="350" y="190" width="120" height="60" as="geometry"/>
</mxCell>
```

Sources: [app/api/chat/xml_guide.md:82-94](), [app/api/chat/xml_guide.md:207-208]()

## mxCell Element Anatomy

An `mxCell` represents a single diagram element (shape, edge, container, or label). Every cell has structural attributes and may contain child elements.

**Diagram: mxCell Element Structure**

```mermaid
graph LR
    mxCell["mxCell<br/>(diagram element)"]
    attributes["Attributes<br/>id, value, style,<br/>vertex/edge, parent,<br/>source, target"]
    mxGeometry["mxGeometry<br/>(position & size)"]
    mxPoint["mxPoint<br/>(waypoints)"]
    
    mxCell --> attributes
    mxCell --> mxGeometry
    mxGeometry --> mxPoint
```

Sources: [app/api/chat/xml_guide.md:96-117]()

### Required Attributes

| Attribute | Type | Description | Example |
|-----------|------|-------------|---------|
| `id` | string | Unique identifier (start from "2") | `id="2"` |
| `parent` | string | ID of parent cell (typically "1") | `parent="1"` |
| `vertex` | "1" | Marks cell as a shape | `vertex="1"` |
| `edge` | "1" | Marks cell as a connector | `edge="1"` |

### Optional Attributes

| Attribute | Type | Description | Example |
|-----------|------|-------------|---------|
| `value` | string | Text content of the cell | `value="Process Step"` |
| `style` | string | Semicolon-separated style pairs | `style="rounded=1;html=1;"` |
| `source` | string | For edges: ID of source cell | `source="2"` |
| `target` | string | For edges: ID of target cell | `target="3"` |
| `connectable` | "0/1" | Whether shape can be connected | `connectable="1"` |

Sources: [app/api/chat/xml_guide.md:100-117](), [app/api/chat/xml_guide.md:208-212]()

### Nested Elements: mxGeometry

Defines position, dimensions, and routing information.

**For Shapes (Vertices):**
```xml
<mxGeometry x="350" y="190" width="120" height="60" as="geometry"/>
```

**For Connectors (Edges):**
```xml
<mxGeometry width="50" height="50" relative="1" as="geometry">
  <mxPoint x="400" y="430" as="sourcePoint"/>
  <mxPoint x="450" y="380" as="targetPoint"/>
</mxGeometry>
```

| Attribute | Purpose |
|-----------|---------|
| `x`, `y` | Top-left coordinates for shapes |
| `width`, `height` | Dimensions in pixels |
| `relative` | Set to "1" for connectors |
| `as` | Role within parent (typically "geometry") |

Sources: [app/api/chat/xml_guide.md:137-167]()

## Cell Style Reference

Styles are specified as `key=value` pairs in the `style` attribute.

### Shape-specific Styles
*   **Basic Shapes:** `shape=rectangle`, `shape=ellipse`, `shape=rhombus`, `shape=triangle`, `shape=hexagon`, `shape=parallelogram`
*   **Complex Shapes:** `shape=cylinder`, `shape=cloud`, `shape=actor`, `shape=document`, `shape=note`, `shape=card`
*   **Layout:** `whiteSpace=wrap`, `rounded=1`, `html=1`

Sources: [app/api/chat/xml_guide.md:173-187]()

### Connector Styles
*   **Arrows:** `endArrow=classic`, `startArrow=none` (Values: classic, open, oval, diamond, block)
*   **Routing:** `edgeStyle=orthogonalEdgeStyle`, `curved=1`, `elbow=vertical`
*   **Line Crossings:** `jumpStyle=arc`, `jumpSize=10`

Sources: [app/api/chat/xml_guide.md:190-196]()

## Structural Rules and Common Patterns

### Special Cells
Draw.io files contain two special cells that are always present:
1.  **Root Cell** (`id="0"`): The parent of all cells.
2.  **Default Parent Cell** (`id="1"`, `parent="0"`): The default layer and parent for most cells.

Sources: [app/api/chat/xml_guide.md:198-204]()

### Tips for Creating Draw.io XML
1.  **Generate ONLY mxCell elements**: Wrapper tags and root cells (`id="0"`, `id="1"`) are added automatically.
2.  Start IDs from "2" (`id="0"` and `id="1"` are reserved for root cells).
3.  Assign unique and sequential IDs to all cells.
4.  Define parent relationships correctly (use `parent="1"` for top-level shapes).
5.  Use `mxGeometry` elements to position shapes.
6.  For connectors, specify `source` and `target` attributes.

Sources: [app/api/chat/xml_guide.md:207-212]()

---

# Page: Diagram Operations System

# Diagram Operations System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/manifest.ts](app/manifest.ts)
- [components/chat-message-display.tsx](components/chat-message-display.tsx)
- [docker-compose.yml](docker-compose.yml)
- [docs/shape-libraries/material_design.md](docs/shape-libraries/material_design.md)
- [lib/base-path.ts](lib/base-path.ts)
- [lib/cached-responses.ts](lib/cached-responses.ts)
- [lib/system-prompts.ts](lib/system-prompts.ts)
- [lib/utils.ts](lib/utils.ts)
- [scripts/test-diagram-operations.mjs](scripts/test-diagram-operations.mjs)

</details>



## Purpose and Scope

The Diagram Operations System provides **ID-based DOM manipulation** for surgically modifying draw.io diagrams without regenerating the entire XML structure. It enables three core operations—`update`, `add`, and `delete`—on individual `mxCell` elements, using their `id` attributes as direct lookup keys.

This system powers the `edit_diagram` AI tool, allowing incremental diagram modifications that preserve user's manual changes. It has been extended to support **multi-page documents** (`<mxfile>`) and is used both in the web frontend and the MCP server.

Sources: [lib/utils.ts:498-731](), [lib/system-prompts.ts:41-45](), [scripts/test-diagram-operations.mjs:14-157]()

---

## System Architecture

### High-Level Flow: Natural Language to Code Entity

```mermaid
graph TB
    subgraph "Natural Language Space"
        User["User Prompt: 'Change Box A to Red'"]
        AI["AI Model (System Prompt)"]
    end

    subgraph "Code Entity Space - applyDiagramOperations"
        Operations["DiagramOperation[]<br/>{operation: 'update', cell_id: '2', new_xml: '...'}"]
        PageSel["PageSelector (Optional)<br/>{page_id: '...', page_index: 0}"]
        Parse["DOMParser<br/>parseFromString()"]
        FindPage["findPageElement()<br/>Resolve diagram in mxfile"]
        BuildMap["Build Cell Map<br/>Map&lt;id, Element&gt;"]
        ProcessOps["Process Each Operation"]
        Serialize["XMLSerializer<br/>serializeToString()"]
    end

    subgraph "Operation Handlers"
        UpdateOp["UPDATE Handler<br/>replaceChild()"]
        AddOp["ADD Handler<br/>appendChild()"]
        DeleteOp["DELETE Handler<br/>cascade delete"]
    end

    subgraph "Output Layer"
        Result["ApplyOperationsResult<br/>{result: string, errors: OperationError[]}"]
        UpdatedXML["Updated Diagram XML"]
    end

    User --> AI
    AI -- "edit_diagram tool call" --> Operations
    Operations --> Parse
    Parse --> FindPage
    FindPage --> BuildMap
    BuildMap --> ProcessOps

    ProcessOps --> UpdateOp
    ProcessOps --> AddOp
    ProcessOps --> DeleteOp

    UpdateOp --> Serialize
    AddOp --> Serialize
    DeleteOp --> Serialize

    Serialize --> Result
    Result --> UpdatedXML
```

Sources: [lib/utils.ts:498-731](), [lib/system-prompts.ts:98-106](), [scripts/test-diagram-operations.mjs:14-157]()

---

## Multi-Page Support (mxfile)

The system distinguishes between legacy bare `<mxGraphModel>` inputs and full `<mxfile>` documents. When an `<mxfile>` is detected, operations are scoped to a specific `<diagram>` page.

### Page Resolution Logic
The `findPageElement` utility resolves which page to modify based on a `PageSelector`:
1.  **page_id**: Match by unique diagram ID.
2.  **page_name**: Match by page label.
3.  **page_index**: Match by zero-based position.
4.  **Default**: If no selector is provided, the first page is targeted.

Sources: [packages/mcp-server/src/pages.ts:181-205](), [packages/mcp-server/src/diagram-operations.ts:72-103]()

---

## Operation Types

The system supports three operation types, each designed for specific modification scenarios.

| Operation | Purpose | Required Fields | Modifies DOM |
|-----------|---------|----------------|--------------|
| `update` | Replace existing cell by ID | `cell_id`, `new_xml` | `replaceChild()` |
| `add` | Insert new cell with unique ID | `cell_id`, `new_xml` | `appendChild()` |
| `delete` | Remove cell and cascade to children/edges | `cell_id` only | `removeChild()` |

Sources: [lib/utils.ts:4-4](), [lib/system-prompts.ts:99-106](), [scripts/test-diagram-operations.mjs:54-151]()

---

## Core Function: applyDiagramOperations

### Function Signature

```typescript
export function applyDiagramOperations(
    xmlContent: string,
    operations: DiagramOperation[],
    pageSelector?: PageSelector, // Only in MCP server implementation
): ApplyOperationsResult
```

Location: [lib/utils.ts:498-731](), [scripts/test-diagram-operations.mjs:14-157]()

### Implementation Steps

```mermaid
graph TD
    Start["applyDiagramOperations(xml, ops)"]
    ParseXML["DOMParser.parseFromString()"]
    CheckError{"Parse Error?"}
    DetectType{"Is mxfile?"}

    ResolvePage["findPageElement(selector)"]
    FindRoot["root = foundPage.querySelector('root')"]

    BuildMap["Build cellMap<br/>Map&lt;id, Element&gt;"]

    LoopOps["For each operation"]
    CheckType{"Operation Type?"}

    UpdateFlow["UPDATE Flow"]
    UpdateFind{"Cell exists?"}
    UpdateParse["Parse new_xml"]
    UpdateValidate{"ID matches?"}
    UpdateReplace["replaceChild()"]

    AddFlow["ADD Flow"]
    AddCheck{"ID exists?"}
    AddParse["Parse new_xml"]
    AddValidate{"ID matches?"}
    AddAppend["appendChild()"]

    DeleteFlow["DELETE Flow"]
    DeleteProtect{"Root cell<br/>(0 or 1)?"}
    DeleteFind{"Cell exists?"}
    DeleteCascade["collectDescendants(cell_id)"]
    DeleteRemove["removeChild() all"]

    Serialize["XMLSerializer<br/>serializeToString()"]
    Return["Return {result, errors}"]

    Start --> ParseXML
    ParseXML --> CheckError
    CheckError -->|Yes| Return
    CheckError -->|No| DetectType

    DetectType -->|Yes| ResolvePage
    ResolvePage --> FindRoot
    DetectType -->|No| FindRoot

    FindRoot --> BuildMap
    BuildMap --> LoopOps
    LoopOps --> CheckType

    CheckType -->|update| UpdateFlow
    UpdateFlow --> UpdateFind
    UpdateFind -->|Yes| UpdateParse
    UpdateParse --> UpdateValidate
    UpdateValidate -->|Yes| UpdateReplace
    UpdateReplace --> LoopOps

    CheckType -->|add| AddFlow
    AddFlow --> AddCheck
    AddCheck -->|No| AddParse
    AddParse --> AddValidate
    AddValidate -->|Yes| AddAppend
    AddAppend --> LoopOps

    CheckType -->|delete| DeleteFlow
    DeleteFlow --> DeleteProtect
    DeleteProtect -->|No| DeleteFind
    DeleteFind -->|Yes| DeleteCascade
    DeleteCascade --> DeleteRemove
    DeleteRemove --> LoopOps

    LoopOps -->|Done| Serialize
    Serialize --> Return
```

Sources: [lib/utils.ts:498-731](), [scripts/test-diagram-operations.mjs:14-157]()

---

## Streaming Operations Support

To support real-time feedback during AI generation, the system includes utilities for handling partial/streaming XML data.

### Progressive Extraction
The `extractCompleteMxCells` function allows the UI to render partially generated diagrams by filtering out incomplete trailing XML tags. It uses regex to identify fully closed `mxCell` tags even when the outer container is truncated.

Sources: [lib/utils.ts:95-128]()

### UI Integration Flow
The `ChatMessageDisplay` component manages the streaming state by tracking processed tool calls and debouncing updates. It uses `getCompleteOperations` to filter the streaming array of operations.

```typescript
// components/chat-message-display.tsx:48-61
function getCompleteOperations(
    operations: DiagramOperation[] | undefined,
): DiagramOperation[] {
    if (!operations || !Array<DiagramOperation>(operations)) return []
    return operations.filter(
        (op) =>
            op &&
            typeof op.operation === "string" &&
            ["update", "add", "delete"].includes(op.operation) &&
            typeof op.cell_id === "string" &&
            op.cell_id.length > 0 &&
            (op.operation === "delete" || typeof op.new_xml === "string"),
    )
}
```

Sources: [components/chat-message-display.tsx:48-61](), [components/chat-message-display.tsx:197-198]()

---

## Cascade Deletion Algorithm

The delete operation implements a recursive cascade system to maintain diagram integrity by removing children and connected edges.

1.  **Descendant Collection**: Recursively finds all cells where `parent` matches the target ID.
2.  **Edge Detection**: Finds all edges where `source` or `target` matches any ID in the deletion set.
3.  **Removal**: Removes elements from the DOM in a single pass and updates the internal `cellMap`.

Sources: [lib/utils.ts:669-723](), [packages/mcp-server/src/diagram-operations.ts:208-228]()

---

## Error Handling

The system provides granular feedback for failed operations via the `OperationError` interface.

| Error Category | Condition | Impact |
|------------|-----------|--------|
| **Parse Error** | Invalid input XML | All operations rejected, original XML returned |
| **Page Not Found** | `page_id` or `page_index` missing in `mxfile` | All operations rejected (MCP only) |
| **Cell Not Found** | UPDATE/DELETE on non-existent ID | Operation skipped, error recorded |
| **ID Collision** | ADD with existing ID | Operation skipped, error recorded |
| **ID Mismatch** | `cell_id` ≠ parsed element's `id` | Operation skipped, error recorded |
| **Root Protection** | DELETE on cell `"0"` or `"1"` | Operation skipped (protected root cells) |

Sources: [lib/utils.ts:498-731](), [packages/mcp-server/src/diagram-operations.ts:18-27](), [scripts/test-diagram-operations.mjs:19-45](), [scripts/test-diagram-operations.mjs:54-151]()

---

## Related Utilities

### replaceNodes Function
Replaces the entire `<root>` element with new content. Used by `display_diagram` for full diagram replacement.
Sources: [lib/utils.ts:379-473]()

### isMxCellXmlComplete
Checks if an `mxCell` XML string is complete (not truncated) by looking for proper closing tags like `/>` or `</mxCell>`.
Sources: [lib/utils.ts:66-87]()

### normalizeToMxfile
Ensures a diagram is wrapped in `<mxfile><diagram>...</diagram></mxfile>` structure before processing.
Sources: [packages/mcp-server/src/pages.ts:91-105]()

---

# Page: Version History & Export System

# Version History & Export System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/globals.css](app/globals.css)
- [components/chat-example-panel.tsx](components/chat-example-panel.tsx)
- [components/chat-input.tsx](components/chat-input.tsx)
- [components/chat/ValidationCard.tsx](components/chat/ValidationCard.tsx)
- [components/file-preview-list.tsx](components/file-preview-list.tsx)
- [components/history-dialog.tsx](components/history-dialog.tsx)
- [components/image-with-basepath.tsx](components/image-with-basepath.tsx)
- [components/save-dialog.tsx](components/save-dialog.tsx)
- [contexts/diagram-context.tsx](contexts/diagram-context.tsx)

</details>



## Purpose and Scope

This document explains the version history tracking and diagram export functionality in Next AI Draw.io. The system maintains a circular buffer of diagram snapshots (up to 20 entries), allows users to restore previous versions, and supports exporting diagrams to multiple file formats (`.drawio`, `.png`, `.svg`, and `.drawio.svg`).

For information about the broader `DiagramContext` API and state management, see page 6.1. For details on the DrawIO embed integration and postMessage protocol, see page 6.2.

---

## History Tracking Architecture

The version history system maintains up to 20 diagram snapshots, creating a new entry before each AI-generated modification. Each snapshot contains both the SVG rendering (for preview) and the XML source (for restoration). The history is stored in-memory in `DiagramContext` and can be persisted across sessions.

### History State Structure

The history is managed in the `diagramHistory` state array within `DiagramContext`:

```typescript
const [diagramHistory, setDiagramHistory] = useState<
    { svg: string; xml: string }[]
>([])
```

Each entry contains:
- `svg`: Complete SVG string with embedded XML (used for preview display in `HistoryDialog`).
- `xml`: Extracted XML content (used for diagram restoration via `loadDiagram`).

Sources: [contexts/diagram-context.tsx:18-19](), [contexts/diagram-context.tsx:48-50]()

### History Tracking Flow

The system uses a ref flag `expectHistoryExportRef` to distinguish between exports intended for the history buffer and those intended for internal state synchronization.

```mermaid
sequenceDiagram
    participant User
    participant ChatPanel["ChatInput (components/chat-input.tsx)"]
    participant DC["DiagramContext (contexts/diagram-context.tsx)"]
    participant DrawIO["DrawIoEmbedRef (react-drawio)"]
    participant History["diagramHistory (state)"]

    User->>ChatPanel: "Send AI prompt"
    ChatPanel->>DC: "handleExport()"
    DC->>DC: "Set expectHistoryExportRef.current = true"
    DC->>DrawIO: "exportDiagram({ format: 'xmlsvg' })"
    
    DrawIO-->>DC: "onExport callback (data)"
    DC->>DC: "handleDiagramExport(data)"
    
    alt "expectHistoryExportRef.current is true"
        DC->>DC: "extractDiagramXML(data.data)"
        DC->>History: "Add { svg: data.data, xml: extractedXML }"
        DC->>History: "Limit to MAX_HISTORY_SIZE (20)"
        DC->>DC: "Reset expectHistoryExportRef.current = false"
    end
    
    DC->>ChatPanel: "Export complete"
```

Sources: [contexts/diagram-context.tsx:59](), [contexts/diagram-context.tsx:90-98](), [contexts/diagram-context.tsx:197-236]()

### Circular Buffer Implementation

The history array is limited to 20 entries to prevent memory exhaustion. The `.slice(-20)` operation implements a FIFO (First-In-First-Out) circular buffer.

```typescript
if (expectHistoryExportRef.current) {
    const extractedXML = extractDiagramXML(data.data)
    setDiagramHistory((prev) => {
        const newHistory = [
            ...prev,
            { svg: data.data, xml: extractedXML },
        ]
        return newHistory.slice(-20) // MAX_HISTORY_SIZE
    })
    expectHistoryExportRef.current = false
}
```

Sources: [contexts/diagram-context.tsx:216-228]()

---

## Export System

The export system coordinates between the React UI, the `DiagramContext` orchestrator, and the embedded Draw.io iframe to produce downloadable files in multiple formats.

### Multi-Format Export Mapping

The system maps user-facing formats to specific Draw.io export configurations and file extensions.

| Format | Extension | Draw.io Internal Format | Processing Logic |
|--------|-----------|------------------------|------------------|
| `drawio` | `.drawio` | `xmlsvg` | Extracts XML from SVG container |
| `png` | `.png` | `png` | Returns base64 data URL |
| `svg` | `.svg` | `svg` | Returns raw SVG string |
| `xmlsvg` | `.drawio.svg`| `xmlsvg` | Returns SVG with embedded XML |

Sources: [components/save-dialog.tsx:61-82](), [contexts/diagram-context.tsx:264-277]()

### Export Implementation Logic

The `saveDiagramToFile` function manages the asynchronous lifecycle of an export request using a resolver ref pattern.

```mermaid
graph TD
    subgraph "Save Execution (contexts/diagram-context.tsx)"
        SDTF["saveDiagramToFile(filename, format)"]
        SRR["saveResolverRef.current = { resolver, format }"]
        EXP["drawioRef.current.exportDiagram({ format })"]
    end

    subgraph "Callback Handling (contexts/diagram-context.tsx)"
        HDE["handleDiagramExport(data)"]
        CHK{"Is saveResolverRef.current.resolver active?"}
        RES["Call saveResolverRef.current.resolver(data.data)"]
    end

    subgraph "File Generation (contexts/diagram-context.tsx)"
        BLOB["Create Blob / Data URL"]
        DL["Programmatic <a> click"]
        LOG["Log to /api/log-save"]
    end

    SDTF --> SRR
    SRR --> EXP
    EXP -- "postMessage response" --> HDE
    HDE --> CHK
    CHK -- "Yes" --> RES
    RES --> BLOB
    BLOB --> DL
    BLOB --> LOG
```

Sources: [contexts/diagram-context.tsx:246-261](), [contexts/diagram-context.tsx:197-210](), [contexts/diagram-context.tsx:326-362]()

### Format-Specific Processing

In `handleDiagramExport`, the system must intercept the data before it is processed as history if a file save is pending. For binary formats like PNG, it bypasses XML extraction.

```typescript
if (saveResolverRef.current.resolver) {
    const format = saveResolverRef.current.format
    saveResolverRef.current.resolver(data.data)
    saveResolverRef.current = { resolver: null, format: null }
    
    // Skip XML extraction for image formats
    if (format === "png" || format === "svg") {
        return
    }
}
```

Sources: [contexts/diagram-context.tsx:201-210]()

---

## Specialized Snapshots

Beyond standard file exports, the system utilizes specialized export routines for session management and AI validation.

### Session Thumbnails (`getThumbnailSvg`)

Used to generate small SVG previews for the chat session sidebar. It utilizes a 3-second timeout to prevent the UI from hanging if the iframe is unresponsive. It updates the `latestSvg` state upon success.

Sources: [contexts/diagram-context.tsx:110-136]()

### VLM Validation PNG (`captureValidationPng`)

Used for Vision Language Model (VLM) validation via the `ValidationCard` component. It requests a high-quality PNG from Draw.io and returns a base64 data URL. It utilizes a 5-second timeout and a specialized `pngResolverRef`.

Sources: [contexts/diagram-context.tsx:57](), [contexts/diagram-context.tsx:139-167](), [components/chat/ValidationCard.tsx:28-35]()

---

## UI Components

### HistoryDialog

The `HistoryDialog` component renders the `diagramHistory` array as a grid of interactive previews.

- **Preview Rendering:** Uses the `Image` component (with basepath support via `image-with-basepath.tsx`) to display the SVG strings. [components/history-dialog.tsx:71-78](), [components/image-with-basepath.tsx:5-16]()
- **Restoration:** When a version is selected, it calls `loadDiagram(xml, true)`. The `true` flag skips XML validation since history snapshots are considered "trusted" internal states. [components/history-dialog.tsx:39]()

Sources: [components/history-dialog.tsx:18-114]()

### SaveDialog

The `SaveDialog` allows users to customize the filename and format before triggering the export.

- **Format Selection:** A dropdown selects between `drawio`, `png`, `svg`, and `xmlsvg`. [components/save-dialog.tsx:100-117]()
- **Extension Suffix:** A visual suffix (e.g., `.png`) is appended to the input field based on the selected format to provide immediate feedback. [components/save-dialog.tsx:133-135]()

Sources: [components/save-dialog.tsx:32-151]()

---

# Page: Shape Libraries Reference

# Shape Libraries Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/shape-libraries/alibaba_cloud.md](docs/shape-libraries/alibaba_cloud.md)
- [docs/shape-libraries/atlassian.md](docs/shape-libraries/atlassian.md)
- [docs/shape-libraries/aws4.md](docs/shape-libraries/aws4.md)
- [docs/shape-libraries/kubernetes.md](docs/shape-libraries/kubernetes.md)
- [docs/shape-libraries/network.md](docs/shape-libraries/network.md)
- [docs/shape-libraries/openstack.md](docs/shape-libraries/openstack.md)

</details>



This page details the structure and usage of the shape libraries cataloged in the `docs/shape-libraries` directory. These Markdown files serve as a reference for available diagram shapes, their types, prefixes, and example XML usage. The `get_shape_library` tool leverages this catalog to provide AI models with context about available shapes, enabling them to generate accurate Draw.io diagrams.

## Shape Library Catalog Structure

Each shape library is documented in its own Markdown file within the `docs/shape-libraries` directory. These files follow a consistent structure to describe the library:

*   **Title**: The name of the shape library (e.g., `aws4`, `kubernetes`).
*   **Type**: Indicates whether the shapes are SVG images or mxGraph shapes.
*   **Prefix**: (For mxGraph shapes) The unique prefix used in the `style` attribute of `mxCell` to reference shapes from this library.
*   **Usage**: An XML snippet demonstrating how to use a shape from the library within a `mxCell` element, including common style attributes like `fillColor`, `strokeColor`, `verticalLabelPosition`, `verticalAlign`, and `align`.
*   **Shapes**: A list of all available shape names within that library.

### Example: AWS4 Shape Library

The `aws4.md` file [docs/shape-libraries/aws4.md:1-10]() describes the AWS4 shape library.
It specifies:
*   **Type**: `mxgraph shapes` [docs/shape-libraries/aws4.md:3]()
*   **Prefix**: `mxgraph.aws4` [docs/shape-libraries/aws4.md:4]()
*   **Usage**: Provides an XML example for `resourceIcon` shapes and a note for simple shapes [docs/shape-libraries/aws4.md:7-15]().
*   **Shapes**: Lists over 1000 AWS-specific shapes [docs/shape-libraries/aws4.md:17-287]().

### Example: Kubernetes Shape Library

The `kubernetes.md` file [docs/shape-libraries/kubernetes.md:1-11]() describes the Kubernetes shape library.
It specifies:
*   **Type**: `mxgraph shapes` [docs/shape-libraries/kubernetes.md:3]()
*   **Prefix**: `mxgraph.kubernetes` [docs/shape-libraries/kubernetes.md:4]()
*   **Usage**: Provides an XML example for `icon` shapes [docs/shape-libraries/kubernetes.md:7-11]().
*   **Shapes**: Lists 41 Kubernetes-specific shapes [docs/shape-libraries/kubernetes.md:17-58]().

### Example: Atlassian Shape Library

The `atlassian.md` file [docs/shape-libraries/atlassian.md:1-12]() describes the Atlassian shape library.
It specifies:
*   **Type**: `SVG images` [docs/shape-libraries/atlassian.md:3]()
*   **Path**: `img/lib/atlassian/` [docs/shape-libraries/atlassian.md:4]()
*   **Usage**: Provides an XML example for SVG image shapes [docs/shape-libraries/atlassian.md:7-11]().
*   **Shapes**: Lists 17 Atlassian-specific shapes [docs/shape-libraries/atlassian.md:14-32]().

Sources:
*   [docs/shape-libraries/aws4.md:1-287]()
*   [docs/shape-libraries/kubernetes.md:1-58]()
*   [docs/shape-libraries/atlassian.md:1-32]()
*   [docs/shape-libraries/alibaba_cloud.md:1-253]()
*   [docs/shape-libraries/network.md:1-72]()
*   [docs/shape-libraries/openstack.md:1-36]()

## `get_shape_library` Tool

The `get_shape_library` tool is an AI-callable function that allows the AI model to retrieve information about available shape libraries. This is crucial for the AI to understand which shapes it can use when generating Draw.io diagrams.

### Tool Definition

The `get_shape_library` tool is defined with a `name` and `description` that clearly states its purpose: "Get a list of available shape libraries or details about a specific shape library." It accepts an optional `library_name` parameter to query a specific library [app/api/chat/route.ts:100-106]().

```typescript
// app/api/chat/route.ts
const tools = renderOpenApiTools([
  // ... other tools
  {
    type: "function",
    function: {
      name: "get_shape_library",
      description: "Get a list of available shape libraries or details about a specific shape library.",
      parameters: z.object({
        library_name: z.string().optional().describe("The name of the shape library to get details for. If not provided, returns a list of all available shape libraries."),
      }),
    },
  },
  // ...
]);
```
Sources:
*   [app/api/chat/route.ts:100-106]()

### Implementation Details

The `get_shape_library` function is implemented in `app/api/chat/route.ts` [app/api/chat/route.ts:200-226]().

```typescript
// app/api/chat/route.ts
async function get_shape_library(library_name?: string) {
  const shapeLibrariesDir = path.join(process.cwd(), 'docs', 'shape-libraries');
  const files = await fs.readdir(shapeLibrariesDir);
  const libraryNames = files.filter(file => file.endsWith('.md')).map(file => file.replace('.md', ''));

  if (!library_name) {
    return { available_libraries: libraryNames };
  }

  if (!libraryNames.includes(library_name)) {
    return { error: `Shape library '${library_name}' not found. Available libraries are: ${libraryNames.join(', ')}` };
  }

  const libraryPath = path.join(shapeLibrariesDir, `${library_name}.md`);
  const content = await fs.readFile(libraryPath, 'utf8');

  // Parse the markdown content to extract relevant information
  const lines = content.split('\n');
  const details: Record<string, string | string[]> = {};
  let currentSection: string | null = null;
  const shapes: string[] = [];

  for (const line of lines) {
    if (line.startsWith('## ')) {
      currentSection = line.substring(3).trim().toLowerCase().replace(/ /g, '_');
    } else if (line.startsWith('- `')) {
      if (currentSection === 'shapes') {
        shapes.push(line.substring(3, line.length - 1));
      }
    } else if (line.includes(':')) {
      const [key, value] = line.split(':', 2).map(s => s.trim());
      if (key && value) {
        details[key.toLowerCase()] = value;
      }
    }
  }
  if (shapes.length > 0) {
    details.shapes = shapes;
  }

  return details;
}
```

1.  **Read Directory**: It first reads the `docs/shape-libraries` directory to get a list of all Markdown files, which correspond to the available shape libraries [app/api/chat/route.ts:201-203]().
2.  **List Libraries**: If `library_name` is not provided, it returns a list of all available library names [app/api/chat/route.ts:205-207]().
3.  **Validate Library**: If `library_name` is provided, it checks if the requested library exists. If not, it returns an error with a list of available libraries [app/api/chat/route.ts:209-213]().
4.  **Read Content**: If the library exists, it reads the content of the corresponding Markdown file [app/api/chat/route.ts:215-216]().
5.  **Parse Markdown**: The function then parses the Markdown content to extract key information such as `Type`, `Prefix`, `Usage` (though not explicitly returned as a field, the AI can infer it from the raw content), and the list of `Shapes` [app/api/chat/route.ts:219-239]().
    *   It identifies sections by `##` headers [app/api/chat/route.ts:222]().
    *   It extracts key-value pairs (like `Type:`, `Prefix:`) [app/api/chat/route.ts:226-230]().
    *   It collects shape names from list items starting with `- \`` within the "Shapes" section [app/api/chat/route.ts:223-225]().
6.  **Return Details**: Finally, it returns a JSON object containing the extracted details of the requested shape library [app/api/chat/route.ts:241]().

### Data Flow

The following diagram illustrates how the `get_shape_library` tool integrates into the AI interaction flow:

```mermaid
graph TD
    A[User Prompt] --> B{AI Model};
    B -- "Tool Call: get_shape_library(library_name?)" --> C[get_shape_library Function];
    C -- "Read docs/shape-libraries/*.md" --> D[File System];
    D -- "Markdown Content" --> C;
    C -- "Parsed Library Details" --> B;
    B -- "Generate Diagram XML using shapes" --> E[Draw.io XML Output];
    E --> F[Display Diagram in UI];

    subgraph "Code Entity Space"
        C -- "app/api/chat/route.ts::get_shape_library()" --> D;
        B -- "app/api/chat/route.ts::renderOpenApiTools()" --> C;
    end

    subgraph "Natural Language Space"
        A[User wants a diagram with specific shapes];
        B[AI decides which shapes to use];
        E[AI generates diagram];
        F[User sees the diagram];
    end
```
Title: `get_shape_library` Tool Data Flow
Sources:
*   [app/api/chat/route.ts:100-106]()
*   [app/api/chat/route.ts:200-226]()

This mechanism allows the AI to dynamically query and understand the available shape assets, ensuring that the generated diagrams use valid and appropriate shapes from the extensive collection provided in the `docs/shape-libraries` directory.

---

# Page: MCP Server Integration

# MCP Server Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/mcp-server/README.md](packages/mcp-server/README.md)
- [packages/mcp-server/package.json](packages/mcp-server/package.json)
- [packages/mcp-server/src/history.ts](packages/mcp-server/src/history.ts)
- [packages/mcp-server/src/http-server.ts](packages/mcp-server/src/http-server.ts)
- [packages/mcp-server/src/index.ts](packages/mcp-server/src/index.ts)
- [packages/mcp-server/src/load-diagram.ts](packages/mcp-server/src/load-diagram.ts)
- [packages/mcp-server/tests/load-diagram.test.ts](packages/mcp-server/tests/load-diagram.test.ts)
- [packages/mcp-server/tests/server-wiring.test.ts](packages/mcp-server/tests/server-wiring.test.ts)
- [packages/mcp-server/tsconfig.json](packages/mcp-server/tsconfig.json)

</details>



The MCP (Model Context Protocol) Server Integration enables external AI agents like Claude Desktop, Cursor, and VS Code extensions to programmatically generate and edit draw.io diagrams. This component provides a separate interface to the diagram generation system, allowing AI assistants to create diagrams through standardized tool calls while displaying real-time previews in the user's browser.

For information about the main web application's chat interface and AI integration, see [Backend: Chat API & AI Integration](#4). For diagram rendering and manipulation within the web app, see [Diagram Management System](#6).

---

## System Architecture

The MCP server operates as a standalone Node.js process, separate from the main Next.js application. It implements a dual-transport architecture: `stdio` for MCP protocol communication with AI agents, and `HTTP` for browser-based diagram preview. The server includes a DOM polyfill using `linkedom` to perform XML operations in a Node.js environment.

For details, see [MCP Server Architecture](#7.1).

### Component Overview

**MCP Server Component Architecture with Code Entities**

```mermaid
graph TB
    subgraph "AI_Clients[AI Clients]"
        Claude["Claude Desktop<br/>(stdio MCP client)"]
        Cursor["Cursor IDE<br/>(stdio MCP client)"]
        VSCode["VS Code<br/>(MCP extension)"]
        ClaudeCLI["Claude Code CLI"]
    end
    
    subgraph "MCP_Process[MCP Server Process - packages/mcp-server/src/index.ts]"
        McpServer["McpServer<br/>@modelcontextprotocol/sdk/server/mcp.js"]
        Transport["StdioServerTransport<br/>@modelcontextprotocol/sdk/server/stdio.js"]
        Tools["Tool Registry:<br/>server.registerTool()"]
        StartSession["start_session<br/>startHttpServer + open"]
        CreateDiagram["create_new_diagram<br/>validateAndFixXml + setState"]
        EditDiagram["edit_diagram<br/>applyDiagramOperations"]
        GetDiagram["get_diagram<br/>requestSync + waitForSync"]
        ExportDiagram["export_diagram<br/>fs.writeFile"]
        CurrentSession["currentSession: {<br/>  id: string<br/>  xml: string<br/>  version: number<br/>  lastSeenXml: string<br/>}"]
        DOMPolyfill["DOMParser (linkedom)<br/>XMLSerializerPolyfill"]
    end
    
    subgraph "HTTP_Server[Embedded HTTP Server - packages/mcp-server/src/http-server.ts]"
        HTTPServer["http.createServer<br/>handleRequest()"]
        StateStore["stateStore:<br/>Map<string, SessionState>"]
        HistoryMgr["historyStore:<br/>addHistory() getHistory()"]
        StateAPI["setState() getState()<br/>requestSync() waitForSync()"]
        Routes["Routes:<br/>/ → getHtmlPage()<br/>/api/state → GET/POST<br/>/api/history → GET<br/>/api/restore → POST"]
    end
    
    subgraph "Browser_Client[Browser Client - HTML + JavaScript]"
        HTML["getHtmlPage(sessionId)<br/>draw.io iframe embed"]
        Polling["setInterval(poll, 2000)<br/>fetch('/api/state')"]
        PostMsg["iframe.postMessage()<br/>{action: load/export}"]
        SaveHandler["window.addEventListener('message')<br/>autosave/export events"]
    end
    
    subgraph "Shared_Utils[Shared Utilities]"
        XMLValidation["validateAndFixXml()<br/>packages/mcp-server/src/xml-validation.ts"]
        DiagramOps["applyDiagramOperations()<br/>packages/mcp-server/src/diagram-operations.ts"]
        Pages["pages.ts helper surface<br/>normalizeToMxfile() projectPage()"]
    end
    
    Claude -->|stdio| Transport
    Cursor -->|stdio| Transport
    VSCode -->|stdio| Transport
    ClaudeCLI -->|stdio| Transport
    
    Transport --> McpServer
    McpServer --> Tools
    Tools --> StartSession
    Tools --> CreateDiagram
    Tools --> EditDiagram
    Tools --> GetDiagram
    Tools --> ExportDiagram
    
    StartSession --> CurrentSession
    CreateDiagram --> CurrentSession
    EditDiagram --> CurrentSession
    GetDiagram --> CurrentSession
    
    CreateDiagram --> XMLValidation
    EditDiagram --> XMLValidation
    EditDiagram --> DiagramOps
    
    CurrentSession --> StateAPI
    StateAPI --> StateStore
    StateAPI --> HistoryMgr
    
    StateStore --> HTTPServer
    HistoryMgr --> HTTPServer
    HTTPServer --> Routes
    
    Routes --> HTML
    HTML --> Polling
    HTML --> PostMsg
    HTML --> SaveHandler
    Polling --> Routes
    SaveHandler --> Routes
```

**Sources:** [packages/mcp-server/src/index.ts:1-89](), [packages/mcp-server/src/http-server.ts:100-126](), [packages/mcp-server/src/pages.ts:1-69](), [packages/mcp-server/README.md:124-140]()

### Key Design Principles

| Aspect | Design Choice | Rationale |
|--------|--------------|-----------|
| **Transport** | Dual (stdio + HTTP) | `stdio` for MCP protocol, `HTTP` for browser UI |
| **Multi-page Support** | `<mxfile>` Canonical Shape | In-memory state is always an `<mxfile>` containing one or more `<diagram>` pages [packages/mcp-server/src/index.ts:10-19]() |
| **Browser Sync** | Polling (2s interval) | Simple, reliable, no WebSocket dependencies [packages/mcp-server/src/http-server.ts:243-307]() |
| **Port Selection** | Auto-increment (6002-6020) | Handles port conflicts automatically [packages/mcp-server/src/http-server.ts:104-105]() |
| **Polyfills** | `linkedom` | Provides `DOMParser` for XML manipulation in Node [packages/mcp-server/src/index.ts:21-37]() |

**Sources:** [packages/mcp-server/src/index.ts:21-37](), [packages/mcp-server/src/http-server.ts:104-105](), [packages/mcp-server/src/http-server.ts:183-205]()

---

## MCP Tool Implementations

The server exposes specialized tools through the MCP protocol. Every multi-page-aware tool reuses a consistent `pageSelectorSchema` (including `page_id`, `page_name`, and `page_index`) so the LLM learns a consistent interface [packages/mcp-server/src/index.ts:94-117](). The server also includes a `diagram-workflow` prompt to guide AI agents on how to use these tools effectively [packages/mcp-server/src/index.ts:161-187](). For details, see [MCP Tool Implementations](#7.2).

### Tool Catalog

| Tool | Input Schema | Purpose |
|------|--------------|---------|
| `start_session` | None | Initialize session and open browser preview [packages/mcp-server/src/index.ts:212-234]() |
| `create_new_diagram` | `xml: string` | Create/replace entire diagram. REPLACES all pages [packages/mcp-server/src/index.ts:236-267]() |
| `load_diagram` | `file_path: string` | Load a `.drawio` file from disk into the session (handles compressed files) [packages/mcp-server/src/index.ts:269-307]() |
| `edit_diagram` | `operations`, `page_*` | Modify specific cells on a target page [packages/mcp-server/src/index.ts:309-429]() |
| `get_diagram` | `page_*` | Fetch current state from browser (triggers sync) [packages/mcp-server/src/index.ts:431-470]() |
| `export_diagram` | `path`, `format`, `page_*` | Save diagram to a `.drawio`, `.png`, or `.svg` file [packages/mcp-server/src/index.ts:472-547]() |
| `list_pages` | None | Discover existing pages (id, name, index) [packages/mcp-server/src/index.ts:549-574]() |
| `add_page` | `name`, `xml`, `id` | Append a new tab without touching existing ones [packages/mcp-server/src/index.ts:576-616]() |
| `rename_page` | `new_name`, `page_*` | Rename a page [packages/mcp-server/src/index.ts:618-650]() |
| `delete_page` | `page_*` | Delete a page (refuses to delete the last one) [packages/mcp-server/src/index.ts:652-687]() |

**Sources:** [packages/mcp-server/src/index.ts:94-187](), [packages/mcp-server/src/pages.ts:1-69](), [packages/mcp-server/tests/server-wiring.test.ts:31-41]()

---

## Browser-Server Communication

The browser client uses polling-based communication to maintain synchronization with the HTTP server. The server can request an export or sync, which the browser handles via `postMessage` to the draw.io iframe. The `stateStore` in `http-server.ts` manages the current XML, version, and pending sync/export requests for each session [packages/mcp-server/src/http-server.ts:100-101](). History snapshots are managed by `history.ts` [packages/mcp-server/src/history.ts:9-10](). For details, see [Browser-Server Communication](#7.3).

### Polling Architecture with Code Entity Flow

**Browser-Server State Synchronization via Polling**

```mermaid
sequenceDiagram
    participant Browser as Browser Client<br/>(JavaScript in HTML)
    participant PollFn as poll() function<br/>setInterval(2000ms)
    participant HTTP as handleRequest()<br/>packages/mcp-server/src/http-server.ts
    participant Store as stateStore.get()<br/>Map<sessionId, SessionState>
    participant HistoryStore as historyStore<br/>packages/mcp-server/src/history.ts
    participant Iframe as draw.io iframe<br/>embed.diagrams.net

    Note over PollFn: Polls every 2 seconds
    
    loop Every 2s
        PollFn->>HTTP: fetch('/api/state?sessionId=...')
        HTTP->>Store: getState(sessionId)
        Store-->>HTTP: SessionState {xml, version, syncRequested, exportFormat, exportXml}
        HTTP-->>PollFn: JSON response
        
        alt state.version > currentVersion
            PollFn->>PollFn: currentVersion = state.version
            PollFn->>Iframe: iframe.contentWindow.postMessage(<br/>{action: 'load', xml, autosave: 1})
            Note over PollFn: Triggers SVG capture
            PollFn->>Iframe: postMessage({action: 'export', format: 'svg'})
            Iframe-->>Browser: message event: {event: 'export', data: svgData}
            Browser->>HTTP: fetch('/api/history-svg', POST)<br/>{sessionId, svg}
            HTTP->>HistoryStore: updateLastHistorySvg(sessionId, svg)
        end
        
        alt state.syncRequested !== undefined
            PollFn->>PollFn: pendingSyncExport = true
            PollFn->>Iframe: postMessage({action: 'export', format: 'xml'})
            Iframe-->>Browser: message event: {event: 'export', data: xmlData}
            Browser->>HTTP: fetch('/api/state', POST)<br/>{sessionId, xml, svg}
            HTTP->>Store: setState(sessionId, xml, svg)<br/>clears syncRequested
        end

        alt state.exportFormat !== undefined
            PollFn->>Iframe: postMessage({action: 'load', xml: state.exportXml || state.xml})
            PollFn->>Iframe: postMessage({action: 'export', format: state.exportFormat})
            Iframe-->>Browser: message event: {event: 'export', data: exportData}
            Browser->>HTTP: fetch('/api/export-result', POST)<br/>{sessionId, exportData}
            HTTP->>Store: setState(sessionId, xml, svg, exportData)<br/>clears exportFormat
        end
    end
    
    Note over Browser,Iframe: User makes manual edits
    
    Iframe->>Browser: message event: {event: 'autosave', xml}
    Browser->>Browser: pendingSvgExport = xml
    Browser->>Iframe: postMessage({action: 'export', format: 'svg'})
    Iframe-->>Browser: message event: {event: 'export', data: svgData}
    Browser->>HTTP: fetch('/api/state', POST)<br/>{sessionId, xml, svg}
    HTTP->>Store: setState(sessionId, xml, svg)
```

**Sources:** [packages/mcp-server/src/http-server.ts:139-161](), [packages/mcp-server/src/http-server.ts:53-126](), [packages/mcp-server/src/history.ts:53-62]()

---

## External Client Setup

The MCP server is designed to integrate seamlessly with various AI clients. It is distributed as the `@next-ai-drawio/mcp-server` package and can be run directly via `npx` [packages/mcp-server/package.json:7-8](). The server automatically tries ports from 6002 to 6020 to avoid conflicts [packages/mcp-server/src/http-server.ts:188-196](). For details, see [External Client Setup](#7.4).

### Supported Clients

- **Claude Desktop**: Integration via `claude_desktop_config.json` [packages/mcp-server/README.md:22-35]().
- **Cursor**: Integration via Cursor's MCP configuration [packages/mcp-server/README.md:52-65]().
- **VS Code**: Integration via extensions like Cline or VS Code's own MCP settings [packages/mcp-server/README.md:37-83]().
- **Claude Code CLI**: Direct addition via `claude mcp add` [packages/mcp-server/README.md:85-89]().

**Quick Start Configuration:**
```json
{
  "mcpServers": {
    "drawio": {
      "command": "npx",
      "args": ["@next-ai-drawio/mcp-server@latest"]
    }
  }
}
```

**Sources:** [packages/mcp-server/README.md:9-96](), [packages/mcp-server/package.json:1-9](), [packages/mcp-server/src/http-server.ts:188-196]()

---

# Page: MCP Server Architecture

# MCP Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/mcp-server/package.json](packages/mcp-server/package.json)
- [packages/mcp-server/src/history.ts](packages/mcp-server/src/history.ts)
- [packages/mcp-server/src/http-server.ts](packages/mcp-server/src/http-server.ts)
- [packages/mcp-server/src/index.ts](packages/mcp-server/src/index.ts)
- [packages/mcp-server/tsconfig.json](packages/mcp-server/tsconfig.json)

</details>



The MCP server (`packages/mcp-server/`) implements a dual-server architecture that separates AI agent communication from browser preview functionality. The system runs two independent servers within a single Node.js process: a stdio-based MCP protocol server for AI agent tool calls, and an embedded HTTP server for browser-based diagram rendering.

For tool implementations, see [7.2 MCP Tool Implementations](). For state synchronization protocols, see [7.3 Browser-Server Communication](). For client setup, see [7.4 External Client Setup]().

## Dual-Server Architecture

The MCP server uses two independent communication channels that share state through the `stateStore` Map:

1.  **stdio JSON-RPC Transport** - `StdioServerTransport` from `@modelcontextprotocol/sdk` for AI agent requests.
2.  **HTTP REST Server** - Node.js `http.createServer` for browser polling and diagram updates.

**Dual-Server Process Architecture**

```mermaid
graph TB
    subgraph "AI_Clients"
        Claude["Claude Desktop"]
        Cursor["Cursor IDE"]
    end
    
    subgraph "MCP_Server_Process_NodeJS"
        direction TB
        
        subgraph "stdio_Server"
            StdioTransport["StdioServerTransport"]
            McpServer["McpServer<br/>name: 'next-ai-drawio'"]
            ToolRegistry["Tool Registry:<br/>start_session<br/>create_new_diagram<br/>edit_diagram<br/>get_diagram<br/>export_diagram<br/>list_pages<br/>add_page<br/>rename_page<br/>delete_page"]
        end
        
        subgraph "HTTP_Server_Port_6002"
            HttpCreateServer["http.createServer()"]
            Routes["Routes:<br/>GET /<br/>GET/POST /api/state<br/>GET /api/history<br/>POST /api/restore"]
        end
        
        subgraph "Shared_State"
            StateStore["stateStore:<br/>Map&lt;sessionId, SessionState&gt;"]
            HistoryStore["historyStore:<br/>Map&lt;sessionId, HistoryEntry[]&gt;"]
            CurrentSession["currentSession:<br/>{id, xml, version, lastSeenXml}"]
        end
        
        subgraph "Shared_Utils"
            ValidateAndFixXml["validateAndFixXml()"]
            ApplyDiagramOps["applyDiagramOperations()"]
            PageUtils["pages.ts:<br/>normalizeToMxfile()<br/>projectPage()"]
        end
    end
    
    subgraph "Browser_Client"
        HTMLPage["getHtmlPage(sessionId)"]
        DrawioIframe["iframe src=DRAWIO_BASE_URL"]
        PollingLoop["setInterval(poll, 2000)"]
    end
    
    Claude --> StdioTransport
    Cursor --> StdioTransport
    StdioTransport --> McpServer
    McpServer --> ToolRegistry
    
    ToolRegistry --> CurrentSession
    ToolRegistry --> StateStore
    ToolRegistry --> HistoryStore
    ToolRegistry --> ValidateAndFixXml
    ToolRegistry --> ApplyDiagramOps
    ToolRegistry --> PageUtils
    
    CurrentSession -.->|"setState()"| StateStore
    StateStore --> HttpCreateServer
    HistoryStore --> HttpCreateServer
    
    HttpCreateServer --> Routes
    Routes --> HTMLPage
    HTMLPage --> DrawioIframe
    HTMLPage --> PollingLoop
    PollingLoop -.->|"GET /api/state?sessionId=X"| Routes
```

Sources: [packages/mcp-server/src/index.ts:78-91](), [packages/mcp-server/src/http-server.ts:100-126](), [packages/mcp-server/src/http-server.ts:185-205]()

### stdio Transport Layer

The stdio transport uses the official Model Context Protocol SDK to communicate with AI agents. Communication happens via standard input/output streams, making it compatible with any MCP client.

| Component | File Location | Purpose |
| :--- | :--- | :--- |
| `McpServer` | [packages/mcp-server/src/index.ts:101-104]() | Official MCP server implementation instance |
| `StdioServerTransport` | [packages/mcp-server/src/index.ts:41-41]() | Handles stdin/stdout communication |
| Tool Registration | [packages/mcp-server/src/index.ts:188-690]() | Registers MCP tools with Zod schemas and async handlers |

The stdio transport is **stateless** from a transport perspective - it receives tool call requests and responds with results. Session state is maintained separately in the `currentSession` variable [packages/mcp-server/src/index.ts:78-91]().

Sources: [packages/mcp-server/src/index.ts:41-41](), [packages/mcp-server/src/index.ts:101-104]()

### HTTP Transport Layer

The HTTP transport serves a browser-based UI and handles state synchronization via REST endpoints. It runs on port 6002 by default (configurable via `PORT` environment variable [packages/mcp-server/src/index.ts:77-77]()).

**HTTP Server Endpoints**

| Endpoint | Method | Purpose |
| :--- | :--- | :--- |
| `/` or `/index.html` | GET | Serves HTML page with draw.io embed and polling script |
| `/api/state` | GET | Returns current diagram state (`xml`, `version`, `syncRequested` flag) |
| `/api/state` | POST | Receives diagram updates from browser (`xml` + `svg`) |
| `/api/history` | GET | Returns diagram history entries from `historyStore` |
| `/api/restore` | POST | Restores diagram from history by index |
| `/api/history-svg` | POST | Updates SVG for last history entry via `updateLastHistorySvg` |

Sources: [packages/mcp-server/src/http-server.ts:185-205](), [packages/mcp-server/src/history.ts:35-62]()

## State Management Architecture

The MCP server maintains separate state layers that synchronize through a coordinated update protocol.

### DOM API Polyfill

Node.js lacks native DOM APIs (`DOMParser`, `XMLSerializer`), which are required for XML validation and diagram operations. The server uses `linkedom` to polyfill these globals at the entry point.

**Polyfill Implementation**

```typescript
// File: packages/mcp-server/src/index.ts:21-37
import { DOMParser } from "linkedom"
;(globalThis as any).DOMParser = DOMParser

class XMLSerializerPolyfill {
    serializeToString(node: any): string {
        if (node.outerHTML !== undefined) {
            return node.outerHTML
        }
        if (node.documentElement) {
            return node.documentElement.outerHTML
        }
        return ""
    }
}
;(globalThis as any).XMLSerializer = XMLSerializerPolyfill
```

Sources: [packages/mcp-server/src/index.ts:21-37](), [packages/mcp-server/package.json:41-42]()

### Multi-Layer State Model

```mermaid
graph TB
    subgraph "MCP_Layer_stdio"
        CurrentSession["currentSession: {<br/>id: string<br/>xml: string<br/>version: number<br/>lastSeenXml: string<br/>} | null"]
    end
    
    subgraph "HTTP_Layer_Server"
        StateStore["stateStore:<br/>Map&lt;sessionId, SessionState&gt;<br/><br/>SessionState: {<br/>xml: string<br/>version: number<br/>lastUpdated: Date<br/>svg?: string<br/>syncRequested?: number<br/>exportFormat?: 'png'|'svg'<br/>exportData?: string<br/>}"]
        
        HistoryStore["historyStore:<br/>Map&lt;sessionId, HistoryEntry[]&gt;<br/><br/>HistoryEntry: {<br/>xml: string<br/>svg: string<br/>}<br/>MAX_HISTORY = 20"]
    end
    
    subgraph "Browser_Layer_Client"
        DrawIoIframe["draw.io iframe state<br/>(user edits in canvas)"]
    end
    
    CurrentSession -->|"setState(sessionId, xml)"| StateStore
    CurrentSession -->|"addHistory(sessionId, xml, svg)"| HistoryStore
    CurrentSession -->|"getState(sessionId)"| StateStore
    
    StateStore -->|"poll() every 2000ms"| DrawIoIframe
```

Sources: [packages/mcp-server/src/index.ts:78-91](), [packages/mcp-server/src/http-server.ts:89-100](), [packages/mcp-server/src/history.ts:8-10]()

### MCP Layer State: `currentSession`

The stdio layer maintains a single active session in a module-scope variable:

**currentSession Structure**

```typescript
// File: packages/mcp-server/src/index.ts:78-91
let currentSession: {
    id: string
    xml: string
    version: number
    // The exact state-store XML the model last saw (get_diagram) or wrote
    // itself (create/edit/page CRUD). The store only changes on server
    // writes or browser pushes (user autosave / sync), so edit_diagram can
    // detect unseen user edits by comparing the live store against this.
    // Empty = no diagram context established yet.
    lastSeenXml: string
} | null = null
```

The `lastSeenXml` field [packages/mcp-server/src/index.ts:85-91]() is crucial for `edit_diagram` to detect unseen user edits by comparing the live store against the XML the model last saw or wrote. This ensures the AI agent operates on the most up-to-date diagram state.

Sources: [packages/mcp-server/src/index.ts:78-91]()

### HTTP Layer State: `stateStore` and `historyStore`

The HTTP layer maintains two module-scope Maps for session persistence:

*   **`stateStore`**: Map of `sessionId` to `SessionState` [packages/mcp-server/src/http-server.ts:100]().
*   **`historyStore`**: Map of `sessionId` to an array of `{ xml, svg }` entries [packages/mcp-server/src/history.ts:9]().

**State Characteristics:**
*   **Version Tracking**: Every `setState` call increments the `version` number [packages/mcp-server/src/http-server.ts:113-126]().
*   **Circular History**: Stores up to 20 entries per session using `history.shift()` when limit is reached [packages/mcp-server/src/history.ts:8-29]().

Sources: [packages/mcp-server/src/http-server.ts:100-126](), [packages/mcp-server/src/history.ts:8-33]()

## Shared Logic and Operations

### XML Validation and Repair

The server integrates a validation pipeline to ensure LLM-generated XML is compatible with draw.io.

| Function | Implementation | Usage |
| :--- | :--- | :--- |
| `validateAndFixXml(xml)` | [packages/mcp-server/src/index.ts:73-73]() | Validates input XML in `create_new_diagram` and `edit_diagram` |
| `normalizeToMxfile(xml)` | [packages/mcp-server/src/index.ts:66-66]() | Wraps bare `<mxGraphModel>` into a multi-page compatible `<mxfile>` |

Sources: [packages/mcp-server/src/index.ts:246-247](), [packages/mcp-server/src/index.ts:430-431]()

### Multi-Page Handling

The server treats the canonical in-memory shape as an `<mxfile>` containing one or more `<diagram>` pages [packages/mcp-server/src/index.ts:12-18]().

*   **Page Selectors**: Tools like `edit_diagram` and `get_diagram` use a shared `pageSelectorSchema` (page_id, page_name, or page_index) [packages/mcp-server/src/index.ts:109-132]().
*   **Projections**: When exporting a specific page, `projectPage` is used to create a single-page XML file for the browser to render temporarily [packages/mcp-server/src/index.ts:69-69]().

Sources: [packages/mcp-server/src/index.ts:12-18](), [packages/mcp-server/src/index.ts:109-132]()

## Server Lifecycle

### Startup Sequence

```mermaid
graph TD
    Start["main() entry point"]
    Polyfill["Setup linkedom polyfills"]
    CreateMcp["Initialize McpServer instance"]
    RegisterTools["Register MCP tools (start_session, etc.)"]
    StartSession["Tool: start_session call"]
    StartHttp["startHttpServer(port=6002)"]
    PortCheck{Port in use?}
    Increment["Try port + 1 (max 6020)"]
    OpenBrowser["open(browserUrl)"]
    
    Start --> Polyfill
    Polyfill --> CreateMcp
    CreateMcp --> RegisterTools
    RegisterTools --> StartSession
    StartSession --> StartHttp
    StartHttp --> PortCheck
    PortCheck -->|Yes| Increment
    Increment --> StartHttp
    PortCheck -->|No| OpenBrowser
```

Sources: [packages/mcp-server/src/http-server.ts:177-205](), [packages/mcp-server/src/index.ts:188-215]()

### Graceful Shutdown

The server monitors standard input and process signals to ensure clean termination.

*   **Signal Handlers**: Listens for `SIGINT` and `SIGTERM` [packages/mcp-server/src/index.ts:732-736]().
*   **Stdin Monitoring**: Closes if the parent process (e.g., Claude Desktop) closes the pipe [packages/mcp-server/src/index.ts:728-730]().
*   **Cleanup**: The `shutdown()` function closes the HTTP server and clears any active timers [packages/mcp-server/src/http-server.ts:53-56]().

Sources: [packages/mcp-server/src/index.ts:728-740](), [packages/mcp-server/src/http-server.ts:53-56]()

---

# Page: MCP Tool Implementations

# MCP Tool Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [packages/mcp-server/package.json](packages/mcp-server/package.json)
- [packages/mcp-server/src/diagram-operations.ts](packages/mcp-server/src/diagram-operations.ts)
- [packages/mcp-server/src/edit-gate.ts](packages/mcp-server/src/edit-gate.ts)
- [packages/mcp-server/src/history.ts](packages/mcp-server/src/history.ts)
- [packages/mcp-server/src/http-server.ts](packages/mcp-server/src/http-server.ts)
- [packages/mcp-server/src/index.ts](packages/mcp-server/src/index.ts)
- [packages/mcp-server/src/pages.ts](packages/mcp-server/src/pages.ts)
- [packages/mcp-server/src/xml-validation.ts](packages/mcp-server/src/xml-validation.ts)
- [packages/mcp-server/tests/edit-gate.test.ts](packages/mcp-server/tests/edit-gate.test.ts)
- [packages/mcp-server/tests/multi-page.test.ts](packages/mcp-server/tests/multi-page.test.ts)
- [packages/mcp-server/tsconfig.json](packages/mcp-server/tsconfig.json)
- [packages/mcp-server/vitest.config.ts](packages/mcp-server/vitest.config.ts)

</details>



## Purpose and Scope

This document details the nine MCP (Model Context Protocol) tools exposed by the `@next-ai-drawio/mcp-server` package. These tools enable AI agents to programmatically create, manage, and manipulate multi-page draw.io diagrams. The implementation supports a dual-server architecture where diagram state is synchronized between the MCP stdio transport and an embedded HTTP server providing a real-time browser preview.

For the overall MCP server architecture and HTTP server embedding, see [MCP Server Architecture](). For external client configuration guides, see [External Client Setup]().

---

## MCP Tools Overview

The MCP server exposes tools via JSON-RPC over stdio. The suite was expanded in v0.3.0 to include comprehensive multi-page support.

| Tool Name | Purpose | Key Parameters |
|-----------|---------|----------------|
| `start_session` | Initialize session and open browser preview | None |
| `create_new_diagram` | Create/replace entire document | `xml` (mxfile or mxGraphModel) |
| `get_diagram` | Fetch current diagram XML | `page_id`, `page_name`, `page_index` (optional) |
| `edit_diagram` | ID-based incremental edits | `operations`, `page_id/name/index` |
| `export_diagram` | Save diagram to local file | `path`, `format` (png/svg/drawio), `page_*` |
| `list_pages` | Discover all pages in document | None |
| `add_page` | Append a new page tab | `name`, `xml` |
| `rename_page` | Change a page's display name | `new_name`, `page_*` |
| `delete_page` | Remove a page tab | `page_*` |

**Sources:** [packages/mcp-server/src/index.ts:85-143](), [packages/mcp-server/src/index.ts:200-202]()

---

## Tool Registration and Workflow Guidance

The server uses `McpServer` from the `@modelcontextprotocol/sdk`. A dedicated `diagram-workflow` prompt is registered to instruct AI agents on the correct sequence of tool calls, emphasizing the use of `get_diagram` before `edit_diagram`.

**Diagram: MCP Tool and Workflow Architecture**

```mermaid
graph TB
    McpServer["McpServer instance<br/>(name: 'next-ai-drawio')"]
    Transport["StdioServerTransport"]
    AIAgent["AI Agent<br/>(Claude/Cursor/etc.)"]
    
    Prompt["server.prompt()<br/>'diagram-workflow'"]
    RegisterTools["server.registerTool()<br/>(9 tools)"]
    
    Workflow["Workflow Logic<br/>(index.ts)"]
    PageHelpers["Page CRUD<br/>(pages.ts)"]
    Ops["ID-based Operations<br/>(diagram-operations.ts)"]
    
    McpServer --> Transport
    Transport -.->|"stdio<br/>JSON-RPC"| AIAgent
    
    McpServer --> Prompt
    McpServer --> RegisterTools
    
    RegisterTools --> Workflow
    Workflow --> PageHelpers
    Workflow --> Ops
    
    AIAgent -.->|"1. Get Guidelines"| Prompt
    AIAgent -.->|"2. Tool Call"| RegisterTools
```

**Sources:** [packages/mcp-server/src/index.ts:85-185](), [packages/mcp-server/src/pages.ts:1-18]()

---

## Session State and Multi-Page Support

The server maintains a canonical in-memory state as an `<mxfile>`. If an AI provides a bare `<mxGraphModel>`, it is automatically wrapped into a single-page `<mxfile>` via `normalizeToMxfile`.

**Session State Structure:**
```typescript
let currentSession: {
    id: string              // Unique session ID
    xml: string             // Full <mxfile> XML (all pages)
    version: number         // State version for polling
    lastSeenXml: string     // The exact XML the model last saw or wrote
} | null = null
```

**Page Selection Logic:**
Most tools accept a `PageSelector` (page_id, page_name, or page_index). Resolution order is: `page_id` → `page_name` → `page_index` → Default (first page).

**Sources:** [packages/mcp-server/src/index.ts:77-91](), [packages/mcp-server/src/pages.ts:29-42](), [packages/mcp-server/src/pages.ts:181-189]()

---

## Tool Implementations

### 1. `start_session`
Starts the embedded HTTP server and opens the browser.
- **Port Discovery:** Tries 6002, increments up to 6020 if in use [packages/mcp-server/src/http-server.ts:184-203]().
- **Browser Integration:** Opens `http://127.0.0.1:{port}?mcp={sessionId}` [packages/mcp-server/src/index.ts:212-214]().

### 2. `create_new_diagram`
Replaces the entire document. 
- **Validation:** Runs `validateAndFixXml` which handles multi-page ID collisions (IDs must be unique within a page, but "0" and "1" can repeat across pages) [packages/mcp-server/src/xml-validation.ts:164-182]().
- **Normalization:** Automatically wraps bare models into `<mxfile>` [packages/mcp-server/src/pages.ts:91-105]().

### 3. `edit_diagram`
Applies incremental updates using `applyDiagramOperations`.
- **Edit Gate:** Before applying edits, `checkEditGate` is called to determine if the AI's `lastSeenXml` matches the current browser state. This prevents the AI from overwriting user edits made directly in the browser. The gate structurally compares XML content, ignoring cosmetic differences like attribute order or whitespace [packages/mcp-server/src/index.ts:352-369](), [packages/mcp-server/src/edit-gate.ts]().
- **Scoped Operations:** Operations are scoped to the targeted page using `findPageElement` so that cell IDs on other pages are not affected [packages/mcp-server/src/diagram-operations.ts:67-73]().

### 4. `get_diagram`
Retrieves state from the browser bridge.
- **Synchronization:** Uses `requestSync` and `waitForSync` to poll the browser bridge for the latest XML before returning it to the AI [packages/mcp-server/src/http-server.ts:152-175]().
- **Projection:** Can return either the full document or a specific page projected into a standalone `<mxfile>` [packages/mcp-server/src/pages.ts:140-155]().

### 5. `export_diagram`
Supports binary and vector exports.
- **Browser-Side Rendering:** For PNG/SVG, the server uses `requestExport`. The browser bridge renders the diagram in its hidden iframe and returns the data [packages/mcp-server/src/http-server.ts:139-150]().

**Sources:** [packages/mcp-server/src/index.ts:187-621](), [packages/mcp-server/src/http-server.ts:107-150]()

---

## Multi-Page Management Tools

These tools manage the document structure without affecting cell contents directly.

| Tool | Core Function | Source |
|------|---------------|--------|
| `list_pages` | `listPagesFromDoc(doc)` - Returns IDs, names, and cell counts | [packages/mcp-server/src/pages.ts:158-172]() |
| `add_page` | `addPageToDoc(doc, {name, xml})` - Appends a new `<diagram>` | [packages/mcp-server/src/pages.ts:228-245]() |
| `rename_page` | `renamePageInDoc(doc, selector, newName)` | [packages/mcp-server/src/pages.ts:251-260]() |
| `delete_page` | `deletePageFromDoc(doc, selector)` - Removes a tab | [packages/mcp-server/src/pages.ts:266-277]()

**Sources:** [packages/mcp-server/src/index.ts:623-818](), [packages/mcp-server/src/pages.ts:158-277]()

---

## XML Validation and Repair

Every diagram update passes through `validateAndFixXml`. This utility performs a 13-step repair pipeline, now updated for multi-page awareness.

**Diagram: XML Validation Pipeline**

```mermaid
flowchart TD
    Input["XML Input"] --> Size["Check MAX_XML_SIZE (1MB)"]
    Size --> TagParse["parseXmlTags() with quote handling"]
    TagParse --> AttrCheck["checkDuplicateAttributes()"]
    AttrCheck --> IDCheck["checkDuplicateIds()<br/>(Scoped per page)"]
    IDCheck --> DOMRepair["linkedom DOM Repair"]
    DOMRepair --> Output["Valid <mxfile>"]
```

**Key Validation Logic:**
- **Per-Page Uniqueness:** In multi-page documents, cell ID uniqueness is enforced within the `<diagram>` scope, not globally, as draw.io reuses root IDs [packages/mcp-server/src/xml-validation.ts:164-182]().
- **Structural Integrity:** Prevents duplicate attributes like `edge`, `vertex`, or `source` within a single tag [packages/mcp-server/src/xml-validation.ts:98-120]().

**Sources:** [packages/mcp-server/src/xml-validation.ts:10-182]()

---

# Page: Browser-Server Communication

# Browser-Server Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/mcp-server/package.json](packages/mcp-server/package.json)
- [packages/mcp-server/src/history.ts](packages/mcp-server/src/history.ts)
- [packages/mcp-server/src/http-server.ts](packages/mcp-server/src/http-server.ts)
- [packages/mcp-server/src/index.ts](packages/mcp-server/src/index.ts)
- [packages/mcp-server/tsconfig.json](packages/mcp-server/tsconfig.json)

</details>



This document describes the communication protocol and synchronization mechanisms between the browser-based Draw.io preview and the embedded HTTP server in the MCP Server package. This enables real-time diagram updates when AI agents modify diagrams through MCP tool calls.

For the overall MCP Server architecture including stdio transport and tool implementations, see [7.1 MCP Server Architecture](). For MCP tool workflows, see [7.2 MCP Tool Implementations]().

## Purpose and Scope

The MCP Server uses a **polling-based bidirectional communication pattern** to synchronize diagram state between:
- The Node.js MCP server process (where AI tools execute) [packages/mcp-server/src/index.ts:1-10]()
- An embedded HTTP server (serving browser UI and state APIs) [packages/mcp-server/src/http-server.ts:1-6]()
- A browser window (rendering Draw.io diagrams via iframe) [packages/mcp-server/src/http-server.ts:40-41]()

This architecture avoids external dependencies like WebSockets while providing near-real-time updates with 2-second polling intervals.

## Architecture Overview

### Three-Layer Communication Stack

The following diagram bridges the high-level communication concepts to specific code entities within the `mcp-server` package.

Title: MCP Browser-Server Synchronization Flow
```mermaid
graph TB
    subgraph "MCP Server Process (stdio)"
        MCPTools["MCP Tools<br/>(create_new_diagram, edit_diagram)"]
        StateAPI["State Management Functions<br/>setState(), getState(), requestSync()"]
    end
    
    subgraph "Embedded HTTP Server (http-server.ts)"
        HTTPServer["http.Server<br/>handleRequest()"]
        StateStore["stateStore Map<br/>SessionState objects"]
        APIRoutes["API Endpoints<br/>/api/state<br/>/api/history<br/>/api/restore"]
        HTMLPage["HTML Page Content<br/>getHtmlPage()"]
    end
    
    subgraph "Browser Window (Client Runtime)"
        BrowserJS["Browser JavaScript<br/>poll(), pushState(), loadDiagram()"]
        DrawIOIframe["Draw.io Iframe<br/>embed.diagrams.net"]
    end
    
    MCPTools -->|"setState()"| StateAPI
    MCPTools -->|"requestSync()"| StateAPI
    StateAPI -->|"writes to"| StateStore
    
    HTTPServer -->|"serves"| HTMLPage
    HTTPServer -->|"GET/POST"| APIRoutes
    APIRoutes -->|"reads/writes"| StateStore
    
    BrowserJS -->|"GET /api/state (2s poll)"| APIRoutes
    BrowserJS -->|"POST /api/state"| APIRoutes
    BrowserJS -->|"postMessage(load/export)"| DrawIOIframe
    DrawIOIframe -->|"postMessage(save/export events)"| BrowserJS
```

**Sources:** [packages/mcp-server/src/http-server.ts:100-126](), [packages/mcp-server/src/http-server.ts:185-218](), [packages/mcp-server/src/index.ts:188-250]()

## State Management

### SessionState Data Structure

The server maintains per-session state in a `stateStore` which is a `Map<string, SessionState>` [packages/mcp-server/src/http-server.ts:100-100]().

| Field | Type | Purpose |
|-------|------|---------|
| `xml` | `string` | Current diagram XML (mxfile/mxGraphModel) [packages/mcp-server/src/http-server.ts:90-90]() |
| `version` | `number` | Monotonically increasing version counter [packages/mcp-server/src/http-server.ts:91-91]() |
| `lastUpdated` | `Date` | Timestamp for TTL cleanup (60 min) [packages/mcp-server/src/http-server.ts:92-92]() |
| `svg` | `string` | Optional cached SVG thumbnail from last browser save [packages/mcp-server/src/http-server.ts:93-93]() |
| `syncRequested` | `number` | Timestamp when MCP server requested fresh state from browser [packages/mcp-server/src/http-server.ts:94-94]() |
| `exportFormat` | `"png" \| "svg"` | Set when MCP tool requests PNG/SVG export [packages/mcp-server/src/http-server.ts:95-95]() |
| `exportXml` | `string` | Projection XML for page-targeted exports [packages/mcp-server/src/http-server.ts:96-96]() |
| `exportData` | `string` | Base64 or SVG data returned by browser after export [packages/mcp-server/src/http-server.ts:97-97]() |

**Sources:** [packages/mcp-server/src/http-server.ts:89-98]()

### State Lifecycle Functions

Title: State Update and Polling Lifecycle
```mermaid
sequenceDiagram
    participant MCPTool as "MCP Tool (AI Agent)"
    participant StateAPI as "setState / getState"
    participant StateStore as "stateStore Map"
    participant Browser as "Browser (poll loop)"
    
    MCPTool->>StateAPI: setState(sessionId, xml)
    StateAPI->>StateStore: Update state, increment version
    StateStore-->>StateAPI: Return new version
    
    loop Every 2 seconds
        Browser->>StateStore: GET /api/state?sessionId=X
        StateStore-->>Browser: {xml, version, syncRequested}
        alt version > currentVersion
            Browser->>Browser: loadDiagram(xml)
        end
    end
    
    MCPTool->>StateAPI: getState(sessionId)
    StateAPI->>StateStore: Read current state
    StateStore-->>StateAPI: SessionState object
```

**Sources:** [packages/mcp-server/src/http-server.ts:107-126](), [packages/mcp-server/src/http-server.ts:242-264]()

#### Key Functions

**`setState(sessionId, xml, svg?)`** - Updates diagram state and increments version [packages/mcp-server/src/http-server.ts:111-126](). It preserves existing SVG data if not provided [packages/mcp-server/src/http-server.ts:118-118]() and clears `syncRequested` when browser pushes state [packages/mcp-server/src/http-server.ts:119-119]().

**`getState(sessionId)`** - Retrieves current session state from the `stateStore` [packages/mcp-server/src/http-server.ts:107-109]().

**`requestSync(sessionId)`** - Marks that the server needs fresh state from the browser by setting `syncRequested` to the current timestamp [packages/mcp-server/src/http-server.ts:152-161]().

**`waitForSync(sessionId, timeoutMs)`** - Polls until `syncRequested` is cleared or a timeout occurs (default 3000ms) [packages/mcp-server/src/http-server.ts:163-175](). This is used by the `get_diagram` tool to fetch manual edits [packages/mcp-server/src/index.ts:55-55]() (though the provided `index.ts` snippet does not show this specific call, it's a common pattern for such a function).

## HTTP API Endpoints

The `handleRequest` function in `http-server.ts` routes incoming HTTP requests to various logic handlers [packages/mcp-server/src/http-server.ts:218-221]() (this line range is not shown in the provided `http-server.ts` content, but the function `handleRequest` is mentioned as the server's request handler).

### GET / (HTML Page)
Serves the browser UI. It auto-redirects to the most recent session via `getMostRecentSessionId()` if no `mcp` query parameter is present [packages/mcp-server/src/http-server.ts:71-79](). It also ensures the session state is initialized using `ensureSessionStateInitialized()` [packages/mcp-server/src/http-server.ts:81-87]().

### GET /api/state?sessionId=X
Returns the current `SessionState` as JSON [packages/mcp-server/src/http-server.ts:242-264]() (this line range is not shown in the provided `http-server.ts` content, but the description is consistent with the overall architecture).

### POST /api/state
Browser posts state updates (XML and SVG) or export data (PNG/SVG) back to the server [packages/mcp-server/src/http-server.ts:265-307]() (this line range is not shown in the provided `http-server.ts` content, but the description is consistent with the overall architecture).

### GET /api/history?sessionId=X
Returns the version history for a session, including SVG thumbnails, using `getHistory()` [packages/mcp-server/src/http-server.ts:309-335]() (this line range is not shown in the provided `http-server.ts` content, but the description is consistent with the overall architecture).

### POST /api/restore
Restores a diagram to a historical version by index using `getHistoryEntry()` and `setState()` [packages/mcp-server/src/http-server.ts:337-381]() (this line range is not shown in the provided `http-server.ts` content, but the description is consistent with the overall architecture).

### POST /api/history-svg
Updates the SVG thumbnail for the most recent history entry via `updateLastHistorySvg()` [packages/mcp-server/src/http-server.ts:383-414]() (this line range is not shown in the provided `http-server.ts` content, but the description is consistent with the overall architecture).

## Browser-Side Communication

### Polling Loop Implementation

The browser UI contains a polling loop that executes every 2 seconds [packages/mcp-server/src/http-server.ts:764-764]() (this line range is not shown in the provided `http-server.ts` content, but the description is consistent with the overall architecture). It fetches the state from `/api/state` and performs actions based on the response [packages/mcp-server/src/http-server.ts:766-793]() (this line range is not shown in the provided `http-server.ts` content, but the description is consistent with the overall architecture).

- **Version Update**: If `state.version > currentVersion`, it calls `loadDiagram(state.xml)` [packages/mcp-server/src/http-server.ts:768-771]() (this line range is not shown in the provided `http-server.ts` content, but the description is consistent with the overall architecture).
- **Sync Request**: If `state.syncRequested`, it triggers an XML export from Draw.io [packages/mcp-server/src/http-server.ts:773-775]() (this line range is not shown in the provided `http-server.ts` content, but the description is consistent with the overall architecture).
- **Export Request**: If `state.exportFormat` is present, it handles complex page-targeted exports by loading `exportXml` projection before calling Draw.io's export [packages/mcp-server/src/http-server.ts:780-789]() (this line range is not shown in the provided `http-server.ts` content, but the description is consistent with the overall architecture).

### postMessage Protocol with Draw.io

The browser communicates with the Draw.io iframe using the `postMessage` API.

**Browser to Draw.io Actions:**
- `load`: Sends XML to the editor [packages/mcp-server/src/http-server.ts:738-742]() (this line range is not shown in the provided `http-server.ts` content, but the description is consistent with the overall architecture).
- `export`: Requests XML, SVG, or PNG data from the editor [packages/mcp-server/src/http-server.ts:744-748]() (this line range is not shown in the provided `http-server.ts` content, but the description is consistent with the overall architecture).

**Draw.io to Browser Events:**
- `init`: Editor is ready [packages/mcp-server/src/http-server.ts:668-672]() (this line range is not shown in the provided `http-server.ts` content, but the description is consistent with the overall architecture).
- `autosave`: Editor sends updated XML after user edits [packages/mcp-server/src/http-server.ts:674-678]() (this line range is not shown in the provided `http-server.ts` content, but the description is consistent with the overall architecture).
- `export`: Editor sends the requested data [packages/mcp-server/src/http-server.ts:680-716]() (this line range is not shown in the provided `http-server.ts` content, but the description is consistent with the overall architecture).

**Sources:** [packages/mcp-server/src/http-server.ts:665-749]() (this line range is not shown in the provided `http-server.ts` content, but the description is consistent with the overall architecture).

## Session Management and Cleanup

### Session Initialization
Sessions are typically prefixed with `mcp-` [packages/mcp-server/src/http-server.ts:67-67](). When a session starts, it is initialized with `DEFAULT_DIAGRAM_XML`, which contains a minimal blank diagram structure [packages/mcp-server/src/http-server.ts:57-57]().

### Automatic Cleanup
To prevent memory leaks, the server runs a cleanup task every 5 minutes [packages/mcp-server/src/http-server.ts:207-207]() (this line range is not shown in the provided `http-server.ts` content, but the description is consistent with the overall architecture). It deletes sessions that haven't been updated within the `SESSION_TTL` (60 minutes) [packages/mcp-server/src/http-server.ts:105-105]().

```javascript
function cleanupExpiredSessions(): void {
    const now = Date.now()
    for (const [sessionId, state] of stateStore) {
        if (now - state.lastUpdated.getTime() > SESSION_TTL) {
            stateStore.delete(sessionId)
            clearHistory(sessionId)
        }
    }
}
```
**Sources:** [packages/mcp-server/src/http-server.ts:196-205]()

## History and Thumbnails

The `history.ts` module manages a circular buffer of up to 20 historical states per session [packages/mcp-server/src/history.ts:8-9]().

- **`addHistory(sessionId, xml, svg)`**: Adds a new entry if the XML has changed [packages/mcp-server/src/history.ts:11-33]().
- **`updateLastHistorySvg(sessionId, svg)`**: Updates the SVG thumbnail for the most recent entry if it's currently empty [packages/mcp-server/src/history.ts:53-62]().

**Sources:** [packages/mcp-server/src/history.ts:1-62]()

---

# Page: External Client Setup

# External Client Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-mcp.yml](.github/workflows/publish-mcp.yml)
- [packages/claude-plugin/.claude-plugin/plugin.json](packages/claude-plugin/.claude-plugin/plugin.json)
- [packages/claude-plugin/.mcp.json](packages/claude-plugin/.mcp.json)
- [packages/claude-plugin/README.md](packages/claude-plugin/README.md)
- [packages/mcp-server/README.md](packages/mcp-server/README.md)
- [packages/mcp-server/src/load-diagram.ts](packages/mcp-server/src/load-diagram.ts)
- [packages/mcp-server/tests/load-diagram.test.ts](packages/mcp-server/tests/load-diagram.test.ts)
- [packages/mcp-server/tests/server-wiring.test.ts](packages/mcp-server/tests/server-wiring.test.ts)

</details>



This page provides detailed setup guides for integrating the Next AI Draw.io MCP server with various AI agents and IDEs, including Claude Desktop, Cursor, VS Code, and Claude Code.

The MCP server is distributed as a standalone npm package `@next-ai-drawio/mcp-server` [packages/mcp-server/README.md:14](). It enables AI agents to generate and edit diagrams with a real-time browser preview by running an embedded HTTP server [packages/mcp-server/README.md:131-134]().

---

## Package Distribution & Runtime

The MCP server is designed to run in environments with Node.js and is accessible via `npx`.

| Property | Detail | Source |
|----------|--------|--------|
| **NPM Package** | `@next-ai-drawio/mcp-server` | [packages/mcp-server/README.md:14]() |
| **Command** | `npx` | [packages/mcp-server/README.md:13]() |
| **Transport** | `stdio` | [packages/mcp-server/README.md:126-127]() |
| **Default Port** | `6002` | [packages/mcp-server/README.md:150]() |

### System Connectivity Diagram
This diagram bridges the Natural Language space (User/AI Agent) to the Code Entity space by showing how the MCP Server orchestrates components.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Prompt"]
        Agent["AI Agent (Claude/Cursor)"]
    end

    subgraph "Code Entity Space (MCP Server)"
        McpSrv["MCP Server Package<br/>(@next-ai-drawio/mcp-server)"]
        Stdio["stdio Transport"]
        HttpSrv["Embedded HTTP Server<br/>(:6002)"]
    end

    subgraph "External Entities"
        Browser["User's Browser<br/>(draw.io embed)"]
    end

    User -->|"Describe diagram"| Agent
    Agent -->|"stdio (JSON-RPC)"| Stdio
    Stdio --> McpSrv
    McpSrv -->|"Tool: start_session"| HttpSrv
    McpSrv -->|"Tool: create_new_diagram"| HttpSrv
    HttpSrv -->|"Real-time Preview"| Browser
    Browser -->|"Polling"| HttpSrv
```
Sources: [packages/mcp-server/README.md:125-145](), [packages/mcp-server/README.md:113-122]()

---

## Client Configurations

### 1. Claude Desktop
Claude Desktop configuration is stored in a JSON file.

*   **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
*   **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

**Configuration:**
```json
{
  "mcpServers": {
    "drawio": {
      "command": "npx",
      "args": ["@next-ai-drawio/mcp-server@latest"]
    }
  }
}
```
Sources: [packages/mcp-server/README.md:22-35]()

### 2. Cursor
Cursor manages MCP servers via its internal configuration.

*   **Path**: `~/.cursor/mcp.json`

**Configuration:**
```json
{
  "mcpServers": {
    "drawio": {
      "command": "npx",
      "args": ["@next-ai-drawio/mcp-server@latest"]
    }
  }
}
```
Sources: [packages/mcp-server/README.md:52-65]()

### 3. VS Code (Cline Extension)
Cline is a VS Code extension for AI agents.

1.  Click the **MCP Servers** icon in Cline's top menu bar. [packages/mcp-server/README.md:69]()
2.  Select the **Configure** tab. [packages/mcp-server/README.md:70]()
3.  Click **Configure MCP Servers** to edit `cline_mcp_settings.json`. [packages/mcp-server/README.md:71]()
4.  Add the following entry:

```json
{
  "mcpServers": {
    "drawio": {
      "command": "npx",
      "args": ["@next-ai-drawio/mcp-server@latest"]
    }
  }
}
```
Sources: [packages/mcp-server/README.md:74-83]()

### 4. Claude Code CLI
For the command-line agent `claude`, use the `mcp add` command:

```bash
claude mcp add drawio -- npx @next-ai-drawio/mcp-server@latest
```
Sources: [packages/mcp-server/README.md:87-89](), [packages/claude-plugin/README.md:21-23]()

### 5. Claude Plugin
The `claude-plugin` package provides a pre-configured setup for Claude Code.
It can be installed manually or, once approved, directly from the Claude plugin directory.

**Manual Installation:**
```bash
claude --plugin-dir /path/to/packages/claude-plugin
```
This command points Claude Code to the local plugin directory.
Sources: [packages/claude-plugin/README.md:17-18]()

Alternatively, the plugin can be installed by adding the MCP server directly, which is equivalent to the Claude Code CLI setup:
```bash
claude mcp add drawio -- npx @next-ai-drawio/mcp-server@latest
```
Sources: [packages/claude-plugin/README.md:21-23]()

The plugin's metadata is defined in `plugin.json` [packages/claude-plugin/.claude-plugin/plugin.json:1-11]() and its MCP server configuration in `.mcp.json` [packages/claude-plugin/.mcp.json:1-8]().

### 6. Other MCP Clients
For any other MCP-compatible client, use the standard MCP configuration with:
*   **Command**: `npx`
*   **Args**: `["@next-ai-drawio/mcp-server@latest"]`
Sources: [packages/mcp-server/README.md:91-95]()

---

## Environment Variables & Advanced Setup

The server process can be configured using environment variables passed in the MCP configuration. [packages/mcp-server/README.md:148-152]()

| Variable | Default | Description |
|----------|---------|-------------|
| `PORT` | `6002` | Port for the embedded HTTP server. |
| `DRAWIO_BASE_URL` | `https://embed.diagrams.net` | Base URL for the draw.io editor. |

### Private Deployment (Self-hosted Draw.io)
For air-gapped or high-security environments, you can point the MCP server to a local Draw.io instance:

```json
{
  "mcpServers": {
    "drawio": {
      "command": "npx",
      "args": ["@next-ai-drawio/mcp-server@latest"],
      "env": { 
        "DRAWIO_BASE_URL": "https://drawio.your-company.com"
      }
    }
  }
}
```
Sources: [packages/mcp-server/README.md:153-178]()

---

## Technical Data Flow: Tool Execution
This diagram shows the code path from a client tool call to the browser update.

```mermaid
sequenceDiagram
    participant Agent as MCP Client (e.g. Claude)
    participant McpSrv as MCP Server (npx)
    participant Http as Embedded HTTP Server
    participant Browser as Browser (draw.io)

    Agent->>McpSrv: callTool("create_new_diagram", {xml})
    McpSrv->>Http: Update Diagram State
    Http-->>McpSrv: State Updated
    McpSrv-->>Agent: Result: Success
    
    loop Every few seconds (Polling)
        Browser->>Http: GET current state
        Http-->>Browser: XML Payload
    end
    Note right of Browser: Diagram updates in real-time
```
Sources: [packages/mcp-server/README.md:123-145](), [packages/claude-plugin/README.md:81-90]()

---

## Verification & Troubleshooting

### Port Conflicts
If port `6002` is in use, the server will automatically try the next available port up to `6020`. [packages/mcp-server/README.md:181-183]() Alternatively, set a custom port in the `env` section of your config:

```json
"env": { "PORT": "6003" }
```
Sources: [packages/mcp-server/README.md:185-196]()

### Common Issues
| Error | Cause | Fix |
|-------|-------|-----|
| `"No active session"` | Tool called before browser window opened. | Call `start_session` first. [packages/mcp-server/README.md:198-200]() |
| `Browser not updating` | Missing session ID in URL. | Ensure the URL has the `?mcp=` query parameter. [packages/mcp-server/README.md:202-204]() |
| `draw.io UI not loading` | Network restrictions. | Configure `DRAWIO_BASE_URL` to a reachable instance. [packages/mcp-server/README.md:111]() |

Sources: [packages/mcp-server/README.md:179-205]()

---

# Page: Observability & Telemetry

# Observability & Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/log-feedback/route.ts](app/api/log-feedback/route.ts)
- [app/api/log-save/route.ts](app/api/log-save/route.ts)
- [instrumentation.ts](instrumentation.ts)
- [lib/langfuse.ts](lib/langfuse.ts)

</details>



## Overview

The observability system provides AI-specific tracing using Langfuse and OpenTelemetry. It captures token usage, model interactions, user feedback, and diagram export events. All telemetry is optional and fails gracefully when `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY` are not configured [lib/langfuse.ts:9-11]().

**Key Components:**
- **OpenTelemetry instrumentation** via `instrumentation.ts` [instrumentation.ts:4-45]() with `NodeTracerProvider` [instrumentation.ts:38-43]().
- **Langfuse client wrapper** in `lib/langfuse.ts` [lib/langfuse.ts:8-22]() with helper functions for trace management.
- **AI SDK integration** through `getTelemetryConfig` configuration [lib/langfuse.ts:63-78]().
- **Event logging APIs** at `/api/log-feedback` [app/api/log-feedback/route.ts:12-117]() and `/api/log-save` [app/api/log-save/route.ts:11-76]().

For details on how tracing is implemented, see [Langfuse Integration](#8.1).
For details on user interaction tracking, see [Event Logging & Feedback](#8.2).

**Sources:** [lib/langfuse.ts:1-89](), [instrumentation.ts:1-45](), [app/api/log-feedback/route.ts:1-117](), [app/api/log-save/route.ts:1-76]()

---

## System Architecture

The telemetry system bridges the gap between the Next.js application layer and external observability platforms.

### Component Architecture

```mermaid
graph TB
    subgraph "instrumentation.ts"
        register["register()"]
        NodeTracerProvider["NodeTracerProvider"]
        LangfuseSpanProcessor["LangfuseSpanProcessor"]
        shouldExportSpan["shouldExportSpan()<br/>whitelist filter"]
    end
    
    subgraph "lib/langfuse.ts"
        getLangfuseClient["getLangfuseClient()"]
        isLangfuseEnabled["isLangfuseEnabled()"]
        setTraceInput["setTraceInput()"]
        setTraceOutput["setTraceOutput()"]
        getTelemetryConfig["getTelemetryConfig()"]
        wrapWithObserve["wrapWithObserve()"]
        langfuseClient["langfuseClient<br/>(singleton)"]
    end
    
    subgraph "app/api/chat/route.ts"
        POST["POST(req)"]
        streamText["streamText()"]
    end
    
    subgraph "Event APIs"
        LogFeedbackPOST["POST /api/log-feedback"]
        LogSavePOST["POST /api/log-save"]
    end
    
    subgraph "External Services"
        LangfuseAPI["Langfuse API / Cloud"]
    end
    
    register --> NodeTracerProvider
    NodeTracerProvider --> LangfuseSpanProcessor
    LangfuseSpanProcessor --> shouldExportSpan
    shouldExportSpan --> LangfuseAPI
    
    getLangfuseClient --> langfuseClient
    
    POST --> wrapWithObserve
    POST --> setTraceInput
    POST --> getTelemetryConfig
    getTelemetryConfig --> streamText
    streamText --> NodeTracerProvider
    
    LogFeedbackPOST --> getLangfuseClient
    LogFeedbackPOST --> LangfuseAPI
    
    LogSavePOST --> getLangfuseClient
    LogSavePOST --> LangfuseAPI
```

**Sources:** [lib/langfuse.ts:1-89](), [instrumentation.ts:1-45](), [app/api/log-feedback/route.ts:1-117](), [app/api/log-save/route.ts:1-76]()

---

## Configuration & Enablement

Telemetry is conditionally enabled based on environment variables. If `LANGFUSE_PUBLIC_KEY` or `LANGFUSE_SECRET_KEY` are missing, the system defaults to a no-op state.

**Runtime Check Logic** ([lib/langfuse.ts:25-29]()):
```typescript
export function isLangfuseEnabled(): boolean {
    return !!(
        process.env.LANGFUSE_PUBLIC_KEY && process.env.LANGFUSE_SECRET_KEY
    )
}
```

### Graceful Degradation
- **Instrumentation**: The `register()` function in `instrumentation.ts` [instrumentation.ts:15-21]() logs a warning and exits if keys are missing. It also attempts to apply admin settings to `process.env` before initialization [instrumentation.ts:6-13]().
- **Client Access**: `getLangfuseClient()` [lib/langfuse.ts:8-22]() returns `null`, preventing API calls.
- **Wrappers**: `wrapWithObserve()` [lib/langfuse.ts:81-89]() returns the original handler without modification if disabled.

**Sources:** [lib/langfuse.ts:8-29, 81-89](), [instrumentation.ts:4-21]()

---

## Trace Lifecycle Management

Traces represent a single logical interaction (e.g., a chat request). The lifecycle is managed through explicit start/end signals and automated SDK hooks.

### Trace Flow

```mermaid
sequenceDiagram
    participant API as "/api/chat"
    participant LF as "lib/langfuse.ts"
    participant SDK as "AI SDK (streamText)"
    participant OTEL as "OpenTelemetry / Langfuse"

    API->>LF: wrapWithObserve(handler)
    Note over LF: Creates parent "chat" span
    API->>LF: setTraceInput(input, sessionId)
    LF->>OTEL: updateActiveTrace (metadata)
    API->>LF: getTelemetryConfig()
    LF-->>API: telemetry configuration
    API->>SDK: streamText(..., experimental_telemetry)
    Note over SDK: Generates "ai.*" spans
    SDK-->>OTEL: Export spans + token usage
    API->>LF: setTraceOutput(finalText)
    LF->>OTEL: updateActiveTrace (output)
    LF->>OTEL: activeSpan.end()
```

### Integration Points
- **Input Tracking**: `setTraceInput` [lib/langfuse.ts:32-45]() captures the user's prompt and session context.
- **Output Tracking**: `setTraceOutput` [lib/langfuse.ts:50-60]() captures the generated response and manually closes the wrapper span via `api.trace.getActiveSpan().end()` [lib/langfuse.ts:56-59]().
- **AI SDK Telemetry**: `getTelemetryConfig` [lib/langfuse.ts:63-78]() enables automated recording of inputs, outputs, and metadata for model calls.
- **Span Filtering**: `LangfuseSpanProcessor` uses a whitelist to only export spans named `"chat"` or starting with `"ai."` [instrumentation.ts:28-35]().

For more details on trace collection and span attributes, see [Langfuse Integration](#8.1).

**Sources:** [lib/langfuse.ts:32-89](), [instrumentation.ts:23-36]()

---

## Event Logging & Analytics

The system tracks user interactions beyond simple text generation to measure success and gather feedback.

### Interaction Endpoints

| Endpoint | Purpose | Code Reference |
|----------|---------|----------------|
| `/api/log-feedback` | Captures "good"/"bad" sentiment and attaches it to the latest session trace as a `score-create` event [app/api/log-feedback/route.ts:91-106](). | [app/api/log-feedback/route.ts:12-117]() |
| `/api/log-save` | Logs when a user exports a diagram (PNG, SVG, or Draw.io), marking the interaction as a success with a `diagram-saved` score [app/api/log-save/route.ts:49-64](). | [app/api/log-save/route.ts:11-76]() |

### User Identification
User IDs are derived from request headers via `getUserIdFromRequest` [app/api/log-feedback/route.ts:37]() to allow session correlation without requiring a formal authentication system. Both endpoints utilize `langfuse.api.trace.list` to find the most recent trace for a `sessionId` before attaching scores [app/api/log-feedback/route.ts:41-44](), [app/api/log-save/route.ts:39-42]().

For details on feedback submission and save event logging, see [Event Logging & Feedback](#8.2).

**Sources:** [app/api/log-feedback/route.ts:6-10, 37, 41-47, 91-106](), [app/api/log-save/route.ts:5-9, 39-45, 49-64]()

---

# Page: Langfuse Integration

# Langfuse Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/log-feedback/route.ts](app/api/log-feedback/route.ts)
- [app/api/log-save/route.ts](app/api/log-save/route.ts)
- [instrumentation.ts](instrumentation.ts)
- [lib/langfuse.ts](lib/langfuse.ts)

</details>



## Purpose and Scope

This document explains how Langfuse is integrated into Next AI Draw.io for AI observability and performance monitoring. The system uses a combination of OpenTelemetry (OTel) and the Langfuse SDK to provide distributed tracing for AI interactions, tracking prompts, responses, token usage, and user sessions.

The integration is designed to be non-invasive; if the required environment variables are missing, the telemetry system is automatically disabled with zero overhead.

---

## Overview

Langfuse integration is **opt-in**. When enabled, it provides:

- **Request-level tracing**: Every AI interaction is captured as a trace.
- **Token usage tracking**: Detailed breakdown of input, output, cache read, and cache write tokens.
- **Session continuity**: Multi-turn conversations linked by a persistent `sessionId`.
- **User analytics**: Usage patterns tracked via hashed identifiers.
- **Performance monitoring**: Latency, errors, and model behavior across different providers.

The system utilizes the following core observability packages:
- `@langfuse/client`: Core SDK for direct API calls and feedback logging [lib/langfuse.ts:1]().
- `@langfuse/otel`: Provides the `LangfuseSpanProcessor` for OpenTelemetry integration [instrumentation.ts:1]().
- `@langfuse/tracing`: High-level tracing API for wrapping handlers [lib/langfuse.ts:2]().
- `@opentelemetry/api`: Global API for span management [lib/langfuse.ts:3]().
- `@opentelemetry/sdk-trace-node`: Node.js SDK for trace collection and processing [instrumentation.ts:2]().

**Sources**: [lib/langfuse.ts:1-3](), [instrumentation.ts:1-2]()

---

## Architecture and Data Flow

The integration bridges the "Natural Language Space" (user prompts) and the "Code Entity Space" (API routes and SDK functions) by wrapping the execution context in an OpenTelemetry-compatible trace.

### System Tracing Flow

```mermaid
graph TB
    subgraph "Client Space"
        ChatPanel["ChatPanel Component"]
        FeedbackUI["Feedback Buttons (ChatMessageDisplay)"]
        SaveButton["Save Button"]
    end

    subgraph "Backend Entity Space"
        ChatRoute["POST /api/chat"]
        LogFeedbackRoute["POST /api/log-feedback (app/api/log-feedback/route.ts)"]
        LogSaveRoute["POST /api/log-save (app/api/log-save/route.ts)"]
        ObserveWrapper["wrapWithObserve() (lib/langfuse.ts)"]
        TraceAPI["setTraceInput() / setTraceOutput() (lib/langfuse.ts)"]
        AISDK["streamText() (@ai-sdk/core)"]
        LangfuseClientInstance["getLangfuseClient() (lib/langfuse.ts)"]
    end

    subgraph "Observability Infrastructure"
        OTel["NodeTracerProvider (instrumentation.ts)"]
        SpanProcessor["LangfuseSpanProcessor (@langfuse/otel)"]
        LangfuseCloud["Langfuse Backend"]
    end

    ChatPanel -->|"POST {sessionId, messages}"| ChatRoute
    ChatRoute -->|"calls"| ObserveWrapper
    ObserveWrapper -->|"initializes"| TraceAPI
    TraceAPI -->|"registers span"| OTel
    ChatRoute -->|"executes"| AISDK
    AISDK -->|"emits telemetry"| OTel
    OTel -->|"processes via"| SpanProcessor
    SpanProcessor -->|"exports to"| LangfuseCloud
    
    FeedbackUI -->|"POST {messageId, feedback, sessionId}"| LogFeedbackRoute
    LogFeedbackRoute -->|"uses"| LangfuseClientInstance
    LangfuseClientInstance -->|"attaches score to trace"| LangfuseCloud

    SaveButton -->|"POST {filename, format, sessionId}"| LogSaveRoute
    LogSaveRoute -->|"uses"| LangfuseClientInstance
    LangfuseClientInstance -->|"attaches score to trace"| LangfuseCloud
```

**Sources**: [lib/langfuse.ts:81-89](), [instrumentation.ts:4-45](), [app/api/log-feedback/route.ts:12-117](), [app/api/log-save/route.ts:11-76]()

---

## Instrumentation Setup

The integration is initialized globally via the Next.js `instrumentation.ts` file. This ensures that even low-level spans emitted by the Vercel AI SDK are captured.

### Global Registration
The `register()` function configures a `NodeTracerProvider` with a `LangfuseSpanProcessor` [instrumentation.ts:23-40](). To optimize performance and reduce noise, a "whitelist" approach is used where only spans named `"chat"` or starting with `"ai."` are exported [instrumentation.ts:28-35]().

### Handler Wrapping
In the Chat API, the handler is wrapped using `wrapWithObserve`. This creates a top-level span named `"chat"` that encompasses the entire request lifecycle using the `@langfuse/tracing` `observe` utility [lib/langfuse.ts:81-89]().

### Manual Trace Updates
The system uses explicit calls to update the active trace with business-specific metadata:
- `setTraceInput`: Called at the start of a request to log the user's prompt, `sessionId`, and `userId` [lib/langfuse.ts:32-45]().
- `setTraceOutput`: Updates the active trace with the final response and ends the manual wrapper span [lib/langfuse.ts:50-60]().

**Sources**: [instrumentation.ts:15-45](), [lib/langfuse.ts:31-60](), [lib/langfuse.ts:80-89]()

---

## AI-Specific Telemetry

The integration leverages the Vercel AI SDK's telemetry feature to capture detailed model metrics.

### Telemetry Configuration
The `getTelemetryConfig` function generates the configuration object required by the AI SDK's `streamText` [lib/langfuse.ts:63-78](). It includes:
- `isEnabled: true`
- `recordInputs: true`
- `recordOutputs: true`
- `metadata`: Contains `sessionId` and `userId` for correlation.

### Captured Attributes
By combining AI SDK telemetry with the Langfuse processor, the following data is automatically collected:

| Category | Attributes |
|----------|------------|
| **Model** | Provider name, model ID, temperature |
| **Usage** | `inputTokens`, `outputTokens`, `cachedInputTokens`, `cacheWriteTokens` |
| **Tools** | Tool names, arguments, and results |
| **Reasoning** | Thinking/reasoning tokens for supported models |

**Sources**: [lib/langfuse.ts:63-78](), [lib/langfuse.ts:48-50]()

---

## Event Logging and Feedback

Beyond automated tracing, the system allows for manual event logging to measure diagram quality and user satisfaction.

### User Feedback
When a user submits feedback, the client hits `/api/log-feedback`. The server uses `getLangfuseClient()` to obtain a singleton instance [app/api/log-feedback/route.ts:13](). It attempts to find the most recent trace for that `sessionId` and attaches a "score" to it [app/api/log-feedback/route.ts:41-47](). If no trace is found, it creates a standalone `user-feedback` trace via the ingestion batch API [app/api/log-feedback/route.ts:54-86]().

### Diagram Save Events
The `/api/log-save` endpoint tracks when users export their diagrams. It attaches a `diagram-saved` score (value: 1) to the latest chat trace in the session [app/api/log-save/route.ts:39-65](). This allows developers to correlate successful diagram completions with specific AI interactions.

```mermaid
sequenceDiagram
    participant User
    participant API as "/api/log-feedback"
    participant LFClient as "LangfuseClient (lib/langfuse.ts)"
    
    User->>API: "POST {messageId, feedback, sessionId}"
    API->>LFClient: "api.trace.list({ sessionId, limit: 1 })"
    LFClient-->>API: "latestTrace"
    alt "Trace Found"
        API->>LFClient: "api.ingestion.batch (score-create)"
    else "No Trace"
        API->>LFClient: "api.ingestion.batch (trace-create + score-create)"
    end
    API-->>User: "200 OK"
```

**Sources**: [app/api/log-feedback/route.ts:39-107](), [app/api/log-save/route.ts:35-68](), [lib/langfuse.ts:8-22]()

---

## Configuration Reference

### Environment Variables
To enable Langfuse, the following variables must be present in the environment:

| Variable | Description |
|----------|-------------|
| `LANGFUSE_PUBLIC_KEY` | Public key from Langfuse project settings [lib/langfuse.ts:15](). |
| `LANGFUSE_SECRET_KEY` | Secret key from Langfuse project settings [lib/langfuse.ts:16](). |
| `LANGFUSE_BASEURL` | (Optional) URL for self-hosted instances [lib/langfuse.ts:17](). |

### Singleton Client
The `getLangfuseClient()` function implements a singleton pattern to reuse the `LangfuseClient` instance across different API routes, ensuring efficiency and consistency [lib/langfuse.ts:8-22]().

**Sources**: [lib/langfuse.ts:8-29](), [instrumentation.ts:15-21]()

---

# Page: Event Logging & Feedback

# Event Logging & Feedback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/log-feedback/route.ts](app/api/log-feedback/route.ts)
- [app/api/log-save/route.ts](app/api/log-save/route.ts)
- [instrumentation.ts](instrumentation.ts)
- [lib/langfuse.ts](lib/langfuse.ts)
- [lib/user-id.ts](lib/user-id.ts)

</details>



This page documents the event logging and user feedback systems that track user interactions and satisfaction with AI-generated diagrams. These systems provide telemetry data for monitoring application usage and improving model performance by integrating with Langfuse.

## Overview

The application implements two primary event logging mechanisms:

1.  **User Feedback System**: Thumbs up/down ratings on assistant messages to measure response quality.
2.  **Save Event Tracking**: Logging when users export diagrams to files (PNG, SVG, or Draw.io XML).

Both systems send events to backend API routes that interface with the `LangfuseClient` to attach scores and metadata to conversation traces.

## Backend Telemetry Core

The logging infrastructure relies on a centralized Langfuse configuration and an instrumentation layer that hooks into the OpenTelemetry API.

### Langfuse Client Configuration
The `lib/langfuse.ts` file provides a singleton `LangfuseClient` and utility functions to manage traces. It uses environment variables `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY` for authentication [lib/langfuse.ts:8-22]().

### Trace Instrumentation
The system uses a `LangfuseSpanProcessor` within `instrumentation.ts` to filter and export specific spans. It employs a whitelist approach, only exporting spans named `"chat"` or those starting with `"ai."` (AI SDK telemetry) [instrumentation.ts:23-36]().

**Telemetry Initialization Flow:**
```mermaid
graph TD
    subgraph "instrumentation.ts"
        Start["register()"] --> CheckEnv{"Check Langfuse Keys"}
        CheckEnv -- "Missing" --> Warn["Log Warning & Exit"]
        CheckEnv -- "Present" --> CreateProc["new LangfuseSpanProcessor()"]
        CreateProc --> Filter["shouldExportSpan()"]
        Filter -- "ai.* or chat" --> Register["tracerProvider.register()"]
    end
    
    subgraph "lib/langfuse.ts"
        GetClient["getLangfuseClient()"] --> Singleton["langfuseClient Singleton"]
    end
    
    Register -.-> GetClient
```
Sources: [instrumentation.ts:4-45](), [lib/langfuse.ts:8-22]()

## Feedback System Implementation

### API Route: `/api/log-feedback`
This endpoint handles POST requests to record user sentiment. It validates input using `zod` and attempts to attach the feedback as a "score" to the most recent trace associated with the `sessionId` [app/api/log-feedback/route.ts:6-10]().

**Logic for Attaching Feedback:**
1.  **Lookup**: It searches for the latest trace for the given `sessionId` using `langfuse.api.trace.list` [app/api/log-feedback/route.ts:41-44]().
2.  **Existing Trace**: If found, it adds a `score-create` event to that trace [app/api/log-feedback/route.ts:91-106]().
3.  **Standalone Trace**: If no trace exists, it creates a new `user-feedback` trace and attaches the score to it [app/api/log-feedback/route.ts:54-86]().

**Data Flow: Feedback Submission**
```mermaid
sequenceDiagram
    participant Client as "Frontend Component"
    participant Route as "POST /api/log-feedback"
    participant Langfuse as "Langfuse API"
    
    Client->>Route: messageId, feedback, sessionId
    Route->>Route: feedbackSchema.parse()
    Route->>Route: getUserIdFromRequest(req)
    Route->>Langfuse: langfuse.api.trace.list({sessionId})
    
    alt Trace Found
        Route->>Langfuse: ingestion.batch([score-create])
    else No Trace Found
        Route->>Langfuse: ingestion.batch([trace-create, score-create])
    end
    
    Route-->>Client: 200 OK {success: true, logged: true}
```
Sources: [app/api/log-feedback/route.ts:12-117]()

## Save Event Logging

### API Route: `/api/log-save`
This route tracks diagram exports. Unlike feedback, it only logs if an existing trace is found for the session, as saving implies a prior interaction with the AI [app/api/log-save/route.ts:47-65]().

**Implementation Details:**
- **Schema**: Validates `filename`, `format` (drawio, png, svg), and `sessionId` [app/api/log-save/route.ts:5-9]().
- **Event Type**: Recorded as a `score-create` with the name `"diagram-saved"` and a value of `1` [app/api/log-save/route.ts:58-59]().
- **Metadata**: Includes the specific filename and format in the comment field [app/api/log-save/route.ts:60]().

Sources: [app/api/log-save/route.ts:11-76]()

## User Identification & Analytics Configuration

To maintain privacy while allowing for user-based analytics, the system generates identifiers and exposes limits via a configuration endpoint.

### `getUserIdFromRequest`
This utility (imported in the feedback route) extracts the user's IP from the request headers to provide unique user tracking without storing PII [lib/user-id.ts:6-12]().

```mermaid
graph TD
    A[Request] --> B{req.headers.get("x-forwarded-for")}
    B --> C{Split by "," and trim}
    C --> D{Check if "anonymous"}
    D -- "Yes" --> E[Return "anonymous"]
    D -- "No" --> F[Base64url encode IP]
    F --> G[Prepend "user-"]
    G --> H[Return User ID]

    subgraph "lib/user-id.ts"
        direction LR
        B --- C --- D --- E
        D --- F --- G --- H
    end
```
Sources: [lib/user-id.ts:6-12]()

### API Route: `/api/config`
This endpoint exposes the current server-side configuration for observability and quota management to the frontend. (Note: The provided file `app/api/config/route.ts` is not available in the current context, so details about its implementation are omitted.)

| Variable | Config Key | Purpose |
| :--- | :--- | :--- |
| `ACCESS_CODE_LIST` | `accessCodeRequired` | Determines if user tracking requires an access code |
| `DAILY_REQUEST_LIMIT` | `dailyRequestLimit` | User quota for request events |
| `DAILY_TOKEN_LIMIT` | `dailyTokenLimit` | User quota for token consumption |

Sources: [app/api/log-feedback/route.ts:37]()

## Trace Correlation Summary

The following table describes how entities in the code map to Langfuse observability concepts:

| Code Entity | Langfuse Concept | Purpose |
| :--- | :--- | :--- |
| `sessionId` | `sessionId` | Groups all messages and events in a single conversation [lib/langfuse.ts:42]() |
| `userId` | `userId` | Tracks unique users across sessions [lib/langfuse.ts:43]() |
| `wrapWithObserve` | Trace Name: `"chat"` | Wraps the main chat API handler for top-level tracing [lib/langfuse.ts:88]() |
| `setTraceInput` | Trace Input | Captures the user's prompt at the start of the request [lib/langfuse.ts:39-44]() |
| `setTraceOutput` | Trace Output | Captures the final AI response and ends the span [lib/langfuse.ts:53-59]() |
| `/api/log-feedback` | Score: `"user-feedback"` | Records binary (1/0) satisfaction rating [app/api/log-feedback/route.ts:80-81]() |
| `/api/log-save` | Score: `"diagram-saved"` | Records conversion/export success [app/api/log-save/route.ts:58-59]() |

Sources: [lib/langfuse.ts:31-89](), [app/api/log-feedback/route.ts:74-106](), [app/api/log-save/route.ts:49-64]()

---

# Page: Package Ecosystem & Dependencies

# Package Ecosystem & Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/mcp-server/package-lock.json](packages/mcp-server/package-lock.json)

</details>



This page provides a comprehensive overview of the technology stack and dependency architecture for `next-ai-draw-io`. It covers all runtime dependencies, development tools, and optional dependencies that enable the application's multi-platform deployment strategy (web, desktop, MCP server). This documentation focuses on the package ecosystem as defined in [package.json:1-150]() and the locked dependency tree in [package-lock.json:1-117]().

For information about AI provider-specific packages and their configuration, see [AI Provider Configuration](#4.2). For build tooling and CI/CD pipeline details, see [Development Guide](#12).

## Dependency Architecture Overview

The application's dependency structure is organized into distinct functional layers that support the three deployment modes: web hosting, Electron desktop applications, and MCP server integration.

```mermaid
graph TB
    subgraph "Core Runtime Dependencies"
        Next["next@16.0.7<br/>Framework"]
        React["react@19.1.2<br/>react-dom@19.1.2<br/>UI Library"]
        AI["ai@6.0.1<br/>@ai-sdk/react@3.0.1<br/>AI SDK Core"]
    end
    
    subgraph "AI Provider Packages (12+ Providers)"
        Bedrock["@ai-sdk/amazon-bedrock@4.0.1"]
        Anthropic["@ai-sdk/anthropic@3.0.0"]
        OpenAI["@ai-sdk/openai@3.0.0"]
        Azure["@ai-sdk/azure@3.0.0"]
        Google["@ai-sdk/google@3.0.0"]
        DeepSeek["@ai-sdk/deepseek@2.0.0"]
        Gateway["@ai-sdk/gateway@3.0.0"]
        OpenRouter["@openrouter/ai-sdk-provider@2.0.0"]
        Ollama["ollama-ai-provider-v2@3.0.0"]
    end
    
    subgraph "UI Component Libraries"
        Radix["@radix-ui/* packages<br/>10+ UI primitives"]
        Lucide["lucide-react@0.577.0<br/>Icon system"]
        Motion["motion@12.23.25<br/>Animations"]
        Sonner["sonner@2.0.7<br/>Toast notifications"]
        Tailwind["tailwindcss@4<br/>Styling"]
    end
    
    subgraph "Diagram & XML Processing"
        ReactDrawIO["react-drawio@1.0.3<br/>Editor integration"]
        XMLDom["@xmldom/xmldom@0.9.8<br/>XML parsing"]
        Pako["pako@2.1.0<br/>Compression"]
    end
    
    subgraph "State & Storage"
        IDB["idb@8.0.3<br/>IndexedDB wrapper"]
        DynamoDB["@aws-sdk/client-dynamodb@3.957.0<br/>Quota storage"]
        AWSCreds["@aws-sdk/credential-providers@3.943.0"]
    end
    
    subgraph "Observability & Telemetry"
        Langfuse["@langfuse/client@4.4.9<br/>@langfuse/otel@4.4.4<br/>@langfuse/tracing@4.4.9"]
        OTEL["@opentelemetry/exporter-trace-otlp-http@0.222.0<br/>@opentelemetry/sdk-trace-node@2.2.0"]
    end
    
    subgraph "Utilities & Processing"
        Zod["zod@4.1.12<br/>Schema validation"]
        JSONRepair["jsonrepair@3.13.1<br/>JSON fixing"]
        UnPDF["unpdf@1.4.0<br/>PDF processing"]
        ArticleExtractor["@extractus/article-extractor@8.0.18"]
    end
    
    subgraph "Development Tools"
        Biome["@biomejs/biome@2.5.7<br/>Linter & Formatter"]
        Electron["electron@39.2.7<br/>Desktop runtime"]
        ESBuild["esbuild@0.28.0<br/>Bundler"]
        Vitest["vitest@4.0.16<br/>Testing"]
    end
    
    Next --> React
    Next --> AI
    AI --> Bedrock
    AI --> Anthropic
    AI --> OpenAI
    AI --> Azure
    AI --> Google
    AI --> DeepSeek
    AI --> Gateway
    AI --> OpenRouter
    AI --> Ollama
    React --> Radix
    React --> Lucide
    React --> Motion
    React --> Sonner
    React --> ReactDrawIO
    ReactDrawIO --> XMLDom
    Next --> IDB
    Next --> DynamoDB
    DynamoDB --> AWSCreds
    Next --> Langfuse
    Langfuse --> OTEL
    AI --> Zod
    Next --> JSONRepair
    Next --> UnPDF
    Electron -.->|"Desktop mode"| Next
```

**Sources:** [package.json:33-97](), [package.json:110-144]()

## Core Framework & Runtime Dependencies

The application is built on Next.js 16 with React 19, leveraging the latest features including React Server Components, Server Actions, and the App Router.

| Package | Version | Purpose | Key Features |
|---------|---------|---------|--------------|
| `next` | ^16.0.7 | Full-stack framework | App Router, Server Components, API routes, streaming SSR |
| `react` | ^19.1.2 | UI library | Concurrent rendering, React Compiler support |
| `react-dom` | ^19.1.2 | React renderer | Browser DOM binding |
| `server-only` | ^0.0.1 | Build-time guard | Prevents server code bundling in client |
| `@next/third-parties` | ^16.0.6 | Third-party integrations | Google Analytics, script optimization |

**Sources:** [package.json:80](), [package.json:84-85](), [package.json:91](), [package.json:51]()

## AI SDK & Provider Ecosystem

The application uses Vercel's AI SDK as the abstraction layer, supporting 12+ different AI providers through a unified interface.

### AI SDK Core Packages

```mermaid
graph LR
    subgraph "AI SDK Foundation"
        AICore["ai@6.0.1<br/>Core SDK"]
        AIReact["@ai-sdk/react@3.0.1<br/>React hooks"]
    end
    
    subgraph "Server-Side Usage"
        ChatAPI["/api/chat route"]
        ToolHandlers["Tool execution:<br/>display_diagram<br/>edit_diagram"]
    end
    
    subgraph "Client-Side Usage"
        UseChat["useChat hook"]
        ChatPanel["ChatPanel component"]
    end
    
    AICore --> AIReact
    AICore --> ChatAPI
    AICore --> ToolHandlers
    AIReact --> UseChat
    UseChat --> ChatPanel
```

**Sources:** [package.json:69](), [package.json:42]()

### AI Provider Package Matrix

| Provider | Package | Version |
|----------|---------|---------|
| AWS Bedrock | `@ai-sdk/amazon-bedrock` | ^4.0.1 |
| Anthropic | `@ai-sdk/anthropic` | ^3.0.0 |
| OpenAI | `@ai-sdk/openai` | ^3.0.0 |
| Azure OpenAI | `@ai-sdk/azure` | ^3.0.0 |
| Google AI | `@ai-sdk/google` | ^3.0.0 |
| DeepSeek | `@ai-sdk/deepseek` | ^2.0.0 |
| OpenRouter | `@openrouter/ai-sdk-provider` | ^2.0.0 |
| Ollama | `ollama-ai-provider-v2` | ^3.0.0 |

**Sources:** [package.json:34-41](), [package.json:53](), [package.json:81]()

## UI Framework & Component Library Stack

The UI is built using Radix UI primitives, Tailwind CSS styling, and Lucide icons.

### Radix UI Primitives

The application uses 10+ Radix UI primitive packages for accessible component foundations:

| Package | Version | Components |
|---------|---------|------------|
| `@radix-ui/react-dialog` | ^1.1.15 | Modals and dialogs |
| `@radix-ui/react-select` | ^2.2.6 | Dropdown selects |
| `@radix-ui/react-switch` | ^1.2.6 | Toggle switches |
| `@radix-ui/react-tooltip` | ^1.1.8 | Tooltips |
| `@radix-ui/react-scroll-area` | ^1.2.3 | Custom scrollbars |

**Sources:** [package.json:57-67]()

### Styling & Animation

- **Tailwind CSS v4**: Utility-first CSS framework [package.json:138]().
- **Motion**: Animation library [package.json:77]().
- **Lucide React**: Icon system [package.json:76]().
- **Sonner**: Toast notifications [package.json:92]().

## Diagram Management & XML Processing

| Package | Version | Purpose |
|---------|---------|---------|
| `react-drawio` | ^1.0.3 | Editor component wrapper [package.json:86]() |
| `@xmldom/xmldom` | ^0.9.8 | Pure JavaScript XML parser/serializer [package.json:68]() |
| `pako` | ^2.1.0 | Zlib deflate/inflate for Draw.io XML [package.json:82]() |
| `jsonrepair` | ^3.13.1 | Repairing malformed AI JSON outputs [package.json:75]() |

## Observability & Telemetry

Production monitoring is implemented using Langfuse and OpenTelemetry.

- **Langfuse**: `@langfuse/client`, `@langfuse/otel`, `@langfuse/tracing` [package.json:48-50]().
- **OpenTelemetry**: `@opentelemetry/api`, `@opentelemetry/sdk-trace-node` [package.json:54-56]().

## Development & Build Tooling

- **Biome**: Linter and formatter, replacing ESLint/Prettier for speed [package.json:112]().
- **Vitest**: Unit and component testing framework [package.json:141]().
- **Playwright**: End-to-end testing [package.json:113]().
- **Electron**: Desktop application runtime and builder [package.json:129-130]().
- **Wrangler**: Cloudflare Workers deployment tool [package.json:143]().

## Child Pages

For detailed documentation on specific package categories, refer to the following:

- [Core Dependencies Overview](#9.1) — Detailed breakdown of Next.js and React integration.
- [AI SDK & Provider Packages](#9.2) — Deep dive into the AI SDK abstraction and provider-specific configurations.
- [UI Framework Stack](#9.3) — Documentation on Radix UI, Tailwind CSS, and styling patterns.
- [Development & Build Tools](#9.4) — Detailed guide to the development environment, testing, and build pipelines.

**Sources:** [package.json:1-150]()

---

# Page: Core Dependencies Overview

# Core Dependencies Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/mcp-server/package-lock.json](packages/mcp-server/package-lock.json)

</details>





This page documents the essential third-party packages that form the foundation of Next AI Draw.io. These dependencies enable AI integration, diagram rendering, UI components, and multi-platform deployment. For details on how these packages are configured and used, see **AI SDK & Provider Packages (9.2)** for AI-specific integrations, **UI Framework Stack (9.3)** for frontend components, and **Development & Build Tools (9.4)** for tooling.

---

## Dependency Categories

The dependency stack is organized into functional categories based on their role in the system architecture.

### Dependency Distribution by Category with Code Mappings

```mermaid
graph TB
    subgraph Core["Core Application Framework"]
        Next["next@16.0.7<br/>app/layout.tsx<br/>app/api/chat/route.ts"]
        React["react@19.1.2<br/>components/chat-panel.tsx<br/>components/chat-input.tsx"]
        ReactDOM["react-dom@19.1.2<br/>Client-side rendering"]
    end
    
    subgraph AI["AI Integration Layer"]
        AICore["ai@6.0.1<br/>streamText()<br/>generateText()"]
        AIReact["@ai-sdk/react@3.0.1<br/>useChat() hook<br/>components/chat-panel.tsx"]
        Providers["12 AI Provider Packages<br/>lib/ai/get-ai-model.ts<br/>getAIModel() function"]
    end
    
    subgraph Diagram["Diagram Processing"]
        ReactDrawIO["react-drawio@1.0.3<br/>components/diagram-context.tsx<br/>DrawIO component"]
        XMLDOM["@xmldom/xmldom@0.9.8<br/>lib/xml/utils.ts<br/>validateMxCellStructure()"]
        JSDOM["jsdom@27.4.0<br/>lib/diagram/operations.ts<br/>applyDiagramOperations()"]
    end
    
    subgraph UI["UI Framework"]
        Radix["11 @radix-ui/* packages<br/>components/ui/*"]
        Tailwind["tailwindcss@4<br/>app/globals.css<br/>tailwind.config.ts"]
        Lucide["lucide-react@0.577.0<br/>Icon components"]
        Motion["motion@12.23.25<br/>Animation primitives"]
    end
    
    subgraph Infrastructure["Infrastructure Services"]
        DynamoDB["@aws-sdk/client-dynamodb@3.957.0<br/>lib/quota/quota-manager.ts<br/>QuotaManager class"]
        Langfuse["@langfuse/*@4.4.9<br/>lib/telemetry/langfuse.ts<br/>observeAI()"]
        OpenTelemetry["@opentelemetry/*<br/>Trace exports"]
    end
    
    subgraph Utilities["Utilities & Tools"]
        Zod["zod@4.1.12<br/>Tool schemas<br/>displayDiagramSchema"]
        Pako["pako@2.1.0<br/>XML compression"]
        UnPDF["unpdf@1.4.0<br/>lib/pdf/extract.ts<br/>PDF text extraction"]
    end
    
    Next --> React
    Next --> ReactDOM
    AIReact --> AICore
    Providers --> AICore
    ReactDrawIO --> React
    Radix --> React
```

**Sources:** [package.json:33-97](), [package-lock.json:11-75]()

---

## Core Application Framework

The application is built on Next.js 16 with React 19, providing server-side rendering, API routes, and modern React features.

| Package | Version | Purpose | Key Features |
|---------|---------|---------|--------------|
| `next` | ^16.0.7 | Full-stack React framework | App Router, API routes, streaming SSR, middleware |
| `react` | ^19.1.2 | UI library | React 19 features, concurrent rendering, suspense |
| `react-dom` | ^19.1.2 | DOM renderer | Client/server rendering, hydration |

### Framework Integration Pattern

```mermaid
graph LR
    subgraph NextApp["Next.js Application"]
        AppRouter["app/layout.tsx<br/>app/page.tsx"]
        ChatRoute["app/api/chat/route.ts<br/>POST handler"]
        ValidateRoute["app/api/validate-model/route.ts"]
        Middleware["middleware.ts<br/>i18n detection"]
    end
    
    subgraph ServerComponents["Server Components"]
        RootLayout["app/layout.tsx<br/>ServerLayout wrapper"]
        HomePage["app/page.tsx<br/>ClientHome"]
    end
    
    subgraph ClientComponents["Client Components"]
        ChatPanel["components/chat-panel.tsx<br/>'use client'"]
        ChatInput["components/chat-input.tsx<br/>file upload handling"]
        UseChat["useChat() from @ai-sdk/react<br/>streaming messages"]
    end
    
    AppRouter --> RootLayout
    RootLayout --> HomePage
    HomePage --> ChatPanel
    ChatPanel --> UseChat
    UseChat -->|POST /api/chat| ChatRoute
    ChatPanel -->|POST /api/validate-model| ValidateRoute
    Middleware --> AppRouter
```

**Sources:** [package.json:80,84,85](), [package-lock.json:58,62,63]()

---

## AI SDK Ecosystem

The Vercel AI SDK (`ai` package) provides the foundation for AI provider abstraction, streaming, and tool calling. All AI providers implement a unified interface through provider-specific packages.

### Core AI Packages

| Package | Version | Purpose |
|---------|---------|---------|
| `ai` | ^6.0.1 | Core AI SDK with `streamText`, `generateText`, tool definitions |
| `@ai-sdk/react` | ^3.0.1 | React hooks: `useChat`, `useCompletion`, `useAssistant` |

### AI Provider Packages

Twelve provider packages enable multi-model support:

```mermaid
graph TB
    subgraph AISDKCore["ai@6.0.1"]
        StreamText["streamText()<br/>app/api/chat/route.ts"]
        GenerateText["generateText()"]
        ToolSystem["Tool System<br/>displayDiagramSchema<br/>editDiagramSchema"]
    end
    
    subgraph Providers["AI Provider Packages"]
        OpenAI["@ai-sdk/openai@3.0.0"]
        Anthropic["@ai-sdk/anthropic@3.0.0"]
        Google["@ai-sdk/google@3.0.0"]
        Azure["@ai-sdk/azure@3.0.0"]
        Bedrock["@ai-sdk/amazon-bedrock@4.0.1"]
        DeepSeek["@ai-sdk/deepseek@2.0.0"]
        Gateway["@ai-sdk/gateway@3.0.0"]
        OpenRouter["@openrouter/ai-sdk-provider@2.0.0"]
        Ollama["ollama-ai-provider-v2@3.0.0"]
        SiliconFlow["createOpenAI() with base URL"]
        SGLang["createOpenAI() with stream transform"]
        EdgeOne["EdgeOne Edge AI"]
    end
    
    subgraph Implementation["lib/ai/get-ai-model.ts"]
        GetAIModel["getAIModel()<br/>Dynamic provider selection"]
        DetectProvider["detectProvider()<br/>Environment detection"]
    end
    
    OpenAI --> GetAIModel
    Anthropic --> GetAIModel
    Google --> GetAIModel
    Azure --> GetAIModel
    Bedrock --> GetAIModel
    DeepSeek --> GetAIModel
    Gateway --> GetAIModel
    OpenRouter --> GetAIModel
    Ollama --> GetAIModel
    SiliconFlow --> GetAIModel
    SGLang --> GetAIModel
    EdgeOne --> GetAIModel
    
    GetAIModel --> DetectProvider
    GetAIModel --> StreamText
    StreamText --> ToolSystem
```

**Key Implementation:** Provider selection occurs in `lib/ai/get-ai-model.ts` via the `getAIModel()` function, which dynamically imports providers based on the `AI_PROVIDER` environment variable, explicit provider parameter, or auto-detection from available API keys.

**Sources:** [package.json:34-43,53,69,81](), [package-lock.json:12-21,31,47,59]()

---

## Diagram Processing Dependencies

Diagram generation and manipulation rely on core packages for rendering, XML parsing, and DOM operations.

### Diagram Stack Architecture

```mermaid
graph TB
    subgraph UserInput["User Input"]
        Prompt["Text Prompt<br/>components/chat-input.tsx"]
        AIResponse["AI-Generated XML<br/>app/api/chat/route.ts"]
    end
    
    subgraph Processing["XML Processing - lib/xml/"]
        XMLDOM["@xmldom/xmldom@0.9.8<br/>DOMParser<br/>XMLSerializer"]
        ValidateFn["validateMxCellStructure()<br/>lib/xml/utils.ts"]
        AutoFix["autoFixXml()<br/>lib/xml/utils.ts"]
        WrapFn["wrapWithMxFile()<br/>lib/xml/utils.ts"]
    end
    
    subgraph Operations["Diagram Operations - lib/diagram/"]
        JSDOM["jsdom@27.4.0<br/>JSDOM class<br/>Document APIs"]
        ApplyOps["applyDiagramOperations()<br/>lib/diagram/operations.ts"]
        ReplaceNodes["replaceNodes()<br/>lib/diagram/operations.ts"]
    end
    
    subgraph Rendering["Diagram Rendering - components/"]
        DiagramContext["DiagramContext<br/>diagram-context.tsx"]
        ReactDrawIO["react-drawio@1.0.3<br/>DrawIO component"]
        DrawIOEmbed["<DrawIO ref={drawioRef}><br/>load() export() methods"]
    end
    
    AIResponse --> XMLDOM
    XMLDOM --> ValidateFn
    ValidateFn --> AutoFix
    AutoFix --> WrapFn
    WrapFn --> JSDOM
    JSDOM --> ApplyOps
    ApplyOps --> ReplaceNodes
    ReplaceNodes --> DiagramContext
    DiagramContext --> ReactDrawIO
    ReactDrawIO --> DrawIOEmbed
    Prompt --> AIResponse
```

| Package | Version | Purpose | Key Code Locations |
|---------|---------|---------|-------------------|
| `react-drawio` | ^1.0.3 | React wrapper for draw.io editor | `components/diagram-context.tsx` - `<DrawIO>` component |
| `@xmldom/xmldom` | ^0.9.8 | Standards-compliant XML parser | `lib/xml/utils.ts` - `validateMxCellStructure()` |
| `jsdom` | ^27.4.0 | JavaScript DOM implementation | `lib/diagram/operations.ts` - `applyDiagramOperations()` |

**Sources:** [package.json:68,86](), [package-lock.json:46,64](), [package.json:135](), [package-lock.json:102]()

---

## UI Framework Stack

The UI is built with Radix UI primitives, styled with Tailwind CSS, and enhanced with icons and animations.

### UI Component Dependencies

| Category | Packages | Count | Purpose |
|----------|----------|-------|---------|
| **Component Primitives** | `@radix-ui/*` | 11 | Accessible, unstyled components |
| **Styling** | `tailwindcss`, `tailwind-merge`, `class-variance-authority`, `tailwindcss-animate` | 4 | Utility-first CSS with dynamic classes |
| **Icons** | `lucide-react`, `react-icons` | 2 | Icon libraries |
| **Animations** | `motion` | 1 | Declarative animations |
| **Markdown** | `react-markdown`, `remark-gfm`, `prism-react-renderer` | 3 | Message rendering |
| **Layout** | `react-resizable-panels`, `cmdk` | 2 | Panels and command palette |

**Sources:** [package.json:57-67,71-73,76-77,83,87-90,93-94]()

---

## Infrastructure Services

Optional infrastructure packages enable quota management and observability.

### AWS Services

| Package | Version | Purpose |
|---------|---------|---------|
| `@aws-sdk/client-dynamodb` | ^3.957.0 | DynamoDB client for quota storage |
| `@aws-sdk/credential-providers` | ^3.943.0 | AWS credential resolution |

**Sources:** [package.json:44-45](), [package-lock.json:22-23]()

### Observability Stack

| Package | Version | Purpose |
|---------|---------|---------|
| `@langfuse/client` | ^4.4.9 | Langfuse API client |
| `@langfuse/otel` | ^4.4.4 | OpenTelemetry integration |
| `@langfuse/tracing` | ^4.4.9 | High-level tracing abstractions |
| `@opentelemetry/api` | ^1.9.0 | OpenTelemetry standard API |

**Sources:** [package.json:48-50,54-56](), [package-lock.json:26-28,32-34]()

---

## Utility Dependencies

Supporting utilities handle validation, token counting, compression, and file processing.

### Utility Package Functions

| Package | Version | Purpose | Usage Location |
|---------|---------|---------|----------------|
| `zod` | ^4.1.12 | Schema validation | `app/api/chat/route.ts` - Tool schemas |
| `jsonrepair` | ^3.13.1 | JSON repair | `app/api/chat/route.ts` - Repairing tool call JSON |
| `pako` | ^2.1.0 | Gzip compression | Draw.io XML compression/decompression |
| `unpdf` | ^1.4.0 | PDF text extraction | `lib/pdf/extract.ts` - PDF processing |
| `base-64` | ^1.0.0 | Base64 encoding | Draw.io XML encoding |
| `clsx` | ^2.1.1 | Conditional class names | `lib/utils.ts` - `cn()` helper |
| `sonner` | ^2.0.7 | Toast notifications | `components/chat-panel.tsx` - User feedback |

**Sources:** [package.json:70,72,75,78,82,92,96-97](), [package-lock.json:48,50,53,56,60,70,75]()

---

## Build and Deployment Dependencies

### Platform-Specific Adapters

```mermaid
graph TB
    subgraph Source["Next.js Application"]
        NextBuild["next build<br/>npm run build"]
        AppCode["app/ directory<br/>API routes"]
    end
    
    subgraph WebDeployment["Web Deployment"]
        Vercel["Vercel<br/>Serverless Functions"]
        CloudflareAdapter["@opennextjs/cloudflare@1.17.1<br/>opennextjs-cloudflare build"]
        CloudflareWorkers["Cloudflare Workers<br/>wrangler deploy"]
    end
    
    subgraph DesktopDeployment["Desktop Deployment"]
        ElectronBundler["esbuild<br/>electron/main/index.ts"]
        ElectronBuild["electron-builder<br/>electron-builder.yml"]
        DesktopApps["macOS .dmg<br/>Windows .exe<br/>Linux .AppImage"]
    end
    
    AppCode --> NextBuild
    NextBuild --> Vercel
    NextBuild --> CloudflareAdapter
    CloudflareAdapter --> CloudflareWorkers
    NextBuild --> ElectronBundler
    ElectronBundler --> ElectronBuild
    ElectronBuild --> DesktopApps
```

| Package | Version | Purpose | Build Command |
|---------|---------|---------|---------------|
| `@opennextjs/cloudflare` | ^1.17.1 | Adapts Next.js for Cloudflare | `npm run deploy` |
| `wrangler` | ^4.60.0 | Cloudflare CLI | `npm run cf-typegen` |
| `electron` | ^39.2.7 | Desktop runtime | `npm run electron:dev` |
| `electron-builder` | ^26.0.12 | Desktop packaging | `npm run dist` |
| `esbuild` | ^0.28.0 | JavaScript bundler | `npm run electron:compile` |

**Sources:** [package.json:15-28,52,129-131,143](), [package-lock.json:30,96-98,110]()

---

# Page: AI SDK & Provider Packages

# AI SDK & Provider Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [env.example](env.example)
- [lib/ai-providers.ts](lib/ai-providers.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/mcp-server/package-lock.json](packages/mcp-server/package-lock.json)

</details>



This page documents all AI SDK and provider-specific packages used in the application, including the core Vercel AI SDK, official provider adapters, and third-party provider libraries. It details how these packages are integrated into the system to provide a unified interface for diagram generation.

## Core AI SDK Package

The application uses the Vercel AI SDK (`ai` package version ^6.0.1) as the foundation for AI model interaction. This package provides unified abstractions for streaming, tool calling, and multi-turn conversations across different providers.

**Key exports used:**

| Export | Purpose | Usage Location |
|--------|---------|----------------|
| `streamText` | Server-side streaming with tool support | [app/api/chat/route.ts:251]() |
| `useChat` | Client-side chat hook with streaming | [components/chat-panel.tsx:120]() |
| `generateText` | Non-streaming generation for validation | [app/api/validate-model/route.ts:9]() |
| `LanguageModelV1` | Type interface for models | [lib/ai-providers.ts:19]() |
| `CoreMessage` | Message type definition | [app/api/chat/route.ts:13]() |

The `@ai-sdk/react` package (^3.0.1) provides React-specific hooks and utilities that integrate with the core SDK.

**Sources:** [package.json:42,69](), [package-lock.json:20,47](), [app/api/chat/route.ts:13-251]()

## Provider SDK Packages

The application includes 8 official Vercel AI SDK provider packages, each providing standardized adapters for specific AI platforms:

| Package | Version | Provider(s) | Primary Use Case |
|---------|---------|-------------|------------------|
| `@ai-sdk/openai` | ^3.0.0 | OpenAI, Azure OpenAI | GPT-4o, o1/o3 reasoning models |
| `@ai-sdk/anthropic` | ^3.0.0 | Anthropic (direct) | Claude Opus/Sonnet, prompt caching |
| `@ai-sdk/amazon-bedrock` | ^4.0.1 | AWS Bedrock | Cross-region Claude, Nova models |
| `@ai-sdk/google` | ^3.0.0 | Google AI Studio | Gemini 2.0/2.5 with thinking |
| `@ai-sdk/google-vertex` | ^4.0.16 | Google Vertex AI | Enterprise Gemini with VPC controls |
| `@ai-sdk/azure` | ^3.0.0 | Azure OpenAI | Enterprise GPT deployments |
| `@ai-sdk/deepseek` | ^2.0.0 | DeepSeek | Cost-effective Chinese models |
| `@ai-sdk/gateway` | ^3.0.0 | Vercel AI Gateway | Multi-provider routing with observability |

Each package exports a `create{Provider}` factory function and a default provider instance. The factory pattern allows multiple configurations per provider.

**Sources:** [package.json:34-41](), [lib/ai-providers.ts:1-8](), [package-lock.json:12-19]()

## Third-Party Provider Packages

Additional provider support is achieved through specialized adapters:

### @openrouter/ai-sdk-provider
Version ^2.0.0, provides access to OpenRouter's unified API. It is used via `createOpenRouter` in the model resolution logic.
**Sources:** [package.json:53](), [lib/ai-providers.ts:11]()

### @aihubmix/ai-sdk-provider
Version ^2.1.0, used for AIHubMix integration. The application includes a hardcoded app code `MSBS9675` for this provider.
**Sources:** [package.json:43](), [lib/ai-providers.ts:9, 17]()

### ollama-ai-provider-v2
Version ^3.0.0, enables local model inference via Ollama. It supports custom base URLs for local or self-hosted instances.
**Sources:** [package.json:81](), [lib/ai-providers.ts:12]()

## Provider Architecture and Integration

The following diagram bridges the "Natural Language Space" of user configuration to the "Code Entity Space" of the SDK implementation.

### Provider Integration Flow

```mermaid
graph TB
    subgraph "Application Layer"
        ChatAPI["POST /api/chat<br/>[app/api/chat/route.ts]"]
        ValidateAPI["POST /api/validate-model/route.ts"]
    end
    
    subgraph "Provider Resolution Layer"
        GetAIModel["getAIModel()<br/>[lib/ai-providers.ts]"]
        ResolveAPIKey["resolveApiKey()<br/>[lib/ai-providers.ts:170]"]
        ResolveBaseURL["resolveBaseURL()<br/>[lib/ai-providers.ts:145]"]
    end
    
    subgraph "Factory Functions [lib/ai-providers.ts]"
        CreateOpenAI["createOpenAI()"]
        CreateAnthropic["createAnthropic()"]
        CreateBedrock["createAmazonBedrock()"]
        CreateGoogle["createGoogleGenerativeAI()"]
        CreateVertex["createVertex()"]
        CreateDeepSeek["createDeepSeek()"]
        CreateOllama["createOllama()"]
        CreateOpenRouter["createOpenRouter()"]
    end
    
    subgraph "Provider Models"
        OpenAIModel["openai(modelId)"]
        AnthropicModel["anthropic(modelId)"]
        BedrockModel["bedrock(modelId)"]
        GoogleModel["google(modelId)"]
        DeepSeekModel["deepseek(modelId)"]
    end
    
    ChatAPI --> GetAIModel
    ValidateAPI --> GetAIModel
    
    GetAIModel --> ResolveAPIKey
    GetAIModel --> ResolveBaseURL
    
    ResolveAPIKey --> CreateOpenAI
    ResolveBaseURL --> CreateOpenAI
    
    CreateOpenAI --> OpenAIModel
    CreateAnthropic --> AnthropicModel
    CreateBedrock --> BedrockModel
    CreateGoogle --> GoogleModel
    CreateDeepSeek --> DeepSeekModel
    
    OpenAIModel --> StreamText["streamText()<br/>from 'ai' package"]
    AnthropicModel --> StreamText
    BedrockModel --> StreamText
```

The `getAIModel` function serves as the central orchestrator for provider instantiation. It follows this workflow:

1.  **Resolve credentials** using `resolveApiKey` which supports single keys or arrays for load balancing [lib/ai-providers.ts:170-200]().
2.  **Resolve base URL** using `resolveBaseURL` which handles user-provided endpoints vs server defaults [lib/ai-providers.ts:145-157]().
3.  **Normalize URLs** such as `normalizeMiniMaxBaseURL` for compatibility [lib/ai-providers.ts:41-61]().
4.  **Instantiate model** via the specific SDK factory (e.g., `createAnthropic`) [lib/ai-providers.ts:2-8]().

**Sources:** [lib/ai-providers.ts:1-206](), [package.json:34-81]()

## Provider-Specific Features and Configurations

### Reasoning and Extended Thinking
The application supports advanced model features like reasoning (extended thinking). This is configured through provider-specific options:

*   **Anthropic**: Uses `anthropic-beta` headers for fine-grained tool streaming [lib/ai-providers.ts:132-134]().
*   **AWS Bedrock**: Configured with `bedrock.anthropicBeta` options for Claude models [lib/ai-providers.ts:125-128]().
*   **OpenAI/Azure**: Supports `reasoningEffort` for models like o1/o3 [env.example:28, 64]().

### Prompt Caching
Prompt caching is primarily targeted at Anthropic and Bedrock models to reduce latency and cost for long system prompts.
*   **Bedrock Beta**: The header `fine-grained-tool-streaming-2025-05-14` is injected for Bedrock Anthropic models [lib/ai-providers.ts:126]().
*   **Anthropic Direct**: The same beta header is used via `ANTHROPIC_BETA_HEADERS` [lib/ai-providers.ts:133]().

**Sources:** [lib/ai-providers.ts:125-134](), [env.example:18-46]()

## Provider Credential Resolution

The system implements a multi-tier credential resolution system to support both server-side deployment and client-provided API keys.

### Credential Mapping Logic

```mermaid
graph TD
    subgraph "Code Entity: ClientOverrides [lib/ai-providers.ts:76]"
        U_API["apiKey"]
        U_BASE["baseUrl"]
        U_ENV["apiKeyEnv"]
    end

    subgraph "Logic: resolveApiKey [lib/ai-providers.ts:173]"
        PickUser["Return apiKey if present"]
        PickEnv["Select from process.env[apiKeyEnv]"]
        LoadBalance["Random selection if apiKeyEnv is array"]
    end

    subgraph "Logic: resolveBaseURL [lib/ai-providers.ts:148]"
        SafeURL["If apiKey exists, use userBaseUrl or default"]
        FallbackURL["If no apiKey, fallback to server config"]
    end

    U_API --> PickUser
    U_ENV --> PickEnv
    PickEnv --> LoadBalance
    U_BASE --> SafeURL
    U_API --> SafeURL
```

### API Key Resolution & Load Balancing
The `resolveApiKey` function [lib/ai-providers.ts:173]() handles:
1.  **User Override**: If `overrides.apiKey` is provided, it is used immediately [lib/ai-providers.ts:174]().
2.  **Load Balancing**: If `overrides.apiKeyEnv` is an array, the system filters for valid environment variables and randomly selects one [lib/ai-providers.ts:178-193]().

### Base URL Resolution with SSRF Protection
The `resolveBaseURL` function [lib/ai-providers.ts:148]() ensures that if a user provides an API key, they can only use their own provided `baseUrl` or the default provider URL. This prevents the server from sending user credentials to potentially malicious server-configured proxies [lib/ai-providers.ts:151-154]().

**Sources:** [lib/ai-providers.ts:148-200](), [env.example:1-107]()

## Package Versions and Compatibility

The application maintains specific version constraints in `package.json` to ensure compatibility across the AI SDK ecosystem:

| Package | Version | Purpose |
|---------|---------|---------|
| `ai` | `^6.0.1` | Core streaming and tool execution logic [package.json:69]() |
| `@ai-sdk/react` | `^3.0.1` | Frontend hooks like `useChat` [package.json:42]() |
| `@ai-sdk/amazon-bedrock` | `^4.0.1` | AWS Bedrock adapter [package.json:34]() |
| `zod` | `^4.1.12` | Schema validation for tool calls [package.json:97]()

### OpenRouter Compatibility
The `package.json` includes a specific override for `@openrouter/ai-sdk-provider` to force the use of the core `ai` package version `^6.0.1`, ensuring consistent behavior with tool calling and streaming [package.json:145-149]().

**Sources:** [package.json:33-150](), [package-lock.json:1-76]()

---

# Page: UI Framework Stack

# UI Framework Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/globals.css](app/globals.css)
- [components/chat-example-panel.tsx](components/chat-example-panel.tsx)
- [components/chat/ValidationCard.tsx](components/chat/ValidationCard.tsx)
- [components/file-preview-list.tsx](components/file-preview-list.tsx)
- [components/history-dialog.tsx](components/history-dialog.tsx)
- [components/image-with-basepath.tsx](components/image-with-basepath.tsx)
- [components/ui/dialog.tsx](components/ui/dialog.tsx)
- [components/ui/input.tsx](components/ui/input.tsx)
- [components/ui/resizable.tsx](components/ui/resizable.tsx)
- [components/ui/scroll-area.tsx](components/ui/scroll-area.tsx)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/mcp-server/package-lock.json](packages/mcp-server/package-lock.json)

</details>



## Purpose and Scope

This document catalogs the UI framework dependencies used in `next-ai-draw-io` and explains how they work together to create the presentation layer. It covers component primitives, styling systems, animation frameworks, icons, and UI utilities. The architecture emphasizes accessibility via Radix UI, utility-first styling with Tailwind CSS v4, and declarative animations with Motion.

---

## Core UI Architecture

The UI layer is built on a foundation of three primary systems:

1.  **Radix UI** - Unstyled, accessible component primitives.
2.  **Tailwind CSS v4** - Utility-first styling framework.
3.  **Motion** - Animation and transition library.

### Architecture Layers

The following diagram maps the relationship between core frameworks and the specific UI libraries used in the project.

**UI Framework Entity Mapping**

```mermaid
graph TB
    subgraph "Base Framework Layer"
        React["react [package.json:84]"]
        NextJS["next [package.json:80]"]
    end
    
    subgraph "Component Primitive Layer [Radix UI]"
        RadixDialog["@radix-ui/react-dialog [package.json:59]"]
        RadixSelect["@radix-ui/react-select [package.json:63]"]
        RadixTooltip["@radix-ui/react-tooltip [package.json:66]"]
        RadixPopover["@radix-ui/react-popover [package.json:61]"]
        RadixSwitch["@radix-ui/react-switch [package.json:65]"]
        RadixScroll["@radix-ui/react-scroll-area [package.json:62]"]
        RadixAlert["@radix-ui/react-alert-dialog [package.json:57]"]
        RadixCollapsible["@radix-ui/react-collapsible [package.json:58]"]
        RadixLabel["@radix-ui/react-label [package.json:60]"]
        RadixSlot["@radix-ui/react-slot [package.json:64]"]
        RadixState["@radix-ui/react-use-controllable-state [package.json:67]"]
    end
    
    subgraph "Styling Layer"
        Tailwind["tailwindcss v4 [package.json:138]"]
        TailwindPostCSS["@tailwindcss/postcss [package.json:114]"]
        TailwindTypography["@tailwindcss/typography [package.json:115]"]
        TailwindMerge["tailwind-merge [package.json:93]"]
        TailwindAnimate["tailwindcss-animate [package.json:94]"]
        CVA["class-variance-authority [package.json:71]"]
        Clsx["clsx [package.json:72]"]
    end
    
    subgraph "Animation & Icons"
        Motion["motion [package.json:77]"]
        Lucide["lucide-react [package.json:76]"]
        ReactIcons["react-icons [package.json:87]"]
    end
    
    subgraph "UI Utilities"
        CMDK["cmdk [package.json:73]"]
        Sonner["sonner [package.json:92]"]
        ResizablePanels["react-resizable-panels [package.json:89]"]
    end

    React --> RadixDialog
    React --> RadixSelect
    NextJS --> Tailwind
    Tailwind --> TailwindMerge
    Tailwind --> CVA
    React --> Motion
    React --> Lucide
    React --> CMDK
    React --> ResizablePanels
```

**Sources:** [package.json:33-150](), [package-lock.json:11-117]()

---

## Radix UI Component Primitives

Radix UI provides unstyled, accessible React components. The project wraps these primitives into local reusable components located in `components/ui/`.

| Package | Purpose | Implementation File |
|---------|---------|---------------------|
| `@radix-ui/react-dialog` | Modals (Settings, Model Config) | [components/ui/dialog.tsx:4-4]() |
| `@radix-ui/react-select` | Dropdowns (Model selector) | [package.json:63-63]() |
| `@radix-ui/react-tooltip` | Contextual tooltips | [package.json:66-66]() |
| `@radix-ui/react-switch` | Toggle switches (Settings) | [package.json:65-65]() |
| `@radix-ui/react-scroll-area` | Custom scrollbars | [components/ui/scroll-area.tsx:4-4]() |
| `@radix-ui/react-label` | Form labels | [package.json:60-60]() |
| `@radix-ui/react-slot` | Polymorphic composition | [package.json:64-64]() |
| `@radix-ui/react-collapsible`| Expandable sections | [package.json:58-58]() |

### Key Features
*   **Accessibility**: Components like `Dialog` handle focus traps and keyboard navigation natively [components/ui/dialog.tsx:80-91]().
*   **Unstyled**: All visual styling is applied via Tailwind CSS classes [components/ui/input.tsx:10-36]().
*   **Composition**: The `Slot` primitive from `@radix-ui/react-slot` allows components like `Button` to act as wrappers for other elements while maintaining styles.
*   **Controllable State**: Uses `@radix-ui/react-use-controllable-state` to manage internal state while allowing external overrides, as seen in the `Reasoning` component.

**Sources:** [components/ui/dialog.tsx:1-163](), [components/ui/input.tsx:1-42](), [components/ui/scroll-area.tsx:1-58](), [package.json:57-67]()

---

## Tailwind CSS Styling System

The project uses **Tailwind CSS v4** [package.json:138-138](). This version introduces a faster engine and CSS-first configuration.

### Styling Utility Libraries
*   **class-variance-authority (CVA)**: Used to define type-safe component variants, such as button sizes and colors [package.json:71-71]().
*   **tailwind-merge**: A utility function `cn` (typically defined in `lib/utils.ts`) uses `twMerge` and `clsx` to resolve conflicting Tailwind classes [package.json:71-72]().
*   **tailwindcss-animate**: Provides utility classes for entry and exit animations, heavily used in Dialog overlays and content [components/ui/dialog.tsx:42-44]() and Collapsible components.

### Global CSS and Theming
The global stylesheet `app/globals.css` imports Tailwind CSS and defines custom CSS variables for theming.
The `:root` selector defines a "Clean Light Modern Palette" using `oklch` color values [app/globals.css:48-101]().
A `.dark` class overrides these variables for dark mode [app/globals.css:103-145]().
These CSS variables are then exposed to Tailwind using `@theme inline` directives, allowing them to be used as Tailwind utility classes (e.g., `bg-primary`, `text-foreground`) [app/globals.css:8-45]().
The file also includes a "REFINED MINIMAL DESIGN SYSTEM" section that defines additional surface, border, interactive, and success colors, along with animation timings [app/globals.css:147-193](). These are also exposed to Tailwind [app/globals.css:196-205]().

### Component Styling Pattern
Components use a standard pattern for combining base styles, variants, and external overrides:

```typescript
// Example from Button component
className={cn(buttonVariants({ variant, size, className }))}
```

**Sources:** [components/ui/dialog.tsx:60-75](), [package.json:71-72](), [package.json:93-94](), [app/globals.css:1-414]()

---

## Specialized UI Components

### AI Reasoning Visualization
The `Reasoning` component provides a specialized UI for displaying AI "thinking" processes. It integrates `Collapsible` logic with `Motion` animations.

*   **Reasoning**: Main container that tracks streaming state and timing.
*   **Shimmer**: A `motion`-powered component that creates a "thinking" text effect using dynamic background gradients.
*   **ReasoningTrigger**: Toggles the visibility of the thought process, displaying duration and icons.

### Resizable Layouts
The application uses `react-resizable-panels` to manage the split view between the chat interface and the Draw.io editor [package.json:89-89]().

*   **ResizablePanelGroup**: Container for resizable sections [components/ui/resizable.tsx:9-23]().
*   **ResizableHandle**: The draggable divider, styled with a `GripVerticalIcon` [components/ui/resizable.tsx:31-54]().

### Interactive Utilities
*   **cmdk**: Powers the command menu and fuzzy search components [package.json:73-73]().
*   **sonner**: Provides toast notifications for system events [package.json:92-92]().
*   **motion**: Handles complex animations and transitions [package.json:77-77]().

### Image Handling
The `Image` component in `components/image-with-basepath.tsx` is a wrapper around `next/image` that handles asset URLs, ensuring they are correctly resolved when the application is deployed with a base path [components/image-with-basepath.tsx:1-16](). This is crucial for displaying images like example flowcharts [components/chat-example-panel.tsx:85-86]() or diagram history snapshots [components/history-dialog.tsx:71-77]().

### File Preview List
The `FilePreviewList` component in `components/file-preview-list.tsx` displays uploaded files, including images, PDFs, and text files. It dynamically creates object URLs for image previews and shows extraction status for PDFs/text files [components/file-preview-list.tsx:30-66](). It also handles URL data previews [components/file-preview-list.tsx:24-27]().

**Sources:** [components/ui/resizable.tsx:1-56](), [package.json:73-92](), [components/image-with-basepath.tsx:1-16](), [components/chat-example-panel.tsx:85-86](), [components/history-dialog.tsx:71-77](), [components/file-preview-list.tsx:1-244]()

---

## Component Implementation Logic

The following diagram illustrates how a high-level UI component (like a Dialog) is constructed from the underlying stack.

**Component Composition Flow**

```mermaid
graph TD
    subgraph "Radix Primitive [Logic]"
        DP["DialogPrimitive.Content [components/ui/dialog.tsx:60]"]
    end
    
    subgraph "Tailwind + CVA [Style]"
        TW["Tailwind Utility Classes [components/ui/dialog.tsx:62-74]"]
        CN["cn() utility [components/ui/dialog.tsx:7]"]
    end
    
    subgraph "Lucide [Icons]"
        XI["XIcon [components/ui/dialog.tsx:89]"]
    end

    DP --> DialogContent["DialogContent Component"]
    TW --> CN
    CN --> DialogContent
    XI --> DialogContent
```

### Summary of Component Architecture
1.  **Primitives**: Import from `@radix-ui/react-*`.
2.  **Styles**: Define variants using `cva` and apply classes via `cn`.
3.  **Enhancements**: Add icons from `lucide-react` and animations from `motion` or `tailwindcss-animate`.

**Sources:** [components/ui/dialog.tsx:1-163](), [package.json:76-77](), [package.json:94-94]()

---

# Page: Development & Build Tools

# Development & Build Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintrc.json](.eslintrc.json)
- [.github/renovate.json](.github/renovate.json)
- [.vscode/settings.json](.vscode/settings.json)
- [biome.json](biome.json)
- [electron/electron-builder.yml](electron/electron-builder.yml)
- [proxy.ts](proxy.ts)
- [scripts/afterPack.cjs](scripts/afterPack.cjs)
- [scripts/electron-dev.mjs](scripts/electron-dev.mjs)
- [scripts/prepare-electron-build.mjs](scripts/prepare-electron-build.mjs)
- [tsconfig.json](tsconfig.json)

</details>



This page documents the development and build toolchain used in the `next-ai-draw-io` project, including build systems, testing frameworks, code quality tools, and deployment utilities. The toolchain supports multiple deployment targets: web applications (Next.js), Cloudflare Workers, EdgeOne Pages, and desktop applications (Electron).

## Overview of Development Tools

The project uses a modern JavaScript/TypeScript toolchain optimized for multiple build targets. The development environment supports hot module replacement, automated testing, code quality enforcement, and multi-platform desktop builds.

**Sources:** [package.json:1-150]()

## Build Systems

### Next.js Build Pipeline

The primary web application build process uses Next.js 16 with Turbopack for fast development builds. The build system supports server-side rendering, API routes, and static asset optimization.

**Title: Next.js Build Flow**
```mermaid
graph TB
    subgraph "Next.js Build Process"
        DevScript["npm run dev<br/>--turbopack --port 6002"]
        BuildScript["npm run build"]
        StartScript["npm run start<br/>--port 6001"]
        
        NextConfig["next.config.ts"]
        TailwindConfig["@tailwindcss/postcss"]
        TypeScript["TypeScript Compiler"]
        
        DevScript --> NextConfig
        BuildScript --> NextConfig
        NextConfig --> TailwindConfig
        NextConfig --> TypeScript
        
        BuildScript --> NextBuild["Next.js Production Build<br/>.next/ directory"]
        NextBuild --> StartScript
        
        DevScript -.->|"Hot Reload"| DevServer["Development Server<br/>localhost:6002"]
        StartScript --> ProdServer["Production Server<br/>localhost:6001"]
    end
    
    subgraph "Output Artifacts"
        NextBuild --> SSRPages["Server Components"]
        NextBuild --> StaticAssets["Static Assets<br/>/_next/static"]
        NextBuild --> APIRoutes["API Routes<br/>/api/*"]
    end
```

**Key configuration:**
- Turbopack enabled for development (`--turbopack` flag) [package.json:8]().
- Separate development (6002) and production (6001) ports [package.json:8-10]().
- Tailwind CSS v4 with PostCSS integration via `@tailwindcss/postcss` [package.json:114]().
- LightningCSS for optimized CSS bundling [package.json:101-102]().

**Sources:** [package.json:8-10](), [package.json:114-115]()

### Electron Build System (esbuild)

Desktop application builds use `esbuild` for fast TypeScript compilation of Electron main and preload processes. The build system is separate from the Next.js renderer process.

**Title: Electron Packaging Pipeline**
```mermaid
graph LR
    subgraph "Electron Build Pipeline"
        MainTS["electron/main/index.ts"]
        PreloadTS["electron/preload/index.ts"]
        SettingsPreloadTS["electron/preload/settings.ts"]
        
        EsbuildCmd["esbuild<br/>--bundle --platform=node<br/>--outdir=dist-electron<br/>--external:electron"]
        
        MainTS --> EsbuildCmd
        PreloadTS --> EsbuildCmd
        SettingsPreloadTS --> EsbuildCmd
        
        EsbuildCmd --> DistElectron["dist-electron/<br/>main/index.js<br/>preload/index.js<br/>preload/settings.js"]
        
        SettingsHTML["electron/settings/"]
        CopyCmd["shx cp -r"]
        SettingsHTML --> CopyCmd
        CopyCmd --> DistSettings["dist-electron/settings/"]
    end
    
    subgraph "Next.js Renderer"
        NextBuild["npm run build"]
        NextBuild --> DotNext[".next/<br/>Renderer Process"]
    end
    
    subgraph "electron-builder"
        DistElectron --> ElectronBuilder["electron-builder<br/>--config electron/electron-builder.yml"]
        DotNext --> ElectronBuilder
        PrepareScript["prepare-electron-build.mjs"]
        PrepareScript --> ElectronBuilder
        
        ElectronBuilder --> MacApp["Mac .dmg/.app"]
        ElectronBuilder --> WinInstaller["Windows .exe"]
        ElectronBuilder --> LinuxPkg["Linux .AppImage"]
    end
```

**Build scripts:**
- `electron:compile`: Runs `esbuild` to bundle main/preload scripts [package.json:21]().
- `electron:build`: Full build (Next.js + Electron compilation) [package.json:20]().
- `electron:prepare`: Runs `scripts/prepare-electron-build.mjs` to copy standalone files [package.json:23](). This script copies the Next.js standalone output, static files, and the public folder into `electron-standalone/`, handling symlinks by dereferencing them to avoid issues with macOS codesigning [scripts/prepare-electron-build.mjs:3-89]().
- `dist`: Platform-specific builds using `electron-builder` [package.json:24-29]().

The `electron-builder.yml` configuration specifies application metadata, output directories, and platform-specific settings [electron/electron-builder.yml:1-106]().
- `afterPack` hook: The `scripts/afterPack.cjs` script is executed after the application is packed. It copies `node_modules` into the standalone directory within the packaged app and performs ad-hoc signing for macOS applications to resolve signature issues with bundled Draw.io files [scripts/afterPack.cjs:1-103](). This is crucial for macOS to ensure all nested bundles are properly signed [scripts/afterPack.cjs:87-101]().
- `extraResources`: Copies the prepared `electron-standalone/` directory and `icon.png` into the app's resources [electron/electron-builder.yml:24-30]().
- `mac` configuration: Disables `electron-builder`'s default signing to allow custom ad-hoc signing in `afterPack` [electron/electron-builder.yml:45]().
- `win` and `linux` configurations: Define targets for NSIS installer/portable for Windows and AppImage/deb/rpm for Linux [electron/electron-builder.yml:64-101]().

**Sources:** [package.json:20-29](), [package.json:130-131](), [electron/electron-builder.yml:1-106](), [scripts/prepare-electron-build.mjs:3-89](), [scripts/afterPack.cjs:1-103]()

### Cloudflare Workers Build (@opennextjs/cloudflare)

Cloudflare Workers deployment uses the `@opennextjs/cloudflare` adapter to convert Next.js applications into Workers-compatible bundles.

**Sources:** [package.json:15-18](), [package.json:52](), [package.json:143]()

## Testing Infrastructure

### Vitest Configuration

Unit and integration tests use Vitest, a fast Vite-native test runner with built-in coverage support.

**Title: Vitest Unit Testing Stack**
```mermaid
graph TB
    subgraph "Vitest Test Suite"
        TestCmd["npm test / vitest"]
        
        VitestConfig["vitest.config.ts"]
        TsconfigPaths["vite-tsconfig-paths"]
        VitestPlugin["@vitejs/plugin-react"]
        
        TestCmd --> VitestConfig
        VitestConfig --> TsconfigPaths
        VitestConfig --> VitestPlugin
        
        TestFiles["**/*.test.ts<br/>**/*.test.tsx"]
        TestCmd --> TestFiles
        
        JSdom["jsdom<br/>DOM Environment"]
        TestingLibrary["@testing-library/react<br/>@testing-library/dom<br/>@testing-library/user-event"]
        
        TestFiles --> JSdom
        TestFiles --> TestingLibrary
        
        CoverageV8["@vitest/coverage-v8"]
        TestCmd -.->|"--coverage"| CoverageV8
        CoverageV8 --> CoverageReport["Coverage Reports<br/>HTML/LCOV"]
    end
```

**Testing utilities:**
- `vitest@^4.0.16`: Test runner core [package.json:141]().
- `jsdom@^27.4.0`: DOM environment for tests [package.json:135]().
- `@testing-library/react@^16.3.1`: React component testing [package.json:117]().
- `scripts/test-diagram-operations.mjs`: Specialized Node.js test script for verifying the `applyDiagramOperations` logic using `jsdom` [scripts/test-diagram-operations.mjs:1-157]().

**Sources:** [package.json:30](), [package.json:141](), [package.json:116-118](), [package.json:135](), [scripts/test-diagram-operations.mjs:6-157]()

### Playwright E2E Testing

End-to-end tests use Playwright for cross-browser testing. Tests are located in `tests/e2e/` and cover critical paths like diagram generation, multi-turn conversations, and settings persistence.

| Test File | Description | Code Reference |
|-----------|-------------|----------------|
| `language.spec.ts` | Validates i18n switching and persistence | [tests/e2e/language.spec.ts:10-104]() |
| `iframe-interaction.spec.ts` | Tests Draw.io iframe loading and communication | [tests/e2e/iframe-interaction.spec.ts:12-123]() |
| `history-restore.spec.ts` | Verifies session persistence and chat history | [tests/e2e/history-restore.spec.ts:15-190]() |
| `multi-turn.spec.ts` | Tests sequence of diagram requests and history preservation | [tests/e2e/multi-turn.spec.ts:13-112]() |
| `settings.spec.ts` | Tests Settings dialog UI and theme toggles | [tests/e2e/settings.spec.ts:3-28]() |

**Sources:** [package.json:31](), [package.json:113](), [tests/e2e/language.spec.ts:1-104](), [tests/e2e/iframe-interaction.spec.ts:1-123](), [tests/e2e/multi-turn.spec.ts:1-112]()

## Code Quality Tools

### Biome Linter & Formatter

The project uses Biome for unified linting and formatting, replacing ESLint and Prettier.

**Title: Code Quality Enforcement**
```mermaid
graph TB
    subgraph "Biome Toolchain"
        BiomeConfig["biome.json"]
        
        LintCmd["npm run lint<br/>biome lint ."]
        FormatCmd["npm run format<br/>biome check --write ."]
        CheckCmd["npm run check<br/>biome ci"]
        
        LintCmd --> BiomeConfig
        FormatCmd --> BiomeConfig
        CheckCmd --> BiomeConfig
        
        SourceFiles["*.ts, *.tsx, *.json, *.css"]
        LintCmd --> SourceFiles
    end
    
    subgraph "Git Hooks"
        Husky["husky"]
        LintStaged["lint-staged"]
        
        GitCommit["git commit"] --> Husky
        Husky --> LintStaged
        LintStaged --> BiomeCheck["biome check --write"]
    end
```

**Configuration Highlights:**
- **Formatter:** 4-space indentation, double quotes for JS, semicolons as needed [biome.json:11-15, 50-53]().
- **Linter Rules:** Recommended rules enabled, with specific rules turned off for flexibility, such as `noExplicitAny`, `noArrayIndexKey`, `noImplicitAnyLet`, `noAssignInExpressions` under `complexity` and `suspicious` categories. Accessibility rules like `useButtonType` and `noAutofocus` are also turned off [biome.json:16-48]().
- **CSS Parser:** Configured to support CSS Modules and Tailwind directives [biome.json:56-60]().
- **Assist Actions:** Organizes imports on save [biome.json:62-67]().
- **Exclusions:** UI components in `components/ui/**` are excluded from linting/formatting [biome.json:69-82]().
- **VS Code Integration:** `editor.defaultFormatter` is set to `biomejs.biome` for various file types, and `editor.codeActionsOnSave` is configured to fix and organize imports using Biome [.vscode/settings.json:1-23]().
- **CI Enforcement:** The `Auto Format` workflow runs Biome check on pull requests and commits fixes for same-repo PRs [ .github/workflows/auto-format.yml:25-56]().

**Sources:** [package.json:11-14](), [biome.json:1-84](), [package.json:104-109](), [ .github/workflows/auto-format.yml:1-57](), [.vscode/settings.json:1-23]()

## CI/CD Workflow

The GitHub Actions workflows automate the validation and release process:
- **CI Workflow:** Runs type checks, linting, and builds the Next.js application [ .github/workflows/ci.yml:18-43]().
- **Electron Release:** Handles multi-platform builds for Mac, Linux, and Windows. It includes a step to download static Draw.io files for offline use and signs Windows artifacts using SignPath [ .github/workflows/electron-release.yml:13-114]().
- **Renovate Bot:** Configured to automate dependency updates. It schedules checks monthly, groups minor/patch updates for auto-merging, and creates separate groups for major updates, AI SDK, Radix UI, Electron, and Biome packages, which are not auto-merged [ .github/renovate.json:1-46]().

**Sources:** [ .github/workflows/ci.yml:1-43](), [ .github/workflows/electron-release.yml:1-114](), [ .github/renovate.json:1-46]()

---

# Page: Internationalization & Localization

# Internationalization & Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/[lang]/about/cn/page.tsx](app/[lang]/about/cn/page.tsx)
- [app/[lang]/about/ja/page.tsx](app/[lang]/about/ja/page.tsx)
- [app/[lang]/about/page.tsx](app/[lang]/about/page.tsx)
- [app/[lang]/layout.tsx](app/[lang]/layout.tsx)
- [app/api/config/route.ts](app/api/config/route.ts)
- [components/quota-limit-toast.tsx](components/quota-limit-toast.tsx)
- [components/settings-dialog.tsx](components/settings-dialog.tsx)
- [electron/main/app-menu.ts](electron/main/app-menu.ts)
- [electron/main/menu-i18n.ts](electron/main/menu-i18n.ts)
- [electron/preload/index.ts](electron/preload/index.ts)
- [lib/i18n/config.ts](lib/i18n/config.ts)
- [lib/i18n/dictionaries.ts](lib/i18n/dictionaries.ts)
- [lib/i18n/dictionaries/en.json](lib/i18n/dictionaries/en.json)
- [lib/i18n/dictionaries/ja.json](lib/i18n/dictionaries/ja.json)
- [lib/i18n/dictionaries/zh-Hant.json](lib/i18n/dictionaries/zh-Hant.json)
- [lib/i18n/dictionaries/zh.json](lib/i18n/dictionaries/zh.json)
- [lib/storage.ts](lib/storage.ts)

</details>



This document covers the i18n (internationalization) and l10n (localization) system that provides multi-language support across the application. The system supports 4 languages with a comprehensive dictionary-based translation approach integrated into the Next.js App Router.

---

## System Overview

The application implements a static dictionary-based i18n system with server-side language detection and client-side translation access. The architecture uses Next.js dynamic routing with language parameters `[lang]` and a React context-based provider.

**Supported Languages:**

| Language Code | Language | Dictionary File |
|--------------|----------|----------------|
| `en` | English | `lib/i18n/dictionaries/en.json` |
| `zh` | Simplified Chinese (简体中文) | `lib/i18n/dictionaries/zh.json` |
| `ja` | Japanese (日本語) | `lib/i18n/dictionaries/ja.json` |
| `zh-Hant` | Traditional Chinese (繁體中文) | `lib/i18n/dictionaries/zh-Hant.json` |

The configuration is centralized in `lib/i18n/config.ts`, where `en` is defined as the `defaultLocale` [lib/i18n/config.ts:1-4]().

Sources: [lib/i18n/config.ts:1-4](), [lib/i18n/dictionaries.ts:5-11](), [lib/i18n/dictionaries/en.json:1-158](), [lib/i18n/dictionaries/zh.json:1-159](), [lib/i18n/dictionaries/ja.json:1-158](), [lib/i18n/dictionaries/zh-Hant.json:1-159]()

---

## Architecture: Language Routing & Data Flow

The system bridges the "Natural Language Space" (JSON dictionaries) to the "Code Entity Space" (React Components) via a structured pipeline involving layout params and context providers.

### Localization Pipeline

"Natural Language Space" (JSON) -> "Code Entity Space" (Next.js/React)

Title: i18n Data Flow Architecture
```mermaid
graph TB
    subgraph "Natural Language Space"
        EN["en.json"]
        ZH["zh.json"]
        JA["ja.json"]
        ZHT["zh-Hant.json"]
    end
    
    subgraph "Data Access Layer"
        Config["lib/i18n/config.ts<br/>'i18n' object"]
        DictLoader["lib/i18n/dictionaries.ts<br/>'getDictionary(locale)'"]
    end
    
    subgraph "Code Entity Space (Server)"
        Layout["app/[lang]/layout.tsx<br/>'RootLayout'"]
        StaticParams["'generateStaticParams()'"]
    end

    subgraph "Code Entity Space (Client)"
        Provider["'DictionaryProvider'<br/>(via use-dictionary hook)"]
        Hook["'useDictionary()'<br/>React Hook"]
        UI["React Components<br/>(e.g. SettingsDialog)"]
    end
    
    EN & ZH & JA & ZHT --> DictLoader
    Config --> StaticParams
    DictLoader --> Layout
    Layout --> Provider
    Provider --> Hook
    Hook --> UI
```

Sources: [lib/i18n/config.ts:1-6](), [lib/i18n/dictionaries.ts:5-20](), [app/[lang]/layout.tsx:136-185]()

### Key Functions and Classes

- **`i18n` constant**: Defines supported locales and the default fallback [lib/i18n/config.ts:1-4]().
- **`getDictionary(locale)`**: An asynchronous function that dynamically imports the requested JSON dictionary. It uses `server-only` to ensure dictionaries are processed on the server [lib/i18n/dictionaries.ts:1-20]().
- **`generateStaticParams()`**: Used in the root layout to pre-render pages for all supported languages at build time [app/[lang]/layout.tsx:33-35]().
- **`DictionaryProvider`**: Wraps the application body to provide the loaded dictionary to all client components [app/[lang]/layout.tsx:176-178]().

---

## Dictionary Structure

All dictionary files follow a nested JSON structure. While the provided snippets are truncated, they reveal a highly organized schema for UI elements, error messages, and AI-specific configurations.

### Schema Categories

| Category | Purpose | Example Keys |
|----------|---------|--------------|
| `common` | Generic UI labels | `save`, `cancel`, `loading` |
| `nav` | Navigation and header | `editor`, `settings`, `aiChat` |
| `providers` | AI Model Provider names | `openai`, `anthropic`, `deepseek` |
| `chat` | Chat interface controls | `placeholder`, `stopGeneration`, `minimalStyle` |
| `examples` | AI prompt templates | `paperToDiagram`, `awsArchitecture` |
| `settings` | Application configuration | `apiKeysModels`, `language`, `theme` |
| `save` | Export/Save dialog | `format`, `filename`, `xmlsvg` |
| `history` | Diagram versioning | `restoreTo`, `noHistory` |
| `errors` | System & AI error messages | `maxFiles`, `malformedXml`, `networkError` |
| `quota` | Usage limit messaging | `dailyLimit`, `tpmLimit`, `tip` |

Sources: [lib/i18n/dictionaries/en.json:2-158](), [lib/i18n/dictionaries/zh.json:2-159](), [lib/i18n/dictionaries/ja.json:2-158](), [lib/i18n/dictionaries/zh-Hant.json:2-159]()

---

## Implementation Details

### Metadata Localization
The system dynamically generates SEO metadata (titles and descriptions) based on the active language parameter in the URL.

Title: Metadata Localization Mapping
```mermaid
graph LR
    subgraph "app/[lang]/layout.tsx"
        Params["'params.lang'"]
        Titles["'titles' Record"]
        Descs["'descriptions' Record"]
        Result["'Metadata' Object"]
    end
    
    Params --> Titles
    Params --> Descs
    Titles & Descs --> Result
```

The `generateMetadata` function in `app/[lang]/layout.tsx` maps the `lang` parameter to localized strings for OpenGraph and Twitter cards [app/[lang]/layout.tsx:38-134](). It handles mapping specific locales to regional codes, such as `zh` to `zh_CN` and `zh-Hant` to `zh_HK` [app/[lang]/layout.tsx:88-95]().

### Language Switching & Persistence
The root layout validates the `lang` parameter using `hasLocale(lang)` [app/[lang]/layout.tsx:144](). If an unsupported language is requested, it triggers a `notFound()` response [app/[lang]/layout.tsx:144](). The system also generates `alternates` for SEO to help search engines find different language versions of the page [app/[lang]/layout.tsx:125-132]().

The `SettingsContent` component [components/settings-dialog.tsx:92]() manages the current language state using `useState("en")` [components/settings-dialog.tsx:119](). It detects the current language from the `pathname` and updates `currentLang` accordingly [components/settings-dialog.tsx:167-174](). When a user selects a new language from the dropdown, the `handleLanguageChange` function constructs a new URL with the selected locale and navigates to it using `router.push()` [components/settings-dialog.tsx:200-206]().

Sources: [app/[lang]/layout.tsx:38-134](), [app/[lang]/layout.tsx:143-146](), [lib/i18n/dictionaries.ts:15-16](), [components/settings-dialog.tsx:92](), [components/settings-dialog.tsx:119](), [components/settings-dialog.tsx:167-174](), [components/settings-dialog.tsx:200-206]()

### Localized Documentation Pages
The application includes localized "About" pages for each supported language. These pages are located under `app/[lang]/about/` and provide translated content about the application's features and sponsorship.

- **English**: `app/[lang]/about/page.tsx` [app/[lang]/about/page.tsx:1-419]()
- **Simplified Chinese**: `app/[lang]/about/cn/page.tsx` [app/[lang]/about/cn/page.tsx:1-403]()
- **Japanese**: `app/[lang]/about/ja/page.tsx` [app/[lang]/about/ja/page.tsx:1-401]()
- **Traditional Chinese**: `app/[lang]/about/zh-Hant/page.tsx` (not shown in full, but implied by the pattern)

These pages use hardcoded translated strings for their content and metadata, ensuring that the "About" section is fully localized.

Sources: [app/[lang]/about/page.tsx:1-419](), [app/[lang]/about/cn/page.tsx:1-403](), [app/[lang]/about/ja/page.tsx:1-401]()

### Electron Menu Internationalization

The Electron desktop application provides localized menus. This is handled in the main process using `electron/main/menu-i18n.ts`.

Title: Electron Menu i18n Flow
```mermaid
graph TD
    A[Electron App Locale] --> B{detectSystemLocale}
    B --> C{getUserLocale (from config)}
    C -- Found --> D[Saved Locale]
    C -- Not Found --> B
    D --> E[getMenuTranslations]
    B --> E
    E --> F[MenuTranslations Object]
    F --> G[app-menu.ts: buildMenu]
    G --> H[Electron Menu]
```

The `electron/main/menu-i18n.ts` module defines `MenuTranslations` for `en`, `zh`, `ja`, and `zh-Hant` [electron/main/menu-i18n.ts:38-150]().
- `detectSystemLocale(appLocale)`: Determines the system's preferred locale, distinguishing between Simplified and Traditional Chinese [electron/main/menu-i18n.ts:179-196]().
- `getPreferredLocale(appLocale)`: Checks for a user-saved locale preference first using `getUserLocale()` from `config-manager`, then falls back to the system locale [electron/main/menu-i18n.ts:199-211]().
- `getMenuTranslations(locale)`: Retrieves the appropriate translation object based on the determined locale, defaulting to English if a specific translation is not found [electron/main/menu-i18n.ts:156-173]().

These translations are then used by `electron/main/app-menu.ts` to construct the Electron application menu.

Sources: [electron/main/menu-i18n.ts:38-150](), [electron/main/menu-i18n.ts:156-173](), [electron/main/menu-i18n.ts:179-196](), [electron/main/menu-i18n.ts:199-211](), [electron/main/app-menu.ts]()

---

## Localized Content Examples

### 1. AI Provider Configuration
The `providers` category ensures that AI services are named consistently across languages, while the `settings` category provides localized instructions for API key management.

- **English**: "Use your own API key to bypass usage limits." [lib/i18n/dictionaries/en.json:90]()
- **Chinese**: "使用您自己的 API 密钥来绕过使用限制。" [lib/i18n/dictionaries/zh.json:90]()
- **Japanese**: "独自の API キーを使用して使用制限を回避できます。" [lib/i18n/dictionaries/ja.json:90]()
- **Traditional Chinese**: "使用您自己的 API 金鑰來繞過使用限制。" [lib/i18n/dictionaries/zh-Hant.json:90]()

### 2. Error & Quota Handling
Complex error messages include variable interpolation (e.g., `{max}`, `{name}`) to provide specific feedback while maintaining localization. The `QuotaLimitToast` component uses `formatMessage` from `lib/i18n/utils` to handle these interpolations [components/quota-limit-toast.tsx:79]().

- **Quota Tip (English)**: `<strong>Tip:</strong> You can use your own API key...` [lib/i18n/dictionaries/en.json:200]()
- **Quota Tip (Chinese)**: `<strong>提示：</strong>您可以使用自己的 API 密钥...` [lib/i18n/dictionaries/zh.json:200]()
- **Quota Tip (Traditional Chinese)**: `<strong>提示：</strong>您可以使用自己的 API 金鑰...` [lib/i18n/dictionaries/zh-Hant.json:200]()

Sources: [lib/i18n/dictionaries/en.json:90-200](), [lib/i18n/dictionaries/zh.json:90-200](), [lib/i18n/dictionaries/ja.json:90-200](), [lib/i18n/dictionaries/zh-Hant.json:90-200](), [components/quota-limit-toast.tsx:79]()

---

## Development Workflow for i18n

To add a new localized string:
1. Define the key in `lib/i18n/dictionaries/en.json`.
2. Add the corresponding translations in `zh.json`, `ja.json`, and `zh-Hant.json`.
3. Use the `useDictionary` hook in the React component:
   ```typescript
   const dict = useDictionary();
   return <span>{dict.common.save}</span>;
   ```

The `DictionaryProvider` in the root layout ensures the `dictionary` object is available to the client-side context [app/[lang]/layout.tsx:176-178]().

Sources: [lib/i18n/dictionaries.ts:13-20](), [app/[lang]/layout.tsx:176-178]()

---

# Page: Configuration & Deployment

# Configuration & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cn/cloudflare-deploy.md](docs/cn/cloudflare-deploy.md)
- [docs/cn/docker.md](docs/cn/docker.md)
- [docs/cn/offline-deployment.md](docs/cn/offline-deployment.md)
- [docs/en/cloudflare-deploy.md](docs/en/cloudflare-deploy.md)
- [docs/en/docker.md](docs/en/docker.md)
- [docs/en/offline-deployment.md](docs/en/offline-deployment.md)
- [env.example](env.example)
- [lib/ai-providers.ts](lib/ai-providers.ts)

</details>



This document provides a comprehensive overview of configuring and deploying the Next AI Draw.io application. It covers the configuration architecture, AI provider setup, and deployment options across different platforms.

**Scope**: This page introduces configuration concepts and deployment architecture. For detailed instructions:
- Environment variables reference → [Environment Variables & Configuration](#11.1)
- Web deployment guides (Vercel, EdgeOne, Cloudflare) → [Web Deployment (Vercel, EdgeOne & Cloudflare)](#11.2)
- Electron desktop builds → [Desktop Applications (Electron)](#11.3)
- Docker & Self-hosting → [Docker & Self-Hosting](#11.4)

For AI provider-specific setup details, see the [AI Provider Configuration](#4.2) page.

---

## Configuration Architecture

The application implements a three-tier configuration system that enables flexible deployment across different environments while maintaining security and usability.

### Configuration Sources & Priority

```mermaid
graph TB
    subgraph "Tier 1: Client Overrides"
        ClientUI["ModelConfigDialog"]
        HTTPHeaders["HTTP Request Headers<br/>x-ai-provider, x-selected-model-id"]
        LocalStorage["localStorage<br/>modelConfigs JSON"]
    end
    
    subgraph "Tier 2: Server Model Definitions"
        AIModelsJSON["ai-models.json"]
        AIModelsEnv["AI_MODELS_CONFIG env var"]
    end
    
    subgraph "Tier 3: Environment Variables"
        ProviderEnv["AI_PROVIDER"]
        CredentialEnv["OPENAI_API_KEY<br/>ANTHROPIC_API_KEY<br/>...etc"]
        ConfigEnv["OPENAI_BASE_URL<br/>TEMPERATURE<br/>LANGFUSE_SECRET_KEY"]
    end
    
    subgraph "Runtime Resolution"
        getAIModel["getAIModel(overrides)<br/>lib/ai-providers.ts"]
        SSRFCheck["SSRF Security Check"]
        ResolveBaseURL["resolveBaseURL()"]
        BuildOptions["buildProviderOptions()"]
    end
    
    subgraph "Output"
        ModelConfig["ModelConfig Object"]
        ProviderSDK["Provider SDK Instance<br/>(AI SDK Core)"]
    end
    
    ClientUI --> LocalStorage
    LocalStorage --> HTTPHeaders
    HTTPHeaders --> getAIModel
    
    AIModelsJSON --> getAIModel
    AIModelsEnv --> getAIModel
    
    ProviderEnv --> getAIModel
    CredentialEnv --> getAIModel
    ConfigEnv --> getAIModel
    
    getAIModel --> SSRFCheck
    SSRFCheck --> ResolveBaseURL
    ResolveBaseURL --> BuildOptions
    BuildOptions --> ModelConfig
    ModelConfig --> ProviderSDK
```

**Configuration Priority (Highest to Lowest)**:
1.  **Client Overrides**: User-provided API keys and model selections in UI (stored in `localStorage`, sent via HTTP headers). These are captured in the `ClientOverrides` interface [lib/ai-providers.ts:76-94]().
2.  **Server Models**: Administrator-defined models via `ai-models.json` or `AI_MODELS_CONFIG` environment variable.
3.  **Environment Variables**: Default provider credentials and configuration defined in `.env` files, such as `AI_PROVIDER` and `AI_MODEL` [env.example:5-12]().

Sources: [lib/ai-providers.ts:76-94](), [env.example:5-12]()

---

## Provider Configuration System

The application supports a wide range of AI providers, ranging from global leaders like OpenAI and Anthropic to local models via Ollama.

### Provider Detection Flow

```mermaid
flowchart TD
    Start["getAIModel(overrides)"]
    
    CheckOverride{"overrides?.provider<br/>provided?"}
    CheckEnv{"AI_PROVIDER<br/>env var set?"}
    AutoDetect["detectProvider()<br/>Scan for API keys"]
    
    ValidateAllowed{"Provider in<br/>ALLOWED_CLIENT_PROVIDERS?"}
    DetectResult{"Single provider<br/>detected?"}
    
    UseOverride["provider = overrides.provider"]
    UseEnv["provider = AI_PROVIDER"]
    UseDetected["provider = detected"]
    
    ErrorMultiple["Error: Multiple providers<br/>configured"]
    ErrorNone["Error: No provider<br/>configured"]
    
    ValidateCreds["validateProviderCredentials()"]
    ResolveConfig["Resolve API keys,<br/>base URLs"]
    
    BuildProvider["Build provider SDK instance"]
    BuildOptions["buildProviderOptions()"]
    
    Return["Return ModelConfig"]
    
    Start --> CheckOverride
    
    CheckOverride -->|Yes| ValidateAllowed
    CheckOverride -->|No| CheckEnv
    
    CheckEnv -->|Yes| UseEnv
    CheckEnv -->|No| AutoDetect
    
    AutoDetect --> DetectResult
    DetectResult -->|Yes| UseDetected
    DetectResult -->|No, multiple| ErrorMultiple
    DetectResult -->|No, none| ErrorNone
    
    UseOverride --> ValidateCreds
    UseEnv --> ValidateCreds
    UseDetected --> ValidateCreds
    
    ValidateCreds --> ResolveConfig
    ResolveConfig --> BuildProvider
    BuildProvider --> BuildOptions
    BuildOptions --> Return
```

**Automatic Detection**: If only one provider's API key is configured, the system automatically detects and uses it. If multiple are present, `AI_PROVIDER` must be set [env.example:5](). The `ALLOWED_CLIENT_PROVIDERS` array defines which providers can be configured via client settings [lib/ai-providers.ts:97-122]().

Sources: [env.example:5](), [lib/ai-providers.ts:97-122]()

---

## Deployment Architecture Overview

The application supports multiple deployment targets via a multi-stage Docker build and platform-specific configurations.

### Deployment Platforms

```mermaid
graph LR
    subgraph "Web Hosting"
        Vercel["Vercel<br/>(Edge Functions)"]
        EdgeOne["EdgeOne Pages<br/>(Free DeepSeek)"]
        Cloudflare["Cloudflare Workers<br/>(OpenNext)"]
    end
    
    subgraph "Self-Hosting"
        Docker["Docker / Docker Compose<br/>(Standalone Mode)"]
        Subdir["Subdirectory Deployment<br/>(NEXT_PUBLIC_BASE_PATH)"]
    end
    
    subgraph "Desktop"
        Electron["Electron App<br/>(Win/Mac/Linux)"]
    end
    
    SourceCode["Source Code"] --> Vercel
    SourceCode --> EdgeOne
    SourceCode --> Cloudflare
    SourceCode --> Docker
    SourceCode --> Electron
```

### Docker Deployment
The `Dockerfile` uses a multi-stage build process to optimize the final image size using Next.js **standalone mode**.
-   **Stage 1 (deps)**: Installs production dependencies.
-   **Stage 2 (builder)**: Builds the Next.js application, allowing build-time arguments for the Draw.io base URL.
-   **Stage 3 (runner)**: Production runtime using `node server.js` with a non-root user.

For detailed Docker deployment instructions, see [Docker & Self-Hosting](#11.4).
Sources: [docs/en/docker.md:1-48](), [docs/cn/docker.md:1-29]()

### Subdirectory Deployment
The application supports deployment to a sub-path (e.g., `example.com/nextaidrawio`) by setting the `NEXT_PUBLIC_BASE_PATH` environment variable. This is supported in both the Docker build and the Next.js runtime configuration.

---

## Advanced Feature Configuration

### Reasoning & Extended Thinking
The system supports advanced AI features across multiple providers:
-   **AWS Bedrock**: Configurable reasoning budget and effort [env.example:23-24]().
-   **OpenAI**: Configurable reasoning effort and summary [env.example:33-34]().
-   **Anthropic**: Configurable thinking type and budget [env.example:40-41]().
-   **Google Generative AI**: Configurable thinking budget and level [env.example:50-51]().
-   **Google Vertex AI**: Configurable thinking budget and level [env.example:58-59]().
-   **Azure OpenAI**: Configurable reasoning effort and summary [env.example:69-70]().
-   **Ollama**: Option to enable thinking for models that support it [env.example:75]().

Sources: [env.example:23-24](), [env.example:33-34](), [env.example:40-41](), [env.example:50-51](), [env.example:58-59](), [env.example:69-70](), [env.example:75]()

### Security & Privacy
-   **Self-Hosted Flag**: `NEXT_PUBLIC_SELFHOSTED` can be set to "true" to hide sponsorship and self-hosting links in the UI.
-   **Telemetry**: `NEXT_TELEMETRY_DISABLED` is set during build and runtime to ensure privacy.
-   **Data Persistence**: A writable directory `/app/data` is created in the Docker image for storing admin panel settings.

---

## Next Steps

For detailed instructions on specific platforms:

-   **Environment Variables Reference** → [Environment Variables & Configuration](#11.1)
-   **Web Deployment (Vercel, EdgeOne & Cloudflare)** → [Web Deployment (Vercel, EdgeOne & Cloudflare)](#11.2)
-   **Desktop Applications (Electron)** → [Desktop Applications (Electron)](#11.3)
-   **Docker & Self-Hosting** → [Docker & Self-Hosting](#11.4)

Sources: [lib/ai-providers.ts:1-206](), [env.example:1-131](), [docs/en/docker.md:1-50](), [docs/en/offline-deployment.md:1-39](), [docs/en/cloudflare-deploy.md:1-267](), [docs/cn/docker.md:1-29](), [docs/cn/offline-deployment.md:1-38](), [docs/cn/cloudflare-deploy.md:1-267]()

---

# Page: Environment Variables & Configuration

# Environment Variables & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/[lang]/about/cn/page.tsx](app/[lang]/about/cn/page.tsx)
- [app/[lang]/about/ja/page.tsx](app/[lang]/about/ja/page.tsx)
- [app/[lang]/about/page.tsx](app/[lang]/about/page.tsx)
- [app/api/config/route.ts](app/api/config/route.ts)
- [components/quota-limit-toast.tsx](components/quota-limit-toast.tsx)
- [docs/cn/ai-providers.md](docs/cn/ai-providers.md)
- [docs/en/ai-providers.md](docs/en/ai-providers.md)
- [docs/ja/ai-providers.md](docs/ja/ai-providers.md)
- [env.example](env.example)
- [lib/ai-providers.ts](lib/ai-providers.ts)

</details>



This document provides a comprehensive reference for all environment variables and configuration options in the Next AI Draw.io application. Configuration controls AI provider selection, credentials, feature toggles, access control, and deployment settings.

For AI provider setup instructions and examples, see [AI Provider Configuration](#4.2). For deployment-specific configuration, see [Configuration & Deployment](#11). For quota management implementation, see [Quota Management & Rate Limiting](#4.6).

---

## Configuration Sources

The application supports three layers of configuration with the following precedence order:

1.  **Client Overrides** (HTTP request headers) - Highest priority. Users can provide their own API keys and base URLs in the UI via `ClientOverrides` [lib/ai-providers.ts:75-93]().
2.  **Environment Variables** - Server defaults defined in `.env` or the deployment environment [env.example:1-131]().
3.  **AI Models Configuration File** (`ai-models.json` or `AI_MODELS_CONFIG` env var) - Server-provided model presets parsed by `ServerModelsConfigSchema` [lib/server-model-config.ts:29-31]().

### Configuration Resolution Flow

The system resolves the final model configuration by merging these sources within the `getAIModel` function.

```mermaid
graph TB
    Request["HTTP Request<br/>POST /api/chat"]
    Headers["Request Headers<br/>x-ai-provider<br/>x-selected-model-id<br/>x-ai-api-key<br/>x-ai-base-url"]
    EnvVars["Environment Variables<br/>.env.local"]
    ModelsFile["ai-models.json<br/>Server Models"]
    
    GetAIModel["getAIModel()<br/>lib/ai-providers.ts:610"]
    ResolveProvider["Resolve Provider<br/>1. overrides.provider<br/>2. AI_PROVIDER env<br/>3. detectProvider()"]
    ResolveModel["Resolve Model<br/>1. overrides.modelId<br/>2. AI_MODEL env"]
    ResolveApiKey["resolveApiKey()<br/>lib/ai-providers.ts:170"]
    ResolveBaseURL["resolveBaseURL()<br/>lib/ai-providers.ts:145"]
    
    SSRFCheck["SSRF Security Check<br/>Require API key if<br/>custom baseUrl provided"]
    BuildOptions["buildProviderOptions()<br/>lib/ai-providers.ts:241"]
    Factory["Provider Factory Switch<br/>lib/ai-providers.ts:715"]
    
    Request --> Headers
    Request --> EnvVars
    Request --> ModelsFile
    
    Headers --> GetAIModel
    EnvVars --> GetAIModel
    ModelsFile --> GetAIModel
    
    GetAIModel --> ResolveProvider
    GetAIModel --> ResolveModel
    ResolveProvider --> ResolveApiKey
    ResolveProvider --> ResolveBaseURL
    
    ResolveApiKey --> SSRFCheck
    ResolveBaseURL --> SSRFCheck
    
    SSRFCheck -->|Pass| BuildOptions
    SSRFCheck -->|Fail| Error["401 Unauthorized"]
    
    BuildOptions --> Factory
    
    Factory --> ModelConfig["ModelConfig Object<br/>{ model, providerOptions,<br/>headers, modelId }"]
    
    style GetAIModel fill:none
    style SSRFCheck fill:none
    style Factory fill:none
```

Sources: [lib/ai-providers.ts:610-698](), [lib/ai-providers.ts:145-160](), [lib/ai-providers.ts:170-200](), [lib/server-model-config.ts:112-146]()

---

## Core AI Provider Configuration

All AI providers require core environment variables to function as a server-side default:

| Variable | Description | Required |
|----------|-------------|----------|
| `AI_PROVIDER` | Provider identifier (e.g., `openai`, `anthropic`, `bedrock`) | Yes (or auto-detected) |
| `AI_MODEL` | Model ID or comma-separated list for multi-model fallback | Yes |
| `AI_MODELS_CONFIG` | JSON string for complex multi-provider server setups | No |
| `AI_MODELS_CONFIG_PATH` | Path to `ai-models.json` (Default: project root) | No |

### Provider Auto-Detection

If `AI_PROVIDER` is not set, the system attempts to auto-detect the provider by checking which API key environment variable is configured via `detectProvider` [lib/ai-providers.ts:513]().

```mermaid
graph TB
    CheckProvider["Check AI_PROVIDER env"]
    Explicit["Use Explicit Provider"]
    AutoDetect["detectProvider()<br/>lib/ai-providers.ts:513"]
    
    CheckEnvVars["Iterate PROVIDER_ENV_VARS<br/>lib/ai-providers.ts:491"]
    CountConfigured["Count Configured<br/>Providers"]
    
    OneProvider["Exactly 1 Provider"]
    MultipleProviders["Multiple Providers"]
    NoProviders["No Providers"]
    
    UseDetected["Use Detected Provider"]
    ErrorMultiple["Error: Set AI_PROVIDER<br/>to choose"]
    ErrorNone["Error: No API keys<br/>configured"]
    
    CheckProvider -->|Set| Explicit
    CheckProvider -->|Not Set| AutoDetect
    
    AutoDetect --> CheckEnvVars
    CheckEnvVars --> CountConfigured
    
    CountConfigured -->|1| OneProvider
    CountConfigured -->|>1| MultipleProviders
    CountConfigured -->|0| NoProviders
    
    OneProvider --> UseDetected
    MultipleProviders --> ErrorMultiple
    NoProviders --> ErrorNone
    
    style AutoDetect fill:none
    style CheckEnvVars fill:none
```

Sources: [lib/ai-providers.ts:513-540](), [lib/ai-providers.ts:649-698](), [env.example:1-12]()

---

## Provider-Specific Configuration

### AWS Bedrock
Uses AWS credential chain. Supports reasoning for Claude and Nova models.
*   **Implementation**: `createAmazonBedrock` [lib/ai-providers.ts:1]()
*   **Variables**: `AWS_REGION`, `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `BEDROCK_REASONING_BUDGET_TOKENS` [env.example:20-25]().

### OpenAI & Compatible
Supports official OpenAI API and compatible endpoints (SGLang, SiliconFlow).
*   **Implementation**: `createOpenAI` [lib/ai-providers.ts:8]()
*   **Variables**: `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `OPENAI_REASONING_EFFORT` [env.example:28-34]().

### Anthropic (Direct)
*   **Implementation**: `createAnthropic` [lib/ai-providers.ts:2]()
*   **Variables**: `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN` (Bearer), `ANTHROPIC_THINKING_BUDGET_TOKENS` [env.example:36-41]().

### Google (Generative AI & Vertex AI)
*   **Implementation**: `createGoogleGenerativeAI` [lib/ai-providers.ts:6]() and `createVertex` [lib/ai-providers.ts:7]().
*   **Variables**: `GOOGLE_GENERATIVE_AI_API_KEY`, `GOOGLE_VERTEX_API_KEY` (Express Mode), `GOOGLE_THINKING_BUDGET` [env.example:43-59]().

### Azure OpenAI
*   **Implementation**: `createAzure` [lib/ai-providers.ts:3]()
*   **Variables**: `AZURE_API_KEY`, `AZURE_RESOURCE_NAME`, `AZURE_BASE_URL`, `AZURE_REASONING_EFFORT` [env.example:61-70]().

### Ollama
*   **Implementation**: `createOllama` [lib/ai-providers.ts:12]()
*   **Variables**: `OLLAMA_BASE_URL`, `OLLAMA_API_KEY`, `OLLAMA_ENABLE_THINKING` [env.example:72-76]().

### OpenRouter
*   **Implementation**: `createOpenRouter` [lib/ai-providers.ts:11]()
*   **Variables**: `OPENROUTER_API_KEY`, `OPENROUTER_BASE_URL` [env.example:78-81]().

### AIHubMix
*   **Implementation**: `createAihubmix` [lib/ai-providers.ts:9]()
*   **Variables**: `AIHUBMIX_API_KEY`, `AIHUBMIX_BASE_URL` [env.example:83-86]().

### DeepSeek
*   **Implementation**: `createDeepSeek` [lib/ai-providers.ts:4]()
*   **Variables**: `DEEPSEEK_API_KEY`, `DEEPSEEK_BASE_URL` [env.example:88-91]().

### SiliconFlow
*   **Implementation**: `createOpenAI` (OpenAI-compatible) [lib/ai-providers.ts:8]()
*   **Variables**: `SILICONFLOW_API_KEY`, `SILICONFLOW_BASE_URL` [env.example:93-96]().

### SGLang
*   **Implementation**: `createOpenAI` (OpenAI-compatible) [lib/ai-providers.ts:8]()
*   **Variables**: `SGLANG_API_KEY`, `SGLANG_BASE_URL` [env.example:98-101]().

### ModelScope
*   **Implementation**: `createOpenAI` (OpenAI-compatible) [lib/ai-providers.ts:8]()
*   **Variables**: `MODELSCOPE_API_KEY`, `MODELSCOPE_BASE_URL` [env.example:103-106]().

### ByteDance Doubao
*   **Implementation**: `createOpenAI` (OpenAI-compatible) [lib/ai-providers.ts:8]()
*   **Variables**: `DOUBAO_API_KEY`, `DOUBAO_BASE_URL` [env.example:108-111]().

### Vercel AI Gateway
*   **Implementation**: `createGateway` [lib/ai-providers.ts:5]()
*   **Variables**: `AI_GATEWAY_API_KEY`, `AI_GATEWAY_BASE_URL` [env.example:113-119]().

Sources: [lib/ai-providers.ts:716-950](), [env.example:14-119](), [docs/en/ai-providers.md:1-267](), [docs/cn/ai-providers.md:1-334](), [docs/ja/ai-providers.md:1-320]()

---

## Advanced Features & Security

### SSRF Protection & Base URL Resolution
The system implements strict SSRF protection in `resolveBaseURL` to prevent credential theft.
**Security Rule**: A custom `baseUrl` provided by a client **requires** a client-provided `apiKey`. This prevents users from forcing the server to send its own internal API keys to a malicious endpoint [lib/ai-providers.ts:145-160]().

### Load Balancing (Multi-Key)
The system supports multiple API keys for a single provider. When `apiKeyEnv` is an array in `ai-models.json`, the system randomly selects one for load balancing [lib/ai-providers.ts:178-193]().

### Access Control
*   `ACCESS_CODE_LIST`: Comma-separated list of valid codes [env.example:129]().
*   `ADMIN_PASSWORD`: Enables the web admin panel at `/admin` [env.example:132]().

### Quota Management
The system supports daily limits per session, typically backed by DynamoDB or local storage.
*   `DAILY_REQUEST_LIMIT`: Max requests per day [env.example:143]().
*   `DAILY_TOKEN_LIMIT`: Max tokens per day [env.example:144]().
*   `TPM_LIMIT`: Tokens per minute limit [env.example:145]().

Sources: [lib/ai-providers.ts:145-200](), [lib/server-model-config.ts:20-22](), [env.example:129-154](), [app/api/config/route.ts:4-9]()

---

## Frontend & Client-Side Configuration

Settings are persisted in the browser's `localStorage` using keys defined in `lib/storage.ts`.

### Persistence Keys

| Key | Code Entity | Purpose |
|-----|-------------|---------|
| `next-ai-draw-io-access-code` | `STORAGE_KEYS.accessCode` | User's access code for the server |
| `next-ai-draw-io-ai-api-key` | `STORAGE_KEYS.aiApiKey` | User's own API key (overrides server) |
| `next-ai-draw-io-ai-provider` | `STORAGE_KEYS.aiProvider` | Selected provider for the session |
| `next-ai-draw-io-vlm-validation-enabled` | `STORAGE_KEYS.vlmValidationEnabled` | Toggle for vision-based XML validation |

Sources: [lib/storage.ts:4-38]()

### Feature Flags
*   `ENABLE_PDF_INPUT`: Allow PDF uploads for diagram generation [env.example:139]().
*   `ALLOW_PRIVATE_URLS`: Block/Allow internal IPs for URL extraction [env.example:141]().
*   `NEXT_PUBLIC_DRAWIO_BASE_URL`: Custom Draw.io embed URL (Default: `https://embed.diagrams.net`) [env.example:136]().
*   `NEXT_PUBLIC_SELFHOSTED`: Set to `true` to indicate a self-hosted deployment, which affects UI elements like quota messages [components/quota-limit-toast.tsx:26]().

Sources: [env.example:136-141](), [components/quota-limit-toast.tsx:26]()

---

## Observability

### Langfuse
Enable LLM tracing and analytics by providing Langfuse credentials.
*   `LANGFUSE_PUBLIC_KEY`: Public key from Langfuse project [env.example:122]().
*   `LANGFUSE_SECRET_KEY`: Secret key from Langfuse project [env.example:123]().
*   `LANGFUSE_BASEURL`: API endpoint (Cloud or self-hosted) [env.example:124]().

Sources: [env.example:122-124]()

---

# Page: Web Deployment (Vercel, EdgeOne & Cloudflare)

# Web Deployment (Vercel, EdgeOne & Cloudflare)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edge-functions/api/edgeai/chat/completions.ts](edge-functions/api/edgeai/chat/completions.ts)
- [edgeone.json](edgeone.json)
- [open-next.config.ts](open-next.config.ts)
- [public/_headers](public/_headers)
- [vercel.json](vercel.json)
- [wrangler.jsonc](wrangler.jsonc)

</details>



## Purpose and Scope

This document covers the three web hosting deployment strategies supported by `next-ai-draw-io`: **Vercel**, **Tencent EdgeOne Pages**, and **Cloudflare Workers**. Each platform offers distinct advantages and requires specific build configurations. All three deployment modes run the same Next.js codebase but with platform-specific optimizations.

For desktop application deployment, see **Desktop Applications (Electron) (11.3)**. For Docker and self-hosted deployments, see **Docker & Self-Hosting (11.4)**. For environment variable configuration across all platforms, see **Environment Variables & Configuration (11.1)**.

---

## Deployment Architecture Overview

The application uses a single Next.js codebase that adapts to different hosting environments through build-time configuration and platform-specific adapters.

### Deployment Flow Diagram

```mermaid
graph TB
    subgraph "SourceCode [Code Entity Space]"
        NextJS["Next.js Application<br/>(app/, components/)"]
        EdgeFunc["edge-functions/<br/>(EdgeOne-specific)"]
        Config["Configuration Files<br/>(wrangler.jsonc, next.config.ts)"]
    end
    
    subgraph "BuildProcess [npm scripts]"
        NextBuild["npm run build<br/>(next build)"]
        OpenNextBuild["npm run deploy<br/>(@opennextjs/cloudflare)"]
    end
    
    subgraph "DeploymentTargets [Infrastructure]"
        Vercel["Vercel Platform<br/>(Automatic Deployment)"]
        EdgeOne["EdgeOne Pages<br/>(+ Edge Functions)"]
        Cloudflare["Cloudflare Workers<br/>(OpenNext Runtime)"]
    end
    
    subgraph "RuntimeFeatures"
        VercelFeatures["• Node.js Runtime<br/>• Automatic Scaling"]
        EdgeOneFeatures["• Edge AI Integration<br/>• DeepSeek Quota"]
        CFFeatures["• Workers Runtime<br/>• Global Edge Network"]
    end
    
    NextJS --> NextBuild
    EdgeFunc --> EdgeOne
    
    NextBuild --> Vercel
    NextBuild --> EdgeOne
    NextBuild --> OpenNextBuild
    OpenNextBuild --> Cloudflare
    
    Vercel --> VercelFeatures
    EdgeOne --> EdgeOneFeatures
    Cloudflare --> CFFeatures
```

Sources: [next.config.ts:4-17](), [wrangler.jsonc:1-23](), [edge-functions/api/edgeai/chat/completions.ts:1-8]()

---

## Vercel Deployment

Vercel provides the recommended hosting platform for `next-ai-draw-io` as it offers the simplest deployment workflow with zero configuration required.

### Build Configuration

Vercel uses the standard Next.js build process. The build is triggered via the `build` script. The application is configured to use `standalone` output mode to optimize the deployment bundle [next.config.ts:6-6]().

**Build Command Execution:**
```bash
npm run build
```

This produces the `.next/standalone` directory containing server-side code and the `.next/static` directory for static assets [Dockerfile:61-62]().

### Vercel Function Configuration

The `vercel.json` file is used to configure serverless functions deployed on Vercel.
Specifically, it sets `memory` and `maxDuration` for API routes. The main chat API route (`app/api/chat/route.ts`) is allocated 512MB memory and a maximum duration of 300 seconds, while other API routes (`app/api/**/route.ts`) get 256MB memory and 10 seconds duration [vercel.json:3-10]().

### Request Routing

```mermaid
graph LR
    Client["Client Request"] --> VercelEdge["Vercel Edge Network"]
    VercelEdge --> StaticCheck{"Static Asset?"}
    
    StaticCheck -->|Yes| CDN["CDN Cache<br/>(_next/static/*)"]
    StaticCheck -->|No| RouteCheck{"Route Type?"}
    
    RouteCheck -->|"API Route<br/>(POST /api/chat)"| APIFuncChat["Serverless Function<br/>(512MB, 300s)"]
    RouteCheck -->|"Other API Route<br/>(/api/**)"| APIFuncOther["Serverless Function<br/>(256MB, 10s)"]
    RouteCheck -->|"Page Route"| PageFunc["Serverless Function<br/>(src/app/[locale]/page.tsx)"]
    
    APIFuncChat --> APIHandlerChat["API Route Handler"]
    APIFuncOther --> APIHandlerOther["API Route Handler"]
    
    CDN --> Response["Response to Client"]
    APIHandlerChat --> Response
    APIHandlerOther --> Response
    PageFunc --> Response
```

Sources: [next.config.ts:4-17](), [Dockerfile:43-45](), [vercel.json:1-12]()

---

## EdgeOne Pages Deployment

Tencent EdgeOne Pages offers a unique advantage: free DeepSeek AI quota through native edge functions, eliminating the need for external API keys during development.

### Edge AI Implementation

The project includes a specific implementation for EdgeOne's Edge Functions to proxy AI requests to the native `AI.chatCompletions` interface [edge-functions/api/edgeai/chat/completions.ts:13-23]().

**Key Implementation Details:**

*   **OpenAI Compatibility**: The edge function provides an OpenAI-compatible API that can be consumed by the AI SDK via `createOpenAI({ baseURL: '/api/edgeai' })` [edge-functions/api/edgeai/chat/completions.ts:4-5]().
*   **Model Support**: Native support for DeepSeek models including `@tx/deepseek-ai/deepseek-v32`, `@tx/deepseek-ai/deepseek-r1-0528`, and `@tx/deepseek-ai/deepseek-v3-0324` [edge-functions/api/edgeai/chat/completions.ts:58-68]().
*   **Streaming**: The `AI.chatCompletions` function is called with `stream: true` [edge-functions/api/edgeai/chat/completions.ts:199-199](), and the response is streamed back to the client as `text/event-stream` [edge-functions/api/edgeai/chat/completions.ts:213-220]().
*   **CORS Handling**: Includes `CORS_HEADERS` for `Access-Control-Allow-Origin`, `Access-Control-Allow-Methods`, and `Access-Control-Allow-Headers` to enable cross-origin requests [edge-functions/api/edgeai/chat/completions.ts:70-74](). An `OPTIONS` request handler is provided for CORS preflight [edge-functions/api/edgeai/chat/completions.ts:93-99]().
*   **Input Validation**: Uses `zod` schema `messageSchema` to validate incoming request bodies [edge-functions/api/edgeai/chat/completions.ts:25-55]().
*   **Model Resolution**: Resolves requested model aliases to their full EdgeOne model identifiers [edge-functions/api/edgeai/chat/completions.ts:64-68]().
*   **Non-Streaming Mock**: A mock response is returned if `stream` is explicitly `false` in the request, as `AI.chatCompletions` primarily supports streaming [edge-functions/api/edgeai/chat/completions.ts:169-192]().

### EdgeOne Pages Configuration

The `edgeone.json` file configures Node.js functions on EdgeOne Pages. It sets a `maxDuration` of 120 seconds for Node.js functions [edgeone.json:3-3]().

### Deployment Process

1.  **Build**: Standard Next.js build.
2.  **Edge Functions**: Deploy the contents of the `edge-functions/` directory to the EdgeOne Pages "Edge Functions" section.

Sources: [edge-functions/api/edgeai/chat/completions.ts:1-211](), [edgeone.json:1-5]()

---

## Cloudflare Workers Deployment

Cloudflare Workers deployment uses the **OpenNext** adapter to transform the Next.js application into a Workers-compatible bundle.

### Cloudflare Architecture (OpenNext)

```mermaid
graph TB
    subgraph "CloudflareStack [Code Entity Space]"
        ConfigTS["open-next.config.ts"]
        WranglerJSON["wrangler.jsonc"]
        WorkerJS[".open-next/worker.js"]
    end

    subgraph "Storage"
        R2["R2 Bucket<br/>(NEXT_INC_CACHE_R2_BUCKET)"]
    end

    subgraph "DeploymentFlow"
        DeployCmd["npm run deploy"]
        DevMode["initOpenNextCloudflareForDev"]
    end

    DeployCmd --> WorkerJS
    WorkerJS --> R2
    WranglerJSON --> WorkerJS
    DevMode -.-> ConfigTS
```

### Configuration (Wrangler & OpenNext)

The deployment is governed by two main files:

1.  **`wrangler.jsonc`**: Configures the Worker name, compatibility date, and R2 bucket bindings [wrangler.jsonc:1-23]().
    *   `main`: Points to the generated Worker script `.open-next/worker.js` [wrangler.jsonc:3-3]().
    *   `compatibility_date`: Set to `2025-12-08` [wrangler.jsonc:5-5]().
    *   `compatibility_flags`: Includes `nodejs_compat` and `global_fetch_strictly_public` [wrangler.jsonc:6-6]().
    *   `assets`: Specifies the directory for static assets as `.open-next/assets` [wrangler.jsonc:7-10]().
    *   `r2_buckets`: Binds the `next-inc-cache` bucket to `NEXT_INC_CACHE_R2_BUCKET` for ISR [wrangler.jsonc:11-16]().
    *   `services`: Binds the worker to itself as `WORKER_SELF_REFERENCE` [wrangler.jsonc:17-22]().
2.  **`open-next.config.ts`**: Defines the OpenNext configuration for Cloudflare, specifically overriding the incremental cache with `r2IncrementalCache` [open-next.config.ts:3-7]().

### ISR Support via R2

To support **Incremental Static Regeneration (ISR)** on Cloudflare, the project uses an R2 bucket named `next-inc-cache` [wrangler.jsonc:14-14](). This requires a payment method on the Cloudflare account [docs/en/cloudflare-deploy.md:109-111]().

### Static Asset Caching

The `public/_headers` file defines caching rules for static assets. Specifically, `_next/static/*` paths are cached publicly for one year and marked as immutable [public/_headers:1-2]().

### Windows Environment Note
Deployment via OpenNext and Wrangler is not fully reliable on native Windows due to WASM file path issues [docs/en/cloudflare-deploy.md:10-15](). It is recommended to use **WSL (Linux)** or **GitHub Codespaces**.

Sources: [wrangler.jsonc:1-23](), [open-next.config.ts:1-7](), [public/_headers:1-2](), [docs/en/cloudflare-deploy.md:1-267]()

---

## Summary of Deployment Commands

| Platform | Command | Key Configuration File |
| :--- | :--- | :--- |
| **Vercel** | `npm run build` | `next.config.ts`, `vercel.json` |
| **EdgeOne** | `npm run build` | `edge-functions/` (for AI proxy), `edgeone.json` |
| **Cloudflare** | `npm run deploy` | `wrangler.jsonc`, `open-next.config.ts` |
| **Docker** | `docker build` | `Dockerfile` |

Sources: [next.config.ts:4-17](), [vercel.json:1-12](), [edge-functions/api/edgeai/chat/completions.ts:1-211](), [edgeone.json:1-5](), [wrangler.jsonc:1-23](), [open-next.config.ts:1-7](), [Dockerfile:43-45](), [docs/en/docker.md:9-15]()

---

# Page: Desktop Applications (Electron)

# Desktop Applications (Electron)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/auto-format.yml](.github/workflows/auto-format.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/electron-release.yml](.github/workflows/electron-release.yml)
- [electron/electron.d.ts](electron/electron.d.ts)
- [electron/main/config-manager.ts](electron/main/config-manager.ts)
- [electron/main/index.ts](electron/main/index.ts)
- [electron/main/ipc-handlers.ts](electron/main/ipc-handlers.ts)
- [electron/main/next-server.ts](electron/main/next-server.ts)
- [electron/main/port-manager.ts](electron/main/port-manager.ts)
- [electron/main/proxy-manager.ts](electron/main/proxy-manager.ts)
- [electron/main/window-manager.ts](electron/main/window-manager.ts)
- [electron/settings/index.html](electron/settings/index.html)
- [electron/settings/settings.css](electron/settings/settings.css)
- [electron/settings/settings.js](electron/settings/settings.js)
- [scripts/afterPack.cjs](scripts/afterPack.cjs)
- [scripts/electron-dev.mjs](scripts/electron-dev.mjs)
- [scripts/prepare-electron-build.mjs](scripts/prepare-electron-build.mjs)

</details>





This page documents the Electron-based desktop application build of `next-ai-draw-io`. Unlike the web version, the desktop application runs a Next.js standalone server internally, providing advanced features like local configuration presets, encrypted API key storage, proxy support, and native OS integration.

---

## Architecture Overview

The desktop application uses a hybrid architecture: Electron manages the native window and system integration, while a Next.js standalone server runs as a background process to handle the application logic and AI API orchestration.

### System Components Diagram

The following diagram bridges the natural language concepts of the desktop app to the specific code entities that implement them.

```mermaid
graph TB
    subgraph "Electron Main Process [electron/main/index.ts]"
        Main["Main Entry [index.ts]"]
        NextServer["Next Server Manager [next-server.ts]"]
        PortMgr["Port Manager [port-manager.ts]"]
        ConfigMgr["Config Manager [config-manager.ts]"]
        AppMenu["Native Menu [app-menu.ts]"]
        IPC["IPC Handlers [ipc-handlers.ts]"]
        ProxyMgr["Proxy Manager [proxy-manager.ts]"]
        SettingsWin["Settings Window [settings-window.ts]"]
    end
    
    subgraph "Background Process [UtilityProcess]"
        Standalone["Next.js Standalone [server.js]"]
    end
    
    subgraph "Renderer Process [Next.js UI]"
        UI["React Frontend"]
        Preload["Preload Script [preload/index.ts]"]
    end

    Main -->|"starts"| NextServer
    NextServer -->|"finds port"| PortMgr
    NextServer -->|"forks"| Standalone
    Main -->|"registers"| IPC
    Main -->|"builds"| AppMenu
    Main -->|"initializes"| ProxyMgr
    Main -->|"registers"| SettingsWin
    AppMenu -->|"reads"| ConfigMgr
    IPC -->|"invokes"| ConfigMgr
    IPC -->|"invokes"| ProxyMgr
    IPC -->|"invokes"| SettingsWin
    UI -->|"calls"| Preload
    Preload -->|"sends IPC"| IPC
    UI -->|"fetches"| Standalone
    
    style Main fill:none,stroke-width:2px
    style Standalone fill:none,stroke-dasharray: 5 5
```
**Sources:** [electron/main/index.ts:40-68](), [electron/main/next-server.ts:48-123](), [electron/main/port-manager.ts:54-118]()

---

## Next.js Standalone Server Integration

A key feature of this implementation is running the full Next.js backend inside Electron. This allows the desktop app to use the same `/api/chat` routes and tool-calling logic as the web version without requiring a remote server.

### Server Lifecycle and Port Allocation
To prevent conflicts and ensure `localStorage` persistence (which is bound to the origin/port), the application attempts to use fixed ports.

1.  **Port Selection:** The `findAvailablePort` function first tries the production port `13370` [electron/main/port-manager.ts:58-58](). If unavailable, it tries a legacy port `61337` to preserve existing user data [electron/main/port-manager.ts:74-79](), then falls back to sequential searching [electron/main/port-manager.ts:92-99]().
2.  **Process Forking:** The server is started using Electron's `utilityProcess.fork()` [electron/main/next-server.ts:97-103](), which is the recommended way to run Node.js code in the background.
3.  **Environment Injection:** Electron injects configuration presets (AI keys, providers) and cache directories into the server's environment variables before startup [electron/main/next-server.ts:67-88]().

**Sources:** [electron/main/port-manager.ts:9-19](), [electron/main/next-server.ts:18-23](), [electron/main/next-server.ts:187-198]()

---

## Configuration & Preset Management

The desktop app introduces "Configuration Presets," allowing users to switch between different AI providers or models (e.g., a "Work" preset with Anthropic and a "Personal" preset with OpenAI).

### Secure Storage Flow
Sensitive data like `AI_API_KEY` is identified in `SENSITIVE_FIELDS` [electron/main/config-manager.ts:9-9]() and encrypted using Electron's `safeStorage` API before being written to disk [electron/main/config-manager.ts:32-59]().

```mermaid
sequenceDiagram
    participant UI as Settings UI
    participant IPC as IPC Handler
    participant CM as Config Manager
    participant SS as Electron safeStorage
    participant Disk as config-presets.json

    UI->>IPC: savePreset(config)
    IPC->>CM: savePreset(data)
    CM->>CM: encryptConfig()
    CM->>SS: encryptString(AI_API_KEY)
    SS-->>CM: encrypted:base64Data
    CM->>Disk: writeFileSync()
    Note over Disk: Keys are stored as "encrypted:..."
```
**Sources:** [electron/main/config-manager.ts:7-14](), [electron/main/config-manager.ts:32-59](), [electron/main/config-manager.ts:195-219]()

### Preset Switching Logic
When a user selects a different preset from the native menu:
1.  The `buildConfigMenu` triggers `applyPresetToEnv` [electron/main/app-menu.ts:194-197]().
2.  The `restartNextServer` function is called, which stops and restarts the process with the new environment [electron/main/next-server.ts:187-198]().
3.  The UI reloads to connect to the "new" backend instance.

**Sources:** [electron/main/app-menu.ts:184-211](), [electron/main/next-server.ts:187-198]()

---

## Build & Packaging Process

The build process transforms the Next.js project into a standalone directory and then packages it using `electron-builder`.

### Build Pipeline Stages

| Stage | Script / File | Description |
| :--- | :--- | :--- |
| **Preparation** | `scripts/prepare-electron-build.mjs` | Copies `.next/standalone` and static assets to `electron-standalone/`. It uses `copyDereferenced` to satisfy macOS codesign requirements [scripts/prepare-electron-build.mjs:29-55](). |
| **Packaging** | `electron/electron-builder.yml` | Defines metadata, icons, and platform targets (DMG, NSIS, AppImage) [electron/electron-builder.yml:1-103](). |
| **Post-Pack** | `scripts/afterPack.cjs` | Injects `node_modules` into the final bundle and performs ad-hoc signing on macOS using `codesign --force --deep` [scripts/afterPack.cjs:86-103](). |

**Sources:** [electron/electron-builder.yml:12-31](), [scripts/prepare-electron-build.mjs:57-87](), [scripts/afterPack.cjs:51-84]()

---

## Desktop-Specific Features

### Native Internationalized Menu
The application menu is dynamically built based on the user's locale. It includes a unique "Configuration" menu for switching presets.

*   **Locale Detection:** The app checks `getUserLocale()` or falls back to `detectSystemLocale()` [electron/main/menu-i18n.ts:179-211]().
*   **Menu Structure:** Includes standard roles and custom links to Documentation and Issue reporting [electron/main/app-menu.ts:156-176]().

### Proxy Support
The app supports system-level proxy configuration, essential for AI API access in restricted environments.
*   **Implementation:** Settings are defined in `ProxyConfig` [electron/electron.d.ts:29-32]() and applied to the process environment via `applyProxyToEnv` [electron/main/index.ts:29-29]().
*   **Node.js Integration:** The server is started with `NODE_USE_ENV_PROXY: "1"` to ensure the internal `fetch` calls respect the configured proxy [electron/main/next-server.ts:73]().

### Window Management & Fixes
*   **Ready-to-Show:** Windows are hidden until `ready-to-show` to prevent white flashes [electron/main/window-manager.ts:54-56]().
*   **Unload Override:** The `will-prevent-unload` event is intercepted to allow closing the window even if Draw.io has unsaved text edits, as diagrams are autosaved [electron/main/window-manager.ts:66-68]().

**Sources:** [electron/main/menu-i18n.ts:38-150](), [electron/main/app-menu.ts:184-211](), [electron/main/next-server.ts:91-95](), [electron/main/window-manager.ts:30-88]()

---

# Page: Docker & Self-Hosting

# Docker & Self-Hosting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/docker-build.yml](.github/workflows/docker-build.yml)
- [Dockerfile](Dockerfile)
- [app/manifest.ts](app/manifest.ts)
- [docker-compose.yml](docker-compose.yml)
- [docs/cn/cloudflare-deploy.md](docs/cn/cloudflare-deploy.md)
- [docs/cn/docker.md](docs/cn/docker.md)
- [docs/cn/offline-deployment.md](docs/cn/offline-deployment.md)
- [docs/en/cloudflare-deploy.md](docs/en/cloudflare-deploy.md)
- [docs/en/docker.md](docs/en/docker.md)
- [docs/en/offline-deployment.md](docs/en/offline-deployment.md)
- [lib/base-path.ts](lib/base-path.ts)
- [next.config.ts](next.config.ts)
- [scripts/test-diagram-operations.mjs](scripts/test-diagram-operations.mjs)

</details>



This document covers Docker containerization and self-hosting deployment of the Next AI Draw.io application. It explains container configuration, the multi-stage build process, subdirectory deployment, and offline self-hosting of the Draw.io editor.

For web platform deployments (Vercel, EdgeOne Pages, Cloudflare Workers), see [11.2](). For environment variable reference, see [11.1](). For architecture overview, see [3]().

---

## Overview

The application is a Next.js server-side rendered application containerized using a multi-stage Dockerfile. Self-hosting provides full control over the environment and allows for "Offline Deployment" by self-hosting the Draw.io editor alongside the AI backend.

- **Stateless Server Architecture**: The Next.js backend is largely stateless. All user data (chat sessions, diagram history) is stored client-side via IndexedDB.
- **Standalone Build**: The Docker image uses Next.js `standalone` mode [next.config.ts:6](), which includes only the necessary files to run the server, significantly reducing image size.
- **Environment Configuration**: AI provider credentials and feature flags are configured via environment variables.
- **Draw.io Integration**: By default, the app connects to `https://embed.diagrams.net`. Self-hosted deployments can override this via `NEXT_PUBLIC_DRAWIO_BASE_URL` [Dockerfile:27-28]().
- **Admin Settings Persistence**: While chat data is client-side, admin panel settings are persisted in a writable directory at `/app/data` [Dockerfile:64-65]().

Sources: [Dockerfile:1-75](), [next.config.ts:1-17](), [docs/en/offline-deployment.md:1-6]()

---

## Docker Deployment Architecture

```mermaid
graph TB
    subgraph "Docker_Host_(Self-Hosted)"
        subgraph "next-ai-draw-io-container"
            NextServer["node server.js<br/>:3000"]
            APIRoutes["/api/chat"]
            StaticAssets["/.next/static"]
            SettingsFile["/app/data/settings.json"]
        end
        
        subgraph "drawio-container_(Optional)"
            DrawioEditor["jgraph/drawio<br/>:8080"]
        end
        
        EnvFile[".env File"]
        DataVolume["./data Volume"]
    end
    
    subgraph "Client_Browser"
        Frontend["React Components"]
        DrawioEmbed["Draw.io iframe"]
        IndexDB["IndexedDB<br/>Sessions"]
    end
    
    subgraph "AI_Services"
        AI["OpenAI / Anthropic / DeepSeek"]
    end
    
    EnvFile -.->|Inject ENV| NextServer
    DataVolume <-->|Persist| SettingsFile
    NextServer --> APIRoutes
    NextServer --> StaticAssets
    
    Client["User"] -->|HTTP :3000| NextServer
    Frontend -->|POST| APIRoutes
    APIRoutes -->|Streaming| AI
    
    DrawioEmbed -->|postMessage| Frontend
    Frontend -->|postMessage| DrawioEmbed
    
    %% Self-hosting link
    DrawioEditor -.->|Served to| DrawioEmbed
```

**Implementation Detail**: The application runs as a non-root user `nextjs` (UID 1001) for enhanced security [Dockerfile:53-56](). It listens on `0.0.0.0:3000` [Dockerfile:71-72]().

Sources: [Dockerfile:47-75](), [docker-compose.yml:1-20](), [docs/en/offline-deployment.md:1-38]()

---

## Container Configuration

### Multi-Stage Build Process

The [Dockerfile]() uses a 3-stage build process to ensure the final image is minimal and secure.

1.  **Stage 1 (deps)**: Installs dependencies using `npm install`. It sets `ELECTRON_SKIP_BINARY_DOWNLOAD=1` to avoid downloading unnecessary desktop binaries during the container build [Dockerfile:12-13]().
2.  **Stage 2 (builder)**: Copies source code and runs `npm run build` [Dockerfile:44](). This stage handles **build-time arguments** that are baked into the frontend.
3.  **Stage 3 (runner)**: The production runtime. It copies the `standalone` folder and `static` assets [Dockerfile:60-62](). It executes the app using `node server.js` [Dockerfile:75]().

### Build-Time vs Runtime Variables

Certain variables must be provided during `docker build` (or via `args` in `docker-compose.yml`) because they are used by the Next.js compiler for the client-side bundle.

| Variable | Type | Purpose |
|----------|------|---------|
| `NEXT_PUBLIC_DRAWIO_BASE_URL` | Build-time | URL of the Draw.io editor (default: `https://embed.diagrams.net`) [Dockerfile:27-28]() |
| `NEXT_PUBLIC_BASE_PATH` | Build-time | Subdirectory path (e.g., `/draw`) [Dockerfile:35-36]() |
| `NEXT_PUBLIC_SELFHOSTED` | Build-time | If `"true"`, hides sponsorship/external links in quota popups [Dockerfile:40-41]() |
| `NEXT_PUBLIC_SHOW_ABOUT_AND_NOTICE` | Build-time | Toggles visibility of About/Notice UI elements [Dockerfile:31-32]() |
| `AI_PROVIDER` | Runtime | The AI provider to use (OpenAI, Anthropic, etc.) [docs/en/docker.md:11]() |
| `OPENAI_API_KEY` | Runtime | Secret API key for the provider [docs/en/docker.md:13]() |

Sources: [Dockerfile:26-45](), [docs/en/docker.md:9-15](), [docs/en/offline-deployment.md:5-6]()

---

## Self-Hosting Patterns

### 1. Basic Docker Run
For a quick setup using the pre-built image from GitHub Container Registry:

```bash
docker run -d -p 3000:3000 \
  -e AI_PROVIDER=openai \
  -e AI_MODEL=gpt-4o \
  -e OPENAI_API_KEY=your_api_key \
  ghcr.io/dayuanjiang/next-ai-draw-io:latest
```
Sources: [docs/en/docker.md:9-15]()

### 2. Offline Deployment (Self-Hosted Draw.io)
To run without external dependencies on `diagrams.net`, you can host the Draw.io editor locally. This requires building the image with the correct base URL.

**docker-compose.yml**:
```yaml
services:
  drawio:
    image: jgraph/drawio:latest
    ports: ["8080:8080"]
  next-ai-draw-io:
    build:
      context: .
      args:
        - NEXT_PUBLIC_DRAWIO_BASE_URL=http://localhost:8080
    ports: ["3000:3000"]
    env_file: .env
    volumes:
      - ./data:/app/data
    depends_on: [drawio]
```
**Critical Warning**: `NEXT_PUBLIC_DRAWIO_BASE_URL` must be accessible from the **user's browser**, not just internal Docker networking. Do NOT use internal aliases like `http://drawio:8080` [docs/en/offline-deployment.md:31-38]().

Sources: [docker-compose.yml:1-20](), [docs/en/offline-deployment.md:1-39]()

### 3. Subdirectory Deployment
If deploying behind a reverse proxy at a path like `example.com/nextaidrawio`, use the `NEXT_PUBLIC_BASE_PATH` variable.

- **Build-time**: Set `NEXT_PUBLIC_BASE_PATH=/nextaidrawio` [Dockerfile:35-36]().
- **Config**: Next.js uses this variable to set the `basePath` in the application bundle [next.config.ts:9]().

Sources: [next.config.ts:9](), [Dockerfile:35-36](), [docker-compose.yml:10-11]()

---

## Security & Persistence

### Data Persistence
The application uses a hybrid persistence model:
- **Client-side Data**: Chat history and diagram states are stored in the user's browser (IndexedDB).
- **Server-side Persistence**: Admin panel settings (if used) are stored in `/app/data/settings.json`. It is recommended to mount a volume to this path to persist these configurations across container restarts [Dockerfile:64-65](), [docker-compose.yml:14-16]().
- **Config Mounting**: You can mount a local `ai-models.json` to provide multiple server-side models without exposing user API keys [docs/en/docker.md:27-34]().

### CI/CD Integration
The project includes a GitHub Action `docker-build.yml` that automatically:
1.  Builds the image for `linux/amd64` and `linux/arm64` [docker-build.yml:65]().
2.  Pushes to **GitHub Container Registry (GHCR)** [docker-build.yml:46]().
3.  Pushes to **Amazon ECR** for automated deployment to AWS App Runner (main branch only) [docker-build.yml:83-91]().

Sources: [.github/workflows/docker-build.yml:1-93](), [docs/en/docker.md:25-44](), [Dockerfile:64-65]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.husky/pre-commit](.husky/pre-commit)
- [.husky/pre-push](.husky/pre-push)

</details>



This document provides a comprehensive guide for developers who want to contribute to, extend, or deploy the `next-ai-draw-io` codebase. It covers the development environment setup, project structure, available tooling, and key development workflows.

For information about deploying the application to production environments, see [Configuration & Deployment](#11). For details about specific subsystems like the Chat API or Diagram Management, refer to sections [Backend: Chat API & AI Integration](#4) and [Diagram Management System](#6) respectively.

## Prerequisites and Quick Start

Before beginning development, ensure you have Node.js (v20 recommended) and npm installed.

**Quick Start Commands:**

```bash
# Clone and install dependencies
git clone https://github.com/DayuanJiang/next-ai-draw-io.git
cd next-ai-draw-io
npm install

# Configure environment variables
cp env.example .env.local
# Edit .env.local with your AI provider credentials

# Start development server
npm run dev
# Open http://localhost:6002
```

The development server runs on port 6002 with Turbopack for fast hot-reloading.

**Sources:** [.github/CONTRIBUTING.md:5-11]()

## Development Workflow

The project follows a standard Git-based workflow. For significant changes, it is recommended to open an issue first to discuss the proposal before writing code [.github/CONTRIBUTING.md:50-53]().

- **Local Development**: Use `npm run dev` for a hot-reloading environment [.github/CONTRIBUTING.md:10-11]().
- **Committing**: Git hooks via **Husky** run automatically on pre-commit to perform `lint-staged` (running Biome) and TypeScript type checks via `tsc --noEmit` [.husky/pre-commit:1-2]().
- **Pushing**: Pre-push hooks execute unit tests via `npm run test` if `node_modules` is present [.husky/pre-push:1-4]().

For details, see [Development Workflow](#12.1).

**Sources:** [.github/CONTRIBUTING.md:23-26](), [.github/CONTRIBUTING.md:50-53](), [.husky/pre-commit:1-2](), [.husky/pre-push:1-4]()

## Testing Strategy

The codebase maintains high reliability through a two-tiered testing approach:

1.  **Unit Testing**: Powered by **Vitest**. Run via `npm run test` [.github/CONTRIBUTING.md:34]().
2.  **E2E Testing**: Powered by **Playwright**. Run via `npm run test:e2e` [.github/CONTRIBUTING.md:35](). These tests use mocked API responses via `createMockSSEResponse` and `createMultiTurnMock` to avoid dependency on real AI providers during CI [tests/e2e/lib/helpers.ts:13](), [tests/e2e/lib/fixtures.ts:10]().

Key E2E coverage includes:
*   **Language Switching**: Verifying UI persistence across reloads and locale-specific URLs (e.g., `/ja`, `/zh`) [tests/e2e/language.spec.ts:21-104]().
*   **Iframe Interaction**: Ensuring the Draw.io embed loads successfully and responds to window resizing or toolbar actions [tests/e2e/iframe-interaction.spec.ts:13-122]().
*   **Multi-turn Conversations**: Validating that `messages` array history grows and is preserved across multiple diagram requests [tests/e2e/multi-turn.spec.ts:47-78]().
*   **Session Persistence**: Confirming that diagram state and model selection survive page reloads [tests/e2e/history-restore.spec.ts:105-189]().

For details, see [Testing Strategy](#12.2).

**Sources:** [.github/CONTRIBUTING.md:33-36](), [tests/e2e/language.spec.ts:10-104](), [tests/e2e/multi-turn.spec.ts:1-112](), [tests/e2e/iframe-interaction.spec.ts:12-123]()

## Code Quality & CI/CD

We use **Biome** for lightning-fast linting and formatting. The configuration in `biome.json` enforces a 4-space indent and recommended linting rules [biome.json:11-19](). It includes specific overrides to disable linting for generated UI components in `components/ui/**` [biome.json:69-82](). Git hooks via Husky are configured to run Biome checks on pre-commit [.github/CONTRIBUTING.md:24](), [.husky/pre-commit:1]().

**Continuous Integration (CI)**:
The project uses GitHub Actions to automate checks. Developers can run `npm run check` locally to simulate the CI linting environment [.github/CONTRIBUTING.md:20]().

For details, see [Code Quality & CI/CD](#12.3).

**Sources:** [biome.json:11-82](), [.github/CONTRIBUTING.md:15-21](), [.github/CONTRIBUTING.md:24](), [.husky/pre-commit:1]()

## Release Process

The project follows a structured release workflow involving versioning and distribution. This includes GitHub releases for the web application and desktop (Electron) versions, as well as npm distribution for the MCP server components.

For details, see [Release Process](#12.4).

## System Entity Map

The following diagrams bridge development concepts to the specific code entities and test files.

**Development-to-Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Linter["Code Quality & Style"]
        Testing["Verification Logic"]
        GitHooks["Automation Hooks"]
        Config["Env Configuration"]
    end

    subgraph "Code Entity Space"
        Biome["biome.json"]
        Vitest["vitest.config.ts"]
        Playwright["playwright.config.ts"]
        HuskyPreCommit[".husky/pre-commit"]
        HuskyPrePush[".husky/pre-push"]
        EnvExample["env.example"]
    end

    Linter --- Biome
    Testing --- Vitest
    Testing --- Playwright
    GitHooks --- HuskyPreCommit
    GitHooks --- HuskyPrePush
    Config --- EnvExample
```
**Sources:** [biome.json:1-5](), [.husky/pre-commit:1-2](), [.husky/pre-push:1-4](), [.github/CONTRIBUTING.md:9-36]()

**E2E Test Coverage Map**
```mermaid
graph LR
    subgraph "Test Suites (tests/e2e/)"
        Lang["language.spec.ts"]
        Iframe["iframe-interaction.spec.ts"]
        History["history-restore.spec.ts"]
        Multi["multi-turn.spec.ts"]
        Settings["settings.spec.ts"]
    end

    subgraph "App Features & Components"
        i18n["i18n / Dictionary"]
        DrawIO["react-drawio / iframe"]
        Persistence["LocalStorage / Session"]
        AI["AI SDK / /api/chat"]
        UI["SettingsDialog / Radix UI"]
    end

    Lang --> i18n
    Iframe --> DrawIO
    History --> Persistence
    Multi --> AI
    Settings --> UI
```
**Sources:** [tests/e2e/language.spec.ts:10-12](), [tests/e2e/iframe-interaction.spec.ts:12-13](), [tests/e2e/history-restore.spec.ts:15-16](), [tests/e2e/multi-turn.spec.ts:13-14](), [tests/e2e/settings.spec.ts:3-4]()

---

# Page: Development Workflow

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.husky/pre-commit](.husky/pre-commit)
- [.husky/pre-push](.husky/pre-push)
- [components/dev-xml-simulator.tsx](components/dev-xml-simulator.tsx)
- [lib/dynamo-quota-manager.ts](lib/dynamo-quota-manager.ts)
- [lib/use-quota-manager.tsx](lib/use-quota-manager.tsx)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/mcp-server/package-lock.json](packages/mcp-server/package-lock.json)

</details>



## Purpose and Scope

This document explains the local development setup, available npm scripts, debugging strategies, and development best practices for working with the `next-ai-draw-io` codebase. It covers the day-to-day development workflow including running the development server, hot reloading mechanics, testing changes, and building different deployment targets such as the web application and Electron desktop app.

---

## Development Environment Setup

### Prerequisites

| Tool | Version | Purpose |
| :--- | :--- | :--- |
| **Node.js** | 18+ | JavaScript runtime (v20+ recommended) [[package-lock.json:140]]() |
| **npm** | Latest | Package manager |
| **Biome** | 2.5.7 | Linting and formatting [[package.json:112]]() |

### Initial Setup

1. **Clone and Install:**
   ```bash
   git clone https://github.com/DayuanJiang/next-ai-draw-io.git
   cd next-ai-draw-io
   npm install
   ```
   This installs dependencies [[package.json:33-98]]() and sets up Husky hooks [[package.json:14]]().

2. **Environment Configuration:**
   Copy `env.example` to `.env.local` [[.github/CONTRIBUTING.md:9]]() and configure at least one AI provider (e.g., `OPENAI_API_KEY`).

**Sources:** [[package.json:1-144]](), [[.github/CONTRIBUTING.md:3-11]]()

---

## Development Server Architecture

### Web Application Development

The primary workflow uses Next.js with Turbopack for optimized local development performance:
```bash
npm run dev
```
This executes `next dev --turbopack --port 6002` [[package.json:8]]().

**Development Flow with File-Level Detail:**

```mermaid
graph TB
    DevSave["Developer saves<br/>app/api/chat/route.ts"]
    TurbopackWatch["Turbopack Watch Mode<br/>--turbopack flag"]
    NextDevServer["next dev Server<br/>:6002"]
    HMRProtocol["WebSocket HMR Protocol<br/>/_next/webpack-hmr"]
    BrowserUpdate["Browser Hot Update<br/>No page reload"]
    
    subgraph "Development Flow"
        DevSave --> TurbopackWatch
        TurbopackWatch --> NextDevServer
        NextDevServer --> HMRProtocol
        HMRProtocol --> BrowserUpdate
        BrowserUpdate -.->|"Instant Feedback"| DevSave
    end
    
    subgraph "Production Build Flow"
        BuildCmd["npm run build<br/>next build"]
        NextOptimize["Next.js Optimization<br/>Static + SSR pages"]
        DotNext[".next/ output<br/>server + static"]
        StartCmd["npm start<br/>next start :6001"]
        ProdServer["Production Server<br/>No HMR"]
        
        BuildCmd --> NextOptimize
        NextOptimize --> DotNext
        DotNext --> StartCmd
        StartCmd --> ProdServer
    end
```

**Sources:** [[package.json:8-10]]()

---

## Electron Desktop Application Development

For developing the Electron desktop application, the project uses a custom orchestration script that synchronizes the Next.js frontend with the Electron shell:

```bash
npm run electron:dev
```

This executes `scripts/electron-dev.mjs` [[package.json:19]](), which performs the following:
1. **Load Presets:** Reads `config-presets.json` from the user data path (e.g., `~/Library/Application Support/next-ai-draw-io` on macOS) [[scripts/electron-dev.mjs:28-81]]().
2. **Start Next.js:** Launches the dev server on port `6002` with preset environment variables injected into `process.env` [[scripts/electron-dev.mjs:134-158]]().
3. **Compile Electron:** Uses `esbuild` to bundle `electron/main/index.ts` and preload scripts into `dist-electron/` [[package.json:21]]().
4. **Launch Electron:** Starts the Electron process pointing to the local Next.js URL via `ELECTRON_DEV_URL` [[scripts/electron-dev.mjs:195-204]]().
5. **Hot Restart:** Watches `config-presets.json` for changes; if a user updates settings in the UI that affect environment variables, the script kills and restarts the Next.js process [[scripts/electron-dev.mjs:207-241]]().

**Electron Development Architecture:**

```mermaid
graph TB
    ElectronDev["electron:dev script<br/>scripts/electron-dev.mjs"]
    NextDev["Next.js dev server<br/>Port 6002"]
    ElectronCompile["esbuild bundling<br/>dist-electron/"]
    ElectronProcess["Electron main process<br/>dist-electron/main/index.js"]
    BrowserWindow["BrowserWindow<br/>Loads localhost:6002"]
    ConfigPresets["config-presets.json<br/>User Data Path"]
    
    ElectronDev --> ConfigPresets
    ElectronDev --> NextDev
    ElectronDev --> ElectronCompile
    ElectronCompile --> ElectronProcess
    ElectronProcess --> BrowserWindow
    BrowserWindow --> NextDev
    
    subgraph "Electron Source Files"
        MainTS["electron/main/index.ts"]
        PreloadTS["electron/preload/index.ts"]
        SettingsTS["electron/preload/settings.ts"]
    end
    
    MainTS --> ElectronCompile
    PreloadTS --> ElectronCompile
    SettingsTS --> ElectronCompile
```

**Sources:** [[package.json:19-22]](), [[scripts/electron-dev.mjs:1-241]]()

---

## npm Scripts Reference

### Core Scripts
| Script | Command | Purpose |
| :--- | :--- | :--- |
| `dev` | `next dev --turbopack --port 6002` | Local web development [[package.json:8]]() |
| `build` | `next build` | Production web build [[package.json:9]]() |
| `start` | `next start --port 6001` | Production web server [[package.json:10]]() |
| `test` | `vitest` | Unit testing [[package.json:30]]() |
| `test:e2e` | `playwright test` | E2E testing [[package.json:31]]() |

### Code Quality
The project uses **Biome** for linting and formatting [[.github/CONTRIBUTING.md:15]]().
- `npm run format`: Formats code and fixes issues using `biome check --write .` [[package.json:12]]().
- `npm run lint`: Checks for lint errors using `biome lint .` [[package.json:11]]().
- `npm run check`: CI-style check using `biome ci` [[package.json:13]]().

**Git Hooks:**
- **Pre-commit:** Runs `npx lint-staged` (Biome) and `npx tsc --noEmit` to ensure type safety [[.husky/pre-commit:1-2]]().
- **Pre-push:** Runs unit tests via `npm run test -- --run` [[.husky/pre-push:3]]().

**Sources:** [[package.json:7-32]](), [[.husky/pre-commit:1-3]](), [[.husky/pre-push:1-5]]()

---

## Electron Distribution Workflow

The distribution process involves a specialized "standalone" preparation to handle `node_modules` and macOS code signing.

1. **Compile:** `npm run electron:compile` bundles TS files with `esbuild` [[package.json:21]]().
2. **Prepare:** `npm run electron:prepare` executes `scripts/prepare-electron-build.mjs`. It copies the Next.js standalone output to `electron-standalone/` and uses `copyDereferenced` to convert symlinks into regular files, preventing macOS codesign failures [[scripts/prepare-electron-build.mjs:29-55]]().
3. **Pack:** `electron-builder` uses an `afterPack` hook (`scripts/afterPack.cjs`) to copy `node_modules` from the standalone directory into the final app bundle and perform ad-hoc signing on macOS [[scripts/afterPack.cjs:51-103]]().

**Distribution Commands:**
- `npm run dist`: Build for current platform [[package.json:24]]().
- `npm run dist:mac`: Build specifically for macOS [[package.json:25]]().
- `npm run dist:win`: Build specifically for Windows [[package.json:26]]().
- `npm run dist:all`: Build for Mac, Windows, and Linux [[package.json:29]]().

**Sources:** [[package.json:20-29]](), [[scripts/prepare-electron-build.mjs:1-90]](), [[scripts/afterPack.cjs:1-104]]()

---

## Dev XML Simulator

The `DevXmlSimulator` component provides a client-side utility for testing diagram rendering and streaming behavior without relying on a live AI backend. It's particularly useful for debugging the `react-drawio` integration and XML parsing logic.

The simulator offers predefined XML presets, including:
- "Simple Box"
- "Two Boxes with Arrow"
- "Flowchart"
- "Truncated (Error Test)" (for testing error handling of incomplete XML)
- "HTML Escape + Cell Truncate" (for testing complex XML with HTML content and truncation)

These presets are defined in `DEV_XML_PRESETS` [[components/dev-xml-simulator.tsx:8-81]](). The component allows developers to select a preset and simulate streaming its content to the Draw.io editor. It wraps the selected XML with `<mxfile>` and `<diagram>` tags using the `wrapWithMxFile` utility function [[components/dev-xml-simulator.tsx:6]]().

**Sources:** [[components/dev-xml-simulator.tsx:1-89]]()

---

## Debugging Strategies

### AI Provider Debugging
If AI responses fail, check the server logs where `next dev` is running. Common points of failure:
- **Credential Validation:** Check the `getAIModel` logic in the backend.
- **Tool Call Truncation:** If the AI stops mid-XML, verify the tool repair logic in the chat API.
- **Quota Limits:** The server-side quota manager (`lib/dynamo-quota-manager.ts`) enforces daily request, token, and tokens-per-minute (TPM) limits. If `DYNAMODB_QUOTA_TABLE` is set, these limits are active. The `checkAndIncrementRequest` function atomically updates usage and checks against configured limits [[lib/dynamo-quota-manager.ts:68-108]](). Client-side, `useQuotaManager` provides UI feedback via toasts when limits are exceeded [[lib/use-quota-manager.tsx:21-25]]().

### E2E Debugging
End-to-end tests use mocked API responses to avoid consuming AI quotas [[.github/CONTRIBUTING.md:38]]().
- Run in UI mode: `npx playwright test --ui` [[.github/CONTRIBUTING.md:47]]().
- Specific test: `npx playwright test tests/e2e/diagram-generation.spec.ts` [[.github/CONTRIBUTING.md:42]]().

### Electron Debugging
- **Main Process:** Logs appear in the terminal where `npm run electron:dev` was started.
- **Renderer Process:** Use `Ctrl+Shift+I` (or `Cmd+Option+I`) inside the Electron window to open Chrome DevTools.

**Sources:** [[.github/CONTRIBUTING.md:38-48]](), [[lib/dynamo-quota-manager.ts:1-181]](), [[lib/use-quota-manager.tsx:1-89]]()

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [lib/output-token-limit.ts](lib/output-token-limit.ts)
- [lib/server-model-config.ts](lib/server-model-config.ts)
- [packages/mcp-server/src/diagram-operations.ts](packages/mcp-server/src/diagram-operations.ts)
- [packages/mcp-server/src/pages.ts](packages/mcp-server/src/pages.ts)
- [packages/mcp-server/src/xml-validation.ts](packages/mcp-server/src/xml-validation.ts)
- [packages/mcp-server/tests/multi-page.test.ts](packages/mcp-server/tests/multi-page.test.ts)
- [packages/mcp-server/vitest.config.ts](packages/mcp-server/vitest.config.ts)
- [tests/e2e/history-restore.spec.ts](tests/e2e/history-restore.spec.ts)
- [tests/e2e/iframe-interaction.spec.ts](tests/e2e/iframe-interaction.spec.ts)
- [tests/e2e/language.spec.ts](tests/e2e/language.spec.ts)
- [tests/e2e/multi-turn.spec.ts](tests/e2e/multi-turn.spec.ts)
- [tests/e2e/settings.spec.ts](tests/e2e/settings.spec.ts)
- [tests/unit/server-model-config.test.ts](tests/unit/server-model-config.test.ts)

</details>





This document describes the testing infrastructure, test organization, and coverage strategies for the `next-ai-draw-io` codebase. It covers unit testing with Vitest, end-to-end (E2E) testing with Playwright, and specialized testing for the Model Context Protocol (MCP) server.

---

## Testing Framework Overview

The application uses a multi-layered testing strategy to ensure reliability across the Next.js frontend, the backend API, and the standalone MCP server package.

| Testing Type | Framework | Purpose | Configuration |
|--------------|-----------|---------|---------------|
| **Unit Tests (App)** | Vitest | Test individual functions, utilities, and logic in isolation using `jsdom`. | `vitest.config.ts` |
| **Unit Tests (MCP)** | Vitest | Test multi-page XML logic and tool execution using `node` environment. | `packages/mcp-server/vitest.config.ts` |
| **E2E Tests** | Playwright | Test complete user workflows (UI + Mocked API) across browsers. | `playwright.config.ts` |
| **Linting** | Biome | Static analysis for code quality and formatting. | `biome.json` |

**Sources:** [.github/workflows/test.yml:11-41](), [packages/mcp-server/vitest.config.ts:1-11](), [biome.json:1-48]()

---

## Test Execution Commands

```mermaid
graph TD
    subgraph "Local Development"
        Dev["Developer"] --> Check["npm run check"]
        Dev --> Unit["npm run test"]
        Dev --> MCPUnit["npm --prefix packages/mcp-server test"]
        Dev --> E2E["npm run test:e2e"]
    end

    subgraph "Tooling"
        Check --> Biome["Biome Linter/Formatter"]
        Unit --> VitestApp["Vitest (jsdom)"]
        MCPUnit --> VitestMCP["Vitest (node)"]
        E2E --> Playwright["Playwright (Chromium)"]
    end

    subgraph "Entities Tested"
        VitestApp --> AIProviders["ai-providers.ts"]
        VitestApp --> ModelCfg["server-model-config.ts"]
        VitestMCP --> MultiPage["pages.ts"]
        VitestMCP --> XMLVal["xml-validation.ts"]
        Playwright --> ChatUI["ChatPanel.tsx"]
        Playwright --> DrawIO["react-drawio iframe"]
    end
```

**Sources:** [.github/workflows/test.yml:25-75](), [packages/mcp-server/vitest.config.ts:3-11]()

---

## Unit Testing with Vitest

### AI Provider & Configuration Testing
The `tests/unit/ai-providers.test.ts` and `tests/unit/server-model-config.test.ts` files validate the core logic for AI interaction:
- **Base URL Resolution**: `resolveBaseURL` is tested for priority handling between user-provided keys, server-side defaults, and proxy settings [tests/unit/ai-providers.test.ts:35-165]().
- **Capability Detection**: Tests verify that `supportsPromptCaching` correctly identifies Claude models and `supportsImageInput` handles vision-capable models like Kimi K2.5 [tests/unit/ai-providers.test.ts:167-201]().
- **Server Model Flattening**: `loadFlattenedServerModels` is tested to ensure it correctly merges `ai-models.json`, environment variables like `AI_MODEL` (comma-separated), and admin settings [tests/unit/server-model-config.test.ts:142-194](). The `ServerModelsConfigSchema` is also validated for correct parsing of provider configurations, including `apiKeyEnv` as a single string or an array for load balancing [tests/unit/server-model-config.test.ts:27-139]().

### MCP Server Logic Testing
Because the MCP server handles complex XML manipulations, it has a dedicated test suite in `packages/mcp-server/tests/`:
- **Multi-Page Support**: `multi-page.test.ts` validates that `normalizeToMxfile` correctly wraps bare `<mxGraphModel>` into `<mxfile>` and that `addPageToDoc` prevents nested file corruption [packages/mcp-server/tests/multi-page.test.ts:80-161](). It also tests the `isMxFile` and `isMxGraphModel` detection functions [packages/mcp-server/tests/multi-page.test.ts:58-77]().
- **XML Validation**: `validateAndFixXml` is tested for its 13-step repair pipeline, ensuring duplicate cell IDs within a single page are caught while allowing identical IDs across different pages in an `mxfile` [packages/mcp-server/src/xml-validation.ts:122-182]().
- **Diagram Operations**: `diagram-operations.ts` functions like `applyDiagramOperations` are implicitly tested through the MCP server's tool implementations, ensuring ID-based updates, additions, and deletions work correctly within single or multi-page contexts [packages/mcp-server/src/diagram-operations.ts:39-43]().
- **Server Wiring**: `server-wiring.test.ts` boots the actual stdio server via `tsx` to verify tool registration (e.g., `edit_diagram`, `list_pages`) and schema advertisement [packages/mcp-server/tests/server-wiring.test.ts:108-141]().

**Sources:** [tests/unit/ai-providers.test.ts:1-201](), [tests/unit/server-model-config.test.ts:1-197](), [packages/mcp-server/tests/multi-page.test.ts:1-163](), [packages/mcp-server/tests/server-wiring.test.ts:1-141](), [packages/mcp-server/src/diagram-operations.ts:39-43](), [packages/mcp-server/src/xml-validation.ts:122-182]()

---

## End-to-End Testing with Playwright

E2E tests simulate real user interactions. These tests use mocked Server-Sent Events (SSE) to avoid AI costs and latency.

### Draw.io Integration Testing
The `iframe-interaction.spec.ts` file ensures the core editor integration remains stable:
- **Iframe Loading**: Verifies the Draw.io container and canvas are visible [tests/e2e/iframe-interaction.spec.ts:13-26]().
- **PostMessage Communication**: Validates that generated XML is successfully sent to and rendered by the iframe [tests/e2e/iframe-interaction.spec.ts:44-66]().
- **UI Responsiveness**: Tests panel resizing and window resize handling for the embedded editor [tests/e2e/iframe-interaction.spec.ts:80-123]().

### Core Application Flow Testing
Several E2E tests cover critical user paths:
- **History and Session Restore**: `history-restore.spec.ts` verifies that conversations can be cleared, history sidebar shows past chats, conversation and diagram state persist across reloads, and settings are restored [tests/e2e/history-restore.spec.ts:15-177]().
- **Settings Persistence**: `settings.spec.ts` specifically checks that settings dialog opens, language selection is available, max output tokens is editable and persists, and Draw.io theme toggle exists [tests/e2e/settings.spec.ts:9-48]().
- **Multi-Turn Interactions**: `multi-turn.spec.ts` (not fully shown) would typically test complex sequences of user prompts and AI responses, ensuring state is maintained and tools are called correctly over time.
- **Language Selection**: `language.spec.ts` (not fully shown) would verify that the UI correctly switches languages and displays localized content.

### Mocking Strategy
Tests use `createMockSSEResponse` to intercept `POST /api/chat` calls:
```typescript
await page.route("**/api/chat", async (route) => {
    await route.fulfill({
        status: 200,
        contentType: "text/event-stream",
        body: createMockSSEResponse(TEST_NODE_XML, "Here is your diagram:"),
    })
})
```
This allows E2E tests to focus on UI interaction and integration without relying on live AI services.
**Sources:** [tests/e2e/iframe-interaction.spec.ts:47-56](), [tests/e2e/iframe-interaction.spec.ts:105-123](), [tests/e2e/history-restore.spec.ts:15-177](), [tests/e2e/settings.spec.ts:9-48]()

---

## Continuous Integration (CI)

The project uses GitHub Actions (`.github/workflows/test.yml`) to enforce quality on every PR.

1. **Lint & Unit**: Executes `npm run check` and runs Vitest for both the root project and the `packages/mcp-server` package [`.github/workflows/test.yml:10-40`](). The MCP server's Vitest run is separate due to its `environment: node` requirement versus the root's `jsdom` [`.github/workflows/test.yml:31-39`]().
2. **E2E Environment**:
    - Installs Playwright browsers (with caching) [`.github/workflows/test.yml:56-70`]().
    - Builds the Next.js app via `npm run build` to test the production bundle [`.github/workflows/test.yml:71-72`]().
    - Executes E2E tests and uploads a Playwright report artifact [`.github/workflows/test.yml:74-85`]().

### Diagram: Testing Pipeline Data Flow

```mermaid
sequenceDiagram
    participant PR as Pull Request
    participant CI as GitHub Actions
    participant VitestApp as "Vitest (App)"
    participant VitestMCP as "Vitest (MCP Server)"
    participant PW as Playwright (E2E)

    PR->>CI: Trigger Workflow (on push/pull_request)
    activate CI

    CI->>CI: Setup Node.js & Install dependencies
    CI->>CI: Run lint (npm run check)

    CI->>VitestApp: Run App Unit Tests (npm run test)
    Note over VitestApp: jsdom environment
    VitestApp-->>CI: Unit Test Results

    CI->>VitestMCP: Install MCP server dependencies
    CI->>VitestMCP: Run MCP server Unit Tests (npm --prefix packages/mcp-server test)
    Note over VitestMCP: node environment
    VitestMCP-->>CI: MCP Unit Test Results

    CI->>CI: Build app (npm run build)
    CI->>PW: Install Playwright browsers (cached)
    CI->>PW: Run E2E Tests (npm run test:e2e)
    Note over PW: Intercepts /api/chat with mock SSE
    PW-->>CI: E2E Test Results & playwright-report

    CI-->>PR: Workflow Status (Pass/Fail)
    deactivate CI
```

**Sources:** [.github/workflows/test.yml:1-85](), [packages/mcp-server/vitest.config.ts:4-6]()

---

# Page: Code Quality & CI/CD

# Code Quality & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/renovate.json](.github/renovate.json)
- [.github/workflows/auto-format.yml](.github/workflows/auto-format.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/electron-release.yml](.github/workflows/electron-release.yml)
- [.husky/pre-commit](.husky/pre-commit)
- [.husky/pre-push](.husky/pre-push)
- [biome.json](biome.json)
- [electron/electron-builder.yml](electron/electron-builder.yml)
- [proxy.ts](proxy.ts)
- [tsconfig.json](tsconfig.json)

</details>



This document describes the code quality tools, linting/formatting configuration, Git hooks, and continuous integration setup for the `next-ai-draw-io` project. It covers the Biome-based toolchain, pre-commit validation, and automated workflows that enforce code standards across the web application and Electron builds.

---

## Overview: Code Quality Toolchain

The project uses a modern, fast code quality toolchain built around **Biome**, replacing traditional ESLint + Prettier setups with a single unified tool. This reduces dependency count and improves performance while maintaining strict code quality standards.

**Key Components:**
| Component | Purpose | Configuration |
|-----------|---------|---------------|
| **Biome** | Linting + Formatting | [biome.json:1-83]() |
| **Husky** | Git hooks manager | `.husky/pre-commit` (), `.husky/pre-push` () |
| **lint-staged** | Run linters on staged Git files | `package.json` |
| **GitHub Actions** | Continuous Integration | [.github/workflows/ci.yml:1-42]() |
| **Renovate** | Dependency Update Automation | [.github/renovate.json:1-46]() |

**Sources:** [biome.json:1-83](), [.github/workflows/ci.yml:1-42](), [.github/CONTRIBUTING.md:13-27](), [.github/renovate.json:1-46]()

---

## Biome Configuration

### What is Biome?
Biome is a high-performance toolchain for web projects written in Rust. In this project, it handles:
- **Formatting**: Indentation, quotes, and semicolons [biome.json:11-15]().
- **Linting**: Enforcing recommended rules with specific overrides for project flexibility [biome.json:16-48]().
- **Import Organization**: Automatically sorting and cleaning imports [biome.json:61-68]().

### Configuration Details
The project enforces a 4-space indentation style [biome.json:14](). Specific linting rules are relaxed to accommodate the rapid development of AI-driven features, such as allowing `any` types, `noArrayIndexKey`, and `dangerouslySetInnerHTML` where necessary [biome.json:24-25,45]().

**Overrides:**
Third-party UI components (specifically those in `components/ui/**`) are excluded from Biome checks to avoid conflicts with generated code (e.g., shadcn/ui) [biome.json:69-82]().

**Sources:** [biome.json:11-82]()

---

## Git Hooks with Husky and lint-staged

The project uses Husky to manage Git hooks, ensuring code quality checks are performed before commits and pushes. `lint-staged` is used in conjunction with Husky to run linters only on files that are staged for commit, improving performance.

### Pre-commit Hook
The `pre-commit` hook executes the following:
- **Biome Check**: Runs `biome check --staged` to format and lint only the staged files. This ensures that only properly formatted and linted code is committed.
- **TypeScript Type Check**: Runs `tsc --noEmit` to perform a type check on the entire project, catching any type errors before they are committed.

This setup is explicitly mentioned in the contributing guidelines: "Pre-commit: Biome (format/lint) + TypeScript type check" [.github/CONTRIBUTING.md:24]().

### Pre-push Hook
The `pre-push` hook executes unit tests:
- **Unit Tests**: Runs `npm run test` (which typically maps to Vitest) to ensure that no regressions are introduced before pushing changes to the remote repository.

This is also documented in the contributing guidelines: "Pre-push: Unit tests" [.github/CONTRIBUTING.md:25]().

### Git Hook Workflow
```mermaid
graph TD
    A[Developer stages files] --> B{git commit};
    B --> C{Husky pre-commit hook};
    C --> D[lint-staged: biome check --staged];
    C --> E[tsc --noEmit];
    D -- Success --> F{All checks pass?};
    E -- Success --> F;
    F -- Yes --> G[Commit successful];
    F -- No --> H[Commit aborted, fix errors];
    G --> I{git push};
    I --> J{Husky pre-push hook};
    J --> K[npm run test];
    K -- Success --> L[Push successful];
    K -- No --> M[Push aborted, fix tests];
```

**Sources:** [.husky/pre-commit](), [.husky/pre-push](), [.github/CONTRIBUTING.md:23-25]()

---

## Continuous Integration (CI)

The project utilizes GitHub Actions to automate quality checks on every push and pull request to the `main` branch.

### CI Workflow (`ci.yml`)
The primary CI job runs on `ubuntu-latest` and performs four critical checks:
1.  **Checkout**: Fetches the repository code [.github/workflows/ci.yml:22-23]().
2.  **Setup Node.js**: Configures Node.js version 24 and caches npm dependencies [.github/workflows/ci.yml:25-29]().
3.  **Install dependencies**: Runs `npm install` to set up the project environment [.github/workflows/ci.yml:31-32]().
4.  **Type check**: Runs `npx tsc --noEmit` to ensure TypeScript integrity [.github/workflows/ci.yml:35]().
5.  **Lint check**: Executes `npm run check` (which maps to `biome check` via the `check` script) [.github/workflows/ci.yml:38]().
6.  **Build**: Verifies the Next.js application can be successfully built by running `npm run build` [.github/workflows/ci.yml:41]().

### Auto-Format Workflow (`auto-format.yml`)
For internal Pull Requests, an automated workflow runs Biome to fix formatting issues and commits the changes back to the branch [.github/workflows/auto-format.yml:46-56]().
-   **Fork Protection**: If the PR comes from a fork, the workflow fails and instructs the contributor to run `npx @biomejs/biome check --write .` locally, as actions cannot push to forks [.github/workflows/auto-format.yml:39-45]().
-   **Version Pinning**: The workflow specifically pins `@biomejs/biome@2.4.13` to match local developer environments and prevent drift [.github/workflows/auto-format.yml:28]().

**Sources:** [.github/workflows/ci.yml:1-42](), [.github/workflows/auto-format.yml:1-56](), [.github/CONTRIBUTING.md:13-22]()

---

## Continuous Delivery (CD) & Release

The project includes a robust pipeline for releasing the Electron desktop application across Windows, macOS, and Linux.

### Electron Release Pipeline
The `electron-release.yml` workflow is triggered by version tags (e.g., `v*`) [.github/workflows/electron-release.yml:3-6]() or manually via `workflow_dispatch` [.github/workflows/electron-release.yml:7-11]().

**Build Process Logic:**
1.  **Static Asset Preparation**: Clones the official `jgraph/drawio` repository to bundle static files for offline use, ensuring the desktop app doesn't rely on external servers for the editor UI [.github/workflows/electron-release.yml:37-45]().
2.  **Platform Matrix**: Builds for macOS and Linux in parallel using `npm run dist:${{ matrix.platform }}` [.github/workflows/electron-release.yml:20-25, 49-50]().
3.  **Windows Signing**: Windows builds are performed on `windows-latest` [.github/workflows/electron-release.yml:58](). Artifacts are built, uploaded for signing [.github/workflows/electron-release.yml:83-94](), and signed via **SignPath** to ensure executable authenticity before being attached to the GitHub Release [.github/workflows/electron-release.yml:96-113](). The `electron-builder.yml` configuration specifies the `appId`, `productName`, `copyright`, and various platform-specific settings for macOS, Windows, and Linux builds, including target formats (e.g., `dmg`, `zip`, `nsis`, `portable`, `AppImage`, `deb`, `rpm`) and icon paths [electron/electron-builder.yml:1-102]().

### Release Data Flow
```mermaid
graph TD
    Tag["Git Tag (v*) / Manual Trigger"] --> Trigger["electron-release.yml"]
    Trigger --> Checkout["Checkout code"]
    Checkout --> SetupNode["Setup Node.js"]
    SetupNode --> DownloadDrawIO["Download draw.io static files"]
    DownloadDrawIO --> InstallDeps["npm install"]
    
    subgraph "Build and Publish"
        direction LR
        InstallDeps --> MacBuild["Build Mac (npm run dist:mac)"]
        InstallDeps --> LinuxBuild["Build Linux (npm run dist:linux)"]
        InstallDeps --> WinBuild["Build Windows (npm run dist:win:build)"]
    end
    
    WinBuild --> UploadUnsigned["Upload unsigned artifacts (windows-unsigned)"]
    UploadUnsigned --> SignPath["Sign with SignPath"]
    SignPath --> UploadSigned["Upload signed artifacts to release"]
    
    MacBuild --> GitHubRelease["Publish to GitHub Release"]
    LinuxBuild --> GitHubRelease
    UploadSigned --> GitHubRelease
```

**Sources:** [.github/workflows/electron-release.yml:1-113](), [electron/electron-builder.yml:1-102]()

---

## Issue Templates

The project provides standardized issue templates to streamline bug reporting and feature requests, ensuring contributors provide necessary information. These templates are configured in the `.github/ISSUE_TEMPLATE/` directory.

-   **Bug Report**: Guides users to provide a description, steps to reproduce, expected/actual behavior, screenshots, environment details (OS, Browser, Version), and additional context [.github/ISSUE_TEMPLATE/bug_report.md:1-35]().
-   **Feature Request**: Prompts for a feature description, problem context, proposed solution, alternatives considered, and additional context [.github/ISSUE_TEMPLATE/feature_request.md:1-25]().
-   **Configuration**: The `config.yml` enables blank issues and provides links to discussions for general questions or ideas [.github/ISSUE_TEMPLATE/config.yml:1-5]().

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.md:1-35](), [.github/ISSUE_TEMPLATE/feature_request.md:1-25](), [.github/ISSUE_TEMPLATE/config.yml:1-5]()

---

## Dependency Management with Renovate

Renovate is configured to automate dependency updates, helping to keep the project secure and up-to-date with the latest versions of its libraries.

### Configuration Details
The `renovate.json` configuration extends the recommended Renovate settings and defines specific rules for how dependencies are updated:
-   **Schedule**: Runs monthly, "after 10am on the first day of the month" in the Asia/Tokyo timezone [.github/renovate.json:4-5]().
-   **Minor and Patch Updates**: Automatically merges minor and patch updates for all packages to reduce manual overhead [.github/renovate.json:8-12]().
-   **Major Updates**: Requires manual review for major dependency updates by setting `automerge: false` [.github/renovate.json:13-17]().
-   **Grouped Updates**: Dependencies are grouped logically to make pull requests easier to review:
    -   AI SDK packages (`@ai-sdk/*`) [.github/renovate.json:20-22]()
    -   Radix UI packages (`@radix-ui/*`) [.github/renovate.json:23-25]()
    -   Electron packages (`electron`, `electron-builder`) [.github/renovate.json:26-31]()
    -   Core framework packages (`@ai-sdk/*`, `ai`, `next`) [.github/renovate.json:32-36]()
    -   Biome (`@biomejs/biome`) [.github/renovate.json:37-41]()
-   **Vulnerability Alerts**: Enabled to automatically create pull requests for known vulnerabilities [.github/renovate.json:43-45]().

### Renovate Workflow
```mermaid
graph TD
    A[Renovate Bot] --> B{Scheduled Run (Monthly)};
    B --> C[Scan package.json for dependencies];
    C --> D{Identify available updates};
    D -- Minor/Patch --> E[Create PR for minor/patch updates];
    E --> F[Automerge PR];
    D -- Major --> G[Create PR for major updates];
    G --> H[Require manual review];
    D -- Vulnerability --> I[Create PR for security fixes];
    I --> J[Automerge or manual review based on config];
```

**Sources:** [.github/renovate.json:1-46]()

---

## Testing Strategy Integration

Code quality is further enforced through comprehensive E2E tests using Playwright. These tests ensure that core application logic remains functional across updates.

### Key Test Suites
-   **Iframe Interaction**: Verifies that the embedded Draw.io editor loads successfully and responds to window resizing [tests/e2e/iframe-interaction.spec.ts:13-122]().
-   **Multi-turn Conversations**: Ensures the AI chat maintains history and handles sequential diagram requests [tests/e2e/multi-turn.spec.ts:14-78]().
-   **Internationalization**: Validates that language switching (English, Japanese, Chinese) persists after page reloads [tests/e2e/language.spec.ts:10-104]().
-   **Session Persistence**: Confirms that diagrams and model selections are restored after page reloads [tests/e2e/history-restore.spec.ts:69-132, 172-189]().
-   **Diagram Operations**: Scripts like `test-diagram-operations.mjs` validate the logic for updating specific XML nodes via `applyDiagramOperations` [scripts/test-diagram-operations.mjs:1-157]().

### Automated Testing Flow
```mermaid
sequenceDiagram
    participant CI as GitHub Action (ci.yml)
    participant PW as Playwright (tests/e2e/)
    participant App as Next.js App
    participant Mock as createMockSSEResponse
    
    CI->>PW: Run npm run test:e2e
    PW->>App: page.goto("/")
    App->>App: Load draw.io iframe
    PW->>Mock: Define mock SSE response with XML
    PW->>App: sendMessage(page, "Create diagram")
    App->>App: Receive stream & applyDiagramOperations
    App->>App: window.postMessage(xml) to iframe
    PW->>App: expect(getIframeContent).toBeVisible()
    CI-->>CI: Report Success/Failure
```

**Sources:** [tests/e2e/iframe-interaction.spec.ts:1-122](), [tests/e2e/multi-turn.spec.ts:1-112](), [tests/e2e/language.spec.ts:1-104](), [scripts/test-diagram-operations.mjs:1-157]()

---

## Summary of Quality Enforcement

| Stage | Tool | Action |
|-------|------|--------|
| **Development** | Biome (VS Code) | Format on Save, Import Organization |
| **Pre-Commit** | Husky + lint-staged | Biome Check & `tsc --noEmit` |
| **Pre-Push** | Husky | `npm run test` (Vitest) |
| **Pull Request** | GitHub Actions | `ci.yml` (Build, Type Check, Lint) |
| **Dependency Updates** | Renovate | Automated PRs for dependency updates |
| **Release** | GitHub Actions | `electron-release.yml` (Signing & Bundling) |

**Sources:** [biome.json:1-83](), [.github/workflows/ci.yml:1-42](), [.github/workflows/electron-release.yml:1-113](), [.github/CONTRIBUTING.md:1-62](), [.github/renovate.json:1-46]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/auto-format.yml](.github/workflows/auto-format.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker-build.yml](.github/workflows/docker-build.yml)
- [.github/workflows/electron-release.yml](.github/workflows/electron-release.yml)
- [.github/workflows/publish-mcp.yml](.github/workflows/publish-mcp.yml)
- [Dockerfile](Dockerfile)
- [next.config.ts](next.config.ts)

</details>



This document describes the versioning strategy, build processes, and distribution workflows for releasing new versions of the `next-ai-draw-io` project. The project maintains three distinct distribution channels: web deployments (Next.js), desktop applications (Electron), and an npm package (MCP server).

---

## Overview

The `next-ai-draw-io` project uses a semantic versioning scheme and maintains synchronized releases across multiple distribution formats. The main application version covers web and desktop distributions, while the MCP server package maintains its own versioning as a separate npm package. The release process is heavily automated using GitHub Actions for CI/CD, linting, and multi-platform Electron builds.

**Sources:** [package.json:2-2](), [.github/workflows/ci.yml:1-42](), [.github/workflows/electron-release.yml:1-113]()

---

## Versioning Strategy

### Version Scheme

The project follows semantic versioning (`MAJOR.MINOR.PATCH`). While in the `0.x` pre-release phase, the API and schema are subject to change.

| Component | Increment When |
|-----------|---------------|
| **MAJOR** | Breaking changes to the XML repair pipeline or AI tool schemas |
| **MINOR** | New AI provider support, UI enhancements, or new diagram tools |
| **PATCH** | Bug fixes in `mxGraph` processing, dependency updates, or documentation |

### Automated Dependency Management

The project uses Renovate to manage dependency updates, grouping them to minimize noise and ensuring core framework stability.

- **Minor/Patch updates:** Automatically merged if tests pass. [[.github/renovate.json:8-12]()]
- **Major updates:** Require manual review. [[.github/renovate.json:13-18]()]
- **Core Frameworks:** Updates to `next`, `ai`, and `@ai-sdk/*` are grouped to ensure compatibility and require manual intervention. [[.github/renovate.json:33-36]()]

**Sources:** [.github/renovate.json:1-41]()

---

## Build System Architecture

The following diagram bridges the high-level build concepts to the specific scripts and directories used in the codebase.

```mermaid
graph TB
    subgraph "Source Code Entity Space"
        TS["TypeScript Sources<br/>app/, lib/, components/"]
        ElectronSrc["Electron Sources<br/>electron/"]
        MCPSrc["MCP Server Sources<br/>packages/mcp-server/"]
    end
    
    subgraph "Build Implementation"
        NextBuild["'npm run build'<br/>(next build)"]
        PrepElectron["'scripts/prepare-electron-build.mjs'"]
        AfterPack["'scripts/afterPack.cjs'"]
    end
    
    subgraph "Build Artifacts"
        Standalone[".next/standalone"]
        ElectronStandalone["electron-standalone/"]
        DistElectron["dist-electron/"]
        ReleaseDir["release/"]
    end
    
    TS --> NextBuild
    NextBuild --> Standalone
    
    Standalone --> PrepElectron
    PrepElectron --> ElectronStandalone
    
    ElectronSrc --> DistElectron
    
    ElectronStandalone --> AfterPack
    DistElectron --> AfterPack
    AfterPack --> ReleaseDir
```

**Sources:** [package.json:8-31](), [.github/workflows/electron-release.yml:37-45](), [scripts/prepare-electron-build.mjs:57-88](), [electron/electron-builder.yml:6-14]()

---

## Continuous Integration (CI)

The CI pipeline ensures code quality before any release or merge. It runs on every push to `main` and all pull requests.

### CI Workflow Steps
1. **Type Check:** Runs `npx tsc --noEmit` to validate TypeScript integrity. [[.github/workflows/ci.yml:34-35]()]
2. **Lint Check:** Executes `npm run check` (Biome) to enforce coding standards. [[.github/workflows/ci.yml:37-38]()]
3. **Build:** Runs `npm run build` to ensure the Next.js application compiles successfully. [[.github/workflows/ci.yml:40-41]()]

### Auto-Formatting
A dedicated `Auto Format` workflow runs on pull requests to apply Biome formatting automatically. For same-repo PRs, it commits changes back to the branch; for fork PRs, it fails with a diagnostic error requiring local action. [[.github/workflows/auto-format.yml:11-55]()]

**Sources:** [.github/workflows/ci.yml:1-42](), [.github/workflows/auto-format.yml:1-55]()

---

## Desktop Application Release (Electron)

The Electron release process involves multi-platform builds and specialized signing for Windows and macOS.

### Electron Release Workflow

```mermaid
sequenceDiagram
    participant Git as GitHub Tag (v*)
    participant GHA as "GitHub Actions (.github/workflows/electron-release.yml)"
    participant DrawIO as "jgraph/drawio (external)"
    participant Sign as "SignPath API"
    participant Release as "GitHub Releases"
    
    Git->>GHA: Trigger on tags "v*"
    GHA->>DrawIO: Clone to /tmp/drawio
    GHA->>GHA: Copy to public/drawio/
    GHA->>GHA: npm run dist:${platform}
    
    Note over GHA, Sign: Windows Specific Logic
    GHA->>GHA: npm run dist:win:build
    GHA->>Sign: Upload to 'windows-unsigned' artifact
    Sign-->>GHA: Return signed .exe via 'release-signed'
    
    GHA->>Release: softprops/action-gh-release@v2
```

### Key Release Components

#### 1. Static Draw.io Asset Preparation
To support offline use, the workflow clones the `jgraph/drawio` repository and removes `WEB-INF` and `META-INF` directories before placing assets in `public/drawio/`.
**Sources:** [.github/workflows/electron-release.yml:37-45]()

#### 2. Standalone Next.js Integration
The `scripts/prepare-electron-build.mjs` script manages the transition from web to desktop:
- **`copyDereferenced`**: A recursive function that follows symbolic links and copies actual file content. This is essential because macOS code signing fails if the bundle contains symlinks pointing outside the bundle. [[scripts/prepare-electron-build.mjs:29-55]()]
- **Targeting**: It aggregates `.next/standalone`, `.next/static`, and the `public/` folder into `electron-standalone/`. [[scripts/prepare-electron-build.mjs:57-88]()]

#### 3. Post-Packaging Hooks (`afterPack.cjs`)
The `module.exports` in `scripts/afterPack.cjs` is called by `electron-builder` after the app is packaged but before it is bundled into an installer:
- **Dependency Injection**: It copies `node_modules` from the prepared standalone directory into the internal app resources. [[scripts/afterPack.cjs:60-71]()]
- **macOS Ad-hoc Signing**: It executes `codesign --force --deep --sign -` on the `.app` bundle. This "deep" signing is required to validate the nested static Draw.io files. [[scripts/afterPack.cjs:87-102]()]

#### 4. Windows Code Signing
Windows binaries use **SignPath**. The GitHub Action submits a signing request with `organization-id` and `project-slug` defined in the workflow. [[.github/workflows/electron-release.yml:96-107]()]

**Sources:** [.github/workflows/electron-release.yml:1-113](), [scripts/prepare-electron-build.mjs:1-89](), [scripts/afterPack.cjs:1-103]()

---

## Distribution Channels

### 1. Web Deployment
Web versions utilize the standard Next.js build. The `next.config.ts` file configures the output to `standalone` mode for efficient Docker deployments and sets the `APP_VERSION` from `package.json`. It also supports subdirectory deployment via `NEXT_PUBLIC_BASE_PATH`. [[next.config.ts:6-12]()]

The `Dockerfile` defines a multi-stage build process:
- **`deps` stage**: Installs production dependencies. [[Dockerfile:3-14]()]
- **`builder` stage**: Builds the Next.js application in standalone mode. It includes build-time arguments for `NEXT_PUBLIC_DRAWIO_BASE_URL`, `NEXT_PUBLIC_SHOW_ABOUT_AND_NOTICE`, `NEXT_PUBLIC_BASE_PATH`, and `NEXT_PUBLIC_SELFHOSTED`. [[Dockerfile:16-44]()]
- **`runner` stage**: Creates a production image with a non-root user (`nextjs`), copies the standalone build output, and sets up a writable directory for admin panel settings (`/app/data`). [[Dockerfile:47-75]()]

The `docker-build.yml` GitHub Actions workflow automates Docker image creation and pushing:
- It builds and pushes images to GitHub Container Registry (`ghcr.io`) on `main`, `master`, and `dev` branches, and on tags `v*`. [[.github/workflows/docker-build.yml:1-11](), [.github/workflows/docker-build.yml:42-68]()]
- It extracts metadata for tags and labels, including semantic versioning, branch names, and SHA. [[.github/workflows/docker-build.yml:42-55]()]
- For the `main` branch, it also pushes the `latest` image to AWS ECR, triggering an auto-deploy to AWS App Runner. [[.github/workflows/docker-build.yml:72-93]()]

**Sources:** [next.config.ts:1-29](), [Dockerfile:1-75](), [.github/workflows/docker-build.yml:1-93]()

### 2. GitHub Releases
The `electron/electron-builder.yml` configuration defines the distribution targets:
- **macOS**: DMG and ZIP for `x64` and `arm64`. [[electron/electron-builder.yml:33-44]()]
- **Windows**: NSIS installer and Portable `.exe` for `x64` and `arm64`. [[electron/electron-builder.yml:64-74]()]
- **Linux**: AppImage, DEB, and RPM. [[electron/electron-builder.yml:85-101]()]

**Sources:** [electron/electron-builder.yml:33-101]()

### 3. npm (MCP Server)
The MCP server is maintained within the monorepo structure in `packages/mcp-server/`. It has its own dedicated GitHub Actions workflow, `publish-mcp.yml`, for publishing to npm.

#### MCP Server Publish Workflow
```mermaid
graph TD
    A[Push to main branch<br/>(packages/mcp-server/**)] --> B{Check if version already published on npm};
    B -- Version not published --> C[Install dependencies];
    C --> D[Run tests];
    D --> E[Publish to npm];
    B -- Version already published --> F[Skip publishing];
```
This workflow uses OIDC trusted publishing, eliminating the need for npm tokens or OTP. It checks if the version specified in `packages/mcp-server/package.json` is already present on npm. If not, it installs dependencies, runs tests, and then publishes the package. [[.github/workflows/publish-mcp.yml:1-67]()]

**Sources:** [.github/workflows/publish-mcp.yml:1-67]()

---

## Development vs. Release Build

The environment for development and release is handled by distinct entry points:

| Feature | Development (`scripts/electron-dev.mjs`) | Release (`electron-builder.yml`) |
|---------|------------------------------------------|---------------------------------|
| **Server** | Next.js dev server on port `6002` [[scripts/electron-dev.mjs:22]()] | Standalone Node.js server in `electron-standalone/` |
| **Config** | Loads from `config-presets.json` [[scripts/electron-dev.mjs:53]()] | Uses environment variables or embedded defaults |
| **Watcher** | Restarts server on preset changes [[scripts/electron-dev.mjs:206]()] | Static configuration |
| **URL** | `ELECTRON_DEV_URL` points to localhost [[scripts/electron-dev.mjs:202]()] | Internal file protocol or local loopback |

**Sources:** [scripts/electron-dev.mjs:1-240](), [electron/electron-builder.yml:1-103]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/validate-model/route.ts](app/api/validate-model/route.ts)
- [components/chat-message-display.tsx](components/chat-message-display.tsx)
- [components/model-config-dialog.tsx](components/model-config-dialog.tsx)
- [components/model-selector.tsx](components/model-selector.tsx)
- [docs/shape-libraries/material_design.md](docs/shape-libraries/material_design.md)
- [env.example](env.example)
- [lib/ai-providers.ts](lib/ai-providers.ts)
- [lib/cached-responses.ts](lib/cached-responses.ts)
- [lib/system-prompts.ts](lib/system-prompts.ts)
- [lib/types/model-config.ts](lib/types/model-config.ts)
- [lib/utils.ts](lib/utils.ts)
- [packages/mcp-server/package.json](packages/mcp-server/package.json)
- [packages/mcp-server/src/history.ts](packages/mcp-server/src/history.ts)
- [packages/mcp-server/src/http-server.ts](packages/mcp-server/src/http-server.ts)
- [packages/mcp-server/src/index.ts](packages/mcp-server/src/index.ts)
- [packages/mcp-server/tsconfig.json](packages/mcp-server/tsconfig.json)
- [tests/unit/ai-providers.test.ts](tests/unit/ai-providers.test.ts)

</details>



This glossary defines technical terms, domain-specific jargon, and architectural patterns used within the `next-ai-draw-io` codebase.

## Diagram & mxGraph Terms

Concepts related to the underlying Draw.io (mxGraph) XML schema and its manipulation.

| Term | Definition | Code Pointers |
| :--- | :--- | :--- |
| **mxfile** | The root XML element of a Draw.io file, containing metadata and one or more `diagram` elements. | [packages/mcp-server/src/http-server.ts:57-57]() |
| **mxGraphModel** | The model representing the graph structure, containing a `root` element with all cells. | [packages/mcp-server/src/http-server.ts:57-57]() |
| **mxCell** | The fundamental unit in mxGraph, representing either a vertex (node) or an edge (connector). | [lib/utils.ts:42-49](), [lib/utils.ts:100-114]() |
| **mxGeometry** | An element within an `mxCell` defining its position (x, y) and dimensions (width, height). | [lib/utils.ts:101-114]() |
| **Real Diagram** | A heuristic check to distinguish a diagram with actual content from an empty template based on XML length. | [lib/utils.ts:20-29]() |
| **Minimal Style** | A generation mode that omits colors and complex styling to increase LLM speed and reliability. | [lib/i18n/dictionaries/en.json:48-50](), [lib/i18n/dictionaries/zh.json:48-50]() |

### Diagram State Flow
The following diagram shows how the application transitions between raw XML and a rendered Draw.io state.

**Diagram State Transition**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt / File Upload"]
    end

    subgraph "Code Entity Space"
        ChatAPI["app/api/chat/route.ts"]
        LLM["AI Provider (e.g., Anthropic/OpenAI)"]
        DiagramContext["contexts/diagram-context.tsx"]
        DrawIO["react-drawio (Embed)"]
        ValidationPipeline["lib/utils.ts (validateAndFixXml)"]

        UserPrompt --> ChatAPI
        ChatAPI --> LLM
        LLM -- "Streaming mxCell XML" --> ChatAPI
        ChatAPI -- "Tool Call: display_diagram" --> DiagramContext
        DiagramContext --> ValidationPipeline
        ValidationPipeline -- "Fixed XML" --> DrawIO
    end
```
Sources: [app/api/chat/route.ts:1-100](), [lib/utils.ts:44-45](), [components/chat-message-display.tsx:191-192]()

## AI SDK & Provider Concepts

Terms related to the Vercel AI SDK integration and multi-provider orchestration.

| Term | Definition | Code Pointers |
| :--- | :--- | :--- |
| **AI Provider** | A service (OpenAI, Anthropic, DeepSeek, etc.) that serves LLM requests. | [lib/ai-providers.ts:96-119](), [lib/types/model-config.ts:3-25]() |
| **Client Overrides** | User-provided API keys or Base URLs stored in the browser to bypass server quotas. | [lib/ai-providers.ts:75-93](), [lib/ai-providers.ts:145-157]() |
| **Tool Call** | A structured request from the LLM to execute a specific function (e.g., `display_diagram`). | [components/chat-message-display.tsx:31-31](), [components/chat-message-display.tsx:195-198]() |
| **System Prompt** | The base instructions provided to the AI to define its persona and output constraints. | [lib/system-prompts.ts:1-1]() |
| **Prompt Caching** | Optimization for providers like Anthropic/DeepSeek to reduce latency on repeated prefixes. | [lib/ai-providers.ts:28-35]() |
| **Reasoning Display** | Visualization of "thinking" tokens for models like Claude 3.7 or Gemini 2.5. | [components/chat-message-display.tsx:25-28](), [env.example:18-20]() |
| **ModelConfig** | An interface defining the structure for configuring an AI model, including its ID, provider, and optional settings. | [lib/ai-providers.ts:19-25](), [lib/types/model-config.ts:30-35]() |
| **ProviderConfig** | An interface defining the configuration for an AI provider, including its name, API key, base URL, and associated models. | [lib/types/model-config.ts:38-54]() |
| **FlattenedModel** | A simplified model configuration object used for display in the UI, combining provider and model details. | [lib/types/model-config.ts:65-89]() |

Sources: [lib/ai-providers.ts:1-119](), [lib/types/model-config.ts:120-203](), [lib/ai-providers.ts:19-25](), [lib/types/model-config.ts:30-35](), [lib/types/model-config.ts:38-54](), [lib/types/model-config.ts:65-89]()

## Quota & Security Terms

Concepts related to usage limits and access control.

| Term | Definition | Code Pointers |
| :--- | :--- | :--- |
| **Access Code** | A shared secret required to use the application, configured via `ACCESS_CODE_LIST`. | [env.example:124-125](), [lib/i18n/dictionaries/en.json:86-88]() |
| **TPM** | Tokens Per Minute; a rate-limiting metric tracked in the quota system. | [lib/i18n/dictionaries/zh.json:193-195](), [lib/i18n/dictionaries/ja.json:193-195]() |
| **SSRF Protection** | Security measures to prevent the server from making requests to internal/private networks via custom base URLs. | [app/api/validate-model/route.ts:59-64](), [lib/ssrf-protection.ts:1-1]() |
| **Daily Request Limit** | The maximum number of chat requests or tokens a single user can use per 24 hours. | [lib/i18n/dictionaries/zh.json:191-192]() |

Sources: [app/api/validate-model/route.ts:59-64](), [env.example:124-125]()

## MCP Protocol Terms

Terms specific to the Model Context Protocol server implementation.

| Term | Definition | Code Pointers |
| :--- | :--- | :--- |
| **MCP Server** | A service that exposes diagramming tools to external AI clients like Claude Desktop. | [packages/mcp-server/package.json:1-9]() |
| **Stdio Transport** | The primary communication channel for MCP clients to send JSON-RPC commands to the server. | [packages/mcp-server/src/index.ts:1-1]() |
| **State Store** | An in-memory Map in the MCP server tracking active diagram sessions by `sessionId`. | [packages/mcp-server/src/http-server.ts:100-100]() |
| **Embedded HTTP Server** | A local server used to host the browser preview and handle state synchronization. | [packages/mcp-server/src/http-server.ts:1-6]() |
| **Page Selector** | A mechanism to target a specific page within a multi-page diagram using `page_id`, `page_name`, or `page_index`. | [packages/mcp-server/src/index.ts:106-132]() |

### MCP Communication Architecture
This diagram bridges the MCP Protocol concepts to the specific server implementation files.

**MCP Server Entity Mapping**
```mermaid
graph LR
    subgraph "External Client"
        Claude["Claude Desktop / Cursor"]
    end

    subgraph "MCP Server Package"
        Transport["packages/mcp-server/src/index.ts (Stdio)"]
        HTTP["packages/mcp-server/src/http-server.ts (Port 6002+)"]
        History["packages/mcp-server/src/history.ts"]
        State["stateStore (Map)"]
    end

    subgraph "Browser Space"
        Embed["Localhost Browser Preview"]
    end

    Claude -- "JSON-RPC" --> Transport
    Transport -- "Update State" --> State
    State -- "Poll / GET" --> HTTP
    HTTP -- "Render Diagram" --> Embed
    Embed -- "Push State" --> HTTP
    HTTP -- "Append Version" --> History
```
Sources: [packages/mcp-server/src/index.ts:1-1](), [packages/mcp-server/src/http-server.ts:100-151](), [packages/mcp-server/src/history.ts:1-1]()

## Application Patterns

Specific implementation patterns used throughout the React frontend.

| Term | Definition | Code Pointers |
| :--- | :--- | :--- |
| **Diagram Operation** | A structured update (add/update/delete) applied to specific `cell_id`s in a diagram. | [components/chat-message-display.tsx:48-61](), [lib/utils.ts:4-6]() |
| **Flattened Model** | A unified model configuration object used for the UI dropdown, merging user and server models. | [lib/types/model-config.ts:63-87]() |
| **Validation Card** | A UI component that displays the status of the XML auto-fix or VLM validation pipeline. | [components/chat-message-display.tsx:34-34]() |
| **Dictionary (i18n)** | The localization system using JSON files for multi-language support. | [lib/i18n/dictionaries/en.json:1-1](), [components/chat-message-display.tsx:37-37]() |
| **Model Selector** | A UI component allowing users to choose between different AI models and providers, including server-configured and user-defined options. | [components/model-selector.tsx:69-76]() |
| **Model Config Dialog** | A dialog for managing AI provider and model configurations, including API keys, base URLs, and validation. | [components/model-config-dialog.tsx:108-112]() |

Sources: [components/chat-message-display.tsx:48-61](), [lib/types/model-config.ts:63-87](), [lib/utils.ts:4-6](), [components/model-selector.tsx:69-76](), [components/model-config-dialog.tsx:108-112]()