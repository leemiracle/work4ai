<!-- source: DeepWiki mcp.deepwiki.com · repo DayuanJiang/next-ai-draw-io · page 1 Overview · fetched 2026-11-19 -->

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

