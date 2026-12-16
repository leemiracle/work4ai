<!-- source: DeepWiki mcp.deepwiki.com · repo DayuanJiang/next-ai-draw-io · page 9 Package Ecosystem & Dependencies · fetched 2026-11-19 -->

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

