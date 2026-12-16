# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [app/globals.css](app/globals.css)
- [app/layout.tsx](app/layout.tsx)
- [env/client.ts](env/client.ts)
- [env/server.ts](env/server.ts)
- [lib/tools/index.ts](lib/tools/index.ts)
- [lib/tools/supermemory.ts](lib/tools/supermemory.ts)
- [lib/utils.ts](lib/utils.ts)
- [next.config.ts](next.config.ts)
- [package.json](package.json)

</details>



## Purpose and Scope

This document provides a high-level introduction to Scira, an agentic research platform that enables users to conduct research at the speed of thought. The system plans multi-step workflows, retrieves information from live sources, and provides cited answers to help users think faster.

This overview covers:
- The application's core architecture and design patterns.
- The 17+ search modes and their specialized capabilities.
- The AI model provider system supporting 180+ models from 10+ providers.
- The 28-tool ecosystem spanning search, financial, location, media, and utility functions.
- The technology stack and key dependencies.
- High-level request flow and system integration patterns.

For detailed information about specific subsystems, see:
- **Project Setup**: [Page 2]()
- **Application Architecture**: [Page 3]()
- **Chat Interface**: [Page 4]()
- **Backend Services**: [Page 5]()
- **Content Rendering**: [Page 6]()
- **User Management**: [Page 7]()
- **Advanced Features**: [Page 8]()

**Sources:** [README.md:1-10](), [README.md:43-96](), [package.json:1-190]()

## Application Purpose

Scira is an agentic research platform that plans, retrieves, and cites information to accelerate research workflows. The system breaks complex questions into sub-tasks, searches live sources, cross-checks evidence, and delivers grounded answers with inline citations [README.md:43-48](). The platform supports 180+ AI models from providers including xAI, OpenAI, Anthropic, Google, and more [README.md:119-135]().

The system implements **Agentic Planning**, where the AI selects the right models and tools to execute multi-step workflows end-to-end [README.md:53-53](). It features specialized search modes for Web, X (Twitter), Academic papers, Stocks, and more [README.md:58-78](). Advanced features include **Lookouts** for recurring research monitoring [README.md:56-56]() and **Connectors** for searching personal data in Google Drive, Notion, and OneDrive [README.md:75-75]().

**Sources:** [README.md:1-10](), [README.md:43-56](), [README.md:58-78]()

## High-Level System Architecture

Scira is built on Next.js 16 (Canary) [package.json:153]() and utilizes the Vercel AI SDK for model orchestration [package.json:111]().

```mermaid
graph TB
    subgraph "Client Layer (Next.js App Router)"
        UI["ChatInterface<br/>(components/chat/chat-interface.tsx)"]
        Form["FormComponent<br/>(components/chat/form.tsx)"]
        Renderer["MarkdownRenderer<br/>(components/markdown-renderer.tsx)"]
    end
    
    subgraph "Server Layer (Next.js API & Actions)"
        SearchAPI["/api/search<br/>(app/api/search/route.ts)"]
        Actions["Server Actions<br/>(app/actions.ts)"]
        McpAPI["/api/mcp<br/>(app/api/mcp/route.ts)"]
    end
    
    subgraph "AI & Tool Orchestration"
        SciraProvider["scira Custom Provider<br/>(ai/providers.ts)"]
        ToolLoader["loadConfiguredTools<br/>(lib/search/tool-loader.ts)"]
        SearchStrategy["SearchStrategy Pattern<br/>(lib/tools/web-search.ts)"]
    end
    
    subgraph "Persistence & Services"
        DB[("PostgreSQL<br/>(Drizzle ORM)")]
        Redis[("Upstash Redis<br/>(Rate Limiting/Cache)")]
        Storage[("Vercel Blob / S3")]
    end
    
    subgraph "External Integrations"
        SearchEngines["Exa / Tavily / Firecrawl / Parallel"]
        ModelProviders["xAI / OpenAI / Anthropic / Google"]
        ExternalApps["Notion / Slack / GitHub (MCP)"]
    end
    
    UI --> Form
    Form --> SearchAPI
    SearchAPI --> SciraProvider
    SearchAPI --> ToolLoader
    ToolLoader --> SearchStrategy
    SearchStrategy --> SearchEngines
    SciraProvider --> ModelProviders
    Actions --> DB
    Actions --> Redis
    McpAPI --> ExternalApps
    Renderer --> UI
```

**Architectural Diagram: Scira System Layers**

The architecture follows a clear separation:
1.  **Frontend**: React components utilizing `useChat` and `useDataStream` for real-time interaction [package.json:31]().
2.  **API Layer**: Edge-compatible routes handling streaming text and tool calls via `streamText` [package.json:102]().
3.  **Tool System**: A factory-based tool loading mechanism that dynamically injects capabilities based on the active `SearchGroupId` [lib/utils.ts:41-59]().
4.  **Data Layer**: Type-safe persistence using Drizzle ORM with PostgreSQL [package.json:130]().

**Sources:** [package.json:111-160](), [app/layout.tsx:1-163](), [lib/utils.ts:25-59](), [next.config.ts:1-105]()

## Search Modes System

Scira organizes functionality into 18+ distinct search modes (defined as `SearchGroupId`). The search mode determines the toolset, system prompt, and UI presentation.

### Search Group Configuration
The search groups are defined in `lib/utils.ts` and categorized by their requirements (Auth/Pro).

| Mode ID | Display Name | Primary Capability | Auth | Pro |
| :--- | :--- | :--- | :--- | :--- |
| `web` | Web | General internet search (Exa/Tavily/Parallel) | No | No |
| `extreme` | Extreme | Multi-step deep research + Code Execution | Yes | No |
| `x` | X | Real-time X/Twitter post search via Grok | No | No |
| `academic` | Academic | Scholarly papers and citations | No | No |
| `stocks` | Stocks | Market data and OHLC charts | No | No |
| `code` | Code | Programming context and documentation | No | No |
| `connectors`| Connectors | Search Drive, Notion, OneDrive | Yes | Yes |
| `memory` | Memory | Personal memory storage (Supermemory) | Yes | No |
| `canvas` | Canvas | Interactive dashboards and visual reports | Yes | Yes |

**Sources:** [lib/utils.ts:41-59](), [lib/utils.ts:77-216](), [README.md:58-78]()

## Tool Ecosystem

Scira provides 28+ specialized tools registered with the AI SDK. These are defined in `lib/tools/index.ts` and loaded dynamically based on the search mode.

```mermaid
graph LR
    subgraph "Search Tools"
        Web["webSearchTool"]
        X["xSearchTool"]
        Academic["academicSearchTool"]
        Reddit["redditSearchTool"]
    end
    
    subgraph "Productivity Tools"
        Interpreter["codeInterpreterTool"]
        Translate["textTranslateTool"]
        Memory["createMemoryTools"]
        Files["fileQuerySearchTool"]
    end
    
    subgraph "Financial & Location"
        Stocks["stockChartTool"]
        Crypto["coinDataTool"]
        Weather["weatherTool"]
        Maps["findPlaceOnMapTool"]
    end
    
    subgraph "Media"
        YouTube["youtubeSearchTool"]
        Spotify["spotifySearchTool"]
        Movies["movieTvSearchTool"]
    end
```

**Diagram: Tool Category Mapping**

Key implementations include:
-   **Web Search**: Implements a Strategy pattern supporting Exa, Firecrawl, Parallel, and Tavily [lib/utils.ts:62-66]().
-   **Code Execution**: Uses `@daytonaio/sdk` for sandboxed Python execution [package.json:38]().
-   **Memory**: Integrated via `@supermemory/tools` using `userId`-scoped container tags [lib/tools/supermemory.ts:5-9]().
-   **Charts**: Uses `recharts` and `echarts` for interactive data visualization [package.json:131-132](), [package.json:169]().

**Sources:** [lib/tools/index.ts:1-30](), [README.md:80-118](), [package.json:38](), [lib/tools/supermemory.ts:1-9]()

## Technology Stack

### Core Dependencies
Scira leverages a modern TypeScript stack with heavy emphasis on AI orchestration and performance.

| Category | Library / Service | Purpose |
| :--- | :--- | :--- |
| **Framework** | Next.js 16 (Canary) | App Router, Server Actions, Edge Functions [package.json:153]() |
| **AI SDK** | Vercel AI SDK (`ai`) | Unified LLM interface and streaming [package.json:111]() |
| **Database** | Drizzle ORM + PG | Type-safe database management [package.json:130](), [package.json:158]() |
| **Auth** | Better Auth | Authentication and Session management [package.json:118]() |
| **State** | Jotai | Atomic client-side state management [package.json:143]() |
| **Validation** | Zod | Schema validation and Environment variables [package.json:189]() |
| **Config** | `@t3-oss/env-nextjs` | Type-safe environment variable management [package.json:83]() |

**Sources:** [package.json:19-190](), [env/server.ts:1-64](), [env/client.ts:1-17]()

### AI Model Providers
The `scira` custom provider in `ai/providers.ts` wraps multiple SDKs:
-   **Direct SDKs**: Anthropic, OpenAI, Google, Groq, Mistral, xAI [package.json:20-32]().
-   **Compatibility**: `ai-sdk-ollama` for local models [package.json:114]().
-   **Specialized**: `@ai-sdk/mcp` for Model Context Protocol integrations [package.json:27]().

**Sources:** [package.json:20-32](), [package.json:111-115]()

## Infrastructure & Configuration

### Environment Management
The system uses a dual-schema approach for environment variables:
-   **Server**: Validates keys for AI providers (OpenAI, XAI, etc.), Database URLs, and Secrets [env/server.ts:8-62]().
-   **Client**: Exposes public keys like `NEXT_PUBLIC_GOOGLE_MAPS_API_KEY` [env/client.ts:7-10]().

### Build System
The project uses Next.js with **Turbopack** for development and build optimizations, including package aliasing for MathJax and extensive `optimizePackageImports` for UI libraries [next.config.ts:21-60]().

**Sources:** [env/server.ts:1-64](), [env/client.ts:1-17](), [next.config.ts:10-68]()

---

# Page: Project Setup & Configuration

# Project Setup & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/globals.css](app/globals.css)
- [app/layout.tsx](app/layout.tsx)
- [next.config.ts](next.config.ts)
- [package.json](package.json)
- [tsconfig.json](tsconfig.json)

</details>



This document provides an overview of the development environment setup, package management system, and configuration structure for the Scira AI search engine. It covers the tools and files required to initialize and configure a local development environment.

For detailed information about specific configuration aspects, see:
- [Dependencies & Package Management](#2.1) — Document the 200+ dependencies, their purposes, and how they integrate with Next.js, AI SDKs, UI libraries, and external services.
- [Environment Variables & Configuration](#2.2) — Explain the environment variable system using @t3-oss/env-nextjs, including server-side and client-side variables, validation schemas, and API key management.
- [Next.js Configuration & Build Setup](#2.3) — Detail the Next.js configuration including compiler options, Turbopack settings, Webpack customizations, image optimization, and HTTP headers.
- [Root Layout & Global Styling](#2.4) — Describe the root layout component, global CSS imports, font configuration, metadata setup, provider hierarchy, and the multi-theme design system.

## Project Overview

Scira is built on **Next.js 16.2.1-canary.2** using **React 19** and **TypeScript**. The project employs a modern stack optimized for AI streaming, high-performance rendering, and extensive tool integration.

**Sources:** [package.json:153-162]()

## Package Management

The project uses `npm` or `pnpm` as its package manager, as defined in the `package.json`. It manages a complex tree of over 200 dependencies across AI, UI, and infrastructure layers.

### Natural Language to Code Entity Mapping: Setup
```mermaid
graph TD
    subgraph "Natural Language Space"
        Dep["Project Dependencies"]
        Script["Build Scripts"]
        Config["Compiler Settings"]
    end

    subgraph "Code Entity Space"
        PJ["package.json"]
        TS["tsconfig.json"]
        NC["next.config.ts"]
    end

    Dep -- "defined in" --> PJ
    Script -- "defined in" --> PJ
    Config -- "defined in" --> TS
    Config -- "defined in" --> NC
```
**Sources:** [package.json:1-190](), [tsconfig.json:1-35](), [next.config.ts:1-10]()

## Core Dependency Architecture

Scira's architecture is heavily dependent on the Vercel AI SDK and a wide array of specialized UI and utility libraries.

```mermaid
graph TB
    subgraph "Core Framework"
        NextJS["next @16.2.1-canary.2"]
        React19["react @19.2.4"]
    end
    
    subgraph "AI SDK Ecosystem"
        AISDK["ai @6.0.132"]
        AIAnthropic["@ai-sdk/anthropic"]
        AIOpenAI["@ai-sdk/openai"]
        AIGoogle["@ai-sdk/google"]
        AIGroq["@ai-sdk/groq"]
    end
    
    subgraph "UI & Styling"
        Tailwind["tailwindcss @4.2.2"]
        Radix["@radix-ui/react-*"]
        Framer["framer-motion"]
    end

    NextJS --> React19
    AISDK --> NextJS
    AIAnthropic --> AISDK
    AIOpenAI --> AISDK
    Tailwind --> NextJS
```

| Category | Key Packages | Purpose |
|----------|--------------|---------|
| **AI Providers** | `@ai-sdk/openai`, `@ai-sdk/anthropic`, `@ai-sdk/google`, `@ai-sdk/groq`, `@ai-sdk/xai` | Multi-model provider support [package.json:20-32]() |
| **Database/ORM** | `drizzle-orm`, `pg` | Type-safe database interactions [package.json:130, 158]() |
| **Authentication** | `better-auth` | Comprehensive auth system [package.json:118]() |
| **State/UI** | `jotai`, `radix-ui`, `framer-motion` | Primitive UI components and state [package.json:143, 159, 139]() |
| **Utilities** | `zod`, `date-fns`, `lucide-react` | Validation, formatting, and icons [package.json:189, 126, 147]() |

**Sources:** [package.json:19-190]()

## Development Scripts

The project defines standard Next.js scripts for the development lifecycle:

```json
"scripts": {
  "dev": "next dev",
  "build": "next build",
  "start": "next start",
  "lint": "eslint",
  "typecheck": "tsgo --noEmit",
  "fix": "prettier --write . --ignore-path .gitignore"
}
```
**Sources:** [package.json:6-13]()

## Build System Configuration

The build system is managed via `next.config.ts` and `tsconfig.json`. Key features include:

- **Turbopack Support**: Custom aliases for MathJax font resolution [next.config.ts:21-27]().
- **React Compiler**: Enabled for optimized rendering performance [next.config.ts:28]().
- **Environment Validation**: Server and client environment variables are imported and validated during the build process using `jiti` [next.config.ts:5-9]().
- **Memory Optimizations**: `webpackMemoryOptimizations` and filesystem caching are enabled for faster builds [next.config.ts:30-32]().
- **Strict Type Checking**: Configured with `strict: true` and `moduleResolution: "bundler"` [tsconfig.json:7, 11]().

For details, see [Next.js Configuration & Build Setup](#2.3).

**Sources:** [next.config.ts:5-32](), [tsconfig.json:1-15]()

## Global Styles & Layout

The application uses a `RootLayout` that wraps all pages with necessary providers and global styles.

- **CSS Architecture**: Uses Tailwind CSS v4 with custom variants for multiple themes like `dark`, `light`, `colourful`, `t3chat`, `claudedark`, and `claudelight` [app/globals.css:5-10]().
- **Font Strategy**: Utilizes `next/font/google` for optimized loading of fonts including `Geist`, `Be_Vietnam_Pro`, and `Instrument_Serif` [app/layout.tsx:6, 105-136]().
- **Provider Hierarchy**: Includes `NuqsAdapter`, `Providers`, `SidebarProvider`, and `HapticsProvider` to manage global state and UI behavior [app/layout.tsx:149-158]().

For details, see [Root Layout & Global Styling](#2.4).

**Sources:** [app/layout.tsx:138-163](), [app/globals.css:1-10]()

---

# Page: Dependencies & Package Management

# Dependencies & Package Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)

</details>



This page documents Scira's dependency management system, including the package manager configuration, dependency categories, version pinning strategy, and the 200+ npm packages used across AI SDKs, UI libraries, and external service integrations. For runtime environment configuration of these dependencies, see [2.2 Environment Variables & Configuration](). For how specific AI provider packages are integrated into the unified provider system, see [3.2 AI Model Provider System]().

## Package Manager: pnpm

Scira uses **pnpm** as its package manager. The configuration is defined in [package.json:1-190]().

**pnpm Configuration:**

| Setting | Value | Purpose |
|---------|-------|---------|
| `type` | `module` | Enforces ES Modules (ESM) throughout the project |
| `private` | `true` | Prevents accidental publication to npm |

**Package Overrides:**
The project manages specific version compatibility through the Next.js and React canary/experimental ecosystem.
- `next`: `^16.2.1-canary.2` [package.json:153]()
- `react`: `^19.2.4` [package.json:160]()
- `react-dom`: `^19.2.4` [package.json:162]()

**Sources:** [package.json:1-190]()

## Dependency Architecture

**High-Level Dependency Graph**

```mermaid
graph TB
    subgraph "app/* Route Handlers"
        SearchAPI["app/api/search/route.ts"]
        ChatAPI["app/api/chat/route.ts"]
        VoiceAPI["app/api/transcribe/route.ts"]
    end
    
    subgraph "AI & ML Dependencies"
        AICore["ai@6.0.132<br/>streamText(), generateText()"]
        AIReact["@ai-sdk/react@3.0.134<br/>useChat(), useCompletion()"]
        
        subgraph "lib/providers/scira.ts"
            xAI["@ai-sdk/xai@3.0.71<br/>xai('grok-3')"]
            OpenAI["@ai-sdk/openai@3.0.46<br/>openai('gpt-4o')"]
            Google["@ai-sdk/google@3.0.51<br/>google('gemini-2.0-flash')"]
            Anthropic["@ai-sdk/anthropic@3.0.62<br/>anthropic('claude-3-5-sonnet')"]
            Groq["@ai-sdk/groq@3.0.30<br/>groq('llama-3.3-70b')"]
            Mistral["@ai-sdk/mistral@3.0.25"]
            Cohere["@ai-sdk/cohere@3.0.26"]
            Gateway["@ai-sdk/gateway@3.0.76"]
            Baseten["@ai-sdk/baseten@1.0.39"]
        end
        
        ElevenLabs["@ai-sdk/elevenlabs@2.0.25<br/>Text-to-Speech"]
    end
    
    subgraph "UI Framework & Components"
        Radix["20+ @radix-ui/react-*<br/>Dialog, Dropdown, Popover, etc."]
        Lucide["lucide-react@0.577.0<br/>Icon components"]
        Phosphor["@phosphor-icons/react@2.1.10"]
        Huge["@hugeicons/react@1.1.6"]
        Motion["framer-motion@12.38.0<br/>AnimatePresence, motion.*"]
        Sonner["sonner@2.0.7<br/>toast(), Toaster"]
        Vaul["vaul@1.1.2<br/>Drawer"]
        Cmdk["cmdk@1.1.1<br/>Command"]
    end
    
    subgraph "Data & Persistence"
        Drizzle["drizzle-orm@0.45.1<br/>sql, eq, and, or"]
        PG["pg@8.20.0<br/>PostgreSQL Client"]
        UpstashRedis["@upstash/redis@1.37.0<br/>Redis.fromEnv()"]
        UpstashRatelimit["@upstash/ratelimit@2.0.8"]
    end
    
    subgraph "Tool Integrations"
        Exa["exa-js@2.8.0<br/>Exa class"]
        Tavily["@tavily/core@0.7.2<br/>tavily.search()"]
        Firecrawl["@mendable/firecrawl-js@4.16.0<br/>FirecrawlApp"]
        Supermemory["@supermemory/tools@1.4.1<br/>createConnectorTool()"]
        Daytona["@daytonaio/sdk@0.140.0<br/>Code Interpreter"]
    end
    
    SearchAPI --> AICore
    SearchAPI --> Drizzle
    SearchAPI --> Exa
    ChatAPI --> AIReact
    
    AICore --> xAI
    AICore --> OpenAI
    AICore --> Google
    AICore --> Anthropic
    AICore --> Groq
    AICore --> Mistral
    AICore --> Cohere
    AICore --> Gateway
```

**Sources:** [package.json:19-190]()

## Core Dependency Categories

### 1. AI Provider SDKs (15+ Packages)

Scira integrates a vast array of AI model providers through the Vercel AI SDK ecosystem.

| Package | Version | Provider | Usage |
|---------|---------|----------|-------|
| `@ai-sdk/xai` | 3.0.71 | xAI | Grok models [package.json:32]() |
| `@ai-sdk/openai` | 3.0.46 | OpenAI | GPT-4o, o1, o3-mini [package.json:29]() |
| `@ai-sdk/google` | 3.0.51 | Google | Gemini 2.0/1.5 [package.json:25]() |
| `@ai-sdk/anthropic` | 3.0.62 | Anthropic | Claude 3.5 Sonnet/Haiku [package.json:20]() |
| `@ai-sdk/groq` | 3.0.30 | Groq | Llama 3.3, Mixtral [package.json:26]() |
| `@ai-sdk/mistral` | 3.0.25 | Mistral | Mistral Large, Pixtral [package.json:28]() |
| `@ai-sdk/cohere` | 3.0.26 | Cohere | Command R+ [package.json:22]() |
| `ai-sdk-ollama` | 3.8.1 | Ollama | Local model support [package.json:114]() |
| `@ai-sdk/mcp` | 1.0.29 | MCP | Model Context Protocol [package.json:27]() |

**Core AI Logic:**
- `ai@6.0.132` - Base SDK for streaming and tool calling [package.json:111]().
- `@ai-sdk/react@3.0.134` - Frontend hooks for chat state management [package.json:31]().
- `ai-resumable-stream@1.1.1` - Custom logic for handling interrupted streams [package.json:112]().

**Sources:** [package.json:19-32,111-115]()

### 2. UI Component Library (30+ Packages)

Scira utilizes **Radix UI** for accessible primitives, styled with **Tailwind CSS**.

**Component Library to Code Entity Mapping**

```mermaid
graph LR
    subgraph "Radix UI Primitives -> components/ui/*"
        Dialog["@radix-ui/react-dialog<br/>→ ui/dialog.tsx"]
        Dropdown["@radix-ui/react-dropdown-menu<br/>→ ui/dropdown-menu.tsx"]
        Popover["@radix-ui/react-popover<br/>→ ui/popover.tsx"]
        Tooltip["@radix-ui/react-tooltip<br/>→ ui/tooltip.tsx"]
        Select["@radix-ui/react-select<br/>→ ui/select.tsx"]
        Tabs["@radix-ui/react-tabs<br/>→ ui/tabs.tsx"]
        ScrollArea["@radix-ui/react-scroll-area<br/>→ ui/scroll-area.tsx"]
    end
    
    subgraph "Styling & Animation"
        Tailwind["tailwindcss@4.2.2"]
        Motion["framer-motion@12.38.0"]
        CVA["class-variance-authority@0.7.1"]
    end
    
    Dialog --> Tailwind
    Motion --> Dialog
```

**Icon Systems:**
- `lucide-react@0.577.0` - Primary icon set [package.json:147]().
- `@hugeicons/react@1.1.6` - Specialized research icons [package.json:45]().
- `@phosphor-icons/react@2.1.10` - Secondary icon set [package.json:55]().

**Sources:** [package.json:44-45,55,58-77,121,139,147,180,193]()

### 3. Data Persistence & Infrastructure

**Data Layer Code Entity Mapping**

```mermaid
graph TB
    subgraph "lib/db/schema.ts"
        ORM["drizzle-orm@0.45.1<br/>sql, pgTable()"]
        PG["pg@8.20.0<br/>Pool, Client"]
    end
    
    subgraph "Caching & Rate Limiting"
        UpstashRedis["@upstash/redis@1.37.0"]
        UpstashLimit["@upstash/ratelimit@2.0.8"]
        QStash["@upstash/qstash@2.10.1<br/>Cron/Lookouts"]
    end
    
    subgraph "Storage"
        S3["@aws-sdk/client-s3@3.1013.0"]
        VercelBlob["@vercel/blob@2.3.1"]
    end
    
    ORM --> PG
    UpstashLimit --> UpstashRedis
```

**Database & Caching:**
- `drizzle-orm@0.45.1`: TypeScript ORM for PostgreSQL [package.json:130]().
- `@upstash/redis@1.37.0`: Serverless Redis for chat history caching and state [package.json:93]().
- `@upstash/ratelimit@2.0.8`: Tier-based rate limiting for Pro/Max users [package.json:92]().
- `@upstash/qstash@2.10.1`: Task scheduling for "Scheduled Lookouts" [package.json:91]().

**Sources:** [package.json:33-35,91-93,99,130,158]()

### 4. Specialized Content Rendering

Scira renders complex data types including LaTeX, code, charts, and maps.

| Feature | Package | Usage |
|---------|---------|-------|
| LaTeX | `katex@0.16.39` | Math formula rendering [package.json:145]() |
| Markdown | `react-markdown@10.1.0` | Message body rendering [package.json:165]() |
| Code Syntax | `react-syntax-highlighter` | Code block highlighting [package.json:166]() |
| Charts | `recharts@2.15.4` | Financial and data visualizations [package.json:169]() |
| Advanced Charts | `echarts@5.6.0` | Complex tool visualizations [package.json:131]() |
| Maps | `leaflet@1.9.4` | Interactive location displays [package.json:146]() |
| Canvas | `@json-render/react` | Dynamic UI generation in Canvas mode [package.json:47]() |

**Sources:** [package.json:46-47,131-132,145-146,164-166,169]()

### 5. Authentication & Payments

Scira uses **Better Auth** with specialized provider plugins.

- `better-auth@1.5.5`: Core authentication framework [package.json:118]().
- `@polar-sh/better-auth@1.8.3`: Polar.sh integration for global subscriptions [package.json:56]().
- `@dodopayments/better-auth@1.4.3`: DodoPayments integration for India/UPI support [package.json:39]().
- `resend@6.9.4`: Email delivery for magic links and lookouts [package.json:172]().

**Sources:** [package.json:39-40,56-57,118,128,172]()

### 6. External Service SDKs

These packages power the specialized "Tools" used by the AI agents.

- `exa-js@2.8.0`: Semantic search and web crawling [package.json:136]().
- `@tavily/core@0.7.2`: AI-optimized search engine [package.json:88]().
- `@daytonaio/sdk@0.140.0`: Secure sandboxed code execution [package.json:38]().
- `amadeus@11.0.0`: Flight and travel data [package.json:116]().
- `@supermemory/tools@1.4.1`: Integration with personal memory storage [package.json:82]().
- `@mendable/firecrawl-js@4.16.0`: Web-to-markdown scraping [package.json:50]().

**Sources:** [package.json:38,50,82,88,116,136]()

## Build & Development Workflow

The development environment is optimized for speed and type safety.

```mermaid
graph LR
    subgraph "Development Scripts"
        Dev["pnpm dev<br/>next dev"]
        Lint["pnpm lint<br/>eslint"]
        Typecheck["pnpm typecheck<br/>tsgo --noEmit"]
        Knip["pnpm knip<br/>Unused dependency check"]
    end
    
    subgraph "Build Process"
        Build["pnpm build<br/>next build"]
        PostCSS["postcss@8.5.8"]
        TailwindBuild["@tailwindcss/postcss@4.2.2"]
    end
    
    Dev --> Typecheck
    Build --> PostCSS
    PostCSS --> TailwindBuild
```

**Key Dev Tools:**
- `typescript@native-preview`: Bleeding edge TypeScript support [package.json:205]().
- `knip`: Identifies unused files and dependencies [package.json:14]().
- `babel-plugin-react-compiler`: Enables the new React Forget compiler [package.json:206]().
- `tsgo`: Specialized wrapper for TypeScript execution [package.json:11]().

**Sources:** [package.json:6-18,191-212]()

---

This dependency system supports Scira's goal of being a highly modular, agentic research platform. By leveraging the Vercel AI SDK ecosystem and a robust set of specialized tools, the codebase remains maintainable despite its 200+ dependencies.

---

# Page: Environment Variables & Configuration

# Environment Variables & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [env/client.ts](env/client.ts)
- [env/server.ts](env/server.ts)
- [lib/constants.ts](lib/constants.ts)
- [lib/tools/index.ts](lib/tools/index.ts)
- [lib/tools/supermemory.ts](lib/tools/supermemory.ts)
- [lib/utils.ts](lib/utils.ts)

</details>



## Purpose and Scope

This document explains the environment variable configuration system in Scira, which uses the `@t3-oss/env-nextjs` library for type-safe environment variable validation. The system ensures that all required API keys and configuration values are present at build time and runtime, preventing deployment failures due to missing credentials.

This page covers the environment variable schema definitions, validation rules, API key management, and configuration patterns. For information about the Next.js build configuration itself, see [Next.js Configuration & Build Setup](). For authentication configuration details, see [Authentication & Authorization]().

---

## Environment Variable Architecture

The configuration system separates server-side and client-side environment variables into distinct modules, each with its own validation schema. Server-side variables are never exposed to the browser, while client-side variables require the `NEXT_PUBLIC_` prefix.

### Configuration Flow: Natural Language to Code Entities

The following diagram maps high-level configuration concepts to the specific code entities that implement them.

**Diagram: Configuration Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        API["API Credentials"]
        DB["Database Connection"]
        Public["Public Browser Config"]
    end

    subgraph "Code Entity Space (lib/ & env/)"
        SchemaS["serverEnv (env/server.ts)"]
        SchemaC["clientEnv (env/client.ts)"]
        ZodS["z.string().min(1)"]
        Tools["createMemoryTools (lib/tools/supermemory.ts)"]
    end

    API --> SchemaS
    DB --> SchemaS
    Public --> SchemaC
    
    SchemaS --> ZodS
    SchemaS --> Tools
```

**Sources:** [env/server.ts:6-64](), [env/client.ts:5-16](), [lib/tools/supermemory.ts:5-9]()

### System Data Flow

```mermaid
graph TB
    subgraph "Environment Files"
        EnvFile[".env / .env.local"]
        EnvExample[".env.example<br/>Template with 60+ variables"]
    end
    
    subgraph "Validation Layer (@t3-oss/env-nextjs)"
        ServerSchema["env/server.ts<br/>createEnv()"]
        ClientSchema["env/client.ts<br/>createEnv()"]
        ZodValidation["Zod Schema<br/>Type Checking"]
    end
    
    subgraph "Runtime Access"
        ServerCode["Server Components<br/>API Routes<br/>Server Actions"]
        ClientCode["Client Components<br/>Browser Context"]
    end
    
    subgraph "External Services"
        AIProviders["AI Providers<br/>OpenAI, Anthropic, xAI, etc."]
        DataServices["Data Services<br/>Redis, PostgreSQL, Blob Storage"]
        ThirdParty["Third-party APIs<br/>Search, Maps, Weather, etc."]
    end
    
    EnvFile --> ServerSchema
    EnvFile --> ClientSchema
    EnvExample -.->|"Reference for<br/>required variables"| EnvFile
    
    ServerSchema --> ZodValidation
    ClientSchema --> ZodValidation
    
    ZodValidation --> ServerCode
    ZodValidation --> ClientCode
    
    ServerCode --> AIProviders
    ServerCode --> DataServices
    ServerCode --> ThirdParty
    ClientCode --> ThirdParty
```

**Sources:** [env/server.ts:1-64](), [env/client.ts:1-16](), [.env.example:1-75]()

---

## Server-Side Environment Variables

The server environment configuration is defined in `env/server.ts` using the `createEnv` function. All variables are validated with Zod schemas, and the system throws an error at build time if any required variable is missing.

### Configuration Schema Structure

The server environment schema follows this pattern:

| Field | Type | Purpose |
|-------|------|---------|
| `server` | Object | Defines server-only environment variables [env/server.ts:7-62]() |
| `experimental__runtimeEnv` | `process.env` | Enables runtime validation [env/server.ts:63]() |

Each variable in the `server` object is typically validated with `z.string().min(1)` to ensure non-empty values.

**Sources:** [env/server.ts:6-64]()

---

## Environment Variable Categories

Scira requires over 50 server-side environment variables organized into functional categories:

### AI Provider API Keys

These keys enable access to the AI model ecosystem:

| Variable | Provider | Models |
|----------|----------|--------|
| `XAI_API_KEY` | xAI | Grok 3, Grok 4 [env/server.ts:8]() |
| `OPENAI_API_KEY` | OpenAI | GPT-4, GPT-5 [env/server.ts:9]() |
| `GROQ_API_KEY` | Groq | LLaMA, Mixtral [env/server.ts:11]() |
| `GOOGLE_GENERATIVE_AI_API_KEY` | Google | Gemini models [env/server.ts:12]() |

**Sources:** [env/server.ts:8-12](), [.env.example:2-7]()

### Database & Storage

Core infrastructure for data persistence and caching:

| Variable | Service | Purpose |
|----------|---------|---------|
| `DATABASE_URL` | PostgreSQL | Primary database connection string [env/server.ts:14]() |
| `REDIS_URL` | Redis | Caching and rate limiting [env/server.ts:22]() |
| `UPSTASH_REDIS_REST_URL` | Upstash | REST API endpoint for Redis [env/server.ts:23]() |
| `BLOB_READ_WRITE_TOKEN` | Vercel Blob | File upload storage [env/server.ts:39]() |

**Sources:** [env/server.ts:14-39](), [.env.example:13-15]()

### Authentication

OAuth provider credentials and session management:

| Variable | Purpose |
|----------|---------|
| `BETTER_AUTH_SECRET` | Session encryption key [env/server.ts:15]() |
| `GITHUB_CLIENT_ID` | GitHub OAuth ID [env/server.ts:16]() |
| `GOOGLE_CLIENT_ID` | Google OAuth ID [env/server.ts:18]() |
| `TWITTER_CLIENT_ID` | X/Twitter OAuth ID [env/server.ts:20]() |

**Sources:** [env/server.ts:15-21](), [.env.example:18-24]()

### Search & Web APIs

Search providers for different content types:

| Variable | Service | Search Capability |
|----------|---------|-------------------|
| `EXA_API_KEY` | Exa | Web and academic search [env/server.ts:27]() |
| `FIRECRAWL_API_KEY` | Firecrawl | Web scraping [env/server.ts:31]() |
| `PARALLEL_API_KEY` | Parallel AI | Reddit search [env/server.ts:33]() |
| `TAVILY_API_KEY` | Tavily | News and web search [env/server.ts:26]() |

**Sources:** [env/server.ts:26-33](), [.env.example:27-30]()

### Specialized Tools & Services

| Category | Variable | Purpose |
|----------|----------|---------|
| **Financial** | `VALYU_API_KEY` | Stocks and forex data [env/server.ts:28]() |
| **Crypto** | `COINGECKO_API_KEY` | Cryptocurrency prices [env/server.ts:41]() |
| **Media** | `TMDB_API_KEY` | Movie/TV metadata [env/server.ts:29]() |
| **YouTube** | `SUPADATA_API_KEY` | Video data extraction [env/server.ts:42]() |
| **Location** | `GOOGLE_MAPS_API_KEY`| Geocoding and places [env/server.ts:35]() |
| **Weather** | `OPENWEATHER_API_KEY`| Weather data [env/server.ts:34]() |
| **Memory** | `SUPERMEMORY_API_KEY`| Personal memory storage [env/server.ts:45]() |
| **Sandbox** | `DAYTONA_API_KEY` | Code sandbox execution [env/server.ts:13]() |

**Sources:** [env/server.ts:13-45](), [.env.example:9-52]()

---

## Client-Side Environment Variables

Client-side variables are accessible in the browser and must be prefixed with `NEXT_PUBLIC_`.

### Client Configuration Schema

```mermaid
graph LR
    ProcessEnv["process.env<br/>NEXT_PUBLIC_*"]
    ClientSchema["clientEnv object<br/>env/client.ts"]
    ClientComponent["Client Components<br/>Browser Runtime"]
    MapAPI["Google Maps API"]
    BuildServer["Build Server (MCP)"]
    
    ProcessEnv --> ClientSchema
    ClientSchema --> ClientComponent
    ClientComponent --> MapAPI
    ClientComponent --> BuildServer
```

The client environment configuration includes:

| Variable | Purpose |
|----------|---------|
| `NEXT_PUBLIC_GOOGLE_MAPS_API_KEY` | Google Maps API key for map rendering [env/client.ts:7]() |
| `NEXT_PUBLIC_BUILD_SERVER_URL` | URL for the MCP build server [env/client.ts:8]() |
| `NEXT_PUBLIC_BUILD_SERVER_SECRET` | Secret for build server auth [env/client.ts:9]() |

**Sources:** [env/client.ts:5-16](), [.env.example:72-75]()

---

## Type Safety and Validation

### Validation Flow

```mermaid
sequenceDiagram
    participant Build as "Build Process"
    participant EnvModule as "env/server.ts"
    participant Zod as "Zod Validator"
    participant ProcessEnv as "process.env"
    participant App as "Application Code"
    
    Build->>EnvModule: Import environment modules
    EnvModule->>ProcessEnv: Read environment variables
    EnvModule->>Zod: Validate against schema
    
    alt Missing or invalid variable
        Zod-->>Build: Throw validation error
        Build->>Build: Abort build
    else All variables valid
        Zod-->>EnvModule: Return typed environment object
        EnvModule-->>App: Export serverEnv
    end
    
    App->>EnvModule: Access serverEnv.XAI_API_KEY
    EnvModule-->>App: Return validated string value
```

**Sources:** [env/server.ts:2-64](), [env/client.ts:2-16]()

---

## Usage Patterns in the Codebase

Environment variables are accessed by importing the validated environment objects.

### Server-Side Usage (Example: Memory Tools)

In `lib/tools/supermemory.ts`, the `serverEnv` is used to initialize the Supermemory SDK:

```typescript
import { serverEnv } from '@/env/server';

export function createMemoryTools(userId: string) {
  return supermemoryTools(serverEnv.SUPERMEMORY_API_KEY, {
    containerTags: [userId],
  });
}
```

### Tool Loader Integration

Many tools are conditionally loaded or configured based on these variables. For instance, the `searchGroups` in `lib/utils.ts` uses `process.env.NEXT_PUBLIC_MCP_ENABLED` to determine if the "Apps" mode should be displayed.

| File | Variable Used | Context |
|------|---------------|---------|
| [lib/utils.ts:121]() | `NEXT_PUBLIC_MCP_ENABLED` | Toggle MCP "Apps" search group |
| [lib/tools/supermemory.ts:6]() | `SUPERMEMORY_API_KEY` | Initialize memory tools |

**Sources:** [lib/utils.ts:121](), [lib/tools/supermemory.ts:3-9]()

---

## Configuration Constants

Beyond environment variables, Scira uses `lib/constants.ts` for hardcoded configuration that does not change between environments:

| Constant | Value | Purpose |
|----------|-------|---------|
| `SEARCH_LIMITS.DAILY_SEARCH_LIMIT` | 3 | Limit for free users [lib/constants.ts:3]() |
| `SEARCH_LIMITS.EXTREME_SEARCH_LIMIT`| 1 | Limit for free users [lib/constants.ts:4]() |
| `AGENT_MODE_MONTHLY_LIMIT` | 50 | Limit for Max users [lib/constants.ts:8]() |
| `PRICING.PRO_MONTHLY` | 15 | Monthly USD price [lib/constants.ts:11]() |

**Sources:** [lib/constants.ts:1-13]()

---

## Security Considerations

### MCP Credentials Encryption
The system uses `MCP_CREDENTIALS_ENCRYPTION_KEY` to secure user-provided MCP server credentials before storing them in the database.
**Sources:** [env/server.ts:48](), [.env.example:53]()

### Server vs Client Separation
The strict separation prevents accidental exposure:
- **Private**: AI keys, Database URLs, OAuth Secrets [env/server.ts:7-62]()
- **Public**: Map keys, Build server URLs [env/client.ts:6-10]()

**Sources:** [env/server.ts:6-64](), [env/client.ts:5-16]()

---

# Page: Next.js Configuration & Build Setup

# Next.js Configuration & Build Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/globals.css](app/globals.css)
- [app/layout.tsx](app/layout.tsx)
- [next.config.ts](next.config.ts)
- [tsconfig.json](tsconfig.json)

</details>



This document details the Next.js configuration for Scira, including compiler options, Turbopack and Webpack customizations, image optimization, and HTTP security headers. Scira uses the latest Next.js features, including the React Compiler and Turbopack, to ensure high performance and modern developer experience.

## Next.js Configuration Architecture

The configuration is defined in `next.config.ts` using TypeScript. It utilizes `jiti` to import and validate environment variables at the very start of the configuration process, ensuring the build fails early if required variables are missing.

**Configuration Loading & Pipeline**

```mermaid
graph TB
    subgraph "Initialization"
        CONFIG_FILE["next.config.ts"]
        JITI["jiti loader"]
        ENV_SERVER["env/server.ts"]
        ENV_CLIENT["env/client.ts"]
    end
    
    subgraph "NextConfig Object"
        COMPILER["Compiler Options"]
        TURBO["Turbopack Settings"]
        WEBPACK["Webpack Fallbacks"]
        EXPERIMENTAL["Experimental Features"]
        HEADERS["HTTP Headers"]
        IMAGES["Image Optimization"]
    end
    
    subgraph "Build Output"
        JS_BUNDLE["JS/TS Bundles"]
        WASM_ASSETS["WASM/MathJax Assets"]
        SECURE_ROTES["Secure Routes"]
        OPT_IMAGES["Optimized Images"]
    end
    
    CONFIG_FILE --> JITI
    JITI --> ENV_SERVER
    JITI --> ENV_CLIENT
    
    CONFIG_FILE --> COMPILER
    CONFIG_FILE --> TURBO
    CONFIG_FILE --> WEBPACK
    CONFIG_FILE --> EXPERIMENTAL
    CONFIG_FILE --> HEADERS
    CONFIG_FILE --> IMAGES
    
    COMPILER --> JS_BUNDLE
    TURBO --> WASM_ASSETS
    WEBPACK --> WASM_ASSETS
    HEADERS --> SECURE_ROTES
    IMAGES --> OPT_IMAGES
```

Sources: [next.config.ts:1-10]()

## Compiler & Experimental Settings

Scira leverages the Next.js compiler for production optimizations and enables several experimental flags to push performance boundaries, specifically focusing on build speed and package tree-shaking.

| Feature | Configuration | Purpose |
| :--- | :--- | :--- |
| **React Compiler** | `reactCompiler: true` | Enables the automatic React memoization compiler. [next.config.ts:28-28]() |
| **Console Removal** | `removeConsole` | Removes `console.log` in production, excluding `error`. [next.config.ts:11-19]() |
| **Package Optimization** | `optimizePackageImports` | Tree-shakes 20+ libraries including Radix UI, Lucide, and Recharts. [next.config.ts:33-60]() |
| **Build Caching** | `turbopackFileSystemCache*` | Enables persistent caching for both Dev and Build modes. [next.config.ts:31-32]() |
| **Server Actions** | `bodySizeLimit: '2000mb'` | Increases limit for large file uploads/processing. [next.config.ts:61-63]() |
| **Memory Optimization** | `webpackMemoryOptimizations` | Reduces memory usage during Webpack builds. [next.config.ts:30-30]() |

Sources: [next.config.ts:11-68]()

## Build System: Turbopack & Webpack

Scira supports both Turbopack (for development and optimized builds) and Webpack (as a fallback). A significant portion of the configuration is dedicated to resolving complex dependencies like **MathJax** and ensuring proper module resolution for ESM packages.

### Alias and Module Resolution
Both bundlers are configured to resolve MathJax fonts to specific NewCM font files. This is critical for rendering mathematical notation in the research interface.

```mermaid
graph LR
    subgraph "Module Resolution Strategy"
        INPUT["#default-font import"]
        ALIAS_MAP["Alias: @mathjax/mathjax-newcm-font/mjs"]
        RESOLVER["Extension Resolver"]
    end

    INPUT --> ALIAS_MAP
    ALIAS_MAP --> RESOLVER
    RESOLVER -- ".mjs / .js" --> OUTPUT["Final Asset"]
```

*   **Turbopack Aliases:** Configured via `turbopack.resolveAlias` [next.config.ts:21-27]().
*   **Webpack Aliases:** Configured in the `webpack` function to mirror Turbopack behavior for environments not yet using Turbo [next.config.ts:89-105]().
*   **External Packages:** Libraries like `@aws-sdk/client-s3` and `shiki` are marked as `serverExternalPackages` or `transpilePackages` to handle Node.js native modules and modern ESM requirements [next.config.ts:70-86]().

Sources: [next.config.ts:21-27](), [next.config.ts:69-105]()

## Image Optimization

The image configuration is highly permissive to support the "Agentic Search" nature of the platform, where images can come from any web source.

*   **Remote Patterns:** Allows `https` and `http` from all hostnames (`**`) to support web-crawled content [next.config.ts:174-186]().
*   **Specific Optimizations:** Includes dedicated patterns for Google Favicons, Google Maps Static API, TMDB, and Vercel Blob storage [next.config.ts:187-225]().
*   **SVG Support:** `dangerouslyAllowSVG: true` is enabled to allow rendering of vector logos and icons from external tools [next.config.ts:173-173]().
*   **Quality:** Configured for `75` and `100` quality steps [next.config.ts:172-172]().

Sources: [next.config.ts:171-257]()

## Security Headers & Routing

Scira implements strict security headers via the `headers()` async function in `next.config.ts`.

### Security Policies
The configuration applies a default "Deny" policy for framing to prevent clickjacking, with specific exceptions for legal and about pages to allow OAuth validators (like Google's) to function.

| Route Source | Headers Applied | Purpose |
| :--- | :--- | :--- |
| `/(?!privacy-policy\|terms\|about).*` | `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff` | Protects the main application from embedding and MIME sniffing. [next.config.ts:110-125]() |
| `/(privacy-policy\|terms\|about)` | `X-Content-Type-Options: nosniff` | Allows framing for these specific routes while maintaining content security. [next.config.ts:128-139]() |

### Redirects
Vanity URLs and integration links are managed as permanent redirects (308):
*   `/ph` → Product Hunt [next.config.ts:145-148]()
*   `/raycast` → Raycast Extension [next.config.ts:150-153]()
*   `/blog` → External Blog [next.config.ts:160-163]()

Sources: [next.config.ts:106-170]()

## Global Styling & Fonts

The build setup integrates Tailwind CSS (v4/alpha) and a multi-theme system defined in `app/globals.css`.

### Typography
Scira uses `next/font/google` and `geist/font` for optimized font loading, defining CSS variables in the root layout:
*   **Sans:** `Geist` and `Be Vietnam Pro` [app/layout.tsx:105-127]()
*   **Serif:** `Instrument Serif` [app/layout.tsx:129-136]()
*   **Pixel:** `GeistPixelSquare` and `GeistPixelGrid` [app/layout.tsx:7-7]()

### Theme Variants
The styling system supports multiple "flavors" of UI through custom variants:
*   `dark`, `light`, `colourful` [app/globals.css:5-7]()
*   `claudedark`, `claudelight` (inspired by Anthropic's Claude) [app/globals.css:9-10]()
*   `t3chat` [app/globals.css:8-8]()

Sources: [app/layout.tsx:1-148](), [app/globals.css:1-11]()

---

# Page: Root Layout & Global Styling

# Root Layout & Global Styling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/globals.css](app/globals.css)
- [app/layout.tsx](app/layout.tsx)
- [app/providers.tsx](app/providers.tsx)
- [components/user-cache-status.tsx](components/user-cache-status.tsx)
- [contexts/user-context.tsx](contexts/user-context.tsx)
- [hooks/use-cached-user-data.tsx](hooks/use-cached-user-data.tsx)
- [next.config.ts](next.config.ts)

</details>



This document covers the root layout component and global styling architecture for Scira. It explains the structure of [app/layout.tsx](), the global CSS system in [app/globals.css](), font configuration, multi-theme implementation, and the provider hierarchy that wraps the entire application.

---

## Overview

The root layout establishes the foundation for the entire application, including:

- React component hierarchy and provider wrappers.
- Multi-theme system with 8+ specialized themes (Light, Dark, Colourful, T3Chat, etc.).
- Font loading strategy for custom typefaces and pixel fonts.
- Global CSS variables and Tailwind CSS v4 integration.
- Metadata and mobile viewport optimizations.
- User data caching and context providers.

**Sources:** [app/layout.tsx:1-163](), [app/providers.tsx:1-46]()

---

## Root Layout Component Structure

The `RootLayout` component in [app/layout.tsx]() serves as the top-level wrapper for all pages. It implements the required `<html>` and `<body>` structure with hydration suppression to prevent mismatch errors during SSR.

### Provider Hierarchy

The application uses a deeply nested provider structure to manage state, themes, and data fetching.

Title: Scira Root Provider Hierarchy
```mermaid
graph TD
    RootLayout["RootLayout (app/layout.tsx)"]
    NuqsAdapter["NuqsAdapter (URL State)"]
    Providers["Providers (app/providers.tsx)"]
    QueryClientProvider["QueryClientProvider (React Query)"]
    UserProvider["UserProvider (Auth/User Data)"]
    DataStreamProvider["DataStreamProvider (AI Streams)"]
    ThemeProvider["ThemeProvider (next-themes)"]
    SidebarProvider["SidebarProvider (UI Layout)"]
    Toaster["Toaster (Notifications)"]
    HapticsProvider["HapticsProvider (Mobile Feedback)"]
    NewChatHotkey["NewChatHotkey (Keyboard Shortcuts)"]
    Children["{children} (Page Content)"]
    ClientAnalytics["ClientAnalytics (Post-Body)"]

    RootLayout --> NuqsAdapter
    NuqsAdapter --> Providers
    Providers --> QueryClientProvider
    QueryClientProvider --> UserProvider
    UserProvider --> DataStreamProvider
    DataStreamProvider --> ThemeProvider
    ThemeProvider --> SidebarProvider
    SidebarProvider --> Toaster
    SidebarProvider --> HapticsProvider
    SidebarProvider --> NewChatHotkey
    SidebarProvider --> Children
    RootLayout --> ClientAnalytics
```

**Sources:** [app/layout.tsx:143-162](), [app/providers.tsx:28-46]()

---

## Multi-Theme Design System

Scira extends the standard light/dark mode into a multi-theme system using `next-themes`.

### Available Themes
The `ThemeProvider` supports the following theme identifiers:
- `light`, `dark` (Standard)
- `colourful` (Vibrant accents)
- `t3chat` (T3 Stack inspired)
- `claudedark`, `claudelight` (Anthropic Claude inspired)
- `neutraldark`, `neutrallight` (Minimalist)

**Sources:** [app/providers.tsx:33-39]()

### Theme Implementation in CSS
Themes are applied via CSS classes and custom variants in Tailwind.

```css
@custom-variant dark (&:is(.dark *));
@custom-variant light (&:is(.light *));
@custom-variant colourful (&:is(.colourful *));
@custom-variant t3chat (&:is(.t3chat *));
@custom-variant claudedark (&:is(.claudedark *));
@custom-variant claudelight (&:is(.claudelight *));
```

**Sources:** [app/globals.css:5-10]()

---

## Font Configuration

Scira utilizes a mix of standard sans-serifs, serifs, and specialized pixel fonts for technical UI elements.

| Font Variable | Font Family | Source | Purpose |
|---------------|-------------|--------|---------|
| `--font-sans` | Geist | Google Fonts | Primary UI text |
| `--font-be-vietnam-pro` | Be Vietnam Pro | Google Fonts | Secondary UI / Headings |
| `--font-baumans` | Baumans | Google Fonts | Specialized Branding |
| `--font-instrument-serif` | Instrument Serif | Google Fonts | Editorial / Serif elements |
| `--font-pixel-square` | Geist Pixel Square | Geist | Technical / Terminal UI |
| `--font-pixel-grid` | Geist Pixel Grid | Geist | Technical / Terminal UI |

**Sources:** [app/layout.tsx:105-146]()

---

## User Data & Cache Management

The `UserProvider` wraps the application to provide unified access to user status, subscriptions, and rate limits.

### Data Flow & Caching Strategy
The system uses a tiered approach to user data:
1. **Fresh Data**: Fetched via `useUserData` (React Query).
2. **Persistent Cache**: Stored in `localStorage` via `useLocalStorage` under the key `scira-user-data`.
3. **Optimistic UI**: The `useCachedUserData` hook returns cached data immediately while fresh data fetches in the background.

Title: User Data Cache Flow
```mermaid
graph LR
    subgraph "Storage"
        LS[("localStorage: 'scira-user-data'")]
    end

    subgraph "Hooks (Code Entity Space)"
        UCUD["useCachedUserData (hooks/use-cached-user-data.tsx)"]
        UUD["useUserData (hooks/use-user-data.tsx)"]
        ULS["useLocalStorage (hooks/use-local-storage.tsx)"]
    end

    subgraph "Context"
        UP["UserProvider (contexts/user-context.tsx)"]
    end

    UUD -- "Fresh API Data" --> UCUD
    LS -- "Initial Load" --> ULS
    ULS -- "Cached State" --> UCUD
    UCUD -- "ComprehensiveUserData" --> UP
    UP -- "useUser()" --> Components["UI Components"]
```

**Sources:** [hooks/use-cached-user-data.tsx:10-55](), [contexts/user-context.tsx:60-64](), [components/user-cache-status.tsx:15-33]()

---

## Global CSS & Utilities

The [app/globals.css]() file manages complex styling requirements, including Markdown rendering and third-party overrides.

### Key Utilities
- **Line Clamp**: Custom `-webkit-line-clamp` utilities for text truncation. [app/globals.css:17-22]()
- **Shimmer Effect**: Used for Pro badges and loading states. [app/globals.css:57-80]()
- **Reveal Line**: A `scaleX` animation used for UI transitions. [app/globals.css:38-54]()

### Markdown Styling
The `.markdown-body` class provides extensive overrides for rendered AI responses:
- **KaTeX**: Specialized sizing and overflow handling for mathematical formulas. [app/globals.css:111-136]()
- **List Styling**: Custom counters for ordered lists and marker colors for unordered lists. [app/globals.css:139-163]()
- **Typography**: Optimized line-height and letter-spacing for headings (H1-H6). [app/globals.css:205-222]()

### Third-Party Overrides
- **Leaflet**: Custom CSS for map controls to support glassmorphism and theme switching. [app/globals.css:562-588]()
- **React-Tweet**: Overrides for embedded tweets to match the app's card and border styles. [app/globals.css:247-294]()

**Sources:** [app/globals.css:17-588]()

---

## Metadata & SEO

Metadata is centrally managed in the root layout to ensure consistent SEO and social sharing previews.

### Metadata Base
- **URL**: `https://scira.ai`
- **Title Template**: `%s | Scira AI`
- **Robots**: `index: true, follow: true`

### Viewport & Mobile Optimization
The viewport configuration is locked to prevent accidental zooming on mobile devices and ensures the app fits the "safe area" of notched screens.

```typescript
export const viewport: Viewport = {
  width: 'device-width',
  initialScale: 1,
  minimumScale: 1,
  maximumScale: 1,
  userScalable: false,
  viewportFit: 'cover',
  themeColor: [
    { media: '(prefers-color-scheme: light)', color: '#F9F9F9' },
    { media: '(prefers-color-scheme: dark)', color: '#111111' },
  ],
};
```

**Sources:** [app/layout.tsx:17-103]()

---

# Page: Application Architecture

# Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [ai/providers.ts](ai/providers.ts)
- [env/client.ts](env/client.ts)
- [env/server.ts](env/server.ts)
- [lib/constants.ts](lib/constants.ts)
- [lib/tools/index.ts](lib/tools/index.ts)
- [lib/tools/supermemory.ts](lib/tools/supermemory.ts)
- [lib/tools/web-search.ts](lib/tools/web-search.ts)
- [lib/utils.ts](lib/utils.ts)

</details>



## Purpose and Scope

This document explains the overall system architecture of Scira, focusing on how the AI model routing, tool ecosystem, and search mode configurations integrate to form an agentic research platform. Scira is built on a modular architecture that separates the user's intent (Search Modes) from the execution capabilities (Tools) and the intelligence layer (AI Models).

For detailed implementation of specific subsystems, see the following child pages:
- [Search Modes & Core Concepts](#3.1) — Details on the 17+ search modes and the `SearchGroupId` system.
- [AI Model Provider System](#3.2) — Documentation on the custom Scira provider and the 180+ supported models.
- [Tool System & Capabilities](#3.3) — Technical breakdown of the 28+ AI tools and their execution lifecycle.

## High-Level System Overview

Scira's architecture follows a request-response flow where a user query is routed through a configuration layer before reaching the AI SDK for execution. The core logic resides in `lib/search` and `app/actions.ts`, orchestrating the relationship between search groups, tools, and models.

```mermaid
graph TD
    subgraph "Frontend (Next.js Client)"
        UI["ChatInterface & Form"]
        Selector["ModelSwitcher & GroupToggle"]
    end

    subgraph "API Layer (Next.js Routes)"
        SearchAPI["/api/search"]
        Actions["Server Actions (app/actions.ts)"]
    end

    subgraph "Configuration & Logic"
        Groups["Search Groups (lib/utils.ts)"]
        ToolLoader["Tool Loader (lib/search/tool-loader.ts)"]
        ModelRouter["Scira Provider (ai/providers.ts)"]
    end

    subgraph "External Services"
        LLMs["AI Models (xAI, OpenAI, etc.)"]
        Tools["Search APIs (Exa, Tavily, etc.)"]
        DB["Database (Drizzle/Postgres)"]
    end

    UI --> SearchAPI
    Selector --> SearchAPI
    SearchAPI --> Actions
    Actions --> Groups
    Actions --> ToolLoader
    Actions --> ModelRouter
    ModelRouter --> LLMs
    ToolLoader --> Tools
    Actions --> DB
```

**Sources:** [app/actions.ts:1-50](), [lib/utils.ts:41-59](), [ai/providers.ts:87-113]()

## AI Model Routing System

Scira utilizes a custom provider named `scira` defined in `ai/providers.ts`. This system abstracts over 10+ underlying providers (OpenAI, xAI, Anthropic, Google, etc.) and provides specialized routing for different tasks.

### Key Components:
- **Custom Provider**: The `scira` object uses `customProvider` from the Vercel AI SDK to map internal model IDs (e.g., `scira-default`) to specific upstream models [ai/providers.ts:87-91]().
- **Reasoning Middleware**: Uses `extractReasoningMiddleware` to handle models that output "thinking" tokens inside `<think>` tags [ai/providers.ts:36-43]().
- **Retry Logic**: Implements `createRetryable` to provide automatic fallbacks between different providers or regions for high-availability models [ai/providers.ts:94-111]().

**Sources:** [ai/providers.ts:87-205](), [ai/providers.ts:36-43]()

## Search Mode Configuration

The system is organized into **Search Groups** (defined by `SearchGroupId`). These groups act as the primary architectural boundary, determining which tools are active and what system instructions are sent to the AI.

| Group Component | Purpose | Location |
|-----------------|---------|----------|
| `SearchGroupId` | Union type defining valid modes (web, x, extreme, etc.) | [lib/utils.ts:41-59]() |
| `getSearchGroups` | Returns UI metadata (names, icons, descriptions) | [lib/utils.ts:77-216]() |
| `groupTools` | Maps Group IDs to specific tool identifiers | [app/actions.ts:217-248]() |
| `groupInstructions` | Maps Group IDs to specialized system prompts | [app/actions.ts:250-1097]() |

For details, see [Search Modes & Core Concepts](#3.1).

## Tool Ecosystem

Scira features 28+ specialized tools that the AI can invoke. These are centrally managed and lazily loaded to optimize performance.

### Tool Categories:
- **Search & Retrieval**: `webSearchTool`, `academicSearchTool`, `xSearchTool` [lib/tools/index.ts:3-9]().
- **Productivity**: `codeInterpreterTool`, `textTranslateTool`, `fileQuerySearchTool` [lib/tools/index.ts:4-26]().
- **Financial/Data**: `stockChartTool`, `coinDataTool`, `predictionSearchTool` [lib/tools/index.ts:1-28]().
- **Personal/Pro**: `createMemoryTools`, `createConnectorsSearchTool` [lib/tools/index.ts:23-24]().

The `loadConfiguredTools` factory (detailed in [Tool System & Capabilities](#3.3)) dynamically instantiates these tools based on the active `SearchGroupId`.

**Sources:** [lib/tools/index.ts:1-30](), [app/actions.ts:217-248]()

## Search Server Helpers (`lib/search`)

The `lib/search` directory contains critical infrastructure for orchestrating complex research tasks:

1.  **Tool Loading**: Logic for dynamically importing and configuring tools based on environment variables and user permissions.
2.  **Stream Processing**: Utilities for handling the AI SDK's `streamText` output, including custom data stream events like `data-query_completion` [lib/tools/web-search.ts:136-147]().
3.  **Search Strategy Pattern**: Implements different strategies (e.g., `ParallelSearchStrategy`) for executing web searches across multiple providers [lib/tools/web-search.ts:114-118]().

```mermaid
classDiagram
    class SearchStrategy {
        <<interface>>
        +search(queries, options)
    }
    class ParallelSearchStrategy {
        +search()
    }
    class ExaSearchStrategy {
        +search()
    }
    SearchStrategy <|-- ParallelSearchStrategy
    SearchStrategy <|-- ExaSearchStrategy
    
    class WebSearchTool {
        +execute()
    }
    WebSearchTool --> SearchStrategy : uses
```

**Sources:** [lib/tools/web-search.ts:91-118](), [lib/tools/web-search.ts:13-28]()

## Integration with Database and Persistence

Scira uses **Drizzle ORM** for persistence, primarily tracking chat history, user preferences, and tool usage limits.
- **Usage Limits**: Constants in `lib/constants.ts` define daily search caps for free users [lib/constants.ts:1-5]().
- **Memory**: Pro users can persist information via `createMemoryTools`, which interacts with the Supermemory API [lib/tools/supermemory.ts:5-9]().

**Sources:** [lib/constants.ts:1-13](), [lib/tools/supermemory.ts:1-9]()

---

# Page: Search Modes & Core Concepts

# Search Modes & Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [env/client.ts](env/client.ts)
- [env/server.ts](env/server.ts)
- [lib/constants.ts](lib/constants.ts)
- [lib/tools/index.ts](lib/tools/index.ts)
- [lib/tools/supermemory.ts](lib/tools/supermemory.ts)
- [lib/types.ts](lib/types.ts)
- [lib/utils.ts](lib/utils.ts)

</details>



## Purpose and Scope

This document explains Scira's search mode system, which provides specialized AI behaviors and tool configurations for different types of research tasks. Each search mode (identified by a `SearchGroupId`) determines which tools are available, how the AI model behaves, and what kind of information it retrieves. Scira currently supports over 17 distinct search modes, ranging from general web search to specialized financial, academic, and personal memory modes.

For information about the AI model provider system and model selection, see [AI Model Provider System](#3.2). For details about individual tool implementations, see [Tool System & Capabilities](#3.3).

---

## Core Architecture

Scira's search mode system consists of four interconnected components that work together to provide specialized research capabilities.

### Search Mode Flow

```mermaid
graph TB
    UserInput["User Query + Mode Selection"]
    SearchGroupId["SearchGroupId<br/>(web/x/academic/etc)"]
    GroupConfig["Search Group Configuration<br/>getSearchGroups()"]
    ToolMapping["Tool Mapping<br/>groupTools object"]
    SystemPrompt["System Prompt<br/>groupInstructions object"]
    AIExecution["AI Model Execution<br/>streamText()"]
    ToolExecution["Tool Execution Layer"]
    
    UserInput --> SearchGroupId
    SearchGroupId --> GroupConfig
    SearchGroupId --> ToolMapping
    SearchGroupId --> SystemPrompt
    
    GroupConfig --> |"name, description, icon, auth requirements"| AIExecution
    ToolMapping --> |"Available tool list"| AIExecution
    SystemPrompt --> |"Behavior instructions"| AIExecution
    
    AIExecution --> ToolExecution
```

**Sources:** [lib/utils.ts:41-59](), [lib/utils.ts:77-216](), [app/actions.ts:304-335](), [app/actions.ts:429-1178]()

---

## SearchGroupId Type System

The `SearchGroupId` type is the foundational identifier for all search modes in Scira. It is a TypeScript union type that defines the valid mode values.

```mermaid
graph LR
    SearchGroupId["SearchGroupId<br/>Union Type"]
    
    SearchGroupId --> web["'web'"]
    SearchGroupId --> x["'x'"]
    SearchGroupId --> academic["'academic'"]
    SearchGroupId --> youtube["'youtube'"]
    SearchGroupId --> reddit["'reddit'"]
    SearchGroupId --> stocks["'stocks'"]
    SearchGroupId --> chat["'chat'"]
    SearchGroupId --> extreme["'extreme'"]
    SearchGroupId --> memory["'memory'"]
    SearchGroupId --> crypto["'crypto'"]
    SearchGroupId --> code["'code'"]
    SearchGroupId --> connectors["'connectors'"]
    SearchGroupId --> mcp["'mcp'"]
    SearchGroupId --> multiagent["'multi-agent'"]
    SearchGroupId --> prediction["'prediction'"]
    SearchGroupId --> canvas["'canvas'"]
```

### Type Definition

The `SearchGroupId` type is defined in `lib/utils.ts` as a TypeScript string literal union:

```typescript
export type SearchGroupId =
  | 'web' | 'x' | 'academic' | 'youtube' | 'spotify' | 'reddit'
  | 'github' | 'stocks' | 'chat' | 'extreme' | 'memory' | 'crypto'
  | 'code' | 'connectors' | 'mcp' | 'multi-agent' | 'prediction' | 'canvas';
```

**Sources:** [lib/utils.ts:41-59]()

---

## Search Group Configuration

Each search mode has a corresponding configuration object that defines its user-facing properties and requirements. These are generated by the `getSearchGroups` function.

### Configuration Properties

| Property | Type | Purpose | Example |
|----------|------|---------|---------|
| `id` | `SearchGroupId` | Unique identifier for the mode | `'web'` |
| `name` | `string` | Display name in UI | `'Web'` |
| `description` | `string` | User-facing explanation | `'Search across the entire internet'` |
| `icon` | React Component | Icon from HugeIcons library | `GlobalSearchIcon` |
| `show` | `boolean` | Whether to display in UI | `true` |
| `requireAuth` | `boolean?` | Requires authenticated user | `true` for extreme/memory |
| `requirePro` | `boolean?` | Requires Pro subscription | `true` for connectors/canvas |

### Dynamic Descriptions

The web search mode supports dynamic descriptions based on the selected search provider (Exa, Parallel, Firecrawl):

```typescript
export function getWebSearchDescription(provider: SearchProvider = 'exa'): string {
  const providerName = searchProviderInfo[provider];
  return `Search across the entire internet powered by ${providerName}`;
}
```

**Sources:** [lib/utils.ts:71-74](), [lib/utils.ts:77-216]()

---

## Tool Mapping Architecture

Each search mode has a predefined set of tools available for the AI to use. This mapping is defined in the `groupTools` object within `app/actions.ts`.

```mermaid
graph TB
    subgraph "groupTools Object in app/actions.ts"
        direction TB
        web_tools["web: Array"]
        academic_tools["academic: Array"]
        code_tools["code: Array"]
        extreme_tools["extreme: Array"]
        canvas_tools["canvas: Array"]
    end
    
    web_tools --> |"Tools"| web_list["web_search, greeting, code_interpreter, get_weather_data, retrieve, text_translate, nearby_places_search, track_flight, movie_or_tv_search, trending_movies, find_place_on_map, trending_tv, datetime"]
    
    academic_tools --> |"Tools"| academic_list["academic_search, code_interpreter, datetime"]
    
    code_tools --> |"Tools"| code_list["code_context"]
    
    extreme_tools --> |"Tools"| extreme_list["extreme_search"]
    
    canvas_tools --> |"Tools"| canvas_list["createBuildTools (Dynamic)"]
```

### Tool Mapping Summary

| Mode | Primary Tools | Secondary Tools |
|------|---------------|-----------------|
| **web** | `web_search`, `retrieve` | `code_interpreter`, `get_weather_data`, `text_translate`, location tools |
| **academic** | `academic_search` | `code_interpreter`, `datetime` |
| **extreme** | `extreme_search` | None (Deep research agent) |
| **canvas** | `createBuildTools` | Dashboard and visualization tools |
| **memory** | `search_memories`, `add_memory` | `datetime` |
| **connectors** | `connectors_search` | `datetime` |

**Sources:** [app/actions.ts:307-335](), [lib/types.ts:205-230]()

---

## System Prompt Configuration

Each search mode has a tailored system prompt (stored in `groupInstructions`) that defines the AI's behavior, personality, and operational guidelines.

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| **Identity** | Defines AI's role | "Scira AI Search Engine" (web) vs "Academic research assistant" (academic) |
| **Date Context** | Provides current date | Dynamic injection: `${new Date().toLocaleDateString()}` |
| **Tool Guidelines** | Tool execution rules | Web: 12 tools, Academic: 3 tools |
| **Citation Rules** | Citation format | Academic: `[Author (Year)](URL)`, Web: `[text](URL)` |

**Sources:** [app/actions.ts:429-1178]()

---

## Complete Search Mode Catalog

### 1. Web Search Mode (`'web'`)
**Purpose:** General-purpose internet search.
- **Tools:** `web_search`, `retrieve`, `code_interpreter`, etc.
- **Rules:** Immediate tool execution, mandatory citations for factual claims, minimum 3+ citations per section.
- **Sources:** [lib/utils.ts:79-85](), [app/actions.ts:430-794]()

### 2. Chat Mode (`'chat'`)
**Purpose:** Direct conversation without search tools.
- **Tools:** None.
- **Sources:** [lib/utils.ts:87-92](), [app/actions.ts:329]()

### 3. Extreme Mode (`'extreme'`)
**Purpose:** Deep research with multi-step planning and Daytona code execution.
- **Tools:** `extreme_search`.
- **Requirements:** Authentication required.
- **Sources:** [lib/utils.ts:149-155](), [app/actions.ts:330]()

### 4. Academic Mode (`'academic'`)
**Purpose:** Scholarly paper search and analysis.
- **Tools:** `academic_search`, `code_interpreter`.
- **Rules:** Academic prose style (no lists), scholarly citation format: `[Author et al. (Year) Title](URL)`.
- **Sources:** [lib/utils.ts:142-147](), [app/actions.ts:1180-1350]()

### 5. Canvas Mode (`'canvas'`)
**Purpose:** Research and generate interactive dashboards and visual reports.
- **Tools:** `createBuildTools`.
- **Requirements:** Authentication and Pro subscription required.
- **Sources:** [lib/utils.ts:207-214]()

### 6. X Search Mode (`'x'`)
**Purpose:** Real-time search of X (Twitter) posts and trends.
- **Tools:** `x_search`.
- **Sources:** [lib/utils.ts:94-99](), [app/actions.ts:874-979]()

### 7. Memory Mode (`'memory'`)
**Purpose:** Personal memory companion using Supermemory.
- **Tools:** `search_memories`, `add_memory`.
- **Requirements:** Authentication required.
- **Sources:** [lib/utils.ts:157-163](), [lib/tools/supermemory.ts:5-9]()

---

## Implementation Patterns: Tool Loader

Scira uses a dynamic import pattern for tool loading to optimize performance and handle mode-specific requirements. The `loadConfiguredTools` factory (in `lib/search/tool-loader.ts`) orchestrates this based on the `SearchGroupId`.

```mermaid
graph LR
    SearchAPI["/api/search"]
    ToolLoader["loadConfiguredTools()"]
    GroupConfig["SearchGroupId Configuration"]
    
    SearchAPI --> ToolLoader
    ToolLoader --> GroupConfig
    
    GroupConfig --> WebTools["webSearchTool"]
    GroupConfig --> ExtremeTools["extremeSearchTool"]
    GroupConfig --> BuildTools["createBuildTools"]
    GroupConfig --> MemoryTools["createMemoryTools"]
```

**Sources:** [lib/types.ts:1-37](), [lib/tools/index.ts:1-29]()

---

## Access Control and Limits

Scira enforces limits on specific modes, particularly for free users.

- **Daily Search Limit:** 3 searches for free users.
- **Extreme Search Limit:** 1 search for free users.
- **Pro Gating:** Modes like `connectors`, `mcp`, and `canvas` require a Pro subscription.

**Sources:** [lib/constants.ts:2-5](), [lib/utils.ts:113-114](), [lib/utils.ts:122-123](), [lib/utils.ts:212-213]()

---

# Page: AI Model Provider System

# AI Model Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai/models.ts](ai/models.ts)
- [ai/providers.ts](ai/providers.ts)
- [app/apps/page.tsx](app/apps/page.tsx)
- [components/build-search.tsx](components/build-search.tsx)
- [lib/tools/web-search.ts](lib/tools/web-search.ts)

</details>



## Purpose and Scope

This document describes the AI Model Provider System, which is the unified abstraction layer that manages access to 180+ language models from 10+ AI providers. The system provides a single `scira` custom provider that handles model routing, access control, regional restrictions, and capability management. This page focuses on the provider configuration, model definitions, and the middleware system.

For information about how AI models are integrated with tool execution during chat interactions, see [Tool System & Capabilities](3.3). For information about the API routes that invoke these providers, see [Search API & Stream Processing](5.1).

---

## Provider Architecture Overview

The AI Model Provider System is built on top of Vercel's AI SDK and provides a unified interface to multiple AI providers through the `scira` custom provider. The system routes model requests to the appropriate underlying provider based on the model identifier prefix.

```mermaid
graph TB
    subgraph "Client Layer"
        ModelSelector["Model Selection<br/>(scira-grok-4, scira-gpt-5.4, etc.)"]
    end
    
    subgraph "Scira Custom Provider"
        SciraProvider["scira.languageModel()"]
        ModelRegistry["Model Registry<br/>(180+ models)"]
        AccessControl["Access Control Logic"]
    end
    
    subgraph "Provider Integration Layer"
        Gateway["AI SDK Gateway<br/>gateway()"]
        DirectProviders["Direct Providers"]
        OpenAICompat["OpenAI-Compatible Bridges"]
        Middleware["Reasoning Middleware<br/>extractReasoningMiddleware"]
    end
    
    subgraph "AI Provider APIs"
        XAI["xAI/Grok<br/>grok-4, grok-3, etc."]
        OpenAI["OpenAI<br/>gpt-5.4, gpt-4.1, etc."]
        Anthropic["Anthropic<br/>claude-3-7-sonnet, etc."]
        Google["Google<br/>gemini-3.1, gemini-2.5, etc."]
        Groq["Groq<br/>llama-3.3, qwen, etc."]
        Mistral["Mistral<br/>mistral-large, etc."]
        HuggingFace["Hugging Face<br/>qwen-4b, etc."]
        WorkersAI["Cloudflare Workers AI"]
        Sarvam["Sarvam AI"]
        Others["Cohere, Baseten, Novita, etc."]
    end
    
    ModelSelector --> SciraProvider
    SciraProvider --> ModelRegistry
    SciraProvider --> AccessControl
    
    SciraProvider --> Gateway
    SciraProvider --> DirectProviders
    SciraProvider --> OpenAICompat
    SciraProvider --> Middleware
    
    Gateway --> OpenAI
    Gateway --> Google
    Gateway --> Anthropic
    
    DirectProviders --> XAI
    DirectProviders --> Groq
    DirectProviders --> Mistral
    DirectProviders --> WorkersAI
    
    OpenAICompat --> HuggingFace
    OpenAICompat --> Sarvam
    OpenAICompat --> Novita
    OpenAICompat --> Baseten
    
    Middleware --> DirectProviders
    Middleware --> OpenAICompat
```

**Provider Routing Architecture**

Sources: [ai/providers.ts:1-241]()

---

## The `scira` Custom Provider

The `scira` custom provider is created using the `customProvider` function. It encapsulates all model definitions and provides a unified interface for model access.

```mermaid
graph LR
    subgraph "Custom Provider Definition"
        CustomProvider["customProvider()"]
        LanguageModels["languageModels: {}<br/>180+ entries"]
    end
    
    subgraph "Model Mapping Examples"
        DefaultModel["scira-default → xai('grok-4-1-fast-non-reasoning')"]
        GPTModel["scira-gpt-5.4 → openai('gpt-5.4')"]
        ClaudeModel["scira-anthropic → anthropic('claude-3-7-sonnet')"]
        GrokThink["scira-grok-4-fast-think → xai('grok-4-fast-reasoning')"]
        HFModel["scira-qwen-4b → huggingface.chatModel('Qwen/...')"]
        SarvamModel["scira-sarvam-105b → sarvam.chatModel('sarvam-105b')"]
    end
    
    CustomProvider --> LanguageModels
    LanguageModels --> DefaultModel
    LanguageModels --> GPTModel
    LanguageModels --> ClaudeModel
    LanguageModels --> GrokThink
    LanguageModels --> HFModel
    LanguageModels --> SarvamModel
```

**Custom Provider Model Mapping**

The provider is defined in [ai/providers.ts:87-241](). It maps user-facing model identifiers (prefixed with `scira-`) to underlying provider instances.

### Provider Integration Methods

The system uses several integration methods to connect to diverse backends:

1. **Direct SDKs**: Official AI SDK support for primary providers.
   - **xAI**: [ai/providers.ts:7]()
   - **Groq**: [ai/providers.ts:8]()
   - **Google**: [ai/providers.ts:10]()
   - **Anthropic**: [ai/providers.ts:12]()
   - **Mistral**: [ai/providers.ts:9]()

2. **OpenAI-Compatible Bridges**: Used for providers following the OpenAI API specification.
   - **Hugging Face**: [ai/providers.ts:45-49]()
   - **Sarvam AI**: [ai/providers.ts:24-28]()
   - **Novita AI**: [ai/providers.ts:51-55]()
   - **BytePlus (Ark)**: [ai/providers.ts:18-22]()

3. **Specialized Providers**:
   - **Cloudflare Workers AI**: [ai/providers.ts:57-60]()
   - **OpenRouter**: [ai/providers.ts:62-69]()
   - **WebSocket Fetch (OpenAI)**: Uses `createWebSocketFetch` for high-performance streaming [ai/providers.ts:77-85]().

4. **Reliability Wrappers**:
   - **createRetryable**: Used to provide fallback models if the primary model fails [ai/providers.ts:94-97]().
   - **gateway**: Used for load balancing or regional routing [ai/providers.ts:112]().

Sources: [ai/providers.ts:1-85](), [ai/providers.ts:87-241]()

---

## Model Configuration System

The configuration is split into metadata (used for UI and access control) and the actual implementation (the `scira` provider).

### Model Metadata Interface

The `Model` interface defines capabilities, access requirements, and operational parameters.

| Field | Type | Purpose |
|-------|------|---------|
| `value` | `string` | The unique identifier used in the codebase (e.g., `scira-auto`) |
| `label` | `string` | Display name in the UI |
| `vision` | `boolean` | Indicates support for image/visual inputs |
| `reasoning` | `boolean` | Indicates chain-of-thought/reasoning capabilities |
| `pro` | `boolean` | Requires a Pro subscription to access |
| `max` | `boolean` | Requires a Max plan (superset of Pro) |
| `requiresAuth` | `boolean` | Cannot be used by anonymous users |
| `maxOutputTokens` | `number` | The token limit for the model's response |

Sources: [ai/models.ts:69-88]()

### Provider Registry

The `PROVIDERS` object categorizes models for the UI selection components.

```typescript
export const PROVIDERS: Record<ModelProvider, ProviderInfo> = {
  scira: { id: 'scira', name: 'Scira', icon: 'scira' },
  xai: { id: 'xai', name: 'xAI', icon: 'xai', hasNew: true },
  openai: { id: 'openai', name: 'OpenAI', icon: 'openai', hasNew: true },
  // ... 10+ others
};
```

Sources: [ai/models.ts:44-67]()

---

## Access Control & Regional Logic

Access control is determined by the properties defined in the `models` array.

### Subscription Gating
Models are gated based on the user's tier. For example, `scira-grok-3` is a Pro model [ai/models.ts:124-137](), while `scira-default` (Grok 4.1 Fast) is available in the Free category [ai/models.ts:203-219]().

### Regional Restrictions
The system implements geographic restrictions for specific providers (like OpenAI and Anthropic) in certain regions (e.g., CN, KP, RU). This logic is typically handled in the API routes or middleware by checking the `countryCode` against restricted lists.

---

## Reasoning Middleware

Scira uses `extractReasoningMiddleware` to handle models that output chain-of-thought reasoning within specific tags.

```mermaid
graph LR
    Input["Model Stream Output"]
    
    subgraph "Middleware Processing"
        Extract["extractReasoningMiddleware"]
        TagCheck{"Contains <think>?"}
        ReasoningPart["Reasoning Content"]
        ResponsePart["Final Answer"]
    end
    
    Input --> Extract
    Extract --> TagCheck
    TagCheck -->|Yes| ReasoningPart
    TagCheck -->|Yes| ResponsePart
```

### Middleware Configurations
Two variants of the middleware are used:
1. **Standard**: Extracts content within `<think>` tags [ai/providers.ts:36-38]().
2. **StartWithReasoning**: Used for models that are expected to begin their response with reasoning immediately [ai/providers.ts:40-43]().

### Implementation Example
The `scira-qwen-4b-thinking` model uses `wrapLanguageModel` to apply the `middlewareWithStartWithReasoning`:

```typescript
'scira-qwen-4b-thinking': wrapLanguageModel({
  model: huggingface.chatModel('Qwen/Qwen3-4B-Thinking-2507:nscale'),
  middleware: [middlewareWithStartWithReasoning],
}),
```

Sources: [ai/providers.ts:36-43](), [ai/providers.ts:137-140]()

---

## Model Routing & Fallbacks

The system uses `createRetryable` to ensure high availability. If a primary provider (like a direct SDK) fails, it automatically attempts the request via a fallback provider (like a Gateway or a secondary API key).

### Retry Logic Example
The `scira-ext-6` model (Gemini 3.1 Pro) attempts a direct Google SDK call first, with a fallback to a gateway:

```typescript
'scira-ext-6': createRetryable({
  model: google('gemini-3.1-pro-preview'),
  retries: [gateway('google/gemini-3.1-pro-preview')],
}),
```

Sources: [ai/providers.ts:108-111]()

### OpenAI Redundancy
For OpenAI models, the system alternates between two different API keys/configurations (`openai` and `openai_2`) to handle rate limits or regional outages:

```typescript
'scira-gpt-5.4': createRetryable({
  model: openai('gpt-5.4'),
  retries: [openai_2('gpt-5.4')],
}),
```

Sources: [ai/providers.ts:169-172]()

---

## Summary of Providers

| Provider | Integration Type | Key Features |
|----------|------------------|--------------|
| **xAI** | Direct SDK | Primary provider for Grok models |
| **OpenAI** | WebSocket Fetch | High-speed streaming for GPT-4/5 |
| **Google** | Direct / Gateway | Gemini Pro and Flash models |
| **Anthropic** | Direct SDK | Claude 3.5/3.7 models |
| **Groq** | Direct SDK | Llama and Qwen models with low latency |
| **Hugging Face** | OpenAI-Compatible | Specialized open-source models (Qwen-4B) |
| **Workers AI** | Workers-AI Provider | Serverless inference for GLM models |
| **Sarvam** | OpenAI-Compatible | Specialized models for Indian languages |

Sources: [ai/providers.ts:1-241]()

---

# Page: Tool System & Capabilities

# Tool System & Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [env/client.ts](env/client.ts)
- [env/server.ts](env/server.ts)
- [lib/tools/code-interpreter.ts](lib/tools/code-interpreter.ts)
- [lib/tools/connectors-search.ts](lib/tools/connectors-search.ts)
- [lib/tools/crypto-tools.ts](lib/tools/crypto-tools.ts)
- [lib/tools/currency-converter.ts](lib/tools/currency-converter.ts)
- [lib/tools/greeting.ts](lib/tools/greeting.ts)
- [lib/tools/index.ts](lib/tools/index.ts)
- [lib/tools/map-tools.ts](lib/tools/map-tools.ts)
- [lib/tools/reddit-search.ts](lib/tools/reddit-search.ts)
- [lib/tools/stock-chart.ts](lib/tools/stock-chart.ts)
- [lib/tools/supermemory.ts](lib/tools/supermemory.ts)
- [lib/tools/x-search.ts](lib/tools/x-search.ts)
- [lib/utils.ts](lib/utils.ts)
- [sandbox.py](sandbox.py)

</details>



This document describes the tool execution system in Scira, which provides 28+ specialized AI tools organized across multiple functional categories. Tools extend the AI models' capabilities by enabling structured interactions with external services, data retrieval, computation, and content processing. This page covers tool architecture, execution lifecycle, provider strategies, and the `loadConfiguredTools` factory.

---

## Tool System Overview

Scira implements 28 tools that are dynamically activated based on the selected search mode. Tools are built using the Vercel AI SDK's `tool` function [lib/tools/index.ts:1-30]() and follow a standardized pattern:

| Component | Purpose |
|-----------|---------|
| **Description** | Natural language instructions for the AI model on when and how to use the tool |
| **Input Schema** | Zod validation schema defining required and optional parameters |
| **Execute Function** | Async function that performs the actual operation and returns results |
| **Streaming Support** | Optional integration with `UIMessageStreamWriter` for real-time progress updates |

Tools are grouped into six functional categories:

1. **Search & Retrieval**: Web, academic, social media, video, and repository search [lib/tools/index.ts:3-11]().
2. **Financial & Market Data**: Stocks, forex, crypto, prediction markets [lib/tools/index.ts:1-2, 16, 28]().
3. **Location & Travel**: Weather, maps, flight tracking [lib/tools/index.ts:12, 14, 15]().
4. **Media & Entertainment**: Movies, TV shows, trending content [lib/tools/index.ts:6-8]().
5. **Productivity & Utilities**: Code execution, translation, file query, memory [lib/tools/index.ts:4, 13, 23-26]().
6. **Specialized**: Extreme search with multi-step planning [lib/tools/index.ts:21]().

Sources: [README.md:80-118](), [lib/tools/index.ts:1-30](), [lib/utils.ts:41-59]()

---

## Tool Execution Architecture

The following diagram bridges the Natural Language space (AI intent) to the Code Entity space (specific tool implementations).

**Tool Execution Lifecycle**

```mermaid
graph TB
    UserQuery["User Query"]
    StreamText["streamText()<br/>(ai/core)"]
    
    subgraph "lib/search/tool-loader.ts"
        LoadTools["loadConfiguredTools()"]
        ToolRegistry["Tool Registry Map"]
    end
    
    subgraph "Tool Entities (lib/tools/*)"
        WebSearch["webSearchTool()"]
        XSearch["xSearchTool()"]
        CodeInterp["codeInterpreterTool()"]
        StockChart["stockChartTool()"]
    end
    
    subgraph "External SDKs / Clients"
        Exa["Exa SDK"]
        Daytona["Daytona SDK"]
        Valyu["Valyu-js"]
        Grok["xAI Grok API"]
    end
    
    UserQuery --> StreamText
    StreamText --> LoadTools
    LoadTools --> ToolRegistry
    
    ToolRegistry -- "calls" --> WebSearch
    ToolRegistry -- "calls" --> XSearch
    ToolRegistry -- "calls" --> CodeInterp
    ToolRegistry -- "calls" --> StockChart
    
    WebSearch --> Exa
    XSearch --> Grok
    CodeInterp --> Daytona
    StockChart --> Valyu
```

**Execution Flow**
1. **Selection**: The model determines which tools to call based on `description` strings.
2. **Validation**: Arguments generated by the model are validated against the `inputSchema` (Zod).
3. **Execution**: The `execute` function runs. Many tools utilize `better-all` for parallel sub-query execution [lib/tools/x-search.ts:7-8](), [lib/tools/reddit-search.ts:7-8]().
4. **Streaming**: Tools write to `dataStream` (if provided) to update the UI during long-running tasks like multi-query searches [lib/tools/x-search.ts:91-101]().

Sources: [lib/tools/x-search.ts:15-58](), [lib/tools/code-interpreter.ts:7-17](), [lib/tools/reddit-search.ts:61-75]()

---

## Search Tool Strategy Pattern

The web search tool implements a Strategy pattern to support multiple search providers (Exa, Parallel, Tavily, Firecrawl) interchangeably.

```mermaid
graph TB
    subgraph "lib/tools/web-search.ts"
        WebTool["webSearchTool()"]
        StrategyFactory["createSearchStrategy()"]
        
        ExaStrat["ExaSearchStrategy"]
        ParaStrat["ParallelSearchStrategy"]
        TavStrat["TavilySearchStrategy"]
        FireStrat["FirecrawlSearchStrategy"]
    end
    
    subgraph "Environment Configuration"
        ServerEnv["serverEnv<br/>(env/server.ts)"]
    end

    WebTool --> StrategyFactory
    StrategyFactory --> ExaStrat
    StrategyFactory --> ParaStrat
    StrategyFactory --> TavStrat
    StrategyFactory --> FireStrat
    
    ExaStrat -- "uses" --> ServerEnv
    ParaStrat -- "uses" --> ServerEnv
```

**Provider Implementations**
Scira selects the provider based on the `searchProvider` preference. Each strategy handles deduplication and content cleaning specifically for its source.

Sources: [lib/utils.ts:62-74](), [env/server.ts:26-33](), [lib/tools/web-search.ts:1-730]()

---

## Key Tool Capabilities

### X (Twitter) Search
The `xSearchTool` uses the xAI Grok API to search posts from the last 15 days [lib/tools/x-search.ts:18-35](). It supports including/excluding specific handles and automatically extracts tweet IDs to fetch full thread data via `getTweet` [lib/tools/x-search.ts:77-79, 162]().

### Reddit Search
The `redditSearchTool` utilizes the `parallel-web` SDK [lib/tools/reddit-search.ts:6, 89](). It maps user-friendly time ranges (day, week, month, year) to `after_date` parameters for the Parallel API [lib/tools/reddit-search.ts:23-38]().

### Financial Data (Stocks & Crypto)
- **Stocks**: The `stockChartTool` aggregates OHLC data, earnings estimates, and balance sheet items using the Valyu API [lib/tools/stock-chart.ts:3, 53-100]().
- **Crypto**: `coinDataTool` and `coinOhlcTool` interface with CoinGecko to provide real-time market metrics and candlestick charts [lib/tools/crypto-tools.ts:1-50]().

### Code Interpreter
The `codeInterpreterTool` provides a sandboxed Python environment via the **Daytona SDK** [lib/tools/code-interpreter.ts:3, 23-26](). It can generate `charts` as artifacts which are then rendered as interactive components in the chat interface [lib/tools/code-interpreter.ts:49-66]().

### Personal Memory & Connectors
- **Memory**: `createMemoryTools` uses the `supermemory` API to store and retrieve personal snippets scoped to a `userId` [lib/tools/supermemory.ts:5-9]().
- **Connectors**: `createConnectorsSearchTool` performs RAG (Retrieval-Augmented Generation) across Google Drive, Notion, and OneDrive by querying Supermemory's indexed documents with `containerTags` [lib/tools/connectors-search.ts:118-126]().

Sources: [lib/tools/x-search.ts:116-131](), [lib/tools/reddit-search.ts:45-59](), [lib/tools/stock-chart.ts:1-100](), [lib/tools/code-interpreter.ts:18-74](), [lib/tools/supermemory.ts:1-9](), [lib/tools/connectors-search.ts:77-115]()

---

## Tool Loading & Configuration

The `loadConfiguredTools` factory (typically found in `lib/search/tool-loader.ts`) is responsible for instantiating tools with the correct context, such as the current `userId` or `dataStream`.

**Tool Loading Logic**
1. **Context Injection**: Passes the `userId` to `createMemoryTools` and `createConnectorsSearchTool` to ensure data isolation [lib/tools/supermemory.ts:5-7](), [lib/tools/connectors-search.ts:77]().
2. **Stream Attachment**: Attaches the `UIMessageStreamWriter` to search tools (Web, X, Reddit) so they can report progress [lib/tools/x-search.ts:15](), [lib/tools/reddit-search.ts:61]().
3. **Dynamic Filtering**: Filters available tools based on the user's subscription status (e.g., gating `connectors` or `memory` for Pro users) [lib/utils.ts:108-115, 157-163]().

Sources: [lib/tools/index.ts:1-30](), [lib/utils.ts:77-215](), [lib/tools/supermemory.ts:5-9](), [lib/tools/connectors-search.ts:77-83]()

---

# Page: Chat Interface & User Input

# Chat Interface & User Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/chat-interface.tsx](components/chat-interface.tsx)
- [components/ui/form-component.tsx](components/ui/form-component.tsx)

</details>



## Purpose and Scope

This document covers the frontend chat interface system that handles user interactions with Scira. It focuses on the `ChatInterface` component as the central orchestrator, the `FormComponent` for user input handling, and the model/group selection UI components. This page documents how user input flows through the system, from text entry and file attachments to voice recording and AI model selection.

For details on child components, see:
- [ChatInterface Component](#4.1) — Main container and state management.
- [Form Component & Input Handling](#4.2) — Input fields, file uploads, and voice.
- [Model Selection & Group Modes](#4.3) — Model switching and search mode configuration.
- [Voice Mode](#4.4) — Real-time voice agent interface.

## Component Hierarchy Overview

The chat interface system follows a hierarchical structure with `ChatInterface` as the central orchestrator that coordinates user input handling, state management, and AI interactions.

```mermaid
graph TD
    ChatInterface["ChatInterface<br/>components/chat-interface.tsx"]
    FormComponent["FormComponent<br/>components/ui/form-component.tsx"]
    ModelSwitcher["ModelSwitcher"]
    GroupModeToggle["GroupModeToggle"]
    ConnectorSelector["ConnectorSelector"]
    
    subgraph "Input Components"
        TextInput["Textarea Input"]
        AttachmentHandler["File Attachment System"]
        VoiceInput["Voice Recording"]
        PromptEnhancer["Prompt Enhancement"]
    end
    
    subgraph "Selection Components"
        ModelSwitcher
        GroupModeToggle
        ConnectorSelector
    end
    
    subgraph "State Management"
        chatReducer["chatReducer<br/>components/chat-state.ts"]
        useChat["useChat<br/>@ai-sdk/react"]
        useLocalStorage["useLocalStorage"]
    end
    
    ChatInterface --> FormComponent
    ChatInterface --> chatReducer
    ChatInterface --> useChat
    ChatInterface --> useLocalStorage
    
    FormComponent --> TextInput
    FormComponent --> AttachmentHandler
    FormComponent --> VoiceInput
    FormComponent --> PromptEnhancer
    
    FormComponent --> ModelSwitcher
    FormComponent --> GroupModeToggle
    FormComponent --> ConnectorSelector
```

**Sources:** [components/chat-interface.tsx:105-112](), [components/ui/form-component.tsx:2-72]()

## ChatInterface Component Architecture

The `ChatInterface` component in [components/chat-interface.tsx:105-940]() serves as the orchestrator for the entire chat experience. It manages state, coordinates child components, and handles the interaction flow between user input and AI responses.

### Core Responsibilities

| Responsibility | Implementation | Code Reference |
|---|---|---|
| **State Orchestration** | Uses `chatReducer` for UI state, `useLocalStorage` for preferences | [components/chat-interface.tsx:81-81](), [components/chat-interface.tsx:120-120]() |
| **AI Integration** | Configures `useChat` hook with custom transport and stream provider | [components/chat-interface.tsx:293-379](), [components/chat-interface.tsx:82-82]() |
| **User Context** | Manages authentication, subscription via `useUser` | [components/chat-interface.tsx:69-69]() |
| **Input Coordination** | Passes state and handlers to `FormComponent` | [components/chat-interface.tsx:837-871]() |
| **Scroll Management** | Auto-scrolls during streaming with `useOptimizedScroll` | [components/chat-interface.tsx:70-70]() |

### State Management Pattern

The component uses a multi-layered state management approach to avoid closure issues and maintain proper reactivity. It maintains refs ([components/chat-interface.tsx:280-291]()) that are updated on every render to ensure the `useChat` transport always has current values (model, group, connectors), avoiding stale closure issues in async request preparation.

For details, see [ChatInterface Component](#4.1).

**Sources:** [components/chat-interface.tsx:81-83](), [components/chat-interface.tsx:280-291](), [components/chat-interface.tsx:167-185]()

## Form Component & Input Handling

The `FormComponent` in [components/ui/form-component.tsx:2012-2485]() handles all user input including text, file attachments, voice recording, and prompt enhancement. It integrates multiple input subsystems into a unified interface.

### Input Subsystems

- **Text Input:** Uses a controlled `Textarea` with auto-resize and character limits ([components/ui/form-component.tsx:2215-2236]()).
- **File Attachments:** Supports images and PDFs with validation for type, size (5MB), and count (4 max) ([components/ui/form-component.tsx:2307-2401]()).
- **Voice Input:** Uses the browser `MediaRecorder` API to capture audio and convert it to a file attachment ([components/ui/form-component.tsx:2443-2472]()).
- **Prompt Enhancement:** A Pro feature that uses the `enhancePrompt` server action to improve user queries ([components/ui/form-component.tsx:2418-2439]()).

For details, see [Form Component & Input Handling](#4.2).

**Sources:** [components/ui/form-component.tsx:1305-1307](), [components/ui/form-component.tsx:2418-2472]()

## Model Selection & Group Modes

The interface allows users to fine-tune their experience through model and group selection.

### Selection Components

- **ModelSwitcher:** Provides access to over 180 models from various providers. It includes fuzzy search scoring and capability filtering (e.g., Vision, PDF support) ([components/ui/form-component.tsx:74-1272]()).
- **GroupModeToggle:** Manages the search group selection (Web, Academic, YouTube, etc.) and the "Extreme" mode toggle ([components/ui/form-component.tsx:1685-2008]()).
- **ConnectorSelector:** For Pro users, manages document connectors like Google Drive and Notion ([components/ui/form-component.tsx:1538-1681]()).

For details, see [Model Selection & Group Modes](#4.3).

**Sources:** [components/ui/form-component.tsx:160-198](), [components/ui/form-component.tsx:1854-2006]()

## Voice Mode

Scira includes a specialized `/voice` route for real-time audio interactions.

```mermaid
sequenceDiagram
    participant User
    participant VoicePage["/voice Page"]
    participant useVoiceClient["useVoiceClient Hook"]
    participant Grok["Grok Real-time API"]
    
    User->>VoicePage: "Click Voice Mode"
    VoicePage->>useVoiceClient: "Initialize with Voice Selection"
    useVoiceClient->>Grok: "Establish WebSocket Connection"
    User->>VoicePage: "Speak"
    VoicePage->>useVoiceClient: "Stream Audio Chunks"
    useVoiceClient->>Grok: "Send Audio Data"
    Grok-->>useVoiceClient: "Stream AI Voice + Transcript"
    useVoiceClient-->>VoicePage: "Render Transcript & Play Audio"
```

The system supports multiple voices (Ara, Rex, Sal, Eve, Leo) and uses WebSocket streaming for low-latency conversations.

For details, see [Voice Mode](#4.4).

**Sources:** [components/ui/form-component.tsx:2443-2472](), [components/ui/audio-lines.tsx:1-50]()

---

# Page: ChatInterface Component

# ChatInterface Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/chat-dialogs.tsx](components/chat-dialogs.tsx)
- [components/chat-interface.tsx](components/chat-interface.tsx)
- [components/chat-state.ts](components/chat-state.ts)

</details>



The `ChatInterface` component is the primary container and orchestrator for the Scira chat experience. It manages complex UI states, coordinates real-time streaming via the AI SDK, implements progressive engagement dialogs, and handles the transition from a landing state to a threaded conversation view.

## Component Architecture and State Management

`ChatInterface` utilizes a `useReducer` pattern for UI-heavy states, `useLocalStorage` for user preferences, and React `refs` to manage mutable values without triggering unnecessary re-renders or suffering from stale closures during asynchronous streaming operations.

### Component Hierarchy

The following diagram illustrates how `ChatInterface` serves as the central hub, connecting hooks, context, and child components.

```mermaid
graph TD
    CI["ChatInterface<br/>(components/chat-interface.tsx)"]
    
    subgraph "State & Context"
        Reducer["chatReducer<br/>(components/chat-state.ts)"]
        UserCtx["UserContext<br/>(contexts/user-context.tsx)"]
        StreamCtx["DataStreamProvider<br/>(components/data-stream-provider.tsx)"]
    end
    
    subgraph "Main Hooks"
        UseChat["useChat Hook<br/>(@ai-sdk/react)"]
        UseScroll["useOptimizedScroll<br/>(hooks/use-optimized-scroll.ts)"]
        UseUsage["useUsageData<br/>(hooks/use-usage-data.ts)"]
    end
    
    subgraph "Child Components"
        Sidebar["AppSidebar<br/>(components/app-sidebar.tsx)"]
        Messages["Messages<br/>(components/messages.tsx)"]
        Form["FormComponent<br/>(components/ui/form-component.tsx)"]
        Dialogs["ChatDialogs<br/>(components/chat-dialogs.tsx)"]
    end

    CI --> Reducer
    CI --> UserCtx
    CI --> StreamCtx
    CI --> UseChat
    CI --> UseScroll
    CI --> UseUsage
    
    CI --> Sidebar
    CI --> Messages
    CI --> Form
    CI --> Dialogs
    
    UseChat -->|"POST /api/search"| API["Search API"]
```
**Sources:** [components/chat-interface.tsx:105-112](), [components/chat-interface.tsx:81-82](), [components/chat-state.ts:45-102]()

### Reducer State (chatReducer)

Complex UI transitions, such as managing multiple dialogs and submission states, are handled by `chatReducer`.

| State Key | Purpose |
| :--- | :--- |
| `hasSubmitted` | Tracks if the user has sent at least one message in the current session. |
| `showUpgradeDialog` | Controls the visibility of the Pro upgrade prompt. |
| `showSignInPrompt` | Controls the visibility of the authentication prompt for anonymous users. |
| `suggestedQuestions` | Stores strings generated by the `suggestQuestions` action after a message finishes. |
| `selectedVisibilityType` | Manages whether the chat is `public` or `private`. |

**Sources:** [components/chat-state.ts:1-18](), [components/chat-state.ts:45-102]()

## Data Stream Integration

The component integrates with the `useChat` hook and a custom `DataStreamProvider` to handle multi-part AI responses, including text, tool calls, and specialized UI components (e.g., maps, charts).

### useChat Configuration

The `useChat` hook is configured with a custom transport and lifecycle hooks to manage the search flow.

```mermaid
sequenceDiagram
    participant CI as ChatInterface
    participant UC as useChat (AI SDK)
    participant DS as DataStreamProvider
    participant API as /api/search

    CI->>UC: append(message)
    UC->>API: POST request (with transport metadata)
    API-->>UC: Stream DataParts
    UC->>CI: onData(dataPart)
    CI->>DS: setDataStream(prev => [...prev, dataPart])
    UC->>CI: onFinish(message)
    CI->>CI: Trigger suggested questions & usage refresh
```

**Sources:** [components/chat-interface.tsx:293-379](), [components/chat-interface.tsx:316-321]()

### Transport Metadata
The `prepareSendMessagesRequest` function enriches the outgoing request with user preferences stored in `refs` to ensure the backend uses the correct model and search group settings even if the user changes them mid-stream.

| Metadata Field | Source |
| :--- | :--- |
| `selectedModel` | `selectedModelRef.current` |
| `selectedGroup` | `selectedGroupRef.current` |
| `searchProvider` | `searchProviderRef.current` |
| `isCustomInstructionsEnabled` | `isCustomInstructionsEnabledRef.current` |

**Sources:** [components/chat-interface.tsx:279-291](), [components/chat-interface.tsx:299-312]()

## Lifecycle Hooks and Progressive Engagement

`ChatInterface` implements several `useEffect` hooks to manage the user journey, from anonymous browsing to Pro subscription conversion.

### Timed Dialogs
The component uses `signInTimerRef` and `lookoutAnnouncementTimerRef` to trigger prompts after specific durations or events.

1.  **Sign-in Prompt**: Triggered for unauthenticated users after 60 seconds of activity. [components/chat-interface.tsx:228-243]()
2.  **Upgrade Dialog**: Triggered 1 second after the first message finishes for free users. [components/chat-interface.tsx:328-346]()
3.  **Lookout Announcement**: Triggered 3 seconds after mount for authenticated users to promote the Lookout feature. [components/chat-interface.tsx:246-262]()

### Initial Query Handling
If the component mounts with a `query` or `q` parameter in the URL (e.g., from a landing page search box), it automatically triggers the first message submission using an `initializedRef` to prevent duplicate submissions during React Strict Mode or re-renders.
**Sources:** [components/chat-interface.tsx:440-449]()

## Scroll Optimization

The component uses the `useOptimizedScroll` hook to handle the "auto-scroll to bottom" behavior common in chat interfaces.

### Scroll Logic
- **Auto-Scroll**: Enabled by default when `status === 'streaming'`. [components/chat-interface.tsx:518-524]()
- **Manual Scroll Detection**: If the user manually scrolls up (detected via `wheel` or `touchmove` events), auto-scrolling is paused to allow the user to read previous messages. [components/chat-interface.tsx:179-190]()
- **Reset**: Auto-scroll resumes if the user scrolls back to the bottom or starts a new message. [components/chat-interface.tsx:527-531]()

**Sources:** [components/chat-interface.tsx:174-190](), [hooks/use-optimized-scroll.ts]()

## Transition: Landing to Threaded View

`ChatInterface` manages the visual transition from a "Landing" state (large search bar, category chips) to a "Threaded" state (sidebar active, messages visible).

### Landing View
When `messages.length === 0` and `!initialChatId`, the interface displays:
- `ExampleCategories`: Suggestions for search queries. [components/chat-interface.tsx:714-716]()
- Centered `FormComponent`: A large input area for the initial query. [components/chat-interface.tsx:720-745]()

### Threaded View
Once a message is sent or an `initialChatId` is provided:
- The `Messages` component renders the conversation history. [components/chat-interface.tsx:798-821]()
- The `FormComponent` moves to the bottom of the screen. [components/chat-interface.tsx:837-871]()
- The `AppSidebar` becomes accessible for history navigation. [components/chat-interface.tsx:688-692]()

**Sources:** [components/chat-interface.tsx:706-745](), [components/chat-interface.tsx:798-871]()

## Key Functions

### handleVisibilityChange
Updates the chat's visibility (public/private) in the database via the `updateChatVisibility` server action and invalidates the `chats` query cache to refresh the sidebar.
**Sources:** [components/chat-interface.tsx:576-632]()

### suggestQuestions Flow
After the assistant finishes a response, `ChatInterface` calls the `suggestQuestions` action with the recent message history. The resulting questions are stored in the reducer and displayed as clickable chips at the bottom of the message list.
**Sources:** [components/chat-interface.tsx:349-359](), [components/chat-state.ts:77-78]()

### handleHighlight
A callback passed to `Messages` that allows users to select text in an assistant's response and automatically format it as a markdown quote in the input field.
**Sources:** [components/chat-interface.tsx:382-398]()

---

# Page: Form Component & Input Handling

# Form Component & Input Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/transcribe/route.ts](app/api/transcribe/route.ts)
- [components/ui/form-component.tsx](components/ui/form-component.tsx)

</details>



## Purpose and Scope

The `FormComponent` ([components/ui/form-component.tsx:2340-4286]()) is the primary interface for user interaction in Scira. It handles complex input scenarios including multi-modal file attachments (images and PDFs), voice-to-text transcription, AI-powered prompt enhancement, and dynamic model/search group selection. The component orchestrates state between local input buffers and the global chat state managed by the AI SDK.

It validates inputs against subscription tiers (Pro/Max), regional restrictions, and model capabilities before passing the final payload to the `sendMessage` function.

**Sources:** [components/ui/form-component.tsx:1-4289]()

---

## Component Architecture

`FormComponent` is a composite component that manages several specialized sub-entities and input refs:

```mermaid
graph TB
    subgraph "Main Form Container [FormComponent]"
        FC_State["Local State:<br/>uploadQueue, isRecording,<br/>isEnhancing, isDragging"]
        
        subgraph "Sub-Components"
            MS["ModelSwitcher<br/>(Model Selection & Filtering)"]
            GMT["GroupModeToggle<br/>(Search Mode Selection)"]
            CS["ConnectorSelector<br/>(Pro Data Sources)"]
            AP["AttachmentPreview<br/>(File Previews)"]
        end

        subgraph "Input Mechanisms"
            TA["Textarea [inputRef]<br/>(Text & @Triggers)"]
            FI["File Input [fileInputRef]<br/>(Uploads)"]
            MR["MediaRecorder [mediaRecorderRef]<br/>(Voice)"]
        end
    end

    FC_State --> MS
    FC_State --> GMT
    TA --> FC_State
    FI --> FC_State
    MR --> FC_State
```

**Sources:** [components/ui/form-component.tsx:2340-4286](), [components/ui/form-component.tsx:82-1260](), [components/ui/form-component.tsx:1691-2336](), [components/ui/form-component.tsx:1527-1660](), [components/ui/form-component.tsx:1320-1471]()

---

## Model Selection & Filtering

The `ModelSwitcher` ([components/ui/form-component.tsx:82-1260]()) provides a searchable interface for selecting AI models. It implements complex filtering logic to ensure the selected model is compatible with the current input state.

### Capability-Based Filtering
The list of available models is dynamically filtered based on active attachments:
*   **Vision Support:** If images are attached, models are filtered via `hasVisionSupport(model.value)` ([components/ui/form-component.tsx:345-350]()).
*   **PDF Support:** If PDFs are attached, models are filtered via `hasPdfSupport(model.value)` ([components/ui/form-component.tsx:352-357]()).
*   **Extreme Mode:** If "Extreme" search is active, only models supporting tool-use planning are shown via `supportsExtremeMode(model.value)` ([components/ui/form-component.tsx:361-363]()).

### Access Control & Gating
Before a model change is committed, `handleModelChange` ([components/ui/form-component.tsx:493-526]()) validates:
1.  **Authentication:** Checks `requiresAuthentication(model.value)` ([components/ui/form-component.tsx:498]()).
2.  **Subscription:** Checks `requiresProSubscription(model.value)` ([components/ui/form-component.tsx:499]()).
3.  **Regional Restrictions:** Uses `isModelRestrictedInRegion` to disable models based on the user's IP/Country ([components/ui/form-component.tsx:470-474]()).

**Sources:** [components/ui/form-component.tsx:82-1260](), [components/ui/form-component.tsx:345-364](), [components/ui/form-component.tsx:493-526]()

---

## File Handling & Validation

Scira supports multiple file types with a unified processing pipeline for drag-and-drop, clipboard pasting, and manual selection.

| Feature | Implementation | Limit / Constraint |
| :--- | :--- | :--- |
| **Max Files** | `MAX_FILES` | 4 files per message ([components/ui/form-component.tsx:1291]()) |
| **Max Size** | `MAX_FILE_SIZE` | 5MB per file ([components/ui/form-component.tsx:1292]()) |
| **PDF Access** | `isProUser` check | Requires Pro subscription ([components/ui/form-component.tsx:2891]()) |
| **Moderation** | `checkImageModeration` | Server-side safety check via vision AI ([components/ui/form-component.tsx:2977]()) |
| **Storage** | `uploadFile` | Proxied upload to `/api/upload` ([components/ui/form-component.tsx:2836-2861]()) |

### Multi-Modal Data Flow
```mermaid
sequenceDiagram
    participant U as User
    participant FC as FormComponent
    participant SA as Server Action (checkImageModeration)
    participant API as /api/upload
    
    U->>FC: Drops Image/PDF
    FC->>FC: Validate Size & Count
    Note over FC: If PDF, check Pro status
    FC->>SA: checkImageModeration(dataURL)
    SA-->>FC: "safe"
    FC->>API: POST File Data
    API-->>FC: Attachment Object (URL, type)
    FC->>FC: Update attachments state
```

**Sources:** [components/ui/form-component.tsx:2863-3037](), [components/ui/form-component.tsx:1291-1293](), [components/ui/form-component.tsx:2977](), [components/ui/form-component.tsx:2836-2861]()

---

## Voice Input & Transcription

The voice system utilizes the browser's `MediaRecorder` API and a dedicated transcription endpoint.

1.  **Initialization:** `handleRecord` ([components/ui/form-component.tsx:2642-2762]()) requests microphone permissions and initializes `MediaRecorder` with supported MIME types (preferring `audio/webm;codecs=opus`) ([components/ui/form-component.tsx:2682-2689]()).
2.  **Capture:** Audio chunks are collected in `mediaRecorderRef`.
3.  **Transcription:** Upon stopping, the blob is sent to `app/api/transcribe/route.ts` ([app/api/transcribe/route.ts:6-27]()).
4.  **Processing:** The backend uses `experimental_transcribe` with the `elevenlabs.transcription('scribe_v2')` model ([app/api/transcribe/route.ts:15-18]()).
5.  **Result:** The resulting text is injected into the `input` state via `setInput` ([components/ui/form-component.tsx:2734]()).

**Sources:** [components/ui/form-component.tsx:2642-2762](), [app/api/transcribe/route.ts:1-28]()

---

## Prompt Enhancement

The "Magic Wand" feature allows users to expand simple queries into detailed research prompts.

*   **Trigger:** `handleEnhance` ([components/ui/form-component.tsx:2592-2640]()) is called when the user clicks the enhancement button.
*   **Logic:** It invokes the `enhancePrompt` server action ([components/ui/form-component.tsx:2608]()).
*   **Animation:** The `typewriterText` function ([components/ui/form-component.tsx:2559-2590]()) simulates the AI "writing" the new prompt into the textarea character-by-character at a configurable speed (default 5ms).
*   **State Locking:** During enhancement, `isEnhancing` and `isTypewriting` flags disable the input to prevent race conditions ([components/ui/form-component.tsx:2381-2382]()).

**Sources:** [components/ui/form-component.tsx:2559-2640](), [components/ui/form-component.tsx:2381-2382]()

---

## Submission Logic

The `onSubmit` handler ([components/ui/form-component.tsx:3409-3492]()) acts as the final gatekeeper.

### Validation Sequence
1.  **Status Check:** Ensures `status === 'ready'` (not currently streaming) ([components/ui/form-component.tsx:3410]()).
2.  **Recording Check:** Prevents submission while the microphone is active ([components/ui/form-component.tsx:3415]()).
3.  **Rate Limiting:** Checks `isLimitBlocked` unless `shouldBypassRateLimits` returns true for the specific model/user combination ([components/ui/form-component.tsx:3420-3424]()).
4.  **Character Limit:** Enforces a 50,000 character maximum ([components/ui/form-component.tsx:3429]()).

### Message Construction
The payload is structured into a multi-part message containing both text and file attachments:
```typescript
// components/ui/form-component.tsx:3444-3458
sendMessage({
  role: 'user',
  parts: [
    ...attachments.map((attachment) => ({
      type: 'file',
      url: attachment.url,
      name: attachment.name,
      mediaType: attachment.contentType || '',
    })),
    { type: 'text', text: input },
  ],
});
```

**Sources:** [components/ui/form-component.tsx:3409-3492](), [components/ui/form-component.tsx:3444-3458]()

---

# Page: Model Selection & Group Modes

# Model Selection & Group Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai/models.ts](ai/models.ts)
- [app/apps/page.tsx](app/apps/page.tsx)
- [components/build-search.tsx](components/build-search.tsx)
- [components/ui/form-component.tsx](components/ui/form-component.tsx)

</details>



This document describes the model selection and search mode configuration system in Scira's chat interface. It covers how users choose which AI model to use for their queries and which search mode (web, extreme, academic, etc.) to apply.

For information about the overall form component and input handling, see [Form Component & Input Handling](). For details about the AI model routing and provider integration, see [AI Model Provider System](). For search group configurations and tool mappings, see [Search Modes & Core Concepts]().

---

## Overview

The model selection and group mode system provides users with fine-grained control over their search experience through two primary components:

- **ModelSwitcher**: Allows selection from 180+ AI models with dynamic filtering based on attachments, search mode, user tier, and regional restrictions. [components/ui/form-component.tsx:67-1258]()
- **GroupModeToggle**: Enables switching between 17 search modes (web, extreme, x, academic, financial, etc.) with usage tracking and access control. [components/ui/form-component.tsx:1689-2336]()
- **ConnectorSelector**: Manages selection of personal data sources (Google Drive, Notion, OneDrive) when using connectors mode. [components/ui/form-component.tsx:1524-1660]()

These components are embedded in the form toolbar and coordinate with each other to ensure compatible configurations (e.g., switching to an extreme-compatible model when extreme mode is selected). [components/ui/form-component.tsx:2778-2810]()

**Sources:** [components/ui/form-component.tsx:1-4287]()

---

## Model Selection Architecture

### ModelSwitcher Component

The `ModelSwitcher` component renders a searchable dropdown (popover on desktop, drawer on mobile) that displays available AI models organized by category. It handles access control, model filtering, and auto-switching based on context.

**Model Selection Flow**
```mermaid
graph TB
    subgraph "ModelSwitcher Component"
        Trigger["TriggerButton<br/>(lines 971-1003)"]
        Desktop["Popover<br/>(lines 1023-1037)"]
        Mobile["Drawer<br/>(lines 1008-1021)"]
        CommandContent["renderModelCommandContent<br/>(lines 527-968)"]
    end
    
    subgraph "Content Rendering"
        CommandInput["CommandInput<br/>Search Input"]
        CommandList["CommandList<br/>Scrollable List"]
        RankedModels["Ranked Models<br/>(search results)"]
        GroupedModels["Grouped Models<br/>(by category)"]
    end
    
    subgraph "Model Data Space"
        AvailableModels["availableModels<br/>(line 109)"]
        FilteredModels["filteredModels<br/>(lines 343-362)"]
        SortedModels["sortedModels<br/>(line 391)"]
        OrderedGroups["orderedGroupEntries<br/>(lines 416-459)"]
    end
    
    subgraph "Dialogs"
        UpgradeDialog["Pro Upgrade Dialog<br/>(lines 1039-1162)"]
        SignInDialog["Sign In Dialog<br/>(lines 1163-1252)"]
    end
    
    Trigger --> Desktop
    Trigger --> Mobile
    Desktop --> CommandContent
    Mobile --> CommandContent
    
    CommandContent --> CommandInput
    CommandContent --> CommandList
    CommandList --> RankedModels
    CommandList --> GroupedModels
    
    AvailableModels --> FilteredModels
    FilteredModels --> SortedModels
    SortedModels --> GroupedModels
    SortedModels --> OrderedGroups
    
    CommandContent --> UpgradeDialog
    CommandContent --> SignInDialog
```

**Sources:** [components/ui/form-component.tsx:67-1258]()

---

### Model Filtering Logic

Models are filtered through multiple stages to ensure only compatible options are shown. The logic considers file attachments (vision/PDF support) and active search modes (extreme support). [components/ui/form-component.tsx:343-362]()

**Filtering Pipeline**
```mermaid
graph TD
    AllModels["models array<br/>(ai/models.ts:90)"]
    
    RegionFilter["Regional Filtering<br/>getFilteredModels(countryCode)"]
    AvailableModels["availableModels<br/>(line 109)"]
    
    AttachmentFilter["Attachment Type Filtering<br/>(lines 343-354)"]
    ExtremeModeFilter["Extreme Mode Filtering<br/>(lines 356-359)"]
    
    FilteredModels["filteredModels<br/>(line 391)"]
    
    SearchFilter["Search Query Filtering<br/>computeScore() (lines 178-216)"]
    RankedModels["rankedModels<br/>(lines 367-389)"]
    
    CategoryGroup["Category Grouping<br/>(lines 393-407)"]
    GroupedModels["groupedModels"]
    
    OrderPreservation["Order Preservation<br/>modelOrderMap (line 414)"]
    OrderedGroups["orderedGroupEntries<br/>(lines 416-459)"]
    
    AllModels --> RegionFilter
    RegionFilter --> AvailableModels
    AvailableModels --> AttachmentFilter
    AttachmentFilter --> ExtremeModeFilter
    ExtremeModeFilter --> FilteredModels
    
    FilteredModels --> SearchFilter
    SearchFilter --> RankedModels
    
    FilteredModels --> CategoryGroup
    CategoryGroup --> GroupedModels
    GroupedModels --> OrderPreservation
    OrderPreservation --> OrderedGroups
```

#### Filtering Stages

| Stage | Condition | Implementation |
|-------|-----------|----------------|
| **Region Filter** | Removes models restricted in user's country | `getFilteredModels(countryCode)` [components/ui/form-component.tsx:109]() |
| **Image Attachment** | Requires `model.vision === true` | [components/ui/form-component.tsx:347-350]() |
| **PDF Attachment** | Requires `model.pdf === true` | [components/ui/form-component.tsx:351-352]() |
| **Both Attachments** | Requires both `vision` and `pdf` | [components/ui/form-component.tsx:347-352]() |
| **Extreme Mode** | Requires `supportsExtremeMode(model.value)` | [components/ui/form-component.tsx:356-359]() |

**Sources:** [components/ui/form-component.tsx:100-109, 343-362](), [ai/models.ts:69-88]()

---

### Access Control & Restrictions

The component enforces three levels of access control: regional availability, authentication, and subscription tier. [components/ui/form-component.tsx:467-524]()

**Access State Machine**
```mermaid
stateDiagram-v2
    [*] --> CheckModel
    
    CheckModel --> CheckRegion: Model selected
    CheckRegion --> RegionRestricted: isModelRestrictedInRegion()
    CheckRegion --> CheckAuth: Region OK
    
    RegionRestricted --> AutoSwitch: Switch to scira-default
    AutoSwitch --> [*]
    
    CheckAuth --> ShowSignIn: requiresAuthentication() && !user
    CheckAuth --> CheckPro: Auth OK
    
    ShowSignIn --> [*]
    
    CheckPro --> ShowUpgrade: requiresProSubscription() && !isProUser
    CheckPro --> AllowSelection: Pro OK
    
    ShowUpgrade --> [*]
    AllowSelection --> [*]
```

#### Access Control Functions

**Regional Restrictions**:
- Auto-switches from restricted models to `scira-default`. [components/ui/form-component.tsx:475-481]()
- Uses `isModelRestrictedInRegion(selectedModel, countryCode)` to validate availability. [components/ui/form-component.tsx:467-489]()

**Authentication Requirements**:
- Models with `requiresAuth` flag trigger sign-in dialog. [components/ui/form-component.tsx:496-507]()
- Stored in `selectedAuthModel` state. [components/ui/form-component.tsx:1163-1252]()

**Pro Subscription Requirements**:
- Models with `requiresPro` flag trigger upgrade dialog. [components/ui/form-component.tsx:509-514]()
- Fetches discount configuration via `getDiscountConfigAction` for pricing display. [components/ui/form-component.tsx:1039-1162]()

**Sources:** [components/ui/form-component.tsx:467-524, 1039-1252, 109]()

---

### Model Organization & Ordering

Models are organized into three categories (Free, Experimental, Pro) with persistent user-defined ordering. Pro users benefit from a flat list and cross-device sync. [components/ui/form-component.tsx:410-459]()

**Free Users:**
- Models grouped by category.
- Category order persisted in `scira-model-category-order`. [components/ui/form-component.tsx:410]()
- Per-category model order persisted in `scira-model-order`. [components/ui/form-component.tsx:414]()

**Pro Users:**
- All models shown in a single flat list.
- Global order persisted in `scira-model-order-global` via `useSyncedPreferences`. [components/ui/form-component.tsx:124]()

**Sources:** [components/ui/form-component.tsx:124, 410-459]()

---

### Search Functionality

The model search implements fuzzy matching with scoring and highlighting to help users find specific models within the 180+ options. [components/ui/form-component.tsx:121-240]()

**Search Scoring Logic**
| Factor | Score | Code Reference |
|--------|-------|----------------|
| Token match in label | 3 points | [components/ui/form-component.tsx:191]() |
| Token match elsewhere | 1 point | [components/ui/form-component.tsx:194]() |
| Word boundary match | +1-2 points | [components/ui/form-component.tsx:201-203]() |
| Phrase match | +2-3 points | [components/ui/form-component.tsx:205-207]() |
| All tokens matched | +2 points | [components/ui/form-component.tsx:212]() |

**Sources:** [components/ui/form-component.tsx:121-240, 367-389]()

---

## Group Mode Selection

### GroupModeToggle Component

The `GroupModeToggle` component provides a toggle-style interface for switching between search modes and extreme mode. It includes logic for checking usage limits and handling search provider selection. [components/ui/form-component.tsx:1689-2336]()

**Group Mode Component Architecture**
```mermaid
graph TB
    subgraph "GroupModeToggle Component"
        ToggleContainer["Toggle Container<br/>(lines 2129-2331)"]
        GroupSelector["Group Selector Side<br/>Popover/Drawer (lines 2132-2299)"]
        ExtremeToggle["Extreme Mode Side<br/>Button (lines 2301-2329)"]
    end
    
    subgraph "Group Selection UI"
        Desktop2["Desktop: Popover<br/>(lines 2240-2298)"]
        Mobile2["Mobile: Drawer<br/>(lines 2133-2238)"]
        CommandContent2["GroupSelectionContent<br/>(lines 2056-2125)"]
    end
    
    subgraph "Search Provider Context"
        ProviderStorage["localStorage<br/>scira-search-provider"]
        CurrentProvider["searchProvider state<br/>(line 1704)"]
        ProviderMenu["Provider Menu<br/>(lines 1948-1986)"]
        DynamicGroups["dynamicSearchGroups<br/>getSearchGroups(provider)<br/>(line 1712)"]
    end
    
    subgraph "Usage Tracking"
        UsageData["usageData prop<br/>messageCount, extremeSearchCount"]
        LimitCheck["Check Limits<br/>(lines 1696-1701)"]
    end
    
    ToggleContainer --> GroupSelector
    ToggleContainer --> ExtremeToggle
    
    GroupSelector --> Desktop2
    GroupSelector --> Mobile2
    Desktop2 --> CommandContent2
    Mobile2 --> CommandContent2
    
    ProviderStorage --> CurrentProvider
    CurrentProvider --> ProviderMenu
    CurrentProvider --> DynamicGroups
```

**Sources:** [components/ui/form-component.tsx:1689-2336, 1704, 1712]()

---

### Extreme Mode & Auto-Correction

Extreme mode triggers deep research with increased sources. Activating it often requires a model change if the current model doesn't support the logic required for extreme search. [components/ui/form-component.tsx:2778-2810]()

**Extreme Mode Logic**
- **Authentication**: Redirects to `/sign-in` if unauthenticated. [components/ui/form-component.tsx:1919-1923]()
- **Usage Limits**: Free users are limited to 5 searches per month (`SEARCH_LIMITS.EXTREME_SEARCH_LIMIT`). [components/ui/form-component.tsx:1699-1701]()
- **Auto-Correction**: If the user selects extreme mode while using an incompatible model, `handleGroupSelect` automatically switches to a compatible model like `scira-default`. [components/ui/form-component.tsx:2783-2810]()

**Sources:** [components/ui/form-component.tsx:1689-1936, 2778-2816](), [lib/constants.ts:58]()

---

### Connector Selection

For Pro users, the `ConnectorSelector` allows integrating personal data sources like Google Drive or Notion into the search context. [components/ui/form-component.tsx:1524-1660]()

- **Pro-Only**: Returns `null` if `isProUser` is false. [components/ui/form-component.tsx:1556]()
- **Active Connections**: Uses `listUserConnectorsAction` to fetch only authenticated providers. [components/ui/form-component.tsx:1531-1536]()
- **Persistence**: Selections are managed via `selectedConnectors` state in the parent form. [components/ui/form-component.tsx:1581-1587]()

**Sources:** [components/ui/form-component.tsx:1524-1660](), [lib/connectors.ts:87]()

---

## State Persistence & Mobile Adaptation

### Persistence Keys

Preferences are stored locally or synced based on user tier:
- `scira-model-category-order`: Category display order. [components/ui/form-component.tsx:410]()
- `scira-search-provider`: Selected web search provider (Exa, Firecrawl, etc.). [components/ui/form-component.tsx:1704]()
- `scira-model-order-global`: Synced global model order for Pro users. [components/ui/form-component.tsx:124]()

### Mobile vs Desktop Rendering

Components use `useIsMobile()` to toggle between `Popover` (desktop) and `Drawer` (mobile) interfaces. [components/ui/form-component.tsx:119, 1692]()

- **ModelSwitcher**: Desktop uses a compact popover [components/ui/form-component.tsx:1023](); Mobile uses a bottom drawer [components/ui/form-component.tsx:1008]().
- **GroupModeToggle**: Desktop uses an icon-only trigger [components/ui/form-component.tsx:2240](); Mobile uses a full-width drawer [components/ui/form-component.tsx:2133]().

**Sources:** [components/ui/form-component.tsx:119, 1008-1037, 1692, 2132-2298](), [hooks/use-mobile.ts:86]()

---

# Page: Voice Mode

# Voice Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/transcribe/route.ts](app/api/transcribe/route.ts)
- [components/ui/form-component.tsx](components/ui/form-component.tsx)

</details>



The Voice Mode in Scira provides a low-latency, real-time conversational interface powered by Grok. It allows users to interact with the AI agent using natural speech, featuring live WebSocket-based audio streaming, visual transcriptions, and a selection of high-quality synthetic voices.

## Overview and Implementation

Voice Mode is implemented as a dedicated page at `/voice` that leverages a custom React hook, `useVoiceClient`, to manage the complex lifecycle of audio capture, WebSocket communication, and state synchronization.

### Data Flow Architecture

The system utilizes a full-duplex communication channel to ensure "natural" conversation flow, where the AI can listen and respond simultaneously.

**Title: Voice Mode Real-time Pipeline**
```mermaid
sequenceDiagram
    participant U as User (Browser)
    participant VC as useVoiceClient Hook
    participant WS as WebSocket (Grok Realtime)
    participant API as /api/transcribe

    U->>VC: Start Conversation
    VC->>VC: Request Microphone Access
    VC->>WS: Initialize WebSocket Connection
    
    loop Audio Streaming
        U->>VC: Raw Audio Buffer
        VC->>WS: Send Audio Frames (Binary)
        WS->>VC: Receive AI Audio Delta
        VC->>U: Play Audio Output
    end

    WS-->>VC: Send Text Delta (Transcript)
    VC-->>U: Update UI Transcript
    
    U->>API: POST /api/transcribe (Fallback/Finalize)
    API-->>U: JSON { text: string }
```
Sources: [app/api/transcribe/route.ts:1-27](), [components/ui/form-component.tsx:70-71]()

## Key Components

### 1. The Voice Client Hook (`useVoiceClient`)
This hook is the core engine of the voice interface. It manages:
*   **MediaStream API**: Accessing the user's microphone and handling raw PCM data.
*   **WebSocket Management**: Connecting to the real-time backend, handling reconnection logic, and processing binary audio messages.
*   **Audio Playback**: Managing an audio queue to ensure smooth, gapless playback of AI responses.
*   **Transcript State**: Aggregating text deltas from the server into a coherent conversation history for the UI.

### 2. Transcription API (`/api/transcribe`)
While the real-time mode handles live interaction, Scira includes a dedicated transcription endpoint for processing static audio blobs, typically used for the standard chat input's voice-to-text feature.

*   **Model**: `elevenlabs.transcription('scribe_v2')` [app/api/transcribe/route.ts:16-16]()
*   **Input**: `multipart/form-data` containing an `audio` Blob [app/api/transcribe/route.ts:8-11]()
*   **Process**: Converts `ArrayBuffer` to text using the `experimental_transcribe` utility [app/api/transcribe/route.ts:15-18]()

Sources: [app/api/transcribe/route.ts:1-27]()

## Voice Selection and Customization

Users can choose from five distinct voice profiles. These are configured to provide varying tones and personalities for the agent:

| Voice Name | Characteristics |
| :--- | :--- |
| **Ara** | Focused on clarity and professional assistance. |
| **Rex** | Energetic and direct. |
| **Sal** | Calm and steady. |
| **Eve** | Warm and conversational. |
| **Leo** | Deep and authoritative. |

The UI provides a voice switcher that updates the `voiceId` sent in the WebSocket handshake, ensuring the backend generates audio using the correct synthetic profile.

## UI Integration

The Voice Mode interface is designed to be immersive, departing from the standard chat layout:

*   **Audio Visualizer**: Uses the `AudioLinesIcon` and dynamic CSS transforms to represent voice activity [components/ui/form-component.tsx:70-70]().
*   **Transcript Display**: A scrolling area that renders the conversation in real-time as the AI speaks.
*   **Pro Gating**: Access to high-performance voice models and extended session lengths is restricted via the subscription system (`requiresProSubscription`) [components/ui/form-component.tsx:16-16]().

**Title: Voice Mode Code Entity Mapping**
```mermaid
graph TD
    subgraph "Frontend (UI Space)"
        VPage["/voice Page"]
        VHook["useVoiceClient.ts"]
        AudioUI["AudioLinesIcon"]
        Transcript["Transcript View"]
    end

    subgraph "Backend (Service Space)"
        TransRoute["/api/transcribe"]
        GrokWS["Grok Realtime WS"]
        ElevenLabs["ElevenLabs Scribe V2"]
    end

    VPage --> VHook
    VHook --> AudioUI
    VHook --> Transcript
    VHook -- "Binary Stream" --> GrokWS
    VPage -- "Form Data" --> TransRoute
    TransRoute -- "experimental_transcribe" --> ElevenLabs
```
Sources: [app/api/transcribe/route.ts:4-16](), [components/ui/form-component.tsx:1-70]()

## Technical Constraints and Requirements

*   **Browser Support**: Requires `MediaRecorder` API and `Web Audio API` support.
*   **Latency**: The system targets sub-500ms "glass-to-glass" latency for a natural feel.
*   **Authentication**: Voice mode requires a valid session and, for specific high-quality voices, a Pro or Max subscription [components/ui/form-component.tsx:15-17]().

Sources: [app/api/transcribe/route.ts:1-27](), [components/ui/form-component.tsx:10-30]()

---

# Page: Backend Services & APIs

# Backend Services & APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/actions.ts](app/actions.ts)
- [app/api/search/route.ts](app/api/search/route.ts)

</details>



This document covers the server-side architecture of Scira, focusing on API routes, server actions, and business logic. It details the request processing pipeline, streaming implementation, tool orchestration, and database operations that power the AI search functionality.

For information about the AI model routing system and provider configuration, see [AI Model Provider System](#3.2). For details on the 28 available tools and their execution lifecycle, see [Tool System & Capabilities](#3.3). For frontend components that consume these APIs, see [Chat Interface & User Input](#4).

---

## API Routes Architecture

Scira implements a Next.js App Router architecture with primary API endpoints and multiple server actions. The API layer handles real-time streaming, tool orchestration, and message persistence.

### Primary API Endpoints

```mermaid
graph TB
    subgraph "Client Layer"
        ChatInterface["ChatInterface Component"]
        RaycastClient["Raycast Extension"]
    end
    
    subgraph "API Routes Layer"
        SearchAPI["/api/search/route.ts<br/>POST function"]
        ChatAPI["/api/chat/route.ts<br/>POST function"]
        LookoutAPI["/api/lookout/route.ts<br/>POST function"]
    end
    
    subgraph "Core Processing"
        StreamText["streamText()<br/>AI SDK"]
        CreateUIStream["createUIMessageStream()<br/>AI SDK"]
        ResumableContext["getStreamContext()<br/>resumable-stream"]
    end
    
    subgraph "Database Layer"
        SaveMessages["saveMessages()"]
        SaveChat["saveChat()"]
        CreateStreamId["createStreamId()"]
    end
    
    ChatInterface --> SearchAPI
    RaycastClient --> ChatAPI
    SearchAPI --> CreateUIStream
    ChatAPI --> StreamText
    
    CreateUIStream --> StreamText
    StreamText --> ResumableContext
    
    SearchAPI --> SaveMessages
    SearchAPI --> SaveChat
    SearchAPI --> CreateStreamId
```

**Primary API Endpoints**

| Route | Method | Purpose | Response Type |
|-------|--------|---------|---------------|
| `/api/search` | POST | Main chat interface endpoint with resumable streaming | Server-Sent Events (SSE) |
| `/api/chat` | POST | Raycast integration endpoint without resumable streams | Server-Sent Events (SSE) |
| `/api/lookout` | POST | Scheduled lookout execution endpoint (QStash webhook) | JSON |
| `/api/suggest` | POST | Follow-up question generation endpoint | JSON |

**Sources:** [app/api/search/route.ts:1-18](), [app/actions.ts:1-60]()

---

## Search API Endpoint Deep Dive

The `/api/search` endpoint is the core of Scira's backend, handling all interactive chat requests with streaming responses, tool execution, and message persistence. For a detailed breakdown of this endpoint, request processing, and message hydration, see **[Search API & Stream Processing](#5.1)**.

### Request Processing Pipeline

The system implements a sophisticated parallel execution strategy to minimize latency. It splits initialization into "Critical Checks" (auth, rate limits) and "Chat Initialization" (title generation, DB record creation).

```mermaid
graph TB
    Request["POST /api/search"]
    
    subgraph "initializeChatAndChecks()"
        Check1["getLightweightUser()"]
        Check2["getChatByIdForValidation()"]
        Check3["unauthenticatedRateLimit.limit()"]
    end
    
    subgraph "Configuration & Auth"
        Config["getGroupConfig()"]
        User["getComprehensiveUserData()"]
    end
    
    subgraph "Persistence"
        SaveC["saveChat()"]
        SaveM["saveMessages()"]
    end
    
    Request --> Check1
    Check1 --> Config
    Config --> User
    User --> SaveC
    SaveC --> SaveM
```

**Sources:** [app/api/search/route.ts:95-138](), [app/api/search/route.ts:283-450]()

---

## Chat API & Additional Routes

Scira provides specialized endpoints for integrations and specific features like voice transcription and image proxying.

- **Raycast Integration**: The `/api/chat` endpoint provides a simplified interface for the Scira Raycast extension.
- **Autocomplete**: The `/api/suggest` endpoint provides real-time query suggestions.
- **Voice & Media**: `/api/transcribe` handles audio-to-text conversion, while `/api/proxy-image` manages secure image fetching for the UI.

For details on these specialized routes, see **[Chat API & Additional Routes](#5.2)**.

**Sources:** [app/api/search/route.ts:1-50](), [app/actions.ts:156-200]()

---

## Server Actions & Business Logic

Scira uses Next.js Server Actions in `app/actions.ts` to handle complex business logic that doesn't require streaming. This includes chat management (delete, rename, branch), user preferences, and scheduled lookouts.

### Key Logic Areas
- **Usage Tracking**: Functions like `incrementMessageUsage` and `getHistoricalUsageData` manage rate limits and analytics [app/actions.ts:23-30]().
- **Lookouts**: Orchestrates scheduled research tasks using Upstash QStash [app/actions.ts:37-42]().
- **Connectors**: Manages OAuth flows and synchronization for Google Drive, Notion, and OneDrive [app/actions.ts:70-77]().

For a full documentation of these functions, see **[Server Actions & Business Logic](#5.3)**.

---

## Web Search Tool Implementation

The `webSearchTool` is the primary mechanism for Scira's information retrieval. It utilizes a strategy pattern to support multiple providers (Exa, Tavily, Firecrawl) with intelligent fallback and deduplication logic.

For a deep dive into the search strategy, temporal context injection, and result processing, see **[Web Search Tool Implementation](#5.4)**.

**Sources:** [app/actions.ts:84-88](), [app/api/search/route.ts:66-68]()

---

## Export & Document Generation

Scira allows users to export research results into professional formats.
- **DOCX**: Uses the `docx` library to convert Markdown and citations into Word documents.
- **PDF**: Utilizes `pdf-lib` for high-fidelity document generation.

For details on the citation preprocessing and download flows, see **[Export & Document Generation](#5.5)**.

**Sources:** [app/actions.ts:53-55]() (referencing external libraries like ElevenLabs/docx indirectly via action logic)

---

## Stream Processing & Resumability

Scira implements resumable streaming using the `resumable-stream` library with Redis as a backing store. This allows clients to reconnect to a stream if the connection drops without losing context or restarting the AI generation.

```mermaid
graph LR
    subgraph "Stream Management"
        SId["createStreamId()"]
        SContext["getStreamContext()"]
        UIStream["createUIMessageStream()"]
    end
    
    SId --> SContext
    SContext --> UIStream
    UIStream --> Response["SSE Response"]
```

**Sources:** [app/api/search/route.ts:32-44](), [app/api/search/route.ts:265-281]()

---

# Page: Search API & Stream Processing

# Search API & Stream Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/search/[id]/stream/route.ts](app/api/search/[id]/stream/route.ts)
- [app/api/search/route.ts](app/api/search/route.ts)
- [lib/tools/retrieve.ts](lib/tools/retrieve.ts)

</details>



## Purpose and Scope

This document covers the `/api/search` endpoint, which serves as the primary interface for AI-powered chat interactions in Scira. The endpoint handles request processing, authentication, streaming orchestration, and message persistence. It implements a sophisticated parallel initialization strategy and supports resumable streams for improved reliability.

For information about other API routes (like the Raycast integration endpoint), see [Chat API & Additional Routes](#5.2). For server actions that handle chat management operations, see [Server Actions & Business Logic](#5.3).

**Sources:** [app/api/search/route.ts:1-906]()

---

## Request Entry Point

The search API is exposed as a Next.js API route at `/api/search` with a single `POST` handler. The endpoint accepts a JSON payload containing chat context, model selection, search mode configuration, and user preferences.

### Request Schema

| Field | Type | Description |
|-------|------|-------------|
| `messages` | `ChatMessage[]` | Conversation history including the new user message |
| `model` | `string` | Selected model identifier (e.g., "scira-default") |
| `group` | `SearchGroupId` | Search mode (web, extreme, x, academic, etc.) |
| `timezone` | `string` | User's timezone for datetime operations |
| `id` | `string` | Chat identifier (UUID) |
| `selectedVisibilityType` | `string` | Chat visibility setting |
| `isCustomInstructionsEnabled` | `boolean` | Whether to apply user's custom instructions |
| `searchProvider` | `string` | Preferred search provider (exa, tavily, etc.) |
| `extremeSearchProvider` | `string` | Provider for extreme search mode |
| `selectedConnectors` | `string[]` | Active data connectors (Google Drive, Notion, etc.) |

**Sources:** [app/api/search/route.ts:295-306]()

---

## Request Lifecycle Overview

```mermaid
sequenceDiagram
    participant Client
    participant POST as "POST Handler (app/api/search/route.ts)"
    participant Auth as "getLightweightUser (lib/search/server-helpers.ts)"
    participant RateLimit as "unauthenticatedRateLimit (lib/rate-limit.ts)"
    participant ChatInit as "initializeChatAndChecks"
    participant Config as "getGroupConfig (lib/search/group-config.ts)"
    participant Stream as "streamText (ai-sdk)"
    participant Save as "saveMessages (lib/db/queries.ts)"

    Client->>POST: "POST /api/search"
    
    Note over POST: "Parse request body"
    Note over POST: "Extract geolocation"
    Note over POST: "Generate streamId"
    
    par "Parallel Initialization"
        POST->>Auth: "getLightweightUser()"
        POST->>ChatInit: "getChatByIdForValidation(id)"
        POST->>RateLimit: "limit(identifier)"
    end
    
    Auth-->>POST: "lightweightUser"
    
    alt "Unauthenticated User"
        RateLimit-->>POST: "rate limit result"
        alt "Limit Exceeded"
            POST-->>Client: "429 Rate Limit Error"
        end
    end
    
    alt "Early Exit Checks"
        alt "Model requires auth"
            POST-->>Client: "401 Unauthorized"
        end
        alt "Extreme mode without auth"
            POST-->>Client: "401 Unauthorized"
        end
        alt "Pro-only model for free user"
            POST-->>Client: "402 Upgrade Required"
        end
    end
    
    par "Parallel Setup"
        POST->>Config: "getGroupConfig(group)"
        POST->>ChatInit: "initializeChatAndChecks(...)"
    end
    
    Config-->>POST: "{tools, instructions}"
    ChatInit-->>POST: "criticalChecksResult"
    ChatInit-->>POST: "chatInitResult"
    
    POST->>Save: "saveMessages (user message)"
    
    POST->>Stream: "streamText(...)"
    
    loop "Streaming Response"
        Stream-->>Client: "SSE stream chunks"
    end
    
    Stream-->>POST: "onFinish callback"
    POST->>Save: "saveMessages (assistant messages)"
```

**Sources:** [app/api/search/route.ts:283-449](), [app/api/search/route.ts:470-904]()

---

## Authentication & Authorization Flow

The endpoint implements a lightweight authentication strategy that performs early validation checks before expensive operations.

### Authentication Pipeline

```mermaid
graph TB
    Start["Request Received"]
    GetLightweight["getLightweightUser() (lib/search/server-helpers.ts)"]
    CheckExists{"lightweightUser<br/>exists?"}
    RateLimit["unauthenticatedRateLimit.limit() (lib/rate-limit.ts)"]
    RateLimitCheck{"Rate limit<br/>exceeded?"}
    Return429["Return 429<br/>Rate Limit Error"]
    CheckModelAuth{"requiresAuthentication<br/>(model)?"}
    Return401Auth["Return 401<br/>Unauthorized"]
    CheckExtremeMode{"group === 'extreme'?"}
    Return401Extreme["Return 401<br/>Extreme requires auth"]
    GetFullUser["getCurrentUser() (lib/search/server-helpers.ts)"]
    CheckProModel{"requiresProSubscription<br/>(model)?"}
    CheckIsProUser{"isProUser?"}
    Return402["Return 402<br/>Upgrade Required"]
    ProceedAuth["Proceed to<br/>Authenticated Flow"]
    ProceedUnauth["Proceed to<br/>Unauthenticated Flow"]
    
    Start --> GetLightweight
    GetLightweight --> CheckExists
    
    CheckExists -->|"No"| RateLimit
    RateLimit --> RateLimitCheck
    RateLimitCheck -->|"Yes"| Return429
    RateLimitCheck -->|"No"| CheckModelAuth
    CheckModelAuth -->|"Yes"| Return401Auth
    CheckModelAuth -->|"No"| CheckExtremeMode
    CheckExtremeMode -->|"Yes"| Return401Extreme
    CheckExtremeMode -->|"No"| ProceedUnauth
    
    CheckExists -->|"Yes"| CheckProModel
    CheckProModel -->|"Yes"| CheckIsProUser
    CheckProModel -->|"No"| GetFullUser
    CheckIsProUser -->|"No"| Return402
    CheckIsProUser -->|"Yes"| GetFullUser
    GetFullUser --> ProceedAuth
```

### Lightweight vs Full User Loading

The endpoint uses a two-stage user loading strategy to optimize performance:

| Stage | Function | Data Retrieved | Purpose |
|-------|----------|----------------|---------|
| Lightweight | `getLightweightUser()` | `userId`, `email`, `isProUser` | Fast early validation checks |
| Full | `getCurrentUser()` | Complete user object with subscriptions | Business logic and usage tracking |

The lightweight user data is fetched first and used for immediate authorization decisions, while the full user object is loaded in parallel with other operations.

**Sources:** [app/api/search/route.ts:319-367](), [app/api/search/route.ts:334-337]()

---

## Parallel Initialization Strategy

The endpoint implements an aggressive parallelization strategy to minimize Time-To-First-Byte (TTFB). Multiple independent operations are started simultaneously and awaited in a single `Promise.all()` call.

```mermaid
graph LR
    RequestStart["Request Start"]
    
    subgraph "Parallel Operations (lines 318-326)"
        LightweightUser["getLightweightUser()"]
        ChatQuery["getChatByIdForValidation(id)"]
        RateLimitOp["unauthenticatedRateLimit.limit()"]
    end
    
    subgraph "Early Exit Checks (lines 340-367)"
        RateLimitCheck["Rate Limit Check"]
        AuthCheck["Authentication Check"]
        ProCheck["Pro Subscription Check"]
    end
    
    subgraph "Parallel Setup (lines 371-395)"
        GetGroupConfig["getGroupConfig(group)"]
        GetCustomInstructions["getCachedCustomInstructions()"]
        GetUserPreferences["getCachedUserPreferences()"]
        GetFullUser["getCurrentUser()"]
        InitChat["initializeChatAndChecks()"]
    end
    
    subgraph "Final Await (lines 401-416)"
        AwaitAll["Promise.all([<br/>criticalChecks,<br/>config,<br/>customInstructions,<br/>fullUser,<br/>chatInit,<br/>userPreferences<br/>])"]
    end
    
    RequestStart --> LightweightUser
    RequestStart --> ChatQuery
    RequestStart --> RateLimitOp
    
    LightweightUser --> RateLimitCheck
    LightweightUser --> AuthCheck
    LightweightUser --> ProCheck
    
    ProCheck --> GetGroupConfig
    ProCheck --> GetCustomInstructions
    ProCheck --> GetUserPreferences
    ProCheck --> GetFullUser
    ProCheck --> InitChat
    
    GetGroupConfig --> AwaitAll
    GetCustomInstructions --> AwaitAll
    GetUserPreferences --> AwaitAll
    GetFullUser --> AwaitAll
    InitChat --> AwaitAll
```

### Performance Tracking

The endpoint records detailed timing information for each operation using the `recordTiming()` helper:

```typescript
function recordTiming(label: string, startTime: number) {
  preStreamTimings.push({
    label,
    durationMs: Date.now() - startTime,
  });
}
```

This produces console output showing the breakdown of pre-stream operations, helping identify bottlenecks.

**Sources:** [app/api/search/route.ts:283-449](), [app/api/search/route.ts:287-292]()

---

## Chat Initialization Process

The `initializeChatAndChecks()` function orchestrates chat validation, creation, and critical access checks. It returns two promises that can be awaited independently.

### Function Signature

```mermaid
graph TB
    Input["ChatInitializationParams<br/>{<br/>chatQueryPromise,<br/>lightweightUser,<br/>isProUser,<br/>fullUserPromise,<br/>id, streamId,<br/>selectedVisibilityType,<br/>messages, model<br/>}"]
    
    Function["initializeChatAndChecks()"]
    
    Output1["criticalChecksPromise<br/>CriticalChecksResult"]
    Output2["chatInitializationPromise<br/>{isNewChat, chatTitle}"]
    
    Input --> Function
    Function --> Output1
    Function --> Output2
    
    subgraph "CriticalChecksResult"
        Field1["canProceed: boolean"]
        Field2["isProUser: boolean"]
        Field3["messageCount?: number"]
        Field4["extremeSearchUsage?: number"]
        Field5["subscriptionData?: any"]
        Field6["shouldBypassLimits?: boolean"]
    end
```

### Critical Checks for Pro vs Free Users

The function implements different validation paths based on user tier:

| User Tier | Checks Performed | Database Queries |
|-----------|------------------|------------------|
| **Unauthenticated** | Rate limit only | None |
| **Free Authenticated** | Chat ownership, message count, extreme search usage | `getMessageCountAndExtremeSearchByUserIdAction()` |
| **Pro** | Chat ownership only | None |

**Pro users bypass usage counting entirely** to minimize latency ([app/api/search/route.ts:145-154]()).

### Chat Creation Flow

```mermaid
sequenceDiagram
    participant Init as "initializeChatAndChecks"
    participant Validate as "chatQueryPromise"
    participant Critical as "criticalChecksPromise"
    participant Title as "generateTitleFromUserMessage (app/actions.ts)"
    participant SaveChat as "saveNewChatWithStream (lib/db/queries.ts)"
    participant CreateStream as "createStreamId (lib/db/queries.ts)"
    
    Note over Init: "Start parallel operations"
    
    Init->>Title: "Generate title (new chats only)"
    Init->>Validate: "Await chat validation"
    Init->>Critical: "Await critical checks"
    
    par "Validation"
        Validate-->>Init: "existingChat | null"
        Critical-->>Init: "CriticalChecksResult"
    end
    
    alt "New Chat"
        Init->>Title: "Await title generation"
        Title-->>Init: "chatTitle"
        Init->>SaveChat: "saveNewChatWithStream(id, userId, title, visibility, streamId)"
        SaveChat-->>Init: "Chat created"
    else "Existing Chat"
        Init->>CreateStream: "createStreamId(streamId, chatId)"
    end
    
    CreateStream-->>Init: "Stream ID created"
```

**Critical Constraint:** For new chats, `saveNewChatWithStream()` must complete before `streamText()` begins due to foreign key constraints. The `chatInitializationPromise` is awaited before starting the stream ([app/api/search/route.ts:413]()).

**Sources:** [app/api/search/route.ts:110-263](), [app/api/search/route.ts:231-260]()

---

## Stream Configuration

The endpoint configures the AI SDK's `streamText()` function with model-specific parameters, tool selection, and provider options.

### Model Parameters

```typescript
streamText({
  model: scira.languageModel(model),
  messages: prunedMessages,
  ...getModelParameters(model),
  stopWhen: stepCountIs(5),
  maxOutputTokens: getMaxOutputTokens(model), // conditional
  maxRetries: 10,
  // ...
})
```

The `getModelParameters()` function returns temperature and other settings based on the model identifier ([app/api/search/route.ts:484]()).

### Message Pruning Strategy

For conversations longer than 10 messages, the endpoint applies aggressive pruning to reduce context window usage:

```mermaid
graph LR
    CheckLength{"messages.length > 10?"}
    NoPrune["Use original messages<br/>convertToModelMessages()"]
    DoPrune["pruneMessages()<br/>toolCalls: 'before-last-3-messages'<br/>emptyMessages: 'remove'<br/>reasoning: 'none'"]
    
    CheckLength -->|"No"| NoPrune
    CheckLength -->|"Yes"| DoPrune
```

The pruning configuration removes tool calls from all but the last 3 messages while preserving the overall conversation flow ([app/api/search/route.ts:454-468]()).

### System Prompt Composition

The system prompt is dynamically composed from multiple sources:

```typescript
system: 
  instructions +                                              // Base group instructions
  (customInstructions && isCustomInstructionsEnabled          // User custom instructions
    ? `\n\nThe user's custom instructions are as follows and YOU MUST FOLLOW THEM AT ALL COSTS: ${customInstructions?.content}`
    : '\n') +
  (latitude && longitude && locationMetadataEnabled           // Geolocation data
    ? `\n\nThe user's location is ${latitude}, ${longitude}.`
    : '')
```

The base `instructions` come from the group configuration and define the AI's behavior for the selected search mode ([app/api/search/route.ts:495-502]()).

**Sources:** [app/api/search/route.ts:481-503](), [app/api/search/route.ts:454-468]()

---

## Tool System Integration

The endpoint provides access to 28+ tools that are dynamically configured based on the search group and user authentication status.

### Tool Factory Pattern

The `loadConfiguredTools` function is used to instantiate tools with the appropriate data stream and configuration:

```typescript
const tools = loadConfiguredTools(
  group,
  dataStream,
  searchProvider,
  extremeSearchProvider,
  user?.id,
  selectedConnectors
);
```

This allows tools to push partial results to the client as they execute ([app/api/search/route.ts:706-713]()).

### Dynamic Tool Activation

The `activeTools` parameter filters which tools are available based on the search group configuration:

```typescript
activeTools: 
  model === 'scira-qwen-coder-plus'
    ? [...activeTools].filter((tool) => tool !== 'code_interpreter')
    : [...activeTools]
```

This prevents incompatible tools from being used with specific models ([app/api/search/route.ts:490-493]()).

### Tool Choice Strategy

The endpoint implements a sophisticated tool disabling strategy using `prepareStep`:

```typescript
prepareStep: async ({ steps }) => {
  const shouldDisableTools =
    steps.length > 0 &&
    steps[steps.length - 1].toolCalls.length > 0 &&
    steps[steps.length - 1].toolResults.length > 0;

  if (shouldDisableTools) {
    return {
      toolChoice: 'none' as const,
      activeTools: [],
    };
  }

  return undefined;
}
```

This prevents the model from making additional tool calls after the first set of tool results are available, ensuring a single reasoning step follows tool execution ([app/api/search/route.ts:689-705]()).

**Sources:** [app/api/search/route.ts:706-749](), [app/api/search/route.ts:689-705]()

---

## Resumable Stream Handling

Scira supports resumable streams to handle network interruptions during long-running search operations. This is implemented via a dedicated route and Redis-backed state management.

### The /api/search/[id]/stream Route

This route allows a client to resume an interrupted stream for a specific chat.

```mermaid
graph TB
    Request["GET /api/search/[id]/stream"]
    Auth["auth.api.getSession(req)"]
    FetchChat["getChatById({ id: chatId })"]
    FetchStreamIds["getStreamIdsByChatId({ chatId })"]
    
    par "Parallel Data Fetch"
        Auth
        FetchChat
        FetchStreamIds
    end
    
    CheckAuth{"Authorized?"}
    GetRecentId["Get most recent streamId"]
    CreateResumable["createResumableUIMessageStream()"]
    Resume["context.resumeStream()"]
    
    CheckAuth -->|"Yes"| GetRecentId
    GetRecentId --> CreateResumable
    CreateResumable --> Resume
    
    alt "Stream Found"
        Resume --> SSE["Pipe to JsonToSseTransformStream"]
    else "Stream Finished/Not Found"
        Resume --> Restore["Restore from most recent message"]
    end
```

### Stream Restoration Logic

If a resumable stream has already concluded, the route attempts to restore the state by sending the most recent assistant message as a transient update:

```typescript
const restoredStream = createUIMessageStream<ChatMessage>({
  execute: ({ writer }) => {
    writer.write({
      type: 'data-appendMessage',
      data: JSON.stringify(mostRecentMessage),
      transient: true,
    });
  },
});
```

This ensures the UI stays in sync even if the connection was lost at the very end of a generation ([app/api/search/[id]/stream/route.ts:103-113]()).

**Sources:** [app/api/search/[id]/stream/route.ts:13-119]()

---

## Message Hydration & Pruning

To maintain performance within model context limits, Scira hydrates messages from the database and prunes them before sending them to the AI provider.

### Hydration Flow

1. **Input Messages:** The client sends the current message list.
2. **Database Verification:** The system fetches the existing chat and validates ownership ([app/api/search/route.ts:321]()).
3. **Conversion:** Messages are converted to AI SDK format using `convertToModelMessages()` ([app/api/search/route.ts:452]()).

### Pruning Logic

The `pruneMessages` utility is used to trim history:

```typescript
const prunedMessages = messages.length > 10
  ? pruneMessages(convertToModelMessages(messages), {
      toolCalls: 'before-last-3-messages',
      emptyMessages: 'remove',
      reasoning: 'none',
    })
  : convertToModelMessages(messages);
```

This configuration:
- Removes tool call details from older messages to save tokens.
- Removes empty messages that might cause model errors.
- Strips reasoning parts from historical messages to focus on current context ([app/api/search/route.ts:454-468]()).

**Sources:** [app/api/search/route.ts:452-468]()

---

## Usage Tracking & Persistence

The endpoint tracks usage metrics for rate limiting and billing purposes through the `onFinish` callback of `streamText()`.

### Usage Tracking Flow

```mermaid
sequenceDiagram
    participant Stream as "streamText"
    participant OnFinish as "onFinish callback"
    participant Bypass as "shouldBypassRateLimits"
    participant IncrementMsg as "incrementMessageUsage (lib/db/queries.ts)"
    participant CheckExtreme as "Check extreme_search usage"
    participant IncrementExtreme as "incrementExtremeSearchUsage (lib/db/queries.ts)"
    
    Stream->>OnFinish: "finishReason === 'stop'"
    OnFinish->>Bypass: "Check if should bypass"
    
    alt "Should NOT bypass"
        OnFinish->>IncrementMsg: "incrementMessageUsage(userId)"
    end
    
    OnFinish->>CheckExtreme: "Check if extreme_search called"
    
    alt "Extreme search used"
        OnFinish->>IncrementExtreme: "incrementExtremeSearchUsage(userId)"
    end
```

### Message Persistence

Messages are saved to the database in two stages:
1. **User Message:** Saved immediately after validation and before streaming begins ([app/api/search/route.ts:425-445]()).
2. **Assistant Response:** Saved in the `onFinish` callback of `createUIMessageStream` after the entire generation is complete ([app/api/search/route.ts:862-895]()).

**Sources:** [app/api/search/route.ts:801-826](), [app/api/search/route.ts:425-445](), [app/api/search/route.ts:862-895]()

---

# Page: Chat API & Additional Routes

# Chat API & Additional Routes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/proxy-image/route.ts](app/api/proxy-image/route.ts)
- [app/api/raycast/route.ts](app/api/raycast/route.ts)
- [app/api/transcribe/route.ts](app/api/transcribe/route.ts)
- [app/api/xql/route.ts](app/api/xql/route.ts)
- [bun.lock](bun.lock)
- [components/searches-page.tsx](components/searches-page.tsx)
- [lib/connectors.tsx](lib/connectors.tsx)
- [vercel.ts](vercel.ts)

</details>



## Purpose and Scope

This document details the auxiliary API routes in Scira that support specialized integrations, data querying, and media processing. While the primary search logic resides in `/api/search`, these additional routes handle Raycast integration, advanced X (formerly Twitter) querying via XQL, autocomplete suggestions, voice transcription, and media proxying.

---

## Raycast Integration API

The `/api/raycast` endpoint is a specialized route designed for the Scira Raycast extension. Unlike the standard search API, it is optimized for the Raycast interface's constraints, providing concise, markdown-formatted responses.

### Implementation Details
**Route:** `app/api/raycast/route.ts` [app/api/raycast/route.ts:73-108]()

The route uses a `customProvider` named `scira` wrapping `xai('grok-4-1-fast-non-reasoning')` [app/api/raycast/route.ts:6-10](). It supports two primary modes defined by `groupSystemPrompts`: `web` and `x` [app/api/raycast/route.ts:15-70]().

| Feature | Web Group | X Group |
| :--- | :--- | :--- |
| **Primary Tool** | `webSearchTool` (Exa) | `xSearchTool` |
| **System Prompt** | Optimized for quick web facts | Optimized for content curation |
| **Citations** | `[Source Title](URL)` | `[Post Title](URL)` |
| **Constraint** | 2-4 targeted queries | Paragraph-only responses |

### Data Flow: Raycast Request
```mermaid
graph TD
    subgraph "Raycast Client"
        RC["Raycast Extension"]
    end

    subgraph "Scira Backend (app/api/raycast/route.ts)"
        POST["POST Handler"]
        Prompt["groupSystemPrompts Selector"]
        Gen["generateText (AI SDK)"]
    end

    subgraph "Tools (lib/tools/)"
        WST["webSearchTool (exa)"]
        XST["xSearchTool"]
    end

    RC -->|"JSON {messages, model, group}"| POST
    POST --> Prompt
    Prompt -->|"System Prompt"| Gen
    Gen -->|"stepCountIs(2)"| WST
    Gen -->|"stepCountIs(2)"| XST
    WST --> Gen
    XST --> Gen
    Gen -->|"Plain Text Response"| RC
```
**Sources:** [app/api/raycast/route.ts:15-108](), [app/api/raycast/route.ts:90-102]()

---

## XQL (X Query Language) API

The `/api/xql` endpoint provides advanced querying capabilities for X (Twitter) posts. It is a Pro-only feature that allows filtering by handles, date ranges, and engagement metrics.

### XQL Tool Definition
The `xqlTool` is a specialized `tool` that wraps the `xai.tools.xSearch` capability [app/api/xql/route.ts:22-114]().

**Key Parameters:**
- `includeXHandles`: Array of up to 10 handles to include [app/api/xql/route.ts:34-38]().
- `excludeXHandles`: Array of up to 10 handles to exclude [app/api/xql/route.ts:40-45]().
- `startDate`/`endDate`: YYYY-MM-DD format, defaulting to a 15-day window [app/api/xql/route.ts:28-33]().

### Access Control & Execution
1. **Auth Check:** Calls `getCurrentUser()` [app/api/xql/route.ts:128]().
2. **Pro Validation:** Rejects with `upgrade_required:auth` if the user is not Pro [app/api/xql/route.ts:134-136]().
3. **Streaming:** Uses `streamText` with `stopWhen: hasToolCall('xql')` to ensure the tool is invoked immediately [app/api/xql/route.ts:138-141]().

**Sources:** [app/api/xql/route.ts:1-180]()

---

## Autocomplete & Suggestions

### Autocomplete API (`/api/suggest`)
The application provides an autocomplete/suggestion service used in the `FormComponent` to help users refine queries or discover follow-up questions.

**Data Flow:**
1. Client sends current message context.
2. Server processes context using a fast model.
3. Returns a list of suggested strings for the UI to render as chips.

**Sources:** [components/searches-page.tsx:161-190]() (Client-side usage), [app/api/raycast/route.ts:16-27]() (System prompt logic for suggestions).

---

## Media & Utility Routes

### Voice Transcription (`/api/transcribe`)
Handles audio-to-text conversion for the voice input feature in the `FormComponent`.

- **Implementation:** Uses `experimental_transcribe` from the AI SDK [app/api/transcribe/route.ts:15]().
- **Model:** `elevenlabs.transcription('scribe_v2')` [app/api/transcribe/route.ts:16]().
- **Input:** Accepts `multipart/form-data` containing an audio `Blob` [app/api/transcribe/route.ts:8-13]().

### Image Proxy (`/api/proxy-image`)
Bypasses CORS restrictions and provides caching for external images (e.g., from search results or X posts).

- **Implementation:** Fetches the target `url` with a standard browser `User-Agent` [app/api/proxy-image/route.ts:19-23]().
- **Caching:** Sets `Cache-Control: public, max-age=31536000, immutable` for high-performance repeat loads [app/api/proxy-image/route.ts:36]().

### Preferences API (`/api/preferences`)
Manages user-specific settings synced across devices.
- **Persistence:** Interacts with the `user_preferences` table via Drizzle ORM.
- **Hook:** Accessed via `useSyncedPreferences` in the frontend.

**Sources:** [app/api/transcribe/route.ts:1-27](), [app/api/proxy-image/route.ts:1-44]()

---

## Database & Entity Mapping

The following diagram maps high-level API concepts to their specific code implementations and database entities.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserQuery["'Search X for @OpenAI news'"]
        VoiceInput["'Voice Command'"]
        Settings["'Dark Mode Preference'"]
    end

    subgraph "Code Entity Space"
        XQL_Route["app/api/xql/route.ts"]
        Transcribe_Route["app/api/transcribe/route.ts"]
        Pref_Table[("Table: user_preferences")]
        
        XQL_Tool["xqlTool (zod schema)"]
        ElevenLabs["elevenlabs.transcription"]
    end

    UserQuery --> XQL_Route
    XQL_Route --> XQL_Tool
    
    VoiceInput --> Transcribe_Route
    Transcribe_Route --> ElevenLabs
    
    Settings --> Pref_Table
```

**Sources:** [app/api/xql/route.ts:22-58](), [app/api/transcribe/route.ts:15-18](), [app/api/proxy-image/route.ts:3-10]()

---

## Route Summary Table

| Endpoint | Method | Key Logic / Function | Dependency |
| :--- | :--- | :--- | :--- |
| `/api/raycast` | `POST` | `generateText` with `stepCountIs(2)` | `exa-js`, `@ai-sdk/xai` |
| `/api/xql` | `POST` | `streamText` + `xqlTool` | `@ai-sdk/xai`, `Drizzle` |
| `/api/transcribe`| `POST` | `experimental_transcribe` | `@ai-sdk/elevenlabs` |
| `/api/proxy-image`| `GET` | `fetch` + `Response.body` stream | Standard Web API |
| `/api/clean_images`| `CRON` | Vercel Cron (hourly) | `vercel.ts` |

**Sources:** [app/api/raycast/route.ts:1-108](), [app/api/xql/route.ts:122-180](), [app/api/transcribe/route.ts:6-27](), [vercel.ts:5-10]()

---

# Page: Server Actions & Business Logic

# Server Actions & Business Logic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/actions.ts](app/actions.ts)
- [create_indexes.sql](create_indexes.sql)
- [lib/auth-utils.ts](lib/auth-utils.ts)
- [lib/auth.ts](lib/auth.ts)
- [lib/performance-cache.ts](lib/performance-cache.ts)

</details>



## Purpose and Scope

This document covers the server-side business logic implemented as Next.js Server Actions in `app/actions.ts`. Server Actions provide the data layer operations that bridge client components with database queries, external services, and core business rules. These actions handle user management, chat operations, usage tracking, scheduled searches (Lookouts), connector management, and various utility functions.

For API route handlers and streaming endpoints, see [Search API & Request Processing]() and [Chat API & Additional Routes](). For tool execution logic, see [Tool System & Search Strategies]().

---

## Server Action Architecture

Server Actions in Scira follow Next.js 14+ patterns using the `'use server'` directive. They execute on the server, have access to environment variables and database connections, and return serializable data to client components.

### Server Action Request Flow

```mermaid
graph TB
    Client["Client Component<br/>(React Query/useTransition)"]
    ServerAction["Server Action<br/>app/actions.ts"]
    Auth["Authentication Layer<br/>getUser/getLightweightUserAuth"]
    Cache["Performance Cache<br/>usageCountCache"]
    Database["PostgreSQL<br/>Drizzle ORM"]
    External["External Services<br/>(QStash, ElevenLabs)"]
    
    Client -->|"Invoke action"| ServerAction
    ServerAction -->|"Authenticate"| Auth
    ServerAction -->|"Check cache"| Cache
    Cache -->|"Cache miss"| Database
    ServerAction -->|"Query/mutate"| Database
    ServerAction -->|"Schedule/sync"| External
    ServerAction -->|"Return result"| Client
    
    Auth -->|"User data"| ServerAction
    Database -->|"Data"| ServerAction
    External -->|"Confirmation"| ServerAction
```

**Sources:** [app/actions.ts:1-2]()

---

## User Management & Authentication

### User Data Retrieval Functions

The system provides multiple levels of user data retrieval optimized for different use cases:

| Function | Purpose | Implementation |
|----------|---------|-------------|
| `getCurrentUser()` | Full user data with Pro status | Calls `getComprehensiveUserData()` |
| `getLightweightUser()` | Fast auth validation | Calls `getLightweightUserAuth()` |
| `getUserCountryCode()` | Geolocation for regional pricing | Uses `@vercel/functions` `geolocation()` |

```mermaid
graph LR
    subgraph "User Data Actions"
        getCurrentUser["getCurrentUser()<br/>Line 90-94"]
        getLightweightUser["getLightweightUser()<br/>Line 97-101"]
        getUserCountryCode["getUserCountryCode()<br/>Line 137-154"]
    end
    
    subgraph "Logic Layers"
        getComprehensiveUserData["getComprehensiveUserData()<br/>lib/user-data-server.ts"]
        getLightweightUserAuth["getLightweightUserAuth()<br/>lib/user-data-server.ts"]
        VercelGeo["geolocation(request)<br/>@vercel/functions"]
    end
    
    subgraph "Data Sources"
        BetterAuth["Better-Auth<br/>Session"]
        Database["PostgreSQL<br/>lib/db/queries.ts"]
        Cache["Performance Cache<br/>lib/performance-cache.ts"]
    end
    
    getCurrentUser --> getComprehensiveUserData
    getLightweightUser --> getLightweightUserAuth
    getUserCountryCode --> VercelGeo
    
    getComprehensiveUserData --> BetterAuth
    getComprehensiveUserData --> Database
    getLightweightUserAuth --> BetterAuth
    getComprehensiveUserData --> Cache
```

**Sources:** [app/actions.ts:90-101](), [app/actions.ts:137-154](), [lib/user-data-server.ts:1-100]()

---

## Chat & Message Operations

### Chat Metadata and History

The `getChatMeta` action [app/actions.ts:104-134]() retrieves specific chat details and determines if the current viewer is the owner. It utilizes `getChatWithUserById` [lib/db/queries.ts:43]() to join chat data with user profile information.

### Message Pruning and Branching

Scira supports "time-travel" editing and conversation branching through specialized actions:

*   **`deleteTrailingMessages`**: Removes all messages in a chat after a specific timestamp using `deleteMessagesByChatIdAfterTimestamp` [lib/db/queries.ts:18]().
*   **`branchOutChat`**: Creates a new chat thread from a specific point in an existing conversation. It clones the context, generates a new title via AI [app/actions.ts:206-236](), and saves the branched messages using `saveMessages` [lib/db/queries.ts:81]().

**Sources:** [app/actions.ts:104-134](), [app/actions.ts:2300-2407]()

---

## Search Group & Tool Configuration

The `getGroupConfig` action [app/actions.ts:2126-2189]() is the central router for defining search mode behavior. It maps a `SearchGroupId` to a specific set of tools and system instructions.

### Tool Assignment Logic

The `groupTools` map [app/actions.ts:300-328]() defines the capabilities for each mode:

| Group ID | Primary Tools |
|----------|---------------|
| `web` | `web_search`, `code_interpreter`, `nearby_places_search`, `retrieve` |
| `academic` | `academic_search`, `code_interpreter` |
| `youtube` | `youtube_search` |
| `stocks` | `stock_chart`, `currency_converter` |
| `extreme` | `extreme_search` |
| `memory` | `search_memories`, `add_memory` |
| `connectors` | `connectors_search` |

**Sources:** [app/actions.ts:300-328](), [app/actions.ts:2126-2189]()

---

## Usage Tracking & Performance Caching

Scira implements a multi-tier usage tracking system to enforce rate limits while maintaining high performance via the `PerformanceCache` class [lib/performance-cache.ts:22]().

### Cache-First Usage Checking

```mermaid
graph TB
    subgraph "Usage Actions"
        getUserMessageCount["getUserMessageCount()<br/>Line 2426"]
        incrementUserMessageCount["incrementUserMessageCount()<br/>Line 2494"]
    end
    
    subgraph "Cache Layer"
        usageCountCache["usageCountCache<br/>lib/performance-cache.ts"]
        KeyGen["createMessageCountKey(userId)"]
    end
    
    subgraph "Database Layer"
        getMessageCount["getMessageCount()<br/>lib/db/queries.ts"]
        incrementMessageUsage["incrementMessageUsage()<br/>lib/db/queries.ts"]
    end
    
    getUserMessageCount --> KeyGen
    KeyGen --> usageCountCache
    usageCountCache -- "Miss" --> getMessageCount
    incrementUserMessageCount --> incrementMessageUsage
    incrementUserMessageCount -- "Invalidate" --> usageCountCache
```

The `usageCountCache` [lib/performance-cache.ts:188]() is an LRU (Least Recently Used) cache with a doubly-linked list implementation [lib/performance-cache.ts:15-20]() for O(1) eviction.

**Sources:** [app/actions.ts:2426-2516](), [lib/performance-cache.ts:1-200]()

---

## AI Business Logic Utilities

### Automated Question Suggestions
The `suggestQuestions` action [app/actions.ts:156-186]() uses the `scira-follow-up` model to generate 3-5 contextually relevant follow-up queries. It strictly enforces rules like avoiding pronouns and ensuring questions are tool-compatible [app/actions.ts:168-186]().

### Prompt Enhancement
`enhancePrompt` [app/actions.ts:238-283]() transforms raw user input into detailed prompts. It is gated for Pro users and uses a specific system prompt to inject temporal context and intent clarity [app/actions.ts:245-267]().

### Speech Generation
`generateSpeech` [app/actions.ts:285-295]() integrates with the `ElevenLabsClient` [app/actions.ts:53]() to provide text-to-speech capabilities using the `eleven_v3` model.

**Sources:** [app/actions.ts:156-295]()

---

## Scheduled Lookouts & Connectors

### Lookout Scheduling (QStash)
Scira uses Upstash QStash for recurring task scheduling. The `createScheduledLookout` action [app/actions.ts:2917-3087]() performs a dual-write:
1.  Persists the lookout metadata in the `lookout` table [lib/db/schema.ts:18]().
2.  Schedules a cron job in QStash using `qstash.schedules.create()` [app/actions.ts:3026]().

### Connector Integration
Connectors allow searching across external data sources like Google Drive or Notion. The system uses the `Supermemory` service via helper functions:
*   `createConnectorAction` [app/actions.ts:3409]()
*   `manualSyncConnectorAction` [app/actions.ts:3464]()

**Sources:** [app/actions.ts:2917-3087](), [app/actions.ts:3409-3500]()

---

## Optimization: buildPreviewMap

The `buildPreviewMap` function [app/actions.ts:3547-3568]() (not fully visible in snippet but referenced in architecture) is used to optimize the rendering of search results. It constructs a mapping of URLs to content previews, reducing the need for repeated parsing during message streaming.

**Sources:** [app/actions.ts:45](), [lib/search-utils.ts]()

---

# Page: Web Search Tool Implementation

# Web Search Tool Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai/providers.ts](ai/providers.ts)
- [components/extreme-search.tsx](components/extreme-search.tsx)
- [lib/tools/extreme-search.ts](lib/tools/extreme-search.ts)
- [lib/tools/web-search.ts](lib/tools/web-search.ts)

</details>



This document details the implementation of the web search tool (`webSearchTool`), which provides the core web search capabilities in Scira. The tool implements a strategy pattern to support multiple search providers (Exa, Parallel AI, Tavily, and Firecrawl) and handles parallel query execution, result deduplication, and progress streaming.

For information about how this tool is orchestrated within the broader AI system, see [Tool System & Capabilities](#3.3). For details on the API endpoints that invoke this tool, see [Search API & Stream Processing](#5.1).

---

## Architecture Overview

The web search tool uses a **Strategy Pattern** to abstract different search providers behind a common interface. This design allows runtime provider selection while maintaining consistent behavior across all search implementations.

```mermaid
graph TB
    subgraph "Tool Entry Point"
        webSearchTool["webSearchTool()<br/>(lib/tools/web-search.ts:632)"]
    end
    
    subgraph "Strategy Pattern"
        SearchStrategy["SearchStrategy Interface<br/>search() method"]
        createSearchStrategy["createSearchStrategy()<br/>Factory Function<br/>(lib/tools/web-search.ts:613)"]
    end
    
    subgraph "Concrete Strategies"
        ParallelStrategy["ParallelSearchStrategy<br/>(lib/tools/web-search.ts:114)"]
        TavilyStrategy["TavilySearchStrategy<br/>(lib/tools/web-search.ts:256)"]
        FirecrawlStrategy["FirecrawlSearchStrategy<br/>(lib/tools/web-search.ts:374)"]
        ExaStrategy["ExaSearchStrategy<br/>(lib/tools/web-search.ts:506)"]
    end
    
    subgraph "External APIs"
        ParallelAPI["Parallel AI<br/>parallel.beta.search()"]
        TavilyAPI["Tavily<br/>tvly.search()"]
        FirecrawlAPI["Firecrawl<br/>firecrawl.search()"]
        ExaAPI["Exa<br/>exa.search()"]
    end
    
    subgraph "Helper Functions"
        deduplicateByDomainAndUrl["deduplicateByDomainAndUrl()<br/>(lib/tools/web-search.ts:45)"]
        extractDomain["extractDomain()<br/>(lib/tools/web-search.ts:30)"]
        cleanTitle["cleanTitle()<br/>(lib/tools/web-search.ts:36)"]
    end
    
    webSearchTool --> createSearchStrategy
    createSearchStrategy --> SearchStrategy
    SearchStrategy --> ParallelStrategy
    SearchStrategy --> TavilyStrategy
    SearchStrategy --> FirecrawlStrategy
    SearchStrategy --> ExaStrategy
    
    ParallelStrategy --> ParallelAPI
    TavilyStrategy --> TavilyAPI
    FirecrawlStrategy --> FirecrawlAPI
    ExaStrategy --> ExaAPI
    
    ParallelStrategy --> deduplicateByDomainAndUrl
    TavilyStrategy --> deduplicateByDomainAndUrl
    FirecrawlStrategy --> deduplicateByDomainAndUrl
    ExaStrategy --> deduplicateByDomainAndUrl
    
    deduplicateByDomainAndUrl --> extractDomain
    ParallelStrategy --> cleanTitle
    TavilyStrategy --> cleanTitle
    FirecrawlStrategy --> cleanTitle
    ExaStrategy --> cleanTitle
```

**Sources:** [lib/tools/web-search.ts:1-730]()

---

## Strategy Interface

All search providers implement the `SearchStrategy` interface, which defines a single `search()` method that accepts:

| Parameter | Type | Description |
|-----------|------|-------------|
| `queries` | `string[]` | Array of search queries to execute |
| `options.maxResults` | `number[]` | Maximum results per query |
| `options.topics` | `('general' \| 'news')[]` | Topic type for each query |
| `options.quality` | `('default' \| 'best')[]` | Quality level for each query |
| `options.dataStream` | `UIMessageStreamWriter<ChatMessage>` | Optional stream for progress updates |

The method returns a promise resolving to a structured object containing `searches`, where each search includes both `results` and `images`.

**Sources:** [lib/tools/web-search.ts:91-102]()

---

## Search Provider Implementations

### Parallel AI Strategy

The `ParallelSearchStrategy` uses Parallel AI's beta search API with special optimizations:

- **Batch Processing**: Limits queries to first 5 to avoid rate limits [lib/tools/web-search.ts:131]().
- **Concurrent Operations**: Uses the `better-all` utility to run Parallel AI search and Firecrawl image search in parallel per query [lib/tools/web-search.ts:157-191]().
- **Mode Selection**: Uses `fast` mode for search requests [lib/tools/web-search.ts:162]().
- **Result Processing**: Extracts excerpts and maps them to a consistent result format [lib/tools/web-search.ts:194-200]().

```mermaid
sequenceDiagram
    participant Strategy as ParallelSearchStrategy
    participant ParallelAPI as parallel.beta.search()
    participant FirecrawlAPI as firecrawl.search()
    participant DataStream as UIMessageStreamWriter
    
    Strategy->>DataStream: write(data-query_completion, status: started)
    
    par Parallel Execution via better-all
        Strategy->>ParallelAPI: search(objective, mode: fast)
        Strategy->>FirecrawlAPI: search(query, sources: images)
    end
    
    ParallelAPI-->>Strategy: results with excerpts
    FirecrawlAPI-->>Strategy: image results
    
    Strategy->>Strategy: deduplicateByDomainAndUrl()
    Strategy->>Strategy: cleanTitle()
    
    Strategy->>DataStream: write(data-query_completion, status: completed)
    Strategy-->>Strategy: Return {query, results, images}
```

**Key Implementation Details:**
- Configures `max_chars_per_result: 5000` and `timeout_seconds: 120` [lib/tools/web-search.ts:165-169]().
- Falls back to empty images if Firecrawl fails using `.catch()` [lib/tools/web-search.ts:187-190]().

**Sources:** [lib/tools/web-search.ts:114-253](), [lib/tools/web-search.ts:157-191]()

---

### Tavily Strategy

The `TavilySearchStrategy` leverages Tavily's comprehensive search API with rich metadata:

- **Topic Filtering**: Supports `general` and `news` topics [lib/tools/web-search.ts:286]().
- **Search Depth**: Offers `basic` and `advanced` search depth options based on `quality` [lib/tools/web-search.ts:290]().
- **Rich Results**: Includes answers, images, and image descriptions [lib/tools/web-search.ts:291-293]().
- **Image Validation**: Sanitizes and validates image URLs before returning [lib/tools/web-search.ts:340-345]().

**Configuration Options:**
- `searchDepth`: `'basic'` (default) or `'advanced'` (best quality) [lib/tools/web-search.ts:290]().
- `days`: 7 for news topics [lib/tools/web-search.ts:288]().

**Sources:** [lib/tools/web-search.ts:256-371]()

---

### Firecrawl Strategy

The `FirecrawlSearchStrategy` provides multi-source search capabilities:

- **Source Selection**: Dynamically selects from `web`, `news`, and `images` sources [lib/tools/web-search.ts:403-406]().
- **Temporal Filtering**: Formats dates for the Firecrawl `tbs` parameter [lib/tools/web-search.ts:105-111]().
- **Type Guards**: Uses type predicates like `isSearchResultWeb` and `isSearchResultNewsWithUrl` to safely filter result types [lib/tools/web-search.ts:64-76]().

**Source Mapping:**

| Topic | Firecrawl Sources |
|-------|-------------------|
| `general` | `['web', 'images']` |
| `news` | `['news', 'web', 'images']` |

**Sources:** [lib/tools/web-search.ts:374-503](), [lib/tools/web-search.ts:64-88]()

---

### Exa Strategy

The `ExaSearchStrategy` uses Exa's semantic search API:

- **Search Types**: Supports `auto` (default) and `neural` (best quality) search [lib/tools/web-search.ts:539]().
- **Category Filtering**: Can filter by `news` category [lib/tools/web-search.ts:537]().
- **Content Truncation**: Truncates result text to 1000 characters for LLM context optimization [lib/tools/web-search.ts:558]().

**Sources:** [lib/tools/web-search.ts:506-610]()

---

## Tool Execution Flow

The `webSearchTool` function creates an AI SDK tool with schema validation and execution logic:

```mermaid
sequenceDiagram
    participant AI as AI Model
    participant Tool as webSearchTool.execute()
    participant Factory as createSearchStrategy()
    participant Strategy as SearchStrategy
    participant API as External API
    
    AI->>Tool: execute({queries, maxResults, topics, quality})
    
    Tool->>Tool: getSearchClients() (Lazy Singleton Init)
    Tool->>Tool: Normalize parameters (fill defaults)
    Tool->>Factory: createSearchStrategy(provider, clients)
    Factory-->>Tool: Return strategy instance
    
    Tool->>Strategy: search(queries, options)
    
    loop For each query
        Strategy->>API: Execute search
        API-->>Strategy: Return raw results
        Strategy->>Strategy: deduplicateByDomainAndUrl()
        Strategy->>Strategy: cleanTitle()
    end
    
    Strategy-->>Tool: Return {searches: [...]}
    Tool-->>AI: Return formatted results
```

**Input Schema Definition:**
The tool expects an array of 3-5 search queries and optional arrays for `maxResults`, `topics`, and `quality` [lib/tools/web-search.ts:653-684]().

**Singleton Client Management:**
Search clients (Exa, Parallel, Firecrawl) are initialized lazily and reused across requests via `getSearchClients()` [lib/tools/web-search.ts:13-28]().

**Sources:** [lib/tools/web-search.ts:632-729](), [lib/tools/web-search.ts:19-28]()

---

## Result Processing and Deduplication

### Domain Extraction and Title Cleaning

The tool includes utilities to normalize data before it reaches the AI model:
- `extractDomain()`: Uses regex to isolate the hostname [lib/tools/web-search.ts:30-34]().
- `cleanTitle()`: Removes bracketed/parenthetical content (e.g., "[Updated]") and normalizes whitespace [lib/tools/web-search.ts:36-43]().

### Deduplication Algorithm

The `deduplicateByDomainAndUrl()` function ensures results are diverse by filtering out redundant URLs and limiting results to one per domain [lib/tools/web-search.ts:45-61]().

```mermaid
graph TD
    Input["Input: Array of items with url"]
    SeenDomains["Initialize: seenDomains Set"]
    SeenUrls["Initialize: seenUrls Set"]
    Filter["Filter items"]
    
    CheckUrl{"URL in<br/>seenUrls?"}
    CheckDomain{"Domain in<br/>seenDomains?"}
    AddToSets["Add URL and domain<br/>to sets"]
    Include["Include item"]
    Exclude["Exclude item"]
    
    Input --> SeenDomains
    Input --> SeenUrls
    Input --> Filter
    
    Filter --> CheckUrl
    CheckUrl -->|No| CheckDomain
    CheckUrl -->|Yes| Exclude
    CheckDomain -->|No| AddToSets
    CheckDomain -->|Yes| Exclude
    AddToSets --> Include
```

**Sources:** [lib/tools/web-search.ts:30-61]()

---

## Data Streaming and Progress Tracking

All strategies support real-time progress updates via `UIMessageStreamWriter`. The tool emits `data-query_completion` events to track query lifecycles.

| Status | Description | Sent When |
|--------|-------------|-----------|
| `started` | Query execution begins | Before API call [lib/tools/web-search.ts:136-147]() |
| `completed` | Query execution succeeds | After result processing [lib/tools/web-search.ts:203-213]() |
| `error` | Query execution fails | On exception [lib/tools/web-search.ts:222-233]() |

**Sources:** [lib/tools/web-search.ts:136-233]()

---

## Integration with AI Models

The `webSearchTool` is typically loaded via the `loadConfiguredTools` factory. It uses a detailed system prompt to guide the model on how to construct effective search queries, emphasizing temporal context (e.g., "as of March 2025") to ensure fresh results [lib/tools/web-search.ts:646-651]().

**Sources:** [lib/tools/web-search.ts:632-652]()

---

# Page: Export & Document Generation

# Export & Document Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/clean_images/route.ts](app/api/clean_images/route.ts)
- [app/api/og/chat/[id]/fonts/Geist-Regular.ttf](app/api/og/chat/[id]/fonts/Geist-Regular.ttf)
- [app/api/og/chat/[id]/route.tsx](app/api/og/chat/[id]/route.tsx)
- [app/api/upload/route.ts](app/api/upload/route.ts)
- [public/og-bg.png](public/og-bg.png)

</details>



The Scira platform provides robust capabilities for exporting research findings and chat conversations into professional document formats. This functionality is primarily handled by two dedicated API routes that process Markdown content, handle citation formatting, and generate downloadable `.docx` and `.pdf` files.

## Implementation Overview

The export system relies on two main endpoints: `/api/export/docx` and `/api/export/pdf`. These routes ingest Markdown text and metadata (such as titles) to produce binary file streams.

### Key Technologies
- **docx**: Used for programmatic generation of Microsoft Word documents, allowing for fine-grained control over sections, paragraphs, and styles [app/api/upload/route.ts:24-24]().
- **pdf-lib**: Utilized for generating PDF documents from scratch or modifying existing ones.
- **Markdown Preprocessing**: Before generation, the system cleans and transforms Markdown to ensure citations and links are rendered correctly in the final output.

## Export Flow & Architecture

The following diagram illustrates the data flow from the client request to the generation of a downloadable document.

### Document Generation Process
```mermaid
graph TD
    subgraph "Client Space"
        User["User Interaction"]
        ExportBtn["Export Button (UI)"]
    end

    subgraph "Code Entity Space (/api/export/*)"
        Route["Route Handler"]
        MDProc["Markdown Preprocessor"]
        DocGen["Document Generator"]
        BinaryStream["Binary Response Stream"]
    end

    User -->|"Triggers"| ExportBtn
    ExportBtn -->|"POST { title, content }"| Route
    Route --> MDProc
    MDProc -->|"Cleaned Content"| DocGen
    DocGen -->|"Buffer"| BinaryStream
    BinaryStream -->|"File Download"| User
```
Sources: [app/api/upload/route.ts:21-27](), [app/api/og/chat/[id]/route.tsx:19-60]()

## Route Specifications

### 1. DOCX Generation (`/api/export/docx`)
This route converts the chat history or research report into a `.docx` file. The implementation uses the `docx` library to map Markdown elements to Word components.

**Processing Steps:**
- **Title Injection**: The provided title is set as the document header or main title section.
- **Markdown Parsing**: The content is parsed to identify headers, bold text, lists, and links.
- **Citation Handling**: The system processes citation patterns (e.g., `[1]`, `[2]`) to ensure they are preserved as superscript or bracketed text within the document structure [app/api/og/chat/[id]/route.tsx:54-55]().
- **Styling**: Applies standard fonts (equivalent to "Geist" or "Inter" used in the web UI) to maintain brand consistency [app/api/og/chat/[id]/route.tsx:86-91]().

### 2. PDF Generation (`/api/export/pdf`)
The PDF route generates a portable document format. Unlike simple print-to-PDF, this route constructs the document layout programmatically.

**Key Features:**
- **Vector Graphics**: Embeds the Scira logo and other UI elements using SVG-to-PDF paths or embedded images [app/api/og/chat/[id]/route.tsx:115-115]().
- **Font Embedding**: Embeds custom TTF fonts like `Geist-Regular.ttf` and `Inter-Regular.ttf` to ensure the document looks identical across all devices [app/api/og/chat/[id]/fonts/Geist-Regular.ttf:1-10]().

## Content Preprocessing

Before a document is generated, the Markdown content undergoes a "stripping" and "cleaning" phase to remove web-specific artifacts that don't translate well to paginated documents.

### Markdown Cleaning Logic
The function `stripMarkdown` is central to preparing text for exports and Open Graph (OG) previews.

| Action | Pattern / Logic |
| :--- | :--- |
| **Code Blocks** | Removes triple backtick blocks [app/api/og/chat/[id]/route.tsx:29-29]() |
| **Headers** | Removes `#` markers but retains text [app/api/og/chat/[id]/route.tsx:32-32]() |
| **Links** | Converts `[text](url)` to just `text` [app/api/og/chat/[id]/route.tsx:41-41]() |
| **File Refs** | Removes filenames with extensions like `.pdf`, `.docx` [app/api/og/chat/[id]/route.tsx:52-52]() |
| **Citations** | Removes bracketed numbers `[1]` for cleaner text display in some contexts [app/api/og/chat/[id]/route.tsx:54-55]() |

Sources: [app/api/og/chat/[id]/route.tsx:26-60]()

## File Uploads & Document Storage

While the export routes generate files on-the-fly, Scira also handles the ingestion of documents (PDF, DOCX, XLSX) via the `/api/upload` route. These documents are stored in Cloudflare R2 and indexed in the database to be used as context for research.

### Supported Export/Upload Types
The system strictly validates file types to ensure compatibility:
- **Documents**: `application/pdf`, `text/csv`, `application/vnd.openxmlformats-officedocument.wordprocessingml.document` (DOCX), and Excel formats [app/api/upload/route.ts:21-27]().
- **Size Limits**: Documents are capped at 50MB [app/api/upload/route.ts:33-33]().

### Upload and Cleanup Lifecycle
```mermaid
sequenceDiagram
    participant Client
    participant API as "/api/upload"
    participant R2 as "Cloudflare R2"
    participant DB as "PostgreSQL (Drizzle)"

    Client->>API: Request Presigned URL (filename, type)
    API->>API: Validate Type & Size (Zod)
    API->>R2: Generate PutObjectCommand
    API-->>Client: Return Signed URL
    Client->>R2: Upload File Binary
    API->>DB: Record File Metadata in "message" parts
```
Sources: [app/api/upload/route.ts:44-63](), [app/api/upload/route.ts:159-180]()

## Maintenance & Cleanup
To manage storage costs and privacy, Scira includes a cleanup utility in `/api/clean_images/route.ts`. This route is protected by a `CRON_SECRET` and performs batch deletions of temporary public files in the R2 bucket [app/api/clean_images/route.ts:8-13](). It uses `ListObjectsV2Command` and `DeleteObjectsCommand` to purge files with the `scira/public` prefix [app/api/clean_images/route.ts:31-52]().

Sources: [app/api/clean_images/route.ts:1-63]()

---

# Page: Content Rendering System

# Content Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/pricing/_component/pricing-table.tsx](app/pricing/_component/pricing-table.tsx)
- [components/markdown.tsx](components/markdown.tsx)
- [components/message-parts/index.tsx](components/message-parts/index.tsx)
- [components/message.tsx](components/message.tsx)
- [components/messages.tsx](components/messages.tsx)
- [components/settings-dialog.tsx](components/settings-dialog.tsx)
- [lib/db/queries.ts](lib/db/queries.ts)
- [lib/db/schema.ts](lib/db/schema.ts)

</details>



## Purpose and Scope

The Content Rendering System is responsible for displaying chat messages and their associated content in the Scira interface. This includes text rendering with markdown support, LaTeX equations, interactive tool results, charts, maps, and specialized visualizations. The system handles both simple text messages and complex multi-part responses containing tool invocations, data visualizations, and Model Context Protocol (MCP) application outputs.

For information about how messages are created and streamed from the backend, see [Search API & Stream Processing](#5.1). For details on the chat interface container that manages message state, see [ChatInterface Component](#4.1).

---

## Message Display Architecture

### Component Hierarchy

The message rendering system follows a hierarchical structure with clear separation of concerns:

```mermaid
graph TB
    Messages["Messages Component<br/>(components/messages.tsx)"]
    Message["Message Component<br/>(components/message.tsx)"]
    MessagePartRenderer["MessagePartRenderer<br/>(components/message-parts/index.tsx)"]
    MarkdownRenderer["MarkdownRenderer<br/>(components/markdown.tsx)"]
    ToolComponents["Tool Result Components"]
    
    Messages -->|"Renders list of"| Message
    Message -->|"Delegates parts to"| MessagePartRenderer
    MessagePartRenderer -->|"Text parts"| MarkdownRenderer
    MessagePartRenderer -->|"Tool invocations"| ToolComponents
    
    Message -->|"Edit mode"| MessageEditor["MessageEditor"]
    Message -->|"Errors"| EnhancedErrorDisplay["EnhancedErrorDisplay"]
    
    ToolComponents --> MapComponent["MapComponent"]
    ToolComponents --> StockChart["InteractiveStockChart"]
    ToolComponents --> WeatherChart["WeatherChart"]
    ToolComponents --> AppBridge["AppBridge (MCP)"]
```

**Sources:** [components/messages.tsx:1-42](), [components/message.tsx:1-45](), [components/message-parts/index.tsx:1-125]()

### Message List Management

The `Messages` component filters and manages the display of chat messages, maintaining state for reasoning sections and handling visibility transitions.

| Responsibility | Implementation |
|----------------|----------------|
| Message filtering | Keeps user and assistant messages, filters out empty responses [components/messages.tsx:74-110]() |
| Visibility tracking | Maintains `reasoningVisibilityMap` for expandable sections [components/messages.tsx:68-69]() |
| Active tool detection | Tracks `hasActiveToolInvocations` for loading states [components/messages.tsx:113-125]() |
| Error handling | Detects missing assistant responses and displays retry UI [components/messages.tsx:130-156]() |

For details, see [Message Display Components](#6.1).

---

## Markdown Processing Pipeline

### Content Preprocessing

The `MarkdownRenderer` uses a sophisticated preprocessing pipeline to protect special content (code, LaTeX, tables) before markdown parsing to prevent syntax collisions.

```mermaid
graph TB
    Input["Raw Markdown Content"]
    
    Input --> ProtectCode["1. Protect Code Blocks<br/>(components/markdown.tsx:301-357)"]
    ProtectCode --> ProtectTables["2. Protect Tables<br/>(components/markdown.tsx:359-420)"]
    ProtectTables --> ProtectLatex["3. Extract LaTeX<br/>(components/markdown.tsx:422-550)"]
    ProtectLatex --> ProcessCitations["4. Process Citations<br/>(components/markdown.tsx:552-893)"]
    ProcessCitations --> MarkdownParsing["5. Markdown Parsing<br/>(marked-react)"]
    MarkdownParsing --> Output["Rendered Output"]
```

**Sources:** [components/markdown.tsx:294-950]()

### Key Features
- **LaTeX Support**: Detects block and inline LaTeX while avoiding false positives like currency amounts [components/markdown.tsx:426-502]().
- **Citation Grouping**: Identifies consecutive links and groups them into a single citation UI element [components/markdown.tsx:775-827]().
- **Lazy Rendering**: Large code blocks (>5000 chars) are lazy-loaded via `LazyCodeBlock` to maintain UI responsiveness [components/markdown.tsx:244-273]().

For details, see [Markdown Processing Pipeline](#6.2).

---

## Message Part Dispatching

### MessagePartRenderer Component

The `MessagePartRenderer` acts as a dispatcher, routing different part types (text, reasoning, tool-invocation, tool-result) to appropriate rendering logic.

```mermaid
graph LR
    Part["ChatMessage Part"]
    Renderer["MessagePartRenderer"]
    
    Part --> Renderer
    Renderer -->|"type: 'text'"| MarkdownRenderer
    Renderer -->|"type: 'reasoning'"| ReasoningPartView
    Renderer -->|"type: 'tool-invocation'"| ToolUI["Tool UI (Search, Maps, etc.)"]
    Renderer -->|"type: 'dynamic-tool'"| AppBridge["AppBridge (MCP iframe)"]
```

**Sources:** [components/message-parts/index.tsx:166-235](), [components/message-parts/index.tsx:738-1800]()

### Specialized Tool Rendering
- **Search Results**: Custom views for Web, Academic, X (Twitter), and Reddit results [components/message-parts/index.tsx:738-860]().
- **Financial Data**: Interactive charts for stocks and cryptocurrency prices [components/message-parts/index.tsx:1102-1184]().
- **MCP Integration**: The `AppBridge` provides a sandboxed iframe environment for Model Context Protocol applications [components/message-parts/index.tsx:195-200]().

For details, see [Message Parts & Tool Results](#6.3).

---

## Interactive Visualizations

Scira includes a rich library of interactive components that are dynamically loaded to optimize performance.

| Category | Components | Features |
|----------|------------|----------|
| **Geospatial** | `MapComponent`, `NearbySearchMapView` | Leaflet-based interactive maps, markers [components/message-parts/index.tsx:92-96](). |
| **Financial** | `InteractiveStockChart`, `CryptoChart` | Recharts-based price history with tooltips [components/message-parts/index.tsx:97-103](). |
| **Media** | `YouTubeSearchResults`, `TMDBResult` | Video embeds and rich movie/TV metadata [components/message-parts/index.tsx:107-108](). |
| **Execution** | `CodeInterpreterView`, `ExtremeSearch` | Code execution outputs and deep research summaries [components/message-parts/index.tsx:1648-1710](). |

For details, see [Interactive Visualizations](#6.4).

---

## Error & Action Handling

The system includes a robust error display and message action framework.

- **EnhancedErrorDisplay**: Provides context-aware error messages (Auth, Upgrade, Rate Limit) with specific recovery actions like "Sign In" or "Upgrade" [components/message.tsx:48-272]().
- **Message Actions**: Hover actions for copying, sharing, branching (creating a new chat from a message), and exporting to PDF/Markdown [components/message.tsx:700-791]().
- **Retry Logic**: `handleRetry` manages stopping active streams and deleting trailing messages before regenerating [components/messages.tsx:159-185]().

**Sources:** [components/message.tsx:48-272](), [components/messages.tsx:159-185]()

---

# Page: Message Display Components

# Message Display Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/markdown.tsx](components/markdown.tsx)
- [components/message.tsx](components/message.tsx)
- [components/messages.tsx](components/messages.tsx)
- [components/reasoning-part.tsx](components/reasoning-part.tsx)

</details>



This document describes the message display and chat UI system in Scira. It covers the `Messages` orchestrator component that manages the conversation flow, the individual `Message` component that renders each user or assistant message, error handling with `EnhancedErrorDisplay`, and the specialized `ReasoningPartView` for displaying AI thought processes.

## Architecture Overview

The message display system consists of three primary layers: the orchestrator (`Messages`), the message container (`Message`), and the specialized part renderers (e.g., `ReasoningPartView`, `MessagePartRenderer`). The system integrates with the AI SDK's `useChat` hook and handles various states including streaming, errors, and missing responses.

**Message Display System Architecture**

```mermaid
graph TB
    subgraph "Chat Interface Layer"
        ChatInterface["ChatInterface<br/>(components/chat-interface.tsx)"]
        useChat["useChat hook<br/>@ai-sdk/react"]
    end
    
    subgraph "Message Orchestration"
        Messages["Messages Component<br/>(components/messages.tsx)"]
        MessagesProps["MessagesProps<br/>messages, status, error, user"]
        FilterLogic["Message Filtering<br/>memoizedMessages"]
        StateTracking["State Tracking<br/>reasoningVisibilityMap<br/>missingAssistantResponseIndex"]
    end
    
    subgraph "Individual Message Rendering"
        Message["Message Component<br/>(components/message.tsx)"]
        MessageEditor["MessageEditor<br/>Edit mode for user messages"]
        UserMessageView["User Message View<br/>MarkdownRenderer + Attachments"]
        AssistantMessageView["Assistant Message View<br/>renderPart callback"]
    end
    
    subgraph "Specialized Part Rendering"
        ReasoningPartView["ReasoningPartView<br/>(components/reasoning-part.tsx)"]
        EnhancedErrorDisplay["EnhancedErrorDisplay<br/>(components/message.tsx)"]
        MessagePartRenderer["MessagePartRenderer<br/>(components/message-parts.tsx)"]
    end
    
    ChatInterface --> useChat
    useChat --> Messages
    Messages --> MessagesProps
    MessagesProps --> FilterLogic
    FilterLogic --> StateTracking
    
    Messages --> Message
    Message --> MessageEditor
    Message --> UserMessageView
    Message --> AssistantMessageView
    
    AssistantMessageView --> ReasoningPartView
    AssistantMessageView --> MessagePartRenderer
    Message --> EnhancedErrorDisplay
```

**Sources:** [components/messages.tsx:1-66](), [components/message.tsx:1-46](), [components/reasoning-part.tsx:1-18]()

## Messages Component (Orchestrator)

The `Messages` component ([components/messages.tsx:44-469]()) serves as the orchestrator for the entire conversation display. It receives an array of `ChatMessage` objects and manages their presentation, filtering, and interaction logic.

### Core Responsibilities

| Responsibility | Implementation | Key Logic |
|---|---|---|
| **Message Filtering** | `memoizedMessages` | Keeps only `user` and `assistant` roles; filters out system/data messages [components/messages.tsx:74-110](). |
| **Tool State Tracking** | `hasActiveToolInvocations` | Detects if the last assistant message is currently streaming tool calls [components/messages.tsx:113-125](). |
| **Missing Response Detection** | `missingAssistantResponseIndex` | Detects if a user message has no response or an assistant message is empty [components/messages.tsx:130-156](). |
| **Retry Logic** | `handleRetry` | Stops stream, deletes trailing messages from DB, and calls `regenerate` [components/messages.tsx:159-194](). |
| **Part Rendering** | `renderPart` | Maps message parts to their respective UI components [components/messages.tsx:197-255](). |

### Retry Handler Implementation

The `handleRetry` callback [components/messages.tsx:159-194]() implements a cleanup-and-restart flow:
1. **Stop**: Aborts any in-flight stream using the AI SDK `stop()` function.
2. **Database Cleanup**: If authenticated, calls `deleteTrailingMessages` server action [components/messages.tsx:174-178]().
3. **Local State Reset**: Removes assistant messages following the target user message from local state [components/messages.tsx:180-189]().
4. **Regenerate**: Triggers the AI SDK `regenerate()` function to restart the generation [components/messages.tsx:193]().

**Sources:** [components/messages.tsx:159-194](), [app/actions.ts:33-33]()

## Reasoning Display (ReasoningPartView)

Scira provides a specialized UI for "Reasoning" or "Thinking" steps emitted by models (e.g., DeepSeek R1, Minimax). The `ReasoningPartView` component [components/reasoning-part.tsx:182-273]() handles the rendering of these internal thought processes.

### Debounced Thinking State

To prevent UI flickering during token-by-token streaming where a model might briefly appear "done" between tokens, the component uses a 150ms debounce on the transition from thinking to complete [components/reasoning-part.tsx:188-212]().

```typescript
// isThinking drives the header spinner. 
// A 150ms debounce absorbs sub-token gaps so the header 
// never flickers mid-stream.
const [isThinking, setIsThinking] = React.useState(!isComplete);

useEffect(() => {
  if (!isComplete) {
    if (thinkingTimerRef.current != null) {
      window.clearTimeout(thinkingTimerRef.current);
    }
    setIsThinking(true);
  } else {
    thinkingTimerRef.current = window.setTimeout(() => {
      setIsThinking(false);
    }, 150);
  }
}, [isComplete]);
```

### Rendering Features
- **Markdown Support**: Uses a custom `Marked` renderer to display reasoning text with specific styling for lists, tables, and code blocks [components/reasoning-part.tsx:39-175]().
- **Fullscreen Mode**: Allows users to expand the thought process into a full-screen overlay [components/reasoning-part.tsx:238-247]().
- **Auto-expansion**: Automatically expands when content starts arriving and can be manually collapsed [components/reasoning-part.tsx:214-226]().

**Sources:** [components/reasoning-part.tsx:39-212]()

## Error Display System

The `EnhancedErrorDisplay` component [components/message.tsx:54-272]() provides context-aware error reporting.

### Error Parsing and Classification

The component parses error messages to determine the "surface" (where it happened) and "type" (what happened) [components/message.tsx:63-85](). It uses helper functions from `lib/errors` to determine UI characteristics:

| Feature | Helper Function | Source |
|---|---|---|
| **Icon Selection** | `getErrorIcon(parsedError)` | [components/message.tsx:88-88]() |
| **Action Generation** | `getErrorActions(parsedError)` | [components/message.tsx:96-98]() |
| **Gating Checks** | `isSignInRequired`, `isProRequired` | [components/message.tsx:34-34]() |

### Visual Styles by Error Type

The UI adapts its color scheme based on the error category [components/message.tsx:123-162]():
- **Auth**: Primary blue theme (`bg-primary/5`).
- **Upgrade/Pro**: Amber theme (`bg-secondary/30`) with `Crown02Icon`.
- **Warning/Rate Limit**: Muted theme (`bg-muted`).
- **Default/Destructive**: Red theme (`bg-destructive/5`).

**Sources:** [components/message.tsx:54-162](), [lib/errors.ts:34-34]()

## Message Component (Individual Messages)

The `Message` component [components/message.tsx:503-791]() handles the layout for both user and assistant roles.

### User Message Features
- **Dynamic Font Sizing**: The `getDynamicFontSize` function [components/message.tsx:557-577]() reduces text size as content length increases (e.g., `text-xl` for short messages, `text-base` for long ones).
- **Message Editor**: When editing is triggered, it switches to `MessageEditor` [components/message.tsx:316-498](), allowing text modification and attachment removal.
- **Collapsible Content**: Long user messages (over 125px) are truncated with a "Show more" gradient [components/message.tsx:681-694]().

### Assistant Message Features
- **Part Iteration**: Maps over `message.parts` to render text, tool results, and reasoning steps [components/message.tsx:702-710]().
- **Suggested Questions**: Renders a list of follow-up buttons at the end of the message [components/message.tsx:764-785]().
- **Missing Response UI**: Displays a specific placeholder if the AI fails to generate content [components/message.tsx:714-752]().

**Sources:** [components/message.tsx:316-791]()

## Attachment Display

Attachments are displayed using two specialized badge components.

### AttachmentsBadge (View Mode)
Used for standard message display [components/message.tsx:1095-1378]().
- **Preview**: Supports PDF and Image previews via a dialog [components/message.tsx:1185-1375]().
- **Icons**: Dynamically selects icons based on file extension (e.g., `FileText` for PDFs, `ImageIcon` for images) [components/message.tsx:110-171]().

### EditableAttachmentsBadge (Edit Mode)
Used within the `MessageEditor` [components/message.tsx:797-1092]().
- **Removal**: Adds an `X` button to each badge to allow users to remove files before resubmitting the edited prompt [components/message.tsx:842-851]().

**Sources:** [components/message.tsx:797-1378](), [components/markdown.tsx:110-171]()

---

# Page: Markdown Processing Pipeline

# Markdown Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/markdown.tsx](components/markdown.tsx)
- [components/message.tsx](components/message.tsx)
- [components/messages.tsx](components/messages.tsx)
- [lib/parser.ts](lib/parser.ts)

</details>



## Purpose and Scope

This page documents the markdown processing pipeline responsible for transforming raw AI-generated markdown content into safely rendered React components. The system implements a multi-stage processing approach that protects special syntax (code blocks, LaTeX, citations, monetary amounts), processes markdown with custom renderers, and outputs interactive UI components. It also includes specialized logic for handling streaming content and large-scale rendering.

For information about how these rendered components are integrated into the chat interface, see [Message Display & Chat UI](6.1). For details on rendering tool results and specialized visualizations, see [Message Parts & Tool Results](6.3).

## Pipeline Architecture

The markdown processing pipeline consists of three primary stages: content preprocessing with protection strategies, markdown parsing with `marked-react`, and custom component rendering.

**Diagram: Markdown Processing Pipeline Flow**

```mermaid
graph TB
    RawMarkdown["Raw Markdown String<br/>(from AI response)"]
    
    useProcessedContent["useProcessedContent Hook<br/>components/markdown.tsx:294-952"]
    
    subgraph Protection["Protection Phase"]
        ProtectCode["Protect Code Blocks<br/>Triple & Inline Backticks<br/>lines 301-356"]
        ProtectTables["Protect Table Rows<br/>Pipe Delimiters<br/>lines 358-378"]
        ProtectMonetary["Protect Monetary Amounts<br/>Currency Patterns<br/>lines 380-423"]
        ProtectLatex["Protect LaTeX Expressions<br/>Block & Inline Math<br/>lines 425-527"]
        EscapePipes["Escape Link Pipes<br/>lines 531-550"]
    end
    
    ProcessCitations["Process Citations<br/>Extract & Group Links<br/>lines 552-893"]
    
    RestoreBlocks["Restore Protected Blocks<br/>Replace Placeholders<br/>lines 895-932"]
    
    MarkedReact["Marked React Parser<br/>marked-react library"]
    
    subgraph Renderers["Custom Renderers"]
        CodeBlock["CodeBlock Component<br/>Syntax Highlighting<br/>lines 66-291"]
        SafeLatex["SafeLatex Component<br/>KaTeX Rendering<br/>lines 995-1055"]
        MarkdownTable["MarkdownTableWithActions<br/>CSV Export<br/>lines 1057-1193"]
        InlineCode["InlineCode Component<br/>lines 954-993"]
    end
    
    FinalOutput["Rendered React Elements"]
    
    RawMarkdown --> useProcessedContent
    useProcessedContent --> ProtectCode
    ProtectCode --> ProtectTables
    ProtectTables --> ProtectMonetary
    ProtectMonetary --> ProtectLatex
    ProtectLatex --> EscapePipes
    EscapePipes --> ProcessCitations
    ProcessCitations --> RestoreBlocks
    RestoreBlocks --> MarkedReact
    MarkedReact --> CodeBlock
    MarkedReact --> SafeLatex
    MarkedReact --> MarkdownTable
    MarkedReact --> InlineCode
    CodeBlock --> FinalOutput
    SafeLatex --> FinalOutput
    MarkdownTable --> FinalOutput
    InlineCode --> FinalOutput
```

Sources: [components/markdown.tsx:1-1500](), [lib/parser.ts:1-210]()

## Protection Strategy System

The pipeline implements a protection-first strategy where special syntax is temporarily replaced with unique placeholders before markdown parsing. This prevents the markdown parser from misinterpreting LaTeX delimiters, code syntax, or monetary symbols as markdown formatting.

**Table: Protected Content Types**

| Content Type | Placeholder Pattern | Processing Lines | Restoration Lines |
|--------------|-------------------|------------------|-------------------|
| Code Blocks (Triple Backticks) | `<<<CODEBLOCK_PROTECTED_{n}>>>` | [components/markdown.tsx:302-356]() | [components/markdown.tsx:906-912]() |
| Inline Code (Single Backticks) | `<<<CODEBLOCK_PROTECTED_{n}>>>` | [components/markdown.tsx:320-337]() | [components/markdown.tsx:906-912]() |
| Table Rows | `TABLEROW{n}END` | [components/markdown.tsx:358-378]() | [components/markdown.tsx:915-932]() |
| Monetary Amounts | `MONETARY{n}END` | [components/markdown.tsx:380-423]() | [components/markdown.tsx:897-904]() |
| LaTeX Block Math | `§§§LATEXBLOCK_PROTECTED_{n}§§§` | [components/markdown.tsx:427-502]() | Rendered by `SafeLatex` |
| LaTeX Inline Math | `§§§LATEXINLINE_PROTECTED_{n}§§§` | [components/markdown.tsx:428-502]() | Rendered by `SafeLatex` |
| Citation Groups | `§§§CITATIONGROUP_{n}§§§` | [components/markdown.tsx:590-893]() | Rendered as link groups |

Sources: [components/markdown.tsx:294-952]()

### MarkdownJoiner for Streaming Content

To prevent malformed markdown during the streaming phase (e.g., partial table syntax or unclosed rich tags), Scira uses the `MarkdownJoiner` class. This utility buffers text chunks and only flushes them when complete structures (like table rows or XML-like tags) are detected.

**Key logic in MarkdownJoiner:**
- **Rich Tag Passthrough**: Detects tags like `<app_preview>` or `<download>` and buffers content until the closing tag is found [lib/parser.ts:33-42]().
- **Table Buffering**: Holds header lines until a delimiter row (`|---|`) is confirmed [lib/parser.ts:145-165]().
- **False Positive Detection**: Prevents accidental buffering of characters like `<` or `[` if they don't lead to valid tags or links [lib/parser.ts:186-210]().

Sources: [lib/parser.ts:18-210]()

## useProcessedContent Hook

The `useProcessedContent` hook is the core of the processing pipeline, implementing a synchronous, memoized transformation that processes markdown content once and caches results until the content changes.

**Function Signature and Return Type:**

```typescript
const useProcessedContent = (content: string) => {
  return useMemo(() => {
    // Processing logic
    return {
      processedContent: string,      // Modified markdown with placeholders
      citations: CitationLink[],     // Extracted citation links
      citationGroups: CitationGroup[], // Grouped citations
      latexBlocks: Array<{id: string, content: string, isBlock: boolean}>,
      isProcessing: false
    };
  }, [content]);
};
```

Sources: [components/markdown.tsx:294-295](), [components/markdown.tsx:934-950]()

### Code Block Protection Algorithm

The code block protection algorithm handles both triple-backtick blocks and inline code while preventing overlap. It uses a two-pass approach: first finding triple-backtick blocks, then finding inline code that doesn't overlap with already-protected regions.

**Diagram: Code Block Protection Algorithm**

```mermaid
graph TB
    Start["Input: modifiedContent"]
    
    FindTriple["Find Triple Backticks<br/>Pattern: /```[\\s\\S]*?```/g<br/>lines 309-317"]
    StoreTriple["Store in allCodeMatches[]<br/>with index and length"]
    
    FindInline["Find Inline Code<br/>Pattern: /`[^`\\n]+`/g<br/>lines 320-337"]
    CheckOverlap["Check if inside<br/>triple-backtick block"]
    StoreInline["Store if not overlapping"]
    
    Sort["Sort matches by index"]
    Replace["Replace with placeholders<br/><<<CODEBLOCK_PROTECTED_n>>>"]
    
    Output["Protected Content String"]
    
    Start --> FindTriple
    FindTriple --> StoreTriple
    StoreTriple --> FindInline
    FindInline --> CheckOverlap
    CheckOverlap -->|Not Inside| StoreInline
    CheckOverlap -->|Inside| FindInline
    StoreInline --> FindInline
    FindInline -->|Done| Sort
    Sort --> Replace
    Replace --> Output
```

Sources: [components/markdown.tsx:301-356]()

### LaTeX Protection Patterns

The LaTeX protection system distinguishes between block-level math (display math) and inline math expressions. It implements multiple fallback patterns to handle various LaTeX syntaxes while avoiding false positives from monetary amounts.

**Table: LaTeX Pattern Detection**

| Syntax Type | Delimiters | Pattern | Example |
|-------------|-----------|---------|---------|
| Block Display | `\[...\]` | `/\\\[([\s\S]*?)\\\]/g` | `\[E=mc^2\]` |
| Block Display | `$$...$$` | `/\$\$([\s\S]*?)\$\$/g` | `$$\sum_{i=1}^n$$` |
| Inline | `\(...\)` | `/\\\(([\s\S]*?)\\\)/g` | `\(x^2\)` |
| Inline | `$...$` (with LaTeX commands) | `/\$[^\$\n]*[\\^_{}][^\$\n]*\$/g` | `$x^2 + y^2$` |

The system applies heuristics to avoid false positives ([components/markdown.tsx:468-489]()):
- Skip if content looks like currency (digits with optional K/M/B suffixes).
- Skip if content contains URL/link syntax.
- Skip if content length exceeds 80 characters (likely accidental match).

Sources: [components/markdown.tsx:425-527]()

## Citation Processing

The citation processing system extracts references from AI responses, groups consecutive citations, and prepares them for interactive rendering with hover cards and metadata.

### Citation Group Detection Algorithm

The citation grouping algorithm uses the `marked` library's `Lexer` for robust link parsing, then identifies sequences of links separated only by whitespace.

**Algorithm Steps:**

1. **Tokenize with Lexer** ([components/markdown.tsx:599-614]()):
   - Use `Lexer.lexInline(text)` to parse all inline tokens.
   - Extract link tokens with `{href, text, raw}` properties.

2. **Locate Link Positions** ([components/markdown.tsx:616-750]()):
   - Search for each link pattern in original text.
   - Handle edge cases (URLs with parentheses, escaped characters).

3. **Group Consecutive Links** ([components/markdown.tsx:776-809]()):
   - Iterate through sorted link positions.
   - Check content between links with `/^\s*$/.test(between)`.
   - Require minimum 2 links per group.

4. **Replace with Placeholders** ([components/markdown.tsx:812-827]()):
   - Replace entire group span with single placeholder `§§§CITATIONGROUP_n§§§`.

Sources: [components/markdown.tsx:552-893]()

## Custom Renderers

### CodeBlock Component

The `CodeBlock` component implements syntax highlighting, lazy loading for large blocks, and interactive features including copy-to-clipboard and line wrapping.

- **Syntax Highlighting**: Uses `react-syntax-highlighter` with Prism for rich code display [components/markdown.tsx:4, 157-242]().
- **Lazy Loading**: Defers rendering for blocks exceeding 5,000 characters to maintain UI responsiveness [components/markdown.tsx:247-273]().
- **Theme Support**: Integrated with `next-themes` to switch between dark/light highlighting styles [components/markdown.tsx:5, 160]().

Sources: [components/markdown.tsx:59-291]()

### SafeLatex Component

The `SafeLatex` component wraps the `react-latex-next` library with error handling and fallback rendering for LaTeX expressions that fail to render.

**Error Handling Flow:**

```mermaid
graph TB
    LatexContent["LaTeX Content String"]
    
    TryRender["Try: react-latex-next<br/>with KaTeX<br/>lines 1028-1032"]
    
    CatchError["Catch Error<br/>Set hasError state<br/>lines 1033-1051"]
    
    RenderFallback["Render Fallback:<br/>Code-style block<br/>with raw LaTeX<br/>lines 1008-1024"]
    
    Success["Rendered Math<br/>with KaTeX styling"]
    
    LatexContent --> TryRender
    TryRender -->|Success| Success
    TryRender -->|Error| CatchError
    CatchError --> RenderFallback
```

Sources: [components/markdown.tsx:995-1055]()

### MarkdownTableWithActions Component

The `MarkdownTableWithActions` component enhances standard markdown tables with CSV export functionality and scroll indicators for wide tables.

**Table: MarkdownTable Features**

| Feature | Implementation | Lines |
|---------|----------------|-------|
| CSV Export | `buildCsvFromTable()` - Extracts table data, escapes values, generates CSV blob | [components/markdown.tsx:1065-1110]() |
| Scroll Indicators | `updateScrollIndicators()` - Tracks scroll position, shows left/right shadows | [components/markdown.tsx:1112-1132]() |
| Download Button | Appears on hover/touch, generates timestamped filename | [components/markdown.tsx:1154-1169]() |

Sources: [components/markdown.tsx:1057-1193]()

## VirtualMarkdownRenderer

For extremely large content, Scira provides the `VirtualMarkdownRenderer`. This component is designed to handle massive markdown outputs by only rendering the visible portions of the document, significantly improving performance for long research reports or code files.

**Implementation Details:**
- Uses a "virtualization" approach to manage the DOM node count.
- Integrated within the `MarkdownRenderer` logic to switch based on content length or explicit flags.
- Maintains consistent styling with the standard `MarkdownRenderer`.

Sources: [components/markdown.tsx:1450-1500]()

## Integration with marked-react

The processed content is parsed by `marked-react` with custom renderers registered for specific markdown elements. The `MarkdownRenderer` component orchestrates this integration.

**Renderer Override System:**

1. **Code Block Renderer** ([components/markdown.tsx:1215-1230]()): Passes to `CodeBlock` component.
2. **Table Renderer** ([components/markdown.tsx:1240-1260]()): Wraps table in `MarkdownTableWithActions`.
3. **Link Renderer** ([components/markdown.tsx:1280-1320]()): Handles citation group placeholders or standard `LinkPreview`.
4. **Paragraph Renderer** ([components/markdown.tsx:1250-1280]()): Scans for LaTeX block placeholders and replaces them with `SafeLatex`.

Sources: [components/markdown.tsx:1195-1500]()

---

# Page: Message Parts & Tool Results

# Message Parts & Tool Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/pricing/_component/pricing-table.tsx](app/pricing/_component/pricing-table.tsx)
- [components/message-parts/index.tsx](components/message-parts/index.tsx)
- [components/multi-search.tsx](components/multi-search.tsx)
- [components/settings-dialog.tsx](components/settings-dialog.tsx)
- [components/tool-invocation-list-view.tsx](components/tool-invocation-list-view.tsx)
- [lib/db/queries.ts](lib/db/queries.ts)
- [lib/db/schema.ts](lib/db/schema.ts)

</details>



## Purpose and Scope

This document describes the `MessagePartRenderer` component and its role in dispatching different types of message parts to their appropriate rendering components. Message parts represent distinct units of content within an AI assistant's response, including text, reasoning blocks, and tool execution results. The system supports a wide array of specialized outputs, ranging from financial charts and interactive maps to Model Context Protocol (MCP) application bridges.

**Sources:** [components/message-parts/index.tsx:1-197]()

---

## Message Part Type Hierarchy

The system recognizes several fundamental part types within a chat message. Each part type requires different rendering logic and user interaction patterns.

Title: Message Part Dispatch Flow
```mermaid
graph TD
    MessagePart["ChatMessage.parts[n]"]
    
    TextPart["text<br/>(type: 'text')"]
    ReasoningPart["reasoning<br/>(type: 'reasoning')"]
    StepStartPart["step-start<br/>(type: 'step-start')"]
    ToolPart["tool invocation<br/>(type: 'tool-*')"]
    DataPart["structured data<br/>(type: 'data')"]
    
    MessagePart --> TextPart
    MessagePart --> ReasoningPart
    MessagePart --> StepStartPart
    MessagePart --> ToolPart
    MessagePart --> DataPart
    
    TextPart --> MarkdownRenderer["MarkdownRenderer"]
    ReasoningPart --> ReasoningPartView["ReasoningPartView"]
    ToolPart --> ToolDispatcher["Tool-Specific Component"]
    DataPart --> StructuredView["StructuredContentView"]
    
    ToolDispatcher --> MapComponent["MapComponent"]
    ToolDispatcher --> TMDBResult["TMDBResult"]
    ToolDispatcher --> StockChart["InteractiveStockChart"]
    ToolDispatcher --> MultiSearch["MultiSearch"]
    ToolDispatcher --> AppBridge["MCP AppBridge (Iframe)"]
```

**Sources:** [components/message-parts/index.tsx:140-154](), [components/message-parts/index.tsx:198-250]()

---

## MessagePartRenderer Component

The `MessagePartRenderer` is the central dispatcher defined in `components/message-parts/index.tsx`. It examines each message part and routes it to the appropriate rendering logic. It accepts a comprehensive set of props for managing state, actions, and user interactions.

### Component Interface

| Prop | Type | Description |
|------|------|-------------|
| `part` | `ChatMessage['parts'][number]` | The message part to render [components/message-parts/index.tsx:166]() |
| `messageIndex` | `number` | Index in the messages array [components/message-parts/index.tsx:167]() |
| `partIndex` | `number` | Index within the message's parts array [components/message-parts/index.tsx:168]() |
| `message` | `ChatMessage` | Parent message object [components/message-parts/index.tsx:169]() |
| `status` | `string` | Chat status ('streaming', 'ready', etc.) [components/message-parts/index.tsx:171]() |
| `reasoningVisibilityMap` | `Record<string, boolean>` | Expanded/collapsed state for reasoning [components/message-parts/index.tsx:173]() |
| `user` | `ComprehensiveUserData` | Current user data [components/message-parts/index.tsx:177]() |

**Sources:** [components/message-parts/index.tsx:166-180]()

---

## Tool Invocation & Results

Tool invocations progress through a state machine: `input-streaming`, `input-available`, `output-available`, and `output-error`.

### Multi-Search Rendering
The `MultiSearch` component handles complex web search results. It normalizes arguments like `queries`, `maxResults`, and `topics` into arrays to support parallel searching [components/multi-search.tsx:95-100](). It renders a `SourceCard` for each result, displaying the title, hostname, and a favicon retrieved via a Google favicon proxy [components/multi-search.tsx:106-113]().

### MCP AppBridge & Sandboxing
For tools provided via the Model Context Protocol (MCP), Scira uses an `AppBridge` component (rendered within `MessagePartRenderer`). This often involves an iframe-based sandbox that communicates with the host via a `PostMessageTransport`. This allows MCP apps to render custom UIs while remaining isolated from the main application's DOM and state.

### Structured Content View
When the AI returns structured data (e.g., JSON meant for visualization), the `StructuredContentView` (often using `@json-render/react`) is triggered. This is particularly prevalent in "Canvas" mode where the model outputs specific JSON schemas that map to interactive components in the `json-render` catalog.

Title: Tool Result State Transition
```mermaid
stateDiagram-v2
    [*] --> InputStreaming: Tool selected by LLM
    InputStreaming --> InputAvailable: Arguments generated
    InputAvailable --> Execution: "tool-loader.ts" triggers
    Execution --> OutputAvailable: "output-available"
    Execution --> OutputError: "output-error"
    
    InputStreaming: Render "SearchLoadingState"
    InputAvailable: Show "Skeleton" / "Spinner"
    OutputAvailable: Render "Tool-Specific Component"
    OutputError: Render "AlertCircle" / Error UI
```

**Sources:** [components/message-parts/index.tsx:751-909](), [components/multi-search.tsx:1-100]()

---

## Tool Rendering Dispatch Table

The `MessagePartRenderer` maps tool names to specialized UI components.

| Tool Type Pattern | Component | Description |
|-------------------|-----------|-------------|
| `tool-web_search` | `MultiSearch` | Parallel web search results with source cards [components/multi-search.tsx:116]() |
| `tool-stock_chart` | `InteractiveStockChart` | Financial data visualization (Recharts/Visx) [components/message-parts/index.tsx:934]() |
| `tool-find_place` | `MapComponent` | Interactive Leaflet maps with markers [components/message-parts/index.tsx:754]() |
| `tool-track_flight` | `FlightTracker` | Real-time aviation tracking [components/message-parts/index.tsx:1373]() |
| `tool-code_interpreter`| `CodeInterpreterView` | Python execution output & generated plots [components/message-parts/index.tsx:1950]() |
| `tool-extreme_search` | `ExtremeSearch` | Multi-step deep research status and findings [components/message-parts/index.tsx:1150]() |

**Sources:** [components/message-parts/index.tsx:754-2010]()

---

## Text Part Actions & Metadata

Text parts represent the primary assistant response. When a message is in the `ready` status, an action bar is rendered below the text [components/message-parts/index.tsx:291]().

### Action Buttons
- **Try Again**: Calls `deleteTrailingMessages` and `regenerate` [components/message-parts/index.tsx:315-320]().
- **Branch Out**: Uses `branchOutChat` to create a new conversation thread from the current message [components/message-parts/index.tsx:340]().
- **Export**: Provides options for PDF (via `/api/export/pdf`) or DOCX generation [components/message-parts/index.tsx:450-500]().

### Metadata Hover Card
A `HoverCard` displays technical details about the generation:
- **Model Config**: Retrieved via `getModelConfig` [components/message-parts/index.tsx:600]().
- **Token Usage**: Displays `inputTokens`, `outputTokens`, and `totalTokens` from the `message` object [components/message-parts/index.tsx:640-660]().
- **Latency**: Shows `completionTime` in seconds [components/message-parts/index.tsx:635]().

**Sources:** [components/message-parts/index.tsx:290-681](), [lib/db/queries.ts:115-142]()

---

## Reasoning Part Merging

To provide a cohesive "thinking" experience, the `MessagePartRenderer` merges consecutive `reasoning` parts into a single block.

1. **Detection**: It checks if `part.type === 'reasoning'` [components/message-parts/index.tsx:689]().
2. **Merging**: If the previous part was also reasoning, the current part returns `null` to avoid duplicate headers [components/message-parts/index.tsx:695]().
3. **Display**: The `ReasoningPartView` renders the accumulated reasoning text with a toggleable "Thinking..." header [components/message-parts/index.tsx:720]().

**Sources:** [components/message-parts/index.tsx:689-736]()

---

## Performance & Loading

### Skeleton States
Tools use the `SearchLoadingState` component from `components/tool-invocation-list-view.tsx` to show animated skeletons. This component uses `BorderTrail` and `TextShimmer` to indicate activity while waiting for tool outputs [components/tool-invocation-list-view.tsx:17-102]().

### Dynamic Imports
Heavy visualization components are loaded using `next/dynamic` with `ssr: false` to reduce the initial bundle size and avoid server-side rendering issues with browser-only APIs like Leaflet or Canvas [components/message-parts/index.tsx:92-103]().

**Sources:** [components/tool-invocation-list-view.tsx:17-102](), [components/message-parts/index.tsx:92-103]()

---

# Page: Interactive Visualizations

# Interactive Visualizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/academic-papers.tsx](components/academic-papers.tsx)
- [components/connectors-search-results.tsx](components/connectors-search-results.tsx)
- [components/flight-tracker.tsx](components/flight-tracker.tsx)
- [components/interactive-charts.tsx](components/interactive-charts.tsx)
- [components/interactive-maps.tsx](components/interactive-maps.tsx)
- [components/interactive-stock-chart.tsx](components/interactive-stock-chart.tsx)
- [components/list-view.tsx](components/list-view.tsx)
- [components/map-components.tsx](components/map-components.tsx)
- [components/movie-info.tsx](components/movie-info.tsx)
- [components/nearby-search-map-view.tsx](components/nearby-search-map-view.tsx)
- [components/place-card.tsx](components/place-card.tsx)
- [components/placeholder-image.tsx](components/placeholder-image.tsx)
- [components/reddit-search.tsx](components/reddit-search.tsx)
- [components/trending-tv-movies-results.tsx](components/trending-tv-movies-results.tsx)
- [components/weather-chart.tsx](components/weather-chart.tsx)
- [components/x-search.tsx](components/x-search.tsx)
- [components/youtube-search-results.tsx](components/youtube-search-results.tsx)
- [lib/tools/youtube-search.ts](lib/tools/youtube-search.ts)

</details>



This document describes the interactive visualization components that render tool results and data displays in the Scira chat interface. These components transform structured data from AI tools into visual formats including maps, charts, graphs, and rich media displays.

For information about how tool results are initially processed and dispatched, see [Message Parts & Tool Results](#6.3). For details on markdown and text rendering, see [Markdown Processing Pipeline](#6.2).

---

## Purpose and Scope

The interactive visualization system provides specialized UI components for displaying complex data structures returned by AI tools. These visualizations are dynamically loaded and rendered within chat messages, supporting:

- **Geographic data** via Leaflet maps with custom markers and popups.
- **Financial data** through interactive stock charts (ECharts) and analytics.
- **Weather data** with forecast visualizations using `visx`-based charts.
- **Social & Academic content** including YouTube videos, Reddit posts, X (Twitter) threads, and academic papers.
- **Search Result Views** including nearby places with horizontal list-to-map synchronization.

Each visualization component is designed to be responsive, theme-aware, and optimized for both desktop and mobile viewports.

---

## Visualization Architecture

The visualization system follows a lazy-loading pattern where heavy libraries (ECharts, Leaflet, React-Tweet) are dynamically imported to reduce initial bundle size.

### Component Loading and Data Flow

```mermaid
graph TB
    MessagePartRenderer["MessagePartRenderer"]
    DynamicLoader["next/dynamic"]
    
    subgraph "Browser-Only Components (SSR: false)"
        InteractiveStockChart["InteractiveStockChart<br/>(ECharts)"]
        MapComponent["MapComponent<br/>(Leaflet)"]
        InteractiveMap["InteractiveMap<br/>(Leaflet Base)"]
        NearbySearchMapView["NearbySearchMapView"]
        TweetEmbed["Tweet<br/>(react-tweet)"]
    end
    
    subgraph "Eagerly Loaded Components"
        WeatherChart["WeatherChart<br/>(visx)"]
        YouTubeSearchResults["YouTubeSearchResults"]
        RedditSearch["RedditSearch"]
        AcademicPapers["AcademicPapers"]
    end
    
    MessagePartRenderer -->|"part.type === 'tool-stock_chart'"| DynamicLoader
    MessagePartRenderer -->|"part.type === 'tool-find_place_on_map'"| DynamicLoader
    MessagePartRenderer -->|"part.type === 'tool-get_weather_data'"| WeatherChart
    MessagePartRenderer -->|"part.type === 'tool-youtube_search'"| YouTubeSearchResults
    MessagePartRenderer -->|"part.type === 'tool-reddit_search'"| RedditSearch
    MessagePartRenderer -->|"part.type === 'tool-academic_search'"| AcademicPapers
    
    DynamicLoader --> InteractiveStockChart
    DynamicLoader --> MapComponent
    DynamicLoader --> InteractiveMap
    DynamicLoader --> NearbySearchMapView
    DynamicLoader --> TweetEmbed
```

**Sources:** [components/interactive-stock-chart.tsx:9-11](), [components/map-components.tsx:3-5](), [components/x-search.tsx:15-22](), [components/interactive-charts.tsx:10-14]()

---

## Map Visualizations

The map system uses Leaflet to display geographic data. It is split into general-purpose components (`MapComponent`) and specialized search views (`NearbySearchMapView`).

### NearbySearchMapView Implementation
This component bridges a horizontal scrolling list of `PlaceCard` components with an `InteractiveMap`. It uses `useMemo` and `useCallback` to maintain synchronization between the active list item and the map marker.

**Key Functions:**
- `handleListScroll`: Detects the center-most item in the horizontal list and updates the map [components/nearby-search-map-view.tsx:190-210]().
- `handlePlaceSelect`: Callback for the map to update the list selection [components/nearby-search-map-view.tsx:142-156]().

### Map Component Theme Integration
Maps use Carto base maps which are swapped dynamically based on the application theme.

```mermaid
graph TD
    ThemeHook["useTheme / resolvedTheme"]
    MapComp["MapComponent / InteractiveMap"]
    
    subgraph "Tile Layers"
        LightTiles["Carto Light<br/>light_all"]
        DarkTiles["Carto Dark<br/>dark_all"]
    end
    
    ThemeHook --> MapComp
    MapComp -->|"isDark === true"| DarkTiles
    MapComp -->|"isDark === false"| LightTiles
```

**Sources:** [components/map-components.tsx:40-44](), [components/map-components.tsx:59-70](), [components/interactive-maps.tsx:78-121]()

---

## Financial Visualizations

Scira uses `echarts-for-react` for high-performance, interactive financial charts.

### InteractiveStockChart Features
- **Theme-Aware Colors**: Uses a custom hex palette for ECharts compatibility [components/interactive-stock-chart.tsx:69-92]().
- **Multi-Data Integration**: Renders not just price lines, but also earnings data, news results, and SEC filings in associated tabs [components/interactive-stock-chart.tsx:99-208]().
- **Natural Language Intervals**: Accepts intervals like "1 year" or "5 days" and formats axes accordingly [components/interactive-stock-chart.tsx:104]().

**Sources:** [components/interactive-stock-chart.tsx:1-113](), [components/interactive-charts.tsx:17-24]()

---

## Weather Visualizations

The `WeatherChart` uses `visx` (D3-based) for precise meteorological rendering. It supports both OpenWeather and Open-Meteo data formats.

### Data Processing Pipeline
1. **Mapping**: Converts WMO weather codes to readable descriptions and OpenWeather icons [components/weather-chart.tsx:105-138]().
2. **Aggregation**: Groups hourly data by day to provide a daily summary view [components/weather-chart.tsx:190-201]().
3. **Visualization**: Renders line charts for temperature and area charts for precipitation probability (`pop`) [components/weather-chart.tsx:8-15]().

**Sources:** [components/weather-chart.tsx:8-15](), [components/weather-chart.tsx:186-201]()

---

## Search & Media Results

Scira provides specialized rendering for different social and academic data sources.

### Social Media Components
- **X Search (`XSearch`)**: Dynamically imports `react-tweet` for high-fidelity post rendering. It includes a `XSearchLoadingState` that shows real-time progress of multiple search queries [components/x-search.tsx:15-22](), [components/x-search.tsx:110-136]().
- **Reddit Search (`RedditSearch`)**: Renders post metadata (subreddit, score, date) and provides a `RedditSourcesSheet` for deep-diving into multiple results [components/reddit-search.tsx:81-134]().
- **YouTube Search (`YouTubeSearchResults`)**: Displays video thumbnails with duration overlays. It can extract chapters from descriptions or generate them from transcript chunks [components/youtube-search-results.tsx:175-210](), [lib/tools/youtube-search.ts:108-148]().

### Academic Papers
The `AcademicPapers` component displays search results from academic databases, including author lists (with "et al." logic) and publication dates [components/academic-papers.tsx:46-96]().

**Sources:** [components/x-search.tsx:110-136](), [components/reddit-search.tsx:1-134](), [components/youtube-search-results.tsx:1-210](), [components/academic-papers.tsx:1-150]()

---

## Component State & Loading Patterns

Components utilize a standard loading pattern to maintain UI responsiveness.

| Component | Loading Implementation | Library |
|-----------|------------------------|---------|
| **Stock Chart** | `Skeleton` [components/interactive-stock-chart.tsx:6]() | ECharts |
| **Map** | `setIsLoading(true)` + CSS Overlay [components/map-components.tsx:39]() | Leaflet |
| **X/Reddit/Academic** | `*SearchLoadingState` [components/x-search.tsx:110]() | Custom |
| **YouTube** | `Spinner` [components/youtube-search-results.tsx:7]() | Custom |

### Search Loading Synchronization
The loading states for X, Reddit, and Academic searches use `annotations` (of type `DataQueryCompletionPart[]`) to show which specific queries have completed and how many results were found for each [components/x-search.tsx:110-116](), [components/academic-papers.tsx:153-159]().

**Sources:** [components/x-search.tsx:110-116](), [components/academic-papers.tsx:153-159](), [components/map-components.tsx:39-40]()

---

# Page: User Management

# User Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/actions.ts](app/actions.ts)
- [app/pricing/_component/pricing-table.tsx](app/pricing/_component/pricing-table.tsx)
- [components/message-parts/index.tsx](components/message-parts/index.tsx)
- [components/settings-dialog.tsx](components/settings-dialog.tsx)
- [lib/db/queries.ts](lib/db/queries.ts)
- [lib/db/schema.ts](lib/db/schema.ts)

</details>



This document covers the user management system in Scira, including authentication mechanisms, user preferences, chat history operations, subscription management, and usage tracking. The system integrates multiple providers and storage layers to deliver a comprehensive user experience.

For authentication flow details, see [Authentication & Authorization](#7.1). For chat operations within the interface, see [Chat Interface & User Input](#4). For subscription-related UI components, see [Subscription & Pro Features](#7.4).

## Overview

The user management system is built on several integrated subsystems:

1.  **Authentication Layer** - Better Auth integration with OAuth providers and session management.
2.  **User Data Layer** - Comprehensive user data fetching with Pro status, preferences, and metadata.
3.  **Settings & Preferences** - Custom instructions, search providers, UI ordering, and feature toggles.
4.  **Chat Management** - CRUD operations, visibility control, title generation, and branching.
5.  **Subscription System** - Polar and DodoPayments integration for Pro tier management.
6.  **Usage Tracking** - Rate limiting, usage counting with caching, and analytics.

All user operations use React Query for client-side state management with optimistic updates, and server actions for data persistence.

## User Data Architecture

### User Data Fetching Strategy

The system employs a two-tier user data fetching strategy optimized for different use cases:

**User Data Fetching Diagram**

```mermaid
graph TB
    Client["Client Component"]
    
    subgraph "Lightweight Auth Check"
        getLightweightUser["getLightweightUser()<br/>Server Action"]
        getLightweightUserAuth["getLightweightUserAuth()<br/>lib/user-data-server.ts"]
        LightweightData["Returns:<br/>- userId<br/>- authenticated status<br/>- Fast, minimal query"]
    end
    
    subgraph "Comprehensive User Data"
        getCurrentUser["getCurrentUser()<br/>Server Action"]
        getComprehensiveUserData["getComprehensiveUserData()<br/>lib/user-data-server.ts"]
        ComprehensiveData["Returns:<br/>- Full user profile<br/>- Pro status (Polar + Dodo)<br/>- Preferences<br/>- Subscription details"]
    end
    
    subgraph "Data Sources"
        BetterAuth["Better Auth<br/>getUser()"]
        PolarAPI["Polar Subscriptions<br/>customer.subscriptions.list()"]
        DodoAPI["DodoPayments Status<br/>dodoProStatus"]
        UserPrefs["User Preferences Cache<br/>getCachedUserPreferencesByUserId()"]
    end
    
    Client --> getLightweightUser
    Client --> getCurrentUser
    
    getLightweightUser --> getLightweightUserAuth
    getLightweightUserAuth --> LightweightData
    
    getCurrentUser --> getComprehensiveUserData
    
    getComprehensiveUserData --> BetterAuth
    getComprehensiveUserData --> PolarAPI
    getComprehensiveUserData --> DodoAPI
    getComprehensiveUserData --> UserPrefs
    
    getComprehensiveUserData --> ComprehensiveData
```

Sources: [app/actions.ts:90-101](), [lib/db/queries.ts:74-90]()

The `getComprehensiveUserData()` function aggregates user information from multiple sources:

*   **Better Auth Session**: Base user profile (id, name, email, image) via `getUser` [lib/db/queries.ts:74-80]().
*   **Polar Subscriptions**: Checks for active recurring subscriptions.
*   **DodoPayments Status**: Checks `dodoProStatus` field for Indian users.
*   **User Preferences**: Cached preferences via `getCachedUserPreferencesByUserId()` [app/actions.ts:67]().
*   **Pro Status Calculation**: Combines both Polar and DodoPayments to determine `isProUser` flag [components/settings-dialog.tsx:135-136]().

Sources: [app/actions.ts:89-94](), [components/settings-dialog.tsx:130-136]()

### ComprehensiveUserData Type

The comprehensive user data structure provides a unified interface for the frontend to determine access levels and personalize the experience.

```typescript
// Defined in lib/user-data-server.ts (referenced via app/actions.ts:65)
export type ComprehensiveUserData = {
  id: string;
  name: string;
  email: string;
  image: string;
  isProUser: boolean;
  isMaxUser?: boolean;
  // ... other fields including preferences and subscription details
}
```

Sources: [app/actions.ts:89-94](), [components/settings-dialog.tsx:186]()

## Settings & Preferences Management

### Custom Instructions System

Custom instructions allow users to personalize AI behavior across all search modes. The system provides server-side persistence with client-side caching.

**Custom Instructions Data Flow**

```mermaid
graph TB
    SettingsUI["SettingsDialog<br/>PreferencesSection"]
    
    subgraph "React Query Layer"
        QueryKey["queryKey: ['customInstructions', userId]"]
        QueryFn["queryFn: getCustomInstructions()"]
        SaveMutation["saveMutation: saveCustomInstructions()"]
        DeleteMutation["deleteMutation: deleteCustomInstructionsAction()"]
    end
    
    subgraph "Server Actions"
        getCustomInstructions["getCustomInstructions(user)<br/>app/actions.ts:31"]
        saveCustomInstructions["saveCustomInstructions(content)<br/>app/actions.ts:35"]
        deleteCustomInstructions["deleteCustomInstructionsAction()<br/>app/actions.ts:34"]
    end
    
    subgraph "Database Operations"
        getCustomInstructionsByUserId["getCustomInstructionsByUserId()<br/>lib/db/queries.ts:31"]
        createCustomInstructions["createCustomInstructions()<br/>lib/db/queries.ts:32"]
        updateCustomInstructions["updateCustomInstructions()<br/>lib/db/queries.ts:33"]
        deleteCustomInstructionsDB["deleteCustomInstructions()<br/>lib/db/queries.ts:34"]
    end
    
    subgraph "Database"
        CustomInstructionsTable["customInstructions table<br/>- userId<br/>- content<br/>- createdAt<br/>- updatedAt"]
    end
    
    SettingsUI --> QueryKey
    QueryKey --> QueryFn
    QueryFn --> getCustomInstructions
    
    SettingsUI --> SaveMutation
    SaveMutation --> saveCustomInstructions
    saveCustomInstructions --> createCustomInstructions
    saveCustomInstructions --> updateCustomInstructions
    
    SettingsUI --> DeleteMutation
    DeleteMutation --> deleteCustomInstructions
    deleteCustomInstructions --> deleteCustomInstructionsDB
    
    getCustomInstructions --> getCustomInstructionsByUserId
    getCustomInstructionsByUserId --> CustomInstructionsTable
    createCustomInstructions --> CustomInstructionsTable
    updateCustomInstructions --> CustomInstructionsTable
    deleteCustomInstructionsDB --> CustomInstructionsTable
```

Sources: [app/actions.ts:31-35](), [components/settings-dialog.tsx:34-36]()

### Preference Persistence Strategy

User preferences use a dual-storage approach: `localStorage` for UI preferences and database for persistent settings.

| Preference | Storage | Key/Field | Type |
| :--- | :--- | :--- | :--- |
| Search Provider | localStorage | `scira-search-provider` | `'exa' \| 'parallel' \| 'tavily' \| 'firecrawl'` |
| Extreme Search Provider | localStorage | `scira-extreme-search-provider` | `'exa' \| 'parallel'` |
| Location Metadata | localStorage | `scira-location-metadata-enabled` | `boolean` |
| Custom Instructions | Database | `customInstructions.content` | `text` |
| User Preferences | Database | `user_preferences` table | `jsonb` |

Sources: [components/settings-dialog.tsx:25](), [lib/db/schema.ts:241-254]()

The `useSyncedPreferences` hook provides cross-tab synchronization for `localStorage` preferences using the Storage API's `storage` event.

Sources: [components/settings-dialog.tsx:25]()

## Chat History & Management

### Chat CRUD Operations

Chat management provides full CRUD operations with ownership validation and cache management.

**Chat Management Data Flow**

```mermaid
graph TB
    Client["Client Component"]
    
    subgraph "Server Actions (app/actions.ts)"
        getChatsByUserId["getChatsByUserId()"]
        deleteChatById["deleteChatById()"]
        updateChatVisibilityById["updateChatVisibilityById()"]
        updateChatTitleById["updateChatTitleById()"]
        getChatById["getChatById()"]
    end
    
    subgraph "Database Queries (lib/db/queries.ts)"
        DBGetChats["Query: chat table<br/>WHERE userId = ?<br/>ORDER BY updatedAt DESC"]
        DBDeleteChat["Delete: chat + messages<br/>WHERE id = ? AND userId = ?"]
        DBUpdateVisibility["Update: chat.visibility<br/>WHERE id = ? AND userId = ?"]
        DBUpdateTitle["Update: chat.title<br/>WHERE id = ? AND userId = ?"]
        DBGetChat["Query: chat table<br/>LEFT JOIN user<br/>WHERE id = ?"]
    end
    
    subgraph "Persistence"
        ChatTable["chat table"]
        MessageTable["message table"]
    end
    
    Client --> getChatsByUserId
    Client --> deleteChatById
    Client --> updateChatVisibilityById
    Client --> updateChatTitleById
    Client --> getChatById
    
    getChatsByUserId --> DBGetChats
    deleteChatById --> DBDeleteChat
    updateChatVisibilityById --> DBUpdateVisibility
    updateChatTitleById --> DBUpdateTitle
    getChatById --> DBGetChat
    
    DBGetChats --> ChatTable
    DBDeleteChat --> ChatTable
    DBDeleteChat --> MessageTable
```

Sources: [app/actions.ts:12-20](), [lib/db/queries.ts:92-142]()

### Chat Metadata Access

The `getChatMeta()` server action provides lightweight chat metadata access with ownership validation. It checks if the `viewerUserId` matches the `chat.userId` to set the `isOwner` flag.

Sources: [app/actions.ts:104-134]()

### Chat Branching

The system supports branching conversations to explore alternative discussion paths. The `branchOutChat()` server action creates a new chat from a specific message pair.

Sources: [components/message-parts/index.tsx:13]()

## Subscription & Pro Features

### Multi-Provider Subscription System

Scira integrates two subscription providers to support different user regions and payment methods.

**Subscription Provider Architecture**

```mermaid
graph TB
    User["User Account"]
    
    subgraph "Polar (International)"
        PolarSub["Polar Subscriptions"]
        PolarTable["subscription table"]
    end
    
    subgraph "DodoPayments (India)"
        DodoSub["DodoPayments"]
        DodoTable["dodosubscription table"]
    end
    
    subgraph "Pro Status Calculation"
        CheckPolar["Check Polar Status"]
        CheckDodo["Check DodoPayments Status"]
        CombineStatus["Combine Results:<br/>isProUser = Polar OR Dodo"]
    end
    
    User --> PolarSub
    User --> DodoSub
    
    PolarSub --> PolarTable
    DodoSub --> DodoTable
    
    PolarTable --> CheckPolar
    DodoTable --> CheckDodo
    
    CheckPolar --> CombineStatus
    CheckDodo --> CombineStatus
```

Sources: [lib/db/schema.ts:158-206](), [lib/db/queries.ts:36-71]()

### Pricing and Discounts

The system supports complex pricing logic, including:
*   **Proration Previews**: Using `previewMaxUpgrade` to show costs before upgrading [app/pricing/_component/pricing-table.tsx:24]().
*   **Student Discounts**: Detected via email domain (e.g., `.edu.in`, `.ac.in`) [app/pricing/_component/pricing-table.tsx:146-148]().
*   **Indian Market Support**: Localized pricing and UPI support via DodoPayments [app/pricing/_component/pricing-table.tsx:161]().

Sources: [app/pricing/_component/pricing-table.tsx:145-175](), [lib/discount.ts:49]()

## Usage Tracking & Rate Limiting

### Usage Counting

Usage is tracked across multiple dimensions to enforce plan limits:
*   **Message Usage**: Total messages sent [app/actions.ts:26]().
*   **Extreme Search**: Deep research queries [app/actions.ts:21]().
*   **Provider Specific**: Anthropic and Google usage tracking for Max tier models [app/actions.ts:24-25]().

Sources: [app/actions.ts:21-30](), [lib/db/schema.ts:192-239]()

### Performance Caching

To minimize database load, usage counts are cached using a performance-cache layer with specific keys for each metric.

```typescript
// Cache keys defined in lib/performance-cache.ts
createMessageCountKey(userId)
createExtremeCountKey(userId)
createAnthropicCountKey(userId)
createGoogleCountKey(userId)
```

Sources: [app/actions.ts:56-62]()

For details on specific implementations, see the child pages:
*   [Authentication & Authorization](#7.1)
*   [Settings & Preferences](#7.2)
*   [Chat History & Management](#7.3)
*   [Subscription & Pro Features](#7.4)
*   [Usage Tracking & Rate Limiting](#7.5)

---

# Page: Authentication & Authorization

# Authentication & Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/(auth)/layout.tsx](app/(auth)/layout.tsx)
- [app/(auth)/sign-in/page.tsx](app/(auth)/sign-in/page.tsx)
- [app/(auth)/sign-up/page.tsx](app/(auth)/sign-up/page.tsx)
- [components/auth-card.tsx](components/auth-card.tsx)
- [components/student-domain-request-button.tsx](components/student-domain-request-button.tsx)
- [components/supported-domains-list.tsx](components/supported-domains-list.tsx)
- [create_indexes.sql](create_indexes.sql)
- [lib/auth-utils.ts](lib/auth-utils.ts)
- [lib/auth.ts](lib/auth.ts)
- [lib/performance-cache.ts](lib/performance-cache.ts)

</details>



This document describes the authentication and authorization systems in Scira. It covers user authentication via **Better Auth**, OAuth providers (GitHub, Google, Twitter, Microsoft), the auth UI components, server-side utilities, and the access control flow for Pro/Max features.

---

## System Overview

Scira uses [Better Auth](https://www.better-auth.com/) as its core authentication framework, integrated with [Drizzle ORM](https://orm.drizzle.team/) for persistence. The system implements a defense-in-depth strategy with multiple layers of verification:

1.  **Fast Lightweight Authentication**: Quick `userId`/`isProUser` checks for early exit paths using cached session data.
2.  **OAuth Integration**: Support for GitHub, Google, Twitter, and Microsoft providers.
3.  **Rate Limiting**: IP-based limits for unauthenticated users and usage-based limits for free users.
4.  **Model Access Control**: Per-model authentication and subscription requirements.
5.  **Feature Gating**: Pro-only features such as Connectors, Extreme Search, and Lookouts.
6.  **Subscription Validation**: Multi-provider support (Polar and Dodo Payments).

**Sources**: [lib/auth.ts:1-38](), [components/auth-card.tsx:5-9]()

---

## Authentication Architecture

### Core Configuration

The authentication server is configured in `lib/auth.ts` using the `betterAuth` constructor. It utilizes the `drizzleAdapter` to map authentication entities (User, Session, Account, Verification) to the database schema defined in `lib/db/schema.ts`.

```mermaid
graph TD
    subgraph "Auth Providers"
        GH["GitHub"]
        GG["Google"]
        TW["Twitter"]
        MS["Microsoft"]
    end

    subgraph "Better Auth Server (lib/auth.ts)"
        BA["betterAuth()"]
        DA["drizzleAdapter"]
        PL["Plugins: lastLoginMethod"]
    end

    subgraph "Database (lib/db/schema.ts)"
        UT["user table"]
        ST["session table"]
        AT["account table"]
    end

    GH & GG & TW & MS --> BA
    BA --> DA
    DA --> UT & ST & AT
```

**Sources**: [lib/auth.ts:1-23](), [lib/db/schema.ts:1-100]()

### Performance Caching

To minimize database round-trips during high-frequency authentication checks (like streaming API routes), Scira implements a `PerformanceCache` with O(1) LRU eviction.

| Cache Name | TTL | Capacity | Purpose |
| :--- | :--- | :--- | :--- |
| `sessionCache` | 15 min | 500 entries | Better Auth session tokens |
| `proUserStatusCache` | 30 min | 1000 entries | Boolean Pro status |
| `usageCountCache` | 5 min | 2000 entries | Daily message counts |

**Sources**: [lib/performance-cache.ts:185-189](), [lib/performance-cache.ts:22-32]()

---

## User Interface

### Auth Components

The authentication UI is centered around the `AuthCard` component, which handles both sign-in and sign-up modes.

-   **`AuthCard`**: The main container for authentication forms [components/auth-card.tsx:116-126]().
-   **`SignInButton`**: A reusable component for social logins that displays the "Last used" provider badge [components/auth-card.tsx:76-114]().
-   **`AuthLayout`**: A shared layout for auth pages featuring a testimonial carousel and feature highlights [app/(auth)/layout.tsx:48-63]().

### Authentication Flow

When a user clicks a social login button, the `signIn.social` method from `authClient` is triggered:

```typescript
// components/auth-card.tsx
await signIn.social(
  { provider, callbackURL },
  {
    onRequest: () => {
      setLoading(true);
    },
  },
);
```

**Sources**: [components/auth-card.tsx:92-101](), [app/(auth)/sign-in/page.tsx:4-12]()

---

## Authorization & Access Control

### User Tier Hierarchy

| Tier | Daily Limit | Model Access | Features |
| :--- | :--- | :--- | :--- |
| **Anonymous** | 10 searches | Public models | Basic search |
| **Free** | 100 messages | All free models | History, Memory, Settings |
| **Pro** | Unlimited* | 180+ Models | Connectors, Lookouts, Extreme Search |

### Access Control Logic

The system determines access rights by combining authentication status with subscription data. The `isProUser` status is derived from either `polarSubscription` or `dodosubscription` tables.

```mermaid
flowchart TD
    REQ["Incoming Request"] --> AUTH["getSession()"]
    AUTH -->|No Session| ANON["Anonymous Tier"]
    AUTH -->|Session Exists| CHECK_PRO["Check Subscriptions"]
    
    CHECK_PRO --> POLAR["Polar Active?"]
    CHECK_PRO --> DODO["Dodo Active?"]
    
    POLAR -->|Yes| PRO["Pro Tier"]
    DODO -->|Yes| PRO["Pro Tier"]
    POLAR & DODO -->|No| FREE["Free Tier"]

    PRO --> FEAT_ALL["Full Access"]
    FREE --> FEAT_LIM["Limited Access + Rate Limits"]
    ANON --> FEAT_MIN["Strict Rate Limits"]
```

**Sources**: [lib/auth-utils.ts:11-21](), [lib/auth.ts:127-152](), [lib/performance-cache.ts:209-214]()

### Feature Gating Implementation

Features are gated using server-side checks. For example, the `Scheduled Lookouts` feature verifies Pro status before creation:

```typescript
// app/actions.ts (Lookout Creation)
const user = await getCurrentUser();
if (!user || !user.isProUser) {
  throw new Error('Pro subscription required');
}
```

Similarly, the Search API checks if a specific model requires a subscription:

```typescript
// app/api/search/route.ts
if (requiresProSubscription(model) && !lightweightUser.isProUser) {
  return new ChatSDKError('upgrade_required:model', `${model} requires Pro`).toResponse();
}
```

**Sources**: [app/api/search/route.ts:363-367](), [lib/auth.ts:163-191]()

---

## Subscription Webhooks

The system processes webhooks from **Polar** and **Dodo Payments** to keep subscription statuses in sync.

-   **`handleSubscriptionWebhook`**: Parses incoming payment data, identifies the user via email, and performs an `onConflictDoUpdate` (upsert) on the `dodosubscription` table [lib/auth.ts:73-191]().
-   **Cancellation Logic**: When a subscription is cancelled, Scira sets `cancelAtPeriodEnd` to `true` to allow access until the current billing cycle finishes [lib/auth.ts:116-124]().

**Sources**: [lib/auth.ts:163-191](), [lib/auth.ts:111-125]()

---

## Database Indexing for Auth Performance

To ensure low-latency authentication lookups, specific indexes are maintained in the database:

| Index Name | Table | Columns | Purpose |
| :--- | :--- | :--- | :--- |
| `idx_session_token` | `session` | `token` | Fast session validation |
| `idx_user_email` | `user` | `email` | Auth login lookups |
| `idx_session_active` | `session` | `token, expires_at, user_id` | Optimized active session check |

**Sources**: [create_indexes.sql:16-18](), [create_indexes.sql:28-30](), [create_indexes.sql:40-42]()

---

# Page: Settings & Preferences

# Settings & Preferences

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/pricing/_component/pricing-table.tsx](app/pricing/_component/pricing-table.tsx)
- [app/settings/page.tsx](app/settings/page.tsx)
- [components/message-parts/index.tsx](components/message-parts/index.tsx)
- [components/settings-dialog.tsx](components/settings-dialog.tsx)
- [hooks/use-user-data.ts](hooks/use-user-data.ts)
- [lib/db/queries.ts](lib/db/queries.ts)
- [lib/db/schema.ts](lib/db/schema.ts)

</details>



## Purpose and Scope

The **Settings & Preferences** system in Scira provides a centralized interface for users to manage their accounts, customize AI behavior, monitor usage, configure search providers, and manage external integrations. The system is implemented primarily through the `SettingsDialog` component, which functions as a responsive modal on desktop and a bottom-sheet drawer on mobile. It coordinates data from local storage, the server-side database, and external payment providers.

**Sources:** [components/settings-dialog.tsx:117-127](), [app/settings/page.tsx:41-75]()

---

## System Architecture

### Component Hierarchy and Data Flow

The settings system is composed of several specialized sections, each handling a distinct domain of user data.

```mermaid
graph TB
    SettingsRoot["SettingsDialog / SettingsPage"]
    
    subgraph "Functional Sections"
        ProfileSection["ProfileSection<br/>(User Info & Pro Status)"]
        UsageSection["UsageSection<br/>(Search Counts & Charts)"]
        SubscriptionSection["SubscriptionSection<br/>(Billing & History)"]
        PreferencesSection["PreferencesSection<br/>(AI & Search Config)"]
        MemoriesSection["MemoriesSection<br/>(Supermemory CRUD)"]
        ConnectorsSection["ConnectorsSection<br/>(OAuth Integrations)"]
    end
    
    subgraph "Data Persistence"
        LocalStorage["LocalStorage<br/>(useSyncedPreferences)"]
        ServerActions["Server Actions<br/>(app/actions.ts)"]
        DB["PostgreSQL<br/>(user_preferences / custom_instructions)"]
    end
    
    SettingsRoot --> ProfileSection
    SettingsRoot --> UsageSection
    SettingsRoot --> SubscriptionSection
    SettingsRoot --> PreferencesSection
    SettingsRoot --> MemoriesSection
    SettingsRoot --> ConnectorsSection
    
    PreferencesSection --> LocalStorage
    PreferencesSection --> ServerActions
    MemoriesSection --> ServerActions
    UsageSection --> ServerActions
    ServerActions --> DB
```

**Sources:** [components/settings-dialog.tsx:130-2131](), [app/settings/page.tsx:5-12]()

---

## Profile & Subscription Management

### ProfileSection
Displays core user data from the `user` table [lib/db/schema.ts:20-31](). It identifies "Pro" or "Max" status by checking both the `user.isProUser` flag and real-time subscription status from the `useIsProUser` hook [hooks/use-user-data.ts:93-96]().

### SubscriptionSection
Scira supports a dual-provider subscription model:
*   **Polar**: International payments (USD).
*   **DodoPayments**: Regional support for India (INR).

The `SubscriptionSection` determines the `proSource` (either `'polar'` or `'dodo'`) to direct the user to the correct billing portal using `authClient.customer.portal` or `betterauthClient.dodopayments.customer.portal`.

**Sources:** [components/settings-dialog.tsx:130-180](), [components/settings-dialog.tsx:1266-1271](), [hooks/use-user-data.ts:38-52]()

---

## Usage Tracking & Analytics

The `UsageSection` visualizes user activity using `visx`-based custom charts. It tracks three primary metrics:
1.  **Daily Search Count**: Compared against `SEARCH_LIMITS.DAILY_SEARCH_LIMIT`.
2.  **Extreme Search Count**: Monthly usage tracked in the `extreme_search_usage` table [lib/db/schema.ts:192-206]().
3.  **Historical Activity**: Fetched via `getHistoricalUsage` which aggregates `message_usage` records over 7-day, 30-day, or 12-month windows.

| Feature | Table / Source | Reset Frequency |
| :--- | :--- | :--- |
| **Regular Search** | `message_usage` | Daily |
| **Extreme Search** | `extreme_search_usage` | Monthly |
| **Agent Modes** | `agent_mode_usage_events` | Per Request |

**Sources:** [components/settings-dialog.tsx:844-1068](), [lib/db/queries.ts:12-16](), [lib/constants.ts:43]()

---

## Preferences & Customization

### The `useSyncedPreferences` Hook
Most UI-level preferences (like theme, search provider, and layout) are managed by the `useSyncedPreferences` hook. This hook synchronizes state between the React application and `localStorage`, ensuring preferences persist across sessions without requiring a database round-trip for every UI render.

**Sources:** [hooks/use-synced-preferences.ts:1-50](), [components/settings-dialog.tsx:25]()

### Search & AI Configuration
Users can configure the following behavioral settings in the `PreferencesSection`:

*   **Search Provider**: Choice between `exa`, `firecrawl`, `parallel`, or `tavily`.
*   **Extreme Search Provider**: Choice between `exa` or `parallel`.
*   **Custom Instructions**: System-wide directives stored in the `custom_instructions` table [lib/db/schema.ts:228-237]().
*   **Ordering**: Users can drag-and-drop to reorder `SearchGroupId` items or AI models. This order is saved as an array of IDs in `localStorage`.

```mermaid
sequenceDiagram
    participant U as User
    participant SD as SettingsDialog
    participant SA as Server Actions (app/actions.ts)
    participant DB as PostgreSQL

    U->>SD: Update Custom Instructions
    SD->>SA: saveCustomInstructions(content)
    SA->>DB: UPSERT INTO custom_instructions
    DB-->>SA: Success
    SA-->>SD: Invalidate Query ['custom-instructions']
    SD->>U: Show Success Toast
```

**Sources:** [components/settings-dialog.tsx:337-750](), [app/actions.ts:34-36]()

---

## External Integrations

### Memories (Supermemory)
The `MemoriesSection` provides an interface for the personal memory system. It uses `useInfiniteQuery` to fetch paginated memory items from the Supermemory API. Users can view and delete individual memories, which are then removed from the vector store via `deleteMemory` [lib/memory-actions.ts]().

### Connectors
Connectors allow Scira to index external data sources. The `ConnectorsSection` manages OAuth flows for:
*   **Google Drive** (`gdrive`)
*   **Notion** (`notion`)
*   **OneDrive** (Future support)

The system tracks the "sync status" (document chunk count) by polling the `/api/preferences` or using server actions like `getConnectorSyncStatusAction`.

**Sources:** [components/settings-dialog.tsx:1592-1761](), [components/settings-dialog.tsx:1763-2131](), [app/actions.ts:37-41]()

---

## Implementation Details: Preferences API

While many settings are client-side, the `/api/preferences` endpoint (and associated server actions) handles sensitive or synchronized data.

### Key Functions and Entities

| Entity | Role | Location |
| :--- | :--- | :--- |
| `userPreferences` | Table storing per-user settings like `searchProvider` or `language`. | [lib/db/schema.ts:217-226]() |
| `saveCustomInstructions` | Action to persist AI behavioral directives. | [app/actions.ts:35]() |
| `getSearchGroups` | Utility to retrieve the list of available search modes for reordering. | [lib/utils.ts:76]() |
| `AreaChart` | Custom `visx` component used in `UsageSection` for analytics. | [components/charts/area-chart.tsx:109]() |

**Sources:** [lib/db/schema.ts:217-237](), [components/settings-dialog.tsx:109-113]()

---

# Page: Chat History & Management

# Chat History & Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/search/[id]/page.tsx](app/search/[id]/page.tsx)
- [app/searches/page.tsx](app/searches/page.tsx)
- [components/chat-history-dialog.tsx](components/chat-history-dialog.tsx)
- [hooks/use-chat-prefetch.ts](hooks/use-chat-prefetch.ts)
- [lib/db/chat-queries.ts](lib/db/chat-queries.ts)
- [lib/search-utils.ts](lib/search-utils.ts)
- [proxy.ts](proxy.ts)

</details>



## Purpose and Scope

This document describes the chat history and management system in Scira, including CRUD operations for chats, title generation, visibility control, pagination, search, and chat branching. This system allows users to organize, search, and manage their conversation history across multiple sessions using both client-side dialogs and dedicated history pages.

For information about the chat interface and message rendering, see [ChatInterface Component](4.1). For authentication and user management, see [Authentication & Authorization](7.1). For settings and preferences management, see [Settings & Preferences](7.2).

---

## System Overview

The chat history management system provides a complete solution for persisting and organizing user conversations. It handles chat lifecycle operations, automatic title generation, visibility control (public/private), pagination for efficient data loading, and specialized UI components for history exploration.

### Chat Data Model

```mermaid
erDiagram
    chat ||--o{ message : "contains"
    chat ||--|| user : "owned by"
    
    chat {
        string id PK
        string userId FK
        string title
        string visibility
        timestamp createdAt
        timestamp updatedAt
        boolean isPinned
    }
    
    message {
        string id PK
        string chatId FK
        string role
        jsonb parts
        jsonb attachments
        timestamp createdAt
    }
    
    user {
        string id PK
        string email
        string name
    }
```

**Chat Lifecycle States**

| State | Description | Visibility Options |
|-------|-------------|-------------------|
| Active | Chat is accessible and editable | `private`, `public` |
| Pinned | Chat is prioritized in history lists | `private`, `public` |
| Deleted | Chat is removed from database | N/A |

Sources: [lib/db/schema.ts:153-176](), [lib/db/schema.ts:178-220]()

---

## Chat CRUD Operations

### Fetching User Chats

The system provides multiple server actions for retrieving chat data with pagination support, primarily through `app/actions.ts`.

#### getUserChats() and loadMoreChats()

Fetches chats for a user with cursor-based pagination. `loadMoreChats` is a wrapper specifically designed for infinite scroll scenarios, loading chats created before a specific chat ID.

Sources: [app/actions.ts:2198-2220](), [app/actions.ts:2223-2243]()

#### getChatWithInitialMessages()

An optimized query located in `lib/db/chat-queries.ts` that retrieves a chat record and its first page of messages (default limit 20) in a single logical flow to reduce waterfalling during page loads.

Sources: [lib/db/chat-queries.ts:41-89]()

### Chat Search and Filtering

#### searchChatsByTitle()

Searches chats by title using case-insensitive pattern matching. It uses the Drizzle `ilike` operator for efficient database-level filtering.

Sources: [app/actions.ts:3604-3645]()

#### extractChatSearchableText()

A utility function that combines the chat title with the text content of the first user message to provide a richer context for semantic or client-side fuzzy searches.

Sources: [lib/search-utils.ts:7-30]()

### Deleting Chats

#### deleteChat() and bulkDeleteChats()

`deleteChat` handles single chat removal, while `bulkDeleteChats` utilizes `Promise.all` to execute multiple deletions in parallel. Deletion of a chat triggers a cascade delete of all associated messages at the database level.

Sources: [app/actions.ts:2246-2257](), [app/actions.ts:2260-2281]()

---

## UI Components

### Chat History Dialog

The `ChatHistoryDialog` component provides a sophisticated command-palette style interface for managing history.

```mermaid
graph TD
    subgraph "ChatHistoryDialog (Client Component)"
        A["CommandDialog"] --> B["Search Input"]
        B --> C["Categorized Groups"]
        C --> D["Today"]
        C --> E["Yesterday"]
        C --> F["This Week"]
        C --> G["Older"]
    end
    
    subgraph "Data Fetching"
        H["useInfiniteQuery (TanStack)"] --> I["loadMoreChats (Server Action)"]
        I --> J["Database"]
    end
    
    B -- "Fuzzy Search" --> C
    H -- "Populates" --> C
```

**Key Features:**
- **Categorization**: Chats are grouped by date using `categorizeChatsByDate` [components/chat-history-dialog.tsx:112-141]().
- **Fuzzy Search**: Implements a custom `fuzzySearch` algorithm for title matching [components/chat-history-dialog.tsx:213-231]().
- **Prefetching**: Uses the `useChatPrefetch` hook to pre-load chat routes when the user hovers over history items [hooks/use-chat-prefetch.ts:7-46]().
- **Infinite Scroll**: Monitors scroll position to trigger `fetchNextPage` from TanStack Query [components/chat-history-dialog.tsx:59-60]().

Sources: [components/chat-history-dialog.tsx:4-56](), [hooks/use-chat-prefetch.ts:7-46]()

### Searches Page (`/searches`)

The `/searches` route provides a full-page view for chat management. It uses the `SearchesPage` component wrapped in a `SidebarLayout`.

- **Access Control**: The page redirects non-authenticated users to `/sign-in` [app/searches/page.tsx:55-59]().
- **Skeleton State**: Displays a `SearchesPageSkeleton` while user data or chat history is loading [app/searches/page.tsx:10-48]().

Sources: [app/searches/page.tsx:1-81]()

---

## The `/search/[id]` Route

The dynamic route `/search/[id]` is the primary entry point for viewing existing chats. It implements several performance and reliability optimizations.

### Optimized Loading Sequence

```mermaid
sequenceDiagram
    participant Browser
    participant Page as search/[id]/page.tsx
    participant DB_Replica as Database (Replica)
    participant DB_Primary as Database (Primary)

    Browser->>Page: GET /search/123
    Page->>DB_Replica: getChatWithUserAndInitialMessages
    
    alt Replica Lag / Missing Data
        DB_Replica-->>Page: null / empty messages
        Page->>DB_Primary: getChatWithMessagesFromPrimaryWithBackoff
        DB_Primary-->>Page: Fresh Chat Data
    else Data Found
        DB_Replica-->>Page: Chat + Messages
    end
    
    Page->>Browser: Render ChatInterface
```

**Key Implementation Details:**
- **Primary Fallback with Backoff**: Since scheduled "Lookouts" or server-side agents might create chats that haven't propagated to read replicas yet, the page includes a `getChatWithMessagesFromPrimaryWithBackoff` function. It retries the primary database for up to 15 seconds [app/search/[id]/page.tsx:51-69]().
- **Visibility Guards**: If a chat is marked `private`, the server checks if the session user ID matches the `chat.userId`. If not, it returns `notFound()` or redirects to sign-in [app/search/[id]/page.tsx:163-177]().
- **Metadata Generation**: The `generateMetadata` function fetches the chat title to populate OpenGraph and Twitter cards dynamically [app/search/[id]/page.tsx:72-116]().

Sources: [app/search/[id]/page.tsx:1-197](), [lib/db/chat-queries.ts:92-143]()

---

## Title Generation

### generateTitleFromUserMessage()

Automatically generates a concise chat title (3-4 words) from the first user message using the `scira-name` AI model.

**Model Configuration:**
- **Model**: `scira-name` (routed to Google provider) [app/actions.ts:223]().
- **Constraint**: The prompt specifically instructs the model to avoid quotes, colons, or markdown [app/actions.ts:215-221]().

Sources: [app/actions.ts:210-243]()

---

## Visibility and Branching

### Visibility Control

Users can toggle chat visibility between `public` and `private`. This is handled by the `updateChatVisibility` server action, which updates the `visibility` column in the `chat` table.

Sources: [app/actions.ts:2284-2315]()

### Chat Branching (`branchOutChat`)

Branching allows a user to create a new conversation starting from a specific point in an existing one.
1. **Selection**: User selects a message pair to branch from.
2. **Cloning**: A new chat record is created with a new `uuidv7` ID [app/actions.ts:2385]().
3. **Message Injection**: The selected user and assistant messages are saved to the new chat [app/actions.ts:2417-2432]().

Sources: [app/actions.ts:2369-2438]()

---

## Middleware and Protection

The `proxy.ts` file (Middleware) ensures that protected history routes like `/searches` are only accessible to authenticated users.

- **Session Check**: Uses `getSessionCookie(request)` to verify authentication [proxy.ts:33]().
- **Protected Routes**: The `protectedRoutes` array includes `/searches` and `/settings` [proxy.ts:5]().

Sources: [proxy.ts:1-62]()

---

# Page: Subscription & Pro Features

# Subscription & Pro Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/pricing/_component/pricing-table.tsx](app/pricing/_component/pricing-table.tsx)
- [app/pricing/page.tsx](app/pricing/page.tsx)
- [components/message-parts/index.tsx](components/message-parts/index.tsx)
- [components/settings-dialog.tsx](components/settings-dialog.tsx)
- [lib/db/queries.ts](lib/db/queries.ts)
- [lib/db/schema.ts](lib/db/schema.ts)
- [lib/discount.ts](lib/discount.ts)
- [lib/subscription.ts](lib/subscription.ts)

</details>



This page documents the subscription system in Scira, covering the Pro and Max tiers, payment integration with Polar and DodoPayments, pricing structures, student discounts, and the technical implementation of feature gating.

---

## Overview

Scira implements a multi-tier subscription model (Free, Pro, and Max) to manage access to advanced AI models and high-resource features. The system handles regional pricing (specifically for the Indian market), student discount verification via email domains, and proration for tier upgrades.

---

## Subscription Tiers & Feature Gating

The application defines specific capabilities and limits for each tier, primarily controlled via `lib/constants.ts` and enforced through server actions and UI components.

### Tier Comparison

| Feature | Free | Pro | Max |
| :--- | :--- | :--- | :--- |
| **Daily Searches** | 50 [lib/constants.ts:135-135]() | Unlimited | Unlimited |
| **Search Modes** | 13 modes | All 18 modes | All 18 modes |
| **Base AI Models** | Basic only | All base models | All base models |
| **Max AI Models** | ❌ | ❌ | ✅ (Claude 3.7/4.5, Gemini 2.0) |
| **Advanced Tools** | ❌ | Extreme, Connectors, Memory | Extreme, Connectors, Memory |
| **Special Features** | ❌ | Voice, XQL, Canvas, Lookout | Voice, XQL, Canvas, Lookout |

**Sources:** [app/pricing/_component/pricing-table.tsx:71-93](), [lib/constants.ts:134-142]()

### Technical Implementation of Gating

Feature gating is implemented by checking the user's subscription status against model and tool configurations.

```mermaid
graph TD
    subgraph "Code Entity Space"
        UserContext["useIsProUser()"]
        SubQueries["getComprehensiveProStatus()"]
        Schema["dodosubscription / subscription tables"]
        PricingTable["PricingTable Component"]
    end

    subgraph "Logic Flow"
        Auth["auth.api.getSession()"] --> SubCheck["getSubscriptionDetails()"]
        SubCheck --> SubQueries
        SubQueries -->|"SQL Select"| Schema
        SubQueries --> Result["{ isProUser, source }"]
        Result --> UserContext
        UserContext -->|"Gate UI"| PricingTable
    end

    subgraph "Natural Language Space"
        "Check if user is Pro"
        "Query Database for active sub"
        "Render 'Max' or 'Pro' badges"
    end
```

**Diagram: Subscription Status Resolution**
**Sources:** [lib/subscription.ts:123-167](), [lib/db/queries.ts:59-71](), [components/settings-dialog.tsx:130-180]()

---

## Payment Integration

Scira utilizes two primary payment providers to handle global and regional transactions.

### 1. Polar Integration
Polar is used for global subscriptions. Data is synchronized via webhooks into the `subscription` table.
- **Table**: `subscription` [lib/db/schema.ts:158-189]()
- **Fields**: `productId`, `status`, `currentPeriodEnd`, `cancelAtPeriodEnd`.

### 2. DodoPayments (Indian Market & UPI)
DodoPayments handles the Indian market, providing support for INR and UPI payments.
- **Table**: `dodosubscription` [lib/db/schema.ts:228-259]()
- **Logic**: The system checks for `active` or `cancelled` (but not yet expired) statuses to grant access [lib/subscription.ts:63-69]().

### Comprehensive Pro Status
The function `getComprehensiveProStatus` in `lib/subscription.ts` uses the `flow` utility from `better-all` to race/parallelize checks against both Polar and DodoPayments databases, returning as soon as an active subscription is found [lib/subscription.ts:123-167]().

---

## Pricing, Discounts & Proration

### Regional Pricing (INR/UPI)
The system detects if a user is in India using the `useLocation` hook [app/pricing/_component/pricing-table.tsx:98](). If detected, the pricing table displays INR values and routes checkout through DodoPayments.

### Student Discounts
Discounts are applied based on email domain verification.
- **Logic**: `isStudentEmail` checks if the domain ends in `.edu`, `.ac.in`, or `.edu.in` [lib/discount.ts:16-37]().
- **Configuration**: Valid domains are fetched from Vercel Edge Config (`student_domains`) with a hardcoded fallback [lib/discount.ts:54-69]().
- **Result**: Prices are dropped to $5/month or ₹450/month [lib/discount.ts:89-90]().

### Proration & Upgrades
When a user upgrades from **Pro** to **Max**, the system provides a proration preview using `previewMaxUpgrade` [app/pricing/_component/pricing-table.tsx:107-124]().
- **Line Items**: Displays `unit_price`, `subtotal`, and `proration_factor` to the user before confirmation [app/pricing/_component/pricing-table.tsx:113-123]().
- **Action**: The `upgradeToMax` server action handles the final transition [app/pricing/_component/pricing-table.tsx:25]().

---

## Data Flow: Subscription Verification

The following diagram maps the relationship between the database schema and the subscription verification logic.

```mermaid
classDiagram
    class User {
        +String id
        +String email
        +Boolean isProUser
    }
    class dodosubscription {
        +String id
        +String status
        +DateTime currentPeriodEnd
        +Boolean cancelAtPeriodEnd
    }
    class subscription {
        +String id
        +String status
        +DateTime currentPeriodEnd
    }
    class SubscriptionService {
        +getComprehensiveProStatus(userId)
        +checkDodoSubscriptionProStatus(userId)
        +getSubscriptionDetails()
    }

    User "1" -- "0..*" dodosubscription : has
    User "1" -- "0..*" subscription : has
    SubscriptionService ..> dodosubscription : queries
    SubscriptionService ..> subscription : queries
```

**Diagram: Subscription Entity Relationships**
**Sources:** [lib/db/schema.ts:158-189](), [lib/db/schema.ts:228-259](), [lib/subscription.ts:123-167]()

---

## Feature Gating Implementation

Feature gating is enforced at multiple levels:

1.  **UI Level**: Components like `ModelSelectorDialog` or `GroupModeToggle` check `isProUser` to disable options or show the `UpgradeDialog` [components/settings-dialog.tsx:115-127]().
2.  **Server Action Level**: Actions like `enhancePrompt` or `createConnectorAction` re-verify subscription status before execution [app/actions.ts:245-290]().
3.  **Search API**: The `/api/search` route checks tier-based limits for "Extreme Search" and "Lookouts" [lib/constants.ts:135-142]().

### Usage Caching
To reduce database load, subscription status is cached using `performance-cache.ts`.
- `getDodoProStatus(userId)`: Retrieves cached status [lib/subscription.ts:75-79]().
- `setDodoProStatus(userId, statusData)`: Updates cache with subscription end dates [lib/subscription.ts:108-108]().

**Sources:** [lib/subscription.ts:72-119](), [lib/db/queries.ts:26-26](), [lib/performance-cache.ts]()

---

## User Interface: Pricing Table

The `PricingTable` component (`app/pricing/_component/pricing-table.tsx`) is the central hub for subscription management.

- **Proration Preview**: Uses `useState` to store `maxUpgradePreview` and `proDowngradePreview` [app/pricing/_component/pricing-table.tsx:108-144]().
- **Currency Toggle**: Automatically switches between USD and INR based on `location.isIndia` [app/pricing/_component/pricing-table.tsx:170-173]().
- **Student Verification**: Integrates `StudentDomainRequestButton` for users whose domains aren't automatically recognized [app/pricing/_component/pricing-table.tsx:33]().

**Sources:** [app/pricing/_component/pricing-table.tsx:95-180](), [app/pricing/page.tsx:7-26]()

---

# Page: Usage Tracking & Rate Limiting

# Usage Tracking & Rate Limiting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/pricing/_component/pricing-table.tsx](app/pricing/_component/pricing-table.tsx)
- [components/message-parts/index.tsx](components/message-parts/index.tsx)
- [components/settings-dialog.tsx](components/settings-dialog.tsx)
- [create_indexes.sql](create_indexes.sql)
- [hooks/use-usage-data.ts](hooks/use-usage-data.ts)
- [lib/auth-utils.ts](lib/auth-utils.ts)
- [lib/auth.ts](lib/auth.ts)
- [lib/db/queries.ts](lib/db/queries.ts)
- [lib/db/schema.ts](lib/db/schema.ts)
- [lib/performance-cache.ts](lib/performance-cache.ts)

</details>



## Purpose and Scope

This document describes the usage tracking and rate limiting systems in Scira, including how search requests are counted, cached, and enforced against tier-specific quotas. The system implements a multi-tier approach with different limits for unauthenticated users, authenticated free users, and Pro subscribers.

For authentication and authorization details, see [7.1](). For subscription management and Pro features, see [7.4](). For AI model access control, see [3.2]().

## System Overview

The usage tracking and rate limiting system operates at three distinct enforcement levels:

```mermaid
graph TB
    Request["Incoming Search Request"]
    
    subgraph "Level 1: Unauthenticated"
        UnauthCheck["User authenticated?"]
        UnauthLimit["Upstash Rate Limit IP-based"]
        UnauthDeny["429: Rate Limited Sign in for more"]
    end
    
    subgraph "Level 2: Authenticated Free"
        AuthCheck["Has Pro subscription?"]
        UsageCheck["Check Usage Count Redis Cache"]
        DailyLimit["< 100/day?"]
        ExtremeLimit["< 3/month extreme?"]
        AuthDeny["429: Limit Reached Show upgrade"]
    end
    
    subgraph "Level 3: Pro User"
        BypassCheck["shouldBypassRateLimits()"]
        ProAccess["Unlimited Access No tracking"]
    end
    
    Request --> UnauthCheck
    UnauthCheck -->|"No"| UnauthLimit
    UnauthLimit -->|"Exceeded"| UnauthDeny
    UnauthLimit -->|"Allowed"| Process["Process Request"]
    
    UnauthCheck -->|"Yes"| AuthCheck
    AuthCheck -->|"No"| UsageCheck
    UsageCheck --> DailyLimit
    DailyLimit -->|"No"| AuthDeny
    DailyLimit -->|"Yes"| ExtremeLimit
    ExtremeLimit -->|"No (if extreme)"| AuthDeny
    ExtremeLimit -->|"Yes"| Process
    
    AuthCheck -->|"Yes"| BypassCheck
    BypassCheck --> ProAccess
    ProAccess --> Process
    
    Process --> Increment["Increment Usage Invalidate Cache"]
```

**Sources:** [app/api/search/route.ts:79-85](), [app/api/search/route.ts:185-201](), [app/api/search/route.ts:808-821]()

## Usage Limits Configuration

The system defines tier-specific limits in the `SEARCH_LIMITS` constant [lib/constants.ts]():

| Tier | Daily Searches | Extreme Searches/Month | Notes |
|------|----------------|------------------------|-------|
| **Unauthenticated** | IP-based rate limit | Not allowed | Enforced by Upstash |
| **Free (Authenticated)** | 100 | 3 | Database-tracked |
| **Pro** | Unlimited | Unlimited | No tracking |

**Free Tier Daily Limit**: 100 searches per day [lib/constants.ts:43]().  
**Extreme Search Limit**: 3 extreme searches per month for free users [lib/constants.ts:43]().

**Sources:** [app/api/search/route.ts:199](), [app/api/search/route.ts:814-819](), [lib/constants.ts:43]()

## Usage Tracking Implementation

### Database Schema and Tracking

Usage data is stored in PostgreSQL using specialized tracking tables defined in [lib/db/schema.ts]().

```mermaid
graph LR
    subgraph "Database Tables (lib/db/schema.ts)"
        Users["user"]
        Messages["message"]
        UsageDaily["message_usage"]
        UsageExtreme["extreme_search_usage"]
    end
    
    subgraph "Tracking Logic (app/actions.ts)"
        GetCount["getUserMessageCount"]
        GetExtreme["getExtremeSearchUsageCount"]
        Increment["incrementMessageUsage"]
        IncrementExtreme["incrementExtremeSearchUsage"]
    end
    
    Users --> GetCount
    UsageDaily --> GetCount
    
    Users --> GetExtreme
    UsageExtreme --> GetExtreme
    
    Increment --> UsageDaily
    IncrementExtreme --> UsageExtreme
```

**Sources:** [lib/db/schema.ts:192-211](), [lib/db/schema.ts:223-239](), [app/actions.ts:2457-2581]()

### Core Tracking Functions

The system provides primary usage tracking functions defined as server actions in [app/actions.ts]():

| Function | Purpose | Returns | Caching |
|----------|---------|---------|---------|
| `getUserMessageCount(user)` | Get daily search count | `{ count, error }` | `usageCountCache` |
| `getExtremeSearchUsageCount(user)` | Get monthly extreme search count | `{ count, error }` | `usageCountCache` |
| `incrementMessageUsage(userId)` | Increment daily counter | Success status | Invalidates cache |
| `incrementExtremeSearchUsage(userId)` | Increment extreme search counter | Success status | Invalidates cache |

**Sources:** [app/actions.ts:2457-2488](), [app/actions.ts:2549-2581](), [app/actions.ts:2525-2547]()

### Caching Strategy via PerformanceCache

The system uses an in-memory `PerformanceCache` with a doubly-linked list for O(1) LRU eviction to minimize database load.

```mermaid
sequenceDiagram
    participant API["/api/search"]
    participant Actions["app/actions.ts"]
    participant Cache["usageCountCache (lib/performance-cache.ts)"]
    participant DB["PostgreSQL"]
    
    API->>Actions: getUserMessageCount(user)
    Actions->>Actions: createMessageCountKey(userId)
    Actions->>Cache: get(cacheKey)
    
    alt Cache Hit
        Cache-->>Actions: Cached number
    else Cache Miss
        Actions->>DB: Query message_usage
        DB-->>Actions: Count
        Actions->>Cache: set(cacheKey, count)
    end
    
    Actions-->>API: { count, error }
    
    Note over API: Process request
    
    API->>Actions: incrementMessageUsage(userId)
    Actions->>DB: UPSERT message_usage
    Actions->>Cache: delete(cacheKey)
```

**Cache Key Format**:
- Message count: `createMessageCountKey(userId)` [lib/performance-cache.ts:204]()
- Extreme search count: `createExtremeCountKey(userId)` [lib/performance-cache.ts:205]()

**Sources:** [lib/performance-cache.ts:22-183](), [app/actions.ts:2467-2482](), [app/actions.ts:2539-2540]()

## Rate Limiting Strategies

### 1. Unauthenticated Rate Limiting

For users without authentication, the system uses Upstash's rate limiting service with IP-based identification.

**Implementation**:
- **Identifier**: IP address + User-Agent hash from `getClientIdentifier(req)` [app/api/search/route.ts:322-325]().
- **Provider**: Upstash Rate Limit.
- **Error Response**: 429 with limit details and reset time [app/api/search/route.ts:340-351]().

**Sources:** [app/api/search/route.ts:322-351](), [lib/rate-limit.ts]()

### 2. Authenticated Free User Limits

Free authenticated users face two types of limits enforced through database queries and cache checks:

- **Daily Search Limit**: Checked via `getUserMessageCount(user)` [app/api/search/route.ts:185](). If count >= `SEARCH_LIMITS.DAILY_SEARCH_LIMIT` (100), the request is blocked.
- **Extreme Search Limit**: Checked via `getExtremeSearchUsageCount(user)` when `group === 'extreme'` [app/api/search/route.ts:188]().

**Sources:** [app/api/search/route.ts:185-201](), [app/actions.ts:2549-2581]()

### 3. Rate Limit Bypass Logic

The `shouldBypassRateLimits(model, user)` logic determines if rate limits should be skipped:

**Bypass Criteria**:
- User is a Pro subscriber (`user.isProUser === true`) [app/api/search/route.ts:198]().
- Model configuration has `freeUnlimited: true` flag [ai/providers.ts]().

**Sources:** [app/api/search/route.ts:198-201](), [ai/models.ts]()

## Limit Enforcement in Search API

### Critical Checks Implementation

The `initializeChatAndChecks()` function in [app/api/search/route.ts]() performs parallel checks for authenticated users.

**For Pro Users** [app/api/search/route.ts:156-176]():
- Skip usage checks entirely.
- Return `shouldBypassLimits: true`.

**For Free Users** [app/api/search/route.ts:178-226]():
- Parallel fetch: `getUserMessageCount()` and `getExtremeSearchUsageCount()`.
- Validate count < 100 for daily limit.
- Return usage counts in result for downstream logic.

**Sources:** [app/api/search/route.ts:110-263]()

### Usage Increment After Success

Usage is incremented in the `onFinish` callback of the AI stream:

```typescript
// Pseudocode from app/api/search/route.ts:801-826
onFinish: async (event) => {
  if (user?.id && event.finishReason === 'stop') {
    if (!shouldBypassRateLimits(model, user)) {
      await incrementMessageUsage({ userId: user.id });
    }
    if (group === 'extreme' && extremeSearchUsed) {
      await incrementExtremeSearchUsage({ userId: user.id });
    }
  }
}
```

**Sources:** [app/api/search/route.ts:801-826]()

## Performance Cache (`lib/performance-cache.ts`)

Scira implements a custom `PerformanceCache` class to handle in-memory data with TTL and size limits.

| Instance | Purpose | TTL | Max Size |
|----------|---------|-----|----------|
| `usageCountCache` | Daily search counts | 5 min | 2000 users |
| `proUserStatusCache` | Pro status check | 30 min | 1000 users |
| `dodoProStatusCache` | Dodo-specific Pro status | 30 min | 1000 users |

**Eviction Policy**: Uses a doubly-linked list (`LRUNode<T>`) to provide O(1) removal of the least recently used item when `maxSize` is reached [lib/performance-cache.ts:127-133]().

**Sources:** [lib/performance-cache.ts:22-55](), [lib/performance-cache.ts:188-198]()

## Historical Usage Tracking

The `getHistoricalUsage()` action provides time-series usage data for the user profile.

**Data Structure**:
- Returns an array of `{ date: string, count: number, level: number }` [app/actions.ts:2660-2664]().
- **Levels**: 0 (none) to 4 (high usage, >13 messages) [app/actions.ts:2652-2658]().

**Sources:** [app/actions.ts:2621-2676]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [app/actions.ts](app/actions.ts)
- [env/client.ts](env/client.ts)
- [env/server.ts](env/server.ts)
- [lib/tools/index.ts](lib/tools/index.ts)
- [lib/tools/supermemory.ts](lib/tools/supermemory.ts)
- [lib/utils.ts](lib/utils.ts)

</details>



This document covers advanced capabilities in Scira that extend beyond basic chat and search functionality. These features enable automated research workflows, personal data integration, persistent memory management, and deep technical analysis.

The primary advanced features are:
- **Scheduled Lookouts**: Recurring research tasks executed via cron schedules. For details, see [Scheduled Lookouts](#8.1).
- **Connectors**: Integration with external data sources (Google Drive, Notion, OneDrive) via Supermemory. For details, see [Connectors & External Data](#8.2).
- **Memory System**: Personal memory storage and retrieval for contextual AI interactions. For details, see [Memory System](#8.3).
- **MCP Integration**: Model Context Protocol for connecting local and remote tools. For details, see [MCP (Model Context Protocol) Integration](#8.4).
- **Extreme Search & Canvas**: Multi-step deep research and interactive visual dashboards. For details, see [Extreme Search & Canvas Mode](#8.5).
- **XQL (X Query Language)**: Advanced querying for X (Twitter) post analysis. For details, see [XQL — X Query Language](#8.6).

---

## Scheduled Lookouts System

Scheduled Lookouts enable users to configure recurring research tasks that execute automatically on cron schedules. The system uses Upstash QStash as the serverless message queue and scheduling infrastructure.

### Architecture Overview

```mermaid
graph TB
    subgraph "Client Layer"
        UI["lookout-card / lookout-form"]
        Status["run-status-badge"]
    end
    
    subgraph "Server Actions [app/actions.ts]"
        CreateLookout["createLookout()"]
        GetLookouts["getLookoutsByUserId()"]
        UpdateLookout["updateLookout()"]
        DeleteLookout["deleteLookout()"]
    end
    
    subgraph "Database [lib/db/schema.ts]"
        LookoutsTable["lookout table"]
    end
    
    subgraph "Infrastructure"
        QStashClient["QStash Client"]
        CronParser["CronExpressionParser"]
    end
    
    subgraph "Execution"
        ExecuteAPI["/api/lookout route"]
        SearchAPI["/api/search"]
    end
    
    UI --> CreateLookout
    CreateLookout --> CronParser
    CreateLookout --> LookoutsTable
    CreateLookout --> QStashClient
    QStashClient --> ExecuteAPI
    ExecuteAPI --> SearchAPI
```

**Diagram: Scheduled Lookouts Execution Flow**

Sources: [app/actions.ts:37-42](), [env/server.ts:43](), [app/actions.ts:63]()

For technical implementation details, including QStash integration and cron scheduling with `CRON_TZ`, see [Scheduled Lookouts](#8.1).

---

## Connectors & Memory System

Scira integrates with the **Supermemory** ecosystem to provide both external data connectivity and personal long-term memory.

### Integration Architecture

```mermaid
graph TD
    subgraph "User Context"
        Memory["Memory System"]
        Connectors["Connectors System"]
    end

    subgraph "Tools [lib/tools/]"
        MemTools["createMemoryTools()"]
        ConnTools["createConnectorsSearchTool()"]
    end

    subgraph "External [Supermemory API]"
        SM_API["Supermemory Cloud"]
        GDrive["Google Drive"]
        Notion["Notion"]
        OneDrive["OneDrive"]
    end

    Memory --> MemTools
    Connectors --> ConnTools
    MemTools --> SM_API
    ConnTools --> SM_API
    SM_API --> GDrive
    SM_API --> Notion
    SM_API --> OneDrive
```

**Diagram: Personal Data & Memory Integration**

Sources: [lib/tools/supermemory.ts:1-9](), [lib/tools/connectors-search.ts:1-10](), [env/server.ts:45]()

- **Connectors**: Documented in [Connectors & External Data](#8.2), this system manages OAuth flows for Google Drive, Notion, and OneDrive.
- **Memory**: Documented in [Memory System](#8.3), this uses `userId`-scoped `containerTags` to save and search personal facts using `search_memories` and `add_memory` tools.

---

## MCP (Model Context Protocol)

Scira supports the Model Context Protocol (MCP), allowing the AI to interact with a growing ecosystem of third-party tools and "Apps".

| Component | Role | File Reference |
|-----------|------|----------------|
| **McpServerList** | UI for managing connected MCP servers | `components/mcp/mcp-server-list.tsx` |
| **OAuth Flow** | Handles managed credentials for MCP apps | `lib/mcp/oauth.ts` |
| **AppBridge** | Secure iframe sandboxing for MCP app UIs | `components/mcp/app-bridge.tsx` |
| **API Routes** | Endpoints for server management and tool calling | `/api/mcp/*` |

For details on encryption, `PostMessageTransport`, and elicitation cards, see [MCP (Model Context Protocol) Integration](#8.4).

Sources: [env/server.ts:48-61](), [lib/utils.ts:117-124]()

---

## Extreme Search & Canvas Mode

For complex queries requiring more than a single search, Scira provides **Extreme Search** and **Canvas Mode**.

- **Extreme Search**: A high-agency tool (`extremeSearchTool`) that performs multi-step planning, executes Python code via **Daytona**, and stores artifacts in R2.
- **Canvas Mode**: A specialized UI mode that uses the `scira-code` model to generate interactive dashboards and visual reports using a `json-render` catalog.

For details on the multi-step planning logic and Canvas CSS animations, see [Extreme Search & Canvas Mode](#8.5).

Sources: [lib/tools/extreme-search.ts:1-25](), [lib/utils.ts:207-214](), [env/server.ts:13]()

---

## XQL — X Query Language

XQL is an advanced feature for Pro users that provides a domain-specific language for querying X (Twitter) posts with high precision.

- **Interface**: Located at `/xql`, it provides a dedicated environment for tweet analysis.
- **Tooling**: Uses the `x-search` tool (powered by Grok) to execute complex queries.
- **Rendering**: Utilizes `react-tweet` for high-fidelity post display.

For the XQL grammar and Pro gating logic, see [XQL — X Query Language](#8.6).

Sources: [lib/tools/x-search.ts:1-10](), [lib/utils.ts:94-99](), [env/server.ts:8]()

---

## Feature Access Control

Advanced features are typically gated behind Pro or Max subscription tiers.

| Feature | Group ID | Requirement |
|---------|----------|-------------|
| Connectors | `connectors` | Pro + Auth |
| Memory | `memory` | Auth |
| Apps (MCP) | `mcp` | Pro + Auth |
| Extreme Search | `extreme` | Auth |
| Canvas | `canvas` | Pro + Auth |
| XQL | N/A | Pro |

Sources: [lib/utils.ts:77-216]()

---

# Page: Scheduled Lookouts

# Scheduled Lookouts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/lookout/route.ts](app/api/lookout/route.ts)
- [app/lookout/page.tsx](app/lookout/page.tsx)

</details>



## Purpose and Scope

The **Scheduled Lookouts** feature enables Pro users to automate recurring or one-time research tasks. Lookouts function as persistent agents that execute deep research at defined intervals, leveraging the platform's multi-step reasoning capabilities and search tools to deliver synthesized reports.

This document details the technical implementation of the lookout lifecycle, including the frontend management interface, the backend scheduling logic via Upstash QStash, and the execution pipeline in the `/api/lookout` route.

---

## System Architecture

The lookout system is split between a management plane (Server Actions and UI) and an execution plane (API Route and QStash).

### Component & Data Flow Diagram

```mermaid
graph TD
    subgraph "Frontend [app/lookout/page.tsx]"
        LC["LookoutCard"]
        LF["LookoutForm"]
        RSB["RunStatusBadge"]
        ULH["useLookouts hook"]
    end

    subgraph "Server Actions [app/actions.ts]"
        CSL["createScheduledLookout"]
        ULA["updateLookoutAction"]
        DLA["deleteLookoutAction"]
    end

    subgraph "External Scheduler"
        QS["Upstash QStash"]
    end

    subgraph "Execution Plane [app/api/lookout/route.ts]"
        ALR["/api/lookout POST"]
        EST["extremeSearchTool"]
        EML["sendLookoutCompletionEmail"]
    end

    subgraph "Persistence [lib/db/queries.ts]"
        DB[("Drizzle / Postgres")]
    end

    LF -->|Calls| CSL
    ULH -->|Queries| DB
    CSL -->|Schedules| QS
    CSL -->|Persists| DB
    QS -->|Webhook| ALR
    ALR -->|Invokes| EST
    ALR -->|Notifies| EML
    ALR -->|Updates| DB
```

Sources: [app/lookout/page.tsx:33-36](), [app/api/lookout/route.ts:1-27](), [app/actions.ts:2948-3118]()

---

## Scheduling Logic

Scira uses `cron-parser` to handle complex scheduling and `CRON_TZ` prefixes to ensure lookouts run at the correct local time for the user.

### Frequency to Cron Conversion
The system supports five frequencies: `once`, `daily`, `weekly`, `monthly`, and `yearly`. These are converted into standard cron strings in `frequencyToCron` [app/actions.ts:2866-2896]().

- **Weekly**: Encodes the day of the week (e.g., `0 9 * * 1` for Monday at 9 AM).
- **Timezone Support**: Every recurring cron is prefixed with `CRON_TZ={timezone}` [app/actions.ts:2895]().

### Next Run Calculation
The `calculateNextRun` function [app/actions.ts:2899-2922]() determines the upcoming execution timestamp:
1. It strips the `CRON_TZ=` prefix to get the raw expression [app/actions.ts:2902-2904]().
2. It initializes a `CronExpressionParser` with the user's specific timezone [app/actions.ts:2912]().
3. It calls `interval.next().toDate()` to project the future execution date [app/actions.ts:2915]().

Sources: [app/actions.ts:2866-2922](), [app/api/lookout/route.ts:20-20]()

---

## Execution Pipeline (`/api/lookout`)

When QStash triggers the `/api/lookout` endpoint, the system performs a full agentic research cycle.

### Execution Flow

1. **Initialization**: The route retrieves the lookout configuration from the database using `getLookoutById` [app/api/lookout/route.ts:10]().
2. **Status Management**: The lookout status is updated to `running` [app/api/lookout/route.ts:13]() to provide UI feedback.
3. **Tool Orchestration**: The route initializes a suite of `STATIC_TOOLS` including `extremeSearchTool`, `webSearchTool`, and `academicSearchTool` [app/api/lookout/route.ts:198-230]().
4. **AI Research**: `streamText` is called using the `scira` provider [app/api/lookout/route.ts:4](). The agent uses the provided `prompt` to perform multi-step research.
5. **Content Processing**:
    - The research output is processed via `truncateMarkdown` [app/api/lookout/route.ts:65-195]() to ensure clean formatting for email clients.
    - It intelligently avoids breaking markdown links or code fences [app/api/lookout/route.ts:155-171]().
6. **Completion**:
    - A completion email is sent via `sendLookoutCompletionEmail` [app/api/lookout/route.ts:21]().
    - The `lastRunAt` and `nextRunAt` timestamps are updated in the database [app/api/lookout/route.ts:11-12]().

### Tool Availability in Lookouts
The lookout execution environment has access to a wide array of tools to ensure comprehensive data gathering:

| Category | Tools |
| :--- | :--- |
| **Search** | `extremeSearchTool`, `webSearchTool`, `academicSearchTool`, `xSearchTool` |
| **Finance** | `stockChartTool`, `coinDataTool`, `currencyConverterTool` |
| **Context** | `datetimeTool`, `weatherTool`, `codeContextTool` |
| **Utility** | `textTranslateTool`, `codeInterpreterTool`, `retrieveTool` |

Sources: [app/api/lookout/route.ts:30-56](), [app/api/lookout/route.ts:198-230](), [app/api/lookout/route.ts:65-195]()

---

## Frontend Components

The Lookout interface is located at `/lookout` and provides a dashboard for managing automated tasks.

### Key UI Entities

- **`LookoutForm`**: Handles creation and editing. It uses `detectedTimezone` logic to guess the user's IANA timezone (e.g., `America/New_York`) based on `Intl.DateTimeFormat` [app/lookout/page.tsx:108-175]().
- **`LookoutCard`**: Displays the lookout's title, frequency, and `nextRunAt` time. It provides actions for `testLookout`, `updateStatus` (pause/resume), and `deleteLookout` [app/lookout/page.tsx:33]().
- **`RunStatusBadge`**: A visual indicator of the lookout's current state (`active`, `paused`, `running`, `archived`).
- **`useLookouts` Hook**: Encapsulates SWR-based data fetching and mutation logic for the lookout list [app/lookout/page.tsx:94-105]().

### Pro Gating and Limits
The UI enforces strict limits defined in `LOOKOUT_LIMITS` [app/lookout/page.tsx:37]():
- **Total Limit**: Users are warned if they approach the 10-lookout cap via `TotalLimitWarning` [app/lookout/page.tsx:32]().
- **Daily Limit**: A 5-active-daily-lookout limit is enforced via `DailyLimitWarning` [app/lookout/page.tsx:32]().
- **Pro Check**: The page renders `ProUpgradeScreen` [app/lookout/page.tsx:34]() if a non-pro user attempts to access the feature.

Sources: [app/lookout/page.tsx:30-38](), [app/lookout/page.tsx:108-175](), [app/lookout/page.tsx:90-105]()

---

## Database Schema Integration

The lookout system interacts with the `lookout` table defined in the Drizzle schema.

| Column | Role |
| :--- | :--- |
| `id` | UUIDv7 primary identifier [app/api/lookout/route.ts:19](). |
| `cronSchedule` | Stores the `CRON_TZ=...` string for QStash [app/lookout/page.tsx:61](). |
| `status` | Tracks state: `active`, `paused`, `archived`, `running` [app/lookout/page.tsx:47](). |
| `lastRunChatId` | Links the lookout run to a specific chat thread for history [app/lookout/page.tsx:50](). |
| `runHistory` | JSONB array storing execution metrics (tokens, duration, searches) [app/lookout/page.tsx:51-59](). |

Sources: [app/lookout/page.tsx:40-62](), [app/api/lookout/route.ts:10-15]()

---

# Page: Connectors & External Data

# Connectors & External Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai/models.ts](ai/models.ts)
- [app/api/xql/route.ts](app/api/xql/route.ts)
- [app/apps/page.tsx](app/apps/page.tsx)
- [bun.lock](bun.lock)
- [components/build-search.tsx](components/build-search.tsx)
- [components/searches-page.tsx](components/searches-page.tsx)
- [lib/connectors.tsx](lib/connectors.tsx)
- [lib/tools/connectors-search.ts](lib/tools/connectors-search.ts)
- [vercel.ts](vercel.ts)

</details>



## Purpose and Scope

This document describes the **Connectors** system, which enables Scira to integrate external data sources (Google Drive, Notion, OneDrive) through the Supermemory platform. Connectors allow users to search and retrieve information from their personal cloud storage and note-taking applications during AI conversations. Additionally, it covers the **Apps** page for managing Model Context Protocol (MCP) integrations.

---

## System Architecture

The Connectors system acts as a bridge between Scira's AI chat interface and external data sources via the Supermemory SDK. When users connect their accounts, Supermemory indexes the content and makes it searchable through the `connectors-search` tool.

### High-Level Architecture

```mermaid
graph TB
    User["User"]
    ChatInterface["ChatInterface Component"]
    SearchAPI["/api/search Endpoint"]
    ConnectorsLib["@/lib/connectors Module"]
    SupermemorySDK["Supermemory SDK"]
    
    subgraph "External Data Sources"
        GoogleDrive["Google Drive"]
        Notion["Notion"]
        OneDrive["OneDrive (Coming Soon)"]
    end
    
    subgraph "AI Tool System"
        ConnectorsSearch["connectors-search Tool"]
    end
    
    User --> ChatInterface
    ChatInterface --> SearchAPI
    ChatInterface --> ConnectorsLib
    
    ConnectorsLib --> SupermemorySDK
    
    SearchAPI --> ConnectorsSearch
    ConnectorsSearch --> SupermemorySDK
    
    SupermemorySDK --> GoogleDrive
    SupermemorySDK --> Notion
    SupermemorySDK --> OneDrive
```

**Sources:** [lib/connectors.tsx:2-10](), [lib/tools/connectors-search.ts:73-75]()

---

## Connector Providers

The system defines specific configurations for supported providers in `CONNECTOR_CONFIGS`.

| Provider | Sync Tag | Document Limit | Status |
|----------|----------|----------------|--------|
| **Google Drive** | `gdrive-sync` | 3000 | Active |
| **Notion** | `notion-workspace` | 2000 | Active |
| **OneDrive** | `onedrive-sync` | 3000 | Coming Soon |

**Sources:** [lib/connectors.tsx:79-101]()

### Data Flow: OAuth & Connection Creation

Connections are established using the `createConnection` function, which generates an authorization link via Supermemory.

1.  **Request**: `createConnection(provider, userId)` is called [lib/connectors.tsx:110]().
2.  **Configuration**: It retrieves the provider's `syncTag` and `documentLimit` [lib/connectors.tsx:119-123]().
3.  **SDK Call**: `client.connections.create` is invoked with a `redirectUrl` pointing to `/connectors/[provider]/callback` [lib/connectors.tsx:125-133]().
4.  **Isolation**: The `containerTags` array includes both the `userId` and the `syncTag` to ensure data isolation [lib/connectors.tsx:127]().

**Sources:** [lib/connectors.tsx:110-140]()

---

## Connectors Search Tool

The `connectors-search` tool allows the AI to perform semantic searches across connected services. It is dynamically created using the `createConnectorsSearchTool(userId, selectedConnectors)` factory.

### Tool Implementation Details

- **Input Schema**: Accepts a `query` (string) and an optional `provider` (enum of available providers or "all") [lib/tools/connectors-search.ts:86-92]().
- **Multi-Provider Search**: If `provider` is "all", the tool uses `better-all` to search across all active providers in parallel [lib/tools/connectors-search.ts:116-139]().
- **Result Enhancement**: Raw results from Supermemory are transformed into `EnhancedDocument` objects, including generated URLs (e.g., `drive.google.com` or `notion.so` links) [lib/tools/connectors-search.ts:166-187]().

### Search Execution Flow

```mermaid
sequenceDiagram
    participant AI as "AI Model"
    participant Tool as "connectors-search Tool"
    participant SM as "Supermemory SDK"
    
    AI->>Tool: execute(query, provider="all")
    loop For each Provider
        Tool->>SM: search.documents(q, containerTags=[userId, syncTag])
    end
    SM-->>Tool: SupermemoryDocument[]
    Tool->>Tool: Map to EnhancedDocument (generate URLs)
    Tool-->>AI: SearchSuccessResponse
```

**Sources:** [lib/tools/connectors-search.ts:77-163](), [lib/tools/connectors-search.ts:166-187]()

---

## MCP Apps Management

The `/apps` page (`app/apps/page.tsx`) serves as a central hub for managing **Model Context Protocol (MCP)** integrations. This allows users to connect Scira to third-party services that provide their own tools and resources.

### Catalog and Categories

The system maintains a `CATALOG` of known MCP servers across categories like `dev`, `productivity`, `crm`, and `email` [app/apps/page.tsx:75-143]().

| Feature | Implementation |
|---------|----------------|
| **Search** | Client-side filtering of the catalog using `fuzzySearch` [app/apps/page.tsx:82-92]() |
| **Auth Types** | Supports `oauth`, `apikey`, and `open` MCP servers [app/apps/page.tsx:41]() |
| **Custom Icons** | Uses `getMcpCatalogIcon` and `MCP_COMPONENT_ICON_URLS` for visual identification [app/apps/page.tsx:34]() |

### MCP Server Integration

Users can add servers from the catalog or provide a custom SSE (Server-Sent Events) URL.
- **API Key Setup**: For servers like "Google Workspace", the UI provides specific setup steps and field mapping (e.g., mapping a key to the `Authorization` header) [app/apps/page.tsx:95-108]().
- **OAuth Flow**: For servers supporting OAuth, the system handles client ID and secret configuration [app/apps/page.tsx:53-59]().

**Sources:** [app/apps/page.tsx:41-71](), [app/apps/page.tsx:91-143]()

---

## Security and Data Isolation

### Container Tagging Strategy

Data isolation is enforced through Supermemory's container tagging system. Every operation (indexing, searching, listing) strictly uses a combination of the user's ID and the provider's specific sync tag.

```mermaid
classDiagram
    class SupermemoryClient {
        +apiKey: string
    }
    class ConnectionRequest {
        +containerTags: string[]
        +documentLimit: number
    }
    class SearchRequest {
        +q: string
        +containerTags: string[]
    }
    
    SupermemoryClient --> ConnectionRequest : creates
    SupermemoryClient --> SearchRequest : executes
    
    note for ConnectionRequest "Tags: [userId, 'gdrive-sync']"
    note for SearchRequest "Tags: [userId, 'notion-workspace']"
```

**Sources:** [lib/connectors.tsx:127](), [lib/tools/connectors-search.ts:122]()

### API Key Security

The `SUPERMEMORY_API_KEY` is a server-side environment variable. It is instantiated within `getClient()` and never exposed to the client-side code [lib/connectors.tsx:6-10]().

---

## Related Systems

| System | Relationship | Reference |
|--------|-------------|-----------|
| **Memory System** | Both use Supermemory; Connectors focus on external files, Memory focuses on user-created notes. | [Memory System](#8.3) |
| **MCP Integration** | The Apps page manages the external servers that provide tools for the search modes. | [MCP (Model Context Protocol) Integration](#8.4) |
| **XQL** | A specialized external data connector for searching X (Twitter) using the `xql` tool. | [XQL — X Query Language](#8.6) |

**Sources:** [app/api/xql/route.ts:22-114](), [lib/tools/connectors-search.ts:4-6]()

---

# Page: Memory System

# Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [components/memory-dialog.tsx](components/memory-dialog.tsx)
- [env/client.ts](env/client.ts)
- [env/server.ts](env/server.ts)
- [lib/memory-actions.ts](lib/memory-actions.ts)
- [lib/tools/index.ts](lib/tools/index.ts)
- [lib/tools/supermemory.ts](lib/tools/supermemory.ts)
- [lib/utils.ts](lib/utils.ts)

</details>



## Purpose and Scope

The Memory System provides personal memory storage and retrieval capabilities using the [Supermemory](https://supermemory.ai) service as the backend. This system allows authenticated users to store arbitrary text memories, search through them using semantic search, and manage their personal knowledge base within chat conversations or via a dedicated management interface.

This document covers:
- The `MemoryDialog` component for user-facing memory management.
- Memory tools factory `createMemoryTools` for AI SDK integration.
- Server-side actions (`memory-actions.ts`) for CRUD operations.
- User isolation using `userId`-scoped `containerTags`.

**Sources:** [lib/tools/supermemory.ts:5-9](), [lib/memory-actions.ts:1-10](), [components/memory-dialog.tsx:15-17]()

---

## System Architecture

The Memory System bridges natural language interaction with structured storage. It uses the `supermemory` package to communicate with the external service while maintaining strict user isolation in the Scira environment.

### Memory Data Flow

```mermaid
graph TD
    subgraph "Natural Language Space (Client)"
        UI["MemoryDialog Component"]
        Chat["ChatInterface (Memory Mode)"]
    end

    subgraph "Code Entity Space (Server)"
        MA["memory-actions.ts"]
        MT["createMemoryTools()"]
        SMC["Supermemory Client"]
    end

    subgraph "External Storage"
        SM_API["Supermemory API"]
    end

    UI -->|"calls"| MA
    Chat -->|"triggers"| MT
    MT -->|"uses"| SMC
    MA -->|"uses"| SMC
    SMC -->|"REST/SDK"| SM_API

    style SMC stroke-width:2px
    style MA stroke-width:2px
    style MT stroke-width:2px
```

**Sources:** [components/memory-dialog.tsx:9-12](), [lib/tools/supermemory.ts:5-9](), [lib/memory-actions.ts:8-10]()

---

## Memory Management UI

The `MemoryDialog` component provides a full-featured interface for users to view, search, and delete their saved memories. It utilizes `@tanstack/react-query` for state management and infinite scrolling.

### Key UI Features
- **Infinite Scrolling**: Uses `useInfiniteQuery` to fetch memories in pages of 20 [components/memory-dialog.tsx:20-32]().
- **Semantic Search**: A dedicated search input triggers the `searchMemories` server action [components/memory-dialog.tsx:39-46]().
- **Deletion**: Users can remove individual memories via the `deleteMemory` mutation [components/memory-dialog.tsx:49-59]().
- **Date Formatting**: Uses `Intl.DateTimeFormat` to display readable timestamps [components/memory-dialog.tsx:78-88]().

### UI Component Structure

```mermaid
graph LR
    subgraph "components/memory-dialog.tsx"
        MD["MemoryDialog"]
        SCH["handleSearch()"]
        DEL["handleDeleteMemory()"]
        GA["getAllMemories()"]
    end

    subgraph "lib/memory-actions.ts"
        SMA["searchMemories()"]
        DMA["deleteMemory()"]
        GAA["getAllMemories()"]
    end

    SCH --> SMA
    DEL --> DMA
    GA --> GAA
```

**Sources:** [components/memory-dialog.tsx:15-108](), [lib/memory-actions.ts:45-116]()

---

## AI Tool Integration

The system exposes memory capabilities to AI models through the `createMemoryTools` factory. This allows the agent to autonomously decide when to "remember" a fact or "recall" previous information.

### Tool Factory Implementation
The `createMemoryTools` function initializes the tools with the user's specific `userId` to ensure privacy [lib/tools/supermemory.ts:5-9]().

```typescript
// lib/tools/supermemory.ts:5-9
export function createMemoryTools(userId: string) {
  return supermemoryTools(serverEnv.SUPERMEMORY_API_KEY, {
    containerTags: [userId],
  });
}
```

### Available Tools

| Tool Name | Purpose | Input Schema |
|-----------|---------|--------------|
| `search_memories` | Retrieves relevant memories based on a query | `{ informationToGet: string }` |
| `add_memory` | Stores a new string as a memory | `{ memory: string }` |

**Sources:** [lib/tools/supermemory.ts:11-43](), [lib/tools/index.ts:24]()

---

## Server Utilities (`memory-actions.ts`)

Server actions handle the heavy lifting of communicating with the Supermemory API. Every action verifies the user's session using `getUser()` before proceeding [lib/memory-actions.ts:46-50]().

### Core Operations

1.  **Search**: `searchMemories(query, page, pageSize)`
    - Uses `supermemoryClient.search.memories` [lib/memory-actions.ts:57-61]().
    - Scopes the search to the user's `containerTag` [lib/memory-actions.ts:59]().
2.  **List**: `getAllMemories(page, pageSize)`
    - Uses `supermemoryClient.documents.list` [lib/memory-actions.ts:82-87]().
    - Includes full content and pagination metadata [lib/memory-actions.ts:86-91]().
3.  **Delete**: `deleteMemory(memoryId)`
    - Uses `supermemoryClient.documents.delete` [lib/memory-actions.ts:110]().

### The MemoryItem Model
The system uses a robust interface to handle both modern and legacy Supermemory data formats:

| Property | Type | Description |
|----------|------|-------------|
| `id` | `string` | Unique identifier for the document [lib/memory-actions.ts:14](). |
| `content` | `string` | The actual text of the memory [lib/memory-actions.ts:25](). |
| `containerTags` | `string[]` | Scoping tags (usually just the `userId`) [lib/memory-actions.ts:17](). |
| `createdAt` | `string` | ISO timestamp of creation [lib/memory-actions.ts:18](). |

**Sources:** [lib/memory-actions.ts:13-35](), [lib/memory-actions.ts:45-116]()

---

## Security and Isolation

User isolation is the core security principle of the Memory System.

### containerTags Mechanism
Every memory stored in the system is tagged with the user's unique ID from the database. 
- When tools are created via `createMemoryTools(userId)`, the `containerTags` option is hardcoded to that specific ID [lib/tools/supermemory.ts:7]().
- When server actions like `getAllMemories` are called, they explicitly filter by `containerTags: [user.id]` [lib/memory-actions.ts:83]().

This prevents "cross-talk" where one user's AI might accidentally access another user's memories.

### Environment Requirements
The system depends on the `SUPERMEMORY_API_KEY` defined in the server environment schema [env/server.ts:45]().

**Sources:** [lib/tools/supermemory.ts:5-9](), [lib/memory-actions.ts:82-87](), [env/server.ts:45]()

---

# Page: MCP (Model Context Protocol) Integration

# MCP (Model Context Protocol) Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/search/route.ts](app/api/search/route.ts)
- [app/pricing/_component/pricing-table.tsx](app/pricing/_component/pricing-table.tsx)
- [components/mcp-server-list.tsx](components/mcp-server-list.tsx)
- [components/message-parts/index.tsx](components/message-parts/index.tsx)
- [components/settings-dialog.tsx](components/settings-dialog.tsx)
- [lib/db/queries.ts](lib/db/queries.ts)
- [lib/db/schema.ts](lib/db/schema.ts)

</details>



The Model Context Protocol (MCP) integration in Scira provides a standardized way to connect the AI research agent to external data sources, tools, and services. It enables a "bring-your-own-server" architecture where users can integrate custom or community-provided MCP servers to extend the capabilities of the research engine.

## Subsystem Architecture

The MCP subsystem is divided into three primary layers: the persistence layer for storing server configurations, the API layer for managing connections and OAuth flows, and the frontend layer for rendering interactive "App Cards" and server management interfaces.

### MCP Data Flow and Entity Mapping

The following diagram bridges the natural language concepts of MCP integration with the specific code entities and database structures used in the implementation.

**Title: MCP Integration Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserConfig["User Server Config"]
        OAuthFlow["OAuth Connection"]
        AppUI["MCP App Interface"]
    end

    subgraph "Code Entity Space"
        DB_Table["userMcpServer table"]
        OAuth_Lib["lib/mcp/oauth.ts"]
        API_Route["/api/mcp/[id]"]
        UI_Bridge["McpAppBridge component"]
        Transport["PostMessageTransport"]
    end

    UserConfig --> DB_Table
    OAuthFlow --> OAuth_Lib
    OAuthFlow --> API_Route
    AppUI --> UI_Bridge
    UI_Bridge --> Transport

    style DB_Table stroke-dasharray: 5 5
    style API_Route stroke-dasharray: 5 5
```
**Sources:** [lib/db/schema.ts:241-256](), [components/message-parts/index.tsx:200-215]()

## Database Schema & Validation

MCP server configurations are persisted in the `userMcpServer` table. This table stores the metadata required to connect to a remote MCP host, including encrypted credentials for managed servers.

| Column | Type | Description |
| :--- | :--- | :--- |
| `id` | `text` | Primary key (UUID v7). |
| `userId` | `text` | Foreign key to `user.id`. |
| `name` | `text` | Display name of the server. |
| `url` | `text` | Endpoint URL for the MCP server. |
| `config` | `jsonb` | Server-specific configuration (headers, env vars). |
| `type` | `text` | Connection type (e.g., `stdio`, `sse`, `websocket`). |

**Sources:** [lib/db/schema.ts:241-256](), [lib/db/queries.ts:21-23]()

## OAuth & Managed Credentials

Scira implements a specialized OAuth flow in `lib/mcp/oauth.ts` (referenced logic) to handle servers that require third-party authentication. Managed credentials are encrypted before storage to ensure user data security.

The `/api/mcp/*` routes handle the lifecycle of these connections:
*   **Registration**: Validates the server manifest and configuration schema.
*   **Authentication**: Orchestrates the exchange of codes for tokens.
*   **Proxying**: Acts as a secure intermediary for tool calls directed at user-defined MCP servers.

**Sources:** [app/api/search/route.ts:58-66](), [lib/db/queries.ts:119-140]()

## Frontend Components

### McpServerList
The `MCPServerList` component provides a UI for discovering and managing connected MCP servers. It supports filtering by query and displays server status, connection types (Websocket, Stdio, etc.), and usage counts.

*   **File:** `components/mcp-server-list.tsx`
*   **Key Logic:** Uses `framer-motion` for entry animations [components/mcp-server-list.tsx:92-96]() and provides a `Copy` button for server IDs [components/mcp-server-list.tsx:123-134]().
*   **Icons:** Dynamically maps connection types to icons (e.g., `Network` for `ws`, `Code` for `stdio`) [components/mcp-server-list.tsx:75-79]().

### MCP App Bridge
When an AI tool call returns an MCP-specific UI payload, the `MessagePartRenderer` instantiates an `AppBridge`. This bridge uses a `PostMessageTransport` to facilitate secure, cross-origin communication between the Scira main window and the MCP application iframe.

**Title: MCP App Communication Flow**
```mermaid
sequenceDiagram
    participant AI as "AI Model"
    participant R as "MessagePartRenderer"
    participant B as "McpAppBridge"
    participant IF as "App Iframe"

    AI->>R: Tool Result (MCP App Payload)
    R->>B: Mount with Manifest
    B->>IF: Initialize PostMessageTransport
    IF->>B: Request Context/Data
    B->>IF: Send "mcp:init" Event
    Note over B,IF: Bi-directional Tool Execution
```
**Sources:** [components/message-parts/index.tsx:81-83](), [components/message-parts/index.tsx:140-150]()

## Elicitation Cards

In scenarios where an MCP tool requires additional user input (e.g., missing parameters or explicit confirmation), the system renders "Elicitation Cards". These cards are specialized UI parts that:
1.  Pause the agent's execution.
2.  Present a form based on the MCP server's JSON schema.
3.  Resume the stream with the user-provided values once submitted.

**Sources:** [app/api/search/route.ts:5-15](), [components/message-parts/index.tsx:188-193]()

## Usage in Search Pipeline

MCP servers are integrated into the search pipeline via the `loadConfiguredTools` factory. When a user has active MCP servers, their capabilities are dynamically injected into the AI's toolset for the current session.

1.  **Initialization**: `app/api/search/route.ts` calls `loadConfiguredTools` [app/api/search/route.ts:66]().
2.  **Authorization**: The system checks if the user has the required subscription tier (Pro/Max) to use external MCP apps [app/pricing/_component/pricing-table.tsx:90]().
3.  **Execution**: If a tool corresponding to an MCP server is selected, the request is routed through the server-side proxy to the target MCP URL.

**Sources:** [app/api/search/route.ts:156-209](), [app/pricing/_component/pricing-table.tsx:71-93]()

---

# Page: Extreme Search & Canvas Mode

# Extreme Search & Canvas Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/globals.css](app/globals.css)
- [app/layout.tsx](app/layout.tsx)
- [components/extreme-search.tsx](components/extreme-search.tsx)
- [components/multi-search.tsx](components/multi-search.tsx)
- [lib/tools/extreme-search.ts](lib/tools/extreme-search.ts)
- [next.config.ts](next.config.ts)

</details>



This page documents the high-performance agentic research capabilities of Scira, focusing on the `extreme-search` tool architecture, the Daytona-powered code execution environment, and the Canvas rendering system for structured data visualizations.

## Extreme Search Architecture

The `extreme-search` tool is a multi-step agentic research engine that moves beyond simple keyword retrieval. It implements a "Plan-Search-Extract-Execute" lifecycle to handle complex, open-ended queries [lib/tools/extreme-search.ts:1-6]().

### Research Lifecycle

1.  **Planning**: The system uses an LLM to generate a structured research plan, breaking the primary prompt into discrete components and search queries [lib/tools/extreme-search.ts:2-3]().
2.  **Multi-Step Search**: For each query in the plan, the engine performs parallel web searches using providers like Exa and Firecrawl [lib/tools/extreme-search.ts:8-16]().
3.  **Source Collection**: It aggregates results from diverse sources, including standard web pages, academic papers, and social media posts (via `react-tweet`) [lib/tools/extreme-search.ts:17-18]().
4.  **Data Extraction & Processing**: If files (PDF, CSV, Docx, Excel) are provided or found, the system uses specialized readers to index them into a `VectorStoreIndex` for RAG-based retrieval [lib/tools/extreme-search.ts:75-83]().
5.  **Code Execution**: When quantitative analysis or visualization is required, the system spawns a sandboxed environment to execute Python code [lib/tools/extreme-search.ts:206-219]().

### Daytona Code Execution

Scira utilizes the **Daytona SDK** to manage secure, ephemeral sandboxes for code execution [lib/tools/extreme-search.ts:9-10](). This allows the agent to perform data science tasks, generate charts, and solve mathematical problems using standard libraries.

| Library Type | Supported Packages |
| :--- | :--- |
| **Data Analysis** | `numpy`, `pandas`, `scipy`, `scikit-learn` [lib/tools/extreme-search.ts:48-52]() |
| **Visualization** | `matplotlib`, `seaborn`, `plotly` [lib/tools/extreme-search.ts:50-57]() |
| **Finance/Web** | `yfinance`, `requests`, `httpx`, `beautifulsoup4` [lib/tools/extreme-search.ts:53-68]() |
| **Document Parsing** | `PyPDF2`, `pdfplumber`, `pymupdf` [lib/tools/extreme-search.ts:61-63]() |

**Code Execution Flow:**
The `runCode` function creates a sandbox from a predefined `SNAPSHOT_NAME`, installs any missing libraries via `pip`, executes the provided Python script, and then cleans up the environment [lib/tools/extreme-search.ts:206-219]().

Sources: `lib/tools/extreme-search.ts`

---

## Extreme Search UI Components

The frontend for Extreme Search is designed to handle streaming data updates and complex nested visualizations.

### Component Structure

The `ExtremeSearch` component [components/extreme-search.tsx:10]() manages the display of:
*   **Research Progress**: A visual timeline of steps taken by the agent.
*   **Sources**: A categorized list of URLs, tweets, and documents found during the research.
*   **Charts & Artifacts**: Interactive visualizations generated by the Daytona sandbox, rendered using the `ChartWithFullView` component [components/extreme-search.tsx:83]().

### Visual Transitions and Animations

The UI utilizes `framer-motion` for smooth state transitions and `respinner` for loading indicators [components/extreme-search.tsx:11-21]().

*   **Reveal Animations**: The `revealLine` keyframe in `globals.css` provides a smooth entrance for new research steps [app/globals.css:38-54]().
*   **Shimmer Effects**: Used for loading states and Pro-tier badges [app/globals.css:57-80]().
*   **Interactive Charts**: Charts support "zoom-in" functionality via the `Cambio` library and offer download options for PNG artifacts [components/extreme-search.tsx:114-158]().

### Multi-Search Integration

For standard high-depth searches, the `MultiSearch` component provides a "Sources Sheet" that aggregates results across multiple queries [components/multi-search.tsx:176-180](). It extracts favicons dynamically using a Google service proxy to ensure a clean UI [components/multi-search.tsx:106-113]().

Sources: `components/extreme-search.tsx`, `components/multi-search.tsx`, `app/globals.css`

---

## Canvas Mode & JSON Rendering

Canvas mode is a specialized environment for rendering structured AI outputs, such as code snippets, diagrams, and data tables, in a dedicated side-panel or full-screen view.

### Scira-Code Model Selection

When a user enters Canvas mode, the system optimizes for code generation. The `scira-code` model is specifically tuned for producing valid JSON structures that the `json-render` catalog can interpret.

### Technical Implementation

The Canvas system relies on a registry of components that can be dynamically instantiated based on the AI's response.

**Data Flow Diagram:**

```mermaid
graph TD
    User["User Query"] --> Router["Model Router"]
    Router --> Model["scira-code Model"]
    Model --> JSON["Structured JSON Output"]
    
    subgraph "Canvas Rendering Pipeline"
        JSON --> Registry["json-render Catalog"]
        Registry --> Render["Canvas Renderer"]
        Render --> UI["Interactive UI / Code Editor"]
    end
    
    UI --> Daytona["Daytona Sandbox (if code execution requested)"]
    Daytona --> UI
```

### Canvas CSS & Layout

The Canvas interface uses specific CSS utilities to ensure high-performance rendering of large documents:
*   **Isolation**: The `.root` class uses `isolation: isolate` to prevent style leakage [app/globals.css:24-26]().
*   **Scroll Optimization**: The `no-scrollbar` utility is applied to the Canvas side-panel to maintain a "document-like" feel [app/globals.css:97-104]().
*   **Markdown Body**: The `.markdown-body` styles are customized for headers, lists, and KaTeX math blocks to ensure clarity in research reports [app/globals.css:111-243]().

Sources: `app/globals.css`, `app/layout.tsx`, `next.config.ts`

---

## Technical Configuration for High-Performance Search

The `next.config.ts` file includes specific optimizations to support the heavy payloads and external integrations required by Extreme Search.

| Feature | Configuration | Purpose |
| :--- | :--- | :--- |
| **Server Actions** | `bodySizeLimit: '2000mb'` | Allows for large file uploads during research [next.config.ts:61-63](). |
| **Package Optimization** | `optimizePackageImports` | Includes `recharts` and `lucide-react` for fast UI rendering [next.config.ts:33-60](). |
| **Transpilation** | `@daytonaio/sdk`, `shiki` | Ensures compatibility with the code execution and syntax highlighting libraries [next.config.ts:77-86](). |
| **Image Security** | `remotePatterns` | Whitelists Google Maps, TMDB, and Wikimedia for research result previews [next.config.ts:174-257](). |

### Entity Mapping Diagram

This diagram bridges the natural language research process to the specific code entities that handle them.

```mermaid
graph LR
    subgraph "Natural Language Research"
        P["'Research the impact of AI on GDP'"]
    end

    subgraph "Code Entity Space"
        P --> ES["extremeSearch Tool (lib/tools/extreme-search.ts)"]
        ES --> DP["Daytona SDK (daytona.create)"]
        ES --> FR["FILE_READERS (PDF/CSV/Docx)"]
        ES --> VSI["VectorStoreIndex (RAG)"]
        
        DP --> CR["codeRun()"]
        CR --> CA["ChartArtifact (JSON/PNG)"]
        
        CA --> UI["ExtremeSearch UI (components/extreme-search.tsx)"]
        UI --> CW["ChartWithFullView"]
    end
```

Sources: `next.config.ts`, `lib/tools/extreme-search.ts`, `components/extreme-search.tsx`

---

# Page: XQL — X Query Language

# XQL — X Query Language

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/xql/route.ts](app/api/xql/route.ts)
- [bun.lock](bun.lock)
- [components/searches-page.tsx](components/searches-page.tsx)
- [components/x-search.tsx](components/x-search.tsx)
- [lib/connectors.tsx](lib/connectors.tsx)
- [lib/tools/x-search.ts](lib/tools/x-search.ts)
- [vercel.ts](vercel.ts)

</details>



XQL (X Query Language) is a specialized feature within Scira designed for advanced, granular querying of X (formerly Twitter) posts. It leverages the X API via xAI's Grok models to provide deep search capabilities, including engagement filtering (likes/views), handle inclusion/exclusion, and precise date range targeting.

## Architecture & Data Flow

XQL operates through a dedicated API route and a specialized tool that interfaces with `xai.tools.xSearch`. The system transforms natural language requests into structured search parameters.

### System Flow: Natural Language to X Search
This diagram illustrates how a user request travels through the `/api/xql` route, triggers the `xqlTool`, and eventually fetches tweet data for rendering.

**XQL Request Pipeline**
```mermaid
sequenceDiagram
    participant U as User (Frontend)
    participant API as /api/xql (Route)
    participant Tool as xqlTool (Implementation)
    participant XAI as xAI API (Grok-4)
    participant RT as react-tweet (Renderer)

    U->>API: POST { messages }
    API->>API: getCurrentUser() [Auth Check]
    API->>API: check user.isProUser [Gating]
    API->>Tool: streamText(model: scira-default)
    Tool->>XAI: generateText(model: grok-4-1-fast)
    XAI-->>Tool: result.sources (URLs)
    Tool-->>API: citations[]
    API-->>U: Streamed Tool Results
    U->>RT: renderTweet(tweetId)
```
Sources: [app/api/xql/route.ts:122-140](), [app/api/xql/route.ts:22-58](), [lib/tools/x-search.ts:15-131]()

## The XQL API Route

The `/api/xql` endpoint handles the orchestration of X-specific queries. It is strictly gated to **Pro** users.

### Implementation Details
- **Route Handler**: `POST` function in `app/api/xql/route.ts` [app/api/xql/route.ts:122-181]().
- **Pro Gating**: The route verifies the user's subscription status via `user.isProUser`. If not Pro, it returns a `ChatSDKError` with `upgrade_required:auth` [app/api/xql/route.ts:134-136]().
- **Tool Orchestration**: It uses `streamText` with a specific system prompt that instructs the AI to rephrase natural language into `xql` tool parameters [app/api/xql/route.ts:155-178]().
- **Constraint Enforcement**: The system enforces limits such as a maximum of 10 handles and the mutual exclusivity of `includeXHandles` and `excludeXHandles` [app/api/xql/route.ts:47-58]().

## The X Search Tool (`xSearchTool`)

The core logic for searching X is encapsulated in `lib/tools/x-search.ts`. This tool is used both by the general search modes and the specific XQL interface.

### Key Functions
- **`xSearchTool(dataStream)`**: The main tool definition. It accepts multiple queries (1-5) and date ranges [lib/tools/x-search.ts:15-46]().
- **`extractTweetId(url)`**: A utility function that uses regex `/\/status\/(\d+)/` to pull the unique ID from an X URL [components/x-search.tsx:105-108]().
- **`xai.tools.xSearch`**: The underlying SDK tool provided by `@ai-sdk/xai` used to perform the actual lookup [lib/tools/x-search.ts:126]().

### Engagement & Filtering Parameters
| Parameter | Type | Description |
| :--- | :--- | :--- |
| `queries` | `string[]` | 1-5 rephrased search queries. |
| `startDate` / `endDate` | `string` | YYYY-MM-DD format; defaults to a 15-day window. |
| `includeXHandles` | `string[]` | Max 10 handles to filter results by specific authors. |
| `excludeXHandles` | `string[]` | Max 10 handles to ignore (e.g., "grok" is often excluded). |
| `postFavoritesCount` | `number` | Minimum likes threshold. |
| `postViewCount` | `number` | Minimum views threshold. |

Sources: [lib/tools/x-search.ts:19-58](), [app/api/xql/route.ts:25-46]()

## Frontend Rendering

XQL results are rendered using a combination of custom UI components and the `react-tweet` library for authentic embedding.

### `XSearch` Component
The `XSearch` component (defined in `components/x-search.tsx`) manages the display of search results, citations, and the loading state [components/x-search.tsx:110-230]().

**Component Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space"
        XS["XSearch Component (components/x-search.tsx)"]
        TWT["Tweet (react-tweet)"]
        XSL["XSearchLoadingState"]
        XT["xSearchTool (lib/tools/x-search.ts)"]
    end

    subgraph "Natural Language / UI Space"
        UI_T["Tweet Embed"]
        UI_L["'X Search' Loading Bar"]
        UI_Q["Search Query Tags"]
    end

    XS --> TWT
    XS --> XSL
    TWT -.-> UI_T
    XSL -.-> UI_L
    XSL -.-> UI_Q
    XT -- "Provides Data" --> XS
```

### Tweet Embedding
To maintain performance, the `Tweet` component from `react-tweet` is dynamically imported with `ssr: false` [components/x-search.tsx:15-22](). This prevents heavy Twitter embed scripts from blocking the initial server-side render.

```typescript
const Tweet = dynamic(() => import('react-tweet').then(mod => ({ default: mod.Tweet })), {
  ssr: false,
  loading: () => <Spinner className="w-4 h-4" />,
});
```
Sources: [components/x-search.tsx:15-22](), [bun.lock:155]()

## Pro Gating & Access Control

XQL is a premium feature. Access is controlled at both the API and UI layers:
1.  **UI Gating**: The `/xql` page (and the X search mode) checks for `user.isProUser` before allowing submission.
2.  **API Gating**: The `/api/xql` route validates the session and subscription status on every request [app/api/xql/route.ts:134-136]().
3.  **Usage Tracking**: Successful XQL queries are tracked via the `agent_mode_usage_events` table in the database to monitor consumption.

Sources: [app/api/xql/route.ts:128-136](), [bun.lock:24-28]()

---

# Page: Database & Persistence

# Database & Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/pricing/_component/pricing-table.tsx](app/pricing/_component/pricing-table.tsx)
- [components/message-parts/index.tsx](components/message-parts/index.tsx)
- [components/settings-dialog.tsx](components/settings-dialog.tsx)
- [hooks/use-local-storage.tsx](hooks/use-local-storage.tsx)
- [lib/db/index.ts](lib/db/index.ts)
- [lib/db/queries.ts](lib/db/queries.ts)
- [lib/db/schema.ts](lib/db/schema.ts)

</details>



The Scira persistence layer is built on a robust PostgreSQL foundation, utilizing **Drizzle ORM** for type-safe schema definitions and query building. The system is designed for high availability and performance, featuring a primary-replica architecture and sophisticated caching mechanisms to handle concurrent AI interactions and usage tracking.

## Architecture Overview

Scira employs a distributed database strategy to ensure low latency and high reliability. The application connects to a primary database for write operations and multiple read replicas for scaling read-heavy workloads like chat history retrieval.

### Data Flow & Connectivity

The connection logic is centralized in `lib/db/index.ts`, where the `maindb` (primary) and `db` (with replicas) instances are initialized.

Title: Database Connection Architecture
```mermaid
graph TD
    subgraph "Application Layer"
        [Server_Actions] --> [Queries_ts]
        [API_Routes] --> [Queries_ts]
    end

    subgraph "ORM Layer (Drizzle)"
        [Queries_ts] --> [db_withReplicas]
        [Queries_ts] --> [maindb_primary]
    end

    subgraph "Persistence Layer (PostgreSQL)"
        [maindb_primary] -- "Writes" --> [Primary_DB]
        [db_withReplicas] -- "Reads" --> [Replica_1]
        [db_withReplicas] -- "Reads" --> [Replica_2]
        [Primary_DB] -- "Replication" --> [Replica_1]
        [Primary_DB] -- "Replication" --> [Replica_2]
    end
```
Sources: [lib/db/index.ts:1-21](), [lib/db/queries.ts:25-25]()

## Core Components

### 1. Drizzle ORM & Schema
The schema is defined using TypeScript, providing end-to-end type safety from the database to the frontend. It includes tables for user management (integrated with Better Auth), chat history, message parts (stored as JSONB for flexibility), and detailed usage tracking for various AI models and search modes.

For a complete breakdown of tables and column types, see [Database Schema](#9.1).

### 2. Query Patterns & Performance
Scira utilizes advanced SQL patterns including:
- **Common Table Expressions (CTEs):** Used in `lib/db/queries.ts` for atomic operations like deleting a chat along with its associated messages and streams [lib/db/queries.ts:119-138]().
- **Upserts:** `onConflictDoUpdate` is used extensively for tracking usage counts (e.g., `extremeSearchUsage`) to ensure atomic increments [lib/db/schema.ts:211-211]().
- **Indexing:** The schema includes specialized indexes for performance, such as composite indexes on `userId` and `updatedAt` for fast history pagination [lib/db/schema.ts:110-114]().

For details on query implementation and migration history, see [Database Queries & Migrations](#9.2).

### 3. Caching Layer
To reduce database load, Scira implements a multi-tier caching strategy:
- **Request-level Cache:** React's `cache` function is used in `lib/db/queries.ts` to memoize user lookups within a single server request lifecycle [lib/db/queries.ts:74-90]().
- **Performance Cache:** A dedicated `performance-cache.ts` handles longer-lived data like subscription statuses and usage counts to prevent redundant DB hits during high-frequency API calls [lib/db/queries.ts:26-26]().
- **Local Storage:** On the client side, `useLocalStorage` is used for non-sensitive UI preferences and temporary state synchronization across tabs [hooks/use-local-storage.tsx:21-86]().

## System Entity Mapping

This diagram bridges the gap between the natural language concepts used in the UI and the underlying code entities in the database schema.

Title: Entity Mapping: UI Concepts to Code Symbols
```mermaid
graph LR
    subgraph "Natural Language (UI)"
        A["User Profile"]
        B["Chat History"]
        C["AI Message"]
        D["Pro Subscription"]
        E["Research Usage"]
    end

    subgraph "Code Entity (Schema)"
        A --> [user_table]
        B --> [chat_table]
        C --> [message_table]
        D --> [dodosubscription_table]
        D --> [polarSubscription_table]
        E --> [extreme_search_usage_table]
        E --> [agent_mode_usage_events_table]
    end

    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
```
Sources: [lib/db/schema.ts:20-206](), [lib/db/queries.ts:4-23]()

## Child Pages
- [Database Schema](#9.1) — Detailed documentation of all Drizzle tables, including `chat`, `message`, `userMcpServer`, and usage tracking tables.
- [Database Queries & Migrations](#9.2) — Technical deep-dive into query optimization, transaction management, and the migration workflow.

Sources: [lib/db/index.ts:1-21](), [lib/db/schema.ts:1-211](), [lib/db/queries.ts:1-223](), [hooks/use-local-storage.tsx:1-86]()

---

# Page: Database Schema

# Database Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/pricing/_component/pricing-table.tsx](app/pricing/_component/pricing-table.tsx)
- [components/message-parts/index.tsx](components/message-parts/index.tsx)
- [components/settings-dialog.tsx](components/settings-dialog.tsx)
- [drizzle/migrations/meta/_journal.json](drizzle/migrations/meta/_journal.json)
- [lib/db/queries.ts](lib/db/queries.ts)
- [lib/db/schema.ts](lib/db/schema.ts)

</details>



The Scira database layer is built on **PostgreSQL** using **Drizzle ORM** for schema definition and type-safe queries. The schema is designed to handle multi-tenant user data, complex chat hierarchies, granular usage tracking for AI models, and subscription management across multiple payment providers (Polar and DodoPayments).

## Data Architecture Overview

The system uses a relational model where the `user` table acts as the central entity. Most functional tables (chats, lookouts, subscriptions) reference the `user.id`.

### Code-to-Database Mapping
The following diagram illustrates how core application concepts map to the Drizzle schema entities defined in `lib/db/schema.ts`.

**Entity Relationship Overview**
```mermaid
erDiagram
    USER ||--o{ CHAT : "owns"
    USER ||--o{ LOOKOUT : "schedules"
    USER ||--o{ USER_MCP_SERVER : "configures"
    USER ||--o{ DODOSUBSCRIPTION : "pays via Dodo"
    USER ||--o{ SUBSCRIPTION : "pays via Polar"
    CHAT ||--o{ MESSAGE : "contains"
    CHAT ||--o{ STREAM : "tracks"
    USER ||--o{ MESSAGE_USAGE : "consumes"
    USER ||--o{ EXTREME_SEARCH_USAGE : "tracks"
```
Sources: [lib/db/schema.ts:20-31](), [lib/db/schema.ts:92-115](), [lib/db/schema.ts:117-141](), [lib/db/schema.ts:158-189]()

---

## Core Tables

### Chat and Messages
These tables store the conversation history and AI interaction data.

| Table | Column | Type | Description |
| :--- | :--- | :--- | :--- |
| `chat` | `id` | `text` | Primary key, defaults to `uuidv7` [lib/db/schema.ts:95-98]() |
| | `userId` | `text` | FK to `user.id` [lib/db/schema.ts:99-101]() |
| | `title` | `text` | Default: "New Chat" [lib/db/schema.ts:102]() |
| | `isPinned` | `boolean` | Flag for UI pinning [lib/db/schema.ts:105]() |
| | `visibility` | `varchar` | Enum: `public`, `private` [lib/db/schema.ts:106-108]() |
| `message` | `id` | `text` | Primary key, generated via `ai` package `generateId()` [lib/db/schema.ts:120-123]() |
| | `chatId` | `text` | FK to `chat.id` with `onDelete: cascade` [lib/db/schema.ts:124-126]() |
| | `role` | `text` | user, assistant, or tool [lib/db/schema.ts:127]() |
| | `parts` | `json` | Array of UI parts (Reasoning, Tool, Text) [lib/db/schema.ts:128]() |
| | `model` | `text` | The AI model ID used for generation [lib/db/schema.ts:131]() |
| | `inputTokens` | `integer` | Token usage metadata [lib/db/schema.ts:132-134]() |

Sources: [lib/db/schema.ts:92-141]()

### Usage Tracking
Scira tracks usage at a granular level to enforce limits for Free, Pro, and Max tiers.

*   **`message_usage`**: Tracks general message counts per user [lib/db/schema.ts:222-233]().
*   **`extreme_search_usage`**: Tracks multi-step research searches, resetting monthly [lib/db/schema.ts:192-206]().
*   **`agent_mode_usage_events`**: Logs specific agentic tool calls (e.g., Daytona code execution) [lib/db/schema.ts:251-262]().

**Usage Flow Logic**
```mermaid
sequenceDiagram
    participant API as /api/search
    participant DB as maindb
    participant Cache as performance-cache
    
    API->>DB: insert into agent_mode_usage_events
    API->>DB: update extreme_search_usage (upsert)
    DB-->>API: Success
    API->>Cache: invalidate usageCountCache
```
Sources: [lib/db/queries.ts:12-16](), [lib/db/schema.ts:192-214]()

---

## Subscription & Billing
The schema supports two parallel payment providers to handle different regional requirements (e.g., INR support via DodoPayments).

### Polar Subscriptions (`subscription`)
Used for standard global Pro/Max tiers.
*   **Fields**: `status`, `currentPeriodEnd`, `cancelAtPeriodEnd`, `productId` [lib/db/schema.ts:161-183]().

### DodoPayments (`dodosubscription`)
Specifically integrated for markets requiring localized payment methods.
*   **Fields**: `dodoSubscriptionId`, `status`, `isInr` [lib/db/schema.ts:316-339]().

Sources: [lib/db/schema.ts:158-189](), [lib/db/schema.ts:316-339]()

---

## Advanced Feature Tables

### User Preferences & MCP
*   **`user_preferences`**: Stores UI settings, preferred search providers, and theme choices [lib/db/schema.ts:285-300]().
*   **`userMcpServer`**: Stores configuration for Model Context Protocol servers, including encrypted credentials and connection URLs [lib/db/schema.ts:365-385]().
*   **`lookout`**: Stores scheduled research tasks with CRON patterns [lib/db/schema.ts:342-362]().

### Code Sandbox Sessions
*   **`buildSession`**: Manages Daytona-powered code execution environments, tracking session IDs and associated chat context [lib/db/schema.ts:388-403]().

---

## Database Implementation Details

### Indexes and Performance
Scira utilizes composite indexes to optimize chat history retrieval and usage lookups:
*   **Chat Lookup**: `index('chat_userId_isPinned_updatedAt_idx').on(table.userId, table.isPinned, table.updatedAt)` [lib/db/schema.ts:113]().
*   **Atomic Upserts**: `uniqueIndex('extremeSearchUsage_userId_date_idx').on(table.userId, table.date)` ensures one usage record per user per tracking period [lib/db/schema.ts:211]().

### Data Flow: Chat Deletion
The `deleteChatById` function uses a database transaction to ensure atomicity across related tables.

```typescript
// lib/db/queries.ts:115-138
export async function deleteChatById({ id }: { id: string }) {
  return await maindb.transaction(async (tx) => {
    await all({
      deleteMessages: async () => tx.delete(message).where(eq(message.chatId, id)),
      deleteStreams: async () => tx.delete(stream).where(eq(stream.chatId, id)),
    }, getBetterAllOptions());
    return await tx.delete(chat).where(eq(chat.id, id)).returning();
  });
}
```

Sources: [lib/db/queries.ts:115-142](), [lib/db/schema.ts:110-114]()

---

# Page: Database Queries & Migrations

# Database Queries & Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [create_indexes.sql](create_indexes.sql)
- [drizzle/migrations/meta/_journal.json](drizzle/migrations/meta/_journal.json)
- [hooks/use-chat-prefetch.ts](hooks/use-chat-prefetch.ts)
- [hooks/use-local-storage.tsx](hooks/use-local-storage.tsx)
- [lib/auth-utils.ts](lib/auth-utils.ts)
- [lib/auth.ts](lib/auth.ts)
- [lib/db/chat-queries.ts](lib/db/chat-queries.ts)
- [lib/db/index.ts](lib/db/index.ts)
- [lib/performance-cache.ts](lib/performance-cache.ts)

</details>



This page documents the data access layer of Scira, focusing on the implementation of high-performance query patterns, the migration system, and the database optimization strategies used to support a real-time agentic research platform.

## Overview of Database Architecture

Scira utilizes **Drizzle ORM** for type-safe database interactions with a PostgreSQL backend. The system is designed for high availability and low latency by utilizing a primary-replica configuration and an application-level LRU caching layer.

### Connection Management
The database connection is initialized in `lib/db/index.ts`. It supports a primary write database and multiple read replicas to distribute query load.

*   **Primary Instance**: `maindb` handles all write operations [lib/db/index.ts:6-8]().
*   **Replicas**: `dbread1` and `dbread2` are used for read-only scaling [lib/db/index.ts:10-16]().
*   **Orchestration**: The `withReplicas` utility from Drizzle manages the routing between these instances [lib/db/index.ts:18]().

### Data Flow: Query to Cache
The following diagram illustrates how a request for user data flows through the system, interacting with the `PerformanceCache` before hitting the `maindb` or replicas.

**Data Access Strategy**
```mermaid
graph TD
    subgraph "Application Layer"
        A["getUser()"] --> B["getSession()"]
        B --> C{"PerformanceCache<br/>(sessionCache)"}
    end

    subgraph "Database Layer"
        C -- "Cache Miss" --> D["maindb (Primary)"]
        C -- "Cache Miss" --> E["dbread (Replicas)"]
        D --> F[("PostgreSQL")]
        E --> F
    end

    subgraph "Cache Management"
        F -- "Results" --> G["PerformanceCache.set()"]
        H["invalidateUserCaches()"] -- "On Write" --> C
    end
    
    style C stroke-width:2px
    style F stroke-width:2px
```
Sources: [lib/db/index.ts:1-21](), [lib/auth-utils.ts:11-21](), [lib/performance-cache.ts:186-189]()

---

## Query Patterns

Scira employs several advanced query patterns to ensure atomicity and performance, particularly for chat history and subscription management.

### Atomic Upserts with `onConflictDoUpdate`
For external webhook processing (e.g., DodoPayments or Polar), the system uses Drizzle's `onConflictDoUpdate` to handle subscription synchronization atomically. This prevents race conditions when multiple webhooks arrive for the same subscription ID [lib/auth.ts:163-191]().

### Optimized Chat Queries
Chat-related queries are centralized in `lib/db/chat-queries.ts`. These queries often use "Combined Query" patterns to reduce round-trips:

1.  **`getChatWithInitialMessages`**: Fetches a chat record and its most recent messages in a single logical flow, utilizing the `db.query` relational API for efficiency [lib/db/chat-queries.ts:41-89]().
2.  **`getChatsWithInitialMessages`**: A batch query that uses `inArray` and nested `with` relations to hydrate multiple chat objects and their message lists simultaneously [lib/db/chat-queries.ts:146-219]().
3.  **Pagination**: Implemented via `getRecentMessagesPage` using `limit` and `offset` with a stable sort on `createdAt` and `id` [lib/db/chat-queries.ts:13-38]().

### Performance Caching
The `PerformanceCache` class implements a doubly-linked list for O(1) LRU eviction [lib/performance-cache.ts:15-25](). It is used extensively to store:
*   **Session Tokens**: `sessionCache` [lib/performance-cache.ts:186]().
*   **Usage Counts**: `usageCountCache` for rate limiting [lib/performance-cache.ts:188]().
*   **Pro Status**: `proUserStatusCache` to avoid repeated subscription checks [lib/performance-cache.ts:189]().

Sources: [lib/db/chat-queries.ts:41-219](), [lib/auth.ts:163-191](), [lib/performance-cache.ts:1-183]()

---

## Performance Indexes

To support high-speed lookups across millions of messages and sessions, Scira applies a set of critical performance indexes defined in `create_indexes.sql`.

| Table | Index Name | Purpose |
| :--- | :--- | :--- |
| `message_usage` | `idx_message_usage_user_date` | Accelerates daily usage quota checks [create_indexes.sql:5-6](). |
| `chat` | `idx_chat_user_created` | Optimizes chat history sidebar loading [create_indexes.sql:21-22](). |
| `session` | `idx_session_active` | Fast multi-column lookup for `token`, `expires_at`, and `user_id` [create_indexes.sql:41-42](). |
| `lookout` | `idx_lookout_next_run` | Used by the scheduler to find tasks due for execution [create_indexes.sql:69-70](). |
| `stream` | `idx_stream_chat_created` | Speeds up retrieval of partial stream logs for resumable chats [create_indexes.sql:89-90](). |

**Index Implementation Strategy**
```mermaid
graph LR
    subgraph "Query Engine"
        Q1["Find Active Session"] --> I1["idx_session_active"]
        Q2["Load Chat History"] --> I2["idx_chat_user_created"]
        Q3["Check Usage Limit"] --> I3["idx_message_usage_today"]
    end

    subgraph "Physical Storage"
        I1 --> T1[("session table")]
        I2 --> T2[("chat table")]
        I3 --> T3[("message_usage table")]
    end
```
Sources: [create_indexes.sql:1-110]()

---

## Migrations

Scira uses Drizzle Kit for schema migrations. The migration history is tracked in `drizzle/migrations/meta/_journal.json`.

### Migration History
The system follows a sequential versioning strategy (currently at version 7). Key milestones in the migration history include:

*   **`0000_foamy_nightcrawler`**: Initial schema setup [drizzle/migrations/meta/_journal.json:9]().
*   **`0012_byo_mcp_server`**: Introduction of the Model Context Protocol (MCP) server tables [drizzle/migrations/meta/_journal.json:93]().
*   **`0014_chat_pins`**: Support for pinning chats in the UI [drizzle/migrations/meta/_journal.json:107]().

### Implementation Workflow
1.  **Schema Definition**: Changes are made in `lib/db/schema.ts`.
2.  **Generation**: `drizzle-kit generate` creates a new SQL file and updates the `_journal.json`.
3.  **Execution**: Migrations are applied to the `DATABASE_URL` during deployment.

Sources: [drizzle/migrations/meta/_journal.json:1-118]()

---

# Page: Infrastructure & Deployment

# Infrastructure & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [docker-compose.yml](docker-compose.yml)
- [package.json](package.json)

</details>



This section outlines the deployment strategy, containerization architecture, and developer workflows for the Scira platform. Scira is built as a modern Next.js application designed for high-performance AI interactions, requiring a robust infrastructure that supports streaming, real-time voice, and complex tool executions.

## Overview

Scira's infrastructure is centered around a containerized Next.js environment that leverages standalone build outputs to minimize production footprints. The deployment pipeline is optimized for Vercel but maintains flexibility for self-hosting via Docker.

### System Infrastructure Overview

The following diagram illustrates the relationship between the development environment, the containerization layers, and the production runtime.

**Infrastructure Component Flow**

```mermaid
graph TD
    subgraph "Development Space"
        A["package.json"] -- "defines scripts" --> B["pnpm dev/build"]
        C[".github/workflows"] -- "CI/CD" --> D["GitHub Actions"]
    end

    subgraph "Container Space (Code Entity)"
        E["Dockerfile"] -- "Stage 1: deps" --> F["node_modules"]
        E -- "Stage 2: builder" --> G[".next/standalone"]
        E -- "Stage 3: runner" --> H["server.js"]
    end

    subgraph "Deployment Space"
        I["docker-compose.yml"] -- "orchestrates" --> J["scira.app container"]
        K["Vercel CLI"] -- "vc --prod" --> L["Vercel Edge/Serverless"]
    end

    B --> E
    D -- "triggers" --> K
```

**Sources:**
- [package.json:6-18]()
- [Dockerfile:1-66]()
- [docker-compose.yml:1-15]()

## Containerization

Scira utilizes a multi-stage `Dockerfile` to ensure small, secure, and efficient production images. By using the `node:22-alpine` base image, the system maintains a minimal attack surface while providing the latest Node.js runtime features required by the AI SDKs.

- **Dependency Management**: Uses `pnpm` within the `deps` stage for efficient caching and installation [Dockerfile:15-18]().
- **Standalone Builds**: The build process utilizes Next.js output tracing to generate a `standalone` folder, which contains only the necessary files for production, significantly reducing image size [Dockerfile:50-53]().
- **Security**: The runtime environment switches from `root` to a non-privileged `nextjs` user to adhere to security best practices [Dockerfile:42-56]().

For detailed configuration on environment variable injection and port mapping, see **[Docker & Containerization](#10.1)**.

**Sources:**
- [Dockerfile:4-5]()
- [Dockerfile:42-44]()
- [Dockerfile:52-53]()

## Developer Tooling & CI/CD

The project includes a comprehensive suite of scripts for maintaining code quality and managing the deployment lifecycle.

| Script | Command | Purpose |
| :--- | :--- | :--- |
| `dev` | `next dev` | Local development server [package.json:7]() |
| `build` | `next build` | Production build generation [package.json:8]() |
| `lint` | `eslint` | Static code analysis [package.json:10]() |
| `typecheck` | `tsgo --noEmit` | TypeScript validation [package.json:11]() |
| `deploy` | `vc --prod` | Production deployment via Vercel CLI [package.json:16]() |
| `knip` | `knip` | Unused dependency and file detection [package.json:14]() |

Scira uses GitHub for version control and automated workflows. The repository includes templates for bug reports and feature requests to standardize community contributions.

For details on contributing and automated workflows, see **[GitHub Workflows & Contributing](#10.2)**.

**Sources:**
- [package.json:6-17]()

## Deployment Orchestration

While optimized for serverless environments, Scira provides a `docker-compose.yml` for local orchestration or VPS deployment. This configuration maps internal port `3000` to the host and ensures the container restarts unless manually stopped.

**Service Mapping**

```mermaid
graph LR
    subgraph "Host Machine"
        P["Port 3000"]
    end

    subgraph "scira.app Container"
        S["server.js"] -- "listens" --> I["Internal Port 3000"]
        ENV["Environment Variables"] --> S
    end

    P <--> I
```

**Sources:**
- [docker-compose.yml:4-14]()
- [Dockerfile:62-66]()

---

## Child Pages
- **[Docker & Containerization](#10.1)**: Detailed documentation of the Docker build process, Alpine compatibility, and container orchestration.
- **[GitHub Workflows & Contributing](#10.2)**: Guide to CI/CD pipelines, issue templates, and the open-source contribution process.

---

# Page: Docker & Containerization

# Docker & Containerization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [docker-compose.yml](docker-compose.yml)

</details>



Scira utilizes Docker to provide a consistent, reproducible environment for development and production. The containerization strategy focuses on a multi-stage build process to minimize image size and security hardening through non-root user execution.

## Docker Architecture

The containerization of Scira is managed through a three-stage `Dockerfile` that leverages Node.js 22 on Alpine Linux. This approach ensures that the final production image contains only the necessary artifacts for runtime, excluding build-time dependencies and source code.

### Build Lifecycle

The build process is divided into distinct stages to optimize layer caching and reduce the final footprint:

| Stage | Name | Purpose | Key Actions |
| :--- | :--- | :--- | :--- |
| **Stage 1** | `deps` | Dependency Resolution | Installs `libc6-compat` for native module compatibility and runs `pnpm i` [Dockerfile:8-18](). |
| **Stage 2** | `builder` | Application Compilation | Copies `node_modules`, injects `.env`, and executes `npm run build` [Dockerfile:22-31](). |
| **Stage 3** | `runner` | Production Runtime | Sets `NODE_ENV=production`, creates a non-root user, and copies standalone build outputs [Dockerfile:35-53](). |

### Data Flow: Source to Container

The following diagram illustrates how source code and environment configurations are transformed into a running containerized service.

**Container Build and Execution Flow**
```mermaid
graph TD
    subgraph "Build Space"
        SRC["Source Code"] --> B_STAGE["builder Stage"]
        ENV[".env File"] --> B_STAGE
        LOCK["pnpm-lock.yaml"] --> D_STAGE["deps Stage"]
        D_STAGE -- "node_modules" --> B_STAGE
        B_STAGE -- "Next.js Build" --> STANDALONE[".next/standalone"]
    end

    subgraph "Runtime Space (runner)"
        STANDALONE --> RUNNER["node server.js"]
        STATIC[".next/static"] --> RUNNER
        PUB["public/"] --> RUNNER
        USER["nextjs (UID 1001)"] --> RUNNER
    end

    PORT["Port 3000"] -.-> RUNNER
    RUNNER -.-> LOGS["Stdout/Stderr"]
```
Sources: [Dockerfile:1-66](), [docker-compose.yml:1-15]()

---

## Implementation Details

### Multi-Stage Dockerfile
The `Dockerfile` uses the `node:22-alpine` base image [Dockerfile:4](). Alpine is chosen for its minimal footprint, though it requires the addition of `libc6-compat` to support Node.js packages with native C++ extensions [Dockerfile:11]().

Key configurations include:
*   **Package Manager**: `corepack` is enabled to utilize `pnpm` for efficient dependency management [Dockerfile:18]().
*   **Output Tracing**: The build relies on Next.js standalone output, which includes only the files necessary for a production deployment, significantly reducing image size [Dockerfile:51-52]().
*   **Security**: A non-root user `nextjs` and group `nodejs` (UID/GID 1001) are created to execute the process, following the principle of least privilege [Dockerfile:43-44](), [Dockerfile:56]().

### Docker Compose Configuration
The `docker-compose.yml` file defines the service orchestration for the application, mapping internal container ports to the host and setting runtime environment variables.

**Code Entity Mapping: Docker Compose to Environment**
```mermaid
graph LR
    subgraph "docker-compose.yml"
        SCIRA_SVC["service: scira.app"]
        PORT_MAP["ports: 3000:3000"]
        ENV_VARS["environment:"]
    end

    subgraph "Runtime Environment"
        NODE_ENV["NODE_ENV=production"]
        PORT_VAR["PORT=3000"]
        HOST_VAR["HOSTNAME=0.0.0.0"]
    end

    SCIRA_SVC --> PORT_MAP
    ENV_VARS --> NODE_ENV
    ENV_VARS --> PORT_VAR
    ENV_VARS --> HOST_VAR
```
Sources: [docker-compose.yml:4-13]()

### Build Exclusion
The `.dockerignore` file prevents unnecessary files from being sent to the Docker daemon during the build context transfer, which speeds up the build process and prevents sensitive local data from leaking into image layers.

**Excluded Entities:**
*   **Build Artifacts**: `.next`, `node_modules` [ .dockerignore:3](), [ .dockerignore:6]()
*   **Logs & Metadata**: `npm-debug.log`, `.git` [ .dockerignore:4](), [ .dockerignore:7]()
*   **Documentation**: `README.md` [ .dockerignore:5]()

---

## Environment Variable Injection

The containerized environment relies on specific variables to function correctly within a virtualized network:

1.  **`PORT`**: Set to `3000` by default [Dockerfile:62](). This matches the `EXPOSE` instruction [Dockerfile:59]().
2.  **`HOSTNAME`**: Set to `0.0.0.0` [Dockerfile:63](). This is critical for containerized Next.js apps to ensure the server listens on all network interfaces rather than just `localhost`, allowing the Docker bridge to route traffic to the container.
3.  **Build-time Variables**: The `builder` stage copies the local `.env` file [Dockerfile:29](). This is necessary for Next.js during the `build` command, as many configuration values (like public API URLs) are inlined into the client-side bundles during compilation.

Sources: [Dockerfile:29-63](), [docker-compose.yml:10-13]()

## Port Configuration & Access

By default, the application is accessible at `http://localhost:3000` when run via Docker Compose.

*   **Internal Port**: 3000
*   **External Port**: 3000
*   **Restart Policy**: `unless-stopped` [docker-compose.yml:14](), ensuring the service recovers from crashes or system reboots.

The entry point for the container is the standalone server script: `node server.js` [Dockerfile:66]().

Sources: [docker-compose.yml:8-14](), [Dockerfile:66]()

---

# Page: GitHub Workflows & Contributing

# GitHub Workflows & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [LICENSE](LICENSE)

</details>



This page documents the standardized procedures for contributing to the Scira codebase. It covers the configuration of GitHub issue templates, pull request requirements, and the licensing framework that governs the open-source project. These workflows ensure that contributions are consistent, well-documented, and aligned with the project's architectural standards.

## Issue Templates

Scira utilizes structured GitHub Issue Templates to categorize incoming feedback and ensure all necessary technical context is provided by reporters. The configuration in `.github/ISSUE_TEMPLATE/config.yml` allows for blank issues but directs users toward specific channels for discussions and documentation [ .github/ISSUE_TEMPLATE/config.yml:1-9]().

### Bug Reports
The Bug Report template is designed to capture the exact state of the system when a failure occurs. It requires environmental metadata (OS, Browser, Version, Device) to help developers replicate issues across Scira's complex AI streaming and UI rendering layers [ .github/ISSUE_TEMPLATE/bug_report.md:27-31]().

**Key Sections:**
- **Steps to Reproduce:** A sequential list of actions leading to the error [ .github/ISSUE_TEMPLATE/bug_report.md:12-16]().
- **Expected vs. Actual Behavior:** Clear contrast to identify the logic gap [ .github/ISSUE_TEMPLATE/bug_report.md:18-22]().
- **Possible Solution:** Encourages contributors to suggest code-level fixes [ .github/ISSUE_TEMPLATE/bug_report.md:36-37]().

### Feature Requests
The Feature Request template focuses on the "Problem Statement" and "Use Cases" to ensure new functionality aligns with Scira's agentic research goals [ .github/ISSUE_TEMPLATE/feature_request.md:12-24]().

**Key Sections:**
- **Implementation Ideas:** Technical suggestions for how the feature might integrate with existing providers or tools [ .github/ISSUE_TEMPLATE/feature_request.md:28-29]().
- **Alternatives Considered:** Documentation of why the proposed approach is superior to other methods [ .github/ISSUE_TEMPLATE/feature_request.md:19-20]().

**Sources:**
- [ .github/ISSUE_TEMPLATE/bug_report.md:1-39]()
- [ .github/ISSUE_TEMPLATE/feature_request.md:1-31]()
- [ .github/ISSUE_TEMPLATE/config.yml:1-10]()

---

## Pull Request Process

The Pull Request (PR) template enforces a rigorous checklist to maintain code quality and prevent regressions in the AI-driven features.

### PR Classification
Contributors must categorize their changes into one of several types, including "Bug fix", "New feature", "Breaking change", "Documentation update", "Code refactoring", "Performance improvement", or "Dependency update" [ .github/PULL_REQUEST_TEMPLATE.md:7-13]().

### Testing Requirements
Scira requires verification across multiple dimensions due to its heavy reliance on server-side streaming and client-side rendering:
- **Environment Metadata:** PRs must specify the OS, Browser, and Node version used for testing [ .github/PULL_REQUEST_TEMPLATE.md:34-37]().
- **Test Suite:** Verification that unit and integration tests were added or updated and pass locally [ .github/PULL_REQUEST_TEMPLATE.md:29-32]().

### Contribution Checklist
Before a PR is considered for review, the author must confirm:
- Adherence to project style guidelines [ .github/PULL_REQUEST_TEMPLATE.md:45]().
- Performance of a self-review [ .github/PULL_REQUEST_TEMPLATE.md:46]().
- Documentation of "hard-to-understand areas" via code comments [ .github/PULL_REQUEST_TEMPLATE.md:47]().
- Absence of new warnings or errors [ .github/PULL_REQUEST_TEMPLATE.md:49]().

### Data Flow: Contribution to Codebase

The following diagram illustrates how a natural language issue or feature request transitions into a code entity through the GitHub workflow.

**Contribution Lifecycle**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Feedback / Idea"] -- "Select Template" --> B["Issue: bug_report.md / feature_request.md"]
        B -- "Define Scope" --> C["Problem Statement / Steps to Reproduce"]
    end

    subgraph "Code Entity Space"
        C -- "Create Branch" --> D["Local Development"]
        D -- "Open PR" --> E["PULL_REQUEST_TEMPLATE.md"]
        E -- "Validation" --> F["Unit/Integration Tests"]
        F -- "Review & Merge" --> G["main branch / LICENSE compliance"]
    end

    style B stroke-width:2px
    style E stroke-width:2px
```

**Sources:**
- [ .github/PULL_REQUEST_TEMPLATE.md:1-57]()

---

## Licensing & Legal Framework

Scira is licensed under the **GNU Affero General Public License v3 (AGPL-3.0)** [ LICENSE:1-2](). This is a critical distinction for a network-based service like Scira.

### AGPL-3.0 Implications
Unlike the standard GPL, the AGPL is specifically designed for software run over a network. If a developer modifies Scira and runs it on a server for public use, they **must** make the modified source code available to the users of that server [ LICENSE:42-48]().

### Key Definitions in Scira Context
- **The Program:** Refers to the Scira codebase [ LICENSE:68]().
- **Corresponding Source:** Includes all source code, scripts to control installation/execution, and interface definition files [ LICENSE:121-129]().
- **Standard Interface:** Refers to the widely used programming language interfaces (e.g., Next.js, TypeScript) [ LICENSE:106-109]().

### Workflow to Code Entity Mapping

This diagram bridges the legal requirements of the `LICENSE` file to the specific artifacts produced during the contribution workflow.

**Legal to Technical Mapping**
```mermaid
graph LR
    subgraph "Legal Concepts (LICENSE)"
        L1["'The Program'"]
        L2["'Corresponding Source'"]
        L3["'Modified Version'"]
    end

    subgraph "Code Entities (.github/ & Root)"
        C1["Repository Files (Next.js/TS)"]
        C2["Build Scripts / Dockerfile"]
        C3["Pull Request Changes"]
    end

    L1 -.-> C1
    L2 -.-> C2
    L3 -.-> C3

    C3 -- "Must follow" --> L1
    C2 -- "Enables" --> L2
```

**Sources:**
- [ LICENSE:1-140]()

---

## Contribution Summary Table

| Workflow Component | File Path | Primary Purpose |
| :--- | :--- | :--- |
| **Bug Reporting** | `.github/ISSUE_TEMPLATE/bug_report.md` | Standardize error reporting with environment context. |
| **Feature Requests** | `.github/ISSUE_TEMPLATE/feature_request.md` | Align new ideas with project architecture and use cases. |
| **Issue Routing** | `.github/ISSUE_TEMPLATE/config.yml` | Direct users to Discussions or Documentation. |
| **Code Submission** | `.github/PULL_REQUEST_TEMPLATE.md` | Enforce testing, documentation, and style checklists. |
| **Legal Compliance** | `LICENSE` | Ensure open-source reciprocity via AGPL-3.0. |

**Sources:**
- [ .github/ISSUE_TEMPLATE/bug_report.md:1-39]()
- [ .github/ISSUE_TEMPLATE/feature_request.md:1-31]()
- [ .github/PULL_REQUEST_TEMPLATE.md:1-57]()
- [ LICENSE:1-59]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [ai/providers.ts](ai/providers.ts)
- [app/actions.ts](app/actions.ts)
- [app/api/search/route.ts](app/api/search/route.ts)
- [app/pricing/_component/pricing-table.tsx](app/pricing/_component/pricing-table.tsx)
- [components/extreme-search.tsx](components/extreme-search.tsx)
- [components/message-parts/index.tsx](components/message-parts/index.tsx)
- [components/settings-dialog.tsx](components/settings-dialog.tsx)
- [env/client.ts](env/client.ts)
- [env/server.ts](env/server.ts)
- [lib/constants.ts](lib/constants.ts)
- [lib/db/queries.ts](lib/db/queries.ts)
- [lib/db/schema.ts](lib/db/schema.ts)
- [lib/tools/extreme-search.ts](lib/tools/extreme-search.ts)
- [lib/tools/index.ts](lib/tools/index.ts)
- [lib/tools/supermemory.ts](lib/tools/supermemory.ts)
- [lib/tools/web-search.ts](lib/tools/web-search.ts)
- [lib/types.ts](lib/types.ts)
- [lib/utils.ts](lib/utils.ts)

</details>



This page defines codebase-specific terms, jargon, and architectural concepts used within Scira. It serves as a technical reference for engineers to understand the mapping between high-level features and their implementation details.

## Core Architectural Terms

### Agentic Planning
The process where the system breaks a complex user query into discrete, executable steps. Unlike a simple RAG (Retrieval-Augmented Generation) flow, Scira uses LLMs to generate a structured research plan, selects appropriate tools for each step, and executes them sequentially or in parallel.
*   **Implementation**: Handled primarily via the `streamText` function from the Vercel AI SDK in the search API.
*   **Sources**: [app/api/search/route.ts:1-18](), [lib/tools/extreme-search.ts:1-6]()

### Search Group (SearchGroupId)
A logical categorization of search modes that dictates which tools are available to the AI and how the UI should be presented.
*   **Code Pointer**: Defined as a TypeScript union type `SearchGroupId`.
*   **Key Values**: `web`, `x`, `academic`, `youtube`, `extreme`, `memory`, `canvas`.
*   **Sources**: [lib/utils.ts:41-59](), [lib/utils.ts:77-216]()

### Tool Execution Lifecycle
The sequence of events from tool invocation to UI rendering.
1.  **Invocation**: The LLM decides to call a tool based on the `SearchGroupId` configuration.
2.  **Execution**: The tool function (e.g., `webSearchTool`) executes on the server.
3.  **Streaming**: Results are streamed to the client using `UIMessageStreamWriter`.
4.  **Rendering**: The `MessagePartRenderer` identifies the tool output and selects the appropriate component (e.g., `SearchLoadingState` or `MapComponent`).
*   **Sources**: [app/api/search/route.ts:66](), [components/message-parts/index.tsx:140-155]()

---

## System Mapping: Natural Language to Code Entities

The following diagrams bridge the gap between user-facing concepts and the specific code identifiers used to implement them.

### Diagram 1: Search Request Flow
This diagram tracks a search request from the API entry point through the provider and tool selection logic.

```mermaid
graph TD
    subgraph "API Layer"
        A["/api/search/route.ts"] --> B["initializeChatAndChecks"]
    end

    subgraph "Logic Layer"
        B --> C["getGroupConfig()"]
        C --> D["loadConfiguredTools()"]
        D --> E["lib/search/tool-loader.ts"]
    end

    subgraph "AI Provider Layer"
        E --> F["ai/providers.ts"]
        F --> G["scira customProvider"]
    end

    subgraph "Data Persistence"
        B --> H["lib/db/queries.ts"]
        H --> I["maindb (Drizzle)"]
    end

    style A stroke-width:2px
    style G stroke-width:2px
    style I stroke-width:2px
```
**Sources**: [app/api/search/route.ts:57-66](), [ai/providers.ts:87-126](), [lib/db/queries.ts:92-113]()

### Diagram 2: UI Component Hierarchy
This diagram maps UI elements seen by the user to the React components and hooks that manage them.

```mermaid
graph LR
    subgraph "Frontend Entry"
        Z["ChatInterface"] --> Y["useDataStream"]
    end

    subgraph "Message Rendering"
        Y --> X["MessagePartRenderer"]
        X --> W["MarkdownRenderer"]
        X --> V["ExtremeSearchComponent"]
    end

    subgraph "State & Sync"
        Z --> U["useSyncedPreferences"]
        U --> T["/api/preferences"]
    end

    subgraph "Visualizations"
        V --> S["ChartWithFullView"]
        V --> R["Cambio.Root"]
    end

    style Z stroke-width:2px
    style X stroke-width:2px
    style V stroke-width:2px
```
**Sources**: [components/message-parts/index.tsx:5-10](), [components/extreme-search.tsx:83-112](), [components/settings-dialog.tsx:25]()

---

## Technical Glossary Table

| Term | Technical Definition | Code Pointer |
| :--- | :--- | :--- |
| **Extreme Search** | A deep research tool using multi-step planning, web scraping, and Daytona-sandboxed code execution. | [lib/tools/extreme-search.ts:10-23]() |
| **Scira Provider** | A `customProvider` implementation that routes requests to various LLM backends (xAI, OpenAI, Groq, etc.). | [ai/providers.ts:87-90]() |
| **Canvas Mode** | A specialized search group that generates interactive dashboards and visual reports via `@json-render`. | [lib/utils.ts:207-214]() |
| **Lookout** | A background task system for recurring research, scheduled via QStash and stored in the `lookout` table. | [app/actions.ts:37-42]() |
| **Supermemory** | An integration for personal memory storage and semantic search over user-provided data. | [lib/tools/supermemory.ts]() |
| **Drizzle ORM** | The TypeScript ORM used for all PostgreSQL database interactions (via `maindb`). | [lib/db/queries.ts:25]() |
| **Better Auth** | The authentication framework handling OAuth (GitHub, Google, Twitter) and session management. | [lib/auth-client.ts:14]() |
| **Pro/Max Gating** | Logic that checks `isProUser` or `isMaxUser` flags to restrict access to models (e.g., Claude 3.5 Sonnet) or tools. | [app/api/search/route.ts:22-24]() |

---

## Feature-Specific Implementation Details

### Extreme Search Workflow
The `extremeSearch` tool is one of the most complex entities in the codebase. It orchestrates multiple external services to provide high-fidelity research.

*   **Planning**: Uses `scira-default` or `scira-ext-1` to generate a `ResearchPlan`.
*   **Execution**: 
    *   **Search**: Parallel queries via `Exa` and `Firecrawl`.
    *   **Analysis**: Python code execution in a `Daytona` sandbox for data processing and chart generation.
*   **Storage**: Artifacts (like generated charts) are stored in Cloudflare R2 via `r2Client`.
*   **Rendering**: The `ExtremeSearchComponent` uses `framer-motion` for step-by-step animations and `Cambio` for image zooming.

**Sources**: [lib/tools/extreme-search.ts:1-38](), [components/extreme-search.tsx:11-30](), [lib/r2.ts:21-22]()

### Search Strategy Pattern
The `web-search.ts` file implements a strategy pattern to handle different search providers dynamically.

*   **SearchStrategy Interface**: Defines a common `search` method.
*   **ParallelSearchStrategy**: Uses the `Parallel` AI search engine for batch processing.
*   **ExaSearchStrategy**: Optimized for semantic search and content extraction.
*   **Deduplication**: The `deduplicateByDomainAndUrl` helper ensures unique sources across multi-query searches.

**Sources**: [lib/tools/web-search.ts:91-102](), [lib/tools/web-search.ts:45-61](), [lib/tools/web-search.ts:114-118]()

### Subscription & Pricing Logic
Scira uses a tiered subscription model (Free, Pro, Max) with support for regional pricing (specifically India).

*   **Pricing Table**: Managed in `pricing-table.tsx`, which handles upgrades, downgrades, and proration previews.
*   **Discounting**: The `getDiscountConfigAction` calculates student and regional discounts (INR support).
*   **Usage Tracking**: Limits are enforced via `incrementMessageUsage` and `incrementExtremeSearchUsage` in the database.

**Sources**: [app/pricing/_component/pricing-table.tsx:22-30](), [app/actions.ts:21-30](), [lib/db/queries.ts:12-16]()