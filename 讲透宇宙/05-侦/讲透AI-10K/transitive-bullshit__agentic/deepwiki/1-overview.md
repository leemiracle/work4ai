<!-- source: DeepWiki mcp.deepwiki.com · repo transitive-bullshit/agentic · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.prettierignore](.prettierignore)
- [apps/web/package.json](apps/web/package.json)
- [apps/web/src/app/about/page.tsx](apps/web/src/app/about/page.tsx)
- [apps/web/src/app/page.tsx](apps/web/src/app/page.tsx)
- [apps/web/src/app/publishing/page.tsx](apps/web/src/app/publishing/page.tsx)
- [apps/web/src/components/demand-side-cta.tsx](apps/web/src/components/demand-side-cta.tsx)
- [apps/web/src/components/dots-section.tsx](apps/web/src/components/dots-section.tsx)
- [apps/web/src/components/mcp-gateway-features.tsx](apps/web/src/components/mcp-gateway-features.tsx)
- [apps/web/src/components/supply-side-cta.tsx](apps/web/src/components/supply-side-cta.tsx)
- [apps/web/src/lib/config.ts](apps/web/src/lib/config.ts)
- [eslint.config.js](eslint.config.js)
- [legacy/readme.md](legacy/readme.md)
- [package.json](package.json)
- [packages/cli/src/lib/utils.ts](packages/cli/src/lib/utils.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [stdlib/core/src/message.ts](stdlib/core/src/message.ts)
- [todo.md](todo.md)

</details>



This document provides a high-level overview of the Agentic repository, explaining its dual-system architecture and how the components work together. This repository contains two distinct but related systems: a legacy AI tools standard library and a new marketplace platform for LLM tools.

For detailed information about the legacy standard library tools and SDK integrations, see [Standard Library (Legacy)](#2). For comprehensive coverage of the new marketplace platform architecture, see [Agentic Platform](#3).

## Repository Structure and Systems

The Agentic repository is organized as a monorepo containing two major evolutionary paths of the same project, each serving different aspects of AI tool integration and distribution.

```mermaid
graph TB
    subgraph "Monorepo Structure"
        Root["agentic/"]
        
        subgraph "Legacy System"
            LegacyDir["legacy/"]
            StdlibDir["stdlib/"]
            StdlibCore["stdlib/core/"]
            StdlibTools["stdlib/{tool-name}/"]
        end
        
        subgraph "New Platform"
            AppsDir["apps/"]
            WebApp["apps/web/"]
            API["apps/api/"]
            Gateway["apps/gateway/"]
        end
        
        subgraph "Shared Infrastructure"
            PackagesDir["packages/"]
            PlatformCore["packages/platform-core/"]
            Types["packages/types/"]
            DocsDir["docs/"]
        end
        
        subgraph "Examples & Fixtures"
            ExamplesDir["examples/"]
            FixturesDir["fixtures/"]
        end
    end
    
    Root --> LegacyDir
    Root --> StdlibDir
    Root --> AppsDir
    Root --> PackagesDir
    Root --> DocsDir
    Root --> ExamplesDir
    Root --> FixturesDir
    
    AppsDir --> WebApp
    AppsDir --> API
    AppsDir --> Gateway
    
    PackagesDir --> PlatformCore
    PackagesDir --> Types
    
    StdlibDir --> StdlibCore
    StdlibDir --> StdlibTools
```

**Workspace Configuration**: The monorepo structure is defined in [`pnpm-workspace.yaml:1-10`](), which configures package resolution for `packages/*`, `stdlib/*`, `apps/*`, `docs`, `fixtures`, and example directories.

Sources: [`pnpm-workspace.yaml:1-10`](), [`package.json:1-67`]()

## Legacy Standard Library System

The legacy system provides a "batteries included" approach with 40+ pre-built AI tools that work across multiple AI SDKs. This system is located primarily in the `stdlib/` directory and represents the original Agentic vision.

```mermaid
graph TB
    subgraph "Legacy System Core"
        CorePkg["@agentic/core"]
        StdlibPkg["@agentic/stdlib"]
        MsgSystem["Msg interface"]
        AIFunction["AIFunction decorator"]
    end
    
    subgraph "Tool Categories"
        SearchTools["Search Tools<br/>SerperClient, BingClient<br/>DuckDuckGoClient, ExaClient"]
        DataTools["Data Tools<br/>AirtableClient, NotionClient<br/>GitHubClient"]
        CommTools["Communication<br/>TwitterClient, SlackClient<br/>TwilioClient"] 
        AITools["AI Tools<br/>OpenAIClient, AnthropicClient<br/>MidjourneyClient"]
        UtilTools["Utilities<br/>WeatherClient, CalculatorClient<br/>WikipediaClient"]
    end
    
    subgraph "SDK Adapters"
        VercelAI["createAISDKTools()"]
        LangChain["createLangChainTools()"]
        LlamaIndex["createLlamaIndexTools()"]
        OpenAI["createOpenAITools()"]
        Genkit["createGenkitTools()"]
    end
    
    CorePkg --> MsgSystem
    CorePkg --> AIFunction
    StdlibPkg --> SearchTools
    StdlibPkg --> DataTools  
    StdlibPkg --> CommTools
    StdlibPkg --> AITools
    StdlibPkg --> UtilTools
    
    VercelAI --> StdlibPkg
    LangChain --> StdlibPkg
    LlamaIndex --> StdlibPkg
    OpenAI --> StdlibPkg
    Genkit --> StdlibPkg
```

**Core Abstractions**: The legacy system is built around the `Msg` interface defined in [`stdlib/core/src/message.ts:8-51`]() and the `@aiFunction` decorator system. The `WeatherClient` example from [`legacy/readme.md:45-57`]() demonstrates the dual-usage pattern where tools work both as normal TypeScript classes and as LLM-based tools.

**Tool Integration**: Over 40 tools are catalogued in [`legacy/readme.md:184-233`](), ranging from search APIs like `SerperClient` to communication tools like `SlackClient`. Each tool follows the same pattern of exposing both direct TypeScript usage and LLM function calling capabilities.

Sources: [`legacy/readme.md:41-84`](), [`stdlib/core/src/message.ts:8-51`](), [`legacy/readme.md:184-233`]()

## New Agentic Platform System

The new platform operates as a comprehensive marketplace for LLM tools, positioned as "The App Store for LLM Tools" according to [`apps/web/src/app/page.tsx:19`](). This system enables publishers to monetize their tools and consumers to discover and use them.

```mermaid
graph TB
    subgraph "Frontend Layer"
        NextJSApp["apps/web/<br/>Next.js 15 App"]
        LandingPage["page.tsx<br/>TheBestDamnLandingPageEver()"]
        MarketplacePage["marketplace/"]
        PublishingPage["publishing/page.tsx"]
    end
    
    subgraph "API Layer"  
        HonoAPI["apps/api/<br/>Hono Framework"]
        AuthMiddleware["Authentication<br/>Middleware"]
        ProjectRoutes["Project Management<br/>CRUD Operations"]
        BillingRoutes["Stripe Integration<br/>Usage Tracking"]
    end
    
    subgraph "Gateway Layer"
        CloudflareWorker["apps/gateway/<br/>Cloudflare Workers"]
        MCPGateway["MCP Gateway<br/>Request Router"]
        RateLimiting["Rate Limiting<br/>Durable Objects"]
        EdgeCaching["Edge Caching<br/>Response Cache"]
    end
    
    subgraph "Data Layer"
        PostgresDB["PostgreSQL<br/>Users, Projects, Deployments"]
        StripeAPI["Stripe<br/>Billing, Subscriptions"]
        Analytics["Cloudflare Analytics<br/>Usage Metrics"]
    end
    
    NextJSApp --> LandingPage
    NextJSApp --> MarketplacePage  
    NextJSApp --> PublishingPage
    NextJSApp --> HonoAPI
    
    HonoAPI --> AuthMiddleware
    HonoAPI --> ProjectRoutes
    HonoAPI --> BillingRoutes
    HonoAPI --> PostgresDB
    
    CloudflareWorker --> MCPGateway
    CloudflareWorker --> RateLimiting
    CloudflareWorker --> EdgeCaching
    MCPGateway --> HonoAPI
    
    BillingRoutes --> StripeAPI
    EdgeCaching --> Analytics
```

**Frontend Architecture**: The web application is built with Next.js 15 and includes key pages like the landing page defined in [`apps/web/src/app/page.tsx:13`]() and publishing pages in [`apps/web/src/app/publishing/page.tsx`](). The UI emphasizes the marketplace concept with components like `DemandSideCTA` and `SupplySideCTA`.

**API Gateway Design**: The MCP Gateway runs on Cloudflare Workers and provides the core functionality for tool execution, rate limiting, and billing integration. This is described in the publishing page as handling "auth, billing, rate-limiting, caching, etc" per [`apps/web/src/app/publishing/page.tsx:54-57`]().

Sources: [`apps/web/src/app/page.tsx:13-139`](), [`apps/web/src/app/publishing/page.tsx:14-117`](), [`apps/web/package.json:23-76`]()

## System Integration and Evolution

The two systems represent different evolutionary approaches to the same core problem: providing high-quality tools for AI agents. The legacy system focuses on developer experience and broad SDK compatibility, while the new platform emphasizes monetization and marketplace dynamics.

```mermaid
graph LR
    subgraph "Legacy Approach"
        NPMPackages["40+ NPM Packages<br/>@agentic/{tool-name}"]
        DirectImport["Direct TypeScript Import<br/>new WeatherClient()"]
        SDKAdapters["SDK Adapters<br/>createAISDKTools()"]
    end
    
    subgraph "New Platform Approach"
        MCPMarketplace["MCP Marketplace<br/>Discover & Subscribe"]
        APIGateway["API Gateway<br/>gateway.agentic.so"]
        BillingIntegration["Usage-based Billing<br/>Stripe Integration"]
    end
    
    subgraph "Common Foundation"
        AIFunctionCore["AIFunction Abstraction"]
        TypeScriptEcosystem["TypeScript Ecosystem"]
        OpenAPICompat["OpenAPI Compatibility"]
    end
    
    NPMPackages --> DirectImport
    DirectImport --> SDKAdapters
    
    MCPMarketplace --> APIGateway
    APIGateway --> BillingIntegration
    
    SDKAdapters -.->|"Future Integration"| APIGateway
    
    DirectImport --> AIFunctionCore
    APIGateway --> AIFunctionCore
    AIFunctionCore --> TypeScriptEcosystem
    AIFunctionCore --> OpenAPICompat
```

**Migration Path**: The legacy system's tool definitions could potentially be migrated to the new platform, as suggested by the dotted line in the repository architecture diagram. Both systems share the same core abstractions around AI function calling and TypeScript-first development.

**Technology Convergence**: Both systems utilize similar underlying technologies including TypeScript, OpenAPI specifications, and compatibility with major AI SDKs. The configuration in [`apps/web/src/lib/config.ts:24-55`]() shows keywords spanning both legacy concepts ("ai sdk tools", "langchain tools") and new platform concepts ("MCP gateway", "MCP marketplace").

Sources: [`apps/web/src/lib/config.ts:24-55`](), [`todo.md:58-59`]()

## Technology Stack

The repository utilizes a modern TypeScript-centric technology stack optimized for both developer experience and production scalability.

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Monorepo Management** | `pnpm` + `Turborepo` | Package management and build orchestration |
| **Frontend** | `Next.js 15` + `React 19` + `Tailwind CSS` | Web application and UI components |
| **API Backend** | `Hono` + `Node.js` | HTTP API framework |
| **Database** | `PostgreSQL` + `Drizzle ORM` | Data persistence and ORM |
| **Edge Computing** | `Cloudflare Workers` | MCP Gateway and edge functions |
| **Payments** | `Stripe` | Billing and subscription management |
| **Type Safety** | `TypeScript` + `Zod` | Static typing and runtime validation |
| **AI Integration** | `@ai-sdk/openai` + `langchain` + `llamaindex` | LLM SDK compatibility |

**Package Management**: The [`pnpm-lock.yaml:1-4`]() shows the monorepo uses pnpm with workspace support and a comprehensive catalog of dependencies defined in [`pnpm-workspace.yaml:11-189`]().

**Build System**: Turborepo configuration in [`package.json:16-32`]() enables parallel builds across the monorepo with commands like `turbo build --filter=!web --concurrency=32`.

Sources: [`pnpm-workspace.yaml:11-189`](), [`package.json:16-32`](), [`apps/web/package.json:23-76`](), [`apps/web/src/app/about/page.tsx:149-163`]()

---

